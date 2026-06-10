# Alpaca Backtest Framework

Python backtesting framework for algorithmic trading strategies using historical data from the Alpaca Markets API. Strategies are simulated using the [Backtrader](https://www.backtrader.com/) engine with support for both daily and intraday (1-minute) data.

## Features

- **3 Active Strategies**: DCA (baseline), Buy & Hold (baseline), Gestión Activa (intraday volatility bands)
- **Multi-Asset Comparison**: Run all strategies across multiple assets in parallel
- **Multi-Timeframe Support**: Daily strategies + intraday strategies with daily trend filters
- **Comprehensive Metrics**: Sharpe ratio, CAGR, Calmar ratio, max drawdown, delta metrics vs baselines
- **Trade Analytics**: Detailed entry/exit logs for intraday strategies
- **SQLite Caching**: Persistent cache eliminates redundant API calls (2.6GB cache)
- **Parallel Execution**: ProcessPoolExecutor for fast multi-asset backtests
- **Chart Generation**: Automated equity curves and drawdown charts

## Requirements

- Python 3.13+
- Dependencies listed in `requirements.txt`

## Installation

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create `local_settings.py` with your Alpaca credentials:
   ```python
   alpaca_paper = {
       "api_key": "your_key",
       "api_secret": "your_secret"
   }
   ```

## Usage

### Compare-Multi Mode (Primary Command)

Compare all strategies across multiple assets with optional parallel execution.

**Basic usage:**
```bash
python main.py compare-multi --start 2016-01-01 --end 2026-01-01
```

Runs all strategies on 23 default assets: SPY, QQQ, IWM, GLD, TLT, XLE, AAPL, AMD, BKNG, RCL, CCL, EXPE, NCLH, MMYT, TNL, LIND, TRIP, DAL, AAL, H, IHG

**Parallel execution (recommended):**
```bash
python main.py compare-multi --parallel --start 2016-01-01 --end 2026-01-01
```

Uses ProcessPoolExecutor with CPU count workers. Pre-fetches all data to avoid cache conflicts.

**Custom symbols:**
```bash
python main.py compare-multi --symbols SPY QQQ AAPL --parallel
```

**Available flags:**
- `--symbols`: List of ticker symbols (default: 23 assets)
- `--parallel`: Enable parallel execution (faster for multiple symbols)
- `--start`: Start date YYYY-MM-DD (default: 2016-01-01)
- `--end`: End date YYYY-MM-DD (default: 2026-01-01)
- `--cash`: Initial cash (default: 10000)
- `--commission`: Commission rate (default: 0.0002 = 0.02%)
- `--slippage`: Slippage rate (default: 0.0003 = 0.03%)
- `--refresh-cache`: Force refresh from API, bypass cache
- `--strategies`: Filter to specific strategies (default: all)

**Output:**
- **Terminal**: Per-asset comparison tables + multi-asset summary
- **CSV**: `global_comparison/comparison_results.csv` with all metrics + delta columns vs baselines
- **Trade logs**: `global_comparison/all_trades.csv` with entry/exit details
- **Charts**:
  - `charts/portfolio_{SYMBOL}_{START}_{END}_{TIMESTAMP}.png` - Equity curves
  - `drawdown_charts/drawdown_{SYMBOL}_{START}_{END}_{TIMESTAMP}.png` - Drawdown charts

## Active Strategies

### DCA (Dollar-Cost Averaging) - Baseline
**Timeframe:** Daily
**Type:** Passive

Spreads initial cash evenly across all months. Buys a fixed amount on the first trading day of each month regardless of price. Provides baseline performance for cost-averaging approach.

### Buy & Hold - Baseline
**Timeframe:** Daily
**Type:** Passive

Invests 99.5% of capital on the first available trading day and holds the position indefinitely. Provides baseline performance for long-term buy-and-hold approach.

### Gestión Activa (Intraday Volatility Bands)
**Timeframe:** 1-minute intraday + daily trend filter
**Type:** Active swing trading

**Strategy Logic:**
- **Daily trend filter**: Only enters when price > 200-day SMA (bull market)
- **Intraday entry**: Buys dips when price touches lower volatility band (SMA - ATR × multiplier)
- **Preferred window**: European market close (10:30-12:00 ET) for best dip opportunities
- **Swing exit**: Holds multi-day positions until +6% profit target
- **Risk management**: ATR-based position sizing (15% portfolio risk per trade)
- **No stop loss**: Trusts mean reversion during bull markets

**Performance characteristics:**
- Best on volatile mean-reverting assets (travel, cruise stocks)
- Poor on secular growth trends (tech stocks, ETFs)
- Requires intraday data (1-minute bars)
- Multi-timeframe: uses daily SMA200 + minute bands

See `strategies/intraday_volatility_bands.py` for full implementation.

## Deprecated Strategies

Experimental strategies moved to `strategies/deprecated/`:
- tacticalmonthly.py - DCA Táctico (replaced)
- tacticalatrmonthly.py - Corrección Táctica (underperformed)
- tactical_volume_dca.py - Volume Correction DCA (underperformed)
- Plus 10 earlier experiments

See `strategies/deprecated/README.md` for details.

## Output Files

All output directories are created/cleared automatically on each run.

### Comparison Results CSV
**Location:** `global_comparison/comparison_results.csv`

**Columns:**
- Asset metadata: `asset`, `type`, `category`
- Core metrics: `strategy`, `final_value`, `total_return_pct`, `cagr_pct`, `sharpe_ratio`, `max_drawdown_pct`, `calmar_ratio`, `unused_cash`, `order_count`, `rentabilidad_total_pct`
- Delta metrics (vs baselines): `*_vs_bnh`, `*_vs_dca` suffixes for all core metrics

**Example:** `cagr_pct_vs_bnh` = strategy CAGR - Buy & Hold CAGR

### Trade Analytics CSV
**Location:** `global_comparison/all_trades.csv`

**Columns:** `symbol`, `strategy`, `direction`, `entry_time`, `exit_time`, `entry_price`, `exit_price`, `position_size`, `cash_deployed`, `cumulative_shares`, `cumulative_exposure`, `remaining_cash`, `total_portfolio_value`, `pnl_dollars`, `pnl_pct`, `trade_status`, `exit_reason`, `hold_duration_days`, `stop_price`

Generated by strategies using `TradeTrackingMixin` (e.g., Gestión Activa).

### Charts
**Portfolio value charts:** `charts/portfolio_{SYMBOL}_{START}_{END}_{TIMESTAMP}.png`
**Drawdown charts:** `drawdown_charts/drawdown_{SYMBOL}_{START}_{END}_{TIMESTAMP}.png`

Time-series equity curves and drawdown visualizations for all strategies on each symbol.

## Examples

**Run full multi-asset benchmark (23 assets, parallel):**
```bash
python main.py compare-multi --parallel --start 2016-01-01 --end 2026-01-01
```

**Compare strategies on tech stocks:**
```bash
python main.py compare-multi --symbols AAPL MSFT GOOGL AMD --parallel
```

**Test single symbol (faster):**
```bash
python main.py compare-multi --symbol SPY --start 2020-01-01 --end 2024-01-01
```

**Analyze trade details:**
```bash
# After running compare-multi
python scripts/analyze_trades.py SPY
```

**Force cache refresh:**
```bash
python main.py compare-multi --symbol SPY --refresh-cache
```

## Architecture

```
main.py                          # CLI entry point (thin router)
commands.py                      # Orchestrator for compare-multi workflow
config.py                        # Constants and Alpaca client factory
local_settings.py                # Alpaca API credentials (gitignored)

backtesting/
  strategy_comparison.py         # Multi-strategy comparison engine + CSV export
  chart_generation.py            # Portfolio value + drawdown charts
  data_adapter.py                # Pandas → Backtrader PandasData conversion
  runner.py                      # Legacy single-strategy runner (unused)
  validation/                    # Legacy ValidationPipeline (unused)

data/
  alpaca_data.py                 # Fetch daily/minute bars from Alpaca API
  alpaca_cache.py                # SQLite cache layer (2.6GB, gitignored)

strategies/
  base_strategy.py               # TradeTrackingMixin for trade analytics
  dca.py                         # Dollar-Cost Averaging
  buy_and_hold.py                # Buy & Hold
  intraday_volatility_bands.py  # Gestión Activa (intraday swing trading)
  deprecated/                    # 13 deprecated strategies + README

scripts/
  analyze_trades.py              # Post-processing: trade analytics
  test_cash_periods.py           # Debug: verify cash period behavior

tests/
  test_compare_multi.py          # Integration tests for compare-multi

global_comparison/               # Output: CSV results (created on run)
charts/                          # Output: equity curves (created on run)
drawdown_charts/                 # Output: drawdown charts (created on run)
```

## Database Caching

**Location:** `data/alpaca_cache.db` (SQLite, ~2.6GB, gitignored)

**How it works:**
- All data fetches go through cache layer first
- Historical data is immutable → cache forever strategy
- Eliminates redundant API calls across runs
- Parallel execution pre-fetches data to avoid write conflicts

**Cache structure:**
- `daily_bars` table: (symbol, date) primary key
- `minute_bars` table: (symbol, timestamp) primary key

**Force refresh:**
```bash
python main.py compare-multi --refresh-cache
```

## Configuration

Edit `config.py` to modify:
- `CASH_DEFAULT`: Initial cash (default: 10000)
- `COMMISSION_DEFAULT`: Commission rate (default: 0.0002 = 0.02%)
- `SLIPPAGE_DEFAULT`: Slippage rate (default: 0.0003 = 0.03%)

## Testing

Run integration tests:
```bash
python tests/test_compare_multi.py
```

Tests verify:
- Compare-multi execution on single symbol
- Parallel mode with multiple symbols
- Output directory creation
- CSV and chart generation

See `tests/README.md` for details.

## Type Checking

```bash
mypy .
```

Configured in `mypy.ini` targeting Python 3.13 with `ignore_missing_imports = True`.

## Adding a New Strategy

1. **Create strategy file:** `strategies/your_strategy.py`
   - Subclass `bt.Strategy` or inherit `TradeTrackingMixin` for trade analytics
   - Implement `__init__()`, `next()`, `stop()`
   - For intraday strategies: use `self.datas[0]` (minute) and `self.datas[1]` (daily)

2. **Register in commands.py:**
   ```python
   from strategies.your_strategy import YourStrategy

   STRATEGY_REGISTRY = {
       "yourname": ("Display Name", YourStrategy, "daily"),  # or "minute"
       # ... existing entries
   }
   ```

3. **Test:**
   ```bash
   python main.py compare-multi --symbol SPY --start 2020-01-01 --end 2023-12-31
   ```

**Multi-timeframe strategies:**
- Set timeframe to `"minute"` in registry
- Strategy receives `datas[0]` = minute bars, `datas[1]` = daily bars
- See `strategies/intraday_volatility_bands.py` for example

## Utility Scripts

Located in `scripts/` directory:

### analyze_trades.py
Post-processing tool for trade-level analytics:
```bash
python scripts/analyze_trades.py SPY
```

Outputs: win rate, avg win/loss %, P&L breakdown, exit reasons, best/worst trades, risk/reward ratio.

### test_cash_periods.py
Debug tool to verify cash period behavior in intraday strategies. Checks portfolio value = cash when no position held.

## Performance Notes

**Parallel execution speedup:**
- 23 symbols, 8 cores: ~3-4 minutes vs ~23 minutes sequential
- Pre-fetch phase: ~2 minutes for all data
- Actual backtests: parallel across CPU cores

**Cache benefits:**
- First run: fetches from API (~2-3 min for 23 symbols)
- Subsequent runs: cache hit (~10-15 seconds)
- Cache size: ~2.6GB for 10 years of daily + minute data

**Memory usage:**
- Sequential: ~500MB peak
- Parallel (8 workers): ~2-3GB peak
