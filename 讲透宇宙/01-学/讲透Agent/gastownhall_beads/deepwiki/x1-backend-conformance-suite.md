<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/beads · extra page Backend Conformance Suite · fetched 2026-11-13 -->

# Backend Conformance Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/backend.go](backend/backend.go)
- [backend/completeness_test.go](backend/completeness_test.go)
- [backend/conformance/audit.go](backend/conformance/audit.go)
- [backend/conformance/audit_config_metadata_slots_repomtime.go](backend/conformance/audit_config_metadata_slots_repomtime.go)
- [backend/conformance/audit_issue-lifecycle.go](backend/conformance/audit_issue-lifecycle.go)
- [backend/conformance/audit_labels-comments-events.go](backend/conformance/audit_labels-comments-events.go)
- [backend/conformance/audit_search-counts-stats.go](backend/conformance/audit_search-counts-stats.go)
- [backend/conformance/claim.go](backend/conformance/claim.go)
- [backend/conformance/conformance.go](backend/conformance/conformance.go)
- [backend/conformance/deleter_contract.go](backend/conformance/deleter_contract.go)
- [backend/conformance/issue_operations_contract.go](backend/conformance/issue_operations_contract.go)
- [backend/conformance/issue_operations_staging.go](backend/conformance/issue_operations_staging.go)
- [backend/conformance/lifecycle_close_reopen_contract.go](backend/conformance/lifecycle_close_reopen_contract.go)
- [backend/conformance/lifecycle_create_contract.go](backend/conformance/lifecycle_create_contract.go)
- [backend/conformance/reader_contract.go](backend/conformance/reader_contract.go)
- [backend/conformance/reclaim_scope.go](backend/conformance/reclaim_scope.go)
- [backend/conformance/role_bundle.go](backend/conformance/role_bundle.go)
- [backend/conformance/role_bundle_cases.go](backend/conformance/role_bundle_cases.go)
- [backend/conformance/role_bundle_test.go](backend/conformance/role_bundle_test.go)
- [backend/conformance/search_paging.go](backend/conformance/search_paging.go)
- [backend/conformance/transaction_parity.go](backend/conformance/transaction_parity.go)
- [engdocs/ADDING_AN_ISSUEOPS_ROLE.md](engdocs/ADDING_AN_ISSUEOPS_ROLE.md)
- [internal/storage/dolt/deleter_contract_test.go](internal/storage/dolt/deleter_contract_test.go)
- [internal/storage/dolt/issue_operations_contract_test.go](internal/storage/dolt/issue_operations_contract_test.go)
- [internal/storage/dolt/lifecycle_close_reopen_contract_test.go](internal/storage/dolt/lifecycle_close_reopen_contract_test.go)
- [internal/storage/dolt/lifecycle_create_contract_test.go](internal/storage/dolt/lifecycle_create_contract_test.go)
- [internal/storage/dolt/lifecycle_role_hooks_test.go](internal/storage/dolt/lifecycle_role_hooks_test.go)
- [internal/storage/dolt/reader_contract_test.go](internal/storage/dolt/reader_contract_test.go)
- [internal/storage/embeddeddolt/deleter_contract_test.go](internal/storage/embeddeddolt/deleter_contract_test.go)
- [internal/storage/embeddeddolt/issue_operations_contract_test.go](internal/storage/embeddeddolt/issue_operations_contract_test.go)
- [internal/storage/embeddeddolt/lifecycle_close_reopen_contract_test.go](internal/storage/embeddeddolt/lifecycle_close_reopen_contract_test.go)
- [internal/storage/embeddeddolt/reader_contract_test.go](internal/storage/embeddeddolt/reader_contract_test.go)
- [internal/storage/issueops/create_batch.go](internal/storage/issueops/create_batch.go)
- [internal/storage/issueops/delete_role.go](internal/storage/issueops/delete_role.go)
- [internal/storage/uow/batch_creator.go](internal/storage/uow/batch_creator.go)
- [internal/storage/uow/deleter.go](internal/storage/uow/deleter.go)
- [internal/storage/uow/deleter_contract_test.go](internal/storage/uow/deleter_contract_test.go)
- [internal/storage/uow/issue_operations_contract_test.go](internal/storage/uow/issue_operations_contract_test.go)
- [internal/storage/uow/lifecycle_close_reopen_contract_test.go](internal/storage/uow/lifecycle_close_reopen_contract_test.go)
- [internal/storage/uow/reader_contract_test.go](internal/storage/uow/reader_contract_test.go)
- [internal/workapi/delete.go](internal/workapi/delete.go)
- [internal/workapi/delete_test.go](internal/workapi/delete_test.go)
- [issueops/deleter.go](issueops/deleter.go)

