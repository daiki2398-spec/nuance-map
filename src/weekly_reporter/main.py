import typer
import yaml
import sys
from pydantic import ValidationError
from .config import ReportConfig
from .validator import validate_all
from .generator import generate_report
from .utils import logger

app = typer.Typer(help="Weekly Report Generator CLI")
report_app = typer.Typer(help="Report management commands")
app.add_typer(report_app, name="report")

# Global state to store loaded config
state = {"config": None}

def load_config(config_path: str) -> ReportConfig:
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        
        if not isinstance(data, dict):
            logger.error(f"Invalid config file: {config_path} must be a dictionary (YAML mapping).")
            sys.exit(1)
            
        return ReportConfig(**data)
    except FileNotFoundError:
        logger.error(f"Config file not found: {config_path}")
        sys.exit(1)
    except ValidationError as e:
        logger.error("Configuration Validation Error:")
        for err in e.errors():
            loc = " -> ".join(str(l) for l in err['loc'])
            msg = err['msg']
            logger.error(f"  - {loc}: {msg}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error loading config: {e}")
        sys.exit(1)

@report_app.callback()
def report_callback(
    ctx: typer.Context,
    config: str = typer.Option(..., "--config", "-c", help="Path to configuration YAML file")
):
    """
    Common entry point for report commands. Loads configuration.
    """
    ctx.ensure_object(dict)
    state["config"] = load_config(config)
    ctx.obj["config"] = state["config"]

@report_app.command(name="validate")
def validate_cmd(ctx: typer.Context):
    """
    Validate input data files defined in the configuration.
    """
    cfg = ctx.obj["config"]
    data, errors = validate_all(cfg)
    if errors:
        logger.error("Validation failed with errors:")
        for e in errors:
            logger.error(e)
        sys.exit(1)
    logger.info("Validation passed.")

@report_app.command(name="dry-run")
def dry_run_cmd(ctx: typer.Context):
    """
    Simulate report generation.
    """
    cfg = ctx.obj["config"]
    data, errors = validate_all(cfg)
    if errors:
        logger.error("Validation failed. Cannot proceed with dry-run.")
        sys.exit(1)
    generate_report(data, cfg, dry_run=True)

@report_app.command(name="generate")
def generate_cmd(ctx: typer.Context):
    """
    Generate the weekly report.
    """
    cfg = ctx.obj["config"]
    data, errors = validate_all(cfg)
    if errors:
        logger.error("Validation failed. Cannot proceed with generation.")
        sys.exit(1)
    generate_report(data, cfg, dry_run=False)

if __name__ == "__main__":
    app()
