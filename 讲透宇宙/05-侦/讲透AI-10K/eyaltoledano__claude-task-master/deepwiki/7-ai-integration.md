<!-- source: DeepWiki mcp.deepwiki.com · repo eyaltoledano/claude-task-master · page 7 AI Integration · fetched 2026-11-19 -->

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp-server/src/core/direct-functions/models.js](mcp-server/src/core/direct-functions/models.js)
- [mcp-server/src/tools/models.js](mcp-server/src/tools/models.js)
- [scripts/modules/ai-services-unified.js](scripts/modules/ai-services-unified.js)
- [scripts/modules/config-manager.js](scripts/modules/config-manager.js)
- [scripts/modules/supported-models.json](scripts/modules/supported-models.json)
- [scripts/modules/task-manager/is-task-dependent.js](scripts/modules/task-manager/is-task-dependent.js)
- [scripts/modules/task-manager/models.js](scripts/modules/task-manager/models.js)
- [src/ai-providers/anthropic.js](src/ai-providers/anthropic.js)
- [src/ai-providers/azure.js](src/ai-providers/azure.js)
- [src/ai-providers/bedrock.js](src/ai-providers/bedrock.js)
- [src/ai-providers/google-vertex.js](src/ai-providers/google-vertex.js)
- [src/ai-providers/google.js](src/ai-providers/google.js)
- [src/ai-providers/index.js](src/ai-providers/index.js)
- [src/ai-providers/openai.js](src/ai-providers/openai.js)
- [src/ai-providers/openrouter.js](src/ai-providers/openrouter.js)
- [src/ai-providers/perplexity.js](src/ai-providers/perplexity.js)
- [src/ai-providers/xai.js](src/ai-providers/xai.js)
- [tests/unit/ai-services-unified.test.js](tests/unit/ai-services-unified.test.js)

</details>



Task Master integrates with 20+ AI providers through a unified service layer that abstracts the Vercel AI SDK and custom CLI-based providers. The system employs a three-tier architecture consisting of a configuration layer (`.taskmaster/config.json`), a centralized service layer (`ai-services-unified.js`), and a provider implementation layer (`BaseAIProvider`). It supports role-based model selection (main, research, fallback), automatic failover with exponential backoff, and precise cost tracking via model metadata.

**Key Capabilities:**
- **Role-Based Model Assignment**: Independent configuration for primary tasks, research-backed operations, and automatic failover.
- **Unified Provider Abstraction**: A single interface for 20+ providers, including Anthropic, OpenAI, Google, Perplexity, and local models via Ollama.
- **Automatic Failover**: Robust retry logic with exponential backoff (MAX_RETRIES=2), followed by automatic role sequence fallback.
- **Cost Tracking**: Real-time cost calculation using token counts and pricing metadata from `supported-models.json`.
- **Streaming Support**: Real-time text and object generation for interactive CLI and IDE experiences.

