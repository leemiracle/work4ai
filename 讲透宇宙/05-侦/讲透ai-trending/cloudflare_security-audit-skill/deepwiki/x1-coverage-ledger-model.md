<!-- source: DeepWiki mcp.deepwiki.com · repo cloudflare/security-audit-skill · extra page Coverage Ledger Model · fetched 2026-11-19 -->

# Coverage Ledger Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/HUNTING.md](skills/security-audit/HUNTING.md)
- [skills/security-audit/validate-coverage-ledger.cjs](skills/security-audit/validate-coverage-ledger.cjs)

</details>



## Purpose and Scope

The coverage ledger model defines the structure, constraints, and validation rules for `coverage-ledger.json`, the central tracking artifact produced during Phase 1 (Reconnaissance) and mutated throughout Phase 2 (Coverage-Led Vulnerability Hunting) [skills/security-audit/HUNTING.md:3-10] and `skills/security-audit/validate-coverage-ledger.cjs:1-6]`. It manages the state of individual coverage units, canonical coverage identifiers, execution statuses, hunter attempts, local validation checks, and structural invariants enforced by the ledger validation engine.

Sources: [skills/security-audit/HUNTING.md:3-10](), [skills/security-audit/validate-coverage-ledger.cjs:1-6]()

---

## Structure of `coverage-ledger.json`

The ledger is structured as a top-level JSON array containing individual coverage unit objects. Each unit represents a discrete boundary, attack class, and starting path combination assigned to hunter agents. 

The validation engine enforces strict requirements on input size and property keys. The conservative bounds applied to input bytes, total units, collection items, object fields, nesting depth, preflight values, and validation errors are defined in the ledger limits object [skills/security-audit/validate-coverage-ledger.cjs:13-21].

Every unit object must contain the exact set of required fields defined by the schema validator [skills/security-audit/validate-coverage-ledger.cjs:26-46]:

```json
{
  "coverage_id": "string",
  "canonical_refs": [],
  "surface": "string",
  "boundary": "string",
  "subsystem": "string",
  "attack_class": "string",
  "starting_paths": [],
  "ordinary_attack_class_block": "string",
  "selected_companion_blocks": [],
  "excluded_blocks": [],
  "prior_status": "string",
  "attempts": [],
  "wave": 1,
  "status": "string",
  "agent_id": "string",
  "reviewed_paths": [],
  "local_checks": [],
  "result_fingerprints": [],
  "unresolved": []
}
```

Sources: [skills/security-audit/validate-coverage-ledger.cjs:13-46]()

---

## Canonical Coverage IDs and Reference Fields

Coverage units are tracked using canonical identifiers and classification metadata. The reference fields (`REF_FIELDS`) categorize each unit across four distinct architectural dimensions [skills/security-audit/validate-coverage-ledger.cjs:47-47]:
* `surface`: The entry point or interaction medium (e.g., HTTP, IPC, CLI).
* `boundary`: The trust boundary or privilege separation line being crossed.
* `subsystem`: The logical component or module name within the target codebase.
* `attack_class`: The category of security invariant failure being evaluated (referencing `ATTACK-CLASSES.md`).

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL_Surface[""Untrusted HTTP Input Surface""]
    NL_Boundary[""Authentication Boundary""]
    NL_Subsystem[""Auth Module subsystem""]
  end

  subgraph "Code Entity Space"
    CE_RefFields[""REF_FIELDS: surface, boundary, subsystem, attack_class""]
    CE_Validator[""validate-coverage-ledger.cjs:REF_FIELDS""]
    CE_StartingPaths[""starting_paths: src/auth/jwt.js""]
  end

  NL_Surface --> CE_RefFields
  NL_Boundary --> CE_RefFields
  NL_Subsystem --> CE_RefFields
  CE_RefFields --> CE_Validator
  CE_Validator --> CE_StartingPaths
