<!-- source: DeepWiki mcp.deepwiki.com · repo lmparppei/Beat · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Beat iOS.xcodeproj/project.pbxproj](Beat iOS.xcodeproj/project.pbxproj)
- [Beat iOS/Extensions/SimulatedTyping.swift](Beat iOS/Extensions/SimulatedTyping.swift)
- [Beat iOS/Extensions/ViewControllerExtensions.swift](Beat iOS/Extensions/ViewControllerExtensions.swift)
- [Beat iOS/Patch Notes/0.3.3.html](Beat iOS/Patch Notes/0.3.3.html)
- [Beat iOS/User Interface Views/Editor/BeatEditorPageView.swift](Beat iOS/User Interface Views/Editor/BeatEditorPageView.swift)
- [Beat iOS/User Interface Views/Editor/BeatEditorSplitView.swift](Beat iOS/User Interface Views/Editor/BeatEditorSplitView.swift)
- [Beat iOS/User Interface Views/Editor/BeatUITextView+Layout.swift](Beat iOS/User Interface Views/Editor/BeatUITextView+Layout.swift)
- [Beat iOS/User Interface Views/Editor/BeatUITextView+Menus+Assistant.swift](Beat iOS/User Interface Views/Editor/BeatUITextView+Menus+Assistant.swift)
- [Beat iOS/User Interface Views/Editor/BeatUITextView.swift](Beat iOS/User Interface Views/Editor/BeatUITextView.swift)
- [Beat iOS/User Interface Views/Editor/Input Assistant/InputAssistantView.swift](Beat iOS/User Interface Views/Editor/Input Assistant/InputAssistantView.swift)
- [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController+TextEvents.m](Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController+TextEvents.m)
- [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.h](Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.h)
- [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m](Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m)
- [Beat iOS/User Interface Views/Outline View/BeatOutlineDataSource.swift](Beat iOS/User Interface Views/Outline View/BeatOutlineDataSource.swift)
- [Beat iOS/User Interface Views/Outline View/BeatiOSOutlineView.swift](Beat iOS/User Interface Views/Outline View/BeatiOSOutlineView.swift)
- [Beat iOS/User Interface Views/Storyboards/Base.lproj/Document.storyboard](Beat iOS/User Interface Views/Storyboards/Base.lproj/Document.storyboard)
- [Beat iOS/User Interface Views/Storyboards/ThemeEditor.storyboard](Beat iOS/User Interface Views/Storyboards/ThemeEditor.storyboard)
- [Beat macOS.xcodeproj/project.pbxproj](Beat macOS.xcodeproj/project.pbxproj)
- Beat/Base.lproj/MainMenu.xib
- Beat/fi.lproj/MainMenu.strings
- Beat/sl.lproj/MainMenu.strings
- Beat/sv.lproj/MainMenu.strings
- README.md
- en.lproj/Localizable.strings
- fi.lproj/Localizable.strings
- sl.lproj/Localizable.strings
- sv.lproj/Localizable.strings

</details>



Beat is an open-source, cross-platform screenplay editor for macOS and iOS that uses the plain-text **Fountain** screenplay format. The application provides distraction-free writing with automatic screenplay formatting, real-time parsing, revision tracking, outlining tools, pagination, and a JavaScript plugin system. Beat is architected as a collection of shared frameworks (`BeatCore`, `BeatParsing`, `BeatPagination2`, `BeatPlugins`, `BeatThemes`, `BeatFileExport`) with platform-specific UI layers for macOS and iOS, enabling substantial code reuse while maintaining native platform conventions.

