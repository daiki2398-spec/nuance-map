import csv
from typing import List, Tuple, Dict, Any, Type
from pydantic import ValidationError, BaseModel
from pathlib import Path
from .models import OrderRecord, AdRecord, CustomerRecord
from .config import ReportConfig
from .utils import logger

def validate_csv(file_path: str, model_class: Type[BaseModel]) -> Tuple[List[BaseModel], List[str]]:
    valid_records = []
    errors = []
    
    try:
        with open(file_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for i, row in enumerate(reader, start=1):
                try:
                    clean_row = {k.strip(): v.strip() for k, v in row.items()}
                    record = model_class(**clean_row)
                    valid_records.append(record)
                except ValidationError as e:
                    errors.append(f"{file_path} Row {i}: Validation failed")
                except Exception as e:
                    errors.append(f"{file_path} Row {i}: Error {str(e)}")
    except Exception as e:
        errors.append(f"File error {file_path}: {str(e)}")
        
    return valid_records, errors

def validate_all(cfg: ReportConfig) -> Tuple[Dict[str, List[BaseModel]], List[str]]:
    data_store = {}
    all_errors = []

    # Validate Orders
    if cfg.orders and cfg.orders.enabled:
        records, errors = validate_csv(cfg.orders.path, OrderRecord)
        data_store['orders'] = records
        all_errors.extend(errors)

    # Validate Ads
    if cfg.ads and cfg.ads.enabled:
        records, errors = validate_csv(cfg.ads.path, AdRecord)
        data_store['ads'] = records
        all_errors.extend(errors)

    # Validate Customers
    if cfg.customers and cfg.customers.enabled:
        records, errors = validate_csv(cfg.customers.path, CustomerRecord)
        data_store['customers'] = records
        all_errors.extend(errors)
        
    return data_store, all_errors
