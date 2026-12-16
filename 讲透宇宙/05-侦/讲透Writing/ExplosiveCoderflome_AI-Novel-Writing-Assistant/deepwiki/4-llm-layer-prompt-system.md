<!-- source: DeepWiki mcp.deepwiki.com · repo ExplosiveCoderflome/AI-Novel-Writing-Assistant · page 4 LLM Layer & Prompt System · fetched 2026-11-12 -->

# LLM Layer & Prompt System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- server/src/llm/capabilities.ts
- server/src/llm/connectivity.ts
- server/src/llm/factory.ts
- server/src/llm/modelRouter.ts
- server/src/llm/providers.ts
- server/src/llm/structuredInvoke.ts
- server/src/llm/structuredOutput.ts
- server/src/llm/usageTracking.ts
- server/src/prompting/prompts/bookAnalysis/bookAnalysis.prompts.ts
- server/src/prompting/prompts/novel/directorPlanning.prompts.ts
- server/src/routes/chat.ts
- server/src/routes/llm.ts
- server/src/services/bookAnalysis/bookAnalysis.sectionWriter.ts
- server/src/services/bookAnalysis/bookAnalysisSchemas.ts
- server/tests/bookAnalysis.test.js
- server/tests/bookFraming.test.js
- server/tests/directorLlmUsageTracking.test.js
- server/tests/llmProviders.test.js
- server/tests/modelRouter.test.js
- server/tests/novelDirectorSchemas.test.js
- server/tests/structuredInvoke.test.js
- shared/types/llm.ts

</details>



The LLM Layer is the central interface for all generative capabilities within the AI Novel Writing Assistant. It abstracts provider-specific SDKs into a unified interface, implements a robust prompt registry for versioned AI assets, and provides a sophisticated model routing system that selects the best model for specific tasks (e.g., "writer" vs "planner").

## Core Architecture

The system is designed around a factory pattern that resolves configuration from multiple sources: environment variables, database settings, and task-specific overrides.

### LLM Interface & Data Flow
The following diagram illustrates how a request from a service is transformed into a concrete LLM call, incorporating structured output profiles and task-specific routing.

**LLM Resolution Flow**
```mermaid
graph TD
    subgraph "Service Layer"
        Service["StructuredInvoke: runStructuredPrompt"]
    end

    subgraph "LLM Layer (server/src/llm)"
        Factory["factory.ts: getLLM"]
        Router["modelRouter.ts: resolveModel"]
        Profile["structuredOutput.ts: resolveStructuredOutputProfile"]
        Caps["capabilities.ts: getJsonCapability"]
    end

    subgraph "External Providers"
        LangChain["ChatOpenAI (LangChain)"]
        Anthropic["createAnthropicLLM"]
    end

    Service -- "TaskType + Schema" --> Factory
    Factory -- "Lookup Task Defaults" --> Router
    Factory -- "Determine Strategy" --> Profile
    Router -- "Base Config" --> Caps
    Factory -- "Instantiate" --> LangChain
    Factory -- "Instantiate" --> Anthropic
```
Sources: [server/src/llm/factory.ts:197-240](), [server/src/llm/modelRouter.ts:61-146](), [server/src/llm/structuredInvoke.ts:120-162]()

## Subsystem Overviews

### 4.1 LLM Factory & Model Routing
The `getLLM` factory (and its underlying `resolveLLMClientOptions`) is the primary entry point for obtaining a configured model instance [server/src/llm/factory.ts:197](). 

*   **Task Routing**: The `ModelRouteConfig` allows users to map tasks like `planner`, `writer`, or `critical_review` to specific models and temperatures [server/src/llm/modelRouter.ts:30-42](). It handles aliases like `outline_planning` mapping to the `planner` route [server/src/llm/modelRouter.ts:21-28]().
*   **Capability Negotiation**: The system detects if a model supports `json_schema` or `json_object` formats [server/src/llm/capabilities.ts:86-103](). It also handles strict parameter requirements, such as Kimi K2 models requiring a fixed `temperature: 1` [server/src/llm/capabilities.ts:35-45]().
*   **Usage Tracking**: All calls are wrapped with `attachLLMUsageTracking` to record token consumption and associate it with specific `workflowTaskId` or `novelId` via `AsyncLocalStorage` [server/src/llm/usageTracking.ts:180-201]().

