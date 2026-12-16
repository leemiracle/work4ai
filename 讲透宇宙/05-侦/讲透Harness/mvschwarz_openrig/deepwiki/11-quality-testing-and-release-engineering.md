<!-- source: DeepWiki mcp.deepwiki.com · repo mvschwarz/openrig · page 11 Quality, Testing and Release Engineering · fetched 2026-11-13 -->

# Quality, Testing and Release Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/gate-lane-candidate-binding.test.mjs](scripts/gate-lane-candidate-binding.test.mjs)
- [scripts/gate-lane-consume.mjs](scripts/gate-lane-consume.mjs)
- [scripts/gate-lane-consume.test.mjs](scripts/gate-lane-consume.test.mjs)
- [scripts/gate-lane-exclusions.json](scripts/gate-lane-exclusions.json)
- [scripts/gate-lane-hermeticity.mjs](scripts/gate-lane-hermeticity.mjs)
- [scripts/gate-lane-hermeticity.test.mjs](scripts/gate-lane-hermeticity.test.mjs)
- [scripts/gate-lane-ledger.mjs](scripts/gate-lane-ledger.mjs)
- [scripts/gate-lane-ledger.test.mjs](scripts/gate-lane-ledger.test.mjs)
- [scripts/gate-lane-run.mjs](scripts/gate-lane-run.mjs)
- [scripts/gate-lane-run.test.mjs](scripts/gate-lane-run.test.mjs)
- [scripts/gate-lane.mjs](scripts/gate-lane.mjs)

</details>



## Purpose and Scope

This wiki page provides a high-level overview of the test infrastructure, gating system, evaluation rigs, build scripts, and release processes for OpenRig. As a parent page, it summarizes the core architecture and directs readers to specialized child pages for deep technical details. 

OpenRig enforces strict quality standards through machine-wide concurrency locks, hermetic dependency checks, structured exclusion ledgers, and automated scenario pipelines.

Sources:
- `scripts/gate-lane.mjs:1-143`
- `scripts/gate-lane-ledger.mjs:1-105`

---

## 11.1. Test Harnesses and Scenario Pipeline

The test harnesses and scenario pipeline provide hermetic environments for validating component interactions, end-to-end flows, and agent lifecycle transitions. It leverages test-app helpers, hermetic tmux isolation, structured JSON scenario schemas, normalizers, and stub runner frameworks.

### Test Harness and Exclusion Ledger Mapping

Title: "Test Harness and Exclusion Ledger Mapping"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    NL1["ExclusionLedgerResolver"]
    NL2["CandidateBindingValidator"]
  end
  subgraph "CodeEntitySpace"
    CE1["resolveGateWithLedger(\"scripts/gate-lane-ledger.mjs\")"]
    CE2["checkDependencyRoot(\"scripts/gate-lane-hermeticity.mjs\")"]
  end
  NL1 --> CE1
  NL2 --> CE2
```
Sources:
- `scripts/gate-lane-ledger.mjs:52-76`
- `scripts/gate-lane-hermeticity.mjs:17-88`

For full implementation details, see [Test Harnesses and Scenario Pipeline](#11.1).

Sources:
- `scripts/gate-lane-run.mjs:52-67`

---

## 11.2. Evals and Testbed Containers

The evaluation system in `packages/test-system` runs isolated provider evals, rig session simulations, and containerized testbeds. Docker-based testbed images and runbooks ensure consistent execution topologies for agent evaluation scripts and demo scenarios.

For full implementation details, see [Evals and Testbed Containers](#11.2).

Sources:
- `scripts/gate-lane-run.mjs:48-51`

---

## 11.3. Gate Lanes, Build and Release Process

The gating subsystem coordinates pre-commit and pre-release validation via `scripts/gate-lane.mjs` and `scripts/gate-lane-run.mjs`. It implements a machine-wide concurrency lock (`gate-lane-lock`), foreign load observation, hermetic workspace link verification (`checkDependencyRoot` in `[scripts/gate-lane-hermeticity.mjs:17-88]()`), and a four-rail exclusion ledger (`resolveGateWithLedger` in `[scripts/gate-lane-ledger.mjs:52-76]()`). 

The pipeline ensures that candidate commits are clean, bound to a specific git `HEAD`, and evaluated against both typechecking (`npm run lint`) and test suites (`npm run test`) as defined in `[scripts/gate-lane-run.mjs:52-67]()`.

### Gate Lane Architecture

Title: "Gate Lane Execution Pipeline"
```mermaid
graph TD
  A["gate-lane.mjs"] -->|acquire| B["acquireGateLane"]
  B --> C["observeForeignLoad"]
  C --> D["checkDependencyRoot"]
  D --> E["cleanStaleVendoredBundle"]
  E --> F["runLegs"]
  F --> G["buildVerdict"]
  G --> H["resolveGateWithLedger"]
  H --> I["gate-lane-verdict.json"]
```
Sources:
- `scripts/gate-lane.mjs:1-143`
- `scripts/gate-lane-run.mjs:1-129`
- `scripts/gate-lane-hermeticity.mjs:17-88`
- `scripts/gate-lane-ledger.mjs:52-76`

### Natural Language to Code Entity Mapping

Title: "Gate Gating and Verification Topology"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    NS1["ConcurrencyMutex"]
    NS2["HermeticityVerifier"]
    NS3["ExclusionLedger"]
    NS4["LegExecutor"]
  end
  subgraph "CodeEntitySpace"
    CE1["acquireGateLane(\"scripts/gate-lane-lock.mjs\")"]
    CE2["checkDependencyRoot(\"scripts/gate-lane-hermeticity.mjs\")"]
    CE3["resolveGateWithLedger(\"scripts/gate-lane-ledger.mjs\")"]
    CE4["runLegs(\"scripts/gate-lane-run.mjs\")"]
  end
  NS1 --> CE1
  NS2 --> CE2
  NS3 --> CE3
  NS4 --> CE4
```
Sources:
- `scripts/gate-lane.mjs:12-14`
- `scripts/gate-lane-hermeticity.mjs:17-88`
- `scripts/gate-lane-ledger.mjs:52-76`
- `scripts/gate-lane-run.mjs:52-67`

For full details on gate-lane scripts, substance/packing gates, and release publication scripts, see [Gate Lanes, Build and Release Process](#11.3).

Sources:
- `scripts/gate-lane.mjs:1-143`
- `scripts/gate-lane-run.mjs:1-129`
- `scripts/gate-lane-ledger.mjs:1-105`

---

## 11.4. Documentation and SDLC Conventions

OpenRig maintains strict separation between as-built system documentation (`docs/as-built`) and reference manuals (`docs/reference`), alongside codemaps, wave/SDLC iteration conventions, knowledge maturity definitions, and builtin workspace policies.

For full guidelines and conventions, see [Documentation and SDLC Conventions](#11.4).

Sources:
- `scripts/gate-lane-exclusions.json:1-6`

---

