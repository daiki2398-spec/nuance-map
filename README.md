# Weekly Report Generator

A CLI tool to generate weekly reports in Excel format from multiple CSV inputs.

## Requirements
- Python 3.10+
- Windows OS

## Setup (Windows)

1.  **Create a Virtual Environment**
    ```powershell
    python -m venv .venv
    ```

2.  **Activate the Environment**
    ```powershell
    .venv\Scripts\activate
    ```

3.  **Install Dependencies**
    ```powershell
    pip install .
    ```

## Usage

This tool EXCLUSIVELY uses a YAML configuration file to specify input data and settings.

### 1. Validate Input
Check if the input CSV files defined in the config exist and are valid.

```powershell
python -m src.weekly_reporter.main report validate --config config_examples/sample.yml
```

### 2. Dry Run
Simulate report generation to see what would happen.

```powershell
python -m src.weekly_reporter.main report dry-run --config config_examples/sample.yml
```

### 3. Generate Report
Generate the final Excel report.

```powershell
python -m src.weekly_reporter.main report generate --config config_examples/sample.yml
```

## Configuration
See `config_examples/sample.yml` for the structure.

**Rules:**
- `orders` and `ads` are required.
- `customers` is optional (omit key to disable).
- Unknown keys are NOT allowed.

```yaml
orders:
  path: "sample_data/orders_ok.csv"
  enabled: true

ads:
  path: "sample_data/ads_ok.csv"
  enabled: true

# Optional
customers:
  path: "sample_data/customers_ok.csv"
  enabled: true

output_dir: "output"
```
