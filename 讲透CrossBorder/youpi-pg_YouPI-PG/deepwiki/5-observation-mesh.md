<!-- source: DeepWiki mcp.deepwiki.com · repo youpi-pg/YouPI-PG · page 5 Observation Mesh · fetched 2026-11-17 -->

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

