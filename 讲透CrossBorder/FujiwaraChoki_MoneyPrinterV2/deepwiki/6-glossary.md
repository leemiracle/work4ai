<!-- source: DeepWiki mcp.deepwiki.com · repo FujiwaraChoki/MoneyPrinterV2 · page 6 Glossary · fetched 2026-11-17 -->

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