<!-- source: DeepWiki mcp.deepwiki.com · repo youpi-pg/YouPI-PG · page 1 Overview · fetched 2026-11-17 -->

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

