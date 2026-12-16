<!-- source: DeepWiki mcp.deepwiki.com · repo FujiwaraChoki/MoneyPrinterV2 · page 2 System Architecture · fetched 2026-11-17 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.py](src/config.py)
- [src/main.py](src/main.py)

</details>



This document provides a comprehensive technical overview of MoneyPrinter V2's internal architecture, component relationships, and data flow patterns. It covers the core application orchestration, automation modules, configuration management, and state persistence systems.

For installation and setup procedures, see [Installation and Setup](#1.1). For detailed configuration parameters, see [Configuration Reference](#4.2).

## Overview

MoneyPrinter V2 implements a modular automation platform built around a central orchestrator that coordinates four primary automation modules: YouTube Shorts generation, Twitter bot operations, affiliate marketing campaigns, and business outreach. The system uses a menu-driven CLI interface with JSON-based configuration and caching.

**Core Application Architecture**

```mermaid
graph TB
    subgraph "Application Entry Points"
        main_py["src/main.py::main()"]
        cron_py["src/cron.py"]
    end
    
    subgraph "Core Classes"
        YouTube_class["src/classes/YouTube.py::YouTube"]
        Twitter_class["src/classes/Twitter.py::Twitter"] 
        AFM_class["src/classes/AFM.py::AffiliateMarketing"]
        Outreach_class["src/classes/Outreach.py::Outreach"]
        TTS_class["src/classes/Tts.py::TTS"]
    end
    
    subgraph "Infrastructure Modules"
        config_py["src/config.py"]
        cache_py["src/cache.py"] 
        utils_py["src/utils.py"]
        status_py["src/status.py"]
        constants_py["src/constants.py"]
        llm_provider["src/llm_provider.py"]
        post_bridge["src/post_bridge_integration.py"]
    end
    
    subgraph "Persistence Layer"
        config_json["config.json"]
        youtube_json[".mp/youtube.json"]
        twitter_json[".mp/twitter.json"]
        afm_json[".mp/afm.json"]
        temp_files[".mp/ directory"]
    end
    
    main_py --> YouTube_class
    main_py --> Twitter_class
    main_py --> AFM_class
    main_py --> Outreach_class
    main_py --> llm_provider
    main_py --> post_bridge
    
    YouTube_class --> TTS_class
    main_py --> config_py
    main_py --> cache_py
    main_py --> utils_py
    main_py --> status_py
    
    config_py --> config_json
    cache_py --> youtube_json
    cache_py --> twitter_json
    cache_py --> afm_json
    utils_py --> temp_files
```

Sources: [src/main.py:1-20](), [src/config.py:1-9](), [src/main.py:21-33]()

## Core Application Components

The system's main entry point is the `main()` function which implements a menu-driven interface for selecting automation modules. The application maintains a continuous loop until the user exits.

**Menu System and User Interaction Flow**

```mermaid
flowchart TD
    start["Program Start"]
    assert_folder["src/config.py::assert_folder_structure()"]
    rem_temp["src/utils.py::rem_temp_files()"]
    
    menu_loop["src/main.py::main() Menu Loop"]
    options_display["Display src/constants.py::OPTIONS"]
    user_input["Get User Input"]
    
    subgraph "Automation Modules"
        youtube_flow["YouTube Shorts (Option 1)"]
        twitter_flow["Twitter Bot (Option 2)"] 
        afm_flow["Affiliate Marketing (Option 3)"]
        outreach_flow["Outreach (Option 4)"]
        exit_flow["Exit (Option 5)"]
    end
    
    start --> assert_folder
    assert_folder --> rem_temp
    rem_temp --> menu_loop
    
    menu_loop --> options_display
    options_display --> user_input
    user_input --> youtube_flow
    user_input --> twitter_flow
    user_input --> afm_flow
    user_input --> outreach_flow
    user_input --> exit_flow
    
    youtube_flow --> menu_loop
    twitter_flow --> menu_loop
    afm_flow --> menu_loop
    outreach_flow --> menu_loop
```

Sources: [src/main.py:21-65](), [src/main.py:150-161](), [src/config.py:10-21]()

The main orchestrator handles account management through the caching system, presenting users with account selection tables using `PrettyTable` [src/main.py:99-105](). It handles account creation via `uuid4` generation and persistence through `add_account` [src/main.py:78-95]().

For details, see [Application Flow and Entry Points](#2.1).

## Automation Module Architecture 

Each automation module follows a consistent pattern of account management, configuration, and execution. The modules are instantiated by the main orchestrator and operate independently.

**Class Instantiation and Workflow Pattern**

```mermaid
graph TD
    subgraph "Account Management Flow"
        get_accounts["src/cache.py::get_accounts(provider)"]
        account_table["PrettyTable Account Display"]
        account_creation["UUID Generation + Account Setup"]
        add_account["src/cache.py::add_account(provider, data)"]
    end
    
    subgraph "Module Instantiation"
        YouTube_init["src/classes/YouTube.py::YouTube(id, nickname, profile, niche, lang)"]
        Twitter_init["src/classes/Twitter.py::Twitter(...)"]
        AFM_init["src/classes/AFM.py::AffiliateMarketing(...)"]
        Outreach_init["src/classes/Outreach.py::Outreach()"]
    end
    
    subgraph "Module Operations"
        youtube_ops["generate_video(), upload_video()"]
        post_bridge_ops["maybe_crosspost_youtube_short()"]
        twitter_ops["post(), schedule_post()"]
    end
    
    get_accounts --> account_table
    get_accounts --> account_creation
    account_creation --> add_account
    account_table --> YouTube_init
    account_table --> Twitter_init
    account_table --> AFM_init
    
    YouTube_init --> youtube_ops
    youtube_ops --> post_bridge_ops
```

Sources: [src/main.py:71-95](), [src/main.py:142-148](), [src/main.py:164-173]()

Each module maintains its own sub-menu system defined in `src/constants.py` [src/main.py:152-157](). For example, YouTube operations include video generation via `generate_video(tts)` and uploading via `upload_video()`, followed by optional cross-posting via `maybe_crosspost_youtube_short()` [src/main.py:164-173]().

## Configuration and State Management

The system implements a centralized configuration management pattern where `src/config.py` provides getter functions for all parameters, while `src/cache.py` handles persistent state for accounts and generated content.

**Configuration Access Pattern**

| Configuration Category | Key Functions | Purpose |
|------------------------|---------------|---------|
| Core Settings | `get_verbose()`, `get_headless()` | Application behavior control [src/config.py:42-70]() |
| AI Models | `get_ollama_model()`, `get_nanobanana2_model()` | LLM and image generation configuration [src/config.py:82-134]() |
| External Services | `get_nanobanana2_api_key()` | API integration settings [src/config.py:115-124]() |
| Content Generation | `get_tts_voice()`, `get_threads()` | Media creation parameters [src/config.py:146-154]() |
| Scraper Settings | `get_google_maps_scraper_niche()`, `get_scraper_timeout()` | Outreach and scraping parameters [src/config.py:186-204]() |

**Cache Management Architecture**

```mermaid
graph LR
    subgraph "Cache Operations"
        get_accounts_func["src/cache.py::get_accounts(provider)"]
        add_account_func["src/cache.py::add_account(provider, account)"]
    end
    
    subgraph "Cache Files"
        youtube_cache[".mp/youtube.json"]
        twitter_cache[".mp/twitter.json"] 
        afm_cache[".mp/afm.json"]
    end
    
    subgraph "Path Resolvers"
        ROOT_DIR["src/config.py::ROOT_DIR"]
        MP_FOLDER[".mp folder"]
    end
    
    get_accounts_func --> MP_FOLDER
    add_account_func --> MP_FOLDER
    MP_FOLDER --> youtube_cache
    MP_FOLDER --> twitter_cache
    MP_FOLDER --> afm_cache
```

Sources: [src/config.py:8-9](), [src/config.py:17-21](), [src/main.py:71-95]()

The caching system automatically creates the `.mp` directory if it is missing via `assert_folder_structure()` [src/config.py:10-21]().

For details, see [Configuration Management](#2.2) and [Data Persistence and Caching](#2.3).

## Scheduling and Execution Flow

MoneyPrinter V2 implements automated scheduling through the Python `schedule` library [src/main.py:1](), allowing users to automate content generation and posting tasks via a CLI-driven setup.

**Scheduling Workflow**
1. User selects a module (e.g., YouTube or Twitter).
2. User selects the "Set up a CRON job" option.
3. The system prompts for frequency (e.g., daily, twice daily).
4. Tasks are registered with the `schedule` runner.

Sources: [src/main.py:21-36](), [src/main.py:154-160]()

## Utilities and Support Systems

The system maintains a structured directory layout with the `.mp` folder serving as the primary workspace for temporary files and caches. The `assert_folder_structure()` function ensures this directory exists on first run [src/config.py:10-21]().

**Directory Structure and Asset Management**

```mermaid
graph TD
    subgraph "Root Directory Structure"
        ROOT_DIR["ROOT_DIR (project root)"]
        config_json_file["config.json"]
        src_dir["src/ directory"]
        mp_dir[".mp/ workspace"]
    end
    
    subgraph ".mp Workspace Contents"
        youtube_cache_file["youtube.json (account data)"]
        twitter_cache_file["twitter.json (account data)"] 
        afm_cache_file["afm.json (product data)"]
    end
    
    ROOT_DIR --> config_json_file
    ROOT_DIR --> src_dir
    ROOT_DIR --> mp_dir
    
    mp_dir --> youtube_cache_file
    mp_dir --> twitter_cache_file
    mp_dir --> afm_cache_file
```

Sources: [src/config.py:8-9](), [src/config.py:10-21](), [src/main.py:71-95]()

Utility functions like `rem_temp_files()` are called between operations to maintain a clean workspace [src/main.py:151]().

For details, see [Utilities and Support Systems](#2.4).

---

