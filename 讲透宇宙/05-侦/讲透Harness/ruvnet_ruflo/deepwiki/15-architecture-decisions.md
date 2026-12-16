<!-- source: DeepWiki mcp.deepwiki.com · repo ruvnet/ruflo · page 15 Architecture Decisions · fetched 2026-11-13 -->

# Architecture Decisions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dream-cycles/2026-07-30-performance-sota.md](docs/dream-cycles/2026-07-30-performance-sota.md)
- [v3/docs/adr/ADR-178-dream-cycle-security-vmg-repe-ipi.md](v3/docs/adr/ADR-178-dream-cycle-security-vmg-repe-ipi.md)
- [v3/docs/adr/ADR-333-efficiency-first-orchestration-prehoc-failure-inference.md](v3/docs/adr/ADR-333-efficiency-first-orchestration-prehoc-failure-inference.md)
- [v3/docs/adr/ADR-377-agentdb-retrieval-security.md](v3/docs/adr/ADR-377-agentdb-retrieval-security.md)
- [v3/docs/adr/README.md](v3/docs/adr/README.md)
- [v3/docs/dream-cycle/2026-07-01-security-sota.md](v3/docs/dream-cycle/2026-07-01-security-sota.md)
- [v3/docs/dream-cycle/2026-07-06-security-sota-report.md](v3/docs/dream-cycle/2026-07-06-security-sota-report.md)
- [v3/implementation/adrs/ADR-046-ruflo-rebrand.md](v3/implementation/adrs/ADR-046-ruflo-rebrand.md)

</details>



## Purpose and Scope

This document catalogs the Architecture Decision Records (ADRs) in Ruflo v3, which formally define the system’s foundational design principles. Each ADR records significant architectural choices, the motivations behind them, and their implementation consequences. This page serves as a high-level introduction and index to the ADRs and related research processes.