For information about specific frameworks, see [Framework Organization](#1.2). For architectural details, see [Architecture Overview](#1.1).

## Purpose and Scope

Beat is designed to be a lightweight, feature-rich screenwriting application that avoids vendor lock-in by using the open Fountain format. The application targets screenwriters, filmmakers, and content creators who need professional screenplay formatting tools without the complexity or cost of commercial alternatives. Beat supports the complete screenplay writing workflow from initial outline to final production-ready PDF, including collaborative features like revision tracking and tagging.

**Sources:** [README.md:1-90](), [Beat macOS.xcodeproj/project.pbxproj:1-50]()

---

## Application Architecture

The following diagram shows the high-level system architecture and how the major components interact:

```mermaid
graph TB
    subgraph "Platform Layer"
        macOSApp["macOS App<br/>Document.m<br/>NSDocument-based"]
        iOSApp["iOS App<br/>BeatDocumentViewController<br/>UIDocument-based"]
    end
    
    subgraph "Shared Document Layer"
        BaseController["BeatDocumentBaseController<br/>Cross-platform logic"]
        EditorDelegate["BeatEditorDelegate Protocol<br/>Platform-agnostic interface"]
    end
    
    subgraph "Core Frameworks"
        BeatCore["BeatCore.framework<br/>• BeatLayoutManager<br/>• BeatEditorFormatting<br/>• BeatTextIO<br/>• BeatFontManager"]
        BeatParsing["BeatParsing.framework<br/>• ContinuousFountainParser<br/>• Line / OutlineScene<br/>• BeatDocumentSettings"]
        BeatPagination["BeatPagination2.framework<br/>• BeatPagination<br/>• BeatPaginationManager<br/>• Block splitting"]
        BeatPlugins["BeatPlugins.framework<br/>• BeatPluginManager<br/>• BeatPluginAgent<br/>• JSVirtualMachine"]
        BeatThemes["BeatThemes.framework<br/>• ThemeManager<br/>• BeatDynamicColor"]
        BeatFileExport["BeatFileExport.framework<br/>• FDX/RTF/DOC export"]
    end
    
    subgraph "Text System"
        TextStorage["NSTextStorage<br/>Document content"]
        LayoutManager["BeatLayoutManager<br/>Custom rendering"]
        TextView["BXTextView<br/>NSTextView / UITextView"]
    end
    
    macOSApp --> BaseController
    iOSApp --> BaseController
    BaseController --> EditorDelegate
    
    BaseController --> BeatCore
    BaseController --> BeatParsing
    BaseController --> BeatPagination
    BaseController --> BeatPlugins
    BaseController --> BeatThemes
    
    BeatCore --> TextStorage
    BeatCore --> LayoutManager
    BeatCore --> TextView
    
    TextStorage --> LayoutManager
    LayoutManager --> TextView
    
    style BaseController fill:#e8f4f8
    style BeatCore fill:#f0f8e8
    style BeatParsing fill:#f0f8e8
```

**Sources:** [README.md:13-51](), [Beat macOS.xcodeproj/project.pbxproj:1-100](), [Beat iOS.xcodeproj/project.pbxproj:1-100]()

---

## Core Components and Technologies

### Document Model

| Component | Description | Platform | Key Files |
|-----------|-------------|----------|-----------|
| `BeatDocumentBaseController` | Cross-platform document management base class | Both | `BeatCore/BeatDocumentBaseController` |
| `Document` (macOS) | NSDocument subclass for macOS | macOS | `Beat/Document.m` |
| `BeatDocumentViewController` (iOS) | UIDocument controller for iOS | iOS | `Beat iOS/BeatDocumentViewController.m` |
| `iOSDocument` | UIDocument wrapper | iOS | `Beat iOS/iOSDocument.swift` |

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.h:1-58](), [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:1-280]()

### Text System

Beat uses Apple's TextKit 1 framework for text layout and rendering. The architecture maintains compatibility across both platforms:

```mermaid
graph LR
    Content["Fountain Text<br/>NSString"]
    TextStorage["NSTextStorage<br/>Attributed string"]
    LayoutMgr["BeatLayoutManager<br/>Custom drawing"]
    Container["NSTextContainer<br/>Layout bounds"]
    TextView["BXTextView<br/>Platform wrapper"]
    
    Content --> TextStorage
    TextStorage --> LayoutMgr
    LayoutMgr --> Container
    Container --> TextView
    
    LayoutMgr -.-> CustomDraw["• Scene numbers<br/>• Page breaks<br/>• Revision markers"]
```

- **`NSTextStorage`**: Stores the document's attributed string with formatting attributes
- **`BeatLayoutManager`**: Custom subclass that draws scene numbers, page breaks, and revision markers
- **`NSTextContainer`**: Defines the text layout area (fixed width for screenplay format)
- **`BXTextView`**: Platform compatibility wrapper (`NSTextView` on macOS, `UITextView` on iOS)

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:1-122](), [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:199-210]()

### Parsing System

The `ContinuousFountainParser` class provides real-time, incremental parsing of Fountain markup:

```mermaid
graph TD
    Input["Text Change<br/>NSRange"]
    ChangedIndices["Changed Indices<br/>NSIndexSet"]
    Parser["ContinuousFountainParser<br/>parseChangeInRange:"]
    
    LineArray["Line Objects Array<br/>typed elements"]
    OutlineTree["OutlineScene Tree<br/>hierarchical structure"]
    
    Formatting["BeatEditorFormatting<br/>formatLine:"]
    Attributes["NSAttributedString<br/>fonts, colors, styles"]
    
    Input --> ChangedIndices
    ChangedIndices --> Parser
    Parser --> LineArray
    Parser --> OutlineTree
    LineArray --> Formatting
    Formatting --> Attributes
```

