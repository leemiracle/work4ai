<!-- source: DeepWiki mcp.deepwiki.com · repo lmparppei/Beat · page 10 Document Lifecycle · fetched 2026-11-12 -->

# Document Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Beat/Document Controller/Document Extensions/Document+AdditionalActions.m](Beat/Document Controller/Document Extensions/Document+AdditionalActions.m)
- [Beat/Document Controller/Document Extensions/Document+QuickSettings.swift](Beat/Document Controller/Document Extensions/Document+QuickSettings.swift)
- [Beat/Document Controller/Document Extensions/Document+ThemesAndAppearance.m](Beat/Document Controller/Document Extensions/Document+ThemesAndAppearance.m)
- [Beat/Document Controller/Document Extensions/Document+WindowManagement.h](Beat/Document Controller/Document Extensions/Document+WindowManagement.h)
- [Beat/Document Controller/Document Extensions/Document+WindowManagement.m](Beat/Document Controller/Document Extensions/Document+WindowManagement.m)
- [Beat/Document Controller/Document.h](Beat/Document Controller/Document.h)
- [Beat/Document Controller/Document.m](Beat/Document Controller/Document.m)
- [Beat/User Interface Views/Quick Settings/Base.lproj/BeatQuickSettings.xib](Beat/User Interface Views/Quick Settings/Base.lproj/BeatQuickSettings.xib)
- [Beat/User Interface Views/Quick Settings/BeatQuickSettings.swift](Beat/User Interface Views/Quick Settings/BeatQuickSettings.swift)
- [Beat/User Interface Views/Theme Editor/Base.lproj/ThemeEditor.xib](Beat/User Interface Views/Theme Editor/Base.lproj/ThemeEditor.xib)
- [Beat/User Interface Views/Theme Editor/BeatThemeColorWell.swift](Beat/User Interface Views/Theme Editor/BeatThemeColorWell.swift)
- [Beat/User Interface Views/Theme Editor/ThemeEditor.m](Beat/User Interface Views/Theme Editor/ThemeEditor.m)
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h](Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h)
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m](Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m)
- Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h
- Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m
- Frameworks/BeatParsing/BeatParsing/Parsing/Experiments/ParsingRule.h
- Frameworks/BeatParsing/BeatParsing/Parsing/Experiments/ParsingRule.m
- Frameworks/BeatParsing/BeatParsing/Parsing/Extensions/ContinuousFountainParser+Macros.h
- Frameworks/BeatParsing/BeatParsing/Parsing/Extensions/ContinuousFountainParser+Macros.m
- Frameworks/BeatParsing/BeatParsing/Parsing/Line.m
- Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.h
- Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m
- Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.h
- Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.m

</details>



This page documents the complete lifecycle of a Beat document from creation through loading, editing, saving, and export. Each phase involves coordination between the parser, document controller, settings management, and formatting systems.

