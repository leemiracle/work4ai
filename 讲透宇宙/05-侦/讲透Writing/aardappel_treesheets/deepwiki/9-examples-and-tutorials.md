<!-- source: DeepWiki mcp.deepwiki.com · repo aardappel/treesheets · page 9 Examples and Tutorials · fetched 2026-11-12 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TS/docs/tutorial-pt_BR.html
- TS/examples/personel_file.cts
- TS/examples/todo_calendar.cts
- TS/examples/tutorial-pt_BR.cts
- TS/examples/tutorial.cts
- TS/translations/pt_BR/ts.mo
- TS/translations/pt_BR/ts.po
- TS/translations/readme_translations.txt
- TS/translations/ts.pot

</details>



This document provides a high-level overview of the example files, interactive tutorials, and demonstration content included with TreeSheets. These materials serve as both learning aids for new users and functional templates for common data organization tasks.

For detailed information on specific areas, see the following child pages:
- [Tutorial Content](#9.1) — Explains the interactive tutorial system, localized `.cts` files, and how they are integrated into the application's help system.
- [Example Files](#9.2) — Documents the variety of provided examples, including project management templates, calendars, and community-contributed documents.

---

## Overview

TreeSheets includes a comprehensive set of example files designed to showcase the versatility of the hierarchical grid model. These files are located in the `TS/examples/` directory and are used by the application to provide immediate value to users upon installation. The system distinguishes between **Interactive Tutorials**, which teach application mechanics, and **Example Templates**, which demonstrate real-world use cases like scheduling, budgeting, and data analysis. These files utilize the `TSFF` (TreeSheets File Format) binary header followed by zlib-compressed data [TS/examples/tutorial.cts:1]().

**Sources:** [TS/examples/tutorial.cts:1](), [TS/examples/personel_file.cts:1](), [TS/examples/todo_calendar.cts:1](), [TS/examples/tutorial-pt_BR.cts:1]()

---

## System Architecture for Examples

The following diagram illustrates how the TreeSheets application maps internal system names to the physical example files and the core code entities responsible for loading them.

### Example Loading Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User selects 'Interactive tutorial'"]
        ExampleFile["Example File (.cts)"]
    end

    subgraph "Code Entity Space"
        TSApp["TSApp Class"]
        SystemLoad["System::LoadDB()"]
        DocInit["Document::InitWith()"]
        GridLoad["Grid::LoadWhich()"]
        CellTree["Cell/Grid Tree"]
    end

    subgraph "FileSystem Space"
        TutorialFile["TS/examples/tutorial.cts"]
        PersonnelFile["TS/examples/personel_file.cts"]
        CalendarFile["TS/examples/todo_calendar.cts"]
        BR_Tutorial["TS/examples/tutorial-pt_BR.cts"]
    end

    UserAction --> TSApp
    TSApp --> SystemLoad
    SystemLoad --> TutorialFile
    SystemLoad --> PersonnelFile
    SystemLoad --> CalendarFile
    SystemLoad --> BR_Tutorial
    
    TutorialFile --> GridLoad
    PersonnelFile --> GridLoad
    CalendarFile --> GridLoad
    BR_Tutorial --> GridLoad
    
    GridLoad --> CellTree
    CellTree --> DocInit
    DocInit --> Document["Active Document Tab"]
```

**Sources:** [TS/examples/tutorial.cts:1-14](), [TS/examples/todo_calendar.cts:1-10](), [TS/examples/personel_file.cts:1-16](), [TS/examples/tutorial-pt_BR.cts:1-10]()

---

## Included Content Categories

The examples and tutorials are categorized based on their complexity and intended use. This organization allows users to progress from basic navigation to advanced data manipulation.

### Content Taxonomy

| Category | Description | Key Files |
|:---|:---|:---|
| **Core Tutorials** | Interactive guides for learning navigation, formatting, and grid manipulation. | `tutorial.cts`, `tutorial-pt_BR.cts` |
| **Business/Data** | Templates for personnel management and reference material. | `personel_file.cts` |
| **Planning** | Tools for time management and task organization. | `todo_calendar.cts` |
| **Reference** | Documentation on the translation system and available strings. | `ts.pot`, `readme_translations.txt` |

**Sources:** [TS/examples/personel_file.cts:1](), [TS/examples/todo_calendar.cts:1](), [TS/examples/tutorial.cts:1](), [TS/translations/ts.pot:1](), [TS/translations/readme_translations.txt:1]()

---

## Localization and Internationalization

TreeSheets supports localized tutorials to assist non-English speaking users. The application logic detects the system locale and attempts to load a corresponding tutorial file. The repository includes specific localized versions for Brazilian Portuguese (`tutorial-pt_BR.cts`) [TS/examples/tutorial-pt_BR.cts:1](), among others. These files contain localized instructions while maintaining the same hierarchical grid structure and embedded image assets as the original English version [TS/examples/tutorial.cts:1-14](). 

Translation work for the UI itself is managed via Gettext `.po` and `.mo` files located in the `TS/translations/` directory [TS/translations/pt_BR/ts.po:1-20](). The `ts.pot` file serves as the main template for extracting strings from source code [TS/translations/ts.pot:1-31](), while `readme_translations.txt` documents the workflow using `xgettext`, `msginit`, and `msgfmt` [TS/translations/readme_translations.txt:3-14]().

### Locale-to-Entity Mapping

```mermaid
graph LR
    subgraph "User Locale"
        LocaleBR["Portuguese (pt_BR)"]
        LocaleEN["English (en)"]
    end

    subgraph "Code Entity: System::LoadDB"
        FileMatch{"File Matcher"}
    end

    subgraph "Codebase Entities (Files)"
        BR_File["TS/examples/tutorial-pt_BR.cts"]
        EN_File["TS/examples/tutorial.cts"]
        PO_File["TS/translations/pt_BR/ts.po"]
    end

    LocaleBR --> FileMatch
    LocaleEN --> FileMatch

    FileMatch --> BR_File
    FileMatch --> EN_File
    LocaleBR -.-> PO_File
```

For more details on how these files are structured and how the interactive tutorial system functions, see [Tutorial Content](#9.1).

**Sources:** [TS/examples/tutorial.cts:1](), [TS/examples/tutorial-pt_BR.cts:1](), [TS/translations/pt_BR/ts.po:1-20](), [TS/translations/readme_translations.txt:1-25](), [TS/translations/ts.pot:1-31]()

---

## Example Usage and Templates

Beyond tutorials, the `examples/` directory contains functional templates. These files demonstrate the use of hierarchical grids for organizing complex information and often include embedded images (PNG data) within the `TSFF` binary structure [TS/examples/personel_file.cts:1]().

- **Personnel Management**: Uses nested grids to organize staff data, contact info, and roles. It serves as a demonstration of TreeSheets as a lightweight database [TS/examples/personel_file.cts:1-16]().
- **Todo Calendars**: Shows how TreeSheets can be used as a flexible alternative to traditional scheduling software, utilizing specific grid layouts for daily and weekly time management [TS/examples/todo_calendar.cts:1-20]().
- **HTML Documentation**: Localized HTML files (e.g., `tutorial-pt_BR.html`) provide an alternative web-based introduction to the tool's features, covering basic concepts like subgrids and selection [TS/docs/tutorial-pt_BR.html:1-92]().

For a full list of available templates and their features, see [Example Files](#9.2).

**Sources:** [TS/examples/personel_file.cts:1-16](), [TS/examples/todo_calendar.cts:1-20](), [TS/docs/tutorial-pt_BR.html:45-92]()

---

