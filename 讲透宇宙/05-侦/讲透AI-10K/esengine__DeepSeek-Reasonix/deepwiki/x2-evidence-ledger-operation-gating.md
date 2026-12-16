<!-- source: DeepWiki mcp.deepwiki.com · repo esengine/DeepSeek-Reasonix · extra page Evidence Ledger & Operation Gating · fetched 2026-11-19 -->

# Evidence Ledger & Operation Gating

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/e2ebench/memorybench.go](cmd/e2ebench/memorybench.go)
- [cmd/e2ebench/memorybench_test.go](cmd/e2ebench/memorybench_test.go)
- [desktop/frontend-next/src/ui/cards/ReceiptCard.test.tsx](desktop/frontend-next/src/ui/cards/ReceiptCard.test.tsx)
- [desktop/frontend-next/src/ui/cards/ReceiptCard.tsx](desktop/frontend-next/src/ui/cards/ReceiptCard.tsx)
- [docs/ISOLATED_RECORD_SECURITY.md](docs/ISOLATED_RECORD_SECURITY.md)
- [docs/ISOLATION_OPERATION_LEASE_SECURITY.md](docs/ISOLATION_OPERATION_LEASE_SECURITY.md)
- [docs/ISOLATION_RESULT_REINSPECTION_SECURITY.md](docs/ISOLATION_RESULT_REINSPECTION_SECURITY.md)
- [docs/design/TRUSTED_EXECUTION.md](docs/design/TRUSTED_EXECUTION.md)
- [internal/assembly/boot/effect_isolation_test.go](internal/assembly/boot/effect_isolation_test.go)
- [internal/assembly/boot/effect_prose_after_check_test.go](internal/assembly/boot/effect_prose_after_check_test.go)
- [internal/assembly/boot/evidence_seal_effect_test.go](internal/assembly/boot/evidence_seal_effect_test.go)
- [internal/assembly/boot/extension_sidecar_test.go](internal/assembly/boot/extension_sidecar_test.go)
- [internal/base/filelock/filelock.go](internal/base/filelock/filelock.go)
- [internal/base/filelock/filelock_test.go](internal/base/filelock/filelock_test.go)
- [internal/base/filelock/lock_unix.go](internal/base/filelock/lock_unix.go)
- [internal/base/filelock/lock_windows.go](internal/base/filelock/lock_windows.go)
- [internal/base/filelock/root.go](internal/base/filelock/root.go)
- [internal/base/filelock/root_process_test.go](internal/base/filelock/root_process_test.go)
- [internal/base/filelock/root_test.go](internal/base/filelock/root_test.go)
- [internal/contract/event/record.go](internal/contract/event/record.go)
- [internal/ext/extension/dispatch/dispatch_test.go](internal/ext/extension/dispatch/dispatch_test.go)
- [internal/frontend/cli/task.go](internal/frontend/cli/task.go)
- [internal/runtime/agent/contract_shadow.go](internal/runtime/agent/contract_shadow.go)
- [internal/runtime/agent/evidence_seal.go](internal/runtime/agent/evidence_seal.go)
- [internal/runtime/agent/extension_prose_waiver_test.go](internal/runtime/agent/extension_prose_waiver_test.go)
- [internal/runtime/agent/host_owned_path.go](internal/runtime/agent/host_owned_path.go)
- [internal/runtime/agent/path_effect.go](internal/runtime/agent/path_effect.go)
- [internal/runtime/agent/prose_after_check_test.go](internal/runtime/agent/prose_after_check_test.go)
- [internal/runtime/agent/receipt_host_owned_test.go](internal/runtime/agent/receipt_host_owned_test.go)
- [internal/runtime/agent/receipt_host_owned_windows_test.go](internal/runtime/agent/receipt_host_owned_windows_test.go)
- [internal/runtime/agent/receipt_plan_gaps.go](internal/runtime/agent/receipt_plan_gaps.go)
- [internal/runtime/agent/receipt_plan_gaps_test.go](internal/runtime/agent/receipt_plan_gaps_test.go)
- [internal/runtime/agent/task_contract.go](internal/runtime/agent/task_contract.go)
- [internal/runtime/agent/task_contract_test.go](internal/runtime/agent/task_contract_test.go)
- [internal/runtime/agent/tool_receipts.go](internal/runtime/agent/tool_receipts.go)
- [internal/runtime/agent/turn_snapshot.go](internal/runtime/agent/turn_snapshot.go)
- [internal/runtime/completion/report.go](internal/runtime/completion/report.go)
- [internal/runtime/completion/report_test.go](internal/runtime/completion/report_test.go)
- [internal/runtime/contract/contract.go](internal/runtime/contract/contract.go)
- [internal/runtime/contract/contract_test.go](internal/runtime/contract/contract_test.go)
- [internal/runtime/coordinator/plan_relaxation_e2e_test.go](internal/runtime/coordinator/plan_relaxation_e2e_test.go)
- [internal/runtime/isolation/cached_result_test.go](internal/runtime/isolation/cached_result_test.go)
- [internal/runtime/isolation/durable.go](internal/runtime/isolation/durable.go)
- [internal/runtime/isolation/operation_boundary_test.go](internal/runtime/isolation/operation_boundary_test.go)
- [internal/runtime/isolation/record_boundary.go](internal/runtime/isolation/record_boundary.go)
- [internal/runtime/isolation/record_boundary_test.go](internal/runtime/isolation/record_boundary_test.go)
- [internal/runtime/isolation/record_paths.go](internal/runtime/isolation/record_paths.go)
- [internal/runtime/isolation/store.go](internal/runtime/isolation/store.go)
- [internal/runtime/isolation/store_test.go](internal/runtime/isolation/store_test.go)
- [internal/runtime/isolation/tools.go](internal/runtime/isolation/tools.go)
- [internal/runtime/plancontract/plan.go](internal/runtime/plancontract/plan.go)
- [internal/runtime/taskmonitor/jsonstore.go](internal/runtime/taskmonitor/jsonstore.go)
- [internal/runtime/verdict/divergence.go](internal/runtime/verdict/divergence.go)
- [internal/runtime/verdict/verdict.go](internal/runtime/verdict/verdict.go)
- [internal/runtime/verdict/verdict_test.go](internal/runtime/verdict/verdict_test.go)
- [internal/safety/evidence/baseline.go](internal/safety/evidence/baseline.go)
- [internal/safety/evidence/evidence.go](internal/safety/evidence/evidence.go)
- [internal/safety/evidence/host_owned_test.go](internal/safety/evidence/host_owned_test.go)
- [internal/safety/evidence/receipt.go](internal/safety/evidence/receipt.go)
- [internal/session/control/goal_resume_contract_test.go](internal/session/control/goal_resume_contract_test.go)
- [internal/session/control/jobs_bridge.go](internal/session/control/jobs_bridge.go)
- [internal/session/control/memory_recall_audit_test.go](internal/session/control/memory_recall_audit_test.go)
- [internal/session/control/memory_suppression_identity_test.go](internal/session/control/memory_suppression_identity_test.go)
- [internal/state/trajectory/recorder.go](internal/state/trajectory/recorder.go)
- [internal/state/trajectory/recorder_test.go](internal/state/trajectory/recorder_test.go)