For information about the parsing system itself, see [ContinuousFountainParser](#2.1). For details about document settings storage, see [Document Settings and Export Configuration](#2.3). For pagination and export rendering, see [Pagination Engine](#4.1).

---

## Overview

A Beat document progresses through five distinct phases during its lifetime:

| Phase | Entry Point | Primary Components | Output |
|-------|-------------|-------------------|--------|
| **Creation** | User action / File import | `NSDocument`, Template system | Empty or template text |
| **Loading** | `readFromData:ofType:error:` | `BeatDocumentSettings`, `ContinuousFountainParser` | Parsed `Line` objects, loaded settings |
| **Editing** | `textDidChange` | Incremental parser, `BeatEditorFormatting` | Updated lines, formatted text |
| **Saving** | `dataOfType:error:` | `BeatRevisions`, Settings serializer | Fountain file with JSON settings block |
| **Export** | Export action | `BeatExportSettings`, `BeatPagination` | PDF, FDX, RTF, or other formats |

The document lifecycle maintains separation between content (Fountain text) and metadata (JSON settings block), enabling Beat documents to remain compatible with other Fountain editors while preserving editor-specific state.

---

## Document Creation Phase

Documents are created through three pathways: new blank documents, template instantiation, or file import.

### Creation Flow

```mermaid
flowchart TD
    Start[User Action]
    New[New Document]
    Template[From Template]
    Import[Import File]
    
    Start --> New
    Start --> Template
    Start --> Import
    
    New --> Init[Document init]
    Template --> LoadTemplate[Load template .fountain]
    Import --> ImportFDX[FDX Import]
    Import --> ImportFadein[Fadein Import]
    
    LoadTemplate --> Init
    ImportFDX --> Init
    ImportFadein --> Init
    
    Init --> SetBuffer["contentBuffer = text"]
    SetBuffer --> WindowLoad[windowControllerWillLoadNib:]
```

Sources: [Beat/Document Controller/Document.m:240-251]()

### New Document Initialization

When creating a new document, the system:

1. **Instantiates document object** - `NSDocument` subclass `Document` is created
2. **Sets empty buffer** - `contentBuffer` property holds text until text view is ready
3. **Defers parser creation** - Parser initialization happens in `windowControllerWillLoadNib:`
4. **Adds default title page** (optional) - If user preference `BeatSettingAddTitlePageByDefault` is enabled

The `contentBuffer` pattern allows text to be loaded before UI components are initialized, preventing timing issues during document setup.

Sources: [Beat/Document Controller/Document.h:69-247](), [Beat/Document Controller/Document.m:240-270]()

---

## Loading Phase

The loading phase extracts the settings block, parses content, and prepares the document for editing. This phase is marked by `documentIsLoading = YES` to prevent premature saves and formatting operations.

### Loading Phase Flow

```mermaid
flowchart TD
    ReadData["readFromData:ofType:error:"]
    ExtractSettings["readBeatDocumentString:"]
    ParseSettings["BeatDocumentSettings.readSettingsAndReturnRange:"]
    SetBuffer["contentBuffer = cleanedText"]
    
    InitWindow["windowControllerWillLoadNib:"]
    CreateParser["ContinuousFountainParser.initWithString:delegate:"]
    ParseText["parser.parseText:"]
    CreateLines["Create Line objects"]
    
    SetupDoc["setupDocument"]
    LoadFonts["loadFonts"]
    InitFormatting["BeatEditorFormatting.init"]
    RenderDoc["renderDocument"]
    InitialFormat["Initial formatting (async)"]
    
    LoadComplete["loadingComplete"]
    SetupReviews["review.setup"]
    SetupTagging["tagging.setup"]
    RestorePlugins["pluginAgent.restorePlugins"]
    EndLoading["documentIsLoading = NO"]
    
    ReadData --> ExtractSettings
    ExtractSettings --> ParseSettings
    ParseSettings --> SetBuffer
    
    SetBuffer --> InitWindow
    InitWindow --> CreateParser
    CreateParser --> ParseText
    ParseText --> CreateLines
    
    CreateLines --> SetupDoc
    SetupDoc --> LoadFonts
    LoadFonts --> InitFormatting
    InitFormatting --> RenderDoc
    RenderDoc --> InitialFormat
    
    InitialFormat --> LoadComplete
    LoadComplete --> SetupReviews
    SetupReviews --> SetupTagging
    SetupTagging --> RestorePlugins
    RestorePlugins --> EndLoading
```

Sources: [Beat/Document Controller/Document.m:307-476](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:144-161]()

### Settings Block Extraction

Beat documents store metadata in a JSON block at the end of the file, wrapped in Fountain comment syntax:

```
/* If you're seeing this, you can remove the following stuff - BEAT:
{"Revision":{},"Hidden Revisions":[],...}
END_BEAT */
```

The extraction process:

1. **Locate markers** - Search for `JSON_MARKER` and `JSON_MARKER_END` strings
2. **Extract range** - Calculate range from opening marker to closing marker
3. **Parse JSON** - Deserialize JSON between `{` and `}` within the block
4. **Return clean text** - Remove settings range from content, store in `contentBuffer`
5. **Validate integrity** - Compare stored text length with actual length for health check

Sources: [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:18-19](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:239-258]()

### Parser Initialization

The parser is created in `windowControllerWillLoadNib:` before the UI is loaded:

```mermaid
flowchart LR
    InitSettings["BeatDocumentSettings init"]
    CreateParser["ContinuousFountainParser.initWithString:delegate:"]
    SplitLines["Split text by \\n"]
    CreateLineObjects["Create Line objects"]
    ParseType["parseTypeAndFormattingForLine:"]
    UpdateOutline["updateOutline"]
    
    InitSettings --> CreateParser
    CreateParser --> SplitLines
    SplitLines --> CreateLineObjects
    CreateLineObjects --> ParseType
    ParseType --> UpdateOutline
```

The parser performs initial parsing synchronously:

- **Line creation** - Each line of text becomes a `Line` object with position tracking
- **Type detection** - Each line's type (heading, action, dialogue, etc.) is determined
- **Formatting ranges** - Bold, italic, note, and omission ranges are parsed
- **Outline building** - Scene and section hierarchy is constructed
- **UUID assignment** - If `DocSettingHeadingUUIDs` exist, they're assigned to outline elements

Sources: [Beat/Document Controller/Document.m:240-251](), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:118-183](), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:258-306]()

