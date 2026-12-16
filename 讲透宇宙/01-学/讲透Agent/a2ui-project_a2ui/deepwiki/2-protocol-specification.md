<!-- source: DeepWiki mcp.deepwiki.com · repo a2ui-project/a2ui · page 2 Protocol Specification · fetched 2026-11-13 -->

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

