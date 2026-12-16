<!-- source: DeepWiki mcp.deepwiki.com · repo lmparppei/Beat · page 3 BeatCore Framework · fetched 2026-11-12 -->

# BeatCore Framework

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
- [Beat/User Interface Views/Theme Editor/Base.lproj/ThemeEditor.xib](Beat/User Interface Views/Theme Editor/Base.lproj/ThemeEditor.xib)
- [Beat/User Interface Views/Theme Editor/BeatThemeColorWell.swift](Beat/User Interface Views/Theme Editor/BeatThemeColorWell.swift)
- [Beat/User Interface Views/Theme Editor/ThemeEditor.m](Beat/User Interface Views/Theme Editor/ThemeEditor.m)
- CHANGELOG.md
- Frameworks/BeatCore/BeatCore.xcodeproj/project.pbxproj
- Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h](Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h)
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m](Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m)
- [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.h](Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.h)
- [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m](Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m)
- Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.h
- Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m
- Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.h
- Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.m
- [Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.h](Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.h)
- [Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.m](Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.m)
- Frameworks/BeatParsing/BeatParsing/Categories/BeatLineTypeSet.swift
- Frameworks/BeatParsing/BeatParsing/Categories/BeatWeakLine.swift

</details>



**BeatCore** is the central framework providing cross-platform editor functionality for Beat. It contains the document controller base classes, text formatting engine, custom layout manager, text manipulation API, and compatibility layer that enable shared code between macOS and iOS applications. For information about parsing Fountain syntax and maintaining document structure, see [BeatParsing Framework](#2). For page layout and PDF generation, see [BeatPagination2 Framework](#4).

The framework's architecture separates platform-agnostic business logic from OS-specific UI implementation, allowing approximately 80% code reuse between macOS and iOS ports while maintaining native platform conventions.


## Framework Structure

```mermaid
graph TB
    subgraph "BeatCore Framework"
        subgraph "Document Management"
            BaseController["BeatDocumentBaseController<br/>(Cross-platform base)"]
            Settings["BeatDocumentSettings"]
            TextIO["BeatTextIO<br/>(Text manipulation API)"]
        end
        
        subgraph "Editor View System"
            EditorDelegate["BeatEditorDelegate Protocol<br/>(Platform interface)"]
            Formatting["BeatEditorFormatting<br/>(Apply styles/colors)"]
            LayoutManager["BeatLayoutManager<br/>(Custom rendering)"]
        end
        
        subgraph "Utilities"
            UserDefaults["BeatUserDefaults<br/>(Settings manager)"]
            Compatibility["BeatCompatibility.h<br/>(Type aliases)"]
            Localization["BeatLocalization"]
            Revisions["BeatRevisions<br/>BeatRevisionItem"]
        end
        
        subgraph "Extensions"
            NSTextViewUX["NSTextView+UX<br/>(Cross-platform text view)"]
            WeakLine["BeatWeakLine<br/>(Weak reference wrapper)"]
        end
    end
    
    subgraph "External Dependencies"
        BeatParsing["BeatParsing.framework<br/>Parser, Line, OutlineScene"]
        BeatThemes["BeatThemes.framework<br/>Colors, Fonts"]
        TextKit["TextKit 1/2<br/>NSTextStorage, NSLayoutManager"]
    end
    
    BaseController --> Settings
    BaseController --> TextIO
    BaseController --> EditorDelegate
    
    Formatting --> EditorDelegate
    LayoutManager --> EditorDelegate
    
    Formatting --> WeakLine
    
    BaseController --> BeatParsing
    BaseController --> BeatThemes
    Formatting --> BeatParsing
    LayoutManager --> BeatParsing
    
    LayoutManager --> TextKit
    Formatting --> TextKit
    
    style BaseController fill:#d4edda
    style EditorDelegate fill:#fff3cd
    style Formatting fill:#e1f5ff
    style LayoutManager fill:#ffe1e1
```

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:1-267](), [Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h:1-375](), [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.h:1-94](), [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.h:1-32]()


## Core Components

BeatCore organizes functionality into distinct layers:

