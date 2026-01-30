
import stripe
import os
from dotenv import load_dotenv

load_dotenv()
stripe.api_key = os.getenv("STRIPE_SECRET_KEY")

def get_price_id(product_id):
    try:
        prices = stripe.Price.list(product=product_id, limit=1)
        if prices.data:
            print(f"FOUND: {prices.data[0].id}")
        else:
            print("ERROR: No price found for this product.")
    except Exception as e:
        print(f"ERROR: {e}")

get_price_id("prod_TsuFVnAykXxdjh")
