"""
Main entry point for BTC Smart Money Bullishness Indicator
"""
import argparse
import logging
import sys
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from config import *
from src.data.fetcher import DataFetcher
from src.features.engineering import FeatureEngineer
from src.model.trainer import ModelTrainer
from src.backtest.engine import BacktestEngine
from src.indicator.continuous import ContinuousIndicator

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('smart_money.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def train_once():
    """Train model once and save"""
    logger.info("=== Training Mode ===")
    
    # Initialize components
    fetcher = DataFetcher(RAW_DATA_DIR, DATA_LOOKBACK_DAYS)
    engineer = FeatureEngineer(FEATURE_CONFIG)
    trainer = ModelTrainer({'training_config': TRAINING_CONFIG, 'model_config': MODEL_CONFIG})
    
    # Fetch and process data
    logger.info("Fetching data...")
    df = fetcher.get_combined_data(force_refresh=False)
    
    logger.info("Creating features...")
    df_features = engineer.create_all_features(df)
    
    # Get feature columns
    feature_cols = [c for c in df_features.columns 
                   if c not in ['price', 'shorts', 'volume']]
    logger.info(f"Using {len(feature_cols)} features")
    
    # Split train/test
    split_ratio = TRAINING_CONFIG['train_split_ratio']
    split_idx = int(len(df_features) * split_ratio)
    train_df = df_features.iloc[:split_idx].copy()
    test_df = df_features.iloc[split_idx:].copy()
    
    # Train
    logger.info(f"Training on {len(train_df)} samples...")
    train_pred, train_actual = trainer.train(train_df, feature_cols)
    
    # Test
    logger.info(f"Testing on {len(test_df)} samples...")
    test_pred = trainer.predict(test_df, feature_cols)
    
    # Prepare target for test comparison
    test_actual = trainer.prepare_target(test_df, feature_cols)
    test_df['opinion'] = test_pred
    test_df['target'] = test_actual
    
    # Save model
    model_path = MODELS_DIR / "smart_money_model.pkl"
    trainer.save(model_path)
    logger.info(f"Model saved to {model_path}")
    
    # Save predictions
    results_path = RESULTS_DIR / "train_results.csv"
    results_df = pd.DataFrame({
        'timestamp': test_df.index,
        'price': test_df['price'],
        'opinion': test_df['opinion'],
        'target': test_df['target']
    })
    results_df.to_csv(results_path, index=False)
    logger.info(f"Results saved to {results_path}")
    
    # Plot
    plot_path = RESULTS_DIR / "train_predictions.png"
    plt.figure(figsize=(14, 8))
    plt.plot(test_df.index, test_df['opinion'], label='Predicted Opinion', alpha=0.7)
    plt.plot(test_df.index, test_df['target'], label='Actual Target', alpha=0.7)
    plt.axhline(y=50, color='r', linestyle='--', alpha=0.3, label='Neutral (50)')
    plt.xlabel('Date')
    plt.ylabel('Smart Money Opinion (0-100)')
    plt.title('Model Predictions vs Actual Target')
    plt.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(plot_path)
    logger.info(f"Plot saved to {plot_path}")
    plt.close()
    
    logger.info("Training complete!")


def backtest():
    """Run backtest"""
    logger.info("=== Backtesting Mode ===")
    
    # Initialize components
    fetcher = DataFetcher(RAW_DATA_DIR, DATA_LOOKBACK_DAYS)
    engineer = FeatureEngineer(FEATURE_CONFIG)
    trainer = ModelTrainer({'training_config': TRAINING_CONFIG, 'model_config': MODEL_CONFIG})
    backtester = BacktestEngine({'strategy_config': STRATEGY_CONFIG})
    
    # Fetch and process data
    logger.info("Fetching data...")
    df = fetcher.get_combined_data(force_refresh=False)
    
    logger.info("Creating features...")
    df_features = engineer.create_all_features(df)
    
    # Get feature columns
    feature_cols = [c for c in df_features.columns 
                   if c not in ['price', 'shorts', 'volume']]
    
    # Simple backtest: train on first 70%, test on last 30%
    split_ratio = TRAINING_CONFIG['train_split_ratio']
    split_idx = int(len(df_features) * split_ratio)
    train_df = df_features.iloc[:split_idx].copy()
    test_df = df_features.iloc[split_idx:].copy()
    
    # Train
    logger.info(f"Training on {len(train_df)} samples...")
    trainer.train(train_df, feature_cols)
    
    # Predict on test set
    logger.info(f"Predicting on {len(test_df)} samples...")
    test_df['opinion'] = trainer.predict(test_df, feature_cols)
    
    # Backtest strategy
    logger.info("Running backtest...")
    results = backtester.backtest_strategy(test_df)
    
    # Calculate metrics
    metrics = backtester.calculate_metrics(results)
    
    logger.info("\n=== Backtest Metrics ===")
    for key, value in metrics.items():
        logger.info(f"{key}: {value:.4f}")
    
    # Save results
    results_path = RESULTS_DIR / "backtest_results.csv"
    results.to_csv(results_path)
    logger.info(f"Results saved to {results_path}")
    
    # Save metrics
    metrics_path = RESULTS_DIR / "backtest_metrics.txt"
    with open(metrics_path, 'w') as f:
        for key, value in metrics.items():
            f.write(f"{key}: {value:.4f}\n")
    
    # Plot equity curves
    plot_path = RESULTS_DIR / "backtest_equity.png"
    plt.figure(figsize=(14, 8))
    plt.plot(results.index, results['equity_strategy'], label='Strategy', linewidth=2)
    plt.plot(results.index, results['equity_hodl'], label='Buy & Hold', linewidth=2, alpha=0.7)
    plt.xlabel('Date')
    plt.ylabel('Equity')
    plt.title('Backtest: Strategy vs Buy & Hold')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(plot_path)
    logger.info(f"Equity curve saved to {plot_path}")
    plt.close()
    
    # Plot opinion and price
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), sharex=True)
    
    ax1.plot(results.index, results['price'], label='BTC Price', color='black', linewidth=1)
    ax1.set_ylabel('Price (USD)')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    ax2.plot(results.index, results['opinion'], label='Smart Money Opinion', color='blue', alpha=0.7)
    ax2.axhline(y=60, color='g', linestyle='--', alpha=0.5, label='Long Threshold')
    ax2.axhline(y=40, color='r', linestyle='--', alpha=0.5, label='Flat Threshold')
    ax2.fill_between(results.index, 40, 60, alpha=0.1, color='gray')
    ax2.set_ylabel('Opinion (0-100)')
    ax2.set_xlabel('Date')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    ax2.set_ylim(0, 100)
    
    plt.xticks(rotation=45)
    plt.tight_layout()
    plot_path2 = RESULTS_DIR / "backtest_opinion_price.png"
    plt.savefig(plot_path2)
    logger.info(f"Opinion/price plot saved to {plot_path2}")
    plt.close()
    
    logger.info("Backtest complete!")