| Component | Files | Responsibility |
|-----------|-------|----------------|
| **Document Controller** | `BeatDocumentBaseController.m/h` | Document lifecycle, loading/saving, parser integration, text caching |
| **Editor Formatting** | `BeatEditorFormatting.m/h` | Applying paragraph styles, fonts, colors, inline formatting (bold/italic/underline) |
| **Layout Manager** | `BeatLayoutManager.m/h` | Custom text rendering: scene numbers, page breaks, revision markers, uppercase transformation |
| **Text I/O** | `BeatTextIO.m/h` | Programmatic text manipulation: inserting, removing, moving scenes |
| **Editor Delegate** | `BeatEditorDelegate.h` | Protocol defining editor interface for platform-agnostic access |
| **User Defaults** | `BeatUserDefaults.m/h` | Application and document settings with backward compatibility |
| **Compatibility Layer** | `BeatCompatibility.h`, `NSTextView+UX.m/h` | Type aliases and extensions for cross-platform code |

**Sources:** [Frameworks/BeatCore/BeatCore.xcodeproj/project.pbxproj:1-100](), Framework file organization


## Cross-Platform Architecture

BeatCore achieves code reuse through multiple architectural patterns:

```mermaid
graph TB
    subgraph "macOS Application"
        Document["Document<br/>(NSDocument subclass)"]
        MacUI["macOS UI Components<br/>BeatTextView, NSWindow"]
    end
    
    subgraph "iOS Application"
        iOSDoc["BeatDocumentViewController<br/>(UIViewController subclass)"]
        iOSUI["iOS UI Components<br/>BeatUITextView, UIWindow"]
    end
    
    subgraph "Shared Base Class"
        BaseController["BeatDocumentBaseController<br/>• Document loading/saving<br/>• Parser integration<br/>• Settings management<br/>• Text caching<br/>• Pagination coordination"]
    end
    
    subgraph "Shared Protocols"
        EditorDelegate["BeatEditorDelegate<br/>• Text view access<br/>• Formatting control<br/>• Parser data<br/>• Plugin support"]
        
        DocumentSettings["BeatDocumentSettingDelegate<br/>BeatExportSettingDelegate"]
    end
    
    subgraph "Compatibility Layer"
        TypeAliases["BeatCompatibility.h<br/>BXTextView = NS/UITextView<br/>BXColor = NS/UIColor<br/>BXFont = NS/UIFont"]
        
        Extensions["NSTextView+UX<br/>.text/.string<br/>.attributedText/.attributedString"]
    end
    
    Document --> BaseController
    iOSDoc --> BaseController
    
    Document -.implements.-> EditorDelegate
    iOSDoc -.implements.-> EditorDelegate
    
    BaseController -.conforms to.-> DocumentSettings
    
    MacUI --> TypeAliases
    iOSUI --> TypeAliases
    
    MacUI --> Extensions
    iOSUI --> Extensions
    
    style BaseController fill:#d4edda
    style EditorDelegate fill:#fff3cd
    style TypeAliases fill:#ffe1e1
```

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:84-89](), [Frameworks/BeatCore/BeatCore/BeatCompatibility.h:1-50](), [Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.h:1-30]()

### Compatibility Mechanisms

**Type Aliases** ([Frameworks/BeatCore/BeatCore/BeatCompatibility.h:1-50]()):
```
BXTextView → NSTextView (macOS) | UITextView (iOS)
BXColor → NSColor (macOS) | UIColor (iOS)  
BXFont → NSFont (macOS) | UIFont (iOS)
BXWindow → NSWindow (macOS) | UIWindow (iOS)
```

**Property Bridging** ([Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.m:1-50]()):
- macOS: `.text` property bridges to native `.string`
- iOS: `.string` property bridges to native `.text`  
- macOS: `.attributedText` bridges to `.attributedString`
- iOS: `.attributedString` bridges to `.attributedText`

**Protocol-Based Abstraction** ([Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h:94-355]()):
Platform-specific implementations conform to `BeatEditorDelegate`, allowing shared components to interact without knowing the underlying OS. Methods like `getTextView`, `textStorage`, `layoutManager` provide uniform access to platform-specific objects.


## Editor Formatting Pipeline

The formatting system applies visual styles to parsed `Line` objects in the editor:

