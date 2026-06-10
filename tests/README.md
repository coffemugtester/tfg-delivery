# Tests

Integration tests for the compare-multi backtesting workflow.

## Running Tests

### All tests
```bash
python tests/test_compare_multi.py
```

### Individual test functions
```bash
python -c "from tests.test_compare_multi import test_compare_multi_single_symbol; test_compare_multi_single_symbol()"
```

## Test Coverage

### test_compare_multi.py

**Integration tests for compare-multi command:**

1. **test_compare_multi_single_symbol**
   - Runs all active strategies (DCA, Buy & Hold, Gestión Activa) on SPY
   - Verifies output contains strategy comparison table
   - Checks CSV export to `global_comparison/comparison_results.csv`
   - Validates charts generated to `charts/` and `drawdown_charts/`
   - Confirms trade analytics exported for intraday strategies

2. **test_compare_multi_parallel_mode**
   - Tests `--parallel` flag with multiple symbols (SPY, QQQ)
   - Verifies parallel mode activation messages
   - Checks pre-fetch phase executes
   - Ensures all symbols complete successfully
   - Validates results aggregated in CSV

3. **test_compare_multi_creates_output_directories**
   - Deletes output directories before run
   - Verifies `global_comparison/`, `charts/`, `drawdown_charts/` are created
   - Tests idempotent directory creation

## Requirements

- Alpaca API credentials in `local_settings.py`
- Internet connection (fetches real market data)
- Installed dependencies from `requirements.txt`

## Test Data

Tests use short date ranges (1-2 months) to minimize:
- API calls
- Execution time
- Data volume

Typical test run: 2-5 minutes total

## Previous Tests (Removed)

The following tests were removed during cleanup:

- `test_comparison_integration.py` - Tested `--compare` flag (removed with compare-single command)
- `tests/backtesting/validation/` - Tested ValidationPipeline (removed with compare-single command)
  - `test_pipeline.py` - CSV export tests
  - `test_basic_metrics.py` - Metrics calculation tests

These tested compare-single functionality, which was stripped out to focus on compare-multi workflow.

## Adding New Tests

When adding new strategies or features:

1. Add test function to `test_compare_multi.py`
2. Use short date ranges (1-2 months)
3. Test against SPY or other liquid ETFs
4. Verify expected outputs (CSV, charts, logs)
5. Update this README with new test description
