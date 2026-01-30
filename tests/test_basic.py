import pytest
import yaml
from typer.testing import CliRunner
from src.weekly_reporter.main import app

runner = CliRunner()

@pytest.fixture
def sample_config(tmp_path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    
    # Create CSVs
    orders_csv = data_dir / "orders.csv"
    orders_csv.write_text("order_id,customer_id,date,amount\nO1,C1,2023-01-01,100")
    
    ads_csv = data_dir / "ads.csv"
    ads_csv.write_text("ad_id,date,cost,platform\nA1,2023-01-01,50,Google")
    
    customers_csv = data_dir / "customers.csv"
    customers_csv.write_text("customer_id,email,name\nC1,test@example.com,TestUser")
    
    config_data = {
        "orders": {"path": str(orders_csv), "enabled": True},
        "ads": {"path": str(ads_csv), "enabled": True},
        "customers": {"path": str(customers_csv), "enabled": True},
        "output_dir": str(tmp_path / "output")
    }
    
    config_path = tmp_path / "config.yaml"
    with open(config_path, "w") as f:
        yaml.dump(config_data, f)
        
    return str(config_path)

def test_validate(sample_config):
    result = runner.invoke(app, ["report", "validate", "--config", sample_config])
    assert result.exit_code == 0
    assert "Validation passed" in result.stdout

def test_dry_run(sample_config):
    result = runner.invoke(app, ["report", "dry-run", "--config", sample_config])
    assert result.exit_code == 0
    assert "[DRY-RUN]" in result.stdout

def test_generate(sample_config):
    result = runner.invoke(app, ["report", "generate", "--config", sample_config])
    assert result.exit_code == 0
    assert "Report hosted" in result.stdout or "Report generated" in result.stdout

def test_validate_fail(tmp_path):
    # Invalid config (missing file)
    cfg_path = tmp_path / "bad.yml"
    cfg_path.write_text("orders:\n  path: nowhere.csv\n  enabled: true\nads:\n  path: nowhere.csv\n  enabled: true\noutput_dir: out")
    
    result = runner.invoke(app, ["report", "validate", "--config", str(cfg_path)])
    assert result.exit_code != 0
