<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/LifeOS · page 9 Extended Systems — Arbol, Atlas, Hermes & Sensing · fetched 2026-11-19 -->

# Extended Systems — Arbol, Atlas, Hermes & Sensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LifeOS/References/HermesSidecar.md](LifeOS/References/HermesSidecar.md)

</details>



This page provides an overview of the advanced LifeOS subsystems that extend the core platform. These systems handle cloud execution, infrastructure inventory, agentic sidecar access, and the comprehensive sensory stack. While some components are private infrastructure, they define the architectural pattern for extending LifeOS beyond a local session.

## System Relationships & Data Flow

The following diagram illustrates how the extended systems bridge the gap between the local environment (Code Entity Space) and external/cloud environments.

**Diagram: Extended System Architecture & Entity Mapping**
```mermaid
graph TD
    subgraph "Cloud / Edge (Arbol)"
        A_["A_ (Action Workers)"]
        P_["P_ (Pipeline Workers)"]
        F_["F_ (Flow Orchestrators)"]
        Bunker["Bunker (Security Scanner)"]
    end

    subgraph "Local Daemon (Pulse)"
        Pulse["pulse.ts (Daemon)"]
        AtlasMod["modules/atlas.ts"]
        ConduitMod["modules/conduit.ts"]
        SynapseMod["Synapse (Input Router)"]
    end

    subgraph "Data & State (Cortex/User)"
        AtlasDB["atlas.db (SQLite)"]
        SynapseLedger["Synapse Ledger (D1/Local)"]
        DailyRecord["DailyRecord (JSONL)"]
    end

    subgraph "External Interface (Hermes)"
        Hermes["Hermes (Sidecar Agent)"]
        Policy["Policy.ts (Deny-set)"]
        RenderSoul["RenderSoul.ts"]
    end

    F_ -- "Push State" --> SynapseMod
    Pulse -- "Loads" --> AtlasMod
    AtlasMod -- "Reads" --> AtlasDB
    ConduitMod -- "Generates" --> DailyRecord
    SynapseMod -- "Journals" --> SynapseLedger
    Hermes -- "Mounts (Read-only)" --> Pulse
    Policy -- "Guards" --> Hermes
```
Sources: [LifeOS/Tools/SystemTrees.ts:15-16]()

---

## Arbol — Cloud Execution Layer

Arbol is the "LifeOS running while you sleep." It is a private cloud execution layer built on **Cloudflare Workers** that handles scheduled flows and AI-powered automation at the edge. The `LIFEOS/ARBOL` directory contains its components [LifeOS/Tools/SystemTrees.ts:15]().

### The Three Primitives
Arbol uses a strict hierarchy for composing cloud work:
*   **Actions (`A_`)**: Atomic units of work (e.g., an LLM call or API fetch).
*   **Pipelines (`P_`)**: Chains of actions where output flows sequentially via a Unix-style pipe model.
*   **Flows (`F_`)**: Top-level orchestrators that connect a source to a pipeline on a cron schedule.

Arbol also hosts **Bunker**, an hourly security scanner that performs external hygiene checks (auth boundaries, exposed secrets) on the deployed infrastructure.

