<!-- source: DeepWiki mcp.deepwiki.com · repo iniwap/AIWriteX · page 4 Core Systems · fetched 2026-11-12 -->

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/ai_write_x/config/config.py
- src/ai_write_x/config/config.yaml
- src/ai_write_x/gui/ArticleManager.py
- src/ai_write_x/gui/ConfigEditor.py
- src/ai_write_x/tools/wx_publisher.py
- tests/test.py
- tests/test_aipy_search.py

</details>



This document provides a technical overview of the core systems that power AIWriteX's functionality. It covers the foundational architectural components, their code implementations, and how they integrate to deliver AI-powered content generation and publishing capabilities.

For detailed information about specific AI agents and content generation workflows, see [AI Content Generation](#4.1). For web search and topic acquisition details, see [Content Acquisition](#4.2). For WeChat API integration specifics, see [WeChat Publishing System](#4.3).

## System Architecture Overview

The core systems are built around five primary components that work together to automate content creation and publishing:

```mermaid
graph TB
    subgraph "Configuration Layer"
        Config["Config<br/>(Singleton)"]
        ConfigYAML["config.yaml"]
        AIPyTOML["aipyapp.toml"]
    end
    
    subgraph "AI Processing Engine"
        CrewAI["CrewAI Framework"]
        LLM["LLM Providers<br/>(OpenRouter, Deepseek, etc.)"]
        Agents["AI Agents<br/>(researcher, writer, auditor)"]
    end
    
    subgraph "Content Systems"
        HotNews["Hot News Retrieval"]
        WebSearch["Multi-Engine Search"]
        AIPySearch["AIPy Search Service"]
        TemplateEngine["Template Processing"]
    end
    
    subgraph "Publishing Infrastructure"
        WeixinPublisher["WeixinPublisher"]
        ImageGen["Image Generation<br/>(Ali/Picsum APIs)"]
        WeChatAPI["WeChat Official Account API"]
    end
    
    subgraph "User Interface"
        MainGUI["MainGUI"]
        ConfigEditor["ConfigEditor"]
        ArticleManager["ArticleManager"]
    end
    
    Config --> CrewAI
    Config --> WeixinPublisher
    Config --> ImageGen
    ConfigYAML --> Config
    AIPyTOML --> Config
    
    CrewAI --> LLM
    CrewAI --> Agents
    Agents --> HotNews
    Agents --> WebSearch
    Agents --> AIPySearch
    Agents --> TemplateEngine
    
    WeixinPublisher --> WeChatAPI
    WeixinPublisher --> ImageGen
    
    MainGUI --> CrewAI
    ConfigEditor --> Config
    ArticleManager --> WeixinPublisher
    
    style Config fill:#e1f5fe
    style CrewAI fill:#e8f5e8
    style WeixinPublisher fill:#fff3e0
```

**Sources:** [src/ai_write_x/config/config.py:35-668](), [src/ai_write_x/tools/wx_publisher.py:38-544](), [src/ai_write_x/gui/ConfigEditor.py:10-1172](), [src/ai_write_x/gui/ArticleManager.py:25-774]()

## Configuration Management System

The configuration system is built around the `Config` singleton class that manages all system settings through YAML and TOML configuration files.

### Core Configuration Architecture

```mermaid
graph LR
    subgraph "Configuration Files"
        ConfigYAML["config.yaml<br/>Main Settings"]
        AIPyTOML["aipyapp.toml<br/>AIPy Settings"]
    end
    
    subgraph "Config Class Properties"
        Platforms["platforms<br/>Hot topic sources"]
        WeChatCreds["wechat_credentials<br/>Publishing accounts"]
        APIConfig["api_type, api_key<br/>LLM configuration"]
        TemplateConfig["use_template, template_category<br/>Content formatting"]
        PublishConfig["auto_publish, format_publish<br/>Publishing behavior"]
    end
    
    subgraph "Runtime Management"
        ConfigInstance["Config.get_instance()"]
        ThreadLock["_lock<br/>Thread safety"]
        LoadConfig["load_config()"]
        SaveConfig["save_config()"]
        ValidateConfig["validate_config()"]
    end
    
    ConfigYAML --> ConfigInstance
    AIPyTOML --> ConfigInstance
    ConfigInstance --> Platforms
    ConfigInstance --> WeChatCreds
    ConfigInstance --> APIConfig
    ConfigInstance --> TemplateConfig
    ConfigInstance --> PublishConfig
    
    ConfigInstance --> LoadConfig
    ConfigInstance --> SaveConfig
    ConfigInstance --> ValidateConfig
    ThreadLock --> ConfigInstance
```

The `Config` class provides thread-safe access to system settings through properties that automatically validate data access:

| Property | Purpose | Configuration Section |
|----------|---------|----------------------|
| `platforms` | Hot topic source weights | `platforms` array |
| `wechat_credentials` | WeChat publishing accounts | `wechat.credentials` |
| `api_key`, `api_model` | LLM provider settings | `api.[provider]` |
| `use_template`, `template_category` | Content formatting | Root level |
| `auto_publish` | Publishing behavior | Root level |

**Sources:** [src/ai_write_x/config/config.py:35-274](), [src/ai_write_x/config/config.py:286-462](), [src/ai_write_x/config/config.yaml:1-149]()

## AI Content Generation Engine

The AI engine is built on the CrewAI framework, orchestrating multiple specialized agents to research, write, audit, and format content. The system integrates with various LLM providers through a unified configuration interface.

### Agent Collaboration Flow

```mermaid
sequenceDiagram
    participant Config as "Config.get_instance()"
    participant CrewAI as "CrewAI Framework"
    participant Researcher as "researcher_agent"
    participant Writer as "writer_agent"
    participant Auditor as "auditor_agent"
    participant Designer as "designer_agent"
    participant WebSearch as "search_web()"
    participant HotNews as "Hot News APIs"
    
    Config->>CrewAI: Load LLM configuration
    CrewAI->>Researcher: analyze_task with hot topic
    Researcher->>HotNews: Fetch trending topics
    Researcher->>WebSearch: Search reference content
    Researcher-->>Writer: Research results & outline
    
    Writer->>Writer: Generate article content
    Writer-->>Auditor: Draft article
    
    alt need_auditor enabled
        Auditor->>Auditor: Review & refine content
        Auditor-->>Designer: Audited content
    else
        Writer-->>Designer: Original content
    end
    
    Designer->>Designer: Apply template formatting
    Designer-->>CrewAI: Final formatted article
```

The LLM integration supports multiple providers through a unified interface:

| Provider | Configuration Key | Model Examples |
|----------|------------------|----------------|
| OpenRouter | `OpenRouter` | `deepseek/deepseek-chat-v3-0324:free` |
| Deepseek | `Deepseek` | `deepseek/deepseek-chat` |
| Grok | `Grok` | `xai/grok-3` |
| Qwen | `Qwen` | `openai/qwen-plus` |
| Ollama | `Ollama` | `ollama/deepseek-r1:14b` |

**Sources:** [tests/test.py:24-50](), [src/ai_write_x/config/config.py:301-337](), [src/ai_write_x/config/config.yaml:44-127]()

## WeChat Publishing System

The `WeixinPublisher` class handles all WeChat Official Account API interactions, including authentication, image uploads, draft management, and publishing workflows.

### Publishing Architecture

```mermaid
graph TB
    subgraph "WeixinPublisher Class"
        Constructor["__init__()<br/>Initialize with credentials"]
        AccessToken["_ensure_access_token()<br/>Token management"]
        ImageUpload["upload_image()<br/>Media upload"]
        DraftUpload["_upload_draft()<br/>Article drafts"]
        PublishDraft["publish()<br/>Publish to account"]
        IsVerified["is_verified<br/>Account verification check"]
    end
    
    subgraph "WeChat API Endpoints"
        TokenAPI["/cgi-bin/token<br/>Access token"]
        MediaAPI["/cgi-bin/media/upload<br/>Image upload"]
        DraftAPI["/cgi-bin/draft/add<br/>Draft creation"]
        PublishAPI["/cgi-bin/freepublish/submit<br/>Publishing"]
        AccountAPI["/cgi-bin/account/getaccountbasicinfo<br/>Account info"]
    end
    
    subgraph "Image Generation"
        AliDashScope["Ali DashScope API<br/>_generate_img_by_ali()"]
        PicsumAPI["Picsum Random Images<br/>generate_img()"]
        LocalCrop["utils.crop_cover_image()<br/>Image processing"]
    end
    
    Constructor --> AccessToken
    AccessToken --> TokenAPI
    ImageUpload --> MediaAPI
    DraftUpload --> DraftAPI
    PublishDraft --> PublishAPI
    IsVerified --> AccountAPI
    
    ImageUpload --> AliDashScope
    ImageUpload --> PicsumAPI
    ImageUpload --> LocalCrop
    
    style WeixinPublisher fill:#e8f5e8
    style WeChat fill:#fff3e0
```

The publishing workflow supports both verified and unverified accounts with different capabilities:

| Account Type | Draft Creation | Direct Publishing | Mass Distribution |
|--------------|----------------|-------------------|-------------------|
| Unverified | ✓ `add_draft()` | ✓ `publish()` | ✗ API restricted |
| Verified | ✓ `media_uploadnews()` | ✓ `message_mass_sendall()` | ✓ With limitations |

**Sources:** [src/ai_write_x/tools/wx_publisher.py:38-407](), [src/ai_write_x/tools/wx_publisher.py:409-544]()

## Content Acquisition Systems

The content acquisition layer provides multiple sources for trending topics and reference material through integrated search services.

### Multi-Source Content Flow

```mermaid
graph LR
    subgraph "Hot Topic Sources"
        Weibo["微博 (weight: 0.3)"]
        Douyin["抖音 (weight: 0.2)"]
        Xiaohongshu["小红书 (weight: 0.12)"]
        Toutiao["今日头条 (weight: 0.1)"]
        Baidu["百度热点 (weight: 0.08)"]
    end
    
    subgraph "Search Systems"
        WebSearch["search_web()<br/>Multi-engine search"]
        AIPySearch["AIPy Search Service<br/>Enhanced AI search"]
        URLExtract["extract_urls_content()<br/>Content extraction"]
    end
    
    subgraph "Platform Weight System"
        WeightCalc["Platform weight calculation<br/>Random selection logic"]
        DefaultWeibo["Default to 微博<br/>if total_weight > 1.0"]
    end
    
    Weibo --> WeightCalc
    Douyin --> WeightCalc
    Xiaohongshu --> WeightCalc
    Toutiao --> WeightCalc
    Baidu --> WeightCalc
    
    WeightCalc --> WebSearch
    WeightCalc --> AIPySearch
    DefaultWeibo --> WebSearch
    
    WebSearch --> URLExtract
    AIPySearch --> URLExtract
    
    style WebSearch fill:#e1f5fe
    style AIPySearch fill:#fff3e0
```

The search configuration supports multiple engines and result limits:

| Setting | Configuration Key | Purpose |
|---------|------------------|---------|
| `aipy_search_max_results` | Search result limit | Maximum results returned (1-20) |
| `aipy_search_min_results` | Minimum threshold | Minimum results required (1-10) |
| `use_search_service` | AIPy integration | Enable cached code search |

**Sources:** [tests/test_aipy_search.py:12-18](), [src/ai_write_x/config/config.py:402-414](), [src/ai_write_x/config/config.yaml:142-143]()

## User Interface Systems

The GUI layer provides multiple specialized interfaces for configuration, content management, and system interaction, all built with PySimpleGUI.

### Interface Component Architecture

```mermaid
graph TB
    subgraph "MainGUI System"
        MainWindow["MainGUI<br/>Primary interface"]
        CrewButton["Generate content button"]
        StatusDisplay["Status and progress display"]
        MenuBar["Configuration access"]
    end
    
    subgraph "ConfigEditor System"
        ConfigTabs["Tab-based configuration"]
        PlatformTab["Platforms tab<br/>create_platforms_tab()"]
        WeChatTab["WeChat tab<br/>create_wechat_tab()"]
        APITab["API tab<br/>create_api_tab()"]
        BaseTab["Base settings<br/>create_base_tab()"]
        AIPyTab["AIPy tab<br/>create_aipy_tab()"]
    end
    
    subgraph "ArticleManager System"
        ArticleTable["Article list table"]
        PublishControls["Publishing controls"]
        EditActions["Edit/Preview/Delete actions"]
        TempCredentials["Temporary WeChat config"]
    end
    
    MainWindow --> ConfigTabs
    MainWindow --> ArticleTable
    CrewButton --> CrewAI
    
    ConfigTabs --> PlatformTab
    ConfigTabs --> WeChatTab
    ConfigTabs --> APITab
    ConfigTabs --> BaseTab
    ConfigTabs --> AIPyTab
    
    ArticleTable --> PublishControls
    ArticleTable --> EditActions
    PublishControls --> TempCredentials
    
    style MainGUI fill:#f3e5f5
    style ConfigEditor fill:#e1f5fe
    style ArticleManager fill:#fff3e0
```

Each interface component manages specific aspects of the system:

| Component | Primary Class | Key Methods | Purpose |
|-----------|---------------|-------------|---------|
| Main Interface | `MainGUI` | GUI workflow control | Primary user interaction |
| Configuration | `ConfigEditor` | `create_*_tab()` methods | System settings management |
| Article Management | `ArticleManager` | `_publish_article()`, `_edit_article()` | Content lifecycle management |

**Sources:** [src/ai_write_x/gui/ConfigEditor.py:10-26](), [src/ai_write_x/gui/ArticleManager.py:25-35](), [src/ai_write_x/gui/ConfigEditor.py:33-622](), [src/ai_write_x/gui/ArticleManager.py:273-400]()

## System Integration Flow

The following diagram shows how the core systems integrate during a typical content generation and publishing workflow:

```mermaid
sequenceDiagram
    participant User as "User (MainGUI)"
    participant Config as "Config System"
    participant CrewAI as "AI Engine"
    participant ContentSys as "Content Acquisition"
    participant Publisher as "WeixinPublisher"
    participant Storage as "Article Storage"
    
    User->>Config: Load system configuration
    Config-->>User: Configuration validated
    
    User->>CrewAI: Initiate content generation
    CrewAI->>Config: Get LLM and template settings
    CrewAI->>ContentSys: Fetch hot topics and references
    ContentSys-->>CrewAI: Topic data and search results
    
    CrewAI->>CrewAI: AI agents collaborate
    Note over CrewAI: researcher → writer → auditor → designer
    
    CrewAI->>Storage: Save generated article
    Storage-->>User: Article ready for review
    
    alt Auto-publish enabled
        CrewAI->>Config: Get WeChat credentials
        CrewAI->>Publisher: Publish article
        Publisher->>Publisher: Upload images and create draft
        Publisher->>Publisher: Publish to WeChat API
        Publisher-->>User: Publication results
    else Manual publishing
        User->>Publisher: Manual publish via ArticleManager
        Publisher-->>User: Publication results
    end
```

**Sources:** [src/ai_write_x/config/config.py:509-589](), [src/ai_write_x/tools/wx_publisher.py:409-544](), [src/ai_write_x/gui/ArticleManager.py:221-253]()

---