- Parses only changed lines (tracked via `changedIndices`)
- Produces `Line` objects with type classification (heading, action, dialogue, etc.)
- Builds `OutlineScene` hierarchy for navigation
- Triggers formatting updates automatically

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:252-280]()

---

## Key Features Overview

### Fountain Format Support

Beat is a native Fountain editor. The Fountain format is a plain-text markup language for screenplays that is human-readable and version-control friendly. Beat parses Fountain continuously and applies visual formatting in real-time.

| Fountain Element | Line Type | Visual Treatment |
|------------------|-----------|------------------|
| Scene Headings | `heading` | Bold, uppercase, scene numbers |
| Action | `action` | Regular font, full width |
| Character Cues | `character` | Bold, centered indent |
| Dialogue | `dialogue` | Regular font, narrow indent |
| Parentheticals | `parenthetical` | Italic, narrow indent |
| Transitions | `transition` | Bold, right-aligned |
| Notes/Boneyard | `note` / `boneyard` | Hidden or grayed out |

**Sources:** [en.lproj/Localizable.strings:265-290]()

### Cross-Platform Architecture

Beat achieves code reuse through several patterns:

1. **Shared Base Controller**: `BeatDocumentBaseController` contains all platform-agnostic logic
2. **Protocol Abstraction**: `BeatEditorDelegate` defines a common interface for document operations
3. **Type Aliases**: `BeatCompatibility.h` provides platform-neutral types (`BXTextView`, `BXColor`, `BXFont`)
4. **Category/Extension Pattern**: Platform-specific functionality is separated into focused files

```mermaid
graph TB
    subgraph "macOS Implementation"
        DocMac["Document.m<br/>NSDocument subclass"]
        CatWin["Document+WindowManagement.m"]
        CatTheme["Document+ThemesAndAppearance.m"]
        CatMenu["Document+Menus.m"]
    end
    
    subgraph "iOS Implementation"
        DociOS["BeatDocumentViewController.m<br/>UIViewController subclass"]
        ExtText["BeatDocumentViewController+TextEvents.m"]
        ExtKeys["BeatDocumentViewController+KeyCommands.swift"]
        ExtMenu["BeatDocumentViewController+Menus.swift"]
    end
    
    subgraph "Shared Foundation"
        Base["BeatDocumentBaseController<br/>BeatCore.framework"]
        Proto["BeatEditorDelegate Protocol"]
    end
    
    DocMac --> Base
    DociOS --> Base
    
    DocMac --> Proto
    DociOS --> Proto
    
    CatWin -.-> DocMac
    CatTheme -.-> DocMac
    CatMenu -.-> DocMac
    
    ExtText -.-> DociOS
    ExtKeys -.-> DociOS
    ExtMenu -.-> DociOS
```

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:1-280](), [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController+TextEvents.m:1-15]()

### Plugin System

Beat's plugin architecture uses JavaScriptCore to execute user-created extensions:

- **`BeatPluginManager`**: Singleton that discovers, installs, and updates plugins from GitHub repository
- **`BeatPluginAgent`**: Per-document manager that instantiates and coordinates plugins
- **`BeatPlugin`**: Individual plugin instance with isolated `JSVirtualMachine` context
- **Plugin Types**: Tools (one-shot), Import/Export (format conversion), Resident (background services)

Plugins access document functionality through the `BeatEditorDelegate` protocol and receive event callbacks for text changes, saves, and pagination updates.

**Sources:** [Beat macOS.xcodeproj/project.pbxproj:51-52](), [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:144-147]()

### Revision Tracking

Beat includes a revision tracking system that marks changes with color-coded generations (up to 8 levels). Revisions are stored as ranges within `Line` objects and can be:

- Committed (baked into the document)
- Converted between generations
- Cleared selectively
- Exported to Final Draft with preservation

**Sources:** [en.lproj/Localizable.strings:118-134]()

### Localization

Beat supports multiple languages through `.strings` files:

| Language | Code | Coverage |
|----------|------|----------|
| English | `en` | Complete |
| Finnish | `fi` | Complete |
| Swedish | `sv` | Complete |
| Slovenian | `sl` | Complete |

All UI strings use the localization key pattern `"category.item"` (e.g., `"general.cancel"`, `"editor.setSceneNumber"`).

**Sources:** [en.lproj/Localizable.strings:1-339](), [fi.lproj/Localizable.strings:1-274](), [sv.lproj/Localizable.strings:1-449](), [sl.lproj/Localizable.strings:1-338]()

---

## iOS-Specific Implementation

The iOS version of Beat has unique characteristics due to platform constraints and UX patterns:

### Document Browser

iOS uses a `UIDocumentBrowserViewController` for file management, integrated with Files app:

