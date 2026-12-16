# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main.py](src/main.py)

</details>



This document provides a comprehensive introduction to the MoneyPrinterV2 (MPV2) system, an automated platform designed to generate online income through various digital channels. MPV2 is a complete rewrite of the original MoneyPrinter project, featuring a wider range of functionality and a more modular architecture [README.md:14-15]().

For detailed installation instructions, see [Installation and Setup](#1.1).
For a quick introduction to using the basic features, see [Quick Start Guide](#1.2).

## System Purpose and Scope

MoneyPrinterV2 automates several online income-generating methods:

1.  **YouTube Shorts Creation and Upload**: Automatically generates, assembles, and uploads short-form video content [src/main.py:26-27]().
2.  **Twitter Automation**: Creates and schedules tweets using browser-based automation [src/main.py:28-29]().
3.  **Affiliate Marketing**: Scrapes products and generates promotional pitches shared via social media [src/main.py:30-31]().
4.  **Local Business Outreach**: Identifies local businesses and automates email outreach [src/main.py:32]().
5.  **Cross-Platform Distribution**: Integration with Post Bridge for distributing content across multiple social networks [src/main.py:19]().

The system handles the entire workflow from content generation to publishing, leveraging Large Language Models (LLMs), image synthesis, and Selenium-based browser automation [src/main.py:21-42]().

Sources: [README.md:14-25](), [src/main.py:19-42]()

## System Architecture

MoneyPrinterV2 implements a modular architecture with `src/main.py` serving as the central orchestrator, coordinating specialized automation classes through a shared infrastructure layer.

### Overall System Architecture

```mermaid
graph TB
    subgraph "Core Application [Natural Language Space]"
        main_py["src/main.py<br/>Central Menu & Logic"]
        config_py["src/config.py<br/>Config Getter Functions"]
        cache_py["src/cache.py<br/>JSON Data Persistence"]
        status_py["src/status.py<br/>Colored Logging"]
    end
    
    subgraph "Automation Modules [Code Entity Space]"
        youtube_class["class YouTube<br/>src/classes/YouTube.py"]
        twitter_class["class Twitter<br/>src/classes/Twitter.py"]
        afm_class["class AffiliateMarketing<br/>src/classes/AFM.py"]
        outreach_class["class Outreach<br/>src/classes/Outreach.py"]
        tts_class["class TTS<br/>src/classes/Tts.py"]
    end
    
    subgraph "Infrastructure & Utilities"
        browser_automation["Selenium + Firefox Profiles"]
        ai_services["llm_provider.py<br/>Model Selection & API"]
        scheduler["schedule library<br/>CRON-like tasks"]
        post_bridge["post_bridge_integration.py<br/>Cross-posting"]
        utils_py["src/utils.py<br/>File & Resource Helpers"]
    end
    
    main_py --> youtube_class
    main_py --> twitter_class
    main_py --> afm_class
    main_py --> outreach_class
    
    youtube_class --> tts_class
    youtube_class --> ai_services
    youtube_class --> browser_automation
    youtube_class --> post_bridge
    
    afm_class --> twitter_class
    
    main_py --> config_py
    main_py --> cache_py
    main_py --> status_py
    
    scheduler --> main_py
```

Sources: [src/main.py:1-20](), [README.md:22-25]()

## Core Components

### 1. Application Orchestration Layer

| Component | File | Purpose |
|-----------|------|---------|
| Main Controller | `src/main.py` | Entry point providing a menu-driven interface using `OPTIONS` [src/main.py:52-54](). |
| Configuration | `src/config.py` | Accesses `config.json` via functions like `get_config()` [src/main.py:7](). |
| Persistence | `src/cache.py` | Manages JSON files in `.mp/` for accounts via `get_accounts()` and `add_account()` [src/main.py:71-95](). |
| UI/Logging | `src/status.py` | Provides `info()`, `success()`, `warning()`, and `error()` helpers [src/main.py:69-120](). |

### 2. Automation Module Classes

| Class | Location | Primary Role |
|-------|----------|--------------|
| `YouTube` | `src/classes/YouTube.py` | Generates video content and handles Selenium uploads [src/main.py:142-167](). |
| `Twitter` | `src/classes/Twitter.py` | Manages Firefox profiles to post and schedule tweets [src/main.py:13](). |
| `AffiliateMarketing` | `src/classes/AFM.py` | Scrapes Amazon and uses LLMs to generate marketing pitches [src/main.py:17](). |
| `Outreach` | `src/classes/Outreach.py` | Uses Go-based scrapers and email delivery for business communication [src/main.py:16](). |

Sources: [src/main.py:1-19](), [src/main.py:142-167]()

## Content Generation and Distribution Pipeline

The system bridges high-level user niches to platform-ready media through a multi-stage pipeline involving script generation, audio synthesis, and video assembly.

### Bridging Natural Language to Code Entities

```mermaid
flowchart TD
    subgraph "User Input (Natural Language)"
        niche["Account Niche/Topic"]
        lang["Target Language"]
    end

    subgraph "Processing Logic (Code Entity Space)"
        llm_call["llm_provider.get_active_model()"]
        tts_call["TTS.generate_speech()"]
        image_call["Nano Banana 2 / DALL-E"]
        assembly["MoviePy / utils.py"]
    end

    subgraph "Output & Persistence"
        vid_file["output.mp4"]
        cache_entry["src/cache.py: add_account()"]
        upload_task["YouTube.upload_video()"]
        bridge_task["maybe_crosspost_youtube_short()"]
    end

    niche --> llm_call
    lang --> tts_call
    llm_call --> |"Generated Script"| tts_call
    llm_call --> |"Image Prompts"| image_call
    tts_call --> assembly
    image_call --> assembly
    assembly --> vid_file
    vid_file --> upload_task
    upload_task --> bridge_task
    niche --> cache_entry
```

Sources: [src/main.py:86-95](), [src/main.py:161-173]()

## Key Features

### YouTube Shorts Automation
The `YouTube` class handles the lifecycle of short-form content: script generation via LLMs, image synthesis, `KittenTTS` audio generation, and automated uploading using Selenium [src/main.py:142-167](). After successful upload, the system can trigger `maybe_crosspost_youtube_short` to distribute content further [src/main.py:169-173]().
*See [YouTube Shorts Automation](#3.1) for details.*

### Twitter Bot
Automates social presence by posting AI-generated content and scheduling interactions via the `schedule` library [src/main.py:13]().
*See [Twitter Bot](#3.2) for details.*

### Affiliate Marketing
The `AffiliateMarketing` module (AFM) identifies trending products and generates high-conversion pitches shared automatically through linked Twitter accounts [src/main.py:17]().
*See [Affiliate Marketing](#3.3) for details.*

### Business Outreach
The `Outreach` module combines a Go-based scraper for Google Maps data with automated email delivery [src/main.py:16]().
*See [Business Outreach](#3.4) for details.*

Sources: [README.md:22-25](), [src/main.py:26-32](), [src/main.py:169-173]()

## Technical Requirements

### Core System Requirements
*   **Python 3.12**: Required for effective functionality and dependency compatibility [README.md:17]().
*   **Go**: Required specifically for the business outreach email scraping features [README.md:37]().
*   **Firefox Browser**: Used for all Selenium-based automation tasks, requiring configured Firefox profiles [src/main.py:82]().

### Setup Overview
1.  **Environment**: Clone the repository and create a virtual environment [README.md:40-47]().
2.  **Configuration**: Copy `config.example.json` to `config.json` and populate API keys [README.md:44]().
3.  **Dependencies**: Install requirements via `pip install -r requirements.txt` [README.md:56]().

For details, see [Installation and Setup](#1.1).

Sources: [README.md:17-57]()

## Legal and License Information

MoneyPrinterV2 is licensed under the **Affero General Public License v3.0** [README.md:86](). This project is for educational purposes only; users are responsible for compliance with the terms of service of the platforms they automate [README.md:93-95]().

Sources: [README.md:86-95]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [scripts/preflight_local.py](scripts/preflight_local.py)
- [scripts/setup_local.sh](scripts/setup_local.sh)
- [src/classes/AFM.py](src/classes/AFM.py)
- [src/classes/Twitter.py](src/classes/Twitter.py)
- [src/llm_provider.py](src/llm_provider.py)

</details>



This page guides users through the technical installation of MoneyPrinterV2 (MPV2), covering dependency management, environment configuration, and system validation. MPV2 is a modular automation suite requiring specific runtimes for media processing, LLM inference, and web automation.

## System Requirements

MoneyPrinterV2 requires specific external binaries and modern runtimes for full functionality across its automation modules.

| Requirement | Version / Detail | Purpose |
|-------------|------------------|---------|
| **Python** | 3.12+ | Core application runtime and dependency management. |
| **Go** | Latest | Required to compile and run the Google Maps scraper in Business Outreach. |
| **ImageMagick** | Latest | Required by `moviepy` for subtitle rendering and text overlays [scripts/preflight_local.py:48-55](). |
| **Firefox** | Latest | Primary browser for Selenium-based automation in Twitter, AFM, and YouTube modules [src/classes/Twitter.py:14-21](). |
| **Ollama** | Latest | Local LLM server for text generation [src/llm_provider.py:1-9](). |

Sources: [scripts/preflight_local.py:48-83](), [src/classes/Twitter.py:14-21](), [src/llm_provider.py:1-9]()

## Installation Workflow

The following diagram maps the installation commands to the system components they initialize.

**Installation Logic Flow**
```mermaid
graph TD
    subgraph "Shell Commands"
        [CLONE] -- "git clone" --> [SETUP_SH]
        [SETUP_SH] -- "bash scripts/setup_local.sh" --> [VENV_CMD]
        [VENV_CMD] -- "python -m venv venv" --> [PIP_CMD]
        [PIP_CMD] -- "pip install -r requirements.txt" --> [FINISH]
    end

    subgraph "Code Entities & Files"
        [REQ_FILE] -- "requirements.txt" --> [PIP_CMD]
        [CFG_FILE] -- "config.json" --> [PREFLIGHT]
        [KITTEN] -- "KittenTTS wheel" --> [REQ_FILE]
        [PREFLIGHT] -- "scripts/preflight_local.py" --> [FINISH]
    end

    [CLONE] --> [SETUP_SH]
    [SETUP_SH] --> [VENV_CMD]
    [VENV_CMD] --> [PIP_CMD]
    [PIP_CMD] --> [REQ_FILE]
    [SETUP_SH] --> [CFG_FILE]
    [CFG_FILE] --> [PREFLIGHT]
```
Sources: [scripts/setup_local.sh:1-22](), [requirements.txt:1-18]()

### 1. Automated Setup
The recommended way to install MPV2 is via the `setup_local.sh` script. This script automates virtual environment creation, dependency installation, and initial configuration [scripts/setup_local.sh:1-22]().

```bash
git clone https://github.com/FujiwaraChoki/MoneyPrinterV2.git
cd MoneyPrinterV2
bash scripts/setup_local.sh
```
The script performs the following:
1.  **Config Initialization**: Copies `config.example.json` to `config.json` if it doesn't exist [scripts/setup_local.sh:9-12]().
2.  **Environment**: Creates a `venv/` directory and upgrades `pip` [scripts/setup_local.sh:14-21]().
3.  **Dependencies**: Installs all packages from `requirements.txt` [scripts/setup_local.sh:22-22]().
4.  **Auto-Configuration**: Detects the `magick` (ImageMagick) path and existing Firefox profiles to populate `config.json` [scripts/setup_local.sh:24-35]().

Sources: [scripts/setup_local.sh:9-35]()

### 2. Dependency Breakdown
Key packages installed via `requirements.txt` include:
*   `moviepy`: Video editing and assembly [requirements.txt:12-12]()
*   `selenium` & `selenium_firefox`: Web automation for uploads and scraping [requirements.txt:9-10]()
*   `faster-whisper`: High-performance local transcription [requirements.txt:16-16]()
*   `kittentts`: Local text-to-speech engine installed as a remote wheel [requirements.txt:5-5]()
*   `ollama`: Python client for interacting with the local LLM server [requirements.txt:11-11]()

Sources: [requirements.txt:1-19]()

## Configuration

### Initializing config.json
The system relies on `config.json` for API keys, model paths, and browser profiles. The `setup_local.sh` script attempts to pick a reasonable default Ollama model by querying the local server's `/api/tags` endpoint [scripts/setup_local.sh:70-103]().

### Component Association
The configuration file links high-level user settings to internal Python classes and external services.

**Configuration Mapping**
```mermaid
classDiagram
    class "config.json" {
        +stt_provider: "local_whisper"
        +ollama_base_url: "http://127.0.0.1:11434"
        +firefox_profile: path
        +imagemagick_path: path
        +nanobanana2_api_key: string
    }
    class "src/llm_provider.py" {
        +generate_text()
        +_client()
    }
    class "src/classes/Twitter.py" {
        +Twitter(account_uuid, fp_profile_path)
        +post()
    }
    class "src/classes/AFM.py" {
        +AffiliateMarketing(affiliate_link, fp_profile_path)
        +scrape_product_information()
    }
    "config.json" --> "src/llm_provider.py" : "ollama_base_url"
    "config.json" --> "src/classes/Twitter.py" : "firefox_profile"
    "config.json" --> "src/classes/AFM.py" : "firefox_profile"
```
Sources: [scripts/preflight_local.py:44-91](), [src/llm_provider.py:8-9](), [src/classes/Twitter.py:49-62](), [src/classes/AFM.py:44-68]()

## Preflight System Check

The `preflight_local.py` script validates the environment to ensure all components are reachable and correctly configured.

1.  **Config Validation**: Ensures `config.json` exists and is valid JSON [scripts/preflight_local.py:35-40]().
2.  **Binary Paths**: Verifies `imagemagick_path` for `moviepy` compatibility [scripts/preflight_local.py:48-55]().
3.  **LLM Connectivity**: Pings the `ollama_base_url` and checks for available models via `_client().list()` logic [scripts/preflight_local.py:67-83](), [src/llm_provider.py:19-20]().
4.  **Browser Profiles**: Checks if the specified `firefox_profile` directory exists, which is critical for persistent sessions in the `Twitter` and `AffiliateMarketing` classes [scripts/preflight_local.py:57-65](), [src/classes/AFM.py:53-60]().
5.  **Image Generation**: Validates the `nanobanana2_api_key` or `GEMINI_API_KEY` environment variable for AI image synthesis [scripts/preflight_local.py:85-96]().

Run the check manually:
```bash
python scripts/preflight_local.py
```
Sources: [scripts/preflight_local.py:34-124](), [src/llm_provider.py:19-20](), [src/classes/AFM.py:53-60]()

## Finalizing for First Use

Once preflight passes, the system is ready. The `Twitter` and `AFM` classes will use the configured Firefox profile to perform automated tasks. The `Twitter.post()` method specifically targets the compose URL and interacts with the DOM to submit content [src/classes/Twitter.py:86-136](). Similarly, the `AffiliateMarketing` class initializes its own browser instance using the same profile to scrape product data and bridge to the `Twitter` class for sharing [src/classes/AFM.py:65-68](), [src/classes/AFM.py:159-169]().

**Execution Entry Point:**
```bash
source venv/bin/activate
python src/main.py
```
Sources: [scripts/setup_local.sh:119-119](), [src/classes/Twitter.py:86-136](), [src/classes/AFM.py:159-169]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main.py](src/main.py)

</details>



This guide walks through setting up and executing your first automation workflows in MoneyPrinterV2. It focuses on the technical setup process and demonstrates how to instantiate the core automation classes via the `src/main.py` entry point.

## Prerequisites

Before installing MoneyPrinterV2, ensure you have:

- **Python 3.12** (Required for effective functioning) [[README.md:17-17]()]
- **Firefox Browser**: Installed on your system for Selenium automation.
- **Go Programming Language**: Optional, required only if you plan to use the `Outreach` module for scraping businesses [[README.md:37-37]()].

Sources: [[README.md:17-37]()]

## Installation

Follow these steps to install MoneyPrinterV2:

1. **Clone the repository**:
```bash
git clone https://github.com/FujiwaraChoki/MoneyPrinterV2.git
cd MoneyPrinterV2
```

2. **Copy the configuration file**:
```bash
cp config.example.json config.json
```

3. **Create and activate a virtual environment**:
```bash
python -m venv venv

# Windows
.\venv\Scripts\activate

# Unix/macOS
source venv/bin/activate
```

4. **Install requirements**:
```bash
pip install -r requirements.txt
```

Sources: [[README.md:39-57]()]

## Running the Application

To start the interactive menu, execute the main entry point:

```bash
python src/main.py
```

### Application Entry Flow

The `main()` function in `src/main.py` serves as the primary orchestrator. It uses a `while` loop to display the `OPTIONS` menu defined in `src/constants.py`.

**Main Menu Orchestration**
```mermaid
flowchart TD
    Start["python src/main.py"] --> Main["main() function"]
    Main --> Loop["Menu Loop (while not valid_input)"]
    Loop --> Display["Display OPTIONS from src/constants.py"]
    Display --> Input["User selects option (1-5)"]
    
    Input -- "1" --> YT["YouTube Shorts Automater"]
    Input -- "2" --> TW["Twitter Bot"]
    Input -- "3" --> AFM["Affiliate Marketing"]
    Input -- "4" --> OR["Outreach"]
    Input -- "5" --> Exit["Quit"]

    YT --> YT_Flow["get_accounts('youtube')"]
    TW --> TW_Flow["get_accounts('twitter')"]
```

Sources: [[src/main.py:21-68]()]

## Feature Quick Guides

### 1. YouTube Shorts Automation

When selecting option `1`, the system checks for cached accounts using `get_accounts("youtube")` [[src/main.py:71-71]()].

**First Run Setup**:
1. If no account exists, you will be prompted to create one [[src/main.py:73-75]()].
2. The system generates a `uuid4()` for the account ID [[src/main.py:78-78]()].
3. You must provide a **Firefox profile path**, **nickname**, **niche**, and **language** [[src/main.py:81-84]()].
4. Data is persisted via `add_account("youtube", account_data)` [[src/main.py:95-95]()].

**Triggering a Run**:
Once an account is selected, the `YouTube` class is instantiated [[src/main.py:142-148]()]. Selecting "Generate and Upload Video" (Option 1 in `YOUTUBE_OPTIONS`) triggers:
- `youtube.generate_video(tts)`: Orchestrates script, audio, and video assembly [[src/main.py:164-164]()].
- `youtube.upload_video()`: Uses Selenium to automate the YouTube Studio upload process [[src/main.py:167-167]()].
- `maybe_crosspost_youtube_short()`: If upload succeeds, the system may trigger Post Bridge for cross-platform distribution [[src/main.py:169-173]()].

Sources: [[src/main.py:68-174]()]

### 2. Twitter Bot

Selecting option `2` initiates the Twitter module.

**Account Setup**:
Similar to YouTube, it retrieves accounts via `get_accounts("twitter")`. You must provide a Firefox profile and a **topic** for the AI to post about.

**Execution**:
The `Twitter` class handles the browser session.
- **Post something**: Calls `twitter.post()`, which generates a response using the configured LLM and types it into the Twitter web interface.

Sources: [[src/main.py:13-13]()]

### 3. Affiliate Marketing (AFM)

The `AffiliateMarketing` module (Option 3) links products to Twitter accounts for automated promotion.

**Workflow**:
1. **Add Product**: Provide an Amazon affiliate link and link it to an existing Twitter account ID.
2. **Start Promotion**: The system instantiates `AffiliateMarketing` with the product link and the linked Twitter account's Firefox profile.
3. **Pitch Generation**: It scrapes the product page and generates a promotional pitch to share on Twitter.

Sources: [[src/main.py:17-17]()]

### 4. Business Outreach

The `Outreach` module (Option 4) is the most automated "set and forget" feature.

**Execution**:
- Instantiates the `Outreach` class.
- Calls `outreach.start()`.
- This triggers the Go-based scraper to find local businesses and uses `yagmail` (if configured in `config.json`) to send cold emails.

Sources: [[src/main.py:16-16]()]

## Automation Class Architecture

The following diagram bridges the high-level menu options to the specific class entities defined in the codebase.

**Code Entity Mapping**
```mermaid
classDiagram
    class MainEntry {
        +main()
    }
    class YouTube {
        +id: str
        +firefox_profile: str
        +niche: str
        +generate_video(tts)
        +upload_video()
    }
    class Twitter {
        +id: str
        +firefox_profile: str
        +topic: str
        +post()
    }
    class AffiliateMarketing {
        +affiliate_link: str
        +twitter_account: Twitter
        +generate_pitch()
    }
    class Outreach {
        +start()
    }

    MainEntry --> YouTube : "Option 1"
    MainEntry --> Twitter : "Option 2"
    MainEntry --> AffiliateMarketing : "Option 3"
    MainEntry --> Outreach : "Option 4"
```

Sources: [[src/main.py:13-17](), [src/main.py:142-148]()]

## Technical Data Flow: First Run

This diagram illustrates the data flow when a user configures a new YouTube account and triggers their first video generation.

**Execution Sequence**
```mermaid
sequenceDiagram
    participant User
    participant Main as "src/main.py"
    participant Cache as "src/cache.py"
    participant YT as "src/classes/YouTube.py"
    participant Selenium as "WebDriver (Firefox)"

    User->>Main: "Select Option 1 (YouTube)"
    Main->>Cache: "get_accounts('youtube')"
    Cache-->>Main: "[] (Empty)"
    Main->>User: "Prompt for Niche/Profile"
    User-->>Main: "'Fitness', '/path/to/profile'"
    Main->>Cache: "add_account('youtube', data)"
    Main->>YT: "Instantiate YouTube(data)"
    YT->>Selenium: "Initialize with Profile Path"
    Main->>User: "Select 'Upload Short'"
    Main->>YT: "generate_video(TTS)"
    YT-->>Main: "video_path"
    Main->>YT: "upload_video()"
    YT->>Selenium: "Navigate to Studio & Upload"
```

Sources: [[src/main.py:71-167]()]

---

# Page: System Architecture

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

# Page: Application Flow and Entry Points

# Application Flow and Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cron.py](src/cron.py)
- [src/main.py](src/main.py)

</details>



This document covers the main application orchestration, menu systems, and execution pathways in MoneyPrinter V2. It explains how users interact with the system through the primary CLI interface and how automated execution occurs through CRON scheduling.

## Main Entry Point and Initialization

The application's primary entry point is the `main()` function in [src/main.py:21-42](). When executed, the system follows a structured initialization sequence before presenting the interactive menu interface.

### Initialization Flow

```mermaid
flowchart TD
    Start["`__main__ execution`"] --> Banner["print_banner()"]
    Banner["print_banner()"] --> FirstTime["get_first_time_running()"]
    FirstTime["get_first_time_running()"] --> Folders["assert_folder_structure()"]
    Folders["assert_folder_structure()"] --> TempClean["rem_temp_files()"]
    TempClean["rem_temp_files()"] --> Songs["fetch_songs()"]
    Songs["fetch_songs()"] --> MainLoop["while True: main()"]
    MainLoop --> MenuDisplay["Display OPTIONS menu"]
    MenuDisplay --> UserInput["Get user input"]
    UserInput --> ValidateInput["Validate input"]
    ValidateInput --> |"Valid"| ExecuteOption["Execute selected option"]
    ValidateInput --> |"Invalid"| ErrorDisplay["Display error"]
    ErrorDisplay --> MenuDisplay
    ExecuteOption --> MainLoop
```

**Application Initialization Sequence**
Sources: [src/main.py:417-436]()

The initialization process ensures all required directories exist, cleans temporary files via `rem_temp_files()` [src/main.py:426](), downloads background music assets via `fetch_songs()` [src/main.py:429](), and sets up the persistent main loop that drives user interaction.

### Core Menu System

The application presents users with five primary options defined in the `OPTIONS` constant in [src/constants.py:8-14]():

| Option | Purpose | Handler |
|--------|---------|----------|
| 1 | YouTube Shorts Automation | [src/main.py:68-216]() |
| 2 | Twitter Bot | [src/main.py:217-340]() |
| 3 | Affiliate Marketing | [src/main.py:341-400]() |
| 4 | Outreach | [src/main.py:402-407]() |
| 5 | Quit | [src/main.py:408-411]() |

Sources: [src/constants.py:8-14](), [src/main.py:52-53]()

## Account Management Flow

Each automation module requires account configuration before use. The system implements a consistent account management pattern using `get_accounts()`, `add_account()`, and `remove_account()` from the cache module.

### Account Discovery and Creation

```mermaid
flowchart TD
    ModuleStart["Module Selection"] --> CheckCache["get_accounts(type)"]
    CheckCache --> |"len() == 0"| NoAccounts["Display: No accounts found"]
    CheckCache --> |"len() > 0"| ShowTable["Display PrettyTable with accounts"]
    NoAccounts --> PromptCreate["Prompt: Create account?"]
    PromptCreate --> |"yes"| CreateAccount["Account creation flow"]
    PromptCreate --> |"no"| Return["Return to main menu"]
    CreateAccount --> AddToCache["add_account(type, data)"]
    AddToCache --> InitializeModule["Initialize module class"]
    ShowTable --> SelectAccount["User selects account"]
    SelectAccount --> InitializeModule
    InitializeModule --> ModuleLoop["Enter module-specific loop"]
```

**Account Management Pattern**
Sources: [src/main.py:71-148](), [src/main.py:220-262]()

### Account Data Structures

Each account type maintains specific data structures stored in the cache:

**YouTube Accounts:**
- `id`: UUID identifier generated via `uuid4()` [src/main.py:78]()
- `nickname`: User-friendly name [src/main.py:88]()
- `firefox_profile`: Path to Firefox profile for Selenium [src/main.py:89]()
- `niche`: Content niche/topic [src/main.py:90]()
- `language`: Content language [src/main.py:91]()
- `videos`: Array of generated video metadata [src/main.py:92]()

**Twitter Accounts:**
- `id`: UUID identifier [src/main.py:235]()
- `nickname`: User-friendly name [src/main.py:236]()
- `firefox_profile`: Path to Firefox profile [src/main.py:237]()
- `topic`: Account topic [src/main.py:238]()
- `posts`: Array of posted content history [src/main.py:239]()

Sources: [src/main.py:86-93](), [src/main.py:234-240]()

## Module Execution Patterns

Each automation module follows a consistent execution pattern with module-specific options and functionality.

### Module Option Flow

```mermaid
flowchart TD
    AccountSelected["Account Selected"] --> InitClass["Initialize module class"]
    InitClass --> ModuleLoop["while True loop"]
    ModuleLoop --> DisplayOptions["Display module OPTIONS"]
    DisplayOptions --> GetInput["Get user input"]
    GetInput --> ValidateInput["Validate input"]
    ValidateInput --> |"Valid"| ExecuteAction["Execute module action"]
    ValidateInput --> |"Invalid"| ErrorMsg["Display error"]
    ErrorMsg --> DisplayOptions
    ExecuteAction --> |"Continue"| TempCleanup["rem_temp_files()"]
    ExecuteAction --> |"Quit"| ExitModule["Break to main menu"]
    TempCleanup --> ModuleLoop
```

**Module Execution Loop Pattern**
Sources: [src/main.py:150-216](), [src/main.py:264-340]()

### YouTube Module Actions

The YouTube module provides these actions through `YOUTUBE_OPTIONS` [src/constants.py:30-35]():

1. **Upload Short** (`user_input == 1`): 
   - Calls `youtube.generate_video(tts)` [src/main.py:164]()
   - Optionally calls `youtube.upload_video()` [src/main.py:167]()
   - Triggers `maybe_crosspost_youtube_short()` if successful [src/main.py:169-173]()

2. **Show all Shorts** (`user_input == 2`):
   - Calls `youtube.get_videos()` [src/main.py:177]()
   - Displays videos in `PrettyTable` format [src/main.py:180-190]()

3. **Setup CRON Job** (`user_input == 3`):
   - Presents `YOUTUBE_CRON_OPTIONS` [src/constants.py:37-42]()
   - Configures `schedule` module jobs [src/main.py:202-211]()
   - Defines a `job()` function that runs `src/cron.py` via `subprocess.run()` [src/main.py:195-200]()

Sources: [src/main.py:154-212](), [src/constants.py:30-42]()

### Twitter Module Actions

The Twitter module provides these actions through `TWITTER_OPTIONS` [src/constants.py:16-21]():

1. **Post something** (`user_input == 1`):
   - Calls `twitter.post()` [src/main.py:277]()

2. **Show all Posts** (`user_input == 2`):
   - Calls `twitter.get_posts()` [src/main.py:280]()
   - Displays posts in `PrettyTable` format [src/main.py:283-294]()

3. **Setup CRON Job** (`user_input == 3`):
   - Presents `TWITTER_CRON_OPTIONS` [src/constants.py:23-28]()
   - Supports daily, twice daily, or thrice daily posting [src/main.py:320-334]()

Sources: [src/main.py:276-336](), [src/constants.py:16-28]()

## CRON Automation System

The system implements automated execution through the Python `schedule` library and a dedicated `src/cron.py` script.

### CRON Job Configuration

```mermaid
flowchart TD
    UserSelectsCron["User selects 'Setup CRON Job'"] --> DisplayFreq["Display frequency options"]
    DisplayFreq --> GetFrequency["Get frequency selection"]
    GetFrequency --> BuildCommand["command = f'python src/cron.py {purpose} {account_id} {model}'"]
    BuildCommand --> DefineJob["def job(): subprocess.run(command)"]
    DefineJob --> ScheduleJob["schedule.every().{frequency}.do(job)"]
    ScheduleJob --> Success["Display: 'Set up CRON Job'"]
```

**CRON Job Setup Flow**
Sources: [src/main.py:186-212](), [src/main.py:304-334]()

### CRON Execution Script

The `src/cron.py` script handles automated execution with command-line arguments. It requires an LLM model name as the third argument to ensure the generation pipeline has an active model [src/cron.py:33-39]().

**Usage Pattern:**
```bash
python src/cron.py {purpose} {account_id} {model_name}
```

**Execution Logic:**
```mermaid
flowchart TD
    CronStart["cron.py execution"] --> ParseArgs["purpose = sys.argv[1], account_id = sys.argv[2], model = sys.argv[3]"]
    ParseArgs --> SelectModel["select_model(model)"]
    SelectModel --> CheckPurpose["Check purpose value"]
    CheckPurpose --> |"twitter"| TwitterFlow["Initialize Twitter class"]
    CheckPurpose --> |"youtube"| YouTubeFlow["Initialize TTS and YouTube classes"]
    CheckPurpose --> |"other"| InvalidExit["error() and sys.exit(1)"]
    TwitterFlow --> TwitterPost["twitter.post()"]
    YouTubeFlow --> GenerateVideo["youtube.generate_video(tts)"]
    GenerateVideo --> UploadVideo["youtube.upload_video()"]
    UploadVideo --> CrossPost["maybe_crosspost_youtube_short()"]
    TwitterPost --> Success["success() if verbose"]
    CrossPost --> Success
```

**CRON Script Execution Flow**
Sources: [src/cron.py:31-97]()

## Affiliate Marketing and Outreach Entry Points

### Affiliate Marketing Flow

The Affiliate Marketing module follows a product-centric approach:

1. Checks for cached products via `get_products()` [src/main.py:344]()
2. If no products exist, prompts for an affiliate link and a Twitter account UUID [src/main.py:348-360]()
3. Creates an `AffiliateMarketing` instance [src/main.py:383]()
4. Executes `afm.generate_pitch()` and `afm.share_pitch("twitter")` [src/main.py:397-398]()

Sources: [src/main.py:344-400]()

### Outreach Entry Point

The Outreach module operates as a standalone process:

1. Creates an `Outreach()` instance [src/main.py:405]()
2. Calls `outreach.start()` [src/main.py:407]()

Sources: [src/main.py:402-407]()

## Error Handling and Exit Strategies

### Input Validation
- Catches `ValueError` exceptions for invalid menu selections [src/main.py:62-64]()
- Clears the screen and re-prompts on invalid or empty input [src/main.py:57-59]()

### Graceful Exit Points
- Main menu option 5 triggers `sys.exit(0)` [src/main.py:411]()
- Module-specific "Quit" options return to the main menu loop [src/main.py:215, 339]()

### Verbose Logging
- Uses `get_verbose()` from `src/config.py` to control output verbosity [src/cron.py:41]()
- CRON execution reports status only if verbose mode is enabled [src/cron.py:51-61, 73-91]()

Sources: [src/main.py:62-64](), [src/main.py:408-414](), [src/cron.py:31-97]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.example.json](config.example.json)
- [docs/Configuration.md](docs/Configuration.md)
- [src/config.py](src/config.py)

</details>



This document covers MoneyPrinter V2's configuration system, including the structure of the `config.json` file, the configuration access layer implemented in `src/config.py`, and how configuration parameters control system behavior across all automation modules.

## Configuration Architecture

MoneyPrinter V2 uses a centralized JSON-based configuration system that separates configuration data from application logic through a dedicated access layer.

### Configuration Entity Mapping
The following diagram maps high-level configuration concepts to their specific implementation entities in the codebase.

```mermaid
graph TB
    subgraph "Configuration Files"
        ConfigExample["config.example.json<br/>Template File"]
        ConfigJSON["config.json<br/>User Configuration"]
    end
    
    subgraph "Configuration Access Layer (src/config.py)"
        ConfigPY["config.py<br/>Configuration Module"]
        GetVerbose["get_verbose()"]
        GetOllama["get_ollama_model()"]
        GetHeadless["get_headless()"]
        GetFirefoxProfile["get_firefox_profile_path()"]
        GetEmailCreds["get_email_credentials()"]
        GetNanoBanana["get_nanobanana2_model()"]
        GetThreads["get_threads()"]
        GetPostBridge["get_post_bridge_config()"]
        OtherGetters["...other getter functions"]
    end
    
    subgraph "Application Modules"
        MainPY["src/main.py<br/>Application Entry"]
        YouTubePY["src/lib/youtube.py<br/>YouTube Automation"]
        TwitterPY["src/lib/twitter.py<br/>Twitter Automation"]
        AffiliatePY["src/lib/afm.py<br/>Affiliate Marketing"]
        OutreachPY["src/lib/outreach.py<br/>Business Outreach"]
        PostBridgeInt["src/post_bridge_integration.py<br/>Crossposting"]
    end
    
    ConfigExample --> |"User copies"| ConfigJSON
    ConfigJSON --> ConfigPY
    
    ConfigPY --> GetVerbose
    ConfigPY --> GetOllama
    ConfigPY --> GetHeadless
    ConfigPY --> GetFirefoxProfile
    ConfigPY --> GetEmailCreds
    ConfigPY --> GetNanoBanana
    ConfigPY --> GetThreads
    ConfigPY --> GetPostBridge
    ConfigPY --> OtherGetters
    
    MainPY --> GetVerbose
    MainPY --> GetHeadless
    YouTubePY --> GetOllama
    YouTubePY --> GetNanoBanana
    TwitterPY --> GetOllama
    AffiliatePY --> GetOllama
    OutreachPY --> GetEmailCreds
    PostBridgeInt --> GetPostBridge
```

Sources: [src/config.py:1-405](), [config.example.json:1-42](), [docs/Configuration.md:1-107]()

## Configuration File Structure

The configuration system centers around the `config.json` file located in the project root directory. Users create this file by copying `config.example.json` and modifying values as needed. [docs/Configuration.md:3-4]()

### Core Configuration Categories

| Category | Parameters | Purpose |
|----------|------------|---------|
| **System Behavior** | `verbose`, `headless`, `threads` | Controls application logging, browser visibility, and performance. [docs/Configuration.md:7-17]() |
| **Browser Integration** | `firefox_profile`, `headless` | Manages Firefox profile persistence and browser automation. [docs/Configuration.md:8-9]() |
| **AI Models** | `ollama_model`, `nanobanana2_model` | Configures local LLM and image generation services. [docs/Configuration.md:11-15]() |
| **Platform Settings** | `twitter_language`, `is_for_kids` | Platform-specific content parameters. [docs/Configuration.md:12-18]() |
| **External Services** | `assembly_ai_api_key`, `google_maps_scraper` | API keys and external tool configurations. [docs/Configuration.md:19-36]() |
| **Email Configuration** | `email` object | SMTP settings for outreach functionality. [docs/Configuration.md:21-25]() |
| **Resource Management** | `zip_url`, `font`, `imagemagick_path` | External resource locations and tools. [docs/Configuration.md:20-39]() |
| **Post Bridge** | `post_bridge` object | Cross-posting settings for TikTok and Instagram. [docs/Configuration.md:41-46]() |

### Environment Variable Fallbacks
The system supports environment variables for sensitive keys to avoid hardcoding them in `config.json`.
- `GEMINI_API_KEY`: Used as a fallback if `nanobanana2_api_key` is empty in `config.json`. [src/config.py:124-124](), [docs/Configuration.md:97-97]()
- `POST_BRIDGE_API_KEY`: Used as a fallback if `post_bridge.api_key` is empty. [docs/Configuration.md:98-98]()

Sources: [config.example.json:1-42](), [docs/Configuration.md:5-107](), [src/config.py:122-124]()

## Configuration Access Layer

The `src/config.py` module provides a centralized access layer for configuration parameters through dedicated getter functions. This approach ensures consistent configuration access across the application.

### File System Management
The configuration module manages project directory structure and validates the runtime environment:
- `assert_folder_structure()`: Creates the `.mp` temporary directory if missing. [src/config.py:10-22]()
- `get_first_time_running()`: Detects initial application setup by checking for the `.mp` folder. [src/config.py:23-30]()
- `ROOT_DIR`: Defines the project root directory path. [src/config.py:8-8]()

### Configuration Data Flow
The following diagram illustrates how the `src/config.py` getter functions interact with the JSON storage and external environment.

```mermaid
graph LR
    subgraph "System Configuration"
        GetVerbose["get_verbose()"]
        GetHeadless["get_headless()"]
        GetThreads["get_threads()"]
    end
    
    subgraph "Browser Configuration"
        GetFirefoxProfile["get_firefox_profile_path()"]
    end
    
    subgraph "AI Model Configuration"
        GetOllama["get_ollama_model()"]
        GetNanoBanana["get_nanobanana2_model()"]
        GetNanoKey["get_nanobanana2_api_key()"]
    end
    
    subgraph "Platform Configuration"
        GetTwitterLang["get_twitter_language()"]
        GetIsForKids["get_is_for_kids()"]
        GetPostBridge["get_post_bridge_config()"]
    end
    
    subgraph "External Services"
        GetEmailCreds["get_email_credentials()"]
        GetAssemblyAI["get_assemblyai_api_key()"]
        GetGoogleMaps["get_google_maps_scraper_zip_url()"]
    end
    
    subgraph "Resource Management"
        GetFont["get_font()"]
        GetImageMagick["get_imagemagick_path()"]
        GetZipURL["get_zip_url()"]
    end

    ENV["OS Environment"] -.-> GetNanoKey
    ConfigJSON["config.json"] --> GetVerbose
    ConfigJSON --> GetHeadless
    ConfigJSON --> GetThreads
    ConfigJSON --> GetFirefoxProfile
    ConfigJSON --> GetOllama
    ConfigJSON --> GetNanoBanana
    ConfigJSON --> GetTwitterLang
    ConfigJSON --> GetIsForKids
    ConfigJSON --> GetEmailCreds
    ConfigJSON --> GetAssemblyAI
    ConfigJSON --> GetGoogleMaps
    ConfigJSON --> GetFont
    ConfigJSON --> GetImageMagick
    ConfigJSON --> GetZipURL
    ConfigJSON --> GetPostBridge
```

Sources: [src/config.py:42-405]()

## AI Model Configuration

MoneyPrinter V2 supports local and cloud AI models for different content generation tasks.

### Local Language Models (Ollama)
The system uses Ollama for text generation (scripts, tweets, pitches).
- `ollama_base_url`: Default is `http://127.0.0.1:11434`. [src/config.py:80-80]()
- `ollama_model`: If left empty, the application will prompt the user to select from available local models at runtime. [docs/Configuration.md:11-11](), [src/config.py:90-90]()

### Image Generation (Nano Banana 2)
The system uses the Nano Banana 2 (Gemini-based) API for image synthesis.
- `nanobanana2_model`: Default is `gemini-3.1-flash-image-preview`. [src/config.py:134-134]()
- `nanobanana2_aspect_ratio`: Default is `9:16` for vertical video formats. [src/config.py:144-144]()

### Transcription (STT)
Users can choose between local and cloud-based Speech-to-Text:
- `stt_provider`: Options are `local_whisper` or `third_party_assemblyai`. [docs/Configuration.md:30-32]()
- `whisper_model`: Local models like `base`, `small`, `medium`, or `large-v3`. [docs/Configuration.md:33-33]()

Sources: [docs/Configuration.md:10-37](), [src/config.py:72-145]()

## Configuration Flow and Validation

### Default Value Handling
Several configuration functions implement fallback logic for missing or optional parameters:
- `get_scraper_timeout()`: Defaults to 300 seconds if the value is null or missing. [src/config.py:204-204]()
- `get_script_sentence_length()`: Returns the value from `config.json` [docs/Configuration.md:84-84]().
- `get_tts_voice()`: Defaults to `Jasper` if not specified. [src/config.py:234-234]()

### Email and External Service Configuration
- **SMTP Structure**: Accessed via `get_email_credentials()`, which returns a dictionary containing `smtp_server`, `smtp_port`, `username`, and `password`. [src/config.py:32-40]()
- **Outreach Templates**:
    - `outreach_message_subject`: Subject line for emails. [src/config.py:214-214]()
    - `outreach_message_body_file`: Path to an HTML file used for the email body. [src/config.py:224-224]()

### Post Bridge Configuration
The configuration access for Post Bridge handles nested object retrieval and API key fallback from environment variables. [docs/Configuration.md:41-46](), [docs/Configuration.md:98-98]()

Sources: [src/config.py:32-40](), [src/config.py:204-234](), [docs/Configuration.md:41-46](), [docs/Configuration.md:66-75]()

---

# Page: Data Persistence and Caching

# Data Persistence and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [scripts/upload_video.sh](scripts/upload_video.sh)
- [src/cache.py](src/cache.py)

</details>



This document covers MoneyPrinter V2's data persistence and caching system, which manages temporary storage for account information, content history, and operational state across automation modules. The caching system provides JSON-based storage for account credentials, product catalogs, and CSV-based storage for scraping results.

For information about configuration management, see [Configuration Management](2.2). For details about utility functions and resource management, see [Utilities and Support Systems](2.4).

## Cache Architecture Overview

MoneyPrinter V2 implements a file-based caching system that maintains persistent state for different automation modules. The cache system uses JSON and CSV files stored in a dedicated `.mp` directory and provides type-specific storage for accounts, products, and results.

```mermaid
graph TB
    subgraph "Cache Directory Structure"
        CacheRoot[".mp/ Cache Root Directory"]
        TwitterCache["twitter.json Twitter Account Data"]
        YouTubeCache["youtube.json YouTube Account Data"]
        AFMCache["afm.json Affiliate Marketing Products"]
        ScraperCache["scraper_results.csv Business Scraper Results"]
    end
    
    subgraph "src/cache.py Functions"
        GetCachePath["get_cache_path()"]
        GetTwitterPath["get_twitter_cache_path()"]
        GetYoutubePath["get_youtube_cache_path()"]
        GetAFMPath["get_afm_cache_path()"]
        GetResultsPath["get_results_cache_path()"]
    end
    
    subgraph "Cache Operations"
        GetAccounts["get_accounts(provider)"]
        AddAccount["add_account(provider, account)"]
        RemoveAccount["remove_account(provider, account_id)"]
        GetProducts["get_products()"]
        AddProduct["add_product(product)"]
    end
    
    GetCachePath --> CacheRoot
    GetTwitterPath --> TwitterCache
    GetYoutubePath --> YouTubeCache
    GetAFMPath --> AFMCache
    GetResultsPath --> ScraperCache
    
    GetAccounts --> TwitterCache
    GetAccounts --> YouTubeCache
    AddAccount --> TwitterCache
    AddAccount --> YouTubeCache
    RemoveAccount --> TwitterCache
    
    GetProducts --> AFMCache
    AddProduct --> AFMCache
```

Sources: [src/cache.py:7-41](), [src/cache.py:186-193](), [src/cache.py:63-184]()

## Cache File Structure

The caching system organizes data into provider-specific JSON files with standardized schemas. Each cache file follows a consistent structure for its respective data type. The `.mp/` directory is explicitly ignored by version control to prevent leaking account credentials or local session data [.gitignore:3-3]().

### Account Cache Schema

Both Twitter and YouTube account caches follow the same JSON structure, managed by `add_account` and `get_accounts` in `src/cache.py`: [src/cache.py:63-117]()

```json
{
  "accounts": [
    {
      "id": "account_identifier",
      "username": "account_username",
      "profile_data": {},
      "metadata": {}
    }
  ]
}
```

### Product Cache Schema

The Affiliate Marketing cache stores product information in `afm.json`, managed by `add_product` and `get_products` in `src/cache.py`: [src/cache.py:144-184]()

```json
{
  "products": [
    {
      "id": "product_identifier",
      "url": "amazon_product_url",
      "title": "product_title",
      "price": "product_price",
      "metadata": {}
    }
  ]
}
```

Sources: [src/cache.py:77-80](), [src/cache.py:114-117](), [src/cache.py:153-156](), [src/cache.py:181-184](), [.gitignore:3-3]()

## Account Management Caching

The account caching system manages authentication state and profile information for social media platforms. It provides provider-agnostic functions for account storage and retrieval by resolving paths via `get_provider_cache_path(provider)`. [src/cache.py:43-61]()

```mermaid
flowchart TD
    subgraph "Account Cache Operations"
        GetAccountsFunc["get_accounts(provider)"]
        AddAccountFunc["add_account(provider, account)"]
        RemoveAccountFunc["remove_account(provider, account_id)"]
    end
    
    subgraph "Provider Selection"
        TwitterProvider["provider == 'twitter'"]
        YouTubeProvider["provider == 'youtube'"]
    end
    
    subgraph "Cache File Operations"
        TwitterJSON["twitter.json Twitter Account Storage"]
        YouTubeJSON["youtube.json YouTube Account Storage"]
        FileCreate["Auto-create if missing Empty accounts array"]
        JSONRead["json.load() operations"]
        JSONWrite["json.dump() operations"]
    end
    
    GetAccountsFunc --> TwitterProvider
    GetAccountsFunc --> YouTubeProvider
    AddAccountFunc --> TwitterProvider
    AddAccountFunc --> YouTubeProvider
    
    TwitterProvider --> TwitterJSON
    YouTubeProvider --> YouTubeJSON
    
    TwitterJSON --> FileCreate
    YouTubeJSON --> FileCreate
    TwitterJSON --> JSONRead
    YouTubeJSON --> JSONRead
    TwitterJSON --> JSONWrite
    YouTubeJSON --> JSONWrite
```

### Account Retrieval Process

The `get_accounts()` function implements automatic cache file creation and safe JSON parsing:

| Operation | Implementation | Error Handling |
|-----------|---------------|----------------|
| File Check | `os.path.exists(cache_path)` | Auto-create with empty structure [src/cache.py:75-80]() |
| JSON Parse | `json.load(file)` | Return empty list if `parsed` is `None` [src/cache.py:82-86]() |
| Data Access | `parsed['accounts']` | Return empty list if key missing [src/cache.py:88-92]() |

External scripts like `scripts/upload_video.sh` utilize these cache files by parsing the JSON directly to list available accounts for the user [scripts/upload_video.sh:12-21]().

Sources: [src/cache.py:63-92](), [src/cache.py:94-117](), [src/cache.py:119-142](), [scripts/upload_video.sh:12-21]()

## Product Caching for Affiliate Marketing

The product caching system manages Amazon affiliate product information used by the Affiliate Marketing module. It stores product metadata, URLs, and promotional content in `afm.json`.

### Product Management Operations

The affiliate marketing cache provides specialized functions for product management:

- `get_products()`: Retrieves all cached products from `afm.json`. [src/cache.py:144-162]()
- `add_product()`: Appends new product data to the cache. [src/cache.py:164-184]()
- **Auto-initialization**: Creates empty cache structure when the file is missing. [src/cache.py:151-156]()

Sources: [src/cache.py:16-23](), [src/cache.py:144-184]()

## Scraper Results and Temporary Data

The system also manages persistence for lead generation results and temporary file cleanup.

### Business Scraper Results
The `Outreach` class interacts with `scraper_results.csv` located in the cache directory. The `get_results_cache_path()` function provides the absolute path to this file [src/cache.py:186-193](). During the outreach process, the system reads and updates this CSV file to persist extracted email addresses for scraped business leads.

### Temporary File Management
The `rem_temp_files()` utility in `src/utils.py` manages the cleanup of the `.mp` directory. It iterates through all files in the cache directory and removes any file that does not have a `.json` extension, ensuring that temporary video assets or logs are purged while preserving persistent account and product caches.

Sources: [src/cache.py:186-193]()

## Cache Directory Management

The caching system uses a centralized directory structure rooted in the `.mp` folder. The `get_cache_path()` function identifies this directory relative to the `ROOT_DIR` [src/cache.py:7-14]().

### Cache Path Resolution

| Function | Purpose | Returns |
|----------|---------|---------|
| `get_cache_path()` | Root cache directory | `ROOT_DIR/.mp` [src/cache.py:7-14]() |
| `get_twitter_cache_path()` | Twitter account cache | `.mp/twitter.json` [src/cache.py:25-32]() |
| `get_youtube_cache_path()` | YouTube account cache | `.mp/youtube.json` [src/cache.py:34-41]() |
| `get_afm_cache_path()` | Affiliate products cache | `.mp/afm.json` [src/cache.py:16-23]() |
| `get_results_cache_path()` | Scraper results cache | `.mp/scraper_results.csv` [src/cache.py:186-193]() |

Sources: [src/cache.py:5-41](), [src/cache.py:186-193]()

## Data Flow and Module Integration

The caching system serves as a persistence layer between automation modules and their operational state.

```mermaid
flowchart TB
    subgraph "Automation Modules"
        YouTubeClass["YouTube Automation Module"]
        TwitterClass["Twitter Automation Module"]
        AFMClass["Affiliate Marketing Module"]
        OutreachClass["Business Outreach Module"]
    end
    
    subgraph "Cache Layer"
        CachePy["src/cache.py Persistence Functions"]
    end
    
    subgraph "Cache Storage"
        YouTubeJSON["youtube.json Account History"]
        TwitterJSON["twitter.json Account History"]
        AFMJSON["afm.json Product Catalog"]
        ScraperCSV["scraper_results.csv Contact Data"]
    end
    
    YouTubeClass --> |"get_accounts('youtube') add_account('youtube', data)"| CachePy
    TwitterClass --> |"get_accounts('twitter') add_account('twitter', data)"| CachePy
    AFMClass --> |"get_products() add_product(data)"| CachePy
    OutreachClass --> |"get_results_cache_path()"| CachePy
    
    CachePy --> YouTubeJSON
    CachePy --> TwitterJSON
    CachePy --> AFMJSON
    CachePy --> ScraperCSV
```

The cache system provides a unified interface for persistent storage while maintaining separation between different automation domains. Each module accesses only its relevant cache data through provider-specific function calls or path getters.

Sources: [src/cache.py:1-193]()

---

# Page: Utilities and Support Systems

# Utilities and Support Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [assets/banner.txt](assets/banner.txt)
- [fonts/bold_font.ttf](fonts/bold_font.ttf)
- [src/art.py](src/art.py)
- [src/classes/Outreach.py](src/classes/Outreach.py)
- [src/status.py](src/status.py)
- [src/utils.py](src/utils.py)

</details>



This page documents the utility functions, status logging infrastructure, resource management systems, and supporting assets that provide foundational services across the MoneyPrinter V2 platform. These systems handle common operations like logging, file management, resource downloading, and process cleanup.

For core application orchestration and entry points, see [Application Flow and Entry Points](2.1). For configuration parameter management, see [Configuration Management](2.2). For data persistence mechanisms, see [Data Persistence and Caching](2.3).

## Status Logging System

The status logging system provides consistent, color-coded console output throughout the application using the `src/status.py` module. This system standardizes user feedback across all automation modules.

### Status Message Flow
The following diagram illustrates how the status logging system bridges the natural language output seen by users with the underlying code entities.

```mermaid
graph TD
    subgraph "Natural Language Space (User Feedback)"
        err_msg["'Error occurred while...'"]
        succ_msg["'Finished successfully'"]
        info_msg["'Fetching songs...'"]
        warn_msg["'Skipping suspicious path'"]
        ques_msg["'Enter your choice:'"]
    end
    
    subgraph "Code Entity Space [src/status.py]"
        error_func["error(message)"]
        success_func["success(message)"]
        info_func["info(message)"]
        warning_func["warning(message)"]
        question_func["question(message)"]
    end
    
    subgraph "Implementation [termcolor]"
        red_text["colored(..., 'red')"]
        green_text["colored(..., 'green')"]
        magenta_text["colored(..., 'magenta')"]
        yellow_text["colored(..., 'yellow')"]
    end
    
    err_msg -.-> error_func
    succ_msg -.-> success_func
    info_msg -.-> info_func
    warn_msg -.-> warning_func
    ques_msg -.-> question_func
    
    error_func --> red_text
    success_func --> green_text
    info_func --> magenta_text
    warning_func --> yellow_text
    question_func --> magenta_text
```

**Status Message Functions**

| Function | Purpose | Color | Emoji |
|----------|---------|-------|-------|
| `error()` | Error messages | Red | ❌ |
| `success()` | Success confirmations | Green | ✅ |
| `info()` | Informational messages | Magenta | ℹ️ |
| `warning()` | Warning notices | Yellow | ⚠️ |
| `question()` | User input prompts | Magenta | ❓ |

All functions accept a `show_emoji` parameter to control emoji display, with emoji enabled by default [src/status.py:3-71](). The `question()` function utilizes Python's `input()` to return user data as a string [src/status.py:71]().

**Sources:** [src/status.py:1-71]()

## Resource Management Utilities

The `src/utils.py` module provides core utility functions for managing system resources, temporary files, and external assets. These functions support the content generation pipeline and system maintenance operations.

**Core Utility Functions**

| Function | Purpose | Implementation Detail |
|----------|---------|-----------------------|
| `close_running_selenium_instances()` | Terminates Firefox/Selenium processes | Uses `taskkill` (Windows) or `pkill` (Unix) [src/utils.py:24-27]() |
| `build_url()` | Constructs YouTube video URLs | Returns `https://www.youtube.com/watch?v={id}` [src/utils.py:45]() |
| `rem_temp_files()` | Cleans temporary files in `.mp/` | Deletes all non-JSON files in the `.mp` directory [src/utils.py:61-62]() |
| `fetch_songs()` | Downloads background music assets | Downloads ZIP from config URL and extracts audio files [src/utils.py:90-115]() |
| `choose_random_song()` | Selects random song from library | Uses `random.choice` on files in `Songs/` [src/utils.py:154]() |

### Song Fetching Logic
The `fetch_songs()` function checks for an existing `Songs/` directory. If audio files (mp3, wav, m4a, etc.) are already present, it exits early to save bandwidth [src/utils.py:81-88](). It validates zip contents against `SAFE_EXTENSIONS` [src/utils.py:105]() and prevents path traversal attacks by checking for ".." or leading slashes in filenames [src/utils.py:112-114]().

**Sources:** [src/utils.py:1-159](), [src/status.py:1-58]()

## Asset Management System

MoneyPrinter V2 manages several categories of supporting assets required for content generation. These assets are organized in dedicated directories and managed through utility functions.

### Resource to Code Mapping
This diagram maps the physical file system assets to the code entities that interact with them.

```mermaid
graph LR
    subgraph "File System Space"
        font_file["fonts/bold_font.ttf"]
        song_files["Songs/*.mp3"]
        mp_temp[".mp/*"]
        banner_txt["assets/banner.txt"]
    end

    subgraph "Code Entity Space"
        MoviePy["MoviePy (External)"]
        fetch_songs["fetch_songs() [src/utils.py]"]
        rem_temp["rem_temp_files() [src/utils.py]"]
        print_banner["print_banner() [src/art.py]"]
    end

    font_file --- MoviePy
    song_files --- fetch_songs
    mp_temp --- rem_temp
    banner_txt --- print_banner
```

**Asset Directory Structure**

| Directory | Purpose | Managed By |
|-----------|---------|------------|
| `fonts/` | TTF font files for subtitles | Included in repo (e.g., `bold_font.ttf`) [fonts/bold_font.ttf:1-1]() |
| `Songs/` | Background music library | `fetch_songs()` [src/utils.py:75]() |
| `.mp/` | Temporary generated content | `rem_temp_files()` [src/utils.py:56]() |
| `assets/` | Static UI elements | `print_banner()` [src/art.py:11]() |

The `src/art.py` module provides the `print_banner()` function, which reads the ASCII art from `assets/banner.txt` and prints it in green using the `termcolor` library [src/art.py:11-12]().

**Sources:** [src/utils.py:48-159](), [src/art.py:1-12](), [assets/banner.txt:1-9](), [fonts/bold_font.ttf:1-1]()

## Browser Automation Support

Browser automation utilities provide cross-platform process management for Selenium-based operations. These utilities ensure clean browser state management across YouTube and Twitter automation tasks.

The `close_running_selenium_instances()` function handles cleanup of browser automation processes across different operating systems [src/utils.py:13-33](). This prevents resource leaks and session conflicts when running multiple automation tasks or recovering from interrupted operations.

**Browser Process Management Flow:**
1. **Platform Detection**: Uses `platform.system()` to determine if the environment is "Windows" [src/utils.py:24]().
2. **Command Selection**: 
   - Windows: `taskkill /f /im firefox.exe` [src/utils.py:25]().
   - Others: `pkill firefox` [src/utils.py:27]().
3. **Execution**: Uses `os.system()` to execute the termination command.
4. **Logging**: Reports progress via `info()`, `success()`, or `error()` [src/utils.py:21-32]().

**Sources:** [src/utils.py:13-33](), [src/status.py:1-58]()

## External Scraper Management

The `Outreach` class in `src/classes/Outreach.py` manages the lifecycle of the external Go-based Google Maps scraper. It handles environment verification, building, and executing the scraper binary.

**Key Scraper Methods:**
- `is_go_installed()`: Verifies the `go` command is available in the system path [src/classes/Outreach.py:49-61]().
- `unzip_file()`: Downloads the scraper ZIP and extracts it, validating against suspicious paths [src/classes/Outreach.py:63-83]().
- `build_scraper()`: Runs `go mod download` and `go build` to generate a platform-specific binary (`google-maps-scraper.exe` on Windows or `google-maps-scraper` on Unix) [src/classes/Outreach.py:85-115]().
- `run_scraper_with_args_for_30_seconds()`: Executes the binary with a timeout (default 300s) using `subprocess.run` [src/classes/Outreach.py:116-146]().
- `set_email_for_website()`: A utility that extracts emails from websites using the regex pattern `\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b` and updates a CSV file [src/classes/Outreach.py:163-198]().

**Sources:** [src/classes/Outreach.py:19-206]()

---

# Page: Automation Features

# Automation Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main.py](src/main.py)

</details>



This document provides a technical overview of MoneyPrinter V2's four core automation modules and their integration architecture. The system implements automated content generation, social media management, affiliate marketing, and business outreach through a unified command-line interface with CRON scheduling capabilities.

For installation and initial setup requirements, see [Installation and Setup](#1.1). For detailed implementation of individual modules, see [YouTube Shorts Automation](#3.1), [Twitter Bot](#3.2), [Affiliate Marketing](#3.3), and [Business Outreach](#3.4).

## Automation Module Architecture

MPV2 implements four distinct automation modules that operate independently while sharing common infrastructure components. Each module provides both interactive and scheduled execution modes through a centralized orchestration system.

### Module Architecture Overview

```mermaid
graph TB
    subgraph "Main Orchestrator [src/main.py]"
        MainPy["main.py"]
        MainFunc["main()"]
        MenuSystem["Menu System"]
    end
    
    subgraph "Automation Modules" 
        YouTubeClass["classes.YouTube.YouTube"]
        TwitterClass["classes.Twitter.Twitter"]
        AFMClass["classes.AFM.AffiliateMarketing"]
        OutreachClass["classes.Outreach.Outreach"]
    end
    
    subgraph "Shared Infrastructure"
        TTSClass["classes.Tts.TTS"]
        CacheSystem["cache.py"]
        ConfigSystem["config.py"]
        CronPy["cron.py"]
        PostBridge["post_bridge_integration.py"]
    end
    
    subgraph "Constants and Options [src/constants.py]"
        OPTIONS["OPTIONS"]
        YOUTUBE_OPTIONS["YOUTUBE_OPTIONS"]
        TWITTER_OPTIONS["TWITTER_OPTIONS"]
        YOUTUBE_CRON_OPTIONS["YOUTUBE_CRON_OPTIONS"]
        TWITTER_CRON_OPTIONS["TWITTER_CRON_OPTIONS"]
    end
    
    MainPy --> MainFunc
    MainFunc --> MenuSystem
    MenuSystem --> OPTIONS
    
    MainFunc --> YouTubeClass
    MainFunc --> TwitterClass
    MainFunc --> AFMClass
    MainFunc --> OutreachClass
    
    YouTubeClass --> TTSClass
    YouTubeClass --> CacheSystem
    YouTubeClass --> PostBridge
    TwitterClass --> CacheSystem
    AFMClass --> TwitterClass
    
    YouTubeClass --> YOUTUBE_OPTIONS
    TwitterClass --> TWITTER_OPTIONS
    
    CronPy --> YouTubeClass
    CronPy --> TwitterClass
    
    MainFunc --> ConfigSystem
```

Sources: [src/main.py:1-21](), [src/constants.py:8-42]()

### Core Automation Features

| Module | Primary Class | Main Functions | Scheduling Support |
|--------|---------------|----------------|-------------------|
| YouTube Shorts | `YouTube` | Video generation, upload automation, cross-posting | CRON (daily, twice daily) |
| Twitter Bot | `Twitter` | Tweet posting, content scheduling | CRON (daily, twice daily, thrice daily) |
| Affiliate Marketing | `AffiliateMarketing` | Product scraping, pitch generation, social promotion | Manual execution |
| Business Outreach | `Outreach` | Lead identification (G-Maps), email campaigns | Manual execution |

Sources: [src/main.py:142-175](), [src/main.py:218-262](), [src/main.py:341-365](), [src/main.py:401-411]()

## Entry Points and User Interface

The main application entry point provides a menu-driven interface for accessing all automation features. Each module implements its own sub-menu system for specific operations.

### Application Flow and Menu Structure

```mermaid
flowchart TD
    AppStart["Application Start [src/main.py]"]
    PrintBanner["print_banner()"]
    FirstTimeSetup["first_time setup check"]
    AssertStructure["assert_folder_structure()"]
    RemTemp["rem_temp_files()"]
    FetchSongs["fetch_songs()"]
    
    MainLoop["Main Loop [main()]"]
    ShowOptions["Display OPTIONS menu"]
    UserInput["Get user input"]
    
    YouTubeFlow["YouTube Shorts Flow"]
    TwitterFlow["Twitter Bot Flow"]
    AFMFlow["Affiliate Marketing Flow"]
    OutreachFlow["Business Outreach Flow"]
    Exit["Exit Application"]
    
    YouTubeSubMenu["YouTube Sub-Menu [YOUTUBE_OPTIONS]"]
    TwitterSubMenu["Twitter Sub-Menu [TWITTER_OPTIONS]"]
    
    GenerateVideo["youtube.generate_video()"]
    UploadVideo["youtube.upload_video()"]
    MaybeCrosspost["maybe_crosspost_youtube_short()"]
    SetupCRON["Setup CRON Job"]
    
    PostTweet["twitter.post()"]
    ViewPosts["twitter.get_posts()"]
    TwitterCRON["Twitter CRON Setup"]
    
    AppStart --> PrintBanner
    PrintBanner --> FirstTimeSetup
    FirstTimeSetup --> AssertStructure
    AssertStructure --> RemTemp
    RemTemp --> FetchSongs
    FetchSongs --> MainLoop
    
    MainLoop --> ShowOptions
    ShowOptions --> UserInput
    
    UserInput --> YouTubeFlow
    UserInput --> TwitterFlow
    UserInput --> AFMFlow
    UserInput --> OutreachFlow
    UserInput --> Exit
    
    YouTubeFlow --> YouTubeSubMenu
    TwitterFlow --> TwitterSubMenu
    
    YouTubeSubMenu --> GenerateVideo
    YouTubeSubMenu --> UploadVideo
    YouTubeSubMenu --> SetupCRON
    
    UploadVideo --> MaybeCrosspost
    
    TwitterSubMenu --> PostTweet
    TwitterSubMenu --> ViewPosts
    TwitterSubMenu --> TwitterCRON
    
    GenerateVideo --> MainLoop
    MaybeCrosspost --> MainLoop
    SetupCRON --> MainLoop
    PostTweet --> MainLoop
    ViewPosts --> MainLoop
    TwitterCRON --> MainLoop
    AFMFlow --> MainLoop
    OutreachFlow --> MainLoop
```

Sources: [src/main.py:21-61](), [src/main.py:142-175](), [src/main.py:264-282](), [src/constants.py:8-42](), [src/main.py:169-173]()

## Account Management and Caching

Each automation module requires account configuration stored in the caching system. The application manages multiple accounts per platform using UUID-based identification and Firefox profile integration for browser automation.

### Account Configuration Flow

```mermaid
sequenceDiagram
    participant User
    participant MainPy as "main.py"
    participant CachePy as "cache.py"
    participant AutoModule as "Automation Module"
    participant PrettyTable as "PrettyTable"
    
    User->>MainPy: Select automation option
    MainPy->>CachePy: get_accounts(platform)
    
    alt No accounts found
        CachePy->>MainPy: Empty list
        MainPy->>User: Prompt to create account
        User->>MainPy: Account details (nickname, profile, niche)
        MainPy->>CachePy: add_account(platform, data)
        CachePy->>MainPy: Success
    else Accounts exist
        CachePy->>MainPy: Account list
        MainPy->>PrettyTable: Display accounts table
        PrettyTable->>User: Show account options
        User->>MainPy: Select account ID
    end
    
    MainPy->>AutoModule: Initialize with account data
    AutoModule->>MainPy: Ready for operations
```

### Account Data Structure

Each platform maintains specific account metadata:

**YouTube Accounts:**
- `id`: UUID identifier [src/main.py:78]()
- `nickname`: User-friendly name [src/main.py:81]()
- `firefox_profile`: Browser profile path [src/main.py:82]()
- `niche`: Content category [src/main.py:83]()
- `language`: Content language [src/main.py:84]()
- `videos`: Generated video history [src/main.py:92]()

**Twitter Accounts:**
- `id`: UUID identifier [src/main.py:228]()
- `nickname`: User-friendly name [src/main.py:231]()
- `firefox_profile`: Browser profile path [src/main.py:232]()
- `topic`: Content topic [src/main.py:233]()
- `posts`: Post history [src/main.py:236]()

Sources: [src/main.py:68-96](), [src/main.py:218-241]()

## CRON Scheduling System

The scheduling system enables automated execution of YouTube and Twitter operations through the `cron.py` script. Each module supports multiple scheduling frequencies with predefined time slots.

### Scheduling Implementation

```mermaid
graph TD
    UserScheduleRequest["User Selects Schedule"]
    ScheduleOptions["Display CRON Options [src/constants.py]"]
    
    subgraph "YouTube Scheduling"
        YTOnce["Once Daily"]
        YTTwice["Twice Daily (10:00, 16:00)"]
    end
    
    subgraph "Twitter Scheduling"  
        TWOnce["Once Daily"]
        TWTwice["Twice Daily (10:00, 16:00)"]
        TWThrice["Thrice Daily (08:00, 12:00, 18:00)"]
    end
    
    subgraph "Schedule Library Integration"
        ScheduleEvery["schedule.every()"]
        JobFunction["job() function"]
        SubprocessRun["subprocess.run()"]
    end
    
    subgraph "CRON Execution"
        CronScript["cron.py"]
        CronCommand["python cron.py {platform} {account_id}"]
    end
    
    UserScheduleRequest --> ScheduleOptions
    
    ScheduleOptions --> YTOnce
    ScheduleOptions --> YTTwice
    ScheduleOptions --> TWOnce
    ScheduleOptions --> TWTwice
    ScheduleOptions --> TWThrice
    
    YTOnce --> ScheduleEvery
    YTTwice --> ScheduleEvery
    TWOnce --> ScheduleEvery
    TWTwice --> ScheduleEvery
    TWThrice --> ScheduleEvery
    
    ScheduleEvery --> JobFunction
    JobFunction --> SubprocessRun
    SubprocessRun --> CronCommand
    CronCommand --> CronScript
```

**Scheduling Configuration:**

| Platform | Frequency | Schedule Times |
|----------|-----------|----------------|
| YouTube | Once Daily | `schedule.every(1).day.do(job)` [src/main.py:192]() |
| YouTube | Twice Daily | `10:00`, `16:00` [src/main.py:195-196]() |
| Twitter | Once Daily | `schedule.every(1).day.do(job)` [src/main.py:311]() |
| Twitter | Twice Daily | `10:00`, `16:00` [src/main.py:314-315]() |
| Twitter | Thrice Daily | `08:00`, `12:00`, `18:00` [src/main.py:318-320]() |

Sources: [src/main.py:186-212](), [src/main.py:304-336](), [src/constants.py:23-42]()

## Module Integration and Dependencies

The automation modules share common infrastructure while maintaining distinct operational boundaries. The affiliate marketing module demonstrates cross-module integration by utilizing Twitter accounts for promotion, and the YouTube module integrates with Post Bridge for cross-platform distribution.

### Integration Architecture

```mermaid
graph TB
    subgraph "Cross-Module Dependencies"
        AFMTwitter["AffiliateMarketing uses Twitter"]
        YouTubeTTS["YouTube uses TTS"]
        YouTubePB["YouTube uses Post Bridge"]
        AllCache["All modules use cache"]
        AllConfig["All modules use config"]
    end
    
    subgraph "Shared Components"
        TTSClass["TTS Class [src/classes/Tts.py]"]
        CacheSystem["Cache System [src/cache.py]"] 
        ConfigSystem["Config System [src/config.py]"]
        UtilsSystem["Utils System [src/utils.py]"]
        StatusSystem["Status System [src/status.py]"]
        PBIntegration["Post Bridge [post_bridge_integration.py]"]
    end
    
    subgraph "External Dependencies"
        FirefoxProfiles["Firefox Profiles"]
        ScheduleLibrary["Schedule Library"]
        PrettyTable["PrettyTable Display"]
        UUID4["UUID Generation"]
    end
    
    AFMTwitter --> TwitterClass
    YouTubeTTS --> TTSClass
    YouTubePB --> PBIntegration
    AllCache --> CacheSystem
    AllConfig --> ConfigSystem
    
    TTSClass --> ConfigSystem
    CacheSystem --> ConfigSystem
    
    YouTubeClass --> FirefoxProfiles
    TwitterClass --> FirefoxProfiles
    AFMClass --> FirefoxProfiles
    
    MainFunc --> ScheduleLibrary
    MainFunc --> PrettyTable
    MainFunc --> UUID4
```

**Post Bridge Integration:**
The YouTube module integrates with `maybe_crosspost_youtube_short` to automatically distribute successfully uploaded shorts to other platforms if configured [src/main.py:169-173]().

**Affiliate Marketing Integration:**
The `AffiliateMarketing` class requires a Twitter account for pitch distribution:
1. User selects affiliate link and Twitter account UUID [src/main.py:366-384]().
2. System retrieves Twitter account data from cache [src/main.py:385-395]().
3. `AffiliateMarketing` utilizes the selected `Twitter` instance to share the pitch [src/main.py:399]().

Sources: [src/main.py:11-19](), [src/main.py:341-400]()

## Error Handling and Recovery

The system implements error handling through validation checks and recovery mechanisms that guide users back to the main menu on invalid selections.

### Error Flow Patterns

```mermaid
flowchart TD
    UserInput["User Input"]
    ValidateInput["Input Validation [src/main.py:47-65]"]
    
    ValidInput["Valid Input"]
    InvalidInput["Invalid Input"]
    
    ExecuteOperation["Execute Operation"]
    ShowError["Display Error Message [src/status.py]"]
    ReturnToMain["Return to main()"]
    
    AccountSelection["Account Selection [src/main.py:108-139]"]
    ValidAccount["Valid Account Found"]
    InvalidAccount["Invalid Account"]
    
    UserInput --> ValidateInput
    ValidateInput --> ValidInput
    ValidateInput --> InvalidInput
    
    ValidInput --> ExecuteOperation
    InvalidInput --> ShowError
    ShowError --> ReturnToMain
    
    ExecuteOperation --> AccountSelection
    AccountSelection --> ValidAccount
    AccountSelection --> InvalidAccount
    
    InvalidAccount --> ShowError
    ValidAccount --> ExecuteOperation
```

**Common Error Handling Patterns:**
- Empty input validation with retry loops [src/main.py:47-61]().
- Account selection validation with graceful fallback to `main()` [src/main.py:138-140]().
- Invalid option handling with error messages and menu restart [src/main.py:119-121]().

Sources: [src/main.py:44-65](), [src/main.py:137-140](), [src/main.py:258-261]()

---

# Page: YouTube Shorts Automation

# YouTube Shorts Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [docs/AffiliateMarketing.md](docs/AffiliateMarketing.md)
- [docs/YouTube.md](docs/YouTube.md)
- [src/classes/Tts.py](src/classes/Tts.py)
- [src/classes/YouTube.py](src/classes/YouTube.py)

</details>



This document covers the YouTube Shorts automation system within MoneyPrinter V2, including the complete content generation pipeline, video assembly process, and automated upload functionality. This system generates AI-powered short-form videos and uploads them to YouTube automatically.

## System Overview

The YouTube Shorts automation is implemented through the `YouTube` class located at [src/classes/YouTube.py:35-48](). This class orchestrates the entire pipeline from topic generation to video upload, integrating multiple AI services and external tools to create engaging short-form content.

### Core Architecture

```mermaid
graph TB
    YouTubeClass["YouTube Class<br/>(src/classes/YouTube.py)"]
    TTSClass["TTS Class<br/>(src/classes/Tts.py)"]
    LLMProvider["llm_provider.py"]
    
    subgraph "Content Generation Methods"
        generateTopic["generate_topic()"]
        generateScript["generate_script()"]
        generateMetadata["generate_metadata()"]
        generatePrompts["generate_prompts()"]
    end
    
    subgraph "Media Generation Methods"
        generateImage["generate_image()"]
        generateSpeech["generate_script_to_speech()"]
    end
    
    subgraph "Video Assembly Methods"
        generateSubtitles["generate_subtitles()"]
        combineMethod["combine()"]
        generateVideo["generate_video()"]
    end
    
    subgraph "Upload Methods"
        uploadVideo["upload_video()"]
        addVideo["add_video()"]
    end
    
    YouTubeClass --> generateTopic
    YouTubeClass --> generateScript
    YouTubeClass --> generateMetadata
    YouTubeClass --> generatePrompts
    
    generateTopic --> LLMProvider
    generateScript --> LLMProvider
    
    YouTubeClass --> generateImage
    
    YouTubeClass --> generateSpeech
    generateSpeech --> TTSClass
    
    YouTubeClass --> generateSubtitles
    YouTubeClass --> combineMethod
    YouTubeClass --> generateVideo
    
    YouTubeClass --> uploadVideo
    YouTubeClass --> addVideo
```

**Sources:** [src/classes/YouTube.py:35-48](), [src/classes/Tts.py:10-18](), [src/classes/YouTube.py:122-132]()

### Constructor and Configuration

The `YouTube` class requires several initialization parameters that define the account context and automation settings:

| Parameter | Type | Description |
|-----------|------|-------------|
| `account_uuid` | str | Unique identifier for the YouTube account |
| `account_nickname` | str | Human-readable account name |
| `fp_profile_path` | str | Path to Firefox profile for authentication |
| `niche` | str | Content niche for topic generation |
| `language` | str | Language for content generation |

The constructor initializes a Selenium Firefox browser instance with the specified profile for authenticated YouTube operations [src/classes/YouTube.py:79-100](). It checks for the existence of the Firefox profile path before proceeding [src/classes/YouTube.py:86-89]().

**Sources:** [src/classes/YouTube.py:50-100]()

## Content Generation Pipeline

The content generation follows a structured pipeline that transforms a niche topic into complete video metadata and media assets.

### AI Content Generation Flow

```mermaid
flowchart TD
    niche["Niche Input<br/>(self._niche)"]
    
    subgraph "LLM Generation Process"
        generateResponse["generate_response()<br/>(llm_provider.py)"]
        topicPrompt["Topic Generation Prompt"]
        scriptPrompt["Script Generation Prompt"]
        metadataPrompt["Metadata Generation Prompt"]
        imagePrompt["Image Prompt Generation"]
    end
    
    subgraph "Generated Content"
        topic["Topic<br/>(self.subject)"]
        script["Script<br/>(self.script)"]
        metadata["Metadata<br/>(self.metadata)"]
        imagePrompts["Image Prompts<br/>(self.image_prompts)"]
    end
    
    subgraph "Configuration Dependencies"
        scriptLength["get_script_sentence_length()"]
    end
    
    niche --> topicPrompt
    topicPrompt --> generateResponse
    generateResponse --> topic
    
    topic --> scriptPrompt
    scriptLength --> scriptPrompt
    scriptPrompt --> generateResponse
    generateResponse --> script
    
    script --> metadataPrompt
    metadataPrompt --> generateResponse
    generateResponse --> metadata
    
    script --> imagePrompt
    imagePrompt --> generateResponse
    generateResponse --> imagePrompts
```

**Sources:** [src/classes/YouTube.py:122-201](), [src/config.py:159]() (Assumed based on usage)

### Content Generation Methods

#### Topic Generation
The `generate_topic()` method creates specific video ideas based on the configured niche using LLM completion [src/classes/YouTube.py:134-150]().

#### Script Generation  
The `generate_script()` method generates video scripts with configurable length via `get_script_sentence_length()` [src/classes/YouTube.py:159](). It applies regex to remove formatting (specifically asterisks) [src/classes/YouTube.py:185]() and validates length to ensure it doesn't exceed 5000 characters [src/classes/YouTube.py:191-194]().

#### Metadata Generation
The `generate_metadata()` method creates YouTube-optimized titles and descriptions with character limits and hashtag integration [src/classes/YouTube.py:200-201]().

**Sources:** [src/classes/YouTube.py:134-201]()

## Media Generation and Assembly

### Image Generation Architecture

The system uses `Nano Banana 2` or `Cloudflare` for image synthesis. Images are saved to the `.mp/` directory.

```mermaid
graph TB
    generateImage["generate_image(prompt)"]
    
    subgraph "Account Configuration Check"
        getAccounts["get_accounts('youtube')"]
        accountConfig["Account Config Lookup"]
    end
    
    subgraph "Synthesis Engines"
        nanoBanana["Nano Banana 2 (SDXL)"]
        cloudflare["Cloudflare Workers AI"]
    end
    
    generateImage --> getAccounts
    getAccounts --> accountConfig
    accountConfig --> nanoBanana
    accountConfig --> cloudflare
    
    nanoBanana --> save["Save to .mp/ directory"]
    cloudflare --> save
    save --> imagesArray["self.images[]"]
```

**Sources:** [docs/YouTube.md:5](), [src/classes/YouTube.py:44-48]()

### Text-to-Speech Integration

The system integrates with the `TTS` class, which utilizes `KittenTTS` (model: `KittenML/kitten-tts-mini-0.8`) for speech synthesis [src/classes/Tts.py:7-13]().

```mermaid
graph LR
    script["Script Text<br/>(self.script)"]
    ttsClass["TTS Class<br/>(src/classes/Tts.py)"]
    kittenModel["KittenTTS Model"]
    wavFile["Generated WAV<br/>(.mp/audio.wav)"]
    
    script --> ttsClass
    ttsClass --> kittenModel
    kittenModel --> wavFile
```

**Sources:** [src/classes/Tts.py:10-18](), [src/classes/YouTube.py:45]()

### Video Assembly Process

The `YouTube` class orchestrates final video assembly using `MoviePy` [src/classes/YouTube.py:18](). The `MoviePy` settings are initialized with the ImageMagick path retrieved from configuration [src/classes/YouTube.py:32]().

**Sources:** [src/classes/YouTube.py:18-32](), [src/classes/YouTube.py:46-48]()

## Upload Process

### Selenium-Based YouTube Upload

The upload process uses Selenium WebDriver to automate YouTube Studio interactions [src/classes/YouTube.py:20-28]().

```mermaid
sequenceDiagram
    participant YouTube as "YouTube Class"
    participant Browser as "Firefox WebDriver"
    participant YTStudio as "YouTube Studio"

    YouTube->>Browser: Navigate to upload page
    YouTube->>Browser: Upload video file
    YouTube->>Browser: Set Title/Description
    YouTube->>Browser: Set Audience (Kids vs Not)
    YouTube->>Browser: Navigate Wizard (Next)
    YouTube->>Browser: Set Visibility
    YouTube->>Browser: Finalize
```

**Sources:** [src/classes/YouTube.py:20-28](), [docs/YouTube.md:13-18]()

## Configuration Dependencies

### Required Configuration Parameters

| Parameter | Purpose | Source |
|-----------|---------|--------|
| `firefox_profile` | Authentication profile path | [docs/YouTube.md:13]() |
| `headless` | Browser display mode | [docs/YouTube.md:14]() |
| `llm` | Script generation model | [docs/YouTube.md:15]() |
| `image_model` | Image generation service | [docs/YouTube.md:16]() |
| `is_for_kids` | YouTube audience setting | [docs/YouTube.md:18]() |

### External Service Integration

The system integrates with multiple external services and libraries:
- **llm_provider**: Interface for LLM access (Ollama/G4F) [src/classes/YouTube.py:12]().
- **AssemblyAI**: Optional speech-to-text for subtitle generation [src/classes/YouTube.py:7]().
- **KittenTTS**: Local text-to-speech synthesis via the `TTS` wrapper [src/classes/Tts.py:3]().
- **MoviePy**: Core video processing, cropping, and assembly [src/classes/YouTube.py:18,22]().
- **Selenium**: Browser automation for YouTube Studio uploads [src/classes/YouTube.py:20-21]().

**Sources:** [src/classes/YouTube.py:1-27](), [docs/YouTube.md:7-20](), [src/classes/Tts.py:1-18]()

---

# Page: Twitter Bot

# Twitter Bot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TwitterBot.md](docs/TwitterBot.md)
- [scripts/setup_local.sh](scripts/setup_local.sh)
- [src/classes/AFM.py](src/classes/AFM.py)
- [src/classes/Twitter.py](src/classes/Twitter.py)

</details>



## Purpose and Scope

The Twitter Bot is a core automation module in MoneyPrinterV2 designed to manage and grow X (formerly Twitter) accounts through automated content generation and browser-based posting. It leverages Selenium with Firefox profile-based authentication to bypass API limitations and uses Large Language Models (LLMs) to generate contextually relevant tweets based on user-defined topics. The system includes features for account persistence, post history caching, and automated scheduling via CRON-like tasks.

Sources: [src/classes/Twitter.py:24-31](), [docs/TwitterBot.md:1-4]()

## System Architecture

The Twitter Bot operates as a standalone class that interfaces with the global configuration, the LLM provider, and the local filesystem cache.

### Code Entity Space Mapping
The following diagram bridges the functional requirements to the specific classes and functions implemented in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Generate Tweet"]
        B["Post to X.com"]
        C["Persistent Storage"]
        D["Authentication"]
    end

    subgraph "Code Entity Space"
        A --> LLM["llm_provider.generate_text()"]
        A --> GPT["Twitter.generate_post()"]
        B --> SEL["Twitter.post()"]
        B --> FX["selenium.webdriver.Firefox"]
        C --> CACHE["src/classes/Twitter.py:get_posts()"]
        C --> JSON["twitter.json"]
        D --> PROF["Firefox Profile Path"]
    end

    GPT -- "calls" --> LLM
    SEL -- "uses" --> FX
    GPT -- "regex cleaning" --> GPT
    SEL -- "updates" --> CACHE
```

Diagram: Code Entity Mapping

Sources: [src/classes/Twitter.py:10-21](), [src/classes/Twitter.py:73-88](), [src/classes/Twitter.py:198-208](), [src/classes/Twitter.py:150-156]()

## Core Implementation Details

### The Twitter Class
The `Twitter` class handles the lifecycle of a single account's automation. It initializes a Selenium instance using a specific Firefox profile to maintain login sessions without needing manual credentials or API keys.

| Component | Logic / Implementation |
| :--- | :--- |
| **Initialization** | Sets up `Options` with `--headless` support [src/classes/Twitter.py:52-53]() and loads the profile from `fp_profile_path` [src/classes/Twitter.py:61-62](). |
| **Browser Setup** | Uses `GeckoDriverManager` to ensure the correct `geckodriver` is installed [src/classes/Twitter.py:65-70](). |
| **Post Generation** | Calls `generate_text` with a prompt constrained to 2 sentences in the configured `twitter_language` [src/classes/Twitter.py:205-208](). |
| **Cleaning** | Uses `re.sub(r"\*", "", completion)` to strip markdown artifacts from LLM responses [src/classes/Twitter.py:218](). |

Sources: [src/classes/Twitter.py:24-71](), [src/classes/Twitter.py:198-223]()

### Automated Posting Workflow
The `post()` method navigates directly to the compose URL and uses a series of CSS and XPath selectors to find the tweet text area and the submit button. This multi-selector approach provides resilience against minor UI changes on X.com.

```mermaid
sequenceDiagram
    participant T as Twitter Class
    participant B as Firefox Browser
    participant L as LLM Provider

    T->>L: generate_text(topic, language)
    L-->>T: raw_text
    T->>T: Clean text (regex, length check)
    T->>B: get("https://x.com/compose/post")
    Note over B: Wait for textbox
    T->>B: send_keys(body)
    Note over B: Wait for post_button
    T->>B: click()
    T->>T: add_post(cache_entry)
```

Diagram: Twitter Posting Sequence

Sources: [src/classes/Twitter.py:73-141]()

## Data Persistence and Caching

The bot uses a centralized JSON cache, the path of which is retrieved via `get_twitter_cache_path()` [src/classes/Twitter.py:150-153](). This file tracks multiple accounts and their respective posting histories.

*   **Cache Initialization**: If the cache file does not exist, the bot initializes it with an empty `accounts` list [src/classes/Twitter.py:152-153]().
*   **Post History Retrieval**: `Twitter.get_posts()` parses the JSON and filters for the specific `account_uuid` [src/classes/Twitter.py:155-170]().
*   **Update Mechanism**: When a post is successful, `add_post()` appends the content and a timestamp to the account's history and commits the change to the filesystem [src/classes/Twitter.py:172-197]().

Sources: [src/classes/Twitter.py:143-197]()

## Integration with Affiliate Marketing (AFM)

The `AffiliateMarketing` class utilizes the `Twitter` class to distribute product pitches. When `share_pitch("twitter")` is called, it instantiates a `Twitter` object with the stored account details and passes the generated pitch text directly to the `post()` method, bypassing the standard `generate_post()` logic.

```mermaid
graph LR
    subgraph "AFM Module"
        AFM["AffiliateMarketing.share_pitch()"]
        PITCH["Generated Pitch"]
    end

    subgraph "Twitter Module"
        T["Twitter Class"]
        POST["Twitter.post(text=pitch)"]
    end

    AFM -- "instantiates" --> T
    PITCH -- "passed to" --> POST
```

Diagram: AFM to Twitter Integration

Sources: [src/classes/AFM.py:152-170]()

## Configuration and Setup

### Firefox Profile
The bot requires an existing Firefox profile where the user is already logged into X. 
*   On macOS, the `setup_local.sh` script attempts to auto-locate the default Firefox profile path [scripts/setup_local.sh:29-35]().
*   This path is then saved to `config.json` under the `firefox_profile` key [scripts/setup_local.sh:66-68]().
*   The `Twitter` class validates that this directory exists during initialization [src/classes/Twitter.py:55-58]().

### LLM Prompting
The generation logic is influenced by the following configuration keys:
*   `twitter_language`: Determines the language of the tweet [src/classes/Twitter.py:206]().
*   `llm_provider`: Dictates which AI backend (Ollama, OpenAI, etc.) generates the content [src/classes/Twitter.py:10]().

Sources: [docs/TwitterBot.md:5-15](), [src/classes/Twitter.py:205-208](), [scripts/setup_local.sh:66-68]()

---

# Page: Affiliate Marketing

# Affiliate Marketing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [docs/AffiliateMarketing.md](docs/AffiliateMarketing.md)
- [scripts/setup_local.sh](scripts/setup_local.sh)
- [src/classes/AFM.py](src/classes/AFM.py)
- [src/classes/Tts.py](src/classes/Tts.py)
- [src/classes/Twitter.py](src/classes/Twitter.py)

</details>



This document covers MoneyPrinter V2's automated affiliate marketing system, which scrapes Amazon product information, generates AI-powered promotional content, and distributes it across social media platforms. The system automates the entire affiliate marketing pipeline from product analysis to content creation and social media posting.

For information about the Twitter posting mechanism used by affiliate marketing, see [Twitter Bot](#3.2). For details about the AI models and content generation infrastructure, see [System Architecture](#2).

## System Architecture

The affiliate marketing module operates through the `AffiliateMarketing` class, which coordinates product scraping, content generation, and social media distribution. It utilizes the `llm_provider` module for text generation, replacing previous direct library calls with a unified interface.

### Code Entity Relationship Diagram

This diagram maps the high-level "Affiliate Marketing" concept to the specific Python classes and functions responsible for execution.

```mermaid
graph TB
    subgraph "src/classes/AFM.py [AffiliateMarketing]"
        AFM["AffiliateMarketing"]
        ScrapeMethod["scrape_product_information()"]
        GenerateResponse["generate_response()"]
        GeneratePitch["generate_pitch()"]
        SharePitch["share_pitch()"]
    end
    
    subgraph "Core System Components"
        Browser["webdriver.Firefox"]
        LLM["llm_provider.generate_text()"]
        TwitterClass["src/classes/Twitter.py [Twitter]"]
    end
    
    subgraph "Data Sources & Identifiers"
        AmazonLink["Affiliate URL"]
        ProductTitle["AMAZON_PRODUCT_TITLE_ID"]
        ProductFeatures["AMAZON_FEATURE_BULLETS_ID"]
    end
    
    subgraph "src/config.py"
        Headless["get_headless()"]
    end
    
    AFM --> ScrapeMethod
    AFM --> GeneratePitch
    AFM --> SharePitch
    
    ScrapeMethod --> Browser
    ScrapeMethod --> ProductTitle
    ScrapeMethod --> ProductFeatures
    
    GeneratePitch --> GenerateResponse
    GenerateResponse --> LLM
    
    SharePitch --> TwitterClass
    
    Browser --> AmazonLink
    Browser --> Headless
```

**Sources:** [src/classes/AFM.py:18-176](), [src/classes/Twitter.py:24-223](), [src/classes/AFM.py:8-10]()

## Product Information Extraction

The system extracts product information from Amazon affiliate links using Selenium browser automation. The scraping process targets specific DOM elements to gather structured product data.

| Data Point | DOM Element Identifier | Purpose |
|------------|-------------|---------|
| Product Title | `AMAZON_PRODUCT_TITLE_ID` | Primary product identification for the LLM prompt |
| Product Features | `AMAZON_FEATURE_BULLETS_ID` | Detailed feature list used to inform the pitch |

### Scraping Flow

The following diagram illustrates the lifecycle of the browser instance within the `AffiliateMarketing` class.

```mermaid
flowchart TD
    StartScrape["scrape_product_information()"]
    OpenLink["browser.get(self.affiliate_link)"]
    GetTitle["find_element(By.ID, AMAZON_PRODUCT_TITLE_ID)"]
    GetFeatures["find_elements(By.ID, AMAZON_FEATURE_BULLETS_ID)"]
    StoreData["Store self.product_title and self.features"]
    
    StartScrape --> OpenLink
    OpenLink --> GetTitle
    GetTitle --> GetFeatures
    GetFeatures --> StoreData
    
    subgraph "src/classes/AFM.py [__init__]"
        FirefoxOptions["Options()"] 
        HeadlessCheck["get_headless()"]
        ProfileSetup["add_argument('-profile')"]
        ServiceInit["Service(GeckoDriverManager().install())"]
    end
    
    FirefoxOptions --> HeadlessCheck
    HeadlessCheck --> ProfileSetup
    ProfileSetup --> ServiceInit
    ServiceInit --> OpenLink
```

The scraping method initializes a Firefox browser instance with the configured profile path and headless settings [src/classes/AFM.py:47-68](), then navigates to the affiliate link to extract product information [src/classes/AFM.py:91-118](). The system validates the affiliate link scheme (requiring `http` or `https`) before proceeding [src/classes/AFM.py:73-77]().

**Sources:** [src/classes/AFM.py:47-118](), [src/constants.py:1-50]()

## Content Generation Pipeline

The affiliate marketing system uses the `llm_provider` to transform scraped product data into promotional content. The logic is encapsulated in `generate_pitch()`.

```mermaid
graph LR
    subgraph "Scraped Data"
        ProductTitle["self.product_title"]
        ProductFeatures["self.features"]
        AffiliateLink["self.affiliate_link"]
    end
    
    subgraph "src/llm_provider.py"
        GenerateText["generate_text(prompt)"]
    end
    
    subgraph "src/classes/AFM.py"
        GeneratePitch["generate_pitch()"]
        PitchPrompt["Promotion prompt + product info"]
        FinalPitch["Generated pitch + affiliate link"]
    end
    
    ProductTitle --> PitchPrompt
    ProductFeatures --> PitchPrompt
    PitchPrompt --> GeneratePitch
    GeneratePitch --> GenerateText
    GenerateText --> FinalPitch
    AffiliateLink --> FinalPitch
```

The `generate_pitch()` method constructs a prompt containing the product title and features, requesting a brief pitch [src/classes/AFM.py:131-150](). The system automatically appends the affiliate link to the generated text to ensure the post is monetizable [src/classes/AFM.py:143-144]().

**Sources:** [src/classes/AFM.py:119-150](), [src/classes/AFM.py:8-8]()

## Distribution Workflow

Generated content is dispatched via the `share_pitch` method, which currently targets Twitter.

```mermaid
sequenceDiagram
    participant AFM as src/classes/AFM.py
    participant Twitter as src/classes/Twitter.py
    participant Browser as webdriver.Firefox
    
    AFM->>AFM: generate_pitch()
    AFM->>AFM: share_pitch("twitter")
    AFM->>Twitter: Twitter(uuid, nickname, profile, topic)
    AFM->>Twitter: post(self.pitch)
    Twitter->>Browser: get("https://x.com/compose/post")
    Twitter->>Browser: send_keys(body)
    Twitter->>Browser: click(post_button)
    Twitter->>Twitter: add_post() to twitter.json cache
```

The `share_pitch()` method instantiates a `Twitter` class object [src/classes/AFM.py:161-166]() and invokes its `post()` method [src/classes/AFM.py:169](). The `Twitter.post()` method handles the actual UI interaction on X.com using Selenium, targeting specific CSS selectors and XPaths for the tweet text area and post button [src/classes/Twitter.py:73-141]().

**Sources:** [src/classes/AFM.py:152-170](), [src/classes/Twitter.py:73-141](), [src/classes/Twitter.py:95-121]()

## Data Persistence and Caching

The system maintains a cache of processed products and social media activity to avoid redundant operations.

| Function | Cache File | Description |
|----------|------------|-------------|
| `get_posts()` | `.mp/twitter.json` | Retrieves the list of cached posts for a specific account [src/classes/Twitter.py:143-170]() |
| `add_post()` | `.mp/twitter.json` | Appends a new post (content and timestamp) to the account cache [src/classes/Twitter.py:172-197]() |

The `Twitter` class uses the account's UUID to find the correct entry in the JSON cache [src/classes/Twitter.py:161-162]().

**Sources:** [src/classes/Twitter.py:143-197](), [src/classes/Twitter.py:150-153]()

## Configuration Requirements

The module relies on `config.json` for environment-specific settings.

| Parameter | Purpose | Source |
|-----------|---------|--------|
| `firefox_profile` | Path to the Firefox profile used for authentication | [docs/AffiliateMarketing.md:11]() |
| `headless` | Determines if the browser runs with a visible GUI | [docs/AffiliateMarketing.md:12]() |
| `ollama_base_url` | The API endpoint for the local LLM | [docs/AffiliateMarketing.md:13]() |
| `threads` | Number of concurrent operations allowed | [docs/AffiliateMarketing.md:14]() |

Automated setup via `scripts/setup_local.sh` attempts to detect the default Firefox profile and update the configuration automatically [scripts/setup_local.sh:29-35]().

**Sources:** [docs/AffiliateMarketing.md:7-16](), [scripts/setup_local.sh:29-70]()

## Future Development Roadmap

Based on the internal documentation, the following features are planned for the AFM module:

1.  **Deep Scraping**: Extracting reviews and ratings to improve pitch quality [docs/AffiliateMarketing.md:22]().
2.  **Community Outreach**: Automated posting to niche-specific online communities [docs/AffiliateMarketing.md:23]().
3.  **Contextual Replies**: Identifying and replying to relevant tweets with product pitches [docs/AffiliateMarketing.md:24]().

**Sources:** [docs/AffiliateMarketing.md:18-24]()

---

# Page: Business Outreach

# Business Outreach

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/classes/Outreach.py](src/classes/Outreach.py)
- [src/utils.py](src/utils.py)

</details>



## Purpose and Scope

The Business Outreach module provides automated local business identification, contact extraction, and email outreach campaigns. This system leverages a Go-based Google Maps scraper to discover businesses within specified niches, extracts contact information from their websites, and executes templated email campaigns for service offerings or partnership opportunities.

This module operates as one of the primary automation features within MoneyPrinter V2. It bridges the gap between lead generation and automated communication by combining compiled binaries with Python-based web scraping and SMTP delivery.

## System Architecture

The Business Outreach system integrates external Go-based scraping tools with Python-based email automation to create a complete lead generation and outreach pipeline.

### Core Component Architecture

The following diagram associates the high-level outreach components with their specific code entities.

```mermaid
graph TD
    OutreachClass["Outreach (src/classes/Outreach.py)"]
    GoScraper["google-maps-scraper binary"]
    YagmailSMTP["yagmail.SMTP"]
    ConfigSystem["src/config.py"]
    CacheSystem["src/cache.py"]

    OutreachClass --> |"downloads/builds"| GoScraper
    OutreachClass --> |"creates client"| YagmailSMTP
    OutreachClass --> |"reads niche"| ConfigSystem
    OutreachClass --> |"reads email creds"| ConfigSystem
    OutreachClass --> |"writes results"| CacheSystem

    GoScraper --> |"outputs CSV"| BusinessData["scraper_results.csv"]
    BusinessData --> |"processes rows"| EmailExtraction["set_email_for_website()"]
    EmailExtraction --> |"updates CSV"| BusinessData
    BusinessData --> |"reads emails"| YagmailSMTP
```

**Sources:** [src/classes/Outreach.py:19-47](), [src/classes/Outreach.py:116-145](), [src/classes/Outreach.py:163-198]()

### Process Workflow

The `start()` method orchestrates the sequence from environment validation to email dispatch.

```mermaid
flowchart TD
    Start["start()"] --> GoCheck["is_go_installed()"]
    GoCheck --> |"false"| GoError["error('Go is not installed')"]
    GoCheck --> |"true"| UnzipScraper["unzip_file()"]
    
    UnzipScraper --> BuildScraper["build_scraper()"]
    BuildScraper --> WriteNiche["Write niche to niche.txt"]
    WriteNiche --> RunScraper["run_scraper_with_args_for_30_seconds()"]
    
    RunScraper --> ReadResults["get_items_from_file()"]
    ReadResults --> CreateSMTP["yagmail.SMTP(user, password)"]
    
    CreateSMTP --> ProcessItems["Iterate scraper_results.csv"]
    ProcessItems --> ValidateWebsite["Check website column"]
    ValidateWebsite --> |"exists"| ExtractEmail["set_email_for_website()"]
    ValidateWebsite --> |"missing"| SkipItem["Skip item"]
    
    ExtractEmail --> SendEmail["yag.send()"]
    SendEmail --> NextItem["Next row"]
    NextItem --> ProcessItems
    SkipItem --> NextItem
    
    NextItem --> |"EOF"| Complete["Success log"]
```

**Sources:** [src/classes/Outreach.py:199-206](), [src/classes/Outreach.py:49-61](), [src/classes/Outreach.py:116-145]()

## Core Components

### Outreach Class

The `Outreach` class in `src/classes/Outreach.py` serves as the primary orchestrator for the business outreach pipeline. It manages external tool compilation, data processing, and email delivery.

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `__init__()` | Initialize outreach system | Checks `go version`, loads niche via `get_google_maps_scraper_niche()` [src/classes/Outreach.py:24-38]() |
| `start()` | Execute complete outreach workflow | Orchestrates `unzip_file`, `build_scraper`, and email loop [src/classes/Outreach.py:199-206]() |
| `is_go_installed()` | Validate Go runtime availability | Executes `subprocess.call(["go", "version"])` [src/classes/Outreach.py:49-61]() |
| `unzip_file()` | Extract scraper tool | Downloads ZIP via `requests.get` and extracts using `zipfile` [src/classes/Outreach.py:63-83]() |
| `build_scraper()` | Compile Go-based scraper | Runs `go mod download` and `go build` in the scraper directory [src/classes/Outreach.py:85-114]() |
| `set_email_for_website()` | Scrape email from site | Uses `re.findall` with an email pattern on `r.text` from the target URL [src/classes/Outreach.py:163-197]() |

**Sources:** [src/classes/Outreach.py:19-206]()

### External Tool Integration

The system depends on a third-party Go-based Google Maps scraper. The `Outreach` class handles the lifecycle of this binary:

1.  **Discovery**: `_find_scraper_dir()` searches for directories matching `google-maps-scraper-*` containing a `go.mod` file [src/classes/Outreach.py:40-47]().
2.  **Compilation**: `build_scraper()` executes the Go compiler to create a platform-specific binary (`google-maps-scraper.exe` on Windows or `google-maps-scraper` on Unix) [src/classes/Outreach.py:92-114]().
3.  **Execution**: `run_scraper_with_args_for_30_seconds()` invokes the binary with custom arguments using `subprocess.run` [src/classes/Outreach.py:116-145]().

**Sources:** [src/classes/Outreach.py:40-145]()

### Email Extraction Pipeline

The system attempts to enrich scraped business data by visiting company websites and extracting email addresses using regex pattern matching.

```mermaid
flowchart TD
    BusinessCSV["scraper_results.csv"] --> ParseWebsite["Extract URL from row"]
    ParseWebsite --> HTTPRequest["requests.get(website)"]
    HTTPRequest --> |"status 200"| RegexSearch["re.findall(email_pattern, r.text)"]
    HTTPRequest --> |"error"| SkipBusiness["Return empty string"]
    
    RegexSearch --> |"found"| UpdateCSV["items[index].append(email)"]
    RegexSearch --> |"not found"| SkipBusiness
    
    UpdateCSV --> WriteCSV["csv.writer(csvfile).writerows(items)"]
```

The regex pattern used is: `r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,7}\b"` [src/classes/Outreach.py:181]().

**Sources:** [src/classes/Outreach.py:163-197]()

## Configuration Dependencies

The Business Outreach module requires several configuration parameters defined in `config.json` and accessed via `src/config.py`:

| Configuration Function | Purpose | Usage Context |
|------------------------|---------|---------------|
| `get_google_maps_scraper_niche()` | Define business search category | Set during class initialization [src/classes/Outreach.py:35]() |
| `get_email_credentials()` | SMTP authentication details | Set during class initialization [src/classes/Outreach.py:38]() |
| `get_zip_url()` | Source URL for assets | Utility function for downloading archives [src/utils.py:90]() |

**Sources:** [src/classes/Outreach.py:32-38](), [src/utils.py:90]()

## Utility Support

The outreach process is supported by system-wide utilities in `src/utils.py`:

*   **Process Management**: `close_running_selenium_instances()` ensures a clean environment by killing `firefox.exe` or `firefox` processes [src/utils.py:13-33]().
*   **Cleanup**: `rem_temp_files()` clears non-JSON files from the `.mp` directory to prevent data pollution between runs [src/utils.py:48-63]().

**Sources:** [src/utils.py:13-63]()

## Error Handling and Logging

The system implements error handling for external process failures and network issues:

| Error Condition | Handling Strategy | Log Level |
|-----------------|-------------------|-----------|
| Go Missing | Checks `is_go_installed()`, logs version or failure [src/classes/Outreach.py:49-61]() | Internal |
| Scraper Timeout | Catches `subprocess.TimeoutExpired`, logs error [src/classes/Outreach.py:141-142]() | Colored Text |
| Extraction Failure | If `requests.get` fails, email is set to empty [src/classes/Outreach.py:178-186]() | Internal |
| Malicious Zip Path | Skips suspicious paths in archives containing `..` or starting with `/` [src/classes/Outreach.py:79-83](), [src/utils.py:112-114]() | `warning()` |

**Sources:** [src/classes/Outreach.py:134-145](), [src/classes/Outreach.py:79-83](), [src/utils.py:112-114]()

---

# Page: Technical Reference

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

# Page: Dependencies and Environment

# Dependencies and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)
- [scripts/preflight_local.py](scripts/preflight_local.py)
- [scripts/setup_local.sh](scripts/setup_local.sh)
- [src/classes/AFM.py](src/classes/AFM.py)
- [src/classes/Twitter.py](src/classes/Twitter.py)
- [src/llm_provider.py](src/llm_provider.py)

</details>



This document provides a detailed technical breakdown of the external dependencies, system requirements, and environment configuration required to operate MoneyPrinter V2. It covers the Python ecosystem, local AI integrations, and the automated environment preparation scripts.

## Python Dependency Architecture

The project utilizes a specific stack of libraries to handle media generation, browser automation, and local/remote AI orchestration.

### Functional Dependency Mapping

```mermaid
graph TD
    subgraph "Media_Generation_Entities"
        moviepy["moviepy"]
        kittentts["kittentts (Wheel)"]
        faster_whisper["faster-whisper"]
        assemblyai["assemblyai"]
        srt_equalizer["srt_equalizer"]
        pillow["Pillow >= 10.0.0"]
    end

    subgraph "Automation_&_Scraping_Entities"
        selenium["selenium"]
        selenium_firefox["selenium_firefox"]
        webdriver_manager["webdriver_manager"]
        undetected_chromedriver["undetected_chromedriver"]
        yagmail["yagmail"]
    end

    subgraph "Orchestration_&_UI_Entities"
        ollama_py["ollama (Python Client)"]
        schedule["schedule"]
        termcolor["termcolor"]
        prettytable["prettytable"]
    end

    moviepy --> pillow
    moviepy --> srt_equalizer
    selenium --> selenium_firefox
    selenium --> webdriver_manager
    faster_whisper -.-> |"local_whisper provider"| moviepy
    assemblyai -.-> |"assemblyai provider"| moviepy
    ollama_py -.-> |"llm_provider.py"| moviepy
```

**Sources:** [requirements.txt:1-19]()

### Key Package Breakdown

| Package | Role | Implementation Detail |
| :--- | :--- | :--- |
| `moviepy` | Video Assembly | Orchestrates the `VideoFileClip` and `AudioFileClip` concatenation in the YouTube module. [requirements.txt:12]() |
| `kittentts` | Voice Synthesis | High-quality local TTS; installed via a specific GitHub release wheel. [requirements.txt:5]() |
| `faster-whisper` | Local Transcription | Used for generating subtitle timings when `stt_provider` is set to `local_whisper`. [requirements.txt:16](), [scripts/preflight_local.py:104-108]() |
| `selenium` | Browser Control | Drives Firefox via `geckodriver` for YouTube, Twitter, and Amazon interactions. [requirements.txt:10](), [src/classes/Twitter.py:68-70]() |
| `ollama` | LLM Interface | Communicates with the local Ollama server via `ollama.Client`. [requirements.txt:11](), [src/llm_provider.py:8-9]() |
| `yagmail` | Email Delivery | Handles SMTP logic for the Business Outreach module. [requirements.txt:14]() |
| `srt_equalizer` | Subtitle Formatting | Ensures subtitle lines are balanced and readable on short-form vertical video. [requirements.txt:17]() |

**Sources:** [requirements.txt:3-16](), [scripts/preflight_local.py:44-46](), [src/llm_provider.py:8-9]()

## Environment Setup and Validation

MoneyPrinter V2 includes automated scripts to configure the local environment and verify that all external binary dependencies are present.

### Setup Logic (`setup_local.sh`)

The `setup_local.sh` script automates the transition from a fresh clone to a runnable state. It performs the following operations:
1. **Config Initialization**: Copies `config.example.json` to `config.json` if it doesn't exist. [scripts/setup_local.sh:9-12]()
2. **Venv Creation**: Initializes a Python virtual environment at `${ROOT_DIR}/venv`. [scripts/setup_local.sh:15-18]()
3. **Dependency Installation**: Upgrades `pip` and installs `requirements.txt`. [scripts/setup_local.sh:21-22]()
4. **Binary Discovery**: Locates `magick` (ImageMagick) and searches for existing Firefox profiles on the host system. [scripts/setup_local.sh:24-35]()
5. **Ollama Configuration**: Queries the local Ollama API (`127.0.0.1:11434/api/tags`) to automatically select the best available model (e.g., `llama3.2:3b`, `phi4`, etc.) and writes it to `config.json`. [scripts/setup_local.sh:70-102]()

**Sources:** [scripts/setup_local.sh:1-119]()

### Preflight Verification (`preflight_local.py`)

The `preflight_local.py` script acts as a diagnostic tool to ensure the environment meets the runtime requirements defined in `config.json`.

```mermaid
graph LR
    start["Run preflight_local.py"] --> cfg["Load config.json"]
    cfg --> check_magick["Check imagemagick_path"]
    cfg --> check_ff["Validate firefox_profile path"]
    cfg --> check_ollama["Ping ollama_base_url/api/tags"]
    cfg --> check_nb2["Verify nanobanana2_api_key"]
    cfg --> check_whisper["Import faster_whisper (if local)"]
    
    check_magick --> results["Report FAIL/WARN/OK"]
    check_ff --> results
    check_ollama --> results
    check_nb2 --> results
    check_whisper --> results
```

**Sources:** [scripts/preflight_local.py:35-40](), [scripts/preflight_local.py:48-56](), [scripts/preflight_local.py:66-83](), [scripts/preflight_local.py:104-111]()

## External System Dependencies

Beyond Python, several system-level tools must be installed and accessible in the system `PATH` or defined in `config.json`.

### Binary Requirements

| Dependency | Required By | Purpose |
| :--- | :--- | :--- |
| **ImageMagick** | `moviepy` | Essential for rendering `TextClip` objects (subtitles) in videos. [scripts/preflight_local.py:48-50]() |
| **Firefox** | `Twitter`, `AFM` | The target browser for Selenium-based automation. [src/classes/Twitter.py:68]() |
| **Geckodriver** | `selenium` | Managed automatically by `GeckoDriverManager().install()`. [src/classes/Twitter.py:65]() |
| **Go Runtime** | `Outreach` | Required to compile and run the Google Maps scraper binary. |
| **Ollama** | `llm_provider.py` | Local server hosting the LLMs used for `generate_text`. [src/llm_provider.py:1-20]() |

**Sources:** [scripts/preflight_local.py:48-50](), [src/classes/Twitter.py:65-70](), [src/classes/AFM.py:63-68](), [src/llm_provider.py:1-20]()

### Browser Integration (Firefox)

The `Twitter` and `AffiliateMarketing` (AFM) classes rely on persistent Firefox profiles to maintain authentication states.

- **Initialization**: `Twitter.__init__` and `AffiliateMarketing.__init__` set the `-profile` argument in `Options()` to the user's `fp_profile_path`. [src/classes/Twitter.py:61-62](), [src/classes/AFM.py:59-60]()
- **Headless Mode**: Controlled via `get_headless()` from `config.py`. [src/classes/Twitter.py:52-53](), [src/classes/AFM.py:50-51]()
- **Element Interaction**: The `Twitter.post` method uses `WebDriverWait` and `expected_conditions` (EC) to interact with selectors like `tweetTextarea_0` and `tweetButton`. [src/classes/Twitter.py:94-132]()
- **Product Scraping**: `AffiliateMarketing.scrape_product_information` uses `self.browser.find_element` to extract Amazon data via `AMAZON_PRODUCT_TITLE_ID` and `AMAZON_FEATURE_BULLETS_ID`. [src/classes/AFM.py:91-118]()

**Sources:** [src/classes/Twitter.py:48-71](), [src/classes/AFM.py:46-68](), [src/classes/Twitter.py:94-132](), [src/classes/AFM.py:91-118]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.example.json](config.example.json)
- [docs/Configuration.md](docs/Configuration.md)
- [src/config.py](src/config.py)

</details>



This page provides a comprehensive reference of all configuration options available in MoneyPrinterV2. It focuses on the technical details of the configuration system, including available settings, their default values, and how they are used throughout the application.

## Configuration System Overview

MoneyPrinterV2 uses a JSON-based configuration system. When first running the application, you should create a `config.json` file in the root directory by copying the provided `config.example.json` template [docs/Configuration.md:3-3](). The application accesses these configuration values through getter functions in the `src/config.py` module [src/config.py:32-226]().

### Configuration Data Flow

The following diagram illustrates how configuration values move from the static JSON file into the functional logic of the application.

**Figure 1: Configuration Resolution Flow**
```mermaid
flowchart TD
    subgraph "File Space"
        ["config.json"]
        ["config.example.json"]
    end

    subgraph "Code Entity Space (src/config.py)"
        ["get_email_credentials()"]
        ["get_ollama_model()"]
        ["get_nanobanana2_api_key()"]
        ["get_tts_voice()"]
        ["get_scraper_timeout()"]
    end

    subgraph "Feature Space"
        ["Outreach Class"]
        ["YouTube Class"]
        ["Twitter Class"]
        ["PostBridge Integration"]
    end

    ["config.example.json"] -- "Manual Copy" --> ["config.json"]
    ["config.json"] -- "json.load()" --> ["get_email_credentials()"]
    ["config.json"] -- "json.load()" --> ["get_ollama_model()"]
    ["config.json"] -- "json.load()" --> ["get_nanobanana2_api_key()"]
    ["config.json"] -- "json.load()" --> ["get_tts_voice()"]
    ["config.json"] -- "json.load()" --> ["get_scraper_timeout()"]

    ["get_email_credentials()"] -- "SMTP Auth" --> ["Outreach Class"]
    ["get_ollama_model()"] -- "Script Gen" --> ["YouTube Class"]
    ["get_nanobanana2_api_key()"] -- "Image Gen" --> ["YouTube Class"]
    ["get_tts_voice()"] -- "Audio Gen" --> ["YouTube Class"]
    ["get_scraper_timeout()"] -- "Go Scraper Control" --> ["Outreach Class"]
```

Sources: [src/config.py:39-40](), [src/config.py:122-125](), [docs/Configuration.md:1-5](), [src/config.py:203-204]()

## Comprehensive Parameter Reference

### General & Browser Settings

| Key | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `verbose` | `boolean` | `true` | Enables detailed console logging via `get_verbose()` [src/config.py:42-50](). |
| `threads` | `number` | `2` | Number of CPU threads for MoviePy rendering [src/config.py:146-154](). |
| `firefox_profile` | `string` | `""` | Path to a Firefox profile to bypass social media logins [src/config.py:52-60](). |
| `headless` | `boolean` | `false` | If `true`, Selenium runs without a GUI window [src/config.py:62-70](). |

Sources: [config.example.json:2-12](), [docs/Configuration.md:7-17]()

### AI & Media Generation Settings

MoneyPrinterV2 supports local LLMs via Ollama and image generation via Nano Banana 2 (Gemini).

| Key | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `ollama_base_url` | `string` | `http://127.0.0.1:11434` | Endpoint for the local Ollama instance [src/config.py:72-80](). |
| `ollama_model` | `string` | `""` | The specific model (e.g., `llama3.2:3b`). If empty, user is prompted [src/config.py:82-90](). |
| `nanobanana2_api_key` | `string` | `""` | Gemini API key. Falls back to `GEMINI_API_KEY` env var [src/config.py:115-125](). |
| `nanobanana2_model` | `string` | `gemini-3.1-flash-image-preview` | The Gemini model used for image synthesis [src/config.py:126-134](). |
| `nanobanana2_aspect_ratio` | `string` | `9:16` | Aspect ratio for the generated images [src/config.py:136-144](). |
| `tts_voice` | `string` | `Jasper` | Voice ID for KittenTTS (Options: Bella, Jasper, Luna, etc.) [src/config.py:226-234](). |
| `font` | `string` | `bold_font.ttf` | Font file name located in the `fonts/` directory [docs/Configuration.md:38-38](). |
| `imagemagick_path` | `string` | `""` | Absolute path to the ImageMagick binary (required for MoviePy) [docs/Configuration.md:39-39](). |
| `script_sentence_length` | `number` | `4` | Number of sentences generated for the video script [docs/Configuration.md:40-40](). |

Sources: [src/config.py:72-144](), [config.example.json:5-11](), [docs/Configuration.md:10-16](), [config.example.json:34-34]()

### Transcription (STT) Settings

The system allows choosing between local processing and cloud-based APIs for generating subtitles.

| Key | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `stt_provider` | `string` | `local_whisper` | Options: `local_whisper` or `third_party_assemblyai` [docs/Configuration.md:30-32](). |
| `whisper_model` | `string` | `base` | Model size for Faster-Whisper (e.g., `tiny`, `small`, `medium`, `large-v3`) [docs/Configuration.md:33-33](). |
| `whisper_device` | `string` | `auto` | Execution device: `cpu` or `cuda` [docs/Configuration.md:34-34](). |
| `whisper_compute_type` | `string` | `int8` | Precision level for Whisper (e.g., `float16`, `int8`) [docs/Configuration.md:35-35](). |
| `assembly_ai_api_key` | `string` | `""` | API key for AssemblyAI cloud transcription [docs/Configuration.md:36-36](). |

Sources: [config.example.json:26-30](), [docs/Configuration.md:30-36]()

### Business Outreach & Email Settings

These parameters control the Go-based Google Maps scraper and the SMTP mailer.

| Key | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `google_maps_scraper` | `string` | `(GitHub URL)` | Source URL for the `google-maps-scraper` Go package [src/config.py:176-184](). |
| `google_maps_scraper_niche`| `string` | `""` | The search term for local businesses [src/config.py:186-194](). |
| `scraper_timeout` | `number` | `300` | Max seconds to wait for scraper results [src/config.py:196-204](). |
| `email` | `object` | `(SMTP info)` | Nested object containing `smtp_server`, `smtp_port`, `username`, and `password` [src/config.py:32-40](). |
| `outreach_message_subject`| `string` | `I have a question...` | Subject line (supports `{{COMPANY_NAME}}` placeholder) [src/config.py:206-214](). |
| `outreach_message_body_file`| `string` | `outreach_message.html` | Path to the HTML template for the email body [src/config.py:216-224](). |

Sources: [src/config.py:176-224](), [config.example.json:15-25](), [docs/Configuration.md:19-29]()

### Post Bridge Settings

Post Bridge handles cross-posting from YouTube to other platforms like TikTok and Instagram.

| Key | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `post_bridge.enabled` | `boolean` | `false` | Global toggle for the Post Bridge integration [docs/Configuration.md:42-42](). |
| `post_bridge.api_key` | `string` | `""` | Post Bridge API key. Falls back to `POST_BRIDGE_API_KEY` env var [docs/Configuration.md:43-43](). |
| `post_bridge.platforms` | `string[]` | `["tiktok", "instagram"]` | Target platforms for crossposting [docs/Configuration.md:44-44](). |
| `post_bridge.account_ids` | `number[]` | `[]` | Optional fixed IDs to skip interactive account selection [docs/Configuration.md:45-45](). |
| `post_bridge.auto_crosspost`| `boolean` | `false` | If true, posts without confirmation after YouTube upload [docs/Configuration.md:46-46](). |

Sources: [config.example.json:35-41](), [docs/Configuration.md:41-46]()

## Implementation Detail: Configuration Helpers

The application does not access `config.json` directly in feature modules. Instead, it uses `src/config.py` which provides a layer of abstraction and default values.

**Figure 2: Config Class Structure**
```mermaid
classDiagram
    class ConfigHelper {
        +get_email_credentials()
        +get_verbose()
        +get_ollama_model()
        +get_nanobanana2_api_key()
        +get_threads()
        +get_scraper_timeout()
        +assert_folder_structure()
    }

    class FeatureModule {
        <<Interface>>
        +execute()
    }

    ConfigHelper <.. FeatureModule : "calls via src/config.py"
    ConfigHelper --|> ["config.json"] : "reads"
```

### Environment Variable Fallbacks
For sensitive keys, the system supports environment variables if the JSON key is empty:
- **Nano Banana 2 API Key**: If `nanobanana2_api_key` is `""`, the system calls `os.environ.get("GEMINI_API_KEY", "")` [src/config.py:123-124]().
- **Post Bridge API Key**: If `post_bridge.api_key` is `""`, the system falls back to `POST_BRIDGE_API_KEY` [docs/Configuration.md:98-98]().

Sources: [src/config.py:10-25](), [src/config.py:122-125](), [docs/Configuration.md:95-105]()

---

# Page: System Constants and Identifiers

# System Constants and Identifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/preflight_local.py](scripts/preflight_local.py)
- [src/constants.py](src/constants.py)
- [src/llm_provider.py](src/llm_provider.py)

</details>



This document provides comprehensive reference documentation for all system constants, UI element identifiers, and string mappings used throughout the MoneyPrinter V2 codebase. These constants centralize critical system identifiers including web element selectors for browser automation, user interface menu options, and AI model management interfaces.

For information about configuration parameters and their values, see [Configuration Reference](4.2). For details about the application's menu system implementation, see [Application Flow and Entry Points](2.1).

## Web Element Identifiers

MoneyPrinter V2 uses Selenium browser automation to interact with social media platforms and e-commerce sites. All web element identifiers are centralized in `src/constants.py` to facilitate maintenance and updates when platform interfaces change.

### Twitter Platform Identifiers

The system defines specific CSS classes and XPath selectors for Twitter interaction:

| Constant | Type | Purpose |
|----------|------|---------|
| `TWITTER_TEXTAREA_CLASS` | CSS Class | Identifies the tweet composition text area [src/constants.py:5-5]() |
| `TWITTER_POST_BUTTON_XPATH` | XPath | Locates the tweet post/publish button [src/constants.py:6-6]() |

The `TWITTER_TEXTAREA_CLASS` contains the exact CSS class string used by Twitter's draft editor, while `TWITTER_POST_BUTTON_XPATH` provides the full XPath to the post button element [src/constants.py:5-6]().

### YouTube Platform Identifiers

YouTube automation requires multiple element identifiers for the video upload workflow in YouTube Studio:

| Constant | Type | Purpose |
|----------|------|---------|
| `YOUTUBE_TEXTBOX_ID` | ID | Video description input field [src/constants.py:45-45]() |
| `YOUTUBE_MADE_FOR_KIDS_NAME` | Name | "Made for kids" radio button [src/constants.py:46-46]() |
| `YOUTUBE_NOT_MADE_FOR_KIDS_NAME` | Name | "Not made for kids" radio button [src/constants.py:47-47]() |
| `YOUTUBE_NEXT_BUTTON_ID` | ID | Navigation button during upload steps [src/constants.py:48-48]() |
| `YOUTUBE_RADIO_BUTTON_XPATH` | XPath | Generic radio button label selector [src/constants.py:49-49]() |
| `YOUTUBE_DONE_BUTTON_ID` | ID | Final upload completion/publish button [src/constants.py:50-50]() |

These identifiers map to specific steps in the YouTube Studio upload interface [src/constants.py:45-50]().

### Amazon Product Identifiers

For Affiliate Marketing (AFM) automation, the system defines selectors for product information extraction:

| Constant | Type | Purpose |
|----------|------|---------|
| `AMAZON_PRODUCT_TITLE_ID` | ID | Main product title element [src/constants.py:53-53]() |
| `AMAZON_FEATURE_BULLETS_ID` | ID | Product feature bullet points list [src/constants.py:54-54]() |

These enable automated product data scraping for affiliate content generation [src/constants.py:53-54]().

**Web Element Mapping Architecture**

Title: DOM Identifier to Code Entity Mapping
```mermaid
graph TB
    subgraph "Web_Platforms"
        Twitter["Twitter.com"]
        YouTube["YouTube Studio"] 
        Amazon["Amazon.com"]
    end
    
    subgraph "src/constants.py"
        TwitterConsts["TWITTER_TEXTAREA_CLASS<br/>TWITTER_POST_BUTTON_XPATH"]
        YouTubeConsts["YOUTUBE_TEXTBOX_ID<br/>YOUTUBE_NEXT_BUTTON_ID<br/>YOUTUBE_DONE_BUTTON_ID"]
        AmazonConsts["AMAZON_PRODUCT_TITLE_ID<br/>AMAZON_FEATURE_BULLETS_ID"]
    end
    
    subgraph "Automation_Logic"
        TwitterClass["Twitter Class (src/twitter.py)"]
        YouTubeClass["YouTube Class (src/youtube.py)"]
        AFMClass["AFM Class (src/afm.py)"]
    end
    
    Twitter -.-> TwitterConsts
    YouTube -.-> YouTubeConsts
    Amazon -.-> AmazonConsts
    
    TwitterConsts --> TwitterClass
    YouTubeConsts --> YouTubeClass
    AmazonConsts --> AFMClass
```

Sources: [src/constants.py:5-7](), [src/constants.py:45-50](), [src/constants.py:53-54]()

## User Interface Menu Constants

The application's command-line interface uses predefined arrays in `src/constants.py` to ensure consistency across different interaction contexts.

### Main Application Menu

The primary application menu options are defined in the `OPTIONS` array:

```python
OPTIONS = [
    "YouTube Shorts Automation",
    "Twitter Bot",
    "Affiliate Marketing",
    "Outreach",
    "Quit"
]
```
This corresponds directly to the four main automation modules plus the exit option [src/constants.py:8-14]().

### Module-Specific Menu Systems

Each automation module implements its own submenu structure and CRON configuration options:

**Twitter Bot Options**
- `TWITTER_OPTIONS`: ["Post something", "Show all Posts", "Setup CRON Job", "Quit"] [src/constants.py:16-21]()
- `TWITTER_CRON_OPTIONS`: ["Once a day", "Twice a day", "Thrice a day", "Quit"] [src/constants.py:23-28]()

**YouTube Automation Options**  
- `YOUTUBE_OPTIONS`: ["Upload Short", "Show all Shorts", "Setup CRON Job", "Quit"] [src/constants.py:30-35]()
- `YOUTUBE_CRON_OPTIONS`: ["Once a day", "Twice a day", "Thrice a day", "Quit"] [src/constants.py:37-42]()

**Menu System Hierarchy**

Title: Application Menu Structure
```mermaid
graph TD
    MainMenu["OPTIONS<br/>(Main Menu)"]
    
    YouTubeMain["YOUTUBE_OPTIONS"]
    TwitterMain["TWITTER_OPTIONS"]
    AFM["Affiliate Marketing"]
    Outreach["Outreach"]
    
    YouTubeCron["YOUTUBE_CRON_OPTIONS"]
    TwitterCron["TWITTER_CRON_OPTIONS"]
    
    MainMenu --> YouTubeMain
    MainMenu --> TwitterMain  
    MainMenu --> AFM
    MainMenu --> Outreach
    
    YouTubeMain --> YouTubeCron
    TwitterMain --> TwitterCron
    
    YouTubeCron --> Daily["Once a day"]
    YouTubeCron --> Twice["Twice a day"] 
    YouTubeCron --> Thrice["Thrice a day"]
    
    TwitterCron --> Daily2["Once a day"]
    TwitterCron --> Twice2["Twice a day"]
    TwitterCron --> Thrice2["Thrice a day"]
```

Sources: [src/constants.py:8-42]()

## LLM Provider Interface

The `src/llm_provider.py` module manages interactions with the local Ollama server. It provides a standardized interface for model selection and text generation.

### Model Management Functions

The module maintains a global state for the selected model and interacts with the Ollama client:

| Function | Purpose | Implementation Detail |
|----------|---------|-----------------------|
| `list_models()` | Retrieves available Ollama models | Calls `_client().list()` and returns sorted names [src/llm_provider.py:12-20]() |
| `select_model(model)` | Sets the active model | Updates global `_selected_model` variable [src/llm_provider.py:23-31]() |
| `get_active_model()` | Returns the current selection | Returns `_selected_model` [src/llm_provider.py:34-38]() |
| `generate_text(prompt)` | Generates text content | Uses `_client().chat()` with the user prompt [src/llm_provider.py:41-63]() |

### LLM Data Flow

Title: LLM Provider to Ollama Communication
```mermaid
flowchart LR
    subgraph "src/llm_provider.py"
        direction TB
        Client["_client()"]
        Select["select_model()"]
        Gen["generate_text()"]
        State[("_selected_model")]
    end

    subgraph "External"
        Ollama["Ollama Local Server"]
    end

    Select --> State
    State --> Gen
    Gen --> Client
    Client <--> Ollama
```

Sources: [src/llm_provider.py:5-63]()

## System Verification Identifiers

During the system startup or preflight checks, identifiers are used to validate the environment. The `scripts/preflight_local.py` script checks for the presence of these constants and external dependencies.

| Identifier / Check | Purpose | Logic |
|--------------------|---------|-------|
| `stt_provider` | Validates speech-to-text | Checks for `local_whisper` and `faster_whisper` import [scripts/preflight_local.py:44,104]() |
| `ollama_base_url` | Validates LLM availability | Pings `{base}/api/tags` to check connectivity [scripts/preflight_local.py:67-68]() |
| `nanobanana2_api_key` | Validates image generation | Ensures API key is present in config or environment [scripts/preflight_local.py:85-96]() |

Sources: [scripts/preflight_local.py:44-112]()

## Constants Organization and Usage Patterns

The constants system follows several organizational principles:

### Naming Conventions
Constants use descriptive prefixes indicating their target platform or system:
- `TWITTER_*`: Twitter platform identifiers [src/constants.py:5-6]()
- `YOUTUBE_*`: YouTube platform identifiers [src/constants.py:45-50]()
- `AMAZON_*`: Amazon platform identifiers [src/constants.py:53-54]()
- `*_OPTIONS`: Menu option arrays [src/constants.py:8-35]()
- `*_CRON_OPTIONS`: Scheduling frequency arrays [src/constants.py:23-42]()

### Identifier Types
The system categorizes identifiers by their technical implementation:
- **CSS Classes**: `TWITTER_TEXTAREA_CLASS` [src/constants.py:5]()
- **Element IDs**: `YOUTUBE_TEXTBOX_ID`, `AMAZON_PRODUCT_TITLE_ID` [src/constants.py:45,53]()
- **XPath Selectors**: `TWITTER_POST_BUTTON_XPATH`, `YOUTUBE_RADIO_BUTTON_XPATH` [src/constants.py:6,49]()
- **HTML Names**: `YOUTUBE_MADE_FOR_KIDS_NAME` [src/constants.py:46]()

### Maintenance Considerations
Centralizing these constants provides several advantages:
- **Platform Resilience**: When social media platforms update their interfaces, only `src/constants.py` requires modification.
- **Consistency**: All automation modules reference identical selectors.
- **Debugging**: Element identification issues can be traced to a single source.
- **Testing**: Constants can be easily mocked or overridden for testing environments.

Sources: [src/constants.py:1-54](), [src/llm_provider.py:1-63](), [scripts/preflight_local.py:1-124]()

---

# Page: Post Bridge Integration

# Post Bridge Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/PostBridge.md](docs/PostBridge.md)
- [docs/repo/PostBridgeBanner.png](docs/repo/PostBridgeBanner.png)
- [src/classes/PostBridge.py](src/classes/PostBridge.py)
- [src/post_bridge_integration.py](src/post_bridge_integration.py)

</details>



The Post Bridge integration provides a cross-posting mechanism that allows MoneyPrinterV2 to distribute successfully uploaded YouTube Shorts to additional platforms like TikTok and Instagram. This system acts as a hand-off layer that triggers after the primary YouTube automation pipeline completes [docs/PostBridge.md:14-14]().

## Overview

The integration is built around a dedicated client that communicates with the Post Bridge API to resolve social accounts, manage media uploads via signed URLs, and create multi-platform posts [docs/PostBridge.md:7-12]().

### Key Components

| Component | File Path | Role |
| --- | --- | --- |
| `PostBridge` | [src/classes/PostBridge.py:20-20]() | Low-level API client handling HTTP requests, retries, and media uploads. |
| `post_bridge_integration` | [src/post_bridge_integration.py:1-1]() | High-level logic for account resolution and workflow orchestration. |
| `maybe_crosspost_youtube_short` | [src/post_bridge_integration.py:126-126]() | The primary entry point called after a YouTube upload. |

Sources: [src/classes/PostBridge.py:20-25](), [src/post_bridge_integration.py:126-144](), [docs/PostBridge.md:7-14]()

## Post Bridge Client Implementation

The `PostBridge` class manages the lifecycle of a cross-post. It includes built-in retry logic for transient failures (HTTP 429, 500, 502, 503, 504) [src/classes/PostBridge.py:28-28]().

### Media Upload Flow
The upload process follows a three-step handshake:
1. **Metadata Registration**: The client sends file metadata (name, mime type, size) to `/media/create-upload-url` [src/classes/PostBridge.py:105-113]().
2. **Signed URL Upload**: The client receives a `upload_url` and performs a `PUT` request with the raw binary data [src/classes/PostBridge.py:124-132]().
3. **ID Association**: The resulting `media_id` is then used in the post creation payload [src/classes/PostBridge.py:134-134]().

### Account Resolution
The system resolves which social accounts to post to using `resolve_social_account_ids` [src/post_bridge_integration.py:14-14](). It follows a hierarchy:
1. **Explicit IDs**: If `account_ids` are defined in `config.json`, they are used immediately [src/post_bridge_integration.py:34-35]().
2. **Automatic Selection**: If only one account exists for a requested platform, it is selected automatically [src/post_bridge_integration.py:55-62]().
3. **Interactive Prompt**: In interactive mode, if multiple accounts exist for a platform, the user is prompted to choose [src/post_bridge_integration.py:79-92]().
4. **Safety Fallback**: In non-interactive (CRON) mode, if resolution is ambiguous (multiple accounts found but no IDs configured), the process is aborted to prevent incorrect posting [src/post_bridge_integration.py:64-69]().

### Data Flow: YouTube to Post Bridge
This diagram illustrates how data moves from the YouTube automation results into the Post Bridge ecosystem.

**Crosspost Data Mapping**
```mermaid
graph TD
    subgraph "YouTube Result"
        A["video_path"]
        B["title"]
    end

    subgraph "post_bridge_integration.py"
        C["maybe_crosspost_youtube_short"]
        D["resolve_social_account_ids"]
        E["build_platform_configurations"]
    end

    subgraph "PostBridge Client"
        F["upload_media"]
        G["create_post"]
    end

    A --> C
    B --> C
    C --> D
    C --> E
    A --> F
    F -->|"media_id"| G
    B -->|"caption"| G
    E -->|"platform_configurations"| G
    D -->|"social_account_ids"| G
```
Sources: [src/post_bridge_integration.py:126-207](), [src/classes/PostBridge.py:88-176]()

## Configuration and Workflows

The integration behavior is governed by the `post_bridge` block in `config.json` [docs/PostBridge.md:23-33]().

### Auto-Crosspost Logic
The `auto_crosspost` flag determines the degree of automation:
*   **Manual (False)**: In interactive mode, the user is asked "Cross-post this video...?" [src/post_bridge_integration.py:174-177]().
*   **Automatic (True)**: The system proceeds without confirmation. This is required for CRON execution; if `auto_crosspost` is false during a CRON run, the integration skips the post [src/post_bridge_integration.py:179-184]().

### Platform Overrides
The `build_platform_configurations` function handles platform-specific metadata requirements. Currently, it maps the YouTube title to the TikTok-specific `title` field [src/post_bridge_integration.py:105-123]().

## Code Entity Map

The following diagram maps the logical cross-posting steps to the specific functions and classes in the codebase.

**Logic to Code Mapping**
```mermaid
classDiagram
    class YouTubeAutomation {
        +upload_video()
    }
    class IntegrationModule {
        +maybe_crosspost_youtube_short()
        +resolve_social_account_ids()
        +build_platform_configurations()
    }
    class PostBridgeClient {
        +list_social_accounts()
        +upload_media()
        +create_post()
    }

    YouTubeAutomation ..> IntegrationModule : "calls after success"
    IntegrationModule --> PostBridgeClient : "uses"
    
    note for IntegrationModule "src/post_bridge_integration.py"
    note for PostBridgeClient "src/classes/PostBridge.py"
```
Sources: [src/post_bridge_integration.py:5-11](), [src/classes/PostBridge.py:20-41](), [docs/PostBridge.md:14-14]()

## Error Handling
The integration uses a custom exception `PostBridgeClientError` [src/classes/PostBridge.py:10-13](). 
*   **Validation**: Checks if the media file exists before attempting upload [src/classes/PostBridge.py:98-99]().
*   **API Failures**: Captures non-JSON responses and unexpected status codes [src/classes/PostBridge.py:184-193]().
*   **Retries**: Implements retry logic for specific status codes like 429 and 5xx [src/classes/PostBridge.py:28-28]().

Sources: [src/classes/PostBridge.py:10-190](), [src/post_bridge_integration.py:145-207](), [docs/PostBridge.md:72-80]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_config.py](tests/test_config.py)
- [tests/test_cron_post_bridge.py](tests/test_cron_post_bridge.py)
- [tests/test_post_bridge_client.py](tests/test_post_bridge_client.py)
- [tests/test_post_bridge_integration.py](tests/test_post_bridge_integration.py)

</details>



The MoneyPrinter V2 test suite is designed to validate configuration logic, API client reliability, and complex automation workflows without requiring live credentials or expensive compute resources. The infrastructure heavily utilizes the `unittest` framework and `unittest.mock` to simulate external dependencies.

## Test Suite Structure

The test suite is located in the `/tests` directory and is organized by functional area. It covers critical paths in the configuration system, the PostBridge API client, and the integration between automation tasks and cross-posting services.

| Test File | Focus Area | Key Components Tested |
| :--- | :--- | :--- |
| `tests/test_config.py` | Configuration Validation | `config.get_post_bridge_config` |
| `tests/test_post_bridge_client.py` | API Communication | `PostBridge` class, Pagination, Rate-limiting |
| `tests/test_post_bridge_integration.py` | Workflow Logic | `maybe_crosspost_youtube_short`, `resolve_social_account_ids` |
| `tests/test_cron_post_bridge.py` | Background Tasks | `cron.main` integration with `PostBridge` |

Sources: [tests/test_config.py:18-81](), [tests/test_post_bridge_client.py:29-153](), [tests/test_post_bridge_integration.py:19-149](), [tests/test_cron_post_bridge.py:42-85]()

## Mocking and Dependency Injection

Because MoneyPrinter V2 relies on heavy external dependencies (Selenium, MoviePy, KittenTTS, Ollama), the test suite uses extensive patching to ensure tests are fast and deterministic.

### Dependency Patching Pattern
In `tests/test_cron_post_bridge.py`, modules that would otherwise attempt to initialize hardware or network connections are replaced with `types.ModuleType` objects or `unittest.mock.Mock` instances before the core logic is imported [tests/test_cron_post_bridge.py:15-38](). This prevents `ImportError` or side effects from unconfigured environments.

### Code Entity to Mock Association
The following diagram illustrates how the testing infrastructure isolates the system under test (SUT) from its heavy dependencies.

**Test Isolation Architecture**
```mermaid
graph TD
    subgraph "Test Runner (unittest)"
        [tests/test_cron_post_bridge.py]
        [tests/test_post_bridge_client.py]
    end

    subgraph "Mocked Dependencies"
        ["fake_kittentts"]
        ["fake_ollama"]
        ["session (Mock)"]
    end

    subgraph "System Under Test (SUT)"
        ["src/cron.py"]
        ["src/classes/PostBridge.py"]
    end

    [tests/test_cron_post_bridge.py] -- "patches" --> ["fake_kittentts"]
    [tests/test_cron_post_bridge.py] -- "patches" --> ["fake_ollama"]
    [tests/test_cron_post_bridge.py] -- "executes" --> ["src/cron.py"]
    [tests/test_post_bridge_client.py] -- "injects" --> ["session (Mock)"]
    [tests/test_post_bridge_client.py] -- "executes" --> ["src/classes/PostBridge.py"]
    ["src/cron.py"] -- "calls" --> ["fake_kittentts"]
    ["src/classes/PostBridge.py"] -- "calls" --> ["session (Mock)"]
```
Sources: [tests/test_cron_post_bridge.py:15-38](), [tests/test_post_bridge_client.py:32-33]()

## Configuration Validation

`tests/test_config.py` ensures that the system fails safely when provided with malformed `config.json` files. It uses `tempfile.TemporaryDirectory` to create isolated environments for each test case [tests/test_config.py:24-25]().

**Key Validation Behaviors:**
*   **Default Fallback:** If `platforms` are missing, the system defaults to `["tiktok", "instagram"]` [tests/test_config.py:30-30]().
*   **Fail-Closed:** If the `platforms` key is a string instead of a list, it returns an empty list to prevent unintended posting [tests/test_config.py:64-64]().
*   **Schema Resilience:** If the `post_bridge` key is `null`, the system resets to default disabled states rather than crashing [tests/test_config.py:78-80]().

Sources: [tests/test_config.py:19-81]()

## PostBridge Client Testing

The `PostBridge` client tests in `tests/test_post_bridge_client.py` focus on the robustness of the HTTP communication layer.

### Pagination and Retries
The client is tested to ensure it follows `meta.next` links during account listing [tests/test_post_bridge_client.py:31-65](). It also includes logic to handle HTTP 429 (Too Many Requests) by retrying after a sleep period [tests/test_post_bridge_client.py:83-99](). For streamed uploads, the client ensures the file pointer is `seek(0)` rewound before a retry attempt [tests/test_post_bridge_client.py:130-153]().

### Media Upload Security
A critical test validates that the `PostBridge` API Bearer token is **not** forwarded to the signed S3/GCS upload URL provided by the backend, preventing credential leakage to third-party storage providers [tests/test_post_bridge_client.py:101-128]().

**Data Flow: Secure Media Upload**
```mermaid
sequenceDiagram
    participant T as "test_upload_media"
    participant C as "PostBridge.upload_media"
    participant A as "PostBridge API"
    participant S as "Signed Storage URL"

    T->>C: "upload_media('/tmp/video.mp4')"
    C->>A: "GET /v1/media/upload-url (with Bearer Token)"
    A-->>C: "200 OK (upload_url, media_id)"
    C->>S: "PUT video data (NO Bearer Token)"
    S-->>C: "200 OK"
    C-->>T: "return media_id"
```
Sources: [tests/test_post_bridge_client.py:101-128](), [tests/test_post_bridge_client.py:130-153]()

## Integration and Workflow Testing

`tests/test_post_bridge_integration.py` verifies the high-level logic used during the crossposting workflow.

### Account Resolution
The function `resolve_social_account_ids` is tested for two modes:
1.  **Interactive:** Prompts the user to select from multiple accounts on the same platform [tests/test_post_bridge_integration.py:20-38]().
2.  **Non-Interactive:** Skips platforms with ambiguous account configurations to prevent errors in background cron jobs [tests/test_post_bridge_integration.py:40-54]().

### Cron Integration
`tests/test_cron_post_bridge.py` ensures that the `maybe_crosspost_youtube_short` workflow is only triggered if the primary YouTube upload is successful [tests/test_cron_post_bridge.py:49-84](). If `youtube_instance.upload_video` returns `False`, the crossposting logic is bypassed entirely [tests/test_cron_post_bridge.py:69-84]().

Sources: [tests/test_post_bridge_integration.py:15-54](), [tests/test_cron_post_bridge.py:42-85]()

## Running Tests

Tests are designed to be run from the project root using the standard Python `unittest` discovery:

```bash
# Run all tests
python3 -m unittest discover tests

# Run a specific test file
python3 tests/test_post_bridge_client.py
```

Sources: [tests/test_config.py:83-84](), [tests/test_post_bridge_client.py:155-156]()

---

# Page: Development and Community

# Development and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document provides comprehensive information for developers and contributors interested in participating in the MoneyPrinter V2 project. It covers the contribution workflow, community standards, development roadmap, and technical guidelines for extending the platform's automation capabilities.

For installation and setup instructions, see [Installation and Setup](#1.1). For detailed technical implementation guidance, see [Technical Reference](#4).

## Project Structure and Contribution Workflow

MoneyPrinter V2 follows a structured development process that emphasizes quality, collaboration, and maintainability. The project maintains clear separation between core orchestration logic and individual automation modules.

### Codebase Organization for Contributors

```mermaid
graph TD
    subgraph "Entry_Points"
        Main["src/main.py<br/>CLI Menu Loop"]
        Cron["src/cron.py<br/>Headless Runner"]
    end

    subgraph "Automation_Classes"
        YT["src/classes/YouTube.py"]
        TW["src/classes/Twitter.py"]
        AFM["src/classes/AFM.py"]
        OUT["src/classes/Outreach.py"]
        TTS["src/classes/Tts.py"]
    end

    subgraph "Shared_Logic"
        LLM["src/llm_provider.py<br/>generate_text()"]
        CONF["src/config.py<br/>Getter Functions"]
        CACHE["src/cache.py<br/>JSON Persistence"]
        UTIL["src/utils.py<br/>File/Process Helpers"]
    end

    Main --> YT & TW & AFM & OUT
    Cron --> Main
    YT & TW & AFM & OUT --> LLM
    YT & TW & AFM & OUT --> CACHE
    YT & TW & AFM & OUT --> CONF
    YT & TTS --> UTIL
```

**Sources:** [AGENTS.md:3-8](), [src/main.py:1-20]()

### Contribution Process Flow

```mermaid
flowchart TD
    subgraph "Issue_Management"
        CreateIssue["Create GitHub Issue<br/>label: enhancement/bug"]
        IssueReview["Issue Review<br/>by Maintainers"]
    end
    
    subgraph "Development_Workflow"
        CreateBranch["Create Feature Branch<br/>from main"]
        CodeDevelopment["Implement Logic<br/>in src/classes/"]
        Preflight["Run scripts/preflight_local.py"]
        SmokeTest["Smoke Test via src/main.py"]
    end
    
    subgraph "Pull_Request_Process"
        CreatePR["Create PR against main"]
        WIPLabel["Apply 'WIP' label if<br/>not ready for merge"]
        PRReview["Code Review & Merge"]
    end
    
    CreateIssue --> IssueReview
    IssueReview --> CreateBranch
    CreateBranch --> CodeDevelopment
    CodeDevelopment --> Preflight
    Preflight --> SmokeTest
    SmokeTest --> CreatePR
    CreatePR --> WIPLabel
    WIPLabel --> PRReview
```

**Sources:** [CONTRIBUTING.md:1-11](), [AGENTS.md:26-38]()

## Community Standards and Guidelines

The MoneyPrinter V2 community operates under a comprehensive set of standards designed to foster collaboration and maintain project quality. For full details, see [Contributing Guidelines](#5.1).

### Contribution Requirements

| Requirement | Description | Reference |
|-------------|-------------|-----------|
| **Target Branch** | All PRs must target the `main` branch | [CONTRIBUTING.md:5]() |
| **Issue Linkage** | Every PR must be associated with an existing issue | [CONTRIBUTING.md:6]() |
| **Documentation** | Clear title and detailed description required | [CONTRIBUTING.md:7]() |
| **Scope Limitation** | Only one feature or bug fix per PR | [CONTRIBUTING.md:8]() |
| **Work-in-Progress** | Use `WIP` label for incomplete submissions | [CONTRIBUTING.md:9]() |
| **AI Agent Guidelines** | Specific instructions for AI/LLM contributors (e.g., `CLAUDE.md`) | [AGENTS.md:1-41]() |

### Code of Conduct Framework

The project adheres to the Contributor Covenant v1.4 with specific adaptations for the automation context.

**Core Values:**
- **Trust & Respect:** Recognition of diverse perspectives and inclusive language [CODE_OF_CONDUCT.md:3-7]().
- **Collaboration:** Attempting collaboration before conflict and focusing on community benefit [CODE_OF_CONDUCT.md:14-17]().
- **Transparency:** Open decision-making and clear documentation of automated workflows [CODE_OF_CONDUCT.md:3]().

**Enforcement Mechanism:**
- Anonymous reporting through Discord community: `https://dsc.gg/fuji-community` [CODE_OF_CONDUCT.md:39]().
- Project maintainers have the right to remove non-aligned comments, commits, or contributions [CODE_OF_CONDUCT.md:34-36]().

**Sources:** [CODE_OF_CONDUCT.md:1-47](), [CONTRIBUTING.md:13-15]()

## Development Roadmap and Planned Features

The project maintains an active development roadmap focused on expanding automation capabilities across multiple monetization channels. For a detailed list of upcoming tasks, see [Development Roadmap](#5.2).

### Feature Implementation Standards

When implementing new features, contributors should follow the established module architecture:
1. **Target Python 3.12** as the project requirement [AGENTS.md:18]().
2. **Modular Logic:** Keep provider-specific code in `src/classes/` [AGENTS.md:23]().
3. **Coding Style:** Use `snake_case` for functions/variables and `PascalCase` for classes [AGENTS.md:20-21]().
4. **Configuration Support:** Utilize `src/config.py` for reading parameters from `config.json` [AGENTS.md:6]().
5. **Caching:** Persist state using `src/cache.py` [AGENTS.md:6]().

**Sources:** [AGENTS.md:18-25]()

## Getting Involved as a Contributor

### Technical Prerequisites

Contributors should be comfortable with:
- **Python 3.12** syntax and standard libraries [AGENTS.md:18]().
- **Selenium** for browser automation and profile management [AGENTS.md:23]().
- **Go** (Golang) for maintaining the Google Maps scraper in the Outreach module [AGENTS.md:8]().

### Development Environment Setup

1. **Bootstrap:** Run `bash scripts/setup_local.sh` to create the virtual environment and install dependencies [AGENTS.md:11]().
2. **Validation:** Run `python3 scripts/preflight_local.py` to ensure all services and configurations are ready [AGENTS.md:13]().
3. **Interactive Testing:** Launch the app via `python3 src/main.py` to test impacted flows [AGENTS.md:14]().

For more details on specific guidelines, see [Contributing Guidelines](#5.1), [Development Roadmap](#5.2), and [License and Legal](#5.3).

**Sources:** [AGENTS.md:10-15](), [CODE_OF_CONDUCT.md:39]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document provides comprehensive guidelines for contributing to the MoneyPrinterV2 project. It covers technical implementation details for contributors, PR rules, community standards, and AI agent instructions.

## Project Philosophy and Structure

MoneyPrinterV2 (MPV2) is a Python 3.12 CLI tool designed for automation [CLAUDE.md:7-11](). The project follows a "Provider Pattern" for services like LLMs and Image Generation, dispatching tasks based on `config.json` settings [CLAUDE.md:41-49]().

### Technical Architecture Overview

The following diagram bridges the natural language concepts of the automation modules to their specific code entities.

**Code Entity Map: Automation Dispatch**
```mermaid
graph TD
    subgraph "Entry Points"
        main["src/main.py (Interactive Menu)"]
        cron["src/cron.py (Headless/Scheduled)"]
    end

    subgraph "Service Providers (src/classes/)"
        YT["YouTube.py (Video Pipeline)"]
        TW["Twitter.py (Selenium Bot)"]
        AFM["AFM.py (Amazon Scraper)"]
        OUT["Outreach.py (Maps/Email)"]
        TTS["Tts.py (KittenTTS Wrapper)"]
    end

    subgraph "Support Systems"
        LLM["src/llm_provider.py (Ollama SDK)"]
        CFG["src/config.py (30+ Getters)"]
        CACHE["src/cache.py (JSON Persistence)"]
    end

    main --> YT
    main --> TW
    main --> AFM
    main --> OUT
    cron --> YT
    cron --> TW
    
    YT --> TTS
    YT --> LLM
    AFM --> LLM
    TW --> LLM
    
    YT & TW & AFM & OUT --> CFG
    YT & TW & AFM & OUT --> CACHE
```
Sources: [AGENTS.md:3-8](), [CLAUDE.md:35-61]()

## Development Environment

### Setup and Validation
Contributors should use the provided helper scripts to ensure their environment matches the project requirements.

1.  **Bootstrap**: Run `bash scripts/setup_local.sh` to create the virtual environment and install dependencies [AGENTS.md:11]().
2.  **Preflight**: Before submitting any code, run `python3 scripts/preflight_local.py` to validate provider and configuration readiness [AGENTS.md:13]().
3.  **Manual Install**: If needed, use `pip install -r requirements.txt` [AGENTS.md:12]().

### Coding Standards
- **Python Version**: Target Python 3.12 strictly [AGENTS.md:18]().
- **Naming**: Use `snake_case` for functions/variables, `PascalCase` for classes, and `UPPER_SNAKE_CASE` for constants [AGENTS.md:20-22]().
- **Imports**: The application adds `src/` to `sys.path`. Always use bare module names (e.g., `from config import ...`) rather than relative or `src.` prefixed imports [CLAUDE.md:33]().
- **State**: Persistent state must live in the `.mp/` directory as JSON files managed via `src/cache.py` [CLAUDE.md:55, 64]().

Sources: [AGENTS.md:10-24](), [CLAUDE.md:15-33]()

## Pull Request Process

All contributors must follow these rules when opening a Pull Request (PR):

1.  **Base Branch**: All PRs must be opened against the `main` branch [CONTRIBUTING.md:5]().
2.  **Issue Link**: Every PR must be linked to an existing issue. If one doesn't exist, create it first [CONTRIBUTING.md:6]().
3.  **Scope**: Limit each PR to exactly one feature or bug fix [CONTRIBUTING.md:8]().
4.  **WIP Status**: Mark incomplete PRs with a `WIP` label; remove it only when ready for review [CONTRIBUTING.md:9]().
5.  **Testing**: There is no automated CI suite. Contributors are responsible for manual smoke-testing the impacted flows via `src/main.py` [AGENTS.md:27-30]().

### Contribution Workflow
```mermaid
sequenceDiagram
    participant C as Contributor
    participant R as Repository (main)
    participant I as Issue Tracker

    C->>I: Open Issue / Discuss Feature
    C->>R: Fork & Create Branch
    Note over C: Implement logic in src/classes/
    C->>C: Run scripts/preflight_local.py
    C->>C: Smoke-test src/main.py
    C->>R: Open PR with clear title/description
    Note over R: Maintainer Review
    R-->>C: Request Changes (if any)
    C->>R: Push updates to branch
    R->>R: Merge into main
```
Sources: [CONTRIBUTING.md:1-10](), [AGENTS.md:33-37]()

## AI Agent Instructions (CLAUDE.md / AGENTS.md)

For developers using AI coding assistants (like Claude Code or GitHub Copilot), this repository includes specific instruction files:

- **CLAUDE.md**: Provides a high-level technical summary, including the "Provider Pattern" and directory roles [CLAUDE.md:1-80]().
- **AGENTS.md**: Contains repository-specific guidelines on build commands, testing, and naming conventions [AGENTS.md:1-41]().

Key instructions for AI:
- `src/config.py` getters re-read `config.json` on every call; do not implement local caching within these functions [CLAUDE.md:54]().
- `rem_temp_files()` in `src/utils.py` is used to clean the `.mp/` scratch space [CLAUDE.md:64]().

Sources: [CLAUDE.md:1-80](), [AGENTS.md:1-41]()

## Community Standards

### Code of Conduct
We foster a harassment-free experience for everyone. We prioritize:
- Inclusive language and respect for differing viewpoints [CODE_OF_CONDUCT.md:12-13]().
- Empathy and collaboration over conflict [CODE_OF_CONDUCT.md:16-17]().

Unacceptable behavior includes trolling, personal attacks, or publishing private information [CODE_OF_CONDUCT.md:22-29](). Maintainers reserve the right to remove content or ban users who violate these standards [CODE_OF_CONDUCT.md:35]().

### Reporting Violations
Instances of abusive behavior can be reported anonymously via our [Discord community](https://dsc.gg/fuji-community) [CODE_OF_CONDUCT.md:39]().

Sources: [CODE_OF_CONDUCT.md:1-47]()

## Funding

MoneyPrinterV2 is supported through GitHub Sponsors. You can support the project via the primary maintainer's profile:
- **GitHub**: [FujiwaraChoki](https://github.com/FujiwaraChoki)

Sources: [.github/FUNDING.yml:1-3]()

---

# Page: Development Roadmap

# Development Roadmap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Roadmap.md](docs/Roadmap.md)

</details>



This document outlines the planned features, enhancement requests, and future development direction for MoneyPrinter V2. It provides a technical overview of upcoming capabilities, their integration points within the existing system architecture, and the formal process for proposing and implementing new features based on the project's strategic goals.

## Current Development Priorities

The MoneyPrinter V2 development roadmap focuses on expanding automation capabilities across four key areas: enhanced content generation, new monetization channels, improved user experience, and technical infrastructure improvements.

### Planned Features

The following features are currently identified for implementation in the project roadmap:

| Feature | Category | Integration Module | Status |
|---------|----------|-------------------|---------|
| Automated Cold Calling | Business Outreach | `Outreach` class | Planned |
| Item Flipping (Sneakers) | Monetization | New module | Planned |  
| Create a Short based on long-form content | Content Generation | `YouTube` class | Planned |
| Subtitles for Shorts | Content Enhancement | `YouTube` class | Planned |

**Roadmap Priority Diagram**
```mermaid
graph TD
    subgraph "HighPriority"
        Subtitles["Subtitles for Shorts<br/>YouTube Enhancement"]
        LongForm["Long-form to Short<br/>Content Conversion"]
    end
    
    subgraph "MediumPriority"
        ColdCall["Automated Cold Calling<br/>Outreach Expansion"]
    end
    
    subgraph "FutureDevelopment"
        Flipping["Item Flipping<br/>New Revenue Stream"]
    end
    
    subgraph "CurrentSystem"
        YouTubeModule["YouTube Class<br/>src/youtube.py"]
        OutreachModule["Outreach Class<br/>src/outreach.py"]
        MainOrchestrator["main.py<br/>Central Controller"]
    end
    
    Subtitles --> YouTubeModule
    LongForm --> YouTubeModule
    ColdCall --> OutreachModule
    Flipping --> MainOrchestrator
    
    YouTubeModule --> MainOrchestrator
    OutreachModule --> MainOrchestrator
```

Sources: [docs/Roadmap.md:5-11]()

## Feature Integration Architecture

The planned features integrate with existing system components through well-defined extension points. Each feature category leverages the current modular architecture while extending capabilities within specific automation domains.

**Feature Integration Map**
```mermaid
graph TB
    subgraph "ContentGenerationEnhancements"
        SubtitleGen["Subtitle Generation<br/>Whisper/AssemblyAI"]
        LongFormParser["Long-form Content Parser<br/>LLM Scripting"]
    end
    
    subgraph "CommunicationExpansion"
        VoiceCall["Voice Call Automation<br/>TTS + Outreach"]
        CallScripts["Dynamic Script Generation<br/>LLM Provider"]
    end
    
    subgraph "NewRevenueStreams"
        ProductFlip["Product Flipping<br/>Selenium Automation"]
        MarketAnalysis["Market Analysis<br/>Price Scrapers"]
    end
    
    subgraph "ExistingCoreComponents"
        TTSModule["KittenTTS / EdgeTTS<br/>src/youtube.py"]
        LLMProvider["LLM Dispatcher<br/>src/llm_provider.py"]
        OutreachClass["Outreach Class<br/>src/outreach.py"]
        ConfigManager["Config Management<br/>src/config.py"]
        BrowserAuto["Selenium Driver<br/>src/constants.py"]
    end
    
    SubtitleGen --> TTSModule
    LongFormParser --> LLMProvider
    
    VoiceCall --> TTSModule
    CallScripts --> LLMProvider
    VoiceCall --> OutreachClass
    
    ProductFlip --> BrowserAuto
    MarketAnalysis --> LLMProvider
    ProductFlip --> ConfigManager
```

Sources: [src/youtube.py:1-20](), [src/outreach.py:1-15](), [src/config.py:1-20](), [src/llm_provider.py:1-10]()

### Content Generation Extensions

**Subtitle Generation for YouTube Shorts**
The subtitle feature will extend the existing `YouTube` class pipeline [src/youtube.py:21-45](). While the current system generates audio and video, the roadmap includes automated captioning using either `faster-whisper` or `assemblyai` to generate `.srt` files, which are then burned into the video using `moviepy`.

**Long-form Content Conversion**
This feature will add content summarization capabilities to the `YouTube` module. The system will parse long-form content (via URL or local file) and use the `llm_provider` [src/llm_provider.py:1-35]() to generate shortened scripts suitable for the current vertical video generation workflow.

### Business Communication Expansion

**Automated Cold Calling**
Cold calling automation extends the `Outreach` class [src/outreach.py:18-35]() with voice communication capabilities. The feature will integrate with the existing `TTS` synthesis and leverage the current business data scraping functionality (Go-based Google Maps scraper) for lead generation [src/outreach.py:65-85]().

### New Monetization Channels

**Item Flipping Automation**
The item flipping feature represents a new automation module. It will utilize the existing browser automation framework (Selenium) and XPaths defined in `src/constants.py` [src/constants.py:50-54]() to monitor prices on marketplaces and execute buy/sell orders based on logic configured in `config.json`.

Sources: [docs/Roadmap.md:7-10](), [src/youtube.py:231-250](), [src/outreach.py:126-140]()

## Development Process and Workflow

The MoneyPrinter V2 project follows a structured development process for implementing new features, ensuring code quality and system stability through defined contribution workflows.

**Development Workflow**
```mermaid
flowchart TD
    subgraph "FeatureRequestProcess"
        IssueCreate["Create GitHub Issue<br/>Label: enhancement"]
        FeatureSpec["Feature Specification<br/>Technical Requirements"]
    end
    
    subgraph "DevelopmentCycle"
        BranchCreate["Create Feature Branch<br/>Target: main"]
        Implementation["Feature Implementation<br/>Code Development"]
        PRCreate["Create Pull Request<br/>Label: WIP if needed"]
    end
    
    subgraph "IntegrationProcess"
        CodeReview["Code Review<br/>Maintainer Approval"]
        MergeMain["Merge to Main Branch<br/>Feature Integration"]
    end
    
    IssueCreate --> FeatureSpec
    FeatureSpec --> BranchCreate
    
    BranchCreate --> Implementation
    Implementation --> PRCreate
    
    PRCreate --> CodeReview
    CodeReview --> MergeMain
```

### Contribution Requirements

New features must follow the established architecture patterns and integrate with existing system components. The development process requires:

1.  **Issue Creation**: All features begin with a GitHub issue labeled `enhancement` [docs/Roadmap.md:14-14]().
2.  **Branch Management**: Feature development occurs in dedicated branches, with all PRs targeting the `main` branch.
3.  **PR Standards**: PRs must have clear titles/descriptions and contain only one feature or fix per request.
4.  **Process Adherence**: Developers should refer to `docs/Roadmap.md` for the latest feature priorities [docs/Roadmap.md:1-18]().

### Technical Integration Standards

New features must maintain compatibility with the existing system architecture:

*   **Configuration Integration**: New features must use the `src/config.py` system for parameter management [src/config.py:1-50]().
*   **Caching Compliance**: State persistence must follow the established JSON-based caching patterns in `src/cache.py` [src/cache.py:1-30]().
*   **Module Architecture**: Features should integrate with the existing class-based module structure (e.g., `YouTube`, `Twitter`, `AFM`, `Outreach`).
*   **Browser Automation**: Web-based features must use the established Selenium framework and XPaths defined in `src/constants.py` [src/constants.py:1-54]().

Sources: [docs/Roadmap.md:12-18](), [src/config.py:1-10](), [src/cache.py:1-10]()

## Technical Architecture Evolution

Future development will focus on enhancing the existing modular architecture while maintaining backward compatibility and system stability. The roadmap emphasizes horizontal expansion of capabilities rather than fundamental architectural changes.

### Infrastructure Improvements

The development roadmap includes several infrastructure enhancements to support new features:

*   **Enhanced Error Handling**: Improved exception management across all automation modules to handle Selenium timeouts and API failures.
*   **Performance Optimization**: Refining the `rem_temp_files` logic in `src/utils.py` [src/utils.py:45-55]() to ensure cleaner workspace management after heavy video processing.
*   **Status Tracking**: Utilizing `src/status.py` [src/status.py:1-15]() for more granular logging during multi-stage automation tasks like the Go-based scraper execution.

### Integration Point Extensions

Each planned feature leverages existing integration points while extending system capabilities:

*   **AI Service Layer**: Enhanced `src/llm_provider.py` [src/llm_provider.py:1-40]() to support more diverse prompts for cold calling scripts and item descriptions.
*   **Content Pipeline**: Enhanced `moviepy` assembly in `src/youtube.py` [src/youtube.py:400-450]() to support dynamic overlays and subtitle rendering.

The roadmap ensures that new features integrate seamlessly with the existing `src/main.py` orchestration system [src/main.py:1-100]() and maintain compatibility with the current configuration and caching mechanisms.

Sources: [src/main.py:1-50](), [src/status.py:1-15](), [src/utils.py:1-30]()

---

# Page: License and Legal

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [assets/banner.txt](assets/banner.txt)
- [src/art.py](src/art.py)

</details>



This document covers the software licensing terms, legal notices, and compliance requirements for MoneyPrinter V2. It provides essential information for users, developers, and organizations deploying or modifying the platform.

For information about contributing code and community guidelines, see [5.1 Contributing Guidelines](). For development planning and feature roadmap details, see [5.2 Development Roadmap]().

## License Overview

MoneyPrinter V2 is distributed under the **GNU Affero General Public License version 3** (AGPL-3.0), a strong copyleft license designed specifically for network server software. The license ensures that all users of the software, including those accessing it over a network, have access to the source code.

### License Identification

The project's license is formally declared in the root `LICENSE` file and includes the following copyright notice:

| Property | Value |
|----------|-------|
| **License** | GNU Affero General Public License v3.0 |
| **Copyright Holder** | Free Software Foundation, Inc. |
| **License Version** | Version 3, 19 November 2007 |
| **License File** | [LICENSE:1-661]() |

### Core License Principles

The AGPL-3.0 guarantees four fundamental freedoms for "The Program" [LICENSE:68-69](), which refers to the MoneyPrinter V2 codebase.

**"Natural Language Space" to "Code Entity Space": License Application**

```mermaid
graph TD
    subgraph "AGPL-3.0_Core_Principles"
        ["Freedom to Use<br/>Run program for any purpose"]
        ["Freedom to Study<br/>Access and examine source code"]
        ["Freedom to Modify<br/>Change software functionality"]
        ["Freedom to Redistribute<br/>Share copies and modifications"]
    end
    
    subgraph "AGPL_Network_Provision"
        ["Network Server Use<br/>Running modified versions"]
        ["Source Code Access<br/>Provide source to network users"]
        ["Network Copyleft<br/>AGPL Section 13 requirement"]
    end
    
    subgraph "MoneyPrinter_V2_Code_Entities"
        MainApp["src/main.py<br/>Central orchestrator"]
        ArtSys["src/art.py<br/>Visual Branding"]
        BannerFile["assets/banner.txt<br/>ASCII Art Asset"]
    end
    
    ["Freedom to Use<br/>Run program for any purpose"] --> MainApp
    ["Freedom to Study<br/>Access and examine source code"] --> MainApp
    ["Freedom to Modify<br/>Change software functionality"] --> MainApp
    ["Freedom to Redistribute<br/>Share copies and modifications"] --> ArtSys
    
    ["Network Server Use<br/>Running modified versions"] --> ["Network Copyleft<br/>AGPL Section 13 requirement"]
    ["Source Code Access<br/>Provide source to network users"] --> ["Network Copyleft<br/>AGPL Section 13 requirement"]
    ["Network Copyleft<br/>AGPL Section 13 requirement"] --> MainApp
```

**AGPL-3.0 License Structure and MoneyPrinter V2 Application**

Sources: [LICENSE:10-25](), [LICENSE:63-99]()

## Key Legal Requirements

### Copyleft Obligations

The AGPL-3.0 imposes specific obligations on users and distributors to ensure the software remains free.

#### Source Code Availability
Any distribution of "covered works" [LICENSE:77-78](), modified or unmodified, must include access to the "Corresponding Source" [LICENSE:122-133](). This includes all source code needed to generate, install, and run the object code.

#### Network Server Provision
Unlike the standard GPL, the AGPL requires that users interacting with the software through a computer network must be given the opportunity to receive the source code of that version [LICENSE:44-48]().

```mermaid
flowchart TD
    subgraph "Distribution_Scenarios"
        ["Direct Distribution<br/>Providing software copies"]
        ["Network Server<br/>Remote access to software"]
        ["WebService<br/>Online automation platform"]
    end
    
    subgraph "AGPL_Requirements"
        ["Include Source Code<br/>With distribution"]
        ["Source Code Offer<br/>Network users Section 13"]
        ["License Terms<br/>Applied to entire work"]
    end
    
    subgraph "MoneyPrinter_V2_Usage"
        ["Local Automation<br/>src/main.py execution"]
        ["Hosted Service<br/>Remote automation platform"]
        ["Modified Version<br/>Custom automation features"]
    end
    
    ["Direct Distribution<br/>Providing software copies"] --> ["Include Source Code<br/>With distribution"]
    ["Network Server<br/>Remote access to software"] --> ["Source Code Offer<br/>Network users Section 13"]
    ["WebService<br/>Online automation platform"] --> ["Source Code Offer<br/>Network users Section 13"]
    
    ["Local Automation<br/>src/main.py execution"] --> ["Direct Distribution<br/>Providing software copies"]
    ["Hosted Service<br/>Remote automation platform"] --> ["Network Server<br/>Remote access to software"]
    ["Modified Version<br/>Custom automation features"] --> ["WebService<br/>Online automation platform"]
    
    ["Include Source Code<br/>With distribution"] --> ["License Terms<br/>Applied to entire work"]
    ["Source Code Offer<br/>Network users Section 13"] --> ["License Terms<br/>Applied to entire work"]
```

**AGPL-3.0 Distribution Requirements for Different Usage Scenarios**

Sources: [LICENSE:42-48](), [LICENSE:122-138]()

### Copyright and Attribution

The license includes specific attribution requirements preserved in the codebase.

#### Visual Attribution
The project includes ASCII art branding that is displayed upon execution. This is implemented in `src/art.py` via the `print_banner()` function [src/art.py:4-10]() and pulls from the `assets/banner.txt` file [assets/banner.txt:1-9]().

**"Natural Language Space" to "Code Entity Space": Attribution Flow**

```mermaid
graph LR
    subgraph "Attribution_Components"
        BannerFile["assets/banner.txt<br/>ASCII art logo"]
        ArtModule["src/art.py<br/>print_banner() function"]
    end
    
    subgraph "Display_Integration"
        MainPy["src/main.py<br/>Application entry point"]
        Termcolor["termcolor.colored<br/>Green text formatting"]
    end
    
    BannerFile -- "Read by open()" --> ArtModule
    Termcolor -- "Styles via colored()" --> ArtModule
    ArtModule -- "Imported/Called by" --> MainPy
```

**Attribution and Branding System Architecture**

Sources: [src/art.py:11-12](), [assets/banner.txt:1-9]()

## Practical Implications for Developers

### Modification Requirements

When modifying MoneyPrinter V2, developers must comply with the general terms of the AGPL-3.0:

1.  **Prominent Notices**: Modified files should carry notices stating changes were made.
2.  **License Application**: The work as a whole must remain under AGPL-3.0 [LICENSE:10-18]().
3.  **Preserve Notices**: All copyright and attribution notices from the source must be preserved [LICENSE:27-30]().

### Termination
Failure to comply with the license terms results in the automatic termination of your rights under the license [LICENSE:27-30]().

Sources: [LICENSE:1-30]()

## Warranty and Liability Disclaimers

The AGPL-3.0 includes explicit warranty and liability disclaimers that apply to MoneyPrinter V2.

### No Warranty Provision
The software is provided "AS IS" without warranty of any kind, either expressed or implied, including, but not limited to, the implied warranties of merchantability and fitness for a particular purpose [LICENSE:91-98]().

### Limitation of Liability
The license generally limits the liability of authors and copyright holders for damages arising out of the use or inability to use the program [LICENSE:14-25]().

Sources: [LICENSE:8-25](), [LICENSE:91-98]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [README.md](README.md)
- [docs/AffiliateMarketing.md](docs/AffiliateMarketing.md)
- [docs/PostBridge.md](docs/PostBridge.md)
- [docs/repo/PostBridgeBanner.png](docs/repo/PostBridgeBanner.png)
- [src/classes/Outreach.py](src/classes/Outreach.py)
- [src/classes/PostBridge.py](src/classes/PostBridge.py)
- [src/classes/Tts.py](src/classes/Tts.py)
- [src/classes/YouTube.py](src/classes/YouTube.py)
- [src/config.py](src/config.py)
- [src/constants.py](src/constants.py)
- [src/main.py](src/main.py)
- [src/post_bridge_integration.py](src/post_bridge_integration.py)
- [src/utils.py](src/utils.py)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used within the MoneyPrinterV2 (MPV2) ecosystem. It serves as a technical reference for onboarding engineers to understand the relationship between high-level automation concepts and their specific implementations in the code.

## Core System Terms

### .mp (Hidden Directory)
The local persistence layer for the application. It stores JSON-based caches for accounts and history, as well as temporary media assets (audio, images, video) generated during the creation process [src/config.py:17-21]().
*   **Implementation**: Managed by `assert_folder_structure` in `src/config.py` [src/config.py:10-21]().
*   **Data Flow**: Functions in `src/cache.py` use this directory to store account metadata and session history. Temporary files like `audio.wav` are also staged here [src/classes/Tts.py:15-18](). The `rem_temp_files` function cleans this directory of non-JSON files between runs [src/utils.py:48-62]().

### Firefox Profile (`fp_profile_path`)
A specific directory containing user data (cookies, session storage) for the Firefox browser. MPV2 uses these profiles to bypass manual login screens for YouTube and Twitter by reusing existing authenticated sessions [src/classes/YouTube.py:64-93](), [src/main.py:82-93]().

### CRON Job (Scheduler)
Within the context of MPV2, this refers to automated tasks scheduled using the `schedule` library. Users can configure tasks to run at specific frequencies (e.g., "Once a day", "Twice a day") via the main menu [src/constants.py:23-42]().
*   **Entry Point**: Orchestrated within the main menu loop in `src/main.py` [src/main.py:1-20]() and implemented in `src/cron.py`.

---

## Automation Domain Concepts

### AFM (Affiliate Marketing)
A module designed to automate product promotion. It scrapes Amazon product pages using identifiers like `AMAZON_PRODUCT_TITLE_ID` and `AMAZON_FEATURE_BULLETS_ID` to extract metadata and uses an LLM to generate a sales pitch shared via Twitter [src/classes/AFM.py:17-18](), [src/constants.py:52-54]().

### Outreach
The process of identifying local businesses via Google Maps and contacting them via automated emails. It involves a multi-step pipeline: downloading a Go-based scraper [src/classes/Outreach.py:63-83](), compiling it [src/classes/Outreach.py:85-115](), extracting emails from business websites via regex [src/classes/Outreach.py:180-186](), and SMTP delivery via `yagmail` [src/classes/Outreach.py:9-9]().

### Niche
A user-defined category or topic (e.g., "Fitness", "AI News") that guides the LLM in generating relevant content for a specific account [src/classes/YouTube.py:74-75](). It is stored in the account configuration [src/main.py:83-93]().

---

## Technical Component Mapping

### Natural Language to Code Entity: Content Generation
This diagram bridges the gap between the conceptual "Video Creation" process and the specific classes/functions responsible for each stage.

**Video Generation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Topic Selection"]
        B["Script Writing"]
        C["Visual Generation"]
        D["Voice Synthesis"]
        E["Cross-Posting"]
    end

    subgraph "Code Entity Space"
        A --> |"calls"| A1["YouTube.generate_topic()"]
        B --> |"calls"| B1["YouTube.generate_script()"]
        C --> |"calls"| C1["YouTube.generate_images()"]
        D --> |"instantiates"| D1["class TTS"]
        E --> |"triggers"| E1["post_bridge_integration.maybe_crosspost_youtube_short()"]
    end

    A1 --> |"uses"| L1["llm_provider.generate_text"]
    B1 --> |"uses"| L1
    C1 --> |"requests"| N1["config.get_nanobanana2_api_key"]
    D1 --> |"config"| T1["config.get_tts_voice"]
    E1 --> |"interacts"| P1["class PostBridge"]
```
**Sources**: [src/classes/YouTube.py:134-198](), [src/classes/Tts.py:10-18](), [src/config.py:115-135](), [src/main.py:169-173](), [src/post_bridge_integration.py:126-144]()

### Natural Language to Code Entity: Outreach System
This diagram maps the "Business Outreach" workflow to the underlying system calls and external tool integrations.

**Outreach Workflow Mapping**
```mermaid
graph LR
    subgraph "System Logic"
        direction TB
        Start["Start Outreach"] --> Unzip["Unzip Scraper"]
        Build["Compile Go Code"] --> Run["Execute Scraper"]
        Run --> Extract["Regex Email Extraction"]
        Extract --> Send["SMTP Delivery"]
    end

    subgraph "Code Entities"
        direction TB
        E1["Outreach.start()"]
        E2["Outreach.unzip_file()"]
        E3["Outreach.build_scraper()"]
        E4["Outreach.run_scraper_with_args_for_30_seconds()"]
        E5["Outreach.set_email_for_website()"]
        E6["yagmail.SMTP.send()"]
    end

    E1 --> E2
    E1 --> E3
    E1 --> E4
    E4 --> E5
    E5 --> E6
```
**Sources**: [src/classes/Outreach.py:19-206](), [src/config.py:176-185]()

---

## Technical Terms Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Nano Banana 2** | The internal identifier for the Gemini-based image generation engine used for video visuals. | [src/config.py:102-135]() |
| **KittenTTS** | The default Text-to-Speech engine used for generating video narration from scripts. | [src/classes/Tts.py:3-18]() |
| **Headless** | A browser execution mode where no GUI is rendered, used for background automation. | [src/config.py:62-70](), [src/classes/YouTube.py:83-84]() |
| **Ollama** | A local LLM runner used as the primary text generation provider for scripts and posts. | [src/config.py:72-90](), [src/classes/YouTube.py:122-132]() |
| **AssemblyAI** | An external API used for transcribing audio into subtitles for YouTube Shorts. | [src/classes/YouTube.py:7-7]() |
| **MoviePy** | The core library used for video editing, concatenation, and final rendering. | [src/classes/YouTube.py:18-32](), [src/config.py:146-155]() |
| **yagmail** | A GMail/SMTP client used for sending outreach emails to discovered businesses. | [src/classes/Outreach.py:9-9](), [src/config.py:32-40]() |
| **Post Bridge** | A publishing API used for cross-posting YouTube Shorts to TikTok and Instagram. | [src/post_bridge_integration.py:14-33](), [src/classes/PostBridge.py:1-20]() |
| **GeckoDriverManager** | Utility to automatically manage the Firefox driver (geckodriver) installation. | [src/classes/YouTube.py:28-28](), [src/classes/YouTube.py:95-95]() |

**Sources**: [src/config.py:1-226](), [src/classes/YouTube.py:1-201](), [src/classes/Outreach.py:1-206](), [src/main.py:1-174](), [src/post_bridge_integration.py:1-207]()