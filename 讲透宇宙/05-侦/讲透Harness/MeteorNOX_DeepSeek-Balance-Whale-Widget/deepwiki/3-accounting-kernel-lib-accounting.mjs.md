<!-- source: DeepWiki mcp.deepwiki.com · repo MeteorNOX/DeepSeek-Balance-Whale-Widget · page 3 Accounting Kernel (lib/accounting.mjs) · fetched 2026-11-13 -->

# Accounting Kernel (lib/accounting.mjs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/accounting.mjs](lib/accounting.mjs)

</details>



## Purpose and Scope

The accounting kernel, implemented in `lib/accounting.mjs`, serves as the pure, deterministic math and state-management engine for financial tracking within the DSH Balance Whale Widget. It is intentionally decoupled from file I/O and HTTP transport, operating entirely on pure functions that accept ledger states and input snapshots, performing fixed-point integer arithmetic to prevent floating-point rounding errors, and returning updated states or summaries.

The kernel underpins the host plugin (`lib/index.js`) by providing robust primitives for fixed-point currency conversions, Beijing-timezone date boundaries, real-time balance observation pipelines, and conflict-aware manual ledger reconciliations.

```mermaid
graph TD
    HostPlugin[""lib/index.js (Host Plugin)""] -->|"Calls observeBalance()"| KernelObserve[""observeBalance(ledger, snapshot)""]
    HostPlugin -->|"Calls reconcileBalance()"| KernelReconcile[""reconcileBalance(ledger, input, now)""]
    KernelObserve -->|"Uses SCALE=1e8"| MoneyMath[""moneyUnits / sumMoney""]
    KernelReconcile -->|"Checks revisionOf()"| RevisionCheck[""revisionOf(ledger, row)""]
    KernelObserve -->|"Evaluates"| Summary[""balanceSummary(ledger, day)""]
    
    subgraph AccountingKernel ["lib/accounting.mjs"]
        KernelObserve
        KernelReconcile
        MoneyMath
        RevisionCheck
        Summary
    end
```
*Sources: [lib/accounting.mjs:1-188]*, `[lib/index.js:1-1]`

---

## 3.1 Money Math & Beijing-Day Model

To avoid floating-point inaccuracies typical in JavaScript number handling, the accounting kernel scales all monetary values by a fixed factor (`SCALE = 100000000`) [lib/accounting.mjs:4-4], converting decimal currency amounts into safe integers (`units`). The library provides strict validation wrappers like `moneyUnits`, `preciseMoney`, and `sumMoney` to guarantee that arithmetic operations never exceed JavaScript's safe integer boundaries [lib/accounting.mjs:6-20].

Additionally, because usage tracking relies on calendar days aligned with business reporting requirements, the kernel implements timezone-aware date calculations via `beijingDay` and `dayOffset` [lib/accounting.mjs:22-30], fixing all ledger entries to China Standard Time (UTC+8) regardless of the host server's local system timezone.

For detailed information on fixed-point scaling implementations, precision error handling, and Beijing-day offset logic, see [Money Math & Beijing-Day Model](#3.1).

*Sources: [lib/accounting.mjs:3-30]*

---

## 3.2 Balance Observation & Reconciliation

The kernel manages complex multi-currency and multi-scope ledgers through a pipeline architecture. The `observeBalance` function ingests incoming balance snapshots, groups them into active books by scope and currency (`scope-currency`), handles out-of-order samples, and computes real-time usage metrics [lib/accounting.mjs:70-117]. 

When manual adjustments or corrections are required, `reconcileBalance` applies corrections against observed usage, maintaining audit trails (`correctionLog`) and enforcing optimistic concurrency control via `revisionOf` hashes to throw `409 Conflict` errors when concurrent modifications collide [lib/accounting.mjs:132-167].

```mermaid
graph TD
    Snapshot[""snapshot (balance, currency, scope)""] -->|"observeBalance()"| ActiveBook[""currentBook(ledger)""]
    ActiveBook -->|"Row update"| RowState[""row { openingUnits, debitUnits, lastUnits }""]
    RowState -->|"balanceSummary()"| SummaryOutput[""balanceSummary() -> source: balance-observed""]
    UserInput[""Reconciliation Input (credits, otherDebits)""] -->|"reconcileBalance()"| RevisionValidation[""Check revisionOf() match""]
    RevisionValidation -->|Conflict| Error409[""Throw 409 Conflict Error""]
    RevisionValidation -->|Valid| CorrectionApply[""Apply correction & increment revision""]
    CorrectionApply -->|"balanceSummary()"| CorrectedSummary[""balanceSummary() -> source: balance-corrected""]
```
*Sources: [lib/accounting.mjs:49-167]*

For detailed information on observation pipelines, book structures, correction logs, and concurrency control revisions, see [Balance Observation & Reconciliation](#3.2).

*Sources: [lib/accounting.mjs:32-167]*

---

