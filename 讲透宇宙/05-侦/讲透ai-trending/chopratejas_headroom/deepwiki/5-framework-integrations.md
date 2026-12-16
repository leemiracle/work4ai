<!-- source: DeepWiki mcp.deepwiki.com · repo chopratejas/headroom · page 5 Framework Integrations · fetched 2026-11-19 -->

# Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/strands_bedrock_demo.py](examples/strands_bedrock_demo.py)
- [examples/strands_bundle_demo.py](examples/strands_bundle_demo.py)
- [examples/strands_mcp_dispatch_test.py](examples/strands_mcp_dispatch_test.py)
- [examples/strands_via_proxy_demo.py](examples/strands_via_proxy_demo.py)
- [headroom/compression/handlers/code_handler.py](headroom/compression/handlers/code_handler.py)
- [headroom/compression/handlers/json_handler.py](headroom/compression/handlers/json_handler.py)
- [headroom/graph/tokensave_installer.py](headroom/graph/tokensave_installer.py)
- [headroom/integrations/langchain/chat_model.py](headroom/integrations/langchain/chat_model.py)
- [headroom/integrations/langchain/memory.py](headroom/integrations/langchain/memory.py)
- [headroom/integrations/mcp/server.py](headroom/integrations/mcp/server.py)
- [headroom/integrations/strands/__init__.py](headroom/integrations/strands/__init__.py)
- [headroom/integrations/strands/bundle.py](headroom/integrations/strands/bundle.py)
- [headroom/integrations/strands/hooks.py](headroom/integrations/strands/hooks.py)
- [headroom/integrations/strands/model.py](headroom/integrations/strands/model.py)
- [headroom/integrations/strands/providers.py](headroom/integrations/strands/providers.py)
- [headroom/transforms/code_compressor.py](headroom/transforms/code_compressor.py)
- [tests/integrations/test_strands/__init__.py](tests/integrations/test_strands/__init__.py)
- [tests/integrations/test_strands/test_hooks.py](tests/integrations/test_strands/test_hooks.py)
- [tests/integrations/test_strands/test_hooks_unit.py](tests/integrations/test_strands/test_hooks_unit.py)
- [tests/integrations/test_strands/test_model.py](tests/integrations/test_strands/test_model.py)
- [tests/test_cli/conftest.py](tests/test_cli/conftest.py)
- [tests/test_cli/test_tokensave_helpers.py](tests/test_cli/test_tokensave_helpers.py)
- [tests/test_code_aware_regressions.py](tests/test_code_aware_regressions.py)
- [tests/test_compression/test_code_handler.py](tests/test_compression/test_code_handler.py)
- [tests/test_compression/test_json_handler.py](tests/test_compression/test_json_handler.py)
- [tests/test_integrations/langchain/test_chat_model.py](tests/test_integrations/langchain/test_chat_model.py)
- [tests/test_integrations/langchain/test_evals.py](tests/test_integrations/langchain/test_evals.py)
- [tests/test_integrations/langchain/test_langchain_live.py](tests/test_integrations/langchain/test_langchain_live.py)
- [tests/test_integrations/mcp/test_server.py](tests/test_integrations/mcp/test_server.py)
- [tests/test_transforms/test_code_compressor.py](tests/test_transforms/test_code_compressor.py)
- [tests/test_transforms/test_code_compressor_cjk.py](tests/test_transforms/test_code_compressor_cjk.py)

</details>



This page documents Headroom's integration layer, which provides multiple ways to incorporate context optimization into AI applications. It covers primary integration approaches: Agno agent framework integration, LangChain chat model wrapping, Strands (AWS Bedrock) integration, direct SDK usage via `HeadroomClient`, and the Model Context Protocol (MCP) server. All approaches converge on the same underlying `TransformPipeline`, differing only in their interface design and framework-specific conveniences.

