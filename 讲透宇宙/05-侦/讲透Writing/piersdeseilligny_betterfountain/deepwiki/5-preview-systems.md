<!-- source: DeepWiki mcp.deepwiki.com · repo piersdeseilligny/betterfountain · page 5 Preview Systems · fetched 2026-11-12 -->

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

