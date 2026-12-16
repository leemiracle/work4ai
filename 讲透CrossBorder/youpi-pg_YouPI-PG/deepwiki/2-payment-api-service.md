<!-- source: DeepWiki mcp.deepwiki.com · repo youpi-pg/YouPI-PG · page 2 Payment API Service · fetched 2026-11-17 -->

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

