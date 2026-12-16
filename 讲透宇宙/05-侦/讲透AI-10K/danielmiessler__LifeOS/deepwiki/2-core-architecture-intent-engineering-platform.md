<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/LifeOS · page 2 Core Architecture — Intent Engineering Platform · fetched 2026-11-19 -->

# Core Architecture — Intent Engineering Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LifeOS/install/CLAUDE.template.md](LifeOS/install/CLAUDE.template.md)
- [LifeOS/install/LIFEOS/ALGORITHM/AlgorithmReference.md](LifeOS/install/LIFEOS/ALGORITHM/AlgorithmReference.md)

</details>



LifeOS is an **intent engineering platform** designed to move a user from their **current state** to their **ideal state** through verifiable iteration [LifeOS/install/LIFEOS/DOCUMENTATION/CoreComponents.md:12-13](). Unlike traditional AI assistants that focus purely on execution (the "how"), LifeOS focuses on the "what"—capturing and conveying the user's ultimate intent into every task and verifying the output against it [LifeOS/install/LIFEOS/DOCUMENTATION/LifeOs/LifeOsThesis.md:18-20]().

This page provides a high-level internal architecture overview. For deeper technical specifics, refer to the child pages:
- The Algorithm: [The Algorithm — v8.45.0 Thinking System](#2.1)()
- The ISA: [The ISA — Ideal State Artifact](#2.2)()
- Constitutional Layer: [CLAUDE.md & System Prompt — Constitutional Layer](#2.3)()
- Configuration: [Configuration System](#2.4)()

---

## The Intent Engineering Thesis

The core problem LifeOS addresses is the "Intent Problem": models are excellent at execution but starved for direction [LifeOS/install/LIFEOS/DOCUMENTATION/LifeOs/LifeOsThesis.md:30-34](). LifeOS provides the infrastructure to ensure every prompt carries the weight of the user's mission and specific task goals.

*   **Current State:** Derived from memory, observations, and data [LifeOS/install/LIFEOS/DOCUMENTATION/LifeOs/LifeOsThesis.md:36-36]().
*   **Ideal State:** Articulated via **TELOS** (durable intent) and **ISAs** (task-specific intent) [LifeOS/install/LIFEOS/DOCUMENTATION/LifeOs/LifeOsThesis.md:36-38]().
*   **The Hill-Climb:** The process of reducing the gap between these states using the **Algorithm** [LifeOS/install/LIFEOS/ALGORITHM/AlgorithmReference.md:7-9]().
*   **Euphoric Surprise:** The target metric—a result so superior it exceeds expectations [LifeOS/install/LIFEOS/DOCUMENTATION/CoreComponents.md:42-46]().

### Intent Engineering Flow: Concept to Code
The following diagram illustrates how natural language intent is transformed into verifiable code entities and artifacts within the system.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserMissionValues"]
        B["TaskRequest"]
    end

    subgraph "CodeEntitySpace"
        C["PRINCIPAL_TELOS.md"]
        D["ISA.md"]
        E["ISC"]
        F["AlgorithmReference.md"]
        G["VerificationHooks"]
    end

    A -->|"Interview.md"| C
    B -->|"Algorithm Init"| D
    C -->|"Context Injection"| F
    D -->|"Contains"| E
    E -->|"Test Harness"| G
    F -->|"Iterates"| D
    G -->|"Validates"| F
```
Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/LifeOs/LifeOsThesis.md:30-44](), [LifeOS/install/LIFEOS/DOCUMENTATION/CoreComponents.md:54-64](), [LifeOS/install/LIFEOS/ALGORITHM/AlgorithmReference.md:7-9]()

---

## System / User Boundary (The Four Zones)

LifeOS maintains a strict architectural boundary to ensure the system remains "public-by-construction" while the user's life remains private. The system utilizes a specific directory layout to enforce this separation [LifeOS/install/LIFEOS/DOCUMENTATION/LifeOs/LifeOsSchema.md:14-16]().

| Zone | Description | Example Path |
| :--- | :--- | :--- |
| **SYSTEM** | Public code, documentation, and templates. Zero personal data. | `LIFEOS/ALGORITHM/` [LifeOS/install/LIFEOS/DOCUMENTATION/LifeOs/LifeOsSchema.md:14-15]() |
| **USER** | Private, user-owned data (Identity, TELOS, Secrets). | `LIFEOS/USER/` [LifeOS/install/LIFEOS/DOCUMENTATION/LifeOs/LifeOsSchema.md:14-14]() |
| **MEMORY** | Durable work history and knowledge graph (Cortex). | `LIFEOS/MEMORY/` [LifeOS/install/LIFEOS/DOCUMENTATION/LifeOs/LifeOsSchema.md:14-16]() |
| **RUNTIME** | Ephemeral state and harness-owned caches. | `LIFEOS/RUNTIME/` [LifeOS/install/LIFEOS/DOCUMENTATION/LifeOs/LifeOsSchema.md:14-16]() |

### Physical Boundary Mapping
The system uses tools like `LinkUser.ts` and `ScaffoldUser.ts` to manage the relationship between the system core and user-specific data [LifeOS/install/LIFEOS/DOCUMENTATION/CoreComponents.md:126-126]().

```mermaid
graph LR
    subgraph "SystemTree"
        direction TB
        ROOT["LifeOS"]
        ALGO["ALGORITHM"]
        HOOKS["Hooks"]
        U_DIR["USER"]
        M_DIR["MEMORY"]
    end

    subgraph "UserConfiguration"
        U_IDENTITY["PRINCIPAL_IDENTITY.md"]
        U_TELOS["TELOS"]
        U_CONFIG["LIFEOS_CONFIG.toml"]
    end

    U_DIR --- U_IDENTITY
    U_DIR --- U_TELOS
    U_DIR --- U_CONFIG
    ROOT --- ALGO
    ROOT --- HOOKS
    ROOT --- M_DIR
```
Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/LifeOs/LifeOsSchema.md:13-16](), [LifeOS/install/LIFEOS/DOCUMENTATION/CoreComponents.md:120-130]()

---

## Subsystem Overviews

### [The Algorithm — v8.45.0 Thinking System](#2.1)
The centerpiece of LifeOS. It is a unified thinking system that takes a request, generates a hard-to-vary spec (the ISA), and hill-climbs toward it with verified iteration [LifeOS/install/LIFEOS/DOCUMENTATION/CoreComponents.md:54-58](). Version 8.45.0 utilizes the **Ascent States** model to scale effort based on task complexity. For complete details, see [The Algorithm — v8.45.0 Thinking System](#2.1)().

Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/CoreComponents.md:54-60]()

### [The ISA — Ideal State Artifact](#2.2)
The ISA is the central primitive of the system. It is a single document that captures what "done" looks like as verifiable criteria (ISC) [LifeOS/install/LIFEOS/DOCUMENTATION/CoreComponents.md:66-70](). It serves as a product spec, a test harness, and the system of record for a task. For complete details, see [The ISA — Ideal State Artifact](#2.2)().

Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/CoreComponents.md:65-75]()

### [CLAUDE.md & System Prompt — Constitutional Layer](#2.3)
The constitutional layer defines the operational rules and routing for the system.
*   **CLAUDE.md**: Acts as the routing table and entry point for `@-imports` and operational instructions [LifeOS/install/CLAUDE.template.md:15-20]().
*   **LIFEOS_SYSTEM_PROMPT.md**: Contains the non-negotiable behavioral rules [LifeOS/install/CLAUDE.template.md:17-18]().
For complete details, see [CLAUDE.md & System Prompt — Constitutional Layer](#2.3)().

Sources: [LifeOS/install/CLAUDE.template.md:15-25]()

### [Configuration System](#2.4)
LifeOS uses a tiered configuration model managed by generation tools.
*   **settings.json**: The runtime aggregate of system and user overlays.
*   **LIFEOS_CONFIG.toml**: Stores credentials and platform-specific settings [LifeOS/install/LIFEOS/DOCUMENTATION/LifeosSystemArchitecture.md:60-60]().
For complete details, see [Configuration System](#2.4)().

Sources: [LifeOS/install/LIFEOS/DOCUMENTATION/LifeosSystemArchitecture.md:55-65]()

---