def run_continuous():
    """Run continuous training loop"""
    logger.info("=== Continuous Mode ===")
    
    # Initialize components
    fetcher = DataFetcher(RAW_DATA_DIR, DATA_LOOKBACK_DAYS)
    engineer = FeatureEngineer(FEATURE_CONFIG)
    trainer = ModelTrainer({
        'training_config': TRAINING_CONFIG,
        'model_config': MODEL_CONFIG,
        'backtest_config': BACKTEST_CONFIG
    })
    backtester = BacktestEngine({'strategy_config': STRATEGY_CONFIG})
    
    # Create continuous indicator
    continuous = ContinuousIndicator(
        fetcher,
        engineer,
        trainer,
        backtester,
        {
            'training_config': TRAINING_CONFIG,
            'continuous_config': CONTINUOUS_CONFIG,
            'models_dir': MODELS_DIR
        }
    )
    
    # Initialize
    df_features, feature_cols = continuous.initialize(force_refresh=False)
    
    # Output file for opinions
    opinion_file = RESULTS_DIR / "smartmoney_opinion.csv"
    
    # Run continuous loop
    logger.info("Starting continuous loop (press Ctrl+C to stop)...")
    continuous.run_continuous(
        feature_cols=feature_cols,
        output_file=opinion_file,
        max_iterations=None  # Run indefinitely
    )