</details>



## Purpose & Scope

This page describes Reasonix's internal evidence and gating architecture designed to enforce safety, progress obligations, and correctness in model-driven operations. Central to this is the **Evidence Ledger**, which records immutable receipts of tool calls and their side effects and serves as the authoritative source for gating agent execution, verifying step completions, and managing task/plan contracts against Trusted Host State (THS).

We cover the data flow for evidence collection, path roles and host-owned paths safeguarding, final readiness verification checks, workspace path state scanning, contract and criterion evaluation, verdict calculation, and detection of execution divergence.

---

## 1. Evidence Ledger & Tool Receipt Recording

The **Evidence Ledger** is a thread-safe append-only log recording `Receipts` of every tool execution relevant to task progress and safety obligations. It is implemented in the `internal/safety/evidence` package as the `Ledger` struct, which guards receipts with a mutex for concurrent accesses [internal/safety/evidence/evidence.go:90-159](). 

- **Receipts** include tool invocation metadata, success/failure flags, mutated paths, verification coverage, and todos updated.
- The ledger supports querying whether verification commands passed post-mutation, tracking review coverage, and hosting concurrency-safe progress counters.

The `Agent` records tool receipts at the end of each tool execution via the method `recordToolReceipts` in `internal/runtime/agent/tool_receipts.go`. This method constructs the receipt with observed facts, decorates it with execution info such as exit code and viewed paths, applies host-owned stamps for authority semantics, and finally records it into the ledger [internal/runtime/agent/tool_receipts.go:14-60]().

