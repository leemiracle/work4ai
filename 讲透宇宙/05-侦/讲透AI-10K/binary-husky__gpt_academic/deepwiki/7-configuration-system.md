<!-- source: DeepWiki mcp.deepwiki.com · repo binary-husky/gpt_academic · page 7 Configuration System · fetched 2026-11-19 -->

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.py](config.py)
- [crazy_functional.py](crazy_functional.py)
- [main.py](main.py)
- [requirements.txt](requirements.txt)
- [toolbox.py](toolbox.py)

</details>



This document provides a comprehensive guide to configuring GPT Academic, covering all available configuration parameters, their hierarchy, and usage patterns. Configuration controls everything from LLM provider settings to UI appearance and plugin behavior.

For deployment-specific configuration topics, see [Docker Deployment](#5.2). For development environment setup, see [Development Environment](#5.3). For API key management patterns, see [API Key Management](#8).

## Configuration Hierarchy and Loading

GPT Academic uses a three-tier configuration precedence system that allows flexible customization while maintaining secure defaults.

### Configuration Precedence

```mermaid
graph TD
    ENV["Environment Variables<br/>(Highest Priority)"] --> PRIVATE["config_private.py<br/>(User Overrides)"]
    PRIVATE --> DEFAULT["config.py<br/>(Default Settings)"]
    DEFAULT --> RUNTIME["Runtime Application<br/>(main.py, toolbox.py)"]
    
    ENV --> |"Overrides"| PRIVATE
    PRIVATE --> |"Overrides"| DEFAULT
    DEFAULT --> |"Loads into"| RUNTIME
    
    style ENV fill:#ffebee
    style PRIVATE fill:#f3e5f5
    style DEFAULT fill:#e8f5e8
```

**Configuration Loading Process**

```mermaid
graph LR
    START["Application Start"] --> LOAD_DEFAULT["Load config.py defaults"]
    LOAD_DEFAULT --> CHECK_PRIVATE["Check config_private.py exists"]
    CHECK_PRIVATE --> |"Yes"| LOAD_PRIVATE["Override with config_private.py"]
    CHECK_PRIVATE --> |"No"| CHECK_ENV["Check environment variables"]
    LOAD_PRIVATE --> CHECK_ENV["Check environment variables"]
    CHECK_ENV --> |"Found"| OVERRIDE_ENV["Override with ENV vars"]
    CHECK_ENV --> |"None"| FINAL_CONFIG["Final Configuration"]
    OVERRIDE_ENV --> FINAL_CONFIG["Final Configuration"]
    FINAL_CONFIG --> APP_RUNTIME["Application Runtime"]
```

Sources: [config.py:1-8](), [toolbox.py:16-19]()

## Core Configuration Categories

### LLM Provider Configuration

The system supports multiple LLM providers through a unified configuration interface. Each provider requires specific configuration parameters.

| Provider | Primary Key | Additional Configuration |
|----------|-------------|-------------------------|
| OpenAI | `API_KEY` | `API_ORG`, `API_URL_REDIRECT` |
| Azure OpenAI | `AZURE_API_KEY` | `AZURE_ENDPOINT`, `AZURE_ENGINE`, `AZURE_CFG_ARRAY` |
| Anthropic Claude | `ANTHROPIC_API_KEY` | - |
| Google Gemini | `GEMINI_API_KEY` | - |
| Alibaba Dashscope | `DASHSCOPE_API_KEY` | - |
| DeepSeek | `DEEPSEEK_API_KEY` | - |

**API Key Configuration Pattern**

```mermaid
graph TD
    API_KEYS["API_KEY Configuration"] --> SINGLE["Single Provider<br/>API_KEY = 'sk-xxx'"]
    API_KEYS --> MULTI["Multiple Providers<br/>API_KEY = 'sk-openai,azure-key,anthropic-key'"]
    
    SINGLE --> VALIDATION["key_pattern_manager<br/>select_api_key()"]
    MULTI --> VALIDATION
    
    VALIDATION --> MODEL_MATCH["Match key to llm_model"]
    MODEL_MATCH --> RUNTIME_USE["Runtime LLM Calls"]
    
    AZURE_CFG["AZURE_CFG_ARRAY"] --> DYNAMIC["Dynamic Azure Models"]
    DYNAMIC --> VALIDATION
```

Sources: [config.py:10-11](), [config.py:225-233](), [toolbox.py:22-24]()

### Model Selection and Availability

Model configuration controls which LLM models are available and which is selected by default.

```mermaid
graph LR
    LLM_MODEL["LLM_MODEL<br/>(Default Model)"] --> VALIDATION["Must be in<br/>AVAIL_LLM_MODELS"]
    AVAIL_LLM_MODELS["AVAIL_LLM_MODELS<br/>(Available Models List)"] --> VALIDATION
    VALIDATION --> |"Valid"| UI_DROPDOWN["UI Model Dropdown"]
    VALIDATION --> |"Invalid"| AUTO_ADD["Auto-add to AVAIL_LLM_MODELS"]
    AUTO_ADD --> UI_DROPDOWN
    
    EMBEDDING_MODEL["EMBEDDING_MODEL"] --> EMBED_RUNTIME["Embedding Operations"]
    
    CUSTOM_MODELS["Custom Model Prefixes<br/>one-api-*, vllm-*, ollama-*"] --> AVAIL_LLM_MODELS
```

Sources: [config.py:38-50](), [config.py:52](), [main.py:55]()

### UI and Theming Configuration

The user interface can be extensively customized through configuration parameters.

| Parameter | Purpose | Default | Options |
|-----------|---------|---------|---------|
| `THEME` | Color scheme | "Default" | See `AVAIL_THEMES` |
| `FONT` | Typography | "Theme-Default-Font" | See `AVAIL_FONTS` |
| `LAYOUT` | Window layout | "LEFT-RIGHT" | "LEFT-RIGHT", "TOP-DOWN" |
| `DARK_MODE` | Dark/light mode | `True` | `True`, `False` |
| `CHATBOT_HEIGHT` | Chat window height | 1115 | Integer (pixels) |

**Theme System Architecture**

```mermaid
graph TD
    THEME_CONFIG["THEME Configuration"] --> GRADIO_THEMES["Gradio Hub Themes<br/>AVAIL_THEMES"]
    THEME_CONFIG --> CUSTOM_CSS["Custom CSS<br/>themes/*.css"]
    THEME_CONFIG --> FONT_CONFIG["Font Configuration<br/>AVAIL_FONTS"]
    
    GRADIO_THEMES --> THEME_LOADER["load_dynamic_theme()"]
    CUSTOM_CSS --> THEME_LOADER
    FONT_CONFIG --> THEME_LOADER
    
    THEME_LOADER --> UI_RENDER["gradio.Blocks theme application"]
    
    DARK_MODE["DARK_MODE"] --> JS_TOGGLE["js_code_for_toggle_darkmode"]
    JS_TOGGLE --> UI_RENDER
```

Sources: [config.py:90-118](), [main.py:60-62](), [main.py:267-276]()

### Network and Proxy Configuration

Network configuration manages proxy settings and external service connectivity.

```mermaid
graph LR
    USE_PROXY["USE_PROXY"] --> |"True"| PROXY_CONFIG["proxies dictionary<br/>http/https endpoints"]
    USE_PROXY --> |"False"| DIRECT["proxies = None"]
    
    PROXY_CONFIG --> PROXY_SCOPE["WHEN_TO_USE_PROXY<br/>Selective proxy usage"]
    DIRECT --> NO_PROXY["Direct connections"]
    
    PROXY_SCOPE --> TASKS["ProxyNetworkActivate<br/>Context manager for tasks"]
    TASKS --> |"Connect_OpenAI"| LLM_CALLS["LLM API calls"]
    TASKS --> |"Download_LLM"| MODEL_DL["Model downloads"]
    TASKS --> |"Connect_Grobid"| EXTERNAL_SERVICES["External services"]
```

Sources: [config.py:19-36](), [config.py:337-340](), [toolbox.py:826-864]()

## Advanced Configuration Options

### Plugin System Configuration

Plugin behavior is controlled through several configuration parameters that affect discovery, loading, and execution.

| Parameter | Purpose | Impact |
|-----------|---------|--------|
| `DEFAULT_FN_GROUPS` | Default plugin categories | UI plugin grouping |
| `PLUGIN_HOT_RELOAD` | Enable hot reload | Development workflow |
| `NUM_CUSTOM_BASIC_BTN` | Custom button count | UI customization |
| `MULTI_QUERY_LLM_MODELS` | Multi-model queries | Plugin behavior |

```mermaid
graph TD
    PLUGIN_CONFIG["Plugin Configuration"] --> HOT_RELOAD["PLUGIN_HOT_RELOAD<br/>HotReload decorator"]
    PLUGIN_CONFIG --> DEFAULT_GROUPS["DEFAULT_FN_GROUPS<br/>['对话', '编程', '学术', '智能体']"]
    PLUGIN_CONFIG --> CUSTOM_BTNS["NUM_CUSTOM_BASIC_BTN<br/>Custom button allocation"]
    
    HOT_RELOAD --> |"True"| DYNAMIC_RELOAD["importlib.reload()<br/>in @HotReload"]
    HOT_RELOAD --> |"False"| STATIC_LOAD["Static plugin loading"]
    
    DEFAULT_GROUPS --> UI_GROUPS["plugin_group_sel dropdown"]
    CUSTOM_BTNS --> CUSTOM_UI["customize_btns dictionary"]
    
    MULTI_MODEL["MULTI_QUERY_LLM_MODELS"] --> PARALLEL["Parallel LLM requests"]
```

Sources: [config.py:157-162](), [config.py:342-347](), [toolbox.py:254-274]()

### External Service Integration

GPT Academic integrates with numerous external services, each requiring specific configuration.

**External Service Configuration Map**

```mermaid
graph TD
    DOCUMENT["Document Processing"] --> GROBID["GROBID_URLS<br/>PDF parsing service"]
    DOCUMENT --> MATHPIX["MATHPIX_APPID/APPKEY<br/>OCR service"]
    DOCUMENT --> DOC2X["DOC2X_API_KEY<br/>PDF conversion"]
    
    SEARCH["Internet Search"] --> SEARXNG["SEARXNG_URLS<br/>Search service instances"]
    SEARCH --> JINA["JINA_API_KEY<br/>Search result processing"]
    
    AUDIO["Audio Processing"] --> ALIYUN_ASR["ALIYUN_TOKEN/APPKEY<br/>Speech recognition"]
    AUDIO --> TTS_CONFIG["TTS_TYPE/GPT_SOVITS_URL<br/>Text-to-speech"]
    AUDIO --> EDGE_TTS["EDGE_TTS_VOICE<br/>Voice selection"]
    
    MEDIA["Media Services"] --> DAAS["DAAS_SERVER_URLS<br/>Media intelligence"]
```

Sources: [config.py:304-310](), [config.py:313-314](), [config.py:235-247](), [config.py:350-351]()

### Performance and Resource Configuration

System performance is controlled through several key parameters.

| Parameter | Purpose | Default | Considerations |
|-----------|---------|---------|---------------|
| `DEFAULT_WORKER_NUM` | Concurrent API threads | 8 | Rate limits, API quotas |
| `CONCURRENT_COUNT` | Gradio concurrency | 100 | Server resources |
| `TIMEOUT_SECONDS` | API timeout | 30 | Network conditions |
| `MAX_RETRY` | Retry attempts | 2 | Reliability vs speed |

**Context Management Configuration**

```mermaid
graph LR
    CONTEXT_CONFIG["Context Configuration"] --> AUTO_CLIP["AUTO_CONTEXT_CLIP_ENABLE"]
    AUTO_CLIP --> |"True"| CLIP_POLICY["Context clipping policies"]
    AUTO_CLIP --> |"False"| NO_CLIP["No automatic clipping"]
    
    CLIP_POLICY --> TRIGGER_LEN["AUTO_CONTEXT_CLIP_TRIGGER_TOKEN_LEN<br/>30,000 tokens"]
    CLIP_POLICY --> MAX_ROUNDS["AUTO_CONTEXT_MAX_ROUND<br/>64 rounds"]
    CLIP_POLICY --> CLIP_RATIOS["AUTO_CONTEXT_MAX_CLIP_RATIO<br/>Retention ratios"]
    
    TRIGGER_LEN --> CLIP_FUNC["auto_context_clip()"]
    MAX_ROUNDS --> CLIP_FUNC
    CLIP_RATIOS --> CLIP_FUNC
```

Sources: [config.py:85-87](), [config.py:358-365](), [toolbox.py:721-727]()

## Environment Variable Override System

All configuration parameters can be overridden using environment variables, enabling deployment flexibility and secure credential management.

**Environment Variable Override Pattern**

```mermaid
graph TD
    ENV_VAR["Environment Variable<br/>GPTACADEMIC_*"] --> CONFIG_LOADER["shared_utils.config_loader"]
    CONFIG_LOADER --> PRECEDENCE_CHECK["Check precedence hierarchy"]
    
    PRECEDENCE_CHECK --> |"ENV exists"| OVERRIDE["Override config value"]
    PRECEDENCE_CHECK --> |"ENV missing"| DEFAULT_VALUE["Use config.py default"]
    
    OVERRIDE --> RUNTIME_CONFIG["Runtime configuration"]
    DEFAULT_VALUE --> RUNTIME_CONFIG
    
    DOCKER_COMPOSE["docker-compose.yml<br/>Environment definitions"] --> ENV_VAR
    DIRECT_ENV["Direct environment<br/>export GPTACADEMIC_API_KEY=..."] --> ENV_VAR
```

Sources: [config.py:1-8](), [toolbox.py:16-19]()

### Security Configuration

Security-related configuration parameters control authentication, access, and data protection.

| Parameter | Purpose | Security Impact |
|-----------|---------|-----------------|
| `AUTHENTICATION` | User credentials | Access control |
| `SSL_KEYFILE`/`SSL_CERTFILE` | HTTPS certificates | Transport security |
| `CUSTOM_PATH` | URL path prefix | Deployment security |
| `ALLOW_RESET_CONFIG` | Dynamic config changes | Configuration security |

Sources: [config.py:201-213](), [config.py:317-318]()

---

