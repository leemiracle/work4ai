<!-- source: DeepWiki mcp.deepwiki.com · repo n8n-io/n8n · page 4 Node System · fetched 2026-11-13 -->

# Node System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/@n8n/utils/src/json/to-json-value.test.ts](packages/@n8n/utils/src/json/to-json-value.test.ts)
- [packages/@n8n/utils/src/json/to-json-value.ts](packages/@n8n/utils/src/json/to-json-value.ts)
- [packages/core/src/execution-engine/node-execution-context/utils/request-helpers/__tests__/pagination.test.ts](packages/core/src/execution-engine/node-execution-context/utils/request-helpers/__tests__/pagination.test.ts)
- [packages/core/src/execution-engine/node-execution-context/utils/request-helpers/pagination.ts](packages/core/src/execution-engine/node-execution-context/utils/request-helpers/pagination.ts)
- [packages/nodes-base/nodes/Code/Code.node.ts](packages/nodes-base/nodes/Code/Code.node.ts)
- [packages/nodes-base/nodes/Code/descriptions/PythonCodeDescription.ts](packages/nodes-base/nodes/Code/descriptions/PythonCodeDescription.ts)
- [packages/nodes-base/nodes/Google/Sheet/test/v2/annotations.test.ts](packages/nodes-base/nodes/Google/Sheet/test/v2/annotations.test.ts)
- [packages/nodes-base/nodes/Google/Sheet/v2/actions/sheet/Sheet.resource.ts](packages/nodes-base/nodes/Google/Sheet/v2/actions/sheet/Sheet.resource.ts)
- [packages/nodes-base/nodes/Google/Sheet/v2/actions/spreadsheet/SpreadSheet.resource.ts](packages/nodes-base/nodes/Google/Sheet/v2/actions/spreadsheet/SpreadSheet.resource.ts)
- [packages/nodes-base/nodes/HttpRequest/HttpRequest.node.ts](packages/nodes-base/nodes/HttpRequest/HttpRequest.node.ts)
- [packages/nodes-base/nodes/HttpRequest/V1/HttpRequestV1.node.ts](packages/nodes-base/nodes/HttpRequest/V1/HttpRequestV1.node.ts)
- [packages/nodes-base/nodes/HttpRequest/V2/HttpRequestV2.node.ts](packages/nodes-base/nodes/HttpRequest/V2/HttpRequestV2.node.ts)
- [packages/nodes-base/nodes/HttpRequest/V3/Description.ts](packages/nodes-base/nodes/HttpRequest/V3/Description.ts)
- [packages/nodes-base/nodes/HttpRequest/V3/HttpRequestV3.node.ts](packages/nodes-base/nodes/HttpRequest/V3/HttpRequestV3.node.ts)
- [packages/nodes-base/nodes/HttpRequest/V3/utils/error-details.ts](packages/nodes-base/nodes/HttpRequest/V3/utils/error-details.ts)
- [packages/nodes-base/nodes/HttpRequest/test/node/HttpRequestV1.test.ts](packages/nodes-base/nodes/HttpRequest/test/node/HttpRequestV1.test.ts)
- [packages/nodes-base/nodes/HttpRequest/test/node/HttpRequestV2.test.ts](packages/nodes-base/nodes/HttpRequest/test/node/HttpRequestV2.test.ts)
- [packages/nodes-base/nodes/HttpRequest/test/node/HttpRequestV3.test.ts](packages/nodes-base/nodes/HttpRequest/test/node/HttpRequestV3.test.ts)
- [packages/nodes-base/nodes/HttpRequest/test/node/workflow.pagination.json](packages/nodes-base/nodes/HttpRequest/test/node/workflow.pagination.json)
- [packages/nodes-base/nodes/HttpRequest/test/node/workflow.use_error_output.json](packages/nodes-base/nodes/HttpRequest/test/node/workflow.use_error_output.json)
- [packages/nodes-base/nodes/If/test/v2/IfV2.number.json](packages/nodes-base/nodes/If/test/v2/IfV2.number.json)
- [packages/nodes-base/nodes/Postgres/test/v2/descriptions.test.ts](packages/nodes-base/nodes/Postgres/test/v2/descriptions.test.ts)
- [packages/nodes-base/nodes/Postgres/v2/actions/database/Database.resource.ts](packages/nodes-base/nodes/Postgres/v2/actions/database/Database.resource.ts)
- [packages/nodes-base/nodes/Postgres/v2/actions/database/deleteTable.operation.ts](packages/nodes-base/nodes/Postgres/v2/actions/database/deleteTable.operation.ts)
- [packages/quality/policy/code-health/src/index.ts](packages/quality/policy/code-health/src/index.ts)
- [packages/workflow/docs/adr/ADR-20261020-annotate-node-operations-with-their-effect-and-idempotency.md](packages/workflow/docs/adr/ADR-20261020-annotate-node-operations-with-their-effect-and-idempotency.md)
- [packages/workflow/src/execution-cancellation.ts](packages/workflow/src/execution-cancellation.ts)
- [packages/workflow/src/index.ts](packages/workflow/src/index.ts)
- [packages/workflow/src/node-helpers.ts](packages/workflow/src/node-helpers.ts)
- [packages/workflow/test/execution-cancellation.test.ts](packages/workflow/test/execution-cancellation.test.ts)
- [packages/workflow/test/node-helpers.test.ts](packages/workflow/test/node-helpers.test.ts)

