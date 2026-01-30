import logging
import re
from typing import Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("weekly_reporter")

def mask_pii(text: str) -> str:
    """
    Masks email addresses.
    Example: user@example.com -> ***@example.com
    (Simple masking for demonstration)
    """
    if not text:
        return text
    # Simple email regex for masking
    return re.sub(r'([^@]+)(@[^@]+)', r'***\2', text)

def mask_customer_id(customer_id: str) -> str:
    """
    Masks customer ID.
    Example: C12345 -> C*****
    """
    if not customer_id:
        return customer_id
    if len(customer_id) <= 2:
        return "*" * len(customer_id)
    return customer_id[:1] + "*" * (len(customer_id) - 1)

def safe_log(msg: Any):
    # This is a placeholder. In a real scenario, we'd inspect msg to mask PII before logging.
    # For now, we rely on callers to use mask functions before logging sensitive fields.
    logger.info(msg)