For details, see [Arbol — Cloud Execution Layer](#9.1).

Sources: [LifeOS/Tools/SystemTrees.ts:15]()

---

## Atlas — Asset Graph & Infrastructure Inventory

Atlas is a graph-based asset management system that maintains the "current-state" of the ecosystem. It reconciles data from various **Collectors** into a local SQLite database (`atlas.db`). The `LIFEOS/ATLAS` directory houses its implementation [LifeOS/Tools/SystemTrees.ts:15]().

### Collector Architecture
Collectors observe assets from sources of authority:
*   `Cloudflare.ts`: Domains, DNS records, and Workers.
*   `Github.ts`: Repository visibility and metadata via `gh repo list`.
*   `Launchd.ts` / `Systemd.ts`: Local services running on macOS or Linux.
*   `Secrets.ts`: Inventory of credentials and their "blast radius".

Atlas surfaces this data in the Pulse dashboard via the `/atlas` route using a d3-force graph.

For details, see [Atlas — Asset Graph & Infrastructure Inventory](#9.2).

Sources: [LifeOS/Tools/SystemTrees.ts:15]()

---

## Hermes, Codex, Relay & Maestro — Sidecar Interfaces

Hermes is an optional sidecar agent that provides a "second front door" to LifeOS. It mounts the existing LifeOS constitution, identity, and skills, allowing an LLM to interact with the system while adhering to the core platform's rules [LifeOS/References/HermesSidecar.md:3](). The `LIFEOS/HERMES` directory contains its components [LifeOS/Tools/SystemTrees.ts:16]().

### Security Model: "Secrets get used, never seen"
Hermes operates on a security model where tools are executed as subprocesses. The agent receives the *result* of a tool, but the underlying credentials (tokens/keys) never enter the LLM's context.
*   **`Policy.ts`**: Defines the deny-set of sensitive files that the agent is forbidden from accessing.
*   **`RenderSoul.ts`**: Generates the agent's identity (`SOUL.md`) by combining LifeOS constitution and identity files.
*   **`Mount.ts`**: The idempotent installer that syncs the LifeOS environment to the Hermes sidecar and configures the guard plugin [LifeOS/References/HermesSidecar.md:7]().

**Codex** and **Relay** are additional interfaces that provide alternative front doors onto a LifeOS install. Their codebases are located in `LIFEOS/CODEX` and `LIFEOS/RELAY` respectively [LifeOS/Tools/SystemTrees.ts:23-24](). **Maestro** is a `claude.ts` wrapper that integrates the LifeOS system prompt into agents spawned by Maestro.

For details, see [Hermes, Codex, Relay & Maestro — Sidecar Interfaces](#9.3).

Sources: [LifeOS/References/HermesSidecar.md:3-7](), [LifeOS/Tools/SystemTrees.ts:16, 23-24]()

---

## Vigil — Autonomous Watch & Decision Loop

Vigil is an autonomous daemon responsible for continuous watch and decision-making within LifeOS. It implements a core loop that includes liveness checks, advocacy, policy enforcement, and outcome tracking. The `LIFEOS/VIGIL` directory contains its implementation [LifeOS/Tools/SystemTrees.ts:35]().

For details, see [Vigil — Autonomous Watch & Decision Loop](#9.4).

Sources: [LifeOS/Tools/SystemTrees.ts:35]()

---

## Socrates — Question Engine & Scheduled Inquiry

Socrates is the subsystem responsible for generating, routing, and persisting questions within LifeOS. It includes a registry, router, and store for managing inquiries, often on a scheduled basis. Its components are found in `LIFEOS/SOCRATES` [LifeOS/Tools/SystemTrees.ts:20]().

For details, see [Socrates — Question Engine & Scheduled Inquiry](#9.5).

Sources: [LifeOS/Tools/SystemTrees.ts:20]()

---

## Censvs & Statvs — Situational Awareness and State Views

**Censvs** is the subsystem for resolving situational awareness and generating a "census" of the environment. It handles genera, IDs, resolution, and sourcing of live situational data. Its code resides in `LIFEOS/CENSVS` [LifeOS/Tools/SystemTrees.ts:37]().

**Statvs** provides state streams and rewindable views of the system's state. It manages core state, streams, and views, allowing for historical analysis. Its implementation is in `LIFEOS/STATVS` [LifeOS/Tools/SystemTrees.ts:36]().

For details, see [Censvs & Statvs — Situational Awareness and State Views](#9.6).

Sources: [LifeOS/Tools/SystemTrees.ts:36-37]()

---

## Vera & IdealState — Profiling, Scoring and Pursuit

**Vera** is a subsystem focused on profiling, scoring, and enriching data. It includes modules for assessment, enrichment, output generation, schema management, and storage of profiles and scores. Its components are located in `LIFEOS/VERA` [LifeOS/Tools/SystemTrees.ts:21]().

**IdealState** is the engine for modeling desired outcomes, scoring progress towards them, and verifying their achievement. It handles binding, pursuit, recommendations, reconciliation, scoreboards, tiers, and tracking "wants." The `LIFEOS/IDEALSTATE` directory contains its implementation [LifeOS/Tools/SystemTrees.ts:33]().

For details, see [Vera & IdealState — Profiling, Scoring and Pursuit](#9.7).

Sources: [LifeOS/Tools/SystemTrees.ts:21, 33]()

---

## Review — Daily, Weekly & Monthly Self-Review

The **Review** subsystem manages the daily, weekly, and monthly self-review cadence of LifeOS. It is a recommend-only system that writes state under `LIFEOS/USER/REVIEW/`, emits Vigil events, records upgrades, and backs the Pulse `/review` page and `/api/review` endpoints. Its implementation is found in `LIFEOS/REVIEW` [LifeOS/Tools/SystemTrees.ts:38]().

For details, see [Review — Daily, Weekly & Monthly Self-Review](#9.8).

Sources: [LifeOS/Tools/SystemTrees.ts:38]()

---

## Errata — Defect Ledger, Triage & Learning Loop

The **Errata** subsystem is responsible for recording, classifying, and learning from system defects. It provides a CLI front door, manages a store and schema for defects, and includes processes for capture, enrichment, triage, clustering, coverage analysis, mining, recommendations, actions, evaluation, training, auditing, reporting, backfilling, and signal processing. Its components are located in `LIFEOS/ERRATA` [LifeOS/Tools/SystemTrees.ts:39]().

For details, see [Errata — Defect Ledger, Triage & Learning Loop](#9.9).

Sources: [LifeOS/Tools/SystemTrees.ts:39]()

---

## Sensing: Conduit, Feed & Synapse

The sensory stack provides the "current-state" input for the LifeOS Algorithm. It is divided into internal sensing, external sensing, and a unified router.

### Sensory Pipeline Entity Map
**Diagram: Sensory Input & Routing (Code Entities)**
```mermaid
graph LR
    subgraph "Senses (Inputs)"
        Conduit["Conduit (Internal)"]
        Feed["Feed (External)"]
    end

    subgraph "Router (Synapse)"
        SynapseLedger[("Synapse Ledger (D1)")]
        Synapse["Synapse (Router)"]
    end

    subgraph "Store (Cortex)"
        Knowledge["KNOWLEDGE (Markdown)"]
        Work["WORK (Issues)"]
    end

    Conduit -- "events.jsonl" --> Synapse
    Feed -- "Normalized Item" --> Synapse
    Synapse -- "unconditional write" --> SynapseLedger
    Synapse -- "grade & route" --> Knowledge
    Synapse -- "grade & route" --> Work
```
Sources: []()

### Subsystem Roles
*   **Conduit (Internal Sense)**: A local capture layer that records where attention goes (app focus, git commits, terminal sessions) using `launchd` polls and fault-isolated adapters. It generates a `DailyRecord` roll-up.
*   **Feed (External Sense)**: A private intelligence routing engine that monitors the world (RSS, YouTube, Social) and processes items through an AI pipeline (Ingest → Summarize → Rate).
*   **Synapse (The Router)**: The central intake for all signals. It ensures every input is journaled in the **Synapse Ledger** (write-ahead journal) before being graded against **TELOS** and routed to Cortex.

Sources: []()

---