</details>



## Purpose and Scope

The `backend/conformance/` package and its associated role-bundle suites define the rigorous conformance contract that all storage backends (`dolt`, `embeddeddolt`, and `uow`) must satisfy [backend/conformance/conformance.go:1-78](). This wiki page details the architecture of the conformance suite, its two testing tiers (Raw Surface and Role Contracts), auditing mechanisms for semantic parity, and the step-by-step developer guide for adding a new `issueops` role.

---

## 1. The Two Conformance Tiers

The conformance framework is split into two distinct verification tiers to ensure both raw storage driver correctness and high-level issue operations semantics.

```mermaid
graph TD
    subgraph "Conformance Suite [backend/conformance/conformance.go]"
        A[RunAll] --> B["Raw-Surface Storage CRUD & Queries"]
        A --> C["RunUnsupportedContract"]
        D[Role Contracts] --> E["RoleContractBundle Dispatch Table"]
        E --> F["Deleter, Lifecycle, BatchApplier, etc."]
    end
    subgraph "Backends Under Test"
        G[DoltStore] --> A
        H[EmbeddedDoltStore] --> A
        I[UnitOfWorkProvider] --> E
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
```
*Diagram 1: Conformance suite architecture linking raw surface and role tiers to storage backends.*

Sources: [backend/conformance/conformance.go:1-78](), [backend/conformance/role_bundle_cases.go:1-57]()

### Tier 1: The Portable Raw-Surface Suite (`RunAll`)
`RunAll` drives a storage implementation's core methods directly through `storage.DoltStorage` interfaces: issue CRUD, search and counts, dependency graph handling, labels, comments, config metadata, and transaction handling [backend/conformance/conformance.go:6-12](). 

It also evaluates backend capability support using `RunUnsupportedContract`, which inspects a backend's unsupported method allowlist and asserts that calling those methods returns a typed `storage.ErrUnsupported` with matching operation names [backend/conformance/conformance.go:101-162]().

### Tier 2: The Role-Contract Tier (`RoleContractBundle`)
Rather than calling store methods directly, the role tier drives semantic contracts through capability-specific interfaces defined in `issueops/` (e.g., `Deleter`, `Lifecycle`, `BatchCreator`, `BatchApplier`) [backend/conformance/role_bundle_cases.go:15-57](). 

These contracts are registered in a central dispatch table (`roleContractCases`), ensuring complete test coverage across every role method [backend/conformance/role_bundle_cases.go:5-14]().

---

## 2. Storage Backend Implementation and Wiring

To be certified, a storage backend must wire its fixtures into the conformance suite. Three core backends implement these hooks:

1. **`dolt`**: The standard process-backed Dolt SQL server store.
2. **`embeddeddolt`**: The CGO-enabled embedded Dolt database engine [internal/storage/embeddeddolt/deleter_contract_test.go:1-17]().
3. **`uow`**: The higher-level Unit-of-Work domain provider [internal/storage/uow/issue_operations_contract_test.go:117-166]().

```mermaid
sequenceDiagram
    participant T as "testing.T"
    participant C as "conformance.RunDeleter..."
    participant F as "DeleterFixture"
    participant S as "publicops.Deleter"

    T->>C: "RunDeleterRefusesAMalformedRequest(t, ctx, fixture)"
    C->>F: "Deleter.Delete(ctx, invalidRequest)"
    F->>S: "Execute Delete Operation"
    S-->>F: "ErrValidation / Result{Deleted: 0}"
    F-->>C: "Assert Error & Zero Count"
    C-->>T: "Pass / Fail"
```
*Diagram 2: Execution flow of a role contract test case through the DeleterFixture.*

Sources: [backend/conformance/deleter_contract.go:49-120](), [internal/storage/embeddeddolt/deleter_contract_test.go:99-116]()

Each role provides a dedicated fixture struct (e.g., `DeleterFixture`, `LifecycleCloseReopenFixture`) containing closure hooks for seeding data, querying scalars, and observing history [backend/conformance/deleter_contract.go:49-90]().

Sources: [backend/conformance/deleter_contract.go:49-90](), [internal/storage/embeddeddolt/deleter_contract_test.go:99-116](), [internal/storage/uow/issue_operations_contract_test.go:117-166]()

---

## 3. Audit Suites and Semantic Parity

In addition to standard CRUD contracts, `backend/conformance/` contains specialized audit suites (such as `audit_search-counts-stats.go` and `audit_issue-lifecycle.go`) that enforce complex database behavior against an embedded-Dolt oracle [backend/conformance/audit_search-counts-stats.go:12-24]().

