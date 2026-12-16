<!-- source: DeepWiki mcp.deepwiki.com · repo a2ui-project/a2ui · page 11 Glossary · fetched 2026-11-13 -->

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