"""
Backtesting engine for smart money indicator
"""
import pandas as pd
import numpy as np
from typing import Dict, Tuple
import logging

logger = logging.getLogger(__name__)


class BacktestEngine:
    """Backtests trading strategy based on smart money opinion"""
    
    def __init__(self, config: Dict):
        self.config = config
        
    def backtest_strategy(
        self,
        df: pd.DataFrame,
        opinion_col: str = 'opinion'
    ) -> pd.DataFrame:
        """
        Backtest simple strategy:
        - opinion > long_threshold → long
        - opinion < flat_threshold → flat
        """
        strategy_config = self.config.get('strategy_config', {})
        long_threshold = strategy_config.get('long_threshold', 60)
        flat_threshold = strategy_config.get('flat_threshold', 40)
        
        result_df = df.copy()
        
        # Generate positions
        result_df['position'] = 0
        result_df.loc[result_df[opinion_col] > long_threshold, 'position'] = 1
        result_df.loc[result_df[opinion_col] < flat_threshold, 'position'] = 0
        
        # Forward fill position (maintain until signal changes)
        # Replace 0 with NaN only for forward fill, then fill remaining NaNs with 0
        result_df['position'] = result_df['position'].replace(0, np.nan)
        result_df['position'] = result_df['position'].ffill()
        result_df['position'] = result_df['position'].fillna(0)
        
        # Calculate returns
        result_df['price_ret'] = result_df['price'].pct_change(1)
        
        # Strategy returns (enter next bar after signal)
        result_df['strategy_ret'] = result_df['position'].shift(1) * result_df['price_ret']
        
        # Apply transaction costs
        transaction_cost = strategy_config.get('transaction_cost', 0.001)
        position_changes = (result_df['position'] != result_df['position'].shift(1)).astype(int)
        result_df['cost'] = position_changes * transaction_cost
        result_df['strategy_ret'] = result_df['strategy_ret'] - result_df['cost']
        
        # Equity curves
        result_df['equity_strategy'] = (1 + result_df['strategy_ret'].fillna(0)).cumprod()
        result_df['equity_hodl'] = (1 + result_df['price_ret'].fillna(0)).cumprod()
        
        return result_df
    
    def calculate_metrics(self, df: pd.DataFrame) -> Dict:
        """
        Calculate performance metrics
        """
        strategy_ret = df['strategy_ret'].dropna()
        hodl_ret = df['price_ret'].dropna()
        
        if len(strategy_ret) == 0:
            return {}
        
        # Returns
        total_return_strategy = df['equity_strategy'].iloc[-1] / df['equity_strategy'].iloc[0] - 1
        total_return_hodl = df['equity_hodl'].iloc[-1] / df['equity_hodl'].iloc[0] - 1
        
        # Annualized returns (assuming daily data)
        days = len(df)
        annualized_strategy = (1 + total_return_strategy) ** (365 / days) - 1
        annualized_hodl = (1 + total_return_hodl) ** (365 / days) - 1
        
        # Sharpe ratio (assuming daily returns)
        sharpe_strategy = np.sqrt(252) * strategy_ret.mean() / (strategy_ret.std() + 1e-8)
        sharpe_hodl = np.sqrt(252) * hodl_ret.mean() / (hodl_ret.std() + 1e-8)
        
        # Max drawdown
        equity_peak = df['equity_strategy'].expanding().max()
        drawdown = (df['equity_strategy'] - equity_peak) / equity_peak
        max_drawdown = drawdown.min()
        
        # Win rate
        wins = (strategy_ret > 0).sum()
        total_trades = (strategy_ret != 0).sum()
        win_rate = wins / (total_trades + 1e-8)
        
        metrics = {
            'total_return_strategy': total_return_strategy,
            'total_return_hodl': total_return_hodl,
            'annualized_return_strategy': annualized_strategy,
            'annualized_return_hodl': annualized_hodl,
            'sharpe_strategy': sharpe_strategy,
            'sharpe_hodl': sharpe_hodl,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'total_trades': int(total_trades),
        }
        
        return metrics
    
    def walk_forward_backtest(
        self,
        df: pd.DataFrame,
        trainer,
        feature_cols: list,
        train_window_days: int,
        test_window_days: int,
        step_days: int
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Walk-forward backtesting: continuously retrain and test
        
        Returns:
            - full results DataFrame with predictions
            - metrics DataFrame with performance per period
        """
        logger.info("Starting walk-forward backtest...")
        
        all_results = []
        metrics_list = []
        
        # Convert days to number of rows (assuming daily data)
        # This is approximate; adjust if using different timeframe
        total_days = len(df)
        
        start_idx = 0
        period = 0
        
        while start_idx + train_window_days + test_window_days < total_days:
            train_end = start_idx + train_window_days
            test_end = min(train_end + test_window_days, total_days)
            
            train_df = df.iloc[start_idx:train_end].copy()
            test_df = df.iloc[train_end:test_end].copy()
            
            if len(train_df) < train_window_days * 0.8:  # Need sufficient data
                break
            
            logger.info(
                f"Period {period}: Training on [{start_idx}:{train_end}], "
                f"Testing on [{train_end}:{test_end}]"
            )
            
            try:
                # Train on this window
                trainer.train(train_df, feature_cols)
                
                # Predict on test set
                test_df['opinion'] = trainer.predict(test_df, feature_cols)
                
                # Backtest on test set
                test_results = self.backtest_strategy(test_df)
                
                # Calculate metrics
                metrics = self.calculate_metrics(test_results)
                metrics['period'] = period
                metrics['train_start'] = train_df.index[0]
                metrics['train_end'] = train_df.index[-1]
                metrics['test_start'] = test_df.index[0]
                metrics['test_end'] = test_df.index[-1]
                
                all_results.append(test_results)
                metrics_list.append(metrics)
                
            except Exception as e:
                logger.error(f"Error in period {period}: {e}")
            
            # Move forward
            start_idx += step_days
            period += 1
        
        # Combine all results
        if not all_results:
            logger.warning("No backtest results generated")
            return pd.DataFrame(), pd.DataFrame()
        
        full_results = pd.concat(all_results)
        metrics_df = pd.DataFrame(metrics_list)
        
        logger.info(f"Walk-forward backtest completed: {len(metrics_df)} periods")
        
        return full_results, metrics_df

