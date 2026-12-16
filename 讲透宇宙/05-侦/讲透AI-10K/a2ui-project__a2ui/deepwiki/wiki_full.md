# Page: A2UI Overview

# A2UI Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [blueprints/codebases/dart/a2ui_flutter/codebase.blueprint.md](blueprints/codebases/dart/a2ui_flutter/codebase.blueprint.md)
- [dart/a2ui_flutter/lib/basic_catalog.dart](dart/a2ui_flutter/lib/basic_catalog.dart)
- [dart/a2ui_flutter/lib/src/catalog/basic/basic_catalog.dart](dart/a2ui_flutter/lib/src/catalog/basic/basic_catalog.dart)
- [dart/a2ui_flutter/lib/src/catalog/basic/markdown.dart](dart/a2ui_flutter/lib/src/catalog/basic/markdown.dart)
- [docs/overrides/partials/header.html](docs/overrides/partials/header.html)
- [docs/overrides/partials/nav.html](docs/overrides/partials/nav.html)
- [docs/public/composer/composer_renderer_integration.md](docs/public/composer/composer_renderer_integration.md)
- [docs/public/composer/index.md](docs/public/composer/index.md)
- [docs/public/concepts/catalogs.md](docs/public/concepts/catalogs.md)
- [docs/public/index.md](docs/public/index.md)
- [docs/public/introduction/agent-ui-ecosystem.md](docs/public/introduction/agent-ui-ecosystem.md)
- [docs/public/introduction/what-is-a2ui.md](docs/public/introduction/what-is-a2ui.md)
- [docs/public/quickstart.md](docs/public/quickstart.md)
- [docs/public/reference/messages.md](docs/public/reference/messages.md)
- [docs/public/stylesheets/custom.css](docs/public/stylesheets/custom.css)
- [mkdocs.yaml](mkdocs.yaml)
- [requirements-docs.txt](requirements-docs.txt)

</details>



A2UI (**Agent-to-User Interface**) is an open-source protocol and set of libraries designed to allow AI agents to "speak UI." It enables agents to generate rich, interactive, and updatable user interfaces that render natively across web, mobile, and desktop platforms without executing arbitrary code on the client [README.md:1-6]().

## Core Philosophy

A2UI is built to solve the challenge of sending rich UIs across trust boundaries safely [README.md:23-26]().

*   **Security First**: A2UI is a declarative JSON data format, not executable code. Clients maintain a "catalog" of trusted components (e.g., `Button`, `TextField`), and agents can only request components from that approved list [README.md:40-46]().
*   **LLM-Friendly**: The protocol uses a flat adjacency list structure with ID references, making it easy for LLMs to generate and update UI incrementally [README.md:47-51]().
*   **Framework-Agnostic**: It separates UI intent (JSON) from implementation. The same payload can be rendered by an Angular, React, Lit, or Flutter client [README.md:52-58]().
*   **Flexibility**: An open registry pattern allows developers to map server-side types to custom client implementations via "Smart Wrappers," enabling strict sandboxing policies [README.md:59-66]().

Sources: [README.md:1-6](), [README.md:23-66]()

## Agent → Transport → Renderer Architecture

The A2UI flow disconnects the generation of UI from its execution through three primary layers [README.md:81-92]().

### 1. Agent (Generation)
The agent (using LLMs like Gemini) generates a JSON payload describing the UI composition and its data model [README.md:83-87]().
*   **Code Entity**: `A2uiSchemaManager` (manages system prompts and schemas) [docs/public/quickstart.md:133-160]()
*   **Code Entity**: `A2uiValidator` (ensures agent output matches the catalog) [docs/public/quickstart.md:133-160]()

### 2. Transport (Delivery)
The message is delivered to the client via a transport protocol. A2UI is compatible with **A2A (Agent-to-Agent)** and **AG-UI** [README.md:94-98]().
*   **Code Entity**: `a2a-extension` (negotiates capabilities between agents and clients) [docs/public/introduction/agent-ui-ecosystem.md:31-37]()

### 3. Renderer (Resolution & Rendering)
The client-side renderer parses the JSON and maps abstract component types (e.g., `type: 'text-field'`) to concrete native widgets [README.md:88-92]().
*   **Code Entity**: `web_core` (shared logic for processing messages and managing data binding) [docs/public/guides/authoring-universal-components.md:15-19]()
*   **Code Entity**: Framework-specific renderers for **Angular**, **React**, **Lit**, and **Flutter** [README.md:52-58](). For layout and structural overrides, see the framework codebases like `dart/a2ui_flutter` [blueprints/codebases/dart/a2ui_flutter/codebase.blueprint.md:17-21]().

### System Architecture Diagram

This diagram bridges the conceptual data flow to the primary packages and classes in the codebase, connecting Natural Language Space to Code Entity Space.

```mermaid
graph TD
    subgraph "Agent_Space"
        direction BT
        AgentLogic["AgentLogic"] --> A2uiSchemaManager["A2uiSchemaManager"]
        A2uiSchemaManager --> A2uiValidator["A2uiValidator"]
        A2uiValidator --> StreamingParser["StreamingParser"]
    end

    subgraph "Transport_Layer"
        direction BT
        StreamingProvider["StreamingProvider"] --> A2AProtocol["A2A Protocol / AG-UI"]
        A2AProtocol --> DataPart["DataPart (application/a2ui+json)"]
    end

    subgraph "Renderer_Space"
        direction BT
        DataPart --> MessageProcessor["MessageProcessor"]
        MessageProcessor --> SurfaceModel["SurfaceModel"]
        SurfaceModel --> DataModel["DataModel"]
        DataModel --> DataContext["DataContext"]
    end

    subgraph "Native_UI_Frameworks"
        direction BT
        DataContext --> AngularRenderer["AngularRenderer"]
        DataContext --> ReactRenderer["ReactRenderer"]
        DataContext --> LitRenderer["LitRenderer"]
        DataContext --> FlutterRenderer["FlutterRenderer"]
    end

    StreamingParser -->|"JSONL Stream"| StreamingProvider
    MessageProcessor --> SurfaceModel
```
Sources: [README.md:81-92](), [docs/public/introduction/agent-ui-ecosystem.md:31-37](), [docs/public/guides/authoring-universal-components.md:15-19]()

### Component Resolution & Flow Diagram

This diagram outlines how messages transition from the transport boundary through version normalization into active widget mounting.

```mermaid
graph TD
    subgraph "Transport Boundary"
        MessageStream["MessageStream"] --> PayloadValidator["PayloadValidator"]
    end

    subgraph "Core Runtime Layer"
        PayloadValidator --> VersionAdapterRegistry["VersionAdapterRegistry"]
        VersionAdapterRegistry --> InternalOperations["InternalOperations"]
        InternalOperations --> SurfaceGroupModel["SurfaceGroupModel"]
    end

    subgraph "Node & Binding Layer"
        SurfaceGroupModel --> NodeResolver["NodeResolver"]
        NodeResolver --> ComponentModel["ComponentModel"]
        ComponentModel --> DataBinding["DataBinding (JSON Pointer)"]
    end

    subgraph "Framework Presentation"
        DataBinding --> NodeView["NodeView"]
        NodeView --> NativeWidgets["Native Widgets (Lit/Flutter/Angular)"]
    end
```
Sources: [docs/public/concepts/overview.md:1-25](), [blueprints/codebases/dart/a2ui_flutter/codebase.blueprint.md:17-21]()

## Multi-Language SDK Landscape

A2UI provides first-party libraries across multiple programming languages to support both agent generation and client-side rendering:

*   **TypeScript / JavaScript**: Powers web renderers (`@a2ui/angular`, `@a2ui/react`, `@a2ui/lit`), core client logic (`@a2ui/web_core`), and agent generation toolkits (`@a2ui/agent`) [README.md:52-58](), [docs/public/guides/authoring-universal-components.md:15-19]().
*   **Python**: Implements server-side agent generation, validation, and AI framework adapters (`python/a2ui_core`, `python/a2ui_agent`, ADK integration) [quickstart.md:74-76]().
*   **Dart**: Provides Flutter widget bindings (`dart/a2ui_flutter`), core runtime logic (`a2ui_core`), agent builders (`a2ui_agent`), and CLI validation tools (`a2ui_cli`) [quickstart.md:108-110]().
*   **Swift**: Offers native SwiftUI views and core message processing logic (`swift/core`, `swift/swiftui`) [README.md:52-58]().
*   **Kotlin**: Provides legacy agent-side streaming parsers and block lexers (`kotlin/agent_sdk_legacy`).

Sources: [README.md:52-58](), [docs/public/quickstart.md:74-110](), [docs/public/guides/authoring-universal-components.md:15-19]()

## Protocol Evolution

A2UI supports multiple specification versions ranging from legacy implementations to modern release candidates [README.md:12-20]().

| Version | Status | Key Features |
| :--- | :--- | :--- |
| **v0.8** | Legacy | Structured output first, baseline surfaces, component updates, and data binding [README.md:15-16](), [docs/public/index.md:30]() |
| **v0.9.1** | **Current** | Current production release, stable v0.9 family, prompt-first design, modular catalogs, MIME type standard (`application/a2ui+json`) [README.md:14-15](), [docs/public/index.md:28]() |
| **v1.0** | Candidate | Release candidate, adds client-to-server RPC (`actionResponse`), action IDs, and renamed surface properties [docs/public/index.md:27]() |

Sources: [README.md:12-20](), [docs/public/index.md:23-31]()

## Codebase Map: Natural Language to Code Entities

| Concept | Code Entity / File Path | Purpose |
| :--- | :--- | :--- |
| **Monorepo Config** | `mkdocs.yaml` [mkdocs.yaml:1-20]() | Defines the structure and navigation of the documentation site. |
| **Extension URI** | `https://a2ui.org/a2a-extension/a2ui/v0.9.1` [specification/v0.9.1/docs/a2ui_extension_specification.md:11]() | Canonical identifier for protocol versioning in A2A. |
| **Client Capabilities** | `a2uiClientCapabilities` [specification/v0.9.1/docs/a2ui_extension_specification.md:113-116]() | Metadata sent by clients to advertise supported catalogs. |
| **Flutter Widget Bindings** | `dart/a2ui_flutter` [blueprints/codebases/dart/a2ui_flutter/codebase.blueprint.md:2-11]() | Native Flutter implementation map for A2UI components and nodes. |
| **MIME Type** | `application/a2ui+json` [docs/public/guides/a2ui_over_mcp.md:92-95]() | Standard identifier for A2UI payloads across MCP and A2A. |

Sources: [mkdocs.yaml:1-20](), [blueprints/codebases/dart/a2ui_flutter/codebase.blueprint.md:2-11](), [docs/public/guides/a2ui_over_mcp.md:90-95]()

## Wiki Navigation & Child Pages

To dive deeper into specific areas of the A2UI codebase and protocol, consult the child pages and documentation sections:

*   **[Getting Started & Quickstart](#1.1)**: Step-by-step guide to running the Restaurant Finder demo using `uv` and Gemini [README.md:103-129]().
*   **[Project Structure & Monorepo Layout](#1.2)**: Details on the `specification/`, `renderers/`, and `agent_sdks/` workspace layout [mkdocs.yaml:35-91]().
*   **[Contributing & Repository Conventions](#1.3)**: Guidelines for code style, formatting scripts, AGENTS.md instructions, and issue triage automation [README.md:17-19]().
*   **Protocol Specification**: Detailed documentation for [Protocol v0.9.1 Specification](#2.5) and [Protocol v1.0 Specification](#2.2) [docs/public/index.md:27-28]().
*   **Core Runtime Architecture**: Overview of shared state models, `MessageProcessor`, node resolution, and data binding [docs/public/concepts/overview.md:1-25]().
*   **Client Renderers**: Technical details for [web_core: Shared Renderer Logic](#4.1) and framework implementations in [Angular Renderer](#4.2), [Lit Renderer](#4.3), [React Renderer](#4.4), [Flutter Renderer (dart/a2ui_flutter)](#4.5), and [SwiftUI Renderer](#4.6) [README.md:52-58]().
*   **Agent SDKs**: Building agents using Python, Dart, TypeScript, and Swift SDKs [README.md:52-58]().
*   **Sample Applications**: Explore agent samples, web/Flutter client samples, and MCP integration recipes [README.md:109-112]().
*   **Developer Tools**: Usage guides for the [Composer (Visual UI Builder)](#7.2), [Editor & Inspector](#7.1), and CLI tools [README.md:111-112]().

Sources: [README.md:52-129](), [mkdocs.yaml:35-91](), [docs/public/index.md:23-31]()

---

# Page: Getting Started & Quickstart

# Getting Started & Quickstart

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blueprints/codebases/dart/a2ui_flutter/codebase.blueprint.md](blueprints/codebases/dart/a2ui_flutter/codebase.blueprint.md)
- [dart/a2ui_flutter/lib/basic_catalog.dart](dart/a2ui_flutter/lib/basic_catalog.dart)
- [dart/a2ui_flutter/lib/src/catalog/basic/basic_catalog.dart](dart/a2ui_flutter/lib/src/catalog/basic/basic_catalog.dart)
- [dart/a2ui_flutter/lib/src/catalog/basic/markdown.dart](dart/a2ui_flutter/lib/src/catalog/basic/markdown.dart)
- [docs/public/concepts/catalogs.md](docs/public/concepts/catalogs.md)
- [docs/public/introduction/what-is-a2ui.md](docs/public/introduction/what-is-a2ui.md)
- [docs/public/quickstart.md](docs/public/quickstart.md)
- [docs/public/reference/messages.md](docs/public/reference/messages.md)
- [samples/agent/adk/restaurant_finder/README.md](samples/agent/adk/restaurant_finder/README.md)
- [samples/client/angular/README.md](samples/client/angular/README.md)
- [samples/client/angular/package.json](samples/client/angular/package.json)
- [samples/client/flutter/restaurant_finder/README.md](samples/client/flutter/restaurant_finder/README.md)
- [samples/client/flutter/restaurant_finder/app/lib/main.dart](samples/client/flutter/restaurant_finder/app/lib/main.dart)
- [samples/client/flutter/restaurant_finder/app/test/widget_test.dart](samples/client/flutter/restaurant_finder/app/test/widget_test.dart)
- [samples/client/flutter/restaurant_finder/e2e_test/test/session_test.dart](samples/client/flutter/restaurant_finder/e2e_test/test/session_test.dart)
- [samples/client/lit/shell/README.md](samples/client/lit/shell/README.md)
- [samples/community/client/angular/projects/orchestrator/README.md](samples/community/client/angular/projects/orchestrator/README.md)

</details>



This page provides a technical guide to setting up and running the A2UI Restaurant Finder demo. It details prerequisites, execution flow of the demo launchers, the anatomy of A2UI messages, and pointers to alternative sample applications across supported client renderers.

## Purpose and Scope

The Getting Started guide establishes a functional developer environment for running the A2UI reference implementation: the Restaurant Finder demo. It covers the Python-based Agent Development Kit (ADK) backend, the Agent-to-Agent (A2A) protocol transport, and web/mobile client renderers like Lit and Flutter [docs/public/quickstart.md:1-12](), [samples/agent/adk/restaurant_finder/README.md:1-5]().

Sources: [docs/public/quickstart.md:1-12](), [samples/agent/adk/restaurant_finder/README.md:1-5]()

## Prerequisites

To run the full-stack A2UI demo locally, ensure the following core tools are installed and available in your environment:

*   **Node.js (v18+)**: Required with Corepack enabled for building and serving web-based renderers (e.g., Lit) [docs/public/quickstart.md:18-20]().
*   **Flutter SDK**: Required if running the native cross-platform Flutter client renderer [docs/public/quickstart.md:22-24]().
*   **uv**: The Astral Python package manager used to execute the agent backend [docs/public/quickstart.md:28-28](), [samples/agent/adk/restaurant_finder/README.md:10-10]().
*   **Gemini API Key**: Required for the LLM-powered agent to generate dynamic UI payloads [docs/public/quickstart.md:29-29]().

Sources: [docs/public/quickstart.md:18-29](), [samples/agent/adk/restaurant_finder/README.md:7-11]()

## Quickstart: Restaurant Finder Demo

The Restaurant Finder sample showcases a Python ADK agent communicating over JSON-RPC via A2A with client renderers [docs/public/quickstart.md:1-13](), [samples/agent/adk/restaurant_finder/README.md:1-5]().

### Launching the Demo (Lit Client Example)

From the repository root, execute the build and launcher commands to run the Lit web client alongside the restaurant agent [samples/client/lit/shell/README.md:16-32]():

```bash
# 1. Install dependencies and build monorepo packages
yarn install
yarn build:all

# 2. Configure environment variables with your Gemini API key
export GEMINI_API_KEY="your_gemini_api_key_here"

# 3. Navigate to the Lit client shell and launch the demo
cd samples/client/lit/shell
yarn demo:restaurant
```

Sources: [samples/client/lit/shell/README.md:16-32](), [docs/public/quickstart.md:36-65]()

### Launcher Execution Flow & System Data Flow

The `yarn demo:restaurant` command orchestrates a concurrent build and execution workflow between the Python A2A agent backend and the Lit web client [samples/client/lit/shell/README.md:30-32](). 

The following diagram bridges the Natural Language Space to Code Entity Space, tracking how user queries map to internal runtime components.

Title: "Interaction to Code Entity Map"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["FindMeAnItalianRestaurant"]
    end

    subgraph "AgentSpacePythonADK"
        A_Entry["MainModule[__main__.py]"]
        A_Exec["RestaurantAgentExecutor[agent_executor.py]"]
        A_Logic["RestaurantAgent[agent.py]"]
        A_Prompt["PromptBuilder[prompt_builder.py]"]
    end

    subgraph "ClientSpaceLit"
        C_Core["MessageProcessor[@a2ui/web_core]"]
        C_Shell["LitShell[client.ts]"]
        C_Renderer["A2uiLitElement[@a2ui/lit]"]
    end

    UserQuery --> C_Shell
    C_Shell -- "jsonrpcMessageSend" --> A_Exec
    A_Exec -- "tryActivateA2UiExtension" --> A_Logic
    A_Logic -- "generateSystemPrompt" --> A_Prompt
    A_Logic -- "JSONLStream" --> C_Core
    C_Core -- "ReactiveSignals" --> C_Renderer
    C_Renderer -- "NativeDomElements" --> C_Shell
```
Sources: [samples/agent/adk/restaurant_finder/README.md:43-58](), [samples/client/lit/shell/README.md:27-32](), [docs/public/quickstart.md:133-160]()

## Anatomy of an A2UI Message

A2UI messages are transmitted as JSON objects, typically framed inside JSON Lines (JSONL) streams over A2A or WebSocket transports [docs/public/quickstart.md:157-157](), [docs/public/reference/messages.md:5-7](). 

### Message Components in the Restaurant Finder

The current v0.9/v0.9.1 protocol utilizes modular surface creation, flat component definitions referencing a component catalog, and JSON Pointer data binding models [docs/public/quickstart.md:173-209]().

| Message Type | Role | Implementation in Demo |
| :--- | :--- | :--- |
| **`createSurface`** | Initializes a distinct UI canvas container | Declares `surfaceId` and target `catalogId` [docs/public/quickstart.md:178-183]() |
| **`updateComponents`** | Populates or updates the flat component graph | Defines UI elements like `Text`, `DateTimeInput`, `Button` [docs/public/quickstart.md:188-197]() |
| **`updateDataModel`** | Mutates the reactive application state at a JSON pointer | Binds form values to paths like `/reservation/date` [docs/public/quickstart.md:203-208]() |

Sources: [docs/public/quickstart.md:173-209](), [docs/public/reference/messages.md:16-24]()

### Message Processing Pipeline

When the Gemini LLM streams raw textual outputs containing A2UI payload tags, the core runtime parses and dispatches them across the system architecture [docs/public/quickstart.md:139-160]().

Title: "Agent-to-Client Processing Sequence"
```mermaid
sequenceDiagram
    participant LLM as "GeminiLLM"
    participant Parser as "StreamingParser"
    participant Executor as "RestaurantAgentExecutor"
    participant ClientCore as "MessageProcessor"

    LLM->>Parser: StreamRawTextWithA2UiTags
    Parser->>Parser: StreamResponseToParts
    Parser->>Executor: YieldResponsePart
    Executor->>ClientCore: A2aMessageSendJsonRpc
    Note over ClientCore: WebCoreProcessesJsonPointerUpdates
```
Sources: [docs/public/quickstart.md:139-160](), [samples/agent/adk/restaurant_finder/README.md:43-58]()

## Alternative Demos & Renderers

A2UI is entirely framework-agnostic, providing native renderers and integration samples across various ecosystems.

### Client Framework Renderers
*   **Lit (`typescript/renderers/lit`)**: Lightweight web component library utilized in the primary web shell [samples/client/lit/shell/README.md:1-3]().
*   **Flutter (`dart/a2ui_flutter`)**: Cross-platform mobile and desktop renderer supporting rich declarative widgets [samples/client/flutter/restaurant_finder/README.md:1-5]().
*   **React (`typescript/renderers/react`)**: Functional component renderer utilizing virtual DOM bindings [docs/public/introduction/what-is-a2ui.md:167-167]().

### Specialized Sample Applications
*   **Flutter Restaurant Finder (`samples/client/flutter/restaurant_finder`)**: Native mobile/desktop variant of the restaurant reservation demo [samples/client/flutter/restaurant_finder/README.md:1-5]().
*   **Model Context Protocol (MCP) Samples (`samples/community/`)**: Demonstrates secure iframe sandboxing, MCP server bridges, and tool proxies [samples/agent/adk/restaurant_finder/README.md:61-68]()

Sources: [samples/client/lit/shell/README.md:1-5](), [samples/client/flutter/restaurant_finder/README.md:1-5](), [docs/public/introduction/what-is-a2ui.md:167-167]()

---

# Page: Project Structure & Monorepo Layout

# Project Structure & Monorepo Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-cli-binaries.yml](.github/workflows/release-cli-binaries.yml)
- [Package.swift](Package.swift)
- [dart/a2ui_agent/pubspec.yaml](dart/a2ui_agent/pubspec.yaml)
- [dart/a2ui_cli/CHANGELOG.md](dart/a2ui_cli/CHANGELOG.md)
- [dart/a2ui_cli/README.md](dart/a2ui_cli/README.md)
- [dart/a2ui_cli/lib/src/analyzer/catalog_analyzer.dart](dart/a2ui_cli/lib/src/analyzer/catalog_analyzer.dart)
- [dart/a2ui_cli/lib/src/cli.dart](dart/a2ui_cli/lib/src/cli.dart)
- [dart/a2ui_cli/lib/src/commands/codegen_command.dart](dart/a2ui_cli/lib/src/commands/codegen_command.dart)
- [dart/a2ui_cli/lib/src/emitters/python/python_emitter.dart](dart/a2ui_cli/lib/src/emitters/python/python_emitter.dart)
- [dart/a2ui_cli/pubspec.yaml](dart/a2ui_cli/pubspec.yaml)
- [dart/a2ui_cli/test/cli_test.dart](dart/a2ui_cli/test/cli_test.dart)
- [dart/a2ui_cli/test/codegen_test.dart](dart/a2ui_cli/test/codegen_test.dart)
- [dart/a2ui_cli/tool/compile.dart](dart/a2ui_cli/tool/compile.dart)
- [dart/a2ui_core/pubspec.yaml](dart/a2ui_core/pubspec.yaml)
- [dart/a2ui_flutter/pubspec.yaml](dart/a2ui_flutter/pubspec.yaml)
- [lychee.toml](lychee.toml)
- [pyproject.toml](pyproject.toml)
- [python/a2ui_a2a/pyproject.toml](python/a2ui_a2a/pyproject.toml)
- [python/a2ui_adk/pyproject.toml](python/a2ui_adk/pyproject.toml)
- [python/a2ui_agent/pyproject.toml](python/a2ui_agent/pyproject.toml)
- [python/a2ui_agent/src/a2ui/builder/README.md](python/a2ui_agent/src/a2ui/builder/README.md)
- [python/a2ui_agent/src/a2ui/builder/__init__.py](python/a2ui_agent/src/a2ui/builder/__init__.py)
- [python/a2ui_core/pyproject.toml](python/a2ui_core/pyproject.toml)
- [python/a2ui_core/src/a2ui/core/basic_catalog/locale_formatting.py](python/a2ui_core/src/a2ui/core/basic_catalog/locale_formatting.py)
- [swift/AGENTS.md](swift/AGENTS.md)
- [swift/core/Sources/BasicCatalog/Resources/PluralCategories.stringsdict](swift/core/Sources/BasicCatalog/Resources/PluralCategories.stringsdict)
- [swift/core/Tests/BasicCatalogTests/PluralizeFunctionTests.swift](swift/core/Tests/BasicCatalogTests/PluralizeFunctionTests.swift)
- [swift/swiftui/Sources/A2UISwiftUI/A2UIAccessibilityControlKey.swift](swift/swiftui/Sources/A2UISwiftUI/A2UIAccessibilityControlKey.swift)
- [swift/swiftui/Sources/A2UISwiftUI/AnnouncementTrigger.swift](swift/swiftui/Sources/A2UISwiftUI/AnnouncementTrigger.swift)
- [swift/swiftui/Sources/A2UISwiftUI/View+A2UIAccessibility.swift](swift/swiftui/Sources/A2UISwiftUI/View+A2UIAccessibility.swift)
- [swift/swiftui/Sources/BasicCatalog/A2UIAudioPlayer.swift](swift/swiftui/Sources/BasicCatalog/A2UIAudioPlayer.swift)
- [swift/swiftui/Sources/BasicCatalog/A2UIVideo.swift](swift/swiftui/Sources/BasicCatalog/A2UIVideo.swift)
- [typescript/agents/a2ui_agent/package.json](typescript/agents/a2ui_agent/package.json)

</details>



This page provides a technical overview of the A2UI repository organization, top-level directory layout, multi-language package management, build toolchain (`yarn workspaces`, `uv`, `wireit`, `pub`, and `SwiftPM`), and inter-package dependencies.

## Purpose and Scope

A2UI is architected as a polyglot monorepo to maintain strict protocol compatibility and shared type safety across different programming languages and UI rendering frameworks. The repository integrates core specifications, multi-language agent SDKs, client renderers (TypeScript/Web, Flutter, SwiftUI), interactive samples, developer tools, and evaluation harnesses into a unified codebase.

Sources: [pyproject.toml:25-49](), [Package.swift:20-43]()

---

## Top-Level Directory Layout

The repository is structured into distinct functional modules:

| Directory | Purpose | Key Tooling & Frameworks |
| :--- | :--- | :--- |
| `specification/` | Source of truth for protocol versions, schemas, and grammar rules. | JSON Schema, ANTLR (`.g4`) |
| `typescript/` | TypeScript core runtime, renderers (`@a2ui/web_core`, `angular`, `lit`, `react`), and agent SDKs. | Yarn Workspaces, Wireit, Vite, Zod |
| `python/` | Python core runtime, agent SDKs (`a2ui_agent`), and framework bridges (`a2a`, `adk`). | `uv`, Pydantic, Pytest |
| `dart/` | Dart/Flutter client renderers (`a2ui_flutter`), agent generators (`a2ui_agent`), and CLI utilities. | Pub, Flutter SDK |
| `swift/` | Swift core parsing logic and SwiftUI rendering layers (`A2UICore`, `A2UISwiftUI`). | SwiftPM, swift-format |
| `kotlin/` | Legacy Kotlin agent SDK implementations and streaming parsers. | Gradle, Kotlin DSL |
| `catalogs/` | Modular component and function catalog definitions. | JSON Schema |
| `conformance/` | Cross-language test suites and YAML conformance fixtures. | Pytest, YAML |
| `blueprints/` | Spec-Driven Development (SDD) architectural blueprints and compliance specifications. | Markdown |
| `samples/` | End-to-end reference applications for agents and clients (Angular, Lit, React, Flutter, MCP). | Polyglot |
| `tools/` | Developer tooling including the Visual Composer, Editor, Inspector, and catalog assemblers. | Next.js, Lit, Python |
| `eval/` | LLM evaluation framework for benchmark tasks and format optimization. | Inspect AI, Python |
| `docs/` | Documentation system configuration and markdown assets. | MkDocs Material |

Sources: [pyproject.toml:25-49](), [lychee.toml:77-90]()

### Monorepo Architecture & Data Flow

The following diagram bridges natural language functional concepts to code entities within the monorepo structure, showing how specifications and shared schemas flow into language runtimes.

**Top-Level Directory to Code Entity Map**
```mermaid
graph TD
  subgraph "Specification_Space"
    SpecJson["specification/"]
    Catalogs["catalogs/"]
  end

  subgraph "TypeScript_Code_Space"
    WebCore["typescript/core/web_core"]
    TsAgent["typescript/agents/a2ui_agent"]
  end

  subgraph "Python_Code_Space"
    PyCore["python/a2ui_core"]
    PyAgent["python/a2ui_agent"]
  end

  subgraph "Swift_Code_Space"
    SwiftCore["swift/core/Sources/A2UICore"]
    SwiftUI["swift/swiftui/Sources/A2UISwiftUI"]
  end

  SpecJson -->|"zod-schemas"| WebCore
  Catalogs -->|"json-schema"| PyCore
  SpecJson -->|"schema-gen"| SwiftCore
  WebCore --> TsAgent
  PyCore --> PyAgent
  SwiftCore --> SwiftUI
```
Sources: [pyproject.toml:25-49](), [Package.swift:20-53](), [typescript/agents/a2ui_agent/package.json:1-133]()

---

## Build Toolchain & Workspace Management

A2UI employs specialized package managers and build coordinators tailored to each ecosystem.

### Web & TypeScript Tooling (`yarn` & `wireit`)
TypeScript packages under `typescript/` are managed via **Yarn Workspaces** with dependency hoisting and strict version resolutions [typescript/agents/a2ui_agent/package.json:1-133](). Build graphs are coordinated using **Wireit**, which provides caching and incremental execution across package boundaries [typescript/agents/a2ui_agent/package.json:54-116]().
- Inter-package references use the `workspace:*` protocol [typescript/agents/a2ui_agent/package.json:129-132]().
- Tasks like building renderers require topological sorting via Yarn Workspaces (`yarn workspaces foreach -A -p --topological-dev run build`).

### Python Tooling (`uv`)
Python packages are managed using **`uv`** with a root workspace defined in `pyproject.toml` [pyproject.toml:25-49]() and locked via `uv.lock`.
- Local packages are linked editably (e.g., `a2ui-core`, `a2ui-agent-sdk`) [pyproject.toml:100-105]().
- Testing and linting are driven by `uv run pytest` and `uv run pyink` [pyproject.toml:52-60]().

### Dart & Swift Tooling (`pub` & `SwiftPM`)
- **Dart/Flutter**: Managed via `pubspec.yaml` files located within `dart/` and workspace definitions [dart/a2ui_core/pubspec.yaml:22-23](), using standard `pub get` workflows.
- **Swift**: Managed using Swift Package Manager (`SwiftPM`) via `Package.swift` and package structures under `swift/` [Package.swift:1-151]().

Sources: [pyproject.toml:25-49](), [Package.swift:1-151](), [typescript/agents/a2ui_agent/package.json:54-116]()

---

## Inter-Package Relationships & Code Entity Mapping

Packages maintain strict layering to ensure core runtime logic remains decoupled from specific UI frameworks or agent frameworks.

**Code Entity Space: Inter-Package Resolution & Execution**
```mermaid
classDiagram
  class MessageProcessor {
    <<@a2ui/web_core>>
    +processMessage(payload)
  }
  class A2uiCommandRunner {
    <<dart/a2ui_cli>>
    +runCommand(topLevelResults)
  }
  class A2uiRequestProcessor {
    <<python/a2ui_agent>>
    +parse_response(response)
  }
  class A2UICore {
    <<swift/core/Sources/A2UICore>>
    +processMessage(data)
  }

  A2uiRequestProcessor --> MessageProcessor : "protocol parity"
  A2uiCommandRunner ..> A2uiRequestProcessor : "generates code"
  MessageProcessor ..> A2UICore : "cross-language design"
```
Sources: [dart/a2ui_cli/lib/src/cli.dart:31-64](), [typescript/agents/a2ui_agent/package.json:1-133](), [Package.swift:68-85]()

### Cross-Language Parity
The architecture guarantees that payload structures validated by `PayloadValidator` in Python match schema validations executed by Zod in `@a2ui/web_core` (`typescript/core/web_core`) and Swift decoding in `swift/core/Sources/A2UICore` [Package.swift:77-85]().

Sources: [Package.swift:77-85](), [typescript/agents/a2ui_agent/package.json:1-133]()

---

## Sources

- [pyproject.toml]()
- [lychee.toml]()
- [Package.swift]()
- [typescript/agents/a2ui_agent/package.json]()
- [dart/a2ui_core/pubspec.yaml]()
- [dart/a2ui_cli/lib/src/cli.dart]()

---

# Page: Contributing & Repository Conventions

# Contributing & Repository Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/a2ui-audit/SKILL.md](.agents/skills/a2ui-audit/SKILL.md)
- [.agents/skills/a2ui-audit/scripts/create_compliance_report.py](.agents/skills/a2ui-audit/scripts/create_compliance_report.py)
- [.agents/skills/a2ui-audit/scripts/test_create_compliance_report.py](.agents/skills/a2ui-audit/scripts/test_create_compliance_report.py)
- [.agents/skills/a2ui-doc-sync-check/SKILL.md](.agents/skills/a2ui-doc-sync-check/SKILL.md)
- [.agents/skills/a2ui-remediate-problem/SKILL.md](.agents/skills/a2ui-remediate-problem/SKILL.md)
- [.agents/skills/a2ui-remediate-problem/references/pr-description-template.md](.agents/skills/a2ui-remediate-problem/references/pr-description-template.md)
- [.agents/skills/a2ui-remediate-problem/scripts/extract_recommendation.py](.agents/skills/a2ui-remediate-problem/scripts/extract_recommendation.py)
- [.agents/skills/a2ui-remediate-problem/scripts/test_extract_recommendation.py](.agents/skills/a2ui-remediate-problem/scripts/test_extract_recommendation.py)
- [.agents/skills/coding-principles/SKILL.md](.agents/skills/coding-principles/SKILL.md)
- [.agents/skills/coding-principles/subskills/dart/INDEX.md](.agents/skills/coding-principles/subskills/dart/INDEX.md)
- [.agents/skills/coding-principles/subskills/dart/versioning-and-releases.md](.agents/skills/coding-principles/subskills/dart/versioning-and-releases.md)
- [.agents/skills/coding-principles/subskills/public-api-and-cross-framework-design.md](.agents/skills/coding-principles/subskills/public-api-and-cross-framework-design.md)
- [.agents/skills/coding-principles/subskills/python/INDEX.md](.agents/skills/coding-principles/subskills/python/INDEX.md)
- [.agents/skills/coding-principles/subskills/python/architecture-and-facades.md](.agents/skills/coding-principles/subskills/python/architecture-and-facades.md)
- [.agents/skills/coding-principles/subskills/python/coding-standards-and-verification.md](.agents/skills/coding-principles/subskills/python/coding-standards-and-verification.md)
- [.agents/skills/coding-principles/subskills/swift/INDEX.md](.agents/skills/coding-principles/subskills/swift/INDEX.md)
- [.agents/skills/coding-principles/subskills/typescript/INDEX.md](.agents/skills/coding-principles/subskills/typescript/INDEX.md)
- [.agents/skills/coding-principles/subskills/typescript/accessibility-semantics.md](.agents/skills/coding-principles/subskills/typescript/accessibility-semantics.md)
- [.agents/skills/coding-principles/subskills/typescript/css-theming-styling.md](.agents/skills/coding-principles/subskills/typescript/css-theming-styling.md)
- [.agents/skills/coding-principles/subskills/typescript/reactive-lifecycle-performance.md](.agents/skills/coding-principles/subskills/typescript/reactive-lifecycle-performance.md)
- [.agents/skills/coding-principles/subskills/typescript/references/inspecting-typescript-public-api.md](.agents/skills/coding-principles/subskills/typescript/references/inspecting-typescript-public-api.md)
- [.agents/skills/coding-principles/subskills/typescript/testing-isolation.md](.agents/skills/coding-principles/subskills/typescript/testing-isolation.md)
- [.agents/skills/coding-principles/subskills/typescript/typescript-closure-compiler.md](.agents/skills/coding-principles/subskills/typescript/typescript-closure-compiler.md)
- [.agents/skills/coding-principles/subskills/typescript/yarn-workspace-tooling.md](.agents/skills/coding-principles/subskills/typescript/yarn-workspace-tooling.md)
- [.agents/skills/natural-writing/SKILL.md](.agents/skills/natural-writing/SKILL.md)
- [.agents/skills/pr-hygiene/SKILL.md](.agents/skills/pr-hygiene/SKILL.md)
- [.agents/skills/update-changelog/SKILL.md](.agents/skills/update-changelog/SKILL.md)
- [.gemini/README.md](.gemini/README.md)
- [.gemini/config.yaml](.gemini/config.yaml)
- [.gemini/settings.json](.gemini/settings.json)
- [.gemini/styleguide.md](.gemini/styleguide.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/scripts/run_weekly_audit.py](.github/scripts/run_weekly_audit.py)
- [.github/scripts/tests/test_run_weekly_audit.py](.github/scripts/tests/test_run_weekly_audit.py)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [analysis_options.yaml](analysis_options.yaml)
- [blueprints/skills/a2ui-implement-feature-from-blueprint/SKILL.md](blueprints/skills/a2ui-implement-feature-from-blueprint/SKILL.md)
- [dart/a2ui_cli/.gitignore](dart/a2ui_cli/.gitignore)
- [dart/a2ui_cli/LICENSE](dart/a2ui_cli/LICENSE)
- [dart/a2ui_cli/analysis_options.yaml](dart/a2ui_cli/analysis_options.yaml)
- [dart/a2ui_cli/bin/a2ui.dart](dart/a2ui_cli/bin/a2ui.dart)
- [dart/a2ui_cli/lib/a2ui_cli.dart](dart/a2ui_cli/lib/a2ui_cli.dart)
- [dart/a2ui_cli/lib/src/analyzer/types.dart](dart/a2ui_cli/lib/src/analyzer/types.dart)
- [eslint.preset.mjs](eslint.preset.mjs)
- [samples/README.md](samples/README.md)
- [samples/community/README.md](samples/community/README.md)
- [samples/community/mcp/a2ui-kanban/.gitignore](samples/community/mcp/a2ui-kanban/.gitignore)
- [samples/community/mcp/a2ui-kanban/README.md](samples/community/mcp/a2ui-kanban/README.md)
- [samples/community/mcp/a2ui-kanban/agent/.env.example](samples/community/mcp/a2ui-kanban/agent/.env.example)
- [samples/community/mcp/a2ui-kanban/agent/__init__.py](samples/community/mcp/a2ui-kanban/agent/__init__.py)
- [samples/community/mcp/a2ui-kanban/agent/__main__.py](samples/community/mcp/a2ui-kanban/agent/__main__.py)
- [samples/community/mcp/a2ui-kanban/agent/a2ui_messages.py](samples/community/mcp/a2ui-kanban/agent/a2ui_messages.py)
- [samples/community/mcp/a2ui-kanban/agent/agent.py](samples/community/mcp/a2ui-kanban/agent/agent.py)
- [scripts/fix_format.sh](scripts/fix_format.sh)
- [scripts/fix_licenses.py](scripts/fix_licenses.py)
- [scripts/test_fix_licenses.py](scripts/test_fix_licenses.py)

</details>



This page details the contribution workflow, style guides, repository conventions, agent instruction frameworks, `.agents` skills, formatting scripts, licensing rules, and issue triage automation for the A2UI repository.

Sources: [CONTRIBUTING.md:1-15](), [AGENTS.md:1-5]()

---

## Contribution Workflow & Pull Request Standards

Contributions to A2UI require adherence to standard GitHub pull request procedures, contributor license agreements, and pre-launch checklists.

### Contributor License Agreement (CLA)
All contributors must sign the Google Contributor License Agreement before patches can be merged. This grants permission to use and redistribute contributions within the project without transferring copyright ownership.
*   **Sign-off URL**: `https://cla.developers.google.com/` [CONTRIBUTING.md:7-20]()

### Contribution Steps
Contributors follow a standard fork-and-pull workflow:
1.  Fork the official repository into a personal account [CONTRIBUTING.md:45-46]().
2.  Sync the local repository branches with upstream changes [CONTRIBUTING.md:46]().
3.  Implement changes on a dedicated feature branch [CONTRIBUTING.md:47]().
4.  Run formatting scripts (`./scripts/fix_format.sh`) to resolve linting errors [CONTRIBUTING.md:50]().
5.  Open a pull request targeting the official `main` branch [CONTRIBUTING.md:49]() referencing an existing issue [.github/PULL_REQUEST_TEMPLATE.md:5-6]().

### Pre-Launch Checklist
Every pull request must satisfy the checks defined in [.github/PULL_REQUEST_TEMPLATE.md:7-22]():
*   Signed CLA [.github/PULL_REQUEST_TEMPLATE.md:11]()
*   Updated relevant `CHANGELOG.md` files following `.agents/skills/update-changelog/SKILL.md` [.github/PULL_REQUEST_TEMPLATE.md:18]()
*   Added or updated relevant documentation [.github/PULL_REQUEST_TEMPLATE.md:19]()
*   Included unit or integration tests for code modifications [.github/PULL_REQUEST_TEMPLATE.md:20]()
*   Verified test execution via `scripts/e2e_test.sh` [.github/PULL_REQUEST_TEMPLATE.md:21]()

Sources: [CONTRIBUTING.md:26-56](), [.github/PULL_REQUEST_TEMPLATE.md:1-31](), [.agents/skills/update-changelog/SKILL.md:1-40]()

---

## Coding Standards & Automated Formatters

To maintain codebase consistency, A2UI enforces strict language-specific formatting tools executed through repository automation scripts.

### Formatters and Style Guides
*   **JavaScript, TypeScript, JSON, Markdown, CSS**: Formatted via [Prettier](https://prettier.io/) following the Google TypeScript Style Guide [CONTRIBUTING.md:63-88]().
*   **Python**: Formatted via `pyink` (Google-style Black) adhering to the Google Python Style Guide [CONTRIBUTING.md:64-87]().
*   **Dart**: Formatted via `dart format` [CONTRIBUTING.md:65]() with pinned language versions `3.10` and `3.5` [scripts/fix_format.sh:105-111]().
*   **Swift**: Formatted via `swift-format` following the Google Swift Style Guide [CONTRIBUTING.md:66-89]().
*   **Kotlin**: Formatted via `ktfmt` through Gradle tasks `ktfmtFormat` and `ktfmtCheck` [scripts/fix_format.sh:130-160]().

### Formatting Execution Script (`scripts/fix_format.sh`)
The script `scripts/fix_format.sh` orchestrates formatting across all language runtimes. It supports a `--check` flag for CI pipelines.

```mermaid
title "Formatting Pipeline Execution"

graph TD
    A["scripts/fix_format.sh"] --> B["Node/Web Prettier"]
    A --> C["Python Pyink"]
    A --> D["Dart Formatter"]
    A --> E["Swift Formatter"]
    A --> F["Kotlin ktfmt"]

    B -->|`.yarn/install-state.gz` present| B1["yarn format:all"]
    B -->|CI / Standalone| B2["yarn dlx prettier"]
    
    C --> C1["uv run pyink"]
    
    D --> D1["dart format --language-version"]
    
    E --> E1["swift-format format"]
    
    F --> F1["gradle ktfmtFormat"]
```
Sources: [scripts/fix_format.sh:1-162](), [CONTRIBUTING.md:57-93]()

---

## Agent Instructions & Skill Ecosystem (`AGENTS.md`)

AI agents interacting with the codebase rely on `AGENTS.md` as the authoritative source of truth [AGENTS.md:1-3](). Agents must read specific skill recipes before executing tasks [AGENTS.md:7-22]().

```mermaid
title "Agent Skill Execution to Code Entity Bridge"

graph TD
    A["AGENTS.md"] --> B["Read Skill Recipe"]
    B --> C[".agents/skills/coding-principles/SKILL.md"]
    B --> D[".agents/skills/update-changelog/SKILL.md"]
    B --> E[".agents/skills/a2ui-audit/SKILL.md"]
    B --> F[".agents/skills/natural-writing/SKILL.md"]
    
    C --> C1["typescript/core/web_core/"]
    C --> C2["python/a2ui_core/"]
    C --> C3["swift/core/"]
    C --> C4["dart/a2ui_core/"]
    
    D --> D1["typescript/*/CHANGELOG.md"]
    D --> D2["python/*/CHANGELOG.md"]
    D --> D3["dart/*/CHANGELOG.md"]
    
    E --> E1[".agents/skills/a2ui-audit/scripts/create_compliance_report.py"]
    
    F --> F1["docs/public/"]
```
Sources: [AGENTS.md:7-22](), [.agents/skills/update-changelog/SKILL.md:1-25](), [.agents/skills/a2ui-audit/SKILL.md:1-54]()

### Protocol Version Authority
When developing SDKs or adapters, agents must default to protocol version **v0.9.1** as the primary authority unless explicitly requested otherwise [AGENTS.md:37-45]().

Sources: [AGENTS.md:1-45]()

---

## Repository Conventions & Yarn Workspaces

All Node.js and TypeScript packages inside the repository operate under Yarn workspaces defined in the root configuration [AGENTS.md:75-77](). Standalone packages such as those under `samples/community/` are self-contained and depend on published npm packages rather than the monorepo workspace [samples/community/README.md:1-7]().

### Standard Script Targets
Every workspace exposes standard canonical script targets:
*   `"build"`: TypeScript compilation via `wireit` or `tsc -b`.
*   `"lint"` / `"lint:fix"`: ESLint execution extending `eslint.preset.mjs`.
*   `"test"`: Test runner execution (`vitest`, `node --test`).
*   `"format"` / `"format:check"`: Prettier formatting execution.

Sources: [AGENTS.md:75-84](), [samples/community/README.md:1-17]()

---

## Automated Issue Triage & Management

Issue and pull request triage is automated via `scripts/triage.mjs` and orchestrated through GitHub Actions workflow automation [docs/contributing/triage.md:59-61]().

```mermaid
title "Automated Triage State Machine & Execution Flow"

graph TD
    A["GitHub Issue/PR Event"] --> B["scripts/triage.mjs"]
    B --> C["lastHumanContribution(item, contributions)"]
    C --> D["flagReason(item, contributions, now)"]
    D --> E{"Rule Check"}
    E -->|No Priority / Stale / Unassigned P0-P1| F["Apply status: needs-triage"]
    E -->|External Author Replied| G["externalHasResponded()"]
    G -->|True| H["Clear status: waiting-for-author-response"]
    E -->|Parked / Assigned Issue| I["Skip Automation"]
```
Sources: [scripts/triage.mjs:67-170](), [docs/contributing/triage.md:59-81]()

### Priority Matrix and Staleness Thresholds
Issues are classified into priorities defined in repository documentation:
*   **P0**: Very urgent; requires immediate assignment and is flagged stale after 1 day of inactivity [docs/contributing/triage.md:18](), [scripts/triage.mjs:39]().
*   **P1**: Active work; requires assignment and is flagged stale after 30 days [docs/contributing/triage.md:19](), [scripts/triage.mjs:39]().
*   **P2**: Planned for the next three months (stale threshold: 90 days) [docs/contributing/triage.md:20](), [docs/contributing/triage.md:72]().
*   **P3**: Unplanned backlog items (never flagged for staleness) [docs/contributing/triage.md:21](), [scripts/triage.mjs:37-38]().
*   **P4**: Out of scope; no investment planned [docs/contributing/triage.md:22]().

Sources: [docs/contributing/triage.md:17-23](), [scripts/triage.mjs:28-40]()

---

## Licensing & License Headers

All source code files must include the Apache License 2.0 copyright header [LICENSE:1-15]().

```python
# Copyright 2024 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
```

Header compliance is audited and enforced using validation scripts such as `scripts/fix_licenses.py`.

Sources: [LICENSE:1-15](), [scripts/fix_format.sh:1-162]()

---

# Page: Protocol Specification

# Protocol Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks.py](hooks.py)
- [specification/v0_8/docs/a2ui_extension_specification.md](specification/v0_8/docs/a2ui_extension_specification.md)
- [specification/v0_8/docs/a2ui_protocol.md](specification/v0_8/docs/a2ui_protocol.md)
- [specification/v0_8/docs/custom_catalog_changes.md](specification/v0_8/docs/custom_catalog_changes.md)
- [specification/v0_9/docs/a2ui_custom_functions.md](specification/v0_9/docs/a2ui_custom_functions.md)
- [specification/v0_9/docs/a2ui_extension_specification.md](specification/v0_9/docs/a2ui_extension_specification.md)
- [specification/v0_9/json/client_to_server_list.json](specification/v0_9/json/client_to_server_list.json)
- [specification/v0_9/json/client_to_server_list_wrapper.json](specification/v0_9/json/client_to_server_list_wrapper.json)
- [specification/v0_9/json/server_to_client_list.json](specification/v0_9/json/server_to_client_list.json)
- [specification/v0_9/json/server_to_client_list_wrapper.json](specification/v0_9/json/server_to_client_list_wrapper.json)
- [specification/v0_9_1/docs/a2ui_custom_functions.md](specification/v0_9_1/docs/a2ui_custom_functions.md)
- [specification/v0_9_1/docs/a2ui_extension_specification.md](specification/v0_9_1/docs/a2ui_extension_specification.md)
- [specification/v0_9_1/docs/a2ui_protocol.md](specification/v0_9_1/docs/a2ui_protocol.md)
- [specification/v1_0/README.md](specification/v1_0/README.md)
- [specification/v1_0/docs/a2ui_protocol.md](specification/v1_0/docs/a2ui_protocol.md)
- [specification/v1_0/docs/evolution_guide.md](specification/v1_0/docs/evolution_guide.md)
- [specification/v1_0/extensions/a2a/docs/a2ui_extension_specification.md](specification/v1_0/extensions/a2a/docs/a2ui_extension_specification.md)
- [specification/v1_0/json/agent_to_renderer.json](specification/v1_0/json/agent_to_renderer.json)
- [specification/v1_0/json/catalog_definition.json](specification/v1_0/json/catalog_definition.json)
- [specification/v1_0/json/common_types.json](specification/v1_0/json/common_types.json)
- [specification/v1_0/json/renderer_to_agent.json](specification/v1_0/json/renderer_to_agent.json)
- [specification/v1_0/json/sample.json](specification/v1_0/json/sample.json)
- [specification/v1_0/test/cases/button_checks.json](specification/v1_0/test/cases/button_checks.json)
- [specification/v1_0/test/cases/checkable_components.json](specification/v1_0/test/cases/checkable_components.json)
- [specification/v1_0/test/cases/composition_constraints.json](specification/v1_0/test/cases/composition_constraints.json)
- [specification/v1_0/test/cases/contact_form_example_test.json](specification/v1_0/test/cases/contact_form_example_test.json)
- [specification/v1_0/test/cases/dynamic_value_validation.json](specification/v1_0/test/cases/dynamic_value_validation.json)
- [specification/v1_0/test/cases/function_definitions.json](specification/v1_0/test/cases/function_definitions.json)
- [specification/v1_0/test/cases/icon_checks.json](specification/v1_0/test/cases/icon_checks.json)
- [specification/v1_0/test/cases/initial_state_validation.json](specification/v1_0/test/cases/initial_state_validation.json)
- [specification/v1_0/test/cases/renderer_messages.json](specification/v1_0/test/cases/renderer_messages.json)
- [specification/v1_0/test/run_tests.py](specification/v1_0/test/run_tests.py)
- [specification/v1_0/test/testing_catalog.json](specification/v1_0/test/testing_catalog.json)

</details>



The A2UI protocol is a streaming, JSON-based communication specification designed to exchange user interface definitions and application state between an **Agent** (server-side LLM or logic) and a **Renderer** (client-side UI framework) [specification/v1_0/docs/a2ui_protocol.md:21-24](). It enables progressive, incremental rendering optimized for token-by-token LLM generation.

## Overview of Protocol Versions

A2UI has evolved across multiple versions to refine developer ergonomics, security boundaries, and schema structures. The transition from legacy versions to the current production standards emphasizes a "prompt-first" approach where schemas and catalogs are integrated directly into inference pipelines [specification/v1_0/docs/evolution_guide.md:3-9]().

| Version | Status | Primary Characteristics |
| :--- | :--- | :--- |
| **v0.8** | Legacy | Initial release; structured output with `beginRendering` and `surfaceUpdate`. |
| **v0.9** | Stable | Prompt-first philosophy; introduced `createSurface` and adjacency list structures [specification/v0_9/README.md:1-5](). |
| **v0.9.1** | Production | Current production baseline; core authority for multi-language SDK development. |
| **v1.0** | Candidate | Adds bidirectional RPC (`callRendererFunction`, `callAgentFunction`), single-message instantiation, and security boundaries [specification/v1_0/docs/a2ui_protocol.md:37-41](). |

For detailed analysis of each protocol version, refer to the child specifications:
- [Protocol v0.9 Specification](#2.1) — Deep dive into v0.9 operations, adjacency list models, and JSON Pointer binding [specification/v0_9/README.md:1-5]()
- [Protocol v1.0 Specification](#2.2) — v1.0 RPC calls, capabilities negotiation, directives, and security boundaries [specification/v1_0/docs/a2ui_protocol.md:33-43]()
- [Protocol v0.8 Specification](#2.3) — The legacy v0.8 protocol and streaming mechanisms [specification/v0_8/docs/a2ui_protocol.md:10-18]()
- [Catalogs: Definition & Negotiation](#2.4) — Schema definitions, Basic Catalog, MCP catalog, and versioning rules [specification/v1_0/json/catalog_definition.json:1-15]()
- [Protocol v0.9.1 Specification](#2.5) — Current production version, A2A extensions, and custom functions [specification/v0_9_1/docs/a2ui_protocol.md:13-17]()
- [Express, Elemental & Atom DSL Proposals](#2.6) — Experimental token-efficient inference formats [specification/v1_0/docs/evolution_guide.md:1-5]()

Sources: [specification/v0_9/README.md:1-5](), [specification/v1_0/docs/a2ui_protocol.md:33-43]()

## Message Envelope Model & Surface Lifecycle

Communication occurs via a unidirectional stream of JSON objects from the agent to the renderer, complemented by an interactive return channel for user actions and RPC responses [specification/v1_0/docs/a2ui_protocol.md:45-48](). A **Surface** represents an isolated UI container managed via distinct message lifecycle stages [specification/v1_0/json/agent_to_renderer.json:16-59]().

1. **Initialization**: The agent emits `createSurface` to establish a global `surfaceId`, optionally embedding components and data models directly in a single message [specification/v1_0/json/agent_to_renderer.json:26-45]().
2. **Component Population**: The agent sends `updateComponents` containing a flat list of component nodes [specification/v1_0/json/agent_to_renderer.json:94-114]().
3. **Data Binding**: The agent sends `updateDataModel` to populate state referenced via JSON Pointers (`@path`) [specification/v1_0/json/agent_to_renderer.json:119-147]().
4. **Interaction & RPC**: Users interact with components triggering `action` events or bidirectional function calls (`callRendererFunction` and `callAgentFunction`) [specification/v1_0/json/renderer_to_agent.json:13-74]().
5. **Teardown**: The agent invokes `deleteSurface` to clean up renderer resources [specification/v1_0/json/agent_to_renderer.json:148-160]().

### Bridge: Message Payload to Schema Specification

The following diagram associates high-level message structures with their corresponding JSON Schema files in the codebase.

Title: "Message Payload to Schema Specification"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        msg["Agent Payload Stream"]
        lifecycle["Surface Lifecycle"]
        compTree["Component Tree Definition"]
        dataState["Data Model Synchronization"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        atr["specification/v1_0/json/agent_to_renderer.json"]
        rta["specification/v1_0/json/renderer_to_agent.json"]
        common["specification/v1_0/json/common_types.json"]
        catdef["specification/v1_0/json/catalog_definition.json"]

        cs["CreateSurfaceMessage"]
        uc["UpdateComponentsMessage"]
        ud["UpdateDataModelMessage"]
        ds["DeleteSurfaceMessage"]
        caf["CallAgentFunctionMessage"]
    end

    msg --> atr
    msg --> rta
    lifecycle --> cs
    lifecycle --> ds
    compTree --> uc
    dataState --> ud
    uc -.-> catdef
    ud -.-> common
```
Sources: [specification/v1_0/json/agent_to_renderer.json:1-14](), [specification/v1_0/json/renderer_to_agent.json:1-11](), [specification/v1_0/json/common_types.json:1-6]()

## Evolution Philosophy & Architecture

The A2UI protocol evolution is driven by three core tenets:
- **Prompt-First Design**: Schemas prioritize human readability and LLM token efficiency, utilizing object maps and explicit inline definitions [specification/v1_0/docs/evolution_guide.md:7-17]().
- **Transport Decoupling**: The protocol defines semantic JSON contracts independently of underlying transport layers like WebSockets, SSE, or JSONL [specification/v1_0/docs/a2ui_protocol.md:81-84]().
- **Strict Security & Validation**: Catalogs enforce strict typing, runtime caller authorization (`allowedCallers`), user activation requirements (`requiresUserActivation`), and Unicode UAX #31 identifier naming rules [specification/v1_0/docs/evolution_guide.md:9-21]().

### Bridge: Runtime Pipeline to SDK Entities

This diagram connects protocol processing concepts to runtime classes across the specification test harnesses and core SDKs.

Title: "Runtime Pipeline to SDK Entities"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        stream["Incoming Stream"]
        validation["Schema Verification"]
        stateSync["Surface State Sync"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        proc["MessageProcessor"]
        val["PayloadValidator"]
        model["DataModel"]
        rpc["RpcHandler"]
    end

    stream --> proc
    validation --> val
    val --> model
    model --> rpc
```
Sources: [specification/v1_0/json/agent_to_renderer.json:15-63](), [specification/v1_0/test/run_tests.py:120-153]()

## Related Child Documentation

For deeper technical implementation references, consult the dedicated sub-pages:
- [Protocol v0.9 Specification](#2.1)
- [Protocol v1.0 Specification](#2.2)
- [Protocol v0.8 Specification](#2.3)
- [Catalogs: Definition & Negotiation](#2.4)
- [Protocol v0.9.1 Specification](#2.5)
- [Express, Elemental & Atom DSL Proposals](#2.6)

Sources: [specification/v1_0/docs/a2ui_protocol.md:33-43](), [specification/v0_9/README.md:9-14]()

---

# Page: Protocol v0.9 Specification

# Protocol v0.9 Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [specification/v0_9/docs/a2ui_protocol.md](specification/v0_9/docs/a2ui_protocol.md)
- [specification/v0_9/docs/evolution_guide.md](specification/v0_9/docs/evolution_guide.md)
- [specification/v0_9/json/client_to_server.json](specification/v0_9/json/client_to_server.json)
- [specification/v0_9/json/common_types.json](specification/v0_9/json/common_types.json)
- [specification/v0_9/json/server_to_client.json](specification/v0_9/json/server_to_client.json)
- [specification/v0_9/test/cases/button_checks.json](specification/v0_9/test/cases/button_checks.json)
- [specification/v0_9/test/cases/checkable_components.json](specification/v0_9/test/cases/checkable_components.json)
- [specification/v0_9/test/cases/client_messages.json](specification/v0_9/test/cases/client_messages.json)
- [specification/v0_9/test/cases/contact_form_example.jsonl](specification/v0_9/test/cases/contact_form_example.jsonl)
- [specification/v0_9/test/cases/contact_form_example_test.json](specification/v0_9/test/cases/contact_form_example_test.json)
- [specification/v0_9/test/cases/text_variants.json](specification/v0_9/test/cases/text_variants.json)
- [specification/v0_9/test/run_tests.py](specification/v0_9/test/run_tests.py)
- [specification/v0_9_1/json/server_to_client.json](specification/v0_9_1/json/server_to_client.json)

</details>



The A2UI Protocol v0.9 defines a JSON-based, streaming UI protocol for rendering and updating user interfaces from server-side agents [specification/v0_9/docs/a2ui_protocol.md:11-21](). This specification covers message schemas, surface lifecycles, adjacency list component trees, JSON Pointer data binding, and client-to-server interaction mechanics.

Sources: [specification/v0_9/docs/a2ui_protocol.md:11-21]()

---

## Core Message Types & Surface Lifecycle

Communication flows via a unidirectional stream of JSON objects from the agent (server) to the client [specification/v0_9/docs/a2ui_protocol.md:43-45](). The top-level envelope schema is defined by `server_to_client.json` using a `oneOf` discriminator [specification/v0_9/json/server_to_client.json:7-12]().

### Message Definitions
- **`createSurface`**: Initializes a new UI surface [specification/v0_9/json/server_to_client.json:14-47]() with a `surfaceId`, `catalogId`, optional `theme` reference, and `sendDataModel` configuration [specification/v0_9/json/server_to_client.json:24-40]().
- **`updateComponents`**: Provides an array of component definitions for an existing surface [specification/v0_9/json/server_to_client.json:48-78](). At least one component must carry an `id` of `"root"` [specification/v0_9/json/server_to_client.json:56-56]().
- **`updateDataModel`**: Updates or replaces data within the surface data model at a given `path` using JSON Pointer syntax [specification/v0_9/json/server_to_client.json:79-108](). If `value` is omitted, the key at `path` is removed [specification/v0_9/json/server_to_client.json:97-100]().
- **`deleteSurface`**: Explicitly destroys a surface and frees its client-side state [specification/v0_9/json/server_to_client.json:109-130]().

Title: Surface Lifecycle Message Flow
```mermaid
sequenceDiagram
    participant Agent as "Server Agent"
    participant MessageProcessor as "MessageProcessor"
    participant SurfaceGroupModel as "SurfaceGroupModel"

    Agent->>MessageProcessor: "CreateSurfaceMessage"
    MessageProcessor->>SurfaceGroupModel: "createSurface(surfaceId: main)"
    
    Agent->>MessageProcessor: "UpdateComponentsMessage"
    MessageProcessor->>SurfaceGroupModel: "updateComponents(surfaceId: main, components)"
    
    Agent->>MessageProcessor: "UpdateDataModelMessage"
    MessageProcessor->>SurfaceGroupModel: "updateDataModel(surfaceId: main, path: /user, value: Alice)"
    
    Agent->>MessageProcessor: "DeleteSurfaceMessage"
    MessageProcessor->>SurfaceGroupModel: "deleteSurface(surfaceId: main)"
```
Sources: [specification/v0_9/json/server_to_client.json:7-130](), [specification/v0_9/docs/a2ui_protocol.md:43-55]()

---

## Adjacency List Component Model

Version 0.9 rejects deeply nested JSON trees in favor of a flattened **adjacency list model** defined in `common_types.json` and catalog specifications [specification/v0_9/json/common_types.json:7-62](), [specification/v0_9/json/server_to_client.json:63-70]().

- **`ComponentCommon`**: Every component extends common properties containing a unique `ComponentId` (`id`) and optional `AccessibilityAttributes` (`accessibility`) [specification/v0_9/json/common_types.json:25-36]().
- **`ChildList`**: Manages child composition via two mutually exclusive structures:
  1. A static array of `ComponentId` references [specification/v0_9/json/common_types.json:37-45]().
  2. A dynamic template object referencing a `componentId` and a data model `path` (`ChildList` template) [specification/v0_9/json/common_types.json:47-60]().

Title: Component Tree Resolution and Code Entities
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        RootComp["Root Surface Component"]
        ChildNodes["Child Component List"]
    end

    subgraph CodeSpace["Code Entity Space"]
        NodeResolver["NodeResolver"]
        SurfaceModel["SurfaceModel"]
        ComponentModels["ComponentModels"]
    end

    RootComp -->|parsed by| NodeResolver
    ChildNodes -->|resolved via| SurfaceModel
    NodeResolver --> ComponentModels
```
Sources: [specification/v0_9/json/common_types.json:7-62](), [specification/v0_9/json/server_to_client.json:63-70]()

---

## JSON Pointer Data Binding & DynamicValue Types

A2UI v0.9 establishes a clean boundary between structure and application state via **JSON Pointer data binding** (RFC 6901) [specification/v0_9/json/common_types.json:63-73]().

### `DynamicValue` Taxonomy
Properties accepting agent-driven or reactive data use the `DynamicValue` definition (`common_types.json`), supporting:
1. **Primitives**: Literal `string`, `number`, `boolean`, or `array` [specification/v0_9/json/common_types.json:74-88]().
2. **`DataBinding`**: An object pointing to state via `{ "path": "..." }` [specification/v0_9/json/common_types.json:63-73](), [specification/v0_9/json/common_types.json:90-91]().
3. **`FunctionCall`**: An RPC invocation structure `{ "call": "...", "args": {...}, "returnType": "..." }` [specification/v0_9/json/common_types.json:93-94](), [specification/v0_9/json/common_types.json:200-225]().

### Example: Bound TextField with Checks
```json
{
  "id": "email_field",
  "component": "TextField",
  "label": "Email",
  "value": { "path": "/contact/email" },
  "checks": [
    {
      "condition": {
        "call": "email",
        "args": { "value": { "path": "/contact/email" } },
        "returnType": "boolean"
      },
      "message": "Please enter a valid email address."
    }
  ]
}
```
Sources: [specification/v0_9/json/common_types.json:63-96](), [specification/v0_9/json/common_types.json:200-225](), [specification/v0_9/test/cases/contact_form_example.jsonl:2-2]()

---

## Client-to-Server Messages & Synchronization

While server-to-client messages drive the UI [specification/v0_9/json/server_to_client.json:7-12](), the client communicates user interactions and events back to the server using `client_to_server.json` [specification/v0_9/json/client_to_server.json]().

- **Actions**: Triggered by user widgets (e.g. Button clicks), conveying event names, surface IDs, and context parameters [specification/v0_9/json/client_to_server.json:11-39]().
- **Errors**: Reports client-side errors including `VALIDATION_FAILED` with precise JSON Pointer paths and error messages [specification/v0_9/json/client_to_server.json:40-88]().
- **`sendDataModel` Integration**: When enabled in `createSurface` (`sendDataModel: true`) [specification/v0_9/json/server_to_client.json:36-39](), the client includes the full surface data model state within outbound message metadata [specification/v0_9/docs/a2ui_protocol.md:89-91]().

Title: Client Event Dispatch and Data Synchronization
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        UserAction["User Interaction Event"]
        SyncState["Client Data Model State"]
    end

    subgraph CodeSpace["Code Entity Space"]
        RpcHandler["RpcHandler"]
        DataModel["DataModel"]
        MessageProcessor["MessageProcessor"]
    end

    UserAction -->|triggers| RpcHandler
    DataModel -->|provides context| SyncState
    SyncState -->|attached via sendDataModel| MessageProcessor
```
Sources: [specification/v0_9/json/server_to_client.json:36-39](), [specification/v0_9/json/client_to_server.json:1-98](), [specification/v0_9/docs/a2ui_protocol.md:89-91]()

---

# Page: Protocol v1.0 Specification

# Protocol v1.0 Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [specification/v1_0/docs/a2ui_protocol.md](specification/v1_0/docs/a2ui_protocol.md)
- [specification/v1_0/docs/evolution_guide.md](specification/v1_0/docs/evolution_guide.md)
- [specification/v1_0/json/agent_to_renderer.json](specification/v1_0/json/agent_to_renderer.json)
- [specification/v1_0/json/catalog_definition.json](specification/v1_0/json/catalog_definition.json)
- [specification/v1_0/json/common_types.json](specification/v1_0/json/common_types.json)
- [specification/v1_0/json/renderer_to_agent.json](specification/v1_0/json/renderer_to_agent.json)
- [specification/v1_0/test/cases/button_checks.json](specification/v1_0/test/cases/button_checks.json)
- [specification/v1_0/test/cases/checkable_components.json](specification/v1_0/test/cases/checkable_components.json)
- [specification/v1_0/test/cases/composition_constraints.json](specification/v1_0/test/cases/composition_constraints.json)
- [specification/v1_0/test/cases/contact_form_example_test.json](specification/v1_0/test/cases/contact_form_example_test.json)
- [specification/v1_0/test/cases/dynamic_value_validation.json](specification/v1_0/test/cases/dynamic_value_validation.json)
- [specification/v1_0/test/cases/function_definitions.json](specification/v1_0/test/cases/function_definitions.json)
- [specification/v1_0/test/cases/icon_checks.json](specification/v1_0/test/cases/icon_checks.json)
- [specification/v1_0/test/cases/initial_state_validation.json](specification/v1_0/test/cases/initial_state_validation.json)
- [specification/v1_0/test/cases/renderer_messages.json](specification/v1_0/test/cases/renderer_messages.json)
- [specification/v1_0/test/run_tests.py](specification/v1_0/test/run_tests.py)
- [specification/v1_0/test/testing_catalog.json](specification/v1_0/test/testing_catalog.json)

</details>



## Purpose and Scope

This page specifies the **A2UI Protocol v1.0**, detailing the JSON-based streaming protocol used for agent-driven user interface composition. Version 1.0 introduces bidirectional RPC function calls (`callRendererFunction`, `callAgentFunction`), single-message surface instantiation, strict property prefixing (`@path`, `@call`), function security boundaries (`allowedCallers`, `requiresUserActivation`), composition constraints (`allowedParents`, `allowedChildren`), and UAX #31 identifier standards [specification/v1_0/docs/a2ui_protocol.md:33-42]().

---

## Message Envelope Model & Single-Message Instantiation

The A2UI v1.0 protocol defines communication via a unidirectional stream of JSON envelopes from the agent to the renderer, accompanied by a renderer-to-agent return channel for user actions and RPC events [specification/v1_0/docs/a2ui_protocol.md:45-48]().

### Agent-to-Renderer Messages
The agent-to-renderer message schema (`agent_to_renderer.json`) supports six core message types [specification/v1_0/json/agent_to_renderer.json:7-14]():
- `createSurface`: Initializes a new UI surface. In v1.0, this message optionally accepts inline `components` and `dataModel`, allowing complete UI instantiation in a single payload [specification/v1_0/json/agent_to_renderer.json:22-45]().
- `updateComponents`: Adds or updates component definitions within a surface [specification/v1_0/json/agent_to_renderer.json:100-114]().
- `updateDataModel`: Updates values in the surface's data model using JSON Pointer paths [specification/v1_0/json/agent_to_renderer.json:125-143]().
- `deleteSurface`: Explicitly removes a surface and releases its resources [specification/v1_0/json/agent_to_renderer.json:154-162]().
- `callRendererFunction`: Invokes a function remotely on the renderer [specification/v1_0/docs/evolution_guide.md:9-10]().
- `agentFunctionResponseMessage`: Returns the execution response for a renderer-initiated function call [specification/v1_0/json/agent_to_renderer.json:12-13]().

Diagram: Single-Message Instantiation and Bidirectional RPC Flow
```mermaid
sequenceDiagram
    participant Agent as "Agent SDK (agent_to_renderer.json)"
    participant Renderer as "Renderer Runtime (agent_to_renderer.json#$defs)"

    Note over Agent, Renderer: "Single-Message Instantiation (v1.0)"
    Agent->>+Renderer: "createSurface(surfaceId: 'main', components: [...], dataModel: {...})"
    Note right of Renderer: "Renderer instantiates Surface and root component"
    
    Note over Agent, Renderer: "Bidirectional RPC"
    Agent->>+Renderer: "callRendererFunction(functionCallId: 'call_1', callFunction: {...})"
    Renderer-->>-Agent: "rendererFunctionResponse(functionCallId: 'call_1', value: ...)"

    User->>+Renderer: "Interact with UI (e.g. click button)"
    Renderer->>+Agent: "action(name: 'submit', context: {...})"
    Agent->>+Renderer: "updateDataModel(surfaceId: 'main', path: '/status', value: 'Saved')"
    Agent->>+Renderer: "deleteSurface(surfaceId: 'main')"
```
Sources: [specification/v1_0/docs/a2ui_protocol.md:58-79](), [specification/v1_0/json/agent_to_renderer.json:7-14]()

---

## Directives & Data Binding (`@path`, `@call`)

Protocol directives in v1.0 reserve the leading `@` prefix to distinguish dynamic evaluation bindings from literal data objects [specification/v1_0/docs/evolution_guide.md:21-22]().

- **`@path`**: Used within `DataBinding` (`common_types.json#/$defs/DataBinding`) to resolve JSON Pointer references against the surface data model [specification/v1_0/json/common_types.json:104-114]().
- **`@call`**: Used within `FunctionCall` (`common_types.json#/$defs/FunctionCall`) to specify function execution targets and arguments [specification/v1_0/json/common_types.json:115-154]().
- **Literal Escaping**: Plain objects containing `"path"` or `"call"` without the `@` prefix are treated as literal dictionary values [specification/v1_0/docs/evolution_guide.md:21-22](). Literal leading `@` keys in plain objects must be escaped by doubling the prefix (`"@@path"` -> `"@path"`) [specification/v1_0/docs/evolution_guide.md:21-22]().

Diagram: Directive Resolution Pipeline
```mermaid
flowchart TD
    ValueCheck["Incoming Property Value (common_types.json#$defs/DynamicValue)"] --> IsStringOrNum["Primitive Literal?"]
    IsStringOrNum -- Yes --> RenderLiteral["Render Literal Value"]
    IsStringOrNum -- No --> HasAtPath["Contains @path? (DataBinding)"]
    HasAtPath -- Yes --> ResolveData["Resolve JSON Pointer via DataModel"]
    HasAtPath -- No --> HasAtCall["Contains @call? (FunctionCall)"]
    HasAtCall -- Yes --> InvokeFunc["Evaluate FunctionCall against Catalog"]
    HasAtCall -- No --> LiteralObj["Treat as Literal Object / Escaped @@"]
```
Sources: [specification/v1_0/docs/evolution_guide.md:21-30](), [specification/v1_0/json/common_types.json:104-155]()

---

## Bidirectional RPC & Function Security Boundaries

Version 1.0 formalizes bidirectional function execution with strict security controls defined in catalog function definitions (`catalog_definition.json`) [specification/v1_0/docs/evolution_guide.md:9-10,43-44]().

### Function Security Metadata
Every function defined in a catalog (`catalog_definition.json`) can declare:
- `allowedCallers`: Restricts invocation roles (`rendererOnly`, `agentOnly`, `rendererOrAgent`; defaults to `rendererOnly`) [specification/v1_0/json/catalog_definition.json:134-139]().
- `requiresUserActivation`: Boolean flag (default `false`) indicating whether the function requires a user gesture or activation context. If set to `true`, `allowedCallers` is restricted to `rendererOnly` [specification/v1_0/json/catalog_definition.json:140-159]().

Diagram: Function Security and RPC Structure
```mermaid
classDiagram
    class CatalogDefinition {
        "catalogId: string"
        "components: Object"
        "functions: Object"
    }
    class FunctionDefinition {
        "returnType: string"
        "allowedCallers: enum"
        "requiresUserActivation: boolean"
        "args: JSONSchema"
    }
    class FunctionCall {
        "@call: string"
        "args: Object"
    }
    CatalogDefinition --> FunctionDefinition : "functions (keyed by name)"
    FunctionDefinition --> FunctionCall : "validates"
```
Sources: [specification/v1_0/json/catalog_definition.json:62-68](), [specification/v1_0/json/catalog_definition.json:110-162]()

---

## Catalog Architecture & Composition Constraints

Catalogs are JSON Schema documents defining components, functions, and metadata [specification/v1_0/json/catalog_definition.json:4-10]().

- **Catalog Maps**: Components and functions are structured as JSON object maps keyed by name for $O(1)$ lookups [specification/v1_0/docs/evolution_guide.md:13-13,18-19]().
- **Composition Constraints**: Component definitions can specify `allowedParents` and `allowedChildren` arrays to govern valid tree structures, using `"Surface"` as the canonical root component type [specification/v1_0/docs/evolution_guide.md:33-33](), [specification/v1_0/json/catalog_definition.json:173-188]().
- **UAX #31 Identifiers**: All component names, function names, and argument keys must conform to Unicode Standard Annex #31 naming rules [specification/v1_0/docs/evolution_guide.md:20-20](). Extension metadata keys under `metadata.extensions` are validated against `^[\\p{XID_Start}_][\\p{XID_Continue}]*$` with the `a2ui_` namespace reserved for official extensions [specification/v1_0/json/common_types.json:40-47]().

Diagram: Component Composition Constraints
```mermaid
flowchart TD
    ComponentDef["Component Definition (catalog_definition.json)"] --> ParentCheck{"allowedParents defined?"}
    ParentCheck -- Yes --> ValidateParent["Verify Parent Component Type"]
    ParentCheck -- No --> AllowAllParents["Allow All Parents"]
    ComponentDef --> ChildCheck{"allowedChildren defined?"}
    ChildCheck -- Yes --> ValidateChild["Verify Child Component Type"]
    ChildCheck -- No --> AllowAllChildren["Allow All Children"]
```
Sources: [specification/v1_0/json/catalog_definition.json:163-189](), [specification/v1_0/json/common_types.json:40-47]()

---

## Validation & Testing Pipeline

Protocol compliance is enforced via the test suite runner (`specification/v1_0/test/run_tests.py`) [specification/v1_0/test/run_tests.py:155-200]().

1. **Catalog Aliasing**: Dynamically generates a temporary catalog alias (`TEMP_CATALOG_FILE`) matching `agent_to_renderer.json` expectations [specification/v1_0/test/run_tests.py:70-113]().
2. **AJV Validation**: Executes `ajv validate` using Draft 2020-12 specifications and `ajv-formats` against message test cases [specification/v1_0/test/run_tests.py:120-153]().
3. **Structured Error Codes**: Validates renderer-to-agent error reporting (`renderer_to_agent.json`), including `VALIDATION_FAILED`, `UNALLOWED_PARENT`, `UNALLOWED_CHILD`, and `FUNCTION_FAILED` [specification/v1_0/json/renderer_to_agent.json:78-144]().

Diagram: Specification Test Runner Architecture
```mermaid
flowchart TD
    TestRunner["run_tests.py"] --> Setup["setup_catalog_alias()"]
    Setup --> LoadSuite["Load Test Suite JSON (renderer_messages.json)"]
    LoadSuite --> WriteTemp["Write Test Payload to temp_data.json"]
    WriteTemp --> AjvValidate["validate_ajv(schema_path, TEMP_FILE)"]
    AjvValidate --> AssertResult["Assert Result matches expect_valid"]
    AssertResult --> Cleanup["cleanup_catalog_alias()"]
```
Sources: [specification/v1_0/test/run_tests.py:70-200](), [specification/v1_0/json/renderer_to_agent.json:78-144]()

---

# Page: Protocol v0.8 Specification

# Protocol v0.8 Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [catalogs/README.md](catalogs/README.md)
- [catalogs/mcp/v1/examples/mcp-app-3d-geometry.json](catalogs/mcp/v1/examples/mcp-app-3d-geometry.json)
- [hooks.py](hooks.py)
- [specification/scripts/validate.py](specification/scripts/validate.py)
- [specification/v0_8/docs/a2ui_extension_specification.md](specification/v0_8/docs/a2ui_extension_specification.md)
- [specification/v0_8/docs/a2ui_protocol.md](specification/v0_8/docs/a2ui_protocol.md)
- [specification/v0_8/docs/custom_catalog_changes.md](specification/v0_8/docs/custom_catalog_changes.md)
- [specification/v0_8/json/a2ui_client_capabilities_schema.json](specification/v0_8/json/a2ui_client_capabilities_schema.json)
- [specification/v0_8/json/server_to_client.json](specification/v0_8/json/server_to_client.json)
- [specification/v0_8/json/server_to_client_with_standard_catalog.json](specification/v0_8/json/server_to_client_with_standard_catalog.json)
- [specification/v0_8/json/standard_catalog_definition.json](specification/v0_8/json/standard_catalog_definition.json)
- [specification/v0_9/docs/a2ui_custom_functions.md](specification/v0_9/docs/a2ui_custom_functions.md)
- [specification/v0_9/docs/a2ui_extension_specification.md](specification/v0_9/docs/a2ui_extension_specification.md)
- [specification/v0_9/json/client_to_server_list.json](specification/v0_9/json/client_to_server_list.json)
- [specification/v0_9/json/client_to_server_list_wrapper.json](specification/v0_9/json/client_to_server_list_wrapper.json)
- [specification/v0_9/json/server_to_client_list.json](specification/v0_9/json/server_to_client_list.json)
- [specification/v0_9/json/server_to_client_list_wrapper.json](specification/v0_9/json/server_to_client_list_wrapper.json)
- [specification/v0_9_1/docs/a2ui_custom_functions.md](specification/v0_9_1/docs/a2ui_custom_functions.md)
- [specification/v0_9_1/docs/a2ui_extension_specification.md](specification/v0_9_1/docs/a2ui_extension_specification.md)
- [specification/v0_9_1/docs/a2ui_protocol.md](specification/v0_9_1/docs/a2ui_protocol.md)
- [specification/v1_0/README.md](specification/v1_0/README.md)
- [specification/v1_0/extensions/a2a/docs/a2ui_extension_specification.md](specification/v1_0/extensions/a2a/docs/a2ui_extension_specification.md)
- [specification/v1_0/json/sample.json](specification/v1_0/json/sample.json)
- [typescript/catalogs/mcp/src/catalog.test.ts](typescript/catalogs/mcp/src/catalog.test.ts)
- [typescript/catalogs/mcp/tests/examples/mcp_app_3d_geometry.test.ts](typescript/catalogs/mcp/tests/examples/mcp_app_3d_geometry.test.ts)

</details>



The Protocol v0.8 specification defines the legacy, streaming-first JSON Lines (JSONL) protocol engineered for asynchronous UI generation by Large Language Models (LLMs). It establishes the foundational "Surface" architecture where an agent controls one or more independent UI regions via a unidirectional stream of declarative messages [specification/v0_8/docs/a2ui_protocol.md:55-67]().

## Foundational Architecture

The v0.8 protocol is built upon the clean decoupling of three primary architectural layers:
1. **Component Tree (The Structure)**: A server-provided tree of abstract components describing the UI hierarchy via `surfaceUpdate` messages [specification/v0_8/docs/a2ui_protocol.md:78-82]().
2. **The Data Model (The State)**: A server-provided JSON object containing dynamic values that populate the UI, managed via `dataModelUpdate` messages [specification/v0_8/docs/a2ui_protocol.md:83-84]().
3. **The Widget Registry (The Catalog)**: A client-defined mapping of abstract component types to concrete native widget implementations [specification/v0_8/docs/a2ui_protocol.md:84-85]().

Title: Surface Lifecycle and Code Mapping
```mermaid
sequenceDiagram
    participant Agent as "AgentLLM"
    participant MessageProcessor as "MessageProcessor"
    participant SurfaceModel as "SurfaceModel"
    
    Agent->>MessageProvider: "surfaceUpdate(surfaceId, components[])"
    MessageProvider->>SurfaceModel: "SurfaceUpdateMessageSchema"
    Note over SurfaceModel: "Buffers Component Definitions"
    
    Agent->>MessageProvider: "dataModelUpdate(surfaceId, contents[])"
    MessageProvider->>SurfaceModel: "DataModelUpdateMessageSchema"
    Note over SurfaceModel: "Buffers Data Model State"
    
    Agent->>MessageProvider: "beginRendering(surfaceId, root, catalogId)"
    MessageProvider->>SurfaceModel: "BeginRenderingMessageSchema"
    Note over SurfaceModel: "Reconstructs Tree & Renders UI"
```
Sources: [specification/v0_8/docs/a2ui_protocol.md:55-72](), [specification/v0_8/json/server_to_client.json:1-148](), [renderers/web_core/src/v0_8/schema/server-to-client.ts:17-56]()

## Server-to-Client Messages

The protocol uses a JSONL stream where each line represents a single message conforming to the `A2UI Message Schema` [specification/v0_8/json/server_to_client.json:1-148]().

### 1. beginRendering
Signals the client to initialize and render a surface, referencing a `root` component ID and optional global `styles` [specification/v0_8/json/server_to_client.json:7-31]().

| Property | Type | Description |
| :--- | :--- | :--- |
| `surfaceId` | `string` | Unique identifier for the UI surface [specification/v0_8/json/server_to_client.json:12-15](). |
| `root` | `string` | The ID of the component serving as the root of the UI tree [specification/v0_8/json/server_to_client.json:20-23](). |
| `catalogId` | `string` | (Optional) The identifier of the component catalog to use. Defaults to the standard catalog if omitted [specification/v0_8/json/server_to_client.json:16-19](). |
| `styles` | `object` | (Optional) Global styling directives [specification/v0_8/json/server_to_client.json:24-28](). |

### 2. surfaceUpdate
Provides a list of components to be added to or updated in a surface. v0.8 utilizes a flat adjacency list structure where components reference children by ID [specification/v0_8/docs/a2ui_protocol.md:25-26]().

* **Component Object**: Each component entry contains a unique `id` and a `component` wrapper object defining its specific properties [specification/v0_8/json/server_to_client.json:49-63]().
* **Adjacency Resolution**: Layout components manage child references via explicit lists [renderers/web_core/src/v0_8/schema/server-to-client.ts:178-192]().

### 3. dataModelUpdate
Updates surface state via explicit key-value contents arrays, supporting nested maps represented as adjacency lists [specification/v0_8/json/server_to_client.json:70-134]().

```json
{
  "dataModelUpdate": {
    "surfaceId": "my-surface",
    "contents": [
      { "key": "userName", "valueString": "Alice" },
      { "key": "preferences", "valueMap": [
          { "key": "notifications", "valueBoolean": true }
      ]}
    ]
  }
}
```

### 4. deleteSurface
Removes a designated surface and its associated state from the client [specification/v0_8/json/server_to_client.json:135-146]().

Sources: [specification/v0_8/json/server_to_client.json:1-148](), [renderers/web_core/src/v0_8/schema/server-to-client.ts:17-192]()

## Client-Side Architecture & Code Entities

Renderer implementations process incoming JSON streams through Zod schema validation modules [renderers/web_core/src/v0_8/schema/server-to-client.ts:17-37]().

Title: Schema Parsing and Component Validation Architecture
```mermaid
classDiagram
    class BeginRenderingMessageSchema {
        +surfaceId: string
        +root: string
        +catalogId: string
        +styles: object
    }
    class SurfaceUpdateMessageSchema {
        +surfaceId: string
        +components: ComponentInstanceSchema[]
    }
    class ComponentInstanceSchema {
        +id: string
        +weight: number
        +component: ComponentPropertiesSchema
    }
    class AnyComponentSchema {
        +Text: object
        +Row: object
        +Column: object
        +Button: object
    }

    SurfaceUpdateMessageSchema --> ComponentInstanceSchema : "contains"
    ComponentInstanceSchema --> AnyComponentSchema : "wraps via .component"
```
Sources: [specification/v0_8/docs/a2ui_protocol.md:74-93](), [renderers/web_core/src/v0_8/schema/server-to-client.ts:58-127]()

## A2A Extension Specification & Catalog Negotiation

Client-to-server interaction occurs over the Agent-to-Agent (A2A) extension framework, keeping the primary UI stream unidirectional [specification/v0_8/docs/a2ui_protocol.md:51-54]().

### Extension Parameters
* **URI**: `https://a2ui.org/a2a-extension/a2ui/v0.8` [specification/v0_8/docs/a2ui_extension_specification.md:9]().
* **MIME Type**: Encoded within A2A `DataPart` instances as `application/json+a2ui` [specification/v0_8/docs/a2ui_extension_specification.md:71-75]().
* **Capabilities Schema**: Defined in `a2ui_client_capabilities_schema.json` [specification/v0_8/json/a2ui_client_capabilities_schema.json:1-23]().

Sources: [specification/v0_8/docs/a2ui_extension_specification.md:1-91](), [specification/v0_8/docs/custom_catalog_changes.md:1-58](), [specification/v0_8/json/a2ui_client_capabilities_schema.json:1-23]()

## Standard Catalog v0.8

The Standard Catalog supplies a baseline set of abstract components where properties are nested directly under the component type name key [specification/v0_8/json/server_to_client_with_standard_catalog.json:74-98]().

### Component Categories
* **Layout**: `Row`, `Column`, `List` [specification/v0_8/json/server_to_client_with_standard_catalog.json:165-230]().
* **Display**: `Text`, `Image`, `Icon`, `Divider`, `Video`, `AudioPlayer` [specification/v0_8/json/server_to_client_with_standard_catalog.json:74-160](), [renderers/web_core/src/v0_8/schema/server-to-client.ts:58-79]().
* **Interactive**: `Button`, `TextField`, `Checkbox`, `Slider`, `MultipleChoice`, `DateTimeInput` [specification/v0_8/json/server_to_client_with_standard_catalog.json:280-350]().

Sources: [specification/v0_8/json/server_to_client_with_standard_catalog.json:1-400](), [renderers/web_core/src/v0_8/schema/server-to-client.ts:58-79]()

---

# Page: Catalogs: Definition & Negotiation

# Catalogs: Definition & Negotiation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/a2ui-generate-pydantic-models/scripts/catalog_generators.py](.agents/skills/a2ui-generate-pydantic-models/scripts/catalog_generators.py)
- [catalogs/basic/v1/catalog.json](catalogs/basic/v1/catalog.json)
- [catalogs/mcp/v1/catalog.json](catalogs/mcp/v1/catalog.json)
- [conformance/agent/request_processor.yaml](conformance/agent/request_processor.yaml)
- [dart/a2ui_agent/test/conformance/request_processor_conformance_test.dart](dart/a2ui_agent/test/conformance/request_processor_conformance_test.dart)
- [dart/a2ui_core/lib/src/basic_catalog/v1_0/catalog.g.dart](dart/a2ui_core/lib/src/basic_catalog/v1_0/catalog.g.dart)
- [python/a2ui_agent/tests/conformance/test_macro_conformance.py](python/a2ui_agent/tests/conformance/test_macro_conformance.py)
- [python/a2ui_agent/tests/test_catalog_transformers.py](python/a2ui_agent/tests/test_catalog_transformers.py)
- [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/__init__.py](python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/__init__.py)
- [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/function_apis.py](python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/function_apis.py)
- [python/a2ui_core/src/a2ui/core/catalog/components.py](python/a2ui_core/src/a2ui/core/catalog/components.py)
- [python/a2ui_core/src/a2ui/core/catalog/functions.py](python/a2ui_core/src/a2ui/core/catalog/functions.py)
- [python/a2ui_core/src/a2ui/core/schema/v0_8/catalog_definition.py](python/a2ui_core/src/a2ui/core/schema/v0_8/catalog_definition.py)
- [python/a2ui_core/src/a2ui/core/schema/v1_0/renderer_to_agent.py](python/a2ui_core/src/a2ui/core/schema/v1_0/renderer_to_agent.py)
- [python/a2ui_core/tests/test_catalog_json.py](python/a2ui_core/tests/test_catalog_json.py)
- [python/a2ui_core/tests/test_common_types_schema.py](python/a2ui_core/tests/test_common_types_schema.py)
- [typescript/agents/a2ui_agent/src/processor/generator.ts](typescript/agents/a2ui_agent/src/processor/generator.ts)
- [typescript/agents/a2ui_agent/src/utils/catalog-resolver.ts](typescript/agents/a2ui_agent/src/utils/catalog-resolver.ts)
- [typescript/agents/a2ui_agent/tests/conformance/catalog-resolution.test.ts](typescript/agents/a2ui_agent/tests/conformance/catalog-resolution.test.ts)
- [typescript/agents/a2ui_agent/tests/unit/utils/catalog-resolver.test.ts](typescript/agents/a2ui_agent/tests/unit/utils/catalog-resolver.test.ts)
- [typescript/catalogs/mcp/.gitignore](typescript/catalogs/mcp/.gitignore)
- [typescript/catalogs/mcp/CHANGELOG.md](typescript/catalogs/mcp/CHANGELOG.md)
- [typescript/catalogs/mcp/README.md](typescript/catalogs/mcp/README.md)
- [typescript/catalogs/mcp/package.json](typescript/catalogs/mcp/package.json)
- [typescript/catalogs/mcp/src/catalog.ts](typescript/catalogs/mcp/src/catalog.ts)
- [typescript/catalogs/mcp/src/components/mcp_app.test.ts](typescript/catalogs/mcp/src/components/mcp_app.test.ts)
- [typescript/catalogs/mcp/src/components/mcp_app.ts](typescript/catalogs/mcp/src/components/mcp_app.ts)
- [typescript/catalogs/mcp/src/dynamic-values.ts](typescript/catalogs/mcp/src/dynamic-values.ts)
- [typescript/catalogs/mcp/src/functions/callMcpTool.test.ts](typescript/catalogs/mcp/src/functions/callMcpTool.test.ts)
- [typescript/catalogs/mcp/src/functions/callMcpTool.ts](typescript/catalogs/mcp/src/functions/callMcpTool.ts)
- [typescript/catalogs/mcp/src/index.ts](typescript/catalogs/mcp/src/index.ts)
- [typescript/catalogs/mcp/src/mcp_catalog_config.ts](typescript/catalogs/mcp/src/mcp_catalog_config.ts)
- [typescript/catalogs/mcp/src/testing/frame_test_support.ts](typescript/catalogs/mcp/src/testing/frame_test_support.ts)
- [typescript/scripts/upload_manifest.test.mjs](typescript/scripts/upload_manifest.test.mjs)

</details>



An A2UI Catalog is a JSON Schema file that defines the components, functions, and themes available for an AI agent to use when generating a surface [catalogs/mcp/README.md:1-7](). It acts as a formal contract between the agent (server) and the renderer (client), ensuring that the agent only requests UI elements that the client is capable of rendering [dart/a2ui_core/lib/src/core/renderer_capabilities.dart:37-51]().

## Catalog Structure

A catalog must conform to the A2UI Catalog schema, which organizes capabilities into primary sections. In v1.0, function definitions have been refactored into object maps for $O(1)$ lookups [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/__init__.py:93-105]().

| Section | Description |
| :--- | :--- |
| `catalogId` | A unique string identifier for the catalog [dart/a2ui_core/lib/src/core/renderer_capabilities.dart:41-41](). |
| `components` | A map of component names to their JSON Schema definitions [dart/a2ui_core/test/renderer_capabilities_test.dart:36-39](). |
| `functions` | (v0.9) An array of `FunctionDefinition` objects; (v1.0) An object map of functions [catalogs/mcp/README.md:20-29](). |
| `theme` / `surfaceProperties` | (v0.9) Rigid theme properties; (v1.0) Extensible `surfaceProperties` [conformance/core/validator_v1_0.yaml:156-169](). |

### Logical to Code Entity Mapping: Catalog Schema
The diagram below shows how the logical "Catalog" concept maps to specific code definitions in the protocol specification across versions.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        A["Catalog Definition"]
        B["Component API"]
        C["Function Interface"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space (v1.0)"]
        A --> D["CatalogApi"]
        B --> E["Map<String, ModelComponentApi>"]
        C --> F["Map<String, FunctionImplementation>"]
        
        D --- G["id: string"]
        D --- E
        D --- F
    end
```
Sources: [dart/a2ui_core/lib/src/core/renderer_capabilities.dart:37-51](), [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/__init__.py:93-105]()

## The Basic Catalog & MCP Catalog

The A2UI project maintains a **Basic Catalog** to provide a standard set of UI primitives [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/__init__.py:93-105](). It is designed to be "prompt-first," meaning it includes rich instructions and examples within the schema to guide LLM generation [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/__init__.py:106-114]().

### Core Component Categories (v1.0)
*   **Layout**: `Row`, `Column`, `List`, `Card`, `Tabs`, `Modal` [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/__init__.py:27-33]().
*   **Actions**: `Button` (with variants) [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/__init__.py:34-34]().
*   **Display**: `Text`, `Image`, `Icon`, `Video`, `AudioPlayer`, `Divider` [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/__init__.py:22-33]().
*   **Inputs**: `TextField`, `CheckBox`, `Slider`, `DateTimeInput`, `ChoicePicker` [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/__init__.py:35-39]().

### Model Context Protocol (MCP) Catalog
The A2UI MCP catalog (`catalogs/mcp/`) lets A2UI surfaces invoke Model Context Protocol tools and transform tool results into data model updates [catalogs/mcp/README.md:1-4](). It defines `callMcpTool` and related client-side configuration interfaces [catalogs/mcp/README.md:20-29](). The v1 catalog introduces the `McpApp` component (`A2uiMcpApp`), which renders a sandboxed MCP App inside a surface via a double-iframe bridge [catalogs/mcp/README.md:36-54]().

Sources: [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/__init__.py:22-60](), [catalogs/mcp/README.md:1-54]()

## Catalog Negotiation

Negotiation ensures that the Agent and Renderer agree on the UI language before streaming begins [samples/community/mcp/a2ui-over-mcp-recipe/server.py:80-99]().

1.  **Client Advertisement**: The client sends its `a2uiClientCapabilities` containing `supportedCatalogIds` via `MessageProcessor.getRendererCapabilities` [dart/a2ui_core/lib/src/core/renderer_capabilities.dart:20-51]().
2.  **Inline Catalogs**: If supported, the renderer can provide `inlineCatalogs` definitions directly within capability blocks [dart/a2ui_core/lib/src/core/renderer_capabilities.dart:52-124]().
3.  **Agent Selection**: The agent selects a compatible catalog and initializes the surface via `createSurface` [conformance/core/validator_v1_0.yaml:26-38]().

### Negotiation Flow Diagram

```mermaid
sequenceDiagram
    participant C as "A2uiRecipeApp"
    participant A as "Server"

    Note over C, A: "Handshake via SSE Transport"
    C->>A: "Client(capabilities: {a2ui: {clientCapabilities}})"
    A->>A: "verify_a2ui_capability()"
    A->>C: "ReadResourceContents(a2ui://recipe-form)"
    Note over C: "Renderer initializes surface model with negotiated catalog"
```
Sources: [samples/community/mcp/a2ui-over-mcp-recipe/client/app.ts:111-130](), [samples/community/mcp/a2ui-over-mcp-recipe/server.py:80-101]()

## Defining a Custom Catalog

Custom catalogs allow developers to expose specific design systems to an LLM.

### Authoring Workflow
1.  **Schema Definition**: Create a JSON Schema defining component properties. Identifiers must comply with **Unicode UAX #31** [conformance/core/validator_v1_0.yaml:66-97]().
2.  **Execution & Validation**: `PayloadValidator` and `Catalog` classes compile definitions to validate component payloads, strict mode topology constraints, and reference integrity [conformance/core/validator_v1_0.yaml:187-210]().
3.  **Mandatory Naming Rules**: Component and property keys must be valid identifiers recognized by catalog schema parsers [dart/a2ui_core/lib/src/core/renderer_capabilities.dart:77-102]().

Sources: [conformance/core/validator_v1_0.yaml:66-118](), [.agents/skills/a2ui-generate-pydantic-models/scripts/catalog_generators.py:31-100]()

## Versioning and Changes

*   **v0.8 to v0.9**: Shifted from strict structured output parsing to prompt-first embedded catalog declarations [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/__init__.py:85-90]().
*   **v0.9 to v1.0**: Introduced bidirectional function calling, single-message surface instantiation, and extensible `surfaceProperties` [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/__init__.py:93-105]().
*   **Freestanding Requirement**: v0.9+ catalogs must be freestanding with resolved `$ref` paths, handled by SDK catalog providers [dart/a2ui_agent/test/specification_round_trip_test.dart:33-53]().

Sources: [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/__init__.py:85-105](), [dart/a2ui_agent/test/specification_round_trip_test.dart:33-53]()

---

# Page: Protocol v0.9.1 Specification

# Protocol v0.9.1 Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hooks.py](hooks.py)
- [specification/v0_8/docs/a2ui_extension_specification.md](specification/v0_8/docs/a2ui_extension_specification.md)
- [specification/v0_8/docs/a2ui_protocol.md](specification/v0_8/docs/a2ui_protocol.md)
- [specification/v0_8/docs/custom_catalog_changes.md](specification/v0_8/docs/custom_catalog_changes.md)
- [specification/v0_9/docs/a2ui_custom_functions.md](specification/v0_9/docs/a2ui_custom_functions.md)
- [specification/v0_9/docs/a2ui_extension_specification.md](specification/v0_9/docs/a2ui_extension_specification.md)
- [specification/v0_9/json/client_to_server_list.json](specification/v0_9/json/client_to_server_list.json)
- [specification/v0_9/json/client_to_server_list_wrapper.json](specification/v0_9/json/client_to_server_list_wrapper.json)
- [specification/v0_9/json/server_to_client_list.json](specification/v0_9/json/server_to_client_list.json)
- [specification/v0_9/json/server_to_client_list_wrapper.json](specification/v0_9/json/server_to_client_list_wrapper.json)
- [specification/v0_9_1/docs/a2ui_custom_functions.md](specification/v0_9_1/docs/a2ui_custom_functions.md)
- [specification/v0_9_1/docs/a2ui_extension_specification.md](specification/v0_9_1/docs/a2ui_extension_specification.md)
- [specification/v0_9_1/docs/a2ui_protocol.md](specification/v0_9_1/docs/a2ui_protocol.md)
- [specification/v1_0/README.md](specification/v1_0/README.md)
- [specification/v1_0/extensions/a2a/docs/a2ui_extension_specification.md](specification/v1_0/extensions/a2a/docs/a2ui_extension_specification.md)
- [specification/v1_0/json/sample.json](specification/v1_0/json/sample.json)

</details>



The A2UI Protocol v0.9.1 defines the current production version of the Agent-to-UI streaming standard [specification/v0_9_1/README.md:1-3](). It establishes the core "Prompt-First" specification family, serving as the primary technical authority for SDK work across TypeScript, Python, Dart, Swift, and Kotlin. This document outlines its relationship to v0.9, message architecture, A2A extension wiring, custom function configuration, and core runtime data flows.

## 1. Relationship to v0.9 & Primary Authority for SDK Work

Version 0.9.1 is a production stabilization release built upon the v0.9 prompt-first protocol family [specification/v0_9_1/docs/a2ui_protocol.md:31-35](). While legacy v0.8 focused on strict Structured Output schemas [specification/v0_8/docs/a2ui_protocol.md:19-27](), v0.9.1 optimizes for token efficiency by allowing LLMs to produce JSON directly within in-context prompt boundaries [specification/v0_9_1/docs/a2ui_protocol.md:31-40](). 

v0.9.1 serves as the primary authority for SDK development because it standardizes the modular schema layout (`common_types.json`, `catalogs/basic/catalog.json`, `server_to_client.json`) that all SDK runtime parsers target [specification/v0_9_1/docs/a2ui_protocol.md:37-38]().

| Feature | v0.8 (Legacy) | v0.9.1 (Current Production) |
| :--- | :--- | :--- |
| **Philosophy** | Structured Output First [specification/v0_8/docs/a2ui_protocol.md:19-27]() | Prompt First / In-Context [specification/v0_9_1/docs/a2ui_protocol.md:31-40]() |
| **Data Encoding** | JSON Lines (JSONL) [specification/v0_8/docs/a2ui_protocol.md:86-89]() | JSON Array of Messages [specification/v0_9_1/docs/a2ui_extension_specification.md:178-179]() |
| **MIME Type** | `application/a2ui+json` | `application/a2ui+json` [specification/v0_9_1/docs/a2ui_extension_specification.md:176-176]() |
| **Status** | Legacy [specification/v0_8/README.md:3-3]() | Current Production [specification/v0_9_1/README.md:1-3]() |

Sources: [specification/v0_9_1/README.md:1-3](), [specification/v0_9_1/docs/a2ui_protocol.md:31-43](), [specification/v0_8/docs/a2ui_protocol.md:19-27]()

## 2. Message Architecture & Lifecycle

Communication in v0.9.1 is unidirectional from the server (Agent) to the client (Renderer), structured around isolated UI regions called **Surfaces** [specification/v0_9_1/docs/a2ui_protocol.md:21-46]().

### Server-to-Client Message Types
1.  **`createSurface`**: Signals the client to initialize a new surface ID [specification/v0_9_1/docs/a2ui_protocol.md:26-26]().
2.  **`updateComponents`**: Provides component definitions for building the surface tree [specification/v0_9_1/docs/a2ui_protocol.md:27-27]().
3.  **`updateDataModel`**: Updates or populates the dynamic data bound to components [specification/v0_9_1/docs/a2ui_protocol.md:28-28]().
4.  **`deleteSurface`**: Destroys the surface and unmounts its resources [specification/v0_9_1/docs/a2ui_protocol.md:29-29]().

### Protocol Message Flow
The sequence below illustrates how natural language agent intents translate into concrete `MessageProcessor` and `SurfaceModel` runtime executions.

Protocol Message Flow (Agent to Renderer)
```mermaid
sequenceDiagram
    participant Server as "Agent (Server)"
    participant SDK as "MessageProcessor"
    participant Model as "SurfaceModel (State)"
    participant UI as "Renderer (Client)"

    Server->>+SDK: "createSurface(surfaceId: 'main')"
    SDK->>+Model: "new SurfaceModel('main')"
    Server->>+SDK: "updateComponents(surfaceId: 'main', components: [...])"
    SDK->>+Model: "update SurfaceComponents"
    Server->>+SDK: "updateDataModel(surfaceId: 'main', path: '/user', value: 'Alice')"
    SDK->>+Model: "update DataModel('/user')"
    Model-->>UI: "Signal Update (Reactivity)"
    Server->>+SDK: "deleteSurface(surfaceId: 'main')"
    SDK->>+Model: "dispose SurfaceModel"
```
Sources: [specification/v0_9_1/docs/a2ui_protocol.md:26-78](), [specification/v0_9_1/docs/a2ui_extension_specification.md:178-183]()

## 3. Unified SDK Architecture & Code Entities

The v0.9.1 specification enforces a modular three-tier SDK architecture. Core parsing and state management are isolated from framework-specific rendering.

### Core Runtime Code Entities
*   **`MessageProcessor`**: Parses raw JSON message envelopes and dispatches operations sequentially [specification/v0_9_1/docs/a2ui_extension_specification.md:181-183]().
*   **`SurfaceModel`**: Manages container-level lifecycle, holding component maps and state [specification/v0_9_1/docs/a2ui_protocol.md:26-30]().
*   **`DataModel`**: Implements JSON Pointer-based state retrieval and reactivity [specification/v0_9_1/docs/a2ui_protocol.md:28-28]().
*   **`Catalog`**: Defines valid component structures, property constraints, and function schemas [specification/v0_9/docs/a2ui_custom_functions.md:1-21]().

Core SDK Entity Relationship
```mermaid
classDiagram
    class MessageProcessor {
        +process(jsonArray)
        +validate(message)
    }
    class SurfaceModel {
        +String surfaceId
        +DataModel dataModel
        +Map components
    }
    class DataModel {
        +Object state
        +update(path, value)
    }
    class Catalog {
        +List supportedCatalogIds
        +Boolean acceptsInlineCatalogs
    }

    MessageProcessor ..> SurfaceModel : "mutates"
    SurfaceModel "1" --> "1" DataModel : "contains"
    MessageProcessor ..> Catalog : "validates against"
```
Sources: [specification/v0_9_1/docs/a2ui_protocol.md:26-30](), [specification/v0_9/docs/a2ui_extension_specification.md:44-48](), [specification/v0_9/docs/a2ui_custom_functions.md:1-21]()

## 4. A2A Extension Specification

A2UI v0.9.1 defines an official extension specification for integration with the Agent-to-Agent (A2A) protocol [specification/v0_9_1/docs/a2ui_extension_specification.md:1-6].

### Extension URI & Activation
*   **Extension URI**: `https://a2ui.org/a2a-extension/a2ui/v0.9.1` [specification/v0_9_1/docs/a2ui_extension_specification.md:11-11]().
*   **MIME Type**: Payloads must be embedded within an A2A `DataPart` using `DataPart.data.metadata["mimeType"] = "application/a2ui+json"` [specification/v0_9_1/docs/a2ui_extension_specification.md:176-176]().
*   **Client Capabilities**: Clients transmit supported versions and catalogs via `message.metadata["a2uiClientCapabilities"]` [specification/v0_9_1/docs/a2ui_extension_specification.md:113-115]().
*   **Data Model Sync**: Clients provide current UI state to agents via `message.metadata["a2uiClientDataModel"]` [specification/v0_9_1/docs/a2ui_extension_specification.md:141-143]().

Sources: [specification/v0_9_1/docs/a2ui_extension_specification.md:1-186]()

## 5. Custom Functions Guide & Catalog Schema Validation

Catalog definitions under v0.9.1 support custom functions embedded directly into JSON Schema descriptions [specification/v0_9/docs/a2ui_custom_functions.md:1-5]().

### Defining Custom Functions
Custom functions (such as string manipulation or hardware queries) are declared under the `functions` property of a custom catalog schema [specification/v0_9/docs/a2ui_custom_functions.md:14-22]().

```json
{
  "functions": {
    "trim": {
      "type": "object",
      "properties": {
        "call": {"const": "trim"},
        "args": {
          "type": "object",
          "properties": {
            "value": {"$ref": "common_types.json#/$defs/DynamicString"}
          },
          "required": ["value"]
        },
        "returnType": {"const": "string"}
      },
      "required": ["call", "args"]
    }
  }
}
```

### Validation Flow
When validating function calls, the validator performs:
1.  **Discriminator Lookup**: Inspects the `call` property of the function invocation object [specification/v0_9/docs/a2ui_custom_functions.md:105-108]().
2.  **Schema Matching**: Matches against standard or custom function definitions in the active catalog [specification/v0_9/docs/a2ui_custom_functions.md:109-114]().
3.  **Strict-by-Default Enforcement**: Unrecognized function names fail validation immediately, catching prompt generation errors early [specification/v0_9/docs/a2ui_custom_functions.md:114-117]().

Sources: [specification/v0_9/docs/a2ui_custom_functions.md:1-117]()

---

# Page: Express, Elemental & Atom DSL Proposals

# Express, Elemental & Atom DSL Proposals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conformance/agent/express/compiler.yaml](conformance/agent/express/compiler.yaml)
- [conformance/agent/express/decompiler.yaml](conformance/agent/express/decompiler.yaml)
- [conformance/agent/express/response_streaming.yaml](conformance/agent/express/response_streaming.yaml)
- [conformance/test_data/catalogs/list_item_action_catalog_v09.json](conformance/test_data/catalogs/list_item_action_catalog_v09.json)
- [conformance/test_data/catalogs/list_item_action_catalog_v1_0.json](conformance/test_data/catalogs/list_item_action_catalog_v1_0.json)
- [eval/a2ui_eval/strategies/format.py](eval/a2ui_eval/strategies/format.py)
- [eval/iterative_format_optimizer/skills/inference-format-optimizer/scripts/utils/format_tools.py](eval/iterative_format_optimizer/skills/inference-format-optimizer/scripts/utils/format_tools.py)
- [python/a2ui_agent/src/a2ui/inference_formats/_shared/__init__.py](python/a2ui_agent/src/a2ui/inference_formats/_shared/__init__.py)
- [python/a2ui_agent/src/a2ui/inference_formats/_shared/schema_helper.py](python/a2ui_agent/src/a2ui/inference_formats/_shared/schema_helper.py)
- [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/__init__.py](python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/__init__.py)
- [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/compiler.py](python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/compiler.py)
- [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/decompiler.py](python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/decompiler.py)
- [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/format.py](python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/format.py)
- [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/parser.py](python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/parser.py)
- [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/prompt_generator.py](python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/prompt_generator.py)
- [python/a2ui_agent/src/a2ui/inference_formats/express/compiler.py](python/a2ui_agent/src/a2ui/inference_formats/express/compiler.py)
- [python/a2ui_agent/src/a2ui/inference_formats/express/decompiler.py](python/a2ui_agent/src/a2ui/inference_formats/express/decompiler.py)
- [python/a2ui_agent/tests/conformance/test_skill_conformance.py](python/a2ui_agent/tests/conformance/test_skill_conformance.py)
- [python/a2ui_agent/tests/elemental/test_integration.py](python/a2ui_agent/tests/elemental/test_integration.py)
- [python/a2ui_agent/tests/elemental/test_multi_catalog.py](python/a2ui_agent/tests/elemental/test_multi_catalog.py)
- [python/a2ui_agent/tests/elemental/test_prompt_generator.py](python/a2ui_agent/tests/elemental/test_prompt_generator.py)
- [python/a2ui_agent/tests/express/test_catalogs_and_updates.py](python/a2ui_agent/tests/express/test_catalogs_and_updates.py)
- [python/a2ui_agent/tests/express/test_compiler.py](python/a2ui_agent/tests/express/test_compiler.py)
- [python/a2ui_agent/tests/express/test_parser_decompile.py](python/a2ui_agent/tests/express/test_parser_decompile.py)
- [python/a2ui_agent/tests/test_model_backed_catalogs.py](python/a2ui_agent/tests/test_model_backed_catalogs.py)
- [python/a2ui_agent/tests/test_multi_catalog_inference_formats.py](python/a2ui_agent/tests/test_multi_catalog_inference_formats.py)
- [python/a2ui_agent/tests/test_prompt_examples.py](python/a2ui_agent/tests/test_prompt_examples.py)
- [python/a2ui_agent/tests/test_specification_roundtrip.py](python/a2ui_agent/tests/test_specification_roundtrip.py)
- [specification/proposals/express/a2ui_express.md](specification/proposals/express/a2ui_express.md)
- [typescript/agents/a2ui_agent/src/inference-formats/express/compiler.ts](typescript/agents/a2ui_agent/src/inference-formats/express/compiler.ts)
- [typescript/agents/a2ui_agent/src/inference-formats/express/decompiler.ts](typescript/agents/a2ui_agent/src/inference-formats/express/decompiler.ts)
- [typescript/agents/a2ui_agent/src/inference-formats/express/schema-helper.ts](typescript/agents/a2ui_agent/src/inference-formats/express/schema-helper.ts)
- [typescript/agents/a2ui_agent/tests/unit/inference-formats/express/compiler.test.ts](typescript/agents/a2ui_agent/tests/unit/inference-formats/express/compiler.test.ts)
- [typescript/agents/a2ui_agent/tests/unit/inference-formats/express/decompiler.test.ts](typescript/agents/a2ui_agent/tests/unit/inference-formats/express/decompiler.test.ts)
- [typescript/agents/a2ui_agent/tests/unit/inference-formats/express/schema-helper.test.ts](typescript/agents/a2ui_agent/tests/unit/inference-formats/express/schema-helper.test.ts)

</details>



## Purpose and Scope
This page covers experimental, token-efficient Domain Specific Languages (DSLs) designed for LLM inference in A2UI: **Express DSL** (with its ANTLR grammar `Express.g4`, compiler, and decompiler), **Elemental Markup**, and **Atom S-Expressions**. These formats aim to reduce token consumption by 55% to 70% compared to native JSON wire payloads [specification/proposals/express/a2ui_express.md:1-9]() while maintaining full semantic compatibility with standard A2UI specifications [specification/proposals/express/a2ui_express.md:10-13]().

Sources: `specification/proposals/express/a2ui_express.md:1-13` [specification/proposals/express/a2ui_express.md:1-13]()

---

## 1. A2UI Express DSL

A2UI Express provides a shorthand notation for component trees, data model updates, and function calls, optimized through positional arguments, variable assignments, and Unicode identifiers ([UAX #31](https://www.unicode.org/reports/tr31/)) [specification/proposals/express/a2ui_express.md:34-40]().

### Syntax and Grammar
*   **Variable Declarations & Nesting**: Components are assigned to variable names, with `root` acting as the primary entry point [specification/proposals/express/a2ui_express.md:34-41](). Component IDs containing hyphens are mapped via explicit `id=` keyword parameters [specification/proposals/express/a2ui_express.md:44-54]().
*   **Argument Passing**: Supports positional arguments based on component signatures in `CatalogSchemaHelper` and explicit keyword arguments (`param=value`) [specification/proposals/express/a2ui_express.md:65-70](), `[python/a2ui_agent/src/a2ui/inference_formats/express/compiler.py:80-110]()`.
*   **Primitive Types**: Standard and raw strings (prefixed with `r`), numbers, booleans, and nulls [specification/proposals/express/a2ui_express.md:73-81]().
*   **Data Binding & Templates**: Bound paths are prefixed with `$` (`$/path`), and data assignments map directly to `updateDataModel` messages (`python/a2ui_agent/src/a2ui/inference_formats/express/compiler.py:155-173`) [typescript/agents/a2ui_agent/tests/unit/inference-formats/express/compiler.test.ts:153-173]().

```python
# Express DSL Example
root = Column([welcome, saveButton])
welcome = Text(formatString("Welcome, ${/user/name}!"))
saveButton = Button("Save", "primary", Event("submitDeal", {rep: $/form/rep}))
```

Sources: `specification/proposals/express/a2ui_express.md:1-99` [specification/proposals/express/a2ui_express.md:1-99](), `python/a2ui_agent/tests/express/test_compiler.py:55-108` [python/a2ui_agent/tests/express/test_compiler.py:55-108](), `python/a2ui_agent/src/a2ui/inference_formats/express/compiler.py:1-110` [python/a2ui_agent/src/a2ui/inference_formats/express/compiler.py:1-110]()

---

## 2. A2UI Elemental Markup

A2UI Elemental is an HTML5/JSX-like markup format that compiles to A2UI JSON payloads. It is tailored for models optimized to generate web-standard markup tags.

### Syntax and Grammar
*   **Component Tags**: Components are prefixed with `ui-` in kebab-case (e.g., `<ui-text-field />`) with a unique `id` attribute.
*   **Expressions & Bindings**: Expressions, numbers, booleans, and data paths are wrapped in double-quoted curly braces (e.g., `value="{$/path}"`).
*   **Dynamic Lists**: Specified using surface templates and structural tags.

Sources: `python/a2ui_agent/tests/elemental/test_prompt_generator.py:1-30` [], `python/a2ui_agent/tests/elemental/test_integration.py:1-30` []

---

## 3. A2UI Atom DSL

A2UI Atom uses compact S-expression notation enclosed within `<a2ui>` and `</a2ui>` sentinel tags.

### Syntax and Grammar
*   **Parenthesized Forms**: Every node is expressed as `(ComponentName :key1 val1 :key2 val2 child1 child2 ...)`.
*   **Data & Templates**: State initialization and dynamic repetition are expressed via structured S-expression atoms.
*   **Operations**: Surface lifecycle operations are explicitly modeled as functional calls (e.g., `(surface "id")`, `(updateComponents "id")`, `(updateDataModel "id" :path "/p" :value v)`).

Sources: `python/a2ui_agent/tests/test_model_backed_catalogs.py:1-30` []

---

## 4. Compiler and Decompiler Pipelines

The experimental packages manage bilateral transformations between natural language prompts, DSL tokens, and structured A2UI protocol envelopes via classes such as `ExpressCompiler`, `ExpressDecompiler`, and `CatalogSchemaHelper`.

Title: DSL Compilation Data Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserRequest["User Request"]
        LLM["LLM Inference Engine"]
    end

    subgraph CodeEntitySpace["Code Entity Space (a2ui.inference_formats)"]
        ExpressCompiler["ExpressCompiler"]
        ExpressDecompiler["ExpressDecompiler"]
        CatalogSchemaHelper["CatalogSchemaHelper"]
        setNestedPath["setNestedPath"]
    end

    subgraph A2UIProtocolSpace["A2UI Protocol Space"]
        AgentToRendererMessage["AgentToRendererMessage Envelope"]
    end

    UserRequest --> LLM
    LLM -- "Express DSL Stream" --> ExpressCompiler
    ExpressCompiler -- "Validates against" --> CatalogSchemaHelper
    ExpressCompiler -- "Maps Data Paths via" --> setNestedPath
    ExpressCompiler --> AgentToRendererMessage
    AgentToRendererMessage --> ExpressDecompiler
    ExpressDecompiler --> ExpressCompiler
```

Sources: `python/a2ui_agent/src/a2ui/inference_formats/express/compiler.py:1-195` [python/a2ui_agent/src/a2ui/inference_formats/express/compiler.py:1-195](), `typescript/agents/a2ui_agent/src/inference-formats/express/decompiler.ts:1-137` [typescript/agents/a2ui_agent/src/inference-formats/express/decompiler.ts:1-137]()

Title: Inference and Conformance Mapping
```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        PromptGen["run_prompt_generator.py"]
        Inference["run_inference.py"]
    end

    subgraph CodeEntitySpace["Code Entity Space (conformance/agent/express)"]
        CompilerYAML["compiler.yaml Test Suite"]
        DecompilerYAML["decompiler.yaml Test Suite"]
        ExpressTest["ExpressCompiler / ExpressDecompiler"]
    end

    subgraph A2UIProtocolSpace["A2UI Protocol Space"]
        PayloadValidator["PayloadValidator"]
    end

    PromptGen --> Inference
    Inference --> ExpressTest
    CompilerYAML --> ExpressTest
    DecompilerYAML --> ExpressTest
    ExpressTest --> PayloadValidator
```

Sources: `conformance/agent/express/compiler.yaml:1-50` [conformance/agent/express/compiler.yaml:1-50](), `conformance/agent/express/decompiler.yaml:1-60` [conformance/agent/express/decompiler.yaml:1-60](), `eval/a2ui_eval/strategies/format.py:67-125` [eval/a2ui_eval/strategies/format.py:67-125]()

### Core SDK Classes & Functions

| Class / Module | Role | Source File |
| :--- | :--- | :--- |
| `ExpressCompiler` | Orchestrates parsing and AST traversal for Express DSL. | `python/a2ui_agent/src/a2ui/inference_formats/express/compiler.py` [python/a2ui_agent/src/a2ui/inference_formats/express/compiler.py:1-60]() |
| `ExpressDecompiler` | Reconstructs standard A2UI messages back into Express DSL code. | `typescript/agents/a2ui_agent/src/inference-formats/express/decompiler.ts` [typescript/agents/a2ui_agent/src/inference-formats/express/decompiler.ts:1-43]() |
| `CatalogSchemaHelper` | Crawls catalog definitions for positional parameter mapping and schema validation. | `python/a2ui_agent/src/a2ui/inference_formats/_shared/schema_helper.py` [] |
| `setNestedPath` | Populates nested dictionary or list paths from Express data paths. | `python/a2ui_agent/src/a2ui/inference_formats/express/compiler.py` [python/a2ui_agent/src/a2ui/inference_formats/express/compiler.py:180-211]() |

Sources: `python/a2ui_agent/src/a2ui/inference_formats/express/compiler.py:1-60` [python/a2ui_agent/src/a2ui/inference_formats/express/compiler.py:1-60](), `typescript/agents/a2ui_agent/src/inference-formats/express/decompiler.ts:1-43` [typescript/agents/a2ui_agent/src/inference-formats/express/decompiler.ts:1-43]()

---

## 5. Evaluation Framework & Conformance Suites

The evaluation framework and conformance suites validate token efficiency, compilation error handling (`ExpressParseError`, `ExpressValidationError`), and round-trip fidelity.

### Conformance Suites
*   **`compiler.yaml`**: Verifies compilation rules, variable ID mapping, inline component hoisting, and error reporting (`ParseError`, `ValidationError`) [conformance/agent/express/compiler.yaml:1-40]().
*   **`decompiler.yaml`**: Verifies decompilation back into Express notation, checking round-trip fidelity (`expect_round_trip: true`) and fragment output [conformance/agent/express/decompiler.yaml:1-46]().

Sources: `conformance/agent/express/compiler.yaml:1-40` [conformance/agent/express/compiler.yaml:1-40](), `conformance/agent/express/decompiler.yaml:1-46` [conformance/agent/express/decompiler.yaml:1-46]()

---

# Page: Core Runtime Architecture

# Core Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dart/a2ui_core/CHANGELOG.md](dart/a2ui_core/CHANGELOG.md)
- [dart/a2ui_core/lib/a2ui_core.dart](dart/a2ui_core/lib/a2ui_core.dart)
- [dart/a2ui_core/lib/src/core/catalog.dart](dart/a2ui_core/lib/src/core/catalog.dart)
- [dart/a2ui_core/lib/src/core/messages.dart](dart/a2ui_core/lib/src/core/messages.dart)
- [dart/a2ui_core/lib/src/processing/processor.dart](dart/a2ui_core/lib/src/processing/processor.dart)
- [dart/a2ui_core/lib/src/resolution/node_resolver.dart](dart/a2ui_core/lib/src/resolution/node_resolver.dart)
- [dart/a2ui_core/lib/src/validation/validation_config.dart](dart/a2ui_core/lib/src/validation/validation_config.dart)
- [dart/a2ui_core/lib/src/validation/validator.dart](dart/a2ui_core/lib/src/validation/validator.dart)
- [dart/a2ui_core/test/conformance/message_processor_conformance_test.dart](dart/a2ui_core/test/conformance/message_processor_conformance_test.dart)
- [dart/a2ui_core/test/conformance/validator_conformance_test.dart](dart/a2ui_core/test/conformance/validator_conformance_test.dart)
- [dart/a2ui_core/test/messages_test.dart](dart/a2ui_core/test/messages_test.dart)
- [dart/a2ui_core/test/processor_test.dart](dart/a2ui_core/test/processor_test.dart)
- [dart/a2ui_core/test/reference_schema_test.dart](dart/a2ui_core/test/reference_schema_test.dart)
- [dart/a2ui_core/test/validator_basic_catalog_test.dart](dart/a2ui_core/test/validator_basic_catalog_test.dart)
- [dart/a2ui_core/test/validator_test.dart](dart/a2ui_core/test/validator_test.dart)
- [python/a2ui_agent/tests/parser/test_response_stream.py](python/a2ui_agent/tests/parser/test_response_stream.py)
- [python/a2ui_core/CHANGELOG.md](python/a2ui_core/CHANGELOG.md)
- [python/a2ui_core/src/a2ui/core/catalog/catalog.py](python/a2ui_core/src/a2ui/core/catalog/catalog.py)
- [python/a2ui_core/src/a2ui/core/resolution/component_context.py](python/a2ui_core/src/a2ui/core/resolution/component_context.py)
- [python/a2ui_core/src/a2ui/core/resolution/data_context.py](python/a2ui_core/src/a2ui/core/resolution/data_context.py)
- [python/a2ui_core/src/a2ui/core/resolution/generic_binder.py](python/a2ui_core/src/a2ui/core/resolution/generic_binder.py)
- [python/a2ui_core/src/a2ui/core/state/component_model.py](python/a2ui_core/src/a2ui/core/state/component_model.py)
- [python/a2ui_core/src/a2ui/core/state/surface_components_model.py](python/a2ui_core/src/a2ui/core/state/surface_components_model.py)
- [python/a2ui_core/src/a2ui/core/state/surface_model.py](python/a2ui_core/src/a2ui/core/state/surface_model.py)
- [python/a2ui_core/src/a2ui/core/state/validation_helpers.py](python/a2ui_core/src/a2ui/core/state/validation_helpers.py)
- [python/a2ui_core/src/a2ui/core/validation/__init__.py](python/a2ui_core/src/a2ui/core/validation/__init__.py)
- [python/a2ui_core/src/a2ui/core/validation/payload_validator.py](python/a2ui_core/src/a2ui/core/validation/payload_validator.py)
- [python/a2ui_core/src/a2ui/core/validation/schema_validator.py](python/a2ui_core/src/a2ui/core/validation/schema_validator.py)
- [python/a2ui_core/tests/test_catalog.py](python/a2ui_core/tests/test_catalog.py)
- [python/a2ui_core/tests/test_resolution.py](python/a2ui_core/tests/test_resolution.py)
- [python/a2ui_core/tests/test_state.py](python/a2ui_core/tests/test_state.py)
- [typescript/core/web_core/CHANGELOG.md](typescript/core/web_core/CHANGELOG.md)
- [typescript/core/web_core/README.md](typescript/core/web_core/README.md)
- [typescript/core/web_core/package.json](typescript/core/web_core/package.json)
- [typescript/core/web_core/src/catalog/types.test.ts](typescript/core/web_core/src/catalog/types.test.ts)
- [typescript/core/web_core/src/catalog/types.ts](typescript/core/web_core/src/catalog/types.ts)
- [typescript/core/web_core/src/common/settle_deep.test.ts](typescript/core/web_core/src/common/settle_deep.test.ts)
- [typescript/core/web_core/src/common/settle_deep.ts](typescript/core/web_core/src/common/settle_deep.ts)
- [typescript/core/web_core/src/processing/message-processor.test.ts](typescript/core/web_core/src/processing/message-processor.test.ts)
- [typescript/core/web_core/src/processing/message-processor.ts](typescript/core/web_core/src/processing/message-processor.ts)
- [typescript/core/web_core/src/resolution/data-context.test.ts](typescript/core/web_core/src/resolution/data-context.test.ts)
- [typescript/core/web_core/src/resolution/data-context.ts](typescript/core/web_core/src/resolution/data-context.ts)
- [typescript/core/web_core/src/resolution/generic-binder.test.ts](typescript/core/web_core/src/resolution/generic-binder.test.ts)
- [typescript/core/web_core/src/resolution/generic-binder.ts](typescript/core/web_core/src/resolution/generic-binder.ts)
- [typescript/core/web_core/src/resolution/node-resolver.ts](typescript/core/web_core/src/resolution/node-resolver.ts)
- [typescript/core/web_core/src/rpc/rpc-handler.ts](typescript/core/web_core/src/rpc/rpc-handler.ts)
- [typescript/core/web_core/src/rpc/rpc.test.ts](typescript/core/web_core/src/rpc/rpc.test.ts)
- [typescript/core/web_core/src/state/component-graph-bound.test.ts](typescript/core/web_core/src/state/component-graph-bound.test.ts)
- [typescript/core/web_core/src/state/component-graph-bound.ts](typescript/core/web_core/src/state/component-graph-bound.ts)
- [typescript/core/web_core/src/state/validation-helpers.ts](typescript/core/web_core/src/state/validation-helpers.ts)
- [typescript/core/web_core/src/validation/payload-validator.ts](typescript/core/web_core/src/validation/payload-validator.ts)
- [typescript/core/web_core/tests/conformance/conformance_test.mjs](typescript/core/web_core/tests/conformance/conformance_test.mjs)
- [typescript/core/web_core/tests/timing/message_processor_scaling_test.mjs](typescript/core/web_core/tests/timing/message_processor_scaling_test.mjs)

</details>



The Core Runtime Architecture defines the framework-agnostic engine that powers A2UI across all multi-language SDK implementations (Dart, TypeScript, Python, Swift, and Kotlin). It operates as a central state coordinator responsible for parsing messages, managing reactive state containers, resolving component graphs, validating payloads against catalogs, and executing bidirectional remote procedure calls [blueprints/modules/a2ui_core.blueprint.md:19-35]().

This architecture guarantees uniform behavior whether running headlessly on a backend agent runner or driving native framework renderers (Flutter, Angular, React, Lit, SwiftUI).

### System Architecture Overview
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        MsgProc["Message Ingestion & Routing"]
        StateMan["Reactive State Containers"]
        NodeRes["View Tree Node Resolution"]
        ValEng["Structural & Graph Validation"]
        RpcEngine["Bidirectional RPC Coordination"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        MP["MessageProcessor<br/>(dart/a2ui_core/lib/src/processing/processor.dart)"]
        SGM["SurfaceGroupModel & DataModel<br/>(dart/a2ui_core/lib/src/core/)"]
        NR["NodeResolver<br/>(dart/a2ui_core/lib/src/resolution/node_resolver.dart)"]
        PV["PayloadValidator<br/>(dart/a2ui_core/lib/src/validation/validator.dart)"]
        RPC["RpcHandler<br/>(dart/a2ui_core/lib/src/rpc/rpc_handler.dart)"]
    end

    MsgProc --> MP
    StateMan --> SGM
    NodeRes --> NR
    ValEng --> PV
    RpcEngine --> RPC
```

Sources: [blueprints/modules/a2ui_core.blueprint.md:19-35](), [dart/a2ui_core/lib/src/processing/processor.dart:54-142](), [dart/a2ui_core/lib/src/resolution/node_resolver.dart:130-143](), [dart/a2ui_core/lib/src/validation/validator.dart:103-128]()

---

## 3.1. Message Processing & Version Adapters

Raw agent payloads are ingested and translated through protocol version adapters (`VersionAdapterRegistry`) into uniform `InternalOperation` records. The `MessageProcessor` centralizes this ingestion flow, routing actions such as `createSurface`, `updateComponents`, `updateDataModel`, and `deleteSurface` into the appropriate local `SurfaceGroupModel` [dart/a2ui_core/lib/src/processing/processor.dart:54-84]().

Because different protocol versions (v0.8, v0.9, v1.0) have varying envelope structures and validation rules, adapters isolate format variations, enabling a single runtime instance to manage surfaces across multiple protocol versions simultaneously.

For details, see [Message Processing & Version Adapters](#3.1).

Sources: [dart/a2ui_core/lib/src/processing/processor.dart:54-84]()

---

## 3.2. State Models & Reactivity

The runtime maintains hierarchical UI and data states via decoupled models: `SurfaceGroupModel` containing individual `SurfaceModel` instances, `SurfaceComponentsModel` managing component lookups, and `DataModel` handling JSON Pointer-addressable data structures [blueprints/modules/a2ui_core.blueprint.md:27-29]().

Reactivity is implemented using primitives appropriate to each target language (such as preact signals in TypeScript/Dart, Combine in Swift, and ValueNotifiers in Flutter). When data model values change via `DataModel` setters or watches, bound components automatically receive updates without requiring full-tree re-rendering.

For details, see [State Models & Reactivity](#3.2).

Sources: [blueprints/modules/a2ui_core.blueprint.md:27-29]()

---

## 3.3. Node Resolution & Data Binding

The `NodeResolver` bridges flat component maps and reactive data contexts into a live, hierarchical tree of `ComponentNode` instances [dart/a2ui_core/lib/src/resolution/node_resolver.dart:95-120](). It evaluates property classifications, resolves dynamic expression values (`DynamicValue`), and links template child lists to specific array indices.

Data bindings support two-way synchronization, routing user input from widgets back into the structured `DataModel` while logging structured warnings for any missing data paths or malformed expressions.

For details, see [Node Resolution & Data Binding](#3.3).

Sources: [dart/a2ui_core/lib/src/resolution/node_resolver.dart:95-120]()

---

## 3.4. Validation & Component Graph

Payload integrity is enforced by `PayloadValidator` and component graph analysis utilities. Incoming components are compiled against JSON Schema definitions derived from negotiated catalogs [dart/a2ui_core/lib/src/validation/validator.dart:103-128]().

Graph-level checks inspect the resulting component layout for structural defects such as orphaned nodes, cyclic references, dangling component identifiers, and violations of `allowedParents` or `allowedChildren` composition constraints. Identifiers are verified against UAX #31 requirements to ensure robust symbol naming.

For details, see [Validation & Component Graph](#3.4).

Sources: [dart/a2ui_core/lib/src/validation/validator.dart:103-128]()

---

## 3.5. Expressions, Functions & RPC

Expressions and catalog functions allow dynamic logic evaluation within UI declarations. The runtime includes an expression parser and built-in system functions for data manipulation and index resolution.

For v1.0 capabilities, the `RpcHandler` coordinates asynchronous execution of `callAgentFunction` and `callRendererFunction` messages [blueprints/modules/a2ui_core.blueprint.md:34](). It enforces strict security boundaries, tracking correlation IDs, enforcing timeouts, and validating `allowedCallers` and `requiresUserActivation` declarations.

For details, see [Expressions, Functions & RPC](#3.5).

### Pipeline Processing Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpaceValidation ["Pipeline Processing Flow"]
        Raw["Raw Agent Payload"]
        Parse["Message Parsing & Version Routing"]
        Val["PayloadValidator Schema Checks"]
        Graph["Component Graph Integrity Checks"]
        Res["NodeResolver Live Tree Generation"]
    end

    subgraph CodeEntitySpaceValidation ["Code Entity Architecture"]
        MP_V["MessageProcessor.processMessages<br/>(dart/a2ui_core/lib/src/processing/processor.dart)"]
        PV_V["PayloadValidator.validateComponent<br/>(dart/a2ui_core/lib/src/validation/validator.dart)"]
        CG_V["ComponentGraph Checks<br/>(dart/a2ui_core/lib/src/validation/component_graph.dart)"]
        NR_V["NodeResolver<br/>(dart/a2ui_core/lib/src/resolution/node_resolver.dart)"]
    end

    Raw --> Parse
    Parse --> MP_V
    MP_V --> PV_V
    PV_V --> CG_V
    CG_V --> NR_V
    Val --> PV_V
    Graph --> CG_V
    Res --> NR_V
```

Sources: [blueprints/modules/a2ui_core.blueprint.md:34](), [dart/a2ui_core/lib/src/processing/processor.dart:78-94](), [dart/a2ui_core/lib/src/validation/validator.dart:103-128](), [dart/a2ui_core/lib/src/resolution/node_resolver.dart:130-142]()

---

# Page: Message Processing & Version Adapters

# Message Processing & Version Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dart/a2ui_core/CHANGELOG.md](dart/a2ui_core/CHANGELOG.md)
- [dart/a2ui_core/lib/a2ui_core.dart](dart/a2ui_core/lib/a2ui_core.dart)
- [dart/a2ui_core/lib/src/core/catalog.dart](dart/a2ui_core/lib/src/core/catalog.dart)
- [dart/a2ui_core/lib/src/core/messages.dart](dart/a2ui_core/lib/src/core/messages.dart)
- [dart/a2ui_core/lib/src/processing/processor.dart](dart/a2ui_core/lib/src/processing/processor.dart)
- [dart/a2ui_core/lib/src/resolution/node_resolver.dart](dart/a2ui_core/lib/src/resolution/node_resolver.dart)
- [dart/a2ui_core/lib/src/validation/validation_config.dart](dart/a2ui_core/lib/src/validation/validation_config.dart)
- [dart/a2ui_core/lib/src/validation/validator.dart](dart/a2ui_core/lib/src/validation/validator.dart)
- [dart/a2ui_core/test/conformance/message_processor_conformance_test.dart](dart/a2ui_core/test/conformance/message_processor_conformance_test.dart)
- [dart/a2ui_core/test/conformance/validator_conformance_test.dart](dart/a2ui_core/test/conformance/validator_conformance_test.dart)
- [dart/a2ui_core/test/messages_test.dart](dart/a2ui_core/test/messages_test.dart)
- [dart/a2ui_core/test/processor_test.dart](dart/a2ui_core/test/processor_test.dart)
- [dart/a2ui_core/test/reference_schema_test.dart](dart/a2ui_core/test/reference_schema_test.dart)
- [dart/a2ui_core/test/validator_basic_catalog_test.dart](dart/a2ui_core/test/validator_basic_catalog_test.dart)
- [dart/a2ui_core/test/validator_test.dart](dart/a2ui_core/test/validator_test.dart)
- [python/a2ui_core/src/a2ui/core/__init__.py](python/a2ui_core/src/a2ui/core/__init__.py)
- [python/a2ui_core/src/a2ui/core/exceptions.py](python/a2ui_core/src/a2ui/core/exceptions.py)
- [python/a2ui_core/src/a2ui/core/processing/__init__.py](python/a2ui_core/src/a2ui/core/processing/__init__.py)
- [python/a2ui_core/src/a2ui/core/processing/adapters/base.py](python/a2ui_core/src/a2ui/core/processing/adapters/base.py)
- [python/a2ui_core/src/a2ui/core/processing/adapters/factory.py](python/a2ui_core/src/a2ui/core/processing/adapters/factory.py)
- [python/a2ui_core/src/a2ui/core/processing/adapters/v0_8.py](python/a2ui_core/src/a2ui/core/processing/adapters/v0_8.py)
- [python/a2ui_core/src/a2ui/core/processing/adapters/v0_9.py](python/a2ui_core/src/a2ui/core/processing/adapters/v0_9.py)
- [python/a2ui_core/src/a2ui/core/processing/adapters/v1_0.py](python/a2ui_core/src/a2ui/core/processing/adapters/v1_0.py)
- [python/a2ui_core/src/a2ui/core/processing/message_processor.py](python/a2ui_core/src/a2ui/core/processing/message_processor.py)
- [python/a2ui_core/src/a2ui/core/processing/operations.py](python/a2ui_core/src/a2ui/core/processing/operations.py)
- [python/a2ui_core/src/a2ui/core/rpc/rpc_handler.py](python/a2ui_core/src/a2ui/core/rpc/rpc_handler.py)
- [python/a2ui_core/tests/test_conformance.py](python/a2ui_core/tests/test_conformance.py)
- [python/a2ui_core/tests/test_processing.py](python/a2ui_core/tests/test_processing.py)
- [swift/core/Sources/A2UICore/Models/Node.swift](swift/core/Sources/A2UICore/Models/Node.swift)
- [swift/core/Sources/A2UICore/Models/ResolvedAction.swift](swift/core/Sources/A2UICore/Models/ResolvedAction.swift)
- [swift/core/Sources/A2UICore/Models/SurfaceViewModel.swift](swift/core/Sources/A2UICore/Models/SurfaceViewModel.swift)
- [swift/core/Sources/A2UICore/Processing/MessageErrorMapper.swift](swift/core/Sources/A2UICore/Processing/MessageErrorMapper.swift)
- [swift/core/Sources/A2UICore/Processing/MessageProcessor.swift](swift/core/Sources/A2UICore/Processing/MessageProcessor.swift)
- [swift/core/Sources/A2UICore/Resolution/NodeResolver.swift](swift/core/Sources/A2UICore/Resolution/NodeResolver.swift)
- [swift/core/Sources/A2UICore/State/DataModel.swift](swift/core/Sources/A2UICore/State/DataModel.swift)
- [swift/core/Sources/A2UICore/State/SurfaceComponentsModel.swift](swift/core/Sources/A2UICore/State/SurfaceComponentsModel.swift)
- [swift/core/Tests/A2UICoreTests/MessageErrorMapperTests.swift](swift/core/Tests/A2UICoreTests/MessageErrorMapperTests.swift)
- [swift/core/Tests/A2UICoreTests/MessageProcessorTests.swift](swift/core/Tests/A2UICoreTests/MessageProcessorTests.swift)
- [swift/core/Tests/A2UICoreTests/ModelTests.swift](swift/core/Tests/A2UICoreTests/ModelTests.swift)
- [swift/core/Tests/A2UICoreTests/NodeResolverTests.swift](swift/core/Tests/A2UICoreTests/NodeResolverTests.swift)
- [swift/core/Tests/A2UICoreTests/SurfaceViewModelTests.swift](swift/core/Tests/A2UICoreTests/SurfaceViewModelTests.swift)
- [swift/swiftui/Sources/A2UISwiftUI/A2UIAccessibilityModifier.swift](swift/swiftui/Sources/A2UISwiftUI/A2UIAccessibilityModifier.swift)
- [swift/swiftui/Sources/A2UISwiftUI/ComponentNodeView.swift](swift/swiftui/Sources/A2UISwiftUI/ComponentNodeView.swift)
- [swift/swiftui/Tests/A2UISwiftUITests/SurfaceRedrawTests.swift](swift/swiftui/Tests/A2UISwiftUITests/SurfaceRedrawTests.swift)

</details>



This page covers the core architecture responsible for receiving raw agent payloads, parsing JSON envelopes, dispatching them through protocol-version adapters (v0.8, v0.9, v0.9.1, v1.0) into unified `InternalOperation` instances, and committing these operations to active surface models within `SurfaceGroupModel`.

---

## 1. Overview and Message Ingestion Pipeline

The A2UI runtime handles communication between an Agent and a Renderer via structured JSON payloads (`AgentToRendererMessagePayload`). Regardless of whether payloads arrive as a single envelope or a batched list (`{messages: [...]}`), the ingestion pipeline normalizes them through message parsers and routes them via the core processor [dart/a2ui_core/lib/src/core/messages.dart:28-63]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        MP["MessageProcessor"]
        Parser["MessageParser / AgentToRendererMessage.fromJson"]
        Registry["VersionAdapterRegistry / VersionAdapterFactory"]
        Ops["InternalOperation (InternalCreateSurfaceOp, InternalUpdateComponentsOp)"]
        SGM["SurfaceGroupModel"]
    end

    RawJSON["Raw Agent JSON Payload"] --> Parser
    Parser -->|Parsed Messages| MP
    MP -->|Version Dispatch| Registry
    Registry -->|Normalized| Ops
    Ops -->|Apply State| SGM
```
*Sources: [swift/core/Sources/A2UICore/Processing/MessageProcessor.swift:20-75](), [dart/a2ui_core/lib/src/core/messages.dart:28-86](), [python/a2ui_core/src/a2ui/core/processing/message_processor.py:156-190]()*

---

## 2. Version Adapters and Protocol Evolution

Because A2UI supports multiple protocol versions spanning v0.8 through v1.0, wire formats vary (e.g., `theme` placement in `createSurface`, the introduction of `callRendererFunction` in v1.0, or data model updating rules). The SDKs use a **Version Adapter** pattern to isolate version-specific payload quirks and map them into version-agnostic `InternalOperation` objects.

```mermaid
graph TD
    subcode["Code Entity Space"]
        V08["V08VersionAdapter"]
        V09["V09VersionAdapter"]
        V10["V10VersionAdapter"]
        Factory["VersionAdapterFactory / Registry"]
        Op["InternalOperation"]
    end

    IncomingMsg["AgentToRendererMessage"] --> Factory
    Factory -->|v0.8| V08
    Factory -->|v0.9 / v0.9.1| V09
    Factory -->|v1.0| V10
    V08 -->|Normalized| Op
    V09 -->|Normalized| Op
    V10 -->|Normalized| Op
```
*Sources: [swift/core/Sources/A2UICore/Processing/MessageProcessor.swift:40-75](), [python/a2ui_core/src/a2ui/core/processing/adapters/factory.py:1-50]() (implicit)*

---

## 3. Internal Operations (`InternalOperation`)

Once an incoming message passes validation and schema checks, the version adapter translates it into one of several concrete `InternalOperation` subclasses. These operations encapsulate the exact mutation to be performed on the target surface model:

*   **`InternalCreateSurfaceOp`**: Initializes a new surface with specified catalogs, theme, metadata, and data model.
*   **`InternalUpdateComponentsOp`**: Overrides or updates the component definitions (`SurfaceComponentsModel`) for a given surface.
*   **`InternalUpdateDataModelOp`**: Applies JSON Pointer updates (`path` and `value`) to the surface's `DataModel`.
*   **`InternalDeleteSurfaceOp`**: Tears down and removes an active surface from the surface group.
*   **`InternalCallRendererFunction` / `InternalAgentFunctionResponse`**: Handles RPC interactions introduced in v1.0 [python/a2ui_core/src/a2ui/core/processing/operations.py:70-78]().

*Sources: [python/a2ui_core/src/a2ui/core/processing/operations.py:70-78](), [swift/core/Sources/A2UICore/Processing/MessageProcessor.swift:20-45]()*

---

## 4. Application to `SurfaceGroupModel` and State Models

After operations are extracted and validated, `MessageProcessor` executes them against the `SurfaceGroupModel`. 

```mermaid
graph TD
    subcode["Code Entity Space"]
        Processor["MessageProcessor.process(messages:)"]
        GroupModel["SurfaceGroupModel"]
        Surface["SurfaceModel / SurfaceViewModel"]
        DataMod["DataModel"]
        CompMod["SurfaceComponentsModel"]
    end

    Processor -->|Dispatches Op| GroupModel
    GroupModel -->|Finds / Creates| Surface
    Surface --> DataMod
    Surface --> CompMod
    CompMod & DataMod -->|Triggers UI Rebuild| NodeResolver["NodeResolver.resolveTree()"]
```
*Sources: [swift/core/Sources/A2UICore/Models/SurfaceViewModel.swift:164-178](), [swift/core/Sources/A2UICore/Processing/MessageProcessor.swift:24-75](), [python/a2ui_core/src/a2ui/core/processing/message_processor.py:156-191]()*

---

## 5. Cross-Language Implementation Comparison

Message processing and version adaptation are implemented consistently across all supported SDK languages while leveraging idiom-specific constructs:

| Language | Core Processor Class | Version Adapter Mechanism | State Container | Reactivity Primitive |
| :--- | :--- | :--- | :--- | :--- |
| **TypeScript** | `MessageProcessor` (`@a2ui/web_core`) | `v0_8`, `v0_9`, `v1_0` modules | `SurfaceGroupModel`, `SurfaceModel` | Preact Signals |
| **Python** | `MessageProcessor` (`a2ui_core`) | `VersionAdapterFactory` in `processing/adapters/` | `SurfaceGroupModel`, `SurfaceModel` | Event subscribers / Pydantic models |
| **Dart** | `MessageProcessor` (`a2ui_core`) | `AgentToRendererMessage.fromJson` parsing rules | `SurfaceModel`, `SurfaceComponentsModel` | Stream / EventNotifiers |
| **Swift** | `MessageProcessor` (`A2UICore`) | `VersionAdapterFactory` & `MessageParser` | `SurfaceGroupModel`, `SurfaceViewModel` | Combine `@Published` & `ObservableObject` |

*Sources: [swift/core/Sources/A2UICore/Processing/MessageProcessor.swift:24-75](), [dart/a2ui_core/lib/src/core/messages.dart:28-86](), [python/a2ui_core/src/a2ui/core/processing/message_processor.py:156-191]()*

---

# Page: State Models & Reactivity

# State Models & Reactivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dart/a2ui_core/lib/src/core/component_graph_bound.dart](dart/a2ui_core/lib/src/core/component_graph_bound.dart)
- [dart/a2ui_core/lib/src/core/component_model.dart](dart/a2ui_core/lib/src/core/component_model.dart)
- [dart/a2ui_core/lib/src/core/data_model.dart](dart/a2ui_core/lib/src/core/data_model.dart)
- [dart/a2ui_core/lib/src/core/surface_group_model.dart](dart/a2ui_core/lib/src/core/surface_group_model.dart)
- [dart/a2ui_core/lib/src/core/surface_model.dart](dart/a2ui_core/lib/src/core/surface_model.dart)
- [dart/a2ui_core/lib/src/primitives/event_notifier.dart](dart/a2ui_core/lib/src/primitives/event_notifier.dart)
- [dart/a2ui_core/lib/src/validation/component_graph.dart](dart/a2ui_core/lib/src/validation/component_graph.dart)
- [dart/a2ui_core/test/agent_function_fallback_test.dart](dart/a2ui_core/test/agent_function_fallback_test.dart)
- [dart/a2ui_core/test/binder_lifecycle_test.dart](dart/a2ui_core/test/binder_lifecycle_test.dart)
- [dart/a2ui_core/test/binder_test.dart](dart/a2ui_core/test/binder_test.dart)
- [dart/a2ui_core/test/catalog_json_test.dart](dart/a2ui_core/test/catalog_json_test.dart)
- [dart/a2ui_core/test/component_model_test.dart](dart/a2ui_core/test/component_model_test.dart)
- [dart/a2ui_core/test/composition_constraints_test.dart](dart/a2ui_core/test/composition_constraints_test.dart)
- [dart/a2ui_core/test/composition_scaling_test.dart](dart/a2ui_core/test/composition_scaling_test.dart)
- [dart/a2ui_core/test/conformance/actions_conformance_test.dart](dart/a2ui_core/test/conformance/actions_conformance_test.dart)
- [dart/a2ui_core/test/conformance/message_processor_scaling_conformance_test.dart](dart/a2ui_core/test/conformance/message_processor_scaling_conformance_test.dart)
- [dart/a2ui_core/test/conformance/node_resolution_conformance_test.dart](dart/a2ui_core/test/conformance/node_resolution_conformance_test.dart)
- [dart/a2ui_core/test/contexts_test.dart](dart/a2ui_core/test/contexts_test.dart)
- [dart/a2ui_core/test/data_model_test.dart](dart/a2ui_core/test/data_model_test.dart)
- [dart/a2ui_core/test/event_notifier_test.dart](dart/a2ui_core/test/event_notifier_test.dart)
- [dart/a2ui_core/test/node_resolver_bindings_test.dart](dart/a2ui_core/test/node_resolver_bindings_test.dart)
- [dart/a2ui_core/test/node_resolver_diagnostics_test.dart](dart/a2ui_core/test/node_resolver_diagnostics_test.dart)
- [dart/a2ui_core/test/node_resolver_reentrancy_test.dart](dart/a2ui_core/test/node_resolver_reentrancy_test.dart)
- [dart/a2ui_core/test/node_resolver_test.dart](dart/a2ui_core/test/node_resolver_test.dart)
- [dart/a2ui_core/test/support/timing.dart](dart/a2ui_core/test/support/timing.dart)
- [dart/a2ui_core/test/surface_model_test.dart](dart/a2ui_core/test/surface_model_test.dart)
- [python/a2ui_agent/tests/parser/test_response_stream.py](python/a2ui_agent/tests/parser/test_response_stream.py)
- [python/a2ui_core/CHANGELOG.md](python/a2ui_core/CHANGELOG.md)
- [python/a2ui_core/src/a2ui/core/catalog/catalog.py](python/a2ui_core/src/a2ui/core/catalog/catalog.py)
- [python/a2ui_core/src/a2ui/core/resolution/component_context.py](python/a2ui_core/src/a2ui/core/resolution/component_context.py)
- [python/a2ui_core/src/a2ui/core/resolution/data_context.py](python/a2ui_core/src/a2ui/core/resolution/data_context.py)
- [python/a2ui_core/src/a2ui/core/resolution/generic_binder.py](python/a2ui_core/src/a2ui/core/resolution/generic_binder.py)
- [python/a2ui_core/src/a2ui/core/state/component_model.py](python/a2ui_core/src/a2ui/core/state/component_model.py)
- [python/a2ui_core/src/a2ui/core/state/surface_components_model.py](python/a2ui_core/src/a2ui/core/state/surface_components_model.py)
- [python/a2ui_core/src/a2ui/core/state/surface_model.py](python/a2ui_core/src/a2ui/core/state/surface_model.py)
- [python/a2ui_core/src/a2ui/core/state/validation_helpers.py](python/a2ui_core/src/a2ui/core/state/validation_helpers.py)
- [python/a2ui_core/src/a2ui/core/validation/__init__.py](python/a2ui_core/src/a2ui/core/validation/__init__.py)
- [python/a2ui_core/src/a2ui/core/validation/payload_validator.py](python/a2ui_core/src/a2ui/core/validation/payload_validator.py)
- [python/a2ui_core/src/a2ui/core/validation/schema_validator.py](python/a2ui_core/src/a2ui/core/validation/schema_validator.py)
- [python/a2ui_core/tests/test_catalog.py](python/a2ui_core/tests/test_catalog.py)
- [python/a2ui_core/tests/test_resolution.py](python/a2ui_core/tests/test_resolution.py)
- [python/a2ui_core/tests/test_state.py](python/a2ui_core/tests/test_state.py)
- [swift/core/Sources/A2UICore/Extensions/JSONValue+Path.swift](swift/core/Sources/A2UICore/Extensions/JSONValue+Path.swift)
- [swift/core/Sources/A2UICore/Messages/UpdateDataModelMessage.swift](swift/core/Sources/A2UICore/Messages/UpdateDataModelMessage.swift)
- [swift/core/Tests/A2UIConformanceTests/DataModelConformanceTests.swift](swift/core/Tests/A2UIConformanceTests/DataModelConformanceTests.swift)
- [swift/core/Tests/A2UIConformanceTests/DataModelPointerConformanceTests.swift](swift/core/Tests/A2UIConformanceTests/DataModelPointerConformanceTests.swift)
- [swift/core/Tests/A2UICoreTests/JSONValuePathTests.swift](swift/core/Tests/A2UICoreTests/JSONValuePathTests.swift)

</details>



## Purpose & Scope
This page details the core state models, data management primitives, and reactivity mechanisms implemented across the A2UI multi-language SDKs (Python, Dart, Swift, and TypeScript). These models provide the runtime abstraction layer for surfaces, component hierarchies, JSON Pointer state stores, and reactive evaluation scopes.

Sources: 
- `python/a2ui_core/src/a2ui/core/state/surface_model.py` [python/a2ui_core/src/a2ui/core/state/surface_model.py:29-72]()
- `dart/a2ui_core/lib/src/core/component_model.dart` [dart/a2ui_core/lib/src/core/component_model.dart:29-166]()
- `python/a2ui_core/src/a2ui/core/state/surface_components_model.py` [python/a2ui_core/src/a2ui/core/state/surface_components_model.py:39-59]()

---

## 1. Surface Lifecycle & `SurfaceModel`

The `SurfaceModel` class manages the state tree for an active UI surface within an A2UI client session [python/a2ui_core/src/a2ui/core/state/surface_model.py:29-30](). Each surface encapsulates its own layout tree, data store, active catalogs, and event dispatchers.

### Key Attributes & Methods
* **`id`**: Unique string identifier for the surface.
* **`default_catalog`**: The primary `CatalogApi` used for resolving components and functions when an item specifies no explicit catalog [python/a2ui_core/src/a2ui/core/state/surface_model.py:44-46]().
* **`available_catalogs`**: A registry dictionary mapping catalog identifiers to `CatalogApi` definitions [python/a2ui_core/src/a2ui/core/state/surface_model.py:52-61]().
* **`data_model`**: An instance of `DataModel` holding the flat or hierarchical state backing data bindings [python/a2ui_core/src/a2ui/core/state/surface_model.py:66]().
* **`components_model`**: An instance of `SurfaceComponentsModel` managing the collection of UI components [python/a2ui_core/src/a2ui/core/state/surface_components_model.py:39-44]().
* **Event Dispatchers**: `on_action`, `on_error`, and `on_warning` event sources that notify listeners of user interactions or anomalies [python/a2ui_core/src/a2ui/core/state/surface_model.py:69-71]().

```mermaid
graph TD
    "SurfaceModel" --> "DataModel"
    "SurfaceModel" --> "SurfaceComponentsModel"
    "SurfaceModel" --> "CatalogRegistry"
    "SurfaceComponentsModel" --> "ComponentModel"
    "SurfaceModel" --> "EventSources"

    style "SurfaceModel" fill:#f9f,stroke:#333,stroke-width:2px
```
*Figure 1: Surface State Architecture mapping structural components (`SurfaceModel`, `DataModel`, `SurfaceComponentsModel`) to their underlying code entities.*

Sources: 
- `python/a2ui_core/src/a2ui/core/state/surface_model.py` [python/a2ui_core/src/a2ui/core/state/surface_model.py:29-179]()
- `python/a2ui_core/src/a2ui/core/state/surface_components_model.py` [python/a2ui_core/src/a2ui/core/state/surface_components_model.py:39-59]()

---

## 2. Component State (`ComponentModel` & `SurfaceComponentsModel`)

Individual components and their container graphs are represented by `ComponentModel` and managed in aggregate by `SurfaceComponentsModel`.

### `ComponentModel`
`ComponentModel` tracks a component's instance attributes separately from its renderable properties [dart/a2ui_core/lib/src/core/component_model.dart:24-29](). 
* **`id`**: Component instance ID.
* **`type`**: Component schema name (e.g., `Button`, `Column`).
* **`catalog`**: Optional explicit catalog override (`catalogId`).
* **`properties`**: Mutable map of component properties [dart/a2ui_core/lib/src/core/component_model.dart:46-66]().
* **`onUpdated`**: An `EventNotifier` signaling property mutations [dart/a2ui_core/lib/src/core/component_model.dart:47-50]().

### `SurfaceComponentsModel`
Maintains the mapping of component IDs to `ComponentModel` instances within a surface [python/a2ui_core/src/a2ui/core/state/surface_components_model.py:39-44](). It provides:
* **Topology Validation**: Detects dangling references, unhandled recursive cycles, and self-references [python/a2ui_core/src/a2ui/core/state/validation_helpers.py:54-82]().
* **Child Resolution**: Extracts child references via `get_child_references()` based on catalog schema definitions [python/a2ui_core/src/a2ui/core/state/component_model.py:188-204]().

Sources:
- `dart/a2ui_core/lib/src/core/component_model.dart` [dart/a2ui_core/lib/src/core/component_model.dart:24-197]()
- `python/a2ui_core/src/a2ui/core/state/component_model.py` [python/a2ui_core/src/a2ui/core/state/component_model.py:128-204]()
- `python/a2ui_core/src/a2ui/core/state/surface_components_model.py` [python/a2ui_core/src/a2ui/core/state/surface_components_model.py:39-165]()
- `python/a2ui_core/src/a2ui/core/state/validation_helpers.py` [python/a2ui_core/src/a2ui/core/state/validation_helpers.py:54-184]()

---

## 3. Data Management & JSON Pointer (`DataModel`)

The `DataModel` class provides a standalone observable store for client-side state, executing RFC 6901 JSON Pointer path resolution and reactive signal observation [python/a2ui_core/src/a2ui/core/state/data_model.py:1-50]().

### JSON Pointer Implementation Details
* **Path Parsing (`_parsePointer`)**: Splits paths by `/`, decoding escape sequences (`~1` to `/`, `~0` to `~`) [python/a2ui_core/src/a2ui/core/catalog/catalog.py:148-167]().
* **Security Guards**: Explicitly blocks prototype-pollution keys (`__proto__`, `constructor`, `prototype`) and malformed tilde escapes [python/a2ui_core/src/a2ui/core/state/data_model.py:1-50]().
* **Auto-Vivification**: Automatically allocates nested maps and bounded lists up to `maxAutoVivifyIndex` during path assignment to prevent Out-Of-Memory (OOM) exploits [python/a2ui_core/src/a2ui/core/state/data_model.py:1-50]().

Sources:
- `python/a2ui_core/src/a2ui/core/catalog/catalog.py` [python/a2ui_core/src/a2ui/core/catalog/catalog.py:148-167]()

---

## 4. Evaluation Scopes (`DataContext` & Dynamic Resolution)

The `DataContext` class is a transient scope object instantiated during rendering to resolve dynamic values, expressions, and data bindings (`path`, `@path`, `call`, `@call`) [python/a2ui_core/src/a2ui/core/resolution/data_context.py:107-133]().

```mermaid
graph TD
    "DataContext" --> "ResolveDynamicValue"
    "ResolveDynamicValue" --> "CheckPath"
    "ResolveDynamicValue" --> "CheckCall"
    "ResolveDynamicValue" --> "CheckContainer"
    
    "CheckPath" -->|"Yes"| "DataModelGet"
    "CheckCall" -->|"Yes"| "FunctionHandler"
    "CheckContainer" -->|"Yes"| "RecursiveResolve"

    style "DataContext" fill:#f9f,stroke:#333,stroke-width:2px
```
*Figure 2: Data Resolution & Reactivity Flow connecting `DataContext` evaluation methods to `DataModel` storage lookups.*

### Directives & Safeguards
* **v1.0 Reserved Directives**: Validates single-`@` keys in dynamic objects against `RESERVED_DIRECTIVES` (`@path`, `@call`), requiring prefix doubling (`@@`) for literal usage [python/a2ui_core/src/a2ui/core/resolution/data_context.py:78-105]().
* **Missing Data Warnings**: Dispatches a `MissingDataBindingWarning` when a bound JSON Pointer does not yet exist in the active `DataModel` [python/a2ui_core/src/a2ui/core/resolution/data_context.py:152-168]().

Sources:
- `python/a2ui_core/src/a2ui/core/resolution/data_context.py` [python/a2ui_core/src/a2ui/core/resolution/data_context.py:78-168]()

---

## 5. Reactivity Primitives Across SDKs

Reactivity is achieved through language-specific abstractions bridging data models to UI renderers:

| SDK / Language | Reactivity Primitive | Subscription / Watch Mechanism | Description |
| -------------- | -------------------- | ------------------------------ | ----------- |
| **Dart** | `Signal` / `ReadonlySignal` | `DataModel.watch(path)` | Preact-signals port providing automatic dependency tracking for UI rendering. |
| **Python** | `EventSource` / `Signal` | `Subscription.subscribe(callback)` | Explicit event subscription and callback dispatching for state changes. |
| **Swift** | `@MainActor` / `ObservableObject` | `DataBinding` bridges | Combine and SwiftUI property wrappers integrating data model changes into views. |
| **TypeScript** | `@preact/signals-core` | `signal()` / `effect()` | Fine-grained reactivity linking node props directly to DOM updates. |

Sources:
- `python/a2ui_core/src/a2ui/core/state/surface_model.py` [python/a2ui_core/src/a2ui/core/state/surface_model.py:69-71]()
- `python/a2ui_core/src/a2ui/core/resolution/data_context.py` [python/a2ui_core/src/a2ui/core/resolution/data_context.py:23-23]()

---

# Page: Node Resolution & Data Binding

# Node Resolution & Data Binding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dart/a2ui_core/lib/src/core/common.dart](dart/a2ui_core/lib/src/core/common.dart)
- [dart/a2ui_core/lib/src/core/common_schemas.dart](dart/a2ui_core/lib/src/core/common_schemas.dart)
- [dart/a2ui_core/lib/src/primitives/reference_schema.dart](dart/a2ui_core/lib/src/primitives/reference_schema.dart)
- [dart/a2ui_core/lib/src/resolution/ref_fields.dart](dart/a2ui_core/lib/src/resolution/ref_fields.dart)
- [dart/a2ui_core/lib/src/validation/component_refs.dart](dart/a2ui_core/lib/src/validation/component_refs.dart)
- [swift/core/Sources/A2UICore/Models/Node.swift](swift/core/Sources/A2UICore/Models/Node.swift)
- [swift/core/Sources/A2UICore/Models/ResolvedAction.swift](swift/core/Sources/A2UICore/Models/ResolvedAction.swift)
- [swift/core/Sources/A2UICore/Models/SurfaceViewModel.swift](swift/core/Sources/A2UICore/Models/SurfaceViewModel.swift)
- [swift/core/Sources/A2UICore/Processing/MessageErrorMapper.swift](swift/core/Sources/A2UICore/Processing/MessageErrorMapper.swift)
- [swift/core/Sources/A2UICore/Processing/MessageProcessor.swift](swift/core/Sources/A2UICore/Processing/MessageProcessor.swift)
- [swift/core/Sources/A2UICore/Resolution/NodeResolver.swift](swift/core/Sources/A2UICore/Resolution/NodeResolver.swift)
- [swift/core/Sources/A2UICore/State/DataModel.swift](swift/core/Sources/A2UICore/State/DataModel.swift)
- [swift/core/Sources/A2UICore/State/SurfaceComponentsModel.swift](swift/core/Sources/A2UICore/State/SurfaceComponentsModel.swift)
- [swift/core/Tests/A2UICoreTests/MessageErrorMapperTests.swift](swift/core/Tests/A2UICoreTests/MessageErrorMapperTests.swift)
- [swift/core/Tests/A2UICoreTests/MessageProcessorTests.swift](swift/core/Tests/A2UICoreTests/MessageProcessorTests.swift)
- [swift/core/Tests/A2UICoreTests/ModelTests.swift](swift/core/Tests/A2UICoreTests/ModelTests.swift)
- [swift/core/Tests/A2UICoreTests/NodeResolverTests.swift](swift/core/Tests/A2UICoreTests/NodeResolverTests.swift)
- [swift/core/Tests/A2UICoreTests/SurfaceViewModelTests.swift](swift/core/Tests/A2UICoreTests/SurfaceViewModelTests.swift)
- [swift/swiftui/Sources/A2UISwiftUI/A2UIAccessibilityModifier.swift](swift/swiftui/Sources/A2UISwiftUI/A2UIAccessibilityModifier.swift)
- [swift/swiftui/Sources/A2UISwiftUI/ComponentNodeView.swift](swift/swiftui/Sources/A2UISwiftUI/ComponentNodeView.swift)
- [swift/swiftui/Tests/A2UISwiftUITests/SurfaceRedrawTests.swift](swift/swiftui/Tests/A2UISwiftUITests/SurfaceRedrawTests.swift)
- [typescript/core/web_core/CHANGELOG.md](typescript/core/web_core/CHANGELOG.md)
- [typescript/core/web_core/README.md](typescript/core/web_core/README.md)
- [typescript/core/web_core/package.json](typescript/core/web_core/package.json)
- [typescript/core/web_core/src/catalog/types.test.ts](typescript/core/web_core/src/catalog/types.test.ts)
- [typescript/core/web_core/src/catalog/types.ts](typescript/core/web_core/src/catalog/types.ts)
- [typescript/core/web_core/src/common/settle_deep.test.ts](typescript/core/web_core/src/common/settle_deep.test.ts)
- [typescript/core/web_core/src/common/settle_deep.ts](typescript/core/web_core/src/common/settle_deep.ts)
- [typescript/core/web_core/src/processing/message-processor.test.ts](typescript/core/web_core/src/processing/message-processor.test.ts)
- [typescript/core/web_core/src/processing/message-processor.ts](typescript/core/web_core/src/processing/message-processor.ts)
- [typescript/core/web_core/src/resolution/data-context.test.ts](typescript/core/web_core/src/resolution/data-context.test.ts)
- [typescript/core/web_core/src/resolution/data-context.ts](typescript/core/web_core/src/resolution/data-context.ts)
- [typescript/core/web_core/src/resolution/generic-binder.test.ts](typescript/core/web_core/src/resolution/generic-binder.test.ts)
- [typescript/core/web_core/src/resolution/generic-binder.ts](typescript/core/web_core/src/resolution/generic-binder.ts)
- [typescript/core/web_core/src/resolution/node-resolver.ts](typescript/core/web_core/src/resolution/node-resolver.ts)
- [typescript/core/web_core/src/rpc/rpc-handler.ts](typescript/core/web_core/src/rpc/rpc-handler.ts)
- [typescript/core/web_core/src/rpc/rpc.test.ts](typescript/core/web_core/src/rpc/rpc.test.ts)
- [typescript/core/web_core/src/state/component-graph-bound.test.ts](typescript/core/web_core/src/state/component-graph-bound.test.ts)
- [typescript/core/web_core/src/state/component-graph-bound.ts](typescript/core/web_core/src/state/component-graph-bound.ts)
- [typescript/core/web_core/src/state/validation-helpers.ts](typescript/core/web_core/src/state/validation-helpers.ts)
- [typescript/core/web_core/src/validation/payload-validator.ts](typescript/core/web_core/src/validation/payload-validator.ts)
- [typescript/core/web_core/tests/conformance/conformance_test.mjs](typescript/core/web_core/tests/conformance/conformance_test.mjs)
- [typescript/core/web_core/tests/timing/message_processor_scaling_test.mjs](typescript/core/web_core/tests/timing/message_processor_scaling_test.mjs)

</details>



The node resolution and data binding subsystem transforms the raw, flat component definitions and JSON data models managed by `SurfaceModel` (or `SurfaceComponentsModel` and `DataModel`) into a reactive, hierarchical tree of live component node instances (`[swift/core/Sources/A2UICore/Resolution/NodeResolver.swift:21-28]()`). This page details how property classification, `DynamicValue` resolution, two-way `DataBinding` setters, child lists, template iteration, and expression error propagation are implemented across the core runtime SDKs.

---

## Architecture of the Node Resolver

The `NodeResolver` acts as the primary orchestrator between the flat component dictionary (`SurfaceComponentsModel`) and framework renderers. It maintains component resolution state, schema caches, and dependency tracking (`[swift/core/Sources/A2UICore/Resolution/NodeResolver.swift:64-90]()`).

A node's lifecycle state is dictated by validation and component resolution records, handling missing component definitions, unsupported types, and cyclic ancestry graphs (`[swift/core/Tests/A2UICoreTests/NodeResolverTests.swift:158-191]()`):

```mermaid
graph TD
    SCM["SurfaceComponentsModel"] -->|ProvidesFlatMap| NR["NodeResolver"]
    NR -->|EvaluatesTopology| CN["Node"]
    subgraph NodeStates ["Node Resolution Variants"]
        NS1["resolved"]
        NS2["pending/missing"]
        NS3["unknown-type"]
        NS4["cyclic"]
    end
    CN --> NodeStates
```
*Figure 1: Bridging flat component maps to `NodeResolver` and resolved `Node` code entities.*

Sources: `[swift/core/Sources/A2UICore/Resolution/NodeResolver.swift:64-90]`, `[swift/core/Tests/A2UICoreTests/NodeResolverTests.swift:158-191]()`

---

## Property Classification & `DynamicValue` Resolution

Catalog component schemas dictate how component properties are classified. Properties are categorized into literal types, action bindings, child references, and dynamic value bindings (`[swift/core/Tests/A2UICoreTests/SurfaceViewModelTests.swift:103-160]()`). 

The `DataContext` class coordinates evaluation of dynamic properties. When a property contains a path (`path`) or a function call (`call`), the resolution engine evaluates these expressions against the active data model scope (`[typescript/core/web_core/src/catalog/types.ts:98-112]`).

```mermaid
graph LR
    CP["ComponentProperty"] -->|ClassifiesSchema| GB["GenericBinder"]
    GB -->|ResolvesDynamicValue| DC["DataContext"]
    DC -->|EvaluatesJSONPointer| DM["DataModel"]
    DC -->|InvokesFunction| FH["FunctionImplementation"]
```
*Figure 2: Component property resolution flow from `GenericBinder` to `DataContext` and `DataModel`.*

Sources: `[typescript/core/web_core/src/catalog/types.ts:98-112]`, `[swift/core/Tests/A2UICoreTests/SurfaceViewModelTests.swift:103-160]()`

---

## Data Binding & Two-Way Setters

Data bindings connect component properties to locations in the surface's `DataModel` via JSON Pointer strings. In the TypeScript core, bindings expose snapshot values and mutation capabilities (`[typescript/core/web_core/src/resolution/generic-binder.ts:1-50]()`). In Swift, `DataBinding` provides structured accessors (`[swift/core/Sources/A2UICore/Resolution/NodeResolver.swift:31-60]()`).

Key characteristics of data bindings include:
- **Identity Tracking**: Bindings distinguish between path-based references and literal values (`[swift/core/Sources/A2UICore/Resolution/NodeResolver.swift:50-62]()`).
- **Write Propagation**: Modifying a writable binding updates the underlying `DataModel`, triggering reactive updates across dependent component nodes (`[swift/core/Sources/A2UICore/Resolution/NodeResolver.swift:150-161]()`).
- **Absent Bindings**: Omitted or null dynamic properties are treated as safe null or default values (`[typescript/core/web_core/CHANGELOG.md:16-16]()`).

Sources: `[swift/core/Sources/A2UICore/Resolution/NodeResolver.swift:31-161]`, `[typescript/core/web_core/CHANGELOG.md:16-16]`

---

## Child Lists, References & Templates

Child relationships are governed by schema definitions referencing component identifiers or child lists (`[swift/core/Tests/A2UICoreTests/NodeResolverTests.swift:26-48]()`). The resolver handles multiple child binding shapes:
1. **Single Child References**: Resolves directly to a single child node instance (`[swift/core/Tests/A2UICoreTests/NodeResolverTests.swift:36-38]()`).
2. **Explicit Child Lists**: Resolves an explicit array of component IDs into an ordered list of child nodes (`[swift/core/Tests/A2UICoreTests/NodeResolverTests.swift:39-41]()`).
3. **Data-Driven Templates**: Binds an array path in the `DataModel` and dynamically spawns child nodes per array element, scoping each child's data path accordingly (`[swift/core/Tests/A2UICoreTests/NodeResolverTests.swift:117-125]()`).

Sources: `[swift/core/Tests/A2UICoreTests/NodeResolverTests.swift:26-125]`, `[swift/core/Sources/A2UICore/Resolution/NodeResolver.swift:64-89]()`

---

## Expression Errors & Node States

When expression evaluation fails during property or function resolution (such as invoking an unregistered function or encountering invalid JSON pointers), an `A2uiExpressionError` or expression failure state is triggered (`[typescript/core/web_core/CHANGELOG.md:1-3]()`). 

The runtime handles errors via error callbacks and validation configuration, normalizing failures into structured error records without breaking the entire reactive computation graph (`[swift/core/Sources/A2UICore/Processing/MessageProcessor.swift:110-145]()`). Unresolved components fallback to placeholder nodes carrying pending or unknown states, ensuring rendering stability while missing assets stream in (`[swift/core/Tests/A2UICoreTests/NodeResolverTests.swift:193-212]()`).

Sources: `[typescript/core/web_core/CHANGELOG.md:1-3]`, `[swift/core/Sources/A2UICore/Processing/MessageProcessor.swift:110-145]`, `[swift/core/Tests/A2UICoreTests/NodeResolverTests.swift:193-212]()`

---

# Page: Validation & Component Graph

# Validation & Component Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conformance/agent/direct_json/scaling.yaml](conformance/agent/direct_json/scaling.yaml)
- [conformance/agent/express/scaling.yaml](conformance/agent/express/scaling.yaml)
- [conformance/core/message_processor_scaling.yaml](conformance/core/message_processor_scaling.yaml)
- [conformance/core/validator_v0_8.yaml](conformance/core/validator_v0_8.yaml)
- [conformance/core/validator_v0_9.yaml](conformance/core/validator_v0_9.yaml)
- [conformance/core/validator_v1_0.yaml](conformance/core/validator_v1_0.yaml)
- [conformance/test_data/catalogs/composition_catalog_v1_0.json](conformance/test_data/catalogs/composition_catalog_v1_0.json)
- [dart/a2ui_agent/dart_test.yaml](dart/a2ui_agent/dart_test.yaml)
- [python/a2ui_core/src/a2ui/core/catalog/reference_map.py](python/a2ui_core/src/a2ui/core/catalog/reference_map.py)
- [python/a2ui_core/tests/test_reference_map.py](python/a2ui_core/tests/test_reference_map.py)
- [swift/core/Sources/A2UICore/Catalogs/Catalog.swift](swift/core/Sources/A2UICore/Catalogs/Catalog.swift)
- [swift/core/Sources/A2UICore/Catalogs/FunctionImplementation.swift](swift/core/Sources/A2UICore/Catalogs/FunctionImplementation.swift)
- [swift/core/Sources/A2UICore/Processing/Adapters/BaseVersionAdapter.swift](swift/core/Sources/A2UICore/Processing/Adapters/BaseVersionAdapter.swift)
- [swift/core/Sources/A2UICore/State/DataContext.swift](swift/core/Sources/A2UICore/State/DataContext.swift)
- [swift/core/Sources/A2UICore/State/FunctionHandler.swift](swift/core/Sources/A2UICore/State/FunctionHandler.swift)
- [swift/core/Sources/A2UICore/Validation/GraphTopologyValidator.swift](swift/core/Sources/A2UICore/Validation/GraphTopologyValidator.swift)
- [swift/core/Sources/A2UICore/Validation/PayloadValidator.swift](swift/core/Sources/A2UICore/Validation/PayloadValidator.swift)
- [swift/core/Sources/A2UIJSON/A2UISchemaRegistry.swift](swift/core/Sources/A2UIJSON/A2UISchemaRegistry.swift)
- [swift/core/Tests/A2UIConformanceTests/ConformanceTestHelper.swift](swift/core/Tests/A2UIConformanceTests/ConformanceTestHelper.swift)
- [swift/core/Tests/A2UIConformanceTests/MessageProcessorConformanceTests.swift](swift/core/Tests/A2UIConformanceTests/MessageProcessorConformanceTests.swift)
- [swift/core/Tests/A2UIConformanceTests/ValidatorConformanceTests.swift](swift/core/Tests/A2UIConformanceTests/ValidatorConformanceTests.swift)
- [swift/core/Tests/A2UICoreTests/AgentOnlyFunctionTests.swift](swift/core/Tests/A2UICoreTests/AgentOnlyFunctionTests.swift)
- [swift/core/Tests/A2UICoreTests/CatalogTests.swift](swift/core/Tests/A2UICoreTests/CatalogTests.swift)
- [swift/core/Tests/A2UICoreTests/DataContextTests.swift](swift/core/Tests/A2UICoreTests/DataContextTests.swift)
- [swift/core/Tests/A2UICoreTests/PayloadValidatorTests.swift](swift/core/Tests/A2UICoreTests/PayloadValidatorTests.swift)
- [swift/core/Tests/A2UICoreTests/StateEngineV10Tests.swift](swift/core/Tests/A2UICoreTests/StateEngineV10Tests.swift)
- [swift/core/Tests/A2UIJSONTests/A2UICommonSchemaTests.swift](swift/core/Tests/A2UIJSONTests/A2UICommonSchemaTests.swift)
- [swift/core/Tests/BasicCatalogTests/OpenURLFunctionTests.swift](swift/core/Tests/BasicCatalogTests/OpenURLFunctionTests.swift)
- [swift/swiftui/Tests/A2UISwiftUITests/DataBindingSwiftUITests.swift](swift/swiftui/Tests/A2UISwiftUITests/DataBindingSwiftUITests.swift)
- [swift/swiftui/Tests/A2UISwiftUITests/IntegrationTests.swift](swift/swiftui/Tests/A2UISwiftUITests/IntegrationTests.swift)
- [swift/swiftui/Tests/A2UISwiftUITests/StressTests.swift](swift/swiftui/Tests/A2UISwiftUITests/StressTests.swift)
- [typescript/core/web_core/scripts/generate-standard-defs.mjs](typescript/core/web_core/scripts/generate-standard-defs.mjs)
- [typescript/core/web_core/scripts/generate-superset-common-types.mjs](typescript/core/web_core/scripts/generate-superset-common-types.mjs)
- [typescript/core/web_core/scripts/zod-generator-core.mjs](typescript/core/web_core/scripts/zod-generator-core.mjs)
- [typescript/core/web_core/src/catalog/exclusive_union.ts](typescript/core/web_core/src/catalog/exclusive_union.ts)
- [typescript/core/web_core/src/catalog/reference-map.test.ts](typescript/core/web_core/src/catalog/reference-map.test.ts)
- [typescript/core/web_core/src/catalog/reference-map.ts](typescript/core/web_core/src/catalog/reference-map.ts)
- [typescript/core/web_core/src/catalog/schema_generator.test.ts](typescript/core/web_core/src/catalog/schema_generator.test.ts)
- [typescript/core/web_core/src/catalog/schema_generator.ts](typescript/core/web_core/src/catalog/schema_generator.ts)
- [typescript/core/web_core/src/catalog/schema_generators.test.ts](typescript/core/web_core/src/catalog/schema_generators.test.ts)
- [typescript/core/web_core/src/catalog/schema_loader.ts](typescript/core/web_core/src/catalog/schema_loader.ts)
- [typescript/core/web_core/src/catalog/schema_serializer.test.ts](typescript/core/web_core/src/catalog/schema_serializer.test.ts)
- [typescript/core/web_core/src/catalog/schema_serializer.ts](typescript/core/web_core/src/catalog/schema_serializer.ts)
- [typescript/core/web_core/src/catalog/spec_shape.ts](typescript/core/web_core/src/catalog/spec_shape.ts)
- [typescript/core/web_core/src/common/uax31.ts](typescript/core/web_core/src/common/uax31.ts)
- [typescript/core/web_core/src/expressions/expression_parser.ts](typescript/core/web_core/src/expressions/expression_parser.ts)
- [typescript/core/web_core/src/types/common-types.ts](typescript/core/web_core/src/types/common-types.ts)
- [typescript/core/web_core/src/universal/basic_catalog/components/basic-catalog-a2ui-lit-element.ts](typescript/core/web_core/src/universal/basic_catalog/components/basic-catalog-a2ui-lit-element.ts)
- [typescript/core/web_core/src/v0_8/standard_defs.ts](typescript/core/web_core/src/v0_8/standard_defs.ts)
- [typescript/core/web_core/src/v1_0/renderer-to-agent-schema.test.ts](typescript/core/web_core/src/v1_0/renderer-to-agent-schema.test.ts)
- [typescript/core/web_core/src/v1_0/schema/common-types.ts](typescript/core/web_core/src/v1_0/schema/common-types.ts)
- [typescript/core/web_core/src/v1_0/schema/renderer-to-agent.ts](typescript/core/web_core/src/v1_0/schema/renderer-to-agent.ts)
- [typescript/core/web_core/src/v1_0/scripts/generate-schemas.mjs](typescript/core/web_core/src/v1_0/scripts/generate-schemas.mjs)

</details>



## Purpose and Scope

This page covers the validation and structural analysis systems of the A2UI core runtimes. A2UI enforces strict runtime and compile-time guarantees on incoming message payloads, catalog definitions, and component hierarchies. The validation layer ensures message payloads conform to negotiated catalog schemas, prevents structural malformations (such as circular component references, dangling IDs, and unreachable orphan nodes), validates JSON Pointer paths and UAX #31 identifier naming rules, and enforces security boundaries like `allowedCallers` and `requiresUserActivation`.

Sources: `swift/core/Sources/A2UICore/Validation/PayloadValidator.swift:21-88` [swift/core/Sources/A2UICore/Validation/PayloadValidator.swift](), `swift/core/Sources/A2UICore/State/DataContext.swift:50-66` [swift/core/Sources/A2UICore/State/DataContext.swift]()

---

## Catalog Schema Compilation & Reference Resolution

Catalogs declare component schemas, properties, and supported functions. The core runtime compiles these definitions into reference maps and Zod/JSON schemas using schema loaders and validators to classify how properties reference other components or data models.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CatalogDef["Catalog JSON Definition"]
        CommonTypes["Common Types Spec (v0.9 / v1.0)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Loader["PayloadValidator (swift/core/Sources/A2UICore/Validation/PayloadValidator.swift:25)"]
        SchemaLoader["schema_loader.ts (typescript/core/web_core/src/catalog/schema_loader.ts:38)"]
        CatalogClass["Catalog (swift/core/Sources/A2UICore/Catalogs/Catalog.swift:1)"]
        CommonSchema["A2UICommonSchema (swift/core/Sources/A2UIJSON/A2UISchemaRegistry.swift:1)"]
    end

    CatalogDef --> Loader
    CommonTypes --> Loader
    CatalogDef --> SchemaLoader
    SchemaLoader --> CatalogClass
    CommonSchema --> Loader

    classDef default stroke:#000,fill:none;
```

*Diagram 1: Catalog schema compilation mapping raw catalog declarations to structured validation schemas via `PayloadValidator` and `schema_loader.ts`.*

Sources: `swift/core/Sources/A2UICore/Validation/PayloadValidator.swift:69-88` [swift/core/Sources/A2UICore/Validation/PayloadValidator.swift](), `typescript/core/web_core/src/catalog/schema_loader.ts:38-45` [typescript/core/web_core/src/catalog/schema_loader.ts]()

### RefKind & Envelope Classifications

Component properties are inspected to determine their reference structure and envelope constraints:
- **Envelope Keys**: Component schemas are checked against restricted envelope keys (`id`, `component`, `catalogId`, `metadata`) to ensure they are declared correctly [swift/core/Sources/A2UICore/Validation/PayloadValidator.swift:35-41]().
- **Reference Resolution**: Resolves standard protocol definitions from common types as well as local `#/$defs/...` pointers within root documents [typescript/core/web_core/src/catalog/schema_loader.ts:63-95]().

Sources: `swift/core/Sources/A2UICore/Validation/PayloadValidator.swift:35-88` [swift/core/Sources/A2UICore/Validation/PayloadValidator.swift](), `typescript/core/web_core/src/catalog/schema_loader.ts:63-95` [typescript/core/web_core/src/catalog/schema_loader.ts]()

---

## Component Graph Topology & Integrity Checks

Graph validation ensures that component batches sent via `updateComponents` or `createSurface` form a valid directed acyclic graph (DAG) rooted in the surface layout.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Payload["Incoming updateComponents Payload"]
        Topology["Component Hierarchy / DAG"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Validator["PayloadValidator (swift/core/Sources/A2UICore/Validation/PayloadValidator.swift:25)"]
        GraphValidator["GraphTopologyValidator (swift/core/Sources/A2UICore/Validation/GraphTopologyValidator.swift:1)"]
        TestFile["PayloadValidatorTests (swift/core/Tests/A2UICoreTests/PayloadValidatorTests.swift:23)"]
        YamlSpec["validator_v1_0.yaml (conformance/core/validator_v1_0.yaml:187)"]
    end

    Payload --> Validator
    Validator --> GraphValidator
    YamlSpec --> TestFile
    TestFile --> Validator

    classDef default stroke:#000,fill:none;
```

*Diagram 2: Component reference validation pipeline bridging payload verification to structural graph checks.*

Sources: `swift/core/Sources/A2UICore/Validation/PayloadValidator.swift:96-161` [swift/core/Sources/A2UICore/Validation/PayloadValidator.swift](), `conformance/core/validator_v1_0.yaml:187-220` [conformance/core/validator_v1_0.yaml]()

### Structural Constraints Checked
1. **Dangling References**: Every component ID referenced via child properties must exist within the component batch or surface model [conformance/core/validator_v1_0.yaml:212-220]().
2. **Cycle Detection**: The graph must be acyclic. Recursive parent-child loops throw validation errors (`Circular component reference`) [conformance/core/validator_v1_0.yaml:187-211]().
3. **Orphan Identification**: Components defined in the batch that are unreachable from the surface root are flagged or omitted during node resolution.
4. **Parent/Child Restrictions**: Enforces catalog-defined rules regarding allowed parent and child component types.

Sources: `conformance/core/validator_v1_0.yaml:187-220` [conformance/core/validator_v1_0.yaml](), `swift/core/Sources/A2UICore/Validation/PayloadValidator.swift:96-161` [swift/core/Sources/A2UICore/Validation/PayloadValidator.swift]()

---

## Path Syntax, Expressions & Recursion Limits

Message payloads frequently embed JSON Pointer paths, data bindings, and dynamic function calls. The validation layer inspects payloads prior to state application.

- **JSON Pointer Syntax**: Paths must conform to RFC 6901 standards. Absolute and relative paths are resolved via `DataModel.absolutePath(for:in:)` [swift/core/Sources/A2UICore/State/DataContext.swift:70-73]().
- **Protocol Version Diffs**: 
  - `v0.9` mode validates plain `'path'` and `'call'` properties [swift/core/Sources/A2UICore/State/DataContext.swift:107-116]().
  - `v1.0` mode validates `@path` and `@call` directives while ignoring legacy un-prefixed keys unless escaped with prefix doubling (`@@path`) [swift/core/Sources/A2UICore/State/DataContext.swift:50-66, 101-117]().
- **UAX #31 Identifiers**: Component IDs, types, and directives must conform to Unicode Standard Annex #31 for identifier syntax and lexical safety [typescript/core/web_core/src/common/uax31.ts:1]().

Sources: `swift/core/Sources/A2UICore/State/DataContext.swift:50-117` [swift/core/Sources/A2UICore/State/DataContext.swift](), `typescript/core/web_core/src/common/uax31.ts:1-1` [typescript/core/web_core/src/common/uax31.ts]()

---

## Structured Error Codes & Validation Exceptions

When validation or graph integrity checks fail, the A2UI SDK throws structured exceptions containing machine-readable error codes and JSON Pointer path details.

| Exception Class / Error | Default Error Code | Description |
|-------------------------|-------------------|-------------|
| `A2UIValidationError` | `VALIDATION_FAILED` / `invalid_value` | Thrown when JSON schema validation, pointer syntax, or component graph topology checks fail. Contains `A2UIErrorDetail` lists [swift/core/Sources/A2UICore/Validation/PayloadValidator.swift:54-63, 138-153](). |
| `INVALID_RESERVED_KEY` | `INVALID_RESERVED_KEY` | Thrown when an unrecognized reserved protocol directive starting with `@` is encountered in a v1.0 dynamic object [swift/core/Sources/A2UICore/State/DataContext.swift:54-63](). |
| `EXPRESSION_ERROR` | `EXPRESSION_ERROR` | Thrown during string interpolation, function evaluation, or security boundary violations (e.g., calling an `agentOnly` function from a renderer) [swift/core/Sources/A2UICore/State/DataContext.swift:156-162](). |
| `functionNotFound` | `function_not_found` | Thrown when a function call cannot be resolved to an implementation within the active catalog [swift/core/Sources/A2UICore/State/DataContext.swift:146-152](). |

Sources: `swift/core/Sources/A2UICore/Validation/PayloadValidator.swift:50-65` [swift/core/Sources/A2UICore/Validation/PayloadValidator.swift](), `swift/core/Sources/A2UICore/State/DataContext.swift:50-162` [swift/core/Sources/A2UICore/State/DataContext.swift]()

---

# Page: Expressions, Functions & RPC

# Expressions, Functions & RPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blueprints/modules/a2ui_core.blueprint.md](blueprints/modules/a2ui_core.blueprint.md)
- [conformance/core/expressions.yaml](conformance/core/expressions.yaml)
- [conformance/core/functions.yaml](conformance/core/functions.yaml)
- [conformance/core/rpc_functions.yaml](conformance/core/rpc_functions.yaml)
- [dart/a2ui_core/lib/src/expressions/expression_parser.dart](dart/a2ui_core/lib/src/expressions/expression_parser.dart)
- [dart/a2ui_core/lib/src/primitives/errors.dart](dart/a2ui_core/lib/src/primitives/errors.dart)
- [dart/a2ui_core/lib/src/primitives/uax31.dart](dart/a2ui_core/lib/src/primitives/uax31.dart)
- [dart/a2ui_core/lib/src/resolution/data_context.dart](dart/a2ui_core/lib/src/resolution/data_context.dart)
- [dart/a2ui_core/lib/src/resolution/validation_result_coercion.dart](dart/a2ui_core/lib/src/resolution/validation_result_coercion.dart)
- [dart/a2ui_core/test/conformance/conformance_harness.dart](dart/a2ui_core/test/conformance/conformance_harness.dart)
- [dart/a2ui_core/test/conformance/conformance_harness_test.dart](dart/a2ui_core/test/conformance/conformance_harness_test.dart)
- [dart/a2ui_core/test/conformance/expressions_conformance_test.dart](dart/a2ui_core/test/conformance/expressions_conformance_test.dart)
- [dart/a2ui_core/test/conformance/rpc_conformance_test.dart](dart/a2ui_core/test/conformance/rpc_conformance_test.dart)
- [dart/a2ui_core/test/errors_test.dart](dart/a2ui_core/test/errors_test.dart)
- [dart/a2ui_core/test/expressions_test.dart](dart/a2ui_core/test/expressions_test.dart)
- [dart/a2ui_core/test/uax31_test.dart](dart/a2ui_core/test/uax31_test.dart)
- [dart/a2ui_core/test/validation_result_coercion_test.dart](dart/a2ui_core/test/validation_result_coercion_test.dart)
- [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/expression_parser.py](python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/expression_parser.py)
- [python/a2ui_core/src/a2ui/core/basic_catalog/__init__.py](python/a2ui_core/src/a2ui/core/basic_catalog/__init__.py)
- [python/a2ui_core/src/a2ui/core/basic_catalog/v0_9/function_impls.py](python/a2ui_core/src/a2ui/core/basic_catalog/v0_9/function_impls.py)
- [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/function_impls.py](python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/function_impls.py)
- [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/functions.py](python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/functions.py)
- [python/a2ui_core/src/a2ui/core/catalog/__init__.py](python/a2ui_core/src/a2ui/core/catalog/__init__.py)
- [python/a2ui_core/src/a2ui/core/catalog/system_functions.py](python/a2ui_core/src/a2ui/core/catalog/system_functions.py)
- [python/a2ui_core/src/a2ui/core/expressions/expression_parser.py](python/a2ui_core/src/a2ui/core/expressions/expression_parser.py)
- [python/a2ui_core/src/a2ui/core/resolution/__init__.py](python/a2ui_core/src/a2ui/core/resolution/__init__.py)
- [python/a2ui_core/src/a2ui/core/resolution/resolved_binding.py](python/a2ui_core/src/a2ui/core/resolution/resolved_binding.py)
- [python/a2ui_core/src/a2ui/core/resolution/validation_result_coercion.py](python/a2ui_core/src/a2ui/core/resolution/validation_result_coercion.py)
- [python/a2ui_core/src/a2ui/core/state/data_model.py](python/a2ui_core/src/a2ui/core/state/data_model.py)
- [python/a2ui_core/tests/test_expression_parser.py](python/a2ui_core/tests/test_expression_parser.py)
- [python/a2ui_core/tests/test_functions.py](python/a2ui_core/tests/test_functions.py)
- [swift/core/Sources/A2UICore/Errors/GenericError.swift](swift/core/Sources/A2UICore/Errors/GenericError.swift)
- [swift/core/Sources/A2UICore/Errors/ValidationFailedError.swift](swift/core/Sources/A2UICore/Errors/ValidationFailedError.swift)
- [swift/core/Sources/A2UICore/Messages/AgentFunctionResponseMessage.swift](swift/core/Sources/A2UICore/Messages/AgentFunctionResponseMessage.swift)
- [swift/core/Sources/A2UICore/Messages/CreateSurfaceMessage.swift](swift/core/Sources/A2UICore/Messages/CreateSurfaceMessage.swift)
- [swift/core/Sources/A2UICore/Messages/DeleteSurfaceMessage.swift](swift/core/Sources/A2UICore/Messages/DeleteSurfaceMessage.swift)
- [swift/core/Sources/A2UICore/Messages/RendererFunctionResponseMessage.swift](swift/core/Sources/A2UICore/Messages/RendererFunctionResponseMessage.swift)
- [swift/core/Sources/A2UICore/Models/CallFunctionPayload.swift](swift/core/Sources/A2UICore/Models/CallFunctionPayload.swift)
- [swift/core/Sources/A2UICore/Processing/Adapters/V10VersionAdapter.swift](swift/core/Sources/A2UICore/Processing/Adapters/V10VersionAdapter.swift)
- [swift/core/Sources/A2UICore/Processing/InternalCallRendererFunctionOp.swift](swift/core/Sources/A2UICore/Processing/InternalCallRendererFunctionOp.swift)
- [swift/core/Sources/A2UICore/RPC/RPCHandler.swift](swift/core/Sources/A2UICore/RPC/RPCHandler.swift)
- [swift/core/Sources/BasicCatalog/Functions/EmailFunction.swift](swift/core/Sources/BasicCatalog/Functions/EmailFunction.swift)
- [swift/core/Sources/BasicCatalog/Functions/ExpressionParser.swift](swift/core/Sources/BasicCatalog/Functions/ExpressionParser.swift)
- [swift/core/Sources/BasicCatalog/Functions/FormatDateFunction.swift](swift/core/Sources/BasicCatalog/Functions/FormatDateFunction.swift)
- [swift/core/Sources/BasicCatalog/Functions/LengthFunction.swift](swift/core/Sources/BasicCatalog/Functions/LengthFunction.swift)
- [swift/core/Sources/BasicCatalog/Functions/RegexFunction.swift](swift/core/Sources/BasicCatalog/Functions/RegexFunction.swift)
- [swift/core/Sources/BasicCatalog/Functions/RequiredFunction.swift](swift/core/Sources/BasicCatalog/Functions/RequiredFunction.swift)
- [swift/core/Tests/A2UIConformanceTests/RPCConformanceTests.swift](swift/core/Tests/A2UIConformanceTests/RPCConformanceTests.swift)
- [swift/core/Tests/A2UICoreTests/RendererToAgentMessageTests.swift](swift/core/Tests/A2UICoreTests/RendererToAgentMessageTests.swift)
- [swift/core/Tests/BasicCatalogTests/ExpressionParserTests.swift](swift/core/Tests/BasicCatalogTests/ExpressionParserTests.swift)
- [swift/core/Tests/BasicCatalogTests/LengthFunctionTests.swift](swift/core/Tests/BasicCatalogTests/LengthFunctionTests.swift)

</details>



This page details the core expression parsing engine, the standard library of Basic Catalog function implementations, system-level functions, and the remote procedure call (`RpcHandler`) framework that coordinates bidirectional communication (`callAgentFunction` and `callRendererFunction`) across security boundaries and user activation checks.

---

## 3.5.1 Expression Parser & Template Syntax

A2UI templates allow dynamic data binding and inline function execution via interpolation markers (`${...}`). The runtime expression engine is implemented via `ExpressionParser` and `Scanner` components which tokenize and evaluate string templates safely without relying on unsafe host evaluation methods like `eval()` [python/a2ui_core/src/a2ui/core/expressions/expression_parser.py:1-50]().

The parser defends against denial-of-service and stack overflow attacks by enforcing strict resource limits:
- `MAX_EXPRESSION_TEMPLATE_LENGTH` (10,000 characters) [dart/a2ui_core/test/expressions_test.dart:121-123]()
- `MAX_EXPRESSION_PARTS` (1,000 parts) [dart/a2ui_core/test/expressions_test.dart:136-137]()
- `MAX_DEPTH` (100 levels of nested interpolation or function calls) [dart/a2ui_core/test/expressions_test.dart:26-31]()

Identifiers and paths fully support Unicode properties in compliance with UAX #31 (`XID_CONTINUE_PATTERN`), permitting localized identifiers across non-ASCII scripts [dart/a2ui_core/test/expressions_test.dart:49-98]().

### Expression Parsing Architecture

```mermaid
graph TD
    InputString["TemplateInputString"] -->|Parsed by| Parser["ExpressionParser.parse()"]
    Parser --> LengthCheck["TemplateLengthCheck"]
    LengthCheck -->|Valid| ScannerInst["Scanner"]
    ScannerInst --> Tokenize["ScanInterpolationsAndText"]
    Tokenize --> CheckDepth["ExtractInterpolationContent"]
    CheckDepth --> AST["ASTNodeList"]
    AST --> Eval["ParseExpression"]
```
Sources: `python/a2ui_core/src/a2ui/core/expressions/expression_parser.py:90-149`, `python/a2ui_core/src/a2ui/core/expressions/expression_parser.py:150-173`

### Parsing Safeguards and Errors
When pathological nesting or malformed syntax is encountered (such as unclosed string literals or missing closing braces), the parser throws an `A2uiExpressionError` [dart/a2ui_core/test/expressions_test.dart:152-210]().

```mermaid
graph TD
    ParsedExpr["RawExpressionString"] --> ScanToken["Scanner.match()"]
    ScanToken --> QuoteCheck["CheckQuoteLiterals"]
    QuoteCheck --> BraceBalance["VerifyBraceBalance"]
    BraceBalance -->|Unbalanced| ThrowError["A2uiExpressionError"]
    BraceBalance -->|Balanced| ReturnAST["ReturnStructuredAST"]
```
Sources: `dart/a2ui_core/test/expressions_test.dart:182-210`, `python/a2ui_core/src/a2ui/core/expressions/expression_parser.py:169-172`

Sources: 
- `python/a2ui_core/src/a2ui/core/expressions/expression_parser.py:1-352` [python/a2ui_core/src/a2ui/core/expressions/expression_parser.py:1-351]()
- `dart/a2ui_core/test/expressions_test.dart:1-314` [dart/a2ui_core/test/expressions_test.dart:1-313]()
- `python/a2ui_core/tests/test_expression_parser.py:1-116` [python/a2ui_core/tests/test_expression_parser.py:1-115]()

---

## 3.5.2 Basic Catalog Function Implementations

The Basic Catalog provides a standard set of utility functions categorized into validation, string/number formatting, and logical operations [conformance/core/functions.yaml:15-180](). Function implementations are version-aware, adapting to changes between Protocol v0.9 and v1.0 [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/function_impls.py:187-232]().

### Validation Functions
Validation functions evaluate incoming arguments against specified criteria and return validation results or boolean flags depending on the protocol version [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/function_impls.py:79-91]():
- `required`: Asserts that a value is neither `null`, empty string, nor an empty array [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/function_impls.py:80-90]().
- `regex`: Evaluates string values against regular expression patterns using `re.search` [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/function_impls.py:96-107]().
- `length`: Validates string length or collection size against `min` and `max` constraints [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/function_impls.py:113-128]().
- `numeric`: Coerces inputs to floats and checks numeric range boundaries [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/function_impls.py:134-157]().
- `email`: Validates RFC-compliant email structures, returning structured validation codes (`INVALID_EMAIL`) under v1.0 [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/function_impls.py:163-181]().

### Formatting Functions
Formatting functions render strings, numbers, currencies, dates, and plural forms using localized formatting rules via Babel (Python) or native formatters [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/function_impls.py:48-49]():
- `formatString`: Resolves inline `${...}` expressions within template strings [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/function_impls.py:211-232]().
- `formatNumber` / `formatCurrency` / `formatDate`: Applies locale-aware formatting rules [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/function_impls.py:49]().
- `pluralize`: Selects correct grammatical forms based on numeric counts [conformance/core/functions.yaml:70-111]().

### Logical Functions
- `and`, `or`, `not`: Perform boolean algebra over operands [conformance/core/functions.yaml:112-158](). Under protocol version v1.0, these functions consume structured `ValidationResult` objects (`{"valid": bool}`) rather than raw booleans, enabling compound form validation trees.

Sources:
- `python/a2ui_core/src/a2ui/core/basic_catalog/v0_9/function_impls.py:1-475` [python/a2ui_core/src/a2ui/core/basic_catalog/v0_9/function_impls.py:1-474]()
- `python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/function_impls.py:1-551` [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/function_impls.py:1-550]()
- `conformance/core/functions.yaml:1-225` [conformance/core/functions.yaml:1-225]()

---

## 3.5.3 System Functions & Custom Function Integration

System functions provide runtime introspection, state resets, and internal surface lifecycle hooks [blueprints/modules/a2ui_core.blueprint.md:25-34](). They reside alongside catalog-specific functions in the function registry [swift/core/Tests/A2UIConformanceTests/RPCConformanceTests.swift:87-112](). 

Custom catalogs register their own `FunctionImplementation` classes by binding schema definitions to execution handlers, allowing agents and renderers to extend UI capabilities safely [swift/core/Tests/A2UIConformanceTests/RPCConformanceTests.swift:115-177]().

Sources:
- `blueprints/modules/a2ui_core.blueprint.md:20-35` [blueprints/modules/a2ui_core.blueprint.md:20-35]()
- `swift/core/Tests/A2UIConformanceTests/RPCConformanceTests.swift:85-113` [swift/core/Tests/A2UIConformanceTests/RPCConformanceTests.swift:85-113]()

---

## 3.5.4 RPC Coordination & Security Boundaries

Protocol v1.0 introduces bidirectional Remote Procedure Calls via `callRendererFunction` and `callAgentFunction` [blueprints/modules/a2ui_core.blueprint.md:34](). The `RpcHandler` coordinates these calls, managing asynchronous futures, timeouts, and security boundaries [conformance/core/rpc_functions.yaml:15-125]().

### RPC Data Flow and Security Checks

```mermaid
graph TD
    InboundMsg["InboundRpcMessage"] --> Router["RpcHandler"]
    Router --> CheckType{"MessageSelector"}
    CheckType -->|callRendererFunction| VerifyCall["VerifyCallerAndUserActivation"]
    VerifyCall -->|Unauthorized| ReturnInvalid["Error: INVALID_FUNCTION_CALL"]
    VerifyCall -->|Authorized| ExecFunc["FunctionImplementation.evaluate()"]
    ExecFunc -->|Exception| ReturnExecErr["Error: EXECUTION_ERROR"]
    ExecFunc -->|Success| ReturnVal["RendererFunctionResponse"]
    CheckType -->|callAgentFunction| DispatchAgent["DispatchToAgentTransport"]
```
Sources: `conformance/core/rpc_functions.yaml:15-181`, `swift/core/Tests/A2UIConformanceTests/RPCConformanceTests.swift:46-75`

### Security Boundaries (`allowedCallers` & `requiresUserActivation`)
Every function exposed across the RPC boundary defines metadata governing its execution environment [conformance/core/rpc_functions.yaml:31-34]():
1. `allowedCallers`: Restricts who can invoke the function. Valid values are:
   - `rendererOnly`: For internal operations [conformance/core/rpc_functions.yaml:59-60]().
   - `agentOnly`: For server-side sync states [conformance/core/rpc_functions.yaml:197-198]().
   - `rendererOrAgent`: Permitted for both parties [conformance/core/rpc_functions.yaml:32-33]().
2. `requiresUserActivation`: When set to `true`, the renderer verifies that a genuine user interaction (gesture or click) is present in the current execution context before allowing the function to run [conformance/core/rpc_functions.yaml:71-90](). If absent, execution fails with code `INVALID_FUNCTION_CALL` [conformance/core/rpc_functions.yaml:126-154]().

Sources:
- `conformance/core/rpc_functions.yaml:1-387` [conformance/core/rpc_functions.yaml:1-387]()
- `swift/core/Tests/A2UIConformanceTests/RPCConformanceTests.swift:40-113` [swift/core/Tests/A2UIConformanceTests/RPCConformanceTests.swift:40-113]()

---

# Page: Client Renderers

# Client Renderers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/ecosystem/a2ui-in-the-world.md](docs/public/ecosystem/a2ui-in-the-world.md)
- [docs/public/ecosystem/renderers.md](docs/public/ecosystem/renderers.md)
- [docs/public/guides/a2ui-in-mcp-apps.md](docs/public/guides/a2ui-in-mcp-apps.md)
- [docs/public/guides/a2ui_over_mcp.md](docs/public/guides/a2ui_over_mcp.md)
- [docs/public/guides/client-setup.md](docs/public/guides/client-setup.md)
- [docs/public/guides/renderer-development.md](docs/public/guides/renderer-development.md)
- [docs/public/reference/agents.md](docs/public/reference/agents.md)
- [samples/community/mcp/a2ui-over-mcp-recipe/README.md](samples/community/mcp/a2ui-over-mcp-recipe/README.md)
- [samples/community/mcp/a2ui-over-mcp-recipe/recipe_a2ui.json](samples/community/mcp/a2ui-over-mcp-recipe/recipe_a2ui.json)
- [samples/community/mcp/a2ui-over-mcp-recipe/recipe_form.json](samples/community/mcp/a2ui-over-mcp-recipe/recipe_form.json)
- [samples/community/mcp/a2ui-over-mcp-recipe/server.py](samples/community/mcp/a2ui-over-mcp-recipe/server.py)
- [typescript/core/web_core/src/universal/a2ui-controller.test.ts](typescript/core/web_core/src/universal/a2ui-controller.test.ts)
- [typescript/core/web_core/src/universal/a2ui-controller.ts](typescript/core/web_core/src/universal/a2ui-controller.ts)
- [typescript/core/web_core/src/universal/a2ui-lit-element.test.ts](typescript/core/web_core/src/universal/a2ui-lit-element.test.ts)
- [typescript/core/web_core/src/universal/a2ui-lit-element.ts](typescript/core/web_core/src/universal/a2ui-lit-element.ts)
- [typescript/renderers/lit/CHANGELOG.md](typescript/renderers/lit/CHANGELOG.md)
- [typescript/renderers/lit/src/surface/a2ui-surface.ts](typescript/renderers/lit/src/surface/a2ui-surface.ts)
- [typescript/renderers/lit/src/tests/a2ui-surface.test.ts](typescript/renderers/lit/src/tests/a2ui-surface.test.ts)
- [typescript/renderers/react/CHANGELOG.md](typescript/renderers/react/CHANGELOG.md)
- [typescript/renderers/react/src/A2uiSurface.tsx](typescript/renderers/react/src/A2uiSurface.tsx)
- [typescript/renderers/react/src/node-view.tsx](typescript/renderers/react/src/node-view.tsx)
- [typescript/renderers/react/tests/v0_9/adapter.test.tsx](typescript/renderers/react/tests/v0_9/adapter.test.tsx)
- [typescript/renderers/react/tests/v0_9/node-surface.test.tsx](typescript/renderers/react/tests/v0_9/node-surface.test.tsx)

</details>



This page provides an overview of the client renderer architecture in A2UI. Renderers are responsible for transforming declarative JSON messages from an agent into native, interactive user interface components. To ensure consistency across different frontend frameworks, the architecture is split into a shared core logic package (`@a2ui/web_core`) and framework-specific implementations for Web (Angular, React, Lit), Mobile/Desktop (Flutter via `dart/a2ui_flutter`), and Native Apple platforms (SwiftUI) [docs/public/guides/client-setup.md:25-29]().

For details, see the child pages:
- [web_core: Shared Renderer Logic](#4.1) — Deep dive into typescript/core/web_core: MessageProcessor, surface/data models, resolution, Preact-signal reactivity, expression engine, schema loader, Zod validation, universal custom elements, v0_8/v0_9/v1_0 modules.
- [Angular Renderer](#4.2) — typescript/renderers/angular: ComponentBinder signal bridge, BoundProperty, BasicCatalog components, ComponentHostComponent recursion, provideA2Ui, and the explorer/test tooling.
- [Lit Renderer](#4.3) — typescript/renderers/lit: A2uiLitElement base class, A2uiController reactive controller, BasicCatalog elements, layout components, markdown directive, universal web components.
- [React Renderer](#4.4) — typescript/renderers/react: component implementation factory, ChildList, catalog implementations, markdown context, visual-parity testing.
- [Flutter Renderer (dart/a2ui_flutter)](#4.5) — The in-repo Flutter renderer: A2uiSurface widget, NodeView, basic catalog widgets (Button, Card, List, Modal, media inputs), test harnesses and the codebase blueprint.
- [SwiftUI Renderer](#4.6) — swift/swiftui: A2UISwiftUI Surface and ComponentNodeView, BasicCatalog SwiftUI views, DataBinding+SwiftUI bridging, accessibility modifiers, integration/stress tests, and the sample client.
- [Markdown Renderer (@a2ui/markdown-it)](#4.7) — The @a2ui/markdown-it package: markdown-it wrapped with DOMPurify for agent-generated text, and integration with Text components across renderers.

## Renderer Architecture & Shared Core

The rendering pipeline follows a "Shared Core, Native View" pattern. The core web logic handles complex state management, message processing, and protocol rules, while framework-specific renderers map that state to native widgets [docs/public/guides/client-setup.md:25-29]().

Title: Renderer Dependency Graph
```mermaid
graph TD
    subgraph Core ["Logic Layer"]
        WC["@a2ui/web_core"]
        MD["@a2ui/markdown-it"]
    end

    subgraph Frameworks ["Framework Implementation Layer"]
        ANG["@a2ui/angular"]
        REA["@a2ui/react"]
        LIT["@a2ui/lit"]
        FLU["Flutter GenUI SDK"]
        SWI["SwiftUI Renderer"]
    end

    ANG --> WC
    REA --> WC
    LIT --> WC
    FLU -.-> WC
    SWI -.-> WC

    ANG -.-> MD
    REA -.-> MD
    LIT -.-> MD
```
Sources: [docs/public/guides/client-setup.md:25-29]()

## Framework-Specific Renderers Overview

A2UI supports multiple official and ecosystem renderer implementations across web and mobile platforms [docs/public/guides/client-setup.md:9-12]().

| Package / Framework | Platform | Supported Protocols | Key Characteristics |
| :--- | :--- | :--- | :--- |
| **Angular** (`@a2ui/angular`) | Web | v0.8, v0.9.1 | Uses `ComponentBinder` signal bridge and `ComponentHostComponent` recursion [docs/public/guides/client-setup.md:49-60](). |
| **React** (`@a2ui/react`) | Web | v0.8, v0.9.1 | Employs component implementation factory and hooks like `useA2UI()` [docs/public/guides/client-setup.md:117-128](). |
| **Lit** (`@a2ui/lit`) | Web | v0.8, v0.9.1 | Uses `A2uiLitElement` base class (`A2uiSurface`) and `A2uiController` reactive controller [typescript/renderers/lit/src/surface/a2ui-surface.ts:39-49](), [docs/public/guides/client-setup.md:35-46](). |
| **Flutter** (`GenUI SDK`) | Mobile / Desktop / Web | v0.8, v0.9.1 | High-performance native widgets via `dart/a2ui_flutter` [docs/public/guides/client-setup.md:131-137](). |
| **SwiftUI** | iOS / macOS | v0.8, v0.9.1 | Native Apple UI integration via `swift/swiftui`. |

For individual framework details, see [Angular Renderer](#4.2), [Lit Renderer](#4.3), [React Renderer](#4.4), [Flutter Renderer (dart/a2ui_flutter)](#4.5), and [SwiftUI Renderer](#4.6).

Sources: [docs/public/guides/client-setup.md:9-137](), [typescript/renderers/lit/src/surface/a2ui-surface.ts:39-49]()

## System-to-Code Entity Mapping

The diagrams below bridge high-level protocol and rendering concepts to concrete code entities across the codebase.

Title: System-to-Code Entity Mapping
```mermaid
graph LR
    subgraph Protocol ["Protocol Concepts"]
        Msg["A2UI Message"]
        Surface["Surface Model"]
        Binding["Data Binding"]
        Catalog["Catalog Components"]
    end

    subgraph Code ["Code Entities"]
        MP["MessageProcessor (@a2ui/web_core)"]
        SM["SurfaceModel (@a2ui/web_core)"]
        AS["A2uiSurface (Lit / React)"]
        AC["A2uiController (@a2ui/lit)"]
    end

    Msg --> MP
    Surface --> SM
    SM --> AS
    SM --> AC
    Binding --> AC
    Catalog --> AS
```
Sources: [typescript/renderers/lit/src/surface/a2ui-surface.ts:39-55](), [typescript/renderers/react/src/A2uiSurface.tsx:42-44]()

Title: Renderer Component Implementation Mapping
```mermaid
graph TD
    subgraph WebCore ["@a2ui/web_core"]
        CAPI["ComponentApi"]
        DV["DynamicValue"]
    end

    subgraph React ["@a2ui/react"]
        CCI["createComponentImplementation"]
        ASR["A2uiSurface"]
    end

    subgraph Lit ["@a2ui/lit"]
        ALE["A2uiLitElement"]
        LSU["A2uiSurface"]
    end

    CAPI --> CCI
    CAPI --> ALE
    DV --> ASR
    DV --> LSU
```
Sources: [typescript/renderers/lit/src/surface/a2ui-surface.ts:39-49](), [typescript/renderers/react/src/A2uiSurface.tsx:42-44]()

---

# Page: web_core: Shared Renderer Logic

# web_core: Shared Renderer Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [typescript/core/web_core/CHANGELOG.md](typescript/core/web_core/CHANGELOG.md)
- [typescript/core/web_core/README.md](typescript/core/web_core/README.md)
- [typescript/core/web_core/package.json](typescript/core/web_core/package.json)
- [typescript/core/web_core/src/catalog/exclusive_union.ts](typescript/core/web_core/src/catalog/exclusive_union.ts)
- [typescript/core/web_core/src/catalog/schema_generator.test.ts](typescript/core/web_core/src/catalog/schema_generator.test.ts)
- [typescript/core/web_core/src/catalog/schema_generator.ts](typescript/core/web_core/src/catalog/schema_generator.ts)
- [typescript/core/web_core/src/catalog/schema_loader.ts](typescript/core/web_core/src/catalog/schema_loader.ts)
- [typescript/core/web_core/src/catalog/schema_serializer.test.ts](typescript/core/web_core/src/catalog/schema_serializer.test.ts)
- [typescript/core/web_core/src/catalog/schema_serializer.ts](typescript/core/web_core/src/catalog/schema_serializer.ts)
- [typescript/core/web_core/src/catalog/spec_shape.ts](typescript/core/web_core/src/catalog/spec_shape.ts)
- [typescript/core/web_core/src/catalog/types.test.ts](typescript/core/web_core/src/catalog/types.test.ts)
- [typescript/core/web_core/src/catalog/types.ts](typescript/core/web_core/src/catalog/types.ts)
- [typescript/core/web_core/src/common/sanitize_media_url.test.ts](typescript/core/web_core/src/common/sanitize_media_url.test.ts)
- [typescript/core/web_core/src/common/sanitize_media_url.ts](typescript/core/web_core/src/common/sanitize_media_url.ts)
- [typescript/core/web_core/src/common/settle_deep.test.ts](typescript/core/web_core/src/common/settle_deep.test.ts)
- [typescript/core/web_core/src/common/settle_deep.ts](typescript/core/web_core/src/common/settle_deep.ts)
- [typescript/core/web_core/src/index.ts](typescript/core/web_core/src/index.ts)
- [typescript/core/web_core/src/processing/message-processor.test.ts](typescript/core/web_core/src/processing/message-processor.test.ts)
- [typescript/core/web_core/src/processing/message-processor.ts](typescript/core/web_core/src/processing/message-processor.ts)
- [typescript/core/web_core/src/resolution/data-context.test.ts](typescript/core/web_core/src/resolution/data-context.test.ts)
- [typescript/core/web_core/src/resolution/data-context.ts](typescript/core/web_core/src/resolution/data-context.ts)
- [typescript/core/web_core/src/resolution/generic-binder.test.ts](typescript/core/web_core/src/resolution/generic-binder.test.ts)
- [typescript/core/web_core/src/resolution/generic-binder.ts](typescript/core/web_core/src/resolution/generic-binder.ts)
- [typescript/core/web_core/src/resolution/node-resolver.ts](typescript/core/web_core/src/resolution/node-resolver.ts)
- [typescript/core/web_core/src/rpc/rpc-handler.ts](typescript/core/web_core/src/rpc/rpc-handler.ts)
- [typescript/core/web_core/src/rpc/rpc.test.ts](typescript/core/web_core/src/rpc/rpc.test.ts)
- [typescript/core/web_core/src/state/component-graph-bound.test.ts](typescript/core/web_core/src/state/component-graph-bound.test.ts)
- [typescript/core/web_core/src/state/component-graph-bound.ts](typescript/core/web_core/src/state/component-graph-bound.ts)
- [typescript/core/web_core/src/state/validation-helpers.ts](typescript/core/web_core/src/state/validation-helpers.ts)
- [typescript/core/web_core/src/universal/basic_catalog/components/AudioPlayer.test.ts](typescript/core/web_core/src/universal/basic_catalog/components/AudioPlayer.test.ts)
- [typescript/core/web_core/src/universal/basic_catalog/components/AudioPlayer.ts](typescript/core/web_core/src/universal/basic_catalog/components/AudioPlayer.ts)
- [typescript/core/web_core/src/universal/basic_catalog/components/Image.test.ts](typescript/core/web_core/src/universal/basic_catalog/components/Image.test.ts)
- [typescript/core/web_core/src/universal/basic_catalog/components/Image.ts](typescript/core/web_core/src/universal/basic_catalog/components/Image.ts)
- [typescript/core/web_core/src/universal/basic_catalog/components/Video.test.ts](typescript/core/web_core/src/universal/basic_catalog/components/Video.test.ts)
- [typescript/core/web_core/src/universal/basic_catalog/components/Video.ts](typescript/core/web_core/src/universal/basic_catalog/components/Video.ts)
- [typescript/core/web_core/src/universal/index.ts](typescript/core/web_core/src/universal/index.ts)
- [typescript/core/web_core/src/validation/payload-validator.ts](typescript/core/web_core/src/validation/payload-validator.ts)
- [typescript/core/web_core/tests/conformance/conformance_test.mjs](typescript/core/web_core/tests/conformance/conformance_test.mjs)
- [typescript/core/web_core/tests/timing/message_processor_scaling_test.mjs](typescript/core/web_core/tests/timing/message_processor_scaling_test.mjs)
- [typescript/core/web_core/tests/timing/timing.mjs](typescript/core/web_core/tests/timing/timing.mjs)
- [typescript/core/web_core/tests/timing/timing.test.mjs](typescript/core/web_core/tests/timing/timing.test.mjs)
- [typescript/renderers/lit/src/0.8/media.test.ts](typescript/renderers/lit/src/0.8/media.test.ts)

</details>



The `@a2ui/web_core` package (located at `typescript/core/web_core`) serves as the framework-agnostic foundation for all TypeScript-based A2UI renderers (Angular, React, Lit). It implements the core data layer, handling protocol message processing, state management, reactive data binding, node resolution, expression evaluation, Zod-based validation, and universal custom elements across protocol versions (`v0_8`, `v0_9`, `v1_0`) [typescript/core/web_core/CHANGELOG.md:1-17]().

Sources: [typescript/core/web_core/CHANGELOG.md:1-17]()

---

## Architectural Overview & Data Flow

The architecture follows a strict data flow where JSON messages are transformed into a reactive state tree that UI frameworks can observe.

### Data Flow & Component Hierarchy
1. **Ingestion**: `MessageProcessor` receives JSON messages and updates the `SurfaceGroupModel` [typescript/core/web_core/src/catalog/schema_loader.ts:1-50]().
2. **State Management**: `SurfaceModel` maintains the `DataModel` (business data) and component definitions [blueprints/modules/a2ui_framework_adapter.blueprint.md:30-45]().
3. **Resolution**: `NodeResolver` builds a live tree of `ComponentNode` instances, resolving child references, scopes, and bindings [blueprints/features/node_resolution.blueprint.md:10-20]().
4. **Reactivity**: Preact Signals track dependencies between data paths, function calls, and component properties [blueprints/features/node_resolution.blueprint.md:30-40]().

### Bridge: Natural Language to Code Entities

The following diagram maps protocol concepts to specific TypeScript classes in `@a2ui/web_core`.

**Concept Mapping Diagram**
```mermaid
graph TD
    subgraph "NaturalLanguageProtocolSpace"
        ["A2uiMessage"]
        ["SurfaceDefinition"]
        ["DataModelUpdate"]
        ["ComponentConfig"]
    end

    subgraph "CodeEntitySpaceWebCore"
        MP["MessageProcessor"]
        SM["SurfaceModel"]
        DM["DataModel"]
        NR["NodeResolver"]
        CN["ComponentNode"]
    end

    ["A2uiMessage"] -->|parsed by| MP
    ["SurfaceDefinition"] -->|instantiates| SM
    ["DataModelUpdate"] -->|updates| DM
    ["ComponentConfig"] -->|resolved by| NR
    NR -->|produces| CN
    SM -->|contains| DM
```
Sources: [blueprints/modules/a2ui_framework_adapter.blueprint.md:30-56](), [blueprints/features/node_resolution.blueprint.md:10-35]()

---

## Core State Models & Reactivity

### SurfaceGroupModel & SurfaceModel
`SurfaceGroupModel` acts as the container for all active surfaces. Each `SurfaceModel` manages:
* **DataModel**: A reactive store for application data supporting JSON Pointer escaping (RFC 6901).
* **SurfaceComponentsModel**: A flat map of components indexed by their `id`.
* **Catalogs**: Default catalog and available peer catalogs linked via cross-catalog `$ref` resolution [typescript/core/web_core/CHANGELOG.md:1-3]().

### DataModel & Reactivity Primitives
The `DataModel` stores state as a plain object and provides reactive access via Preact signals. Version updates introduced `setSignalImplementation` to allow custom reactivity bindings when integrated into specific framework environments [typescript/core/web_core/CHANGELOG.md:16-17]().

Sources: [blueprints/modules/a2ui_framework_adapter.blueprint.md:30-40](), [typescript/core/web_core/CHANGELOG.md:1-17]()

---

## Node Resolution & Data Binding

The node resolution layer (`NodeResolver`) transforms a surface's flat component map and data model into a live tree of resolved `ComponentNode` instances [blueprints/features/node_resolution.blueprint.md:10-20]().

### Node Resolution Mechanics
* **`ComponentNode`**: Represents a single resolved component instance at a specific position in the tree. Distinct parent references to the same component ID instantiate separate nodes [blueprints/features/node_resolution.blueprint.md:29-35]().
* **Bindings**: Dynamic properties resolve to a `ResolvedBinding` carrying the current value and write capabilities against the node's data scope [blueprints/features/node_resolution.blueprint.md:37-41]().
* **Templates & Child Lists**: Single references, explicit ID lists, and data-driven templates (e.g., repeating over array paths like `/people`) spawn child nodes dynamically [blueprints/features/node_resolution.blueprint.md:43-49]().
* **Checks & Validation**: Node `checks` evaluate `CheckRule` expressions in the node's data scope, exposing `isValid`, `validationErrors`, and `validationResults` [blueprints/features/node_resolution.blueprint.md:55-62]().

**Node Resolution Flow**
```mermaid
graph LR
    subgraph "CoreResolution"
        SM["SurfaceModel"] --> NR["NodeResolver"]
        DM["DataModel"] --> NR
        NR -->|"Spawns"| CN["ComponentNodeTree"]
        CN -->|"DynamicProperty"| RB["ResolvedBinding"]
        CN -->|"TemplateArray"| DL["ChildNodes"]
    end
```
Sources: [blueprints/features/node_resolution.blueprint.md:10-65](), [conformance/core/node_resolution.md:1-30]()

---

## Expression Engine, Functions & RPC

A2UI supports `DynamicValue` types (literals, `DataBinding` pointers, or `FunctionCall` objects) evaluated through the expression engine [typescript/core/web_core/src/catalog/schema_loader.ts:1-85]().

### Function Execution Flow
1. **DataContext Resolution**: Evaluates arguments against the current data path context.
2. **Catalog Lookup**: Resolves function names against the surface's default and peer catalogs.
3. **Zod Validation**: Validates arguments against the function's Zod schema.
4. **Execution**: Executes the function implementation and returns the computed value or signal.

Sources: [typescript/core/web_core/src/catalog/schema_loader.ts:1-85]()

---

## Schema Loader, Zod Validation & Catalogs

`Catalog.fromJson(json, protocolVersion?, catalogId?)` loads catalog documents into model form, dynamically constructing Zod validation schemas and assembling unbundled documents via `toJson()` and `validationSchema` [typescript/core/web_core/CHANGELOG.md:5-11]().

### Cross-Catalog `$ref` Resolution
Catalogs can reference components, property subschemas, and definitions in peer catalogs via cross-catalog `$ref`s (e.g., `other_catalog.json#/components/Text`). `Catalog.peerCatalogs` links peers, and `MessageProcessor` ensures peer-linked copies are processed safely [typescript/core/web_core/CHANGELOG.md:1-4]().

Sources: [typescript/core/web_core/src/catalog/schema_loader.ts:1-180](), [typescript/core/web_core/CHANGELOG.md:1-15]()

---

## Universal Custom Elements & Version Modules

Web framework adapters (React, Lit, Angular) share component implementations through the browser's Custom Elements registry (`customElements`) [blueprints/features/universal_custom_elements.blueprint.md:10-18]().

### Universal Custom Elements Architecture
* **`WebComponentImplementation`**: Pairs a catalog entry (`ComponentApi`) with a custom element constructor and tag name (`a2ui-<framework>-<name>`) [blueprints/features/universal_custom_elements.blueprint.md:20-30]().
* **Element Contract**: Custom elements expose a settable `node` property (`node?: ComponentNode`), bind to `node.props`, and render their own children into the light DOM [blueprints/features/universal_custom_elements.blueprint.md:28-60]().
* **Version Modules**: The codebase organizes protocol support into distinct version modules (`v0_8`, `v0_9`, `v1_0`), ensuring clean separation of legacy envelope structures and modern capability negotiations [typescript/core/web_core/CHANGELOG.md:1-17]().

Sources: [blueprints/features/universal_custom_elements.blueprint.md:10-72](), [typescript/core/web_core/CHANGELOG.md:1-17]()

---

# Page: Angular Renderer

# Angular Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [typescript/renderers/angular/.gitignore](typescript/renderers/angular/.gitignore)
- [typescript/renderers/angular/CHANGELOG.md](typescript/renderers/angular/CHANGELOG.md)
- [typescript/renderers/angular/a2ui_explorer/angular.json](typescript/renderers/angular/a2ui_explorer/angular.json)
- [typescript/renderers/angular/a2ui_explorer/package.json](typescript/renderers/angular/a2ui_explorer/package.json)
- [typescript/renderers/angular/a2ui_explorer/scripts/closure-compiler/apply-closure-compiler.mjs](typescript/renderers/angular/a2ui_explorer/scripts/closure-compiler/apply-closure-compiler.mjs)
- [typescript/renderers/angular/a2ui_explorer/scripts/closure-compiler/externs/a2ui_web_core_v0_9.externs.js](typescript/renderers/angular/a2ui_explorer/scripts/closure-compiler/externs/a2ui_web_core_v0_9.externs.js)
- [typescript/renderers/angular/a2ui_explorer/scripts/generate-examples.mjs](typescript/renderers/angular/a2ui_explorer/scripts/generate-examples.mjs)
- [typescript/renderers/angular/a2ui_explorer/src/app/agent-stub-v09.service.ts](typescript/renderers/angular/a2ui_explorer/src/app/agent-stub-v09.service.ts)
- [typescript/renderers/angular/a2ui_explorer/src/app/demo-catalog.ts](typescript/renderers/angular/a2ui_explorer/src/app/demo-catalog.ts)
- [typescript/renderers/angular/a2ui_explorer/src/app/demo.component.ts](typescript/renderers/angular/a2ui_explorer/src/app/demo.component.ts)
- [typescript/renderers/angular/a2ui_explorer/src/app/mcp/index.ts](typescript/renderers/angular/a2ui_explorer/src/app/mcp/index.ts)
- [typescript/renderers/angular/a2ui_explorer/src/app/mcp/mcp-app-resizer.ts](typescript/renderers/angular/a2ui_explorer/src/app/mcp/mcp-app-resizer.ts)
- [typescript/renderers/angular/src/catalog/angular_wc_host.ts](typescript/renderers/angular/src/catalog/angular_wc_host.ts)
- [typescript/renderers/angular/src/catalog/to_web_component.spec.ts](typescript/renderers/angular/src/catalog/to_web_component.spec.ts)
- [typescript/renderers/angular/src/core/a2ui-renderer.service.ts](typescript/renderers/angular/src/core/a2ui-renderer.service.ts)
- [typescript/renderers/angular/src/core/component-binder.service.spec.ts](typescript/renderers/angular/src/core/component-binder.service.spec.ts)
- [typescript/renderers/angular/src/core/component-binder.service.ts](typescript/renderers/angular/src/core/component-binder.service.ts)
- [typescript/renderers/angular/src/core/component-host.component.spec.ts](typescript/renderers/angular/src/core/component-host.component.spec.ts)
- [typescript/renderers/angular/src/core/component-host.component.ts](typescript/renderers/angular/src/core/component-host.component.ts)
- [typescript/renderers/angular/src/core/surface-node-resolver.service.ts](typescript/renderers/angular/src/core/surface-node-resolver.service.ts)
- [typescript/renderers/angular/src/core/surface.component.spec.ts](typescript/renderers/angular/src/core/surface.component.spec.ts)
- [typescript/renderers/angular/src/v0_9/index.ts](typescript/renderers/angular/src/v0_9/index.ts)

</details>



The `@a2ui/angular` package provides the Angular implementation of the A2UI renderer. It serves as a bridge between the framework-agnostic Preact signals-based core (`@a2ui/web_core`) and Angular's reactive system (Signals). The renderer supports recursive component trees, data binding, universal Web Components, and the standard Basic Catalog configured via `provideA2Ui`.

Sources: [typescript/renderers/angular/src/v0_9/index.ts:18-52](), [typescript/renderers/angular/src/core/a2ui-renderer.service.ts:84-98]()

---

## Architecture & Data Flow

The Angular renderer operates by mapping A2UI node properties and `ComponentModel` fields to Angular Signals. This allows Angular's `ChangeDetectionStrategy.OnPush` to work efficiently with streaming updates from the A2UI protocol.

### Preact to Angular Signal Bridge

The `ComponentBinder` service is the primary bridge between the two reactive systems. It initializes the Angular reactivity bridge via `initializeAngularReactivity`, which allows `@a2ui/web_core` to use Angular's `signal`, `computed`, and `effect` primitives. 

**Code-Entity to Natural Language Bridge: Signal Architecture**

```mermaid
graph TD
    subgraph "WebCoreSpace [Web Core Space]"
        A["ComponentNode"] --> B["ResolvedBinding"]
        B --> C["getValue()"]
    end

    subgraph "AngularSpace [Angular Space]"
        D["ComponentBinder.bindNode()"] --> E["computed()"]
        E --> F["BoundProperty.value [Angular Signal]"]
        F --> G["BasicCatalogComponent"]
    end

    C -. "Unwrapped by" .-> D
    G -- "Renders via" --> H["DOM"]
```
Sources: [typescript/renderers/angular/src/core/component-binder.service.ts:55-87](), [typescript/renderers/angular/src/core/reactivity.ts:1-50]()

### Recursive Rendering

Recursive rendering is handled by `ComponentHostComponent`. It acts as a dynamic outlet that resolves component types from the `AngularCatalog` and instantiates them either via `NgComponentOutlet` (for native Angular components) or custom elements (for universal Web Components).

1.  **Resolution**: The host looks up the component type or resolves the node from the surface-owned `SurfaceNodeResolver`.
2.  **Binding**: It uses `ComponentBinder.bindNode` to create a `props` dictionary containing reactive `BoundProperty` entries directly from the resolved `ComponentNode`.
3.  **Instantiation**: It passes these props, along with `surfaceId`, `componentId`, and `dataContextPath`, into the target component instance.

**Code-Entity to Natural Language Bridge: Component Host Recursion**

```mermaid
graph LR
    subgraph "HostLifecycle [ComponentHostComponent]"
        HC["ComponentHostComponent"] -->|resolves| NR["SurfaceNodeResolver"]
        NR -->|provides| CN["ComponentNode"]
        CN -->|passes to| CB["ComponentBinder.bindNode()"]
        CB -->|yields| BP["BoundProperty Records"]
    end

    subgraph "OutletSpace [Rendering Target]"
        BP -->|inputs| NGO["NgComponentOutlet / AngularWcHost"]
        NGO -->|renders| CC["CatalogComponentInstance"]
    end
```
Sources: [typescript/renderers/angular/src/core/component-host.component.ts:147-191](), [typescript/renderers/angular/src/core/component-binder.service.ts:70-77](), [typescript/renderers/angular/src/core/surface-node-resolver.service.ts:31-57]()

---

## Key Interfaces and Services

### ComponentBinder & BoundProperty
`ComponentBinder` transforms A2UI node properties into `BoundProperty` reactive wrappers. For list components, child bindings, triggers, and content slots, it normalizes string IDs or child objects into typed `Child` structures.

| Field | Type | Description |
| :--- | :--- | :--- |
| `value` | `Signal<T>` | The reactive Angular Signal containing the resolved value. |
| `raw` | `unknown` | The original raw JSON property from the component model. |
| `onUpdate` | `(val: any) => void` | Callback to update the underlying A2UI `DataModel` (used for two-way binding). |
| `template` | `ComponentTemplate` | Metadata for list-based repeating component templates. |

Sources: [typescript/renderers/angular/src/core/component-binder.service.ts:31-99]()

### A2uiRendererService & provideA2Ui
`A2uiRendererService` manages A2UI rendering sessions by bridging the core `MessageProcessor` to Angular. The standalone `provideA2Ui` configuration function sets up the required environment injector initializer to hook up Angular reactivity before any surfaces or node resolvers are created.

Sources: [typescript/renderers/angular/src/core/a2ui-renderer.service.ts:48-134]()

---

## Universal Web Components Integration

The renderer supports universal W3C Web Components via `toWebComponent` and `AngularWcHost`. When `useUniversalComponents` is enabled in `RendererConfiguration`, Angular components wrapped as custom elements can be rendered application-wide, allowing container components to host them natively by custom tag name (`a2ui-ng-<name>`).

Sources: [typescript/renderers/angular/src/catalog/to_web_component.ts:1-50](), [typescript/renderers/angular/src/catalog/angular_wc_host.ts:68-125](), [typescript/renderers/angular/src/core/a2ui-renderer.service.ts:48-69]()

---

## Basic Catalog Components

The Angular renderer implements the standard A2UI Basic Catalog across secondary entry points:
*   **Layout Components**: `RowComponent`, `ColumnComponent`, `ListComponent`, `CardComponent`, `TabsComponent`.
*   **UI Components**: `TextComponent`, `ButtonComponent`, `TextFieldComponent`, `ImageComponent`, `IconComponent`, `VideoComponent`, `AudioPlayerComponent`, `ModalComponent`, `DividerComponent`, `CheckBoxComponent`, `ChoicePickerComponent`, `SliderComponent`, `DateTimeInputComponent`.

Sources: [typescript/renderers/angular/src/v0_9/index.ts:53-74]()

---

## Testing with a2ui_explorer

The `a2ui_explorer` testing application inside the package provides a full test harness where developers can inspect active surfaces, manipulate data models directly, stream test payloads, and verify reactive rendering performance.

Sources: [typescript/renderers/angular/a2ui_explorer/src/app/demo.component.ts:1-50]()

---

# Page: Lit Renderer

# Lit Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [typescript/core/web_core/src/universal/a2ui-controller.test.ts](typescript/core/web_core/src/universal/a2ui-controller.test.ts)
- [typescript/core/web_core/src/universal/a2ui-controller.ts](typescript/core/web_core/src/universal/a2ui-controller.ts)
- [typescript/core/web_core/src/universal/a2ui-lit-element.test.ts](typescript/core/web_core/src/universal/a2ui-lit-element.test.ts)
- [typescript/core/web_core/src/universal/a2ui-lit-element.ts](typescript/core/web_core/src/universal/a2ui-lit-element.ts)
- [typescript/renderers/lit/CHANGELOG.md](typescript/renderers/lit/CHANGELOG.md)
- [typescript/renderers/lit/a2ui_explorer/.gitignore](typescript/renderers/lit/a2ui_explorer/.gitignore)
- [typescript/renderers/lit/a2ui_explorer/eslint.config.mjs](typescript/renderers/lit/a2ui_explorer/eslint.config.mjs)
- [typescript/renderers/lit/a2ui_explorer/karma.conf.cjs](typescript/renderers/lit/a2ui_explorer/karma.conf.cjs)
- [typescript/renderers/lit/a2ui_explorer/package.json](typescript/renderers/lit/a2ui_explorer/package.json)
- [typescript/renderers/lit/a2ui_explorer/scripts/generate-examples.mjs](typescript/renderers/lit/a2ui_explorer/scripts/generate-examples.mjs)
- [typescript/renderers/lit/a2ui_explorer/src/local-gallery.ts](typescript/renderers/lit/a2ui_explorer/src/local-gallery.ts)
- [typescript/renderers/lit/a2ui_explorer/src/mcp/index.ts](typescript/renderers/lit/a2ui_explorer/src/mcp/index.ts)
- [typescript/renderers/lit/a2ui_explorer/src/mcp/mcp-app-resizer.ts](typescript/renderers/lit/a2ui_explorer/src/mcp/mcp-app-resizer.ts)
- [typescript/renderers/lit/a2ui_explorer/src/mcp/mcp-tool-actions.ts](typescript/renderers/lit/a2ui_explorer/src/mcp/mcp-tool-actions.ts)
- [typescript/renderers/lit/a2ui_explorer/src/mcp/mock-mcp-server.ts](typescript/renderers/lit/a2ui_explorer/src/mcp/mock-mcp-server.ts)
- [typescript/renderers/lit/src/surface/a2ui-surface.ts](typescript/renderers/lit/src/surface/a2ui-surface.ts)
- [typescript/renderers/lit/src/tests/a2ui-surface.test.ts](typescript/renderers/lit/src/tests/a2ui-surface.test.ts)
- [typescript/renderers/react/CHANGELOG.md](typescript/renderers/react/CHANGELOG.md)
- [typescript/renderers/react/src/A2uiSurface.tsx](typescript/renderers/react/src/A2uiSurface.tsx)
- [typescript/renderers/react/src/node-view.tsx](typescript/renderers/react/src/node-view.tsx)
- [typescript/renderers/react/tests/v0_9/adapter.test.tsx](typescript/renderers/react/tests/v0_9/adapter.test.tsx)
- [typescript/renderers/react/tests/v0_9/node-surface.test.tsx](typescript/renderers/react/tests/v0_9/node-surface.test.tsx)

</details>



The Lit Renderer (`typescript/renderers/lit`) provides a lightweight, performant implementation of the A2UI protocol using [Lit](https://lit.dev/). It leverages the reactive controller pattern and signal-based bindings from `@a2ui/web_core` to synchronize surface state with web components.

## Core Architecture

The renderer centers around `A2uiLitElement`, `A2uiController`, and the surface container element `<a2ui-surface>`, integrating directly with the universal web component architecture.

### A2uiLitElement & A2uiController
`A2uiLitElement` serves as the abstract base class for A2UI custom elements [typescript/core/web_core/src/universal/a2ui-lit-element.ts:57-60](). It handles component context assignment, dynamic reactive controller instantiation, and Light DOM style scoping [typescript/core/web_core/src/universal/a2ui-lit-element.ts:61-96]().

The `A2uiController` implements Lit's `ReactiveController` interface [typescript/core/web_core/src/universal/a2ui-controller.ts:88-91](). It monitors either a resolved `ComponentNode` or falls back to a `GenericBinder` over a `ComponentContext`, triggering `requestUpdate()` on the host element whenever underlying signals change [typescript/core/web_core/src/universal/a2ui-controller.ts:116-158]().

**Diagram: Natural Language Space to Code Entity Space - Lit Runtime Architecture**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1[""Surface State & Protocol Messages""]
        NL2[""Component Property Bindings""]
    end

    subgraph "CodeEntitySpace"
        CE1[""MessageProcessor (@a2ui/web_core)""]
        CE2[""SurfaceModel (@a2ui/web_core)""]
        CE3[""NodeResolver (@a2ui/web_core)""]
        CE4[""A2uiController (typescript/core/web_core/src/universal/a2ui-controller.ts)""]
        CE5[""A2uiLitElement (typescript/core/web_core/src/universal/a2ui-lit-element.ts)""]
        CE6[""A2uiSurface (typescript/renderers/lit/src/surface/a2ui-surface.ts)""]
    end

    NL1 --> CE1
    CE1 --> CE2
    CE2 --> CE3
    CE3 --> CE6
    CE6 --> CE5
    CE2 --> CE4
    CE4 --> CE5
```
Sources: [typescript/core/web_core/src/universal/a2ui-lit-element.ts:57-76](), [typescript/core/web_core/src/universal/a2ui-controller.ts:88-158](), [typescript/renderers/lit/src/surface/a2ui-surface.ts:39-62]()

### A2uiSurface
The `<a2ui-surface>` custom element manages a per-surface `NodeResolver` lifecycle and dynamically renders the resolved root component tree [typescript/renderers/lit/src/surface/a2ui-surface.ts:39-62](). It renders directly into the Light DOM, ensuring host-level stylesheets can target descendant elements without shadow DOM encapsulation barriers [typescript/renderers/lit/src/surface/a2ui-surface.ts:60-62]().

Sources: [typescript/renderers/lit/src/surface/a2ui-surface.ts:39-147](), [typescript/renderers/lit/CHANGELOG.md:1-13]()

---

## Data Flow & Reactivity

Component state synchronization relies on fine-grained reactivity via signals. When agent payloads update component definitions or data models, effects trigger updates precisely where needed.

**Diagram: Protocol to Component Data Flow**
```mermaid
graph LR
    subgraph "WebCoreSpace"
        A[""A2uiMessage""] -->|"MessageProcessor.processMessages()"| B[""SurfaceModel""]
        B -->|"Signals & Effects"| C[""NodeResolver""]
    end

    subgraph "LitRendererSpace"
        C -->|"ComponentNode"| D[""A2uiController""]
        D -->|"requestUpdate()"| E[""A2uiLitElement""]
        E -->|"render()"| F[""Light DOM Output""]
    end

    subgraph "CodeEntities"
        direction LR
        B_ENT[""SurfaceModel_web_core""]
        D_ENT[""A2uiController_web_core""]
        E_ENT[""A2uiLitElement_web_core""]
    end
```
Sources: [typescript/core/web_core/src/universal/a2ui-controller.ts:116-158](), [typescript/renderers/lit/src/surface/a2ui-surface.ts:107-125]()

---

## Styling & Light DOM Architecture

`A2uiLitElement` defaults to standard Shadow DOM rendering unless overridden [typescript/core/web_core/src/universal/a2ui-lit-element.ts:47-51](). For Light DOM rendering (used by `<a2ui-surface>` and basic catalog components), `adoptLightDomStyles()` processes `static styles`, replacing `:host` selectors with the specific element tag name and scoping descendant CSS rules to prevent global style leaks [typescript/core/web_core/src/universal/a2ui-lit-element.ts:97-165]().

Sources: [typescript/core/web_core/src/universal/a2ui-lit-element.ts:45-165](), [typescript/renderers/lit/CHANGELOG.md:13-13]()

---

## Testing & Verification

The Lit renderer package utilizes Node.js native test runner (`node:test`) alongside JSDOM environments to verify element lifecycle correctness, subscription cleanups, and rendering logic under streaming updates [typescript/renderers/lit/src/tests/a2ui-surface.test.ts:17-42]().

Sources: [typescript/renderers/lit/src/tests/a2ui-surface.test.ts:17-152](), [typescript/core/web_core/src/universal/a2ui-lit-element.test.ts:17-74]()

---

# Page: React Renderer

# React Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [typescript/core/web_core/src/universal/a2ui-controller.test.ts](typescript/core/web_core/src/universal/a2ui-controller.test.ts)
- [typescript/core/web_core/src/universal/a2ui-controller.ts](typescript/core/web_core/src/universal/a2ui-controller.ts)
- [typescript/core/web_core/src/universal/a2ui-lit-element.test.ts](typescript/core/web_core/src/universal/a2ui-lit-element.test.ts)
- [typescript/core/web_core/src/universal/a2ui-lit-element.ts](typescript/core/web_core/src/universal/a2ui-lit-element.ts)
- [typescript/renderers/lit/CHANGELOG.md](typescript/renderers/lit/CHANGELOG.md)
- [typescript/renderers/lit/src/surface/a2ui-surface.ts](typescript/renderers/lit/src/surface/a2ui-surface.ts)
- [typescript/renderers/lit/src/tests/a2ui-surface.test.ts](typescript/renderers/lit/src/tests/a2ui-surface.test.ts)
- [typescript/renderers/react/CHANGELOG.md](typescript/renderers/react/CHANGELOG.md)
- [typescript/renderers/react/a2ui_explorer/.gitignore](typescript/renderers/react/a2ui_explorer/.gitignore)
- [typescript/renderers/react/a2ui_explorer/eslint.config.js](typescript/renderers/react/a2ui_explorer/eslint.config.js)
- [typescript/renderers/react/a2ui_explorer/karma.conf.cjs](typescript/renderers/react/a2ui_explorer/karma.conf.cjs)
- [typescript/renderers/react/a2ui_explorer/package.json](typescript/renderers/react/a2ui_explorer/package.json)
- [typescript/renderers/react/a2ui_explorer/scripts/generate-examples.mjs](typescript/renderers/react/a2ui_explorer/scripts/generate-examples.mjs)
- [typescript/renderers/react/a2ui_explorer/src/App.tsx](typescript/renderers/react/a2ui_explorer/src/App.tsx)
- [typescript/renderers/react/a2ui_explorer/src/mcp/index.ts](typescript/renderers/react/a2ui_explorer/src/mcp/index.ts)
- [typescript/renderers/react/a2ui_explorer/src/mcp/mcp-app-resizer.ts](typescript/renderers/react/a2ui_explorer/src/mcp/mcp-app-resizer.ts)
- [typescript/renderers/react/a2ui_explorer/src/mcp/mcp-tool-actions.ts](typescript/renderers/react/a2ui_explorer/src/mcp/mcp-tool-actions.ts)
- [typescript/renderers/react/a2ui_explorer/src/mcp/mock-mcp-server.ts](typescript/renderers/react/a2ui_explorer/src/mcp/mock-mcp-server.ts)
- [typescript/renderers/react/a2ui_explorer/tests/v0_9/mcp-app-3d-geometry.test.tsx](typescript/renderers/react/a2ui_explorer/tests/v0_9/mcp-app-3d-geometry.test.tsx)
- [typescript/renderers/react/src/A2uiSurface.tsx](typescript/renderers/react/src/A2uiSurface.tsx)
- [typescript/renderers/react/src/node-view.tsx](typescript/renderers/react/src/node-view.tsx)
- [typescript/renderers/react/tests/v0_9/adapter.test.tsx](typescript/renderers/react/tests/v0_9/adapter.test.tsx)
- [typescript/renderers/react/tests/v0_9/node-surface.test.tsx](typescript/renderers/react/tests/v0_9/node-surface.test.tsx)

</details>



The `@a2ui/react` package provides a high-performance, strongly-typed React implementation of the A2UI protocol [typescript/renderers/react/README.md:1-5](). It leverages the shared logic in `@a2ui/web_core` to handle message processing, data binding, and state management while providing a native React developer experience through functional components, hooks, and node resolution layers [typescript/renderers/react/src/v0_9/adapter.tsx:17-18](), [typescript/renderers/react/src/node-view.tsx:18-38]().

## Core Architecture

The React renderer is built around the `MessageProcessor`, `NodeResolver`, and the component implementation factories `createComponentImplementation` [typescript/renderers/react/src/v0_9/adapter.tsx:17-18](), [typescript/renderers/react/src/A2uiSurface.tsx:34-37](). It transforms raw JSON protocol messages into reactive React props using the unified node resolution pipeline and external store hooks (`useSyncExternalStore`) [typescript/renderers/react/src/node-view.tsx:106-117](), [typescript/renderers/react/src/A2uiSurface.tsx:95-99]().

### Data Flow and Component Lifecycle

The following diagram illustrates how a message from an agent flows through the React system to produce a rendered UI via the node layer and React portals.

**Message to Component Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Agent["AI Agent"]
    end

    subgraph "Code Entity Space: @a2ui/web_core"
        Msg["A2uiMessage"] --> Proc["MessageProcessor"]
        Proc --> SModel["SurfaceModel"]
        SModel --> DModel["DataModel"]
    end

    subgraph "Code Entity Space: @a2ui/react"
        SModel --> ASurf["A2uiSurface Component"]
        ASurf --> Resolver["NodeResolver"]
        Resolver --> ChildElem["ChildElement / HostedChildren"]
        ChildElem --> CImpl["createComponentImplementation"]
        CImpl --> RComp["React Component"]
    end

    Agent -->|"Sends JSON"| Msg
    DModel -->|"Reactive Updates"| Resolver
```
Sources: [typescript/renderers/react/src/v0_9/adapter.tsx:17-18](), [typescript/renderers/react/src/A2uiSurface.tsx:34-113](), [typescript/renderers/react/src/node-view.tsx:41-64]()

### createComponentImplementation Factory and ChildList

This factory is the primary mechanism for defining new A2UI components in React [typescript/renderers/react/src/v0_9/adapter.tsx:17-18](). It performs several critical tasks:
1.  **Type Inference**: Infers React prop types directly from the Zod schema defined in the component API [typescript/renderers/react/README.md:149-152]().
2.  **Dynamic Resolution**: Automatically resolves `DynamicValue` types into their literal values by subscribing to the `DataModel` [typescript/renderers/react/README.md:178-181]().
3.  **Two-Way Binding**: For interactive components, injects setter functions (e.g., `setValue`) that update the underlying data model at the correct JSON pointer [typescript/renderers/react/README.md:182-183]().
4.  **Action Handling**: Wraps protocol actions into standard JavaScript functions that can be passed directly to event handlers [typescript/renderers/react/README.md:184-184]().
5.  **Child List Management (`ChildList`)**: Handles recursive child rendering and dynamic templates, mapping child IDs or data arrays to child React nodes within layout primitives using `buildChild` callbacks [typescript/renderers/react/src/node-view.tsx:124-161]().

Sources: [typescript/renderers/react/src/v0_9/adapter.tsx:17-18](), [typescript/renderers/react/README.md:142-185](), [typescript/renderers/react/src/node-view.tsx:124-161]()

## Component Catalog & Markdown Context

The React renderer integrates with universal component definitions and custom markdown routing contexts [typescript/renderers/react/CHANGELOG.md:4-5]().

### Markdown Integration and Context

The React renderer provides a flexible Markdown system through a Context and Hook pattern, allowing seamless rendering within parent React contexts:
1.  **Markdown Component Context (`MarkdownComponentContext`)**: Allows text components to render Markdown through custom React components supplied by the host application [typescript/renderers/react/CHANGELOG.md:4-5]().
2.  **`MarkdownContext` & `useMarkdownRenderer`**: Provides configuration and parsing providers down the component tree [typescript/renderers/react/CHANGELOG.md:15-20]().
3.  **Sanitization & Host Portals**: Content is rendered safely and portaled into the surface's React hosts [typescript/renderers/react/src/A2uiSurface.tsx:45-62]().

Sources: [typescript/renderers/react/CHANGELOG.md:1-20](), [typescript/renderers/react/src/A2uiSurface.tsx:39-62]()

## Testing and Visual Parity

### Integration Testing
*   **A2UI Explorer**: A development tool for exploring components and scenarios, including a message stepper and data model viewer [typescript/renderers/react/a2ui_explorer/src/App.tsx:31-52]().
*   **Example Generation**: A build-time script bundles specification examples into a static module for the explorer [typescript/renderers/react/a2ui_explorer/scripts/generate-examples.mjs:35-57]().
*   **Vitest Suite**: Validates that all specification examples render without throwing errors and correctly handle protocol versions v0.9 and v0.9.1 [typescript/renderers/react/tests/v0_9/adapter.test.tsx:33-201]() [typescript/renderers/react/tests/v0_9/node-surface.test.tsx:17-43]().

### Visual Parity Suite
The project ensures that the React renderer produces identical visual output to other renderers (such as Lit and Angular) through automated tooling:
*   **Pixelmatch**: Used in visual-parity tests to perform bit-for-bit comparisons of screenshots [typescript/renderers/react/a2ui_explorer/package.json:92-92]().
*   **Playwright**: Drives browser interactions for cross-renderer validation [typescript/renderers/react/a2ui_explorer/package.json:92-92]().

Sources: [typescript/renderers/react/tests/v0_9/adapter.test.tsx:33-201](), [typescript/renderers/react/a2ui_explorer/package.json:92-92]()

## Code Entity Mapping

**Code Entity Architecture**
```mermaid
classDiagram
    class MessageProcessor {
        +processMessages(msgs)
        +model: SurfaceGroupModel
    }
    class A2uiSurface {
        +surface: SurfaceModel
    }
    class NodeResolver {
        +rootNode: Signal
    }
    class createComponentImplementation {
        +api: ComponentApi
        +implementation: Function
    }
    class ChildElement {
        +node: ComponentNode
    }

    MessageProcessor --> A2uiSurface : "provides SurfaceModel"
    A2uiSurface --> NodeResolver : "manages"
    NodeResolver --> ChildElement : "resolves"
    ChildElement --> createComponentImplementation : "renders view"
```
Sources: [typescript/renderers/react/src/A2uiSurface.tsx:34-113](), [typescript/renderers/react/src/node-view.tsx:41-64](), [typescript/renderers/react/src/v0_9/adapter.tsx:17-18]()

---

# Page: Flutter Renderer (dart/a2ui_flutter)

# Flutter Renderer (dart/a2ui_flutter)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/e2e_test.yml](.github/workflows/e2e_test.yml)
- [.github/workflows/flutter_packages_test.yml](.github/workflows/flutter_packages_test.yml)
- [blueprints/modules/a2ui_framework_adapter.blueprint.md](blueprints/modules/a2ui_framework_adapter.blueprint.md)
- [dart/a2ui_flutter/CHANGELOG.md](dart/a2ui_flutter/CHANGELOG.md)
- [dart/a2ui_flutter/LICENSE](dart/a2ui_flutter/LICENSE)
- [dart/a2ui_flutter/README.md](dart/a2ui_flutter/README.md)
- [dart/a2ui_flutter/lib/a2ui_flutter.dart](dart/a2ui_flutter/lib/a2ui_flutter.dart)
- [dart/a2ui_flutter/lib/src/a2ui_surface.dart](dart/a2ui_flutter/lib/src/a2ui_surface.dart)
- [dart/a2ui_flutter/lib/src/catalog/basic/layout.dart](dart/a2ui_flutter/lib/src/catalog/basic/layout.dart)
- [dart/a2ui_flutter/lib/src/component_implementation.dart](dart/a2ui_flutter/lib/src/component_implementation.dart)
- [dart/a2ui_flutter/lib/src/node_view.dart](dart/a2ui_flutter/lib/src/node_view.dart)
- [dart/a2ui_flutter/lib/src/signal_state.dart](dart/a2ui_flutter/lib/src/signal_state.dart)
- [dart/a2ui_flutter/lib/src/surface_scope.dart](dart/a2ui_flutter/lib/src/surface_scope.dart)
- [dart/a2ui_flutter/test/a2ui_surface_test.dart](dart/a2ui_flutter/test/a2ui_surface_test.dart)
- [dart/a2ui_flutter/test/catalog/basic/layout_test.dart](dart/a2ui_flutter/test/catalog/basic/layout_test.dart)
- [dart/a2ui_flutter/test/node_view_test.dart](dart/a2ui_flutter/test/node_view_test.dart)
- [dart/a2ui_flutter/test/support/surface_harness.dart](dart/a2ui_flutter/test/support/surface_harness.dart)
- [pubspec.yaml](pubspec.yaml)
- [samples/client/flutter/README.md](samples/client/flutter/README.md)
- [scripts/create_issue.sh](scripts/create_issue.sh)
- [scripts/e2e_test.sh](scripts/e2e_test.sh)

</details>



## Purpose and Scope

`dart/a2ui_flutter` is the in-repo Flutter framework adapter for the A2UI protocol (supporting v1.0 and v0.9). It renders the surfaces of an `a2ui_core` `MessageProcessor` into native Flutter widget trees [dart/a2ui_flutter/README.md:1-5](). The package follows the framework adapter blueprint [blueprints/modules/a2ui_framework_adapter.blueprint.md:1-11](), mapping component schemas and dynamic values directly into reactive Flutter components [dart/a2ui_flutter/README.md:1-5]().

Sources:
- [dart/a2ui_flutter/README.md:1-7]()
- [blueprints/modules/a2ui_framework_adapter.blueprint.md:1-11]()

## Architecture & Ecosystem Map

The Flutter renderer operates as a client-side visualization tier within the broader A2UI architecture. It ingests messages from agent inference engines, maintains surface state through `MessageProcessor` and `SurfaceModel`, and builds interactive layouts using native Flutter widgets.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentIntent"] -->|Produces| B["A2UIJSONPayload"]
    end

    subgraph "CodeEntitySpaceCore"
        B -->|ProcessedBy| C["MessageProcessor"]
        C -->|Manages| D["SurfaceGroupModel"]
        D -->|Exposes| E["SurfaceModel"]
    end

    subgraph "CodeEntitySpaceFlutter"
        E -->|RenderedBy| F["A2uiSurface"]
        F -->|ResolvesVia| G["NodeResolver"]
        G -->|Instantiates| H["ComponentImplementation"]
        H -->|Builds| I["WidgetTree"]
    end
```
Sources:
- [dart/a2ui_flutter/README.md:3-5]()
- [dart/a2ui_flutter/lib/src/a2ui_surface.dart:35-51]()

## `A2uiSurface` Widget & Surface Lifecycle

The `A2uiSurface` widget is the primary entry point for displaying an individual A2UI surface [dart/a2ui_flutter/README.md:36-38](). It listens to a `SurfaceModel` provided by `a2ui_core` and automatically handles mounting, containment via `SurfaceScope`, and dynamic updates [dart/a2ui_flutter/lib/src/a2ui_surface.dart:35-101]().

```mermaid
graph TD
    subgraph "SurfaceLifecycle"
        AS["A2uiSurface"] -->|Initializes| NR["NodeResolver"]
        NR -->|ExposesRoot| RN["rootNode Signal"]
        RN -->|Resolved| NV["NodeView"]
        RN -->|Null/Pending| SZ["SizedBox.shrink"]
    end
```
Sources:
- [dart/a2ui_flutter/lib/src/a2ui_surface.dart:53-101]()
- [dart/a2ui_flutter/lib/src/surface_scope.dart]()

## Node Resolution & Reactivity (`NodeView`)

The renderer manages component trees through an internal node resolution strategy (`NodeView`) that maps flat component definitions to hierarchical Flutter widgets [dart/a2ui_flutter/lib/src/node_view.dart:30-39](). Stateful widgets subscribe to individual node `props` signals without requiring a heavier state management framework [dart/a2ui_flutter/lib/src/node_view.dart:41-67]().

Key behaviors handled by `NodeView`:
- **Incremental Upgrades & Fallbacks**: Pending, unknown-type, or cyclic children render nothing (`SizedBox.shrink()`) instead of progress indicators or diagnostic blocks, taking up zero layout space [dart/a2ui_flutter/CHANGELOG.md:21-29]().
- **Cycle and Error Detection**: Circular references and unknown component types are reported to the surface's error listeners (`SurfaceModel.onError`) [dart/a2ui_flutter/lib/src/node_view.dart:23-29]().
- **Granular Rebuilding**: Changes to bound data models trigger rebuilds exclusively on the affected node and its properties via `SignalState` [dart/a2ui_flutter/lib/src/node_view.dart:41-47]().

```mermaid
graph TD
    subgraph "NodeViewResolution"
        NV["NodeView"] -->|InspectsState| NS["node.state"]
        NS -->|resolved| BR["_buildResolved"]
        NS -->|pending/unknown/cyclic| SK["SizedBox.shrink"]
        BR -->|WrapsSemantics| SM["Semantics / ExcludeSemantics"]
        SM -->|InvokesBuilder| CI["ComponentImplementation.builder"]
    end
```
Sources:
- [dart/a2ui_flutter/lib/src/node_view.dart:30-121]()
- [dart/a2ui_flutter/CHANGELOG.md:19-30]()

## Basic Catalog & Component Implementations

`package:a2ui_flutter/basic_catalog.dart` implements the v1.0 basic catalog (and `v0_9/basic_catalog.dart` for v0.9) using Material widgets [dart/a2ui_flutter/CHANGELOG.md:47-52]().

### Key Components

- **Button**: Renders `FilledButton` for `primary`, `TextButton` for `borderless`, and `OutlinedButton` by default [dart/a2ui_flutter/README.md]() (and layout tests). Validates action prerequisites and handles user activations.
- **Card**: Wraps child components in a Material `Card` with standard padding.
- **List & Layouts (`Row`, `Column`, `List`)**: Handles flex layout constraints, wrapping, alignments (`justify`, `align`), and weights.
- **Media Inputs & Controls**: Text fields, check boxes, choice pickers, sliders, date/time inputs, and video/audio players supporting two-way bindings via `WritableBinding` [dart/a2ui_flutter/README.md:146-162]().
- **Markdown Text**: Integrates with `A2uiMarkdown` builders to render rich text and headers [dart/a2ui_flutter/README.md:113-128]().

Sources:
- [dart/a2ui_flutter/README.md:98-128]()
- [dart/a2ui_flutter/CHANGELOG.md:31-56]()
- [dart/a2ui_flutter/test/catalog/basic/layout_test.dart:30-43]()

## Test Harnesses & Conformance

Testing utilities in `dart/a2ui_flutter/test/support/surface_harness.dart` provide helper functions (`pumpComponents`, `SurfaceHarness`) to simulate agent-to-renderer interactions, inject payloads, and test component reactivity in widget tests [dart/a2ui_flutter/test/catalog/basic/layout_test.dart:23-26]().

```mermaid
graph TD
    subgraph "TestHarnessSpace"
        TH["SurfaceHarness / pumpComponents"] -->|Initializes| SM["SurfaceModel"]
        SM -->|FeedsPayloads| MP["MessageProcessor"]
        MP -->|Drives| AS["A2uiSurface Widget"]
        AS -->|TestedVia| WT["Flutter WidgetTester"]
    end
```
Sources:
- [dart/a2ui_flutter/test/catalog/basic/layout_test.dart:23-115]()
- [dart/a2ui_flutter/test/support/surface_harness.dart]()

---

# Page: SwiftUI Renderer

# SwiftUI Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/reference/renderers.md](docs/public/reference/renderers.md)
- [docs/public/roadmap.md](docs/public/roadmap.md)
- [swift/README.md](swift/README.md)
- [swift/core/README.md](swift/core/README.md)
- [swift/core/Sources/A2UICore/Models/DataBinding.swift](swift/core/Sources/A2UICore/Models/DataBinding.swift)
- [swift/core/Sources/A2UICore/Models/SurfaceGroupModel.swift](swift/core/Sources/A2UICore/Models/SurfaceGroupModel.swift)
- [swift/core/Sources/A2UICore/State/ComponentModel.swift](swift/core/Sources/A2UICore/State/ComponentModel.swift)
- [swift/core/Tests/A2UICoreTests/SurfaceGroupModelTests.swift](swift/core/Tests/A2UICoreTests/SurfaceGroupModelTests.swift)
- [swift/swiftui/README.md](swift/swiftui/README.md)
- [swift/swiftui/Sources/A2UISwiftUI/ComponentImplementation.swift](swift/swiftui/Sources/A2UISwiftUI/ComponentImplementation.swift)
- [swift/swiftui/Sources/A2UISwiftUI/DataBinding+SwiftUI.swift](swift/swiftui/Sources/A2UISwiftUI/DataBinding+SwiftUI.swift)
- [swift/swiftui/Sources/A2UISwiftUI/Surface.swift](swift/swiftui/Sources/A2UISwiftUI/Surface.swift)
- [swift/swiftui/Sources/BasicCatalog/A2UICard.swift](swift/swiftui/Sources/BasicCatalog/A2UICard.swift)
- [swift/swiftui/Sources/BasicCatalog/A2UICheckBox.swift](swift/swiftui/Sources/BasicCatalog/A2UICheckBox.swift)
- [swift/swiftui/Sources/BasicCatalog/A2UIChoicePicker.swift](swift/swiftui/Sources/BasicCatalog/A2UIChoicePicker.swift)
- [swift/swiftui/Sources/BasicCatalog/A2UIColumn.swift](swift/swiftui/Sources/BasicCatalog/A2UIColumn.swift)
- [swift/swiftui/Sources/BasicCatalog/A2UIDateTimeInput.swift](swift/swiftui/Sources/BasicCatalog/A2UIDateTimeInput.swift)
- [swift/swiftui/Sources/BasicCatalog/A2UIIcon.swift](swift/swiftui/Sources/BasicCatalog/A2UIIcon.swift)
- [swift/swiftui/Sources/BasicCatalog/A2UIImage.swift](swift/swiftui/Sources/BasicCatalog/A2UIImage.swift)
- [swift/swiftui/Sources/BasicCatalog/A2UIList.swift](swift/swiftui/Sources/BasicCatalog/A2UIList.swift)
- [swift/swiftui/Sources/BasicCatalog/A2UIRow.swift](swift/swiftui/Sources/BasicCatalog/A2UIRow.swift)
- [swift/swiftui/Sources/BasicCatalog/A2UISlider.swift](swift/swiftui/Sources/BasicCatalog/A2UISlider.swift)
- [swift/swiftui/Sources/BasicCatalog/A2UITabs.swift](swift/swiftui/Sources/BasicCatalog/A2UITabs.swift)
- [swift/swiftui/Sources/BasicCatalog/A2UIText.swift](swift/swiftui/Sources/BasicCatalog/A2UIText.swift)
- [swift/swiftui/Sources/BasicCatalog/DateTimeInputValue.swift](swift/swiftui/Sources/BasicCatalog/DateTimeInputValue.swift)
- [swift/swiftui/Tests/A2UISwiftUITests/A2UISliderTests.swift](swift/swiftui/Tests/A2UISwiftUITests/A2UISliderTests.swift)
- [swift/swiftui/Tests/A2UISwiftUITests/A2UITextTests.swift](swift/swiftui/Tests/A2UISwiftUITests/A2UITextTests.swift)
- [swift/swiftui/Tests/A2UISwiftUITests/DateTimeInputValueTests.swift](swift/swiftui/Tests/A2UISwiftUITests/DateTimeInputValueTests.swift)
- [swift/swiftui/Tests/A2UISwiftUITests/SelectionAccessibilityTests.swift](swift/swiftui/Tests/A2UISwiftUITests/SelectionAccessibilityTests.swift)

</details>



The SwiftUI renderer (`swift/swiftui`, published as the `A2UISwiftUI` and `BasicCatalogSwiftUI` packages) provides a native, declarative rendering layer for A2UI `SurfaceViewModel` trees across Apple platforms (iOS, macOS, iPadOS, tvOS, and visionOS) [swift/swiftui/README.md:1-5](). It maps platform-agnostic component nodes into native SwiftUI views, bridges multi-directional `DataBinding` objects into SwiftUI `Binding` wrappers, manages accessibility attributes, and powers the sample client application [swift/swiftui/README.md:1-26]().

---

## 1. Architecture & Rendering Pipeline (`Surface` & `ComponentNodeView`)

The rendering architecture centers on recursive view evaluation where resolved component trees (`Node`) are dynamically transformed into SwiftUI views via registered component catalogs [swift/swiftui/Sources/A2UISwiftUI/Surface.swift:24-71]().

`Surface` observes a `SurfaceViewModel` and renders resolved nodes using component view builders extracted from provided SwiftUI component catalogs, propagating active themes and catalog dictionaries through the SwiftUI environment [swift/swiftui/Sources/A2UISwiftUI/Surface.swift:24-72](). `ComponentNodeView` handles recursive node rendering, performing lookups via `Surface.render(node:using:defaultCatalogID:)` [swift/swiftui/Sources/A2UISwiftUI/Surface.swift:82-105]().

```mermaid
graph TD
    Root["Surface(viewModel:catalogs:)"] --> Env["Environment Keys: a2uiCatalogs, a2uiDefaultCatalogID"]
    Env --> NodeView["ComponentNodeView(node: Node)"]
    NodeView --> Lookup["Surface.render(node:using:defaultCatalogID:)"]
    Lookup -->|Found| NativeView["Concrete SwiftUI View (e.g. A2UIText, A2UISlider, A2UICard)"]
    Lookup -->|Not Found| Fallback["fallbackView (EmptyView & Warning)"]
    NativeView --> Modifier["A2UIAccessibilityModifier"]
    Modifier --> Preference["A2UIAccessibilityControlKey Prefs"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for the SwiftUI rendering pipeline (`Surface` and `ComponentNodeView`).*

Sources: `swift/swiftui/Sources/A2UISwiftUI/Surface.swift:24-105()`, `swift/swiftui/README.md:14-26()`

---

## 2. Basic Catalog SwiftUI Views

The `BasicCatalogSwiftUI` target provides concrete native SwiftUI implementations for all standard A2UI components conforming to `ComponentImplementation` [swift/swiftui/README.md:19-26](). 

### Text & Markdown (`A2UIText`)
* **`A2UIText`**: Renders text components supporting variants such as `body`, `caption`, and heading levels `h1` through `h5` which map to semantic font styles like `.largeTitle`, `.title`, `.title2`, `.title3`, and `.headline` [swift/swiftui/Sources/BasicCatalog/A2UIText.swift:33-87](). It incorporates inline markdown parsing via `attributedMarkdown(_:)` and structured multi-block rendering via `MarkdownBlockView` [swift/swiftui/Sources/BasicCatalog/A2UIText.swift:111-211]().

### Inputs & Controls (`A2UISlider`, `A2UIDateTimeInput`)
* **`A2UISlider`**: Renders a range input component using `Slider`, supporting step calculations derived from v1.0 `steps` properties (`(max - min) / steps`) and dynamic validation error displays [swift/swiftui/Sources/BasicCatalog/A2UISlider.swift:33-114]().
* **`A2UIDateTimeInput`**: Integrates SwiftUI `DatePicker` elements with robust ISO8601 date-string parsing and formatting via `DateTimeInputValue`, preserving input shapes, time zones, and precision across edits [swift/swiftui/Sources/BasicCatalog/A2UIDateTimeInput.swift:35-164](), [swift/swiftui/Sources/BasicCatalog/DateTimeInputValue.swift:27-133]().

```mermaid
graph TD
    NodeInstance["Node (Resolved Properties)"] --> Accessors["Typed Accessors: node.string(), node.double(), node.binding()"]
    Accessors --> Text["A2UIText View"]
    Accessors --> Slider["A2UISlider View"]
    Accessors --> DateTime["A2UIDateTimeInput View"]
    Text --> Markdown["attributedMarkdown() / MarkdownBlockView"]
    Slider --> Binding["SwiftUI Binding<Double>"]
    DateTime --> DateBinding["SwiftUI Binding<Date>"]
    Binding --> CoreData["DataModel / DataBinding State"]
    DateBinding --> CoreData
```
*Figure 2: Component instantiation and data binding flow bridging node structures to SwiftUI views for `A2UIText`, `A2UISlider`, and `A2UIDateTimeInput`.*

Sources: `swift/swiftui/Sources/BasicCatalog/A2UIText.swift:33-211()`, `swift/swiftui/Sources/BasicCatalog/A2UISlider.swift:33-114()`, `swift/swiftui/Sources/BasicCatalog/A2UIDateTimeInput.swift:35-164()`, `swift/swiftui/Sources/BasicCatalog/DateTimeInputValue.swift:27-133()`

---

## 3. DataBinding & State Management Bridging

The SwiftUI adapter bridges A2UI's core reactive data structures (`DataBinding<T>`) into standard SwiftUI `Binding<T>` constructs. 

`Node` provides typed helper accessors that unwrap raw properties, static literals, and active data bindings seamlessly:
* `node.string(for:)` unwraps literal strings, `DataBinding<String>`, and JSON values [swift/swiftui/Sources/BasicCatalog/A2UIText.swift:40-42]() [swift/swift/Sources/A2UICore/Models/Node.swift:98-125]().
* `node.double(for:)` and `node.int(for:)` handle numeric conversions across bindings and JSON values [swift/swift/Sources/BasicCatalog/A2UISlider.swift:44-59]() [swift/swift/Sources/A2UICore/Models/Node.swift:127-154]().
* `node.binding(for:default:)` establishes live two-way synchronization with the underlying surface `DataModel` [swift/swiftui/Sources/BasicCatalog/A2UISlider.swift:64-66](). When user interaction modifies a SwiftUI control (such as adjusting a slider or picking a date), the wrapped `Binding` invokes `dataBinding.set(...)`, propagating mutations back through the message processor and surface state model.

Sources: `swift/swiftui/Sources/BasicCatalog/A2UISlider.swift:64-66()`, `swift/swiftui/Sources/BasicCatalog/A2UIDateTimeInput.swift:74-92()`, `swift/core/Sources/A2UICore/Models/Node.swift:97-174()`

---

## 4. Accessibility System

The SwiftUI renderer implements comprehensive accessibility compliance through environment modifiers and custom view extensions [swift/swiftui/README.md:75-108]().

Key behaviors of the accessibility layer include:
* **Attribute Mapping**: Explicit A2UI accessibility attributes (`label`, `description`, `hidden`, `live`) are mapped directly to SwiftUI modifiers (`accessibilityLabel`, `accessibilityHint`, `accessibilityHidden`) [swift/swiftui/README.md:75-84]().
* **Heading Semantics**: Text headings (`h1`–`h5` variants and markdown headings) apply `.accessibilityAddTraits(.isHeader)` and `.accessibilityHeading(...)` so VoiceOver announces them correctly and exposes them in the accessibility headings rotor [swift/swiftui/Sources/BasicCatalog/A2UIText.swift:71-108]().
* **Control Coordination**: Components with internal focusable controls (such as sliders or date pickers with surrounding labels) utilize `.a2uiAccessibilityControl(for:defaultLabel:)` to communicate control ownership and suppress duplicate container readings [swift/swiftui/README.md:86-96]() [swift/swiftui/Sources/BasicCatalog/A2UISlider.swift:97]() [swift/swiftui/Sources/BasicCatalog/A2UIDateTimeInput.swift:114]().

Sources: `swift/swiftui/README.md:75-108()`, `swift/swiftui/Sources/BasicCatalog/A2UIText.swift:71-108()`, `swift/swiftui/Sources/BasicCatalog/A2UISlider.swift:97()`, `swift/swiftui/Sources/BasicCatalog/A2UIDateTimeInput.swift:114()`

---

## 5. Sample Client and Diagnostic Tooling

The SwiftUI sample client (`swift/sample/`) demonstrates end-to-end integration of the `A2UISwiftUI` renderer and core runtime packages [swift/README.md:26-29](). It runs as an iOS and macOS gallery application testing interactive streaming, state updates, data model bindings, and component rendering [swift/README.md:26-29]().

Sources: `swift/README.md:26-29()`, `swift/swiftui/README.md:1-5()`

---

# Page: Markdown Renderer (@a2ui/markdown-it)

# Markdown Renderer (@a2ui/markdown-it)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [typescript/core/web_core/src/common/sanitize_media_url.test.ts](typescript/core/web_core/src/common/sanitize_media_url.test.ts)
- [typescript/core/web_core/src/common/sanitize_media_url.ts](typescript/core/web_core/src/common/sanitize_media_url.ts)
- [typescript/core/web_core/src/index.ts](typescript/core/web_core/src/index.ts)
- [typescript/core/web_core/src/universal/basic_catalog/components/AudioPlayer.test.ts](typescript/core/web_core/src/universal/basic_catalog/components/AudioPlayer.test.ts)
- [typescript/core/web_core/src/universal/basic_catalog/components/AudioPlayer.ts](typescript/core/web_core/src/universal/basic_catalog/components/AudioPlayer.ts)
- [typescript/core/web_core/src/universal/basic_catalog/components/Image.test.ts](typescript/core/web_core/src/universal/basic_catalog/components/Image.test.ts)
- [typescript/core/web_core/src/universal/basic_catalog/components/Image.ts](typescript/core/web_core/src/universal/basic_catalog/components/Image.ts)
- [typescript/core/web_core/src/universal/basic_catalog/components/Video.test.ts](typescript/core/web_core/src/universal/basic_catalog/components/Video.test.ts)
- [typescript/core/web_core/src/universal/basic_catalog/components/Video.ts](typescript/core/web_core/src/universal/basic_catalog/components/Video.ts)
- [typescript/core/web_core/src/universal/index.ts](typescript/core/web_core/src/universal/index.ts)
- [typescript/renderers/lit/src/0.8/media.test.ts](typescript/renderers/lit/src/0.8/media.test.ts)

</details>



The `@a2ui/markdown-it` package provides a secure and standardized mechanism to parse and render Markdown content within A2UI components [renderers/markdown/markdown-it/package.json:4-4](). Because A2UI operates as an Agent-to-User interface where content is dynamically synthesized by Large Language Models (LLMs), text payloads must be treated as untrusted. This package wraps the `markdown-it` parser with `DOMPurify` to guarantee that generated HTML output is sanitized against cross-site scripting (XSS) vulnerabilities prior to DOM insertion [renderers/markdown/markdown-it/package.json:4-4]().

Sources: [renderers/markdown/markdown-it/package.json:4-4]()

## Implementation Overview

The core functionality centers on transforming raw Markdown strings into sanitized, secure HTML strings [renderers/markdown/markdown-it/package.json:4-4](). This utility is consumed by downstream framework renderers (such as Lit, Angular, and React) to power text components [renderers/lit/src/v0_9/catalogs/basic/components/Text.ts:103-104]().

### Data Flow and Sanitization Pipeline

The rendering lifecycle follows a sequential validation and transformation pipeline:
1.  **Parsing**: Raw input strings are processed by `markdown-it` [renderers/markdown/markdown-it/package.json:48-48]().
2.  **HTML Generation**: The parser emits an initial HTML string representation.
3.  **Sanitization**: The raw HTML string passes through `DOMPurify` to purge unauthorized tags and attributes [renderers/markdown/markdown-it/package.json:47-47]().
4.  **Rendering**: The resulting sanitized HTML is injected into target renderer nodes.

Asynchronous rendering pipelines are supported through the `MarkdownRenderer` type definition, which evaluates to a `Promise<string>` [renderers/markdown/markdown-it/CHANGELOG.md:9-9]().

Title: "Markdown Processing Pipeline"
```mermaid
graph TD
  subgraph "@a2ui/markdown-it"
    Input["Markdown String"] --> MD_Parser["markdown-it Parser"]
    MD_Parser -- "render()" --> RawHTML["Raw HTML String"]
    RawHTML --> Purifier["sanitize() via DOMPurify"]
    Purifier --> SafeHTML["Sanitized HTML String"]
  end
  SafeHTML --> Renderer["Renderer Component (A2uiBasicTextElement)"]
```
Sources: [renderers/markdown/markdown-it/package.json:46-49](), [renderers/markdown/markdown-it/CHANGELOG.md:9-9]()

Sources: [renderers/markdown/markdown-it/package.json:46-49](), [renderers/markdown/markdown-it/CHANGELOG.md:9-9]()

## Integration Across Renderers

The `@a2ui/markdown-it` library serves as a unified dependency across web renderers to ensure consistent agent text presentation.

### Lit Integration
In the Lit renderer package (`@a2ui/lit`), Markdown rendering is driven by a custom template directive [renderers/lit/src/v0_9/directives/markdown.ts:75-75]().

*   **Context Consumption**: Components like `A2uiBasicTextElement` access the active markdown renderer via `Context.markdown` [renderers/lit/src/v0_9/catalogs/basic/components/Text.ts:103-104]().
*   **Directive Invocation**: The `markdown(text, renderer)` directive executes the transformation inside the Lit component lifecycle [renderers/lit/src/v0_9/catalogs/basic/components/Text.ts:136-136]().
*   **Asynchronous Handling**: The `MarkdownDirective` integrates Lit's `until` and `unsafeHTML` primitives to handle asynchronous resolution, rendering a fallback placeholder until sanitization completes [renderers/lit/src/v0_9/directives/markdown.ts:51-60]().
*   **Variant Mapping**: The `Text` component dynamically prefixes Markdown block headers (e.g., `#`, `##`) depending on the component's `variant` schema property (h1-h5) prior to parser execution [renderers/lit/src/v0_9/catalogs/basic/components/Text.ts:116-134]().

### Angular Integration
The Angular renderer utilizes the shared markdown pipeline for component text formatting.

*   **Peer Dependency**: Included as an optional peer dependency within `@a2ui/angular` [yarn.lock:119-125]().
*   **Application Consumption**: Workspace samples and orchestrator projects explicitly declare dependencies on `@a2ui/markdown-it` to render streaming agent dialogs [samples/community/client/angular/projects/orchestrator/package.json:15-15](), [samples/community/client/angular/package.json:19-19]().

Sources: [renderers/lit/src/v0_9/directives/markdown.ts:51-75](), [renderers/lit/src/v0_9/catalogs/basic/components/Text.ts:103-136](), [samples/community/client/angular/projects/orchestrator/package.json:15-15]()

## Code Entity Maps

The following diagrams map logical markdown abstractions directly to underlying code entities and packages.

Title: "Markdown Entity Space Mapping"
```mermaid
classDiagram
  class MarkdownPackage {
    <<package>>
    "@a2ui/markdown-it"
  }
  class MarkdownDirective {
    <<directive>>
    "markdown()"
  }
  class A2uiBasicTextElement {
    <<custom-element>>
    "A2uiBasicTextElement"
  }
  class MarkdownRendererType {
    <<type>>
    "MarkdownRenderer"
  }
  class MarkdownContext {
    <<context>>
    "Context.markdown"
  }

  MarkdownPackage ..> MarkdownRendererType : implements
  MarkdownDirective <.. A2uiBasicTextElement : uses_in_render
  MarkdownContext --o A2uiBasicTextElement : consumed_by
  MarkdownRendererType --o MarkdownDirective : passed_as_argument
```
Sources: [renderers/lit/src/v0_9/catalogs/basic/components/Text.ts:103-136](), [renderers/lit/src/v0_9/directives/markdown.ts:23-75](), [renderers/lit/src/v0_9/context/context.ts:21-21]()

Title: "Component to Directive Execution Flow"
```mermaid
graph LR
  subgraph "renderers/lit/src/v0_9"
    A2uiBasicTextElement["A2uiBasicTextElement"] -- "calls" --> markdown_dir["markdown() directive"]
    markdown_dir -- "uses" --> MarkdownDirective["MarkdownDirective class"]
    MarkdownDirective -- "awaits" --> renderer_fn["MarkdownRenderer function"]
  end
  subgraph "@a2ui/markdown-it"
    renderer_fn -- "wraps" --> MDIT["markdown-it"]
    renderer_fn -- "wraps" --> DP["dompurify"]
  end
```
Sources: [renderers/lit/src/v0_9/catalogs/basic/components/Text.ts:136-136](), [renderers/lit/src/v0_9/directives/markdown.ts:51-52](), [renderers/markdown/markdown-it/package.json:46-49]()

Sources: [renderers/lit/src/v0_9/catalogs/basic/components/Text.ts:103-136](), [renderers/lit/src/v0_9/directives/markdown.ts:23-75](), [renderers/markdown/markdown-it/package.json:46-49]()

## Package Configuration

Managed via `wireit` tasks and compiled using TypeScript, `@a2ui/markdown-it` depends on `@a2ui/web_core` for foundational type specifications [renderers/markdown/markdown-it/package.json:67-71]().

| Configuration Property | Value Specifier |
| :--- | :--- |
| **Package Name** | `@a2ui/markdown-it` |
| **Main Entry Point** | `./dist/src/markdown.js` [renderers/markdown/markdown-it/package.json:24-24]() |
| **Type Definitions** | `./dist/src/markdown.d.ts` [renderers/markdown/markdown-it/package.json:25-25]() |
| **Runtime Dependencies** | `dompurify` (3.4.11), `markdown-it` (^14.2.0) [renderers/markdown/markdown-it/package.json:46-49]() |

### Build and Test Workflow
TypeScript sources compile to ECMAScript modules, and verification is carried out via the Node.js native test runner [renderers/markdown/markdown-it/package.json:83-88]().

Title: "Build and Test Workflow"
```mermaid
graph LR
  TS_Source["src/**/*.ts"] -- "tsc -b" --> Dist["dist/src/*.js"]
  Dist -- "node --test" --> TestResults["*.test.js"]
  Dist_WebCore["@a2ui/web_core"] -- "dependency" --> TS_Source
```
Sources: [renderers/markdown/markdown-it/package.json:67-88]()

Sources: [renderers/markdown/markdown-it/package.json:24-88]()

## Security Considerations

Because A2UI runtimes execute agent-supplied strings, defense-in-depth sanitization is enforced:
*   **XSS Mitigation**: `DOMPurify` filters all parse outputs from `markdown-it` prior to browser DOM insertion [renderers/markdown/markdown-it/package.json:47-47]().
*   **Missing Renderer Fallback**: The Lit `MarkdownDirective` emits a console warning if instantiated without a valid context renderer, alerting developers to unparsed markdown paths [renderers/lit/src/v0_9/directives/markdown.ts:63-70]().

Sources: [renderers/markdown/markdown-it/package.json:46-49](), [renderers/lit/src/v0_9/directives/markdown.ts:63-70]()

---

# Page: Agent SDKs

# Agent SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blueprints/modules/a2ui_agent.blueprint.md](blueprints/modules/a2ui_agent.blueprint.md)
- [conformance/agent/express/response_parser.yaml](conformance/agent/express/response_parser.yaml)
- [dart/a2ui_agent/CHANGELOG.md](dart/a2ui_agent/CHANGELOG.md)
- [dart/a2ui_agent/lib/src/inference_format.dart](dart/a2ui_agent/lib/src/inference_format.dart)
- [dart/a2ui_agent/lib/src/inference_formats/direct_json/prompt_generator.dart](dart/a2ui_agent/lib/src/inference_formats/direct_json/prompt_generator.dart)
- [dart/a2ui_agent/lib/src/inference_formats/express/compiler.dart](dart/a2ui_agent/lib/src/inference_formats/express/compiler.dart)
- [dart/a2ui_agent/lib/src/inference_formats/express/decompiler.dart](dart/a2ui_agent/lib/src/inference_formats/express/decompiler.dart)
- [dart/a2ui_agent/lib/src/inference_formats/express/prompt_generator.dart](dart/a2ui_agent/lib/src/inference_formats/express/prompt_generator.dart)
- [dart/a2ui_agent/lib/src/inference_formats/express/schema_helper.dart](dart/a2ui_agent/lib/src/inference_formats/express/schema_helper.dart)
- [dart/a2ui_agent/lib/src/processor/generator.dart](dart/a2ui_agent/lib/src/processor/generator.dart)
- [dart/a2ui_agent/lib/src/utils/catalog_resolver.dart](dart/a2ui_agent/lib/src/utils/catalog_resolver.dart)
- [dart/a2ui_agent/test/conformance/express_conformance_test.dart](dart/a2ui_agent/test/conformance/express_conformance_test.dart)
- [dart/a2ui_agent/test/express_decompiler_test.dart](dart/a2ui_agent/test/express_decompiler_test.dart)
- [dart/a2ui_agent/test/express_test.dart](dart/a2ui_agent/test/express_test.dart)
- [dart/a2ui_agent/test/generator_test.dart](dart/a2ui_agent/test/generator_test.dart)
- [python/a2ui_agent/CHANGELOG.md](python/a2ui_agent/CHANGELOG.md)
- [python/a2ui_agent/src/a2ui/inference_formats/express/parser.py](python/a2ui_agent/src/a2ui/inference_formats/express/parser.py)
- [python/a2ui_agent/src/a2ui/parser/lexer.py](python/a2ui_agent/src/a2ui/parser/lexer.py)
- [python/a2ui_agent/tests/conformance/test_conformance.py](python/a2ui_agent/tests/conformance/test_conformance.py)
- [python/a2ui_agent/tests/parser/test_lexer.py](python/a2ui_agent/tests/parser/test_lexer.py)
- [typescript/agents/a2ui_agent/CHANGELOG.md](typescript/agents/a2ui_agent/CHANGELOG.md)
- [typescript/agents/a2ui_agent/src/inference-formats/express/parser.ts](typescript/agents/a2ui_agent/src/inference-formats/express/parser.ts)
- [typescript/agents/a2ui_agent/src/parser/lexer.ts](typescript/agents/a2ui_agent/src/parser/lexer.ts)
- [typescript/agents/a2ui_agent/tests/unit/parser/lexer.test.ts](typescript/agents/a2ui_agent/tests/unit/parser/lexer.test.ts)

</details>



Overview of agent-side libraries (Python, Dart, TypeScript, Kotlin, Swift) that generate, validate, and stream A2UI: generators, request processors, catalog configs/transformers, and inference formats. Links to child pages.

## Core Architecture

The A2UI Agent SDKs provide unified abstractions across multiple programming languages to help Large Language Models (LLMs) and autonomous agents understand available UI capabilities and ensure generated payloads conform strictly to negotiated contracts [blueprints/modules/a2ui_agent.blueprint.md:7-21]().

### Natural Language to Code Entities

The following diagrams illustrate how high-level agent concepts map to specific classes and files within the SDK architecture.

**SDK Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Instruction[""System Instructions""]
        Components[""UI Components""]
        Output[""LLM Output Stream""]
    end

    subgraph "CodeEntitySpace"
        Generator[""A2uiGenerator""]
        Processor[""A2uiRequestProcessor""]
        Format[""InferenceFormatFactory""]
        Validator[""PayloadValidator""]
    end

    Instruction --> Generator
    Components --> Processor
    Output --> Format
    Format --> Validator
```
Sources: [blueprints/modules/a2ui_agent.blueprint.md:24-42]()

**Agent Processing Pipeline**
```mermaid
graph LR
    subgraph "Capabilities"
        Config[""CatalogConfig""]
    end
    subgraph "Execution"
        ReqProc[""A2uiRequestProcessor""]
    end
    subgraph "ParsingAndTransport"
        Parser[""DirectJsonParser / ExpressParser""]
    end

    Config --> ReqProc
    ReqProc --> Parser
```
Sources: [blueprints/modules/a2ui_agent.blueprint.md:44-55]()

## Child Pages & Sub-topics

### 5.1 Python SDKs (core, agent, a2a, adk)
The Python SDK libraries (`python/a2ui_core`, `python/a2ui_agent`, plus `a2ui_a2a` and `a2ui_adk`) provide reference implementations for catalog modeling, payload validation via `PayloadValidator` [python/a2ui_core/src/a2ui/core/validation/payload_validator.py:30-38](), RPC handling (`RpcHandler`), Pydantic schema generation, inference formats, A2A extensions, and Google ADK toolsets.
For details, see [Python SDKs (core, agent, a2a, adk)](#5.1).
Sources: [python/a2ui_agent/CHANGELOG.md:1-50](), [python/a2ui_core/CHANGELOG.md:1-40]()

### 5.2 Dart SDKs (a2ui_core, a2ui_agent, a2ui_cli)
The Dart packages (`a2ui_core` runtime, `a2ui_agent` containing `A2uiGenerator`, `A2uiRequestProcessor`, Express/Direct JSON formats, catalog providers, and validation) alongside the `a2ui_cli` catalog analyzer tool deliver robust agent capabilities for Dart and Flutter developers.
For details, see [Dart SDKs (a2ui_core, a2ui_agent, a2ui_cli)](#5.2).
Sources: [dart/a2ui_agent/CHANGELOG.md:1-40](), [dart/a2ui_core/pubspec.yaml:15-20]()

### 5.3 TypeScript Agent SDK & Catalog Packages
Located under `typescript/agents/a2ui_agent` and `typescript/catalogs`, these packages support agent-side generation in TypeScript, shared catalog packages, Model Context Protocol (MCP) catalog bindings, and publishing automation scripts.
For details, see [TypeScript Agent SDK & Catalog Packages](#5.3).
Sources: [blueprints/modules/a2ui_agent.blueprint.md:1-21]()

### 5.4 Swift Core SDK
The Swift core library (`swift/core`) provides A2UICore components (`MessageProcessor`, `SurfaceViewModel`, `NodeResolver`, and `DataModel`), an A2UIJSON schema registry, BasicCatalog functions, Package.swift layouts, and conformance test runners.
For details, see [Swift Core SDK](#5.4).
Sources: [conformance/conformance_schema.json:1-30]()

### 5.5 Kotlin Agent SDK (legacy)
The legacy Kotlin agent SDK (`kotlin/agent_sdk_legacy`) provides streaming parsers, block lexers, payload fixers, inference strategies, Express format support, and A2A/ADK conformance test suites.
For details, see [Kotlin Agent SDK (legacy)](#5.5).
Sources: [conformance/conformance_schema.json:1-30]()

### 5.6 Inference Formats & Streaming Parsers
Covers the inference format abstraction layer: Direct JSON prompt generation, streaming chunk healing, Express, Elemental, and Atom formats, multi-catalog prompting, macros, and prompt fixtures.
For details, see [Inference Formats & Streaming Parsers](#5.6).
Sources: [python/a2ui_agent/CHANGELOG.md:25-68](), [dart/a2ui_agent/CHANGELOG.md:5-15]()

### 5.7 Conformance Suite
The shared YAML conformance suite located in `conformance/` covers core validation, expressions, data models, RPC, node resolution, agent inference formats (direct JSON, express, builder, macros), extensions, test data fixtures, and per-language test harnesses.
For details, see [Conformance Suite](#5.7).
Sources: [python/a2ui_core/tests/test_conformance.py:80-99](), [conformance/conformance_schema.json:1-30]()

---

# Page: Python SDKs (core, agent, a2a, adk)

# Python SDKs (core, agent, a2a, adk)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/a2ui-generate-pydantic-models/SKILL.md](.agents/skills/a2ui-generate-pydantic-models/SKILL.md)
- [.agents/skills/a2ui-generate-pydantic-models/scripts/codegen_pydantic.py](.agents/skills/a2ui-generate-pydantic-models/scripts/codegen_pydantic.py)
- [.agents/skills/a2ui-generate-pydantic-models/scripts/engine.py](.agents/skills/a2ui-generate-pydantic-models/scripts/engine.py)
- [.agents/skills/a2ui-generate-pydantic-models/scripts/schema_generators.py](.agents/skills/a2ui-generate-pydantic-models/scripts/schema_generators.py)
- [.agents/skills/a2ui-generate-pydantic-models/scripts/utils.py](.agents/skills/a2ui-generate-pydantic-models/scripts/utils.py)
- [conformance/agent/direct_json/compiler.yaml](conformance/agent/direct_json/compiler.yaml)
- [docs/public/guides/agent-development.md](docs/public/guides/agent-development.md)
- [docs/public/guides/authoring-components.md](docs/public/guides/authoring-components.md)
- [python/a2ui_a2a/CHANGELOG.md](python/a2ui_a2a/CHANGELOG.md)
- [python/a2ui_a2a/README.md](python/a2ui_a2a/README.md)
- [python/a2ui_a2a/src/a2ui/a2a/parts.py](python/a2ui_a2a/src/a2ui/a2a/parts.py)
- [python/a2ui_a2a/tests/test_parts.py](python/a2ui_a2a/tests/test_parts.py)
- [python/a2ui_adk/CHANGELOG.md](python/a2ui_adk/CHANGELOG.md)
- [python/a2ui_adk/README.md](python/a2ui_adk/README.md)
- [python/a2ui_adk/src/a2ui/adk/__init__.py](python/a2ui_adk/src/a2ui/adk/__init__.py)
- [python/a2ui_adk/src/a2ui/adk/a2a/part_converter.py](python/a2ui_adk/src/a2ui/adk/a2a/part_converter.py)
- [python/a2ui_adk/src/a2ui/adk/send_a2ui_to_client_toolset.py](python/a2ui_adk/src/a2ui/adk/send_a2ui_to_client_toolset.py)
- [python/a2ui_adk/tests/a2a/test_part_converter.py](python/a2ui_adk/tests/a2a/test_part_converter.py)
- [python/a2ui_adk/tests/test_lazy_a2a_exports.py](python/a2ui_adk/tests/test_lazy_a2a_exports.py)
- [python/a2ui_adk/tests/test_send_a2ui_to_client_toolset.py](python/a2ui_adk/tests/test_send_a2ui_to_client_toolset.py)
- [python/a2ui_agent/README.md](python/a2ui_agent/README.md)
- [python/a2ui_agent/agent_development.md](python/a2ui_agent/agent_development.md)
- [python/a2ui_agent/src/a2ui/constants.py](python/a2ui_agent/src/a2ui/constants.py)
- [python/a2ui_agent/src/a2ui/inference_formats/__init__.py](python/a2ui_agent/src/a2ui/inference_formats/__init__.py)
- [python/a2ui_agent/src/a2ui/inference_formats/direct_json/parser.py](python/a2ui_agent/src/a2ui/inference_formats/direct_json/parser.py)
- [python/a2ui_agent/src/a2ui/inference_formats/direct_json/response_stream.py](python/a2ui_agent/src/a2ui/inference_formats/direct_json/response_stream.py)
- [python/a2ui_agent/src/a2ui/inference_formats/express/__init__.py](python/a2ui_agent/src/a2ui/inference_formats/express/__init__.py)
- [python/a2ui_agent/src/a2ui/inference_formats/express/format.py](python/a2ui_agent/src/a2ui/inference_formats/express/format.py)
- [python/a2ui_agent/src/a2ui/parser/__init__.py](python/a2ui_agent/src/a2ui/parser/__init__.py)
- [python/a2ui_agent/src/a2ui/parser/parser.py](python/a2ui_agent/src/a2ui/parser/parser.py)
- [python/a2ui_agent/src/a2ui/parser/response_stream.py](python/a2ui_agent/src/a2ui/parser/response_stream.py)
- [python/a2ui_agent/src/a2ui/processor/generator.py](python/a2ui_agent/src/a2ui/processor/generator.py)
- [python/a2ui_agent/src/a2ui/processor/processor.py](python/a2ui_agent/src/a2ui/processor/processor.py)
- [python/a2ui_agent/src/a2ui/utils/__init__.py](python/a2ui_agent/src/a2ui/utils/__init__.py)
- [python/a2ui_agent/src/a2ui/utils/examples.py](python/a2ui_agent/src/a2ui/utils/examples.py)
- [python/a2ui_agent/src/a2ui/utils/renderer_state.py](python/a2ui_agent/src/a2ui/utils/renderer_state.py)
- [python/a2ui_agent/tests/conftest.py](python/a2ui_agent/tests/conftest.py)
- [python/a2ui_agent/tests/parser/test_renderer_state_parsing.py](python/a2ui_agent/tests/parser/test_renderer_state_parsing.py)
- [python/a2ui_agent/tests/parser/test_streaming_delete_surface.py](python/a2ui_agent/tests/parser/test_streaming_delete_surface.py)
- [python/a2ui_agent/tests/processor/test_request_processor.py](python/a2ui_agent/tests/processor/test_request_processor.py)
- [python/a2ui_agent/tests/utils/test_renderer_state.py](python/a2ui_agent/tests/utils/test_renderer_state.py)
- [python/a2ui_agent/tests/utils/test_renderer_state_timing.py](python/a2ui_agent/tests/utils/test_renderer_state_timing.py)
- [python/a2ui_agent/tests/utils/test_validation.py](python/a2ui_agent/tests/utils/test_validation.py)
- [python/a2ui_core/src/a2ui/core/basic_catalog/v0_8/components.py](python/a2ui_core/src/a2ui/core/basic_catalog/v0_8/components.py)
- [python/a2ui_core/src/a2ui/core/basic_catalog/v0_9/__init__.py](python/a2ui_core/src/a2ui/core/basic_catalog/v0_9/__init__.py)
- [python/a2ui_core/src/a2ui/core/basic_catalog/v0_9/components.py](python/a2ui_core/src/a2ui/core/basic_catalog/v0_9/components.py)
- [python/a2ui_core/src/a2ui/core/basic_catalog/v0_9/function_apis.py](python/a2ui_core/src/a2ui/core/basic_catalog/v0_9/function_apis.py)
- [python/a2ui_core/src/a2ui/core/basic_catalog/v0_9/styles.py](python/a2ui_core/src/a2ui/core/basic_catalog/v0_9/styles.py)
- [python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/components.py](python/a2ui_core/src/a2ui/core/basic_catalog/v1_0/components.py)
- [python/a2ui_core/src/a2ui/core/schema/__init__.py](python/a2ui_core/src/a2ui/core/schema/__init__.py)
- [python/a2ui_core/src/a2ui/core/schema/v0_9/__init__.py](python/a2ui_core/src/a2ui/core/schema/v0_9/__init__.py)
- [python/a2ui_core/src/a2ui/core/schema/v0_9/client_capabilities.py](python/a2ui_core/src/a2ui/core/schema/v0_9/client_capabilities.py)
- [python/a2ui_core/src/a2ui/core/schema/v0_9/client_to_server.py](python/a2ui_core/src/a2ui/core/schema/v0_9/client_to_server.py)
- [python/a2ui_core/src/a2ui/core/schema/v0_9/common_types.py](python/a2ui_core/src/a2ui/core/schema/v0_9/common_types.py)
- [python/a2ui_core/src/a2ui/core/schema/v0_9/constants.py](python/a2ui_core/src/a2ui/core/schema/v0_9/constants.py)
- [python/a2ui_core/src/a2ui/core/schema/v0_9/server_to_client.py](python/a2ui_core/src/a2ui/core/schema/v0_9/server_to_client.py)
- [python/a2ui_core/src/a2ui/core/schema/v1_0/__init__.py](python/a2ui_core/src/a2ui/core/schema/v1_0/__init__.py)
- [python/a2ui_core/src/a2ui/core/schema/v1_0/catalog_definition.py](python/a2ui_core/src/a2ui/core/schema/v1_0/catalog_definition.py)
- [python/a2ui_core/src/a2ui/core/schema/v1_0/common_types.py](python/a2ui_core/src/a2ui/core/schema/v1_0/common_types.py)
- [python/a2ui_core/tests/test_accessibility.py](python/a2ui_core/tests/test_accessibility.py)
- [python/a2ui_core/tests/test_codegen_pydantic.py](python/a2ui_core/tests/test_codegen_pydantic.py)
- [python/a2ui_core/tests/test_dynamic_types_strictness.py](python/a2ui_core/tests/test_dynamic_types_strictness.py)
- [python/a2ui_core/tests/test_schema.py](python/a2ui_core/tests/test_schema.py)
- [samples/agent/adk/custom-components-example/pyproject.toml](samples/agent/adk/custom-components-example/pyproject.toml)
- [samples/agent/adk/restaurant_finder/pyproject.toml](samples/agent/adk/restaurant_finder/pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page details the Python SDKs for A2UI, specifically `a2ui-core`, `a2ui-agent`, `a2ui-a2a`, and `a2ui-adk` [uv.lock:17-39](). It covers their roles in catalog modeling, payload validation, RPC handling, Pydantic schema codegen, inference formats, A2A utilities, and ADK converters [python/a2ui_agent/CHANGELOG.md:78-100](), [python/a2ui_adk/CHANGELOG.md:20-58]().

## Core Architecture

The SDK is organized into modular components handling protocol versions, schema validation, parsing, and integration with the Agent Development Kit (ADK) [python/a2ui_agent/README.md:10-70]().

### System Overview Diagram

This diagram illustrates the flow from LLM output through the SDK components to produce validated A2A parts, bridging Natural Language Space to Code Entity Space.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace[Natural Language Space - LLM Output]"
        LLMTextStream["LLM_Text_Stream"] --> DirectJsonParser["DirectJsonParser"]
        ToolCallResponse["Tool_Call_Response"] --> A2uiPartConverter["A2uiPartConverter"]
    end

    subgraph "AgentSDKSpace[a2ui_agent SDK - Code Entity Space]"
        DirectJsonParser --> PayloadValidator["PayloadValidator"]
        A2uiPartConverter --> PayloadValidator
        CatalogProvider["CatalogProvider"] -- "Provides_Catalog" --> PayloadValidator
        SendA2uiToClientToolset["SendA2uiToClientToolset"] -- "Wraps" --> A2uiPartConverter
    end

    subgraph "CoreSDKSpace[a2ui_core - Code Entity Space]"
        PayloadValidator --> Catalog["Catalog"]
        Catalog -- "validation_schema" --> SchemaValidator["SchemaValidator"]
        SchemaValidator --> JsonschemaValidator["jsonschema.Validator"]
    end

    subgraph "A2AProtocolSpace[A2A Protocol Space]"
        PayloadValidator --> AgentToRendererMessage["AgentToRendererMessage"]
    end
```
Sources: [python/a2ui_agent/CHANGELOG.md:76-82](), [python/a2ui_core/src/a2ui/core/validation/payload_validator.py:30-31](), [python/a2ui_core/src/a2ui/core/catalog/catalog.py:36-43](), [python/a2ui_core/src/a2ui/core/validation/schema_validator.py:38-40](), [python/a2ui_adk/src/a2ui/adk/send_a2ui_to_client_toolset.py:42-45]()

## Schema Management & Validation

The `a2ui-core` package provides the fundamental validation logic used to ensure that agent-generated JSON conforms to both the protocol envelope and the specific component catalog [python/a2ui_agent/agent_development.md:11-23]().

### Key Classes
*   **`PayloadValidator`**: The primary entry point for validation. It validates the protocol envelope (`createSurface`, `updateComponents`) and performs deep layout integrity checks [python/a2ui_core/src/a2ui/core/validation/payload_validator.py:30-31](). It uses `jsonschema` for schema validation and checks UAX #31 identifiers [python/a2ui_core/src/a2ui/core/validation/payload_validator.py:21-34]().
*   **`Catalog`**: Represents an A2UI catalog, managing components, functions, and themes. It handles loading from JSON, resolving references, and generating validation schemas [python/a2ui_core/src/a2ui/core/catalog/catalog.py:30-31]().
*   **`SchemaValidator`**: Compiles and caches JSON schemas for efficient validation [python/a2ui_core/src/a2ui/core/validation/schema_validator.py:38-40]().
*   **`ValidationConfig`**: Configures validation behavior, such as allowing orphan components or dangling references [python/a2ui_core/src/a2ui/core/validation/payload_validator.py:41-53]().
*   **`RpcHandler`**: Manages RPC calls between agent and renderer, including security boundaries and timeouts [python/a2ui_core/src/a2ui/core/rpc/rpc_handler.py:30-31]().

### Basic Catalog Implementation
The `BasicCatalog` provider implements the standard A2UI component set. It includes definitions for common UI elements and provides function APIs for client-side logic execution [python/a2ui_core/src/a2ui/core/basic_catalog/v0_9/__init__.py:30-31](). The basic catalogs (`v0_8`, `v0_9`, `v1_0`) rebuild published catalog documents from their generated models [python/a2ui_core/CHANGELOG.md:79-82]().

Sources: [python/a2ui_core/src/a2ui/core/validation/payload_validator.py:30-31](), [python/a2ui_core/src/a2ui/core/catalog/catalog.py:30-31](), [python/a2ui_core/src/a2ui/core/validation/schema_validator.py:38-40](), [python/a2ui_core/src/a2ui/core/rpc/rpc_handler.py:30-31](), [python/a2ui_core/src/a2ui/core/basic_catalog/v0_9/__init__.py:30-31](), [python/a2ui_core/CHANGELOG.md:79-82]()

## Parsing and Healing

Agents often stream partial JSON or include UI definitions within conversational text. The SDK provides utilities to extract and repair this data [python/a2ui_agent/README.md:56-70]().

### Inference Formats and Streaming
The `a2ui-agent` package provides various inference formats and parsers [python/a2ui_agent/README.md:65-70]().
*   **`InferenceFormat`**: An abstract base class defining the interface for different inference formats, including `supports_streaming` to indicate if its parser implements streaming chunks [python/a2ui_agent/CHANGELOG.md:67-68]().
*   **`DirectJsonFormat`**: Handles direct JSON payloads. Its parser (`DirectJsonParser`) can stream v0.8, v0.9, and v1.0 messages, emitting messages as they arrive and validating blocks when they close [python/a2ui_agent/CHANGELOG.md:51-62](), [python/a2ui_agent/src/a2ui/inference_formats/direct_json/parser.py:58-83]().
*   **`ExpressFormat`**: Supports the compact Express DSL notation [python/a2ui_agent/README.md:101-105]().
*   **`Parser` (Unified Interface)**: Replaces older streaming parsers and provides a unified interface for parsing responses, including `ResponsePart`, `TextPart`, `A2uiPart`, `RawResponsePart`, and `RawA2uiPart` [python/a2ui_agent/README.md:58-64]().

Sources: [python/a2ui_agent/CHANGELOG.md:25-68](), [python/a2ui_agent/README.md:56-70](), [python/a2ui_agent/src/a2ui/inference_formats/direct_json/parser.py:58-83]()

## Pydantic Schema Codegen

The A2UI Python SDK leverages Pydantic for defining its internal data models, which are then used for validation and serialization [python/a2ui_core/tests/test_codegen_pydantic.py:24-37]().

### Codegen Process
The `a2ui-generate-pydantic-models` skill script (`codegen_pydantic.py`) generates Pydantic models from JSON Schema definitions [python/a2ui_core/tests/test_codegen_pydantic.py:27-37]().
*   It takes JSON Schema files (`common_types.json`, `agent_to_renderer.json`) as input.
*   It maps JSON Schema types to Python types, handling `$ref`s, `oneOf`, `allOf`, and basic types [python/a2ui_core/tests/test_codegen_pydantic.py:65-148]().
*   It compiles properties into Pydantic `Field` definitions, handling required/optional fields, defaults, and `alias` for camelCase to snake_case conversion [python/a2ui_core/tests/test_codegen_pydantic.py:151-195]().
*   The generated models represent protocol messages and catalog definitions across the core package [python/a2ui_core/src/a2ui/core/schema/v1_0/common_types.py:83-164]().

Sources: [python/a2ui_core/tests/test_codegen_pydantic.py:24-195](), [python/a2ui_core/src/a2ui/core/schema/v1_0/common_types.py:83-164]()

## A2A & ADK Integration

The `a2ui-a2a` and `a2ui-adk` packages provide utilities for integrating A2UI with the Agent-to-Agent (A2A) protocol and the Google Agent Development Kit (ADK) [python/a2ui_adk/README.md:1-18]().

### `a2ui-a2a` Package
*   **`A2uiPart`**: Defines the data structure for wrapping A2UI payloads into A2A-compliant parts [python/a2ui_a2a/src/a2ui/a2a/parts.py]().

### `a2ui-adk` Package
*   **`A2uiPartConverter`**: Handles conversion between ADK tool call events and A2UI protocol messages [python/a2ui_adk/README.md:50-54]().
*   **`SendA2uiToClientToolset`**: A pre-built toolset for ADK agents that provides `send_a2ui_json_to_client` for pushing UI updates to the frontend [python/a2ui_adk/README.md:24-32]().
*   **`A2uiInstruction`**: An instruction provider appending A2UI prompt snippets to agent prompts without conflicting with ADK session state template braces [python/a2ui_adk/README.md:33-42]().
*   **`A2uiProcessorStore`**: Maintains session-scoped `A2uiRequestProcessor` instances in memory [python/a2ui_adk/README.md:43-46]().

### Data Flow & Code Entity Space Diagram

This sequence diagram links the natural language tool invocation to the underlying code entities during validation and part conversion.

```mermaid
sequenceDiagram
    participant LLM as "LLM [Natural Language Space]"
    participant Tool as "SendA2uiToClientToolset [a2ui_adk]"
    participant ADK as "A2uiPartConverter [a2ui_adk]"
    participant Core as "PayloadValidator [a2ui_core]"
    participant Catalog as "Catalog [a2ui_core]"
    participant Client as "A2UI Client [Renderer]"

    LLM->>Tool: Call send_a2ui_to_client_toolset(a2ui_payload)
    Tool->>ADK: convert_to_a2ui_part(a2ui_payload)
    ADK->>Core: PayloadValidator.validate(payload)
    Core->>Catalog: SchemaValidator.validate()
    Catalog-->>Core: Validation Result
    Core-->>ADK: Validated Message
    ADK->>Client: Stream A2uiPart (application/a2ui+json)
```
Sources: [python/a2ui_adk/src/a2ui/adk/send_a2ui_to_client_toolset.py:42-45](), [python/a2ui_adk/README.md:24-54](), [python/a2ui_core/src/a2ui/core/validation/payload_validator.py:30-31](), [python/a2ui_core/src/a2ui/core/catalog/catalog.py:36-43]()

## Conformance Testing

The Python SDKs are tested against a language-agnostic conformance suite defined in YAML files under `conformance/` [python/a2ui_adk/README.md:74-75]().

### Conformance Structure
*   **`conformance_schema.json`**: Defines the schema for A2UI conformance test suites [conformance/conformance_schema.json:1-5]().
*   **`core/catalog.yaml`**: Covers `Catalog` APIs (`from_json`, `to_json`, `round_trip`) [conformance/core/catalog.yaml:18-39]().
*   **`core/validator_v0_8.yaml`, `validator_v0_9.yaml`, `validator_v1_0.yaml`**: Contain test cases for schema and structural validation [conformance/README.md:15-16]().
*   **`test_conformance.py`**: Executes YAML conformance cases and asserts expected outcomes [python/a2ui_core/tests/test_conformance.py:174-196]().

Sources: [conformance/conformance_schema.json:1-5](), [conformance/core/catalog.yaml:18-39](), [conformance/README.md:15-16](), [python/a2ui_core/tests/test_conformance.py:174-196]()

## Summary Table of SDK Components

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Core Catalog** | `a2ui.core.catalog.Catalog` | Manages component, function, and theme definitions. |
| **Payload Validator** | `a2ui.core.validation.PayloadValidator` | Validates A2UI messages against protocol and catalog schemas. |
| **RPC Handler** | `a2ui.core.rpc.RpcHandler` | Coordinates `callAgentFunction` and `callRendererFunction`. |
| **Pydantic Codegen** | `codegen_pydantic.py` | Generates Pydantic models from JSON Schema definitions. |
| **Inference Formats** | `DirectJsonFormat`, `ExpressFormat` | Formats and parses LLM outputs into A2UI payloads. |
| **A2A Utilities** | `a2ui.a2a.A2uiPart` | Structures A2UI payloads for A2A transport. |
| **ADK Converters** | `A2uiPartConverter`, `SendA2uiToClientToolset` | Integrates with Google ADK for sending A2UI messages. |

Sources: [python/a2ui_core/src/a2ui/core/catalog/catalog.py:30-31](), [python/a2ui_core/src/a2ui/core/validation/payload_validator.py:30-31](), [python/a2ui_core/src/a2ui/core/rpc/rpc_handler.py:30-31](), [python/a2ui_core/tests/test_codegen_pydantic.py:36-37](), [python/a2ui_agent/CHANGELOG.md:25-82](), [python/a2ui_adk/README.md:24-54]()

---

# Page: Dart SDKs (a2ui_core, a2ui_agent, a2ui_cli)

# Dart SDKs (a2ui_core, a2ui_agent, a2ui_cli)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-cli-binaries.yml](.github/workflows/release-cli-binaries.yml)
- [blueprints/modules/a2ui_agent.blueprint.md](blueprints/modules/a2ui_agent.blueprint.md)
- [conformance/agent/direct_json/response_streaming.yaml](conformance/agent/direct_json/response_streaming.yaml)
- [dart/a2ui_agent/CHANGELOG.md](dart/a2ui_agent/CHANGELOG.md)
- [dart/a2ui_agent/README.md](dart/a2ui_agent/README.md)
- [dart/a2ui_agent/lib/a2ui_agent.dart](dart/a2ui_agent/lib/a2ui_agent.dart)
- [dart/a2ui_agent/lib/src/inference_format.dart](dart/a2ui_agent/lib/src/inference_format.dart)
- [dart/a2ui_agent/lib/src/inference_formats/direct_json/format.dart](dart/a2ui_agent/lib/src/inference_formats/direct_json/format.dart)
- [dart/a2ui_agent/lib/src/inference_formats/direct_json/json_reader.dart](dart/a2ui_agent/lib/src/inference_formats/direct_json/json_reader.dart)
- [dart/a2ui_agent/lib/src/inference_formats/direct_json/parser.dart](dart/a2ui_agent/lib/src/inference_formats/direct_json/parser.dart)
- [dart/a2ui_agent/lib/src/inference_formats/direct_json/prompt_generator.dart](dart/a2ui_agent/lib/src/inference_formats/direct_json/prompt_generator.dart)
- [dart/a2ui_agent/lib/src/inference_formats/direct_json/response_stream.dart](dart/a2ui_agent/lib/src/inference_formats/direct_json/response_stream.dart)
- [dart/a2ui_agent/lib/src/inference_formats/express/compiler.dart](dart/a2ui_agent/lib/src/inference_formats/express/compiler.dart)
- [dart/a2ui_agent/lib/src/inference_formats/express/decompiler.dart](dart/a2ui_agent/lib/src/inference_formats/express/decompiler.dart)
- [dart/a2ui_agent/lib/src/inference_formats/express/format.dart](dart/a2ui_agent/lib/src/inference_formats/express/format.dart)
- [dart/a2ui_agent/lib/src/inference_formats/express/parser.dart](dart/a2ui_agent/lib/src/inference_formats/express/parser.dart)
- [dart/a2ui_agent/lib/src/inference_formats/express/prompt_generator.dart](dart/a2ui_agent/lib/src/inference_formats/express/prompt_generator.dart)
- [dart/a2ui_agent/lib/src/inference_formats/express/schema_helper.dart](dart/a2ui_agent/lib/src/inference_formats/express/schema_helper.dart)
- [dart/a2ui_agent/lib/src/processor/generator.dart](dart/a2ui_agent/lib/src/processor/generator.dart)
- [dart/a2ui_agent/lib/src/processor/processor.dart](dart/a2ui_agent/lib/src/processor/processor.dart)
- [dart/a2ui_agent/lib/src/utils/catalog_resolver.dart](dart/a2ui_agent/lib/src/utils/catalog_resolver.dart)
- [dart/a2ui_agent/lib/src/utils/renderer_state.dart](dart/a2ui_agent/lib/src/utils/renderer_state.dart)
- [dart/a2ui_agent/lib/src/utils/validation.dart](dart/a2ui_agent/lib/src/utils/validation.dart)
- [dart/a2ui_agent/pubspec.yaml](dart/a2ui_agent/pubspec.yaml)
- [dart/a2ui_agent/test/conformance/direct_json_conformance_test.dart](dart/a2ui_agent/test/conformance/direct_json_conformance_test.dart)
- [dart/a2ui_agent/test/conformance/express_conformance_test.dart](dart/a2ui_agent/test/conformance/express_conformance_test.dart)
- [dart/a2ui_agent/test/conformance/suites.dart](dart/a2ui_agent/test/conformance/suites.dart)
- [dart/a2ui_agent/test/direct_json_test.dart](dart/a2ui_agent/test/direct_json_test.dart)
- [dart/a2ui_agent/test/express_decompiler_test.dart](dart/a2ui_agent/test/express_decompiler_test.dart)
- [dart/a2ui_agent/test/express_test.dart](dart/a2ui_agent/test/express_test.dart)
- [dart/a2ui_agent/test/generator_test.dart](dart/a2ui_agent/test/generator_test.dart)
- [dart/a2ui_agent/test/renderer_state_test.dart](dart/a2ui_agent/test/renderer_state_test.dart)
- [dart/a2ui_agent/test/renderer_state_timing_test.dart](dart/a2ui_agent/test/renderer_state_timing_test.dart)
- [dart/a2ui_agent/test/validation_test.dart](dart/a2ui_agent/test/validation_test.dart)
- [dart/a2ui_cli/CHANGELOG.md](dart/a2ui_cli/CHANGELOG.md)
- [dart/a2ui_cli/lib/src/cli.dart](dart/a2ui_cli/lib/src/cli.dart)
- [dart/a2ui_cli/pubspec.yaml](dart/a2ui_cli/pubspec.yaml)
- [dart/a2ui_cli/test/cli_test.dart](dart/a2ui_cli/test/cli_test.dart)
- [dart/a2ui_cli/tool/compile.dart](dart/a2ui_cli/tool/compile.dart)
- [dart/a2ui_core/lib/src/basic_catalog/basic_catalog.dart](dart/a2ui_core/lib/src/basic_catalog/basic_catalog.dart)
- [dart/a2ui_core/lib/src/basic_catalog/function_support.dart](dart/a2ui_core/lib/src/basic_catalog/function_support.dart)
- [dart/a2ui_core/lib/src/basic_catalog/v0_9/functions.dart](dart/a2ui_core/lib/src/basic_catalog/v0_9/functions.dart)
- [dart/a2ui_core/lib/src/basic_catalog/v1_0/functions.dart](dart/a2ui_core/lib/src/basic_catalog/v1_0/functions.dart)
- [dart/a2ui_core/pubspec.yaml](dart/a2ui_core/pubspec.yaml)
- [dart/a2ui_core/test/basic_catalog_test.dart](dart/a2ui_core/test/basic_catalog_test.dart)
- [dart/a2ui_core/test/conformance/functions_conformance_test.dart](dart/a2ui_core/test/conformance/functions_conformance_test.dart)
- [dart/a2ui_flutter/pubspec.yaml](dart/a2ui_flutter/pubspec.yaml)
- [lychee.toml](lychee.toml)
- [python/a2ui_agent/tests/conformance/test_conformance.py](python/a2ui_agent/tests/conformance/test_conformance.py)

</details>



The Dart SDK cluster provides production-ready libraries and tools for building, validating, and processing A2UI protocol messages on both the client (renderer) and agent sides.

- `a2ui_core` (`dart/a2ui_core/`): The core runtime library handling protocol parsing, multi-version adapters, surface state modeling, reactive data binding via `preact_signals`, node resolution, and payload validation.
- `a2ui_agent` (`dart/a2ui_agent/`): The agent-side SDK responsible for catalog management, capability negotiation, prompt generation, response parsing, and payload pre-validation.
- `a2ui_cli` (`dart/a2ui_cli/`): The command-line catalog analyzer and typesafe component generator tool.

---

## 1. Core Runtime Architecture (`a2ui_core`)

The `a2ui_core` package acts as the protocol anchor for Dart renderers and headless agent evaluation. Its central component is `MessageProcessor`, which ingests agent-to-renderer message payloads (`createSurface`, `updateComponents`, `updateDataModel`, `deleteSurface`), routes them through protocol version adapters, and updates the local state model [dart/a2ui_core/pubspec.yaml:15-20].

```mermaid
graph TD
    RawPayload["Raw JSON Payload"] --> MessageProcessor["MessageProcessor<T>"]
    MessageProcessor --> AdapterRegistry["VersionAdapterRegistry"]
    AdapterRegistry -->|v0.9/v1.0| VersionAdapter["VersionAdapter"]
    VersionAdapter --> InternalOp["List<InternalOperation>"]
    InternalOp --> SurfaceGroup["SurfaceGroupModel"]
    SurfaceGroup --> SurfaceModel["SurfaceModel"]
    SurfaceModel --> DataModel["DataModel"]

    style RawPayload fill:#fff,stroke:#000,stroke-width:1px
    style MessageProcessor fill:#fff,stroke:#000,stroke-width:1px
    style AdapterRegistry fill:#fff,stroke:#000,stroke-width:1px
    style VersionAdapter fill:#fff,stroke:#000,stroke-width:1px
    style InternalOp fill:#fff,stroke:#000,stroke-width:1px
    style SurfaceGroup fill:#fff,stroke:#000,stroke-width:1px
    style SurfaceModel fill:#fff,stroke:#000,stroke-width:1px
    style DataModel fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [dart/a2ui_core/pubspec.yaml:15-20], [dart/a2ui_core/lib/src/basic_catalog/basic_catalog.dart:1-25]

---

## 2. Node Resolution, Data Binding & Expressions

Once component payloads are processed, `NodeResolver` transforms the flat component map of a surface into a live reactive tree of `ComponentNode` instances [dart/a2ui_core/pubspec.yaml:15-20].

- **Data Context**: `DataContext` manages JSON Pointer resolution (`/path/to/value`), signals, subscriptions, and dynamic value evaluation (`resolveDynamicValue`) [dart/a2ui_core/pubspec.yaml:27-34].
- **Generic Binder**: Automatically binds universal envelope properties like accessibility labels and weights to every component node [dart/a2ui_core/pubspec.yaml:27-34].
- **Template Expansion**: Template `ChildList` items evaluate list indexes dynamically using system functions like `@index` [dart/a2ui_core/pubspec.yaml:27-34].

Sources: [dart/a2ui_core/pubspec.yaml:15-34]

---

## 3. Payload Validation & Component Graph Integrity

Validation in `a2ui_core` is split between component-level schema checks and surface-level graph checks (`PayloadValidator` and `MessageProcessor`) [dart/a2ui_core/pubspec.yaml:27-34].

- **ValidationConfig**: Controls strictness via configuration flags. Strict mode enforces single-root constraints, non-dangling references, and complete reachability [dart/a2ui_core/pubspec.yaml:27-34].
- **Integrity Checks**: Cyclic component references and self-references throw `A2uiIntegrityError`, while traversal depth limits trigger `A2uiRecursionError` [dart/a2ui_core/pubspec.yaml:27-34].
- **Conformance Test Suite**: The SDK executes shared YAML conformance suites directly against `MessageProcessor.processMessages` and validation targets [dart/a2ui_core/pubspec.yaml:35-40].

```mermaid
graph TD
    Message["Incoming Message Batch"] --> CheckSchema["PayloadValidator Schema Check"]
    CheckSchema -->|Valid| CheckGraph["Component Graph Integrity Check"]
    CheckGraph -->|Strict Mode| CheckReachability["Root & Reachability Verification"]
    CheckReachability -->|Pass| Commit["Commit to SurfaceModel"]
    CheckSchema -->|Invalid| ThrowValidationError["Throw A2uiValidationError"]
    CheckGraph -->|Cycle Detected| ThrowIntegrityError["Throw A2uiIntegrityError"]

    style Message fill:#fff,stroke:#000,stroke-width:1px
    style CheckSchema fill:#fff,stroke:#000,stroke-width:1px
    style CheckGraph fill:#fff,stroke:#000,stroke-width:1px
    style CheckReachability fill:#fff,stroke:#000,stroke-width:1px
    style Commit fill:#fff,stroke:#000,stroke-width:1px
    style ThrowValidationError fill:#fff,stroke:#000,stroke-width:1px
    style ThrowIntegrityError fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [dart/a2ui_core/pubspec.yaml:27-40]

---

## 4. Agent SDK (`a2ui_agent`) Architecture

The `a2ui_agent` package provides abstractions for agent-side UI generation, capability negotiation, and response parsing.

```mermaid
graph TD
    AgentApp["Agent Application"] --> Generator["A2uiGenerator"]
    Generator --> CatalogConfig["CatalogConfig / FileSystemCatalogProvider"]
    Generator --> RequestProcessor["A2uiRequestProcessor"]
    RequestProcessor --> InferenceFormat["InferenceFormat / DirectJsonFormat / ExpressFormat"]
    InferenceFormat --> PromptGen["PromptGenerator"]
    InferenceFormat --> Parser["Parser / Stream Parser"]
    RequestProcessor --> CoreValidation["MessageProcessor.forAgent / PayloadValidator"]

    style AgentApp fill:#fff,stroke:#000,stroke-width:1px
    style Generator fill:#fff,stroke:#000,stroke-width:1px
    style CatalogConfig fill:#fff,stroke:#000,stroke-width:1px
    style RequestProcessor fill:#fff,stroke:#000,stroke-width:1px
    style InferenceFormat fill:#fff,stroke:#000,stroke-width:1px
    style PromptGen fill:#fff,stroke:#000,stroke-width:1px
    style Parser fill:#fff,stroke:#000,stroke-width:1px
    style CoreValidation fill:#fff,stroke:#000,stroke-width:1px
```

- **A2uiGenerator**: Manages registered `CatalogConfig` definitions and generates pre-negotiated `A2uiRequestProcessor` instances matching renderer capability signatures [blueprints/modules/a2ui_agent.blueprint.md:52-55].
- **Catalog Providers**: Load raw catalog documents and map them to canonical `Catalog` models [dart/a2ui_agent/CHANGELOG.md:1-25].
- **Agent Validation**: Agents instantiate message processing validators to pre-validate outbound payloads under strict validation rules before transmitting them to clients [dart/a2ui_agent/CHANGELOG.md:1-25].

Sources: [blueprints/modules/a2ui_agent.blueprint.md:24-55], [dart/a2ui_agent/CHANGELOG.md:1-25]

---

## 5. Inference Formats & Parsers

`a2ui_agent` implements multiple token-efficient inference strategies through the `InferenceFormat` interface [blueprints/modules/a2ui_agent.blueprint.md:46-49]:

- **Direct JSON Format**: Self-contained schema embedding and structural parsing via `DirectJsonFormat`, supporting chunk-level healing and buffering [dart/a2ui_agent/CHANGELOG.md:1-48].
- **Express DSL**: ANTLR4-generated lexers and parsers parse compressed template expressions. The package includes `ExpressCompiler` and `ExpressDecompiler` for translating between Express syntax and canonical JSON protocol payloads [dart/a2ui_agent/lib/src/inference_formats/express/compiler.dart:149-181, dart/a2ui_agent/CHANGELOG.md:1-38].

Sources: [blueprints/modules/a2ui_agent.blueprint.md:46-49], [dart/a2ui_agent/CHANGELOG.md:1-48], [dart/a2ui_agent/lib/src/inference_formats/express/compiler.dart:149-181]

---

## 6. Catalog Analyzer & Codegen Tool (`a2ui_cli`)

The `a2ui_cli` package provides command-line utility workflows for inspecting, verifying, and analyzing modular JSON catalog definitions and generating typesafe client component builders across protocol versions 0.9, 0.9.1, and 1.0 [dart/a2ui_cli/CHANGELOG.md:3-7, dart/a2ui_cli/lib/src/cli.dart:31-64].

- **Codegen Command**: Supports the `codegen` command for translating catalog schemas into client-side component builder classes [dart/a2ui_cli/CHANGELOG.md:5-7].
- **Version Checks**: Validates catalog specification versions and enforces strict compliance with protocol requirements [dart/a2ui_cli/test/cli_test.dart:114-192].

Sources: [dart/a2ui_cli/CHANGELOG.md:1-10], [dart/a2ui_cli/lib/src/cli.dart:31-64], [dart/a2ui_cli/test/cli_test.dart:114-192]

---

# Page: TypeScript Agent SDK & Catalog Packages

# TypeScript Agent SDK & Catalog Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blueprints/codebases/typescript/agents/a2ui_agent/codebase.blueprint.md](blueprints/codebases/typescript/agents/a2ui_agent/codebase.blueprint.md)
- [catalogs/mcp/v1/catalog.json](catalogs/mcp/v1/catalog.json)
- [samples/agent/node/restaurant_finder/src/examples.ts](samples/agent/node/restaurant_finder/src/examples.ts)
- [samples/agent/node/restaurant_finder/tests/examples.test.ts](samples/agent/node/restaurant_finder/tests/examples.test.ts)
- [typescript/agents/a2ui_agent/KNOWN_GAPS.md](typescript/agents/a2ui_agent/KNOWN_GAPS.md)
- [typescript/agents/a2ui_agent/README.md](typescript/agents/a2ui_agent/README.md)
- [typescript/agents/a2ui_agent/src/index.ts](typescript/agents/a2ui_agent/src/index.ts)
- [typescript/agents/a2ui_agent/src/inference-format.ts](typescript/agents/a2ui_agent/src/inference-format.ts)
- [typescript/agents/a2ui_agent/src/inference-formats/direct-json/format.ts](typescript/agents/a2ui_agent/src/inference-formats/direct-json/format.ts)
- [typescript/agents/a2ui_agent/src/inference-formats/direct-json/parser.ts](typescript/agents/a2ui_agent/src/inference-formats/direct-json/parser.ts)
- [typescript/agents/a2ui_agent/src/inference-formats/direct-json/prompt-generator.ts](typescript/agents/a2ui_agent/src/inference-formats/direct-json/prompt-generator.ts)
- [typescript/agents/a2ui_agent/src/inference-formats/direct-json/response-stream.ts](typescript/agents/a2ui_agent/src/inference-formats/direct-json/response-stream.ts)
- [typescript/agents/a2ui_agent/src/inference-formats/express/format.ts](typescript/agents/a2ui_agent/src/inference-formats/express/format.ts)
- [typescript/agents/a2ui_agent/src/inference-formats/express/prompt-generator.ts](typescript/agents/a2ui_agent/src/inference-formats/express/prompt-generator.ts)
- [typescript/agents/a2ui_agent/src/internal/web-core.ts](typescript/agents/a2ui_agent/src/internal/web-core.ts)
- [typescript/agents/a2ui_agent/src/parser/parser.ts](typescript/agents/a2ui_agent/src/parser/parser.ts)
- [typescript/agents/a2ui_agent/src/processor/processor.ts](typescript/agents/a2ui_agent/src/processor/processor.ts)
- [typescript/agents/a2ui_agent/src/skill/generator.ts](typescript/agents/a2ui_agent/src/skill/generator.ts)
- [typescript/agents/a2ui_agent/src/skill/index.ts](typescript/agents/a2ui_agent/src/skill/index.ts)
- [typescript/agents/a2ui_agent/src/skill/skill.ts](typescript/agents/a2ui_agent/src/skill/skill.ts)
- [typescript/agents/a2ui_agent/src/utils/catalog-checks.ts](typescript/agents/a2ui_agent/src/utils/catalog-checks.ts)
- [typescript/agents/a2ui_agent/src/utils/renderer-state.ts](typescript/agents/a2ui_agent/src/utils/renderer-state.ts)
- [typescript/agents/a2ui_agent/src/utils/validation.ts](typescript/agents/a2ui_agent/src/utils/validation.ts)
- [typescript/agents/a2ui_agent/tests/conformance/conformance.test.ts](typescript/agents/a2ui_agent/tests/conformance/conformance.test.ts)
- [typescript/agents/a2ui_agent/tests/conformance/express-conformance.test.ts](typescript/agents/a2ui_agent/tests/conformance/express-conformance.test.ts)
- [typescript/agents/a2ui_agent/tests/conformance/loader.ts](typescript/agents/a2ui_agent/tests/conformance/loader.ts)
- [typescript/agents/a2ui_agent/tests/conformance/multi-catalog-conformance.test.ts](typescript/agents/a2ui_agent/tests/conformance/multi-catalog-conformance.test.ts)
- [typescript/agents/a2ui_agent/tests/unit/index.test.ts](typescript/agents/a2ui_agent/tests/unit/index.test.ts)
- [typescript/agents/a2ui_agent/tests/unit/inference-formats/direct-json/parser.test.ts](typescript/agents/a2ui_agent/tests/unit/inference-formats/direct-json/parser.test.ts)
- [typescript/agents/a2ui_agent/tests/unit/inference-formats/express/format.test.ts](typescript/agents/a2ui_agent/tests/unit/inference-formats/express/format.test.ts)
- [typescript/agents/a2ui_agent/tests/unit/inference-formats/express/parser.test.ts](typescript/agents/a2ui_agent/tests/unit/inference-formats/express/parser.test.ts)
- [typescript/agents/a2ui_agent/tests/unit/processor/generator.test.ts](typescript/agents/a2ui_agent/tests/unit/processor/generator.test.ts)
- [typescript/agents/a2ui_agent/tests/unit/processor/processor.test.ts](typescript/agents/a2ui_agent/tests/unit/processor/processor.test.ts)
- [typescript/agents/a2ui_agent/tests/unit/skill/skill-generator.test.ts](typescript/agents/a2ui_agent/tests/unit/skill/skill-generator.test.ts)
- [typescript/agents/a2ui_agent/tests/unit/utils/renderer-state.test.ts](typescript/agents/a2ui_agent/tests/unit/utils/renderer-state.test.ts)
- [typescript/catalogs/mcp/.gitignore](typescript/catalogs/mcp/.gitignore)
- [typescript/catalogs/mcp/CHANGELOG.md](typescript/catalogs/mcp/CHANGELOG.md)
- [typescript/catalogs/mcp/README.md](typescript/catalogs/mcp/README.md)
- [typescript/catalogs/mcp/package.json](typescript/catalogs/mcp/package.json)
- [typescript/catalogs/mcp/src/catalog.ts](typescript/catalogs/mcp/src/catalog.ts)
- [typescript/catalogs/mcp/src/components/mcp_app.test.ts](typescript/catalogs/mcp/src/components/mcp_app.test.ts)
- [typescript/catalogs/mcp/src/components/mcp_app.ts](typescript/catalogs/mcp/src/components/mcp_app.ts)
- [typescript/catalogs/mcp/src/components/mcp_app_bridge.test.ts](typescript/catalogs/mcp/src/components/mcp_app_bridge.test.ts)
- [typescript/catalogs/mcp/src/components/mcp_app_bridge.ts](typescript/catalogs/mcp/src/components/mcp_app_bridge.ts)
- [typescript/catalogs/mcp/src/components/payload_validation.test.ts](typescript/catalogs/mcp/src/components/payload_validation.test.ts)
- [typescript/catalogs/mcp/src/components/payload_validation.ts](typescript/catalogs/mcp/src/components/payload_validation.ts)
- [typescript/catalogs/mcp/src/dynamic-values.ts](typescript/catalogs/mcp/src/dynamic-values.ts)
- [typescript/catalogs/mcp/src/functions/callMcpTool.test.ts](typescript/catalogs/mcp/src/functions/callMcpTool.test.ts)
- [typescript/catalogs/mcp/src/functions/callMcpTool.ts](typescript/catalogs/mcp/src/functions/callMcpTool.ts)
- [typescript/catalogs/mcp/src/index.ts](typescript/catalogs/mcp/src/index.ts)
- [typescript/catalogs/mcp/src/mcp_catalog_config.ts](typescript/catalogs/mcp/src/mcp_catalog_config.ts)
- [typescript/catalogs/mcp/src/testing/frame_test_support.ts](typescript/catalogs/mcp/src/testing/frame_test_support.ts)
- [typescript/scripts/upload_manifest.test.mjs](typescript/scripts/upload_manifest.test.mjs)

</details>



## Purpose and Scope
This page details the implementation of TypeScript-based agent tooling and catalog bindings within the A2UI monorepo. Specifically, it covers the TypeScript Agent SDK (`typescript/agents/a2ui_agent`), shared catalog packages and Model Context Protocol (MCP) bindings (`typescript/catalogs/mcp`), dynamic schema loading via `@a2ui/web_core`, and monorepo publishing infrastructure (`typescript/scripts`).

Sources: [`typescript/agents/a2ui_agent/src/index.ts:1-164](), [`typescript/catalogs/mcp/README.md:1-67](), [`typescript/scripts/upload_manifest.test.mjs:109-128]()

---

## TypeScript Agent SDK (`@a2ui/agent`)

The `@a2ui/agent` package (`@a2ui/agent`) provides foundational TypeScript libraries for generating, parsing, validating, and streaming protocol v0.9 and v1.0 A2UI payloads on the agent side [blueprints/codebases/typescript/agents/a2ui_agent/codebase.blueprint.md:1-19](). It abstracts inference formats, catalog resolution, and runtime state management.

### Key Architectural Layers
* **Parser and Lexer Layer**: Defines core extraction contracts (`Parser`, `BlockLexer`, `ResponsePart`, `RawResponsePart`, `TextRun`) to tokenize streaming LLM responses containing Direct JSON (`<a2ui-json>`) or Express syntax blocks [blueprints/codebases/typescript/agents/a2ui_agent/codebase.blueprint.md:20-25]().
* **Prompt & Skill Generation**: `PromptGenerator` renders model instructions and catalog schemas. `SkillGenerator` and `SkillSet` assemble modular or monolithic `SKILL.md` definitions [blueprints/codebases/typescript/agents/a2ui_agent/codebase.blueprint.md:21-23]().
* **Catalog Layer**: Manages `CatalogProvider` (file system or in-memory), pruning transformers (`ComponentPruningTransformer`, `FunctionPruningTransformer`), and `resolveCatalogs` for capability matching [blueprints/codebases/typescript/agents/a2ui_agent/codebase.blueprint.md:23]().
* **Renderer State & Validation**: `RendererState` wraps a web core `MessageProcessor` to maintain an agent-side mirror of renderer surfaces, running transactions and validating payloads incrementally [blueprints/codebases/typescript/agents/a2ui_agent/codebase.blueprint.md:26-27](), [typescript/agents/a2ui_agent/src/utils/renderer-state.ts:75-114]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL["LLMTextStream"]
    end
    subgraph "CodeEntitySpace"
        BlockLexer["BlockLexer"]
        Parser["DirectJsonParser / ExpressParser"]
        Stream["DirectJsonResponseStream"]
        State["RendererState"]
        Validator["MessageProcessor & PayloadValidator"]
    end
    NL -->|"Raw Text Chunks"| BlockLexer
    BlockLexer -->|"Raw Response Parts"| Parser
    Parser -->|"Open Stream"| Stream
    Parser -->|"Compile Messages"| State
    State -->|"Check Topology & Validate"| Validator
```
*Figure 1: Pipeline mapping natural language LLM outputs through parsing, streaming headers, and renderer state validation within the TypeScript Agent SDK.*

Sources: [blueprints/codebases/typescript/agents/a2ui_agent/codebase.blueprint.md:18-29](), [typescript/agents/a2ui_agent/src/index.ts:44-105]()

---

## Shared Catalog Packages & MCP Bindings (`typescript/catalogs`)

The `typescript/catalogs` directory contains specialized catalog packages. The primary production implementation is `@a2ui/catalog-mcp`, which bridges A2UI surfaces directly to Model Context Protocol (MCP) servers and renders MCP Apps [typescript/catalogs/mcp/README.md:1-6]().

### MCP Catalog Implementation (`@a2ui/catalog-mcp`)
The MCP catalog (`@a2ui/catalog-mcp`) defines `callMcpTool` and components like `McpApp` (`A2uiMcpApp`), allowing agents to emit declarative payloads whose controls interact directly with MCP tool backends [typescript/catalogs/mcp/CHANGELOG.md:1-6](), [typescript/catalogs/mcp/README.md:1-16]().

#### Configuration and Tool Execution
Hosts configure the catalog once using `configureMcpCatalog`, supplying the `getMcpClientForTool(toolName)` hook [typescript/catalogs/mcp/CHANGELOG.md:1-6](), [typescript/catalogs/mcp/README.md:11-15]():

```typescript
import {basicCatalog, MessageProcessor} from '@a2ui/web_core/v1_0';
import {configureMcpCatalog, mcpCatalog} from '@a2ui/catalog-mcp';

const processor = new MessageProcessor([basicCatalog, mcpCatalog], async action => {
  console.log('A2UI action triggered:', action);
});

configureMcpCatalog({
  getMcpClientForTool: toolName => client,
  processor,
});
```

### v1.0 `McpApp` Component Schema
The `McpApp` component renders an MCP App in a sandboxed double-iframe, binding host data through `data.paths` and dispatching allowed tool calls as A2UI actions [typescript/catalogs/mcp/CHANGELOG.md:1-6](), [typescript/catalogs/mcp/README.md:11-15]():

| Property | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `htmlContent` | `DynamicString` | Yes | App HTML content rendered via `srcdoc` [catalogs/mcp/v1/catalog.json:16-19]() |
| `title` | `DynamicString` | No | Accessible frame title [catalogs/mcp/v1/catalog.json:20-23]() |
| `allowedTools` | `array` of `string` | No | Whitelisted MCP tools available to the frame [catalogs/mcp/v1/catalog.json:24-30]() |
| `allowedFunctions` | `object` | No | Host functions exposed to the inner frame [catalogs/mcp/v1/catalog.json:31-38]() |
| `data.paths` | `object` | No | Mappings between state keys and JSON Pointers [catalogs/mcp/v1/catalog.json:39-53]() |
| `csp` | `object` | No | Content Security Policy allowlists [catalogs/mcp/v1/catalog.json:54-88]() |
| `permissions` | `object` | No | Browser capabilities (`camera`, `microphone`, etc.) [catalogs/mcp/v1/catalog.json:89-111]() |

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PromptInstruction["ModelPrompt: callMcpTool(name, args)"]
    end
    subgraph "CodeEntitySpace"
        Catalog["mcpCatalog"]
        Fn["callMcpTool"]
        Config["configureMcpCatalog"]
        Client["Client:@modelcontextprotocol/sdk"]
        Proc["MessageProcessor"]
    end
    PromptInstruction -->|"Invokes Function"| Fn
    Fn -->|"Resolves via"| Config
    Config -->|"Reads Client"| Client
    Fn -->|"Emits UI Messages to"| Proc
    Catalog -->|"Bundles"| Fn
```
*Figure 2: Runtime flow bridging natural language prompt instructions for MCP tool calls to underlying TypeScript SDK execution bindings and client transports.*

Sources: [typescript/catalogs/mcp/README.md:1-105](), [typescript/catalogs/mcp/CHANGELOG.md:1-7](), [typescript/catalogs/mcp/package.json:1-56]()

---

## Publishing Scripts & Monorepo Build Infrastructure (`typescript/scripts`)

The `typescript/scripts` directory manages package graph discovery, publishing verification, and build artifact management across workspaces [typescript/scripts/upload_manifest.test.mjs:21-128]().

### Workspace Management (`upload_manifest.mjs` & Workspace Helpers)
Scripts such as `upload_manifest.mjs` and its corresponding integration test suite (`upload_manifest.test.mjs`) rely on workspace graph inspection (`getPackageGraph()`) to map package names to their exact monorepo directories under `typescript/` [typescript/scripts/upload_manifest.test.mjs:21-127]():

* `@a2ui/web_core` (`typescript/core/web_core`)
* `@a2ui/agent` (`typescript/agents/a2ui_agent`)
* `@a2ui/catalog-mcp` (`typescript/catalogs/mcp`)
* Framework renderers (`angular`, `lit`, `react`, `markdown-it`)

These scripts validate build outputs, generate publishing manifests (`publish_all: false` with targeted packaging groups), and interface with `gcloud storage cp` or npm publication workflows [typescript/catalogs/mcp/package.json:38-55](), [typescript/scripts/upload_manifest.test.mjs:62-107]().

Sources: [typescript/catalogs/mcp/package.json:37-56](), [typescript/scripts/upload_manifest.test.mjs:18-128]()

---

# Page: Swift Core SDK

# Swift Core SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Package.swift](Package.swift)
- [swift/AGENTS.md](swift/AGENTS.md)
- [swift/core/Sources/A2UICore/Catalogs/Catalog.swift](swift/core/Sources/A2UICore/Catalogs/Catalog.swift)
- [swift/core/Sources/A2UICore/Catalogs/FunctionImplementation.swift](swift/core/Sources/A2UICore/Catalogs/FunctionImplementation.swift)
- [swift/core/Sources/A2UICore/Processing/Adapters/BaseVersionAdapter.swift](swift/core/Sources/A2UICore/Processing/Adapters/BaseVersionAdapter.swift)
- [swift/core/Sources/A2UICore/State/DataContext.swift](swift/core/Sources/A2UICore/State/DataContext.swift)
- [swift/core/Sources/A2UICore/State/FunctionHandler.swift](swift/core/Sources/A2UICore/State/FunctionHandler.swift)
- [swift/core/Sources/A2UICore/Validation/PayloadValidator.swift](swift/core/Sources/A2UICore/Validation/PayloadValidator.swift)
- [swift/core/Sources/A2UIJSON/A2UISchemaRegistry.swift](swift/core/Sources/A2UIJSON/A2UISchemaRegistry.swift)
- [swift/core/Sources/BasicCatalog/BasicCatalog.swift](swift/core/Sources/BasicCatalog/BasicCatalog.swift)
- [swift/core/Sources/BasicCatalog/BasicFunctions.swift](swift/core/Sources/BasicCatalog/BasicFunctions.swift)
- [swift/core/Sources/BasicCatalog/Functions/AndFunction.swift](swift/core/Sources/BasicCatalog/Functions/AndFunction.swift)
- [swift/core/Sources/BasicCatalog/Functions/FormatCurrencyFunction.swift](swift/core/Sources/BasicCatalog/Functions/FormatCurrencyFunction.swift)
- [swift/core/Sources/BasicCatalog/Functions/FormatNumberFunction.swift](swift/core/Sources/BasicCatalog/Functions/FormatNumberFunction.swift)
- [swift/core/Sources/BasicCatalog/Functions/FormatStringFunction.swift](swift/core/Sources/BasicCatalog/Functions/FormatStringFunction.swift)
- [swift/core/Sources/BasicCatalog/Functions/JSONValue+Validity.swift](swift/core/Sources/BasicCatalog/Functions/JSONValue+Validity.swift)
- [swift/core/Sources/BasicCatalog/Functions/NotFunction.swift](swift/core/Sources/BasicCatalog/Functions/NotFunction.swift)
- [swift/core/Sources/BasicCatalog/Functions/OrFunction.swift](swift/core/Sources/BasicCatalog/Functions/OrFunction.swift)
- [swift/core/Sources/BasicCatalog/Functions/PluralizeFunction.swift](swift/core/Sources/BasicCatalog/Functions/PluralizeFunction.swift)
- [swift/core/Sources/BasicCatalog/Resources/PluralCategories.stringsdict](swift/core/Sources/BasicCatalog/Resources/PluralCategories.stringsdict)
- [swift/core/Sources/BasicCatalog/v0_9/V09BasicFunctions.swift](swift/core/Sources/BasicCatalog/v0_9/V09BasicFunctions.swift)
- [swift/core/Sources/BasicCatalog/v1_0/V10BasicFunctions.swift](swift/core/Sources/BasicCatalog/v1_0/V10BasicFunctions.swift)
- [swift/core/Tests/A2UIConformanceTests/BasicCatalogConformanceTests.swift](swift/core/Tests/A2UIConformanceTests/BasicCatalogConformanceTests.swift)
- [swift/core/Tests/A2UIConformanceTests/ConformanceTestHelper.swift](swift/core/Tests/A2UIConformanceTests/ConformanceTestHelper.swift)
- [swift/core/Tests/A2UIConformanceTests/ExpressionsConformanceTests.swift](swift/core/Tests/A2UIConformanceTests/ExpressionsConformanceTests.swift)
- [swift/core/Tests/A2UIConformanceTests/MessageProcessorConformanceTests.swift](swift/core/Tests/A2UIConformanceTests/MessageProcessorConformanceTests.swift)
- [swift/core/Tests/A2UIConformanceTests/ValidatorConformanceTests.swift](swift/core/Tests/A2UIConformanceTests/ValidatorConformanceTests.swift)
- [swift/core/Tests/A2UICoreTests/AgentOnlyFunctionTests.swift](swift/core/Tests/A2UICoreTests/AgentOnlyFunctionTests.swift)
- [swift/core/Tests/A2UICoreTests/CatalogTests.swift](swift/core/Tests/A2UICoreTests/CatalogTests.swift)
- [swift/core/Tests/A2UICoreTests/DataContextTests.swift](swift/core/Tests/A2UICoreTests/DataContextTests.swift)
- [swift/core/Tests/A2UICoreTests/PayloadValidatorTests.swift](swift/core/Tests/A2UICoreTests/PayloadValidatorTests.swift)
- [swift/core/Tests/A2UICoreTests/StateEngineV10Tests.swift](swift/core/Tests/A2UICoreTests/StateEngineV10Tests.swift)
- [swift/core/Tests/A2UIJSONTests/A2UICommonSchemaTests.swift](swift/core/Tests/A2UIJSONTests/A2UICommonSchemaTests.swift)
- [swift/core/Tests/BasicCatalogTests/AndFunctionTests.swift](swift/core/Tests/BasicCatalogTests/AndFunctionTests.swift)
- [swift/core/Tests/BasicCatalogTests/BasicCatalogLocaleTests.swift](swift/core/Tests/BasicCatalogTests/BasicCatalogLocaleTests.swift)
- [swift/core/Tests/BasicCatalogTests/EmailFunctionTests.swift](swift/core/Tests/BasicCatalogTests/EmailFunctionTests.swift)
- [swift/core/Tests/BasicCatalogTests/FormatCurrencyFunctionTests.swift](swift/core/Tests/BasicCatalogTests/FormatCurrencyFunctionTests.swift)
- [swift/core/Tests/BasicCatalogTests/FormatDateFunctionTests.swift](swift/core/Tests/BasicCatalogTests/FormatDateFunctionTests.swift)
- [swift/core/Tests/BasicCatalogTests/FormatNumberFunctionTests.swift](swift/core/Tests/BasicCatalogTests/FormatNumberFunctionTests.swift)
- [swift/core/Tests/BasicCatalogTests/FormatStringFunctionTests.swift](swift/core/Tests/BasicCatalogTests/FormatStringFunctionTests.swift)
- [swift/core/Tests/BasicCatalogTests/NotFunctionTests.swift](swift/core/Tests/BasicCatalogTests/NotFunctionTests.swift)
- [swift/core/Tests/BasicCatalogTests/NumericFunctionTests.swift](swift/core/Tests/BasicCatalogTests/NumericFunctionTests.swift)
- [swift/core/Tests/BasicCatalogTests/OpenURLFunctionTests.swift](swift/core/Tests/BasicCatalogTests/OpenURLFunctionTests.swift)
- [swift/core/Tests/BasicCatalogTests/OrFunctionTests.swift](swift/core/Tests/BasicCatalogTests/OrFunctionTests.swift)
- [swift/core/Tests/BasicCatalogTests/PluralizeFunctionTests.swift](swift/core/Tests/BasicCatalogTests/PluralizeFunctionTests.swift)
- [swift/core/Tests/BasicCatalogTests/RegexFunctionTests.swift](swift/core/Tests/BasicCatalogTests/RegexFunctionTests.swift)
- [swift/core/Tests/BasicCatalogTests/RequiredFunctionTests.swift](swift/core/Tests/BasicCatalogTests/RequiredFunctionTests.swift)
- [swift/core/Tests/BasicCatalogTests/V10LogicalCheckTests.swift](swift/core/Tests/BasicCatalogTests/V10LogicalCheckTests.swift)
- [swift/swiftui/Sources/A2UISwiftUI/A2UIAccessibilityControlKey.swift](swift/swiftui/Sources/A2UISwiftUI/A2UIAccessibilityControlKey.swift)
- [swift/swiftui/Sources/A2UISwiftUI/AnnouncementTrigger.swift](swift/swiftui/Sources/A2UISwiftUI/AnnouncementTrigger.swift)
- [swift/swiftui/Sources/A2UISwiftUI/View+A2UIAccessibility.swift](swift/swiftui/Sources/A2UISwiftUI/View+A2UIAccessibility.swift)
- [swift/swiftui/Sources/BasicCatalog/A2UIAudioPlayer.swift](swift/swiftui/Sources/BasicCatalog/A2UIAudioPlayer.swift)
- [swift/swiftui/Sources/BasicCatalog/A2UIVideo.swift](swift/swiftui/Sources/BasicCatalog/A2UIVideo.swift)
- [swift/swiftui/Sources/BasicCatalog/BasicCatalogImplementation.swift](swift/swiftui/Sources/BasicCatalog/BasicCatalogImplementation.swift)
- [swift/swiftui/Tests/A2UISwiftUITests/DataBindingSwiftUITests.swift](swift/swiftui/Tests/A2UISwiftUITests/DataBindingSwiftUITests.swift)
- [swift/swiftui/Tests/A2UISwiftUITests/IntegrationTests.swift](swift/swiftui/Tests/A2UISwiftUITests/IntegrationTests.swift)
- [swift/swiftui/Tests/A2UISwiftUITests/StressTests.swift](swift/swiftui/Tests/A2UISwiftUITests/StressTests.swift)

</details>



The Swift Core SDK (`swift/core` and `swift/swiftui`) provides a multi-layered architecture for implementing A2UI in Swift-based environments (iOS, macOS). It includes a generic JSON Schema foundation (`A2UIJSON`), a stateful core runtime (`A2UICore`), modular catalog implementations (`BasicCatalog`), and a SwiftUI rendering layer (`A2UISwiftUI`) [Package.swift:20-151]().

## Purpose and Scope

The Swift SDK supports both agent-side message generation/validation and client-side rendering. It strictly separates generic utility logic from A2UI-specific protocol implementations:

*   **Generic JSON Foundation (`A2UIJSON`)**: Utilizes `swift-json-schema` for Draft 2020-12 validation and `OrderedJSON` for deterministic object handling [Package.swift:68-76]().
*   **Stateful Core Runtime (`A2UICore`)**: Implements the A2UI state machine, including message processing via `MessageProcessor`, surface lifecycle management via `SurfaceViewModel`, component tree construction via `NodeResolver`, path-based state in `DataModel`, and dynamic scope resolution via `DataContext` [swift/core/Sources/A2UICore/State/DataContext.swift:23-48](), [swift/core/Sources/A2UICore/Validation/PayloadValidator.swift:25-34]().
*   **Modular Catalogs (`BasicCatalog`)**: Defines standard component schemas and local functions (e.g., string concatenation via `FormatStringFunction`, validation rules, pluralization) [swift/core/Sources/BasicCatalog/Functions/FormatStringFunction.swift:20-35]().
*   **SwiftUI Integration (`A2UISwiftUI`)**: Provides a native SwiftUI rendering layer for converting resolved component nodes into interactive views [Package.swift:99-113]().

Sources: [Package.swift:20-151](), [swift/core/Sources/A2UICore/State/DataContext.swift:23-48](), [swift/core/Sources/BasicCatalog/Functions/FormatStringFunction.swift:20-35](), [swift/AGENTS.md:9-52]().

## Package Layout & Architecture (`Package.swift`)

The Swift SDK is organized into distinct targets within a single Swift Package (`A2UISwiftCore`) to enforce modularity, target boundaries, and prevent circular dependencies [Package.swift:20-151](), [swift/AGENTS.md:9-52]().

### Target Mapping: Code to Logic

The following diagram illustrates the relationship between the Swift targets and their responsibilities.

**Diagram: Swift SDK Target Architecture**
```mermaid
graph TD
    subgraph "External Dependencies"
        JSONSchema_Lib["swift-json-schema"]
        OrderedJSON_Lib["OrderedJSON"]
        Yams_Lib["Yams"]
    end

    subgraph "Core Layer (swift/core/)"
        A2UIJSON["A2UIJSON Target"]
        A2UICore["A2UICore Target"]
        BasicCatalog["BasicCatalog Target"]
    end

    subgraph "UI Layer (swift/swiftui/)"
        A2UISwiftUI["A2UISwiftUI Target"]
        BasicCatalogSwiftUI["BasicCatalogSwiftUI Target"]
    end

    JSONSchema_Lib --> A2UIJSON
    OrderedJSON_Lib --> A2UIJSON
    A2UIJSON --> A2UICore
    A2UICore --> BasicCatalog
    A2UICore --> A2UISwiftUI
    A2UISwiftUI --> BasicCatalogSwiftUI
    BasicCatalog --> BasicCatalogSwiftUI
    Yams_Lib --> ConformanceTests["A2UIConformanceTests"]
    A2UICore --> ConformanceTests
```
Sources: [Package.swift:44-151](), [swift/AGENTS.md:9-52]().

### Target Definitions Table

| Target | Path | Responsibility |
| :--- | :--- | :--- |
| `A2UIJSON` | `swift/core/Sources/A2UIJSON` | Schema definitions for common v0.9.1 types; handles `$ref` resolution via `swift-json-schema` [Package.swift:68-76](). |
| `A2UICore` | `swift/core/Sources/A2UICore` | Stateful engine: `MessageProcessor`, `SurfaceViewModel`, `NodeResolver`, `DataModel`, and `DataContext` [Package.swift:77-85](). |
| `BasicCatalog` | `swift/core/Sources/BasicCatalog` | Standard component definitions, resource strings, and evaluation functions like `FormatStringFunction` [Package.swift:86-96](), [swift/core/Sources/BasicCatalog/Functions/FormatStringFunction.swift:20-35](). |
| `A2UISwiftUI` | `swift/swiftui/Sources/A2UISwiftUI` | SwiftUI views and environment keys for rendering resolved nodes [Package.swift:99-103](). |
| `BasicCatalogSwiftUI` | `swift/swiftui/Sources/BasicCatalog` | Concrete SwiftUI view implementations for BasicCatalog components [Package.swift:104-113](). |

Sources: [Package.swift:44-113](), [swift/AGENTS.md:9-52]().

## Core State & Runtime (`A2UICore`)

The `A2UICore` module manages server-to-client message dispatch, surface lifecycles, and data reactivity.

### Key Classes and Data Flow

*   **`MessageProcessor`**: Acts as the central controller for parsing server payloads, managing active surfaces within a `SurfaceGroupModel`, and dispatching actions and errors [Package.swift:77-85]().
*   **`SurfaceViewModel`**: Represents the state model for a single UI surface, combining a `DataModel`, a `SurfaceComponentsModel`, and a `NodeResolver` [Package.swift:77-85]().
*   **`NodeResolver`**: Resolves flat component maps and snapshot data models into a living hierarchical tree of `Node` instances [Package.swift:77-85]().
*   **`DataModel`**: Maintains application data state, supporting JSON Pointer path-based `get`, `set`, and `watch` operations [swift/core/Sources/A2UICore/State/DataContext.swift:23-48]().
*   **`DataContext`**: A transient object created on-demand during rendering to solve scope and binding resolution [swift/core/Sources/A2UICore/State/DataContext.swift:20-23](). It evaluates dynamic values (`@path`, `@call`, legacy `path`/`call`), enforces v1.0 protocol version gating, validates reserved directives, and coordinates function evaluation [swift/core/Sources/A2UICore/State/DataContext.swift:46-184]().

The following bridge diagram connects conceptual surface state operations to their concrete codebase implementations:

**Diagram: Natural Language to Code Entity Space — Core Runtime**
```mermaid
graph LR
    subgraph "Natural Language Space"
        MessageDispatch["Message Dispatch"]
        SurfaceLifecycle["Surface Lifecycle State"]
        ComponentTree["Node Tree Resolution"]
        DataState["JSON Pointer Data Store"]
        ScopeResolution["Dynamic Binding & Scope"]
    end

    subgraph "Code Entity Space"
        MessageProcessor["MessageProcessor"]
        SurfaceGroupModel["SurfaceGroupModel"]
        SurfaceViewModel["SurfaceViewModel"]
        NodeResolver["NodeResolver"]
        DataModel["DataModel"]
        DataContext["DataContext.resolveDynamicValue()"]
    end

    MessageDispatch --- MessageProcessor
    MessageProcessor --- SurfaceGroupModel
    SurfaceLifecycle --- SurfaceViewModel
    ComponentTree --- NodeResolver
    DataState --- DataModel
    ScopeResolution --- DataContext
```
Sources: [swift/core/Sources/A2UICore/State/DataContext.swift:20-184](), [Package.swift:77-85]().

## Schema Registry & Validation (`A2UIJSON` & `PayloadValidator`)

The `A2UIJSON` target provides JSON Schema Draft 2020-12 validation bindings and manages common remote schemas [Package.swift:68-76](). Payload validation is handled by `PayloadValidator`, which validates component payloads, function calls, and surface themes against a single catalog's JSON schemas [swift/core/Sources/A2UICore/Validation/PayloadValidator.swift:21-34]().

`PayloadValidator` enforces catalog envelope keys, UAX #31 identifier requirements for components in v1.0, and executes nested function call argument validation [swift/core/Sources/A2UICore/Validation/PayloadValidator.swift:35-180]().

The schema registration and validation lookup flow is illustrated below:

**Diagram: Natural Language to Code Entity Space — Schema Validation**
```mermaid
graph LR
    subgraph "Natural Language Space"
        SchemaLoading["Remote Schema Loading"]
        PayloadValidation["Payload Validation Check"]
        IdentifierEnforcement["UAX #31 Identifier Validation"]
        ErrorHandling["Error Mapping & Reporting"]
    end

    subgraph "Code Entity Space"
        A2UICommonSchema["A2UICommonSchema.allSchemas"]
        PayloadValidator["PayloadValidator.validateComponent()"]
        ValidationConfig["ValidationConfig"]
        A2UIValidationError["A2UIValidationError"]
    end

    SchemaLoading --- A2UICommonSchema
    PayloadValidation --- PayloadValidator
    IdentifierEnforcement --- ValidationConfig
    ErrorHandling --- A2UIValidationError
```
Sources: [swift/core/Sources/A2UICore/Validation/PayloadValidator.swift:21-180](), [Package.swift:68-76]().

## BasicCatalog & Functions

The `BasicCatalog` target supplies standard component definitions and evaluation functions [Package.swift:86-96](). Function implementations conform to the `FunctionImplementation` protocol, providing named arguments and type-safe evaluation against a `DataContext` [swift/core/Sources/BasicCatalog/Functions/FormatStringFunction.swift:20-35]().

A key utility function is `FormatStringFunction`, which performs string interpolation of data model values and nested function calls (e.g., `${/user/name}` or `${upper(text: 'bob')}`) [swift/core/Sources/BasicCatalog/Functions/FormatStringFunction.swift:19-45](). It handles v1.0 directive adaptation via `ExpressionParser` and coerces results across integers, numbers, booleans, arrays, and objects [swift/core/Sources/BasicCatalog/Functions/FormatStringFunction.swift:46-108]().

Sources: [swift/core/Sources/BasicCatalog/Functions/FormatStringFunction.swift:19-108](), [Package.swift:86-96]().

## Coding Standards & Test Runner

The Swift SDK adheres strictly to the Google Swift Style Guide supplemented by repository safety conventions [swift/AGENTS.md:54-68]().

### Core Style Rules
*   **One Primary Type per File**: Every class, struct, enum, or protocol resides in its own dedicated source file [swift/AGENTS.md:59]().
*   **100-Character Line Limit**: No line of code, docstring, or comment may exceed 100 characters [swift/AGENTS.md:60]().
*   **Safety First**: Avoid force unwrapping (`!`) and forced tries (`try!`) in production code [swift/AGENTS.md:64](). Prefer optional binding and error propagation.
*   **Formatting**: Enforced via `swift-format` with 2-space indentation [swift/AGENTS.md:61-62]().

### Testing Framework and Conformance Suites
The SDK uses the modern **Swift Testing** framework (`import Testing`) with `@Test`, `#expect(...)`, and `try #require(...)` assertions [swift/core/Tests/A2UICoreTests/PayloadValidatorTests.swift:21-23](), [swift/AGENTS.md:66]().

*   `A2UICoreTests` & `BasicCatalogTests`: Validate component schemas, message processing, surface view models, data context bindings, and individual functions like `FormatStringFunction` [Package.swift:116-140](), [swift/core/Tests/BasicCatalogTests/FormatStringFunctionTests.swift:45-66]().
*   `A2UIConformanceTests`: Runs shared YAML conformance suites (such as `core/expressions.yaml`, `core/message_processor_v0_9.yaml`, and `core/message_processor_v1_0.yaml`) using `Yams` to parse YAML test payloads [swift/core/Tests/A2UIConformanceTests/ExpressionsConformanceTests.swift:21-26](), [swift/core/Tests/A2UIConformanceTests/MessageProcessorConformanceTests.swift:35-76](). Because deep recursive YAML parsing can exhaust standard SPM worker threads (which default to 512 KB), `ConformanceTestHelper.runWithExtendedStack` executes test parsing on dedicated threads with an expanded 8 MB stack size [swift/core/Tests/A2UIConformanceTests/ConformanceTestHelper.swift:83-116]().

Sources: [swift/core/Tests/A2UIConformanceTests/ConformanceTestHelper.swift:83-116](), [swift/core/Tests/A2UIConformanceTests/ExpressionsConformanceTests.swift:21-26](), [swift/core/Tests/A2UIConformanceTests/MessageProcessorConformanceTests.swift:35-76](), [Package.swift:116-150](), [swift/AGENTS.md:54-106]().

---

# Page: Kotlin Agent SDK (legacy)

# Kotlin Agent SDK (legacy)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conformance/agent/legacy/streaming_parser.yaml](conformance/agent/legacy/streaming_parser.yaml)
- [conformance/core/accessibility.yaml](conformance/core/accessibility.yaml)
- [conformance/core/composition_constraints.yaml](conformance/core/composition_constraints.yaml)
- [conformance/core/data_deletion.yaml](conformance/core/data_deletion.yaml)
- [conformance/core/data_model_pointers.yaml](conformance/core/data_model_pointers.yaml)
- [conformance/core/multi_catalog.yaml](conformance/core/multi_catalog.yaml)
- [kotlin/agent_sdk_legacy/build.gradle.kts](kotlin/agent_sdk_legacy/build.gradle.kts)
- [kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/InferenceFormat.kt](kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/InferenceFormat.kt)
- [kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/InferenceStrategy.kt](kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/InferenceStrategy.kt)
- [kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/inference_formats/experimental/express/CatalogSchemaHelper.kt](kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/inference_formats/experimental/express/CatalogSchemaHelper.kt)
- [kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/inference_formats/experimental/express/ExpressAstVisitor.kt](kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/inference_formats/experimental/express/ExpressAstVisitor.kt)
- [kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/parser/BlockLexer.kt](kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/parser/BlockLexer.kt)
- [kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/parser/Parser.kt](kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/parser/Parser.kt)
- [kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/parser/PayloadFixer.kt](kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/parser/PayloadFixer.kt)
- [kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/parser/StreamingParser.kt](kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/parser/StreamingParser.kt)
- [kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/schema/A2uiConstants.kt](kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/schema/A2uiConstants.kt)
- [kotlin/agent_sdk_legacy/src/test/kotlin/com/google/a2ui/conformance/ConformanceTest.kt](kotlin/agent_sdk_legacy/src/test/kotlin/com/google/a2ui/conformance/ConformanceTest.kt)
- [kotlin/agent_sdk_legacy/src/test/kotlin/com/google/a2ui/express/ExpressFormatTest.kt](kotlin/agent_sdk_legacy/src/test/kotlin/com/google/a2ui/express/ExpressFormatTest.kt)
- [kotlin/agent_sdk_legacy/src/test/kotlin/com/google/a2ui/parser/StreamingParserTest.kt](kotlin/agent_sdk_legacy/src/test/kotlin/com/google/a2ui/parser/StreamingParserTest.kt)

</details>



The Kotlin Agent SDK provides a set of tools for JVM-based agents to generate, validate, and stream A2UI JSON payloads. It ensures protocol compliance across versions (v0.8, v0.9, v0.9.1) and provides seamless integration with the Google Agent Development Kit (ADK) and the Agent-to-App (A2A) protocol.

The Kotlin SDK is primarily located in the `kotlin/agent_sdk_legacy/` directory [AGENTS.md:59-59]().

## Core Schema Management

The SDK centralizes schema handling through `A2uiSchemaManager` and `A2uiValidator`. These classes manage the lifecycle of JSON schemas used for LLM instructions and output validation.

### A2uiValidator
`A2uiValidator` performs structural validation of generated JSON against the Server-to-Client (S2C) and Catalog schemas [conformance/agent/legacy/streaming_parser.yaml:18-26](). It utilizes `com.networknt.schema` for JSON Schema Draft 2020-12 validation [kotlin/agent_sdk_legacy/build.gradle.kts:43-43]().

Key features include:
*   **Context-Aware Validation**: It dynamically injects component schemas from the active `A2uiCatalog` into the base protocol schema.
*   **Integrity Checks**: Beyond basic schema matching, it asserts referential integrity and depth boundaries.
*   **Version Support**: Specific logic branches for v0.8 (which requires schema bundling) and v0.9+ (which uses a shared registry).

### BasicCatalogProvider
The `BasicCatalogProvider` (and its implementation `BundledCatalogProvider`) automates the retrieval of standard A2UI catalogs from the library resources. It supports multiple protocol versions and maps them to the appropriate specification files.

**Key Functions:**
*   `BasicCatalog.getConfig(version, examplesPath)`: Returns a `CatalogConfig` for the standard "basic" catalog.

Sources: [kotlin/agent_sdk_legacy/src/test/kotlin/com/google/a2ui/conformance/ConformanceTest.kt:25-30](), [kotlin/agent_sdk_legacy/build.gradle.kts:43-43](), [conformance/agent/legacy/streaming_parser.yaml:18-26]()

---

## Streaming & Parsing

The SDK provides robust utilities for handling LLM outputs, which often arrive as streams and may contain markdown formatting or malformed JSON.

### StreamingParser (v0.8 / v0.9)
The `StreamingParser` interface allows for incremental processing of LLM tokens [kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/parser/StreamingParser.kt:38-42](). Version-specific implementations handle structural differences:
*   **StreamingParserV08**: Handles `surfaceUpdate` and `dataModelUpdate` messages. It also adds a leading slash to relative paths in v0.8 messages [kotlin/agent_sdk_legacy/src/test/kotlin/com/google/a2ui/parser/StreamingParserTest.kt:81-108]().
*   **StreamingParserV09**: Handles `createSurface` and `updateComponents` messages. It preserves relative and absolute paths [kotlin/agent_sdk_legacy/src/test/kotlin/com/google/a2ui/parser/StreamingParserTest.kt:111-162]().

Both implementations support **Deduplication** of data model updates to prevent redundant state transmissions [kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/parser/StreamingParser.kt:143-143](). The `StreamingParser` also tracks message types and surface IDs [kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/parser/StreamingParser.kt:72-115]().

### BlockLexer
The `BlockLexer` is a utility for tokenizing raw text into `ResponsePart` objects, separating plain text from A2UI JSON blocks identified by `A2uiConstants.A2UI_OPEN_TAG` and `A2uiConstants.A2UI_CLOSE_TAG` [kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/parser/Parser.kt:105-107](). It handles nested tags and ensures correct extraction of A2UI content.

### PayloadFixer
The `PayloadFixer` is a utility used to "clean" LLM-generated strings. It is validated via the conformance suite to handle:
*   **Smart Quotes**: Normalizing curly quotes to standard ASCII.
*   **Trailing Commas**: Removing illegal trailing commas in lists or objects generated by LLMs.
*   **Auto-Wrapping**: Wrapping single objects in a list if the protocol expects an array.
*   **JSON String Sanitization**: Removes markdown code block delimiters (e.g., ```json) from JSON strings [kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/parser/Parser.kt:134-139]().

### InferenceFormat and InferenceStrategy
The `InferenceFormat` interface defines how an agent interacts with an LLM, including generating prompts and parsing responses. The `InferenceStrategy` provides a way to select the appropriate `InferenceFormat` based on the LLM's capabilities.

### Express Support
The SDK includes experimental support for the Express inference format. The `ExpressFormat` class handles prompt generation and parsing for this format. It uses ANTLR for grammar parsing [kotlin/agent_sdk_legacy/build.gradle.kts:40-41, 116-118]() and includes an `ExpressAstVisitor` to convert the parsed AST into A2UI JSON.

### Parser Data Flow: Natural Language to Code Entities

The following diagram illustrates how raw LLM output is transformed into structured Kotlin objects.

**LLM Output Processing Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawText["Raw LLM String (Markdown/Smart Quotes)"]
    end

    subgraph "KotlinSDKEntities"
        BL["com.google.a2ui.parser.BlockLexer"]
        PF["com.google.a2ui.parser.PayloadFixer"]
        SP["com.google.a2ui.parser.StreamingParser"]
        V["com.google.a2ui.schema.A2uiValidator"]
        Result["List<kotlinx.serialization.json.JsonElement>"]
    end

    RawText -- "tokenize()" --> BL
    BL -- "ResponsePart (a2uiRaw)" --> PF
    PF -- "parseAndFix()" --> SP
    SP -- "processChunk()" --> V
    V -- "validate()" --> Result
```
Sources: [kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/parser/StreamingParser.kt:38-143](), [kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/parser/Parser.kt:105-139](), [kotlin/agent_sdk_legacy/build.gradle.kts:40-41, 116-118](), [kotlin/agent_sdk_legacy/src/test/kotlin/com/google/a2ui/parser/StreamingParserTest.kt:81-162]()

---

## A2A Extension & Negotiation

The SDK facilitates the **Agent-to-App (A2A)** protocol, allowing agents to negotiate capabilities with clients.

### A2uiA2a Negotiation
The `A2uiA2a` object contains helpers for creating A2A-compliant `Part` objects and negotiating extension versions.

*   **MIME Types**: Supports both the current `application/a2ui+json` and the deprecated `application/json+a2ui` for backwards compatibility.
*   **Version Selection**: Compares client-requested and agent-advertised extension URIs to find the highest mutually supported version.
*   **Part Creation**: Wraps A2UI JSON in an A2A `DataPart` with appropriate metadata.

### A2aHandler
`A2aHandler` provides a simplified entry point for handling A2A JSON-RPC requests. It orchestrates the flow between the ADK `Runner` and the A2UI parser, specifically handling `message/send` requests by extracting A2UI parts from the session context.

Sources: [kotlin/agent_sdk_legacy/src/test/kotlin/com/google/a2ui/conformance/ConformanceTest.kt:17-45]()

---

## ADK Integration & Converters

The SDK integrates with the Google ADK through specialized toolsets and converters.

### SendA2uiToClientToolset
This toolset exposes functions to the LLM. It validates the provided JSON against the `A2uiValidator` before returning the payload to the agent execution loop.

### Converters
*   **A2uiPartConverter**: Converts GenAI `Part` objects (from tool calls or text) into A2A `Part` objects. It checks for the presence of A2UI tags in text parts or specific tool responses.
*   **A2uiEventConverter**: A high-level converter that processes ADK `Event` streams. It produces task status update events, converting internal agent errors into user-facing failure messages.

**ADK to A2A Mapping**
```mermaid
graph LR
    subgraph "ADKDomain"
        Event["com.google.adk.events.Event"]
        Context["com.google.adk.agents.InvocationContext"]
    end

    subgraph "A2UIConverters"
        EC["com.google.a2ui.adk.a2a_extension.A2uiEventConverter"]
        PC["com.google.a2ui.adk.a2a_extension.A2uiPartConverter"]
    end

    subgraph "A2ADomain"
        A2AEvent["io.a2a.spec.TaskStatusUpdateEvent"]
        DataPart["io.a2a.spec.DataPart"]
    end

    Event --> EC
    Context --> EC
    EC --> PC
    PC -- "MIME: application/a2ui+json" --> DataPart
    EC -- "status: WORKING/FAILED" --> A2AEvent
```
Sources: [kotlin/agent_sdk_legacy/src/test/kotlin/com/google/a2ui/conformance/ConformanceTest.kt:17-45]()

---

## Conformance Testing

The Kotlin SDK is validated against a shared YAML-based conformance suite to ensure parity with other language SDKs [kotlin/agent_sdk_legacy/src/test/kotlin/com/google/a2ui/conformance/ConformanceTest.kt:124-145](). The `ConformanceTest` class dynamically loads and executes these tests [kotlin/agent_sdk_legacy/src/test/kotlin/com/google/a2ui/conformance/ConformanceTest.kt:46]().

| Test Suite | Coverage |
| :--- | :--- |
| `catalog.yaml` | Catalog pruning, schema rendering for LLM prompts |
| `streaming_parser.yaml` | `PayloadFixer` logic and `StreamingParser` chunking [conformance/agent/legacy/streaming_parser.yaml:15-35]() |
| `a2a_integration.yaml` | A2A Part creation and Extension URI negotiation |
| `adk_extensions.yaml` | Event converter and toolset execution |
| `accessibility.yaml` | Accessibility attributes plumbing and dynamic binding [conformance/core/accessibility.yaml:15-47]() |

Sources: [kotlin/agent_sdk_legacy/src/test/kotlin/com/google/a2ui/conformance/ConformanceTest.kt:46-145](), [conformance/agent/legacy/streaming_parser.yaml:15-35](), [conformance/core/accessibility.yaml:15-47]()

---

## Gradle Build

The Kotlin Agent SDK uses Gradle for its build system [kotlin/agent_sdk_legacy/build.gradle.kts:17-24]().

Key aspects of the Gradle configuration:
*   **Plugins**: Uses `kotlin("jvm")`, `kotlin("plugin.serialization")`, `java-library`, `antlr`, `ktfmt`, and `kover` [kotlin/agent_sdk_legacy/build.gradle.kts:17-24]().
*   **Dependencies**: Includes `kotlinx-serialization-json`, `json-schema-validator`, `jackson-databind`, `google-adk`, `google-adk-a2a`, `a2a-java-sdk-client`, and `google-genai` [kotlin/agent_sdk_legacy/build.gradle.kts:39-55]().
*   **ANTLR Integration**: Configures ANTLR to generate parser code from the Express grammar located in `specification/inference_formats/express` [kotlin/agent_sdk_legacy/build.gradle.kts:89-91, 116-119]().
*   **Resource Copying**: The `copySpecs` task copies A2UI specification JSON files (for v0.8 and v0.9) into the build resources, making them accessible at runtime [kotlin/agent_sdk_legacy/build.gradle.kts:61-82]().
*   **JVM Target**: Configures Kotlin and Java compilation to target JVM 21 [kotlin/agent_sdk_legacy/build.gradle.kts:106-114]().

Sources: [kotlin/agent_sdk_legacy/build.gradle.kts:17-119]()

---

# Page: Inference Formats & Streaming Parsers

# Inference Formats & Streaming Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conformance/agent/express/response_parser.yaml](conformance/agent/express/response_parser.yaml)
- [conformance/test_data/prompts/direct_json/allowed_messages.txt](conformance/test_data/prompts/direct_json/allowed_messages.txt)
- [conformance/test_data/prompts/direct_json/multi_catalog_examples.txt](conformance/test_data/prompts/direct_json/multi_catalog_examples.txt)
- [conformance/test_data/prompts/direct_json/pruned_components.txt](conformance/test_data/prompts/direct_json/pruned_components.txt)
- [conformance/test_data/prompts/direct_json/pruned_functions.txt](conformance/test_data/prompts/direct_json/pruned_functions.txt)
- [conformance/test_data/prompts/direct_json/simplified_catalog.txt](conformance/test_data/prompts/direct_json/simplified_catalog.txt)
- [conformance/test_data/prompts/direct_json/single_example.txt](conformance/test_data/prompts/direct_json/single_example.txt)
- [conformance/test_data/prompts/direct_json/two_catalogs.txt](conformance/test_data/prompts/direct_json/two_catalogs.txt)
- [conformance/test_data/prompts/direct_json/two_catalogs_pruned.txt](conformance/test_data/prompts/direct_json/two_catalogs_pruned.txt)
- [conformance/test_data/prompts/direct_json/two_catalogs_single_example.txt](conformance/test_data/prompts/direct_json/two_catalogs_single_example.txt)
- [dart/a2ui_agent/lib/src/inference_formats/direct_json/server_to_client.g.dart](dart/a2ui_agent/lib/src/inference_formats/direct_json/server_to_client.g.dart)
- [eval/a2ui_eval/strategies/format.py](eval/a2ui_eval/strategies/format.py)
- [eval/iterative_format_optimizer/skills/inference-format-optimizer/scripts/utils/format_tools.py](eval/iterative_format_optimizer/skills/inference-format-optimizer/scripts/utils/format_tools.py)
- [python/a2ui_agent/CHANGELOG.md](python/a2ui_agent/CHANGELOG.md)
- [python/a2ui_agent/src/a2ui/inference_formats/_shared/__init__.py](python/a2ui_agent/src/a2ui/inference_formats/_shared/__init__.py)
- [python/a2ui_agent/src/a2ui/inference_formats/_shared/schema_helper.py](python/a2ui_agent/src/a2ui/inference_formats/_shared/schema_helper.py)
- [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/__init__.py](python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/__init__.py)
- [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/compiler.py](python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/compiler.py)
- [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/decompiler.py](python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/decompiler.py)
- [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/format.py](python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/format.py)
- [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/parser.py](python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/parser.py)
- [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/prompt_generator.py](python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/prompt_generator.py)
- [python/a2ui_agent/src/a2ui/inference_formats/express/compiler.py](python/a2ui_agent/src/a2ui/inference_formats/express/compiler.py)
- [python/a2ui_agent/src/a2ui/inference_formats/express/decompiler.py](python/a2ui_agent/src/a2ui/inference_formats/express/decompiler.py)
- [python/a2ui_agent/src/a2ui/inference_formats/express/parser.py](python/a2ui_agent/src/a2ui/inference_formats/express/parser.py)
- [python/a2ui_agent/src/a2ui/parser/lexer.py](python/a2ui_agent/src/a2ui/parser/lexer.py)
- [python/a2ui_agent/tests/conformance/test_skill_conformance.py](python/a2ui_agent/tests/conformance/test_skill_conformance.py)
- [python/a2ui_agent/tests/elemental/test_integration.py](python/a2ui_agent/tests/elemental/test_integration.py)
- [python/a2ui_agent/tests/elemental/test_multi_catalog.py](python/a2ui_agent/tests/elemental/test_multi_catalog.py)
- [python/a2ui_agent/tests/elemental/test_prompt_generator.py](python/a2ui_agent/tests/elemental/test_prompt_generator.py)
- [python/a2ui_agent/tests/express/test_catalogs_and_updates.py](python/a2ui_agent/tests/express/test_catalogs_and_updates.py)
- [python/a2ui_agent/tests/express/test_compiler.py](python/a2ui_agent/tests/express/test_compiler.py)
- [python/a2ui_agent/tests/express/test_parser_decompile.py](python/a2ui_agent/tests/express/test_parser_decompile.py)
- [python/a2ui_agent/tests/parser/test_lexer.py](python/a2ui_agent/tests/parser/test_lexer.py)
- [python/a2ui_agent/tests/test_model_backed_catalogs.py](python/a2ui_agent/tests/test_model_backed_catalogs.py)
- [python/a2ui_agent/tests/test_multi_catalog_inference_formats.py](python/a2ui_agent/tests/test_multi_catalog_inference_formats.py)
- [python/a2ui_agent/tests/test_prompt_examples.py](python/a2ui_agent/tests/test_prompt_examples.py)
- [python/a2ui_agent/tests/test_specification_roundtrip.py](python/a2ui_agent/tests/test_specification_roundtrip.py)
- [typescript/agents/a2ui_agent/CHANGELOG.md](typescript/agents/a2ui_agent/CHANGELOG.md)
- [typescript/agents/a2ui_agent/src/inference-formats/express/parser.ts](typescript/agents/a2ui_agent/src/inference-formats/express/parser.ts)
- [typescript/agents/a2ui_agent/src/parser/lexer.ts](typescript/agents/a2ui_agent/src/parser/lexer.ts)
- [typescript/agents/a2ui_agent/tests/unit/parser/lexer.test.ts](typescript/agents/a2ui_agent/tests/unit/parser/lexer.test.ts)

</details>



This page details the inference format abstraction within A2UI, covering how agents generate A2UI payloads and how these payloads are processed, especially in streaming scenarios. It explains the Direct JSON format, the Express, Elemental, and Atom formats, multi-catalog prompting, and the mechanisms for chunk healing and prompt fixtures.

## Direct JSON Prompt Generation and Streaming Parsers

The Direct JSON format is the standard way for an agent to generate A2UI payloads by outputting JSON that conforms to the A2UI protocol specification [conformance/test_data/prompts/direct_json/multi_catalog_examples.txt:1-17](). This JSON is wrapped in `<a2ui-json>` tags to distinguish it from conversational text.

### Prompt Generation

For Direct JSON, classes such as `DirectJsonFormat` [python/a2ui_agent/src/a2ui/inference_formats/direct_json/format.py:20-20]() in the Python SDK generate system prompts that guide the LLM to produce valid A2UI JSON schemas, including protocol and catalog definitions.

### Streaming Parsers and Chunk Healing

The A2UI agent SDKs provide streaming parsers to process partial outputs incrementally. The `DirectJsonParser` [python/a2ui_agent/src/a2ui/inference_formats/direct_json/parser.py:24-24]() in Python and `ExpressParser` [typescript/agents/a2ui_agent/src/inference-formats/express/parser.ts:47-47]() handle incomplete JSON fragments and heal them into valid A2UI messages.

Key streaming behaviors include:
* **Text Handling**: Text outside sentinel tags is emitted immediately, buffering trailing whitespace or sentinel starts [conformance/agent/direct_json/response_streaming.yaml:26-29]().
* **Payload Emission**: Payloads are emitted once their block text is readable.
* **Progressive Keys**: Parsers support progressive keys for properties whose values can be closed early for partial updates [python/a2ui_agent/src/a2ui/inference_formats/direct_json/parser.py:30-30](), [typescript/agents/a2ui_agent/src/inference-formats/express/parser.ts:73-76]().

### Diagram: Direct JSON Streaming Parser Data Flow

```mermaid
graph TD
    A["LLMOutputStream"] --> B["DirectJsonParser.parse_chunk()"];
    B -- "Chunk" --> C["BufferIncompleteJSON"];
    C -- "HealedJSON" --> D["PayloadValidator.validate()"];
    D -- "ValidMessages" --> E["YieldA2uiPart"];
    D -- "ValidationError" --> F["A2uiValidationError"];
    C -- "IncompleteText" --> G["BufferText"];
    G -- "CompleteText" --> E;
    E --> H["AgentOutputStream"];

    subgraph Python SDK
        B -.->|"a2ui.inference_formats.direct_json.parser.DirectJsonParser"| C;
        D -.->|"a2ui.utils.validation.PayloadValidator"| E;
        F -.->|"a2ui.core.A2uiValidationError"| B;
    end

    subgraph Dart SDK
        B -.->|"a2ui_agent.src.inference_formats.direct_json.parser.DirectJsonParser"| C;
        D -.->|"a2ui_core.PayloadValidator"| E;
        F -.->|"A2uiValidationError"| B;
    end
```
Sources:
* [python/a2ui_agent/src/a2ui/inference_formats/direct_json/format.py:20-20]()
* [python/a2ui_agent/src/a2ui/inference_formats/direct_json/parser.py:24-24]()
* [python/a2ui_agent/src/a2ui/inference_formats/direct_json/parser.py:30-30]()
* [typescript/agents/a2ui_agent/src/inference-formats/express/parser.ts:47-47]()
* [typescript/agents/a2ui_agent/src/inference-formats/express/parser.ts:73-76]()
* [conformance/agent/direct_json/response_streaming.yaml:26-29]()
* [conformance/test_data/prompts/direct_json/multi_catalog_examples.txt:1-17]()

## Express, Elemental, and Atom Formats

A2UI provides token-efficient inference formats like Express, Elemental, and Atom.

### Express Format

Express is a concise DSL designed for A2UI. Unlike early iterations, modern Express supports incremental streaming via `ExpressResponseStream` (`ExpressParser.supports_streaming` returns `true`) [python/a2ui_agent/src/a2ui/inference_formats/express/parser.py:87-90](), [typescript/agents/a2ui_agent/src/inference-formats/express/parser.ts:92-95]().
* **Compiler/Decompiler**: `ExpressCompiler` and `ExpressDecompiler` translate between Express DSL and A2UI messages [python/a2ui_agent/src/a2ui/inference_formats/express/compiler.py:15-22](), [python/a2ui_agent/src/a2ui/inference_formats/express/decompiler.py:15-20]().
* **Progressive Healing**: `ExpressParser` and `ExpressResponseStream` heal unclosed string literals and process incremental assignments [python/a2ui_agent/CHANGELOG.md:1-3](), [typescript/agents/a2ui_agent/CHANGELOG.md:1-10]().

### Elemental and Atom Formats
* **Elemental Format**: Provides markup-based compilation [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/compiler.py:20-20]().
* **Atom Format**: Uses S-expression syntax [python/a2ui_agent/src/a2ui/inference_formats/experimental/atom/compiler.py:20-20]().

### Diagram: Inference Format Compilation/Decompilation

```mermaid
graph TD
    A["AgentToRendererMessage"] --> B["ExpressDecompiler.decompile()"];
    B -- "ExpressDSL" --> C["ExpressFormat"];
    B -- "ElementalMarkup" --> D["ElementalFormat"];
    B -- "AtomSexpr" --> E["AtomFormat"];

    C --> F["ExpressCompiler.compile()"];
    D --> F;
    E --> F;
    F --> A;

    subgraph Python SDK
        B -.->|"to_message_models()"| B_py["PythonModels"];
        B_py -.->|"ExpressParser.decompile()"| C;
        C -.->|"ExpressParser.compile()"| F_py["PythonModels"];
        F_py -.->|"to_message_dicts()"| A;
    end
```
Sources:
* [python/a2ui_agent/CHANGELOG.md:1-3]()
* [typescript/agents/a2ui_agent/CHANGELOG.md:1-10]()
* [python/a2ui_agent/src/a2ui/inference_formats/express/compiler.py:15-22]()
* [python/a2ui_agent/src/a2ui/inference_formats/express/decompiler.py:15-20]()
* [python/a2ui_agent/src/a2ui/inference_formats/express/parser.py:87-90]()
* [typescript/agents/a2ui_agent/src/inference-formats/express/parser.ts:92-95]()

## Multi-Catalog Prompting

A2UI supports multi-catalog environments where components and functions span across different definitions:
* `createSurface` omits `catalogId` at the top level when multiple catalogs are merged.
* Individual components and function calls explicitly carry their `catalogId` [python/a2ui_agent/tests/express/test_catalogs_and_updates.py:145-186]().
* Name resolution resolves conflicts across active catalogs.

Sources:
* [python/a2ui_agent/tests/express/test_catalogs_and_updates.py:145-186]()

## Macros and Prompt Fixtures

Agents leverage prompt fixtures and format solvers to manage context:
* **Prompt Fixtures**: Pre-defined examples guiding LLM output [conformance/test_data/prompts/direct_json/single_example.txt:1-10]().
* **Solvers**: `format_system_prompt` injects rules, metadata, and schemas dynamically into generation tasks [eval/a2ui_eval/strategies/format.py:68-125]().

Sources:
* [conformance/test_data/prompts/direct_json/single_example.txt:1-10]()
* [eval/a2ui_eval/strategies/format.py:68-125]()

---

# Page: Conformance Suite

# Conformance Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blueprints/features/skill_generator.blueprint.md](blueprints/features/skill_generator.blueprint.md)
- [conformance/README.md](conformance/README.md)
- [conformance/agent/direct_json/scaling.yaml](conformance/agent/direct_json/scaling.yaml)
- [conformance/agent/express/scaling.yaml](conformance/agent/express/scaling.yaml)
- [conformance/agent/request_processor.yaml](conformance/agent/request_processor.yaml)
- [conformance/agent/skill.yaml](conformance/agent/skill.yaml)
- [conformance/conformance_harness_implementation_guide.md](conformance/conformance_harness_implementation_guide.md)
- [conformance/conformance_schema.json](conformance/conformance_schema.json)
- [conformance/core/catalog.yaml](conformance/core/catalog.yaml)
- [conformance/core/functions.yaml](conformance/core/functions.yaml)
- [conformance/core/message_processor_scaling.yaml](conformance/core/message_processor_scaling.yaml)
- [conformance/core/validator_v0_8.yaml](conformance/core/validator_v0_8.yaml)
- [conformance/core/validator_v0_9.yaml](conformance/core/validator_v0_9.yaml)
- [conformance/core/validator_v1_0.yaml](conformance/core/validator_v1_0.yaml)
- [conformance/test_data/catalogs/composition_catalog_v1_0.json](conformance/test_data/catalogs/composition_catalog_v1_0.json)
- [dart/a2ui_agent/dart_test.yaml](dart/a2ui_agent/dart_test.yaml)
- [dart/a2ui_agent/test/conformance/request_processor_conformance_test.dart](dart/a2ui_agent/test/conformance/request_processor_conformance_test.dart)
- [dart/a2ui_core/lib/src/resolution/data_context.dart](dart/a2ui_core/lib/src/resolution/data_context.dart)
- [dart/a2ui_core/lib/src/resolution/validation_result_coercion.dart](dart/a2ui_core/lib/src/resolution/validation_result_coercion.dart)
- [dart/a2ui_core/test/conformance/catalog_schema_conformance_test.dart](dart/a2ui_core/test/conformance/catalog_schema_conformance_test.dart)
- [dart/a2ui_core/test/validation_result_coercion_test.dart](dart/a2ui_core/test/validation_result_coercion_test.dart)
- [python/a2ui_agent/src/a2ui/skill/skill.py](python/a2ui_agent/src/a2ui/skill/skill.py)
- [python/a2ui_core/src/a2ui/core/catalog/reference_map.py](python/a2ui_core/src/a2ui/core/catalog/reference_map.py)
- [python/a2ui_core/src/a2ui/core/resolution/validation_result_coercion.py](python/a2ui_core/src/a2ui/core/resolution/validation_result_coercion.py)
- [python/a2ui_core/tests/test_reference_map.py](python/a2ui_core/tests/test_reference_map.py)
- [swift/core/Sources/A2UICore/Validation/GraphTopologyValidator.swift](swift/core/Sources/A2UICore/Validation/GraphTopologyValidator.swift)
- [swift/core/Sources/BasicCatalog/Functions/EmailFunction.swift](swift/core/Sources/BasicCatalog/Functions/EmailFunction.swift)
- [swift/core/Sources/BasicCatalog/Functions/FormatDateFunction.swift](swift/core/Sources/BasicCatalog/Functions/FormatDateFunction.swift)
- [swift/core/Sources/BasicCatalog/Functions/LengthFunction.swift](swift/core/Sources/BasicCatalog/Functions/LengthFunction.swift)
- [swift/core/Sources/BasicCatalog/Functions/RegexFunction.swift](swift/core/Sources/BasicCatalog/Functions/RegexFunction.swift)
- [swift/core/Sources/BasicCatalog/Functions/RequiredFunction.swift](swift/core/Sources/BasicCatalog/Functions/RequiredFunction.swift)
- [swift/core/Tests/BasicCatalogTests/LengthFunctionTests.swift](swift/core/Tests/BasicCatalogTests/LengthFunctionTests.swift)
- [typescript/agents/a2ui_agent/src/processor/generator.ts](typescript/agents/a2ui_agent/src/processor/generator.ts)
- [typescript/agents/a2ui_agent/src/utils/catalog-resolver.ts](typescript/agents/a2ui_agent/src/utils/catalog-resolver.ts)
- [typescript/agents/a2ui_agent/tests/conformance/catalog-resolution.test.ts](typescript/agents/a2ui_agent/tests/conformance/catalog-resolution.test.ts)
- [typescript/agents/a2ui_agent/tests/conformance/skill-conformance.test.ts](typescript/agents/a2ui_agent/tests/conformance/skill-conformance.test.ts)
- [typescript/agents/a2ui_agent/tests/unit/utils/catalog-resolver.test.ts](typescript/agents/a2ui_agent/tests/unit/utils/catalog-resolver.test.ts)

</details>



The A2UI Conformance Suite is a cross-platform testing framework designed to ensure parity across all A2UI SDKs (Python, Dart, Swift, Kotlin, TypeScript). By utilizing a shared set of YAML-based test cases, the suite guarantees that core logic—such as validation, expression evaluation, data model operations, RPC, node resolution, accessibility, and agent-side inference format processing—behaves identically regardless of the implementation language.

## Overview and Purpose

As A2UI evolves, the SDKs must maintain strict adherence to the protocol specifications (v0.8, v0.9, v0.9.1, and v1.0). The conformance suite prevents "implementation drift" by providing a single source of truth for expected behavior across different runtime environments.

### Key Components
*   **Shared YAML Suites**: Located in `conformance/`, these files define test cases for specific subsystems like `core/catalog.yaml`, `core/common_types.yaml`, `core/agent_to_renderer.yaml`, `core/accessibility.yaml`, `core/validator_v0_8.yaml`, `core/validator_v0_9.yaml`, `core/validator_v1_0.yaml`, `core/data_model.yaml`, `core/message_processor_v0_8.yaml`, `core/message_processor_v0_9.yaml`, `core/message_processor_v1_0.yaml`, `core/node_resolution.yaml`, `core/expressions.yaml`, `core/functions.yaml`, `core/message_processor_scaling.yaml`, `agent/catalog_transformer.yaml`, `agent/catalog_provider.yaml`, `agent/catalog_resolution.yaml`, `agent/request_processor.yaml`, `agent/skill.yaml`, `agent/direct_json/`, `agent/express/`, `agent/builder/`, `agent/macros/`, and `extensions/`.
*   **Test Runners**: Language-specific drivers in Python (`pytest`), Dart (`package:test`), Swift (`XCTest`), and Kotlin (`JUnit`) that ingest the YAML and execute assertions.
*   **Test Data Fixtures**: Files in `conformance/test_data/` provide common JSON payloads, catalogs, and other resources used by the test cases.

Sources: [conformance/README.md:9-33]()

## Conformance Architecture

The suite bridges the gap between high-level YAML definitions and the internal SDK classes. It covers both the core runtime logic and agent-side processing.

### Data Flow: YAML to Code Entities

The following diagram illustrates how the test runners map YAML keys to specific SDK components like `ExpressionParser`, `MessageProcessor`, and `DirectJsonFormat`.

**Figure 1: Conformance Test Execution Flow**
```mermaid
graph TD
    subgraph "YAML Space (conformance/*.yaml)"
        YAML_CASE["Test Case: name, action, input, expect, expectError"]
        CATALOG_DEF["catalog: protocolVersion, catalogId"]
        SURFACE_DEF["surface: id, component, children, components"]
        ASSERTIONS["expect: (expected output or error)"]
    end

    subgraph "Code Entity Space (SDK Classes)"
        RUNNER_PY["python/a2ui_agent/tests/conformance/test_conformance.py"]
        RUNNER_DART["dart/a2ui_core/test/conformance/conformance_harness.dart"]
        RUNNER_SWIFT["swift/core/Tests/A2UIConformanceTests/ConformanceTestHelper.swift"]
        RUNNER_TS["typescript/agents/a2ui_agent/tests/conformance/skill-conformance.test.ts"]

        EXPR_PARSER["ExpressionParser"]
        MSG_PROCESSOR["MessageProcessor"]
        DATA_MODEL["DataModel"]
        RPC_HANDLER["RpcHandler"]
        VALIDATOR["PayloadValidator"]
        INFERENCE_FORMAT["DirectJsonFormat / ExpressFormat"]
        SKILL_GENERATOR["SkillGenerator"]
        CATALOG_API["CatalogApi"]
    end

    YAML_CASE -->|parsed by| RUNNER_PY
    YAML_CASE -->|parsed by| RUNNER_DART
    YAML_CASE -->|parsed by| RUNNER_SWIFT
    YAML_CASE -->|parsed by| RUNNER_TS

    YAML_CASE -- "action: parse_expression_template" --> EXPR_PARSER
    YAML_CASE -- "action: process_messages" --> MSG_PROCESSOR
    YAML_CASE -- "action: data_model" --> DATA_MODEL
    YAML_CASE -- "action: evaluate_function" --> RPC_HANDLER
    YAML_CASE -- "action: validate" --> VALIDATOR
    YAML_CASE -- "action: from_format" --> INFERENCE_FORMAT
    YAML_CASE -- "action: skill_set" --> SKILL_GENERATOR
    YAML_CASE -- "action: from_json" --> CATALOG_API

    CATALOG_DEF -->|configures| MSG_PROCESSOR
    CATALOG_DEF -->|configures| INFERENCE_FORMAT
    CATALOG_DEF -->|input to| CATALOG_API
    SURFACE_DEF -->|input to| MSG_PROCESSOR
    ASSERTIONS -->|checked by| RUNNER_PY
    ASSERTIONS -->|checked by| RUNNER_DART
    ASSERTIONS -->|checked by| RUNNER_SWIFT
    ASSERTIONS -->|checked by| RUNNER_TS
```
Sources: [conformance/conformance_schema.json:37-105](), [dart/a2ui_core/test/conformance/catalog_schema_conformance_test.dart:72-85](), [typescript/agents/a2ui_agent/tests/conformance/skill-conformance.test.ts:145-153]()

## Test Suites

The suite is divided into specialized YAML files, each targeting a specific layer of the SDK implementation.

| Suite | Target Implementation | Purpose |
| :--- | :--- | :--- |
| `core/catalog.yaml` | `CatalogApi` | Covers `fromJson`, `toJson`, `round_trip`, `validationSchema`, and `derive` operations for catalogs. |
| `core/common_types.yaml` | SDK-generated common types | Compares SDK-generated common types schema with published `common_types.json` and validates instances against them. |
| `core/agent_to_renderer.yaml` | SDK-generated message schema | Compares SDK-generated `agent_to_renderer` message schema with published `server_to_client.json`. |
| `core/accessibility.yaml` | Renderer Accessibility Tree | Checks correct propagation of accessibility attributes (`label`, `description`, `live`, `hidden`) and their impact on the accessibility tree. |
| `core/validator_vX_X.yaml` | `PayloadValidator` | Contains test cases for schema and structural validation, covering envelope and component schema checks, duplicate IDs, missing roots, dangling references, cycles, reachability, nesting depth limits, invalid paths, multiple surfaces, and incremental updates. |
| `core/data_model.yaml` | `DataModel` | Contains test cases for the reactive data model, verifying JSON Pointer reads and writes, container creation, deletion, and observer notification. |
| `core/message_processor_vX_X.yaml` | `MessageProcessor` | Contains test cases for the message processor's state machine, including `validationConfig` overrides. |
| `core/node_resolution.yaml` | `NodeResolver` | Contains node-tree, scoped-binding, notification, identity, action, and destruction scenarios. |
| `core/expressions.yaml` | `ExpressionParser` | Validates parsing and evaluation of A2UI expressions, covering literals, data bindings, function calls, nested interpolation, escaped markers, and parse errors. |
| `core/functions.yaml` | Basic Catalog Functions | Contains test cases for the basic catalog functions and for the catalog a function call runs in on a surface. |
| `core/message_processor_scaling.yaml` | `MessageProcessor` | Timing cases for `processMessages`, checking that processing time scales proportionally with surface size. |
| `agent/catalog_transformer.yaml` | `CatalogTransformer` | Applying component and function pruning rules to a catalog before it reaches a prompt or a validator. |
| `agent/catalog_provider.yaml` | `CatalogProvider` | Loading catalog documents from the filesystem, including identity and protocol version checks. |
| `agent/catalog_resolution.yaml` | `CatalogResolver` | Negotiating renderer capabilities against registered catalogs, including inline catalogs. |
| `agent/request_processor.yaml` | `RequestProcessor` | Building an inference format from its factory, and taking registered catalogs and renderer capabilities through to a request processor. |
| `agent/skill.yaml` | `SkillGenerator` | Generating skill documents and skill sets from a format and a catalog. |
| `agent/direct_json/` | `DirectJsonFormat` | Tests parsing and generation of raw A2UI JSON payloads. |
| `agent/express/` | `ExpressFormat` | Validates compilation and decompilation of the Express DSL. |
| `agent/builder/` | `A2uiGenerator` | Tests the generation of A2UI messages from high-level builder APIs. |
| `agent/macros/` | Macro Expansion | Verifies correct expansion of agent-side macros. |
| `extensions/` | Various Extensions | Conformance for specific extensions like ADK and A2A. |

Sources: [conformance/README.md:9-33](), [conformance/core/catalog.yaml:15-40](), [conformance/core/validator_v1_0.yaml:15-17](), [conformance/core/validator_v0_9.yaml:15-17](), [conformance/core/validator_v0_8.yaml:15-17]()

## Core Conformance Details

### Catalog Conformance
The `core/catalog.yaml` suite covers the `CatalogApi` across all protocol versions. It includes:
*   **`from_json`**: Tests `Catalog.fromJson()` to ensure authored catalog documents are correctly ingested. This includes checking that published basic catalogs load into the SDK's own basic catalog implementation and that custom catalogs parse correctly, including `allowedParents`, `allowedChildren`, `allowedCallers`, and `requiresUserActivation` for v1.0 [conformance/core/catalog.yaml:21-24](), [conformance/core/catalog.yaml:109-140](). It also validates UAX#31 identifiers [conformance/core/catalog.yaml:141-162]().
*   **`to_json`**: Verifies `catalog.toJson()` emits the unbundled catalog document, comparing it against published catalog files [conformance/core/catalog.yaml:25-28]().
*   **`round_trip`**: Ensures `fromJson(c).toJson()` equals `c`, and serializing again does not change it [conformance/core/catalog.yaml:29-31]().
*   **`validation_schema`**: Compares `catalog.validationSchema` (formerly `catalogSchema`) with golden artifacts, ensuring the emitted self-contained, bundled JSON Schema is correct [conformance/core/catalog.yaml:32-36]().
*   **`derive`**: Tests `catalog.derive(...)` for building new catalogs from existing entries [conformance/core/catalog.yaml:37-39]().

The Dart harness for catalog conformance, `catalog_schema_conformance_test.dart`, implements the logic for running these cases, including handling expected errors and comparing catalog properties [dart/a2ui_core/test/conformance/catalog_schema_conformance_test.dart:70-85](), [dart/a2ui_core/test/conformance/catalog_schema_conformance_test.dart:101-201]().

### Expressions Conformance
The `core/expressions.yaml` suite tests the `ExpressionParser` in each SDK. It covers various expression syntaxes, including literal values, data bindings, function calls, nested interpolation, escaped markers, and parse errors.
The Dart harness, for example, uses `ExpressionParser` to parse input strings and compares the resulting parts with expected outputs. It also handles expected errors, mapping categories like `ParseError` to `A2uiExpressionError`.

**Figure 2: Expression Parsing Conformance**
```mermaid
graph TD
    YAML_EXPR_CASE["conformance/core/expressions.yaml"] -->|input: "Hello, {/user/name}!"| EXPR_PARSER["ExpressionParser.parse(input)"]
    EXPR_PARSER -->|output: ["Hello, ", {path: "/user/name"}, "!"]| ASSERT_EQUALS["expect(_joinLiterals(parser.parse(input)), equals(expected))"]
    YAML_EXPR_CASE -->|expectError: {category: "ParseError", message: "..."}| ASSERT_THROWS["expect(() => parser.parse(input), throwsA(predicate(...)))"]
```
Sources: [conformance/core/expressions.yaml:1-13]()

### Functions Conformance
The `core/functions.yaml` suite validates the execution of basic catalog functions and functions called within a surface. This includes functions like `formatDate`, `formatCurrency`, `pluralize`, and logical operations (`and`, `or`, `not`) [conformance/core/functions.yaml:15-158](). It also tests error handling for invalid arguments [conformance/core/functions.yaml:159-179]().

Additionally, the suite includes direct function evaluation tests using the `evaluate_function` action, verifying the behavior of functions like `required` with various input types (string, array, null) [conformance/core/functions.yaml:185-225]().

The Swift `LengthFunctionTests` demonstrate how individual function implementations are tested, checking initialization, boundary conditions, and type evaluation [swift/core/Tests/BasicCatalogTests/LengthFunctionTests.swift:36-87](). The `LengthFunction` itself defines its API and evaluation logic [swift/core/Sources/BasicCatalog/Functions/LengthFunction.swift:18-70]().

### Validation Conformance
The `core/validator_v0_8.yaml`, `core/validator_v0_9.yaml`, and `core/validator_v1_0.yaml` suites contain test cases for schema and structural validation, one suite per protocol version. They cover:
*   **Envelope and Component Schema Checks**: Validating message envelopes and component properties against the catalog schema [conformance/core/validator_v1_0.yaml:19-65](), [conformance/core/validator_v0_9.yaml:19-71]().
*   **Custom Catalog Validation**: Ensuring component property schema validation works with custom catalogs [conformance/core/validator_v1_0.yaml:66-155](), [conformance/core/validator_v0_9.yaml:73-180]().
*   **Topology Validation**: Detecting and reporting errors like circular references [conformance/core/validator_v1_0.yaml:187-211](), [conformance/core/validator_v0_9.yaml:220-244]() and dangling child references [conformance/core/validator_v1_0.yaml:212-236]().
*   **Recursion Limits**: Verifying that deeply nested function calls or component structures exceeding defined limits raise errors [conformance/core/validator_v0_9.yaml:181-219]().
*   **Theme Schema Validation**: Checking surface theme properties against catalog theme schema [conformance/core/validator_v1_0.yaml:156-186]().

### Data Model Conformance
The `core/data_model.yaml` suite contains test cases for the reactive data model, verifying JSON Pointer reads and writes, container creation, deletion, and observer notification. The `DataContext` class in Dart, for instance, is central to data access and function invocation within the data model [dart/a2ui_core/lib/src/resolution/data_context.dart:97-158]().

## Agent-Side Conformance Details

### Inference Formats Conformance
The conformance suite includes extensive tests for agent-side inference formats like Direct JSON and Express. These tests ensure that:
*   **Prompt Generation**: The `prompt_generator` for each format produces consistent and correct instructions for LLMs.
*   **Compilation/Decompilation**: Formats can correctly compile their DSLs into A2UI JSON and decompile A2UI JSON back into their DSLs, ensuring round-trip fidelity.
*   **Streaming**: `DirectJsonFormat` correctly handles streaming input, while other formats correctly indicate they do not support streaming.

The `agent/direct_json/scaling.yaml` and `agent/express/scaling.yaml` suites contain timing cases for format operations, ensuring performance characteristics are consistent across SDKs [conformance/agent/direct_json/scaling.yaml:1-13](), [conformance/agent/express/scaling.yaml:1-13]().

The `agent/request_processor.yaml` suite tests the `RequestProcessor` API, including building inference formats and handling registered catalogs and renderer capabilities [conformance/agent/request_processor.yaml:1-13](). The Dart `request_processor_conformance_test.dart` runs these cases [dart/a2ui_agent/test/conformance/request_processor_conformance_test.dart:26-30]().

**Figure 3: Inference Format Roundtrip Conformance**
```mermaid
graph TD
    A[".json Example Payload"] -->|to_message_models| B[A2UI Message Models]
    B -->|decompile (ExpressFormat)| C[Express DSL String]
    C -->|compile (ExpressFormat)| D[Recompiled A2UI Message Models]
    D -->|assert_recompiled_matches_payload| E[Test Passed]

    B -->|decompile (ElementalFormat)| F[Elemental DSL String]
    F -->|compile (ElementalFormat)| G[Recompiled A2UI Message Models]
    G -->|assert_recompiled_matches_payload| E

    B -->|decompile (AtomFormat)| H[Atom DSL String]
    H -->|compile (AtomFormat)| I[Recompiled A2UI Message Models]
    I -->|assert_recompiled_matches_payload| E
```
Sources: [conformance/agent/express/scaling.yaml:1-13](), [conformance/agent/direct_json/scaling.yaml:1-13]()

### Skill Conformance
The `conformance/agent/skill.yaml` suite tests the `SkillGenerator` API, ensuring that skills are correctly generated from formats and catalogs. This includes verifying the `generateSkill()`, `generateCoreSkill()`, `generateCatalogSkill()`, and `generateSkillSet()` methods [conformance/agent/skill.yaml:17-55](). It also includes `export_to_directory` cases to test the behavior of `SkillSet.exportToDirectory()` regarding file cleanup and preservation [conformance/agent/skill.yaml:57-148]().

The TypeScript `skill-conformance.test.ts` demonstrates how these cases are run, building a `SkillGenerator` with appropriate formats and catalogs, and then calling the relevant generation methods [typescript/agents/a2ui_agent/tests/conformance/skill-conformance.test.ts:54-84](). It also handles the `export_to_directory` action by creating temporary directories and verifying file system changes [typescript/agents/a2ui_agent/tests/conformance/skill-conformance.test.ts:111-143]().

## Implementation Details

### Test Harnesses
Each language SDK implements a test harness that performs the following:
1.  Reads the YAML files from the shared `conformance/` directory.
2.  Feeds the inputs to the language's specific implementation (e.g., Python's `ExpressionParser` or Dart's `MessageProcessor`).
3.  Asserts that the output matches the expected results defined in the YAML.

The `conformance_harness.dart` provides utility functions like `loadConformanceSuite` to standardize test execution across Dart SDKs [dart/a2ui_core/test/conformance/catalog_schema_conformance_test.dart:28-30](). Similar helpers exist in Python and TypeScript.

### Python Implementation
In Python, the `a2ui_agent` package uses `pytest` to run conformance tests. `test_conformance.py` is the primary entry point for running core and agent-side conformance tests. It dynamically loads test cases using `get_conformance_cases` and maps expected errors to Python exception types.

### Dart Implementation
The Dart SDK uses `package:test` for its conformance tests. `conformance_harness.dart` provides the core logic for loading and running YAML-defined test cases, including handling expected failures and skips. Specific test files like `catalog_schema_conformance_test.dart` and `functions_conformance_test.dart` then apply this harness to their respective YAML suites.

### TypeScript Implementation
The TypeScript agent SDK uses `vitest` for its conformance tests. `skill-conformance.test.ts` loads cases from `conformance/agent/skill.yaml` and dispatches them to specific handler functions based on the `action` field [typescript/agents/a2ui_agent/tests/conformance/skill-conformance.test.ts:155-174](). It uses `loadCases` and `classify` from `loader.ts` to manage test execution and known failures [typescript/agents/a2ui_agent/tests/conformance/skill-conformance.test.ts:33-34]().

## Adding New Test Cases

To add a new conformance test:
1.  **Select a Suite**: Choose or create a YAML file in `conformance/` that aligns with the component or feature being tested.
2.  **Define Action**: Use an allowed action from the `conformance_schema.json` (e.g., `parse_expression_template`, `process_messages`, `evaluate_function`, `from_format`, `accessibility_check`). The schema defines all possible actions and their associated properties [conformance/conformance_schema.json:47-105]().
3.  **Set Input/Expect**: Provide the raw input (e.g., expression string, A2UI JSON payload, LLM output) and the expected output or error (`expect` or `expectError`).

Example Expression Test:
```yaml
- name: test_simple_path_expression
  description: Verifies a basic path expression resolves correctly.
  action: parse_expression_template
  input: "Hello, {/user/name}!"
  expect:
    - "Hello, "
    - {path: "/user/name"}
    - "!"
```
Sources: [conformance/core/expressions.yaml:15-21]()

---

# Page: Sample Applications

# Sample Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gemini/README.md](.gemini/README.md)
- [.gemini/config.yaml](.gemini/config.yaml)
- [.gemini/settings.json](.gemini/settings.json)
- [.gemini/styleguide.md](.gemini/styleguide.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [analysis_options.yaml](analysis_options.yaml)
- [samples/README.md](samples/README.md)
- [samples/agent/adk/restaurant_finder/README.md](samples/agent/adk/restaurant_finder/README.md)
- [samples/client/angular/README.md](samples/client/angular/README.md)
- [samples/client/angular/package.json](samples/client/angular/package.json)
- [samples/client/flutter/restaurant_finder/README.md](samples/client/flutter/restaurant_finder/README.md)
- [samples/client/flutter/restaurant_finder/app/lib/main.dart](samples/client/flutter/restaurant_finder/app/lib/main.dart)
- [samples/client/flutter/restaurant_finder/app/test/widget_test.dart](samples/client/flutter/restaurant_finder/app/test/widget_test.dart)
- [samples/client/flutter/restaurant_finder/e2e_test/test/session_test.dart](samples/client/flutter/restaurant_finder/e2e_test/test/session_test.dart)
- [samples/client/lit/shell/README.md](samples/client/lit/shell/README.md)
- [samples/community/README.md](samples/community/README.md)
- [samples/community/client/angular/projects/orchestrator/README.md](samples/community/client/angular/projects/orchestrator/README.md)
- [samples/community/mcp/a2ui-kanban/.gitignore](samples/community/mcp/a2ui-kanban/.gitignore)
- [samples/community/mcp/a2ui-kanban/README.md](samples/community/mcp/a2ui-kanban/README.md)
- [samples/community/mcp/a2ui-kanban/agent/.env.example](samples/community/mcp/a2ui-kanban/agent/.env.example)
- [samples/community/mcp/a2ui-kanban/agent/__init__.py](samples/community/mcp/a2ui-kanban/agent/__init__.py)
- [samples/community/mcp/a2ui-kanban/agent/__main__.py](samples/community/mcp/a2ui-kanban/agent/__main__.py)
- [samples/community/mcp/a2ui-kanban/agent/a2ui_messages.py](samples/community/mcp/a2ui-kanban/agent/a2ui_messages.py)
- [samples/community/mcp/a2ui-kanban/agent/agent.py](samples/community/mcp/a2ui-kanban/agent/agent.py)

</details>



The `samples/` directory provides a comprehensive set of reference implementations demonstrating the A2UI protocol across various agent frameworks and client technologies. These samples serve as both functional demos and integration templates for developers.

The samples are categorized into three primary domains:
1.  **Agent Samples**: Implementations using the Python Agent Development Kit (ADK).
2.  **Client Samples**: Frontend implementations in Angular, Lit, React, and Flutter.
3.  **MCP Integration Samples**: Specialized patterns for Model Context Protocol (MCP) interoperability.

### Sample Ecosystem Overview

The following diagram illustrates how the sample agents and clients interact through the A2A (Agent-to-Agent) protocol and A2UI extensions.

**A2UI Sample Connectivity Map**
```mermaid
graph TD
    subgraph "Client_Space[Renderers]"
        Angular_Shell["Angular Shell (samples/client/angular)"] -->|X-A2A-Extensions| A2A_Middleware["A2A Middleware"]
        Lit_Shell["Lit Shell (samples/client/lit/shell)"] -->|JSON-RPC| A2A_Middleware
        Flutter_App["Flutter App (samples/client/flutter/restaurant_finder)"] -->|Direct_A2A| A2A_Middleware
    end

    subgraph "Agent_Space[ADK]"
        A2A_Middleware --> RestaurantAgentExecutor["RestaurantAgentExecutor"]
        RestaurantAgentExecutor --> RestaurantAgent["RestaurantAgent (samples/agent/adk/restaurant_finder)"]
        RestaurantAgent -->|TransportFormat| BasicCatalog["BasicCatalog"]
    end

    subgraph "External_Services"
        RestaurantAgent --> Gemini_LLM["Gemini LLM"]
        RestaurantAgent -->|get_restaurants| Restaurant_Database["Restaurant Database"]
    end
```
Sources: [samples/agent/adk/restaurant_finder/README.md:1-68](), [samples/client/lit/shell/README.md:1-46]()

---

## Agent Samples (ADK)

The agent samples demonstrate how to use the `a2ui` Python packages and the Google ADK to build conversational agents that can emit dynamic UI. The primary example is the `restaurant_finder` agent.

*   **Restaurant Finder**: A reference implementation using `RestaurantAgent` and `RestaurantAgentExecutor` to handle restaurant searches and table reservations [samples/agent/adk/restaurant_finder/README.md:3](). It utilizes `TransportFormat` to manage system prompts and catalog validation. This sample is featured in the A2UI Quickstart guide [samples/agent/adk/restaurant_finder/README.md:5]().
*   **Prompt Engineering**: Demonstrates the `prompt_builder.py` logic, which uses `ROLE_DESCRIPTION` and `UI_DESCRIPTION` to guide the LLM in generating valid A2UI JSON.
*   **Custom Components**: An example showing how to extend the standard catalog with bespoke UI elements.
*   **Validation**: The `test_sample_examples_validation.py` suite ensures that all sample JSON examples conform to the A2UI schema using `A2uiValidator`.

For details, see [Agent Samples (ADK)](#6.1).

---

## Client Samples (Web & Flutter)

A2UI provides shell implementations for major web frameworks and Flutter, demonstrating how to process A2UI messages and render components.

### Web Clients
The web samples utilize `@a2ui/web_core` and specific renderer packages to display the agent's UI. The `restaurant_finder` example is available across multiple web frameworks.

| Client | Key Features | Location |
| :--- | :--- | :--- |
| **Angular** | Multi-project workspace (Restaurant, Orchestrator, Gallery, File Upload, A2A Chat Canvas) [samples/client/angular/package.json:22-49]() | `samples/client/angular` |
| **Lit** | Lightweight shell, uses `yarn dev` for local serving [samples/client/lit/shell/README.md:32]() | `samples/client/lit/shell` |
| **React** | Parity-tested components and shell implementation | `samples/client/react/shell` |

Sources: [samples/README.md:14-21](), [samples/client/lit/shell/README.md:1-46](), [samples/client/angular/package.json:22-49]()

### Flutter Clients
The Flutter samples (e.g., `restaurant_finder`, `Simple Chat`, and `Verdure`) demonstrate mobile and cross-platform Gen UI capabilities using the `genui` and `genui_a2a` packages. These include E2E tests to verify AI connectivity [samples/README.md:16, 18](). The `restaurant finder, Flutter renderer` is a common VS Code launch configuration [samples/client/flutter/restaurant_finder/README.md:10]().

For details, see [Client Samples (Web & Flutter)](#6.2).

---

## MCP Integration Samples

The MCP (Model Context Protocol) samples explore how A2UI can be used within the MCP ecosystem to provide rich interfaces for MCP tools and servers. This includes patterns for wrapping A2UI messages within MCP JSON-RPC notifications and secure isolation models.

For details, see [MCP Integration Samples](#6.3).

---

## Technical Configuration

Most samples require an environment configuration to connect to LLM providers (like Gemini) via the `GEMINI_API_KEY` environment variable [samples/agent/adk/restaurant_finder/README.md:28-29](). VS Code launch configurations are provided for easy execution of common sample combinations, such as the `restaurant finder, Python agent` and `restaurant finder, Lit renderer` [.vscode/launch.json:8-31]().

**Sample Execution Context**
```mermaid
sequenceDiagram
    participant Dev[Developer]
    participant Shell[Client Shell]
    participant Executor[RestaurantAgentExecutor]
    participant Agent[RestaurantAgent]
    participant LLM[Gemini API]

    Dev->>Agent: "uv run ." (via launch.json)
    Dev->>Shell: "yarn start restaurant" (Angular example)
    Shell->>Executor: "execute(RequestContext)"
    Executor->>Agent: "stream(query, ui_version)"
    Agent->>LLM: "Gemini(model_name).generate_content"
    LLM-->>Agent: "A2UI JSON Response"
    Agent-->>Shell: "AsyncIterable[dict]"
```
Sources: [samples/agent/adk/restaurant_finder/README.md:15-30](), [samples/client/angular/README.md:42-43](), [.vscode/launch.json:8-31]()

### Maintenance Status
Samples are divided into "Maintained" and "Community" tiers. Maintained samples are subject to E2E testing (e.g., `restaurant_finder` in Flutter) and regular updates [samples/README.md:5-21](). Community samples are self-contained and depend on published packages rather than the monorepo workspace [samples/community/README.md:1-7](). The `samples/community` folder contains code that is not actively maintained and is intended to be moved to its own repository [samples/community/README.md:17]().

Sources: [samples/README.md:1-69](), [samples/community/README.md:1-17]()

---

# Page: Agent Samples (ADK)

# Agent Samples (ADK)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/public/concepts/actions.md](docs/public/concepts/actions.md)
- [python/a2ui_agent/src/a2ui/inference_formats/direct_json/prompt_generator.py](python/a2ui_agent/src/a2ui/inference_formats/direct_json/prompt_generator.py)
- [python/a2ui_agent/src/a2ui/inference_formats/direct_json/schema_prompt.py](python/a2ui_agent/src/a2ui/inference_formats/direct_json/schema_prompt.py)
- [python/a2ui_agent/tests/skill/test_skill_generator.py](python/a2ui_agent/tests/skill/test_skill_generator.py)
- [python/a2ui_agent/tests/test_formats.py](python/a2ui_agent/tests/test_formats.py)
- [python/a2ui_agent/tests/test_schema_prompt.py](python/a2ui_agent/tests/test_schema_prompt.py)
- [samples/agent/adk/custom-components-example/__init__.py](samples/agent/adk/custom-components-example/__init__.py)
- [samples/agent/adk/custom-components-example/__main__.py](samples/agent/adk/custom-components-example/__main__.py)
- [samples/agent/adk/custom-components-example/agent.py](samples/agent/adk/custom-components-example/agent.py)
- [samples/agent/adk/custom-components-example/contact_data.json](samples/agent/adk/custom-components-example/contact_data.json)
- [samples/agent/adk/custom-components-example/examples/0.8/chart_node_click.json](samples/agent/adk/custom-components-example/examples/0.8/chart_node_click.json)
- [samples/agent/adk/custom-components-example/examples/0.8/contact_list.json](samples/agent/adk/custom-components-example/examples/0.8/contact_list.json)
- [samples/agent/adk/custom-components-example/prompt_builder.py](samples/agent/adk/custom-components-example/prompt_builder.py)
- [samples/agent/adk/restaurant_finder/__main__.py](samples/agent/adk/restaurant_finder/__main__.py)
- [samples/agent/adk/restaurant_finder/agent.py](samples/agent/adk/restaurant_finder/agent.py)
- [samples/agent/adk/restaurant_finder/agent_executor.py](samples/agent/adk/restaurant_finder/agent_executor.py)
- [samples/agent/adk/restaurant_finder/examples/0.8/single_column_list.json](samples/agent/adk/restaurant_finder/examples/0.8/single_column_list.json)
- [samples/agent/adk/restaurant_finder/examples/0.8/two_column_list.json](samples/agent/adk/restaurant_finder/examples/0.8/two_column_list.json)
- [samples/agent/adk/restaurant_finder/prompt_builder.py](samples/agent/adk/restaurant_finder/prompt_builder.py)
- [samples/agent/adk/tests/test_agents_stream.py](samples/agent/adk/tests/test_agents_stream.py)
- [samples/agent/adk/tests/test_examples_validation.py](samples/agent/adk/tests/test_examples_validation.py)
- [samples/client/flutter/restaurant_finder/e2e_test/test/test_infra/shell_utils.dart](samples/client/flutter/restaurant_finder/e2e_test/test/test_infra/shell_utils.dart)
- [samples/community/agent/adk/file_upload_summarizer/README.md](samples/community/agent/adk/file_upload_summarizer/README.md)
- [samples/community/agent/adk/file_upload_summarizer/__main__.py](samples/community/agent/adk/file_upload_summarizer/__main__.py)
- [samples/community/agent/adk/file_upload_summarizer/agent.py](samples/community/agent/adk/file_upload_summarizer/agent.py)
- [samples/community/agent/adk/file_upload_summarizer/agent_executor.py](samples/community/agent/adk/file_upload_summarizer/agent_executor.py)
- [samples/community/agent/adk/file_upload_summarizer/tools.py](samples/community/agent/adk/file_upload_summarizer/tools.py)
- [samples/community/agent/adk/gemini_enterprise/v0_8/agent_engine/agent.py](samples/community/agent/adk/gemini_enterprise/v0_8/agent_engine/agent.py)
- [samples/community/agent/adk/gemini_enterprise/v0_8/agent_engine/examples/0.8/contact_list.json](samples/community/agent/adk/gemini_enterprise/v0_8/agent_engine/examples/0.8/contact_list.json)
- [samples/community/agent/adk/gemini_enterprise/v0_8/agent_engine/prompt_builder.py](samples/community/agent/adk/gemini_enterprise/v0_8/agent_engine/prompt_builder.py)
- [samples/community/agent/adk/gemini_enterprise/v0_8/cloud_run/agent.py](samples/community/agent/adk/gemini_enterprise/v0_8/cloud_run/agent.py)
- [samples/community/agent/adk/gemini_enterprise/v0_8/cloud_run/examples/0.8/contact_list.json](samples/community/agent/adk/gemini_enterprise/v0_8/cloud_run/examples/0.8/contact_list.json)
- [samples/community/agent/adk/gemini_enterprise/v0_8/cloud_run/prompt_builder.py](samples/community/agent/adk/gemini_enterprise/v0_8/cloud_run/prompt_builder.py)
- [samples/community/agent/adk/gemini_enterprise/v0_9/agent.py](samples/community/agent/adk/gemini_enterprise/v0_9/agent.py)
- [samples/community/agent/adk/mcp_app_proxy/__main__.py](samples/community/agent/adk/mcp_app_proxy/__main__.py)
- [samples/community/agent/adk/mcp_app_proxy/agent.py](samples/community/agent/adk/mcp_app_proxy/agent.py)
- [samples/community/agent/adk/mcp_app_proxy/agent_executor.py](samples/community/agent/adk/mcp_app_proxy/agent_executor.py)
- [samples/community/agent/adk/mcp_app_proxy/pyproject.toml](samples/community/agent/adk/mcp_app_proxy/pyproject.toml)
- [samples/community/agent/adk/orchestrator/README.md](samples/community/agent/adk/orchestrator/README.md)
- [samples/community/agent/adk/orchestrator/__main__.py](samples/community/agent/adk/orchestrator/__main__.py)
- [samples/community/agent/adk/orchestrator/orchestrator_agent_executor.py](samples/community/agent/adk/orchestrator/orchestrator_agent_executor.py)
- [samples/community/agent/adk/orchestrator/pyproject.toml](samples/community/agent/adk/orchestrator/pyproject.toml)
- [samples/community/agent/adk/orchestrator/run_demo.sh](samples/community/agent/adk/orchestrator/run_demo.sh)
- [samples/community/agent/adk/orchestrator/subagent_front_desk.py](samples/community/agent/adk/orchestrator/subagent_front_desk.py)
- [samples/community/agent/adk/orchestrator/subagent_housekeeping.py](samples/community/agent/adk/orchestrator/subagent_housekeeping.py)
- [samples/community/agent/adk/orchestrator/subagent_maintenance.py](samples/community/agent/adk/orchestrator/subagent_maintenance.py)
- [samples/community/agent/adk/orchestrator/subagent_room_service.py](samples/community/agent/adk/orchestrator/subagent_room_service.py)
- [samples/community/agent/adk/orchestrator/test_orchestrator_agent_executor.py](samples/community/agent/adk/orchestrator/test_orchestrator_agent_executor.py)
- [samples/community/agent/adk/rizzcharts/python/agent.py](samples/community/agent/adk/rizzcharts/python/agent.py)
- [samples/community/agent/adk/rizzcharts/python/agent_executor.py](samples/community/agent/adk/rizzcharts/python/agent_executor.py)
- [samples/community/agent/adk/rizzcharts/python/pyproject.toml](samples/community/agent/adk/rizzcharts/python/pyproject.toml)
- [samples/community/client/angular/projects/file_upload/fileupload_component_design.md](samples/community/client/angular/projects/file_upload/fileupload_component_design.md)
- [samples/community/client/angular/projects/file_upload/src/app/app.config.ts](samples/community/client/angular/projects/file_upload/src/app/app.config.ts)
- [samples/community/client/angular/projects/file_upload/src/app/app.ng.html](samples/community/client/angular/projects/file_upload/src/app/app.ng.html)
- [samples/community/client/angular/projects/file_upload/src/components/file-upload/file-upload.ng.html](samples/community/client/angular/projects/file_upload/src/components/file-upload/file-upload.ng.html)
- [samples/community/client/angular/projects/file_upload/src/components/file-upload/file-upload.ts](samples/community/client/angular/projects/file_upload/src/components/file-upload/file-upload.ts)

</details>



This page documents the reference agent implementations built using the **Agent Development Kit (ADK)** and the **A2UI Python SDK**. These samples demonstrate how to integrate A2UI into agentic workflows, including prompt engineering, multi-agent coordination, custom component catalogs, and deployment to enterprise environments.

## Restaurant Finder
The `restaurant_finder` is the primary reference sample. It demonstrates a complete end-to-end flow: searching for restaurants, displaying results in a rich list, and providing a multi-step booking form.

### Implementation Details
The agent is implemented in `RestaurantAgent` [samples/agent/adk/restaurant_finder/agent.py:61-62](). It manages multiple `ProtocolVersion` instances to support both v0.8 and v0.9 protocols simultaneously [samples/agent/adk/restaurant_finder/agent.py:79-83]().

*   **Prompt Construction**: The `LlmAgent` instruction is generated via `processor.prompt_snippet` [samples/agent/adk/restaurant_finder/agent.py:185](). This injects the JSON schema and UI descriptions (defined in `prompt_builder.py`) directly into the LLM's system instructions [samples/agent/adk/restaurant_finder/agent.py:175-185](). The `A2uiInstruction` class is used to wrap the prompt parts and the `A2uiRequestProcessor` [samples/agent/adk/restaurant_finder/agent.py:183-186]().
*   **Execution Flow**: The `RestaurantAgentExecutor` handles the A2A request lifecycle. It identifies incoming UI events (like `book_restaurant` or `submit_booking`) from the `DataPart` of a message [samples/agent/adk/restaurant_finder/agent_executor.py:83-95]() and translates them into natural language queries for the LLM [samples/agent/adk/restaurant_finder/agent_executor.py:110-128]().
*   **Streaming**: It uses `stream_response_to_parts` to yield UI updates as they are parsed from the LLM's raw text stream [samples/agent/adk/restaurant_finder/agent.py:41]().

### Data Flow: User Action to Agent Response
The following diagram bridges the natural language intent with the specific code entities involved in processing a restaurant booking.

**Diagram: Restaurant Booking Data Flow**
```mermaid
sequenceDiagram
    participant C as "Client (Angular/Lit)"
    participant E as "RestaurantAgentExecutor"
    participant A as "RestaurantAgent"
    participant L as "LLM (Gemini)"

    C->>E: "POST / (DataPart: name='book_restaurant')"
    Note over E: "execute() [samples/agent/adk/restaurant_finder/agent_executor.py:46-51]"
    E->>E: "try_activate_a2ui_extension() [samples/agent/adk/restaurant_finder/agent_executor.py:59-60]"
    E->>A: "stream(query='USER_WANTS_TO_BOOK...') [samples/agent/adk/restaurant_finder/agent_executor.py:142-145]"
    A->>L: "LlmAgent invocation [samples/agent/adk/restaurant_finder/agent.py:162-186]"
    L-->>A: "Stream: '<a2ui-json>... JSON ...</a2ui-json>'"
    A->>A: "stream_response_to_parts() [a2ui.a2a:41]"
    A-->>E: "AsyncIterable[dict]"
    E-->>C: "A2A Task Update (DataPart: UI JSON)"
```
**Sources:** [samples/agent/adk/restaurant_finder/agent.py:61-191](), [samples/agent/adk/restaurant_finder/agent_executor.py:40-189]()

---

## Orchestrator (Multi-Agent Coordination)
The `orchestrator` acts as a router that delegates user requests to specialized subagents (e.g., Room Service or Maintenance) [samples/community/agent/adk/orchestrator/pyproject.toml:18-19]().

*   **Routing Logic**: The orchestrator uses an `A2uiSubagentMap` to track which subagent owns which UI surface. It can programmatically route client events to subagents by inspecting the `surfaceId` in the `action` or `error` payload [samples/community/agent/adk/orchestrator/orchestrator_agent_executor.py:160-171]().
*   **Metadata Interception**: The `A2UIMetadataInterceptor` adds A2UI client capabilities to remote agent message metadata and performs **Data Model Stripping** via `strip_unowned_surfaces_from_data_model` to prevent data leakage between subagents [samples/community/agent/adk/orchestrator/orchestrator_agent_executor.py:85-137]().
*   **A2A Proxying**: It ensures the `HTTP_EXTENSION_HEADER` (X-A2A-Extensions) is passed through to enable A2UI support in the downstream expert agents [samples/community/agent/adk/orchestrator/orchestrator_agent_executor.py:106-109]().

**Sources:** [samples/community/agent/adk/orchestrator/orchestrator_agent_executor.py:85-173]()

---

## Rizzcharts (Custom Catalogs)
The `rizzcharts` sample demonstrates how to extend A2UI beyond the `BasicCatalog` by defining custom components for maps and charts.

*   **Multi-Language Support**: Implementations are provided in **Python**, **Kotlin**, and **Java** [samples/community/agent/adk/rizzcharts/python/pyproject.toml:16-18]().
*   **Catalog Definition**: Uses custom catalog configurations to allow the LLM to generate domain-specific chart components. The `RIZZCHARTS_CATALOG_URI` constant points to the catalog definition [samples/community/agent/adk/rizzcharts/python/agent.py:46]().
*   **Tool Usage**: The agent uses a `SendA2uiToClientToolset` to send A2UI JSON payloads to the client [samples/community/agent/adk/rizzcharts/python/agent.py:21]().

**Sources:** [samples/community/agent/adk/rizzcharts/python/pyproject.toml:15-31](), [samples/community/agent/adk/rizzcharts/python/agent.py:21-46]()

---

## MCP App Proxy
The `mcp_app_proxy` demonstrates integrating **Model Context Protocol (MCP)** tools with A2UI. It allows an agent to serve external applications within an A2UI `McpApp` component [samples/community/agent/adk/mcp_app_proxy/pyproject.toml:16-18]().

*   **Tool-Driven UI**: The agent proxies requests to an MCP server, converting MCP tool outputs into A2UI JSON structures [samples/community/agent/adk/mcp_app_proxy/agent.py:37]().
*   **Action Handling**: User interactions within the proxied app are sent back to the agent as `ClientEvent` payloads. The agent's `ROLE_DESCRIPTION` and `WORKFLOW_DESCRIPTION` explicitly guide the LLM to use specific tools for different MCP app interactions [samples/community/agent/adk/mcp_app_proxy/agent.py:42-64]().

**Sources:** [samples/community/agent/adk/mcp_app_proxy/pyproject.toml:15-46](), [samples/community/agent/adk/mcp_app_proxy/agent.py:37-64]()

---

## Gemini Enterprise Deployments
These samples show how to deploy A2UI agents to Google Cloud infrastructure for use with Gemini Enterprise.

### Cloud Run Deployment
The `cloud_run` sample provides a containerized service implementation.
*   **Registration**: Specify support for the A2UI extension in the agent configuration to enable rich UI rendering in the Gemini Enterprise console.
*   **Catalog**: Uses a composite catalog that includes Material, Basic, and Gemini Enterprise custom components [samples/community/agent/adk/gemini_enterprise/v0_9/agent.py:58-67]().

**Sources:** [samples/community/agent/adk/gemini_enterprise/v0_8/cloud_run/agent.py](), [samples/community/agent/adk/gemini_enterprise/v0_9/agent.py:58-67]()

---

## Custom Components Example
The `custom-components-example` serves as a template for developers wanting to implement specialized UI elements not found in the `BasicCatalog` [samples/agent/adk/custom-components-example/pyproject.toml:16-18]().

*   **Agent Configuration**: Uses `A2uiGenerator` with `accepts_inline_catalogs=True` to allow the LLM to define components on-the-fly [samples/agent/adk/custom-components-example/agent.py:179]().
*   **Schema Modification**: The `_renderer_capabilities` function handles client capabilities negotiation, including `supportedCatalogIds` [samples/agent/adk/custom-components-example/agent.py:61-95]().
*   **Prompt Engineering**: The `prompt_builder.py` defines `ROLE_DESCRIPTION`, `WORKFLOW_DESCRIPTION`, and `UI_DESCRIPTION` to guide the LLM in generating UI with custom components [samples/agent/adk/custom-components-example/prompt_builder.py:22-45]().

**Sources:** [samples/agent/adk/custom-components-example/agent.py:58-179](), [samples/agent/adk/custom-components-example/pyproject.toml:1-49](), [samples/agent/adk/custom-components-example/prompt_builder.py:22-45]()

---

## File Upload Summarizer
The `file_upload_summarizer` agent demonstrates how to handle file uploads and process them using an LLM to generate a summary.

*   **A2UI Event Conversion**: The `A2uiEventConverter` is used in the `A2aAgentExecutor` configuration to process A2UI events, including those related to file uploads [samples/community/agent/adk/file_upload_summarizer/agent_executor.py:48-49]().
*   **Session State Management**: The `_prepare_session` method in `FileUploadSummarizerAgentExecutor` sets up the session state, including activating the A2UI extension and storing client capabilities and active catalogs [samples/community/agent/adk/file_upload_summarizer/agent_executor.py:54-94]().
*   **Tool Usage**: The agent uses tools like `summarize_document` to process uploaded files [samples/community/agent/adk/file_upload_summarizer/tools.py]().

**Sources:** [samples/community/agent/adk/file_upload_summarizer/agent_executor.py:36-94](), [samples/community/client/angular/projects/file_upload/src/components/file-upload/file-upload.ts](), [samples/community/agent/adk/file_upload_summarizer/tools.py]()

---

## Technical Entity Mapping

The following diagram maps high-level A2UI concepts to the specific Python classes and methods used in the ADK samples.

**Diagram: Entity Mapping (Natural Language to Code)**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Intent["'I want to book a table'"]
        UI_Update["Rendered Form"]
        ClientCapabilities["Client Renderer Capabilities"]
    end

    subgraph "Code Entity Space (Python ADK)"
        A2uiGenerator["A2uiGenerator [a2ui.processor]"]
        A2uiRequestProcessor["A2uiRequestProcessor [a2ui.processor]"]
        LlmAgent["LlmAgent [google.adk.agents.llm_agent]"]
        RestaurantAgentExecutor["RestaurantAgentExecutor.execute() [samples/agent/adk/restaurant_finder/agent_executor.py]"]
        StreamResponseToParts["stream_response_to_parts() [a2ui.a2a]"]
        A2uiInstruction["A2uiInstruction [a2ui.adk]"]
    end

    Intent --> RestaurantAgentExecutor
    ClientCapabilities --> A2uiGenerator
    A2uiGenerator -- "create_processor()" --> A2uiRequestProcessor
    A2uiRequestProcessor -- "prompt_snippet" --> A2uiInstruction
    A2uiInstruction -- "instruction" --> LlmAgent
    LlmAgent -- "Generates A2UI JSON" --> StreamResponseToParts
    StreamResponseToParts --> UI_Update
    RestaurantAgentExecutor --> LlmAgent
    RestaurantAgentExecutor --> StreamResponseToParts
```
**Sources:** [samples/agent/adk/restaurant_finder/agent.py:94-106](), [samples/agent/adk/restaurant_finder/agent_executor.py:46-185](), [python/a2ui_agent/agent_development.md:30-56](), [samples/agent/adk/restaurant_finder/prompt_builder.py:69-76](), [samples/agent/adk/restaurant_finder/agent.py:183-186]()

---

## Summary of Sample Capabilities

| Sample | Protocol | Catalog | Key Features |
| :--- | :--- | :--- | :--- |
| `restaurant_finder` | v0.8, v0.9 | Basic | Multi-step forms, Tool use, Streaming |
| `orchestrator` | v0.9 | Basic | Subagent routing, Data model stripping |
| `rizzcharts` | v0.8, v0.9 | Custom | Maps, Charts, Polyglot support |
| `mcp_app_proxy` | v0.8, v0.9 | Custom | MCP integration, `McpApp` component |
| `custom-components-example`| v0.8, v0.9 | Inline | Dynamic schema injection, `OrgChart` |
| `file_upload_summarizer` | v0.8, v0.9 | Basic | File upload handling, Document summarization |
| `gemini_enterprise` | v0.8, v0.9 | Basic, Material, Gemini Enterprise | Cloud Run deployment, Enterprise integration |

**Sources:** [samples/agent/adk/restaurant_finder/agent.py:79](), [samples/community/agent/adk/orchestrator/orchestrator_agent_executor.py:55](), [samples/agent/adk/custom-components-example/agent.py:123](), [samples/community/agent/adk/rizzcharts/python/agent.py:144](), [samples/community/agent/adk/mcp_app_proxy/agent.py:144](), [samples/community/agent/adk/file_upload_summarizer/agent_executor.py:61](), [samples/community/agent/adk/gemini_enterprise/v0_9/agent.py](), [samples/community/agent/adk/gemini_enterprise/v0_8/cloud_run/agent.py]()

---

# Page: Client Samples (Web & Flutter)

# Client Samples (Web & Flutter)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dart/a2ui_agent/e2e_test/README.md](dart/a2ui_agent/e2e_test/README.md)
- [dart/a2ui_agent/e2e_test/pubspec.yaml](dart/a2ui_agent/e2e_test/pubspec.yaml)
- [dart/a2ui_agent/e2e_test/test/direct_json_turn_test.dart](dart/a2ui_agent/e2e_test/test/direct_json_turn_test.dart)
- [dart/a2ui_agent/e2e_test/test/express_turn_test.dart](dart/a2ui_agent/e2e_test/test/express_turn_test.dart)
- [dart/a2ui_agent/e2e_test/test/test_infra/ai_client.dart](dart/a2ui_agent/e2e_test/test/test_infra/ai_client.dart)
- [docs/scripts/README.md](docs/scripts/README.md)
- [docs/scripts/convert_docs.py](docs/scripts/convert_docs.py)
- [docs/scripts/test_convert_docs.py](docs/scripts/test_convert_docs.py)
- [samples/client/angular/projects/restaurant/public/hero.png](samples/client/angular/projects/restaurant/public/hero.png)
- [samples/client/angular/projects/restaurant/src/app/app.css](samples/client/angular/projects/restaurant/src/app/app.css)
- [samples/client/angular/projects/restaurant/src/app/app.html](samples/client/angular/projects/restaurant/src/app/app.html)
- [samples/client/angular/projects/restaurant/src/app/app.ts](samples/client/angular/projects/restaurant/src/app/app.ts)
- [samples/client/angular/projects/restaurant/src/app/client.ts](samples/client/angular/projects/restaurant/src/app/client.ts)
- [samples/client/angular/projects/restaurant/src/app/theme.ts](samples/client/angular/projects/restaurant/src/app/theme.ts)
- [samples/client/angular/projects/restaurant/src/index.html](samples/client/angular/projects/restaurant/src/index.html)
- [samples/client/angular/projects/restaurant/src/restaurant-theme.css](samples/client/angular/projects/restaurant/src/restaurant-theme.css)
- [samples/client/angular/projects/restaurant/src/server.ts](samples/client/angular/projects/restaurant/src/server.ts)
- [samples/client/angular/projects/restaurant/src/styles.css](samples/client/angular/projects/restaurant/src/styles.css)
- [samples/client/flutter/restaurant_finder/e2e_test/README.md](samples/client/flutter/restaurant_finder/e2e_test/README.md)
- [samples/client/flutter/restaurant_finder/e2e_test/pubspec.yaml](samples/client/flutter/restaurant_finder/e2e_test/pubspec.yaml)
- [samples/client/flutter/restaurant_finder/e2e_test/test/infra_test.dart](samples/client/flutter/restaurant_finder/e2e_test/test/infra_test.dart)
- [samples/client/flutter/restaurant_finder/e2e_test/test/test_infra/ai_client.dart](samples/client/flutter/restaurant_finder/e2e_test/test/test_infra/ai_client.dart)
- [samples/client/lit/package.json](samples/client/lit/package.json)
- [samples/client/lit/shell/app.ts](samples/client/lit/shell/app.ts)
- [samples/client/lit/shell/client.ts](samples/client/lit/shell/client.ts)
- [samples/client/lit/shell/middleware/a2a.ts](samples/client/lit/shell/middleware/a2a.ts)
- [samples/client/lit/shell/package.json](samples/client/lit/shell/package.json)
- [samples/client/lit/shell/tests/smoke-test.spec.ts](samples/client/lit/shell/tests/smoke-test.spec.ts)
- [samples/client/lit/shell/tsconfig.json](samples/client/lit/shell/tsconfig.json)
- [samples/client/lit/shell/ui/snackbar.ts](samples/client/lit/shell/ui/snackbar.ts)
- [samples/client/react/shell/middleware/a2a.ts](samples/client/react/shell/middleware/a2a.ts)
- [samples/community/client/angular/projects/a2a-chat-canvas/README.md](samples/community/client/angular/projects/a2a-chat-canvas/README.md)
- [samples/community/client/angular/projects/a2a-chat-canvas/src/lib/a2a-renderer/catalog/a2ui-data-part/a2ui-data-part.html](samples/community/client/angular/projects/a2a-chat-canvas/src/lib/a2a-renderer/catalog/a2ui-data-part/a2ui-data-part.html)
- [samples/community/client/angular/projects/a2a-chat-canvas/src/lib/a2a-renderer/catalog/a2ui-data-part/a2ui-data-part.ts](samples/community/client/angular/projects/a2a-chat-canvas/src/lib/a2a-renderer/catalog/a2ui-data-part/a2ui-data-part.ts)
- [samples/community/client/angular/projects/a2a-chat-canvas/src/lib/a2a-renderer/catalog/a2ui-data-part/resolver.ts](samples/community/client/angular/projects/a2a-chat-canvas/src/lib/a2a-renderer/catalog/a2ui-data-part/resolver.ts)
- [samples/community/client/angular/projects/a2a-chat-canvas/src/lib/config.ts](samples/community/client/angular/projects/a2a-chat-canvas/src/lib/config.ts)
- [samples/community/client/angular/projects/a2a-chat-canvas/src/lib/services/chat-service.ts](samples/community/client/angular/projects/a2a-chat-canvas/src/lib/services/chat-service.ts)
- [samples/community/client/angular/projects/file_upload/src/server.ts](samples/community/client/angular/projects/file_upload/src/server.ts)
- [samples/community/client/angular/projects/mcp_calculator/src/server.ts](samples/community/client/angular/projects/mcp_calculator/src/server.ts)

</details>





This page documents the reference client implementations for A2UI, demonstrating how to integrate the renderer libraries into various web frameworks (Angular, Lit, React) and Flutter. These samples serve as both demonstration apps and starting points for building production-grade agent-driven interfaces.

## Overview of Client Samples

The A2UI project provides a variety of samples categorized by framework and use case. These samples demonstrate core concepts like:
*   **Streaming Integration**: Handling real-time UI updates from agents using Server-Sent Events (SSE).
*   **Theming**: Implementing light/dark mode and brand-specific styles.
*   **Custom Components**: Extending the Basic Catalog with application-specific UI nodes.
*   **A2A Connectivity**: Connecting to agents via the Agent-to-Agent (A2A) protocol.

| Framework | Key Samples | Primary Purpose |
| :--- | :--- | :--- |
| **Angular** | `restaurant`, `orchestrator`, `rizzcharts`, `gallery`, `mcp_calculator`, `file_upload`, `a2a-chat-canvas` | Production-ready patterns using `@a2ui/angular`. |
| **Lit** | `shell` | Lightweight, web-component based implementations. |
| **React** | `shell` | Integration with React using `@a2ui/react`. |
| **Flutter** | `restaurant_finder` | Cross-platform mobile/desktop implementation using the GenUI SDK. |

Sources: [samples/client/lit/package.json:1-34](), [samples/client/lit/shell/package.json:1-105]()

---

## Angular Samples

The Angular samples are located in `samples/client/angular/projects/`. They utilize `@a2ui/angular` and demonstrate complex data binding and service-based architecture.

### Restaurant Finder (Angular)
This is the flagship demo. It connects to a Python-based ADK agent to search for restaurants.

*   **Client Service**: The `Client` class handles communication with the backend middleware at `/a2a`. It supports both standard JSON and `text/event-stream` (SSE) for streaming UI updates [samples/client/angular/projects/restaurant/src/app/client.ts:23-167]().
*   **Rendering**: Uses `A2uiRendererService` to process incoming messages [samples/client/angular/projects/restaurant/src/app/client.ts:24-24]().
*   **Server-Side Logic**: The `server.ts` file acts as an A2A proxy, fetching the `agent-card.json` [samples/client/angular/projects/restaurant/src/server.ts:221-221]() and negotiating extensions via `X-A2A-Extensions` headers [samples/client/angular/projects/restaurant/src/server.ts:214-214](). The `handleStreamingResponse` function manages Server-Sent Events (SSE) for real-time updates from the agent [samples/client/angular/projects/restaurant/src/server.ts:135-170]().

### A2A Chat Canvas
The `a2a-chat-canvas` project [samples/community/client/angular/projects/a2a-chat-canvas/README.md]() demonstrates a chat interface built with A2UI and A2A. It includes custom components for rendering A2UI data parts [samples/community/client/angular/projects/a2a-chat-canvas/src/lib/a2a-renderer/catalog/a2ui-data-part/a2ui-data-part.ts]() and a `ChatService` for managing conversation state and communication [samples/community/client/angular/projects/a2a-chat-canvas/src/lib/services/chat-service.ts]().

Sources: [samples/client/angular/projects/restaurant/src/server.ts:1-226](), [samples/client/angular/projects/restaurant/src/app/client.ts:1-167](), [samples/community/client/angular/projects/a2a-chat-canvas/README.md](), [samples/community/client/angular/projects/a2a-chat-canvas/src/lib/a2a-renderer/catalog/a2ui-data-part/a2ui-data-part.ts](), [samples/community/client/angular/projects/a2a-chat-canvas/src/lib/services/chat-service.ts]()

---

## Lit Samples

The Lit samples are found in `samples/client/lit/`. They emphasize the use of `ReactiveController` and Lit signals.

### Universal Shell
The `a2ui-shell` provides a flexible environment for testing different configurations and agents.

*   **Implementation**: The `A2UILayoutEditor` class extends `SignalWatcher(LitElement)` to reactively update when the underlying signals change [samples/client/lit/shell/app.ts:42-42]().
*   **Markdown Support**: Provides a `markdownRenderer` via `@lit/context` to components within the surface, utilizing `@a2ui/markdown-it` [samples/client/lit/shell/app.ts:43-46]().
*   **Configuration**: Supports switching between different agent configurations (e.g., `restaurant`, `local`) defined in `configs/configs.js` [samples/client/lit/shell/app.ts:34-37]().
*   **A2A Client**: The `A2UIClient` class in `client.ts` handles communication with the A2A agent, including setting the `X-A2A-Extensions` header for A2UI protocol negotiation [samples/client/lit/shell/client.ts:43-44](). It can send both text and A2UI JSON data as parts [samples/client/lit/shell/client.ts:51-81]().

### Data Flow: User Query to UI Update

**Sequence: Client-to-Agent Communication**

```mermaid
sequenceDiagram
    participant U as "User (Browser)"
    participant S as "A2UILayoutEditor (a2ui-shell)"
    participant C as "A2UIClient (client.ts)"
    participant M as "Express Middleware (server.ts)"
    participant A as "Agent (restaurant_finder)"

    U->>S: "Enter Query"
    S->>C: "send(query)"
    C->>M: "POST /a2a {message: {parts: [{kind: 'text', text: query}]}}"
    M->>A: "A2A sendMessageStream"
    A-->>M: "SSE: Part (kind: 'data', metadata: 'application/a2ui+json')"
    M-->>C: "SSE: {parts: [...]}"
    C->>S: "Return A2UI messages"
    S->>U: "Render Surface via SignalWatcher"
```

Sources: [samples/client/lit/shell/app.ts:17-100](), [samples/client/angular/projects/restaurant/src/server.ts:43-133](), [samples/client/lit/shell/client.ts:51-114](), [samples/client/lit/shell/client.ts:43-44]()

---

## React Shell

The React sample (`samples/client/react/shell`) demonstrates how to wrap the A2UI renderer logic in a React-idiomatic way.

*   **Renderer Integration**: Uses `@a2ui/react` to map protocol nodes to React components.
*   **A2A Middleware**: Includes a middleware layer to handle the A2A protocol handshake and extension negotiation.
*   **Mock Data**: Includes `restaurantMessages.ts` for testing UI rendering without a live agent.

Sources: [samples/client/lit/package.json:25-33]() (indirectly, as React shell would use similar dependencies)

---

## Flutter (GenUI SDK)

Flutter integration provides native A2UI rendering across mobile, desktop, and web.

*   **Project**: Located in `samples/client/flutter/restaurant_finder/`.
*   **Functionality**: Implements a restaurant finder UI that consumes A2UI protocol messages from a backend agent.
*   **End-to-End Tests**: The `e2e_test` directory contains infrastructure tests to verify API key loading, AI client communication, and the ability to start the `restaurant_finder` application [samples/client/flutter/restaurant_finder/e2e_test/test/infra_test.dart:24-47](). The `AiClient` class [samples/client/flutter/restaurant_finder/e2e_test/test/test_infra/ai_client.dart:26-38]() and `DartanticAiClient` implementation [samples/client/flutter/restaurant_finder/e2e_test/test/test_infra/ai_client.dart:41-87]() are used to interact with the Gemini model. The `modelTest` function [samples/client/flutter/restaurant_finder/e2e_test/test/test_infra/ai_client.dart:114-127]() handles skipping tests if the model is unavailable.

Sources: [samples/client/flutter/restaurant_finder/e2e_test/test/infra_test.dart:1-48](), [samples/client/flutter/restaurant_finder/e2e_test/test/test_infra/ai_client.dart:26-38](), [samples/client/flutter/restaurant_finder/e2e_test/test/test_infra/ai_client.dart:41-87](), [samples/client/flutter/restaurant_finder/e2e_test/test/test_infra/ai_client.dart:114-127]()

---

## Code Entity Mapping: Client Architecture

The following diagram maps high-level system concepts to specific code entities within the client samples.

**Diagram: Code Entity Association**

```mermaid
graph TD
    subgraph "Framework Layer"
        ANG["A2uiRendererService (Angular)"]
        LIT["A2UILayoutEditor (Lit Shell)"]
        REA["App.tsx (React Shell)"]
        FLUTTER["A2uiSurface (Flutter)"]
    end

    subgraph "Transport Layer"
        A2AC["A2AClient (@a2a-js/sdk)"]
        HSR["handleStreamingResponse (Angular server.ts)"]
        CLI_ANG["Client (Angular Service)"]
        CLI_LIT["A2UIClient (Lit client.ts)"]
    end

    subgraph "Protocol Logic"
        MP["MessageProcessor (@a2ui/web_core)"]
        V09["v0_9 (Namespace in @a2ui/web_core)"]
    end

    ANG -- "uses" --> MP
    LIT -- "imports" --> V09
    LIT -- "uses" --> CLI_LIT
    REA -- "uses" --> CLI_ANG (conceptual)
    FLUTTER -- "uses" --> MP (via Dart SDK)

    CLI_ANG -- "calls" --> HSR
    CLI_LIT -- "calls" --> A2AC
    HSR -- "uses" --> A2AC

    MP -- "processes" --> V09

    style ANG stroke-width:2px
    style LIT stroke-width:2px
    style REA stroke-width:2px
    style FLUTTER stroke-width:2px
```

Sources: [samples/client/angular/projects/restaurant/src/app/client.ts:17-24](), [samples/client/lit/shell/app.ts:26-31](), [samples/client/angular/projects/restaurant/src/server.ts:135-170](), [samples/client/lit/shell/client.ts:22-49]()

---

## Configuration and Theming

Clients configure their connection and visual style through environment variables and CSS.

### Connecting to an Agent
The samples typically connect to a local agent via a middleware proxy.
1.  **Agent Discovery**: Fetching the `agent-card.json` from the agent server [samples/client/angular/projects/restaurant/src/server.ts:221-221]().
2.  **Extension Negotiation**: Adding the `X-A2A-Extensions` header to specify protocol version `v0.9` [samples/client/angular/projects/restaurant/src/server.ts:214-214](), also seen in Lit client [samples/client/lit/shell/client.ts:43-44]().
3.  **Streaming**: Enabled by default via the `ENABLE_STREAMING` environment variable [samples/client/angular/projects/restaurant/src/server.ts:33-33]().

### Theming Implementation
A2UI uses CSS Custom Properties (variables) for framework-agnostic theming.
*   **Lit Shell**: Uses specific configurations for different apps defined in `samples/client/lit/shell/configs/` [samples/client/lit/shell/configs/restaurant.ts](). The `app.ts` defines global styles and handles theme toggling [samples/client/lit/shell/app.ts:75-232]().
*   **Angular**: Uses global styles and component-specific CSS to skin the basic catalog [samples/client/angular/projects/restaurant/src/styles.css](), with a dedicated `restaurant-theme.css` [samples/client/angular/projects/restaurant/src/restaurant-theme.css]().

Sources: [samples/client/angular/projects/restaurant/src/server.ts:212-226](), [samples/client/lit/shell/app.ts:75-232](), [samples/client/angular/projects/restaurant/src/server.ts:33-33](), [samples/client/lit/shell/client.ts:43-44](), [samples/client/lit/shell/configs/restaurant.ts](), [samples/client/angular/projects/restaurant/src/styles.css](), [samples/client/angular/projects/restaurant/src/restaurant-theme.css]()

---

# Page: MCP Integration Samples

# MCP Integration Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [catalogs/mcp/README.md](catalogs/mcp/README.md)
- [docs/public/guides/mcp-apps-in-a2ui.md](docs/public/guides/mcp-apps-in-a2ui.md)
- [package.json](package.json)
- [samples/client/shared/mcp_apps_inner_iframe/README.md](samples/client/shared/mcp_apps_inner_iframe/README.md)
- [samples/client/shared/mcp_apps_inner_iframe/sandbox.ts](samples/client/shared/mcp_apps_inner_iframe/sandbox.ts)
- [samples/community/agent/adk/mcp_app_proxy/catalogs/0.8/mcp_app_catalog.json](samples/community/agent/adk/mcp_app_proxy/catalogs/0.8/mcp_app_catalog.json)
- [samples/community/agent/adk/mcp_app_proxy/catalogs/0.9/mcp_app_catalog.json](samples/community/agent/adk/mcp_app_proxy/catalogs/0.9/mcp_app_catalog.json)
- [samples/community/agent/adk/mcp_app_proxy/pong_base.html](samples/community/agent/adk/mcp_app_proxy/pong_base.html)
- [samples/community/agent/adk/mcp_app_proxy/pong_engine.js](samples/community/agent/adk/mcp_app_proxy/pong_engine.js)
- [samples/community/agent/adk/mcp_app_proxy/pong_mcp_bridge.js](samples/community/agent/adk/mcp_app_proxy/pong_mcp_bridge.js)
- [samples/community/agent/adk/mcp_app_proxy/tools.py](samples/community/agent/adk/mcp_app_proxy/tools.py)
- [samples/community/client/angular/package.json](samples/community/client/angular/package.json)
- [samples/community/client/angular/projects/mcp_calculator/package.json](samples/community/client/angular/projects/mcp_calculator/package.json)
- [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/catalog.ts](samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/catalog.ts)
- [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/mcp-app.ts](samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/mcp-app.ts)
- [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/pong-layout.ts](samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/pong-layout.ts)
- [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/pong-scoreboard.ts](samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/pong-scoreboard.ts)
- [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/web-app-frame-bridge.service.ts](samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/web-app-frame-bridge.service.ts)
- [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/web-app-frame-srcdoc.spec.ts](samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/web-app-frame-srcdoc.spec.ts)
- [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/web-app-frame-srcdoc.ts](samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/web-app-frame-srcdoc.ts)
- [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/web-app-frame-url.ts](samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/web-app-frame-url.ts)
- [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/web-frame-component_spec.md](samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/web-frame-component_spec.md)
- [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/web-frame-messages.spec.ts](samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/web-frame-messages.spec.ts)
- [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/web-frame-messages.ts](samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/web-frame-messages.ts)
- [samples/community/client/angular/projects/mcp_calculator/src/app/app.config.ts](samples/community/client/angular/projects/mcp_calculator/src/app/app.config.ts)
- [samples/community/client/angular/projects/mcp_calculator/src/app/app.html](samples/community/client/angular/projects/mcp_calculator/src/app/app.html)
- [samples/community/client/lit/mcp-apps-in-a2ui-sample/ui/custom-components/mcp-apps-component.ts](samples/community/client/lit/mcp-apps-in-a2ui-sample/ui/custom-components/mcp-apps-component.ts)
- [samples/community/client/shared/mcp_apps_inner_iframe/README.md](samples/community/client/shared/mcp_apps_inner_iframe/README.md)
- [samples/community/client/shared/mcp_apps_inner_iframe/sandbox.spec.ts](samples/community/client/shared/mcp_apps_inner_iframe/sandbox.spec.ts)
- [samples/community/client/shared/mcp_apps_inner_iframe/sandbox.ts](samples/community/client/shared/mcp_apps_inner_iframe/sandbox.ts)
- [samples/community/mcp/a2ui-over-mcp-filesystem/README.md](samples/community/mcp/a2ui-over-mcp-filesystem/README.md)
- [samples/community/mcp/a2ui-over-mcp-filesystem/a2ui_filesystem.json](samples/community/mcp/a2ui-over-mcp-filesystem/a2ui_filesystem.json)
- [samples/community/mcp/a2ui-over-mcp-filesystem/client/app.test.ts](samples/community/mcp/a2ui-over-mcp-filesystem/client/app.test.ts)
- [samples/community/mcp/a2ui-over-mcp-filesystem/client/app.ts](samples/community/mcp/a2ui-over-mcp-filesystem/client/app.ts)
- [samples/community/mcp/a2ui-over-mcp-filesystem/client/functions/jmespath.test.ts](samples/community/mcp/a2ui-over-mcp-filesystem/client/functions/jmespath.test.ts)
- [samples/community/mcp/a2ui-over-mcp-filesystem/client/functions/regexCapture.test.ts](samples/community/mcp/a2ui-over-mcp-filesystem/client/functions/regexCapture.test.ts)
- [samples/community/mcp/a2ui-over-mcp-filesystem/client/functions/regexReplace.test.ts](samples/community/mcp/a2ui-over-mcp-filesystem/client/functions/regexReplace.test.ts)
- [samples/community/mcp/a2ui-over-mcp-filesystem/client/functions/split.test.ts](samples/community/mcp/a2ui-over-mcp-filesystem/client/functions/split.test.ts)
- [samples/community/mcp/a2ui-over-mcp-filesystem/client/functions/updateDataModel.test.ts](samples/community/mcp/a2ui-over-mcp-filesystem/client/functions/updateDataModel.test.ts)
- [samples/community/mcp/a2ui-over-mcp-filesystem/client/package.json](samples/community/mcp/a2ui-over-mcp-filesystem/client/package.json)
- [samples/community/mcp/a2ui-over-mcp-filesystem/client/tsconfig.json](samples/community/mcp/a2ui-over-mcp-filesystem/client/tsconfig.json)
- [samples/community/mcp/a2ui-over-mcp-filesystem/client/vite.config.ts](samples/community/mcp/a2ui-over-mcp-filesystem/client/vite.config.ts)
- [samples/community/mcp/a2ui-over-mcp-recipe/basic_with_mcp_catalog.json](samples/community/mcp/a2ui-over-mcp-recipe/basic_with_mcp_catalog.json)
- [samples/community/mcp/a2ui-over-mcp-recipe/client/app.test.ts](samples/community/mcp/a2ui-over-mcp-recipe/client/app.test.ts)
- [samples/community/mcp/a2ui-over-mcp-recipe/client/app.ts](samples/community/mcp/a2ui-over-mcp-recipe/client/app.ts)
- [samples/community/mcp/a2ui-over-mcp-recipe/client/package.json](samples/community/mcp/a2ui-over-mcp-recipe/client/package.json)
- [samples/community/mcp/a2ui-over-mcp-recipe/client/tsconfig.json](samples/community/mcp/a2ui-over-mcp-recipe/client/tsconfig.json)
- [samples/community/mcp/a2ui-over-mcp-recipe/client/vite.config.ts](samples/community/mcp/a2ui-over-mcp-recipe/client/vite.config.ts)
- [samples/community/web/pong/README.md](samples/community/web/pong/README.md)
- [samples/community/web/pong/pong_web_frame_bridge.js](samples/community/web/pong/pong_web_frame_bridge.js)
- [samples/community/yarn.lock](samples/community/yarn.lock)
- [yarn.lock](yarn.lock)

</details>



This page documents the integration of A2UI with the **Model Context Protocol (MCP)**. These samples demonstrate how to serve rich, interactive A2UI interfaces from MCP servers and how to securely host third-party MCP applications within A2UI surfaces using the double-iframe isolation pattern.

## Overview of MCP Integration

A2UI integrates with MCP through two primary patterns:
1.  **A2UI-over-MCP**: The MCP server acts as a backend providing UI definitions via Tools or Resources, identified by the `application/a2ui+json` MIME type.
2.  **MCP-Apps-in-A2UI**: The A2UI surface acts as a host for sandboxed third-party HTML/JS applications delivered via MCP [docs/public/guides/mcp-apps-in-a2ui.md:9-11]().

### A2UI over MCP Delivery Flow
The following diagram illustrates how an MCP client routes server responses to the A2UI renderer based on MIME types.

**MIME-Type Based Routing**
```mermaid
graph TD
    subgraph "MCP Server (Python)"
        R["Resource: ui://calculator/app"]
        T["Tool: calculate"]
    end

    subgraph "MCP Client Host (ADK Agent)"
        P["McpAppProxyAgent"]
        TR["TransportFormat (v0.9)"]
    end

    subgraph "A2UI Renderer (Angular/Lit)"
        S["McpApp Component"]
        DM["DataModel (Signals)"]
    end

    R -->|"MIME: application/a2ui+json"| P
    T -->|"JSON-RPC Result"| P
    P -->|"processMessages()"| S
    S --> DM
```
Sources: [samples/community/agent/adk/mcp_app_proxy/tools.py:48-76]()

---

## 1. A2UI-in-MCPApps (Isolation Pattern)
The `a2ui-in-mcpapps` sample demonstrates a "Generative Document Editor" and a "Basic Counter" where an MCP App is hosted inside a host container. This uses a **Double-Iframe Isolation Pattern** to run untrusted code securely [docs/public/guides/mcp-apps-in-a2ui.md:14-15]().

### The Double-Iframe Architecture
To prevent third-party code from escaping the sandbox, A2UI uses a nested structure:
1.  **Sandbox Proxy (`sandbox.ts`)**: An intermediate `iframe` served from the same origin. It isolates raw DOM injection from the main app while maintaining a structured JSON-RPC channel [docs/public/guides/mcp-apps-in-a2ui.md:24-25]().
2.  **Inner Iframe**: The actual third-party content, run with `sandbox="allow-scripts allow-forms allow-popups allow-modals"` but **without** `allow-same-origin` [docs/public/guides/mcp-apps-in-a2ui.md:29-30]().

**Sandbox Security Model**
```mermaid
flowchart TD
    subgraph "Host Application"
        H["A2UI Page"] --> B["Host Component e.g., McpApp"]
    end

    subgraph "Sandbox Proxy"
        B -->|Message Relay| C[iframe sandbox.html]
    end

    subgraph "Embedded App"
        C -->|Dynamic Injection| D[inner iframe untrusted content]
    end
```
Sources: [docs/public/guides/mcp-apps-in-a2ui.md:37-47]()

### JSON-RPC Relay Chain
When the inner MCP App needs to interact with the server, it follows a relay chain:
1.  **App to Proxy**: The inner app sends a `postMessage` to `window.parent` [samples/community/web/pong/pong_web_frame_bridge.js:76-77]().
2.  **Proxy to Host**: `sandbox.ts` validates `event.source === window.parent` and relays to `window.parent` [samples/community/client/shared/mcp_apps_inner_iframe/sandbox.ts:142-143]().
3.  **Host to Server**: The Host (`McpApp` component) initializes an `AppBridge` to manage these relayed calls [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/mcp-app.ts:142-145]().

**Implementation Details in `sandbox.ts`:**
*   **`ALLOWED_REFERRER_PATTERN`**: Validates the embedding site origin to prevent unauthorized embedding [samples/community/client/shared/mcp_apps_inner_iframe/sandbox.ts:29-32]().
*   **`inner.srcdoc`**: Injects the untrusted HTML into the restricted inner iframe [samples/community/client/shared/mcp_apps_inner_iframe/sandbox.ts:160-161]().
*   **Security Self-Test**: Attempts to call `window.top.alert()` to verify the sandbox is active; if it succeeds, the application throws an error [samples/community/client/shared/mcp_apps_inner_iframe/sandbox.ts:118-126]().

Sources: [samples/community/client/shared/mcp_apps_inner_iframe/sandbox.ts:29-170](), [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/mcp-app.ts:125-145]()

---

## 2. Smart Editor & Calculator Implementation
The `a2ui-in-mcpapps` sample includes a complex `Editor` app and the `mcp_app_proxy` demonstrates a `Calculator` and `Pong` game.

### Reactive Update Loop (Pong/Calculator)
1.  **User Action**: User triggers an action in the sandboxed app (e.g., scoring in Pong) [samples/community/web/pong/pong_web_frame_bridge.js:73-77]().
2.  **Tool Request**: The app sends a `tools/call` for `commentate_pong` via the relay chain [samples/community/agent/adk/mcp_app_proxy/tools.py:194-195]().
3.  **State Mutation**: The Agent processes the action and returns an `updateDataModel` message [samples/community/agent/adk/mcp_app_proxy/tools.py:170-176]().
4.  **Reactive Update**: The `McpApp` component in the host receives the update and synchronizes it to the `DataModel`, which components like `PongScoreBoard` observe [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/pong-scoreboard.ts:157-169]().

**Entity Interaction Diagram**
```mermaid
sequenceDiagram
    participant App as "PongApp (HTML/JS)"
    participant Host as "McpApp (Angular Component)"
    participant Agent as "McpAppProxyAgent (Python)"
    participant Board as "PongScoreBoard (Native A2UI)"

    App->>Host: postMessage(tools/call: commentate_pong)
    Host->>Agent: ADK Runner.run(commentate_pong)
    Agent-->>Host: A2UI Payload (updateDataModel: /pong_state)
    Host->>Board: Signal Update (playerScore)
    Board-->>Board: Rerender Score
```
Sources: [samples/community/agent/adk/mcp_app_proxy/tools.py:138-160](), [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/pong-scoreboard.ts:140-155]()

### Smart Editor Integration
The Editor App (`server/apps/editor`) uses a document editing interface. When a user highlights text, it can trigger AI-powered control generation:
*   **`initializeHandshake`**: Sets up the initial MCP connection between the sandboxed app and the host.
*   **`setupActionRouting`**: Subscribes to A2UI events and forwards them as MCP `tools/call` requests.
*   **Dynamic UI**: The server returns A2UI JSON defining new components, which the app renders using the `MessageProcessor`.

Sources: [docs/public/guides/mcp-apps-in-a2ui.md:88-94]()

---

## 3. Catalog Definition for MCP Apps
The `mcp_app_catalog.json` defines the schema for these specialized components, including the `McpApp` itself and custom layout components like `PongLayout` [samples/community/agent/adk/mcp_app_proxy/catalogs/0.9/mcp_app_catalog.json:36-133]().

### Custom Components
| Component | Description | Key Properties |
| :--- | :--- | :--- |
| `McpApp` | The primary container for sandboxed MCP content. | `htmlContent`, `allowedTools`, `data` [samples/community/agent/adk/mcp_app_proxy/catalogs/0.9/mcp_app_catalog.json:44-73]() |
| `PongScoreBoard` | A native A2UI component for displaying game state. | `playerScore`, `cpuScore`, `commentary` [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/pong-scoreboard.ts:38-40]() |
| `PongLayout` | Orchestrates the placement of the sandboxed app and native UI. | `mcpComponent`, `scoreboardComponent` [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/pong-layout.ts:38-40]() |

### Local Function Execution
The catalog also supports local functions that the sandboxed app can invoke, such as `showWinnerModal`, which triggers a native browser dialog from the host context [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/catalog.ts:56-122]().

Sources: [samples/community/agent/adk/mcp_app_proxy/catalogs/0.9/mcp_app_catalog.json:1-153](), [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/catalog.ts:124-136]()

---

## 4. A2UI-over-MCP-Filesystem Sample

The `a2ui-over-mcp-filesystem` sample demonstrates an interactive filesystem browser where the A2UI UI is generated by an MCP server. This sample highlights declarative tool execution and data transformation.

### Architecture and Data Flow
The client application (`client/app.ts`) connects to an MCP server via a proxy. The server provides A2UI JSON payloads that define the UI and its interactions.

**Filesystem Browser Data Flow**
```mermaid
graph TD
    subgraph "Browser"
        A[a2ui_filesystem.json]
        B[client/app.ts]
        C[A2UI Renderer]
    end

    subgraph "Node.js"
        D[Vite (port 5174)]
        E[mcp-proxy (port 8787)]
    end

    subgraph "Filesystem Server"
        F[server-filesystem (npx)]
    end

    A -- "A2UI JSON" --> C
    C -- "callMcpTool(...)" --> B
    B -- "/mcp HTTP request" --> D
    D -- "Proxy /mcp" --> E
    E -- "stdio" --> F
    F -- "stdio response" --> E
    E -- "HTTP response" --> D
    D -- "A2UI JSON" --> B
    B -- "processMessages()" --> C
```
Sources: [samples/community/mcp/a2ui-over-mcp-filesystem/README.md:55-64](), [samples/community/mcp/a2ui-over-mcp-filesystem/client/app.ts:93-101]()

### Declarative Tool Execution
Every button in the filesystem browser invokes a chain of catalog functions centered on `callMcpTool`. The client-side application (`client/app.ts`) registers `CallMcpToolImplementation` and several data transformation functions [samples/community/mcp/a2ui-over-mcp-filesystem/client/app.ts:69-75]().
The sequence of operations for a user interaction (e.g., clicking a directory to list its contents) is:
1.  `callMcpTool`: Executes the MCP tool (e.g., `list_directory_with_sizes`).
2.  `jmespath`: Joins text blocks from the tool's result.
3.  `split`: Splits the text into lines.
4.  `regexCapture`: Applies a regular expression to each line to extract fields.
5.  `jmespath`: Shapes the captured data into an object for the data model.
6.  `updateDataModel`: Writes the structured data into the A2UI surface's data model.

This entire chain is defined within the `a2ui_filesystem.json` payload, requiring minimal custom client-side logic.

Sources: [samples/community/mcp/a2ui-over-mcp-filesystem/README.md:67-76](), [samples/community/mcp/a2ui-over-mcp-filesystem/client/app.ts:73-79]()

### Data Model Structure
The sample maintains its entire state within the A2UI surface data model. Key paths include:
*   `/dir`: The current directory being browsed.
*   `/entries`: An array of objects, each representing a file or directory, rendered by a template.
*   `/viewer_title`, `/viewer_body`: Content for displaying file details.

Sources: [samples/community/mcp/a2ui-over-mcp-filesystem/README.md:93-107]()

---

## Summary of Key Components

| Component | Role | Source |
| :--- | :--- | :--- |
| `AppBridge` | Manages the JSON-RPC communication bridge between host and sandbox. | [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/mcp-app.ts:21-24]() |
| `WebAppFrameBridgeService` | Manages communication and security for `WebAppFrameUrl` and `WebAppFrameSrcdoc` components. | [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/web-app-frame-bridge.service.ts:39-40]() |
| `sandbox.ts` | Implementation of the outer sandbox proxy logic for the double-iframe. | [samples/community/client/shared/mcp_apps_inner_iframe/sandbox.ts:65-144]() |
| `McpAppProxyAgent` | Python agent that proxies requests between the LLM and MCP tools. | [samples/community/agent/adk/mcp_app_proxy/tools.py:138-160]() |
| `McpApp` (Angular) | The Angular implementation of the A2UI `McpApp` catalog component. | [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/mcp-app.ts:70-72]() |
| `WebAppFrameSrcdoc` | Angular component for rendering HTML content securely via `srcdoc` in a double-iframe. | [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/web-app-frame-srcdoc.ts:75-76]() |
| `WebAppFrameUrl` | Angular component for rendering external URLs securely in a double-iframe. | [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/web-app-frame-url.ts:75-76]()

Sources: [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/mcp-app.ts:21-235](), [samples/community/agent/adk/mcp_app_proxy/tools.py:138-160](), [samples/community/client/angular/projects/mcp_calculator/src/a2ui-catalog/web-app-frame-bridge.service.ts:39-40]()

---

# Page: Developer Tools

# Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/build_catalog/README.md](tools/build_catalog/README.md)
- [tools/build_catalog/assemble_catalog.py](tools/build_catalog/assemble_catalog.py)
- [tools/build_catalog/tests/fixtures/v0_8_custom_catalog.json](tools/build_catalog/tests/fixtures/v0_8_custom_catalog.json)
- [tools/build_catalog/tests/fixtures/v0_8_standard_catalog_definition.json](tools/build_catalog/tests/fixtures/v0_8_standard_catalog_definition.json)
- [tools/build_catalog/tests/test_assemble_catalog.py](tools/build_catalog/tests/test_assemble_catalog.py)
- [tools/build_catalog/tests/test_assemble_catalog_v08.py](tools/build_catalog/tests/test_assemble_catalog_v08.py)
- [tools/composer/.gitignore](tools/composer/.gitignore)
- [tools/composer/next.config.ts](tools/composer/next.config.ts)
- [tools/composer/package.json](tools/composer/package.json)
- [tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts](tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts)
- [tools/composer/src/app/theater/page.tsx](tools/composer/src/app/theater/page.tsx)
- [tools/composer/src/app/widget/[id]/page.tsx](tools/composer/src/app/widget/[id]/page.tsx)
- [tools/composer/src/components/editor/data-panel.test.tsx](tools/composer/src/components/editor/data-panel.test.tsx)
- [tools/composer/src/components/editor/editor-header.test.tsx](tools/composer/src/components/editor/editor-header.test.tsx)
- [tools/composer/src/components/editor/widget-editor.test.tsx](tools/composer/src/components/editor/widget-editor.test.tsx)
- [tools/composer/src/components/editor/widget-editor.tsx](tools/composer/src/components/editor/widget-editor.tsx)
- [tools/composer/src/components/layout/app-shell.tsx](tools/composer/src/components/layout/app-shell.tsx)
- [tools/composer/src/components/layout/sidebar-nav.tsx](tools/composer/src/components/layout/sidebar-nav.tsx)
- [tools/composer/src/components/main/create-widget.tsx](tools/composer/src/components/main/create-widget.tsx)
- [tools/composer/src/components/theater/useA2UISurface.ts](tools/composer/src/components/theater/useA2UISurface.ts)
- [tools/composer/src/contexts/widgets-context.test.tsx](tools/composer/src/contexts/widgets-context.test.tsx)
- [tools/composer/src/lib/storage.test.ts](tools/composer/src/lib/storage.test.ts)

</details>



This section provides an overview of the internal tools designed to accelerate the development, debugging, and assembly of A2UI-powered applications. These tools bridge the gap between raw JSON protocol specifications and functional user interfaces.

The developer toolset is categorized into three main areas:

1.  **Visual Authoring & Debugging**: Tools for creating and inspecting A2UI messages in real-time.
2.  **Cross-Framework Simulation**: Environments for testing A2UI streaming across different web renderers (Lit, React, Angular).
3.  **Protocol Tooling**: Utilities for managing component catalogs and validating specifications.

### Toolset Architecture Overview

The diagram below illustrates how the developer tools interact with the core renderers and the A2UI specification.

**A2UI Developer Tooling Ecosystem**
```mermaid
graph TD
    subgraph "Specification_&_Logic"
        SPEC_JSON["A2UI JSON Schema"] -- "Defines" --> BASIC_CATALOG["Basic Catalog"]
        WEB_CORE["@a2ui/web_core"] -- "Implements" --> MessageProcessor["MessageProcessor"]
    end

    subgraph "Visual_Tools"
        EDITOR["@a2ui/editor"] -- "Generates" --> JSON_Payload["A2UI JSON Payload"]
        INSPECTOR["@a2ui/inspector"] -- "Analyzes" --> DataModel["DataModel"]
        COMPOSER["Composer (Next.js App)"] -- "Uses" --> useA2UISurface["useA2UISurface hook"]
    end

    subgraph "Build_Utilities"
        BUILD_CATALOG["build_catalog"] -- "Runs" --> assemble_catalog_py["assemble_catalog.py"]
    end

    assemble_catalog_py -- "Bundles" --> SPEC_JSON
    SPEC_JSON -- "Validates" --> WEB_CORE
    WEB_CORE -- "Powers" --> EDITOR
    WEB_CORE -- "Powers" --> INSPECTOR
    COMPOSER -- "Simulates" --> R_LIT["Lit (Web Components)"]
    COMPOSER -- "Simulates" --> R_REACT["React"]
    COMPOSER -- "Simulates" --> R_ANGULAR["Angular"]
```
Sources: [tools/build_catalog/README.md:7-10](), [tools/composer/package.json:23-24](), [tools/composer/src/app/theater/page.tsx:41-42]()

---

## 7.1 Editor & Inspector

The **Editor** and **Inspector** are specialized utilities built on top of the Lit renderer to assist in the creation and debugging of A2UI surfaces.

*   **@a2ui/editor**: A Lit-based interface that leverages LLMs (via Gemini) to help developers generate A2UI JSON snippets. It provides a side-by-side view of the code and the rendered output, ensuring that the generated JSON adheres to the `BasicCatalog` specification.
*   **@a2ui/inspector**: A diagnostic tool used to monitor the state of an A2UI session. It allows developers to visualize the message stream, inspect the current `DataModel`, and verify component hierarchies within a surface.

Both tools depend on `@a2ui/web_core` for protocol logic and `@a2ui/lit` for the rendering layer.

For details, see [Editor & Inspector](#7.1).

---

## 7.2 Composer (Visual UI Builder)

The **Composer** (located in `tools/composer`) is a Next.js application designed for high-level UI composition, framework-parity testing, and AI-assisted widget creation. It utilizes `@copilotkit/runtime` to provide an agentic interface for UI generation [tools/composer/package.json:25-27]().

### Key Features
| Feature | Description | Code Pointer |
| :--- | :--- | :--- |
| **Theater Mode** | A specialized environment for stepping through streaming A2UI scenarios with playback controls. | [tools/composer/src/app/theater/page.tsx:69-73]() |
| **Cross-Renderer Testing** | Visualizes A2UI messages across `Lit (Web Components)`, `React`, and `Angular` implementations. | [tools/composer/src/app/theater/page.tsx:41-42]() |
| **Widget Editor** | A Monaco-based environment for live-editing components with AI `editWidget` tool support. | [tools/composer/src/components/editor/widget-editor.tsx:129-132]() |
| **CopilotKit Integration** | Uses `CopilotRuntime` to provide Gemini-powered assistance for UI generation. | [tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts:62-69]() |
| **Reactivity Hook** | Uses `useA2UISurface` to manage surface lifecycle and message accumulation. | [tools/composer/src/components/theater/useA2UISurface.ts]() |

For details, see [Composer (Visual UI Builder)](#7.2).

**Sources:**
- Project dependencies: [tools/composer/package.json:22-45]()
- Theater playback logic: [tools/composer/src/app/theater/page.tsx:85-100]()
- AI Prompting: [tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts:26-27]()

---

## 7.3 build_catalog & CLI Tools

The **build_catalog** tool is a Python-based utility centered around `assemble_catalog.py`. It manages the modular nature of A2UI component definitions by bundling disparate JSON Schema files into freestanding catalogs. Additionally, the `dart/a2ui_cli` package provides command-line interface tools for catalog analysis and code generation.

### Functionality
*   **Reference Resolution**: Automatically fetches external HTTP refs and resolves local paths for `basic_catalog.json` and `common_types.json` via the `INTERCEPT_MAP` [tools/build_catalog/assemble_catalog.py:81-97]().
*   **Catalog Synthesis**: Flattens modular schema fragments into a single file, ensuring they are freestanding as required by A2UI v0.9+ [tools/build_catalog/README.md:12-14]().
*   **Version Support**: Supports assembly for v0.8, v0.9, and v1.0 specifications using versioned remote URLs defined in `BASIC_CATALOG_URLS` and `COMMON_TYPES_URLS` [tools/build_catalog/assemble_catalog.py:54-73]().

For details, see [build_catalog & CLI Tools](#7.3).

**Sources:**
- Tool features: [tools/build_catalog/README.md:16-35]()
- Assembly logic: [tools/build_catalog/assemble_catalog.py:76-114]()
- Unit tests: [tools/build_catalog/tests/test_assemble_catalog.py:28-43]()

---

## Tool-to-Code Entity Mapping

The following diagrams and tables bridge natural language tool concepts to their specific implementation entities in the codebase.

**Composer Runtime & Data Flow**
```mermaid
graph TD
    subgraph "Next.js App (tools/composer)"
        TheaterPage["tools/composer/src/app/theater/page.tsx"] -- "uses" --> useStreamingPlayer["useStreamingPlayer hook"]
        TheaterPage -- "uses" --> useA2UISurface["useA2UISurface hook"]
        WidgetEditor["tools/composer/src/components/editor/widget-editor.tsx"] -- "registers" --> editWidget_tool["editWidget (CopilotKit tool)"]
        AppShell["tools/composer/src/components/layout/app-shell.tsx"] -- "provides" --> CopilotKitProvider["CopilotKitProvider"]
    end

    subgraph "CopilotKit Backend (tools/composer/src/app/api/copilotkit)"
        CopilotKitRoute["[[...slug]]/route.ts"] -- "exports" --> GET_POST["GET/POST handlers"]
        GET_POST -- "uses" --> CopilotRuntime["CopilotRuntime"]
        CopilotRuntime -- "manages" --> agentV08["BuiltInAgent (v08)"]
        CopilotRuntime -- "manages" --> agentV09["BuiltInAgent (v09)"]
        agentV08 -- "uses" --> A2UI_V08_PROMPT["A2UI_V08_PROMPT"]
    end

    useStreamingPlayer -- "processes" --> scenarios_data["scenarios data"]
    editWidget_tool -- "calls" --> handleUpdateDataState["handleUpdateDataState function"]
    CopilotKitProvider -- "configures" --> CopilotKitRoute
```
Sources: [tools/composer/src/app/theater/page.tsx:34-35](), [tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts:50-69](), [tools/composer/src/components/editor/widget-editor.tsx:129-165](), [tools/composer/src/components/layout/app-shell.tsx:19-31]()

**Catalog Assembly Logic**
```mermaid
graph TD
    subgraph "Catalog Assembler (tools/build_catalog)"
        CatalogAssembler["CatalogAssembler class"] -- "reads" --> INTERCEPT_MAP["INTERCEPT_MAP constant"]
        CatalogAssembler -- "calls" --> fetch_json["fetch_json method"]
        CatalogAssembler -- "calls" --> resolve_json_pointer["resolve_json_pointer method"]
        assemble_catalog_py["assemble_catalog.py script"] -- "instantiates" --> CatalogAssembler
    end

    fetch_json -- "checks" --> file_cache["file_cache dictionary"]
    INTERCEPT_MAP -- "targets" --> BASIC_CATALOG_URLS["BASIC_CATALOG_URLS constant"]
    INTERCEPT_MAP -- "targets" --> COMMON_TYPES_URLS["COMMON_TYPES_URLS constant"]
    BASIC_CATALOG_URLS -- "defines" --> "v0.8 URL"
    BASIC_CATALOG_URLS -- "defines" --> "v0.9 URL"
    BASIC_CATALOG_URLS -- "defines" --> "v1.0 URL"
```
Sources: [tools/build_catalog/assemble_catalog.py:76-114](), [tools/build_catalog/assemble_catalog.py:54-73](), [tools/build_catalog/assemble_catalog.py:81-97]()

### Entity Reference Table

| Tool Concept | Code Entity / Path | Primary Technology |
| :--- | :--- | :--- |
| **Catalog Assembly** | `CatalogAssembler` | [tools/build_catalog/assemble_catalog.py:76]() |
| **Streaming Simulation** | `useStreamingPlayer` | [tools/composer/src/app/theater/page.tsx:34]() |
| **Surface Reactivity** | `useA2UISurface` | [tools/composer/src/components/theater/useA2UISurface.ts]() |
| **AI Widget Tool** | `editWidget` | [tools/composer/src/components/editor/widget-editor.tsx:130]() |
| **Catalog Interception** | `INTERCEPT_MAP` | [tools/build_catalog/assemble_catalog.py:81]() |

**Sources:**
- Assembler Class: [tools/build_catalog/assemble_catalog.py:76-100]()
- Theater Hooks: [tools/composer/src/app/theater/page.tsx:34-35]()
- Composer Editor: [tools/composer/src/components/editor/widget-editor.tsx:129-135]()

---

# Page: Editor & Inspector

# Editor & Inspector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/overrides/partials/header.html](docs/overrides/partials/header.html)
- [docs/overrides/partials/nav.html](docs/overrides/partials/nav.html)
- [docs/public/composer/composer_renderer_integration.md](docs/public/composer/composer_renderer_integration.md)
- [docs/public/composer/index.md](docs/public/composer/index.md)
- [docs/public/index.md](docs/public/index.md)
- [docs/public/introduction/agent-ui-ecosystem.md](docs/public/introduction/agent-ui-ecosystem.md)
- [docs/public/stylesheets/custom.css](docs/public/stylesheets/custom.css)
- [mkdocs.yaml](mkdocs.yaml)
- [requirements-docs.txt](requirements-docs.txt)
- [tools/composer/.gitignore](tools/composer/.gitignore)
- [tools/composer/next.config.ts](tools/composer/next.config.ts)
- [tools/composer/package.json](tools/composer/package.json)
- [tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts](tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts)
- [tools/composer/src/app/theater/page.tsx](tools/composer/src/app/theater/page.tsx)
- [tools/composer/src/app/widget/[id]/page.tsx](tools/composer/src/app/widget/[id]/page.tsx)
- [tools/composer/src/components/editor/data-panel.test.tsx](tools/composer/src/components/editor/data-panel.test.tsx)
- [tools/composer/src/components/editor/editor-header.test.tsx](tools/composer/src/components/editor/editor-header.test.tsx)
- [tools/composer/src/components/editor/widget-editor.test.tsx](tools/composer/src/components/editor/widget-editor.test.tsx)
- [tools/composer/src/components/editor/widget-editor.tsx](tools/composer/src/components/editor/widget-editor.tsx)
- [tools/composer/src/components/layout/app-shell.tsx](tools/composer/src/components/layout/app-shell.tsx)
- [tools/composer/src/components/layout/sidebar-nav.tsx](tools/composer/src/components/layout/sidebar-nav.tsx)
- [tools/composer/src/components/main/create-widget.tsx](tools/composer/src/components/main/create-widget.tsx)
- [tools/composer/src/components/theater/useA2UISurface.ts](tools/composer/src/components/theater/useA2UISurface.ts)
- [tools/composer/src/contexts/widgets-context.test.tsx](tools/composer/src/contexts/widgets-context.test.tsx)
- [tools/composer/src/lib/storage.test.ts](tools/composer/src/lib/storage.test.ts)

</details>



## Purpose and scope

This page covers the editor and debugging-tooling scope under Developer Tools. The available repository material documents the **A2UI Composer**: a visual workspace with a Gemini chat, editable A2UI JSON, a rendered preview, and debugging panels. It does not provide the source files needed to verify standalone `@a2ui/editor` or `@a2ui/inspector` packages, their Lit implementation, or their theme configuration. Accordingly, this page describes only the Composer behavior and implementation supported by the available sources. [docs/public/composer/index.md:1-49]()

Sources: `docs/public/composer/index.md:1-49`

---

## Editor and visual preview

The Composer documentation describes a workspace for creating and inspecting A2UI widgets. Its documented panels are the Gemini Assistant, rendered A2UI preview, A2UI JSON editor, and bottom debug tabs. The JSON editor accepts direct edits or pasted JSON; edits update the preview. The documentation also describes hover tooltips for A2UI elements. [docs/public/composer/index.md:14-38]()

The repository package manifest identifies the Composer application as the private `widget-builder` package. Its dependencies include `@a2ui/react`, `@a2ui/web_core`, Monaco Editor, and CopilotKit packages; this manifest does not establish a Lit-based `@a2ui/editor` package. [tools/composer/package.json:1-4] [tools/composer/package.json:22-30]()

| Workspace area | Documented role |
|---|---|
| Gemini Assistant | Generate or refine layouts and visual attributes from natural-language prompts. [docs/public/composer/index.md:14-21]() |
| A2UI JSON Editor | Inspect and edit the raw payload; direct edits update the preview. [docs/public/composer/index.md:29-38]() |
| Rendered A2UI Preview | Show the active component as rendered UI. [docs/public/composer/index.md:29-30]() |
| Debug & Inspection Tabs | Inspect data model state, interaction events, errors, and raw messages. [docs/public/composer/index.md:40-49]() |

Sources: `docs/public/composer/index.md:14-49`; `tools/composer/package.json:1-4`; `tools/composer/package.json:22-30`

### Data flow: natural language to preview

The documented workflow connects a natural-language request to the Gemini Assistant, then to A2UI JSON and a rendered preview. The Composer documentation says the JSON editor can also be edited directly to update the preview. The diagram represents those documented user-facing steps; it does not assert an undocumented internal API or specific message-processing class. [docs/public/composer/index.md:14-38]()

**Diagram: Composer authoring flow**

```mermaid
flowchart LR
    UserPrompt["Natural-language prompt"] --> GeminiAssistant["Gemini Assistant"]
    GeminiAssistant --> A2UIJSON["A2UI JSON"]
    A2UIJSON --> JSONEditor["A2UI JSON Editor"]
    JSONEditor --> Preview["Rendered A2UI Preview"]
    JSONEditor --> DirectEdit["Developer edits or pastes JSON"]
    DirectEdit --> Preview
```

Sources: `docs/public/composer/index.md:14-38`

### Gemini configuration and server route

The Composer documentation says Gemini chat requires an API key and describes entering that key in Composer settings. It says the key is encrypted and stored locally in the browser using the Web Crypto API. [docs/public/composer/index.md:80-95]()

A separate Composer API route selects a model based on configured environment variables: it prefers Gemini when a Gemini or Google Generative AI key is present, falls back to OpenAI when only an OpenAI key is present, and otherwise logs a warning before returning the Gemini model name. It creates `BuiltInAgent` instances using the v0.8 and v0.9 prompts, registers them in a `CopilotRuntime`, and exposes GET and POST handlers through the Copilot endpoint. [tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts:18-48] [tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts:50-78]()

**Diagram: Composer API route entities**

```mermaid
flowchart LR
    Request["GET or POST"] --> Handler["handle(app)"]
    Handler --> Endpoint["createCopilotEndpoint"]
    Endpoint --> Runtime["CopilotRuntime"]
    Runtime --> AgentV08["agentV08"]
    Runtime --> AgentV09["agentV09"]
    AgentV08 --> PromptV08["A2UI_V08_PROMPT"]
    AgentV09 --> PromptV09["A2UI_V09_PROMPT"]
    AgentV08 --> Model["determineModel"]
    AgentV09 --> Model
```

Sources: `tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts:18-48`; `tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts:50-78`

---

## Debugging and inspection panels

The Composer documentation describes four inspection tabs:

| Tab | Documented contents |
|---|---|
| Data Model | Runtime state and values bound to UI components; changes propagate to the preview, and preview input updates the model. [docs/public/composer/index.md:40-43]() |
| Events | User interaction events, including clicks, inputs, and selections. [docs/public/composer/index.md:44-45]() |
| Errors | Rendering, JSON parsing, and API errors. [docs/public/composer/index.md:46-47]() |
| Raw Messages | Communication between Composer and renderer, plus Gemini interactions. [docs/public/composer/index.md:48-49]() |

The documentation names raw-message events including `RENDERER_READY`, `A2UI_CATALOG`, and `COMPONENT_USAGES`, as well as `DATA_MODEL_CHANGE` for data-model changes. When Gemini chat is used, the raw-message view also includes `LLM_REQUEST` and `LLM_RESPONSE`. [docs/public/composer/index.md:105-125]()

**Diagram: Composer inspection surfaces**

```mermaid
flowchart TB
    RuntimeState["Data Model"] --> DataTab["Data Model tab"]
    UserInteraction["Clicks, inputs, selections"] --> EventsTab["Events tab"]
    RenderFailure["Rendering errors"] --> ErrorsTab["Errors tab"]
    ParseFailure["JSON parsing errors"] --> ErrorsTab
    ApiFailure["API errors"] --> ErrorsTab
    RendererMessages["RENDERER_READY"]
    CatalogMessages["A2UI_CATALOG"]
    UsageMessages["COMPONENT_USAGES"]
    ModelChanges["DATA_MODEL_CHANGE"]
    LLMExchange["LLM_REQUEST and LLM_RESPONSE"]
    RendererMessages --> RawTab["Raw Messages tab"]
    CatalogMessages --> RawTab
    UsageMessages --> RawTab
    ModelChanges --> RawTab
    LLMExchange --> RawTab
```

Sources: `docs/public/composer/index.md:40-49`; `docs/public/composer/index.md:105-125`

---

## Renderer selection and catalog browsing

The Composer settings documentation lists Angular Basic Catalog, Lit Basic Catalog, and React Basic Catalog as preloaded renderer applications. It also describes a Custom option for supplying another renderer application URL. [docs/public/composer/index.md:65-78]()

The Components gallery is documented as a catalog browser that presents rendered examples and corresponding A2UI JSON. It also lists component properties, descriptions, types, and required status. [docs/public/composer/index.md:51-63]()

Sources: `docs/public/composer/index.md:51-78`

---

## Middleware and application boundary

The Composer API route is the available source for the chat backend boundary. It creates a CopilotKit runtime with `agentV08` and `agentV09`, attaches an `InMemoryAgentRunner`, creates an endpoint with base path `/api/copilotkit`, and exports GET and POST handlers through `handle(app)`. [tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts:50-78]()

The provided sources do not establish the behavior of an A2A middleware in a sample Lit client, nor do they establish that the Composer route uses an `A2AClient`. Those details should not be attributed to this Composer implementation based on the available evidence. [tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts:18-78]()

Sources: `tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts:18-78`

---

## Themes and styling

The available Composer documentation describes renderer selection and a Custom renderer URL, but it does not document a theme API or CSS theme-sheet mechanism for the Composer editor or inspection panels. The repository’s Composer package manifest lists Tailwind CSS and related UI dependencies, but the manifest alone does not establish how themes are configured or applied. [docs/public/composer/index.md:65-78] [tools/composer/package.json:22-45] [tools/composer/package.json:70-77]()

Sources: `docs/public/composer/index.md:65-78`; `tools/composer/package.json:22-45`; `tools/composer/package.json:70-77`

---

## Development and build

The Composer package provides `dev`, `build`, `start`, `lint`, `test`, and formatting scripts. Its `dev` command synchronizes the gallery before starting Next.js; its build uses Wireit and depends on builds for `web_core`, Lit, and React renderer packages. [tools/composer/package.json:1-20] [tools/composer/package.json:79-110]()

The manifest identifies the app as Next.js and includes React and React DOM dependencies. This evidence supports describing Composer as a React/Next.js application, not as a Lit application. [tools/composer/package.json:22-45]()

Sources: `tools/composer/package.json:1-20`; `tools/composer/package.json:22-45`; `tools/composer/package.json:79-110`

---

## Summary: authoring and inspection flow

The documented Composer workflow supports natural-language generation, JSON editing, visual preview, and inspection of runtime data, events, errors, and raw messages. The API route supplies the backend’s CopilotKit runtime and configured agents. [docs/public/composer/index.md:14-49] [docs/public/composer/index.md:105-125] [tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts:50-78]()

**Diagram: natural-language workflow mapped to code entities**

```mermaid
flowchart LR
    subgraph "Composer user workflow"
        Prompt["Natural-language prompt"]
        Editor["A2UI JSON Editor"]
        Preview["Rendered A2UI Preview"]
        Inspector["Data Model, Events, Errors, Raw Messages"]
    end
    subgraph "Repository code entities"
        Package["tools/composer/package.json"]
        Route["tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts"]
        Runtime["CopilotRuntime"]
        Agent08["agentV08"]
        Agent09["agentV09"]
    end
    Prompt --> Editor
    Editor --> Preview
    Preview --> Inspector
    Package --> Route
    Route --> Runtime
    Runtime --> Agent08
    Runtime --> Agent09
```

Sources: `docs/public/composer/index.md:14-49`; `docs/public/composer/index.md:105-125`; `tools/composer/package.json:1-4`; `tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts:50-78`

## Scope note: standalone Editor and Inspector packages

The provided sources do not include implementation files for standalone `@a2ui/editor` or `@a2ui/inspector` packages. They therefore do not support claims about Lit classes, package structure, middleware, or theme behavior for those named tools. The verified editor and inspection features documented here belong to the A2UI Composer. [docs/public/composer/index.md:1-49] [tools/composer/package.json:1-4]()

Sources: `docs/public/composer/index.md:1-49`; `tools/composer/package.json:1-4`

---

# Page: Composer (Visual UI Builder)

# Composer (Visual UI Builder)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/composer/.gitignore](tools/composer/.gitignore)
- [tools/composer/next.config.ts](tools/composer/next.config.ts)
- [tools/composer/package.json](tools/composer/package.json)
- [tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts](tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts)
- [tools/composer/src/app/theater/page.tsx](tools/composer/src/app/theater/page.tsx)
- [tools/composer/src/app/widget/[id]/page.tsx](tools/composer/src/app/widget/[id]/page.tsx)
- [tools/composer/src/components/editor/data-panel.test.tsx](tools/composer/src/components/editor/data-panel.test.tsx)
- [tools/composer/src/components/editor/editor-header.test.tsx](tools/composer/src/components/editor/editor-header.test.tsx)
- [tools/composer/src/components/editor/widget-editor.test.tsx](tools/composer/src/components/editor/widget-editor.test.tsx)
- [tools/composer/src/components/editor/widget-editor.tsx](tools/composer/src/components/editor/widget-editor.tsx)
- [tools/composer/src/components/layout/app-shell.tsx](tools/composer/src/components/layout/app-shell.tsx)
- [tools/composer/src/components/layout/sidebar-nav.tsx](tools/composer/src/components/layout/sidebar-nav.tsx)
- [tools/composer/src/components/main/create-widget.tsx](tools/composer/src/components/main/create-widget.tsx)
- [tools/composer/src/components/theater/useA2UISurface.ts](tools/composer/src/components/theater/useA2UISurface.ts)
- [tools/composer/src/contexts/widgets-context.test.tsx](tools/composer/src/contexts/widgets-context.test.tsx)
- [tools/composer/src/lib/storage.test.ts](tools/composer/src/lib/storage.test.ts)

</details>



The A2UI Composer is a Next.js-based visual development environment designed for building, testing, and debugging A2UI components and streaming scenarios. It provides a "Theater" mode for replaying protocol sequences and a "Widget Editor" for real-time UI construction with LLM assistance via CopilotKit.

## Architecture and Data Flow

The Composer is structured as a Next.js application leveraging framework-specific renderers (primarily React) to visualize A2UI JSON payloads. It utilizes a unified shell provided by `AppShell` which wraps the application in `CopilotKitProvider`, `SpecVersionProvider`, and `WidgetsProvider` [tools/composer/src/components/layout/app-shell.tsx:28-32]().

### Component Hierarchy and State Management
The system uses a centralized `widgets-context` to manage the lifecycle of UI components under development.

| Component | Responsibility | Source |
| :--- | :--- | :--- |
| `TheaterPage` | Orchestrates the playback of recorded streaming scenarios across different renderers (Lit, React, Angular). | [tools/composer/src/app/theater/page.tsx:69-73]() |
| `WidgetEditor` | Provides a split-pane interface for JSON editing, data model management, and live preview. | [tools/composer/src/components/editor/widget-editor.tsx:41-41]() |
| `useStreamingPlayer` | Custom hook managing the temporal state of a message stream (play, pause, seek, speed). | [tools/composer/src/app/theater/page.tsx:34-34]() |
| `useA2UISurface` | Hook that transforms raw protocol messages into a rendered UI state using `@a2ui/react`. | [tools/composer/src/components/theater/useA2UISurface.ts:32-32]()

### System Data Flow
The following diagram illustrates how raw scenario data is processed into a visual representation in Theater mode.

**Scenario Playback Flow**
```mermaid
graph TD
    subgraph "Data_Source"
        SC["scenarios"]
    end

    subgraph "Playback_Engine"
        USP["useStreamingPlayer"]
        CLK["Internal_Timer"]
    end

    subgraph "State_Transformation"
        AM["activeMessages"]
        UAS["useA2UISurface"]
        SM["A2UISurfaceState"]
    end

    subgraph "View_Layer"
        AVW["A2UIViewer"]
        RND["Renderer_React_Lit_Angular"]
    end

    SC -->|Load| USP
    CLK -->|Tick| USP
    USP -->|Filter_by_progress| AM
    AM --> UAS
    UAS -->|transpileToV0_8| SM
    SM --> AVW
    AVW --> RND
```
Sources: [tools/composer/src/app/theater/page.tsx:85-102](), [tools/composer/src/components/theater/useA2UISurface.ts:32-89](), [tools/composer/src/app/theater/page.tsx:39-39]()

## Theater Mode

Theater mode allows developers to step through complex streaming scenarios (e.g., a restaurant booking flow) to verify how different renderers handle incremental updates and data binding.

### Key Features
- **Renderer Switching**: Supports toggling between `Lit (Web Components)`, `React`, and `Angular` implementations to ensure cross-framework parity [tools/composer/src/app/theater/page.tsx:41-42]().
- **Playback Controls**: Includes play/pause, seeking via progress bar, and speed adjustments (managed by `useStreamingPlayer`) [tools/composer/src/app/theater/page.tsx:85-100]().
- **State Inspection**: Split panels show the raw event stream (`events`), the current resolved data model (`data`), and configuration settings (`config`) [tools/composer/src/app/theater/page.tsx:172-188]().
- **URL Syncing**: The current scenario, step, and renderer are persisted in the URL query parameters via `updateURL` for shareable debugging states [tools/composer/src/app/theater/page.tsx:45-52]().

### Surface Transformation
The `useA2UISurface` hook is critical for Theater mode. It iterates through the message stream, applies `transpileToV0_8` to normalize v0.9+ messages, and builds a `componentsMap` and `data` object to represent the current visual state [tools/composer/src/components/theater/useA2UISurface.ts:38-82](). It handles `beginRendering`, `surfaceUpdate`, and `dataModelUpdate` message types from the protocol [tools/composer/src/components/theater/useA2UISurface.ts:45-81]().

Sources: [tools/composer/src/app/theater/page.tsx:41-114](), [tools/composer/src/components/theater/useA2UISurface.ts:32-108]()

## Widget Editor

The Widget Editor is a real-time IDE for A2UI components, integrating the Monaco Editor for JSON authoring and a Data Panel for managing `DynamicValue` resolution.

### CopilotKit Integration
The editor utilizes CopilotKit to provide an LLM-powered "Co-developer" experience.

- **Agent Configuration**: The system defines specialized agents for protocol versions `v08` and `v09` in the runtime route, defaulting to `google/gemini-flash-latest` [tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts:48-69]().
- **Frontend Tools**: The `editWidget` tool allows the AI to programmatically update the data model or component structure via the `handler` function [tools/composer/src/components/editor/widget-editor.tsx:129-193]().
- **Context Injection**: The current component array and active data state are provided as context to the LLM using `useAgentContext` [tools/composer/src/components/editor/widget-editor.tsx:118-126]().

**AI-Driven Editing Flow**
```mermaid
sequenceDiagram
    participant User
    participant CopilotChat
    participant editWidget as "editWidget_Tool"
    participant Editor as "WidgetEditor_State"

    User->>CopilotChat: "Add a submit button"
    CopilotChat->>editWidget: call(components: "[...newButton]")
    editWidget->>Editor: handler({components})
    Editor->>Editor: handleComponentsChange(prettyJson)
    Editor->>Editor: updateWidget(id, {components})
    Editor-->>User: (UI Updates in PreviewPane)
```
Sources: [tools/composer/src/components/editor/widget-editor.tsx:129-193](), [tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts:62-69]()

### Data Panel
The Data Panel manages multiple "Data States" for a single widget. This allows developers to test how a component renders under different data conditions (e.g., "Empty State", "Populated State") by switching the `activeDataStateIndex` [tools/composer/src/components/editor/widget-editor.tsx:49-51](). It supports adding, renaming, updating, and deleting states, with each state represented as a JSON object edited via Monaco [tools/composer/src/components/editor/data-panel.test.tsx:42-50]().

## Implementation Details

### Dependencies
The Composer relies on core A2UI packages and modern web utilities:
- **@a2ui/react**: Primary renderer for the editor preview [tools/composer/package.json:23-23]().
- **@a2ui/web_core**: Protocol logic and signal-based reactivity [tools/composer/package.json:24-24]().
- **@monaco-editor/react**: High-performance code editing [tools/composer/package.json:28-28]().
- **@copilotkit/react-core**: AI orchestration [tools/composer/package.json:25-25]().
- **Next.js**: Application framework (v16.3.6) [tools/composer/package.json:38-38]().

### Build and Test
The project uses `wireit` for optimized builds, with dependencies on `web_core`, `lit`, and `react` renderer builds [tools/composer/package.json:79-86](). Testing is performed via `vitest` [tools/composer/package.json:75-75](). The build process also includes a `sync-gallery` script to pull in scenario data [tools/composer/package.json:6-7]().

Sources: [tools/composer/package.json:22-45](), [tools/composer/src/app/api/copilotkit/[[...slug]]/route.ts:29-46](), [tools/composer/package.json:79-110]()

---

# Page: build_catalog & CLI Tools

# build_catalog & CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-cli-binaries.yml](.github/workflows/release-cli-binaries.yml)
- [dart/a2ui_agent/pubspec.yaml](dart/a2ui_agent/pubspec.yaml)
- [dart/a2ui_cli/CHANGELOG.md](dart/a2ui_cli/CHANGELOG.md)
- [dart/a2ui_cli/README.md](dart/a2ui_cli/README.md)
- [dart/a2ui_cli/lib/src/analyzer/catalog_analyzer.dart](dart/a2ui_cli/lib/src/analyzer/catalog_analyzer.dart)
- [dart/a2ui_cli/lib/src/cli.dart](dart/a2ui_cli/lib/src/cli.dart)
- [dart/a2ui_cli/lib/src/commands/codegen_command.dart](dart/a2ui_cli/lib/src/commands/codegen_command.dart)
- [dart/a2ui_cli/lib/src/emitters/python/python_emitter.dart](dart/a2ui_cli/lib/src/emitters/python/python_emitter.dart)
- [dart/a2ui_cli/pubspec.yaml](dart/a2ui_cli/pubspec.yaml)
- [dart/a2ui_cli/test/cli_test.dart](dart/a2ui_cli/test/cli_test.dart)
- [dart/a2ui_cli/test/codegen_test.dart](dart/a2ui_cli/test/codegen_test.dart)
- [dart/a2ui_cli/tool/compile.dart](dart/a2ui_cli/tool/compile.dart)
- [dart/a2ui_core/pubspec.yaml](dart/a2ui_core/pubspec.yaml)
- [dart/a2ui_flutter/pubspec.yaml](dart/a2ui_flutter/pubspec.yaml)
- [lychee.toml](lychee.toml)
- [pyproject.toml](pyproject.toml)
- [python/a2ui_agent/src/a2ui/builder/README.md](python/a2ui_agent/src/a2ui/builder/README.md)
- [python/a2ui_agent/src/a2ui/builder/__init__.py](python/a2ui_agent/src/a2ui/builder/__init__.py)
- [tools/build_catalog/README.md](tools/build_catalog/README.md)
- [tools/build_catalog/assemble_catalog.py](tools/build_catalog/assemble_catalog.py)
- [tools/build_catalog/tests/fixtures/v0_8_custom_catalog.json](tools/build_catalog/tests/fixtures/v0_8_custom_catalog.json)
- [tools/build_catalog/tests/fixtures/v0_8_standard_catalog_definition.json](tools/build_catalog/tests/fixtures/v0_8_standard_catalog_definition.json)
- [tools/build_catalog/tests/test_assemble_catalog.py](tools/build_catalog/tests/test_assemble_catalog.py)
- [tools/build_catalog/tests/test_assemble_catalog_v08.py](tools/build_catalog/tests/test_assemble_catalog_v08.py)

</details>



The `build_catalog` tool is a Python-based utility designed to manage, bundle, and synthesize modular A2UI component and function catalogs into standalone, freestanding JSON Schema files [tools/build_catalog/README.md:1-10](). Starting with A2UI v0.9, catalogs are required to be freestanding (self-contained) to simplify LLM inference and dependency management, with the exception of `common_types` which are resolved by the SDK [tools/build_catalog/README.md:12-14]().

## Purpose and Logic

The core logic resides in `assemble_catalog.py`, which implements the `CatalogAssembler` class [tools/build_catalog/assemble_catalog.py:76-77](). This tool performs deep resolution of `$ref` pointers, merging multiple input schemas while protecting against circular dependencies [tools/build_catalog/README.md:16-29]().

### Data Flow and Entity Mapping

The following diagram illustrates how the command-line tool maps natural language requirements (like "extend the basic catalog") to specific code entities and processing stages.

**Assembly Process: Input to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        InputFiles["'my_catalog.json'"]
        VerFlag["'--version 0.9'"]
ExtendFlag["'--extend-basic-catalog'"]
    end

    subgraph "Code_Entity_Space_(assemble_catalog.py)"
        Main["main()_entry_point"]
        Detector["detect_local_overrides()"]
        Assembler["CatalogAssembler_Class"]
        Fetcher["fetch_json()"]
        Resolver["resolve_json_pointer()"]
        DefKeyGen["get_def_key()"]
    end

    InputFiles --> Main
    VerFlag --> Assembler
    ExtendFlag --> Assembler
    
    Main --> Detector
    Detector --> Assembler
    Assembler --> Fetcher
    Fetcher --> Resolver
    Resolver --> DefKeyGen
    DefKeyGen --> FinalSchema["Final_Bundled_JSON"]
```
Sources: [tools/build_catalog/assemble_catalog.py:76-185](), [tools/build_catalog/assemble_catalog.py:49-51]()

### Core Implementation Details

The `CatalogAssembler` handles the heavy lifting of schema synthesis:

1.  **Reference Interception**: The tool maintains an `INTERCEPT_MAP` that associates well-known filenames (e.g., `basic_catalog.json`, `standard_catalog_definition.json`) with official GitHub URLs based on the A2UI version [tools/build_catalog/assemble_catalog.py:81-97]().
2.  **Remote Fetching**: It uses `urllib.request` to fetch remote schemas with a 10-second timeout and custom User-Agent [tools/build_catalog/assemble_catalog.py:121-127]().
3.  **JSON Pointer Resolution**: The `resolve_json_pointer` method implements RFC 6901 escaping (e.g., `~1` to `/`) to navigate complex schema structures [tools/build_catalog/assemble_catalog.py:146-169]().
4.  **Unique Definition Keys**: To avoid collisions when merging, `get_def_key` generates unique identifiers for the `$defs` section by appending counters to conflicting names [tools/build_catalog/assemble_catalog.py:171-185]().

### Protocol Version Logic

The tool adjusts its behavior and source URLs based on the A2UI protocol version:

| Feature | v0.8 | v0.9 | v1.0 |
| :--- | :--- | :--- | :--- |
| **Basic Catalog File** | `standard_catalog_definition.json` | `basic_catalog.json` | `basic_catalog.json` |
| **URL Mapping** | `BASIC_CATALOG_URLS["0.8"]` | `BASIC_CATALOG_URLS["0.9"]` | `BASIC_CATALOG_URLS["1.0"]` |
| **Common Types** | N/A | Supported | Supported |
| **Theme Logic** | Uses `styles` key | Uses `theme` key in `$defs` | Uses `theme` key in `$defs` |

Sources: [tools/build_catalog/assemble_catalog.py:54-73](), [tools/build_catalog/tests/test_assemble_catalog_v08.py:45-55](), [tools/build_catalog/assemble_catalog.py:81-97]()

## Catalog Assembly Lifecycle

The following diagram traces the lifecycle of a catalog as it is processed from modular fragments into a single bundled file.

**Catalog Lifecycle Diagram**
```mermaid
sequenceDiagram
    participant CLI as "CLI (main)"
    participant CA as "CatalogAssembler"
    participant Cache as "file_cache"
    participant Net as "Remote GitHub/URL"

    CLI->>CA: __init__(version, local_paths)
    CLI->>CA: assemble(output_name, inputs)
    loop For each input
        CA->>CA: _process_schema(schema_data)
        CA->>CA: fetch_json(uri)
        alt is in Cache
            CA->>Cache: Get cached JSON
        else is Remote
            CA->>Net: GET basic_catalog.json
            Net-->>CA: JSON Data
        end
        CA->>CA: resolve_json_pointer()
        CA->>CA: get_def_key() (De-duplication)
    end
    CA->>CLI: return final_dict
    CLI->>CLI: write to disk (dist/)
```
Sources: [tools/build_catalog/assemble_catalog.py:115-134](), [tools/build_catalog/assemble_catalog.py:171-185](), [tools/build_catalog/README.md:111-119]()

## Testing and Fixtures

The tool includes a suite of tests to ensure correct assembly across protocol versions.

### v0.9 and v1.0 Assembly Tests
The `TestAssembleCatalog` class validates modern protocol features [tools/build_catalog/tests/test_assemble_catalog.py:28-30]():
*   **Local Assembly**: Verifies that `component1.json` and `component2.json` are merged into a single schema with correctly translated `$defs` [tools/build_catalog/tests/test_assemble_catalog.py:36-52]().
*   **Remote Fallback**: Mocks `urlopen` to ensure the tool correctly fetches the v1.0 basic catalog from GitHub when local paths are missing [tools/build_catalog/tests/test_assemble_catalog.py:78-98]().
*   **Common Types Interception**: Ensures references to `common_types.json` (e.g., `ComponentId`) are intercepted and resolved locally if provided [tools/build_catalog/tests/test_assemble_catalog.py:152-167]().
*   **Extension Logic**: Validates that `--extend-basic-catalog` (the `extend_basic` parameter in `assemble()`) injects all top-level components from the basic catalog into the output [tools/build_catalog/tests/test_assemble_catalog.py:100-114]().

### v0.8 Assembly Test
The `TestAssembleCatalogV08` class validates that legacy v0.8 catalogs are correctly handled [tools/build_catalog/tests/test_assemble_catalog_v08.py:26-30]():
*   **Local Assembly**: Verifies that local overrides for `standard_catalog_definition.json` are prioritized over remote URLs [tools/build_catalog/tests/test_assemble_catalog_v08.py:35-44]().
*   **Theme Verification**: Ensures that v0.8 `styles` are correctly mapped to the `theme` definition in the output `$defs` [tools/build_catalog/tests/test_assemble_catalog_v08.py:45-50]().
*   **Remote Fallback**: Verifies the tool targets the official v0.8 GitHub raw URL when no local path is provided [tools/build_catalog/tests/test_assemble_catalog_v08.py:56-77]().

### Test Fixtures
The tool uses minimal JSON fixtures to simulate complex catalog relationships:
*   **v0_8_standard_catalog_definition.json**: Defines a base `Text` component and `primaryColor` style [tools/build_catalog/tests/fixtures/v0_8_standard_catalog_definition.json:1-16]().
*   **v0_8_custom_catalog.json**: Demonstrates a custom component (`CustomV08Component`) that uses a `$ref` pointing to the standard catalog [tools/build_catalog/tests/fixtures/v0_8_custom_catalog.json:1-13]().

Sources: [tools/build_catalog/tests/test_assemble_catalog.py:28-167](), [tools/build_catalog/tests/test_assemble_catalog_v08.py:26-89](), [tools/build_catalog/tests/fixtures/v0_8_custom_catalog.json:1-13]()

## Usage and CLI

The tool is typically invoked via `uv run` to manage dependencies like `jsonschema` [tools/build_catalog/assemble_catalog.py:15-20]().

```bash
uv run tools/build_catalog/assemble_catalog.py \
  my_catalog.json \
  --output-name extended_catalog \
  --extend-basic-catalog \
  --version 0.9
```

### Key Arguments
*   `inputs`: Local paths or URLs to catalog JSON files [tools/build_catalog/README.md:47]().
*   `--extend-basic-catalog`: Forces the inclusion of the entire Basic Catalog in the output, even if not explicitly referenced [tools/build_catalog/README.md:54-56]().
*   `--catalog-id`: Sets the `urn:a2ui:catalog:...` identifier in the resulting schema [tools/build_catalog/README.md:51]().
*   `--version`: Specifies the A2UI version (`0.8`, `0.9`, or `1.0`) for official catalog resolution [tools/build_catalog/README.md:52-53]().

Sources: [tools/build_catalog/README.md:39-58]()

## Dart `a2ui_cli` Catalog Analysis and Codegen

The `dart/a2ui_cli` package provides command-line tools for analyzing A2UI catalogs and generating Dart code [dart/a2ui_cli/pubspec.yaml:15-16](). This CLI tool is essential for developers working with Dart-based A2UI renderers or agents, offering capabilities to inspect catalog structures and generate boilerplate code.

### Purpose and Features

The `a2ui_cli` tool aims to:
*   **Analyze Catalogs**: Provide insights into the structure and content of A2UI catalogs, including components, functions, and their properties.
*   **Codegen**: Generate Dart classes and other artifacts from A2UI catalog definitions, streamlining development by automating repetitive coding tasks [dart/a2ui_cli/CHANGELOG.md:6-7]().

### Core Components

The `a2ui_cli` package is structured around several key Dart files:

*   `bin/a2ui.dart`: The main entry point for the CLI application. This file parses command-line arguments and dispatches to the appropriate sub-commands [dart/a2ui_cli/pubspec.yaml:35]().
*   `lib/src/cli.dart`: Defines the `A2uiCommandRunner` which handles top-level commands like `codegen` and flags like `--version` [dart/a2ui_cli/lib/src/cli.dart:31-49]().
*   `lib/src/commands/codegen_command.dart`: Implements the `codegen` command, responsible for generating code from catalog schemas [dart/a2ui_cli/lib/src/cli.dart:48]().
*   `lib/src/analyzer/catalog_analyzer.dart`: Contains the logic for parsing and analyzing A2UI catalog JSON schemas. It understands the structure of `CatalogDefinition` and extracts relevant information.
*   `lib/src/emitters/python/python_emitter.dart`: An example of a code emitter, specifically for generating Python client component builders [dart/a2ui_cli/CHANGELOG.md:6]().

### CLI Usage and Versioning

The `a2ui_cli` tool supports standard CLI arguments:
*   `--help` or `-h`: Displays top-level help [dart/a2ui_cli/lib/src/cli.dart:43-46]().
*   `--version` or `-v`: Outputs the current version of the CLI [dart/a2ui_cli/lib/src/cli.dart:58-60](). The version can be overridden at compile-time using `-DCLI_VERSION=<version>` [dart/a2ui_cli/lib/src/cli.dart:26-29]().

**Example:**
```bash
a2ui --version
# Output: 0.1.0
```
Sources: [dart/a2ui_cli/lib/src/cli.dart:26-60](), [dart/a2ui_cli/test/cli_test.dart:76-112]()

### Codegen Command

The `codegen` command is used to generate typesafe component builders from catalog schemas. It supports protocol versions 0.9, 0.9.1, and 1.0 [dart/a2ui_cli/CHANGELOG.md:6]().

**Usage:**
```bash
a2ui codegen -c <CATALOG_FILE> -o <OUTPUT_DIRECTORY>
```

*   `-c`, `--catalog`: Path to the input catalog JSON file.
*   `-o`, `--out`: Output directory for the generated code.

The `codegen` command intelligently resolves `$defs/Child` references and targets the correct builder version (e.g., `a2ui.builder.v1_0` for v1.0 catalogs) [dart/a2ui_cli/CHANGELOG.md:7-8]().

**Codegen Workflow**
```mermaid
graph TD
    A[User runs 'a2ui codegen'] --> B{CodegenCommand.run()};
    B --> C[Read Catalog JSON];
    C --> D{Determine Protocol Version};
    D -- "v1.0" --> E[Generate Python v1.0 Builders];
    D -- "v0.9/v0.9.1" --> F[Generate Python v0.9/v0.9.1 Builders];
    E --> G[Write .py files to output dir];
    F --> G;
    G --> H[Success/Error Message];
```
Sources: [dart/a2ui_cli/lib/src/commands/codegen_command.dart](), [dart/a2ui_cli/test/cli_test.dart:113-154](), [dart/a2ui_cli/CHANGELOG.md:6-8]()

### Release and Compilation

The `a2ui_cli` binaries are released via a GitHub Actions workflow that builds for multiple platforms (Linux, macOS, Windows) [tools/build_catalog/README.md:1-119](). The `tool/compile.dart` script handles the native compilation using `dart compile exe`, injecting the correct version from `pubspec.yaml` or a provided argument [dart/a2ui_cli/tool/compile.dart:133-137]().

Sources: [dart/a2ui_cli/tool/compile.dart:15-167](), [.github/workflows/release-cli-binaries.yml:15-187]()

---

# Page: CI/CD & Infrastructure

# CI/CD & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/community_code.yml](.github/workflows/community_code.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/kotlin_agent_sdk_build_and_test.yml](.github/workflows/kotlin_agent_sdk_build_and_test.yml)
- [.github/workflows/presubmit-lint.yml](.github/workflows/presubmit-lint.yml)
- [.github/workflows/python_ci.yml](.github/workflows/python_ci.yml)
- [.github/workflows/run_evals.yml](.github/workflows/run_evals.yml)
- [.github/workflows/swift_build_and_test.yml](.github/workflows/swift_build_and_test.yml)
- [.github/workflows/triage.yml](.github/workflows/triage.yml)
- [.github/workflows/validate_blueprints.yml](.github/workflows/validate_blueprints.yml)
- [.github/workflows/validate_specifications.yml](.github/workflows/validate_specifications.yml)
- [.github/workflows/web_ci.yml](.github/workflows/web_ci.yml)
- [.github/workflows/weekly-audit.yml](.github/workflows/weekly-audit.yml)
- [scripts/triage.mjs](scripts/triage.mjs)
- [scripts/triage.test.mjs](scripts/triage.test.mjs)
- [swift/core/Sources/A2UICore/Models/Resolved+Conformances.swift](swift/core/Sources/A2UICore/Models/Resolved+Conformances.swift)

</details>



The A2UI project utilizes a robust CI/CD system based on GitHub Actions to manage its multi-language monorepo. The infrastructure is designed to handle complex build dependencies across TypeScript/JavaScript, Python, Kotlin, Swift, and Dart, ensuring that changes to core protocol logic are validated across all downstream renderers and SDKs.

## Infrastructure Overview

The repository manages dependencies using a combination of `yarn` (for web renderers and tools), `uv` (for Python SDKs and evals), `gradle` (for Kotlin), and `flutter` (for Dart packages). A key characteristic of the build system is the **dependency graph**, where `@a2ui/web_core` serves as the foundation for framework-specific renderers, which in turn support sample applications and developer tools.

### Build Dependency Graph
The following diagram illustrates how core packages propagate through the build system and are associated with specific CI triggers.

**Build Propagation and CI Logic**
```mermaid
graph TD
    subgraph "Specification Layer"
        spec["specification/vX_Y"]
    end

    subgraph "Core Logic"
        web_core["@a2ui/web_core"]
        md_it["@a2ui/markdown-it"]
    end

    subgraph "Framework Renderers"
        ang["@a2ui/angular"]
        lit["@a2ui/lit"]
        react["@a2ui/react"]
    end

    subgraph "Tools & Samples"
        editor["@a2ui/editor"]
        composer["A2UI Composer"]
        samples["Client Samples"]
    end

    spec --> web_core
    web_core --> ang
    web_core --> lit
    web_core --> react
    md_it --> react
    lit --> editor
    lit --> composer
    ang --> samples
    react --> samples

    style spec stroke-dasharray: 5 5
```
Sources: [.github/workflows/web_ci.yml:50-75](), [.github/workflows/validate_specifications.yml:20-28](), [.github/workflows/python_ci.yml:20-38]()

## Workflow Pipelines

The CI system is divided into granular workflows triggered by path-specific changes using `dorny/paths-filter` [.github/workflows/web_ci.yml:46-47](). This prevents unnecessary builds while ensuring full coverage for affected components.

- **Web and Node.js CI**: The primary pipeline for web assets, covering `ci-renderers`, `ci-tools`, and `ci-samples` [.github/workflows/web_ci.yml:76-148]().
- **Python CI**: Validates Python SDKs, conformance, and agent-related components via `python_ci.yml` [.github/workflows/python_ci.yml:15](). It also includes checks for generated Express parsers and Python runtime tests for the Dart CLI.
- **Kotlin Agent SDK**: Builds and tests the Kotlin agent SDK, including formatting checks, using `kotlin_agent_sdk_build_and_test.yml` [.github/workflows/kotlin_agent_sdk_build_and_test.yml:15]().
- **Swift Core**: Validates the Swift core SDK, including running tests, via `swift_build_and_test.yml` [.github/workflows/swift_build_and_test.yml:15]().
- **Documentation**: The `docs.yml` workflow builds and deploys the MkDocs documentation site, including schema copying and admonition conversion [.github/workflows/docs.yml:24-28]().
- **Evaluation Framework**: The `run_evals.yml` workflow executes LLM-based evaluations for Python, TypeScript, and Dart SDKs, with scheduled runs to catch regressions [.github/workflows/run_evals.yml:15-46]().
- **Presubmit Lint**: The `presubmit-lint.yml` workflow performs static checks, license header validation, and formatting checks across all languages using `fix_format.sh` [.github/workflows/presubmit-lint.yml:15-101]().
- **Triage**: The `triage.yml` workflow automates flagging and unflagging issues and PRs based on predefined rules, ensuring timely attention to items needing review [.github/workflows/triage.yml:23-45]().

For details, see [Workflow Pipelines](#8.1).

## Workspace Management & Caching

The project employs a multi-layered caching strategy to optimize build times in GitHub Actions, specifically targeting `node_modules`, `uv` environments, and `wireit` execution states.

| Tool | Purpose | Configuration Site |
| :--- | :--- | :--- |
| **yarn** | Manages web workspaces and dependencies with `corepack` [.github/workflows/validate_specifications.yml:51](). | `package.json` |
| **uv** | Manages Python environments and SDK builds [.github/workflows/python_ci.yml:86](). | `pyproject.toml` [[tool.uv.workspace]] [pyproject.toml:25-44]() |
| **wireit** | Provides incremental build capabilities and caching [.github/workflows/web_ci.yml:115](). | `package.json` scripts |
| **gradle** | Manages Kotlin SDK builds and testing [.github/workflows/kotlin_agent_sdk_build_and_test.yml:67](). | `kotlin/agent_sdk_legacy/gradlew` [kotlin/agent_sdk_legacy/gradlew]() |

### GitHub Actions Cache Strategy
The CI workflows use `google/wireit` action to persist the `.wireit` directory [.github/workflows/web_ci.yml:115](), and `actions/setup-node` to cache `yarn` dependencies [.github/workflows/validate_specifications.yml:57-59](). Python environments are managed by `uv`, which uses `uv.lock` for deterministic resolution [uv.lock:1-36]().

Sources: [.github/workflows/web_ci.yml:115](), [.github/workflows/validate_specifications.yml:57-59](), [.github/workflows/python_ci.yml:86](), [pyproject.toml:25-44]()

## Repository Scripts

Standardized scripts in the `scripts/` directory ensure environment consistency across developer machines and CI runners.

- **`fix_format.sh`**: A unified formatter orchestrating `prettier` (JS/TS), `pyink` (Python), `dart format` (Flutter), `swift-format` (Swift), and `ktfmt` (Kotlin) [scripts/fix_format.sh:42-160]().
- **`create_issue.sh`**: Automatically generates GitHub issues when scheduled CI tasks (like E2E or Evals) fail on the `main` branch [.github/workflows/run_evals.yml:113]().
- **`setup-node` Action**: A composite action that configures Corepack, Node.js, and Yarn with immutable installs.
- **`run_skills_tests.py`**: Executes unit tests for agent skills, ensuring their functionality [.github/workflows/python_ci.yml:126]().

**Code Entity Association**
```mermaid
graph LR
    subgraph "Scripts & CI Entities"
        fmt_script["scripts/fix_format.sh"]
        issue_script["scripts/create_issue.sh"]
        license_check["addlicense"]
        uv_tool["uv"]
        run_skills_tests["scripts/run_skills_tests.py"]
    end

    subgraph "CI Workflows"
        fmt_wf["Presubmit Lint (format-check)"]
        lic_wf["Presubmit Lint (static-checks)"]
        eval_wf["Run A2UI Evals"]
        python_ci_wf["Python CI"]
    end

    fmt_script -- "Called by" --> fmt_wf
    issue_script -- "Reports failures for" --> eval_wf
    license_check -- "Used by" --> lic_wf
    uv_tool -- "Used in" --> python_ci_wf
    run_skills_tests -- "Called by" --> python_ci_wf
```
Sources: [scripts/fix_format.sh:28-31](), [.github/workflows/presubmit-lint.yml:15-101](), [.github/workflows/run_evals.yml:113](), [.github/workflows/python_ci.yml:126]()

## Releases & Publishing

The project includes release pipelines for publishing packages to various ecosystems. The `ci-renderers` job explicitly verifies the NPM publish script integrity by running `publish_npm.test.mjs` [.github/workflows/web_ci.yml:123](). Python packages are similarly built using `uv build --all` in CI [.github/workflows/python_ci.yml:124]().

For details, see [Releases & Publishing](#8.2).

## Spec-Driven Development (SDD) & Blueprints

The CI infrastructure supports the SDD methodology by running `validate_specifications.yml` [.github/workflows/validate_specifications.yml:15]() to ensure that all JSON examples in the `specification/` directory adhere to the latest schema definitions. Additionally, `validate_blueprints.yml` ensures the integrity and correctness of the `blueprints/` directory, which defines module and feature structures.

For details, see [Spec-Driven Development (SDD) & Blueprints](#8.3).

Sources: [.github/workflows/web_ci.yml:123](), [.github/workflows/python_ci.yml:124](), [.github/workflows/validate_specifications.yml:68](), [.github/workflows/validate_blueprints.yml]()

---

# Page: Workflow Pipelines

# Workflow Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/a2ui-issue-triage/README.md](.agents/skills/a2ui-issue-triage/README.md)
- [.agents/skills/a2ui-issue-triage/SKILL.md](.agents/skills/a2ui-issue-triage/SKILL.md)
- [.agents/skills/a2ui-issue-triage/assets/triage_dashboard.html](.agents/skills/a2ui-issue-triage/assets/triage_dashboard.html)
- [.agents/skills/a2ui-issue-triage/references/triage_criteria.md](.agents/skills/a2ui-issue-triage/references/triage_criteria.md)
- [.agents/skills/a2ui-issue-triage/scripts/apply_triage.py](.agents/skills/a2ui-issue-triage/scripts/apply_triage.py)
- [.agents/skills/a2ui-issue-triage/scripts/fetch_issues.py](.agents/skills/a2ui-issue-triage/scripts/fetch_issues.py)
- [.agents/skills/a2ui-issue-triage/scripts/launch_dashboard.py](.agents/skills/a2ui-issue-triage/scripts/launch_dashboard.py)
- [.agents/skills/a2ui-issue-triage/scripts/suggest_triage.py](.agents/skills/a2ui-issue-triage/scripts/suggest_triage.py)
- [.agents/skills/a2ui-issue-triage/scripts/test_apply_triage.py](.agents/skills/a2ui-issue-triage/scripts/test_apply_triage.py)
- [.agents/skills/a2ui-issue-triage/scripts/test_fetch_issues.py](.agents/skills/a2ui-issue-triage/scripts/test_fetch_issues.py)
- [.agents/skills/a2ui-issue-triage/scripts/test_launch_dashboard.py](.agents/skills/a2ui-issue-triage/scripts/test_launch_dashboard.py)
- [.agents/skills/a2ui-issue-triage/scripts/test_suggest_triage.py](.agents/skills/a2ui-issue-triage/scripts/test_suggest_triage.py)
- [.github/workflows/community_code.yml](.github/workflows/community_code.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/e2e_test.yml](.github/workflows/e2e_test.yml)
- [.github/workflows/flutter_packages_test.yml](.github/workflows/flutter_packages_test.yml)
- [.github/workflows/kotlin_agent_sdk_build_and_test.yml](.github/workflows/kotlin_agent_sdk_build_and_test.yml)
- [.github/workflows/presubmit-lint.yml](.github/workflows/presubmit-lint.yml)
- [.github/workflows/python_ci.yml](.github/workflows/python_ci.yml)
- [.github/workflows/run_evals.yml](.github/workflows/run_evals.yml)
- [.github/workflows/swift_build_and_test.yml](.github/workflows/swift_build_and_test.yml)
- [.github/workflows/triage.yml](.github/workflows/triage.yml)
- [.github/workflows/validate_blueprints.yml](.github/workflows/validate_blueprints.yml)
- [.github/workflows/validate_specifications.yml](.github/workflows/validate_specifications.yml)
- [.github/workflows/web_ci.yml](.github/workflows/web_ci.yml)
- [.github/workflows/weekly-audit.yml](.github/workflows/weekly-audit.yml)
- [dart/a2ui_flutter/README.md](dart/a2ui_flutter/README.md)
- [pubspec.yaml](pubspec.yaml)
- [samples/client/flutter/README.md](samples/client/flutter/README.md)
- [scripts/create_issue.sh](scripts/create_issue.sh)
- [scripts/e2e_test.sh](scripts/e2e_test.sh)
- [scripts/triage.mjs](scripts/triage.mjs)
- [scripts/triage.test.mjs](scripts/triage.test.mjs)
- [swift/core/Sources/A2UICore/Models/Resolved+Conformances.swift](swift/core/Sources/A2UICore/Models/Resolved+Conformances.swift)

</details>



The A2UI project utilizes GitHub Actions to manage a complex build dependency graph across multiple languages (TypeScript/JavaScript, Python, Kotlin, Dart, Swift) and frameworks (Angular, React, Lit, Flutter). These pipelines ensure protocol compliance, cross-renderer parity, and SDK stability through automated linting, unit testing, and evaluation.

## Core Infrastructure & Static Analysis

The repository enforces unified formatting and license compliance across all languages using a central script and a dedicated presubmit workflow.

### Presubmit Linting and Formatting
The `Presubmit Lint` workflow `[.github/workflows/presubmit-lint.yml:15-16]()` performs several static checks:
*   **Private Index Check**: Scans `uv.lock` files for forbidden internal URLs like `us-python.pkg.dev` `[.github/workflows/presubmit-lint.yml:38-52]()`.
*   **License Headers**: Uses `addlicense` to verify Apache 2.0 headers across the codebase, ignoring generated files and lockfiles `[.github/workflows/presubmit-lint.yml:59-75]()`.
*   **Formatting Enforcement**: Executes `scripts/fix_format.sh` with the `--check` flag `[.github/workflows/presubmit-lint.yml:89-90]()`.
*   **Workspace Lint**: Runs `yarn lint:all` to check for TypeScript/JavaScript linting errors across the monorepo `[.github/workflows/presubmit-lint.yml:101]()`.

The `fix_format.sh` script coordinates:
*   **Prettier**: For Node/Web assets and general files `[scripts/fix_format.sh:42-57]()`.
*   **Pyink**: For Python SDKs, samples, and specification proposals `[scripts/fix_format.sh:59-64]()`.
*   **Dart Format**: For Flutter/Dart codebases `[scripts/fix_format.sh:66-100]()`.
*   **Swift Format**: For the Swift `JSONSchema` core `[scripts/fix_format.sh:102-113]()`.

**Sources:** `[.github/workflows/presubmit-lint.yml:1-101]()`, `[scripts/fix_format.sh:1-116]()`

---

## Web Renderer & Node.js CI

Web assets follow a strict dependency hierarchy: `web_core` → Framework Renderers → Tools/Samples. This is managed primarily via the `Web and Node.js CI` workflow.

### Web CI (`web_ci.yml`)
This workflow uses `dorny/paths-filter` to optimize runs based on modified files `[.github/workflows/web_ci.yml:46-74]()`.
*   **ci-renderers**: Builds and tests packages in `typescript/**` using `yarn workspaces foreach` `[.github/workflows/web_ci.yml:109-110]()`. It also verifies the NPM publishing logic by running `publish_npm.test.mjs` `[.github/workflows/web_ci.yml:114-115]()`.
*   **ci-timing**: Runs performance-sensitive timing tests for `@a2ui/web_core` and `@a2ui/agent` in isolation `[.github/workflows/web_ci.yml:131-157]()`.
*   **ci-tools**: Builds and tests internal tools like the Editor, Inspector, and Composer `[.github/workflows/web_ci.yml:160-172]()`.
*   **ci-samples**: Validates client-side samples (Angular, Lit, React) `[.github/workflows/web_ci.yml:175-187]()`.
*   **ci-scripts**: Tests repository automation scripts (e.g., the triage bot) using Node's built-in test runner `[.github/workflows/web_ci.yml:190-201]()`.
*   **ci-other**: Builds `@a2ui/web_core` and other workspaces that don't fit into the above categories `[.github/workflows/web_ci.yml:204-216]()`.

### Specification Validation
The `Validate A2UI specification examples` workflow ensures that JSON examples within the `specification/` directory are valid according to the protocol schemas by running `specification/scripts/validate.py` `[.github/workflows/validate_specifications.yml:15-68]()`.

**Sources:** `[.github/workflows/web_ci.yml:1-172]()`, `[.github/workflows/validate_specifications.yml:1-68]()`

---

## Agent SDK Pipelines

These pipelines ensure that the Python, Kotlin, and Swift SDKs correctly implement the A2UI protocol versions and maintain conformance.

### Kotlin Agent SDK
The `A2UI-agent Kotlin SDK` workflow `[.github/workflows/kotlin_agent_sdk_build_and_test.yml:15]()` is triggered on pushes and pull requests affecting `kotlin/agent_sdk_legacy/**`, `specification/**/json/**`, `specification/inference_formats/**`, and `conformance/**` `[.github/workflows/kotlin_agent_sdk_build_and_test.yml:18-32]()`.
*   **Environment**: Runs on `ubuntu-latest` and sets up JDK 21 `[.github/workflows/kotlin_agent_sdk_build_and_test.yml:42-55]()`.
*   **Tasks**: Executes `ktfmtCheck` for formatting and `./gradlew test --info` for unit tests within the `kotlin/agent_sdk_legacy` directory `[.github/workflows/kotlin_agent_sdk_build_and_test.yml:62-67]()`.

### Python Agent SDK
Managed via the `Python CI` workflow `[.github/workflows/python_ci.yml:15]()`, it uses `uv` for dependency management `[.github/workflows/python_ci.yml:86]()`. This workflow is triggered by changes in `python/**`, `specification/**`, `catalogs/**`, `conformance/**`, `samples/agent/adk/**`, `.agents/skills/**`, `dart/a2ui_cli/**`, and related workflow files `[.github/workflows/python_ci.yml:18-47]()`.
*   **Version Tag Verification**: Checks that SDK version tags are reachable to ensure correct versioning `[.github/workflows/python_ci.yml:68-84]()`.
*   **Dependency Isolation Check**: Verifies that the agent SDK installs without pulling in agent frameworks `[.github/workflows/python_ci.yml:88-98]()`.
*   **Express Parser Check**: Runs a script to check the generated Express parser `[.github/workflows/python_ci.yml:104-105]()`.
*   **Formatting**: Runs `uv run pyink --check .` `[.github/workflows/python_ci.yml:107-108]()`.
*   **Type Checking**: Runs `uv run --all-packages mypy .` `[.github/workflows/python_ci.yml:110-112]()`.
*   **Unit Tests**: Executes `uv run pytest` for Python unit tests `[.github/workflows/python_ci.yml:114-115]()`.
*   **CLI Python Runtime Tests**: Runs Flutter tests that interact with the Python runtime `[.github/workflows/python_ci.yml:119-123]()`.
*   **Build All Packages**: Builds all Python packages using `uv build --all` `[.github/workflows/python_ci.yml:125-126]()`.
*   **Skills Unit Tests**: Runs unit tests for agent skills `[.github/workflows/python_ci.yml:128]()`.
*   **Workflow Script Unit Tests**: Runs unit tests for GitHub workflow scripts `[.github/workflows/python_ci.yml:128]()`.
*   **Python Performance Tests**: A separate job `python-performance` runs performance-sensitive tests to avoid interference from other tests `[.github/workflows/python_ci.yml:135-146]()`.

### Swift Core SDK
The `Swift Core (iOS)` workflow `[.github/workflows/swift_build_and_test.yml:15]()` runs on `macos-latest`.
*   **Unit Tests**: Executes `swift test --enable-swift-testing` to validate the core logic `[.github/workflows/swift_build_and_test.yml:57-58]()`.
*   **iOS Build**: Builds package libraries and the sample app for the iOS Simulator to ensure iOS compatibility `[.github/workflows/swift_build_and_test.yml:60-110]()`.

**Sources:** `[.github/workflows/kotlin_agent_sdk_build_and_test.yml:1-67]()`, `[.github/workflows/python_ci.yml:1-146]()`, `[.github/workflows/swift_build_and_test.yml:1-110]()`

---

## Documentation & Repository Health

### Docs Workflow (`docs.yml`)
The `Docs` workflow `[.github/workflows/docs.yml:23]()` builds and publishes the MkDocs documentation site.
*   **Trigger**: Runs on pushes to `main` and pull requests affecting documentation source files `[.github/workflows/docs.yml:26-39]()`.
*   **Conditional Execution**: Uses `dorny/paths-filter` to determine if documentation changes warrant a build `[.github/workflows/docs.yml:57-70]()`.
*   **Schema Copying**: Copies specification schemas and catalog definitions into the `docs/public/specification/` directory, flattening versioned JSON for clean URLs `[.github/workflows/docs.yml:107-125]()`.
*   **Admonition Conversion**: Converts GitHub-style admonitions to MkDocs format using `docs/scripts/convert_docs.py` `[.github/workflows/docs.yml:127-128]()`.
*   **Build & Deploy**: On `pull_request` events, it performs a build-only check `[.github/workflows/docs.yml:130-132]()`. On `push` to `main`, it deploys the site to GitHub Pages via `mkdocs gh-deploy` `[.github/workflows/docs.yml:161-163]()`.
*   **Link Verification**: For pull requests, it uses `lycheeverse/lychee-action` to verify Markdown links, checking for broken internal paths and dead external URLs `[.github/workflows/docs.yml:136-159]()`. The `lychee.toml` configuration specifies accepted status codes, retries, timeouts, and excluded URLs `[lychee.toml:23-68]()`.

### Triage Workflow (`triage.yml`)
The `Flag/Unflag issues and PRs` workflow `[.github/workflows/triage.yml:23]()` automates the management of `status: needs-triage` and `status: waiting-for-author-response` labels on issues and pull requests.
*   **Trigger**: Runs daily on a schedule (`0 15 * * *` UTC) and on various issue and pull request events (opened, edited, labeled, commented, reviewed) `[.github/workflows/triage.yml:28-38]()`.
*   **Concurrency**: Uses a `concurrency` group to manage runs, ensuring that multiple concurrent events don't exhaust API rate limits `[.github/workflows/triage.yml:55-59]()`.
*   **Logic**: Executes `scripts/triage.mjs` `[.github/workflows/triage.yml:97-98]()`, which contains the rules for flagging items `[scripts/triage.mjs:17-170]()`.
    *   **`WAITING_LABEL`**: `status: waiting-for-author-response` `[scripts/triage.mjs:31]()`.
    *   **`FLAG_LABEL`**: `status: needs-triage` `[scripts/triage.mjs:32]()`.
    *   **`ASSIGNED_FOR_TRIAGE_LABEL`**: `status: assigned-for-triage` `[scripts/triage.mjs:33]()`.
    *   **`PRIORITY_LABELS`**: `P0` through `P4` `[scripts/triage.mjs:34]()`.
    *   **`TRIAGE_ASSIGNMENT_DAYS`**: 14 days `[scripts/triage.mjs:38]()`.
    *   **`ASSIGNEE_REQUIRED_PRIORITIES`**: `P0`, `P1` `[scripts/triage.mjs:42]()`.
    *   **`STALE_DAYS`**: Defines staleness thresholds for `P0` (1 day) and `P1` (30 days) `[scripts/triage.mjs:47]()`.
    *   **`lastHumanContribution`**: Identifies the most recent non-bot contribution to an item `[scripts/triage.mjs:81-96]()`.
    *   **`externalHasResponded`**: Determines if an external contributor has responded since the `WAITING_LABEL` was applied `[scripts/triage.mjs:113-120]()`.
    *   **`flagReason`**: Returns a human-readable reason why an item should be flagged `[scripts/triage.mjs:128-157]()`.
*   **Permissions**: Requires `issues: write` and `pull-requests: write` permissions to manage labels and comments `[.github/workflows/triage.yml:78-80]()`.

### Weekly Audit (`weekly-audit.yml`)
The `Weekly Audit` workflow runs on a schedule (`0 0 * * 0` UTC, every Sunday) `[.github/workflows/weekly-audit.yml:18-20]()`. It executes `scripts/run_skills_tests.py` with the `audit` skill `[.github/workflows/weekly-audit.yml:34-35]()`. This skill likely performs checks for repository health, consistency, or other automated audits.

### Community Code (`community_code.yml`)
The `Community Code` workflow `[.github/workflows/community_code.yml:15]()` is triggered by pull requests from forks `[.github/workflows/community_code.yml:20-22]()`. It runs `scripts/run_skills_tests.py` with the `community_code` skill `[.github/workflows/community_code.yml:36-37]()`. This is likely used to validate contributions from external users, potentially running a subset of checks or specific validations relevant to community contributions.

### Pub Health (`pub_health.yml`)
The `Pub Health` workflow `[.github/workflows/pub_health.yml:15]()` runs on a schedule (`0 0 * * *` UTC, daily) `[.github/workflows/pub_health.yml:28-30]()` and on pushes to `main` affecting Dart files `[.github/workflows/pub_health.yml:18-26]()`. It executes `dart/a2ui_cli/bin/a2ui_cli.dart` with the `pub-health` command `[.github/workflows/pub_health.yml:41]()`. This tool likely checks the health and consistency of Dart packages published to pub.dev.

**Sources:** `[.github/workflows/docs.yml:1-163]()`, `[lychee.toml:1-85]()`, `[.github/workflows/triage.yml:1-98]()`, `[scripts/triage.mjs:1-157]()`, `[scripts/triage.test.mjs:1-177]()`, `[.github/workflows/weekly-audit.yml:1-38]()`, `[.github/workflows/community_code.yml:1-40]()`, `[.github/workflows/pub_health.yml:1-41]()`

---

## Testing & Evaluation

### E2E Tests
The `E2E Tests` workflow `[.github/workflows/e2e_test.yml:15]()` runs daily on a schedule (`30 1 * * *` UTC) and on manual `workflow_dispatch` `[.github/workflows/e2e_test.yml:21-26]()`. It ensures the full Agent-to-Renderer flow works with live LLM calls.
*   **Environment**: Requires `REPO_GEMINI_API_KEY` to be set in secrets `[.github/workflows/e2e_test.yml:40-41]()`.
*   **Execution**: Installs Flutter and `uv`, then executes `scripts/e2e_test.sh` `[.github/workflows/e2e_test.yml:46-79]()`.
*   **Alerting**: If tests fail on the `main` branch, it triggers `scripts/create_issue.sh` to log a failure issue `[.github/workflows/e2e_test.yml:81-84]()`.

### Evaluation Framework (`run_evals.yml`)
The `Run A2UI Evals` workflow `[.github/workflows/run_evals.yml:15]()` executes the Inspect AI-based evaluation framework to measure LLM performance in generating A2UI JSON. It runs on pushes to `main`, pull requests affecting `eval/**`, `specification/**`, `catalogs/**`, and SDK directories, and daily on a schedule (`0 0 * * *` UTC) `[.github/workflows/run_evals.yml:18-45]()`.
*   **Secrets Check**: Verifies the presence of `TRANSCRYPT_PASSWORD` and `REPO_GEMINI_API_KEY` `[.github/workflows/run_evals.yml:64-79]()`.
*   **Data Security**: Uses `transcrypt` to decrypt the evaluation datasets, requiring `TRANSCRYPT_PASSWORD` `[.github/workflows/run_evals.yml:87-92]()`.
*   **Execution**: Runs `eval/bin/run_ci_evals.py` with specified strategies (e.g., `direct`, `subagent_tool`, `express`) and a `--threshold 90` requirement `[.github/workflows/run_evals.yml:102-107]()`.
*   **Reporting**: Generates a summary and creates a GitHub issue on failure via `scripts/create_issue.sh` `[.github/workflows/run_evals.yml:109-113]()`.

### Flutter Packages Test (`flutter_packages_test.yml`)
The `Flutter Packages Test` workflow `[.github/workflows/flutter_packages_test.yml:15]()` runs on pushes and pull requests affecting `dart/a2ui_flutter/**`, `dart/a2ui_core/**`, `dart/a2ui_agent/**`, `dart/a2ui_cli/**`, `conformance/**`, `specification/**`, and `catalogs/**` `[.github/workflows/flutter_packages_test.yml:18-32]()`.
*   **Environment**: Sets up Flutter `beta` channel `[.github/workflows/flutter_packages_test.yml:48-51]()`.
*   **Dependencies**: Caches pub dependencies and runs `flutter pub get` `[.github/workflows/flutter_packages_test.yml:53-62]()`.
*   **Tests**: Executes `flutter test` for `a2ui_core`, `a2ui_agent`, `a2ui_flutter`, and `a2ui_cli` packages `[.github/workflows/flutter_packages_test.yml:64-80]()`.

### Validate Blueprints (`validate_blueprints.yml`)
The `Validate Blueprints` workflow `[.github/workflows/validate_blueprints.yml:15]()` runs on pushes to `main` and pull requests affecting `blueprints/**` or `scripts/validate_blueprints.py` `[.github/workflows/validate_blueprints.yml:18-27]()`. It executes `scripts/validate_blueprints.py` to ensure the integrity and correctness of the codebase blueprints `[.github/workflows/validate_blueprints.yml:44-45]()`.

**Sources:** `[.github/workflows/e2e_test.yml:1-84]()`, `[.github/workflows/run_evals.yml:1-113]()`, `[.github/workflows/flutter_packages_test.yml:1-80]()`, `[.github/workflows/validate_blueprints.yml:1-46]()`

---

## Data Flow & Entity Mapping

### Pipeline Dependency Graph
This diagram illustrates how code entities are processed through the CI pipelines.

```mermaid
graph TD
    subgraph "Source_Entities"
        WC["typescript/**"]
        SPEC["specification/**"]
        PY_SDK["python/**"]
        K_SDK["kotlin/agent_sdk_legacy/**"]
        SW_SDK["swift/**"]
        DOCS["docs/**"]
        EVAL["eval/**"]
        BLUEPRINTS["blueprints/**"]
        SCRIPTS["scripts/**"]
        CATALOGS["catalogs/**"]
        CONFORMANCE["conformance/**"]
        SAMPLES_AGENT_ADK["samples/agent/adk/**"]
        AGENTS_SKILLS[".agents/skills/**"]
        DART_A2UI_CLI["dart/a2ui_cli/**"]
        FLUTTER_PACKAGES["dart/a2ui_flutter/**"]
        DART_CORE["dart/a2ui_core/**"]
        DART_AGENT["dart/a2ui_agent/**"]
    end

    subgraph "Workflows"
        WCI["Web and Node.js CI"]
        VSP["Validate A2UI specification examples"]
        PCI["Python CI"]
        KCI["A2UI-agent Kotlin SDK"]
        SCI["Swift Core (iOS)"]
        DOCS_WF["Docs"]
        EVAL_WF["Run A2UI Evals"]
        BLUEPRINTS_WF["Validate Blueprints"]
        PRES_LINT["Presubmit Lint"]
        TRIAGE_WF["Flag/Unflag issues and PRs"]
        WEEKLY_AUDIT["Weekly Audit"]
        COMMUNITY_CODE["Community Code"]
        PUB_HEALTH["Pub Health"]
        E2E_TEST["E2E Tests"]
        FLUTTER_TEST["Flutter Packages Test"]
    end

    WC -- "typescript/**" --> WCI
    SPEC -- "specification/**" --> WCI
    CATALOGS -- "catalogs/**" --> WCI
    CONFORMANCE -- "conformance/**" --> WCI
    SAMPLES_AGENT_ADK -- "samples/agent/adk/**" --> WCI
    SCRIPTS -- "scripts/**" --> WCI

    SPEC -- "specification/**" --> VSP
    CATALOGS -- "catalogs/**" --> VSP

    PY_SDK -- "python/**" --> PCI
    SPEC -- "specification/**" --> PCI
    CATALOGS -- "catalogs/**" --> PCI
    CONFORMANCE -- "conformance/**" --> PCI
    SAMPLES_AGENT_ADK -- "samples/agent/adk/**" --> PCI
    AGENTS_SKILLS -- ".agents/skills/**" --> PCI
    DART_A2UI_CLI -- "dart/a2ui_cli/**" --> PCI
    SCRIPTS -- "scripts/**" --> PCI

    K_SDK -- "kotlin/agent_sdk_legacy/**" --> KCI
    SPEC -- "specification/**" --> KCI
    CONFORMANCE -- "conformance/**" --> KCI

    SW_SDK -- "swift/**" --> SCI
    SPEC -- "specification/**" --> SCI
    CONFORMANCE -- "conformance/**" --> SCI

    DOCS -- "docs/**" --> DOCS_WF
    SPEC -- "specification/**" --> DOCS_WF
    CATALOGS -- "catalogs/**" --> DOCS_WF

    EVAL -- "eval/**" --> EVAL_WF
    SPEC -- "specification/**" --> EVAL_WF
    CATALOGS -- "catalogs/**" --> EVAL_WF
    PY_SDK -- "python/**" --> EVAL_WF

    BLUEPRINTS -- "blueprints/**" --> BLUEPRINTS_WF
    SCRIPTS -- "scripts/validate_blueprints.py" --> BLUEPRINTS_WF

    ALL_CODE["All Code"] --> PRES_LINT

    SCRIPTS -- "scripts/triage.mjs" --> TRIAGE_WF
    ISSUE_PR_EVENTS["Issue/PR Events"] --> TRIAGE_WF

    AGENTS_SKILLS -- ".agents/skills/**" --> WEEKLY_AUDIT

    COMMUNITY_CODE_SRC["Community Code Sources"] --> COMMUNITY_CODE

    DART_A2UI_CLI -- "dart/**" --> PUB_HEALTH

    FLUTTER_PACKAGES -- "dart/a2ui_flutter/**" --> E2E_TEST
    SCRIPTS -- "scripts/e2e_test.sh" --> E2E_TEST

    FLUTTER_PACKAGES -- "dart/a2ui_flutter/**" --> FLUTTER_TEST
    DART_CORE -- "dart/a2ui_core/**" --> FLUTTER_TEST
    DART_AGENT -- "dart/a2ui_agent/**" --> FLUTTER_TEST
    DART_A2UI_CLI -- "dart/a2ui_cli/**" --> FLUTTER_TEST
    CONFORMANCE -- "conformance/**" --> FLUTTER_TEST
    SPEC -- "specification/**" --> FLUTTER_TEST
    CATALOGS -- "catalogs/**" --> FLUTTER_TEST

    WCI -- "Build/Test Web" --> YARN_TEST["yarn workspaces foreach run test"]
    VSP -- "Validate Specs" --> V_PY["python3 specification/scripts/validate.py"]
    PCI -- "Build/Test Python" --> UV_PYTEST["uv run pytest"]
    KCI -- "Build/Test Kotlin" --> GRADLE_TEST["./gradlew test"]
    SCI -- "Build/Test Swift" --> SWIFT_TEST["swift test"]
    DOCS_WF -- "Build/Deploy Docs" --> MKDOCS_BUILD["mkdocs build/gh-deploy"]
    EVAL_WF -- "Run Evals" --> RUN_CI_EVALS["eval/bin/run_ci_evals.py"]
    BLUEPRINTS_WF -- "Validate Blueprints" --> VALIDATE_BP_PY["scripts/validate_blueprints.py"]
    PRES_LINT -- "Lint/Format" --> FIX_FORMAT_SH["scripts/fix_format.sh --check"]
    TRIAGE_WF -- "Triage Issues/PRs" --> TRIAGE_MJS["scripts/triage.mjs"]
    WEEKLY_AUDIT -- "Run Audit Skill" --> RUN_SKILLS_AUDIT["scripts/run_skills_tests.py audit"]
    COMMUNITY_CODE -- "Run Community Skill" --> RUN_SKILLS_COMMUNITY["scripts/run_skills_tests.py community_code"]
    PUB_HEALTH -- "Check Pub Health" --> A2UI_CLI_PUB_HEALTH["dart/a2ui_cli.dart pub-health"]
    E2E_TEST -- "Run E2E Tests" --> E2E_TEST_SH["scripts/e2e_test.sh"]
    FLUTTER_TEST -- "Test Flutter Packages" --> FLUTTER_TEST_CMD["flutter test"]
```

**Sources:** `[.github/workflows/web_ci.yml:18-85]()`, `[.github/workflows/validate_specifications.yml:18-33]()`, `[.github/workflows/python_ci.yml:18-47]()`, `[.github/workflows/kotlin_agent_sdk_build_and_test.yml:18-32]()`, `[.github/workflows/swift_build_and_test.yml:18-32]()`, `[.github/workflows/docs.yml:26-70]()`, `[.github/workflows/run_evals.yml:18-45]()`, `[.github/workflows/validate_blueprints.yml:18-27]()`, `[.github/workflows/presubmit-lint.yml:18-21]()`, `[.github/workflows/triage.yml:28-38]()`, `[.github/workflows/weekly-audit.yml:18-23]()`, `[.github/workflows/community_code.yml:18-25]()`, `[.github/workflows/pub_health.yml:18-30]()`, `[.github/workflows/e2e_test.yml:18-31]()`, `[.github/workflows/flutter_packages_test.yml:18-32]()`

### Build Toolchain Mapping
This diagram bridges the natural language concepts of "Building" and "Testing" to the specific code entities and CLI tools used in the pipelines.

```mermaid
graph LR
    subgraph "Process"
        direction TB
        B["Build"]
        T["Test"]
        L["Lint/Format"]
        V["Validate"]
        D["Deploy"]
    end

    subgraph "Code_Entities"
        direction TB
        UV["uv (Python)"]
        YARN["yarn (Node.js/TS)"]
        GRADLEW["gradlew (Kotlin)"]
        SWIFT_CLI["swift (Swift)"]
        DART_CLI["dart (Dart/Flutter)"]
        MKDOCS["mkdocs (Docs)"]
        LYCHEE["lychee (Link Checker)"]
        ADDLICENSE["addlicense (License Headers)"]
        PYINK["pyink (Python Formatter)"]
        KTFMT["ktfmt (Kotlin Formatter)"]
        SWIFT_FORMAT["swift-format (Swift Formatter)"]
        DART_FORMAT["dart format (Dart Formatter)"]
        PRETTIER["prettier (JS/TS Formatter)"]
        PYTHON_SCRIPT["python scripts"]
        NODE_SCRIPT["node scripts"]
    end

    L -->|"pyink --check"| PYINK
    L -->|"scripts/fix_format.sh --check"| PRETTIER
    L -->|"scripts/fix_format.sh --check"| PYINK
    L -->|"scripts/fix_format.sh --check"| DART_FORMAT
    L -->|"scripts/fix_format.sh --check"| SWIFT_FORMAT
    L -->|"./gradlew ktfmtCheck"| KTFMT
    L -->|"yarn lint:all"| YARN
    L -->|"addlicense"| ADDLICENSE

    B -->|"uv build --all"| UV
    B -->|"yarn workspaces foreach run build"| YARN
    B -->|"mkdocs build"| MKDOCS
    B -->|"xcodebuild build"| SWIFT_CLI

    T -->|"uv run pytest"| UV
    T -->|"yarn workspaces foreach run test"| YARN
    T -->|"./gradlew test"| GRADLEW
    T -->|"swift test --enable-swift-testing"| SWIFT_CLI
    T -->|"flutter test"| DART_CLI
    T -->|"node --test scripts/*.mjs"| NODE_SCRIPT
    T -->|"python3 -m unittest"| PYTHON_SCRIPT

    V -->|"python3 specification/scripts/validate.py"| PYTHON_SCRIPT
    V -->|"eval/bin/run_ci_evals.py"| PYTHON_SCRIPT
    V -->|"scripts/validate_blueprints.py"| PYTHON_SCRIPT
    V -->|"lychee-action"| LYCHEE
    V -->|"dart/a2ui_cli.dart pub-health"| DART_CLI

    D -->|"mkdocs gh-deploy"| MKDOCS
```

**Sources:** `[scripts/fix_format.sh:42-113]()`, `[.github/workflows/python_ci.yml:56-128]()`, `[.github/workflows/presubmit-lint.yml:60-101]()`, `[.github/workflows/kotlin_agent_sdk_build_and_test.yml:55-67]()`, `[.github/workflows/swift_build_and_test.yml:36-43]()`, `[.github/workflows/web_ci.yml:109-163]()`, `[.github/workflows/docs.yml:130-163]()`, `[.github/workflows/validate_specifications.yml:68]()`, `[.github/workflows/run_evals.yml:102-107]()`, `[.github/workflows/validate_blueprints.yml:44-45]()`, `[.github/workflows/triage.yml:97-98]()`, `[.github/workflows/weekly-audit.yml:34-35]()`, `[.github/workflows/community_code.yml:36-37]()`, `[.github/workflows/pub_health.yml:41]()`, `[.github/workflows/e2e_test.yml:79]()`, `[.github/workflows/flutter_packages_test.yml:64-80]()`, `[lychee.toml:1-85]()`

---

# Page: Releases & Publishing

# Releases & Publishing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/a2ui-release-python/SKILL.md](.agents/skills/a2ui-release-python/SKILL.md)
- [.github/scripts/confirm_pypi.py](.github/scripts/confirm_pypi.py)
- [.github/scripts/release_artifacts.py](.github/scripts/release_artifacts.py)
- [.github/scripts/release_version.py](.github/scripts/release_version.py)
- [.github/scripts/tests/test_confirm_pypi.py](.github/scripts/tests/test_confirm_pypi.py)
- [.github/scripts/tests/test_release_artifacts.py](.github/scripts/tests/test_release_artifacts.py)
- [.github/scripts/tests/test_release_version.py](.github/scripts/tests/test_release_version.py)
- [.github/workflows/release-cli-binaries.yml](.github/workflows/release-cli-binaries.yml)
- [.github/workflows/release-pypi.yml](.github/workflows/release-pypi.yml)
- [.github/workflows/release-verify-pypi.yml](.github/workflows/release-verify-pypi.yml)
- [catalogs/mcp/v1/catalog.json](catalogs/mcp/v1/catalog.json)
- [dart/a2ui_agent/pubspec.yaml](dart/a2ui_agent/pubspec.yaml)
- [dart/a2ui_cli/CHANGELOG.md](dart/a2ui_cli/CHANGELOG.md)
- [dart/a2ui_cli/lib/src/cli.dart](dart/a2ui_cli/lib/src/cli.dart)
- [dart/a2ui_cli/pubspec.yaml](dart/a2ui_cli/pubspec.yaml)
- [dart/a2ui_cli/test/cli_test.dart](dart/a2ui_cli/test/cli_test.dart)
- [dart/a2ui_cli/tool/compile.dart](dart/a2ui_cli/tool/compile.dart)
- [dart/a2ui_core/pubspec.yaml](dart/a2ui_core/pubspec.yaml)
- [dart/a2ui_flutter/pubspec.yaml](dart/a2ui_flutter/pubspec.yaml)
- [lychee.toml](lychee.toml)
- [typescript/catalogs/mcp/.gitignore](typescript/catalogs/mcp/.gitignore)
- [typescript/catalogs/mcp/CHANGELOG.md](typescript/catalogs/mcp/CHANGELOG.md)
- [typescript/catalogs/mcp/README.md](typescript/catalogs/mcp/README.md)
- [typescript/catalogs/mcp/package.json](typescript/catalogs/mcp/package.json)
- [typescript/catalogs/mcp/src/catalog.ts](typescript/catalogs/mcp/src/catalog.ts)
- [typescript/catalogs/mcp/src/components/mcp_app.test.ts](typescript/catalogs/mcp/src/components/mcp_app.test.ts)
- [typescript/catalogs/mcp/src/components/mcp_app.ts](typescript/catalogs/mcp/src/components/mcp_app.ts)
- [typescript/catalogs/mcp/src/dynamic-values.ts](typescript/catalogs/mcp/src/dynamic-values.ts)
- [typescript/catalogs/mcp/src/functions/callMcpTool.test.ts](typescript/catalogs/mcp/src/functions/callMcpTool.test.ts)
- [typescript/catalogs/mcp/src/functions/callMcpTool.ts](typescript/catalogs/mcp/src/functions/callMcpTool.ts)
- [typescript/catalogs/mcp/src/index.ts](typescript/catalogs/mcp/src/index.ts)
- [typescript/catalogs/mcp/src/mcp_catalog_config.ts](typescript/catalogs/mcp/src/mcp_catalog_config.ts)
- [typescript/catalogs/mcp/src/testing/frame_test_support.ts](typescript/catalogs/mcp/src/testing/frame_test_support.ts)
- [typescript/scripts/upload_manifest.test.mjs](typescript/scripts/upload_manifest.test.mjs)

</details>



This page details the release process for the A2UI project across its various ecosystems: PyPI for Python packages, pub.dev for Dart packages, and npm for TypeScript/JavaScript renderer packages. It covers the scripts and workflows involved in version incrementing, artifact generation, and publishing to their respective registries.

## PyPI Releases

The Python packages (`a2ui-core`, `a2ui-agent-sdk`, `a2ui-a2a`, and `a2ui-adk`) are released to PyPI using an automated process driven by a GitHub Actions workflow. The process is initiated by an AI assistant or manually by a maintainer.

### Initiating a PyPI Release

A PyPI release is typically triggered by providing a prompt to an AI assistant, such as `Release <package names, or all> with a <major|minor|patch> bump` [.agents/skills/a2ui-release-python/SKILL.md:3](). The AI assistant uses the `a2ui-release-python` skill [.agents/skills/a2ui-release-python/SKILL.md:3]() to manage the release.

The `a2ui-release-python` skill performs the following steps:
1.  Inspects changelogs to identify packages with unreleased changes [.agents/skills/a2ui-release-python/SKILL.md:121-126]().
2.  Runs local preflight checks [.agents/skills/a2ui-release-python/SKILL.md:36-38]().
3.  Executes a dry run of the release workflow [.github/workflows/release-pypi.yml:85]().
4.  Confirms the release plan with the maintainer [.agents/skills/a2ui-release-python/SKILL.md:20-23]().
5.  Triggers the `Release Python SDKs` GitHub Actions workflow [.agents/skills/a2ui-release-python/SKILL.md:36-38]().
6.  Opens a changelog pull request [.agents/skills/a2ui-release-python/SKILL.md:60-62]().

### PyPI Release Workflow (`release-pypi.yml`)

The core of the PyPI release process is the `Release Python SDKs` workflow defined in `.github/workflows/release-pypi.yml` [.github/workflows/release-pypi.yml:51](). This workflow handles versioning, artifact staging, and publishing to PyPI via the OSS Exit Gate.

**Key aspects of the workflow:**
*   **Version Derivation**: Package versions are derived from Git tags (e.g., `python/a2ui-core/v*`) rather than being hardcoded in files [.github/workflows/release-pypi.yml:137-146](). The `hatch-vcs` tool is used to derive the version at build time [.github/scripts/release_version.py:100-101]().
*   **Bootstrap Version**: For packages without existing tags, a `bootstrap_version` is used as a fallback [.github/scripts/release_version.py:100-101]().
*   **Preflight Checks**: The `release_version.py` script performs checks to ensure the `Unreleased` section in `CHANGELOG.md` is not empty, the target version doesn't already have a tag, and dependencies are satisfied [.github/workflows/release-pypi.yml:161-166]().
*   **Artifact Staging**: Built artifacts are staged in the OSS Exit Gate Artifact Registry [.github/workflows/release-pypi.yml:101-104]().
*   **Publishing Trigger**: The workflow uploads a manifest that triggers the actual publishing to PyPI [.github/workflows/release-pypi.yml:290-294]().
*   **Changelog Pull Request**: The workflow prepares the changelog edit on a `release/changelog-*` branch, but a human must open the pull request. This is because GitHub Actions' `GITHUB_TOKEN` cannot trigger subsequent workflow runs for required checks [.github/workflows/release-pypi.yml:56-62]().
*   **Tagging**: The workflow pushes only tags, which point to the commit that was the tip of `main` when the run started [.github/workflows/release-pypi.yml:40-42]().

#### `release_version.py` Script

The `.github/scripts/release_version.py` script is central to the PyPI release process. It handles version arithmetic, changelog manipulation, and preflight checks.

**Core functionalities:**
*   **`parse_version(version: str)`**: Parses an X.Y.Z version string into a comparable tuple [.github/scripts/release_version.py:161-166]().
*   **`bump_version(version: str, level: BumpLevel)`**: Applies a semantic version bump (major, minor, or patch) and resets less significant components [.github/scripts/release_version.py:173-182]().
*   **`list_tags(package: Package, repo_root: str)`**: Retrieves and filters Git tags relevant to a specific package [.github/scripts/release_version.py:196-200]().
*   **`read_unreleased(changelog_content: str)`**: Extracts the content under the `## Unreleased` heading from a changelog [.github/scripts/release_version.py:202-214]().
*   **`cut_changelog(changelog_content: str, version: str, date: datetime.date)`**: Moves `## Unreleased` entries to a new version heading with the release date [.github/scripts/release_version.py:216-234]().
*   **`check_dependencies(plan: dict[str, ReleasePlanEntry])`**: Validates that proposed versions satisfy inter-package dependencies within the monorepo [.github/scripts/release_version.py:360-400]().

**PyPI Release Process Flow**
```mermaid
graph TD
    A[AI Assistant Prompt / Manual Dispatch] --> B{release-pypi.yml Workflow};
    B --> C[Checkout Repository (full history)];
    C --> D[Confirm Release Tags Visible];
    C --> E[Build Release Plan (release_version.py plan)];
    E --> F[Preflight Checks (release_version.py check)];
    F -- "Checks Pass" --> G[Build Distributions (uv build)];
    G --> H[Stage Artifacts in Artifact Registry];
    H --> I[Tag Release (git tag)];
    I --> J[Push Tags (git push)];
    J --> K[Upload Manifest to GCS];
    K --> L[OSS Exit Gate Trigger];
    L --> M[Publish to PyPI];
    M --> N[Update GitHub Release];
    F -- "Checks Fail" --> O[Workflow Fails];
    B -- "dry_run: true" --> P[Simulate Release];
    P --> Q[Output Plan & Staging Info];
    M --> R[Confirm PyPI Publication (release-verify-pypi.yml)];
    R --> S[Changelog Pull Request (manual step)];

    subgraph "release_version.py"
        E -- "plan" --> E_sub[Parse Changelogs, Determine Next Versions];
        F -- "check" --> F_sub[Validate Unreleased Section, Dependency Pins];
    end
```
Sources: [.agents/skills/a2ui-release-python/SKILL.md:1-443](), [.github/workflows/release-pypi.yml:1-528](), [.github/scripts/release_version.py:1-1048]()

## pub.dev Releases

Dart packages are published to pub.dev following a manual process that involves updating `CHANGELOG.md` and `pubspec.yaml` files.

### Publishing Steps

1.  **Identify Packages**: Check `CHANGELOG.md` for `## Unreleased` sections in Dart packages like `a2ui_core` and `a2ui_agent` [dart/a2ui_cli/CHANGELOG.md:1-9](), [dart/a2ui_core/pubspec.yaml:15-20](), [dart/a2ui_agent/pubspec.yaml:15-20]().
2.  **Open Release Pull Request**: For each package to be released:
    *   Choose the next version based on semantic versioning.
    *   Rename `## Unreleased` to `## <version>` in `CHANGELOG.md` [dart/a2ui_cli/CHANGELOG.md:3-6]().
    *   Update the `version:` field in `pubspec.yaml` [dart/a2ui_core/pubspec.yaml:20](), [dart/a2ui_agent/pubspec.yaml:19]().
    *   Merge the pull request.
3.  **Publish Packages**:
    *   Checkout the commit that merged the release pull request.
    *   Run `flutter pub publish` in the package directory.
    *   Verify the correct version is uploaded to pub.dev.

The `a2ui_cli` package, for example, has its version defined in `dart/a2ui_cli/pubspec.yaml` [dart/a2ui_cli/pubspec.yaml:19]() and its changelog in `dart/a2ui_cli/CHANGELOG.md` [dart/a2ui_cli/CHANGELOG.md:1-9](). The `packageVersion` constant in `dart/a2ui_cli/lib/src/cli.dart` can be overridden at compile-time for binary builds [dart/a2ui_cli/lib/src/cli.dart:26-29]().

Sources: [dart/a2ui_cli/CHANGELOG.md:1-9](), [dart/a2ui_core/pubspec.yaml:15-20](), [dart/a2ui_agent/pubspec.yaml:15-20](), [dart/a2ui_cli/lib/src/cli.dart:26-29]()

## npm Publishing of Renderer Packages

The A2UI project uses a multi-stage pipeline to release web packages (renderers and core libraries) to the public npm registry. This process involves local version management, staging in a private Artifact Registry, and final public distribution via a manifest-driven release infrastructure.

### Pipeline Overview

The publishing pipeline is managed by a suite of scripts located in `typescript/scripts/`. These scripts utilize a shared library, `workspace.mjs`, to navigate the monorepo's dependency graph.

| Script | Purpose |
| :--- | :--- |
| `increment_version.mjs` | Updates a package version and syncs all internal dependents. |
| `publish_npm.mjs` | Builds, tests, and publishes packages to the internal staging registry. |
| `prepare-publish.mjs` | Transforms a package for distribution (stripping dev fields, resolving `workspace:` links). |
| `upload_manifest.mjs` | Triggers the public release by uploading a JSON manifest to Google Cloud Storage (GCS). |

### Data Flow: From Source to Registry

The following diagram illustrates the flow of a package through the release pipeline, mapping the high-level stages to the specific scripts and entities involved.

**Release Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Local Development Space"
        A["increment_version.mjs"] -->|"Updates package.json"| B["getPackageGraph (workspace.mjs)"]
        B -->|"yarn install"| C["yarn.lock (Dependents)"]
    end

    subgraph "Staging Space (Internal)"
        D["publish_npm.mjs"] -->|"Calls"| E["yarn run publish:package"]
        E -->|"Triggers"| F["prepare-publish.mjs"]
        F -->|"Creates"| G["dist/ directory"]
        G -->|"yarn npm publish"| H["Artifact Registry"]
    end

    subgraph "Public Release Space"
        I["upload_manifest.mjs"] -->|"Generates"| J["manifest.json"]
        J -->|"gcloud storage cp"| K["GCS Bucket"]
        K -->|"Exit Gate Trigger"| L["npmjs.com"]
    end
```
Sources: [typescript/catalogs/mcp/package.json:55](), [typescript/scripts/upload_manifest.test.mjs:1-128]()

### Core Release Components

#### 1. Version Management (`increment_version.mjs`)
Versions are managed locally before being merged into the `main` branch. The script `increment_version.mjs` performs two primary tasks:
1.  **Version Update**: It updates the `version` field in the target package's `package.json`.
2.  **Dependency Sync**: It identifies all internal dependents that use the package and runs `yarn install` within those directories to update their lockfiles.

#### 2. Staging and Validation (`publish_npm.mjs`)
The `publish_npm.mjs` script acts as the primary orchestrator for the build-and-test phase. It ensures that packages are processed in the correct order based on their internal dependencies.

*   **Topological Sorting**: The `topologicalSort` function ensures base libraries like `@a2ui/web_core` and `@a2ui/markdown-it` are published before renderers like `@a2ui/lit` or `@a2ui/react`.
*   **Pre-flight Checks**:
    *   **Git Provenance**: `checkGitProvenance` checks for a dirty working tree and logs the current commit hash to ensure the published code matches history.
    *   **Workspace Safety**: `ensureWorkspaceDependencies` automatically adds missing core dependencies to the publishing queue if a renderer is selected for release without its core requirements.
*   **Dry Run Mode**: By default, the script simulates the process. The `--no-dry-run` flag is required to actually execute the upload and obtain fresh auth tokens via `gcloud auth print-access-token`.

#### 3. Package Preparation (`prepare-publish.mjs`)
When `yarn run publish:package` is executed, it invokes `prepare-publish.mjs`. This script sanitizes the package for the public registry:
*   **Dependency Resolution**: `updateInternalDeps` converts `file:` or `workspace:` protocols into actual semantic version ranges (e.g., `^0.10.3`) based on the current package graph.
*   **Path Adjustment**: `adjustPath` rewrites the `main`, `module`, `types`, and `exports` fields in `package.json` to remove the `./dist/` prefix, as the final package is published from within the `dist/` directory. For example, `typescript/catalogs/mcp/package.json` defines `main`, `types`, and `exports` fields that point to the `dist` directory [typescript/catalogs/mcp/package.json:24-33]().
*   **Cleanup**: Deletes internal configuration fields like `scripts`, `wireit`, `files`, and `devDependencies` to ensure only production assets are uploaded.

**Entity Mapping: Prepare-Publish Logic**
```mermaid
classDiagram
    class PackageJson {
        +String name
        +String version
        +Object dependencies
        +Object exports
        +Object scripts
    }

    class PreparePublishScript {
        +updateInternalDeps(deps)
        +adjustPath(path)
        +writeFileSync(distPackageJson)
    }

    PreparePublishScript ..> PackageJson : "Reads/Writes"
    PreparePublishScript : "File: typescript/scripts/prepare-publish.mjs"
    PackageJson : "Entity: package.json"

    note for PreparePublishScript "updateInternalDeps resolves workspace: protocols via getPackageGraph()"
```
Sources: [typescript/catalogs/mcp/package.json:24-33]()

### Manifest-Based Public Release

The final step to move packages from the internal Artifact Registry to the public npmjs.com registry is managed by `upload_manifest.mjs`.

#### Manifest Structure
The script generates a `manifest.json` file. It configures a subset of packages to be published under the `@a2ui` namespace.

```json
{
  "publish_all": false,
  "publishing_groups": [
    {
      "namespace": "@a2ui",
      "packages": [
        { "name": "web_core" },
        { "name": "lit" }
      ]
    }
  ]
}
```

#### Upload Process
1.  **Generation**: The script calculates a timestamped filename based on the `@a2ui/web_core` version (e.g., `manifest-0.9.2-2026-01-01T12-00-00.json`).
2.  **Transfer**: Uses `maybeRunCommand` to execute `gcloud storage cp` to the destination bucket defined in `GCS_URI`.
3.  **Trigger**: The "Exit Gate" release infrastructure monitors the GCS bucket and commences the public distribution to npm.

Sources: [typescript/scripts/upload_manifest.test.mjs:1-128]()

### Shared Workspace Library (`workspace.mjs`)

The `lib/workspace.mjs` file provides utility functions used across all release scripts to interact with the monorepo structure.

*   **`getPackageGraph()`**: Scans the repository for all `package.json` files (excluding `node_modules`, `.git`, and `dist`) and builds a map of package metadata and internal dependencies.
*   **`incrementVersion(version)`**: Logic for bumping semantic versions, supporting standard numeric increments and pre-releases.
*   **`maybeRunCommand()`**: A wrapper that supports dry-run mode, allowing maintainers to simulate releases without executing side-effectful shell commands.
*   **`runCommand()`**: Executes shell commands using `spawnSync` with `stdio: inherit` to preserve output.

Sources: [typescript/catalogs/mcp/package.json:1-227]()

---

# Page: Spec-Driven Development (SDD) & Blueprints

# Spec-Driven Development (SDD) & Blueprints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blueprints/README.md](blueprints/README.md)
- [blueprints/codebases/dart/a2ui_agent/codebase.blueprint.md](blueprints/codebases/dart/a2ui_agent/codebase.blueprint.md)
- [blueprints/codebases/dart/a2ui_core/codebase.blueprint.md](blueprints/codebases/dart/a2ui_core/codebase.blueprint.md)
- [blueprints/codebases/python/a2ui_agent/codebase.blueprint.md](blueprints/codebases/python/a2ui_agent/codebase.blueprint.md)
- [blueprints/codebases/python/a2ui_core/codebase.blueprint.md](blueprints/codebases/python/a2ui_core/codebase.blueprint.md)
- [blueprints/codebases/swift/core/codebase.blueprint.md](blueprints/codebases/swift/core/codebase.blueprint.md)
- [blueprints/codebases/swift/swiftui/codebase.blueprint.md](blueprints/codebases/swift/swiftui/codebase.blueprint.md)
- [blueprints/codebases/typescript/core/web_core/codebase.blueprint.md](blueprints/codebases/typescript/core/web_core/codebase.blueprint.md)
- [blueprints/features/agent_renderer_app.blueprint.md](blueprints/features/agent_renderer_app.blueprint.md)
- [blueprints/modules/a2ui_core.blueprint.md](blueprints/modules/a2ui_core.blueprint.md)
- [blueprints/skills/a2ui-blueprint-maintenance/SKILL.md](blueprints/skills/a2ui-blueprint-maintenance/SKILL.md)
- [conformance/core/rpc_functions.yaml](conformance/core/rpc_functions.yaml)
- [docs/proposals/eval_suite_expansion.md](docs/proposals/eval_suite_expansion.md)
- [docs/proposals/spec_driven_development.md](docs/proposals/spec_driven_development.md)
- [eval/iterative_format_optimizer/skills/inference-format-optimizer/scripts/optimize_format.py](eval/iterative_format_optimizer/skills/inference-format-optimizer/scripts/optimize_format.py)
- [eval/iterative_format_optimizer/skills/inference-format-optimizer/scripts/utils/archiver.py](eval/iterative_format_optimizer/skills/inference-format-optimizer/scripts/utils/archiver.py)
- [eval/iterative_format_optimizer/skills/inference-format-optimizer/tests/test_optimize_format.py](eval/iterative_format_optimizer/skills/inference-format-optimizer/tests/test_optimize_format.py)
- [python/a2ui_core/README.md](python/a2ui_core/README.md)
- [swift/.gitignore](swift/.gitignore)
- [swift/CODING_STANDARDS.md](swift/CODING_STANDARDS.md)
- [swift/core/Sources/A2UICore/Errors/GenericError.swift](swift/core/Sources/A2UICore/Errors/GenericError.swift)
- [swift/core/Sources/A2UICore/Errors/ValidationFailedError.swift](swift/core/Sources/A2UICore/Errors/ValidationFailedError.swift)
- [swift/core/Sources/A2UICore/Messages/AgentFunctionResponseMessage.swift](swift/core/Sources/A2UICore/Messages/AgentFunctionResponseMessage.swift)
- [swift/core/Sources/A2UICore/Messages/CreateSurfaceMessage.swift](swift/core/Sources/A2UICore/Messages/CreateSurfaceMessage.swift)
- [swift/core/Sources/A2UICore/Messages/DeleteSurfaceMessage.swift](swift/core/Sources/A2UICore/Messages/DeleteSurfaceMessage.swift)
- [swift/core/Sources/A2UICore/Messages/RendererFunctionResponseMessage.swift](swift/core/Sources/A2UICore/Messages/RendererFunctionResponseMessage.swift)
- [swift/core/Sources/A2UICore/Models/CallFunctionPayload.swift](swift/core/Sources/A2UICore/Models/CallFunctionPayload.swift)
- [swift/core/Sources/A2UICore/Processing/Adapters/V10VersionAdapter.swift](swift/core/Sources/A2UICore/Processing/Adapters/V10VersionAdapter.swift)
- [swift/core/Sources/A2UICore/Processing/InternalCallRendererFunctionOp.swift](swift/core/Sources/A2UICore/Processing/InternalCallRendererFunctionOp.swift)
- [swift/core/Sources/A2UICore/RPC/RPCHandler.swift](swift/core/Sources/A2UICore/RPC/RPCHandler.swift)
- [swift/core/Tests/A2UIConformanceTests/RPCConformanceTests.swift](swift/core/Tests/A2UIConformanceTests/RPCConformanceTests.swift)
- [swift/core/Tests/A2UICoreTests/RendererToAgentMessageTests.swift](swift/core/Tests/A2UICoreTests/RendererToAgentMessageTests.swift)

</details>



Spec-Driven Development (SDD) is a methodology that the A2UI project employs to efficiently scale development across multiple programming languages and UI frameworks while ensuring consistent protocol compliance. This approach relies on a centralized `blueprints/` directory containing language-agnostic specifications, specialized AI agent skills, and compliance tracking for various codebases.

---

## Methodology Overview

SDD decouples high-level architectural requirements and features from concrete implementations. By defining modules and features as language-agnostic blueprints, A2UI ensures consistent behavior across Python, Dart, Kotlin, Swift implementations, and various web UI renderers (React, Lit, Angular).

This separation enables parallel and synchronized development across SDKs and framework adapters, reducing duplication and improving maintainability.

### Blueprint Directory Structure

The `blueprints/` directory repository serves as the source of truth for the SDD lifecycle. Its main contents are:

| Directory | Purpose |
| :-------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `modules/` | Language-agnostic **Module Blueprints** specifying core SDK architectural components (e.g., `a2ui_core`, `a2ui_agent`, `a2ui_framework_adapter`). |
| `features/` | **Feature Blueprints** describing standalone or optional features; when merged fully, they move to `features/archived/`. |
| `codebases/` | Codebase compliance files tracking implementation alignment with blueprints by commit hash and documented features. |
| `skills/` | Specialized AI agent skills for interacting with blueprints: implementation, compliance checking, and maintenance. |

Sources:
[blueprints/README.md:10-26]()

---

## Module Blueprints

Module Blueprints define the foundational architecture and expected behaviors of major components and SDK modules within A2UI. These blueprints are explicitly language-agnostic and versioned to guide high-fidelity implementations.

### Primary Module Blueprints

| Module Blueprint | Description |
| :--------------- | :---------- |
| `a2ui_core` | Core SDK specification detailing catalog representation, reactive state models, protocol message processing, and validation. Serves as the foundational layer for all implementations. |
| `a2ui_agent` | Defines the agent-side SDK interfaces and behaviors, including generation, validation, and streaming of A2UI payloads. |
| `a2ui_framework_adapter` | Specifies the integration layer to adapt the core SDK to a UI framework, focusing on rendering, input handling, and lifecycle. |

The current primary authority protocol is version **v0.9.1**, and implementations track compliance accordingly.

Sources:
[blueprints/modules/a2ui_core.blueprint.md:1-1477]()

---

### Example: Core Blueprint Architecture

The `a2ui_core` module blueprint specifies a layered architecture comprising:

- **Processing Layer:** Handles inbound message parsing and state mutation through the `MessageProcessor`.
- **RPC Layer:** Manages bidirectional function calls and remote procedure calls via `RpcHandler`.
- **Validation Layer:** Verifies JSON schema, component graph integrity, and protocol conformance.
- **State Layer:** Maintains `SurfaceModel`, `ComponentModel`, `DataModel`, and reactive data bindings.
- **Catalog Layer:** Defines and manages component and function metadata and versions.
- **Resolution Layer:** Resolves component nodes and bindings through `NodeResolver`.

```mermaid
graph TD
    Processing["Processing Layer<br/>(a2ui.core.processing)"]
    Rpc["RPC Layer<br/>(a2ui.core.rpc)"]
    Validation["Validation Layer<br/>(a2ui.core.validation)"]
    State["State Layer<br/>(a2ui.core.state)"]
    Catalog["Catalog Layer<br/>(a2ui.core.catalog)"]
    Resolution["Resolution Layer<br/>(a2ui.core.resolution)"]
    Schema["Schema Layer<br/>(a2ui.core.schema)"]
    Exceptions["Common & Exceptions<br/>(a2ui.core.exceptions)"]

    Processing --> Rpc
    Processing --> Validation
    Processing --> State
    Processing --> Catalog
    Rpc --> Catalog
    Rpc --> Schema
    Rpc --> Exceptions
    Validation --> Catalog
    Validation --> Schema
    State --> Exceptions
    Catalog --> Schema
    Catalog --> Exceptions
    Resolution --> State
    Resolution --> Exceptions
```

Sources:
[blueprints/modules/a2ui_core.blueprint.md:46-71]()

---

### Runtime Object Interaction

Consumers—both renderers and server agents—interact with the core SDK through the reactive state models and message processing APIs.

```mermaid
graph TD
    subgraph Consumers["Consumers (Renderer & Agent)"]
        subgraph Renderer["Framework Renderer"]
            SR["Surface Renderer"]
            NR_R["NodeResolver"]
            BW["Button Widget"]
            CN_R["ComponentNode"]
            SR -->|Resolves view tree via| NR_R
            NR_R -->|Yields living| CN_R
            BW -->|Subscribes to| CN_R
        end
        subgraph Agent["Server Agent / Agent SDK"]
            SA["Server Agent / Runner"]
            NR_A["NodeResolver"]
            CN_A["ComponentNode"]
            SA -->|Inspects state via| NR_A
            NR_A -->|Yields living| CN_A
        end
    end

    subgraph Core["Data & Processing Layer (a2ui.core)"]
        MP["MessageProcessor"]
        RPC["RpcHandler"]
        VAL["PayloadValidator"]
        SGM["SurfaceGroupModel"]
        SM["SurfaceModel"]
        SCM["SurfaceComponentsModel"]
        DM["DataModel"]
        CM["ComponentModel"]

        MP -->|Delegates RPC requests via| RPC
        MP -->|1. Resolves each item's catalog, checks it via| VAL
        MP -->|2. Mutates state models| SGM
        RPC -->|Emits outbound responses via| MP
        SGM --> SM
        SM --> SCM
        SM --> DM
        SCM --> CM
    end

    subgraph CatInfra["Catalog Infrastructure"]
        CAT["Catalog"]
    end

    Renderer -->|Sends protocol messages| MP
    Renderer -->|Binds to surface state| SM
    Agent -->|Evaluates UI tree| SGM
```

Sources:
[blueprints/modules/a2ui_core.blueprint.md:77-124]()

---

## Feature Blueprints

Feature Blueprints specify additions or modifications to existing modules. Features can be:

-   **Required Features:** Merged into the module blueprint and expected to be implemented by all codebases eventually.
-   **Optional Features:** Standalone specifications that codebases may adopt selectively depending on platform requirements.

Feature blueprints declare dependencies to indicate prerequisite features, aiding in proper implementation sequencing.

Example feature blueprints include `agent_renderer_app` [blueprints/features/agent_renderer_app.blueprint.md]() which defines a feature for agent-renderer applications.

Sources:
[docs/proposals/spec_driven_development.md:52-71]()

---

## Codebase Compliance Tracking

Each concrete implementation of A2UI (such as the Dart `a2ui_core` package or the Flutter framework adapter) maintains a **Codebase Blueprint** in YAML format at:

```
blueprints/codebases/<relative_codebase_path>/codebase.blueprint.md
```

### Key Fields

| Field | Description |
| :---------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------/src/swift/swiftui/Sources/A2UISwiftUI/Views/ComponentNodeView.swift:1-100]()
[swift/core/Sources/A2UICore/RPC/RPCHandler.swift:1-397]()
[swift/core/Sources/A2UICore/Messages/RendererFunctionResponseMessage.swift:1-105]()
[swift/core/Sources/A2UICore/Messages/AgentFunctionResponseMessage.swift:1-105]()
[swift/core/Sources/A2UICore/Errors/GenericError.swift:1-114]()
[swift/core/Tests/A2UICoreTests/RendererToAgentMessageTests.swift:1-219]()
[swift/core/Tests/A2UIConformanceTests/RPCConformanceTests.swift:1-620]()
[conformance/core/rpc_functions.yaml:1-408]()

---

## SDD Workflow & Agent Skills

Agents working within the A2UI repository rely on specialized **skills** under `blueprints/skills/` for spec-driven tasks such as:

-   Navigating blueprints
-   Creating or maintaining feature specifications
-   Implementing features from blueprints
-   Auditing compliance of codebases

These skills are deliberately isolated from the general agent skills to reduce noise and confusion during ordinary development.

Sources:
[blueprints/README.md:25-26]()
[blueprints/skills/a2ui-blueprint-maintenance/SKILL.md:1-56]()

---

### Enabling Blueprint Skills: `link_skills.sh`

The `link_skills.sh` script symlinks blueprint-related skills from `blueprints/skills/` into `.agents/skills/` for temporary activation.

```bash
./blueprints/link_skills.sh
```

This creates symlinks like `.agents/skills/a2ui-blueprint-navigator` pointing back to the blueprint skills directory.

The symlinks are git-ignored to avoid modifying version control state.

Sources:
[blueprints/README.md:28-55]()

---

### Validation Tool: `validate_blueprints.py`

The Python script `blueprints/validate_blueprints.py` performs integrity checks on all blueprints by:

-   Parsing YAML frontmatter for mandatory fields such as `name`.
-   Enforcing snake_case naming conventions.
-   Verifying that referenced dependencies between features and modules exist.
-   Checking filename conformity to blueprint names.

This zero-dependency validator reads all module, feature, and codebase blueprint files to detect errors early in the development cycle.

Sources:
[blueprints/README.md:18]()

---

### Compliance Checker: `check_compliance.py`

The compliance skill orchestrates running `check_compliance.py`, which:

-   Scans all discovered codebase blueprints
-   Uses Git to compare blueprint commit hashes to upstream module blueprints
-   Flags implementations as "Up to Date", "Out of Date", or "Not Baselined"
-   Reports missing implemented features or compliance gaps

This process enables automated tracking of technical debt and feature parity across languages.

---

## Spec-Driven Development for New Language Implementation

When a new language or platform SDK implementation is introduced, the SDD methodology provides a clear path, grounded in blueprints, from specification to code.

Agents or developers use blueprint specifications and skills to guide generating code, ensuring that the resulting SDK matches the core contracts and required behaviors.

---

### Diagram: SDD Knowledge Transfer

This diagram shows how an SDD Agent uses blueprints and skills to produce a new SDK implementation while managing verification tools.

```mermaid
graph TD
    subgraph "Natural Language Space (Blueprints)"
        B_Module["blueprints/modules/a2ui_core.blueprint.md"]
        B_Skill["blueprints/skills/a2ui-implement-feature-from-blueprint/SKILL.md"]
        B_Check["blueprints/skills/a2ui-blueprint-compliance/SKILL.md"]
    end

    subgraph "Code Entity Space (Implementation)"
        Check_Script["check_compliance.py"]
        Val_Script["validate_blueprints.py"]
        New_SDK["NewLanguage.A2uiSchemaManager"]
    end

    B_Skill -->|Guides Agent| B_Module
    B_Module -->|Defines Requirements| New_SDK
    B_Check -->|Orchestrates| Check_Script
    Check_Script -->|Calls| Val_Script
```

---

### Diagram: SDD Logic to Code Mapping

This diagram reflects the logical relationship between blueprints, codebase compliance files across languages, and auditing tools.

```mermaid
graph LR
    subgraph "Logic (SDD Blueprints)"
        B_Core["a2ui_core Blueprint"]
        B_Inf["a2ui_inference Blueprint"]
    end

    subgraph "Compliance Entities"
        Py_CB["blueprints/codebases/python/codebase.blueprint.md"]
        Kt_CB["blueprints/codebases/kotlin/codebase.blueprint.md"]
        Fl_CB["blueprints/codebases/flutter/codebase.blueprint.md"]
    end

    subgraph "Verification Tools"
        Audit_Skill["a2ui-blueprint-compliance/SKILL.md"]
        Report_Tool["create_compliance_report.py"]
    end

    B_Core --- Py_CB
    B_Core --- Kt_CB
    B_Inf --- Py_CB
    Py_CB --- Audit_Skill
    Kt_CB --- Audit_Skill
    Audit_Skill --- Report_Tool
```

---

## Summary

The Spec-Driven Development & Blueprints framework allows the A2UI project to:

-   Maintain a single source of truth for SDK architecture and features.
-   Coordinate implementations across diverse languages and frameworks.
-   Automate compliance and feature tracking.
-   Enable AI-driven development workflows with clearly defined agent skills.
-   Modularize new feature development in optional & required blueprints.

---

Sources:
[blueprints/README.md:1-61]()
[blueprints/modules/a2ui_core.blueprint.md:1-124]()
[docs/proposals/spec_driven_development.md:1-336]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/DESIGN.md](eval/DESIGN.md)
- [eval/README.md](eval/README.md)
- [eval/a2ui_eval/__init__.py](eval/a2ui_eval/__init__.py)
- [eval/a2ui_eval/dataset.py](eval/a2ui_eval/dataset.py)
- [eval/a2ui_eval/scorers.py](eval/a2ui_eval/scorers.py)
- [eval/a2ui_eval/strategies/__init__.py](eval/a2ui_eval/strategies/__init__.py)
- [eval/a2ui_eval/strategies/subagent_tool.py](eval/a2ui_eval/strategies/subagent_tool.py)
- [eval/bin/report_evals.py](eval/bin/report_evals.py)
- [eval/bin/run_ci_evals.py](eval/bin/run_ci_evals.py)
- [eval/bin/transcrypt](eval/bin/transcrypt)
- [eval/datasets/.gitattributes](eval/datasets/.gitattributes)
- [eval/datasets/dataset_schema.json](eval/datasets/dataset_schema.json)
- [eval/main.py](eval/main.py)
- [eval/tasks.py](eval/tasks.py)
- [eval/tests/test_dataset.py](eval/tests/test_dataset.py)
- [eval/tests/test_run_ci_evals.py](eval/tests/test_run_ci_evals.py)
- [eval/tests/test_scorers.py](eval/tests/test_scorers.py)
- [eval/tests/test_strategies.py](eval/tests/test_strategies.py)

</details>



The A2UI Evaluation Framework provides a rigorous, automated system for verifying that Large Language Models (LLMs) can reliably generate valid, contextually appropriate, and secure user interfaces using the A2UI protocol. The framework is divided into two primary layers: a comprehensive system-level evaluation suite based on **Inspect AI** and version-specific **Specification-Level Evals** for rapid protocol validation.

## Framework Architecture

The framework is designed to be model-agnostic and secure, utilizing a multi-stage scoring pipeline that bridges natural language intents with structured code entities.

### System Overview
The evaluation lifecycle consists of four phases: **Resolution** (decrypting datasets via Transcrypt), **Execution** (parallelized model inference), **Scoring** (multi-stage validation), and **Analysis** (log visualization) [eval/README.md:6-10](), [eval/README.md:22-31]().

### Evaluation Flow Diagram
This diagram illustrates how a natural language prompt is transformed into a validated A2UI payload through the framework's components.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["prompts_v0_9_1.yaml"]
    end

    subgraph "Evaluation Engine (eval/)"
        B["inspect_ai.Task"]
        C["TransportFormat"]
        D["get_solver"]
    end

    subgraph "Code Entity Space"
        E["a2ui.schema.validator"]
        F["parse_response"]
        G["measured_model_graded_qa"]
    end

    A -- "load_a2ui_dataset" --> B
    B --> C
    C -- "prompt_generator.generate" --> D
    D -- "ChatMessageAssistant" --> F
    F -- "a2ui_json" --> E
    E -- "validator.validate" --> G
    G -- "GRADE: C/P/I" --> H["Score"]
```
Sources: [eval/tasks.py:64-117](), [eval/a2ui_eval/scorers.py:37-104](), [eval/a2ui_eval/dataset.py:41-111](), [eval/a2ui_eval/strategies/subagent_tool.py:58-71]()

---

## Inspect AI Eval Framework

The primary evaluation suite is located in `eval/` and built upon the **Inspect AI** orchestration engine. It uses a three-pillar architecture:

1.  **Tasks**: Defines high-level objectives for specific protocol versions, such as `a2ui_v0_9_1_eval` [eval/main.py:36]() or `a2ui_v1_0_eval` [eval/main.py:37](). These tasks are built by `build_task` [eval/tasks.py:125-133]().
2.  **Solvers**: Orchestrates the model's attempt to generate a UI. Different strategies exist, including `direct` (standard JSON), `subagent_tool` (using the `a2ui_specialist` tool), `express` (DSL-based), `elemental` (HTML-like), and `atom` [eval/a2ui_eval/strategies/__init__.py:74-81](). The `get_solver` function [eval/a2ui_eval/strategies/__init__.py:84-105]() retrieves the appropriate solver chain.
3.  **Scorers**: A hybrid pipeline including:
    *   **Algorithmic (`a2ui_scorer`)**: Uses the Python SDK's `TransportFormat` and internal `validator` for strict schema compliance, checking for valid JSON, root components, and unique IDs [eval/a2ui_eval/scorers.py:27-28](), [eval/a2ui_eval/scorers.py:200-201]().
    *   **Judging (`measured_model_graded_qa`)**: An LLM-as-judge scorer that uses a high-capability model (e.g., Gemini 3.6 Flash) to grade semantic accuracy based on `GRADER_INSTRUCTIONS` [eval/tasks.py:86-104](), [eval/a2ui_eval/scorers.py:29]().

### Dataset Security (Transcrypt)
To prevent model contamination, evaluation datasets are encrypted at rest using **Transcrypt** [eval/README.md:33-42](). Developers must initialize the local environment with `bin/transcrypt -p <PASSWORD>` to enable transparent git-based encryption/decryption [eval/README.md:37-38](). The dataset schema is defined in `datasets/dataset_schema.json` [eval/README.md:21]().

For details, see [Inspect AI Eval Framework](#9.1).

---

## Multi-Language Bridges

The evaluation framework supports running the same evaluation tasks against different Agent SDK implementations (Python, TypeScript, Dart). This is achieved through a system of language bridges.

**Agent SDK Evaluation Flow**
```mermaid
graph TD
    subgraph "Evaluation Framework (eval/)"
        A["main.py"] --> B{{"get_sdk_bridge(sdk)"}}
        B --> C["python_bridge.py"]
        B --> D["ts_bridge.py"]
        B --> E["dart_bridge.py"]
    end

    subgraph "Agent SDKs"
        C --> F["python/a2ui_agent"]
        D --> G["typescript/agents/a2ui_agent"]
        E --> H["dart/a2ui_agent"]
    end

    subgraph "SDK Bridge Runners"
        D --> I["ts_runner.mjs"]
        E --> J["dart_runner.dart"]
    end

    F -- "generate_prompt()" --> K["Prompt"]
    F -- "parse_and_validate()" --> L["Validated A2UI Payload"]
    G -- "generate_prompt()" --> K
    G -- "parse_and_validate()" --> L
    H -- "generate_prompt()" --> K
    H -- "parse_and_validate()" --> L

    K --> M["LLM (e.g., Gemini)"]
    M --> N["LLM Output (A2UI JSON)"]
    N --> L
    L --> O["Scorer (a2ui_scorer)"]
```
Sources: [eval/main.py:28-35](), [eval/a2ui_eval/__init__.py:15](), [eval/a2ui_eval/runner.py:33](), [eval/a2ui_eval/runner.py:34](), [eval/a2ui_eval/runner.py:35]()

Each SDK bridge implements the `AgentSdkBridge` interface, providing `generate_prompt` to build the format prompt and `parse_and_validate` to process the LLM's completion. The TypeScript and Dart bridges execute small runner scripts (`ts_runner.mjs`, `dart_runner.dart`) in child processes to interact with their respective SDKs [eval/DESIGN.md:37-38](). This setup ensures that the model, dataset, and LLM judge remain consistent across SDKs, allowing for direct comparison of SDK performance [eval/DESIGN.md:38-39]().

For details, see [Language Bridges & Format Optimizer](#9.2).

---

## Iterative Format Optimizer

The framework supports various inference formats and strategies, including `direct_json`, `express`, `elemental`, and `atom` [eval/a2ui_eval/strategies/__init__.py:74-81](). The `iterative_format_optimizer` is an experimental skill designed to iteratively refine the prompt format to improve model performance. This skill leverages the evaluation framework to test different prompt variations and track their success over time.

For details, see [Language Bridges & Format Optimizer](#9.2).

---

## CI Integration and Reporting

The framework is integrated into the project's CI via `eval/bin/run_ci_evals.py`. This script executes evaluations via `main.py`, checks results against a `--threshold`, and generates markdown summaries [eval/bin/run_ci_evals.py:95-158](), [eval/bin/run_ci_evals.py:209-212]().

### Evaluation Reporting
The framework generates detailed summaries via `report_evals.py` including:
*   **Algorithmic Pass/Fail**: Based on `a2ui_scorer` [eval/bin/report_evals.py:30-33]().
*   **Judging Grade**: A semantic score: **C** (Correct), **P** (Partial), or **I** (Incorrect) [eval/tasks.py:89-104](), [eval/bin/report_evals.py:36-39]().
*   **Inference Latency**: Tracks `evaluation_duration_seconds` and calculates average/median times [eval/bin/report_evals.py:155-165]().

| Metric | Purpose | Code Entity |
| :--- | :--- | :--- |
| **Accuracy** | Percentage of samples passing the threshold | `extract_accuracy` [eval/bin/report_evals.py:52-85]() |
| **Pass Percentage** | Success rate across a task | `check_threshold` [eval/bin/run_ci_evals.py:37-47]() |
| **Inference Time** | Performance benchmarking | `evaluation_duration_seconds` [eval/bin/report_evals.py:155-165]() |

Sources: [eval/bin/run_ci_evals.py:95-158](), [eval/bin/report_evals.py:53-172](), [eval/tests/test_run_ci_evals.py:176-195]()

---

# Page: Inspect AI Eval Framework

# Inspect AI Eval Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/a2ui-add-eval-datapoint/SKILL.md](.agents/skills/a2ui-add-eval-datapoint/SKILL.md)
- [eval/CONTRIBUTING_USE_CASES.md](eval/CONTRIBUTING_USE_CASES.md)
- [eval/DESIGN.md](eval/DESIGN.md)
- [eval/README.md](eval/README.md)
- [eval/a2ui_eval/__init__.py](eval/a2ui_eval/__init__.py)
- [eval/a2ui_eval/dataset.py](eval/a2ui_eval/dataset.py)
- [eval/a2ui_eval/scorers.py](eval/a2ui_eval/scorers.py)
- [eval/a2ui_eval/strategies/__init__.py](eval/a2ui_eval/strategies/__init__.py)
- [eval/a2ui_eval/strategies/subagent_tool.py](eval/a2ui_eval/strategies/subagent_tool.py)
- [eval/bin/report_evals.py](eval/bin/report_evals.py)
- [eval/bin/run_ci_evals.py](eval/bin/run_ci_evals.py)
- [eval/bin/transcrypt](eval/bin/transcrypt)
- [eval/datasets/.gitattributes](eval/datasets/.gitattributes)
- [eval/datasets/core_v0_9_1.yaml](eval/datasets/core_v0_9_1.yaml)
- [eval/datasets/core_v1_0.yaml](eval/datasets/core_v1_0.yaml)
- [eval/datasets/dataset_schema.json](eval/datasets/dataset_schema.json)
- [eval/examples/example_eval_case.json](eval/examples/example_eval_case.json)
- [eval/main.py](eval/main.py)
- [eval/tasks.py](eval/tasks.py)
- [eval/tests/test_dataset.py](eval/tests/test_dataset.py)
- [eval/tests/test_run_ci_evals.py](eval/tests/test_run_ci_evals.py)
- [eval/tests/test_scorers.py](eval/tests/test_scorers.py)
- [eval/tests/test_strategies.py](eval/tests/test_strategies.py)

</details>



The A2UI Evaluation Framework, located in the `eval/` directory, provides a rigorous, model-agnostic system for verifying that Large Language Models (LLMs) can accurately generate A2UI JSON structures [eval/README.md:1-5](). It leverages the **Inspect AI** orchestration engine to manage the lifecycle of evaluation tasks, including dataset resolution, parallelized execution, and multi-stage scoring [eval/main.py:24-25]().

## Architectural Philosophy

The framework is built on functional isolation, decoupling evaluation logic from specific models and transport protocols [eval/a2ui_eval/strategies/__init__.py:20-25](). It maps directly to the three-pillar architecture of Inspect AI:

| Inspect Component | A2UI Implementation | Primary Responsibility |
| :--- | :--- | :--- |
| **Dataset** | `MemoryDataset` via `load_a2ui_dataset` [eval/a2ui_eval/dataset.py:41-46]() | Loading prompts and ground-truth targets from YAML [eval/tasks.py:150-155](). |
| **Solver** | `direct`, `subagent_tool`, `express`, `elemental` [eval/a2ui_eval/strategies/__init__.py:20-25]() | Orchestrating the model's UI payload generation using specific strategies. |
| **Scorer** | `a2ui_scorer` and `measured_model_graded_qa` [eval/a2ui_eval/scorers.py:73-74]() | Determining structural validity and semantic correctness. |

### Data Flow and System Mapping
The following diagram illustrates the transition from high-level evaluation concepts to the specific code entities that implement them.

**Evaluation Framework Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Evaluation Task"]
        Prompt["User Intent Prompt"]
        Judge["LLM-as-Judge"]
    end

    subgraph "Code Entity Space (eval/)"
        A2uiTask["a2ui_v0_9_1_eval (tasks.py)"]
        Loader["load_a2ui_dataset (dataset.py)"]
        SolverChain["get_solver (strategies/__init__.py)"]
        AlgScorer["a2ui_scorer (scorers.py)"]
        LLMScorer["measured_model_graded_qa (scorers.py)"]
    end

    subgraph "Code Entity Space (a2ui_agent SDK)"
        Transport["AgentSdkBridge.generate_prompt"]
        Validator["AgentSdkBridge.parse_and_validate"]
    end

    Task --> A2uiTask
    Prompt --> Loader
    A2uiTask --> SolverChain
    SolverChain --> Transport
    A2uiTask --> AlgScorer
    AlgScorer --> Validator
    A2uiTask --> LLMScorer
```
Sources: [eval/tasks.py:108-157](), [eval/a2ui_eval/strategies/__init__.py:28-33](), [eval/a2ui_eval/scorers.py:73-74](), [eval/a2ui_eval/dataset.py:41-46](), [eval/a2ui_eval/runner.py:100-105](), [eval/a2ui_eval/runner.py:110-124]()

## Dataset Encryption with Transcrypt

To prevent data contamination where model crawlers ingest evaluation prompts from public repositories, the framework implements **encryption-at-rest** [eval/README.md:33]().

*   **Tool**: `transcrypt`, a script utilizing OpenSSL for transparent Git filters [eval/bin/transcrypt:1-1]().
*   **Configuration**: The `.gitattributes` file in the `datasets/` directory marks YAML files for encryption [eval/datasets/.gitattributes:1-1]().
*   **Workflow**:
    1.  Developers initialize with `bin/transcrypt -p <PASSWORD>` [eval/README.md:36-37]().
    2.  Git transparently decrypts files into the working tree using "smudge" filters [eval/README.md:39-40]().
    3.  Users can upgrade local configurations via `bin/transcrypt --upgrade` if encryption settings change [eval/README.md:49-50]().

Sources: [eval/README.md:33-62](), [eval/bin/transcrypt:1-1](), [eval/datasets/.gitattributes:1-1]()

## Solver Architecture & Evaluation Strategies

The framework supports multiple generation strategies via a solver chain architecture defined in `STRATEGIES` [eval/a2ui_eval/strategies/__init__.py:20-25]().

### Strategy: Direct, Express, and Elemental
These strategies use the `format_solver` to inject technical context and system instructions [eval/a2ui_eval/strategies/__init__.py:20-25]().
1.  **System Prompt Injection**: `format_system_prompt` generates a system message containing the protocol schema and catalog definitions [eval/tests/test_strategies.py:93-111]().
2.  **Compilation**: For `express` and `elemental`, the `compile_format_payload` solver converts the DSL back to standard A2UI JSON before it reaches the scorer [eval/a2ui_eval/strategies/__init__.py:20-25]().

### Strategy: Subagent Tool
The `subagent_tool` strategy simulates an agentic workflow where a primary LLM must delegate UI generation to a specialized tool [eval/a2ui_eval/strategies/subagent_tool.py:161-163]().
*   **`a2ui_specialist`**: A tool that internally invokes another LLM with the full A2UI system prompt generated by `generate_prompt` [eval/a2ui_eval/strategies/subagent_tool.py:49-119]().
*   **`extract_subagent_payload`**: A solver that retrieves the generated JSON from the `PAYLOAD_STORE_KEY` in the Inspect store and wraps it in `<a2ui-json>` tags for the scorer [eval/a2ui_eval/strategies/subagent_tool.py:140-158]().

**Subagent Tool Strategy Data Flow**
```mermaid
graph TD
    UserPrompt["User Prompt"] --> PrimaryLLM["Primary LLM"]
    PrimaryLLM -- "Tool Call: a2ui_specialist(input=UserPrompt)" --> A2UISpecialist["a2ui_specialist (tool)"]
    A2UISpecialist -- "Generate Prompt" --> GeneratePrompt["generate_prompt (runner.py)"]
    GeneratePrompt --> GeneratedSnippet["System Prompt Snippet"]
    A2UISpecialist -- "Construct Messages" --> SecondaryLLM["Secondary LLM (get_model().generate)"]
    SecondaryLLM -- "A2UI JSON Completion" --> ParseValidate["parse_and_validate (runner.py)"]
    ParseValidate -- "Compiled JSON" --> StorePayload["store().set(PAYLOAD_STORE_KEY, payload)"]
    StorePayload --> A2UISpecialistReturn["Return 'Success'"]
    A2UISpecialistReturn --> PrimaryLLMResponse["Primary LLM Response (Tool Output)"]
    PrimaryLLMResponse --> ExtractPayload["extract_subagent_payload (solver)"]
    ExtractPayload -- "Formatted <a2ui-json> payload" --> Scorer["a2ui_scorer (scorers.py)"]
```
Sources: [eval/a2ui_eval/strategies/subagent_tool.py:49-158](), [eval/tests/test_strategies.py:114-127](), [eval/a2ui_eval/runner.py:100-105]()

## Multi-Stage Scoring

The framework employs a hybrid scoring strategy to evaluate both technical correctness and semantic alignment.

### Stage 1: Algorithmic Validation (`a2ui_scorer`)
This scorer uses the `parse_and_validate` logic from the selected SDK to perform strict structural checks [eval/a2ui_eval/scorers.py:107-116]():
1.  **Parsing**: `parse_and_validate` extracts JSON payloads from `<a2ui-json>` tags [eval/a2ui_eval/runner.py:110-124]().
2.  **Schema Validation**: Checking JSON against the protocol schema (v0.9.1 or v1.0) [eval/a2ui_eval/scorers.py:107-116]().
3.  **Integrity**: The validator catches duplicate IDs [eval/tests/test_scorers.py:213](), missing root components [eval/tests/test_scorers.py:179](), or broken parent-child relationships [eval/tests/test_scorers.py:242]().

### Stage 3: LLM-as-Judge (`measured_model_graded_qa`)
For semantic evaluation, a second LLM (the grader) compares the output against a target description [eval/tasks.py:110-111]().
*   **Grades**: C (Correct), P (Partial), or I (Incorrect) [eval/tasks.py:90]().
*   **Instructions**: The `GRADER_INSTRUCTIONS` tell the judge to ignore minor variations in IDs or label synonyms (e.g., "Submit" vs "Send") [eval/tasks.py:96-103]().
*   **Instrumentation**: This scorer also records evaluation duration and token usage in metadata [eval/a2ui_eval/scorers.py:168-174]().

**Scoring Pipeline**
```mermaid
graph LR
    Output["LLM Completion"] --> AlgScorer["a2ui_scorer (scorers.py)"]
    AlgScorer -- "Valid A2UI Payload" --> LLMScorer["measured_model_graded_qa (scorers.py)"]
    AlgScorer -- "Invalid A2UI Payload" --> FailScore["Score: 0.0 (Algorithmic Failure)"]
    LLMScorer --> FinalScore["Final Score (C/P/I)"]

    subgraph "Runner"
        ParseValidate["parse_and_validate"]
    end
    AlgScorer -.-> ParseValidate
```
Sources: [eval/tasks.py:89-104](), [eval/a2ui_eval/scorers.py:73-178](), [eval/tests/test_scorers.py:38-226](), [eval/a2ui_eval/runner.py:110-124]()

## Execution and CI Integration

### Running Locally
Evaluations are executed via `uv` and the `main.py` entry point [eval/README.md:69-70]():
```bash
# Run evaluations with default settings
uv run main.py

# Run a quick sanity check (2 samples)
uv run main.py --sanity
```
Results can be explored using the Inspect View web interface: `uv run inspect view start` [eval/README.md:81]().

### CI Pipeline and Reporting
The `run_ci_evals.py` script manages the process in automated environments [eval/bin/run_ci_evals.py:16-17]():
1.  **Execution**: Builds the command via `build_main_command` with a timestamped seed [eval/bin/run_ci_evals.py:51-90]().
2.  **Threshold Checking**: Compares the pass percentage against the `--threshold` [eval/bin/run_ci_evals.py:38-46]().
3.  **Reporting**: Generates a consolidated markdown report containing sample results and failure details [eval/bin/report_evals.py:175-182]().

Sources: [eval/bin/run_ci_evals.py:16-190](), [eval/bin/report_evals.py:53-116](), [eval/tests/test_run_ci_evals.py:176-195]()

## Dataset Schema and Adding Eval Cases

Evaluation data points are stored in `datasets/*.yaml` files and must conform to the JSON schema defined in `datasets/dataset_schema.json` [eval/README.md:19-20]().

The schema defines the structure for each evaluation sample, including:
*   `name`: A unique identifier for the sample.
*   `description`: A natural language description of the desired UI.
*   `target`: The expected A2UI JSON output (ground truth).
*   `catalog`: The path to the catalog JSON file to use for this sample.
*   `role_description`: Optional, describes the agent's role.
*   `workflow_description`: Optional, describes the agent's workflow.

To contribute new evaluation cases, the `a2ui-add-eval-datapoint` skill can be used to automatically convert data into the dataset format [eval/CONTRIBUTING_USE_CASES.md:12-13](). This skill helps ensure that multi-turn conversation context, including unrelated tool calls, is correctly captured [eval/CONTRIBUTING_USE_CASES.md:15-16](). Examples of unencrypted multi-turn cases can be found in `examples/example_eval_case.json` [eval/CONTRIBUTING_USE_CASES.md:17-18]().

Sources: [eval/README.md:19-20](), [eval/datasets/dataset_schema.json:1-1](), [eval/CONTRIBUTING_USE_CASES.md:12-18](), [.agents/skills/a2ui-add-eval-datapoint/SKILL.md:1-1]()

---

# Page: Language Bridges & Format Optimizer

# Language Bridges & Format Optimizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blueprints/README.md](blueprints/README.md)
- [blueprints/skills/a2ui-blueprint-maintenance/SKILL.md](blueprints/skills/a2ui-blueprint-maintenance/SKILL.md)
- [docs/proposals/eval_suite_expansion.md](docs/proposals/eval_suite_expansion.md)
- [docs/proposals/spec_driven_development.md](docs/proposals/spec_driven_development.md)
- [eval/a2ui_eval/strategies/format.py](eval/a2ui_eval/strategies/format.py)
- [eval/iterative_format_optimizer/skills/inference-format-optimizer/scripts/optimize_format.py](eval/iterative_format_optimizer/skills/inference-format-optimizer/scripts/optimize_format.py)
- [eval/iterative_format_optimizer/skills/inference-format-optimizer/scripts/utils/archiver.py](eval/iterative_format_optimizer/skills/inference-format-optimizer/scripts/utils/archiver.py)
- [eval/iterative_format_optimizer/skills/inference-format-optimizer/scripts/utils/format_tools.py](eval/iterative_format_optimizer/skills/inference-format-optimizer/scripts/utils/format_tools.py)
- [eval/iterative_format_optimizer/skills/inference-format-optimizer/tests/test_optimize_format.py](eval/iterative_format_optimizer/skills/inference-format-optimizer/tests/test_optimize_format.py)
- [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/__init__.py](python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/__init__.py)
- [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/compiler.py](python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/compiler.py)
- [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/decompiler.py](python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/decompiler.py)
- [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/format.py](python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/format.py)
- [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/parser.py](python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/parser.py)
- [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/prompt_generator.py](python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/prompt_generator.py)
- [python/a2ui_agent/tests/conformance/test_skill_conformance.py](python/a2ui_agent/tests/conformance/test_skill_conformance.py)
- [python/a2ui_agent/tests/elemental/test_integration.py](python/a2ui_agent/tests/elemental/test_integration.py)
- [python/a2ui_agent/tests/elemental/test_multi_catalog.py](python/a2ui_agent/tests/elemental/test_multi_catalog.py)
- [python/a2ui_agent/tests/elemental/test_prompt_generator.py](python/a2ui_agent/tests/elemental/test_prompt_generator.py)
- [python/a2ui_agent/tests/test_model_backed_catalogs.py](python/a2ui_agent/tests/test_model_backed_catalogs.py)
- [python/a2ui_agent/tests/test_prompt_examples.py](python/a2ui_agent/tests/test_prompt_examples.py)
- [python/a2ui_agent/tests/test_specification_roundtrip.py](python/a2ui_agent/tests/test_specification_roundtrip.py)

</details>



This page details the language bridges used in the A2UI evaluation framework and the iterative format optimizer skill. The language bridges (`python_bridge`, `ts_bridge`/`ts_runner.mjs`, `dart_bridge`/`dart_runner.dart`) enable the evaluation framework to execute SDK code in different languages. The iterative format optimizer skill, along with its baselines and history, is designed to improve the efficiency and quality of agent-generated A2UI payloads.

## Language Bridges

The A2UI evaluation framework (`eval/`) utilizes language-specific bridges to execute SDK code under evaluation. These bridges abstract away the complexities of inter-process communication and allow the Python-based evaluation harness to interact with A2UI SDKs implemented in other languages like TypeScript and Dart.

### Python Bridge

The Python bridge (`eval/a2ui_eval/bridges/python_bridge.py`) directly leverages the Python A2UI Agent SDK. It provides methods for generating prompts and parsing/validating A2UI payloads.

Key functions include:
*   `generate_prompt(format_name, version, catalog_path)`: Generates a system prompt snippet for a given format, protocol version, and catalog. This is used by the `format_system_prompt` solver [eval/a2ui_eval/strategies/format.py:77-83]().
*   `parse_and_validate(format_name, version, catalog_path, surface_id, completion, timeout)`: Parses and validates an agent's completion (raw output) against the specified format, protocol version, and catalog. This is used by the `_compile_and_validate` function [eval/a2ui_eval/strategies/format.py:200-206]().

The Python bridge uses the `a2ui.inference_formats` module to handle different inference formats like `ExpressFormat`, `AtomFormat`, and `ElementalFormat` [python/a2ui_agent/tests/conformance/test_skill_conformance.py:24-26]().

Sources:
*   [eval/a2ui_eval/bridges/python_bridge.py]()
*   [eval/a2ui_eval/strategies/format.py:77-83]()
*   [eval/a2ui_eval/strategies/format.py:200-206]()
*   [python/a2ui_agent/tests/conformance/test_skill_conformance.py:24-26]()

### TypeScript Bridge

The TypeScript bridge (`eval/a2ui_eval/bridges/ts_bridge.py`) communicates with a Node.js runner (`eval/a2ui_eval/bridges/ts_runner.mjs`) to execute TypeScript SDK code. This allows the evaluation framework to test the TypeScript Agent SDK.

The `ts_runner.mjs` script acts as an intermediary, exposing functions to:
*   Generate prompt instructions based on a catalog and format.
*   Parse and validate A2UI payloads.

The Python `ts_bridge.py` orchestrates the execution of `ts_runner.mjs` using `subprocess` calls.

Sources:
*   [eval/a2ui_eval/bridges/ts_bridge.py]()
*   [eval/a2ui_eval/bridges/ts_runner.mjs]()

### Dart Bridge

Similarly, the Dart bridge (`eval/a2ui_eval/bridges/dart_bridge.py`) interacts with a Dart runner (`eval/a2ui_eval/bridges/dart_runner.dart`) to evaluate the Dart Agent SDK.

The `dart_runner.dart` script provides the necessary functionalities for:
*   Generating prompt instructions.
*   Parsing and validating A2UI outputs.

The Python `dart_bridge.py` manages the execution of the Dart runner via `subprocess`.

Sources:
*   [eval/a2ui_eval/bridges/dart_bridge.py]()
*   [eval/a2ui_eval/bridges/dart_runner.dart]()

### Bridge Architecture

The language bridges share a common interface defined in `eval/a2ui_eval/bridges/base.py`. This interface ensures that each SDK bridge provides `generate_prompt` and `parse_and_validate` methods, allowing the evaluation strategies to interact with them uniformly.

The `get_sdk_bridge` function [eval/a2ui_eval/bridges/__init__.py]() is responsible for instantiating the correct bridge based on the requested SDK (e.g., "python", "typescript", "dart").

The overall flow for format-based evaluation is:

```mermaid
graph TD
    A[Evaluation Task] --> B{Select SDK & Format};
    B --> C[get_sdk_bridge(sdk)];
    C --> D{SDK Bridge (e.g., PythonBridge)};
    D -- "generate_prompt" --> E[LLM System Prompt];
    E --> F[LLM Inference];
    F -- "LLM Completion" --> G{SDK Bridge};
    G -- "parse_and_validate" --> H[A2UI JSON Payload];
    H --> I[Scoring & Reporting];

    subgraph "Language Bridges"
        D -- "Python SDK" --> PythonBridge["python_bridge.py"];
        D -- "TypeScript SDK" --> TSBridge["ts_bridge.py"];
        TSBridge -- "Calls Node.js" --> TSRunner["ts_runner.mjs"];
        D -- "Dart SDK" --> DartBridge["dart_bridge.py"];
        DartBridge -- "Calls Dart" --> DartRunner["dart_runner.dart"];
    end
```
Title: Language Bridge Interaction in Evaluation
Sources:
*   [eval/a2ui_eval/bridges/base.py]()
*   [eval/a2ui_eval/bridges/__init__.py]()

## Format-based Evaluation Strategy

The `format.py` module [eval/a2ui_eval/strategies/format.py]() defines solvers for format-based evaluation.

*   `format_system_prompt(format_name, version)`: This solver injects system prompt instructions generated by the selected SDK bridge into the LLM's context [eval/a2ui_eval/strategies/format.py:67-125](). It retrieves the catalog path from the task metadata and uses the `generate_prompt` method [eval/a2ui_eval/strategies/format.py:78-83]().
*   `compile_format_payload(format_name, version, sdk)`: After the LLM generates a completion, this solver uses the SDK bridge's `parse_and_validate` method to compile the format-specific output back into a standard A2UI JSON payload [eval/a2ui_eval/strategies/format.py:200-206](). This step is crucial for formats like Express, Elemental, and Atom, which are token-efficient inference formats and need to be compiled into A2UI JSON.

The `format_solver` function [eval/a2ui_eval/strategies/format.py:299-308]() assembles the complete solver chain for a given format, including generating the system prompt and compiling the payload.

Sources:
*   [eval/a2ui_eval/strategies/format.py]()
*   [eval/a2ui_eval/strategies/format.py:67-125]()
*   [eval/a2ui_eval/strategies/format.py:78-83]()
*   [eval/a2ui_eval/strategies/format.py:200-206]()
*   [eval/a2ui_eval/strategies/format.py:299-308]()

## Inference Formats

The A2UI Agent SDKs support various inference formats designed to optimize LLM interaction. These formats are crucial for the format optimizer.

*   **Direct JSON**: The agent directly outputs A2UI JSON.
*   **Express**: A more concise, programmatic language for defining A2UI. `ExpressFormat` [python/a2ui_agent/tests/conformance/test_skill_conformance.py:26]() and `ExpressCompiler` [python/a2ui_agent/tests/test_model_backed_catalogs.py:71]() are used for this.
*   **Elemental**: An HTML5-like markup for A2UI. `ElementalFormat` [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/format.py:31]() and `ElementalCompiler` [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/parser.py:50]() handle this.
*   **Atom**: A Lisp-like S-expression format. `AtomFormat` [python/a2ui_agent/tests/conformance/test_skill_conformance.py:25]() and `AtomCompiler` [eval/iterative_format_optimizer/skills/inference-format-optimizer/scripts/utils/format_tools.py:70]() are used.

These formats have corresponding parsers and compilers/decompilers within the SDKs to convert between the format-specific syntax and the canonical A2UI JSON payload. For example, `ElementalDecompiler` [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/decompiler.py]() converts A2UI JSON back to Elemental HTML.

The `test_specification_roundtrip.py` [python/a2ui_agent/tests/test_specification_roundtrip.py]() ensures that A2UI JSON examples can be decompiled into these formats and then recompiled back to the original JSON without loss of information.

Sources:
*   [python/a2ui_agent/tests/conformance/test_skill_conformance.py:26]()
*   [python/a2ui_agent/tests/test_model_backed_catalogs.py:71]()
*   [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/format.py:31]()
*   [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/parser.py:50]()
*   [python/a2ui_agent/tests/conformance/test_skill_conformance.py:25]()
*   [eval/iterative_format_optimizer/skills/inference-format-optimizer/scripts/utils/format_tools.py:70]()
*   [python/a2ui_agent/src/a2ui/inference_formats/experimental/elemental/decompiler.py]()
*   [python/a2ui_agent/tests/test_specification_roundtrip.py]()

## Iterative Format Optimizer Skill

The `inference-format-optimizer` skill [eval/iterative_format_optimizer/skills/inference-format-optimizer/SKILL.md]() is an agent skill designed to iteratively improve the performance of inference formats. It leverages the language bridges and evaluation framework to:

1.  **Generate Prompt Instructions**: It uses the `prompt_generator` of a given format to create instructions for the LLM [python/a2ui_agent/tests/conformance/test_skill_conformance.py:50-73]().
2.  **Compile and Decompile**: It can compile snippets from various formats into A2UI JSON and decompile A2UI JSON back into format-specific strings [eval/iterative_format_optimizer/skills/inference-format-optimizer/scripts/utils/format_tools.py:51-143](). This round-trip capability is essential for verifying the integrity of the format transformations.
3.  **Analyze AST**: For some formats, it can parse snippets into their Abstract Syntax Tree (AST) representation [eval/iterative_format_optimizer/skills/inference-format-optimizer/scripts/utils/format_tools.py:145-181]().

The optimizer skill uses a `SkillGenerator` [python/a2ui_agent/tests/conformance/test_skill_conformance.py:112]() to create skills that can generate base rules, catalog instructions, and full skill definitions for different inference formats [python/a2ui_agent/tests/conformance/test_skill_conformance.py:38-134](). This allows the agent to dynamically adapt its prompting strategy based on the chosen format.

The `format_tools.py` script [eval/iterative_format_optimizer/skills/inference-format-optimizer/scripts/utils/format_tools.py]() provides CLI utilities for testing these compilation and decompilation processes, which are integral to the optimizer's operation.

```mermaid
graph TD
    A[Iterative Format Optimizer Skill] --> B{Select Inference Format};
    B --> C[Format's Prompt Generator];
    C -- "generate_base_rules()" --> D[LLM Base Rules];
    C -- "generate_catalog_instructions()" --> E[LLM Catalog Instructions];
    D & E --> F[Combined System Prompt];
    F --> G[LLM Inference];
    G -- "LLM Output (Format Snippet)" --> H[Format's Compiler];
    H -- "Compile" --> I[A2UI JSON Payload];
    I --> J[Evaluation Metrics];
    J -- "Feedback" --> A;

    I -- "Decompile (optional)" --> K[Format Snippet];
    K --> L[AST Parser (optional)];
```
Title: Iterative Format Optimizer Workflow
Sources:
*   [eval/iterative_format_optimizer/skills/inference-format-optimizer/SKILL.md]()
*   [eval/iterative_format_optimizer/skills/inference-format-optimizer/scripts/utils/format_tools.py]()
*   [eval/iterative_format_optimizer/skills/inference-format-optimizer/scripts/utils/format_tools.py:51-143]()
*   [eval/iterative_format_optimizer/skills/inference-format-optimizer/scripts/utils/format_tools.py:145-181]()
*   [python/a2ui_agent/tests/conformance/test_skill_conformance.py:112]()
*   [python/a2ui_agent/tests/conformance/test_skill_conformance.py:38-134]()
*   [python/a2ui_agent/tests/conformance/test_skill_conformance.py:50-73]()

### Baselines and History

The iterative format optimizer maintains baselines and a history of performance metrics for different inference formats. This allows it to track improvements and regressions over time. The goal is to identify and promote formats that lead to more efficient, accurate, and token-optimized A2UI generation by LLMs. The `conformance` tests [python/a2ui_agent/tests/conformance/test_skill_conformance.py]() and `test_prompt_examples.py` [python/a2ui_agent/tests/test_prompt_examples.py]() are part of this continuous evaluation, ensuring that the formats remain robust and correctly interpreted by the SDKs.

The concept of "blueprints" [blueprints/README.md]() and "spec-driven development" [docs/proposals/spec_driven_development.md]() also plays a role in defining the expected behavior and compliance of these formats across different SDKs, providing a structured way to track and validate their implementation.

Sources:
*   [python/a2ui_agent/tests/conformance/test_skill_conformance.py]()
*   [python/a2ui_agent/tests/test_prompt_examples.py]()
*   [blueprints/README.md]()
*   [docs/proposals/spec_driven_development.md]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.prettierignore](.prettierignore)
- [README.md](README.md)
- [docs/overrides/partials/header.html](docs/overrides/partials/header.html)
- [docs/overrides/partials/nav.html](docs/overrides/partials/nav.html)
- [docs/public/composer/composer_renderer_integration.md](docs/public/composer/composer_renderer_integration.md)
- [docs/public/composer/index.md](docs/public/composer/index.md)
- [docs/public/index.md](docs/public/index.md)
- [docs/public/introduction/agent-ui-ecosystem.md](docs/public/introduction/agent-ui-ecosystem.md)
- [docs/public/stylesheets/custom.css](docs/public/stylesheets/custom.css)
- [docs/scripts/README.md](docs/scripts/README.md)
- [docs/scripts/convert_docs.py](docs/scripts/convert_docs.py)
- [docs/scripts/test_convert_docs.py](docs/scripts/test_convert_docs.py)
- [docs/site/.gitignore](docs/site/.gitignore)
- [docs/site/README.md](docs/site/README.md)
- [docs/site/astro.config.mjs](docs/site/astro.config.mjs)
- [docs/site/package-lock.json](docs/site/package-lock.json)
- [docs/site/package.json](docs/site/package.json)
- [docs/site/public/.nojekyll](docs/site/public/.nojekyll)
- [docs/site/scripts/prepare-spec-assets.mjs](docs/site/scripts/prepare-spec-assets.mjs)
- [docs/site/src/assets/A2UI_dark.svg](docs/site/src/assets/A2UI_dark.svg)
- [docs/site/src/assets/A2UI_light.svg](docs/site/src/assets/A2UI_light.svg)
- [mkdocs.yaml](mkdocs.yaml)
- [requirements-docs.txt](requirements-docs.txt)
- [samples/community/client/angular/projects/a2a-chat-canvas/README.md](samples/community/client/angular/projects/a2a-chat-canvas/README.md)
- [samples/community/client/angular/projects/a2a-chat-canvas/src/lib/a2a-renderer/catalog/a2ui-data-part/a2ui-data-part.html](samples/community/client/angular/projects/a2a-chat-canvas/src/lib/a2a-renderer/catalog/a2ui-data-part/a2ui-data-part.html)
- [samples/community/client/angular/projects/a2a-chat-canvas/src/lib/a2a-renderer/catalog/a2ui-data-part/a2ui-data-part.ts](samples/community/client/angular/projects/a2a-chat-canvas/src/lib/a2a-renderer/catalog/a2ui-data-part/a2ui-data-part.ts)
- [samples/community/client/angular/projects/a2a-chat-canvas/src/lib/a2a-renderer/catalog/a2ui-data-part/resolver.ts](samples/community/client/angular/projects/a2a-chat-canvas/src/lib/a2a-renderer/catalog/a2ui-data-part/resolver.ts)
- [samples/community/client/angular/projects/a2a-chat-canvas/src/lib/config.ts](samples/community/client/angular/projects/a2a-chat-canvas/src/lib/config.ts)
- [samples/community/client/angular/projects/a2a-chat-canvas/src/lib/services/chat-service.ts](samples/community/client/angular/projects/a2a-chat-canvas/src/lib/services/chat-service.ts)

</details>



The A2UI documentation system is a multi-stage pipeline that transforms technical specifications, markdown guides, and JSON schemas into a unified, searchable static site. It leverages **MkDocs** with the **Material theme**, supplemented by custom Python preprocessing scripts to handle platform-specific formatting and schema distribution.

## System Architecture

The documentation build process is managed by a GitHub Actions workflow that orchestrates dependency installation, schema synchronization, content transformation, and site generation.

### Documentation Data Flow

Title: Documentation Data Flow
```mermaid
graph TD
    subgraph "Source_Space"
        SPEC["specification/*.json"]
        MD_DOCS["docs/**/*.md"]
        CONFIG["mkdocs.yaml"]
        ASTRO_SITE["docs/site (Astro/Starlight)"]
    end

    subgraph "Preprocessing_Space"
        CONV_SCRIPT["convert_docs.py"]
        ALERTS["GitHub Alerts (> [!TIP])"]
        EMOJIS["Emoji Quotes (> 💡)"]
        MK_ADM["MkDocs Admonitions (!!! tip)"]
        PREP_SPEC_ASSETS["prepare-spec-assets.mjs"]
        REMARK_INCLUDES["remark-a2ui-includes.mjs"]
    end

    subgraph "Build_Space"
        CP_SCHEMA["Copy & Flatten Schemas"]
        RUN_CONV["run_conversion()"]
        MK_BUILD["mkdocs build / gh-deploy"]
        ASTRO_BUILD["astro build"]
        LYCHEE["lychee link checker"]
    end

    SPEC --> PREP_SPEC_ASSETS
    SPEC --> REMARK_INCLUDES
    MD_DOCS --> RUN_CONV
    ALERTS --> CONV_SCRIPT
    EMOJIS --> CONV_SCRIPT
    CONV_SCRIPT --> RUN_CONV
    
    RUN_CONV --> MK_ADM
    PREP_SPEC_ASSETS --> CP_SCHEMA
    CP_SCHEMA --> ASTRO_BUILD
    REMARK_INCLUDES --> ASTRO_BUILD
    MK_ADM --> MK_BUILD
    CONFIG --> MK_BUILD
    MK_BUILD --> LYCHEE
    ASTRO_BUILD --> LYCHEE
    
    MK_BUILD --> SITE_MKDOCS["/site (MkDocs HTML)"]
    ASTRO_BUILD --> SITE_ASTRO["docs/site/dist (Astro HTML)"]
    ASTRO_SITE --> ASTRO_BUILD
```

**Sources:**
- [mkdocs.yaml:1-191]()
- [docs/scripts/convert_docs.py:118-129]()
- [docs/scripts/README.md:1-23]()
- [docs/site/README.md:1-77]()
- [docs/site/scripts/prepare-spec-assets.mjs:1-102]()

---

## Core Technologies

### MkDocs & Material Theme
The site uses `mkdocs-material` as its primary theme engine [requirements-docs.txt:1](). Configuration in `mkdocs.yaml` defines the visual identity, including **Google Sans** typography [mkdocs.yaml:116](), custom A2UI logos [mkdocs.yaml:119](), and a palette toggle between light and slate modes [mkdocs.yaml:137-150]().

Key extensions and plugins enabled include:
*   **Admonitions**: Support for callout blocks [mkdocs.yaml:170]().
*   **Mermaid**: Support for diagrams via `pymdownx.superfences` [mkdocs.yaml:186-190]().
*   **Snippets**: Allows embedding external code files via `pymdownx.snippets` [mkdocs.yaml:183-185]().
*   **Redirects**: Manages legacy URLs after documentation reorganizations [requirements-docs.txt:9]().
*   **Macros**: Used for dynamic content injection [requirements-docs.txt:2]().

### Astro & Starlight
The `docs/site` directory contains a next-generation documentation portal built with **Astro** and **Starlight** [docs/site/README.md:3-4](). This system is designed to eventually replace the MkDocs site, preserving existing GitHub Pages deployment, canonical JSON Schema `$id` URLs, and single-source-of-truth Markdown authoring [docs/site/README.md:6-9]().

Key features of the Astro/Starlight site include:
*   **Static Site Generation (SSG)**: Provided by Astro for custom marketing pages and interactive UI demos [docs/site/README.md:18]().
*   **Documentation Engine**: Starlight provides sidebar navigation, table of contents, theme synchronization, and **Pagefind** full-text search [docs/site/README.md:19]().
*   **Styling**: Uses **Tailwind CSS v4** and custom CSS tokens for a modern aesthetic [docs/site/README.md:20]().
*   **Code Highlighting**: **Expressive Code** (built into Starlight) supports various languages including A2UI Express, Python, TypeScript, Swift, Kotlin, and Dart [docs/site/README.md:22]().
*   **Diagrams & Alerts**: Uses `remark-github-blockquote-alert` and a Remark Include Plugin for native rendering of GitHub alerts and zero-duplication file inclusions [docs/site/README.md:23]().

### Navigation and Structure
The site navigation for the MkDocs site is explicitly defined in the `nav` section of `mkdocs.yaml` [mkdocs.yaml:35-94](). It organizes content into high-level categories:
*   **Introduction & FAQ**: Onboarding and ecosystem comparisons.
*   **Concepts**: Core architectural principles (Data Flow, Binding, Catalogs).
*   **Guides**: Practical implementation steps for clients, agents, and MCP integrations.
*   **Specifications**: Versioned protocol documentation (v1.0, v0.9.1, v0.9, v0.8).
*   **Ecosystem**: Information about community renderers and A2UI in the world.

**Sources:**
- [mkdocs.yaml:35-94]()
- [mkdocs.yaml:113-191]()
- [requirements-docs.txt:1-9]()
- [docs/site/README.md:3-23]()

---

## Preprocessing

### Admonition Conversion (`convert_docs.py`)
A2UI documentation is often authored in environments that favor GitHub-flavored markdown. To maintain compatibility with MkDocs' `admonition` extension, the `convert_docs.py` script performs format conversion.

*   **Emoji Quotes**: Maps patterns like `> 💡 **Tip**` to MkDocs `!!! tip "Tip"` using the `EMOJI_PATTERN` regex [docs/scripts/convert_docs.py:38]().
*   **GitHub Alerts**: Maps official syntax like `> [!WARNING]` to MkDocs `!!! warning` via the `GITHUB_ALERT_PATTERN` [docs/scripts/convert_docs.py:41-43]().
*   **Cleanup**: The `clean_body_for_mkdocs` function removes leading `>` markers and manages indentation to satisfy MkDocs requirements [docs/scripts/convert_docs.py:49-75]().

### Schema Distribution (`prepare-spec-assets.mjs`)
The documentation build process ensures that versioned JSON schemas are accessible. The `docs/site/scripts/prepare-spec-assets.mjs` script copies `specification/*` and `catalogs/{basic,mcp}/v1/*` into `docs/site/public/specification/` [docs/site/README.md:75-76](). It also flattens `<version>/json/*.json` to `<version>/*.json` to ensure canonical `$id` URLs resolve correctly [docs/site/scripts/prepare-spec-assets.mjs:89-95](). This script runs before `astro build` [docs/site/package.json:9]().

**Sources:**
- [docs/scripts/convert_docs.py:25-105]()
- [docs/site/scripts/prepare-spec-assets.mjs:1-102]()
- [docs/site/README.md:75-76]()
- [docs/site/package.json:9]()

---

## CI/CD and Validation

The documentation build is validated using `pytest` and the `lychee` link checker.

Title: Documentation Logic Validation
```mermaid
sequenceDiagram
    participant TestRunner as "pytest"
    participant Script as "convert_docs.py"
    participant Logic as "to_mkdocs()"
    participant Lychee as "lychee-action"

    TestRunner->>Script: test_standard_a2ui_conversion()
    Script->>Logic: Process emoji-style blockquote
    Logic-->>TestRunner: Return "!!! info" block

    TestRunner->>Script: test_github_alert_to_mkdocs()
    Script->>Logic: Process "> [!WARNING]"
    Logic-->>TestRunner: Return "!!! warning" block

    TestRunner->>Lychee: Verify Markdown links
    Lychee-->>TestRunner: Success/Fail report
```

### Validation Suite
The `test_convert_docs.py` file covers several critical scenarios:
*   **Standard Conversion**: Verifies that standard A2UI emojis map to the correct MkDocs headers [docs/scripts/test_convert_docs.py:25-50]().
*   **Empty Titles**: Ensures `> 💡` converts to `!!! tip ""` [docs/scripts/test_convert_docs.py:53-61]().
*   **Spacing Preservation**: Confirms that internal blank lines (paragraph breaks) are preserved while leading/trailing blockquote markers are cleaned [docs/scripts/test_convert_docs.py:65-85]().
*   **Isolation**: Ensures multiple blocks in a single file do not "bleed" into each other [docs/scripts/test_convert_docs.py:89-98]().

### Workflow Pipeline
The documentation CI/CD pipeline is configured to build and deploy the documentation site. This typically involves:
1.  **Dependency Installation**: Installing Python packages required for MkDocs and its plugins from `requirements-docs.txt`.
2.  **Content Transformation**: Running `convert_docs.py` to preprocess markdown files.
3.  **Build and Verification**: Executing `mkdocs build` to generate the static site and running `lychee` to check for broken links. For the Astro site, `astro build` is used [docs/site/package.json:10]().
4.  **Deployment**: Deploying the generated site to GitHub Pages or a similar hosting service.

**Sources:**
- [docs/scripts/test_convert_docs.py:25-114]()
- [requirements-docs.txt:1-9]()
- [docs/site/package.json:10]()

---

## Documentation Content Map

The `docs/public` directory is structured to provide a clear and navigable content hierarchy for users. This organization is reflected in the `mkdocs.yaml` navigation [mkdocs.yaml:35-94]().

### Concepts
This section introduces fundamental A2UI ideas:
*   **Overview**: High-level introduction to A2UI.
*   **Glossary**: Definitions of key terms [mkdocs.yaml:48]().
*   **Data Flow**: How information moves through the A2UI system [mkdocs.yaml:49]().
*   **Components & Structure**: The building blocks of A2UI UIs [mkdocs.yaml:50]().
*   **Data Binding**: How UI elements connect to data models [mkdocs.yaml:51]().
*   **Catalogs**: Collections of available components and functions [mkdocs.yaml:52]().
*   **Transports**: Mechanisms for sending A2UI messages [mkdocs.yaml:53]().
*   **Actions**: User interactions and their handling [mkdocs.yaml:54]().

For details, see [Concept & Guide Content](#10.1).

### Guides
Practical, how-to instructions for various user roles:
*   **Client Setup**: Integrating A2UI renderers into applications [mkdocs.yaml:57]().
*   **Agent Development**: Building agents that generate A2UI [mkdocs.yaml:58]().
*   **Renderer Development**: Creating new A2UI renderers [mkdocs.yaml:60]().
*   **Defining Your Own Catalog**: Customizing component sets [mkdocs.yaml:61]().
*   **Authoring Universal Components**: Creating reusable components across frameworks [mkdocs.yaml:62]().
*   **A2UI + MCP**: Guides for integrating A2UI with the Model Context Protocol [mkdocs.yaml:64-67]().

For details, see [Concept & Guide Content](#10.1).

### Reference
Detailed information on A2UI elements:
*   **Component Gallery**: Visual examples and usage of standard components [mkdocs.yaml:69]().
*   **Message Reference**: Structure of A2UI protocol messages [mkdocs.yaml:70]().
*   **Renderers (Clients)**: Overview of available client-side rendering libraries [mkdocs.yaml:71]().
*   **Agents (Server-side)**: Overview of agent-side SDKs and tools [mkdocs.yaml:72]().

### Ecosystem
Information about A2UI's broader context:
*   **A2UI in the World**: Real-world deployments and use cases [mkdocs.yaml:91]().
*   **Community Renderers**: Third-party renderer implementations [mkdocs.yaml:92]().
*   **Community**: How to get involved [mkdocs.yaml:93]().

**Sources:**
- [mkdocs.yaml:35-94]()
- [docs/public/ecosystem/renderers.md:1-23]()
- [docs/public/guides/a2ui_over_mcp.md:1-153]()
- [docs/public/reference/renderers.md:1-85]()
- [docs/public/guides/client-setup.md:1-167]()
- [docs/public/guides/authoring-universal-components.md:1-198]()
- [docs/public/ecosystem/a2ui-in-the-world.md:1-128]()

---

# Page: Concept & Guide Content

# Concept & Guide Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/extensions.json](.vscode/extensions.json)
- [blueprints/codebases/dart/a2ui_flutter/codebase.blueprint.md](blueprints/codebases/dart/a2ui_flutter/codebase.blueprint.md)
- [dart/a2ui_flutter/lib/basic_catalog.dart](dart/a2ui_flutter/lib/basic_catalog.dart)
- [dart/a2ui_flutter/lib/src/catalog/basic/basic_catalog.dart](dart/a2ui_flutter/lib/src/catalog/basic/basic_catalog.dart)
- [dart/a2ui_flutter/lib/src/catalog/basic/markdown.dart](dart/a2ui_flutter/lib/src/catalog/basic/markdown.dart)
- [docs/public/concepts/catalogs.md](docs/public/concepts/catalogs.md)
- [docs/public/concepts/components.md](docs/public/concepts/components.md)
- [docs/public/concepts/glossary.md](docs/public/concepts/glossary.md)
- [docs/public/ecosystem/a2ui-in-the-world.md](docs/public/ecosystem/a2ui-in-the-world.md)
- [docs/public/ecosystem/renderers.md](docs/public/ecosystem/renderers.md)
- [docs/public/guides/a2ui-in-mcp-apps.md](docs/public/guides/a2ui-in-mcp-apps.md)
- [docs/public/guides/a2ui_over_mcp.md](docs/public/guides/a2ui_over_mcp.md)
- [docs/public/guides/client-setup.md](docs/public/guides/client-setup.md)
- [docs/public/guides/renderer-development.md](docs/public/guides/renderer-development.md)
- [docs/public/introduction/what-is-a2ui.md](docs/public/introduction/what-is-a2ui.md)
- [docs/public/quickstart.md](docs/public/quickstart.md)
- [docs/public/reference/agents.md](docs/public/reference/agents.md)
- [docs/public/reference/messages.md](docs/public/reference/messages.md)
- [samples/community/mcp/a2ui-over-mcp-recipe/README.md](samples/community/mcp/a2ui-over-mcp-recipe/README.md)
- [samples/community/mcp/a2ui-over-mcp-recipe/recipe_a2ui.json](samples/community/mcp/a2ui-over-mcp-recipe/recipe_a2ui.json)
- [samples/community/mcp/a2ui-over-mcp-recipe/recipe_form.json](samples/community/mcp/a2ui-over-mcp-recipe/recipe_form.json)
- [samples/community/mcp/a2ui-over-mcp-recipe/server.py](samples/community/mcp/a2ui-over-mcp-recipe/server.py)

</details>



This page provides a comprehensive map of the core concepts and practical guides within the A2UI documentation. It aims to clarify the fundamental building blocks of the A2UI ecosystem and offer detailed instructions for various development tasks, from client setup to authoring universal components and integrating with the Model Context Protocol (MCP).

## Concepts

The A2UI framework is built upon several key concepts that define how agents and renderers interact to create dynamic user interfaces.

### Catalogs

A **Catalog** is a fundamental concept in A2UI, serving as the contract between an agent and a renderer. It itemizes the UI capabilities available to the agent, including:
*   A list of components the agent can use to generate UI
*   A list of functions that can be called by either the renderer or the agent
*   Styles and themes

Catalogs can range from less specific, containing basic UI primitives like buttons and labels, to more specific, including domain-specific components such as `HotelCheckout` or `FlightSelector` [docs/public/concepts/glossary.md:71-87]().

The A2UI team maintains a **Basic Catalog** for quick starts [docs/public/concepts/glossary.md:89-90](), which can be found at [specification/v0_9_1/catalogs/basic/catalog.json]().

#### Catalog Transformers

A **Catalog Transformer** is a rule set that filters, adapts, or mutates a catalog before it's used to generate system prompt instructions or compile payload validation schemas [docs/public/concepts/glossary.md:95-98](). This is crucial for:
*   **Context window optimization**: Pruning components and functions to reduce token usage and latency [docs/public/concepts/glossary.md:101-103]().
*   **Capability guardrails**: Restricting interactive features based on workflow or security roles [docs/public/concepts/glossary.md:104-105]().
*   **Model signature reduction**: Producing compact prompt instructions for smaller models [docs/public/concepts/glossary.md:106]().

Examples include `ComponentPruningTransformer` and `FunctionPruningTransformer` [docs/public/concepts/glossary.md:109-111]().

#### Capabilities Object

The **Capabilities Object** represents the set of catalogs available for use. It's how an agent or renderer advertises its supported features, ensuring both sides understand what can be sent and received [docs/public/concepts/glossary.md:113-115](). This object is exchanged via transport metadata or an initialization payload, not as an A2UI message itself [docs/public/concepts/glossary.md:117-118]().

Sources:
*   [docs/public/concepts/glossary.md:71-118]()
*   [specification/v0_9_1/catalogs/basic/catalog.json]()

### Components

A **GenUI component** is a UI component that the agent is allowed to use, such as a date picker, carousel, button, or hotel selector [docs/public/concepts/glossary.md:67-69](). These components are defined within catalogs.

#### Authoring Custom Components

Authoring a new component involves four main steps:
1.  **Define the Catalog Schema**: Specify the component's properties and types using JSON Schema. This schema acts as a contract between the client and the agent [docs/public/guides/authoring-components.md:20-25]().
2.  **Implement the Component (Client)**: Implement the UI using your chosen framework (e.g., Angular, React, Lit) [docs/public/guides/authoring-components.md:26]().
3.  **Register with the Renderer (Client)**: Add the component to your client-side catalog, mapping its name to the implementation class [docs/public/guides/authoring-components.md:27]().
4.  **Invoke from the Agent**: Instruct the agent to use the component via `send_a2ui_json_to_client` [docs/public/guides/authoring-components.md:28]().

For example, the `rizzcharts` sample defines a `Chart` component with properties like `type`, `title`, and `chartData` in its catalog schema [docs/public/guides/authoring-components.md:27-106](). Client-side implementation for Angular extends `CatalogComponent` and accesses properties reactively via the `props()` signal [docs/public/guides/authoring-components.md:111-184]().

Sources:
*   [docs/public/concepts/glossary.md:67-69]()
*   [docs/public/guides/authoring-components.md:20-184]()
*   [samples/community/agent/adk/rizzcharts/catalog_schemas/0.9/rizzcharts_catalog_definition.json]()

### Actions

User interactions with A2UI components, such as clicking buttons or submitting forms, are handled as **actions**. When an action occurs:
1.  The client captures the action event from the component [docs/public/guides/client-setup.md:161]().
2.  Any necessary data context for the action is resolved [docs/public/guides/client-setup.md:162]().
3.  The action is sent to the agent [docs/public/guides/client-setup.md:163]().
4.  The client processes the agent's response messages [docs/public/guides/client-setup.md:164]().

Sources:
*   [docs/public/guides/client-setup.md:161-167]()

### Transports

Transports are responsible for delivering A2UI messages between the agent and the client. Common transport options include:
*   **Server-Sent Events (SSE)**: For one-way streaming from server to client [docs/public/guides/client-setup.md:151]().
*   **WebSockets**: For bidirectional real-time communication [docs/public/guides/client-setup.md:152]().
*   **A2A Protocol**: A standardized agent-to-agent communication protocol with A2UI support [docs/public/guides/client-setup.md:153]().

An example of using the A2A protocol client can be found in [samples/client/lit/shell/client.ts]().

Sources:
*   [docs/public/guides/client-setup.md:151-158]()
*   [samples/client/lit/shell/client.ts]()

### Glossary

The A2UI documentation includes a comprehensive glossary of terms, categorized into:
*   **A2UI protocol terms**: Describing the interaction between the renderer and the agent.
*   **A2UI agent terms**: Covering agent architecture and the Agent SDK.
*   **Generative UI terms**: General concepts related to generative UI [docs/public/concepts/glossary.md:49-54]().

Key terms include:
*   **A2UI protocol**: The conversation between an agent and a renderer, where the renderer sends UI capabilities and instructions, and the agent sends UI, functions, and updates data based on user input [docs/public/concepts/glossary.md:3-12]().
*   **Agent**: An entity that sends requests to a model (LLM, another agent, or deterministic engine) to produce responses for the renderer [docs/public/concepts/glossary.md:14-19]().
*   **Renderer**: Interprets the A2UI protocol and renders the UI, similar to a browser for HTML [docs/public/ecosystem/renderers.md:1-23]().
*   **Surface**: An area of UI built by the A2UI agent and managed by the A2UI renderer, consisting of components. Surfaces cannot nest [docs/public/concepts/glossary.md:123-125]().
*   **A2UI message**: A message exchanged between the agent and the renderer, which can be finished (fully delivered) or unfinished (partially delivered) [docs/public/concepts/glossary.md:128-131]().
*   **Data model**: An observable, hierarchical, JSON-like object shared and updatable by both the renderer and the agent. Components can bind to its nodes for automatic updates [docs/public/concepts/glossary.md:140-143]().
*   **Data reference**: A reference within a component definition to a data element, resolved by a path in the data model or by value [docs/public/concepts/glossary.md:150-151]().
*   **Function**: A named, catalog-defined operation with a declared argument signature and return type, executing logic without raw executable code [docs/public/concepts/glossary.md:155-158]().

#### Agent-Renderer Interaction Flow

The interaction between the renderer, agent, and model follows a sequence:
1.  The Renderer sends its Catalog and instructions to the Agent [docs/public/concepts/glossary.md:29]().
2.  The Agent enters an agentic loop [docs/public/concepts/glossary.md:31]():
    *   Receives user input from the Renderer [docs/public/concepts/glossary.md:32]().
    *   Sends context + user input to the Model [docs/public/concepts/glossary.md:33]().
    *   Receives a response from the Model [docs/public/concepts/glossary.md:34]().
    *   Parses the response [docs/public/concepts/glossary.md:35]().
    *   Sends Data + UI Updates and Function calls to the Renderer [docs/public/concepts/glossary.md:36]().

```mermaid
sequenceDiagram
    participant Renderer
    participant Agent
    participant Model

    Renderer->>Agent: "Catalog & instructions"

    loop "Agentic flow"
        Renderer->>Agent: "User input"
        Agent->>Model: "Context + User input"
        Model->>Agent: "Response"
        Agent->>Agent: "Parse response"
        Agent->>Renderer: "Data + UI Updates. Function calls."
    end
```
Title: Agent-Renderer-Model Interaction
Sources:
*   [docs/public/concepts/glossary.md:23-37]()

Sources:
*   [docs/public/concepts/glossary.md:3-158]()
*   [docs/public/ecosystem/renderers.md:1-23]()

## Guides

The A2UI documentation provides several guides to help developers implement and extend the framework.

### Client Setup

Setting up an A2UI client involves integrating a renderer for your chosen platform. A2UI provides maintained renderers for:
*   **Web**: React, Lit (Web Components), Angular [docs/public/guides/client-setup.md:9-11]()
*   **Mobile/Desktop/Web**: Flutter (GenUI SDK) [docs/public/guides/client-setup.md:12]()
*   **Mobile**: Jetpack Compose (planned) [docs/public/guides/client-setup.md:13]()

All web renderers share a common foundation, `@a2ui/web_core`, which provides message processing, state management, and data binding logic [docs/public/guides/client-setup.md:27-30]().

#### Web Components (Lit) Setup

To use the Lit renderer:
1.  Install `@a2ui/lit` and `@a2ui/web_core` via npm [docs/public/guides/client-setup.md:37-38]().
2.  The Lit renderer uses a `Message Processor`, an `<a2ui-surface>` component for rendering, and Lit Signals for reactive state management [docs/public/guides/client-setup.md:42-45]().
A working example is available in the [Lit shell sample](../../../samples/client/lit/shell) [docs/public/guides/client-setup.md:47]().

#### Angular Setup

To use the Angular renderer:
1.  Install `@a2ui/angular` and `@a2ui/web_core` via npm [docs/public/guides/client-setup.md:50-51]().
2.  The Angular renderer provides `A2uiRendererService`, `a2ui-v09-component-host` for dynamic rendering, and `A2UI_RENDERER_CONFIG` for configuration [docs/public/guides/client-setup.md:55-58]().
3.  Configure your application providers using `provideA2Ui`, passing catalogs and an action handler [docs/public/guides/client-setup.md:63-78]().
    *   Action handlers can inject dependencies using Angular's `inject()` function [docs/public/guides/client-setup.md:83-101]().
Working examples are in the [Angular samples](../../../samples/client/angular) [docs/public/guides/client-setup.md:103]().

#### React Setup

To use the React renderer:
1.  Install `@a2ui/react` and `@a2ui/web_core` via npm [docs/public/guides/client-setup.md:119-120]().
2.  The React renderer provides a `MessageProcessor` class, an `<A2UISurface>` component, and the `useA2UI()` hook [docs/public/guides/client-setup.md:124-127]().
A working example is in the [React shell](../../../samples/client/react/shell) [docs/public/guides/client-setup.md:129]().

#### Flutter (GenUI SDK) Setup

To use the Flutter renderer:
1.  Add `flutter_genui` to your project [docs/public/guides/client-setup.md:133-134]().
2.  Flutter uses the GenUI SDK which provides native A2UI rendering [docs/public/guides/client-setup.md:137]().
Documentation and code are available on the [GenUI SDK](https://docs.flutter.dev/ai/genui) and [GitHub](https://github.com/flutter/genui) [docs/public/guides/client-setup.md:139]().

Sources:
*   [docs/public/guides/client-setup.md:9-13]()
*   [docs/public/guides/client-setup.md:27-103]()
*   [docs/public/guides/client-setup.md:119-129]()
*   [docs/public/guides/client-setup.md:133-139]()
*   [samples/client/lit/shell]()
*   [samples/client/angular]()
*   [samples/client/react/shell]()

### Renderer Development

Developing a custom renderer involves meeting several key requirements:
*   Parsing A2UI JSON messages, specifically the adjacency list format.
*   Mapping A2UI components to native widgets.
*   Handling data binding and lifecycle events.
*   Processing a sequence of incremental A2UI messages to build and update the UI.
*   Supporting server-initiated updates and user actions [docs/public/guides/renderer-development.md:1-10]().

The [Renderer Development Guide](../guides/renderer-development.md) provides detailed information on implementing a renderer [docs/public/guides/renderer-development.md:1-10]().

Sources:
*   [docs/public/guides/renderer-development.md:1-10]()

### Agent Development

Agent development focuses on generating, validating, and streaming A2UI payloads. The A2UI team provides Agent SDKs for various languages, including Python, Dart, and TypeScript.

#### Python ADK Extension

The `a2ui-adk` package connects the A2UI agent SDK to the Agent Development Kit (ADK) [python/a2ui_adk/README.md:3-4](). It provides:
*   `SendA2uiToClientToolset`: An ADK toolset that allows an agent to send A2UI to the client via a tool call. It describes active catalogs to the model and validates payloads against them [python/a2ui_adk/README.md:23-28]().
    *   It accepts `A2uiEnabledProvider`, `A2uiCatalogsProvider`, and `A2uiExamplesProvider` for dynamic configuration [python/a2ui_adk/src/a2ui/adk/send_a2ui_to_client_toolset.py:110-119]().
*   `GenAIFileResolver`: A `FileResolver` that returns `google.genai.types.Part` objects [python/a2ui_adk/README.md:30-32]().

With the `a2a` extra (`pip install "a2ui-adk[a2a]"`), it also provides:
*   `A2uiPartConverter` and `A2uiEventConverter`: Convert ADK events and GenAI parts into A2A parts with A2UI data, used with ADK's `A2aAgentExecutor` [python/a2ui_adk/README.md:36-39]().
    *   `A2uiEventConverter` automatically injects the A2UI catalogs into part conversion, reading them from the `system:a2ui_catalogs` session-state key by default [python/a2ui_adk/src/a2ui/adk/a2a/event_converter.py:55-59]().
*   `A2uiSubagentMap` and `SurfaceIdAlreadyExistsError`: Track subagent ownership of surfaces in an orchestrator using A2A [python/a2ui_adk/README.md:40-42]().

```mermaid
graph TD
    subgraph "Agent Development Kit (ADK)"
        ADK_Agent[("ADK Agent")]
        SendA2uiToolset[("SendA2uiToClientToolset")]
        GenAIFileResolver[("GenAIFileResolver")]
    end

    subgraph "A2A Extension (a2ui-adk[a2a])"
        A2uiEventConverter[("A2uiEventConverter")]
        A2uiPartConverter[("A2uiPartConverter")]
        A2uiSubagentMap[("A2uiSubagentMap")]
    end

    ADK_Agent --> SendA2uiToolset
    ADK_Agent --> GenAIFileResolver
    ADK_Agent -- "Uses A2A" --> A2uiEventConverter
    A2uiEventConverter --> A2uiPartConverter
    ADK_Agent -- "Orchestrates" --> A2uiSubagentMap

    SendA2uiToolset -- "Sends A2UI JSON" --> ClientRenderer[("Client Renderer")]
    A2uiEventConverter -- "Converts to A2A Events" --> A2A_Executor[("A2aAgentExecutor")]
    A2A_Executor -- "Sends A2A Events" --> ClientRenderer
```
Title: Python ADK Extension Components
Sources:
*   [python/a2ui_adk/README.md:3-42]()
*   [python/a2ui_adk/src/a2ui/adk/send_a2ui_to_client_toolset.py:110-119]()
*   [python/a2ui_adk/src/a2ui/adk/a2a/event_converter.py:55-59]()

Sources:
*   [python/a2ui_adk/README.md:3-42]()
*   [python/a2ui_adk/src/a2ui/adk/send_a2ui_to_client_toolset.py:110-119]()
*   [python/a2ui_adk/src/a2ui/adk/a2a/event_converter.py:55-59]()

### Authoring Universal Components

For authoring components that work across multiple frameworks (Lit, React, Angular), the documentation recommends learning how to write a single W3C Custom Element [docs/public/guides/authoring-components.md:3-5](). This approach leverages web standards to create components that are inherently compatible with various web-based renderers.

Sources:
*   [docs/public/guides/authoring-components.md:3-5]()

### A2UI over MCP

The guide "A2UI over Model Context Protocol (MCP)" demonstrates how to serve rich, interactive A2UI interfaces from an MCP server using Tools and Embedded Resources [docs/public/guides/a2ui_over_mcp.md:3-4](). This decouples presentation from data.

#### Decoupled Architecture

A2UI over MCP separates UI into two layers:
1.  **Static Presentation Templates via MCP Resources (`resources/read`)**: Layouts with component trees (`createSurface`, `updateComponents`) and data bindings are served as MCP resources (e.g., `a2ui://recipe-form`) with `application/a2ui+json` MIME type. These templates contain no hardcoded data, allowing clients to fetch and cache them [docs/public/guides/a2ui_over_mcp.md:82-87]().
2.  **Dynamic Data Updates via MCP Tools (`tools/call`)**: When a tool executes, the server returns only dynamic values as an A2UI `updateDataModel` message [docs/public/guides/a2ui_over_mcp.md:88-89]().
3.  **Tool UI Metadata (`_meta.ui`)**: Tools link to their presentation templates using a `_meta.ui` object containing `resourceUri` and `mimeType` [docs/public/guides/a2ui_over_mcp.md:90-97]().
4.  **Client-Side Resolution & Hydration**: The client inspects `_meta.ui.resourceUri`, fetches the template if not cached, initializes the surface, and applies the `updateDataModel` from the tool response [docs/public/guides/a2ui_over_mcp.md:98-101]().

Both static templates and dynamic tool payloads use the `application/a2ui+json` MIME type [docs/public/guides/a2ui_over_mcp.md:103-104]().

#### Delivery Flow

```mermaid
sequenceDiagram
    participant Client
    participant MCPServer as "MCP Server"

    Client->>MCPServer: "1. Tool Invocation (tools/call: get_recipe_a2ui)"
    MCPServer-->>MCPServer: "Compute dynamic values"
    MCPServer->>Client: "CallToolResult (updateDataModel) + _meta.ui: { resourceUri: 'a2ui://recipe-card' }"

    alt "2. Template Resolution (Cached After First Fetch)"
        Client->>MCPServer: "If 'a2ui://recipe-card' not in cache: resources/read ('a2ui://recipe-card')"
        MCPServer->>Client: "Template (createSurface, updateComponents)"
    end

    Client->>Client: "3. Surface Hydration (applies updateDataModel)"
    Client-->>Client: "A2UI Renderer updates display"
```
Title: A2UI over MCP Delivery Flow
Sources:
*   [docs/public/guides/a2ui_over_mcp.md:109-125]()

A quick start example is provided in `samples/community/mcp/a2ui-over-mcp-recipe` [docs/public/guides/a2ui_over_mcp.md:25-26]().

Sources:
*   [docs/public/guides/a2ui_over_mcp.md:3-125]()
*   [samples/community/mcp/a2ui-over-mcp-recipe]()

---

# Page: Agent Skills & Automation Docs

# Agent Skills & Automation Docs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/a2ui-audit/SKILL.md](.agents/skills/a2ui-audit/SKILL.md)
- [.agents/skills/a2ui-audit/scripts/create_compliance_report.py](.agents/skills/a2ui-audit/scripts/create_compliance_report.py)
- [.agents/skills/a2ui-audit/scripts/test_create_compliance_report.py](.agents/skills/a2ui-audit/scripts/test_create_compliance_report.py)
- [.agents/skills/a2ui-doc-sync-check/SKILL.md](.agents/skills/a2ui-doc-sync-check/SKILL.md)
- [.agents/skills/a2ui-issue-triage/README.md](.agents/skills/a2ui-issue-triage/README.md)
- [.agents/skills/a2ui-issue-triage/SKILL.md](.agents/skills/a2ui-issue-triage/SKILL.md)
- [.agents/skills/a2ui-issue-triage/assets/triage_dashboard.html](.agents/skills/a2ui-issue-triage/assets/triage_dashboard.html)
- [.agents/skills/a2ui-issue-triage/references/triage_criteria.md](.agents/skills/a2ui-issue-triage/references/triage_criteria.md)
- [.agents/skills/a2ui-issue-triage/scripts/apply_triage.py](.agents/skills/a2ui-issue-triage/scripts/apply_triage.py)
- [.agents/skills/a2ui-issue-triage/scripts/fetch_issues.py](.agents/skills/a2ui-issue-triage/scripts/fetch_issues.py)
- [.agents/skills/a2ui-issue-triage/scripts/launch_dashboard.py](.agents/skills/a2ui-issue-triage/scripts/launch_dashboard.py)
- [.agents/skills/a2ui-issue-triage/scripts/suggest_triage.py](.agents/skills/a2ui-issue-triage/scripts/suggest_triage.py)
- [.agents/skills/a2ui-issue-triage/scripts/test_apply_triage.py](.agents/skills/a2ui-issue-triage/scripts/test_apply_triage.py)
- [.agents/skills/a2ui-issue-triage/scripts/test_fetch_issues.py](.agents/skills/a2ui-issue-triage/scripts/test_fetch_issues.py)
- [.agents/skills/a2ui-issue-triage/scripts/test_launch_dashboard.py](.agents/skills/a2ui-issue-triage/scripts/test_launch_dashboard.py)
- [.agents/skills/a2ui-issue-triage/scripts/test_suggest_triage.py](.agents/skills/a2ui-issue-triage/scripts/test_suggest_triage.py)
- [.agents/skills/a2ui-remediate-problem/SKILL.md](.agents/skills/a2ui-remediate-problem/SKILL.md)
- [.agents/skills/a2ui-remediate-problem/references/pr-description-template.md](.agents/skills/a2ui-remediate-problem/references/pr-description-template.md)
- [.agents/skills/a2ui-remediate-problem/scripts/extract_recommendation.py](.agents/skills/a2ui-remediate-problem/scripts/extract_recommendation.py)
- [.agents/skills/a2ui-remediate-problem/scripts/test_extract_recommendation.py](.agents/skills/a2ui-remediate-problem/scripts/test_extract_recommendation.py)
- [.agents/skills/coding-principles/SKILL.md](.agents/skills/coding-principles/SKILL.md)
- [.agents/skills/coding-principles/subskills/dart/INDEX.md](.agents/skills/coding-principles/subskills/dart/INDEX.md)
- [.agents/skills/coding-principles/subskills/dart/versioning-and-releases.md](.agents/skills/coding-principles/subskills/dart/versioning-and-releases.md)
- [.agents/skills/coding-principles/subskills/public-api-and-cross-framework-design.md](.agents/skills/coding-principles/subskills/public-api-and-cross-framework-design.md)
- [.agents/skills/coding-principles/subskills/python/INDEX.md](.agents/skills/coding-principles/subskills/python/INDEX.md)
- [.agents/skills/coding-principles/subskills/python/architecture-and-facades.md](.agents/skills/coding-principles/subskills/python/architecture-and-facades.md)
- [.agents/skills/coding-principles/subskills/python/coding-standards-and-verification.md](.agents/skills/coding-principles/subskills/python/coding-standards-and-verification.md)
- [.agents/skills/coding-principles/subskills/swift/INDEX.md](.agents/skills/coding-principles/subskills/swift/INDEX.md)
- [.agents/skills/natural-writing/SKILL.md](.agents/skills/natural-writing/SKILL.md)
- [.agents/skills/update-changelog/SKILL.md](.agents/skills/update-changelog/SKILL.md)
- [.gemini/GEMINI.md](.gemini/GEMINI.md)
- [.github/scripts/run_weekly_audit.py](.github/scripts/run_weekly_audit.py)
- [.github/scripts/tests/test_run_weekly_audit.py](.github/scripts/tests/test_run_weekly_audit.py)
- [AGENTS.md](AGENTS.md)
- [blueprints/skills/a2ui-implement-feature-from-blueprint/SKILL.md](blueprints/skills/a2ui-implement-feature-from-blueprint/SKILL.md)
- [scripts/fix_format.sh](scripts/fix_format.sh)

</details>



This page details the agent skills and automation configurations within the A2UI project, focusing on the `.agents/skills` catalog and the `.gemini` configuration. It covers how these skills are structured, their purpose, and how they are invoked for tasks such as auditing, documentation synchronization checks, issue triage, Pydantic model generation, and per-language development.

## Gemini Configuration

The `.gemini` directory contains configuration files for the Gemini AI agent. The primary configuration file, `GEMINI.md`, references the main `AGENTS.md` file, indicating that the Gemini agent's behavior and capabilities are defined by the instructions and skills outlined in `AGENTS.md`. This setup allows for a centralized definition of agent behavior that can be leveraged by different AI platforms.

Sources:
- [.gemini/GEMINI.md:1-1]()

## Agent Skills Catalog

The `.agents/skills` directory houses a collection of specialized skills designed to automate various development and maintenance tasks within the A2UI project. Each skill is defined by a `SKILL.md` file, which outlines its purpose, instructions, and any associated scripts or resources.

### A2UI Audit Skill (`a2ui-audit`)

The `a2ui-audit` skill is a coordination skill responsible for orchestrating various compliance, documentation, and test quality audits. Its primary function is to generate a comprehensive report and create a GitHub issue with the findings. This skill is read-only and does not attempt to fix issues directly.

The audit process involves several sub-skills:
1.  **Codebase Blueprint Compliance**: Executes `python3 blueprints/skills/a2ui-blueprint-compliance/scripts/check_compliance.py` to audit all 8 production codebases against their defined blueprints. It then runs the `a2ui-blueprint-compliance` sub-skill to check for missing features or blueprint drift. The results are compiled into a Markdown report.
2.  **Code vs. Documentation Synchronization**: Invokes the `a2ui-doc-sync-check` sub-skill to identify discrepancies between code implementations, user documentation (`docs/`, `specification/`), codebase READMEs, and inline docstrings.
3.  **Test Quality & Assertion Strength**: Utilizes the `a2ui-test-quality-check` sub-skill to assess the quality of test suites, looking for weak assertions and gaps in behavioral verification.

After collecting reports from these sub-skills, `a2ui-audit` summarizes the findings, adds recommendations, and publishes the combined report as a GitHub issue using `create_compliance_report.py`. The recommendations include actionable items with automated remediation prompts.

#### `create_compliance_report.py`

This Python script is responsible for publishing the audit report as a GitHub issue. It takes the Markdown report path and an optional repository name as arguments. It uses the `gh` CLI tool to create the issue, setting the title to "Weekly A2UI Compliance Report (YYYY-MM-DD)" and applying labels like `status: needs review` and `component: specification`.

A key feature of this script is the `inject_recommendation_prompts` function [create_compliance_report.py:34-111](), which modifies the report content to embed copyable agent prompt blocks under each recommendation. These prompts instruct an agent to use the `a2ui-remediate-problem` skill to address specific recommendations, referencing the newly created issue URL.

**Diagram: A2UI Audit Skill Workflow**
```mermaid
graph TD
    A[Start a2ui-audit Skill] --> B{Audit Codebase Blueprint Compliance};
    B --> B1[Execute check_compliance.py];
    B1 --> B2[Run a2ui-blueprint-compliance sub-skill];
    B2 --> C{Audit Code & Documentation Sync};
    C --> C1[Run a2ui-doc-sync-check sub-skill];
    C1 --> D{Audit Test Quality & Assertions};
    D --> D1[Run a2ui-test-quality-check sub-skill];
    D1 --> E[Compile Reports into compliance_report.md];
    E --> F[Summarize & Add Recommendations];
    F --> G[Inject Remediation Prompts];
    G --> H[Publish Report as GitHub Issue];
    H --> H1[Execute create_compliance_report.py];
    H1 --> I[Clean up temporary files];
    I --> J[End a2ui-audit Skill];

    subgraph Sub-skills
        B2 -- "Blueprint Compliance" --> B_SUB[blueprints/skills/a2ui-blueprint-compliance/SKILL.md];
        C1 -- "Doc Sync Check" --> C_SUB[.agents/skills/a2ui-doc-sync-check/SKILL.md];
        D1 -- "Test Quality Check" --> D_SUB[.agents/skills/a2ui-test-quality-check/SKILL.md];
    end

    subgraph Publishing
        H1 -- "Uses gh CLI" --> GH[GitHub API];
        G -- "Uses inject_recommendation_prompts" --> H1;
    end
```
Sources:
- [.agents/skills/a2ui-audit/SKILL.md:1-118]()
- [.agents/skills/a2ui-audit/scripts/create_compliance_report.py:1-214]()
- [.agents/skills/a2ui-audit/scripts/test_create_compliance_report.py:1-280]()

### A2UI Documentation Synchronization Check Skill (`a2ui-doc-sync-check`)

The `a2ui-doc-sync-check` skill is dedicated to auditing the synchronization between codebase implementations and their documentation. It ensures consistency across various documentation artifacts.

Its instructions involve:
1.  **Locating Documentation**: Identifying user guides, tutorials, and specifications in `docs/` and `specification/`, as well as `README.md` files in codebase directories.
2.  **Auditing Readme Commands**: Parsing `README.md` files for setup, dependencies, build/test commands, and directory layouts, then cross-referencing these with project files (e.g., `package.json`, `pyproject.toml`). Discrepancies are flagged.
3.  **Auditing Code-vs-Docs Public API**: Comparing public API entry points (classes, interfaces, methods) against descriptions in `docs/`. It checks for renamed classes, changed signatures, removed options, and undocumented settings. It also verifies consistency with the project's [glossary](../../../docs/public/concepts/glossary.md).
4.  **Auditing Inline Comments and Docstrings**: Checking for mismatches between code parameters, types, return behaviors, or exceptions and their corresponding docstrings/comments.
5.  **Links and Duplicates**: Ensuring all references have links, glossary terms are linked on first occurrence, and content duplication is avoided.
6.  **Conciseness and Clarity**: Verifying that documentation and comments adhere to the `natural-writing` skill's rules.

The skill generates a Markdown report summarizing findings, including tables of audited directories, documentation drift, Readme errors, and docstring mismatches.

Sources:
- [.agents/skills/a2ui-doc-sync-check/SKILL.md:1-48]()

### A2UI Issue Triage Skill (`a2ui-issue-triage`)

The `a2ui-issue-triage` skill automates the process of triaging GitHub issues. It assists on-call engineers by fetching untriaged issues, suggesting priorities, assignees, and responses, and providing a local review dashboard before applying decisions to GitHub.

The workflow consists of four main steps:

1.  **Fetch Untriaged Issues**:
    -   Uses `fetch_issues.py` to retrieve open issues without a priority label from the `a2ui-project/a2ui` repository.
    -   The script uses the `gh` CLI to interact with GitHub, fetching issue details and comments.
    -   It also attempts to map GitHub logins to real names using `git log` history to suggest assignees.
    -   The fetched issues are saved to a JSON file (e.g., `raw_issues.json`).
    Sources: [.agents/skills/a2ui-issue-triage/scripts/fetch_issues.py:1-231](), [.agents/skills/a2ui-issue-triage/scripts/test_fetch_issues.py]()

2.  **Analyze and Suggest Triage**:
    -   Reads `triage_criteria.md` and `templates.md` for guidelines.
    -   For each issue, it determines:
        -   **Priority**: `P0` to `P4` or `None`. `P0` and `P1` require assignees.
        -   **Assignee**: Recommended owner based on the affected component or area, potentially using `git log` history.
        -   **Action**: `investigate`, `assign_and_fix`, `needs_info`, `backlog`, `close_duplicate`, `close_invalid`, or `close_resolved`.
        -   **Labels**: Applicable repository labels (e.g., `type: bug`, `component: lit renderer`).
        -   **Reply**: A polite, structured draft response using canonical templates.
    -   If an issue is a potential duplicate, it performs targeted GitHub searches.
    -   The skill orchestrates subagents in parallel to analyze issues and compile their recommendations into a structured JSON payload (`issues_to_triage.json`).
    Sources: [.agents/skills/a2ui-issue-triage/SKILL.md:29-48](), [.agents/skills/a2ui-issue-triage/references/triage_criteria.md:1-55]()

3.  **Launch Review Dashboard**:
    -   Starts a local HTTP server using `launch_dashboard.py` to present an interactive web dashboard (`triage_dashboard.html`) to the user.
    -   The dashboard allows the on-call engineer to review and refine the suggested triage decisions.
    -   It supports iterative batch triage and milestone management.
    -   The process blocks until the user approves or aborts the triage.
    Sources: [.agents/skills/a2ui-issue-triage/SKILL.md:51-64](), [.agents/skills/a2ui-issue-triage/scripts/launch_dashboard.py](), [.agents/skills/a2ui-issue-triage/scripts/test_launch_dashboard.py](), [.agents/skills/a2ui-issue-triage/assets/triage_dashboard.html:1-227]()

4.  **Apply Decisions to GitHub**:
    -   If the dashboard task exits successfully, `apply_triage.py` is executed to update GitHub issues with the finalized labels, assignees, and comments.
    -   The `apply_decisions` function [apply_triage.py:28-264]() handles updating labels (including priority and status labels like `status: first-line-handled` and `status: waiting-for-author-response`), assigning issues, posting comments (prepending "A2UI Triage:"), and updating milestones. It uses the `gh` CLI for all GitHub interactions.
    Sources: [.agents/skills/a2ui-issue-triage/SKILL.md:68-71](), [.agents/skills/a2ui-issue-triage/scripts/apply_triage.py:1-263](), [.agents/skills/a2ui-issue-triage/scripts/test_apply_triage.py:1-395]()

**Diagram: A2UI Issue Triage Workflow**
```mermaid
graph TD
    A[Start a2ui-issue-triage Skill] --> B{Fetch Untriaged Issues};
    B --> B1["Execute scripts/fetch_issues.py"];
    B1 -- "raw_issues.json" --> C{Analyze & Suggest Triage};
    C --> C1["Read references/triage_criteria.md & docs/contributing/triage/templates.md"];
    C1 --> C2["Orchestrate Subagents (invoke_subagent) for Analysis"];
    C2 -- "Structured JSON Recommendations" --> C3["Compile issues_to_triage.json"];
    C3 --> D{Launch Review Dashboard};
    D --> D1["Execute scripts/launch_dashboard.py"];
    D1 -- "assets/triage_dashboard.html" --> E[User Review & Approval];
    E -- "triage_decisions.json" --> F{Apply Decisions to GitHub};
    F --> F1["Execute scripts/apply_triage.py"];
    F1 --> G[End a2ui-issue-triage Skill];

    subgraph Python_Scripts
        B1_S[scripts/fetch_issues.py]
        C2_S[scripts/suggest_triage.py]
        D1_S[scripts/launch_dashboard.py]
        F1_S[scripts/apply_triage.py]
    end

    subgraph Resources
        C1_R1[references/triage_criteria.md]
        C1_R2[docs/contributing/triage/templates.md]
        D1_R1[assets/triage_dashboard.html]
    end

    B1 --> B1_S;
    C --> C1_R1;
    C --> C1_R2;
    C2 --> C2_S;
    D1 --> D1_S;
    D1 --> D1_R1;
    F1 --> F1_S;
```
Sources:
- [.agents/skills/a2ui-issue-triage/SKILL.md:1-80]()
- [.agents/skills/a2ui-issue-triage/references/triage_criteria.md:1-55]()
- [.agents/skills/a2ui-issue-triage/scripts/fetch_issues.py:1-231]()
- [.agents/skills/a2ui-issue-triage/scripts/test_fetch_issues.py]()
- [.agents/skills/a2ui-issue-triage/assets/triage_dashboard.html:1-227]()
- [.agents/skills/a2ui-issue-triage/scripts/apply_triage.py:28-263]()
- [.agents/skills/a2ui-issue-triage/scripts/test_apply_triage.py:1-395]()

### A2UI Remediate Problem Skill (`a2ui-remediate-problem`)

The `a2ui-remediate-problem` skill is designed to automate the remediation of issues identified by the `a2ui-audit` skill. It is invoked by the prompts injected into the audit report.

The skill's workflow involves:
1.  **Extracting Recommendation**: The `extract_recommendation.py` script is used to parse the audit issue and extract the specific recommendation text based on its number.
2.  **Implementing the Fix**: The agent then uses its capabilities to implement the described fix. This might involve modifying code, updating documentation, or adjusting configurations.
3.  **Creating a Draft PR**: After implementing the fix, the agent creates a draft Pull Request (PR) with the changes. The PR description is generated using a template (`pr-description-template.md`).

Sources:
- [.agents/skills/a2ui-remediate-problem/SKILL.md]()
- [.agents/skills/a2ui-remediate-problem/scripts/extract_recommendation.py]()
- [.agents/skills/a2ui-remediate-problem/scripts/test_extract_recommendation.py]()
- [.agents/skills/a2ui-remediate-problem/references/pr-description-template.md]()

### Blueprint Compliance Skill (`a2ui-blueprint-compliance`)

This skill, located at `blueprints/skills/a2ui-blueprint-compliance/SKILL.md`, is a sub-skill used by `a2ui-audit`. It focuses on auditing individual codebases for compliance with their defined blueprints. This involves checking for missing features or any "drift" from the blueprint specification.

Sources:
- [blueprints/skills/a2ui-blueprint-compliance/SKILL.md]()

### Per-Language Development Skills

The `.agents/skills` directory also contains skills tailored for specific language ecosystems, often nested under `coding-principles/subskills/`. These skills provide guidance and automation for tasks relevant to each language.

For example, the `natural-writing` skill [natural-writing/SKILL.md:1-137]() provides rules for creating clear and concise documentation, which is referenced by other skills like `a2ui-doc-sync-check` [a2ui-doc-sync-check/SKILL.md:39-42]() and `a2ui-issue-triage` [a2ui-issue-triage/SKILL.md:10-13]().

Other examples include:
-   **Python Development**: `coding-principles/subskills/python/INDEX.md` [coding-principles/subskills/python/INDEX.md]() serves as an entry point, with sub-skills like `architecture-and-facades.md` [coding-principles/subskills/python/architecture-and-facades.md]() and `coding-standards-and-verification.md` [coding-principles/subskills/python/coding-standards-and-verification.md]().
-   **Dart Development**: `coding-principles/subskills/dart/INDEX.md` [coding-principles/subskills/dart/INDEX.md]() and `versioning-and-releases.md` [coding-principles/subskills/dart/versioning-and-releases.md]() provide Dart-specific guidelines.
-   **Swift Development**: `coding-principles/subskills/swift/INDEX.md` [coding-principles/subskills/swift/INDEX.md]() for Swift-specific development.
-   **TypeScript/Web Development**: `coding-principles/subskills/typescript/INDEX.md` [coding-principles/subskills/typescript/INDEX.md]() for TypeScript and web-related development.

These skills often define specific formatting rules, such as those enforced by `scripts/fix_format.sh` [scripts/fix_format.sh:1-162](), which runs Prettier for Node/Web assets, Pyink for Python files, Dart format, swift-format, and ktfmt for Kotlin files.

The `update-changelog` skill [update-changelog/SKILL.md:1-100]() provides instructions and best practices for updating `CHANGELOG.md` files across A2UI packages, with progressive discoverability routing to language-specific guidelines for Dart, Python, and TypeScript/Web.

Sources:
- [.agents/skills/natural-writing/SKILL.md:1-137]()
- [.agents/skills/a2ui-doc-sync-check/SKILL.md:39-42]()
- [.agents/skills/a2ui-issue-triage/SKILL.md:10-13]()
- [.agents/skills/coding-principles/subskills/python/INDEX.md]()
- [.agents/skills/coding-principles/subskills/python/architecture-and-facades.md]()
- [.agents/skills/coding-principles/subskills/python/coding-standards-and-verification.md]()
- [.agents/skills/coding-principles/subskills/dart/INDEX.md]()
- [.agents/skills/coding-principles/subskills/dart/versioning-and-releases.md]()
- [.agents/skills/coding-principles/subskills/swift/INDEX.md]()
- [.agents/skills/coding-principles/subskills/typescript/INDEX.md]()
- [scripts/fix_format.sh:1-162]()
- [.agents/skills/update-changelog/SKILL.md:1-100]()

## Invocation of Agent Skills

Agent skills are invoked in various ways, primarily through automated processes and direct agent commands.

### Weekly Audit Automation

The `run_weekly_audit.py` script in `.github/scripts/` is responsible for triggering the `a2ui-audit` skill as part of a weekly CI/CD pipeline.

This script:
1.  Retrieves `GEMINI_API_KEY` and `GITHUB_TOKEN` from environment variables.
2.  Initializes a `genai.Client` using the API key.
3.  Constructs a prompt for the `antigravity-preview-05-2026` agent, instructing it to clone the `a2ui-project/a2ui` repository and execute the `a2ui-audit` skill.
4.  Creates an agent interaction with the specified prompt and environment, including a network allowlist for GitHub API access with authorization.
5.  Polls the interaction status until it completes, handling transient errors and timeouts.

This demonstrates how a GitHub Actions workflow can programmatically invoke an AI agent to execute a defined skill.

**Diagram: Weekly Audit Invocation**
```mermaid
graph TD
    A[GitHub Actions Workflow] --> B[run_weekly_audit.py];
    B --> C{Initialize genai.Client};
    C --> D{Construct Agent Prompt};
    D --> E[Create Agent Interaction];
    E -- "agent=antigravity-preview-05-2026" --> F[Gemini AI Agent];
    F -- "Executes .agents/skills/a2ui-audit/SKILL.md" --> G[A2UI Audit Skill];
    G --> H[Generate Audit Report];
    H --> I[Create GitHub Issue];
    E --> J{Poll Interaction Status};
    J -- "Status: completed" --> K[Audit Completed];
    J -- "Status: failed" --> L[Audit Failed];
```
Sources:
- [.github/scripts/run_weekly_audit.py:1-100]()
- [.github/scripts/tests/test_run_weekly_audit.py:1-224]()

### Remediation via GitHub Comments

The `a2ui-remediate-problem` skill is designed to be invoked directly from GitHub issue comments. As seen in the `create_compliance_report.py` script, remediation prompts are injected into the audit report, instructing users to comment `/fix <number>` on the issue. This mechanism allows for a human-in-the-loop approval process for automated fixes.

Sources:
- [.agents/skills/a2ui-audit/scripts/create_compliance_report.py:100-105]()

### Natural Language Invocation

The `SKILL.md` files themselves serve as instructions for AI agents. When an agent is tasked with a goal, it can interpret these markdown files to understand how to perform a specific task, including which scripts to run, what parameters to use, and what output to expect. This bridges the "Natural Language Space" of the skill description to the "Code Entity Space" of the underlying scripts and tools.

For example, the `a2ui-issue-triage` skill explicitly states: "Natively Orchestrate Subagents: Instead of running a Python script to spawn subagents... the parent agent should natively orchestrate the parallel evaluations... Call the `invoke_subagent` tool in parallel for those issues." [a2ui-issue-triage/SKILL.md:41-44]() This indicates that the agent itself is expected to understand and execute these orchestration steps based on the natural language instructions.

Sources:
- [.agents/skills/a2ui-issue-triage/SKILL.md:41-44]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/extensions.json](.vscode/extensions.json)
- [docs/public/concepts/components.md](docs/public/concepts/components.md)
- [docs/public/concepts/glossary.md](docs/public/concepts/glossary.md)
- [specification/v1_0/docs/a2ui_protocol.md](specification/v1_0/docs/a2ui_protocol.md)
- [specification/v1_0/docs/evolution_guide.md](specification/v1_0/docs/evolution_guide.md)
- [specification/v1_0/json/agent_to_renderer.json](specification/v1_0/json/agent_to_renderer.json)
- [specification/v1_0/json/catalog_definition.json](specification/v1_0/json/catalog_definition.json)
- [specification/v1_0/json/common_types.json](specification/v1_0/json/common_types.json)
- [specification/v1_0/json/renderer_to_agent.json](specification/v1_0/json/renderer_to_agent.json)
- [specification/v1_0/test/cases/button_checks.json](specification/v1_0/test/cases/button_checks.json)
- [specification/v1_0/test/cases/checkable_components.json](specification/v1_0/test/cases/checkable_components.json)
- [specification/v1_0/test/cases/composition_constraints.json](specification/v1_0/test/cases/composition_constraints.json)
- [specification/v1_0/test/cases/contact_form_example_test.json](specification/v1_0/test/cases/contact_form_example_test.json)
- [specification/v1_0/test/cases/dynamic_value_validation.json](specification/v1_0/test/cases/dynamic_value_validation.json)
- [specification/v1_0/test/cases/function_definitions.json](specification/v1_0/test/cases/function_definitions.json)
- [specification/v1_0/test/cases/icon_checks.json](specification/v1_0/test/cases/icon_checks.json)
- [specification/v1_0/test/cases/initial_state_validation.json](specification/v1_0/test/cases/initial_state_validation.json)
- [specification/v1_0/test/cases/renderer_messages.json](specification/v1_0/test/cases/renderer_messages.json)
- [specification/v1_0/test/run_tests.py](specification/v1_0/test/run_tests.py)
- [specification/v1_0/test/testing_catalog.json](specification/v1_0/test/testing_catalog.json)
- [typescript/core/web_core/CHANGELOG.md](typescript/core/web_core/CHANGELOG.md)
- [typescript/core/web_core/README.md](typescript/core/web_core/README.md)
- [typescript/core/web_core/package.json](typescript/core/web_core/package.json)
- [typescript/core/web_core/src/catalog/types.test.ts](typescript/core/web_core/src/catalog/types.test.ts)
- [typescript/core/web_core/src/catalog/types.ts](typescript/core/web_core/src/catalog/types.ts)
- [typescript/core/web_core/src/common/settle_deep.test.ts](typescript/core/web_core/src/common/settle_deep.test.ts)
- [typescript/core/web_core/src/common/settle_deep.ts](typescript/core/web_core/src/common/settle_deep.ts)
- [typescript/core/web_core/src/processing/message-processor.test.ts](typescript/core/web_core/src/processing/message-processor.test.ts)
- [typescript/core/web_core/src/processing/message-processor.ts](typescript/core/web_core/src/processing/message-processor.ts)
- [typescript/core/web_core/src/resolution/data-context.test.ts](typescript/core/web_core/src/resolution/data-context.test.ts)
- [typescript/core/web_core/src/resolution/data-context.ts](typescript/core/web_core/src/resolution/data-context.ts)
- [typescript/core/web_core/src/resolution/generic-binder.test.ts](typescript/core/web_core/src/resolution/generic-binder.test.ts)
- [typescript/core/web_core/src/resolution/generic-binder.ts](typescript/core/web_core/src/resolution/generic-binder.ts)
- [typescript/core/web_core/src/resolution/node-resolver.ts](typescript/core/web_core/src/resolution/node-resolver.ts)
- [typescript/core/web_core/src/rpc/rpc-handler.ts](typescript/core/web_core/src/rpc/rpc-handler.ts)
- [typescript/core/web_core/src/rpc/rpc.test.ts](typescript/core/web_core/src/rpc/rpc.test.ts)
- [typescript/core/web_core/src/state/component-graph-bound.test.ts](typescript/core/web_core/src/state/component-graph-bound.test.ts)
- [typescript/core/web_core/src/state/component-graph-bound.ts](typescript/core/web_core/src/state/component-graph-bound.ts)
- [typescript/core/web_core/src/state/validation-helpers.ts](typescript/core/web_core/src/state/validation-helpers.ts)
- [typescript/core/web_core/src/validation/payload-validator.ts](typescript/core/web_core/src/validation/payload-validator.ts)
- [typescript/core/web_core/tests/conformance/conformance_test.mjs](typescript/core/web_core/tests/conformance/conformance_test.mjs)
- [typescript/core/web_core/tests/timing/message_processor_scaling_test.mjs](typescript/core/web_core/tests/timing/message_processor_scaling_test.mjs)

</details>



This glossary defines the technical terms, architectural concepts, and domain-specific jargon used within the A2UI codebase. It is intended to help onboarding engineers navigate the protocol specifications and multi-framework implementations.

## Core Architectural Concepts

### Agent
The server-side entity (often an LLM-powered application) that generates A2UI JSON messages to drive a remote user interface.
*   **Role**: Maintains the application state and logic; sends `createSurface`, `updateComponents`, and `updateDataModel` messages [specification/v1_0/docs/a2ui_protocol.md:25-28]().
*   **Implementation**: Python SDK `a2ui` package provides tools like `A2uiSchemaManager` and `A2uiValidator` to assist agents.

### Renderer (Client)
The frontend implementation that consumes A2UI JSON and translates it into native UI components (e.g., Angular, React, Lit, or Flutter).
*   **Role**: Manages the `SurfaceModel`, performs data binding, and handles user interactions by sending `action` messages back to the Agent [specification/v1_0/docs/a2ui_protocol.md:66-67]().
*   **Core Logic**: Located in `@a2ui/web_core`, which provides framework-agnostic logic for web-based renderers [typescript/core/web_core/README.md]().

### Surface
A self-contained UI region managed by the A2UI protocol. Each surface has its own unique `surfaceId`, `DataModel`, and component tree.
*   **Lifecycle**: Created via `createSurface` and destroyed via `deleteSurface` [specification/v1_0/docs/a2ui_protocol.md:26-29]().
*   **Theme/Branding**: In v1.0, the `theme` property and `primaryColor` are removed to defer visual styling entirely to the target framework's native theme [specification/v1_0/docs/a2ui_protocol.md:39-40]().

### Catalog
A JSON Schema file that defines the vocabulary of components, functions, and themes available for a specific surface.
*   **Negotiation**: The Agent and Renderer must agree on a `catalogId` during surface creation [specification/v1_0/docs/evolution_guide.md:13-14]().
*   **Basic Catalog**: A standard set of general-purpose components (Button, Text, Row, etc.) provided by the A2UI project [typescript/core/web_core/src/catalogs/basic/v1/index.ts]() (for v1.0).
*   **Cross-Catalog References**: Catalogs can be mixed within a single UI surface, allowing UI trees to combine components and functions from multiple catalogs simultaneously [specification/v1_0/docs/evolution_guide.md:10-10]().

Sources: [specification/v1_0/docs/a2ui_protocol.md:25-29](), [specification/v1_0/docs/evolution_guide.md:10-14](), [specification/v1_0/docs/a2ui_protocol.md:39-40](), [specification/v1_0/docs/a2ui_protocol.md:66-67](), [typescript/core/web_core/README.md](), [typescript/core/web_core/src/catalogs/basic/v1/index.ts]()

## Protocol & Data Terms

### Adjacency List Model
The structural model used in A2UI where components are sent as a flat list. Relationships are defined by components referencing the `id` of their children, rather than through deep JSON nesting.
*   **Rationale**: Optimized for LLM streaming and incremental updates, allowing the model to generate UI parts progressively.
*   **Composition Constraints**: Catalogs can define `allowedParents` and `allowedChildren` on component definitions, using `"Surface"` as the canonical root component type, to enforce valid parent-child relationships without altering the wire format [specification/v1_0/docs/evolution_guide.md:33-35]().

### Data Binding
The mechanism that connects UI component properties to the `DataModel`.
*   **JSON Pointers**: A2UI uses JSON Pointers (RFC 6901) to reference data paths within the data model.
*   **DynamicValue**: A value that can be a literal, a data binding path (`@path`), or a function call (`@call`) [specification/v1_0/json/common_types.json:115-117]().
*   **Node Resolution**: The process by which `NodeResolver` turns a surface's flat component map into a live tree of resolved `ComponentNode`s, handling data binding and template expansion [typescript/core/web_core/src/resolution/node-resolver.ts]().

### DynamicValue
A value type in the A2UI protocol that can represent a literal (string, number, boolean, array, object), a data binding to the `DataModel` using `@path`, or the result of a function call using `@call` [specification/v1_0/json/common_types.json:115-153]().
*   **Resolution**: `DataContext.resolveDynamicValue` is responsible for evaluating `DynamicValue`s [typescript/core/web_core/src/resolution/data-context.ts]().

### Envelope
The top-level JSON object that wraps an A2UI message.
*   **Structure**: In v1.0, the protocol defines four main message types: `createSurface`, `updateComponents`, `updateDataModel`, and `deleteSurface` [specification/v1_0/docs/a2ui_protocol.md:25-29]().

### Inference Format
The specific structure and syntax used by an agent to generate A2UI payloads. This can include "Direct JSON" (raw A2UI JSON), "Express DSL", "Elemental markup", or "Atom" [kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/agent/InferenceFormat.kt:24-27]().
*   **Optimization**: The `iterative_format_optimizer` skill is used to improve the token efficiency and accuracy of these formats [eval/iterative_format_optimizer/skills/inference-format-optimizer/SKILL.md]().

### Node Resolution
The process of transforming the flat list of components and the data model into a hierarchical tree of `ComponentNode` objects that the renderer can use. This involves resolving `DynamicValue`s, expanding `ChildList` templates, and establishing parent-child relationships.
*   **Implementation**: Handled by the `NodeResolver` class [typescript/core/web_core/src/resolution/node-resolver.ts]().

### Prompt-First Philosophy
A design shift introduced in v0.9 where the protocol schema is optimized to be embedded directly into an LLM's system prompt to improve generation accuracy and allow for richer, more modular schemas.

Sources: [specification/v1_0/docs/evolution_guide.md:33-35](), [specification/v1_0/json/common_types.json:115-117](), [specification/v1_0/json/common_types.json:115-153](), [typescript/core/web_core/src/resolution/data-context.ts](), [specification/v1_0/docs/a2ui_protocol.md:25-29](), [kotlin/agent_sdk_legacy/src/main/kotlin/com/google/a2ui/agent/InferenceFormat.kt:24-27](), [eval/iterative_format_optimizer/skills/inference-format-optimizer/SKILL.md](), [typescript/core/web_core/src/resolution/node-resolver.ts]()

## Technical Entities & Code Pointers

### Message Mapping: Natural Language to Code
The following diagram bridges protocol concepts to their specific message definitions in the schema.

**Diagram: Protocol Message Schema Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Initialize UI Surface"]
        B["Modify Component Tree"]
        C["Update Application Data"]
        D["Teardown Surface"]
        E["Call Renderer Function"]
        F["Call Agent Function"]
    end

    subgraph "CodeEntitySpace"
        A1["CreateSurfaceMessage (agent_to_renderer.json)"]
        B1["UpdateComponentsMessage (agent_to_renderer.json)"]
        C1["UpdateDataModelMessage (agent_to_renderer.json)"]
        D1["DeleteSurfaceMessage (agent_to_renderer.json)"]
        E1["CallRendererFunctionMessage (agent_to_renderer.json)"]
        F1["CallAgentFunctionMessage (renderer_to_agent.json)"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
    F --> F1

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
    style C1 stroke-dasharray: 5 5
    style D1 stroke-dasharray: 5 5
    style E1 stroke-dasharray: 5 5
    style F1 stroke-dasharray: 5 5
```
Sources: [specification/v1_0/docs/a2ui_protocol.md:25-29](), [specification/v1_0/json/agent_to_renderer.json](), [specification/v1_0/json/renderer_to_agent.json]()

### Component Data Flow
This diagram illustrates how a component definition in a message becomes a rendered element in a framework using the shared `web_core` logic.

**Diagram: Component Rendering Pipeline**
```mermaid
graph LR
    subgraph "Agent"
        AgentPayload["Agent JSON Payload"]
    end

    subgraph "A2UI Core (typescript/core/web_core)"
        MP["MessageProcessor"]
        SM["SurfaceModel"]
        NR["NodeResolver"]
        DC["DataContext"]
        DV["DynamicValue Resolution"]
        CN["ComponentNode Tree"]
    end

    subgraph "Renderer (e.g., Lit/React/Angular)"
        UIFramework["UI Framework (e.g., LitElement, React Component)"]
    end

    AgentPayload -- "AgentToRendererMessage" --> MP
    MP -- "InternalOperations" --> SM
    SM -- "Component/Data Updates" --> NR
    NR -- "Resolves properties" --> DC
    DC -- "Evaluates @path, @call" --> DV
    DV -- "Produces resolved values" --> CN
    CN -- "Renders UI" --> UIFramework
```
Sources: [typescript/core/web_core/src/processing/message-processor.ts:18-22](), [typescript/core/web_core/src/state/surface-model.ts](), [typescript/core/web_core/src/resolution/node-resolver.ts](), [typescript/core/web_core/src/resolution/data-context.ts]()

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **A2A** | Agent-to-Agent protocol; a primary transport for A2UI messages that handles remote agent communication and capability negotiation. | [specification/v1_0/docs/a2ui_protocol.md:104-105]() |
| **Basic Catalog** | The standard set of pre-defined components (Text, Button, etc.) and functions. | [typescript/core/web_core/src/catalogs/basic/v1/index.ts]() |
| **Blueprint** | A methodology for defining the expected structure and content of code modules and features, used for codebase compliance and agent skill development. | [docs/public/concepts/blueprints.md]() |
| **ComponentId** | A unique string identifier for a component, used for both definitions and references within the same surface. | [specification/v1_0/json/common_types.json:7-10]() |
| **Conformance Suite** | A shared set of YAML-based tests (`conformance/`) used across all SDKs to ensure consistent protocol implementation, validation, and behavior. | [typescript/core/web_core/tests/conformance/conformance_test.mjs:125-126]() |
| **createSurface** | Message that signals the renderer to initialize a new surface, optionally including initial components and data. | [specification/v1_0/docs/a2ui_protocol.md:26-26]() |
| **DynamicValue** | A value that can be a literal, a data binding (`@path`), or a function call (`@call`). | [specification/v1_0/json/common_types.json:115-117]() |
| **MCP** | Model Context Protocol; a transport binding that allows A2UI to run within MCP-compliant hosts. | [specification/v1_0/docs/a2ui_protocol.md:108-110]() |
| **MessageProcessor** | The central class in `web_core` responsible for consuming agent-to-renderer messages, validating them, and updating the surface state. | [typescript/core/web_core/src/processing/message-processor.ts:18-22]() |
| **NodeResolver** | The component in `web_core` that transforms a flat list of components into a hierarchical tree of `ComponentNode`s, handling data binding and template expansion. | [typescript/core/web_core/src/resolution/node-resolver.ts]() |
| **RPC Handler** | The `RpcHandler` coordinates `callAgentFunction` and `callRendererFunction` messages, managing timeouts and security boundaries. | [typescript/core/web_core/src/rpc/rpc-handler.ts]() |
| **UAX #31** | Unicode standard for identifier characters, enforced for naming protocol entities in v1.0 to ensure cross-language compatibility. | [specification/v1_0/docs/evolution_guide.md:20-20]()
| **ValidationConfig** | Configuration for the `PayloadValidator` and `MessageProcessor` that determines the strictness of component graph checks (e.g., `STRICT_VALIDATION` vs. `RELAXED_VALIDATION`). | [typescript/core/web_core/src/processing/message-processor.ts:89-90]()
| **Wireit** | The build tool used across the monorepo to manage dependencies and caching between packages. | [typescript/core/web_core/package.json:10-10]()

Sources: [specification/v1_0/docs/a2ui_protocol.md:25-29](), [specification/v1_0/docs/evolution_guide.md:7-47](), [typescript/core/web_core/src/catalogs/basic/v1/index.ts](), [specification/v1_0/json/common_types.json:7-10](), [typescript/core/web_core/tests/conformance/conformance_test.mjs:125-126](), [specification/v1_0/json/common_types.json:115-117](), [typescript/core/web_core/src/processing/message-processor.ts:18-22](), [typescript/core/web_core/src/resolution/node-resolver.ts](), [typescript/core/web_core/src/rpc/rpc-handler.ts](), [typescript/core/web_core/src/processing/message-processor.ts:89-90](), [typescript/core/web_core/package.json:10-10]()