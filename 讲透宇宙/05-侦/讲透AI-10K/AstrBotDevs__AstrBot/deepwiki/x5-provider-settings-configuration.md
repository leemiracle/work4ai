<!-- source: DeepWiki mcp.deepwiki.com · repo AstrBotDevs/AstrBot · extra page Provider Settings Configuration · fetched 2026-11-19 -->

# Provider Settings Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [astrbot/cli/__init__.py](astrbot/cli/__init__.py)
- [astrbot/core/config/default.py](astrbot/core/config/default.py)
- [changelogs/v4.24.5.md](changelogs/v4.24.5.md)
- [changelogs/v4.25.0.md](changelogs/v4.25.0.md)
- [changelogs/v4.25.1.md](changelogs/v4.25.1.md)
- [changelogs/v4.25.2.md](changelogs/v4.25.2.md)
- [changelogs/v4.25.3.md](changelogs/v4.25.3.md)
- [changelogs/v4.9.1.md](changelogs/v4.9.1.md)
- [changelogs/v4.9.2.md](changelogs/v4.9.2.md)
- [dashboard/src/components/provider/ProviderChatCompletionPanel.vue](dashboard/src/components/provider/ProviderChatCompletionPanel.vue)
- [dashboard/src/components/provider/ProviderSourcesPanel.vue](dashboard/src/components/provider/ProviderSourcesPanel.vue)
- [dashboard/src/components/shared/ItemCard.vue](dashboard/src/components/shared/ItemCard.vue)
- [dashboard/src/composables/useProviderSources.ts](dashboard/src/composables/useProviderSources.ts)
- [dashboard/src/i18n/locales/en-US/features/provider.json](dashboard/src/i18n/locales/en-US/features/provider.json)
- [dashboard/src/i18n/locales/ru-RU/features/provider.json](dashboard/src/i18n/locales/ru-RU/features/provider.json)
- [dashboard/src/i18n/locales/zh-CN/features/provider.json](dashboard/src/i18n/locales/zh-CN/features/provider.json)
- [dashboard/src/scss/_override.scss](dashboard/src/scss/_override.scss)
- [dashboard/src/utils/providerUtils.js](dashboard/src/utils/providerUtils.js)
- [dashboard/src/views/ProviderPage.vue](dashboard/src/views/ProviderPage.vue)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document covers the provider configuration system in AstrBot, which manages AI service providers including LLM chat completion, agent runners, speech-to-text (STT), text-to-speech (TTS), embedding, and rerank services. The configuration system consists of three main components:

1. **Provider Sources** (`provider_sources` array): API credentials, proxy settings, and endpoints for AI services `[astrbot/core/config/default.py:109-109]()`.
2. **Provider Instances** (`provider` array): Specific model configurations that reference provider sources `[astrbot/core/config/default.py:110-110]()`.
3. **Provider Settings** (`provider_settings` object): Runtime behavior configuration for model usage, context management, and agent execution `[astrbot/core/config/default.py:111-178]()`.

The provider system is orchestrated by the core management logic and frontend composables, handling instantiation, hot-reloading, session-based provider selection, and provider change notifications `[dashboard/src/composables/useProviderSources.ts:46-70]()`.

Sources: [astrbot/core/config/default.py:109-178](), [dashboard/src/composables/useProviderSources.ts:46-70]()

## Configuration Structure Overview

The provider configuration system is structured within the `DEFAULT_CONFIG` dictionary `[astrbot/core/config/default.py:65-65]()`.

### Diagram: Provider Configuration Hierarchy
```mermaid
graph TB
    subgraph "DEFAULT_CONFIG [astrbot/core/config/default.py]"
        SOURCES["provider_sources: []<br/>API credentials & endpoints"]
        INSTANCES["provider: []<br/>Model instances (LLM/STT/TTS)"]
        
        subgraph "provider_settings: {}"
            CORE["Provider Selection<br/>• enable<br/>• default_image_caption_provider_id<br/>• provider_pool"]
            WEBSEARCH["Web Search<br/>• web_search<br/>• websearch_provider<br/>• websearch_*_key"]
            FILE_EXTRACT["File Extraction<br/>• file_extract.enable<br/>• file_extract.provider"]
            PROACTIVE["Proactive Capability<br/>• proactive_capability.add_cron_tools"]
            COMPUTER_USE["Computer Use<br/>• computer_use_runtime<br/>• computer_use_require_admin"]
            SANDBOX["Sandbox<br/>• sandbox.booter<br/>• sandbox.shipyard_*<br/>• sandbox.cua_*"]
            IMAGE_COMPRESS["Image Compression<br/>• image_compress_enabled<br/>• image_compress_options"]
            OTHER["Other Settings<br/>• wake_prefix<br/>• streaming_response<br/>• show_tool_use_status<br/>• buffer_intermediate_messages<br/>• quoted_message_parser<br/>• unsupported_streaming_strategy<br/>• reachability_check"]
        end
    end

    SOURCES --> INSTANCES
    INSTANCES --> CORE
    CORE --> WEBSEARCH
    CORE --> FILE_EXTRACT
    CORE --> PROACTIVE
    CORE --> COMPUTER_USE
    CORE --> SANDBOX
    CORE --> IMAGE_COMPRESS
    CORE --> OTHER
```

