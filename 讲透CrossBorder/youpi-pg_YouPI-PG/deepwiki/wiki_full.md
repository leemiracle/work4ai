# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [assets/desktop-demo.gif](assets/desktop-demo.gif)
- [assets/mobile-demo.gif](assets/mobile-demo.gif)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)

</details>



YOUPI PG V2 is an independent, self-hosted, sovereign payment gateway designed for zero-fee UPI and counter transactions, utilizing a tri-channel observation mesh for automated banking verification [README.md:14-18] [AGENTS.md:10-11]. By eliminating traditional aggregator fees and routing settlements directly to bank accounts, it provides merchants with a sovereign payment infrastructure supported by WhatsApp pre-checkout authentication [README.md:17-18], real-time banking SMS/Gmail parsers [AGENTS.md:10], and an embedded SQLite persistence layer [README.md:43].

As a parent page, this document establishes the structural foundation of the monorepo, service topology, and architecture. For granular implementation details, refer to the child pages:
- [Payment Lifecycle End-to-End](#1.1) — Trace a payment from merchant button click through checkout, WhatsApp auth, FIFO queue slot, QR display, bank observation, verification, SUCCESS and webhook delivery.
- [Getting Started and Configuration](#1.2) — Installing, running dev vs production (`scripts/dev.js`, `scripts/start.js`), environment variables, ports, database bootstrap, `docs/` references.

---

## High-Level Architecture & Monorepo Topology

The system is organized as a monorepo containing decoupled backend services, frontend portals, shared domain engines, and database persistence layers. The architecture bridges client checkout requests with server-side API processing, observation ingestion, and asynchronous state verification.

### System Architecture and Code Entity Mapping

```mermaid
graph TD
    Client["Client Browser / youpi.js"] -->|"/checkout/:id"| CheckoutApp["apps/checkout-portal"]
    CheckoutApp -->|"/api/v1/payments"| PaymentAPI["apps/payment-api (createPaymentApp)"]
    PaymentAPI -->|State & Queueing| CoreEngine["packages/core (PaymentSessionRepository)"]
    PaymentAPI -->|WAL Persistence| Database["packages/db (sqlite-schema.sql)"]
    SMSObs["apps/sms-observer"] -->|"/api/v1/pollers/observation"| PaymentAPI
    GmailObs["apps/gmail-observer"] -->|"/api/v1/pollers/observation"| PaymentAPI
    AndroidObs["Android Foreground Service"] -->|Signed Payload| PaymentAPI
```
*Sources: [README.md:14-46](), [AGENTS.md:10-36]()*

### Monorepo Layout

The repository is structured into distinct top-level directories separating runtime applications, shared packages, utility scripts, and documentation:
- `apps/`: Houses runnable standalone services including `apps/payment-api`, `apps/checkout-portal`, `apps/merchant-admin`, `apps/sms-observer`, `apps/gmail-observer`, and `apps/control-center`.
- `packages/`: Contains reusable core libraries such as `packages/core` (business logic, verification, queues), `packages/db` (SQLite repositories and schema), `packages/common` (shared primitives, crypto, types), and `packages/observer-sdk`.
- `scripts/`: Operational helper scripts for development orchestration (`scripts/dev.js`), production startup (`scripts/start.js`), testing (`scripts/test-all.js`), and diagnostics.
- `docs/`: Reference guides covering configuration, architecture, integration, and administrative runbooks.

*Sources: [README.md:1-60](), [docs/CONFIGURATION.md:1-31]()*

---

## Service Port Topology and Environment Matrix

YOUPI PG V2 coordinates multiple local micro-services across defined TCP ports. The local process supervisor and supervisor dashboard coordinate these services during development and production runtimes.

| Service Name | Default Port | Primary Runtime Role |
| :--- | :--- | :--- |
| **Control Center** | `8090` | Local Process Supervisor (`docs/CONFIGURATION.md:8`) |
| **Payment API** | `6100` | Central Payment Core REST API (`docs/CONFIGURATION.md:9`) |
| **Checkout Portal** | `7000` | Customer-facing Checkout Page (`docs/CONFIGURATION.md:10`) |
| **Merchant Admin** | `6001` | Merchant Admin Dashboard SPA (`docs/CONFIGURATION.md:11`) |
| **Help Portal** | `3000` | Customer Payment Help Portal (`docs/CONFIGURATION.md:12`) |
| **Gmail Observer** | `6003` | Gmail Polling Service & OAuth Callback (`docs/CONFIGURATION.md:13`) |
| **SMS Observer** | `6002` | Google Messages / SMS Web Automator (`docs/CONFIGURATION.md:14`) |

*Sources: [docs/CONFIGURATION.md:5-31]()*

---

# Page: Payment Lifecycle End-to-End

# Payment Lifecycle End-to-End

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/payment-api/src/__tests__/payment-api.test.js](apps/payment-api/src/__tests__/payment-api.test.js)
- [apps/payment-api/src/routes/admin.routes.js](apps/payment-api/src/routes/admin.routes.js)
- [apps/payment-api/src/routes/checkout.routes.js](apps/payment-api/src/routes/checkout.routes.js)
- [assets/desktop-demo.gif](assets/desktop-demo.gif)
- [assets/mobile-demo.gif](assets/mobile-demo.gif)
- [packages/core/src/verification-pipeline.js](packages/core/src/verification-pipeline.js)

</details>



### Purpose and Scope
This page provides a deep technical trace of a payment transaction within the YOUPI-PG architecture. It covers the end-to-end lifecycle from the initial merchant trigger, through checkout session creation, WhatsApp authentication, FIFO queue slot allocation, dynamic QR rendering, tri-channel bank observation ingestion, attribution verification, status transition to `SUCCESS`, and finally, cryptographically signed webhook delivery to the merchant server.

Sources: `README.md:1-93`, `apps/payment-api/src/__tests__/payment-api.test.js:73-157`()

---

## 1. Merchant SDK Trigger and Session Creation
The lifecycle begins when a customer interacts with a merchant checkout interface. Using either the declarative `youpi.js` SDK or a direct REST API call to `/api/v1/payments`, a payment session is initialized [apps/payment-api/src/__tests__/payment-api.test.js:74-92]().

- **Endpoint**: `POST /api/v1/payments`
- **Handling**: The HTTP server parses the order details (`orderId`, `amount`, `currency`, `returnUrl`) and invokes the persistence layer via `PaymentSessionRepository`.
- **Slot Assignment**: If the receiving account's active slot is free, the session immediately transitions to `ACTIVE` with `queuePosition: 0`. If busy, it is placed in the FIFO queue (`QUEUED`, `queuePosition > 0`) [apps/payment-api/src/__tests__/payment-api.test.js:94-109]().

Sources: `apps/payment-api/src/__tests__/payment-api.test.js:74-109`()

---

## 2. Customer Identity and WhatsApp Berry Authentication
Before presenting the checkout QR or deep links, customer identity validation may be enforced.
- **Service**: `WhatsAppBerryService` and `customer.routes.js` manage customer registration, login, and pre-checkout OTP flows [apps/payment-api/src/__tests__/payment-api.test.js:158-183]().
- **Protocol**: The Berry protocol uses WhatsApp socket automation (`whatsapp-berry.service.js`) to dispatch 6-digit verification codes, establishing session cookies and enforcing device/ban validations before allowing the user to proceed to the payment interface.

Sources: `apps/payment-api/src/__tests__/payment-api.test.js:158-183`()

---

## 3. FIFO Queue Engine and Slot Exclusivity
Because UPI payments rely on a shared receiving Virtual Payment Address (VPA), YOUPI-PG enforces strict single-slot exclusivity to prevent amount collision ambiguities.
- **Queue Engine**: `QueueEngine` manages active and queued sessions. Only one session can be in `ACTIVE` or `PROCESSING` state for a given receiving account at any instant [apps/payment-api/src/routes/admin.routes.js:123-143]().
- **Slot Promotion**: When an active session reaches a terminal state (`SUCCESS`, `EXPIRED`, `CANCELLED`), the `QueueEngine` automatically promotes the next session in line (`QUEUED` $\to$ `ACTIVE`), generating a fresh UPI URI for the next customer [apps/payment-api/src/__tests__/payment-api.test.js:150-156]().

Sources: `apps/payment-api/src/routes/admin.routes.js:123-143()`, `apps/payment-api/src/__tests__/payment-api.test.js:150-156`()

---

## 4. Checkout Portal and QR Display
Once active, the client polls or opens an SSE stream to `/api/v1/checkout/:id/state` [apps/payment-api/src/__tests__/payment-api.test.js:111-118]().
- **Device Binding**: `checkSessionDeviceAccess` validates that the requesting browser/device matches the session's bound device fingerprint, mitigating duplicate or hijacked session attempts [apps/payment-api/src/routes/checkout.routes.js:11-80]().
- **UPI URI Construction**: The portal renders a dynamic vector SVG QR code encoding a standard `upi://pay?pa=...&am=...&tr=...` URI along with a dual countdown timer [README.md:74-75]().
- **Manual Override**: Users can click *"PAYMENT DONE — CHECK MY PAYMENT"* (`POST /api/v1/checkout/:id/payment-done`), which shifts the session into `PROCESSING` state while awaiting backend bank observation [apps/payment-api/src/__tests__/payment-api.test.js:120-126]().

Sources: `apps/payment-api/src/routes/checkout.routes.js:11-80()`, `apps/payment-api/src/__tests__/payment-api.test.js:111-126`()

---

## End-to-End Payment Flow Diagram

```mermaid
sequenceDiagram
    participant Merchant as "MerchantClient"
    participant API as "HttpServer (payment-api)"
    participant Queue as "QueueEngine"
    participant SessionRepo as "PaymentSessionRepository"
    participant Pipeline as "PaymentVerificationPipeline"
    participant Webhook as "WebhookEngine"

    Merchant->>API: POST /api/v1/payments (orderId, amount)
    API->>SessionRepo: create()
    API->>Queue: allocateSlot()
    Queue-->>API: Status: ACTIVE (queuePosition: 0)
    API-->>Merchant: 201 Created (paymentId, checkoutUrl)
    
    Note over Merchant,API: Customer scans QR / clicks app deep-link
    
    Merchant->>API: POST /api/v1/checkout/:id/payment-done
    API->>SessionRepo: updateStatus(PROCESSING)
    
    Note over API,Pipeline: Tri-Channel Observer detects bank SMS/Gmail
    
    API->>Pipeline: process(observation)
    Pipeline->>SessionRepo: findActiveByAmountAndAccount()
    SessionRepo-->>Pipeline: matchingSession
    Pipeline->>SessionRepo: updateStatus(SUCCESS)
    Pipeline->>Webhook: dispatch(SUCCESS_PAYLOAD)
    Webhook-->>Merchant: POST /webhook (HMAC-SHA256 Signed)
```
Sources: `apps/payment-api/src/__tests__/payment-api.test.js:74-149()`

---

## 5. Bank Observation Ingestion and Verification Pipeline
When a bank credits the receiving account, an observer (Android app, SMS observer, or Gmail OAuth poller) captures the incoming notification and forwards it to the ingestion endpoint (`POST /api/v1/pollers/events`) [apps/payment-api/src/__tests__/payment-api.test.js:128-137]().

- **Pipeline Execution**: The payload enters `PaymentVerificationPipeline.process()` in `packages/core/src/verification-pipeline.js`, executing 6 defensive stages [packages/core/src/verification-pipeline.js:120-196]():
  1. **Load + Normalize**: Raw text slicing (capped at 16,384 chars to prevent ReDoS) and normalization of timestamps and senders.
  2. **Source Filtering**: Rejection of personal SMS or unverified sender domains.
  3. **Parser Extraction**: Regular expression matching for exact amounts (`Rs/₹`), transaction types (`CR/CREDIT`), and 12-digit UTR references.
  4. **Session Verification**: Cross-checking against active sessions for matching amount, receiving account, and timeline constraints.
  5. **Security Engine**: Scanning for known fraud injection patterns (`FRAUD_PATTERNS`) and executing automatic blacklisting if malicious payloads are detected [packages/core/src/verification-pipeline.js:23-43]().
  6. **Attribution**: Mapping the observation to the correct payment session and assigning an outcome status (`SUCCESS`) [apps/payment-api/src/__tests__/payment-api.test.js:140-143]().

Sources: `packages/core/src/verification-pipeline.js:1-196()`, `apps/payment-api/src/__tests__/payment-api.test.js:128-143()`

---

## 6. Verification and Attribution State Flow

```mermaid
graph TD
    A["RawObservationInput"] --> B["Stage1_NormalizeAndPreserve"]
    B --> C["Stage2_SourceSenderFiltering"]
    C --> D["Stage3_ParserExtraction"]
    D -->|Match Failed| E["REJECTED"]
    D -->|Match Success| F["Stage4_SessionVerification"]
    F -->|No Active Session| G["UNRESOLVED"]
    F -->|Session Found| H["Stage5_SecurityAndFraudCheck"]
    H -->|Fraud Detected| I["AUTO_BAN & REJECT"]
    H -->|Legitimate| J["Stage6_AttributionSUCCESS"]
    J --> K["PaymentSessionRepository_UpdateSUCCESS"]
    K --> L["WebhookEngine_DispatchSignedWebhook"]
```
Sources: `packages/core/src/verification-pipeline.js:46-80()`

---

## 7. SUCCESS State Transition and Webhook Delivery
Upon successful attribution in Stage 6 of the pipeline:
1. The payment session status is updated to `SUCCESS`, recording the completion timestamp [apps/payment-api/src/__tests__/payment-api.test.js:145-149]().
2. The `QueueEngine` releases the slot for the receiving account and promotes any subsequent queued session [apps/payment-api/src/__tests__/payment-api.test.js:150-156]().
3. The `WebhookEngine` constructs a signed server-to-server payload containing the payment details, signs it using HMAC-SHA256 with the merchant's secret key (`X-Gateway-Signature`), and delivers it to the merchant's configured webhook URL with automatic retry handling.

Sources: `apps/payment-api/src/__tests__/payment-api.test.js:145-156()`

---

# Page: Getting Started and Configuration

# Getting Started and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [apps/payment-api/src/services/tunnel-manager.js](apps/payment-api/src/services/tunnel-manager.js)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [packages/common/src/runtime-config.js](packages/common/src/runtime-config.js)
- [packages/common/src/tunnel-command.js](packages/common/src/tunnel-command.js)
- [scripts/dev.js](scripts/dev.js)
- [scripts/start.js](scripts/start.js)

</details>



## Purpose and Scope
This page details the initialization, runtime configuration, environment parameter management, and startup sequences for YOUPI PG V2. It covers the architectural divergence between local development mode (`scripts/dev.js`) and production mode (`scripts/start.js`), environment variables and secret generation, service port allocation and Cloudflare route derivation (`packages/common/src/runtime-config.js`), database migration bootstrapping, and secure background tunnel management (`packages/common/src/tunnel-command.js` and `apps/payment-api/src/services/tunnel-manager.js`).

---

## 1. Runtime Startup Scripts: Development vs. Production

YOUPI PG V2 enforces strict separation between local development and production runtimes. Bootstrapping is managed via two distinct entry points in the `scripts/` directory.

### Development Mode (`scripts/dev.js`)
When running in local development, `scripts/dev.js` sets `YOUPI_MODE='localhost'` and `NODE_ENV='development'` [scripts/dev.js:6-7]. The boot sequence performs the following:
1. **Database Bootstrap**: Invokes `runMigrations()` to verify and seed the local SQLite database and default merchant records [scripts/dev.js:13-16].
2. **Optional Tunneling**: Checks for `CLOUDFLARE_TUNNEL_COMMAND` or persisted merchant branding configurations, invoking `startCloudflaredSafely()` if a valid tunnel token is present [scripts/dev.js:18-29].
3. **Control Center Launch**: Starts the local process supervisor via `startControlCenter(8090)` and triggers `cc.processManager.startAll()` to spin up modular gateway services [scripts/dev.js:31-38].
4. **Graceful Shutdown**: Registers `SIGINT` and `SIGTERM` handlers to cleanly terminate child processes and tunnel sockets [scripts/dev.js:53-71].

### Production Mode (`scripts/start.js`)
Production initialization (`scripts/start.js`) enforces strict authoritative constraints:
1. **Mode Enforcement**: Automatically sets `YOUPI_MODE='production'` and `NODE_ENV='production'`, loading variables from `.env` via `process.loadEnvFile()` [scripts/start.js:15-24].
2. **Domain Validation**: Validates that a Cloudflare domain (`CLOUDFLARE_DOMAIN` or merchant branding) is explicitly configured [scripts/start.js:36-52]. Unlike development, production startup **fails immediately** with an error code if the domain is missing rather than falling back to `localhost` [scripts/start.js:48-51].
3. **Runtime URL Resolution**: Resolves all public endpoints using `resolveRuntimeUrls()` [scripts/start.js:54-64].
4. **Supervisor & Process Activation**: Launches the process supervisor on port `8090` and boots production core services [scripts/start.js:77-83].

Title: "System Boot Sequence and Runtime Execution Flow"
```mermaid
graph TD
    subgraph "Execution Entry"
        Dev[scripts/dev.js] -->|YOUPI_MODE=localhost| CommonBoot[runMigrations]
        Prod[scripts/start.js] -->|YOUPI_MODE=production| ProdCheck{Domain Configured?}
    end

    subgraph "Validation & Config"
        ProdCheck -->|No| ExitError[Process.exit 1 Configuration Error]
        ProdCheck -->|Yes| Resolve[resolveRuntimeUrls]
        CommonBoot --> CheckTunnel{Tunnel Command?}
        Resolve --> CheckTunnel
    end

    subgraph "Process Supervision"
        CheckTunnel -->|Yes| Tunnel[startCloudflaredSafely]
        CheckTunnel -->|No| CC[startControlCenter port 8090]
        Tunnel --> CC
        CC --> StartAll[cc.processManager.startAll]
    end

    style Dev fill:#f9f,stroke:#333,stroke-width:2px
    style Prod fill:#f9f,stroke:#333,stroke-width:2px
    style ExitError fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: `scripts/dev.js:1-72`, `scripts/start.js:1-120`

---

## 2. Environment Parameters and Secret Management

All environment configurations and cryptographic secrets are managed via an environment file or system environment variables. 

### Key Environment Parameters Reference

| Variable | Default Value | Description |
| :--- | :--- | :--- |
| `NODE_ENV` | `development` | Runtime environment (`development` or `production`) [docs/CONFIGURATION.md:7] |
| `CONTROL_CENTER_PORT` | `8090` | Host port for the Local Process Supervisor [docs/CONFIGURATION.md:8] |
| `PAYMENT_API_PORT` | `6100` | Host port for the central Payment Core REST API [docs/CONFIGURATION.md:9] |
| `CHECKOUT_PORTAL_PORT` | `7000` | Host port for the customer-facing Checkout page [docs/CONFIGURATION.md:10] |
| `MERCHANT_ADMIN_PORT` | `6001` | Host port for the Merchant Admin Dashboard [docs/CONFIGURATION.md:11] |
| `ENCRYPTION_MASTER_KEY` | `64-hex chars` | 256-bit key for encrypting OAuth credentials and device keys [docs/CONFIGURATION.md:18] |
| `JWT_SECRET` | `32+ chars` | Secret key for customer and admin session tokens [docs/CONFIGURATION.md:19] |
| `PAYMENT_ACTIVE_WINDOW_MS` | `300000` | Duration of active payment slot (5 minutes = 300,000ms) [docs/CONFIGURATION.md:20] |
| `ADMIN_API_TOKEN` | auto-generated | Bearer token required by `/api/v1/admin/*` [docs/CONFIGURATION.md:24] |

### Cryptographic Secret Generation
Production deployments require high-entropy 256-bit keys for encryption and HMAC signing. Keys can be generated using Node.js native crypto:
```bash
node -e "console.log(require('crypto').randomBytes(32).toString('hex'))"
```
[docs/CONFIGURATION.md:38-41]

Sources: `docs/CONFIGURATION.md:1-44`

---

## 3. Port Matrix and Runtime URL Resolution

The codebase defines a strict port allocation schema (`SERVICE_PORTS`) in `packages/common/src/runtime-config.js` to ensure inter-service communication remains deterministic across development and production environments.

### Service Port Matrix

| Service Role | Port Number | Purpose |
| :--- | :--- | :--- |
| `CHECKOUT` | `7000` | Customer checkout portal & embedded UI hosting [packages/common/src/runtime-config.js:7] |
| `API` | `6100` | Payment Core REST API, SSE streams, and observer ingestion [packages/common/src/runtime-config.js:8] |
| `ADMIN` | `6001` | Merchant Admin Panel SPA [packages/common/src/runtime-config.js:9] |
| `GMAIL` | `6003` | Gmail OAuth callback and background inbox poller [packages/common/src/runtime-config.js:10] |
| `STORE` | `5000` | Reference/demo merchant store [packages/common/src/runtime-config.js:11] |

### Runtime URL Resolution Engine (`packages/common/src/runtime-config.js`)
The function `resolveRuntimeUrls()` [packages/common/src/runtime-config.js:100] inspects environment variables (`YOUPI_MODE`, `CLOUDFLARE_DOMAIN`, `DEPLOYMENT_PREFIX`) and constructs canonical URLs. In production, `deriveCloudflareRoutes()` maps subdomain prefixes to each service role (e.g., `<prefix>.<domain>` for checkout, `<prefix>-api.<domain>` for the payment API) [packages/common/src/runtime-config.js:28-88].

Title: "Runtime URL and Service Port Resolution Architecture"
```mermaid
graph TD
    subgraph "Configuration Input"
        Env[Environment Variables & Branding] --> Resolve[resolveRuntimeUrls]
    end

    subgraph "Mode Branching"
        Resolve --> ModeCheck{isProduction?}
        ModeCheck -->|True| Derive[deriveCloudflareRoutes]
        ModeCheck -->|False| Local[Localhost Fallback]
    end

    subgraph "Service Port Mappings SERVICE_PORTS"
        Derive --> R1[Checkout: 7000 -> prefix.domain]
        Derive --> R2[API: 6100 -> prefix-api.domain]
        Derive --> R3[Admin: 6001 -> prefix-admin.domain]
        Derive --> R4[Gmail: 6003 -> prefix-gmail.domain]
        Derive --> R5[Store: 5000 -> prefix-store.domain]
        
        Local --> L1[Checkout: http://localhost:7000]
        Local --> L2[API: http://localhost:6100]
        Local --> L3[Admin: http://localhost:6001]
        Local --> L4[Gmail: http://localhost:6003]
        Local --> L5[Store: http://localhost:5000]
    end

    style Resolve fill:#f9f,stroke:#333,stroke-width:2px
    style Derive fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: `packages/common/src/runtime-config.js:1-169`

---

## 4. Tunnel Management and Command Sanitization

When operators configure a Cloudflare Tunnel via the admin panel or environment variables, YOUPI PG securely extracts the tunnel token without executing raw untrusted shell strings.

### Key Components:
- **`buildCloudflaredInvocation(rawCommand)`**: Located in `packages/common/src/tunnel-command.js` [packages/common/src/tunnel-command.js:13]. It parses pasted commands (`cloudflared service install <token>` or `cloudflared tunnel run --token <token>`), validates the token format against `TOKEN_RE`, and constructs a safe argument array `['tunnel', '--no-autoupdate', 'run', '--token', token]` with `shell: false` [packages/common/src/tunnel-command.js:4-36].
- **`startCloudflaredSafely(rawCommand, options)`**: Spawns `cloudflared` as a detached child process with piped standard I/O, ensuring boot continues safely even if the binary is missing or invalid [packages/common/src/tunnel-command.js:38-59].
- **`TunnelManager` Class**: Located in `apps/payment-api/src/services/tunnel-manager.js` [apps/payment-api/src/services/tunnel-manager.js:9]. It extends `EventEmitter` to manage background tunnel lifecycle states (`STOPPED`, `STARTING`, `RUNNING`, `ERROR`), capturing up to 200 lines of stdout/stderr logs for live streaming to the control center and admin dashboard [apps/payment-api/src/services/tunnel-manager.js:10-127].

Title: "Cloudflare Tunnel Command Sanitization and Lifecycle Flow"
```mermaid
graph TD
    subgraph "Input Layer"
        Raw[Raw Pasted Operator Command] --> Build[buildCloudflaredInvocation]
    end

    subgraph "Sanitization & Extraction"
        Build --> Regex{Match Token Regex}
        Regex -->|Valid| Invocation[Construct Safe Argv Array]
        Regex -->|Invalid| Err[Throw Tunnel Error]
    end

    subgraph "Process Management"
    Invocation --> SafeSpawn[startCloudflaredSafely]
    SafeSpawn --> TM[TunnelManager class]
    TM --> Child[spawn cloudflared shell: false]
    Child -->|Stdout/Stderr| Logs[Live Ring Buffer Logs max 200]
    end

    style Build fill:#f9f,stroke:#333,stroke-width:2px
    style TM fill:#f9f,stroke:#333,stroke-width:2px
    style Child fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: `packages/common/src/tunnel-command.js:1-60`, `apps/payment-api/src/services/tunnel-manager.js:1-127`

---

## 5. Database Bootstrap and Migrations

Before any gateway service accepts traffic, the persistence layer must be initialized. 
- **Idempotent Evolution**: The migration engine (`runMigrations()`) inspects the SQLite database schema, creates missing tables, applies column backfills, and establishes WAL journal mode [scripts/dev.js:15-16, scripts/start.js:31-33].
- **Default Seeding**: Automatically seeds default merchant accounts, Virtual Payment Addresses (VPAs), demo customer profiles, and initial webhook secrets if none exist [scripts/dev.js:16].

Sources: `scripts/dev.js:13-17`, `scripts/start.js:30-34`

---

# Page: Payment API Service

# Payment API Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/payment-api/src/index.js](apps/payment-api/src/index.js)
- [apps/payment-api/src/server.js](apps/payment-api/src/server.js)

</details>



The `apps/payment-api` application serves as the core backend API and orchestration engine for YOUPI PG V2. It is built around a lightweight, zero-dependency custom HTTP server and application factory that coordinates persistence repositories, payment engines, event-driven SSE broadcasting, and specialized route namespaces. 

For details on how the service is structured and booted, see [apps/payment-api/src/index.js:52-116]() and [apps/payment-api/src/server.js:14-40]().

### Payment API Architecture and Code Mapping

The following diagram bridges natural language architectural concepts to the underlying code entities within `apps/payment-api` and its dependent packages.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["App Factory"] --> B["Custom HTTP Server"]
        B --> C["Core Engines"]
        C --> D["Route Namespaces"]
        D --> E["Event & SSE Bus"]
    end

    subgraph "Code Entity Space"
        A1["createPaymentApp() @ apps/payment-api/src/index.js"] --> B1["HttpServer @ apps/payment-api/src/server.js"]
        B1 --> C1["QueueEngine, TimingEngine, AttributionEngine @ packages/core"]
        C1 --> D1["registerPaymentRoutes, registerAdminRoutes @ apps/payment-api/src/routes/"]
        D1 --> E1["eventEmitter & broadcastSse() @ apps/payment-api/src/index.js"]
    end

    A ---> A1
    B ---> B1
    C ---> C1
    D ---> D1
    E ---> E1
```
Sources: [apps/payment-api/src/index.js:52-116](), [apps/payment-api/src/server.js:14-40]()

---

## Sub-Topics and Child Pages

### 2.1 HTTP Server and App Bootstrap
The application entry point initializes the database, executes idempotent migrations, instantiates all domain repositories and core engines, and wires up security headers and request body parsing [apps/payment-api/src/index.js:52-116](), [apps/payment-api/src/server.js:1-174](). The custom `HttpServer` class provides native routing, CORS handling, guards execution, and Server-Sent Events (SSE) keepalive streaming [apps/payment-api/src/server.js:14-240]().

For details, see [HTTP Server and App Bootstrap](#2.1).
Sources: [apps/payment-api/src/index.js:52-116](), [apps/payment-api/src/server.js:1-240]()

### 2.2 Checkout and Payments Routes
Endpoints under `/api/v1/payments` and `/api/v1/checkout` manage the end-to-end customer session lifecycle. These routes handle session creation, device binding, payment method selection, Cash on Delivery (COD) placement, session cancellation, expiration tracking, and real-time SSE stream initialization for the checkout portal.

For details, see [Checkout and Payments Routes](#2.2).
Sources: [apps/payment-api/src/index.js:44-45]()

### 2.3 Admin Routes
The `/api/v1/admin` namespace provides merchant operators with comprehensive control over queue management, observer health monitoring, manual counter payment confirmations or declines, UPI account settings, COD orders, Cloudflare tunnel controls, Gmail OAuth integrations, WhatsApp connectivity, and security configuration.

For details, see [Admin Routes](#2.3).
Sources: [apps/payment-api/src/index.js:47]()

### 2.4 Customer Identity and WhatsApp Berry Auth
Customer authentication and registration workflows, along with OTP delivery mechanisms, are exposed via `customer.routes.js` [apps/payment-api/src/index.js:48](). Concurrently, the `WhatsAppBerryService` manages Baileys-based WhatsApp multi-device socket connections, QR and pairing code generation, OTP dispatch, session persistence, and ban enforcement [apps/payment-api/src/index.js:50]().

For details, see [Customer Identity and WhatsApp Berry Auth](#2.4).
Sources: [apps/payment-api/src/index.js:48-50]()

### 2.5 Auth Guards and Poller Routes
Admin endpoints and sensitive workflows are protected by rigorous token enforcement mechanisms implemented in `auth-guard.js` [apps/payment-api/src/index.js:43](). Additionally, the poller routes namespace (`pollers.routes.js`) handles observation ingestion from external bank credit monitors and observers [apps/payment-api/src/index.js:46]().

For details, see [Auth Guards and Poller Routes](#2.5).
Sources: [apps/payment-api/src/index.js:43-46]()

### 2.6 Developer Test Mode, Simulator and Tunnel Manager
To facilitate local development and automated testing, the service supports a false narrative switch, test mode ban bypasses, synthetic observation injection tooling, and the `TunnelManager` utility for controlling `cloudflared` tunnel subprocesses.

For details, see [Developer Test Mode, Simulator and Tunnel Manager](#2.6).
Sources: [apps/payment-api/src/index.js:52-116]()

---

## Event-Driven Lifecycle and SSE Coordination

The payment API relies on an internal `EventEmitter` to coordinate state transitions, webhook dispatches, queue promotions, and real-time client updates [apps/payment-api/src/index.js:74-195](). When a session status changes (such as success, expiration, or cancellation), events trigger automated webhooks and slot promotion handlers [apps/payment-api/src/index.js:152-195]().

### Event Loop and Real-Time Broadcast Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        EV["Event Trigger"] --> QF["Queue Slot Freed"]
        QF --> PN["Promote Next Session"]
        PN --> BC["SSE Broadcast"]
    end

    subgraph "Code Entity Space"
        EV1["eventEmitter.on('PAYMENT.SUCCESS') @ apps/payment-api/src/index.js"] --> QF1["handleSlotFreedAndPromote() @ apps/payment-api/src/index.js"]
        QF1 --> PN1["queueEngine.promoteNext() @ packages/core"]
        PN1 --> BC1["server.broadcastSse() @ apps/payment-api/src/server.js"]
    end

    EV ---> EV1
    QF ---> QF1
    PN ---> PN1
    BC ---> BC1
```
Sources: [apps/payment-api/src/index.js:74-195](), [apps/payment-api/src/server.js:69-84]()

---

# Page: HTTP Server and App Bootstrap

# HTTP Server and App Bootstrap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/payment-api/src/index.js](apps/payment-api/src/index.js)
- [apps/payment-api/src/server.js](apps/payment-api/src/server.js)

</details>



## Purpose and Scope

This page covers the architectural initialization and low-level HTTP transport layer of the payment gateway API (`apps/payment-api`). It details the application factory function `createPaymentApp`, the custom high-performance `HttpServer` router, the Server-Sent Events (SSE) broadcasting and keepalive infrastructure, security header policies, and strict request body parsing.

Sources: `[apps/payment-api/src/index.js:52-116]`, `[apps/payment-api/src/server.js:1-174]()`

---

## 1. Application Factory and Dependency Injection (`createPaymentApp`)

The `createPaymentApp` function acts as the central composition root for the payment API service (`apps/payment-api/src/index.js`). It initializes the SQLite persistence layer, executes database migrations, instantiates all core domain engines, registers event listeners, and mounts HTTP security guards and route handlers.

### Initialization Pipeline

1. **Database Bootstrap**: Resolves or accepts a custom SQLite database instance, ensures initialization, and runs idempotent migrations (`runMigrations`) which return the default merchant configuration `[apps/payment-api/src/index.js:52-55]()`.
2. **Repository Instantiation**: Initializes data access repositories including `MerchantRepository`, `ReceivingAccountRepository`, `CustomerRepository`, `CustomerSessionRepository`, `PaymentSessionRepository`, `ObservationRepository`, `SupportTicketRepository`, `AuditLogRepository`, and `DeviceRepository` `[apps/payment-api/src/index.js:64-72]()`.
3. **Core Engine Binding**: Constructs domain engines with injected dependencies:
   - `QueueEngine`: Manages single-slot FIFO queue state `[apps/payment-api/src/index.js:76-81]()`.
   - `TimingEngine`: Handles active and processing payment windows using configurable environment thresholds `[apps/payment-api/src/index.js:83-90]()`.
   - `AttributionEngine`: Links incoming bank observations to active checkout sessions `[apps/payment-api/src/index.js:92-98]()`.
   - `RecoveryEngine`: Reconciles stranded or stale sessions on startup `[apps/payment-api/src/index.js:100-107]()`.
   - `WebhookEngine`: Dispatches cryptographically signed webhook notifications to merchants `[apps/payment-api/src/index.js:109-113]()`.
4. **Event-Driven Workflow**: Configures `EventEmitter` listeners for payment lifecycle events (`PAYMENT.SUCCESS`, `PAYMENT.LEVEL1_VERIFIED`, `PAYMENT.FAILED`, `PAYMENT.EXPIRED`, `PAYMENT.CANCELLED`). When slots are freed, `handleSlotFreedAndPromote` automatically promotes the next queued payment session and broadcasts real-time SSE updates `[apps/payment-api/src/index.js:133-195]()`.

```mermaid
graph TD
    A["ClientRequest"] --> B["HttpServer"]
    B --> C["authGuard"]
    C --> D["RouteHandler"]
    D --> E["createPaymentApp"]
    E --> F["QueueEngine"]
    E --> G["TimingEngine"]
    E --> H["AttributionEngine"]
    E --> I["WebhookEngine"]
    F --> J["PaymentSessionRepository"]
    G --> J
    H --> J
    I --> K["MerchantRepository"]

    subCode1["apps/payment-api/src/index.js"]
    subCode2["apps/payment-api/src/server.js"]
    subCode3["apps/payment-api/src/auth-guard.js"]
```
*Diagram 1: Natural Language Space to Code Entity Space — Bootstrap and Request Dispatch Architecture*

Sources: `[apps/payment-api/src/index.js:52-195]()`

---

## 2. Custom HTTP Router and Server (`HttpServer`)

Instead of relying on heavy third-party web frameworks, `apps/payment-api` implements a lightweight, high-performance HTTP router class (`HttpServer`) in `apps/payment-api/src/server.js`.

### Routing and Middleware Guards

- **Route Registration**: The `register(method, pattern, handler)` method compiles path parameters (e.g., `/api/v1/checkout/:id/state`) into named regular expressions for fast path matching and parameter extraction `[apps/payment-api/src/server.js:27-40]()`. Convenience wrappers exist for `get`, `post`, and `delete` `[apps/payment-api/src/server.js:51-61]()`.
- **Middleware Guards**: The `use(guard)` method allows registering asynchronous or synchronous request guards that execute sequentially before route matching. If a guard evaluates to true (e.g., returning a `401 Unauthorized`), request processing terminates immediately `[apps/payment-api/src/server.js:43-49]`, `[apps/payment-api/src/server.js:203-211]()`.
- **CORS Preflight Handling**: Native handling of `OPTIONS` preflight requests injects necessary access control headers and returns `204 No Content` `[apps/payment-api/src/server.js:181-190]()`.

Sources: `[apps/payment-api/src/server.js:1-61]`, `[apps/payment-api/src/server.js:178-221]()`

---

## 3. Security Headers and Request Body Parsing

To protect against common web vulnerabilities, every response emitted by the gateway includes strict security headers and validated data formatting.

### Security Headers
`HttpServer` enforces a constant `BASE_SECURITY_HEADERS` block across all standard responses, SSE endpoints, and JSON payloads `[apps/payment-api/src/server.js:5-9]()`:
- `X-Content-Type-Options: nosniff`
- `Referrer-Policy: strict-origin-when-cross-origin`
- `X-Frame-Options: SAMEORIGIN`

### JSON Serialization and Body Parsing
- **`HttpServer.json(res, statusCode, data)`**: Serializes response objects while safely converting JavaScript `BigInt` values to strings to prevent serialization crashes, appending standard JSON content types, CORS headers, and security headers `[apps/payment-api/src/server.js:129-141]()`.
- **`HttpServer.parseBody(req)`**: Asynchronously reads incoming request streams, enforces a strict **2MB size ceiling** to prevent memory exhaustion attacks, and handles malformed JSON payloads gracefully by rejecting with descriptive errors `[apps/payment-api/src/server.js:146-173]()`.

Sources: `[apps/payment-api/src/server.js:5-9]`, `[apps/payment-api/src/server.js:129-173]()`

---

## 4. Server-Sent Events (SSE) Infrastructure

The gateway relies on Server-Sent Events for real-time frontend updates on checkout sessions and queue positions.

### Client Lifecycle and Keepalive

```mermaid
graph TD
    Client["CheckoutPortalBrowser"] -->|"GET /api/v1/checkout/:id/stream"| InitSSE["HttpServer.initSse"]
    InitSSE -->|"Write 200 OK + SSE Headers"| WriteConnected["Send connected event"]
    WriteConnected --> AddStore["Add res to sseClients Map topic"]
    AddStore --> PingLoop["Start 15s keepalive setInterval"]
    PingLoop -->|"': keepalive'"| Client
    Client -.->|"Close connection"| Cleanup["Remove res from map & clearInterval"]

    subCode1["apps/payment-api/src/server.js"]
    subCode2["apps/payment-api/src/server.js initSse"]
```
*Diagram 2: SSE Data Flow & Client Lifecycle*

- **Initialization (`initSse`)**: Upgrades response connections to `text/event-stream`, disables caching, registers the client response object inside the `sseClients` topic map, and starts a **15-second keepalive ping interval** (`: keepalive\n\n`) to prevent proxies from timing out idle connections `[apps/payment-api/src/server.js:91-124]()`.
- **Broadcasting (`broadcastSse`)**: Dispatches named events (e.g., `status_change`, `queue_update`) to all active client connections subscribed to a specific topic key, serializing `BigInt` properties safely `[apps/payment-api/src/server.js:69-84]()`.
- **Cleanup**: Automatically removes disconnected response streams and purges empty topic sets upon receiving connection `close` events `[apps/payment-api/src/server.js:117-123]()`.

Sources: `[apps/payment-api/src/server.js:69-124]()`

---

# Page: Checkout and Payments Routes

# Checkout and Payments Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/checkout-portal/src/views/checkout.html](apps/checkout-portal/src/views/checkout.html)
- [apps/payment-api/src/__tests__/payment-api.test.js](apps/payment-api/src/__tests__/payment-api.test.js)
- [apps/payment-api/src/routes/admin.routes.js](apps/payment-api/src/routes/admin.routes.js)
- [apps/payment-api/src/routes/checkout.routes.js](apps/payment-api/src/routes/checkout.routes.js)
- [apps/payment-api/src/routes/payments.routes.js](apps/payment-api/src/routes/payments.routes.js)
- [packages/common/src/state-transitions.js](packages/common/src/state-transitions.js)
- [packages/core/src/state-machine.js](packages/core/src/state-machine.js)

</details>



## Purpose and Scope
This document provides full technical documentation for the payment and checkout route infrastructure implemented in `apps/payment-api/src/routes/payments.routes.js` and `apps/payment-api/src/routes/checkout.routes.js`. These endpoints drive the customer payment experience, merchant session creation, idempotency, device fingerprint binding, method selection (UPI, COD, Counter modes), cancellation/expiration routines, real-time Server-Sent Events (SSE) streaming, and UPI server health evaluations (including the False Narrative developer override).

---

## 1. Payment Session Creation (`POST /api/v1/payments`)
Merchants initiate payment sessions by posting transaction details to `/api/v1/payments`. The route validates mandatory fields (`orderId`, `amount`), resolves the owning merchant, checks idempotency keys, handles existing order conflicts, converts currency into minor units (paise), and generates secure checkout URLs.

```mermaid
graph TD
    subCode["Code Entity Space"]
    subCode --> A["POST /api/v1/payments apps/payment-api/src/routes/payments.routes.js"]
    A --> B["HttpServer.parseBody(req) apps/payment-api/src/routes/payments.routes.js"]
    B --> C["merchantRepo.findById() apps/payment-api/src/routes/payments.routes.js"]
    C --> D["sessionRepo.findByOrderId() apps/payment-api/src/routes/payments.routes.js"]
    D --> E{"Existing Session?"}
    E -- Yes --> F{"Terminal Status?"}
    F -- Yes --> G["Return Existing SUCCESS or Retry Suffix"]
    F -- No --> H{"Device Mismatch?"}
    H -- Yes --> I["Return HTTP 409 DUPLICATE_SESSION_DETECTED"]
    H -- No --> J["Return Existing Active Session"]
    E -- No --> K["toPaise() packages/common"]
    K --> L["sessionRepo.create() / Queue Promotion"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Payment Creation and Idempotency Flow mapping natural language intent to code entities.*

Sources: `apps/payment-api/src/routes/payments.routes.js:51-166`, `apps/payment-api/src/__tests__/payment-api.test.js:73-156`

---

## 2. Checkout State, Device Binding & Security (`GET /api/v1/checkout/:id/state`)
The checkout portal fetches active session metadata through `GET /api/v1/checkout/:id/state`. Security is enforced by `checkSessionDeviceAccess()`, which binds anonymous sessions to the first requesting device ID or rejects cross-device hijacking attempts with an HTTP 409 conflict.

```mermaid
graph TD
    subCode2["Code Entity Space"]
    subCode2 --> A1["GET /api/v1/checkout/:id/state apps/payment-api/src/routes/checkout.routes.js"]
    A1 --> B1["checkSessionDeviceAccess() apps/payment-api/src/routes/checkout.routes.js"]
    B1 --> C1{"Is Terminal Status?"}
    C1 -- Yes --> D1["Allow Read Access"]
    C1 -- No --> E1{"Is Internal Service Request?"}
    E1 -- Yes --> D1
    E1 -- No --> F1{"session.deviceId Bound?"}
    F1 -- No --> G1["Bind requestingDeviceId via sessionRepo.bindDevice()"]
    F1 -- Yes --> H1{"Match requestingDeviceId?"}
    H1 -- Yes --> D1
    H1 -- No --> I1["Return HTTP 409 DUPLICATE_SESSION_DETECTED"]

    style A1 fill:#fff,stroke:#333,stroke-width:2px
    style B1 fill:#fff,stroke:#333,stroke-width:2px
    style C1 fill:#fff,stroke:#333,stroke-width:2px
    style D1 fill:#fff,stroke:#333,stroke-width:2px
    style E1 fill:#fff,stroke:#333,stroke-width:2px
    style F1 fill:#fff,stroke:#333,stroke-width:2px
    style G1 fill:#fff,stroke:#333,stroke-width:2px
    style H1 fill:#fff,stroke:#333,stroke-width:2px
    style I1 fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Device Access Control and Fingerprint Binding Architecture.*

Sources: `apps/payment-api/src/routes/checkout.routes.js:11-80`, `apps/payment-api/src/routes/checkout.routes.js:200-350`

---

## 3. Selling Modes and Method Selection
Merchants operate in either `ONLINE` or `OFFLINE` selling modes, resolved by `resolveSellingModeAndMethods()`. This determines whether Cash on Delivery (COD) or counter payment methods (`CASH_COUNTER`, `CARD_COUNTER`) are available alongside mandatory UPI rails.

| Selling Mode | Allowed Payment Methods | Configuration Rules |
| :--- | :--- | :--- |
| `ONLINE` | `UPI`, `COD` | UPI is mandatory. COD is enabled if configured or explicitly requested. |
| `OFFLINE` | `UPI`, `CASH_COUNTER`, `CARD_COUNTER` | Counter payment collection modes require offline merchant store configurations. |

Sources: `apps/payment-api/src/routes/admin.routes.js:8-82`, `apps/payment-api/src/routes/payments.routes.js:165-210`

---

## 4. Payment Progressions, Cancel/Expire & Payment Done
Customers interact with the checkout portal by declaring payment completion (`POST /api/v1/checkout/:id/payment-done`), transitioning the state from `ACTIVE` to `PROCESSING`. Sessions can also be explicitly cancelled or left to expire based on `TimingEngine` limits. All state changes strictly validate against allowed transitions in `VALID_TRANSITIONS`.

```mermaid
stateDiagram-v2
    [*] --> INITIATED
    INITIATED --> ACTIVE : "Auto-Activate / Queue Promotion"
    INITIATED --> QUEUED : "Queue Slot Full"
    QUEUED --> ACTIVE : "Slot Promotion"
    ACTIVE --> PROCESSING : "POST /payment-done"
    ACTIVE --> SUCCESS : "Tier-1 Bank Attribution"
    PROCESSING --> SUCCESS : "Observer Match"
    ACTIVE --> EXPIRED : "Timeout Elapsed"
    PROCESSING --> EXPIRED : "Processing Timeout"
    INITIATED --> CANCELLED : "User Cancel"
    ACTIVE --> CANCELLED : "User Cancel"
    SUCCESS --> [*]
    FAILED --> [*]
    EXPIRED --> [*]
    CANCELLED --> [*]
```
*Figure 3: Payment Session State Transition Graph.*

Sources: `packages/common/src/state-transitions.js:10-44`, `packages/core/src/state-machine.js:1-22`

---

## 5. Real-Time SSE Streams and UPI Server Health
The checkout portal maintains real-time synchronization through Server-Sent Events (`GET /api/v1/checkout/:id/stream`). Concurrently, `checkUpiServerHealth()` evaluates observer availability across Android SMS gateways and Gmail OAuth pollers. It supports a "False Narrative" developer override mode (`GREEN`, `YELLOW`, `RED`) for testing degraded bank network conditions.

Sources: `apps/payment-api/src/routes/checkout.routes.js:100-195`, `apps/payment-api/src/__tests__/payment-api.test.js:65-71`

---

# Page: Admin Routes

# Admin Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/payment-api/src/__tests__/payment-api.test.js](apps/payment-api/src/__tests__/payment-api.test.js)
- [apps/payment-api/src/routes/admin.routes.js](apps/payment-api/src/routes/admin.routes.js)
- [apps/payment-api/src/routes/checkout.routes.js](apps/payment-api/src/routes/checkout.routes.js)

</details>



This section details the implementation of the `/api/v1/admin` namespace within `apps/payment-api`, which serves as the backend control plane for the Merchant Admin Dashboard. It handles operational workflows including queue inspection, selling mode configuration (online vs. offline counters), payment method toggling, observer health monitoring, Cloudflare tunnel control, Gmail OAuth setup, WhatsApp Berry integration, and security/audit logging.

Sources: `apps/payment-api/src/routes/admin.routes.js:84-106`()

---

## Architecture and Administrative Request Routing

All administrative routes are registered via `registerAdminRoutes` in `apps/payment-api/src/routes/admin.routes.js` [apps/payment-api/src/routes/admin.routes.js:84-96](). Requests are authenticated via admin tokens and resolved to specific merchant entities using `resolveMerchant`, which checks query parameters, headers (`x-merchant-id`), or falls back to the default seeded merchant instance [apps/payment-api/src/routes/admin.routes.js:97-106]().

```mermaid
graph TD
    Client["Admin Dashboard SPA"] -->|HTTP Request| HttpServer["HttpServer Router"]
    HttpServer -->|Route Match| Reg["registerAdminRoutes()"]
    Reg -->|Resolve Merchant| ResMerchant["resolveMerchant()"]
    ResMerchant -->|Merchant ID / Default| DB["Database Repositories"]
    Reg -->|Queue Inspection| Queue["GET /api/v1/admin/queue"]
    Reg -->|Selling Mode Setup| Mode["resolveSellingModeAndMethods()"]
    Reg -->|Tunnel / Observers| Tunnel["globalTunnelManager"]

    subCode1["apps/payment-api/src/routes/admin.routes.js:84"]
    subCode2["apps/payment-api/src/routes/admin.routes.js:97"]
    subCode3["apps/payment-api/src/routes/admin.routes.js:8"]
```
*Figure 1: Control plane request routing from the HTTP server to domain services and database repositories.*

Sources: `apps/payment-api/src/routes/admin.routes.js:8-106`()

---

## Queue and Active Slot Inspection

The admin queue endpoint provides real-time visibility into the single-slot FIFO queue and receiving account states for a merchant [apps/payment-api/src/routes/admin.routes.js:109-145]().

### Endpoint: `GET /api/v1/admin/queue`
* **Implementation**: Located at `apps/payment-api/src/routes/admin.routes.js:109-145`().
* **Data Flow**:
  1. Resolves the target merchant ID from query parameters or `x-merchant-id` headers [apps/payment-api/src/routes/admin.routes.js:110]().
  2. Queries the active receiving account using `ctx.accountRepo.findActiveForMerchant` [apps/payment-api/src/routes/admin.routes.js:111]().
  3. Locates the current active or processing session (`ctx.sessionRepo.findCurrentActiveOrProcessing`) and reconciles account assignments if necessary [apps/payment-api/src/routes/admin.routes.js:123-133]().
  4. Fetches all pending queued sessions for the account via `ctx.sessionRepo.findQueuedSessions` [apps/payment-api/src/routes/admin.routes.js:135]().
  5. Returns a structured JSON payload containing receiving account status (`isSlotBusy`, `upiId`, `payeeName`), the `currentSlot` session details, and the ordered `queue` array [apps/payment-api/src/routes/admin.routes.js:137-144]().

Sources: `apps/payment-api/src/routes/admin.routes.js:109-145`()

---

## Selling Mode and Payment Methods Resolution

Merchants can operate in either online gateway mode or offline store counter mode. The helper `resolveSellingModeAndMethods` parses incoming configuration payloads against current branding states to normalize enabled payment methods and selling modes [apps/payment-api/src/routes/admin.routes.js:8-82]().

```mermaid
graph TD
    Input["Incoming Admin Payload / Body"] --> ResMode["resolveSellingModeAndMethods()"]
    ResMode --> CheckMode{"Selling Mode?"}
    CheckMode -->|ONLINE| OnlineMethods["UPI + COD"]
    CheckMode -->|OFFLINE| OfflineMethods["UPI + CASH_COUNTER + CARD_COUNTER"]
    OnlineMethods --> Sanitize["Strict Method Sanitization"]
    OfflineMethods --> Sanitize
    Sanitize --> Output["Normalized Branding & Enabled Methods"]

    subCode4["apps/payment-api/src/routes/admin.routes.js:8"]
    subCode5["apps/payment-api/src/routes/admin.routes.js:53"]
```
*Figure 2: Selling mode resolution and payment method filtering pipeline.*

### Key Logic in `resolveSellingModeAndMethods`
* **Selling Mode Detection**: Determines if `SellingMode.ONLINE` or `SellingMode.OFFLINE` is active based on explicit body parameters, counter instructions, or enabled payment methods [apps/payment-api/src/routes/admin.routes.js:8-23]().
* **Method Enforcement**: Ensures `PaymentMethod.UPI` is strictly mandatory and cannot be disabled in either mode [apps/payment-api/src/routes/admin.routes.js:53-55](). Conditionally appends `COD` for online stores or `CASH_COUNTER`/`CARD_COUNTER` for offline counters [apps/payment-api/src/routes/admin.routes.js:56-73]().

Sources: `apps/payment-api/src/routes/admin.routes.js:8-82`()

---

## Observers Health and External Integrations

Admin routes interface with observation telemetry, tunneling, and messaging services to maintain system operability.

* **UPI Server Health**: Leverages `checkUpiServerHealth` (shared with checkout diagnostics) to inspect SMS gateway and Gmail OAuth polling states, as well as developer false narrative overrides [apps/payment-api/src/routes/checkout.routes.js:100-155]().
* **Tunnel Management**: Integrates with `globalTunnelManager` (`apps/payment-api/src/services/tunnel-manager.js`) to provision and control Cloudflare tunnels on demand [apps/payment-api/src/routes/admin.routes.js:5]().
* **WhatsApp Berry Integration**: Utilizes `formatQrDataUrl` from `apps/payment-api/src/services/whatsapp-berry.service.js` to render pairing and authentication QR codes for WhatsApp notification channels [apps/payment-api/src/routes/admin.routes.js:6]().

Sources: `apps/payment-api/src/routes/admin.routes.js:5-6`(), `apps/payment-api/src/routes/checkout.routes.js:100-155`()

---

## Security, Auditing, and Access Control

Administrative endpoints enforce strict authorization guards:
* **Token Verification**: Requests to `/api/v1/admin/*` must supply valid admin bearer tokens or session cookies verified by security middleware.
* **Audit Logging**: Sensitive mutations (such as VPA updates, manual counter confirms/declines, and security bans) record audit trails via repository bindings (`ctx.auditRepo`), logging the actor type (`AuditActorType`), timestamp, and operation payload [apps/payment-api/src/routes/admin.routes.js:3]().

Sources: `apps/payment-api/src/routes/admin.routes.js:3-96`()

---

# Page: Customer Identity and WhatsApp Berry Auth

# Customer Identity and WhatsApp Berry Auth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/payment-api/package.json](apps/payment-api/package.json)
- [apps/payment-api/src/__tests__/whatsapp-berry-auth.test.js](apps/payment-api/src/__tests__/whatsapp-berry-auth.test.js)
- [apps/payment-api/src/routes/customer.routes.js](apps/payment-api/src/routes/customer.routes.js)
- [apps/payment-api/src/services/whatsapp-berry.service.js](apps/payment-api/src/services/whatsapp-berry.service.js)
- [package-lock.json](package-lock.json)

</details>



## Purpose and Scope
This page details the implementation of customer identity management, secure authentication flows, One-Time Password (OTP) dispatch, and WhatsApp integration within the YOUPI PG V2 payment gateway. It covers the REST endpoints defined in `customer.routes.js`, the socket and session management provided by `WhatsAppBerryService`, session cookie enforcement, and administrative WhatsApp controls.

Sources: `[apps/payment-api/src/routes/customer.routes.js:1-39]()`, `[apps/payment-api/src/services/whatsapp-berry.service.js:102-123]()`

---

## Customer Identity and Authentication REST Endpoints (`customer.routes.js`)

The gateway provides dedicated customer identity routes for registration, existence checks, OTP dispatch, and verification. These routes interact directly with `CustomerRepository` and `CustomerSessionRepository`.

### Core Authentication Routes

1. **`POST /api/v1/customer/check-user`**: Validates a mobile number and checks whether an account already exists in the database [apps/payment-api/src/routes/customer.routes.js:67-95]().
2. **`POST /api/v1/customer/send-otp`**: Generates a cryptographically secure 6-digit OTP using `crypto.randomInt()`, enforces rate-limiting/throttling via `isOtpThrottled()`, and dispatches the code via WhatsApp [apps/payment-api/src/routes/customer.routes.js:97-181]().
3. **`POST /api/v1/customer/verify-otp`**: Validates the submitted OTP against active challenges or database records, finalizes registration for new users, and issues a session token and `youpi_session` HTTP-only cookie [apps/payment-api/src/routes/customer.routes.js:1-38]().

### Throttling and Security Constants
To prevent abuse of the WhatsApp messaging channel and protect customers from message flooding, the OTP service enforces strict cooldowns and attempt limits:
* `OTP_MAX_ATTEMPTS`: Maximum incorrect guesses tolerated per issued OTP challenge (set to `5`) [apps/payment-api/src/routes/customer.routes.js:5-6]().
* `OTP_RESEND_COOLDOWN_MS`: Minimum gap between OTP requests for the same mobile number (set to `30 * 1000` ms) [apps/payment-api/src/routes/customer.routes.js:7-8]().

```mermaid
graph TD
    subgraph "Customer Action"
    A["Client Checkout or Login"] --> B["POST /api/v1/customer/check-user"]
    end
    subgraph "Repository Layer"
    B --> C["CustomerRepository.findByMobile"]
    end
    subgraph "OTP Dispatch & Verification"
    C --> D["POST /api/v1/customer/send-otp"]
    D --> E["isOtpThrottled"]
    E --> F["WhatsAppBerryService.sendOtp"]
    F --> G["POST /api/v1/customer/verify-otp"]
    G --> H["buildSessionCookie youpi_session"]
    end
```
*Sources: [apps/payment-api/src/routes/customer.routes.js:1-181](), [apps/payment-api/src/services/whatsapp-berry.service.js:102-173]*

---

## WhatsApp Berry Protocol Service (`WhatsAppBerryService`)

The `WhatsAppBerryService` class extends `EventEmitter` and manages the WhatsApp connection lifecycle, session persistence, QR code generation, pairing codes, and OTP message delivery.

### Initialization and Session Recovery
Upon instantiation, `WhatsAppBerryService` checks disk storage for existing credentials (`creds.json`) and session metadata (`whatsapp_session.json`) [apps/payment-api/src/services/whatsapp-berry.service.js:102-170]().

| Property / Method | Role & Description |
| :--- | :--- |
| `this.status` | Tracks connection state: `'DISCONNECTED'`, `'QR_READY'`, `'PAIRING_CODE_READY'`, `'CONNECTING'`, or `'CONNECTED'` [apps/payment-api/src/services/whatsapp-berry.service.js:110-110](). |
| `restoreSessionMeta()` | Scans `this.sessionPath` for existing credential folders and automatically restores active sessions [apps/payment-api/src/services/whatsapp-berry.service.js:125-170](). |
| `formatQrDataUrl()` | Normalizes raw pairing text into official WhatsApp Web deep links (`https://wa.me/settings/linked_devices#...`) and converts them into renderable Data URIs (PNG via `qrcode` or fallback SVG via `generateQrSvg`) [apps/payment-api/src/services/whatsapp-berry.service.js:58-100](). |

```mermaid
graph TD
    subgraph "Service Initialization"
    A["WhatsAppBerryService.constructor"] --> B["WhatsAppBerryService.restoreSessionMeta"]
    B --> C["loadDependencies berryprotocol"]
    end
    subgraph "Data Transformation"
    C --> D["formatQrDataUrl"]
    D --> E["generateQrSvg / qrcode.toDataURL"]
    end
    subgraph "Execution API"
    E --> F["POST /api/v1/admin/whatsapp/reconnect"]
    E --> G["POST /api/v1/admin/whatsapp/pairing-code"]
    E --> H["POST /api/v1/admin/whatsapp/disconnect"]
    end
```
*Sources: [apps/payment-api/src/services/whatsapp-berry.service.js:1-123](), [apps/payment-api/src/__tests__/whatsapp-berry-auth.test.js:152-195]*

---

## Administrative WhatsApp Endpoints

Administrators configure and manage the WhatsApp integration through authenticated management routes:

* **`/api/v1/admin/whatsapp/status`**: Reports the current connection status, phone number, and underlying engine version (`BerryProtocol v0.1.10`) [apps/payment-api/src/__tests__/whatsapp-berry-auth.test.js:152-160]().
* **`/api/v1/admin/whatsapp/reconnect`**: Triggers socket reconnection and generates a pairing QR code [apps/payment-api/src/__tests__/whatsapp-berry-auth.test.js:161-170]().
* **`/api/v1/admin/whatsapp/pairing-code`**: Accepts a target phone number (`phoneNumber`) and returns an 8-digit WhatsApp pairing code [apps/payment-api/src/__tests__/whatsapp-berry-auth.test.js:171-183]().
* **`/api/v1/admin/whatsapp/disconnect`**: Safely tears down the active WhatsApp socket session and clears stored credentials [apps/payment-api/src/__tests__/whatsapp-berry-auth.test.js:184-185]().

Sources: `[apps/payment-api/src/__tests__/whatsapp-berry-auth.test.js:152-194]()`, `[apps/payment-api/package.json:11-17]()`

---

## Session Cookies and Ban Enforcement

The gateway issues secure session cookies to authenticated customers using the `buildSessionCookie` helper function [apps/payment-api/src/routes/customer.routes.js:35-38]():

```javascript
function buildSessionCookie(token, maxAgeSeconds = 30 * 24 * 3600) {
  return `youpi_session=${token}; Path=/; Max-Age=${maxAgeSeconds}; HttpOnly; SameSite=Lax`;
}
```

* **HttpOnly & SameSite=Lax**: Protects against cross-site scripting (XSS) and cross-site request forgery (CSRF) vectors.
* **Ban Enforcement**: During session validation and checkout, customer identity records are checked against ban flags in `CustomerRepository`. Banned customers are immediately rejected with HTTP 403 Forbidden responses, halting checkout and queue slot acquisition.

Sources: `[apps/payment-api/src/routes/customer.routes.js:21-38]()`, `[apps/payment-api/src/__tests__/whatsapp-berry-auth.test.js:84-106]()`

---

# Page: Auth Guards and Poller Routes

# Auth Guards and Poller Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/payment-api/src/__tests__/auth-guard.test.js](apps/payment-api/src/__tests__/auth-guard.test.js)
- [apps/payment-api/src/auth-guard.js](apps/payment-api/src/auth-guard.js)
- [apps/payment-api/src/routes/pollers.routes.js](apps/payment-api/src/routes/pollers.routes.js)
- [packages/db/src/__tests__/auth-matrix.test.js](packages/db/src/__tests__/auth-matrix.test.js)

</details>



## Purpose and Scope
This document covers the technical implementation of access control, credential enforcement, and automated observer data ingestion within YouPI-PG V2. It details the request authentication guard (`auth-guard.js`), the privilege matrix governing admin versus observer scopes, development safety locks, and the poller integration endpoints (`pollers.routes.js`) utilized by Android, SMS, and Gmail observers to feed bank credit notifications into the verification and attribution engines.

Sources: `[apps/payment-api/src/auth-guard.js:1-75]`, `[apps/payment-api/src/routes/pollers.routes.js:1-32]`

---

## 1. Authentication Architecture and Token Enforcement (`auth-guard.js`)

The API service enforces security via token-based authorization applied globally through the HTTP server routing layer. The `authGuard` function intercepts incoming requests to inspect HTTP methods, request paths, headers, and query parameters.

### Key Functions and Token Tiers
- **`bearerToken(req)`**: Extracts and trims tokens from the standard `Authorization: Bearer <token>` HTTP header [apps/payment-api/src/auth-guard.js:13-17]().
- **`requiredLevel(method, pathname)`**: Evaluates request destination paths to determine authorization requirements [apps/payment-api/src/auth-guard.js:27-37]():
  - `null`: Public endpoints (e.g., static APK downloads, customer payment lookups).
  - `'observer'`: Endpoints accessible by either the Observer Token or the Admin Token (e.g., Gmail credentials sync, poller event ingestion).
  - `'admin'`: Endpoints strictly reserved for the Admin Token (e.g., merchant settings, queue manipulation, tunnel control).
- **`authGuard(req, res, pathname, url)`**: The primary interceptor function. It checks developer tool restrictions, resolves the required access tier, extracts bearer or query tokens (such as `?token=` for SSE streams), validates them using timing-safe comparisons (`safeEqual`), and short-circuits unauthorized traffic with a `401 Unauthorized` JSON response [apps/payment-api/src/auth-guard.js:43-68]().
- **`isAdminRequest(req)`**: Helper used by downstream route handlers to verify whether an incoming request possesses the master admin credential rather than an observer-level token [apps/payment-api/src/auth-guard.js:70-74]().

```mermaid
graph TD
    IncomingReq["Incoming HTTP Request"] --> CheckDev["isDevTool(pathname) & Production Check"]
    CheckDev -->|Blocked| Return403["Return 403 Dev Tools Disabled"]
    CheckDev -->|Allowed| EvalLevel["requiredLevel(method, pathname)"]
    EvalLevel -->|Null/Public| Pass["Allow Request (Next)"]
    EvalLevel -->|Observer/Admin| ExtractToken["bearerToken(req) or Query Token"]
    ExtractToken --> Validate["safeEqual against Admin/Observer Secrets"]
    Validate -->|Match| Pass
    Validate -->|Mismatch| Return401["Return 401 Unauthorized"]

    style IncomingReq fill:#none,stroke:#333,stroke-width:2px
    style Return403 fill:#none,stroke:#333,stroke-width:2px
    style Return401 fill:#none,stroke:#333,stroke-width:2px
    style Pass fill:#none,stroke:#333,stroke-width:2px
```

Sources: `[apps/payment-api/src/auth-guard.js:1-75]`, `[apps/payment-api/src/app.test.js]()`

---

## 2. Authentication Matrix & Privilege Enforcement

Routes are categorized into distinct security compartments. The authentication guard guarantees strict hierarchy enforcement: an observer token cannot access administrative functions, while the admin token holds universal privileges.

| Route Namespace / Path | Required Credential Level | Notes / Exceptions |
| :--- | :--- | :--- |
| `/api/v1/admin/sms-gateway/download-apk` | Public (`null`) | Static APK download for device pairing [apps/payment-api/src/auth-guard.js:5]() |
| `/api/v1/admin/gmail/credentials` | Observer (`'observer'`) | Synchronized automated email observer credentials [apps/payment-api/src/auth-guard.js:8]() |
| `/api/v1/admin/stream` | Admin (`'admin'`) | Supports `?token=` query parameter fallback for SSE EventSource [apps/payment-api/src/auth-guard.js:11]() |
| `/api/v1/admin/*` (General) | Admin (`'admin'`) | Queue control, merchant settings, counter confirmation [apps/payment-api/src/auth-guard.js:28-31]() |
| `POST /api/v1/pollers/events` | Observer (`'observer'`) | Universal observation ingestion channel [apps/payment-api/src/auth-guard.js:33]() |
| `POST /api/v1/checkout/:id/simulate-observation` | Admin (`'admin'`) | Dev simulator; blocked entirely in production unless explicitly overridden [apps/payment-api/src/auth-guard.js:35(), 47-50]() |

### Production Safety Locks for Developer Tools
When `NODE_ENV === 'production'`, any attempt to invoke developer simulators (such as synthetic observation injection or test-mode toggles) is rejected with a `403 Forbidden` response unless `YOUPI_ALLOW_DEV_TOOLS === 'true'`, preventing accidental exposure of simulation hooks in live environments [apps/payment-api/src/auth-guard.js:46-50]().

Sources: `[apps/payment-api/src/auth-guard.js:1-75]`, `[apps/payment-api/src/__tests__/auth-guard.test.js:1-144]`

---

## 3. Observer Ingestion and Poller Endpoints (`pollers.routes.js`)

The `registerPollerRoutes` module provides endpoints for observation mesh components (Android native app, SMS observers, Gmail scrapers) to push transaction notifications and poll active payment windows [apps/payment-api/src/routes/pollers.routes.js:17-29]().

### Active Window Polling (`GET /api/v1/pollers/active-window`)
Observers query this endpoint to retrieve all in-flight payment sessions (`ACTIVE` or `PROCESSING`), along with recently completed sessions, providing the necessary target state (amounts and receiving Virtual Payment Addresses) needed for intelligent notification filtering [apps/payment-api/src/routes/pollers.routes.js:34-65]().
- **Authorization**: Requires either an **Admin** token or an **Observer** token [apps/payment-api/src/routes/pollers.routes.js:37-40]().
- **Database Query**: Fetches sessions filtered by status and expiration bounds to minimize payload size [apps/payment-api/src/routes/pollers.routes.js:41-47]().

### Universal Observation Intake (`POST /api/v1/pollers/events`)
Receives raw bank notification strings, SMS dumps, or email payloads from authorized observers [apps/payment-api/src/routes/pollers.routes.js:68-154]().
- **Body Size Safeguard**: Rejects payloads exceeding `MAX_OBSERVATION_TEXT_CHARS` (64 KB) with a `413 Payload Too Large` status to prevent CPU/memory exhaustion attacks [apps/payment-api/src/routes/pollers.routes.js:13-15, 82-85]().
- **Security & Fraud Pipeline**: If `ctx.pipeline` is configured, observations pass through security evaluations. If `FRAUDULENT_PAYMENT_INJECTION` is detected, the request triggers an immediate `403 Forbidden` response, flags the threat, and bans the attacking customer account [apps/payment-api/src/routes/pollers.routes.js:87-109]().
- **Normalization & Attribution**: Standardizes message bodies using `BankSmsParser`, `BankEmailParser`, and `ObservationNormalizer`, then passes the normalized record to the `AttributionEngine` for session matching [apps/payment-api/src/routes/pollers.routes.js:122-152]().

Sources: `[apps/payment-api/src/routes/pollers.routes.js:1-154]`

---

## 4. Data Flow and Ingestion Pipeline

```mermaid
graph TD
    ObserverApp["Observer App / SDK"] -->|POST /api/v1/pollers/events| PollerRoute["registerPollerRoutes (pollers.routes.js)"]
    PollerRoute --> SizeCheck{Raw Text Length <= 64KB?}
    SizeCheck -->|No| Reject413["Return 413 Payload Too Large"]
    SizeCheck -->|Yes| PipelineCheck{Security Pipeline Present?}
    PipelineCheck -->|Yes| SecPipeline["ctx.pipeline.process()"]
    SecPipeline --> FraudMatch{Fraudulent Injection?}
    FraudMatch -->|Yes| BanCustomer["Return 403 & Ban Account"]
    FraudMatch -->|No| ParseMsg["BankSmsParser / BankEmailParser"]
    PipelineCheck -->|No| ParseMsg
    ParseMsg --> Normalizer["ObservationNormalizer.normalize()"]
    Normalizer --> Attribution["ctx.attributionEngine.processObservation()"]
    Attribution --> SuccessResp["Return 200 OK & Attribution Result"]

    style ObserverApp fill:#none,stroke:#333,stroke-width:2px
    style PollerRoute fill:#none,stroke:#333,stroke-width:2px
    style Reject413 fill:#none,stroke:#333,stroke-width:2px
    style BanCustomer fill:#none,stroke:#333,stroke-width:2px
    style SuccessResp fill:#none,stroke:#333,stroke-width:2px
```

Sources: `[apps/payment-api/src/routes/pollers.routes.js:67-154]`, `[packages/core/src/attribution.engine.js]()`

---

# Page: Developer Test Mode, Simulator and Tunnel Manager

# Developer Test Mode, Simulator and Tunnel Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/payment-api/src/__tests__/developer-payment-simulator.test.js](apps/payment-api/src/__tests__/developer-payment-simulator.test.js)
- [apps/payment-api/src/__tests__/developer-test-mode.test.js](apps/payment-api/src/__tests__/developer-test-mode.test.js)
- [apps/payment-api/src/services/tunnel-manager.js](apps/payment-api/src/services/tunnel-manager.js)
- [scripts/dev.js](scripts/dev.js)
- [scripts/start.js](scripts/start.js)

</details>



### Purpose and Scope
This page details the implementation of Developer Test Mode, the payment simulator, test mode ban bypass mechanisms, synthetic observation injection, and the `TunnelManager` cloudflared process control system within `apps/payment-api`. These facilities enable developers to test payment flows, inject synthetic bank credits (SMS, Gmail, Android), evaluate multi-stage verification pipelines without real banking hardware, and securely manage Cloudflare tunnels with live log streaming.

Sources: `apps/payment-api/src/__tests__/developer-test-mode.test.js`, `apps/payment-api/src/services/tunnel-manager.js`

---

## 1. Developer Test Mode and Expiration Lifecycle

Developer Test Mode provides an authenticated administrative toggle that temporarily bypasses strict device security and auto-ban mechanisms while facilitating dry-run testing. When enabled via the administrative interface, the system sets a strict server-side 10-minute expiration window (`testModeUntil` calculated as `Date.now() + 600000`) [apps/payment-api/src/__tests__/developer-test-mode.test.js:96-112].

The test mode status, enablement timestamp, and expiration time are stored persistently within the merchant branding configuration structure in the database (`MerchantRepository`), ensuring that browser refreshes or server process restarts maintain authoritative server-side state without resetting the countdown timer [apps/payment-api/src/__tests__/developer-test-mode.test.js:114-129].

```mermaid
graph TD
  Client["Client Admin / API"] -->|POST /api/v1/admin/dev/test-mode| Api["Payment API Router"]
  Api -->|Update Merchant Branding| Repo["MerchantRepository"]
  Repo -->|Persist JSON State| DB["SQLite Database"]
  DB -->|Authoritative State| Api
  Api -->|Return {enabled, testModeUntil, autoBanDisabled}| Client

  sub5["Sources: apps/payment-api/src/__tests__/developer-test-mode.test.js"]
  style sub5 fill:none,stroke:none
```
Sources: `apps/payment-api/src/__tests__/developer-test-mode.test.js:96-129`

---

## 2. Synthetic Observation Injection and Test Mode Guard

To test reconciliation pipelines without waiting for live bank notifications, the system exposes synthetic observation injection endpoints (e.g., `/api/v1/admin/dev/test-mode/inject` and `/api/v1/admin/dev/simulator/inject`) [apps/payment-api/src/__tests__/developer-test-mode.test.js:134-159, apps/payment-api/src/__tests__/developer-payment-simulator.test.js:176-188].

### Key Behaviors:
- **Test Mode Enforcement**: If Developer Test Mode is disabled (`enabled: false`), any attempt to invoke the simulator injection endpoints is intercepted and rejected with an HTTP `403 Forbidden` response [apps/payment-api/src/__tests__/developer-payment-simulator.test.js:176-188].
- **Auto-Ban Bypass**: When test mode is active, automatic security bans are suspended (`autoBanDisabled = true`) to prevent automated test cycles from blacklisting test client signatures [apps/payment-api/src/__tests__/developer-test-mode.test.js:96-104].
- **Multi-Stage Verification**: Injected SMS or Gmail payloads traverse the exact same parsing and verification stages (Stage 1 Loader, Stage 2 Parser, Stage 3 Matcher, Stage 4 Verification, Stage 5 Promotion, Stage 6 Attribution) as real production signals [apps/payment-api/src/__tests__/developer-test-mode.test.js:134-163].

```mermaid
graph TD
  Req["POST /api/v1/admin/dev/simulator/inject"] --> Check{"Test Mode Enabled?"}
  Check -->|No| Reject["HTTP 403 Forbidden"]
  Check -->|Yes| Parse["Process Synthetic Payload (SMS/Gmail)"]
  Parse --> Stage1["Stage 1: LOADED"]
  Stage1 --> Stage2["Stage 2: PARSED"]
  Stage2 --> Stage3["Stage 3: VERIFIED"]
  Stage3 --> Stage4["Stage 4: ATTRIBUTED"]
  Stage4 --> DBUpdate["Update PaymentSession Status"]

  sub6["Sources: apps/payment-api/src/__tests__/developer-payment-simulator.test.js, apps/payment-api/src/__tests__/developer-test-mode.test.js"]
  style sub6 fill:none,stroke:none
```
Sources: `apps/payment-api/src/__tests__/developer-test-mode.test.js:134-163`, `apps/payment-api/src/__tests__/developer-payment-simulator.test.js:176-188`

---

## 3. Cloudflare Tunnel Management (`TunnelManager`)

The `TunnelManager` class (`apps/payment-api/src/services/tunnel-manager.js`) provides lifecycle management and live log streaming for user-supplied `cloudflared` tunnel commands [apps/payment-api/src/services/tunnel-manager.js:9-127].

### Implementation Details:
- **Process Supervision**: Uses `node:child_process` `spawn` with `shell: false` to execute extracted tunnel arguments safely, avoiding shell injection risks [apps/payment-api/src/services/tunnel-manager.js:61-66].
- **Log Ring Buffer**: Retains a rolling buffer of up to 200 log entries (`this.maxLogs = 200`), emitting real-time `log` events for SSE/WebSocket streaming to the admin console [apps/payment-api/src/services/tunnel-manager.js:15-31].
- **Credential Redaction**: Redacts sensitive authentication tokens from public status inspection (`getStatus()`), ensuring pasted tokens are never exposed in plaintext API responses [apps/payment-api/src/services/tunnel-manager.js:33-42].
- **Graceful Termination**: Handles platform-specific termination (`SIGTERM` on POSIX, `taskkill /f /t` on Windows) during shutdown routines [apps/payment-api/src/services/tunnel-manager.js:112-120].

```mermaid
graph TD
  Admin["Merchant Admin UI"] -->|POST /api/v1/admin/tunnel/start| TM["TunnelManager.start()"]
  TM -->|Parse & Redact Token| Inv["buildCloudflaredInvocation()"]
  Inv -->|spawn child_process| Proc["cloudflared Process"]
  Proc -->|stdout / stderr| Log["appendLog() & EventEmitter"]
  Log -->|Stream Event| Admin

  sub7["Sources: apps/payment-api/src/services/tunnel-manager.js"]
  style sub7 fill:none,stroke:none
```
Sources: `apps/payment-api/src/services/tunnel-manager.js:9-127`, `scripts/dev.js:19-29`, `scripts/start.js:36-75`

---

# Page: Core Domain Engines (packages/core)

# Core Domain Engines (packages/core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/verification-pipeline.js](packages/core/src/verification-pipeline.js)

</details>



The `packages/core` package houses the core business logic, state machines, payment verification pipelines, attribution engines, FIFO queuing mechanics, webhook dispatchers, parsers, QR code generators, and device security frameworks of YOUPI-PG V2. It acts as the algorithmic heart of the platform, coordinating zero-fee UPI payment flows, bank credit observations, merchant webhooks, and fraud defenses.

For deep technical details, refer to the child pages:
- [Queue, Timing and State Machine](#3.1)
- [Verification and Attribution Pipeline](#3.2)
- [Webhook Engine](#3.3)
- [Fraud Detection, Device Binding and Bans](#3.4)

---

## 3.1 Queue, Timing and State Machine

The single-slot FIFO queue engine manages concurrent payment requests against limited UPI receiving accounts or Virtual Payment Addresses (VPAs). To prevent race conditions and bank notification ambiguity where multiple payers send identical amounts simultaneously, `packages/core` enforces a strict single-slot concurrency model per receiving account. The queue manager coordinates session slot promotion, active and processing timers, lifecycle state transitions, and automatic recovery of abandoned or stalled sessions.

For details, see [Queue, Timing and State Machine](#3.1).

### Natural Language to Code Entity Mapping: Queue & Timing

```mermaid
graph TD
    sub-title ["Queue Engine Natural Language to Code Architecture"]
    ClientRequest["Checkout Session Request"] -->|Enqueues| QueueManager["Queue Engine"]
    QueueManager -->|Allocates Slot| SlotExclusivity["Single-Slot FIFO Concurrency"]
    SlotExclusivity -->|Promotes Session| ActiveTimer["Active & Processing Timers"]
    ActiveTimer -->|Timeout / Expiry| StateMachine["State Transition Graph"]
    StateMachine -->|Recovers / Fails| DB[(SQLite Database)]
```
Sources: `packages/core/src/verification-pipeline.js:81-1100`

---

## 3.2 Verification and Attribution Pipeline

The verification and attribution pipeline normalizes raw notifications from SMS, Gmail, and Android observer applications, parses bank credit alerts, and matches them to active payment sessions based on exact minor-unit amounts (paise) and 12-digit UTR/reference numbers. Managed primarily by `PaymentVerificationPipeline` defined in `[packages/core/src/verification-pipeline.js:81-1099]()`, incoming observations traverse a rigorous multi-stage security filter. This filter checks for known fraud patterns via `[packages/core/src/verification-pipeline.js:23-43]()`, validates timestamps, prevents double-spending or replay attacks, and promotes verified payments through verification levels L1 and L2.

For details, see [Verification and Attribution Pipeline](#3.2).

### Natural Language to Code Entity Mapping: Verification Pipeline

```mermaid
graph TD
    sub-title ["Verification Pipeline Code Architecture"]
    RawObs["Raw Observation Ingestion"] -->|process() Input| Pipeline["PaymentVerificationPipeline\npackages/core/src/verification-pipeline.js"]
    Pipeline -->|Stage 1: Normalize| Normalizer["ObservationNormalizer\npackages/core/src/normalizer.js"]
    Pipeline -->|Stage 3: Parse SMS/Email| Parser["Bank SMS Parser\nextractIntelligentAmount()\npackages/core/src/bank-sms-parser.js"]
    Pipeline -->|Stage 5: Security & Fraud| FraudPatterns["FRAUD_PATTERNS Check\npackages/core/src/verification-pipeline.js:23"]
    Pipeline -->|Stage 6: Match Session| Attribution["AttributionEngine\npackages/core/src/attribution-engine.js"]
    Attribution -->|Result SUCCESS| SessionRepo["PaymentSessionRepository\npackages/db"]
```
Sources: `packages/core/src/verification-pipeline.js:1-1100`

---

## 3.3 Webhook Engine

The webhook engine handles reliable, server-to-server event dispatching for payment outcomes, order confirmations, and status updates. Every outgoing HTTP webhook request is signed using HMAC-SHA256 headers (`X-Gateway-Signature`) with the merchant's secret key, ensuring cryptographic integrity. The engine implements automatic retries with exponential backoff, persistent delivery records, and dead-letter handling for failed endpoints.

For details, see [Webhook Engine](#3.3).

Sources: `packages/core/src/verification-pipeline.js:81-103`

---

## 3.4 Fraud Detection, Device Binding and Bans

The fraud detection and device security framework binds client sessions to unique device fingerprints, detects duplicate active sessions, logs security events, and enforces automatic or manual bans. When suspicious behavior, synthetic test injection payloads, or device mismatches are encountered during verification stages, the system automatically blacklists the device identifier and customer identity to protect receiving accounts.

For details, see [Fraud Detection, Device Binding and Bans](#3.4).

Sources: `packages/core/src/verification-pipeline.js:23-43`

---

# Page: Queue, Timing and State Machine

# Queue, Timing and State Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/checkout-portal/src/views/checkout.html](apps/checkout-portal/src/views/checkout.html)
- [apps/payment-api/src/__tests__/cod-parallel-timer-decoupling.test.js](apps/payment-api/src/__tests__/cod-parallel-timer-decoupling.test.js)
- [apps/payment-api/src/routes/payments.routes.js](apps/payment-api/src/routes/payments.routes.js)
- [packages/common/src/state-transitions.js](packages/common/src/state-transitions.js)
- [packages/core/src/state-machine.js](packages/core/src/state-machine.js)

</details>



## Purpose and Scope
This section covers the core engine mechanics governing session concurrency, state management, and lifecycle timers in `YouPI-PG`. Specifically, it details the single-slot FIFO queue engine, concurrency slot exclusivity on receiving accounts, slot promotion logic, active/processing TTL timers, the state transition validation graph, and the recovery engine that sweeps stale sessions.

---

## 1. State Transition Graph and Validation

Payment sessions progress through a strict, finite state machine defined in `packages/common/src/state-transitions.js` and enforced via `packages/core/src/state-machine.js`. The state machine ensures that payment sessions cannot enter illegal states or regress from terminal outcomes.

The valid transitions and states are codified in `VALID_TRANSITIONS`, which classifies states into non-terminal (`INITIATED`, `QUEUED`, `ACTIVE`, `PROCESSING`) and terminal (`SUCCESS`, `FAILED`, `EXPIRED`, `CANCELLED`) [packages/common/src/state-transitions.js:10-44]. Additionally, concurrency slots are exclusively held by `ACTIVE` and `PROCESSING` states [packages/common/src/state-transitions.js:55-58].

### State Transition Graph

```mermaid
graph TD
    INITIATED["PaymentStatus.INITIATED"] -->| "ACTIVE" | ACTIVE["PaymentStatus.ACTIVE"]
    INITIATED -->| "QUEUED" | QUEUED["PaymentStatus.QUEUED"]
    INITIATED -->| "CANCELLED" | CANCELLED["PaymentStatus.CANCELLED"]
    INITIATED -->| "EXPIRED" | EXPIRED["PaymentStatus.EXPIRED"]

    QUEUED -->| "ACTIVE" | ACTIVE
    QUEUED -->| "CANCELLED" | CANCELLED
    QUEUED -->| "EXPIRED" | EXPIRED

    ACTIVE -->| "PROCESSING" | PROCESSING["PaymentStatus.PROCESSING"]
    ACTIVE -->| "SUCCESS" | SUCCESS["PaymentStatus.SUCCESS"]
    ACTIVE -->| "FAILED" | FAILED["PaymentStatus.FAILED"]
    ACTIVE -->| "EXPIRED" | EXPIRED
    ACTIVE -->| "CANCELLED" | CANCELLED

    PROCESSING -->| "SUCCESS" | SUCCESS
    PROCESSING -->| "FAILED" | FAILED
    PROCESSING -->| "EXPIRED" | EXPIRED

    sub5["isValidTransition(currentState, nextState)"]
    sub6["assertValidTransition(currentState, nextState)"]
```
*Sources: `packages/common/src/state-transitions.js:10-44`, `packages/core/src/state-machine.js:15-21`*

State validation is executed by `isValidTransition(currentState, nextState)` which checks allowed array maps [packages/common/src/state-transitions.js:66-70]. When mutations occur, `assertValidTransition(currentState, nextState)` throws an explicit domain error if an illegal transition is attempted [packages/core/src/state-machine.js:15-21].

---

## 2. Single-Slot FIFO Queue and Concurrency

To prevent race conditions and ensure strict zero-fee UPI observation matching, each receiving account maintains a single active concurrency slot. When multiple payment sessions contend for a merchant's active UPI account, only one session can occupy the `ACTIVE` state at a time; subsequent sessions are pushed into a FIFO `QUEUED` state.

```mermaid
graph TD
    IncomingRequest["POST /api/v1/payments"] --> CheckSlot["Check receiving_account slot_busy"]
    CheckSlot -->| "Slot Free" | AssignActive["Set status = ACTIVE, occupy slot"]
    CheckSlot -->| "Slot Busy" | AssignQueued["Set status = QUEUED, queuePosition = N"]
    
    AssignActive --> ProcessTimer["Arm expiresAt (5m TTL)"]
    AssignQueued --> WaitInQueue["Poll /state for queuePosition updates"]

    sub7["registerPaymentRoutes"]
    sub8["QueueEngine.promoteNext()"]
```
*Sources: `apps/payment-api/src/routes/payments.routes.js:52-166`, `apps/payment-api/src/__tests__/cod-parallel-timer-decoupling.test.js:87-158`*

When an active session terminates or switches payment methods (e.g., from UPI to `COD`), `QueueEngine.promoteNext()` is invoked to release the receiving account lock and promote the head of the `QUEUED` linked list into the `ACTIVE` slot [apps/payment-api/src/__tests__/cod-parallel-timer-decoupling.test.js:122-148].

---

## 3. Timing, TTLs, and Timer Decoupling

Payment sessions rely on distinct TTL timers depending on their lifecycle stage:
*   `expiresAt`: Enforces the checkout session window (typically 5 minutes / 300 seconds) for `ACTIVE` and `QUEUED` sessions [apps/payment-api/src/__tests__/cod-parallel-timer-decoupling.test.js:131-133].
*   `processingExpiresAt`: Armored when a session transitions to `PROCESSING` (after the customer clicks "I have paid"), granting a verification window for bank observations to match.

### Payment Mode Switching and Timer Decoupling
When a customer switches from a slot-bound UPI method to `COD` via `/api/v1/checkout/:id/select-method`, the session unbinds from its `receivingAccountId`, the UPI queue slot is immediately freed for the next queued customer, and a parallel 5-minute timer is initialized for the COD order without interfering with UPI concurrency [apps/payment-api/src/__tests__/cod-parallel-timer-decoupling.test.js:122-155].

```mermaid
sequenceDiagram
    participant Client as "Checkout Client"
    participant API as "Payment API"
    participant DB as "SQLite Database"
    participant Queue as "QueueEngine"

    Client->>API: POST /api/v1/checkout/:id/select-method {method: "COD"}
    API->>DB: UPDATE payment_sessions SET method='COD', receiving_account_id=NULL
    API->>Queue: promoteNext(oldReceivingAccountId)
    Queue->>DB: Promote next QUEUED session to ACTIVE
    API-->>Client: HTTP 200 {success: true, method: "COD", timeRemainingSeconds: 300}
```
*Sources: `apps/payment-api/src/__tests__/cod-parallel-timer-decoupling.test.js:122-148`*

---

## 4. Recovery Engine and Stale Session Cleanup

The recovery engine continuously inspects non-terminal payment sessions against wall-clock timestamps (`Date.now()`) to handle dropped connections, browser closures, and abandoned checkouts.

1.  **Stale Detection**: A session is evaluated as stale if its `status` is `ACTIVE` and `expiresAt` has passed, or if its `status` is `PROCESSING` and `processingExpiresAt` has passed [apps/payment-api/src/routes/payments.routes.js:107-110].
2.  **Transition to Expired**: Stale sessions are programmatically transitioned to `EXPIRED` via `sessionRepo.transitionToTerminal()` [apps/payment-api/src/routes/payments.routes.js:111].
3.  **Slot Release**: If the expired session held a receiving account (`receivingAccountId`), `queueEngine.promoteNext()` is triggered to clear the slot and advance the queue [apps/payment-api/src/routes/payments.routes.js:112-114].

Sources:
- `apps/payment-api/src/__tests__/cod-parallel-timer-decoupling.test.js`
- `apps/payment-api/src/routes/payments.routes.js`
- `packages/common/src/state-transitions.js`
- `packages/core/src/state-machine.js`

---

# Page: Verification and Attribution Pipeline

# Verification and Attribution Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/payment-api/src/__tests__/sms-gmail-verification-levels.test.js](apps/payment-api/src/__tests__/sms-gmail-verification-levels.test.js)
- [packages/core/src/attribution-engine.js](packages/core/src/attribution-engine.js)
- [packages/core/src/bank-sms-parser.js](packages/core/src/bank-sms-parser.js)
- [packages/core/src/verification-pipeline.js](packages/core/src/verification-pipeline.js)

</details>



### Purpose and Scope
This page details the technical implementation of the Verification and Attribution Pipeline within YouPI-PG. The pipeline ingests raw credit notifications from tri-channel observation sources (SMS, Gmail, and Android Observer App), normalizes and parses the text using intelligent regex extractors, matches observations to active payment sessions via amount and UTR, and promotes verified payments through single-channel (L1) to dual-channel (L2) verification levels.

---

### 1. The 6-Stage Verification Pipeline Architecture
Incoming observations are processed through a deterministic 6-stage security and validation pipeline implemented in `packages/core/src/verification-pipeline.js` [packages/core/src/verification-pipeline.js:46-80](). The `PaymentVerificationPipeline` class manages this lifecycle to prevent replay attacks, malicious payload injections, and duplicate settlement.

```mermaid
graph TD
    sub5[""Natural Language Space (Raw Alert)""] -->|"Raw SMS / Email Text"| stage1[""PaymentVerificationPipeline.process()""]
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        stage1 -->|"Stage 1: Load + Normalize"| stage2[""Source / Sender Filtering""]
        stage2 -->|"Stage 3: BankSmsParser.parse()"| stage3[""Payment Parser""]
        stage3 -->|"Stage 4: Active Session Match"| stage4[""Payment Verification""]
        stage4 -->|"Stage 5: FRAUD_PATTERNS Check"| stage5[""Security Engine""]
        stage5 -->|"Stage 6: AttributionEngine.processObservation()"| stage6[""Attribution / L1-L2 Promotion""]
    end

    stage6 -->|"SUCCESS / VERIFIED"| terminal[""PaymentSessionRepository / Webhook Dispatch""]

    classDef default stroke:#000,fill:none;
```
*Title: Verification Pipeline 6-Stage Execution Flow*
*Sources: `packages/core/src/verification-pipeline.js:46-120`*

The 6 execution stages are defined as follows:
1. **Load + Normalize + Preserve Raw Evidence**: Sanitizes input length (`MAX_SCAN_CHARS = 16384`), normalizes source identifiers (`SMS` or `GMAIL`), extracts timestamps, and preserves exact raw payloads [packages/core/src/verification-pipeline.js:126-176]().
2. **Source / Sender Filtering**: Validates institutional origins and filters out personal SMS or invalid email domains.
3. **Payment Parser**: Extracts monetary amounts, credit confirmation keywords (`CR`, `CREDIT`, `CREDITED`), currency indicators (`Rs`, `₹`, `INR`), and reference numbers [packages/core/src/bank-sms-parser.js:79-144]().
4. **Payment Verification**: Verifies active session state, checks if the observation timestamp is after session start, matches exact amounts, and prevents duplicate reference reuse.
5. **Security Engine**: Scans payload against known `FRAUD_PATTERNS` (e.g., script tags, SQL injection, synthetic attack strings) and checks for banned identities or device mismatches [packages/core/src/verification-pipeline.js:23-43]().
6. **Attribution**: Settles the session with an outcome status (`SUCCESS`, `REJECTED`, `SUSPICIOUS`, or `UNRESOLVED`) [packages/core/src/verification-pipeline.js:79-80]().

*Sources: `packages/core/src/verification-pipeline.js:46-180`, `packages/core/src/bank-sil-parser.js:79-144`*

---

### 2. Intelligent Monetary and Reference Parsing
The parsing logic residing in `packages/core/src/bank-sms-parser.js` processes unstructured bank messages into canonical structures using multi-pattern matching routines [packages/core/src/bank-sms-parser.js:1-145]().

```mermaid
graph TD
    rawText[""BankSmsParser.parse(sms)""] --> checkCredit[""Credit Keyword Check (CR / CREDITED)""]
    checkCredit -->|"Valid Credit"| extractAmt[""extractIntelligentAmount()""]
    
    subgraph ExtractionPatterns ["Extraction Patterns"]
        extractAmt -->|"Prefix Match"| p1[""Rs. / ₹ / INR prefix""]
        extractAmt -->|"Suffix Match"| p2[""rs / INR suffix""]
        extractAmt -->|"Proximity Match"| p3[""credited / received proximity""]
        extractAmt -->|"Standalone"| p4[""Decimal currency number""]
    end

    ExtractionPatterns --> extractRef[""UTR / RRN / Reference Extractor""]
    extractRef --> extractVpa[""Sender VPA Extractor""]
    extractVpa --> canonical[""Canonical Parsed Object""]

    classDef default stroke:#000,fill:none;
```
*Title: Intelligent Amount and Reference Parsing Architecture*
*Sources: `packages/core/src/bank-sms-parser.js:11-145`*

Key parsing behaviors implemented in `packages/core/src/bank-sms-parser.js`:
* **ReDoS Protection**: Limits input text evaluation length via `MAX_SCAN_CHARS = 4096` to prevent catastrophic backtracking during regular expression matching [packages/core/src/bank-sms-parser.js:80-84]().
* **Debit Filtering**: Explicitly drops pure debits (`debited`, `withdrawn`) unless accompanied by credit indicators [packages/core/src/bank-sms-parser.js:93-96]().
* **Amount Normalization**: Converts parsed decimal strings into minor units (paise) via `toPaise()` [packages/core/src/bank-sms-parser.js:11-56]().
* **UTR & Reference Extraction**: Scans for 12-digit RRN/UTR numbers or alphanumeric transaction IDs up to 25 characters [packages/core/src/bank-sms-parser.js:104-118]().

*Sources: `packages/core/src/bank-sms-parser.js:1-145`*

---

### 3. Attribution, Fingerprinting, and Dual Verification (L1 / L2)
Once parsed, observations are passed to `AttributionEngine` in `packages/core/src/attribution-engine.js` [packages/core/src/attribution-engine.js:3-54](). The engine handles deduplication via cryptographic fingerprints and enforces multi-channel verification upgrades.

```mermaid
graph TD
    obs[""ObservationNormalizer.normalize()""] --> checkDup[""AttributionEngine.processObservation()""]
    checkDup --> findFP[""ObservationRepository.findByFingerprint()""]
    
    findFP -->|"Same Source"| dropDup[""Drop as DUPLICATE_IGNORED""]
    findFP -->|"New Channel / Different Source"| upgradeL2[""Upgrade to Verification Level L2""]
    
    findFP -->|"No Existing Fingerprint"| matchSession[""Find Active/Processing Session by Amount & Account""]
    matchSession -->|"Match Found"| recordSuccess[""PaymentSessionRepository.recordVerificationSource()""]
    matchSession -->|"No Match"| storeUnattributed[""Store as UNATTRIBUTED Observation""]

    recordSuccess --> emitEvt[""Emit PAYMENT.SUCCESS & PAYMENT.VERIFICATION_UPGRADED""]

    classDef default stroke:#000,fill:none;
```
*Title: Attribution Engine and L1/L2 Verification Lifecycle*
*Sources: `packages/core/src/attribution-engine.js:54-144`*

Verification level promotion rules:
* **Level 1 (L1 - Single Channel)**: Reached when a payment session receives its first valid observation from a single observer source (e.g., Android App or SMS Gateway or Gmail) [packages/core/src/attribution-engine.js:90-95]().
* **Level 2 (L2 - Dual Verification)**: Triggered when a second independent observation channel matches the same underlying payment session before or within grace periods. The attribution engine clears pending grace timers and upgrades the verification tier [packages/core/src/attribution-engine.js:79-112]().
* **Event Dispatch**: Emits `PAYMENT.SUCCESS` and `PAYMENT.VERIFICATION_UPGRADED` events via the internal event emitter [packages/core/src/attribution-engine.js:113-131]().

*Sources: `packages/core/src/attribution-engine.js:3-145`*

---

### 4. Integration and Verification Testing
End-to-end integration tests validate the complete pipeline from observer pairing to L2 verification and queue management, as seen in `apps/payment-api/src/__tests__/sms-gmail-verification-levels.test.js` [apps/payment-api/src/__tests__/sms-gmail-verification-levels.test.js:1-182]().

Key test assertions covered by the test suite:
* **Admin Queue Clearance**: `POST /api/v1/admin/queue/clear` expires all waiting UPI queue sessions and returns the cleared count [apps/payment-api/src/__tests__/sms-gmail-verification-levels.test.js:25-71]().
* **Active Session Conflict Detection**: Detects customer session conflicts when a customer initiates multiple concurrent payments [apps/payment-api/src/__tests__/sms-gmail-verification-levels.test.js:73-124]().
* **HMAC-Signed SMS Ingestion**: Simulates the Android SMS Gateway pairing via QR code (`/api/v1/admin/sms-gateway/pair-qr`), registers device signing keys, and dispatches HMAC-SHA256 signed payloads to `/api/v1/observers/sms` [apps/payment-api/src/__tests__/sms-gmail-verification-levels.test.js:126-182]().

*Sources: `apps/payment-api/src/__tests__/sms-gmail-verification-levels.test.js:1-182`*

---

# Page: Webhook Engine

# Webhook Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/__tests__/webhook-engine.test.js](packages/core/src/__tests__/webhook-engine.test.js)
- [packages/core/src/webhook-engine.js](packages/core/src/webhook-engine.js)

</details>



The Webhook Engine provides secure, cryptographically signed, server-to-server event notification delivery for merchants processing transactions through YOUPI-PG. It handles payload serialization, HMAC-SHA256 request signing, outbound Server-Side Request Forgery (SSRF) prevention, delivery persistence, and automatic retries with exponential backoff.

---

### 1. Overview and Core Class

The primary execution unit of the webhook subsystem is the `WebhookEngine` class defined in `packages/core/src/webhook-engine.js`. It interacts with the database to record delivery attempts and queries merchant configurations to obtain delivery URLs and signing secrets.

```
classDiagram
  class WebhookEngine {
    +Database db
    +MerchantRepository merchantRepo
    +number maxRetries
    +dispatch(event, session) Promise
    +retryPending() Promise
  }
  class MerchantRepository {
    +findById(merchantId) Object
  }
  class Database {
    +execute(sql, params)
    +query(sql, params)
  }
  WebhookEngine --> MerchantRepository : "fetches secret & URL"
  WebhookEngine --> Database : "persists webhook_deliveries"
```

*Title: Webhook Engine Component Architecture*

Sources: `[packages/core/src/webhook-engine.js:5-18]()`, `[packages/core/src/__tests__/webhook-engine.test.js:25-29]()`

---

### 2. Dispatch Pipeline and SSRF Safeguards

When a payment changes state (e.g., reaching `SUCCESS`, `FAILED`, `EXPIRED`, or `CANCELLED`), the payment engine invokes `WebhookEngine.dispatch(event, session)` [packages/core/src/webhook-engine.js:25-117](). 

The dispatch pipeline executes the following sequence:
1. **Merchant Retrieval**: Looks up the merchant record using `merchantRepo.findById(session.merchantId)` [packages/core/src/webhook-engine.js:26](). If no `webhookUrl` is configured, dispatch is aborted.
2. **SSRF Validation**: Evaluates the destination URL using `validateOutboundWebhookUrl(merchant.webhookUrl)` [packages/core/src/webhook-engine.js:33]() to prevent attacks targeting private loopback or internal network ranges.
3. **Outcome Normalization**: Evaluates terminal status via `isTerminalStatus(event)` and maps it using `toPublicOutcome(event)` [packages/core/src/webhook-engine.js:38]().
4. **Payload Construction**: Generates a JSON payload containing public outcome identifiers, payment IDs, order IDs, and minor-unit/rupee amounts (`toRupeesString()`) [packages/core/src/webhook-engine.js:40-50]().
5. **HMAC Signing**: Computes an HMAC-SHA256 signature over the payload string using the merchant's secret via `generateHmac()` [packages/core/src/webhook-engine.js:53]().
6. **HTTP Transmission**: Issues an HTTP `POST` request with a 10-second timeout, enforcing `redirect: 'manual'` to prevent open redirect vulnerabilities [packages/core/src/webhook-engine.js:70-77]().

```mermaid
sequenceDiagram
    participant WE as "WebhookEngine.dispatch()"
    participant SSRF as "validateOutboundWebhookUrl()"
    participant HMAC as "generateHmac()"
    participant MS as "Merchant Server"
    participant DB as "Database"

    WE->>SSRF: "Check merchant.webhookUrl"
    SSRF-->>WE: "URL Validated"
    WE->>HMAC: "Sign payloadString with merchant.webhookSecret"
    HMAC-->>WE: "HMAC Signature"
    WE->>MS: "HTTP POST with X-Gateway-* Headers & Payload"
    MS-->>WE: "HTTP Response (200 OK / 500 Error)"
    WE->>DB: "INSERT into webhook_deliveries"
```

*Title: Webhook Dispatch and Signing Sequence*

Sources: `[packages/core/src/webhook-engine.js:25-117]()`, `[packages/common/src/index.js]()`

---

### 3. Request Headers and Security Contract

Outbound webhooks include specialized headers to allow receiving servers to authenticate the message origin and prevent replay attacks.

| Header Name | Description | Example Value |
| :--- | :--- | :--- |
| `Content-Type` | MIME type of the payload | `application/json` |
| `X-Gateway-Event` | Normalized outcome status | `SUCCESS`, `FAILED` |
| `X-Gateway-Signature` | Hex-encoded HMAC-SHA256 signature prefixed with `sha256=` | `sha256=d732f9...` |
| `X-Gateway-Delivery-Id` | Unique UUID for the delivery attempt | `9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d` |
| `X-Gateway-Timestamp` | Epoch timestamp of dispatch | `1711987200000` |

Merchants verify authenticity by recomputing the HMAC-SHA256 hash of the raw request body using their shared `webhookSecret` and comparing it against the signature provided in `X-Gateway-Signature` [packages/core/src/__tests__/webhook-engine.test.js:103-105]().

Sources: `[packages/core/src/webhook-engine.js:57-63]`, `[packages/core/src/__tests__/webhook-engine.test.js:93-105]()`

---

### 4. Delivery Records and Retry Mechanism

All dispatch attempts (both successful and failed) are persisted in the `webhook_deliveries` SQLite table. If an endpoint returns a non-2xx status code or experiences a network timeout, the engine schedules a retry [packages/core/src/webhook-engine.js:86-109]().

```
classDiagram
  class WebhookEngine {
    +retryPending() Promise
  }
  class Database {
    +query(sql, params)
    +execute(sql, params)
  }
  WebhookEngine --> Database : "queries overdue pending deliveries"
  WebhookEngine --> Database : "updates attempt_count & next_retry_at"
```

*Title: Retry Engine Entity Mapping*

The `retryPending()` method selects pending items where `is_successful = 0`, `attempt_count < maxRetries`, and `next_retry_at <= now` [packages/core/src/webhook-engine.js:123-130](). 

Retries utilize an exponential backoff schedule configured with the following delays:
1. **Attempt 1 $\rightarrow$ 2**: `5000ms` (5 seconds) [packages/core/src/webhook-engine.js:132]()
2. **Attempt 2 $\rightarrow$ 3**: `30000ms` (30 seconds) [packages/core/src/webhook-engine.js:132]()
3. **Attempt 3 $\rightarrow$ 4**: `120000ms` (2 minutes) [packages/core/src/webhook-engine.js:132]()
4. **Attempt 4 $\rightarrow$ 5**: `600000ms` (10 minutes) [packages/core/src/webhook-engine.js:132]()
5. **Attempt 5 $\rightarrow$ Max**: `3600000ms` (1 hour) [packages/core/src/webhook-engine.js:132]()

Sources: `[packages/core/src/webhook-engine.js:119-188]()`, `[packages/core/src/__tests__/webhook-engine.test.js:114-155]()`

---

# Page: Fraud Detection, Device Binding and Bans

# Fraud Detection, Device Binding and Bans

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/payment-api/src/__tests__/device-binding-duplicate-session.test.js](apps/payment-api/src/__tests__/device-binding-duplicate-session.test.js)
- [apps/payment-api/src/__tests__/fraud-ban-pipeline.test.js](apps/payment-api/src/__tests__/fraud-ban-pipeline.test.js)
- [packages/db/src/repositories/device.repository.js](packages/db/src/repositories/device.repository.js)

</details>



## Purpose and Scope
This page details the security, fraud mitigation, device fingerprinting, session binding, and ban enforcement subsystems of YOUPI-PG. The architecture ensures that payment sessions are cryptographically bound to client devices, detects unauthorized duplicate session takeovers, and processes incoming payment observations through verification and fraud pipelines (`PaymentVerificationPipeline`) to enforce automatic or manual restrictions.

Sources: `apps/payment-api/src/__tests__/fraud-ban-pipeline.test.js:1-48`, `apps/payment-api/src/__tests__/device-binding-duplicate-session.test.js:1-31`

---

## Device Fingerprinting and Binding
Clients interacting with checkout sessions must register a device profile. The registration endpoint records hardware and browser signals (such as user agent, platform, screen signature, and canvas hashes) alongside a public key via `DeviceRepository`.

To protect credentials at rest, device tokens are never stored in plaintext. Instead, they are hashed using a keyed blind index under the `devtok` namespace (`INDEX_NS = 'devtok'`) before insertion into the `devices` table.

```mermaid
graph TD
  Client["Client"] -->|POST /api/v1/devices/register| RegisterRoute["DeviceRegistrationEndpoint"]
  RegisterRoute -->|passes signals & publicKey| DevRepo["DeviceRepository.create()"]
  DevRepo -->|computes blind index| Blind["blindIndex(deviceToken, 'devtok')"]
  Blind -->|persists record| SQLite[("Database: devices table")]
  RegisterRoute -->|returns deviceId & plaintext token| Client
```
Sources: `packages/db/src/repositories/device.repository.js:1-70`, `apps/payment-api/src/__tests__/device-binding-duplicate-session.test.js:64-83`

---

## Duplicate Session Detection and Binding Enforcement
Once a payment session is initiated, it binds to the first device that successfully queries its checkout state or executes a session action. 

If a second device (possessing a different `deviceId` and token) attempts to query or mutate a session bound to another device, the API intercepts the request and responds with an HTTP `409 Conflict` status, raising a `DUPLICATE_SESSION_DETECTED` security event with the action `END_SESSION_AND_CREATE_NEW`.

```mermaid
graph TD
  Dev1["Bound Device (dev_1)"] -->|GET /api/v1/checkout/:id/state| SessionRoute["CheckoutStateRoute"]
  SessionRoute -->|checks binding| DB[("payment_sessions table")]
  DB -->|match valid| Success["HTTP 200 OK"]

  Dev2["Attacking Device (dev_2)"] -->|GET /api/v1/checkout/:id/state| SessionRoute2["CheckoutStateRoute"]
  SessionRoute2 -->|checks binding| DB2[("payment_sessions table")]
  DB2 -->|device mismatch| Conflict["HTTP 409 DUPLICATE_SESSION_DETECTED"]
```
Sources: `apps/payment-api/src/__tests__/device-binding-duplicate-session.test.js:85-189`

---

## Fraud Pipeline and Ban Enforcement
Incoming payment observations (SMS, Gmail, or Android observer payloads) are processed by `PaymentVerificationPipeline`. The pipeline normalizes input strings, extracts intelligent amounts via `extractIntelligentAmount()`, validates UTR uniqueness, and matches records against active sessions.

When validation failures or anomalous patterns occur (such as missing currency indicators or mismatched UTR formats), the system handles the failure according to strict rules. For instance, input lacking critical indicators (e.g., `MISSING_CURRENCY_INDICATOR`) fails stage verification but does not necessarily trigger an immediate automated customer ban unless repeated or flagged by explicit fraud policies.

Sources: `apps/payment-api/src/__tests__/fraud-ban-pipeline.test.js:32-40`, `apps/payment-api/src/__tests__/fraud-ban-pipeline.test.js:169-181`

---

# Page: Persistence Layer (packages/db)

# Persistence Layer (packages/db)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/db/src/database.js](packages/db/src/database.js)

</details>



## Purpose and Scope

The `packages/db` package provides the self-contained SQLite persistence layer for YOUPI PG V2. Built on top of native Node.js `node:sqlite` (`DatabaseSync`), it delivers embedded, zero-dependency, high-performance ACID storage with full transactional guarantees [packages/db/src/database.js:27-30](). 

This page provides a high-level overview of the database initialization, connection handling, concurrency primitives, and architecture. For granular details regarding schema definitions, repository APIs, and migration runbooks, consult the child pages linked below:
- **Schema and Invariants**: For details, see [Schema and Invariants (#4.1)]().
- **Repositories**: For details, see [Repositories (#4.2)]().
- **Migrations and Seeding**: For details, see [Migrations and Seeding (#4.3)]().

---

## Database Client and Connection Architecture

The core of the persistence layer is the `Database` class defined in `packages/db/src/database.js` [packages/db/src/database.js:31](). It manages connection paths, enforces strict file permissions on disk (`0o600` for files, `0o700` for directories) to protect sensitive PII and webhook secrets [packages/db/src/database.js:56-60](), and configures SQLite pragmas optimized for concurrent web traffic.

Upon instantiation, the client enforces:
- `PRAGMA foreign_keys = ON;` to maintain referential integrity [packages/db/src/database.js:64]().
- `PRAGMA busy_timeout = 5000;` to handle lock contention gracefully [packages/db/src/database.js:65]().
- `PRAGMA journal_mode = WAL;` (Write-Ahead Logging) to allow concurrent reads alongside writes [packages/db/src/database.js:66-68]().

```mermaid
graph TD
  subgraph "Persistence Layer Architecture"
    App["Application Services"] -->|invokes| DBClass["Database (packages/db/src/database.js)"]
    DBClass -->|instantiates| SyncEngine["DatabaseSync (node:sqlite)"]
    DBClass -->|triggers on boot| Migrator["runMigrations (packages/db/src/migrate.js)"]
    Migrator -->|reads DDL| Schema["sqlite-schema.sql"]
    SyncEngine -->|reads/writes| SqliteFile["youpi_pg.sqlite (WAL Mode)"]
  end
```
*Sources: [packages/db/src/database.js:1-181]()*, *[packages/db/src/database.js:31-74]()*

### Transaction Management and Concurrency Control

To prevent race conditions during single-slot FIFO queue acquisition, the `Database` class implements an `IMMEDIATE` transaction wrapper [packages/db/src/database.js:141-158](). Unlike deferred transactions which start as read-only and upgrade on first write, `BEGIN IMMEDIATE` acquires the database write lock upfront [packages/db/src/database.js:141-145]().

```mermaid
sequenceDiagram
  participant App as "Caller"
  participant DB as "Database (packages/db/src/database.js)"
  participant SQLite as "DatabaseSync (node:sqlite)"

  App->>DB: transaction(callback)
  DB->>SQLite: exec('BEGIN IMMEDIATE;')
  Note over DB,SQLite: Takes immediate write lock to block concurrent slot grabbers
  SQLite-->>DB: Lock Acquired
  DB->>App: execute callback()
  App-->>DB: Result / Error
  alt Success
    DB->>SQLite: exec('COMMIT;')
  else Exception
    DB->>SQLite: exec('ROLLBACK;')
  end
```
*Sources: [packages/db/src/database.js:141-158]()*

---

## Child Page Overviews

### Schema and Invariants
The underlying database layout is specified in `sqlite-schema.sql`. It defines tables for merchants, receiving accounts, payment sessions, customers, sessions, and device bindings. Key architectural invariants include the minor-unit money model (storing amounts in paise as integers to avoid floating-point drift), slot exclusivity indexes enforcing single active orders per VPA, queue positions, and WAL configurations.
- For details, see [Schema and Invariants (#4.1)]().

### Repositories
Data access is encapsulated behind dedicated repository classes that abstract raw SQL queries into clean domain APIs. These include `CustomerRepository`, `PaymentSessionRepository`, `MerchantRepository`, `ReceivingAccountRepository`, `CustomerSessionRepository`, and `DeviceRepository`.
- For details, see [Repositories (#4.2)]().

### Migrations and Seeding
Schema evolution is handled by `runMigrations`, which performs idempotent schema applications, column backfills, default merchant/VPA/demo customer seeding, and webhook secret rotations during boot or deployment upgrades.
- For details, see [Migrations and Seeding (#4.3)]().

---

# Page: Schema and Invariants

# Schema and Invariants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/db/src/repositories/customer.repository.js](packages/db/src/repositories/customer.repository.js)
- [packages/db/src/repositories/payment-session.repository.js](packages/db/src/repositories/payment-session.repository.js)
- [packages/db/src/sqlite-schema.sql](packages/db/src/sqlite-schema.sql)

</details>



## Purpose and Scope
This page details the database schema, persistence architecture, and database-level invariants implemented in `packages/db`. YOUPI PG utilizes a local SQLite database configured with Write-Ahead Logging (WAL) to ensure zero-dependency execution, robust concurrency control, and deterministic state transitions. The primary components covered include schema definitions (`sqlite-schema.sql`), the minor-unit money model, strict slot exclusivity partial indexes, FIFO queue positioning, and atomic repository operations.

Sources: [packages/db/src/sqlite-schema.sql:1-169]()

---

## 1. Core SQLite Schema Architecture
The persistence schema defines core entities required for a self-hosted zero-fee UPI payment gateway. The layout establishes strict foreign key constraints, cascading deletions where appropriate, and unique indexes to prevent data corruption.

- **Merchants Table (`merchants`)**: Stores merchant profile metadata, contact info, webhook secrets, and branding configs (`branding`) [packages/db/src/sqlite-schema.sql:5-16]().
- **Payment Receiving Accounts (`payment_receiving_accounts`)**: Manages merchant UPI IDs (VPAs), active states, and slot busy flags [packages/db/src/sqlite-schema.sql:19-30]().
- **Customers Table (`customers`)**: Owns customer identity data, email/mobile unique constraints, and WhatsApp Berry OTP challenge states [packages/db/src/sqlite-schema.sql:35-49]().
- **Customer Sessions Table (`customer_sessions`)**: Server-authoritative session engine for customer authentication tracking [packages/db/src/sqlite-schema.sql:54-65]().
- **Payment Sessions Table (`payment_sessions`)**: Core transaction ledger mapping orders to receiving accounts, amounts, verification levels, and statuses [packages/db/src/sqlite-schema.sql:71-98]().
- **Payment Observations Table (`payment_observations`)**: Stores ingested bank/SMS/Gmail credits mapped to fingerprints and attribution states [packages/db/src/sqlite-schema.sql:109-123]().

```mermaid
graph TD
    sub:Merchants["merchants"] --> sub:Receiving["payment_receiving_accounts"]
    sub:Merchants --> sub:Payment["payment_sessions"]
    sub:Customers["customers"] --> sub:CustSess["customer_sessions"]
    sub:Customers --> sub:Payment
    sub:Receiving --> sub:Payment
    sub:Receiving --> sub:Obs["payment_observations"]
    sub:Payment --> sub:Obs
```
*Figure 1: High-level database entity relationship topology.*

Sources: [packages/db/src/sqlite-schema.sql:1-123]()

---

## 2. Minor-Unit Money Model
To prevent floating-point rounding errors native to JavaScript and SQL (`0.1 + 0.2 != 0.3`), all monetary values in YOUPI PG are stored as integers representing the smallest currency unit (paise for INR).

- The `payment_sessions.amount_paise` column enforces a strict check constraint (`amount_paise > 0`) to prevent zero or negative value sessions [packages/db/src/sqlite-schema.sql:77]().
- Similarly, incoming bank observations store credits in `payment_observations.amount_paise` [packages/db/src/sqlite-schema.sql:113]() to enable exact byte-for-byte or integer amount matching against active checkout sessions.

Sources: [packages/db/src/sqlite-schema.sql:77](), [packages/db/src/sqlite-schema.sql:113]()

---

## 3. Slot Exclusivity and Partial Unique Indexes
A core architectural invariant of YOUPI PG is **single-slot UPI observation mapping**: at most one payment session per receiving account (VPA) may occupy the active observation window (`ACTIVE` or `PROCESSING`) at any given moment. 

Rather than relying purely on application-level locking, this invariant is enforced at the database level via a SQLite partial unique index:

```sql
CREATE UNIQUE INDEX IF NOT EXISTS idx_one_slot_per_receiving_account
  ON payment_sessions (receiving_account_id)
  WHERE status IN ('ACTIVE', 'PROCESSING') AND receiving_account_id IS NOT NULL;
```
[packages/db/src/sqlite-schema.sql:104-106]()

The repository method `PaymentSessionRepository.acquireSlotAtomic()` manages this transition atomically within a database transaction [packages/db/src/repositories/payment-session.repository.js:85-86](). It checks for existing active/processing sessions, evaluates expiration timestamps (stale checks), and transitions vacant slots to `ACTIVE` or busy slots to `QUEUED`.

```mermaid
graph TD
    sub:Call["PaymentSessionRepository.acquireSlotAtomic"] --> sub:Check["Check activeRow on receiving_account_id"]
    sub:Check --> sub:IsActive{"Slot Busy?"}
    sub:IsActive -- "No" --> sub:Grant["Grant ACTIVE status & set expires_at"]
    sub:IsActive -- "Yes" --> sub:Stale{"Is Expired / Stale?"}
    sub:Stale -- "Yes" --> sub:Expire["Transition old session to EXPIRED/FAILED"]
    sub:Expire --> sub:Grant
    sub:Stale -- "No" --> sub:Queue["Assign QUEUED and next queue_position"]
```
*Figure 2: Data flow and code entity space for slot acquisition (`PaymentSessionRepository.acquireSlotAtomic`).*

Sources: [packages/db/src/sqlite-schema.sql:101-106](), [packages/db/src/repositories/payment-session.repository.js:85-177]()

---

## 4. Queue Positions and State Transitions
When a receiving account's single slot is occupied, incoming payment sessions are assigned a sequential `queue_position` and placed into the `QUEUED` status [packages/db/src/repositories/payment-session.repository.js:154-175]().

- **Queue Calculation**: The repository queries the maximum `queue_position` for the given `receiving_account_id` where `status = 'QUEUED'`, incrementing by 1 [packages/db/src/repositories/payment-session.repository.js:158-164]().
- **State Invariants**: State transitions are strictly validated. Sessions cannot transition out of terminal states (`SUCCESS`, `FAILED`, `EXPIRED`) or illegally bypass workflow stages.

Sources: [packages/db/src/repositories/payment-session.repository.js:154-175]()

---

## 5. SQLite WAL Configuration and Concurrency
To support concurrent observation ingestions from the tri-channel observation mesh (SMS, Gmail, Android app) alongside high-throughput checkout creations, the persistence layer configures SQLite with Write-Ahead Logging (WAL) mode. WAL mode permits simultaneous readers and writers, eliminating database lock contention during webhook dispatches and polling ingestions.

Sources: [packages/db/src/sqlite-schema.sql:1-3]()

---

# Page: Repositories

# Repositories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/db/src/repositories/customer-session.repository.js](packages/db/src/repositories/customer-session.repository.js)
- [packages/db/src/repositories/customer.repository.js](packages/db/src/repositories/customer.repository.js)
- [packages/db/src/repositories/device.repository.js](packages/db/src/repositories/device.repository.js)
- [packages/db/src/repositories/merchant.repository.js](packages/db/src/repositories/merchant.repository.js)
- [packages/db/src/repositories/payment-session.repository.js](packages/db/src/repositories/payment-session.repository.js)
- [packages/db/src/sqlite-schema.sql](packages/db/src/sqlite-schema.sql)

</details>



## Purpose and Scope

The persistence layer of YOUPI PG V2 (`packages/db`) implements an object-relational repository pattern over an embedded SQLite database (`packages/db/src/sqlite-schema.sql:1-169`). Repositories encapsulate raw SQL queries, transaction boundaries, schema mapping, and cryptographic operations (such as encryption at rest and blind indexing). This page documents the core repository APIs: `CustomerRepository`, `PaymentSessionRepository`, `MerchantRepository`, `ReceivingAccountRepository`, `CustomerSessionRepository`, and `DeviceRepository`.

Sources:
- `packages/db/src/sqlite-schema.sql:1-169`

---

## `CustomerRepository` API

`CustomerRepository` manages gateway-owned customer identities, authentication credentials, and WhatsApp Berry OTP challenges [`packages/db/src/repositories/customer.repository.js:7-14`].

### Key Methods
- `create(data)`: Validates and inserts a customer record with normalized email/mobile fields, optional password hashing via `hashPassword`, and default status `ACTIVE` [`packages/db/src/repositories/customer.repository.js:29-81`].
- `findById(id)`: Queries customer by primary UUID (`customers.id`) [`packages/db/src/repositories/customer.repository.js:88-93`].
- `findByEmail(email)` / `findByMobile(mobileNumber)` / `findByPhone(arg1, arg2)`: Normalizes and searches customer records, handling standard 10-digit formats and country codes [`packages/db/src/repositories/customer.repository.js:100-134`].
- `verifyCredentials(arg1, arg2, arg3)`: Authenticates via email/mobile and password, updating `last_login_at` on success and stripping `passwordHash` from the returned profile [`packages/db/src/repositories/customer.repository.js:159-186`].
- `setOtp(mobileNumber, otpCode, expiresAt)` / `verifyOtp(...)`: Handles cryptographic OTP persistence (`encryptAtRest`) and attempt tracking [`packages/db/src/repositories/customer.repository.js:195-213`].

Sources:
- `packages/db/src/repositories/customer.repository.js:7-213`

---

## `PaymentSessionRepository` API and Atomic Slot Acquisition

`PaymentSessionRepository` handles checkout lifecycle states, order mapping, and single-slot FIFO queue enforcement [`packages/db/src/repositories/payment-session.repository.js:4-10`].

### Key Methods
- `create(data)`: Initializes a payment session in `INITIATED` status with minor-unit `amountPaise` [`packages/db/src/repositories/payment-session.repository.js:12-46`].
- `findByOrderId(merchantId, orderId)` / `findByCustomerId(customerId)` / `findByMerchantId(merchantId, limit)`: Query wrappers for merchant and consumer dashboards [`packages/db/src/repositories/payment-session.repository.js:54-77`].
- `acquireSlotAtomic(sessionId, receivingAccountId, durationMs)`: Executes an atomic database transaction enforcing the core UPI invariant—only *one* active or processing session may occupy a receiving account's slot at any time [`packages/db/src/repositories/payment-session.repository.js:85-113`]. If occupied, sessions are transitioned to `QUEUED` with an assigned `queue_position` [`packages/db/src/repositories/payment-session.repository.js:154-177`].

Sources:
- `packages/db/src/repositories/payment-session.repository.js:4-177`

---

## `MerchantRepository` API and Credential Serialization

`MerchantRepository` manages merchant accounts, business configurations, webhook secrets, and encrypted branding properties (`packages/db/src/repositories/merchant.repository.js:36-42`).

### Key Methods
- `create(data)`: Inserts a merchant record, serializing branding structures and encrypting webhook secrets (`encryptAtRest`) [`packages/db/src/repositories/merchant.repository.js:47-74`].
- `findById(id)` / `findBySlug(slug)` / `getDefault()` / `findAll()`: Lookup APIs prioritizing the canonical default merchant ID (`00000000-0000-0000-0000-000000000001`) [`packages/db/src/repositories/merchant.repository.js:76-101`].
- `update(id, updates)`: Patches merchant properties, supporting dynamic webhook secret rotation and Gmail OAuth configuration serialization [`packages/db/src/repositories/merchant.repository.js:103-141`].
- `serializeBranding(branding)` / `deserializeBranding(raw)`: Internal helpers that encrypt/decrypt nested Gmail OAuth credentials (`clientSecret`, `refreshToken`, `apiKey`) inside `branding.gmailConfig` [`packages/db/src/repositories/merchant.repository.js:8-34`].

Sources:
- `packages/db/src/repositories/merchant.repository.js:1-158`

---

## `ReceivingAccountRepository` API

Receiving accounts represent UPI Virtual Payment Addresses (VPAs) bound to merchants (`packages/db/src/sqlite-schema.sql:19-30`). 

### Invariants & Table Structure
- Enforces a unique index ensuring at most one active receiving VPA per merchant (`idx_single_active_vpa_per_merchant`) [`packages/db/src/sqlite-schema.sql:32-32`].
- Tracks slot occupancy (`is_slot_busy`) and links directly to the currently active `payment_sessions` record via `current_active_session_id` [`packages/db/src/sqlite-schema.sql:26-27`].

Sources:
- `packages/db/src/sqlite-schema.sql:18-33`

---

## `CustomerSessionRepository` and `DeviceRepository` (Blind Indexing)

Both `CustomerSessionRepository` and `DeviceRepository` implement server-authoritative authentication tokens using keyed blind indexing (`@youpi/common` `blindIndex`) [`packages/db/src/repositories/customer-session.repository.js:2-5`, `packages/db/src/repositories/device.repository.js:2-5`].

### Key Mechanisms
- **Blind Index Storage**: Raw session tokens (`csess_*`) and device tokens (`devtok_*`) are never stored in plaintext or reversible hashes in the database. Instead, a keyed HMAC digest (`blindIndex(token, INDEX_NS)`) is persisted [`packages/db/src/repositories/customer-session.repository.js:38-44`, `packages/db/src/repositories/device.repository.js:57-59`].
- **Legacy Migration**: Both repositories include fallback support for legacy plaintext rows, automatically re-indexing tokens on first successful read (`findByToken`) [`packages/db/src/repositories/customer-session.repository.js:75-88`, `packages/db/src/repositories/device.repository.js:91-103`].

Sources:
- `packages/db/src/repositories/customer-session.repository.js:1-181`
- `packages/db/src/repositories/device.repository.js:1-230`

---

## Architecture and Data Flow Diagrams

### Diagram 1: Payment Slot Acquisition & State Transition Flow (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph "Natural Language: UPI Queue Request"
        A["Client Checkout Request"] --> B["Acquire Receiving Account Slot"]
    end

    subgraph "Code Entity Space: packages/db/src/repositories/payment-session.repository.js"
        B --> C["PaymentSessionRepository.acquireSlotAtomic()"]
        C --> D{"Query Active/Processing Session"}
        D -->|Stale Slot Found| E["Transition to EXPIRED / FAILED"]
        D -->|Slot Vacant| F["Transition to ACTIVE & Set 5m Expiry"]
        D -->|Slot Occupied| G["Calculate Next queue_position & Transition to QUEUED"]
        F --> H["Update payment_receiving_accounts.is_slot_busy = 1"]
    end

    Sources: ["packages/db/src/repositories/payment-session.repository.js:85-177"]
```

### Diagram 2: Cryptographic Persistence and Blind Indexing Architecture

```mermaid
graph TD
    subgraph "Input Data Space"
        A["Customer Bearer Token 'csess_xyz'"] --> B["CustomerSessionRepository.create()"]
        C["Device Token 'devtok_abc'"] --> D["DeviceRepository.create()"]
        E["Merchant Webhook Secret"] --> F["MerchantRepository.create()"]
    end

    subgraph "Code Entity Space: packages/db/src/repositories/"
        B --> G["blindIndex(token, 'csess')"]
        D --> H["blindIndex(token, 'devtok')"]
        F --> I["encryptAtRest(secret)"]
    end

    subgraph "Database Storage: packages/db/src/sqlite-schema.sql"
        G --> J["customer_sessions.token (HMAC Digest)"]
        H --> K["devices.device_token (HMAC Digest)"]
        I --> L["merchants.webhook_secret (Encrypted Blob)"]
    end

    Sources: ["packages/db/src/repositories/customer-session.repository.js:26-50", "packages/db/src/repositories/device.repository.js:32-64", "packages/db/src/repositories/merchant.repository.js:47-74", "packages/db/src/sqlite-schema.sql:1-169"]
```

---

# Page: Migrations and Seeding

# Migrations and Seeding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/db/src/migrate.js](packages/db/src/migrate.js)

</details>



This section details the persistence layer's migration and seeding engine located in `packages/db/src/migrate.js`. The migration utility provides idempotent schema evolution, safe column backfills for existing databases, conditional legacy schema migrations, default entity seeding (such as the default merchant, UPI VPA, and demo customer), and webhook secret management and rotation.

---

## 1. Migration Architecture and Execution Flow

The core migration runner function, `runMigrations()`, acts as the single entry point for setting up and updating the SQLite database state [packages/db/src/migrate.js:18-19](). It reads the base DDL schema file `sqlite-schema.sql` [packages/db/src/migrate.js:20-21]() and sequentially applies safety checks, structural alterations, schema creation, and default entity seeds.

```mermaid
graph TD
    Start["runMigrations(targetDb)"] --> Inspect["Inspect 'customers' Table Schema"]
    Inspect --> CheckObsolete{"Has Obsolete Schema?"}
    CheckObsolete -- Yes --> CheckCount{"Customer Count == 0?"}
    CheckCount -- Yes --> DropTable["Drop Obsolete Tables safely"]
    CheckCount -- No --> LogWarning["Log Warning (Manual Migration Required)"]
    CheckObsolete -- No --> ApplyFallbacks["Apply Safe ALTER TABLE statements"]
    DropTable --> ApplyFallbacks
    LogWarning --> ApplyFallbacks
    ApplyFallbacks --> ExecDDL["Execute sqlite-schema.sql DDL"]
    ExecDDL --> ApplyPostAlter["Apply Post-Schema Alterations & Indexes"]
    ApplyPostAlter --> SeedCheck["Seed Default Merchant & VPA"]
    SeedCheck --> End["Migration Complete"]

    classDef default font-family:monospace;
```
**Sources:** `[packages/db/src/migrate.js:1-120]()`

---

## 2. Idempotent Schema Evolution and Column Backfills

To support zero-downtime upgrades across schema versions without destructive resets, `runMigrations` implements defensive DDL execution. It wraps `ALTER TABLE` statements in try-catch blocks so that existing columns or indexes throw no errors if they are already present.

The following schema elements and backfill steps are managed during migration execution:
- **Customer Table Adjustments**: Adds missing columns (`email`, `mobile_number`, `otp_code`, `otp_expires_at`, `otp_attempts`, `is_phone_verified`, `ban_reason`, `banned_at`, `unbanned_at`, `last_device`) [packages/db/src/migrate.js:51-60]().
- **Payment Session Extensions**: Ensures session tracking includes `device_id`, `verification_level`, `verification_sources`, and `verification_tag` [packages/db/src/migrate.js:61-64]() / [packages/db/src/migrate.js:86]() .
- **Receiving Account Flags**: Adds `is_merchant_enabled` flags and unique active VPA per merchant constraints [packages/db/src/migrate.js:73-74]().
- **Device Binding Table**: Creates the `devices` table for device fingerprinting and tracks foreign keys from payment sessions [packages/db/src/migrate.js:86-104]().

```mermaid
graph LR
    subcode["Migration Script Execution"]
    DB[(SQLite DB)]
    Schema["sqlite-schema.sql"]
    
    runMigrations["runMigrations()"] -->|Reads| Schema
    runMigrations -->|Executes DDL| DB
    runMigrations -->|Applies Safe ALTERs| DB
    
    classDef default font-family:monospace;
```
**Sources:** `[packages/db/src/migrate.js:1-120]()`

---

## 3. Legacy Schema Migration and Safety

When upgrading older database instances, the migration runner inspects the `customers` table metadata via `PRAGMA table_info(customers)` [packages/db/src/migrate.js:26-27](). 

If an obsolete schema is detected (e.g., relying on `phone_number` or `merchant_id` instead of `email`/`mobile_number`, or enforcing a `NOT NULL` constraint on `password_hash`), the migration runner checks the current row count [packages/db/src/migrate.js:28-36]():
1. **Zero Rows**: Foreign keys are temporarily disabled, obsolete tables (`customer_sessions` and `customers`) are dropped, and the fresh schema is applied [packages/db/src/migrate.js:37-41]().
2. **Non-Zero Rows**: The migration aborts table dropping, logs a detailed error, and leaves the existing schema untouched to prevent data loss [packages/db/src/migrate.js:42-44]().

| Condition | Row Count | Action Taken |
| :--- | :--- | :--- |
| Obsolete Schema Detected | `0` | Drops `customer_sessions` & `customers`, recreates via DDL |
| Obsolete Schema Detected | `> 0` | Logs warning, skips table drop, preserves data |
| Missing Columns (New Version) | Any | Executes idempotent `ALTER TABLE ADD COLUMN` |

**Sources:** `[packages/db/src/migrate.js:23-48]()`

---

## 4. Default Seeding: Merchant, VPA, and Secrets

Once schema invariants are satisfied, `runMigrations` seeds foundational entities required for immediate out-of-the-box operation.

### Merchant Seeding
If no merchants exist in the database, a default demo merchant is provisioned [packages/db/src/migrate.js:111-120]() using `MerchantRepository` [packages/db/src/migrate.js:7]():
- **ID**: `00000000-0000-0000-0000-000000000001` [packages/db/src/migrate.js:117]()
- **Business Name**: `YOUPI Demo Store` [packages/db/src/migrate.js:118]()
- **Slug**: `demo-store` [packages/db/src/migrate.js:119]()
- **Contact Email**: `merchant@youpi.local` [packages/db/src/migrate.js:120]()

### Webhook Secret Rotation & Configuration
Webhook signing secrets are validated and synchronized during initialization, pulling from environment-configured secrets via `@youpi/common` (`getCoinStoreWebhookSecret`, `LEGACY_DEFAULT_WEBHOOK_SECRET`) [packages/db/src/migrate.js:5]() to guarantee backward compatibility with legacy installations while supporting strict HMAC-SHA256 signature verification.

**Sources:** `[packages/db/src/migrate.js:1-120]()`

---

# Page: Observation Mesh

# Observation Mesh

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/observer-sdk/src/client.js](packages/observer-sdk/src/client.js)

</details>



The **Observation Mesh** is the multi-channel bank credit detection and telemetry sub-system in YOUPI-PG V2. Its primary responsibility is capturing incoming bank notifications, SMS alerts, and email statements across multiple independent communication vectors (Android device notifications, web-based SMS interfaces, and email inboxes), normalizing them, and submitting them securely to the payment core for transaction verification.

The observation mesh abstracts ingestion mechanics through a shared TypeScript SDK (`packages/observer-sdk`) and relies on three distinct observer runtimes.

```mermaid
graph TD
    subgraph "Observation Mesh Channels"
        A["AndroidObserverApp"] -->|submitAndroidSigned| B["PaymentObserverClient"]
        C["SmsObserverCDP"] -->|submitObservation| B
        D["GmailObserverOAuth"] -->|submitObservation| B
    end
    B -->|"/api/v1/pollers/events"| E["PaymentApiServer"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [packages/observer-sdk/src/client.js:28-103]()*

---

## 5.1. SMS Observer (Google Messages Web)

The SMS observer automates Google Messages on the web using Chrome DevTools Protocol (CDP) headless browser sessions. It runs as a standalone daemon under `apps/sms-observer`, monitoring incoming bank alert messages in real time, polling for updates, and forwarding raw or semi-normalized text to the central payment core.

For details, see [SMS Observer (Google Messages Web)](#5.1).

*Sources: [packages/observer-sdk/src/client.js:28-55]()*

---

## 5.2. Gmail Observer

The Gmail observer (`apps/gmail-observer`) handles automated inbox polling via OAuth2 credentials and CDP automation. It reads bank notification emails, strips boilerplate headers, extracts transaction amounts, UTRs, and timestamps, and pushes them to the core ingestion endpoints.

For details, see [Gmail Observer](#5.2).

*Sources: [packages/observer-sdk/src/client.js:28-55]()*

---

## 5.3. Android Observer App

The Android observer application is a native Kotlin foreground service package (`com.youpi.observer`) that monitors local SMS arrivals and system notifications. It features local SMS receiver components, a `NotificationListenerService` hook, signed payload generation, and built-in driver tooling for testing notification simulations.

For details, see [Android Observer App](#5.3).

*Sources: [packages/observer-sdk/src/client.js:69-120]()*

---

## 5.4. Observer SDK and Signed Ingestion

The observer SDK (`packages/observer-sdk`) provides the standard client wrapper (`PaymentObserverClient`) utilized by all observers to interface with the core payment API [packages/observer-sdk/src/client.js:3-121](). It handles authorization tokens, endpoint routing, and cryptographic request signing.

```mermaid
sequenceDiagram
    participant O as "PaymentObserverClient"
    participant S as "PaymentApiServer"
    
    O->>O: "generateHmac(sigPayload, signingKey)"
    O->>S: "POST /api/v1/pollers/android/events (X-Signature, X-Timestamp)"
    S-->>O: "Accepted / Verification Response"
```
*Sources: [packages/observer-sdk/src/client.js:69-103]()*

The SDK provides `submitObservation()` for standard bearer-token authenticated ingestion channels [packages/observer-sdk/src/client.js:28-55]() and `submitAndroidSigned()` for HMAC-SHA256 authenticated Android device submissions [packages/observer-sdk/src/client.js:69-103](). It also manages heartbeat signals for device health reporting [packages/observer-sdk/src/client.js:109-120]().

For details, see [Observer SDK and Signed Ingestion](#5.4).

*Sources: [packages/observer-sdk/src/client.js:1-121]()*

---

# Page: SMS Observer (Google Messages Web)

# SMS Observer (Google Messages Web)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/sms-observer/src/__tests__/sms-observer.test.js](apps/sms-observer/src/__tests__/sms-observer.test.js)
- [apps/sms-observer/src/index.js](apps/sms-observer/src/index.js)
- [apps/sms-observer/src/server.js](apps/sms-observer/src/server.js)

</details>



## Purpose and Scope

The `apps/sms-observer` service acts as an automated observation channel within the YouPI-PG payment gateway mesh. Its primary responsibility is bridging bank SMS text alerts—captured either via CDP (Chrome DevTools Protocol) automation of Google Messages Web or injected via direct ingestion endpoints—into the core payment verification pipeline. It exposes a lightweight HTTP control plane for browser pairing, health monitoring, and active sweep operations.

Sources: `[apps/sms-observer/src/server.js:1-150]()`, `[apps/sms-observer/src/index.js:1-35]()`

---

## Service Initialization and Bootstrap

The entry point for the SMS observer service is defined in `[apps/sms-observer/src/index.js:6-30]`, which instantiates `SmsObserverService` and wraps it within `SmsObserverServer`. 

The service binds to a configurable local network interface (defaulting to loopback `127.0.0.1` via `YOUPI_BIND_HOST`) on port `SMS_OBSERVER_PORT` (default `6002`) to ensure that credentials and browser automation control ports are not exposed externally without a secure tunnel (`Cloudflare Tunnel`).

```mermaid
graph TD
    A["startSmsObserver"] --> B["SmsObserverService"]
    A --> C["SmsObserverServer"]
    C --> D["http.createServer"]
    D --> E["BindLoopbackInterface"]

    sub5["Sources: apps/sms-observer/src/index.js:6-30"]
```
Sources: `[apps/sms-observer/src/index.js:6-30]()`

---

## HTTP Server and API Endpoints

`SmsObserverServer` (`[apps/sms-observer/src/server.js:6-150]()`) processes incoming HTTP requests using a native Node.js HTTP router. It supports CORS preflight (`OPTIONS`), health checks, browser status queries, and authenticated SMS ingestion.

### Route Summary Table

| Method | Path | Auth Required | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | No | Returns service uptime, poll stats, and observed counts. |
| `GET` | `/api/browser/status` | No | Returns Google Messages Web connection status and mode. |
| `POST` | `/api/browser/auto-ensure` | Yes (Bearer) | Triggers auto-connection recovery for the browser automator. |
| `POST` | `/api/browser/launch-pairing` | Yes (Bearer) | Launches the browser window for Google Messages QR pairing. |
| `POST` | `/api/sweep` | Yes (Bearer) | Forces an immediate active message sweep during verification windows. |
| `POST` | `/process-sms` | Yes (Bearer) | Direct SMS intake bridge for webhooks, testing, or device sync. |

Security enforcement relies on bearer token validation (`hasBearer`) matching either `getObserverToken()` or `getAdminToken()` from `@youpi/common` (`[apps/sms-observer/src/server.js:2-68]()`).

```mermaid
graph TD
    IncomingReq["HTTP Request"] --> CheckPath{"Path & Method"}
    CheckPath -- "GET /health" --> HandleHealth["Return Uptime & Stats"]
    CheckPath -- "GET /api/browser/status" --> HandleStatus["Return Automator State"]
    CheckPath -- "POST /api/browser/auto-ensure" --> CheckAuth1["Verify Bearer Token"]
    CheckPath -- "POST /api/sweep" --> CheckAuth2["Verify Bearer Token"]
    CheckPath -- "POST /process-sms" --> CheckAuth3["Verify Bearer Token"]
    
    CheckAuth1 --> RunAutoEnsure["GoogleMessagesAutomator.autoEnsureConnection"]
    CheckAuth2 --> RunSweep["GoogleMessagesAutomator.pollRecentMessages"]
    CheckAuth3 --> RunProcess["SmsObserverService.processSms"]

    sub5["Sources: apps/sms-observer/src/server.js:35-144"]
```
Sources: `[apps/sms-observer/src/server.js:35-144]()`

---

## Bank SMS Parser

The parser module analyzes raw text messages received from banking senders (`VK-SBIUPI`, `VM-ICICIB`, etc.) to extract transactional metadata. As demonstrated in test fixtures (`[apps/sms-observer/src/__tests__/sms-observer.test.js:65-89]()`), the parser handles:
- **Amount Extraction**: Converts currency strings (e.g., `Rs 499.00`) into minor units (`amountPaise` as BigInt `49900n`).
- **Bank Reference Number**: Extracts UTR or reference IDs (`bankReferenceNumber`).
- **Sender VPA**: Identifies UPI handles (`senderVpa`).
- **Debit Filtering**: Discards debit alerts, ensuring only payment credits trigger observation events.

Sources: `[apps/sms-observer/src/__tests__/sms-observer.test.js:65-89]()`

---

## End-to-End SMS Attribution Flow

When an SMS is processed via `SmsObserverService.processSms()`, the payload is parsed, matched against active payment sessions, and if a matching amount and UTR are found, the session transitions to `SUCCESS`.

```mermaid
graph TD
    SMSInput["Incoming SMS Payload"] --> ParseSMS["BankSmsParser.parse"]
    ParseSMS --> ValidCredit{"Valid Credit SMS?"}
    ValidCredit -- "No" --> Ignore["Discard Message"]
    ValidCredit -- "Yes" --> CallService["SmsObserverService.processSms"]
    CallService --> MatchSession["Query PaymentSessionRepository"]
    MatchSession --> UpdateStatus["Update Session to PaymentStatus.SUCCESS"]
    UpdateStatus --> DispatchWebhook["Trigger Webhook / Notify API"]

    sub5["Sources: apps/sms-observer/src/__tests__/sms-observer.test.js:100-128"]
```
Sources: `[apps/sms-observer/src/__tests__/sms-observer.test.js:100-128]`, `[apps/sms-observer/src/server.js:122-144]()`

---

# Page: Gmail Observer

# Gmail Observer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/gmail-observer/src/__tests__/gmail-observer.test.js](apps/gmail-observer/src/__tests__/gmail-observer.test.js)
- [apps/gmail-observer/src/gmail-poller.js](apps/gmail-observer/src/gmail-poller.js)
- [apps/gmail-observer/src/index.js](apps/gmail-observer/src/index.js)
- [apps/gmail-observer/src/server.js](apps/gmail-observer/src/server.js)

</details>



The `apps/gmail-observer` service is a core component of the YouPI-PG tri-channel observation mesh. Its primary purpose is to monitor merchant bank accounts by polling Gmail inboxes via Google OAuth2 API integrations or through Chrome DevTools Protocol (CDP) browser automation. When bank credit notification emails arrive, the observer extracts transaction details (amount, sender VPA, UTR/reference number) and securely submits them to the Payment API using the observer SDK.

Sources: [apps/gmail-observer/src/index.js:1-35](), [apps/gmail-observer/src/gmail-poller.js:1-55]()

---

## Service Bootstrap and HTTP Routing

The service is initialized via `startGmailObserver()`, which instantiates a `GmailPoller` and a `GmailObserverServer`, binding to a local loopback interface by default to protect administrative endpoints [apps/gmail-observer/src/index.js:6-30] [apps/gmail-observer/src/server.js:6-17].

The HTTP server (`GmailObserverServer`) exposes several key administrative and callback endpoints:
- `GET /health`: Returns service status, uptime flags, and observation counters [apps/gmail-observer/src/server.js:35-46].
- `POST /stop`: Securely stops the active poller loop. Requires valid bearer authorization from an admin or observer token to prevent anonymous disruption of live payment settlements [apps/gmail-observer/src/server.js:48-62].
- `GET /oauth/url`: Generates a Google OAuth2 authorization URL embedding a cryptographically signed state token [apps/gmail-observer/src/server.js:64-100].
- `GET /oauth/callback`: Handles the Google OAuth redirect, validates the OAuth state against CSRF attacks, and exchanges the authorization code for tokens [apps/gmail-observer/src/server.js:102-125].

```mermaid
graph TD
  Client["HTTP Client / Admin"] -->|"GET /oauth/url"| Server["GmailObserverServer"]
  Server -->|"Fetch client config"| PaymentAPI["Payment API"]
  Server -->|"Generate signed state"| OAuth["Google OAuth2 Endpoint"]
  Client -->|"GET /oauth/callback?code=X&state=Y"| Server
  Server -->|"consumeOAuthState()"| StateCheck{{"State Valid?"}}
  StateCheck -->|Yes| TokenEx["Exchange Code for Refresh Token"]
  StateCheck -->|No| Reject["HTTP 400 Bad Request"]

  sub_services["Code Entities"]
  classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
  class Server,OAuth code;
```
*Sources: [apps/gmail-observer/src/server.js:1-125](), [apps/gmail-observer/src/index.js:1-30]()*

---

## OAuth2 Credential Management & Token Lifecycle

The `GmailPoller` class manages Google OAuth2 credentials and token lifecycles [apps/gmail-observer/src/gmail-poller.js:39-125]. Credentials can be configured locally or fetched dynamically from the Payment API via authenticated admin endpoints [apps/gmail-observer/src/gmail-poller.js:70-86].

When the polling cycle runs or an action requires API access, `getAccessToken()` checks the validity of the current cached access token [apps/gmail-observer/src/gmail-poller.js:88-91]. If expired or missing, it makes a secure grant request to `https://oauth2.googleapis.com/token` using the stored `refresh_token`, `client_id`, and `client_secret` [apps/gmail-observer/src/gmail-poller.js:100-111]. Tokens are cached in memory with a safety margin (`expires_in - 120` seconds) to prevent race conditions during prolonged operations [apps/gmail-observer/src/gmail-poller.js:118-120].

```mermaid
graph TD
  Poller["GmailPoller.getAccessToken()"] --> CheckCache{{"Token Valid & Unexpired?"}}
  CheckCache -->|Yes| ReturnToken["Return cachedAccessToken"]
  CheckCache -->|No| FetchCreds["fetchCredentialsFromPaymentApi()"]
  FetchCreds --> PostGoogle["POST oauth2.googleapis.com/token"]
  PostGoogle --> ParseToken["Store access_token & calculate tokenExpiresAt"]
  ParseToken --> ReturnToken

  sub_entities["Code Entities"]
  classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
  class Poller,FetchCreds,PostGoogle code;
```
*Sources: [apps/gmail-observer/src/gmail-poller.js:70-125]()*

---

## Email Polling, Extraction, and Parsing Pipeline

The polling mechanism operates on a configurable timer (`GMAIL_POLL_INTERVAL_MS`, defaulting to `5000ms`) [apps/gmail-observer/src/gmail-poller.js:50, 189-200]. Incoming messages retrieved from Gmail are processed through body extraction utilities and the `BankEmailParser` [apps/gmail-observer/src/gmail-poller.js:3-37, 144-147].

Because Gmail API payloads can be structured as plain text, HTML parts, or multi-part structures with base64url encoding, `extractBodyFromGmailPayload()` normalizes these structures into readable text strings [apps/gmail-observer/src/gmail-poller.js:5-37]. The extracted message is then evaluated by `BankEmailParser.parse()`, which identifies credit alert patterns (such as HDFC, ICICI, or generic UPI credit notifications) while filtering out debit alerts [apps/gmail-observer/src/__tests__/gmail-observer.test.js:45-84].

Once parsed, the observation payload is transmitted to the Payment API using `PaymentObserverClient.submitObservation()` from `@youpi/observer-sdk` [apps/gmail-observer/src/gmail-poller.js:51-54, 160-179].

```mermaid
graph TD
  Timer["GmailPoller.start() timer"] --> Poll["pollCycle()"]
  Poll --> FetchAPI["Fetch Unread Gmail Messages"]
  FetchAPI --> Extract["extractBodyFromGmailPayload(payload)"]
  Extract --> Parse["BankEmailParser.parse(email)"]
  Parse --> CheckParsed{{"Valid Credit Email?"}}
  CheckParsed -->|Yes| Submit["PaymentObserverClient.submitObservation()"]
  CheckParsed -->|No| Skip["Discard Message"]
  Submit --> ApiCall["POST /api/v1/pollers/observation (Payment API)"]

  sub_pipeline["Code Entities"]
  classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
  class Poll,Extract,Parse,Submit,ApiCall code;
```
*Sources: [apps/gmail-observer/src/gmail-poller.js:5-37, 144-187](), [apps/gmail-observer/src/__tests__/gmail-observer.test.js:45-84]()*

---

## Browser Automation (CDP)

In addition to API-based polling via the Gmail REST API, the service includes a browser automation layer (`GmailBrowserAutomator`) [apps/gmail-observer/src/server.js:4] managed alongside the `GmailPoller` [apps/gmail-observer/src/server.js:16]. This automator leverages Chrome DevTools Protocol (CDP) to drive headless or headed browser instances when API scopes are restricted or interactive session cookies/DOM scraping are required to capture bank alerts directly from webmail clients.

Sources: [apps/gmail-observer/src/server.js:4, 16](), [apps/gmail-observer/src/gmail-poller.js:3-4]()

---

# Page: Android Observer App

# Android Observer App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/android-observer-app/__tests__/android-observer.test.js](apps/android-observer-app/__tests__/android-observer.test.js)
- [apps/android-observer-app/simulate-notification.js](apps/android-observer-app/simulate-notification.js)

</details>



The Android Observer App (package package/app namespace `com.youpi.observer`) is a Kotlin-based Android foreground service designed to capture incoming bank and UPI payment notifications from status bar notifications (`NotificationListenerService`) and SMS broadcasts (`BroadcastReceiver`). It signs captured payment payloads using device-bound HMAC keys and pushes them securely to the self-hosted YOUPI Payment Gateway instance.

---

### Purpose and Scope
This document covers the internal design, runtime architecture, cryptographic signing mechanism, and simulation/testing tooling associated with the Android observer component. It details how the app initializes, pairs with the gateway via enrollment tokens, maintains liveness heartbeats, validates timestamps to prevent replay attacks, and feeds transaction metadata directly into the verification pipeline.

Sources: `apps/android-observer-app/__tests__/android-observer.test.js:1-97`, `apps/android-observer-app/simulate-notification.js:1-67`

---

### 1. Architecture and Core Kotlin Services (`com.youpi.observer`)

The Android Observer App runs primarily as a persistent foreground service on target merchant or dedicated monitoring devices. Its core architecture consists of three principal modules:
1. **Foreground Service Supervisor**: Maintains an active system notification to prevent the Android OS from killing the background worker, ensuring continuous uptime.
2. **Notification & SMS Interceptors**: `NotificationListenerService` hooks into incoming app notifications (from apps like Google Pay, PhonePe, Paytm, and banking apps), while the SMS `BroadcastReceiver` intercepts transactional text messages.
3. **Crypto & Network Client**: Handles secure enrollment, persistent key storage in Android Keystore, HMAC-SHA256 request signing, and encrypted payload dispatch to the payment API endpoints.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        OS["Android OS Status Bar"] -->|Notification Event| Listener["Notification Listener Service"]
        SMS["SMS Inbox Broadcast"] -->|SMS Received| Receiver["SMS Broadcast Receiver"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        Listener -->|Captured Text| Driver["AndroidObserverDriver"]
        Receiver -->|Parsed SMS| Driver
        Driver -->|HMAC-SHA256 Sign| Net["HTTP Client /api/v1/pollers/android/events"]
    end

    OS --> Listener
    SMS --> Receiver

    style Natural_Language_Space fill:none,stroke:#000,stroke-width:1px
    style Code_Entity_Space fill:none,stroke:#000,stroke-width:1px
```
Sources: `apps/android-observer-app/__tests__/android-observer.test.js:1-97`, `apps/android-observer-app/simulate-notification.js:1-67`

---

### 2. Device Enrollment and HMAC-SHA256 Signed Ingestion

Before an Android device can submit payment observations, it must complete a secure handshake with the payment gateway using an enrollment token configured via environment variables.

During the pairing phase handled by `AndroidObserverDriver.pair()`, the device transmits its identity and receives a unique `deviceId` and `signingKey` [apps/android-observer-app/__tests__/android-observer.test.js:36-46](). All subsequent observations are signed with this secret key.

```mermaid
sequenceDiagram
    participant D as "AndroidObserverDriver"
    participant A as "Payment API Server"
    participant D_DB as "Database Storage"

    D->>A: "pair(enrollmentSecret)"
    A->>D_DB: "Validate ANDROID_ENROLLMENT_SECRET"
    D_DB-->>A: "Token Valid"
    A-->>D: "Return { paired: true, deviceId, signingKey }"
    
    Note over D,A: "Subsequent Observation Flow"
    D->>D: "Sign payload with HMAC-SHA256(signingKey)"
    D->>A: "submitObservation() -> /api/v1/pollers/android/events"
    A->>A: "Verify Timestamp Drift & HMAC Signature"
    A-->>D: "HTTP 200 OK & Attribution Result"
```
Sources: `apps/android-observer-app/__tests__/android-observer.test.js:29-64`, `apps/android-observer-app/simulate-notification.js:18-32`

---

### 3. Replay Protection and Timestamp Validation

To safeguard against network replay attacks and intercepted observation packets, the gateway enforces a strict validity window on incoming requests from Android observers. 

Observations submitted with timestamps exceeding a 60-second drift window relative to the server clock are automatically rejected with an HTTP 401 Unauthorized response [apps/android-observer-app/__tests__/android-observer.test.js:54-64]():

```javascript
test('rejects observation with expired/drifted timestamp (Replay Protection)', async () => {
  // Timestamp 2 minutes in the past (> 60s drift)
  const oldTimestamp = Date.now() - 120000;
  const res = await driver.submitObservation({
    amount: '200.00',
    timestampOverride: oldTimestamp
  });

  assert.equal(res.status, 401);
  assert.ok(res.body.error.includes('validity window'));
});
```

Sources: `apps/android-observer-app/__tests__/android-observer.test.js:54-64`

---

### 4. Driver and Simulation Tooling

To facilitate development, end-to-end integration testing, and desktop verification without requiring physical Android hardware, the repository provides a TypeScript/JavaScript test driver (`AndroidObserverDriver`) and a CLI notification simulator (`simulate-notification.js`) [apps/android-observer-app/simulate-notification.js:1-66]().

The simulation CLI executes a complete lifecycle demonstration:
1. Initializes `AndroidObserverDriver` with target API credentials [apps/android-observer-app/simulate-notification.js:18-22]().
2. Enrolls and pairs the simulated device against `/api/v1/pollers/android/pair` [apps/android-observer-app/simulate-notification.js:24-27]().
3. Dispatches a liveness heartbeat (`sendHeartbeat()`) [apps/android-observer-app/simulate-notification.js:29-32]().
4. Constructs a synthetic UPI notification payload mimicking an incoming payment (e.g., PhonePe transaction) [apps/android-observer-app/simulate-notification.js:34-46]().
5. Signs and submits the payload to `/api/v1/pollers/android/events` [apps/android-observer-app/simulate-notification.js:48-60]().

```mermaid
graph TD
    subgraph Tooling_Entities ["Tooling & Test Entities"]
        CLI["simulate-notification.js"] -->|Instantiates| Driver["AndroidObserverDriver"]
        Test["android-observer.test.js"] -->|Drives| Driver
        Driver -->|POST /pair| API["Payment API Gateway"]
        Driver -->|POST /events| API
        API -->|Attribution & DB Update| DB["SQLite Database"]
    end

    style Tooling_Entities fill:none,stroke:#000,stroke-width:1px
```
Sources: `apps/android-observer-app/__tests__/android-observer.test.js:1-97`, `apps/android-observer-app/simulate-notification.js:1-67`

---

# Page: Observer SDK and Signed Ingestion

# Observer SDK and Signed Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/common/src/secrets.js](packages/common/src/secrets.js)
- [packages/observer-sdk/src/client.js](packages/observer-sdk/src/client.js)

</details>



## Purpose and Scope

The `packages/observer-sdk` package provides a unified client library utilized by all bank credit observers within the YOUPI-PG tri-channel observation mesh. It abstracts communication with the Payment Core API, handling standard token-authenticated poller ingestion as well as cryptographically signed Android notification uploads using HMAC-SHA256. 

This page details the implementation of the `PaymentObserverClient` class, the signed ingestion contract, timestamp and payload binding, and integration with the backend polling routes.

Sources: `packages/observer-sdk/src/client.js:3-121` [packages/observer-sdk/src/client.js:3-121]()

---

## Client Architecture and Initialization

The core interface is the `PaymentObserverClient` class, which handles base URL resolution and environment configurations [packages/observer-sdk/src/client.js:3-13](). 

When instantiated, the client resolves the API base URL from options or falls back to `BASE_PAYMENT_API_URL`, defaulting to `http://localhost:6100` [packages/observer-sdk/src/client.js:10-13]().

### Configuration Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `apiBaseUrl` | `string` | `process.env.BASE_PAYMENT_API_URL` or `http://localhost:6100` | Target Payment API endpoint. |
| `sourceName` | `string` | *Required* | Identifier of the observer channel (e.g., `sms-observer`, `gmail-observer`). |

Sources: `packages/observer-sdk/src/client.js:3-13` [packages/observer-sdk/src/client.js:3-13]()

---

## Standard Poller Ingestion Contract

For server-side or trusted background observers (such as the SMS web automation and Gmail OAuth observers), observations are submitted using bearer token authentication via `@youpi/common` secrets [packages/observer-sdk/src/client.js:1-2,15-41]() [packages/common/src/secrets.js:52]().

### Data Flow and Payload Normalization

The `submitObservation(data)` method constructs a standardized JSON payload, normalizes fields (such as converting amount representations, ensuring ISO date formats for `observedAt`, and pulling fallback properties for sender and raw text), and transmits a `POST` request to `/api/v1/pollers/events` [packages/observer-sdk/src/client.js:28-55]().

```mermaid
graph TD
    sub54_client["PaymentObserverClient.submitObservation"] --> sub54_payload["JSON Payload Construction"]
    sub54_payload --> sub54_fetch["fetch POST /api/v1/pollers/events"]
    sub54_fetch --> sub54_token["Authorization: Bearer getObserverToken()"]
    sub54_token --> sub54_core["Payment Core API"]

    style sub54_client fill:#fff,stroke:#333,stroke-width:2px
    style sub54_payload fill:#fff,stroke:#333,stroke-width:2px
    style sub54_fetch fill:#fff,stroke:#333,stroke-width:2px
    style sub54_token fill:#fff,stroke:#333,stroke-width:2px
    style sub54_core fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Standard poller observation ingestion pathway linking client methods to backend routes.*

Sources: `packages/observer-sdk/src/client.js:15-55` [packages/observer-sdk/src/client.js:15-55](), `packages/common/src/secrets.js:52` [packages/common/src/secrets.js:52]()

---

## Cryptographically Signed Android Ingestion

The Android Observer App operates in untrusted or semi-trusted mobile environments. To prevent tampering, spoofing, and replay attacks, the client utilizes `submitAndroidSigned(data)` to sign requests using HMAC-SHA256 [packages/observer-sdk/src/client.js:57-103]().

### HMAC-SHA256 Signing Mechanics

1. **Timestamp Generation**: A millisecond-accuracy Unix timestamp string is captured (`timestamp = Date.now().toString()`) [packages/observer-sdk/src/client.js:71]().
2. **Payload Serialization**: The observation object containing `deviceId`, `receivingAccountId`, `amount`, `amountPaise`, `observedAt`, and `rawNotification` is stringified (`bodyString`) [packages/observer-sdk/src/client.js:73-82]().
3. **Signature Payload Creation**: The signing payload binds the body string and the timestamp with a colon separator: `${bodyString}:${timestamp}` [packages/observer-sdk/src/client.js:83]().
4. **Digest Calculation**: An HMAC-SHA256 signature is generated using the device's pre-shared `signingKey` via `generateHmac` [packages/observer-sdk/src/client.js:1,84]().
5. **Transport Headers**: The request is dispatched to `/api/v1/pollers/android/events` carrying custom security headers: `X-Device-Id`, `X-Timestamp`, and `X-Signature` [packages/observer-sdk/src/client.js:70,86-95]().

```mermaid
graph TD
    sub54_android["PaymentObserverClient.submitAndroidSigned"] --> sub54_serialize["JSON.stringify(bodyObj)"]
    sub54_serialize --> sub54_sigString["Format sigPayload: bodyString + ':' + timestamp"]
    sub54_sigString --> sub54_hmac["generateHmac(sigPayload, signingKey)"]
    sub54_hmac --> sub54_headers["Attach X-Device-Id, X-Timestamp, X-Signature Headers"]
    sub54_headers --> sub54_post["POST /api/v1/pollers/android/events"]

    style sub54_android fill:#fff,stroke:#333,stroke-width:2px
    style sub54_serialize fill:#fff,stroke:#333,stroke-width:2px
    style sub54_sigString fill:#fff,stroke:#333,stroke-width:2px
    style sub54_hmac fill:#fff,stroke:#333,stroke-width:2px
    style sub54_headers fill:#fff,stroke:#333,stroke-width:2px
    style sub54_post fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Android signed ingestion pipeline showing cryptographic binding across code entities.*

Sources: `packages/observer-sdk/src/client.js:57-103` [packages/observer-sdk/src/client.js:57-103](), `packages/common/src/` [packages/common/src/]()

---

## Heartbeat and Device Health

The SDK also supports device health monitoring via `submitHeartbeat(deviceId)`, which pings the backend to report active status [packages/observer-sdk/src/client.js:105-121]().

- **Endpoint**: `/api/v1/pollers/android/heartbeat` [packages/observer-sdk/src/client.js:110]()
- **Headers**: `Content-Type: application/json`, `X-Device-Id` [packages/observer-sdk/src/client.js:111-116]()
- **Payload**: JSON-encoded `deviceId` [packages/observer-sdk/src/client.js:117]()

Sources: `packages/observer-sdk/src/client.js:105-121` [packages/observer-sdk/src/client.js:105-121]()

---

# Page: Frontend Applications

# Frontend Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/checkout-portal/src/index.js](apps/checkout-portal/src/index.js)

</details>



This page provides a high-level overview of the browser-facing applications and user interfaces within the YouPI-PG monorepo. The frontend suite consists of the checkout portal for consumer payments, the merchant admin dashboard for operations and store management, a reference demo store, a customer payment help portal, and an internal control center for process supervision. 

As a parent page, this section introduces each browser application and its core responsibilities. For detailed documentation on implementation, internal routing, and state management, refer to the child pages:
- Checkout Portal: see [Checkout Portal](#6.1)
- Merchant Admin Dashboard: see [Merchant Admin Dashboard](#6.2)
- Coin Wallet Demo Store: see [Coin Wallet Demo Store](#6.3)
- Control Center and Payment Help: see [Control Center and Payment Help](#6.4)

```mermaid
graph TD
    Client["Browser Client"] --> CheckoutPortal["CheckoutServer apps/checkout-portal/src/index.js"]
    Client --> AdminSPA["MerchantAdminApps apps/merchant-admin"]
    Client --> DemoStore["CoinWalletDemoStore apps/demo-store"]
    Client --> ControlCenter["ControlCenter apps/control-center"]
```
Sources: `apps/checkout-portal/src/index.js:1-30`

---

## 6.1 Checkout Portal

The checkout portal (`apps/checkout-portal`) is the primary payment interface presented to end-users when completing a transaction. It handles the rendering of the payment page (`checkout.html`), dynamic QR code generation, real-time Server-Sent Events (SSE) for transaction state changes, and hosting of the universal client SDK bundles.

The server is initialized via `startCheckoutServer`, binding by default to port `7000` on the loopback interface (`127.0.0.1`), where it interfaces with local tunnel services and the core payment API [apps/checkout-portal/src/index.js:5-24](). For details on the payment flow, QR rendering, and SDK hosting, see [Checkout Portal](#6.1).

```mermaid
graph TD
    BrowserClient["BrowserClient"] --> CheckoutServerInstance["CheckoutServer apps/checkout-portal/src/index.js"]
    CheckoutServerInstance --> CheckoutAPI["PaymentApiApps apps/payment-api"]
```
Sources: `apps/checkout-portal/src/index.js:5-24`

---

## 6.2 Merchant Admin Dashboard

The Merchant Admin Dashboard is a single-page application (`admin.html`) designed for merchants and administrators to monitor live operations, configure store settings, manage developer credentials, and review security settings. It features a dedicated cashier dock, an authentication wrapper, and active SSE and polling pipelines to reflect transaction states instantly.

The dashboard communicates directly with administrative endpoints to supervise the payment queue, manage UPI accounts, handle Cash-on-Delivery (COD) orders, and oversee Gmail/WhatsApp integrations. For deeper technical specifics on views and polling logic, see [Merchant Admin Dashboard](#6.2).

```mermaid
graph TD
    AdminUser["AdminUser"] --> AdminDashboard["AdminSPA apps/merchant-admin/admin.html"]
    AdminDashboard --> AdminAPI["PaymentApiApps apps/payment-api"]
```
Sources: `apps/checkout-portal/src/index.js:1-30`

---

## 6.3 Coin Wallet Demo Store

The Coin Wallet Demo Store serves as a fully functioning reference merchant integration within the ecosystem. It demonstrates product detail pages (PDP), five distinct payment outcome flows (including success, timeout, failure, and manual verification), and a webhook receiver endpoint to validate server-to-server notifications.

Developers use this reference store to test out-of-the-box integration behaviors, verify universal SDK data attributes, and observe end-to-end webhook validation without configuring a separate third-party e-commerce backend. For a complete review of the demo store implementation, see [Coin Wallet Demo Store](#6.3).

Sources: `apps/checkout-portal/src/index.js:1-30`

---

## 6.4 Control Center and Payment Help

The Control Center is an internal management and process supervision dashboard operating on port `8090`. It gives operators the ability to start, stop, and restart individual backend services, stream live diagnostic logs, and oversee gateway health. 

Alongside the Control Center, the customer payment help portal provides end-users with troubleshooting tools, payment status lookups, and dispute resolution guides. For configuration and operational details, see [Control Center and Payment Help](#6.4).

```mermaid
graph TD
    Operator["OperatorUser"] --> ControlCenterSvc["ControlCenter apps/control-center"]
    ControlCenterSvc --> ProcessSupervisor["ProcessSupervisor scripts/"]
```
Sources: `apps/checkout-portal/src/index.js:5-24`

---

# Page: Checkout Portal

# Checkout Portal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/checkout-portal/src/index.js](apps/checkout-portal/src/index.js)
- [apps/checkout-portal/src/server.js](apps/checkout-portal/src/server.js)
- [apps/checkout-portal/src/views/checkout.html](apps/checkout-portal/src/views/checkout.html)
- [apps/payment-api/src/routes/payments.routes.js](apps/payment-api/src/routes/payments.routes.js)
- [packages/common/src/state-transitions.js](packages/common/src/state-transitions.js)
- [packages/core/src/state-machine.js](packages/core/src/state-machine.js)

</details>



The Checkout Portal (`apps/checkout-portal`) is the browser-facing web application responsible for rendering the secure payment UI (`checkout.html`), generating dynamic UPI QR codes (`qr.js`), establishing Server-Sent Events (SSE) connections for live payment state transitions, and hosting the embedded universal SDK bundle (`youpi-checkout.js`).

---

## 1. Server Bootstrap and Architecture

The checkout server is instantiated via `CheckoutServer` and initialized through `startCheckoutServer()` [apps/checkout-portal/src/index.js:5-24](). It binds by default to loopback (`127.0.0.1`) on port `7000` (or `CHECKOUT_PORTAL_PORT`), serving requests behind a local Cloudflare Tunnel or reverse proxy [apps/checkout-portal/src/index.js:6-16](). 

Every response emitted by the portal is hardened with strict security headers defined in `BASE_SECURITY_HEADERS` [apps/checkout-portal/src/server.js:11-17](). These headers enforce strict Content Security Policy (CSP) directives, prevent MIME-type sniffing, restrict framing (`X-Frame-Options: SAMEORIGIN`), and govern cross-origin referrers [apps/checkout-portal/src/server.js:12-16]().

### Title: Checkout Portal Bootstrap and Component Flow
```mermaid
graph TD
    sub5["apps/checkout-portal/src/index.js"]
    sub6["apps/checkout-portal/src/server.js"]
    sub7["apps/payment-api"]

    sub5 -->|calls| sub6["CheckoutServer.createServer()"]
    sub6 -->|fetches state via internal token| sub7["GET /api/v1/checkout/:id/state"]
    sub6 -->|renders template| sub8["apps/checkout-portal/src/views/checkout.html"]
    sub6 -->|generates SVG| sub9["apps/checkout-portal/src/qr.js"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class sub5,sub6,sub7,sub8,sub9 default;
```

Sources: `[apps/checkout-portal/src/index.js:5-24]()`, `[apps/checkout-portal/src/server.js:11-17]()`, `[apps/checkout-portal/src/server.js:87-98]()`

---

## 2. Checkout Flow and Template Rendering

When a customer navigates to a checkout session URL, `CheckoutServer` retrieves the session state from the payment API using internal service tokens (`X-Internal-Token`) [apps/checkout-portal/src/server.js:87-98](). 

The template engine in `CheckoutServer.renderHtml()` interpolates merchant metadata, security banners, branding configurations, primary color variables, order amounts, and VPA strings into the static HTML template `checkout.html` [apps/checkout-portal/src/server.js:100-141](), [apps/checkout-portal/src/views/checkout.html:1-75](). 

Html attribute escaping is enforced via `escapeHtml()` to protect against script injection through malicious merchant titles or order identifiers [apps/checkout-portal/src/server.js:24-31]().

### Title: Checkout Template and State Resolution Dataflow
```mermaid
graph TD
    sub1["CheckoutServer.renderHtml()"] -->|reads template| sub2["apps/checkout-portal/src/views/checkout.html"]
    sub1 -->|escapes fields| sub3["escapeHtml(value)"]
    sub1 -->|injects branding| sub4["state.branding"]
    sub1 -->|injects status| sub5["state.upiServerIndicator"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class sub1,sub2,sub3,sub4,sub5 default;
```

Sources: `[apps/checkout-portal/src/server.js:24-31]()`, `[apps/checkout-portal/src/server.js:87-141]`, `[apps/checkout-portal/src/views/checkout.html:1-75]()`

---

## 3. Dynamic QR Code Rendering

The portal generates Scalable Vector Graphics (SVG) QR codes dynamically via `generateQrSvg` [apps/checkout-portal/src/server.js:5]() for standard UPI deep-link payment URIs (e.g., `upi://pay?pa=...&am=...`). The SVG output is embedded directly into the payment drawer, ensuring crisp rendering across high-DPI mobile displays and desktop browsers without requiring external image CDNs.

Sources: `[apps/checkout-portal/src/server.js:5]()`

---

## 4. Real-Time State Updates and SSE Infrastructure

The checkout portal maintains synchronization with backend payment session states using Server-Sent Events (SSE). As the payment progresses through states defined in `VALID_TRANSITIONS` (from `INITIATED` to `ACTIVE`, `PROCESSING`, and terminal outcomes like `SUCCESS` or `EXPIRED`) [packages/common/src/state-transitions.js:10-44](), the client-side script listens for real-time SSE broadcasts. This allows the payment interface to immediately transition UI elements, display success checkmarks, or trigger safe merchant return redirects without manual page reloads.

Sources: `[packages/common/src/state-transitions.js:10-44]()`, `[apps/checkout-portal/src/server.js:87-98]()`

---

## 5. SDK Bundle Hosting

The checkout server hosts the client-side universal integration script `youpi-checkout.js` [apps/checkout-portal/src/server.js:83]() under its static path routing. Merchant integrations load this script to inject the checkout modal iframe or trigger overlay flows directly from customer-facing web stores.

Sources: `[apps/checkout-portal/src/server.js:83]()`

---

# Page: Merchant Admin Dashboard

# Merchant Admin Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/merchant-admin/src/__tests__/merchant-admin.test.js](apps/merchant-admin/src/__tests__/merchant-admin.test.js)
- [apps/merchant-admin/src/index.js](apps/merchant-admin/src/index.js)
- [apps/merchant-admin/src/server.js](apps/merchant-admin/src/server.js)
- [apps/merchant-admin/src/views/admin.html](apps/merchant-admin/src/views/admin.html)

</details>



The `merchant-admin` application (`apps/merchant-admin`) serves as the central administrative interface and operational control hub for YOUPI PG V2. It provides a hardened Node.js HTTP server (`AdminServer`) wrapping a feature-complete single-page application (`admin.html`), transparent API proxies to the payment core engine, process supervisor integration, bearer token authorization, and real-time operational polling and Server-Sent Events (SSE) pipelines.

Sources: [apps/merchant-admin/src/server.js:1-50](), [apps/merchant-admin/src/index.js:1-34]()

---

## 1. Server Bootstrap and `AdminServer` Implementation

The administrative backend is orchestrated via the `AdminServer` class in `apps/merchant-admin/src/server.js`. It initializes database connections, binds repositories (`MerchantRepository`, `SupportTicketRepository`), loads the dashboard view template, and establishes routing tables.

The server is launched programmatically via `startAdminServer()` in `apps/merchant-admin/src/index.js`, which ensures database migrations are executed before binding to the loopback interface (`YOUPI_BIND_HOST`, defaulting to `127.0.0.1` to prevent unauthorized public exposure of administrative credentials).

```mermaid
graph TD
    A["startAdminServer()"] -->|Ensures DB & Migrations| B["getDatabase()"]
    A -->|Instantiates| C["AdminServer"]
    C -->|Reads Template| D["admin.html"]
    C -->|Listens on port| E["http.createServer()"]
    E -->|Binds to| F["YOUPI_BIND_HOST (127.0.0.1)"]

    sub5["Code Entity Mapping"]
    style sub5 fill:none,stroke:none
```
Sources: [apps/merchant-admin/src/server.js:50-77](), [apps/merchant-admin/src/index.js:6-29]()

---

## 2. Authentication Wrapper and Security Hardening

To safeguard administrative actions, the dashboard enforces strict authentication via constant-time token comparison and applies comprehensive security headers to every HTTP response.

### Bearer Token Verification
Incoming requests to protected endpoints are validated by `hasAdminToken(req)`, which parses the `Authorization` header, extracts the bearer token, and compares it against the system admin token using `safeEqual()` to mitigate timing attacks [apps/merchant-admin/src/server.js:19-24]().

### Security Headers
Every response served by `AdminServer` is augmented with `BASE_SECURITY_HEADERS`, establishing strict Content Security Policy (CSP), frame-ancestors restrictions, and content type sniffing defenses [apps/merchant-admin/src/server.js:12-17]().

```mermaid
sequenceDiagram
    participant Browser as "Browser Client"
    participant Server as "AdminServer (server.js)"
    participant Guard as "hasAdminToken()"
    participant Common as "safeEqual()"

    Browser->>Server: "GET /api/admin/tickets (Authorization: Bearer <token>)"
    Server->>Guard: "hasAdminToken(req)"
    Guard->>Common: "safeEqual(token, getAdminToken())"
    Common-->>Guard: "Boolean Result"
    alt Token Valid
        Guard-->>Server: "true"
        Server-->>Browser: "200 OK (Tickets Payload)"
    else Token Missing or Invalid
        Guard-->>Server: "false"
        Server-->>Browser: "401 Unauthorized (AUTH_REQUIRED)"
    end
```
Sources: [apps/merchant-admin/src/server.js:12-38]()

---

## 3. Proxy Pipelines and API Routing

The `AdminServer` acts as an intelligent API gateway, transparently proxying requests to internal microservices while stripping internal-only headers to prevent header spoofing.

### Transparent Core API Proxy
All requests matching `/api/*` (except specific admin routes) are forwarded to the Payment Core API running on `PAYMENT_API_PORT` (default `6100`) [apps/merchant-admin/src/server.js:154-170](). The proxy injects default merchant headers (`x-merchant-id`) if absent [apps/merchant-admin/src/server.js:166]().

### Control Center Supervisor Proxy
Requests targeting `/api/services/*` or `/api/logs/stream` are authenticated via `hasAdminToken(req)` and proxied to the Control Center process supervisor on `CONTROL_CENTER_PORT` (default `8090`) [apps/merchant-admin/src/server.js:121-152](). `sanitizedForwardHeaders()` is applied to strip `x-internal-render` and `x-internal-token` before forwarding [apps/merchant-admin/src/server.js:29-38]().

```mermaid
graph TD
    Client["Client Request (/api/*)"] -->|HTTP Request| Server["AdminServer (server.js)"]
    Server -->|Matches /api/services/*| AuthCheck{"hasAdminToken()"}
    AuthCheck -->|Unauthorized| Res401["401 Unauthorized"]
    AuthCheck -->|Authorized| ProxyCC["Proxy to Control Center (port 8090)"]
    Server -->|Matches /api/* (Core)| ProxyCore["Proxy to Payment API (port 6100)"]
    Server -->|Matches /api/admin/tickets| TicketRepo["TicketRepository.findTicketsByMerchant()"]

    sub3["Code Entity Space Architecture"]
    style sub3 fill:none,stroke:none
```
Sources: [apps/merchant-admin/src/server.js:101-170]()

---

## 4. `admin.html` Single Page Application (SPA)

The front-end interface located at `apps/merchant-admin/src/views/admin.html` is structured as a single-page application rendering multiple functional tabs and operational dock components.

### Core UI Tabs & Dock Components
- **Operations Tab**: Real-time receiving account slot ownership, active 5-minute slots, 30-second verification slots, and live payment queue visualization.
- **Store Settings Tab**: Merchant profile configuration, UPI VPA management, branding options, and webhook secret rotation.
- **Developer Hub**: API keys, documentation links, sandbox testing controls, and test-mode synthetic transaction simulation.
- **Security Tab**: Device binding management, automatic/manual ban enforcement, and security event logs.
- **Cashier Dock / Counter Desk**: Manual confirmation and decline interface for cash/card counter transactions (`CASH_COUNTER`/`CARD_COUNTER`).

The template uses `AdminServer.renderHtml()` to inject runtime configurations (such as API base URLs) [apps/merchant-admin/src/server.js:66-77]().

Sources: [apps/merchant-admin/src/views/admin.html:1-7147](), [apps/merchant-admin/src/server.js:66-77]()

---

## 5. Real-Time Pipelines: Polling and SSE

The dashboard relies on continuous data synchronization to reflect payment state transitions instantly:
1. **Server-Sent Events (SSE)**: Streams real-time updates regarding slot promotions, transaction verifications (L1/L2), and observer health status directly into the DOM without page reloads.
2. **Polling Fallbacks**: Background polling mechanisms periodically query backend REST endpoints for queue depths, ticket lists (`/api/admin/tickets`), and worker status.

Sources: [apps/merchant-admin/src/server.js:101-119](), [apps/merchant-admin/src/__tests__/merchant-admin.test.js:44-67]()

---

# Page: Coin Wallet Demo Store

# Coin Wallet Demo Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/coin-wallet-store/src/__tests__/coin-wallet-store.test.js](apps/coin-wallet-store/src/__tests__/coin-wallet-store.test.js)
- [apps/coin-wallet-store/src/index.js](apps/coin-wallet-store/src/index.js)
- [apps/coin-wallet-store/src/server.js](apps/coin-wallet-store/src/server.js)

</details>



The Coin Wallet Demo Store (`apps/coin-wallet-store`) serves as a reference merchant integration demonstrating how an e-commerce or digital-goods application integrates with the YOUPI Payment Gateway. It showcases a complete product catalog, custom top-up flows, secure server-to-server webhook handling with HMAC-SHA256 verification, and five distinct post-payment outcome flows (Success, Failed, Suspicious, Expired, and Cancelled).

Sources: `apps/coin-wallet-store/src/index.js:1-25`, `apps/coin-wallet-store/src/server.js:71-114` [apps/coin-wallet-store/src/index.js:1-25]()

---

## 1. Server Bootstrap and Configuration

The demo store is powered by `CoinWalletStoreServer` and initialized via `startCoinWalletStore()`. It binds by default to loopback (`127.0.0.1`) on port `5000` (or `COIN_STORE_PORT`), communicating with the payment core API via `YoupiPaymentClient` from `@youpi/merchant-sdk`.

```javascript
export function startCoinWalletStore(port = null, options = {}) {
  const finalPort = port || Number(process.env.COIN_STORE_PORT || 5000);
  const storeServer = new CoinWalletStoreServer(options);
  const rawServer = storeServer.createServer();
  const bindHost = process.env.YOUPI_BIND_HOST || '127.0.0.1';
  ...
}
```

Key configuration properties managed by `CoinWalletStoreServer`:
- `gatewayApiUrl`: Resolves to `PAYMENT_API_INTERNAL_URL` or `http://127.0.0.1:6100`.
- `merchantId`: Default demo merchant identifier (`00000000-0000-0000-0000-000000000001`).
- `webhookSecret`: Retrieved via `getCoinStoreWebhookSecret()` from `@youpi/common`.
- `publicBaseUrl`: Canonical origin for building return URLs (`COIN_STORE_PUBLIC_URL`).

Sources: `apps/coin-wallet-store/src/index.js:5-25`, `apps/coin-wallet-store/src/server.js:71-114` [apps/coin-wallet-store/src/index.js:5-25]()

---

## 2. Product Detail Page (PDP) & Checkout Initiation

The store exposes a Product Detail Page (`store.html`) allowing users to select pre-configured top-up packs (e.g., *Gamer Pack*, *Pro Vault*) or enter a custom coin amount.

```mermaid
graph TD
    A["BrowserClient"] -->|"GET /"| B["CoinWalletStoreServer"]
    B -->|"Renders store.html"| A
    A -->|"POST /api/checkout"| C["CoinWalletStoreServer"]
    C -->|"YoupiPaymentClient.createSession()"| D["PaymentAPI"]
    D -->|"Returns checkoutUrl"| C
    C -->|"JSON {checkoutUrl, orderId}"| A
    A -->|"Redirect/Modal"| E["CheckoutPortal"]

    subgraph "Natural Language Space to Code Entity Space"
        A["CustomerBrowser"]
        B["CoinWalletStoreServer.createServer()"]
        C["CoinWalletStoreServer Checkout Handler"]
        D["PaymentAPI /api/v1/checkout"]
        E["Checkout Portal apps/checkout-portal"]
    end
```

Sources: `apps/coin-wallet-store/src/server.js:136-200` [apps/coin-wallet-store/src/server.js:136-200]()

---

## 3. Five Outcome Flows & Return Handlers

When a payment session concludes, the checkout portal redirects the customer back to the demo store's return endpoints. The demo store handles five discrete outcome states:

1. **Success (`/wallet?orderId=...`)**: Verified session renders `wallet.html`, displaying updated vault balances and transaction history.
2. **Failed (`/order-failed`)**: Renders `order-failed.html` when payment execution fails at the bank/UPI level.
3. **Suspicious (`/order-suspicious`)**: Renders `order-suspicious.html` when fraud detection flags abnormal behavior or device mismatch.
4. **Expired (`/order-expired`)**: Renders `order-expired.html` when the payment FIFO slot timer expires before completion.
5. **Cancelled (`/order-cancelled`)**: Renders `order-cancelled.html` when the customer explicitly cancels the checkout session.

Sources: `apps/coin-wallet-store/src/server.js:107-114` [apps/coin-wallet-store/src/server.js:107-114]()

---

## 4. Webhook Receiver & HMAC Verification

Server-to-server notifications are delivered to `POST /api/webhook`. The endpoint enforces strict cryptographic verification and idempotency controls:

```mermaid
sequenceDiagram
    participant GW as PaymentGateway
    participant WH as CoinWalletStoreServer (/api/webhook)
    participant LD as Ledger & Wallet Vault

    GW->>WH: POST /api/webhook (JSON Payload)
    Note over WH: Verify X-Gateway-Signature (HMAC-SHA256)
    Note over WH: Validate X-Gateway-Timestamp (Skew < 5m)
    Note over WH: Check X-Gateway-Delivery-Id (Idempotency)
    alt Valid Signature & Event == SUCCESS
        WH->>LD: creditCoins(orderId, coins, packName)
        WH-->>GW: HTTP 200 OK {credited: true}
    else Invalid Signature or Replay
        WH-->>GW: HTTP 401 Unauthorized / HTTP 400 Bad Request
    end
```

### Security Invariants
- **HMAC Signature Check**: Validates `X-Gateway-Signature` against `webhookSecret` using `generateHmac`.
- **Timestamp Skew Window**: Rejects requests whose `X-Gateway-Timestamp` deviates by more than `WEBHOOK_MAX_SKEW_MS` (5 minutes).
- **Delivery Idempotency**: Tracks `X-Gateway-Delivery-Id` in `seenDeliveryIds` to prevent duplicate crediting from retried webhook deliveries.

Sources: `apps/coin-wallet-store/src/server.js:33-44`, `apps/coin-wallet-store/src/__tests__/coin-wallet-store.test.js:38-45` [apps/coin-wallet-store/src/server.js:33-44]()

---

## 5. Integration Testing Harness

The demo store test suite (`coin-wallet-store.test.js`) spins up an in-memory SQLite database, starts the payment API engine, boots the demo store server, and exercises end-to-end flows including checkout creation, signed webhook ingestion, and fraudulent signature rejection.

```javascript
describe('Coin Top-Up Wallet Demo Store Integration Tests', () => {
  let apiInstance;
  let storeInstance;
  ...
  test('POST /api/webhook processes signed SUCCESS event and credits wallet coins', async () => { ... });
  test('POST /api/webhook rejects fraudulent signature', async () => { ... });
});
```

Sources: `apps/coin-wallet-store/src/__tests__/coin-wallet-store.test.js:10-51` [apps/coin-wallet-store/src/__tests__/coin-wallet-store.test.js:10-51]()

---

# Page: Control Center and Payment Help

# Control Center and Payment Help

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/control-center/src/__tests__/control-center.test.js](apps/control-center/src/__tests__/control-center.test.js)
- [apps/control-center/src/index.js](apps/control-center/src/index.js)
- [apps/control-center/src/server.js](apps/control-center/src/server.js)
- [apps/payment-help/src/index.js](apps/payment-help/src/index.js)

</details>



## Purpose and Scope

This page documents the architecture and implementation of two auxiliary applications within YOUPI-PG V2: the **Control Center** (a zero-Docker host process supervisor operating on port `8090` with real-time SSE log streaming) and the **Customer Payment Help Portal** (an end-user support portal). 

The Control Center manages local host processes (`payment-api`, `checkout-portal`, `merchant-admin`, `gmail-observer`, `sms-observer`, and `coin-wallet-store`) without containerization dependencies, exposing administrative endpoints protected by constant-time bearer token authentication. The Payment Help Portal provides database-backed customer assistance for resolving pending or failed UPI transactions.

Sources: `apps/control-center/src/index.js:6-31` [], `apps/payment-help/src/index.js:6-28` []

---

## Control Center Bootstrap and Security Model

The Control Center server is initialized via `startControlCenter()` [apps/control-center/src/index.js:6-31](). It reads `CONTROL_CENTER_PORT` (defaulting to `8090`) and binds strictly to the loopback interface (`127.0.0.1` or `YOUPI_BIND_HOST`) [apps/control-center/src/index.js:7-15](). Because the supervisor handles administrative credentials and local process signals, exposure to external network interfaces is restricted.

Every HTTP response emitted by `ControlCenterServer` [apps/control-center/src/server.js:29-60]() is enforced with strict security headers, including `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, and a restrictive `Content-Security-Policy` [apps/control-center/src/server.js:12-17]().

```mermaid
graph TD
    Client["HTTP Client"] -->|"Request URL"| Server["ControlCenterServer.createServer"]
    Server -->|"Method == OPTIONS"| CORS["Return CORS Headers 204"]
    Server -->|"Pathname == /health"| Health["Return UP Status 200"]
    Server -->|"Path in PUBLIC_PATHS"| Public["Serve Dashboard HTML / Assets"]
    Server -->|"Path is Protected"| AuthCheck["hasAdminToken(req)"]
    AuthCheck -->|"Invalid Token"| Deny["Return 401 Unauthorized"]
    AuthCheck -->|"Valid Bearer Token"| RouteAPI["Execute Process API Handler"]

    sub: "Code Entities"
    Server -.->|"Class"| CCS[ControlCenterServer]
    AuthCheck -.->|"Function"| HAT[hasAdminToken]
    RouteAPI -.->|"Class"| PM[ProcessManager]
```
*Figure 1: Control Center Routing and Authentication Gate.*

Sources: `apps/control-center/src/index.js:6-31` [], `apps/control-center/src/server.js:12-27` []

---

## Process Supervisor and Management API

The `ControlCenterServer` delegates process orchestration to the `ProcessManager` class [apps/control-center/src/server.js:29-34](). The supervisor tracks six modular host services [apps/control-center/src/__tests__/control-center.test.js:86-104]():

1. `payment-api`
2. `checkout-portal`
3. `merchant-admin`
4. `gmail-observer`
5. `sms-observer`
6. `coin-wallet-store`

### REST Endpoints

* `GET /api/services`: Enumerates all managed host services, returning their current status and configured ports [apps/control-center/src/server.js:93-101][] [apps/control-center/src/__tests__/control-center.test.js:86-104]().
* `POST /api/services/start-all`: Triggers asynchronous startup for all registered subprocesses [apps/control-center/src/server.js:103-109]().
* `POST /api/services/stop-all`: Terminates all child subprocesses. A critical invariant enforced by test suites guarantees that invoking `stop-all` strictly stops child processes and **never** terminates the Control Center supervisor itself [apps/control-center/src/__tests__/control-center.test.js:113-122]().
* `POST /api/services/:id/start`, `POST /api/services/:id/stop`, `POST /api/services/:id/restart`: Granular service lifecycle controllers [apps/control-center/src/server.js:119-162]().

```mermaid
graph TD
    Client["Admin Client"] -->|"POST /api/services/stop-all"| Server["ControlCenterServer"]
    Server -->|"Awaits"| PM["ProcessManager.stopAll"]
    PM -->|"Kill Subprocesses"| Sub["Child Services Stopped"]
    Server -->|"Keeps Alive"| CC["Control Center Portal Active"]
    CC -->|"GET /health"| OK["Status 200 UP"]

    sub: "Code Entities"
    Server -.->|"Class"| CCS[ControlCenterServer]
    PM -.->|"Class"| PMGR[ProcessManager]
```
*Figure 2: Process Stop-All Invariant Control Flow.*

Sources: `apps/control-center/src/server.js:61-169` [], `apps/control-center/src/__tests__/control-center.test.js:86-123` []

---

## Real-Time Log Streaming via SSE

The Control Center aggregates stdout and stderr streams from all child processes into an in-memory buffer and streams them to connected browser clients using Server-Sent Events (SSE).

When the `ProcessManager` emits `log` or `status_change` events, `ControlCenterServer` captures them and broadcasts payload objects to all active SSE client connections stored in `this.sseClients` [apps/control-center/src/server.js:37-60]().

* `GET /api/logs/stream`: Upgrades the HTTP connection to a text/event-stream, maintaining a keep-alive channel for real-time terminal output [apps/control-center/src/server.js:164-169]().

Sources: `apps/control-center/src/server.js:37-60` []

---

## Customer Payment Help Portal

The customer payment help portal provides a web interface where end-users can query the status of UPI payment sessions, verify transaction identifiers (`UTR`), and request support or refunds.

The server is initialized via `startHelpServer()` [apps/payment-help/src/index.js:6-28]():
* Reads `HELP_PORTAL_PORT` (defaulting to `3000`) [apps/payment-help/src/index.js:7]().
* Obtains a database handle via `getDatabase()` and executes schema migrations via `runMigrations(db)` [apps/payment-help/src/index.js:8-9]() to ensure repository invariants are met.
* Instantiates `HelpServer` [apps/payment-help/src/index.js:11]() and binds to the configured host interface [apps/payment-help/src/index.js:14-27]().

Sources: `apps/payment-help/src/index.js:6-28` []

---

# Page: Merchant Integration

# Merchant Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/checkout-portal/src/sdk/youpi-checkout.js](apps/checkout-portal/src/sdk/youpi-checkout.js)
- [apps/checkout-portal/src/sdk/youpi.js](apps/checkout-portal/src/sdk/youpi.js)
- [packages/merchant-sdk/src/__tests__/youpi-universal-integration.test.js](packages/merchant-sdk/src/__tests__/youpi-universal-integration.test.js)
- [packages/merchant-sdk/src/youpi-checkout.js](packages/merchant-sdk/src/youpi-checkout.js)
- [packages/merchant-sdk/src/youpi.js](packages/merchant-sdk/src/youpi.js)

</details>



## Purpose and Scope

The Merchant Integration module provides external stores and applications with the tools required to accept zero-fee UPI payments via YOUPI PG V2. This parent page outlines the high-level architecture of the merchant touchpoints—spanning client-side browser SDKs, server-to-server webhook verification, and flexible selling modes (online vs. offline counter and Cash on Delivery). 

For detailed technical specifications, payload schemas, and implementation recipes, refer to the child pages:
- [youpi.js Universal SDK](#7.1)
- [Webhook Contract and Verification](#7.2)
- [Selling Modes, COD and Counter Payments](#7.3)

---

## High-Level Integration Architecture

Merchants interact with YOUPI PG through three primary layers: the front-end drop-in script (`youpi.js`), backend REST API calls for session creation (`/api/v1/payments`), and asynchronous server notifications (`webhooks`). 

```mermaid
graph TD
    subgraph "Merchant Browser"
        A[MerchantSite] -->|Loads Script| B[YoupiCheckout]
        B -->|Injects Modal| C[IframeModal]
    end

    subgraph "YOUPI PG Backend"
        D[PaymentApiApp] -->|POST /api/v1/payments| E[Database]
    end

    subgraph "Merchant Backend"
        F[WebhookReceiver] -->|HMAC-SHA256 Signature| G[ServerVerifiedOrder]
    end

    C -->|postMessage| B
    D -->|Webhook Dispatch| F

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

*Sources: `packages/merchant-sdk/src/youpi.js:1-188`, `packages/merchant-sdk/src/__tests__/youpi-universal-integration.test.js:1-44`*

---

## 7.1 youpi.js Universal SDK

The Universal SDK (`packages/merchant-sdk/src/youpi.js` and `apps/checkout-portal/src/sdk/youpi.js`) is a zero-dependency browser library distributed to merchants [packages/merchant-sdk/src/youpi.js:2-6](). It supports both declarative button bindings via `[data-youpi-pay]` attributes and programmatic invocation via `Youpi.pay(options)` [packages/merchant-sdk/src/youpi.js:5](). 

When invoked, the SDK injects a responsive iframe modal over the merchant's DOM with background blur and handles event communication via the browser `postMessage` protocol [packages/merchant-sdk/src/youpi.js:6-7](). It normalizes browser payment events (`youpi.payment_success`, `youpi.payment_failed`) while enforcing strict origin validation to prevent cross-frame tampering [packages/merchant-sdk/src/__tests__/youpi-universal-integration.test.js:77-123]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        H[YoupiCheckout] -->|Static Method| I[Youpi.pay]
        I -->|DOM Injection| J[iframeModal]
        J -->|Event Listener| K[_handleMessage]
        K -->|Security Check| L[_isSafeRedirect]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

For details, see [youpi.js Universal SDK](#7.1).

*Sources: `packages/merchant-sdk/src/youpi.js:1-188`, `packages/merchant-sdk/src/__tests__/youpi-universal-integration.test.js:1-125`*

---

## 7.2 Webhook Contract and Verification

While client-side callbacks manage user interface states, authoritative payment confirmation relies entirely on server-to-server webhooks. The gateway dispatches cryptographically signed payloads to the merchant's registered endpoint URL.

Webhooks include special headers such as `X-Gateway-Signature` containing an HMAC-SHA256 hash computed using the merchant's secret key. Merchants must capture the raw request body before JSON parsing to validate the signature securely, ensuring protection against replay attacks and forged state transitions.

For details, see [Webhook Contract and Verification](#7.2).

*Sources: `packages/merchant-sdk/src/youpi.js:9-12`*

---

## 7.3 Selling Modes, COD and Counter Payments

YOUPI PG V2 supports diverse retail environments beyond standard online cart checkouts. Merchants can configure offline store counter modes where physical cash (`CASH_COUNTER`) or card reader (`CARD_COUNTER`) transactions are manually confirmed by cashiers via the admin panel. 

Additionally, Cash on Delivery (COD) workflows allow orders to be placed without immediate digital payment, tracking fulfillment status through the unified database repositories and state machines. White-label branding options allow merchants to customize theme colors, logos, and portal attributes directly through store settings.

For details, see [Selling Modes, COD and Counter Payments](#7.3).

*Sources: `packages/merchant-sdk/src/youpi.js:47-54`*

---

# Page: youpi.js Universal SDK

# youpi.js Universal SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/checkout-portal/src/sdk/youpi-checkout.js](apps/checkout-portal/src/sdk/youpi-checkout.js)
- [apps/checkout-portal/src/sdk/youpi.js](apps/checkout-portal/src/sdk/youpi.js)
- [packages/merchant-sdk/src/__tests__/youpi-universal-integration.test.js](packages/merchant-sdk/src/__tests__/youpi-universal-integration.test.js)
- [packages/merchant-sdk/src/client.js](packages/merchant-sdk/src/client.js)
- [packages/merchant-sdk/src/youpi-checkout.js](packages/merchant-sdk/src/youpi-checkout.js)
- [packages/merchant-sdk/src/youpi.js](packages/merchant-sdk/src/youpi.js)

</details>



## Purpose and Scope

The `youpi.js` Universal SDK (also distributed as `youpi-checkout.js`) is the official client-side integration bundle for the YOUPI payment gateway. It provides zero-JavaScript declarative button configuration via `[data-youpi-pay]` elements and a programmatic JavaScript API (`Youpi.pay({...})`). The SDK manages the responsive iframe checkout modal lifecycle, cross-origin communication using the `postMessage` protocol, normalized browser payment events, and secure client-side redirection. 

*Important Security Note:* Browser events and client-side callbacks handled by this SDK are strictly for user experience (UX) and UI transitions. Authoritative proof of payment must always be validated server-side using HMAC-SHA256 signed webhooks.

Sources: `packages/merchant-sdk/src/youpi.js:1-12`

---

## 1. Script Configuration and Initialization

When loaded in a browser, the SDK script immediately self-executes in a global scope wrapper. It guards against multiple initializations by setting and checking `globalScope.__YOUPI_SDK_INITIALIZED__`. 

The helper function `getScriptConfig()` parses script attributes from the current script tag (`document.currentScript` or matching selectors for `youpi.js` / `youpi-checkout.js`) to extract default merchant credentials, portal URLs, API endpoints, currency, theme colors, and fallback redirect URLs.

Sources: `packages/merchant-sdk/src/youpi.js:14-58`

---

## 2. Declarative Data-Attributes and Programmatic Entry

Merchants can invoke payments via two primary vectors:
1. **Declarative Elements**: Attaching `data-youpi-pay` and associated data attributes (`data-order-id`, `data-amount`, `data-currency`, `data-customer-*`, `data-metadata`) to DOM elements, which are parsed and handled automatically upon click events.
2. **Programmatic API**: Calling `Youpi.pay(options)` (or `YoupiCheckout.pay(options)`), which instantiates a `YoupiCheckout` object, creates a payment session via the backend API if no `checkoutUrl` or `paymentId` is pre-supplied, and opens the checkout modal.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Merchant Button Click or JS API Call"] --> B["Youpi Checkout Initialization"]
    end
    subgraph "Code Entity Space"
        B --> C["YoupiCheckout.pay(options) [packages/merchant-sdk/src/youpi.js:153-188]"]
        C --> D["getScriptConfig() [packages/merchant-sdk/src/youpi.js:28-56]"]
        C --> E["fetch(/api/v1/payments) [packages/merchant-sdk/src/youpi.js:182-188]"]
    end
```

Title: "Youpi.pay Initialization Flow"
Sources: `packages/merchant-sdk/src/youpi.js:28-188`, `packages/merchant-sdk/src/__tests__/youpi-universal-integration.test.js:30-75`

---

## 3. Iframe Modal Injection and DOM Lifecycle

The `YoupiCheckout` class manages the visual presentation of the checkout modal. Upon opening a payment session, it injects a background blur backdrop, a container element, and a responsive `iframe` pointing to the checkout portal (`/checkout/:paymentId`). It registers event listeners for window messages and cleans up DOM elements and listeners when the modal is closed.

Sources: `packages/merchant-sdk/src/youpi.js:95-148`, `packages/merchant-sdk/src/youpi.js:153-168`

---

## 4. postMessage Protocol and Normalized Browser Events

Communication between the host merchant window and the checkout iframe occurs securely via the HTML5 `postMessage` protocol. The SDK binds `_handleMessage()` to listen for incoming events from the iframe.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Checkout Iframe Payment Success"] --> B["Send postMessage to Host Window"]
    end
    subgraph "CodeEntitySpace"
        B --> C["YoupiCheckout._handleMessage() [packages/merchant-sdk/src/youpi.js:147-148]"]
        C --> D["Origin Verification [packages/merchant-sdk/src/__tests__/youpi-universal-integration.test.js:77-115]"]
        D --> E["Trigger Client Handler / onSuccess [packages/merchant-sdk/src/youpi.js:120-125]"]
    end
```

Title: "postMessage Event Handling Architecture"
Sources: `packages/merchant-sdk/src/youpi.js:147-148`, `packages/merchant-sdk/src/__tests__/youpi-universal-integration.test.js:77-115`

---

## 5. Safe Redirects and Client Callbacks

To protect against open redirect vulnerabilities and script injection (e.g. `javascript:` or `data:` URIs), redirect URLs are evaluated by `_isSafeRedirect()`. 

The SDK supports multiple event hooks and handlers configured in options or script attributes:
* `handler(result)` / `onSuccess(result)`
* `onFailed(result)` / `onPaymentFailed(result)`
* `onSuspicious(result)`
* `onExpired(result)`
* `onCancelled(result)`
* `onClose()`

Sources: `packages/merchant-sdk/src/youpi.js:80-132`, `packages/merchant-sdk/src/__tests__/youpi-universal-integration.test.js:116-120`

---

# Page: Webhook Contract and Verification

# Webhook Contract and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [packages/core/src/webhook-engine.js](packages/core/src/webhook-engine.js)

</details>



## Purpose and Scope
This document defines the server-to-server webhook contract and verification mechanics in YOUPI-PG V2. It covers the `WebhookEngine` implementation, outbound header specifications (`X-Gateway-*`), payload schemas, the critical raw-body HMAC-SHA256 signature verification requirement, and the handling of alternative payment methods such as Cash on Delivery (COD) and counter payments.

Sources: `AGENTS.md`, `packages/core/src/webhook-engine.js`

---

## 1. Webhook Engine Architecture and Dispatch Flow

The core webhook dispatch logic is managed by `WebhookEngine` [packages/core/src/webhook-engine.js:5-188] in `packages/core`. When a payment session transitions to a terminal state or triggers a payment event (such as `SUCCESS`, `FAILED`, `EXPIRED`, `CANCELLED`), the engine validates the merchant's configured webhook endpoint against Server-Side Request Forgery (SSRF) using `validateOutboundWebhookUrl` [packages/core/src/webhook-engine.js:33-36]. 

If valid, the engine serializes the payload, signs it via `generateHmac` [packages/core/src/webhook-engine.js:53], attaches standard gateway headers, and dispatches an HTTP `POST` request with a 10-second timeout and manual redirect policies [packages/core/src/webhook-engine.js:70-76]. Delivery attempts and responses are recorded in the `webhook_deliveries` SQLite table [packages/core/src/webhook-engine.js:92-109], and failed deliveries are retried via exponential backoff in `retryPending()` [packages/core/src/webhook-engine.js:123-187].

### Diagram: Webhook Dispatch Pipeline to Code Entities

```mermaid
graph TD
  SessionState["Payment State Change"] -->|Triggers| Dispatch["WebhookEngine.dispatch()"]
  subgraph CodeEntities [packages/core/src/webhook-engine.js]
    Dispatch -->|Finds URL| MerchantRepo["merchantRepo.findById()"]
    Dispatch -->|SSRF Check| ValidateURL["validateOutboundWebhookUrl()"]
    Dispatch -->|Builds Payload| PayloadJSON["JSON.stringify(payloadObj)"]
    PayloadJSON -->|Signs Bytes| SignHmac["generateHmac()"]
    SignHmac -->|HTTP POST| FetchReq["fetch(endpoint, headers, body)"]
  end
  FetchReq -->|Success / Fail| DBRecord["INSERT INTO webhook_deliveries"]

  style Dispatch fill:#none
  style ValidateURL fill:#none
  style SignHmac fill:#none
  style DBRecord fill:#none
```

Sources: `packages/core/src/webhook-engine.js`

---

## 2. Header and Payload Schema

Outbound webhook requests include specialized cryptographic and routing headers prefixed with `X-Gateway-`.

### Outbound Headers
- `Content-Type`: `application/json` [packages/core/src/webhook-engine.js:58]
- `X-Gateway-Event`: Public-facing event type (e.g., `SUCCESS`, `FAILED`, `EXPIRED`, `CANCELLED`) [packages/core/src/webhook-engine.js:59]
- `X-Gateway-Signature`: HMAC-SHA256 signature in the format `sha256=<hex_digest>` [packages/core/src/webhook-engine.js:60]
- `X-Gateway-Delivery-Id`: Unique UUIDv4 identifying the delivery attempt [packages/core/src/webhook-engine.js:54,61]
- `X-Gateway-Timestamp`: Epoch millisecond timestamp of dispatch [packages/core/src/webhook-engine.js:55,62]

### Payload Contract
The JSON body serialized by `WebhookEngine` contains the following fields:

```json
{
  "event": "SUCCESS",
  "paymentId": "c7942127-14e3-469a-9e4a-9359a16f903a",
  "orderId": "ORDER-1001",
  "amount": "499.00",
  "amountPaise": 49900,
  "currency": "INR",
  "method": "UPI",
  "utr": "123456789012",
  "completedAt": "2026-10-07T12:00:00.000Z",
  "metadata": { "sku": "TSHIRT-01" }
}
```

Sources: `AGENTS.md`, `packages/core/src/webhook-engine.js`

---

## 3. Raw-Body HMAC-SHA256 Verification Recipe

To prevent signature mismatch errors, receiving merchant servers must compute the HMAC signature over the **raw, unparsed request body bytes**. Parsing the request body into a JSON object prior to signature calculation alters key ordering, whitespace, and formatting, resulting in a signature mismatch.

### Diagram: Verification Sequence and Code Binding

```mermaid
sequenceDiagram
  participant Gateway as "WebhookEngine"
  participant MerchantServer as "Merchant Webhook Endpoint"
  
  Gateway->>MerchantServer: POST /api/webhook (X-Gateway-Signature, Raw Body)
  Note over MerchantServer: Read raw buffer (e.g. express.raw)
  MerchantServer->>MerchantServer: crypto.createHmac('sha256', secret).update(rawBody)
  MerchantServer->>MerchantServer: crypto.timingSafeEqual(signature, expected)
  alt Signature Valid
    MerchantServer->>MerchantServer: JSON.parse(rawBody) and fulfill order
  else Signature Invalid
    MerchantServer->>Gateway: HTTP 401 Unauthorized
  end
```

### Reference Implementation (Node.js / Express)
```javascript
import crypto from 'node:crypto';

app.post('/api/webhook', express.raw({ type: 'application/json' }), (req, res) => {
  const signature = req.headers['x-gateway-signature'] || '';
  const secret = process.env.YOUPI_WEBHOOK_SECRET;
  const expected = 'sha256=' + crypto.createHmac('sha256', secret).update(req.body).digest('hex');

  if (signature.length !== expected.length ||
      !crypto.timingSafeEqual(Buffer.from(signature), Buffer.from(expected))) {
    return res.status(401).json({ error: 'Invalid webhook signature' });
  }

  const payload = JSON.parse(req.body.toString('utf8'));
  if (payload.event === 'SUCCESS' && payload.method === 'UPI') {
    // Authoritatively mark order as PAID
  }
});
```

Sources: `AGENTS.md`

---

## 4. COD, Counter and Terminal Status Events

The `event: "SUCCESS"` webhook is dispatched not only for verified UPI payments, but also when a customer creates a **Cash on Delivery (COD)** order (`method: "COD"`) or when a merchant till confirms a counter payment (`CASH_COUNTER` or `CARD_COUNTER`).

- **Prepaid (UPI)**: Money has been verified by banking observers. `payload.method` is `"UPI"`.
- **Cash on Delivery (COD)**: No funds have been received yet at checkout time. `payload.method` is `"COD"`. Merchants must inspect `payload.method` to route COD orders into their fulfillment pipeline rather than marking them as instantly paid.
- **Counter Payments**: `CASH_COUNTER` and `CARD_COUNTER` indicate physical till confirmation [AGENTS.md].

Sources: `AGENTS.md`, `packages/core/src/webhook-engine.js`

---

# Page: Selling Modes, COD and Counter Payments

# Selling Modes, COD and Counter Payments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/payment-api/src/__tests__/counter-payments.test.js](apps/payment-api/src/__tests__/counter-payments.test.js)
- [apps/payment-api/src/__tests__/selling-modes-and-cod.test.js](apps/payment-api/src/__tests__/selling-modes-and-cod.test.js)
- [apps/payment-api/src/__tests__/whitelabel-branding.test.js](apps/payment-api/src/__tests__/whitelabel-branding.test.js)

</details>



## Purpose and Scope
This page details the technical implementation of merchant selling modes (`ONLINE` vs `OFFLINE`), counter payment execution (`CASH_COUNTER` and `CARD_COUNTER`), Cash on Delivery (COD) workflows, and white-label branding configurations. It covers route controllers, invariant enforcement, queue decoupling rules, operator confirmation APIs, and frontend branding propagation.

Sources: `apps/payment-api/src/__tests__/counter-payments.test.js`, `apps/payment-api/src/__tests__/selling-modes-and-cod.test.js`, `apps/payment-api/src/__tests__/whitelabel-branding.test.js`

---

## 1. Selling Modes: Online vs. Offline Store Counter

YOUPI PG supports distinct operational contexts via the `SellingMode` configuration domain, dictating which payment methods are active and how checkout flows behave.

### Configuration & Invariants
Merchants configure their selling mode via the admin settings API (`POST /api/v1/admin/merchant-settings`) [apps/payment-api/src/__tests__/selling-modes-and-cod.test.js:78-88](). The gateway enforces strict method invariants based on the active mode:
* **`ONLINE` Mode**: Enables digital UPI flows and optional Cash on Delivery (`COD`). Counter-based methods (`CASH_COUNTER`, `CARD_COUNTER`) are rejected by the method selection router (`POST /api/v1/checkout/:paymentId/select-method`) [apps/payment-api/src/__tests__/selling-modes-and-cod.test.js:114-119]().
* **`OFFLINE` Mode**: Tunes the gateway for counter operations, enabling physical till methods (`CASH_COUNTER`, `CARD_COUNTER`) alongside terminal inputs.

| Selling Mode | Allowed Payment Methods | Queue Slot Allocation | Primary Use Case |
| :--- | :--- | :--- | :--- |
| `ONLINE` | `UPI`, `COD` | Allocates single-slot VPA reservation | E-commerce websites, digital apps |
| `OFFLINE` | `CASH_COUNTER`, `CARD_COUNTER`, `UPI` | Bypasses slot reservation for counter methods | Physical retail stores, restaurants, POS desks |

Sources: `apps/payment-api/src/__tests__/selling-modes-and-cod.test.js`

---

## 2. Counter Payments (`CASH_COUNTER`, `CARD_COUNTER`) and Manual Confirmation

Counter payments allow merchants operating physical tills to record cash or card transactions directly inside the gateway interface while keeping digital observation queues unblocked.

### Queue Independence
Unlike digital UPI sessions that acquire an exclusive VPA slot and can stall subsequent queued customers, counter payment sessions (`PaymentMethod.CASH_COUNTER` and `PaymentMethod.CARD_COUNTER`) do not stall or block the digital UPI FIFO queue slot [apps/payment-api/src/__tests__/counter-payments.test.js:53-82](). 

### Operator Confirmation Pipeline
When a customer selects a counter method or pays at the physical till, the gateway expects a manual desk confirmation by an authorized operator or cashier:
1. **Initiation**: A session is created with `PaymentMethod.CASH_COUNTER` or `PaymentMethod.CARD_COUNTER` via `POST /api/v1/payments` [apps/payment-api/src/__tests__/counter-payments.test.js:55-62, 110-117]().
2. **Confirmation**: The floor operator submits confirmation through `POST /api/v1/admin/counter-confirm`, specifying the `paymentId`, `operatorId`, and payment method [apps/payment-api/src/__tests__/counter-payments.test.js:84-91, 123-130]().
3. **State Transition**: The payment session transitions to `PaymentStatus.SUCCESS` [apps/payment-api/src/__tests__/counter-payments.test.js:95, 133]().
4. **Audit Logging**: An immutable audit log entry is recorded with action `COUNTER_MANUAL_PAYMENT_CONFIRMED`, tracking the actor ID and type (`ADMIN`) [apps/payment-api/src/__tests__/counter-payments.test.js:98-106]().

Sources: `apps/payment-api/src/__tests__/counter-payments.test.js`

---

## 3. Cash on Delivery (COD) Order Handling

For online merchants, Cash on Delivery (`COD`) provides an alternative checkout path that integrates with the gateway's state machine without engaging banking observation meshes.

### COD Pre-Purchase Confirmation & Slot Release
When a customer holding an active digital UPI slot [apps/payment-api/src/__tests__/selling-modes-and-cod.test.js:157-170]() decides to switch to COD, or places a direct COD order:
* **Slot Release**: Selecting COD immediately releases any acquired VPA queue slot, allowing waiting queued sessions (`PaymentStatus.QUEUED`) to promote to `ACTIVE` [apps/payment-api/src/__tests__/selling-modes-and-cod.test.js:186-190]().
* **Confirmation Endpoint**: The checkout route `POST /api/v1/checkout/:paymentId/confirm-cod` finalizes the order state without requiring bank observer ingestion [apps/payment-api/src/__tests__/selling-modes-and-cod.test.js:186-189]().

Sources: `apps/payment-api/src/__tests__/selling-modes-and-cod.test.js`

---

## 4. White-Label Branding and Visual Gateway Customization

The merchant admin settings interface allows complete customization of the customer checkout portal branding to match enterprise visual guidelines.

### Branding Schema & Persistence
Settings are persisted via `POST /api/v1/admin/merchant-settings` [apps/payment-api/src/__tests__/whitelabel-branding.test.js:57-65]() and retrieved via `GET /api/v1/admin/merchant-settings` [apps/payment-api/src/__tests__/whitelabel-branding.test.js:28-29](). The `branding` configuration object supports the following attributes:

```json
{
  "appName": "AuraPay Gateway",
  "primaryColor": "#8b5cf6",
  "headerTheme": "dark",
  "logoUrl": "https://aurapay.io/logo.svg",
  "trustBadgeText": "AuraPay Certified Merchant",
  "hideTrustBadge": false,
  "subbannerText": "⚡ 100% Instant Bank Verification",
  "hideSubbanner": false,
  "hidePoweredBy": true,
  "hideTimeSavingBanner": true,
  "sidebarNotice": "Ultra Fast 256-Bit SSL Payments",
  "footerGuarantee": "100% Buyer Shield Guarantee",
  "counterInstructions": "Proceed to Till #4 for Cash payment.",
  "cardCounterInstructions": "Swipe on AuraPay POS Terminal.",
  "termsUrl": "https://aurapay.io/terms",
  "privacyPolicyUrl": "https://aurapay.io/privacy"
}
```

### Checkout Propagation
When the customer portal fetches the checkout session state via `GET /api/v1/checkout/:paymentId/state`, the API injects the merchant's business name and resolved branding configuration into the response payload [apps/payment-api/src/__tests__/whitelabel-branding.test.js:110-122]().

Sources: `apps/payment-api/src/__tests__/whitelabel-branding.test.js`

---

## 5. Architectural Data Flow & State Transitions

The following diagrams illustrate the control flow for method selection, counter confirmation, and selling mode validations across system modules.

### Method Selection and Counter Confirmation Flow

```mermaid
graph TD
    Client["Client Checkout Portal"] -->| "POST /api/v1/payments" | PaymentRoute["PaymentApiRouter"]
    PaymentRoute -->| "Check SellingMode & codEnabled" | ModeEngine["SellingModeEngine"]
    ModeEngine -->| "Create Session" | DB["DatabaseRepository"]
    
    Client -->| "POST /api/v1/checkout/:id/select-method" | SelectRoute["SelectMethodRoute"]
    SelectRoute -->| "Validate Method Invariant" | ModeEngine
    ModeEngine -->| "Release UPI Slot if COD" | QueueEngine["QueueEngine"]
    
    Operator["Floor Cashier"] -->| "POST /api/v1/admin/counter-confirm" | ConfirmRoute["CounterConfirmRoute"]
    ConfirmRoute -->| "Set SUCCESS & Log Audit" | DB
```

Sources: `apps/payment-api/src/__tests__/counter-payments.test.js`, `apps/payment-api/src/__tests__/selling-modes-and-cod.test.js`

### White-Label State Resolution Architecture

```mermaid
graph TD
    Admin["Merchant Admin SPA"] -->| "POST /api/v1/admin/merchant-settings" | SettingsRoute["MerchantSettingsRouter"]
    SettingsRoute -->| "Persist Branding JSON" | DB["DatabaseRepository"]
    
    CheckoutClient["CheckoutPortalFrontend"] -->| "GET /api/v1/checkout/:id/state" | StateRoute["CheckoutStateRoute"]
    StateRoute -->| "Fetch Session & Merchant" | DB
    StateRoute -->| "Merge Branding Payload" | StateResponse["JSON State Response"]
    StateResponse -->| "Render Custom UI" | CheckoutClient
```

Sources: `apps/payment-api/src/__tests__/whitelabel-branding.test.js`

---

# Page: Shared Utilities and Tooling

# Shared Utilities and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/common/src/index.js](packages/common/src/index.js)

</details>



The shared utilities and tooling layer encompasses the core domain primitives, cryptographic helpers, shared runtime configurations, validation schemas, and operational tooling scripts used across the YouPI-PG monorepo. 

This infrastructure is divided into three primary domains: reusable package primitives (`packages/common`), testing harnesses and validation suites, and deployment/operational scripts (`scripts/`).

For detailed breakdowns of each sub-topic, refer to the child pages:
- [packages/common Primitives](#8.1) — Money minor units, UPI helpers and providers, enums, contracts, crypto, observation schemas, runtime-config, tunnel-command, and secrets.
- [Testing Infrastructure](#8.2) — Test runners, harness utilities, per-app node test suites, and E2E simulation scripts.
- [Deployment and Operations](#8.3) — Production startup validation, Cloudflare tunnel deployment, asset documentation, and troubleshooting runbooks.

---

## 8.1. packages/common Primitives

The `packages/common` package acts as the foundational shared library for both backend services and frontend applications. It exports domain enums, state transition matrices, minor-unit money calculations, cryptographic utility functions, observation schemas, UPI validation helpers, contracts, runtime configuration loaders, secret generators, and tunnel command executors. All core primitives are aggregated and re-exported from the main entry point `[packages/common/src/index.js:1-11]()`.

```mermaid
graph TD
  sub5[""packages/common/src/index.js""] --> enums[""enums.js""]
  sub5 --> money[""money.js""]
  sub5 --> crypto[""crypto.js""]
  sub5 --> observation[""observation.js""]
  sub5 --> upi[""upi.js""]
  sub5 --> contracts[""contracts.js""]
  sub5 --> secrets[""secrets.js""]
  sub5 --> tunnel[""tunnel-command.js""]

  style sub5 fill:none,stroke:#000,stroke-width:2px
```
*Figure 8.1: Core package entry exports linking domain primitives.*

Sources: `[packages/common/src/index.js:1-11]()`

For full implementation details, see [packages/common Primitives](#8.1).

---

## 8.2. Testing Infrastructure

The testing ecosystem provides automated suites, harness setups, and simulation tools to validate payment flows, observation ingestion, and component integrations. Test scripts orchestrate multi-app execution and verify end-to-end transaction integrity without relying on external bank networks.

```mermaid
graph TD
  TestRunner[""scripts/test-all.js""] --> Harness[""test-support.js""]
  Harness --> AppTests[""Per-App Node Test Suites""]
  Harness --> Simulators[""E2E Simulation Scripts""]

  style TestRunner fill:none,stroke:#000,stroke-width:2px
  style Harness fill:none,stroke:#000,stroke-width:2px
```
*Figure 8.2: Testing infrastructure execution hierarchy.*

Sources: `[packages/common/src/index.js:1-11]()`

For full implementation details, see [Testing Infrastructure](#8.2).

---

## 8.3. Deployment and Operations

Deployment and operations tooling includes process supervisors, production startup validation scripts, Cloudflare tunnel orchestrators, and automated log streaming routines. These tools ensure robust self-hosted operation on minimal hardware targets.

```mermaid
graph TD
  Ops[""Deployment and Operations""] --> Startup[""Production Startup Validation""]
  Ops --> Tunnel[""Cloudflare Tunnel Deployment""]
  Ops --> Docs[""Repo Assets and Runbooks""]

  style Ops fill:none,stroke:#000,stroke-width:2px
```
*Figure 8.3: Operational tooling domain.*

Sources: `[packages/common/src/index.js:1-11]()`

For full implementation details, see [Deployment and Operations](#8.3).

---

# Page: packages/common Primitives

# packages/common Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [packages/common/src/__tests__/common.test.js](packages/common/src/__tests__/common.test.js)
- [packages/common/src/index.js](packages/common/src/index.js)
- [packages/common/src/runtime-config.js](packages/common/src/runtime-config.js)
- [packages/common/src/secrets.js](packages/common/src/secrets.js)
- [packages/common/src/tunnel-command.js](packages/common/src/tunnel-command.js)

</details>



The `packages/common` library serves as the foundational shared utilities package for the entire YOUPI-PG monorepo [packages/common/src/index.js:1-11](). It provides cryptographically secure secret management, precise integer-paise financial math, UPI payment URI builders and provider registries, runtime environment and Cloudflare tunnel routing resolution, and data protection contracts used across all backend engines and frontend services.

---

## 1. Money and Currency Primitives (Minor Units)

To eliminate floating-point rounding errors in financial calculations, all monetary values across YOUPI-PG are handled as integer minor units (paise, where ₹1 = 100 paise) represented as JavaScript `BigInt` or safe integers [packages/common/src/__tests__/common.test.js:26-51]().

### Key Functions
* `toPaise(amount)`: Converts rupee strings, numbers, or floats into an integer `BigInt` representing paise. Validates format and rejects zero, negative numbers, or malformed decimals [packages/common/src/__tests__/common.test.js:27-42]().
* `toRupeesString(paise)`: Formats minor-unit paise integers back into standard decimal rupee strings (e.g., `20000n` -> `'200.00'`) [packages/common/src/__tests__/common.test.js:44-50]().
* `formatINR(paise)`: Formats paise into an INR symbol-prefixed display string (e.g., `₹200.00`) [packages/common/src/__tests__/common.test.js:48-49]().

```mermaid
graph TD
    Input["InputCurrencyInput"] --> Check{"Valid Format?"}
    Check -- "Yes" --> Parse["toPaise() BigInt Conversion"]
    Check -- "No" --> Throw["Throw Error: Invalid INR"]
    Parse --> MinorUnits["Integer Paise BigInt"]
    MinorUnits --> Format["toRupeesString() / formatINR()"]
    Format --> Display["Standard Decimal String / ₹ Symbol"]

    subCode1["packages/common/src/index.js:3"]
    subCode2["packages/common/src/__tests__/common.test.js:27-50"]
```
*Sources: [packages/common/src/index.js:3](), [packages/common/src/__tests__/common.test.js:27-50()*

---

## 2. Cryptography, Secret Management, and At-Rest Encryption

Security primitives in `packages/common/src/secrets.js` and `packages/common/src/crypto.js` handle master key resolution, file-backed shared secrets, constant-time comparisons, AES-256-GCM authenticated encryption at rest, and keyed blind indexes [packages/common/src/secrets.js:1-131]().

### Core Secret Management Mechanics
* `resolveSecret(name, envVar)`: Prioritizes explicit environment variables, falling back to reading or atomically generating 32-byte hex secrets stored in `data/.secrets/`, ensuring co-located microservices share identical credentials without manual configuration [packages/common/src/secrets.js:20-41]().
* `safeEqual(a, b)`: Prevents timing attacks during string/token comparison by hashing inputs with SHA-256 before invoking `crypto.timingSafeEqual` [packages/common/src/secrets.js:43-49]().
* `encryptAtRest(plaintext)` / `decryptAtRest(stored)`: Applies AES-256-GCM encryption wrapped in an `enc:v1:` envelope using `getEncryptionMasterKey()`, while transparently passing through legacy plaintext values [packages/common/src/secrets.js:78-108]().
* `blindIndex(value, namespace)`: Produces a keyed HMAC-SHA256 hash used for high-entropy token and device lookups without exposing raw values in database dumps [packages/common/src/secrets.js:115-121]().

```mermaid
graph TD
    Request["RawSecretInput"] --> EnvCheck{"Env Var Present?"}
    EnvCheck -- "Yes" --> ReturnEnv["Return process.env[envVar]"]
    EnvCheck -- "No" --> FileCheck{"data/.secrets file exists?"}
    FileCheck -- "Yes" --> ReadFile["fs.readFileSync()"]
    FileCheck -- "No" --> GenSecret["crypto.randomBytes(32)"]
    GenSecret --> WriteFile["Atomic write with wx flag, mode 0o600"]
    ReadFile --> Cache["In-Memory Map Cache"]
    WriteFile --> Cache
    Cache --> ReturnSecret["Resolved Secret String"]

    subCode1["packages/common/src/secrets.js:20-41"]
```
*Sources: [packages/common/src/secrets.js:20-41](), [packages/common/src/secrets.js:78-108]()*

---

## 3. UPI Utilities and Provider Registry

The UPI helper engine validates Virtual Payment Addresses (VPAs) and constructs canonical Uniform Resource Identifiers (`upi://pay`) and Android intent URIs (`intent://pay`) [packages/common/src/__tests__/common.test.js:93-170]().

### Key Functions
* `isValidVpa(vpa)`: Validates VPA format compliance (e.g., `handle@bank`) [packages/common/src/__tests__/common.test.js:94-100]().
* `buildUpiUri(options)`: Constructs strict canonical `upi://pay` URIs containing only required parameters (`pa`, `pn`, `am`, `tn`), explicitly omitting non-standard or noisy parameters like `cu` and `tr` [packages/common/src/__tests__/common.test.js:102-142]().
* `buildUpiIntentUri(options)`: Wraps the UPI pay URI into an Android intent string targeting specific app package names (e.g., PhonePe, Google Pay) [packages/common/src/__tests__/common.test.js:144-164]().
* `getUpiProviders()`: Registry maintaining configuration for 30 official UPI application providers [packages/common/src/__tests__/common.test.js:166-170]().

```mermaid
graph TD
    UPIParams["UPIParameters (pa, pn, am, tn)"] --> Builder["buildUpiUri()"]
    Builder --> CanonicalCheck{"Strict Canonical Filter"}
    CanonicalCheck --> URI["upi://pay?pa=...&pn=...&am=...&tn=..."]
    URI --> IntentBuilder["buildUpiIntentUri(packageName)"]
    IntentBuilder --> AndroidIntent["intent://pay?...#Intent;scheme=upi;package=...;end"]

    subCode1["packages/common/src/index.js:6-7"]
    subCode2["packages/common/src/__tests__/common.test.js:102-164"]
```
*Sources: [packages/common/src/index.js:6-7](), [packages/common/src/__tests__/common.test.js:102-164]()*

---

## 4. Runtime Configuration and Cloudflare Tunnel Primitives

Runtime configuration (`packages/common/src/runtime-config.js`) defines standard service ports and maps multi-service microservice deployments across localhost and production Cloudflare domains [packages/common/src/runtime-config.js:1-169]().

### Service Ports Matrix
* `CHECKOUT`: `7000` [packages/common/src/runtime-config.js:7]()
* `API`: `6100` [packages/common/src/runtime-config.js:8]()
* `ADMIN`: `6001` [packages/common/src/runtime-config.js:9]()
* `GMAIL`: `6003` [packages/common/src/runtime-config.js:10]()
* `STORE`: `5000` [packages/common/src/runtime-config.js:11]()

### Tunnel Command Execution
The tunnel command utility (`packages/common/src/tunnel-command.js`) parses Cloudflare tunnel tokens pasted by operators, isolating valid token strings and spawning `cloudflared` securely without shell interpretation [packages/common/src/tunnel-command.js:1-59]().

```mermaid
graph TD
    RawInput["Raw Operator Command or Token"] --> Parser["buildCloudflaredInvocation()"]
    Parser --> TokenRegex{"Matches TOKEN_RE?"}
    TokenRegex -- "Yes" --> ExtractToken["Extract tunnel token"]
    TokenRegex -- "No" --> ThrowErr["Throw Error: Invalid Token"]
    ExtractToken --> Spawn["startCloudflaredSafely() (shell: false)"]
    Spawn --> ChildProc["ChildProcess (cloudflared tunnel --token ***)"]

    subCode1["packages/common/src/tunnel-command.js:13-59"]
    subCode2["packages/common/src/runtime-config.js:6-12"]
```
*Sources: [packages/common/src/tunnel-command.js:13-59](), [packages/common/src/runtime-config.js:6-12]()*

---

## 5. Contracts, Observation Schemas, and State Transitions

`packages/common` exports validation contracts and observation payload schemas that standardize event structures across the tri-channel observation mesh (SMS, Gmail, and Android app) [packages/common/src/index.js:1-11]().

### Observation Schema and Contracts
* Observation payloads require cryptographic signing, timestamp drift validation, and device fingerprint binding [packages/common/src/__tests__/common.test.js:22]().
* State machine transitions standardize session progression from initialization through queue slot allocation, verification, and webhook settlement [packages/common/src/index.js:1-2]().

```mermaid
graph TD
    ObserverApp["Tri-Channel Observer (SMS / Gmail / Android)"] --> Payload["Observation Payload"]
    Payload --> CommonSDK["packages/common Contracts & Crypto"]
    CommonSDK --> Validate["Timestamp Drift & HMAC Verification"]
    Validate --> Ingestion["Ingestion Pipeline (packages/core)"]

    subCode1["packages/common/src/index.js:1-12"]
    subCode2["packages/common/src/__tests__/common.test.js:22"]
```
*Sources: [packages/common/src/index.js:1-11](), [packages/common/src/__tests__/common.test.js:22]()*

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/capture-all-assets.cjs](scripts/capture-all-assets.cjs)
- [scripts/test-all.js](scripts/test-all.js)
- [scripts/test-single-user-and-pc-menu.cjs](scripts/test-single-user-and-pc-menu.cjs)
- [scripts/test-support.js](scripts/test-support.js)

</details>



The testing infrastructure provides robust execution pipelines for unit, integration, concurrency chaos, and browser end-to-end (E2E) verification across all packages, applications, and scripts within the YouPI-PG codebase.

---

## 1. Full Regression Runner (`scripts/test-all.js`)

The primary entry point for running the entire test suite is `scripts/test-all.js` [scripts/test-all.js:1-78](). It sequentially executes curated Node.js test files using the built-in Node test runner (`node --test`) via `spawnSync` [scripts/test-all.js:50-58]().

The runner configures standard execution environments, enforcing `YOUPI_MODE=localhost` and `NODE_ENV=test` [scripts/test-all.js:54-56](), captures execution durations per test file [scripts/test-all.js:60](), and aggregates results to cleanly exit with status `0` upon full success or fail fast upon encountering any non-zero exit code [scripts/test-all.js:62-71]().

### Curated Test Suite Layout
The test inventory covers every layer of the monorepo:
* **Packages**: Common primitives, database schema/migrations, core verification/queues, and merchant SDKs [scripts/test-all.js:4-12]().
* **Apps**: Checkout portal, coin wallet store, merchant admin, payment help, observers (Gmail, SMS, Android), control center, and payment API domain suites [scripts/test-all.js:13-33]().
* **Scripts / Chaos**: Concurrency chaos and production infrastructure verification scripts [scripts/test-all.js:34-35]().

```mermaid
graph TD
    sub5[""scripts/test-all.js""] -->|"spawnSync --test"| sub1[""packages/* (common, db, core, merchant-sdk)""]
    sub5 -->|"spawnSync --test"| sub2[""apps/* (payment-api, checkout-portal, admin, observers)""]
    sub5 -->|"spawnSync --test"| sub3[""scripts/chaos-concurrency.test.js""]
    sub5 -->|"spawnSync --test"| sub4[""scripts/production-infrastructure.test.js""]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [scripts/test-all.js:1-78]()*

---

## 2. Shared Test Support Harness (`scripts/test-support.js`)

In-process test servers and integration suites rely on `scripts/test-support.js` to establish deterministic credentials and environment hooks [scripts/test-support.js:1-39](). Importing this module sets required environment variables lazily read by service bootstraps [scripts/test-support.js:2-13]():

* `ADMIN_API_TOKEN` and `OBSERVER_API_TOKEN` are populated with deterministic test tokens [scripts/test-support.js:5-9]().
* `YOUPI_EXPOSE_DEV_OTP` is enabled to allow test suites to inspect OTP codes directly from API responses rather than relying on live WhatsApp connections [scripts/test-support.js:10-11]().
* `YOUPI_ALLOW_PRIVATE_WEBHOOKS` is enabled to bypass SSRF safety guards when testing local loopback webhook receivers [scripts/test-support.js:12-13]().

### Key Utility Functions
* `authHeaders(extra)`: Generates an authorization header containing `TEST_ADMIN_TOKEN` [scripts/test-support.js:15-18]().
* `authFetch(url, init)`: Wraps native `fetch()` to automatically attach admin bearer tokens to guarded routes [scripts/test-support.js:20-23]().
* `authHeadersFor(path, extra)`: Conditionally applies admin bearer headers based on regex matching against guarded API namespaces (`/api/v1/admin/`, `/api/v1/pollers/`, `/simulate-observation`) [scripts/test-support.js:25-30]().
* `merchantHeaders(webhookSecret, extra)`: Supplies merchant-scoped headers (`X-Merchant-Key`) to validate access to private session fields and internal states [scripts/test-support.js:32-39]().

```mermaid
graph TD
    sub0[""Test Suite / In-Process Server""] -->|"import"| sub1[""scripts/test-support.js""]
    sub1 -->|"Sets Env Vars"| sub2[""process.env.ADMIN_API_TOKEN & YOUPI_EXPOSE_DEV_OTP""]
    sub1 -->|"Provides Helpers"| sub3[""authHeaders() / authFetch() / merchantHeaders()""]
    sub3 -->|"Guarded Routes Check"| sub4[""/api/v1/admin/ & /simulate-observation""]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [scripts/test-support.js:1-39]()*

---

## 3. E2E Browser Automation and CDP Simulation Scripts

Beyond Node's built-in test runner, the repository includes Chrome DevTools Protocol (CDP) automation scripts in `scripts/` to simulate user interactions, verify UI rendering, and capture authentic gateway assets [scripts/capture-all-assets.cjs:1-192](), [scripts/test-single-user-and-pc-menu.cjs:1-160]().

### Asset Capture Engine (`scripts/capture-all-assets.cjs`)
`scripts/capture-all-assets.cjs` spawns headless Microsoft Edge instances with dedicated temporary user data directories and remote debugging ports [scripts/capture-all-assets.cjs:13-24](). It connects via WebSockets to the CDP debugger URL [scripts/capture-all-assets.cjs:27-47](), overrides device metrics [scripts/capture-all-assets.cjs:65-70](), evaluates runtime preparation scripts (such as injecting mock customer sessions or altering gateway modes) [scripts/capture-all-assets.cjs:74-79](), and captures high-fidelity PNG screenshots for checkout portals and admin dashboards [scripts/capture-all-assets.cjs:81-86]().

### Single-User and PC Menu Test Suite (`scripts/test-single-user-and-pc-menu.cjs`)
`scripts/test-single-user-and-pc-menu.cjs` executes automated browser assertions against live frontend components [scripts/test-single-user-and-pc-menu.cjs:1-160](). It exercises:
1. Saved account UI rendering under single-account states [scripts/test-single-user-and-pc-menu.cjs:69-95]().
2. Preserved 1-week identity auto-login across sessions [scripts/test-single-user-and-pc-menu.cjs:97-130]().
3. PC three-dot button popover menu interaction and customer name validation [scripts/test-single-user-and-pc-menu.cjs:132-150]().

```mermaid
graph TD
    sub0[""scripts/capture-all-assets.cjs""] -->|"Spawns headless Edge"| sub1[""msedge.exe --remote-debugging-port""]
    sub1 -->|"Fetches JSON list"| sub2[""WebSocket Debugger URL""]
    sub2 -->|"CDP Commands"| sub3[""Emulation.setDeviceMetricsOverride""]
    sub3 -->|"CDP Runtime"| sub4[""Runtime.evaluate (mock state)""]
    sub4 -->|"CDP Page"| sub5[""Page.captureScreenshot""]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [scripts/capture-all-assets.cjs:1-192](), [scripts/test-single-user-and-pc-menu.cjs:1-160]()*

---

# Page: Deployment and Operations

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [README.md](README.md)
- [apps/payment-api/src/services/tunnel-manager.js](apps/payment-api/src/services/tunnel-manager.js)
- [assets/Desktop.mp4](assets/Desktop.mp4)
- [assets/Mobile.mp4](assets/Mobile.mp4)
- [assets/desktop-demo.gif](assets/desktop-demo.gif)
- [assets/mobile-demo.gif](assets/mobile-demo.gif)
- [scripts/dev.js](scripts/dev.js)
- [scripts/start.js](scripts/start.js)

</details>



## Purpose and Scope
This page details the deployment, runtime configuration, process supervision, and operational lifecycle management for YOUPI PG V2. It covers production startup validation [scripts/start.js:1-119](), local development bootstrapping [scripts/dev.js:1-72](), background Cloudflare tunnel management via `TunnelManager` [apps/payment-api/src/services/tunnel-manager.js:1-130](), and operational runbooks for reliable gateway execution.

---

## 1. Production Startup Validation & Runtime Configuration

The production startup sequence is enforced by `scripts/start.js`. Unlike development mode, production execution strictly requires an explicit domain configuration and prohibits silent fallbacks to `localhost`.

### Production Lifecycle Steps
1. **Environment Enforcement**: Sets `process.env.YOUPI_MODE = 'production'` and `process.env.NODE_ENV = 'production'` [scripts/start.js:15-16](). Loads environment variables from the root `.env` file if present via `process.loadEnvFile()` [scripts/start.js:19-24]().
2. **Database Migration & Seeding**: Invokes `runMigrations()` from `packages/db` to guarantee schema integrity and load persisted configuration [scripts/start.js:31-33]().
3. **Configuration Validation**: Extracts the Cloudflare domain and deployment prefix from merchant branding settings or environment variables (`CLOUDFLARE_DOMAIN`, `DEPLOYMENT_PREFIX`) [scripts/start.js:37-38](). If no domain is specified, execution aborts with a configuration error code `1` rather than falling back to local defaults [scripts/start.js:40-52]().
4. **Runtime URL Resolution**: Calls `resolveRuntimeUrls()` to construct authoritative public endpoints [scripts/start.js:54-60]().
5. **Process Supervisor Launch**: Starts the Control Center on port `8090` via `startControlCenter(8090)` and invokes `cc.processManager.startAll()` to spin up modular gateway services [scripts/start.js:78-82]().

```mermaid
graph TD
    A["Start production scripts/start.js"] --> B["runMigrations() packages/db"]
    B --> C{"Validate Cloudflare Domain"}
    C -- "Missing" --> D["Log Configuration Error & Exit(1)"]
    C -- "Present" --> E["resolveRuntimeUrls()"]
    E --> F["startControlCenter(8090)"]
    F --> G["cc.processManager.startAll()"]
    G --> H["🟢 Production Gateway Online"]

    sub5["Code Entities"]
    style sub5 fill:none,stroke:none
    classDef fileClass fill:#f9f,stroke:#333,stroke-width:1px;
    class A,B,E,F,G fileClass;
```
*Sources: `scripts/start.js:1-120`, `packages/db/src/migrate.js:1-1`*

---

## 2. Local Development Startup & Control Center

Development mode is orchestrated by `scripts/dev.js`, designed for low-friction local iteration, hot-reloading, and sandbox testing.

### Development Bootstrap Sequence
* **Mode Initialization**: Sets `YOUPI_MODE = 'localhost'` and `NODE_ENV = 'development'` if not already defined [scripts/dev.js:6-7]().
* **Database Preparation**: Executes `runMigrations()` to ensure the SQLite schema and default merchant profiles are provisioned [scripts/dev.js:15-16]().
* **Tunnel Initialization**: Checks for user-configured Cloudflare tunnel commands in environment variables or merchant branding (`CLOUDFLARE_TUNNEL_COMMAND`), launching `startCloudflaredSafely()` if configured [scripts/dev.js:20-29]().
* **Process Manager**: Boots the Control Center supervisor on port `8090` and activates all background gateway services [scripts/dev.js:32-38]().

```mermaid
graph TD
    A["Start development scripts/dev.js"] --> B["runMigrations()"]
    B --> C["Check CLOUDFLARE_TUNNEL_COMMAND"]
    C -- "Configured" --> D["startCloudflaredSafely()"]
    C -- "Not Configured" --> E["startControlCenter(8090)"]
    D --> E
    E --> F["cc.processManager.startAll()"]
    F --> G["🟢 Local Services Operational"]
```
*Sources: `scripts/dev.js:1-72`*

---

## 3. Cloudflare Tunnel Lifecycle Management (`TunnelManager`)

The `TunnelManager` class in `apps/payment-api/src/services/tunnel-manager.js` extends `EventEmitter` and manages background execution of `cloudflared` processes with real-time log capturing and streaming [apps/payment-api/src/services/tunnel-manager.js:9-19]().

### Key Methods and Properties
* `start(rawCommand)`: Sanitizes and parses the raw command string using `buildCloudflaredInvocation()`, spawns the child process with piped stdout/stderr, and tracks process metrics (`pid`, `startedAt`, `status`) [apps/payment-api/src/services/tunnel-manager.js:44-102]().
* `stop()`: Terminates the active tunnel process cleanly using `SIGTERM` on POSIX platforms or `taskkill /f /t` on Windows [apps/payment-api/src/services/tunnel-manager.js:104-126]().
* `appendLog(line)`: Maintains a bounded circular log buffer (maximum 200 entries) and emits live `log` events for UI consumption [apps/payment-api/src/services/tunnel-manager.js:21-31]().
* `globalTunnelManager`: A global singleton instance exported for application-wide tunnel supervision [apps/payment-api/src/services/tunnel-manager.js:130]().

```mermaid
classDiagram
    class TunnelManager {
        +string status
        +string command
        +number pid
        +string startedAt
        +array logs
        +appendLog(line)
        +getStatus()
        +start(rawCommand)
        +stop()
    }
    class globalTunnelManager {
        <<singleton>>
    }
    TunnelManager <|-- globalTunnelManager : "instantiates"
```
*Sources: `apps/payment-api/src/services/tunnel-manager.js:1-131`*

---

## 4. Troubleshooting Runbooks & Operations

### Production Startup Errors
* **Symptom**: `[CONFIGURATION ERROR] PRODUCTION STARTUP FAILED: Cloudflare Domain is required when running in PRODUCTION mode.` [scripts/start.js:40-52]()
* **Cause**: Running `npm start` without setting `CLOUDFLARE_DOMAIN` in the environment or configuring the domain inside the Merchant Admin panel.
* **Resolution**: Set `CLOUDFLARE_DOMAIN=yourdomain.com` in the root `.env` file or provide the domain via the admin settings before starting the production gateway.

### Graceful Shutdown Handling
Both `scripts/dev.js` and `scripts/start.js` register signal listeners for `SIGINT` and `SIGTERM` [scripts/dev.js:70-71](), [scripts/start.js:118-119](). Upon receiving a shutdown signal:
1. Active background Cloudflare tunnel child processes are terminated across platforms (`taskkill` on Windows, `SIGTERM` on Unix) [scripts/dev.js:55-64](), [scripts/start.js:103-111]().
2. The Control Center supervisor closes all active server sockets and worker processes via `cc.close()` [scripts/dev.js:65](), [scripts/start.js:113]().
3. The Node process exits cleanly with status code `0` [scripts/dev.js:67](), [scripts/start.js:115]().

*Sources: `scripts/dev.js:52-72`, `scripts/start.js:101-120`, `apps/payment-api/src/services/tunnel-manager.js:104-127`*

---

# Page: Glossary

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