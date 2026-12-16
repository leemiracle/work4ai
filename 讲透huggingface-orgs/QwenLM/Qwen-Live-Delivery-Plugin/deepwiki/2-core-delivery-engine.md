<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Live-Delivery-Plugin · page 2 Core Delivery Engine · fetched 2026-11-18 -->

# Core Delivery Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [live-delivery/src/core.ts](live-delivery/src/core.ts)
- [live-delivery/src/engine.ts](live-delivery/src/engine.ts)
- [live-delivery/src/types.ts](live-delivery/src/types.ts)

</details>



The Core Delivery Engine serves as the runtime state machine for the Qwen-Live-Delivery-Plugin, housed within `live-delivery/src`. It manages the end-to-end lifecycle of long-horizon Codex tasks by coordinating state persistence, locking, rolling milestone plans, time budgets, work-floor policies, and artifact publications.

```mermaid
graph TD
    A["Natural Language: Start Task"] --> B["Code Entity: beginCd() live-delivery/src/core.ts"]
    B --> C["Code Entity: withLock() live-delivery/src/lock.ts"]
    C --> D["Code Entity: writeState() live-delivery/src/state.ts"]
    D --> E["Code Entity: CdReleaseState live-delivery/src/types.ts"]
    E --> F["Code Entity: applyPublish() live-delivery/src/engine.ts"]
```
*Sources: [live-delivery/src/core.ts:85-143](), [live-delivery/src/engine.ts:170-195](), [live-delivery/src/types.ts:124-216]()*

---

## 2.1 State, Persistence, and Locking

Session state is persisted locally inside the workspace under the `.live-delivery/` directory, keyed by active session IDs and protocol versions [live-delivery/src/core.ts:12-19](). The engine uses cooperative file locking to prevent concurrent modifications across multiple agent tool calls or background hooks. Read models project these state files into structured records for UI and diagnostic consumers.

For deep technical details on state records, file layouts, protocol versions, and locking mechanisms, see [State, Persistence and Locking](#2.1).

*Sources: [live-delivery/src/core.ts:12-20](), [live-delivery/src/types.ts:124-126]()*

---

## 2.2 Plans, Milestones, and Timeline

The engine supports both fixed interval delivery and rolling plan modes [live-delivery/src/types.ts:134](). Plans consist of ordered milestones containing scopes, acceptance criteria, and target delivery estimates (`CdMilestoneInput`, `CdPlanUpdate`) [live-delivery/src/types.ts:73-98](). The timeline module manages plan revisions, estimate adjustments, and deadline synchronization as work progresses.

For details on rolling plan mode, milestone revisions, and timeline computation, see [Plans, Milestones and Timeline](#2.2).

*Sources: [live-delivery/src/core.ts:29-40](), [live-delivery/src/types.ts:73-98]()*

---

## 2.3 Budget and Work-Floor Policy

```mermaid
graph TD
    A["Natural Language: Check Budget"] --> B["Code Entity: isBudgetExhausted() live-delivery/src/engine.ts"]
    A --> C["Code Entity: budgetRemainingSec() live-delivery/src/engine.ts"]
    A --> D["Code Entity: meetsWorkFloor() live-delivery/src/engine.ts"]
    B --> E["Code Entity: CdReleaseState live-delivery/src/types.ts"]
    C --> E
    D --> E
```
*Sources: [live-delivery/src/engine.ts:56-86](), [live-delivery/src/types.ts:124-216]()*

Time budgets and work-floor constraints dictate when an agent must wrap up or continue working. The `engine.ts` module parses human duration strings (`parseDurationSec`), computes deadline ticks (`computeNextDeadline`), tracks elapsed time against allocated budgets (`budgetRemainingSec`, `isBudgetExhausted`), and evaluates minimum release thresholds (`meetsWorkFloor`) [live-delivery/src/engine.ts:30-86]().

For details on time budget parsing, deadline ticks, and work-floor policy enforcement, see [Budget and Work-Floor Policy](#2.3).

*Sources: [live-delivery/src/engine.ts:30-86]()*

---

## 2.4 Publication and Version Snapshots

When agents complete deliverables, the publication layer stages artifacts, computes content digests, tracks file listings, packages zip deliverables, and prepares preview entries for the browser workbench [live-delivery/src/core.ts:28](). Function `applyPublish` promotes staged candidates into permanent release records, appending them to history while updating version numbers [live-delivery/src/engine.ts:170-195]().

For details on artifact staging, preview generation, zip packaging, and viewer rendering, see [Publication and Version Snapshots](#2.4).

*Sources: [live-delivery/src/core.ts:28](), [live-delivery/src/engine.ts:170-195](), [live-delivery/src/types.ts:27-60]()*

---

