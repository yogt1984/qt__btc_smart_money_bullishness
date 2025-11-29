"""
Model trainer that prioritizes delta shorts as primary predictor
Uses delta shorts indicator + SVR with delta shorts features weighted higher
"""
import pandas as pd
import numpy as np
from sklearn.svm import SVR
from sklearn.preprocessing import StandardScaler
from typing import Tuple, Optional, Dict
import logging

from src.indicator.delta_shorts_indicator import DeltaShortsIndicator

logger = logging.getLogger(__name__)


class DeltaShortsModelTrainer:
    """
    Trains model with delta shorts as primary predictor
    
    Approach:
    1. Calculate delta shorts based indicator (0-100)
    2. Use delta shorts features as primary predictors
    3. Train SVR to refine the indicator
    """
    
    def __init__(self, config: Dict):
        self.config = config
        self.model = None
        self.scaler = None
        self.feature_names = None
        self.delta_indicator = DeltaShortsIndicator(
            lookback_days=config.get('delta_lookback_days', 60),
            smoothing_days=config.get('delta_smoothing_days', 3)
        )
        
    def prepare_target_from_delta_shorts(self, df: pd.DataFrame) -> pd.Series:
        """
        Prepare target using delta shorts indicator as primary basis
        This becomes the target for ML refinement
        
        Args:
            df: DataFrame with shorts and price
            
        Returns:
            Target bullishness (0-100) based on delta shorts
        """
        # Calculate delta shorts based indicator
        target = self.delta_indicator.calculate_indicator(df, shorts_col='shorts')
        
        logger.info(f"Delta shorts target range: [{target.min():.2f}, {target.max():.2f}]")
        
        return target
    
    def train(
        self,
        df: pd.DataFrame,
        feature_cols: Optional[list] = None
    ) -> Tuple[pd.Series, pd.Series]:
        """
        Train model with delta shorts as primary predictor
        
        Args:
            df: DataFrame with features
            feature_cols: List of feature columns (if None, auto-detect)
            
        Returns:
            Tuple of (predictions, actual targets)
        """
        # Calculate delta shorts indicator as base target
        base_target = self.prepare_target_from_delta_shorts(df)
        
        # Add delta shorts features to dataframe
        df_with_delta = self.delta_indicator.calculate_with_features(df)
        
        # Auto-detect features if not provided
        if feature_cols is None:
            base_cols = ['price', 'shorts', 'volume', 'target', 'bullishness', 
                        'delta_shorts', 'smoothed_delta']
            feature_cols = [c for c in df_with_delta.columns 
                           if c not in base_cols and not c.startswith('_')]
            
            # Prioritize delta shorts related features
            delta_features = [f for f in feature_cols if 'delta' in f.lower() or 
                            'chg' in f.lower() or 'roc' in f.lower()]
            other_features = [f for f in feature_cols if f not in delta_features]
            
            # Put delta features first (they'll have more influence)
            feature_cols = delta_features + other_features
            
            logger.info(f"Selected {len(delta_features)} delta-related features, "
                       f"{len(other_features)} other features")
        
        self.feature_names = feature_cols
        
        # Prepare target
        df_with_target = df_with_delta.copy()
        df_with_target['target'] = base_target
        
        # Remove rows with NaN
        df_with_target = df_with_target.dropna(subset=['target', *feature_cols])
        
        if len(df_with_target) < self.config.get('min_train_samples', 60):
            raise ValueError(f"Insufficient samples: {len(df_with_target)}")
        
        X = df_with_target[feature_cols].values
        y = df_with_target['target'].values
        
        logger.info(f"Training on {len(X)} samples with {len(feature_cols)} features")
        logger.info(f"Target (delta shorts indicator) stats: "
                   f"min={y.min():.2f}, max={y.max():.2f}, mean={y.mean():.2f}")
        
        # Scale features
        if self.config.get('scale_features', True):
            self.scaler = StandardScaler()
            X_scaled = self.scaler.fit_transform(X)
        else:
            X_scaled = X
        
        # Train SVR (refines the delta shorts indicator)
        model_config = self.config.get('model_config', {})
        self.model = SVR(
            kernel=model_config.get('kernel', 'rbf'),
            C=model_config.get('C', 1.0),
            epsilon=model_config.get('epsilon', 0.1),
            gamma=model_config.get('gamma', 'scale')
        )
        
        self.model.fit(X_scaled, y)
        
        # Predictions
        y_pred = self.model.predict(X_scaled)
        y_pred = np.clip(y_pred, 0, 100)
        
        logger.info(f"Model trained. Prediction range: [{y_pred.min():.2f}, {y_pred.max():.2f}]")
        
        # Return as Series
        predictions = pd.Series(y_pred, index=df_with_target.index)
        actual = pd.Series(y, index=df_with_target.index)
        
        return predictions, actual
    
    def predict(self, df: pd.DataFrame, feature_cols: Optional[list] = None) -> pd.Series:
        """
        Predict bullishness using delta shorts based model
        
        Args:
            df: DataFrame with features
            feature_cols: Feature columns (if None, use trained features)
            
        Returns:
            Predicted bullishness (0-100)
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        if feature_cols is None:
            feature_cols = self.feature_names
        
        if feature_cols is None:
            raise ValueError("Feature columns must be provided or model must be trained first.")
        
        # Add delta shorts features
        df_with_delta = self.delta_indicator.calculate_with_features(df)
        
        # Check features
        missing = set(feature_cols) - set(df_with_delta.columns)
        if missing:
            raise ValueError(f"Missing features: {missing}")
        
        X = df_with_delta[feature_cols].values
        
        # Scale
        if self.scaler is not None:
            X = self.scaler.transform(X)
        
        # Predict
        y_pred = self.model.predict(X)
        y_pred = np.clip(y_pred, 0, 100)
        
        return pd.Series(y_pred, index=df.index)

