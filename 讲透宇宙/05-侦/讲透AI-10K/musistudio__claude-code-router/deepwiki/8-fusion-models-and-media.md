<!-- source: DeepWiki mcp.deepwiki.com · repo musistudio/claude-code-router · page 8 Fusion Models and Media · fetched 2026-11-19 -->

# Fusion Models and Media

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/issue-reviews/2026-09-09.md](docs/issue-reviews/2026-09-09.md)
- [packages/core/src/gateway/features/hosted-web-search/discovery.ts](packages/core/src/gateway/features/hosted-web-search/discovery.ts)
- [packages/core/src/gateway/features/hosted-web-search/index.ts](packages/core/src/gateway/features/hosted-web-search/index.ts)
- [packages/core/src/gateway/features/hosted-web-search/request-transform.ts](packages/core/src/gateway/features/hosted-web-search/request-transform.ts)
- [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs](packages/core/test/integration/gateway/gateway-virtual-models.test.mjs)
- [packages/ui/src/pages/home/components/api-keys.tsx](packages/ui/src/pages/home/components/api-keys.tsx)
- [packages/ui/src/pages/home/components/extensions.tsx](packages/ui/src/pages/home/components/extensions.tsx)
- [packages/ui/src/pages/home/components/routing.tsx](packages/ui/src/pages/home/components/routing.tsx)
- [packages/ui/src/pages/home/components/virtual-models.tsx](packages/ui/src/pages/home/components/virtual-models.tsx)
- [packages/ui/src/pages/home/shared/extensions.ts](packages/ui/src/pages/home/shared/extensions.ts)

</details>



## Purpose and Scope

Virtual models in Claude Code Router (CCR) combine a base LLM with supplemental capabilities such as visual perception, live web search, custom Model Context Protocol (MCP) tool execution, or media generation. This page provides a high-level overview of the fusion subsystem, explaining how virtual profiles are configured, materialized, and routed, and links to child pages for implementation details.

For detailed documentation on specific capabilities, see the following child pages:
- [Fusion Model Overview](#8.1) — VirtualModelProfileConfig, normalization via `normalizeCoreGatewayVirtualModelProfiles`, materialization into gateway model IDs, and integration into routing and agent configuration.
- [Built-In Vision](#8.2) — Fusion vision capability via the `fusion-vision-mcp` sidecar, tool naming conventions, and adding image understanding to non-multimodal base models.
- [Built-In Web Search](#8.3) — Hosted web search subsystems, request/response transforms, discovery, query hints, and evidence injection.
- [Custom MCP Tools](#8.4) — Attaching custom local scripts or remote services via `fusion-tool-fallback-mcp` and custom fusion configuration.
- [Media Generation](#8.5) — Media models, contracts, execution and download handling, `grok-media` MCP, media-tools proxies, and Codex media preview integration.

---

## High-Level Architecture

When a request targets a fusion model, the gateway acts as an orchestrator. It intercepts tool definitions, dispatches sidecar requests or external tool executions (such as web search or vision), and injects resulting evidence or artifacts back into the conversation context.

### Fusion Request and Tool Orchestration

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt (e.g., 'Search for...')"]
        ModelResponse["LLM Tool Call (web_search / vision)"]
    end

    subgraph "Code Entity Space (@ccr/core)"
        GatewayService["GatewayService"]
        ConfigCompiler["normalizeCoreGatewayVirtualModelProfiles"]
        SearchContext["createHostedWebSearchProtocolContext"]
        SearchTransform["prepareHostedWebSearchProtocolRequestBody"]
    end

    UserPrompt --> GatewayService
    GatewayService -- "normalizes config" --> ConfigCompiler
    GatewayService -- "checks search/vision" --> SearchContext
    SearchContext --> SearchTransform
    GatewayService -- "dispatches upstream" --> ModelResponse
    ModelResponse -- "executes tool" --> GatewayService
```
**Sources:** [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:25-26](), [packages/core/src/gateway/features/hosted-web-search/request-transform.ts:11-43]()

---

## Core Subsystems

### 8.1 Fusion Model Overview
Fusion models are declared through configuration profiles that define a base model selector alongside capability extensions. During startup, `normalizeCoreGatewayVirtualModelProfiles` processes these profiles and resolves base model selectors and fallback rules against available provider credentials [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:28-95](). When enabled for gateway exposure, they appear as standard physical models to downstream coding agents.
For details, see [Fusion Model Overview](#8.1).

### 8.2 Built-In Vision
The vision subsystem allows text-only base models to process image inputs by routing visual inspection tasks through a sidecar MCP server (`fusion-vision-mcp`). The gateway maps custom tool invocations (such as image comprehension requests) to vision-capable upstream models while managing fallback options and retry loops [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:64-70]().
For details, see [Built-In Vision](#8.2).

### 8.3 Built-In Web Search
Hosted web search integrates real-time web retrieval into model prompts. The request transformation layer intercepts tool declarations (like `WebSearch`), extracts query hints using `createHostedWebSearchProtocolContext` and `extractHostedWebSearchQueryHint`, queries search providers, and formats the retrieved evidence into system prompts or continuation payloads [packages/core/src/gateway/features/hosted-web-search/request-transform.ts:11-43](), [packages/core/src/gateway/features/hosted-web-search/discovery.ts:134-148]().
For details, see [Built-In Web Search](#8.3).

### 8.4 Custom MCP Tools
Users can augment fusion models with custom Model Context Protocol (MCP) servers. The gateway aggregates local stdio scripts or remote HTTP/SSE services, routing unhandled tool requests through the `fusion-tool-fallback-mcp` layer and exposing custom tools to the executing model loop.
For details, see [Custom MCP Tools](#8.4).

### 8.5 Media Generation
The media subsystem provides contracts, executors, and download handlers for text-to-image and text-to-video capabilities. It incorporates options generators like `createGrokMediaModelOptions` [packages/ui/src/pages/home/components/virtual-models.tsx:17-19](), media-tools proxies, and media preview bridges for agents like Codex.
For details, see [Media Generation](#8.5).

### Fusion Component Hierarchy

```mermaid
classDiagram
    class VirtualModelProfileConfig {
        +string key
        +VirtualModelBaseModelConfig baseModel
        +VirtualModelExecutionMode execution
        +VirtualModelFusionVisionConfig vision
        +VirtualModelFusionWebSearchConfig webSearch
        +VirtualModelFusionCustomToolConfig customTools
    }
    class VirtualModelExecutionMode {
        +string mode
        +number maxTurns
        +number maxToolCalls
    }
    class VirtualModelFusionVisionConfig {
        +string modelSelector
        +string toolName
    }
    class VirtualModelFusionWebSearchConfig {
        +string provider
        +string toolName
    }

    VirtualModelProfileConfig "1" *-- "1" VirtualModelExecutionMode
    VirtualModelProfileConfig "1" *-- "0..1" VirtualModelFusionVisionConfig
    VirtualModelProfileConfig "1" *-- "0..1" VirtualModelFusionWebSearchConfig
```
**Sources:** [packages/core/test/integration/gateway/gateway-virtual-models.test.mjs:47-72](), [packages/ui/src/pages/home/components/virtual-models.tsx:17-19]()

---