- Template selection on first launch
- iCloud Drive integration
- Recently opened files tracking
- Import from external sources (FDX, Fade In, PDF)

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.h:26]()

### Editor Layout

The iOS editor uses different layout strategies for iPhone vs. iPad:

| Device | Layout Strategy | Scroll Implementation |
|--------|----------------|----------------------|
| iPad | Free-scaling text view inside scroll view | External `BeatScrollView` |
| iPhone | Single full-screen text view | Built-in `UITextView` scrolling |

```mermaid
graph LR
    subgraph "iPad Layout"
        ScrolliPad["BeatScrollView<br/>External container"]
        PageView["BeatPageView<br/>Paper simulation"]
        TextViewiPad["BeatUITextView<br/>Fixed width"]
        
        ScrolliPad --> PageView
        PageView --> TextViewiPad
    end
    
    subgraph "iPhone Layout"
        TextViewPhone["BeatUITextView<br/>Full screen<br/>Self-scrolling"]
    end
```

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:86-122](), [Beat iOS/User Interface Views/Editor/BeatUITextView+Layout.swift:1-17]()

### Input Assistant

iOS includes a custom input accessory view above the keyboard with:

- **Autocomplete suggestions**: Character names and scene headings
- **Quick action buttons**: Add character cue, section, scene heading
- **Mode switching**: Writing mode (suggestions) vs. Editing mode (navigation)

**Sources:** [Beat iOS/User Interface Views/Editor/Input Assistant/InputAssistantView.swift:1-56](), [Beat iOS/User Interface Views/Editor/BeatUITextView+Menus+Assistant.swift:1-89]()

### Split View Controller

The iOS editor uses `BeatEditorSplitViewController` to manage the editor and sidebar:

- **Primary Column**: Outline view (collapsible)
- **Secondary Column**: Editor view
- Adaptive behavior for compact (iPhone) and regular (iPad) size classes

**Sources:** [Beat iOS/User Interface Views/Editor/BeatEditorSplitView.swift:1-24]()

---

## Technology Stack Summary

| Component | Technology | Notes |
|-----------|-----------|-------|
| Language | Objective-C, Swift | Hybrid codebase, gradual Swift adoption |
| Text System | TextKit 1 | NSLayoutManager-based (compatibility with macOS 10.14+) |
| Parsing | Custom Fountain parser | Incremental, real-time updates |
| Scripting | JavaScriptCore | Plugin execution environment |
| UI (macOS) | AppKit | NSDocument architecture |
| UI (iOS) | UIKit | UIDocument architecture |
| File Format | Fountain (.fountain) | Plain text with embedded JSON settings |
| Export Formats | FDX, RTF, DOC, PDF, Outline | Multiple format support |
| Version Control | Git-friendly | Plain text source format |
| License | GPL v3 | Open source |

**Sources:** [README.md:1-90](), [Beat macOS.xcodeproj/project.pbxproj:1-50]()

---

## Document Lifecycle

A Beat document progresses through these phases:

1. **Creation**: New document, template, or import (FDX/Fade In/Celtx/PDF)
2. **Loading**: Parse settings JSON block, instantiate `ContinuousFountainParser`, perform initial formatting
3. **Editing**: Incremental parsing on text changes, real-time formatting updates, background pagination for preview
4. **Saving**: Bake revisions into `Line` objects, serialize settings to JSON, append to content with delimiters (`JSON_MARKER`, `END_BEAT`)
5. **Export**: Create `BeatExportSettings`, full pagination, render to target format (PDF/FDX/RTF/DOC)

Settings are embedded in the Fountain file as a JSON comment block, making documents fully self-contained (revisions, tags, window position, active plugins, etc. are preserved when reopening).

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:252-280]()

---

## Project Organization

The codebase is organized into several key directories:

```
Beat/
├── Beat/                          # macOS application
│   ├── User Interface/            # macOS UI components
│   ├── Document.m                 # Main document controller
│   └── Base.lproj/MainMenu.xib   # Menu definitions
├── Beat iOS/                      # iOS application
│   ├── User Interface Views/      # iOS UI components
│   ├── BeatDocumentViewController # Main document controller
│   └── User Interface Views/Storyboards/
├── BeatCore/                      # Shared core framework
├── BeatParsing/                   # Parser framework
├── BeatPagination2/               # Pagination framework
├── BeatPlugins/                   # Plugin system framework
├── BeatThemes/                    # Theme management framework
├── BeatFileExport/                # Export functionality framework
└── Resources/                     # Shared resources (fonts, templates)
```

**Sources:** [Beat macOS.xcodeproj/project.pbxproj:1-100](), [Beat iOS.xcodeproj/project.pbxproj:1-100]()

---