### Document Setup and Rendering

After parser initialization, `setupDocument` prepares the document for editing:

1. **Reset text view** - Set alpha to 0.0 to hide during formatting
2. **Apply text to view** - Transfer `contentBuffer` to text view's `NSTextStorage`
3. **Setup revision tracking** - Initialize `BeatRevisions` system
4. **Initial pagination** - Synchronous pagination pass for preview
5. **Render document** - Apply initial formatting (see below)
6. **Async completion** - Call `loadingComplete` when ready

The rendering process (`renderDocument`) applies formatting either synchronously (small documents) or asynchronously (large documents):

**Small documents (< 100 lines):**
- Format immediately on main thread
- Call `loadingComplete` directly

**Large documents (≥ 100 lines):**
- Show progress panel with `NSProgressIndicator`
- Create `BeatEditorFormatting` instance for initial formatting
- Format in background with batched updates
- Update progress indicator
- Call `loadingComplete` on main thread when done

Sources: [Beat/Document Controller/Document.m:446-536](), [Beat/Document Controller/Document Extensions/Document+InitialFormatting.m:1-100]()

### Loading Complete

The `loadingComplete` method finalizes document setup:

```mermaid
flowchart TD
    ResetChanges["Reset parser.changedIndices"]
    CacheText["Cache attributed string"]
    SetupReviews["review.setup"]
    SetupTagging["tagging.setup"]
    InitTextIO["BeatTextIO.init"]
    SetupAutosave["setupAutosave"]
    RestoreLock["Restore lock status"]
    RestoreSidebar["restoreSidebar"]
    RevealView["textView.animator.setAlphaValue:1.0"]
    SetupLayout["setupLayout"]
    RestorePlugins["pluginAgent.restorePlugins"]
    UpdateViews["updateEditorViewsInBackground"]
    EndLoad["documentIsLoading = NO"]
    MakeEditable["textView.editable = YES"]
    FocusEditor["Focus text view"]
    
    ResetChanges --> CacheText
    CacheText --> SetupReviews
    SetupReviews --> SetupTagging
    SetupTagging --> InitTextIO
    InitTextIO --> SetupAutosave
    SetupAutosave --> RestoreLock
    RestoreLock --> RestoreSidebar
    RestoreSidebar --> RevealView
    RevealView --> SetupLayout
    SetupLayout --> RestorePlugins
    RestorePlugins --> UpdateViews
    UpdateViews --> EndLoad
    EndLoad --> MakeEditable
    MakeEditable --> FocusEditor
```

Key operations:
- **Review system** - Loads review markers from settings
- **Tagging system** - Loads tag definitions and ranges
- **Text I/O** - Initializes `BeatTextIO` for programmatic text manipulation
- **Autosave** - Sets up autosave timer
- **Plugin restoration** - Restores plugins from `DocSettingActivePlugins` that support restoration

Sources: [Beat/Document Controller/Document.m:478-536]()

---

## Editing Phase

During editing, the system maintains synchronization between text view, parser, and formatter through incremental updates. This phase handles all user text modifications, maintaining document state without full re-parsing.

### Editing Phase Architecture