```mermaid
flowchart LR
    subgraph "Input"
        Parser["ContinuousFountainParser<br/>.changedIndices"]
        Line["Line Objects<br/>type, ranges, flags"]
    end
    
    subgraph "BeatEditorFormatting"
        ApplyChanges["applyFormatChanges<br/>Process changed indices"]
        FormatLine["formatLine:firstTime:<br/>Single line formatter"]
        
        ParagraphStyle["paragraphStyleFor:<br/>Calculate margins/indents"]
        FontFamily["fontFamilyForLine:<br/>Select font"]
        InlineFormat["applyInlineFormatting<br/>Bold/italic/underline"]
        TextColor["setTextColorFor:<br/>Element colors"]
    end
    
    subgraph "NSTextStorage"
        Attributes["Attributed String<br/>• NSParagraphStyleAttributeName<br/>• NSFontAttributeName<br/>• NSForegroundColorAttributeName<br/>• BeatRepresentedLineKey"]
    end
    
    subgraph "BeatLayoutManager"
        DrawGlyphs["drawGlyphsForGlyphRange<br/>Custom rendering"]
        DrawBackground["drawBackgroundForGlyphRange<br/>Tags, revisions"]
        GenerateGlyphs["shouldGenerateGlyphs<br/>Uppercase, hide markup"]
    end
    
    Parser --> ApplyChanges
    Line --> FormatLine
    
    ApplyChanges --> FormatLine
    
    FormatLine --> ParagraphStyle
    FormatLine --> FontFamily
    FormatLine --> InlineFormat
    FormatLine --> TextColor
    
    ParagraphStyle --> Attributes
    FontFamily --> Attributes
    InlineFormat --> Attributes
    TextColor --> Attributes
    
    Attributes --> DrawGlyphs
    Attributes --> DrawBackground
    Attributes --> GenerateGlyphs
    
    style FormatLine fill:#d4edda
    style DrawGlyphs fill:#ffe1e1
```

**Sources:** [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:88-539](), [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:99-156]()

### Formatting Stages

**1. Change Detection** ([Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:90-106]()):
The parser maintains `changedIndices` (an `NSIndexSet`). `BeatEditorFormatting` dequeues each changed index and formats the corresponding line.

**2. Paragraph Style Calculation** ([Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:118-229]()):
Creates `NSMutableParagraphStyle` with:
- Line height from stylesheet (scaled for fonts)
- Left/right margins (simulated as `firstLineHeadIndent`, `headIndent`, `tailIndent`)
- Special cases: title page sub-fields, sub-sections, fresh paragraph unindenting

Styles are cached in a two-dimensional dictionary keyed by `[paperSize][lineType]` for reuse.

**3. Font Application** ([Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:675-706]()):
Selects font family from stylesheet's `RenderStyle`, applies size scaling. Special handling for section/synopsis fonts. Only resets font when family changes to avoid unnecessary work.

**4. Inline Formatting** ([Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:541-604]()):
Applies traits (bold/italic/underline) from `Line.boldRanges`, `Line.italicRanges`, etc. On iOS, manually creates fonts with traits (TextKit 1 limitation). On macOS, uses `applyFontTraits:range:`.

**5. Text Color** ([Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:743-882]()):
Sets `NSForegroundColorAttributeName` based on:
- Element type (dialogue, headings, sections)
- User color assignments (`[[COLOR red]]`)
- Character gender-based highlighting
- Omitted/invisible text


## Custom Layout Manager

`BeatLayoutManager` extends `NSLayoutManager` to provide screenplay-specific rendering not possible with standard TextKit:

```mermaid
flowchart TB
    subgraph "NSLayoutManager Delegate Methods"
        DrawGlyphs["drawGlyphsForGlyphRange:atPoint:<br/>Draw overlays"]
        DrawBG["drawBackgroundForGlyphRange:atPoint:<br/>Draw highlights"]
        GenGlyphs["shouldGenerateGlyphs:properties:...<br/>Transform glyphs"]
    end
    
    subgraph "Custom Rendering Operations"
        SceneNumbers["drawSceneNumberForLine:rect:inset:<br/>Left-aligned scene #"]
        PageBreaks["drawPageSeparators:<br/>Pagination lines"]
        Markers["drawMarkerForLine:rect:inset:<br/>Color-coded flags"]
        Beats["drawBeat:rect:inset:<br/>Story beat icons"]
        RevMarkers["Revision Markers<br/>Right-side asterisks"]
        Tags["Tag Backgrounds<br/>Rounded rects"]
    end
    
    subgraph "Glyph Transformation"
        Uppercase["CFStringUppercase<br/>Headings, characters"]
        HideMarkup["NSGlyphPropertyNull<br/>Formatting characters"]
        Folding["Hide Folded Sections"]
    end
    
    DrawGlyphs --> SceneNumbers
    DrawGlyphs --> PageBreaks
    DrawGlyphs --> Markers
    DrawGlyphs --> Beats
    
    DrawBG --> RevMarkers
    DrawBG --> Tags
    
    GenGlyphs --> Uppercase
    GenGlyphs --> HideMarkup
    GenGlyphs --> Folding
    
    style DrawGlyphs fill:#d4edda
    style GenGlyphs fill:#fff3cd
```

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:99-926]()

