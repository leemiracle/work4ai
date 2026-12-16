<!-- source: DeepWiki mcp.deepwiki.com · repo youpi-pg/YouPI-PG · page 3 Core Domain Engines (packages/core) · fetched 2026-11-17 -->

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

