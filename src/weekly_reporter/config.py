from pydantic import BaseModel, ConfigDict
from typing import Optional

class DataSourceConfig(BaseModel):
    model_config = ConfigDict(extra='forbid')
    path: str
    enabled: bool = True

class ReportConfig(BaseModel):
    model_config = ConfigDict(extra='forbid')
    orders: DataSourceConfig
    ads: DataSourceConfig
    # Customers is optional. If omitted, it defaults to None (disabled).
    customers: Optional[DataSourceConfig] = None
    output_dir: str = "output"
