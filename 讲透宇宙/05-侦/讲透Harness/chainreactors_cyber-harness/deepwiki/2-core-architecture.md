<!-- source: DeepWiki mcp.deepwiki.com · repo chainreactors/cyber-harness · page 2 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [agent/session/resource_test.go](agent/session/resource_test.go)
- [audit/go.mod](audit/go.mod)
- [audit/go.sum](audit/go.sum)
- [cmd/agent/main_test.go](cmd/agent/main_test.go)
- [core/eventbus/README.md](core/eventbus/README.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/development.md](docs/development.md)
- [examples/session/main.go](examples/session/main.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/exts/README.md](pkg/exts/README.md)
- [pkg/harness/harness.go](pkg/harness/harness.go)
- [pkg/harness/harness_test.go](pkg/harness/harness_test.go)
- [web/static/.gitkeep](web/static/.gitkeep)

</details>



## Purpose and Scope

This page provides a high-level overview of the core architectural layering of the `aiscan` platform within the `cyber-harness` codebase. It describes the well-defined layered structure, the strict unidirectional import relationships enforced between packages, the extension composition lifecycle model, and links to detailed child pages covering each major subsystem.

The architecture enables clean separation of concerns from protocol handling (`aop`) up through the runtime agent loop and tools, ensuring modularity, testability, and extensibility.

```
aop (protocol layer) → core (shared libs) → agent (LLM loop) → pkg (runtime services) → tools (capabilities) → cmd (entrypoints)
```

Sources: `internal/repositorytest/architecture_test.go:23-47` [internal/repositorytest/architecture_test.go:23-47]()

---

## 1. Layered Architecture Topology

The codebase is organized into a layered stack with strict import directions: lower-level packages may be imported by higher levels but not vice versa.

- **`aop` — Agent Operations Protocol Layer:** Defines protobuf messages, envelope wire format, and namespace multiplexing routing with zero dependencies on higher-level packages.
- **`core` — Shared Libraries and Infrastructure:** Provides foundational libraries such as event bus, telemetry, resource lifecycle, process management, and capability abstractions. Does not depend on `agent`, `tools`, or `cmd`.
- **`agent` — Agent Loop and LLM Integration:** Implements the core `Agent` struct with run loop logic, conversation state, multi-turn input handling, model provider integrations (OpenAI, Anthropic).
- **`pkg` — Runtime Services and Composition Roots:** Hosts composition helpers like `harness` for assembly of extensions, the session runtime, and higher-order orchestration.
- **`tools` — Domain-Specific Capabilities:** Implements concrete tools and command executors (e.g. BashTool, file scanning, browser automation).
- **`cmd` — Entrypoints and Products:** Contains CLI binaries such as `aiscan` and `agent` that configure and bootstrap the system.

### Layer Topology and Key Code Entities

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        Entrypoints["CLI / Entrypoints"]
        RuntimeServices["Runtime Services"]
        AgentLoop["Agent Loop / LLM Integration"]
        Capabilities["Tools / Capabilities"]
        SharedLibraries["Core Shared Libraries"]
        ProtocolLayer["AOP Protocol Layer"]
    end

    subgraph CodeEntities["Code Entity Space"]
        CmdPkg["cmd/aiscan/main.go"]
        PkgHarness["pkg/harness/harness.go"]
        AgentPkg["agent/loop.go"]
        ToolsPkg["tools/"]
        CorePkg["core/eventbus/, core/telemetry/, core/tool/"]
        AopPkg["aop/envelope.go, aop/namespace.go"]
    end

    Entrypoints --> CmdPkg
    RuntimeServices --> PkgHarness
    AgentLoop --> AgentPkg
    Capabilities --> ToolsPkg
    SharedLibraries --> CorePkg
    ProtocolLayer --> AopPkg
```

This layered structure clarifies ownership and dependencies, making the system modular and scalable.

Sources: `internal/repositorytest/architecture_test.go:23-47` [internal/repositorytest/architecture_test.go:23-47](), `pkg/harness/harness.go:10-130` [pkg/harness/harness.go:10-130]()

---

## 2. Unidirectional Import Governance and Boundaries

The repository includes automated architecture tests that enforce strict import rules between layers to prevent cyclic dependencies and preserve clean boundaries:

- The **`core`** package cannot import `agent`, `tools`, or `cmd`.
- The **`agent`** package cannot import `tools` or `cmd`.
- The **`aop`** (protocol) layer is completely isolated and must not depend on any runtime package in `agent`, `core`, `pkg`, `tools`, or `cmd`.

This import governance is validated by the test functions `TestLayerImportsAreUnidirectional` and `TestAOPProtocolLayerHasNoRuntimeDependencies` in the internal test suite.

### Import Governance Flow

```mermaid
graph LR
    subgraph Governance["Import Rules Enforcement"]
        TestUnidirectional["TestLayerImportsAreUnidirectional"]
        TestAOPIsolation["TestAOPProtocolLayerHasNoRuntimeDependencies"]
    end

    subgraph Layers["Architecture Layers"]
        Cmd["cmd Entrypoints"] --> Pkg["pkg Runtime Services"]
        Pkg --> Agent["agent Loop & Provider"]
        Pkg --> Tools["tools Capabilities"]
        Agent --> Core["core Shared Libraries"]
        Tools --> Core
        Core --> Aop["aop Protocol Layer"]
    end

    TestUnidirectional -.-> Layers
    TestAOPIsolation -.-> Aop