**Provider Configuration Flow:**

1. **Source Definition**: Users define a "Provider Source" containing API keys and base URLs in `provider_sources` `[astrbot/core/config/default.py:109-109]()`.
2. **Model Instance Creation**: Specific model instances are created in the `provider` list, referencing a source by ID `[astrbot/core/config/default.py:110-110]()`.
3. **Management**: The `useProviderSources` composable loads and coordinates these elements for runtime management and dashboard display `[dashboard/src/composables/useProviderSources.ts:46-70]()`.

Sources: [astrbot/core/config/default.py:65-110](), [dashboard/src/composables/useProviderSources.ts:46-70]()

## Provider Sources vs Instances (Two-Tier Configuration)

AstrBot decouples API authentication and endpoint configurations from specific model selections:
- **Provider Sources (`provider_sources`)**: Store service-level properties such as `api_base`, `api_key`, proxy addresses, and template types (e.g., `openai`, `anthropic`, `dashscope`) `[dashboard/src/composables/useProviderSources.ts:86-132]`.
- **Provider Instances (`provider`)**: Reference a `provider_source_id` and specify particular model identifiers (`model`) across multiple categories including `chat_completion`, `speech_to_text`, `text_to_speech`, `embedding`, and `rerank` `[dashboard/src/composables/useProviderSources.ts:86-92]()`.

Sources: [astrbot/core/config/default.py:109-110](), [dashboard/src/composables/useProviderSources.ts:86-132]()

## Provider Selection and Management

### Basic Provider Control

| Setting | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `enable` | `bool` | `True` | Master switch for LLM functionality `[astrbot/core/config/default.py:112-112]()`. |
| `default_image_caption_provider_id` | `string` | `""` | ID of the default provider for image captioning `[astrbot/core/config/default.py:113-113]()`. |
| `provider_pool` | `list` | `["*"]` | Filter list of available provider IDs; `"*"` allows all `[astrbot/core/config/default.py:115-115]()`. |

### Implementation Mapping

The provider system links high-level user requirements to internal configuration keys and dashboard logic. The `ProviderPage.vue` component `[dashboard/src/views/ProviderPage.vue:1-60]()` is central to managing provider sources and instances through the UI. The `useProviderSources` composable `[dashboard/src/composables/useProviderSources.ts:46-46]()` handles the state and logic for provider management.

### Diagram: Provider System Entity Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        USER_REQ[""Configure AI Providers""]
        UI_TAB[""ProviderPage.vue""]
        PROVIDER_TYPE_SELECTION[""Chat Completion, Speech to Text, etc.""]
    end

    subgraph CodeEntitySpace
        DEFAULT_CONFIG_PROVIDER_SOURCES["DEFAULT_CONFIG.provider_sources [astrbot/core/config/default.py:109]"]
        DEFAULT_CONFIG_PROVIDER_INSTANCES["DEFAULT_CONFIG.provider [astrbot/core/config/default.py:110]"]
        PROVIDER_PAGE_VUE["dashboard/src/views/ProviderPage.vue"]
        USE_PROVIDER_SOURCES_COMPOSABLE["useProviderSources() [dashboard/src/composables/useProviderSources.ts:46]"]
        SELECTED_PROVIDER_TYPE_REF["selectedProviderType (ref) [dashboard/src/composables/useProviderSources.ts:60]"]
        PROVIDER_TYPES_COMPUTED["providerTypes (computed) [dashboard/src/composables/useProviderSources.ts:80]"]
        RESOLVE_DEFAULT_TAB_FUNC["resolveDefaultTab() [dashboard/src/composables/useProviderSources.ts:24]"]
        PROVIDER_SOURCES_PANEL_VUE["dashboard/src/components/provider/ProviderSourcesPanel.vue"]
    end

    USER_REQ --> UI_TAB
    UI_TAB --> PROVIDER_PAGE_VUE
    PROVIDER_PAGE_VUE --> USE_PROVIDER_SOURCES_COMPOSABLE
    USE_PROVIDER_SOURCES_COMPOSABLE --> SELECTED_PROVIDER_TYPE_REF
    USE_PROVIDER_SOURCES_COMPOSABLE --> PROVIDER_TYPES_COMPUTED
    SELECTED_PROVIDER_TYPE_REF --> RESOLVE_DEFAULT_TAB_FUNC
    PROVIDER_PAGE_VUE --> PROVIDER_SOURCES_PANEL_VUE
    PROVIDER_SOURCES_PANEL_VUE --> DEFAULT_CONFIG_PROVIDER_SOURCES
    PROVIDER_SOURCES_PANEL_VUE --> DEFAULT_CONFIG_PROVIDER_INSTANCES
    PROVIDER_TYPE_SELECTION --> SELECTED_PROVIDER_TYPE_REF