### Diagram: Tool Execution Produces Evidence Receipt

```mermaid
graph TD
    NL1["NaturalLanguageUserPrompt"]
    NL2["AgentTurnExecution"]
    CE1["Agent.executeOne()"]
    CE2["Tool Execution"]
    CE3["evidence.Ledger.Record(receipt)"]
    CE4["Receipt Appended to Ledger"]

    NL1 --> NL2
    NL2 --> CE1
    CE1 --> CE2
    CE2 --> CE3
    CE3 --> CE4

    subgraph NaturalLanguageSpace
      NL1
      NL2
    end

    subgraph CodeEntitySpace
      CE1
      CE2
      CE3
      CE4
    end
```

**Sources:**  
`internal/safety/evidence/evidence.go:90-159`  
`internal/runtime/agent/tool_receipts.go:14-60`  

---

## 2. Operation Gating & Policy Enforcement

The agent run loop controls operation gating primarily in the function `Agent.resolveToolPolicy()` [internal/runtime/agent/execute_one.go:69-126](). This method applies layered gating rules:

1. **Plan Mode and Proxy Resolution:** Certain tools are intercepted or rerouted when operating in plan mode or when resolving proxies for execution.
2. **Contextual Tool Gates:** Conditions such as whether a tool like `complete_step` or `update_goal` is valid in the workflow context are enforced, avoiding invalid use [internal/runtime/agent/execute_one.go:128-158]().
3. **Mutation Dependency Barrier:** If a tool invocation failed after a mutation, further mutation or verification tools in the same batch turn are gated to prevent inconsistent state progression [internal/runtime/agent/execute_one.go:160-184]().
4. **Evidence and Permission Validation:** Before accepting a mutation or write operation, the ledger's state and evidence obligations are checked to ensure prerequisites like verification and sign-off are met [internal/runtime/agent/execute_one.go:107-124]().

**Sources:**  
`internal/runtime/agent/execute_one.go:69-184`  

---

## 3. Todo States, Serial Task Lists & Completion Sign-Off

Reasonix enforces strict serial and structural representation of progress steps using the `todo_write` and `complete_step` commands. These are tracked and enforced through evidence-backed contracts and ledger receipts.

- **`todo_write`**: Maintains a serial todo list reflecting sub-tasks or steps that must be completed in order [internal/safety/evidence/evidence.go:14-55]().
- **`complete_step`**: Reports the participant's completion of a defined step, supported by evidence receipts validating the actual state behind the progress claim.

### Serial Todo Validation

The ledger and the readiness checks enforce:
- Only one in-progress item at a time.
- Completed steps form a prefix with no gaps.
- Support two-level segmented task lists (phase headers and sub-steps).

### Evidence Categories for Completion Steps

Host policy in `complete_step` requires receipts that match evidence categories such as verification commands, structured reviews, diff approvals, file coverage, and manual overrides [internal/tool/builtin/completestep.go:20-82]().

**Sources:**  
`internal/safety/evidence/evidence.go:14-103`  
`internal/tool/builtin/completestep.go:20-82`  

---

## 4. Task Contracts & Plan Contracts

