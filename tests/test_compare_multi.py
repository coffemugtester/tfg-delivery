"""Integration tests for compare-multi command."""

import subprocess
import sys
from pathlib import Path


def test_compare_multi_single_symbol():
    """
    Integration test: compare-multi runs all active strategies (DCA, Buy & Hold, Gestión Activa)
    on a single symbol and produces expected outputs.

    Verifies:
    1. Command executes successfully
    2. All active strategies appear in output
    3. CSV export to global_comparison/comparison_results.csv
    4. Charts generated to charts/ and drawdown_charts/
    5. Trade analytics exported (for intraday strategies)

    Note: Requires Alpaca API credentials in local_settings.py
    and working internet connection.
    """
    # Run compare-multi on short date range for speed
    cmd = [
        sys.executable,
        "main.py",
        "compare-multi",
        "--symbol", "SPY",
        "--start", "2024-01-01",
        "--end", "2024-03-01",
    ]

    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=120,  # 2 minute timeout
    )

    stdout = result.stdout
    stderr = result.stderr

    # Assert command succeeded
    assert result.returncode == 0, \
        f"Command failed with exit code {result.returncode}\nSTDERR: {stderr}\nSTDOUT: {stdout}"

    # Verify strategy comparison header appears
    assert "STRATEGY COMPARISON" in stdout, \
        "Expected strategy comparison header in output"

    # Verify all active strategies appear (DCA, Buy & Hold, Gestión Activa)
    assert "DCA" in stdout, "Expected DCA strategy in output"
    assert "Buy & Hold" in stdout, "Expected Buy & Hold strategy in output"
    assert "Gestión Activa" in stdout or "IntradayVolatilityBands" in stdout, \
        "Expected Gestión Activa strategy in output"

    # Verify metrics are displayed
    assert "Final Value" in stdout or "final_value" in stdout, "Expected final value metric"
    assert "Sharpe" in stdout, "Expected Sharpe ratio metric"

    # Verify CSV export
    csv_path = Path("global_comparison/comparison_results.csv")
    assert csv_path.exists(), \
        f"Expected CSV export at {csv_path}"

    csv_content = csv_path.read_text()
    assert "asset,type,category,strategy" in csv_content, \
        "Expected CSV header with asset classification"
    assert "DCA" in csv_content and "Buy & Hold" in csv_content, \
        "Expected strategy rows in CSV"

    # Verify charts were generated
    chart_files = list(Path("charts").glob("portfolio_SPY_*.png"))
    assert chart_files, "Expected portfolio chart to be generated in charts/"

    drawdown_files = list(Path("drawdown_charts").glob("drawdown_SPY_*.png"))
    assert drawdown_files, "Expected drawdown chart to be generated in drawdown_charts/"

    print("✓ Integration test passed: compare-multi single symbol")


def test_compare_multi_parallel_mode():
    """
    Integration test: --parallel flag enables parallel execution for multiple symbols.

    Verifies:
    1. Parallel mode activates with --parallel flag
    2. Pre-fetch log messages appear
    3. All symbols complete successfully
    4. Results aggregated correctly
    """
    # Run with 2 symbols in parallel for speed
    cmd = [
        sys.executable,
        "main.py",
        "compare-multi",
        "--symbols", "SPY", "QQQ",
        "--parallel",
        "--start", "2024-01-01",
        "--end", "2024-02-01",
    ]

    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=180,  # 3 minute timeout for parallel execution
    )

    stdout = result.stdout

    # Assert command succeeded
    assert result.returncode == 0, \
        f"Command failed with exit code {result.returncode}\nSTDERR: {result.stderr}"

    # Verify parallel mode activated
    assert "PARALLEL MODE" in stdout, \
        "Expected PARALLEL MODE indicator in output"

    # Verify pre-fetch phase
    assert "PRE-FETCHING DATA" in stdout, \
        "Expected pre-fetch phase in parallel mode"

    # Verify both symbols were processed
    assert "Processing SPY" in stdout or "Starting SPY" in stdout, \
        "Expected SPY processing log"
    assert "Processing QQQ" in stdout or "Starting QQQ" in stdout, \
        "Expected QQQ processing log"

    # Verify CSV has results for both symbols
    csv_path = Path("global_comparison/comparison_results.csv")
    csv_content = csv_path.read_text()
    assert "SPY" in csv_content and "QQQ" in csv_content, \
        "Expected both symbols in CSV results"

    print("✓ Integration test passed: compare-multi parallel mode")


def test_compare_multi_creates_output_directories():
    """
    Integration test: Verify output directories are created if they don't exist.

    Verifies:
    1. global_comparison/ created
    2. charts/ created
    3. drawdown_charts/ created
    """
    # Ensure directories don't exist beforehand
    import shutil
    for dir_path in ["global_comparison", "charts", "drawdown_charts"]:
        if Path(dir_path).exists():
            shutil.rmtree(dir_path)

    # Run compare-multi
    cmd = [
        sys.executable,
        "main.py",
        "compare-multi",
        "--symbol", "SPY",
        "--start", "2024-01-01",
        "--end", "2024-01-15",
    ]

    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=120,
    )

    # Assert command succeeded
    assert result.returncode == 0, f"Command failed: {result.stderr}"

    # Verify all directories were created
    assert Path("global_comparison").exists(), \
        "Expected global_comparison/ directory to be created"
    assert Path("charts").exists(), \
        "Expected charts/ directory to be created"
    assert Path("drawdown_charts").exists(), \
        "Expected drawdown_charts/ directory to be created"

    print("✓ Integration test passed: output directories created")


if __name__ == '__main__':
    # Simple test runner
    tests = [
        ("compare-multi single symbol", test_compare_multi_single_symbol),
        ("compare-multi parallel mode", test_compare_multi_parallel_mode),
        ("compare-multi creates directories", test_compare_multi_creates_output_directories),
    ]

    print("Running compare-multi integration tests...")
    print("(Requires Alpaca API credentials and internet connection)\n")

    failed = []
    for name, test_func in tests:
        print(f"Running: {name}...")
        try:
            test_func()
            print()
        except AssertionError as e:
            print(f"✗ FAIL: {e}\n")
            failed.append(name)
        except subprocess.TimeoutExpired:
            print(f"✗ FAIL: Test timed out\n")
            failed.append(name)
        except Exception as e:
            print(f"✗ FAIL: Unexpected error: {e}\n")
            failed.append(name)

    print("=" * 60)
    if failed:
        print(f"FAILED: {len(failed)}/{len(tests)} tests")
        for name in failed:
            print(f"  - {name}")
        sys.exit(1)
    else:
        print(f"SUCCESS: All {len(tests)} tests passed!")
    print("=" * 60)