```

Sources: [astrbot/core/config/default.py:109-115](), [dashboard/src/composables/useProviderSources.ts:24-87](), [dashboard/src/views/ProviderPage.vue:1-60]()

## Context Management

| Setting | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `max_quoted_fallback_images` | `int` | `20` | Maximum number of images to include from quoted messages if the primary image fails `[astrbot/core/config/default.py:137-137]()`. |
| `quoted_message_parser` | `object` | `{...}` | Settings for parsing quoted messages, including depth limits for component chains and forward nodes `[astrbot/core/config/default.py:138-143]()`. |

Sources: [astrbot/core/config/default.py:137-143]()

## Agent, Tool, and Sandbox Configuration

### Agent Runners

AstrBot supports different execution environments for agents via the `agent_runner` configuration `[astrbot/core/config/default.py:179-182]()`.

| Runner Type | Description | Related Settings |
| :--- | :--- | :--- |
| `local` | Internal tool-calling loop managed by AstrBot | `agent_runner.config` `[astrbot/core/config/default.py:181-181]()` |
| Other types (e.g., Dify, Coze, Dashscope) | Delegates to external agent services | Specific provider IDs for each service |

### Sandbox and Computer Use

For code execution and "Computer Use" capabilities, AstrBot integrates with sandbox environments `[astrbot/core/config/default.py:154-172]()`.

### Diagram: Sandbox Execution Configuration Mapping
```mermaid
graph LR
    subgraph NaturalLanguageSpace
        USER_CODE[""Run this python script""]
    end

    subgraph CodeEntitySpace
        COMPUTER_USE_RUNTIME["provider_settings.computer_use_runtime [astrbot/core/config/default.py:154]"]
        SANDBOX_CONFIG["provider_settings.sandbox [astrbot/core/config/default.py:156]"]
        SHIPYARD_NEO_ENDPOINT["sandbox.shipyard_neo_endpoint [astrbot/core/config/default.py:162]"]
        CUA_IMAGE_CONFIG["sandbox.cua_image [astrbot/core/config/default.py:166]"]
    end

    USER_CODE --> COMPUTER_USE_RUNTIME
    COMPUTER_USE_RUNTIME --> SANDBOX_CONFIG
    SANDBOX_CONFIG --> SHIPYARD_NEO_ENDPOINT
    SANDBOX_CONFIG --> CUA_IMAGE_CONFIG
```

* `computer_use_runtime`: Determines the environment for agent actions (`none`, `local`, or `sandbox`) `[astrbot/core/config/default.py:154-154]()`.
* `computer_use_require_admin`: If `True`, computer use requires administrator privileges `[astrbot/core/config/default.py:155-155]()`.
* `sandbox.booter`: Specifies the sandbox bootloader, e.g., `shipyard_neo` `[astrbot/core/config/default.py:157-157]()`.
* `sandbox.shipyard_neo_endpoint`: Endpoint for Shipyard Neo `[astrbot/core/config/default.py:162-162]()`.
* `sandbox.cua_image`: Configures the Computer Use Agent image `[astrbot/core/config/default.py:166-166]()`.

Sources: [astrbot/core/config/default.py:154-182]()

## Specialized Capabilities

### Web Search and File Extraction

* **Web Search**: Supports multiple providers including `tavily`, `bocha`, `brave`, `baidu_app_builder`, `firecrawl`, `exa`, and `anysearch` `[astrbot/core/config/default.py:118-125]()`.
* **File Extraction**: Integrated via `moonshotai` for document processing `[astrbot/core/config/default.py:146-150]()`.

### Safety and Streaming

* **Streaming**: `streaming_response` enables real-time output from the LLM `[astrbot/core/config/default.py:133-133]()`.
* **Show Tool Use Status**: `show_tool_use_status` and `show_tool_call_result` control visibility of agent tool execution `[astrbot/core/config/default.py:134-135]()`.
* **Buffer Intermediate Messages**: `buffer_intermediate_messages` determines if intermediate agent messages are buffered `[astrbot/core/config/default.py:136-136]()`.
* **Unsupported Streaming Strategy**: `unsupported_streaming_strategy` defines how to handle streaming on platforms that don't natively support it, e.g., `realtime_segmenting` `[astrbot/core/config/default.py:144-144]()`.
* **Reachability Check**: `reachability_check` enables checking provider availability `[astrbot/core/config/default.py:145-145]()`.

Sources: [astrbot/core/config/default.py:118-125](), [astrbot/core/config/default.py:133-150]()

---

