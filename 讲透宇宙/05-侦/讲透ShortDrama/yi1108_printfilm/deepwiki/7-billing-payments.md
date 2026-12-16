<!-- source: DeepWiki mcp.deepwiki.com · repo yi1108/printfilm · page 7 Billing & Payments · fetched 2026-11-12 -->

# Billing & Payments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- admin/src/lib/tokenfreeRecommendedModels.ts
- backend/app/services/billing/pricing.py
- backend/app/services/tokenfree_pricing.py
- backend/tests/test_tokenfree_pricing.py
- docs/BILLING.md

</details>



The **Billing & Payments** subsystem provides a transparent, zero-markup financial ledger and metering platform for PRINTFILM. It tracks AI model consumption across upstream gateways (such as TokenFree and Kie), manages user balances in renminbi cents (`fen`), pre-authorizes task costs, and processes top-up orders via the ePay integration. 

This page serves as the parent overview for billing operations. For granular implementation details, refer to the child pages:
- **Pricing & Cost Resolution** ([Pricing & Cost Resolution](#7.1))
- **Estimates, Freeze & Settlement** ([Estimates, Freeze & Settlement](#7.2))
- **Payments & Orders (ePay)** ([Payments & Orders (ePay)](#7.3))

---

## 1. Zero-Markup Billing Model & Core Architecture

PRINTFILM operates on a strict zero-markup pricing structure where user charges mirror exact upstream vendor costs without artificial inflation (`charge_fen = cost_fen`) [docs/BILLING.md:1-17](). All internal financial tracking and wallet balances are denominated in **cents (`fen`)** [docs/BILLING.md:1-7](). Every AI invocation—whether chat, image generation, video synthesis, or text-to-speech—is tied to a lightweight `TaskRun` entity to guarantee auditable usage lines (`usage_events`) and transactional wallet mutations (`wallet_ledger`) [docs/BILLING.md:1-9,89]().

### Diagram: TaskRun Billing Architecture
```mermaid
graph TD
    subgraph "Execution Layer"
        A["TaskRun Executor"] -->| "freeze_for_task()" | B["Billing Service"]
        A -->| "record_line()" | C["Usage Events Table"]
        A -->| "settle_task()" | B
    end
    subgraph "Persistence Layer"
        B -->| "Mutate Balance" | D["Wallet Ledger"]
        C -->| "Log Metrics" | E["usage_events"]
    end
```
**Sources:** `docs/BILLING.md:52-89`, `backend/app/services/billing/pricing.py:1-65`

---

## 7.1 Pricing & Cost Resolution

The pricing and cost resolution module synchronizes official upstream rates from TokenFree (`/api/pricing`), parses New API quota consumption, resolves Kie credit multipliers, and computes exact per-capability charges for text, image, video, and audio operations [docs/BILLING.md:35-46](). It maintains fallback token unit pricing and recommended model catalogs [backend/app/services/tokenfree_pricing.py:70-148, backend/app/services/billing/pricing.py:23-48]().

For deep technical details on rate synchronization, quota conversion formulas, and model capability routing, see [Pricing & Cost Resolution](#7.1).

**Sources:** `docs/BILLING.md:35-46`, `backend/app/services/tokenfree_pricing.py:70-148`, `backend/app/services/billing/pricing.py:23-48`

---

## 7.2 Estimates, Freeze & Settlement

Task execution follows a pre-authorization lifecycle managed by the runtime platform. Before a pipeline or asynchronous task executes, `freeze_for_task()` reserves estimated funds in the user's wallet [docs/BILLING.md:52-66](). During execution, usage lines are appended via `record_line()`, and upon task completion, `settle_task()` deducts actual costs, releases unused frozen capital, and logs audit entries in `wallet_ledger` [docs/BILLING.md:52-89](). Ephemeral operations (`run_billed_ephemeral`) handle synchronous chat, tool calls, and lightweight asset seeding [docs/BILLING.md:97-101]().

For detailed workflows on pre-authorization estimates, multi-phase pipelines, wallet freezes, and ephemeral task handling, see [Estimates, Freeze & Settlement](#7.2).

**Sources:** `docs/BILLING.md:52-133`, `admin/src/lib/tokenfreeRecommendedModels.ts:1-35`

---

## 7.3 Payments & Orders (ePay)

Top-ups and user balance replenishment are handled via the ePay integration (`pay.gitcc.com`), supporting payment methods such as Alipay and WeChat Pay [docs/BILLING.md:1-8](). The billing API exposes SKUs, generates QR payload requests via MD5-signed POST calls to `/mapi.php`, and processes asynchronous webhook notifications with idempotent order recording (`/api/billing/epay/notify`) [docs/BILLING.md:142-158]().

For complete details regarding SKU definitions, order expiration timers, QR code payloads, frontend `PaymentModal` states, and notification verification, see [Payments & Orders (ePay)](#7.3).

**Sources:** `docs/BILLING.md:1-8, 134-158`, `backend/app/services/billing/pricing.py:10-17`

---