**Related Documentation:**
- [AI Provider Configuration](#7.1) — API key management, provider-specific settings, and base URL configuration.
- [Supported Models and Providers](#7.2) — Complete catalog of 20+ providers with model IDs, costs, and SWE benchmark scores.
- [AI Service Architecture](#7.3) — Service layer internals, retry logic, fallback sequences, and telemetry.
- [Research Mode](#7.4) — Perplexity and web-enabled model integration for real-time information.
- [Model Selection and Fallback](#7.5) — Detail role-based selection logic and automatic fallback behavior.
- [Claude Code and Gemini CLI Providers](#7.6) — Custom AI providers leveraging local CLI tools for deep codebase context.

## Architecture Overview

The AI integration system separates concerns into three distinct layers to ensure provider flexibility and operational reliability.

### Configuration Layer
Managed by `config-manager.js` ([scripts/modules/config-manager.js:1-1000]()), this layer handles:
- **Project Configuration**: Loading `.taskmaster/config.json` via `_loadAndValidateConfig()` ([scripts/modules/config-manager.js:101-263]()).
- **Role Resolution**: Determining the active provider and model for `main` ([scripts/modules/config-manager.js:538-540]()), `research` ([scripts/modules/config-manager.js:556-558]()), and `fallback` ([scripts/modules/config-manager.js:600-606]()) roles.
- **Model Metadata**: Accessing `MODEL_MAP` (from `supported-models.json`) for `cost_per_1m_tokens`, `max_tokens`, and `swe_score` ([scripts/modules/supported-models.json:1-1250]()).
- **Environment Resolution**: Resolving API keys across `process.env`, session contexts, and `.env` files via `resolveEnvVariable()` ([scripts/modules/utils.js:100-200]()).

### Service Layer
The `ai-services-unified.js` module ([scripts/modules/ai-services-unified.js:1-800]()) acts as the central orchestrator:
- **Unified APIs**: Providing `generateTextService()` ([scripts/modules/ai-services-unified.js:404-466]()) and `generateObjectService()` ([scripts/modules/ai-services-unified.js:554-650]()).
- **Resilience**: Implementing `_attemptProviderCallWithRetries()` with exponential backoff (1s, 2s, 4s) ([scripts/modules/ai-services-unified.js:420-477]()).
- **Role Sequence**: Managing the fallback chain (e.g., if `main` fails, try `fallback`, then `research`) via `_unifiedServiceRunner()` ([scripts/modules/ai-services-unified.js:494-800]()).
- **Cost Calculation**: Computing operation costs using `_calculateCost()` ([scripts/modules/ai-services-unified.js:169-174]()).

### Provider Layer
Located in `src/ai-providers/`, this layer implements the `BaseAIProvider` interface ([src/ai-providers/base-provider.js:19-270]()):
- **Singleton Registry**: The `PROVIDERS` object holds instances for all 20+ supported providers ([scripts/modules/ai-services-unified.js:63-88]()).
- **Provider Logic**: Each class (e.g., `AnthropicAIProvider`, `OpenAIProvider`) implements `getClient()`, `getRequiredApiKeyName()`, and specific handling for streaming or JSON repair.

### System Architecture Diagram

This diagram bridges the Natural Language Space (User Commands) to the Code Entity Space (Service and Provider classes).

```mermaid
graph TB
    subgraph "Command Space (Natural Language)"
        PRD["parse-prd command"]
        EXP["expand-task command"]
        RES["research command"]
        LOOP["loop command"]
    end

    subgraph "Service Space (Code Entities)"
        UnifiedRunner["_unifiedServiceRunner()<br/>[scripts/modules/ai-services-unified.js:494-800]"]
        GenText["generateTextService()<br/>[scripts/modules/ai-services-unified.js:404-466]"]
        GenObj["generateObjectService()<br/>[scripts/modules/ai-services-unified.js:554-650]"]
        RetryLogic["_attemptProviderCallWithRetries()<br/>[scripts/modules/ai-services-unified.js:420-477]"]
    end

    subgraph "Provider Space (Code Entities)"
        Registry["ProviderRegistry / PROVIDERS<br/>[scripts/modules/ai-services-unified.js:63-88]"]
        Base["BaseAIProvider<br/>[src/ai-providers/base-provider.js]"]
        Anthro["AnthropicAIProvider<br/>[src/ai-providers/anthropic.js]"]
        OpenAI["OpenAIProvider<br/>[src/ai-providers/openai.js]"]
        Perplex["PerplexityAIProvider<br/>[src/ai-providers/perplexity.js]"]
        ClaudeCode["ClaudeCodeProvider<br/>[src/ai-providers/claude-code.js]"]
    end

    PRD --> GenObj
    EXP --> GenObj
    RES --> GenText
    LOOP --> GenText

    GenText --> UnifiedRunner
    GenObj --> UnifiedRunner
    UnifiedRunner --> RetryLogic

    RetryLogic --> Registry
    Registry --> Anthro
    Registry --> OpenAI
    Registry --> Perplex
    Registry --> ClaudeCode
    Anthro --|> Base
    OpenAI --|> Base
    Perplex --|> Base
    ClaudeCode --|> Base
```

**Sources:** [scripts/modules/ai-services-unified.js:63-800](), [scripts/modules/config-manager.js:1-1000](), [src/ai-providers/base-provider.js:19-270]()

## Role-Based Model Assignment

The system assigns models to three operational roles, each optimized for specific performance or cost profiles.

| Role | Purpose | Typical Provider | Configuration Key |
| :--- | :--- | :--- | :--- |
| **Main** | Primary task generation and reasoning | `anthropic` / `claude-3-7-sonnet` | `models.main` |
| **Research** | Web search and fresh info retrieval | `perplexity` / `sonar` | `models.research` |
| **Fallback** | Redundancy for service interruptions | `openai` / `gpt-4o` | `models.fallback` |

### Model Selection Flow

When a command requests an AI operation, the system resolves the model using the following logic:

```mermaid
sequenceDiagram
    participant Cmd as Command (e.g. parse-prd)
    participant Config as config-manager.js
    participant Service as ai-services-unified.js
    participant Provider as Provider Implementation

    Cmd->>Service: generateObjectService({ role: 'main' })
    Service->>Config: getMainProvider(projectRoot)
    Config-->>Service: "anthropic"
    Service->>Config: getParametersForRole('main')
    Config-->>Service: { modelId: "claude-3-7-sonnet", maxTokens: 64000 }
    Service->>Provider: AnthropicAIProvider.generateObject()
    Provider-->>Service: { object, usage }
    Service-->>Cmd: { object, usage, cost }
```

**Sources:** [scripts/modules/config-manager.js:538-793](), [scripts/modules/ai-services-unified.js:315-333](), [scripts/modules/task-manager/models.js:180-216]()

## Provider System

Task Master supports 20+ providers categorized by their connectivity and specialized capabilities.

### Provider Categories
1.  **Direct Cloud Providers**: `anthropic`, `openai`, `google`, `xai`, `groq`, `perplexity`, `zai`.
2.  **Custom Cloud Infrastructure**: `azure` ([src/ai-providers/azure.js]()), `vertex` ([src/ai-providers/google-vertex.js]()), `bedrock` ([src/ai-providers/bedrock.js]()).
3.  **Local & Aggregators**: `ollama`, `lmstudio`, `openrouter` ([src/ai-providers/openrouter.js]()), `openai-compatible`.
4.  **CLI-Based Agents**: `claude-code`, `gemini-cli`, `grok-cli`, `codex-cli`. These leverage local CLI tools to provide deeper codebase context.
5.  **MCP Sampling**: The `mcp` provider delegates generation to the host IDE (e.g., Cursor, Windsurf) via the MCP protocol.

### Provider Interface
All providers inherit from `BaseAIProvider` and must implement `getClient(params)` ([src/ai-providers/base-provider.js:31]()). This ensures a consistent interface for the service layer regardless of whether the provider uses a REST API or a local CLI process.

**Sources:** [scripts/modules/ai-services-unified.js:63-88](), [src/ai-providers/index.js:1-60](), [scripts/modules/supported-models.json:1-1250]()

## Cost and Telemetry

The system tracks token usage and calculates costs for every request.

- **Pricing Data**: Sourced from `supported-models.json` ([scripts/modules/supported-models.json:6-9]()).
- **Calculation**: Performed in `_calculateCost()` ([scripts/modules/ai-services-unified.js:169-174]()) using the formula: `((inputTokens / 1M) * inputCost) + ((outputTokens / 1M) * outputCost)`.
- **Reporting**: Costs are returned in the standard response object and can be logged for project budget tracking.

**Sources:** [scripts/modules/ai-services-unified.js:108-174](), [scripts/modules/supported-models.json:1-1250]()

## Resilience and Fallback

To ensure workflow continuity, the system handles errors at multiple levels:

1.  **Retryable Error Detection**: `isRetryableError()` identifies transient failures like rate limits (429) or server overloads (503) ([scripts/modules/ai-services-unified.js:249-260]()).
2.  **Exponential Backoff**: Retries occur with increasing delays (1s, 2s, 4s) ([scripts/modules/ai-services-unified.js:420-477]()).
3.  **Role Sequence Fallback**: If a role's primary model fails after retries, the system automatically tries the next role in the sequence: `['main', 'fallback', 'research']` ([scripts/modules/ai-services-unified.js:523-537]()).

**Sources:** [scripts/modules/ai-services-unified.js:245-260](), [scripts/modules/ai-services-unified.js:420-477](), [scripts/modules/ai-services-unified.js:523-537]()

---

