<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/Fabric · page 4 AI Provider Integration · fetched 2026-11-19 -->

# AI Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/plugins/ai/vendors.go](internal/plugins/ai/vendors.go)
- [internal/plugins/ai/vendors_race_test.go](internal/plugins/ai/vendors_race_test.go)
- [internal/plugins/ai/vendors_test.go](internal/plugins/ai/vendors_test.go)
- [internal/plugins/plugin.go](internal/plugins/plugin.go)
- [internal/plugins/plugin_test.go](internal/plugins/plugin_test.go)

</details>



## Purpose and Scope

This page documents Fabric's plugin-based AI provider integration system, which abstracts multiple AI vendors behind a unified architecture. The system handles diverse communication protocols, from native SDKs to local HTTP servers and CLI wrappers, while providing a consistent interface for the application [internal/plugins/ai/vendors.go:23-44]().

The architecture consists of:
- **Vendors Manager** (`ai.VendorsManager`) — Manages vendor lifecycle, discovery, concurrency locks, and case-insensitive lookup [internal/plugins/ai/vendors.go:23-44]().
- **Vendor Interface** (`ai.Vendor`) — Defines the core contract implemented by all AI providers [internal/plugins/ai/vendors_test.go:13-34]().
- **Plugin Registry** (`PluginRegistry`) — The central hub for initializing and configuring available vendors, supporting OpenAI-compatible and native integration tiers.

The system supports several integration tiers:
1. **Native plugins** — Full SDK integration (Anthropic, Gemini, Vertex AI, Bedrock, Copilot).
2. **OpenAI-compatible** — Generic HTTP client supporting dynamic and static model lists across 150+ providers.
3. **Local models & CLI Wrappers** — Self-hosted servers (Ollama, LM Studio, llama.cpp) and local subscription integrations like the Claude Code CLI plugin.
4. **Enterprise Gateways** — Azure AI Gateway and Entra ID authenticated backends.

