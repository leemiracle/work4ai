<!-- source: DeepWiki mcp.deepwiki.com · repo iniwap/AIWriteX · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



## Purpose and Scope

AIWriteX is an AI-powered automation system for WeChat Official Account content generation and publishing. This system combines multi-agent AI collaboration, real-time content acquisition, and automated publishing workflows to create timely, high-quality articles with professional formatting.

This document provides a high-level technical overview of the system architecture, core components, and execution modes. For detailed installation instructions, see [Installation and Dependencies](#2.1). For user interface guidance, see [Main Interface](#3.1). For AI agent implementation details, see [AI Content Generation](#4.1).

## System Architecture Overview

AIWriteX follows a layered architecture with distinct separation between user interface, AI processing, content acquisition, and publishing systems.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        MainGUI["MainGUI<br/>(PySimpleGUI)"]
        ConfigEditor["ConfigEditor<br/>(Settings Management)"]
        ArticleManager["ArticleManager<br/>(Content Management)"]
    end
    
    subgraph "Core AI Engine"
        CrewAIFramework["CrewAI Framework<br/>(Multi-Agent Orchestration)"]
        AIAgents["AI Agents<br/>(researcher, writer, auditor, designer)"]
        TaskPipeline["Task Pipeline<br/>(analyze → write → audit → publish)"]
    end
    
    subgraph "Content Acquisition"
        WebSearchSystem["Web Search System<br/>(Multi-engine search)"]
        HotNewsRetrieval["Hot News Retrieval<br/>(Platform topic extraction)"]
        AIPySearchService["AIPy Search Service<br/>(Enhanced AI search)"]
    end
    
    subgraph "Publishing Output"
        WeChatPublisher["WeChat Publisher<br/>(Official Account API)"]
        ImageGeneration["Image Generation<br/>(Ali/Picsum APIs)"]
        TemplateEngine["Template Engine<br/>(HTML formatting)"]
    end
    
    subgraph "Configuration Data"
        ConfigManagement["Config Management<br/>(config.yaml, aipyapp.toml)"]
        ArticleStorage["Article Storage<br/>(Generated content)"]
        LoggingSystem["Logging System<br/>(Operation tracking)"]
    end
    
    MainGUI --> CrewAIFramework
    MainGUI --> ConfigManagement
    ConfigEditor --> ConfigManagement
    ArticleManager --> ArticleStorage
    ArticleManager --> WeChatPublisher
    
    CrewAIFramework --> AIAgents
    CrewAIFramework --> TaskPipeline
    AIAgents --> WebSearchSystem
    AIAgents --> HotNewsRetrieval
    AIAgents --> AIPySearchService
    
    TaskPipeline --> WeChatPublisher
    TaskPipeline --> ImageGeneration
    TaskPipeline --> TemplateEngine
    TaskPipeline --> ArticleStorage
    
    ConfigManagement --> CrewAIFramework
    ConfigManagement --> WeChatPublisher
    ConfigManagement --> ImageGeneration
```

Sources: [README.md:1-277]()

### Core Processing Pipeline

```mermaid
sequenceDiagram
    participant main_py as "main.py"
    participant MainGUI as "MainGUI"
    participant config_yaml as "config.yaml"
    participant CrewAI as "CrewAI Framework"
    participant researcher as "researcher_agent"
    participant writer as "writer_agent"
    participant auditor as "auditor_agent"
    participant designer as "designer_agent"
    participant WeChat as "WeChat Publisher"
    participant article_storage as "Article Storage"
    
    main_py->>MainGUI: Initialize interface
    MainGUI->>config_yaml: Load configuration
    config_yaml-->>MainGUI: Return settings
    
    MainGUI->>CrewAI: Start content generation
    CrewAI->>researcher: Execute research task
    researcher-->>CrewAI: Topic analysis + references
    
    CrewAI->>writer: Execute writing task
    writer-->>CrewAI: Draft article content
    
    alt auditor enabled
        CrewAI->>auditor: Execute audit task
        auditor-->>CrewAI: Quality-reviewed content
    end
    
    CrewAI->>designer: Execute design task
    designer-->>CrewAI: Formatted HTML article
    
    CrewAI->>article_storage: Save article
    
    alt auto_publish enabled
        CrewAI->>WeChat: Publish article
        WeChat-->>MainGUI: Publication status
    else manual review
        CrewAI-->>MainGUI: Article ready for review
        MainGUI->>WeChat: Manual publish trigger
    end
```

Sources: [README.md:85-86](), [README.md:61]()

## Core Capabilities

### Content Acquisition and Processing

| Capability | Implementation | Configuration |
|------------|---------------|---------------|
| **Hot Topic Extraction** | Multi-platform aggregation from Weibo, Douyin, Zhihu | `platforms` weights in `config.yaml` |
| **Multi-Engine Search** | Baidu, Bing, 360, Sogou search integration | `use_search_service` flag |
| **AI-Enhanced Search** | AIPy service with caching and code generation | `aipyapp.toml` configuration |
| **Content Analysis** | CrewAI researcher agent with web scraping | `aipy_search_max_results`, `aipy_search_min_results` |

### AI Content Generation

| Component | Function | Configuration |
|-----------|----------|---------------|
| **researcher_agent** | Topic analysis and reference gathering | LLM model selection via `api.api_type` |
| **writer_agent** | Article content generation | `min_article_len`, `max_article_len` |
| **auditor_agent** | Quality review and refinement | `need_auditor` enable/disable |
| **designer_agent** | HTML formatting and template application | `use_template`, `template_category` |

### Publishing and Output

| Feature | Implementation | Configuration |
|---------|---------------|---------------|
| **WeChat API Integration** | Official Account publishing via API | `wechat.appid`, `wechat.appsecret` |
| **Image Generation** | Ali API or Picsum random images | `img_api.api_type` selection |
| **Template System** | Category-based HTML templates | `template`, `template_category` |
| **Batch Publishing** | Multiple account support with credentials | `wechat` array configuration |

Sources: [README.md:37-64](), [README.md:16-30]()

## Execution Modes

AIWriteX supports three distinct execution modes optimized for different user types and deployment scenarios.

### Mode Comparison

| Mode | Entry Point | Target Users | UI Available | Configuration Method |
|------|-------------|--------------|--------------|---------------------|
| **Development** | `python main.py -d` | Technical users | ✅ PySimpleGUI | File editing + UI |
| **Software** | `AIWriteX_Setup.exe` | Non-technical users | ✅ PySimpleGUI | UI only |
| **CLI** | `python -m src.ai_write_x.crew_main` | Server deployment | ❌ Command line | File editing only |

### Development Mode Features

- Full source code access for customization
- Debug logging and error tracking
- Template and configuration management via UI
- Article management and batch operations

### Software Mode Features

- Pre-compiled executable installation
- Simplified configuration through UI
- Automatic dependency management
- User-friendly error reporting

### CLI Mode Limitations

- No article management interface
- No template management interface
- No image management interface
- Direct CrewAI execution only

Sources: [README.md:77-87](), [README.md:88-99]()

## Key Technologies and Dependencies

### Core Frameworks

| Technology | Version | Purpose |
|------------|---------|---------|
| **CrewAI** | 0.102.0+ | Multi-agent AI orchestration |
| **PySimpleGUI** | 4.60.5+ | Desktop user interface |
| **AIPy** | 0.1.27+ | Enhanced search service |
| **Python** | 3.10+ | Runtime environment |

### AI Model Providers

The system supports multiple LLM providers through configurable API integration:

- **OpenRouter**: Multiple model access with free tier support
- **DeepSeek**: Direct API integration with custom LiteLLM wrapper
- **Other providers**: Extensible through `api.api_type` configuration

### Configuration Management

Configuration is managed through two primary files:

- **`config.yaml`**: Main system configuration including WeChat credentials, API settings, publishing preferences
- **`aipyapp.toml`**: AIPy service configuration for enhanced search capabilities

Sources: [README.md:3](), [README.md:35-72](), [README.md:254-261]()

---

