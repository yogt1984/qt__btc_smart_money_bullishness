"""
Continuous training and prediction loop
Continuously updates model weights based on new price action
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import time
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class ContinuousIndicator:
    """
    Continuously trains and updates the smart money indicator
    Adapts model weights to match current price action
    """
    
    def __init__(
        self,
        data_fetcher,
        feature_engineer,
        model_trainer,
        backtest_engine,
        config: dict
    ):
        self.data_fetcher = data_fetcher
        self.feature_engineer = feature_engineer
        self.model_trainer = model_trainer
        self.backtest_engine = backtest_engine
        self.config = config
        self.current_opinion = None
        self.last_update = None
        
    def initialize(self, force_refresh: bool = False):
        """
        Initialize: fetch data, create features, train initial model
        """
        logger.info("Initializing continuous indicator...")
        
        # Fetch data
        df = self.data_fetcher.get_combined_data(force_refresh=force_refresh)
        logger.info(f"Loaded {len(df)} rows of data")
        
        # Create features
        df_features = self.feature_engineer.create_all_features(df)
        logger.info(f"Created features. Shape: {df_features.shape}")
        
        # Get feature columns
        feature_cols = [c for c in df_features.columns 
                       if c not in ['price', 'shorts', 'volume']]
        
        # Split into train/test
        train_ratio = self.config.get('training_config', {}).get('train_split_ratio', 0.7)
        split_idx = int(len(df_features) * train_ratio)
        
        train_df = df_features.iloc[:split_idx].copy()
        test_df = df_features.iloc[split_idx:].copy()
        
        # Train initial model
        logger.info(f"Training initial model on {len(train_df)} samples...")
        self.model_trainer.train(train_df, feature_cols)
        
        # Predict on full dataset
        full_predictions = self.model_trainer.predict(df_features, feature_cols)
        df_features['opinion'] = full_predictions
        
        # Get current opinion
        self.current_opinion = df_features['opinion'].iloc[-1]
        self.last_update = df_features.index[-1]
        
        logger.info(f"Initialized. Current opinion: {self.current_opinion:.2f}")
        
        return df_features, feature_cols
    
    def update_once(self, feature_cols: list, retrain: bool = False) -> pd.DataFrame:
        """
        Update indicator with latest data
        
        Args:
            feature_cols: List of feature column names
            retrain: Whether to retrain the model
        
        Returns:
            DataFrame with updated predictions
        """
        # Fetch latest data
        df = self.data_fetcher.get_combined_data(force_refresh=True)
        
        # Create features
        df_features = self.feature_engineer.create_all_features(df)
        
        if retrain:
            # Retrain on recent data (walk-forward style)
            train_window = self.config.get('backtest_config', {}).get('train_window_days', 365)
            
            if len(df_features) > train_window:
                train_df = df_features.iloc[-train_window:].copy()
                
                logger.info(f"Retraining model on {len(train_df)} samples...")
                try:
                    self.model_trainer.train(train_df, feature_cols)
                    logger.info("Model retrained successfully")
                except Exception as e:
                    logger.error(f"Retraining failed: {e}")
        
        # Predict on full dataset
        predictions = self.model_trainer.predict(df_features, feature_cols)
        df_features['opinion'] = predictions
        
        # Update current state
        self.current_opinion = df_features['opinion'].iloc[-1]
        self.last_update = df_features.index[-1]
        
        logger.info(f"Updated. Current opinion: {self.current_opinion:.2f}")
        
        return df_features
    
    def run_continuous(
        self,
        feature_cols: list,
        output_file: Optional[Path] = None,
        max_iterations: Optional[int] = None
    ):
        """
        Run continuous loop: update indicator periodically
        
        Args:
            feature_cols: List of feature column names
            output_file: Path to save opinion CSV
            max_iterations: Maximum number of updates (None = infinite)
        """
        continuous_config = self.config.get('continuous_config', {})
        update_frequency_hours = continuous_config.get('update_frequency_hours', 24)
        retrain_frequency_days = continuous_config.get('retrain_frequency_days', 7)
        save_checkpoints = continuous_config.get('save_checkpoints', True)
        checkpoint_frequency_days = continuous_config.get('checkpoint_frequency_days', 7)
        
        last_retrain = datetime.now()
        last_checkpoint = datetime.now()
        iteration = 0
        
        logger.info("Starting continuous loop...")
        
        try:
            while True:
                if max_iterations and iteration >= max_iterations:
                    break
                
                iteration += 1
                logger.info(f"=== Iteration {iteration} ===")
                
                # Decide if we should retrain
                time_since_retrain = datetime.now() - last_retrain
                should_retrain = time_since_retrain.days >= retrain_frequency_days
                
                # Update indicator
                df_features = self.update_once(feature_cols, retrain=should_retrain)
                
                if should_retrain:
                    last_retrain = datetime.now()
                
                # Save opinion to CSV
                if output_file:
                    opinion_df = pd.DataFrame({
                        'timestamp': df_features.index,
                        'opinion': df_features['opinion'],
                        'price': df_features['price']
                    })
                    opinion_df.to_csv(output_file, index=False)
                    logger.info(f"Saved opinion to {output_file}")
                
                # Save checkpoint
                if save_checkpoints:
                    time_since_checkpoint = datetime.now() - last_checkpoint
                    if time_since_checkpoint.days >= checkpoint_frequency_days:
                        checkpoint_path = Path(self.config.get('models_dir', 'models')) / \
                                        f"checkpoint_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pkl"
                        self.model_trainer.save(checkpoint_path)
                        last_checkpoint = datetime.now()
                        logger.info(f"Saved checkpoint to {checkpoint_path}")
                
                # Wait before next update
                if max_iterations is None:  # Only sleep if running indefinitely
                    sleep_seconds = update_frequency_hours * 3600
                    logger.info(f"Sleeping for {sleep_seconds/3600:.1f} hours until next update...")
                    time.sleep(sleep_seconds)
                
        except KeyboardInterrupt:
            logger.info("Continuous loop interrupted by user")
        except Exception as e:
            logger.error(f"Error in continuous loop: {e}", exc_info=True)
            raise
        
        logger.info("Continuous loop ended")

