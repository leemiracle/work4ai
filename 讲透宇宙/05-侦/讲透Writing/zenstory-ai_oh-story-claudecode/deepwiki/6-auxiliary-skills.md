<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/oh-story-claudecode · page 6 Auxiliary Skills · fetched 2026-11-12 -->

# Auxiliary Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/browser-cdp/SKILL.md
- skills/story-cover/SKILL.md
- skills/story-long-scan/SKILL.md
- skills/story-long-scan/references/scan-output-format.md
- skills/story-short-analyze/SKILL.md
- skills/story-short-scan/SKILL.md

</details>



Auxiliary Skills provide the supporting infrastructure for the `oh-story-claudecode` ecosystem. While the core writing and analysis skills handle narrative logic, these utility skills manage external interactions: generating visual assets (book covers) and automating browser-based data collection via the Chrome DevTools Protocol (CDP).

## 1. Book Cover Generation (`/story-cover`)

The `story-cover` skill automates the creation of professional-grade web novel covers. It uses a multi-layered prompt engineering approach to ensure that generated images include correctly rendered Chinese titles and author names, adhering to platform-specific constraints like the "safe area" to prevent text clipping.

### Core Capabilities
*   **Genre Inference**: Automatically detects the story genre from the title or summary to select appropriate visual styles and typography [skills/story-cover/SKILL.md:52-59]().
*   **Multi-Layer Prompting**: Constructs complex prompts consisting of a **Text Layer** (font design), **Style Layer** (platform aesthetics), and **Content Layer** (character and background descriptions) [skills/story-cover/SKILL.md:60-118]().
*   **Platform Adaptation**: Specifically handles requirements for platforms like Fanqie (3:4 ratio) versus standard 2:3 ratios, using post-processing to ensure exact pixel dimensions (e.g., 600x800) [skills/story-cover/SKILL.md:43-50]().
*   **Dual Generation Path**: Prioritizes Codex built-in `image_gen` tools but provides a `curl`-based fallback to OpenAI-compatible APIs using `GPT_IMAGE_API_KEY` [skills/story-cover/SKILL.md:15-31]().

### Visual Design to Code Mapping
The following diagram illustrates how natural language genre definitions are translated into specific prompt instructions and file outputs.

**Cover Generation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["/story-cover 'My Immortal Cultivation'"]
        Genre["Genre: Xianxia/玄幻"]
    end

    subgraph "Code Entity Space"
        Scraper["Genre Inference Rules [SKILL.md:52]"]
        PromptBuilder["Prompt Construction [SKILL.md:127-136]"]
        TextLayer["Text Layer: 'bold golden brush calligraphy'"]
        ImageGen["Codex image_gen / scripts/story-cover.sh"]
        PostProc["magick/sips Center-Crop"]
    end

    UserIntent --> Scraper
    Scraper --> Genre
    Genre --> PromptBuilder
    PromptBuilder --> TextLayer
    TextLayer --> ImageGen
    ImageGen --> PostProc
    PostProc --> Output["covers/BOOK_NAME/封面_v1.png"]
```
**Sources:** [skills/story-cover/SKILL.md:43-152]()

For deep technical details on safe area constraints and text layer design, see **[Book Cover Generation (/story-cover)](#6.1)**.

---

## 2. Browser CDP Control (`/browser-cdp`)

The `browser-cdp` skill provides a standardized way for other skills (primarily market scanners) to interact with authenticated web sessions. It allows the system to bypass simple bot detection and reuse existing login states by controlling a debug instance of Google Chrome.

### Key Components
*   **`setup-cdp-chrome.js`**: A specialized utility to launch Chrome in debug mode. It includes a safety mechanism that detects running Chrome instances and requires explicit user consent before terminating them to avoid data loss [skills/browser-cdp/SKILL.md:20-55]().
*   **`cdp-utils.js`**: A shared library providing high-level abstractions for common tasks like `evalJSON` (executing JS and returning objects), `scrollLoad` (handling infinite scroll), and `safeStr` (cleaning extracted text) [skills/story-long-scan/SKILL.md:203]().
*   **`agent-browser` Integration**: Utilizes the `agent-browser` CLI to execute commands against the remote debugging port (default 9222) [skills/browser-cdp/SKILL.md:71-113]().

### Scraping Workflow
The browser control system acts as the "hands" for market analysis tools, navigating complex SPAs (Single Page Applications) to extract ranking data.

**CDP Integration Flow**
```mermaid
graph LR
    subgraph "Scanner Logic"
        ScanSkill["story-long-scan / story-short-scan"]
        ScraperScript["qidian-rank-scraper.js / fanqie-rank-scraper.js"]
    end

    subgraph "CDP Infrastructure"
        SetupJS["setup-cdp-chrome.js"]
        AgentBrowser["agent-browser --cdp 9222"]
        Chrome["Chrome (Debug Mode)"]
    end

    ScanSkill --> ScraperScript
    ScraperScript --> SetupJS
    SetupJS --> Chrome
    ScraperScript --> AgentBrowser
    AgentBrowser -- "eval / snapshot" --> Chrome
    Chrome -- "HTML/JSON Data" --> ScraperScript
```
**Sources:** [skills/browser-cdp/SKILL.md:20-55](), [skills/story-long-scan/SKILL.md:56-64]()

### Data Collection Targets
| Platform | Scraper Script | Strategy |
| :--- | :--- | :--- |
| **Qidian** | `qidian-rank-scraper.js` | Mobile SSR (Primary), CDP (Fallback) [skills/story-long-scan/SKILL.md:67]() |
| **Fanqie** | `fanqie-rank-scraper.js` | CDP-based Detail Page Decoding (Anti-font-obfuscation) [skills/story-long-scan/SKILL.md:91]() |
| **Jjwxc** | `jjwxc-rank-scraper.js` | Multi-step fetch with GB18030 decoding [skills/story-long-scan/SKILL.md:110]() |
| **Heiyan** | `heiyan-booklist-scraper.js` | Bearer Token extraction via CDP [skills/story-short-scan/SKILL.md:205]() |

For details on anti-bot-detection and authenticated session reuse, see **[Browser CDP Control (/browser-cdp)](#6.2)**.

---
**Sources:**
* [skills/story-cover/SKILL.md:1-160]()
* [skills/browser-cdp/SKILL.md:1-175]()
* [skills/story-long-scan/SKILL.md:54-126]()
* [skills/story-short-scan/SKILL.md:44-86]()
* [skills/story-long-scan/references/scan-output-format.md:1-207]()

---