Detailed technical elaborations and evidence for these decisions are found in the linked child pages. For details, see [ADR Overview](#15.1) for system-wide ADR tracking and compliance tooling; [ADR-051: Infinite Context](#15.2) for an in-depth treatment of context persistence; and [Dream Cycles and Research Ledger](#15.3) for the nightly research process that continuously informs new ADRs.

Sources: [v3/docs/adr/README.md:1-20](), [v3/implementation/adrs/ADR-046-ruflo-rebrand.md:1-30]()

---

## ADR System Overview

Ruflo employs a comprehensive Architecture Decision Record system to ensure transparency and traceability of all major design decisions. The ADRs span core system architecture, memory management, security, worker orchestration, plugin ecosystems, and emerging SOTA capabilities derived from nightly research cycles.

For a complete breakdown of status tracking, compliance checks in CI, and verification tooling, see [ADR Overview](#15.1).

Sources: [v3/docs/adr/README.md:5-48]()

---

## Core Architecture Decisions

The ADRs group into thematic clusters showing the system’s modular and progressive design, linking natural language concepts directly to underlying code architectures:

```mermaid
graph TB
    subgraph "CoreArchitecture"
        ADR001["ADR-001:AgenticFlowAgent"]
        ADR002["ADR-002:DomainDrivenDesign"]
        ADR003["ADR-003:UnifiedSwarmCoordinator"]
        ADR004["ADR-004:PluginArchitecture"]
        ADR005["ADR-005:MCPFirstAPI"]
    end
    
    subgraph "MemoryAndData"
        ADR006["ADR-006:AgentDBAndSQLite"]
        ADR009["ADR-009:HybridMemoryBackend"]
        ADR323["ADR-323:TypedMemoryProvenance"]
        ADR377["ADR-377:AgentDbRetrievalGuard"]
    end
    
    subgraph "IntelligenceAndEfficiency"
        ADR017["ADR-017:RuVectorIntegration"]
        ADR051["ADR-051:InfiniteContextPersistence"]
        ADR333["ADR-333:EfficiencyFirstOrchestration"]
    end
    
    subgraph "SecurityAndWorkers"
        ADR014["ADR-014:BackgroundWorkersSystem"]
        ADR016["ADR-016:CollaborativeClaims"]
        ADR178["ADR-178:VMGAndRepEIPI"]
    end
    
    ADR001 --> ADR003
    ADR002 --> ADR006
    ADR005 --> ADR014
    ADR006 --> ADR051
    ADR017 --> ADR005
    ADR051 --> ADR006
    ADR323 --> ADR006
    ADR333 --> ADR014
    ADR377 --> ADR006
```

Sources: [v3/docs/adr/README.md:7-68](), [v3/implementation/adrs/ADR-046-ruflo-rebrand.md:1-44]()

---

## Key ADR Highlights

### ADR-046: Dual Umbrella — `claude-flow` + `ruflo`
To align with the broader ruv ecosystem and mitigate trademark concerns, Ruflo was introduced as a parallel umbrella npm package and CLI binary alongside `claude-flow`. Both packages share `@claude-flow/cli` as the core execution engine [v3/implementation/adrs/ADR-046-ruflo-rebrand.md:31-45]().

### ADR-333: Efficiency-First Orchestration & Pre-hoc Failure Inference
Extends model routing with pre-task failure risk inference (`v3/@claude-flow/hooks/src/workers/pre-hoc-inference-worker.ts`) and a 2-call self-refinement path, achieving up to 7.4× token reduction on simple tasks [v3/docs/adr/ADR-333-efficiency-first-orchestration-prehoc-failure-inference.md:1-59]().

### ADR-377: AgentDB Retrieval Security Layer
Implements `AgentDbRetrievalGuard` (`v3/@claude-flow/memory/src/agentdb/retrieval-guard.ts`) and `MemoryPoisonForensics` to protect AgentDB against RAG multi-session poisoning and indirect prompt injection [v3/docs/adr/ADR-377-agentdb-retrieval-security.md:38-109]().

Sources: [v3/implementation/adrs/ADR-046-ruflo-rebrand.md:1-55](), [v3/docs/adr/ADR-333-efficiency-first-orchestration-prehoc-failure-inference.md:1-60](), [v3/docs/adr/ADR-377-agentdb-retrieval-security.md:1-110]()

---

## Linking Natural Language Space to Code Entities

### Diagram 1: Mapping System Concepts to Code Artifacts

```mermaid
graph LR
    NLU["NaturalLanguageSpace"] -->|DefinedBy| ADRs["ArchitectureDecisionRecords"]
    ADRs --> ADR046["ADR-046:ruflo-rebrand"]
    ADRs --> ADR333["ADR-333:efficiency-orchestration"]
    ADRs --> ADR377["ADR-377:retrieval-security"]

    ADR046 --> RufloBin["ruflo/bin/ruflo.js"]
    ADR046 --> SharedCli["v3/@claude-flow/cli/bin/cli.js"]
    ADR333 --> PrehocWorker["v3/@claude-flow/hooks/src/workers/pre-hoc-inference-worker.ts"]
    ADR377 --> RetrievalGuard["v3/@claude-flow/memory/src/agentdb/retrieval-guard.ts"]

    RufloBin --> SharedCli
    PrehocWorker --> HookSystem["hooks system dispatch"]
    RetrievalGuard --> AgentDbClient["AgentDbClient.retrieve()"]
```

Sources: [v3/implementation/adrs/ADR-046-ruflo-rebrand.md:35-45](), [v3/docs/adr/ADR-333-efficiency-first-orchestration-prehoc-failure-inference.md:27-38](), [v3/docs/adr/ADR-377-agentdb-retrieval-security.md:42-65]()

---

### Diagram 2: Context Persistence and Memory Governance Architecture

```mermaid
graph TD
    Concept["InfiniteContextAndGovernance"] -->|ImplementedVia| ADR051["ADR-051:InfiniteContext"]
    Concept -->|ImplementedVia| ADR178["ADR-178:VerifiableMemoryGovernance"]

    ADR051 --> CompactionBridge["CompactionBridge"]
    ADR051 --> ContextAutopilot["v3/@claude-flow/hooks/src/hooks/autopilot.ts"]
    ADR178 --> VmgMemoryStore["VmgMemoryStore"]
    ADR178 --> IpiDetector["v3/@claude-flow/security/src/ipi-detector.ts"]

    CompactionBridge --> SqliteBackend["v3/@claude-flow/memory/src/sqlite-backend.ts"]
    VmgMemoryStore --> AgentDbController["AgentDB controller.ts"]
```

Sources: [v3/docs/adr/README.md:7-40](), [v3/docs/adr/ADR-178-dream-cycle-security-vmg-repe-ipi.md:27-82]()

---

## ADR Compliance and Environment Precedence

Ruflo enforces strict environment variable configuration precedence to avoid shadowing and ensure predictable behavior:

```plaintext
CLI flag > ENV var > Config file > Hardcoded default
```

An automated audit verifies that each environment variable affecting behavior also has an associated CLI flag, closing potential gaps that could lead to inconsistent configurations.

Sources: [scripts/audit-env-var-precedence.mjs:1-79]()

---

## Related Child Pages

- **15.1 ADR Overview** — For details, see [ADR Overview](#15.1) covering the full registry, status tracking, and CI compliance verification.
- **15.2 ADR-051: Infinite Context** — For details, see [ADR-051: Infinite Context](#15.2) covering context persistence, compaction bridges, proactive archiving, and autopilot.
- **15.3 Dream Cycles and Research Ledger** — For details, see [Dream Cycles and Research Ledger](#15.3) explaining nightly SOTA research gists, evolutionary ledgers, and how findings generate new ADRs.

Sources: [v3/docs/adr/README.md:1-15]()

---

