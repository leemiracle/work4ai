<!-- source: DeepWiki mcp.deepwiki.com · repo FujiwaraChoki/MoneyPrinterV2 · page 1 Overview · fetched 2026-11-17 -->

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

