# Python-Based Simulated Trading Platform

A fully self-contained trading simulation system that demonstrates algorithmic trading, data handling, and performance tracking.

## Features

### 1. Market Data Generation
- **Synthetic Price Data Generator**: Creates realistic market data using geometric Brownian motion (random walk)
- **Streaming & Batch Modes**: Supports both real-time streaming and batch data generation
- **Multi-Asset Support**: Can generate data for multiple assets simultaneously
- **Configurable Parameters**: Adjustable volatility, drift, and initial prices

### 2. Trading Engine
- **Strategy Execution**: Processes market data and executes buy/sell orders based on trading logic
- **Multiple Strategies**:
  - **Moving Average Crossover**: Uses fast and slow moving averages to generate signals
  - **Momentum Strategy**: Trades based on price momentum over a lookback period
- **Order Management**: Supports market and limit orders
- **Accurate Trade Execution**: Simulates realistic trade execution with position tracking

### 3. Portfolio & Risk Tracking
- **Real-time P&L Tracking**:
  - **Unrealized P&L**: Profit/loss of open positions
  - **Realized P&L**: Profit/loss from closed trades
  - **Total P&L**: Combined realized and unrealized P&L
- **Portfolio Exposure**:
  - Per-asset exposure tracking
  - Total portfolio exposure
  - Position-level details (quantity, entry price, current price, market value)
- **Trade Statistics**: Win/loss ratios, average win/loss amounts

## Installation

1. Clone or download this repository

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Backtest
Run a backtest simulation with default settings:
```bash
python main.py --mode backtest
```

### Custom Backtest
Run a backtest with custom parameters:
```bash
python main.py --mode backtest --strategy ma --cash 100000 --points 2000
```

### Live Trading Simulation
Run a live trading simulation:
```bash
python main.py --mode live --strategy momentum --interval 0.5
```

### Command Line Options

- `--mode`: Trading mode - `backtest` or `live` (default: `backtest`)
- `--strategy`: Trading strategy - `ma` (moving average) or `momentum` (default: `ma`)
- `--cash`: Initial cash balance (default: 100000.0)
- `--points`: Number of data points for backtest (default: 1000)
- `--interval`: Time interval between data points in seconds for live mode (default: 1.0)
- `--max-points`: Maximum number of points for live mode, None for infinite (default: None)

## Architecture

### Components

1. **market_data.py**: Market data generation module
   - `MarketDataGenerator`: Single asset data generator
   - `MultiAssetDataGenerator`: Multi-asset data generator

2. **portfolio.py**: Portfolio management module
   - `Portfolio`: Manages positions, orders, and trades
   - `Position`: Tracks individual asset positions
   - `Trade`: Records completed trades
   - `Order`: Represents trading orders

3. **trading_engine.py**: Trading strategy and execution engine
   - `TradingStrategy`: Base class for trading strategies
   - `MovingAverageStrategy`: MA crossover strategy
   - `MomentumStrategy`: Momentum-based strategy
   - `TradingEngine`: Executes strategies and processes market data

4. **main.py**: Main application
   - `TradingPlatform`: Integrates all components
   - Command-line interface
   - Real-time status display

## Example Output

```
================================================================================
PORTFOLIO STATUS - 2024-01-15 10:30:45
================================================================================

Portfolio Value: $105,234.56
Cash: $45,123.45
Total Exposure: $60,111.11

P&L Summary:
  Realized P&L: $2,345.67
  Unrealized P&L: $1,234.56
  Total P&L: $3,580.23
  Return: 3.58%

Open Positions:
Asset          Quantity     Entry Price  Current Price  Market Value    Unrealized P&L  P&L %    
----------------------------------------------------------------------------------------------------
ASSET         150.00       $98.50       $100.50       $15,075.00     $300.00        1.52%    

Portfolio Exposure by Asset:
  ASSET: $15,075.00 (14.32%)

Trade Statistics:
  Total Trades: 12
  Winning Trades: 7
  Losing Trades: 5
  Average Win: $450.25
  Average Loss: $-234.50
================================================================================
```

## Strategy Details

### Moving Average Crossover
- **Fast Period**: 10 (default)
- **Slow Period**: 30 (default)
- **Signal**: 
  - BUY when fast MA crosses above slow MA (golden cross)
  - SELL when fast MA crosses below slow MA (death cross)

### Momentum Strategy
- **Lookback Period**: 20 (default)
- **Momentum Threshold**: 2% (default)
- **Signal**:
  - BUY when momentum > threshold
  - SELL when momentum < -threshold

## Customization

You can easily extend the platform by:

1. **Adding New Strategies**: Inherit from `TradingStrategy` and implement `get_signal()` method
2. **Custom Data Sources**: Replace `MarketDataGenerator` with real market data feeds
3. **Additional Risk Metrics**: Extend `Portfolio` class with new risk calculations
4. **Multi-Asset Trading**: Use `MultiAssetDataGenerator` and configure multiple assets

## Requirements

- Python 3.8+
- numpy >= 1.24.0
- pandas >= 2.0.0

## Diagram

<img width="3952" height="3226" alt="image" src="https://github.com/user-attachments/assets/ec8bfa85-212e-4d60-92b6-6179261e8e91" />


## License

This project is provided as-is for educational and demonstration purposes.

