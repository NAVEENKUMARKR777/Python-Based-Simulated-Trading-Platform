"""
Market Data Generator
Generates synthetic price data using random walk simulation
Supports both streaming and batch modes
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Iterator, Optional
import time


class MarketDataGenerator:
    """Generates synthetic market price data using geometric Brownian motion (random walk)"""
    
    def __init__(
        self,
        initial_price: float = 100.0,
        volatility: float = 0.02,
        drift: float = 0.0001,
        seed: Optional[int] = None
    ):
        """
        Initialize the market data generator
        
        Args:
            initial_price: Starting price for the asset
            volatility: Volatility parameter (standard deviation of returns)
            drift: Drift parameter (expected return per time step)
            seed: Random seed for reproducibility
        """
        self.initial_price = initial_price
        self.volatility = volatility
        self.drift = drift
        self.current_price = initial_price
        self.current_time = datetime.now()
        self.rng = np.random.default_rng(seed)
        
    def generate_next_price(self) -> float:
        """Generate the next price using geometric Brownian motion"""
        # Random shock
        shock = self.rng.normal(0, self.volatility)
        # Calculate new price
        self.current_price *= np.exp(self.drift + shock)
        return self.current_price
    
    def generate_batch(
        self,
        num_points: int,
        start_time: Optional[datetime] = None,
        time_interval: timedelta = timedelta(seconds=1)
    ) -> pd.DataFrame:
        """
        Generate a batch of price data
        
        Args:
            num_points: Number of data points to generate
            start_time: Starting time (defaults to now)
            time_interval: Time between data points
            
        Returns:
            DataFrame with columns: timestamp, price, volume
        """
        if start_time is None:
            start_time = datetime.now()
        
        prices = []
        timestamps = []
        volumes = []
        
        current_price = self.initial_price
        current_time = start_time
        
        for _ in range(num_points):
            # Generate price
            shock = self.rng.normal(0, self.volatility)
            current_price *= np.exp(self.drift + shock)
            
            # Generate volume (random between 100 and 10000)
            volume = self.rng.integers(100, 10000)
            
            prices.append(current_price)
            timestamps.append(current_time)
            volumes.append(volume)
            
            current_time += time_interval
        
        df = pd.DataFrame({
            'timestamp': timestamps,
            'price': prices,
            'volume': volumes
        })
        
        return df
    
    def stream_data(
        self,
        interval: float = 1.0,
        max_points: Optional[int] = None
    ) -> Iterator[dict]:
        """
        Stream market data continuously
        
        Args:
            interval: Time between data points in seconds
            max_points: Maximum number of points to generate (None for infinite)
            
        Yields:
            Dictionary with timestamp, price, and volume
        """
        count = 0
        while max_points is None or count < max_points:
            price = self.generate_next_price()
            volume = self.rng.integers(100, 10000)
            
            data_point = {
                'timestamp': datetime.now(),
                'price': price,
                'volume': volume
            }
            
            yield data_point
            count += 1
            time.sleep(interval)
    
    def reset(self):
        """Reset the generator to initial state"""
        self.current_price = self.initial_price
        self.current_time = datetime.now()


class MultiAssetDataGenerator:
    """Generates market data for multiple assets"""
    
    def __init__(
        self,
        assets: dict[str, dict],
        seed: Optional[int] = None
    ):
        """
        Initialize multi-asset data generator
        
        Args:
            assets: Dictionary mapping asset names to their parameters
                   e.g., {'AAPL': {'initial_price': 150, 'volatility': 0.02}, ...}
            seed: Random seed for reproducibility
        """
        self.generators = {}
        self.asset_names = list(assets.keys())
        
        for asset_name, params in assets.items():
            self.generators[asset_name] = MarketDataGenerator(
                initial_price=params.get('initial_price', 100.0),
                volatility=params.get('volatility', 0.02),
                drift=params.get('drift', 0.0001),
                seed=seed
            )
    
    def generate_batch(
        self,
        num_points: int,
        start_time: Optional[datetime] = None,
        time_interval: timedelta = timedelta(seconds=1)
    ) -> pd.DataFrame:
        """Generate batch data for all assets"""
        all_data = []
        
        for asset_name, generator in self.generators.items():
            df = generator.generate_batch(num_points, start_time, time_interval)
            df['asset'] = asset_name
            all_data.append(df)
        
        return pd.concat(all_data, ignore_index=True)
    
    def stream_data(
        self,
        interval: float = 1.0,
        max_points: Optional[int] = None
    ) -> Iterator[dict]:
        """Stream data for all assets"""
        count = 0
        while max_points is None or count < max_points:
            data_batch = {}
            for asset_name, generator in self.generators.items():
                price = generator.generate_next_price()
                volume = generator.rng.integers(100, 10000)
                data_batch[asset_name] = {
                    'timestamp': datetime.now(),
                    'price': price,
                    'volume': volume
                }
            
            yield data_batch
            count += 1
            time.sleep(interval)
    
    def reset(self):
        """Reset all generators"""
        for generator in self.generators.values():
            generator.reset()