### Key Rendering Methods

**Scene Number Drawing** ([Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:506-546]()):
```
1. Get line bounding rect
2. Calculate position at X_OFFSET from left margin
3. Draw string using fonts.regular with sceneNumberStyle (right-aligned)
4. Apply line color if set
```

**Page Separator Drawing** ([Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:209-273]()):
For each page break in `pageBreaksMap`:
- Draw horizontal line at break position
- Handle mid-element breaks with bezier path showing line wrap
- Display page number in right margin if enabled

**Glyph Generation** ([Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:842-926]()):
Transforms text for visual presentation:
- **Uppercase**: Scene headings, character cues (`CFStringUppercase`)
- **Hidden markup**: Fountain formatting characters (`NSGlyphPropertyNull` on indices from `line.formattingRangesWithGlobalRange`)
- **Whitespace bullets**: Lines with only spaces display `•` instead

The method uses `GetGlyphsForCharacters` helper and `setGlyphs:properties:characterIndexes:font:forGlyphRange:` to replace standard glyphs.

**Background Drawing** ([Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:307-487]()):
Enumerates line fragments, drawing:
- Tag backgrounds: rounded rects with tag color
- Revision markers: asterisks in right margin (`markerFor:` creates cached attributed strings)
- Review highlights: yellow background with underline
- Search highlights: from `line.highlightRanges`


## Text Storage Attributes

BeatCore defines custom attributes stored in `NSTextStorage`:

| Attribute Key | Value Type | Purpose |
|--------------|------------|---------|
| `BeatRepresentedLineKey` | `BeatWeakLine` | Links text range to `Line` object |
| `BeatRevisions.attributeKey` | `BeatRevisionItem` | Tracks revision generation and type |
| `BeatReview.attributeKey` | `BeatReviewItem` | Stores review comments and ranges |
| `BeatTagging.attributeKey` | `BeatTag` | Character/prop/etc. tag metadata |
| `@"BeatFolded"` | `NSNumber` (bool) | Marks collapsed section content |

**Represented Line** ([Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:392-403]()):
The `BeatRepresentedLineKey` attribute uses `BeatWeakLine` wrapper ([Frameworks/BeatParsing/BeatParsing/Categories/BeatWeakLine.swift:1-34]()) to maintain a weak reference to the parsed `Line` object. This allows layout manager to access line metadata during rendering without creating retain cycles.

**Sources:** [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:41-42](), [Frameworks/BeatParsing/BeatParsing/Categories/BeatWeakLine.swift:1-34](), [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:109-156]()


## Document Lifecycle Integration

```mermaid
sequenceDiagram
    participant App as Platform App<br/>(Document/BeatDocumentViewController)
    participant Base as BeatDocumentBaseController
    participant Parser as ContinuousFountainParser
    participant Format as BeatEditorFormatting
    participant Layout as BeatLayoutManager
    participant Storage as NSTextStorage
    
    App->>Base: readBeatDocumentString(text)
    Base->>Base: Extract settings block
    Base->>Base: Set contentBuffer
    
    App->>Base: Initialize parser
    Base->>Parser: initWithString:delegate:
    Parser->>Parser: Parse all lines
    
    App->>Format: formatAllLines
    loop For each line
        Format->>Parser: Get line at index
        Format->>Format: Calculate paragraph style
        Format->>Storage: Add attributes
        Format->>Format: Apply inline formatting
    end
    
    Note over App,Storage: User edits text
    
    Storage->>Parser: textStorage:willProcessEditing:range:
    Parser->>Parser: Update changed lines
    Parser->>Parser: Add indices to changedIndices
    
    App->>Base: textDidChange
    Base->>Format: applyFormatChanges
    loop While changedIndices not empty
        Format->>Parser: Get line at changed index
        Format->>Storage: Update attributes
    end
    
    Layout->>Storage: drawGlyphsForGlyphRange:
    Layout->>Storage: Enumerate BeatRepresentedLineKey
    Layout->>Layout: Draw scene numbers, markers
```

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:143-161](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:290-324](), [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:90-106]()


## Key Classes and Protocols

### BeatDocumentBaseController

**File:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:85-267]()

