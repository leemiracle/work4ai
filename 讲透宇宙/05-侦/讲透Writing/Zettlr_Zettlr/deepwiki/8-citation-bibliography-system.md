<!-- source: DeepWiki mcp.deepwiki.com · repo Zettlr/Zettlr · page 8 Citation & Bibliography System · fetched 2026-11-12 -->

# Citation & Bibliography System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/app/service-providers/appearance/index.ts
- source/app/service-providers/citeproc/index.ts
- source/app/service-providers/citeproc/util/database-loader.ts
- source/app/service-providers/citeproc/util/extract-bibtex-attachments.ts
- source/app/service-providers/dictionary/index.ts
- source/app/service-providers/links/index.ts
- source/app/service-providers/menu/index.ts
- source/app/service-providers/tags/index.ts
- static/csl-locales/locales-af-ZA.xml
- static/csl-locales/locales-ca-AD.xml
- static/csl-locales/locales-en-GB.xml
- static/csl-locales/locales-en-US.xml
- static/csl-locales/locales-et-EE.xml
- static/csl-locales/locales-eu.xml
- static/csl-locales/locales-it-IT.xml
- static/csl-locales/locales-lv-LV.xml
- static/csl-locales/locales-nb-NO.xml
- static/csl-locales/locales-nl-NL.xml
- static/csl-locales/locales-nn-NO.xml
- static/csl-locales/locales-pl-PL.xml
- static/csl-locales/locales-pt-PT.xml
- static/csl-styles/chicago-author-date.csl

</details>



The Citation and Bibliography system in Zettlr provides a robust interface between academic reference managers (like Zotero or JabRef) and the Markdown editing environment. It is primarily built around the `citeproc-js` library, allowing users to render citations and bibliographies in real-time within the editor and during document export.

The system supports multiple database formats, including **CSL-JSON**, **CSL-YAML**, **BibTeX**, and **BibLaTeX**. It also features deep integration with Zotero's **BetterBibTeX** plugin via JSON-RPC for live library updates.

### System Overview Diagram

This diagram illustrates the flow of citation data from external databases through the Main process services into the Renderer (Editor) and the final Export pipeline.

**Citation Data Flow**

```mermaid
graph TD
    subgraph "External Storage"
        DB_FILE["Reference Database (.bib, .json, .yaml)"]
        BBT["BetterBibTeX (Zotero)"]
     graph end

    subgraph "Main Process (Code Entity Space)"
        CP_PROVIDER["CiteprocProvider"]
        DB_LOADER["loadDatabase (database-loader.ts)"]
        WATCHER["FSWatcher (chokidar)"]
        
        CP_PROVIDER --> DB_LOADER
        WATCHER -->|triggers reload| CP_PROVIDER
        BBT -->|JSON-RPC| CP_PROVIDER
    end

    subgraph "Renderer Process (Natural Language Space)"
        EDITOR["Markdown Editor (CodeMirror 6)"]
        CITE_WIDGET["Citation Widget"]
        AUTOCOMPLETE["Citation Autocomplete"]
        
        EDITOR -->|IPC: get-citation| CP_PROVIDER
        CP_PROVIDER -->|Formatted HTML| CITE_WIDGET
        CP_PROVIDER -->|Item List| AUTOCOMPLETE
    end

    subgraph "Export Pipeline"
        PANDOC["Pandoc Exporter"]
        CSL_STYLES["CSL Styles (.csl)"]
        CSL_LOCALES["CSL Locales (.xml)"]
        
        PANDOC --> CSL_STYLES
        PANDOC --> CSL_LOCALES
    end
```

**Sources:** [source/app/service-providers/citeproc/index.ts:10-140](), [source/app/service-providers/citeproc/util/database-loader.ts:31-55]()

---

## Citeproc Service & Database Loading

The `CiteprocProvider` is the central service responsible for managing citation databases. It maintains a `Map` of `DatabaseRecord` objects, which contain the parsed CSL data and any associated file attachments.

### Key Responsibilities
- **Database Parsing**: The `loadDatabase` utility identifies file extensions and routes them to specific parsers (e.g., `loadJSON`, `loadBibLaTeX`). [source/app/service-providers/citeproc/util/database-loader.ts:31-55]()
- **File Watching**: Uses `chokidar` to monitor database files for changes. When a file is updated (e.g., a user adds a reference in Zotero), the provider reloads the database and broadcasts a `citeproc-database-updated` message via IPC. [source/app/service-providers/citeproc/index.ts:121-161]()
- **IPC API**: Provides a synchronous and asynchronous API for the renderer to fetch formatted citations, bibliographies, and raw items for autocomplete. [source/app/service-providers/citeproc/index.ts:41-46]()

For details on the loading logic and BetterBibTeX integration, see [Citeproc Service & Database Loading](#8.1).

**Sources:** [source/app/service-providers/citeproc/index.ts:54-107](), [source/app/service-providers/citeproc/util/database-loader.ts:1-23]()

---

## CSL Styles & Locales

Zettlr bundles a wide variety of Citation Style Language (CSL) styles and locale files to ensure accurate formatting across different academic disciplines and languages.

### Components
- **CSL Styles**: XML files (like `chicago-author-date.csl`) that define how citations and bibliographies should be structured. [static/csl-styles/chicago-author-date.csl:1-35]()
- **CSL Locales**: XML files (e.g., `locales-en-US.xml`, `locales-de-DE.xml`) that provide language-specific terms like "editor", "volume", or date formats. [static/csl-locales/locales-en-US.xml:1-41]()

These assets are used both for the internal `citeproc-js` engine (to show previews in the editor) and passed to Pandoc during the export process to generate the final bibliography.

For details on managing styles and locales, see [CSL Styles & Locales](#8.2).

**Sources:** [static/csl-styles/chicago-author-date.csl:1-10](), [static/csl-locales/locales-en-GB.xml:1-24]()

---

## Citation Lifecycle: Editor to Export

The following table describes the transition of a citation through different states in the application.

| Stage | Process | Entity/Action |
| :--- | :--- | :--- |
| **Input** | Editor | User types `@citekey` or uses the autocomplete trigger. |
| **Preview** | Renderer | `CitationWidget` requests formatted HTML from `CiteprocProvider` via IPC. |
| **Storage** | FSAL | The citation remains as plain text `@citekey` in the `.md` file. |
| **Export** | Main | Pandoc is invoked with `--citeproc`, the selected `.csl` style, and the bibliography file path. |

**Sources:** [source/app/service-providers/citeproc/index.ts:183-189](), [source/app/service-providers/citeproc/index.ts:450-470]()

### Code Entity Association

This diagram maps high-level citation concepts to the specific classes and functions in the codebase.

```mermaid
classDiagram
    class CiteprocProvider {
        -Map databases
        -CSL.Engine engine
        +getCitation()
        +getBibliography()
        +loadDatabase()
    }
    class DatabaseLoader {
        <<utility>>
        +loadJSON()
        +loadBibLaTeX()
        +loadBibTeX()
    }
    class DatabaseRecord {
        <<interface>>
        +string path
        +string type
        +Record cslData
    }
    class IPC_API {
        <<communication>>
        citeproc-provider:get-items
        citeproc-provider:get-citation
    }

    CiteprocProvider ..> DatabaseLoader : uses
    DatabaseLoader ..> DatabaseRecord : produces
    CiteprocProvider -- IPC_API : listens to
```

**Sources:** [source/app/service-providers/citeproc/index.ts:32-46](), [source/app/service-providers/citeproc/util/database-loader.ts:25-30]()

---

