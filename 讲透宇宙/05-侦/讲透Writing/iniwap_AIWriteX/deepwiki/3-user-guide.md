<!-- source: DeepWiki mcp.deepwiki.com · repo iniwap/AIWriteX · page 3 User Guide · fetched 2026-11-12 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- src/ai_write_x/config/config.py
- src/ai_write_x/config/config.yaml
- src/ai_write_x/gui/ArticleManager.py
- src/ai_write_x/gui/ConfigEditor.py
- src/ai_write_x/gui/MainGUI.py
- src/ai_write_x/tools/wx_publisher.py

</details>



This document provides comprehensive guidance for end users on how to use AIWriteX's features and interfaces. It covers the main graphical user interface, configuration management, article management, and publishing workflows.

For technical architecture details, see [Architecture Overview](#5.1). For installation and setup instructions, see [Getting Started](#2). For configuration file reference, see [Configuration Reference](#6.1).

## Overview

AIWriteX provides three primary user interfaces for content generation and publishing:

- **Main Interface** (`MainGUI`) - Primary control center for content generation
- **Configuration Management** (`ConfigEditor`) - Settings and API configuration
- **Article Management** (`ArticleManager`) - Content review, editing, and publishing

## User Interface Architecture

The following diagram shows how users interact with the system through the main interface components:

```mermaid
graph TB
    User["User"]
    MainGUI["MainGUI<br/>(MainGUI.py)"]
    ConfigEditor["ConfigEditor<br/>(ConfigEditor.py)"]
    ArticleManager["ArticleManager<br/>(ArticleManager.py)"]
    
    subgraph "Core Operations"
        StartBtn["Start Execution<br/>(-START_BTN-)"]
        StopBtn["Stop Execution<br/>(-STOP_BTN-)"]
        TopicInput["Custom Topic<br/>(-TOPIC_INPUT-)"]
        TemplateSelect["Template Selection<br/>(-TEMPLATE_CATEGORY-)"]
    end
    
    subgraph "Configuration"
        ConfigMenu["Configuration Menu<br/>(配置管理)"]
        WeChatTab["WeChat Credentials<br/>(-TAB_WECHAT-)"]
        APITab["API Settings<br/>(-TAB_API-)"]
        BaseTab["Basic Settings<br/>(-TAB_BASE-)"]
    end
    
    subgraph "Article Management" 
        ArticleTable["Article Table<br/>(-TABLE-)"]
        PublishBtn["Publish Selected<br/>(-PUBLISH_SELECTED-)"]
        EditAction["Edit Action<br/>(编辑)"]
        PreviewAction["Preview Action<br/>(预览)"]
    end
    
    User --> MainGUI
    MainGUI --> ConfigEditor
    MainGUI --> ArticleManager
    
    MainGUI --> StartBtn
    MainGUI --> StopBtn
    MainGUI --> TopicInput
    MainGUI --> TemplateSelect
    
    ConfigEditor --> ConfigMenu
    ConfigEditor --> WeChatTab
    ConfigEditor --> APITab
    ConfigEditor --> BaseTab
    
    ArticleManager --> ArticleTable
    ArticleManager --> PublishBtn
    ArticleManager --> EditAction
    ArticleManager --> PreviewAction
```

Sources: [src/ai_write_x/gui/MainGUI.py:40-626](), [src/ai_write_x/gui/ConfigEditor.py:10-1096](), [src/ai_write_x/gui/ArticleManager.py:25-774]()

## Main Interface Workflow

The primary user workflow follows this sequence through the `MainGUI` class:

```mermaid
sequenceDiagram
    participant User as "User"
    participant MainGUI as "MainGUI"
    participant Config as "Config.get_instance()"
    participant CrewThread as "crew_thread"
    participant UpdateQueue as "update_queue"
    
    User->>MainGUI: Launch Application
    MainGUI->>Config: load_config()
    Config-->>MainGUI: Configuration loaded
    
    User->>MainGUI: Configure custom topic (-CUSTOM_TOPIC-)
    MainGUI->>MainGUI: Enable/disable input fields
    
    User->>MainGUI: Select template category (-TEMPLATE_CATEGORY-)
    MainGUI->>MainGUI: Update template options
    
    User->>MainGUI: Click Start (-START_BTN-)
    MainGUI->>Config: validate_config()
    Config-->>MainGUI: Validation result
    
    MainGUI->>CrewThread: Start ai_write_x_main()
    MainGUI->>MainGUI: Disable start button
    
    loop Content Generation
        CrewThread->>UpdateQueue: Send progress updates
        MainGUI->>UpdateQueue: process_queue()
        UpdateQueue-->>MainGUI: Display status updates
    end
    
    CrewThread-->>MainGUI: Task completion
    MainGUI->>MainGUI: Enable start button
```

Sources: [src/ai_write_x/gui/MainGUI.py:432-515](), [src/ai_write_x/gui/MainGUI.py:301-361]()

### Key Interface Elements

| Element | Key | Purpose |
|---------|-----|---------|
| Custom Topic Input | `-TOPIC_INPUT-` | Manual topic specification |
| Template Category | `-TEMPLATE_CATEGORY-` | Template category selection |
| Template Selection | `-TEMPLATE-` | Specific template choice |
| Reference URLs | `-URLS_INPUT-` | Article reference links |
| Reference Ratio | `-REFERENCE_RATIO-` | Content borrowing percentage |
| Start Button | `-START_BTN-` | Begin content generation |
| Stop Button | `-STOP_BTN-` | Terminate running task |
| Status Display | `-STATUS-` | Real-time log output |

Sources: [src/ai_write_x/gui/MainGUI.py:79-231]()

## Configuration Management

The `ConfigEditor` provides tabbed configuration management across six categories:

### Configuration Tab Structure

```mermaid
graph TB
    ConfigEditor["ConfigEditor"]
    
    subgraph "Configuration Tabs"
        BaseTab["Base Settings<br/>(-TAB_BASE-)"]
        PlatformTab["Hot Search Platforms<br/>(-TAB_PLATFORM-)"]
        WeChatTab["WeChat Credentials<br/>(-TAB_WECHAT-)"]
        APITab["LLM API Settings<br/>(-TAB_API-)"]
        ImgAPITab["Image API Settings<br/>(-TAB_IMG_API-)"]
        AIPyTab["AIPy Configuration<br/>(-TAB_AIPY-)"]
    end
    
    subgraph "Base Settings Controls"
        AutoPublish["Auto Publish<br/>(-AUTO_PUBLISH-)"]
        UseTemplate["Use Template<br/>(-USE_TEMPLATE-)"]
        NeedAuditor["Need Auditor<br/>(-NEED_AUDITOR-)"]
        UseCompress["Use Compress<br/>(-USE_COMPRESS-)"]
    end
    
    subgraph "WeChat Management"
        AddWechat["Add Credential<br/>(-ADD_WECHAT-)"]
        DeleteWechat["Delete Credential<br/>(-DELETE_WECHAT_*)"]
        WechatAppID["WeChat AppID<br/>(-WECHAT_APPID_*)"]
        WechatSecret["WeChat Secret<br/>(-WECHAT_SECRET_*)"]
    end
    
    subgraph "API Configuration"
        APIType["API Type<br/>(-API_TYPE-)"]
        APITabGroup["API Tab Group<br/>(-API_TAB_GROUP-)"]
        APIKeys["API Keys<br/>(-*_API_KEYS-)"]
        Models["Models<br/>(-*_MODEL-)"]
    end
    
    ConfigEditor --> BaseTab
    ConfigEditor --> PlatformTab  
    ConfigEditor --> WeChatTab
    ConfigEditor --> APITab
    ConfigEditor --> ImgAPITab
    ConfigEditor --> AIPyTab
    
    BaseTab --> AutoPublish
    BaseTab --> UseTemplate
    BaseTab --> NeedAuditor
    BaseTab --> UseCompress
    
    WeChatTab --> AddWechat
    WeChatTab --> DeleteWechat
    WeChatTab --> WechatAppID
    WeChatTab --> WechatSecret
    
    APITab --> APIType
    APITab --> APITabGroup
    APITab --> APIKeys
    APITab --> Models
```

Sources: [src/ai_write_x/gui/ConfigEditor.py:606-622](), [src/ai_write_x/gui/ConfigEditor.py:300-476](), [src/ai_write_x/gui/ConfigEditor.py:67-151](), [src/ai_write_x/gui/ConfigEditor.py:205-253]()

### Configuration Save Operations

The configuration system uses specific save handlers for each tab:

| Save Button | Handler | Configuration Section |
|-------------|---------|----------------------|
| `-SAVE_BASE-` | Base settings | `use_template`, `auto_publish`, `need_auditor` |
| `-SAVE_PLATFORMS-` | Platform weights | `platforms` array |
| `-SAVE_WECHAT-` | WeChat credentials | `wechat.credentials` array |
| `-SAVE_API-` | API settings | `api` configuration |
| `-SAVE_IMG_API-` | Image API | `img_api` configuration |
| `-SAVE_AIPY-` | AIPy settings | `aipy_config` TOML file |

Sources: [src/ai_write_x/gui/ConfigEditor.py:842-1096]()

## Article Management Interface

The `ArticleManager` class provides comprehensive article management through a table-based interface:

### Article Management Architecture

```mermaid
graph TB
    ArticleManager["ArticleManager"]
    
    subgraph "Article Operations"
        ArticleTable["Article Table<br/>(-TABLE-)"]
        SearchInput["Search Input<br/>(-SEARCH-)"]
        RefreshBtn["Refresh Button<br/>(-REFRESH-)"]
        BatchDelete["Batch Delete<br/>(-BATCH_DELETE-)"]
    end
    
    subgraph "Right-Click Actions"
        EditAction["Edit Action<br/>(编辑)"]
        PreviewAction["Preview Action<br/>(预览)"]
        PublishAction["Publish Action<br/>(发布)"]
        DeleteAction["Delete Action<br/>(删除)"]
        ImageConfig["Image Config<br/>(配图)"]
    end
    
    subgraph "Publishing Configuration"
        ConfigList["Config List<br/>(-CONFIGS-)"]
        TempCredentials["Temp Credentials<br/>(_temp_credentials)"]
        AddConfig["Add Config<br/>(-ADD_CONFIG-)"]
        PublishSelected["Publish Selected<br/>(-PUBLISH_SELECTED-)"]
    end
    
    subgraph "Article Processing"
        ExtractHTML["extract_html()"]
        ExtractMarkdown["extract_markdown_content()"]
        ExtractText["extract_text_content()"]
        PublishBackground["_publish_articles_background()"]
    end
    
    ArticleManager --> ArticleTable
    ArticleManager --> SearchInput
    ArticleManager --> RefreshBtn
    ArticleManager --> BatchDelete
    
    ArticleTable --> EditAction
    ArticleTable --> PreviewAction  
    ArticleTable --> PublishAction
    ArticleTable --> DeleteAction
    ArticleTable --> ImageConfig
    
    ArticleManager --> ConfigList
    ArticleManager --> TempCredentials
    ArticleManager --> AddConfig
    ArticleManager --> PublishSelected
    
    PublishSelected --> ExtractHTML
    PublishSelected --> ExtractMarkdown
    PublishSelected --> ExtractText
    PublishSelected --> PublishBackground
```

Sources: [src/ai_write_x/gui/ArticleManager.py:273-400](), [src/ai_write_x/gui/ArticleManager.py:504-608](), [src/ai_write_x/gui/ArticleManager.py:651-706]()

### Article Table Structure

The article table displays the following columns populated by `_build_table_data()`:

| Column | Data Source | Description |
|--------|-------------|-------------|
| 序号 | Index + 1 | Sequential number |
| 标题 | `article["title"]` | Article title |
| 创建时间 | `article["create_time"]` | File creation timestamp |
| 文件大小 | `article["size"]` | File size in KB |
| 格式 | `article["format"]` | File format (HTML/Markdown/Text) |
| 发布状态 | `article["status_text"]` | Publication status |

Sources: [src/ai_write_x/gui/ArticleManager.py:85-131](), [src/ai_write_x/gui/ArticleManager.py:440-455]()

## Publishing Workflow

The publishing system integrates with WeChat Official Accounts through the `WeixinPublisher` class:

### Publishing Process Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant ArticleManager as "ArticleManager"  
    participant WeixinPublisher as "WeixinPublisher"
    participant WeChatAPI as "WeChat API"
    participant PublishRecord as "publish_records.json"
    
    User->>ArticleManager: Select articles and credentials
    User->>ArticleManager: Click Publish (-PUBLISH_SELECTED-)
    
    ArticleManager->>ArticleManager: _handle_publish()
    ArticleManager->>ArticleManager: _publish_articles_background()
    
    loop For Each Article
        ArticleManager->>ArticleManager: Extract content (extract_html/markdown/text)
        ArticleManager->>WeixinPublisher: pub2wx(title, digest, article, appid, secret, author)
        
        WeixinPublisher->>WeixinPublisher: _ensure_access_token()
        WeixinPublisher->>WeChatAPI: Get access token
        WeChatAPI-->>WeixinPublisher: Access token
        
        WeixinPublisher->>WeixinPublisher: generate_img() or use current_preview_cover
        WeixinPublisher->>WeixinPublisher: upload_image()
        WeixinPublisher->>WeChatAPI: Upload cover image
        WeChatAPI-->>WeixinPublisher: media_id
        
        alt Account not verified
            WeixinPublisher->>WeixinPublisher: add_draft()
            WeixinPublisher->>WeChatAPI: Upload draft
            WeChatAPI-->>WeixinPublisher: draft_media_id
            
            WeixinPublisher->>WeixinPublisher: publish()
            WeixinPublisher->>WeChatAPI: Submit for publishing
            WeChatAPI-->>WeixinPublisher: publish_id
        else Account verified
            WeixinPublisher->>WeixinPublisher: media_uploadnews()
            WeixinPublisher->>WeChatAPI: Upload news material
            WeChatAPI-->>WeixinPublisher: news_media_id
            
            opt Mass send enabled
                WeixinPublisher->>WeixinPublisher: message_mass_sendall()
                WeixinPublisher->>WeChatAPI: Mass send message
            end
        end
        
        WeixinPublisher-->>ArticleManager: Publication result
        ArticleManager->>PublishRecord: _save_publish_record()
    end
    
    ArticleManager->>ArticleManager: _handle_publish_results()
    ArticleManager-->>User: Display results dialog
```

Sources: [src/ai_write_x/tools/wx_publisher.py:409-544](), [src/ai_write_x/gui/ArticleManager.py:651-706](), [src/ai_write_x/gui/ArticleManager.py:221-253]()

### WeChat API Integration Points

The `WeixinPublisher` class provides these key methods for WeChat integration:

| Method | API Endpoint | Purpose |
|--------|--------------|---------|
| `_ensure_access_token()` | `/cgi-bin/token` | Obtain access token |
| `upload_image()` | `/cgi-bin/media/upload` | Upload cover images |
| `add_draft()` | `/cgi-bin/draft/add` | Create article draft |
| `publish()` | `/cgi-bin/freepublish/submit` | Publish draft |
| `media_uploadnews()` | `/cgi-bin/media/uploadnews` | Upload news material |
| `message_mass_sendall()` | `/cgi-bin/message/mass/sendall` | Mass send to users |

Sources: [src/ai_write_x/tools/wx_publisher.py:69-101](), [src/ai_write_x/tools/wx_publisher.py:184-238](), [src/ai_write_x/tools/wx_publisher.py:240-261](), [src/ai_write_x/tools/wx_publisher.py:263-298](), [src/ai_write_x/tools/wx_publisher.py:338-373](), [src/ai_write_x/tools/wx_publisher.py:376-406]()

## Configuration File Structure

The system uses two primary configuration files managed by the `Config` singleton:

### Primary Configuration (`config.yaml`)

| Section | Key Properties | Purpose |
|---------|----------------|---------|
| `platforms` | `name`, `weight` | Hot search platform weights |
| `wechat.credentials` | `appid`, `appsecret`, `author` | WeChat account credentials |
| `api` | `api_type`, provider configs | LLM API configuration |
| `img_api` | `api_type`, `ali`, `picsum` | Image generation APIs |
| Base settings | `use_template`, `auto_publish`, `need_auditor` | System behavior |

### AIPy Configuration (`aipyapp.toml`)

| Section | Key Properties | Purpose |
|---------|----------------|---------|
| Global | `workdir`, `record`, `default_llm_provider` | AIPy settings |
| `llm.*` | `type`, `model`, `api_key`, `base_url` | LLM provider configs |

Sources: [src/ai_write_x/config/config.py:50-188](), [src/ai_write_x/config/config.py:189-256](), [src/ai_write_x/config/config.yaml:1-149]()

## Error Handling and Validation

The system provides comprehensive error handling through the `Config.validate_config()` method:

### Validation Checks

| Check | Error Message Format | Critical |
|-------|---------------------|----------|
| API Key | "未配置API KEY，请打开配置填写{api_type}的api_key" | Yes |
| API Model | "未配置Model，请打开配置填写{api_type}的model" | Yes |
| WeChat Credentials | "未配置有效的微信公众号appid和appsecret" | If auto_publish |
| AIPy API Key | "AIPy未配置有效的llm提供商的api_key" | If use_search_service |
| Platform Weights | "平台权重之和 {total} 不等于 1" | Warning only |

Sources: [src/ai_write_x/config/config.py:543-590]()

---

