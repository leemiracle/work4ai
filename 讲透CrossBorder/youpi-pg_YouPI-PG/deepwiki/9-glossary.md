<!-- source: DeepWiki mcp.deepwiki.com · repo youpi-pg/YouPI-PG · page 9 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [assets/desktop-demo.gif](assets/desktop-demo.gif)
- [assets/mobile-demo.gif](assets/mobile-demo.gif)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [packages/db/src/repositories/customer.repository.js](packages/db/src/repositories/customer.repository.js)
- [packages/db/src/repositories/payment-session.repository.js](packages/db/src/repositories/payment-session.repository.js)
- [packages/db/src/sqlite-schema.sql](packages/db/src/sqlite-schema.sql)

</details>



## Purpose and Scope
This wiki page provides formal technical definitions for domain-specific concepts, architectural patterns, configuration flags, and protocol terms used across the YOUPI PG V2 codebase. Each term includes references to its implementing classes, repositories, database schemas, or configuration files.

---

## Technical Term Definitions

### 1. VPA (Virtual Payment Address)
A user-facing payment identifier (e.g., `merchant@okaxis`) used to route UPI transactions to a receiving bank account. In YOUPI PG, VPAs are managed per merchant and tied to receiving account records.
- **Pointers**: `packages/db/src/sqlite-schema.sql:19-30` [packages/db/src/sqlite-schema.sql:19-30](), `packages/db/src/repositories/receiving-account.repository.js` [packages/db/src/repositories/receiving-account.repository.js]()

### 2. UTR (Unique Transaction Reference)
A 12-digit bank reference number assigned by the remitter's or beneficiary's bank upon successful settlement of a payment transaction. Used by the attribution engine to match incoming bank observations to pending payment sessions.
- **Pointers**: `packages/db/src/sqlite-schema.sql:117` [packages/db/src/sqlite-schema.sql:117](), `packages/core/` [packages/core/]()

### 3. Paise / Minor Units
An integer representation of monetary amounts scaled up by 100 to avoid floating-point rounding inaccuracies (e.g., ₹499.00 is stored and processed as `49900` paise). All internal financial calculations, database constraints, and API contracts utilize minor units.
- **Pointers**: `packages/db/src/sqlite-schema.sql:77` [packages/db/src/sqlite-schema.sql:77](), `packages/common/` [packages/common/]()

### 4. Berry Protocol
The customer authentication subsystem leveraging WhatsApp OTP challenges for pre-checkout identity verification. It binds a mobile number to a verified session before presenting payment options.
- **Pointers**: `apps/payment-api/src/routes/customer.routes.js` [apps/payment-api/src/routes/customer.routes.js](), `packages/db/src/sqlite-schema.sql:35-50` [packages/db/src/sqlite-schema.sql:35-50]()

### 5. Single-Slot FIFO Queue
A concurrency control engine that ensures only one active payment session occupies a receiving account's VPA at any given time. Subsequent concurrent checkout attempts are placed into a First-In-First-Out queue with sequential position tracking.
- **Pointers**: `packages/db/src/sqlite-schema.sql:104-106` [packages/db/src/sqlite-schema.sql:104-106](), `packages/db/src/repositories/payment-session.repository.js:85-177` [packages/db/src/repositories/payment-session.repository.js:85-177]()

### 6. Observation Mesh
A tri-channel telemetry collection architecture comprising Android foreground apps, Google Messages Web SMS automators (`apps/sms-observer`), and Gmail OAuth inbox scrapers (`apps/gmail-observer`) that ingest bank credit notifications.
- **Pointers**: `packages/db/src/sqlite-schema.sql:109-123` [packages/db/src/sqlite-schema.sql:109-123](), `apps/sms-observer/` [apps/sms-observer/](), `apps/gmail-observer/` [apps/gmail-observer]()

### 7. L1/L2 Verification
The tiered payment confirmation system. **Level 1 (L1)** represents observation ingestion matching by amount and account. **Level 2 (L2)** represents cryptographic signature verification, UTR uniqueness validation, and multi-source corroboration.
- **Pointers**: `packages/db/src/sqlite-schema.sql:91-93` [packages/db/src/sqlite-schema.sql:91-93](), `packages/core/` [packages/core/]()

### 8. False Narrative
A testing and simulation mechanism allowing developers or automated harnesses to inject synthetic payment observations or bypass restrictions for end-to-end integration testing.
- **Pointers**: `apps/payment-api/` [apps/payment-api/]()

