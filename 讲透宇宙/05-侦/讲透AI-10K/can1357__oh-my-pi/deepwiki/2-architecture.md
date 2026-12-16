<!-- source: DeepWiki mcp.deepwiki.com · repo can1357/oh-my-pi · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [bun.lock](bun.lock)
- [packages/agent/package.json](packages/agent/package.json)
- [packages/ai/package.json](packages/ai/package.json)
- [packages/coding-agent/package.json](packages/coding-agent/package.json)
- [packages/natives/package.json](packages/natives/package.json)
- [packages/stats/package.json](packages/stats/package.json)
- [packages/tui/package.json](packages/tui/package.json)
- [packages/utils/package.json](packages/utils/package.json)

</details>



**Purpose and scope**  
This page outlines oh-my-pi’s layered architecture and how its main packages fit together. It is a parent page: for implementation details, see [Package Structure](#2.1), [Core Components](#2.2), and [Agent Loop (pi-agent package)](#2.3). The `omp` executable is provided by `@oh-my-pi/pi-coding-agent`; its package depends on the agent core, AI, catalog, TUI, utilities, wire, and native packages [packages/coding-agent/package.json:27-29]()[packages/coding-agent/package.json:155-161]().

Sources: [packages/coding-agent/package.json:27-29](), [packages/coding-agent/package.json:155-161]()

---

## Architectural Overview

The system can be understood as a host layer around reusable agent and model services. The coding-agent package supplies the executable and depends on `@oh-my-pi/pi-agent-core`, `@oh-my-pi/pi-ai`, and `@oh-my-pi/pi-tui`; these packages in turn depend on shared libraries such as `@oh-my-pi/pi-utils`, `@oh-my-pi/pi-wire`, and `@oh-my-pi/pi-catalog` [packages/coding-agent/package.json:76-102]()[packages/agent/package.json:37-45]()[packages/ai/package.json:155-160]()[packages/tui/package.json:95-103]().

The diagram is a conceptual package view, not a runtime call graph. It maps user-facing language to package names and shows declared dependencies.

### High-Level Layers Diagram

```mermaid
graph TB
  User["User interaction"]
  Host["@oh-my-pi/pi-coding-agent<br/>omp executable"]
  Agent["@oh-my-pi/pi-agent-core"]
  AI["@oh-my-pi/pi-ai"]
  TUI["@oh-my-pi/pi-tui"]
  Catalog["@oh-my-pi/pi-catalog"]
  Utils["@oh-my-pi/pi-utils"]
  Wire["@oh-my-pi/pi-wire"]
  Natives["@oh-my-pi/pi-natives"]
  Snapcompact["@oh-my-pi/snapcompact"]

  User --> Host
  Host --> Agent
  Host --> AI
  Host --> TUI
  Agent --> AI
  Agent --> Catalog
  Agent --> Utils
  Agent --> Wire
  Agent --> Natives
  Agent --> Snapcompact
  AI --> Catalog
  AI --> Utils
  AI --> Wire
  AI --> Natives
  TUI --> Agent
  TUI --> AI
  TUI --> Catalog
  TUI --> Utils
  TUI --> Wire
  TUI --> Snapcompact
```

Sources: [packages/coding-agent/package.json:27-29](), [packages/coding-agent/package.json:76-102](), [packages/agent/package.json:37-45](), [packages/ai/package.json:155-160](), [packages/tui/package.json:95-103]()

---

## Package Structure Overview

The package boundaries separate the CLI host, agent loop, model/provider integration, terminal interface, and shared support libraries. The manifests expose package entry points and dependencies; the monorepo lockfile also lists workspaces including `packages/agent`, `packages/ai`, `packages/coding-agent`, `packages/catalog`, `packages/natives`, and `packages/tui` [packages/coding-agent/package.json:27-29]()[packages/agent/package.json:27-45]()[packages/ai/package.json:36-43]()[packages/tui/package.json:29-48]()[bun.lock:23-34]()[bun.lock:42-55]()[bun.lock:77-109]().

For package responsibilities and dependency relationships, see [Package Structure](#2.1).

Sources: [packages/coding-agent/package.json:27-29](), [packages/agent/package.json:27-45](), [packages/ai/package.json:36-43](), [packages/tui/package.json:29-48](), [bun.lock:23-34](), [bun.lock:42-55](), [bun.lock:77-109]()

---

## Core Components Overview

At a high level, the coding-agent host composes reusable packages: the agent core provides general-purpose agent functionality, `pi-ai` provides a unified LLM API, and `pi-tui` provides terminal UI infrastructure [packages/coding-agent/package.json:76-102]()[packages/agent/package.json:3-5]()[packages/ai/package.json:2-4]()[packages/tui/package.json:3-5](). The TUI’s implementation includes a frame-oriented terminal renderer with explicit history batches and viewport updates [packages/tui/package.json:4-4]() (see package descriptions).

For details on `AgentSession`, the SDK layer, Tool Registry, Extension Runner, and `SessionManager`, see [Core Components](#2.2).

Sources: [packages/coding-agent/package.json:76-102](), [packages/agent/package.json:3-5](), [packages/ai/package.json:2-4](), [packages/tui/package.json:3-5]()

---

## Agent Loop Overview

`@oh-my-pi/pi-agent-core` is described as a general-purpose agent package with transport abstraction and state management. It depends on `pi-ai`, `pi-catalog`, shared utilities, native bindings, wire types, and `snapcompact` [packages/agent/package.json:3-5]()[packages/agent/package.json:37-45](). The package manifest exposes its root entry point and compaction subpath, establishing its package-level boundary without implying a particular host or UI [packages/agent/package.json:27-28]()[packages/agent/package.json:60-71]().

For details on `agent-loop.ts`, execution plans, tool scheduling, steering, replay policy, and compaction entry points, see [Agent Loop (pi-agent package)](#2.3).

Sources: [packages/agent/package.json:3-5](), [packages/agent/package.json:27-28](), [packages/agent/package.json:37-45](), [packages/agent/package.json:60-71]()

---

## Request Flow Architecture

This conceptual flow connects a user-facing request to named package entities. The package manifests establish the coding-agent executable and its dependencies; the diagram illustrates architectural coordination [packages/coding-agent/package.json:27-29]()[packages/coding-agent/package.json:76-102]().

### User Request to Package Entities

```mermaid
sequenceDiagram
    participant User as "User"
    participant Omp as "omp"
    participant Host as "@oh-my-pi/pi-coding-agent"
    participant Core as "@oh-my-pi/pi-agent-core"
    participant Model as "@oh-my-pi/pi-ai"
    participant UI as "@oh-my-pi/pi-tui"
    participant Support as "@oh-my-pi/pi-utils"

    User->>Omp: "Submit request"
    Omp->>Host: "Run coding-agent entry point"
    Host->>Core: "Use agent core"
    Core->>Model: "Use model integration"
    Host->>UI: "Use terminal interface"
    Core->>Support: "Use shared utilities"
```

Sources: [packages/coding-agent/package.json:27-29](), [packages/coding-agent/package.json:76-102](), [packages/agent/package.json:37-45]()

---

## Terminology Bridge: Natural Language vs. Code Entities

These diagrams bridge natural language concepts to concrete code entities, package names, and entry points defined across the monorepo workspace [packages/coding-agent/package.json:27-29]()[packages/ai/package.json:36-46]()[packages/tui/package.json:39-85]().

### Concepts Mapped to Package Names

```mermaid
graph LR
  TerminalAssistant["Terminal assistant"]
  Executable["omp"]
  CodingAgent["@oh-my-pi/pi-coding-agent"]
  AgentLoop["Transport-agnostic agent core"]
  AgentPackage["@oh-my-pi/pi-agent-core"]
  ModelIntegration["Unified LLM API"]
  AIPackage["@oh-my-pi/pi-ai"]
  TerminalInterface["Terminal UI"]
  TUIPackage["@oh-my-pi/pi-tui"]

  TerminalAssistant --> Executable
  Executable --> CodingAgent
  CodingAgent --> AgentPackage
  CodingAgent --> AIPackage
  CodingAgent --> TUIPackage
  AgentLoop --> AgentPackage
  ModelIntegration --> AIPackage
  TerminalInterface --> TUIPackage
```

Sources: [packages/coding-agent/package.json:27-29](), [packages/coding-agent/package.json:76-102](), [packages/agent/package.json:3-5](), [packages/ai/package.json:2-4](), [packages/tui/package.json:3-5]()

### Core Class and Loop Architecture Mapping

```mermaid
graph TB
  CLIEntry["src/cli.ts"] --> CodingAgentPkg["@oh-my-pi/pi-coding-agent"]
  CodingAgentPkg --> AgentCorePkg["@oh-my-pi/pi-agent-core"]
  CodingAgentPkg --> AIPkg["@oh-my-pi/pi-ai"]
  CodingAgentPkg --> TUIPkg["@oh-my-pi/pi-tui"]
  AgentCorePkg --> ModelRegistry["pi-catalog"]
  AIPkg --> ProviderImpl["pi-ai/providers"]
  TUIPkg --> NativeBindings["pi-natives"]
```

Sources: [packages/coding-agent/package.json:27-29](), [packages/ai/package.json:39-146](), [packages/tui/package.json:39-85]()

---

## Child Pages

- [Package Structure](#2.1) — Monorepo packages, responsibilities, and dependency relationships.
- [Core Components](#2.2) — `AgentSession`, SDK layer, Tool Registry, Extension Runner, `SessionManager`, and their coordination.
- [Agent Loop (pi-agent package)](#2.3) — Agent core, execution plans, tool scheduling, steering and interruption, replay policy, and compaction entry points.

Sources: [packages/coding-agent/package.json:76-102](), [packages/agent/package.json:3-5]()

---

