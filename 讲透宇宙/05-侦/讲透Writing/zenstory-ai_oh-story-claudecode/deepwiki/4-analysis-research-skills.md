<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/oh-story-claudecode · page 4 Analysis & Research Skills · fetched 2026-11-12 -->

# Analysis & Research Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/story-cover/SKILL.md
- skills/story-long-analyze/SKILL.md
- skills/story-long-analyze/references/material-decomposition.md
- skills/story-long-analyze/references/output-templates.md
- skills/story-long-scan/SKILL.md
- skills/story-long-scan/references/scan-output-format.md
- skills/story-setup/references/codex/agents/chapter-extractor.toml
- skills/story-setup/references/opencode/agents/chapter-extractor.md
- skills/story-setup/references/templates/agents/chapter-extractor.md
- skills/story-short-analyze/SKILL.md
- skills/story-short-scan/SKILL.md

</details>



The Analysis & Research module provides the intelligence layer for the `oh-story-claudecode` system. It enables the deconstruction of existing successful works into reusable structural components, scans competitive markets for emerging trends, and facilitates the ingestion of external text into the system's canonical project structure.

## Overview of Capabilities

The system divides research into three primary domains:
1.  **Deconstruction**: Breaking down long-form novels and short stories into granular plot points, emotional arcs, and style profiles.
2.  **Market Intelligence**: Scanning major platforms (Qidian, Fanqie, Jinjiang, etc.) to identify what is currently "trending."
3.  **Reverse Engineering**: Importing existing prose to reconstruct its underlying outline and character states.

### Analysis Pipeline Architecture

The following diagram bridges the Natural Language intent to the specialized Code Entities that execute the analysis pipeline.

**Analysis Workflow & Code Entity Mapping**

```mermaid
graph TD
    User["User Intent: /story-long-analyze"] --> Router["Skill Router: skills/story-long-analyze/SKILL.md"]
    Router --> P0["Stage 0: Boundary Indexing"]
    P0 --> P1["Stage 1: Golden Three Chapters"]
    P1 --> Stop["Pause: Quick Preview Report"]
    Stop --> P2["Stage 2: Parallel Extraction"]
    
    subgraph "Parallel Execution Space"
        P2 --> Agent1["chapter-extractor"]
        P2 --> Agent2["chapter-extractor"]
        P2 --> AgentN["chapter-extractor"]
    end
    
    Agent1 --> Agg["Stage 3: Aggregation Logic"]
    Agg --> Report["Final Analysis Report"]
    
    subgraph "Code Entities"
        Agent1 -.-> CE_Agent["skills/story-setup/references/templates/agents/chapter-extractor.md"]
        Agg -.-> CE_Method["skills/story-long-analyze/references/material-decomposition.md"]
    end
```
Sources: [skills/story-long-analyze/SKILL.md:4-106](), [skills/story-long-analyze/references/material-decomposition.md:5-76]()

---

## 4.1 Long-Form Novel Analysis (`/story-long-analyze`)

The long-form analysis skill is a 7-stage pipeline designed to deconstruct web novels exceeding 20,000 words. It utilizes a parallelized extraction model where a specialized `chapter-extractor` agent processes individual chapters simultaneously to maintain high detail density (150-200 words per plot point).

*   **7-Stage Pipeline**: Covers boundary indexing, "Golden Three Chapters" deep-dive, parallel extraction, aggregation, relationship mapping, summary reporting, and style profiling [skills/story-long-analyze/SKILL.md:115-123]().
*   **Objective Plain Sketching**: Enforces a "white-label" description standard for plot points, removing AI adjectives to focus on raw cause-and-effect [skills/story-long-analyze/references/material-decomposition.md:41-52]().
*   **The 拆文库 (Deconstruction Library)**: All outputs are stored in a structured directory under `拆文库/{BookName}/` to serve as reference material for future writing tasks [skills/story-long-analyze/SKILL.md:69-104]().

For details, see [Long-Form Novel Analysis (/story-long-analyze)](#4.1).

Sources: [skills/story-long-analyze/SKILL.md:4-106](), [skills/story-long-analyze/references/material-decomposition.md:25-35]()

---

## 4.2 Short-Form Story Analysis (`/story-short-analyze`)

Designed for stories under 20,000 words (Zhihu, Fanqie Short Stories), this pipeline focuses on high-impact elements like emotional reversals and "hook" efficiency.

*   **5-Stage Pipeline**: Analyzes structure, emotional curves, reversal mechanisms, character profiling, and market assessment [skills/story-short-analyze/SKILL.md:134-147]().
*   **State Management**: Uses `_meta.json` to track analysis progress, enabling lightweight resume/crash recovery during long processing tasks [skills/story-short-analyze/SKILL.md:72-84]().
*   **Guardrail Validation**: Automatically checks analysis reports for "AI-style" filler words before finalizing the output [skills/story-short-analyze/SKILL.md:172-186]().

For details, see [Short-Form Story Analysis (/story-short-analyze)](#4.2).

Sources: [skills/story-short-analyze/SKILL.md:4-132]()

---

## 4.3 Market Scanning (`/story-long-scan` & `/story-short-scan`)

The market intelligence suite provides tools to scrape and analyze platform rankings to identify emerging genre trends.

*   **Platform Scrapers**: Dedicated scripts for Qidian (`qidian-rank-scraper.js`), Fanqie (`fanqie-rank-scraper.js`), and Jinjiang (`jjwxc-rank-scraper.js`) [skills/story-long-scan/SKILL.md:67-120]().
*   **Data Quality**: Implements strict validation for scraped data, including title decoding for anti-bot fonts and description truncation [skills/story-long-scan/SKILL.md:126-160]().
*   **Topic Decision Workflow**: Converts raw scan data into actionable "Topic Decision" documents that guide the writing process [skills/story-long-scan/SKILL.md:282-285]().

**Scraper Implementation Mapping**

| Platform | Scraper Script | Technology |
| :--- | :--- | :--- |
| **Qidian** | `scripts/qidian-rank-scraper.js` | Mobile SSR / pageContext [skills/story-long-scan/references/scan-output-format.md:9-12]() |
| **Fanqie** | `scripts/fanqie-rank-scraper.js` | CDP / Detail Page Decoding [skills/story-long-scan/references/scan-output-format.md:90-92]() |
| **Jinjiang** | `scripts/jjwxc-rank-scraper.js` | GB18030 Buffer Decoding [skills/story-long-scan/references/scan-output-format.md:175-180]() |

For details, see [Market Scanning (/story-long-scan & /story-short-scan)](#4.3).

Sources: [skills/story-long-scan/SKILL.md:46-65](), [skills/story-short-scan/SKILL.md:54-76]()

---

## 4.4 Novel Import & Reverse Engineering (`/story-import`)

The import skill serves as the bridge for existing intellectual property. It ingests raw text and routes it through the analysis pipelines to populate the standard `oh-story` project structure.

*   **Project Initialization**: Automatically creates the `设定/`, `大纲/`, and `追踪/` directories based on the analyzed text [skills/story-long-analyze/SKILL.md:69-104]().
*   **Character State Reconstruction**: Extracts character relationships and current status from the text to initialize the `追踪/角色状态/` files.
*   **Routing**: Automatically detects if the imported text should follow the long-form or short-form analysis pipeline based on word count [skills/story-short-analyze/SKILL.md:31-41]().

For details, see [Novel Import & Reverse Engineering (/story-import)](#4.4).

Sources: [skills/story-short-analyze/SKILL.md:31-41](), [skills/story-long-analyze/SKILL.md:45-57]()

---

