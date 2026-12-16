<!-- source: DeepWiki mcp.deepwiki.com · repo a2ui-project/a2ui · page 3 Core Runtime Architecture · fetched 2026-11-19 -->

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