Cross-platform base class providing:
- **Document I/O:** `readBeatDocumentString:`, `createDocumentFile`, `revertToText:`
- **Parser Integration:** `parser` property, `lineWasRemoved:`, `textDidChange`
- **Settings Management:** `documentSettings`, `pageSize`, `exportSettings`
- **Text Access:** `text`, `contentBuffer`, `attrTextCache`, `selectedRange`
- **Formatting Control:** `formatting` property, `formatLine:`, `ensureLayout`
- **Pagination Coordination:** `pagination`, `paginateAt:sync:`, `paginationFinished:indices:pageBreaks:`

Platform-specific implementations:
- **macOS:** `Document` (NSDocument subclass) [Beat/Document Controller/Document.h:66-262]()
- **iOS:** `BeatDocumentViewController` (UIViewController subclass)

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:85-267](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:1-950]()


### BeatEditorDelegate Protocol

**File:** [Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h:94-355]()

Defines the interface between document controller and editor components. Key methods:

| Category | Methods/Properties |
|----------|-------------------|
| **Text View Access** | `getTextView`, `textStorage`, `layoutManager` |
| **Parser Data** | `parser`, `currentLine`, `currentScene`, `outline` |
| **Formatting Control** | `formatting`, `editorStyles`, `fonts`, `formatLine:` |
| **Editor State** | `selectedRange`, `mode`, `characterInput`, `revisionMode` |
| **Pagination** | `pagination`, `invalidatePreview`, `resetPreview` |
| **Plugin Support** | `runningPlugins`, `pluginAgent` |
| **View Registration** | `registerEditorView:`, `registerSceneOutlineView:` |

Both `Document` (macOS) and `BeatDocumentViewController` (iOS) conform to this protocol, allowing shared frameworks to interact with either implementation identically.

**Sources:** [Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h:94-355]()


### BeatEditorFormatting

**File:** [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.h:29-92]()

Manages editor text styling:

**Public Methods:**
- `applyFormatChanges`: Processes parser's `changedIndices` queue
- `formatLine:`: Formats single line (checks cache to avoid redundant work)
- `formatLine:firstTime:`: Formats line, optionally forcing font change
- `formatAllLines`: Reformats entire document
- `formatAllLinesOfType:`: Reformats specific element type
- `resetSizing`: Reapplies all paragraph styles (after paper size change)

**Internal Methods:**
- `paragraphStyleFor:`: Creates cached paragraph style
- `fontFamilyForLine:`: Selects font from stylesheet
- `applyInlineFormatting:reset:textStorage:`: Applies bold/italic/underline
- `setTextColorFor:`: Sets foreground color based on element type

**Properties:**
- `delegate`: Weak reference to `BeatEditorDelegate`
- `staticParser`: Alternative parser for non-editor formatting
- `didProcessForcedCharacterCue`: Flag to prevent re-parsing iOS character cue changes

**Sources:** [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.h:29-92](), [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:1-1300]()


### BeatLayoutManager

**File:** [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.h:21-29]()

Custom layout manager for screenplay rendering:

**Properties:**
- `editorDelegate`: Weak reference to editor delegate
- `pageBreaksMap`: `NSMapTable<Line*, NSArray*>` mapping lines to page breaks (location + page number)

**Key Methods:**
- `drawGlyphsForGlyphRange:atPoint:`: Renders scene numbers, markers, beats, page breaks
- `drawBackgroundForGlyphRange:atPoint:`: Renders tag/revision highlights
- `layoutManager:shouldGenerateGlyphs:...`: Transforms glyphs (uppercase, hide markup)
- `updatePageBreaks:`: Updates page break map from pagination results

**Platform Differences:**
Uses preprocessor macros for cross-platform coordinate types ([Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:37-70]()):
```
#if TARGET_OS_IOS
    #define BXPoint CGPoint
    #define BXRectFill UIRectFill
    #define BXBezierPath UIBezierPath
#else
    #define BXPoint NSPoint
    #define BXRectFill NSRectFill
    #define BXBezierPath NSBezierPath
#endif
```

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.h:21-29](), [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:1-1000]()


### BeatUserDefaults

**File:** [Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.h:13-140]()

Singleton managing application preferences with backward compatibility:

**Setting Keys** (selected examples):
```
BeatSettingShowPageNumbers
BeatSettingShowSceneNumbers
BeatSettingHideFountainMarkup
BeatSettingAutocomplete
BeatSettingDefaultPageSize
BeatSettingShowRevisions
BeatSettingFontStyle (0=Serif, 1=SansSerif, 2=Courier)
```

