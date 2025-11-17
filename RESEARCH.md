# Research Notes

This document summarizes the research and design rationale behind the simulated trading platform.

## 1. Market Data Modeling
- **Random Walk (Geometric Brownian Motion)**  
  Adopted because it captures key properties of asset prices: log-normal distribution, drift, and volatility. The discrete form `S(t+Δt) = S(t) * exp((μ - 0.5σ²)Δt + σ√Δt * ε)` ensures strictly positive prices and easy parameterization.
- **Volume Simulation**  
  Simplified using discrete uniform sampling between 100 and 10,000 units. This keeps the focus on price-driven strategies while still providing data for volume-aware extensions.
- **Streaming vs. Batch**  
  Both modes share the same stochastic process to guarantee consistent behavior during backtests and live simulations. Streaming uses `time.sleep(interval)` to approximate real-time ticks, whereas batch generation returns a pandas DataFrame for efficient iteration.

## 2. Strategy Research
- **Moving Average Crossover**  
  A classic trend-following approach studied extensively in technical analysis literature. Using a 10-period fast MA and 30-period slow MA offers a balance between responsiveness and noise reduction. Signals trigger on golden/death cross events.
- **Momentum Strategy**  
  Inspired by academic evidence (Jegadeesh & Titman, 1993) showing medium-term momentum in equities. Implementation computes percentage change over a configurable lookback window (default 20 periods) and applies symmetric thresholds (±2%).
- **Position Sizing**  
  Default sizing uses 10% of current portfolio value per signal to reflect proportional risk allocation. The strategy checks latest known price from the portfolio or history to avoid stale quotes.

## 3. Portfolio & Risk Tracking
- **P&L Accounting**  
  Realized P&L recorded at trade time; unrealized P&L derived from current mark-to-market value. Closing a position removes it from the holdings dictionary to keep exposure reports accurate.
- **Exposure Metrics**  
  Chosen to support both per-asset and aggregate views, facilitating future risk measures (e.g., sector exposure, beta). Market value serves as the base metric because it responds instantaneously to price updates.
- **Order Management**  
  Limit orders enforce price constraints before execution, and partial fills are enabled when capital or inventory is insufficient. This mirrors real-world trading constraints and prevents negative cash or short balances.

## 4. Simulation Modes
- **Backtest Mode**  
  Operates on batch data to ensure reproducibility. Display intervals allow periodic inspection without overwhelming the console.
- **Live Mode**  
  Streams data indefinitely (or up to `max_points`). Status updates occur every N ticks to emulate dashboard refreshes.

## 5. Extensibility Considerations
- **Strategy Base Class**  
  Encapsulates shared history storage (`price_history`, `timestamp_history`). Future strategies can focus solely on signal logic by subclassing.
- **Data Generator Abstraction**  
  `MultiAssetDataGenerator` can be replaced with adapters for real APIs, as the trading engine consumes a consistent dictionary format.
- **Risk Metrics**  
  The current architecture allows plug-in metrics (e.g., Sharpe ratio, max drawdown) by operating on existing portfolio state and trade logs.

## 6. Future Research Directions
- **Transaction Costs & Slippage**  
  Introduce spread modeling and per-trade commissions to make results more realistic.
- **Advanced Position Sizing**  
  Explore Kelly criterion, volatility targeting, or risk-parity allocation.
- **Machine Learning Strategies**  
  Integrate feature pipelines (technical indicators, sentiment) feeding ML models for signal generation.
- **Persistence & Analytics**  
  Persist trade logs to a database for deeper analytics and visualization dashboards.

These notes provide context for design choices and highlight areas for future experimentation.

