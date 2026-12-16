<!-- source: DeepWiki mcp.deepwiki.com · repo hsliuping/TradingAgents-CN · page 8 LLM Integration · fetched 2026-11-12 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/constants/model_capabilities.py](app/constants/model_capabilities.py)
- [app/core/unified_config.py](app/core/unified_config.py)
- [app/services/model_capability_service.py](app/services/model_capability_service.py)
- [core/llm/providers/anthropic.py](core/llm/providers/anthropic.py)
- [core/llm/providers/google.py](core/llm/providers/google.py)
- [core/llm/providers/openai_compat.py](core/llm/providers/openai_compat.py)
- [tradingagents/llm_adapters/dashscope_openai_adapter.py](tradingagents/llm_adapters/dashscope_openai_adapter.py)
- [tradingagents/llm_adapters/google_openai_adapter.py](tradingagents/llm_adapters/google_openai_adapter.py)
- [tradingagents/llm_adapters/openai_compatible_base.py](tradingagents/llm_adapters/openai_compatible_base.py)

</details>



This page provides an overview of the Large Language Model (LLM) integration architecture in TradingAgents-CN. The system provides a unified abstraction layer, multi-provider adapters, capability-based model selection, secure API key management, tool-call normalization, and token/cost tracking. All LLM operations span across `core/llm/` and `tradingagents/llm_adapters/`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace ["Natural Language Space"]"
        UserReq["User Analysis Request"]
        AgentTask["Multi-Agent Workflow"]
    end

    subgraph "CodeEntitySpace ["Code Entity Space"]"
        ModelCapSvc["ModelCapabilityService<br/>app/services/model_capability_service.py"]
        UnifiedConfig["UnifiedConfigManager<br/>app/core/unified_config.py"]
        OpenAICompat["OpenAICompatAdapter<br/>core/llm/providers/openai_compat.py"]
        DashScopeAdapter["ChatDashScopeOpenAI<br/>tradingagents/llm_adapters/dashscope_openai_adapter.py"]
        GoogleAdapter["ChatGoogleOpenAI<br/>tradingagents/llm_adapters/google_openai_adapter.py"]
    end

    UserReq --> UnifiedConfig
    AgentTask --> ModelCapSvc
    ModelCapSvc --> OpenAICompat
    UnifiedConfig --> OpenAICompat
    OpenAICompat --> DashScopeAdapter
    OpenAICompat --> GoogleAdapter

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: [app/services/model_capability_service.py:1-432](), [core/llm/providers/openai_compat.py:1-327](), [tradingagents/llm_adapters/dashscope_openai_adapter.py:1-403]()

---

## 8.1 Supported Providers

The platform integrates multiple commercial and open-source LLM providers through dedicated adapter classes. Standardized OpenAI-compatible providers share a common base implementation in `tradingagents/llm_adapters/openai_compatible_base.py` and `core/llm/providers/openai_compat.py`. Specialized providers like Google Gemini and Anthropic Claude implement custom message and tool-call translations in `core/llm/providers/google.py` and `core/llm/providers/anthropic.py`.

For details, see [Supported Providers](#8.1).

```mermaid
graph TD
    subgraph "ProviderAbstractions ["Provider Abstractions"]"
        Base["BaseAdapter<br/>core/llm/providers/base.py"]
        OpenAICompatBase["OpenAICompatibleBase<br/>tradingagents/llm_adapters/openai_compatible_base.py"]
    end

    subgraph "ProviderImplementations ["Provider Implementations"]"
        OpenAIAdapter["OpenAICompatAdapter<br/>core/llm/providers/openai_compat.py"]
        DashScope["ChatDashScopeOpenAI<br/>tradingagents/llm_adapters/dashscope_openai_adapter.py"]
        Google["ChatGoogleOpenAI<br/>tradingagents/llm_adapters/google_openai_adapter.py"]
        Anthropic["AnthropicAdapter<br/>core/llm/providers/anthropic.py"]
    end

    Base --> OpenAIAdapter
    Base --> Google
    Base --> Anthropic
    OpenAICompatBase --> DashScope

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: [core/llm/providers/base.py:1-143](), [tradingagents/llm_adapters/openai_compatible_base.py:1-193](), [core/llm/providers/openai_compat.py:1-45](), [core/llm/providers/google.py:30-45](), [core/llm/providers/anthropic.py:21-25]()

---

## 8.2 Model Selection Strategy

Model selection is managed via `ModelCapabilityService` and metadata defined in `app/constants/model_capabilities.py`. Models are categorized by capability levels (1 to 5), suitable roles (`quick_analysis` vs `deep_analysis`), and supported features such as `tool_calling` or `reasoning`. Analysis tasks automatically match required depths (`快速`, `基础`, `标准`, `深度`, `全面`) with the appropriate model tier.

For details, see [Model Selection Strategy](#8.2).

Sources: [app/services/model_capability_service.py:1-112](), [app/constants/model_capabilities.py:1-90]()

---

## 8.3 API Key Management and Testing

API keys are resolved using a strict priority sequence: database-stored configuration overrides environment variables, which in turn override local defaults. The system validates keys using helper utilities and exposes endpoints in `app/routers/config.py` to test provider connectivity and retrieve available model catalogs.

For details, see [API Key Management and Testing](#8.3).

Sources: [app/core/unified_config.py:1-197](), [app/services/config_service.py:878-1008]()

---

## 8.4 Tool Calling and Provider Quirks

Different LLM providers handle function calling and argument serialization differently. The codebase implements normalization logic (`_normalize_tool_call_arguments` in `ChatDashScopeOpenAI`, `GoogleToolCallHandler`, and custom payload adapters) to prevent tool-call loops, repair malformed JSON arguments, and handle model-specific pre-fetch workarounds.

For details, see [Tool Calling and Provider Quirks](#8.4).

Sources: [tradingagents/llm_adapters/dashscope_openai_adapter.py:30-87](), [tradingagents/llm_adapters/google_openai_adapter.py:21-160]()

---

## 8.5 Token Usage and Cost Tracking

Token consumption and financial costs are tracked globally through `TokenTracker` instances integrated into model generation loops. Usage statistics are recorded per request, combined with pricing configurations (`input_price_per_1k` and `output_price_per_1k`), and exposed via usage statistics services and API endpoints.

For details, see [Token Usage and Cost Tracking](#8.5).

Sources: [tradingagents/llm_adapters/openai_compatible_base.py:184-193](), [app/core/unified_config.py:60-65]()

---