```

This layered governance prevents accidental dependency reversal and enables independent evolution of protocol, core infrastructure, and runtime logic.

Sources: `internal/repositorytest/architecture_test.go:23-47` [internal/repositorytest/architecture_test.go:23-47]()

---

## 3. Extension Composition Model and Lifecycle

The `pkg/harness` package is the primary composition root that assembles the full runtime graph by loading ordered extensions. Each extension provides capabilities (tools, commands, providers, runtime resources) or borrows shared services.

- Extensions are composed linearly, with earlier extensions declaring capability **points** and later extensions contributing or borrowing implementations.
- The lifecycle follows **Scope → Set → Load → Close**, with explicit loading order and rollback on failure.
- Capability contributions are strongly typed and owned by the providing extension.
- Extensions are used to compose product profiles — for example `cmd/aiscan` orchestrates the full scanner product by combining extensions providing scanning, IOA, Web UI, and tooling capabilities.

The `Harness` struct in `pkg/harness/harness.go` owns the extension set and its published capabilities such as `Agent Runtime`, `Tool Executor`, `Command Executor`, `Process Manager`, and event streams. Its `Load` and `Close` methods manage the lifecycle of all installed capabilities.

### Extension Contribution and Borrowing Model

```mermaid
graph TD
    ExtLoader["Extension Loader"] --> ExtSet["extension.Set (Composition Graph)"]
    ExtSet -->|Provides| Capabilities["Typed Capability Points"]
    ExtSet -->|Borrows| SharedServices["Shared Resources (Provider, Events, Process)"]

    Capabilities -->|Used by| Runtime["Agent Runtime / Session"]
    Capabilities -->|Used by| CommandExec["Command Executor / Tools"]
```

Product profiles and use cases assemble distinct sets of extensions to tailor capabilities and dependence closure.

Sources: `pkg/harness/harness.go:20-130` [pkg/harness/harness.go:20-130](), `pkg/exts/README.md:1-67` [pkg/exts/README.md:1-66]()

---

## 4. Major Subsystems and Linked Documentation

This page serves as a gateway to in-depth child pages focusing on each major architectural subsystem:

| Subsystem | Description | Link |
|-----------|-------------|------|
| AOP — Agent Operations Protocol | Envelope format, namespace multiplexing, protobuf schemas, event streaming, sub-namespaces like `traffic`, `file`, `exec`, `pty`, `tool`. | [AOP — Agent Operations Protocol](#2.1) |
| Agent Loop and LLM Integration | `Agent` struct, conversation loop, inbox scheduling, context window, tool calls, retry logic, provider abstractions (OpenAI, Anthropic), sub-agent delegation. | [Agent Loop and LLM Integration](#2.2) |
| Extension Composition and Harness Lifecycle | Extension lifecycle, Scope/Set/Load/Close model, resource points, contribution/borrowing patterns, linear ordering, rollback, close draining semantics. | [Extension Composition and Harness Lifecycle](#2.3) |
| Event Bus and Telemetry | Typed event bus for AOP events, subscription and emission patterns, telemetry logging, startup diagnostics, panic recovery. | [Event Bus and Telemetry](#2.4) |

These pages provide detailed architectural insights, code walk-throughs, and design rationales to equip developers with comprehensive system understanding.

Sources: `pkg/runner/app.go:29-80` [pkg/runner/app.go:29-80](), `pkg/commands/factory.go:88-108` [pkg/commands/factory.go:88-108](), `docs/architecture.md:1-109` [docs/architecture.md:1-108]()

---

## Summary Diagram: Bridging Natural Language and Code Entities

```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Concepts"]
        Host["Host (CLI, Web, Embedded)"]
        Composition["Extension Composition & Lifecycle"]
        Runtime["Agent Loop & Session Runtime"]
        Tools["Tools & Capabilities"]
        Protocol["AOP Protocol Layer"]
    end

    subgraph CodeEntities["Codebase Code Entities"]
        CmdMain["cmd/aiscan/main.go"]
        Harness["pkg/harness/harness.go (Harness struct)"]
        AgentLoop["agent/loop.go (Agent & Session)"]
        ToolsPkg["tools/ (Tool Implementations)"]
        CoreLib["core/ (Eventbus, Telemetry, Proc)"]
        AopPkg["aop/ (Envelope, NamespaceMux)"]
    end

    Host --> CmdMain
    CmdMain --> Harness
    Harness --> AgentLoop
    Harness --> ToolsPkg
    AgentLoop --> CoreLib
    ToolsPkg --> CoreLib
    CoreLib --> AopPkg
    Protocol --> AopPkg
```

This diagram connects user-facing concepts to tangible code entities, showing how each responsibility maps to specific packages and files.

---

This completes the high-level architectural overview of the `cyber-harness` codebase's core layered design, import governance, extension composition, and key subsystems.

For detailed technical deep dives, follow the child pages linked in section 4.

# References

- `internal/repositorytest/architecture_test.go:23-47`  
- `pkg/harness/harness.go:10-130`  
- `pkg/exts/README.md:1-67`  
- `pkg/runner/app.go:29-80`  
- `pkg/commands/factory.go:88-108`  
- `docs/architecture.md:1-109`

---

