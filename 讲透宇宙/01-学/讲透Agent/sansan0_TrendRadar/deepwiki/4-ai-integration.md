<!-- source: DeepWiki mcp.deepwiki.com · repo sansan0/TrendRadar · page 4 AI Integration · fetched 2026-11-13 -->

# AI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trendradar/ai/__init__.py](trendradar/ai/__init__.py)
- [trendradar/ai/analyzer.py](trendradar/ai/analyzer.py)
- [trendradar/ai/formatter.py](trendradar/ai/formatter.py)

</details>



## Purpose and Scope

This document serves as the parent overview for TrendRadar's AI-powered capabilities, including news analysis, translation, model configuration via LiteLLM, and smart filtering. TrendRadar leverages large language models to extract structured insights, translate reports, and filter news items based on user-defined interests.

Because this is a parent page, it provides a high-level architectural view of how the AI subsystems interact with the core application. For detailed implementation guides, configuration parameters, and prompt customizations, please refer to the child pages:
- [AI Analysis Push](#4.1)
- [AI Translation](#4.2)
- [AI Provider Configuration](#4.3)
- [AI Smart Filtering](#4.4)

---

## Shared AI Architecture and Model Gateway

TrendRadar uses a unified AI gateway built around LiteLLM (`AIClient` [trendradar/ai/client.py:15-121]()). This allows the system to seamlessly communicate with over 100 LLM providers (OpenAI, DeepSeek, Anthropic, Ollama, etc.) using a single configuration schema defined in `config.yaml` and loaded via `_load_ai_config()` [trendradar/core/loader.py:261-282]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserConfig["User Configuration\nconfig.yaml / ai section"]
        EnvVars["Environment Variables\nAI_API_KEY / AI_MODEL"]
    end

    subgraph "Code Entity Space"
        Loader["_load_ai_config()\ntrendradar/core/loader.py:261"]
        Client["AIClient\ntrendradar/ai/client.py:15"]
        Analyzer["AIAnalyzer\ntrendradar/ai/analyzer.py:75"]
        Translator["AITranslator\ntrendradar/ai/translator.py"]
        Filter["AIFilterPipeline\ntrendradar/ai/filter_pipeline.py:10"]
        LiteLLM["litellm.completion()"]
    end

    UserConfig --> Loader
    EnvVars --> Loader
    Loader --> Client
    Client --> Analyzer
    Client --> Translator
    Client --> Filter
    Analyzer --> LiteLLM
    Translator --> LiteLLM
    Filter --> LiteLLM
```

**Diagram: Unified AI Gateway Architecture**

Sources: [trendradar/core/loader.py:261-282](), [trendradar/ai/client.py:15-121](), [trendradar/ai/analyzer.py:75-115]()

---

## 4.1 AI Analysis Push

The AI analysis subsystem processes collected hotlists and RSS feeds to generate synthesized intelligence reports. Managed by `AIAnalyzer` [trendradar/ai/analyzer.py:75](), it constructs prompts using templates (such as `ai_analysis_prompt.txt`), sends requests through the `AIClient` [trendradar/ai/client.py:15](), and parses the output into structured sections like core trends, controversy, weak signals, and strategy recommendations (`AIAnalysisResult` [trendradar/ai/analyzer.py:34-64]()).

Formatted outputs are rendered for various notification channels using specialized formatters in `trendradar/ai/formatter.py`. For details on quotas, prompt customization, and output rendering, see [AI Analysis Push](#4.1).

Sources: [trendradar/ai/analyzer.py:34-115](), [trendradar/ai/formatter.py:1-20]()

---

## 4.2 AI Translation

TrendRadar provides built-in translation capabilities via `AITranslator` [trendradar/ai/translator.py]() to convert aggregated news titles, summaries, and entire report blocks into target languages (e.g., English, Traditional Chinese). It batches items to optimize token usage and respects custom prompt directives to preserve technical terms and markdown structure.

For details on language configuration, prompt templates, and batch processing behavior, see [AI Translation](#4.2).

Sources: [trendradar/ai/translator.py:1-50]()

---

## 4.3 AI Provider Configuration

Configuring AI backends is centralized under the `ai` block in `config.yaml`. The system supports custom API base endpoints (`api_base`), timeout values, maximum token limits, and robust fallback chains (`fallback_models`) handled directly by `AIClient` [trendradar/ai/client.py:15-121]().

For a complete guide to configuring model names (e.g., `deepseek/deepseek-chat`), API keys, and endpoints across different providers, see [AI Provider Configuration](#4.3).

Sources: [trendradar/ai/client.py:15-121](), [trendradar/core/loader.py:261-282]()

---

## 4.4 AI Smart Filtering

Beyond simple keyword matching, TrendRadar features an AI smart filtering pipeline (`AIFilterPipeline` [trendradar/ai/filter_pipeline.py:10]()). This pipeline evaluates incoming news against user-defined interest profiles stored in `ai_interests.txt`, extracts semantic tags, scores relevance, and automatically falls back to standard keyword filters if the LLM service is unavailable or rate-limited.

For details on interest file configuration, scoring thresholds, and the fallback mechanism, see [AI Smart Filtering](#4.4).

Sources: [trendradar/ai/filter_pipeline.py:1-40]()

---