The agent maintains **task contracts** representing the current and baseline expectations for task progress, requirements, and acceptance criteria. According to `docs/design/TRUSTED_EXECUTION.md`, contracts are managed under Trusted Host State (THS) [docs/design/TRUSTED_EXECUTION.md:23-31]().

- Contracts are loaded, evaluated, and settled based on the host-defined contract revision recorded in THS. 
- The agent exposes a `contractState` capturing the contract record, revision ID, decision (e.g., accepted, tightened), and criteria [internal/runtime/agent/task_contract.go:18-55]().
- Contracts derive from baseline checks, tests, plan contract acceptance criteria, and recent ledger observations.
- The `Agent.settleContract()` and `EvidenceSeal` coordinate to seal shadow evidence bundles and task contracts into the store [internal/runtime/agent/evidence_seal.go:126-195]().

### Diagram: Task and Plan Contract Interaction

```mermaid
graph TD
    NL1["UserPlanPromptAndObjectives"]
    CE1["plancontract.Plan"]
    CE2["Agent.settleContract()"]
    CE3["contract.Contract"]
    CE4["EvidenceSeal.sealShadowBundle()"]
    CE5["trustedstate.Store"]

    NL1 --> CE1
    CE1 --> CE2
    CE2 --> CE3
    CE3 --> CE4
    CE4 --> CE5

    subgraph NaturalLanguageSpace
      NL1
    end

    subgraph CodeEntitySpace
      CE1
      CE2
      CE3
      CE4
      CE5
    end
```

**Sources:**  
`docs/design/TRUSTED_EXECUTION.md:23-31`  
`internal/runtime/agent/task_contract.go:18-135`  
`internal/runtime/agent/evidence_seal.go:126-195`  

---

## 5. Path Roles & Host-Owned Path Management

Path role classification in the ledger and agent categorizes file system paths in terms of watched paths attributed as mutated by tool calls, filtering out uninteresting or host-owned paths like internal snapshot stores.

The `pathSnapshot` type captures a view of workspace paths before a tool call, including their file attributes. Comparing snapshots with current states (`pathSnapshot.since()`) detects modified or created files to record in receipts [internal/runtime/agent/path_effect.go:26-133](). `decorateObservedPaths()` updates receipt metadata with proven mutations and linked write targets [internal/runtime/agent/path_effect.go:138-171]().

Host-owned path management ensures that writes to internal Reasonix storage paths (e.g., snapshots and checkpoints directories) are not mistaken for user workspace changes, preserving accurate obligation tracking [internal/runtime/agent/receipt_host_owned_test.go:91-152]().

**Sources:**  
`internal/runtime/agent/path_effect.go:26-195`  
`internal/runtime/agent/receipt_host_owned_test.go:91-152`  

---

## 6. Workspace Scanning for Readiness & Evidence Validation

On each agent turn, a workspace scan is performed to collect metadata about workspace files and directory entries, excluding VCS store directories. This snapshot informs whether file changes are within scope of delivery/contract and supports readiness decisions about missing verification or reviews.

**Sources:**  
`internal/runtime/agent/workspace_scan.go:15-126`  

---

## 7. Final Readiness Checks, Verdicts & Divergence Detection

Before closing a task turn, the agent performs a **final readiness check** that inspects:
- The **evidence ledger** for missing obligations (unperformed project checks, missing todo completions, failing verification, signoff, review, or mutation-related criteria).
- The current **task contract** for criteria satisfaction.
- Whether task plan requirements are met or divergence exists [internal/runtime/agent/task_contract.go:96-135]().

This logic is encapsulated in `Agent.finalReadinessCheckFor()` which returns a detailed readiness status enumerating specific missing items and reasons.

**Sources:**  
`internal/runtime/agent/task_contract.go:96-135`  

---

## 8. Verdict Calculations, Divergence Handling & Frontend Projections