</details>



The Node System is the core framework that underlies n8n's workflow automation functionality. It defines the architecture and lifecycle of nodes—modular workflow components representing integrations, transformations, and tools—and orchestrates how these nodes are registered, loaded, executed, and extended. The Node System supports integration with more than 500 built-in nodes in `n8n-nodes-base`, a growing ecosystem of AI-oriented nodes in the LangChain package, and community-developed nodes via external packages.

This page provides a high-level overview of the node architecture, including node registration, execution, and integration into the workflow engine. Detailed technical aspects and subtype explanations are available in the linked child pages.

For understanding how nodes execute within workflows, refer to [Workflow Execution Engine](#2). For instructions on creating and publishing custom nodes, see [Node Development and Community Packages](#4.5).

---

## Overview and Architecture

n8n nodes are self-contained modules implementing the `INodeType` or `IVersionedNodeType` interfaces [packages/workflow/src/interfaces.ts:1-100](). Each node declares a rich descriptor (`INodeTypeDescription`) defining its properties, parameter definitions, inputs/outputs, and credential requirements, alongside the runtime execution logic [packages/workflow/src/interfaces.ts:1-100](). Nodes are packaged as npm modules with metadata stored in their `package.json` under an `n8n` field, which enumerates available nodes and credentials for runtime discovery.

At startup, the `LoadNodesAndCredentials` service manages the discovery, loading, and registration of all nodes and credential types from several sources [packages/cli/src/load-nodes-and-credentials.ts:51-137]():

- Core nodes from `n8n-nodes-base` (500+ built-in nodes)
- AI-centric nodes from `@n8n/n8n-nodes-langchain`
- Custom or community nodes installed via separate packages or directories

This loader system supports both eager and lazy loading strategies to optimize performance based on usage.

Diagram: Node Discovery and Registration Architecture
```mermaid
graph TD
    Start["ApplicationStartup"] --> InitLoader["LoadNodesAndCredentials.init()"]
    InitLoader --> SetEnv["Set NODE_PATH and module.constructor._initPaths()"]
    SetEnv --> ScanModules["Scan node_modules for 'n8n-nodes-base' & '@n8n/n8n-nodes-langchain'"]
    ScanModules --> ExtractN8nField["Read 'n8n.nodes' and 'n8n.credentials' from package.json"]
    ExtractN8nField --> LoadClasses["DirectoryLoader.loadNodeFromFile() via loadClassInIsolation()"]
    LoadClasses --> ValidateNodes["Validate INodeType/IVersionedNodeType implementations"]
    ValidateNodes --> Register["Register in nodeTypes and credentialTypes registries"]
    Register --> PostProcess["Run post-processors (e.g., AI Tool generation)"]
    
    subgraph "LoaderComponents"
        LoadLoader["LoadNodesAndCredentials"]
        DirLoader["DirectoryLoader"]
        CustomLoader["CustomDirectoryLoader"]
    end
```
Sources: [packages/cli/src/load-nodes-and-credentials.ts:51-137](), [packages/core/src/nodes-loader/directory-loader.ts:60-106](), [packages/core/src/nodes-loader/custom-directory-loader.ts:10-39]()

---

## 4.1. Node Type System and Registration

All nodes implement the `INodeType` interface, which includes a mandatory `description` property (`INodeTypeDescription`) and an `execute` method invoked by the workflow engine during execution [packages/workflow/src/interfaces.ts:1-100](). For nodes that evolve through multiple versions, `IVersionedNodeType` encapsulates multiple implementations under a single logical node name with versioning support [packages/workflow/src/interfaces.ts:1-100]().

Diagram: Node Type System Interfaces
```mermaid
classDiagram
    class INodeType {
        <<interface>>
        +description: INodeTypeDescription
        +execute(this: IExecuteFunctions): Promise~INodeExecutionData[][]~
    }
    
    class IVersionedNodeType {
        <<interface>>
        +currentVersion: number
        +nodeVersions: Record~number, INodeType~
    }

    class INodeTypeDescription {
        +name: string
        +displayName: string
        +version: number | number[]
        +inputs: NodeConnectionType[]
        +outputs: NodeConnectionType[]
        +credentials?: INodeCredentialDescription[]
        +properties: INodeProperties[]
    }
    
    INodeType --> INodeTypeDescription
    IVersionedNodeType --> INodeType
```
Node type discovery and registration are handled by `LoadNodesAndCredentials` in collaboration with various `DirectoryLoader` implementations (including `CustomDirectoryLoader` and `LazyPackageDirectoryLoader`) [packages/cli/src/load-nodes-and-credentials.ts:194-215](), [packages/core/src/nodes-loader/directory-loader.ts:60-215](). These loaders scan directories or packages, parse node metadata, load node classes safely in isolation, validate node implementations, and maintain registries of known nodes and credentials [packages/cli/src/load-nodes-and-credentials.ts:194-215]().

The `NodeTypes` service offers a streamlined API to retrieve node implementations by name and version, and transparently handles synthetic nodes such as AI or HITL tools that are dynamically derived rather than physically present on disk [packages/cli/src/node-types.ts:18-159]().

For details, see [Node Type System and Registration](#4.1).

Sources: [packages/cli/src/load-nodes-and-credentials.ts:194-215](), [packages/core/src/nodes-loader/directory-loader.ts:60-215](), [packages/cli/src/node-types.ts:18-159]()

---

## 4.2. Standard Nodes and Integrations

The `n8n-nodes-base` package contains over 500 pre-built nodes across a broad range of categories: HTTP Clients (e.g. `HttpRequestV3` [packages/nodes-base/nodes/HttpRequest/V3/HttpRequestV3.node.ts:75]()), Webhooks, Form handling, databases (e.g. `Postgres` [packages/nodes-base/nodes/Postgres/v2/actions/database/deleteTable.operation.ts:1]()), cloud service APIs (e.g. Google Sheets [packages/nodes-base/nodes/Google/Sheet/v2/actions/sheet/Sheet.resource.ts:1]()), messaging systems, and code execution utilities (`Code` [packages/nodes-base/nodes/Code/Code.node.ts:31]()).

Nodes interact with the workflow engine through interfaces such as `IExecuteFunctions`, supporting declarative parameter passing, credential injection, and helpers for request management and pagination [packages/workflow/src/interfaces.ts:1-100]().

For comprehensive catalogs and integration patterns, see [Standard Nodes and Integrations](#4.2).

Sources: [packages/cli/src/load-nodes-and-credentials.ts:103-115](), [packages/nodes-base/nodes/HttpRequest/V3/HttpRequestV3.node.ts:75-111](), [packages/nodes-base/nodes/Code/Code.node.ts:31-45]()

---

## 4.3. AI and LangChain Nodes

The AI and LangChain node ecosystem primarily resides in the `@n8n/n8n-nodes-langchain` package, providing nodes specialized for LLM connectors, chat agents, memory implementations, vector stores, and tool invocations. Supported providers include OpenAI, Anthropic, and AWS Bedrock.

These nodes are supported by utility packages like `@n8n/ai-utilities` and the `@n8n/ai-node-sdk` for enhanced AI integration and node development.

The `WorkflowBuilderService` (`packages/cli/src/services/ai-workflow-builder.service.ts`) utilizes `LoadNodesAndCredentials` to keep node type catalogs up to date, dynamically adjusting as community or built-in packages change [packages/cli/src/load-nodes-and-credentials.ts:114-115](), [packages/cli/src/services/ai-workflow-builder.service.ts:34-187]().

Node filtering ensures only supported and stable node types are exposed to AI workflows, excluding types that may cause generation issues [packages/@n8n/ai-workflow-builder.ee/src/ai-workflow-builder-agent.service.ts:163-183]().

For exhaustive coverage, see [AI and LangChain Nodes](#4.3).

Sources: [packages/cli/src/load-nodes-and-credentials.ts:114-115](), [packages/cli/src/services/ai-workflow-builder.service.ts:34-187](), [packages/@n8n/ai-workflow-builder.ee/src/ai-workflow-builder-agent.service.ts:163-183]()

---

## 4.4. Credential System for Nodes

Nodes declare credential dependencies using `INodeCredentialDescription` within their descriptors [packages/workflow/src/interfaces.ts:1-100](). Credentials conform to the `ICredentialType` interface, enabling support for various authentication forms: API keys, Basic auth, OAuth1/OAuth2, and custom schemes [packages/workflow/src/interfaces.ts:1-100]().

Credential types are discovered and loaded alongside nodes by the `LoadNodesAndCredentials` service, ensuring seamless integration and secure management [packages/cli/src/load-nodes-and-credentials.ts:52-52](), [packages/core/src/nodes-loader/directory-loader.ts:37-42]().

OAuth flows and credential validation are facilitated by packages like `@n8n/client-oauth2` and integration helpers [packages/workflow/src/index.ts:50-51]().

For in-depth explanation, see [Credential System for Nodes](#4.4).

Sources: [packages/core/src/nodes-loader/directory-loader.ts:37-42](), [packages/cli/src/load-nodes-and-credentials.ts:52-52](), [packages/workflow/src/index.ts:50-51]()

---

## 4.5. Node Development and Community Packages

The n8n platform provides a full-featured developer experience for building custom nodes and distributing community packages. The system supports hot reloading, strict type validation, and registration APIs [packages/workflow/src/index.ts:88]().

`CustomDirectoryLoader` enables loading user-defined nodes from arbitrary directories, while environment and config options allow fine-grained control over node availability at runtime [packages/core/src/nodes-loader/custom-directory-loader.ts:10-39]().

To support extensibility and automation, `LoadNodesAndCredentials` manages environment preservation (like `NODE_PATH`) during node loading to prevent dependency resolution issues in task runners [packages/cli/src/load-nodes-and-credentials.ts:82-92]().

Security audit and reporting tools monitor custom and community nodes for potential execution risks.

For developer guidance, see [Node Development and Community Packages](#4.5).

Sources: [packages/cli/src/load-nodes-and-credentials.ts:82-92](), [packages/core/src/nodes-loader/custom-directory-loader.ts:10-39](), [packages/workflow/src/index.ts:88-88]()

---

# Summary

The n8n Node System provides a modular and extensible foundation powering all integrations and automation logic. It unifies diverse nodes from built-in, AI, and community sources into a consistent architecture for registration, parameter modeling, credential management, and execution orchestration.

Deep technical details and implementation patterns for each sub-area are documented in these child pages:

- [Node Type System and Registration](#4.1)  
- [Standard Nodes and Integrations](#4.2)  
- [AI and LangChain Nodes](#4.3)  
- [Credential System for Nodes](#4.4)  
- [Node Development and Community Packages](#4.5)

---

# Bridging Node System Concepts to Code Entities

Diagram: Node System Component Entity Mapping
```mermaid
graph TD
    AppStartup["ApplicationStartup"] --> LoadNodesAndCredentials["LoadNodesAndCredentials packages/cli/src/load-nodes-and-credentials.ts"]
    LoadNodesAndCredentials --> DirectoryLoader["DirectoryLoader packages/core/src/nodes-loader/directory-loader.ts"]
    DirectoryLoader -->|loads| PackageDirectoryLoader["PackageDirectoryLoader packages/core/src/nodes-loader/package-directory-loader.ts"]
    DirectoryLoader -->|loads| CustomDirectoryLoader["CustomDirectoryLoader packages/core/src/nodes-loader/custom-directory-loader.ts"]
    LoadNodesAndCredentials --> NodeTypesService["NodeTypes packages/cli/src/node-types.ts"]
    NodeTypesService -->|uses| NodeHelpers["NodeHelpers packages/workflow/src/node-helpers.ts"]
    NodeTypesService -->|resolves| SyntheticToolNodes["Synthetic Tool nodes via convertNodeToAiTool / convertNodeToHitlTool packages/cli/src/tool-generation.ts"]
```

Diagram: Node Ecosystem Package Flow
```mermaid
graph LR
    N8nNodesBase["n8n-nodes-base"]
    NodesLangChain["@n8n/n8n-nodes-langchain"]
    CustomNodes["CustomCommunityNodes"]
    LoadNodesAndCredentials --> N8nNodesBase
    LoadNodesAndCredentials --> NodesLangChain
    LoadNodesAndCredentials --> CustomNodes
    N8nNodesBase -->|NodesCredentialsMetadata| DirectoryLoader
    NodesLangChain -->|NodesCredentialsMetadata| DirectoryLoader
    CustomNodes -->|NodesCredentialsMetadata| DirectoryLoader
    LoadNodesAndCredentials --> NodeTypes["NodeTypes"]
    NodeTypes --> WorkflowEngine["Workflow Execution Engine packages/cli/src/workflow-runner.ts"]
```

Sources:  
[packages/cli/src/load-nodes-and-credentials.ts:51-137]()  
[packages/core/src/nodes-loader/directory-loader.ts:60-215]()  
[packages/cli/src/node-types.ts:18-159]()  
[packages/core/src/nodes-loader/custom-directory-loader.ts:10-39]()  
[packages/cli/src/services/ai-workflow-builder.service.ts:34-187]()

---

