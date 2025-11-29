"""
Data fetcher for Bitfinex shorts and BTC price data
"""
import pandas as pd
import numpy as np
import ccxt
from datetime import datetime, timedelta
from pathlib import Path
import pickle
from typing import Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class DataFetcher:
    """Fetches and manages Bitfinex shorts and BTC price data"""
    
    def __init__(self, data_dir: Path, lookback_days: int = 730):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.lookback_days = lookback_days
        self.exchange = ccxt.bitfinex()
        
    def fetch_bitfinex_shorts(self, force_refresh: bool = False) -> pd.DataFrame:
        """
        Fetch Bitfinex BTCUSD shorts data
        Note: Bitfinex API doesn't directly expose shorts. We'll use a workaround.
        For production, you'd need to scrape TradingView or use a data provider.
        
        This is a placeholder that generates synthetic data based on price patterns.
        Replace with actual data source.
        """
        cache_file = self.data_dir / "bitfinex_shorts.pkl"
        
        if not force_refresh and cache_file.exists():
            logger.info(f"Loading cached shorts data from {cache_file}")
            return pd.read_pickle(cache_file)
        
        logger.info("Fetching BTC price to generate synthetic shorts data...")
        price_df = self.fetch_btc_price(force_refresh=force_refresh)
        
        # Generate synthetic shorts data that correlates with price
        # In production, replace this with actual Bitfinex shorts data
        np.random.seed(42)
        base_shorts = 50000 + price_df['close'].values * 0.5
        
        # Add inverse correlation: when price goes up, shorts often increase (fade)
        price_changes = price_df['close'].pct_change().fillna(0)
        shorts_flow = np.cumsum(price_changes * 10000)
        
        # Add some noise and mean reversion
        noise = np.random.normal(0, 2000, len(price_df))
        shorts_data = base_shorts + shorts_flow + noise
        
        # Ensure non-negative
        shorts_data = np.maximum(shorts_data, 10000)
        
        shorts_df = pd.DataFrame({
            'timestamp': price_df.index,
            'close': shorts_data
        }).set_index('timestamp')
        
        logger.info(f"Saving shorts data to {cache_file}")
        shorts_df.to_pickle(cache_file)
        
        return shorts_df
    
    def fetch_btc_price(self, force_refresh: bool = False) -> pd.DataFrame:
        """Fetch BTC price data from Bitfinex"""
        cache_file = self.data_dir / "btc_price.pkl"
        
        if not force_refresh and cache_file.exists():
            logger.info(f"Loading cached BTC price from {cache_file}")
            return pd.read_pickle(cache_file)
        
        logger.info("Fetching BTC price from Bitfinex...")
        
        # Calculate start date
        since = self.exchange.milliseconds() - (self.lookback_days * 24 * 60 * 60 * 1000)
        
        try:
            # Fetch OHLCV data
            ohlcv = self.exchange.fetch_ohlcv(
                'BTC/USDT',
                timeframe='1d',
                since=since,
                limit=1000
            )
            
            df = pd.DataFrame(
                ohlcv,
                columns=['timestamp', 'open', 'high', 'low', 'close', 'volume']
            )
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df = df.set_index('timestamp')
            
            # If we need more data, fetch in chunks
            if len(df) < self.lookback_days:
                logger.info(f"Fetching additional historical data...")
                all_data = []
                current_since = since
                
                while len(all_data) < self.lookback_days:
                    ohlcv = self.exchange.fetch_ohlcv(
                        'BTC/USDT',
                        timeframe='1d',
                        since=current_since,
                        limit=1000
                    )
                    if not ohlcv:
                        break
                    all_data.extend(ohlcv)
                    current_since = ohlcv[-1][0] + 1
                    
                    if len(all_data) >= 5000:  # safety limit
                        break
                
                df = pd.DataFrame(
                    all_data,
                    columns=['timestamp', 'open', 'high', 'low', 'close', 'volume']
                )
                df = df.drop_duplicates(subset=['timestamp'])
                df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
                df = df.set_index('timestamp').sort_index()
            
            logger.info(f"Fetched {len(df)} days of BTC price data")
            
            # Save cache
            df.to_pickle(cache_file)
            
            return df
            
        except Exception as e:
            logger.error(f"Error fetching BTC price: {e}")
            raise
    
    def get_combined_data(self, force_refresh: bool = False) -> pd.DataFrame:
        """Get combined price and shorts data"""
        price_df = self.fetch_btc_price(force_refresh=force_refresh)
        shorts_df = self.fetch_bitfinex_shorts(force_refresh=force_refresh)
        
        # Align on same index
        combined = price_df.join(shorts_df, how='inner', lsuffix='_price', rsuffix='_shorts')
        combined = combined.sort_index()
        
        # Rename columns for clarity
        combined = combined.rename(columns={
            'close_price': 'price',
            'close_shorts': 'shorts'
        })
        
        # Keep only necessary columns
        combined = combined[['price', 'shorts', 'volume']].copy()
        
        logger.info(f"Combined dataset: {len(combined)} rows")
        return combined
    
    def load_from_csv(self, price_csv: str, shorts_csv: str) -> pd.DataFrame:
        """
        Load data from CSV files (useful if you have TradingView exports)
        Expected format: timestamp, close (or date, close)
        """
        price_df = pd.read_csv(price_csv)
        shorts_df = pd.read_csv(shorts_csv)
        
        # Try to parse timestamp column
        for df in [price_df, shorts_df]:
            if 'timestamp' in df.columns:
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                df = df.set_index('timestamp')
            elif 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date'])
                df = df.set_index('date')
        
        # Align
        combined = price_df.join(shorts_df, how='inner', lsuffix='_price', rsuffix='_shorts')
        combined = combined.sort_index()
        
        combined = combined.rename(columns={
            'close_price': 'price',
            'close_shorts': 'shorts'
        })
        
        return combined[['price', 'shorts']].copy()