def walk_forward_backtest():
    """Run walk-forward backtest"""
    logger.info("=== Walk-Forward Backtesting Mode ===")
    
    # Initialize components
    fetcher = DataFetcher(RAW_DATA_DIR, DATA_LOOKBACK_DAYS)
    engineer = FeatureEngineer(FEATURE_CONFIG)
    trainer = ModelTrainer({
        'training_config': TRAINING_CONFIG,
        'model_config': MODEL_CONFIG,
        'backtest_config': BACKTEST_CONFIG
    })
    backtester = BacktestEngine({'strategy_config': STRATEGY_CONFIG})
    
    # Fetch and process data
    logger.info("Fetching data...")
    df = fetcher.get_combined_data(force_refresh=False)
    
    logger.info("Creating features...")
    df_features = engineer.create_all_features(df)
    
    # Get feature columns
    feature_cols = [c for c in df_features.columns 
                   if c not in ['price', 'shorts', 'volume']]
    
    # Run walk-forward backtest
    results, metrics_df = backtester.walk_forward_backtest(
        df_features,
        trainer,
        feature_cols,
        train_window_days=BACKTEST_CONFIG['train_window_days'],
        test_window_days=BACKTEST_CONFIG['test_window_days'],
        step_days=BACKTEST_CONFIG['step_days']
    )
    
    if len(results) > 0:
        # Save results
        results_path = RESULTS_DIR / "walk_forward_results.csv"
        results.to_csv(results_path)
        logger.info(f"Results saved to {results_path}")
        
        # Save metrics
        metrics_path = RESULTS_DIR / "walk_forward_metrics.csv"
        metrics_df.to_csv(metrics_path, index=False)
        logger.info(f"Metrics saved to {metrics_path}")
        
        # Summary stats
        logger.info("\n=== Walk-Forward Summary ===")
        logger.info(f"Total periods: {len(metrics_df)}")
        logger.info(f"Avg Sharpe: {metrics_df['sharpe_strategy'].mean():.4f}")
        logger.info(f"Avg Return: {metrics_df['total_return_strategy'].mean():.4f}")
        logger.info(f"Avg Max Drawdown: {metrics_df['max_drawdown'].mean():.4f}")
        
        # Plot equity curve
        plot_path = RESULTS_DIR / "walk_forward_equity.png"
        plt.figure(figsize=(14, 8))
        plt.plot(results.index, results['equity_strategy'], label='Strategy', linewidth=2)
        plt.plot(results.index, results['equity_hodl'], label='Buy & Hold', linewidth=2, alpha=0.7)
        plt.xlabel('Date')
        plt.ylabel('Equity')
        plt.title('Walk-Forward Backtest: Strategy vs Buy & Hold')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(plot_path)
        logger.info(f"Equity curve saved to {plot_path}")
        plt.close()
    
    logger.info("Walk-forward backtest complete!")


def main():
    parser = argparse.ArgumentParser(description='BTC Smart Money Bullishness Indicator')
    parser.add_argument(
        '--mode',
        type=str,
        choices=['train', 'backtest', 'continuous', 'walk-forward'],
        default='train',
        help='Mode to run: train once, backtest, continuous loop, or walk-forward backtest'
    )
    
    args = parser.parse_args()
    
    if args.mode == 'train':
        train_once()
    elif args.mode == 'backtest':
        backtest()
    elif args.mode == 'continuous':
        run_continuous()
    elif args.mode == 'walk-forward':
        walk_forward_backtest()
    else:
        logger.error(f"Unknown mode: {args.mode}")


if __name__ == "__main__":
    main()

