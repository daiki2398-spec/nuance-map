# Walkthrough - Weekly Report Generator v2

All requested features and refactorings have been implemented.

## Changes

### 1. Configuration-Driven CLI
- **Strict Config**: `src/weekly_reporter/config.py` uses Pydantic validaton with `extra='forbid'` to reject unknown keys.
- **YAML Only**: `src/weekly_reporter/main.py` enforces YAML usage and checks for dictionary structure.
- **Unified Sample**: `config_examples/sample.yml` is the single source of truth for configuration examples.

### 2. Multi-Source Data
- **Orders/Ads/Customers**: Implemented validation and aggregation for three distinct data sources.
- **Optional Customers**: `customers` data source can be disabled via config (omitting the key or setting `enabled: false` logic).

### 3. Cleanup
- Removed legacy `config_examples/config.yaml` and `sample_data/sales.csv`.
- `README.md` updated to strict configuration usage.

## Verification

### Automated Tests
Run pytest in the project root:
```powershell
python -m pytest
```

### Manual Verification Steps
1.  **Setup**:
    ```powershell
    python -m venv .venv
    .venv\Scripts\activate
    pip install .
    ```

2.  **Validate**:
    ```powershell
    python -m src.weekly_reporter.main report validate --config config_examples/sample.yml
    ```
    *Expected*: "Validation passed."

3.  **Dry Run**:
    ```powershell
    python -m src.weekly_reporter.main report dry-run --config config_examples/sample.yml
    ```
    *Expected*: Log output showing "[DRY-RUN]" actions.

4.  **Generate**:
    ```powershell
    python -m src.weekly_reporter.main report generate --config config_examples/sample.yml
    ```
    *Expected*: Excel report generated in `output/` directory.

### Error Case Verification
You can change `sample.yml` to point to `sample_data/orders_error_missing_col.csv` to verify validation failure:
```yaml
orders:
  path: "sample_data/orders_error_missing_col.csv"
  enabled: true
# ...
```
Running `validate` should fail with a clear error message.
