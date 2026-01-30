# Implementation Plan - Refined Setup v2

## Goal Description
Implement strict project setup using `setuptools` and `typer`.
CLI will be driven by a YAML configuration file (`--config`) rather than direct input arguments.
Sample data will demonstrate joining multiple data sources (`orders`, `ads`, `customers`).

## Files to be Created

### Project Config
1.  **[MODIFY] [pyproject.toml](file:///c:/Users/daiki/.gemini/antigravity/pyproject.toml)**: Setuptools-based.

### Source Code
2.  **[MODIFY] [src/weekly_reporter/main.py](file:///c:/Users/daiki/.gemini/antigravity/src/weekly_reporter/main.py)**: Typer CLI with `report` group. Accepts `--config` global option.
3.  **[NEW] [src/weekly_reporter/config.py](file:///c:/Users/daiki/.gemini/antigravity/src/weekly_reporter/config.py)**: Pydantic model for loading `sample.yml`.

### Resources
4.  **[NEW] [config_examples/sample.yml](file:///c:/Users/daiki/.gemini/antigravity/config_examples/sample.yml)**: Config pointing to the 3 distinct CSVs.
5.  **[NEW] [sample_data/orders_ok.csv](file:///c:/Users/daiki/.gemini/antigravity/sample_data/orders_ok.csv)**: Transaction data.
6.  **[NEW] [sample_data/ads_ok.csv](file:///c:/Users/daiki/.gemini/antigravity/sample_data/ads_ok.csv)**: Ad spend data.
7.  **[NEW] [sample_data/customers_ok.csv](file:///c:/Users/daiki/.gemini/antigravity/sample_data/customers_ok.csv)**: Customer metadata.
8.  **[NEW] [sample_data/error_missing_col.csv](file:///c:/Users/daiki/.gemini/antigravity/sample_data/error_missing_col.csv)**: Missing required column.
9.  **[NEW] [sample_data/error_invalid_type.csv](file:///c:/Users/daiki/.gemini/antigravity/sample_data/error_invalid_type.csv)**: Invalid number/date format.

### Documentation & Tests
10. **[MODIFY] [README.md](file:///c:/Users/daiki/.gemini/antigravity/README.md)**: Windows `venv` setup and `--config` usage.
11. **[MODIFY] [tests/test_basic.py](file:///c:/Users/daiki/.gemini/antigravity/tests/test_basic.py)**: Updated tests for config-based execution.

## Execution Command Examples
- **Validation**:
  ```powershell
  python -m weekly_reporter.main report validate --config config_examples/sample.yml
  ```
- **Dry Run**:
  ```powershell
  python -m weekly_reporter.main report dry-run --config config_examples/sample.yml
  ```
- **Generation**:
  ```powershell
  python -m weekly_reporter.main report generate --config config_examples/sample.yml
  ```
