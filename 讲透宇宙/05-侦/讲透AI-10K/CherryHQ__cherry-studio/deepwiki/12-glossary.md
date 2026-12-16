<!-- source: DeepWiki mcp.deepwiki.com · repo CherryHQ/cherry-studio · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/gh-create-pr/SKILL.md](.agents/skills/gh-create-pr/SKILL.md)
- [.editorconfig](.editorconfig)
- [.github/ISSUE_TEMPLATE/0_bug_report.yml](.github/ISSUE_TEMPLATE/0_bug_report.yml)
- [.github/ISSUE_TEMPLATE/1_feature_request.yml](.github/ISSUE_TEMPLATE/1_feature_request.yml)
- [.github/ISSUE_TEMPLATE/2_question.yml](.github/ISSUE_TEMPLATE/2_question.yml)
- [.github/ISSUE_TEMPLATE/3_others.yml](.github/ISSUE_TEMPLATE/3_others.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/issue-management.yml](.github/workflows/issue-management.yml)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/main/core/application/README.md](src/main/core/application/README.md)
- [src/main/core/lifecycle/README.md](src/main/core/lifecycle/README.md)

</details>



Cherry Studio is a cross-platform LLM desktop client built with Electron, Vite, and React, licensed under AGPL-3.0 Community and Commercial Enterprise licenses [README.md:37](), [LICENSE:1](). This page defines codebase-specific terms, jargon, and domain concepts used throughout the architecture. It serves as a high-level reference for onboarding engineers to understand how natural language concepts map to specific code entities and implementation patterns.

For foundational platform terms, see [Glossary: Core Architecture Terms](#12.1). For domain-specific AI, agent, and MCP terms, see [Glossary: AI, Agent, and MCP Terms](#12.2).

---

## Core Domain Entities

This section gives an overview of the foundational architectural and domain entities that compose the core system. Each term is linked to the main code artifacts that define or realize it.

| Term | Definition | Code Entity |
| :--- | :--- | :--- |
| **Application** | Top-level orchestrator tying together the lifecycle system and Electron application. | `Application` singleton [src/main/core/application/README.md:37]() |
| **Service Registry** | Central manifest listing all background services bootstrapped at launch. | `serviceRegistry` list [src/main/core/application/README.md:38]() |
| **Lifecycle Manager** | Manages phased bootstrap, shutdown, and lifecycle states of services using topological sorting and lifecycle hooks. | `LifecycleManager` class [src/main/core/lifecycle/README.md:29]() |
| **BaseService** | Abstract base class that provides lifecycle hooks (init, start, stop) and state management for background services. | `BaseService` class [src/main/core/lifecycle/README.md:24]() |
| **Service Container** | IoC (Inversion of Control) container handling dependency injection, conditional activation, and resolution of service dependencies. | `ServiceContainer` class [src/main/core/lifecycle/README.md:27]() |

### Concept to Code Mapping Diagram

This diagram associates high-level natural language concepts around application lifecycle and orchestration with their corresponding code entities to ease navigation and understanding.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A1["Application Launch"]
        A2["Service Orchestration"]
        A3["Dependency Resolution"]
    end

    subgraph "CodeEntitySpace"
        C1["Application.ts"]
        C2["LifecycleManager.ts"]
        C3["ServiceContainer.ts"]
        C4["serviceRegistry.ts"]
    end

    A1 --> C1
    A2 --> C2
    A3 --> C3
    C4 --> C2
    C3 --> C2
```

Sources: [src/main/core/application/README.md:1-41](), [src/main/core/lifecycle/README.md:1-32]()

---

## Technical Jargon & Abbreviations

### Application Infrastructure Terms

- **IPC (Inter-Process Communication)**  
  The communication bridge facilitating messaging between Electron's main process and renderer processes. Central for modular architecture boundary separation.

- **Service Lifecycle**  
  A phased bootstrap system managing service lifetime states such as `Background`, `BeforeReady`, and `WhenReady`. These phases orchestrate service initialization and availability [src/main/core/lifecycle/README.md:3]().

- **Path Registry**  
  A centralized registry enforcing a single source of truth for all filesystem paths accessed from the main process. Use of direct Electron’s `app.getPath()` or ad-hoc path creation is disallowed in favor of this registry [CLAUDE.md:56]().

- **IoC (Inversion of Control)**  
  A dependency injection pattern implemented via the `ServiceContainer` and decorators such as `@Injectable`, allowing modular, testable, and configurable services [src/main/core/lifecycle/README.md:23-27]().

For comprehensive architectural definitions, see [Glossary: Core Architecture Terms](#12.1).

Sources: [src/main/core/lifecycle/README.md:1-32](), [CLAUDE.md:52-56]()

---

## System Components & Services

### Application Startup Flow

This sequence diagram links the natural language understanding of an "application launch" to the actual code execution flow inside the main process, illustrating how the lifecycle and service registry participate in bootstrapping.

```mermaid
sequenceDiagram
    participant NL as "NaturalLanguageSpace"
    participant App as "Application.ts"
    participant Reg as "serviceRegistry.ts"
    participant Life as "LifecycleManager.ts"

    NL->>App: "Initialize Application"
    App->>Reg: "Load Service Manifest"
    App->>Life: "Bootstrap Phased Lifecycle"
    Life->>Life: "Execute Background Phase"
    Life->>Life: "Execute BeforeReady Phase"
    Life->>Life: "Execute WhenReady Phase"
```

Sources: [src/main/core/application/README.md:37-38](), [src/main/core/lifecycle/README.md:29]()

---

### Key Service Modules

| Module / Class | Responsibility | Code Pointer |
| :--- | :--- | :--- |
| **Application** | Top-level singleton managing app lifecycle and service orchestration. Provides `@application` path alias. | [src/main/core/application/README.md:37]() |
| **ServiceRegistry** | Declares the list (manifest) of all services to bootstrap. | [src/main/core/application/README.md:38]() |
| **LifecycleManager** | Controls service lifecycle phases, manages startup, shutdown, pause/resume, and dependency order. | [src/main/core/lifecycle/README.md:29]() |
| **ServiceContainer** | Inversion of Control container that manages service dependency injection and conditional activation. | [src/main/core/lifecycle/README.md:27]() |

Sources: [src/main/core/application/README.md:37-41](), [src/main/core/lifecycle/README.md:22-30]()

---

## Child Reference Pages

- [Glossary: Core Architecture Terms](#12.1) — Provides detailed definitions of platform infrastructure concepts including preboot/bootstrap/running lifecycle, BaseService, ServiceRegistry, PathRegistry, WindowManager, DataApi, Preference/Cache/BootConfig stores, IPC/IpcApi framework, and JobManager, with code pointers and architectural docs.

- [Glossary: AI, Agent, and MCP Terms](#12.2) — Defines domain-specific terms related to AI integration such as Provider/Model/adapters, reasoning effort profiles and wire formats, streaming chunk processing, AgentSession runtime architectures, Claude Code/DSH/Pi runtime drivers, permission modes, MCP servers/tools/prompts, Skills system, CherryCron tasks, and Cherry Assistant / CherryClaw agents, with pointers to supporting code.

Sources: [README.md:1-170]()

---

