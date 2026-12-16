<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/LifeOS · page 1 PAI Overview — The Life Operating System · fetched 2026-11-19 -->

# PAI Overview — The Life Operating System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [LifeOS/GETTING-STARTED.md](LifeOS/GETTING-STARTED.md)
- [LifeOS/SKILL.md](LifeOS/SKILL.md)

</details>



LifeOS is a comprehensive, file-system-based "Life Operating System" designed to move a user from their **current state** to their **ideal state** through **intent engineering**. It centralizes identity, memory, and specialized capabilities into a unified architecture that spans from local terminal sessions to an always-on background daemon.

The core thesis is that an AI should not be a stateless chat box, but a continuous entity that captures high-level human intent (TELOS), maintains an "Ideal State" for all tasks (ISA), and executes complex workflows through a rigorous, multi-phase algorithm.

**Current Version:** LifeOS v8.761.0 | Algorithm v8.45.0 | Cortex (Memory) v8.4.0
Sources: [LifeOS/SKILL.md:1-12](), [LifeOS/GETTING-STARTED.md:1-11]()

## The Three-Layer Architecture

LifeOS is structured into three primary functional layers that bridge the gap between high-level human intent and low-level code execution.

### 1. The LifeOS Layer (The Brain)
The framework layer that defines *how* the AI thinks and behaves. This includes the constitutional layer—system prompts and `CLAUDE.md`—which dictates behavioral boundaries and **The Algorithm**, a thinking system that uses verifiable iteration to close the gap between current and ideal states.
Sources: [LifeOS/SKILL.md:14-26](), [LifeOS/GETTING-STARTED.md:5-17]()

### 2. The Pulse Layer (The Heart & Body)
Pulse is the unified daemon and observability surface. Running as a background Bun process on port `31337`, it provides:
*   **The Life Dashboard:** A web interface for visualizing health, finances, and goals.
*   **Voice & DA Identity:** The "Digital Assistant" (DA) persona, powered by ElevenLabs for vocal notifications.
*   **Event Pipeline:** A system for logging tool activity and life events to JSONL for long-term memory.
Sources: [LifeOS/GETTING-STARTED.md:55-63](), [LifeOS/SKILL.md:34-34]()

### 3. The DA Layer (The Hands)
The **Digital Assistant** is the primary interface the user interacts with. It utilizes **Skills**—self-activating, composable units of domain expertise (e.g., Research, Coding, Finance)—to perform work. Each skill typically wraps deterministic code in a natural-language trigger.
Sources: [LifeOS/SKILL.md:10-12](), [LifeOS/SKILL.md:29-37]()

## System Bridge Diagrams