```mermaid
flowchart TD
    UserInput["User Modifies Text"]
    TextChange["textDidChange"]
    ParseChange["parser.parseChangeInRange:withString:"]
    ProcessChange["processLineChanges:"]
    
    Addition["parseAddition:atPosition:"]
    Removal["parseRemovalAt:"]
    CorrectParses["correctParsesInLines:"]
    
    ApplyFormat["formatting.applyFormatChanges"]
    CacheText["attrTextCache = attributedString"]
    CheckOutline["parser.checkForChangesInOutline"]
    UpdateViews["updateEditorViewsInBackground"]
    CreatePreview["previewController.createPreview"]
    UpdatePlugins["pluginAgent.updatePlugins"]
    
    UserInput --> TextChange
    TextChange --> ParseChange
    ParseChange --> ProcessChange
    
    ProcessChange --> Addition
    ProcessChange --> Removal
    
    Addition --> CorrectParses
    Removal --> CorrectParses
    
    CorrectParses --> ApplyFormat
    ApplyFormat --> CacheText
    CacheText --> CheckOutline
    CheckOutline --> UpdateViews
    UpdateViews --> CreatePreview
    CreatePreview --> UpdatePlugins
```

Sources: [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:290-324](), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:332-361]()

### Incremental Parsing

The parser tracks changes using `changedIndices` (`NSMutableIndexSet`) to avoid re-parsing the entire document. When text changes:

1. **Detect change type** - Addition (insertion), removal (deletion), or replacement
2. **Process line changes** - Update `Line` objects for affected ranges
3. **Track indices** - Add changed line indices to `changedIndices`
4. **Correct parses** - Re-parse affected lines and neighbors if needed
5. **Update outline** - Modify outline structure if scene/section lines changed

**Addition handling** (`parseAddition:atPosition:`):
- Locate line at position
- Split line string at insertion point
- Process character-by-character for line breaks (`\n`)
- Create new `Line` objects for each line break
- Adjust positions of subsequent lines
- Add affected indices to `changedIndices`

**Removal handling** (`parseRemovalAt:`):
- Find first and last affected lines
- Calculate intersection with each line's range
- Remove fully-covered lines
- Trim partially-covered lines
- Join lines if line break was removed
- Adjust positions of subsequent lines

Sources: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:362-569]()

### Formatting Updates

`BeatEditorFormatting` applies visual attributes based on parsed line types:

```mermaid
flowchart LR
    GetChanges["Get changedIndices from parser"]
    IterateLines["For each changed line"]
    GetType["Get line.type"]
    ApplyFont["Apply font for type"]
    ApplyColor["Apply color for type"]
    ApplyParagraph["Apply paragraph style"]
    FormatInline["Format bold/italic/underline"]
    FormatNotes["Format notes and omissions"]
    UpdateStorage["Update NSTextStorage"]
    
    GetChanges --> IterateLines
    IterateLines --> GetType
    GetType --> ApplyFont
    ApplyFont --> ApplyColor
    ApplyColor --> ApplyParagraph
    ApplyParagraph --> FormatInline
    FormatInline --> FormatNotes
    FormatNotes --> UpdateStorage
```

The formatter:
- Retrieves style information from `BeatStylesheet`
- Applies font based on line type (e.g., `BeatFontSet.regular` for action, `BeatFontSet.bold` for headings)
- Sets text color from `ThemeManager`
- Applies paragraph style (alignment, indentation, spacing)
- Handles inline formatting (bold, italic, underline via regex ranges)
- Styles notes and omissions with distinct colors

The system avoids reformatting unchanged lines, only processing indices in `parser.changedIndices`.

Sources: [Frameworks/BeatCore/BeatCore/Formatting and Styles/BeatEditorFormatting.m:1-2000]()

### Outline Synchronization

When editing affects scene headings or sections, the outline structure updates:

- **Scene/section detection** - Parser identifies when a line becomes/stops being an outline element
- **Add element** - `addOutlineElement:` inserts into hierarchy
- **Remove element** - `removeOutlineElementForLine:` removes from tree
- **Update element** - Scene number, color, or synopsis changes trigger updates
- **Notify delegates** - Registered outline views receive updates via `checkForChangesInOutline`

The outline uses a hierarchical tree structure (`OutlineScene` objects) with sections as parent nodes and scenes as children. Changes are tracked in `OutlineChanges` object for efficient view updates.

Sources: [Frameworks/BeatParsing/BeatParsing/Parsing/Extensions/ContinuousFountainParser+Outline.m:1-500]()

---

## Saving Phase

The saving phase serializes the document to disk, embedding metadata in a JSON settings block while preserving Fountain compatibility.

### Saving Phase Flow

