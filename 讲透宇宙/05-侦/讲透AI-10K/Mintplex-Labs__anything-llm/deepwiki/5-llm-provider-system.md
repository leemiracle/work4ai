<!-- source: DeepWiki mcp.deepwiki.com · repo Mintplex-Labs/anything-llm · page 5 LLM Provider System · fetched 2026-11-19 -->

# LLM Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/LLMSelection/AnthropicAiOptions/index.jsx](frontend/src/components/LLMSelection/AnthropicAiOptions/index.jsx)
- [frontend/src/components/LLMSelection/GeminiLLMOptions/index.jsx](frontend/src/components/LLMSelection/GeminiLLMOptions/index.jsx)
- [frontend/src/hooks/useGetProvidersModels.js](frontend/src/hooks/useGetProvidersModels.js)
- [server/utils/AiProviders/anthropic/index.js](server/utils/AiProviders/anthropic/index.js)
- [server/utils/AiProviders/azureOpenAi/index.js](server/utils/AiProviders/azureOpenAi/index.js)
- [server/utils/AiProviders/gemini/index.js](server/utils/AiProviders/gemini/index.js)
- [server/utils/AiProviders/lmStudio/index.js](server/utils/AiProviders/lmStudio/index.js)
- [server/utils/AiProviders/localAi/index.js](server/utils/AiProviders/localAi/index.js)
- [server/utils/AiProviders/ollama/index.js](server/utils/AiProviders/ollama/index.js)
- [server/utils/AiProviders/openAi/index.js](server/utils/AiProviders/openAi/index.js)
- [server/utils/AiProviders/togetherAi/index.js](server/utils/AiProviders/togetherAi/index.js)
- [server/utils/agents/aibitat/providers/lmstudio.js](server/utils/agents/aibitat/providers/lmstudio.js)
- [server/utils/agents/aibitat/providers/localai.js](server/utils/agents/aibitat/providers/localai.js)
- [server/utils/agents/aibitat/providers/ollama.js](server/utils/agents/aibitat/providers/ollama.js)

</details>



The LLM Provider System is the parent subsystem responsible for abstracting and managing integrations with 40+ different Large Language Model providers [server/utils/AiProviders/ollama/index.js:22-49](), [server/utils/AiProviders/openAi/index.js:22-43](). It provides a unified interface for chat completion, streaming, token management, model routing, and dynamic model discovery.

As a parent section, this page outlines the high-level architecture. For deep technical details, refer to the following child pages:
- [Provider Architecture](#5.1) — Base interfaces, completion methods, token counting, and instantiation.
- [Supported Providers](#5.2) — Inventory of 40+ provider integrations and configurations.
- [Model Discovery and Management](#5.3) — Custom model fetching, caching, and context window eager loading.
- [Model Router](#5.4) — Dynamic routing, sticky TTL caching, and rules evaluation.
- [Adding Custom Providers](#5.5) — Implementation guide for custom LLM and agent providers.

---

## 5.1 Provider Architecture

All LLM integrations conform to a standardized architecture pattern implemented across various provider classes (e.g., `OpenAiLLM`, `OllamaAILLM`, `AnthropicLLM`, `GeminiLLM`) [server/utils/AiProviders/ollama/index.js:22](), [server/utils/AiProviders/openAi/index.js:22](), [server/utils/AiProviders/anthropic/index.js:19](), [server/utils/AiProviders/gemini/index.js:34](). These classes encapsulate API clients, handle prompt construction (`constructPrompt`), manage token context window limits, and execute synchronous or streaming completions (`getChatCompletion`, `streamGetChatCompletion`) [server/utils/AiProviders/openAi/index.js:116-135,167-215]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        Ollama["OllamaAILLM<br/>server/utils/AiProviders/ollama/index.js"]
        OpenAI["OpenAiLLM<br/>server/utils/AiProviders/openAi/index.js"]
        Anthropic["AnthropicLLM<br/>server/utils/AiProviders/anthropic/index.js"]
        Gemini["GeminiLLM<br/>server/utils/AiProviders/gemini/index.js"]
        BaseProvider["Unified Interface<br/>- getChatCompletion()<br/>- streamGetChatCompletion()<br/>- constructPrompt()"]
    end

    Ollama -.-> BaseProvider
    OpenAI -.-> BaseProvider
    Anthropic -.-> BaseProvider
    Gemini -.-> BaseProvider
```
*Sources: [server/utils/AiProviders/ollama/index.js:22-49](), [server/utils/AiProviders/openAi/index.js:22-43](), [server/utils/AiProviders/anthropic/index.js:19-62](), [server/utils/AiProviders/gemini/index.js:34-77]()*

For detailed breakdowns of common methods, token counting, reasoning effort mapping, and provider instantiation, see [Provider Architecture](#5.1).

---

## 5.2 Supported Providers

AnythingLLM supports over 40 distinct LLM providers spanning cloud APIs (OpenAI, Anthropic, Gemini, Azure OpenAI, AWS Bedrock, OpenRouter, Groq, XAI, TogetherAI) and local/self-hosted engines (Ollama, LM Studio, LocalAI, TogetherAI, Lemonade) [frontend/src/hooks/useGetProvidersModels.js:5-31](). Each provider handles authentication requirements, multimodal attachments (images/vision), and API-specific formatting constraints.

For the complete list of supported providers, capability matrices, and configuration requirements, see [Supported Providers](#5.2).

---

## 5.3 Model Discovery and Management

To support dynamic model selection in the UI, the system uses model discovery utilities (`customModels`) and caching layers (`ContextWindowCache`) [server/utils/AiProviders/ollama/index.js:96-122](), [server/utils/AiProviders/localAi/index.js:57-62](). The frontend consumes these capabilities via hooks like `useGetProviderModels` to populate dropdown inventories, group models by organization (e.g., TogetherAI, OpenRouter, Fireworks), and detect downloaded local models [frontend/src/hooks/useGetProvidersModels.js:33-93]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        UIHook["useGetProviderModels()<br/>frontend/src/hooks/useGetProvidersModels.js"]
        SysModel["System.customModels()<br/>frontend/src/models/system.js"]
        Cache["ContextWindowCache<br/>server/utils/helpers/contextWindowCache.js"]
    end

    UIHook --> SysModel
    SysModel --> Cache
```
*Sources: [frontend/src/hooks/useGetProvidersModels.js:53-93](), [server/utils/AiProviders/ollama/index.js:96-122]()*

For details on custom model fetching, static fallbacks, and context window eager loading, see [Model Discovery and Management](#5.3).

---

## 5.4 Model Router

Dynamic LLM routing is handled via `AnythingLLMModelRouter` and `ModelRouterService`, allowing administrators to define rules for routing prompts to different models based on context, workspace rules, or agent requirements. This includes sticky routing with TTL caching, classifier plugins, and settings UI controls.

For architecture details, rule evaluation, and settings integration, see [Model Router](#5.4).

---

## 5.5 Adding Custom Providers

Extending AnythingLLM with a new LLM provider requires implementing the standard provider interface methods (`getChatCompletion`, `streamGetChatCompletion`, `constructPrompt`, `promptWindowLimit`) along with their agent provider counterparts (such as `OllamaProvider` or `LMStudioProvider` in `server/utils/agents/aibitat/providers/`) supporting tool-calling and reasoning parameters [server/utils/agents/aibitat/providers/ollama.js:19-77](), [server/utils/agents/aibitat/providers/lmstudio.js:22-76]().

For a step-by-step implementation guide, see [Adding Custom Providers](#5.5).

---

