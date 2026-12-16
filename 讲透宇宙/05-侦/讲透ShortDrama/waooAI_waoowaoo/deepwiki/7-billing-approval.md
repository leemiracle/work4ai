<!-- source: DeepWiki mcp.deepwiki.com · repo waooAI/waoowaoo · page 7 Billing & Approval · fetched 2026-11-12 -->

# Billing & Approval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/billing-approval.md

</details>



This page provides a high-level overview of the billing and approval mechanisms within the waoowaoo platform. It covers how operations are quoted, approved, and how credits are deducted from user balances, including subscription models. The system is designed to ensure financial consistency and prevent overspending by requiring explicit approval for billable actions and managing a robust credit ledger.

## Purpose and Scope

All chargeable operations first generate an immutable `PlanSnapshot` and a quote. Users then approve these plans or authorize budgets, leading to the creation of a `Task` and subsequent credit deduction [docs/architecture/modules/billing-approval.md:7-9](). The system ensures that pricing, balance, freezing, and retry semantics are centrally managed, preventing inconsistencies across different channels like Web, MCP, and CLI.

This page serves as a parent page, introducing the core concepts. For in-depth technical details, refer to the child pages:
- [Credits, Cost & Ledger](#7.1)
- [Operation Approval & Plan Grants](#7.2)

## Core Principles and Invariants

The billing and approval system adheres to several key invariants to maintain integrity and accuracy:

*   **Single Source of Truth for Pricing (BA-01)**: There is only one representation of pricing. The pricing catalog, model parameters, and input quantities are calculated by the billing policy. UI, MCP schema, and clients must not estimate prices independently [docs/architecture/modules/billing-approval.md:16-19]().
*   **Cost and Retail Linked (BA-01A)**: Each cataloged capability item declares both vendor cost and user retail price. Retail prices must align with costs in terms of mode, unit, and tier order [docs/architecture/modules/billing-approval.md:20-26]().
*   **Plan Precedes Side Effects (BA-02)**: Permissions, models, parameters, resource references, server-side placement, output quantities, path syntax, and existing tree conflicts are validated *before* payment. `PlanSnapshot` creation must precede any provider submission or resource creation [docs/architecture/modules/billing-approval.md:33-36]().
*   **Frozen Input (BA-03)**: The `Snapshot` freezes the actual resource ID, content version, path, operation revision, model parameters, server-derived placement, and quote. Execution uses this exact `Snapshot` [docs/architecture/modules/billing-approval.md:38-39]().
*   **Precise Authorization (BA-05)**: A `Grant` authorizes only a specific `Snapshot`, or a budget with explicit amount, scope, and duration [docs/architecture/modules/billing-approval.md:42-43]().
*   **Idempotent Submission (BA-06)**: Repeated requests with the same identity, `Snapshot`, and execution identity return the same `Task` or batch. Different inputs or contract versions result in a typed conflict, preventing re-billing [docs/architecture/modules/billing-approval.md:45-47]().
*   **Single Ledger (BA-07)**: The `Billing ledger` is the sole writer for freezing, deduction, refunds, and display. `Task`, Provider callbacks, UI, and Agent cannot directly modify balances [docs/architecture/modules/billing-approval.md:49-50]().
*   **LLM Post-Payment, Real-time Settlement (BA-17)**: LLM model prices are determined *after* execution. Each completed Provider generation or search request has an independent idempotent identity and settles in real-time, writing precise user retail prices and deducting integer balance [docs/architecture/modules/billing-approval.md:62-67]().

## Billing Lifecycle Overview

The billing process involves several stages, from quoting an operation to deducting credits and managing subscriptions.

### Billing & Approval Flow

```mermaid
graph TD
    UserRequest[("User Initiates Operation")] --> OperationPlanning[("Operation Planning (src/lib/operations/planning.ts)")]
    OperationPlanning --> PlanSnapshot[("Create PlanSnapshot (operation-plan-snapshot.ts)")]
    PlanSnapshot --> QuoteGeneration[("Generate Quote (src/lib/ai-registry/pricing-*.ts)")]
    QuoteGeneration --> UserApproval[("User Approval (approval routes)")]
    UserApproval -- "Approved" --> GrantCreation[("Create Approval Grant")]
    GrantCreation --> TaskSubmission[("Submit Task (approved-plan-submitter.ts)")]
    TaskSubmission --> CreditFreeze[("Freeze Credits (src/lib/billing/**)")]
    CreditFreeze --> TaskExecution[("Execute Task")]
    TaskExecution -- "LLM Call" --> LLMRealtimeSettlement[("LLM Real-time Settlement (ee/src/billing/llm-realtime-settlement.ts)")]
    TaskExecution -- "Other Billable" --> CreditDeduction[("Deduct Credits (src/lib/billing/**)")]
    CreditDeduction --> BalanceUpdate[("Update User Balance")]
    TaskExecution -- "Failed/Cancelled" --> CreditRollback[("Rollback Credits (src/lib/billing/**)")]

    style UserRequest fill:#fff,stroke:#333,stroke-width:2px
    style OperationPlanning fill:#fff,stroke:#333,stroke-width:2px
    style PlanSnapshot fill:#fff,stroke:#333,stroke-width:2px
    style QuoteGeneration fill:#fff,stroke:#333,stroke-width:2px
    style UserApproval fill:#fff,stroke:#333,stroke-width:2px
    style GrantCreation fill:#fff,stroke:#333,stroke-width:2px
    style TaskSubmission fill:#fff,stroke:#333,stroke-width:2px
    style CreditFreeze fill:#fff,stroke:#333,stroke-width:2px
    style TaskExecution fill:#fff,stroke:#333,stroke-width:2px
    style LLMRealtimeSettlement fill:#fff,stroke:#333,stroke-width:2px
    style CreditDeduction fill:#fff,stroke:#333,stroke-width:2px
    style BalanceUpdate fill:#fff,stroke:#333,stroke-width:2px
    style CreditRollback fill:#fff,stroke:#333,stroke-width:2px
```
**Sources:** [docs/architecture/modules/billing-approval.md:7-9](), [docs/architecture/modules/billing-approval.md:81-86]()

### Credit Management and Subscriptions

The system manages user balances across two distinct pools: a subscription pool and a top-up pool. The subscription pool is spent first, is issued periodically, and expires at the end of its cycle. The top-up pool is permanent [docs/architecture/modules/billing-approval.md:55-57](). Freezes record the contribution from each pool, and settlements/rollbacks return funds to their original source. Expired subscription credits are voided upon release [docs/architecture/modules/billing-approval.md:57-59]().

Each subscription issuance is an idempotent write identified by `(payment term, period)` [docs/architecture/modules/billing-approval.md:60-61](). New purchases or upgrades create new term identities.

For a detailed explanation of integer credit units, freeze/confirm/rollback mechanisms, and subscription credit pools, see [Credits, Cost & Ledger](#7.1).

## Operation Approval and Plan Grants

Before any significant, billable operation can proceed, it often requires explicit user approval. This is managed through `Approval Grants`.

### Approval Process

The approval process ensures that users are aware of the cost and impact of an operation before it is executed. This involves:
*   **Plan Snapshot**: An immutable snapshot of the operation's parameters and estimated cost is created [docs/architecture/modules/billing-approval.md:38-39]().
*   **Approval Grant**: Users grant approval for a specific `PlanSnapshot` [docs/architecture/modules/billing-approval.md:42-43](). This grant is then used by the `approved-plan-submitter` to create the actual `Task` [docs/architecture/modules/billing-approval.md:86]().
*   **Revalidation**: The grant and its associated plan are revalidated before execution to ensure no parameters have changed [docs/architecture/modules/billing-approval.md:85]().

For more information on approval grants, the `approved-plan-submitter`, and how `BILLING_MODE` is handled, see [Operation Approval & Plan Grants](#7.2).

## Child Pages

*   **[Credits, Cost & Ledger](#7.1)**: This page delves into the specifics of `src/lib/billing`, covering integer credit units, the freeze/confirm/rollback mechanism, real-time LLM billing, subscription credit pools, balance transactions, and reconciliation scripts.
*   **[Operation Approval & Plan Grants](#7.2)**: This page details approval grants, the `approved-plan-submitter`, transactional task creation, assistant billing confirmation, `BILLING_MODE` handling, and billing concurrency/integration tests.

**Sources:**
[docs/architecture/modules/billing-approval.md:7-9]()
[docs/architecture/modules/billing-approval.md:16-19]()
[docs/architecture/modules/billing-approval.md:20-26]()
[docs/architecture/modules/billing-approval.md:33-36]()
[docs/architecture/modules/billing-approval.md:38-39]()
[docs/architecture/modules/billing-approval.md:42-43]()
[docs/architecture/modules/billing-approval.md:45-47]()
[docs/architecture/modules/billing-approval.md:49-50]()
[docs/architecture/modules/billing-approval.md:55-57]()
[docs/architecture/modules/billing-approval.md:57-59]()
[docs/architecture/modules/billing-approval.md:60-61]()
[docs/architecture/modules/billing-approval.md:62-67]()
[docs/architecture/modules/billing-approval.md:81-86]()

---

