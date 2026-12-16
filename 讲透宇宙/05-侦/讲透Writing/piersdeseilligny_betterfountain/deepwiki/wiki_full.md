# Page: BetterFountain Overview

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

# Page: Extension Architecture

# Extension Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- package.json
- src/extension.ts
- syntaxes/fountain.tmLanguage.json

</details>



This page describes the overall architecture of the BetterFountain VS Code extension, including its component organization, major subsystems, and interaction patterns. For details on the activation sequence and lifecycle management, see [Extension Activation and Lifecycle](#2.1). For command registration and routing, see [Command System](#2.2). For event handling mechanisms, see [Event Handling](#2.3).

## Architectural Overview

BetterFountain implements a **hub-and-spoke architecture** where [src/extension.ts]() serves as the central orchestrator with an importance score of 90.81. The extension activates on multiple triggers defined in [package.json:39-49](), including opening `.fountain` files, executing commands, or viewing specific panels. Upon activation, the `activate` function [src/extension.ts:55-151]() initializes all subsystems and registers them with VS Code's extension API.

The architecture organizes functionality into six major component categories:

| Category | Purpose | Key Files |
|----------|---------|-----------|
| **Extension Core** | Orchestration, configuration, utilities | `extension.ts`, `configloader.ts`, `utils.ts` |
| **Document Processing** | Parsing Fountain syntax into structured tokens | `afterwriting-parser.ts`, `statistics.ts` |
| **Rendering Systems** | Output generation (PDF, HTML preview) | `pdf/pdfmaker.ts`, preview providers |
| **UI Providers** | VS Code native UI integration | `providers/Outline.ts`, `providers/Characters.ts`, etc. |
| **Webviews** | Rich interactive panels | `providers/Statistics.ts`, `providers/Cheatsheet.ts` |
| **Configuration** | Settings and state persistence | `configloader.ts`, global state |

**Sources:** [src/extension.ts](), [package.json]()

## Component Organization

### Extension Entry Point

```mermaid
graph TB
    VSCode["VS Code Extension Host"]
    Activate["activate(context)"]
    PackageJSON["package.json"]
    
    VSCode -->|"activationEvents"| PackageJSON
    PackageJSON -->|"triggers"| Activate
    
    Activate --> RegisterProviders["Register Providers"]
    Activate --> RegisterCommands["Register Commands"]
    Activate --> RegisterEvents["Register Event Listeners"]
    Activate --> InitConfig["Initialize Configuration"]
    Activate --> CreateStatusBar["Create Status Bar Items"]
    
    RegisterProviders --> Outline["FountainOutlineTreeDataProvider"]
    RegisterProviders --> Characters["FountainCharacterTreeDataProvider"]
    RegisterProviders --> Locations["FountainLocationTreeDataProvider"]
    RegisterProviders --> Commands["FountainCommandTreeDataProvider"]
    RegisterProviders --> Cheatsheet["FountainCheatSheetWebviewViewProvider"]
    
    RegisterCommands --> CmdRegistry["17 Command Handlers"]
    RegisterEvents --> EventListeners["6 Event Listeners"]
```

**Sources:** [src/extension.ts:55-151](), [package.json:39-49]()

The extension defines activation events in [package.json:39-49]() that trigger when:
- A Fountain language file is opened (`onLanguage:fountain`)
- Specific commands are invoked (`onCommand:fountain.*`)
- Custom views are accessed (`onView:fountain-cheatsheet`)
- Webview panels are restored (`onWebviewPanel:fountainPreview`)

The `activate` function follows this initialization sequence:
1. Initialize telemetry [src/extension.ts:57]()
2. Register tree view providers [src/extension.ts:59-63]()
3. Create status bar items [src/extension.ts:66-67]()
4. Register 17 commands [src/extension.ts:70-98]()
5. Initialize UI persistence [src/extension.ts:89]()
6. Register typing interceptor [src/extension.ts:107]()
7. Register language feature providers [src/extension.ts:110-116]()
8. Parse active document if present [src/extension.ts:120-121]()
9. Register webview serializers [src/extension.ts:123-125]()

**Sources:** [src/extension.ts:55-151]()

### State Management Architecture

```mermaid
graph LR
    subgraph "Central State"
        ParsedDocs["parsedDocuments: Map<string, parseoutput>"]
        GlobalState["context.globalState"]
    end
    
    subgraph "State Producers"
        Parse["parseDocument()"]
        UIChanges["User UI Interactions"]
        ConfigChanges["Configuration Updates"]
    end
    
    subgraph "State Consumers"
        Providers["Tree Providers"]
        Webviews["Webview Panels"]
        StatusBar["Status Bar"]
        PDFGen["PDF Generator"]
        HTMLGen["HTML Preview"]
    end
    
    Parse -->|"set(uri, output)"| ParsedDocs
    UIChanges --> GlobalState
    ConfigChanges --> GlobalState
    
    ParsedDocs -->|"activeParsedDocument()"| Providers
    ParsedDocs --> Webviews
    ParsedDocs --> StatusBar
    ParsedDocs --> PDFGen
    ParsedDocs --> HTMLGen
    
    GlobalState -->|"UI persistence"| Providers
    GlobalState -->|"settings"| Webviews
```

**Sources:** [src/extension.ts:215-226](), [src/extension.ts:246-314]()

The extension maintains two primary state stores:

**`parsedDocuments` Map** [src/extension.ts:215]() - Stores parsed Fountain documents indexed by URI string. This map serves as the **single source of truth** for all document-derived data. The `parseDocument` function [src/extension.ts:246-314]() updates this map whenever:
- Text content changes [src/extension.ts:197-203]()
- Active editor changes [src/extension.ts:316-326]()
- A document is opened for the first time [src/extension.ts:120-121]()

The `activeParsedDocument` function [src/extension.ts:218-226]() retrieves the currently relevant parsed document, falling back to the last parsed URI if no active editor exists.

**`context.globalState`** - Persists UI preferences across VS Code sessions, including outline visibility settings and chart configurations. Managed through [src/configloader.ts]() via `initFountainUIPersistence` [src/extension.ts:89]().

**Sources:** [src/extension.ts:215-226](), [src/extension.ts:246-314]()

## Major Subsystems

### Document Processing Pipeline

```mermaid
graph LR
    FountainDoc[".fountain Document"]
    Parse["parseDocument(document)"]
    Parser["afterwriting-parser.parse()"]
    Output["parseoutput"]
    Store["parsedDocuments.set(uri, output)"]
    
    FountainDoc --> Parse
    Parse --> Parser
    Parser --> Output
    Output --> Store
    
    Output --> Properties["FountainStructureProperties"]
    Output --> Tokens["tokens: StructToken[]"]
    Output --> TitlePage["title_page: TitlePageData"]
    Output --> HTML["scriptHtml, titleHtml"]
    
    Properties --> Scenes["scenes, sceneLines, sceneNames"]
    Properties --> Characters["characters: Map<string, number[]>"]
    Properties --> Durations["lengthAction, lengthDialogue"]
```

**Sources:** [src/extension.ts:246-314](), [src/afterwriting-parser.ts]()

The `parseDocument` function [src/extension.ts:246-314]() executes the following pipeline:

1. **Clear decorations** [src/extension.ts:249]()
2. **Get preview panels** to update [src/extension.ts:251]()
3. **Parse document** by calling `afterparser.parse()` [src/extension.ts:252]()
4. **Update preview webviews** with title and script HTML [src/extension.ts:255-266]()
5. **Store parsed output** in `parsedDocuments` map [src/extension.ts:269]()
6. **Extract title page metadata** [src/extension.ts:273-295]()
7. **Refresh UI providers** (outline, characters, locations) [src/extension.ts:300-302]()
8. **Update status bar** with duration [src/extension.ts:304]()
9. **Show editor decorations** [src/extension.ts:305]()

The `FountainStructureProperties` class [src/extension.ts:228-238]() aggregates structural information:
- Scene information (indices, line numbers, names)
- Title page keys
- Duration metrics (action and dialogue lengths)
- Character appearances mapped to line numbers

**Sources:** [src/extension.ts:228-238](), [src/extension.ts:246-314]()

### Rendering Systems

```mermaid
graph TB
    ParsedDoc["parsedDocuments Map"]
    Config["getFountainConfig()"]
    
    subgraph "PDF Rendering"
        PDFExport["exportPdf command"]
        PDFPreview["createPdfPreviewPanel"]
        PDFMaker["pdf/pdfmaker.ts"]
        PDFOutput["PDF Binary"]
    end
    
    subgraph "HTML Rendering"
        LivePreview["createPreviewPanel"]
        StaticHTML["exportHtml command"]
        PreviewHTML["scriptHtml + titleHtml"]
        HTMLOutput["HTML File"]
    end
    
    ParsedDoc --> PDFExport
    ParsedDoc --> PDFPreview
    ParsedDoc --> LivePreview
    ParsedDoc --> StaticHTML
    
    Config --> PDFExport
    Config --> PDFPreview
    Config --> LivePreview
    
    PDFExport --> PDFMaker
    PDFPreview --> PDFMaker
    PDFMaker --> PDFOutput
    
    LivePreview --> PreviewHTML
    StaticHTML --> PreviewHTML
    PreviewHTML --> HTMLOutput
```

**Sources:** [src/extension.ts:70-85](), [src/commands.ts]()

The extension provides three rendering outputs:

**PDF Export** - Command handlers at [src/extension.ts:81-84]() trigger PDF generation through [src/pdf/pdfmaker.ts](). Multiple export variants exist:
- Standard export with save dialog (`fountain.exportpdf`)
- Debug export with auto-open (`fountain.exportpdfdebug`)
- Custom export with character highlighting (`fountain.exportpdfcustom`)
- Changes export with diff highlighting (`fountain.exportpdfchanges`)

**PDF Preview** - The `createPdfPreviewPanel` function [src/extension.ts:78]() generates a PDF and displays it in a webview using PDF.js. Registered as a serializable panel [src/extension.ts:124]() to persist across VS Code restarts.

**Live Preview** - The `createPreviewPanel` function [src/extension.ts:70-76]() creates an HTML-based preview that updates in real-time. Supports both dynamic (follows active editor) and static (locked to specific document) modes. Uses pre-generated HTML from the parser's `scriptHtml` and `titleHtml` properties.

**Sources:** [src/extension.ts:70-85](), [src/providers/Preview.ts](), [src/providers/PdfPreview.ts]()

### UI Provider Ecosystem

```mermaid
graph TB
    subgraph "Activity Bar Views"
        ActivityBar["fountain-view Container"]
        OutlineView["fountain-outline"]
        CharsView["fountain-characters"]
        LocsView["fountain-locations"]
        CmdsView["fountain-commands"]
        CheatView["fountain-cheatsheet (webview)"]
    end
    
    subgraph "Tree Data Providers"
        OutlineProv["FountainOutlineTreeDataProvider"]
        CharsProv["FountainCharacterTreeDataProvider"]
        LocsProv["FountainLocationTreeDataProvider"]
        CmdsProv["FountainCommandTreeDataProvider"]
    end
    
    subgraph "Language Feature Providers"
        FoldProv["FountainFoldingRangeProvider"]
        CompProv["FountainCompletionProvider"]
        SymProv["FountainSymbolProvider"]
    end
    
    subgraph "Webview Providers"
        CheatProv["FountainCheatSheetWebviewViewProvider"]
        PreviewSer["FountainPreviewSerializer"]
        PdfSer["FountainPdfPanelserializer"]
        StatsSer["FountainStatsPanelSerializer"]
    end
    
    ActivityBar --> OutlineView
    ActivityBar --> CharsView
    ActivityBar --> LocsView
    ActivityBar --> CmdsView
    ActivityBar --> CheatView
    
    OutlineView --> OutlineProv
    CharsView --> CharsProv
    LocsView --> LocsProv
    CmdsView --> CmdsProv
    CheatView --> CheatProv
    
    ParsedDocs["parsedDocuments"] --> OutlineProv
    ParsedDocs --> CharsProv
    ParsedDocs --> LocsProv
    ParsedDocs --> FoldProv
    ParsedDocs --> CompProv
    ParsedDocs --> SymProv
```

**Sources:** [package.json:60-92](), [src/extension.ts:42-45](), [src/extension.ts:127-150]()

The extension registers providers in three categories:

**Tree View Providers** - Registered in [src/extension.ts:137-150](). Each provider implements `vscode.TreeDataProvider` and consumes the `parsedDocuments` map:
- `outlineViewProvider` [src/extension.ts:42]() - Displays scenes, sections, notes, and synopses
- `charactersViewProvider` [src/extension.ts:43]() - Lists all characters with scene appearances
- `locationsViewProvider` [src/extension.ts:44]() - Lists all locations from scene headers
- `commandViewProvider` [src/extension.ts:45]() - Displays available Fountain commands

**Language Feature Providers** - Registered in [src/extension.ts:110-116](). These integrate with VS Code's language intelligence:
- `FountainFoldingRangeProvider` - Enables scene and section folding
- `FountainCompletionProvider` - Provides autocomplete for characters, scenes, and title page keys
- `FountainSymbolProvider` - Powers the outline view and breadcrumb navigation

**Webview Serializers** - Registered in [src/extension.ts:123-125](). Enable webview panels to restore state after VS Code restarts:
- `FountainPreviewSerializer` - Restores live preview panels
- `FountainPdfPanelserializer` - Restores PDF preview panels
- `FountainStatsPanelSerializer` - Restores statistics panels

**Sources:** [src/extension.ts:42-45](), [src/extension.ts:110-116](), [src/extension.ts:123-125]()

## VS Code Extension Points

```mermaid
graph TB
    subgraph "Extension Manifest (package.json)"
        Main["main: ./out/extension"]
        Browser["browser: ./out/extension"]
        Activation["activationEvents"]
        Contributes["contributes"]
    end
    
    subgraph "Contributions"
        ConfigDef["configurationDefaults"]
        ViewsContainer["viewsContainers.activitybar"]
        Views["views.fountain-view"]
        Menus["menus"]
        Configuration["configuration"]
        Commands["commands (17)"]
        Keybindings["keybindings"]
        Languages["languages"]
        Grammars["grammars"]
    end
    
    Main -->|"desktop"| ExtensionHost["VS Code Extension Host"]
    Browser -->|"web"| WebExtHost["VS Code Web Extension Host"]
    
    Contributes --> ConfigDef
    Contributes --> ViewsContainer
    Contributes --> Views
    Contributes --> Menus
    Contributes --> Configuration
    Contributes --> Commands
    Contributes --> Keybindings
    Contributes --> Languages
    Contributes --> Grammars
    
    ConfigDef --> EditorDefaults["editor.wordWrap, editor.wordBasedSuggestions"]
    ViewsContainer --> FountainIcon["fountain-view with icon"]
    Views --> FiveViews["5 tree views + 1 webview"]
    Configuration --> GeneralSettings["fountain.general.*"]
    Configuration --> PDFSettings["fountain.pdf.*"]
    Commands --> CommandPalette["Command Palette Integration"]
    Keybindings --> Shortcuts["Keyboard Shortcuts"]
    Languages --> FountainLang["Fountain Language Definition"]
    Grammars --> TMLanguage["TextMate Grammar"]
```

**Sources:** [package.json:50-468]()

### Extension Manifest Structure

The [package.json]() file defines the extension's integration with VS Code through the following sections:

**Dual-Mode Support** [package.json:50-51]() - The extension runs in both desktop and web modes:
- `"main": "./out/extension"` - Desktop VS Code entry point
- `"browser": "./out/extension"` - VS Code for Web entry point

**Views Container** [package.json:60-67]() - Defines a custom activity bar icon labeled "Fountain" with identifier `fountain-view`.

**Views Registration** [package.json:69-92]() - Contributes five views to the `fountain-view` container:
1. `fountain-outline` - Scene and section navigation
2. `fountain-characters` - Character list
3. `fountain-locations` - Location list  
4. `fountain-commands` - Command shortcuts
5. `fountain-cheatsheet` - Webview-based Fountain syntax reference

**Configuration Defaults** [package.json:53-58]() - Sets editor defaults for Fountain files:
- `editor.wordWrap: "on"` - Enable word wrapping
- `editor.wordBasedSuggestions: false` - Disable generic word suggestions
- `editor.suggestSelection: "first"` - Auto-select first suggestion

**Configuration Schema** [package.json:114-320]() - Defines two configuration sections with 33 total settings:
- `Fountain General Settings` [package.json:115-158]() - 7 general settings
- `Fountain PDF Export` [package.json:161-319]() - 26 PDF-specific settings

**Sources:** [package.json:50-320]()

### Language Integration

```mermaid
graph LR
    subgraph "Language Definition"
        LangID["Language ID: fountain"]
        Extensions["Extensions: .fountain, .spmd"]
        Config["language-configuration.json"]
        Grammar["syntaxes/fountain.tmLanguage.json"]
    end
    
    subgraph "Language Features"
        Syntax["Syntax Highlighting"]
        Folding["Code Folding"]
        Autocomplete["Autocomplete"]
        Symbols["Document Symbols"]
        Brackets["Bracket Matching"]
        Comments["Comment Toggling"]
    end
    
    LangID --> Syntax
    Grammar --> Syntax
    Config --> Brackets
    Config --> Comments
    
    Folding --> FoldProvider["FountainFoldingRangeProvider"]
    Autocomplete --> CompProvider["FountainCompletionProvider"]
    Symbols --> SymProvider["FountainSymbolProvider"]
```

**Sources:** [package.json:448-468](), [syntaxes/fountain.tmLanguage.json]()

The extension registers the Fountain language in [package.json:448-460]():
- Language ID: `fountain`
- File extensions: `.fountain`, `.spmd`
- Configuration file: `./language-configuration.json` (defines brackets, comments, auto-closing pairs)

The TextMate grammar [syntaxes/fountain.tmLanguage.json]() provides syntax highlighting for:
- Title pages [syntaxes/fountain.tmLanguage.json:321-351]()
- Scene headings [syntaxes/fountain.tmLanguage.json:139-152]()
- Sections [syntaxes/fountain.tmLanguage.json:153-168]()
- Dialogue blocks [syntaxes/fountain.tmLanguage.json:80-121]()
- Action and markup [syntaxes/fountain.tmLanguage.json:181-284]()
- Notes and comments [syntaxes/fountain.tmLanguage.json:70-74](), [syntaxes/fountain.tmLanguage.json:131-134]()

**Sources:** [package.json:448-468](), [syntaxes/fountain.tmLanguage.json]()

## Data Flow Patterns

### Document Update Flow

```mermaid
sequenceDiagram
    participant User
    participant Editor["Text Editor"]
    participant Event["onDidChangeTextDocument"]
    participant Parse["parseDocument()"]
    participant Parser["afterwriting-parser"]
    participant State["parsedDocuments"]
    participant Providers["UI Providers"]
    participant Previews["Preview Webviews"]
    participant StatusBar["Status Bar"]
    
    User->>Editor: Edit .fountain file
    Editor->>Event: Trigger event
    Event->>Parse: Call with document
    Parse->>Parser: parse(text, config)
    Parser-->>Parse: Return parseoutput
    Parse->>State: set(uri, output)
    Parse->>Previews: postMessage('updateScript')
    Parse->>Providers: update()
    Parse->>StatusBar: updateStatus()
```

**Sources:** [src/extension.ts:197-203](), [src/extension.ts:246-314]()

When a user edits a Fountain document:

1. VS Code fires `onDidChangeTextDocument` event [src/extension.ts:197-203]()
2. Event handler calls `parseDocument(change.document)` [src/extension.ts:199]()
3. Parser processes the full document text [src/extension.ts:252]()
4. Parsed output stored in `parsedDocuments` map [src/extension.ts:269]()
5. Preview panels receive HTML updates [src/extension.ts:255-266]()
6. Tree providers refresh their views [src/extension.ts:300-302]()
7. Status bar updates with duration [src/extension.ts:304]()
8. PDF preview and statistics panels update their document versions [src/extension.ts:200-201]()

**Sources:** [src/extension.ts:197-203](), [src/extension.ts:246-314]()

### Command Execution Flow

```mermaid
graph TD
    User["User Action"]
    CmdPalette["Command Palette"]
    Keybinding["Keyboard Shortcut"]
    UIClick["UI Element Click"]
    
    User --> CmdPalette
    User --> Keybinding
    User --> UIClick
    
    CmdPalette --> CmdRegistry["vscode.commands.registerCommand()"]
    Keybinding --> CmdRegistry
    UIClick --> CmdRegistry
    
    CmdRegistry --> Handler["Command Handler Function"]
    Handler --> GetDoc["getActiveFountainDocument()"]
    Handler --> GetParsed["activeParsedDocument()"]
    Handler --> Action["Perform Action"]
    
    Action --> Export["Export PDF/HTML"]
    Action --> Preview["Open Preview"]
    Action --> Scene["Number/Shift Scenes"]
    Action --> Stats["Show Statistics"]
    Action --> Debug["Debug Tokens"]
```

**Sources:** [src/extension.ts:70-98](), [src/commands.ts]()

Commands are registered in the `activate` function [src/extension.ts:70-98]() and implemented in [src/commands.ts](). The execution flow:

1. User triggers command via palette, keybinding, or UI
2. VS Code invokes registered command handler
3. Handler retrieves active document using `getActiveFountainDocument()` [src/utils.ts]()
4. Handler accesses parsed data via `activeParsedDocument()` [src/extension.ts:218-226]()
5. Handler performs operation (export, preview, scene manipulation, etc.)
6. UI updates automatically through event handlers or manual refresh

All 17 commands follow this pattern with variations based on their specific functionality.

**Sources:** [src/extension.ts:70-98](), [src/commands.ts](), [src/utils.ts]()

### Configuration Update Flow

```mermaid
sequenceDiagram
    participant User
    participant VSCode["VS Code Settings"]
    participant Event["onDidChangeConfiguration"]
    participant Config["getFountainConfig()"]
    participant Handler["Config Change Handler"]
    participant Components["Extension Components"]
    
    User->>VSCode: Modify fountain.* setting
    VSCode->>Event: Trigger event
    Event->>Handler: change.affectsConfiguration()
    Handler->>Config: Reload configuration
    Config-->>Handler: FountainConfig
    Handler->>Components: Re-register/Update
```

**Sources:** [src/extension.ts:205-213](), [src/configloader.ts]()

Configuration changes are handled in [src/extension.ts:205-213]():

1. User modifies a `fountain.*` setting in VS Code
2. `onDidChangeConfiguration` event fires
3. Handler checks if specific settings changed (e.g., `parenthetical_newline_helper`)
4. Configuration is reloaded via `getFountainConfig()` [src/configloader.ts]()
5. Affected components re-register or update their behavior
6. For the parenthetical helper, the typing interceptor is disposed and re-registered [src/extension.ts:208-211]()

The `getFountainConfig` function aggregates settings from multiple sources:
- VS Code workspace configuration
- Global state (UI persistence)
- Title page metadata embedded in the document

**Sources:** [src/extension.ts:205-213](), [src/configloader.ts]()

## Module Dependency Graph

```mermaid
graph TB
    Extension["extension.ts"]
    
    subgraph "Core Modules"
        Config["configloader.ts"]
        Utils["utils.ts"]
        Parser["afterwriting-parser.ts"]
        Stats["statistics.ts"]
        Telemetry["telemetry.ts"]
    end
    
    subgraph "Provider Modules"
        Outline["providers/Outline.ts"]
        Characters["providers/Characters.ts"]
        Locations["providers/Locations.ts"]
        Commands["providers/Commands.ts"]
        Folding["providers/Folding.ts"]
        Completion["providers/Completion.ts"]
        Symbols["providers/Symbols.ts"]
        Decorations["providers/Decorations.ts"]
        Cheatsheet["providers/Cheatsheet.ts"]
    end
    
    subgraph "Rendering Modules"
        Preview["providers/Preview.ts"]
        PdfPreview["providers/PdfPreview.ts"]
        Statistics["providers/Statistics.ts"]
        StaticHTML["providers/StaticHtml.ts"]
        PDFMaker["pdf/pdfmaker.ts"]
    end
    
    subgraph "Command Handlers"
        CmdModule["commands.ts"]
    end
    
    Extension --> Config
    Extension --> Utils
    Extension --> Parser
    Extension --> Stats
    Extension --> Telemetry
    Extension --> Outline
    Extension --> Characters
    Extension --> Locations
    Extension --> Commands
    Extension --> Folding
    Extension --> Completion
    Extension --> Symbols
    Extension --> Decorations
    Extension --> Cheatsheet
    Extension --> Preview
    Extension --> PdfPreview
    Extension --> Statistics
    Extension --> StaticHTML
    Extension --> CmdModule
    
    CmdModule --> PDFMaker
    CmdModule --> Utils
    CmdModule --> Config
    
    Preview --> Parser
    PdfPreview --> PDFMaker
    Statistics --> Stats
    StaticHTML --> Parser
    PDFMaker --> Parser
    
    Outline --> Parser
    Characters --> Parser
    Locations --> Parser
    Completion --> Parser
    Symbols --> Parser
```

**Sources:** [src/extension.ts](), all provider files

The extension follows a **centralized dependency model** where:

- **[src/extension.ts]()** imports and orchestrates all major components
- **Core modules** provide shared functionality (config, utils, parsing, statistics)
- **Provider modules** implement VS Code extension points and consume the `parsedDocuments` state
- **Rendering modules** generate output formats (PDF, HTML, webviews)
- **[src/commands.ts]()** aggregates command handler implementations

Most modules depend on [src/afterwriting-parser.ts]() for document structure and [src/configloader.ts]() for settings. The `parsedDocuments` map in [src/extension.ts:215]() serves as the shared state that all providers consume, eliminating the need for direct inter-provider dependencies.

**Sources:** [src/extension.ts:1-22](), all provider module imports

---

# Page: Extension Activation and Lifecycle

# Extension Activation and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- package.json
- src/extension.ts

</details>



## Purpose and Scope

This document details the activation process, initialization sequence, and lifecycle management of the BetterFountain extension. It covers the activation triggers defined in `package.json`, the initialization flow in the `activate()` function, and the event-driven lifecycle that responds to document and configuration changes.

For information about the command system and routing, see [Command System](#2.2). For details on event handling patterns, see [Event Handling](#2.3).

---

## Activation Triggers

The extension uses **activation events** to control when VS Code loads and initializes it. These are declarative triggers defined in [package.json:39-49]().

### Activation Event Types

| Event Type | Trigger | Purpose |
|------------|---------|---------|
| `onLanguage:fountain` | Opening a `.fountain` or `.spmd` file | Primary activation for editing fountain documents |
| `onCommand:fountain.livepreview` | Invoking live preview command | Activate for preview without open document |
| `onCommand:fountain.pdfpreview` | Invoking PDF preview command | Activate for PDF preview without open document |
| `onCommand:fountain.exportpdf` | Invoking PDF export command | Activate for export operations |
| `onCommand:fountain.exporthtml` | Invoking HTML export command | Activate for HTML export operations |
| `onCommand:fountain.exportpdfdebug` | Invoking debug export command | Activate for debug export operations |
| `onCommand:fountain.exportpdfcustom` | Invoking custom PDF export | Activate for custom export operations |
| `onView:fountain-cheatsheet` | Opening cheatsheet view | Activate when user opens cheatsheet panel |
| `onWebviewPanel:fountainPreview` | Restoring preview panel | Activate when restoring serialized preview panel |

**Sources:** [package.json:39-49]()

---

## Entry Points

The extension supports two execution environments through dual entry points defined in [package.json:50-51]():

```
main: "./out/extension"      // Node.js-based VS Code Desktop
browser: "./out/extension"   // Web-based VS Code (vscode.dev)
```

Both entry points resolve to the same compiled TypeScript module at `out/extension.js`, which exports the `activate()` function.

**Sources:** [package.json:50-51]()

---

## Activation Sequence

### Activation Function Signature

```mermaid
graph LR
    VSCode["VS Code Extension Host"] -->|"activate(context)"| ActivateFunc["activate(context: ExtensionContext)"]
    ActivateFunc -->|returns| void["void"]
    
    Context["ExtensionContext"] -->|provides| Subscriptions["context.subscriptions"]
    Context -->|provides| GlobalState["context.globalState"]
    Context -->|provides| ExtensionUri["context.extensionUri"]
```

**Activation Function Flow**

The `activate()` function at [src/extension.ts:55-151]() orchestrates the initialization sequence:

```mermaid
graph TD
    Start["activate(context: ExtensionContext)"] --> Telemetry["telemetry.initTelemetry()"]
    
    Telemetry --> RegisterViews["Register Tree Views"]
    RegisterViews --> RegisterOutline["registerOutlineTreeView()"]
    RegisterViews --> RegisterChars["registerCharactersTreeView()"]
    RegisterViews --> RegisterLocs["registerLocationsTreeView()"]
    RegisterViews --> RegisterCmds["registerCommandTreeView()"]
    RegisterViews --> RegisterCheat["registerCheatsheetWebView()"]
    
    RegisterCheat --> StatusBar["Create Status Bar Item<br/>durationStatus"]
    
    StatusBar --> Commands["Register Commands<br/>17 command handlers"]
    
    Commands --> UIPersist["initFountainUIPersistence(context)"]
    
    UIPersist --> SaveHook["Register onWillSaveTextDocument"]
    SaveHook --> TypeHook["registerTyping()"]
    TypeHook --> Providers["Register Language Providers"]
    
    Providers --> Folding["FountainFoldingRangeProvider"]
    Providers --> Completion["FountainCompletionItemProvider"]
    Providers --> Symbols["FountainSymbolProvider"]
    
    Symbols --> InitParse["Parse Active Document<br/>if fountain language"]
    
    InitParse --> Serializers["Register Webview Serializers"]
    Serializers --> PreviewSer["FountainPreviewSerializer"]
    Serializers --> PdfSer["FountainPdfPanelserializer"]
    Serializers --> StatsSer["FountainStatsPanelSerializer"]
    
    StatsSer --> End["Activation Complete"]
```

**Sources:** [src/extension.ts:55-151]()

---

## Tree View Provider Registration

The extension registers five tree view providers for the custom activity bar panel. These are initialized in nested functions within `activate()`:

### Registration Pattern

```mermaid
graph TD
    Providers["Provider Instances<br/>(module-level)"] --> OutlineInst["outlineViewProvider:<br/>FountainOutlineTreeDataProvider"]
    Providers --> CharsInst["charactersViewProvider:<br/>FountainCharacterTreeDataProvider"]
    Providers --> LocsInst["locationsViewProvider:<br/>FountainLocationTreeDataProvider"]
    Providers --> CmdsInst["commandViewProvider:<br/>FountainCommandTreeDataProvider"]
    
    Register["Registration Functions<br/>(within activate)"] --> RegOutline["registerOutlineTreeView()"]
    Register --> RegChars["registerCharactersTreeView()"]
    Register --> RegLocs["registerLocationsTreeView()"]
    Register --> RegCmds["registerCommandTreeView()"]
    Register --> RegCheat["registerCheatsheetWebView()"]
    
    RegOutline -->|"vscode.window.registerTreeDataProvider<br/>vscode.window.createTreeView"| OutlineView["fountain-outline view"]
    RegChars -->|"vscode.window.registerTreeDataProvider<br/>vscode.window.createTreeView"| CharsView["fountain-characters view"]
    RegLocs -->|"vscode.window.registerTreeDataProvider<br/>vscode.window.createTreeView"| LocsView["fountain-locations view"]
    RegCmds -->|"vscode.window.registerTreeDataProvider<br/>vscode.window.createTreeView"| CmdsView["fountain-commands view"]
    RegCheat -->|"vscode.window.registerWebviewViewProvider"| CheatView["fountain-cheatsheet view"]
```

### Provider Registration Details

| View ID | Provider Instance | Registration Function | Line Range | Features |
|---------|------------------|----------------------|------------|----------|
| `fountain-outline` | `outlineViewProvider` | `registerOutlineTreeView()` | [147-150]() | `showCollapseAll: true`, stores `treeView` reference |
| `fountain-characters` | `charactersViewProvider` | `registerCharactersTreeView()` | [137-140]() | `showCollapseAll: true` |
| `fountain-locations` | `locationsViewProvider` | `registerLocationsTreeView()` | [142-145]() | `showCollapseAll: true` |
| `fountain-commands` | `commandViewProvider` | `registerCommandTreeView()` | [132-135]() | Standard tree view |
| `fountain-cheatsheet` | `FountainCheatSheetWebviewViewProvider` | `registerCheatsheetWebView()` | [127-130]() | Webview, requires `context.extensionUri` |

**Sources:** [src/extension.ts:42-46](), [src/extension.ts:127-150]()

---

## Command Registration

All commands are registered during activation and added to `context.subscriptions` for automatic disposal. The registration pattern uses `vscode.commands.registerCommand()`:

### Command Registration Map

```mermaid
graph TB
    ActivateFunc["activate(context)"] --> CmdRegistry["Command Registration Block<br/>lines 70-98"]
    
    CmdRegistry --> Preview["Preview Commands"]
    CmdRegistry --> Export["Export Commands"]
    CmdRegistry --> Scene["Scene Commands"]
    CmdRegistry --> Outline["Outline Commands"]
    CmdRegistry --> Debug["Debug Commands"]
    
    Preview --> LivePrev["fountain.livepreview<br/>→ createPreviewPanel(editor, true)"]
    Preview --> LiveStatic["fountain.livepreviewstatic<br/>→ createPreviewPanel(editor, false)"]
    Preview --> PdfPrev["fountain.pdfpreview<br/>→ createPdfPreviewPanel()"]
    Preview --> Stats["fountain.statistics<br/>→ createStatisticsPanel()"]
    
    Export --> ExportPdf["fountain.exportpdf<br/>→ commands.exportPdf()"]
    Export --> ExportDbg["fountain.exportpdfdebug<br/>→ commands.exportPdf(false, true)"]
    Export --> ExportCustom["fountain.exportpdfcustom<br/>→ commands.exportPdf(true, false, true)"]
    Export --> ExportChg["fountain.exportpdfchanges<br/>→ commands.exportPdf(true, false, false, true)"]
    Export --> ExportHtml["fountain.exporthtml<br/>→ exportHtml()"]
    
    Scene --> Overwrite["fountain.overwriteSceneNumbers<br/>→ overwriteSceneNumbers()"]
    Scene --> Update["fountain.updateSceneNumbers<br/>→ updateSceneNumbers()"]
    Scene --> ShiftUp["fountain.shiftScenesUp<br/>→ commands.shiftScenesUpDn(-1)"]
    Scene --> ShiftDn["fountain.shiftScenesDown<br/>→ commands.shiftScenesUpDn(1)"]
    
    Outline --> Visible["fountain.outline.visibleitems<br/>→ commands.visibleItems()"]
    Outline --> Reveal["fountain.outline.reveal<br/>→ outlineViewProvider.reveal()"]
    
    Debug --> JumpTo["fountain.jumpto<br/>→ commands.jumpTo()"]
    Debug --> DebugTok["fountain.debugtokens<br/>→ commands.debugTokens()"]
```

### Subscription Pattern

Each command registration follows this pattern at [src/extension.ts:70-98]():

```typescript
context.subscriptions.push(
  vscode.commands.registerCommand('command.id', handlerFunction)
)
```

This ensures all command registrations are automatically disposed when the extension is deactivated.

**Sources:** [src/extension.ts:70-98]()

---

## Language Feature Provider Registration

Three language feature providers are registered during activation to provide IDE intelligence features:

### Provider Registration Calls

```mermaid
graph LR
    ActivateFunc["activate(context)"] --> LangProviders["Language Provider Registration"]
    
    LangProviders --> FoldReg["languages.registerFoldingRangeProvider<br/>{ language: 'fountain' }"]
    LangProviders --> CompReg["languages.registerCompletionItemProvider<br/>{ language: 'fountain' }"]
    LangProviders --> SymReg["languages.registerDocumentSymbolProvider<br/>{ language: 'fountain' }"]
    
    FoldReg --> FoldImpl["new FountainFoldingRangeProvider()"]
    CompReg --> CompImpl["new FountainCompletionProvider()"]
    SymReg --> SymImpl["new FountainSymbolProvider()"]
    
    CompImpl -->|"triggers"| Triggers["'\\n', '\\r', '-', ' '"]
```

| Provider Type | Implementation Class | Registration Line | Trigger Characters |
|--------------|---------------------|-------------------|-------------------|
| Folding | `FountainFoldingRangeProvider` | [110]() | N/A |
| Completion | `FountainCompletionProvider` | [113]() | `\n`, `\r`, `-`, ` ` |
| Symbols | `FountainSymbolProvider` | [116]() | N/A |

**Sources:** [src/extension.ts:110-116]()

---

## Initial Document Parsing

After all providers are registered, the extension checks if there is an active Fountain document and parses it:

```mermaid
graph TD
    Check["Check Active Editor<br/>line 120"] --> HasEditor{"vscode.window.activeTextEditor<br/>!= undefined"}
    
    HasEditor -->|"yes"| CheckDoc{"editor.document<br/>!= undefined"}
    HasEditor -->|"no"| Skip["Skip initial parse"]
    
    CheckDoc -->|"yes"| CheckLang{"document.languageId<br/>== 'fountain'"}
    CheckDoc -->|"no"| Skip
    
    CheckLang -->|"yes"| Parse["parseDocument(document)"]
    CheckLang -->|"no"| Skip
```

This initial parse at [src/extension.ts:120-121]() ensures the extension state is populated if a Fountain document is already open when the extension activates.

**Sources:** [src/extension.ts:120-121]()

---

## Webview Panel Serializers

The final step in activation registers three serializers that enable VS Code to restore webview panels after a reload:

```mermaid
graph TD
    SerReg["Serializer Registration<br/>lines 123-125"] --> PreviewSer["vscode.window.registerWebviewPanelSerializer<br/>'fountain-preview'"]
    SerReg --> PdfSer["vscode.window.registerWebviewPanelSerializer<br/>'fountain-pdfpreview'"]
    SerReg --> StatsSer["vscode.window.registerWebviewPanelSerializer<br/>'fountain-statistics'"]
    
    PreviewSer --> PreviewImpl["new FountainPreviewSerializer()"]
    PdfSer --> PdfImpl["new FountainPdfPanelserializer()"]
    StatsSer --> StatsImpl["new FountainStatsPanelSerializer()"]
```

| Webview Type | Serializer Class | View Type ID | Registration Line |
|-------------|------------------|--------------|-------------------|
| Live Preview | `FountainPreviewSerializer` | `fountain-preview` | [123]() |
| PDF Preview | `FountainPdfPanelserializer` | `fountain-pdfpreview` | [124]() |
| Statistics | `FountainStatsPanelSerializer` | `fountain-statistics` | [125]() |

These serializers implement the `WebviewPanelSerializer` interface to save and restore panel state across VS Code sessions.

**Sources:** [src/extension.ts:123-125]()

---

## Lifecycle Event Listeners

After activation, the extension remains responsive through event listeners that monitor document and configuration changes. These are registered at module level and begin listening immediately.

### Event Listener Architecture

```mermaid
graph TB
    VSCode["VS Code Event Emitters"] --> TextChange["vscode.workspace.onDidChangeTextDocument"]
    VSCode --> ConfigChange["vscode.workspace.onDidChangeConfiguration"]
    VSCode --> ActiveChange["vscode.window.onDidChangeActiveTextEditor"]
    VSCode --> Save["vscode.workspace.onDidSaveTextDocument"]
    VSCode --> Close["vscode.workspace.onDidCloseTextDocument"]
    VSCode --> WillSave["vscode.workspace.onWillSaveTextDocument"]
    
    TextChange -->|"lines 197-203"| TextHandler["Check languageId == 'fountain'<br/>→ parseDocument(document)<br/>→ updateDocumentVersionPdfPreview<br/>→ updateDocumentVersionStats"]
    
    ConfigChange -->|"lines 205-213"| ConfigHandler["Check affectsConfiguration('parenthetical')<br/>→ dispose existing typing handler<br/>→ registerTyping() if enabled"]
    
    ActiveChange -->|"lines 316-326"| ActiveHandler["Check languageId == 'fountain'<br/>→ parseDocument(document)"]
    
    Save -->|"lines 328-343"| SaveHandler["Check languageId == 'fountain'<br/>→ getFountainConfig(uri)<br/>→ refreshStatsPanel if configured<br/>→ refreshPdfPanel if configured"]
    
    Close -->|"lines 345-347"| CloseHandler["parsedDocuments.delete(uri)"]
    
    WillSave -->|"lines 100-105"| WillSaveHandler["Check number_scenes_on_save<br/>→ overwriteSceneNumbers()"]
```

### Event Handler Details

| Event | Handler Location | Trigger Condition | Primary Actions |
|-------|-----------------|-------------------|-----------------|
| `onDidChangeTextDocument` | [197-203]() | `languageId == "fountain"` | Parse document, update previews, update stats |
| `onDidChangeConfiguration` | [205-213]() | Affects `parentheticalNewLineHelper` | Re-register typing command handler |
| `onDidChangeActiveTextEditor` | [316-326]() | `languageId == "fountain"` | Parse newly active document |
| `onDidSaveTextDocument` | [328-343]() | `languageId == "fountain"` | Conditionally refresh stats and PDF preview |
| `onDidCloseTextDocument` | [345-347]() | Any fountain document | Remove from `parsedDocuments` map |
| `onWillSaveTextDocument` | [100-105]() | `number_scenes_on_save == true` | Auto-number scenes before save |

**Sources:** [src/extension.ts:100-105](), [src/extension.ts:197-213](), [src/extension.ts:316-326](), [src/extension.ts:328-343](), [src/extension.ts:345-347]()

---

## State Management

The extension maintains two primary state containers that persist throughout its lifecycle:

### Parsed Documents Cache

```mermaid
graph LR
    ParsedDocs["parsedDocuments<br/>Map<string, parseoutput>"] -->|"key"| Uri["document.uri.toString()"]
    ParsedDocs -->|"value"| ParseOutput["afterparser.parseoutput"]
    
    ParseOutput --> Tokens["tokens: token[]"]
    ParseOutput --> Properties["properties:<br/>FountainStructureProperties"]
    ParseOutput --> TitleHtml["titleHtml: string"]
    ParseOutput --> ScriptHtml["scriptHtml: string"]
    
    LastUri["lastParsedUri: string"] -.->|"fallback lookup"| ParsedDocs
```

The `parsedDocuments` map at [src/extension.ts:215]() is the single source of truth for parsed document state:

- **Key**: Document URI as string
- **Value**: Complete parse output from `afterwriting-parser`
- **Lifecycle**: Entry added on parse, removed on document close
- **Access Pattern**: Direct lookup via URI or fallback via `lastParsedUri`

The `activeParsedDocument()` function at [src/extension.ts:218-226]() provides the active document's parse output:

```typescript
export function activeParsedDocument(): afterparser.parseoutput {
  var texteditor = getEditor(getActiveFountainDocument());
  if (texteditor) {
    return parsedDocuments.get(texteditor.document.uri.toString());
  } else {
    return parsedDocuments.get(lastParsedUri);
  }
}
```

**Sources:** [src/extension.ts:215-226]()

### Module-Level Singletons

| Variable | Type | Purpose | Initialization |
|----------|------|---------|----------------|
| `durationStatus` | `vscode.StatusBarItem` | Shows screenplay duration | [66]() during activation |
| `outlineViewProvider` | `FountainOutlineTreeDataProvider` | Outline tree data source | [42]() at module load |
| `charactersViewProvider` | `FountainCharacterTreeDataProvider` | Characters tree data source | [43]() at module load |
| `locationsViewProvider` | `FountainLocationTreeDataProvider` | Locations tree data source | [44]() at module load |
| `commandViewProvider` | `FountainCommandTreeDataProvider` | Commands tree data source | [45]() at module load |
| `diagnosticCollection` | `DiagnosticCollection` | Fountain diagnostics | [48]() at module load |
| `parsedDocuments` | `Map<string, parseoutput>` | Cached parse results | [215]() at module load |
| `lastParsedUri` | `string` | Last parsed document URI | [216]() at module load |

**Sources:** [src/extension.ts:41-50](), [src/extension.ts:215-216]()

---

## Special Registration: Typing Command

The extension optionally registers a `type` command handler to provide the parenthetical newline helper feature. This registration is special because:

1. Only one extension can register the `type` command
2. It's conditionally registered based on configuration
3. It requires conflict detection and graceful degradation

### Typing Command Registration Flow

```mermaid
graph TD
    RegisterTyping["registerTyping()"] --> TryBlock["try block"]
    
    TryBlock --> GetConfig["getFountainConfig(document)"]
    GetConfig --> CheckEnabled{"config.parenthetical_newline_helper<br/>== true"}
    
    CheckEnabled -->|"yes"| RegisterType["vscode.commands.registerCommand('type', handler)"]
    CheckEnabled -->|"no"| SkipReg["Skip registration"]
    
    RegisterType --> Success["Store in disposeTyping"]
    
    TryBlock -->|"exception"| CatchBlock["catch block"]
    CatchBlock --> ShowError["vscode.window.showInformationMessage<br/>'Conflict with another extension!'"]
    ShowError --> OfferLinks["Offer 'More details' and<br/>'View issue on vscode repo' options"]
    
    ConfigChangeEvent["onDidChangeConfiguration"] --> CheckAffects{"affectsConfiguration<br/>('parentheticalNewLineHelper')"}
    CheckAffects -->|"yes"| DisposeExisting["if (disposeTyping)<br/>disposeTyping.dispose()"]
    DisposeExisting --> RegisterTyping
```

The handler at [src/extension.ts:154-195]() intercepts newline characters and automatically advances the cursor past closing parentheses in parenthetical lines.

**Sources:** [src/extension.ts:154-195](), [src/extension.ts:205-213]()

---

## Document Parsing Lifecycle

The `parseDocument()` function at [src/extension.ts:246-314]() is the core processing unit invoked by multiple event handlers:

### Parse Document Flow

```mermaid
graph TD
    ParseDoc["parseDocument(document)"] --> StartTimer["t0 = performance.now()"]
    
    StartTimer --> ClearDecor["clearDecorations()"]
    
    ClearDecor --> GetPreviews["getPreviewsToUpdate(uri)"]
    
    GetPreviews --> CallParser["afterparser.parse(<br/>document.getText(),<br/>getFountainConfig(uri),<br/>previewsToUpdate.length > 0)"]
    
    CallParser --> UpdatePreviews{"previewsToUpdate.length<br/>> 0"}
    
    UpdatePreviews -->|"yes"| PostTitle["postMessage({ command: 'updateTitle' })"]
    PostTitle --> PostScript["postMessage({ command: 'updateScript' })"]
    PostScript --> UpdateDynamic{"preview.dynamic == true"}
    UpdateDynamic -->|"yes"| SetState["postMessage({ command: 'setstate' })"]
    SetState --> StoreParsed
    UpdateDynamic -->|"no"| StoreParsed
    
    UpdatePreviews -->|"no"| StoreParsed["parsedDocuments.set(uri, output)"]
    
    StoreParsed --> ProcessTitle["Process title_page tokens<br/>Extract font and titleKeys"]
    
    ProcessTitle --> UpdateViews["Update Tree Views<br/>outlineViewProvider.update()<br/>charactersViewProvider.update()<br/>locationsViewProvider.update()"]
    
    UpdateViews --> UpdateStatus["updateStatus(<br/>output.lengthAction,<br/>output.lengthDialogue)"]
    
    UpdateStatus --> ShowDecor["showDecorations(uri)"]
    
    ShowDecor --> EndTimer["t1 = performance.now()"]
    
    EndTimer --> Telemetry["Report telemetry<br/>(every 5th parse)"]
```

**Parse Triggers:**
- Document text change (typing)
- Active editor change
- Explicit command invocation

**Parse Output:**
- Updates `parsedDocuments` map
- Posts messages to preview webviews
- Updates tree view providers
- Updates status bar
- Updates editor decorations

**Sources:** [src/extension.ts:246-314]()

---

## Deactivation and Cleanup

The extension does not implement an explicit `deactivate()` function. Cleanup is handled automatically through VS Code's subscription pattern:

### Automatic Disposal Mechanism

```mermaid
graph TD
    Deactivate["Extension Deactivation"] --> DisposeContext["VS Code calls dispose() on all<br/>context.subscriptions entries"]
    
    DisposeContext --> DisposeCmds["Dispose all command registrations"]
    DisposeContext --> DisposeStatus["Dispose status bar item"]
    DisposeContext --> DisposeProviders["Dispose language providers"]
    DisposeContext --> DisposeListeners["Dispose event listeners<br/>(if pushed to subscriptions)"]
    
    Manual["Manual Cleanup"] --> CloseDoc["onDidCloseTextDocument handler"]
    CloseDoc --> RemoveCache["parsedDocuments.delete(uri)"]
    
    ConfigChange["Configuration Change"] --> DisposeTyping["if (disposeTyping)<br/>disposeTyping.dispose()"]
```

### Disposal Pattern

All resources that require cleanup are added to `context.subscriptions` during activation:

```typescript
context.subscriptions.push(resource)
```

When the extension deactivates, VS Code automatically calls `dispose()` on each subscription in reverse order.

### Explicit Cleanup Points

| Trigger | Cleanup Action | Location |
|---------|---------------|----------|
| Document closed | Remove from `parsedDocuments` | [345-347]() |
| Config change (typing) | Dispose `disposeTyping` | [208]() |
| Save event | Conditionally refresh panels | [328-343]() |

**Sources:** [src/extension.ts:67](), [src/extension.ts:208](), [src/extension.ts:345-347]()

---

## Summary

The BetterFountain extension lifecycle follows VS Code's standard activation pattern:

1. **Activation** triggered by language detection or command invocation
2. **Initialization** in `activate()` function registers all providers, commands, and event listeners
3. **Runtime** maintains state in `parsedDocuments` map and responds to document/configuration events
4. **Deactivation** handled automatically through subscription disposal pattern

The architecture ensures that all components are initialized in a specific order, with language providers registered before initial parsing, and webview serializers registered last to enable restoration of previously open panels.

**Sources:** [package.json:39-49](), [src/extension.ts:55-347]()

---

# Page: Command System

# Command System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- package.json
- src/extension.ts
- src/utils.ts

</details>



The Command System manages all user-invocable operations in BetterFountain. It handles command registration, keybinding assignments, and routing commands to their implementations. This system integrates with VS Code's command palette, keyboard shortcuts, and UI menus.

For information about how commands are triggered by user actions and document events, see [Event Handling](#2.3). For details on extension initialization and command registration during startup, see [Extension Activation and Lifecycle](#2.1).

---

## Command Architecture

The command system follows VS Code's contribution model, with three distinct layers: declaration, registration, and implementation.

```mermaid
graph TB
    subgraph "Declaration Layer"
        PackageJson["package.json<br/>Commands Contribution"]
        Keybindings["package.json<br/>Keybindings Contribution"]
        Menus["package.json<br/>Menus Contribution"]
    end
    
    subgraph "Registration Layer"
        Activate["extension.ts activate()"]
        CommandRegistry["vscode.commands.registerCommand()"]
    end
    
    subgraph "Implementation Layer"
        ExtensionHandlers["extension.ts<br/>Inline Handlers"]
        CommandsModule["commands.ts<br/>Command Implementations"]
        UtilsModule["utils.ts<br/>Scene Numbering"]
        ProviderModules["Provider Modules<br/>Preview, Statistics, etc."]
    end
    
    subgraph "Invocation Sources"
        CommandPalette["Command Palette<br/>F1 / Ctrl+Shift+P"]
        KeyboardShortcuts["Keyboard Shortcuts"]
        UIElements["UI Menus & Buttons"]
        ContextMenus["Context Menus"]
    end
    
    PackageJson --> Activate
    Keybindings --> KeyboardShortcuts
    Menus --> UIElements
    
    CommandPalette --> CommandRegistry
    KeyboardShortcuts --> CommandRegistry
    UIElements --> CommandRegistry
    ContextMenus --> CommandRegistry
    
    Activate --> CommandRegistry
    
    CommandRegistry --> ExtensionHandlers
    CommandRegistry --> CommandsModule
    CommandRegistry --> UtilsModule
    CommandRegistry --> ProviderModules
```

**Sources:** [package.json:322-446](), [src/extension.ts:55-151]()

---

## Command Registry

BetterFountain registers 17 commands during extension activation. Each command is declared in `package.json` and registered programmatically in the `activate()` function.

### Complete Command List

| Command ID | Title | Category | Default Keybinding | Implementation Location |
|------------|-------|----------|-------------------|------------------------|
| `fountain.livepreview` | Show screenplay live preview (Dynamic switching) | Fountain | Ctrl+Shift+V | [src/extension.ts:70-73]() |
| `fountain.livepreviewstatic` | Show screenplay live preview (For the current document only) | Fountain | None | [src/extension.ts:74-77]() |
| `fountain.pdfpreview` | Show screenplay PDF Preview (not real-time) | Fountain | Ctrl+Shift+V+P | [src/extension.ts:78]() |
| `fountain.statistics` | Calculate screenplay statistics | Fountain | None | [src/extension.ts:79]() |
| `fountain.jumpto` | Jump to line | Fountain | None (palette hidden) | [src/extension.ts:80]() |
| `fountain.exportpdf` | Export screenplay PDF | Fountain | Ctrl+Shift+B | [src/extension.ts:81]() |
| `fountain.exportpdfdebug` | Export screenplay PDF with default name and open it | Fountain | F5 | [src/extension.ts:82]() |
| `fountain.exportpdfcustom` | Export screenplay PDF with highlighted characters | Fountain | None | [src/extension.ts:83]() |
| `fountain.exportpdfchanges` | Export screenplay PDF with highlighted changes | Fountain | None | [src/extension.ts:84]() |
| `fountain.exporthtml` | Export screenplay HTML | Fountain | None | [src/extension.ts:85]() |
| `fountain.overwriteSceneNumbers` | Number all scenes (overwrites existing scene numbers) | Fountain | None | [src/extension.ts:86]() |
| `fountain.updateSceneNumbers` | Number all scenes (keep existing scene numbers, insert missing ones) | Fountain | None | [src/extension.ts:87]() |
| `fountain.outline.visibleitems` | Change items visible in the outline | Fountain | None | [src/extension.ts:90]() |
| `fountain.outline.reveal` | Reveal cursor position | Fountain | None | [src/extension.ts:91-94]() |
| `fountain.debugtokens` | Debug parsed output | Fountain | None | [src/extension.ts:96]() |
| `fountain.shiftScenesUp` | Shift Scenes Up | Fountain | Alt+Up | [src/extension.ts:97]() |
| `fountain.shiftScenesDown` | Shift Scenes Down | Fountain | Alt+Down | [src/extension.ts:98]() |

**Sources:** [package.json:322-408](), [src/extension.ts:69-98]()

---

## Command Declaration

Commands are declared in the `contributes.commands` section of `package.json`. Each declaration specifies metadata that VS Code uses for UI presentation.

### Declaration Schema

```mermaid
graph LR
    Command["Command Declaration"]
    Command --> CommandId["command<br/>Unique identifier"]
    Command --> Title["title<br/>Display text"]
    Command --> Category["category<br/>Grouping label"]
    Command --> Icon["icon (optional)<br/>Codicon reference"]
    
    Example["Example:<br/>fountain.outline.reveal"]
    Example --> ExId["command:<br/>'fountain.outline.reveal'"]
    Example --> ExTitle["title:<br/>'Reveal cursor position'"]
    Example --> ExCat["category:<br/>'Fountain'"]
    Example --> ExIcon["icon:<br/>'$(remote)'"]
```

All commands use the `fountain.` namespace prefix and most are categorized under "Fountain" in the command palette. The icon property uses VS Code's Codicon library (e.g., `$(eye)`, `$(remote)`).

**Sources:** [package.json:322-408]()

---

## Command Registration Flow

During extension activation, commands are registered synchronously in the `activate()` function. The registration process connects command IDs to their handler functions and adds them to the extension's subscription list for proper cleanup.

```mermaid
sequenceDiagram
    participant VSCode as "VS Code Extension Host"
    participant Activate as "extension.ts activate()"
    participant Registry as "vscode.commands"
    participant Context as "ExtensionContext.subscriptions"
    
    Note over VSCode,Context: Extension Activation
    VSCode->>Activate: activate(context)
    
    Note over Activate,Context: Command Registration Loop
    loop For each command
        Activate->>Registry: registerCommand(id, handler)
        Registry-->>Activate: Disposable
        Activate->>Context: subscriptions.push(disposable)
    end
    
    Note over Activate,Context: Command Ready for Use
    VSCode->>Registry: User invokes command
    Registry->>Activate: Execute handler function
    Activate-->>VSCode: Command result
    
    Note over VSCode,Context: Extension Deactivation
    VSCode->>Context: Dispose all subscriptions
    Context->>Registry: Unregister commands
```

**Sources:** [src/extension.ts:55-98]()

---

## Command Implementation Patterns

Commands are implemented across multiple modules using three distinct patterns.

### Pattern 1: Inline Anonymous Functions

Preview and statistics commands use inline arrow functions that directly call provider factory functions:

```mermaid
graph LR
    RegisterCmd["vscode.commands.registerCommand()"]
    RegisterCmd --> InlineArrow["Arrow Function<br/>() => createPreviewPanel(...)"]
    InlineArrow --> ProviderFunc["createPreviewPanel()<br/>From providers/Preview"]
```

Examples:
- `fountain.livepreview` → `createPreviewPanel(editor, true)` [src/extension.ts:70-73]()
- `fountain.pdfpreview` → `createPdfPreviewPanel()` [src/extension.ts:78]()
- `fountain.statistics` → `createStatisticsPanel()` [src/extension.ts:79]()

### Pattern 2: Direct Function References

Commands that require no additional context pass function references directly:

```mermaid
graph LR
    RegisterCmd["vscode.commands.registerCommand()"]
    RegisterCmd --> FuncRef["Function Reference"]
    FuncRef --> CommandsModule["commands.ts exports"]
    FuncRef --> UtilsModule["utils.ts exports"]
```

Examples:
- `fountain.jumpto` → `commands.jumpTo` [src/extension.ts:80]()
- `fountain.exportpdf` → `commands.exportPdf` [src/extension.ts:81]()
- `fountain.exporthtml` → `exportHtml` from providers/StaticHtml [src/extension.ts:85]()
- `fountain.overwriteSceneNumbers` → `overwriteSceneNumbers` from utils [src/extension.ts:86]()

### Pattern 3: Async Functions with Parameters

Export commands use async arrow functions to pass specific parameter combinations:

```mermaid
graph LR
    RegisterCmd["vscode.commands.registerCommand()"]
    RegisterCmd --> AsyncArrow["Async Arrow Function<br/>async () => func(params...)"]
    AsyncArrow --> ExportPdf["commands.exportPdf()<br/>With varying parameters"]
```

Examples:
- `fountain.exportpdfdebug` → `async () => commands.exportPdf(false, true)` [src/extension.ts:82]()
- `fountain.exportpdfcustom` → `async () => commands.exportPdf(true, false, true)` [src/extension.ts:83]()
- `fountain.exportpdfchanges` → `async () => commands.exportPdf(true, false, false, true)` [src/extension.ts:84]()

**Sources:** [src/extension.ts:70-98]()

---

## Command Categories

Commands are organized into six functional categories based on their purpose.

### Preview Commands

Control live HTML preview and PDF preview panels:

| Command | Behavior | Implementation |
|---------|----------|----------------|
| `fountain.livepreview` | Create/show dynamic preview that follows active editor | [src/providers/Preview.ts]() via `createPreviewPanel(editor, true)` |
| `fountain.livepreviewstatic` | Create/show static preview locked to current document | [src/providers/Preview.ts]() via `createPreviewPanel(editor, false)` |
| `fountain.pdfpreview` | Generate and display PDF preview panel | [src/providers/PdfPreview.ts]() via `createPdfPreviewPanel()` |

### Export Commands

Generate PDF and HTML files from fountain documents:

| Command | Behavior | Implementation |
|---------|----------|----------------|
| `fountain.exportpdf` | Export PDF with user-selected filename | [src/commands.ts]() `exportPdf()` |
| `fountain.exportpdfdebug` | Export PDF with auto-generated name and open immediately | [src/commands.ts]() `exportPdf(false, true)` |
| `fountain.exportpdfcustom` | Export PDF with character highlighting | [src/commands.ts]() `exportPdf(true, false, true)` |
| `fountain.exportpdfchanges` | Export PDF with change tracking highlights | [src/commands.ts]() `exportPdf(true, false, false, true)` |
| `fountain.exporthtml` | Export static HTML file | [src/providers/StaticHtml.ts]() `exportHtml()` |

### Scene Management Commands

Manipulate scene numbers and scene ordering:

| Command | Behavior | Implementation |
|---------|----------|----------------|
| `fountain.overwriteSceneNumbers` | Clear all scene numbers and regenerate from scratch | [src/utils.ts:205-213]() `overwriteSceneNumbers()` |
| `fountain.updateSceneNumbers` | Fill in missing scene numbers, preserve existing | [src/utils.ts:215-219]() `updateSceneNumbers()` |
| `fountain.shiftScenesUp` | Move selected scene(s) up one position | [src/commands.ts]() `shiftScenesUpDn(-1)` |
| `fountain.shiftScenesDown` | Move selected scene(s) down one position | [src/commands.ts]() `shiftScenesUpDn(1)` |

### Outline Commands

Control outline tree view visibility and navigation:

| Command | Behavior | Implementation |
|---------|----------|----------------|
| `fountain.outline.visibleitems` | Show dialog to toggle outline item types | [src/commands.ts]() `visibleItems()` |
| `fountain.outline.reveal` | Scroll outline to current cursor position | [src/extension.ts:91-94]() calls `outlineViewProvider.reveal()` |

### Analysis Commands

Display document analysis and statistics:

| Command | Behavior | Implementation |
|---------|----------|----------------|
| `fountain.statistics` | Open statistics webview panel | [src/providers/Statistics.ts]() `createStatisticsPanel()` |

### Debug Commands

Developer tools for inspecting parsed document structure:

| Command | Behavior | Implementation |
|---------|----------|----------------|
| `fountain.debugtokens` | Show parsed token stream in new document | [src/commands.ts]() `debugTokens()` |
| `fountain.jumpto` | Internal navigation command (hidden from palette) | [src/commands.ts]() `jumpTo()` |

**Sources:** [package.json:322-408](), [src/extension.ts:70-98]()

---

## Keybindings

Six commands have default keyboard shortcuts assigned. Keybindings are platform-aware, using different modifiers for Windows/Linux versus macOS.

### Keybinding Configuration

```mermaid
graph TB
    subgraph "Keybinding Schema"
        Binding["Keybinding Entry"]
        Binding --> BindCommand["command:<br/>Command ID"]
        Binding --> BindKey["key:<br/>Windows/Linux shortcut"]
        Binding --> BindMac["mac:<br/>macOS shortcut"]
        Binding --> BindWhen["when:<br/>Context condition"]
    end
    
    subgraph "Context Condition"
        When["when: editorLangId == fountain"]
        When --> OnlyFountain["Shortcut only active<br/>in Fountain documents"]
    end
    
    subgraph "Examples"
        Ex1["fountain.livepreview"]
        Ex1 --> Ex1Key["key: ctrl+shift+v"]
        Ex1 --> Ex1Mac["mac: cmd+shift+v"]
        
        Ex2["fountain.exportpdf"]
        Ex2 --> Ex2Key["key: ctrl+shift+b"]
        Ex2 --> Ex2Mac["mac: cmd+shift+b"]
    end
```

### Registered Keybindings

| Command | Windows/Linux | macOS | Purpose |
|---------|---------------|-------|---------|
| `fountain.livepreview` | Ctrl+Shift+V | Cmd+Shift+V | Toggle live preview |
| `fountain.pdfpreview` | Ctrl+Shift+V+P | Cmd+Shift+V+P | Show PDF preview |
| `fountain.exportpdf` | Ctrl+Shift+B | Cmd+Shift+B | Export to PDF |
| `fountain.exportpdfdebug` | F5 | F5 | Quick export and open |
| `fountain.shiftScenesUp` | Alt+Up | Alt+Up | Move scene up |
| `fountain.shiftScenesDown` | Alt+Down | Alt+Down | Move scene down |

All keybindings include the context restriction `"when": "editorLangId == fountain"`, ensuring they only activate when editing Fountain documents.

**Sources:** [package.json:410-446]()

---

## Menu Integration

Commands are integrated into VS Code's UI through menu contributions. Currently, BetterFountain adds commands to the outline view's title bar.

### Outline View Title Menu

Two commands appear as toolbar buttons in the fountain-outline tree view:

```mermaid
graph LR
    OutlineView["fountain-outline<br/>Tree View"]
    OutlineView --> TitleBar["View Title Bar"]
    
    TitleBar --> VisibleItems["fountain.outline.visibleitems<br/>Icon: $(eye)<br/>Group: navigation@1"]
    TitleBar --> Reveal["fountain.outline.reveal<br/>Icon: $(remote)<br/>Group: navigation@2"]
    
    VisibleItems --> VisDialog["Shows item visibility dialog"]
    Reveal --> RevealAction["Scrolls to cursor position"]
```

Menu entries are defined in `package.json`:

```
"view/title": [
  {
    "command": "fountain.outline.visibleitems",
    "group": "navigation@1",
    "when": "view == fountain-outline"
  },
  {
    "command": "fountain.outline.reveal",
    "group": "navigation@2",
    "when": "view == fountain-outline"
  }
]
```

The `@1` and `@2` suffixes control button ordering (lower numbers appear first). The `when` clause ensures buttons only appear in the fountain-outline view.

### Command Palette Filtering

The `fountain.jumpto` command is explicitly hidden from the command palette:

```
"commandPalette": [
  {
    "command": "fountain.jumpto",
    "when": "false"
  }
]
```

This command is internal-only, invoked programmatically by webview panels for navigation.

**Sources:** [package.json:94-112]()

---

## Command Handler Implementation

Command handlers reside in three primary modules: `src/commands.ts`, `src/utils.ts`, and various provider modules.

### src/commands.ts Exports

The commands module contains complex command implementations that don't belong in utils or providers:

```mermaid
graph TB
    CommandsModule["src/commands.ts"]
    
    CommandsModule --> ExportPdf["exportPdf()<br/>PDF export with options"]
    CommandsModule --> JumpTo["jumpTo()<br/>Navigate to line number"]
    CommandsModule --> VisibleItems["visibleItems()<br/>Outline visibility dialog"]
    CommandsModule --> DebugTokens["debugTokens()<br/>Show parsed tokens"]
    CommandsModule --> ShiftScenes["shiftScenesUpDn()<br/>Scene reordering"]
    
    ExportPdf --> PdfMaker["pdfmaker.ts"]
    VisibleItems --> UIPersis["FountainUIPersistence"]
    ShiftScenes --> UtilsShift["utils.ts shiftScenes()"]
```

**Sources:** [src/extension.ts:21]()

### Scene Numbering in utils.ts

Scene numbering commands are implemented in `utils.ts` because they're utility functions that manipulate document text directly:

- `overwriteSceneNumbers()` [src/utils.ts:205-213](): Clears existing numbers and regenerates
- `updateSceneNumbers()` [src/utils.ts:215-219](): Fills gaps while preserving existing numbers
- Supporting functions:
  - `clearSceneNumbers()` [src/utils.ts:221-225](): Regex-based removal
  - `writeSceneNumbers()` [src/utils.ts:228-260](): Number generation and insertion

**Sources:** [src/utils.ts:205-260]()

### Provider Command Handlers

Provider modules export factory functions that commands call to create webview panels:

| Provider Module | Exported Function | Creates |
|----------------|-------------------|---------|
| `src/providers/Preview.ts` | `createPreviewPanel(editor, dynamic)` | Live HTML preview panel |
| `src/providers/PdfPreview.ts` | `createPdfPreviewPanel()` | PDF preview panel |
| `src/providers/Statistics.ts` | `createStatisticsPanel()` | Statistics webview |
| `src/providers/StaticHtml.ts` | `exportHtml()` | HTML export file |

**Sources:** [src/extension.ts:13-20]()

---

## Command Execution Context

Commands execute with access to VS Code's API and extension state through closures and module imports.

### Available Context

```mermaid
graph TB
    Handler["Command Handler Function"]
    
    Handler --> VSCodeAPI["vscode API<br/>window, workspace, commands"]
    Handler --> ExtState["Extension State<br/>parsedDocuments Map"]
    Handler --> Config["getFountainConfig()<br/>User settings"]
    Handler --> Providers["Provider Instances<br/>outlineViewProvider, etc."]
    Handler --> Utils["Utility Functions<br/>getActiveFountainDocument(), etc."]
    
    VSCodeAPI --> Editor["Active Text Editor"]
    VSCodeAPI --> Document["Text Documents"]
    ExtState --> ParsedDoc["Parsed Document Output"]
    Config --> FountainCfg["FountainConfig object"]
```

Most commands retrieve context using utility functions:
- `getActiveFountainDocument()`: Returns URI of relevant Fountain document [src/utils.ts:13-30]()
- `getEditor(uri)`: Returns TextEditor for document [src/utils.ts:36-44]()
- `activeParsedDocument()`: Returns parsed output for active document [src/extension.ts:218-226]()
- `getFountainConfig(uri)`: Returns configuration for document [src/configloader.ts]()

**Sources:** [src/extension.ts:218-226](), [src/utils.ts:13-44]()

---

## Automatic Command Execution

Some commands execute automatically in response to document events, triggered by configuration settings.

### Save-Triggered Commands

```mermaid
sequenceDiagram
    participant User
    participant VSCode as "VS Code"
    participant Event as "onWillSaveTextDocument"
    participant Config as "getFountainConfig()"
    participant Cmd as "Command Handler"
    
    User->>VSCode: Save document (Ctrl+S)
    VSCode->>Event: Fire event
    Event->>Config: Get settings
    
    alt number_scenes_on_save == true
        Event->>Cmd: overwriteSceneNumbers()
        Cmd-->>Event: Scene numbers updated
    end
    
    Note over VSCode,Cmd: Document saved
    
    VSCode->>Event: onDidSaveTextDocument
    Event->>Config: Get settings
    
    alt refresh_stats_on_save == true
        Event->>Cmd: refreshStatsPanel()
    end
    
    alt refresh_pdfpreview_on_save == true
        Event->>Cmd: refreshPdfPanel()
    end
```

Configuration flags that trigger commands on save:
- `fountain.general.numberScenesOnSave` → `overwriteSceneNumbers()` [src/extension.ts:100-105]()
- `fountain.general.refreshStatisticsOnSave` → `refreshStatsPanel()` [src/extension.ts:331-336]()
- `fountain.general.refreshPdfPreviewOnSave` → `refreshPdfPanel()` [src/extension.ts:337-342]()

**Sources:** [src/extension.ts:100-105](), [src/extension.ts:328-343]()

---

## Special Command: Type Interceptor

The `type` command is a special VS Code command that BetterFountain optionally registers to intercept typing events for the parenthetical newline helper feature.

### Type Command Registration

```mermaid
graph TB
    Config["fountain.general.parentheticalNewLineHelper"]
    Config -->|true| Register["registerTyping()"]
    Config -->|false| NoRegister["Do not register"]
    
    Register --> Intercept["vscode.commands.registerCommand('type', handler)"]
    Intercept --> Check["Check if at end of parenthetical"]
    Check -->|Yes| MovePos["Move cursor to line end"]
    Check -->|No| PassThrough["default:type"]
    MovePos --> PassThrough
    
    Conflict["Extension Conflict"] -->|"Multiple extensions<br/>register 'type'"| Error["Show warning message"]
    Error --> Disable["Suggest disabling setting"]
```

The type interceptor enables automatic cursor positioning when pressing Enter at the end of a parenthetical. Due to VS Code limitations, only one extension can register the `type` command, so conflicts are handled gracefully with a user warning [src/extension.ts:179-194]().

**Sources:** [src/extension.ts:154-195](), [src/extension.ts:205-213]()

---

## Telemetry

Commands report usage telemetry when executed, helping track feature adoption and usage patterns.

### Telemetry Points

Each command that reports telemetry calls `telemetry.reportTelemetry()` with a string identifier:

```
telemetry.reportTelemetry("command:fountain.livepreview");
```

Commands with explicit telemetry reporting:
- `fountain.livepreview` [src/extension.ts:72]()
- `fountain.livepreviewstatic` [src/extension.ts:76]()
- `fountain.outline.reveal` [src/extension.ts:93]()
- `fountain.overwriteSceneNumbers` [src/utils.ts:206]()
- `fountain.updateSceneNumbers` [src/utils.ts:216]()

**Sources:** [src/extension.ts:72](), [src/extension.ts:76](), [src/extension.ts:93](), [src/utils.ts:206](), [src/utils.ts:216]()

---

# Page: Event Handling

# Event Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/extension.ts
- src/utils.ts

</details>



## Purpose and Scope

This document describes how the BetterFountain extension responds to VS Code events, including document changes, saves, editor switches, and configuration updates. The event handling system coordinates parsing operations, UI updates, and state management across the extension.

For information about command registration and execution, see [Command System](#2.2). For details on document parsing triggered by these events, see [Parser Implementation](#3.1). For state persistence, see [State Management](#3.3).

## Event Registration Overview

The extension registers six distinct event listeners during activation. These listeners intercept VS Code lifecycle events and coordinate responses across multiple subsystems.

| Event Type | Handler Registration | Primary Function | Configuration-Dependent |
|------------|---------------------|------------------|------------------------|
| `onDidChangeTextDocument` | `vscode.workspace` | Parse document, update versions | No |
| `onDidChangeActiveTextEditor` | `vscode.window` | Parse newly active document | No |
| `onWillSaveTextDocument` | `vscode.workspace` | Conditionally number scenes | Yes (`number_scenes_on_save`) |
| `onDidSaveTextDocument` | `vscode.workspace` | Refresh stats and PDF panels | Yes (`refresh_*_on_save`) |
| `onDidCloseTextDocument` | `vscode.workspace` | Clean up cached parse data | No |
| `onDidChangeConfiguration` | `vscode.workspace` | Re-register typing helper | Yes (`parentheticalNewLineHelper`) |

**Sources:** [src/extension.ts:197-347]()

### Event Listener Registration Diagram

```mermaid
graph TB
    Activate["activate(context)"]
    
    OnTextChange["vscode.workspace.onDidChangeTextDocument"]
    OnActiveChange["vscode.window.onDidChangeActiveTextEditor"]
    OnWillSave["vscode.workspace.onWillSaveTextDocument"]
    OnDidSave["vscode.workspace.onDidSaveTextDocument"]
    OnClose["vscode.workspace.onDidCloseTextDocument"]
    OnConfig["vscode.workspace.onDidChangeConfiguration"]
    
    ParseDoc["parseDocument(document)"]
    UpdateVersions["updateDocumentVersionPdfPreview()<br/>updateDocumentVersionStats()"]
    OverwriteScenes["overwriteSceneNumbers()"]
    RefreshPanels["refreshStatsPanel()<br/>refreshPdfPanel()"]
    Cleanup["parsedDocuments.delete(uri)"]
    ReregisterTyping["registerTyping()"]
    
    Activate --> OnTextChange
    Activate --> OnActiveChange
    Activate --> OnWillSave
    Activate --> OnDidSave
    Activate --> OnClose
    Activate --> OnConfig
    
    OnTextChange --> ParseDoc
    OnTextChange --> UpdateVersions
    OnActiveChange --> ParseDoc
    OnWillSave --> OverwriteScenes
    OnDidSave --> RefreshPanels
    OnClose --> Cleanup
    OnConfig --> ReregisterTyping
```

**Sources:** [src/extension.ts:55-151](), [src/extension.ts:197-347]()

## Document Change Events

### Text Document Changes (`onDidChangeTextDocument`)

The `onDidChangeTextDocument` event fires whenever the user types or edits a Fountain document. This is the highest-frequency event in the extension.

**Handler Implementation:**

```
vscode.workspace.onDidChangeTextDocument(change => {
  if (change.document.languageId == "fountain") {
    parseDocument(change.document);
    updateDocumentVersionPdfPreview(change.document.uri, change.document.version);
    updateDocumentVersionStats(change.document.uri, change.document.version);
  }
});
```

This event handler performs three operations:

1. **Re-parsing:** Calls `parseDocument()` to regenerate the token stream and update the `parsedDocuments` map
2. **PDF Preview Version Update:** Tracks document version for PDF preview panels to avoid redundant regeneration
3. **Statistics Version Update:** Tracks document version for statistics panels to optimize recalculation

The language ID check ensures that the handler only processes Fountain documents, ignoring changes to other file types.

**Sources:** [src/extension.ts:197-203]()

### Active Editor Changes (`onDidChangeActiveTextEditor`)

When the user switches between editor tabs or focuses a different editor, the `onDidChangeActiveTextEditor` event fires. This ensures that UI components reflect the currently active document.

**Handler Implementation:**

```
vscode.window.onDidChangeActiveTextEditor(change => {
  if (change == undefined || change.document == undefined) return;
  if (change.document.languageId == "fountain") {
    parseDocument(change.document);
  }
})
```

The handler validates that the editor change event contains a valid document and checks the language ID before triggering a parse. This ensures that:
- The `parsedDocuments` map contains data for the newly active document
- UI providers (outline, characters, locations) receive updated data
- Status bar items display information for the correct document

**Sources:** [src/extension.ts:316-326]()

### Document Close (`onDidCloseTextDocument`)

When a Fountain document is closed, the `onDidCloseTextDocument` event fires. This provides an opportunity to clean up resources.

**Handler Implementation:**

```
vscode.workspace.onDidCloseTextDocument(e => {
  parsedDocuments.delete(e.uri.toString());
});
```

The handler removes the closed document's parsed data from the `parsedDocuments` map, freeing memory. This is essential for long editing sessions with many documents.

**Sources:** [src/extension.ts:345-347]()

## Save Events

### Pre-Save Actions (`onWillSaveTextDocument`)

The `onWillSaveTextDocument` event fires immediately before a document is saved, allowing the extension to modify the document content.

**Handler Implementation:**

```
vscode.workspace.onWillSaveTextDocument(e => {
  const config = getFountainConfig(e.document.uri);
  if (config.number_scenes_on_save === true) {
    overwriteSceneNumbers();
  }
});
```

**Conditional Behavior:**
- If `fountain.general.number_scenes_on_save` is enabled, the handler calls `overwriteSceneNumbers()`
- This function regenerates scene numbers throughout the document using the configured numbering schema
- The scene numbering operation completes before the save operation proceeds

**Use Case:** Automatic scene numbering ensures that scene numbers remain consistent even when scenes are added, removed, or reordered during editing.

**Sources:** [src/extension.ts:100-105](), [src/utils.ts:205-260]()

### Post-Save Actions (`onDidSaveTextDocument`)

The `onDidSaveTextDocument` event fires after a document save completes. This event is used to refresh expensive operations that should not run on every keystroke.

**Handler Implementation:**

```
vscode.workspace.onDidSaveTextDocument(e => {
  if (e.languageId != "fountain") return;
  let config = getFountainConfig(e.uri);
  if (config.refresh_stats_on_save) {
    let statsPanel = getStatisticsPanels(e.uri);
    for (const sp of statsPanel) {
      refreshStatsPanel(sp.panel, e, config);
    }
  }
  if (config.refresh_pdfpreview_on_save) {
    let pdfPanels = getPdfPreviewPanels(e.uri);
    for (const pp of pdfPanels) {
      refreshPdfPanel(pp.panel, e, config);
    }
  }
});
```

**Conditional Refresh Operations:**

| Configuration Setting | Action | Panel Type | Operation |
|----------------------|--------|------------|-----------|
| `refresh_stats_on_save` | Refresh statistics | Statistics webview | Recalculate all statistics, regenerate charts |
| `refresh_pdfpreview_on_save` | Refresh PDF preview | PDF preview webview | Regenerate PDF, reload viewer |

The handler retrieves all panels associated with the saved document's URI and refreshes each one individually. This supports scenarios where multiple panels display the same document.

**Sources:** [src/extension.ts:328-343]()

## Configuration Change Events

The `onDidChangeConfiguration` event fires when VS Code settings change. The extension monitors specific configuration changes that require re-registration of handlers.

**Handler Implementation:**

```
vscode.workspace.onDidChangeConfiguration(change => {
  if (change.affectsConfiguration("fountain.general.parentheticalNewLineHelper")) {
    const config = getFountainConfig(getActiveFountainDocument());
    if (disposeTyping) disposeTyping.dispose();
    if (config.parenthetical_newline_helper) {
      registerTyping();
    }
  }
})
```

**Tracked Configuration Changes:**

The handler specifically monitors the `fountain.general.parentheticalNewLineHelper` setting, which controls whether the extension intercepts the `type` command to provide smart newline behavior after parentheticals.

**Re-registration Logic:**
1. Dispose of the existing `type` command registration if present
2. Check the new configuration value
3. Re-register the `type` command if the feature is enabled

This pattern allows the user to enable or disable the parenthetical helper without reloading the window.

**Sources:** [src/extension.ts:205-213](), [src/extension.ts:154-195]()

## Event Processing Pipeline

The following diagram shows how events flow through the extension's processing pipeline and which subsystems they affect.

```mermaid
sequenceDiagram
    participant User
    participant VSCode["VS Code Event System"]
    participant EventHandler["Event Handlers<br/>(extension.ts)"]
    participant Parser["parseDocument()"]
    participant State["parsedDocuments Map"]
    participant UI["UI Components"]
    
    Note over User,UI: Text Edit Flow
    User->>VSCode: Edit fountain document
    VSCode->>EventHandler: onDidChangeTextDocument
    EventHandler->>Parser: parseDocument(document)
    Parser->>State: Update parsedDocuments.set(uri, output)
    EventHandler->>UI: updateDocumentVersionPdfPreview()
    EventHandler->>UI: updateDocumentVersionStats()
    Parser->>UI: Update previews via postMessage()
    Parser->>UI: outlineViewProvider.update()
    Parser->>UI: charactersViewProvider.update()
    Parser->>UI: locationsViewProvider.update()
    Parser->>UI: updateStatus(lengthAction, lengthDialogue)
    
    Note over User,UI: Editor Switch Flow
    User->>VSCode: Switch to different fountain tab
    VSCode->>EventHandler: onDidChangeActiveTextEditor
    EventHandler->>Parser: parseDocument(newDocument)
    Parser->>State: Ensure parsedDocuments has entry
    Parser->>UI: Update all UI providers
    
    Note over User,UI: Save Flow (Pre)
    User->>VSCode: Save document (Ctrl+S)
    VSCode->>EventHandler: onWillSaveTextDocument
    EventHandler->>EventHandler: Check config.number_scenes_on_save
    alt Scene numbering enabled
        EventHandler->>Parser: overwriteSceneNumbers()
        Parser->>VSCode: Modify document before save
    end
    
    Note over User,UI: Save Flow (Post)
    VSCode->>EventHandler: onDidSaveTextDocument
    EventHandler->>EventHandler: Check config.refresh_*_on_save
    alt Refresh stats enabled
        EventHandler->>UI: refreshStatsPanel()
    end
    alt Refresh PDF enabled
        EventHandler->>UI: refreshPdfPanel()
    end
```

**Sources:** [src/extension.ts:197-347](), [src/extension.ts:246-314]()

## Core Processing Function: `parseDocument()`

The `parseDocument()` function serves as the central processing bottleneck for all document-related events. Nearly all event handlers ultimately invoke this function.

### Function Responsibilities

```mermaid
graph TB
    ParseDoc["parseDocument(document)"]
    
    ClearDec["clearDecorations()"]
    ParseCall["afterparser.parse()"]
    UpdatePreviews["Update webview previews"]
    UpdateState["Update parsedDocuments Map"]
    ProcessTitle["Process title page tokens"]
    UpdateProviders["Update tree view providers"]
    UpdateStatus["updateStatus()"]
    ShowDec["showDecorations()"]
    
    ParseDoc --> ClearDec
    ParseDoc --> ParseCall
    ParseDoc --> UpdatePreviews
    ParseDoc --> UpdateState
    ParseDoc --> ProcessTitle
    ParseDoc --> UpdateProviders
    ParseDoc --> UpdateStatus
    ParseDoc --> ShowDec
    
    UpdatePreviews --> PostTitle["postMessage('updateTitle')"]
    UpdatePreviews --> PostScript["postMessage('updateScript')"]
    UpdatePreviews --> PostFont["postMessage('updateFont')"]
    
    UpdateProviders --> OutlineUpdate["outlineViewProvider.update()"]
    UpdateProviders --> CharUpdate["charactersViewProvider.update()"]
    UpdateProviders --> LocUpdate["locationsViewProvider.update()"]
```

**Sources:** [src/extension.ts:246-314]()

### Performance Optimization

The function includes telemetry tracking to monitor parse performance:

```
let t0 = performance.now()
// ... parsing operations ...
let t1 = performance.now()
let parseTime = t1 - t0;
if (parseTelemetryLimiter == parseTelemetryFrequency) {
  telemetry.reportTelemetry("afterparser.parsing", undefined, 
    { linecount: document.lineCount, parseduration: parseTime });
}
```

Telemetry is rate-limited to avoid excessive reporting (every 5th parse by default).

**Sources:** [src/extension.ts:243-313]()

## State Synchronization Across Events

Multiple event handlers interact with shared state structures. The following table summarizes state access patterns:

| State Structure | Read Access | Write Access | Cleanup |
|----------------|-------------|--------------|---------|
| `parsedDocuments` | `onDidChangeTextDocument`, `onDidChangeActiveTextEditor` | `parseDocument()` | `onDidCloseTextDocument` |
| `lastParsedUri` | `activeParsedDocument()` | `parseDocument()` | N/A |
| `durationStatus` | N/A | `updateStatus()` via `parseDocument()` | N/A |
| UI Provider state | All parse-triggering events | `*.update()` methods | N/A |

### Thread Safety and Synchronization

VS Code's extension host runs on a single thread, so no explicit locking is required. However, events can fire in rapid succession:

1. **Text change events** fire on every keystroke
2. **Active editor changes** can occur during text changes
3. **Save events** trigger while text changes are pending

The extension relies on VS Code's event serialization to ensure handlers execute sequentially. The `parseDocument()` function is **not** reentrant and depends on this serialization for consistency.

**Sources:** [src/extension.ts:215-226](), [src/extension.ts:246-314]()

## Version Tracking for Preview Panels

The `onDidChangeTextDocument` handler updates version numbers for PDF preview and statistics panels. This prevents redundant regeneration when multiple change events fire rapidly.

### Version Update Functions

```mermaid
graph LR
    OnChange["onDidChangeTextDocument"]
    UpdatePdfVer["updateDocumentVersionPdfPreview(uri, version)"]
    UpdateStatsVer["updateDocumentVersionStats(uri, version)"]
    
    PdfPanels[("PDF Preview Panels<br/>Map URI → Panel")]
    StatsPanels[("Statistics Panels<br/>Map URI → Panel")]
    
    OnChange --> UpdatePdfVer
    OnChange --> UpdateStatsVer
    
    UpdatePdfVer --> PdfPanels
    UpdateStatsVer --> StatsPanels
    
    PdfPanels -.->|Version check on refresh| RefreshPdf["refreshPdfPanel()"]
    StatsPanels -.->|Version check on refresh| RefreshStats["refreshStatsPanel()"]
```

These version numbers are used during the save event handlers to determine whether the panel content needs regeneration. If the document version matches the panel's cached version, the refresh is skipped.

**Sources:** [src/extension.ts:197-203](), [src/providers/PdfPreview.ts](), [src/providers/Statistics.ts]()

## Event Handler Summary

The complete event handling system coordinates six event types to maintain consistency across the extension:

1. **`onDidChangeTextDocument`**: Triggers re-parsing and version tracking on every edit
2. **`onDidChangeActiveTextEditor`**: Ensures UI reflects the active document when switching tabs
3. **`onWillSaveTextDocument`**: Conditionally modifies document content before save (scene numbering)
4. **`onDidSaveTextDocument`**: Conditionally refreshes expensive UI panels after save
5. **`onDidCloseTextDocument`**: Cleans up cached parsed data
6. **`onDidChangeConfiguration`**: Re-registers handlers when relevant settings change

All events except configuration changes ultimately trigger document parsing, making `parseDocument()` the central hub of the event processing system.

**Sources:** [src/extension.ts:55-347]()

---

# Page: Fountain Document Processing

# Fountain Document Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/afterwriting-parser.ts
- src/extension.ts

</details>



This document provides an overview of how BetterFountain parses and processes Fountain screenplay documents into structured data. The parsing system transforms plain text `.fountain` files into tokenized representations that power all extension features including previews, statistics, outlines, and PDF export.

For detailed information about the parser's internal implementation, see [Parser Implementation](#3.1). For documentation on token types and the structure hierarchy, see [Token Types and Structure](#3.2). For state management and caching, see [State Management](#3.3).

## Processing Overview

The document processing pipeline follows a three-stage architecture: triggering, parsing, and distribution. User actions or document changes trigger the `parseDocument` function in `extension.ts`, which invokes the `parse` function in `afterwriting-parser.ts`. The resulting `parseoutput` object is cached in the `parsedDocuments` Map and distributed to all extension consumers.

```mermaid
graph TB
    subgraph "Input Stage"
        Doc["Fountain Document<br/>.fountain file"]
        Text["Document Text<br/>String"]
    end
    
    subgraph "Trigger Layer"
        ChangeEvent["onDidChangeTextDocument"]
        ActiveEvent["onDidChangeActiveTextEditor"]
        SaveEvent["onDidSaveTextDocument"]
        ManualParse["Manual parseDocument call"]
    end
    
    subgraph "Core Processing"
        ParseDoc["parseDocument()<br/>extension.ts:246"]
        Parse["parse()<br/>afterwriting-parser.ts:207"]
        Config["getFountainConfig()"]
    end
    
    subgraph "Parse Output"
        Output["parseoutput object"]
        Tokens["tokens: token[]"]
        Html["scriptHtml & titleHtml"]
        Props["properties: screenplayProperties"]
    end
    
    subgraph "Storage"
        ParsedDocs["parsedDocuments<br/>Map<string, parseoutput>"]
        ActiveParsed["activeParsedDocument()"]
    end
    
    subgraph "Consumers"
        Preview["Preview Panels"]
        Stats["Statistics"]
        TreeViews["Tree Providers"]
        PDF["PDF Export"]
        StatusBar["Status Bar"]
    end
    
    Doc --> Text
    Text --> ParseDoc
    
    ChangeEvent --> ParseDoc
    ActiveEvent --> ParseDoc
    SaveEvent -.-> Consumers
    ManualParse --> ParseDoc
    
    ParseDoc --> Parse
    Config --> Parse
    
    Parse --> Output
    Output --> Tokens
    Output --> Html
    Output --> Props
    
    Output --> ParsedDocs
    ParsedDocs --> ActiveParsed
    
    ParsedDocs --> Preview
    ParsedDocs --> Stats
    ParsedDocs --> TreeViews
    ParsedDocs --> PDF
    Props --> StatusBar
```

**Sources:** [src/extension.ts:197-203](), [src/extension.ts:246-314](), [src/extension.ts:316-326](), [src/afterwriting-parser.ts:207-860]()

## Parsing Triggers

The extension monitors multiple events to determine when parsing is required. Three primary VS Code events automatically trigger document parsing, while commands and user interactions may invoke parsing manually.

| Event | Handler Location | Trigger Condition | Notes |
|-------|------------------|-------------------|-------|
| `onDidChangeTextDocument` | [extension.ts:197-203]() | Document content changes | Checks `languageId == "fountain"` |
| `onDidChangeActiveTextEditor` | [extension.ts:316-326]() | Active editor switches | Parses if new document is fountain |
| Initial activation | [extension.ts:120-121]() | Extension activates | Parses active document if fountain |
| `onDidSaveTextDocument` | [extension.ts:328-343]() | Document saved | Triggers consumer refreshes, not re-parse |

The `parseDocument` function is the central entry point for all parsing operations. It performs preliminary checks, invokes the parser, updates the cache, and notifies consumers.

```mermaid
graph LR
    subgraph "parseDocument Flow"
        Entry["parseDocument(document)"]
        Clear["clearDecorations()"]
        GetPreviews["getPreviewsToUpdate(uri)"]
        ParseCall["afterparser.parse()"]
        UpdatePreviews["Update preview webviews"]
        StoreCache["parsedDocuments.set()"]
        UpdateProviders["Update tree providers"]
        UpdateStatus["updateStatus()"]
        ShowDecor["showDecorations()"]
    end
    
    Entry --> Clear
    Clear --> GetPreviews
    GetPreviews --> ParseCall
    ParseCall --> UpdatePreviews
    UpdatePreviews --> StoreCache
    StoreCache --> UpdateProviders
    UpdateProviders --> UpdateStatus
    UpdateStatus --> ShowDecor
```

**Sources:** [src/extension.ts:246-314]()

## Parse Output Structure

The `parse` function in `afterwriting-parser.ts` returns a `parseoutput` object containing five major data categories. This object serves as the canonical representation of the screenplay document for all extension features.

```mermaid
graph TB
    subgraph "parseoutput Interface"
        Output["parseoutput"]
        
        Tokens["tokens: token[]<br/>Sequential token stream"]
        ScriptHtml["scriptHtml: string<br/>Rendered screenplay HTML"]
        TitleHtml["titleHtml: string<br/>Title page HTML"]
        TitlePage["title_page: {[index:string]:token[]}<br/>Title page tokens by position"]
        TokenLines["tokenLines: {[line:number]:number}<br/>Line to token index mapping"]
        LengthAction["lengthAction: number<br/>Action character count"]
        LengthDialogue["lengthDialogue: number<br/>Dialogue character count"]
        Props["properties: screenplayProperties<br/>Structural analysis"]
    end
    
    subgraph "screenplayProperties"
        Scenes["scenes: scene info array"]
        SceneLines["sceneLines: number[]"]
        SceneNames["sceneNames: string[]"]
        Characters["characters: Map<string, number[]>"]
        Locations["locations: Map<string, Location[]>"]
        Structure["structure: StructToken[]"]
        FirstToken["firstTokenLine: number"]
        FontLine["fontLine: number"]
    end
    
    Output --> Tokens
    Output --> ScriptHtml
    Output --> TitleHtml
    Output --> TitlePage
    Output --> TokenLines
    Output --> LengthAction
    Output --> LengthDialogue
    Output --> Props
    
    Props --> Scenes
    Props --> SceneLines
    Props --> SceneNames
    Props --> Characters
    Props --> Locations
    Props --> Structure
    Props --> FirstToken
    Props --> FontLine
```

**Sources:** [src/afterwriting-parser.ts:196-206](), [src/afterwriting-parser.ts:183-195]()

### Output Components

**Token Stream** (`tokens: token[]`): The sequential list of parsed tokens representing the screenplay structure. Each token has a type (e.g., `scene_heading`, `character`, `dialogue`, `action`), text content, line/position information, and optional properties. This stream is the primary data source for PDF export and structural analysis.

**HTML Rendering** (`scriptHtml` and `titleHtml`): Pre-rendered HTML strings for the screenplay body and title page. Generated during parsing when `generate_html` is `true`, these strings power the live preview system. The HTML includes line number anchors (`id="sourceline_X"`) for scroll synchronization.

**Title Page** (`title_page`): A map of title page tokens organized by position (e.g., `cc` for center-center, `tl` for top-left, `br` for bottom-right, `hidden` for metadata). This structure supports flexible title page layouts and metadata extraction.

**Line Mapping** (`tokenLines`): A map from source line numbers to token array indices, enabling efficient lookups when navigating from editor positions to parsed tokens.

**Duration Metrics** (`lengthAction` and `lengthDialogue`): Accumulated time estimates in seconds for action and dialogue, used for screenplay duration calculations displayed in the status bar.

**Screenplay Properties** (`properties: screenplayProperties`): Rich structural metadata including scene information, character occurrences, location data, and the hierarchical outline structure (`StructToken[]`). This data powers the tree views, statistics, and navigation features.

**Sources:** [src/afterwriting-parser.ts:196-206](), [src/afterwriting-parser.ts:183-195](), [src/afterwriting-parser.ts:207-860]()

## Configuration Integration

The parser accepts a configuration object that modifies its behavior. The `getFountainConfig` function provides document-specific settings that control output generation and content filtering.

| Configuration Property | Effect on Parsing | Default |
|------------------------|-------------------|---------|
| `print_actions` | Controls action token filtering | `true` |
| `print_notes` | Determines note inclusion | `false` |
| `print_dialogues` | Controls dialogue filtering | `true` |
| `print_dialogue_numbers` | Adds take numbers to character elements | `false` |
| `embolden_scene_headers` | Wraps scene headings in bold spans | `false` |
| `each_scene_on_new_page` | Inserts page breaks before scenes | `false` |
| `merge_multiple_empty_lines` | Consolidates consecutive separators | `false` |
| `use_dual_dialogue` | Enables dual-column dialogue layout | `true` |
| `print_header` | Custom header text for pages | `undefined` |
| `print_footer` | Custom footer text for pages | `undefined` |

The parser reads these settings to adjust token filtering, HTML generation, and structural analysis. For example, when `print_notes` is `false`, inline notes are extracted for metadata but removed from the token text content.

**Sources:** [src/afterwriting-parser.ts:207-210](), [src/afterwriting-parser.ts:361-374](), [src/configloader.ts]()

## Cache Management

Parsed documents are stored in the `parsedDocuments` Map, keyed by document URI strings. This cache persists parsed data across re-renders and provides fast access for consumers. The `activeParsedDocument` function retrieves the most recently active fountain document's parsed output.

```mermaid
graph LR
    subgraph "Cache Operations"
        ParseDoc["parseDocument(document)"]
        SetCache["parsedDocuments.set(uri, output)"]
        GetActive["activeParsedDocument()"]
        GetEditor["getEditor(uri)"]
        MapGet["parsedDocuments.get(uri)"]
        LastUri["lastParsedUri fallback"]
        CloseDoc["onDidCloseTextDocument"]
        Delete["parsedDocuments.delete(uri)"]
    end
    
    ParseDoc --> SetCache
    
    GetActive --> GetEditor
    GetEditor --> MapGet
    MapGet --> LastUri
    
    CloseDoc --> Delete
```

**Cache Lifecycle:**

1. **Creation**: When `parseDocument` completes, the result is stored at `parsedDocuments.set(document.uri.toString(), output)` ([extension.ts:269]())
2. **Retrieval**: Consumers call `activeParsedDocument()` to access the current document's data ([extension.ts:218-226]())
3. **Fallback**: If no active editor exists, `lastParsedUri` provides the most recent parse ([extension.ts:216](), [extension.ts:268]())
4. **Cleanup**: When documents close, the entry is removed via `parsedDocuments.delete()` ([extension.ts:345-347]())

The cache enables efficient access patterns where multiple consumers (preview panels, tree views, statistics) read from the same parsed data without triggering additional parsing operations.

**Sources:** [src/extension.ts:215-226](), [src/extension.ts:246-314](), [src/extension.ts:345-347]()

## Consumer Integration

Parsed document data flows to multiple extension subsystems. Each consumer accesses the cache and extracts relevant data for its specific purpose.

```mermaid
graph TB
    subgraph "Data Source"
        ParsedDocs["parsedDocuments Map"]
        ActiveParsed["activeParsedDocument()"]
    end
    
    subgraph "Preview Consumers"
        LivePreview["Live Preview Panels<br/>Uses scriptHtml & titleHtml"]
        PdfPreview["PDF Preview<br/>Generates from tokens"]
    end
    
    subgraph "UI Consumers"
        OutlineProvider["FountainOutlineTreeDataProvider<br/>Uses properties.structure"]
        CharProvider["FountainCharacterTreeDataProvider<br/>Uses properties.characters"]
        LocProvider["FountainLocationTreeDataProvider<br/>Uses properties.locations"]
        StatusUpdate["updateStatus()<br/>Uses lengthAction & lengthDialogue"]
    end
    
    subgraph "Export Consumers"
        PdfExport["PDF Export<br/>Uses tokens & properties"]
        HtmlExport["HTML Export<br/>Uses scriptHtml"]
        Statistics["Statistics Panel<br/>Uses full parseoutput"]
    end
    
    ParsedDocs --> ActiveParsed
    
    ActiveParsed --> LivePreview
    ActiveParsed --> PdfPreview
    ActiveParsed --> OutlineProvider
    ActiveParsed --> CharProvider
    ActiveParsed --> LocProvider
    ActiveParsed --> StatusUpdate
    ActiveParsed --> PdfExport
    ActiveParsed --> HtmlExport
    ActiveParsed --> Statistics
```

**Consumer Access Patterns:**

- **Preview Systems** ([Live Preview](#5.1), [PDF Preview](#5.2)): Access `scriptHtml`, `titleHtml`, and `tokens` for rendering
- **Tree Providers** ([Outline Provider](#7.1), [Characters Provider](#7.2), [Locations Provider](#7.2)): Read `properties.structure`, `properties.characters`, and `properties.locations`
- **Statistics** ([Statistics System](#6)): Consumes the complete `parseoutput` for comprehensive analysis
- **PDF Export** ([PDF Export System](#4)): Processes `tokens` array and `properties` for layout generation
- **Status Bar**: Displays screenplay duration from `lengthAction` and `lengthDialogue` via `updateStatus()` ([extension.ts:27-39]())

The `parseDocument` function explicitly updates providers after caching: `outlineViewProvider.update()`, `charactersViewProvider.update()`, and `locationsViewProvider.update()` ([extension.ts:300-303]()), ensuring all UI elements reflect the latest parsed data.

**Sources:** [src/extension.ts:246-314](), [src/providers/Preview.ts](), [src/providers/Outline.ts](), [src/providers/Characters.ts](), [src/providers/Locations.ts](), [src/providers/Statistics.ts]()

## Performance Considerations

The parser tracks performance metrics and implements telemetry throttling to monitor parsing duration. Parsing time is measured using `performance.now()` before and after the `parse` call ([extension.ts:247](), [extension.ts:307-313]()), with telemetry reported every 5 parse operations to avoid excessive data transmission.

**Optimization Strategies:**

- **Conditional HTML Generation**: The `generate_html` parameter is only `true` when preview panels exist ([extension.ts:252]()), avoiding expensive HTML rendering when unnecessary
- **Incremental Updates**: Preview panels receive targeted messages (`updateTitle`, `updateScript`) rather than full re-renders ([extension.ts:258-260]())
- **Cache Reuse**: The `parsedDocuments` Map prevents redundant parsing when multiple consumers need the same data
- **Decoration Batching**: Decorations are cleared before parsing and applied after ([extension.ts:249](), [extension.ts:305]()), minimizing editor reflows

Typical parse times range from 10-50ms for documents under 1000 lines, scaling roughly linearly with document size. The telemetry data (reported as `afterparser.parsing`) includes line count and parse duration for performance monitoring.

**Sources:** [src/extension.ts:246-314](), [src/afterwriting-parser.ts:207-860]()

---

# Page: Parser Implementation

# Parser Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/afterwriting-parser.ts

</details>



## Purpose and Scope

This document details the implementation of the Fountain document parser in `src/afterwriting-parser.ts`, which serves as the core transformation engine for the BetterFountain extension. The parser converts raw Fountain-formatted plain text into structured tokens and screenplay properties that drive all downstream features.

**Scope**: This page covers the lexing and parsing implementation, token recognition patterns, state machine logic, and output data structures. For information about how parsed data is stored and managed across the extension, see [State Management](#3.2). For details on the token type hierarchy and screenplay properties, see [Token Types and Structure](#3.2).

**Sources**: [src/afterwriting-parser.ts:1-861]()

## Overview

The parser implements a two-stage processing pipeline:

1. **Lexical Analysis**: Line-by-line tokenization using regular expression patterns to identify Fountain elements (scene headings, dialogue, action, etc.)
2. **Structure Building**: Construction of hierarchical screenplay properties including scene/section trees, character tracking, and location mapping

The main entry point is the `parse()` function [src/afterwriting-parser.ts:207-860]() which accepts raw screenplay text and returns a `parseoutput` object containing tokens, HTML representations, and screenplay properties.

**Sources**: [src/afterwriting-parser.ts:207-860]()

## Regular Expression Patterns

The parser uses a comprehensive set of regex patterns defined in the `regex` object [src/afterwriting-parser.ts:35-70]() to identify Fountain elements:

| Pattern | Purpose | Line |
|---------|---------|------|
| `title_page` | Title page metadata (title:, author:, etc.) | 36 |
| `section` | Section headings (`#`, `##`, `###`, etc.) | 38 |
| `synopsis` | Synopsis lines (`= synopsis text`) | 39 |
| `scene_heading` | Scene headings (INT./EXT./EST.) | 41 |
| `scene_number` | Scene numbers (`#42#`) | 42 |
| `transition` | Transitions (CUT TO:, FADE OUT.) | 44 |
| `dialogue` | Dialogue blocks with optional dual marker | 46 |
| `character` | Character names (uppercase) | 48 |
| `parenthetical` | Parentheticals in dialogue | 49 |
| `action` | Action/description text | 51 |
| `centered` | Centered text (`> text <`) | 52 |
| `page_break` | Page breaks (`===`) | 54 |
| `note_inline` | Inline notes (`[[note]]`) | 57 |
| `emphasis` | Bold/italic/underline patterns | 59-69 |

### Unicode Support

The character pattern [src/afterwriting-parser.ts:48]() uses Unicode property escapes (`\p{Lu}`, `\p{Ll}`, `\p{Lo}`, `\p{So}`) to properly recognize uppercase letters and exclude lowercase letters across all writing systems, not just ASCII.

**Sources**: [src/afterwriting-parser.ts:35-70]()

## Parser State Machine

The parser operates as a state machine with four primary states that control how lines are interpreted:

```mermaid
stateDiagram-v2
    [*] --> normal
    normal --> title_page: "regex.title_page match<br/>before first scene"
    title_page --> normal: "scene_heading or<br/>transition encountered"
    normal --> dialogue: "regex.character match"
    dialogue --> normal: "empty line"
    normal --> dual_dialogue: "character with ^ marker"
    dual_dialogue --> normal: "empty line"
    normal --> ignore: "/* comment start"
    ignore --> normal: "*/ comment end"
    dialogue --> dual_dialogue: "second character<br/>with ^ marker"
```

**State Descriptions**:

- **`normal`**: Default state for parsing scene headings, action, transitions, sections, and other non-dialogue elements [src/afterwriting-parser.ts:455-637]()
- **`title_page`**: Active before the first scene heading; captures title page metadata [src/afterwriting-parser.ts:431-449]()
- **`dialogue`**: Active during character dialogue blocks; expects character, parentheticals, and dialogue lines [src/afterwriting-parser.ts:638-649]()
- **`dual_dialogue`**: Special state for side-by-side dialogue columns [src/afterwriting-parser.ts:580-616]()
- **`ignore`**: Activated by block comments (`/* */`); skips content [src/afterwriting-parser.ts:384-393]()

**Sources**: [src/afterwriting-parser.ts:270-275](), [src/afterwriting-parser.ts:384-675]()

## Main Parsing Flow

```mermaid
flowchart TD
    Start["parse(original_script, cfg, generate_html)"]
    Init["Initialize result object<br/>with empty parseoutput"]
    Split["Split script into lines<br/>by newline characters"]
    Loop{"For each line<br/>(i = 0 to lines_length)"}
    
    RemoveComments["Remove inline comments<br/>via reduce_comment()"]
    CreateToken["Create token with<br/>create_token(text, current, i)"]
    CheckEmpty{"text.trim().length === 0<br/>and text !== '  '?"}
    
    EmptySep["Handle empty line:<br/>- End dialogue state<br/>- Create separator token"]
    CheckState{"Current state?"}
    
    TitlePage["Title page state:<br/>Parse metadata key:value pairs"]
    Normal["Normal state:<br/>Apply regex patterns"]
    Dialogue["Dialogue state:<br/>Parse parenthetical/dialogue"]
    
    RecognizeType["Recognize token type:<br/>scene_heading, action,<br/>dialogue, transition, etc."]
    ProcessToken["Process token:<br/>- Update screenplay properties<br/>- Track characters/locations<br/>- Calculate durations"]
    PushToken["Add token to result.tokens<br/>via pushToken()"]
    
    LoopEnd["i++"]
    GenerateHTML{"generate_html<br/>flag set?"}
    HTMLGen["Generate scriptHtml<br/>and titleHtml"]
    Return["Return parseoutput"]
    
    Start --> Init
    Init --> Split
    Split --> Loop
    Loop -->|"i < lines_length"| RemoveComments
    RemoveComments --> CreateToken
    CreateToken --> CheckEmpty
    
    CheckEmpty -->|"Yes"| EmptySep
    CheckEmpty -->|"No"| CheckState
    EmptySep --> LoopEnd
    
    CheckState -->|"title_page"| TitlePage
    CheckState -->|"normal"| Normal
    CheckState -->|"dialogue/dual_dialogue"| Dialogue
    
    TitlePage --> LoopEnd
    Normal --> RecognizeType
    Dialogue --> RecognizeType
    
    RecognizeType --> ProcessToken
    ProcessToken --> PushToken
    PushToken --> LoopEnd
    
    LoopEnd --> Loop
    Loop -->|"i >= lines_length"| GenerateHTML
    GenerateHTML -->|"true"| HTMLGen
    GenerateHTML -->|"false"| Return
    HTMLGen --> Return
```

**Sources**: [src/afterwriting-parser.ts:207-860]()

## Token Recognition Logic

### Scene Heading Recognition

Scene headings are identified by the `scene_heading` regex [src/afterwriting-parser.ts:41]() which matches:
- Lines starting with `.` (forced scene heading)
- Lines starting with `INT`, `EXT`, `EST`, or `INT/EXT` (case-insensitive)
- Optional scene number in format `#number#`

When recognized [src/afterwriting-parser.ts:461-523]():
1. Leading `.` is removed if present
2. Optional page break is inserted if `each_scene_on_new_page` is configured
3. Scene number is extracted and removed from text, or auto-assigned
4. `StructToken` is created and added to the structure hierarchy
5. Location information is parsed and tracked in `properties.locations`
6. Scene counter is incremented

**Sources**: [src/afterwriting-parser.ts:41-42](), [src/afterwriting-parser.ts:461-523]()

### Character and Dialogue Recognition

Character names must meet strict criteria [src/afterwriting-parser.ts:568-633]():
- Match `regex.character` pattern (uppercase letters, no lowercase start)
- Not be followed by an empty line (except two spaces for line break)
- Not be a special keyword like `SUPERIMPOSE:`

When a character is recognized:
1. Parser transitions to `dialogue` state
2. Character token is created with `takeNumber` for dialogue numbering
3. Character name is trimmed and tracked in `properties.characters`
4. If character ends with `^`, dual dialogue mode is activated

Subsequent lines in dialogue state are parsed as:
- **Parenthetical**: Lines matching `(text)` pattern [src/afterwriting-parser.ts:639-640]()
- **Dialogue**: All other non-empty lines [src/afterwriting-parser.ts:642-645]()

**Sources**: [src/afterwriting-parser.ts:568-633](), [src/afterwriting-parser.ts:638-649]()

### Section and Structure Building

Sections are identified by leading `#` characters [src/afterwriting-parser.ts:544-564]():
- `#` = Level 1 section
- `##` = Level 2 section
- `###` = Level 3 section, etc.

The parser maintains a hierarchical `StructToken` tree using the `latestSectionOrScene()` helper [src/afterwriting-parser.ts:309-333]() which:
1. Finds the most recent parent section at the appropriate depth
2. Nests the new section as a child
3. Generates hierarchical IDs like `/42/58/73` based on line numbers

**Sources**: [src/afterwriting-parser.ts:544-564](), [src/afterwriting-parser.ts:309-333]()

## Lexer and Inline Formatting

The `lexer()` function [src/afterwriting-parser.ts:136-163]() processes inline formatting within token text:

```mermaid
flowchart LR
    Input["Input text with<br/>Fountain markup"]
    RemoveComments["Replace [[notes]]<br/>with HTML spans"]
    EscapeChars["Escape * and _<br/>temporarily"]
    ProcessStyles["Apply emphasis styles<br/>in order (7 patterns)"]
    RestoreChars["Restore escaped<br/>characters"]
    Trim["Trim whitespace<br/>(except action)"]
    Output["Return formatted<br/>HTML string"]
    
    Input --> RemoveComments
    RemoveComments --> EscapeChars
    EscapeChars --> ProcessStyles
    ProcessStyles --> RestoreChars
    RestoreChars --> Trim
    Trim --> Output
```

### Emphasis Pattern Precedence

The lexer processes emphasis patterns in a specific order [src/afterwriting-parser.ts:141-157]() to handle nested formatting correctly:

1. `underline` (`_text_`)
2. `italic` (`*text*`)
3. `bold` (`**text**`)
4. `bold_italic` (`***text***`)
5. `italic_underline` (`_*text*_` or `*_text_*`)
6. `bold_underline` (`_**text**_` or `**_text_**`)
7. `bold_italic_underline` (`_***text***_` or `***_text_***`)

### HTML Replacements

The `htmlreplacements` object [src/afterwriting-parser.ts:121-135]() defines how Fountain markup is converted to HTML:
- Bold: `<span class="bold">$2</span>`
- Italic: `<span class="italic">$2</span>`
- Underline: `<span class="underline">$2</span>`
- Notes: `<span class="note">$1</span>`
- Links: `<a href="$6">$3</a>`

**Sources**: [src/afterwriting-parser.ts:136-163](), [src/afterwriting-parser.ts:121-135]()

## Data Structures

### parseoutput Interface

The main output structure [src/afterwriting-parser.ts:196-206]():

```typescript
interface parseoutput {
    scriptHtml: string,          // HTML for screenplay body
    titleHtml: string,           // HTML for title page
    title_page: {[index:string]:token[]},  // Title page tokens by position
    tokens: token[],             // Flat array of all tokens
    tokenLines: { [line: number]: number }, // Line number → token index map
    lengthAction: number,        // Total action duration
    lengthDialogue: number,      // Total dialogue duration
    parseTime: number,           // Parse timestamp
    properties: screenplayProperties
}
```

**Sources**: [src/afterwriting-parser.ts:196-206]()

### screenplayProperties Class

Aggregated screenplay metadata [src/afterwriting-parser.ts:183-195]():

| Property | Type | Purpose |
|----------|------|---------|
| `scenes` | Array | Scene list with action/dialogue lengths |
| `sceneLines` | `number[]` | Line numbers of scene headings |
| `sceneNames` | `string[]` | Scene heading text |
| `titleKeys` | `string[]` | Title page metadata keys |
| `firstTokenLine` | `number` | Line number of first non-title-page token |
| `fontLine` | `number` | Line number of font directive |
| `lengthAction` | `number` | Total action character count |
| `lengthDialogue` | `number` | Total dialogue character count |
| `characters` | `Map<string, number[]>` | Character → scene numbers |
| `locations` | `Map<string, Location[]>` | Location slug → location details |
| `structure` | `StructToken[]` | Hierarchical scene/section tree |

**Sources**: [src/afterwriting-parser.ts:183-195]()

### StructToken Class

Represents hierarchical structure elements [src/afterwriting-parser.ts:172-182]():

```typescript
class StructToken {
    text: string;        // Display text
    isnote: boolean;     // Is this a note?
    id: any;             // Hierarchical ID (e.g., "/42/58")
    children: any;       // Child sections/scenes
    range: Range;        // VS Code range of header line
    level: number;       // Section depth (1, 2, 3...)
    section: boolean;    // true = section, false = scene
    synopses: { synopsis: string; line: number }[];
    notes: { note: string; line: number }[];
}
```

**Sources**: [src/afterwriting-parser.ts:172-182]()

### Location Class

Tracks location information [src/afterwriting-parser.ts:164-171]():

```typescript
class Location {
    scene_number: number;
    name: string;
    interior: boolean;
    exterior: boolean;
    time_of_day: string;
    line: number;
}
```

Location parsing is handled by `parseLocationInformation()` from utilities [src/afterwriting-parser.ts:505-522]().

**Sources**: [src/afterwriting-parser.ts:164-171](), [src/afterwriting-parser.ts:505-522]()

## Title Page Processing

Title page metadata is parsed before the first scene heading when lines match `regex.title_page` [src/afterwriting-parser.ts:427-449]().

### Title Page Display Configuration

The `titlePageDisplay` object [src/afterwriting-parser.ts:76-104]() maps metadata keys to display positions:

| Position | Description | Keys |
|----------|-------------|------|
| `cc` | Center-center | title, credit, author(s), source |
| `bl` | Bottom-left | notes, copyright |
| `br` | Bottom-right | revision, date, draft_date, contact |
| `tl` | Top-left | tl (custom) |
| `tc` | Top-center | tc (custom) |
| `tr` | Top-right | tr (custom) |
| `hidden` | Not displayed | watermark, font, header, footer |

### Title Page Parsing Flow

When in `title_page` state [src/afterwriting-parser.ts:431-449]():
1. Line is split at `:` character
2. Key becomes token type (e.g., `title`, `author`)
3. Value becomes token text
4. Token is placed in appropriate position array in `result.title_page`
5. Continuation lines (without `:`) are appended to previous token
6. State exits on first scene heading or transition

**Sources**: [src/afterwriting-parser.ts:76-104](), [src/afterwriting-parser.ts:427-449]()

## Dual Dialogue Handling

Dual dialogue creates side-by-side character columns using the `^` marker [src/afterwriting-parser.ts:578-616]().

### Dual Dialogue Activation

When a character name ends with `^`:
1. Parser searches backward to find the previous `dialogue_begin` token
2. Converts `dialogue_begin` to `dual_dialogue_begin`
3. Removes the `dialogue_end` token after the left dialogue
4. Marks all left dialogue tokens with `dual = "left"`
5. Marks all right dialogue tokens with `dual = "right"`

### Token Structure

```mermaid
flowchart TD
    Start["dual_dialogue_begin"]
    Left1["dialogue (dual: left)"]
    Left2["character (dual: left)"]
    Left3["dialogue (dual: left)"]
    Middle["separator"]
    Right1["character (dual: right)"]
    Right2["dialogue (dual: right)"]
    Right3["dialogue (dual: right)"]
    End["dual_dialogue_end"]
    
    Start --> Left1
    Left1 --> Left2
    Left2 --> Left3
    Left3 --> Middle
    Middle --> Right1
    Right1 --> Right2
    Right2 --> Right3
    Right3 --> End
```

**Sources**: [src/afterwriting-parser.ts:578-616]()

## Screenplay Properties Tracking

### Character Tracking

Characters are tracked in a `Map<string, number[]>` where:
- **Key**: Character name (trimmed of extensions and force symbols)
- **Value**: Array of scene numbers where character appears

Characters are added when recognized [src/afterwriting-parser.ts:620-631](), with duplicate scene numbers prevented.

### Location Tracking

Locations are extracted from scene headings using `parseLocationInformation()` [src/afterwriting-parser.ts:505-522](). The location data includes:
- Interior/exterior designation
- Location name
- Time of day (if present)

Locations are stored by slugified name to group variations of the same location.

### Scene Length Calculation

The parser tracks two length metrics per scene [src/afterwriting-parser.ts:292-307]():
- **Action Length**: Character count of action/description text divided by 20
- **Dialogue Length**: Calculated via `calculateDialogueDuration()` utility

These are accumulated throughout parsing and assigned to the previous scene when a new scene heading is encountered via `updatePreviousSceneLength()`.

**Sources**: [src/afterwriting-parser.ts:292-307](), [src/afterwriting-parser.ts:505-522](), [src/afterwriting-parser.ts:620-631]()

## Inline Note Processing

Inline notes (`[[note text]]`) are processed by `processInlineNote()` [src/afterwriting-parser.ts:335-356](). Notes are:
1. Extracted from action and dialogue using `regex.note_inline`
2. Attached to the nearest parent section/scene in the structure tree
3. Stripped from text if `cfg.print_notes` is false
4. Excluded from duration calculations

The function returns the total length of note markup to subtract from duration calculations.

**Sources**: [src/afterwriting-parser.ts:335-356]()

## HTML Generation

When `generate_html` flag is true, the parser generates HTML in two passes [src/afterwriting-parser.ts:690-854]():

### Title Page HTML

Title page HTML is generated by:
1. Sorting tokens by index within each position
2. Creating `<div>` containers for each position (`tl`, `tc`, `tr`, `cc`, `bl`, `br`)
3. Converting token text to HTML via `lexer()`
4. Wrapping in appropriate tags (e.g., `<h1>` for title, `<p>` for others)

### Script HTML

Script body HTML is generated by:
1. Iterating through all tokens
2. Converting text to HTML via `lexer()`
3. Applying token-specific templates based on type
4. Special handling for action blocks (multi-paragraph support)
5. Adding `id` attributes like `sourceline_42` for editor synchronization

**HTML Templates by Token Type**:

| Token Type | HTML Structure |
|------------|----------------|
| `scene_heading` | `<h3 class="haseditorline" data-scenenumber="..." id="sourceline_...">` |
| `transition` | `<h2 class="haseditorline" id="sourceline_...">` |
| `character` | `<h4 class="haseditorline" id="sourceline_...">` |
| `dialogue` | `<p class="haseditorline" id="sourceline_...">` |
| `parenthetical` | `<p class="haseditorline parenthetical" id="sourceline_...">` |
| `action` | `<span class="haseditorline" id="sourceline_...">` (within `<p>`) |
| `section` | `<p class="haseditorline section" data-depth="...">` |
| `synopsis` | `<p class="haseditorline synopsis">` |

**Sources**: [src/afterwriting-parser.ts:690-854]()

## Configuration Integration

The parser respects multiple configuration options from `FountainConfig` [src/afterwriting-parser.ts:209]():

| Config Option | Effect | Location |
|---------------|--------|----------|
| `print_notes` | Include/exclude inline notes | [src/afterwriting-parser.ts:361-363]() |
| `print_dialogue_numbers` | Add take numbers to characters | [src/afterwriting-parser.ts:576]() |
| `use_dual_dialogue` | Enable dual dialogue feature | [src/afterwriting-parser.ts:579]() |
| `each_scene_on_new_page` | Insert page breaks before scenes | [src/afterwriting-parser.ts:464]() |
| `embolden_scene_headers` | Bold scene headings in HTML | [src/afterwriting-parser.ts:779]() |
| `merge_multiple_empty_lines` | Collapse consecutive separators | [src/afterwriting-parser.ts:402]() |
| `print_header` | Custom header text | [src/afterwriting-parser.ts:723-724]() |
| `print_footer` | Custom footer text | [src/afterwriting-parser.ts:728-729]() |

**Sources**: [src/afterwriting-parser.ts:209](), [src/afterwriting-parser.ts:361-853]()

## Performance Considerations

### Token Line Mapping

The parser maintains a `tokenLines` map [src/afterwriting-parser.ts:255-256]() that provides O(1) lookup from line number to token index. This is critical for editor synchronization features like:
- Scrolling preview to editor position
- Jumping editor to preview position
- Outline item navigation

### Array Extension

The parser extends the native Array prototype with `pushSorted()` [src/afterwriting-parser.ts:14-32]() for maintaining sorted collections using binary search (O(log n) insertion).

**Sources**: [src/afterwriting-parser.ts:14-32](), [src/afterwriting-parser.ts:255-256]()

## Integration Points

The parser integrates with other extension components through:

1. **Configuration System**: Receives settings via `getFountainConfig()` [src/afterwriting-parser.ts:209]()
2. **Utilities**: Uses helper functions for character processing, dialogue duration, and location parsing [src/afterwriting-parser.ts:1]()
3. **Token Module**: Creates tokens via `create_token()` factory [src/afterwriting-parser.ts:396]()
4. **Decorations**: Triggers dialogue number decorations when enabled [src/afterwriting-parser.ts:576]()
5. **State Management**: Outputs consumed by the `parsedDocuments` map maintained in extension.ts

**Sources**: [src/afterwriting-parser.ts:1-6]()

---

# Page: Token Types and Structure

# Token Types and Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/afterwriting-parser.ts
- src/extension.ts

</details>



This page documents the token system used by the BetterFountain parser to represent screenplay elements. It covers the `token` interface, the complete set of token types, the `StructToken` hierarchy for navigation, and the `parseoutput` structure returned by the parser.

For information about how parsing works and the lexer implementation, see [Parser Implementation](#3.1). For details on state management of parsed documents, see [State Management](#3.3).

---

## Overview

The parser transforms plain Fountain text into a stream of typed tokens representing screenplay elements. Each token carries metadata including line numbers, character positions, timing information, and type-specific properties. The system uses two main token structures:

- **`token`**: Represents individual screenplay elements (dialogue lines, actions, scene headings, etc.)
- **`StructToken`**: Represents hierarchical elements (sections and scenes) for navigation

---

## Token Interface

The basic `token` interface serves as the foundation for all parsed screenplay elements. Tokens are created by the `create_token()` function and populated during parsing.

### Core Token Properties

```typescript
interface token {
    text: string;           // Content of the token
    type: string;           // Token type identifier
    line: number;           // Zero-based line number in source
    start: number;          // Character position where token starts
    end: number;            // Character position where token ends
    original_line: number;  // One-based line number for display
}
```

### Extended Token Properties

Tokens accumulate additional properties based on their type during parsing:

| Property | Type | Used By | Purpose |
|----------|------|---------|---------|
| `html` | `string` | All types | HTML representation for preview |
| `time` | `number` | `action`, `dialogue` | Duration in seconds |
| `number` | `string` | `scene_heading` | Scene number (e.g., "1", "A1", "10A") |
| `level` | `number` | `section` | Section depth (1-6) |
| `dual` | `"left"` \| `"right"` | `character`, `dialogue`, `parenthetical` | Dual dialogue positioning |
| `takeNumber` | `number` | `character` | Sequential dialogue take count |
| `character` | `string` | `dialogue` | Associated character name |
| `ignore` | `boolean` | All types | Skip during rendering if `true` |
| `index` | `number` | Title page tokens | Sort order within position group |

**Sources:** [src/afterwriting-parser.ts:196-206](), [src/token.ts]()

---

## Token Type Reference

The parser recognizes 20+ distinct token types, categorized by their screenplay function.

### Structural Tokens

These tokens define the document's hierarchical organization:

| Type | Pattern | Example | Properties |
|------|---------|---------|------------|
| `scene_heading` | INT/EXT/EST locations | `INT. COFFEE SHOP - DAY` | `number`, `time` |
| `section` | One or more `#` | `# Act One` | `level` (1-6) |
| `page_break` | Three or more `=` | `===` | None |
| `separator` | Empty line | (blank) | None |

### Dialogue Tokens

Dialogue sequences consist of multiple coordinated token types:

| Type | Pattern | Example | Properties |
|------|---------|---------|------------|
| `character` | ALL CAPS name | `SARAH` | `takeNumber`, `dual` |
| `dialogue` | Text after character | `I can't believe it.` | `time`, `character` |
| `parenthetical` | Text in parentheses | `(whispering)` | None |
| `dialogue_begin` | Synthetic | (none) | `dual` |
| `dialogue_end` | Synthetic | (none) | None |
| `dual_dialogue_begin` | Synthetic | (none) | None |
| `dual_dialogue_end` | Synthetic | (none) | None |

### Action and Formatting Tokens

| Type | Pattern | Example | Properties |
|------|---------|---------|------------|
| `action` | Regular text | `The door creaks open.` | `time` |
| `centered` | Text between `>` and `<` | `> CHAPTER ONE <` | None |
| `transition` | ALL CAPS ending with `TO:` | `CUT TO:` | None |
| `synopsis` | Line starting with `=` | `= Hero meets mentor` | None |
| `lyric` | Line starting with `~` | `~Happy birthday to you` | None |

### Title Page Tokens

Title page tokens use their type name as the identifier (e.g., `title`, `author`, `date`):

| Position | Token Types |
|----------|-------------|
| `cc` (center) | `title`, `credit`, `author`, `authors`, `source` |
| `tl` (top-left) | Custom via `tl:` |
| `tc` (top-center) | Custom via `tc:` |
| `tr` (top-right) | Custom via `tr:` |
| `bl` (bottom-left) | `notes`, `copyright` |
| `br` (bottom-right) | `revision`, `date`, `draft_date`, `contact`, `contact_info` |
| `hidden` | `watermark`, `font`, `header`, `footer` |

**Sources:** [src/afterwriting-parser.ts:35-70](), [src/afterwriting-parser.ts:76-104]()

---

## Token Creation and Lifecycle

### Token Stream Flow

```mermaid
graph LR
    subgraph "Input"
        Lines["Fountain Lines<br/>(string[])"]
    end
    
    subgraph "Token Creation"
        CreateToken["create_token()<br/>token.ts"]
        Lexer["lexer()<br/>Inline markup processing"]
    end
    
    subgraph "Token Processing"
        TypeDetection["Type Detection<br/>regex matching"]
        PropertyAdd["Property Addition<br/>time, number, etc."]
        StateTracking["State Tracking<br/>dialogue, dual_dialogue"]
    end
    
    subgraph "Output"
        TokenArray["result.tokens[]"]
        TokenLines["result.tokenLines{}"]
    end
    
    Lines --> CreateToken
    CreateToken --> TypeDetection
    TypeDetection --> PropertyAdd
    PropertyAdd --> StateTracking
    StateTracking --> Lexer
    Lexer --> TokenArray
    TokenArray --> TokenLines
    
    style CreateToken fill:#f9f9f9
    style TokenArray fill:#f9f9f9
```

**Sources:** [src/afterwriting-parser.ts:253-257](), [src/afterwriting-parser.ts:378-677]()

### Token Line Mapping

The parser maintains a bidirectional mapping between source lines and tokens via `result.tokenLines`:

```typescript
// Maps line numbers to token array indices
tokenLines: { [line: number]: number }
```

This enables efficient reverse lookup from editor positions to parsed tokens for features like outline synchronization and navigation.

**Sources:** [src/afterwriting-parser.ts:201](), [src/afterwriting-parser.ts:255-256]()

---

## StructToken Hierarchy

The `StructToken` class represents hierarchical document structure for navigation and outlining. Unlike regular tokens, StructTokens form a tree with parent-child relationships.

### StructToken Interface

```typescript
class StructToken {
    text: string;                                    // Display text
    id: string;                                      // Hierarchical ID (e.g., "/12/45")
    range: Range;                                    // VS Code range object
    level: number;                                   // Depth (sections only)
    section: boolean;                                // true = section, false = scene
    isnote: boolean;                                 // true for standalone notes
    children: StructToken[];                         // Nested structure
    synopses: { synopsis: string; line: number }[]; // Attached synopses
    notes: { note: string; line: number }[];        // Attached notes
}
```

### Hierarchical Structure

StructTokens organize scenes and sections into a tree structure:

```mermaid
graph TD
    Root["result.properties.structure[]"]
    
    Root --> Section1["StructToken<br/>section=true<br/>level=1<br/>id='/15'"]
    Root --> Scene1["StructToken<br/>section=false<br/>id='/45'"]
    
    Section1 --> Section2["StructToken<br/>section=true<br/>level=2<br/>id='/15/28'"]
    Section1 --> Scene2["StructToken<br/>section=false<br/>id='/15/50'"]
    
    Section2 --> Scene3["StructToken<br/>section=false<br/>id='/15/28/35'"]
    Section2 --> Scene4["StructToken<br/>section=false<br/>id='/15/28/42'"]
    
    Scene1 --> Synopsis1["synopses[]<br/>notes[]"]
    Scene3 --> Synopsis2["synopses[]<br/>notes[]"]
```

### ID Generation

StructToken IDs encode the hierarchical path as line numbers:

- Root-level: `"/15"` (section/scene at line 15)
- Nested: `"/15/28"` (child of line 15, at line 28)
- Deeply nested: `"/15/28/35"` (grandchild path)

This scheme enables efficient tree navigation and unique identification.

**Sources:** [src/afterwriting-parser.ts:172-182](), [src/afterwriting-parser.ts:477-498](), [src/afterwriting-parser.ts:548-564]()

---

## Screenplay Properties

The `screenplayProperties` interface aggregates document-level metadata extracted during parsing.

### Properties Structure

```typescript
class screenplayProperties {
    scenes: {
        scene: string;        // Scene number
        text: string;         // Scene heading text
        line: number;         // Line number
        actionLength: number; // Action duration in seconds
        dialogueLength: number; // Dialogue duration in seconds
    }[];
    
    sceneLines: number[];     // Quick lookup: scene line numbers
    sceneNames: string[];     // Quick lookup: scene heading texts
    
    characters: Map<string, number[]>;  // Character -> scene appearances
    locations: Map<string, Location[]>; // Location slug -> occurrences
    
    structure: StructToken[]; // Root-level structure tree
    
    titleKeys: string[];      // Title page keys present
    firstTokenLine: number;   // First non-title-page token
    fontLine: number;         // Line with font: token (-1 if none)
    
    lengthAction: number;     // Total action duration
    lengthDialogue: number;   // Total dialogue duration
}
```

### Character and Location Tracking

Characters and locations are tracked with scene-level granularity:

```typescript
// Example character tracking
characters: Map<string, number[]> {
  "SARAH" => [1, 3, 7, 12],    // Appears in scenes 1, 3, 7, 12
  "JOHN" => [1, 2, 3]
}

// Example location tracking
locations: Map<string, Location[]> {
  "coffee-shop" => [
    {
      scene_number: 1,
      line: 15,
      name: "COFFEE SHOP",
      interior: true,
      exterior: false,
      time_of_day: "DAY"
    },
    // ... more occurrences
  ]
}
```

The `Location` interface parses scene heading details:

```typescript
class Location {
    scene_number: number;
    name: string;
    interior: boolean;
    exterior: boolean;
    time_of_day: string;
    line: number;
}
```

**Sources:** [src/afterwriting-parser.ts:183-195](), [src/afterwriting-parser.ts:164-171](), [src/extension.ts:228-238]()

---

## Parse Output Structure

The `parse()` function returns a comprehensive `parseoutput` object containing all parsed data.

### Output Interface

```typescript
interface parseoutput {
    tokens: token[];                       // Linear token stream
    tokenLines: { [line: number]: number }; // Line -> token index map
    
    scriptHtml: string;                    // Rendered screenplay HTML
    titleHtml: string;                     // Rendered title page HTML
    
    title_page: {
        tl: token[];      // Top-left
        tc: token[];      // Top-center
        tr: token[];      // Top-right
        cc: token[];      // Center
        bl: token[];      // Bottom-left
        br: token[];      // Bottom-right
        hidden: token[];  // Non-displayed (font, watermark, etc.)
    };
    
    lengthAction: number;    // Total action time
    lengthDialogue: number;  // Total dialogue time
    parseTime: number;       // Parse timestamp
    
    properties: screenplayProperties; // Document metadata
}
```

### Data Flow Through Parse Output

```mermaid
graph TB
    subgraph "parse() Function"
        Parser["Parser Loop<br/>afterwriting-parser.ts"]
    end
    
    subgraph "parseoutput Object"
        Tokens["tokens[]<br/>Linear stream"]
        TokenLines["tokenLines{}<br/>Line mapping"]
        TitlePage["title_page{}<br/>7 position groups"]
        ScriptHTML["scriptHtml<br/>Rendered output"]
        Props["properties<br/>screenplayProperties"]
    end
    
    subgraph "Consumers"
        Preview["Live Preview<br/>providers/Preview.ts"]
        PDF["PDF Generator<br/>pdf/pdfmaker.ts"]
        Stats["Statistics<br/>statistics.ts"]
        Outline["Outline Provider<br/>providers/Outline.ts"]
        Characters["Characters Provider<br/>providers/Characters.ts"]
        Locations["Locations Provider<br/>providers/Locations.ts"]
    end
    
    Parser --> Tokens
    Parser --> TokenLines
    Parser --> TitlePage
    Parser --> ScriptHTML
    Parser --> Props
    
    Tokens --> PDF
    Tokens --> Stats
    
    ScriptHTML --> Preview
    TitlePage --> Preview
    
    Props --> Outline
    Props --> Characters
    Props --> Locations
    Props --> Stats
    
    style Parser fill:#f9f9f9
    style Props fill:#f9f9f9
```

**Sources:** [src/afterwriting-parser.ts:196-206](), [src/afterwriting-parser.ts:207-243]()

---

## Special Token Behaviors

### Dialogue Block Structure

Dialogue sequences use synthetic begin/end tokens to mark block boundaries:

```
dialogue_begin       (synthetic)
  character          "SARAH"
  dialogue           "I can't believe it."
  parenthetical      "(pausing)"
  dialogue           "What now?"
dialogue_end         (synthetic)
```

The parser maintains a `state` variable that transitions between `"normal"` and `"dialogue"` to track these blocks.

**Sources:** [src/afterwriting-parser.ts:573-619](), [src/afterwriting-parser.ts:407-410]()

### Dual Dialogue

Dual dialogue (characters speaking simultaneously) uses special markers and token properties:

```
dual_dialogue_begin        (synthetic)
  dialogue_begin
    character (dual="left")  "SARAH"
    dialogue (dual="left")   "Yes!"
  dialogue_end
  dialogue_begin
    character (dual="right") "JOHN^"
    dialogue (dual="right")  "No!"
  dialogue_end
dual_dialogue_end          (synthetic)
```

The `^` character at the end of a character name triggers dual dialogue mode, which:
1. Retroactively marks previous dialogue tokens as `dual="left"`
2. Converts the previous `dialogue_begin` to `dual_dialogue_begin`
3. Removes the previous `dialogue_end`
4. Marks current tokens as `dual="right"`

**Sources:** [src/afterwriting-parser.ts:578-615]()

### Time Calculation

Action and dialogue tokens automatically calculate duration:

- **Action**: `time = text.length / 20` (characters per second)
- **Dialogue**: `time = calculateDialogueDuration(text)` (word-based algorithm)

Notes (text within `[[ ]]`) are excluded from length calculations.

**Sources:** [src/afterwriting-parser.ts:357-375](), [src/utils.ts]() (calculateDialogueDuration function)

### Token Ignoring

Tokens with `ignore: true` are skipped during HTML generation but remain in the token stream to preserve line numbering and structure. Tokens are ignored when:

- Configuration disables their type (e.g., `!cfg.print_notes`)
- Their text becomes empty after note removal

**Sources:** [src/afterwriting-parser.ts:363](), [src/afterwriting-parser.ts:372](), [src/afterwriting-parser.ts:668-673]()

---

## Title Page Token Organization

Title page tokens are sorted into seven position groups based on the `titlePageDisplay` mapping:

```typescript
const titlePageDisplay: {[index:string]:titleKeywordFormat} = {
    title:       { position: 'cc', index: 0 },
    credit:      { position: 'cc', index: 1 },
    author:      { position: 'cc', index: 2 },
    // ... more mappings
}
```

### Position Groups

```mermaid
graph TB
    subgraph "Title Page Layout"
        TL["tl: top-left<br/>Custom content"]
        TC["tc: top-center<br/>Custom content"]
        TR["tr: top-right<br/>Custom content"]
        CC["cc: center<br/>title, credit,<br/>author, source"]
        BL["bl: bottom-left<br/>notes, copyright"]
        BR["br: bottom-right<br/>revision, date,<br/>draft_date, contact"]
        Hidden["hidden:<br/>font, watermark,<br/>header, footer"]
    end
    
    style CC fill:#f9f9f9
    style Hidden fill:#f9f9f9
```

### Token Sorting

Within each position group, tokens are sorted by their `index` property. Tokens with `index: -1` (custom position keywords like `br:`, `tl:`) maintain document order.

**Sources:** [src/afterwriting-parser.ts:71-104](), [src/afterwriting-parser.ts:427-449](), [src/afterwriting-parser.ts:696-720]()

---

## Token Type Detection Priority

The parser tests token types in a specific order to resolve ambiguities:

1. **Line break** (`"  "` exactly)
2. **Scene heading** (`INT.`, `EXT.`, or forced with `.`)
3. **Forced action** (starts with `!`)
4. **Centered** (between `>` and `<`)
5. **Transition** (ends with `TO:` or forced with `>`)
6. **Synopsis** (starts with `=`)
7. **Section** (starts with `#`)
8. **Page break** (`===` or more)
9. **Character** (ALL CAPS, followed by non-empty line)
10. **Default to action**

During dialogue state:
1. **Parenthetical** (enclosed in parentheses)
2. **Dialogue** (default)

This priority ensures that forced markers (`.`, `!`, `>`) take precedence over pattern matching.

**Sources:** [src/afterwriting-parser.ts:455-637]()

---

## Usage in Extension

The parsed token structures flow through the extension via the `parsedDocuments` Map:

```typescript
// extension.ts
export var parsedDocuments = new Map<string, afterparser.parseoutput>();

export function activeParsedDocument(): afterparser.parseoutput {
    var texteditor = getEditor(getActiveFountainDocument());
    if (texteditor) {
        return parsedDocuments.get(texteditor.document.uri.toString());
    }
    // ...
}
```

Components retrieve tokens via `activeParsedDocument()` or direct map access:

- **Outline Provider**: Uses `properties.structure` tree
- **Characters Provider**: Uses `properties.characters` map
- **Locations Provider**: Uses `properties.locations` map
- **PDF Generator**: Iterates `tokens` array
- **Statistics**: Analyzes `tokens` and `properties`
- **Live Preview**: Displays `scriptHtml` and `titleHtml`

**Sources:** [src/extension.ts:215-226](), [src/extension.ts:246-314]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/afterwriting-parser.ts
- src/extension.ts

</details>



## Purpose and Scope

This document explains how BetterFountain manages the state of parsed Fountain documents and UI preferences. The state management system maintains parsed document data in memory, provides access patterns for UI components, and handles cache lifecycle. For information about the document parsing process itself, see [Parser Implementation](#3.1). For configuration and settings persistence, see [Configuration System](#9).

The state management system consists of two primary concerns:
1. **Document State**: Parsed screenplay data stored in the `parsedDocuments` Map
2. **UI Persistence**: User interface preferences stored in VS Code's global state

---

## The parsedDocuments Map

The core of BetterFountain's state management is the `parsedDocuments` Map, which serves as the single source of truth for all parsed document data.

### Structure

```typescript
export var parsedDocuments = new Map<string, afterparser.parseoutput>();
```

**Key**: Document URI as a string (e.g., `file:///path/to/script.fountain`)  
**Value**: Complete `parseoutput` object containing tokens, HTML, statistics, and screenplay properties

### State Storage Diagram

```mermaid
graph TB
    subgraph "State Storage"
        ParsedDocs["parsedDocuments: Map&lt;string, parseoutput&gt;"]
        LastUri["lastParsedUri: string"]
    end
    
    subgraph "parseoutput Structure"
        Tokens["tokens: token[]"]
        TokenLines["tokenLines: {[line: number]: number}"]
        HTML["scriptHtml: string<br/>titleHtml: string"]
        Lengths["lengthAction: number<br/>lengthDialogue: number"]
        Props["properties: screenplayProperties"]
    end
    
    subgraph "screenplayProperties Structure"
        Scenes["scenes: Array&lt;scene data&gt;"]
        SceneLines["sceneLines: number[]<br/>sceneNames: string[]"]
        Characters["characters: Map&lt;string, number[]&gt;"]
        Locations["locations: Map&lt;string, Location[]&gt;"]
        Structure["structure: StructToken[]"]
        Metadata["titleKeys: string[]<br/>firstTokenLine: number<br/>fontLine: number<br/>lengthAction: number<br/>lengthDialogue: number"]
    end
    
    ParsedDocs --> TokenLines
    ParsedDocs --> Tokens
    ParsedDocs --> HTML
    ParsedDocs --> Lengths
    ParsedDocs --> Props
    
    Props --> Scenes
    Props --> SceneLines
    Props --> Characters
    Props --> Locations
    Props --> Structure
    Props --> Metadata
```

**Sources**: [src/extension.ts:215-226](), [src/afterwriting-parser.ts:196-206](), [src/afterwriting-parser.ts:183-195]()

---

## State Structure

### parseoutput Interface

The `parseoutput` interface defines the complete parsed state for a document:

| Property | Type | Purpose |
|----------|------|---------|
| `scriptHtml` | `string` | Rendered HTML for the screenplay body |
| `titleHtml` | `string` | Rendered HTML for the title page |
| `title_page` | `{[index:string]:token[]}` | Title page tokens organized by position (tl, tc, tr, cc, bl, br, hidden) |
| `tokens` | `token[]` | Complete array of parsed tokens |
| `tokenLines` | `{[line: number]: number}` | Maps line numbers to token indices |
| `lengthAction` | `number` | Total action duration in seconds |
| `lengthDialogue` | `number` | Total dialogue duration in seconds |
| `parseTime` | `number` | Timestamp of when parsing occurred |
| `properties` | `screenplayProperties` | Structured screenplay metadata |

**Sources**: [src/afterwriting-parser.ts:196-206]()

### screenplayProperties Class

The `screenplayProperties` class contains structured metadata extracted during parsing:

| Property | Type | Purpose |
|----------|------|---------|
| `scenes` | `Array<{scene, text, line, actionLength, dialogueLength}>` | Scene metadata with durations |
| `sceneLines` | `number[]` | Line numbers where scenes begin |
| `sceneNames` | `string[]` | Array of scene heading texts |
| `titleKeys` | `string[]` | Title page keywords found |
| `firstTokenLine` | `number` | First non-title-page token line |
| `fontLine` | `number` | Line number of font declaration |
| `lengthAction` | `number` | Cumulative action character count |
| `lengthDialogue` | `number` | Cumulative dialogue character count |
| `characters` | `Map<string, number[]>` | Character names mapped to scene numbers |
| `locations` | `Map<string, Location[]>` | Location slugs mapped to Location objects |
| `structure` | `StructToken[]` | Hierarchical outline structure |

**Sources**: [src/afterwriting-parser.ts:183-195](), [src/extension.ts:228-238]()

### StructToken Class

The `StructToken` class represents nodes in the hierarchical document structure:

| Property | Type | Purpose |
|----------|------|---------|
| `text` | `string` | Display text of the section/scene |
| `isnote` | `boolean` | Whether this is a note element |
| `id` | `any` | Hierarchical ID (e.g., "/42/87") |
| `children` | `any` | Nested sections/scenes |
| `range` | `Range` | VS Code Range of the header |
| `level` | `number` | Depth in hierarchy (1-6 for sections) |
| `section` | `boolean` | true for sections (#), false for scenes |
| `synopses` | `Array<{synopsis, line}>` | Synopses under this element |
| `notes` | `Array<{note, line}>` | Notes under this element |

**Sources**: [src/afterwriting-parser.ts:172-182]()

---

## State Lifecycle

### State Creation and Update Flow

```mermaid
sequenceDiagram
    participant Editor as "VS Code Editor"
    participant Parse as "parseDocument()"
    participant Parser as "afterparser.parse()"
    participant State as "parsedDocuments Map"
    participant UI as "UI Components"
    
    Note over Editor,UI: Document Open/Change Event
    Editor->>Parse: document: TextDocument
    Parse->>Parser: getText(), config
    Parser->>Parser: Lexing & tokenization
    Parser->>Parser: Structure building
    Parser-->>Parse: parseoutput
    
    Parse->>State: parsedDocuments.set(uri, output)
    Parse->>Parse: Update lastParsedUri
    Parse->>Parse: Extract title page tokens
    Parse->>Parse: Build decoration arrays
    
    Note over Parse,UI: UI Update Cascade
    Parse->>UI: outlineViewProvider.update()
    Parse->>UI: charactersViewProvider.update()
    Parse->>UI: locationsViewProvider.update()
    Parse->>UI: updateStatus(lengthAction, lengthDialogue)
    Parse->>UI: showDecorations(uri)
    Parse->>UI: Preview panels postMessage()
```

**Sources**: [src/extension.ts:246-314](), [src/afterwriting-parser.ts:207-860]()

### Parsing Triggers

The `parseDocument()` function is invoked by three primary event handlers:

```mermaid
graph LR
    subgraph "Event Triggers"
        TextChange["onDidChangeTextDocument"]
        ActiveChange["onDidChangeActiveTextEditor"]
        Activate["Extension Activation"]
    end
    
    subgraph "Parsing Pipeline"
        Parse["parseDocument()"]
        AfterParser["afterparser.parse()"]
        StateUpdate["parsedDocuments.set()"]
    end
    
    subgraph "State Consumers"
        Previews["Preview Panels"]
        Trees["Tree View Providers"]
        Status["Status Bar"]
        Decorations["Editor Decorations"]
    end
    
    TextChange --> Parse
    ActiveChange --> Parse
    Activate --> Parse
    
    Parse --> AfterParser
    AfterParser --> StateUpdate
    
    StateUpdate --> Previews
    StateUpdate --> Trees
    StateUpdate --> Status
    StateUpdate --> Decorations
```

**Event Registration**:

| Event | Handler | Purpose |
|-------|---------|---------|
| `onDidChangeTextDocument` | Line 197-203 | Parse on document edit |
| `onDidChangeActiveTextEditor` | Line 316-326 | Parse on editor switch |
| Extension activation | Line 120-121 | Parse initial document |

**Sources**: [src/extension.ts:197-203](), [src/extension.ts:316-326](), [src/extension.ts:120-121]()

### State Cleanup

Documents are removed from the cache when closed:

```mermaid
graph LR
    Close["onDidCloseTextDocument event"] --> Delete["parsedDocuments.delete(uri)"]
    Delete --> Memory["Memory freed"]
```

**Sources**: [src/extension.ts:345-347]()

---

## State Access Patterns

### Primary Access Function

The `activeParsedDocument()` function provides access to the currently active document's state:

```typescript
export function activeParsedDocument(): afterparser.parseoutput {
  var texteditor = getEditor(getActiveFountainDocument());
  if (texteditor) {
    return parsedDocuments.get(texteditor.document.uri.toString());
  }
  else {
    return parsedDocuments.get(lastParsedUri);
  }
}
```

**Fallback Strategy**: If no active Fountain editor exists, returns the most recently parsed document using `lastParsedUri`.

**Sources**: [src/extension.ts:218-226]()

### Consumer Access Patterns

```mermaid
graph TB
    subgraph "State Consumers"
        Outline["FountainOutlineTreeDataProvider"]
        Characters["FountainCharacterTreeDataProvider"]
        Locations["FountainLocationTreeDataProvider"]
        Stats["Statistics System"]
        Preview["Live Preview"]
        PDF["PDF Generator"]
    end
    
    subgraph "Access Methods"
        Active["activeParsedDocument()"]
        Direct["parsedDocuments.get(uri)"]
    end
    
    subgraph "State Store"
        ParsedDocs["parsedDocuments Map"]
        LastUri["lastParsedUri fallback"]
    end
    
    Outline --> Active
    Characters --> Active
    Locations --> Active
    Stats --> Direct
    Preview --> Direct
    PDF --> Direct
    
    Active --> ParsedDocs
    Active --> LastUri
    Direct --> ParsedDocs
```

**Tree View Providers**: Call `activeParsedDocument()` to get the current document's structure, characters, or locations.

**Preview Systems**: Receive the parsed output directly during the `parseDocument()` call via `getPreviewsToUpdate()`.

**Export Systems**: Access state via URI when generating PDF or HTML exports.

**Sources**: [src/extension.ts:218-226](), [src/extension.ts:252](), [src/extension.ts:300-302]()

---

## State Update Propagation

### Synchronous Updates

When `parseDocument()` completes, it synchronously updates multiple UI components:

```mermaid
graph TD
    Parse["parseDocument() completes"] --> Store["parsedDocuments.set(uri, output)"]
    
    Store --> Preview["Preview Panel Updates"]
    Store --> Outline["outlineViewProvider.update()"]
    Store --> Chars["charactersViewProvider.update()"]
    Store --> Locs["locationsViewProvider.update()"]
    Store --> Status["updateStatus(action, dialogue)"]
    Store --> Decor["showDecorations(uri)"]
    
    Preview --> HTML1["postMessage('updateTitle')"]
    Preview --> HTML2["postMessage('updateScript')"]
    Preview --> HTML3["postMessage('updateFont')"]
```

**Update Sequence**:

1. **Preview Panels** (lines 255-267): Receive HTML updates via `postMessage`
2. **Tree View Providers** (lines 300-302): Trigger data refresh
3. **Status Bar** (line 304): Display duration calculation
4. **Decorations** (line 305): Show dialogue numbers and other highlights

**Sources**: [src/extension.ts:255-305]()

### Conditional Updates on Save

The extension can trigger additional updates when documents are saved, controlled by configuration:

```mermaid
graph LR
    Save["onDidSaveTextDocument"] --> Check{Configuration}
    
    Check -->|refresh_stats_on_save| Stats["refreshStatsPanel()"]
    Check -->|refresh_pdfpreview_on_save| PDF["refreshPdfPanel()"]
    
    Stats --> Regenerate1["Re-calculate statistics"]
    PDF --> Regenerate2["Re-render PDF preview"]
```

**Sources**: [src/extension.ts:328-343]()

---

## UI Persistence

### Global State Storage

UI preferences that should survive VS Code restarts are stored in the extension's global state:

| Setting | Type | Purpose |
|---------|------|---------|
| `outline_visibleSynopses` | `boolean` | Show/hide synopses in outline |
| `outline_visibleNotes` | `boolean` | Show/hide notes in outline |
| `outline_visibleSections` | `boolean` | Show/hide sections in outline |
| `outline_visibleScenes` | `boolean` | Show/hide scenes in outline |
| Chart settings | Various | User preferences for statistics charts |

**Initialization**: The `initFountainUIPersistence()` function creates the UI persistence storage on extension activation.

**Sources**: [src/extension.ts:89](), [src/configloader.ts]() (referenced)

### State Synchronization with Webviews

Webviews can persist their state back to the extension:

```mermaid
sequenceDiagram
    participant Webview as "Statistics Webview"
    participant Ext as "Extension Host"
    participant State as "globalState"
    
    Note over Webview,State: User Changes Setting
    Webview->>Ext: postMessage({command: 'saveUiPersistence', ...})
    Ext->>State: context.globalState.update(key, value)
    State-->>Ext: Promise resolved
    Ext->>Webview: postMessage({command: 'updateUiPersistence', ...})
    Webview->>Webview: Apply settings to UI
```

**Sources**: Diagram based on architecture patterns from [Diagram 4: Webview Communication Architecture]

---

## Memory Management

### Cache Characteristics

The `parsedDocuments` Map functions as an in-memory cache with these characteristics:

| Characteristic | Behavior |
|----------------|----------|
| **Eviction Policy** | Explicit on document close |
| **Size Limit** | None (unbounded) |
| **Persistence** | In-memory only, no disk serialization |
| **Sharing** | Global across extension, accessible to all providers |

### Memory Lifecycle

```mermaid
stateDiagram-v2
    [*] --> NotCached: Document not yet opened
    NotCached --> Cached: parseDocument() called
    Cached --> Cached: Document edited (re-parse)
    Cached --> Cached: Active editor changed (no re-parse)
    Cached --> NotCached: onDidCloseTextDocument
    NotCached --> [*]
    
    note right of Cached
        State stored in:
        parsedDocuments.get(uri)
    end note
    
    note right of NotCached
        State does not exist
        parsedDocuments.has(uri) == false
    end note
```

**Memory Considerations**:
- Large documents with many tokens consume more memory
- HTML generation is optional (controlled by `generate_html` parameter)
- No explicit size limits could lead to high memory usage with many open documents

**Sources**: [src/extension.ts:215-226](), [src/extension.ts:246-314](), [src/extension.ts:345-347]()

---

## State Consistency

### Single-Threaded Guarantee

JavaScript's single-threaded execution model guarantees that state updates from `parseDocument()` are atomic from the perspective of UI consumers. However, rapid edits can queue multiple parse operations.

### Parse Throttling

```mermaid
graph LR
    Edit1["Document Edit 1"] --> Parse1["parseDocument() call"]
    Edit2["Document Edit 2<br/>(during parse)"] --> Queue["Queued"]
    Edit3["Document Edit 3<br/>(during parse)"] --> Queue
    
    Parse1 --> Complete["Parse completes"]
    Queue --> Parse2["parseDocument() call"]
    Parse2 --> Complete2["Parse completes"]
```

**Behavior**: VS Code's event system naturally queues document change events. Each `onDidChangeTextDocument` event triggers a new `parseDocument()` call, which runs to completion before the next event is processed.

**Sources**: [src/extension.ts:197-203]()

### lastParsedUri Fallback

The `lastParsedUri` variable provides a fallback when no active editor exists:

```mermaid
graph TD
    Request["activeParsedDocument() called"] --> CheckEditor{Active editor exists?}
    
    CheckEditor -->|Yes| GetActive["parsedDocuments.get(activeUri)"]
    CheckEditor -->|No| GetLast["parsedDocuments.get(lastParsedUri)"]
    
    GetActive --> Return["Return parseoutput"]
    GetLast --> Return
```

**Use Case**: Supports UI components (like tree views) that need document data even when the editor is not focused.

**Sources**: [src/extension.ts:218-226]()

---

## Integration Points

### State Producers

| Producer | Function | Updates State |
|----------|----------|---------------|
| `parseDocument()` | Main parsing function | Sets entire parseoutput |
| `afterparser.parse()` | Core parser | Generates parseoutput structure |

**Sources**: [src/extension.ts:246-314](), [src/afterwriting-parser.ts:207-860]()

### State Consumers

| Consumer | Access Method | Data Used |
|----------|---------------|-----------|
| **FountainOutlineTreeDataProvider** | `activeParsedDocument()` | `properties.structure` |
| **FountainCharacterTreeDataProvider** | `activeParsedDocument()` | `properties.characters` |
| **FountainLocationTreeDataProvider** | `activeParsedDocument()` | `properties.locations` |
| **Live Preview** | Direct during parse | `scriptHtml`, `titleHtml` |
| **PDF Preview** | `parsedDocuments.get(uri)` | `tokens`, `properties` |
| **Statistics Panel** | `parsedDocuments.get(uri)` | All properties |
| **Status Bar** | Direct during parse | `lengthAction`, `lengthDialogue` |

**Sources**: [src/extension.ts:42-45](), [src/extension.ts:255-305]()

---

# Page: PDF Export System

# PDF Export System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/configloader.ts
- src/noisetexture.png
- src/pdf/pdf.ts
- src/pdf/pdfmaker.ts

</details>



## Purpose and Scope

The PDF Export System is responsible for converting parsed Fountain screenplay documents into formatted PDF files that conform to industry-standard screenplay formatting. This system handles font loading, page layout, text rendering with inline formatting (bold, italic, underline), scene numbering, title pages, dual dialogue, and various print profiles (US Letter, A4).

This document covers the PDF generation pipeline, configuration options, and rendering implementation. For information about the underlying document parsing, see [Fountain Document Processing](#3). For PDF preview functionality, see [PDF Preview](#5.2). For statistics generation during PDF export, see [Statistics System](#6).

## Architecture Overview

The PDF export system consists of three main components organized across two primary files:

| Component | File | Responsibility |
|-----------|------|----------------|
| Entry Point | `src/pdf/pdf.ts` | Document preparation, token filtering, line conversion |
| PDF Generator | `src/pdf/pdfmaker.ts` | PDF document creation, text rendering, page layout |
| Print Profiles | `src/pdf/print.ts` | Paper size definitions, margin specifications |

The system operates in three modes:
1. **File Export** - Writes PDF to disk at specified path
2. **Statistics Mode** - Generates page/line mapping without file output (`$STATS$`)
3. **Preview Mode** - Returns base64-encoded PDF for webview display (`$PREVIEW$`)

**PDF Export System Architecture**

```mermaid
graph TB
    subgraph "Entry Point: pdf.ts"
        GeneratePdf["GeneratePdf()"]
        Liner["Liner class"]
        TokenFilter["Token Filtering Logic"]
    end
    
    subgraph "Core Generator: pdfmaker.ts"
        Options["Options class"]
        initDoc["initDoc()"]
        generate["generate()"]
        finishDoc["finishDoc()"]
        get_pdf["get_pdf()"]
        get_pdf_stats["get_pdf_stats()"]
        get_pdf_base64["get_pdf_base64()"]
    end
    
    subgraph "External Dependencies"
        PDFDocument["PDFDocument (pdfkit)"]
        fontFinder["font-finder"]
        addTextbox["textbox-for-pdfkit"]
    end
    
    subgraph "Configuration"
        FountainConfig["FountainConfig"]
        ExportConfig["ExportConfig"]
        PrintProfile["PrintProfile (print.ts)"]
    end
    
    subgraph "Input/Output"
        ParsedDoc["parsedDocument"]
        PDFFile["PDF File"]
        PdfStats["pdfstats"]
        PdfAsBase64["PdfAsBase64"]
    end
    
    ParsedDoc --> GeneratePdf
    FountainConfig --> GeneratePdf
    ExportConfig --> GeneratePdf
    
    GeneratePdf --> TokenFilter
    TokenFilter --> Liner
    Liner --> Options
    
    PrintProfile --> Options
    Options --> get_pdf
    Options --> get_pdf_stats
    Options --> get_pdf_base64
    
    get_pdf --> initDoc
    get_pdf_stats --> initDoc
    get_pdf_base64 --> initDoc
    
    initDoc --> fontFinder
    initDoc --> PDFDocument
    
    initDoc --> generate
    generate --> addTextbox
    
    get_pdf --> finishDoc
    
    finishDoc --> PDFFile
    get_pdf_stats --> PdfStats
    get_pdf_base64 --> PdfAsBase64
```

**Sources:** [src/pdf/pdf.ts:1-102](), [src/pdf/pdfmaker.ts:1-917]()

## Generation Entry Point

The `GeneratePdf()` function serves as the main entry point for PDF generation. It accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `outputpath` | `string` | File path for output, or `"$STATS$"` / `"$PREVIEW$"` for special modes |
| `config` | `FountainConfig` | Configuration object with 36+ properties |
| `exportconfig` | `ExportConfig` | Highlighting settings for characters and changes |
| `parsedDocument` | `any` | Output from afterwriting-parser |
| `progress` | `vscode.Progress<...>` | Optional progress reporter |

**Token Filtering and Preparation Pipeline**

```mermaid
graph LR
    subgraph "Token Filtering: pdf.ts:29-66"
        ParsedTokens["parsedDocument.tokens"]
        FilterLoop["Token Filter Loop"]
        InvisibleSections["invisibleSections array"]
        FilteredTokens["Filtered Token Stream"]
    end
    
    subgraph "Filtering Rules"
        RemoveDualDialogue["Remove dual_dialogue_begin/end"]
        RemoveByConfig["Remove based on config flags:<br/>print_actions<br/>print_notes<br/>print_headers<br/>print_sections<br/>print_synopsis<br/>print_dialogues"]
        MergeEmpty["Merge consecutive separators<br/>if merge_empty_lines"]
        AddSpacing["Add separator if<br/>double_space_between_scenes"]
    end
    
    subgraph "Line Conversion: pdf.ts:80-85"
        LinerInstance["new Liner()"]
        LineMethod["liner.line()"]
        Lines["parsedDocument.lines"]
    end
    
    ParsedTokens --> FilterLoop
    FilterLoop --> RemoveDualDialogue
    FilterLoop --> RemoveByConfig
    FilterLoop --> MergeEmpty
    FilterLoop --> AddSpacing
    FilterLoop --> InvisibleSections
    FilterLoop --> FilteredTokens
    
    FilteredTokens --> LinerInstance
    LinerInstance --> LineMethod
    LineMethod --> Lines
```

**Sources:** [src/pdf/pdf.ts:9-102]()

### Title Page Metadata Extraction

The system extracts metadata from the parsed document's title page to override configuration settings:

```mermaid
graph TB
    TitlePage["parsedDocument.title_page['hidden']"]
    
    WatermarkToken["type: 'watermark'"]
    HeaderToken["type: 'header'"]
    FooterToken["type: 'footer'"]
    FontToken["type: 'font'"]
    
    ConfigOverride["Override config if not set"]
    
    TitlePage --> WatermarkToken
    TitlePage --> HeaderToken
    TitlePage --> FooterToken
    TitlePage --> FontToken
    
    WatermarkToken --> ConfigOverride
    HeaderToken --> ConfigOverride
    FooterToken --> ConfigOverride
    FontToken --> ConfigOverride
```

**Sources:** [src/pdf/pdf.ts:17-28]()

## PDF Document Initialization

The `initDoc()` function creates and configures a PDFKit document with custom text rendering methods.

**Document Initialization Flow**

```mermaid
graph TB
    subgraph "initDoc: pdfmaker.ts:97-327"
        CreateDoc["new PDFDocument()"]
        SetPaperSize["Set paper size:<br/>A4 or LETTER"]
        SetMargins["Set margins to 0<br/>(custom margins in print profile)"]
    end
    
    subgraph "Font Registration: pdfmaker.ts:119-146"
        LoadCourierPrime["Load Courier Prime fonts<br/>from /courierprime/"]
        CheckCustomFont["Check if custom font requested"]
        QueryFontFinder["fontFinder.listVariants()"]
        RegisterVariants["Register font variants:<br/>ScriptNormal<br/>ScriptBold<br/>ScriptOblique<br/>ScriptBoldOblique"]
    end
    
    subgraph "Custom Methods: pdfmaker.ts:151-287"
        reset_format["doc.reset_format()"]
        simple_text["doc.simple_text()"]
        format_text["doc.format_text()"]
        text2["doc.text2()"]
        text2withImages["doc.text2withImages()"]
    end
    
    CreateDoc --> SetPaperSize
    SetPaperSize --> SetMargins
    SetMargins --> LoadCourierPrime
    
    LoadCourierPrime --> CheckCustomFont
    CheckCustomFont --> QueryFontFinder
    QueryFontFinder --> RegisterVariants
    
    RegisterVariants --> reset_format
    reset_format --> simple_text
    simple_text --> format_text
    format_text --> text2
    text2 --> text2withImages
```

**Sources:** [src/pdf/pdfmaker.ts:97-327]()

### Font Registration System

The system registers four font variants for screenplay text:

| Font Name | Purpose | Default File |
|-----------|---------|--------------|
| `ScriptNormal` | Regular text | `courier-prime.ttf` |
| `ScriptBold` | Bold text (scene headers, character names) | `courier-prime-bold.ttf` |
| `ScriptOblique` | Italic text (parentheticals, notes) | `courier-prime-italic.ttf` |
| `ScriptBoldOblique` | Bold+Italic text | `courier-prime-bold-italic.ttf` |

When a custom font is specified in the title page (via `Font: <fontname>`), the system uses `font-finder` to locate installed system fonts and replace the variants if available. Font variants are matched by style property: `regular`, `bold`, `italic`, `boldItalic`.

**Sources:** [src/pdf/pdfmaker.ts:119-146]()

## Text Rendering System

The PDF generator implements a sophisticated text rendering pipeline that handles inline formatting markup.

### Format State Machine

The `doc.format_state` object tracks the current formatting state:

```typescript
doc.format_state = {
    bold: boolean,
    italic: boolean,
    underline: boolean,
    override_color: string | null
}
```

**Inline Markup Processing Pipeline**

```mermaid
graph TB
    subgraph "text2 Method: pdfmaker.ts:171-287"
        InputText["Input text with markup"]
        ExtractLinks["Extract links using regex.link"]
        SplitFormatting["Split by formatting tokens:<br/>*, **, ***, _, [[, ]]"]
        ProcessTokens["Process each token"]
    end
    
    subgraph "Token Processing: pdfmaker.ts:232-272"
        CheckToken{"Token type?"}
        Toggle1["***<br/>Toggle bold + italic"]
        Toggle2["**<br/>Toggle bold"]
        Toggle3["*<br/>Toggle italic"]
        Toggle4["_<br/>Toggle underline"]
        NoteStart["[[<br/>Set override_color"]
        NoteEnd["]]<br/>Clear override_color"]
        TextSegment["Text segment<br/>Create text object"]
    end
    
    subgraph "Text Object Creation: pdfmaker.ts:264-270"
        SelectFont["Select font based on state:<br/>ScriptBoldOblique<br/>ScriptBold<br/>ScriptOblique<br/>ScriptNormal"]
        CreateTextObj["Create textobject:<br/>{text, link, font, underline, color}"]
    end
    
    subgraph "Rendering: pdfmaker.ts:281-285"
        addTextboxCall["addTextbox(textobjects, doc, x, y, width)"]
    end
    
    InputText --> ExtractLinks
    ExtractLinks --> SplitFormatting
    SplitFormatting --> ProcessTokens
    ProcessTokens --> CheckToken
    
    CheckToken --> Toggle1
    CheckToken --> Toggle2
    CheckToken --> Toggle3
    CheckToken --> Toggle4
    CheckToken --> NoteStart
    CheckToken --> NoteEnd
    CheckToken --> TextSegment
    
    TextSegment --> SelectFont
    SelectFont --> CreateTextObj
    CreateTextObj --> addTextboxCall
```

**Sources:** [src/pdf/pdfmaker.ts:165-287]()

### Supported Markup

| Markup | Effect | Example |
|--------|--------|---------|
| `*text*` | Italic | `*This is italic*` |
| `**text**` | Bold | `**This is bold**` |
| `***text***` | Bold + Italic | `***This is both***` |
| `_text_` | Underline | `_This is underlined_` |
| `[[text]]` | Note color | `[[This is a note]]` |
| `\_` or `\*` | Escape character | `\*Not italic\*` |
| `text` | Hyperlink | `[Click here](http://example.com)` |

**Sources:** [src/pdf/pdfmaker.ts:221-226](), [src/pdf/pdfmaker.ts:233-246]()

## Main Generation Loop

The `generate()` function processes the line-by-line document and renders it to PDF.

**Generation Loop Structure**

```mermaid
graph TB
    subgraph "Setup: pdfmaker.ts:360-607"
        ExtractTitleMeta["Extract title/author metadata"]
        SetPDFInfo["Set doc.info properties"]
        RenderTitlePage["Render title page if enabled"]
        InitializeVars["Initialize variables:<br/>y=0, page=1<br/>scene_number, outline"]
    end
    
    subgraph "Line Processing Loop: pdfmaker.ts:612-843"
        ForEachLine["for each line in parsed.lines"]
        CheckLineType{"line.type?"}
        
        PageBreak["page_break<br/>Handle page breaks"]
        Separator["separator<br/>Increment y"]
        ContentLine["Other types<br/>Render content"]
    end
    
    subgraph "Page Break Handler: pdfmaker.ts:614-655"
        SceneContinuedBottom["Print (CONTINUED) if<br/>scene_continuation_bottom"]
        UpdateLineStruct["Update lineStructs map"]
        AddPage["doc.addPage()"]
        IncrementPage["page++"]
        SceneContinuedTop["Print scene continuation<br/>if scene_continuation_top"]
        PrintPageNumber["Print page number<br/>if show_page_numbers"]
        PrintWatermark["print_watermark()"]
        PrintHeaderFooter["print_header_and_footer()"]
    end
    
    subgraph "Content Rendering: pdfmaker.ts:665-826"
        GetTextColor["Get color from print profile"]
        GetTextProps["get_text_properties():<br/>highlight, bold, asteriskMargin"]
        CheckCentered{"line.type == 'centered'?"}
        CenterText["center() text"]
        CalculateFeed["Calculate feed position"]
        HandleSection["Process section tokens"]
        HandleSceneHeading["Process scene heading"]
        RenderText["doc.text2()"]
        RenderDualDialogue["Render dual dialogue<br/>if line.token.dual"]
        RenderSceneNumber["Render scene number<br/>if line.number"]
    end
    
    ExtractTitleMeta --> SetPDFInfo
    SetPDFInfo --> RenderTitlePage
    RenderTitlePage --> InitializeVars
    InitializeVars --> ForEachLine
    
    ForEachLine --> CheckLineType
    CheckLineType --> PageBreak
    CheckLineType --> Separator
    CheckLineType --> ContentLine
    
    PageBreak --> SceneContinuedBottom
    SceneContinuedBottom --> UpdateLineStruct
    UpdateLineStruct --> AddPage
    AddPage --> IncrementPage
    IncrementPage --> SceneContinuedTop
    SceneContinuedTop --> PrintPageNumber
    PrintPageNumber --> PrintWatermark
    PrintWatermark --> PrintHeaderFooter
    
    ContentLine --> GetTextColor
    GetTextColor --> GetTextProps
    GetTextProps --> CheckCentered
    CheckCentered --> CenterText
    CheckCentered --> CalculateFeed
    CalculateFeed --> HandleSection
    HandleSection --> HandleSceneHeading
    HandleSceneHeading --> RenderText
    RenderText --> RenderDualDialogue
    RenderDualDialogue --> RenderSceneNumber
```

**Sources:** [src/pdf/pdfmaker.ts:360-845]()

### Line Struct Tracking

When generating PDF statistics or preview mode, the system builds a `lineStruct` map that associates each source line number with its rendered location:

```typescript
type lineStruct = {
    sections: string[],      // Current section hierarchy
    scene: string,           // Current scene heading
    page: number,            // Page number
    cumulativeDuration: number  // Total duration up to this line
}
```

This mapping is created at three points:
1. **Page breaks** - [src/pdf/pdfmaker.ts:622-626]()
2. **Separators** - [src/pdf/pdfmaker.ts:658-662]()
3. **Content lines** - [src/pdf/pdfmaker.ts:827-832]()

**Sources:** [src/pdf/pdfmaker.ts:855-866]()

## Text Property Calculation

The `get_text_properties()` function determines rendering properties for each line based on configuration and export settings.

**Text Properties Logic**

```mermaid
graph TB
    subgraph "get_text_properties: pdfmaker.ts:677-699"
        BaseProps["general_text_properties:<br/>color, highlight=false<br/>bold=false, highlightcolor<br/>asteriskMargin=false"]
        CopyProps["Copy to new_text_properties"]
    end
    
    subgraph "Character Highlighting: pdfmaker.ts:679-690"
        IsCharacter{"line.type == 'character'?"}
        ExtractName["Extract character name<br/>trimCharacterExtension()"]
        CheckHighlighted{"character in<br/>highlighted_characters?"}
        SetHighlight["highlight = true<br/>highlightcolor = wordToColor()"]
        CheckEmbolden{"embolden_character_names?"}
        SetBold["bold = true"]
    end
    
    subgraph "Change Highlighting: pdfmaker.ts:691-697"
        IsChanged{"line.token.original_line in<br/>highlighted_changes.lines?"}
        CheckColor{"highlightColor<br/>defined?"}
        SetChangeHighlight["highlight = true<br/>highlightcolor = configured"]
        SetAsterisk["asteriskMargin = true"]
    end
    
    BaseProps --> CopyProps
    CopyProps --> IsCharacter
    
    IsCharacter --> ExtractName
    ExtractName --> CheckHighlighted
    CheckHighlighted --> SetHighlight
    SetHighlight --> CheckEmbolden
    CheckEmbolden --> SetBold
    
    CopyProps --> IsChanged
    IsChanged --> CheckColor
    CheckColor --> SetChangeHighlight
    SetChangeHighlight --> SetAsterisk
```

**Sources:** [src/pdf/pdfmaker.ts:677-699]()

## Title Page Rendering

The title page uses a 6-region layout system with flexible positioning.

**Title Page Layout Regions**

```mermaid
graph TB
    subgraph "Title Page: pdfmaker.ts:408-472"
        TL["TL (Top Left)<br/>parsed.title_page['tl']<br/>width: innerwidth/3<br/>align: left"]
        TC["TC (Top Center)<br/>parsed.title_page['tc']<br/>width: innerwidth/3<br/>align: center"]
        TR["TR (Top Right)<br/>parsed.title_page['tr']<br/>width: innerwidth/3<br/>align: right"]
        
        CC["CC (Center Center)<br/>parsed.title_page['cc']<br/>width: innerwidth<br/>align: center<br/>vertically centered"]
        
        BL["BL (Bottom Left)<br/>parsed.title_page['bl']<br/>width: innerwidth/2<br/>align: left"]
        BR["BR (Bottom Right)<br/>parsed.title_page['br']<br/>width: innerwidth/2<br/>align: right"]
    end
    
    Page["Page"] --> TL
    Page --> TC
    Page --> TR
    Page --> CC
    Page --> BL
    Page --> BR
```

Each region:
1. Extracts tokens from `parsed.title_page[region]`
2. Sorts by index using `helpers.sort_index`
3. Joins text with `\n\n` separator
4. Calculates height with `doc.heightOfString()`
5. Renders with `doc.text2()` including link support

The center-center region is vertically centered based on the heights of top and bottom regions.

**Sources:** [src/pdf/pdfmaker.ts:408-472]()

## Section and Scene Numbering

The system supports hierarchical section numbering and scene numbering with multiple display modes.

**Section Processing**

```mermaid
graph TB
    subgraph "processSection: pdfmaker.ts:716-744"
        GetLevel["current_section_level = token.level"]
        UpdateArray["currentSections.length = level - 1<br/>currentSections.push(text)"]
        CalcIndent["feed += level * section.level_indent"]
    end
    
    subgraph "Section Numbering: pdfmaker.ts:724-732"
        CheckNumbering{"number_sections?"}
        GenerateNumber["section_number(level)"]
        PrependNumber["text = number + '. ' + text"]
    end
    
    subgraph "Bookmark Creation: pdfmaker.ts:734-739"
        CheckBookmarks{"create_bookmarks?"}
        CheckInvisible{"invisible section?<br/>AND invisible_section_bookmarks?"}
        GetOutlineChild["getOutlineChild(outline, level-1, 0)"]
        AddItem["oc.addItem(text)"]
    end
    
    GetLevel --> UpdateArray
    UpdateArray --> CalcIndent
    CalcIndent --> CheckNumbering
    CheckNumbering --> GenerateNumber
    GenerateNumber --> PrependNumber
    PrependNumber --> CheckBookmarks
    CheckBookmarks --> CheckInvisible
    CheckInvisible --> GetOutlineChild
    GetOutlineChild --> AddItem
```

**Scene Number Rendering Modes**

| `scenes_numbers` | Left Number | Right Number |
|------------------|-------------|--------------|
| `'none'` | No | No |
| `'left'` | Yes | No |
| `'right'` | No | Yes |
| `'both'` | Yes | Yes |

Scene numbers are positioned using character-based offsets:
- **Left:** `feed - (scene_text_length + 4) * font_width`
- **Right:** `feed + (scene_heading.max + 1) * font_width`

**Sources:** [src/pdf/pdfmaker.ts:716-824](), [src/pdf/pdfmaker.ts:803-824]()

## Page Headers and Footers

The system renders custom headers and footers on each page, with special handling for scene continuation headers.

**Header/Footer Rendering: pdfmaker.ts:531-552**

```mermaid
graph LR
    CheckHeader{"print_header<br/>configured?"}
    CalcOffset["Calculate offset for<br/>continuation_header"]
    RenderHeader["doc.format_text() at<br/>y = page_number_top_margin - 0.1<br/>color: #777777"]
    
    CheckFooter{"print_footer<br/>configured?"}
    RenderFooter["doc.format_text() at<br/>y = page_height - 0.5<br/>color: #777777"]
    
    CheckHeader --> CalcOffset
    CalcOffset --> RenderHeader
    CheckFooter --> RenderFooter
```

The offset calculation ensures the header text doesn't overlap with scene continuation text by prepending blank spaces.

**Sources:** [src/pdf/pdfmaker.ts:531-552]()

## Watermark Rendering

Watermarks are rendered diagonally across the entire page using calculated font size and rotation.

**Watermark Calculation: pdfmaker.ts:555-584**

```mermaid
graph TB
    CheckWatermark{"print_watermark<br/>configured?"}
    CleanText["Remove underscores and<br/>bold/italic markers"]
    CalcDiagonal["diagonal = sqrt(width² + height²) - 4"]
    CalcAngle["angle = atan(height/width) * 180/π"]
    CalcFontSize["font_size = (1.667 * diagonal) / len * 72"]
    SetFontSize["doc.fontSize(font_size)"]
    RotateDoc["doc.rotate(angle)"]
    RenderText["doc.format_text() at (2, -font_size/2/72)<br/>color: #eeeeee"]
    RotateBack["doc.rotate(-angle)"]
    RestoreFontSize["doc.fontSize(12)"]
    
    CheckWatermark --> CleanText
    CleanText --> CalcDiagonal
    CalcDiagonal --> CalcAngle
    CalcAngle --> CalcFontSize
    CalcFontSize --> SetFontSize
    SetFontSize --> RotateDoc
    RotateDoc --> RenderText
    RenderText --> RotateBack
    RotateBack --> RestoreFontSize
```

**Sources:** [src/pdf/pdfmaker.ts:555-584]()

## Output Modes

The system supports three distinct output modes controlled by the `outputpath` parameter.

**Output Mode Routing: pdf.ts:96-101**

```mermaid
graph TB
    GeneratePdf["GeneratePdf(outputpath, ...)"]
    CheckPath{"outputpath value?"}
    
    ModeStats["outputpath == '$STATS$'"]
    ModePreview["outputpath == '$PREVIEW$'"]
    ModeFile["outputpath == filepath"]
    
    CallStats["pdfmaker.get_pdf_stats()"]
    CallPreview["pdfmaker.get_pdf_base64()"]
    CallFile["pdfmaker.get_pdf()"]
    
    ReturnStats["Return pdfstats:<br/>{pagecount, pagecountReal, linemap}"]
    ReturnPreview["Return PdfAsBase64:<br/>{data: base64, stats: pdfstats}"]
    WriteFile["Write to disk<br/>Show success notification"]
    
    GeneratePdf --> CheckPath
    CheckPath --> ModeStats
    CheckPath --> ModePreview
    CheckPath --> ModeFile
    
    ModeStats --> CallStats
    ModePreview --> CallPreview
    ModeFile --> CallFile
    
    CallStats --> ReturnStats
    CallPreview --> ReturnPreview
    CallFile --> WriteFile
```

**Sources:** [src/pdf/pdf.ts:96-101](), [src/pdf/pdfmaker.ts:847-917]()

### Statistics Mode

Returns a `pdfstats` object without generating a file:

```typescript
type pdfstats = {
    pagecount: number,        // Estimated page count
    pagecountReal: number,    // Actual page count after rendering
    linemap: Map<number, lineStruct>  // Line-to-page mapping
}
```

The `pagecountReal` is calculated by listening to the `'pageAdded'` event on the PDFDocument.

**Sources:** [src/pdf/pdfmaker.ts:872-882]()

### Preview Mode

Returns a base64-encoded PDF string with statistics:

```typescript
type PdfAsBase64 = {
    data: string,      // Base64-encoded PDF
    stats: pdfstats    // Page and line statistics
}
```

The base64 encoding is performed by piping the PDF stream through `Base64Encode` from the `base64-stream` package.

**Sources:** [src/pdf/pdfmaker.ts:884-917]()

### File Export Mode

Writes the PDF to disk using a custom stream implementation. The stream:
1. Collects PDF chunks in memory
2. Opens a file write stream when `end()` is called
3. Writes all chunks as base64-decoded buffers
4. Shows VS Code notification with "Open" and "Reveal in File Explorer" options
5. Handles errors (ENOENT, EPERM) with appropriate error messages

**Sources:** [src/pdf/pdfmaker.ts:27-95](), [src/pdf/pdfmaker.ts:339-342](), [src/pdf/pdfmaker.ts:847-853]()

## Dual Dialogue Rendering

Dual dialogue splits the page horizontally to render two characters speaking simultaneously.

**Dual Dialogue Layout: pdfmaker.ts:784-796**

```mermaid
graph TB
    CheckDual{"line.token.dual?"}
    
    subgraph "Right Column"
        ProcessRightLines["for each line in<br/>line.right_column"]
        CalcRightFeed["feed_right = (feed - left_margin) / 2<br/>+ (page_width - right_margin - left_margin) / 2"]
        RenderRight["doc.text2(right_line.text,<br/>feed_right, y_right++)"]
    end
    
    subgraph "Left Column"
        CalcLeftFeed["feed = feed - (feed - left_margin) / 2"]
        RenderLeft["doc.text2(text, feed, y)"]
    end
    
    CheckDual --> ProcessRightLines
    ProcessRightLines --> CalcRightFeed
    CalcRightFeed --> RenderRight
    
    CheckDual --> CalcLeftFeed
    CalcLeftFeed --> RenderLeft
```

The feed positions are calculated to split the usable page width in half while maintaining the character's relative position within their half.

**Sources:** [src/pdf/pdfmaker.ts:784-796]()

## Export Configuration

The `ExportConfig` class provides additional rendering options beyond the main `FountainConfig`.

**ExportConfig Structure: configloader.ts:42-45**

```typescript
class ExportConfig {
    highlighted_characters: Array<String>;
    highlighted_changes: { 
        lines: Array<number>, 
        highlightColor: Array<number> 
    };
}
```

| Property | Type | Purpose |
|----------|------|---------|
| `highlighted_characters` | `string[]` | Characters to highlight with color-coded backgrounds |
| `highlighted_changes.lines` | `number[]` | Line numbers to mark as changed |
| `highlighted_changes.highlightColor` | `number[]` | RGB array for change highlight color |

When a character is highlighted, the system:
1. Extracts the character name using `trimCharacterExtension()`
2. Removes any numbering prefix (e.g., "1 - ")
3. Generates a unique color using `wordToColor()`
4. Applies background highlight using `doc.highlight()`

When a line is marked as changed:
1. Applies the specified highlight color (if configured)
2. Renders an asterisk in the right margin using `asteriskMargin` property

**Sources:** [src/configloader.ts:42-45](), [src/pdf/pdfmaker.ts:679-697]()

## PDF Configuration Options

The `FountainConfig` class contains 26 PDF-specific settings accessed via the `fountain.pdf` namespace in VS Code settings.

### Print Control Settings

| Setting | Type | Description |
|---------|------|-------------|
| `print_title_page` | boolean | Include title page |
| `print_sections` | boolean | Include section headings |
| `print_synopsis` | boolean | Include synopsis text |
| `print_actions` | boolean | Include action lines |
| `print_headers` | boolean | Include scene headings |
| `print_dialogues` | boolean | Include dialogue |
| `print_notes` | boolean | Include notes marked with `[[ ]]` |

**Sources:** [src/configloader.ts:3-126]()

### Formatting Settings

| Setting | Type | Description |
|---------|------|-------------|
| `embolden_scene_headers` | boolean | Render scene headings in bold |
| `embolden_character_names` | boolean | Render character names in bold |
| `underline_scene_headers` | boolean | Underline scene headings |
| `show_page_numbers` | boolean | Display page numbers |
| `split_dialogue` | boolean | Allow dialogue to split across pages |
| `double_space_between_scenes` | boolean | Add extra separator between scenes |
| `merge_empty_lines` | boolean | Collapse consecutive separators |

**Sources:** [src/configloader.ts:92-112]()

### Scene and Section Settings

| Setting | Type | Values | Description |
|---------|------|--------|-------------|
| `scenes_numbers` | string | `'none'`, `'left'`, `'right'`, `'both'` | Scene number display mode |
| `number_sections` | boolean | - | Number section headings |
| `each_scene_on_new_page` | boolean | - | Force page break before each scene |

**Sources:** [src/configloader.ts:110-111]()

### Print Profile

| Setting | Type | Values | Description |
|---------|------|--------|-------------|
| `print_profile` | string | `'a4'`, `'usletter'` | Paper size and margins |

The print profile determines:
- Paper dimensions (A4: 210x297mm, US Letter: 8.5x11in)
- Top/bottom/left/right margins
- Font size and character width
- Line spacing and lines per page
- Feed positions for different element types (dialogue, character, parenthetical, etc.)

**Sources:** [src/pdf/pdfmaker.ts:80-85](), [src/pdf/pdf.ts:81]()

### Continuation Text

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `text_more` | string | `'(MORE)'` | Text for split dialogue continuation |
| `text_contd` | string | `"(CONT'D)"` | Text for character continuation |
| `text_scene_continued` | string | `'CONTINUED'` | Text for scene continuation |
| `scene_continuation_top` | boolean | - | Show scene continuation at top of page |
| `scene_continuation_bottom` | boolean | - | Show scene continuation at bottom of page |

**Sources:** [src/configloader.ts:116-120]()

### Bookmarks

| Setting | Type | Description |
|---------|------|-------------|
| `create_bookmarks` | boolean | Generate PDF bookmarks from sections/scenes |
| `invisible_section_bookmarks` | boolean | Include bookmarks for sections excluded by `print_sections: false` |

When enabled, the system builds a hierarchical bookmark tree using `doc.outline.addItem()`, with sections determining the hierarchy depth.

**Sources:** [src/configloader.ts:114-115](), [src/pdf/pdfmaker.ts:734-739]()

### Header and Footer

| Setting | Type | Description |
|---------|------|-------------|
| `print_header` | string | Text to display in page header |
| `print_footer` | string | Text to display in page footer |
| `print_watermark` | string | Text to display as diagonal watermark |

These can be set in VS Code settings or overridden via title page metadata using `Header:`, `Footer:`, or `watermark:` keys.

**Sources:** [src/configloader.ts:107-109](), [src/pdf/pdf.ts:21-24]()

---

# Page: PDF Generation Pipeline

# PDF Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/pdf/pdf.ts
- src/pdf/pdfmaker.ts

</details>



## Purpose and Scope

This document details the PDF generation pipeline in BetterFountain, covering the complete flow from parsed Fountain tokens to final PDF output. The pipeline transforms screenplay tokens into formatted PDF pages, handling page layout, text formatting, scene numbering, and various export options.

For configuration of PDF export settings, see [PDF Configuration Options](#4.2). For details on font registration and inline text markup processing, see [Font Handling and Text Rendering](#4.3). For information on how Fountain documents are parsed into tokens, see [Parser Implementation](#3.1).

**Sources:** [src/pdf/pdf.ts:1-103](), [src/pdf/pdfmaker.ts:1-917]()

---

## Pipeline Overview

The PDF generation pipeline consists of five main stages that execute sequentially:

```mermaid
graph TB
    Entry["GeneratePdf()<br/>(pdf.ts)"]
    Preprocess["Token Pre-processing<br/>Filter & Transform"]
    LineConv["Line Conversion<br/>Liner.line()"]
    Init["PDF Initialization<br/>initDoc()"]
    Generate["Content Generation<br/>generate()"]
    Finish["Finalization<br/>finishDoc() / toBase64()"]
    
    Entry --> Preprocess
    Preprocess --> LineConv
    LineConv --> Init
    Init --> Generate
    Generate --> Finish
    
    Finish --> FileOutput["File Output"]
    Finish --> Base64Output["Base64 Output<br/>(for preview)"]
    Finish --> StatsOutput["Statistics Output"]
```

**Sources:** [src/pdf/pdf.ts:9-102](), [src/pdf/pdfmaker.ts:847-917]()

---

## Entry Point and Modes

The `GeneratePdf` function in [src/pdf/pdf.ts:9-102]() serves as the main entry point and supports three output modes determined by the `outputpath` parameter:

| Output Path | Mode | Return Type | Function Called |
|-------------|------|-------------|-----------------|
| File path | File export | `void` | `pdfmaker.get_pdf()` |
| `"$STATS$"` | Statistics only | `Promise<pdfstats>` | `pdfmaker.get_pdf_stats()` |
| `"$PREVIEW$"` | Base64 preview | `Promise<PdfAsBase64>` | `pdfmaker.get_pdf_base64()` |

The function signature accepts these parameters:
- `outputpath: string` - Determines output mode
- `config: FountainConfig` - PDF configuration settings
- `exportconfig: ExportConfig` - Highlighting and export options
- `parsedDocument: any` - Parsed screenplay structure
- `progress?: vscode.Progress` - Optional progress reporter

**Sources:** [src/pdf/pdf.ts:9-102]()

---

## Stage 1: Token Pre-processing

Before line conversion, tokens are filtered and transformed based on configuration settings. This stage modifies `parsedDocument.tokens` in place.

```mermaid
graph LR
    Tokens["parsedDocument.tokens"]
    Filter["Filter Loop<br/>(current_index iteration)"]
    Remove["Remove tokens based on:<br/>print_actions<br/>print_notes<br/>print_headers<br/>print_sections<br/>print_synopsis<br/>print_dialogues<br/>merge_empty_lines"]
    InvisibleSections["Track invisible sections"]
    AddSpacing["Add scene spacing<br/>(double_space_between_scenes)"]
    CleanEnd["Remove trailing separators"]
    
    Tokens --> Filter
    Filter --> Remove
    Filter --> InvisibleSections
    Filter --> AddSpacing
    Filter --> CleanEnd
```

### Token Removal Logic

The pipeline removes tokens when [src/pdf/pdf.ts:36-51]():
- Dialogue boundary markers (`dual_dialogue_begin`, `dialogue_end`, etc.)
- Actions/transitions when `config.print_actions` is false
- Notes when `config.print_notes` is false
- Scene headings when `config.print_headers` is false
- Sections when `config.print_sections` is false
- Synopsis when `config.print_synopsis` is false
- Dialogue when `config.print_dialogues` is false
- Consecutive separators when `config.merge_empty_lines` is true

### Invisible Section Tracking

When sections are filtered out, they are stored in an `invisibleSections` array and later attached to the next scene heading as `current_token.invisibleSections` [src/pdf/pdf.ts:45-57](). This preserves section hierarchy for bookmark generation.

### Title Page Metadata Extraction

The pipeline extracts metadata from `parsedDocument.title_page.hidden` tokens [src/pdf/pdf.ts:17-28]():
- `watermark` - Watermark text
- `header` - Page header text
- `footer` - Page footer text
- `font` - Font family name (defaults to "Courier Prime")

**Sources:** [src/pdf/pdf.ts:29-86]()

---

## Stage 2: Line Conversion

The `Liner` class converts filtered tokens into printable lines with page layout information. This transformation is performed by `liner.line()` [src/pdf/pdf.ts:80-85]().

```mermaid
graph TB
    Tokens["Filtered Tokens"]
    Liner["fliner.Liner<br/>(helpers.default, print_dialogue_numbers)"]
    LineMethod["liner.line(tokens, options)"]
    Lines["parsedDocument.lines"]
    
    Tokens --> Liner
    Liner --> LineMethod
    LineMethod --> Lines
    
    PrintProfile["print_profiles[config.print_profile]"]
    TextOptions["text_more, text_contd"]
    SplitDialogue["split_dialogue"]
    
    PrintProfile --> LineMethod
    TextOptions --> LineMethod
    SplitDialogue --> LineMethod
```

### Line Method Options

The `liner.line()` call receives [src/pdf/pdf.ts:80-85]():
- `print` - Print profile from `print.print_profiles[config.print_profile || "a4"]`
- `text_more` - Text for page continuations (e.g., "(MORE)")
- `text_contd` - Text for continued dialogue (e.g., "(CONT'D)")
- `split_dialogue` - Whether to split long dialogue across pages

**Sources:** [src/pdf/pdf.ts:80-85](), [src/pdf/pdf.ts:12]()

---

## Stage 3: PDF Document Initialization

The `initDoc` function creates and configures a PDFKit document with custom fonts and text rendering methods.

```mermaid
graph TB
    InitDoc["initDoc(opts)"]
    CreateDoc["new PDFDocument(options)"]
    LoadFonts["Font Registration"]
    CustomMethods["Custom Text Methods"]
    
    InitDoc --> CreateDoc
    CreateDoc --> LoadFonts
    LoadFonts --> CustomMethods
    
    LoadFonts --> CourierPrime["Courier Prime<br/>(default)"]
    LoadFonts --> CustomFont["Custom Font Variants<br/>(if font != 'Courier Prime')"]
    
    CustomMethods --> ResetFormat["doc.reset_format()"]
    CustomMethods --> SimpleText["doc.simple_text()"]
    CustomMethods --> FormatText["doc.format_text()"]
    CustomMethods --> Text2["doc.text2()"]
    CustomMethods --> Text2Images["doc.text2withImages()"]
```

### PDFDocument Options

The document is created with [src/pdf/pdfmaker.ts:100-110]():
- `compress: false` - No compression
- `size` - Either 'A4' or 'LETTER' based on `print.paper_size`
- `margins` - All set to 0 (margins handled manually)

### Font Registration

The initialization process [src/pdf/pdfmaker.ts:119-146]():
1. Loads Courier Prime variants by default from `courierprime/` directory
2. Registers four font variants:
   - `ScriptNormal` - Regular weight
   - `ScriptBold` - Bold weight
   - `ScriptBoldOblique` - Bold italic
   - `ScriptOblique` - Italic
3. If `opts.font != "Courier Prime"`, uses `font-finder` to locate system font variants and override registrations

### Custom Text Rendering Methods

The document object is extended with custom methods [src/pdf/pdfmaker.ts:151-287]():

| Method | Purpose |
|--------|---------|
| `doc.reset_format()` | Resets format state (bold, italic, underline, color) |
| `doc.simple_text()` | Renders plain text without formatting |
| `doc.format_text()` | Renders text with temporary format state |
| `doc.text2()` | Main rendering method with inline markup support |
| `doc.text2withImages()` | Renders text with embedded images |

The `doc.format_state` object tracks [src/pdf/pdfmaker.ts:152-158]():
- `bold: boolean`
- `italic: boolean`
- `underline: boolean`
- `override_color: string | null`

**Sources:** [src/pdf/pdfmaker.ts:97-327]()

---

## Stage 4: Content Generation

The `generate` function iterates through `parsedDocument.lines` and renders each line to the PDF, handling page breaks, headers, footers, and various element types.

### Core Generation Loop

```mermaid
graph TB
    Generate["generate(doc, opts, lineStructs)"]
    SetupVars["Initialize variables:<br/>y, page, scene_number, etc."]
    PrintHeader["print_header_and_footer()"]
    PrintWatermark["print_watermark()"]
    TitlePage["Title Page Rendering<br/>(if cfg.print_title_page)"]
    MainLoop["lines.forEach(line)"]
    
    Generate --> SetupVars
    SetupVars --> PrintWatermark
    PrintWatermark --> PrintHeader
    PrintHeader --> TitlePage
    TitlePage --> MainLoop
    
    MainLoop --> PageBreak["line.type === 'page_break'"]
    MainLoop --> Separator["line.type === 'separator'"]
    MainLoop --> Element["Other Element Types"]
    
    PageBreak --> AddPage["doc.addPage()<br/>page++"]
    PageBreak --> SceneContinuation["Scene Continuation Header"]
    PageBreak --> PageNumber["Page Number"]
    
    Element --> Center["Centered Text"]
    Element --> SceneHeading["Scene Heading"]
    Element --> Section["Section"]
    Element --> Synopsis["Synopsis"]
    Element --> Character["Character"]
    Element --> Dialogue["Dialogue"]
    Element --> Other["Action, Transition, etc."]
```

### Line Type Processing

Each line type is processed differently [src/pdf/pdfmaker.ts:612-843]():

| Line Type | Processing |
|-----------|------------|
| `page_break` | Adds new page, renders continuation headers, page numbers |
| `separator` | Increments y position |
| `centered` | Centers text horizontally |
| `scene_heading` | Renders with scene numbers, bold/underline if configured |
| `section` | Updates section hierarchy, creates bookmarks |
| `synopsis` | Renders with indentation |
| `character` | Applies character highlighting if configured |
| `dialogue` | Handles dual dialogue columns |
| `transition` | Right-aligns text |
| `action` | Standard left-aligned text |

### Y-Position and Page Tracking

The generation maintains state variables [src/pdf/pdfmaker.ts:519-529]():
- `y` - Current vertical position in line units
- `page` - Current page number
- `scene_number` - Current scene number string
- `current_section_level` - Depth of current section
- `current_section_number` - Section numbering state
- `scene_continuations` - Map of scene continuation counts

### Line Structure Tracking

If `lineStructs` parameter is provided, the function populates it with metadata for each line [src/pdf/pdfmaker.ts:622-626](), [src/pdf/pdfmaker.ts:827-832]():

```typescript
lineStructs.set(line.token.line, {
    page: number,
    scene: string,
    sections: string[],
    cumulativeDuration: number
})
```

This structure is used for PDF preview navigation and statistics calculation.

**Sources:** [src/pdf/pdfmaker.ts:360-845]()

---

## Text Rendering with Inline Markup

The `doc.text2()` method processes inline Fountain markup for bold, italic, underline, and notes.

### Markup Parsing Flow

```mermaid
graph TB
    Text2["doc.text2(text, x, y, options)"]
    ExtractLinks["Extract Links<br/>regex.link"]
    SplitFormatting["Split by:<br/>*** ** * _ [[ ]]"]
    ProcessTokens["Process Format Tokens"]
    BuildObjects["Build textobjects[]"]
    AddTextbox["addTextbox(textobjects, doc, ...)"]
    
    Text2 --> ExtractLinks
    ExtractLinks --> SplitFormatting
    SplitFormatting --> ProcessTokens
    ProcessTokens --> BuildObjects
    BuildObjects --> AddTextbox
    
    ProcessTokens --> ToggleBold["** toggles bold"]
    ProcessTokens --> ToggleItalic["* toggles italic"]
    ProcessTokens --> ToggleBoldItalic["*** toggles both"]
    ProcessTokens --> ToggleUnderline["_ toggles underline"]
    ProcessTokens --> NoteColor["[[ ]] sets note color"]
```

### Format Token Recognition

The method splits text by these delimiters [src/pdf/pdfmaker.ts:221-226]():
- `\*` - Escaped asterisk (literal)
- `***` - Toggle bold and italic
- `**` - Toggle bold
- `*` - Toggle italic
- `\_` or `_` - Toggle underline
- `[[` - Start note formatting
- `]]` - End note formatting

### Text Object Structure

Each text segment is converted to an object [src/pdf/pdfmaker.ts:264-270]():

```typescript
{
    text: string,
    link: string | undefined,
    font: 'ScriptNormal' | 'ScriptBold' | 'ScriptOblique' | 'ScriptBoldOblique',
    underline: boolean,
    color: string
}
```

The `addTextbox` function from the `textbox-for-pdfkit` package renders these objects with proper font switching.

**Sources:** [src/pdf/pdfmaker.ts:165-287]()

---

## Title Page Rendering

If `cfg.print_title_page` is true and `parsed.title_page` exists, a title page is rendered before the script content [src/pdf/pdfmaker.ts:408-513]().

### Title Page Layout

The title page uses a 6-region layout:

```mermaid
graph TB
    subgraph "Title Page Layout"
        TL["Top Left<br/>title_page.tl"]
        TC["Top Center<br/>title_page.tc"]
        TR["Top Right<br/>title_page.tr"]
        CC["Center Center<br/>title_page.cc"]
        BL["Bottom Left<br/>title_page.bl"]
        BR["Bottom Right<br/>title_page.br"]
    end
```

### Region Processing

Each region is processed [src/pdf/pdfmaker.ts:415-471]():
1. Tokens sorted by `helpers.sort_index`
2. Text extracted and joined with `'\n\n'`
3. Height calculated using `doc.heightOfString()`
4. Rendered with appropriate alignment and width constraints

| Region | Width | Alignment |
|--------|-------|-----------|
| Top Left | innerwidth / 3 | left |
| Top Center | innerwidth / 3 | center |
| Top Right | innerwidth / 3 | right |
| Bottom Left | innerwidth / 2 | left |
| Bottom Right | innerwidth / 2 | right |
| Center Center | innerwidth | center (vertically centered) |

The center region is vertically positioned to remain centered between the top and bottom content [src/pdf/pdfmaker.ts:461-471]().

**Sources:** [src/pdf/pdfmaker.ts:408-513]()

---

## Page Headers, Footers, and Watermarks

### Headers and Footers

The `print_header_and_footer` function renders optional headers and footers [src/pdf/pdfmaker.ts:531-552]():
- Headers rendered at `print.page_number_top_margin - 0.1` inches
- Footers rendered at `print.page_height - 0.5` inches
- Both use gray color (`#777777`)
- Header adjusts spacing for scene continuation text

### Watermark Rendering

The `print_watermark` function creates a diagonal watermark [src/pdf/pdfmaker.ts:555-584]():
1. Removes underscores from watermark text
2. Calculates diagonal length: `sqrt(width² + height²)`
3. Computes rotation angle: `atan(height / width)`
4. Scales font size to fit diagonal
5. Rotates, renders at light gray (`#eeeeee`), and rotates back

**Sources:** [src/pdf/pdfmaker.ts:531-584]()

---

## Scene and Section Handling

### Scene Numbering

Scene numbers are rendered when `line.number` exists [src/pdf/pdfmaker.ts:803-824]():
- Applied bold/underline based on configuration
- Positioned based on `cfg.scenes_numbers` setting:
  - `'left'` - Left of scene heading
  - `'right'` - Right of scene heading
  - `'both'` - Both sides

### Section Bookmarks

Sections create PDF bookmarks when `cfg.create_bookmarks` is true [src/pdf/pdfmaker.ts:715-743]():
1. `processSection()` handles each section token
2. Updates `currentSections` array with section hierarchy
3. Calls `getOutlineChild()` to navigate bookmark tree
4. Adds bookmark item at appropriate depth
5. Invisible sections can be excluded via `cfg.invisible_section_bookmarks`

### Section Numbering

When `cfg.number_sections` is true, sections are numbered using `section_number()` generator function [src/pdf/pdfmaker.ts:724-732]():
- First occurrence: Generates new section number
- Subsequent lines: Adds spacing to align with first line

**Sources:** [src/pdf/pdfmaker.ts:715-824]()

---

## Dual Dialogue Rendering

When `line.token.dual` is true, dialogue is split into left and right columns [src/pdf/pdfmaker.ts:784-796]().

```mermaid
graph LR
    DualToken["line.token.dual === true"]
    LeftColumn["Left Column<br/>(main line content)"]
    RightColumn["line.right_column[]"]
    
    DualToken --> LeftColumn
    DualToken --> RightColumn
    
    LeftColumn --> AdjustLeft["feed -= (feed - left_margin) / 2"]
    RightColumn --> AdjustRight["feed_right = feed_right - offset<br/>feed_right += page_width / 2"]
    
    AdjustLeft --> RenderLeft["Render at adjusted feed"]
    AdjustRight --> RenderRight["Render each right_line"]
```

The algorithm:
1. Calculates adjusted `feed` for left column (shifted left by half the margin)
2. For each `right_line` in `line.right_column`:
   - Calculates `feed_right` based on line type
   - Shifts left by half margin, then right by half page width
   - Renders with independent y-position tracking

**Sources:** [src/pdf/pdfmaker.ts:784-796]()

---

## Character and Change Highlighting

The `get_text_properties` function determines text highlighting [src/pdf/pdfmaker.ts:677-699]():

### Character Highlighting

For character lines when `exportconfig.highlighted_characters` is populated [src/pdf/pdfmaker.ts:679-690]():
1. Extracts character name using `trimCharacterExtension()`
2. Removes scene numbering prefix (e.g., "1 - ")
3. Checks if character is in `highlighted_characters` array
4. If matched:
   - Sets `highlight: true`
   - Sets `highlightcolor` using `wordToColor(character)`
5. If `cfg.embolden_character_names`: Sets `bold: true`

### Change Highlighting

For any line when `exportconfig.highlighted_changes.lines` contains `line.token.original_line` [src/pdf/pdfmaker.ts:691-697]():
- Sets `highlight: true` if `highlightColor` is defined
- Sets `asteriskMargin: true` to render asterisk at right margin

The asterisk is rendered at [src/pdf/pdfmaker.ts:181-183]():
```typescript
doc.simple_text(' *', (print.page_width - print.right_margin)*72, 
                (y * 72) + doc.currentLineHeight()/1.25);
```

**Sources:** [src/pdf/pdfmaker.ts:677-699](), [src/pdf/pdfmaker.ts:181-183]()

---

## Stage 5: Finalization and Output

The final stage varies by output mode, determined in `GeneratePdf` entry point.

### File Output Mode

For standard file export [src/pdf/pdfmaker.ts:339-342](), [src/pdf/pdfmaker.ts:847-853]():

```mermaid
graph LR
    Generate["generate(doc, opts)"]
    FinishDoc["finishDoc(doc, filepath)"]
    CreateStream["create_simplestream(filepath)"]
    PipeChunks["Pipe PDF chunks"]
    WriteFile["fs.createWriteStream()"]
    ShowMessage["vscode.window.showInformationMessage()"]
    
    Generate --> FinishDoc
    FinishDoc --> CreateStream
    CreateStream --> PipeChunks
    PipeChunks --> WriteFile
    WriteFile --> ShowMessage
```

The `create_simplestream` function [src/pdf/pdfmaker.ts:27-95]():
1. Collects PDF chunks in memory array
2. On `end()` event, creates file write stream
3. Writes buffered chunks to file
4. Shows success message with "Open" and "Reveal in File Explorer" actions
5. Handles `ENOENT` (path not found) and `EPERM` (permission denied) errors

### Base64 Output Mode

For preview mode [src/pdf/pdfmaker.ts:904-917]():

```mermaid
graph LR
    Generate["generate(doc, opts, stats.linemap)"]
    DocEnd["doc.end()"]
    ToBase64["toBase64(doc)"]
    Base64Encode["Base64Encode stream"]
    Accumulate["Accumulate chunks"]
    Return["Return {data, stats}"]
    
    Generate --> DocEnd
    DocEnd --> ToBase64
    ToBase64 --> Base64Encode
    Base64Encode --> Accumulate
    Accumulate --> Return
```

The `toBase64` function [src/pdf/pdfmaker.ts:884-901]():
1. Pipes document through `Base64Encode` stream
2. Accumulates base64 chunks in `base64Value` string
3. Returns Promise that resolves with complete base64 string
4. Used for in-memory PDF preview in webview

### Statistics Output Mode

For statistics calculation [src/pdf/pdfmaker.ts:872-882]():
- Generates PDF without writing to disk
- Listens to `pageAdded` event to count actual pages
- Populates `stats.linemap` with line metadata
- Returns `pdfstats` object:

```typescript
{
    pagecount: number,        // Estimated page count
    pagecountReal: number,    // Actual page count
    linemap: Map<number, lineStruct>  // Line → page/scene mapping
}
```

**Sources:** [src/pdf/pdfmaker.ts:27-95](), [src/pdf/pdfmaker.ts:339-342](), [src/pdf/pdfmaker.ts:847-853](), [src/pdf/pdfmaker.ts:872-917]()

---

## Data Structures

### Options Type

The `Options` class encapsulates all parameters needed for PDF generation [src/pdf/pdfmaker.ts:15-22]():

```typescript
class Options {
    filepath: string;              // Output path or mode flag
    config: FountainConfig;        // PDF configuration
    parsed: any;                   // Parsed screenplay
    print: PrintProfile;           // Print profile settings
    font: string;                  // Font family name
    exportconfig: ExportConfig;    // Highlighting settings
}
```

### lineStruct Type

Tracks metadata for each line in the screenplay [src/pdf/pdfmaker.ts:855-860]():

```typescript
type lineStruct = {
    sections: string[],          // Section hierarchy
    scene: string,               // Current scene heading
    page: number,                // Page number
    cumulativeDuration: number   // Total duration up to this line
}
```

### pdfstats Type

Statistics returned by `get_pdf_stats` [src/pdf/pdfmaker.ts:862-866]():

```typescript
type pdfstats = {
    pagecount: number,                    // Estimated pages
    pagecountReal: number,                // Actual pages
    linemap: Map<number, lineStruct>     // Line metadata map
}
```

### PdfAsBase64 Type

Result of base64 preview generation [src/pdf/pdfmaker.ts:867-870]():

```typescript
type PdfAsBase64 = {
    data: string,      // Base64-encoded PDF
    stats: pdfstats    // Statistics
}
```

**Sources:** [src/pdf/pdfmaker.ts:15-22](), [src/pdf/pdfmaker.ts:855-870]()

---

## Function Reference

### Public API Functions

| Function | Location | Purpose | Return Type |
|----------|----------|---------|-------------|
| `GeneratePdf()` | [src/pdf/pdf.ts:9-102]() | Main entry point | `void` or `Promise` |
| `get_pdf()` | [src/pdf/pdfmaker.ts:847-853]() | Generate PDF file | `Promise<void>` |
| `get_pdf_stats()` | [src/pdf/pdfmaker.ts:872-882]() | Generate statistics | `Promise<pdfstats>` |
| `get_pdf_base64()` | [src/pdf/pdfmaker.ts:904-917]() | Generate base64 PDF | `Promise<PdfAsBase64>` |

### Internal Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `initDoc()` | [src/pdf/pdfmaker.ts:97-327]() | Initialize PDFDocument with fonts and custom methods |
| `generate()` | [src/pdf/pdfmaker.ts:360-845]() | Render all content to PDF |
| `finishDoc()` | [src/pdf/pdfmaker.ts:339-342]() | Finalize and write PDF to file |
| `create_simplestream()` | [src/pdf/pdfmaker.ts:27-95]() | Create write stream with error handling |
| `get_title_page_token()` | [src/pdf/pdfmaker.ts:345-358]() | Extract title page token by type |
| `clearFormatting()` | [src/pdf/pdfmaker.ts:329-333]() | Remove markup characters |
| `inline()` | [src/pdf/pdfmaker.ts:335-337]() | Convert newlines to spaces |
| `toBase64()` | [src/pdf/pdfmaker.ts:884-901]() | Convert PDF stream to base64 |
| `print_header_and_footer()` | [src/pdf/pdfmaker.ts:531-552]() | Render page headers/footers |
| `print_watermark()` | [src/pdf/pdfmaker.ts:555-584]() | Render diagonal watermark |
| `getOutlineChild()` | [src/pdf/pdfmaker.ts:588-600]() | Navigate PDF bookmark hierarchy |

**Sources:** [src/pdf/pdf.ts:9-102](), [src/pdf/pdfmaker.ts:27-917]()

---

## Integration with Other Systems

```mermaid
graph TB
    Parser["afterwriting-parser<br/>(See 3.1)"]
    Config["FountainConfig<br/>(See 4.2)"]
    ExportConfig["ExportConfig<br/>(See 4.2)"]
    
    Parser --> ParsedDoc["parsedDocument"]
    Config --> GeneratePdf["GeneratePdf()"]
    ExportConfig --> GeneratePdf
    ParsedDoc --> GeneratePdf
    
    GeneratePdf --> PreProcess["Token Pre-processing"]
    PreProcess --> Liner["fliner.Liner<br/>Line Conversion"]
    Liner --> PDFGen["PDF Generation"]
    
    PDFGen --> FileOut["File Export"]
    PDFGen --> Preview["PDF Preview<br/>(See 5.2)"]
    PDFGen --> Stats["Statistics<br/>(See 6.1)"]
    
    FontFinder["font-finder<br/>System Fonts"]
    PDFKit["pdfkit<br/>PDF Library"]
    TextboxPDFKit["textbox-for-pdfkit<br/>Text Rendering"]
    
    FontFinder --> PDFGen
    PDFKit --> PDFGen
    TextboxPDFKit --> PDFGen
```

The PDF generation pipeline integrates with:
- **Parser System** ([#3.1](#3.1)) - Consumes parsed tokens and structure
- **Configuration System** ([#4.2](#4.2)) - Uses FountainConfig and ExportConfig
- **PDF Preview** ([#5.2](#5.2)) - Provides base64-encoded PDFs
- **Statistics System** ([#6.1](#6.1)) - Generates line-to-page mappings

**Sources:** [src/pdf/pdf.ts:1-103](), [src/pdf/pdfmaker.ts:1-917]()

---

# Page: PDF Configuration Options

# PDF Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- package.json
- src/configloader.ts
- src/noisetexture.png
- src/pdf/pdf.ts
- src/pdf/pdfmaker.ts

</details>



## Purpose and Scope

This document provides a comprehensive reference for all PDF export configuration options in BetterFountain. It covers the configuration schema, loading mechanism, and how each setting influences PDF generation. For information about the PDF generation pipeline, see [PDF Generation Pipeline](#4.1). For font-specific configuration, see [Font Handling and Text Rendering](#4.3).

## Configuration Architecture

The PDF configuration system aggregates settings from multiple sources and applies them during the PDF generation pipeline.

**Configuration Flow Overview**

```mermaid
graph TB
    VSCodeSettings["VS Code Workspace Settings<br/>fountain.pdf.*<br/>fountain.general.*"]
    TitlePage["Title Page Metadata<br/>watermark:<br/>header:<br/>footer:<br/>font:"]
    
    getFountainConfig["getFountainConfig()<br/>configloader.ts:83-126"]
    FountainConfig["FountainConfig<br/>36 properties"]
    
    GeneratePdf["GeneratePdf()<br/>pdf/pdf.ts:9"]
    Options["pdfmaker.Options<br/>config property"]
    
    PDFGeneration["PDF Generation<br/>pdfmaker.generate()"]
    
    VSCodeSettings --> getFountainConfig
    TitlePage --> GeneratePdf
    
    getFountainConfig --> FountainConfig
    FountainConfig --> GeneratePdf
    GeneratePdf --> Options
    
    Options --> PDFGeneration
    
    TitlePage -.->|"overrides config<br/>if not set"| PDFGeneration
```

Sources: [src/configloader.ts:83-126](), [src/pdf/pdf.ts:9-102](), [src/pdf/pdfmaker.ts:15-22]()

## Configuration Sources

### Workspace Settings

Configuration is loaded from VS Code's workspace settings using the `fountain.pdf` and `fountain.general` namespaces. The `getFountainConfig()` function retrieves these settings and maps them to the `FountainConfig` class.

**Configuration Loading Process**

```mermaid
graph LR
    WorkspaceConfig["vscode.workspace<br/>.getConfiguration()"]
    PdfConfig["pdfConfig<br/>fountain.pdf.*"]
    GeneralConfig["generalConfig<br/>fountain.general.*"]
    
    FountainConfig["FountainConfig Object"]
    
    WorkspaceConfig --> PdfConfig
    WorkspaceConfig --> GeneralConfig
    
    PdfConfig --> FountainConfig
    GeneralConfig --> FountainConfig
```

Sources: [src/configloader.ts:83-126]()

### Title Page Metadata

The PDF generation process also reads configuration from special title page tokens embedded in the Fountain document:

| Metadata Field | Config Override | Description |
|----------------|-----------------|-------------|
| `watermark:` | `print_watermark` | Watermark text displayed across pages |
| `header:` | `print_header` | Text at top of each page |
| `footer:` | `print_footer` | Text at bottom of each page |
| `font:` | Font selection | Custom font family name |

These values override the workspace configuration if the workspace setting is empty.

Sources: [src/pdf/pdf.ts:17-28](), [src/pdf/pdf.ts:73-78]()

## Configuration Class Structure

The `FountainConfig` class contains 36 properties organized into general settings and PDF-specific settings.

**FountainConfig Class Properties**

```mermaid
classDiagram
    class FountainConfig {
        +refresh_stats_on_save: boolean
        +refresh_pdfpreview_on_save: boolean
        +number_scenes_on_save: boolean
        +embolden_scene_headers: boolean
        +embolden_character_names: boolean
        +show_page_numbers: boolean
        +split_dialogue: boolean
        +print_title_page: boolean
        +print_profile: string
        +double_space_between_scenes: boolean
        +print_sections: boolean
        +print_synopsis: boolean
        +print_actions: boolean
        +print_headers: boolean
        +print_dialogues: boolean
        +number_sections: boolean
        +use_dual_dialogue: boolean
        +print_notes: boolean
        +print_header: string
        +print_footer: string
        +print_watermark: string
        +scenes_numbers: string
        +each_scene_on_new_page: boolean
        +merge_empty_lines: boolean
        +print_dialogue_numbers: boolean
        +create_bookmarks: boolean
        +invisible_section_bookmarks: boolean
        +synchronized_markup_and_preview: boolean
        +preview_theme: string
        +preview_texture: boolean
        +text_more: string
        +text_contd: string
        +text_scene_continued: string
        +scene_continuation_top: boolean
        +scene_continuation_bottom: boolean
        +parenthetical_newline_helper: boolean
    }
```

Sources: [src/configloader.ts:3-40]()

## Configuration Categories

### General Settings

These settings control editor and preview behavior:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `refresh_stats_on_save` | boolean | `true` | Auto-refresh statistics panel on save |
| `refresh_pdfpreview_on_save` | boolean | `true` | Auto-refresh PDF preview on save |
| `number_scenes_on_save` | boolean | `false` | Auto-number scenes on save |
| `synchronized_markup_and_preview` | boolean | `true` | Sync editor and preview positions |
| `preview_theme` | string | `"vscode"` | Live preview theme (`"vscode"` or `"paper"`) |
| `preview_texture` | boolean | `true` | Show noise texture in preview |
| `parenthetical_newline_helper` | boolean | `true` | Auto-skip past closing parenthesis |

Sources: [package.json:119-158](), [src/configloader.ts:89-91](), [src/configloader.ts:121-124]()

### Text Formatting Settings

Settings that control the visual appearance of text in the PDF:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `embolden_scene_headers` | boolean | `true` | Make scene headers bold |
| `embolden_character_names` | boolean | `false` | Make character names bold |

**Application in PDF Generation**

```mermaid
graph TB
    Config["FountainConfig"]
    Generate["generate() function<br/>pdfmaker.ts:360"]
    
    SceneHeader["Scene Heading Processing<br/>line 757-767"]
    CharacterName["Character Name Processing<br/>line 679-689"]
    
    EmboldScenes{"cfg.embolden_scene_headers"}
    EmboldChars{"cfg.embolden_character_names"}
    
    AddBold["Wrap text in ** **"]
    SetBold["Set text_properties.bold = true"]
    
    Config --> Generate
    Generate --> SceneHeader
    Generate --> CharacterName
    
    SceneHeader --> EmboldScenes
    CharacterName --> EmboldChars
    
    EmboldScenes -->|true| AddBold
    EmboldChars -->|true| SetBold
```

Sources: [src/pdf/pdfmaker.ts:762-767](), [src/pdf/pdfmaker.ts:687-689](), [package.json:164-173]()

### Page Layout Settings

Settings that control page structure and numbering:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `show_page_numbers` | boolean | `true` | Display page numbers |
| `print_profile` | string | `"a4"` | Page dimensions (`"a4"` or `"usletter"`) |
| `print_title_page` | boolean | `true` | Include title page |
| `each_scene_on_new_page` | boolean | `false` | Force page break after each scene |
| `double_space_between_scenes` | boolean | `false` | Add extra space between scenes |

The `print_profile` setting selects between predefined print profiles that specify page dimensions, margins, and line spacing. These profiles are defined in `src/pdf/print.ts`.

Sources: [package.json:174-207](), [src/pdf/pdfmaker.ts:647-651](), [src/pdf/pdf.ts:81-85]()

### Content Filtering Settings

These settings control which screenplay elements are included in the PDF:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `print_actions` | boolean | `true` | Include action blocks |
| `print_headers` | boolean | `true` | Include scene headers |
| `print_dialogues` | boolean | `true` | Include dialogue |
| `print_sections` | boolean | `false` | Include section headers (marked with `#`) |
| `print_synopsis` | boolean | `false` | Include synopsis lines (marked with `=`) |
| `print_notes` | boolean | `false` | Include notes (text in `[[double brackets]]`) |

**Content Filtering Implementation**

```mermaid
graph TB
    ParsedDoc["parsedDocument.tokens[]"]
    FilterLoop["Token Filter Loop<br/>pdf.ts:33-66"]
    
    CheckType{"Token Type Check"}
    CheckConfig{"Config Check"}
    
    RemoveToken["Remove Token<br/>tokens.splice()"]
    KeepToken["Keep Token"]
    
    ParsedDoc --> FilterLoop
    FilterLoop --> CheckType
    
    CheckType -->|"action/transition"| CheckConfig
    CheckType -->|"note"| CheckConfig
    CheckType -->|"scene_heading"| CheckConfig
    CheckType -->|"section"| CheckConfig
    CheckType -->|"synopsis"| CheckConfig
    CheckType -->|"dialogue"| CheckConfig
    
    CheckConfig -->|"!config.print_*"| RemoveToken
    CheckConfig -->|"config.print_*"| KeepToken
```

Sources: [src/pdf/pdf.ts:36-52](), [package.json:218-247]()

### Scene Numbering Settings

Settings that control scene number display:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `scenes_numbers` | string | `"both"` | Scene number location: `"none"`, `"left"`, `"right"`, `"both"` |
| `number_sections` | boolean | `false` | Auto-number section headers |

Scene numbers are rendered in the PDF based on the `scenes_numbers` setting:

```mermaid
graph LR
    SceneNumber["Scene Number<br/>line.number"]
    Config["cfg.scenes_numbers"]
    
    None["No rendering"]
    Left["Render left of header"]
    Right["Render right of header"]
    Both["Render both sides"]
    
    Config -->|"none"| None
    Config -->|"left"| Left
    Config -->|"right"| Right
    Config -->|"both"| Both
    
    SceneNumber --> Config
```

Sources: [src/pdf/pdfmaker.ts:803-824](), [package.json:263-273]()

### Dialogue Settings

Settings specific to dialogue formatting:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `split_dialogue` | boolean | `true` | Allow dialogue to split across pages |
| `use_dual_dialogue` | boolean | `true` | Render dual dialogue in two columns |
| `print_dialogue_numbers` | boolean | `false` | Show dialogue line numbers |
| `text_more` | string | `"(MORE)"` | Text when dialogue continues to next page |
| `text_contd` | string | `"(CONT'D)"` | Text for continued character name |

The dialogue splitting mechanism uses these settings to handle page breaks:

Sources: [package.json:184-188](), [package.json:238-242](), [package.json:294-303](), [src/pdf/pdf.ts:80-85]()

### Dual Dialogue Layout

When `use_dual_dialogue` is enabled, the system renders dual dialogue blocks in two columns:

```mermaid
graph TB
    Token["Token with dual property"]
    CheckDual{"line.token.dual?"}
    
    LeftColumn["Left Column<br/>feed = original feed / 2"]
    RightColumn["Right Column<br/>feed = (width / 2) + (original / 2)"]
    
    Token --> CheckDual
    CheckDual -->|true| LeftColumn
    CheckDual -->|true| RightColumn
```

Sources: [src/pdf/pdfmaker.ts:784-796]()

### Scene Continuation Settings

Settings for displaying scene continuation indicators when scenes split across pages:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `scene_continuation_top` | boolean | `false` | Display "CONTINUED:" at top of page |
| `scene_continuation_bottom` | boolean | `false` | Display "(CONTINUED)" at bottom of page |
| `text_scene_continued` | string | `"CONTINUED"` | Text for scene continuation |

**Scene Continuation Implementation**

```mermaid
graph TB
    PageBreak["page_break token<br/>with scene_split flag"]
    
    BottomCheck{"cfg.scene_continuation_bottom<br/>&& line.scene_split"}
    TopCheck{"cfg.scene_continuation_top<br/>&& line.scene_split"}
    
    BottomText["Print '(CONTINUED)'<br/>at bottom of page"]
    TopText["Print 'CONTINUED:'<br/>at top of new page"]
    
    PageBreak --> BottomCheck
    BottomCheck -->|true| BottomText
    
    BottomText --> TopCheck
    TopCheck -->|true| TopText
```

Sources: [src/pdf/pdfmaker.ts:616-645](), [package.json:304-318]()

### Annotation Settings

Settings for headers, footers, watermarks, and bookmarks:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `print_header` | string | `""` | Text at top of each page |
| `print_footer` | string | `""` | Text at bottom of each page |
| `print_watermark` | string | `""` | Watermark across entire page |
| `create_bookmarks` | boolean | `true` | Generate PDF bookmarks for sections/scenes |
| `invisible_section_bookmarks` | boolean | `true` | Add bookmarks for hidden sections |

**Watermark Rendering**

The watermark is rendered diagonally across each page using rotation:

```mermaid
graph LR
    Watermark["cfg.print_watermark"]
    Calculate["Calculate diagonal length<br/>and rotation angle"]
    Rotate["doc.rotate(angle)"]
    Print["doc.format_text()"]
    Unrotate["doc.rotate(-angle)"]
    
    Watermark --> Calculate
    Calculate --> Rotate
    Rotate --> Print
    Print --> Unrotate
```

Sources: [src/pdf/pdfmaker.ts:555-584](), [package.json:248-293]()

### Line Processing Settings

Settings that affect how lines are processed:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `merge_empty_lines` | boolean | `true` | Combine consecutive empty lines into one |

This setting is applied during token filtering before PDF generation:

Sources: [src/pdf/pdf.ts:43](), [package.json:279-283]()

## Configuration Usage in PDF Generation

The configuration object flows through the PDF generation pipeline as follows:

**Configuration Flow in PDF Pipeline**

```mermaid
sequenceDiagram
    participant Client as "Extension/Command"
    participant PDF as "GeneratePdf()<br/>pdf.ts"
    participant Config as "getFountainConfig()"
    participant Filter as "Token Filter Loop"
    participant Liner as "Liner.line()"
    participant PDFMaker as "pdfmaker.generate()"
    
    Client->>Config: Get configuration
    Config-->>Client: FountainConfig
    
    Client->>PDF: GeneratePdf(config, parsed)
    
    Note over PDF: Read title page overrides<br/>for watermark/header/footer
    
    PDF->>Filter: Filter tokens based on config
    Note over Filter: Remove tokens if<br/>!print_actions, !print_notes, etc.
    
    PDF->>Liner: Line processing with config
    Note over Liner: Use print_profile,<br/>text_more, text_contd
    
    PDF->>PDFMaker: generate(doc, opts)
    Note over PDFMaker: Apply all formatting<br/>based on config
```

Sources: [src/pdf/pdf.ts:9-102](), [src/pdf/pdfmaker.ts:360-845]()

## Print Profiles

The `print_profile` setting selects between predefined page layout profiles:

| Profile | Paper Size | Description |
|---------|------------|-------------|
| `a4` | A4 (210mm × 297mm) | International standard paper size |
| `usletter` | Letter (8.5" × 11") | US standard paper size |

Each profile defines specific dimensions, margins, and line spacing parameters that are stored in the `print.print_profiles` object and accessed via the profile name.

Sources: [src/pdf/pdf.ts:81](), [src/pdf/pdfmaker.ts:98-108](), [package.json:194-202]()

## Configuration Schema Definition

The complete configuration schema is defined in `package.json` under the `contributes.configuration` section. This schema provides:

- Type validation for each setting
- Default values
- Description strings for VS Code's settings UI
- Enum constraints for settings like `print_profile` and `scenes_numbers`

**Schema Organization**

```mermaid
graph TB
    PackageJson["package.json<br/>contributes.configuration[]"]
    
    GeneralSettings["Fountain General Settings<br/>fountain.general.*<br/>lines 114-159"]
    PDFSettings["Fountain PDF Export<br/>fountain.pdf.*<br/>lines 160-320"]
    
    PackageJson --> GeneralSettings
    PackageJson --> PDFSettings
    
    GeneralSettings --> G1["refreshStatisticsOnSave"]
    GeneralSettings --> G2["refreshPdfPreviewOnSave"]
    GeneralSettings --> G3["numberScenesOnSave"]
    GeneralSettings --> G4["previewTheme"]
    GeneralSettings --> G5["previewTexture"]
    
    PDFSettings --> P1["emboldenSceneHeaders"]
    PDFSettings --> P2["showPageNumbers"]
    PDFSettings --> P3["printProfile"]
    PDFSettings --> P4["printSections"]
    PDFSettings --> P5["...26 more settings"]
```

Sources: [package.json:114-320]()

## ExportConfig Class

In addition to `FountainConfig`, the `ExportConfig` class provides settings for special export modes:

```mermaid
classDiagram
    class ExportConfig {
        +highlighted_characters: Array~String~
        +highlighted_changes: Object
    }
    
    class HighlightedChanges {
        +lines: Array~number~
        +highlightColor: Array~number~
    }
    
    ExportConfig --> HighlightedChanges
```

These settings enable:
- **Character highlighting**: Highlight specific character names and their dialogue
- **Change tracking**: Highlight modified lines with revision marks

Sources: [src/configloader.ts:42-45](), [src/pdf/pdfmaker.ts:679-697]()

## Configuration Best Practices

### Overriding via Title Page

To override settings for a specific screenplay without changing workspace settings, use title page metadata:

```fountain
Title: My Screenplay
Author: John Doe
watermark: DRAFT
header: CONFIDENTIAL
footer: © 2024 John Doe
font: Courier
```

### Profile Selection

Choose the appropriate print profile based on your target output:
- Use `a4` for international distribution
- Use `usletter` for US-based production

### Performance Considerations

Settings that disable content (`print_actions: false`, `print_notes: false`) reduce PDF generation time by filtering tokens before line processing.

Sources: [src/pdf/pdf.ts:36-66]()

---

# Page: Font Handling and Text Rendering

# Font Handling and Text Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/pdf/pdf.ts
- src/pdf/pdfmaker.ts

</details>



This document details the font registration, text formatting, and inline markup processing systems used in PDF generation. It covers how fonts are discovered and loaded, the text rendering pipeline with format state management, and the processing of Fountain's inline formatting markup.

For the overall PDF generation pipeline, see [PDF Generation Pipeline](#4.1). For PDF configuration options that affect text rendering, see [PDF Configuration Options](#4.2).

## Overview

The font handling and text rendering system extends PDFKit's basic text capabilities to support:
- Custom font loading with automatic variant discovery
- Inline markup processing (bold, italic, underline)
- Format state management across text fragments
- Highlighting and color overrides
- Link handling and escape sequences

All font and text rendering logic is implemented in the `initDoc()` function [src/pdf/pdfmaker.ts:97-327]() which augments the PDFKit document object with custom text methods.

## Font Registration System

### Default Font Loading

The system uses **Courier Prime** as the default screenplay font, loaded from bundled TrueType files:

```mermaid
graph TB
    subgraph "Font Loading Process"
        InitDoc["initDoc()<br/>pdfmaker.ts:97"]
        DefaultPath["Courier Prime Directory<br/>../courierprime/"]
        
        Regular["courier-prime.ttf"]
        Bold["courier-prime-bold.ttf"]
        BoldItalic["courier-prime-bold-italic.ttf"]
        Italic["courier-prime-italic.ttf"]
    end
    
    subgraph "PDFKit Font Registry"
        ScriptNormal["ScriptNormal"]
        ScriptBold["ScriptBold"]
        ScriptBoldOblique["ScriptBoldOblique"]
        ScriptOblique["ScriptOblique"]
    end
    
    InitDoc --> DefaultPath
    DefaultPath --> Regular
    DefaultPath --> Bold
    DefaultPath --> BoldItalic
    DefaultPath --> Italic
    
    Regular --> ScriptNormal
    Bold --> ScriptBold
    BoldItalic --> ScriptBoldOblique
    Italic --> ScriptOblique
```

**Sources:** [src/pdf/pdfmaker.ts:122-126]()

The font path is constructed relative to the compiled output directory:
```typescript
var fp = __dirname.slice(0, __dirname.lastIndexOf(path.sep)) + path.sep + 'courierprime' + path.sep
```

### Custom Font Discovery

When a user specifies a custom font via the title page `Font:` metadata field, the system uses the `font-finder` package to locate installed system fonts and their variants:

```mermaid
sequenceDiagram
    participant Init as "initDoc()"
    participant FontFinder as "font-finder.listVariants()"
    participant PDFKit as "doc.registerFont()"
    
    Note over Init: Font specified in opts.font<br/>(from title page)
    
    Init->>FontFinder: listVariants(opts.font)
    FontFinder-->>Init: variants array
    
    loop For each variant
        alt variant.style == "regular"
            Init->>PDFKit: registerFont('ScriptNormal', path)
        else variant.style == "bold"
            Init->>PDFKit: registerFont('ScriptBold', path)
        else variant.style == "italic"
            Init->>PDFKit: registerFont('ScriptOblique', path)
        else variant.style == "boldItalic"
            Init->>PDFKit: registerFont('ScriptBoldOblique', path)
        end
    end
    
    Note over Init: Fallback to Courier Prime<br/>for missing variants
```

**Sources:** [src/pdf/pdfmaker.ts:127-145](), [src/pdf/pdf.ts:16-28]()

The font name is extracted from the parsed title page in `pdf.ts`:
```typescript
if (parsedDocument.title_page['hidden'][index].type == "font")
    font = parsedDocument.title_page['hidden'][index].text;
```

### Font Variant Mapping

| Fountain Markup | Format State | Font Name |
|-----------------|--------------|-----------|
| Plain text | `bold: false, italic: false` | `ScriptNormal` |
| `**text**` | `bold: true, italic: false` | `ScriptBold` |
| `*text*` | `bold: false, italic: true` | `ScriptOblique` |
| `***text***` | `bold: true, italic: true` | `ScriptBoldOblique` |

**Sources:** [src/pdf/pdfmaker.ts:247-254]()

## Text Rendering Methods

The `initDoc()` function augments the PDFKit document with three text rendering methods, each serving a different purpose:

```mermaid
graph LR
    subgraph "Text Rendering Methods"
        SimpleText["doc.simple_text()<br/>No formatting"]
        FormatText["doc.format_text()<br/>Resets format state"]
        Text2["doc.text2()<br/>Main renderer<br/>with format state"]
        Text2Images["doc.text2withImages()<br/>With inline images<br/>(incomplete)"]
    end
    
    subgraph "Use Cases"
        PageNum["Page numbers"]
        Headers["Headers/footers"]
        Body["Body text<br/>with markup"]
        Images["Experimental"]
    end
    
    PageNum --> SimpleText
    Headers --> FormatText
    Body --> Text2
    Images --> Text2Images
    
    style Text2Images fill:#ddd
```

**Sources:** [src/pdf/pdfmaker.ts:161-324]()

### simple_text()

Basic text rendering without any formatting processing. Used for page numbers and scene continuation headers where markup should not be interpreted:

```typescript
doc.simple_text = function () {
    doc.font('ScriptNormal');
    doc.text.apply(doc, arguments);
};
```

**Sources:** [src/pdf/pdfmaker.ts:161-164]()

### format_text()

Renders text with inline formatting but resets the format state afterward. Used for headers and footers to prevent format state leakage:

```typescript
doc.format_text = function (text: string, x: number, y: number, options: any) {
    var cache_current_state = doc.format_state;
    doc.reset_format();
    doc.text2(text, x, y, options);
    doc.format_state = cache_current_state;
};
```

**Sources:** [src/pdf/pdfmaker.ts:165-170]()

### text2()

The main text rendering method that processes inline markup and maintains format state. This is where the complex text formatting pipeline executes.

**Sources:** [src/pdf/pdfmaker.ts:171-287]()

## Format State Management

The document maintains a format state object that tracks active formatting modes:

```typescript
doc.format_state = {
    bold: false,
    italic: false,
    underline: false,
    override_color: null
};
```

**Sources:** [src/pdf/pdfmaker.ts:152-157]()

```mermaid
stateDiagram-v2
    [*] --> Normal: reset_format()
    
    Normal --> Bold: **
    Bold --> Normal: **
    
    Normal --> Italic: *
    Italic --> Normal: *
    
    Normal --> BoldItalic: ***
    BoldItalic --> Normal: ***
    
    Bold --> BoldItalic: *
    BoldItalic --> Bold: *
    
    Italic --> BoldItalic: **
    BoldItalic --> Italic: **
    
    Normal --> Underline: _
    Underline --> Normal: _
    Bold --> BoldUnderline: _
    Italic --> ItalicUnderline: _
    
    Normal --> Note: [[
    Note --> Normal: ]]
    
    note right of Note
        override_color set
        to note color
    end note
```

**Sources:** [src/pdf/pdfmaker.ts:151-159](), [src/pdf/pdfmaker.ts:233-246]()

## Inline Markup Processing Pipeline

The `text2()` method implements a multi-stage text processing pipeline:

```mermaid
graph TD
    Input["Input Text<br/>with markup"]
    
    LinkExtract["Link Extraction<br/>regex.link.exec()"]
    LinkStore["Store link positions<br/>and URLs"]
    LinkClean["Remove markdown<br/>keep text only"]
    
    Split1["Split by links<br/>into segments"]
    Split2["Sub-split each segment<br/>by format markers"]
    
    StateProcess["Process each token<br/>update format_state"]
    
    BuildObjects["Build textobjects array<br/>with font/underline/color"]
    
    Render["addTextbox()<br/>render to PDF"]
    
    Input --> LinkExtract
    LinkExtract --> LinkStore
    LinkExtract --> LinkClean
    LinkClean --> Split1
    Split1 --> Split2
    Split2 --> StateProcess
    StateProcess --> BuildObjects
    BuildObjects --> Render
```

**Sources:** [src/pdf/pdfmaker.ts:171-287]()

### Stage 1: Link Extraction

Links are extracted and cleaned while preserving their positions for later processing:

```typescript
var links: { start: number, length: number, url: string }[] = [];
if (options.links) {
    let match;
    while ((match = regex.link.exec(text)) !== null) {
        var trimmed = match[3];
        links.push({
            start: match.index,
            length: trimmed.length,
            url: match[6]
        });
        text = text.slice(0, match.index) + match[3] + text.slice(match.index + match[0].length);
    }
}
```

**Sources:** [src/pdf/pdfmaker.ts:188-202]()

### Stage 2: Text Segmentation

The text is split into segments, first by link boundaries, then by formatting markers:

| Regex Pattern | Purpose |
|---------------|---------|
| `(\\\*)` | Escaped asterisk |
| `(\*{1,3})` | Bold/italic markers (1-3 asterisks) |
| `(\\?_)` | Underline marker (with optional escape) |
| `(\[\[)` | Note opening |
| `(\]\])` | Note closing |

**Sources:** [src/pdf/pdfmaker.ts:203-226]()

```typescript
// Split by links first
for (let i = 0; i < links.length; i++) {
    split_for_formatting.push(text.slice(prevlink, links[i].start));
    split_for_formatting.push(text.slice(links[i].start, links[i].start + links[i].length));
    prevlink = links[i].start + links[i].length;
}

// Then split each segment by formatting markers
for (let i = 0; i < split_for_formatting.length; i++) {
    var innersplit = split_for_formatting[i].split(/(\\\*)|(\*{1,3})|(\\?_)|(\[\[)|(\]\])/g).filter(function (a) {
        return a;
    });
    split_for_formatting.splice(i, 1, ...innersplit);
}
```

### Stage 3: Format State Processing

Each text fragment is processed sequentially, updating the format state when markers are encountered:

```typescript
for (var i = 0; i < split_for_formatting.length; i++) {
    var elem = split_for_formatting[i];
    if (elem === '***') {
        doc.format_state.italic = !doc.format_state.italic;
        doc.format_state.bold = !doc.format_state.bold;
    } else if (elem === '**') {
        doc.format_state.bold = !doc.format_state.bold;
    } else if (elem === '*') {
        doc.format_state.italic = !doc.format_state.italic;
    } else if (elem === '_') {
        doc.format_state.underline = !doc.format_state.underline;
    } else if (elem === '[[') {
        doc.format_state.override_color = (print.note && print.note.color) || '#000000';
    } else if (elem === ']]') {
        doc.format_state.override_color = null;
    }
    // ...process text fragment
}
```

**Sources:** [src/pdf/pdfmaker.ts:231-272]()

### Stage 4: Text Object Construction

For each text fragment, a text object is created with computed properties:

```typescript
textobjects.push({
    text: elem,
    link: linkurl,
    font: font,  // ScriptNormal, ScriptBold, etc.
    underline: linkurl || doc.format_state.underline,
    color: doc.format_state.override_color ? doc.format_state.override_color : color
});
```

**Sources:** [src/pdf/pdfmaker.ts:264-270]()

### Stage 5: Rendering

The array of text objects is passed to the `addTextbox` function from the `textbox-for-pdfkit` package, which handles the actual rendering with proper text flow and alignment:

```typescript
addTextbox(textobjects, doc, x * 72, y * 72, width * 72, {
    lineBreak: options.line_break,
    align: options.align,
    baseline: 'top'
});
```

**Sources:** [src/pdf/pdfmaker.ts:281-285]()

## Text Properties and Options

The `text2()` method accepts an options object that controls various rendering behaviors:

| Option | Type | Purpose |
|--------|------|---------|
| `color` | string | Base text color (default: 'black') |
| `highlight` | boolean | Enable background highlighting |
| `highlightcolor` | array | RGB color for highlight background |
| `asteriskMargin` | boolean | Add asterisk in right margin for changes |
| `links` | boolean | Enable link extraction and rendering |
| `bold` | boolean | Force bold rendering |
| `width` | number | Text box width in inches |
| `line_break` | boolean | Allow line breaks |
| `align` | string | Text alignment ('left', 'center', 'right') |

**Sources:** [src/pdf/pdfmaker.ts:165-285]()

### Dynamic Text Properties

Text properties are computed dynamically based on the line type and export configuration:

```mermaid
graph TB
    GetProps["get_text_properties()"]
    
    CharCheck{"line.type ==<br/>'character'?"}
    HighlightCheck{"character in<br/>highlighted_characters?"}
    BoldCheck{"embolden_character_names?"}
    
    ChangeCheck{"line in<br/>highlighted_changes?"}
    
    SetHighlight["Set highlight = true<br/>highlightcolor = wordToColor()"]
    SetBold["Set bold = true"]
    SetAsterisk["Set asteriskMargin = true"]
    
    Return["Return text_properties"]
    
    GetProps --> CharCheck
    CharCheck -->|Yes| HighlightCheck
    HighlightCheck -->|Yes| SetHighlight
    CharCheck -->|Yes| BoldCheck
    BoldCheck -->|Yes| SetBold
    
    CharCheck -->|No| ChangeCheck
    HighlightCheck -->|No| ChangeCheck
    BoldCheck -->|No| ChangeCheck
    
    ChangeCheck -->|Yes| SetAsterisk
    
    SetHighlight --> ChangeCheck
    SetBold --> ChangeCheck
    SetAsterisk --> Return
    ChangeCheck -->|No| Return
```

**Sources:** [src/pdf/pdfmaker.ts:677-699]()

The function processes:
1. **Character highlighting**: Highlights character names based on export configuration
2. **Character name bolding**: Optionally emboldens character names
3. **Change tracking**: Marks changed lines with asterisks in the right margin

```typescript
function get_text_properties(lline = line, expcfg = exportcfg, old_text_properties = general_text_properties) {
    var new_text_properties = Object.assign({}, old_text_properties)
    if (!!expcfg && lline.type === 'character') {
        var character = trimCharacterExtension(lline.text)
        character = character.replace(/([0-9]* - )/, "");
        if (!!expcfg.highlighted_characters && expcfg.highlighted_characters.includes(character)) {
            new_text_properties.highlight = true;
            new_text_properties.highlightcolor = wordToColor(character);
        };
        if(cfg.embolden_character_names){
            new_text_properties.bold = true;
        }
    };
    if (!!expcfg && !!expcfg.highlighted_changes.lines && lline.token.original_line && 
        expcfg.highlighted_changes.lines.includes(lline.token.original_line)) {
        if(expcfg.highlighted_changes.highlightColor != undefined){
            new_text_properties.highlight = true;
            new_text_properties.highlightcolor = expcfg.highlighted_changes.highlightColor;
        }
        new_text_properties.asteriskMargin = true;
    };
    return new_text_properties
}
```

## Special Text Formatting

### Scene Headers and Transitions

Scene headers and transitions receive special formatting treatment during the generation process:

```typescript
if (line.type === "scene_heading") {
    if (cfg.embolden_scene_headers) {
        text = '**' + text + '**';
    }
    if (cfg.underline_scene_headers) {
        text = '_' + text + '_';
    }
}

if (line.type === "transition") {
    feed = print.action.feed + print.action.max * print.font_width - line.text.length * print.font_width;
}
```

**Sources:** [src/pdf/pdfmaker.ts:757-768](), [src/pdf/pdfmaker.ts:711-713]()

### Centered Text

Centered text is rendered using a helper function that calculates the horizontal position:

```typescript
var center = function (txt: string, y: number) {
    var txt_length = txt.replace(/\*/g, '').replace(/_/g, '').length;
    var feed = (print.page_width - txt_length * print.font_width) / 2;
    doc.text2(txt, feed, y);
};
```

**Sources:** [src/pdf/pdfmaker.ts:378-382]()

### Dual Dialogue

Dual dialogue splits the page width and renders both columns with adjusted feed positions:

```typescript
if (line.token && line.token.dual) {
    if (line.right_column) {
        line.right_column.forEach(function (right_line: any) {
            var feed_right = (print[right_line.type] || {}).feed || print.action.feed;
            feed_right -= (feed_right - print.left_margin) / 2;
            feed_right += (print.page_width - print.right_margin - print.left_margin) / 2;
            var right_text_properties = get_text_properties(right_line);
            doc.text2(right_line.text, feed_right, print.top_margin + print.font_height * y_right++, right_text_properties);
        });
    }
    feed -= (feed - print.left_margin) / 2;
}
```

**Sources:** [src/pdf/pdfmaker.ts:784-796]()

## Integration with PDF Generation

The font and text rendering systems integrate into the main PDF generation flow:

```mermaid
graph TB
    GeneratePdf["GeneratePdf()<br/>pdf.ts:9"]
    InitDoc["initDoc()<br/>Register fonts<br/>Add text methods"]
    Generate["generate()<br/>Process lines"]
    
    FinishDoc["finishDoc()<br/>Write to disk"]
    
    TitlePage["Extract font from<br/>title page metadata"]
    FontDiscovery["font-finder.listVariants()"]
    RegisterFont["doc.registerFont()"]
    
    ProcessLine["For each line"]
    GetProperties["get_text_properties()"]
    ApplyFormat["Apply scene header/<br/>transition formatting"]
    RenderText["doc.text2()"]
    
    GeneratePdf --> TitlePage
    TitlePage --> InitDoc
    InitDoc --> FontDiscovery
    FontDiscovery --> RegisterFont
    RegisterFont --> Generate
    
    Generate --> ProcessLine
    ProcessLine --> GetProperties
    GetProperties --> ApplyFormat
    ApplyFormat --> RenderText
    
    RenderText -->|Next line| ProcessLine
    ProcessLine -->|Done| FinishDoc
```

**Sources:** [src/pdf/pdf.ts:9-102](), [src/pdf/pdfmaker.ts:97-327](), [src/pdf/pdfmaker.ts:360-845]()

## Escape Sequences

The system supports escape sequences for literal rendering of markup characters:

| Escape Sequence | Result |
|-----------------|--------|
| `\*` | Literal asterisk (not bold/italic) |
| `\_` | Literal underscore (not underline) |

Processing occurs during the format state loop:

```typescript
if (elem === '\\_' || elem === '\\*') {
    elem = elem.substr(1, 1);
}
```

**Sources:** [src/pdf/pdfmaker.ts:255-257]()

## Note Formatting

Notes (enclosed in `[[double brackets]]`) receive special color treatment:

1. The opening `[[` sets `override_color` to the configured note color
2. All text until `]]` is rendered in the override color
3. The closing `]]` clears the override color

Optional italic formatting for notes can be applied by the print profile:

```typescript
if (print.note.italic) {
    text = text.replace(/\[\[/g, '*[[').replace(/\]\]/g, ']]*');
}
```

**Sources:** [src/pdf/pdfmaker.ts:185-187](), [src/pdf/pdfmaker.ts:242-245]()

## Experimental Features

### text2withImages()

An incomplete implementation exists for rendering inline images within text. The function splits text by link patterns and attempts to identify image links, but the rendering logic is not fully implemented:

```typescript
doc.text2withImages = function (text: string, x: number, y: number, options: any) {
    let textparts = splitBy(text, regex.link.source);
    var parts:{text?:string,image?:image}[] = [];
    // ...parsing logic
    for (const part of parts) {
        if(part.text){
            doc.text2(part.text, x, y+additionalY, options);
        }
        // Image rendering not implemented
    }
}
```

**Sources:** [src/pdf/pdfmaker.ts:304-324]()

---

# Page: Preview Systems

# Preview Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- CHANGELOG.md
- README.md
- src/extension.ts
- syntaxes/fountain.tmLanguage.json

</details>



This document provides an overview of BetterFountain's two preview systems: **Live Preview** and **PDF Preview**. These systems allow users to visualize their screenplay in formatted layouts while editing. For detailed implementation of the HTML-based live preview system, see [Live Preview](#5.1). For details on the PDF.js-based preview system, see [PDF Preview](#5.2).

## Purpose and Scope

The preview systems transform parsed Fountain documents into visual representations that update in response to document changes. The Live Preview provides real-time HTML approximation with scroll synchronization, while the PDF Preview renders pixel-perfect PDF output with page breaks. Both systems integrate with VS Code's webview API and share common patterns for panel management, state persistence, and editor synchronization.

## Preview System Architecture

The extension implements two distinct preview architectures that operate in parallel:

```mermaid
graph TB
    subgraph "User Actions"
        CmdPalette["Command Palette"]
        Keybinding["Ctrl+Shift+V"]
        SaveDoc["Save Document"]
    end
    
    subgraph "Extension Core"
        ExtensionTS["extension.ts"]
        ParsedDocs["parsedDocuments Map"]
    end
    
    subgraph "Live Preview System"
        CreatePreview["createPreviewPanel()"]
        PreviewSerializer["FountainPreviewSerializer"]
        GetPreviewsToUpdate["getPreviewsToUpdate()"]
        PreviewWebview["Webview Panel<br/>fountain-preview"]
    end
    
    subgraph "PDF Preview System"
        CreatePdfPreview["createPdfPreviewPanel()"]
        PdfSerializer["FountainPdfPanelserializer"]
        GetPdfPanels["getPdfPreviewPanels()"]
        RefreshPdf["refreshPdfPanel()"]
        PdfWebview["Webview Panel<br/>fountain-pdfpreview"]
    end
    
    subgraph "Shared Data"
        ParserOutput["afterparser.parseoutput"]
        Config["FountainConfig"]
    end
    
    CmdPalette --> CreatePreview
    CmdPalette --> CreatePdfPreview
    Keybinding --> CreatePreview
    
    CreatePreview --> PreviewWebview
    CreatePdfPreview --> PdfWebview
    
    ExtensionTS --> GetPreviewsToUpdate
    ExtensionTS --> GetPdfPanels
    
    GetPreviewsToUpdate --> PreviewWebview
    GetPdfPanels --> PdfWebview
    
    SaveDoc --> RefreshPdf
    RefreshPdf --> PdfWebview
    
    ParsedDocs --> ParserOutput
    ParserOutput --> PreviewWebview
    ParserOutput --> PdfWebview
    
    Config --> PreviewWebview
    Config --> PdfWebview
    
    PreviewSerializer -.->|"restore state"| PreviewWebview
    PdfSerializer -.->|"restore state"| PdfWebview
```

**Sources:** [src/extension.ts:13-20](), [src/extension.ts:70-78](), [src/extension.ts:123-125]()

### Comparison of Preview Systems

| Feature | Live Preview | PDF Preview |
|---------|-------------|-------------|
| **Update Timing** | Real-time during typing | On save or manual refresh |
| **Rendering** | HTML approximation | Pixel-perfect PDF |
| **Page Breaks** | Not shown | Exact page boundaries |
| **Scroll Sync** | Bidirectional, real-time | Page-based navigation |
| **Panel Type** | Dynamic or static | Always dynamic |
| **Command** | `fountain.livepreview` / `fountain.livepreviewstatic` | `fountain.pdfpreview` |
| **Serializer** | `FountainPreviewSerializer` | `FountainPdfPanelserializer` |

**Sources:** [README.md:42-48](), [src/extension.ts:70-78]()

## Preview Panel Management

Both preview systems maintain collections of active panels and implement panel lifecycle management:

```mermaid
graph LR
    subgraph "Panel Creation"
        CreateCmd["Command Invocation"]
        CheckExisting["Check Existing Panel"]
        CreateNew["Create New Webview"]
        RevealExisting["Reveal Existing"]
    end
    
    subgraph "Panel Registry"
        PreviewPanels["previewpanels Map<br/>URI → PreviewPanel"]
        PdfPanels["pdfpreviewpanels Map<br/>URI → PdfPanel"]
    end
    
    subgraph "Panel Properties"
        PanelObj["Panel Object"]
        WebviewPanel["panel: WebviewPanel"]
        UriProp["uri: string"]
        DynamicFlag["dynamic: boolean"]
        VersionProp["version: number"]
    end
    
    CreateCmd --> CheckExisting
    CheckExisting -->|"Panel exists"| RevealExisting
    CheckExisting -->|"No panel"| CreateNew
    
    CreateNew --> PreviewPanels
    CreateNew --> PdfPanels
    
    PreviewPanels --> PanelObj
    PdfPanels --> PanelObj
    
    PanelObj --> WebviewPanel
    PanelObj --> UriProp
    PanelObj --> DynamicFlag
    PanelObj --> VersionProp
```

**Sources:** [src/extension.ts:251-266]()

### Dynamic vs. Static Previews

Live Preview panels can be created in two modes:

- **Dynamic Mode** (`fountain.livepreview`): Panel follows the active editor, updating whenever the user switches documents
- **Static Mode** (`fountain.livepreviewstatic`): Panel locks to a specific document URI and only updates that document

PDF Preview panels are always dynamic and track the active editor.

**Sources:** [src/extension.ts:70-77](), [src/extension.ts:261-265]()

## Document Synchronization

The preview systems synchronize with document changes through different mechanisms:

```mermaid
sequenceDiagram
    participant Editor as "Text Editor"
    participant Extension as "extension.ts"
    participant Parser as "afterwriting-parser"
    participant LivePrev as "Live Preview"
    participant PdfPrev as "PDF Preview"
    
    Note over Editor,PdfPrev: Text Change Flow
    Editor->>Extension: "onDidChangeTextDocument"
    Extension->>Parser: "parse(document.getText())"
    Parser-->>Extension: "parseoutput"
    Extension->>Extension: "parsedDocuments.set()"
    Extension->>Extension: "getPreviewsToUpdate()"
    Extension->>LivePrev: "postMessage({command: 'updateTitle'})"
    Extension->>LivePrev: "postMessage({command: 'updateScript'})"
    Extension->>PdfPrev: "updateDocumentVersionPdfPreview()"
    
    Note over Editor,PdfPrev: Save Flow
    Editor->>Extension: "onDidSaveTextDocument"
    Extension->>Extension: "getPdfPreviewPanels()"
    alt "refresh_pdfpreview_on_save"
        Extension->>PdfPrev: "refreshPdfPanel()"
        PdfPrev->>PdfPrev: "Regenerate PDF"
    end
```

**Sources:** [src/extension.ts:197-203](), [src/extension.ts:251-266](), [src/extension.ts:328-342]()

### Version Tracking

Both preview systems track document versions to avoid unnecessary updates:

- **Live Preview**: Receives updates immediately during parsing when `getPreviewsToUpdate()` returns the panel
- **PDF Preview**: Uses `updateDocumentVersionPdfPreview()` to track version changes and only refreshes on save when configured

**Sources:** [src/extension.ts:200-201](), [src/extension.ts:328-342]()

## Webview Communication Protocol

Both preview systems use VS Code's webview message passing API with distinct command protocols:

### Live Preview Messages

| Command | Direction | Content | Purpose |
|---------|-----------|---------|---------|
| `updateTitle` | Extension → Webview | HTML string | Update title page rendering |
| `updateScript` | Webview → Extension | HTML string | Update screenplay body rendering |
| `setstate` | Extension → Webview | URI string | Bind webview to document URI |
| `updateFont` | Extension → Webview | Font name | Apply custom font |
| `removeFont` | Extension → Webview | None | Remove custom font |
| `updatecaret` | Extension → Webview | Line number | Sync editor caret position |
| `revealLine` | Webview → Extension | Line number | Navigate editor to line |

**Sources:** [src/extension.ts:258-265](), [src/extension.ts:280-282](), [src/extension.ts:290-292]()

### PDF Preview Messages

| Command | Direction | Content | Purpose |
|---------|-----------|---------|---------|
| `loadPDF` | Extension → Webview | Base64 PDF data | Initial PDF load |
| `reload` | Extension → Webview | None | Trigger PDF regeneration |
| `updatecaret` | Extension → Webview | Line number | Sync editor position to page |
| `revealLine` | Webview → Extension | Line number | Navigate editor from PDF |

**Sources:** Referenced from architecture diagram 4

## State Persistence

Both preview systems implement serializers to persist state across VS Code restarts:

```mermaid
graph TB
    subgraph "Serialization"
        CloseVSCode["VS Code Closes"]
        Serializer["Serializer.serializeWebviewPanel()"]
        SaveState["Save State to Disk"]
    end
    
    subgraph "Deserialization"
        OpenVSCode["VS Code Opens"]
        Deserializer["Serializer.deserializeWebviewPanel()"]
        RestorePanel["Restore Webview Panel"]
        LoadContent["Load Document Content"]
    end
    
    subgraph "Serializer Classes"
        LiveSerializer["FountainPreviewSerializer"]
        PdfSerializer["FountainPdfPanelserializer"]
    end
    
    CloseVSCode --> Serializer
    Serializer --> SaveState
    
    OpenVSCode --> Deserializer
    Deserializer --> RestorePanel
    RestorePanel --> LoadContent
    
    LiveSerializer -.->|"implements"| Serializer
    LiveSerializer -.->|"implements"| Deserializer
    PdfSerializer -.->|"implements"| Serializer
    PdfSerializer -.->|"implements"| Deserializer
```

**Sources:** [src/extension.ts:123-125]()

### Serializer Registration

The extension registers both serializers during activation:

- `vscode.window.registerWebviewPanelSerializer('fountain-preview', new FountainPreviewSerializer())`
- `vscode.window.registerWebviewPanelSerializer('fountain-pdfpreview', new FountainPdfPanelserializer())`

These registrations ensure that open preview panels are automatically restored when VS Code restarts, maintaining the user's workflow context.

**Sources:** [src/extension.ts:123-125]()

## Configuration Integration

Both preview systems respond to configuration changes:

### Live Preview Configuration

- `preview_theme`: Color scheme ("vscode" or "paper")
- `preview_texture`: Background texture visibility
- `synchronized_markup_and_preview`: Scroll sync enable/disable
- `Font`: Custom font from title page metadata

**Sources:** [src/extension.ts:275-284]()

### PDF Preview Configuration

- `refresh_pdfpreview_on_save`: Auto-refresh on save
- All PDF export settings (margins, page numbers, fonts, etc.)

**Sources:** [src/extension.ts:337-341]()

## Parsing Integration

Both preview systems depend on the parser output but consume it differently:

```mermaid
graph LR
    subgraph "Parsing"
        ParseDoc["parseDocument()"]
        ParserCall["afterparser.parse()"]
        Output["parseoutput"]
    end
    
    subgraph "Output Properties"
        TitleHtml["titleHtml"]
        ScriptHtml["scriptHtml"]
        Tokens["tokens[]"]
        Properties["properties"]
    end
    
    subgraph "Preview Consumption"
        LivePreviewUse["Live Preview<br/>Uses titleHtml + scriptHtml"]
        PdfPreviewUse["PDF Preview<br/>Regenerates from tokens"]
    end
    
    ParseDoc --> ParserCall
    ParserCall --> Output
    
    Output --> TitleHtml
    Output --> ScriptHtml
    Output --> Tokens
    Output --> Properties
    
    TitleHtml --> LivePreviewUse
    ScriptHtml --> LivePreviewUse
    Tokens --> PdfPreviewUse
```

**Sources:** [src/extension.ts:251-253](), [src/extension.ts:258-259]()

### Parser HTML Generation Control

The parser's HTML generation is conditionally enabled based on whether live previews exist:

```
let previewsToUpdate = getPreviewsToUpdate(document.uri)
let output = afterparser.parse(document.getText(), getFountainConfig(document.uri), previewsToUpdate.length > 0)
```

When no live previews are open, HTML generation is skipped to improve parsing performance.

**Sources:** [src/extension.ts:251-252]()

## Command Registration

The preview systems register three primary commands:

| Command | Function | Description |
|---------|----------|-------------|
| `fountain.livepreview` | `createPreviewPanel(editor, true)` | Open dynamic live preview |
| `fountain.livepreviewstatic` | `createPreviewPanel(editor, false)` | Open static live preview |
| `fountain.pdfpreview` | `createPdfPreviewPanel()` | Open PDF preview |

All commands are accessible through the command palette and `fountain.livepreview` is also bound to `Ctrl+Shift+V` (or `Cmd+Shift+V` on macOS).

**Sources:** [src/extension.ts:70-78](), [README.md:56]()

---

# Page: Live Preview

# Live Preview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- src/afterwriting-parser.ts
- src/extension.ts

</details>



The Live Preview system provides a real-time HTML-based rendering of Fountain documents within VS Code. It transforms parsed screenplay tokens into styled HTML, displays them in a webview panel, and maintains bidirectional synchronization with the text editor. For PDF-based preview functionality, see [PDF Preview](#5.2).

## Architecture Overview

The Live Preview system consists of three primary components that work together to provide real-time screenplay visualization:

```mermaid
graph TB
    subgraph "Extension Host"
        ParseDoc["parseDocument()<br/>extension.ts:246"]
        Parser["afterwriting-parser.parse()<br/>Generates scriptHtml & titleHtml"]
        GetPreviews["getPreviewsToUpdate()<br/>Finds active preview panels"]
        CreatePanel["createPreviewPanel()<br/>providers/Preview.ts"]
    end
    
    subgraph "Webview Panel"
        WebviewHTML["HTML Webview<br/>scriptHtml + titleHtml"]
        ScrollHandler["Scroll Event Handler"]
        ClickHandler["Double-click Handler"]
    end
    
    subgraph "Data Flow"
        TokenStream["Token Stream<br/>from parser"]
        HTMLGen["HTML Generation<br/>lexer() function"]
        ScriptHTML["scriptHtml<br/>Main screenplay content"]
        TitleHTML["titleHtml<br/>Title page content"]
    end
    
    ParseDoc --> Parser
    Parser --> TokenStream
    TokenStream --> HTMLGen
    HTMLGen --> ScriptHTML
    HTMLGen --> TitleHTML
    
    ParseDoc --> GetPreviews
    GetPreviews --> WebviewHTML
    ScriptHTML --> WebviewHTML
    TitleHTML --> WebviewHTML
    
    WebviewHTML --> ScrollHandler
    WebviewHTML --> ClickHandler
    ScrollHandler --> ParseDoc
    ClickHandler --> ParseDoc
    
    CreatePanel --> WebviewHTML
```

**Sources:** [src/extension.ts:1-347](), [src/afterwriting-parser.ts:207-860]()

## Preview Panel Creation and Management

Preview panels can be created in two distinct modes:

| Mode | Command | Behavior | Use Case |
|------|---------|----------|----------|
| Dynamic | `fountain.livepreview` | Tracks active editor, updates when switching documents | General editing workflow |
| Static | `fountain.livepreviewstatic` | Locked to specific document | Side-by-side comparison or reference |

```mermaid
sequenceDiagram
    participant User
    participant Extension as "extension.ts"
    participant Preview as "Preview Provider"
    participant Webview as "Webview Panel"
    
    User->>Extension: Execute fountain.livepreview
    Extension->>Preview: createPreviewPanel(editor, dynamic=true)
    Preview->>Webview: Create webview panel
    Preview->>Extension: Register panel in tracking map
    
    Extension->>Parser: parseDocument()
    Parser-->>Extension: { scriptHtml, titleHtml }
    
    Extension->>Webview: postMessage({command: 'updateTitle'})
    Extension->>Webview: postMessage({command: 'updateScript'})
    Extension->>Webview: postMessage({command: 'setstate', uri})
    
    Note over Webview: Render HTML content
```

**Sources:** [src/extension.ts:70-77](), [src/providers/Preview.ts]()

### Panel Registration and Serialization

Preview panels persist across VS Code restarts through the `FountainPreviewSerializer`:

[src/extension.ts:123]()

This serializer enables VS Code to restore preview panels when reopening a workspace, maintaining their dynamic/static state and document URI associations.

**Sources:** [src/extension.ts:123]()

## HTML Generation Pipeline

The parser transforms Fountain tokens into HTML during the `parse()` function when `generate_html` is set to `true`:

```mermaid
graph LR
    subgraph "Token Processing"
        Tokens["Token Array<br/>result.tokens[]"]
        Iterator["Token Iterator<br/>current_index"]
        Token["Current Token<br/>type, text, line"]
    end
    
    subgraph "Lexer Processing"
        Lexer["lexer()<br/>afterwriting-parser.ts:136"]
        InlineStyles["Apply Inline Styles<br/>bold, italic, underline"]
        Notes["Process Notes<br/>[[note]]"]
        LineBreaks["Convert Line Breaks"]
    end
    
    subgraph "HTML Assembly"
        HTMLArray["html[] Array"]
        HTMLTypes["Token Type→HTML Mapping<br/>scene_heading → h3<br/>dialogue → div<br/>action → p span"]
        SourceLineIDs["Add sourceline_X IDs<br/>For synchronization"]
    end
    
    subgraph "Output"
        ScriptHTML["scriptHtml<br/>Joined array"]
        TitleHTML["titleHtml<br/>Title page sections"]
    end
    
    Tokens --> Iterator
    Iterator --> Token
    Token --> Lexer
    
    Lexer --> InlineStyles
    InlineStyles --> Notes
    Notes --> LineBreaks
    
    LineBreaks --> HTMLArray
    Token --> HTMLTypes
    HTMLTypes --> HTMLArray
    Token --> SourceLineIDs
    SourceLineIDs --> HTMLArray
    
    HTMLArray --> ScriptHTML
    Tokens --> TitleHTML
```

**Sources:** [src/afterwriting-parser.ts:690-854]()

### Lexer Function and Inline Formatting

The `lexer()` function processes inline Fountain markup into HTML spans:

[src/afterwriting-parser.ts:136-163]()

The function handles the following inline elements:
- **Bold**: `**text**` → `<span class="bold">text</span>`
- **Italic**: `*text*` → `<span class="italic">text</span>`
- **Underline**: `_text_` → `<span class="underline">text</span>`
- **Notes**: `[[note]]` → `<span class="note">note</span>`
- **Links** (title page only): `text` → `<a href="url">text</a>`

**Sources:** [src/afterwriting-parser.ts:121-163]()

### HTML Structure by Token Type

The HTML generation maps each token type to specific HTML elements with classes for styling:

| Token Type | HTML Element | Class | Additional Attributes |
|------------|--------------|-------|----------------------|
| `scene_heading` | `<h3>` | `haseditorline` | `data-scenenumber`, `data-position`, `id="sourceline_X"` |
| `transition` | `<h2>` | `haseditorline` | `id="sourceline_X"` |
| `character` | `<h4>` | `haseditorline` | `id="sourceline_X"` |
| `dialogue` | `<p>` | `haseditorline` | `id="sourceline_X"` |
| `parenthetical` | `<p>` | `haseditorline parenthetical` | `id="sourceline_X"` |
| `action` | `<span>` | `haseditorline` | `id="sourceline_X"` (wrapped in `<p>`) |
| `centered` | `<span>` | `haseditorline centered` | `id="sourceline_X"` |
| `section` | `<p>` | `haseditorline section` | `data-position`, `data-depth`, `id="sourceline_X"` |
| `synopsis` | `<p>` | `haseditorline synopsis` | `id="sourceline_X"` |
| `note` | `<p>` | `haseditorline note` | `id="sourceline_X"` |

**Sources:** [src/afterwriting-parser.ts:777-827]()

### Source Line Identification

Every HTML element includes `id="sourceline_X"` where X is the line number in the original Fountain document. This enables bidirectional navigation between the editor and preview:

[src/afterwriting-parser.ts:711-819]()

**Sources:** [src/afterwriting-parser.ts:711-819]()

## Document Update Flow

When a Fountain document changes, the extension triggers a cascade of updates to all active preview panels:

```mermaid
sequenceDiagram
    participant Editor as "Text Editor"
    participant Event as "onDidChangeTextDocument"
    participant Parse as "parseDocument()"
    participant GetPreviews as "getPreviewsToUpdate()"
    participant Preview as "Preview Panel Array"
    participant Webview as "Webview Instance"
    
    Editor->>Event: Document text changed
    Event->>Parse: parseDocument(document)
    Parse->>Parser: parse(text, config, needsHTML)
    Parser-->>Parse: { scriptHtml, titleHtml }
    
    Parse->>GetPreviews: getPreviewsToUpdate(uri)
    GetPreviews-->>Parse: Array of preview panels
    
    loop For each preview panel
        Parse->>Webview: postMessage({command: 'updateTitle'})
        Parse->>Webview: postMessage({command: 'updateScript'})
        
        alt Dynamic preview
            Parse->>Webview: postMessage({command: 'setstate', uri})
        end
    end
```

**Sources:** [src/extension.ts:197-203](), [src/extension.ts:246-314]()

### Update Optimization

The parser only generates HTML when at least one preview panel needs updating:

[src/extension.ts:251-252]()

This optimization avoids unnecessary HTML generation when no preview panels are open, improving performance during normal editing.

**Sources:** [src/extension.ts:251-252]()

## Webview Message Protocol

The Live Preview system uses a bidirectional message passing protocol between the extension host and webview:

### Extension → Webview Messages

| Command | Payload | Purpose | When Sent |
|---------|---------|---------|-----------|
| `updateTitle` | `{ content: titleHtml }` | Update title page HTML | After document parse |
| `updateScript` | `{ content: scriptHtml }` | Update screenplay HTML | After document parse |
| `setstate` | `{ uri: string }` | Set document URI for dynamic previews | After parse (dynamic only) |
| `updateFont` | `{ content: fontname }` | Apply custom font | When "font:" detected in title page |
| `removeFont` | none | Remove custom font | When "font:" removed |
| `updatecaret` | `{ content: line }` | Scroll to active line | When editor caret moves |

**Sources:** [src/extension.ts:258-293]()

### Webview → Extension Messages

| Command | Payload | Purpose | Handler Action |
|---------|---------|---------|----------------|
| `revealLine` | `{ content: line }` | Navigate editor to line | Reveals range in editor at specified line |

**Sources:** [src/extension.ts:258-293]() (implied from pattern)

## Scroll Synchronization

The Live Preview implements bidirectional scroll synchronization using source line identifiers:

```mermaid
graph TB
    subgraph "Editor to Preview"
        CaretMove["onDidChangeTextEditorSelection"]
        GetLine["Get active line number"]
        SendCaret["postMessage('updatecaret')"]
        WebviewScroll["Webview scrolls to<br/>element with id=sourceline_X"]
    end
    
    subgraph "Preview to Editor"
        DoubleClick["Double-click in webview"]
        ParseSourceLine["Extract line from<br/>id=sourceline_X"]
        SendReveal["postMessage('revealLine')"]
        EditorReveal["editor.revealRange()"]
    end
    
    CaretMove --> GetLine
    GetLine --> SendCaret
    SendCaret --> WebviewScroll
    
    DoubleClick --> ParseSourceLine
    ParseSourceLine --> SendReveal
    SendReveal --> EditorReveal
```

**Sources:** [src/extension.ts:258-293](), [CHANGELOG.md:194-197]()

### Active Line Indicator

The preview displays a visual indicator for the line currently under the editor's caret. This is implemented by sending `updatecaret` messages containing the current line number, which the webview uses to highlight the corresponding HTML element.

**Sources:** [CHANGELOG.md:195]()

## Title Page Rendering

Title page elements are organized into six positional sections and one hidden section:

| Section Code | Position | Typical Elements |
|--------------|----------|------------------|
| `tl` | Top Left | Custom positioned content |
| `tc` | Top Center | Custom positioned content |
| `tr` | Top Right | Custom positioned content |
| `cc` | Center Center | Title, Credit, Author, Source |
| `bl` | Bottom Left | Notes, Copyright |
| `br` | Bottom Right | Revision, Date, Contact |
| `hidden` | Not rendered | Watermark, Font, Header, Footer |

The title page HTML generation:

[src/afterwriting-parser.ts:696-720]()

Each section is wrapped in a `<div class="titlepagesection" data-position="X">` container, allowing CSS to position elements correctly.

**Sources:** [src/afterwriting-parser.ts:696-720](), [src/afterwriting-parser.ts:76-104]()

## Action Block Consolidation

Action and centered text blocks use special consolidation logic to group consecutive action lines into single paragraph elements:

[src/afterwriting-parser.ts:744-774]()

This creates proper paragraph structure:
- Opens `<p>` on first action line
- Adds `<span>` with line breaks for subsequent action lines
- Closes `</p>` when encountering non-action token

**Sources:** [src/afterwriting-parser.ts:744-774]()

## Dual Dialogue Layout

Dual dialogue (when character names end with `^`) generates nested div structure:

```html
<div class="dual-dialogue">
  <div class="dialogue left">
    <h4>CHARACTER ONE</h4>
    <p>Dialogue text...</p>
  </div>
  <div class="dialogue right">
    <h4>CHARACTER TWO^</h4>
    <p>Dialogue text...</p>
  </div>
</div>
```

**Sources:** [src/afterwriting-parser.ts:787-796]()

## Font Customization

Custom fonts can be specified using the `font:` title page key:

[src/extension.ts:277-284]()

When detected, the extension:
1. Stores font name in `properties.fontLine`
2. Sends `updateFont` message to all preview panels
3. Preview applies font via CSS

When the font token is removed:
[src/extension.ts:289-294]()

**Sources:** [src/extension.ts:274-295]()

## Preview Configuration Options

Several configuration options affect Live Preview behavior:

| Setting | Type | Default | Effect |
|---------|------|---------|--------|
| `fountain.preview_theme` | string | `"vscode"` | Theme: `"vscode"` (matches editor) or `"paper"` (white) |
| `fountain.preview_texture` | string | `"paper"` | Texture overlay: `"paper"`, `"vscode"`, or `"none"` |
| `fountain.synchronized_markup_and_preview` | boolean | `true` | Enable scroll synchronization |
| `fountain.embolden_scene_headers` | boolean | `false` | Bold scene headers in preview |
| `fountain.print_dialogue_numbers` | boolean | `false` | Show dialogue take numbers |

**Sources:** [src/configloader.ts](), [CHANGELOG.md:251-254](), [CHANGELOG.md:225]()

### Theme and Texture Options

The preview supports visual customization through themes and textures:
- **vscode theme**: Matches VS Code's color scheme (dark/light)
- **paper theme**: White background for print-like appearance
- **Texture overlays**: Optional noise texture for paper effect (can be disabled for performance)

**Sources:** [CHANGELOG.md:251-254](), [CHANGELOG.md:225]()

## Preview Persistence and Restoration

Preview panels persist through VS Code restarts via serialization:

```mermaid
graph LR
    subgraph "Shutdown"
        Preview["Active Preview Panel"]
        Serialize["FountainPreviewSerializer<br/>.serializeWebviewPanel()"]
        State["Serialized State<br/>{uri, dynamic}"]
    end
    
    subgraph "Restore"
        VSCodeStart["VS Code Restart"]
        Deserialize["FountainPreviewSerializer<br/>.deserializeWebviewPanel()"]
        RestorePreview["Recreate Preview Panel"]
        LoadDoc["Load document from URI"]
        RenderHTML["Generate and render HTML"]
    end
    
    Preview --> Serialize
    Serialize --> State
    State --> VSCodeStart
    VSCodeStart --> Deserialize
    Deserialize --> RestorePreview
    RestorePreview --> LoadDoc
    LoadDoc --> RenderHTML
```

**Sources:** [src/extension.ts:123](), [CHANGELOG.md:198]()

## Print Filtering in Live Preview

Configuration options control which elements appear in the preview:

| Config Option | Default | Effect When `false` |
|---------------|---------|---------------------|
| `print_actions` | `true` | Hide action blocks |
| `print_notes` | `true` | Hide notes (inline and standalone) |
| `print_dialogues` | `true` | Hide all dialogue |
| `print_headers` | `true` | Hide scene headers |
| `print_sections` | `true` | Hide section headers |
| `print_synopsis` | `true` | Hide synopses |

When `print_notes` is `false`, the parser removes note content from tokens:

[src/afterwriting-parser.ts:361-364](), [src/afterwriting-parser.ts:370-373]()

**Sources:** [src/afterwriting-parser.ts:361-373]()

## Special Element Handling

### Header and Footer

Headers and footers can be specified via title page keys or configuration:

[src/afterwriting-parser.ts:721-729]()

These elements render at the top and bottom of every preview page (except the title page).

### Page Breaks

Page breaks (`===`) render as `<hr />` elements:

[src/afterwriting-parser.ts:823]()

### Boneyard

Boneyard sections (`/* ... */`) are converted to HTML comments, effectively hiding them from rendered output:

[src/afterwriting-parser.ts:820-821]()

**Sources:** [src/afterwriting-parser.ts:721-729](), [src/afterwriting-parser.ts:820-823]()

## Performance Considerations

The preview system includes several optimizations:

1. **Conditional HTML Generation**: HTML is only generated when `generate_html` parameter is `true`, which occurs only when preview panels exist
   [src/extension.ts:252]()

2. **Parse Throttling**: Telemetry indicates parsing is limited to avoid excessive processing
   [src/extension.ts:243-313]()

3. **Texture Disabling**: Optional texture overlay can be disabled for better performance
   [CHANGELOG.md:225]()

**Sources:** [src/extension.ts:243-313](), [CHANGELOG.md:225]()

---

# Page: PDF Preview

# PDF Preview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/extension.ts
- src/pdf/pdf.ts
- src/pdf/pdfmaker.ts

</details>



The PDF Preview system provides a real-time, rendered view of the screenplay as it would appear in the final PDF export. This allows users to see accurate page layouts, formatting, and pagination while editing their Fountain documents.

For information about exporting PDFs to disk, see [PDF Export System](#4). For HTML-based preview with scroll synchronization, see [Live Preview](#5.1).

## Purpose and Scope

The PDF Preview system generates an in-memory PDF representation of the current screenplay and displays it in a webview panel using PDF.js. Unlike the Live Preview which renders HTML, the PDF Preview shows the exact output that would be produced by the PDF export system, including:

- Accurate page breaks and pagination
- Title page layout
- Scene numbering and continuation headers
- Watermarks and headers/footers
- Precise font rendering and character spacing

The system integrates with VS Code's webview architecture to provide a persistent, serializable preview that can survive editor restarts.

## System Architecture

The PDF Preview system consists of three major subsystems: the command/lifecycle management in the extension, the PDF generation pipeline that produces base64-encoded PDFs, and the PDF.js-based webview renderer.

```mermaid
graph TB
    subgraph "Extension Core"
        ExtEntry["extension.ts<br/>Command Registration"]
        PdfPrevProvider["providers/PdfPreview.ts<br/>(not in provided files)"]
    end
    
    subgraph "PDF Generation Pipeline"
        PdfModule["pdf/pdf.ts<br/>GeneratePdf()"]
        PdfMaker["pdf/pdfmaker.ts<br/>get_pdf_base64()"]
        PDFDoc["PDFDocument<br/>(pdfkit)"]
        Base64Encoder["Base64Encode<br/>base64-stream"]
    end
    
    subgraph "Webview Panel"
        WebviewPanel["VS Code Webview"]
        PdfJs["PDF.js Viewer"]
        PdfJsLib["pdfjs-dist library"]
    end
    
    subgraph "State Management"
        PdfPanelMap["pdfPanels Map<br/>URI → Panel[]"]
        Serializer["FountainPdfPanelserializer<br/>State Persistence"]
    end
    
    ExtEntry -->|"fountain.pdfpreview"| PdfPrevProvider
    PdfPrevProvider --> PdfModule
    PdfModule -->|"outputpath='$PREVIEW$'"| PdfMaker
    PdfMaker --> PDFDoc
    PDFDoc --> Base64Encoder
    Base64Encoder -->|"base64 string"| PdfPrevProvider
    
    PdfPrevProvider -->|"postMessage({command:'loadPDF'})"| WebviewPanel
    WebviewPanel --> PdfJs
    PdfJs --> PdfJsLib
    
    PdfPrevProvider --> PdfPanelMap
    PdfPrevProvider --> Serializer
    
    ExtEntry -.->|"onDidSaveTextDocument"| PdfPrevProvider
    ExtEntry -.->|"onDidChangeTextDocument"| PdfPrevProvider
```

**Sources:** [src/extension.ts:1-347](), [src/pdf/pdf.ts:1-103](), [src/pdf/pdfmaker.ts:1-917]()

## PDF Preview Creation

The PDF Preview panel is created through the `fountain.pdfpreview` command, which is registered during extension activation.

### Command Registration

[src/extension.ts:78]() registers the command that creates a new PDF preview panel:

```
context.subscriptions.push(vscode.commands.registerCommand('fountain.pdfpreview', createPdfPreviewPanel));
```

The `createPdfPreviewPanel` function (defined in `providers/PdfPreview.ts`, not provided in source files) is responsible for:

1. Creating a new webview panel with appropriate configuration
2. Registering the panel in the `pdfPanels` map for tracking
3. Generating the initial PDF content
4. Loading the PDF.js viewer HTML and scripts into the webview

### Panel Tracking and Retrieval

The system maintains a collection of active PDF preview panels for each document URI. The `getPdfPreviewPanels` function retrieves all panels associated with a given document, enabling bulk operations like refresh on save:

[src/extension.ts:337-342]() shows how panels are refreshed when a document is saved:

```
if (config.refresh_pdfpreview_on_save) {
    let pdfPanels = getPdfPreviewPanels(e.uri);
    for (const pp of pdfPanels) {
        refreshPdfPanel(pp.panel, e, config);
    }
}
```

**Sources:** [src/extension.ts:78](), [src/extension.ts:337-342]()

## PDF Generation for Preview

Unlike disk-based PDF export, the PDF preview generates the PDF entirely in memory and converts it to base64 for transmission to the webview.

### Generation Flow

```mermaid
sequenceDiagram
    participant Provider as "PdfPreview Provider"
    participant PdfGen as "pdf.ts<br/>GeneratePdf()"
    participant Maker as "pdfmaker.ts<br/>get_pdf_base64()"
    participant Doc as "PDFDocument"
    participant Encoder as "Base64Encode"
    
    Provider->>PdfGen: GeneratePdf(outputpath='$PREVIEW$', config, exportconfig, parsed)
    Note over PdfGen: Check outputpath=='$PREVIEW$'
    PdfGen->>Maker: get_pdf_base64(pdf_options)
    
    Maker->>Maker: initDoc(opts)
    Note over Maker: Register fonts<br/>Setup doc methods
    
    Maker->>Doc: create PDFDocument
    Maker->>Maker: generate(doc, opts, stats.linemap)
    Note over Maker: Process all tokens<br/>Layout pages<br/>Apply formatting
    
    Maker->>Doc: doc.end()
    Doc->>Encoder: pipe to Base64Encode stream
    
    Encoder->>Maker: base64 chunks on 'data' event
    Note over Maker: Accumulate chunks
    Encoder->>Maker: 'end' event
    
    Maker-->>Provider: {data: base64string, stats: pdfstats}
```

**Sources:** [src/pdf/pdf.ts:96-99](), [src/pdf/pdfmaker.ts:904-917]()

### Special Output Path Handling

The `GeneratePdf` function in [src/pdf/pdf.ts:96-99]() uses special output path values to determine the operation mode:

| Output Path | Return Type | Purpose |
|------------|-------------|---------|
| `"$STATS$"` | `Promise<pdfstats>` | Returns page count and line mapping without generating full PDF |
| `"$PREVIEW$"` | `Promise<PdfAsBase64>` | Returns base64-encoded PDF with statistics for preview display |
| File path | `void` | Writes PDF to disk (standard export) |

### Base64 Encoding Implementation

[src/pdf/pdfmaker.ts:884-901]() implements the `toBase64` helper function that converts the PDFDocument stream to a base64 string:

```typescript
const toBase64 = (doc:any):Promise<string> => {
    return new Promise((resolve, reject) => {
        try {
            const stream = doc.pipe(new Base64Encode());

            let base64Value = '';
            stream.on('data', (chunk:any) => {
                base64Value += chunk;
            });
            
            stream.on('end', () => {
                resolve(base64Value);
            });
        } catch (e) {
            reject(e);
        }
    });
};
```

This uses the `base64-stream` package's `Base64Encode` transform stream to convert the binary PDF output into a base64-encoded string that can be safely transmitted via webview message passing.

### PDF Statistics Generation

The `get_pdf_base64` function returns both the PDF data and comprehensive statistics:

**Type Definition:** [src/pdf/pdfmaker.ts:862-870]()

```typescript
export type pdfstats = {
    pagecount: number,          // Estimated page count
    pagecountReal: number,      // Actual page count after layout
    linemap: Map<number, lineStruct>  // Line-to-page mapping
}

export type lineStruct = {
    sections: string[],          // Section hierarchy at this line
    scene: string,               // Current scene name
    page: number,                // Page number
    cumulativeDuration: number   // Total duration up to this line
}
```

These statistics enable features like:
- Page-aware navigation and synchronization
- Scene-to-page mapping for outline integration
- Duration tracking for statistics panels

**Sources:** [src/pdf/pdf.ts:96-99](), [src/pdf/pdfmaker.ts:862-917]()

## Webview Integration

The PDF Preview webview uses PDF.js to render the base64-encoded PDF data in the browser context.

### Message Protocol

The webview communicates with the extension host using a message-based protocol:

```mermaid
sequenceDiagram
    participant Ext as "Extension Host<br/>PdfPreview Provider"
    participant WV as "Webview<br/>PDF.js Viewer"
    
    Note over Ext,WV: Initial Load
    Ext->>WV: postMessage({<br/>  command: 'loadPDF',<br/>  data: base64string<br/>})
    WV->>WV: PDF.js renders PDF
    
    Note over Ext,WV: Document Update
    Ext->>WV: postMessage({<br/>  command: 'reload'<br/>})
    WV->>Ext: Request new PDF data
    Ext->>WV: postMessage({<br/>  command: 'loadPDF',<br/>  data: new_base64<br/>})
    
    Note over Ext,WV: User Navigation
    WV->>Ext: postMessage({<br/>  command: 'revealLine',<br/>  content: lineNumber<br/>})
    Ext->>Ext: editor.revealRange(line)
```

**Key Commands:**

| Command | Direction | Purpose | Data Payload |
|---------|-----------|---------|--------------|
| `loadPDF` | Extension → Webview | Load new PDF content | `{data: base64string}` |
| `reload` | Extension → Webview | Trigger refresh of PDF | None |
| `revealLine` | Webview → Extension | Navigate editor to line | `{content: lineNumber}` |

**Sources:** [src/extension.ts:200-201](), [src/extension.ts:337-342]()

### PDF.js Integration

The webview HTML includes the PDF.js library and viewer components. When a `loadPDF` message is received:

1. The base64 string is converted to a Uint8Array
2. PDF.js's `getDocument()` API loads the PDF data
3. Each page is rendered to a canvas element
4. Navigation controls are enabled for page browsing

The PDF.js viewer provides:
- Page-by-page rendering with canvas elements
- Zoom and scale controls
- Page navigation (previous/next, jump to page)
- Search functionality within the PDF
- Print support

## Document Synchronization

The PDF Preview stays synchronized with the editor through two mechanisms: version tracking and refresh policies.

### Version Tracking

[src/extension.ts:200-201]() updates the PDF preview's document version whenever the text changes:

```typescript
vscode.workspace.onDidChangeTextDocument(change => {
    if (change.document.languageId == "fountain") {
        parseDocument(change.document);
        updateDocumentVersionPdfPreview(change.document.uri, change.document.version);
        updateDocumentVersionStats(change.document.uri, change.document.version);
    }
});
```

The `updateDocumentVersionPdfPreview` function tracks the document version for each panel, allowing the system to determine whether a refresh is needed.

### Refresh on Save

Users can configure automatic PDF preview refresh using the `refresh_pdfpreview_on_save` setting. When enabled, the system regenerates the PDF whenever the document is saved:

[src/extension.ts:337-342]():

```typescript
if (config.refresh_pdfpreview_on_save) {
    let pdfPanels = getPdfPreviewPanels(e.uri);
    for (const pp of pdfPanels) {
        refreshPdfPanel(pp.panel, e, config);
    }
}
```

The `refreshPdfPanel` function:
1. Calls `GeneratePdf` with the `$PREVIEW$` output path
2. Receives the new base64-encoded PDF and statistics
3. Posts a `loadPDF` message to the webview with the new data

This approach ensures the preview reflects the saved state without constant regeneration during typing, which would be computationally expensive.

**Sources:** [src/extension.ts:197-203](), [src/extension.ts:328-343]()

## State Management and Persistence

The PDF Preview system implements state persistence to restore preview panels across VS Code restarts.

### Panel Serializer

[src/extension.ts:124]() registers the webview panel serializer:

```typescript
vscode.window.registerWebviewPanelSerializer('fountain-pdfpreview', new FountainPdfPanelserializer());
```

The `FountainPdfPanelserializer` class implements VS Code's `WebviewPanelSerializer` interface, which requires a `deserializeWebviewPanel` method. This method is called when VS Code restarts with a serialized PDF preview panel.

### Serialization Process

```mermaid
graph LR
    subgraph "VS Code Shutdown"
        Panel["Active PDF Preview Panel"]
        State["Panel State<br/>{documentUri, viewColumn}"]
    end
    
    subgraph "VS Code Startup"
        Deserialize["FountainPdfPanelserializer<br/>deserializeWebviewPanel()"]
        NewPanel["Restored Panel"]
        Regenerate["Generate PDF"]
    end
    
    Panel -->|"serialize"| State
    State -.->|"persisted"| Deserialize
    Deserialize --> NewPanel
    Deserialize --> Regenerate
    Regenerate -->|"loadPDF"| NewPanel
```

**Serialization Data:**

The serializer persists minimal state:
- Document URI of the previewed file
- Panel view column and visibility state

**Deserialization Process:**

1. VS Code calls `deserializeWebviewPanel` with the restored webview panel and state
2. The serializer reads the document URI from the state
3. Opens the associated document if not already open
4. Regenerates the PDF using current document content
5. Sends the PDF to the webview via `loadPDF` message
6. Re-registers the panel in the active panels map

This ensures that PDF previews persist across editor sessions without storing large PDF files in the workspace state.

**Sources:** [src/extension.ts:124]()

## Configuration Integration

The PDF Preview respects the same configuration options as PDF export, ensuring visual consistency between preview and final output.

### Key Configuration Options

| Setting | Type | Effect on Preview |
|---------|------|-------------------|
| `refresh_pdfpreview_on_save` | boolean | Enables/disables automatic refresh on save |
| `print_profile` | string | Determines page size (A4 vs Letter) |
| `embolden_scene_headers` | boolean | Applies bold formatting to scene headers |
| `show_page_numbers` | boolean | Shows/hides page numbers |
| `print_watermark` | string | Displays watermark on pages |
| `print_header` | string | Custom header text |
| `print_footer` | string | Custom footer text |
| `scene_continuation_top` | boolean | Shows scene continuation at top of pages |
| `scene_continuation_bottom` | boolean | Shows scene continuation at bottom of pages |

All PDF-specific configuration is loaded via [src/extension.ts:330]():

```typescript
let config = getFountainConfig(e.uri);
```

This ensures the preview accurately reflects how the PDF will appear when exported with the current settings.

**Sources:** [src/extension.ts:330](), [src/pdf/pdf.ts:9-102]()

---

# Page: Statistics System

# Statistics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/statistics.ts
- webviews/src/charts/line.js
- webviews/src/stats.html
- webviews/src/stats.js

</details>



The Statistics System provides comprehensive analysis and visualization of screenplay metrics. It calculates character dialogue statistics, scene durations, location breakdowns, and length measurements, then presents them in an interactive webview panel with D3.js charts and data tables. The system synchronizes with the editor, allowing users to navigate between statistics and source code.

For detailed information about the chart implementation, see [Chart System](#6.3). For the statistics calculation algorithms, see [Statistics Calculation](#6.1). For the webview UI and interactions, see [Statistics Webview](#6.2).

## Architecture Overview

The Statistics System consists of three major components: a calculation engine ([src/statistics.ts]()), a webview frontend ([webviews/src/stats.js]()), and a chart rendering library ([webviews/src/charts/line.js]()). The extension core triggers statistics calculation when documents change, generates PDF for page mapping, and sends the results to the webview panel where they are displayed through interactive charts and tables.

### System Components

```mermaid
graph TB
    subgraph "Extension Host"
        ExtCore["extension.ts<br/>Command Handler"]
        StatCalc["statistics.ts<br/>retrieveScreenPlayStatistics()"]
        PDFGen["pdf/pdfmaker.ts<br/>GeneratePdf()"]
        Parser["afterwriting-parser.ts<br/>parseoutput"]
    end
    
    subgraph "Webview Panel"
        StatsJS["stats.js<br/>State & Message Handler"]
        StatsHTML["stats.html<br/>UI Template"]
        LineChart["charts/line.js<br/>D3.js Renderer"]
        TableChart["charts/table.js<br/>DataTables Wrapper"]
    end
    
    subgraph "Data Types"
        ScreenPlayStats["screenPlayStatistics<br/>characterStats<br/>locationStats<br/>sceneStats<br/>lengthStats<br/>durationStats<br/>pdfmap"]
    end
    
    ExtCore -->|"command: statistics"| StatCalc
    Parser -->|"parseoutput"| StatCalc
    StatCalc -->|"$STATS$"| PDFGen
    PDFGen -->|"pdfstats.linemap"| StatCalc
    StatCalc -->|"returns"| ScreenPlayStats
    
    ExtCore -->|"postMessage(updateStats)"| StatsJS
    ScreenPlayStats -.->|"serialized"| StatsJS
    
    StatsJS -->|"renders"| StatsHTML
    StatsJS -->|"render()"| LineChart
    StatsJS -->|"render()"| TableChart
    
    StatsJS -->|"postMessage(revealLine)"| ExtCore
    StatsJS -->|"postMessage(refresh)"| ExtCore
    
    style StatCalc fill:#e1f5ff
    style StatsJS fill:#fff4e1
    style LineChart fill:#f0e1ff
```

**Diagram: Statistics System Architecture**

The extension host calculates statistics through `retrieveScreenPlayStatistics()`, which processes the parsed document and generates a PDF to obtain page mapping data. The results are serialized and sent to the webview via `postMessage`. The webview manages state, renders the UI, and creates interactive charts using D3.js. Bidirectional communication allows the webview to trigger document navigation and refresh operations.

Sources: [src/statistics.ts:438-455](), [webviews/src/stats.js:105-141](), [extension.ts]()

### Statistics Data Types

The system calculates five categories of statistics, each with a specific TypeScript interface:

| Category | Type | Key Properties | Purpose |
|----------|------|----------------|---------|
| **Character** | `characterStatistics` | `characters[]`, `complexity`, `characterCount`, `monologues` | Dialogue analysis per character |
| **Location** | `locationStatistics` | `locations[]`, `locationsCount` | Scene location tracking |
| **Scene** | `sceneStatistics` | `scenes[]` | Scene metadata |
| **Length** | `lengthStatistics` | `words`, `characters`, `lines`, `pages`, `pagesreal`, `scenes` | Document metrics |
| **Duration** | `durationStatistics` | `dialogue`, `action`, `total`, `lengthchart_*`, `characters[][]`, `scenes[]` | Time-based analysis |

Sources: [src/statistics.ts:95-114]()

### Calculation Pipeline

```mermaid
graph LR
    Input["Fountain Document<br/>(string)"]
    Parsed["parseoutput<br/>tokens[]<br/>properties"]
    
    Input --> Parsed
    
    Parsed --> CharCalc["createCharacterStatistics()<br/>lines 124-221"]
    Parsed --> LocCalc["createLocationStatistics()<br/>lines 223-249"]
    Parsed --> SceneCalc["createSceneStatistics()<br/>lines 251-264"]
    Parsed --> DurCalc["createDurationStatistics()<br/>lines 422-436"]
    
    CharCalc --> CharStats["characterStatistics<br/>dialoguePieces analysis<br/>readability scoring"]
    LocCalc --> LocStats["locationStatistics<br/>scene mapping<br/>time/location grouping"]
    SceneCalc --> SceneStats["sceneStatistics<br/>scene titles"]
    DurCalc --> DurStats["durationStatistics<br/>lengthchart data<br/>scene breakdown"]
    
    Parsed --> PDFGen["GeneratePdf('$STATS$')<br/>lines 447"]
    PDFGen --> PDFStats["pdfstats<br/>linemap<br/>pagecountReal"]
    
    Input --> LengthCalc["createLengthStatistics()<br/>lines 409-420"]
    PDFStats --> LengthCalc
    Parsed --> LengthCalc
    LengthCalc --> LengthStats["lengthStatistics<br/>word/char counts"]
    
    CharStats --> Output
    LocStats --> Output
    SceneStats --> Output
    DurStats --> Output
    LengthStats --> Output
    PDFStats --> Output
    
    Output["screenPlayStatistics<br/>JSON serialized<br/>sent to webview"]
    
    style CharCalc fill:#e1f5ff
    style LocCalc fill:#e1f5ff
    style SceneCalc fill:#e1f5ff
    style DurCalc fill:#e1f5ff
    style LengthCalc fill:#e1f5ff
```

**Diagram: Statistics Calculation Data Flow**

The `retrieveScreenPlayStatistics()` function orchestrates five specialized calculation functions that process the parsed document. Each function produces a specific statistics type. A PDF is generated with the special identifier `"$STATS$"` solely to obtain page mapping data (`pdfstats.linemap`), which maps line numbers to page numbers and cumulative duration. The results are combined into a `screenPlayStatistics` object and serialized for transmission to the webview.

Sources: [src/statistics.ts:438-455]()

## Message Protocol

The Statistics System uses VS Code's webview message passing API for bidirectional communication between the extension host and the webview panel.

### Extension to Webview Messages

```mermaid
graph LR
    subgraph "Extension Commands"
        UpdateStats["updateStats<br/>{content: stats, version}"]
        UpdateVersion["updateversion<br/>{version, loading}"]
        SetState["setstate<br/>{uri}"]
        UpdateCaret["updatecaret<br/>{content: line}"]
        UpdateSelection["updateselection<br/>{start, end}"]
        UpdateUIPersist["updateUiPersistence<br/>{key, value}"]
    end
    
    subgraph "Webview Handlers"
        HandleStats["Update state.stats<br/>Call updateStats()<br/>lines 113-119"]
        HandleVersion["Update state.latestversion<br/>Call versionIndicator()<br/>lines 107-111"]
        HandleState["Update state.docuri<br/>line 122"]
        HandleCaret["charts[i].updatecaret()<br/>lines 126-129"]
        HandleSelection["charts[i].updateselection()<br/>lines 131-134"]
        HandleUIPersist["Update state.uipersistence<br/>lines 136-137"]
    end
    
    UpdateStats --> HandleStats
    UpdateVersion --> HandleVersion
    SetState --> HandleState
    UpdateCaret --> HandleCaret
    UpdateSelection --> HandleSelection
    UpdateUIPersist --> HandleUIPersist
```

**Diagram: Extension-to-Webview Message Flow**

The extension sends six message types to the webview. The `updateStats` message delivers calculated statistics and triggers a full UI refresh. The `updatecaret` and `updateselection` messages synchronize the editor's cursor and selection with visual indicators in the charts. The `updateversion` message manages the loading state and staleness indicator.

Sources: [webviews/src/stats.js:105-141]()

### Webview to Extension Messages

| Message Command | Content | Purpose | Handler Location |
|----------------|---------|---------|------------------|
| `refresh` | `{uri}` | Request statistics recalculation | Extension core |
| `revealLine` | `{content: line, uri}` | Jump to line in editor | `editor.revealRange()` |
| `selectLines` | `{content: {start, end}, uri}` | Select line range in editor | `editor.selection` |
| `saveUiPersistence` | `{key, value, uri}` | Persist UI setting | `context.globalState.update()` |

Sources: [webviews/src/stats.js:177-224]()

## State Management

The webview maintains application state using VS Code's `getState()` and `setState()` APIs, enabling state persistence across panel reloads.

### State Structure

```typescript
// webviews/src/stats.js:77-90
state = {
    stats: {},                    // screenPlayStatistics object
    uipersistence: {
        chartFreeSelection: false,
        chartSnapToSection1: true,
        chartSnapToSection2: true,
        chartSnapToSection3: true,
        chartSnapToScene: true
    },
    latestversion: undefined,     // Latest document version
    activeversion: undefined,     // Version of displayed stats
    docuri: "",                   // Document URI
    selectedCategory: "overview"  // Active tab (overview/characters/scenes)
}
```

The `stats` property contains the full `screenPlayStatistics` object received from the extension. The `uipersistence` object tracks chart snapping preferences, which determine whether the chart selection brush snaps to structural boundaries (sections/scenes) or allows free-form selection.

The `latestversion` and `activeversion` fields implement a version tracking system. When the document changes, `latestversion` increments. If `latestversion !== activeversion`, the UI displays a "stale" indicator prompting the user to refresh.

Sources: [webviews/src/stats.js:77-98](), [webviews/src/stats.js:156-176]()

## Display Categories

The statistics panel organizes information into three categories, each with its own tab in the sidebar:

### Overview Category

Displays length and duration metrics with an interactive timeline chart showing cumulative action and dialogue duration.

```mermaid
graph TB
    Overview["Overview Tab"]
    
    Overview --> LengthSection["Length Section"]
    Overview --> DurationSection["Duration Section"]
    
    LengthSection --> Pages["Pages<br/>pages + pagesFractional<br/>pagesReal"]
    LengthSection --> Scenes["Scenes Count"]
    LengthSection --> Words["Word Count"]
    LengthSection --> Chars["Character Count<br/>with/without spaces"]
    LengthSection --> Lines["Line Count<br/>with/without spaces"]
    
    DurationSection --> TotalDur["Total Duration<br/>action + dialogue"]
    DurationSection --> ActionDur["Action Duration"]
    DurationSection --> DialogueDur["Dialogue Duration"]
    DurationSection --> Summary["Natural Language Summary<br/>action/dialogue balance<br/>film length category"]
    DurationSection --> Chart["Line Chart<br/>lengthchart_action<br/>lengthchart_dialogue<br/>structure overlay"]
    
    style Chart fill:#f0e1ff
```

**Diagram: Overview Category Structure**

The length section displays basic document metrics calculated by `createLengthStatistics()`. The duration section shows time-based analysis with a D3.js line chart that visualizes cumulative duration over the screenplay's progression. The chart overlays structural markers (sections and scenes) and supports brushing for range selection.

Sources: [webviews/src/stats.html:465-512](), [webviews/src/stats.js:229-453]()

### Characters Category

Displays character dialogue analysis with a multi-line chart showing speaking time per character and a sortable data table.

**Key Metrics per Character:**
- **Duration**: Total seconds of dialogue (`secondsSpoken`)
- **Lines**: Number of speaking parts (`speakingParts`)
- **Words**: Total words spoken (`wordsSpoken`)
- **Complexity**: Readability score using 6 readability algorithms (`averageComplexity`)
- **Monologues**: Count of speeches longer than 30 seconds

The character table synchronizes with the chart: hovering over a table row highlights the corresponding line in the chart. The table supports filtering, which also hides non-matching chart lines.

Sources: [webviews/src/stats.html:513-532](), [webviews/src/stats.js:350-385](), [webviews/src/stats.js:425-477]()

### Scenes Category

Displays scene and location analysis with a barcode chart visualizing scene types (INT/EXT) and times of day.

**Scene Metrics:**
- Scene count and location count
- Duration by scene type (interior, exterior, mixed)
- Duration by time of day (dawn, morning, day, dusk, evening, night)
- Natural language summary describing scene distribution

The barcode chart displays two horizontal bands: the top band shows scene type (interior/exterior), the bottom band shows time of day. Each scene is represented as a colored rectangle spanning its line range.

Sources: [webviews/src/stats.html:534-588](), [webviews/src/stats.js:481-622]()

## Chart Features

The D3.js charts provide rich interaction capabilities implemented in [webviews/src/charts/line.js]().

### Brushing and Selection

Users can click and drag to select a range in any chart. The selection behavior depends on the snapping settings:

```mermaid
graph TD
    BrushStart["User initiates brush<br/>mousedown"]
    
    BrushStart --> CheckFree{"chartFreeSelection?"}
    
    CheckFree -->|"true"| FreeBrush["Free-form selection<br/>exact pixel positions<br/>lines 376-383"]
    CheckFree -->|"false"| SnapBrush["Snap to structure<br/>lines 376-383"]
    
    SnapBrush --> CalcSnap["Calculate snap positions<br/>structurePositions array<br/>d3.bisectLeft()"]
    
    CalcSnap --> SnapCheck1{"chartSnapToSection1?"}
    CalcSnap --> SnapCheck2{"chartSnapToSection2?"}
    CalcSnap --> SnapCheck3{"chartSnapToSection3?"}
    CalcSnap --> SnapCheckScene{"chartSnapToScene?"}
    
    SnapCheck1 -->|"true"| AddSection1["Add # section positions"]
    SnapCheck2 -->|"true"| AddSection2["Add ## section positions"]
    SnapCheck3 -->|"true"| AddSection3["Add ### section positions"]
    SnapCheckScene -->|"true"| AddScenes["Add scene positions"]
    
    FreeBrush --> DisplayFooter
    AddSection1 --> DisplayFooter
    AddSection2 --> DisplayFooter
    AddSection3 --> DisplayFooter
    AddScenes --> DisplayFooter
    
    DisplayFooter["Display selection footer<br/>page range, duration range<br/>select and zoom buttons<br/>lines 388-452"]
```

**Diagram: Chart Selection and Snapping Logic**

When brushing is enabled (default), the selection snaps to structural boundaries unless free selection mode is active. The `structurePositions` array contains x-coordinates of all structural markers (sections and scenes) based on which snap settings are enabled. The `d3.bisectLeft()` function finds the nearest snap position to the mouse coordinates.

Sources: [webviews/src/charts/line.js:369-483]()

### Zoom Functionality

After selecting a range, users can click the zoom button to focus on that portion of the screenplay:

1. Extract x-domain (line range) from brush selection
2. Calculate new y-domain by finding min/max values within selected range
3. Transition chart scales to new domains over 500ms using `d3.easeCubic`
4. Update line paths and barcode rectangles with new positions
5. Reposition structure markers, caret line, and selection box
6. Show "unzoom" button to restore full view

Sources: [webviews/src/charts/line.js:627-663]()

### Editor Synchronization

The charts maintain visual synchronization with the editor through two mechanisms:

**Caret Line Indicator:**
- Extension sends `updatecaret` message when cursor moves
- Each chart updates its vertical caret line to show current editing position
- Implemented by `updatecaret()` function on each chart instance

**Selection Box:**
- Extension sends `updateselection` message when text is selected
- Charts display a colored box spanning the selected line range
- Allows users to see which screenplay section corresponds to their editor selection

Sources: [webviews/src/stats.js:125-134](), [webviews/src/charts/line.js:697-707]()

## Readability Complexity

Character dialogue complexity is calculated using six readability formulas from the `readability-scores` library:

```mermaid
graph TB
    DialoguePieces["Character dialogue pieces<br/>extracted from tokens"]
    
    DialoguePieces --> CombineSentences["Combine sentences<br/>per character<br/>lines 174-180"]
    
    CombineSentences --> ReadabilityLib["readability-scores library<br/>line 182"]
    
    ReadabilityLib --> DaleChall["Dale-Chall Formula<br/>gradeToAge()"]
    ReadabilityLib --> ARI["Automated Readability Index<br/>gradeToAge()"]
    ReadabilityLib --> Coleman["Coleman-Liau Index<br/>gradeToAge()"]
    ReadabilityLib --> FleschKincaid["Flesch-Kincaid<br/>gradeToAge()"]
    ReadabilityLib --> SMOG["SMOG Formula<br/>gradeToAge()"]
    ReadabilityLib --> GunningFog["Gunning Fog Index<br/>gradeToAge()"]
    
    DaleChall --> Average["Average of 6 scores<br/>lines 184-190"]
    ARI --> Average
    Coleman --> Average
    FleschKincaid --> Average
    SMOG --> Average
    GunningFog --> Average
    
    Average --> AgeScore["Age score<br/>capped at 22<br/>lines 116-122"]
    
    AgeScore --> CharacterComplexity["Per-character complexity<br/>averageComplexity"]
    
    CharacterComplexity --> MedianCalc["Median of all characters<br/>line 217"]
    
    MedianCalc --> OverallComplexity["Overall complexity score"]
```

**Diagram: Dialogue Complexity Calculation**

Each readability formula outputs a grade level, which is converted to an age using `gradeToAge()` (grade + 5, capped at 22). The six age scores are averaged to produce each character's `averageComplexity`. The overall screenplay complexity is the median of all character complexities.

Sources: [src/statistics.ts:116-221]()

## Duration Calculation

Duration statistics track action and dialogue time throughout the screenplay, producing data for timeline visualizations.

### Length Chart Generation

The `getLengthChart()` function processes tokens to build cumulative duration arrays:

```mermaid
graph TD
    TokenStream["Token stream iteration<br/>lines 317-361"]
    
    TokenStream --> CheckType{"Token type?"}
    
    CheckType -->|"action"| ActionToken["Action token<br/>element.time property"]
    CheckType -->|"dialogue"| DialogueToken["Dialogue token<br/>element.time property<br/>element.character"]
    CheckType -->|"other"| Skip["Skip token"]
    
    ActionToken --> UpdateAction["Accumulate to<br/>previousLengthAction<br/>Push to action array<br/>lines 322-330"]
    
    DialogueToken --> UpdateDialogue["Accumulate to<br/>previousLengthDialogue<br/>Push to dialogue array<br/>lines 324-333"]
    
    DialogueToken --> CharacterTrack["Track per character<br/>characters Map<br/>lengthTimeGlobal<br/>lengthWordsGlobal<br/>lines 334-360"]
    
    DialogueToken --> MonologueCheck{"time > 30 seconds?"}
    MonologueCheck -->|"yes"| IncrementMonologues["monologue = true<br/>monologues++<br/>lines 347-349"]
    
    UpdateAction --> ActionArray["action: lengthchartitem[]<br/>{line, length, scene}"]
    UpdateDialogue --> DialogueArray["dialogue: lengthchartitem[]<br/>{line, length, scene}"]
    CharacterTrack --> CharArrays["characters: dialoguechartitem[][]"]
    
    ActionArray --> Output
    DialogueArray --> Output
    CharArrays --> Output
    IncrementMonologues --> Output
    
    Output["Return data for charts<br/>lines 390"]
```

**Diagram: Duration Data Structure Generation**

The function iterates through all tokens, accumulating duration (`element.time` property) into running totals. For action tokens, the cumulative sum is pushed to the `action` array. For dialogue tokens, both the global dialogue array and per-character arrays are updated. Dialogues exceeding 30 seconds are flagged as monologues. Each array entry includes the line number, enabling synchronization with the editor.

Sources: [src/statistics.ts:307-391]()

### Scene Duration Breakdown

Scene properties are analyzed to compute duration by type and time:

```typescript
// Lines 363-382
parsed.properties.scenes.forEach(scene => {
    var deconstructedSlug = regex.scene_heading.exec(scene.text);
    const sceneType = locationtype(deconstructedSlug?.[1]);  // int/ext/mixed/other
    const sceneTime = locationtime(afterdash(deconstructedSlug?.[2]));  // dawn/day/night/etc
    
    // Accumulate duration by scene type
    let currentLength = scenepropDurations.get('type_'+sceneType) || 0;
    scenepropDurations.set('type_'+sceneType, 
        currentLength + scene.actionLength + scene.dialogueLength);
    
    // Accumulate duration by time of day
    currentLength = scenepropDurations.get('time_'+sceneTime) || 0;
    scenepropDurations.set('time_'+sceneTime, 
        currentLength + scene.actionLength + scene.dialogueLength);
});
```

The `locationtype()` helper parses the INT/EXT prefix using regex. The `locationtime()` helper extracts and normalizes the time of day from after the dash in the scene heading. Durations are accumulated in the `scenepropDurations` Map with keys like `"type_int"` and `"time_night"`.

Sources: [src/statistics.ts:363-382](), [src/statistics.ts:266-305]()

## Location Statistics

Location tracking analyzes where scenes take place and what times of day are used.

### Location Extraction

Locations are extracted from `parsed.properties.locations`, which is a Map of location slugs to reference arrays:

```mermaid
graph LR
    LocationMap["parsed.properties.locations<br/>Map<slug, reference[]>"]
    
    LocationMap --> Iterate["Iterate location slugs<br/>lines 224-248"]
    
    Iterate --> ExtractRefs["Get references array<br/>each reference has:<br/>- name<br/>- scene_number<br/>- line<br/>- time_of_day<br/>- interior/exterior"]
    
    ExtractRefs --> ProcessTimes["Extract unique times<br/>locationtime() normalization<br/>lines 229-231"]
    
    ExtractRefs --> ProcessType["Determine INT/EXT<br/>if both: 'mixed'<br/>if interior: 'int'<br/>if exterior: 'ext'<br/>else: 'other'<br/>lines 232-237"]
    
    ProcessTimes --> LocationObj["locationStatisticPerLocation<br/>{name, scene_numbers,<br/>times_of_day, color}"]
    ProcessType --> LocationObj
    
    LocationObj --> ColorAssign["Assign color<br/>wordToColor(location_slug)<br/>rgbToHex()<br/>line 239"]
    
    ColorAssign --> Output["locations array<br/>locationsCount<br/>lines 225-248"]
```

**Diagram: Location Statistics Generation**

The parser maintains a locations Map where each key is a normalized location slug and each value is an array of references (one per scene using that location). The statistics calculator processes this Map to extract unique times of day, determine if locations are interior/exterior/mixed, and assign colors for visualization. The `wordToColor()` utility generates deterministic colors based on the location name.

Sources: [src/statistics.ts:223-249](), [src/utils.ts]()

### Location Table Display

The locations table in the webview is implemented with DataTables and includes custom rendering:

```javascript
// webviews/src/stats.js:388-408
let locationsTable = TableChart.render("#locationStats-table", {
    data: state.stats.locationStats.locations,
    unit: "locations",
    columns: [
        { data:'name', name:"name", title:"Name" },
        { data:'number_of_scenes', name:"number_of_scenes", title:"Number of Scenes", render: renderInteger},
        { data:'times_of_day', name:"times_of_day", title:"Time", render: renderTimesOfDay, className: 'location-time'},
        { data:'interior_exterior', name:"interior_exterior", title:"INT./EXT.", render: renderIntExt, className: 'location-type'},
    ],
    createdRow: function(row, data, dataIndex) {
        // Color the first column with location color
        $(row).find("td").first().css("color", data.color);
        
        // Color each time of day tag
        $(row).find("td.location-time").html(data.times_of_day.map((it, index) => {
            return $(`<span>${it.toUpperCase()}</span>`).css('color', `var(--scenecolor-${it})`);
        }));
        
        // Color INT/EXT indicator
        $(row).find("td.location-type").first().css("color", `var(--scenecolor-${data.interior_exterior})`);
    }
});
```

The table supports sorting and filtering. When hovering over a table row, the corresponding scene rectangles in the barcode chart are highlighted.

Sources: [webviews/src/stats.js:388-421]()

## PDF Page Mapping

To display page numbers in charts and enable page-based navigation, the system generates a PDF and extracts line-to-page mappings.

### PDF Generation for Mapping

```mermaid
graph LR
    CalcStats["retrieveScreenPlayStatistics()"]
    
    CalcStats --> GenPDF["GeneratePdf()<br/>identifier: '$STATS$'<br/>line 447"]
    
    GenPDF --> PDFMaker["pdfmaker.ts<br/>builds PDF document"]
    
    PDFMaker --> ProcessLines["Process each line<br/>track page numbers<br/>track cumulative duration"]
    
    ProcessLines --> LineMap["pdfstats.linemap<br/>Map<lineNumber, info>"]
    
    LineMap --> Info["Per-line info:<br/>- page: number<br/>- cumulativeDuration: seconds<br/>- scene: string<br/>- sections: string[]"]
    
    Info --> Serialize["mapToObject(linemap)<br/>Convert Map to Object<br/>JSON.stringify()<br/>lines 448-453"]
    
    Serialize --> SendWebview["Include in<br/>screenPlayStatistics.pdfmap<br/>sent to webview"]
```

**Diagram: PDF Page Mapping Pipeline**

The special identifier `"$STATS$"` signals the PDF generator to build the line map without creating an actual output file. The `pdfstats.linemap` structure maps each line number to metadata including page number, cumulative duration, current scene, and section breadcrumbs. This data enables the charts to display contextual information when hovering or selecting.

Sources: [src/statistics.ts:447-453](), [src/pdf/pdfmaker.ts]()

### Chart Integration

The webview deserializes the PDF map and passes it to each chart:

```javascript
// webviews/src/stats.js:230
let pdfmap = objectToMap(JSON.parse(state.stats.pdfmap));

// webviews/src/stats.js:433
map: pdfmap  // passed to LineChart.render()
```

The chart's hover function queries the map to display page and time information:

```javascript
// webviews/src/charts/line.js:538-547
if (config.map) {
    let lineNb = Math.floor(xval).toString();
    if (config.map.has(lineNb)) {
        let lineinfo = config.map.get(lineNb);
        mouseG.select(".pageNumber").text("p." + lineinfo.page);
        mouseG.select(".currentTime").text(secondsToString(lineinfo.cumulativeDuration));
        mouseG.select(".scene").text(lineinfo.scene);
        mouseG.select(".breadcrumbs").html(lineinfo.sections.join("<tspan>...</tspan>"));
    }
}
```

Sources: [webviews/src/stats.js:230](), [webviews/src/charts/line.js:538-547]()

## Refresh and Versioning

The system tracks document versions to indicate when statistics are stale and need refreshing.

### Version Tracking

```mermaid
stateDiagram-v2
    [*] --> Loading: Panel opens
    Loading --> UpToDate: Stats received
    UpToDate --> Stale: Document edited
    Stale --> Loading: User clicks refresh
    Loading --> UpToDate: Stats received
    
    note right of Loading
        state.latestversion = N
        state.activeversion = undefined
        loading = true
        Display: "Loading..."
    end note
    
    note right of UpToDate
        state.latestversion = N
        state.activeversion = N
        loading = false
        Display: "Up to date"
    end note
    
    note right of Stale
        state.latestversion = N+1
        state.activeversion = N
        loading = false
        Display: "Refresh / The screenplay has been edited"
    end note
```

**Diagram: Statistics Version State Machine**

The extension increments a version counter each time the document changes. It sends `updateversion` messages to notify the webview of the latest version. When statistics are calculated, they're tagged with the version. If `state.latestversion !== state.activeversion`, the status bar shows a "stale" indicator prompting refresh.

Sources: [webviews/src/stats.js:156-176]()

### Refresh Operation

When the user clicks the refresh button:

1. Set `loading = true` and update version indicator
2. Send `postMessage({command: 'refresh', uri: state.docuri})`
3. Extension receives message and triggers statistics recalculation
4. Extension sends `updateStats` message with new statistics
5. Webview updates state and re-renders all charts and tables

Sources: [webviews/src/stats.js:177-181]()

## Summary Display

The system generates natural language summaries describing the screenplay's characteristics.

### Duration Summary

The overview tab displays a human-readable summary based on runtime and action/dialogue balance:

```javascript
// webviews/src/stats.js:267-299
let runtime = state.stats.durationStats.total / 60;
let summary = "The screenplay is ";

// Length classification
if(runtime > 260) summary += "the length of an extraordinarily long feature film. ";
else if(runtime > 240) summary += "the length of an extremely long feature film. ";
else if(runtime > 180) summary += "the length of a very long feature film. ";
else if(runtime > 140) summary += "the length of a long feature film. ";
else if(runtime > 85) summary += "the length of a feature film. ";
// ... more classifications

// Action/dialogue balance
const actionPercent = Math.round((100 * durationStats.action) / durationStats.total);
if(actionPercent > 90) summary += "It is extremely action-heavy (" + actionPercent + "% of the runtime).";
else if(actionPercent > 75) summary += "It is very action-heavy (" + actionPercent + "% of the runtime).";
// ... more balance descriptions
```

The summary classifies films into 9 length categories (from "very short film" to "extraordinarily long feature film") and 9 balance categories (from "extremely action-heavy" to "extremely dialogue-heavy").

Sources: [webviews/src/stats.js:267-299]()

### Scene Summary

The scenes tab generates a summary describing interior/exterior distribution:

```javascript
// webviews/src/stats.js:558-622
let arrayLocations = [];
for(var prop of Object.keys(durationStats.durationBySceneProp)) {
    if(prop.startsWith('type_')) {
        arrayLocations.push({
            type: prop, 
            length: val, 
            percent: Math.round((val * 100) / durationStats.total)
        });
    }
}

arrayLocations.sort((a, b) => b.length - a.length);

if(arrayLocations.length == 1) {
    sceneSummary = `The entire screenplay takes place ${humanizeSceneType(arrayLocations[0].type)}.`;
}
else if(arrayLocations.length >= 2) {
    let firstTwoDiff = arrayLocations[0].percent - arrayLocations[1].percent;
    if(firstTwoDiff > 50) {
        sceneSummary = `The vast majority of the screenplay takes place ${humanizeSceneType(arrayLocations[0].type)}...`;
    }
    // ... more summary variations
}
```

The summary analyzes the distribution of interior/exterior/mixed scenes and generates descriptions like "The majority of the screenplay takes place outside (65% of the runtime)."

Sources: [webviews/src/stats.js:558-622]()

---

**Key Files:**
- [src/statistics.ts]() - Core calculation engine
- [webviews/src/stats.js]() - Webview state and message handling
- [webviews/src/stats.html]() - UI template
- [webviews/src/charts/line.js]() - D3.js chart implementation
- [webviews/src/charts/table.js]() - DataTables wrapper
- [src/utils.ts]() - Helper functions (wordToColor, calculateDialogueDuration, etc.)

---

# Page: Statistics Calculation

# Statistics Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/afterwriting-parser.ts
- src/statistics.ts

</details>



## Purpose and Scope

This document details how screenplay statistics are calculated from parsed Fountain documents. It covers the computation of character, location, scene, length, and duration statistics from the token stream and screenplay properties produced by the parser.

For information about how these statistics are displayed to the user, see [Statistics Webview](#6.2). For details on the chart visualizations, see [Chart System](#6.3). For information about the parsing process that produces the input data, see [Parser Implementation](#3.1).

## Overview

Statistics calculation is orchestrated by the `retrieveScreenPlayStatistics` function in [src/statistics.ts:438-455](), which aggregates five categories of statistics:

| Statistic Type | Key Metrics | Primary Data Source |
|----------------|-------------|---------------------|
| **Character Statistics** | Speaking parts, words spoken, dialogue duration, complexity, monologues | Token stream dialogue blocks |
| **Location Statistics** | Scene count per location, times of day, interior/exterior classification | `screenplayProperties.locations` map |
| **Scene Statistics** | Scene titles and metadata | `screenplayProperties.scenes` array |
| **Length Statistics** | Character count, word count, line count, page count | Raw script text and PDF generation |
| **Duration Statistics** | Action time, dialogue time, per-character timelines | Token stream with time calculations |

**Sources:** [src/statistics.ts:1-456]()

## Statistics Calculation Architecture

```mermaid
graph TB
    subgraph "Input Data"
        Script["script: string<br/>(raw fountain text)"]
        Parsed["parseoutput<br/>tokens + properties"]
        Config["FountainConfig<br/>ExportConfig"]
    end
    
    subgraph "Statistics Calculation Functions"
        CreateChar["createCharacterStatistics()<br/>lines 124-221"]
        CreateLoc["createLocationStatistics()<br/>lines 223-249"]
        CreateScene["createSceneStatistics()<br/>lines 251-264"]
        CreateDur["createDurationStatistics()<br/>lines 422-436"]
        CreateLen["createLengthStatistics()<br/>lines 409-420"]
    end
    
    subgraph "Supporting Functions"
        GetLengthChart["getLengthChart()<br/>lines 307-391"]
        GetWordCount["getWordCount()<br/>line 393"]
        CalcDialogue["calculateDialogueDuration()<br/>from utils"]
        ReadabilityScores["readability-scores<br/>npm package"]
    end
    
    subgraph "PDF Generation"
        GeneratePdf["GeneratePdf()<br/>from pdf/pdf"]
        PdfStats["pdfstats<br/>{pagecount, linemap}"]
    end
    
    subgraph "Output"
        ScreenPlayStats["screenPlayStatistics<br/>{characterStats, locationStats,<br/>sceneStats, lengthStats,<br/>durationStats, pdfmap}"]
    end
    
    Script --> CreateLen
    Script --> GetWordCount
    
    Parsed --> CreateChar
    Parsed --> CreateLoc
    Parsed --> CreateScene
    Parsed --> CreateDur
    Parsed --> CreateLen
    
    CreateChar --> CalcDialogue
    CreateChar --> ReadabilityScores
    
    CreateDur --> GetLengthChart
    CreateLen --> GetWordCount
    
    Config --> GeneratePdf
    Parsed --> GeneratePdf
    GeneratePdf --> PdfStats
    PdfStats --> CreateLen
    
    CreateChar --> ScreenPlayStats
    CreateLoc --> ScreenPlayStats
    CreateScene --> ScreenPlayStats
    CreateDur --> ScreenPlayStats
    CreateLen --> ScreenPlayStats
    PdfStats --> ScreenPlayStats
    
    style CreateChar fill:#f9f,stroke:#333,stroke-width:2px
    style CreateLoc fill:#f9f,stroke:#333,stroke-width:2px
    style CreateScene fill:#f9f,stroke:#333,stroke-width:2px
    style CreateDur fill:#f9f,stroke:#333,stroke-width:2px
    style CreateLen fill:#f9f,stroke:#333,stroke-width:2px
```

**Sources:** [src/statistics.ts:438-455]()

## Character Statistics Calculation

Character statistics are computed by the `createCharacterStatistics` function, which analyzes dialogue blocks to produce per-character metrics and aggregate complexity measurements.

### Dialogue Extraction Process

```mermaid
graph LR
    subgraph "Token Stream Processing"
        Tokens["parseoutput.tokens"]
        FindChar["Find 'character' token"]
        ExtractDialogue["Extract dialogue tokens<br/>until next character"]
        DialoguePiece["dialoguePiece<br/>{character, speech}"]
    end
    
    subgraph "Per-Character Aggregation"
        DialoguePerChar["dialoguePerCharacter<br/>Map<string, string[]>"]
        CalcMetrics["Calculate metrics:<br/>- speakingParts<br/>- wordsSpoken<br/>- secondsSpoken<br/>- complexity<br/>- monologues"]
    end
    
    subgraph "Complexity Analysis"
        CombinedText["Combined dialogue text"]
        ReadabilityLib["readability-scores lib"]
        SixScores["6 readability scores:<br/>daleChall, ari,<br/>colemanLiau, fleschKincaid,<br/>smog, gunningFog"]
        AverageAge["Average age<br/>(grade + 5)"]
    end
    
    Tokens --> FindChar
    FindChar --> ExtractDialogue
    ExtractDialogue --> DialoguePiece
    DialoguePiece --> DialoguePerChar
    
    DialoguePerChar --> CalcMetrics
    DialoguePerChar --> CombinedText
    CombinedText --> ReadabilityLib
    ReadabilityLib --> SixScores
    SixScores --> AverageAge
    AverageAge --> CalcMetrics
```

**Sources:** [src/statistics.ts:124-221]()

### Character Statistics Data Structure

The function produces a `characterStatistics` object with the following structure:

```typescript
type dialogueStatisticPerCharacter = {
    name: string
    speakingParts: number       // Number of dialogue blocks
    wordsSpoken: number          // Total word count
    secondsSpoken: number        // Total dialogue duration
    averageComplexity: number    // Reading age (6-22)
    monologues: number           // Dialogue blocks > 30 seconds
    color: string                // Hex color from character name hash
}

type characterStatistics = {
    characters: dialogueStatisticPerCharacter[]
    complexity: number           // Median complexity across all characters
    characterCount: number       // Total unique characters
    monologues: number           // Total monologues in screenplay
}
```

**Key Implementation Details:**

- **Dialogue Extraction:** [src/statistics.ts:127-152]() iterates through tokens, collecting all dialogue tokens between consecutive character tokens
- **Duration Calculation:** Uses `calculateDialogueDuration` from `utils.ts` to estimate speaking time based on word count
- **Monologue Detection:** Dialogue blocks longer than 30 seconds are classified as monologues via `isMonologue()` helper
- **Complexity Scoring:** [src/statistics.ts:182-192]() uses the `readability-scores` npm package to calculate six different readability metrics, converts grades to ages (grade + 5, capped at 22), and averages them
- **Color Assignment:** Each character receives a consistent color via `wordToColor()` function that hashes the character name
- **Sorting:** Characters are sorted by speaking parts (primary) then words spoken (secondary) [src/statistics.ts:205-213]()

**Sources:** [src/statistics.ts:124-221](), [src/utils.ts:calculateDialogueDuration](), [src/utils.ts:isMonologue]()

## Location Statistics Calculation

Location statistics are computed from the `screenplayProperties.locations` map populated during parsing. The `createLocationStatistics` function [src/statistics.ts:223-249]() transforms this map into a structured array of location data.

### Location Data Flow

```mermaid
graph TB
    subgraph "Parser Output"
        LocationsMap["parsed.properties.locations<br/>Map<string, Location[]>"]
        LocationObj["Location objects:<br/>{scene_number, name,<br/>interior, exterior,<br/>time_of_day, line}"]
    end
    
    subgraph "Location Processing"
        GetSlugs["Extract location slugs<br/>(map keys)"]
        ForEachLoc["For each location slug"]
        GetRefs["Get all references<br/>(scenes at location)"]
        ExtractTOD["Extract unique<br/>times_of_day"]
        ClassifyIE["Classify int/ext:<br/>both → 'mixed'<br/>int only → 'int'<br/>ext only → 'ext'<br/>neither → 'other'"]
        AssignColor["Assign color from<br/>location slug hash"]
    end
    
    subgraph "Output Structure"
        LocationStats["locationStatisticPerLocation[]:<br/>{name, scene_numbers,<br/>times_of_day, color,<br/>interior_exterior}"]
        LocationCount["locationsCount: number"]
    end
    
    LocationsMap --> GetSlugs
    LocationsMap --> LocationObj
    GetSlugs --> ForEachLoc
    LocationObj --> GetRefs
    ForEachLoc --> GetRefs
    GetRefs --> ExtractTOD
    GetRefs --> ClassifyIE
    GetRefs --> AssignColor
    ExtractTOD --> LocationStats
    ClassifyIE --> LocationStats
    AssignColor --> LocationStats
    GetSlugs --> LocationCount
```

**Sources:** [src/statistics.ts:223-249](), [src/afterwriting-parser.ts:505-522]()

### Location Classification

The `locationtype` function [src/statistics.ts:266-279]() parses scene heading prefixes:

| Pattern | Classification |
|---------|----------------|
| `INT./EXT.` or `I./E.` | `"mixed"` |
| `INT.` or `I.` | `"int"` |
| `EXT.` or `E.` | `"ext"` |
| Other | `"other"` |

The `locationtime` function [src/statistics.ts:292-305]() normalizes time-of-day strings by:
1. Converting to lowercase
2. Removing punctuation
3. Removing words like "next", "following", "early", "late"
4. Defaulting to `"unspecified"` if empty

The `afterdash` function [src/statistics.ts:280-291]() extracts text after dash separators (`-`, `–`, `—`, `−`) to isolate time-of-day information from location names.

**Sources:** [src/statistics.ts:223-305]()

## Scene Statistics Calculation

Scene statistics are the simplest category, extracted directly from parsed tokens by the `createSceneStatistics` function [src/statistics.ts:251-264](). It iterates through all tokens and collects scene heading text:

```typescript
const createSceneStatistics = (parsed: parseoutput): sceneStatistics => {
    const sceneStats: singleSceneStatistic[] = []
    parsed.tokens.forEach ((tok) => {
        if (tok.type==="scene_heading") {
            sceneStats.push({
                title: tok.text
            });
        }
    });
    return { scenes: sceneStats }
}
```

The resulting `sceneStatistics` object contains an array of scene titles, which can be correlated with other statistics using line numbers or scene indices.

**Sources:** [src/statistics.ts:251-264]()

## Length Statistics Calculation

Length statistics are computed by the `createLengthStatistics` function [src/statistics.ts:409-420](), which combines raw text analysis with PDF generation results:

### Length Metrics

| Metric | Calculation | Source |
|--------|-------------|--------|
| `characters` | Total character count including whitespace | `script.length` |
| `characterswithoutwhitespace` | Non-whitespace characters | Regex match `\S+?` |
| `lines` | Total lines | Count `\n` matches |
| `lineswithoutwhitespace` | Non-empty lines | Regex match `^.*\S.*$` (multiline) |
| `words` | Total words | Regex match `\S+` |
| `pages` | Industry-standard page count | PDF generation |
| `pagesreal` | Actual rendered pages | PDF generation |
| `scenes` | Scene count | `parsed.properties.scenes.length` |

### Text Analysis Functions

```mermaid
graph LR
    subgraph "String Counting Functions"
        GetWordCount["getWordCount()<br/>line 393"]
        GetCharCount["getCharacterCount()<br/>line 396"]
        GetCharCountNoWS["getCharacterCountWithoutWhitespace()<br/>line 399"]
        GetLineCount["getLineCount()<br/>line 402"]
        GetLineCountNoWS["getLineCountWithoutWhitespace()<br/>line 405"]
    end
    
    subgraph "Regex Patterns"
        WordPattern["/\\S+/g"]
        CharNoWSPattern["/\\S+?/g"]
        LinePattern["/\\n/g"]
        LineNoWSPattern["/^.*\\S.*$/gm"]
    end
    
    GetWordCount --> WordPattern
    GetCharCountNoWS --> CharNoWSPattern
    GetLineCount --> LinePattern
    GetLineCountNoWS --> LineNoWSPattern
    
    WordPattern --> LengthStats["lengthStatistics"]
    CharNoWSPattern --> LengthStats
    LinePattern --> LengthStats
    LineNoWSPattern --> LengthStats
    GetCharCount --> LengthStats
```

**Sources:** [src/statistics.ts:393-420]()

### PDF-Based Length Calculation

Page counts are obtained by calling `GeneratePdf` with the special output path `"$STATS$"` [src/statistics.ts:447](), which triggers PDF generation without writing to disk. The resulting `pdfstats` object provides:

- `pagecount`: Industry-standard page count (screenplay formatting assumption: 1 page ≈ 1 minute)
- `pagecountReal`: Actual number of rendered PDF pages
- `linemap`: Mapping of source line numbers to PDF pages

**Sources:** [src/statistics.ts:409-420](), [src/statistics.ts:447](), [src/pdf/pdfmaker.ts]()

## Duration Statistics Calculation

Duration statistics track action and dialogue time throughout the screenplay, providing timeline data for charts and duration breakdowns.

### Duration Calculation Flow

```mermaid
graph TB
    subgraph "Token Processing"
        TokenStream["parseoutput.tokens"]
        ActionTokens["Action tokens<br/>time = text.length / 20"]
        DialogueTokens["Dialogue tokens<br/>time = calculateDialogueDuration()"]
    end
    
    subgraph "getLengthChart Function"
        InitArrays["Initialize arrays:<br/>action[], dialogue[],<br/>characters Map,<br/>scenes[]"]
        
        ProcessToken["For each token"]
        
        AccumulateAction["Accumulate action time<br/>previousLengthAction += time"]
        AccumulateDialogue["Accumulate dialogue time<br/>previousLengthDialogue += time"]
        
        PushActionChart["Push action chart item:<br/>{line, length, scene}"]
        PushDialogueChart["Push dialogue chart item:<br/>{line, length, scene}"]
        
        UpdateCharacter["Update character timeline:<br/>{line, lengthTimeGlobal,<br/>lengthWordsGlobal,<br/>monologue}"]
    end
    
    subgraph "Scene Analysis"
        ProcessScenes["Process scenes array"]
        DeconstructSlug["Deconstruct scene heading:<br/>locationtype(), locationtime()"]
        GroupByProp["Group durations by:<br/>type_int/ext/mixed/other<br/>time_day/night/etc"]
    end
    
    subgraph "Output"
        DurationStats["durationStatistics:<br/>{dialogue, action, total,<br/>lengthchart_action[],<br/>lengthchart_dialogue[],<br/>durationBySceneProp{},<br/>characters[][], scenes[]}"]
    end
    
    TokenStream --> ActionTokens
    TokenStream --> DialogueTokens
    
    ActionTokens --> ProcessToken
    DialogueTokens --> ProcessToken
    
    ProcessToken --> AccumulateAction
    ProcessToken --> AccumulateDialogue
    
    AccumulateAction --> PushActionChart
    AccumulateDialogue --> PushDialogueChart
    AccumulateDialogue --> UpdateCharacter
    
    PushActionChart --> InitArrays
    PushDialogueChart --> InitArrays
    UpdateCharacter --> InitArrays
    
    InitArrays --> ProcessScenes
    ProcessScenes --> DeconstructSlug
    DeconstructSlug --> GroupByProp
    
    GroupByProp --> DurationStats
```

**Sources:** [src/statistics.ts:307-436]()

### Time Calculation Methods

**Action Time:** Calculated in the parser [src/afterwriting-parser.ts:367-375]() as `(text.length - irrelevantActionLength) / 20`, where `irrelevantActionLength` accounts for inline notes that don't contribute to screen time.

**Dialogue Time:** Calculated by `calculateDialogueDuration()` from `utils.ts`, which estimates speaking time based on dialogue text length after removing inline notes [src/afterwriting-parser.ts:357-366]().

### Length Chart Data Structures

The `getLengthChart` function [src/statistics.ts:307-391]() produces several arrays for timeline visualization:

```typescript
type lengthchartitem = {
    line: number        // Source line number
    scene: string       // Current scene heading
    length: number      // Cumulative time up to this point
}

type dialoguechartitem = {
    line: number                // Source line number
    scene: string               // Current scene heading
    lengthTimeGlobal: number    // Cumulative dialogue time for character
    lengthWordsGlobal: number   // Cumulative word count for character
    monologue: boolean          // True if > 30 seconds
    lengthTime: number          // Duration of this dialogue block
    lengthWords: number         // Word count of this dialogue block
}

type sceneitem = {
    line: number                // Scene heading line
    endline: number             // Line before next scene
    scene: string               // Scene heading text
    type: 'int'|'ext'|'mixed'|'other'
    time: string                // Time of day (normalized)
}
```

**Character Timelines:** Each character gets an array of `dialoguechartitem` objects tracking cumulative dialogue time and word count, enabling per-character timeline charts.

**Scene Property Durations:** The function groups total duration (action + dialogue) by scene properties:
- `type_int`, `type_ext`, `type_mixed`, `type_other`: Total time in each location type
- `time_day`, `time_night`, `time_dawn`, etc.: Total time at each time of day

**Sources:** [src/statistics.ts:307-391](), [src/statistics.ts:49-88]()

## Statistics Aggregation

The `retrieveScreenPlayStatistics` function [src/statistics.ts:438-455]() orchestrates all statistics calculations:

### Aggregation Sequence

```mermaid
sequenceDiagram
    participant Caller
    participant RetrieveStats as "retrieveScreenPlayStatistics()"
    participant CreateChar as "createCharacterStatistics()"
    participant CreateLoc as "createLocationStatistics()"
    participant CreateScene as "createSceneStatistics()"
    participant CreateDur as "createDurationStatistics()"
    participant GenPdf as "GeneratePdf()"
    participant CreateLen as "createLengthStatistics()"
    
    Caller->>RetrieveStats: script, parsed, config, exportconfig
    
    Note over RetrieveStats: Synchronous calculations
    RetrieveStats->>CreateChar: parsed
    CreateChar-->>RetrieveStats: characterStats
    
    RetrieveStats->>CreateLoc: parsed
    CreateLoc-->>RetrieveStats: locationStats
    
    RetrieveStats->>CreateScene: parsed
    CreateScene-->>RetrieveStats: sceneStats
    
    RetrieveStats->>CreateDur: parsed
    CreateDur-->>RetrieveStats: durationStats
    
    Note over RetrieveStats: Asynchronous PDF generation
    RetrieveStats->>GenPdf: "$STATS$", config, exportconfig, parsed
    GenPdf-->>RetrieveStats: pdfstats {pagecount, linemap}
    
    RetrieveStats->>CreateLen: script, pdfstats, parsed
    CreateLen-->>RetrieveStats: lengthStats
    
    Note over RetrieveStats: Serialize PDF line map
    RetrieveStats->>RetrieveStats: JSON.stringify(pdfmap)
    
    RetrieveStats-->>Caller: screenPlayStatistics
```

**Sources:** [src/statistics.ts:438-455]()

### Output Structure

The final `screenPlayStatistics` object contains:

```typescript
type screenPlayStatistics = {
    characterStats: characterStatistics      // Character metrics
    locationStats: locationStatistics        // Location metrics
    sceneStats: sceneStatistics              // Scene titles
    lengthStats: lengthStatistics            // Word/character/page counts
    durationStats: durationStatistics        // Time-based metrics
    pdfmap: string                           // JSON mapping lines to pages
    structure: StructToken[]                 // Hierarchical structure
}
```

The `pdfmap` field contains a serialized JSON object mapping source line numbers to PDF page numbers, enabling line-to-page synchronization in the statistics webview. The `structure` field is copied directly from `parsed.properties.structure` and provides the hierarchical outline of sections and scenes.

**Sources:** [src/statistics.ts:106-114](), [src/statistics.ts:438-455]()

---

# Page: Statistics Webview

# Statistics Webview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/statistics.ts
- webviews/src/charts/line.js
- webviews/src/stats.html
- webviews/src/stats.js

</details>



## Purpose and Scope

The Statistics Webview provides an interactive visual interface for exploring screenplay statistics within VS Code. It displays calculated metrics through tables, charts, and textual summaries, allowing users to navigate between different statistical categories and interact with visualizations to explore their screenplay structure.

This page covers the webview UI implementation, message passing, state management, and user interaction. For details on how statistics are calculated, see [Statistics Calculation](#6.1). For deep implementation details of the chart rendering system, see [Chart System](#6.3).

## Architecture Overview

The statistics webview operates as a separate JavaScript context that communicates with the extension host via VS Code's message passing API.

```mermaid
graph TB
    subgraph "Extension Host"
        ExtHost["extension.ts<br/>FountainStatsPanelSerializer"]
        StatsCalc["retrieveScreenPlayStatistics()"]
        ParsedDoc["parsedDocuments Map"]
    end
    
    subgraph "Webview Context"
        StatsJS["stats.js<br/>Main Controller"]
        StateManager["state object<br/>statistics + UI state"]
        Navigation["Sidebar Navigation<br/>#sidenav"]
        ContentArea["Content Area<br/>#content"]
    end
    
    subgraph "Display Components"
        LineChart["LineChart.render()<br/>D3 line charts"]
        BarcodeChart["BarcodeChart<br/>scene visualization"]
        TableChart["TableChart.render()<br/>DataTables"]
        SummaryText["Summary Text<br/>Generated descriptions"]
    end
    
    ExtHost -->|"postMessage(updateStats)"| StatsJS
    StatsJS -->|"postMessage(revealLine)"| ExtHost
    StatsJS -->|"postMessage(refresh)"| ExtHost
    
    ParsedDoc --> StatsCalc
    StatsCalc --> ExtHost
    
    StatsJS --> StateManager
    StateManager --> Navigation
    StateManager --> ContentArea
    
    ContentArea --> LineChart
    ContentArea --> BarcodeChart
    ContentArea --> TableChart
    ContentArea --> SummaryText
    
    Navigation -.->|"category change"| ContentArea
```

**Sources:** [webviews/src/stats.js:1-672](), [src/extension.ts]() (via architecture diagram)

## Webview Initialization and State Restoration

The webview initializes by retrieving any previously persisted state from VS Code's state storage. If state exists, it immediately renders the previous statistics while awaiting fresh data.

```mermaid
sequenceDiagram
    participant VSCode as VS Code API
    participant Webview as stats.js
    participant StateStore as vscode.getState()
    participant UI as DOM Elements
    
    VSCode->>Webview: load stats.html
    Webview->>StateStore: vscode.getState()
    StateStore-->>Webview: previousState (or undefined)
    
    alt Previous state exists
        Webview->>Webview: state = previousState
        Webview->>UI: updateStats()
        Webview->>UI: versionIndicator()
        Webview->>UI: changeStatCategory()
    else No previous state
        Webview->>Webview: Initialize default state
    end
    
    VSCode->>Webview: postMessage({command: 'setstate'})
    Webview->>StateStore: vscode.setState(state)
    
    VSCode->>Webview: postMessage({command: 'updateStats'})
    Webview->>UI: updateStats()
```

The state object maintains all data and UI preferences:

| State Property | Type | Purpose |
|---|---|---|
| `stats` | `screenPlayStatistics` | Complete statistics data from extension |
| `uipersistence` | Object | Chart settings (snap options, free selection) |
| `latestversion` | number | Most recent document version |
| `activeversion` | number | Version for currently displayed statistics |
| `docuri` | string | Document URI |
| `selectedCategory` | string | Currently visible tab ('overview', 'characters', 'scenes') |

**Sources:** [webviews/src/stats.js:77-98]()

## Message Protocol

The webview implements a bidirectional message protocol for communication with the extension host.

### Extension → Webview Messages

```mermaid
graph LR
    subgraph "Message Types"
        UpdateStats["updateStats<br/>{command, content, version}"]
        UpdateVersion["updateversion<br/>{command, version, loading}"]
        SetState["setstate<br/>{command, uri}"]
        UpdateCaret["updatecaret<br/>{command, content: line}"]
        UpdateSelection["updateselection<br/>{command, content: {start, end}}"]
        UpdateUI["updateUiPersistence<br/>{command, content: {key, value}}"]
    end
    
    UpdateStats -->|"Updates all statistics data"| Action1["state.stats = content<br/>state.activeversion = version<br/>updateStats()"]
    UpdateVersion -->|"Signals new version available"| Action2["state.latestversion = version<br/>versionIndicator()"]
    SetState -->|"Sets document context"| Action3["state.docuri = uri"]
    UpdateCaret -->|"Syncs editor cursor position"| Action4["chart.updatecaret(line)"]
    UpdateSelection -->|"Syncs editor selection"| Action5["chart.updateselection(start, end)"]
    UpdateUI -->|"Syncs UI preferences"| Action6["state.uipersistence[key] = value"]
```

**Sources:** [webviews/src/stats.js:105-141]()

### Webview → Extension Messages

The webview sends messages back to the extension for navigation and state persistence:

| Command | Parameters | Purpose |
|---|---|---|
| `refresh` | `{uri}` | Request fresh statistics calculation |
| `revealLine` | `{line, uri}` | Navigate editor to specific line |
| `selectLines` | `{start, end, uri}` | Select line range in editor |
| `saveUiPersistence` | `{key, value, uri}` | Persist UI preference to global state |

**Sources:** [webviews/src/stats.js:177-224]()

## UI Structure and Navigation

The webview uses a sidebar navigation pattern with three main categories:

```mermaid
graph TB
    Container["#maincontent.splitview"]
    
    Container --> Sidebar["#sidenav<br/>200px fixed width"]
    Container --> Content["#content<br/>Dynamic content area"]
    
    Sidebar --> NavTitle["Title: Statistics"]
    Sidebar --> NavItems["Navigation Items<br/>ul > li[data-group]"]
    Sidebar --> Footer[".footer<br/>Version indicator"]
    
    NavItems --> Overview["overview (active by default)"]
    NavItems --> Characters["characters"]
    NavItems --> Scenes["scenes"]
    
    Content --> OverviewContent["div[data-group='overview']<br/>Length + Duration stats"]
    Content --> CharactersContent["div[data-group='characters']<br/>Character tables + charts"]
    Content --> ScenesContent["div[data-group='scenes']<br/>Scene breakdowns"]
    
    NavItems -.->|"click handler"| ChangeCategory["changeStatCategory()"]
    ChangeCategory --> HideAll["Hide all content divs"]
    ChangeCategory --> ShowActive["Show active div[data-group]"]
    ChangeCategory --> ResizeCharts["Resize visible charts"]
```

Category switching is handled by updating visibility and resizing charts to fit the new layout:

```javascript
// Simplified logic from stats.js
function changeStatCategory(element) {
    // Update sidebar active state
    $('.sidenav [data-group]').removeClass('active');
    $(element).addClass('active');
    
    // Show/hide content areas
    let activegroup = $(element).attr('data-group');
    $('#content > div').each((i, div) => {
        div.style.display = (div.getAttribute('data-group') == activegroup) ? 'block' : 'none';
    });
    
    // Resize charts in active category
    charts.forEach(chart => {
        if (chart.group == activegroup && chart.chart.resize) {
            chart.chart.resize();
        }
    });
}
```

**Sources:** [webviews/src/stats.js:639-672](), [webviews/src/stats.html:144-203]()

## Statistics Display System

### Overview Category

The overview displays high-level metrics organized into three sections:

**Length Statistics** (displayed as flexbox grid):
- Pages (with fractional eighths display)
- Scenes count
- Words count
- Characters count (with/without spaces)
- Lines count (with/without spaces)

**Duration Statistics**:
- Total duration (prominent)
- Action duration
- Dialogue duration
- Auto-generated summary text analyzing screenplay length and balance
- Duration chart (200px height line chart)

```mermaid
graph LR
    UpdateStats["updateStats()"] --> ParseData["Parse pdfmap JSON"]
    ParseData --> UpdateLength["Update Length Stats<br/>DOM elements"]
    ParseData --> UpdateDuration["Update Duration Stats<br/>DOM elements"]
    UpdateDuration --> GenerateSummary["Generate Summary Text"]
    
    GenerateSummary --> RuntimeAnalysis["Analyze runtime<br/>(0-3min, 3-15min, etc.)"]
    GenerateSummary --> BalanceAnalysis["Analyze action/dialogue %"]
    RuntimeAnalysis --> SummaryText["Set #durationStats-summary"]
    BalanceAnalysis --> SummaryText
    
    ParseData --> RenderChart["Render Duration Chart<br/>LineChart.render()"]
```

The summary text generation uses thresholds to categorize screenplay length:

| Runtime | Classification |
|---|---|
| 0-0.5 min | extremely small short film |
| 0.5-3 min | small short film |
| 3-15 min | short film |
| 15-25 min | medium-length short film |
| 25-40 min | featurette |
| 40-50 min | between short and feature |
| 50-85 min | short feature film |
| 85-140 min | feature film |
| 140-180 min | long feature film |
| 180+ min | very/extremely long feature film |

**Sources:** [webviews/src/stats.js:229-300](), [webviews/src/stats.html:465-512]()

### Characters Category

The characters category combines statistical summaries, interactive charts, and sortable tables:

**Summary Metrics**:
- Total character count
- Monologue count
- Dialogue complexity (median readability score)

**Character Duration Chart** (256px height):
- Multi-line chart showing cumulative dialogue time per character
- Monologue markers (circles at points exceeding 30 seconds)
- Color-coded by character (consistent with table)

**Character Table** (DataTables):

| Column | Render Function | Sort Behavior |
|---|---|---|
| Name | Plain text | Alphabetical |
| Duration | `secondsToString()` | By raw seconds (descending) |
| Lines | Integer | Inverted (descending) |
| Words | Integer | Inverted (descending) |
| Complexity | Float (1 decimal) | Inverted (descending) |
| Monologues | Integer | Inverted (descending) |

The table and chart are synchronized - hovering over a table row highlights the corresponding line in the chart:

**Sources:** [webviews/src/stats.js:302-386](), [webviews/src/stats.html:513-533]()

### Scenes Category

The scenes category provides scene breakdown and location analysis:

**Summary Metrics**:
- Total scenes count
- Total locations count

**Scene Duration Breakdown** (flex items showing durations by):
- Interior vs Exterior vs Mixed
- Dawn, Morning, Day, Evening, Dusk, Night
- Auto-generated scene summary text

**Scene Timeline Chart** (180px barcode chart):
- Two-row barcode visualization
- Top row: scene type (int/ext/mixed/other) color-coded
- Bottom row: time of day color-coded
- Click to navigate to scene in editor

**Locations Table**:

| Column | Content |
|---|---|
| Name | Location name (colored) |
| Number of Scenes | Integer count |
| Time | Comma-separated times (color-coded) |
| INT./EXT. | Scene type (color-coded) |

CSS variables define scene colors:

```css
--scenecolor-dawn: rgb(202 173 142 / 50%);
--scenecolor-day: rgb(202 173 142);
--scenecolor-dusk: rgba(92, 51, 167, 0.5);
--scenecolor-night: rgb(116 85 173);
--scenecolor-int: rgb(177 104 82);
--scenecolor-ext: rgb(82 173 160);
--scenecolor-mixed: rgb(138 61 61);
```

**Sources:** [webviews/src/stats.js:481-622](), [webviews/src/stats.html:534-588](), [webviews/src/stats.html:7-18]()

## Interactive Chart Features

The charts support multiple interaction modes for exploring screenplay structure:

### Hover Display

When hovering over a chart, contextual information appears in the header:

```mermaid
graph LR
    MouseMove["mousemove event"] --> GetPosition["x.invert(mouse[0])"]
    GetPosition --> BisectData["bisect() on each dataset"]
    BisectData --> LookupPDF["config.map.get(lineNb)"]
    LookupPDF --> UpdateHeader["Update header texts"]
    
    UpdateHeader --> PageNumber[".pageNumber<br/>p.42"]
    UpdateHeader --> CurrentTime[".currentTime<br/>00:23:15"]
    UpdateHeader --> Scene[".scene<br/>INT. KITCHEN - DAY"]
    UpdateHeader --> Breadcrumbs[".breadcrumbs<br/>Act I › Scene 5"]
```

**Sources:** [webviews/src/charts/line.js:513-549]()

### Brush Selection

Users can click and drag to select a range on any chart. The selection can snap to structural boundaries based on UI persistence settings:

```mermaid
graph TB
    BrushStart["d3.brushX()<br/>on start"] --> InitSelection["selectionExists = true"]
    
    BrushMove["on brush"] --> CheckSnap{"chartFreeSelection?"}
    CheckSnap -->|"false"| SnapToStructure["Snap extent to<br/>structurePositions[]"]
    CheckSnap -->|"true"| UseRaw["Use raw selection"]
    
    SnapToStructure --> UpdateUI1["Update footer buttons<br/>selectionRightFooter"]
    UseRaw --> UpdateUI1
    UpdateUI1 --> ShowDuration["Display selected duration"]
    
    BrushEnd["on end"] --> PersistSelection["brushSelection = extent"]
    BrushEnd --> HideFooter["Hide footer if no selection"]
```

Snap points are calculated from the screenplay structure and stored in `structurePositions[]`:

| Structure Type | Snap Setting | Opacity |
|---|---|---|
| Section level 1 (#) | `chartSnapToSection1` | 1.0 |
| Section level 2 (##) | `chartSnapToSection2` | 0.5 |
| Section level 3+ (###) | `chartSnapToSection3` | 0.25 |
| Scene heading | `chartSnapToScene` | varies |

**Sources:** [webviews/src/charts/line.js:98-153](), [webviews/src/charts/line.js:359-483]()

### Zoom Functionality

Selecting a range and clicking the zoom button rescales the chart to focus on that selection:

```javascript
function zoomChart() {
    let xstart = x.invert(brushSelection[0]);
    let xend = x.invert(brushSelection[1]);
    
    // Update x domain to selection
    x.domain([xstart, xend]);
    
    // Calculate y domain from visible data
    let sliced = datas[i].slice(bisect(xstart, i).index, bisect(xend, i).index+1);
    let extent = d3.extent(sliced, d => d[config.yvalue]);
    y.domain([extent[0], extent[1]]);
    
    // Animate transition
    vis.selectAll('.chart-data').each(function (d, i) {
        d3.select(this).transition().ease(d3.easeCubic).duration(500).attr('d', line(datas[i]));
    });
    
    // Show unzoom button
    rightbuttons.select(".unzoom").attr("visibility", "visible");
}
```

The unzoom button restores the original domain with a similar animated transition.

**Sources:** [webviews/src/charts/line.js:627-663](), [webviews/src/charts/line.js:322-341]()

### Editor Synchronization

The charts display visual indicators synchronized with the editor:

**Caret Line**: A thin vertical line showing the current cursor position in the editor.

**Selection Box**: A semi-transparent rectangle highlighting the currently selected text range.

These are updated via message handlers:

```javascript
window.addEventListener('message', event => {
    if (event.data.command == 'updatecaret') {
        for (let i = 0; i < charts.length; i++) {
            if (charts[i].chart.updatecaret)
                charts[i].chart.updatecaret(event.data.content);
        }
    } else if (event.data.command == 'updateselection') {
        for (let i = 0; i < charts.length; i++) {
            if (charts[i].chart.updateselection)
                charts[i].chart.updateselection(event.data.content.start, event.data.content.end);
        }
    }
});
```

**Sources:** [webviews/src/stats.js:125-134](), [webviews/src/charts/line.js:698-708]()

### Context Menu for Grid Snapping

Right-clicking the snap button opens a context menu for configuring snap behavior:

```mermaid
graph TB
    SnapButton["button.rightbutton.snap"] --> ContextMenu["$.contextMenu()"]
    
    ContextMenu --> FreeSelection["Free Selection<br/>checkbox"]
    ContextMenu --> SnapSection1["Snap to # section<br/>checkbox (disabled if free)"]
    ContextMenu --> SnapSection2["Snap to ## section<br/>checkbox (disabled if free)"]
    ContextMenu --> SnapSection3["Snap to ###+ section<br/>checkbox (disabled if free)"]
    ContextMenu --> SnapScene["Snap to scenes<br/>checkbox (disabled if free)"]
    
    FreeSelection -->|"toggle"| SavePersistence["saveUiPersistence"]
    SnapSection1 -->|"toggle"| SavePersistence
    SnapSection2 -->|"toggle"| SavePersistence
    SnapSection3 -->|"toggle"| SavePersistence
    SnapScene -->|"toggle"| SavePersistence
    
    SavePersistence --> RecalcStructure["calculateStructurePositions()"]
```

The custom checkbox type uses jQuery contextMenu:

**Sources:** [webviews/src/stats.js:12-70](), [webviews/src/charts/line.js:249-320]()

## Version Management and Refresh

The webview tracks two version numbers to detect when statistics are stale:

```mermaid
stateDiagram-v2
    [*] --> Loading: Initial load
    Loading --> UpToDate: updateStats (activeversion = latestversion)
    UpToDate --> Stale: updateversion (latestversion > activeversion)
    Stale --> Loading: User clicks refresh
    Loading --> UpToDate: updateStats received
    UpToDate --> Loading: User clicks refresh
```

The status bar indicator reflects the current state:

| State | CSS Class | Button Text | Details Text |
|---|---|---|---|
| Loading | `.loading` | "Loading" | "Please wait..." |
| Up to Date | (none) | "Refresh" | "Up to date" |
| Stale | `.stale` | "Refresh" | "The screenplay has been edited" |

When the user clicks refresh:

```javascript
document.getElementById("versionIndicator").addEventListener('click', () => {
    loading = true;
    versionIndicator();
    vscode.postMessage({ command: 'refresh', uri: state.docuri });
});
```

The extension responds by recalculating statistics and sending an `updateStats` message.

**Sources:** [webviews/src/stats.js:156-181]()

## Table Rendering System

Tables use DataTables.js for sorting, pagination, and search functionality. The `TableChart.render()` function provides a standardized interface:

```javascript
TableChart.render(selector, {
    data: array,              // Array of objects to display
    unit: string,             // Unit name for pagination ("characters", "locations")
    columns: [                // Column definitions
        {
            data: 'propertyName',
            name: 'columnId',
            title: 'Display Title',
            render: renderFunction,  // Optional custom renderer
            className: 'css-class',  // Optional CSS class
            alwaysvisible: boolean   // Optional: prevent hiding
        }
    ],
    createdRow: function(row, data, dataIndex) {
        // Optional: customize row after creation
        // Used for applying colors, custom formatting
    }
})
```

Custom render functions transform data for different contexts:

| Render Function | Display | Sort | Purpose |
|---|---|---|---|
| `renderDuration` | `secondsToString()` | `-data` (descending) | Show HH:MM:SS format |
| `renderInteger` | `data.toFixed(0)` | `data` | Show whole numbers |
| `renderComplexity` | `data.toFixed(1)` | `-data` | Show 1 decimal |
| `renderInvert` | unchanged | `-data` | Reverse sort order |
| `renderTimesOfDay` | `join(', ')` | `data` | Show comma list |
| `renderIntExt` | `toUpperCase() + '.'` | `data` | Show abbreviated type |

**Sources:** [webviews/src/stats.js:309-420](), [webviews/src/charts/table.js]() (referenced but not provided)

## UI Persistence System

Chart and table preferences persist across sessions via VS Code's global state:

```mermaid
sequenceDiagram
    participant User
    participant ContextMenu
    participant StatsJS as stats.js
    participant Extension as extension.ts
    participant GlobalState as context.globalState
    
    User->>ContextMenu: Toggle snap setting
    ContextMenu->>StatsJS: Update state.uipersistence
    StatsJS->>StatsJS: vscode.setState(state)
    StatsJS->>Extension: postMessage(saveUiPersistence)
    Extension->>GlobalState: update(key, value)
    
    Note over Extension,GlobalState: On next session
    
    Extension->>StatsJS: postMessage(updateUiPersistence)
    StatsJS->>StatsJS: state.uipersistence[key] = value
    StatsJS->>StatsJS: vscode.setState(state)
```

Persisted UI settings:

| Key | Type | Default | Purpose |
|---|---|---|---|
| `chartFreeSelection` | boolean | false | Enable/disable snap-to-grid |
| `chartSnapToSection1` | boolean | true | Snap to level 1 sections |
| `chartSnapToSection2` | boolean | true | Snap to level 2 sections |
| `chartSnapToSection3` | boolean | true | Snap to level 3+ sections |
| `chartSnapToScene` | boolean | true | Snap to scene headings |

**Sources:** [webviews/src/stats.js:77-90](), [webviews/src/stats.js:135-138]()

## Chart Registration System

Charts are registered in a global array that enables coordinated updates:

```javascript
// Chart registration pattern
charts.push({
    group: 'overview',           // Category this chart belongs to
    chart: LineChart.render(     // Chart instance with methods
        selector,                // DOM selector
        data,                    // Chart data
        state.uipersistence,     // UI settings
        config                   // Chart configuration
    )
});

// Later: resize all charts in active category
window.addEventListener('resize', event => {
    for (let i = 0; i < charts.length; i++) {
        if (charts[i].group == state.selectedCategory) {
            charts[i].chart.resize(event);
        }
    }
});
```

Each chart instance returns an interface with methods:

| Method | Parameters | Purpose |
|---|---|---|
| `updatecaret` | `(line: number)` | Update caret position indicator |
| `updateselection` | `(start: number, end: number)` | Update selection box |
| `resize` | `(event?)` | Recalculate layout and redraw |

**Sources:** [webviews/src/stats.js:425-498](), [webviews/src/stats.js:148-154]()

## Utility Functions

The webview includes several utility functions for data formatting:

### Time Formatting

```javascript
function secondsToString(seconds) {
    var time = new Date(null);
    time.setHours(0);
    time.setMinutes(0);
    time.setSeconds(seconds);
    return padZero(time.getHours()) + ":" + padZero(time.getMinutes()) + ":" + padZero(time.getSeconds());
}
```

### Fractional Page Display

Pages are displayed with fractional eighths using Unicode superscripts:

| Input | Output |
|---|---|
| 0 | "" |
| 1 | "¹⁄₈" |
| 2 | "²⁄₈" |
| 3 | "³⁄₈" |
| 4 | "⁴⁄₈" |
| 5 | "⁵⁄₈" |
| 6 | "⁶⁄₈" |
| 7 | "⁷⁄₈" |

When the fractional part equals 8/8, it increments the whole number instead.

### Number Formatting

Uses `Intl.NumberFormat()` for locale-aware thousand separators.

**Sources:** [webviews/src/stats.js:183-200](), [webviews/src/stats.js:625-637]()

---

# Page: Chart System

# Chart System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webviews/src/charts/line.js
- webviews/src/stats.html
- webviews/src/stats.js

</details>



## Purpose and Scope

The Chart System provides D3.js-based interactive data visualizations within the Statistics webview. It renders screenplay data as line charts (for duration/character analysis) and barcode charts (for scene properties), with features including brushing, zooming, editor synchronization, and configurable snapping behavior.

For information about statistics calculation, see [Statistics Calculation](#6.1). For the webview container and communication, see [Statistics Webview](#6.2).

---

## Chart Architecture Overview

The chart system consists of three specialized chart renderers that share common D3.js infrastructure and interaction patterns.

**Chart System Component Diagram**

```mermaid
graph TB
    StatsJS["stats.js<br/>Chart Manager"]
    LineChart["charts/line.js<br/>LineChart.render()"]
    BarcodeChart["charts/barcode.js<br/>BarcodeChart (via line.js)"]
    TableChart["charts/table.js<br/>TableChart.render()"]
    
    D3["D3.js Library<br/>Scales, Selections, Brushing"]
    jQuery["jQuery + DataTables<br/>Table Rendering"]
    
    StatsJS -->|"creates line charts"| LineChart
    StatsJS -->|"creates barcode charts"| LineChart
    StatsJS -->|"creates tables"| TableChart
    
    LineChart --> D3
    TableChart --> jQuery
    
    StatsJS -->|"stores in charts[]"| ChartsArray["charts array<br/>[{group, chart}]"]
    
    ChartsArray -->|"updatecaret(line)"| LineChart
    ChartsArray -->|"updateselection(start,end)"| LineChart
    ChartsArray -->|"resize()"| LineChart
    
    subgraph "Chart Instances"
        Duration["Duration Chart<br/>group: 'overview'"]
        Characters["Character Chart<br/>group: 'characters'"]
        Scenes["Scene Chart<br/>group: 'scenes'"]
    end
    
    ChartsArray --> Duration
    ChartsArray --> Characters
    ChartsArray --> Scenes
```

**Sources:** [webviews/src/stats.js:72-76](), [webviews/src/stats.js:425-498](), [webviews/src/charts/line.js:5-10]()

---

## Chart Types and Data Structures

### Line Charts

Line charts visualize continuous data over screenplay lines, used for duration analysis and character speaking time.

| Configuration Property | Purpose | Example Values |
|----------------------|---------|----------------|
| `yvalue` | Y-axis data property | `'length'`, `'lengthTimeGlobal'` |
| `xvalue` | X-axis data property (line number) | `'line'` |
| `display` | Rendering mode | `'line'`, `'barcode'` |
| `pointvalue` | Optional point markers | `'monologue'` |
| `labels` | Line labels for legend | Character names array |
| `colors` | Line colors | Color array from character stats |
| `map` | Page mapping for tooltips | `pdfmap` Map object |
| `structure` | Hierarchical screenplay structure | Section/scene tokens |

**Duration Chart Configuration Example**

```mermaid
graph LR
    Data["Data Arrays<br/>lengthchart_action<br/>lengthchart_dialogue"]
    Config["Config Object"]
    Rendered["Rendered SVG<br/>durationStats-lengthchart"]
    
    Data -->|"LineChart.render()"| Rendered
    Config -->|"yvalue: 'length'<br/>xvalue: 'line'<br/>display: 'line'"| Rendered
    
    UIPersist["uipersistence<br/>chartFreeSelection<br/>chartSnapToScene<br/>etc."] --> Config
    Structure["structure<br/>sections + scenes"] --> Config
    PDFMap["pdfmap<br/>line → page/duration"] --> Config
```

**Sources:** [webviews/src/stats.js:427-453](), [webviews/src/charts/line.js:27-78]()

### Barcode Charts

Barcode charts display discrete scene properties as colored horizontal bars, showing interior/exterior and time-of-day information.

```mermaid
graph TB
    SceneData["Scene Data<br/>{line, endline, time, type}"]
    BarcodeRender["Barcode Rendering<br/>display: 'barcode'"]
    SVGRects["SVG rect elements<br/>colored by data-y attribute"]
    
    SceneData --> BarcodeRender
    BarcodeRender --> SVGRects
    
    CSSColors["CSS Color Variables<br/>--scenecolor-int<br/>--scenecolor-ext<br/>--scenecolor-dawn<br/>etc."]
    
    SVGRects -.->|"data-y='int'"| CSSColors
    
    subgraph "Scene Properties"
        Interior["type_int"]
        Exterior["type_ext"]
        Dawn["time_dawn"]
        Day["time_day"]
        Night["time_night"]
    end
```

**Sources:** [webviews/src/stats.js:482-498](), [webviews/src/charts/line.js:158-174](), [webviews/src/stats.html:396-419]()

### Data Tables

Data tables use jQuery DataTables for sortable, searchable character and location statistics.

| Table | Columns | Special Features |
|-------|---------|------------------|
| Character Table | name, duration, lines, words, complexity, monologues | Syncs hover state with chart |
| Location Table | name, number_of_scenes, times_of_day, interior_exterior | Highlights scene bars on hover |

**Sources:** [webviews/src/stats.js:350-421](), [webviews/src/charts/table.js]()

---

## D3.js Rendering Pipeline

### Scale Calculation and SVG Structure

The rendering pipeline initializes D3 scales and constructs a layered SVG structure.

**D3 Scale and Domain Setup**

```mermaid
graph TB
    DataAnalysis["Data Analysis<br/>Find min, max, longestData"]
    ScaleCreation["D3 Scale Creation"]
    SVGStructure["SVG Layer Structure"]
    
    DataAnalysis --> ScaleCreation
    ScaleCreation --> SVGStructure
    
    subgraph "Scales"
        XScale["x = d3.scaleLinear()<br/>domain: [0, longestData-1]<br/>range: [0, width]"]
        YScale["y = d3.scaleLinear()<br/>domain: [min, max]<br/>range: [h-padding, padding]"]
    end
    
    subgraph "SVG Layers (z-order)"
        ChartContainer["chart-container rect"]
        SelectionBox["selection-box rect"]
        StructureContainer["chart-structurecontainer g"]
        LineContainer["chart-linecontainer g"]
        BarcodeContainer["chart-barcodecontainer g"]
        PointContainer["chart-pointcontainer g"]
        MouseEffects["mouse-over-effects g"]
        Brush["brush g"]
    end
    
    XScale --> SVGStructure
    YScale --> SVGStructure
```

**Sources:** [webviews/src/charts/line.js:30-86]()

### Path and Element Generation

**Line Chart Path Generation**

The line generator converts data points to SVG path definitions:

[webviews/src/charts/line.js:71-78]()
- `d3.line()` creates path generator
- `.x()` maps `config.xvalue` to x-scale
- `.y()` maps `config.yvalue` to y-scale
- `.curve(d3.curveLinear)` for straight line segments

**Line Rendering Loop**

```mermaid
graph LR
    Datas["datas array<br/>[data1, data2, ...]"]
    Loop["for each dataset"]
    Path["append('path')<br/>.attr('d', line(data))"]
    Attrs["Set attributes<br/>data-line<br/>data-label<br/>stroke color"]
    
    Datas --> Loop
    Loop --> Path
    Path --> Attrs
    
    Points["Optional point markers<br/>if config.pointvalue"]
    Loop --> Points
```

**Sources:** [webviews/src/charts/line.js:177-199]()

### Structure Lines

Structure lines indicate scene and section boundaries with configurable snapping points.

**Structure Line Rendering Process**

```mermaid
graph TB
    Structure["config.structure<br/>Hierarchical tokens"]
    Recursive["appendStructLine()<br/>Recursive traversal"]
    
    Structure --> Recursive
    
    Recursive --> Check{Token type?}
    
    Check -->|"section level 1"| Section1["Vertical line<br/>opacity: 1<br/>snap if enabled"]
    Check -->|"section level 2"| Section2["Vertical line<br/>opacity: 0.5<br/>snap if enabled"]
    Check -->|"section level 3+"| Section3["Vertical line<br/>opacity: 0.25<br/>snap if enabled"]
    Check -->|"scene"| Scene["Vertical line<br/>snap if enabled"]
    
    Section1 --> Positions["structurePositions[]<br/>Array of x positions"]
    Section2 --> Positions
    Section3 --> Positions
    Scene --> Positions
    
    Positions --> Brush["Used by brush.move<br/>for snapping"]
```

**Sources:** [webviews/src/charts/line.js:97-153]()

---

## Interactive Features

### Brushing and Selection

The brush system allows users to select regions of the chart for detailed analysis or zooming.

**Brush Configuration and Event Flow**

```mermaid
sequenceDiagram
    participant User
    participant Brush as "d3.brushX()"
    participant SnapLogic as "Snap Logic"
    participant Footer as "Selection Footer"
    participant Extension as "Extension Host"
    
    User->>Brush: Start drag
    Brush->>Brush: 'start' event
    
    User->>Brush: Dragging
    Brush->>Brush: 'brush' event
    
    Brush->>SnapLogic: Check uipersistence.chartFreeSelection
    
    alt Free selection disabled
        SnapLogic->>SnapLogic: d3.bisectLeft(structurePositions)
        SnapLogic->>Brush: Snap to nearest structure
    end
    
    Brush->>Footer: Update position and content
    Footer->>Footer: Calculate button placement
    Footer->>Footer: Display page range and duration
    
    User->>Brush: Release
    Brush->>Brush: 'end' event
    
    User->>Footer: Click "Select in Editor"
    Footer->>Extension: revealSelection(linestart, lineend)
```

**Brush Event Handlers**

| Event | Trigger | Actions |
|-------|---------|---------|
| `'start'` | User begins drag | Set `selectionExists = true` |
| `'brush'` | User dragging | Snap selection if enabled, update footer UI, calculate hover values |
| `'end'` | User releases | Store `brushSelection`, hide footer if no extent |

**Sources:** [webviews/src/charts/line.js:369-483]()

### Snapping Behavior

Snapping constrains selections to scene and section boundaries for precise analysis.

**Snapping Configuration Options**

```mermaid
graph TB
    Menu["Context Menu<br/>.button.rightbutton.snap"]
    
    Menu --> Free["chartFreeSelection<br/>Disable all snapping"]
    Menu --> S1["chartSnapToSection1<br/># sections"]
    Menu --> S2["chartSnapToSection2<br/>## sections"]
    Menu --> S3["chartSnapToSection3<br/>###+ sections"]
    Menu --> Scene["chartSnapToScene<br/>Scene headings"]
    
    Free -.->|"disables"| S1
    Free -.->|"disables"| S2
    Free -.->|"disables"| S3
    Free -.->|"disables"| Scene
    
    State["state.uipersistence"]
    
    S1 --> State
    S2 --> State
    S3 --> State
    Scene --> State
    Free --> State
    
    State -->|"saveUiPersistence"| VSCode["vscode.postMessage()"]
```

**Sources:** [webviews/src/stats.js:251-320](), [webviews/src/charts/line.js:113-131]()

### Zooming

Zooming focuses on a selected region, rescaling both axes for detail examination.

**Zoom Operation Flow**

```mermaid
graph TB
    ZoomBtn["Zoom Button Click<br/>zoomChart()"]
    
    ZoomBtn --> CalcDomain["Calculate new domains<br/>x: [xstart, xend]<br/>y: [ymin, ymax]"]
    
    CalcDomain --> SliceData["Slice data arrays<br/>bisect(xstart).index<br/>to bisect(xend).index"]
    
    SliceData --> YExtent["d3.extent() for y values<br/>Find min/max in range"]
    
    YExtent --> UpdateScales["Update x.domain() and y.domain()"]
    
    UpdateScales --> Transition["Transition paths and bars<br/>duration: 500ms<br/>ease: d3.easeCubic"]
    
    Transition --> Reposition["Reposition structure lines<br/>Reposition caret/selection<br/>Reposition points"]
    
    Reposition --> ShowUnzoom["Show unzoom button<br/>rightbuttonsWidth = 72"]
    
    UnzoomBtn["Unzoom Button"] --> ResetDomain["Reset to original domain"]
    ResetDomain --> Transition
```

**Sources:** [webviews/src/charts/line.js:627-663](), [webviews/src/charts/line.js:322-340]()

### Hover and Tooltips

Hovering displays contextual information about the screenplay at the mouse position.

**Hover Information Display**

| Element | Class | Content | Data Source |
|---------|-------|---------|-------------|
| Page Number | `.pageNumber` | "p.X" | `config.map.get(line).page` |
| Current Time | `.currentTime` | "HH:MM:SS" | `config.map.get(line).cumulativeDuration` |
| Breadcrumbs | `.breadcrumbs` | Section hierarchy | `lineinfo.sections.join()` |
| Scene | `.scene` | Scene heading | `lineinfo.scene` |

**Sources:** [webviews/src/charts/line.js:530-549](), [webviews/src/charts/line.js:220-229]()

---

## Editor Synchronization

### Caret Position Tracking

The extension sends caret position updates to charts, which display a vertical indicator line.

**Caret Update Flow**

```mermaid
sequenceDiagram
    participant Editor as "VS Code Editor"
    participant Extension as "extension.ts"
    participant Webview as "stats.js"
    participant Charts as "charts array"
    
    Editor->>Extension: onDidChangeTextEditorSelection
    Extension->>Webview: postMessage({command: 'updatecaret', content: line})
    
    Webview->>Charts: for each chart
    Charts->>Charts: chart.updatecaret(line)
    
    Charts->>Charts: caretline = line
    Charts->>Charts: positionCaret()
    
    Charts->>SVG: select('.caret-line').attr('x', x(caretline))
```

**Caret Line Implementation**

[webviews/src/charts/line.js:350-355]() - SVG rect element with class `caret-line`  
[webviews/src/charts/line.js:688-695]() - `positionCaret()` function with optional animation  
[webviews/src/charts/line.js:697-701]() - `updatecaret()` public API

**Sources:** [webviews/src/stats.js:125-129](), [webviews/src/charts/line.js:697-701]()

### Selection Highlighting

Editor text selections are highlighted on charts as a colored rectangle.

**Selection Box Positioning**

```mermaid
graph LR
    Update["updateselection(start, end)"]
    Store["selectionstart = start<br/>selectionend = end"]
    Position["positionSelection()"]
    Calculate["linestartX = x(start)<br/>lineendX = x(end)"]
    SVG["selection-box<br/>.attr('x', linestartX)<br/>.attr('width', lineendX - linestartX)"]
    
    Update --> Store
    Store --> Position
    Position --> Calculate
    Calculate --> SVG
```

**Sources:** [webviews/src/stats.js:130-134](), [webviews/src/charts/line.js:665-672](), [webviews/src/charts/line.js:702-706]()

### Bidirectional Navigation

Users can navigate from charts to editor positions via double-click or selection actions.

**Reveal Line Operations**

| Trigger | Function Called | Extension Command | Effect |
|---------|----------------|-------------------|--------|
| Double-click chart | `config.revealLine(line)` | `revealLine` | Scroll editor to line |
| Click "Select in Editor" | `config.revealSelection(start, end)` | `selectLines` | Select range in editor |

**Sources:** [webviews/src/charts/line.js:507-511](), [webviews/src/charts/line.js:230-235](), [webviews/src/stats.js:219-224]()

---

## Resize and Layout Management

### Responsive Resize Handler

Charts respond to window resize events by recalculating scales and repositioning all elements.

**Resize Operation Sequence**

```mermaid
graph TB
    Event["window.addEventListener('resize')"]
    
    Event --> Filter["Filter by selectedCategory"]
    Filter --> Resize["chart.resize(event)"]
    
    Resize --> GetWidth["width = $(id).width()"]
    GetWidth --> RecalcScale["calculateScales(width, innerHeight)"]
    
    RecalcScale --> UpdatePaths["Update all .chart-data paths<br/>.attr('d', line(datas[i]))"]
    RecalcScale --> UpdateBars["Update barcode rects<br/>x and width attributes"]
    
    UpdatePaths --> Reposition["repositionStructure()<br/>positionPoints()<br/>positionSelection()<br/>positionCaret()"]
    
    UpdateBars --> Reposition
    
    Reposition --> ResetBrush["Reset brush extent<br/>.call(brush.move, null)"]
    ResetBrush --> HideUnzoom["Hide unzoom button"]
```

**Sources:** [webviews/src/stats.js:148-154](), [webviews/src/charts/line.js:567-596]()

### Footer Button Positioning

Selection footer buttons use complex positioning logic to remain visible and accessible.

**Footer Positioning Algorithm**

```mermaid
graph TB
    Start["Calculate positions"]
    
    Start --> Widths["selectFooterWidth =<br/>selectionRightFooterWidth +<br/>selectionLeftFooterWidth"]
    
    Widths --> Compare{Footer width ><br/>selection width?}
    
    Compare -->|"Yes"| Center["Center below selection<br/>selectionCenter calculation"]
    Compare -->|"No"| Edges["Left at extent[0]<br/>Right at extent[1]"]
    
    Center --> CheckRight{rightfooterX +<br/>width > maximum?}
    Edges --> CheckRight
    
    CheckRight -->|"Yes"| AdjustRight["Shift left<br/>Show button separator"]
    CheckRight -->|"No"| CheckLeft
    
    AdjustRight --> CheckLeft{rightfooterX -<br/>width < minimum?}
    
    CheckLeft -->|"Yes"| AdjustLeft["Shift right"]
    CheckLeft -->|"No"| Apply["Apply transforms"]
    
    AdjustLeft --> Apply
```

**Sources:** [webviews/src/charts/line.js:388-452]()

---

## Chart Return API

Each chart renderer returns an API object with methods for external control.

**Chart API Interface**

```mermaid
graph TB
    Render["LineChart.render()<br/>Returns API object"]
    
    Render --> API["Chart API"]
    
    API --> UpdateCaret["updatecaret(line)<br/>Updates caret position"]
    API --> UpdateSelection["updateselection(start, end)<br/>Updates selection box"]
    API --> Resize["resize()<br/>Responds to container resize"]
    
    StatsArray["charts[] array in stats.js"]
    
    StatsArray -->|"stores"| API
    StatsArray -->|"invokes"| UpdateCaret
    StatsArray -->|"invokes"| UpdateSelection
    StatsArray -->|"invokes"| Resize
```

**Sources:** [webviews/src/charts/line.js:697-709](), [webviews/src/stats.js:72]()

---

## Configuration Persistence

Chart settings persist across sessions using VS Code's global state.

**Settings Persistence Flow**

```mermaid
sequenceDiagram
    participant User
    participant ContextMenu as "Context Menu Item"
    participant State as "state.uipersistence"
    participant VSCode as "vscode API"
    participant Extension as "Extension globalState"
    
    User->>ContextMenu: Toggle setting
    ContextMenu->>ContextMenu: toggleState()
    ContextMenu->>State: Update property
    State->>VSCode: setState(state)
    State->>VSCode: postMessage({command: 'saveUiPersistence'})
    VSCode->>Extension: Save to globalState
    Extension->>VSCode: Confirm saved
    VSCode->>ContextMenu: Update UI checkmarks
```

**Persisted Chart Settings**

| Setting Key | Default | Purpose |
|-------------|---------|---------|
| `chartFreeSelection` | `false` | Enable/disable snapping |
| `chartSnapToSection1` | `true` | Snap to # sections |
| `chartSnapToSection2` | `true` | Snap to ## sections |
| `chartSnapToSection3` | `true` | Snap to ### sections |
| `chartSnapToScene` | `true` | Snap to scene headings |

**Sources:** [webviews/src/stats.js:77-85](), [webviews/src/stats.js:18-70]()

---

## Performance Considerations

### Data Structure Optimization

**Bisect for Efficient Lookups**

The chart uses D3's bisector for O(log n) data point lookups during hover operations:

[webviews/src/charts/line.js:551-565]()
- `d3.bisector(d => d[config.xvalue]).left` creates optimized search function
- Returns nearest data point for given x position
- Used extensively during brush and hover events

### Transition Management

Smooth transitions use D3's built-in easing:

```javascript
.transition()
.ease(d3.easeCubic)
.duration(500)
```

Applied to:
- Path redrawing during zoom [webviews/src/charts/line.js:646]()
- Structure line repositioning [webviews/src/charts/line.js:617]()
- Barcode bar updates [webviews/src/charts/line.js:651]()

**Sources:** [webviews/src/charts/line.js:627-663]()

---

# Page: UI Providers

# UI Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- package.json
- src/extension.ts
- src/providers/Outline.ts

</details>



## Purpose and Scope

This document provides an overview of the UI provider system in BetterFountain, which integrates custom views into VS Code's interface. These providers display screenplay structure, characters, locations, commands, and reference information in the Activity Bar sidebar. The system consists of four tree view providers and one webview view provider that consume parsed screenplay data and present it through VS Code's native UI components.

For detailed implementation of the outline tree structure, see [Outline Provider](#7.1). For character and location tracking systems, see [Characters and Locations Providers](#7.2). For the commands list and cheatsheet webview, see [Commands and Cheatsheet Views](#7.3). For information about other webview panels (statistics, previews), see [Statistics System](#6) and [Preview Systems](#5).

**Sources:** [src/extension.ts:1-347]()

## Provider Architecture Overview

The following diagram illustrates the complete provider ecosystem and how it integrates with VS Code's extension points:

```mermaid
graph TB
    subgraph VSCode["VS Code Extension Points"]
        ActivityBar["Activity Bar<br/>fountain-view container"]
        ViewsAPI["Views API<br/>registerTreeDataProvider"]
        WebviewAPI["Webview API<br/>registerWebviewViewProvider"]
    end
    
    subgraph Providers["Provider Implementations"]
        OutlineProvider["FountainOutlineTreeDataProvider<br/>fountain-outline view"]
        CharProvider["FountainCharacterTreeDataProvider<br/>fountain-characters view"]
        LocProvider["FountainLocationTreeDataProvider<br/>fountain-locations view"]
        CmdProvider["FountainCommandTreeDataProvider<br/>fountain-commands view"]
        CheatProvider["FountainCheatSheetWebviewViewProvider<br/>fountain-cheatsheet view"]
    end
    
    subgraph DataSources["Data Sources"]
        ParsedDocs["parsedDocuments Map"]
        ActiveDoc["activeParsedDocument()"]
        Config["FountainUIPersistence"]
    end
    
    subgraph Registration["Registration Functions"]
        RegOutline["registerOutlineTreeView()"]
        RegChars["registerCharactersTreeView()"]
        RegLocs["registerLocationsTreeView()"]
        RegCmds["registerCommandTreeView()"]
        RegCheat["registerCheatsheetWebView()"]
    end
    
    ActivityBar --> ViewsAPI
    ActivityBar --> WebviewAPI
    
    ViewsAPI --> OutlineProvider
    ViewsAPI --> CharProvider
    ViewsAPI --> LocProvider
    ViewsAPI --> CmdProvider
    WebviewAPI --> CheatProvider
    
    RegOutline --> OutlineProvider
    RegChars --> CharProvider
    RegLocs --> LocProvider
    RegCmds --> CmdProvider
    RegCheat --> CheatProvider
    
    OutlineProvider --> ActiveDoc
    CharProvider --> ActiveDoc
    LocProvider --> ActiveDoc
    CmdProvider -.->|static data| CmdProvider
    
    ActiveDoc --> ParsedDocs
    OutlineProvider --> Config
    
    ParsedDocs -.->|update trigger| OutlineProvider
    ParsedDocs -.->|update trigger| CharProvider
    ParsedDocs -.->|update trigger| LocProvider
```

**Sources:** [src/extension.ts:42-150](), [package.json:60-92]()

## Provider Types

### Tree View Providers

BetterFountain implements four tree view providers that extend VS Code's `TreeDataProvider` interface:

| Provider Class | View ID | Purpose | Update Trigger |
|---|---|---|---|
| `FountainOutlineTreeDataProvider` | `fountain-outline` | Displays screenplay structure (sections, scenes, notes, synopses) | `parseDocument()` |
| `FountainCharacterTreeDataProvider` | `fountain-characters` | Lists characters with scene appearances and dialogue counts | `parseDocument()` |
| `FountainLocationTreeDataProvider` | `fountain-locations` | Lists locations from scene headers | `parseDocument()` |
| `FountainCommandTreeDataProvider` | `fountain-commands` | Static list of available Fountain commands | N/A (static) |

All tree providers implement the standard `vscode.TreeDataProvider<vscode.TreeItem>` interface with methods:
- `getTreeItem(element)`: Returns the tree item representation
- `getChildren(element?)`: Returns child items for a given element
- `getParent(element)`: Returns parent item (required for `reveal()` functionality)

**Sources:** [src/extension.ts:42-45](), [package.json:69-92]()

### Webview View Provider

The cheatsheet provider differs from tree providers by rendering HTML content:

**`FountainCheatSheetWebviewViewProvider`**: Displays Fountain syntax reference as an interactive webview embedded in the sidebar. Unlike panel webviews (statistics, previews), this webview view is constrained to the sidebar and cannot be moved to the editor area.

**Sources:** [src/extension.ts:19,127-130](), [package.json:87-91]()

## Registration and Initialization

Providers are registered during extension activation through dedicated registration functions:

```mermaid
sequenceDiagram
    participant Activate as "activate(context)"
    participant VSCode as "VS Code API"
    participant Providers as "Provider Instances"
    
    Note over Activate: Extension Activation
    
    Activate->>Providers: new FountainOutlineTreeDataProvider()
    Activate->>Providers: new FountainCharacterTreeDataProvider()
    Activate->>Providers: new FountainLocationTreeDataProvider()
    Activate->>Providers: new FountainCommandTreeDataProvider()
    
    Activate->>Activate: registerOutlineTreeView()
    Activate->>VSCode: window.registerTreeDataProvider("fountain-outline", ...)
    Activate->>VSCode: window.createTreeView("fountain-outline", {...})
    Note over Activate: TreeView stored in provider.treeView
    
    Activate->>Activate: registerCharactersTreeView()
    Activate->>VSCode: window.registerTreeDataProvider("fountain-characters", ...)
    Activate->>VSCode: window.createTreeView("fountain-characters", {showCollapseAll: true})
    
    Activate->>Activate: registerLocationsTreeView()
    Activate->>VSCode: window.registerTreeDataProvider("fountain-locations", ...)
    Activate->>VSCode: window.createTreeView("fountain-locations", {showCollapseAll: true})
    
    Activate->>Activate: registerCommandTreeView()
    Activate->>VSCode: window.registerTreeDataProvider("fountain-commands", ...)
    Activate->>VSCode: window.createTreeView("fountain-commands", ...)
    
    Activate->>Activate: registerCheatsheetWebView()
    Activate->>Providers: new FountainCheatSheetWebviewViewProvider(extensionUri)
    Activate->>VSCode: window.registerWebviewViewProvider("fountain-cheatsheet", ...)
```

**Key Implementation Details:**

The outline provider stores its `TreeView` reference for programmatic control:
```typescript
// From registerOutlineTreeView()
outlineViewProvider.treeView = vscode.window.createTreeView("fountain-outline", { 
    treeDataProvider: outlineViewProvider, 
    showCollapseAll: true 
});
```

This stored reference enables the `reveal()` command to navigate the tree programmatically [src/extension.ts:91-94]().

Characters and locations providers include `showCollapseAll: true` to provide collapse-all toolbar buttons, useful when these trees become large with many characters or locations.

**Sources:** [src/extension.ts:59-150](), [package.json:69-92]()

## Data Flow Architecture

The following diagram shows how parsed screenplay data flows from the parser to UI providers:

```mermaid
graph LR
    subgraph Parsing["Document Parsing"]
        Doc["Fountain Document"]
        Parser["afterparser.parse()"]
        ParsedMap["parsedDocuments Map<br/>uri → parseoutput"]
    end
    
    subgraph Access["Data Access Layer"]
        ActiveFn["activeParsedDocument()"]
        Properties["parseoutput.properties"]
    end
    
    subgraph Providers["UI Providers"]
        Outline["OutlineProvider<br/>reads .structure"]
        Chars["CharactersProvider<br/>reads .characters"]
        Locs["LocationsProvider<br/>reads .scenes"]
        Commands["CommandsProvider<br/>static data"]
    end
    
    subgraph Updates["Update Flow"]
        ParseDoc["parseDocument()"]
        UpdateOutline["outlineViewProvider.update()"]
        UpdateChars["charactersViewProvider.update()"]
        UpdateLocs["locationsViewProvider.update()"]
    end
    
    Doc --> Parser
    Parser --> ParsedMap
    ParsedMap --> ActiveFn
    ActiveFn --> Properties
    
    Properties -.->|structure| Outline
    Properties -.->|characters| Chars
    Properties -.->|scenes| Locs
    
    ParseDoc --> Parser
    ParseDoc --> UpdateOutline
    ParseDoc --> UpdateChars
    ParseDoc --> UpdateLocs
    
    UpdateOutline --> Outline
    UpdateChars --> Chars
    UpdateLocs --> Locs
```

**Data Access Pattern:**

Providers access parsed data through the `activeParsedDocument()` helper function [src/extension.ts:218-226](), which:
1. Gets the active Fountain editor
2. Retrieves the `parseoutput` from `parsedDocuments` Map using the document URI
3. Falls back to the last parsed URI if no active editor

The `parseoutput.properties` object contains screenplay structure information:
- `structure`: Hierarchical array of `StructToken` objects (sections, scenes, synopses, notes)
- `characters`: Map of character names to line numbers where they appear
- `scenes`: Array of scene information with headers and locations
- `titleKeys`: Array of title page keys

**Update Trigger:**

All tree providers are refreshed when `parseDocument()` executes [src/extension.ts:300-303]():
```typescript
if (document.languageId == "fountain") {
    outlineViewProvider.update();
    charactersViewProvider.update();
    locationsViewProvider.update();
}
```

The `update()` method in each provider fires the `onDidChangeTreeData` event, causing VS Code to re-query the provider's tree structure.

**Sources:** [src/extension.ts:246-314](), [src/providers/Outline.ts:33-36,52-59]()

## VS Code Integration Points

### Views Container Configuration

The extension defines a custom Activity Bar container in `package.json`:

```json
"viewsContainers": {
    "activitybar": [
        {
            "id": "fountain-view",
            "icon": "flaticon.svg",
            "title": "Fountain"
        }
    ]
}
```

This creates the Fountain icon in VS Code's Activity Bar. When clicked, it displays all five registered views in the sidebar.

**Sources:** [package.json:60-67]()

### View Definitions

Each view is declared in the `views` contribution point:

| View ID | Name | Type | Features |
|---|---|---|---|
| `fountain-outline` | Outline | tree | Visibility controls, reveal command |
| `fountain-characters` | Characters | tree | Collapse all, click to navigate |
| `fountain-locations` | Locations | tree | Collapse all, click to navigate |
| `fountain-commands` | Commands | tree | Static command list |
| `fountain-cheatsheet` | Cheat Sheet | webview | Interactive HTML reference |

**Sources:** [package.json:69-92]()

### View Menus and Commands

The outline view provides toolbar commands via the `view/title` menu:

```mermaid
graph LR
    OutlineView["fountain-outline View"]
    
    VisibleBtn["Eye Icon Button<br/>fountain.outline.visibleitems"]
    RevealBtn["Remote Icon Button<br/>fountain.outline.reveal"]
    
    OutlineView -->|navigation@1| VisibleBtn
    OutlineView -->|navigation@2| RevealBtn
    
    VisibleBtn --> VisDialog["Quick Pick Dialog<br/>Toggle Sections/Scenes/Notes/Synopses"]
    RevealBtn --> RevealLogic["Find closest node ≤ cursor line<br/>treeView.reveal()"]
```

**Command Registration:**

Both commands are registered in `activate()` [src/extension.ts:90-94]():
- `fountain.outline.visibleitems`: Opens a quick pick menu to toggle visibility of outline elements
- `fountain.outline.reveal`: Navigates the outline tree to the closest element at or before the cursor position

**Sources:** [package.json:94-112](), [src/extension.ts:90-94]()

## Common Patterns Across Providers

### Event-Driven Updates

All tree providers implement the change notification pattern:

```typescript
public readonly onDidChangeTreeDataEmitter: vscode.EventEmitter<vscode.TreeItem | null> = 
    new vscode.EventEmitter<vscode.TreeItem | null>();
public readonly onDidChangeTreeData: vscode.Event<vscode.TreeItem | null> = 
    this.onDidChangeTreeDataEmitter.event;

update(): void {
    // Rebuild tree structure from parsed data
    this.onDidChangeTreeDataEmitter.fire(void 0);
}
```

Firing `void 0` (undefined) signals VS Code to refresh the entire tree. Firing a specific element would refresh only that subtree.

**Sources:** [src/providers/Outline.ts:7-36]()

### Navigation Commands

Tree items include commands to navigate to their source location:

```typescript
this.command = {
    command: 'fountain.jumpto',
    title: '',
    arguments: [this.lineNumber]
};
```

When a user clicks a tree item, the `fountain.jumpto` command executes, moving the cursor to the corresponding line in the editor [src/providers/Outline.ts:131-136]().

**Sources:** [src/providers/Outline.ts:120-138]()

### Icon Differentiation

Providers use SVG icons to visually distinguish item types:

| Item Type | Icon Path | Visual Indicator |
|---|---|---|
| Section (depth 1-5) | `assets/section{depth}.svg` | Color-coded by depth |
| Scene | `assets/scene.svg` | Standard scene marker |
| Note | `assets/note_{light\|dark}_offset.svg` | Theme-aware note icon |
| Synopsis | `assets/synopse_offset.svg` | Synopsis marker |

**Sources:** [src/providers/Outline.ts:159,170,181-184,194]()

## Configuration and UI Persistence

### Visibility Controls

The outline provider respects four UI persistence flags stored in VS Code's global state:

```typescript
export interface FountainUIPersistence {
    outline_visibleSections: boolean;
    outline_visibleScenes: boolean;
    outline_visibleNotes: boolean;
    outline_visibleSynopses: boolean;
}
```

These settings determine which elements appear in the outline tree. When an element type is hidden but has children, its children are "passed through" to the parent level, maintaining tree connectivity [src/providers/Outline.ts:73,78-79]().

**Implementation Example:**

```typescript
let passthrough = (token.section && !config.uiPersistence.outline_visibleSections) || 
                  (!token.section && !config.uiPersistence.outline_visibleScenes);

if (passthrough)
    parent.children.push(...token.children.map(tok => makeTreeItem(tok, parent)));
else
    item.children.push(...token.children.map(tok => makeTreeItem(tok, item)));
```

This logic ensures that if sections are hidden, their scenes appear at the parent level; if scenes are hidden, their notes/synopses appear at the section level.

**Sources:** [src/providers/Outline.ts:66-117](), [src/configloader.ts]()

### Persistence Management

UI persistence state is initialized during activation:

```typescript
initFountainUIPersistence(context); // creates the UI persistence save file
```

The `fountain.outline.visibleitems` command allows users to toggle these settings interactively, which updates the global state and triggers a tree refresh.

**Sources:** [src/extension.ts:89-90]()

## Provider Lifecycle Summary

The complete lifecycle of UI providers follows this sequence:

```mermaid
graph TD
    Activate["Extension activate()"]
    Instantiate["Instantiate all providers"]
    Register["Register with VS Code APIs"]
    InitialParse["Initial document parse"]
    
    Activate --> Instantiate
    Instantiate --> Register
    Register --> InitialParse
    
    InitialParse --> UpdateProviders["Update all providers"]
    
    subgraph Runtime["Runtime Operation"]
        TextChange["Document text change"]
        ActiveChange["Active editor change"]
        SaveDoc["Document save"]
        
        TextChange --> ParseDoc["parseDocument()"]
        ActiveChange --> ParseDoc
        SaveDoc -.->|if configured| ParseDoc
        
        ParseDoc --> UpdateAll["Update all providers"]
        UpdateAll --> TreeRefresh["VS Code refreshes trees"]
    end
    
    UpdateProviders --> Runtime
```

**Key Lifecycle Events:**

1. **Activation** [src/extension.ts:55-150](): Providers instantiated and registered
2. **Initial Parse** [src/extension.ts:120-121](): If a Fountain document is active, parse it immediately
3. **Document Changes** [src/extension.ts:197-203](): Text changes trigger re-parsing
4. **Editor Changes** [src/extension.ts:316-326](): Switching to a Fountain editor triggers re-parsing
5. **Document Save** [src/extension.ts:328-343](): Save events trigger conditional updates (statistics, PDF preview)
6. **Document Close** [src/extension.ts:345-347](): Parsed data cleaned up from `parsedDocuments` Map

**Sources:** [src/extension.ts:55-347]()

---

# Page: Outline Provider

# Outline Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/extension.ts
- src/providers/Outline.ts

</details>



## Purpose and Scope

The Outline Provider is a VS Code tree view provider that displays the hierarchical structure of Fountain screenplay documents. It shows sections, scenes, notes, and synopses in a navigable tree view accessible from VS Code's activity bar. Users can click tree items to jump to corresponding locations in the document and control visibility of different element types through UI persistence settings.

For information about other UI providers (characters, locations, commands), see [Characters and Locations Providers](#7.2) and [Commands and Cheatsheet Views](#7.3). For details on how the underlying document structure is parsed, see [Parser Implementation](#3.1) and [Token Types and Structure](#3.2).

---

## Registration and Integration

The outline provider is registered during extension activation as an instance of `FountainOutlineTreeDataProvider` and integrated with two VS Code extension points: a custom tree view in the activity bar and the native document outline view.

**Diagram: Outline Provider Registration and Integration**

```mermaid
graph TB
    Activate["extension.ts activate()"]
    
    OutlineInstance["outlineViewProvider<br/>FountainOutlineTreeDataProvider<br/>instance"]
    
    RegisterFunc["registerOutlineTreeView()"]
    
    TreeDataProvider["registerTreeDataProvider()<br/>'fountain-outline'"]
    
    TreeView["createTreeView()<br/>'fountain-outline'"]
    
    NativeOutline["Native Outline View<br/>via FountainSymbolProvider"]
    
    Commands["Commands<br/>fountain.outline.visibleitems<br/>fountain.outline.reveal"]
    
    ParseDoc["parseDocument()"]
    
    Update["outlineViewProvider.update()"]
    
    Activate --> OutlineInstance
    Activate --> RegisterFunc
    Activate --> Commands
    
    RegisterFunc --> TreeDataProvider
    RegisterFunc --> TreeView
    
    TreeView --> OutlineInstance
    OutlineInstance -.->|"stores reference"| TreeView
    
    Activate --> ParseDoc
    ParseDoc --> Update
    Update --> OutlineInstance
    
    Activate --> NativeOutline
```

**Sources:** [src/extension.ts:42](), [src/extension.ts:55-150](), [src/providers/Outline.ts:7-50]()

The provider is instantiated as a module-level variable `outlineViewProvider` at [src/extension.ts:42](). During activation, the `registerOutlineTreeView()` function at [src/extension.ts:147-150]() performs registration:

| Registration Step | API Call | Purpose |
|------------------|----------|---------|
| Tree Data Provider | `vscode.window.registerTreeDataProvider("fountain-outline", ...)` | Binds provider to view ID |
| Tree View Creation | `vscode.window.createTreeView("fountain-outline", ...)` | Creates view with collapse controls |
| Reference Storage | `outlineViewProvider.treeView = ...` | Stores tree view for reveal operations |

Two commands are registered for outline interaction:
- `fountain.outline.visibleitems` - Opens visibility filter controls
- `fountain.outline.reveal` - Navigates tree to cursor position

**Sources:** [src/extension.ts:90-94](), [src/extension.ts:147-150]()

---

## Tree Building Process

The outline tree is built by transforming the parsed document's structure tokens into a hierarchy of tree items. The process filters and arranges elements based on UI persistence settings.

**Diagram: Tree Building Data Flow**

```mermaid
graph LR
    ParsedDoc["activeParsedDocument()<br/>parseoutput"]
    
    Structure["properties.structure<br/>StructToken[]"]
    
    BuildTree["buildTree()"]
    
    Root["OutlineTreeItem<br/>root node"]
    
    MakeItem["makeTreeItem()<br/>recursive builder"]
    
    TypeCheck{"Token Type?"}
    
    Section["SectionTreeItem"]
    Note["NoteTreeItem"]
    Scene["SceneTreeItem"]
    
    Visibility{"Visibility<br/>Settings?"}
    
    Children["Recursively<br/>process children"]
    
    Filter["Filter/Passthrough<br/>Logic"]
    
    ParsedDoc --> Structure
    Structure --> BuildTree
    BuildTree --> Root
    Root --> MakeItem
    MakeItem --> TypeCheck
    
    TypeCheck -->|"token.section"| Section
    TypeCheck -->|"token.isnote"| Note
    TypeCheck -->|"else"| Scene
    
    Section --> Visibility
    Note --> Visibility
    Scene --> Visibility
    
    Visibility -->|"visible"| Children
    Visibility -->|"hidden"| Filter
    
    Children --> MakeItem
    Filter --> Root
```

**Sources:** [src/providers/Outline.ts:52-118]()

### Build Tree Algorithm

The `buildTree()` function at [src/providers/Outline.ts:52-59]() initiates tree construction:

1. Retrieves `structure` array from `activeParsedDocument().properties.structure`
2. Creates a root `OutlineTreeItem` with empty label
3. Maps each structure token through `makeTreeItem()`
4. Sorts children by line number
5. Returns root node

The `makeTreeItem()` function at [src/providers/Outline.ts:61-118]() recursively processes tokens:

**Sources:** [src/providers/Outline.ts:52-59](), [src/providers/Outline.ts:61-118]()

---

## Tree Item Types

The outline tree consists of four concrete tree item types, all extending the base `OutlineTreeItem` class.

**Diagram: Tree Item Class Hierarchy**

```mermaid
classDiagram
    class OutlineTreeItem {
        +children: OutlineTreeItem[]
        +lineNumber: number
        +path: string
        +parent: OutlineTreeItem
        +filter(predicate) OutlineTreeItem[]
    }
    
    class SectionTreeItem {
        +iconPath: string
        +tooltip: string
    }
    
    class SceneTreeItem {
        +iconPath: string
        +tooltip: string
    }
    
    class NoteTreeItem {
        +iconPath: object
        +description: string
        +tooltip: string
    }
    
    class SynopsisTreeItem {
        +iconPath: string
        +description: string
        +tooltip: string
    }
    
    TreeItem <|-- OutlineTreeItem
    OutlineTreeItem <|-- SectionTreeItem
    OutlineTreeItem <|-- SceneTreeItem
    OutlineTreeItem <|-- NoteTreeItem
    OutlineTreeItem <|-- SynopsisTreeItem
```

**Sources:** [src/providers/Outline.ts:120-198]()

### OutlineTreeItem

Base class at [src/providers/Outline.ts:120-152]() with core functionality:

| Property | Type | Purpose |
|----------|------|---------|
| `children` | `OutlineTreeItem[]` | Child nodes in tree hierarchy |
| `lineNumber` | `number` | Source document line number |
| `path` | `string` | Token ID from parser (e.g., "section/1/23") |
| `parent` | `OutlineTreeItem` | Parent node reference |
| `command` | `vscode.Command` | Jump command with line number argument |

The constructor extracts `lineNumber` from the path using regex `(\d+)$` and configures a `fountain.jumpto` command for navigation.

The `filter()` method at [src/providers/Outline.ts:141-151]() implements tree traversal with predicate filtering, used by the reveal functionality.

**Sources:** [src/providers/Outline.ts:120-152]()

### SectionTreeItem

Represents section headings (lines starting with `#` symbols). Constructor at [src/providers/Outline.ts:154-164]():

- **Icon:** Depth-based icon from `section0.svg` through `section5.svg` (maximum depth 5)
- **Depth Calculation:** Counts `/` characters in token ID
- **Tooltip:** Concatenated synopses if present

**Sources:** [src/providers/Outline.ts:154-164]()

### SceneTreeItem

Represents scene headings (slug lines). Constructor at [src/providers/Outline.ts:166-175]():

- **Icon:** `scene.svg` for all scenes
- **Tooltip:** Concatenated synopses if present

**Sources:** [src/providers/Outline.ts:166-175]()

### NoteTreeItem

Represents inline notes (`[[ note text ]]`). Constructor at [src/providers/Outline.ts:177-188]():

- **Icon:** Theme-aware icons (`note_light_offset.svg` / `note_dark_offset.svg`)
- **Label:** Empty string (label appears in description field)
- **Description:** Note text content
- **Tooltip:** Same as description

**Sources:** [src/providers/Outline.ts:177-188]()

### SynopsisTreeItem

Represents synopsis lines (`= synopsis text`). Constructor at [src/providers/Outline.ts:190-198]():

- **Icon:** `synopse_offset.svg`
- **Label:** Empty string
- **Description:** Synopsis text content
- **Tooltip:** Same as description

**Sources:** [src/providers/Outline.ts:190-198]()

---

## Visibility Controls

The outline tree respects four UI persistence flags that control which elements appear. This implements a filtering mechanism that can both hide items and flatten the hierarchy.

**Diagram: Visibility Control Flow**

```mermaid
graph TD
    Token["StructToken"]
    
    IsNote{"token.isnote?"}
    
    NotesVisible{"outline_visibleNotes?"}
    
    CreateNote["Create NoteTreeItem"]
    SkipNote["Return undefined"]
    
    IsSection{"token.section?"}
    
    SectionsVisible{"outline_visibleSections?"}
    
    ScenesVisible{"outline_visibleScenes?"}
    
    CreateSection["Create SectionTreeItem"]
    CreateScene["Create SceneTreeItem"]
    
    Passthrough["Set passthrough flag"]
    
    ProcessChildren{"Has children?"}
    
    AddToParent["Add children to parent<br/>flatten hierarchy"]
    
    AddToItem["Add children to item<br/>maintain hierarchy"]
    
    Token --> IsNote
    
    IsNote -->|"yes"| NotesVisible
    IsNote -->|"no"| IsSection
    
    NotesVisible -->|"false"| SkipNote
    NotesVisible -->|"true"| CreateNote
    
    IsSection -->|"yes"| SectionsVisible
    IsSection -->|"no"| ScenesVisible
    
    SectionsVisible -->|"false"| Passthrough
    SectionsVisible -->|"true"| CreateSection
    
    ScenesVisible -->|"false"| Passthrough
    ScenesVisible -->|"true"| CreateScene
    
    CreateSection --> ProcessChildren
    CreateScene --> ProcessChildren
    Passthrough --> ProcessChildren
    
    ProcessChildren -->|"passthrough=true"| AddToParent
    ProcessChildren -->|"passthrough=false"| AddToItem
```

**Sources:** [src/providers/Outline.ts:61-118]()

### Visibility Flags

Four boolean flags in `config.uiPersistence` control visibility:

| Flag | Controls | Default Behavior |
|------|----------|------------------|
| `outline_visibleSections` | Section headings display | When false, sections are flattened |
| `outline_visibleScenes` | Scene headings display | When false, scenes are flattened |
| `outline_visibleNotes` | Note items display | When false, notes are skipped entirely |
| `outline_visibleSynopses` | Synopsis items display | When false, synopses are skipped |

**Sources:** [src/providers/Outline.ts:66](), [src/providers/Outline.ts:73](), [src/providers/Outline.ts:87](), [src/providers/Outline.ts:95]()

### Passthrough Mechanism

The passthrough logic at [src/providers/Outline.ts:73]() determines whether an item should flatten its children:

```
passthrough = (token.section && !outline_visibleSections) || 
              (!token.section && !outline_visibleScenes)
```

When `passthrough` is true:
- Children are added to the **parent** node instead of the current item
- The current item returns `undefined` and is not added to the tree
- This flattens the hierarchy, promoting grandchildren to children

**Sources:** [src/providers/Outline.ts:73-82](), [src/providers/Outline.ts:110-117]()

### Note and Synopsis Placement

Notes and synopses have conditional placement logic at [src/providers/Outline.ts:86-104]():

For **sections** (if visible):
- Notes and synopses attach as children of the section item

For **scenes** (if hidden due to passthrough):
- Notes and synopses attach to the parent instead
- This prevents orphaned notes when scenes are filtered out

**Sources:** [src/providers/Outline.ts:86-104]()

---

## Navigation and Reveal

The outline provider implements the `reveal()` method for navigating from the cursor position to the corresponding tree node.

**Diagram: Reveal Navigation Process**

```mermaid
sequenceDiagram
    participant User
    participant Command as "fountain.outline.reveal<br/>Command"
    participant Provider as "FountainOutlineTreeDataProvider"
    participant TreeView as "treeView<br/>TreeView instance"
    participant Editor
    
    User->>Command: Invoke reveal command
    Command->>Provider: reveal()
    Provider->>Editor: Get active cursor line
    Editor-->>Provider: currentCursorLine
    
    Provider->>Provider: treeRoot.filter()<br/>nodes <= currentCursorLine
    Provider->>Provider: Sort by line number descending
    Provider->>Provider: Select first (closest) node
    
    Provider->>TreeView: reveal(closestNode, options)
    Note over TreeView: select: true<br/>focus: false<br/>expand: 3
    TreeView->>TreeView: Expand parent chain
    TreeView->>TreeView: Scroll to node
    TreeView->>TreeView: Select node
```

**Sources:** [src/providers/Outline.ts:38-49](), [src/extension.ts:91-94]()

### Reveal Algorithm

The `reveal()` method at [src/providers/Outline.ts:38-49]():

1. **Get Cursor Position:** Retrieves current line from `getEditor().selection.active.line`
2. **Filter Nodes:** Uses `treeRoot.filter()` to find all nodes with `lineNumber <= currentCursorLine`
3. **Sort Descending:** Sorts by line number descending to find the closest match
4. **Select First:** Takes the first node (highest line number ≤ cursor)
5. **Reveal:** Calls `treeView.reveal(node, options)` with:
   - `select: true` - Highlights the node
   - `focus: false` - Doesn't steal focus from editor
   - `expand: 3` - Expands three levels of parent hierarchy

### Parent Tracking

The `getParent()` method at [src/providers/Outline.ts:28-31]() returns `element.parent`, which is required by VS Code for the `reveal()` API to traverse the parent chain and expand collapsed nodes.

**Sources:** [src/providers/Outline.ts:28-31](), [src/providers/Outline.ts:38-49]()

---

## Update Mechanism

The outline provider updates whenever the document is parsed, triggered by text changes, active editor changes, or explicit save operations.

**Diagram: Update Event Flow**

```mermaid
graph TB
    TextChange["onDidChangeTextDocument"]
    EditorChange["onDidChangeActiveTextEditor"]
    SaveDoc["onDidSaveTextDocument"]
    
    ParseDoc["parseDocument()"]
    
    UpdateCall["outlineViewProvider.update()"]
    
    BuildTree["buildTree()"]
    
    FireEvent["onDidChangeTreeDataEmitter.fire()"]
    
    VSCode["VS Code UI"]
    
    GetChildren["getChildren() calls"]
    
    Refresh["Tree view refreshes"]
    
    TextChange --> ParseDoc
    EditorChange --> ParseDoc
    SaveDoc -.->|"if refresh_stats_on_save"| ParseDoc
    
    ParseDoc --> UpdateCall
    
    UpdateCall --> BuildTree
    BuildTree --> FireEvent
    
    FireEvent --> VSCode
    VSCode --> GetChildren
    GetChildren --> Refresh
```

**Sources:** [src/extension.ts:197-203](), [src/extension.ts:246-314](), [src/extension.ts:316-326](), [src/extension.ts:328-343](), [src/providers/Outline.ts:33-36]()

### Update Method

The `update()` method at [src/providers/Outline.ts:33-36]():

1. Calls `buildTree()` to reconstruct the entire tree from current parsed data
2. Stores result in `this.treeRoot`
3. Fires `onDidChangeTreeDataEmitter` with `undefined` argument (signals full refresh)

This triggers VS Code to call `getChildren()` for all visible nodes, rebuilding the UI.

**Sources:** [src/providers/Outline.ts:33-36]()

### Trigger Points

The outline updates at three points in [src/extension.ts]():

| Event | Location | Condition | Behavior |
|-------|----------|-----------|----------|
| Text changed | Line 197-203 | `languageId == "fountain"` | Parse and update immediately |
| Editor switched | Line 316-326 | `languageId == "fountain"` | Parse and update for new document |
| Document saved | Line 299-302 | Always for fountain docs | Update triggered by parse |

**Sources:** [src/extension.ts:197-203](), [src/extension.ts:246-314](), [src/extension.ts:316-326](), [src/extension.ts:299-303]()

### Tree Data Provider Interface

The provider implements the required VS Code interface methods:

| Method | Purpose | Implementation |
|--------|---------|---------------|
| `getTreeItem()` | Returns the tree item | Passes through element unchanged |
| `getChildren()` | Returns child array | Returns `element.children` or root children |
| `getParent()` | Returns parent node | Returns `element.parent` |
| `onDidChangeTreeData` | Change notification event | Exposed via `onDidChangeTreeDataEmitter` |

**Sources:** [src/providers/Outline.ts:7-31]()

---

## Integration with Parsed Document State

The outline provider depends entirely on the `activeParsedDocument()` function for its data source, accessing the structure tokens produced by the parser.

**Diagram: Data Source Integration**

```mermaid
graph LR
    ParsedDocs["parsedDocuments<br/>Map<string, parseoutput>"]
    
    ActiveFunc["activeParsedDocument()"]
    
    Properties["properties.structure<br/>StructToken[]"]
    
    BuildTree["buildTree()"]
    
    TreeItems["OutlineTreeItem hierarchy"]
    
    VSCodeUI["VS Code Tree View UI"]
    
    ParsedDocs --> ActiveFunc
    ActiveFunc --> Properties
    Properties --> BuildTree
    BuildTree --> TreeItems
    TreeItems --> VSCodeUI
```

**Sources:** [src/extension.ts:218-226](), [src/providers/Outline.ts:52-59]()

The data flow:
1. `parsedDocuments` map stores `parseoutput` objects keyed by document URI
2. `activeParsedDocument()` retrieves the output for the active editor's document
3. `.properties.structure` contains the hierarchical `StructToken[]` array
4. `buildTree()` transforms tokens into `OutlineTreeItem` hierarchy
5. VS Code renders the tree view from the hierarchy

This dependency means the outline always reflects the most recently parsed state of the document, with no independent caching or state management required.

**Sources:** [src/extension.ts:215-226](), [src/providers/Outline.ts:4](), [src/providers/Outline.ts:52-59]()

---

# Page: Characters and Locations Providers

# Characters and Locations Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/afterwriting-parser.ts
- src/extension.ts

</details>



## Purpose and Scope

This document details the **Characters** and **Locations** tree view providers, which display screenplay characters and locations in VS Code's sidebar. These providers extract and organize character appearances and location information from parsed Fountain documents, presenting them in hierarchical tree views with navigation capabilities.

For information about the Outline provider, see [Outline Provider](#7.1). For details on the parsing system that generates the underlying data, see [Fountain Document Processing](#3).

## Provider Architecture and Integration

The Characters and Locations providers are implemented as VS Code `TreeDataProvider` instances that populate custom tree views in the extension's activity bar panel. Both providers follow the same architectural pattern, consuming data from the centralized `parsedDocuments` map.

```mermaid
graph TB
    subgraph "VS Code Extension API"
        ActivityBar["Activity Bar<br/>fountain-characters<br/>fountain-locations"]
        TreeView["TreeView API"]
    end
    
    subgraph "Provider Instances"
        CharProvider["FountainCharacterTreeDataProvider<br/>charactersViewProvider"]
        LocProvider["FountainLocationTreeDataProvider<br/>locationsViewProvider"]
    end
    
    subgraph "Data Source"
        ParsedDocs["parsedDocuments Map<br/>uri → parseoutput"]
        Properties["parseoutput.properties"]
        Characters["characters: Map<string, number[]>"]
        Locations["locations: Map<string, Location[]>"]
    end
    
    subgraph "Document Processing"
        ParseDoc["parseDocument()"]
        Parser["afterwriting-parser.parse()"]
    end
    
    ActivityBar --> TreeView
    TreeView --> CharProvider
    TreeView --> LocProvider
    
    CharProvider --> ParsedDocs
    LocProvider --> ParsedDocs
    
    ParsedDocs --> Properties
    Properties --> Characters
    Properties --> Locations
    
    ParseDoc --> Parser
    Parser --> ParsedDocs
    ParseDoc -.->|"update() calls"| CharProvider
    ParseDoc -.->|"update() calls"| LocProvider
```

**Sources:** [src/extension.ts:1-151](), [src/afterwriting-parser.ts:183-195]()

## Provider Registration and Lifecycle

Both providers are instantiated as module-level constants in the extension entry point and registered during activation. The tree views are configured with `showCollapseAll: true` to provide collapse/expand controls for large character or location lists.

### Registration Flow

```mermaid
sequenceDiagram
    participant Activate as "activate()"
    participant VSCode as "vscode.window"
    participant CharProvider as "charactersViewProvider"
    participant LocProvider as "locationsViewProvider"
    
    Note over Activate: Extension Activation
    Activate->>CharProvider: new FountainCharacterTreeDataProvider()
    Activate->>LocProvider: new FountainLocationTreeDataProvider()
    
    Activate->>VSCode: registerTreeDataProvider("fountain-characters", ...)
    Activate->>VSCode: createTreeView("fountain-characters", {...})
    Note over VSCode: showCollapseAll: true
    
    Activate->>VSCode: registerTreeDataProvider("fountain-locations", ...)
    Activate->>VSCode: createTreeView("fountain-locations", {...})
    Note over VSCode: showCollapseAll: true
```

**Provider Instantiation:**

| Provider Instance | Class | Tree View ID | Configuration |
|------------------|-------|--------------|---------------|
| `charactersViewProvider` | `FountainCharacterTreeDataProvider` | `fountain-characters` | `showCollapseAll: true` |
| `locationsViewProvider` | `FountainLocationTreeDataProvider` | `fountain-locations` | `showCollapseAll: true` |

**Sources:** [src/extension.ts:43-44](), [src/extension.ts:137-145]()

## Character Provider

The Character provider displays all speaking characters found in the screenplay, tracking which scenes each character appears in. Characters are identified during parsing whenever a dialogue block is encountered.

### Character Data Structure

Characters are stored as a `Map<string, number[]>` where:
- **Key**: Character name (trimmed, with extensions removed)
- **Value**: Array of scene numbers where the character has dialogue

```mermaid
graph LR
    subgraph "Character Tracking"
        CharMap["characters Map"]
        Entry1["'SARAH' → [1, 3, 7, 12]"]
        Entry2["'JOHN' → [1, 2, 5, 8, 12]"]
        Entry3["'STRANGER' → [7]"]
    end
    
    CharMap --> Entry1
    CharMap --> Entry2
    CharMap --> Entry3
    
    subgraph "Scene Context"
        Scene1["Scene 1"]
        Scene3["Scene 3"]
        Scene7["Scene 7"]
    end
    
    Entry1 -.->|appears in| Scene1
    Entry1 -.->|appears in| Scene3
    Entry1 -.->|appears in| Scene7
```

**Sources:** [src/afterwriting-parser.ts:192]()

### Character Parsing Logic

Characters are identified and tracked when the parser encounters a CHARACTER token. The character name is normalized by removing force symbols (`@`) and extensions (e.g., `(V.O.)`), then added to the characters map with the current scene number.

**Character Recognition Pattern:**
- Line matches `regex.character` pattern [src/afterwriting-parser.ts:48]()
- Must be followed by dialogue or parenthetical
- Character name is uppercase or forced with `@` prefix
- Extensions like `(V.O.)`, `(O.S.)`, `(CONT'D)` are preserved in token but removed for tracking

**Tracking Implementation:**

The parser maintains a running `scene_number` counter and updates the character map whenever a character speaks:

1. Extract character name from token text [src/afterwriting-parser.ts:620]()
2. Trim extensions with `trimCharacterExtension()` [src/afterwriting-parser.ts:620]()
3. Check if character exists in map [src/afterwriting-parser.ts:622]()
4. Add current scene number if not already present [src/afterwriting-parser.ts:624-625]()
5. Update map with modified array [src/afterwriting-parser.ts:627]()

**Sources:** [src/afterwriting-parser.ts:568-633]()

## Location Provider

The Location provider displays all locations (scene settings) found in the screenplay, organizing them by name with detailed metadata about each appearance including interior/exterior designation and time of day.

### Location Data Structure

Locations are stored as a `Map<string, Location[]>` where:
- **Key**: Slugified location name (lowercase, spaces to dashes)
- **Value**: Array of `Location` objects representing each appearance

The `Location` class contains:

| Property | Type | Description |
|----------|------|-------------|
| `scene_number` | `number` | Scene number where location appears |
| `name` | `string` | Original location name from scene heading |
| `interior` | `boolean` | True if INT/I/I/E location |
| `exterior` | `boolean` | True if EXT/E location |
| `time_of_day` | `string` | Time designation (e.g., "DAY", "NIGHT") |
| `line` | `number` | Source line number |

**Sources:** [src/afterwriting-parser.ts:164-171](), [src/afterwriting-parser.ts:193]()

### Location Parsing Logic

Locations are extracted from scene headings using the `parseLocationInformation()` utility function, which analyzes the scene heading structure to determine interior/exterior status, location name, and time of day.

```mermaid
graph TB
    subgraph "Scene Heading Parsing"
        Heading["Scene Heading Token"]
        Match["regex.scene_heading match"]
        Parse["parseLocationInformation()"]
        Location["Location Object"]
    end
    
    subgraph "Location Components"
        IntExt["INT/EXT/EST/I/E"]
        Name["Location Name"]
        Time["Time of Day"]
    end
    
    subgraph "Storage"
        Slug["slugify(name)"]
        Map["locations Map"]
        Array["Location[] array"]
    end
    
    Heading --> Match
    Match --> Parse
    Parse --> Location
    
    Parse -.->|extract| IntExt
    Parse -.->|extract| Name
    Parse -.->|extract| Time
    
    Location --> Slug
    Slug --> Map
    Map --> Array
    Array -.->|push| Location
```

**Location Recognition Pattern:**

Scene headings match the pattern: `INT/EXT[/I/E] LOCATION NAME [- TIME OF DAY] [#SCENE#]`

Examples:
- `INT. COFFEE SHOP - DAY`
- `EXT. PARKING LOT - NIGHT`
- `INT./EXT. CAR - CONTINUOUS`
- `I/E. APARTMENT - MORNING`

**Tracking Implementation:**

When a scene heading is parsed, the location information is extracted and stored:

1. Match scene heading with `regex.scene_heading` [src/afterwriting-parser.ts:461]()
2. Parse location components with `parseLocationInformation()` [src/afterwriting-parser.ts:505]()
3. Generate slug from location name with `slugify()` [src/afterwriting-parser.ts:507]()
4. Check if location slug exists in map [src/afterwriting-parser.ts:508]()
5. If exists, check for duplicate scene number and append if unique [src/afterwriting-parser.ts:510-512]()
6. If new location, create new array with single Location object [src/afterwriting-parser.ts:520]()

**Sources:** [src/afterwriting-parser.ts:461-523]()

## Data Flow and Update Mechanism

Both providers are updated whenever a Fountain document is parsed or reparsed. The update mechanism ensures that the tree views reflect the current state of the active document.

```mermaid
sequenceDiagram
    participant Editor as "Text Editor"
    participant Event as "onDidChangeTextDocument"
    participant Parse as "parseDocument()"
    participant Parser as "afterwriting-parser"
    participant Map as "parsedDocuments Map"
    participant CharProv as "charactersViewProvider"
    participant LocProv as "locationsViewProvider"
    participant TreeView as "VS Code Tree View"
    
    Editor->>Event: Text changed
    Event->>Parse: change.document
    Parse->>Parser: parse(document.getText(), config)
    
    Parser->>Parser: Track characters in dialogue blocks
    Parser->>Parser: Track locations in scene headings
    
    Parser-->>Map: Store parseoutput
    Note over Map: properties.characters<br/>properties.locations
    
    Parse->>CharProv: update()
    Parse->>LocProv: update()
    
    CharProv->>TreeView: Fire onDidChangeTreeData event
    LocProv->>TreeView: Fire onDidChangeTreeData event
    
    TreeView->>CharProv: Request tree data
    TreeView->>LocProv: Request tree data
    
    CharProv->>Map: Read characters from parsedDocuments
    LocProv->>Map: Read locations from parsedDocuments
    
    TreeView->>TreeView: Render updated trees
```

**Update Trigger Points:**

The providers are refreshed in the following scenarios:

1. **Document text changes**: `onDidChangeTextDocument` event triggers parse [src/extension.ts:197-203]()
2. **Active editor changes**: `onDidChangeActiveTextEditor` event triggers parse [src/extension.ts:316-326]()
3. **After parsing completes**: Direct `update()` calls [src/extension.ts:301-302]()

**Update Implementation:**

```
if (document.languageId == "fountain") {
    outlineViewProvider.update();
    charactersViewProvider.update();
    locationsViewProvider.update();
}
```

The `update()` method on each provider fires the `onDidChangeTreeData` event, which signals VS Code to request fresh tree data through the provider's `getChildren()` and `getTreeItem()` methods.

**Sources:** [src/extension.ts:197-326]()

## Data Access Pattern

Both providers access character and location data through the `activeParsedDocument()` function, which returns the parse output for the currently active Fountain document.

```mermaid
graph TB
    subgraph "Provider Data Access"
        CharProv["charactersViewProvider"]
        LocProv["locationsViewProvider"]
        GetData["getChildren() / getTreeItem()"]
    end
    
    subgraph "Document Resolution"
        Active["activeParsedDocument()"]
        GetEditor["getEditor()"]
        GetDoc["getActiveFountainDocument()"]
        Map["parsedDocuments Map"]
    end
    
    subgraph "Parse Output"
        ParseOut["parseoutput"]
        Props["properties: screenplayProperties"]
        CharMap["characters: Map<string, number[]>"]
        LocMap["locations: Map<string, Location[]>"]
    end
    
    CharProv --> GetData
    LocProv --> GetData
    GetData --> Active
    
    Active --> GetEditor
    Active --> GetDoc
    Active --> Map
    
    Map --> ParseOut
    ParseOut --> Props
    Props --> CharMap
    Props --> LocMap
    
    CharProv -.->|reads| CharMap
    LocProv -.->|reads| LocMap
```

**Document Resolution:**

The `activeParsedDocument()` function implements fallback logic:
1. Get active text editor for active Fountain document
2. If editor exists, return parsed output for that document URI
3. If no active editor, return last parsed document (`lastParsedUri`)

This ensures providers can display data even when the document isn't currently focused.

**Sources:** [src/extension.ts:218-226](), [src/afterwriting-parser.ts:183-195]()

## Character and Location Tracking During Parse

The parser maintains state throughout the parsing process to correctly associate characters and locations with scene numbers.

### Character Tracking State

| Variable | Type | Purpose |
|----------|------|---------|
| `scene_number` | `number` | Current scene counter, incremented at each scene heading |
| `previousCharacter` | `string` | Most recent character name for dialogue attribution |
| `state` | `string` | Parser state ("normal", "dialogue", "dual_dialogue") |

When a CHARACTER token is encountered:
1. State transitions to "dialogue" or "dual_dialogue" [src/afterwriting-parser.ts:573-580]()
2. Character name is extracted and normalized [src/afterwriting-parser.ts:620]()
3. Current `scene_number` is added to character's scene array [src/afterwriting-parser.ts:622-627]()
4. `previousCharacter` is updated for subsequent dialogue blocks [src/afterwriting-parser.ts:621]()

### Location Tracking State

| Variable | Type | Purpose |
|----------|------|---------|
| `scene_number` | `number` | Current scene counter |
| `current_depth` | `number` | Section nesting depth for structure |

When a SCENE_HEADING token is encountered:
1. Scene heading text is parsed with `regex.scene_heading` [src/afterwriting-parser.ts:461]()
2. `parseLocationInformation()` extracts components [src/afterwriting-parser.ts:505]()
3. Location is added to map with current `scene_number` [src/afterwriting-parser.ts:508-521]()
4. `scene_number` is incremented for next scene [src/afterwriting-parser.ts:523]()

**Sources:** [src/afterwriting-parser.ts:207-676]()

## Integration with Document State Management

The Characters and Locations providers rely on the centralized document state management system, where all parsed documents are cached in the `parsedDocuments` map with URI keys.

**State Management Pattern:**

```mermaid
graph LR
    subgraph "Document Events"
        TextChange["onDidChangeTextDocument"]
        EditorChange["onDidChangeActiveTextEditor"]
        DocClose["onDidCloseTextDocument"]
    end
    
    subgraph "Parse Pipeline"
        Parse["parseDocument()"]
        ParserFn["afterwriting-parser.parse()"]
        Store["parsedDocuments.set()"]
    end
    
    subgraph "Cleanup"
        Delete["parsedDocuments.delete()"]
    end
    
    subgraph "Providers"
        CharProv["charactersViewProvider.update()"]
        LocProv["locationsViewProvider.update()"]
    end
    
    TextChange --> Parse
    EditorChange --> Parse
    Parse --> ParserFn
    ParserFn --> Store
    Store --> CharProv
    Store --> LocProv
    
    DocClose --> Delete
```

**Lifecycle:**
- **Create**: Document is parsed and stored in map [src/extension.ts:269]()
- **Update**: Document is reparsed on changes, overwriting map entry [src/extension.ts:269]()
- **Delete**: Document removed from map on close [src/extension.ts:346]()

This ensures that the providers always have access to current parse data and that memory is properly managed when documents are closed.

**Sources:** [src/extension.ts:215-347]()

---

# Page: Commands and Cheatsheet Views

# Commands and Cheatsheet Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- package.json
- src/extension.ts

</details>



## Purpose and Scope

This document covers the Commands tree view and Cheatsheet webview providers that appear in the Fountain activity bar panel. The Commands view provides quick access to frequently-used Fountain commands, while the Cheatsheet displays a reference guide for Fountain syntax. These views complement the Outline, Characters, and Locations providers (see [7.1](#7.1) and [7.2](#7.2)) and differ from the command system itself (see [2.2](#2.2)).

## Overview

BetterFountain provides two auxiliary UI providers in the Fountain activity bar:

| View | Provider Class | Type | Purpose |
|------|---------------|------|---------|
| fountain-commands | `FountainCommandTreeDataProvider` | Tree View | Quick access to common commands |
| fountain-cheatsheet | `FountainCheatSheetWebviewViewProvider` | Webview View | Fountain syntax reference |

Both views are registered during extension activation and persist in the activity bar alongside the Outline, Characters, and Locations views.

**Sources:** [package.json:69-92](), [src/extension.ts:12](), [src/extension.ts:19](), [src/extension.ts:45]()

## Provider Registration and Lifecycle

```mermaid
sequenceDiagram
    participant VSCode as "VS Code Extension Host"
    participant Ext as "extension.ts activate()"
    participant CmdProv as "FountainCommandTreeDataProvider"
    participant CheatProv as "FountainCheatSheetWebviewViewProvider"
    participant ActivityBar as "Fountain Activity Bar"
    
    Note over VSCode,ActivityBar: Extension Activation Phase
    VSCode->>Ext: activate(context)
    
    Ext->>CmdProv: new FountainCommandTreeDataProvider()
    Ext->>Ext: registerCommandTreeView()
    Ext->>VSCode: window.registerTreeDataProvider("fountain-commands")
    Ext->>VSCode: window.createTreeView("fountain-commands", {...})
    VSCode->>ActivityBar: Add Commands view
    
    Ext->>CheatProv: new FountainCheatSheetWebviewViewProvider(extensionUri)
    Ext->>Ext: registerCheatsheetWebView()
    Ext->>VSCode: window.registerWebviewViewProvider("fountain-cheatsheet")
    VSCode->>ActivityBar: Add Cheat Sheet view
    
    Note over VSCode,ActivityBar: Runtime - User Interaction
    ActivityBar->>VSCode: User opens Cheat Sheet view
    VSCode->>CheatProv: resolveWebviewView()
    CheatProv->>CheatProv: Load HTML content
    CheatProv->>ActivityBar: Display cheatsheet
```

The registration process occurs in [src/extension.ts:55-151]() during the `activate()` function:

1. **Commands Tree View Registration** ([src/extension.ts:132-135]()):
   - Instantiates `FountainCommandTreeDataProvider` at line 45
   - Calls `registerCommandTreeView()` helper function
   - Registers the data provider with view ID `"fountain-commands"`
   - Creates the tree view with `showCollapseAll` option disabled (implicitly)

2. **Cheatsheet Webview Registration** ([src/extension.ts:127-130]()):
   - Instantiates `FountainCheatSheetWebviewViewProvider` with extension URI
   - Calls `registerCheatsheetWebView()` helper function
   - Registers the webview view provider with view ID `"fountain-cheatsheet"`
   - The provider handles HTML content rendering when the view becomes visible

**Sources:** [src/extension.ts:55-151](), [src/extension.ts:127-135](), [package.json:69-92]()

## Commands Tree View

### View Configuration

The Commands view is defined in the VS Code contribution points:

```json
{
  "id": "fountain-commands",
  "name": "Commands"
}
```

This view appears in the `"fountain-view"` activity bar container ([package.json:60-67]()) alongside other Fountain-related views.

### Provider Implementation

The `FountainCommandTreeDataProvider` class ([src/extension.ts:12](), [src/extension.ts:45]()) implements the standard VS Code `TreeDataProvider` interface. The provider presents a hierarchical or flat list of command shortcuts, allowing users to execute common Fountain operations directly from the activity bar without using the command palette.

**Typical commands displayed:**
- Preview commands (Live Preview, PDF Preview)
- Export commands (Export PDF, Export HTML)
- Scene management commands (Number Scenes, Shift Scenes)
- Statistics and debugging commands

**Sources:** [src/extension.ts:12](), [src/extension.ts:45](), [src/extension.ts:132-135](), [package.json:84-86]()

### Integration with Command System

```mermaid
graph TB
    ActivityBar["fountain-commands View<br/>(Activity Bar)"]
    CmdProv["FountainCommandTreeDataProvider"]
    CmdRegistry["VS Code Command Registry<br/>(17 registered commands)"]
    
    subgraph "Command Categories"
        Preview["fountain.livepreview<br/>fountain.pdfpreview"]
        Export["fountain.exportpdf<br/>fountain.exporthtml<br/>fountain.exportpdfdebug"]
        Scene["fountain.overwriteSceneNumbers<br/>fountain.updateSceneNumbers<br/>fountain.shiftScenesUp/Down"]
        Stats["fountain.statistics<br/>fountain.debugtokens"]
        Outline["fountain.outline.visibleitems<br/>fountain.outline.reveal"]
    end
    
    ActivityBar --> CmdProv
    CmdProv --> CmdRegistry
    
    CmdRegistry --> Preview
    CmdRegistry --> Export
    CmdRegistry --> Scene
    CmdRegistry --> Stats
    CmdRegistry --> Outline
```

The Commands view serves as a visual shortcut to commands already registered in the VS Code command system. When a user clicks a command in the tree, it executes the corresponding `vscode.commands.executeCommand()` call with the appropriate command identifier.

**Available command categories:**
1. **Preview Commands**: Live preview and PDF preview ([package.json:336-343]())
2. **Export Commands**: PDF and HTML export with various options ([package.json:350-373]())
3. **Scene Management**: Scene numbering and shifting ([package.json:380-407]())
4. **Statistics**: Statistics panel and token debugging ([package.json:390-397]())
5. **Outline Control**: Visibility settings and reveal ([package.json:324-334]())

**Sources:** [package.json:322-409](), [src/extension.ts:70-98]()

## Cheatsheet Webview

### Webview View Configuration

The Cheatsheet is declared as a webview-type view in the extension manifest:

```json
{
  "id": "fountain-cheatsheet",
  "name": "Cheat Sheet",
  "type": "webview"
}
```

This configuration ([package.json:88-91]()) enables the view to display rich HTML content, including styled text, tables, and interactive elements.

### Provider Implementation

The `FountainCheatSheetWebviewViewProvider` class ([src/extension.ts:19]()) implements the `WebviewViewProvider` interface. During initialization at [src/extension.ts:128](), the provider receives the extension URI, which it uses to load local resources like CSS files and images.

**Key characteristics:**
- **Lazy loading**: Content is only rendered when the view becomes visible
- **HTML-based**: Can display formatted syntax examples, tables, and styled content
- **Static content**: Displays reference material that doesn't change with document state
- **Persistent**: Remains in the activity bar across VS Code sessions

**Sources:** [src/extension.ts:19](), [src/extension.ts:127-130](), [package.json:88-91]()

### Content Structure

```mermaid
graph TB
    CheatProv["FountainCheatSheetWebviewViewProvider"]
    ExtUri["Extension URI<br/>(context.extensionUri)"]
    WebviewView["Webview View Panel"]
    
    subgraph "HTML Content"
        Syntax["Fountain Syntax Rules<br/>- Scene Headings<br/>- Character Names<br/>- Dialogue<br/>- Action<br/>- Transitions"]
        Formatting["Formatting Markers<br/>- Bold: **text**<br/>- Italic: *text*<br/>- Underline: _text_"]
        Special["Special Elements<br/>- Notes: [[text]]<br/>- Sections: #<br/>- Synopsis: =<br/>- Page Breaks: ==="]
        Examples["Code Examples<br/>with Syntax Highlighting"]
    end
    
    ExtUri --> CheatProv
    CheatProv --> WebviewView
    WebviewView --> Syntax
    WebviewView --> Formatting
    WebviewView --> Special
    WebviewView --> Examples
```

The cheatsheet typically includes:
- **Fountain syntax rules**: Scene headings, character names, dialogue, action blocks, transitions
- **Inline formatting**: Bold, italic, underline markers
- **Special elements**: Notes, sections, synopsis, page breaks, boneyard
- **Title page syntax**: Metadata key-value pairs
- **Practical examples**: Real Fountain snippets demonstrating each element

**Sources:** [src/extension.ts:127-130](), [package.json:88-91]()

### Webview Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant ActivityBar as "Fountain Activity Bar"
    participant VSCode as "VS Code"
    participant Provider as "FountainCheatSheetWebviewViewProvider"
    participant Webview as "Webview View"
    
    User->>ActivityBar: Click "Cheat Sheet" view
    ActivityBar->>VSCode: Request view activation
    VSCode->>Provider: resolveWebviewView(webviewView, context, token)
    Provider->>Provider: Configure webview options<br/>(enableScripts, localResourceRoots)
    Provider->>Provider: Load HTML content
    Provider->>Webview: webviewView.webview.html = content
    Webview->>ActivityBar: Display cheatsheet content
    
    Note over User,Webview: User browses syntax reference
    
    User->>ActivityBar: Collapse view
    Note over Provider,Webview: Webview remains loaded but hidden
    
    User->>ActivityBar: Expand view
    Webview->>ActivityBar: Show existing content
    Note over Provider,Webview: No need to reload
```

Unlike webview panels (like the Statistics panel), webview views in the activity bar:
- Are created lazily when first accessed
- Persist their content when collapsed/expanded
- Don't require serialization for session restoration
- Are destroyed when the activity bar container is collapsed

**Sources:** [src/extension.ts:127-130](), [package.json:47]()

## Activity Bar Integration

### View Container Structure

```mermaid
graph TB
    ActivityBar["VS Code Activity Bar"]
    FountainIcon["Fountain Icon<br/>(flaticon.svg)"]
    
    subgraph "fountain-view Container"
        OutlineView["fountain-outline<br/>Outline View"]
        CharView["fountain-characters<br/>Characters View"]
        LocView["fountain-locations<br/>Locations View"]
        CmdView["fountain-commands<br/>Commands View"]
        CheatView["fountain-cheatsheet<br/>Cheat Sheet View"]
    end
    
    ActivityBar --> FountainIcon
    FountainIcon --> OutlineView
    FountainIcon --> CharView
    FountainIcon --> LocView
    FountainIcon --> CmdView
    FountainIcon --> CheatView
    
    style CmdView fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CheatView fill:#f9f9f9,stroke:#333,stroke-width:2px
```

All Fountain views are grouped in a single view container ([package.json:60-67]()):

```json
{
  "id": "fountain-view",
  "icon": "flaticon.svg",
  "title": "Fountain"
}
```

This creates a dedicated icon in the VS Code activity bar (leftmost sidebar). Clicking the icon reveals all five views in a collapsible panel.

**Sources:** [package.json:60-92]()

### View Ordering and Appearance

The views appear in the order they are defined in `package.json`:
1. Outline (tree view with document structure)
2. Characters (tree view with character occurrences)
3. Locations (tree view with location occurrences)
4. **Commands (tree view with command shortcuts)**
5. **Cheat Sheet (webview with syntax reference)**

The Commands and Cheatsheet views are positioned at the bottom, providing easy access to utility functions and reference material while keeping the primary navigation views (Outline, Characters, Locations) at the top.

**Sources:** [package.json:69-92]()

## Activation and Registration Flow

```mermaid
graph LR
    Start["Extension Activation"]
    InitProviders["Initialize Provider Instances<br/>(line 45, 128)"]
    RegCmd["registerCommandTreeView()<br/>(line 132-135)"]
    RegCheat["registerCheatsheetWebView()<br/>(line 127-130)"]
    VSCodeAPI["VS Code Extension API"]
    ActivityBar["Activity Bar Display"]
    
    Start --> InitProviders
    InitProviders --> RegCmd
    InitProviders --> RegCheat
    
    RegCmd --> VSCodeAPI
    RegCheat --> VSCodeAPI
    
    VSCodeAPI --> ActivityBar
    
    RegCmd -.->|"window.registerTreeDataProvider<br/>window.createTreeView"| VSCodeAPI
    RegCheat -.->|"window.registerWebviewViewProvider"| VSCodeAPI
```

The registration sequence in [src/extension.ts:55-151]():

1. **Extension Activation**: VS Code calls `activate(context)` when a `.fountain` file is opened or a Fountain command is invoked ([package.json:39-49]())

2. **Provider Instantiation**:
   - Line 45: `const commandViewProvider = new FountainCommandTreeDataProvider()`
   - Line 128: `const cheatsheetViewProvider = new FountainCheatSheetWebviewViewProvider(context.extensionUri)`

3. **Registration Functions**:
   - Lines 132-135: `registerCommandTreeView()` registers tree data provider and creates tree view
   - Lines 127-130: `registerCheatsheetWebView()` registers webview view provider

4. **VS Code Integration**: The registration makes the views available in the activity bar container

**Sources:** [src/extension.ts:55-151](), [src/extension.ts:127-135](), [package.json:39-49]()

## Comparison: Tree View vs Webview View

| Aspect | Commands (Tree View) | Cheatsheet (Webview View) |
|--------|---------------------|---------------------------|
| Provider Interface | `TreeDataProvider` | `WebviewViewProvider` |
| Content Type | Structured data (tree nodes) | Rich HTML content |
| Interactivity | Node selection executes commands | Can include buttons, links, interactive elements |
| Rendering | Native VS Code tree UI | Custom HTML/CSS rendering |
| Resource Loading | N/A | Requires extension URI for local resources |
| Update Mechanism | `onDidChangeTreeData` event | Direct HTML manipulation |
| Typical Use Case | Command shortcuts, navigation | Documentation, reference guides |

**Sources:** [src/extension.ts:12](), [src/extension.ts:19](), [src/extension.ts:127-135]()

## Integration with Extension Context

Both providers receive resources from the extension context during initialization:

```typescript
// Command tree view - implicit context through extension state
const commandViewProvider: FountainCommandTreeDataProvider = 
    new FountainCommandTreeDataProvider();

// Cheatsheet webview - explicit extension URI for resource loading
const cheatsheetViewProvider: FountainCheatSheetWebviewViewProvider = 
    new FountainCheatSheetWebviewViewProvider(context.extensionUri);
```

The Commands provider doesn't require special resources because it uses VS Code's native tree rendering. The Cheatsheet provider needs the extension URI ([src/extension.ts:128]()) to construct proper URIs for loading local HTML files, CSS stylesheets, and images into the webview.

**Sources:** [src/extension.ts:45](), [src/extension.ts:128]()

## Activation Events

The extension declares an activation event specifically for the cheatsheet view:

```json
"activationEvents": [
    "onView:fountain-cheatsheet"
]
```

This ensures the extension activates when a user first opens the cheatsheet view, even if no Fountain document is open. The Commands view doesn't require a separate activation event because it's bundled with the general `"onLanguage:fountain"` activation.

**Sources:** [package.json:39-49](), [package.json:47]()

---

# Page: Language Features

# Language Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- language-configuration.json
- src/extension.ts
- syntaxes/fountain.tmLanguage.json

</details>



This document provides an overview of the language intelligence features that BetterFountain provides for Fountain screenplay documents. These features integrate with VS Code's language service architecture to deliver syntax highlighting, smart autocomplete, code folding, document symbols, and editor behavior enhancements.

For detailed implementation specifics:
- Syntax highlighting patterns and TextMate grammar: see [8.1](#8.1)
- Character, scene, and title page autocomplete logic: see [8.2](#8.2)
- Folding ranges and document symbol generation: see [8.3](#8.3)

## Overview

BetterFountain implements VS Code's language feature provider interfaces to enhance the editing experience for Fountain documents. These features fall into four categories:

| Category | Features | VS Code Interface |
|----------|----------|-------------------|
| **Syntax Recognition** | Token coloring, semantic highlighting | TextMate grammar |
| **Code Intelligence** | Autocomplete, suggestions | `CompletionItemProvider` |
| **Navigation** | Folding, symbols, breadcrumbs | `FoldingRangeProvider`, `DocumentSymbolProvider` |
| **Editor Behavior** | Typing assistance, decorations | Custom command registration |

All language features operate on Fountain documents (files with `.fountain` extension and `languageId: "fountain"`).

**Sources:** [src/extension.ts:1-151](), [README.md:21-39]()

## Feature Registration Architecture

The extension registers all language features during the `activate()` function. The following diagram shows the registration flow and the VS Code APIs involved:

```mermaid
graph TD
    Activate["activate(context)"]
    
    subgraph "Language Feature Registration"
        RegFold["languages.registerFoldingRangeProvider()"]
        RegComp["languages.registerCompletionItemProvider()"]
        RegSymb["languages.registerDocumentSymbolProvider()"]
        RegType["commands.registerCommand('type')"]
    end
    
    subgraph "Provider Implementations"
        FoldProv["FountainFoldingRangeProvider"]
        CompProv["FountainCompletionProvider"]
        SymbProv["FountainSymbolProvider"]
        TypeHandler["Typing Handler<br/>(parenthetical helper)"]
    end
    
    subgraph "Language Configuration"
        Grammar["fountain.tmLanguage.json<br/>TextMate Grammar"]
        LangConfig["language-configuration.json<br/>Brackets & Pairs"]
    end
    
    subgraph "VS Code Language Service"
        SyntaxHL["Syntax Highlighting"]
        IntelliSense["IntelliSense"]
        Outline["Outline View"]
        Breadcrumb["Breadcrumb"]
        Folding["Code Folding"]
    end
    
    Activate --> RegFold
    Activate --> RegComp
    Activate --> RegSymb
    Activate --> RegType
    
    RegFold --> FoldProv
    RegComp --> CompProv
    RegSymb --> SymbProv
    RegType --> TypeHandler
    
    Grammar --> SyntaxHL
    LangConfig --> IntelliSense
    
    FoldProv --> Folding
    CompProv --> IntelliSense
    SymbProv --> Outline
    SymbProv --> Breadcrumb
    
    ParsedDocs["parsedDocuments Map"] -.->|"data source"| FoldProv
    ParsedDocs -.->|"data source"| CompProv
    ParsedDocs -.->|"data source"| SymbProv
```

The registration occurs in three locations within `extension.ts`:

1. **Line 110**: Folding provider registration with `{ language: 'fountain' }` selector
2. **Line 113**: Completion provider with trigger characters `'\n'`, `'\r'`, `'-'`, `' '`
3. **Line 116**: Symbol provider for outline and breadcrumb integration
4. **Line 154-195**: Optional typing command handler for parenthetical assistance

**Sources:** [src/extension.ts:108-116](), [src/extension.ts:154-195]()

## Syntax Highlighting

BetterFountain provides comprehensive syntax highlighting through a TextMate grammar definition. The grammar recognizes all Fountain elements and applies appropriate scopes for colorization.

### Recognized Elements

The TextMate grammar defines patterns for:

| Element Type | Pattern | Scope Name | Example |
|-------------|---------|------------|---------|
| **Scene Headings** | `INT.`, `EXT.`, `.SCENE` | `keyword.other.class` | `INT. COFFEE SHOP - DAY` |
| **Characters** | All-caps lines | `entity.name.type` | `SARAH` |
| **Dialogue** | Text under character | `string` | Character's spoken words |
| **Parentheticals** | `(wryly)` pattern | `constant.character.escape` | `(whispering)` |
| **Action** | Regular paragraphs | `meta.paragraph.text` | Scene descriptions |
| **Transitions** | `CUT TO:`, `FADE OUT.` | `constant.numeric` | `FADE OUT.` |
| **Sections** | `# Section`, `## Subsection` | `markup.section.fountain` | `# ACT ONE` |
| **Synopses** | `= Synopsis text` | `comment.block.fountain.synopses` | `= Sarah arrives` |
| **Notes** | `[[ note ]]` | `comment.block` | `[[ TODO: revise ]]` |
| **Comments** | `/* comment */` | `comment.block.fountain` | `/* Draft 2 */` |
| **Centered Text** | `>text<` | `markup.bold` | `>THE END<` |
| **Lyrics** | `~lyric line` | `markup.italic string` | `~Happy birthday` |
| **Page Breaks** | `===` or more | `entity.other.pagebreak.fountain` | `====` |
| **Title Page** | `Key: Value` | `string.other.title-page.fountain` | `Title: My Script` |

### Inline Markup

The grammar also recognizes inline formatting within dialogue and action:

| Markup | Pattern | Scope | Rendering |
|--------|---------|-------|-----------|
| **Bold** | `**text**` or `__text__` | `markup.bold.fountain` | **Bold** |
| **Italic** | `*text*` or `_text_` | `markup.italic.fountain` | *Italic* |
| **Underline** | `_text_` | `markup.underline.fountain` | Underlined |
| **Bold+Italic** | `***text***` | `markup.bolditalic.fountain` | ***Bold Italic*** |

**Sources:** [syntaxes/fountain.tmLanguage.json:1-353](), [README.md:23]()

## Autocomplete System

The `FountainCompletionProvider` provides context-aware autocomplete suggestions for three content types:

```mermaid
graph LR
    subgraph "Trigger Detection"
        NewLine["Newline triggers<br/>(\n or \r)"]
        Hyphen["Hyphen trigger<br/>(-)"]
        Space["Space trigger<br/>( )"]
    end
    
    subgraph "Context Analysis"
        ParsedDoc["parsedDocuments.get(uri)"]
        CharMap["properties.characters<br/>Map<string, number[]>"]
        SceneList["tokens with type='scene_heading'"]
        TitleKeys["properties.titleKeys<br/>string[]"]
    end
    
    subgraph "Completion Types"
        CharComp["Character Completions<br/>from character map"]
        SceneComp["Scene Completions<br/>from previous scenes"]
        TitleComp["Title Page Key Completions<br/>standard keys"]
    end
    
    NewLine --> ParsedDoc
    Hyphen --> ParsedDoc
    Space --> ParsedDoc
    
    ParsedDoc --> CharMap
    ParsedDoc --> SceneList
    ParsedDoc --> TitleKeys
    
    CharMap --> CharComp
    SceneList --> SceneComp
    TitleKeys --> TitleComp
```

### Trigger Characters

The completion provider is registered with four trigger characters [src/extension.ts:113]():

- `'\n'` - Newline (triggers character suggestions)
- `'\r'` - Carriage return (triggers character suggestions)
- `'-'` - Hyphen (triggers scene continuation suggestions)
- `' '` - Space (triggers title page key suggestions)

### Completion Categories

**Character Names**: When the cursor is positioned where a character name would appear (after a blank line in dialogue context), the provider suggests previously used character names from the `properties.characters` map.

**Scene Headings**: When typing a hyphen in a scene heading context, suggests previously used scene descriptions to maintain consistency.

**Title Page Keys**: At the beginning of the document, suggests standard title page keys like `Title`, `Credit`, `Author`, `Draft date`, `Contact`, `Copyright`, `Notes`, `Font`, etc.

The provider accesses the current document's parsed data through the `parsedDocuments` map [src/extension.ts:215-226]() to extract character lists, scene patterns, and existing title page keys.

**Sources:** [src/extension.ts:9](), [src/extension.ts:113](), [README.md:24]()

## Folding and Symbol Providers

Two providers work together to enable navigation and code organization:

### Folding Ranges

The `FountainFoldingRangeProvider` allows collapsing sections of the screenplay:

```mermaid
graph TD
    FoldReq["providesFoldingRanges(document)"]
    ParsedDoc["parsedDocuments.get(uri)"]
    Tokens["output.tokens[]"]
    
    subgraph "Foldable Elements"
        Scenes["Scene Headings<br/>type='scene_heading'"]
        Sections["Sections<br/>type='section'"]
    end
    
    FoldRanges["FoldingRange[]<br/>start, end, kind"]
    
    FoldReq --> ParsedDoc
    ParsedDoc --> Tokens
    Tokens --> Scenes
    Tokens --> Sections
    Scenes --> FoldRanges
    Sections --> FoldRanges
```

**Foldable regions** include:
- **Scenes**: From scene heading to the next scene heading or section
- **Sections**: From section marker (`#`, `##`, etc.) to the next section of equal or higher level

### Document Symbols

The `FountainSymbolProvider` generates the document structure for:
- **Outline view** in the Explorer sidebar
- **Breadcrumb navigation** at the top of the editor
- **Go to Symbol** functionality (`Ctrl+Shift+O`)

Symbol hierarchy:

```
DocumentSymbol (root)
├── Section (e.g., "# ACT ONE")
│   ├── Scene (e.g., "INT. HOUSE - DAY")
│   │   ├── Character (if tracked)
│   │   └── ...
│   └── Scene
└── Section
    └── ...
```

Each symbol includes:
- **Name**: The text content
- **Kind**: `SymbolKind.Struct` for sections, `SymbolKind.Method` for scenes
- **Range**: Full line range in the document
- **Selection Range**: The specific identifier portion

**Sources:** [src/extension.ts:8](), [src/extension.ts:10](), [src/extension.ts:110](), [src/extension.ts:116](), [README.md:28-30]()

## Editor Behavior Enhancements

Beyond standard language features, BetterFountain enhances editor behavior through custom implementations:

### Parenthetical Newline Helper

When enabled via configuration (`fountain.general.parentheticalNewLineHelper`), this feature intercepts the `type` command to modify newline behavior:

```mermaid
graph TD
    TypeCmd["'type' command<br/>args.text = '\n'"]
    CheckPos["Check cursor position"]
    LineText["Get current line text"]
    
    subgraph "Pattern Matching"
        ParenMatch["Match: ^\s*\(.*\)$"]
        CharMatch["Match: character name pattern"]
    end
    
    Decision{"Cursor at<br/>end of line?"}
    MovePos["Move cursor to line end"]
    DefaultType["Execute 'default:type'"]
    
    TypeCmd --> CheckPos
    CheckPos --> LineText
    LineText --> ParenMatch
    LineText --> CharMatch
    ParenMatch --> Decision
    CharMatch --> Decision
    Decision -->|"Yes"| MovePos
    Decision -->|"No"| DefaultType
    MovePos --> DefaultType
```

**Behavior**: When pressing Enter at the end of a parenthetical line like `(whispering)`, the cursor automatically moves to the end of the line before inserting the newline. This allows immediate dialogue entry without manual cursor repositioning.

**Implementation**: The `registerTyping()` function [src/extension.ts:154-195]() registers a custom handler for the `'type'` command, checking if:
1. The typed character is a newline (`\n`)
2. The cursor is near the end of a line
3. The line matches a parenthetical or character name pattern

If conditions match, it adjusts the cursor position before executing the default typing behavior.

**Conflict handling**: Since only one extension can register the `'type'` command, the implementation includes try-catch error handling [src/extension.ts:179-194]() to notify users of conflicts and provide resolution options.

### Decorations

The extension displays visual decorations in the editor through:
- `showDecorations(uri)` [src/extension.ts:11]() - Applied after parsing
- `clearDecorations()` [src/extension.ts:11]() - Removed before parsing

Decorations track document state and provide visual feedback for screenplay elements, though specific decoration types are managed by the decoration provider system (see [7.1](#7.1) for outline-related decorations).

**Sources:** [src/extension.ts:154-195](), [src/extension.ts:205-213](), [src/extension.ts:11](), [README.md:36-37]()

## Language Configuration

The `language-configuration.json` file defines basic language behaviors:

### Auto-Closing Pairs

Automatically inserts closing characters when opening characters are typed:

| Opening | Closing | Context |
|---------|---------|---------|
| `/*` | `*/` | Comments |
| `(` | `)` | Parentheticals |
| `*` | `*` | Bold/Italic |
| `_` | `_` | Underline/Italic |
| `[` | `]` | Notes |

### Surrounding Pairs

Characters that can surround selected text:

- `*` (Bold/Italic formatting)
- `_` (Underline/Italic formatting)  
- `(`, `)` (Parentheticals)
- `"`, `'` (Quotation marks)
- `[`, `]` (Notes)

### Comment Tokens

Defines block comment syntax:
- Start: `/*`
- End: `*/`

These configurations enable VS Code's built-in "Toggle Comment" command and auto-completion features.

**Sources:** [language-configuration.json:1-28]()

## Integration with Document Processing

All language features depend on the central `parsedDocuments` map [src/extension.ts:215]() which stores the output of the afterwriting-parser for each open Fountain document. The parsing pipeline ensures features always work with current data:

```mermaid
sequenceDiagram
    participant Doc as "Fountain Document"
    participant Parser as "afterwriting-parser"
    participant Map as "parsedDocuments Map"
    participant Features as "Language Features"
    
    Doc->>Parser: Document text changed
    Parser->>Parser: parse(text, config)
    Parser->>Map: set(uri, parseoutput)
    Map->>Features: provideFoldingRanges(doc)
    Map->>Features: provideCompletionItems(doc)
    Map->>Features: provideDocumentSymbols(doc)
    Features-->>Doc: Update UI (folding, autocomplete, outline)
```

Key integration points:

1. **Parse trigger**: `onDidChangeTextDocument` event [src/extension.ts:197-203]()
2. **Data access**: `activeParsedDocument()` function [src/extension.ts:218-226]()
3. **State management**: Cleanup via `onDidCloseTextDocument` [src/extension.ts:345-347]()

This architecture ensures all language features operate on consistent, up-to-date parse results.

**Sources:** [src/extension.ts:215-226](), [src/extension.ts:246-314](), [src/extension.ts:197-203](), [src/extension.ts:345-347]()

---

# Page: Syntax Highlighting

# Syntax Highlighting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- language-configuration.json
- syntaxes/fountain.tmLanguage.json

</details>



## Purpose and Scope

This page documents the syntax highlighting system for Fountain documents in BetterFountain. Syntax highlighting provides visual differentiation of screenplay elements (scene headings, dialogue, action, etc.) through color and styling in the VS Code editor.

For information about other language intelligence features, see:
- Autocomplete functionality: [Autocomplete System](#8.2)
- Code folding and document symbols: [Folding and Symbol Providers](#8.3)

The syntax highlighting system operates independently of the parser and provides immediate visual feedback as the user types, without requiring document parsing.

**Sources:** [README.md:23](), [syntaxes/fountain.tmLanguage.json:1-353]()

## TextMate Grammar System

BetterFountain uses a TextMate grammar file to define syntax highlighting rules. VS Code's syntax highlighting engine is based on the TextMate grammar format, which uses regular expressions to match text patterns and assign scope names to matched regions.

The grammar is defined in `fountain.tmLanguage.json`, a JSON-formatted TextMate grammar file with the following key properties:

| Property | Value | Purpose |
|----------|-------|---------|
| `scopeName` | `text.source.fountain` | Root scope identifier for all Fountain documents |
| `fileTypes` | `["fountain"]` | File extensions this grammar applies to |
| `patterns` | Array of pattern objects | Top-level patterns evaluated in order |
| `repository` | Named pattern definitions | Reusable pattern definitions referenced by `include` |

**Sources:** [syntaxes/fountain.tmLanguage.json:1-7](), [syntaxes/fountain.tmLanguage.json:52-352]()

## Grammar Architecture

The following diagram shows how the TextMate grammar processes Fountain documents:

```mermaid
graph TD
    FountainDoc["Fountain Document<br/>.fountain file"]
    TMEngine["VS Code TextMate Engine"]
    Grammar["fountain.tmLanguage.json<br/>scopeName: text.source.fountain"]
    
    subgraph "Top-Level Patterns (Evaluated in Order)"
        P1["comments"]
        P2["title_page"]
        P3["scene_headings"]
        P4["sections"]
        P5["synopses"]
        P6["transitions"]
        P7["center"]
        P8["dialogue"]
        P9["characters"]
        P10["markup"]
        P11["notes"]
        P12["pagebreaks"]
        P13["action"]
        P14["lyrics"]
    end
    
    subgraph "Repository (Named Patterns)"
        R1["action"]
        R2["comments"]
        R3["dialogue"]
        R4["markup"]
        R5["nested_parens"]
        R6["notes"]
        R7["title_page"]
        R8["scene_headings"]
        R9["sections"]
        R10["synopses"]
        R11["transitions"]
        R12["lyrics"]
    end
    
    Tokens["Tokenized Output<br/>with Scope Names"]
    Theme["VS Code Theme"]
    StyledText["Styled Editor Text"]
    
    FountainDoc --> TMEngine
    Grammar --> TMEngine
    TMEngine --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> P6
    P6 --> P7
    P7 --> P8
    P8 --> P9
    P9 --> P10
    P10 --> P11
    P11 --> P12
    P12 --> P13
    P13 --> P14
    
    P1 -.->|include| R2
    P2 -.->|include| R7
    P3 -.->|include| R8
    P8 -.->|include| R3
    P10 -.->|include| R4
    P13 -.->|include| R1
    
    R3 -.->|nested includes| R4
    R3 -.->|nested includes| R5
    R1 -.->|nested includes| R4
    
    TMEngine --> Tokens
    Tokens --> Theme
    Theme --> StyledText
```

**Sources:** [syntaxes/fountain.tmLanguage.json:8-51](), [syntaxes/fountain.tmLanguage.json:52-352]()

## Pattern Types and Recognition

BetterFountain's grammar defines 14 top-level patterns that identify distinct Fountain elements. The following table details each pattern type:

| Pattern | Match Type | Regex Key | Scope Assigned | Purpose |
|---------|-----------|-----------|----------------|---------|
| `comments` | Block | `/\*` to `\*/` | `comment.block.fountain` | Block comments |
| `title_page` | Multi-line | `^(?i)(title\|credit\|...)(:)` | `string.other.title-page.fountain` | Title page metadata |
| `scene_headings` | Line | `^[ \t]*(.\|(?:int\|ext\|est\|...))` | `keyword.other.class` | Scene headers (INT/EXT) |
| `sections` | Line | `\G(#{1,6})(?!#)` | `entity.name.section.fountain` | Section markers (# to ######) |
| `synopses` | Line | `^={1}([^<>=][^<>]+?)$` | `comment.block.fountain.synopses` | Synopsis lines (=) |
| `transitions` | Line | `^\\s*(>[^<\\n\\r]*\|[A-Z ]+ TO:)$` | `constant.numeric` | Transitions (> or TO:) |
| `center` | Line | `^>[^<>\\n]+<$` | `markup.bold` | Centered text (>text<) |
| `dialogue` | Multi-line | Character name + dialogue block | `string` | Character speech |
| `characters` | N/A | (handled by dialogue pattern) | `entity.name.type` | Character names |
| `markup` | Inline | `*`, `**`, `***`, `_` | Various `markup.*` | Inline formatting |
| `notes` | Inline | `[[...]]` | `comment.block` | Inline notes |
| `pagebreaks` | Line | `===(=+)?` | `entity.other.pagebreak.fountain` | Page break markers |
| `action` | Multi-line | Default (any text) | `meta.paragraph.text` | Action/description text |
| `lyrics` | Line | `^\\s*~.*` | `markup.italic string` | Lyric lines (~) |

**Sources:** [syntaxes/fountain.tmLanguage.json:70-79](), [syntaxes/fountain.tmLanguage.json:139-151](), [syntaxes/fountain.tmLanguage.json:153-168]()

## Dialogue Pattern Recognition

The dialogue pattern is one of the most complex in the grammar, as it must distinguish character names from action text. The following diagram illustrates the dialogue recognition flow:

```mermaid
graph TB
    Line["Text Line"]
    CharCheck{"Character Name Pattern?<br/>- All caps with spaces<br/>- Or @ prefix<br/>- Not starting with # or !<br/>- Not 'SUPERIMPOSE:'"}
    
    DialogueBlock["Begin Dialogue Block<br/>scope: string"]
    CharName["Character Name<br/>scope: entity.name.type"]
    Extension["Character Extension<br/>(parenthetical)<br/>scope: variable.other"]
    DualDialogue["Dual Dialogue Marker<br/>^<br/>scope: constant.character.escape"]
    
    subgraph "Dialogue Content Patterns"
        Paren["Parenthetical<br/>scope: constant.character.escape"]
        Speech["Speech Text<br/>scope: string"]
        InlineMarkup["Inline Markup<br/>bold/italic/underline"]
        InlineLyrics["Lyrics (~)<br/>scope: markup.italic string"]
        InlineComments["Comments /* */<br/>scope: comment.block.fountain"]
    end
    
    BlankLine["Blank Line<br/>End Dialogue Block"]
    ActionText["Action Text<br/>scope: meta.paragraph.text"]
    
    Line --> CharCheck
    CharCheck -->|Yes| DialogueBlock
    CharCheck -->|No| ActionText
    
    DialogueBlock --> CharName
    CharName --> Extension
    Extension --> DualDialogue
    DualDialogue --> Paren
    DualDialogue --> Speech
    
    Speech --> InlineMarkup
    Speech --> InlineLyrics
    Speech --> InlineComments
    
    Paren --> Speech
    Speech --> BlankLine
```

The character name pattern uses Unicode properties to match uppercase characters while avoiding lowercase:
- `(?![#!]|(\\[\\[)|(SUPERIMPOSE:))` - Negative lookahead for special cases
- `(((?!@)[^\\p{Ll}\\r\\n]*?\\p{Lu}[^\\p{Ll}\\r\\n]*?)|((@)[^\\r\\n]*?))` - Match uppercase text or @ prefix
- `(\\(.*\\))?` - Optional character extension
- `(\\s*\\^)?$` - Optional dual-dialogue marker

**Sources:** [syntaxes/fountain.tmLanguage.json:80-121](), [syntaxes/fountain.tmLanguage.json:82-97]()

## Markup Patterns

Fountain supports inline text formatting using special characters. The grammar defines nested patterns to handle combinations:

```mermaid
graph LR
    Text["Plain Text"]
    
    subgraph "Markup Recognition Order"
        BoldItalic["***text***<br/>scope: markup.bolditalic.fountain"]
        Bold["**text** or __text__<br/>scope: markup.bold.fountain"]
        Italic["*text* or _text_<br/>scope: markup.italic.fountain"]
        Underline["_text_<br/>scope: markup.underline.fountain"]
        Center[">text<<br/>scope: markup.code"]
    end
    
    Notes["[[note]]<br/>scope: comment.block"]
    Comments["/* comment */<br/>scope: comment.block.fountain"]
    
    Text --> BoldItalic
    BoldItalic --> Bold
    Bold --> Italic
    Italic --> Underline
    Underline --> Center
    Center --> Notes
    Notes --> Comments
```

The markup patterns use complex lookahead assertions to handle nested formatting:
- Bold-italic (`***`) must be matched before bold (`**`) or italic (`*`)
- Pattern matching uses named capture groups like `(?<raw>...)` for raw content
- Nested patterns can include other markup through recursive `include` directives

**Sources:** [syntaxes/fountain.tmLanguage.json:181-284]()

## Scope Hierarchy and Theme Mapping

TextMate scopes follow a hierarchical naming convention that themes use to assign colors and styles. The following table maps BetterFountain's scopes to their semantic meaning:

| Scope Name | Element Type | Visual Treatment (Typical) |
|------------|--------------|---------------------------|
| `keyword.other.class` | Scene headings | Bold, distinct color |
| `entity.name.type` | Character names | Emphasized color |
| `entity.name.section.fountain` | Section titles | Large, bold |
| `string` | Dialogue text | String color (often green/orange) |
| `constant.character.escape` | Parentheticals, @ prefix | Muted color |
| `variable.other` | Character extensions | Variable color |
| `constant.numeric` | Transitions | Number color (often orange) |
| `constant.numeric.scene.fountain` | Scene numbers | Number color |
| `markup.bold.fountain` | Bold text | Bold weight |
| `markup.italic.fountain` | Italic text | Italic style |
| `markup.underline.fountain` | Underlined text | Underline decoration |
| `markup.bolditalic.fountain` | Bold-italic text | Both bold and italic |
| `comment.block.fountain` | Block comments | Comment color (muted) |
| `comment.block` | Inline notes | Comment color (muted) |
| `comment.block.fountain.synopses` | Synopses | Comment color (muted) |
| `meta.paragraph.text` | Action text | Default text color |
| `string.other.title-page.fountain` | Title page content | String color |
| `keyword.other.title-page.fountain` | Title page keys | Keyword color |
| `entity.other.pagebreak.fountain` | Page breaks | Distinct color |
| `markup.underline.link.text` | URLs in action | Underlined link color |

VS Code themes define colors for each scope category (keyword, string, comment, etc.), and the TextMate engine applies the most specific matching scope's styling to each token.

**Sources:** [syntaxes/fountain.tmLanguage.json:142-150](), [syntaxes/fountain.tmLanguage.json:86-96](), [syntaxes/fountain.tmLanguage.json:325-341]()

## Pattern Precedence and Evaluation

The TextMate engine evaluates patterns in the order they appear in the `patterns` array. Once a pattern matches, the matched region is consumed and won't be re-evaluated by subsequent patterns. The ordering in BetterFountain's grammar is carefully designed:

```mermaid
graph TD
    Start["Line Start"]
    
    P1{"1. Comments?<br/>/\* ... \*/"}
    P2{"2. Title Page?<br/>Key:"}
    P3{"3. Scene Heading?<br/>INT/EXT or ."}
    P4{"4. Section?<br/>#"}
    P5{"5. Synopsis?<br/>="}
    P6{"6. Transition?<br/>> or TO:"}
    P7{"7. Center?<br/>>...<"}
    P8{"8. Dialogue?<br/>UPPERCASE"}
    P9{"9. Characters?<br/>(handled by 8)"}
    P10{"10. Markup?<br/>*/_ inline"}
    P11{"11. Notes?<br/>[[...]]"}
    P12{"12. Pagebreak?<br/>==="}
    P13{"13. Action?<br/>(default)"}
    P14{"14. Lyrics?<br/>~"}
    
    Matched["Token Assigned<br/>Scope Applied"]
    
    Start --> P1
    P1 -->|Yes| Matched
    P1 -->|No| P2
    P2 -->|Yes| Matched
    P2 -->|No| P3
    P3 -->|Yes| Matched
    P3 -->|No| P4
    P4 -->|Yes| Matched
    P4 -->|No| P5
    P5 -->|Yes| Matched
    P5 -->|No| P6
    P6 -->|Yes| Matched
    P6 -->|No| P7
    P7 -->|Yes| Matched
    P7 -->|No| P8
    P8 -->|Yes| Matched
    P8 -->|No| P9
    P9 -->|No| P10
    P10 -->|No| P11
    P11 -->|No| P12
    P12 -->|No| P13
    P13 -->|No| P14
    P14 --> Matched
```

This ordering ensures that:
1. Special syntax (comments, title pages) is recognized first
2. Structural elements (scenes, sections) take precedence over content
3. Dialogue is recognized before being treated as action
4. Action is the fallback pattern for unmatched text

**Sources:** [syntaxes/fountain.tmLanguage.json:8-51]()

## Language Configuration

The `language-configuration.json` file defines editor behaviors that complement syntax highlighting:

### Comment Support

```json
"comments": {
    "blockComment": [ "/*", "*/" ]
}
```

This enables the "Toggle Block Comment" command (`Ctrl+/` or `Cmd+/`) to insert `/* */` around selected text.

### Bracket Configuration

```json
"brackets": [
    ["(", ")"]
]
```

Defines parentheses as matching bracket pairs, enabling bracket matching and highlighting.

### Auto-Closing Pairs

The following character pairs automatically insert closing characters when the opening character is typed:

| Opening | Closing | Use Case |
|---------|---------|----------|
| `/*` | `*/` | Block comments |
| `(` | `)` | Parentheticals |
| `*` | `*` | Bold/italic markup |
| `_` | `_` | Underline/italic markup |
| `[` | `]` | Notes |

### Surrounding Pairs

When text is selected, typing any of these characters will surround the selection:

| Character | Purpose |
|-----------|---------|
| `*` | Bold/italic formatting |
| `_` | Underline/italic formatting |
| `(` `)` | Parentheses |
| `"` | Double quotes |
| `'` | Single quotes |
| `[` `]` | Notes markup |

**Sources:** [language-configuration.json:1-27]()

## Pattern Implementation Details

### Scene Heading Pattern

The scene heading pattern [syntaxes/fountain.tmLanguage.json:139-151]() matches lines that begin with:
- A period (`.`) not followed by another period (forced scene heading)
- `INT`, `EXT`, `EST`, `INT/EXT`, or `I/E` (case-insensitive) followed by a period or space
- Optional bold/italic markers (`*`, `_`) before the scene prefix
- Optional scene number at end in format `#text#`

Example matches:
- `INT. HOUSE - DAY`
- `.CUSTOM LOCATION`
- `***INT/EXT. CAR - NIGHT***`
- `EXT. PARK - DAY #1#`

### Title Page Pattern

The title page pattern [syntaxes/fountain.tmLanguage.json:321-351]() matches multi-line key-value pairs at the document start:

```
Key: Value
   Continuation line
   Another continuation
```

Recognized keys (case-insensitive):
- Standard: `title`, `credit`, `author(s)`, `source`, `draft date`, `date`
- Formatting: `watermark`, `header`, `footer`, `font`, `revision`
- Contact: `contact`, `contact info`, `copyright`, `notes`
- Advanced: `tl`, `tc`, `tr`, `cc`, `br`, `bl` (for custom text placement)

Continuation lines must be indented. The pattern ends when a new key is encountered or the document content begins.

### Nested Parenthetical Pattern

The grammar defines a recursive pattern for handling nested parentheses in dialogue [syntaxes/fountain.tmLanguage.json:122-130]():

```json
"nested_parens": {
    "begin": "(",
    "end": ")",
    "patterns": [
        {
            "include": "#nested_parens"
        }
    ]
}
```

This allows proper highlighting of complex parentheticals like:
```
CHARACTER
(whispering (but not really))
```

**Sources:** [syntaxes/fountain.tmLanguage.json:139-151](), [syntaxes/fountain.tmLanguage.json:321-351](), [syntaxes/fountain.tmLanguage.json:122-130]()

## Integration with VS Code

The syntax highlighting system integrates with VS Code through the extension's `package.json` (not shown in provided files), which registers the grammar and language configuration:

```json
"contributes": {
    "languages": [{
        "id": "fountain",
        "extensions": [".fountain"],
        "configuration": "./language-configuration.json"
    }],
    "grammars": [{
        "language": "fountain",
        "scopeName": "text.source.fountain",
        "path": "./syntaxes/fountain.tmLanguage.json"
    }]
}
```

This registration:
1. Associates `.fountain` files with the `fountain` language identifier
2. Loads `language-configuration.json` for editor behaviors
3. Loads `fountain.tmLanguage.json` for syntax highlighting
4. Enables the TextMate engine to process Fountain documents

The syntax highlighting operates independently of the parser (see [Parser Implementation](#3.1)) and provides immediate visual feedback without requiring document parsing or validation.

**Sources:** [syntaxes/fountain.tmLanguage.json:1-7](), [language-configuration.json:1-27]()

## Syntax Highlighting vs. Semantic Analysis

It's important to distinguish between syntax highlighting and semantic analysis in BetterFountain:

| Feature | Syntax Highlighting | Parser Analysis |
|---------|-------------------|-----------------|
| **Implementation** | TextMate grammar (regex-based) | afterwriting-parser.ts (semantic parsing) |
| **Trigger** | On every keystroke (real-time) | On document change events (debounced) |
| **Purpose** | Visual differentiation of text | Structured data extraction |
| **Output** | Scope names for theme styling | Token stream with properties |
| **Consumers** | VS Code theme engine | PDF export, preview, statistics, outline |
| **Performance** | Optimized for speed | More computationally expensive |
| **Accuracy** | Pattern-based approximation | Context-aware interpretation |

For example:
- Syntax highlighting might identify any uppercase text after a blank line as a character name
- The parser validates this against dialogue block rules and tracks character appearances

This separation allows immediate visual feedback while maintaining accurate semantic understanding for advanced features.

**Sources:** [syntaxes/fountain.tmLanguage.json:1-353](), [README.md:83]()

---

# Page: Autocomplete System

# Autocomplete System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- src/extension.ts
- src/utils.ts

</details>



## Purpose and Scope

This document covers the intelligent autocomplete system that provides context-aware suggestions for Fountain screenplay elements. The system implements specialized completion providers for character names, scene headings, and title page metadata.

For information about syntax highlighting, see [Syntax Highlighting](#8.1). For document symbol generation used by the outline, see [Folding and Symbol Providers](#8.3).

---

## Architecture Overview

The autocomplete system operates through a single `FountainCompletionProvider` class registered with VS Code's language features API, triggered by specific characters that indicate the user is entering completable screenplay elements.

```mermaid
graph TB
    subgraph "VS Code Extension Host"
        VSCodeAPI["VS Code Languages API"]
    end
    
    subgraph "Registration"
        ExtActivate["extension.ts:activate()"]
        Registration["languages.registerCompletionItemProvider()"]
        Triggers["Trigger Characters:<br/>newline, return, hyphen, space"]
    end
    
    subgraph "Completion Provider"
        Provider["FountainCompletionProvider"]
        ProvideMethod["provideCompletionItems()"]
    end
    
    subgraph "Context Analysis"
        LineAnalysis["Current Line Analysis"]
        PositionCheck["Cursor Position Check"]
        ParsedData["parsedDocuments Map"]
    end
    
    subgraph "Completion Types"
        CharCompletion["Character Name Completion"]
        SceneCompletion["Scene Heading Completion"]
        TitleCompletion["Title Page Completion"]
    end
    
    subgraph "Data Sources"
        CharacterList["FountainStructureProperties.characters"]
        SceneData["Scene Locations & Times"]
        TitleKeys["Title Page Keys"]
        Utils["utils.ts Helper Functions"]
    end
    
    VSCodeAPI --> ExtActivate
    ExtActivate --> Registration
    Registration --> Provider
    Triggers --> Registration
    
    Provider --> ProvideMethod
    ProvideMethod --> LineAnalysis
    ProvideMethod --> PositionCheck
    ProvideMethod --> ParsedData
    
    LineAnalysis --> CharCompletion
    LineAnalysis --> SceneCompletion
    LineAnalysis --> TitleCompletion
    
    CharCompletion --> CharacterList
    CharCompletion --> Utils
    SceneCompletion --> SceneData
    TitleCompletion --> TitleKeys
    
    style Provider fill:#99ccff,stroke:#333,stroke-width:3px
    style ParsedData fill:#ffff99,stroke:#333,stroke-width:2px
```

**Sources:** [src/extension.ts:113](), [src/extension.ts:9]()

---

## Completion Provider Registration

The `FountainCompletionProvider` is registered during extension activation with four trigger characters that signal when completion suggestions should be provided:

| Trigger Character | Purpose | Example Context |
|-------------------|---------|-----------------|
| `\n` (newline) | Triggers character name suggestions after dialogue blocks | After a line of dialogue |
| `\r` (return) | Alternative newline for different platforms | Same as newline |
| `-` (hyphen) | Triggers scene time-of-day suggestions | `INT. HOUSE -` |
| ` ` (space) | Triggers scene location and character extension suggestions | `INT.` or `CHARACTER` |

```mermaid
sequenceDiagram
    participant User as "User Types"
    participant VSCode as "VS Code Editor"
    participant Provider as "FountainCompletionProvider"
    participant Utils as "utils.ts Functions"
    participant Parsed as "parsedDocuments Map"
    
    Note over User,Parsed: Character Name Completion
    User->>VSCode: Types newline after dialogue
    VSCode->>Provider: provideCompletionItems(document, position)
    Provider->>Parsed: Get parsed document data
    Provider->>Utils: getCharactersWhoSpokeBeforeLast()
    Utils->>Parsed: Search backwards for character tokens
    Utils-->>Provider: Ordered character list
    Provider-->>VSCode: CompletionItem[] with smart ordering
    VSCode-->>User: Show character suggestions
    
    Note over User,Parsed: Scene Heading Completion
    User->>VSCode: Types "INT. "
    VSCode->>Provider: provideCompletionItems(document, position)
    Provider->>Provider: Analyze line for INT/EXT pattern
    Provider->>Parsed: Get previous scene locations
    Provider-->>VSCode: Location suggestions
    VSCode-->>User: Show location suggestions
```

**Sources:** [src/extension.ts:113](), [src/extension.ts:110-116]()

---

## Character Name Completion

The character autocomplete system implements "Final Draft-style" smart ordering, where characters who spoke recently are prioritized in the suggestion list. This significantly speeds up dialogue writing between recurring characters.

### Smart Character Ordering Algorithm

The system analyzes the document backward from the current cursor position to determine which characters should appear first in the autocomplete list:

```mermaid
graph TD
    Start["User triggers completion after dialogue"]
    GetPos["Get current cursor position"]
    SearchBack["Search backward through tokens"]
    CheckToken{"Token type?"}
    IsChar["Is character token"]
    IsScene["Is scene_heading token"]
    ExtractName["Extract & clean character name"]
    CheckLast{"Is this the last<br/>speaking character?"}
    StoreLast["Store as lastCharacter"]
    CheckDupe{"Already in list?"}
    AddToPrev["Add to previousCharacters[]"]
    StopSearch["Stop search at scene boundary"]
    BuildList["Build completion list:<br/>1. previousCharacters<br/>2. lastCharacter<br/>3. All other characters"]
    Return["Return CompletionItem[]"]
    
    Start --> GetPos
    GetPos --> SearchBack
    SearchBack --> CheckToken
    CheckToken -->|"character"| IsChar
    CheckToken -->|"scene_heading"| IsScene
    CheckToken -->|"other"| SearchBack
    
    IsChar --> ExtractName
    ExtractName --> CheckLast
    CheckLast -->|"Yes"| StoreLast
    CheckLast -->|"No"| CheckDupe
    StoreLast --> SearchBack
    CheckDupe -->|"Not in list"| AddToPrev
    CheckDupe -->|"Already there"| SearchBack
    AddToPrev --> SearchBack
    
    IsScene --> StopSearch
    StopSearch --> BuildList
    BuildList --> Return
    
    style ExtractName fill:#99ccff,stroke:#333,stroke-width:2px
    style BuildList fill:#ffcc99,stroke:#333,stroke-width:3px
```

**Sources:** [src/utils.ts:90-118]()

### Character Name Processing Functions

The system provides several utility functions to handle character name transformations:

| Function | Purpose | Example Input | Example Output |
|----------|---------|---------------|----------------|
| `trimCharacterExtension()` | Removes parenthetical extensions | `"JOE (on radio)"` | `"JOE"` |
| `trimCharacterForceSymbol()` | Removes force symbol prefix | `"@McCONNOR"` | `"McCONNOR"` |
| `addForceSymbolToCharacter()` | Adds @ prefix if needed | `"McCONNOR"` | `"@McCONNOR"` |

The `trimCharacterExtension()` function uses this pattern to remove character extensions and dual dialogue markers:

```
/[ \t]*(\(.*\))[ \t]*([ \t]*\^)?$/
```

This matches:
- Optional whitespace before the extension
- The parenthetical extension itself `(\(.*\))`
- Optional whitespace after
- Optional dual dialogue marker `\^`

**Sources:** [src/utils.ts:61](), [src/utils.ts:80](), [src/utils.ts:85-88]()

### Character Detection in Previous Context

The `getCharactersWhoSpokeBeforeLast()` function implements the smart ordering algorithm:

```mermaid
graph LR
    subgraph "Token Search"
        StartPos["Start Position:<br/>Line N-1"]
        TokenArray["parsedDocument.tokens[]"]
        SearchIndex["Search backwards via index"]
    end
    
    subgraph "Character Tracking"
        LastChar["lastCharacter:<br/>Most recent speaker"]
        PrevChars["previousCharacters[]:<br/>Earlier speakers"]
    end
    
    subgraph "Processing Steps"
        GetToken["Get token at index"]
        CheckType{"Token type?"}
        ProcessChar["Extract character name:<br/>1. trimCharacterExtension()<br/>2. trimCharacterForceSymbol()<br/>3. trim()"]
        UpdateLast["Set as lastCharacter"]
        AddToPrev["Add to previousCharacters"]
        StopAtScene["Stop at scene_heading"]
    end
    
    subgraph "Output"
        OrderedList["Ordered character list:<br/>previousCharacters + lastCharacter"]
    end
    
    StartPos --> TokenArray
    TokenArray --> SearchIndex
    SearchIndex --> GetToken
    GetToken --> CheckType
    CheckType -->|"character"| ProcessChar
    CheckType -->|"scene_heading"| StopAtScene
    CheckType -->|"other"| SearchIndex
    
    ProcessChar --> UpdateLast
    UpdateLast --> LastChar
    ProcessChar --> AddToPrev
    AddToPrev --> PrevChars
    
    LastChar --> OrderedList
    PrevChars --> OrderedList
    StopAtScene --> OrderedList
    
    style ProcessChar fill:#99ccff,stroke:#333,stroke-width:3px
    style OrderedList fill:#ffcc99,stroke:#333,stroke-width:3px
```

**Sources:** [src/utils.ts:90-118]()

---

## Scene Heading Completion

Scene heading autocomplete provides context-sensitive suggestions for three components of scene headings:

### Scene Heading Component Structure

```mermaid
graph LR
    subgraph "Scene Heading Format"
        IntExt["INT/EXT Component"]
        Location["Location Component"]
        Separator["Separator: - or — or –"]
        TimeOfDay["Time of Day"]
        SceneNum["Scene Number #X#"]
    end
    
    IntExt --> Location
    Location --> Separator
    Separator --> TimeOfDay
    TimeOfDay --> SceneNum
    
    subgraph "Autocomplete Triggers"
        Trigger1["After 'INT.' or 'EXT.'<br/>→ Location suggestions"]
        Trigger2["After location + '-'<br/>→ Time of day suggestions"]
        Trigger3["Beginning of line<br/>→ INT/EXT suggestions"]
    end
    
    style IntExt fill:#99ccff,stroke:#333,stroke-width:2px
    style Location fill:#ffcc99,stroke:#333,stroke-width:2px
    style TimeOfDay fill:#cc99ff,stroke:#333,stroke-width:2px
```

### Location Information Parsing

The `parseLocationInformation()` function extracts structured data from scene headings:

| Component | Pattern | Example |
|-----------|---------|---------|
| Interior/Exterior | `INT`, `EXT`, `I.`, `E.` | `INT` → interior: true |
| Location | Text before separator | `HOUSE` from `INT. HOUSE - DAY` |
| Time of Day | Text after separator | `DAY` from `INT. HOUSE - DAY` |

The function handles multiple separator types: `-` (hyphen), `–` (en dash), `—` (em dash), and `−` (minus sign).

**Sources:** [src/utils.ts:63-75]()

### Scene Heading Autocomplete Flow

```mermaid
sequenceDiagram
    participant User
    participant Provider as "FountainCompletionProvider"
    participant Parser as "parsedDocuments Map"
    participant Utils as "parseLocationInformation()"
    
    Note over User,Utils: INT/EXT Suggestions
    User->>Provider: Types at beginning of line
    Provider->>Provider: Check if line is empty
    Provider-->>User: Suggest "INT.", "EXT.", "INT./EXT."
    
    Note over User,Utils: Location Suggestions
    User->>Provider: Types "INT. " (with space)
    Provider->>Parser: Get all scene_heading tokens
    Parser-->>Provider: Scene heading tokens
    Provider->>Utils: parseLocationInformation() for each
    Utils-->>Provider: Extracted location names
    Provider->>Provider: Deduplicate locations
    Provider-->>User: Suggest unique locations
    
    Note over User,Utils: Time of Day Suggestions
    User->>Provider: Types "INT. HOUSE -"
    Provider->>Provider: Detect separator character
    Provider->>Parser: Get time_of_day patterns
    Provider-->>User: Suggest "DAY", "NIGHT", etc.
```

**Sources:** [src/utils.ts:63-75]()

---

## Title Page Completion

Title page autocomplete provides two types of suggestions:

1. **Key suggestions**: Standard Fountain title page keys
2. **Value suggestions**: Context-aware values for specific keys

### Title Page Key Categories

The autocomplete system recognizes title page keys organized by their positioning on the page:

| Category | Keys | Page Position |
|----------|------|---------------|
| Standard | `Title`, `Credit`, `Author`, `Source`, `Draft date`, `Contact` | Traditional positioning |
| Positional | `TL`, `TC`, `TR`, `CC`, `BL`, `BR` | Top-Left, Top-Center, Top-Right, Center, Bottom-Left, Bottom-Right |
| Special | `Font`, `Watermark`, `Header`, `Footer` | Formatting controls |

### Title Page Value Autocomplete

For specific keys, the system provides intelligent default values:

```mermaid
graph TB
    subgraph "Key Detection"
        ParseLine["Parse current line"]
        ExtractKey["Extract key name"]
        CheckKey{"Which key?"}
    end
    
    subgraph "Value Suggestions"
        Credit["'credit:' →<br/>'written by'"]
        Author["'author:' →<br/>System username"]
        Date["'draft date:' →<br/>Current date"]
        Font["'font:' →<br/>Installed system fonts"]
        Generic["Other keys →<br/>No suggestions"]
    end
    
    ParseLine --> ExtractKey
    ExtractKey --> CheckKey
    CheckKey -->|"credit"| Credit
    CheckKey -->|"author"| Author
    CheckKey -->|"draft date"| Date
    CheckKey -->|"font"| Font
    CheckKey -->|"other"| Generic
    
    style Font fill:#99ccff,stroke:#333,stroke-width:3px
```

**Sources:** Referenced in [CHANGELOG.md:249-266]() (version 1.3.0 feature description)

---

## Character Name Force Symbol Handling

Fountain requires character names containing lowercase letters to be prefixed with an `@` symbol to distinguish them from action text. The autocomplete system handles this automatically.

### Force Symbol Detection and Application

```mermaid
graph TD
    CharName["Character Name Input"]
    CheckLower{"Contains<br/>lowercase?"}
    HasLower["containsLowerCase() test:<br/>/[\p{Ll}]/u"]
    NeedsForce["Needs force symbol"]
    HasForce{"Already has<br/>@ prefix?"}
    AddSymbol["addForceSymbolToCharacter():<br/>Add @ prefix"]
    NoChange["Use as-is"]
    Output["Final character string"]
    
    CharName --> CheckLower
    CheckLower -->|"Yes"| HasLower
    CheckLower -->|"No"| NoChange
    HasLower --> NeedsForce
    NeedsForce --> HasForce
    HasForce -->|"No"| AddSymbol
    HasForce -->|"Yes"| NoChange
    AddSymbol --> Output
    NoChange --> Output
    
    style AddSymbol fill:#99ccff,stroke:#333,stroke-width:3px
    style HasLower fill:#ffcc99,stroke:#333,stroke-width:2px
```

The `addForceSymbolToCharacter()` function uses Unicode property escapes to detect lowercase letters across all writing systems:

```
/[\p{Ll}]/u
```

This pattern matches lowercase letters in any script (Latin, Cyrillic, Greek, etc.), ensuring international screenplay support.

**Sources:** [src/utils.ts:85-88]()

---

## Integration with Document Parser

The autocomplete system relies heavily on the parsed document structure maintained in the `parsedDocuments` Map. This provides access to tokenized screenplay elements and metadata.

### Data Flow for Autocomplete

```mermaid
graph TB
    subgraph "Document State"
        Document["TextDocument"]
        ParseFunc["parseDocument()"]
        ParsedMap["parsedDocuments Map<br/>URI → parseoutput"]
    end
    
    subgraph "Parsed Output Structure"
        Tokens["tokens[]:<br/>All screenplay elements"]
        TokenLines["tokenLines[]:<br/>Line → token index mapping"]
        Properties["properties:<br/>FountainStructureProperties"]
    end
    
    subgraph "Structure Properties"
        Characters["characters: Map<string, number[]><br/>Name → line numbers"]
        Scenes["scenes[]:<br/>Scene positions"]
        SceneNames["sceneNames[]:<br/>Location names"]
        TitleKeys["titleKeys[]:<br/>Title page keys"]
    end
    
    subgraph "Autocomplete Provider"
        Provider["FountainCompletionProvider"]
        GetParsed["Get parsed document from map"]
        QueryData["Query character/scene/title data"]
        BuildSuggestions["Build CompletionItem[]"]
    end
    
    Document --> ParseFunc
    ParseFunc --> ParsedMap
    ParsedMap --> Tokens
    ParsedMap --> TokenLines
    ParsedMap --> Properties
    
    Properties --> Characters
    Properties --> Scenes
    Properties --> SceneNames
    Properties --> TitleKeys
    
    Provider --> GetParsed
    GetParsed --> ParsedMap
    QueryData --> Characters
    QueryData --> Scenes
    QueryData --> SceneNames
    QueryData --> TitleKeys
    QueryData --> BuildSuggestions
    
    style ParsedMap fill:#ffff99,stroke:#333,stroke-width:3px
    style Provider fill:#99ccff,stroke:#333,stroke-width:3px
    style Characters fill:#ffcc99,stroke:#333,stroke-width:2px
```

### Key Data Structures Used

| Structure | Type | Purpose in Autocomplete |
|-----------|------|------------------------|
| `parsedDocuments` | `Map<string, parseoutput>` | Main registry of parsed documents indexed by URI |
| `parseoutput.tokens` | `Array` | Sequential token array for backward searching |
| `parseoutput.tokenLines` | `number[]` | Maps line numbers to token indices |
| `FountainStructureProperties.characters` | `Map<string, number[]>` | All character names with their line appearances |
| `FountainStructureProperties.sceneNames` | `string[]` | All location names for scene heading suggestions |
| `FountainStructureProperties.titleKeys` | `string[]` | Title page keys found in the document |

**Sources:** [src/extension.ts:215](), [src/extension.ts:228-238](), [src/utils.ts:90-94]()

---

## Completion Trigger Character Matrix

The following table shows which screenplay elements are suggested based on trigger characters and cursor context:

| Trigger | Context Pattern | Completion Type | Example |
|---------|----------------|-----------------|---------|
| `\n` | After dialogue | Character names (smart ordered) | Last speaker's scene partners |
| `\n` | Empty line | Scene heading INT/EXT | `INT.`, `EXT.`, `INT./EXT.` |
| ` ` | After `INT.` or `EXT.` | Scene locations | Previously used locations |
| `-` | After location | Time of day | `DAY`, `NIGHT`, `MORNING` |
| ` ` | After character name | Character extensions | `(V.O.)`, `(O.S.)`, `(CONT'D)` |
| Start of line | Title page context | Title page keys | `Title:`, `Author:`, `Draft date:` |

**Sources:** [src/extension.ts:113]()

---

## Performance Considerations

The autocomplete system is designed to be responsive by:

1. **Caching parsed data**: The `parsedDocuments` Map maintains pre-parsed screenplay structure, avoiding re-parsing on every keystroke
2. **Incremental search**: Character name lookup searches backward only until a scene boundary is reached
3. **Token index mapping**: The `tokenLines` array provides O(1) lookup of which token corresponds to a given line
4. **Deduplication**: Location and character lists are deduplicated before presentation to avoid redundant suggestions

**Sources:** [src/extension.ts:215](), [src/utils.ts:90-118]()

---

# Page: Folding and Symbol Providers

# Folding and Symbol Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/afterwriting-parser.ts
- src/extension.ts

</details>



## Purpose and Scope

This document describes the folding range provider and document symbol provider implementations in BetterFountain. These language features enable code folding for screenplay sections and scenes, and populate VS Code's native outline view and breadcrumb navigation. For information about the outline tree view in the activity bar, see [Outline Provider](#7.1). For syntax highlighting features, see [Syntax Highlighting](#8.1).

## System Overview

The folding and symbol providers bridge VS Code's language intelligence APIs with BetterFountain's parsed document structure. Both providers consume the hierarchical `structure` array generated by the parser, which contains scenes and sections organized by depth.

```mermaid
graph TB
    subgraph "VS Code Language Features"
        FoldingAPI["languages.registerFoldingRangeProvider"]
        SymbolAPI["languages.registerDocumentSymbolProvider"]
        OutlineView["Outline View"]
        Breadcrumb["Breadcrumb Navigation"]
        Editor["Editor Folding UI"]
    end
    
    subgraph "BetterFountain Providers"
        FoldingProvider["FountainFoldingRangeProvider"]
        SymbolProvider["FountainSymbolProvider"]
    end
    
    subgraph "Data Sources"
        ParsedDocs["parsedDocuments Map"]
        Structure["screenplayProperties.structure"]
        StructToken["StructToken[]<br/>Hierarchical scenes/sections"]
    end
    
    FoldingAPI --> FoldingProvider
    SymbolAPI --> SymbolProvider
    
    FoldingProvider --> ParsedDocs
    SymbolProvider --> ParsedDocs
    
    ParsedDocs --> Structure
    Structure --> StructToken
    
    FoldingProvider --> Editor
    SymbolProvider --> OutlineView
    SymbolProvider --> Breadcrumb
```

**Sources:** [src/extension.ts:8-10](), [src/extension.ts:110-116](), [src/afterwriting-parser.ts:172-195]()

## Provider Registration

Both providers are registered during extension activation as language feature providers for the `fountain` language identifier. This registration allows VS Code to query these providers whenever folding ranges or document symbols are needed.

| Provider | Registration Location | VS Code API |
|----------|----------------------|-------------|
| `FountainFoldingRangeProvider` | [src/extension.ts:110]() | `languages.registerFoldingRangeProvider` |
| `FountainSymbolProvider` | [src/extension.ts:116]() | `languages.registerDocumentSymbolProvider` |

The registration occurs after the parsing infrastructure is initialized but before any documents are parsed, ensuring the providers are available immediately when fountain files are opened.

**Sources:** [src/extension.ts:110-116]()

## Document Structure Foundation

Both providers rely on the `StructToken` class and the `structure` array populated during parsing. The parser creates a hierarchical tree of scenes and sections that represents the document's organization.

### StructToken Schema

```mermaid
classDiagram
    class StructToken {
        +string text
        +boolean isnote
        +any id
        +any children
        +Range range
        +number level
        +boolean section
        +synopsis[] synopses
        +note[] notes
    }
    
    class screenplayProperties {
        +StructToken[] structure
        +scenes[]
        +sceneLines[]
        +sceneNames[]
        +characters Map
        +locations Map
    }
    
    class parseoutput {
        +screenplayProperties properties
        +token[] tokens
        +string scriptHtml
        +string titleHtml
    }
    
    parseoutput --> screenplayProperties
    screenplayProperties --> StructToken
    StructToken --> StructToken : children
```

**Sources:** [src/afterwriting-parser.ts:172-195]()

### Structure Population

The parser populates the `structure` array in two ways:

1. **Scene Headings** ([src/afterwriting-parser.ts:461-523]()): When a scene heading is matched, a `StructToken` is created with `section: false` and nested within the current section depth.

2. **Sections** ([src/afterwriting-parser.ts:544-564]()): When a section marker (one or more `#` characters) is matched, a `StructToken` is created with `section: true`, a `level` property indicating depth, and an empty `children` array for nesting.

The hierarchical structure is maintained by the `latestSectionOrScene` helper function, which finds the appropriate parent for new tokens based on the current depth.

**Sources:** [src/afterwriting-parser.ts:309-333](), [src/afterwriting-parser.ts:461-564]()

## Folding Range Provider

The `FountainFoldingRangeProvider` implements VS Code's `FoldingRangeProvider` interface to enable code folding for screenplay structure. Users can collapse sections and scenes to focus on specific parts of their screenplay.

### Folding Mechanism

```mermaid
sequenceDiagram
    participant Editor as "VS Code Editor"
    participant Provider as "FountainFoldingRangeProvider"
    participant Cache as "parsedDocuments Map"
    participant Structure as "structure array"
    
    Editor->>Provider: "provideFoldingRanges(document)"
    Provider->>Cache: "get(document.uri)"
    Cache-->>Provider: "parseoutput"
    Provider->>Structure: "traverse properties.structure"
    
    loop For each StructToken
        Structure-->>Provider: "StructToken with range and children"
        Provider->>Provider: "Create FoldingRange from token.range"
        
        alt Has children
            Provider->>Structure: "Recurse into children"
        end
    end
    
    Provider-->>Editor: "FoldingRange[]"
    Editor->>Editor: "Render fold icons in gutter"
```

**Sources:** [src/extension.ts:8](), [src/extension.ts:110](), [src/extension.ts:215-226]()

### Foldable Elements

The folding provider processes two types of structural elements:

| Element Type | Marker | Example | Folding Behavior |
|--------------|--------|---------|------------------|
| Section | `#`, `##`, `###`, etc. | `# ACT ONE` | Folds from section marker to the start of next section at same/higher level |
| Scene | Scene heading | `INT. OFFICE - DAY` | Folds from scene heading to the start of next scene or section |

Sections can contain nested sections and scenes, creating a multi-level folding hierarchy. The `range` property of each `StructToken` ([src/afterwriting-parser.ts:177]()) defines the start line, and the folding range extends to the next sibling or parent element.

**Sources:** [src/afterwriting-parser.ts:172-182](), [src/afterwriting-parser.ts:477-564]()

## Document Symbol Provider

The `FountainSymbolProvider` implements VS Code's `DocumentSymbolProvider` interface to populate the native outline view and breadcrumb navigation with screenplay structure.

### Symbol Generation Flow

```mermaid
graph LR
    subgraph "Symbol Provider Process"
        A["provideDocumentSymbols(document)"]
        B["Get parsedDocuments.get(uri)"]
        C["Access properties.structure"]
        D["Create DocumentSymbol<br/>for each StructToken"]
        E["Recursively process children"]
        F["Return DocumentSymbol[]"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    subgraph "DocumentSymbol Properties"
        G["name: token.text"]
        H["kind: SymbolKind.Field<br/>(sections/scenes)"]
        I["range: token.range"]
        J["children: nested symbols"]
    end
    
    D --> G
    D --> H
    D --> I
    D --> J
```

**Sources:** [src/extension.ts:10](), [src/extension.ts:116](), [src/afterwriting-parser.ts:172-195]()

### Symbol Hierarchy Mapping

The provider converts the `StructToken` hierarchy into VS Code's `DocumentSymbol` structure:

| StructToken Property | DocumentSymbol Property | Purpose |
|---------------------|------------------------|---------|
| `text` | `name` | Display text in outline |
| `range` | `range`, `selectionRange` | Position in document |
| `section` | `kind` (Field for all) | Symbol type indicator |
| `children` | `children` | Nested symbols |
| `level` | Implicit in hierarchy | Indentation level |

Unlike the outline tree view provider ([Outline Provider](#7.1)), which is a custom tree view in the activity bar, the symbol provider integrates with VS Code's native UI components. This distinction means:

1. **Native Outline View**: Appears in the standard outline panel, automatically synchronized with other language files
2. **Breadcrumb Integration**: Scene and section names appear in the breadcrumb bar above the editor
3. **Go to Symbol**: Supports `Ctrl+Shift+O` / `Cmd+Shift+O` quick navigation
4. **No Custom Filtering**: Unlike the custom outline view, visibility is controlled by VS Code settings, not extension-specific persistence

**Sources:** [src/extension.ts:116](), [src/afterwriting-parser.ts:477-564]()

### Symbol Kind Selection

Both scenes and sections use `SymbolKind.Field` as their symbol kind. While VS Code provides more specific kinds like `SymbolKind.Function` or `SymbolKind.Class`, the Field kind is semantically appropriate for screenplay structure elements that represent organizational boundaries rather than executable code.

**Sources:** Implementation inferred from standard VS Code DocumentSymbolProvider patterns

## Data Flow Architecture

Both providers follow an identical data access pattern, ensuring consistency across language features.

```mermaid
graph TB
    subgraph "Document Change Events"
        A["onDidChangeTextDocument"]
        B["onDidChangeActiveTextEditor"]
    end
    
    subgraph "Parsing Pipeline"
        C["parseDocument(document)"]
        D["afterparser.parse()"]
        E["parsedDocuments.set(uri, output)"]
    end
    
    subgraph "Structure Generation"
        F["Process sections<br/>(regex.section)"]
        G["Process scenes<br/>(regex.scene_heading)"]
        H["Build StructToken hierarchy"]
        I["properties.structure[]"]
    end
    
    subgraph "Provider Queries"
        J["FoldingRangeProvider.provideFoldingRanges()"]
        K["SymbolProvider.provideDocumentSymbols()"]
        L["parsedDocuments.get(uri)"]
        M["Access properties.structure"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> F
    D --> G
    F --> H
    G --> H
    H --> I
    D --> E
    
    J --> L
    K --> L
    L --> M
    M --> I
    
    style I fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/extension.ts:197-203](), [src/extension.ts:246-314](), [src/extension.ts:316-326](), [src/afterwriting-parser.ts:461-564]()

### Parser Integration

The structure array is populated during the main parsing pass, not as a post-processing step. As the parser encounters sections and scenes:

1. **Section Detection** ([src/afterwriting-parser.ts:544-564]()): When `regex.section` matches, a new `StructToken` is created with the section's depth level and added to either the root `structure` array or nested in the most recent parent section.

2. **Scene Detection** ([src/afterwriting-parser.ts:461-523]()): When `regex.scene_heading` matches, a `StructToken` is created and nested within the current section depth, or added to the root if no sections exist.

3. **ID Generation**: Each token receives a unique ID based on its line number and parent hierarchy (e.g., `/15` or `/10/25/47`), enabling stable references across parsing passes.

The `latestSectionOrScene` helper function ([src/afterwriting-parser.ts:309-333]()) maintains proper nesting by finding the most recent section at the appropriate depth, handling cases where intermediate section levels are skipped.

**Sources:** [src/afterwriting-parser.ts:309-333](), [src/afterwriting-parser.ts:461-564]()

## Range Calculation

Both providers rely on the `Range` objects stored in each `StructToken`. These ranges are created during parsing using VS Code's `Position` and `Range` classes.

```mermaid
graph LR
    subgraph "Range Creation During Parsing"
        A["Scene/Section matched"]
        B["new Position(line, 0)"]
        C["new Position(line, text.length)"]
        D["new Range(start, end)"]
        E["token.range = range"]
    end
    
    subgraph "Range Usage in Providers"
        F["FoldingRangeProvider"]
        G["Extract range.start.line"]
        H["Calculate end line"]
        I["new FoldingRange(start, end)"]
    end
    
    subgraph "Symbol Provider"
        J["SymbolProvider"]
        K["Use range directly"]
        L["DocumentSymbol.range"]
        M["DocumentSymbol.selectionRange"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    E --> F
    F --> G
    G --> H
    H --> I
    
    E --> J
    J --> K
    K --> L
    K --> M
```

For folding ranges, the end line must be calculated based on the next sibling element or the document end. The `StructToken.range` only covers the heading line itself, not the entire foldable region.

**Sources:** [src/afterwriting-parser.ts:177](), [src/afterwriting-parser.ts:480](), [src/afterwriting-parser.ts:553]()

## Performance Considerations

Both providers are implemented as synchronous operations that query the `parsedDocuments` cache. This design ensures:

1. **No Re-parsing**: Providers never trigger document parsing; they only read cached results from [src/extension.ts:215]()
2. **Immediate Response**: VS Code can call these providers frequently without performance impact
3. **Stale Data Handling**: If no cached data exists, providers return empty results until the next parse completes
4. **Shared Cache**: Both providers read from the same `parsedDocuments` Map, ensuring consistency

The parsing itself happens in response to document changes ([src/extension.ts:197-203]()) and active editor changes ([src/extension.ts:316-326]()), keeping the cache fresh without blocking provider queries.

**Sources:** [src/extension.ts:197-203](), [src/extension.ts:215-226](), [src/extension.ts:316-326]()

## Integration with Other Systems

The folding and symbol providers complement other navigation and structure features:

| System | Relationship | Document Reference |
|--------|-------------|-------------------|
| Outline Tree View | Custom activity bar view with visibility filters and click actions | [Outline Provider](#7.1) |
| Live Preview | Uses same structure for scroll synchronization | [Live Preview](#5.1) |
| Statistics | Analyzes scenes and sections from the same structure | [Statistics System](#6) |
| Parser | Generates the structure array consumed by providers | [Parser Implementation](#3.1) |

The symbol provider specifically enables the breadcrumb navigation bar, which displays the current scene or section path at the top of the editor. This breadcrumb is automatically synchronized as the cursor moves through the document.

**Sources:** [src/extension.ts:8-16](), [src/afterwriting-parser.ts:172-195]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- package.json
- src/configloader.ts
- src/noisetexture.png

</details>



## Purpose and Scope

The Configuration System manages all user-configurable settings for BetterFountain, including general behavior, PDF export options, and UI state persistence. This page documents how configuration is loaded from multiple sources, structured into typed objects, and consumed by various extension components.

For information about the actual configuration values and their effects on specific features, see [Configuration Reference](#9.3). For details on how configuration loading integrates with extension initialization, see [Extension Activation and Lifecycle](#2.1).

---

## Configuration Architecture Overview

The configuration system aggregates settings from three distinct sources and produces typed configuration objects consumed by all major extension components.

**Configuration Architecture Diagram**

```mermaid
graph TB
    subgraph Sources["Configuration Sources"]
        WS["vscode.workspace.getConfiguration()<br/>fountain.general<br/>fountain.pdf"]
        GS["context.globalState<br/>UI Persistence Keys"]
        TP["Title Page Metadata<br/>Font:, watermark:, etc."]
    end
    
    subgraph Loader["configloader.ts"]
        GFC["getFountainConfig()"]
        IUP["initFountainUIPersistence()"]
        CUP["changeFountainUIPersistence()"]
    end
    
    subgraph Objects["Configuration Objects"]
        FC["FountainConfig<br/>39 properties"]
        EC["ExportConfig<br/>Export-specific"]
        UP["uiPersistence<br/>4 properties"]
    end
    
    subgraph Consumers["Configuration Consumers"]
        Parser["afterwriting-parser.ts<br/>print filters"]
        PDF["pdfmaker.ts<br/>26 PDF settings"]
        Preview["Live Preview<br/>theme, texture, sync"]
        Stats["statistics.ts<br/>refresh triggers"]
        Outline["Outline Provider<br/>visibility flags"]
        Editor["Editor Behavior<br/>parenthetical helper"]
    end
    
    WS --> GFC
    GS --> IUP
    TP --> GFC
    
    GFC --> FC
    GFC --> EC
    IUP --> UP
    CUP --> GS
    CUP --> UP
    
    FC --> Parser
    FC --> PDF
    FC --> Preview
    FC --> Stats
    FC --> Editor
    UP --> Outline
```

**Sources:** [src/configloader.ts:1-127](), [package.json:114-320]()

---

## Configuration Sources

### Workspace Configuration

VS Code workspace settings provide the primary configuration source through two namespaces: `fountain.general` and `fountain.pdf`. Settings are defined in `package.json` and accessed via the VS Code API.

| Namespace | Properties | Purpose |
|-----------|-----------|---------|
| `fountain.general` | 7 settings | General extension behavior, preview options, editor helpers |
| `fountain.pdf` | 26 settings | PDF export formatting, page layout, content filters |

The `getFountainConfig()` function queries both namespaces and constructs a `FountainConfig` object:

[src/configloader.ts:83-126]()

```typescript
export var getFountainConfig = function(docuri:vscode.Uri):FountainConfig{
    var pdfConfig = vscode.workspace.getConfiguration("fountain.pdf", docuri);
    var generalConfig = vscode.workspace.getConfiguration("fountain.general", docuri);
    return {
        number_scenes_on_save: generalConfig.numberScenesOnSave,
        refresh_stats_on_save: generalConfig.refreshStatisticsOnSave,
        // ... 37 more properties
    }
}
```

**Sources:** [src/configloader.ts:83-126](), [package.json:114-320]()

### Global State Storage

UI state that should persist across VS Code sessions is stored in `context.globalState`. This storage mechanism is initialized during extension activation and provides a key-value store for UI preferences.

[src/configloader.ts:61-73]()

The `initFountainUIPersistence()` function loads all persisted keys from global state into the `uiPersistence` object and registers them as VS Code context keys for use in `when` clauses.

**Sources:** [src/configloader.ts:61-73]()

### Title Page Metadata

Title page metadata embedded in Fountain documents can override certain configuration values like fonts and watermarks. This is referenced in the architecture diagrams but the parsing logic is handled by the parser component.

**Sources:** Architecture diagrams

---

## Configuration Objects

### FountainConfig Class

The primary configuration object containing 39 properties divided between general settings (8) and PDF settings (31).

**FountainConfig Properties Structure**

```mermaid
graph LR
    subgraph FC["FountainConfig"]
        subgraph General["General Settings (8)"]
            G1["refresh_stats_on_save: boolean"]
            G2["refresh_pdfpreview_on_save: boolean"]
            G3["number_scenes_on_save: boolean"]
            G4["synchronized_markup_and_preview: boolean"]
            G5["preview_theme: string"]
            G6["preview_texture: boolean"]
            G7["parenthetical_newline_helper: boolean"]
        end
        
        subgraph PDF["PDF Settings (31)"]
            P1["embolden_scene_headers: boolean"]
            P2["show_page_numbers: boolean"]
            P3["print_profile: string"]
            P4["print_title_page: boolean"]
            P5["print_sections: boolean"]
            P6["print_synopsis: boolean"]
            P7["print_actions: boolean"]
            P8["print_dialogues: boolean"]
            P9["print_notes: boolean"]
            P10["scenes_numbers: string"]
            P11["print_watermark: string"]
            P12["...21 more PDF properties"]
        end
    end
```

[src/configloader.ts:3-40]()

| Category | Properties | Purpose |
|----------|-----------|---------|
| Save Triggers | `refresh_stats_on_save`, `refresh_pdfpreview_on_save`, `number_scenes_on_save` | Control automatic actions on document save |
| Preview | `preview_theme`, `preview_texture`, `synchronized_markup_and_preview` | Live preview appearance and behavior |
| PDF Formatting | `embolden_scene_headers`, `show_page_numbers`, `print_profile` | PDF visual formatting |
| Content Filters | `print_sections`, `print_synopsis`, `print_actions`, `print_dialogues`, `print_notes` | Control what appears in PDF |
| Layout | `double_space_between_scenes`, `each_scene_on_new_page`, `split_dialogue` | Page layout rules |
| Numbering | `scenes_numbers`, `number_sections`, `print_dialogue_numbers` | Numbering systems |
| Text Elements | `print_header`, `print_footer`, `print_watermark` | Header/footer/watermark content |
| Continuations | `text_more`, `text_contd`, `text_scene_continued`, `scene_continuation_top`, `scene_continuation_bottom` | Page break continuation text |
| Editor | `parenthetical_newline_helper` | Editor typing assistance |

**Sources:** [src/configloader.ts:3-40]()

### ExportConfig Class

Specialized configuration for export operations with character highlighting and change tracking.

[src/configloader.ts:42-45]()

```typescript
export class ExportConfig {
    highlighted_characters: Array<String>;
    highlighted_changes: { lines: Array<number>, highlightColor: Array<number> };
}
```

This configuration is used by the PDF export commands for specialized output modes (e.g., `fountain.exportpdfcustom`, `fountain.exportpdfchanges`).

**Sources:** [src/configloader.ts:42-45](), [package.json:366-373]()

### FountainUIPersistence Type

UI state persistence object with 4 boolean flags controlling outline visibility.

[src/configloader.ts:47-59]()

```typescript
export type FountainUIPersistence = {
    [key: string]: any,
    outline_visibleSynopses:boolean,
    outline_visibleNotes:boolean
    outline_visibleSections:boolean;
    outline_visibleScenes:boolean;
}
```

Default values are set at module initialization:

| Property | Default | Purpose |
|----------|---------|---------|
| `outline_visibleSynopses` | `true` | Show synopsis items in outline |
| `outline_visibleNotes` | `true` | Show notes in outline |
| `outline_visibleSections` | `true` | Show section headings in outline |
| `outline_visibleScenes` | `true` | Show scene headings in outline |

**Sources:** [src/configloader.ts:47-59]()

---

## Configuration Loading Process

**Configuration Loading Flow**

```mermaid
sequenceDiagram
    participant Ext as "extension.ts<br/>activate()"
    participant CL as "configloader.ts"
    participant VSC as "vscode.workspace<br/>.getConfiguration()"
    participant GS as "context.globalState"
    participant Ctx as "VS Code Context Keys"
    
    Note over Ext,Ctx: Extension Activation Phase
    Ext->>CL: initFountainUIPersistence(context)
    CL->>GS: globalState.keys()
    GS-->>CL: Array of keys
    loop Each persisted key
        CL->>GS: globalState.get(key)
        GS-->>CL: value
        CL->>CL: uiPersistence[key] = value
    end
    loop Each uiPersistence property
        CL->>Ctx: executeCommand('setContext',<br/>'fountain.uipersistence.'+key, value)
    end
    
    Note over Ext,Ctx: Configuration Access Phase
    Ext->>CL: getFountainConfig(docuri)
    CL->>VSC: getConfiguration("fountain.pdf", docuri)
    VSC-->>CL: pdfConfig
    CL->>VSC: getConfiguration("fountain.general", docuri)
    VSC-->>CL: generalConfig
    CL->>CL: Construct FountainConfig
    CL-->>Ext: FountainConfig object
    
    Note over Ext,Ctx: UI State Update Phase
    Ext->>CL: changeFountainUIPersistence(key, value)
    CL->>GS: globalState.update(key, value)
    CL->>CL: uiPersistence[key] = value
    CL->>Ctx: executeCommand('setContext',<br/>'fountain.uipersistence.'+key, value)
```

**Sources:** [src/configloader.ts:62-81](), [src/configloader.ts:83-126]()

### Initialization

The `initFountainUIPersistence()` function is called during extension activation to restore UI state from previous sessions:

1. Retrieves all keys from `context.globalState`
2. Loads each value into the `uiPersistence` object
3. Registers each property as a VS Code context key using `setContext` commands

Context keys enable conditional visibility in `package.json` `when` clauses.

**Sources:** [src/configloader.ts:62-73]()

### Configuration Access

Components access configuration by calling `getFountainConfig(docuri)`, which:

1. Accepts an optional document URI (defaults to active editor)
2. Queries `fountain.pdf` configuration namespace
3. Queries `fountain.general` configuration namespace  
4. Maps VS Code setting names (camelCase) to `FountainConfig` properties (snake_case)
5. Returns a fully populated `FountainConfig` object

**Sources:** [src/configloader.ts:83-126]()

### State Updates

UI state changes are persisted through `changeFountainUIPersistence()`:

[src/configloader.ts:75-81]()

```typescript
export var changeFountainUIPersistence = function(
    key:"outline_visibleSynopses"|"outline_visibleNotes"|"outline_visibleSections"|"outline_visibleScenes", 
    value:any
){
    if(extensionContext){
        extensionContext.globalState.update(key, value);
        uiPersistence[key] = value;
        vscode.commands.executeCommand('setContext', 'fountain.uipersistence.'+key, value);
    }
}
```

This function performs three actions atomically:
1. Updates the persistent global state storage
2. Updates the in-memory `uiPersistence` object
3. Updates the VS Code context key for UI reactivity

**Sources:** [src/configloader.ts:75-81]()

---

## Configuration Consumption Patterns

### Direct Property Access

Most consumers directly access `FountainConfig` properties after calling `getFountainConfig()`:

```typescript
const config = getFountainConfig(documentUri);
if (config.embolden_scene_headers) {
    // Apply bold formatting
}
```

### Save-Triggered Actions

Three boolean properties control automatic actions on document save:

| Property | Triggers | Handler |
|----------|----------|---------|
| `refresh_stats_on_save` | Statistics recalculation | `statistics.ts` |
| `refresh_pdfpreview_on_save` | PDF preview regeneration | PDF preview system |
| `number_scenes_on_save` | Scene renumbering | Scene numbering utility |

These are checked in the `onWillSaveTextDocument` event handler.

**Sources:** [package.json:119-133]()

### Print Filters

The parser and PDF generator respect content filter flags:

| Property | Filters |
|----------|---------|
| `print_actions` | Action blocks |
| `print_headers` | Scene headers |
| `print_dialogues` | Dialogue |
| `print_sections` | Section headings (#) |
| `print_synopsis` | Synopsis lines (=) |
| `print_notes` | Notes ([[text]]) |

These enable generating partial documents or focusing on specific screenplay elements.

**Sources:** [package.json:218-247]()

### UI Context Integration

The `uiPersistence` object is synchronized with VS Code context keys, enabling declarative UI control in `package.json`:

```json
{
    "when": "fountain.uipersistence.outline_visibleScenes"
}
```

This pattern allows menu items and commands to show/hide based on persisted UI state without manual DOM manipulation.

**Sources:** [src/configloader.ts:71-72](), [src/configloader.ts:79]()

---

## Configuration Schema Definition

The configuration schema is defined in `package.json` under the `contributes.configuration` array. Each setting includes:

- `type`: JSON schema type
- `default`: Default value
- `description`: User-facing documentation
- `enum`: Valid values for enumerated types
- `markdownDescription`: Rich formatted description with links

**General Settings Schema Structure**

[package.json:115-159]()

Example setting definition:
```json
{
    "fountain.general.previewTheme": {
        "type": "string",
        "enum": ["vscode", "paper"],
        "description": "The theme to be used in the live preview",
        "default": "vscode"
    }
}
```

**PDF Settings Schema Structure**

[package.json:161-320]()

PDF settings use more complex types including:
- Boolean flags for formatting options
- String enums for layout choices (`a4`, `usletter`)
- String enums for positioning (`none`, `left`, `right`, `both`)
- Free-form strings for custom text (`textMORE`, `textCONTD`)

**Sources:** [package.json:114-320]()

---

## Configuration Change Handling

### Configuration Change Events

VS Code fires `onDidChangeConfiguration` events when settings are modified. The extension can register handlers to respond to configuration changes:

```typescript
vscode.workspace.onDidChangeConfiguration(event => {
    if (event.affectsConfiguration('fountain')) {
        // Reload configuration and update state
    }
});
```

This mechanism allows dynamic reconfiguration without restarting VS Code.

**Sources:** Architecture diagrams

### Hot Reload Behavior

Different configuration changes trigger different reload behaviors:

| Configuration Type | Reload Behavior |
|-------------------|-----------------|
| PDF settings | Affects next PDF generation only |
| Preview settings | Requires preview panel refresh |
| Editor helpers | Takes effect immediately |
| Save triggers | Takes effect on next save |
| UI persistence | Updates immediately via context keys |

**Sources:** Architecture diagrams

---

## Configuration Storage Locations

### Workspace Settings

User settings are stored in `.vscode/settings.json` within the workspace or in user-level settings:

```json
{
    "fountain.general.previewTheme": "paper",
    "fountain.pdf.printProfile": "usletter",
    "fountain.pdf.showPageNumbers": true
}
```

### Global State

UI persistence is stored in VS Code's global state, which is extension-specific and workspace-independent. The storage location varies by platform:

- **Windows**: `%APPDATA%\Code\User\globalStorage\piersdeseilligny.betterfountain`
- **macOS**: `~/Library/Application Support/Code/User/globalStorage/piersdeseilligny.betterfountain`  
- **Linux**: `~/.config/Code/User/globalStorage/piersdeseilligny.betterfountain`

**Sources:** [src/configloader.ts:61-81]()

---

## Summary

The BetterFountain configuration system provides a three-tier architecture:

1. **Schema Definition** in `package.json` declares 33 user-facing settings
2. **Configuration Loader** (`configloader.ts`) aggregates settings from workspace configuration and global state
3. **Typed Objects** (`FountainConfig`, `ExportConfig`, `FountainUIPersistence`) provide type-safe access to settings

This architecture enables:
- Centralized configuration management
- Type-safe configuration access  
- Persistent UI state across sessions
- Context-aware setting defaults
- Dynamic reconfiguration without restarts

For detailed information about specific configuration properties and their effects, see [Configuration Reference](#9.3). For information about how UI state is managed by individual providers, see [UI Persistence](#9.2).

**Sources:** [src/configloader.ts:1-127](), [package.json:114-320]()

---

# Page: Configuration Loading

# Configuration Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/configloader.ts
- src/noisetexture.png

</details>



## Purpose and Scope

This document explains how the BetterFountain extension loads and manages configuration settings from multiple sources. It covers the `configloader.ts` module, which aggregates settings from VS Code workspace configuration and global state storage to produce unified configuration objects consumed by all extension subsystems.

For information about specific configuration properties and their effects on extension behavior, see [Configuration Reference](#9.3). For UI state persistence mechanisms, see [UI Persistence](#9.2).

**Sources:** [src/configloader.ts:1-127]()

---

## Configuration Architecture Overview

The configuration system operates as a central aggregation point that collects settings from multiple sources and distributes them to consumers throughout the extension.

### Configuration Loading Architecture

```mermaid
graph TB
    subgraph "Configuration Sources"
        WSConfig["vscode.workspace.getConfiguration<br/>(settings.json)"]
        GlobalState["extensionContext.globalState<br/>(UI persistence)"]
    end
    
    subgraph "Configuration Loader (configloader.ts)"
        GetConfig["getFountainConfig()"]
        InitPersist["initFountainUIPersistence()"]
        ChangePersist["changeFountainUIPersistence()"]
    end
    
    subgraph "Configuration Objects"
        FountainCfg["FountainConfig<br/>(36 properties)"]
        ExportCfg["ExportConfig<br/>(highlighting)"]
        UIPersist["uiPersistence<br/>(4 visibility flags)"]
    end
    
    subgraph "Consumers"
        Parser["Parser<br/>(print filters)"]
        PDF["PDF Generator<br/>(26 PDF settings)"]
        Preview["Live Preview<br/>(theme, texture)"]
        Outline["Outline Provider<br/>(visibility)"]
        Stats["Statistics<br/>(refresh settings)"]
    end
    
    WSConfig -->|"fountain.pdf.*<br/>fountain.general.*"| GetConfig
    GlobalState -->|"outline_visible*"| InitPersist
    
    GetConfig --> FountainCfg
    InitPersist --> UIPersist
    ChangePersist --> UIPersist
    ChangePersist --> GlobalState
    
    FountainCfg --> Parser
    FountainCfg --> PDF
    FountainCfg --> Preview
    FountainCfg --> Stats
    ExportCfg --> PDF
    UIPersist --> Outline
```

**Sources:** [src/configloader.ts:1-127]()

---

## Configuration Data Structures

The configuration system defines three primary data structures that organize settings into logical groups.

### FountainConfig Class

The `FountainConfig` class contains 36 properties divided between general settings and PDF-specific settings.

| Property Category | Property Examples | Purpose |
|------------------|-------------------|---------|
| **Save Triggers** | `refresh_stats_on_save`<br/>`refresh_pdfpreview_on_save`<br/>`number_scenes_on_save` | Control automatic actions on document save |
| **PDF Formatting** | `embolden_scene_headers`<br/>`show_page_numbers`<br/>`print_profile` | Control PDF appearance and layout |
| **Print Filters** | `print_actions`<br/>`print_dialogues`<br/>`print_notes` | Control which elements appear in output |
| **Preview Settings** | `preview_theme`<br/>`preview_texture`<br/>`synchronized_markup_and_preview` | Control live preview behavior |
| **Text Customization** | `text_more`<br/>`text_contd`<br/>`text_scene_continued` | Customize continuation text |

**Sources:** [src/configloader.ts:3-40]()

### ExportConfig Class

The `ExportConfig` class handles export-specific highlighting settings:

```typescript
export class ExportConfig {
    highlighted_characters: Array<String>;
    highlighted_changes: { lines: Array<number>, highlightColor: Array<number> };
}
```

**Sources:** [src/configloader.ts:42-45]()

### FountainUIPersistence Type

The `FountainUIPersistence` type manages UI state that persists across sessions:

```typescript
export type FountainUIPersistence = {
    [key: string]: any,
    outline_visibleSynopses:boolean,
    outline_visibleNotes:boolean
    outline_visibleSections:boolean;
    outline_visibleScenes:boolean;
}
```

The global `uiPersistence` instance is initialized with default values (all visibility flags set to `true`).

**Sources:** [src/configloader.ts:47-59]()

---

## Configuration Loading Process

### Main Loading Function: getFountainConfig()

The `getFountainConfig()` function is the primary entry point for retrieving configuration settings. It aggregates settings from VS Code's workspace configuration API.

```mermaid
sequenceDiagram
    participant Consumer as "Consumer<br/>(Parser, PDF, etc)"
    participant Loader as "getFountainConfig()"
    participant WSConfig as "vscode.workspace"
    
    Consumer->>Loader: "getFountainConfig(docuri?)"
    
    alt docuri not provided
        Loader->>Loader: "Use activeTextEditor.document.uri"
    end
    
    Loader->>WSConfig: "getConfiguration('fountain.pdf', docuri)"
    WSConfig-->>Loader: "pdfConfig"
    
    Loader->>WSConfig: "getConfiguration('fountain.general', docuri)"
    WSConfig-->>Loader: "generalConfig"
    
    Loader->>Loader: "Map configuration properties<br/>to FountainConfig object"
    
    Loader-->>Consumer: "FountainConfig instance"
```

**Sources:** [src/configloader.ts:83-126]()

### Configuration Scope Resolution

The function accepts an optional `docuri` parameter that determines the configuration scope:

1. **Explicit URI**: If provided, settings are scoped to that document's workspace folder
2. **Active Editor**: If not provided, uses `vscode.window.activeTextEditor.document.uri`
3. **Workspace-level**: VS Code resolves folder-specific vs. global settings automatically

**Sources:** [src/configloader.ts:84-86]()

### Property Mapping

The function maps VS Code configuration properties (camelCase) to `FountainConfig` properties (snake_case):

```mermaid
graph LR
    subgraph "fountain.general.*"
        G1["numberScenesOnSave"]
        G2["refreshStatisticsOnSave"]
        G3["previewTheme"]
        G4["parentheticalNewLineHelper"]
    end
    
    subgraph "fountain.pdf.*"
        P1["emboldenSceneHeaders"]
        P2["showPageNumbers"]
        P3["printTitlePage"]
        P4["watermark"]
    end
    
    subgraph "FountainConfig"
        F1["number_scenes_on_save"]
        F2["refresh_stats_on_save"]
        F3["preview_theme"]
        F4["parenthetical_newline_helper"]
        F5["embolden_scene_headers"]
        F6["show_page_numbers"]
        F7["print_title_page"]
        F8["print_watermark"]
    end
    
    G1 --> F1
    G2 --> F2
    G3 --> F3
    G4 --> F4
    P1 --> F5
    P2 --> F6
    P3 --> F7
    P4 --> F8
```

**Sources:** [src/configloader.ts:88-125]()

---

## UI Persistence System

The UI persistence system manages user interface state that should survive VS Code restarts, separate from document-specific settings.

### Initialization: initFountainUIPersistence()

This function must be called during extension activation to restore persisted UI state from VS Code's global state storage.

```mermaid
flowchart TD
    Start["initFountainUIPersistence(context)"]
    
    Start --> StoreContext["Store extensionContext reference"]
    StoreContext --> IterateKeys["Iterate context.globalState.keys()"]
    
    IterateKeys --> CheckValue{"Value != undefined?"}
    CheckValue -->|Yes| UpdateLocal["uiPersistence[key] = value"]
    CheckValue -->|No| Skip["Skip"]
    
    UpdateLocal --> NextKey
    Skip --> NextKey["Next key"]
    
    NextKey --> SetContext["For each uiPersistence key:<br/>executeCommand('setContext',<br/>'fountain.uipersistence.' + key, value)"]
    
    SetContext --> End["Complete"]
```

The `setContext` commands enable VS Code's `when` clauses in `package.json` to reference these values for conditional UI visibility.

**Sources:** [src/configloader.ts:62-73]()

### Update: changeFountainUIPersistence()

This function updates a single UI persistence value and synchronizes it with global state:

1. **Persist to Storage**: Updates `extensionContext.globalState`
2. **Update Local Cache**: Updates the `uiPersistence` object
3. **Update Context**: Executes `setContext` command for VS Code integration

The function signature restricts keys to the four defined outline visibility properties:

```typescript
changeFountainUIPersistence(
    key: "outline_visibleSynopses" | "outline_visibleNotes" | 
         "outline_visibleSections" | "outline_visibleScenes", 
    value: any
)
```

**Sources:** [src/configloader.ts:75-81]()

### UI Persistence Data Flow

```mermaid
sequenceDiagram
    participant User as "User<br/>(Outline Toggle)"
    participant Ext as "Extension"
    participant Change as "changeFountainUIPersistence()"
    participant State as "globalState"
    participant VSCode as "VS Code Context"
    
    User->>Ext: "Toggle outline visibility"
    Ext->>Change: "changeFountainUIPersistence(<br/>'outline_visibleScenes', false)"
    
    Change->>State: "globalState.update(key, value)"
    Change->>Change: "uiPersistence[key] = value"
    Change->>VSCode: "executeCommand('setContext',<br/>'fountain.uipersistence.outline_visibleScenes',<br/>false)"
    
    VSCode-->>VSCode: "Update 'when' clause contexts"
    Change-->>Ext: "Complete"
    Ext-->>User: "UI updates"
```

**Sources:** [src/configloader.ts:75-81]()

---

## Configuration vs. UI Persistence

The system maintains a clear distinction between two types of settings:

| Aspect | Configuration (FountainConfig) | UI Persistence (FountainUIPersistence) |
|--------|-------------------------------|----------------------------------------|
| **Source** | Workspace `settings.json` | Global state storage |
| **Scope** | Workspace/folder-specific | Global across all workspaces |
| **Loading** | `getFountainConfig()` called on-demand | `initFountainUIPersistence()` called once at activation |
| **Updates** | User edits `settings.json` | User interacts with UI, triggers `changeFountainUIPersistence()` |
| **VS Code Integration** | Standard configuration contribution | Custom context variables via `setContext` |
| **Purpose** | Document processing behavior | UI element visibility |

**Sources:** [src/configloader.ts:1-127]()

---

## Configuration Consumer Integration

### Code Entity Reference

The following table maps configuration properties to their primary consumers in the codebase:

| Consumer System | Configuration Properties | Purpose |
|----------------|-------------------------|---------|
| **Parser** | `print_actions`<br/>`print_dialogues`<br/>`print_notes`<br/>`print_headers` | Filter elements during parsing |
| **PDF Generator** | `embolden_scene_headers`<br/>`show_page_numbers`<br/>`print_profile`<br/>`print_watermark`<br/>`split_dialogue`<br/>`double_space_between_scenes`<br/>(26 total PDF properties) | Control PDF layout and formatting |
| **Live Preview** | `preview_theme`<br/>`preview_texture`<br/>`synchronized_markup_and_preview` | Control HTML preview appearance |
| **Statistics** | `refresh_stats_on_save` | Trigger automatic statistics refresh |
| **Outline Provider** | `outline_visibleSynopses`<br/>`outline_visibleNotes`<br/>`outline_visibleSections`<br/>`outline_visibleScenes` | Control tree view visibility |
| **Event Handlers** | `number_scenes_on_save`<br/>`refresh_pdfpreview_on_save` | Trigger automatic actions on save |

For detailed information on how each consumer uses configuration, see:
- Parser: [Parser Implementation](#3.1)
- PDF Generator: [PDF Configuration Options](#4.2)
- Live Preview: [Live Preview](#5.1)
- Statistics: [Statistics System](#6)
- Outline Provider: [Outline Provider](#7.1)

**Sources:** [src/configloader.ts:1-127]()

---

## Extension Context Dependency

The UI persistence system requires the VS Code `ExtensionContext` to access global state storage. The module maintains a private `extensionContext` variable that must be initialized during extension activation:

```typescript
let extensionContext: vscode.ExtensionContext = undefined;
```

The extension's `activate()` function must call `initFountainUIPersistence(context)` to establish this reference before any UI persistence operations can occur.

**Sources:** [src/configloader.ts:61-73]()

---

## Summary

The configuration loading system provides:

1. **Unified Configuration API**: Single `getFountainConfig()` function aggregates all settings
2. **Workspace-Scoped Settings**: Respects VS Code's configuration hierarchy (user/workspace/folder)
3. **Persistent UI State**: Separate system for UI preferences that survive restarts
4. **Type Safety**: Strongly-typed configuration objects (FountainConfig, ExportConfig, FountainUIPersistence)
5. **VS Code Integration**: Leverages native configuration API and context system
6. **Property Mapping**: Translates VS Code's camelCase properties to extension's snake_case convention

**Sources:** [src/configloader.ts:1-127]()

---

# Page: UI Persistence

# UI Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/configloader.ts
- src/noisetexture.png
- src/providers/Outline.ts

</details>



## Purpose and Scope

This document details the UI Persistence system in BetterFountain, which maintains user interface state across VS Code sessions. The system primarily manages visibility settings for outline tree view elements (scenes, sections, notes, and synopses) using VS Code's global state storage mechanism.

For general configuration settings, see [Configuration Loading](#9.1). For the outline provider implementation that consumes these settings, see [Outline Provider](#7.1).

## Overview

The UI Persistence system provides a mechanism to save and restore user preferences for UI element visibility. Unlike workspace-specific settings defined in `settings.json`, these preferences are stored in VS Code's extension global state and persist across all workspaces. The system currently focuses on controlling which types of items appear in the Fountain outline tree view.

**Sources:** [src/configloader.ts:47-81]()

## Data Structure

### FountainUIPersistence Type

The `FountainUIPersistence` type defines the schema for persisted UI state:

```mermaid
classDiagram
    class FountainUIPersistence {
        +outline_visibleSynopses: boolean
        +outline_visibleNotes: boolean
        +outline_visibleSections: boolean
        +outline_visibleScenes: boolean
        +[key: string]: any
    }
    
    note for FountainUIPersistence "Allows arbitrary additional properties via index signature"
```

**Properties:**

| Property | Type | Default | Purpose |
|----------|------|---------|---------|
| `outline_visibleSynopses` | `boolean` | `true` | Controls synopsis display in outline |
| `outline_visibleNotes` | `boolean` | `true` | Controls note display in outline |
| `outline_visibleSections` | `boolean` | `true` | Controls section header display in outline |
| `outline_visibleScenes` | `boolean` | `true` | Controls scene display in outline |

The index signature `[key: string]: any` allows the system to store arbitrary additional properties for future extensibility.

**Sources:** [src/configloader.ts:47-53]()

### Runtime State Object

The module maintains a singleton `uiPersistence` object initialized with default values:

```mermaid
graph LR
    ModuleScope["Module Scope"]
    uiPersistence["uiPersistence object<br/>(Runtime State)"]
    Defaults["Default Values:<br/>all true"]
    
    ModuleScope --> uiPersistence
    Defaults --> uiPersistence
```

**Sources:** [src/configloader.ts:54-59]()

## Initialization Flow

### initFountainUIPersistence Function

The `initFountainUIPersistence` function loads persisted state from VS Code's global storage during extension activation:

```mermaid
sequenceDiagram
    participant Ext as extension.ts activate()
    participant Init as initFountainUIPersistence()
    participant GlobalState as context.globalState
    participant uiPersistence as uiPersistence object
    participant VSCode as vscode.commands
    
    Ext->>Init: Call with ExtensionContext
    Init->>Init: Store context reference
    Init->>GlobalState: keys()
    GlobalState-->>Init: Array of stored keys
    
    loop For each key
        Init->>GlobalState: get(key)
        GlobalState-->>Init: value
        Init->>uiPersistence: Set uiPersistence[key] = value
    end
    
    loop For each key in uiPersistence
        Init->>VSCode: executeCommand('setContext', 'fountain.uipersistence.'+key, value)
    end
```

**Process Steps:**

1. **Store Context Reference**: Saves the `ExtensionContext` for later use in update operations [src/configloader.ts:63]()
2. **Load from Global State**: Iterates through all keys in `context.globalState` [src/configloader.ts:64]()
3. **Merge with Defaults**: Only overwrites default values if a stored value exists [src/configloader.ts:65-68]()
4. **Set Context Keys**: Registers each property as a VS Code context key prefixed with `fountain.uipersistence.` [src/configloader.ts:70-72]()

**Sources:** [src/configloader.ts:62-73]()

## Update and Save Flow

### changeFountainUIPersistence Function

The `changeFountainUIPersistence` function handles runtime updates to UI persistence state:

```mermaid
sequenceDiagram
    participant User as User Action
    participant Cmd as Command/Webview
    participant Change as changeFountainUIPersistence()
    participant GlobalState as context.globalState
    participant uiPersistence as uiPersistence object
    participant VSCode as vscode.commands
    
    User->>Cmd: Toggle visibility
    Cmd->>Change: Call with (key, value)
    
    alt extensionContext exists
        Change->>GlobalState: update(key, value)
        Change->>uiPersistence: Set uiPersistence[key] = value
        Change->>VSCode: executeCommand('setContext', 'fountain.uipersistence.'+key, value)
    end
```

**Function Signature:**

```typescript
changeFountainUIPersistence(
    key: "outline_visibleSynopses" | "outline_visibleNotes" | "outline_visibleSections" | "outline_visibleScenes",
    value: any
)
```

**Type Safety:** The function accepts only the four defined outline visibility properties as keys, preventing typos and invalid updates.

**Three-Way Update:** Each call performs three synchronized operations:
1. **Persist to disk**: `extensionContext.globalState.update(key, value)` [src/configloader.ts:77]()
2. **Update runtime state**: `uiPersistence[key] = value` [src/configloader.ts:78]()
3. **Sync VS Code context**: `vscode.commands.executeCommand('setContext', ...)` [src/configloader.ts:79]()

**Sources:** [src/configloader.ts:75-81]()

## VS Code Context Integration

### Context Keys

The UI Persistence system integrates with VS Code's `when` clause system by setting context keys:

```mermaid
graph TB
    uiPersistence["uiPersistence State"]
    
    Context1["fountain.uipersistence.outline_visibleSynopses"]
    Context2["fountain.uipersistence.outline_visibleNotes"]
    Context3["fountain.uipersistence.outline_visibleSections"]
    Context4["fountain.uipersistence.outline_visibleScenes"]
    
    PackageJSON["package.json<br/>Command definitions"]
    MenuItems["View Menu Items"]
    
    uiPersistence --> Context1
    uiPersistence --> Context2
    uiPersistence --> Context3
    uiPersistence --> Context4
    
    Context1 --> PackageJSON
    Context2 --> PackageJSON
    Context3 --> PackageJSON
    Context4 --> PackageJSON
    
    PackageJSON --> MenuItems
```

**Context Key Format:** `fountain.uipersistence.<propertyName>`

These context keys enable:
- Command visibility in the command palette
- Menu item checked/unchecked states
- Conditional UI rendering in `package.json` contributions

**Sources:** [src/configloader.ts:71-72,79]()

## Consumer: Outline Provider

The `FountainOutlineTreeDataProvider` is the primary consumer of UI Persistence state, using the visibility flags to filter tree items:

```mermaid
graph TB
    ParsedDoc["activeParsedDocument()<br/>Structure Tokens"]
    buildTree["buildTree() function"]
    makeTreeItem["makeTreeItem() function"]
    
    uiPersistence["config.uiPersistence"]
    
    Check1{"outline_visibleNotes?"}
    Check2{"outline_visibleSections?"}
    Check3{"outline_visibleScenes?"}
    Check4{"outline_visibleSynopses?"}
    
    Include["Include in Tree"]
    Exclude["Return undefined"]
    Passthrough["Passthrough Mode:<br/>Add children to parent"]
    
    ParsedDoc --> buildTree
    buildTree --> makeTreeItem
    
    makeTreeItem --> Check1
    makeTreeItem --> Check2
    makeTreeItem --> Check3
    
    uiPersistence --> Check1
    uiPersistence --> Check2
    uiPersistence --> Check3
    uiPersistence --> Check4
    
    Check1 -->|false| Exclude
    Check1 -->|true| Include
    
    Check2 -->|false| Passthrough
    Check2 -->|true| Include
    
    Check3 -->|false| Passthrough
    Check3 -->|true| Include
    
    Check4 -->|false| Exclude
    Check4 -->|true| Include
```

### Visibility Check Locations

**Note Visibility:**
- Checked when creating `NoteTreeItem` instances [src/providers/Outline.ts:66]()
- If false, returns `undefined` to exclude the note [src/providers/Outline.ts:69]()
- Also checked when processing token notes [src/providers/Outline.ts:87]()

**Section Visibility:**
- Checked to determine passthrough mode [src/providers/Outline.ts:73]()
- When false, section's children are added directly to parent [src/providers/Outline.ts:78-79]()
- Affects note and synopsis placement [src/providers/Outline.ts:88,96]()

**Scene Visibility:**
- Checked alongside section visibility for passthrough mode [src/providers/Outline.ts:73]()
- When false, scene's children are promoted to parent level [src/providers/Outline.ts:78-79]()

**Synopsis Visibility:**
- Checked when processing token synopses [src/providers/Outline.ts:95]()
- Controls whether `SynopsisTreeItem` instances are created

**Sources:** [src/providers/Outline.ts:66-103]()

### Passthrough Mode

When sections or scenes are hidden, the outline provider enters "passthrough mode":

```mermaid
graph LR
    Token["Structure Token"]
    
    Check{"Visible?"}
    Normal["Create TreeItem<br/>Add children to item"]
    Pass["Skip TreeItem<br/>Add children to parent"]
    
    Token --> Check
    Check -->|true| Normal
    Check -->|false| Pass
```

This ensures that hiding sections or scenes doesn't hide their nested content—it simply flattens the hierarchy.

**Sources:** [src/providers/Outline.ts:73,78-82,110-117]()

## System Integration

### Complete Data Flow

```mermaid
sequenceDiagram
    participant User
    participant Extension
    participant GlobalState as VS Code GlobalState
    participant uiPersistence as uiPersistence Object
    participant Context as VS Code Context
    participant Outline as Outline Provider
    
    Note over Extension,GlobalState: Extension Activation
    Extension->>GlobalState: Load keys
    GlobalState-->>Extension: Persisted values
    Extension->>uiPersistence: Initialize with stored + defaults
    Extension->>Context: Set all context keys
    
    Note over User,Outline: Runtime Usage
    Outline->>uiPersistence: Read visibility flags
    uiPersistence-->>Outline: Boolean values
    Outline->>Outline: Filter tree items
    
    Note over User,Context: User Changes Setting
    User->>Extension: Toggle command
    Extension->>GlobalState: update(key, value)
    Extension->>uiPersistence: Update runtime value
    Extension->>Context: Set context key
    Extension->>Outline: Trigger tree refresh
```

**Sources:** [src/configloader.ts:62-81](), [src/providers/Outline.ts:33-36,66-103]()

## Storage Location

UI Persistence data is stored in VS Code's global state, which resides in:
- **Windows**: `%APPDATA%\Code\User\globalStorage\<publisher>.<extensionId>\`
- **macOS**: `~/Library/Application Support/Code/User/globalStorage/<publisher>.<extensionId>/`
- **Linux**: `~/.config/Code/User/globalStorage/<publisher>.<extensionId>/`

This storage is separate from workspace settings and persists across:
- VS Code restarts
- Workspace changes
- Extension updates (unless explicitly cleared)

**Sources:** [src/configloader.ts:64-68,77]()

## Extension Points

The system is designed for extensibility:

1. **Index Signature**: The `[key: string]: any` signature allows adding new properties without type changes [src/configloader.ts:48]()
2. **Iteration Support**: Both initialization and context-setting iterate over all properties, automatically handling new additions [src/configloader.ts:64-72]()
3. **Type-Safe Updates**: The `changeFountainUIPersistence` function currently restricts keys to the four outline properties but can be expanded with union types

**Sources:** [src/configloader.ts:47-81]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- package.json
- src/configloader.ts
- src/noisetexture.png

</details>



This page provides a complete reference of all configuration properties available in the BetterFountain extension, including their types, default values, and effects on system behavior. For information about how configuration is loaded and processed, see [Configuration Loading](#9.1). For UI-specific persistence settings, see [UI Persistence](#9.2).

## Overview

The BetterFountain extension exposes two configuration namespaces:
- `fountain.general`: General editor behavior and preview settings (8 properties)
- `fountain.pdf`: PDF export and formatting options (28 properties)

These settings are aggregated into the `FountainConfig` class at runtime and consumed by various system components including the parser, PDF generator, preview systems, and statistics calculator.

**Sources:** [src/configloader.ts:3-40](), [package.json:114-320]()

## Configuration Structure

The following diagram maps configuration namespaces to the `FountainConfig` class structure:

```mermaid
graph TB
    subgraph "VS Code Configuration"
        GeneralNS["fountain.general.*<br/>8 settings"]
        PdfNS["fountain.pdf.*<br/>28 settings"]
    end
    
    subgraph "FountainConfig Class"
        direction TB
        GeneralProps["General Properties<br/>• refresh_stats_on_save<br/>• refresh_pdfpreview_on_save<br/>• number_scenes_on_save<br/>• synchronized_markup_and_preview<br/>• parenthetical_newline_helper<br/>• preview_theme<br/>• preview_texture"]
        
        PdfProps["PDF Properties<br/>• embolden_scene_headers<br/>• embolden_character_names<br/>• show_page_numbers<br/>• split_dialogue<br/>• print_title_page<br/>• print_profile<br/>• double_space_between_scenes<br/>• print_sections<br/>• print_synopsis<br/>• print_actions<br/>• print_headers<br/>• print_dialogues<br/>• number_sections<br/>• use_dual_dialogue<br/>• print_notes<br/>• print_header<br/>• print_footer<br/>• print_watermark<br/>• scenes_numbers<br/>• each_scene_on_new_page<br/>• merge_empty_lines<br/>• print_dialogue_numbers<br/>• create_bookmarks<br/>• invisible_section_bookmarks<br/>• text_more<br/>• text_contd<br/>• text_scene_continued<br/>• scene_continuation_top<br/>• scene_continuation_bottom"]
    end
    
    subgraph "getFountainConfig Function"
        ConfigLoader["configloader.getFountainConfig()<br/>workspace.getConfiguration()"]
    end
    
    GeneralNS --> ConfigLoader
    PdfNS --> ConfigLoader
    ConfigLoader --> GeneralProps
    ConfigLoader --> PdfProps
```

**Sources:** [src/configloader.ts:83-126](), [package.json:114-320]()

## General Settings Reference

The `fountain.general` namespace controls editor behavior, preview appearance, and automatic operations.

| Setting | Property Name | Type | Default | Effect |
|---------|--------------|------|---------|--------|
| `fountain.general.refreshStatisticsOnSave` | `refresh_stats_on_save` | `boolean` | `true` | Automatically recalculates statistics and refreshes the statistics webview when document is saved |
| `fountain.general.refreshPdfPreviewOnSave` | `refresh_pdfpreview_on_save` | `boolean` | `true` | Automatically regenerates and reloads PDF preview when document is saved |
| `fountain.general.numberScenesOnSave` | `number_scenes_on_save` | `boolean` | `false` | Automatically runs scene numbering algorithm on document save |
| `fountain.general.synchronizedMarkupAndPreview` | `synchronized_markup_and_preview` | `boolean` | `true` | Enables bidirectional scroll synchronization between editor and preview panels |
| `fountain.general.parentheticalNewLineHelper` | `parenthetical_newline_helper` | `boolean` | `true` | Automatically advances cursor past closing parenthesis in parentheticals. **Note:** Conflicts with vim emulators due to [vscode#13441](https://github.com/Microsoft/vscode/issues/13441) |
| `fountain.general.previewTheme` | `preview_theme` | `"vscode" \| "paper"` | `"vscode"` | Controls live preview color scheme: `"vscode"` matches editor theme, `"paper"` uses white background |
| `fountain.general.previewTexture` | `preview_texture` | `boolean` | `true` | Overlays noise texture on live preview (not applied to PDF export) |

**Sources:** [package.json:119-158](), [src/configloader.ts:87-124]()

## PDF Export Settings Reference

The `fountain.pdf` namespace provides fine-grained control over PDF generation, including formatting, content filtering, and text customization.

### Formatting Settings

| Setting | Property Name | Type | Default | Effect |
|---------|--------------|------|---------|--------|
| `fountain.pdf.emboldenSceneHeaders` | `embolden_scene_headers` | `boolean` | `true` | Renders scene headers in bold typeface |
| `fountain.pdf.emboldenCharacterNames` | `embolden_character_names` | `boolean` | `false` | Renders character names in bold typeface |
| `fountain.pdf.showPageNumbers` | `show_page_numbers` | `boolean` | `true` | Displays page numbers in PDF output |
| `fountain.pdf.showDialogueNumbers` | `print_dialogue_numbers` | `boolean` | `false` | Displays line numbers for dialogue blocks |
| `fountain.pdf.printProfile` | `print_profile` | `"a4" \| "usletter"` | `"a4"` | Sets page dimensions and margins. Affects all page layout calculations in [src/pdf/pdfmaker.ts]() |

**Sources:** [package.json:164-202](), [src/configloader.ts:92-97]()

### Layout Settings

| Setting | Property Name | Type | Default | Effect |
|---------|--------------|------|---------|--------|
| `fountain.pdf.splitDialog` | `split_dialogue` | `boolean` | `true` | Allows dialogue to break across page boundaries |
| `fountain.pdf.doubleSpaceBetweenScenes` | `double_space_between_scenes` | `boolean` | `false` | Inserts extra vertical space between scenes |
| `fountain.pdf.useDualDialogue` | `use_dual_dialogue` | `boolean` | `true` | Renders dual dialogue (marked with `^`) in two-column layout |
| `fountain.pdf.eachSceneOnNewPage` | `each_scene_on_new_page` | `boolean` | `false` | Forces page break before each scene header |
| `fountain.pdf.mergeEmptyLines` | `merge_empty_lines` | `boolean` | `true` | Collapses consecutive blank lines into single line |

**Sources:** [package.json:184-283](), [src/configloader.ts:95-112]()

### Content Filtering Settings

These boolean flags control which Fountain elements are included in PDF output:

| Setting | Property Name | Type | Default | Description |
|---------|--------------|------|---------|-------------|
| `fountain.pdf.printTitlePage` | `print_title_page` | `boolean` | `true` | Renders title page from document metadata |
| `fountain.pdf.printSections` | `print_sections` | `boolean` | `false` | Includes section headers (marked with `#`) |
| `fountain.pdf.printSynopsis` | `print_synopsis` | `boolean` | `false` | Includes synopsis lines (marked with `=`) |
| `fountain.pdf.printActions` | `print_actions` | `boolean` | `true` | Includes action blocks |
| `fountain.pdf.printHeaders` | `print_headers` | `boolean` | `true` | Includes scene headers |
| `fountain.pdf.printDialogues` | `print_dialogues` | `boolean` | `true` | Includes dialogue blocks |
| `fountain.pdf.printNotes` | `print_notes` | `boolean` | `false` | Includes notes (text between `[[double brackets]]`) |

**Sources:** [package.json:189-247](), [src/configloader.ts:96-107]()

### Scene Numbering Settings

| Setting | Property Name | Type | Default | Effect |
|---------|--------------|------|---------|--------|
| `fountain.pdf.sceneNumbers` | `scenes_numbers` | `"none" \| "left" \| "right" \| "both"` | `"both"` | Controls scene number positioning in PDF |
| `fountain.pdf.numberSections` | `number_sections` | `boolean` | `false` | Automatically generates sequential section numbers |

**Sources:** [package.json:233-273](), [src/configloader.ts:104-110]()

### Page Decorations

| Setting | Property Name | Type | Default | Description |
|---------|--------------|------|---------|-------------|
| `fountain.pdf.pageHeader` | `print_header` | `string` | `""` | Text inserted at top of each page |
| `fountain.pdf.pageFooter` | `print_footer` | `string` | `""` | Text inserted at bottom of each page |
| `fountain.pdf.watermark` | `print_watermark` | `string` | `""` | Diagonal watermark displayed across each page |

**Sources:** [package.json:248-262](), [src/configloader.ts:107-109]()

### Continuity Text Settings

These settings customize text displayed when content spans page breaks:

| Setting | Property Name | Type | Default | Description |
|---------|--------------|------|---------|-------------|
| `fountain.pdf.textMORE` | `text_more` | `string` | `"(MORE)"` | Text displayed when dialogue is cut by page break |
| `fountain.pdf.textCONTD` | `text_contd` | `string` | `"(CONT'D)"` | Text appended to character name when dialogue continues after page break |
| `fountain.pdf.textSceneContinued` | `text_scene_continued` | `string` | `"CONTINUED"` | Text used for scene continuation indicators |
| `fountain.pdf.sceneContinuationTop` | `scene_continuation_top` | `boolean` | `false` | Displays "CONTINUED:" at top of pages where scene is split |
| `fountain.pdf.sceneContinuationBottom` | `scene_continuation_bottom` | `boolean` | `false` | Displays "(CONTINUED)" at bottom of pages where scene is cut |

**Sources:** [package.json:294-318](), [src/configloader.ts:116-120]()

### Bookmark Settings

| Setting | Property Name | Type | Default | Effect |
|---------|--------------|------|---------|--------|
| `fountain.pdf.createBookmarks` | `create_bookmarks` | `boolean` | `true` | Generates PDF bookmarks for sections and scenes |
| `fountain.pdf.invisibleSectionBookmarks` | `invisible_section_bookmarks` | `boolean` | `true` | When `print_sections` is false, attaches section bookmark to following scene header instead |

**Sources:** [package.json:284-293](), [src/configloader.ts:114-115]()

## Configuration Flow Diagram

The following diagram shows how configuration properties flow through the system to affect different components:

```mermaid
graph LR
    subgraph "Configuration Loading"
        VSCodeWS["vscode.workspace<br/>.getConfiguration()"]
        GetConfig["getFountainConfig(docuri)"]
        FountainCfg["FountainConfig instance"]
    end
    
    subgraph "Event Triggers"
        OnSave["onWillSaveTextDocument"]
        OnConfigChange["onDidChangeConfiguration"]
    end
    
    subgraph "Consumer Components"
        Parser["afterwriting-parser<br/>• print_actions<br/>• print_notes<br/>• print_headers<br/>• print_dialogues"]
        
        PDFMaker["pdf/pdfmaker.ts<br/>• All PDF settings<br/>• print_profile<br/>• scenes_numbers<br/>• text_more/contd"]
        
        LivePreview["Live Preview<br/>• preview_theme<br/>• preview_texture<br/>• synchronized_markup_and_preview"]
        
        Statistics["statistics.ts<br/>• All general settings<br/>• Triggered by refresh_stats_on_save"]
        
        Editor["Editor Behavior<br/>• parenthetical_newline_helper"]
    end
    
    VSCodeWS --> GetConfig
    GetConfig --> FountainCfg
    
    OnSave -->|"if number_scenes_on_save"| SceneNumbering["Scene Numbering System"]
    OnSave -->|"if refresh_stats_on_save"| Statistics
    OnSave -->|"if refresh_pdfpreview_on_save"| PDFMaker
    
    OnConfigChange -->|"triggers reload"| GetConfig
    
    FountainCfg --> Parser
    FountainCfg --> PDFMaker
    FountainCfg --> LivePreview
    FountainCfg --> Statistics
    FountainCfg --> Editor
```

**Sources:** [src/configloader.ts:83-126](), [src/extension.ts]() (event handlers)

## Configuration Property Mapping

This diagram maps the exact configuration paths from `package.json` to `FountainConfig` class properties:

```mermaid
graph LR
    subgraph "package.json Definitions"
        direction TB
        Gen1["fountain.general.refreshStatisticsOnSave"]
        Gen2["fountain.general.refreshPdfPreviewOnSave"]
        Gen3["fountain.general.numberScenesOnSave"]
        Gen4["fountain.general.synchronizedMarkupAndPreview"]
        Gen5["fountain.general.parentheticalNewLineHelper"]
        Gen6["fountain.general.previewTheme"]
        Gen7["fountain.general.previewTexture"]
        
        Pdf1["fountain.pdf.emboldenSceneHeaders"]
        Pdf2["fountain.pdf.showPageNumbers"]
        Pdf3["fountain.pdf.printProfile"]
        Pdf4["fountain.pdf.printActions"]
        Pdf5["fountain.pdf.printNotes"]
        Pdf6["fountain.pdf.sceneNumbers"]
        Pdf7["fountain.pdf.watermark"]
    end
    
    subgraph "FountainConfig Properties"
        direction TB
        Prop1["refresh_stats_on_save"]
        Prop2["refresh_pdfpreview_on_save"]
        Prop3["number_scenes_on_save"]
        Prop4["synchronized_markup_and_preview"]
        Prop5["parenthetical_newline_helper"]
        Prop6["preview_theme"]
        Prop7["preview_texture"]
        
        Prop8["embolden_scene_headers"]
        Prop9["show_page_numbers"]
        Prop10["print_profile"]
        Prop11["print_actions"]
        Prop12["print_notes"]
        Prop13["scenes_numbers"]
        Prop14["print_watermark"]
    end
    
    Gen1 -->|"generalConfig<br/>.refreshStatisticsOnSave"| Prop1
    Gen2 -->|"generalConfig<br/>.refreshPdfPreviewOnSave"| Prop2
    Gen3 -->|"generalConfig<br/>.numberScenesOnSave"| Prop3
    Gen4 -->|"generalConfig<br/>.synchronizedMarkupAndPreview"| Prop4
    Gen5 -->|"generalConfig<br/>.parentheticalNewLineHelper"| Prop5
    Gen6 -->|"generalConfig<br/>.previewTheme"| Prop6
    Gen7 -->|"generalConfig<br/>.previewTexture"| Prop7
    
    Pdf1 -->|"pdfConfig<br/>.emboldenSceneHeaders"| Prop8
    Pdf2 -->|"pdfConfig<br/>.showPageNumbers"| Prop9
    Pdf3 -->|"pdfConfig<br/>.printProfile"| Prop10
    Pdf4 -->|"pdfConfig<br/>.printActions"| Prop11
    Pdf5 -->|"pdfConfig<br/>.printNotes"| Prop12
    Pdf6 -->|"pdfConfig<br/>.sceneNumbers"| Prop13
    Pdf7 -->|"pdfConfig<br/>.watermark"| Prop14
```

**Note:** This diagram shows representative mappings. All 36 properties follow the same pattern of camelCase in `package.json` to snake_case in `FountainConfig`.

**Sources:** [src/configloader.ts:86-125](), [package.json:114-320]()

## Configuration Loading Implementation

The `getFountainConfig` function in [src/configloader.ts:83-126]() performs the configuration aggregation:

```typescript
// Simplified configuration loading logic
export var getFountainConfig = function(docuri:vscode.Uri):FountainConfig {
    var pdfConfig = vscode.workspace.getConfiguration("fountain.pdf", docuri);
    var generalConfig = vscode.workspace.getConfiguration("fountain.general", docuri);
    
    return {
        // General settings mapped to snake_case
        number_scenes_on_save: generalConfig.numberScenesOnSave,
        refresh_stats_on_save: generalConfig.refreshStatisticsOnSave,
        // ... 34 more properties
    }
}
```

The function accepts an optional `docuri` parameter to support per-document configuration in multi-root workspaces. If `docuri` is undefined, it defaults to the active text editor's document URI.

**Sources:** [src/configloader.ts:83-126]()

## Special Configuration Behaviors

### Conditional Processing on Save

Three settings trigger automatic operations when a document is saved:

```mermaid
graph TD
    SaveEvent["onWillSaveTextDocument"]
    
    CheckScenes{"number_scenes_on_save<br/>== true?"}
    CheckStats{"refresh_stats_on_save<br/>== true?"}
    CheckPDF{"refresh_pdfpreview_on_save<br/>== true?"}
    
    SceneNumbering["Execute scene numbering<br/>fountain.overwriteSceneNumbers"]
    RefreshStats["Recalculate statistics<br/>Update webview"]
    RefreshPDF["Regenerate PDF preview<br/>Reload viewer"]
    
    SaveEvent --> CheckScenes
    CheckScenes -->|Yes| SceneNumbering
    CheckScenes -->|No| CheckStats
    SceneNumbering --> CheckStats
    
    CheckStats -->|Yes| RefreshStats
    CheckStats -->|No| CheckPDF
    RefreshStats --> CheckPDF
    
    CheckPDF -->|Yes| RefreshPDF
    CheckPDF -->|No| Complete["Save complete"]
    RefreshPDF --> Complete
```

**Sources:** [src/extension.ts]() (event handler), [src/configloader.ts:4-6]()

### Print Profile Dimensions

The `print_profile` setting determines page geometry used throughout PDF generation:

| Profile | Page Size | Top Margin | Bottom Margin | Left Margin | Right Margin |
|---------|-----------|------------|---------------|-------------|--------------|
| `"a4"` | 595 × 842 pts | 72 pts | 72 pts | 72 pts | 72 pts |
| `"usletter"` | 612 × 792 pts | 72 pts | 72 pts | 72 pts | 72 pts |

These dimensions are used to calculate line lengths, page breaks, and element positioning in [src/pdf/pdfmaker.ts]().

**Sources:** [package.json:194-202](), [src/pdf/pdfmaker.ts]()

### Content Filtering Interaction

The print filtering settings (`print_actions`, `print_headers`, `print_dialogues`, `print_notes`) affect both:
1. **Parser behavior:** Elements are still parsed but marked for exclusion
2. **PDF generation:** Filtered elements are skipped during layout
3. **Statistics calculation:** Filtered elements may be excluded from certain metrics

When all content filters are disabled, the PDF will only contain the title page (if `print_title_page` is true).

**Sources:** [src/configloader.ts:16-18](), [src/pdf/pdfmaker.ts]()

### Scene Number Positioning

The `scenes_numbers` setting controls horizontal positioning:

```mermaid
graph LR
    Setting["scenes_numbers"]
    
    None["'none'<br/>No scene numbers"]
    Left["'left'<br/>Number at left margin"]
    Right["'right'<br/>Number at right margin"]
    Both["'both'<br/>Numbers at both margins"]
    
    Setting --> None
    Setting --> Left
    Setting --> Right
    Setting --> Both
```

Scene numbers are rendered in the PDF using the scene header's `scene_number` property parsed from the Fountain document.

**Sources:** [package.json:263-273](), [src/configloader.ts:110]()

## ExportConfig Class

In addition to `FountainConfig`, the module defines `ExportConfig` for specialized export operations:

```typescript
export class ExportConfig {
    highlighted_characters: Array<String>;
    highlighted_changes: { 
        lines: Array<number>, 
        highlightColor: Array<number> 
    };
}
```

This configuration is used by:
- `fountain.exportpdfcustom` command: Highlights specified characters
- `fountain.exportpdfchanges` command: Highlights changed lines with custom colors

`ExportConfig` is not loaded from workspace settings but constructed programmatically during export commands.

**Sources:** [src/configloader.ts:42-45]()

## Default Configuration

Users can override editor-level defaults for Fountain documents through `configurationDefaults`:

```json
"[fountain]": {
    "editor.wordWrap": "on",
    "editor.wordBasedSuggestions": false,
    "editor.suggestSelection": "first"
}
```

These defaults are defined in [package.json:53-59]() and applied when a Fountain document is opened.

**Sources:** [package.json:53-59]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/utils.ts

</details>



This document provides an overview of the utility functions available in `src/utils.ts`, which serves as the extension's central utility library containing helper functions for text processing, document operations, character analysis, scene manipulation, and VS Code integration. These utilities are used throughout the extension by various subsystems including the parser, PDF generator, statistics calculator, and UI providers.

For detailed information about specific utility subsystems, see:
- Document and editor management functions: [Document and Editor Utilities](#10.1)
- Scene numbering generation and manipulation: [Scene Numbering System](#10.2)  
- Character name processing and dialogue analysis: [Character and Dialogue Processing](#10.3)

**Sources:** [src/utils.ts:1-470]()

## Utility Function Categories

The `utils.ts` module organizes 30+ utility functions into nine functional categories, each serving specific needs of the extension's subsystems.

### Function Category Overview

```mermaid
graph TB
    subgraph "Document and Editor Management"
        getActiveFountainDocument["getActiveFountainDocument()"]
        getEditor["getEditor(uri)"]
    end
    
    subgraph "Text Processing"
        slugify["slugify(text)"]
        trimCharacterExtension["trimCharacterExtension(character)"]
        trimCharacterForceSymbol["trimCharacterForceSymbol(character)"]
        addForceSymbolToCharacter["addForceSymbolToCharacter(name)"]
        parseLocationInformation["parseLocationInformation(scene_heading)"]
    end
    
    subgraph "Character and Dialogue Analysis"
        getCharactersWhoSpokeBeforeLast["getCharactersWhoSpokeBeforeLast(parsed, pos)"]
        findCharacterThatSpokeBeforeTheLast["findCharacterThatSpokeBeforeTheLast(doc, pos, props)"]
        calculateDialogueDuration["calculateDialogueDuration(dialogue)"]
        isMonologue["isMonologue(seconds)"]
    end
    
    subgraph "Scene Operations"
        overwriteSceneNumbers["overwriteSceneNumbers()"]
        updateSceneNumbers["updateSceneNumbers()"]
        clearSceneNumbers["clearSceneNumbers(text)"]
        writeSceneNumbers["writeSceneNumbers(text)"]
        shiftScenes["shiftScenes(editor, parsed, direction)"]
    end
    
    subgraph "Time Formatting"
        secondsToString["secondsToString(seconds)"]
        secondsToMinutesString["secondsToMinutesString(seconds)"]
        padZero["padZero(i)"]
    end
    
    subgraph "File System Operations"
        fileToBase64["fileToBase64(fspath)"]
        openFile["openFile(path)"]
        revealFile["revealFile(path)"]
    end
    
    subgraph "Color and Visual Utilities"
        wordToColor["wordToColor(word, s, v)"]
        nPearsonHash["nPearsonHash(message, n)"]
        HSVToRGB["HSVToRGB(h, s, v)"]
        rgbToHex["rgbToHex(rgb)"]
    end
    
    subgraph "VS Code Integration"
        getPackageInfo["getPackageInfo()"]
        assetsPath["assetsPath()"]
        resolveAsUri["resolveAsUri(panel, ...paths)"]
        getAssetsUri["getAssetsUri(iconName)"]
    end
    
    subgraph "Data Utilities"
        mapToObject["mapToObject(map)"]
        median["median(values)"]
        last["last(array)"]
    end
```

**Sources:** [src/utils.ts:1-470]()

## Integration with Extension Subsystems

The utility functions in `utils.ts` are imported and used by virtually every component of the extension. The following diagram shows the primary consumers of each utility category.

### Utility Consumer Relationships

```mermaid
graph LR
    subgraph "Utility Categories"
        DocUtils["Document/Editor Utilities<br/>getActiveFountainDocument<br/>getEditor"]
        TextUtils["Text Processing<br/>slugify<br/>trimCharacterExtension<br/>parseLocationInformation"]
        DialogueUtils["Dialogue Analysis<br/>calculateDialogueDuration<br/>getCharactersWhoSpokeBeforeLast"]
        SceneUtils["Scene Operations<br/>overwriteSceneNumbers<br/>shiftScenes"]
        TimeUtils["Time Formatting<br/>secondsToString<br/>secondsToMinutesString"]
        FileUtils["File Operations<br/>fileToBase64<br/>openFile"]
        ColorUtils["Color Utilities<br/>wordToColor<br/>rgbToHex"]
        VSCodeUtils["VS Code Integration<br/>resolveAsUri<br/>getPackageInfo"]
        DataUtils["Data Utilities<br/>median<br/>mapToObject"]
    end
    
    subgraph "Primary Consumers"
        ExtensionTS["extension.ts"]
        Parser["afterwriting-parser.ts"]
        PDFMaker["pdf/pdfmaker.ts"]
        Statistics["statistics.ts"]
        Providers["Tree Providers"]
        Autocomplete["Autocomplete Providers"]
        Preview["Preview Panels"]
        StatsWebview["Statistics Webview"]
    end
    
    DocUtils --> ExtensionTS
    DocUtils --> Preview
    DocUtils --> Providers
    
    TextUtils --> Parser
    TextUtils --> Autocomplete
    TextUtils --> Statistics
    
    DialogueUtils --> Statistics
    DialogueUtils --> Autocomplete
    DialogueUtils --> StatsWebview
    
    SceneUtils --> ExtensionTS
    SceneUtils --> Parser
    
    TimeUtils --> Statistics
    TimeUtils --> StatsWebview
    TimeUtils --> PDFMaker
    
    FileUtils --> PDFMaker
    FileUtils --> ExtensionTS
    
    ColorUtils --> StatsWebview
    ColorUtils --> Providers
    
    VSCodeUtils --> Preview
    VSCodeUtils --> StatsWebview
    VSCodeUtils --> ExtensionTS
    
    DataUtils --> Statistics
    DataUtils --> StatsWebview
```

**Sources:** [src/utils.ts:1-10](), [src/extension.ts]()

## Character Name Processing Pipeline

Character names in Fountain scripts require special processing to handle extensions (parentheticals) and force symbols (@ prefix for mixed-case names). The utilities provide a complete pipeline for normalizing and formatting character names.

### Character Name Processing Flow

```mermaid
flowchart TD
    RawInput["Raw Character Text<br/>Example: '@McCONNOR (on the radio)'"]
    
    TrimForce["trimCharacterForceSymbol()<br/>Removes @ prefix"]
    TrimForce_Output["'McCONNOR (on the radio)'"]
    
    TrimExt["trimCharacterExtension()<br/>Removes parenthetical"]
    TrimExt_Output["'McCONNOR'"]
    
    CleanName["Clean Character Name<br/>'McCONNOR'"]
    
    NeedForce{"Contains<br/>lowercase?"}
    
    AddForce["addForceSymbolToCharacter()<br/>Adds @ prefix"]
    
    FinalOutput["Output: '@McCONNOR'"]
    
    RawInput --> TrimForce
    TrimForce --> TrimForce_Output
    TrimForce_Output --> TrimExt
    TrimExt --> TrimExt_Output
    TrimExt_Output --> CleanName
    
    CleanName --> NeedForce
    NeedForce -->|Yes| AddForce
    NeedForce -->|No| FinalOutput
    AddForce --> FinalOutput
```

**Sources:** [src/utils.ts:59-88]()

### Character Name Functions

| Function | Purpose | Input Example | Output Example |
|----------|---------|---------------|----------------|
| `trimCharacterForceSymbol` | Removes `@` prefix from character names | `"@McCONNOR"` | `"McCONNOR"` |
| `trimCharacterExtension` | Removes parenthetical extensions | `"JOE (on radio)"` | `"JOE"` |
| `addForceSymbolToCharacter` | Adds `@` prefix if name contains lowercase | `"McCONNOR"` | `"@McCONNOR"` |

**Sources:** [src/utils.ts:59-88]()

## Dialogue Duration Calculation

The extension calculates approximate dialogue reading times based on linguistic research. The `calculateDialogueDuration()` function implements a duration model based on syllable counting and punctuation analysis.

### Duration Calculation Algorithm

```mermaid
flowchart LR
    Input["Dialogue Text"]
    
    Sanitize["Remove Non-Word Characters<br/>Count remaining chars"]
    
    SyllableEst["Estimate Syllables<br/>chars/3 × 0.1945548s"]
    
    Punctuation["Analyze Punctuation<br/>.?!: = +0.75s<br/>, = +0.3s"]
    
    Sum["Sum Durations"]
    
    Output["Total Duration (seconds)"]
    
    Input --> Sanitize
    Sanitize --> SyllableEst
    Input --> Punctuation
    SyllableEst --> Sum
    Punctuation --> Sum
    Sum --> Output
```

**Duration Model Details:**
- **Syllable rate:** 5.14 syllables/second (based on research paper analysis of 14 movies)
- **Per syllable:** 0.1945548 seconds
- **Approximation:** character count ÷ 3 estimates syllable count
- **Punctuation pauses:**
  - Sentence-ending (`.?!:`) + space: +0.75 seconds
  - Mid-sentence comma (`, `) + space: +0.3 seconds

**Sources:** [src/utils.ts:150-175]()

### Monologue Detection

The `isMonologue()` function identifies extended speeches:

```typescript
// Defined threshold
isMonologue(seconds: number): boolean {
  return seconds > 30;  // 30+ seconds = monologue
}
```

**Sources:** [src/utils.ts:172-175]()

## Scene Location Parsing

The `parseLocationInformation()` function extracts structured location data from Fountain scene headings, parsing interior/exterior designation, location name, and time of day.

### Location Information Structure

```mermaid
flowchart TD
    SceneHeading["Scene Heading<br/>'INT. COFFEE SHOP - DAY #42#'"]
    
    Regex["regex.scene_heading<br/>Capture Groups:<br/>1: INT/EXT<br/>2: Location and Time<br/>3: Scene Number"]
    
    SplitTime["Split on dash<br/>Location - Time"]
    
    Extract["Extract Components"]
    
    Output["Location Object:<br/>{<br/>  name: 'COFFEE SHOP',<br/>  interior: true,<br/>  exterior: false,<br/>  time_of_day: 'DAY'<br/>}"]
    
    SceneHeading --> Regex
    Regex --> SplitTime
    SplitTime --> Extract
    Extract --> Output
```

**Interior/Exterior Detection:**
- `interior`: true if group 1 contains `"I"`
- `exterior`: true if group 1 contains `"EX"` or `"E."`

**Time of Day Extraction:**
- Split location text on dash characters (`-–—−`)
- If split successful: second part is time of day
- Otherwise: time of day is empty string

**Sources:** [src/utils.ts:63-75]()

## Time Formatting Functions

Time formatting utilities convert duration in seconds to human-readable strings for display in the UI and statistics panels.

### Time Formatting Options

| Function | Format | Example Input | Example Output | Use Case |
|----------|--------|---------------|----------------|----------|
| `secondsToString` | HH:MM:SS | 7325 | `"02:02:05"` | Full timestamp display |
| `secondsToMinutesString` | MM:SS or HH:MM:SS | 125 | `"02:05"` | Duration < 1 hour |
| `secondsToMinutesString` | MM:SS or HH:MM:SS | 7325 | `"02:02:05"` | Duration ≥ 1 hour |

**Implementation Details:**
- Both functions use JavaScript `Date` object for time manipulation
- `padZero()` helper ensures two-digit formatting (e.g., `"05"` not `"5"`)
- `secondsToMinutesString()` returns `undefined` for durations < 1 second
- Time ≥ 1 hour: displays hours, otherwise displays as extended minutes

**Sources:** [src/utils.ts:177-203]()

## Color Generation System

The extension generates consistent colors for characters and other elements using a deterministic hashing algorithm. This ensures the same entity always receives the same color across sessions.

### Word-to-Color Pipeline

```mermaid
flowchart LR
    Word["Input Word<br/>e.g., 'JOHN'"]
    
    Hash["nPearsonHash()<br/>5-bit hash<br/>(0-31 range)"]
    
    Normalize["Normalize to 0-1<br/>h = hash / 32"]
    
    HSV["HSV Values<br/>h: from hash<br/>s: 0.5 (default)<br/>v: 1.0 (default)"]
    
    Convert["HSVToRGB()<br/>Convert to RGB"]
    
    RGB["RGB Array<br/>[r, g, b]<br/>0-255 each"]
    
    Hex["rgbToHex()<br/>Optional conversion"]
    
    HexOutput["Hex String<br/>'#RRGGBB'"]
    
    Word --> Hash
    Hash --> Normalize
    Normalize --> HSV
    HSV --> Convert
    Convert --> RGB
    RGB --> Hex
    Hex --> HexOutput
```

**Key Characteristics:**
- **Deterministic:** Same word always produces same color
- **Spread:** 5-bit hash creates 32 distinct hues evenly distributed
- **Saturation/Value:** Fixed at 0.5/1.0 for highlighter-like colors
- **Use cases:** Character color coding in statistics charts and UI providers

**Sources:** [src/utils.ts:399-461]()

### Color Function Reference

| Function | Input | Output | Purpose |
|----------|-------|--------|---------|
| `wordToColor(word, s?, v?)` | String, optional HSV params | `[r, g, b]` | Generate consistent RGB color from text |
| `nPearsonHash(message, n?)` | String, bit depth (default 8) | Number | Hash string to n-bit integer |
| `HSVToRGB(h, s, v)` | HSV values (0-1) | `[r, g, b]` | Convert HSV color space to RGB |
| `rgbToHex(rgb)` | `[r, g, b]` array | String | Convert RGB to hex string `"#RRGGBB"` |

**Sources:** [src/utils.ts:399-461]()

## File System Operations

File system utilities handle platform-specific operations for opening files and converting file contents.

### Cross-Platform File Operations

```mermaid
flowchart TD
    OpenFile["openFile(path)"]
    RevealFile["revealFile(path)"]
    
    DetectPlatform{"Detect<br/>process.platform"}
    
    Darwin["macOS<br/>cmd: 'open'"]
    Win32["Windows<br/>cmd: ''"]
    Linux["Linux<br/>cmd: 'xdg-open'"]
    
    DarwinReveal["macOS<br/>'open -R path'"]
    Win32Reveal["Windows<br/>'explorer.exe /select,path'"]
    LinuxReveal["Linux<br/>'open dir'"]
    
    ExecOpen["child_process.exec<br/>Open file in default app"]
    ExecReveal["child_process.exec<br/>Show file in explorer"]
    
    OpenFile --> DetectPlatform
    RevealFile --> DetectPlatform
    
    DetectPlatform -->|darwin| Darwin
    DetectPlatform -->|win32| Win32
    DetectPlatform -->|other| Linux
    
    DetectPlatform -->|darwin| DarwinReveal
    DetectPlatform -->|win32| Win32Reveal
    DetectPlatform -->|other| LinuxReveal
    
    Darwin --> ExecOpen
    Win32 --> ExecOpen
    Linux --> ExecOpen
    
    DarwinReveal --> ExecReveal
    Win32Reveal --> ExecReveal
    LinuxReveal --> ExecReveal
```

**File Utility Functions:**

| Function | Purpose | Platform Behavior |
|----------|---------|-------------------|
| `openFile(path)` | Opens file in default application | macOS: `open`, Windows: direct exec, Linux: `xdg-open` |
| `revealFile(path)` | Shows file in file explorer | macOS: `open -R`, Windows: `explorer.exe /select`, Linux: opens parent directory |
| `fileToBase64(fspath)` | Converts file to base64 string | Uses `fs.readFileSync()`, platform-independent |

**Sources:** [src/utils.ts:344-377]()

## VS Code Integration Utilities

These utilities facilitate integration with VS Code's extension API, webview system, and package management.

### VS Code Utility Functions

```mermaid
graph TB
    subgraph "Extension Information"
        getPackageInfo["getPackageInfo()"]
        PackageJSON["Extension Package JSON<br/>name, version, aiKey"]
        getPackageInfo --> PackageJSON
    end
    
    subgraph "Asset Path Resolution"
        assetsPath["assetsPath()"]
        DirName["__dirname<br/>Current module directory"]
        assetsPath --> DirName
        
        getAssetsUri["getAssetsUri(iconName)"]
        AssetFile["vscode.Uri for SVG asset"]
        getAssetsUri --> AssetFile
    end
    
    subgraph "Webview URI Conversion"
        resolveAsUri["resolveAsUri(panel, ...paths)"]
        JoinPath["path.join(extensionPath, ...paths)"]
        WebviewUri["panel.webview.asWebviewUri()"]
        resolveAsUri --> JoinPath
        JoinPath --> WebviewUri
    end
    
    ExtensionAPI["vscode.extensions.getExtension()"]
    ExtensionAPI --> getPackageInfo
```

**Function Details:**

| Function | Return Type | Purpose |
|----------|-------------|---------|
| `getPackageInfo()` | `IPackageInfo` or `null` | Retrieves extension metadata (name, version, AI key) |
| `assetsPath()` | `string` | Returns path to assets directory |
| `getAssetsUri(iconName)` | `vscode.Uri` | Generates URI for SVG asset file |
| `resolveAsUri(panel, ...paths)` | `string` | Converts file path to webview-compatible URI string |

**Sources:** [src/utils.ts:379-445]()

## Data Manipulation Utilities

General-purpose data manipulation functions used across the extension.

### Data Utility Reference

| Function | Input | Output | Description |
|----------|-------|--------|-------------|
| `last(array)` | `any[]` | `any` | Returns last element of array |
| `median(values)` | `number[]` | `number` | Calculates median value, returns 0 for empty arrays |
| `mapToObject(map)` | `Map` | `Object` | Converts ES6 Map to plain JavaScript object |

**Median Implementation:**
- Sorts array numerically
- For odd-length arrays: returns middle element
- For even-length arrays: returns average of two middle elements
- Empty array handling: returns 0

**Sources:** [src/utils.ts:344-470]()

## Import and Export Patterns

The `utils.ts` module is designed for widespread use across the extension. It imports minimal dependencies and exports all functions individually.

### Module Dependencies

```mermaid
graph TD
    Utils["utils.ts"]
    
    VSCode["vscode API"]
    Parser["afterwriting-parser"]
    Previews["providers/Preview"]
    SceneNumbering["scenenumbering"]
    Path["path (Node.js)"]
    FS["fs (Node.js)"]
    Telemetry["telemetry"]
    Extension["extension<br/>(FountainStructureProperties type)"]
    
    Utils --> VSCode
    Utils --> Parser
    Utils --> Previews
    Utils --> SceneNumbering
    Utils --> Path
    Utils --> FS
    Utils --> Telemetry
    Utils --> Extension
```

**Sources:** [src/utils.ts:1-8]()

### Usage Pattern

Utilities are imported as named exports throughout the codebase:

```typescript
import * as utils from "./utils";

// Document utilities
const uri = utils.getActiveFountainDocument();
const editor = utils.getEditor(uri);

// Text processing
const cleanName = utils.trimCharacterExtension("JOHN (V.O.)");

// Time formatting
const duration = utils.secondsToString(125);

// Color generation
const rgb = utils.wordToColor("JOHN");
const hex = utils.rgbToHex(rgb);
```

This centralized utility module pattern ensures consistent behavior across all extension components and simplifies maintenance of commonly-used functions.

**Sources:** [src/utils.ts:1-470]()

---

# Page: Document and Editor Utilities

# Document and Editor Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/utils.ts

</details>



## Purpose and Scope

This page documents the utility functions in `src/utils.ts` that handle document retrieval, editor management, file operations, and asset resolution. These utilities provide foundational capabilities used throughout the extension for accessing active documents, managing files, and resolving resource paths.

For scene numbering operations, see [Scene Numbering System](#10.2). For character and dialogue processing utilities, see [Character and Dialogue Processing](#10.3).

**Sources:** [src/utils.ts:1-470]()

---

## Document Retrieval System

The extension provides two primary functions for retrieving Fountain documents and their associated editors within VS Code. These functions implement a priority-based search strategy to identify the currently relevant Fountain document.

### Document Retrieval Priority

The `getActiveFountainDocument` function searches for the active Fountain document using a three-tier priority system:

```mermaid
flowchart TD
    Start["getActiveFountainDocument()"]
    CheckPreviews["Check active previews"]
    CheckActiveEditor["Check activeTextEditor"]
    CheckVisible["Check visibleTextEditors"]
    ReturnUri["Return document URI"]
    ReturnUndefined["Return undefined"]
    
    Start --> CheckPreviews
    CheckPreviews -->|"Preview is active"| ReturnUri
    CheckPreviews -->|"No active preview"| CheckActiveEditor
    CheckActiveEditor -->|"Is fountain document"| ReturnUri
    CheckActiveEditor -->|"Not fountain"| CheckVisible
    CheckVisible -->|"Found fountain editor"| ReturnUri
    CheckVisible -->|"No fountain found"| ReturnUndefined
```

**Diagram: Document Retrieval Priority Flow**

**Sources:** [src/utils.ts:13-30]()

### Key Functions

| Function | Parameters | Returns | Purpose |
|----------|-----------|---------|---------|
| `getActiveFountainDocument()` | None | `vscode.Uri \| undefined` | Finds the URI of the currently active Fountain document |
| `getEditor(uri)` | `uri: vscode.Uri` | `vscode.TextEditor \| undefined` | Retrieves the editor displaying a specific document URI |

### getActiveFountainDocument Implementation

The function implements a cascading search strategy:

1. **Priority 1: Active Previews** - Iterates through the `previews` array (from `./providers/Preview`) checking if any preview panel is active. If found, returns the preview's associated document URI.

2. **Priority 2: Active Text Editor** - If no preview is active, checks if `vscode.window.activeTextEditor` exists and has `languageId == "fountain"`.

3. **Priority 3: Visible Editors** - As a fallback, searches `vscode.window.visibleTextEditors` array for any Fountain document.

4. **Fallback** - Returns `undefined` if no Fountain document is found.

This priority system ensures that preview panels take precedence over text editors, as users interacting with previews are typically focused on that document.

**Sources:** [src/utils.ts:13-30]()

### getEditor Implementation

The `getEditor` function performs a simpler search, iterating through `vscode.window.visibleTextEditors` to find an editor with a matching URI (compared using `.toString()` for normalization):

```typescript
for (let i = 0; i < vscode.window.visibleTextEditors.length; i++) {
    if (vscode.window.visibleTextEditors[i].document.uri.toString() == uri.toString())
        return vscode.window.visibleTextEditors[i];
}
```

This function returns `undefined` if no matching editor is found, indicating the document may be open but not visible.

**Sources:** [src/utils.ts:36-44]()

---

## File Operations

The extension provides platform-specific file operations for opening files in the operating system and converting files to base64 encoding. These utilities enable external file handling and PDF generation workflows.

### Platform-Specific File Operations

```mermaid
graph TB
    subgraph "File Operation Functions"
        OpenFile["openFile(path)"]
        RevealFile["revealFile(path)"]
        FileToBase64["fileToBase64(fspath)"]
    end
    
    subgraph "Platform Detection"
        ProcessPlatform["process.platform"]
        Darwin["'darwin' (macOS)"]
        Win32["'win32' (Windows)"]
        XdgOpen["default (Linux)"]
    end
    
    subgraph "System Commands"
        OpenCmd["open (macOS)"]
        ExplorerSelect["explorer.exe /select"]
        OpenR["open -R (macOS)"]
        XdgOpenCmd["xdg-open (Linux)"]
    end
    
    subgraph "Node.js APIs"
        ChildProcess["child_process.exec"]
        FsReadFileSync["fs.readFileSync"]
        Base64["Buffer.toString('base64')"]
    end
    
    OpenFile --> ProcessPlatform
    RevealFile --> ProcessPlatform
    ProcessPlatform --> Darwin
    ProcessPlatform --> Win32
    ProcessPlatform --> XdgOpen
    
    Darwin --> OpenCmd
    Win32 --> ExplorerSelect
    XdgOpen --> XdgOpenCmd
    Darwin --> OpenR
    
    OpenCmd --> ChildProcess
    ExplorerSelect --> ChildProcess
    XdgOpenCmd --> ChildProcess
    OpenR --> ChildProcess
    
    FileToBase64 --> FsReadFileSync
    FsReadFileSync --> Base64
```

**Diagram: File Operations and Platform-Specific Command Routing**

**Sources:** [src/utils.ts:348-377]()

### File Operation Functions

| Function | Parameters | Purpose | Platform Support |
|----------|-----------|---------|------------------|
| `openFile(p)` | `p: string` (file path) | Opens file in default application | macOS, Windows, Linux |
| `revealFile(p)` | `p: string` (file path) | Opens file explorer with file selected | macOS, Windows, Linux |
| `fileToBase64(fspath)` | `fspath: string` | Converts file to base64 string | All platforms |

### openFile Implementation

The `openFile` function uses platform-specific commands via `child_process.exec`:

- **macOS (`darwin`)**: `open "${path}"`
- **Windows (`win32`)**: Direct path execution (empty cmd prefix)
- **Linux (default)**: `xdg-open "${path}"`

**Sources:** [src/utils.ts:353-362]()

### revealFile Implementation

The `revealFile` function selects the file in the system's file explorer:

- **Windows**: `explorer.exe /select,${path}`
- **macOS**: `open -R ${path}`
- **Linux**: Opens the parent directory using `open "${directory}"`

Note: On Linux, the function extracts the directory using `path.parse(p).dir` since there's no standard "reveal in folder" command.

**Sources:** [src/utils.ts:363-377]()

### fileToBase64 Implementation

Converts a file to base64 encoding using Node.js filesystem APIs:

```typescript
let data = fs.readFileSync(fspath);
return data.toString('base64');
```

This function is used primarily in the PDF generation pipeline to embed resources into PDF documents.

**Sources:** [src/utils.ts:348-351]()

---

## Asset and Path Management

The extension manages resource paths for webviews, icons, and bundled assets. These utilities ensure resources are correctly resolved across different VS Code environments (desktop and web).

### Asset Resolution Architecture

```mermaid
graph LR
    subgraph "Path Sources"
        ExtPath["extensionPath"]
        Dirname["__dirname"]
        AssetFiles["assets/*.svg"]
        WebviewResources["webview resources"]
    end
    
    subgraph "Utility Functions"
        AssetsPath["assetsPath()"]
        ResolveAsUri["resolveAsUri(panel, ...paths)"]
        GetAssetsUri["getAssetsUri(iconName)"]
    end
    
    subgraph "VS Code APIs"
        GetExtension["vscode.extensions.getExtension()"]
        WebviewAsUri["panel.webview.asWebviewUri()"]
        UriFile["vscode.Uri.file()"]
    end
    
    subgraph "Consumers"
        Webviews["Webview Panels"]
        TreeViews["Tree View Icons"]
        Resources["Resource Loading"]
    end
    
    Dirname --> AssetsPath
    ExtPath --> ResolveAsUri
    ExtPath --> GetAssetsUri
    AssetFiles --> GetAssetsUri
    WebviewResources --> ResolveAsUri
    
    AssetsPath --> Resources
    GetExtension --> ExtPath
    UriFile --> WebviewAsUri
    
    ResolveAsUri --> WebviewAsUri
    GetAssetsUri --> UriFile
    
    WebviewAsUri --> Webviews
    GetAssetsUri --> TreeViews
    AssetsPath --> Resources
```

**Diagram: Asset Path Resolution Flow**

**Sources:** [src/utils.ts:379-445]()

### Asset Path Functions

| Function | Parameters | Returns | Purpose |
|----------|-----------|---------|---------|
| `assetsPath()` | None | `string` | Returns the directory path of bundled extension assets |
| `resolveAsUri(panel, ...p)` | `panel: vscode.WebviewPanel`, `...p: string[]` | `string` | Converts file paths to webview-safe URIs |
| `getAssetsUri(iconName)` | `iconName: string` | `vscode.Uri` | Creates URI for SVG icons in the assets directory |

### assetsPath Implementation

Returns `__dirname`, which points to the compiled output directory containing bundled assets:

```typescript
export function assetsPath(): string {
    return __dirname;
}
```

**Sources:** [src/utils.ts:379-381]()

### resolveAsUri Implementation

This function is critical for webview resource loading. It performs two transformations:

1. **Path Construction**: Joins the extension path with provided path segments using `path.join`
2. **Webview URI Conversion**: Converts the file URI to a webview-safe URI using `panel.webview.asWebviewUri()`

The webview URI conversion ensures resources load correctly in VS Code's sandboxed webview environment, with proper security context and protocol handling.

**Sources:** [src/utils.ts:437-441]()

### getAssetsUri Implementation

Creates a `vscode.Uri` for SVG icons located in the `assets` directory:

```typescript
return vscode.Uri.file(path.join(extensionpath, "assets", iconName+".svg"));
```

The `extensionpath` variable is initialized globally as:

```typescript
const extensionpath = vscode.extensions.getExtension("piersdeseilligny.betterfountain").extensionPath;
```

This function is used by tree view providers to set icon paths.

**Sources:** [src/utils.ts:437-445]()

---

## Extension Metadata

The extension provides utilities for accessing its own metadata, including name, version, and telemetry keys. This information is retrieved from the extension's `package.json` manifest.

### Package Information Retrieval

```mermaid
graph TD
    GetPackageInfo["getPackageInfo()"]
    GetExtension["vscode.extensions.getExtension('piersdeseilligny.betterfountain')"]
    CheckExtension{"Extension exists?"}
    CheckPackageJSON{"packageJSON exists?"}
    ExtractInfo["Extract name, version, aiKey"]
    ReturnInfo["Return IPackageInfo"]
    ReturnNull["Return null"]
    
    GetPackageInfo --> GetExtension
    GetExtension --> CheckExtension
    CheckExtension -->|"Yes"| CheckPackageJSON
    CheckExtension -->|"No"| ReturnNull
    CheckPackageJSON -->|"Yes"| ExtractInfo
    CheckPackageJSON -->|"No"| ReturnNull
    ExtractInfo --> ReturnInfo
```

**Diagram: Extension Metadata Retrieval Flow**

**Sources:** [src/utils.ts:382-397]()

### IPackageInfo Interface

The function returns an object conforming to the `IPackageInfo` interface:

```typescript
interface IPackageInfo {
    name: string;       // Extension identifier
    version: string;    // Semantic version
    aiKey: string;      // Application Insights telemetry key
}
```

**Sources:** [src/utils.ts:382-386]()

### getPackageInfo Implementation

The function retrieves extension metadata by:

1. Calling `vscode.extensions.getExtension('piersdeseilligny.betterfountain')`
2. Checking if the extension and its `packageJSON` property exist
3. Extracting `name`, `version`, and `aiKey` from `packageJSON`
4. Returning `null` if the extension cannot be found (defensive programming)

This information is used by the telemetry system (see [src/telemetry.ts]()) and version-dependent features.

**Sources:** [src/utils.ts:387-397]()

---

## General Utility Functions

The extension includes several general-purpose utility functions that support various operations throughout the codebase.

### Utility Function Categories

```mermaid
graph TB
    subgraph "Text Processing"
        Slugify["slugify(text)"]
        SlugifyDesc["Converts text to URL-safe slug"]
    end
    
    subgraph "Data Structure Operations"
        MapToObject["mapToObject(map)"]
        MapToObjectDesc["Converts ES6 Map to plain object"]
        Last["last(array)"]
        LastDesc["Returns last element of array"]
    end
    
    subgraph "Statistical Functions"
        Median["median(values)"]
        MedianDesc["Calculates median of number array"]
    end
    
    subgraph "Color Utilities"
        WordToColor["wordToColor(word, s, v)"]
        RgbToHex["rgbToHex(rgb)"]
        HSVToRGB["HSVToRGB(h, s, v)"]
        NPearsonHash["nPearsonHash(message, n)"]
    end
    
    Slugify --> SlugifyDesc
    MapToObject --> MapToObjectDesc
    Last --> LastDesc
    Median --> MedianDesc
    
    WordToColor --> NPearsonHash
    NPearsonHash --> HSVToRGB
    HSVToRGB --> RgbToHex
```

**Diagram: General Utility Functions Organization**

**Sources:** [src/utils.ts:48-470]()

### Text Processing

#### slugify Function

Converts text to a URL-safe slug by applying a series of transformations:

1. Convert to lowercase
2. Replace spaces with hyphens
3. Remove all non-word characters
4. Collapse multiple hyphens to single hyphens
5. Trim hyphens from start and end

**Sources:** [src/utils.ts:48-56]()

### Data Structure Operations

| Function | Parameters | Returns | Purpose |
|----------|-----------|---------|---------|
| `mapToObject(map)` | `map: any` (ES6 Map) | `any` (plain object) | Converts Map to JSON-serializable object |
| `last(array)` | `array: any[]` | `any` | Returns the last element of an array |

The `mapToObject` function is used when serializing Maps for webview communication or storage.

**Sources:** [src/utils.ts:344-346](), [src/utils.ts:446-452]()

### Statistical Functions

#### median Function

Calculates the median value of a number array:

1. Returns `0` for empty arrays
2. Sorts the array numerically
3. Returns the middle value for odd-length arrays
4. Returns the average of the two middle values for even-length arrays

**Sources:** [src/utils.ts:462-470]()

### Color Utilities

The extension includes a sophisticated color generation system for creating consistent, deterministic colors from text strings. This is used for character highlighting and visualization features.

#### Color Generation Pipeline

```mermaid
flowchart LR
    Word["Input: 'CHARACTER NAME'"]
    Hash["nPearsonHash(word, 5)"]
    Normalize["Normalize hash to 0-1 range"]
    HSV["HSVToRGB(h, s=0.5, v=1)"]
    RGB["RGB array [r, g, b]"]
    Hex["rgbToHex() → '#RRGGBB'"]
    
    Word --> Hash
    Hash --> Normalize
    Normalize --> HSV
    HSV --> RGB
    RGB --> Hex
```

**Diagram: Color Generation from Text Flow**

**Sources:** [src/utils.ts:399-460]()

#### Color Function Details

| Function | Parameters | Returns | Purpose |
|----------|-----------|---------|---------|
| `wordToColor(word, s, v)` | `word: string`, `s: number = 0.5`, `v: number = 1` | `number[]` (RGB) | Generates deterministic RGB color from text |
| `nPearsonHash(message, n)` | `message: string`, `n: number = 8` | `number` | N-bit Pearson hash function |
| `HSVToRGB(h, s, v)` | `h: number`, `s: number`, `v: number` | `number[]` (RGB) | Converts HSV to RGB color space |
| `rgbToHex(rgb)` | `rgb: number[]` | `string` | Converts RGB array to hex color string |

The default saturation (0.5) and value (1.0) parameters produce colors similar to highlighter pens, ensuring good visibility and consistency.

**Sources:** [src/utils.ts:399-460]()

---

## Integration with Extension Systems

These utility functions are imported and used throughout the extension's codebase, providing foundational capabilities for higher-level features.

### Key Consumers

| System | Utilities Used | Purpose |
|--------|---------------|---------|
| Command System | `getActiveFountainDocument()`, `getEditor()` | Determine target document for commands |
| Preview Providers | `resolveAsUri()` | Load webview resources |
| Statistics System | `median()`, `wordToColor()` | Statistical calculations and visualization |
| Tree Providers | `getAssetsUri()` | Icon resolution |
| PDF Export | `fileToBase64()`, `openFile()`, `revealFile()` | File operations |
| Telemetry | `getPackageInfo()` | Version tracking |

**Sources:** [src/utils.ts:1-9]() (imports), entire file for function implementations

---

# Page: Scene Numbering System

# Scene Numbering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- src/utils.ts

</details>



## Purpose and Scope

This document details the scene numbering system in BetterFountain, which provides automatic generation and management of scene numbers in Fountain documents. Scene numbers are displayed in the format `#number#` at the end of scene headings and are used for tracking and referencing scenes during production.

For information about scene detection and parsing, see [Parser Implementation](#3.1). For scene navigation and outline display, see [Outline Provider](#7.1). For scene-related commands, see [Command System](#2.2).

**Sources:** [src/utils.ts:1-470](), [CHANGELOG.md:1-317]()

---

## Scene Number Format

Scene numbers in Fountain are appended to scene headings using the syntax ` #number#`. The parser recognizes these numbers at the end of scene heading lines.

### Format Specification

| Component | Description | Example |
|-----------|-------------|---------|
| **Prefix** | Single space followed by `#` | ` #` |
| **Number** | Scene identifier (schema-dependent) | `1`, `A1`, `12A` |
| **Suffix** | Closing `#` | `#` |
| **Complete Format** | Full scene number annotation | ` #1#`, ` #A12#` |

### Example Scene Headings

```fountain
INT. COFFEE SHOP - DAY #1#
EXT. PARKING LOT - NIGHT #2#
INT. COFFEE SHOP - DAY #2A#
```

The system distinguishes between:
- **Standard scene numbers**: Generated by the numbering schema (e.g., `1`, `2`, `3`)
- **Custom scene numbers**: User-defined numbers that don't match the schema (e.g., `INTRO`, `X1`)

Custom scene numbers are preserved during update operations to respect user intent.

**Sources:** [src/utils.ts:221-260](), [CHANGELOG.md:136-137]()

---

## Numbering Operations

The system provides two primary operations for managing scene numbers: **overwrite** and **update**. These operations differ in how they handle existing scene numbers.

```mermaid
graph TB
    subgraph "User Actions"
        OverwriteCmd["Command: overwriteSceneNumbers"]
        UpdateCmd["Command: updateSceneNumbers"]
        SaveTrigger["Save Document<br/>(if enabled)"]
    end
    
    subgraph "Operation Dispatcher"
        OverwriteFn["overwriteSceneNumbers()<br/>src/utils.ts:205-213"]
        UpdateFn["updateSceneNumbers()<br/>src/utils.ts:215-219"]
    end
    
    subgraph "Processing Pipeline"
        GetText["Get document text"]
        ClearNumbers["clearSceneNumbers()<br/>src/utils.ts:221-225"]
        WriteNumbers["writeSceneNumbers()<br/>src/utils.ts:228-260"]
    end
    
    subgraph "Core Components"
        CollectOld["Collect existing<br/>scene numbers"]
        GenerateNew["generateSceneNumbers()<br/>scenenumbering module"]
        ReplaceText["Replace scene headings<br/>with new numbers"]
    end
    
    OverwriteCmd --> OverwriteFn
    UpdateCmd --> UpdateFn
    SaveTrigger -.-> UpdateFn
    
    OverwriteFn --> GetText
    GetText --> ClearNumbers
    ClearNumbers --> WriteNumbers
    
    UpdateFn --> GetText
    GetText --> WriteNumbers
    
    WriteNumbers --> CollectOld
    CollectOld --> GenerateNew
    GenerateNew --> ReplaceText
```

**Sources:** [src/utils.ts:205-260]()

---

### Overwrite Operation

The `overwriteSceneNumbers()` function completely replaces all scene numbers in the document, generating a fresh sequence from the beginning.

**Workflow:**

1. Retrieve full document text
2. Clear all existing scene numbers using `clearSceneNumbers()`
3. Generate and write new numbers using `writeSceneNumbers()`

The clearing process uses regex replacement to remove the ` #.*#` pattern from scene headings:

```typescript
// Pattern matching from src/utils.ts:223
const regexSceneHeadings = new RegExp(parser.regex.scene_heading.source, "igm");
const newText = fullText.replace(regexSceneHeadings, 
    (heading: string) => heading.replace(/ #.*#$/, "")
)
```

**Use Case:** When you need to completely renumber all scenes, typically after major structural changes to the screenplay.

**Sources:** [src/utils.ts:205-213](), [src/utils.ts:221-225]()

---

### Update Operation

The `updateSceneNumbers()` function intelligently updates scene numbers while preserving existing numbers where possible. This is the smarter, non-destructive operation.

**Workflow:**

1. Retrieve full document text
2. Call `writeSceneNumbers()` directly (no clearing)
3. Parse existing numbers and preserve those that match the schema
4. Generate new numbers only for scenes without numbers
5. Skip custom scene numbers entirely

**Smart Preservation Logic:**

```mermaid
flowchart TD
    Start["Parse scene heading"]
    HasNumber{"Has #...#<br/>pattern?"}
    CanParse{"Schema can parse<br/>number?"}
    PreserveNum["Preserve existing<br/>number"]
    GenerateNum["Generate new<br/>number"]
    SkipCustom["Skip<br/>(preserve custom)"]
    
    Start --> HasNumber
    HasNumber -->|No| GenerateNum
    HasNumber -->|Yes| CanParse
    CanParse -->|Yes| PreserveNum
    CanParse -->|No| SkipCustom
```

The preservation logic from [src/utils.ts:234-239]():

```typescript
// Collect existing numbers
const matchExisting = m[0].match(/#(.+)#$/);
if (!matchExisting) 
    oldNumbers.push(null) // No number = generate new
else if (numberingSchema.canParse(matchExisting[1])) 
    oldNumbers.push(matchExisting[1]); // Keep existing
// ELSE: custom number - skip
```

**Use Case:** When adding or removing scenes from a screenplay, updating only the missing numbers without disrupting existing scene references.

**Sources:** [src/utils.ts:215-219](), [src/utils.ts:228-260](), [CHANGELOG.md:136-137]()

---

## Scene Numbering Schema

The numbering schema defines the rules for generating and parsing scene numbers. The system is designed to support multiple schemas, though currently only the "Standard" schema is implemented.

```mermaid
graph LR
    subgraph "Schema Interface"
        SchemaFactory["makeSceneNumberingSchema()<br/>scenenumbering module"]
        SchemaType["SceneNumberingSchemas.Standard"]
    end
    
    subgraph "Schema Operations"
        CanParse["canParse(string)<br/>Validates number format"]
        Generate["generateSceneNumbers()<br/>Generates sequence"]
    end
    
    subgraph "Usage Context"
        WriteNumbers["writeSceneNumbers()<br/>src/utils.ts:228"]
        CollectPhase["Collect existing numbers<br/>src/utils.ts:234-240"]
        ReplacePhase["Replace with new numbers<br/>src/utils.ts:246-254"]
    end
    
    SchemaType --> SchemaFactory
    SchemaFactory --> CanParse
    SchemaFactory --> Generate
    
    WriteNumbers --> CollectPhase
    CollectPhase --> CanParse
    CollectPhase --> Generate
    Generate --> ReplacePhase
```

### Schema Creation and Usage

The schema is instantiated in [src/utils.ts:232]():

```typescript
const numberingSchema = sceneNumbering.makeSceneNumberingSchema(
    sceneNumbering.SceneNumberingSchemas.Standard
);
```

### Schema Methods

| Method | Purpose | Used In |
|--------|---------|---------|
| `canParse(number: string)` | Validates if a number matches the schema format | Collecting existing numbers |
| `generateSceneNumbers(oldNumbers: string[])` | Generates new number sequence based on existing | Number generation phase |

### Number Collection Process

The system collects existing scene numbers in a two-pass approach:

**Pass 1 - Collection** [src/utils.ts:234-240]():
```typescript
while (m = regexSceneHeadings.exec(fullText)) {
    const matchExisting = m[0].match(/#(.+)#$/);
    
    if (!matchExisting) 
        oldNumbers.push(null) // Slot needs new number
    else if (numberingSchema.canParse(matchExisting[1])) 
        oldNumbers.push(matchExisting[1]); // Valid existing number
    /* ELSE: custom number - skipped */
}
```

**Pass 2 - Generation** [src/utils.ts:243-244]():
```typescript
const newNumbers = sceneNumbering.generateSceneNumbers(oldNumbers);
```

This array-based approach maintains the sequential relationship between scenes while allowing the schema to fill gaps and maintain continuity.

**Sources:** [src/utils.ts:228-260]()

---

## Number Replacement Process

After generating the new number sequence, the system performs a final text replacement pass to update the document.

```mermaid
sequenceDiagram
    participant WS as writeSceneNumbers()
    participant Regex as Scene Heading Regex
    participant Schema as Numbering Schema
    participant Queue as newNumbers Array
    participant Editor as VS Code Editor
    
    Note over WS,Editor: Replacement Phase
    
    WS->>Regex: Replace each scene heading
    loop For each heading
        Regex->>Regex: Match existing #...#
        alt Has custom number
            Regex->>Regex: Skip replacement
            Note right of Regex: Preserve user-defined
        else Has schema number or none
            Regex->>Regex: Strip old number
            Regex->>Queue: Shift next number
            Regex->>Regex: Append #number#
        end
    end
    
    Regex->>WS: Return newText
    WS->>Editor: Replace entire document
    Note over Editor: Single edit operation
```

### Replacement Logic

From [src/utils.ts:246-259]():

```typescript
const newText = fullText.replace(regexSceneHeadings, (heading) => {
    const matchExisting = heading.match(/#(.+)#$/);
    if (matchExisting && !numberingSchema.canParse(matchExisting[1]))
        return heading; /* Skip custom numbers */
    
    const noPrevHeadingNumbers = heading.replace(/ #.+#$/, "")
    const newHeading = `${noPrevHeadingNumbers} #${newNumbers.shift()}#`
    return newHeading
})
```

**Key Design Decisions:**

1. **Single Edit Operation**: The entire document is replaced in one atomic operation to avoid race conditions and ensure consistency [src/utils.ts:255-258]()
2. **Custom Number Preservation**: Numbers that don't match the schema are left untouched
3. **Queue-based Distribution**: The `newNumbers.shift()` approach ensures numbers are distributed sequentially

**Sources:** [src/utils.ts:246-259]()

---

## Scene Shifting

The `shiftScenes()` function allows users to reorder scenes by moving them up or down in the document. This operation is separate from numbering but often used in conjunction with it.

```mermaid
graph TB
    subgraph "Input"
        Editor["vscode.TextEditor"]
        Selection["User Selection"]
        Parsed["Parsed Document"]
        Direction["Direction: -1 or +1"]
    end
    
    subgraph "Scene Selection Phase"
        SelectAt["selectSceneAt()<br/>src/utils.ts:266-292"]
        FindBefore["Find headings before<br/>selection"]
        FindAfter["Find headings after<br/>selection"]
        CalcRange["Calculate scene range"]
    end
    
    subgraph "Swap Preparation"
        GetMoveText["Extract moving scene/s"]
        GetSwapRange["Get swap target range"]
        EdgeCheck["Edge case validation"]
    end
    
    subgraph "Edit Execution"
        InsertNewlines["Insert padding newlines"]
        PasteNew["Paste at new position"]
        DeleteOld["Delete original"]
        Reselect["Restore selection"]
    end
    
    Editor --> SelectAt
    Selection --> SelectAt
    Parsed --> SelectAt
    Direction --> GetSwapRange
    
    SelectAt --> FindBefore
    SelectAt --> FindAfter
    FindBefore --> CalcRange
    FindAfter --> CalcRange
    
    CalcRange --> GetMoveText
    GetMoveText --> GetSwapRange
    GetSwapRange --> EdgeCheck
    
    EdgeCheck --> InsertNewlines
    InsertNewlines --> PasteNew
    PasteNew --> DeleteOld
    DeleteOld --> Reselect
```

### Scene Selection Algorithm

The `selectSceneAt()` helper function expands a selection to include complete scenes [src/utils.ts:266-292]():

**Logic:**

1. **Find scene start**: Search backwards for the last `scene_heading` or `section` token before the selection
2. **Find scene end**: Search forwards for the next heading after the selection
3. **Handle edge cases**: 
   - If no scenes before selection → return `null`
   - If no scenes after selection → extend to document end + 2 lines
   - Calculate required padding newlines if extending beyond document end

### Swap Execution

The swap is performed in three steps [src/utils.ts:311-341]():

| Step | Operation | Line Numbers |
|------|-----------|--------------|
| 1. **Padding** | Insert newlines at document end if needed | 315-319 |
| 2. **Paste** | Insert moved text at new position (up or down) | 322-325, 330-333 |
| 3. **Delete** | Remove text from original position | 328 |

**Critical Design Detail**: Operations are performed bottom-up to avoid invalidating line numbers during the edit process [src/utils.ts:312]().

### Example: Shifting Down

```fountain
# Before
INT. SCENE A - DAY #1#

INT. SCENE B - DAY #2#  ← User selection

INT. SCENE C - DAY #3#

# After (shift down by 1)
INT. SCENE A - DAY #1#

INT. SCENE C - DAY #3#

INT. SCENE B - DAY #2#  ← Moved down
```

**Sources:** [src/utils.ts:263-342](), [CHANGELOG.md:90]()

---

## Integration with Extension Commands

The scene numbering system is exposed through VS Code commands and integrated with document save events.

```mermaid
graph TB
    subgraph "Command Registration"
        Overwrite["fountain.overwriteSceneNumbers"]
        Update["fountain.numberScenes"]
        ShiftUp["fountain.shiftScenesUp"]
        ShiftDown["fountain.shiftScenesDown"]
    end
    
    subgraph "Event Triggers"
        SaveEvent["onWillSaveTextDocument"]
        ConfigCheck["number_scenes_on_save<br/>configuration"]
    end
    
    subgraph "Implementation"
        OverwriteFn["overwriteSceneNumbers()"]
        UpdateFn["updateSceneNumbers()"]
        ShiftFn["shiftScenes(editor, parsed, direction)"]
    end
    
    subgraph "Telemetry"
        TrackOverwrite["command:fountain.overwriteSceneNumbers"]
        TrackUpdate["command:fountain.updateSceneNumbers"]
    end
    
    Overwrite --> OverwriteFn
    Update --> UpdateFn
    ShiftUp --> ShiftFn
    ShiftDown --> ShiftFn
    
    SaveEvent --> ConfigCheck
    ConfigCheck -->|enabled| UpdateFn
    
    OverwriteFn --> TrackOverwrite
    UpdateFn --> TrackUpdate
```

### Command Implementations

| Command | Function | Purpose |
|---------|----------|---------|
| `fountain.overwriteSceneNumbers` | `overwriteSceneNumbers()` | Regenerate all scene numbers from scratch |
| `fountain.numberScenes` | `updateSceneNumbers()` | Smart update, preserving existing numbers |
| `fountain.shiftScenesUp` | `shiftScenes(editor, parsed, -1)` | Move selected scene/s up |
| `fountain.shiftScenesDown` | `shiftScenes(editor, parsed, +1)` | Move selected scene/s down |

### Automatic Numbering on Save

The configuration option `number_scenes_on_save` determines whether scenes are automatically numbered when the document is saved. When enabled, the `updateSceneNumbers()` function is called during the `onWillSaveTextDocument` event.

**Configuration Flow:**
1. User saves document
2. Extension checks `FountainConfig.number_scenes_on_save`
3. If enabled, calls `updateSceneNumbers()`
4. Document is saved with updated numbers

This integration ensures scene numbers stay current without manual intervention, similar to automatic formatting in other languages.

**Sources:** [src/utils.ts:205-219](), [CHANGELOG.md:207-208]()

---

## Error Handling and Edge Cases

The scene numbering system handles several edge cases to ensure robust operation:

### Edge Case Summary

| Scenario | Handling | Implementation |
|----------|----------|----------------|
| **No scene headings** | No operation performed | Regex finds no matches, edit skipped |
| **Custom scene numbers** | Preserved during update | Schema validation excludes them |
| **Document end extension** | Padding newlines added | `numNewlinesAtEndRequired` counter |
| **Selection before first scene** | Operation aborted | `selectSceneAt()` returns `null` |
| **Malformed scene numbers** | Treated as custom, preserved | `canParse()` returns false |
| **Empty document** | No crash, no edits | Regex matching safely handles empty text |

### Null Safety

The shift operation includes null checks [src/utils.ts:296]():

```typescript
var moveSelection = selectSceneAt(editor.selection);
if (moveSelection == null) return; // Abort if before first scene
```

### Boundary Conditions

When shifting the last scene in a document, the system:
1. Calculates how many newlines are needed to create a consistent swap
2. Stores this in `numNewlinesAtEndRequired`
3. Adds the newlines during the edit operation
4. Ensures the swap behaves as if there were more scenes below

**Sources:** [src/utils.ts:263-342]()

---

## Performance Considerations

The scene numbering system is designed for efficiency with large screenplays:

### Optimization Strategies

1. **Single Pass Regex**: Uses global regex matching instead of line-by-line iteration [src/utils.ts:231-240]()
2. **Atomic Edits**: Single `editBuilder.replace()` operation for the entire document [src/utils.ts:255-258]()
3. **Array-based State**: Maintains scene numbers in an array for O(1) access during replacement
4. **Lazy Execution**: Only processes when explicitly commanded or on save (if enabled)

### Complexity Analysis

| Operation | Time Complexity | Space Complexity |
|-----------|----------------|------------------|
| Scene heading regex match | O(n) where n = document length | O(m) where m = number of scenes |
| Number collection | O(m) where m = number of scenes | O(m) |
| Number generation | Depends on schema implementation | O(m) |
| Text replacement | O(n) where n = document length | O(n) |
| **Total** | **O(n)** | **O(n)** |

The linear complexity ensures the system remains responsive even with screenplays containing hundreds of scenes.

**Sources:** [src/utils.ts:228-260]()

---

# Page: Character and Dialogue Processing

# Character and Dialogue Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/afterwriting-parser.ts
- src/utils.ts

</details>



This document covers the utility functions and algorithms used to process character names and dialogue blocks in Fountain documents. This includes character name normalization, dialogue detection, duration calculation, and character tracking throughout the screenplay.

For document parsing and token generation, see [Fountain Document Processing](#3). For statistics calculation using character and dialogue data, see [Statistics Calculation](#6.1). For autocomplete functionality based on character tracking, see [Autocomplete System](#8.2).

## Purpose and Scope

The character and dialogue processing system provides core utilities for:
- Normalizing character names by removing extensions and force symbols
- Detecting and validating character and dialogue blocks during parsing
- Calculating dialogue duration estimates
- Tracking which characters appear in which scenes
- Providing character history for autocomplete suggestions

These utilities are used throughout the extension by the parser, statistics calculator, and language intelligence features.

## Character Name Recognition

Character names in Fountain follow specific formatting rules. The parser must identify them correctly and normalize them for tracking purposes.

### Character Name Patterns

The character regex pattern matches character names at the beginning of dialogue blocks:

```
^[ \t]*(?![#!]|(\[\[)|(SUPERIMPOSE:))(((?!@)[^\p{Ll}\p{Lo}\p{So}\r\n]*?\p{Lu}[^\p{Ll}\r\n]*?)|((@)[^\r\n]*?))(\(.*\))?(\s*\^)?$
```

**Key Rules:**
- Must start with an uppercase letter (unless prefixed with `@`)
- Cannot contain lowercase letters (unless prefixed with `@`)
- May include parenthetical extensions like `(V.O.)` or `(CONT'D)`
- May end with `^` to indicate dual dialogue
- Must be followed by dialogue text

**Sources:** [src/afterwriting-parser.ts:48]()

### Character Recognition During Parsing

```mermaid
flowchart TD
    Line["Line of Text"] --> CheckEmpty["Check if empty or<br/>two spaces"]
    CheckEmpty -->|Empty| Separator["Mark as separator"]
    CheckEmpty -->|Two spaces| LineBreak["Mark as line break"]
    CheckEmpty -->|Not empty| MatchChar["Match against<br/>character regex"]
    
    MatchChar -->|No match| OtherToken["Process as<br/>other token type"]
    MatchChar -->|Match| CheckNext["Check next line"]
    
    CheckNext -->|Empty & not two spaces| OtherToken
    CheckNext -->|Has content or two spaces| ValidChar["Valid character"]
    
    ValidChar --> SetState["Set state = 'dialogue'"]
    SetState --> IncrTake["Increment takeCount"]
    IncrTake --> TrimForce["trimCharacterForceSymbol()"]
    TrimForce --> CheckDual["Check for '^' suffix"]
    
    CheckDual -->|Has '^'| DualDialogue["Handle dual dialogue<br/>state = 'dual_dialogue'"]
    CheckDual -->|No '^'| SingleDialogue["Push dialogue_begin token"]
    
    DualDialogue --> TrimCaret["Remove '^' from text"]
    SingleDialogue --> TrimCaret
    TrimCaret --> TrimExt["trimCharacterExtension()"]
    
    TrimExt --> TrackChar["Track in<br/>properties.characters Map"]
    TrackChar --> PushToken["Push character token"]
```

**Sources:** [src/afterwriting-parser.ts:568-632]()

### Character Token Structure

When a character is recognized, a token is created with these properties:

| Property | Type | Description |
|----------|------|-------------|
| `type` | `"character"` | Token type identifier |
| `text` | `string` | Character name (after normalization) |
| `takeNumber` | `number` | Sequential dialogue take number |
| `dual` | `"left"` \| `"right"` \| `undefined` | Dual dialogue position |
| `line` | `number` | Source line number |

**Sources:** [src/afterwriting-parser.ts:574-632]()

## Character Name Normalization

Character names undergo normalization to create consistent identifiers for tracking and statistics.

### Force Symbol Processing

Characters with lowercase letters must be prefixed with `@` in Fountain. This symbol is removed during processing.

```mermaid
flowchart LR
    Raw["Raw Character Name<br/>@McCONNOR"] --> TrimForce["trimCharacterForceSymbol()"]
    TrimForce --> NoForce["McCONNOR"]
    
    Raw2["Raw Character Name<br/>SARAH"] --> TrimForce2["trimCharacterForceSymbol()"]
    TrimForce2 --> NoForce2["SARAH"]
```

**Implementation:**

The `trimCharacterForceSymbol()` function removes leading `@` symbols and whitespace:

```typescript
const trimCharacterForceSymbol = (character: string): string => 
    character.replace(/^[ \t]*@/, "");
```

**Sources:** [src/utils.ts:80](), [src/afterwriting-parser.ts:1]()

### Extension Removal

Character extensions provide context (e.g., `(V.O.)`, `(CONT'D)`, `(on the radio)`) but are stripped for tracking purposes.

```mermaid
flowchart LR
    WithExt["JOE (on the radio)"] --> TrimExt["trimCharacterExtension()"]
    TrimExt --> NoExt["JOE"]
    
    WithExt2["SARAH (V.O.)"] --> TrimExt2["trimCharacterExtension()"]
    TrimExt2 --> NoExt2["SARAH"]
    
    WithExt3["DAVID (CONT'D) ^"] --> TrimExt3["trimCharacterExtension()"]
    TrimExt3 --> NoExt3["DAVID ^"]
```

**Implementation:**

The `trimCharacterExtension()` function removes parenthetical extensions and trailing whitespace:

```typescript
const trimCharacterExtension = (character: string): string => 
    character.replace(/[ \t]*(\(.*\))[ \t]*([ \t]*\^)?$/, "");
```

The regex preserves the `^` dual dialogue marker while removing the extension.

**Sources:** [src/utils.ts:61](), [src/afterwriting-parser.ts:1]()

### Adding Force Symbols

When generating character names programmatically (e.g., for autocomplete), lowercase letters require the `@` prefix:

```typescript
const addForceSymbolToCharacter = (characterName: string): string => {
    const containsLowerCase = (text: string): boolean => 
        ((/[\p{Ll}]/u).test(text));
    return containsLowerCase(characterName) ? `@${characterName}` : characterName;
}
```

**Sources:** [src/utils.ts:85-88]()

## Dialogue Processing

Dialogue blocks consist of character names followed by dialogue text, optionally with parenthetical directions.

### Dialogue Detection Flow

```mermaid
flowchart TD
    State["Parser State"] -->|"state == 'dialogue' or<br/>'dual_dialogue'"| CheckType["Check line type"]
    
    CheckType --> MatchParen["Match parenthetical<br/>regex"]
    MatchParen -->|Match| ParenToken["Create parenthetical token<br/>type = 'parenthetical'"]
    MatchParen -->|No match| DialogueToken["Create dialogue token<br/>type = 'dialogue'"]
    
    DialogueToken --> ProcessBlock["processDialogueBlock()"]
    ProcessBlock --> RemoveNotes["Remove inline notes<br/>with regex.note_inline"]
    RemoveNotes --> CalcDuration["calculateDialogueDuration()"]
    CalcDuration --> SetTime["Set token.time"]
    SetTime --> CheckPrint["Check cfg.print_notes"]
    
    CheckPrint -->|false| ReplaceNotes["Replace notes in text"]
    CheckPrint -->|true| KeepNotes["Keep notes in text"]
    
    ReplaceNotes --> CheckEmpty["Check if empty"]
    KeepNotes --> CheckEmpty
    CheckEmpty -->|Empty| IgnoreToken["Set token.ignore = true"]
    CheckEmpty -->|Has content| UpdateLength["Update result.lengthDialogue"]
    
    ParenToken --> PushToken["Push token"]
    IgnoreToken --> End["End processing"]
    UpdateLength --> PushToken
```

**Sources:** [src/afterwriting-parser.ts:357-366](), [src/afterwriting-parser.ts:638-648]()

### Dialogue Duration Calculation

The `calculateDialogueDuration()` function estimates how long dialogue would take to speak based on linguistic analysis.

**Algorithm:**

```mermaid
flowchart TD
    Input["Dialogue Text"] --> SanitizeWords["Remove non-word characters<br/>sanitized = dialogue.replace(/[^\\w]/gi, '')"]
    
    SanitizeWords --> CalcSyllables["Estimate syllables<br/>syllables ≈ sanitized.length / 3"]
    CalcSyllables --> ApplyRate["Apply articulation rate<br/>duration += syllables * 0.1945548"]
    
    Input --> MatchPunct["Match punctuation<br/>/(\\.|\\?|\\!|\\:) |(\\, )/g"]
    MatchPunct --> AddPauses["Add pause durations"]
    
    AddPauses --> Period["Full stop/!/?/: + space<br/>+0.75 seconds each"]
    AddPauses --> Comma["Comma + space<br/>+0.3 seconds each"]
    
    ApplyRate --> CombineDuration["Combine durations"]
    Period --> CombineDuration
    Comma --> CombineDuration
    
    CombineDuration --> Output["Return total duration<br/>(in seconds)"]
```

**Implementation Details:**

| Component | Value | Source |
|-----------|-------|--------|
| Articulation rate | 5.14 syllables/second | Research paper analysis of 14 movies |
| Time per syllable | 0.1945548 seconds | Inverse of articulation rate |
| Syllable estimation | `(text.length) / 3` | Character count approximation |
| Full stop pause | 0.75 seconds | Empirical measurement |
| Comma pause | 0.3 seconds | Empirical measurement |

**Code Reference:**

```typescript
export const calculateDialogueDuration = (dialogue:string): number => {
    var duration = 0;
    
    // Average syllables per second in movies: 5.13994 (0.1945548s/syllable)
    var sanitized = dialogue.replace(/[^\w]/gi, '');
    duration += ((sanitized.length)/3) * 0.1945548;
    
    // Punctuation pauses
    var punctuationMatches = dialogue.match(/(\.|\?|\!|\:) |(\, )/g);
    if(punctuationMatches){
        if(punctuationMatches[0]) duration += 0.75 * punctuationMatches[0].length;
        if(punctuationMatches[1]) duration += 0.3 * punctuationMatches[1].length;
    }
    return duration
}
```

**Sources:** [src/utils.ts:153-170](), [src/afterwriting-parser.ts:1]()

### Monologue Detection

A monologue is defined as a continuous dialogue block exceeding 30 seconds:

```typescript
export const isMonologue = (seconds:number): boolean => {
    if(seconds > 30) return true;
    else return false;
}
```

**Sources:** [src/utils.ts:172-175]()

## Character Tracking

The parser maintains a comprehensive tracking system for character appearances throughout the screenplay.

### Character Data Structure

Characters are stored in a `Map<string, number[]>` where:
- **Key**: Normalized character name (after `trimCharacterExtension()` and `trimCharacterForceSymbol()`)
- **Value**: Array of scene numbers where the character speaks

```mermaid
graph LR
    subgraph "screenplayProperties"
        CharMap["characters: Map&lt;string, number[]&gt;"]
    end
    
    subgraph "Map Contents"
        SARAH["'SARAH' → [1, 3, 5, 8]"]
        JOE["'JOE' → [1, 2, 5]"]
        DAVID["'DAVID' → [3, 4, 8]"]
    end
    
    CharMap --> SARAH
    CharMap --> JOE
    CharMap --> DAVID
```

**Sources:** [src/afterwriting-parser.ts:192](), [src/afterwriting-parser.ts:239]()

### Character Registration During Parsing

When a character token is identified:

1. The character name is normalized (force symbol and extension removed)
2. The current scene number is retrieved
3. If the character exists in the map:
   - Check if the scene number is already in the array
   - Add the scene number if not present
4. If the character is new:
   - Create a new map entry with an array containing the current scene number

```typescript
let character = trimCharacterExtension(thistoken.text).trim();
previousCharacter = character;
if (result.properties.characters.has(character)) {
    var values = result.properties.characters.get(character);
    if (values.indexOf(scene_number) == -1) {
        values.push(scene_number);
    }
    result.properties.characters.set(character, values);
}
else {
    result.properties.characters.set(character, [scene_number]);
}
```

**Sources:** [src/afterwriting-parser.ts:620-631]()

## Character History Utilities

Two utility functions provide character history for autocomplete and navigation features.

### Get Characters Who Spoke Before Last

The `getCharactersWhoSpokeBeforeLast()` function returns characters who spoke in the current scene, excluding the most recent speaker.

```mermaid
flowchart TD
    Start["Input: parsedDocument, position"] --> FindToken["Find token index<br/>at position.line-1"]
    FindToken --> InitVars["Initialize:<br/>previousCharacters = []<br/>lastCharacter = undefined"]
    
    InitVars --> SearchLoop["Search backwards<br/>through tokens"]
    SearchLoop --> CheckType["Check token type"]
    
    CheckType -->|"type == 'character'"| Normalize["Normalize name:<br/>trimCharacterForceSymbol()<br/>trimCharacterExtension()"]
    CheckType -->|"type == 'scene_heading'"| StopSearch["Stop search"]
    CheckType -->|Other type| Continue["Continue loop"]
    
    Normalize --> CheckLast["lastCharacter<br/>defined?"]
    CheckLast -->|No| SetLast["lastCharacter = name"]
    CheckLast -->|Yes| CheckDupe["name != lastCharacter<br/>and not in array?"]
    
    CheckDupe -->|Yes| AddToPrev["Add to<br/>previousCharacters"]
    CheckDupe -->|No| Continue
    
    SetLast --> Continue
    AddToPrev --> Continue
    Continue --> SearchLoop
    StopSearch --> AddLast["Add lastCharacter<br/>to end of array"]
    AddLast --> Return["Return previousCharacters"]
```

**Use Case:** Provides context-aware character suggestions, prioritizing characters who have spoken recently in the scene (but not the last one, as that's handled separately).

**Sources:** [src/utils.ts:90-118]()

### Find Character That Spoke Before The Last

The `findCharacterThatSpokeBeforeTheLast()` function returns the second-most-recent speaker, useful for dialogue continuation patterns.

**Algorithm:**

1. Start from the current position and search upward
2. For each line, extract and normalize potential character names
3. Check if the normalized name exists in the screenplay's character map
4. Track the first match as the "last character"
5. The second match is the "character before last" (returned)

**Sources:** [src/utils.ts:120-148]()

## Integration with Parser State

Character and dialogue processing interact with the parser's state machine.

### State Transitions

```mermaid
stateDiagram-v2
    [*] --> normal
    normal --> dialogue: Character line detected
    normal --> title_page: Title page token
    normal --> ignore: Nested comment
    
    dialogue --> dialogue: Parenthetical or dialogue line
    dialogue --> normal: Empty line (not two spaces)
    dialogue --> dual_dialogue: Character with '^' suffix
    
    dual_dialogue --> dual_dialogue: Second character's dialogue
    dual_dialogue --> normal: Empty line
    
    title_page --> normal: First scene heading
    ignore --> normal: Comment closed
```

**Key State Variables:**

| Variable | Purpose |
|----------|---------|
| `state` | Current parser state (`"normal"`, `"dialogue"`, `"dual_dialogue"`, `"title_page"`, `"ignore"`) |
| `previousCharacter` | Name of the last character token processed |
| `last_character_index` | Token array index of the last character |
| `takeCount` | Sequential counter for dialogue takes |
| `scene_number` | Current scene number for character tracking |

**Sources:** [src/afterwriting-parser.ts:267-274]()

## Data Flow Summary

```mermaid
flowchart TB
    subgraph "Input"
        RawText["Raw Fountain Text"]
    end
    
    subgraph "Parsing Phase"
        CharRegex["Character Regex Match"]
        TrimForce["trimCharacterForceSymbol()"]
        TrimExt["trimCharacterExtension()"]
        CreateToken["Create Character Token"]
    end
    
    subgraph "Dialogue Phase"
        DialogueRegex["Dialogue Content"]
        RemoveNotes["Remove Inline Notes"]
        CalcDur["calculateDialogueDuration()"]
        CreateDialogueToken["Create Dialogue Token"]
    end
    
    subgraph "Storage"
        CharMap["properties.characters Map"]
        TokenArray["result.tokens[]"]
        LengthDialogue["result.lengthDialogue"]
    end
    
    subgraph "Downstream Consumers"
        Stats["Statistics System"]
        Autocomplete["Autocomplete Provider"]
        CharTree["Characters Tree View"]
    end
    
    RawText --> CharRegex
    CharRegex --> TrimForce
    TrimForce --> TrimExt
    TrimExt --> CreateToken
    TrimExt --> CharMap
    CreateToken --> TokenArray
    
    RawText --> DialogueRegex
    DialogueRegex --> RemoveNotes
    RemoveNotes --> CalcDur
    CalcDur --> CreateDialogueToken
    CreateDialogueToken --> TokenArray
    CalcDur --> LengthDialogue
    
    CharMap --> Stats
    CharMap --> Autocomplete
    CharMap --> CharTree
    TokenArray --> Stats
    LengthDialogue --> Stats
```

**Sources:** [src/afterwriting-parser.ts:207-860](), [src/utils.ts:1-470]()

---

# Page: Build and Development

# Build and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- package-lock.json
- package.json

</details>



This document provides a comprehensive guide for building, testing, and extending the BetterFountain extension. It covers the TypeScript compilation process, asset bundling, build scripts, testing infrastructure, and development workflows.

For specific build subsystems, see:
- [Build System](#11.1) - TypeScript compilation and webpack configuration
- [Dependencies](#11.2) - Runtime and development dependencies reference
- [Extension Packaging](#11.3) - VSIX packaging and dual-mode support

## Overview

BetterFountain uses a TypeScript-based build system with webpack for bundling webview assets. The extension supports both desktop and web modes (VS Code browser), requiring careful handling of platform-specific dependencies and build outputs.

**Sources:** [package.json:1-521]()

## Development Environment Setup

### Prerequisites

The extension requires the following development environment:

| Component | Version | Purpose |
|-----------|---------|---------|
| Node.js | 8+ | Runtime environment |
| TypeScript | ^4.9.5 | Language compiler |
| VS Code | ^1.62.0 | Target platform |
| npm | Latest | Package management |

### Installation

Clone the repository and install dependencies:

```bash
git clone https://github.com/piersdeseilligny/betterfountain
cd betterfountain
npm install
```

**Sources:** [package.json:36-38](), [package.json:481-520]()

## Build Process Overview

```mermaid
graph TB
    subgraph "Source Files"
        TS["TypeScript Files<br/>src/**/*.ts"]
        WebviewTS["Webview TypeScript<br/>webviews/src/*.ts"]
        WebviewHTML["Webview HTML/CSS<br/>webviews/src/*.html<br/>webviews/src/*.css"]
        PDFJS["PDF.js Library<br/>webviews/src/pdfjs/**"]
        Fonts["Courier Prime Fonts<br/>src/courierprime/*.ttf"]
        Texture["Noise Texture<br/>src/noisetexture.png"]
    end
    
    subgraph "Build Tools"
        TSC["tsc -p ./"]
        Webpack["webpack<br/>stats.webpack.config.js"]
        Copyfiles["copyfiles"]
    end
    
    subgraph "Intermediate Output"
        WebviewOut["webviews/out/*"]
    end
    
    subgraph "Final Output"
        OutJS["out/**/*.js<br/>Compiled Extension"]
        OutWebviews["out/webviews/*<br/>Bundled Webviews"]
        OutFonts["out/*.ttf<br/>Font Files"]
        OutTexture["out/noisetexture.png"]
        OutPDFJS["out/webviews/pdfjs/**"]
    end
    
    TS --> TSC
    TSC --> OutJS
    
    WebviewTS --> Webpack
    WebviewHTML --> Copyfiles
    WebviewHTML --> Webpack
    
    Webpack --> WebviewOut
    Copyfiles --> WebviewOut
    
    WebviewOut --> Copyfiles
    Copyfiles --> OutWebviews
    
    Fonts --> Copyfiles
    Copyfiles --> OutFonts
    
    Texture --> Copyfiles
    Copyfiles --> OutTexture
    
    PDFJS --> Copyfiles
    Copyfiles --> OutPDFJS
```

**Build Process Flow**

The build process consists of four parallel pipelines:

1. **TypeScript Compilation**: Main extension code (`src/**/*.ts`) compiles via `tsc` to `out/**/*.js`
2. **Webview Bundling**: Webview TypeScript and HTML/CSS bundle via webpack to `webviews/out`, then copy to `out/webviews`
3. **Font Pipeline**: Courier Prime fonts copy from `src/courierprime/*.ttf` to `out/*.ttf`
4. **Asset Pipeline**: Static assets (texture, PDF.js) copy to `out/` directory

**Sources:** [package.json:470-476]()

## Build Scripts Reference

### npm Scripts

The `package.json` defines the following build scripts:

| Script | Command | Purpose |
|--------|---------|---------|
| `vscode:prepublish` | `npm run compile` | Pre-publish hook, runs full build |
| `compile` | Multi-step compilation | Full build: TypeScript + webviews + assets |
| `compilewebviews` | Copyfiles + webpack | Build webview assets only |
| `watch` | `npm run compile` | Watch mode (currently just runs compile) |
| `test` | `node node_modules/jest/bin/jest.js` | Run Jest test suite |
| `open-in-browser` | `vscode-test-web --extensionDevelopmentPath=. .` | Launch extension in browser mode |

### Main Compile Script

The `compile` script executes a sequential build pipeline:

```bash
tsc -p ./ && 
npm run compilewebviews && 
copyfiles -u 2 webviews/out/* out/webviews && 
copyfiles -u 1 src/courierprime/*.ttf out && 
copyfiles -u 1 src/noisetexture.png out && 
copyfiles -u 2 "webviews/src/pdfjs/**" out/webviews
```

**Sources:** [package.json:470-476]()

## TypeScript Configuration

```mermaid
graph LR
    TSConfig["tsconfig.json<br/>TypeScript Config"]
    TSC["TypeScript Compiler<br/>tsc -p ./"]
    SrcFiles["src/**/*.ts"]
    OutFiles["out/**/*.js"]
    
    TSConfig -->|configures| TSC
    SrcFiles -->|input| TSC
    TSC -->|output| OutFiles
    
    TSConfig -.->|"target: ES2019<br/>module: commonjs<br/>outDir: out"| OutFiles
```

The TypeScript configuration controls:
- **Target**: ES2019 for modern JavaScript features
- **Module System**: CommonJS for Node.js compatibility
- **Output Directory**: `out/` for compiled JavaScript
- **Source Maps**: Enabled for debugging
- **Declaration Files**: Not generated (extension-only, not a library)

The compiler processes all TypeScript files under `src/` directory, preserving the directory structure in the output.

**Sources:** [package.json:471-473]()

## Webview Build Pipeline

```mermaid
graph TB
    subgraph "Source"
        StatsTS["webviews/src/stats.ts<br/>Statistics UI Logic"]
        StatsHTML["webviews/src/stats.html<br/>Statistics Template"]
        StatsCSS["webviews/src/stats.css<br/>Statistics Styles"]
        CheatHTML["webviews/src/cheatsheet.html"]
        CheatCSS["webviews/src/cheatsheet.css"]
    end
    
    subgraph "Webpack Configuration"
        WebpackConfig["webviews/stats.webpack.config.js<br/>Bundler Config"]
    end
    
    subgraph "Build Process"
        CopyHTML["copyfiles -u 2<br/>webviews/src/*.html<br/>webviews/src/*.css<br/>→ webviews/out"]
        WebpackBuild["webpack<br/>Bundle TypeScript + Dependencies"]
    end
    
    subgraph "Intermediate"
        OutHTML["webviews/out/*.html"]
        OutCSS["webviews/out/*.css"]
        OutJS["webviews/out/*.bundle.js<br/>Bundled JavaScript"]
    end
    
    subgraph "Final"
        FinalWebviews["out/webviews/*<br/>All Webview Assets"]
    end
    
    StatsTS --> WebpackConfig
    WebpackConfig --> WebpackBuild
    WebpackBuild --> OutJS
    
    StatsHTML --> CopyHTML
    StatsCSS --> CopyHTML
    CheatHTML --> CopyHTML
    CheatCSS --> CopyHTML
    CopyHTML --> OutHTML
    CopyHTML --> OutCSS
    
    OutHTML --> FinalWebviews
    OutCSS --> FinalWebviews
    OutJS --> FinalWebviews
```

### Webpack Configuration

The webpack build specifically targets `webviews/src/stats.ts`, bundling it with dependencies like D3.js, jQuery, and DataTables. The configuration:

- **Entry Point**: `webviews/src/stats.ts`
- **Output**: `webviews/out/stats.bundle.js`
- **Loaders**: `ts-loader` for TypeScript, `imports-loader` for jQuery globals, `style-loader` and `css-loader` for styles
- **Target**: Web browser environment

**Sources:** [package.json:472-473](), [package.json:494-506]()

## Asset Pipeline

### Font Handling

Courier Prime fonts are essential for PDF generation and must be available at runtime:

```mermaid
graph LR
    FontSrc["src/courierprime/<br/>CourierPrime-Regular.ttf<br/>CourierPrime-Bold.ttf<br/>CourierPrime-Italic.ttf<br/>CourierPrime-BoldItalic.ttf"]
    
    Copyfiles["copyfiles -u 1"]
    
    FontOut["out/<br/>*.ttf files"]
    
    FontSrc --> Copyfiles
    Copyfiles --> FontOut
```

The `-u 1` flag removes one directory level from the path, copying fonts directly to `out/` rather than `out/src/courierprime/`.

### Static Assets

Additional assets copied during build:

| Asset | Source | Destination | Purpose |
|-------|--------|-------------|---------|
| Noise Texture | `src/noisetexture.png` | `out/noisetexture.png` | Live preview paper texture |
| PDF.js Library | `webviews/src/pdfjs/**` | `out/webviews/pdfjs/**` | PDF preview rendering |

**Sources:** [package.json:473]()

## Extension Entry Points

```mermaid
graph TB
    subgraph "Package Configuration"
        Main["main: ./out/extension"]
        Browser["browser: ./out/extension"]
    end
    
    subgraph "Platform Selection"
        Desktop["VS Code Desktop"]
        Web["VS Code Web/Browser"]
    end
    
    subgraph "Compiled Output"
        ExtensionJS["out/extension.js<br/>Compiled from src/extension.ts"]
    end
    
    Desktop -->|loads| Main
    Web -->|loads| Browser
    Main --> ExtensionJS
    Browser --> ExtensionJS
    
    ExtensionJS -.->|"activate()<br/>deactivate()"| ExportFuncs["Exported Functions"]
```

### Dual-Mode Support

The extension supports both desktop and web environments through dual entry points:

- **`main`**: `./out/extension` - Used by VS Code desktop
- **`browser`**: `./out/extension` - Used by VS Code web

Both entry points reference the same compiled module (`out/extension.js`), which must handle platform-specific features conditionally at runtime. This is particularly important for features like file system access and Node.js-specific dependencies.

**Sources:** [package.json:50-51]()

## Activation Events

The extension activates on specific triggers defined in `activationEvents`:

```mermaid
graph LR
    subgraph "Activation Triggers"
        Lang["onLanguage:fountain"]
        Cmds["Command Triggers<br/>fountain.livepreview<br/>fountain.pdfpreview<br/>fountain.exportpdf<br/>fountain.exporthtml<br/>fountain.exportpdfdebug<br/>fountain.exportpdfcustom"]
        View["onView:fountain-cheatsheet"]
        Panel["onWebviewPanel:fountainPreview"]
    end
    
    subgraph "Extension Lifecycle"
        Activate["extension.ts<br/>activate() called"]
    end
    
    Lang --> Activate
    Cmds --> Activate
    View --> Activate
    Panel --> Activate
```

The extension activates when:
- A `.fountain` or `.spmd` file is opened
- Any Fountain command is invoked
- The cheatsheet view is opened
- A fountain preview panel is restored

**Sources:** [package.json:39-49]()

## Testing Infrastructure

```mermaid
graph TB
    subgraph "Test Configuration"
        Jest["Jest Test Runner"]
        TSJest["ts-jest<br/>TypeScript Preprocessor"]
    end
    
    subgraph "Test Execution"
        TestScript["npm run test"]
        JestBin["node node_modules/jest/bin/jest.js"]
    end
    
    subgraph "Test Files"
        TestSpecs["**/*.test.ts<br/>Test Specifications"]
    end
    
    TestScript --> JestBin
    JestBin --> Jest
    Jest --> TSJest
    TSJest --> TestSpecs
```

### Test Setup

The extension uses Jest with TypeScript support:

- **Test Runner**: Jest ^24.9.0
- **TypeScript Integration**: ts-jest ^24.3.0
- **Test Pattern**: `**/*.test.ts` files
- **Execution**: `npm run test` or `npm test`

Jest is configured to compile TypeScript tests on-the-fly using ts-jest, allowing tests to be written in TypeScript alongside the extension code.

**Sources:** [package.json:475](), [package.json:499-502]()

## Development Workflow

### Local Development

1. **Install Dependencies**
   ```bash
   npm install
   ```

2. **Build Extension**
   ```bash
   npm run compile
   ```

3. **Launch Extension Host**
   - Press F5 in VS Code
   - Or use "Run > Start Debugging"
   - Opens Extension Development Host window

4. **Iterative Development**
   - Make code changes
   - Run `npm run compile` (or use watch mode if configured)
   - Reload Extension Development Host (Ctrl+R / Cmd+R)

### Browser Development

For testing web compatibility:

```bash
npm run open-in-browser
```

This launches the extension in VS Code's web environment, useful for testing browser-mode compatibility and identifying Node.js-specific dependencies that need conditional handling.

**Sources:** [package.json:476]()

## Build Output Structure

```mermaid
graph TB
    subgraph "out/ Directory"
        ExtJS["extension.js<br/>Main Extension Entry"]
        ConfigJS["configloader.js"]
        UtilsJS["utils.js"]
        ParserJS["afterwriting-parser.js"]
        PDFJS["pdf/pdfmaker.js"]
        ProvidersDir["providers/**/*.js"]
        Fonts["*.ttf<br/>Courier Prime Fonts"]
        Texture["noisetexture.png"]
        
        subgraph "out/webviews/"
            StatsBundle["stats.bundle.js"]
            StatsHTML["stats.html"]
            StatsCSS["stats.css"]
            CheatHTML["cheatsheet.html"]
            CheatCSS["cheatsheet.css"]
            PDFJSLib["pdfjs/**<br/>PDF.js Library"]
        end
    end
```

The `out/` directory contains:

| Path | Content | Source |
|------|---------|--------|
| `out/*.js` | Compiled TypeScript extension code | `src/**/*.ts` |
| `out/webviews/*.bundle.js` | Bundled webview JavaScript | `webviews/src/*.ts` |
| `out/webviews/*.html` | Webview HTML templates | `webviews/src/*.html` |
| `out/webviews/*.css` | Webview stylesheets | `webviews/src/*.css` |
| `out/*.ttf` | Courier Prime fonts | `src/courierprime/*.ttf` |
| `out/noisetexture.png` | Paper texture image | `src/noisetexture.png` |
| `out/webviews/pdfjs/**` | PDF.js library files | `webviews/src/pdfjs/**` |

**Sources:** [package.json:473]()

## Dependencies Overview

### Production Dependencies

The extension requires these runtime dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `pdfkit` | ^0.12.3 | PDF document generation |
| `textbox-for-pdfkit` | ^0.2.1 | Text layout for PDFKit |
| `font-finder` | ^1.1.0 | System font detection |
| `he` | ^1.2.0 | HTML entity encoding/decoding |
| `diff` | ^5.0.0 | Text difference calculation |
| `base64-stream` | ^1.0.0 | Base64 encoding streams |
| `username` | ^5.1.0 | Current user detection |
| `readability-scores` | ^1.0.8 | Text readability analysis |
| `vscode-extension-telemetry` | ^0.3.2 | Usage telemetry |
| `@vscode/codicons` | ^0.0.32 | VS Code icon library |

### Development Dependencies

Key development dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `typescript` | ^4.9.5 | TypeScript compiler |
| `@types/vscode` | ^1.62.0 | VS Code API type definitions |
| `webpack` | ^5.54.0 | Module bundler |
| `webpack-cli` | ^5.0.1 | Webpack command-line interface |
| `copyfiles` | ^2.4.1 | Cross-platform file copying |
| `jest` | ^24.9.0 | Testing framework |
| `ts-jest` | ^24.3.0 | TypeScript preprocessor for Jest |
| `d3` | ^5.16.0 | Data visualization (webviews) |
| `jquery` | ^3.6.0 | DOM manipulation (webviews) |
| `datatables.net` | ^1.10.25 | Data tables (webviews) |

For detailed dependency information, see [Dependencies](#11.2).

**Sources:** [package.json:481-520]()

## Package Metadata

```mermaid
graph TB
    subgraph "Extension Identity"
        Name["name: betterfountain"]
        Display["displayName: Better Fountain"]
        Publisher["publisher: piersdeseilligny"]
        Version["version: 1.14.0"]
    end
    
    subgraph "Distribution"
        VSIX["VSIX Package"]
        Marketplace["VS Code Marketplace"]
    end
    
    subgraph "Repository"
        GitHub["github.com/piersdeseilligny/betterfountain"]
        Issues["GitHub Issues"]
        Sponsors["GitHub Sponsors"]
    end
    
    Name --> VSIX
    Display --> VSIX
    Publisher --> VSIX
    Version --> VSIX
    
    VSIX --> Marketplace
    
    GitHub -.->|source| VSIX
    Issues -.->|bug reports| GitHub
    Sponsors -.->|funding| Publisher
```

### Extension Metadata

Key package configuration fields:

- **Name**: `betterfountain` (unique identifier)
- **Display Name**: "Better Fountain" (user-facing name)
- **Publisher**: `piersdeseilligny`
- **Version**: `1.14.0` (semantic versioning)
- **License**: MIT
- **Categories**: Programming Languages, Other
- **Keywords**: screenwriting, fountain, screenplay, pdf

### Repository and Support

- **Repository**: https://github.com/piersdeseilligny/betterfountain
- **Issue Tracker**: https://github.com/piersdeseilligny/betterfountain/issues
- **Sponsorship**: https://github.com/sponsors/piersdeseilligny

**Sources:** [package.json:1-25]()

## Extension Capabilities

### Security Configuration

```json
{
  "capabilities": {
    "untrustedWorkspaces": {
      "supported": true
    }
  }
}
```

The extension declares support for untrusted workspaces, meaning it can run safely in restricted trust mode. This indicates the extension does not execute arbitrary code from workspace files or access sensitive system resources without user consent.

### Extension Dependencies

The extension declares a dependency on `vscode.git`, indicating it may integrate with Git functionality for features like change tracking or version control operations.

**Sources:** [package.json:10-13](), [package.json:478-480]()

## Pre-Publish Hook

The `vscode:prepublish` script runs automatically before publishing to the marketplace:

```bash
npm run compile
```

This ensures:
1. All TypeScript is compiled
2. All webviews are bundled
3. All assets are copied
4. The extension is in a ready-to-run state

The hook prevents incomplete or broken extensions from being published to the marketplace.

**Sources:** [package.json:471]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- package.json

</details>



## Purpose and Scope

This document explains the BetterFountain build system, including TypeScript compilation, webpack bundling for webviews, and the asset pipeline. The build system transforms source code and assets into a distributable VS Code extension.

For information about runtime and development dependencies, see [Dependencies](#11.2). For information about VSIX packaging and distribution, see [Extension Packaging](#11.3).

## Build Pipeline Overview

The build system orchestrates multiple compilation and asset processing steps to produce the final extension output.

```mermaid
graph TB
    subgraph "Source Files"
        TSSource["TypeScript Source<br/>src/**/*.ts"]
        WebviewTS["Webview Source<br/>webviews/src/stats.ts"]
        WebviewAssets["Webview Assets<br/>webviews/src/*.html<br/>webviews/src/*.css"]
        Fonts["Font Files<br/>src/courierprime/*.ttf"]
        Texture["Noise Texture<br/>src/noisetexture.png"]
        PDFJS["PDF.js Library<br/>webviews/src/pdfjs/**"]
    end
    
    subgraph "Build Tools"
        TSC["tsc -p ./"]
        Webpack["webpack<br/>stats.webpack.config.js"]
        Copyfiles["copyfiles"]
    end
    
    subgraph "Intermediate Output"
        WebviewInt["webviews/out/*"]
    end
    
    subgraph "Final Output"
        JSOut["out/**/*.js"]
        WebviewOut["out/webviews/*"]
        FontsOut["out/courierprime/*.ttf"]
        TextureOut["out/noisetexture.png"]
        PDFJSOut["out/webviews/pdfjs/**"]
    end
    
    TSSource --> TSC
    TSC --> JSOut
    
    WebviewTS --> Webpack
    WebviewAssets --> Copyfiles
    Copyfiles --> WebviewInt
    Webpack --> WebviewInt
    
    WebviewInt --> Copyfiles
    Copyfiles --> WebviewOut
    
    Fonts --> Copyfiles
    Copyfiles --> FontsOut
    
    Texture --> Copyfiles
    Copyfiles --> TextureOut
    
    PDFJS --> Copyfiles
    Copyfiles --> PDFJSOut
```

**Sources:** [package.json:470-477]()

## Build Scripts

The build process is orchestrated through npm scripts defined in `package.json`. The main entry point is the `compile` script, which coordinates all build steps.

### Script Hierarchy

| Script | Command | Purpose |
|--------|---------|---------|
| `vscode:prepublish` | `npm run compile` | VS Code extension packaging hook |
| `compile` | Multi-step compilation | Main build orchestrator |
| `compilewebviews` | Webpack + copyfiles | Webview bundling only |
| `watch` | `npm run compile` | Development mode (reruns on changes) |
| `test` | jest | Test execution |
| `open-in-browser` | vscode-test-web | Web extension development server |

**Sources:** [package.json:470-477]()

### Compile Script Breakdown

The `compile` script executes four sequential operations:

```mermaid
graph LR
    Step1["tsc -p ./"]
    Step2["npm run compilewebviews"]
    Step3["copyfiles webviews/out → out/webviews"]
    Step4["copyfiles assets → out"]
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    
    Step1 -.- TSCNote["Compiles TypeScript<br/>to JavaScript"]
    Step2 -.- WebNote["Bundles webviews<br/>with webpack"]
    Step3 -.- CopyNote["Moves webview output<br/>to final location"]
    Step4 -.- AssetNote["Copies fonts, textures,<br/>and libraries"]
```

**Full compile command:**
```
tsc -p ./ && 
npm run compilewebviews && 
copyfiles -u 2 webviews/out/* out/webviews && 
copyfiles -u 1 src/courierprime/*.ttf out && 
copyfiles -u 1 src/noisetexture.png out && 
copyfiles -u 2 "webviews/src/pdfjs/**" out/webviews
```

**Sources:** [package.json:473]()

## TypeScript Compilation

The extension's main TypeScript codebase is compiled using the TypeScript compiler (`tsc`) with project configuration.

### Configuration

TypeScript compilation is configured through `tsconfig.json` (not shown in provided files). The compiler:
- Reads configuration from the project root (`-p ./`)
- Compiles all `.ts` files in `src/`
- Outputs JavaScript to `out/`
- Generates source maps for debugging

### Entry Points

The extension specifies dual entry points for multi-environment support:

| Property | Value | Purpose |
|----------|-------|---------|
| `main` | `./out/extension` | Desktop VS Code entry point |
| `browser` | `./out/extension` | Web VS Code entry point |

Both point to the same compiled output, indicating the extension is designed to work in both environments with the same codebase.

**Sources:** [package.json:50-51]()

### Output Structure

TypeScript compilation produces the following structure:

```
out/
├── extension.js          # Main extension entry point
├── configloader.js       # Configuration system
├── afterwriting-parser.js # Fountain parser
├── statistics.js         # Statistics calculator
├── pdf/
│   └── pdfmaker.js      # PDF generation
├── providers/           # UI providers
└── ...                  # Other compiled modules
```

**Sources:** [package.json:50-51](), [package.json:473]()

## Webview Bundling

Webviews require separate compilation through webpack to handle browser-specific code, dependencies, and asset loading.

### Webpack Configuration

The webview build process uses a dedicated webpack configuration:

```mermaid
graph TB
    Config["webviews/stats.webpack.config.js"]
    Entry["Entry Point<br/>webviews/src/stats.ts"]
    Loaders["Loaders<br/>css-loader<br/>style-loader<br/>imports-loader"]
    Deps["Dependencies<br/>d3.js<br/>jquery<br/>datatables.net"]
    
    Config --> Entry
    Config --> Loaders
    Entry --> Bundle["Bundled Output<br/>webviews/out/stats.js"]
    Loaders --> Bundle
    Deps --> Bundle
```

**Sources:** [package.json:472](), [package.json:494-501]()

### Webview Compilation Steps

The `compilewebviews` script performs two operations:

1. **Copy HTML/CSS assets:** `copyfiles -u 2 webviews/src/*.html webviews/src/*.css webviews/out`
   - Copies webview templates and stylesheets to intermediate output
   
2. **Webpack bundling:** `webpack --config ./webviews/stats.webpack.config.js`
   - Bundles TypeScript, JavaScript, and dependencies
   - Processes CSS through loaders
   - Outputs bundled JavaScript to `webviews/out/`

**Sources:** [package.json:472]()

### Webpack Loaders

The build system includes specialized webpack loaders for webview assets:

| Loader | Purpose | Version |
|--------|---------|---------|
| `css-loader` | Process CSS imports | ^4.3.0 |
| `style-loader` | Inject CSS into DOM | ^1.3.0 |
| `imports-loader` | Shim legacy modules | ^1.2.0 |

**Sources:** [package.json:494-501]()

## Asset Pipeline

The asset pipeline copies static resources required by the extension at runtime.

### Asset Categories

```mermaid
graph TB
    subgraph "Font Assets"
        FontSrc["src/courierprime/*.ttf"]
        FontDest["out/courierprime/*.ttf"]
        FontSrc --> FontDest
    end
    
    subgraph "Texture Assets"
        TextureSrc["src/noisetexture.png"]
        TextureDest["out/noisetexture.png"]
        TextureSrc --> TextureDest
    end
    
    subgraph "PDF.js Library"
        PDFSrc["webviews/src/pdfjs/**"]
        PDFDest["out/webviews/pdfjs/**"]
        PDFSrc --> PDFDest
    end
    
    subgraph "Webview Output"
        WebSrc["webviews/out/*"]
        WebDest["out/webviews/*"]
        WebSrc --> WebDest
    end
    
    CopyTool["copyfiles utility<br/>-u flag strips path segments"]
    
    FontSrc -.-> CopyTool
    TextureSrc -.-> CopyTool
    PDFSrc -.-> CopyTool
    WebSrc -.-> CopyTool
```

**Sources:** [package.json:473]()

### Copyfiles Operations

The `copyfiles` utility is invoked with path segment stripping (`-u` flag) to control output structure:

| Source Pattern | Destination | Strip Segments | Command |
|----------------|-------------|----------------|---------|
| `webviews/out/*` | `out/webviews/` | 2 | `copyfiles -u 2 webviews/out/* out/webviews` |
| `src/courierprime/*.ttf` | `out/courierprime/` | 1 | `copyfiles -u 1 src/courierprime/*.ttf out` |
| `src/noisetexture.png` | `out/` | 1 | `copyfiles -u 1 src/noisetexture.png out` |
| `webviews/src/pdfjs/**` | `out/webviews/pdfjs/` | 2 | `copyfiles -u 2 "webviews/src/pdfjs/**" out/webviews` |

The `-u` flag removes the specified number of leading path segments, ensuring assets are placed at the correct location in the output directory.

**Sources:** [package.json:473]()

## Development Workflow

### Watch Mode

The `watch` script provides continuous compilation during development:

```
npm run watch
```

Currently, this simply runs `npm run compile` once. A proper watch implementation would use `tsc --watch` and `webpack --watch` for automatic recompilation on file changes.

**Sources:** [package.json:474]()

### Web Extension Development

For testing the extension in a web browser environment:

```
npm run open-in-browser
```

This launches `vscode-test-web` with the extension development path, enabling browser-based testing without a full VS Code desktop installation.

**Sources:** [package.json:476]()

## Output Directory Structure

The complete build output is organized as follows:

```
out/
├── extension.js                    # Main entry point (from tsc)
├── configloader.js                 # Config system (from tsc)
├── afterwriting-parser.js          # Parser (from tsc)
├── statistics.js                   # Statistics (from tsc)
├── pdf/
│   └── pdfmaker.js                # PDF generator (from tsc)
├── providers/                      # UI providers (from tsc)
│   ├── Outline.js
│   ├── Characters.js
│   └── ...
├── utils.js                        # Utilities (from tsc)
├── courierprime/                   # Font assets (copied)
│   ├── CourierPrime-Regular.ttf
│   ├── CourierPrime-Bold.ttf
│   └── ...
├── noisetexture.png               # Texture asset (copied)
└── webviews/                       # Webview bundle
    ├── stats.js                    # Bundled statistics webview (webpack)
    ├── stats.html                  # Statistics template (copied)
    ├── stats.css                   # Statistics styles (copied)
    └── pdfjs/                      # PDF.js library (copied)
        ├── pdf.js
        ├── pdf.worker.js
        └── ...
```

**Sources:** [package.json:473]()

## Pre-publish Hook

VS Code automatically invokes the `vscode:prepublish` script before packaging the extension:

```
"vscode:prepublish": "npm run compile"
```

This ensures the extension is fully built before creating a `.vsix` package. The hook runs during:
- `vsce package` (manual packaging)
- `vsce publish` (publishing to marketplace)

**Sources:** [package.json:471]()

## Build Dependencies

The build process requires the following development dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `typescript` | ^4.9.5 | TypeScript compiler |
| `webpack` | ^5.54.0 | Module bundler for webviews |
| `webpack-cli` | ^5.0.1 | Webpack command-line interface |
| `copyfiles` | ^2.4.1 | Cross-platform file copying |
| `css-loader` | ^4.3.0 | CSS processing for webpack |
| `style-loader` | ^1.3.0 | CSS injection for webpack |
| `imports-loader` | ^1.2.0 | Module shimming for webpack |

For complete dependency information, see [Dependencies](#11.2).

**Sources:** [package.json:481-507]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- package-lock.json
- package.json

</details>



This page documents all external dependencies required by the BetterFountain extension, including runtime dependencies, development dependencies, and extension dependencies. It explains the purpose of each dependency and how it integrates with the extension's systems.

For information about the build system and how these dependencies are used during compilation, see [Build System](#11.1). For details on extension packaging and distribution, see [Extension Packaging](#11.3).

**Sources:** [package.json:1-521]()

---

## Overview

The BetterFountain extension has three categories of dependencies:

1. **Runtime Dependencies** - Libraries bundled with the extension and required at runtime
2. **Development Dependencies** - Tools and libraries used only during development and build
3. **Extension Dependencies** - Other VS Code extensions required by BetterFountain

All dependencies are declared in `package.json` and managed via npm.

**Sources:** [package.json:478-520]()

---

## Engine Requirements

```mermaid
graph LR
    Extension["BetterFountain Extension"]
    VSCodeEngine["VS Code Engine"]
    NodeRuntime["Node.js Runtime"]
    
    Extension -->|"requires"| VSCodeEngine
    VSCodeEngine -->|"version ^1.62.0"| NodeRuntime
    
    Extension -.->|"dual mode support"| BrowserMode["Browser Mode"]
    Extension -.->|"dual mode support"| DesktopMode["Desktop Mode"]
```

**Engine Requirements**

The extension requires VS Code version 1.62.0 or higher. This is specified in the `engines` field:

| Field | Version | Purpose |
|-------|---------|---------|
| `vscode` | `^1.62.0` | Minimum VS Code API version required |

The extension supports dual-mode operation with both `main` and `browser` entry points:

| Entry Point | Path | Mode |
|-------------|------|------|
| `main` | `./out/extension` | Desktop (Node.js) |
| `browser` | `./out/extension` | Web/Browser |

**Sources:** [package.json:36-51]()

---

## Extension Dependencies

```mermaid
graph TB
    BetterFountain["BetterFountain Extension"]
    GitExt["vscode.git Extension"]
    GitAPI["Git API"]
    
    BetterFountain -->|"extensionDependencies"| GitExt
    GitExt -->|"provides"| GitAPI
    
    BetterFountain -.->|"uses for"| ChangeTracking["Change Tracking<br/>for PDF Export"]
```

**Git Extension Dependency**

The extension declares a dependency on the built-in `vscode.git` extension:

| Extension ID | Purpose | Usage |
|--------------|---------|-------|
| `vscode.git` | Git integration | Used for change tracking in PDF export with highlighted changes |

This dependency enables the `fountain.exportpdfchanges` command, which generates PDFs with highlighted changes based on Git diff.

**Sources:** [package.json:478-480]()

---

## Runtime Dependencies

Runtime dependencies are bundled with the extension and loaded during execution. These are organized by functional area.

### PDF Generation Dependencies

```mermaid
graph LR
    PDFMaker["pdfmaker.ts"]
    
    PDFMaker -->|"creates documents"| PDFKit["pdfkit ^0.12.3"]
    PDFMaker -->|"renders text blocks"| Textbox["textbox-for-pdfkit ^0.2.1"]
    PDFMaker -->|"encodes streams"| Base64["base64-stream ^1.0.0"]
    PDFMaker -->|"binary operations"| Blob["blob 0.1.0"]
    PDFMaker -->|"finds system fonts"| FontFinder["font-finder ^1.1.0"]
```

| Dependency | Version | Purpose | Primary Consumer |
|------------|---------|---------|------------------|
| `pdfkit` | `^0.12.3` | PDF document generation library | [src/pdf/pdfmaker.ts]() |
| `textbox-for-pdfkit` | `^0.2.1` | Text box rendering for PDFKit | [src/pdf/pdfmaker.ts]() |
| `base64-stream` | `^1.0.0` | Base64 encoding for PDF streams | [src/pdf/pdfmaker.ts]() |
| `blob` | `0.1.0` | Binary blob operations | [src/pdf/pdfmaker.ts]() |
| `font-finder` | `^1.1.0` | System font discovery | [src/pdf/pdfmaker.ts]() |

**Sources:** [package.json:508-521]()

### Text Processing Dependencies

```mermaid
graph LR
    Utils["utils.ts / statistics.ts"]
    
    Utils -->|"HTML entity encoding"| He["he ^1.2.0"]
    Utils -->|"readability analysis"| Readability["readability-scores ^1.0.8"]
    Utils -->|"text comparison"| Diff["diff ^5.0.0"]
```

| Dependency | Version | Purpose | Primary Consumer |
|------------|---------|---------|------------------|
| `he` | `^1.2.0` | HTML entity encoding/decoding | [src/utils.ts](), live preview generation |
| `readability-scores` | `^1.0.8` | Calculate readability metrics | [src/statistics.ts]() |
| `diff` | `^5.0.0` | Text diffing for change tracking | Export with changes feature |

**Sources:** [package.json:508-521]()

### UI and Utilities

```mermaid
graph LR
    Extension["extension.ts"]
    
    Extension -->|"icons in UI"| Codicons["@vscode/codicons ^0.0.32"]
    Extension -->|"telemetry reporting"| Telemetry["vscode-extension-telemetry ^0.3.2"]
    Extension -->|"username for title page"| Username["username ^5.1.0"]
```

| Dependency | Version | Purpose | Primary Consumer |
|------------|---------|---------|------------------|
| `@vscode/codicons` | `^0.0.32` | VS Code icon library | UI providers, webviews |
| `vscode-extension-telemetry` | `^0.3.2` | Application insights telemetry | [src/extension.ts]() |
| `username` | `^5.1.0` | Get system username for title pages | [src/configloader.ts]() |

**Sources:** [package.json:508-521]()

---

## Development Dependencies

Development dependencies are only used during build and testing. They are not included in the packaged extension.

### TypeScript Type Definitions

```mermaid
graph TB
    TypeScript["TypeScript Compiler"]
    
    TypeScript -->|"type checking"| TypesVSCode["@types/vscode ^1.62.0"]
    TypeScript -->|"type checking"| TypesNode["@types/node ^8.10.66"]
    TypeScript -->|"type checking"| TypesD3["@types/d3 ^5.16.4"]
    TypeScript -->|"type checking"| TypesJQuery["@types/jquery ^3.5.6"]
    TypeScript -->|"type checking"| OtherTypes["Other @types/* packages"]
```

| Type Package | Version | Purpose |
|--------------|---------|---------|
| `@types/vscode` | `^1.62.0` | VS Code API type definitions |
| `@types/node` | `^8.10.66` | Node.js API type definitions |
| `@types/d3` | `^5.16.4` | D3.js type definitions for statistics charts |
| `@types/jquery` | `^3.5.6` | jQuery type definitions for statistics UI |
| `@types/base64-stream` | `^1.0.2` | base64-stream type definitions |
| `@types/diff` | `^4.0.2` | diff library type definitions |
| `@types/he` | `^1.1.2` | he library type definitions |
| `@types/jest` | `^24.9.1` | Jest testing framework type definitions |
| `@types/mocha` | `^5.2.7` | Mocha testing framework type definitions |
| `@types/username` | `^3.0.0` | username library type definitions |

**Sources:** [package.json:481-507]()

### Build Tools

```mermaid
graph LR
    BuildProcess["Build Process"]
    
    BuildProcess -->|"TypeScript compilation"| TSC["typescript ^4.9.5"]
    BuildProcess -->|"webview bundling"| Webpack["webpack ^5.54.0"]
    BuildProcess -->|"webpack CLI"| WebpackCLI["webpack-cli ^5.0.1"]
    BuildProcess -->|"file operations"| Copyfiles["copyfiles ^2.4.1"]
```

| Tool | Version | Purpose | Usage |
|------|---------|---------|-------|
| `typescript` | `^4.9.5` | TypeScript compiler | Compiles `.ts` files to JavaScript |
| `webpack` | `^5.54.0` | Module bundler | Bundles statistics webview |
| `webpack-cli` | `^5.0.1` | Webpack command-line interface | Executes webpack configuration |
| `copyfiles` | `^2.4.1` | File copying utility | Copies assets to output directory |

**Sources:** [package.json:481-507](), [package.json:470-476]()

### Webpack Loaders

```mermaid
graph LR
    Webpack["webpack"]
    
    Webpack -->|"CSS processing"| CSSLoader["css-loader ^4.3.0"]
    Webpack -->|"CSS injection"| StyleLoader["style-loader ^1.3.0"]
    Webpack -->|"module imports"| ImportsLoader["imports-loader ^1.2.0"]
```

| Loader | Version | Purpose |
|--------|---------|---------|
| `css-loader` | `^4.3.0` | Process CSS imports in JavaScript |
| `style-loader` | `^1.3.0` | Inject CSS into DOM |
| `imports-loader` | `^1.2.0` | Inject module imports |

**Sources:** [package.json:481-507]()

### Webview Runtime Libraries

These libraries are used in webview panels and bundled via webpack:

```mermaid
graph TB
    StatsWebview["statistics webview"]
    
    StatsWebview -->|"chart rendering"| D3["d3 ^5.16.0"]
    StatsWebview -->|"DOM manipulation"| jQuery["jquery ^3.6.0"]
    StatsWebview -->|"data tables"| DataTables["datatables.net ^1.10.25"]
    StatsWebview -->|"table styling"| DataTablesDT["datatables.net-dt ^1.10.25"]
```

| Library | Version | Purpose | Consumer |
|---------|---------|---------|----------|
| `d3` | `^5.16.0` | Data visualization and charting | [webviews/src/stats.ts]() |
| `jquery` | `^3.6.0` | DOM manipulation and utilities | [webviews/src/stats.ts]() |
| `datatables.net` | `^1.10.25` | Interactive data tables | Statistics webview tables |
| `datatables.net-dt` | `^1.10.25` | DataTables default theme | Statistics webview styling |

**Sources:** [package.json:481-507]()

### Testing Framework

```mermaid
graph LR
    TestSuite["Test Suite"]
    
    TestSuite -->|"test runner"| Jest["jest ^24.9.0"]
    TestSuite -->|"TypeScript support"| TSJest["ts-jest ^24.3.0"]
    TestSuite -->|"VS Code integration tests"| VSCodeTest["vscode-test ^1.6.1"]
    TestSuite -->|"web extension tests"| TestWeb["@vscode/test-web *"]
```

| Tool | Version | Purpose |
|------|---------|---------|
| `jest` | `^24.9.0` | JavaScript testing framework |
| `ts-jest` | `^24.3.0` | TypeScript preprocessor for Jest |
| `vscode-test` | `^1.6.1` | VS Code extension testing utilities |
| `@vscode/test-web` | `*` | Web extension testing utilities |

**Sources:** [package.json:481-507]()

---

## Dependency Usage by System

This diagram maps dependencies to the major systems that consume them:

```mermaid
graph TB
    subgraph "PDF Export System"
        PDFMaker["pdfmaker.ts"]
        PDFMaker -->|"document generation"| PDFKit["pdfkit"]
        PDFMaker -->|"text rendering"| Textbox["textbox-for-pdfkit"]
        PDFMaker -->|"font discovery"| FontFinder["font-finder"]
        PDFMaker -->|"stream encoding"| Base64["base64-stream"]
        PDFMaker -->|"binary ops"| Blob["blob"]
    end
    
    subgraph "Statistics System"
        Statistics["statistics.ts"]
        StatsWebview["stats.ts webview"]
        Statistics -->|"readability calc"| Readability["readability-scores"]
        StatsWebview -->|"charts"| D3["d3"]
        StatsWebview -->|"tables"| DataTables["datatables.net"]
        StatsWebview -->|"DOM utils"| jQuery["jquery"]
    end
    
    subgraph "Preview Systems"
        LivePreview["livepreview.ts"]
        LivePreview -->|"HTML entities"| He["he"]
    end
    
    subgraph "Core Extension"
        Extension["extension.ts"]
        ConfigLoader["configloader.ts"]
        Utils["utils.ts"]
        
        Extension -->|"telemetry"| Telemetry["vscode-extension-telemetry"]
        Extension -->|"icons"| Codicons["@vscode/codicons"]
        ConfigLoader -->|"system user"| Username["username"]
        Utils -->|"text diff"| Diff["diff"]
    end
```

**Sources:** [package.json:508-521]()

---

## NPM Scripts

The build process uses these npm scripts defined in `package.json`:

| Script | Command | Purpose |
|--------|---------|---------|
| `vscode:prepublish` | `npm run compile` | Pre-packaging build step |
| `compilewebviews` | `copyfiles ... && webpack ...` | Bundle webview assets |
| `compile` | `tsc ... && npm run compilewebviews && copyfiles ...` | Full build: TypeScript + webviews + assets |
| `watch` | `npm run compile` | Watch mode for development |
| `test` | `node node_modules/jest/bin/jest.js` | Run Jest tests |
| `open-in-browser` | `vscode-test-web ...` | Test extension in browser mode |

**Build Pipeline Flow:**

```mermaid
graph LR
    Source["Source Code"]
    
    Source -->|"tsc -p ./"| TypeScriptCompile["TypeScript Compilation"]
    Source -->|"webpack"| WebviewBundle["Webview Bundling"]
    
    TypeScriptCompile -->|"*.js files"| OutDir["out/ directory"]
    WebviewBundle -->|"bundled JS"| OutDir
    
    Assets["Assets:<br/>*.ttf fonts<br/>*.png textures<br/>pdfjs files"] -->|"copyfiles"| OutDir
    
    OutDir -->|"VSIX packaging"| Package["Extension Package"]
```

**Sources:** [package.json:470-476]()

---

## Dependency Version Management

### Version Constraints

The extension uses semantic versioning with caret (`^`) ranges for most dependencies, allowing automatic minor and patch updates:

| Constraint | Meaning | Example |
|------------|---------|---------|
| `^1.2.3` | `>=1.2.3 <2.0.0` | Most runtime dependencies |
| `^0.12.3` | `>=0.12.3 <0.13.0` | `pdfkit` |
| `0.1.0` | Exact version | `blob` |
| `*` | Latest version | `@vscode/test-web` |

### Security Considerations

Runtime dependencies are carefully managed to minimize security risk:

1. **Limited Runtime Dependencies** - Only 11 runtime dependencies to reduce attack surface
2. **Stable Versions** - Core dependencies use well-established versions
3. **No Direct Network Access** - Dependencies do not make network requests (except telemetry)
4. **Minimal Privileges** - No elevated permissions required

**Sources:** [package.json:508-521]()

---

## Browser Mode Compatibility

Not all dependencies are compatible with browser (web) mode. The extension must handle this:

```mermaid
graph TB
    DualMode["Dual Mode Support"]
    
    DualMode -->|"Desktop Mode"| DesktopDeps["All Dependencies Available"]
    DualMode -->|"Browser Mode"| BrowserDeps["Limited Dependencies"]
    
    BrowserDeps -->|"NOT available"| NodeAPIs["Node.js APIs:<br/>- font-finder<br/>- username<br/>- file system"]
    BrowserDeps -->|"available"| WebAPIs["Web APIs:<br/>- pdfkit<br/>- he<br/>- diff"]
```

**Browser Mode Limitations:**

| Dependency | Browser Compatible | Fallback |
|------------|-------------------|----------|
| `pdfkit` | ✅ Yes | None needed |
| `he` | ✅ Yes | None needed |
| `diff` | ✅ Yes | None needed |
| `font-finder` | ❌ No | Embedded fonts only |
| `username` | ❌ No | Default value or prompt |
| File system operations | ❌ No | VS Code FileSystem API |

The extension entry point at [src/extension.ts]() handles these differences by detecting the runtime environment.

**Sources:** [package.json:50-51]()

---

## Summary Table

### Complete Dependency List

| Category | Dependency | Version | Purpose |
|----------|-----------|---------|---------|
| **Runtime** | pdfkit | ^0.12.3 | PDF generation |
| **Runtime** | textbox-for-pdfkit | ^0.2.1 | Text rendering in PDF |
| **Runtime** | base64-stream | ^1.0.0 | Stream encoding |
| **Runtime** | blob | 0.1.0 | Binary operations |
| **Runtime** | font-finder | ^1.1.0 | System font discovery |
| **Runtime** | he | ^1.2.0 | HTML entity encoding |
| **Runtime** | readability-scores | ^1.0.8 | Text readability analysis |
| **Runtime** | diff | ^5.0.0 | Text comparison |
| **Runtime** | @vscode/codicons | ^0.0.32 | VS Code icons |
| **Runtime** | vscode-extension-telemetry | ^0.3.2 | Usage analytics |
| **Runtime** | username | ^5.1.0 | System username |
| **DevDep** | typescript | ^4.9.5 | TypeScript compiler |
| **DevDep** | webpack | ^5.54.0 | Module bundler |
| **DevDep** | jest | ^24.9.0 | Testing framework |
| **DevDep** | d3 | ^5.16.0 | Chart library (webview) |
| **DevDep** | jquery | ^3.6.0 | DOM utilities (webview) |
| **DevDep** | datatables.net | ^1.10.25 | Data tables (webview) |
| **DevDep** | copyfiles | ^2.4.1 | Asset copying |
| **DevDep** | @types/* | Various | TypeScript type definitions |
| **Extension** | vscode.git | Built-in | Git integration |

**Sources:** [package.json:478-521]()

---

# Page: Extension Packaging

# Extension Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- package.json
- syntaxes/fountain.tmLanguage.json

</details>



## Purpose and Scope

This document explains how the BetterFountain extension is packaged into a VSIX (Visual Studio Code Extension) file for distribution. It covers the package manifest structure, dual-mode support (desktop and web), the build pipeline, packaged assets, dependencies, and distribution mechanisms.

For information about the build system and compilation process, see [Build System](#11.1). For details on runtime and development dependencies, see [Dependencies](#11.2).

---

## VSIX Package Format

BetterFountain is distributed as a **VSIX** file, the standard packaging format for VS Code extensions. This is a ZIP-based archive containing the extension's compiled code, assets, and manifest files.

The `.gitignore` file explicitly excludes VSIX files from source control:

```
*.vsix
```

Source: [.gitignore:9]()

The VSIX file is generated through the build and packaging process managed by VS Code's extension tooling, controlled by the `package.json` manifest.

---

## Dual-Mode Architecture

BetterFountain supports both **desktop** and **web** execution modes, enabling it to run in VS Code Desktop, VS Code Web (vscode.dev), and GitHub Codespaces.

### Entry Points

The package manifest defines two entry points:

```json
"main": "./out/extension",
"browser": "./out/extension"
```

| Mode | Entry Point | Environment |
|------|-------------|-------------|
| Desktop | `./out/extension` | Node.js runtime with full file system access |
| Web | `./out/extension` | Browser runtime with restricted APIs |

Both modes use the same compiled entry point (`./out/extension.js`), which is transpiled from `src/extension.ts`. The extension code must handle environment-specific capabilities at runtime (e.g., file system operations may behave differently or be unavailable in web mode).

```mermaid
graph TB
    subgraph "Source Code"
        ExtTS["src/extension.ts<br/>TypeScript Source"]
    end
    
    subgraph "Build Process"
        TSC["TypeScript Compiler"]
        Webpack["Webpack Bundler"]
    end
    
    subgraph "Package Output"
        ExtJS["out/extension.js<br/>Compiled Bundle"]
    end
    
    subgraph "Runtime Environments"
        Desktop["VS Code Desktop<br/>Node.js Runtime"]
        Web["VS Code Web<br/>Browser Runtime"]
    end
    
    ExtTS --> TSC
    TSC --> Webpack
    Webpack --> ExtJS
    
    ExtJS -->|"main: ./out/extension"| Desktop
    ExtJS -->|"browser: ./out/extension"| Web
    
    Desktop -.->|"Full file system<br/>Native modules"| ExtJS
    Web -.->|"Web APIs<br/>Limited FS"| ExtJS
```

**Diagram: Dual-Mode Entry Points and Runtime Environments**

Sources: [package.json:50-51]()

### Testing Web Mode

The package manifest includes a script for testing the extension in web mode:

```json
"open-in-browser": "vscode-test-web --extensionDevelopmentPath=. ."
```

Source: [package.json:476]()

---

## Package Manifest Structure

The `package.json` file serves as the extension's manifest, defining all metadata, capabilities, and dependencies.

### Core Metadata

| Property | Value | Purpose |
|----------|-------|---------|
| `name` | `"betterfountain"` | Internal identifier |
| `displayName` | `"Better Fountain"` | Marketplace display name |
| `publisher` | `"piersdeseilligny"` | Publisher identifier |
| `version` | `"1.14.0"` | Semantic version |
| `engines.vscode` | `"^1.62.0"` | Minimum VS Code version |
| `icon` | `"icon.png"` | Extension icon |

Sources: [package.json:2-9](), [package.json:25](), [package.json:36-38]()

### Marketplace Information

```json
"categories": [
  "Programming Languages",
  "Other"
],
"keywords": [
  "screenwriting",
  "fountain",
  "screenplay",
  "pdf"
],
"repository": {
  "type": "git",
  "url": "https://github.com/piersdeseilligny/betterfountain"
}
```

Sources: [package.json:26-29](), [package.json:30-35](), [package.json:18-20]()

### Capabilities

The extension declares untrusted workspace support:

```json
"capabilities": {
  "untrustedWorkspaces": {
    "supported": true
  }
}
```

This allows the extension to run in VS Code's restricted trust mode without requiring workspace trust.

Source: [package.json:10-13]()

---

## Extension Contributions

The `contributes` section declares all features exposed to VS Code.

### Activation Events

The extension activates on multiple triggers:

```json
"activationEvents": [
  "onLanguage:fountain",
  "onCommand:fountain.livepreview",
  "onCommand:fountain.pdfpreview",
  "onCommand:fountain.exportpdf",
  "onCommand:fountain:exporthtml",
  "onCommand:fountain.exportpdfdebug",
  "onCommand:fountain.exportpdfcustom",
  "onView:fountain-cheatsheet",
  "onWebviewPanel:fountainPreview"
]
```

| Event Type | Trigger | Purpose |
|------------|---------|---------|
| `onLanguage:fountain` | Opening `.fountain` file | Primary activation |
| `onCommand:fountain.*` | Command execution | Early activation for exports |
| `onView:fountain-cheatsheet` | Opening cheatsheet view | View activation |
| `onWebviewPanel:fountainPreview` | Restoring preview panel | Webview serialization |

Sources: [package.json:39-49]()

### Contributed Features

The manifest declares 17 commands, 5 tree views, 1 activity bar container, 1 webview, multiple configuration properties, 1 language definition, and 1 TextMate grammar.

```mermaid
graph TB
    subgraph "package.json contributes"
        Commands["commands: 17 entries"]
        Views["views: 5 tree views"]
        ActBar["viewsContainers: 1 activity bar"]
        Config["configuration: 36 properties"]
        Lang["languages: fountain"]
        Grammar["grammars: fountain.tmLanguage.json"]
        Keys["keybindings: 6 shortcuts"]
    end
    
    subgraph "VS Code Extension Host"
        CmdReg["Command Registry"]
        ViewReg["View Registry"]
        ConfigReg["Configuration Registry"]
        LangReg["Language Registry"]
    end
    
    Commands --> CmdReg
    Views --> ViewReg
    ActBar --> ViewReg
    Config --> ConfigReg
    Lang --> LangReg
    Grammar --> LangReg
    Keys --> CmdReg
```

**Diagram: Package Contributions to VS Code**

Sources: [package.json:52-468]()

---

## Build and Packaging Pipeline

The build process transforms TypeScript source code and webview assets into a distributable package.

### Build Scripts

The `package.json` defines the following build scripts:

| Script | Command | Purpose |
|--------|---------|---------|
| `vscode:prepublish` | `npm run compile` | Pre-packaging hook |
| `compile` | Multi-step process | Full build pipeline |
| `compilewebviews` | `copyfiles` + `webpack` | Webview bundle generation |
| `watch` | `npm run compile` | Development mode |
| `test` | `jest` | Run test suite |

Source: [package.json:470-476]()

### Compilation Pipeline

```mermaid
graph LR
    subgraph "Source Files"
        TS["src/**/*.ts<br/>TypeScript"]
        WebTS["webviews/src/*.ts<br/>Webview TS"]
        WebHTML["webviews/src/*.html"]
        WebCSS["webviews/src/*.css"]
        Fonts["src/courierprime/*.ttf"]
        Texture["src/noisetexture.png"]
        PDFJS["webviews/src/pdfjs/**"]
    end
    
    subgraph "Build Tools"
        TSC["tsc -p ./"]
        WP["webpack --config<br/>stats.webpack.config.js"]
        CP1["copyfiles webviews"]
        CP2["copyfiles fonts"]
        CP3["copyfiles texture"]
        CP4["copyfiles pdfjs"]
    end
    
    subgraph "Output Directory"
        OutJS["out/extension.js"]
        OutWeb["out/webviews/*"]
        OutFonts["out/courierprime/*.ttf"]
        OutTex["out/noisetexture.png"]
        OutPDF["out/webviews/pdfjs/**"]
    end
    
    TS --> TSC
    TSC --> OutJS
    
    WebTS --> WP
    WebHTML --> CP1
    WebCSS --> CP1
    WP --> OutWeb
    CP1 --> OutWeb
    
    Fonts --> CP2
    CP2 --> OutFonts
    
    Texture --> CP3
    CP3 --> OutTex
    
    PDFJS --> CP4
    CP4 --> OutPDF
```

**Diagram: Build Pipeline and Asset Processing**

### Compile Command Breakdown

The `compile` script executes multiple steps sequentially:

```bash
tsc -p ./ && 
npm run compilewebviews && 
copyfiles -u 2 webviews/out/* out/webviews && 
copyfiles -u 1 src/courierprime/*.ttf out && 
copyfiles -u 1 src/noisetexture.png out && 
copyfiles -u 2 "webviews/src/pdfjs/**" out/webviews
```

1. **TypeScript Compilation**: `tsc -p ./` compiles all TypeScript source to `out/` directory
2. **Webview Compilation**: Bundles webview JavaScript with Webpack
3. **Webview Copy**: Copies compiled webview assets to output
4. **Font Copy**: Copies Courier Prime font files
5. **Texture Copy**: Copies noise texture image
6. **PDF.js Copy**: Copies PDF.js library files

Sources: [package.json:471-473]()

---

## Packaged Assets

The VSIX package includes the following asset categories:

### Compiled Extension Code

- `out/extension.js` - Main extension entry point
- `out/**/*.js` - All compiled TypeScript modules
- `out/**/*.map` - Source maps for debugging

### Webview Resources

```
out/webviews/
├── stats.html
├── stats.css
├── stats.js (bundled with D3.js, DataTables)
├── cheatsheet.html
├── preview.html
└── pdfjs/ (PDF.js library)
```

The webview resources are compiled and bundled separately using Webpack:

```json
"compilewebviews": "copyfiles -u 2 webviews/src/*.html webviews/src/*.css webviews/out && webpack --config ./webviews/stats.webpack.config.js"
```

Source: [package.json:472]()

### Font Assets

Courier Prime font family (TTF files) supporting multiple scripts:
- Regular, Bold, Italic, Bold Italic variants
- Extended character support for Cyrillic and other scripts

Copied from: `src/courierprime/*.ttf` → `out/courierprime/*.ttf`

Source: [package.json:473]()

### Texture Asset

`noisetexture.png` - Paper texture for live preview rendering

Source: [package.json:473]()

### Syntax Definition

`syntaxes/fountain.tmLanguage.json` - TextMate grammar for Fountain syntax highlighting

Source: [package.json:462-467](), [syntaxes/fountain.tmLanguage.json:1-353]()

### Third-Party Libraries

**PDF.js** - Mozilla's PDF rendering library (Apache-2.0 License)
- Complete PDF.js distribution copied to `out/webviews/pdfjs/`
- Used by PDF Preview webview

Source: [package.json:473]()

---

## Dependencies

The extension declares two categories of dependencies in package.json.

### Runtime Dependencies

These are bundled in the VSIX and available at runtime:

| Package | Version | Purpose |
|---------|---------|---------|
| `pdfkit` | `^0.12.3` | PDF document generation |
| `textbox-for-pdfkit` | `^0.2.1` | Text layout for PDFKit |
| `font-finder` | `^1.1.0` | System font discovery |
| `username` | `^5.1.0` | User information retrieval |
| `diff` | `^5.0.0` | Text difference calculation |
| `he` | `^1.2.0` | HTML entity encoding/decoding |
| `readability-scores` | `^1.0.8` | Text readability metrics |
| `base64-stream` | `^1.0.0` | Base64 encoding streams |
| `blob` | `0.1.0` | Blob polyfill |
| `@vscode/codicons` | `^0.0.32` | VS Code icon font |
| `vscode-extension-telemetry` | `^0.3.2` | Telemetry reporting |

Sources: [package.json:508-520]()

### Development Dependencies

These are only used during development and not included in the package:

| Package | Purpose |
|---------|---------|
| `typescript` | TypeScript compiler |
| `webpack` + `webpack-cli` | Module bundling |
| `copyfiles` | File copying utility |
| `d3` | Data visualization library (bundled into webviews) |
| `datatables.net` | Table component (bundled into webviews) |
| `jquery` | DOM manipulation (bundled into webviews) |
| `jest` + `ts-jest` | Testing framework |
| `@types/*` | TypeScript type definitions |
| `@vscode/test-web` | Web extension testing |

Sources: [package.json:481-507]()

### Extension Dependencies

BetterFountain declares a dependency on the built-in Git extension:

```json
"extensionDependencies": [
  "vscode.git"
]
```

This ensures the Git extension is available when BetterFountain is activated, enabling integration with version control features.

Source: [package.json:478-480]()

---

## Package Structure

The final VSIX package has the following structure:

```
betterfountain-1.14.0.vsix
├── extension/
│   ├── package.json (manifest)
│   ├── README.md
│   ├── icon.png
│   ├── flaticon.svg
│   ├── language-configuration.json
│   ├── syntaxes/
│   │   └── fountain.tmLanguage.json
│   ├── out/
│   │   ├── extension.js (main entry)
│   │   ├── **/*.js (compiled modules)
│   │   ├── courierprime/*.ttf
│   │   ├── noisetexture.png
│   │   └── webviews/
│   │       ├── stats.html/css/js
│   │       ├── preview.html
│   │       ├── cheatsheet.html
│   │       └── pdfjs/
│   └── node_modules/ (runtime dependencies)
└── [Content_Types].xml
```

```mermaid
graph TB
    subgraph "VSIX Archive"
        Manifest["package.json<br/>Extension Manifest"]
        
        subgraph "Entry Points"
            Main["out/extension.js"]
            Browser["out/extension.js<br/>(same file)"]
        end
        
        subgraph "Assets"
            Syntax["syntaxes/fountain.tmLanguage.json"]
            Icons["icon.png, flaticon.svg"]
            Fonts["out/courierprime/*.ttf"]
            Texture["out/noisetexture.png"]
        end
        
        subgraph "Webviews"
            Stats["out/webviews/stats.*"]
            Preview["out/webviews/preview.html"]
            Cheat["out/webviews/cheatsheet.html"]
            PDFJS["out/webviews/pdfjs/**"]
        end
        
        subgraph "Dependencies"
            Runtime["node_modules/<br/>pdfkit, diff, he, etc."]
        end
    end
    
    Manifest -.->|"main/browser"| Main
    Manifest -.->|"contributes.grammars"| Syntax
    Manifest -.->|"icon"| Icons
    Manifest -.->|"dependencies"| Runtime
    
    Main -->|"loads"| Fonts
    Main -->|"loads"| Texture
    Main -->|"creates"| Stats
    Main -->|"creates"| Preview
    Main -->|"creates"| Cheat
    Preview -->|"uses"| PDFJS
```

**Diagram: VSIX Package Structure and References**

Sources: [package.json:1-521](), [.gitignore:9]()

---

## Distribution

### VS Code Marketplace

The extension is published to the VS Code Marketplace with the identifier `piersdeseilligny.betterfountain`.

- **Publisher**: `piersdeseilligny`
- **Marketplace URL**: https://marketplace.visualstudio.com/items?itemName=piersdeseilligny.betterfountain
- **Repository**: https://github.com/piersdeseilligny/betterfountain

Sources: [package.json:25](), [package.json:18-24](), [README.md:12]()

### Installation Methods

Users can install BetterFountain through:

1. **VS Code Marketplace UI**: Search for "Better Fountain" in the Extensions view
2. **Marketplace Web**: Click "Install" button on the marketplace page
3. **Command Line**: `code --install-extension piersdeseilligny.betterfountain`
4. **VSIX File**: Manual installation from local VSIX file

Source: [README.md:12](), [README.md:107]()

### Version Management

The extension uses semantic versioning (currently `1.14.0`). VS Code automatically checks for updates and prompts users to install new versions when available.

Source: [package.json:9]()

### Publishing Process

The `vscode:prepublish` script hook ensures the extension is fully compiled before packaging:

```json
"vscode:prepublish": "npm run compile"
```

The publisher uses VS Code's `vsce` tool (not included in package.json) to:
1. Run `vscode:prepublish` script
2. Package all files into VSIX
3. Publish to marketplace

Source: [package.json:471]()

---

## Packaging Exclusions

Files and directories excluded from the VSIX package (via `.gitignore` patterns and `.vscodeignore`):

- Source TypeScript files (`src/**/*.ts`)
- Test files (`/tests`)
- Development configuration (`.vscode-test`, `.vscode-test-web`)
- Build artifacts not needed at runtime
- Working directories (`/working`, `/screenplays`)
- Node development dependencies (pruned during packaging)

Source: [.gitignore:1-14]()

---

## Summary

BetterFountain's packaging system creates a VSIX archive containing:

1. **Dual-mode support** via shared `out/extension.js` entry point
2. **Complete manifest** defining all contributions and metadata
3. **Compiled extension code** from TypeScript source
4. **Bundled webview resources** with embedded dependencies
5. **Font and texture assets** for PDF and preview rendering
6. **Syntax definitions** for Fountain language support
7. **Runtime dependencies** for PDF generation and text processing

The build pipeline orchestrates TypeScript compilation, Webpack bundling, and asset copying to produce a complete, distributable package ready for VS Code Marketplace publication.