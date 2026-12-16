<!-- source: DeepWiki mcp.deepwiki.com · repo piersdeseilligny/betterfountain · page 2 Extension Architecture · fetched 2026-11-12 -->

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

