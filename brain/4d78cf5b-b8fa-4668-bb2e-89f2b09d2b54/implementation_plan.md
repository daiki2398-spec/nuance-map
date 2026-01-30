# Nuance Map Phase 3: Commercialization & Reliability Architecture

To achieve "Paid Subscription" level reliability, we move from a simple script to a robust architecture.

## 1. Architecture Changes

### Frontend (Reliability)
*   **Current**: Raw HTML/JS served by Python HTTP.
*   **New**: **Vite + Vanilla JS** (Bundled, Optimized).
*   **Auth**: **Supabase Auth** (Email/Password, Google Login).
*   **Payment UI**: Pricing page with Stripe Checkout link.

### Backend (Responsibility)
*   **Current**: Simple Search Endpoint.
*   **New**: **Authenticated API**.
    *   Middleware verifies JWT token from Supabase.
    *   Tracks "Daily Search Count" in Database (PostgreSQL).
    *   Rejects request if count > 5 (unless "Pro").

### Database (PostgreSQL - Supabase)
Tables needed:
1.  `profiles`:
    *   `id` (uuid, references auth.users)
    *   `is_pro` (boolean)
    *   `stripe_customer_id` (text)
2.  `search_logs`:
    *   `user_id` (uuid)
    *   `query` (text)
    *   `created_at` (timestamp, for daily limit reset)

## 2. Step-by-Step Execution

1.  **Frontend Migration**: Move to Vite structure.
2.  **Supabase Setup**: Connect to a free Supabase project.
3.  **Auth UI**: Create beautiful Login/Signup pages using the Premium Design.
4.  **Backend Guard**: Update FastAPI to decode Supabase TOKENS.
5.  **Limit Logic**: If user is FREE, check `search_logs` count for today.

## 3. Stripe Integration Strategy
We will use **Stripe Checkout** (simplest integration).

1.  **Frontend**:
    *   Add "Upgrade" button.
    *   On click, call Backend `/create-checkout-session` (or just link to a static Payment Link if user ID is passed via client_reference_id? - Better to generate session for security).
    *   **Chosen path**: Use Stripe **Payment Links** for MVP simplicity, OR Backend constructs Session.
    *   *Decision*: Backend creates session to ensure `client_reference_id` (User ID) is attached.

2.  **Backend**:
    *   `POST /checkout`: Creates Stripe Session with `client_reference_id=user.id` and `success_url`.
    *   `POST /webhook`: Listens for `checkout.session.completed`.
        *   Extracts `client_reference_id`.
        *   Updates `profiles` table: `is_pro = true`, `stripe_customer_id = ...`.

3.  **Dependencies**: `stripe` package.

## 4. Why This Works
This structure ensures:
*   **Security**: Only authenticated users access the API (preventing abuse/cost explosion).
*   **Monetization**: We have a hard "switch" (`is_pro`) to gate features.
*   **Data**: You own the user list and search history.
