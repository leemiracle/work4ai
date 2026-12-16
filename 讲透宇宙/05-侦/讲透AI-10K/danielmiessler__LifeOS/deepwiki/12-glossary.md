<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/LifeOS · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LifeOS/SKILL.md](LifeOS/SKILL.md)
- [LifeOS/install/LIFEOS/ALGORITHM/AlgorithmReference.md](LifeOS/install/LIFEOS/ALGORITHM/AlgorithmReference.md)

</details>



This page provides technical definitions for LifeOS-specific terminology, architectural concepts, and domain-specific abbreviations. It serves as the canonical reference for onboarding engineers to understand how natural language concepts map to specific code entities, file structures, and data models across the platform.

## Core Concepts & Terminology

| Term | Definition | Canonical Reference |
| :--- | :--- | :--- |
| **LifeOS** | The Life Operating System. An intent engineering platform designed to move a principal from current state to ideal state. | [LifeOS/SKILL.md:10]() |
| **DA** | Digital Assistant. The primary interface to LifeOS, possessing a specific voice and personality defined in configuration. | [LifeOS/SKILL.md:53]() |
| **Principal** | The human user who owns and operates the LifeOS instance. | [LifeOS/SKILL.md:53]() |
| **Pulse** | The always-on background daemon and dashboard that serves as the visible surface of the OS. | [LifeOS/SKILL.md:10]() |
| **ISA** | Ideal State Artifact. The central primitive of LifeOS; a document articulating "done" for any task or project as testable claims. | [LifeOS/install/LIFEOS/ALGORITHM/AlgorithmReference.md:7]() |
| **ISC** | Ideal State Criteria. Atomic, verifiable claims within an ISA that define success and name their falsifier. | [LifeOS/install/LIFEOS/ALGORITHM/AlgorithmReference.md:7]() |
| **The Algorithm** | The unified thinking system that pursues ISAs via conjecture and refutation, scaling its effort dynamically. | [LifeOS/install/LIFEOS/ALGORITHM/AlgorithmReference.md:1-3]() |
| **Cortex** | The LifeOS memory system. The durable store of hot facts, typed knowledge graphs, learnings, and work history. | |
| **Synapse** | The LifeOS input router. Grades and routes signals (URLs, feeds, thoughts) into the memory system. | |
| **TELOS** | The durable intent store (Mission, Goals, Beliefs) that frames every system recommendation against the principal's actual life. | [LifeOS/SKILL.md:54]() |
| **Atlas** | The graph-based asset management system tracking domains, servers, apps, accounts, and infrastructure. | |
| **Arbol** | The execution layer composed of Unix-like units (Actions, Pipelines, Flows) for background automation. | |
| **Bunker** | The universal application harness providing data backups, deploys, uptime checks, and a security plane. | [LifeOS/install/LIFEOS/ALGORITHM/AlgorithmReference.md:9]() |

Sources: [LifeOS/SKILL.md:10-54](), [LifeOS/install/LIFEOS/ALGORITHM/AlgorithmReference.md:1-9]()

---

## Architectural Mapping: Natural Language to Code

The following diagram bridges high-level LifeOS concepts to the specific files and data structures that implement them.