**Methods:**
- `getBool:`, `getInteger:`, `getFloat:`, `get:`: Retrieve settings with defaults
- `saveBool:forKey:`, `saveInteger:forKey:`, `save:forKey:`: Persist settings
- `toggleBool:`: Flip boolean setting
- `readUserDefaultsFor:`: Populate target object's properties from defaults
- `saveSettingsFrom:`: Persist target object's properties to defaults

**Backward Compatibility:**
Maps modern keys to legacy keys ([Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.m:125-209]()):
```objc
@{
    BeatSettingShowPageNumbers: @[@"Show Page Numbers", @YES],
    BeatSettingHideFountainMarkup: @[@"Hide Fountain Markup", @NO],
    ...
}
```

**Sources:** [Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.h:13-140](), [Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.m:1-435]()


## Integration with Other Frameworks

```mermaid
graph LR
    subgraph "BeatCore"
        BaseCtrl["BeatDocumentBaseController"]
        Fmt["BeatEditorFormatting"]
        Layout["BeatLayoutManager"]
    end
    
    subgraph "BeatParsing"
        Parser["ContinuousFountainParser"]
        Line["Line"]
        Outline["OutlineScene"]
        Settings["BeatDocumentSettings"]
    end
    
    subgraph "BeatThemes"
        ThemeManager["ThemeManager"]
        DynColor["DynamicColor"]
        Fonts["BeatFontManager"]
    end
    
    subgraph "BeatPagination2"
        PaginationMgr["BeatPaginationManager"]
        Pagination["BeatPagination"]
    end
    
    subgraph "BeatPlugins"
        Agent["BeatPluginAgent"]
        Plugin["BeatPlugin"]
    end
    
    BaseCtrl -- "parser" --> Parser
    BaseCtrl -- "documentSettings" --> Settings
    BaseCtrl -- "pagination" --> PaginationMgr
    
    Fmt -- "parser.lines" --> Line
    Fmt -- "delegate.editorStyles" --> ThemeManager
    Fmt -- "fonts" --> Fonts
    
    Layout -- "line.type, .sceneNumber" --> Line
    Layout -- "colors" --> ThemeManager
    
    PaginationMgr -- "creates" --> Pagination
    Pagination -- "reads" --> Line
    Pagination -- "reads" --> Outline
    
    BaseCtrl -- "pluginAgent" --> Agent
    Agent -- "manages" --> Plugin
    
    style BaseCtrl fill:#d4edda
    style Fmt fill:#e1f5ff
    style Layout fill:#ffe1e1
```

**Dependencies:**
- **BeatParsing:** Required for `ContinuousFountainParser`, `Line`, `OutlineScene`, `BeatDocumentSettings`
- **BeatThemes:** Required for `ThemeManager`, `DynamicColor`, `BeatFontManager` (color and font management)
- **BeatPagination2:** Optional, accessed via delegate methods for pagination control
- **BeatPlugins:** Optional, `BeatPluginAgent` property provides plugin system integration

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:1-30](), [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:1-25](), [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:1-30]()


## Performance Optimizations

**Paragraph Style Caching** ([Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:163-228]()):
Styles stored in `paragraphStyles[paperSize][lineType]` dictionary. Only recalculated when:
- Line type changes
- Paper size changes
- Stylesheet reloaded

**Font Change Detection** ([Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:687-705]()):
Enumerates existing fonts in range. Only resets font attribute when family actually differs, avoiding unnecessary attribute updates.

**Incremental Formatting** ([Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:90-106]()):
Only formats lines in `parser.changedIndices`, not entire document. Parser tracks changes during editing and queues affected line indices.

**Lazy Layout** ([Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:99-156]()):
`drawGlyphsForGlyphRange:` only processes lines intersecting the visible range, skipping out-of-view content.

**Attribute Caching** ([Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:541-604]()):
Compares `line.attributedStringForFDX` to cached `line.formattedString` to avoid re-applying unchanged inline formatting.

**Sources:** Various optimization patterns throughout BeatCore framework files


## Thread Safety

**Main Thread Requirements:**
- `textView`, `textStorage`, `layoutManager` access
- `selectedRange` property
- `formatLine:` and formatting operations

**Background Thread Support:**
- `attrTextCache` property provides safe attributed text access
- `createDocumentFile` can execute on background thread (makes copy of lines array)
- Parser lookups use `.safeOutline` for thread-safe access

**Synchronization:**
The `contentBuffer` property stores text during document loading before text view initialization, allowing asynchronous document opening.

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:604-641](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:682-751]()

---

