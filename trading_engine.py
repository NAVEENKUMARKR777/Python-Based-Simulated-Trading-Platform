"""
Trading Engine
Implements trading strategies and executes trades
"""

from typing import Dict, List, Optional
from datetime import datetime
import pandas as pd
import numpy as np
from portfolio import Portfolio, Order, OrderSide, OrderType
from market_data import MarketDataGenerator, MultiAssetDataGenerator


class TradingStrategy:
    """Base class for trading strategies"""
    
    def __init__(self, name: str):
        self.name = name
        self.price_history: Dict[str, List[float]] = {}
        self.timestamp_history: Dict[str, List[datetime]] = {}
    
    def update(self, asset: str, price: float, timestamp: datetime):
        """Update strategy with new price data"""
        if asset not in self.price_history:
            self.price_history[asset] = []
            self.timestamp_history[asset] = []
        
        self.price_history[asset].append(price)
        self.timestamp_history[asset].append(timestamp)
    
    def get_signal(self, asset: str) -> Optional[OrderSide]:
        """
        Get trading signal for an asset
        
        Returns:
            OrderSide.BUY, OrderSide.SELL, or None (no signal)
        """
        raise NotImplementedError
    
    def get_position_size(self, asset: str, portfolio: Portfolio) -> float:
        """
        Calculate position size for a signal
        
        Args:
            asset: Asset symbol
            portfolio: Current portfolio state
            
        Returns:
            Quantity to trade
        """
        # Default: use 10% of portfolio value per trade
        portfolio_value = portfolio.get_portfolio_value()
        if portfolio_value == 0:
            return 0.0
        
        current_price = portfolio.positions.get(asset, None)
        if current_price is None:
            # Use last known price from history
            if asset in self.price_history and len(self.price_history[asset]) > 0:
                current_price = self.price_history[asset][-1]
            else:
                return 0.0
        else:
            current_price = current_price.current_price
        
        if current_price == 0:
            return 0.0
        
        trade_value = portfolio_value * 0.1  # 10% of portfolio
        return trade_value / current_price


class MovingAverageStrategy(TradingStrategy):
    """Moving Average Crossover Strategy"""
    
    def __init__(
        self,
        fast_period: int = 10,
        slow_period: int = 30,
        name: str = "MA_Crossover"
    ):
        super().__init__(name)
        self.fast_period = fast_period
        self.slow_period = slow_period
        self.positions: Dict[str, str] = {}  # Track current position per asset
    
    def get_signal(self, asset: str) -> Optional[OrderSide]:
        """Generate signal based on moving average crossover"""
        if asset not in self.price_history:
            return None
        
        prices = self.price_history[asset]
        if len(prices) < self.slow_period:
            return None
        
        # Calculate moving averages
        fast_ma = np.mean(prices[-self.fast_period:])
        slow_ma = np.mean(prices[-self.slow_period:])
        
        # Previous values for crossover detection
        if len(prices) < self.slow_period + 1:
            return None
        
        prev_fast_ma = np.mean(prices[-self.fast_period-1:-1])
        prev_slow_ma = np.mean(prices[-self.slow_period-1:-1])
        
        current_position = self.positions.get(asset, "NONE")
        
        # Golden cross: fast MA crosses above slow MA -> BUY
        if prev_fast_ma <= prev_slow_ma and fast_ma > slow_ma:
            if current_position != "LONG":
                self.positions[asset] = "LONG"
                return OrderSide.BUY
        
        # Death cross: fast MA crosses below slow MA -> SELL
        if prev_fast_ma >= prev_slow_ma and fast_ma < slow_ma:
            if current_position == "LONG":
                self.positions[asset] = "NONE"
                return OrderSide.SELL
        
        return None