### System Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        A["Digital Assistant (DA)"]
        B["The Algorithm"]
        C["Cortex (Memory System)"]
        D["Atlas (Asset Inventory)"]
        E["Synapse (Input Routing)"]
        F["TELOS (Intent Store)"]
        G["Pulse (Dashboard/Daemon)"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        A1["USER/CONFIG/LIFEOS_CONFIG.toml"]
        B1["ALGORITHM/AlgorithmReference.md"]
        B2["hooks/AlgorithmNudge.hook.ts"]
        C1["MEMORY/"]
        C2["CORTEX_INDEX_POLICY.json"]
        D1["Atlas.ts"]
        D2["atlas.db"]
        E1["Synapse.ts"]
        F1["USER/TELOS/"]
        F2["USER/PRINCIPAL/PRINCIPAL_IDENTITY.md"]
        G1["Tools/PulseHealth.ts"]
        G2["LIFEOS_STATE.json"]
    end

    A ---> A1
    B ---> B1
    B ---> B2
    C ---> C1
    C ---> C2
    D ---> D1
    D ---> D2
    E ---> E1
    F ---> F1
    F ---> F2
    G ---> G1
    G ---> G2
```
Sources: [LifeOS/SKILL.md:10-54](), [LifeOS/install/LIFEOS/ALGORITHM/AlgorithmReference.md:1-38]()

---

## Data Flow: Current State to Ideal State

This sequence diagram illustrates how the core thinking engine resolves a principal's intent into verified execution.

```mermaid
sequenceDiagram
    participant P as "Principal"
    participant A as "Algorithm"
    participant I as "ISA"
    participant C as "Cortex"
    participant T as "Skills"
    participant H as "hooks/AlgorithmNudge.hook.ts"

    P->>A: "Intent / Task Request"
    A->>C: "Retrieve Context"
    A->>I: "Initialize Ideal State Artifact"
    loop "General Hill Climbing"
        A->>H: "Fire Always-On Nudges"
        H-->>A: "Nudge Outcomes"
        A->>T: "Execute Domain Skill"
        T-->>A: "Evidence / Output"
        A->>I: "Verify Criteria (ISC)"
    end
    I-->>P: "Ideal State Reached"
    A->>C: "Consolidate Learnings"
```
Sources: [LifeOS/install/LIFEOS/ALGORITHM/AlgorithmReference.md:7-18]()

---

## Domain-Specific Terms & Abbreviations

*   **AS3**: Level 3 Assistant in the LifeOS Maturity Model, defined as a persistent, goal-aware system acting as the primary interface.
*   **Ascent States**: The named and colored run states of an Algorithm execution, mirrored across the Kitty tab, status line, Pulse dashboard, and ISA HTML mirror. Derived by `deriveAscent()` in `LIFEOS/TOOLS/ascent.ts`. [LifeOS/install/LIFEOS/ALGORITHM/AlgorithmReference.md:36-38]()
*   **Euphoric Surprise**: The target quality metric for Algorithm runs, defined as an outcome rated 9 or 10 where the result exceeds expectations.
*   **Freshness (`pai-freshness-v1`)**: The canonical convention for tracking recency and metadata across constitutional files using frontmatter keys like `last_updated` and `convention`.
*   **Hard-to-Vary**: A standard for Ideal State Criteria where every structural component of a claim is load-bearing and falsifiable. [LifeOS/install/LIFEOS/ALGORITHM/AlgorithmReference.md:7]()
*   **Ledger**: The change-tracking and versioning subsystem that records system edits across Major, Feature, and Patch tiers.
*   **RenameMap**: The machine-readable migration manifest (`RenameMap.json`) that governs token sweeps, branding transitions, and boundary policies across releases.

### Versioning Scheme (Ledger)
| Level | Meaning | Gate |
| :--- | :--- | :--- |
| **Major** | Breaking or structural architecture change | Human conversation required. |
| **Feature** | Additive capability or module introduction | One-line confirmation. |
| **Patch** | Documentation updates or bug fixes | Auto-applies with notice. |

Sources: [LifeOS/install/LIFEOS/ALGORITHM/AlgorithmReference.md:7-38]()

---

## Subsystems

### Arbol
The cloud execution layer built on Cloudflare Workers. It orchestrates background automation through `Actions`, `Pipelines`, and `Flows`. Naming conventions use `A_`, `P_`, `F_` prefixes for these units.

### Assay
The evaluation engine and judgment layer for fuzzy calls made by the harness. It uses `LIFEOS/ASSAY/Engine.ts` as its core, managing caller registries, budgets, and model-drift reverts. `Assay.ts` handles the runtime aspects, ensuring answers are safe to act on, and logs all calls to `MEMORY/OBSERVABILITY/assay.jsonl`.

### Atlas
The asset graph and infrastructure inventory system. It tracks domains, servers, applications, accounts, and other infrastructure components. Implemented by `Atlas.ts` and stores data in an SQLite database (`atlas.db`).

### Censvs
A subsystem for situational awareness and census resolution. It gathers information about entities (`genera`, `ids`), resolves situations, and provides live views and tools for understanding the current state of the world.

### Codex
A bridge subsystem that provides an alternate front door onto a LifeOS install. It acts as an interface for external systems to interact with LifeOS, offering capabilities like session management and skill catalog access.

### Cortex
The memory system of LifeOS. It serves as the durable store for hot facts, typed knowledge graphs, learnings, and work history. Its structure is defined by `CORTEX_INDEX_POLICY.json`.

### Hermes
A sidecar interface that acts as a second front door to a LifeOS install. It shares the same constitution, identity, and skills as the main LifeOS instance but operates as a separate client. Hermes installations are pinned to reviewed commits and require their own device-code login. It provides a full read mount of the LifeOS tree with credential material blocked in code, and its security guard (`plugin/test_guard.py`) must be verified by evidence.

### Pulse
The unified daemon and dashboard for LifeOS. It is an always-on Bun process typically running on port 31337, providing observability, status updates, and managing crash-isolated modules. It displays the principal's current state versus ideal state. The `Tools/PulseHealth.ts audit` command reports on Pulse's health. [LifeOS/SKILL.md:34]()
Sources: [LifeOS/SKILL.md:10-34]()

### Relay
A bridge subsystem that provides an alternate front door onto a LifeOS install. It consists of bridge, context, host, and worker layers, enabling various interaction patterns with the core LifeOS system.

### Rings
A security subsystem (`Rings.ts`, `policy.ts`) that classifies operations into privilege rings. It works in conjunction with Vigil to enforce policy decisions based on the sensitivity of an operation.

### Router
The subsystem responsible for routing tasks to appropriate models and lanes. It uses `Router.ts`, `lane-model.json`, and `thinking-model.json` to determine the best execution path, considering factors like depth and shape.

### Socrates
The question engine subsystem. It generates, routes, and persists questions within the system, utilizing `Socrates.ts`, a registry, router, and store.

### Statvs
A subsystem for state views and situational awareness. It provides state streams and rewindable views of system state, allowing for historical analysis and understanding of system evolution.

### Vera
A subsystem focused on profiling, scoring, and pursuit of desired outcomes. It assesses, enriches, and profiles data, applying scoring mechanisms to track progress towards ideal states.

### Vigil
The autonomous watch and decision loop daemon. It performs continuous monitoring (`Tick`, `Heartbeat`, `Liveness`), advocates for actions, makes decisions based on policies, and records outcomes. It integrates with various adapters and can be deployed as a worker.

---

## Security & Privacy Infrastructure

*   **Containment Zones**: Logical security boundaries separating system code, user data, runtime state, and memory repositories.
*   **Shadow Release Pipeline**: A two-stage release process incorporating security gates, leak-scan allowlists, and sanitization checks before public distribution.
*   **SystemFileGuard**: Write-time interception layer preventing unauthorized mutations to immutable system files.