| Audit Suite File | Focus Area | Key Invariants Enforced |
| :--- | :--- | :--- |
| `audit_search-counts-stats.go` | Counts, Search, Statistics | Dependency aggregation (`SearchCountsSQL`), priority distribution, NULLS-LAST ordering rules [backend/conformance/audit_search-counts-stats.go:12-49]() |
| `audit_issue-lifecycle.go` | Cascades & Orphans | Deletion cascades, orphan guards, wisp/durable cross-plane integrity [backend/conformance/deleter_contract.go:27-32]() |
| `audit_config_metadata_slots_repomtime.go` | Config & Metadata | Slot validation, repository mtime tracking, infra type vocabulary replacement |

Sources: [backend/conformance/audit_search-counts-stats.go:12-49](), [backend/conformance/deleter_contract.go:27-32]()

---

## 4. Adding a New IssueOps Role

When extending Beads with new capabilities, contributors must adhere to strict architectural rules. The governing principle is: **A new capability gets a new role interface and a new accessor. Never append a method to an existing role [engdocs/ADDING_AN_ISSUEOPS_ROLE.md:3-5]()**.

### Design Questions
Before writing code, verify:
1. **Is it a different question?** (Not just a filter, but a fundamentally different shape of answer) [engdocs/ADDING_AN_ISSUEOPS_ROLE.md:16-23]().
2. **Is it reached through a substrate?** (Provided via an accessor on a store or unit-of-work provider) [engdocs/ADDING_AN_ISSUEOPS_ROLE.md:24-28]().
3. **Does a sibling already answer this? and do both survive the answer?** (Ensure it is not a redundant shim over existing capabilities, and that both the new and existing roles remain independently useful) [engdocs/ADDING_AN_ISSUEOPS_ROLE.md:34-58]().

### The 13-Step Implementation Checklist
1. **The leaf contract.** Create `issueops/<role>.go` with request/result structs and the interface, including a doc comment as a specification [engdocs/ADDING_AN_ISSUEOPS_ROLE.md:92-101]().
2. **The shared request→filter builder.** If the role takes a filter-shaped request, create a builder beside its siblings in `internal/workapi/` (e.g., `count.go`) [engdocs/ADDING_AN_ISSUEOPS_ROLE.md:102-107]().
3. **The store-backed body.** Implement the core logic in `internal/workapi/store<role>/`. If the body needs a transaction, it moves to `internal/storage/issueops/` (e.g., `cycle_report.go`) [engdocs/ADDING_AN_ISSUEOPS_ROLE.md:108-121]().
4. **Domain/UoW integration.** Wire the new capability into the `internal/storage/domain/` use cases and `internal/storage/uow/` provider.
5. **Accessor wiring.** Add the capability accessor method to `storage.DoltStorage` and the `UnitOfWork` interface.
6. **Conformance test fixture.** Define the test fixture struct in `backend/conformance/<role>_contract.go` (e.g., `DeleterFixture` [backend/conformance/deleter_contract.go:49-90]()).
7. **Semantic test cases.** Write exhaustive test functions (`Run<Role>...`) within the contract file, covering all error branches, success paths, and edge cases [backend/conformance/deleter_contract.go:92-120]().
8. **Dolt wiring.** Create a test file (e.g., `internal/storage/dolt/<role>_contract_test.go`) that calls the conformance tests, providing a `newDolt<Role>Fixture` function [internal/storage/dolt/deleter_contract_test.go:10-93]().
9. **Embedded Dolt wiring.** Create a test file (e.g., `internal/storage/embeddeddolt/<role>_contract_test.go`) that calls the conformance tests, providing a `newEmbedded<Role>Fixture` function [internal/storage/embeddeddolt/deleter_contract_test.go:12-97]().
10. **Unit-of-work wiring.** Create a test file (e.g., `internal/storage/uow/<role>_contract_test.go`) that calls the conformance tests, providing a `newUOW<Role>Fixture` function [internal/storage/uow/issue_operations_contract_test.go:15-113]().
11. **Coverage gate verification.** Ensure `role_coverage_gate_test.go` recognizes the new role methods and that all methods are covered by tests.
12. **CLI Command Binding.** Expose the role's functionality via a Cobra command in `cmd/bd/`.
13. **HTTP API / RPC Integration.** Expose endpoints via `internal/httpapi/` if the role needs to be accessible over HTTP or RPC.

Sources: [engdocs/ADDING_AN_ISSUEOPS_ROLE.md:1-121]()

---

