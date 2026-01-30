import os
import pandas as pd
from typing import Dict, List
from datetime import datetime
from .utils import logger
from .config import ReportConfig

def generate_report(data_store: Dict[str, List], cfg: ReportConfig, dry_run: bool = False):
    output_dir = cfg.output_dir
    timestamp = datetime.now().strftime("%Y%m%d")
    filename = f"weekly_report_{timestamp}.xlsx"
    output_path = os.path.join(output_dir, filename)
    
    # Process Orders
    orders_df = pd.DataFrame([r.model_dump() for r in data_store.get('orders', [])])
    ads_df = pd.DataFrame([r.model_dump() for r in data_store.get('ads', [])])
    
    if orders_df.empty and ads_df.empty:
        logger.warning("No data to generate report.")
        return

    # Basic Aggregation
    summary_dfs = {}
    
    if not orders_df.empty:
        orders_df['date'] = pd.to_datetime(orders_df['date'])
        orders_weekly = orders_df.groupby(pd.Grouper(key='date', freq='W-MON'))['amount'].sum().reset_index()
        summary_dfs['Orders Weekly'] = orders_weekly

    if not ads_df.empty:
        ads_df['date'] = pd.to_datetime(ads_df['date'])
        ads_weekly = ads_df.groupby(pd.Grouper(key='date', freq='W-MON'))['cost'].sum().reset_index()
        summary_dfs['Ads Weekly'] = ads_weekly

    if dry_run:
        logger.info(f"[DRY-RUN] Would write to {output_path}")
        for name, df in summary_dfs.items():
            logger.info(f"[DRY-RUN] Sheet: {name}\n{df.to_string()}")
        return

    # Write Excel
    os.makedirs(output_dir, exist_ok=True)
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        for name, df in summary_dfs.items():
            df.to_excel(writer, sheet_name=name, index=False)
    
    logger.info(f"Report generated: {output_path}")
