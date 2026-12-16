<!-- source: DeepWiki mcp.deepwiki.com · repo a2ui-project/a2ui · page 1 A2UI Overview · fetched 2026-11-13 -->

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

