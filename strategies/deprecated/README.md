# Deprecated Strategies

Historical strategies that have been superseded or underperformed in backtests.

## Why Deprecated

These strategies were removed from the active registry but kept for reference and historical comparison.

### Recently Deprecated (moved from active registry)

**overnight_gap.py** - Overnight Gap
- Reason: Experimental strategy deprecated after initial testing
- Type: Minute timeframe, buys at market close (15:59 ET) and sells at market open (09:30 ET)

**tacticalatrmonthly.py** - Corrección Táctica
- Reason: Lower returns and higher drawdown than IntradayVolatilityBands
- Type: Daily timeframe with ATR-based scaling

**tacticalmonthly.py** - DCA Táctico
- Reason: Replaced by volumecorrdca, which was also later deprecated
- Type: Daily timeframe with accumulated reserve + technical entry filters

**tactical_volume_dca.py** - Volume Correction DCA
- Reason: Underperforms plain DCA baseline
- Type: Minute timeframe with volume filters

### Earlier Deprecated Strategies

**dinamica.py** - Dinámica
- Experimental enhanced DCA with tactical timing signals

**trendfollow.py** - Trend Following
- Monthly redistribution with trend filters (SMA, MACD, RSI)

**meanreversion.py** - Mean Reversion
- RSI oversold entries during uptrends

**tacticaltrenddip.py** - Tactical Trend Dip
- Progressive capital deployment using technical signals

**tacticalatr.py, tacticalagressive.py, tacticaldipcooldown.py, tacticaldipcooldownbollinger.py**
- Various tactical DCA experiments

**dip_buyer.py**
- Simple dip-buying strategy

**template.py**
- Strategy template for new development

## Active Strategies

See `../` directory for current active strategies:
- `dca.py` - Dollar-Cost Averaging (baseline)
- `buy_and_hold.py` - Buy & Hold (baseline)
- `intraday_volatility_bands.py` - Gestión Activa (current best performer)

## Usage

These strategies are **not** importable in `commands.py` and will not appear in the CLI.

To re-enable a deprecated strategy:
1. Move file back to `strategies/` directory
2. Add import to `commands.py`
3. Add entry to `STRATEGY_REGISTRY` in `commands.py`