For details on specific implementations, see:
- Plugin Architecture and Vendor Interface: [Plugin Architecture and Vendor Interface](#4.1)
- Vendor Configuration and Selection: [Vendor Configuration and Selection](#4.2)
- OpenAI and compatible providers: [OpenAI and Compatible Providers](#4.3)
- Anthropic (Claude): [Anthropic Integration](#4.4)
- Gemini and Vertex AI: [Gemini and Vertex AI Integration](#4.5)
- Azure, Ollama, Bedrock, and others: [Azure, Ollama, Bedrock, and Other Providers](#4.6)
- Chat Processing and Message Flow: [Chat Processing and Message Flow](#4.7)
- Advanced Model Features: [Advanced Model Features](#4.8)

Sources: [internal/plugins/ai/vendors.go:23-44](), [internal/plugins/ai/vendors_test.go:13-34]()

---

## Provider Architecture Overview

Fabric's AI provider system is organized into integration tiers that manage concurrency, model catalog caching, and request dispatching across multiple vendors using `ai.VendorsManager` [internal/plugins/ai/vendors.go:23-44]().

### Diagram: High-Level Orchestration and Plugin Manager

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIntent["UserIntentAndCLIFlags"] --> VendorSelection["VendorSelectionLogic"]
    end

    subgraph "CodeEntitySpace"
        VM["ai.VendorsManager"]
        AI_Vendor["ai.Vendor"]
        ModelsResult["ai.VendorsModels"]

        VM -- "ManagesCollectionOf" --> AI_Vendor
        VM -- "CachesModelsVia" --> ModelsResult
        VendorSelection -- "FindsByName" --> AI_Vendor
        VendorSelection -- "GetModels" --> VM
    end

    UserIntent --> VendorSelection
```

**Diagram: Natural Language to Code Entity Mapping for Vendor Management**

The `ai.VendorsManager` struct holds collections of configured vendors and manages thread-safe model fetching (`GetModels`) using `sync.Mutex` [internal/plugins/ai/vendors.go:23-29](). Adding new vendors automatically invalidates cached models to ensure dynamic updates [internal/plugins/ai/vendors.go:34-43](), [internal/plugins/ai/vendors_test.go:38-56](). Concurrent access is protected against data races during model discovery [internal/plugins/ai/vendors_race_test.go:37-59]().

Sources: [internal/plugins/ai/vendors.go:23-44](), [internal/plugins/ai/vendors_test.go:38-56](), [internal/plugins/ai/vendors_race_test.go:37-59]()

---

## Vendor Plugin Lifecycle and Concurrency

### Plugin Base and Configuration

All AI vendor plugins embed `plugins.PluginBase` [internal/plugins/plugin.go:28-37](), which provides common functionality for configuration, setup questions, and environment variable management. The `NewVendorPluginBase` function centralizes the initialization pattern for AI vendor plugins, setting up the plugin name, environment variable prefix, and a custom configuration function [internal/plugins/plugin.go:44-51](), [internal/plugins/plugin_test.go:11-27](). This base handles adding settings, setup questions, and managing sensitive values like API keys [internal/plugins/plugin.go:60-104](), [internal/plugins/plugin.go:161-170]().

### Model Discovery and Thread Safety

Vendors are registered via `AddVendors`, which stores them with lowercase keys for case-insensitive lookup using `FindByName` [internal/plugins/ai/vendors.go:34-44](), [internal/plugins/ai/vendors.go:84-86](). When model lists are requested through `GetModels`, a thread-safe lock (`modelsMu`) ensures that model fetching (`readModels`) executes safely across multiple concurrent callers [internal/plugins/ai/vendors.go:59-69](), [internal/plugins/ai/vendors_race_test.go:37-59]().

### Diagram: Concurrent Model Fetching Workflow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RequestModels["RequestModelsConcurrently"] --> FetchCall["FetchModelsFromVendors"]
    end

    subgraph "CodeEntitySpace"
        GetModelsMethod["GetModels"]
        ReadModelsFunc["readModels"]
        FetchVendorModelsFunc["fetchVendorModels"]
        MutexLock["modelsMu"]
        PluginBase["plugins.PluginBase"]

        GetModelsMethod -- "Locks" --> MutexLock
        GetModelsMethod -- "Invokes" --> ReadModelsFunc
        ReadModelsFunc -- "Spawns" --> FetchVendorModelsFunc
        FetchVendorModelsFunc -- "CallsListModels" --> AI_Vendor_Interface["ai.Vendor.ListModels"]
        AI_Vendor_Interface -- "Implements" --> PluginBase
    end

    RequestModels --> GetModelsMethod
```

**Diagram: Mapping Concurrent Model Requests to Code Entities**

Model fetching utilizes goroutines and channels (`resultsChan`) to query each vendor concurrently while respecting context cancellation [internal/plugins/ai/vendors.go:88-135]().

Sources: [internal/plugins/plugin.go:28-51](), [internal/plugins/plugin_test.go:11-27](), [internal/plugins/ai/vendors.go:59-135](), [internal/plugins/ai/vendors_race_test.go:37-59]()

---

## Child Pages Reference

For detailed documentation on specific provider groups and advanced capabilities, refer to the following child pages:

- **[Plugin Architecture and Vendor Interface](#4.1)** — Explain the `ai.Vendor` interface, `PluginBase`, `NewVendorPluginBase`, and how the plugin system enables multi-provider support.
- **[Vendor Configuration and Selection](#4.2)** — Document setup process, API key configuration, model selection, vendor prefix parsing, `PluginRegistry`, and the stale model cache for rate-limited providers.
- **[OpenAI and Compatible Providers](#4.3)** — Document OpenAI integration, the `openai_compatible` system supporting 150+ providers, static model lists, the Codex OAuth plugin with token persistence, DigitalOcean/Exolab, and GrokAI search grounding.
- **[Anthropic Integration](#4.4)** — Document Anthropic Claude integration, message normalization, role alternation, citation handling, beta headers, sampling parameter guards, OAuth, and the Claude Code CLI plugin.
- **[Gemini and Vertex AI Integration](#4.5)** — Document Google Gemini integration, Vertex AI multi-model support (Claude via Vertex), and TTS/voice capabilities.
- **[Azure, Ollama, Bedrock, and Other Providers](#4.6)** — Document AWS Bedrock (3-tier auth, Guardrails), Azure, Azure AI Gateway, Ollama, LMStudio, Perplexity, and Copilot integrations.
- **[Chat Processing and Message Flow](#4.7)** — Explain the `Chatter` component, `BuildSession`, message normalization, domain types (`ChatRequest`, `ChatOptions`, `StreamUpdate`), and the flow from input to AI response.
- **[Advanced Model Features](#4.8)** — Document streaming with `StreamUpdate`/`UsageMetadata`, thinking levels, web search, image generation, audio transcription, and TTS.

Sources: [internal/plugins/ai/vendors.go:23-44](), [internal/plugins/ai/vendors_test.go:13-34]()

---

