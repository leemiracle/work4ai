<!-- source: DeepWiki mcp.deepwiki.com · repo KKKKhazix/khazix-skills · page 3 hv-analysis: Horizontal-Vertical Research Skill · fetched 2026-11-19 -->

# hv-analysis: Horizontal-Vertical Research Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hv-analysis/SKILL.md](hv-analysis/SKILL.md)

</details>



The `hv-analysis` skill implements a dual-axis research methodology designed by Digital Life Khazix. It combines diachronic (vertical/historical) and synchronic (horizontal/competitive) analysis to produce deep, narrative-driven research reports. The skill automates the transition from raw information gathering via sub-agents to a polished, professional PDF output.

## System Overview

The `hv-analysis` skill is triggered by phrases indicating a need for deep investigation, such as "深度研究" (deep research), "横纵分析" (horizontal-vertical analysis), or "帮我摸清楚" (help me figure this out) [`hv-analysis/SKILL.md:6-7`](). It is specifically designed for products, companies, concepts, or public figures, rather than simple dictionary definitions [`hv-analysis/SKILL.md:8-30`]().

### Research Architecture: Natural Language to Code Execution

The following diagram illustrates how a natural language research request is orchestrated through the system's sub-agent logic and specialized tools.

**Research Orchestration Flow**
```mermaid
graph TD
    User["User Request ('Research Hermes Agent')"] --> Trigger["SKILL.md Trigger Logic"]
    Trigger --> SubAgents["Sub-Agent Orchestration"]
    
    subgraph "Information Gathering Space"
        SubAgents --> SA1["Sub-Agent 1: Vertical Data"]
        SubAgents --> SA2["Sub-Agent 2: Horizontal Data"]
        SubAgents --> SA3["Sub-Agent 3: Context/Community"]
        
        SA1 & SA2 & SA3 --> WebSearch["WebSearch Tool"]
        SA1 & SA2 & SA3 --> WebFetch["WebFetch Tool"]
        SA1 & SA2 & SA3 --> ArXiv["ArXiv API (export.arxiv.org)"]
    end

    subgraph "Analysis & Synthesis"
        SA1 --> Vertical["Vertical Analysis (Diachronic)"]
        SA2 --> Horizontal["Horizontal Analysis (Synchronic)"]
        Vertical & Horizontal --> Synthesis["Cross-Sectional Synthesis"]
    end

    Synthesis --> PDFPipeline["md_to_pdf.py Pipeline"]
    PDFPipeline --> FinalPDF["Final Research Report (PDF)"]
```
**Sources:** [`hv-analysis/SKILL.md:40-61`](), [`hv-analysis/scripts/md_to_pdf.py:1-20`]()

---

## Core Methodology

The skill follows a four-stage research pipeline defined in the `SKILL.md` manifest:

1.  **Information Gathering**: Utilizes parallel sub-agents to maximize breadth. It prioritizes primary sources (official blogs, GitHub releases, SEC filings) over secondary ones [`hv-analysis/SKILL.md:40-74`]().
2.  **Vertical Analysis (Diachronic)**: A longitudinal study (6,000–15,000 words) tracing the subject's lifecycle, from origin and "path-dependency" decisions to current phase divisions [`hv-analysis/SKILL.md:86-104`]().
3.  **Horizontal Analysis (Synchronic)**: A cross-sectional comparison (3,000–10,000 words) against competitors, analyzing ecological niches and user sentiment [`hv-analysis/SKILL.md:108-136`]().
4.  **Cross-Sectional Synthesis**: The "Intersection Insight" where historical decisions are linked to current competitive advantages, culminating in three future scenarios (Optimistic, Dangerous, Most Likely) [`hv-analysis/SKILL.md:140-154`]().

For a deep dive into the research phases and the JSON schema governing this structure, see **[hv-analysis Methodology & Schema](#3.1)**.

---

## PDF Report Pipeline

A distinguishing feature of this skill is the automated conversion of Markdown research into a high-quality PDF. This is handled by a dedicated Python script using the WeasyPrint engine.

### Markdown to PDF Transformation

The transformation bridges the gap between raw text content and a styled document using a predefined CSS template.

**Document Processing Pipeline**
```mermaid
graph LR
    MD["Markdown Content (*.md)"] --> Metadata["Metadata Extraction (Title/Author)"]
    Metadata --> HTML["Intermediate HTML (jinja2/markdown)"]
    
    subgraph "Styling Engine"
        CSS["CSS_TEMPLATE (A4, Fonts, Colors)"] --> HTML
    end
    
    HTML --> WeasyPrint["WeasyPrint Renderer"]
    WeasyPrint --> PDF["Output Research Report (*.pdf)"]
```
**Sources:** [`hv-analysis/scripts/md_to_pdf.py:112-255`](), [`hv-analysis/SKILL.md:205-231`]()

### Key Pipeline Components:
*   **`md_to_pdf.py`**: The CLI tool that accepts a Markdown file and produces a PDF [`hv-analysis/scripts/md_to_pdf.py:348-360`]().
*   **`CSS_TEMPLATE`**: Defines the visual identity, including deep blue headers (`#1a5276`), zebra-striped tables, and CJK font fallbacks for Chinese character support [`hv-analysis/scripts/md_to_pdf.py:112-255`]().
*   **Layout Specifications**: Standardized A4 margins, automatic cover page generation, and header/footer logic for professional pagination [`hv-analysis/SKILL.md:219-232`]().

For technical details on the conversion script and styling options, see **[hv-analysis PDF Report Pipeline](#3.2)**.

---

## Child Pages

| Page | Description |
| :--- | :--- |
| **[hv-analysis Methodology & Schema](#3.1)** | Detailed breakdown of the four research stages, ArXiv integration, and the `schema.json` document structure. |
| **[hv-analysis PDF Report Pipeline](#3.2)** | Technical documentation for `md_to_pdf.py`, including environment setup, CSS styling rules, and CLI usage. |

**Sources:** [`hv-analysis/SKILL.md:1-18`](), [`hv-analysis/scripts/md_to_pdf.py:1-20`]()

---

