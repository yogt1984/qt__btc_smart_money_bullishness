"""
Model trainer for smart money bullishness indicator
Uses Support Vector Machine Regressor (SVR)
Primary predictor: Delta shorts (daily change in shorts)
"""
import pandas as pd
import numpy as np
from sklearn.svm import SVR
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
import pickle
from pathlib import Path
from typing import Tuple, Optional, Dict
import logging

from src.indicator.delta_shorts_indicator import DeltaShortsIndicator

logger = logging.getLogger(__name__)


class ModelTrainer:
    """Trains SVR model to predict smart money bullishness (0-100)"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.model = None
        self.scaler = None
        self.feature_names = None
        self.target_percentiles = None
        
        # Delta shorts indicator for primary prediction
        training_config = config.get('training_config', {})
        use_delta_primary = training_config.get('use_delta_shorts_primary', True)
        if use_delta_primary:
            self.delta_indicator = DeltaShortsIndicator(
                lookback_days=training_config.get('delta_lookback_days', 60),
                smoothing_days=training_config.get('delta_smoothing_days', 3)
            )
            logger.info(f"Delta shorts indicator initialized: lookback={training_config.get('delta_lookback_days', 60)}, smoothing={training_config.get('delta_smoothing_days', 3)}")
        else:
            self.delta_indicator = None
            logger.info("Using future return as target (delta shorts disabled)")
        
    def prepare_target(self, df: pd.DataFrame, feature_cols: list) -> pd.Series:
        """
        Prepare target variable: 
        - Primary: Delta shorts based indicator (0-100)
        - Falls back to future return if delta indicator not available
        """
        training_config = self.config.get('training_config', {})
        use_delta_primary = training_config.get('use_delta_shorts_primary', True)
        
        if use_delta_primary and self.delta_indicator is not None:
            # PRIMARY: Use delta shorts indicator
            logger.info("Using delta shorts as primary predictor")
            target = self.delta_indicator.calculate_indicator(df, shorts_col='shorts')
            logger.info(f"Delta shorts target range: [{target.min():.2f}, {target.max():.2f}]")
            return target
        else:
            # FALLBACK: Use future return (original approach)
            horizon = training_config.get('future_return_horizon', 3)
            price = df['price']
            
            # Calculate future return (log return)
            future_return = np.log(price.shift(-horizon) / price)
            
            # Clip to percentiles for robustness
            clip_pct = training_config.get('target_clip_percentiles', (5, 95))
            p5, p95 = np.percentile(future_return.dropna(), clip_pct)
            self.target_percentiles = (p5, p95)
            
            # Normalize to [0, 1] then [0, 100]
            clipped = np.clip(future_return, p5, p95)
            normalized = (clipped - p5) / (p95 - p5 + 1e-8)
            target = normalized * 100
            
            logger.info(f"Future return target range: [{target.min():.2f}, {target.max():.2f}]")
            
            return target
    
    def train(
        self,
        df: pd.DataFrame,
        feature_cols: Optional[list] = None
    ) -> Tuple[pd.Series, pd.Series]:
        """
        Train the model
        
        Returns:
            - predictions on training data
            - actual targets
        """
        if feature_cols is None:
            # Auto-detect feature columns (exclude base columns)
            base_cols = ['price', 'shorts', 'volume', 'target', 'future_return',
                        'delta_shorts', 'smoothed_delta', 'bullishness']
            feature_cols = [c for c in df.columns if c not in base_cols]
            
            # PRIORITIZE delta shorts related features
            # Sort features so delta/chg/roc features come first (more weight)
            delta_features = [f for f in feature_cols if any(x in f.lower() 
                            for x in ['delta', 'chg', 'roc', 'change', 'short'])]
            other_features = [f for f in feature_cols if f not in delta_features]
            feature_cols = delta_features + other_features
            
            if len(delta_features) > 0:
                logger.info(f"Prioritizing {len(delta_features)} delta shorts related features")
        
        self.feature_names = feature_cols
        
        # Add delta shorts features if using delta shorts primary
        training_config = self.config.get('training_config', {})
        if training_config.get('use_delta_shorts_primary', True) and self.delta_indicator is not None:
            df = self.delta_indicator.calculate_with_features(df)
        
        # Prepare target
        target = self.prepare_target(df, feature_cols)
        df_with_target = df.copy()
        df_with_target['target'] = target
        
        # Remove rows with NaN target (last H rows)
        df_with_target = df_with_target.dropna(subset=['target', *feature_cols])
        
        if len(df_with_target) < self.config.get('min_train_samples', 180):
            raise ValueError(
                f"Insufficient samples: {len(df_with_target)} < "
                f"{self.config.get('min_train_samples', 180)}"
            )
        
        X = df_with_target[feature_cols].values
        y = df_with_target['target'].values
        
        logger.info(f"Training on {len(X)} samples with {len(feature_cols)} features")
        
        # Create pipeline with scaling
        if self.config.get('scale_features', True):
            self.scaler = StandardScaler()
            X_scaled = self.scaler.fit_transform(X)
        else:
            X_scaled = X
        
        # Train SVR
        model_config = self.config.get('model_config', {})
        self.model = SVR(
            kernel=model_config.get('kernel', 'rbf'),
            C=model_config.get('C', 1.0),
            epsilon=model_config.get('epsilon', 0.1),
            gamma=model_config.get('gamma', 'scale')
        )
        
        self.model.fit(X_scaled, y)
        
        # Get predictions
        y_pred = self.model.predict(X_scaled)
        
        # Clip predictions to [0, 100]
        y_pred = np.clip(y_pred, 0, 100)
        
        logger.info(f"Model trained. Prediction range: [{y_pred.min():.2f}, {y_pred.max():.2f}]")
        
        # Create Series with same index
        predictions = pd.Series(y_pred, index=df_with_target.index)
        actual = pd.Series(y, index=df_with_target.index)
        
        return predictions, actual
    
    def predict(self, df: pd.DataFrame, feature_cols: Optional[list] = None) -> pd.Series:
        """
        Make predictions on new data
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        # Add delta shorts features if using delta shorts primary
        training_config = self.config.get('training_config', {})
        if training_config.get('use_delta_shorts_primary', True) and self.delta_indicator is not None:
            df = self.delta_indicator.calculate_with_features(df)
        
        if feature_cols is None:
            feature_cols = self.feature_names
        
        if feature_cols is None:
            raise ValueError("Feature columns must be provided or model must be trained first.")
        
        # Ensure we have all required features
        missing = set(feature_cols) - set(df.columns)
        if missing:
            raise ValueError(f"Missing features: {missing}")
        
        X = df[feature_cols].values
        
        # Scale if scaler was used
        if self.scaler is not None:
            X = self.scaler.transform(X)
        
        # Predict
        y_pred = self.model.predict(X)
        
        # Clip to [0, 100]
        y_pred = np.clip(y_pred, 0, 100)
        
        # Return as Series with same index
        return pd.Series(y_pred, index=df.index)
    
    def save(self, path: Path):
        """Save model and scaler to disk"""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        save_dict = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_names': self.feature_names,
            'target_percentiles': self.target_percentiles,
            'config': self.config
        }
        
        with open(path, 'wb') as f:
            pickle.dump(save_dict, f)
        
        logger.info(f"Model saved to {path}")
    
    def load(self, path: Path):
        """Load model and scaler from disk"""
        path = Path(path)
        
        with open(path, 'rb') as f:
            save_dict = pickle.load(f)
        
        self.model = save_dict['model']
        self.scaler = save_dict['scaler']
        self.feature_names = save_dict['feature_names']
        self.target_percentiles = save_dict.get('target_percentiles')
        # Don't overwrite config if it exists
        
        logger.info(f"Model loaded from {path}")

