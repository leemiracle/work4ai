<!-- source: DeepWiki mcp.deepwiki.com · repo simstudioai/sim · page 4 Blocks & Tools · fetched 2026-11-19 -->

# Blocks & Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/components/icons.tsx](apps/docs/components/icons.tsx)
- [apps/docs/components/ui/icon-mapping.ts](apps/docs/components/ui/icon-mapping.ts)
- [apps/sim/app/api/workspaces/[id]/byok-keys/route.test.ts](apps/sim/app/api/workspaces/[id]/byok-keys/route.test.ts)
- [apps/sim/app/api/workspaces/[id]/byok-keys/route.ts](apps/sim/app/api/workspaces/[id]/byok-keys/route.ts)
- [apps/sim/app/workspace/[workspaceId]/settings/components/byok/byok-provider-keys-modal.tsx](apps/sim/app/workspace/[workspaceId]/settings/components/byok/byok-provider-keys-modal.tsx)
- [apps/sim/app/workspace/[workspaceId]/settings/components/byok/byok.tsx](apps/sim/app/workspace/[workspaceId]/settings/components/byok/byok.tsx)
- [apps/sim/blocks/blocks/api.ts](apps/sim/blocks/blocks/api.ts)
- [apps/sim/blocks/registry-maps.ts](apps/sim/blocks/registry-maps.ts)
- [apps/sim/blocks/registry.ts](apps/sim/blocks/registry.ts)
- [apps/sim/components/icons.tsx](apps/sim/components/icons.tsx)
- [apps/sim/hooks/queries/byok-keys.ts](apps/sim/hooks/queries/byok-keys.ts)
- [apps/sim/lib/api-key/byok.ts](apps/sim/lib/api-key/byok.ts)
- [apps/sim/lib/api/contracts/byok-keys.ts](apps/sim/lib/api/contracts/byok-keys.ts)
- [apps/sim/lib/core/config/api-keys.ts](apps/sim/lib/core/config/api-keys.ts)
- [apps/sim/lib/core/security/http-redirect-policy.ts](apps/sim/lib/core/security/http-redirect-policy.ts)
- [apps/sim/lib/core/security/ssrf-guarded-lookup.test.ts](apps/sim/lib/core/security/ssrf-guarded-lookup.test.ts)
- [apps/sim/lib/integrations/icon-mapping.ts](apps/sim/lib/integrations/icon-mapping.ts)
- [apps/sim/stores/index.ts](apps/sim/stores/index.ts)
- [apps/sim/tools/generated/tool-ids.ts](apps/sim/tools/generated/tool-ids.ts)
- [apps/sim/tools/generated/tool-metadata.ts](apps/sim/tools/generated/tool-metadata.ts)
- [apps/sim/tools/generated/tool-outputs.ts](apps/sim/tools/generated/tool-outputs.ts)
- [apps/sim/tools/http/request.test.ts](apps/sim/tools/http/request.test.ts)
- [apps/sim/tools/http/request.ts](apps/sim/tools/http/request.ts)
- [apps/sim/tools/http/types.ts](apps/sim/tools/http/types.ts)
- [apps/sim/tools/http/utils.ts](apps/sim/tools/http/utils.ts)
- [apps/sim/tools/index.test.ts](apps/sim/tools/index.test.ts)
- [apps/sim/tools/index.ts](apps/sim/tools/index.ts)
- [apps/sim/tools/registry.ts](apps/sim/tools/registry.ts)
- [apps/sim/tools/types.ts](apps/sim/tools/types.ts)
- [apps/sim/tools/utils.test.ts](apps/sim/tools/utils.test.ts)
- [apps/sim/tools/utils.ts](apps/sim/tools/utils.ts)
- [packages/db/migrations/0232_byok_multiple_keys.sql](packages/db/migrations/0232_byok_multiple_keys.sql)
- [packages/db/migrations/meta/0232_snapshot.json](packages/db/migrations/meta/0232_snapshot.json)
- [packages/deployment-config/src/integrations.json](packages/deployment-config/src/integrations.json)
- [packages/testing/src/builders/tool-tester.builder.ts](packages/testing/src/builders/tool-tester.builder.ts)
- [scripts/generate-docs.test.ts](scripts/generate-docs.test.ts)
- [scripts/generate-docs.ts](scripts/generate-docs.ts)

</details>



**Purpose:**  
This document provides a high-level reference overview of the Blocks and Tools subsystem in Sim Studio, the AI agent workflow platform. Blocks serve as the configurable workflow elements users place and manipulate on the canvas, representing logical constructs, service connectors, or AI orchestration capabilities. Tools are the underlying executable units that implement calls to third-party APIs or perform internal operations. This architecture cleanly separates user-facing configuration and UI elements (blocks) from the operational logic and integration details (tools), enabling versioning, reuse, and flexible execution.