```
*Figure 1: Mapping natural language audit dimensions to code entity verification fields.*

Sources: [skills/security-audit/validate-coverage-ledger.cjs:47-47]()

---

## Statuses, Prior Statuses, and Attempt History

Coverage units transition through strict lifecycle statuses managed by the parent orchestrator and executed by hunter agents [skills/security-audit/HUNTING.md:5-10]. 

The valid unit statuses (`STATUSES`) include [skills/security-audit/validate-coverage-ledger.cjs:48-57]:
* `planned`: Initialized during recon and awaiting wave assignment.
* `not_applicable`: Evaluated as irrelevant to the target implementation.
* `out_of_scope`: Explicitly excluded from audit execution scope.
* `in_progress`: Assigned to an active `general` agent in the current hunting wave.
* `covered`: Successfully reviewed with no invariant violations found.
* `candidate`: Yielded a potential security finding requiring verification.
* `blocked`: Execution halted due to missing dependencies, environment limits, or preconditions.
* `deferred`: Omitted from the current wave due to budget caps or resource limits.

Attempt records capture historical execution data under `ATTEMPT_FIELDS` [skills/security-audit/validate-coverage-ledger.cjs:59-68] and restrict attempt statuses (`ATTEMPT_STATUSES`) to `covered`, `candidate`, and `blocked` [skills/security-audit/validate-coverage-ledger.cjs:58-58]. 

Prior statuses (`PRIOR_STATUSES`) track multi-run progression, recording prior findings, changed or unchanged source code states, and carried-over exclusions [skills/security-audit/validate-coverage-ledger.cjs:69-81].

```mermaid
graph TD
  Planned[""planned""] -->|ParentAssigns| InProgress[""in_progress""]
  InProgress -->|NoInvariantViolation| Covered[""covered""]
  InProgress -->|FindingDiscovered| Candidate[""candidate""]
  InProgress -->|EnvironmentBlocker| Blocked[""blocked""]
  InProgress -->|BudgetExceeded| Deferred[""deferred""]
  Planned -->|OutOfScope| OutOfScope[""out_of_scope""]
  Planned -->|NotApplicable| NotApplicable[""not_applicable""]
```
*Figure 2: Lifecycle state transitions for individual coverage units.*

Sources: [skills/security-audit/HUNTING.md:5-10](), [skills/security-audit/validate-coverage-ledger.cjs:48-81]()

---

## Local Checks and Agent State Execution

During hunting waves, `general` agents execute bounded checks associated with specific ledger units. These local checks record the execution parameters, commands, and minimum verifiable results within the sandbox [skills/security-audit/HUNTING.md:74-87].

Agents operate under strict isolation rules:
* Agents receive a canonical lowercase `agent_id` matching `AGENT_ID_PATTERN` (`/^[a-z0-9][a-z0-9_-]{0,63}$/`) [skills/security-audit/validate-coverage-ledger.cjs:83-83].
* Windows-reserved agent identifiers (`WINDOWS_RESERVED_AGENT_ID`) are explicitly rejected to maintain cross-platform path safety [skills/security-audit/validate-coverage-ledger.cjs:84-84].
* Agents write exclusively to their dedicated `scratch/` directories, leaving parent artifacts and target source code untouched [skills/security-audit/HUNTING.md:9-10].

Sources: [skills/security-audit/HUNTING.md:9-10](), [skills/security-audit/validate-coverage-ledger.cjs:83-84]()

---

## State Invariants, Limits, and Preflight Validation

Before parsing or processing ledger documents, the validation utility `validate-coverage-ledger.cjs` executes conservative preflight checks (`preflightJsonText`) to prevent denial-of-service vectors, excessive nesting depths, and memory exhaustion [skills/security-audit/validate-coverage-ledger.cjs:13-21, 141-213].

Key structural invariants enforced by the preflight and validation passes include:
* **Input Size Limits**: Raw payloads are capped by `MAX_INPUT_BYTES` (5 MB) [skills/security-audit/validate-coverage-ledger.cjs:13-14].
* **Collection Limits**: Top-level units are capped at `MAX_UNITS` (10,000), collection items at 1,000, object fields at 1,000, and nesting depth at 64 [skills/security-audit/validate-coverage-ledger.cjs:13-21].
* **Fingerprint Formatting**: Result fingerprints must adhere to `FINGERPRINT_PATTERN` (`/^[A-Za-z0-9][A-Za-z0-9._:/@+-]*$/`) [skills/security-audit/validate-coverage-ledger.cjs:82-82].
* **Error Sanitization**: Diagnostic strings are filtered using `escapeUnsafeDiagnosticCharacters` to neutralize control characters, private use areas, and formatting exploits [skills/security-audit/validate-coverage-ledger.cjs:97-104].

Sources: [skills/security-audit/validate-coverage-ledger.cjs:13-21](), [skills/security-audit/validate-coverage-ledger.cjs:82-104](), [skills/security-audit/validate-coverage-ledger.cjs:141-213]()

---