### Intent to Entity Mapping
This diagram illustrates how conceptual "Life OS" intents map to specific code entities and directories, bridging Natural Language Space to Code Entity Space.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A[""Move me toward my goals""]
        B[""Install a new capability""]
        C[""Check my system health""]
    end

    subgraph ConstitutionalLayer["Constitutional Layer"]
        SYS["LIFEOS_SYSTEM_PROMPT.md"]
        CMD["CLAUDE.md"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ALGO["Algorithm v8.45.0"]
        PULSE["Pulse Daemon (Bun :31337)"]
        SKILL["SKILL.md / src/"]
        ISA["ISA.md (Ideal State Artifact)"]
    end

    subgraph StorageAndIdentity["Storage & Identity"]
        CORTEX["MEMORY/ (Cortex v8.4.0)"]
        TELOS["USER/TELOS/"]
        SYNAPSE["Synapse (Input Router)"]
        CONFIG["settings.json / LIFEOS_CONFIG.toml"]
    end

    A --> CMD
    B --> SKILL
    C --> PULSE
    
    CMD --> ALGO
    ALGO --> ISA
    PULSE --> TELOS
    SKILL --> CORTEX
    SYNAPSE --> CORTEX
    ALGO -.-> CONFIG
```
Sources: [LifeOS/SKILL.md:10-38](), [LifeOS/GETTING-STARTED.md:7-23]()

### Deployment & Lifecycle Bridge
How the installation tools transition the system from a repository to a live environment, mapping deployment binaries to target runtimes.

```mermaid
graph LR
    subgraph SourceRepository["Source Repository"]
        INST["INSTALL.md"]
        CORE["install/LIFEOS/"]
        TOOL["Tools/DeployCore.ts"]
    end

    subgraph DeploymentEngine["Deployment Engine"]
        DET["DetectEnv.ts"]
        DCORE["DeployCore.ts --apply"]
        SUSR["ScaffoldUser.ts --apply"]
        ACT["ActivateImports.ts --apply"]
        DOCTOR["Doctor.ts"]
    end

    subgraph TargetRuntimeEnvironment["Target Runtime Environment"]
        CONF["~/.claude/ (Config Root)"]
        USER["USER/ (Personal Tree)"]
        HOOK["settings.json (Hooks Wired)"]
        ALIAS["lifeos alias (with System Prompt)"]
    end

    INST --> DET
    DET --> DCORE
    DCORE --> CONF
    SUSR --> USER
    ACT --> HOOK
    DCORE --> ALIAS
    HOOK --> DOCTOR
```
Sources: [LifeOS/SKILL.md:41-46](), [LifeOS/GETTING-STARTED.md:10-25]()

---

## Core Components

### The Algorithm & ISA
The Algorithm is the fundamental logic loop. It ensures every task begins by defining an **Ideal State Artifact (ISA)**—a document that captures what "done" looks like as verifiable criteria (ISCs).
*   For details, see **[The Algorithm — v8.45.0 Thinking System](#2.1)** and **[The ISA — Ideal State Artifact](#2.2)**.
Sources: [LifeOS/SKILL.md:10-18]()

### The Pulse Daemon
Pulse is the "always-on" component. It manages background services (Voice, Hooks, Worker) and serves the dashboard. It provides the visible surface for monitoring current vs. ideal state.
*   For details, see **[Pulse — The Life Dashboard & Unified Daemon](#3)**.
Sources: [LifeOS/GETTING-STARTED.md:55-63](), [LifeOS/SKILL.md:34-34]()

### Cortex & Synapse
Cortex is the tiered knowledge archive. Synapse serves as the input router, grading signals against TELOS before committing them to the Cortex ledger.
*   For details, see **[Cortex — The Memory System](#5)** and **[Synapse — Input Router & Amber Ledger](#5.3)**.
Sources: [LifeOS/SKILL.md:56-56]()

---

## Getting Started & Subsystems

This page serves as the parent for the detailed technical documentation of the LifeOS ecosystem.

*   **[Getting Started — Installation & Configuration](#1.1)**: Step-by-step setup using `INSTALL.md` and the `Tools/` deployment engine.
*   **[Release History & Versioning](#1.2)**: Tracking the evolution of the LifeOS distribution and the `Ledger` system.
*   **[Repository Structure & Developer Tooling](#1.3)**: Layout of `LifeOS/`, `install/`, and CI/CD workflows.
*   **[Documentation Tree & Architecture Docs](#1.4)**: The `LIFEOS/DOCUMENTATION/` tree and CLAUDE.md doc routing.
*   **[Core Architecture — Intent Engineering Platform](#2)**: Deep dive into the Algorithm, ISA, and the constitutional layer.
*   **[Pulse — The Life Dashboard & Unified Daemon](#3)**: The background daemon, voice system, and observability routes.
*   **[Hook System — Event-Driven Automation](#4)**: Lifecycle interception and the security pipeline.
*   **[Cortex — The Memory System](#5)**: Tiered storage (Hot-layer/Knowledge), work tracking, and input routing via Synapse.
*   **[Skills System](#6)**: Composable domain units, Agent composition, and the skill catalog.
*   **[User Context & Identity](#7)**: Principal Identity, the TELOS framework, and DA personality.
*   **[Security, Privacy & Release Tooling](#8)**: Containment zones, Shadow Release pipeline, and the Arbol scanner.
*   **[Extended Systems — Arbol, Atlas, Hermes & Sensing](#9)**: Cloud execution, asset graphs, and sidecar interfaces.
*   **[Testing, Quality & Writing Standards](#10)**: Bun testing doctrine and AI writing pattern detection.
*   **[Routing, Evaluation & Verification](#11)**: Model-routing, Assay evaluation engine, and inference detection.
*   **[Glossary](#12)**: Definitions of domain-specific terms and code pointers.

Sources: [LifeOS/SKILL.md:27-46](), [LifeOS/GETTING-STARTED.md:1-27]()

---

