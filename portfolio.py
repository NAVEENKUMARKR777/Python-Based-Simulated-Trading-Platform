"""
Portfolio Management System
Tracks positions, P&L, and portfolio exposure
"""

from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class OrderType(Enum):
    """Order types"""
    MARKET = "MARKET"
    LIMIT = "LIMIT"


class OrderSide(Enum):
    """Order sides"""
    BUY = "BUY"
    SELL = "SELL"


@dataclass
class Position:
    """Represents a position in an asset"""
    asset: str
    quantity: float
    avg_entry_price: float
    current_price: float = 0.0
    
    @property
    def market_value(self) -> float:
        """Current market value of the position"""
        return self.quantity * self.current_price
    
    @property
    def cost_basis(self) -> float:
        """Total cost basis of the position"""
        return self.quantity * self.avg_entry_price
    
    @property
    def unrealized_pnl(self) -> float:
        """Unrealized profit/loss"""
        return self.market_value - self.cost_basis
    
    @property
    def unrealized_pnl_percent(self) -> float:
        """Unrealized P&L as percentage"""
        if self.cost_basis == 0:
            return 0.0
        return (self.unrealized_pnl / self.cost_basis) * 100


@dataclass
class Trade:
    """Represents a completed trade"""
    trade_id: str
    asset: str
    side: OrderSide
    quantity: float
    price: float
    timestamp: datetime
    realized_pnl: float = 0.0


@dataclass
class Order:
    """Represents an order"""
    order_id: str
    asset: str
    side: OrderSide
    quantity: float
    order_type: OrderType
    limit_price: Optional[float] = None
    timestamp: datetime = field(default_factory=datetime.now)
    filled: bool = False
    filled_price: Optional[float] = None
    filled_quantity: float = 0.0