```mermaid
flowchart TD
    SaveTrigger["User Save / Autosave"]
    DataOfType["dataOfType:error:"]
    CreateFile["createDocumentFile"]
    
    BakeRevisions["bakeRevisions"]
    GetText["parser.screenplayForSaving"]
    ValidateSync["Validate parser/editor sync"]
    StoreLength["Store text length in settings"]
    
    SaveRevisions["Save revision ranges"]
    SaveTags["tagging.saveTags"]
    SaveReviews["Save review ranges"]
    SaveUUIDs["Save outline UUIDs"]
    SavePlugins["Save running plugins"]
    SaveCaret["Save caret position"]
    
    GetSettings["documentSettings.getSettingsString"]
    AppendBlock["Append settings to content"]
    CreateData["Create NSData with UTF8"]
    WriteFile["Write to disk"]
    BackupFile["Create backup"]
    
    DocumentSaved["documentWasSaved"]
    NotifyPlugins["Notify plugins"]
    
    SaveTrigger --> DataOfType
    DataOfType --> CreateFile
    CreateFile --> BakeRevisions
    
    BakeRevisions --> GetText
    GetText --> ValidateSync
    ValidateSync --> StoreLength
    
    StoreLength --> SaveRevisions
    SaveRevisions --> SaveTags
    SaveTags --> SaveReviews
    SaveReviews --> SaveUUIDs
    SaveUUIDs --> SavePlugins
    SavePlugins --> SaveCaret
    
    SaveCaret --> GetSettings
    GetSettings --> AppendBlock
    AppendBlock --> CreateData
    CreateData --> WriteFile
    WriteFile --> BackupFile
    
    BackupFile --> DocumentSaved
    DocumentSaved --> NotifyPlugins
```

Sources: [Beat/Document Controller/Document.m:276-305](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:682-760]()

### Baking Revisions

Before saving, revision markers in `NSTextStorage` are "baked" into `Line` objects:

1. **Enumerate attributes** - Iterate through `NSTextStorage` for `BeatRevisions.attributeKey`
2. **Map to lines** - Find `Line` objects for each revised range
3. **Store revision data** - Add generation/type to line's `revisedRanges` dictionary
4. **Serialize ranges** - Convert to JSON-serializable format

This process converts runtime text attributes into persistent line metadata, allowing revisions to be restored on next load.

Sources: [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:765-768](), [Frameworks/BeatCore/BeatCore/Editor/Revision Tracking/BeatRevisions.m:1-500]()

### Settings Collection

Multiple systems contribute to the settings dictionary:

| System | Setting Key | Content |
|--------|-------------|---------|
| Revisions | `DocSettingRevisions` | Revised ranges per generation |
| Reviews | `DocSettingReviews` | Review marker ranges and content |
| Tagging | `DocSettingTags`, `DocSettingTagDefinitions` | Tag ranges and definitions |
| Outline | `DocSettingHeadingUUIDs` | UUIDs for scenes/sections |
| Plugins | `DocSettingActivePlugins` | Restorable plugin names |
| Editor | `DocSettingCaretPosition` | Caret location for restoration |
| Page Setup | `DocSettingPageSize`, `DocSettingHeader` | Print settings |
| Revision Level | `DocSettingRevisionLevel` | Current revision color |
| Health Check | `DocSettingTextLengthAtSave` | Text length for validation |

Settings are stored in `BeatDocumentSettings.settings` (`NSMutableDictionary`).

Sources: [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:720-748]()

### Settings Block Format

The settings block uses this structure:

```
[screenplay content]

/* If you're seeing this, you can remove the following stuff - BEAT:
{
  "Revision": {...},
  "Tags": {...},
  "Caret Position": 1234,
  ...
}
END_BEAT */
```

The comment syntax ensures:
- **Fountain compatibility** - Other editors ignore the block as a comment
- **Human-readable marker** - Clear indication that content can be removed
- **Machine-parseable** - Predictable delimiters for extraction

The JSON is created via `NSJSONSerialization` and inserted between the markers.

Sources: [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:18-19](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:203-237]()

### Screenplay Text Extraction

`screenplayForSaving` assembles the final text:

1. **Iterate lines** - Process each `Line` object in `parser.lines`
2. **Append string** - Add line's string content
3. **Add line break** - Insert `\n` between lines (except last)
4. **Preserve metadata** - Line objects retain all formatting/type information

The method returns pure Fountain text without any settings block, which is appended separately.

Sources: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:204-240]()

### Data Health Validation

On save, Beat stores `DocSettingTextLengthAtSave` and validates it on load:

