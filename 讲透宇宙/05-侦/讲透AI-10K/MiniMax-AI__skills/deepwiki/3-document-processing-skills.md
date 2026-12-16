<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/skills · page 3 Document Processing Skills · fetched 2026-11-19 -->

# Document Processing Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [skills/minimax-pdf/README.md](skills/minimax-pdf/README.md)
- [skills/minimax-pdf/SKILL.md](skills/minimax-pdf/SKILL.md)
- [skills/minimax-xlsx/SKILL.md](skills/minimax-xlsx/SKILL.md)

</details>



The Document Processing Skills suite provides a comprehensive set of tools for programmatic creation, manipulation, and validation of professional-grade documents. These skills cover the four primary office formats: PDF, Excel (XLSX), Word (DOCX), and PowerPoint (PPTX). 

Each skill is designed to handle complex formatting requirements while maintaining high fidelity, often employing "zero-format-loss" workflows or token-based design systems to ensure production-quality output.

### Architectural Overview

While each format requires specific underlying technologies (e.g., OpenXML SDK for Word, PptxGenJS for PowerPoint, or Python-based XML manipulation for Excel), they share a common operational philosophy:

1.  **Creation**: Generating structured documents from scratch using predefined templates or code-driven layouts.
2.  **Transformation**: Editing existing documents (filling forms, inserting rows, or updating styles) without destroying original metadata.
3.  **Validation**: Ensuring documents meet technical standards (XSD validation) or design constraints (Style Audits).

#### Document Skill-to-Code Mapping
This diagram maps the high-level document skills to their primary technical entry points and implementation directories.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User wants to process a document"]
    end

    subgraph "Code Entity Space"
        UserIntent --> PDF["minimax-pdf"]
        UserIntent --> XLSX["minimax-xlsx"]
        UserIntent --> DOCX["minimax-docx"]
        UserIntent --> PPTX["pptx-generator"]

        PDF --> PDF_Logic["skills/minimax-pdf/scripts/"]
        XLSX --> XLSX_Logic["skills/minimax-xlsx/scripts/"]
        DOCX --> DOCX_Logic["skills/minimax-docx/MiniMaxAIDocx.Cli/"]
        PPTX --> PPTX_Logic["skills/pptx-generator/compile.js"]
    end
```
Sources: [README.md:21-24](), [README_zh.md:21-24]()

---

## PDF Generation Skill (minimax-pdf)

The `minimax-pdf` skill utilizes a token-based design system to generate print-ready documents. It operates in three primary modes: `CREATE` (from scratch with 15 cover styles), `FILL` (populating existing PDF form fields), and `REFORMAT` (applying new design tokens to existing content).

The pipeline relies on a sequence of Python and JavaScript scripts to handle different document components, such as `cover.py` for visual identity and `render_body.py` for content flow. Design tokens flow from `palette.py` to every renderer to ensure visual consistency.

For details, see [PDF Generation Skill (minimax-pdf)](#3.1).

Sources: [skills/minimax-pdf/SKILL.md:29-35](), [skills/minimax-pdf/README.md:114-131]()

---

## Excel Skill (minimax-xlsx)

The `minimax-xlsx` skill is optimized for data integrity and professional financial formatting. It employs a unique "unpack-edit-pack" workflow that manipulates the underlying OOXML (Open XML) structure directly. This allows for "zero-format-loss" editing, ensuring that macros, pivot tables, and complex styles remain intact even after the AI modifies the data.

The skill includes a suite of utility scripts for tasks such as `xlsx_insert_row.py`, `xlsx_add_column.py`, and `formula_check.py`. It enforces strict task routing between `READ`, `CREATE`, `EDIT`, `FIX`, and `VALIDATE`.

For details, see [Excel Skill (minimax-xlsx)](#3.2).

Sources: [skills/minimax-xlsx/SKILL.md:17-25](), [skills/minimax-xlsx/SKILL.md:41-47]()

---

## Word Document Skill (minimax-docx)

The `minimax-docx` skill leverages the .NET OpenXML SDK to handle professional document creation and editing. It is structured around three specific pipelines:
*   **Pipeline A**: Creating documents from scratch.
*   **Pipeline B**: Editing content within existing documents.
*   **Pipeline C**: Applying template formatting to raw content.

A critical feature of this skill is the **XSD Validation Gate**, which ensures that any generated XML adheres strictly to the WordprocessingML schema before the file is finalized.

For details, see [Word Document Skill (minimax-docx)](#3.3).

Sources: [README.md:24](), [README_zh.md:24]()

---

## PowerPoint Skill (pptx-generator)

The `pptx-generator` skill uses a modular architecture where each slide type (Cover, TOC, Content, Section Divider, Summary) is defined in its own JavaScript file. It utilizes `PptxGenJS` for generation and a specialized XML editing workflow for modifying existing presentations.

The skill features a "Theme Object Contract" that enforces visual consistency across all slides by controlling color palettes and typography through a centralized `compile.js` aggregator.

For details, see [PowerPoint Skill (pptx-generator)](#3.4).

Sources: [README.md:22](), [README_zh.md:22]()

---

### Core Pipeline Patterns

The following diagram illustrates the shared architectural pattern used across these skills to bridge the gap between user requests and the final file output.

```mermaid
graph LR
    subgraph "Request Processing"
        Intent["User Intent"] --> Router["Task Router"]
    end

    subgraph "Execution Pipeline"
        Router --> ModeA["CREATE (Template/Code)"]
        Router --> ModeB["EDIT (Unpack/XML Edit)"]
        Router --> ModeC["VALIDATE (XSD/Audit)"]
    end

    subgraph "Output Generation"
        ModeA --> Pack["Pack/Merge"]
        ModeB --> Pack
        Pack --> FinalDoc["Final .pdf / .xlsx / .docx / .pptx"]
    end
```
Sources: [skills/minimax-pdf/SKILL.md:29-35](), [skills/minimax-xlsx/SKILL.md:17-25]()

---