**Related pages:**  
- For block registration, versioning logic, and retrieval functions like `getBlock` and `getLatestBlock`, see [Block Registry System](#4.1)  
- For tool registration, built-in tool catalog, tool schemas, and metadata generation, see [Tool Registry System](#4.2)  
- For the `BlockHandler` interface and delegation of block execution to handlers, see [Block Handlers](#4.3)  
- For agent orchestration blocks, message building, tool selection, memory management, and streaming execution, see [Agent Block](#4.4)  
- For sub-block configuration, parameter visibility, and UI schema generation, see [SubBlock Configuration System](#4.5)  
- For tool integration, execution flow, security (SSRF protection), and retry logic, see [Tool Integration & Execution](#4.6)  
- For block locking, ancestor protection, and permission checks, see [Block Protection & Permissions](#4.7)  
- For OAuth connectors, tag mappings, and connector registry, see [Connectors System](#4.8)  
- For the large catalog of integration blocks and tools (Slack, Jira, Gmail, Google Sheets, Microsoft 365, etc.), see [Integration Blocks Catalog](#4.9)  

---

## System Architecture Overview

Sim Studio’s Blocks & Tools subsystem is architected as a layered, decoupled framework:

- **Blocks** define the visual, configurable nodes in workflows on the canvas, represented by `BlockConfig` types. Blocks encode metadata, editor UI instructions, permissions, and link to one or more tools they depend on for execution [apps/sim/blocks/types.ts:1-11]().

- **Tools** provide the executable logic to interface with external services or perform actions, exposed via unique tool IDs and parameter schemas. Tools are implemented separately and can be invoked independently by agents or the execution engine [apps/sim/tools/registry.ts:1-224]().

Blocks reference tools by IDs to delegate execution, allowing the same tool to be used by different blocks or agents, with flexible versioning and metadata layering.

### Concept-to-Code Illustrative Diagram

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        UI_Block["Workflow Block (User-facing)"]
        UI_Tool["Agent Tool / Operation (User & Agent)"]
        UI_Auth["Connection / Credential (OAuth, API Keys)"]
        UI_Catalog["Integration Catalog (Service Listings)"]
    end

    subgraph "Code_Entity_Space"
        BlockConfig["BlockConfig (TypeScript Interface)\napps/sim/blocks/types.ts"]
        ToolConfig["ToolConfig (Tool Metadata & Schema)\napps/sim/tools/types.ts"]
        BlockRegistry["BLOCK_REGISTRY\napps/sim/blocks/registry-maps.ts"]
        ToolRegistry["TOOL_REGISTRY\napps/sim/tools/registry.ts"]
        IconDefs["Icon Components\napps/sim/components/icons.tsx"]
        IntegrationsData["integrations.json (Deploy Config)\npackages/deployment-config/src/integrations.json"]
    end

    UI_Block --> BlockRegistry
    BlockRegistry --> BlockConfig
    UI_Tool --> ToolRegistry
    ToolRegistry --> ToolConfig
    UI_Block --> IconDefs
    UI_Catalog --> IntegrationsData
    BlockConfig --> ToolConfig
```

This mapping highlights key code entities backing user concepts, linking workflow blocks to their configs and executable tools, plus metadata and icons used to visually represent blocks.

**Sources:** [apps/sim/blocks/registry.ts:1-97](), [apps/sim/tools/registry.ts:1-224](), [apps/sim/components/icons.tsx:4-45](), [apps/sim/blocks/types.ts:1-11](), [packages/deployment-config/src/integrations.json:1-62](), [apps/sim/blocks/registry-maps.ts:4]()

---

## 4.1. Block Registry System

Blocks are the fundamental building units in workflows, uniquely identified by type strings such as `slack` or `github_v2`. Each block type is associated with a `BlockConfig` which includes configuration parameters, sub-block definitions, metadata, and visibility/permission gating [apps/sim/blocks/registry.ts:1-39]().

The registry stores all blocks in `BLOCK_REGISTRY` and exposes helper functions such as `getBlock(type)` to normalize keys and resolve overlay or custom blocks [apps/sim/blocks/registry.ts:32-39](). Versioning is managed through naming suffixes (e.g., `_v2`), and `getLatestBlockForViewer(type)` resolves the newest visible version for a specific viewer [apps/sim/blocks/registry.ts:124-138](). For complete technical documentation, see [Block Registry System](#4.1).

**Sources:** [apps/sim/blocks/registry.ts:1-159](), [apps/sim/blocks/types.ts:1-11](), [apps/sim/blocks/registry-maps.ts:4]()

---

## 4.2. Tool Registry System

Tools encapsulate the executable operations invoked by workflow blocks or agent loops. Registered centrally inside `TOOL_REGISTRY`, each tool defines parameters, authorization requirements, and structured output schemas [apps/sim/tools/registry.ts:1-224]().

Metadata and output types are automatically synchronized via generation scripts to ensure type safety across the application [apps/sim/tools/generated/tool-metadata.ts:1-5](), [apps/sim/tools/generated/tool-outputs.ts:1-5](). For full details on tool registration and schemas, see [Tool Registry System](#4.2).

**Sources:** [apps/sim/tools/registry.ts:1-224](), [apps/sim/tools/generated/tool-metadata.ts:1-5](), [apps/sim/tools/generated/tool-outputs.ts:1-5]()

---

## 4.3. Block Handlers

Runtime execution of blocks is delegated away from static configs to specialized handlers conforming to the `BlockHandler` interface. Each handler implements `canHandle(block)` and executes the core logic via `execute(ctx, block, inputs)` [apps/sim/tools/index.test.ts:42-49]().

This modular delegation keeps the core execution engine extensible for custom blocks, function blocks, and specialized nodes. For implementation specifics, see [Block Handlers](#4.3).

**Sources:** [apps/sim/tools/index.test.ts:42-49]()

---

## 4.4. Agent Block

The Agent block powers sophisticated AI orchestration workflows by handling prompt message construction, dynamic tool selection, memory maintenance, and real-time streaming responses [apps/sim/tools/index.ts:84-88]().

It coordinates multi-step agent behaviors across router and evaluator patterns. For an in-depth dive into agent internals, see [Agent Block](#4.4).

**Sources:** [apps/sim/tools/index.ts:84-88]()

---

## 4.5. SubBlock Configuration System

Parameters and input widgets within blocks are modeled as `SubBlockConfig` definitions. These govern parameter data types, default values, validation rules, and visibility predicates (e.g., `user-only`, `user-or-llm`, or `hidden`) [apps/sim/tools/http/request.ts:16-97]().

The sub-block configuration drives both the dynamic React block editor UI and backend schema generation. For further details, see [SubBlock Configuration System](#4.5).

**Sources:** [apps/sim/tools/http/request.ts:16-97]()

---

## 4.6. Tool Integration & Execution

Tool execution is channeled through the centralized `executeTool` function [apps/sim/tools/index.ts:1-150](). It handles parameter merging, credential and token resolution, SSRF defense via pinned IP fetches, timeout abort controllers, and backoff retry logic.

These safeguards ensure external integrations run securely and reliably. For a complete technical reference, see [Tool Integration & Execution](#4.6).

**Sources:** [apps/sim/tools/index.ts:1-150](), [apps/sim/tools/index.test.ts:1-165]()

---

## 4.7. Block Protection & Permissions

To maintain workflow integrity across workspaces, blocks support locking mechanisms and ancestor protection checks. These security controls prevent unauthorized modifications to shared or production pipelines [apps/sim/tools/index.ts:90]().

Permission verifications run prior to any mutation or execution. For details on permission checks, see [Block Protection & Permissions](#4.7).

**Sources:** [apps/sim/tools/index.ts:90]()

---

## 4.8. Connectors System

The connector registry handles third-party OAuth service integrations (such as Slack, Jira, and GitHub). Connectors manage OAuth grant flows, token refreshing, scope mapping, and secure credential storage [packages/deployment-config/src/integrations.json:1-62]().

For detailed workflows on OAuth bridging and connector architecture, see [Connectors System](#4.8).

**Sources:** [packages/deployment-config/src/integrations.json:1-62]()

---

## 4.9. Integration Blocks Catalog

Sim Studio provides a rich catalog of integration blocks mapping to third-party services (e.g., Slack, Affinity, 1Password) [packages/deployment-config/src/integrations.json:1-62](). These blocks expose dynamic resource selectors and map directly to underlying tool definitions.

Catalog documentation and metadata are generated automatically from source definitions [scripts/generate-docs.ts:1-50](). For a full survey of integration blocks, see [Integration Blocks Catalog](#4.9).

**Sources:** [packages/deployment-config/src/integrations.json:1-62](), [scripts/generate-docs.ts:1-50]()

---

# Summary

The Blocks & Tools subsystem forms the core execution and integration fabric of Sim Studio:

- **Blocks** represent the user-facing workflow nodes with rich configuration, permissions, and versioning [apps/sim/blocks/types.ts:1-11]().  
- **Tools** encapsulate the executable building blocks connecting to integrations and AI providers [apps/sim/tools/registry.ts:1-224]().  
- **Handlers** delegate block execution to extensible, specialized logic implementations [apps/sim/tools/index.test.ts:42-49]().  
- **Agent blocks** offer complex multi-tool AI coordination and conversation memory.  
- **SubBlockConfig** manages parameter-level input schemas and UI visibility [apps/sim/tools/http/request.ts:16-97]().  
- Executions are secured by credential resolution, SSRF protection, retries, and permission checks [apps/sim/tools/index.ts:28-150]().  
- Connectors manage OAuth flows and map service credentials to tools [packages/deployment-config/src/integrations.json:1-62]().  
- The integration catalog provides a broad set of pre-built service blocks and tools with generated docs and selectors.

Exploring the linked child pages will provide in-depth detail into each subsystem area.

---

**Sources:**  
[apps/sim/blocks/registry.ts:1-159](), [apps/sim/blocks/types.ts:1-11](), [apps/sim/tools/registry.ts:1-224](), [apps/sim/tools/index.ts:1-150](), [apps/sim/tools/http/request.ts:16-97](), [packages/deployment-config/src/integrations.json:1-150](), [apps/sim/tools/index.test.ts:42-49]()

---