class MomentumStrategy(TradingStrategy):
    """Momentum-based trading strategy"""
    
    def __init__(
        self,
        lookback_period: int = 20,
        momentum_threshold: float = 0.02,
        name: str = "Momentum"
    ):
        super().__init__(name)
        self.lookback_period = lookback_period
        self.momentum_threshold = momentum_threshold
        self.positions: Dict[str, str] = {}
    
    def get_signal(self, asset: str) -> Optional[OrderSide]:
        """Generate signal based on momentum"""
        if asset not in self.price_history:
            return None
        
        prices = self.price_history[asset]
        if len(prices) < self.lookback_period + 1:
            return None
        
        # Calculate momentum (rate of change)
        current_price = prices[-1]
        past_price = prices[-self.lookback_period-1]
        momentum = (current_price - past_price) / past_price
        
        current_position = self.positions.get(asset, "NONE")
        
        # Strong positive momentum -> BUY
        if momentum > self.momentum_threshold:
            if current_position != "LONG":
                self.positions[asset] = "LONG"
                return OrderSide.BUY
        
        # Strong negative momentum -> SELL
        if momentum < -self.momentum_threshold:
            if current_position == "LONG":
                self.positions[asset] = "NONE"
                return OrderSide.SELL
        
        return None


class TradingEngine:
    """Main trading engine that executes strategies"""
    
    def __init__(
        self,
        portfolio: Portfolio,
        strategy: TradingStrategy,
        data_generator: MarketDataGenerator
    ):
        """
        Initialize trading engine
        
        Args:
            portfolio: Portfolio to trade with
            strategy: Trading strategy to use
            data_generator: Market data generator
        """
        self.portfolio = portfolio
        self.strategy = strategy
        self.data_generator = data_generator
        self.running = False
    
    def process_market_data(self, data: Dict[str, dict]):
        """
        Process incoming market data and execute trades
        
        Args:
            data: Dictionary of market data (can be single asset or multi-asset)
        """
        # Handle both single asset and multi-asset data
        if 'timestamp' in data and 'price' in data:
            # Single asset format
            asset = "ASSET"  # Default asset name
            self._process_single_asset(asset, data)
        else:
            # Multi-asset format
            for asset, market_data in data.items():
                self._process_single_asset(asset, market_data)
    
    def _process_single_asset(self, asset: str, market_data: dict):
        """Process market data for a single asset"""
        price = market_data['price']
        timestamp = market_data['timestamp']
        
        # Update strategy with new price
        self.strategy.update(asset, price, timestamp)
        
        # Update portfolio prices
        self.portfolio.update_prices({asset: price})
        
        # Get trading signal
        signal = self.strategy.get_signal(asset)
        
        if signal is not None:
            # Calculate position size
            quantity = self.strategy.get_position_size(asset, self.portfolio)
            
            if quantity > 0:
                # Create and execute order
                order = self.portfolio.create_order(
                    asset=asset,
                    side=signal,
                    quantity=quantity,
                    order_type=OrderType.MARKET
                )
                
                # Execute order at current market price
                trade = self.portfolio.execute_order(order, price)
                
                if trade:
                    print(f"[{timestamp}] {signal.value} {quantity:.2f} {asset} @ {price:.2f}")
    
    def run_backtest(self, num_points: int = 1000):
        """
        Run backtest on historical data
        
        Args:
            num_points: Number of data points to generate
        """
        print(f"Running backtest with {num_points} data points...")
        
        # Generate batch data
        df = self.data_generator.generate_batch(num_points)
        
        # Process each data point
        for _, row in df.iterrows():
            data = {
                'timestamp': row['timestamp'],
                'price': row['price'],
                'volume': row['volume']
            }
            self.process_market_data(data)
        
        print("Backtest completed!")
    
    def run_live(self, interval: float = 1.0, max_points: Optional[int] = None):
        """
        Run live trading simulation
        
        Args:
            interval: Time between data points in seconds
            max_points: Maximum number of points (None for infinite)
        """
        self.running = True
        print(f"Starting live trading simulation...")
        
        try:
            for data_batch in self.data_generator.stream_data(interval, max_points):
                if not self.running:
                    break
                
                # Handle single asset stream
                if 'timestamp' in data_batch:
                    self.process_market_data(data_batch)
                else:
                    # Multi-asset stream
                    self.process_market_data(data_batch)
        
        except KeyboardInterrupt:
            print("\nTrading simulation stopped by user")
        finally:
            self.running = False
    
    def stop(self):
        """Stop the trading engine"""
        self.running = False