```mermaid
flowchart LR
    Save["Save operation"]
    StoreLength["Store content.length"]
    
    Load["Load operation"]
    ReadLength["Read stored length"]
    CompareLength["Compare with actual"]
    Mismatch["Length mismatch?"]
    ShowWarning["Show data health warning"]
    UserChoice["User chooses action"]
    RemoveRanges["Remove all range data"]
    
    Save --> StoreLength
    Load --> ReadLength
    ReadLength --> CompareLength
    CompareLength --> Mismatch
    Mismatch -->|Yes| ShowWarning
    ShowWarning --> UserChoice
    UserChoice -->|Remove data| RemoveRanges
```

This detects data corruption where revision/tag/review ranges may have become invalid due to external editing.

Sources: [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:152-156](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:940-981]()

---

## Export Pipeline

The export pipeline transforms parsed content into various output formats through a multi-stage process involving export settings, pagination, and format-specific rendering.

### Export Flow Overview

```mermaid
flowchart TD
    ExportAction["User Export Action"]
    CreateSettings["BeatExportSettings.operation:delegate:"]
    GatherOptions["Gather print/export options"]
    
    CreatePagination["BeatPagination.init"]
    CreateBlocks["Create BeatPaginationBlocks"]
    CalculateHeights["Calculate block heights"]
    SplitBlocks["Split oversized blocks"]
    AssignPages["Create BeatPaginationPages"]
    
    ChooseFormat{"Export Format"}
    RenderPDF["UIGraphicsPDFRenderer"]
    RenderFDX["FDX XML Generator"]
    RenderRTF["RTF/DOC Converter"]
    RenderHTML["HTML Generator"]
    
    WriteOutput["Write to file"]
    
    ExportAction --> CreateSettings
    CreateSettings --> GatherOptions
    GatherOptions --> CreatePagination
    
    CreatePagination --> CreateBlocks
    CreateBlocks --> CalculateHeights
    CalculateHeights --> SplitBlocks
    SplitBlocks --> AssignPages
    
    AssignPages --> ChooseFormat
    ChooseFormat -->|Print/Preview| RenderPDF
    ChooseFormat -->|Final Draft| RenderFDX
    ChooseFormat -->|Word| RenderRTF
    ChooseFormat -->|Web| RenderHTML
    
    RenderPDF --> WriteOutput
    RenderFDX --> WriteOutput
    RenderRTF --> WriteOutput
    RenderHTML --> WriteOutput
```

Sources: [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.m:62-100](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.swift:1-1000]()

### Export Settings Configuration

`BeatExportSettings` configures the export operation:

**Core settings:**
- `operation` - `BeatExportOperation` enum (ForPrint, ForPreview, ForQuickLook)
- `paperSize` - `BeatPaperSize` enum (BeatA4, BeatUSLetter)
- `printSceneNumbers` - Include/exclude scene numbers
- `hidePageNumbers` - Show/hide page numbers
- `printNotes` - Include/exclude notes in output

**Additional elements:**
- `invisibleElements` - Bitmask for including synopsis, sections, notes
- `revisions` - `NSIndexSet` of visible revision generations
- `styles` - `BeatStylesheet` reference for formatting
- `header` - Custom header text
- `firstPageNumber` - Starting page number

Settings are created via `BeatExportSettings.operation:delegate:` which reads from document settings and user defaults.

Sources: [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.h:21-124](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.m:63-100]()

### Pagination Process

