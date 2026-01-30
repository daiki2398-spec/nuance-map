
# Walkthrough: Supabase Auth & Quota Integration

We have successfully integrated Supabase for user authentication and implemented a daily quota system in the backend.

## 1. What's New
- **Frontend Authentication**: Users can now Sign Up and Log In using the "Login / Sign in" button. The session token is sent with every search request.
- **Backend Security**: The `/search` endpoint is now protected. It verifies the Supabase JWT token and rejects unauthenticated requests (HTTP 401).
- **Quota System**: Validated against a `search_logs` table. Free users are limited to **5 searches per day**. Pro users (marked in `profiles`) are unlimited.
- **Direct API Integration**: The backend logic uses direct HTTP requests to Supabase to ensure reliability and avoid dependency conflicts.

## 2. Verification Steps

### Prerequisite: Run SQL Schema
You **MUST** run the supplied SQL schema in your Supabase Dashboard's SQL Editor to create the necessary tables (`profiles`, `search_logs`).
File: `src/database/schema.sql`

### Manual Testing
1.  **Frontend**: Open `http://localhost:5173`.
2.  **Login**: Click "Login / Sign in". Enter email.
    *   *Note*: Confirmation email might be required depending on your project settings.
3.  **Search**: Perform a search.
    *   **Success**: Results appear. The console shows "Searching for..." and no Auth errors.
    *   **Failure**: If not logged in, you will be prompted to login.
4.  **Quota Limit**:
    *   Perform 5 searches.
    *   The 6th search should trigger an alert: "Daily quota of 5 searches reached. Upgrade to Pro."

### Automated Verification
We ran a test script `src/frontend/test_middleware.js` to verify security:
```
Testing Backend Security...
No Token: Status 401 -> PASS
Invalid Token: Status 401 -> PASS
```
The backend correctly blocks unauthorized access.

## 3. Deployment Notes
- **Environment Variables**: Ensure `SUPABASE_URL` and `SUPABASE_KEY` are set in your deployment environment (Render/Vercel).
- **Stripe**: Next steps will involve linking the `is_pro` flag to Stripe subscriptions.

## 4. Stripe Integration (New)
We have added the "Upgrade to Pro" flow.

### Prerequisites
1.  **Stripe Keys**: Add `STRIPE_SECRET_KEY` and `STRIPE_WEBHOOK_SECRET` to your `.env` file.
2.  **Price ID**: Update `src/frontend/main.js` with your actual Stripe Price ID (currently placeholder).

### Webhook Setup
To test payments locally:
1.  Install Stripe CLI.
2.  Login: `stripe login`
3.  Listen: `stripe listen --forward-to localhost:8001/webhook`
4.  Update `.env` with the Webhook Secret output by the CLI.
5.  Trigger event: `stripe trigger checkout.session.completed`

### Verification
1.  Click "Upgrade to Pro" in the frontend.
2.  It should redirect to the Stripe Checkout page (if keys are valid).
3.  After payment, user is redirected back and `profiles.is_pro` should be updated (via webhook).
