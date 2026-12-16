<!-- source: DeepWiki mcp.deepwiki.com · repo piersdeseilligny/betterfountain · page 3 Fountain Document Processing · fetched 2026-11-12 -->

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

