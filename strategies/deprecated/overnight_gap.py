"""
Overnight Gap Strategy

Buys at the last minute before market close and sells at the first minute after market open,
capturing overnight price movements.

Strategy Logic:
1. ENTRY: Buy at 15:59 ET (last minute before close) using 10% of available cash
2. EXIT: Sell entire position at 09:30 ET (first minute after open)
3. Repeat daily

This strategy captures overnight gaps between close and open prices.
"""

from __future__ import annotations

from datetime import datetime, time

import backtrader as bt

from strategies.base_strategy import TradeTrackingMixin


class OvernightGap(TradeTrackingMixin, bt.Strategy):
    params = dict(
        # Timing parameters
        entry_time=time(15, 59),  # Last minute before close
        exit_time=time(9, 30),  # First minute after open
        # Position sizing
        cash_pct_per_trade=0.99,  # Use 99% of cash per trade
        # Analytics
        show_plot=True,  # Display matplotlib chart
        export_trades=True,  # Export trade details to CSV
    )

    def __init__(self) -> None:
        # Initialize trade tracking from mixin
        self._init_trade_tracking()

        # Data feed (minute data)
        self.minute_data = self.datas[0] if len(self.datas) > 0 else self.data

        # Tracking
        self.order: bt.Order | None = None
        self.current_trade_id: str | None = None
        self.entry_price: float | None = None
        self.entry_time: datetime | None = None
        self.position_size: float = 0

        # Performance tracking
        self.trade_count: int = 0
        self.total_pnl: float = 0.0

    def next(self) -> None:
        """Called after each bar closes."""
        # Skip if we have pending orders
        if self.order is not None:
            return

        current_time = self.minute_data.datetime.time(0)
        current_price = float(self.minute_data.close[0])
        position = self.getposition()

        # ENTRY: Buy at 15:59 (last minute before close)
        if current_time == self.p.entry_time and position.size == 0:
            self._enter_position(current_price)

        # EXIT: Sell at 09:30 (first minute after open)
        elif current_time == self.p.exit_time and position.size > 0:
            self._exit_position(current_price)

    def _enter_position(self, current_price: float) -> None:
        """Enter position using 10% of available cash."""
        available_cash = float(self.broker.getcash())
        cash_to_deploy = available_cash * self.p.cash_pct_per_trade

        # Calculate position size
        size = cash_to_deploy / current_price

        if size > 0:
            self.order = self.buy(size=size)
            self.entry_price = current_price
            self.entry_time = self.minute_data.datetime.datetime(0)
            self.position_size = size

            print(f"\n{self.entry_time.strftime('%Y-%m-%d %H:%M')} - BUY @ CLOSE")
            print(f"  Price: ${current_price:.2f}")
            print(f"  Size: {size:.2f} shares")
            print(
                f"  Cash Deployed: ${cash_to_deploy:.2f} ({self.p.cash_pct_per_trade*100:.0f}% of cash)"
            )
            print(f"  Available Cash: ${available_cash:.2f}\n")

    def _exit_position(self, current_price: float) -> None:
        """Exit entire position at market open."""
        if self.entry_price is None or self.entry_time is None:
            return

        position = self.getposition()
        current_time = self.minute_data.datetime.datetime(0)

        # Calculate P&L
        pnl_dollars = (current_price - self.entry_price) * position.size
        pnl_pct = (current_price - self.entry_price) / self.entry_price

        self.order = self.close()

        print(f"\n{current_time.strftime('%Y-%m-%d %H:%M')} - SELL @ OPEN")
        print(f"  Entry: ${self.entry_price:.2f} | Exit: ${current_price:.2f}")
        print(f"  P&L: {pnl_pct*100:.2f}% (${pnl_dollars:.2f})")
        print(f"  Size: {position.size:.2f} shares\n")

        self.total_pnl += pnl_dollars
        self.trade_count += 1

    def notify_order(self, order: bt.Order) -> None:
        """Handle order notifications."""
        if order.status in [order.Submitted, order.Accepted]:
            return

        if order.status == order.Completed:
            # Track order execution
            self._track_order_execution(order)

            # Record trade entry when BUY order completes
            if order.isbuy():
                self.current_trade_id = self._record_trade_entry(
                    order, direction="LONG", stop_price=None
                )
            # Update trade exit when SELL order completes
            elif order.issell() and self.current_trade_id:
                self._update_trade_exit(
                    trade_id=self.current_trade_id,
                    exit_time=self.minute_data.datetime.datetime(0),
                    exit_price=float(order.executed.price),
                    exit_reason="MARKET_OPEN",
                )
                self.current_trade_id = None
                self.entry_price = None
                self.entry_time = None
                self.position_size = 0

        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            print(f"ORDER FAILED | Status: {order.getstatusname()}")

        self.order = None

    def stop(self) -> None:
        """Called at end of backtest."""
        # Finalize any open trades
        self._finalize_open_trades()

        final_value = float(self.broker.getvalue())

        # Calculate analytics
        completed_trades = [
            t for t in self._all_trades if t["trade_status"] == "COMPLETED"
        ]
        winning_trades = [t for t in completed_trades if t["pnl_dollars"] > 0]
        losing_trades = [t for t in completed_trades if t["pnl_dollars"] <= 0]

        win_count = len(winning_trades)
        loss_count = len(losing_trades)
        win_rate = (win_count / len(completed_trades) * 100) if completed_trades else 0

        avg_win = (
            sum(t["pnl_dollars"] for t in winning_trades) / win_count
            if win_count > 0
            else 0
        )
        avg_loss = (
            sum(t["pnl_dollars"] for t in losing_trades) / loss_count
            if loss_count > 0
            else 0
        )

        print(f"\n{'='*70}")
        print(f"Overnight Gap Strategy - Results")
        print(f"{'='*70}")
        print(f"Final Portfolio Value: ${final_value:,.2f}")
        print(f"Total Completed Trades: {len(completed_trades)}")
        print(f"Total P&L: ${self.total_pnl:.2f}")

        print(f"\nPerformance Metrics:")
        print(f"  Win Rate: {win_rate:.1f}% ({win_count}W / {loss_count}L)")
        print(f"  Avg Win: ${avg_win:.2f} | Avg Loss: ${avg_loss:.2f}")

        print(f"\nStrategy Parameters:")
        print(f"  Entry Time: {self.p.entry_time.strftime('%H:%M')} ET (market close)")
        print(f"  Exit Time: {self.p.exit_time.strftime('%H:%M')} ET (market open)")
        print(
            f"  Position Size: {self.p.cash_pct_per_trade*100:.0f}% of available cash"
        )
        print(f"{'='*70}\n")
