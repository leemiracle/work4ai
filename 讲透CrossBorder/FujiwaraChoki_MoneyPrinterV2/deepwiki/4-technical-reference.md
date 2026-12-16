<!-- source: DeepWiki mcp.deepwiki.com · repo FujiwaraChoki/MoneyPrinterV2 · page 4 Technical Reference · fetched 2026-11-17 -->

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/preflight_local.py](scripts/preflight_local.py)
- [src/constants.py](src/constants.py)
- [src/llm_provider.py](src/llm_provider.py)

</details>



This document provides comprehensive technical documentation of MoneyPrinter V2's internal architecture, core interfaces, and implementation details for developers and advanced users. It covers the system's modular design, data flow patterns, external service integrations, and key technical concepts.

For specific information about system dependencies and installation requirements, see [Dependencies and Environment](#4.1). For complete configuration parameter documentation, see [Configuration Reference](#4.2). For UI element identifiers and system constants, see [System Constants and Identifiers](#4.3). For details on the cross-platform distribution engine, see [Post Bridge Integration](#4.4). For information on the automated validation suite, see [Testing Infrastructure](#4.5).

## Core System Architecture

MoneyPrinter V2 implements a modular architecture centered around a central orchestrator that coordinates four primary automation modules through shared infrastructure components.

### Class Hierarchy and Module Structure

```mermaid
classDiagram
    class main_py["src/main.py"] {
        +main()
        +display_menu()
    }
    
    class config_py["src/config.py"] {
        +get_config()
    }
    
    class cache_py["src/cache.py"] {
        +get_twitter_accounts()
        +get_youtube_accounts()
        +get_afm_products()
    }
    
    class status_py["src/status.py"] {
        +Status
    }

    class llm_provider_py["src/llm_provider.py"] {
        +list_models()
        +select_model()
        +generate_text()
    }
    
    class YouTube["src/youtube/youtube.py"] {
        +create_video()
        +upload_video()
    }
    
    class Twitter["src/twitter/twitter.py"] {
        +generate_post()
        +post()
    }
    
    class AffiliateMarketing["src/afm/afm.py"] {
        +scrape_amazon_product()
        +share_pitch()
    }
    
    class Outreach["src/outreach/outreach.py"] {
        +outreach()
    }
    
    main_py --> YouTube
    main_py --> Twitter
    main_py --> AffiliateMarketing
    main_py --> Outreach
    main_py --> config_py
    main_py --> cache_py
    main_py --> status_py
    
    YouTube --> llm_provider_py
    Twitter --> llm_provider_py
    AffiliateMarketing --> llm_provider_py
```

Sources: [src/main.py:1-100](), [src/constants.py:8-14](), [src/llm_provider.py:12-63]()

### Application Entry Points and Execution Flow

```mermaid
flowchart TD
    main_py["src/main.py"]
    cron_py["src/cron.py"]
    preflight_py["scripts/preflight_local.py"]
    
    interactive_menu["Interactive Menu (OPTIONS)"]
    scheduled_execution["schedule.run_pending()"]
    preflight_checks["System Validation & Config Check"]
    
    youtube_module["YouTube Shorts Automation"]
    twitter_module["Twitter Bot"] 
    affiliate_module["Affiliate Marketing"]
    outreach_module["Outreach"]
    
    config_json["config.json"]
    cache_files["src/cache.py (JSON Caches)"]
    ollama_api["Ollama API (Local LLM)"]
    
    main_py --> interactive_menu
    cron_py --> scheduled_execution
    preflight_py --> preflight_checks
    
    interactive_menu --> youtube_module
    interactive_menu --> twitter_module
    interactive_menu --> affiliate_module
    interactive_menu --> outreach_module
    
    youtube_module --> config_json
    twitter_module --> config_json
    
    youtube_module --> cache_files
    twitter_module --> cache_files
    
    youtube_module --> ollama_api
    twitter_module --> ollama_api
```

Sources: [src/main.py:1-50](), [src/constants.py:8-42](), [scripts/preflight_local.py:34-120](), [src/llm_provider.py:8-21]()

## Data Persistence and State Management

The system implements a JSON-based persistence layer with specialized caching mechanisms for different data types and operational contexts managed via `src/cache.py`.

### Data Storage Architecture

| Component | File Path | Purpose | Key Data Structures |
|-----------|-----------|---------|-------------------|
| System Configuration | `config.json` | Runtime parameters and settings | AI models, API keys, paths |
| YouTube State | `youtube.json` | Account data and video history | `get_youtube_accounts` |
| Twitter State | `twitter.json` | Account data and posting history | `get_twitter_accounts` |
| Affiliate Products | `afm.json` | Product catalog and affiliate links | `get_afm_products` |
| Temporary Assets | `.mp/` directory | Generated content staging | MP4, MP3, PNG files |

Sources: [src/cache.py:1-30](), [scripts/preflight_local.py:10-11]()

### Configuration Parameter Categories

The system's configuration management provides access to several parameter categories, validated during preflight via `scripts/preflight_local.py`.

**AI and Content Generation Parameters**
- `llm_provider`: Selection of the LLM backend (e.g., `local_whisper` for STT) [scripts/preflight_local.py:44-46]().
- `ollama_base_url`: Endpoint for local LLM inference [scripts/preflight_local.py:67-67]().
- `nanobanana2_api_key`: Credentials for image generation [scripts/preflight_local.py:85-92]().

**Browser Automation Parameters**
- `firefox_profile`: Path to Firefox profile for session persistence [scripts/preflight_local.py:57-65]().
- `imagemagick_path`: Path to the ImageMagick binary for subtitle rendering [scripts/preflight_local.py:48-55]().

Sources: [scripts/preflight_local.py:44-112](), [src/constants.py:45-54]()

## External Service Integration Architecture

MoneyPrinter V2 integrates with multiple external services through well-defined interface layers, primarily managed via the `llm_provider` for text and standard library/third-party clients for others.

### Dependency Categories

| Category | Dependencies | Primary Use Cases |
|----------|-------------|-------------------|
| **Browser Automation** | `selenium` | Account management, YouTube/Amazon interaction |
| **AI/ML Services** | `ollama`, `faster-whisper` | Local LLM text generation, transcription |
| **Media Processing** | `moviepy`, `kittentts` | Video assembly, TTS generation |
| **Communication** | `yagmail` | SMTP email delivery for Outreach |
| **Utility Libraries** | `requests`, `schedule` | API connectivity, task scheduling |

Sources: [scripts/preflight_local.py:7-109](), [src/llm_provider.py:1-3]()

### Media Generation Pipeline

```mermaid
flowchart LR
    llm_gen["llm_provider.generate_text"]
    audio_gen["KittenTTS Audio"]
    image_gen["Nano Banana 2 / Image Model"]
    sub_gen["faster-whisper / AssemblyAI"]
    assembly["MoviePy Assembly"]
    
    llm_gen --> audio_gen
    llm_gen --> image_gen
    audio_gen --> sub_gen
    image_gen --> assembly
    audio_gen --> assembly
    sub_gen --> assembly
    assembly --> final_video["Final .mp4"]
```

Sources: [src/llm_provider.py:41-63](), [scripts/preflight_local.py:104-108]()

## Key Technical Interfaces

### Configuration Management Interface

The system uses a centralized configuration pattern. Parameters are loaded from `config.json` at runtime. The `scripts/preflight_local.py` script ensures that critical paths like `imagemagick_path` and `firefox_profile` are valid before execution [scripts/preflight_local.py:48-65](). For a complete breakdown, see [Configuration Reference](#4.2).

### System Constants and Identifiers

The file `src/constants.py` acts as the single source of truth for UI interaction strings and menu options.

**Key Constant Groups:**
- **Menu Options:** `OPTIONS`, `TWITTER_OPTIONS`, `YOUTUBE_OPTIONS` [src/constants.py:8-35]().
- **DOM Identifiers:** `YOUTUBE_TEXTBOX_ID`, `AMAZON_PRODUCT_TITLE_ID`, `TWITTER_TEXTAREA_CLASS` [src/constants.py:5-54]().
- **Scheduling:** `TWITTER_CRON_OPTIONS`, `YOUTUBE_CRON_OPTIONS` [src/constants.py:23-42]().

For detailed DOM element mappings and XPaths, see [System Constants and Identifiers](#4.3).

### Browser Automation Architecture

The system implements browser automation through Selenium WebDriver with Firefox as the primary engine.

**Key Browser Automation Components:**
- **Session Persistence:** Achieved via `firefox_profile` management, validated in preflight [scripts/preflight_local.py:57-65]().
- **Element Targeting:** Uses specific identifiers like `TWITTER_POST_BUTTON_XPATH` [src/constants.py:6-6]() and `YOUTUBE_NEXT_BUTTON_ID` [src/constants.py:48-48]().
- **Platform Interaction:** Constants like `YOUTUBE_MADE_FOR_KIDS_NAME` [src/constants.py:46-46]() facilitate automated form filling.

Sources: [src/constants.py:5-54](), [scripts/preflight_local.py:57-65]()

---