class Portfolio:
    """Manages portfolio positions, trades, and P&L"""
    
    def __init__(self, initial_cash: float = 100000.0):
        """
        Initialize portfolio
        
        Args:
            initial_cash: Starting cash balance
        """
        self.initial_cash = initial_cash
        self.cash = initial_cash
        self.positions: Dict[str, Position] = {}
        self.trades: List[Trade] = []
        self.orders: List[Order] = []
        self.order_counter = 0
        self.trade_counter = 0
    
    def create_order(
        self,
        asset: str,
        side: OrderSide,
        quantity: float,
        order_type: OrderType = OrderType.MARKET,
        limit_price: Optional[float] = None
    ) -> Order:
        """
        Create a new order
        
        Args:
            asset: Asset symbol
            side: BUY or SELL
            quantity: Number of shares/units
            order_type: MARKET or LIMIT
            limit_price: Required for LIMIT orders
            
        Returns:
            Created Order object
        """
        self.order_counter += 1
        order = Order(
            order_id=f"ORD{self.order_counter:06d}",
            asset=asset,
            side=side,
            quantity=quantity,
            order_type=order_type,
            limit_price=limit_price
        )
        self.orders.append(order)
        return order
    
    def execute_order(self, order: Order, current_price: float) -> Optional[Trade]:
        """
        Execute an order at current market price
        
        Args:
            order: Order to execute
            current_price: Current market price
            
        Returns:
            Trade object if order was filled, None otherwise
        """
        # Check if order can be filled
        if order.order_type == OrderType.LIMIT:
            if order.side == OrderSide.BUY and current_price > order.limit_price:
                return None  # Price too high for buy limit
            if order.side == OrderSide.SELL and current_price < order.limit_price:
                return None  # Price too low for sell limit
        
        execution_price = order.limit_price if order.order_type == OrderType.LIMIT else current_price
        
        # Check if we have enough cash for buy orders
        if order.side == OrderSide.BUY:
            cost = order.quantity * execution_price
            if cost > self.cash:
                # Partial fill if possible
                fillable_quantity = self.cash / execution_price
                if fillable_quantity < 0.01:  # Minimum trade size
                    return None
                order.quantity = fillable_quantity
        
        # Check if we have enough position for sell orders
        if order.side == OrderSide.SELL:
            if order.asset not in self.positions or self.positions[order.asset].quantity < order.quantity:
                # Partial fill if possible
                if order.asset not in self.positions:
                    return None
                fillable_quantity = self.positions[order.asset].quantity
                if fillable_quantity < 0.01:
                    return None
                order.quantity = fillable_quantity
        
        # Execute the trade
        cost = order.quantity * execution_price
        realized_pnl = 0.0
        
        if order.side == OrderSide.BUY:
            self.cash -= cost
            if order.asset in self.positions:
                # Update existing position
                pos = self.positions[order.asset]
                total_cost = pos.cost_basis + cost
                total_quantity = pos.quantity + order.quantity
                pos.avg_entry_price = total_cost / total_quantity
                pos.quantity = total_quantity
            else:
                # Create new position
                self.positions[order.asset] = Position(
                    asset=order.asset,
                    quantity=order.quantity,
                    avg_entry_price=execution_price,
                    current_price=execution_price
                )
        
        elif order.side == OrderSide.SELL:
            self.cash += cost
            pos = self.positions[order.asset]
            
            # Calculate realized P&L
            realized_pnl = (execution_price - pos.avg_entry_price) * order.quantity
            
            # Update position
            pos.quantity -= order.quantity
            if pos.quantity < 0.0001:  # Close position if near zero
                del self.positions[order.asset]
        
        # Mark order as filled
        order.filled = True
        order.filled_price = execution_price
        order.filled_quantity = order.quantity
        
        # Create trade record
        self.trade_counter += 1
        trade = Trade(
            trade_id=f"TRD{self.trade_counter:06d}",
            asset=order.asset,
            side=order.side,
            quantity=order.quantity,
            price=execution_price,
            timestamp=datetime.now(),
            realized_pnl=realized_pnl
        )
        self.trades.append(trade)
        
        return trade
    
    def update_prices(self, prices: Dict[str, float]):
        """
        Update current prices for all positions
        
        Args:
            prices: Dictionary mapping asset names to current prices
        """
        for asset, price in prices.items():
            if asset in self.positions:
                self.positions[asset].current_price = price
    
    def get_unrealized_pnl(self) -> float:
        """Get total unrealized P&L across all positions"""
        return sum(pos.unrealized_pnl for pos in self.positions.values())
    
    def get_realized_pnl(self) -> float:
        """Get total realized P&L from all closed trades"""
        return sum(trade.realized_pnl for trade in self.trades)
    
    def get_total_pnl(self) -> float:
        """Get total P&L (realized + unrealized)"""
        return self.get_realized_pnl() + self.get_unrealized_pnl()
    
    def get_portfolio_value(self) -> float:
        """Get total portfolio value (cash + positions)"""
        positions_value = sum(pos.market_value for pos in self.positions.values())
        return self.cash + positions_value
    
    def get_portfolio_exposure(self) -> Dict[str, float]:
        """
        Get portfolio exposure per asset
        
        Returns:
            Dictionary mapping asset names to their exposure (market value)
        """
        exposure = {}
        for asset, pos in self.positions.items():
            exposure[asset] = pos.market_value
        
        return exposure
    
    def get_total_exposure(self) -> float:
        """Get total portfolio exposure (sum of all position values)"""
        return sum(pos.market_value for pos in self.positions.values())
    
    def get_position_summary(self) -> Dict[str, dict]:
        """Get summary of all positions"""
        summary = {}
        for asset, pos in self.positions.items():
            summary[asset] = {
                'quantity': pos.quantity,
                'avg_entry_price': pos.avg_entry_price,
                'current_price': pos.current_price,
                'market_value': pos.market_value,
                'unrealized_pnl': pos.unrealized_pnl,
                'unrealized_pnl_percent': pos.unrealized_pnl_percent
            }
        return summary

