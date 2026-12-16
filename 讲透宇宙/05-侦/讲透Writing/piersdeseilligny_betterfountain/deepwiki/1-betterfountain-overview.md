<!-- source: DeepWiki mcp.deepwiki.com · repo piersdeseilligny/betterfountain · page 1 BetterFountain Overview · fetched 2026-11-12 -->

# BetterFountain Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- CHANGELOG.md
- README.md
- package.json
- syntaxes/fountain.tmLanguage.json

</details>



## Purpose and Scope

This document provides a high-level overview of the BetterFountain VS Code extension, including its purpose, key features, architectural components, and integration with VS Code. It serves as an entry point for understanding the codebase structure and major subsystems.

For detailed information about specific subsystems, see:
- Extension Architecture: [Extension Architecture](#2)
- Document Processing: [Fountain Document Processing](#3)
- PDF Export: [PDF Export System](#4)
- Preview Systems: [Preview Systems](#5)
- Statistics: [Statistics System](#6)
- UI Components: [UI Providers](#7)
- Language Features: [Language Features](#8)
- Configuration: [Configuration System](#9)

**Sources:** [README.md:1-110](), [package.json:1-521]()

---

## What is BetterFountain

BetterFountain is a Visual Studio Code extension that enables screenwriting using the Fountain markup format. Unlike traditional screenwriting software, BetterFountain focuses on removing friction between the writer and the text by leveraging VS Code's text editing capabilities while providing screenplay-specific features.

The extension transforms VS Code into a complete screenwriting environment with syntax highlighting, autocomplete, live preview, PDF export, and advanced statistics - all while maintaining the simplicity of plain text editing.

**Key Capabilities:**
- Fountain syntax highlighting and language support
- Industry-standard PDF generation
- Real-time HTML preview with scroll synchronization
- PDF preview with page-accurate rendering
- Screenplay statistics and analytics
- Hierarchical outline navigation
- Character and location tracking
- Scene numbering and management

**Sources:** [README.md:1-53](), [package.json:2-8]()

---

## Extension Metadata and Activation

### Basic Extension Information

| Property | Value |
|----------|-------|
| **Name** | betterfountain |
| **Display Name** | Better Fountain |
| **Publisher** | piersdeseilligny |
| **Version** | 1.14.0 |
| **Main Entry Point** | `./out/extension` |
| **Supported Platforms** | Desktop & Web (Browser field) |
| **VS Code Engine** | ^1.62.0 |
| **Language ID** | fountain |
| **File Extensions** | `.fountain`, `.spmd` |

**Sources:** [package.json:2-51]()

### Activation Events

The extension activates under the following conditions:

```mermaid
graph TB
    VSCode["VS Code"]
    
    subgraph "Activation Triggers"
        OnLanguage["onLanguage:fountain"]
        OnCommand1["onCommand:fountain.livepreview"]
        OnCommand2["onCommand:fountain.pdfpreview"]
        OnCommand3["onCommand:fountain.exportpdf"]
        OnCommand4["onCommand:fountain.exporthtml"]
        OnView["onView:fountain-cheatsheet"]
        OnWebview["onWebviewPanel:fountainPreview"]
    end
    
    Extension["extension.ts activate()"]
    
    VSCode --> OnLanguage
    VSCode --> OnCommand1
    VSCode --> OnCommand2
    VSCode --> OnCommand3
    VSCode --> OnCommand4
    VSCode --> OnView
    VSCode --> OnWebview
    
    OnLanguage --> Extension
    OnCommand1 --> Extension
    OnCommand2 --> Extension
    OnCommand3 --> Extension
    OnCommand4 --> Extension
    OnView --> Extension
    OnWebview --> Extension
```

**Activation Scenarios:**
1. Opening a `.fountain` file
2. Executing any Fountain command
3. Opening the Fountain activity bar panel
4. Restoring a fountain preview webview from previous session

**Sources:** [package.json:39-49]()

---

## High-Level Architecture

### Component Organization

```mermaid
graph TB
    subgraph "Extension Host Process"
        Extension["extension.ts<br/>Main Entry Point"]
        Config["configloader.ts<br/>Settings Management"]
        Parser["afterwriting-parser.ts<br/>Fountain Parser"]
        Utils["utils.ts<br/>Helper Functions"]
    end
    
    subgraph "Document Processing"
        ParsedDocs["parsedDocuments Map<br/>URI → ParseOutput Cache"]
        Stats["statistics.ts<br/>Analytics Engine"]
    end
    
    subgraph "Rendering Pipeline"
        PDF["pdf/pdfmaker.ts<br/>PDF Generator"]
        LivePreview["Live Preview<br/>HTML Webview"]
        PDFPreview["PDF Preview<br/>PDF.js Viewer"]
    end
    
    subgraph "VS Code Integration"
        TreeProviders["Tree View Providers<br/>outline/characters/locations"]
        LanguageFeatures["Language Providers<br/>completion/folding/symbols"]
        Commands["Command Handlers<br/>17 commands"]
    end
    
    subgraph "Webview Panels"
        StatsWebview["stats.js<br/>Statistics Panel"]
        Cheatsheet["Cheatsheet Panel"]
    end
    
    Extension --> Config
    Extension --> Parser
    Extension --> Commands
    Parser --> ParsedDocs
    ParsedDocs --> Stats
    ParsedDocs --> PDF
    ParsedDocs --> LivePreview
    ParsedDocs --> PDFPreview
    ParsedDocs --> TreeProviders
    ParsedDocs --> LanguageFeatures
    Stats --> StatsWebview
    Config -.-> PDF
    Config -.-> LivePreview
    Config -.-> TreeProviders
```

The extension follows a **centralized data flow architecture** where:
1. The `extension.ts` entry point orchestrates all components
2. `afterwriting-parser.ts` transforms Fountain text into structured tokens
3. `parsedDocuments` Map serves as the single source of truth
4. Multiple consumers read from `parsedDocuments` for their specific purposes
5. Configuration system influences behavior across all components

**Sources:** Diagram 1 from architecture overview, [package.json:50-51]()

---

## Core Components Mapping

### Extension Entry Point to Code Entities

```mermaid
graph LR
    subgraph "Entry Point"
        Activate["activate(context)"]
        Deactivate["deactivate()"]
    end
    
    subgraph "Core Systems"
        ParseDoc["parseDocument(doc)"]
        GetParsed["getFountainConfig(doc)"]
        ConfigLoad["loadConfig()"]
        PdfMake["pdfmaker.ts exports"]
    end
    
    subgraph "Registration Functions"
        RegCommands["registerCommand() × 17"]
        RegProviders["registerTreeDataProvider()"]
        RegFeatures["registerCompletionProvider()"]
        RegEvents["onDidChangeTextDocument()"]
    end
    
    subgraph "State Management"
        ParsedDocMap["parsedDocuments: Map<uri, parseoutput>"]
        ActiveDoc["activeParsedDocument"]
        UIPersist["uiPersistence"]
    end
    
    Activate --> ParseDoc
    Activate --> GetParsed
    Activate --> ConfigLoad
    Activate --> RegCommands
    Activate --> RegProviders
    Activate --> RegFeatures
    Activate --> RegEvents
    
    ParseDoc --> ParsedDocMap
    ParsedDocMap --> ActiveDoc
    GetParsed --> ConfigLoad
```

### Primary File-to-Responsibility Mapping

| File | Primary Classes/Functions | Responsibility |
|------|--------------------------|----------------|
| `extension.ts` | `activate()`, `parseDocument()`, command handlers | Extension orchestration, lifecycle management |
| `afterwriting-parser.ts` | `parse()`, `Fountain` class | Fountain syntax parsing, tokenization |
| `configloader.ts` | `getFountainConfig()`, `FountainConfig` | Configuration loading and aggregation |
| `statistics.ts` | `get_stats_data()`, `WordStats`, `CharacterStats` | Screenplay metrics calculation |
| `pdf/pdfmaker.ts` | `exportpdf()`, `FountainPDFMaker` class | PDF generation pipeline |
| `utils.ts` | Scene numbering functions, duration calculations | Utility functions for document operations |

**Sources:** [package.json:50-51](), architecture diagrams

---

## VS Code Extension Points

### Contribution Points Registration

```mermaid
graph TB
    subgraph "Activity Bar"
        Container["viewsContainers.activitybar<br/>fountain-view"]
        Container --> OutlineView["fountain-outline"]
        Container --> CharView["fountain-characters"]
        Container --> LocView["fountain-locations"]
        Container --> CmdView["fountain-commands"]
        Container --> CheatView["fountain-cheatsheet<br/>(webview)"]
    end
    
    subgraph "Language Support"
        Language["languages: fountain<br/>.fountain, .spmd"]
        Grammar["grammars<br/>fountain.tmLanguage.json"]
        Config["language-configuration.json"]
    end
    
    subgraph "Commands"
        Export["Export Commands<br/>exportpdf, exporthtml"]
        Preview["Preview Commands<br/>livepreview, pdfpreview"]
        Scene["Scene Commands<br/>numberScenes, shiftScenes"]
        Stats["statistics, debugtokens"]
    end
    
    subgraph "Configuration"
        GeneralCfg["fountain.general.*<br/>7 settings"]
        PDFCfg["fountain.pdf.*<br/>26 settings"]
    end
```

The extension registers with VS Code through these contribution points:

**View Containers:** Custom activity bar panel with 5 views
**Languages:** Fountain language definition with `.fountain` and `.spmd` extensions  
**Grammars:** TextMate grammar for syntax highlighting
**Commands:** 17 commands for export, preview, scene management, and debugging
**Configuration:** 33 settings split between general (7) and PDF (26) categories
**Keybindings:** 6 keyboard shortcuts for common operations

**Sources:** [package.json:52-468]()

---

## Command System Overview

### Command Categories and Handlers

| Category | Commands | Key Bindings |
|----------|----------|--------------|
| **Preview** | `livepreview`, `livepreviewstatic`, `pdfpreview` | Ctrl+Shift+V (live), Ctrl+Shift+V+P (pdf) |
| **Export** | `exportpdf`, `exporthtml`, `exportpdfdebug`, `exportpdfcustom`, `exportpdfchanges` | Ctrl+Shift+B (pdf), F5 (debug) |
| **Scene Management** | `overwriteSceneNumbers`, `updateSceneNumbers`, `shiftScenesUp`, `shiftScenesDown` | Alt+Up/Down (shift) |
| **Outline Control** | `outline.visibleitems`, `outline.reveal` | None |
| **Utilities** | `jumpto`, `statistics`, `debugtokens` | None |

**Total Commands:** 17  
**Palette Visible:** 16 (jumpto is internal-only)

**Sources:** [package.json:322-446]()

---

## Configuration System Structure

### Configuration Properties Distribution

The extension supports 33 configuration properties organized into two main categories:

**General Settings (7 properties):**
- Auto-refresh behaviors (statistics, PDF preview, scene numbering)
- Preview synchronization and theming
- Editor helpers (parenthetical newline helper)

**PDF Export Settings (26 properties):**
- Typography (bold headers/characters, font selection)
- Page layout (numbers, headers, footers, watermarks)
- Content filtering (print sections, synopsis, notes, actions, dialogue)
- Scene management (numbering, continuations, page breaks)
- Dual dialogue and text customization

### Configuration Data Flow

```mermaid
graph LR
    subgraph "Configuration Sources"
        WS["Workspace settings.json<br/>fountain.general.*<br/>fountain.pdf.*"]
        Title["Title Page Metadata<br/>Font:, watermark:"]
        Global["GlobalState<br/>UI persistence"]
    end
    
    subgraph "Config Loading"
        Loader["getFountainConfig(doc)"]
        FConfig["FountainConfig object<br/>36 properties"]
    end
    
    subgraph "Consumers"
        Parser["Parser<br/>print filters"]
        PDF["PDF Generator<br/>layout settings"]
        Preview["Live Preview<br/>theme/texture"]
        UI["UI Providers<br/>visibility"]
    end
    
    WS --> Loader
    Title --> Loader
    Global --> Loader
    
    Loader --> FConfig
    
    FConfig --> Parser
    FConfig --> PDF
    FConfig --> Preview
    FConfig --> UI
```

Configuration is loaded on-demand per document and cached, with automatic reloading on configuration changes via `onDidChangeConfiguration` event handler.

**Sources:** [package.json:114-320](), configuration system architecture diagram

---

## Document Processing Pipeline

### Parse Flow: Fountain Text to Structured Data

```mermaid
graph LR
    subgraph "Input"
        FountainFile[".fountain File<br/>Plain Text"]
    end
    
    subgraph "Parsing"
        ParseFunc["parseDocument()<br/>in extension.ts"]
        ParserCore["parse()<br/>in afterwriting-parser.ts"]
        TokenStream["Token Stream<br/>+ StructToken hierarchy<br/>+ screenplay properties"]
    end
    
    subgraph "Storage"
        Cache["parsedDocuments.set(uri, output)"]
        ActiveDoc["activeParsedDocument = output"]
    end
    
    subgraph "Outputs"
        Trees["Tree Providers<br/>outline/char/loc"]
        Preview["Live/PDF Preview"]
        Stats["Statistics"]
        Features["Language Features"]
    end
    
    FountainFile --> ParseFunc
    ParseFunc --> ParserCore
    ParserCore --> TokenStream
    TokenStream --> Cache
    Cache --> ActiveDoc
    ActiveDoc --> Trees
    ActiveDoc --> Preview
    ActiveDoc --> Stats
    ActiveDoc --> Features
```

**Parse Triggers:**
1. `onDidChangeTextDocument` - Text edits
2. `onDidChangeActiveTextEditor` - Editor switches
3. `onDidSaveTextDocument` - Document saves
4. Manual command invocations

**Parse Output Structure:**
- `tokens[]` - Flat array of all tokens with type and text
- `properties{}` - Title page metadata, scene count, etc.
- Token hierarchy for sections/scenes/dialogue

**Sources:** Architecture Diagram 2, [package.json:39-49]()

---

## Rendering Systems Architecture

### Three Rendering Modes

BetterFountain provides three distinct rendering outputs:

```mermaid
graph TB
    ParsedDoc["parsedDocuments Map"]
    
    subgraph "Live Preview"
        LiveHTML["HTML Generation<br/>Real-time updates"]
        LiveScroll["Scroll Sync<br/>Bidirectional"]
        LiveTheme["Theme Selection<br/>vscode/paper"]
    end
    
    subgraph "PDF Preview"
        PDFGen["PDF Generation<br/>On save/refresh"]
        PDFViewer["PDF.js Viewer<br/>Page-accurate"]
        PDFNav["Page Navigation<br/>From caret"]
    end
    
    subgraph "PDF Export"
        PDFMaker["pdfmaker.ts<br/>PDFKit-based"]
        SaveDialog["File Save Dialog"]
        Variants["Export Variants<br/>standard/debug/custom/changes"]
    end
    
    ParsedDoc --> LiveHTML
    ParsedDoc --> PDFGen
    ParsedDoc --> PDFMaker
    
    LiveHTML --> LiveScroll
    LiveScroll --> LiveTheme
    
    PDFGen --> PDFViewer
    PDFViewer --> PDFNav
    
    PDFMaker --> SaveDialog
    PDFMaker --> Variants
```

**Live Preview:**
- Real-time HTML rendering
- Approximation of screenplay layout
- Bidirectional scroll synchronization
- No page breaks
- Updates on every text change

**PDF Preview:**
- Pixel-perfect PDF rendering via PDF.js
- Page-accurate with page breaks
- Updates on save or manual refresh
- Navigation from editor caret position
- Identical to exported PDF

**PDF Export:**
- Industry-standard screenplay PDF
- Full configuration options (26 settings)
- Multiple export variants (standard, debug, custom highlighting, change tracking)
- PDF bookmarks for scenes/sections
- Font embedding and watermark support

**Sources:** Architecture diagrams, [README.md:42-49](), [package.json:163-319]()

---

## Statistics and Analytics System

### Statistics Calculation Pipeline

```mermaid
graph TB
    subgraph "Input Data"
        Tokens["Parsed Tokens"]
        PDFData["PDF Page Mapping"]
        Config["Statistics Settings"]
    end
    
    subgraph "Calculation Engine"
        StatsCalc["get_stats_data()<br/>in statistics.ts"]
        
        CharStats["Character Statistics<br/>dialogue time, scenes"]
        LocStats["Location Statistics<br/>scene count"]
        SceneStats["Scene Statistics<br/>int/ext, time of day"]
        WordStats["Word/Line Statistics<br/>complexity metrics"]
        DurationCalc["Duration Calculation<br/>action vs dialogue"]
    end
    
    subgraph "Output"
        StatsData["Statistics Data Object"]
        Webview["stats.js Webview"]
        Charts["D3.js Charts<br/>interactive"]
        Tables["DataTables<br/>sortable/searchable"]
    end
    
    Tokens --> StatsCalc
    PDFData --> StatsCalc
    Config --> StatsCalc
    
    StatsCalc --> CharStats
    StatsCalc --> LocStats
    StatsCalc --> SceneStats
    StatsCalc --> WordStats
    StatsCalc --> DurationCalc
    
    CharStats --> StatsData
    LocStats --> StatsData
    SceneStats --> StatsData
    WordStats --> StatsData
    DurationCalc --> StatsData
    
    StatsData --> Webview
    Webview --> Charts
    Webview --> Tables
```

**Metrics Calculated:**
- **Duration:** Total runtime, action vs dialogue proportion, character-specific dialogue time
- **Characters:** Appearance count, dialogue time, monologues, scene participation
- **Locations:** Scene count per location
- **Scenes:** INT/EXT distribution, time of day patterns, scene count
- **Text Metrics:** Word count, line count, character count, readability complexity
- **Pages:** Screenplay pages (in eighths), actual printed pages

**Interactive Features:**
- Cumulative runtime charts with editor synchronization
- Character dialogue timeline charts
- Scene barcode visualization (INT/EXT, time of day)
- Draggable selection for editor navigation
- Sortable, searchable, toggleable data tables

**Sources:** Architecture Diagram 6, [CHANGELOG.md:100-116]()

---

## Language Feature Providers

### Provider Ecosystem

```mermaid
graph TB
    subgraph "Tree View Providers"
        Outline["FountainOutlineTreeDataProvider<br/>sections/scenes/notes"]
        Characters["FountainCharacterTreeDataProvider<br/>character list"]
        Locations["FountainLocationTreeDataProvider<br/>location list"]
        Commands["FountainCommandTreeDataProvider<br/>command shortcuts"]
    end
    
    subgraph "Language Intelligence"
        Completion["FountainCompletionProvider<br/>characters/scenes/title keys"]
        Folding["FountainFoldingRangeProvider<br/>scene/section folding"]
        Symbols["FountainSymbolProvider<br/>outline/breadcrumb"]
    end
    
    subgraph "Webview Providers"
        Cheatsheet["FountainCheatSheetWebviewViewProvider<br/>syntax reference"]
    end
    
    subgraph "Serializers"
        PreviewSer["FountainPreviewSerializer<br/>restore live preview"]
        PDFSer["FountainPdfPanelSerializer<br/>restore PDF preview"]
        StatsSer["FountainStatsPanelSerializer<br/>restore statistics"]
    end
    
    ParsedDocs["parsedDocuments Map"]
    
    ParsedDocs --> Outline
    ParsedDocs --> Characters
    ParsedDocs --> Locations
    ParsedDocs --> Completion
    ParsedDocs --> Folding
    ParsedDocs --> Symbols
```

**Provider Registrations:**
- **Tree Data Providers:** 4 custom views in activity bar
- **Completion Provider:** Character names, scene headings, title page keys
- **Folding Provider:** Scene and section folding regions
- **Symbol Provider:** Document outline and breadcrumb navigation
- **Webview View Provider:** 1 cheatsheet panel
- **Panel Serializers:** 3 serializers for state persistence across restarts

All providers consume data from the `parsedDocuments` Map, ensuring consistency across UI surfaces.

**Sources:** Architecture Diagram 5, [package.json:69-92]()

---

## State Management

### State Storage Architecture

| State Type | Storage Location | Purpose | Lifecycle |
|------------|------------------|---------|-----------|
| **Parsed Documents** | `parsedDocuments: Map<string, parseoutput>` | Token cache per document URI | Cleared on document close |
| **Active Document** | `activeParsedDocument: parseoutput` | Currently active fountain document | Updated on editor change |
| **UI Persistence** | `context.globalState` | Outline visibility, chart settings | Persists across VS Code sessions |
| **Configuration** | `workspace.getConfiguration()` | User settings | Reloaded on config change |
| **Title Page Data** | Embedded in `parseoutput.properties` | Document metadata | Parsed from document |

### State Update Flow

```mermaid
graph LR
    subgraph "State Updates"
        TextEdit["Text Edit"]
        EditorSwitch["Editor Switch"]
        ConfigChange["Config Change"]
        UIInteraction["UI Interaction"]
    end
    
    subgraph "Update Handlers"
        OnChange["onDidChangeTextDocument"]
        OnActive["onDidChangeActiveTextEditor"]
        OnConfig["onDidChangeConfiguration"]
        OnMessage["webview.onDidReceiveMessage"]
    end
    
    subgraph "State Modification"
        Parse["parseDocument()"]
        SetActive["activeParsedDocument = ..."]
        ReloadConfig["loadConfig()"]
        SaveGlobal["globalState.update()"]
    end
    
    TextEdit --> OnChange
    EditorSwitch --> OnActive
    ConfigChange --> OnConfig
    UIInteraction --> OnMessage
    
    OnChange --> Parse
    OnActive --> Parse
    Parse --> SetActive
    OnConfig --> ReloadConfig
    OnMessage --> SaveGlobal
```

**State Synchronization:**
- Document changes trigger parse updates
- Active editor changes update `activeParsedDocument`
- Config changes trigger re-registration of providers
- Webview UI changes persist to global state
- Document close triggers cleanup from `parsedDocuments` Map

**Sources:** Architecture Diagrams 2 and 6

---

## Extension Dependencies

### Runtime Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `pdfkit` | ^0.12.3 | PDF generation engine |
| `textbox-for-pdfkit` | ^0.2.1 | Text layout in PDFs |
| `font-finder` | ^1.1.0 | System font enumeration |
| `diff` | ^5.0.0 | Change tracking for PDF exports |
| `he` | ^1.2.0 | HTML entity encoding/decoding |
| `readability-scores` | ^1.0.8 | Text complexity metrics |
| `username` | ^5.1.0 | Default author name |
| `vscode-extension-telemetry` | ^0.3.2 | Anonymized telemetry |
| `@vscode/codicons` | ^0.0.32 | VS Code icon set |
| `base64-stream` | ^1.0.0 | PDF data encoding |

### Development Dependencies

| Package | Purpose |
|---------|---------|
| `typescript` ^4.9.5 | TypeScript compilation |
| `webpack` ^5.54.0 | Bundling webview code |
| `d3` ^5.16.0 | Statistics charts |
| `datatables.net` ^1.10.25 | Statistics tables |
| `jquery` ^3.6.0 | DOM manipulation |
| `@types/*` | TypeScript definitions |

**Extension Dependencies:**
- `vscode.git` - Git integration for change tracking

**Sources:** [package.json:478-520]()

---

## Build and Distribution

### Build Pipeline

```mermaid
graph LR
    subgraph "Source Files"
        TS["TypeScript files<br/>src/**/*.ts"]
        Webviews["Webview source<br/>webviews/src/*"]
        Assets["Assets<br/>fonts, textures, icons"]
    end
    
    subgraph "Compilation"
        TSC["tsc -p ./"]
        Webpack["webpack<br/>stats.webpack.config.js"]
        Copy["copyfiles"]
    end
    
    subgraph "Output"
        Out["out/ directory"]
        Webview["out/webviews/"]
        VSIX["*.vsix package"]
    end
    
    TS --> TSC
    Webviews --> Webpack
    Assets --> Copy
    
    TSC --> Out
    Webpack --> Webview
    Copy --> Webview
    
    Out --> VSIX
    Webview --> VSIX
```

**Build Commands:**
- `npm run compile` - Full build (TypeScript + webviews + assets)
- `npm run compilewebviews` - Webview-specific build
- `npm run watch` - Watch mode (alias for compile)
- `npm run test` - Jest test suite
- `vscode:prepublish` - Pre-publish hook (runs compile)

**Dual Platform Support:**
- **Desktop:** `main: ./out/extension`
- **Web:** `browser: ./out/extension`

Both entry points resolve to the same compiled code, enabling web-based VS Code support.

**Sources:** [package.json:470-476](), [package.json:50-51]()

---

## Third-Party Integrations

### Parser and PDF Generation

The extension is built on two major third-party components:

**Afterwriting Parser:**
- Based on Piotr Jamróz's [Afterwriting](https://github.com/ifrost/afterwriting-labs)
- Provides Fountain lexing, parsing, and tokenization
- Modified and integrated into `afterwriting-parser.ts`
- MIT License

**PDF Generation Stack:**
- PDFKit for PDF document creation
- Custom text layout via textbox-for-pdfkit
- Courier Prime font family (supports extended Unicode)
- Font-finder for system font enumeration

### Webview Technologies

**Live Preview:**
- Modified Fountain.js library for HTML generation
- Real-time rendering engine
- Custom scroll synchronization

**Statistics Panel:**
- D3.js for interactive charts
- DataTables for sortable/searchable tables
- jQuery for DOM manipulation

**PDF Preview:**
- Mozilla PDF.js for rendering
- Based on vscode-pdfviewer extension architecture
- Apache-2.0 License

**Sources:** [README.md:81-100](), [package.json:508-520]()

---

## File Organization

### Repository Structure

```
betterfountain/
├── src/                          # TypeScript source code
│   ├── extension.ts             # Main entry point
│   ├── afterwriting-parser.ts   # Fountain parser
│   ├── configloader.ts          # Configuration system
│   ├── statistics.ts            # Stats calculation
│   ├── utils.ts                 # Helper functions
│   ├── pdf/                     # PDF generation
│   │   └── pdfmaker.ts
│   └── courierprime/            # Font files
├── webviews/                     # Webview panel code
│   ├── src/
│   │   ├── stats.ts             # Statistics webview
│   │   ├── stats.html/css       # Statistics UI
│   │   └── pdfjs/               # PDF.js library
│   └── out/                      # Compiled webviews
├── syntaxes/                     # Language grammar
│   └── fountain.tmLanguage.json
├── out/                          # Compiled TypeScript
├── package.json                  # Extension manifest
└── language-configuration.json   # Language features
```

**Key Directories:**
- `src/` - Core extension logic
- `webviews/` - Webview panel implementations
- `syntaxes/` - TextMate grammar for syntax highlighting
- `out/` - Compiled output (gitignored)

**Sources:** [.gitignore:1-14](), [package.json:459-467]()

---