For details, see [LLM Factory & Model Routing](#4.1).

### 4.2 Prompt Registry & Structured Output
The application utilizes a `PromptAsset` registry pattern to manage prompts as typed code entities [server/src/prompting/prompts/novel/directorPlanning.prompts.ts:97-102]().

*   **Structured Invoke**: The `structuredInvoke.ts` module provides `invokeStructuredLlmDetailed`, which manages a sequence of strategies (e.g., trying `json_schema` first, then falling back to `prompt_json`) to ensure valid data is returned [server/src/llm/structuredInvoke.ts:88-101]().
*   **JSON Repair**: If an LLM returns truncated or malformed JSON, `parseStructuredLlmRawContentDetailed` attempts automated recovery, including stripping markdown fences and fixing truncated strings [server/src/llm/structuredInvokeParser.ts:150-180]().

**Prompt Asset Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space"
        Asset["directorPlanning.prompts.ts: directorCandidatePrompt"]
        Schema["novelDirectorSchemas.ts: directorCandidateResponseSchema"]
        Parser["structuredInvokeParser.ts: parseStructuredLlmRawContentDetailed"]
    end

    subgraph "Natural Language Space"
        SystemMsg["'You are a book-level planning director...'"]
        OutputRules["'Output strictly valid JSON according to schema...'"]
    end

    Asset -- "render()" --> SystemMsg
    Asset -- "Zod Schema" --> Schema
    Schema -- "Validation" --> Parser
    Parser -- "Extracts" --> OutputRules
```
Sources: [server/src/prompting/prompts/novel/directorPlanning.prompts.ts:114-156](), [server/src/llm/structuredInvokeParser.ts:100-130](), [server/src/services/novel/director/runtime/novelDirectorSchemas.ts:4-7]()

For details, see [Prompt Registry & Structured Output](#4.2).

### 4.3 Provider Settings & Balance Monitoring
The system supports a wide array of providers including DeepSeek, Kimi, SiliconFlow, and custom OpenAI-compatible endpoints [server/src/llm/providers.ts:4-10]().

*   **Secret Management**: API keys and base URLs are managed via `secretStore` and cached in `providerSecrets` within the factory [server/src/llm/factory.ts:153-166]().
*   **Connectivity & Test**: `llmConnectivityService` allows probing both "plain" text and "structured" JSON capabilities for any configured provider [server/src/routes/llm.ts:190-208]().
*   **Fallback Logic**: A dedicated `structured-fallback` setting allows the system to switch to a reliable model (like GPT-4o) if the primary model fails structured output validation [server/src/routes/llm.ts:122-133]().

For details, see [Provider Settings & Balance Monitoring](#4.3).

## Supported Providers & Capability Matrix

| Provider | Default Model | JSON Object | JSON Schema | Reasoning Toggle |
| :--- | :--- | :--- | :--- | :--- |
| **DeepSeek** | `deepseek-chat` | Yes | No | Yes |
| **Kimi** | `moonshot-v1-32k` | Yes (Stable) | No | No |
| **Gemini** | `gemini-1.5-pro` | Yes | Yes | No |
| **GLM** | `glm-4` | Yes | No | No |
| **Anthropic** | `claude-3-5-sonnet` | No | No | No |

Sources: [server/src/llm/capabilities.ts:104-163](), [server/src/llm/structuredOutput.ts:165-194]()

## Task Type Routing

The `TaskType` determines the default temperature and formatting constraints:

| Task Type | Default Temp | Default Provider | Purpose |
| :--- | :--- | :--- | :--- |
| `planner` | 0.3 | DeepSeek | High-level story structure and logic. |
| `writer` | 0.8 | DeepSeek | Creative prose generation and dialogue. |
| `review` | 0.2 | DeepSeek | Quality auditing and consistency checks. |
| `repair` | 0.4 | DeepSeek | Fixing malformed JSON or narrative errors. |
| `critical_review`| 0.1 | DeepSeek | High-precision logical validation. |

Sources: [server/src/llm/modelRouter.ts:61-146]()

---

