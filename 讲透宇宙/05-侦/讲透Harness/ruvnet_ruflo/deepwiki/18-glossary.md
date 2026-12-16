<!-- source: DeepWiki mcp.deepwiki.com · repo ruvnet/ruflo · page 18 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/helpers/statusline.cjs](.claude/helpers/statusline.cjs)
- [.claude/settings.json](.claude/settings.json)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [data/npm-downloads.latest.json](data/npm-downloads.latest.json)
- [docs/assets/readme/badges/claude.svg](docs/assets/readme/badges/claude.svg)
- [docs/assets/readme/badges/clones.svg](docs/assets/readme/badges/clones.svg)
- [docs/assets/readme/badges/codex.svg](docs/assets/readme/badges/codex.svg)
- [docs/assets/readme/badges/downloads.svg](docs/assets/readme/badges/downloads.svg)
- [docs/assets/readme/badges/first-commit.svg](docs/assets/readme/badges/first-commit.svg)
- [docs/assets/readme/badges/generate.py](docs/assets/readme/badges/generate.py)
- [docs/assets/readme/badges/ruvector.svg](docs/assets/readme/badges/ruvector.svg)
- [docs/assets/readme/harness-explained.svg](docs/assets/readme/harness-explained.svg)
- [docs/assets/readme/harness-origins.svg](docs/assets/readme/harness-origins.svg)
- [docs/harness-origins.md](docs/harness-origins.md)
- [docs/memory/conditional-append.md](docs/memory/conditional-append.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [ruflo/README.md](ruflo/README.md)
- [ruflo/package.json](ruflo/package.json)
- [scripts/smoke-statusline-generator-delegation.mjs](scripts/smoke-statusline-generator-delegation.mjs)
- [v3/@claude-flow/cli/.claude/helpers/.helpers-version](v3/@claude-flow/cli/.claude/helpers/.helpers-version)
- [v3/@claude-flow/cli/.claude/helpers/helpers.manifest.json](v3/@claude-flow/cli/.claude/helpers/helpers.manifest.json)
- [v3/@claude-flow/cli/.claude/helpers/statusline.cjs](v3/@claude-flow/cli/.claude/helpers/statusline.cjs)
- [v3/@claude-flow/cli/README.md](v3/@claude-flow/cli/README.md)
- [v3/@claude-flow/cli/__tests__/funnel.test.ts](v3/@claude-flow/cli/__tests__/funnel.test.ts)
- [v3/@claude-flow/cli/__tests__/helper-cli-resolution-trust.test.ts](v3/@claude-flow/cli/__tests__/helper-cli-resolution-trust.test.ts)
- [v3/@claude-flow/cli/__tests__/issue-2735-memory-wal-sidecar-guard.test.ts](v3/@claude-flow/cli/__tests__/issue-2735-memory-wal-sidecar-guard.test.ts)
- [v3/@claude-flow/cli/__tests__/issue-3161-doctor-leak-recovery.test.ts](v3/@claude-flow/cli/__tests__/issue-3161-doctor-leak-recovery.test.ts)
- [v3/@claude-flow/cli/__tests__/issue-3161-wal-liveness-probe.test.ts](v3/@claude-flow/cli/__tests__/issue-3161-wal-liveness-probe.test.ts)
- [v3/@claude-flow/cli/__tests__/memory-bridge-agentdb-lock.test.ts](v3/@claude-flow/cli/__tests__/memory-bridge-agentdb-lock.test.ts)
- [v3/@claude-flow/cli/__tests__/memory-cli-mirror-removal.test.ts](v3/@claude-flow/cli/__tests__/memory-cli-mirror-removal.test.ts)
- [v3/@claude-flow/cli/__tests__/memory-store-import-namespace-3570.test.ts](v3/@claude-flow/cli/__tests__/memory-store-import-namespace-3570.test.ts)
- [v3/@claude-flow/cli/__tests__/memory-structured-append.test.ts](v3/@claude-flow/cli/__tests__/memory-structured-append.test.ts)
- [v3/@claude-flow/cli/__tests__/statusline-cost-display.test.ts](v3/@claude-flow/cli/__tests__/statusline-cost-display.test.ts)
- [v3/@claude-flow/cli/catalog-manifest.json](v3/@claude-flow/cli/catalog-manifest.json)
- [v3/@claude-flow/cli/package.json](v3/@claude-flow/cli/package.json)
- [v3/@claude-flow/cli/src/commands/hooks.ts](v3/@claude-flow/cli/src/commands/hooks.ts)
- [v3/@claude-flow/cli/src/commands/memory.ts](v3/@claude-flow/cli/src/commands/memory.ts)
- [v3/@claude-flow/cli/src/init/settings-generator.ts](v3/@claude-flow/cli/src/init/settings-generator.ts)
- [v3/@claude-flow/cli/src/init/statusline-generator.ts](v3/@claude-flow/cli/src/init/statusline-generator.ts)
- [v3/@claude-flow/cli/src/mcp-tools/hooks-tools.ts](v3/@claude-flow/cli/src/mcp-tools/hooks-tools.ts)
- [v3/@claude-flow/cli/src/mcp-tools/memory-tools.ts](v3/@claude-flow/cli/src/mcp-tools/memory-tools.ts)
- [v3/@claude-flow/cli/src/memory/append-conditions.ts](v3/@claude-flow/cli/src/memory/append-conditions.ts)
- [v3/@claude-flow/cli/src/memory/memory-bridge.ts](v3/@claude-flow/cli/src/memory/memory-bridge.ts)
- [v3/@claude-flow/cli/src/memory/memory-initializer.ts](v3/@claude-flow/cli/src/memory/memory-initializer.ts)
- [v3/@claude-flow/memory/package.json](v3/@claude-flow/memory/package.json)
- [v3/@claude-flow/memory/src/agentdb-lock-guard.test.ts](v3/@claude-flow/memory/src/agentdb-lock-guard.test.ts)
- [v3/@claude-flow/memory/src/agentdb-lock-guard.ts](v3/@claude-flow/memory/src/agentdb-lock-guard.ts)
- [v3/package-lock.json](v3/package-lock.json)
- [v3/pnpm-lock.yaml](v3/pnpm-lock.yaml)

</details>



This page provides definitions of codebase-specific terms, jargon, abbreviations, and domain concepts used in the Ruflo ecosystem. It links these concepts to their relevant code implementation, data flows, key functions, classes, and configuration references as a technical reference for developers working with Ruflo.

---

## Core Concepts

### RVF (RuVector Format)
RVF is a storage and event-log format underlying Ruflo's memory and coordination ledger systems, enabling append-only event tracking for collaborative agents.
- **Implementation:** The RVF event log manages persistent append operations with durability and truncated-tail recovery. It is foundational for event sourcing and coordination ledger mechanisms.
- **Code:** Core RVF appender and event-log recovery logic reside in the package `@claude-flow/shared`. See `[v3/@claude-flow/shared/src/rvf-event-log.ts:1-200]()` for event log append/truncation semantics.

Sources: `[v3/@claude-flow/shared/src/rvf-event-log.ts:1-200]()`

### RVFA (RuVector Format Appliance)
A self-contained distribution bundle format used to package Ruflo deployments for reproducible, portable execution with curated binaries, models, and data.
- **Implementation:** RVFA consists of sections like kernel, runtime, Ruflo components, models, data, and verification signatures.
- **Code pointer:** See packaging scripts and config under `ruflo/scripts/package-rvf.sh` and RVFA profile definitions in the Ruflo repo `[ruflo/package.json:40-40]()`.

Sources: `[ruflo/package.json:40-40]()`, `[ruflo/scripts/package-rvf.sh]()`

### SONA (Self-Optimizing Neural Architecture)
A RuVector neural architecture feature responsible for learning optimal routing paths within Ruflo’s intelligence system.
- **Features:** Adopts a 4-step pipeline: RETRIEVE, JUDGE, DISTILL, CONSOLIDATE; implements a Mixture of Experts (MoE) model for routing tasks efficiently.
- **Performance:** Achieves ~0.01ms average routing latency, supporting sub-millisecond routing decisions in SONA.
- **Code:** Provided by the `@ruvector/sona` package listed as an optional dependency `[package.json:105-105]()`. Integration details and references are in ADR documentation `[v3/implementation/adrs/ADR-STATUS-SUMMARY.md:172-182]()`.

Sources: `[package.json:105-105]()`, `[v3/implementation/adrs/ADR-STATUS-SUMMARY.md:172-182]()`

### MoA (Mixture of Experts Architecture)
A routing and learning architecture module where multiple neural experts specialize on different tasks or input domains; core to SONA's routing efficiency and modularity.
- **Relation:** MoA is the neural basis enabling modular, scalable routing for AI agents and memory retrieval patterns.
- **Code:** Discussed alongside SONA and integrated into neural packages `[v3/implementation/adrs/ADR-STATUS-SUMMARY.md:5-10]()`.

Sources: `[v3/implementation/adrs/ADR-STATUS-SUMMARY.md:5-10]()`

### ReasoningBank
An internal store in Ruflo for learned reasoning patterns, actuation scripts, and historic agent interactions supporting iterative intelligence and experience recall.
- **Function:** Stores distilled learned "patterns" and their quality metrics, enabling recall-based reasoning augmentation.
- **Code:** Intelligence and learning subsystems employing ReasoningBank are exposed via `@claude-flow/memory` and its intelligence modules `[v3/@claude-flow/cli/src/memory/intelligence.ts:1-100]()`.

Sources: `[v3/@claude-flow/cli/src/memory/intelligence.ts:1-100]()`

### AgentDB
A customized vector database backend specialized for AI agent memory, built on a multi-tier persistent HNSW index with hybrid SQLite fallback.
- **Purpose:** Stores agent memory vectors with provenance, search, and recall functionalities.
- **Implementation:** Supports hybrid retrieval including BM25-weighted text and vector similarity.
- **Code:** Implemented via the third-party `agentdb` package integrated into memory services `[package.json:21-21]()`, `[v3/@claude-flow/memory/index.ts:15-70]()`.

Sources: `[package.json:21-21]()`, `[v3/@claude-flow/memory/index.ts:15-70]()`

### ContinueGate
A governance and safety control plane that validates agent continuation actions against predefined policies and adversarial detection strategies.
- **Role:** Acts as a runtime policy enforcement checkpoint for safety-critical agent workflows.
- **Implementation:** Provides mutation guards and attestation logs to maintain chain-of-trust.
- **Code:** Part of the `@claude-flow/guidance` package with MCP tools for runtime validation `[v3/@claude-flow/guidance/src/generators/continue-gate.ts:1-50]()`.

Sources: `[v3/@claude-flow/guidance/src/generators/continue-gate.ts:1-50]()`

### MetaHarness
The agent execution framework layer wrapping Claude Code and Codex models to provide operational tooling: memory access, sandbox environment, looping, plan validation, and code ownership.
- **Features:** Provides harness fit evaluation and genome tracking of runtime agent capabilities.
- **Code:** MetaHarness' core agents and control logic appear as specialized agents in the Ruflo swarm with helpers under `.claude/helpers/harness/*.mjs` and CLI commands in `v3/@claude-flow/cli/src/agents/metaharness/` `[plugins/ruflo-metaharness/scripts/_harness.mjs:1-250]()`.

Sources: `[plugins/ruflo-metaharness/scripts/_harness.mjs:1-250]()`

### Genome
A snapshot of agent configuration, control flags, and capability fingerprints used to track harness fit and agent specialized behavior.
- **Purpose:** Tracks agent state evolution and enables refined swarm orchestration.
- **Code:** Managed within the MetaHarness plugin with CLI commands like `score` and `genome` that assess agent health and capability drift `[plugins/ruflo-metaharness/scripts/genome.mjs:1-113]()`.

Sources: `[plugins/ruflo-metaharness/scripts/genome.mjs:1-113]()`

### Harness Fit
A metric indicating how well an agent’s runtime context matches its intended genome configuration and capability expectations.
- **Implication:** Poor fit may trigger degraded mode or sandbox fallback.
- **Code Reference:** Calculated and audited in MetaHarness CLI tools and scripts `[plugins/ruflo-metaharness/scripts/harness-fit.mjs:1-100]()`.

Sources: `[plugins/ruflo-metaharness/scripts/harness-fit.mjs:1-100]()`

### Witness
A cryptographically verifiable record (manifest) verifying exact files, code markers, and signatures for Ruflo components to guarantee integrity and trust.
- **System:** Implemented via the `ruflo-witness/v1` attestation system ensuring that source and binary code are untampered.
- **Code:** Includes JSON witness manifests and verification utilities in `ruflo-core` `[v3/@claude-flow/cli/src/security/witness.ts:1-120]()`.

Sources: `[v3/@claude-flow/cli/src/security/witness.ts:1-120]()`

### Mods
Hooked functions and plugins that apply modulations on agent operations for routing, cost tracking, trust enforcement, policy application, and telemetry.
- **System:** Mods are defined as function hooks under `ruflo-mods` plugin per ADR-404.
- **Usage:** Installed/applied via CLI mods commands; mod handlers reside in `v3/@claude-flow/cli/src/mods/` `[v3/@claude-flow/cli/src/mods/index.ts:1-60]()`.

Sources: `[v3/@claude-flow/cli/src/mods/index.ts:1-60]()`

### Claims
A coordination ledger system using claims, claim-service, and claims-store to attest multi-agent interactions, authorization, and event provenance.
- **Role:** Enables distributed trust and access control across federated agents and tasks.
- **Code:** Claims MCP tools and CLI commands implement this as immutable event logs, referenced in `@claude-flow/claims` plugin `[v3/@claude-flow/claims/src/index.ts:1-79]()`.

Sources: `[v3/@claude-flow/claims/src/index.ts:1-79]()`

### NIP-98
A Nostr protocol specification for encrypted direct messages relevant for Ruflo’s federation and peer-to-peer communication layers.
- **Role:** Enables secure federation messaging and lightweight pub/sub semantics using cryptography.
- **Code:** Referenced in agent federation transport implemented in the plugin `@claude-flow/plugin-agent-federation` `[v3/@claude-flow/plugin-agent-federation/src/nips.ts:10-45]()`.

Sources: `[v3/@claude-flow/plugin-agent-federation/src/nips.ts:10-45]()`

### Seraphina
A federation coordination protocol component facilitating relay-based data routing with authorization and access control in Ruflo’s distributed swarm environment.
- **Function:** Coordinates federation joins and distributed state synchronization.
- **Code:** Implemented within federation plugins, esp. `ruflo-x-federation` and coordination relay services `[v3/@claude-flow/plugin-agent-federation/src/coordinator.ts:1-150]()`.

Sources: `[v3/@claude-flow/plugin-agent-federation/src/coordinator.ts:1-150]()`

### Dream Cycle
A nightly research iteration process where SOTA AI findings and performance improvements are logged, reviewed, and absorbed into Ruflo’s ADRs and benchmarks.
- **Process:** Produces security reports, performance updates, and learning milestones that inform ADR records and build pipelines.
- **Code:** Documented in `v3/docs/dream-cycle/*.md` and invoked by background workers `[v3/@claude-flow/cli/src/init/dream-cycle.ts:1-35]()`.

Sources: `[v3/@claude-flow/cli/src/init/dream-cycle.ts:1-35]()`

### EWC++ (Elastic Weight Consolidation++)
An enhanced learning consolidation mechanism that prevents catastrophic forgetting by selectively preserving learned parameters during incremental updates.
- **Applied in:** Ruflo’s SONA and neural learning modules to maintain long-term knowledge.
- **Code:** Referenced in SONA code and ADR status `[v3/implementation/adrs/ADR-STATUS-SUMMARY.md:5-6]()`.

Sources: `[v3/implementation/adrs/ADR-STATUS-SUMMARY.md:5-6]()`

### HNSW (Hierarchical Navigable Small World)
A graph-based approximate nearest neighbor search algorithm employed for fast vector retrieval in AgentDB and RuVector integrations.
- **Benefits:** Achieves 150x-12,500x speedups over brute force for embedding lookups.
- **Code:** Wrapped in `agentdb` and memory backends, configured in memory resolution layers `[v3/@claude-flow/memory/src/hnsw.ts:1-90]()`.

Sources: `[v3/@claude-flow/memory/src/hnsw.ts:1-90]()`

### ADR (Architecture Decision Record)
Formal documentation of architectural choices affecting Ruflo design patterns (e.g., ADR-051 for infinite context, ADR-404 for mods).
- **Location:** ADR markdown files are under `v3/docs/adr` with implementations under `v3/implementation/adrs/`.
- **Usage:** Referenced throughout for design decisions in memory, orchestration, governance, and neural architecture.
- **Example:** ADR-051 covers infinite context, memory compaction, and archiving `[v3/docs/adr/ADR-051-infinite-context.md]()`.

Sources: `[v3/docs/adr/ADR-051-infinite-context.md]()`

### OIA Audit (Open-Integrity Assurance Audit)
A comprehensive audit process combining security scanning, policy enforcement, and attestation verification, supporting compliance frameworks.
- **Implementation:** Facilitated by `ruflo-metaharness` plugin auditing tools including MCP commands for `oia-audit`.
- **Code:** Audit scripts and CLI handlers in `plugins/ruflo-metaharness/scripts/oia-audit.mjs` `[plugins/ruflo-metaharness/scripts/oia-audit.mjs:1-238]()`.

Sources: `[plugins/ruflo-metaharness/scripts/oia-audit.mjs:1-238]()`

### Hive-Mind
A coordination mode that binds multiple agents into a fault-tolerant cluster using consensus protocols (Raft) and shared memory namespaces.
- **Function:** Runs workflow orchestration with state synchronization and fail-over capabilities.
- **Code:** Managed via MCP swarm commands, swarm initialization, and swarm message bus under `@claude-flow/mcp` tools `[v3/@claude-flow/mcp/src/tools/swarm.ts:1-150]()`.

Sources: `[v3/@claude-flow/mcp/src/tools/swarm.ts:1-150]()`

### Swarm Topology
Network arrangement of agents within a swarm. Ruflo supports:
- **Hierarchical:** Leader-follower layers for orchestration [default recommended].
- **Mesh:** Peer-to-peer non-hierarchical connectivity.
- **Ring:** Circular linked agents.
- **Star:** Central coordinator with spokes.
- **Code:** Configuration found in `settings.json` and enforced in MCP `swarm_init` tool `[v3/@claude-flow/cli/src/init/settings-generator.ts:115-130]()`.

Sources: `[v3/@claude-flow/cli/src/init/settings-generator.ts:115-130]()`

### provenanceType
Enumerations used to tag provenance metadata for memory entries, claims, and event logs specifying their origin, trust level, or source system.
- **Role:** Enables filtering or gating of recalled memories or claims based on origin for security and compliance.
- **Code:** Defined in memory and claim schemas `[v3/@claude-flow/memory/src/types.ts:30-75]()`.

Sources: `[v3/@claude-flow/memory/src/types.ts:30-75]()`

### Degraded Mode
A fallback runtime state triggered when agents do not fit their harness genome properly or when resource constraints impede full operation.
- **Behavior:** Agents run with limited capabilities, isolation, or reduced memory access, to maintain safety and system stability.
- **Code:** Mode handling is part of MetaHarness and swarm oversight with fallbacks in agent runtime `[plugins/ruflo-metaharness/scripts/_harness.mjs:50-110]()`.

Sources: `[plugins/ruflo-metaharness/scripts/_harness.mjs:50-110]()`

---

## System Architecture Mapping

### Natural Language Space to Code Entity Map for Core Ruflo Concepts

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Swarm"]
        B["AgentDB Memory"]
        C["Self-Optimizing Neural Architecture (SONA)"]
        D["MetaHarness & Harness Fit"]
        E["Claims Ledger & Witness Verification"]
    end

    subgraph "Code Entity Space"
        A1["v3/@claude-flow/mcp/src/tools/swarm.ts"]
        B1["@claude-flow/memory Service + AgentDB Backend"]
        C1["@ruvector/sona Neural Router"]
        D1["plugins/ruflo-metaharness/scripts/_harness.mjs"]
        E1["@claude-flow/claims/src/claim-service.ts + ruflo-witness"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1
```

Sources: `[v3/@claude-flow/mcp/src/tools/swarm.ts:1-150]()`, `[v3/@claude-flow/memory/index.ts:1-120]()`, `[v3/implementation/adrs/ADR-STATUS-SUMMARY.md:170-180]()`, `[plugins/ruflo-metaharness/scripts/_harness.mjs:1-150]()`, `[v3/@claude-flow/claims/src/claim-service.ts:1-120]`, `[v3/@claude-flow/cli/src/security/witness.ts:1-120]()`.

### Natural Language Space to Implementation Layer: Memory & Learning Pipeline

```mermaid
graph TD
    subgraph "Natural Language Terminology"
        M["Memory Store (AgentDB + SQLite)"]
        S["SONA Learning & Routing"]
        R["ReasoningBank & Pattern Storage"]
        E["EWC++ Consolidation"]
        P["Provenance & Claims"]
    end

    subgraph "Implementation Modules"
        M1["@claude-flow/memory/MemoryService"]
        S1["@ruvector/sona Neural Router"]
        R1["@claude-flow/cli/src/memory/intelligence.ts"]
        E1["EWC++ module (Implied in SONA)"]
        P1["@claude-flow/claims/ClaimsService"]
    end

    M --> M1
    S --> S1
    R --> R1
    E --> E1
    P --> P1
```

Sources: `[v3/@claude-flow/memory/index.ts:10-80]()`, `[package.json:105-105]()`, `[v3/@claude-flow/cli/src/memory/intelligence.ts:1-100]()`, `[v3/@claude-flow/claims/src/index.ts:1-79]()`.

---

## Summary Table of Key Terms and Locations

| Term | Description | Code Reference |
|-------|-----------------|----------------|
| **RVF** | Append-only event log format for coordination | `[v3/@claude-flow/shared/src/rvf-event-log.ts:1-200]()` |
| **RVFA** | Self-contained distribution bundle (RuVector Format Appliance) | `[ruflo/scripts/package-rvf.sh]()` |
| **SONA** | Neural routing and learning system | `[package.json:105-105]()`, `[v3/implementation/adrs/ADR-STATUS-SUMMARY.md]()` |
| **MoA** | Mixture of Experts neural architecture | `[v3/implementation/adrs/ADR-STATUS-SUMMARY.md]()` |
| **ReasoningBank** | Learned pattern store for reasoning recall | `[v3/@claude-flow/cli/src/memory/intelligence.ts]()` |
| **AgentDB** | Vector memory backend with HNSW + SQLite | `[v3/@claude-flow/memory/index.ts]()` |
| **ContinueGate** | Governance and validation control plane for agent continuation | `[v3/@claude-flow/guidance/src/generators/continue-gate.ts]()` |
| **MetaHarness** | Agent execution harness with memory, sandbox, and controls | `[plugins/ruflo-metaharness/scripts/_harness.mjs]()` |
| **Genome** | Agent capability snapshot for harness fit | `[plugins/ruflo-metaharness/scripts/genome.mjs]()` |
| **Harness Fit** | Runtime metric of agent environment compliance | `[plugins/ruflo-metaharness/scripts/harness-fit.mjs]()` |
| **Witness** | Cryptographic attestations for source and binary integrity | `[v3/@claude-flow/cli/src/security/witness.ts]()` |
| **Mods** | Dynamic hooked function modifications in agents | `[v3/@claude-flow/cli/src/mods/index.ts]()` |
| **Claims** | Immutable coordination ledger for trust and authorization | `[v3/@claude-flow/claims/src/index.ts]()` |
| **NIP-98** | Nostr encrypted direct messaging protocol | `[v3/@claude-flow/plugin-agent-federation/src/nips.ts]()` |
| **Seraphina** | Federation coordination protocol component | `[v3/@claude-flow/plugin-agent-federation/src/coordinator.ts]()` |
| **Dream Cycle** | Nightly research iteration for continuous improvement | `[v3/@claude-flow/cli/src/init/dream-cycle.ts]()` |
| **EWC++** | Elastic Weight Consolidation++ for neural learning stability | `[v3/implementation/adrs/ADR-STATUS-SUMMARY.md]()` |
| **HNSW** | Algorithm for fast approximate nearest neighbor search | `[v3/@claude-flow/memory/src/hnsw.ts]()` |
| **ADR** | Architecture Decision Records formalizing designs | `[v3/docs/adr/]`, `[v3/implementation/adrs/]` |
| **OIA Audit** | Open-Integrity Assurance auditing system | `[plugins/ruflo-metaharness/scripts/oia-audit.mjs]()` |
| **Hive-Mind** | Consensus-based multi-agent cluster coordination | `[v3/@claude-flow/mcp/src/tools/swarm.ts]()` |
| **Swarm Topology** | Agent network layout patterns | `[v3/@claude-flow/cli/src/init/settings-generator.ts]()` |
| **provenanceType** | Metadata tags for data origin and trust | `[v3/@claude-flow/memory/src/types.ts]()` |
| **Degraded Mode** | Limited operation fallback for poorly fitting agents | `[plugins/ruflo-metaharness/scripts/_harness.mjs]()` |

Sources: `[v3/@claude-flow/cli/src/init/settings-generator.ts:1-140]()`, `[v3/implementation/adrs/ADR-STATUS-SUMMARY.md:5-182]()`, `[v3/@claude-flow/cli/src/memory/intelligence.ts:1-100]()`, `[v3/@claude-flow/memory/src/hnsw.ts:1-90]()`, `[v3/@claude-flow/memory/index.ts:1-120]()`, `[v3/@claude-flow/claims/src/index.ts:1-79]()`, `[plugins/ruflo-metaharness/scripts/_harness.mjs:1-250]()`, `[plugins/ruflo-metaharness/scripts/genome.mjs:1-113]()`, `[plugins/ruflo-metaharness/scripts/oia-audit.mjs:1-238]()`, `[v3/@claude-flow/guidance/src/generators/continue-gate.ts:1-50]()`, `[v3/@claude-flow/plugin-agent-federation/src/nips.ts:10-45]()`, `[v3/@claude-flow/plugin-agent-federation/src/coordinator.ts:1-150]()`, `[v3/@claude-flow/shared/src/rvf-event-log.ts:1-200]()`, `[v3/@claude-flow/cli/src/security/witness.ts:1-120]()`, `[ruflo/package.json:40-40]`, `[package.json:105-105]()`.