Pagination transforms a linear array of `Line` objects into `BeatPaginationPage` objects containing `BeatPaginationBlock` objects. See [Pagination Engine](#4.1) for detailed information.

Key steps:
1. **Block creation** - Group related lines (e.g., character cue + dialogue)
2. **Height calculation** - Use `NSLayoutManager` to calculate actual rendered heights
3. **Page fitting** - Determine if blocks fit on current page
4. **Block splitting** - Split dialogue/action blocks across pages with proper markers
5. **Page assembly** - Create page objects with positioned blocks

The paginator respects screenplay conventions:
- Keep scene headings with following content
- Maintain minimum 2 lines of dialogue with character cue
- Add `(MORE)` and `(CONT'D)` markers for split dialogue
- Handle dual dialogue column splitting

Sources: [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.swift:1-1000]()

### PDF Rendering

PDF generation uses `UIGraphicsPDFRenderer` (iOS) or manual text fragment drawing (macOS):

1. **Create PDF context** - Initialize with page size from settings
2. **Iterate pages** - Process each `BeatPaginationPage`
3. **Render blocks** - Draw text fragments with proper positioning
4. **Add page numbers** - Draw page numbers at specified location
5. **Add headers** - Draw custom header text if configured
6. **Finalize PDF** - Close context and return data

Scene numbers, revision markers, and custom styling are applied during block rendering.

Sources: [Frameworks/BeatPagination2/BeatPagination2/Rendering/BeatRenderer.swift:1-500]()

### FDX Export

Final Draft FDX format uses XML structure:

1. **Create root elements** - `<FinalDraft>` with document metadata
2. **Iterate lines** - Convert each `Line` to FDX `<Paragraph>` with appropriate `<Type>`
3. **Map line types** - Heading → Scene Heading, Dialogue → Dialogue, etc.
4. **Preserve formatting** - Bold/italic/underline stored as `<Style>` elements
5. **Add scene numbers** - Store in `<SceneProperties>` if present
6. **Write XML** - Serialize to string with proper encoding

FDX export preserves maximum information for Final Draft compatibility.

Sources: [Frameworks/BeatFileExport/BeatFileExport/FDX Export/BeatFDXExport.m:1-1000]()

### Format-Specific Considerations

| Format | Preservation | Limitations | Use Case |
|--------|-------------|-------------|----------|
| **PDF** | Full layout, pagination, styling | Not editable, large file size | Distribution, printing |
| **FDX** | Structure, formatting, scene numbers | Final Draft-specific | Professional screenwriting software |
| **RTF/DOC** | Basic formatting, structure | Limited screenplay conventions | General word processors |
| **HTML** | Structure, basic styling | No pagination | Web display |
| **Fountain** | Complete (via settings block) | Requires Beat for full features | Archival, version control |

Sources: [Frameworks/BeatFileExport/BeatFileExport/]()

---

## Settings Management

Settings are managed through `BeatDocumentSettings`, which provides typed access to document-specific configuration stored as JSON in the Fountain file.

### Settings Architecture

```mermaid
flowchart LR
    SettingKeys["Setting Key Constants"]
    Dictionary["NSMutableDictionary storage"]
    Getters["Typed getters<br/>getBool, getInt, getString"]
    Setters["Typed setters<br/>setBool, setInt, setString"]
    Defaults["Default values"]
    Serializer["JSON serialization"]
    Block["Settings block in file"]
    
    SettingKeys --> Getters
    SettingKeys --> Setters
    Dictionary --> Getters
    Setters --> Dictionary
    Defaults --> Getters
    Dictionary --> Serializer
    Serializer --> Block
```

Sources: [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.h:1-101](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:1-319]()

### Key Setting Categories

**Revision tracking:**
- `DocSettingRevisions` - Revised ranges per generation
- `DocSettingRevisionLevel` - Current revision color index
- `DocSettingHiddenRevisions` - Hidden revision generations

**Page setup:**
- `DocSettingPageSize` - Paper size enum
- `DocSettingPrintSceneNumbers` - Print scene numbers flag
- `DocSettingHidePageNumbers` - Hide page numbers flag
- `DocSettingHeader` - Custom header text
- `DocSettingHeaderAlignment` - Header alignment

**Editor state:**
- `DocSettingCaretPosition` - Last caret position
- `DocSettingSidebarVisible` - Sidebar visibility
- `DocSettingSidebarWidth` - Sidebar width
- `DocSettingLocked` - Document lock status

**Content metadata:**
- `DocSettingTags` - Tag ranges
- `DocSettingTagDefinitions` - Tag type definitions
- `DocSettingReviews` - Review marker ranges
- `DocSettingHeadingUUIDs` - Scene/section identifiers

**Plugins:**
- `DocSettingActivePlugins` - Restorable plugin list

**Health check:**
- `DocSettingTextLengthAtSave` - Content length validation

Sources: [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.h:27-73]()

### Setting Access Pattern

Settings use a typed interface to avoid casting errors:

```
// Setting values
[documentSettings setBool:DocSettingPrintSceneNumbers as:YES];
[documentSettings setInt:DocSettingRevisionLevel as:2];
[documentSettings setString:DocSettingHeader as:@"My Header"];

// Getting values
bool printNumbers = [documentSettings getBool:DocSettingPrintSceneNumbers];
NSInteger level = [documentSettings getInt:DocSettingRevisionLevel];
NSString* header = [documentSettings getString:DocSettingHeader];
```

The system automatically:
- Returns default values if key doesn't exist
- Marks document as changed when setting values
- Validates types to prevent crashes

Sources: [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:145-182]()

### Default Values

Default values are defined in `BeatDocumentSettings.defaultValues`:

```
{
    DocSettingStylesheet: @"Screenplay",
    DocSettingNovelLineHeightMultiplier: @(2.0),
    DocSettingHeaderAlignment: @1,
    DocSettingPrintSceneNumbers: @(true),
    DocSettingContentAlignment: @"",
    DocSettingFirstPageNumber: @1,
    DocSettingPageNumberingMode: @0,
    ...
}
```

When a setting is requested but not present, the default value is returned transparently.

Sources: [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:108-129]()

---

## Threading and Performance

The document lifecycle employs several optimization strategies to maintain responsiveness during editing and formatting operations.

### Threading Model

| Phase | Thread | Rationale |
|-------|--------|-----------|
| Initial parsing | Main | Required for text storage setup |
| Initial formatting (large docs) | Background | Prevents UI freeze |
| Incremental parsing | Main | Text storage must be main-thread |
| Formatting updates | Main | NSTextStorage is not thread-safe |
| Pagination (preview) | Background | CPU-intensive layout calculations |
| PDF rendering | Background | Heavy graphics operations |

The system uses `@synchronized` blocks on `parser.lines` and careful caching of attributed strings to enable safe background access for preview and export operations.

Sources: [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:290-324]()

### Caching Strategy

**Attributed string cache** (`attrTextCache`):
- Updated after every change
- Used by background threads for pagination
- Thread-safe copy of text storage
- Removes `BeatRepresentedLineKey` attributes to avoid reference cycles

**Line lookup optimization**:
- Binary search for line at position
- Circular search starting from last result
- Cached previous lookup results

**Pagination caching**:
- Reuse unchanged pages from previous operations
- Compare line UUIDs to detect reflow stabilization
- Invalidate cache on document settings change

Sources: [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:617-641]()

---

## Error Handling and Recovery

The document lifecycle includes several safety mechanisms to prevent data loss and corruption.

### Sync Validation

The parser and editor can become out of sync if text view modifications aren't properly transmitted. Before saving:

```mermaid
flowchart TD
    CreateFile["createDocumentFile"]
    GetParserText["parser.screenplayForSaving"]
    GetEditorText["self.text"]
    Compare["Compare lengths"]
    Mismatch{"Lengths differ?"}
    LogError["Log error message"]
    UseEditorText["Use editor text instead"]
    ThrowException["Throw NSInternalInconsistencyException"]
    
    CreateFile --> GetParserText
    CreateFile --> GetEditorText
    GetParserText --> Compare
    GetEditorText --> Compare
    Compare --> Mismatch
    Mismatch -->|Yes| LogError
    LogError --> UseEditorText
    Mismatch -->|No| UseEditorText
    UseEditorText --> ThrowException
    ThrowException -.->|content == nil| ThrowException
```

If parser and editor are out of sync, the system logs an error and uses editor text. If even that is nil, it throws an exception to prevent saving corrupted data.

Sources: [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:699-710]()

### Data Corruption Detection

On load, Beat compares stored text length with actual length:

1. Read `DocSettingTextLengthAtSave` from settings
2. Compare with loaded content length
3. If mismatch detected and ranges present:
   - Show data health warning dialog
   - Offer to remove revision/tag/review ranges
   - If accepted, clear all range data

This prevents crashes from invalid ranges after external editing.

Sources: [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:940-981]()

### Save Protection

Multiple layers prevent data loss:

1. **Try-catch in dataOfType:** - Catches serialization exceptions
2. **Data cache** - Falls back to cached data if serialization fails
3. **Exception on nil data** - Crashes rather than writing empty file
4. **Backup system** - Creates timestamped backups on save

Sources: [Beat/Document Controller/Document.m:276-305]()

---

This comprehensive lifecycle documentation covers document flow from creation through export, providing precise code references for each phase. The modular architecture enables platform-specific implementations while sharing core logic through `BeatDocumentBaseController` and the framework hierarchy.