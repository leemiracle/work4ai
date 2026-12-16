<!-- source: DeepWiki mcp.deepwiki.com · repo langflow-ai/langflow · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [scripts/ci/bundle_profile_locks/enterprise-hardened.lock.json](scripts/ci/bundle_profile_locks/enterprise-hardened.lock.json)
- [scripts/ci/bundle_profiles.json](scripts/ci/bundle_profiles.json)
- [scripts/migrate/consolidate_bundles.py](scripts/migrate/consolidate_bundles.py)
- [src/backend/base/langflow/api/build.py](src/backend/base/langflow/api/build.py)
- [src/backend/base/langflow/api/v1/chat.py](src/backend/base/langflow/api/v1/chat.py)
- [src/backend/base/langflow/api/v1/endpoints.py](src/backend/base/langflow/api/v1/endpoints.py)
- [src/backend/base/langflow/custom/custom_component/component.py](src/backend/base/langflow/custom/custom_component/component.py)
- [src/backend/base/langflow/custom/custom_component/custom_component.py](src/backend/base/langflow/custom/custom_component/custom_component.py)
- [src/backend/base/langflow/custom/utils.py](src/backend/base/langflow/custom/utils.py)
- [src/backend/base/langflow/initial_setup/starter_projects/Basic Prompting.json](src/backend/base/langflow/initial_setup/starter_projects/Basic Prompting.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Blog Writer.json](src/backend/base/langflow/initial_setup/starter_projects/Blog Writer.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Custom Component Generator.json](src/backend/base/langflow/initial_setup/starter_projects/Custom Component Generator.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Document Q&A.json](src/backend/base/langflow/initial_setup/starter_projects/Document Q&A.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Financial Report Parser.json](src/backend/base/langflow/initial_setup/starter_projects/Financial Report Parser.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Hybrid Search RAG.json](src/backend/base/langflow/initial_setup/starter_projects/Hybrid Search RAG.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Image Sentiment Analysis.json](src/backend/base/langflow/initial_setup/starter_projects/Image Sentiment Analysis.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Knowledge Retrieval.json](src/backend/base/langflow/initial_setup/starter_projects/Knowledge Retrieval.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Meeting Summary.json](src/backend/base/langflow/initial_setup/starter_projects/Meeting Summary.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Memory Chatbot.json](src/backend/base/langflow/initial_setup/starter_projects/Memory Chatbot.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Portfolio Website Code Generator.json](src/backend/base/langflow/initial_setup/starter_projects/Portfolio Website Code Generator.json)
- [src/backend/base/langflow/initial_setup/starter_projects/SEO Keyword Generator.json](src/backend/base/langflow/initial_setup/starter_projects/SEO Keyword Generator.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Text Sentiment Analysis.json](src/backend/base/langflow/initial_setup/starter_projects/Text Sentiment Analysis.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Twitter Thread Generator.json](src/backend/base/langflow/initial_setup/starter_projects/Twitter Thread Generator.json)
- [src/backend/base/langflow/initial_setup/starter_projects/Vector Store RAG.json](src/backend/base/langflow/initial_setup/starter_projects/Vector Store RAG.json)
- [src/backend/base/langflow/interface/initialize/loading.py](src/backend/base/langflow/interface/initialize/loading.py)
- [src/backend/base/langflow/locales/en.json](src/backend/base/langflow/locales/en.json)
- [src/backend/base/langflow/services/job_queue/factory.py](src/backend/base/langflow/services/job_queue/factory.py)
- [src/backend/base/langflow/services/job_queue/service.py](src/backend/base/langflow/services/job_queue/service.py)
- [src/backend/base/langflow/template/field/base.py](src/backend/base/langflow/template/field/base.py)
- [src/backend/base/pyproject.toml](src/backend/base/pyproject.toml)
- [src/backend/tests/unit/components/files_and_knowledge/test_file_component.py](src/backend/tests/unit/components/files_and_knowledge/test_file_component.py)
- [src/backend/tests/unit/helpers/test_flow_helpers.py](src/backend/tests/unit/helpers/test_flow_helpers.py)
- [src/backend/tests/unit/test_chat_endpoint.py](src/backend/tests/unit/test_chat_endpoint.py)
- [src/backend/tests/unit/test_endpoints.py](src/backend/tests/unit/test_endpoints.py)
- [src/backend/tests/unit/test_lfx_bundles_extras.py](src/backend/tests/unit/test_lfx_bundles_extras.py)
- [src/backend/tests/unit/test_litellm_proxy_extra.py](src/backend/tests/unit/test_litellm_proxy_extra.py)
- [src/backend/tests/unit/test_redis_job_queue_service.py](src/backend/tests/unit/test_redis_job_queue_service.py)
- [src/backend/tests/unit/test_security_dependency_floors.py](src/backend/tests/unit/test_security_dependency_floors.py)
- [src/bundles/amazon/pyproject.toml](src/bundles/amazon/pyproject.toml)
- [src/bundles/amazon/src/lfx_amazon/components/amazon/s3_bucket_uploader.py](src/bundles/amazon/src/lfx_amazon/components/amazon/s3_bucket_uploader.py)
- [src/bundles/amazon/src/lfx_amazon/extension.json](src/bundles/amazon/src/lfx_amazon/extension.json)
- [src/bundles/amazon/tests/test_s3_bucket_uploader_strategy.py](src/bundles/amazon/tests/test_s3_bucket_uploader_strategy.py)
- [src/bundles/docling/src/lfx_docling/extension.json](src/bundles/docling/src/lfx_docling/extension.json)
- [src/bundles/google/pyproject.toml](src/bundles/google/pyproject.toml)
- [src/bundles/google/src/lfx_google/extension.json](src/bundles/google/src/lfx_google/extension.json)
- [src/bundles/lfx-bundles/pyproject.toml](src/bundles/lfx-bundles/pyproject.toml)
- [src/frontend/package-lock.json](src/frontend/package-lock.json)
- [src/frontend/package.json](src/frontend/package.json)
- [src/lfx/pyproject.toml](src/lfx/pyproject.toml)
- [src/lfx/src/lfx/_assets/component_index.json](src/lfx/src/lfx/_assets/component_index.json)
- [src/lfx/src/lfx/components/files_and_knowledge/file.py](src/lfx/src/lfx/components/files_and_knowledge/file.py)
- [src/sdk/pyproject.toml](src/sdk/pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page defines terms used in Langflow’s flow-builder frontend, component configuration, and Python workspace. Each definition points to the available implementation locations; where the provided files expose only a type or dependency rather than a full implementation, the entry is limited to what those files establish [src/frontend/src/pages/FlowPage/components/PageComponent/index.tsx:1-10](), [src/frontend/src/CustomNodes/GenericNode/index.tsx:82-109](), [pyproject.toml:138-175]().

Sources: [src/frontend/src/pages/FlowPage/components/PageComponent/index.tsx:1-10](), [src/frontend/src/CustomNodes/GenericNode/index.tsx:82-109](), [pyproject.toml:138-175]()

---

## 1. Core Concepts

### Flow
A flow is represented in the frontend as a graph of nodes and edges. `PageComponent` reads the `nodes` and `edges` collections from `useFlowStore`, and uses React Flow to render and interact with the graph. Flow data can also be represented as a `ReactFlowJsonObject` in the frontend API layer [src/frontend/src/pages/FlowPage/components/PageComponent/index.tsx:7-10](), [src/frontend/src/pages/FlowPage/components/PageComponent/index.tsx:132-138](), [src/frontend/src/controllers/API/index.ts:67-79]().

Sources: [src/frontend/src/pages/FlowPage/components/PageComponent/index.tsx:7-10](), [src/frontend/src/pages/FlowPage/components/PageComponent/index.tsx:132-138](), [src/frontend/src/controllers/API/index.ts:67-79]()

### Node
A node is a graph element represented in the frontend by `NodeDataType` or `AllNodeType`, depending on the context. `PageComponent` supplies the graph to React Flow; `GenericNode` renders a node from its `data` and optional `selected` state [src/frontend/src/pages/FlowPage/components/PageComponent/index.tsx:65-71](), [src/frontend/src/pages/FlowPage/components/PageComponent/index.tsx:110-116](), [src/frontend/src/CustomNodes/GenericNode/index.tsx:82-90]().

Sources: [src/frontend/src/pages/FlowPage/components/PageComponent/index.tsx:65-71](), [src/frontend/src/pages/FlowPage/components/PageComponent/index.tsx:110-116](), [src/frontend/src/CustomNodes/GenericNode/index.tsx:82-90]()

### Component
In the frontend, a component is represented through node data and component metadata. `GenericNode` reads the node’s data and interacts with component templates and types from `useTypesStore`; the component toolbar exposes actions such as tool-mode changes and code access [src/frontend/src/CustomNodes/GenericNode/index.tsx:99-109](), [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:99-149]().

The Python workspace distinguishes the `langflow` package from `langflow-base` and `lfx`. The root project depends on `langflow-base`, and declares internal workspace members including `src/lfx` [pyproject.toml:1-20](), [pyproject.toml:138-145]().

Sources: [src/frontend/src/CustomNodes/GenericNode/index.tsx:99-109](), [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:99-149](), [pyproject.toml:1-20](), [pyproject.toml:138-145]()

### Vertex
A vertex is a term used in the frontend for an execution-related graph item. For example, `NodeToolbarComponent` requests vertex order and applies freeze state to the returned `vertices_to_run`. This file shows the frontend usage, not the backend vertex implementation [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:81-97]().

Sources: [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:81-97]()

### Edge
An edge connects graph elements through source and target handles. `cleanEdges` in `reactflowUtils.ts` checks whether the referenced source and target nodes still exist and removes edges whose endpoints are missing. It also examines target-handle metadata, including input types and loop-related output metadata, when reconstructing or validating edge handles [src/frontend/src/utils/reactflowUtils.ts:74-84](), [src/frontend/src/utils/reactflowUtils.ts:114-149](), [src/frontend/src/utils/reactflowUtils.ts:154-192]().

Sources: [src/frontend/src/utils/reactflowUtils.ts:74-84](), [src/frontend/src/utils/reactflowUtils.ts:114-149](), [src/frontend/src/utils/reactflowUtils.ts:154-192]()

---

## 2. Technical Terms and Jargon

| Term | Definition | Code pointer |
|---|---|---|
| **Template** | Component configuration metadata accessed through a node’s `template`. In edge-cleaning logic, template fields provide values such as `type`, `input_types`, `model_type`, `proxy`, and `tool_mode`. | [src/frontend/src/utils/reactflowUtils.ts:131-152]() |
| **Input types** | Type metadata used when determining what can connect to a template field. `cleanEdges` reads a field’s `input_types`; for a `model` field without explicit input types, it derives a default from `model_type`: `Embeddings` for embedding models and `LanguageModel` otherwise. | [src/frontend/src/utils/reactflowUtils.ts:136-149]() |
| **Output types** | Type metadata associated with a node output. When an output allows a loop and declares `loop_types`, edge processing includes those types alongside the selected or first base output type. | [src/frontend/src/utils/reactflowUtils.ts:159-175]() |
| **Handle** | The frontend connection point used by an edge. Target handles can identify a template field or an output name; source and target handle types are imported by `reactflowUtils.ts`. | [src/frontend/src/utils/reactflowUtils.ts:26-29](), [src/frontend/src/utils/reactflowUtils.ts:43-58](), [src/frontend/src/utils/reactflowUtils.ts:125-149]() |
| **Tool mode** | A component setting named `tool_mode`. The toolbar toggles it and calls `mutateTemplate` to update the component’s template value. | [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:99-103](), [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:135-149]() |
| **Proxy** | Template metadata used when a target field proxies a connection. `cleanEdges` reads the field’s `proxy` value and includes it in the reconstructed target-handle metadata when present. | [src/frontend/src/utils/reactflowUtils.ts:150-185]() |
| **Loop input / loop type** | An output may permit loop connections using `allows_loop` and `loop_types`. Edge processing checks these properties when building output-type metadata. | [src/frontend/src/utils/reactflowUtils.ts:159-175](), [src/frontend/src/utils/reactflowUtils.ts:187-192]() |
| **Freeze** | A node state represented by `data.node?.frozen`. The toolbar can request vertex order and update freeze state for the returned vertices. | [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:61-73](), [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:81-97]() |
| **Outdated component** | A component update state exposed to `GenericNode` as `outdated`; related flags include `blocked`, `breakingChange`, and `userEdited`. | [src/frontend/src/CustomNodes/GenericNode/index.tsx:160-176]() |
| **Bundle** | A separately named `lfx-*` package in the workspace. The root project lists provider packages as dependencies and workspace sources; the `bundles` optional dependency group adds further packages on an opt-in basis. | [pyproject.toml:22-48](), [pyproject.toml:100-134](), [pyproject.toml:184-198]() |
| **uv workspace** | The set of local Python projects declared under `[tool.uv.workspace]`. Members include the root project, `src/backend/base`, `src/lfx`, `src/sdk`, and bundle directories. | [pyproject.toml:138-175]() |
| **LFX** | The `lfx` Python workspace project, listed as a workspace member and a local workspace source. | [pyproject.toml:100-104](), [pyproject.toml:138-145]() |

Sources: [src/frontend/src/utils/reactflowUtils.ts:26-29](), [src/frontend/src/utils/reactflowUtils.ts:74-84](), [src/frontend/src/utils/reactflowUtils.ts:131-192](), [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:61-149](), [src/frontend/src/CustomNodes/GenericNode/index.tsx:160-176](), [pyproject.toml:22-48](), [pyproject.toml:100-175](), [pyproject.toml:184-198]()

---

## 3. Architecture Diagrams

### Natural-Language Request to Frontend Flow Entities

Title: "User Intent to Flow Graph"
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural language space"]
        UserIntent["\"Run or edit a flow\""]
    end

    subgraph CodeEntitySpace["Frontend code entities"]
        PageComponent["\"PageComponent\""]
        ReactFlowCanvas["\"ReactFlow\""]
        useFlowStore["\"useFlowStore: nodes and edges\""]
        GenericNode["\"GenericNode(data, selected)\""]
        ReactFlowJsonObject["\"ReactFlowJsonObject\""]
    end

    UserIntent --> PageComponent
    PageComponent --> ReactFlowCanvas
    PageComponent --> useFlowStore
    ReactFlowCanvas --> GenericNode
    useFlowStore --> ReactFlowJsonObject
```
Sources: [src/frontend/src/pages/FlowPage/components/PageComponent/index.tsx:7-10](), [src/frontend/src/pages/FlowPage/components/PageComponent/index.tsx:65-71](), [src/frontend/src/pages/FlowPage/components/PageComponent/index.tsx:132-138](), [src/frontend/src/CustomNodes/GenericNode/index.tsx:82-109](), [src/frontend/src/controllers/API/index.ts:67-79]()

### Component Configuration and Connection Entities

Title: "Component Configuration and Connection Entities"
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural language space"]
        Configure["\"Configure a component\""]
        Connect["\"Connect compatible inputs and outputs\""]
        EnableTool["\"Enable tool mode\""]
    end

    subgraph CodeEntitySpace["Frontend code entities"]
        GenericNode["\"GenericNode\""]
        Template["\"data.node.template[field]\""]
        input_types["\"input_types\""]
        model_type["\"model_type\""]
        HandleMetadata["\"targetHandleType / sourceHandleType\""]
        cleanEdges["\"cleanEdges(nodes, edges)\""]
        Toolbar["\"NodeToolbarComponent\""]
        mutateTemplate["\"mutateTemplate(..., tool_mode, ...)\""]
    end

    Configure --> GenericNode
    GenericNode --> Template
    Template --> input_types
    Template --> model_type
    Connect --> HandleMetadata
    HandleMetadata --> cleanEdges
    cleanEdges --> Template
    EnableTool --> Toolbar
    Toolbar --> mutateTemplate
```
Sources: [src/frontend/src/CustomNodes/GenericNode/index.tsx:82-109](), [src/frontend/src/utils/reactflowUtils.ts:43-58](), [src/frontend/src/utils/reactflowUtils.ts:131-149](), [src/frontend/src/utils/reactflowUtils.ts:154-192](), [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:99-149]()

### Python Workspace Package Map

Title: "Python Workspace Package Map"
```mermaid
flowchart TB
    Root["\"langflow: root pyproject.toml\""]
    Base["\"langflow-base: src/backend/base\""]
    LFX["\"lfx: src/lfx\""]
    SDK["\"langflow-sdk: src/sdk\""]
    Stepflow["\"langflow-stepflow: src/langflow-stepflow\""]
    Bundles["\"src/bundles/* workspace members\""]
    OptionalBundles["\"bundles optional dependency group\""]

    Root --> Base
    Root --> LFX
    Root --> SDK
    Root --> Stepflow
    Root --> Bundles
    Root --> OptionalBundles
```
Sources: [pyproject.toml:19-48](), [pyproject.toml:100-134](), [pyproject.toml:138-175](), [pyproject.toml:184-198]()

---

## 4. Domain Concepts

### Graph Construction and Edge Cleanup
The frontend graph is held in `useFlowStore` as nodes and edges. `cleanEdges` starts with a copy of the edge list, removes edges whose source or target node no longer exists, and processes handle metadata against the current target template and output definitions [src/frontend/src/pages/FlowPage/components/PageComponent/index.tsx:132-138](), [src/frontend/src/utils/reactflowUtils.ts:74-84](), [src/frontend/src/utils/reactflowUtils.ts:114-149]().

For model template fields with no explicit `input_types`, `cleanEdges` selects a fallback type based on `model_type`: `Embeddings` for `"embedding"` and `LanguageModel` otherwise [src/frontend/src/utils/reactflowUtils.ts:136-149](), [src/frontend/src/utils/reactflowUtils.ts:159-175]().

Sources: [src/frontend/src/pages/FlowPage/components/PageComponent/index.tsx:132-138](), [src/frontend/src/utils/reactflowUtils.ts:74-84](), [src/frontend/src/utils/reactflowUtils.ts:114-149](), [src/frontend/src/utils/reactflowUtils.ts:159-175]()

### Component Rendering and Update State
`GenericNode` reads node data and the frontend type/template stores, derives build status, and looks up update metadata including `outdated`, `blocked`, `breakingChange`, and `userEdited` [src/frontend/src/CustomNodes/GenericNode/index.tsx:82-109](), [src/frontend/src/CustomNodes/GenericNode/index.tsx:160-176]().

The component toolbar (`NodeToolbarComponent`) handles `tool_mode` changes through `mutateTemplate` and manages node freezing [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:37-53](), [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:81-97](), [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:135-149]().

Sources: [src/frontend/src/CustomNodes/GenericNode/index.tsx:82-109](), [src/frontend/src/CustomNodes/GenericNode/index.tsx:160-176](), [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:37-53](), [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:81-97](), [src/frontend/src/pages/FlowPage/components/nodeToolbarComponent/index.tsx:135-149]()

### Workspace Packages and Extensions
The root project declares `langflow-base==1.13.0` as a dependency and includes a curated set of `lfx-*` packages with bounded version ranges [pyproject.toml:18-48](), [pyproject.toml:100-175]().

Sources: [pyproject.toml:18-48](), [pyproject.toml:100-175](), [pyproject.toml:184-198]()

---

## 5. Common Abbreviations

| Abbreviation | Meaning in this page | Code pointer |
|---|---|---|
| **LFX** | The workspace package named `lfx`. | [pyproject.toml:100-104](), [pyproject.toml:138-145]() |
| **MCP** | Model Context Protocol, as identified by the dependency name `mcp` in `langflow-base`’s project dependencies. | [src/backend/base/pyproject.toml:100-107]() |
| **SSE** | Server-Sent Events. | — |
| **RAG** | Retrieval Augmented Generation. | — |

Sources: [pyproject.toml:100-104](), [pyproject.toml:138-145](), [src/backend/base/pyproject.toml:100-107]()