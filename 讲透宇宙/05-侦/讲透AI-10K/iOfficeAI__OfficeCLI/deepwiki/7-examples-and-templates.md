<!-- source: DeepWiki mcp.deepwiki.com · repo iOfficeAI/OfficeCLI · page 7 Examples and Templates · fetched 2026-11-19 -->

# Examples and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/word/revisions.docx](examples/word/revisions.docx)
- [examples/word/revisions.md](examples/word/revisions.md)
- [examples/word/revisions.sh](examples/word/revisions.sh)

</details>



## Purpose and Scope

This page provides a high-level overview of the OfficeCLI examples and templates repository (`examples/`), which spans 381 files across Word (`word/`), Excel (`excel/`), and PowerPoint (`ppt/`) formats [examples/README.md:1-13](). It bridges user intent and automated document generation by offering parallel CLI (`.sh`) and SDK (`.py`) scripts alongside generated artifacts (`.docx`, `.xlsx`, `.pptx`) and a comprehensive gallery of presentation style templates. 

For deep technical dives, refer to the child pages:
- **[Examples Gallery](#7.1)** — Detailed walkthrough of the four-file example sets (`.md`, `.sh`, `.py`, artifact) and format-specific features (formulas, charts, pivot tables, animations, and tracked revisions).
- **[Style Templates and Palettes](#7.2)** — Organization of the `ppt/templates/styles/` library, design philosophies, build scripts, and palette categories [examples/README.md:63]().

---

## The Examples Gallery Overview

The `examples/` directory houses complete, executable demonstrations of OfficeCLI capabilities [examples/README.md:1-3](). Every example adheres to a standardized four-file structure ensuring parity between command-line usage and Python SDK automation [examples/README.md:66-75]():

| File Extension | Role |
|---|---|
| `.<ext>` | Generated output document (`.docx`, `.xlsx`, or `.pptx`) [examples/README.md:73]() |
| `.md` | Markdown walkthrough detailing techniques and commands [examples/README.md:70]() |
| `.sh` | CLI build script invoking the `officecli` binary directly [examples/README.md:71]() |
| `.py` | SDK build script invoking the `officecli` Python SDK (`import officecli`) [examples/README.md:72]() |

For a comprehensive breakdown of Word, Excel, and PowerPoint examples—including advanced features like revision tracking (`revisions.sh`), sparklines, and morph transitions—see [Examples Gallery](#7.1).

Sources: [examples/README.md:1-75](), [examples/word/revisions.sh:1-41]()

---

## PowerPoint Style Templates Library

The `ppt/templates/styles/` directory contains professional design templates organized by visual palettes (Dark, Light, Warm, Vivid, BW, and Mixed) [examples/README.md:63](). Each template folder contains:
- `template.pptx` — The master presentation file with predefined layouts and theme settings.
- `style.md` — Design philosophy, font pairings, and use-case documentation.
- `build.sh` — Standalone shell script demonstrating programmatic deck generation.

For detailed template breakdowns, quick-reference indexes, and palette categories, see [Style Templates and Palettes](#7.2).

Sources: [examples/README.md:63]()

---

## Natural Language Space to Code Entity Space

AI agents and automated pipelines translate high-level design or document requests into precise OfficeCLI command sequences or SDK calls. The following diagrams bridge natural language intent to internal codebase entities.

### Diagram 1: Presentation Generation and Template Pipeline

```mermaid
graph TD
    User["User: 'Create a dark tech pitch deck'"] --> AINL["AI Agent / officecli-pptx SKILL.md"]
    AINL --> TemplateSelection["Select Template from ppt/templates/styles/"]
    TemplateSelection --> TemplatePath["template.pptx"]
    
    subgraph "Code Entity Space"
        TemplatePath --> PptHandlerQuery["PowerPointHandler.Query.cs"]
        PptHandlerQuery --> DocumentNodeTree["DocumentNode Tree"]
        DocumentNodeTree --> PathSelector["/slide[1]/shape[@name='Title']"]
    end

    PathSelector --> SetCmd["OfficeCLI set --path ..."]
    SetCmd --> PptHandlerSet["PowerPointHandler.Set.cs"]
```

Sources: [examples/README.md:63](), [skills/officecli-pptx/SKILL.md:18-28]()

### Diagram 2: Script Execution and Batch Processing Engine

```mermaid
graph LR
    subgraph "Scripting Space"
        ShellScript["build.sh / revisions.sh"]
        PythonScript["revisions.py"]
        BatchPipe["batch <<EOF JSON-RPC"]
    end

    subgraph "OfficeCLI Core"
        CLI["Program.cs"]
        BatchExecutor["BatchExecutor.cs"]
        McpServer["McpServer.cs"]
    end

    subgraph "Format Handlers"
        PptHandler["PowerPointHandler.cs"]
        ExcelHandler["ExcelHandler.cs"]
        WordHandler["WordHandler.cs"]
    end

    ShellScript --> CLI
    PythonScript --> CLI
    BatchPipe --> McpServer
    CLI --> BatchExecutor
    McpServer --> BatchExecutor
    BatchExecutor --> PptHandler
    BatchExecutor --> ExcelHandler
    BatchExecutor --> WordHandler
```

Sources: [examples/README.md:66-75](), [examples/word/revisions.sh:39-52]()

---

## Child Pages

- **[Examples Gallery](#7.1)** — Detailed analysis of Word, Excel, and PowerPoint examples, including code patterns for `revisions.sh` and charts.
- **[Style Templates and Palettes](#7.2)** — Complete index of PowerPoint templates, palette structures, and AI design guidelines.

Sources: [examples/README.md:1-126]()

---

