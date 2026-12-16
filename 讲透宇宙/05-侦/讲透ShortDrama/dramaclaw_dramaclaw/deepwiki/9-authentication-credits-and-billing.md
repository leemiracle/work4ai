<!-- source: DeepWiki mcp.deepwiki.com · repo dramaclaw/dramaclaw · page 9 Authentication, Credits, and Billing · fetched 2026-11-12 -->

# Authentication, Credits, and Billing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/stores/auth-store.test.ts
- frontend/src/stores/auth-store.ts
- src/novelvideo/api/chapter_preview.py
- src/novelvideo/api/routes/chat.py
- src/novelvideo/api/routes/ingest.py
- src/novelvideo/api/routes/model_credits.py
- src/novelvideo/ports/credit_quote.py
- src/novelvideo/ports/local/credit_quote.py
- src/novelvideo/ports/local/usage.py
- src/novelvideo/ports/usage.py

</details>



DramaClaw provides a unified layer for user identity and resource consumption management. In the Community Edition (CE), this layer is simplified for single-user local operation, while the architecture uses a "Port and Adapter" pattern to allow the Enterprise Edition (EE) to swap in multi-tenant authentication and real-time credit billing.

## High-Level Overview

The system bridges frontend identity state with backend resource metering through two primary mechanisms:
1.  **Authentication**: Manages session state via HttpOnly cookies and a Zustand-based frontend store.
2.  **Credit System**: Tracks consumption of AI services (LLM tokens, image generation, video rendering) via a `UsageMeter` port.

### System Interaction Diagram

The following diagram illustrates how the frontend `auth-store` interacts with backend routes and the billing ports.

**Auth and Billing Flow**
```mermaid
graph TD
    subgraph "Frontend (React)"
        Store["useAuthStore (Zustand)"]
        UI["CreditCostInline / BalanceBadge"]
    end

    subgraph "Backend API (FastAPI)"
        AuthRoute["/api/v1/auth/me"]
        CreditRoute["/api/v1/model-credits/quote"]
        TaskRoute["/api/v1/projects/.../tasks"]
    end

    subgraph "Ports & Adapters"
        UsagePort["UsageMeter (Protocol)"]
        QuotePort["CreditQuotePort (Protocol)"]
        LocalMeter["NoOpUsageMeter (CE Implementation)"]
    end

    Store -- "validateSession()" --> AuthRoute
    UI -- "GET" --> CreditRoute
    CreditRoute -- "generation_credit_quote()" --> QuotePort
    TaskRoute -- "reserve_feature_start_credits()" --> UsagePort
    QuotePort -.-> LocalMeter
    UsagePort -.-> LocalMeter
```
Sources: [frontend/src/stores/auth-store.ts:69-120](), [src/novelvideo/ports/usage.py:8-132](), [src/novelvideo/api/routes/model_credits.py:12-27]()

---

## Authentication and Login

DramaClaw CE is designed for single-user environments. By default, it operates in a "no-login" mode where the user is automatically identified as `admin`. However, the infrastructure for session validation is fully present to support the EE transition.

*   **Frontend Store**: The `useAuthStore` manages `username`, `role`, and `credit_balance`. It uses `persist` middleware to keep identity in `localStorage` but treats the HttpOnly cookie as the source of truth for API requests [frontend/src/stores/auth-store.ts:69-120]().
*   **Session Validation**: The `getCurrentUser` function polls `/api/v1/auth/me` to sync the local state with the backend session. It includes a 15-second TTL to deduplicate concurrent validation requests [frontend/src/stores/auth-store.ts:40-44]().
*   **Portability**: The backend uses `get_api_user` dependency injection, allowing the authentication logic to be swapped without changing business logic routes [src/novelvideo/api/routes/chat.py:156-165]().

For details, see [Authentication and Login](#9.1).

Sources: [frontend/src/stores/auth-store.ts:1-120](), [frontend/src/__tests__/stores/auth-store.test.ts:22-188]()

---

## Credit System and Usage Metering

The credit system ensures that expensive AI operations are quoted and authorized before execution. This prevents "runaway" costs and provides users with transparency regarding resource usage.

### Credit Quote and Metering Ports
The backend defines abstract protocols for billing that are implemented differently in CE and EE:
*   **`CreditQuotePort`**: Calculates the expected cost of an operation (e.g., generating 4 images with a specific model) [src/novelvideo/ports/credit_quote.py:19-27]().
*   **`UsageMeter`**: Handles the lifecycle of a credit transaction: `reserve` → `confirm` (on success) or `refund` (on failure) [src/novelvideo/ports/usage.py:8-64]().

### Billing Logic in Tasks
When a user starts a task (like `ingest_fast`), the system calculates "billable characters" and passes this to the task runner [src/novelvideo/api/routes/ingest.py:130-173](). If credits are insufficient or a billing rule is missing, the system throws a `BillingRuleNotConfiguredError`, which the frontend intercepts to show a standardized upgrade or top-up UI.

**Code Entity Mapping**
| Concept | Code Entity (Backend) | Code Entity (Frontend) |
| :--- | :--- | :--- |
| **Balance** | `get_user_credit_balance` | `useAuthStore.credit_balance` |
| **Quote** | `generation_credit_quote` | `CreditCostInline` component |
| **Meter** | `UsageMeter` (Protocol) | N/A (Backend only) |
| **Errors** | `BillingRuleNotConfiguredError` | `billing_rule_not_configured_payload` |

For details, see [Credit System and Usage Metering](#9.2).

Sources: [src/novelvideo/ports/usage.py:1-64](), [src/novelvideo/ports/credit_quote.py:1-27](), [src/novelvideo/api/routes/model_credits.py:1-27](), [src/novelvideo/api/routes/ingest.py:161-173]()

---

## Child Pages
- [Authentication and Login](#9.1) — Details on single-user auth, Zustand store implementation, and session deduplication.
- [Credit System and Usage Metering](#9.2) — Deep dive into the `UsageMeter` lifecycle, credit quoting for different model types, and billing error handling.

---