### 9. Test Mode
An operational state guarded by environment variables (`YOUPI_ALLOW_DEV_TOOLS`, `YOUPI_EXPOSE_DEV_OTP`) that enables mock OTP exposure in API responses and simulation endpoints (`/admin/dev/*`). Disabled by default in production.
- **Pointers**: `docs/CONFIGURATION.md:27-28` [docs/CONFIGURATION.md:27-28]()

### *Diagram: Slot Exclusivity & FIFO Queue (Code Space)*
```mermaid
graph TD
    A["PaymentSessionRepository"] -->|"acquireSlotAtomic()"| B["payment_sessions"]
    B -->|"idx_one_slot_per_receiving_account"| C{"VPA Slot Busy?"}
    C -->|"No"| D["Status: ACTIVE (5 min window)"]
    C -->|"Yes"| E["Status: QUEUED (Assign queue_position)"]
```
Sources: `packages/db/src/repositories/payment-session.repository.js:85-177` [packages/db/src/repositories/payment-session.repository.js:85-177](), `packages/db/src/sqlite-schema.sql:101-106` [packages/db/src/sqlite-schema.sql:101-106]()

---

### 10. Control Center
A local process supervisor running on port `8090` responsible for starting, stopping, restarting microservice apps, and streaming operational logs.
- **Pointers**: `docs/CONFIGURATION.md:8` [docs/CONFIGURATION.md:8]()

### 11. Deployment Prefix
The base URL path or domain routing configuration prefix used when deploying microservices behind reverse proxies or custom domains (e.g., `https://pay.yourdomain.com`).
- **Pointers**: `README.md` [README.md]()

### 12. SSE Topics
Server-Sent Events channels used to push real-time transaction state updates, queue position shifts, and payment success notifications to browser clients.
- **Pointers**: `apps/payment-api/` [apps/payment-api/](), `apps/checkout-portal/` [apps/checkout-portal/]()

### 13. Counter Modes
Offline or semi-automated merchant till modalities (`CASH_COUNTER`, `CARD_COUNTER`) where payments are collected physically at the point of sale rather than digitally via UPI rails.
- **Pointers**: `AGENTS.md:162` [AGENTS.md:162](), `packages/common/` [packages/common/]()

### 14. Device Binding
The cryptographic association between a registered Android telemetry device (identified by a signing key hash) and a merchant account to authorize signed observation uploads.
- **Pointers**: `packages/db/src/sqlite-schema.sql:90` [packages/db/src/sqlite-schema.sql:90](), `packages/db/src/sqlite-schema.sql:128-138` [packages/db/src/sqlite-schema.sql:128-138]()

### 15. Slot Exclusivity
A database-enforced structural invariant ensuring that at most one payment session per receiving account can be in an `ACTIVE` or `PROCESSING` state simultaneously, preventing race conditions during concurrent checkouts.
- **Pointers**: `packages/db/src/sqlite-schema.sql:101-106` [packages/db/src/sqlite-schema.sql:101-106](), `packages/db/src/repositories/payment-session.repository.js:85-113` [packages/db/src/repositories/payment-session.repository.js:85-113]()

### *Diagram: Observation Ingestion & Verification Pipeline (Code Space)*
```mermaid
graph TD
    A["SMS/Gmail/Android Observer"] -->|"POST /api/v1/pollers/observation"| B["payment_observations"]
    B -->|"idx_observations_match"| C["Verification Pipeline"]
    C -->|"L1 Check"| D["Amount & VPA Match"]
    C -->|"L2 Check"| E["UTR Uniqueness & Signature"]
    D & E --> F["PaymentSessionRepository.updateStatus(SUCCESS)"]
```
Sources: `packages/db/src/sqlite-schema.sql:109-125` [packages/db/src/sqlite-schema.sql:109-125](), `packages/db/src/repositories/payment-session.repository.js` [packages/db/src/repositories/payment-session.repository.js]()

---

Sources:
- `README.md` [README.md]()
- `AGENTS.md` [AGENTS.md]()
- `docs/CONFIGURATION.md` [docs/CONFIGURATION.md]()
- `packages/db/src/sqlite-schema.sql` [packages/db/src/sqlite-schema.sql]()
- `packages/db/src/repositories/payment-session.repository.js` [packages/db/src/repositories/payment-session.repository.js]()
- `packages/db/src/repositories/customer.repository.js` [packages/db/src/repositories/customer.repository.js]()