The system synthesizes **verdicts** indicating criterion satisfaction, whether from passing commands, changed code baseline, or captured tests [internal/runtime/verdict/verdict.go](). Divergence detection identifies cases where evidence in the ledger no longer aligns with contract expectations, flagging stale or missing obligations.

On the frontend, components such as `ReceiptCard` and `ReceiptHint` project these sealed host records (`desktop/frontend-next/src/ui/cards/ReceiptCard.tsx:1-142`):
- A surface that renders "done", "verified", or "shipped" is purely a projection of a sealed host record (`docs/design/TRUSTED_EXECUTION.md:16-22`).
- Gaps (e.g., `unbacked_claim`, `unproven_criterion`, `failed_verification`, `stale_verification`) are rendered explicitly with structured localizations without creating factual assertions on the client side [desktop/frontend-next/src/ui/cards/ReceiptCard.tsx:21-37]().

**Sources:**  
`internal/runtime/verdict/verdict.go`  
`desktop/frontend-next/src/ui/cards/ReceiptCard.tsx:1-142`  
`docs/design/TRUSTED_EXECUTION.md:16-22`  

---

# Summary & Key Classes/Functions

| Concept                           | Key Types / Functions                                         | Description                                   |
|----------------------------------|---------------------------------------------------------------|-----------------------------------------------|
| Evidence Ledger                  | `evidence.Ledger`, `Receipt`                                  | Append-only record of executed tool outcomes. |
| Tool Receipt Recording           | `Agent.recordToolReceipts`                                    | Constructs and logs tool receipt evidence.    |
| Operation Gating Pipeline        | `Agent.resolveToolPolicy`                                     | Enforces pre-execution gating rules.          |
| Todo & Signoff                  | `todo_write`, `complete_step` tools; `finalReadinessCheck`    | Serial progress lists combined with evidence-backed completions. |
| Task & Plan Contracts            | `contractState`, `Agent.settleContract`                       | Immutable acceptance contracts with criteria.|
| Path Roles & Host-Owned Paths    | `pathSnapshot`, `decorateObservedPaths`                       | Track file system changes and hide host internal writes. |
| Workspace Scan                  | `scanWorkspaceTo`                                             | Metadata layer for workspace files and dirs. |
| Final Readiness Check            | `finalReadinessCheck`, `Agent.finalReadinessCheckFor`        | Determines if task execution can conclude.    |
| Verdict & Divergence             | `verdict.Frozen`, divergence detection                        | Accuracy and consistency of evidence-to-contract matching.|

---

# References & Further Reading

- Trusted Execution Layer: `docs/design/TRUSTED_EXECUTION.md` [lines 1-114]()
- Evidence Ledger and Tool Receipt Recording: `internal/safety/evidence/evidence.go` [lines 90-159](), `internal/runtime/agent/tool_receipts.go` [lines 14-60]()
- Operation Gating Pipeline: `internal/runtime/agent/execute_one.go` [lines 69-184]()
- Todo States, Completion Sign-off: `internal/safety/evidence/evidence.go` [lines 14-103](), `internal/tool/builtin/completestep.go` [lines 20-82]()
- Task Contracts: `internal/runtime/agent/task_contract.go` [lines 18-55, 93-135]()
- Path Snapshot & Host-Owned Paths: `internal/runtime/agent/path_effect.go` [lines 26-171](), `internal/runtime/agent/receipt_host_owned_test.go` [lines 91-152]()
- Verdict Projection UI: `desktop/frontend-next/src/ui/cards/ReceiptCard.tsx` [lines 1-142]()

---

**Sources:**  
`docs/design/TRUSTED_EXECUTION.md`,  
`internal/safety/evidence/evidence.go`,  
`internal/runtime/agent/tool_receipts.go`,  
`internal/runtime/agent/execute_one.go`,  
`internal/tool/builtin/completestep.go`,  
`internal/runtime/agent/task_contract.go`,  
`internal/runtime/agent/path_effect.go`,  
`internal/runtime/agent/receipt_host_owned_test.go`,  
`desktop/frontend-next/src/ui/cards/ReceiptCard.tsx`

---

