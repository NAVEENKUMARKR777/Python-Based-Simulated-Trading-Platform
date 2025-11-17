"""
Main Application for Simulated Trading Platform
Integrates market data, trading engine, and portfolio tracking
"""

import time
from datetime import datetime
from typing import Optional
import argparse

from market_data import MarketDataGenerator, MultiAssetDataGenerator
from portfolio import Portfolio
from trading_engine import TradingEngine, MovingAverageStrategy, MomentumStrategy


class TradingPlatform:
    """Main trading platform application"""
    
    def __init__(
        self,
        initial_cash: float = 100000.0,
        strategy_type: str = "ma",
        assets: Optional[dict] = None
    ):
        """
        Initialize the trading platform
        
        Args:
            initial_cash: Starting cash balance
            strategy_type: "ma" for moving average, "momentum" for momentum strategy
            assets: Dictionary of assets to trade (None for single asset)
        """
        # Initialize portfolio
        self.portfolio = Portfolio(initial_cash=initial_cash)
        
        # Initialize data generator
        if assets is None:
            # Single asset
            self.data_generator = MarketDataGenerator(
                initial_price=100.0,
                volatility=0.02,
                drift=0.0001
            )
            self.asset_names = ["ASSET"]
        else:
            # Multi-asset
            self.data_generator = MultiAssetDataGenerator(assets)
            self.asset_names = list(assets.keys())
        
        # Initialize strategy
        if strategy_type.lower() == "ma":
            self.strategy = MovingAverageStrategy(fast_period=10, slow_period=30)
        elif strategy_type.lower() == "momentum":
            self.strategy = MomentumStrategy(lookback_period=20, momentum_threshold=0.02)
        else:
            raise ValueError(f"Unknown strategy type: {strategy_type}")
        
        # Initialize trading engine
        self.engine = TradingEngine(
            portfolio=self.portfolio,
            strategy=self.strategy,
            data_generator=self.data_generator
        )
    
    def display_status(self):
        """Display current portfolio status"""
        print("\n" + "="*80)
        print(f"PORTFOLIO STATUS - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)
        
        # Portfolio summary
        portfolio_value = self.portfolio.get_portfolio_value()
        cash = self.portfolio.cash
        total_pnl = self.portfolio.get_total_pnl()
        realized_pnl = self.portfolio.get_realized_pnl()
        unrealized_pnl = self.portfolio.get_unrealized_pnl()
        total_exposure = self.portfolio.get_total_exposure()
        
        print(f"\nPortfolio Value: ${portfolio_value:,.2f}")
        print(f"Cash: ${cash:,.2f}")
        print(f"Total Exposure: ${total_exposure:,.2f}")
        print(f"\nP&L Summary:")
        print(f"  Realized P&L: ${realized_pnl:,.2f}")
        print(f"  Unrealized P&L: ${unrealized_pnl:,.2f}")
        print(f"  Total P&L: ${total_pnl:,.2f}")
        print(f"  Return: {(total_pnl / self.portfolio.initial_cash) * 100:.2f}%")
        
        # Positions
        positions = self.portfolio.get_position_summary()
        if positions:
            print(f"\nOpen Positions:")
            print(f"{'Asset':<15} {'Quantity':<12} {'Entry Price':<12} {'Current Price':<15} "
                  f"{'Market Value':<15} {'Unrealized P&L':<15} {'P&L %':<10}")
            print("-" * 100)
            for asset, pos in positions.items():
                print(f"{asset:<15} {pos['quantity']:<12.2f} ${pos['avg_entry_price']:<11.2f} "
                      f"${pos['current_price']:<14.2f} ${pos['market_value']:<14.2f} "
                      f"${pos['unrealized_pnl']:<14.2f} {pos['unrealized_pnl_percent']:<9.2f}%")
        else:
            print("\nNo open positions")
        
        # Exposure breakdown
        exposure = self.portfolio.get_portfolio_exposure()
        if exposure:
            print(f"\nPortfolio Exposure by Asset:")
            for asset, value in exposure.items():
                pct = (value / portfolio_value) * 100 if portfolio_value > 0 else 0
                print(f"  {asset}: ${value:,.2f} ({pct:.2f}%)")
        
        # Trade statistics
        if self.portfolio.trades:
            print(f"\nTrade Statistics:")
            print(f"  Total Trades: {len(self.portfolio.trades)}")
            winning_trades = [t for t in self.portfolio.trades if t.realized_pnl > 0]
            losing_trades = [t for t in self.portfolio.trades if t.realized_pnl < 0]
            print(f"  Winning Trades: {len(winning_trades)}")
            print(f"  Losing Trades: {len(losing_trades)}")
            if winning_trades:
                avg_win = sum(t.realized_pnl for t in winning_trades) / len(winning_trades)
                print(f"  Average Win: ${avg_win:,.2f}")
            if losing_trades:
                avg_loss = sum(t.realized_pnl for t in losing_trades) / len(losing_trades)
                print(f"  Average Loss: ${avg_loss:,.2f}")
        
        print("="*80 + "\n")
    
    def run_backtest(self, num_points: int = 1000, display_interval: int = 100):
        """
        Run backtest simulation
        
        Args:
            num_points: Number of data points to simulate
            display_interval: Display status every N points
        """
        print("="*80)
        print("RUNNING BACKTEST SIMULATION")
        print("="*80)
        print(f"Initial Cash: ${self.portfolio.initial_cash:,.2f}")
        print(f"Strategy: {self.strategy.name}")
        print(f"Data Points: {num_points}")
        print("="*80 + "\n")
        
        # Generate batch data
        df = self.data_generator.generate_batch(num_points)
        
        # Process each data point
        for idx, row in df.iterrows():
            # Handle single asset or multi-asset data
            if 'asset' in df.columns:
                # Multi-asset format
                asset = row['asset']
                data = {
                    asset: {
                        'timestamp': row['timestamp'],
                        'price': row['price'],
                        'volume': row['volume']
                    }
                }
            else:
                # Single asset format
                asset = self.asset_names[0]
                data = {
                    asset: {
                        'timestamp': row['timestamp'],
                        'price': row['price'],
                        'volume': row['volume']
                    }
                }
            
            self.engine.process_market_data(data)
            
            # Display status periodically
            if (idx + 1) % display_interval == 0:
                self.display_status()
        
        # Final status
        print("\n" + "="*80)
        print("BACKTEST COMPLETED")
        print("="*80)
        self.display_status()
    
    def run_live(self, interval: float = 1.0, max_points: Optional[int] = None, display_interval: int = 10):
        """
        Run live trading simulation
        
        Args:
            interval: Time between data points in seconds
            max_points: Maximum number of points (None for infinite)
            display_interval: Display status every N points
        """
        print("="*80)
        print("RUNNING LIVE TRADING SIMULATION")
        print("="*80)
        print(f"Initial Cash: ${self.portfolio.initial_cash:,.2f}")
        print(f"Strategy: {self.strategy.name}")
        print(f"Update Interval: {interval} seconds")
        print("Press Ctrl+C to stop")
        print("="*80 + "\n")
        
        count = 0
        try:
            for data_batch in self.data_generator.stream_data(interval, max_points):
                # Handle single asset or multi-asset stream
                if 'timestamp' in data_batch:
                    # Single asset format - convert to multi-asset format
                    asset = self.asset_names[0]
                    data = {asset: data_batch}
                else:
                    data = data_batch
                
                self.engine.process_market_data(data)
                count += 1
                
                # Display status periodically
                if count % display_interval == 0:
                    self.display_status()
        
        except KeyboardInterrupt:
            print("\n\nSimulation stopped by user")
        finally:
            print("\n" + "="*80)
            print("FINAL STATUS")
            print("="*80)
            self.display_status()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Simulated Trading Platform')
    parser.add_argument('--mode', choices=['backtest', 'live'], default='backtest',
                       help='Trading mode: backtest or live')
    parser.add_argument('--strategy', choices=['ma', 'momentum'], default='ma',
                       help='Trading strategy: ma (moving average) or momentum')
    parser.add_argument('--cash', type=float, default=100000.0,
                       help='Initial cash balance')
    parser.add_argument('--points', type=int, default=1000,
                       help='Number of data points for backtest')
    parser.add_argument('--interval', type=float, default=1.0,
                       help='Time interval between data points (seconds) for live mode')
    parser.add_argument('--max-points', type=int, default=None,
                       help='Maximum number of points for live mode (None for infinite)')
    
    args = parser.parse_args()
    
    # Create platform
    platform = TradingPlatform(
        initial_cash=args.cash,
        strategy_type=args.strategy
    )
    
    # Run simulation
    if args.mode == 'backtest':
        platform.run_backtest(num_points=args.points)
    else:
        platform.run_live(interval=args.interval, max_points=args.max_points)


if __name__ == "__main__":
    main()

