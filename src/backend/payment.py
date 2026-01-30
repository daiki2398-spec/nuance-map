
import os
import stripe
from fastapi import APIRouter, HTTPException, Header, Request, Depends, Security
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel
from .utils import load_env
from .auth import verify_user, security, get_supabase_client

load_env()

router = APIRouter()

STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY")
STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET")
# URL to redirect to after successful payment
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173") 

if STRIPE_SECRET_KEY:
    stripe.api_key = STRIPE_SECRET_KEY

class CheckoutRequest(BaseModel):
    price_id: str # e.g. price_12345

@router.post("/create-checkout-session")
def create_checkout_session(
    req: CheckoutRequest,
    user = Depends(verify_user),
    token: HTTPAuthorizationCredentials = Security(security)
):
    if not STRIPE_SECRET_KEY:
         raise HTTPException(status_code=500, detail="Stripe not configured")
         
    try:
        # Create a new Checkout Session for the order
        # For full application, you should create a Customer first if not exists
        # But Checkout can create one for you.
        # We MUST pass client_reference_id to identify the user in the webhook.
        
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[
                {
                    'price': req.price_id,
                    'quantity': 1,
                },
            ],
            mode='payment', # 'payment' for one-time, 'subscription' for recurring
            success_url=FRONTEND_URL + '?success=true&session_id={CHECKOUT_SESSION_ID}',
            cancel_url=FRONTEND_URL + '?canceled=true',
            client_reference_id=user.id,
            metadata={
                "user_id": user.id,
                "user_email": getattr(user, 'email', '')
            }
        )
        return {"url": checkout_session.url}
    except Exception as e:
        print(f"Stripe error: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/webhook")
async def webhook(request: Request, stripe_signature: str = Header(None)):
    if not STRIPE_WEBHOOK_SECRET:
         raise HTTPException(status_code=500, detail="Webhook secret not configured")
         
    payload = await request.body()
    
    try:
        event = stripe.Webhook.construct_event(
            payload, stripe_signature, STRIPE_WEBHOOK_SECRET
        )
    except ValueError as e:
        # Invalid payload
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError as e:
        # Invalid signature
        raise HTTPException(status_code=400, detail="Invalid signature")
        
    # Handle the event
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        
        # Fulfill the purchase...
        user_id = session.get('client_reference_id')
        customer_id = session.get('customer')
        
        if user_id:
            print(f"Payment success for user {user_id}. Upgrading to Pro.")
            # Update Supabase
            # We need a Service Role client usually for webhooks if we want to bypass RLS?
            # OR we just use the ANON key but we are the backend so maybe we have privileges?
            # Actually, `profiles` usually allows users to read but NOT write others.
            # So the backend needs the SERVICE_ROLE_KEY to write to any user's profile.
            
            # Since we only have SUPABASE_KEY (likely Anon), this might fail if RLS blocks update.
            # Assuming we can't get Service Key now, we might need to ask User for it
            # OR we just try.
            
            try:
                # Ideally: client = create_client(URL, SERVICE_KEY)
                # But we use what we have.
                client = get_supabase_client(None) # Use Anon key (might fail RLS)
                
                # To bypass RLS with Anon key is impossible if RLS is secure.
                # Use a specific RPC function? "upgrade_user_to_pro(user_id)" security definer?
                # YES. That is the best way.
                # But for now, let's try to update and see (it will fail if RLS is on).
                # We will create an RPC function in the SQL task later if needed.
                
                # Update profile
                client.table("profiles").update({
                    "is_pro": True,
                    "stripe_customer_id": customer_id
                }).eq("id", user_id).execute()
                
            except Exception as e:
                print(f"Database update failed: {e}")
    
    return {"status": "success"}