For proxy server deployment (zero-code transparent integration), see [Proxy Server](#4). For details on the underlying transform pipeline that all integrations use, see [Transform Pipeline](#3.1).

**Scope**: This page focuses on the integration layer—how to wrap models, convert messages, and track metrics across Python and TypeScript ecosystems.

---

## Integration Architecture Overview

All Headroom integrations follow a common pattern: wrap an existing model/client, intercept messages before they reach the LLM, apply `TransformPipeline` optimizations, then forward optimized messages to the underlying provider.

### From Natural Language to Code Entities

The following diagram maps high-level framework concepts to the specific code entities that implement them within the Headroom integration layer.

**Framework Integration Map**
```mermaid
graph TB
    subgraph "Natural Language Space (Framework Concepts)"
        AgnoConcept["Agno Agent Optimization"]
        LangChainConcept["LangChain Context Management"]
        StrandsConcept["Bedrock Tool Compression"]
        LiteLLMConcept["LiteLLM Callback Compression"]
        MCPConcept["Model Context Protocol"]
        TypeScriptSDKConcept["TypeScript SDK Usage"]
        CodeAwareConcept["AST-Based Code Compression"]
    end

    subgraph "Code Entity Space (Implementation)"
        AgnoWrapper["HeadroomAgnoModel<br/>(headroom/integrations/agno/model.py)"]
        LangChainWrapper["HeadroomChatModel<br/>(headroom/integrations/langchain/chat_model.py)"]
        StrandsWrapper["HeadroomStrandsModel<br/>(headroom/integrations/strands/model.py)"]
        MCPServer["HeadroomMCPCompressor<br/>(headroom/integrations/mcp/server.py)"]
        TypeScriptClient["HeadroomClient<br/>(sdk/typescript/src/client.ts)"]
        CodeCompressor["CodeAwareCompressor<br/>(headroom/transforms/code_compressor.py)"]
        
        CorePipeline["TransformPipeline<br/>(headroom/transforms/pipeline.py)"]
    end

    AgnoConcept -.-> AgnoWrapper
    LangChainConcept -.-> LangChainWrapper
    StrandsConcept -.-> StrandsWrapper
    MCPConcept -.-> MCPServer
    TypeScriptSDKConcept -.-> TypeScriptClient
    CodeAwareConcept -.-> CodeCompressor

    AgnoWrapper --> CorePipeline
    LangChainWrapper --> CorePipeline
    StrandsWrapper --> CorePipeline
    MCPServer --> CorePipeline
    TypeScriptClient --> CorePipeline
    CodeCompressor --> CorePipeline
```

**Key Observations**:
- All integrations converge on `TransformPipeline.apply()` using OpenAI-format messages [headroom/transforms/pipeline.py:50-100]().
- The `CodeAwareCompressor` provides language-specific AST parsing for Tier 1 (Python, JS, TS) and Tier 2 (Go, Rust, Java, C, C++) languages to ensure syntax-valid output [headroom/transforms/code_compressor.py:15-26]().
- Provider detection happens at initialization time to ensure accurate token counting for specific models like `gpt-4o` [headroom/integrations/langchain/chat_model.py:157-160]().

Sources: [headroom/integrations/agno/model.py:1-50](), [headroom/integrations/langchain/chat_model.py:1-150](), [headroom/transforms/code_compressor.py:1-41](), [headroom/transforms/pipeline.py:1-100]()

---

## Agno Integration

The Agno integration wraps any `agno.models.base.Model` with `HeadroomAgnoModel`, maintaining full compatibility with Agno's agent framework.

For details, see [Agno Integration](#5.1).

### Key Features
- **Provider Detection**: Automatically maps Agno models to Headroom providers for accurate token counting.
- **Capability Forwarding**: Forwards attributes like `thinking` and `reasoning_effort` to the underlying model, crucial for Claude's extended thinking modes.
- **Metrics Tracking**: Maintains `OptimizationMetrics` including `tokens_saved` and `savings_percent`.

Sources: [headroom/integrations/agno/model.py:52-64](), [headroom/integrations/agno/providers.py:1-50]()

---

## LangChain Integration

Headroom provides a specialized `HeadroomChatModel` for LangChain. This wrapper is necessary because LangChain callbacks cannot modify messages by design [headroom/integrations/langchain/chat_model.py:6-9]().

For details, see [Direct SDK Usage](#5.2).

### Key Components
- **`HeadroomChatModel`**: Intercepts `invoke`, `stream`, `ainvoke`, and `astream` calls to apply optimization [headroom/integrations/langchain/chat_model.py:118-151]().
- **Tool Handling**: Uses `_tool_call_args_to_json` to normalize tool call arguments for compression [headroom/integrations/langchain/chat_model.py:83-96]().
- **Metrics**: Exposes `total_tokens_saved` and `metrics_history` for observability [headroom/integrations/langchain/chat_model.py:143-151]().

Sources: [headroom/integrations/langchain/chat_model.py:1-150](), [tests/test_integrations/langchain/test_chat_model.py:101-136]()

---

## Direct SDK Usage

For applications that don't use a specific framework, Headroom provides direct SDK access via the `TransformPipeline` and specialized compressors.

For details, see [Direct SDK Usage](#5.2).

### Specialized Compressors
- **`CodeAwareCompressor`**: Uses `tree-sitter` for syntax-preserving compression. It preserves imports, signatures, and type annotations while compressing function bodies [headroom/transforms/code_compressor.py:7-12]().
- **`SmartCrusher`**: Handles JSON and tool outputs, preserving high-entropy identifiers and errors while crushing redundant array items [headroom/integrations/mcp/server.py:59-60]().

Sources: [headroom/transforms/code_compressor.py:1-41](), [headroom/transforms/pipeline.py:1-100]()

---

## TypeScript SDK

The `headroom-ai` npm package provides TypeScript bindings for Headroom optimization, including framework adapters for the Vercel AI SDK, Anthropic, and OpenAI.

For details, see [TypeScript SDK](#5.3).

---

## Strands & LiteLLM Integrations

Headroom provides specialized support for AWS Bedrock via the Strands framework and LiteLLM callbacks.

For details, see [Strands & LiteLLM Integrations](#5.4).

### Strands Support
- **`HeadroomStrandsModel`**: A wrapper for Bedrock agents that applies compression to incoming message sequences [headroom/integrations/strands/model.py:1-50]().
- **`HeadroomHookProvider`**: Intercepts tool execution events to compress large JSON outputs before they are returned to the LLM [headroom/integrations/strands/hooks.py:1-40]().

Sources: [headroom/integrations/strands/model.py:1-50](), [headroom/integrations/strands/hooks.py:1-40]()

---

## MCP Server

Headroom integrates with the Model Context Protocol (MCP) to provide optimization tools to modern IDE agents (Claude Code, Cursor).

For details, see [MCP Server](#5.5).

### Compression Profiles
The `HeadroomMCPCompressor` uses `MCPToolProfile` to apply specific strategies based on the tool name (e.g., Slack, Database, Logs, or File System) [headroom/integrations/mcp/server.py:81-137]().

**MCP Integration Flow**
```mermaid
graph LR
    subgraph "MCP Client (e.g. Cursor)"
        Agent["Agent"]
        Client["MCP Client"]
    end

    subgraph "Headroom MCP Logic"
        Compressor["HeadroomMCPCompressor<br/>(headroom/integrations/mcp/server.py)"]
        Profiles["DEFAULT_MCP_PROFILES<br/>(headroom/integrations/mcp/server.py)"]
        Crusher["SmartCrusher<br/>(headroom/transforms/smart_crusher.py)"]
    end

    subgraph "External Tool"
        Tool["Tool Output (Large JSON)"]
    end

    Agent --> Client
    Client --> Tool
    Tool -- "Raw Result" --> Compressor
    Compressor -- "Match Profile" --> Profiles
    Profiles -- "Strategy" --> Crusher
    Crusher -- "Compressed Result" --> Agent
```

Sources: [headroom/integrations/mcp/server.py:140-209](), [tests/test_integrations/mcp/test_server.py:1-50]()

---

## Integration Comparison

| Feature | Agno | LangChain | MCP Server |
| :--- | :--- | :--- | :--- |
| **Primary Class** | `HeadroomAgnoModel` | `HeadroomChatModel` | `HeadroomMCPCompressor` |
| **Target** | Agents | Chat LLMs | Tool Outputs |
| **Detection** | Auto-detect provider | `get_headroom_provider` | `MCPToolProfile` |
| **Format** | Agno Messages | LangChain Messages | JSON / Text |
| **Source File** | [headroom/integrations/agno/model.py:67]() | [headroom/integrations/langchain/chat_model.py:118]() | [headroom/integrations/mcp/server.py:140]() |

Sources: [headroom/integrations/agno/model.py:1-100](), [headroom/integrations/langchain/chat_model.py:1-150](), [headroom/integrations/mcp/server.py:1-150]()

---

