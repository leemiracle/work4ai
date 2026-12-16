# Page: Overview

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

# Page: Architecture Overview

# Architecture Overview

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
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h](Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h)
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m](Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m)
- README.md

</details>



## Purpose and Scope

This page presents the high-level architecture of Beat, a cross-platform screenplay editor supporting macOS and iOS. It describes how the major frameworks, document controllers, text editing systems, and platform-specific implementations fit together to create a unified application. 

For detailed information about specific frameworks, see [Framework Organization](#1.2). For the parsing system specifically, see [BeatParsing Framework](#2). For text editing internals, see [BeatCore Framework](#3).

---

## System Architecture

Beat's architecture follows a modular, framework-based design where shared business logic resides in cross-platform frameworks while platform-specific code exists in top-level application targets. This allows substantial code reuse (estimated 80-90%) between macOS and iOS while accommodating platform conventions.

### Framework Dependency Graph

```mermaid
graph TB
    macOSApp["Beat macOS<br/>(NSDocument)"]
    iOSApp["Beat iOS<br/>(UIDocument)"]
    
    BeatCore["BeatCore.framework<br/>Document Base • Layout • Formatting • Text I/O"]
    BeatParsing["BeatParsing.framework<br/>ContinuousFountainParser • Line • OutlineScene"]
    BeatPagination["BeatPagination2.framework<br/>BeatPaginationManager • BeatPagination"]
    BeatPlugins["BeatPlugins.framework<br/>BeatPluginAgent • BeatPlugin"]
    BeatThemes["BeatThemes.framework<br/>ThemeManager • BeatThemeColorWell"]
    BeatFileExport["BeatFileExport.framework<br/>FDX • RTF • DOC Export"]
    
    JSCore["JavaScriptCore.framework"]
    WebKit["WebKit.framework"]
    TextKit["TextKit 1"]
    AppKit["AppKit"]
    UIKit["UIKit"]
    
    macOSApp --> BeatCore
    macOSApp --> BeatPlugins
    macOSApp --> AppKit
    
    iOSApp --> BeatCore
    iOSApp --> BeatPlugins
    iOSApp --> UIKit
    
    BeatCore --> BeatParsing
    BeatCore --> BeatThemes
    BeatCore --> BeatPagination
    BeatCore --> TextKit
    
    BeatPlugins --> JSCore
    BeatPlugins --> WebKit
    BeatPlugins --> BeatCore
    
    BeatFileExport --> BeatParsing
    BeatFileExport --> BeatCore
    
    BeatPagination --> BeatParsing
    BeatPagination --> TextKit
```

**Sources:** [Beat macOS.xcodeproj/project.pbxproj:10-186](), [Beat iOS.xcodeproj/project.pbxproj:9-174]()

---

## Document Controller Architecture

Beat uses a base class pattern to share document management logic across platforms while allowing platform-specific UI integration.

### Document Controller Class Hierarchy

```mermaid
graph TB
    BeatDocumentBaseController["BeatDocumentBaseController<br/>readBeatDocumentString • createDocumentFile<br/>parser • documentSettings • formatting"]
    
    Document["Document : NSDocument<br/>(macOS)"]
    BeatDocumentViewController["BeatDocumentViewController : UIViewController<br/>(iOS)"]
    
    BeatEditorDelegate["<<protocol>> BeatEditorDelegate<br/>text • selectedRange • currentLine<br/>getTextView • addToChangeCount"]
    
    BeatDocumentBaseController --> BeatEditorDelegate
    Document --> BeatDocumentBaseController
    BeatDocumentViewController --> BeatDocumentBaseController
    
    NSDocument["NSDocument<br/>(AppKit)"]
    UIViewController["UIViewController<br/>(UIKit)"]
    
    Document --> NSDocument
    BeatDocumentViewController --> UIViewController
    
    iOSDocument["iOSDocument : UIDocument<br/>rawText • delegate"]
    BeatDocumentViewController --> iOSDocument
```

The base controller (`BeatDocumentBaseController`) provides:
- Document loading via `readBeatDocumentString:` [BeatDocumentBaseController.m:143-161]()
- Settings management through `BeatDocumentSettings` property [BeatDocumentBaseController.h:100]()
- Parser lifecycle management [BeatDocumentBaseController.h:108]()
- Formatting coordination [BeatDocumentBaseController.m:425-466]()
- Common text manipulation APIs [BeatDocumentBaseController.h:231-237]()

Platform-specific subclasses handle:
- Window/view controller management
- UI event handling  
- Platform-specific text view delegation
- File system integration

**Sources:** [BeatDocumentBaseController.h:85-89](), [BeatDocumentBaseController.m:30-63](), [Document.h:66](), [Document.m:136-144](), [BeatDocumentViewController.h:21](), [BeatDocumentViewController.m:56-67]()

---

## Text Editing Pipeline

The core editing pipeline processes user input through multiple layers: text view → text storage → parser → formatter → layout manager.

### Text System Data Flow

```mermaid
flowchart LR
    Input["User Input<br/>BeatTextView (macOS)<br/>BeatUITextView (iOS)"]
    
    TextStorage["NSTextStorage<br/>attributedString"]
    
    Parser["ContinuousFountainParser<br/>parseChangeAt:<br/>changedIndices"]
    
    Model["Document Model<br/>Line objects<br/>OutlineScene tree"]
    
    Formatter["BeatEditorFormatting<br/>applyFormatChanges<br/>formatLine:"]
    
    LayoutMgr["BeatLayoutManager<br/>drawGlyphsForGlyphRange:<br/>Custom rendering"]
    
    Display["Visual Display<br/>Scene numbers<br/>Page breaks<br/>Revision markers"]
    
    Input --> TextStorage
    TextStorage --> Parser
    Parser --> Model
    Model --> Formatter
    Formatter --> TextStorage
    TextStorage --> LayoutMgr
    LayoutMgr --> Display
```

**Key Classes and Their Roles:**

| Class | Responsibility | File |
|-------|----------------|------|
| `BeatTextView` / `BeatUITextView` | Platform text view, input handling | [BeatTextView.m](), [BeatUITextView.swift:35-74]() |
| `ContinuousFountainParser` | Incremental parsing, Line management | [BeatParsing framework] |
| `Line` | Screenplay element with type and range | [BeatParsing framework] |
| `OutlineScene` | Scene hierarchy node | [BeatParsing framework] |
| `BeatEditorFormatting` | Applies visual attributes to text | [BeatCore framework] |
| `BeatLayoutManager` | Custom text rendering | [BeatCore framework] |

**Sources:** [BeatDocumentBaseController.m:289-324](), [BeatUITextView.swift:35-74](), [BeatDocumentViewController+TextEvents.m:13-82]()

---

## Cross-Platform Abstraction

Beat achieves cross-platform compatibility through multiple abstraction strategies:

### Compatibility Layer Architecture

```mermaid
graph TB
    subgraph "Shared Code"
        SharedLogic["Framework Code<br/>BeatCore • BeatParsing<br/>BeatPagination2"]
    end
    
    subgraph "Compatibility Layer"
        BeatCompatibility["BeatCompatibility.h<br/>BXTextView • BXColor<br/>BXFont • BXWindow"]
    end
    
    subgraph "Platform Implementations"
        macOS["macOS Types<br/>NSTextView<br/>NSColor<br/>NSFont"]
        
        iOS["iOS Types<br/>UITextView<br/>UIColor<br/>UIFont"]
    end
    
    SharedLogic --> BeatCompatibility
    BeatCompatibility --> macOS
    BeatCompatibility --> iOS
```

**Abstraction Mechanisms:**

1. **Type Aliases** - `BeatCompatibility.h` provides unified type names:
   ```objc
   #if TARGET_OS_IOS
   #define BXTextView UITextView
   #define BXColor UIColor
   #else
   #define BXTextView NSTextView
   #define BXColor NSColor
   #endif
   ```

2. **Protocol-Based Abstraction** - `BeatEditorDelegate` protocol defines common interface [BeatDocumentBaseController.h:52-56]()

3. **Base Class Pattern** - `BeatDocumentBaseController` implements shared logic with virtual methods for platform-specific behavior

4. **Conditional Compilation** - `#if TARGET_OS_OSX` / `#if TARGET_OS_IOS` for platform-specific branches

5. **Category Extensions** - Platform-specific functionality separated into focused categories:
   - macOS: `Document+WindowManagement.m`, `Document+Menus.m`
   - iOS: `BeatDocumentViewController+TextEvents.m`, `BeatDocumentViewController+Export.swift`

**Sources:** [BeatDocumentBaseController.h:34-38](), [Document.h:66](), [BeatDocumentViewController.h:21](), [Document+WindowManagement.m:1-23]()

---

## Text View Architecture

Each platform implements a custom text view subclass that integrates with the shared editing infrastructure:

### Text View Class Structure

```mermaid
graph TB
    NSTextView["NSTextView<br/>(AppKit)"]
    UITextView["UITextView<br/>(UIKit)"]
    
    BeatTextView["BeatTextView : NSTextView<br/>documentWidth<br/>scrollToRange:<br/>setupLayoutManager"]
    
    BeatUITextView["BeatUITextView : UITextView<br/>documentWidth<br/>scrollToRange:<br/>customLayoutManager<br/>assistantView"]
    
    BeatLayoutManager["BeatLayoutManager : NSLayoutManager<br/>drawGlyphsForGlyphRange:<br/>drawSceneNumbers<br/>drawPageBreaks"]
    
    TextEditor["<<protocol>> BeatTextEditor<br/>documentWidth<br/>scrollToRange:<br/>getEditorDelegate"]
    
    NSTextView --> BeatTextView
    UITextView --> BeatUITextView
    
    BeatTextView --> TextEditor
    BeatUITextView --> TextEditor
    
    BeatTextView --> BeatLayoutManager
    BeatUITextView --> BeatLayoutManager
```

**macOS Text View (`BeatTextView`):**
- Inherits from `NSTextView`
- Implements zooming [BeatTextView+Zooming.m]()
- Manages popovers for notes/tagging [BeatTextView+Popovers.m]()
- Handles forced element types [BeatTextView+ForceElement.m]()

**iOS Text View (`BeatUITextView`):**
- Inherits from `UITextView`
- Custom layout calculations for page-like display [BeatUITextView+Layout.swift:1-136]()
- Input assistant toolbar with autocomplete [InputAssistantView.swift:129-306]()
- Key command handling [BeatUITextView+KeyCommands.swift]()
- Menu customization [BeatUITextView+Menus+Assistant.swift:9-53]()

Both implementations:
- Share `BeatLayoutManager` for text rendering
- Provide `documentWidth` property for layout calculations [BeatUITextView.swift:271-292]()
- Implement scrolling to ranges and scenes
- Conform to `BeatTextEditor` protocol

**Sources:** [BeatUITextView.swift:35-165](), [BeatTextView.m](), [BeatUITextView+Layout.swift:12-136](), [BeatUITextView+Menus+Assistant.swift:11-53]()

---

## Document Lifecycle

Documents progress through distinct phases from creation to saving:

### Document State Machine

```mermaid
stateDiagram-v2
    [*] --> Loading
    
    Loading --> Parsing: readBeatDocumentString
    Parsing --> InitialFormatting: ContinuousFountainParser.init
    InitialFormatting --> Ready: formatAllLines
    
    Ready --> Editing: User input
    Editing --> IncrementalParse: textDidChange
    IncrementalParse --> ApplyFormat: changedIndices
    ApplyFormat --> UpdateViews: Formatting complete
    UpdateViews --> Editing
    
    Editing --> Saving: Save command
    Saving --> BakeRevisions: createDocumentFile
    BakeRevisions --> SerializeSettings: BeatDocumentSettings
    SerializeSettings --> AppendJSON: JSON_MARKER
    AppendJSON --> WriteDisk: NSData
    WriteDisk --> Editing
    
    Editing --> Exporting: Export command
    Exporting --> FullPagination: BeatExportSettings
    FullPagination --> RenderFormat: BeatPagination
    RenderFormat --> Editing
    
    Editing --> [*]: Close
```

**Phase Details:**

1. **Loading Phase** [BeatDocumentBaseController.m:143-161]()
   - Extract settings block with `JSON_MARKER` delimiters
   - Parse `BeatDocumentSettings` from JSON
   - Store raw content in `contentBuffer`

2. **Initial Parsing** [BeatDocumentViewController.m:252-280]()
   - Create `ContinuousFountainParser` with document string
   - Build initial `Line` array and `OutlineScene` tree
   - Apply formatting to all lines

3. **Editing Phase** [BeatDocumentBaseController.m:289-324]()
   - User input triggers `textDidChange`
   - Parser updates only changed line indices (incremental)
   - `BeatEditorFormatting.applyFormatChanges` updates attributes
   - Registered views receive updates

4. **Saving Phase** [BeatDocumentBaseController.m:547-597]()
   - `createDocumentFile` collects settings
   - Bake revision markers into line objects
   - Serialize settings to JSON
   - Append JSON block after `JSON_MARKER` comment
   - Write to disk

5. **Export Phase**
   - Create `BeatExportSettings` for operation
   - Perform full pagination with `BeatPaginationManager`
   - Render to target format (PDF/FDX/RTF)

**Sources:** [BeatDocumentBaseController.m:143-161](), [BeatDocumentBaseController.m:289-324](), [BeatDocumentBaseController.m:547-597](), [BeatDocumentViewController.m:252-280](), [Document.m:227-393]()

---

## View Registration System

Beat uses a registration pattern to notify multiple UI components about document state changes without tight coupling:

### View Observer Architecture

```mermaid
graph TB
    Document["Document Controller<br/>registeredViews<br/>registeredOutlineViews<br/>registeredSelectionObservers"]
    
    TextChange["textDidChange<br/>Parser updates<br/>Outline changes"]
    
    EditorViews["BeatEditorView<br/>reload:<br/>reloadInBackground:"]
    
    OutlineViews["BeatSceneOutlineView<br/>reload:<br/>didMoveToSceneIndex:"]
    
    SelectionObs["BeatSelectionObserver<br/>selectedRangeDidChange:"]
    
    Document --> TextChange
    
    TextChange --> EditorViews
    TextChange --> OutlineViews
    TextChange --> SelectionObs
    
    Examples["Examples:<br/>BeatOutlineView<br/>BeatiOSOutlineView<br/>TouchTimelineView<br/>BeatTimeline<br/>Plugin UI Views"]
    
    EditorViews -.-> Examples
    OutlineViews -.-> Examples
```

**Registration Protocols:**

- `BeatEditorView` - Views needing update on content changes [BeatDocumentBaseController.h:166-168]()
- `BeatSceneOutlineView` - Outline/timeline views [BeatDocumentBaseController.h:169]()
- `BeatSelectionObserver` - Components tracking selection [BeatDocumentBaseController.h:171]()
- `BeatPluginContainerInstance` - Plugin UI containers [BeatDocumentBaseController.h:173]()

Views register themselves via:
```objc
[self.editorDelegate registerView:self];
[self.editorDelegate registerOutlineView:self];
```

Update notifications happen automatically:
- `updateEditorViewsInBackground` after text changes
- `updateOutlineViews` after outline structure changes  
- Selection observers called on `selectedRangeDidChange:`

**Examples:**

| View Class | Protocol | Purpose |
|------------|----------|---------|
| `BeatOutlineView` | `BeatSceneOutlineView` | macOS sidebar outline |
| `BeatiOSOutlineView` | `BeatSceneOutlineView` | iOS outline table [BeatiOSOutlineView.swift:12-48]() |
| `TouchTimelineView` | `BeatEditorView` | Visual timeline |
| `BeatTimeline` | `BeatEditorView` | Scene timeline |
| Plugin views | Various | User-created plugin UIs |

**Sources:** [BeatDocumentBaseController.h:166-175](), [BeatiOSOutlineView.swift:12-75](), [BeatOutlineView.m]()

---

## Platform-Specific Document Implementation

While sharing the base controller, each platform implements document management according to platform conventions:

### macOS Document Architecture

```mermaid
graph TB
    NSDocument["NSDocument<br/>Document lifecycle<br/>File coordination<br/>Undo management"]
    
    Document["Document : NSDocument<br/>+ BeatDocumentBaseController<br/>windowControllerDidLoadNib:<br/>dataOfType:error:<br/>readFromData:error:"]
    
    Categories["Document Categories<br/>+WindowManagement<br/>+Menus<br/>+TextEvents<br/>+Sidebar<br/>+Lock<br/>+ThemesAndAppearance"]
    
    BeatTextView["BeatTextView : NSTextView<br/>shouldChangeTextInRange:<br/>textDidChange:"]
    
    WindowController["NSWindowController<br/>XIB-based layout<br/>Document.xib"]
    
    NSDocument --> Document
    Document --> Categories
    Document --> BeatTextView
    Document --> WindowController
```

**Key macOS Patterns:**

1. **NSDocument Integration** - Full document architecture support [Document.m:136-244]()
   - `dataOfType:error:` for saving
   - `readFromData:ofType:error:` for loading
   - Automatic undo management
   - Version browsing support

2. **Window Controller Pattern** - XIB-based UI [Document+WindowManagement.m:19-70]()
   - `windowControllerDidLoadNib:` for setup
   - Split view with collapsible sidebar
   - Multiple tabs (editor, preview, cards)

3. **Category Organization** - Functionality split into focused files:
   - `Document+WindowManagement.m` [Document+WindowManagement.m:1-23]()
   - `Document+Menus.m` - Menu item handling
   - `Document+TextEvents.m` - Text view delegation
   - `Document+Sidebar.m` - Outline view management

**Sources:** [Document.h:66](), [Document.m:136-244](), [Document+WindowManagement.m:19-70]()

### iOS Document Architecture

```mermaid
graph TB
    UIViewController["UIViewController<br/>View lifecycle<br/>Navigation"]
    
    UIDocument["UIDocument<br/>iOSDocument<br/>rawText<br/>delegate"]
    
    BeatDocumentViewController["BeatDocumentViewController : UIViewController<br/>+ BeatDocumentBaseController<br/>viewDidLoad<br/>loadDocumentWithCallback:<br/>setupEditorViews"]
    
    BeatUITextView["BeatUITextView : UITextView<br/>textStorage:didProcessEditing:<br/>Custom layout"]
    
    SplitView["BeatEditorSplitViewController<br/>UISplitViewController<br/>Editor + Sidebar"]
    
    Storyboard["Storyboard Layout<br/>Document.storyboard<br/>Segues"]
    
    UIViewController --> BeatDocumentViewController
    BeatDocumentViewController --> UIDocument
    BeatDocumentViewController --> BeatUITextView
    BeatDocumentViewController --> SplitView
    BeatDocumentViewController --> Storyboard
```

**Key iOS Patterns:**

1. **Separate Document Object** - `iOSDocument : UIDocument` holds raw text [BeatDocumentViewController.h:23]()
   - Document open/close coordination
   - `loadDocumentWithCallback:` for async loading [BeatDocumentViewController.m:252-280]()

2. **View Controller-Based** - `BeatDocumentViewController` manages UI [BeatDocumentViewController.h:21]()
   - Embedded split view controller
   - Navigation bar with title menu
   - Storyboard-based layout [Document.storyboard]()

3. **Split View Architecture** - `BeatEditorSplitViewController` [BeatEditorSplitView.swift:20-58]()
   - Primary: Outline sidebar
   - Secondary: Editor view with text view
   - Adaptive layout for phone/tablet

4. **Extension Organization** - Swift extensions for modularity:
   - `BeatDocumentViewController+TextEvents.m` [BeatDocumentViewController+TextEvents.m:1-82]()
   - `BeatDocumentViewController+Export.swift`
   - `BeatDocumentViewController+Menus.swift`
   - `BeatDocumentViewController+KeyCommands.swift`

**Sources:** [BeatDocumentViewController.h:21](), [BeatDocumentViewController.m:56-183](), [BeatEditorSplitView.swift:20-58](), [Document.storyboard]()

---

## Summary

Beat's architecture achieves cross-platform functionality through:

1. **Framework Modularity** - Core logic isolated in shared frameworks (BeatCore, BeatParsing, BeatPagination2, BeatPlugins, BeatThemes, BeatFileExport)

2. **Base Class Pattern** - `BeatDocumentBaseController` provides 80%+ shared document management code

3. **Protocol Abstraction** - `BeatEditorDelegate` enables framework code to interact with platform-specific controllers uniformly

4. **Compatibility Layer** - Type aliases and conditional compilation handle platform API differences

5. **Custom Text Views** - Platform-specific `BeatTextView`/`BeatUITextView` share `BeatLayoutManager` for consistent rendering

6. **View Registration** - Observer pattern decouples UI components from document controller

7. **Incremental Processing** - Continuous parser and formatter only process changed regions for performance

This design allows rapid feature development in shared frameworks while maintaining native platform conventions at the application level.

**Sources:** [Beat macOS.xcodeproj/project.pbxproj:1-186](), [Beat iOS.xcodeproj/project.pbxproj:1-174](), [BeatDocumentBaseController.h:85-257](), [Document.h:66](), [BeatDocumentViewController.h:21](), [README.md:1-90]()

---

# Page: Framework Organization

# Framework Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Beat macOS.xcodeproj/project.pbxproj](Beat macOS.xcodeproj/project.pbxproj)
- Beat/Base.lproj/MainMenu.xib
- CHANGELOG.md
- Frameworks/BeatCore/BeatCore.xcodeproj/project.pbxproj
- Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h
- Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.h
- Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m
- [Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.h](Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.h)
- [Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.m](Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.m)
- Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h
- Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m
- Frameworks/BeatParsing/BeatParsing/Parsing/Experiments/ParsingRule.h
- Frameworks/BeatParsing/BeatParsing/Parsing/Experiments/ParsingRule.m
- Frameworks/BeatParsing/BeatParsing/Parsing/Extensions/ContinuousFountainParser+Macros.h
- Frameworks/BeatParsing/BeatParsing/Parsing/Extensions/ContinuousFountainParser+Macros.m
- Frameworks/BeatParsing/BeatParsing/Parsing/Line.m
- README.md

</details>



This page catalogs the modular framework structure of Beat, describing each framework's responsibilities, key components, and interdependencies. For information about how these frameworks interact during runtime operations, see [Architecture Overview](#1.1). For details on specific subsystems within frameworks, see their respective sections (e.g., [BeatParsing Framework](#2), [BeatCore Framework](#3)).

---

## Overview

Beat is organized into seven specialized frameworks plus external dependencies, enabling code reuse across macOS and iOS while maintaining clear separation of concerns. The modular architecture allows components to be developed, tested, and versioned independently.

### Framework Dependency Hierarchy

```mermaid
graph TB
    subgraph "Platform Applications"
        macOS["Beat macOS App<br/>(NSDocument)"]
        iOS["Beat iOS App<br/>(UIDocument)"]
    end
    
    subgraph "Core Frameworks"
        BeatCore["BeatCore.framework"]
        BeatParsing["BeatParsing.framework"]
        BeatPagination["BeatPagination2.framework"]
        BeatPlugins["BeatPlugins.framework"]
        BeatThemes["BeatThemes.framework"]
        BeatFileExport["BeatFileExport.framework"]
        BeatDynamicColor["BeatDynamicColor.framework"]
    end
    
    subgraph "System Frameworks"
        JavaScriptCore["JavaScriptCore"]
        WebKit["WebKit"]
        TextKit["TextKit 1/2"]
    end
    
    subgraph "External"
        UnzipKit["UnzipKit.framework"]
    end
    
    macOS --> BeatCore
    iOS --> BeatCore
    
    BeatCore --> BeatParsing
    BeatCore --> BeatThemes
    BeatCore --> BeatDynamicColor
    
    BeatPlugins --> BeatCore
    BeatPlugins --> JavaScriptCore
    BeatPlugins --> WebKit
    BeatPlugins --> UnzipKit
    
    BeatFileExport --> BeatCore
    BeatFileExport --> BeatParsing
    
    BeatPagination --> BeatParsing
    BeatPagination --> TextKit
    
    BeatCore --> TextKit
    
    BeatThemes --> BeatDynamicColor
```

**Framework Dependency Hierarchy**

Sources: [Beat macOS.xcodeproj/project.pbxproj:1-500]()

---

## BeatParsing Framework

**Responsibility**: Fountain format parsing, document structure representation, and screenplay data models.

### Key Components

| Component | Purpose |
|-----------|---------|
| `ContinuousFountainParser` | Incremental parser maintaining synchronized line-level representation |
| `Line` | Represents individual screenplay lines with type, formatting, and metadata |
| `OutlineScene` | Hierarchical scene/section structure for document outline |
| `BeatDocumentSettings` | Persistent configuration embedded in screenplay files |
| `BeatExportSettings` | Operation-specific pagination and export parameters |
| `ParsingRule` | Rule-based line type classification system |

### Architecture

```mermaid
graph TB
    subgraph "Parser Core"
        CFP["ContinuousFountainParser"]
        PRules["ParsingRule[]<br/>Type classification rules"]
        Preprocessor["Preprocessing<br/>(Notes, Omissions)"]
    end
    
    subgraph "Data Models"
        Line["Line<br/>String, type, ranges, metadata"]
        OutlineScene["OutlineScene<br/>Hierarchical structure"]
        Settings["BeatDocumentSettings<br/>JSON serialization"]
    end
    
    subgraph "Extensions"
        Macros["Macros<br/>BeatMacroParser"]
        TitlePage["Title Page<br/>Multi-value keys"]
        Outline["Outline<br/>Scene tracking"]
        Lookup["Lookup<br/>Index-based queries"]
    end
    
    CFP --> PRules
    CFP --> Preprocessor
    CFP --> Line
    CFP --> OutlineScene
    
    CFP --> Macros
    CFP --> TitlePage
    CFP --> Outline
    CFP --> Lookup
    
    Line --> Settings
```

**BeatParsing Internal Architecture**

The parser operates in two modes:
- **Continuous**: Incremental parsing for live editing, maintaining `changedIndices` for efficient reformatting
- **Static**: One-time bulk parsing for export operations

**Parsing Pipeline**: Text changes → `parseChangeInRange:withString:` → `parseAddition`/`parseRemoval` → `correctParsesInLines:` → Updates `Line` objects and `OutlineScene` hierarchy

Sources: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:1-180](), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:1-100]()

### Line Object Structure

```mermaid
graph LR
    Line["Line"]
    
    Line --> Type["type: LineType<br/>(heading, action, dialogue...)"]
    Line --> Content["string: NSString<br/>position: NSInteger"]
    Line --> Formatting["boldRanges: NSMutableIndexSet<br/>italicRanges: NSMutableIndexSet<br/>noteRanges: NSMutableIndexSet<br/>omittedRanges: NSMutableIndexSet"]
    Line --> Metadata["uuid: NSUUID<br/>sceneNumber: NSString<br/>color: NSString<br/>markerRange: NSRange"]
    Line --> Revisions["revisedRanges: NSMutableDictionary<br/>versions: NSMutableArray"]
```

**Line Object Data Structure**

Each `Line` instance contains:
- **Type**: Classified by `ParsingRule` system (47 possible types defined in [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:140-195]())
- **Formatting ranges**: Inline bold, italic, underline stored as `NSIndexSet` for efficient range queries
- **Scene metadata**: Scene numbers, colors, markers, beats
- **Revision tracking**: Generation-based change tracking with range-level granularity

Sources: [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:1-100](), [Frameworks/BeatParsing/BeatParsing/Parsing/Line.h:1-50]()

### Rule-Based Parsing

The parser uses a declarative rule system defined in [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:140-176]():

```mermaid
graph TB
    Input["Line String + Context"]
    
    Input --> Rules["ParsingRule Array<br/>(26 rules)"]
    
    Rules --> R1["Empty: '' or ' '"]
    Rules --> R2["Heading: starts with '.'<br/>OR INT/EXT/I/E after empty"]
    Rules --> R3["Character: ALL CAPS<br/>after empty line"]
    Rules --> R4["Dialogue: after Character"]
    Rules --> R5["Action: default fallback"]
    
    R1 --> Type["LineType"]
    R2 --> Type
    R3 --> Type
    R4 --> Type
    R5 --> Type
```

**Parsing Rule Evaluation Flow**

Each `ParsingRule` encodes:
- **Prefix/suffix patterns**: `beginsWith`, `endsWith`, `requiredAfterPrefix`
- **Context requirements**: `previousIsEmpty`, `AllCapsUntilParentheses`
- **Minimum length**: Different thresholds for editing vs. finalized text

Example rule (character cue): Requires previous empty line, ALL CAPS until parenthesis, minimum 2 characters when finalized, 3 during input.

Sources: [Frameworks/BeatParsing/BeatParsing/Parsing/Experiments/ParsingRule.m:1-200](), [Frameworks/BeatParsing/BeatParsing/Parsing/Experiments/ParsingRule.h:1-116]()

---

## BeatCore Framework

**Responsibility**: Cross-platform editor infrastructure, text formatting, layout management, and document lifecycle.

### Key Components

| Component | Purpose |
|-----------|---------|
| `BeatDocumentBaseController` | Platform-agnostic base class for document management |
| `BeatEditorDelegate` | Protocol defining editor interface for platform-specific implementations |
| `BeatLayoutManager` | Custom `NSLayoutManager` for scene numbers, page breaks, revision markers |
| `BeatEditorFormatting` | Applies paragraph styles, fonts, colors based on line types |
| `BeatTextIO` | Programmatic text manipulation API (add/remove/move operations) |
| `BeatUserDefaults` | Unified user preference management |
| `BeatRevisions` | Multi-generation revision tracking system |
| `BeatReview` | In-document review/comment system |

### Cross-Platform Strategy

```mermaid
graph TB
    subgraph "macOS"
        DocMac["Document.m<br/>NSDocument subclass"]
        MacCategories["Platform Categories:<br/>+WindowManagement<br/>+ThemesAndAppearance<br/>+Sidebar<br/>+Menus"]
    end
    
    subgraph "iOS"
        DociOS["BeatDocumentViewController<br/>UIDocument wrapper"]
        iOSCategories["Platform Categories:<br/>+TextEvents<br/>+Layout<br/>+Settings"]
    end
    
    subgraph "Shared (BeatCore)"
        BaseController["BeatDocumentBaseController<br/>Loading, saving, parsing,<br/>formatting, settings"]
        EditorDelegate["BeatEditorDelegate Protocol<br/>Platform-agnostic interface"]
        Compatibility["BeatCompatibility.h<br/>BXTextView, BXColor, BXFont"]
    end
    
    DocMac --> BaseController
    DociOS --> BaseController
    
    DocMac --> EditorDelegate
    DociOS --> EditorDelegate
    
    MacCategories -.-> DocMac
    iOSCategories -.-> DociOS
    
    BaseController --> Compatibility
```

**Cross-Platform Code Organization**

The base controller handles 80-90% of document logic:
- Text change detection and parser synchronization
- Settings serialization/deserialization
- Revision tracking and baking
- Formatting coordination

Platform-specific subclasses add:
- Window/view controller lifecycle
- Menu/toolbar/gesture integration
- Platform UI conventions (split views, popovers, sheets)

Type aliases in [Frameworks/BeatCore/BeatCore/BeatCompatibility.h]() map platform types: `BXTextView` → `NSTextView`/`UITextView`, `BXColor` → `NSColor`/`UIColor`.

Sources: [Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h:1-375](), [Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.h:1-141]()

### Layout Manager Responsibilities

```mermaid
graph LR
    LM["BeatLayoutManager"]
    
    LM --> Draw["Custom Drawing"]
    LM --> Attr["Attribute Processing"]
    LM --> Page["Page Separators"]
    
    Draw --> SN["Scene Numbers<br/>(left/right aligned)"]
    Draw --> RM["Revision Markers<br/>(generation colors)"]
    Draw --> Markers["Story Markers<br/>(visual indicators)"]
    Draw --> PB["Page Breaks<br/>(horizontal lines)"]
    
    Attr --> Rev["Revision Backgrounds<br/>(colored underlines)"]
    Attr --> Tags["Tag Highlights<br/>(colored backgrounds)"]
    Attr --> Review["Review Ranges<br/>(semi-transparent)"]
    
    Page --> Numbers["Page Numbers<br/>(right margin)"]
    Page --> Separators["Separator Lines<br/>(configurable)"]
```

**BeatLayoutManager Rendering Pipeline**

The layout manager extends TextKit rendering in [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:99-156]():

1. **`drawGlyphsForGlyphRange:atPoint:`**: Enumerate lines with markers, scene numbers, or special types
2. **`drawBackgroundForGlyphRange:atPoint:`**: Draw revision underlines, tag backgrounds, review highlights
3. **`drawPageSeparators:`**: Render page breaks from pagination cache (`pageBreaksMap`)

The manager maintains a `pageBreaksMap` keyed by `Line` objects, containing `[pageNumber, localIndex]` tuples for efficient lookups during scrolling.

Sources: [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:1-100](), [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.h:1-32]()

### Formatting System

The formatting pipeline ([Frameworks/BeatCore/BeatCore/Editor/BeatEditorFormatting.m]()) applies attributes in stages:

| Stage | Attributes Applied |
|-------|-------------------|
| **Paragraph Style** | Line height, indentation, alignment from `BeatStylesheet` |
| **Font** | Regular, bold, italic, bold-italic from `BeatFontSet` |
| **Color** | Text color based on line type from `ThemeManager` |
| **Inline Formatting** | Bold/italic/underline ranges from `Line` object |
| **Special Rendering** | Hidden markup ranges, uppercase transformation |

The system caches paragraph styles per line type to avoid recreating `NSParagraphStyle` objects on every format pass.

Sources: [Frameworks/BeatCore/BeatCore/Editor/BeatEditorFormatting.h]()

---

## BeatPagination2 Framework

**Responsibility**: Page layout calculation, block splitting for print/preview, and screenplay page metrics.

### Key Components

| Component | Purpose |
|-----------|---------|
| `BeatPagination` | Single pagination operation instance |
| `BeatPaginationManager` | Operation queue with caching for live pagination |
| `BeatPaginationBlock` | Represents content units (dialogue blocks, action paragraphs) |
| `BeatPaginationPage` | Contains blocks for a single page |

### Pagination Architecture

```mermaid
graph TB
    Input["Line Array<br/>BeatExportSettings<br/>BeatStylesheet"]
    
    Input --> Manager["BeatPaginationManager<br/>Operation queue"]
    
    Manager --> Cache["Cache Layer<br/>UUID-based page matching"]
    Manager --> Operation["BeatPagination Instance"]
    
    Operation --> BlockCreation["Create Blocks<br/>Group related lines"]
    
    BlockCreation --> DialogueBlock["Dialogue Block<br/>(cue + parens + dialogue)"]
    BlockCreation --> ActionBlock["Action Paragraph<br/>(contiguous action)"]
    BlockCreation --> DualBlock["Dual Dialogue<br/>(two columns)"]
    
    DialogueBlock --> HeightCalc["Calculate Heights<br/>(NSLayoutManager)"]
    ActionBlock --> HeightCalc
    DualBlock --> HeightCalc
    
    HeightCalc --> FitCheck{"Fits on<br/>Current Page?"}
    
    FitCheck -->|Yes| AddToPage["Add to Page"]
    FitCheck -->|No| Split["Split Block<br/>(type-specific rules)"]
    
    Split --> AddToPage
    AddToPage --> Pages["BeatPaginationPage Array"]
```

**Pagination Process Flow**

The pagination process is detailed in [Frameworks/BeatPagination2/BeatPagination2]() (path varies, framework structure):

1. **Block Creation**: Lines grouped by screenplay conventions (dialogue blocks keep character cues with at least 2 lines)
2. **Height Calculation**: Use `NSLayoutManager` to measure text fragments with actual fonts/styles
3. **Fit Testing**: Check if block height + current page content ≤ available page height
4. **Splitting**: When blocks exceed remaining space, apply type-specific rules:
   - **Dialogue**: Keep cue + min 2 lines, add `(MORE)` / `(CONT'D)`
   - **Action**: Split at sentence boundaries or hard breaks
   - **Dual Dialogue**: Split each column independently

Sources: [Frameworks/BeatPagination2]() (framework documentation)

### Live Pagination Optimization

For editor preview, `BeatPaginationManager` implements caching:

```mermaid
graph LR
    Change["Text Changed<br/>at Position X"]
    
    Change --> FindSafe["Find Safe Page<br/>(before X)"]
    FindSafe --> ReusePages["Reuse Pages<br/>(0 to safe)"]
    ReusePages --> Paginate["Paginate Forward<br/>(from safe+1)"]
    Paginate --> Match["Try UUID Match<br/>(with cached pages)"]
    Match -->|Match Found| Splice["Splice Cached<br/>Pages"]
    Match -->|No Match| Continue["Continue<br/>Paginating"]
```

**Live Pagination Cache Strategy**

After detecting a change, the manager:
1. Locates a "safe" page before the change (line UUIDs match previous pagination)
2. Reuses all pages up to the safe point
3. Paginates forward from safe page until:
   - Reaching document end, OR
   - Finding a page where line UUIDs match cached pagination (reflow has stabilized)

This avoids full-document pagination on every keystroke in large screenplays.

Sources: Discussion in architecture overview

---

## BeatPlugins Framework

**Responsibility**: JavaScript plugin system, HTML UI hosting, and extensibility API.

### Key Components

| Component | Purpose |
|-----------|---------|
| `BeatPluginManager` | Singleton managing plugin discovery, installation, updates |
| `BeatPluginAgent` | Per-document plugin coordinator |
| `BeatPlugin` | Individual plugin instance with isolated `JSContext` |
| `BeatPluginWebView` | `WKWebView` wrapper for plugin HTML UI |
| `BeatConsole` | REPL-style debugging interface |

### Plugin Architecture

```mermaid
graph TB
    subgraph "Plugin Distribution"
        GitHub["GitHub Repository<br/>lmparppei/BeatPlugins"]
        AppBundle["App Bundle<br/>/Resources/Plugins"]
        UserDir["~/Library/Application Support/Beat"]
    end
    
    subgraph "Management"
        Manager["BeatPluginManager<br/>(Singleton)"]
        Library["Plugin Library UI"]
        Info["BeatPluginInfo<br/>(Metadata cache)"]
    end
    
    subgraph "Per-Document"
        Agent["BeatPluginAgent"]
        Instance["BeatPlugin Instance"]
        VM["JSVirtualMachine"]
        Context["JSContext<br/>(Isolated)"]
    end
    
    subgraph "Plugin Types"
        Tool["Tool<br/>(One-shot)"]
        Import["Import<br/>(File conversion)"]
        Export["Export<br/>(Custom formats)"]
        Resident["Resident<br/>(Background)"]
    end
    
    subgraph "UI"
        WebView["BeatPluginWebView<br/>(WKWebView)"]
        Panel["NSPanel/UIViewController"]
    end
    
    GitHub --> Manager
    AppBundle --> Manager
    UserDir --> Manager
    
    Manager --> Library
    Manager --> Info
    
    Manager --> Agent
    Agent --> Instance
    Instance --> VM
    VM --> Context
    
    Instance --> Tool
    Instance --> Import
    Instance --> Export
    Instance --> Resident
    
    Instance --> WebView
    WebView --> Panel
```

**Plugin System Architecture**

The plugin system provides JavaScript access to document internals via `BeatEditorDelegate` protocol methods exposed through `JSExport`. Each plugin runs in an isolated `JSVirtualMachine` to prevent interference.

Plugin discovery scans three locations:
1. App bundle (built-in plugins)
2. User library (`~/Library/Application Support/Beat/Plugins`)
3. GitHub repository (via `Beat Plugins.json` manifest)

Sources: [Beat macOS.xcodeproj/project.pbxproj:1-100]() (plugin resource includes), architecture diagrams

### Plugin-Document Communication

```mermaid
sequenceDiagram
    participant P as Plugin JS
    participant C as JSContext
    participant B as BeatPlugin
    participant D as BeatEditorDelegate
    participant TV as Text View
    
    P->>C: editor.getString(0, 100)
    C->>B: Forward call
    B->>D: Protocol method
    D->>TV: Access text storage
    TV-->>D: Return substring
    D-->>B: Return value
    B-->>C: Bridge to JS
    C-->>P: JavaScript string
    
    P->>C: editor.dispatch({ callback: "myFunc" })
    C->>B: Register callback
    Note over B: Store callback reference
    
    D->>B: textDidChange event
    B->>C: Execute callback
    C->>P: myFunc()
```

**Plugin API Call Flow**

Plugins access document functionality through the `editor` object (maps to `BeatEditorDelegate`). Callbacks registered via `dispatch()` allow plugins to respond to document events (text changes, saves, pagination updates).

UI communication uses `WKScriptMessageHandler` for bidirectional JavaScript-to-native messaging.

Sources: Architecture diagrams, plugin system discussion

---

## BeatThemes Framework

**Responsibility**: Color management, theme customization, appearance handling.

### Key Components

| Component | Purpose |
|-----------|---------|
| `ThemeManager` | Singleton managing active theme and color distribution |
| `BeatDynamicColor` | Light/dark mode color pairs |
| `ThemeEditor` | UI for customizing theme colors |

### Theme System

The theme framework manages 30+ color definitions organized into categories:

| Category | Elements |
|----------|----------|
| **Editor** | Text, background, caret, selection |
| **Element** | Dialogue, headings, notes, synopses |
| **UI** | Sidebar background, outline background |
| **Gender** | Character gender-based coloring |
| **Revision** | 8 revision generation colors |

Each color is a `BeatDynamicColor` object storing both light and dark variants. The system automatically switches based on system appearance, requiring no separate theme files.

**Update Mechanism**: When a theme color changes, `ThemeManager` debounces updates (0.5s timer), then iterates open documents to reformat only affected line types (tracked via `typesRequiringUpdate` set).

Sources: Architecture diagram (Theme and Appearance System)

---

## BeatFileExport Framework

**Responsibility**: File format conversion (FDX, RTF, DOC, outline export).

### Key Components

| Component | Purpose |
|-----------|---------|
| `BeatFDXExport` | Final Draft XML generation |
| `BeatRTFExport` | Rich Text Format rendering |
| `BeatOutlineExport` | Outline structure export |

The export framework transforms parsed `Line` objects into target formats:

- **FDX**: Constructs XML tree matching Final Draft schema, preserving revisions, scene numbers, notes
- **RTF**: Generates attributed string with proper screenplay formatting, converts to RTF data
- **Outline**: Exports scene/section hierarchy with metadata (colors, synopses, notes)

Exports use `BeatExportSettings` to configure operation-specific options (include notes, revision visibility, page size).

Sources: [Beat macOS.xcodeproj/project.pbxproj:1-100]() (file export menu items)

---

## BeatDynamicColor Framework

**Responsibility**: Lightweight utility for automatic dark mode color handling.

A minimal framework providing `BeatDynamicColor` class that stores paired light/dark `NSColor`/`UIColor` values. Used by `BeatThemes` and throughout UI code to avoid maintaining duplicate theme definitions.

**Key Feature**: Automatic color resolution based on current appearance context, eliminating need for appearance change observers in consuming code.

Sources: [Beat macOS.xcodeproj/project.pbxproj:1-100]() (framework references)

---

## Framework Linking and Build Configuration

### Link Order

Applications link frameworks in dependency order:

```mermaid
graph TB
    App["Application Target"]
    
    App --> Core["BeatCore"]
    App --> Plugins["BeatPlugins"]
    App --> Themes["BeatThemes"]
    App --> Export["BeatFileExport"]
    App --> Pagination["BeatPagination2"]
    App --> Parsing["BeatParsing"]
    App --> DynColor["BeatDynamicColor"]
    App --> UnzipKit["UnzipKit"]
    
    Core --> Parsing
    Core --> Themes
    Core --> DynColor
    
    Plugins --> Core
    Export --> Parsing
    Export --> Core
    
    Pagination --> Parsing
    Themes --> DynColor
    
    Plugins --> UnzipKit
```

**Application Framework Dependencies**

All frameworks are embedded in the application bundle and code-signed together. The build system copies frameworks into `Frameworks/` directory within the app bundle.

Sources: [Beat macOS.xcodeproj/project.pbxproj:10-254]() (framework build files, embed phases)

### Header Visibility

Frameworks expose public headers defining their API surface:

- **Public**: Available to consuming code (application, other frameworks)
- **Private**: Framework-internal implementation
- **Project**: Visible within framework target only

Key public headers:
- `BeatCore/BeatEditorDelegate.h` - Editor protocol
- `BeatCore/BeatUserDefaults.h` - Preference management
- `BeatParsing/ContinuousFountainParser.h` - Parser interface
- `BeatParsing/Line.h` - Line object model

Sources: [Frameworks/BeatCore/BeatCore.xcodeproj/project.pbxproj:1-100]() (header attributes)

---

## Module Map

Each framework defines a module for Swift/Objective-C interop:

```
BeatCore.framework/Modules/module.modulemap
BeatParsing.framework/Modules/module.modulemap
BeatPagination2.framework/Modules/module.modulemap
```

This enables `@import BeatCore` syntax and automatic bridging header generation. Swift code within frameworks uses `<FrameworkName/Header.h>` import syntax to reference public headers.

Sources: [Frameworks/BeatCore/BeatCore.xcodeproj/project.pbxproj]() (build settings)

---

# Page: BeatParsing Framework

# BeatParsing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Beat/User Interface Views/Quick Settings/Base.lproj/BeatQuickSettings.xib](Beat/User Interface Views/Quick Settings/Base.lproj/BeatQuickSettings.xib)
- [Beat/User Interface Views/Quick Settings/BeatQuickSettings.swift](Beat/User Interface Views/Quick Settings/BeatQuickSettings.swift)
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



The BeatParsing framework is responsible for interpreting Fountain screenplay format text and maintaining a structured representation of the document. It provides continuous, incremental parsing of screenplay content, manages document and export settings, and maintains the hierarchical outline structure. This framework is 100% shared between macOS and iOS platforms and operates independently of the text editing layer.

For information about how parsed content is formatted and displayed in the editor, see [BeatCore Framework](#3). For pagination and page layout, see [BeatPagination2 Framework](#4).

---

## Overview

BeatParsing transforms raw Fountain-formatted text into structured `Line` objects, each classified by type (scene heading, action, dialogue, etc.) and annotated with formatting ranges. The parser operates continuously, tracking changes and updating only affected lines for efficiency. It also handles document metadata persistence through embedded JSON settings blocks in Fountain files.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:1-50]()

---

## Architecture

### Framework Components

```mermaid
graph TB
    subgraph "BeatParsing Framework"
        Parser["ContinuousFountainParser<br/>Main parsing engine"]
        Line["Line<br/>Parsed line model"]
        OutlineScene["OutlineScene<br/>Hierarchical structure"]
        DocSettings["BeatDocumentSettings<br/>Embedded metadata"]
        ExportSettings["BeatExportSettings<br/>Export configuration"]
        ParsingRules["ParsingRule<br/>Type classification rules"]
        Macros["BeatMacroParser<br/>Macro resolution"]
    end
    
    subgraph "Input/Output"
        FountainText["Fountain Text<br/>Raw string"]
        TextChanges["Text Changes<br/>NSRange + replacement"]
        SettingsJSON["Settings JSON Block<br/>/* BEAT: {...} */"]
    end
    
    subgraph "Output Data"
        LinesArray["NSMutableArray&lt;Line*&gt;<br/>Ordered line objects"]
        OutlineArray["NSMutableArray&lt;OutlineScene*&gt;<br/>Scene hierarchy"]
        ChangedIndices["NSMutableIndexSet<br/>Modified lines"]
        TitlePage["Title Page Elements"]
        Storybeats["Story Beats<br/>Tagged storylines"]
    end
    
    subgraph "Delegate Interface"
        Delegate["ContinuousFountainParserDelegate<br/>Document controller"]
    end
    
    FountainText --> Parser
    TextChanges --> Parser
    SettingsJSON --> DocSettings
    
    Parser --> Line
    Parser --> ParsingRules
    Parser --> Macros
    
    Line --> LinesArray
    Parser --> OutlineArray
    Parser --> ChangedIndices
    Parser --> TitlePage
    Parser --> Storybeats
    
    OutlineArray --> OutlineScene
    
    Parser -.-> Delegate
    Delegate -.-> DocSettings
    
    ExportSettings --> DocSettings
    
    style Parser fill:#d4edda
    style Line fill:#fff3cd
    style DocSettings fill:#e1f5ff
```

**Diagram: BeatParsing Framework Component Architecture**

The framework centers on `ContinuousFountainParser`, which processes Fountain text into `Line` objects stored in an ordered array. Each line is classified using `ParsingRule` instances. The parser maintains an `OutlineScene` hierarchy for structural navigation and tracks changed line indices for incremental updates. `BeatDocumentSettings` handles metadata serialization, while `BeatExportSettings` configures export operations.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:70-179](), [Frameworks/BeatParsing/BeatParsing/Parsing/Line.h:1-50](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.h:1-100]()

---

## Core Classes

### ContinuousFountainParser

The parser is the framework's central component, managing the transformation of Fountain text into structured data.

| Property | Type | Purpose |
|----------|------|---------|
| `lines` | `NSMutableArray<Line*>*` | Ordered array of all parsed lines |
| `outline` | `NSMutableArray<OutlineScene*>*` | Hierarchical scene/section structure |
| `changedIndices` | `NSMutableIndexSet*` | Line indices requiring reformatting |
| `titlePage` | `NSMutableArray*` | Title page elements as key-value pairs |
| `delegate` | `id<ContinuousFountainParserDelegate>` | Document controller reference |
| `staticParser` | `bool` | `true` for non-continuous (export) parsing |
| `macrosNeedUpdate` | `bool` | Flag indicating macro resolution required |

**Key Methods:**

- `parseText:` - Performs initial bulk parsing of entire document
- `parseChangeInRange:withString:` - Incrementally parses edited text
- `correctParsesInLines:` - Re-parses specified line indices
- `screenplayForSaving` - Returns preprocessed text for file saving
- `updateMacros` - Resolves macro placeholders to values

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:72-179](), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:60-183]()

### Line

Each line in the document is represented by a `Line` object containing the text, type, position, and formatting metadata.

| Property | Type | Purpose |
|----------|------|---------|
| `string` | `NSString*` | The line's text content |
| `type` | `LineType` | Enum: heading, action, character, dialogue, etc. |
| `position` | `NSInteger` | Character offset in document |
| `uuid` | `NSUUID*` | Unique identifier for tracking |
| `parser` | `id<LineDelegate>` | Back-reference to parser |
| `boldRanges` | `NSMutableIndexSet*` | Character indices for bold formatting |
| `italicRanges` | `NSMutableIndexSet*` | Character indices for italic formatting |
| `noteRanges` | `NSMutableIndexSet*` | Character indices for notes `[[...]]` |
| `omittedRanges` | `NSMutableIndexSet*` | Character indices for omissions `/*...*/` |
| `sceneNumber` | `NSString*` | Scene number if applicable |
| `color` | `NSString*` | Color tag for outline elements |

**Type Classification:**

The `LineType` enum defines all recognized Fountain elements:

```
empty, section, synopse, heading, action, character, parenthetical, 
dialogue, dualDialogueCharacter, dualDialogueParenthetical, dualDialogue,
transitionLine, lyrics, pageBreak, centered, shot, more, dualDialogueMore,
titlePageTitle, titlePageAuthor, titlePageCredit, titlePageSource, 
titlePageContact, titlePageDraftDate, titlePageUnknown
```

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:30-120](), [Frameworks/BeatParsing/BeatParsing/Parsing/Line.h:1-100]()

### OutlineScene

Represents a scene or section in the document hierarchy, forming a tree structure.

| Property | Type | Purpose |
|----------|------|---------|
| `line` | `Line*` | The heading or section line |
| `sceneNumber` | `NSString*` | Scene number (e.g., "1", "1A") |
| `string` | `NSString*` | Display text (stripped of formatting) |
| `children` | `NSMutableArray<OutlineScene*>*` | Nested sections/scenes |
| `type` | `LineType` | Either `heading` or `section` |
| `color` | `NSString*` | Color tag |
| `storylines` | `NSArray<NSString*>*` | Associated storyline tags |

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/OutlineScene.h:1-50]()

---

## Parsing Process

### Initial Parsing

```mermaid
flowchart TD
    Start["parseText:<br/>NSString input"] --> Split["Split by newline<br/>componentsSeparatedByString"]
    Split --> InitArray["Initialize _lines<br/>NSMutableArray"]
    
    subgraph "Line-by-Line Processing"
        CreateLine["Create Line object<br/>initWithString:position:parser:"] --> ParseType["parseTypeAndFormattingForLine:<br/>atIndex:"]
        ParseType --> RuleBasedParsing["ruleBasedParsingFor:<br/>Apply ParsingRule array"]
        RuleBasedParsing --> CheckDisabled["Check delegate.disabledTypes"]
        CheckDisabled --> ParseNotes["parseNotesFor:at:oldType:"]
        ParseNotes --> ParseInline["parseInlineFormattingFor:<br/>Bold, italic, underline"]
        ParseInline --> AssignColor["Assign color for outline elements"]
        AssignColor --> ParseMarker["markerForLine:<br/>Color/tag markers"]
    end
    
    InitArray --> CreateLine
    ParseMarker --> NextLine{More lines?}
    NextLine -->|Yes| CreateLine
    NextLine -->|No| UpdateOutline["updateOutline<br/>Build scene hierarchy"]
    
    UpdateOutline --> SetIdentifiers["setIdentifiersForOutlineElements:<br/>Restore UUIDs"]
    SetIdentifiers --> UpdateMacros["updateMacros<br/>Resolve macro placeholders"]
    UpdateMacros --> MarkAllChanged["Add all indices to<br/>changedIndices"]
    MarkAllChanged --> End["Complete"]
    
    style ParseType fill:#d4edda
    style RuleBasedParsing fill:#fff3cd
    style UpdateOutline fill:#e1f5ff
```

**Diagram: Initial Document Parsing Flow**

Initial parsing processes the entire document sequentially. Each line is created with its position offset, typed using rule-based classification, analyzed for notes and formatting, and added to the lines array. After all lines are processed, the outline hierarchy is constructed and macros are resolved.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:258-306]()

### Continuous Parsing

```mermaid
flowchart TD
    Change["parseChangeInRange:withString:<br/>User edits text"] --> CheckType{Change type?}
    
    CheckType -->|"length==0<br/>(addition)"| ParseAdd["parseAddition:atPosition:"]
    CheckType -->|"string.length==0<br/>(removal)"| ParseRemoval["parseRemovalAt:"]
    CheckType -->|"Both>0<br/>(replacement)"| ParseBoth["Parse removal<br/>then addition"]
    
    ParseAdd --> FindLine["lineIndexAtPosition:<br/>Binary search in lines array"]
    FindLine --> SplitString["Split added string<br/>by newline character"]
    SplitString --> InsertChars["Update line.string<br/>Insert characters"]
    InsertChars --> CheckLineBreaks{Contains<br/>line breaks?}
    
    CheckLineBreaks -->|Yes| AddLines["addLineWithString:atPosition:<br/>Insert new Line objects"]
    CheckLineBreaks -->|No| AdjustPos1["adjustLinePositionsFrom:<br/>Update subsequent positions"]
    AddLines --> AdjustPos1
    
    ParseRemoval --> FindRange["Find first & last<br/>affected line indices"]
    FindRange --> RemoveLoop["Iterate through<br/>affected lines"]
    RemoveLoop --> CheckCoverage{Range covers<br/>entire line?}
    CheckCoverage -->|Yes| RemoveLine["removeLineAtIndex:<br/>Delete line object"]
    CheckCoverage -->|No| ModifyString["Remove substring<br/>from line.string"]
    RemoveLine --> AdjustPos2["decrementLinePositionsFromIndex:<br/>Shift positions"]
    ModifyString --> AdjustPos2
    
    AdjustPos1 --> CollectIndices["Build changedIndices<br/>NSMutableIndexSet"]
    AdjustPos2 --> CollectIndices
    ParseBoth --> CollectIndices
    
    CollectIndices --> CorrectParses["correctParsesInLines:<br/>Re-classify affected lines"]
    
    CorrectParses --> End["Return to editor<br/>via delegate callbacks"]
    
    style FindLine fill:#d4edda
    style AddLines fill:#fff3cd
    style CorrectParses fill:#e1f5ff
```

**Diagram: Continuous Parsing Flow**

Continuous parsing handles incremental changes. Text additions insert characters into existing lines and create new line objects when line breaks are added. Removals delete characters or entire lines. All operations adjust the position offsets of subsequent lines. Changed line indices are collected and re-classified through `correctParsesInLines:`.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:332-569]()

### Rule-Based Type Classification

```mermaid
flowchart LR
    Line["Line object<br/>string + position"] --> Iterate["Iterate through<br/>parsingRules array"]
    
    Iterate --> Rule1["ParsingRule.validate:<br/>Check conditions"]
    
    subgraph "ParsingRule Conditions"
        Length["Minimum length<br/>minimumLength"]
        PrevEmpty["previousIsEmpty<br/>PreviousIsEmpty option"]
        Prefix["beginsWith<br/>Array of prefixes"]
        Suffix["endsWith<br/>Array of suffixes"]
        Caps["allCapsUntilParentheses<br/>ALL CAPS check"]
        PrevType["previousTypes<br/>NSIndexSet of allowed types"]
    end
    
    Rule1 --> Length
    Length --> PrevEmpty
    PrevEmpty --> Prefix
    Prefix --> Suffix
    Suffix --> Caps
    Caps --> PrevType
    
    PrevType --> Match{All conditions<br/>satisfied?}
    Match -->|Yes| Return["Return resultingType<br/>from rule"]
    Match -->|No| NextRule["Try next rule"]
    
    NextRule --> Rule1
    
    Return --> AssignType["line.type = resultingType"]
    
    style Rule1 fill:#d4edda
    style Match fill:#fff3cd
```

**Diagram: Rule-Based Type Classification Process**

Type classification uses an ordered array of `ParsingRule` objects. Each rule validates a line against multiple conditions: length requirements, preceding line state, prefix/suffix matching, capitalization, and previous line types. The first matching rule determines the line type.

**Rule Examples:**

| Rule | Resulting Type | Conditions |
|------|----------------|------------|
| `beginsWith: [".", "．"]` | `heading` | `PreviousIsEmpty`, excludes `excludedAfterPrefix: ["."]` |
| `beginsWith: ["int", "ext", "i/e"]` | `heading` | `PreviousIsEmpty`, requires `requiredAfterPrefix: [" ", "."]` |
| `beginsWith: ["@"]` | `character` | `PreviousIsEmpty`, `AllCapsUntilParentheses`, `minimumLength: 2` |
| `beginsWith: ["("]`, `previousTypes: [character, dialogue]` | `parenthetical` | `AllowsLeadingWhitespace`, `PreviousIsNotEmpty` |
| `previousTypes: [character, dialogue, parenthetical]` | `dialogue` | `AllowsLeadingWhitespace`, `PreviousIsNotEmpty`, `minimumLength: 0` |

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:139-176](), [Frameworks/BeatParsing/BeatParsing/Parsing/Experiments/ParsingRule.m:139-263]()

---

## Inline Formatting

Lines contain character-level formatting encoded as index sets.

### Formatting Types

```mermaid
graph LR
    Line["Line.string"] --> Parse["parseInlineFormattingFor:"]
    
    Parse --> Bold["**bold**<br/>boldRanges"]
    Parse --> Italic["*italic*<br/>italicRanges"]
    Parse --> Underline["_underline_<br/>underlinedRanges"]
    Parse --> BoldItalic["***bold italic***<br/>boldItalicRanges"]
    Parse --> Strikeout["~~strikeout~~<br/>strikeoutRanges"]
    Parse --> Notes["[[note]]<br/>noteRanges"]
    Parse --> Omit["/*omit*/<br/>omittedRanges"]
    Parse --> Escape["\\escaped<br/>escapeRanges"]
    
    Bold --> IndexSet["NSMutableIndexSet<br/>Character indices"]
    Italic --> IndexSet
    Underline --> IndexSet
    BoldItalic --> IndexSet
    Strikeout --> IndexSet
    Notes --> IndexSet
    Omit --> IndexSet
    Escape --> IndexSet
    
    style Parse fill:#d4edda
    style IndexSet fill:#fff3cd
```

**Diagram: Inline Formatting Ranges**

Inline formatting is parsed by iterating through the character array and identifying delimiter pairs (e.g., `*...*` for italic). The ranges between delimiters are stored in `NSMutableIndexSet` properties. Escape characters (`\`) prevent formatting interpretation. Notes `[[...]]` and omissions `/*...*/` can span multiple lines.

**Processing:**

1. Convert `line.string` to `unichar` array for efficient iteration
2. Track open/close delimiters and nesting depth
3. Exclude omit asterisks from formatting detection (stored in `excluded` index set)
4. Handle multi-line notes/omits via `noteIn`/`omitIn` and `noteOut`/`omitOut` flags
5. Store resolved ranges in corresponding index set properties

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:879-950](), [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:915-1000]()

---

## Document Settings

### Settings Persistence

`BeatDocumentSettings` stores document-specific configuration as a JSON block embedded in Fountain files using comment syntax for compatibility.

**Format:**

```
/* If you're seeing this, you can remove the following stuff - BEAT:
{
  "Revision": ["generation1", "generation2"],
  "Revision Level": 0,
  "Scene Numbering Starts From": 1,
  "Tags": {...},
  "Caret Position": 1234,
  "Active Plugins": ["Plugin1", "Plugin2"],
  ...
}
END_BEAT */
```

**Key Settings:**

| Key | Type | Purpose |
|-----|------|---------|
| `DocSettingRevisions` | `NSArray` | Revision generation data |
| `DocSettingRevisionLevel` | `NSInteger` | Current revision color index |
| `DocSettingTags` | `NSDictionary` | Scene/character tags |
| `DocSettingCaretPosition` | `NSInteger` | Saved cursor position |
| `DocSettingActivePlugins` | `NSArray` | Plugins to auto-load |
| `DocSettingHeadingUUIDs` | `NSDictionary` | Scene UUID mappings |
| `DocSettingWindowWidth`/`Height` | `NSNumber` | Window size |
| `DocSettingStylesheet` | `NSString` | Style template name |
| `DocSettingPageSize` | `NSInteger` | Paper size enum |

**Operations:**

```objc
// Setting values
[settings setBool:@"key" as:YES];
[settings setInt:@"key" as:42];
[settings set:@"key" as:@"value"];

// Getting values
bool value = [settings getBool:@"key"];
NSInteger number = [settings getInt:@"key"];
id object = [settings get:@"key"];

// Serialization
NSString *json = [settings getSettingsString];
NSRange range = [settings readSettingsAndReturnRange:fileContent];
```

**Sources:** [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.h:1-100](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:1-300]()

### Export Settings

`BeatExportSettings` configures operation-specific rendering options.

**Export Operations:**

| Operation | Purpose | Typical Use |
|-----------|---------|-------------|
| `ForPrint` | Final output | PDF generation for printing |
| `ForPreview` | Live preview | Quick Look, preview panel |
| `ForQuickLook` | macOS Quick Look | Finder preview |

**Configuration Options:**

```objc
// Create settings for print operation
BeatExportSettings *settings = [BeatExportSettings operation:ForPrint
                                                     delegate:self];

// Configure visibility
settings.printSceneNumbers = YES;
settings.printNotes = NO;
settings.hidePageNumbers = NO;

// Set paper size
settings.paperSize = BeatA4; // or BeatUSLetter

// Configure revision highlighting
settings.revisionHighlightMode = BeatExportRevisionHighlightColor;
settings.revisions = [NSIndexSet indexSetWithIndexesInRange:NSMakeRange(0, 8)];

// Custom styling
settings.customCSS = @"/* custom styles */";
settings.simpleSceneHeadings = NO;
```

**Sources:** [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.h:1-124](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.m:1-178]()

---

## Outline Management

### Outline Structure

```mermaid
graph TB
    subgraph "Outline Hierarchy"
        Parser["ContinuousFountainParser<br/>outline array"] --> Root1["OutlineScene<br/>type: section<br/>depth: 1"]
        Parser --> Root2["OutlineScene<br/>type: heading<br/>sceneNumber: 1"]
        
        Root1 --> Section1Child1["OutlineScene<br/>type: section<br/>depth: 2"]
        Root1 --> Section1Child2["OutlineScene<br/>type: heading<br/>sceneNumber: 1A"]
        
        Section1Child1 --> NestedScene["OutlineScene<br/>type: heading<br/>sceneNumber: 2"]
        
        Root2 --> Scene1Line["Line<br/>type: heading<br/>string: 'INT. HOUSE'"]
        Section1Child2 --> Scene1ALine["Line<br/>type: heading"]
        NestedScene --> Scene2Line["Line<br/>type: heading"]
    end
    
    subgraph "Associated Data"
        Scene1Line --> Synopses["Synopsis lines<br/>Array&lt;Line*&gt;"]
        Scene1Line --> Beats["Story beats<br/>[[beat: PLOT]]"]
        Scene1Line --> Marker["Color marker<br/>@red"]
    end
    
    style Parser fill:#d4edda
    style Root1 fill:#fff3cd
    style Scene1Line fill:#e1f5ff
```

**Diagram: Outline Scene Hierarchy**

The outline is a tree structure where `OutlineScene` objects represent scenes (headings) and sections. Sections can nest arbitrarily deep (indicated by `#` count). Each scene references its `Line` object and can have associated synopsis lines, story beats, and color markers.

**Outline Updates:**

Changes to outline elements trigger updates tracked in `OutlineChanges`:

```objc
@property NSMutableArray* added;      // New scenes/sections
@property NSMutableArray* removed;    // Deleted scenes/sections
@property NSMutableArray* updated;    // Modified scenes/sections
```

The parser calls `addUpdateToOutlineAtLine:didChangeType:` when:
- A line's type changes to/from heading or section
- Notes are added/removed (may contain synopsis)
- Markers are modified
- Macros are updated

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:83-105](), [Frameworks/BeatParsing/BeatParsing/Parsing/Extensions/ContinuousFountainParser+Outline.h:1-50]()

---

## Delegate Protocol

The parser communicates with the document controller via `ContinuousFountainParserDelegate`.

**Protocol Methods:**

```objc
@protocol ContinuousFountainParserDelegate <NSObject>

// Required properties
@property (nonatomic, readonly) BeatDocumentSettings *documentSettings;
@property (nonatomic, readonly) Line* characterInputForLine;
@property (nonatomic, readonly) NSRange selectedRange;
@property (nonatomic, readonly) NSIndexSet* disabledTypes;

// Required methods
- (Line*)currentLine;
- (void)reformatLinesAtIndices:(NSMutableIndexSet*)indices;
- (void)applyFormatChanges;
- (void)lineWasRemoved:(Line*)line;

@end
```

**Usage Pattern:**

1. Document controller receives text change notification
2. Controller calls `parseChangeInRange:withString:`
3. Parser updates `lines` array and `changedIndices`
4. Parser calls `[delegate applyFormatChanges]`
5. Controller iterates `changedIndices` and reformats lines

**Thread Safety:**

- Parser access to `lines` is synchronized with `@synchronized`
- Use `safeLines` method to get thread-safe copy
- `selectedRange` should only be accessed on main thread

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:23-41]()

---

## Static vs. Continuous Parsing

The parser supports two modes:

| Mode | Usage | Characteristics |
|------|-------|-----------------|
| **Continuous** | Editor | Incremental updates, maintains `changedIndices`, connected to delegate |
| **Static** | Export/Analysis | One-time parse, no change tracking, no delegate |

**Static Parsing Initialization:**

```objc
// Create static parser with settings
BeatDocumentSettings *settings = [BeatDocumentSettings new];
ContinuousFountainParser *parser = [parser initStaticParsingWithString:text
                                                              settings:settings];

// Access parsed data
for (Line *line in parser.lines) {
    // Process each line
}
```

**Continuous Parsing Initialization:**

```objc
// Create continuous parser with delegate
ContinuousFountainParser *parser = [parser initWithString:text 
                                                 delegate:self];

// Handle edits
[parser parseChangeInRange:editRange withString:replacementText];

// Apply formatting for changed lines
[self.formatter formatLinesAtIndices:parser.changedIndices];
```

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:102-187]()

---

## Performance Optimizations

### Binary Search for Line Lookup

Finding a line at a given character position uses binary search:

```objc
- (NSUInteger)lineIndexAtPosition:(NSInteger)position {
    // Binary search in lines array
    NSUInteger low = 0;
    NSUInteger high = self.lines.count;
    
    while (low < high) {
        NSUInteger mid = (low + high) / 2;
        Line *line = self.lines[mid];
        
        if (position < line.position) high = mid;
        else if (position >= NSMaxRange(line.range)) low = mid + 1;
        else return mid;
    }
    
    return NSNotFound;
}
```

Time complexity: O(log n) vs. O(n) for linear search.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/Extensions/ContinuousFountainParser+Lookup.m:1-100]()

### Changed Indices Tracking

Rather than reformatting the entire document on each change, the parser maintains an index set of modified lines:

```objc
@property (nonatomic) NSMutableIndexSet* changedIndices;
```

Only lines in this set are re-attributed and redrawn by the editor.

### Position Adjustment

When lines are added/removed, subsequent line positions must be updated:

```objc
// Efficient single-pass position adjustment
- (void)adjustLinePositionsFrom:(NSInteger)index {
    if (index >= self.lines.count) return;
    
    Line* line = self.lines[index];
    NSInteger delta = NSMaxRange(line.range);
    index++;
    
    for (; index < self.lines.count; index++) {
        Line* l = self.lines[index];
        l.position = delta;
        delta = NSMaxRange(l.range);
    }
}
```

This replaces separate increment/decrement operations with a single forward pass.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:800-832]()

---

## Macro System

Macros allow dynamic content insertion using `{{macro_name}}` syntax.

**Macro Types:**

| Macro | Output | Example |
|-------|--------|---------|
| `{{page}}` | Current page number | `3` |
| `{{scene}}` | Current scene number | `15` |
| `{{date}}` | Current date | `2024-01-15` |
| `{{time}}` | Current time | `14:30` |
| Custom | User-defined values | User-configurable |

**Resolution Process:**

```mermaid
flowchart LR
    Line["Line with macros<br/>{{page}} / {{scene}}"] --> Detect["macroRanges<br/>NSMutableIndexSet"]
    Detect --> Flag["Parser sets<br/>macrosNeedUpdate = true"]
    Flag --> Update["updateMacros called<br/>After parsing complete"]
    
    Update --> Parser["BeatMacroParser.new"]
    Parser --> Iterate["Iterate lines with<br/>macroRanges.count > 0"]
    Iterate --> Resolve["resolveMacrosOn:parser:<br/>Parse each macro"]
    
    Resolve --> Store["Store in<br/>line.resolvedMacros<br/>NSDictionary"]
    Store --> Render["Editor replaces macros<br/>when rendering"]
    
    style Detect fill:#d4edda
    style Resolve fill:#fff3cd
    style Store fill:#e1f5ff
```

**Diagram: Macro Resolution Flow**

Macros are detected during line parsing and their ranges stored. After parsing completes, `updateMacros` resolves each macro through `BeatMacroParser` and stores results in `line.resolvedMacros` dictionary (keyed by range). The editor replaces macros during text rendering.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/Extensions/ContinuousFountainParser+Macros.m:1-54]()

---

## Integration with BeatCore

BeatParsing operates independently but integrates with BeatCore for editor functionality:

```mermaid
flowchart LR
    subgraph "BeatCore"
        TextStorage["NSTextStorage<br/>Attributed text"]
        TextView["BXTextView<br/>User edits"]
        Formatting["BeatEditorFormatting<br/>Apply attributes"]
    end
    
    subgraph "BeatParsing"
        Parser["ContinuousFountainParser"]
        Lines["Line objects"]
        Changed["changedIndices"]
    end
    
    TextView -->|"Text change"| TextStorage
    TextStorage -->|"shouldChangeText:"| Parser
    
    Parser -->|"Parse and classify"| Lines
    Lines -->|"Track modified"| Changed
    
    Parser -->|"applyFormatChanges"| Formatting
    Formatting -->|"Read changedIndices"| Changed
    Formatting -->|"Set attributes"| TextStorage
    
    style Parser fill:#d4edda
    style Formatting fill:#fff3cd
```

**Diagram: BeatCore Integration**

The document controller acts as the bridge, receiving text changes from `NSTextStorage` and forwarding them to the parser. After parsing, the controller reads `changedIndices` and instructs `BeatEditorFormatting` to apply visual attributes based on line types.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:23-41]()

---

# Page: ContinuousFountainParser

# ContinuousFountainParser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h
- Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m
- Frameworks/BeatParsing/BeatParsing/Parsing/Experiments/ParsingRule.h
- Frameworks/BeatParsing/BeatParsing/Parsing/Experiments/ParsingRule.m
- Frameworks/BeatParsing/BeatParsing/Parsing/Extensions/ContinuousFountainParser+Macros.h
- Frameworks/BeatParsing/BeatParsing/Parsing/Extensions/ContinuousFountainParser+Macros.m
- Frameworks/BeatParsing/BeatParsing/Parsing/Line.m

</details>



`ContinuousFountainParser` is the core parsing engine within the BeatParsing framework responsible for interpreting Fountain screenplay format and maintaining the document's structural representation in real-time. It operates as an incremental parser that continuously monitors text changes, classifies line types, maintains the outline hierarchy, and tracks which lines need reformatting—enabling responsive editing even in large screenplays.

For information about the Line data model that the parser produces, see [Line and OutlineScene Model](#2.2). For document settings and how they're embedded in files, see [Document Settings and Export Configuration](#2.3).

---

## Purpose and Responsibilities

`ContinuousFountainParser` serves multiple roles:

- **Incremental text parsing**: Processes text changes as they occur, updating only affected lines rather than reparsing the entire document
- **Line type classification**: Determines the Fountain element type (heading, action, dialogue, etc.) for each line based on syntax rules
- **Structure maintenance**: Builds and updates the document outline hierarchy (`OutlineScene` tree) from headings and sections
- **Change tracking**: Maintains an index set of lines requiring reformatting, allowing the editor to apply visual styles efficiently
- **Position management**: Tracks the character position of each line in the document to maintain text/parser synchronization
- **Dual-mode operation**: Functions both as a continuous parser for live editing and as a static parser for export operations

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:70-179](), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:10-34]()

---

## Initialization and Parsing Modes

### Initialization Methods

The parser supports multiple initialization patterns depending on the use case:

| Method | Mode | Use Case |
|--------|------|----------|
| `initWithString:delegate:` | Continuous | Editor integration with live updates |
| `initWithString:` | Static | One-time parsing without delegate |
| `initStaticParsingWithString:settings:` | Static | Export/preview with custom settings |
| `initWithString:delegate:nonContinuous:` | Configurable | Advanced control over parsing mode |

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:102-187]()

### Continuous vs. Static Parsing

```mermaid
graph TB
    subgraph Continuous["Continuous Mode (Editor)"]
        ContInit["initWithString:delegate:"]
        ContDelegate["Delegate Required"]
        ContChanges["parseChangeInRange:withString:"]
        ContIncremental["Incremental Updates"]
        ContReformat["changedIndices → Reformat"]
    end
    
    subgraph Static["Static Mode (Export/Preview)"]
        StatInit["initStaticParsingWithString:settings:"]
        StatDelegate["No Delegate"]
        StatFullParse["parseText: (full)"]
        StatComplete["Complete Line Array"]
        StatNoTracking["No Change Tracking"]
    end
    
    ContInit --> ContDelegate
    ContDelegate --> ContChanges
    ContChanges --> ContIncremental
    ContIncremental --> ContReformat
    
    StatInit --> StatDelegate
    StatDelegate --> StatFullParse
    StatFullParse --> StatComplete
    StatComplete --> StatNoTracking
    
    style ContInit fill:#f9f9f9
    style StatInit fill:#f9f9f9
```

**Continuous mode** is designed for interactive editing. The parser maintains a reference to a `ContinuousFountainParserDelegate` (typically the document controller) and processes text changes incrementally. After each change, it populates `changedIndices` with line indices requiring reformatting, and the delegate applies visual attributes.

**Static mode** is used for export operations, print preview, or when a one-time parse is needed. The parser has no delegate connection and processes the entire text in a single pass. The `nonContinuous` property prevents change tracking and outline update mechanisms from activating.

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:118-136](), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:23-41]()

---

## Core Data Structures

### Primary Properties

| Property | Type | Purpose |
|----------|------|---------|
| `lines` | `NSMutableArray<Line*>*` | Ordered array of all parsed lines |
| `changedIndices` | `NSMutableIndexSet*` | Indices of lines requiring reformatting |
| `outline` | `NSMutableArray<OutlineScene*>*` | Hierarchical scene/section structure |
| `titlePage` | `NSMutableArray*` | Title page elements as key-value dictionaries |
| `delegate` | `id<ContinuousFountainParserDelegate>` | Document controller for callbacks |
| `editedRange` | `NSRange` | Most recently edited character range |
| `lastEditedLine` | `Line*` | Cached reference to most recently edited line |

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:78-98](), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:60-73]()

### Parsing Rules System

The parser uses a rule-based system for line type detection. Rules are defined as `ParsingRule` objects specifying conditions like:

```mermaid
graph LR
    Rule["ParsingRule"]
    Rule --> Type["resultingType (LineType enum)"]
    Rule --> Options["options (bitmask)"]
    Rule --> Prefix["beginsWith patterns"]
    Rule --> Suffix["endsWith patterns"]
    Rule --> PrevType["previousTypes requirements"]
    Rule --> MinLen["minimumLength / minimumLengthAtInput"]
    
    Options --> PrevEmpty["PreviousIsEmpty"]
    Options --> AllCaps["AllCapsUntilParentheses"]
    Options --> LeadWS["AllowsLeadingWhitespace"]
```

Rules are evaluated in order, with the first matching rule determining the line's type. This array is initialized in the parser's constructor.

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:139-176](), [Frameworks/BeatParsing/BeatParsing/Parsing/Experiments/ParsingRule.h:13-115]()

---

## Full Text Parsing

### Initial Parse Flow

When the parser is initialized with a complete text string, `parseText:` performs a linear, one-time parse:

```mermaid
flowchart TD
    Start["parseText: called"]
    Split["Split text by newlines"]
    CreateLines["Create Line objects"]
    Loop["For each line"]
    ParseType["parseTypeAndFormattingForLine:atIndex:"]
    QuickFix["Fix ALL CAPS action → character cue confusion"]
    UpdatePos["Update line positions"]
    BuildOutline["updateOutline"]
    MarkChanged["Mark all lines as changed"]
    SetUUIDs["setIdentifiersForOutlineElements"]
    
    Start --> Split
    Split --> CreateLines
    CreateLines --> Loop
    Loop --> ParseType
    ParseType --> QuickFix
    QuickFix --> UpdatePos
    UpdatePos --> Loop
    Loop --> BuildOutline
    BuildOutline --> MarkChanged
    MarkChanged --> SetUUIDs
```

The parser iterates through each line sequentially, creating `Line` objects with their position in the text. A special quick-fix handles the ambiguity between ALL CAPS action lines and character cues—if a potential character cue is followed by an empty line, it's likely just action text.

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:258-306]()

---

## Incremental Parsing Pipeline

### Change Detection Entry Point

Continuous parsing operates through `parseChangeInRange:withString:`:

```mermaid
flowchart LR
    TextEdit["Text view edit occurs"]
    ShouldChange["shouldChangeTextInRange: (macOS)<br/>textStorageDidProcessEditing: (iOS)"]
    ParseChange["parseChangeInRange:withString:"]
    ProcessChanges["processLineChanges:"]
    CorrectParses["correctParsesInLines:"]
    Delegate["delegate applyFormatChanges"]
    
    TextEdit --> ShouldChange
    ShouldChange --> ParseChange
    ParseChange --> ProcessChanges
    ProcessChanges --> CorrectParses
    CorrectParses --> Delegate
```

This method receives a `range` indicating where the edit occurred and a `string` containing the replacement text. The method determines whether this is an addition, removal, or replacement and routes to the appropriate handler.

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:332-360]()

### Processing Line Changes

The `processLineChanges:withString:` method classifies the edit type:

| Condition | Classification | Handler |
|-----------|---------------|----------|
| `range.length == 0` | Addition | `parseAddition:atPosition:` |
| `string.length == 0` | Removal | `parseRemovalAt:` |
| Both > 0 | Replacement | `parseRemovalAt:` then `parseAddition:` |

Each handler returns a set of changed line indices, which are merged and passed to `correctParsesInLines:`.

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:344-360]()

---

## Addition Parsing

### Handling Inserted Text

When text is added, `parseAddition:atPosition:` handles both simple insertions and line break insertions:

```mermaid
flowchart TD
    Start["parseAddition:atPosition:"]
    FindLine["lineIndexAtPosition:"]
    GetLine["Get current line"]
    Split["Split line at insertion point"]
    
    CheckBreaks{"String contains<br/>line breaks?"}
    Simple["Append to current line"]
    Complex["Iterate through characters"]
    
    Loop["For each character"]
    IsBreak{"Character == \\n?"}
    Append["Append to current line"]
    NewLine["addLineWithString: at next index"]
    IncrLine["Increment line index"]
    Continue["Continue iteration"]
    
    AdjustPos["adjustLinePositionsFrom:"]
    MarkChanged["Add indices to changedIndices"]
    
    Start --> FindLine
    FindLine --> GetLine
    GetLine --> Split
    Split --> CheckBreaks
    CheckBreaks -->|No| Simple
    CheckBreaks -->|Yes| Complex
    Complex --> Loop
    Loop --> IsBreak
    IsBreak -->|No| Append
    IsBreak -->|Yes| NewLine
    NewLine --> IncrLine
    IncrLine --> Continue
    Append --> Continue
    Continue --> Loop
    Simple --> AdjustPos
    Loop --> AdjustPos
    AdjustPos --> MarkChanged
```

The method processes line breaks by iterating through each character in the added string. When a `\n` is encountered, it creates a new `Line` object and adjusts positions for all subsequent lines. This character-by-character approach handles multi-byte Unicode characters correctly.

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:366-490]()

---

## Removal Parsing

### Handling Deleted Text

The `parseRemovalAt:` method handles text deletion, which may span multiple lines:

```mermaid
flowchart TD
    Start["parseRemovalAt: range"]
    FindFirst["lineIndexAtPosition: range.location"]
    FindLast["lineIndexAtPosition: NSMaxRange(range)"]
    
    Loop["While range.length > 0"]
    GetLine["Get line at index"]
    CheckIntersection["NSIntersectionRange"]
    
    FullLine{"Intersection covers<br/>entire line?"}
    RemoveLine["removeLineAtIndex:"]
    PartialRemove["Remove substring from line"]
    DecrementPos["decrementLinePositionsFromIndex:"]
    
    SubtractLen["Subtract from range.length"]
    
    CheckJoin{"firstIndex != lastIndex<br/>and both lines exist?"}
    JoinLines["Append lastLine to firstLine<br/>removeLineAtIndex: lastIndex"]
    
    MarkIndices["Add firstIndex to changedIndices"]
    CheckOmit{"Line had omitOut<br/>or was empty?"}
    MarkNext["Add firstIndex+1 to changedIndices"]
    
    Start --> FindFirst
    FindFirst --> FindLast
    FindLast --> Loop
    Loop --> GetLine
    GetLine --> CheckIntersection
    CheckIntersection --> FullLine
    FullLine -->|Yes| RemoveLine
    FullLine -->|No| PartialRemove
    PartialRemove --> DecrementPos
    RemoveLine --> SubtractLen
    DecrementPos --> SubtractLen
    SubtractLen --> Loop
    Loop --> CheckJoin
    CheckJoin -->|Yes| JoinLines
    CheckJoin -->|No| MarkIndices
    JoinLines --> MarkIndices
    MarkIndices --> CheckOmit
    CheckOmit -->|Yes| MarkNext
```

The method maintains the edited range's length as it processes, subtracting the removed portion of each line. If the removal spans multiple lines, it joins the first and last lines after removing the intermediate ones. Special attention is paid to omitted ranges and empty lines, which may affect neighboring lines' types.

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:495-569]()

---

## Line Management Operations

### Adding and Removing Lines

```mermaid
graph LR
    subgraph Add["addLineWithString:atPosition:lineIndex:"]
        CreateLine["Create Line object"]
        InsertLine["Insert into lines array"]
        IncrementPos["incrementLinePositionsFromIndex:"]
        ClearCache["Clear lastEditedLine cache"]
    end
    
    subgraph Remove["removeLineAtIndex:"]
        CheckOutline{"Line is outline<br/>element?"}
        RemoveOutline["removeOutlineElementForLine:"]
        RemoveFromArray["Remove from lines array"]
        DecrementPos["decrementLinePositionsFromIndex:"]
        NotifyDelegate["delegate lineWasRemoved:"]
        ClearUUID["Remove from uuidTable"]
    end
    
    Add --> Remove
```

When adding a line, the parser creates a new `Line` object, inserts it at the specified index, and increments all subsequent line positions by 1 (for the line break character). Removing a line triggers outline cleanup if the line was a heading or section, then removes it from the array and decrements subsequent positions.

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:575-608]()

---

## Correcting Parsed Content

### The correctParsesInLines: Loop

After line structure changes, `correctParsesInLines:` reprocesses affected lines:

```mermaid
flowchart TD
    Start["correctParsesInLines: indexSet"]
    
    Loop{"indexSet.count > 0?"}
    GetLowest["Get lowestIndex"]
    CallCorrect["correctParseInLine:indicesToDo:"]
    
    CheckValid{"Index in range?"}
    RemoveIndex["Remove from indexSet"]
    Return["Return"]
    
    SaveOld["Save oldType, oldOmitOut"]
    ParseType["parseTypeAndFormattingForLine:"]
    
    CheckTypeChange{"Type changed?"}
    UpdateOutline["Add/remove/update outline"]
    
    CheckNext{"Should reparse<br/>next line?"}
    AddNext["Add index+1 to indexSet"]
    
    AddChanged["Add index to changedIndices"]
    LoopBack["Continue loop"]
    
    Start --> Loop
    Loop -->|Yes| GetLowest
    GetLowest --> CallCorrect
    CallCorrect --> CheckValid
    CheckValid -->|No| RemoveIndex
    RemoveIndex --> Return
    CheckValid -->|Yes| SaveOld
    SaveOld --> ParseType
    ParseType --> CheckTypeChange
    CheckTypeChange -->|Yes| UpdateOutline
    CheckTypeChange -->|No| CheckNext
    UpdateOutline --> CheckNext
    CheckNext -->|Yes| AddNext
    CheckNext -->|No| AddChanged
    AddNext --> AddChanged
    AddChanged --> LoopBack
    LoopBack --> Loop
    Loop -->|No| Return
```

The method processes the lowest index first, removing it from the set after handling. If the line's type changes or it becomes/ceases to be an outline element, outline management is triggered. Critically, if the current line's type change affects the next line (e.g., becoming empty before a potential character cue), that index is added to the set for reprocessing.

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:656-790]()

### Cascading Corrections

Certain line type changes trigger cascading reparses:

| Condition | Triggers Next Line Reparse |
|-----------|---------------------------|
| Type changed | Always |
| Line is title page element | Always |
| Became empty | If next line requires empty predecessor |
| `omitOut` changed | Always (unterminated omissions) |
| Is dialogue element | If entering/exiting dialogue block |

This ensures that contextual rules (like "character cue requires preceding empty line") are maintained after edits.

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:758-787]()

---

## Rule-Based Type Detection

### The ruleBasedParsingFor: Method

Type detection operates by iterating through the `parsingRules` array:

```mermaid
flowchart LR
    Start["ruleBasedParsingFor:atIndex:"]
    GetContext["Get previousLine, nextLine"]
    
    LoopRules["For each ParsingRule"]
    Validate["rule validate:previousLine:nextLine:delegate:"]
    
    Match{"Rule matches?"}
    ReturnType["Return rule.resultingType"]
    Continue["Try next rule"]
    
    DefaultAction["Return 'action' as default"]
    
    Start --> GetContext
    GetContext --> LoopRules
    LoopRules --> Validate
    Validate --> Match
    Match -->|Yes| ReturnType
    Match -->|No| Continue
    Continue --> LoopRules
    LoopRules --> DefaultAction
```

Each `ParsingRule` encapsulates a set of conditions (prefix patterns, suffix patterns, previous line type requirements, capitalization rules, etc.). The `validate:` method checks all conditions against the current line and its context. The first matching rule determines the line type.

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:1354-1373](), [Frameworks/BeatParsing/BeatParsing/Parsing/Experiments/ParsingRule.m:139-206]()

### Example Rule Definitions

From the parser's initialization:

```
heading: [ParsingRule type:heading 
                  options:PreviousIsEmpty 
               beginsWith:@[@".", @"．"] 
       excludedAfterPrefix:@[@"."]]
```

This rule matches lines that:
- Are preceded by an empty line
- Begin with `.` (forced heading marker)
- Do NOT begin with `..` (which would be an omission marker)

```
character: [ParsingRule type:character 
                     options:(PreviousIsEmpty | AllCapsUntilParentheses | AllowsLeadingWhitespace) 
               minimumLength:2 
        minimumLengthAtInput:3]
```

This rule matches lines that:
- Are preceded by an empty line
- Are all uppercase until the first parenthesis (if any)
- Allow leading whitespace (for indentation)
- Are at least 2 characters long (3 during input to avoid premature classification)

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:141-176]()

---

## Position Tracking and Synchronization

### Position Management System

Each `Line` object stores its `position` property—the character index in the document where the line begins. This is critical for maintaining synchronization between the text view and parser:

```mermaid
graph TB
    subgraph TextView["Text View / Storage"]
        TextString["NSTextStorage<br/>string property"]
        CharPos["Character positions"]
    end
    
    subgraph Parser["ContinuousFountainParser"]
        LinesArray["lines array"]
        Line1["Line 0: position=0"]
        Line2["Line 1: position=54"]
        Line3["Line 2: position=109"]
    end
    
    subgraph Sync["Synchronization"]
        LookupPos["lineIndexAtPosition:"]
        LookupIndex["lineAtIndex:"]
        RangeMatch["line.range matches text range"]
    end
    
    TextString --> CharPos
    CharPos --> Sync
    
    LinesArray --> Line1
    LinesArray --> Line2
    LinesArray --> Line3
    Line1 --> Sync
    Line2 --> Sync
    Line3 --> Sync
```

**Critical Warning**: The parser and text view can go out of sync if changes aren't reported correctly. On macOS, changes should be sent from `shouldChangeTextInRange:`. On iOS, use the text storage delegate's `textStorageDidProcessEditing:` method.

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:15-25]()

### Position Adjustment Methods

| Method | Purpose |
|--------|---------|
| `adjustLinePositionsFrom:` | Modern method: calculates positions based on actual line lengths |
| `incrementLinePositionsFromIndex:amount:` | Legacy method: adds fixed amount to all positions |
| `decrementLinePositionsFromIndex:amount:` | Legacy method: subtracts fixed amount from all positions |

The `adjustLinePositionsFrom:` method is preferred as it automatically calculates the correct position for each line based on the previous line's range, eliminating manual position tracking errors.

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:800-832]()

---

## Line Type and Formatting Parsing

### The parseTypeAndFormattingForLine: Method

This is the core per-line parsing method called both during initial parse and incremental updates:

```mermaid
flowchart TD
    Start["parseTypeAndFormattingForLine:atIndex:"]
    SaveOld["Save oldType"]
    ResetEscape["Reset escapeRanges"]
    
    ParseType["ruleBasedParsingFor:"]
    CheckDisabled{"Type in<br/>delegate.disabledTypes?"}
    ForceAction["Set type to action/empty"]
    
    ParseNotes["parseNotesFor:"]
    ParseInline["parseInlineFormattingFor:"]
    SetColor["Set color for outline elements"]
    ParseMarker["Parse marker"]
    SetTitleRange["Set titleRange for title page"]
    
    Start --> SaveOld
    SaveOld --> ResetEscape
    ResetEscape --> ParseType
    ParseType --> CheckDisabled
    CheckDisabled -->|Yes| ForceAction
    CheckDisabled -->|No| ParseNotes
    ForceAction --> ParseNotes
    ParseNotes --> ParseInline
    ParseInline --> SetColor
    SetColor --> ParseMarker
    ParseMarker --> SetTitleRange
```

The method follows a pipeline:
1. Determine line type using rules
2. Override with `action` if the type is disabled in settings
3. Parse multi-line notes and omissions
4. Parse inline formatting (bold, italic, underline, strikethrough)
4. Set color metadata for outline elements
5. Parse scene markers
6. Identify title page key ranges

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:839-877]()

### Inline Formatting Detection

The `parseInlineFormattingFor:` method handles Fountain markup:

```mermaid
graph LR
    CharArray["Convert string to unichar array"]
    Omits["Parse omitted ranges<br/>(/*...*/)<br/>Store asterisks in 'excluded'"]
    Notes["Parse note ranges<br/>([[...]])"]
    
    Formatting["Parse inline formatting<br/>with InlineFormatting class"]
    Bold["boldRanges (**)"]
    Italic["italicRanges (*)"]
    Underline["underlinedRanges (_)"]
    Strike["strikeoutRanges"]
    
    CharArray --> Omits
    Omits --> Notes
    Notes --> Formatting
    Formatting --> Bold
    Formatting --> Italic
    Formatting --> Underline
    Formatting --> Strike
```

The method first handles multi-line constructs (omissions and notes can span lines), then delegates to the `InlineFormatting` class for single-line markup. The `excluded` index set prevents asterisks within omissions from being interpreted as italic/bold markers.

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:879-912]()

---

## Outline Management

### Building the Outline Hierarchy

The parser maintains an `outline` array containing `OutlineScene` objects for headings and sections:

```mermaid
graph TD
    Line["Line with type==heading or type==section"]
    CheckExists{"OutlineScene<br/>already exists<br/>for this line?"}
    Create["Create new OutlineScene"]
    Update["Update existing OutlineScene"]
    
    FindParent["Find parent scene based on<br/>section depth / scene order"]
    SetParent["scene.parent = parent"]
    AddChild["parent addChild:scene"]
    
    AddToOutline["Add to outline array"]
    UpdateChange["Add to outlineChanges"]
    
    Line --> CheckExists
    CheckExists -->|No| Create
    CheckExists -->|Yes| Update
    Create --> FindParent
    Update --> FindParent
    FindParent --> SetParent
    SetParent --> AddChild
    AddChild --> AddToOutline
    AddToOutline --> UpdateChange
```

Sections create hierarchy through their depth (number of `#` characters), while headings are sequential siblings. The `OutlineChanges` object tracks additions, removals, and modifications for efficient UI updates.

**Sources**: See [Line and OutlineScene Model](#2.2) for detailed outline management. Core methods referenced in [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:726-751]()

---

## Changed Indices Tracking

### The changedIndices System

The `changedIndices` property is a `NSMutableIndexSet` containing line array indices that require reformatting:

```mermaid
flowchart LR
    subgraph Parse["Parser Operations"]
        AddLine["Line added"]
        RemoveLine["Line removed"]
        TypeChange["Type changed"]
        InlineChange["Formatting changed"]
    end
    
    subgraph Tracking["Changed Indices"]
        AddIndex["Add to changedIndices"]
        Accumulate["Accumulate changes"]
    end
    
    subgraph Delegate["Delegate Callback"]
        ApplyFormat["applyFormatChanges"]
        EditorFormat["BeatEditorFormatting"]
        TextAttributes["Apply attributes to NSTextStorage"]
    end
    
    AddLine --> AddIndex
    RemoveLine --> AddIndex
    TypeChange --> AddIndex
    InlineChange --> AddIndex
    AddIndex --> Accumulate
    Accumulate --> ApplyFormat
    ApplyFormat --> EditorFormat
    EditorFormat --> TextAttributes
```

**Workflow**:
1. Parser operations add indices to `changedIndices` as they discover affected lines
2. After parsing completes, the delegate is notified
3. The document controller (implementing `ContinuousFountainParserDelegate`) calls `applyFormatChanges`
4. `BeatEditorFormatting` iterates through `changedIndices` and applies visual attributes to the corresponding text ranges in `NSTextStorage`
5. `changedIndices` is cleared for the next edit cycle

This separation allows the parser to focus on structure while delegating visual presentation to the formatting layer.

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:82](), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:789]()

---

## Lookup and Query Methods

### Line Lookup Operations

| Method | Purpose | Optimization |
|--------|---------|--------------|
| `lineAtPosition:` | Find line containing character position | Binary search with caching |
| `lineAtIndex:` | Get line at array index | Direct array access |
| `indexOfLine:` | Find array index for line object | Circular search starting from last result |
| `previousLine:` / `nextLine:` | Navigate adjacent lines | Bounds checking |

The `lineAtPosition:` method uses binary search and caches the last result in `lastLineIndex`, making sequential lookups (common during parsing) very fast.

**Sources**: See [ContinuousFountainParser+Lookup](#) extension for implementation details.

### Scene and Structure Queries

```mermaid
graph LR
    Scenes["scenes property"]
    Filter["Filter outline array"]
    OnlyHeadings["Return only heading-type scenes<br/>(exclude sections)"]
    
    NumScenes["numberOfScenes"]
    CountScenes["Count filtered scenes"]
    
    SafeLines["safeLines"]
    SyncCopy["@synchronized copy of lines array"]
    
    Scenes --> Filter
    Filter --> OnlyHeadings
    NumScenes --> CountScenes
    SafeLines --> SyncCopy
```

The `scenes` property returns only `OutlineScene` objects representing actual scenes (headings), filtering out structure elements (sections). The `safeLines` method provides a thread-safe snapshot of the lines array for use in background operations like pagination.

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:1641-1670]()

---

## Delegate Protocol

### ContinuousFountainParserDelegate

The delegate protocol defines the contract between the parser and document controller:

```objc
@protocol ContinuousFountainParserDelegate <NSObject>
@property (nonatomic, readonly) BeatDocumentSettings *documentSettings;
@property (nonatomic, readonly) Line* characterInputForLine;
@property (nonatomic, readonly) NSRange selectedRange;
@property (nonatomic, readonly) NSIndexSet* disabledTypes;

- (Line*)currentLine;
- (void)reformatLinesAtIndices:(NSMutableIndexSet*)indices;
- (void)applyFormatChanges;
- (void)lineWasRemoved:(Line*)line;
@end
```

**Key Properties**:
- `documentSettings`: Access to document-specific configuration (UUIDs enabled, revision tracking, etc.)
- `characterInputForLine`: The line where the user pressed Tab to enter a character name (for special handling)
- `selectedRange`: Current text selection (used to avoid prematurely reformatting lines being edited)
- `disabledTypes`: Line types that should be treated as action (for user-configurable element hiding)

**Key Methods**:
- `applyFormatChanges`: Signal that parser has finished and formatting should be applied
- `lineWasRemoved:`: Notification for cleanup (e.g., removing from change tracking, updating UI)

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:23-41]()

---

## Special Cases and Edge Handling

### Orphaned Character Cues

When a line break is inserted after a character cue, creating an empty line, the parser may need to reclassify the cue as action:

```mermaid
flowchart TD
    EmptyLine["Empty line detected"]
    CheckPrev{"Previous line<br/>is character cue?"}
    CheckSelection{"Is user currently<br/>editing that line?"}
    Reclassify["Reclassify as 'action'"]
    AddChanged["Add to changedIndices"]
    Leave["Leave as character"]
    
    EmptyLine --> CheckPrev
    CheckPrev -->|Yes| CheckSelection
    CheckPrev -->|No| Leave
    CheckSelection -->|No| Reclassify
    CheckSelection -->|Yes| Leave
    Reclassify --> AddChanged
```

This is handled by `correctOrphanedCueAt:`, which walks backward from an empty line to find any potential orphaned cues. It checks the selection range to avoid interfering with active editing.

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:663-689]()

### Multi-Line Omissions and Notes

Omissions (`/* ... */`) and notes (`[[ ... ]]`) can span multiple lines. Each line tracks:
- `omitOut` / `noteOut`: Whether the omission/note continues onto the next line
- `omitIn` / `noteIn`: Whether the line is part of an omission/note begun earlier

When a line's `omitOut` status changes, the next line must be reparsed to update its `omitIn` status. This cascades until the omission/note terminates.

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:889-899](), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:758-780]()

### Dialogue Block Coherence

Dialogue blocks (character cue + parentheticals + dialogue lines) must maintain coherence. When a line becomes empty in the middle of a dialogue block, or when a character cue has no following dialogue, the parser checks whether to reclassify elements. The `ensureDialogueParsingFor:` method can be called externally to force validation of dialogue structure.

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:614-638]()

---

## Macro System Integration

The parser integrates with `BeatMacroParser` to resolve macro expressions like `{{page}}` or `{{scene.number}}`:

```mermaid
graph LR
    Line["Line with macroRanges"]
    SetFlag["macrosNeedUpdate = true"]
    UpdateMacros["updateMacros called"]
    
    MacroParser["BeatMacroParser instance"]
    ResolveMacros["resolveMacrosOn:line"]
    StoredDict["line.resolvedMacros dictionary"]
    
    Render["When rendering:<br/>Replace macro range<br/>with resolved value"]
    
    Line --> SetFlag
    SetFlag --> UpdateMacros
    UpdateMacros --> MacroParser
    MacroParser --> ResolveMacros
    ResolveMacros --> StoredDict
    StoredDict --> Render
```

Macro resolution is deferred until necessary (typically when the last changed line is processed). The resolved values are stored in `line.resolvedMacros` as a dictionary mapping `NSRange` (as `NSValue` key) to replacement strings. These are applied when rendering attributed text or exporting.

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/Extensions/ContinuousFountainParser+Macros.m:14-54]()

---

## Thread Safety Considerations

### Safe Access Methods

For background operations (pagination, export), use thread-safe accessors:

```objc
- (NSArray*)safeLines {
    @synchronized (_lines) {
        return _lines.copy;
    }
}

- (NSArray*)safeOutline {
    @synchronized (_outline) {
        return _outline.copy;
    }
}
```

These methods create snapshots of the mutable arrays, preventing concurrent modification exceptions when the main thread modifies the parser while a background thread reads it.

**Synchronization Strategy**:
- The `lines` array is synchronized with `@synchronized (_lines)`
- Individual `Line` objects synchronize their `string` property access
- Outline operations synchronize on the `outline` array

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:1641-1670](), [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:324-348]()

---

## Performance Optimizations

### Key Optimization Strategies

| Strategy | Mechanism | Benefit |
|----------|-----------|---------|
| Incremental parsing | Only reparse changed lines | Avoids full-document parse on every edit |
| Binary search | `lineAtPosition:` uses binary search | O(log n) vs O(n) line lookup |
| Result caching | `lastLineIndex`, `prevLineAtLocation` | Sequential lookups become O(1) |
| Index set operations | `changedIndices` as `NSIndexSet` | Efficient range-based tracking |
| Character arrays | Convert to `unichar[]` before parsing | Avoids repeated `characterAtIndex:` calls |
| Circular search | `indexOfLine:` starts from last result | O(1) for sequential access |

### Parsing Cost Analysis

```
Full document parse (initial):  O(n)
Single character addition:      O(1) to O(k) where k = cascading reparses
Line break insertion:           O(1) line creation + O(n-p) position updates
Multi-line deletion:            O(m) where m = lines removed
Type detection per line:        O(r) where r = number of rules (typically ~20)
```

The most expensive operation is bulk text insertion with many line breaks, as it requires creating multiple line objects and updating positions for all subsequent lines.

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:258-306](), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:344-490]()

---

## Integration with Document Lifecycle

### Parser in Document Context

```mermaid
graph TB
    subgraph Doc["Document Initialization"]
        Load["Load .fountain file"]
        ExtractSettings["Extract settings block"]
        InitParser["initWithString:delegate:"]
        InitFormat["Initial formatting"]
    end
    
    subgraph Edit["Editing Loop"]
        UserEdit["User edits text"]
        TextChange["NSTextStorage changes"]
        ParseChange["parseChangeInRange:"]
        CorrectParses["correctParsesInLines:"]
        ApplyFormat["applyFormatChanges"]
        Render["Re-render text view"]
    end
    
    subgraph Save["Saving"]
        Serialize["screenplayForSaving"]
        BakeRevisions["Bake revisions into lines"]
        CollectSettings["Collect document settings"]
        AppendJSON["Append settings JSON"]
        WriteFile["Write to disk"]
    end
    
    Load --> ExtractSettings
    ExtractSettings --> InitParser
    InitParser --> InitFormat
    InitFormat --> Edit
    
    UserEdit --> TextChange
    TextChange --> ParseChange
    ParseChange --> CorrectParses
    CorrectParses --> ApplyFormat
    ApplyFormat --> Render
    Render --> Edit
    
    Edit --> Save
    Serialize --> BakeRevisions
    BakeRevisions --> CollectSettings
    CollectSettings --> AppendJSON
    AppendJSON --> WriteFile
```

The parser operates throughout the document lifecycle: initialized on load, continuously updated during editing, and queried when saving. See [Document Lifecycle](#10) for the complete flow.

**Sources**: See [Document Lifecycle](#10) for comprehensive coverage.

---

## Summary

`ContinuousFountainParser` is a sophisticated incremental parsing engine that maintains the structural representation of a Fountain screenplay document. Its key architectural decisions include:

1. **Separation of parsing and formatting**: The parser produces a structural model (`Line` objects with types and ranges); visual formatting is delegated to `BeatEditorFormatting`
2. **Incremental update strategy**: Only changed lines are reparsed, with cascading correction for context-dependent types
3. **Rule-based type detection**: Extensible `ParsingRule` system allows clear specification of Fountain syntax rules
4. **Position tracking**: Careful maintenance of character positions enables reliable text view synchronization
5. **Change tracking via index sets**: Efficient communication of formatting requirements to the editor
6. **Thread-safe access**: Synchronized methods allow safe background operations

This architecture enables responsive editing of large screenplays while maintaining accurate document structure for outline views, export operations, and plugin access.

**Sources**: [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:1-4115](), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:1-180]()

---

# Page: Line and OutlineScene Model

# Line and OutlineScene Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- Frameworks/BeatCore/BeatCore.xcodeproj/project.pbxproj
- Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h
- Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.h
- Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m
- [Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.h](Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.h)
- [Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.m](Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.m)
- Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h
- Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m
- Frameworks/BeatParsing/BeatParsing/Parsing/Experiments/ParsingRule.h
- Frameworks/BeatParsing/BeatParsing/Parsing/Experiments/ParsingRule.m
- Frameworks/BeatParsing/BeatParsing/Parsing/Extensions/ContinuousFountainParser+Macros.h
- Frameworks/BeatParsing/BeatParsing/Parsing/Extensions/ContinuousFountainParser+Macros.m
- Frameworks/BeatParsing/BeatParsing/Parsing/Line.m

</details>



## Purpose and Scope

This page describes the core data structures used by the BeatParsing framework to represent screenplay content. The `Line` class represents individual lines of text with their type, formatting, and metadata. The `OutlineScene` class creates a hierarchical tree structure from scene headings and sections. Together, these models provide the structural representation of a screenplay that drives both the editor and export functionality.

For information about how these models are created and maintained during parsing, see [ContinuousFountainParser](#2.1). For information about how settings and metadata are stored alongside these models, see [Document Settings and Export Configuration](#2.3).

---

## The Line Data Structure

The `Line` class is the fundamental unit of screenplay content in Beat. Each line in the document is represented by a `Line` object that encapsulates the text string, its type classification, position in the document, and various metadata.

### Core Properties

```mermaid
classDiagram
    class Line {
        +NSString* string
        +LineType type
        +NSInteger position
        +NSInteger length
        +NSUUID* uuid
        +NSRange range
        +NSRange textRange
        +id~LineDelegate~ parser
        +Line* representedLine
        
        +NSMutableIndexSet* boldRanges
        +NSMutableIndexSet* italicRanges
        +NSMutableIndexSet* noteRanges
        +NSMutableIndexSet* omittedRanges
        +NSMutableIndexSet* escapeRanges
        
        +NSString* sceneNumber
        +NSString* color
        +NSString* marker
        +NSDictionary* resolvedMacros
        
        +clone() Line*
        +stripFormatting() NSString*
        +isOutlineElement() bool
        +isDialogue() bool
    }
```

| Property | Type | Description |
|----------|------|-------------|
| `string` | `NSString*` | The raw text content of the line |
| `type` | `LineType` | Classification of the line (heading, dialogue, action, etc.) |
| `position` | `NSInteger` | Character offset from document start |
| `length` | `NSInteger` | Character count of the string (excluding line break) |
| `uuid` | `NSUUID*` | Unique identifier for tracking the line across edits |
| `parser` | `id<LineDelegate>` | Weak reference to the parser that owns this line |
| `representedLine` | `Line*` | Reference to original line when this is a clone |

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:30-83]()

### Ranges and Position Management

Every `Line` tracks its position in the document and provides several range-related properties:

```mermaid
graph LR
    Doc["Document Text"] --> Pos["position<br/>(start offset)"]
    Pos --> Range["range<br/>(position + length + 1)"]
    Pos --> TextRange["textRange<br/>(position + length)"]
    
    Range --> Note["Includes line break"]
    TextRange --> Note2["Excludes line break"]
```

- **`position`**: The character index where this line begins in the full document string
- **`range`**: `NSMakeRange(position, length + 1)` — includes the trailing newline character
- **`textRange`**: `NSMakeRange(position, length)` — excludes the trailing newline

The position is managed by the parser during incremental parsing. When text is added or removed, the parser adjusts line positions using `incrementLinePositionsFromIndex:amount:` and `decrementLinePositionsFromIndex:amount:` methods.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:327-361](), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:798-832]()

---

## Line Types and Classification

### LineType Enumeration

The `LineType` enum defines all possible classifications for a line. The parser uses rule-based matching (via `ParsingRule` objects) to determine each line's type.

| Type | Integer Value | Description |
|------|---------------|-------------|
| `empty` | 0 | Empty line or whitespace only |
| `heading` | 1 | Scene heading (INT./EXT. or forced with `.`) |
| `action` | 2 | Action/description paragraph |
| `character` | 3 | Character name (all caps, preceded by empty line) |
| `dialogue` | 4 | Dialogue text (follows character or parenthetical) |
| `parenthetical` | 5 | Parenthetical direction within dialogue |
| `dualDialogueCharacter` | 6 | Character name ending with `^` |
| `dualDialogue` | 7 | Dialogue in dual dialogue block |
| `dualDialogueParenthetical` | 8 | Parenthetical in dual dialogue block |
| `transitionLine` | 9 | Transition (TO:, forced with `>`) |
| `section` | 10 | Section heading (starts with `#`) |
| `synopse` | 11 | Synopsis line (starts with `=`) |
| `shot` | 12 | Shot line (forced with `!!`) |
| `centered` | 13 | Centered text (wrapped in `>` `<`) |
| `lyrics` | 14 | Lyrics (starts with `~`) |
| `pageBreak` | 15 | Forced page break (`===`) |
| `more` | 16 | MORE continuation marker |
| `dualDialogueMore` | 17 | MORE in dual dialogue |
| `titlePageTitle` | 18 | Title page title field |
| `titlePageAuthor` | 19 | Title page author field |
| `titlePageCredit` | 20 | Title page credit field |
| `titlePageSource` | 21 | Title page source field |
| `titlePageContact` | 22 | Title page contact field |
| `titlePageDraftDate` | 23 | Title page draft date field |
| `titlePageUnknown` | 24 | Title page unknown field |

**Type Name Lookup**

The `Line` class provides static methods for converting between type integers and string representations:

- **`+ (NSString*)typeName:(LineType)type`** — Returns lowercase identifier (e.g., "heading", "dialogue")
- **`+ (NSString*)typeAsString:(LineType)type`** — Returns human-readable name (e.g., "Heading", "Dialogue")
- **`+ (LineType)typeFromName:(NSString*)name`** — Converts identifier string back to enum

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:140-315]()

### Type Classification Methods

The `Line` class provides numerous convenience methods for checking line type categories:

```mermaid
graph TD
    Line["Line Instance"] --> Outline["isOutlineElement<br/>(heading or section)"]
    Line --> Dialog["isAnySortOfDialogue<br/>(includes dual)"]
    Line --> Char["isAnyCharacter<br/>(single or dual cue)"]
    Line --> Inv["isInvisible<br/>(omitted, section, synopsis, title page)"]
    Line --> Title["isTitlePage<br/>(any title page element)"]
    
    Dialog --> Sub1["isDialogue<br/>(single only)"]
    Dialog --> Sub2["isDualDialogue<br/>(dual only)"]
    Dialog --> Sub3["isDialogueElement<br/>(excludes cues)"]
```

| Method | Returns `true` for... |
|--------|-----------------------|
| `isOutlineElement` | `heading`, `section` |
| `isAnySortOfDialogue` | All dialogue types (single and dual) |
| `isDialogue` | `character`, `parenthetical`, `dialogue`, `more` |
| `isDialogueElement` | `parenthetical`, `dialogue` (excludes character cues) |
| `isDualDialogue` | `dualDialogueCharacter`, `dualDialogueParenthetical`, `dualDialogue`, `dualDialogueMore` |
| `isAnyCharacter` | `character`, `dualDialogueCharacter` |
| `isAnyParenthetical` | `parenthetical`, `dualDialogueParenthetical` |
| `isInvisible` | Lines that don't print (omitted, sections, synopses, title page elements) |
| `isTitlePage` | All `titlePage*` types |
| `forced` | Lines with forced type (indicated by `numberOfPrecedingFormattingCharacters > 0`) |

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:543-631]()

---

## Formatting and Metadata Ranges

### Inline Formatting Ranges

The `Line` class stores inline formatting using `NSMutableIndexSet` objects. Each index set contains the local character positions (relative to the line's string, not the document) where formatting applies.

```mermaid
graph TB
    LineString["Line.string:<br/>'This is **bold** and *italic* text'"]
    
    LineString --> Bold["boldRanges:<br/>{8-12}"]
    LineString --> Italic["italicRanges:<br/>{18-24}"]
    LineString --> BoldItalic["boldItalicRanges:<br/>{}"]
    LineString --> Under["underlinedRanges:<br/>{}"]
    LineString --> Strike["strikeoutRanges:<br/>{}"]
    
    LineString --> Notes["noteRanges:<br/>{}"]
    LineString --> Omit["omittedRanges:<br/>{}"]
    LineString --> Escape["escapeRanges:<br/>{}"]
```

| Property | Purpose | Fountain Syntax |
|----------|---------|-----------------|
| `boldRanges` | Bold text | `**bold**` |
| `italicRanges` | Italic text | `*italic*` |
| `boldItalicRanges` | Bold and italic | `***bold italic***` |
| `underlinedRanges` | Underlined text | `_underline_` |
| `strikeoutRanges` | Strikethrough text | Not standard Fountain |
| `noteRanges` | Inline notes | `[[note]]` |
| `omittedRanges` | Omitted sections | `/*omitted*/` |
| `escapeRanges` | Escaped formatting characters | `\*not italic\*` |

These ranges are populated by the parser's inline formatting detection code [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:879-948](). The parser iterates through the line's character array looking for formatting delimiter patterns.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:69-77](), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:879-948]()

### Scene Metadata

Heading lines can have additional metadata attached:

```mermaid
classDiagram
    class Line {
        +NSString* sceneNumber
        +NSRange sceneNumberRange
        +NSString* color
        +NSRange markerRange
        +NSString* marker
    }
    
    class HeadingExample {
        string: "INT. OFFICE #42# [[A red scene]]"
        sceneNumber: "42"
        sceneNumberRange: {12, 4}
        color: "red"
        markerRange: {17, 15}
    }
    
    Line <|-- HeadingExample
```

- **`sceneNumber`**: Extracted from `#number#` notation (e.g., `INT. OFFICE #42#` → `"42"`)
- **`sceneNumberRange`**: Local range of the `#42#` string in the line
- **`color`**: Extracted from color notes like `[[red]]`, `[[blue]]`, etc.
- **`marker`**: Color name for visual markers in the editor (same as `color` but typed as string)
- **`markerRange`**: Local range of the marker notation

The parser extracts these during type and formatting parsing via the `parseTypeAndFormattingForLine:atIndex:` method.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:863-877](), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:837-877]()

### Macros and Revisions

Lines can contain macro references and revision markers:

| Property | Type | Purpose |
|----------|------|---------|
| `macroRanges` | `NSMutableIndexSet*` | Local ranges of macro syntax `{{ macro }}` |
| `resolvedMacros` | `NSMutableDictionary*` | Maps macro ranges to resolved values |
| `revisedRanges` | `NSMutableArray*` | Revision markers for change tracking |
| `versions` | `NSMutableArray*` | Alternative versions of the line text |
| `currentVersion` | `NSInteger` | Active version index |

**Macro Resolution Example:**

```
Line.string: "Scene {{ serialPage = 1 }} of {{ pageCount }}"
macroRanges: {6-27, 31-45}
resolvedMacros: {
    {6-27}: "1",
    {31-45}: "120"
}
```

Macros are resolved by the parser's `updateMacros` method, which uses a `BeatMacroParser` to evaluate macro expressions and store the results in `resolvedMacros`.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser+Macros.m:15-52](), [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:386-401]()

### Content vs. Formatting Ranges

The `Line` class provides a method to get "content ranges" — the portions of the string that represent actual printable content, excluding formatting markup:

```mermaid
graph LR
    Full["Full string:<br/>'This **is** a [[note]]'"] --> Content["contentRanges:<br/>{0-5, 7-9, 11-13}"]
    Content --> Result["'This is a'"]
```

The `contentRanges` property returns an `NSIndexSet` with ranges that exclude:
- Note syntax (`[[` `]]`)
- Omission syntax (`/*` `*/`)
- Formatting delimiters (`**`, `*`, `_`)
- Escape characters (`\`)

The `stripFormatting` method uses these ranges to generate clean text without Fountain markup.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:453-511]()

---

## The OutlineScene Hierarchy

### Structure and Purpose

`OutlineScene` represents a hierarchical node in the document's structure. It creates a tree where scene headings and section headings become nodes, with their content (action, dialogue) as children.

```mermaid
graph TD
    Root["Document Root"] --> Sec1["Section: ACT ONE"]
    Root --> Sec2["Section: ACT TWO"]
    
    Sec1 --> Scene1["Heading: INT. OFFICE"]
    Sec1 --> Scene2["Heading: EXT. STREET"]
    
    Sec2 --> Sec2A["Section: Part A"]
    Sec2 --> Scene3["Heading: INT. HOME"]
    
    Sec2A --> Scene4["Heading: INT. CAR"]
    
    Scene1 --> Lines1["Lines: action, dialogue"]
    Scene2 --> Lines2["Lines: action, dialogue"]
    Scene4 --> Lines4["Lines: action"]
    Scene3 --> Lines3["Lines: action, dialogue"]
```

Each `OutlineScene` has:
- A **`line`** reference to the `Line` object (heading or section) it represents
- A **`parent`** reference to its parent scene/section (or `nil` if top-level)
- A **`children`** array of child `OutlineScene` objects
- A **`scenes`** array of just the child scenes (excluding sections)
- A **`type`** property matching the `line.type` (heading or section)

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:83-85]()

### Hierarchy Building

The parser builds the outline incrementally as lines are parsed. The process is managed by category methods in `ContinuousFountainParser+Outline`:

```mermaid
sequenceDiagram
    participant Parser
    participant Line
    participant Outline
    
    Parser->>Line: Parse line as heading/section
    Parser->>Parser: Is line an outline element?
    alt Yes
        Parser->>Outline: Find parent scene
        Parser->>Outline: Create OutlineScene
        Parser->>Outline: Add to parent.children
        Parser->>Parser: Store in parser.outline
    end
    
    Parser->>Parser: Continue parsing
```

The key methods are:
- **`addOutlineElement:(Line*)line`** — Creates a new `OutlineScene` and inserts it into the hierarchy
- **`removeOutlineElementForLine:(Line*)line`** — Removes an outline element when a line's type changes
- **`updateOutline`** — Rebuilds the full outline structure (used after bulk parsing)

The parser maintains an `OutlineChanges` object that tracks which scenes were added, removed, or modified. This allows UI views to update efficiently without full reloads.

**Sources:** High-level architecture diagrams (Diagram 2), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:104]()

### Scene Numbering and Metadata

`OutlineScene` objects inherit metadata from their associated `Line`:

```mermaid
classDiagram
    class OutlineScene {
        +Line* line
        +OutlineScene* parent
        +NSMutableArray* children
        +NSString* sceneNumber
        +NSString* color
        +LineType type
        +NSInteger sceneIndex
        +NSInteger sectionDepth
        
        +timeOfDay() NSString*
        +sceneLength() NSInteger
        +stringForDisplay() NSString*
    }
```

| Property | Source | Description |
|----------|--------|-------------|
| `sceneNumber` | `line.sceneNumber` | Scene number from `#42#` notation |
| `color` | `line.color` | Color from `[[red]]` notation |
| `type` | `line.type` | Either `heading` or `section` |
| `sceneIndex` | Calculated | Index among sibling scenes (used for auto-numbering) |
| `sectionDepth` | Calculated | Nesting level for sections (number of `#` characters) |

The scene also provides computed properties:
- **`timeOfDay()`** — Extracts time from heading (e.g., "INT. OFFICE - DAY" → "DAY")
- **`sceneLength()`** — Number of lines between this scene and the next
- **`stringForDisplay()`** — Clean text without Fountain markup

**Sources:** High-level architecture diagrams (Diagram 2), [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:863-877]()

---

## Line Lifecycle and Cloning

### Creation and Initialization

Lines are created during parsing through several initializer variants:

```mermaid
flowchart TD
    BulkParse["Bulk Parsing<br/>(initial load)"] --> InitFull["initWithString:position:parser:"]
    IncrementalParse["Incremental Parsing<br/>(user edits)"] --> AddLine["addLineWithString:atPosition:lineIndex:"]
    TempClone["Pagination<br/>(temporary)"] --> InitClone["initWithString:type:pageSplit:"]
    
    InitFull --> SetType["Set type = 0<br/>(will be parsed)"]
    InitFull --> CreateUUID["Create new UUID"]
    
    AddLine --> CreateLine["Create Line with<br/>initWithString:position:parser:"]
    AddLine --> InsertArray["Insert into lines array"]
    AddLine --> UpdatePos["Increment positions<br/>of following lines"]
    
    InitClone --> CopyMetadata["Copy formatting<br/>from original"]
    InitClone --> SetUnsafe["unsafeForPageBreak = true"]
```

| Initializer | Use Case | Sets Parser? | Sets UUID? |
|-------------|----------|--------------|------------|
| `initWithString:position:parser:` | Normal parsing | Yes | Yes |
| `initWithString:type:position:parser:` | Explicit type | Yes | Yes |
| `initWithString:type:` | Non-continuous parsing | No | Yes |
| `initWithString:type:pageSplit:` | Pagination clones | No | Yes |

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:58-119](), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:598-608]()

### Cloning and the representedLine Pattern

When a `Line` is cloned (e.g., for pagination or temporary operations), the clone maintains a reference to the original via `representedLine`:

```mermaid
graph LR
    Original["Original Line<br/>position: 100<br/>uuid: ABC-123"] --> Clone["Cloned Line<br/>representedLine: → Original<br/>uuid: ABC-123"]
    
    Clone --> Shared["Shared:<br/>• uuid<br/>• formatting ranges<br/>• metadata"]
    Clone --> Independent["Independent:<br/>• string (can diverge)<br/>• position (not meaningful)"]
```

The `clone` method creates a new `Line` with:
- Same `uuid` (tracks identity across clones)
- Same `type`, `sceneNumber`, `color`, and other metadata
- Copied (not shared) formatting ranges
- Reference to original via `representedLine`

This pattern allows pagination to split lines without modifying the original document structure, while maintaining identity for features like line lookup by UUID.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:368-409]()

### UUID-Based Lookup

The parser maintains a `uuidTable` (an `NSMapTable`) that maps `NSUUID` objects to `Line` objects:

```mermaid
graph LR
    Parser["ContinuousFountainParser"] --> UUIDTable["uuidTable<br/>(NSMapTable)"]
    UUIDTable --> UUID1["UUID-001 → Line A"]
    UUIDTable --> UUID2["UUID-002 → Line B"]
    UUIDTable --> UUID3["UUID-003 → Line C"]
    
    Lookup["lineWithUUID:(NSUUID*)uuid"] --> UUIDTable
```

This enables:
- Fast lookup of lines by identifier (used by plugins, outline sync)
- Tracking lines across document edits (UUIDs don't change)
- Matching cloned lines back to originals

When a line is removed, the parser calls `[self.uuidTable removeObjectForKey:line.uuidString]` to clean up the mapping.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:575-596](), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:111]()

---

## Thread Safety and Synchronization

### Synchronized Access Patterns

The `Line` class uses `@synchronized` blocks to protect access to mutable properties from multiple threads:

```mermaid
graph TB
    Thread1["Main Thread<br/>(Editor)"] --> GetLength["line.length"]
    Thread2["Background Thread<br/>(Export)"] --> GetRange["line.range"]
    
    GetLength --> Sync1["@synchronized(self.string)"]
    GetRange --> Sync2["@synchronized(self)"]
    
    Sync1 --> Safe1["Safe: returns string.length"]
    Sync2 --> Safe2["Safe: returns position + length"]
```

Key synchronized properties:
- **`length`** — synchronized on `self.string` [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:328-332]()
- **`range`** — synchronized on `self` [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:335-340]()
- **`textRange`** — synchronized on `self` [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:343-348]()
- **`position`** — synchronized on `self` [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:351-360]()

### The safeLines Pattern

The parser provides `safeLines` and `safeOutline` methods that return immutable copies of the line and outline arrays:

```mermaid
sequenceDiagram
    participant BG as Background Thread
    participant Parser
    participant Array
    
    BG->>Parser: safeLines()
    Parser->>Parser: @synchronized(_lines)
    Parser->>Array: _lines.copy
    Array-->>Parser: Immutable array
    Parser-->>BG: NSArray* (safe to enumerate)
    
    Note over BG: Can safely iterate without<br/>worrying about concurrent<br/>modifications by parser
```

This pattern is critical for:
- Export operations (which may run in background threads)
- Plugin API calls (which may access document structure asynchronously)
- Pagination (which needs a stable snapshot of lines)

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:134-137]()

---

## Integration with Parser

### Line Creation During Parsing

The parser creates and maintains lines through distinct workflows:

**Bulk Parsing (Initial Load):**

```mermaid
flowchart LR
    Text["Raw Document Text"] --> Split["componentsSeparatedByString:<br/>@'\\n'"]
    Split --> Loop["For each raw line string"]
    Loop --> Create["Line.alloc<br/>initWithString:position:parser:"]
    Create --> Parse["parseTypeAndFormattingForLine:<br/>atIndex:"]
    Parse --> Add["Add to parser.lines"]
    Add --> Next["position += length + 1"]
```

**Incremental Parsing (User Edits):**

```mermaid
flowchart TD
    Edit["User types/deletes"] --> Notify["parseChangeInRange:<br/>withString:"]
    Notify --> Decision{Change Type?}
    
    Decision -->|"Addition"| AddFlow["parseAddition:<br/>atPosition:"]
    Decision -->|"Removal"| RemFlow["parseRemovalAt:"]
    Decision -->|"Replacement"| Both["Both removal<br/>+ addition"]
    
    AddFlow --> CreateNew["May create new lines"]
    RemFlow --> RemoveOld["May remove lines"]
    Both --> RemoveOld
    Both --> CreateNew
    
    CreateNew --> AdjustPos["adjustLinePositionsFrom:"]
    RemoveOld --> AdjustPos
    
    AdjustPos --> Reparse["correctParsesInLines:<br/>changedIndices"]
    Reparse --> UpdateUI["Notify delegate to<br/>reformat changed lines"]
```

The key distinction: bulk parsing creates all lines at once, while incremental parsing modifies the existing `lines` array surgically, adjusting positions and re-parsing only affected lines.

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:258-306](), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:332-360]()

### Changed Indices Tracking

The parser maintains a `changedIndices` (`NSMutableIndexSet`) to track which line indices need reformatting after parsing changes:

```mermaid
graph TB
    Parse["Parsing Operation"] --> Changed["changedIndices"]
    
    Changed --> Add["Add index for<br/>modified line"]
    Changed --> AddNext["Add index + 1<br/>(type changes affect next line)"]
    Changed --> AddPrev["Add index - 1<br/>(omit/note bleed-in)"]
    
    Changed --> Delegate["delegate.reformatLinesAtIndices:<br/>changedIndices"]
    
    Delegate --> Format["BeatEditorFormatting<br/>applies attributes"]
```

After any parsing operation, the `correctParsesInLines:` method processes the changed indices, potentially adding more indices if changes cascade (e.g., a line becoming empty may change the next line's type from action to character cue).

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:654-790](), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:82]()

### Outline Update Mechanism

When a line becomes an outline element (heading or section) or stops being one, the parser updates the `outline` array:

```mermaid
stateDiagram-v2
    [*] --> Action: Line created as action
    
    Action --> Heading: User types "INT. "
    Heading --> Action: User deletes "INT."
    
    Action --> Section: User types "# "
    Section --> Action: User deletes "#"
    
    Heading --> [*]: Line removed
    Section --> [*]: Line removed
    
    Heading --> UpdateOutline: addOutlineElement()
    Section --> UpdateOutline: addOutlineElement()
    
    Action --> RemoveOutline: removeOutlineElementForLine()
    
    UpdateOutline --> Notify: outlineChanges<br/>tracked
    RemoveOutline --> Notify
```

The parser tracks outline changes in an `OutlineChanges` object, which categorizes:
- **Added** scenes/sections
- **Removed** scenes/sections  
- **Modified** scenes/sections (e.g., text changed, color added)

This change tracking allows outline views to update efficiently: instead of rebuilding the entire tree UI, views can animate insertions/deletions of specific nodes.

**Sources:** High-level architecture diagrams (Diagram 2), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:104]()

---

## Summary

The `Line` and `OutlineScene` models form the structural backbone of Beat's screenplay representation:

- **`Line`** objects encapsulate individual lines with type classification, formatting ranges, and metadata
- **`OutlineScene`** objects build a hierarchical tree from heading and section lines
- Both models use **UUIDs** for identity tracking across edits and clones
- The **parser** creates and maintains these models incrementally, tracking changes for efficient UI updates
- **Thread safety** is achieved through synchronized access and immutable snapshots

These models are consumed by:
- **BeatEditorFormatting** ([#3.3](#3.3)) for applying visual styles in the editor
- **BeatLayoutManager** ([#3.2](#3.2)) for custom rendering (scene numbers, markers, page breaks)
- **BeatPagination** ([#4.1](#4.1)) for breaking content into pages
- **Plugins** ([#5](#5)) for analyzing and manipulating document structure

**Sources:** [Frameworks/BeatParsing/BeatParsing/Parsing/Line.m:1-1300](), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m:1-3800](), [Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h:1-180]()

---

# Page: Document Settings and Export Configuration

# Document Settings and Export Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Beat/User Interface Views/Quick Settings/Base.lproj/BeatQuickSettings.xib](Beat/User Interface Views/Quick Settings/Base.lproj/BeatQuickSettings.xib)
- [Beat/User Interface Views/Quick Settings/BeatQuickSettings.swift](Beat/User Interface Views/Quick Settings/BeatQuickSettings.swift)
- Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.h
- Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m
- Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.h
- Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.m

</details>



This document describes the settings management system in Beat's BeatParsing framework. It covers two primary classes: `BeatDocumentSettings` for persistent document-specific configuration that is embedded directly in Fountain files, and `BeatExportSettings` for transient export operation configuration.

For information about how settings are accessed and modified through the editor interface, see [Document Base Controller](#3.1). For details on how export settings are used during pagination and rendering, see [Pagination Engine](#4.1).

---

## Overview

Beat implements a dual settings system:

- **`BeatDocumentSettings`**: Persistent document state stored as JSON within the Fountain file itself, preserving editor preferences, revisions, tags, window layout, and active plugins across sessions.
- **`BeatExportSettings`**: Transient configuration for individual export operations (print, preview, PDF generation) specifying formatting options and content filtering.

Both classes are part of the BeatParsing framework and provide type-safe accessors for their respective configuration domains.

**Sources:** [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.h:1-101](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.h:1-125]()

---

## BeatDocumentSettings Class Structure

```mermaid
classDiagram
    class BeatDocumentSettings {
        -NSMutableDictionary* settings
        -id~BeatDocumentSettingDelegate~ delegate
        +initWithDelegate()
        +setBool(key, value)
        +setInt(key, value)
        +setFloat(key, value)
        +setString(key, value)
        +getBool(key) bool
        +getInt(key) NSInteger
        +getFloat(key) CGFloat
        +getString(key) NSString*
        +get(key) id
        +remove(key)
        +getSettingsString() NSString*
        +readSettingsAndReturnRange(string) NSRange
        +defaultValues() NSDictionary*
    }
    
    class BeatDocumentSettingDelegate {
        <<protocol>>
        +addToChangeCount()
    }
    
    class BeatDocumentBaseController {
        +documentSettings BeatDocumentSettings*
        +addToChangeCount()
    }
    
    BeatDocumentSettings --> BeatDocumentSettingDelegate
    BeatDocumentBaseController ..|> BeatDocumentSettingDelegate
    BeatDocumentBaseController --> BeatDocumentSettings
```

**Diagram: BeatDocumentSettings class and delegate relationship**

The `BeatDocumentSettings` class stores all persistent document configuration in an `NSMutableDictionary` accessible through typed getter/setter methods. Changes trigger `addToChangeCount` on the delegate to mark the document as modified.

**Sources:** [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.h:13-26](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:75-88]()

---

## Settings Storage Format

Settings are embedded in Fountain files as JSON enclosed by special comment markers. This approach maintains compatibility with other Fountain editors while preserving Beat-specific state.

```mermaid
graph LR
    subgraph "Fountain File"
        Content["Screenplay Content<br/>(Standard Fountain)"]
        Marker1["/* If you're seeing this,<br/>you can remove the<br/>following stuff - BEAT:"]
        JSON["{JSON Settings Data}"]
        Marker2["END_BEAT */"]
    end
    
    Content --> Marker1
    Marker1 --> JSON
    JSON --> Marker2
    
    BeatDocumentSettings -->|"getSettingsString()"| Marker1
    Marker1 -->|"readSettingsAndReturnRange()"| BeatDocumentSettings
```

**Diagram: Settings embedding in Fountain files**

The markers `JSON_MARKER` and `JSON_MARKER_END` are defined as constants at [BeatDocumentSettings.m:18-19](). These markers ensure Beat settings appear as standard Fountain comments to other applications.

**Sources:** [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:18-19](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:217-237]()

---

## Setting Key Constants

Beat defines string constants for all setting keys to ensure type safety and prevent typos:

| Constant | Key String | Type | Purpose |
|----------|-----------|------|---------|
| `DocSettingRevisions` | `"Revision"` | Dictionary | Revision marker data |
| `DocSettingRevisionLevel` | `"Revision Level"` | Integer | Current revision generation (0-7) |
| `DocSettingRevisionMode` | `"Revision Mode"` | Boolean | Revision tracking enabled |
| `DocSettingHiddenRevisions` | `"Hidden Revisions"` | IndexSet | Hidden revision generations |
| `DocSettingTags` | `"Tags"` | Array | Document tags |
| `DocSettingTagDefinitions` | `"TagDefinitions"` | Dictionary | Tag type definitions |
| `DocSettingCaretPosition` | `"Caret Position"` | Integer | Last cursor position |
| `DocSettingSidebarVisible` | `"Sidebar Visible"` | Boolean | Sidebar visibility state |
| `DocSettingSidebarWidth` | `"Sidebar Width"` | Float | Sidebar width in points |
| `DocSettingWindowWidth` | `"Window Width"` | Integer | Window width |
| `DocSettingWindowHeight` | `"Window Height"` | Integer | Window height |
| `DocSettingActivePlugins` | `"Active Plugins"` | Array | List of running plugin identifiers |
| `DocSettingPageSize` | `"Page Size"` | Integer | Paper size enum (A4/US Letter) |
| `DocSettingPrintSceneNumbers` | `"Print Scene Numbers"` | Boolean | Include scene numbers in export |
| `DocSettingPrintSynopsis` | `"Print Synopsis"` | Boolean | Include synopses in export |
| `DocSettingPrintSections` | `"Print Sections"` | Boolean | Include sections in export |
| `DocSettingPrintNotes` | `"Print Notes"` | Boolean | Include notes in export |
| `DocSettingStylesheet` | `"Stylesheet"` | String | Active stylesheet name |
| `DocSettingCharacterData` | `"CharacterData"` | Dictionary | Character metadata (gender, etc.) |
| `DocSettingHeader` | `"headerString"` | String | Page header text |
| `DocSettingHeaderAlignment` | `"headerAlignment"` | Integer | Header alignment (0=left, 1=center, 2=right) |
| `DocSettingFirstPageNumber` | `"firstPageNumber"` | Integer | Starting page number |
| `DocSettingHidePageNumbers` | `"Hide Page Numbers"` | Boolean | Hide page numbers in editor |

**Sources:** [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.h:27-69](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:26-73]()

---

## Default Values

Default values are provided for settings that should have sensible initial states:

```mermaid
graph TB
    DefaultValues["+ defaultValues<br/>Static Dictionary"]
    
    DefaultValues --> Screenplay["Stylesheet: 'Screenplay'"]
    DefaultValues --> LineHeight["novelLineHeightMultiplier: 2.0"]
    DefaultValues --> HeaderAlign["headerAlignment: 1 (center)"]
    DefaultValues --> SceneNumbers["printSceneNumbers: true"]
    DefaultValues --> FirstPage["firstPageNumber: 1"]
    DefaultValues --> PageMode["pageNumberingMode: 0"]
    DefaultValues --> PrintNotes["printNotes: false"]
    DefaultValues --> PrintSections["printSections: false"]
    DefaultValues --> PrintSynopsis["printSynopsis: false"]
```

**Diagram: Default setting values**

The `defaultValues` class method returns a dictionary of fallback values used when a setting has not been explicitly set. This is implemented at [BeatDocumentSettings.m:108-129]().

**Sources:** [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:108-129](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:174-182]()

---

## BeatExportSettings Class Structure

```mermaid
classDiagram
    class BeatExportSettings {
        -BeatExportOperation operation
        -id~BeatExportSettingDelegate~ delegate
        -NSString* header
        -NSInteger headerAlignment
        -bool printNotes
        -bool printSceneNumbers
        -bool hidePageNumbers
        -NSIndexSet* revisions
        -BeatPaperSize paperSize
        -NSString* fileName
        -BeatDocumentSettings* documentSettings
        -id styles
        -NSInteger firstPageNumber
        -BeatExportRevisionHighlightMode revisionHighlightMode
        +operation:document:header:printSceneNumbers:()
        +operation:delegate:()
        +paperSize() BeatPaperSize
    }
    
    class BeatExportOperation {
        <<enumeration>>
        ForPrint
        ForPreview
        ForQuickLook
    }
    
    class BeatExportRevisionHighlightMode {
        <<enumeration>>
        BeatExportRevisionHighlightNone
        BeatExportRevisionHighlightColor
        BeatExportRevisionHighlightBackground
    }
    
    class BeatExportSettingDelegate {
        <<protocol>>
        +printSceneNumbers bool
        +hidePageNumbers bool
        +showSceneNumberLabels bool
        +styles id
        +documentSettings BeatDocumentSettings*
        +document() id
        +shownRevisions() NSIndexSet*
        +fileNameString() NSString*
        +pageSize() BeatPaperSize
    }
    
    BeatExportSettings --> BeatExportOperation
    BeatExportSettings --> BeatExportRevisionHighlightMode
    BeatExportSettings --> BeatExportSettingDelegate
    BeatExportSettings --> BeatDocumentSettings
```

**Diagram: BeatExportSettings class structure**

`BeatExportSettings` is instantiated for each export operation and gathers configuration from multiple sources: the delegate (typically a document controller), the document's persistent settings, and operation-specific parameters.

**Sources:** [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.h:21-122](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.m:39-100]()

---

## Export Operations and Modes

The `BeatExportOperation` enum defines three contexts for rendering:

```mermaid
graph LR
    BeatExportOperation["BeatExportOperation Enum"]
    
    BeatExportOperation --> ForPrint["ForPrint = 0<br/>Final output for printing"]
    BeatExportOperation --> ForPreview["ForPreview = 1<br/>Live preview in editor"]
    BeatExportOperation --> ForQuickLook["ForQuickLook = 2<br/>macOS Quick Look plugin"]
```

**Diagram: Export operation types**

Each operation type may apply different optimization strategies or formatting rules. For example, `ForPreview` might enable caching optimizations documented in [Pagination Engine](#4.1).

The `BeatExportRevisionHighlightMode` enum controls how revisions appear in printed output:

- `BeatExportRevisionHighlightNone` (0): No revision highlighting
- `BeatExportRevisionHighlightColor` (1): Color-coded revision marks
- `BeatExportRevisionHighlightBackground` (2): Background color highlighting

**Sources:** [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.h:21-31](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.m:96]()

---

## Invisible Element Mask

The `BeatExportSettingIncludedElementMask` bitmask efficiently controls which normally-invisible elements to include in exports:

```mermaid
graph TB
    Mask["BeatExportSettingIncludedElementMask"]
    
    Mask --> Notes["BeatExportSettingIncludeNotes<br/>1 << 0 = 0x01"]
    Mask --> Synopsis["BeatExportSettingIncludeSynopsis<br/>1 << 1 = 0x02"]
    Mask --> Sections["BeatExportSettingIncludeSections<br/>1 << 2 = 0x04"]
    
    ApplyMethod["applyInvisibleElementSettings()"]
    
    Notes --> ApplyMethod
    Synopsis --> ApplyMethod
    Sections --> ApplyMethod
    
    ApplyMethod --> AdditionalTypes["additionalTypes: NSMutableIndexSet"]
```

**Diagram: Invisible element inclusion bitmask**

The `applyInvisibleElementSettings` method at [BeatExportSettings.m:126-144]() translates this bitmask into line type additions, checking both the bitmask and legacy boolean settings from `BeatDocumentSettings`.

**Sources:** [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.h:34-38](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.m:126-144]()

---

## Settings Lifecycle

```mermaid
sequenceDiagram
    participant File as "Fountain File"
    participant Parser as "ContinuousFountainParser"
    participant DocSettings as "BeatDocumentSettings"
    participant Controller as "BeatDocumentBaseController"
    participant UI as "Editor UI"
    
    Note over File,DocSettings: Loading Phase
    File->>Parser: Load file content
    Parser->>DocSettings: readSettingsAndReturnRange(string)
    DocSettings->>DocSettings: Extract JSON between markers
    DocSettings->>DocSettings: NSJSONSerialization parse
    DocSettings-->>Parser: Return settings range
    Parser->>Parser: Remove settings block from content
    DocSettings-->>Controller: Populated settings object
    
    Note over Controller,UI: Editing Phase
    UI->>Controller: User modifies setting
    Controller->>DocSettings: setBool(key, value)
    DocSettings->>DocSettings: Update internal dictionary
    DocSettings->>Controller: addToChangeCount()
    Controller->>Controller: Mark document modified
    
    Note over Controller,File: Saving Phase
    Controller->>DocSettings: getSettingsString()
    DocSettings->>DocSettings: NSJSONSerialization serialize
    DocSettings->>DocSettings: Wrap with JSON_MARKER
    DocSettings-->>Controller: Settings string
    Controller->>File: Append to content
    File->>File: Write to disk
```

**Diagram: Settings lifecycle from load to save**

The settings block is extracted during parsing at [BeatDocumentSettings.m:239-258](), modified during editing via typed setters at [BeatDocumentSettings.m:155-159](), and serialized for saving at [BeatDocumentSettings.m:217-237]().

**Sources:** [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:239-258](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:155-159](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:217-237]()

---

## Setting Categories

Settings are organized into functional categories:

### Document State Settings

These preserve editor state across sessions:

- `DocSettingCaretPosition`: Last cursor position in the document
- `DocSettingChangedIndices`: Line indices that were modified (used by version control)
- `DocSettingSidebarVisible`: Whether the sidebar is shown
- `DocSettingSidebarWidth`: Sidebar width in points
- `DocSettingWindowWidth` / `DocSettingWindowHeight`: Window dimensions
- `DocSettingActivePlugins`: Array of plugin identifiers that were running when document was closed
- `DocSettingTextLengthAtSave`: Document length at last save (for validation)

### Revision Settings

These track revision tracking state:

- `DocSettingRevisions`: Dictionary mapping line UUIDs to revision generation data
- `DocSettingRevisionLevel`: Current revision generation (0-7)
- `DocSettingRevisionMode`: Whether revision tracking is active
- `DocSettingHiddenRevisions`: IndexSet of hidden revision generations
- `DocSettingRevisionColor`: Current revision color (legacy)

### Content Metadata Settings

- `DocSettingTags`: Array of tag objects (storylines, colors, etc.)
- `DocSettingTagDefinitions`: Dictionary defining tag types
- `DocSettingCharacterData`: Dictionary mapping character names to metadata (gender, etc.)
- `DocSettingHeadingUUIDs`: Dictionary mapping scene headings to persistent UUIDs
- `DocSettingReviews`: Array of review/comment ranges

### Print and Export Settings

- `DocSettingPrintSceneNumbers`: Include scene numbers in printed output
- `DocSettingPrintSynopsis`: Include synopsis lines in printed output
- `DocSettingPrintSections`: Include section headings in printed output
- `DocSettingPrintNotes`: Include note elements in printed output
- `DocSettingPrintedRevisionHighlighting`: Revision highlight mode for print
- `DocSettingColorCodePages`: Color-code pages by revision generation

### Layout Settings

- `DocSettingPageSize`: Paper size enum (A4 = 0, US Letter = 1)
- `DocSettingHeader`: Text to display in page header
- `DocSettingHeaderAlignment`: Header alignment (0=left, 1=center, 2=right)
- `DocSettingFirstPageNumber`: Starting page number
- `DocSettingPageNumberingMode`: Page numbering mode
- `DocSettingHidePageNumbers`: Hide page numbers in editor view
- `DocSettingStylesheet`: Active stylesheet name ("Screenplay", "Novel", etc.)
- `DocSettingNovelLineHeightMultiplier`: Line spacing multiplier for novel format
- `DocSettingContentAlignment`: Content alignment for novel format

### Miscellaneous Settings

- `DocSettingSceneNumberStart`: Scene numbering starting index
- `DocSettingLocked`: Whether document is locked for editing

**Sources:** [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:26-73]()

---

## Quick Settings Integration

The macOS application provides a Quick Settings panel that offers convenient access to frequently-modified settings:

```mermaid
graph TB
    QuickSettings["BeatDesktopQuickSettings<br/>ViewController"]
    Delegate["BeatQuickSettingsDelegate<br/>(Document Controller)"]
    DocSettings["BeatDocumentSettings"]
    
    subgraph "UI Controls"
        SceneNumSwitch["ITSwitch: Scene Numbers"]
        PageNumSwitch["ITSwitch: Page Numbers"]
        RevisionSwitch["ITSwitch: Revision Mode"]
        ReviewSwitch["ITSwitch: Review Mode"]
        DarkModeSwitch["ITSwitch: Dark Mode"]
        RevisionPopup["NSPopUpButton: Revision Color"]
        PaperSizePopup["NSPopUpButton: Paper Size"]
    end
    
    QuickSettings --> Delegate
    Delegate --> DocSettings
    
    SceneNumSwitch --> QuickSettings
    PageNumSwitch --> QuickSettings
    RevisionSwitch --> QuickSettings
    ReviewSwitch --> QuickSettings
    DarkModeSwitch --> QuickSettings
    RevisionPopup --> QuickSettings
    PaperSizePopup --> QuickSettings
    
    QuickSettings -->|"toggleValue()"| Delegate
    QuickSettings -->|"selectRevisionColor()"| Delegate
    QuickSettings -->|"selectPaperSize()"| Delegate
```

**Diagram: Quick Settings UI integration**

The Quick Settings panel at [Beat/User Interface Views/Quick Settings/BeatQuickSettings.swift:21-225]() binds UI controls to document settings through the `BeatQuickSettingsDelegate` protocol. Changes immediately update the underlying `BeatDocumentSettings` instance and trigger document change tracking.

Additional stylesheet-specific settings can be dynamically added via the `addAdditionalSettings()` method at [BeatQuickSettings.swift:89-139](), which currently supports:
- `novelLineHeightMultiplier`: Segmented control for 2.0x or 1.5x line spacing
- `novelContentAlignment`: Segmented control for left-aligned or justified text

**Sources:** [Beat/User Interface Views/Quick Settings/BeatQuickSettings.swift:21-225](), [Beat/User Interface Views/Quick Settings/BeatQuickSettings.swift:89-139]()

---

## Initialization Patterns

### BeatDocumentSettings Initialization

```mermaid
graph LR
    Init["initWithDelegate:<br/>BeatDocumentSettingDelegate"]
    
    Init --> CreateDict["Create empty<br/>NSMutableDictionary"]
    CreateDict --> StoreDelegate["Store weak delegate<br/>reference"]
    StoreDelegate --> Return["Return initialized<br/>instance"]
```

**Diagram: BeatDocumentSettings initialization**

Initialized at [BeatDocumentSettings.m:80-88]() with a delegate that receives change notifications via `addToChangeCount`.

### BeatExportSettings Initialization

`BeatExportSettings` offers multiple factory methods:

1. **Document-based initialization** ([BeatExportSettings.m:22-37]()):
   ```
   + operation:document:header:printSceneNumbers:
   + operation:document:header:printSceneNumbers:revisions:
   + operation:document:header:printSceneNumbers:revisions:scene:
   ```

2. **Delegate-based initialization** ([BeatExportSettings.m:63-100]()):
   ```
   + operation:delegate:
   ```
   This is the preferred modern approach, gathering all settings from the delegate's properties and `documentSettings` object.

The delegate-based initialization automatically:
- Extracts header text and alignment from document settings
- Copies print flags (`printSceneNumbers`, `hidePageNumbers`)
- Retrieves visible revision set
- Reads paper size preference
- Applies invisible element settings via `applyInvisibleElementSettings`

**Sources:** [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:80-88](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.m:22-37](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.m:63-100]()

---

## Essential Values for Version Control

The `essentialValues` class method defines which settings are critical for version control systems to preserve:

```mermaid
graph LR
    EssentialValues["+ essentialValues"]
    
    EssentialValues --> Stylesheet["DocSettingStylesheet"]
    EssentialValues --> Reviews["DocSettingReviews"]
    EssentialValues --> Revisions["DocSettingRevisions"]
    EssentialValues --> RevisionLevel["DocSettingRevisionLevel"]
```

**Diagram: Essential settings for version control**

This subset at [BeatDocumentSettings.m:94-97]() ensures that critical document structure and review information is retained even in minimal version control scenarios where full settings cannot be preserved.

**Sources:** [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:94-97]()

---

## Paper Size Handling

Paper size is stored as a `BeatPaperSize` enum (A4 = 0, US Letter = 1) but `BeatExportSettings` includes validation logic to ensure consistency:

```mermaid
graph TB
    GetPaperSize["paperSize Property Getter"]
    
    GetPaperSize --> CheckCached{"_paperSize ==<br/>NSNotFound?"}
    
    CheckCached -->|Yes| Platform{"Platform?"}
    CheckCached -->|No| ReturnCached["Return _paperSize"]
    
    Platform -->|iOS| CheckDelegate{"Has delegate?"}
    Platform -->|macOS| CheckPrintInfo["Check NSDocument<br/>printInfo.paperSize"]
    
    CheckDelegate -->|Yes| DelegateSize["Return delegate.pageSize"]
    CheckDelegate -->|No| DefaultA4["Return BeatA4"]
    
    CheckPrintInfo --> Compare{"Width > 596pts?"}
    Compare -->|Yes| USLetter["Return BeatUSLetter"]
    Compare -->|No| A4["Return BeatA4"]
```

**Diagram: Paper size resolution logic**

The `paperSize` getter at [BeatExportSettings.m:146-163]() performs platform-specific validation, ensuring the export settings match the actual print setup on macOS or the delegate's preference on iOS.

**Sources:** [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.m:146-163]()

---

## Settings String Format

The settings string format consists of:

```
/* If you're seeing this, you can remove the following stuff - BEAT: {JSON_CONTENT} END_BEAT */
```

Where `{JSON_CONTENT}` is a compact JSON object without formatting:

```json
{"Revision":{"uuid1":{"generation":0,"color":"blue"}}, "Revision Level":0, "Caret Position":1234, ...}
```

The `getSettingsStringWithAdditionalSettings:excluding:` method at [BeatDocumentSettings.m:227-237]() allows flexible settings string generation:
- Add extra key-value pairs not in the main dictionary
- Exclude specific keys from serialization
- Useful for exporting only relevant settings or adding computed values

**Sources:** [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:203-237]()

---

## Type-Safe Accessors

All settings access goes through typed methods to prevent type errors:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `getBool:` | `bool` | Returns boolean value or default |
| `getInt:` | `NSInteger` | Returns integer value or default |
| `getFloat:` | `CGFloat` | Returns float value or default |
| `getString:` | `NSString*` | Returns string value or empty string |
| `get:` | `id` | Returns raw object or default |
| `setBool:as:` | `void` | Sets boolean value |
| `setInt:as:` | `void` | Sets integer value |
| `setFloat:as:` | `void` | Sets float value |
| `setString:as:` | `void` | Sets string value |
| `set:as:` | `void` | Sets raw object |
| `toggleBool:` | `void` | Toggles boolean value |
| `remove:` | `void` | Removes key from settings |
| `has:` | `bool` | Checks if key exists |

All setters trigger `addToChangeCount` on the delegate at [BeatDocumentSettings.m:155-159]().

**Sources:** [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.h:71-86](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:144-188]()

---

## Block Separators

The `blockSeparators` class method returns the marker strings used to identify the settings block:

```objc
+ (NSArray<NSString*>*)blockSeparators
{
    return @[JSON_MARKER, JSON_MARKER_END];
}
```

This is used by external tools (like version control or import/export systems) to locate and extract the settings block without parsing it. Implementation at [BeatDocumentSettings.m:100-103]().

**Sources:** [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:100-103]()

---

# Page: BeatCore Framework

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

# Page: Document Base Controller

# Document Base Controller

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
- Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.h
- Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m
- Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.h
- Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.m

</details>



## Purpose and Scope

`BeatDocumentBaseController` is the cross-platform foundation for document management in Beat. It provides a unified base class that handles document loading, parsing, formatting, settings management, and coordination of editing operations for both macOS and iOS platforms. This class encapsulates all document-level logic that is independent of UI framework specifics (NSDocument vs UIViewController).

For platform-specific implementations, see [6.1](#6.1) for macOS `Document` class and [7.2](#7.2) for iOS `BeatDocumentViewController`. For text editing and formatting specifics, see [3.3](#3.3) and [3.4](#3.4).

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:1-356](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:1-70]()

---

## Class Hierarchy and Platform Abstraction

### Inheritance Structure

```mermaid
graph TB
    subgraph "macOS Platform"
        NSDocument["NSDocument<br/>(macOS Framework)"]
        BeatDocumentBaseController_macOS["BeatDocumentBaseController<br/>#if TARGET_OS_OSX"]
        Document["Document<br/>(Beat/Document Controller/)"]
    end
    
    subgraph "iOS Platform"
        UIViewController["UIViewController<br/>(iOS Framework)"]
        BeatDocumentBaseController_iOS["BeatDocumentBaseController<br/>#else"]
        BeatDocumentViewController["BeatDocumentViewController<br/>(Beat iOS/)"]
    end
    
    subgraph "Protocols"
        DocumentExports["DocumentExports<br/>(JSExport)"]
        BeatEditorDelegate["BeatEditorDelegate<br/>(Protocol)"]
        BeatExportSettingDelegate["BeatExportSettingDelegate"]
        BeatDocumentSettingDelegate["BeatDocumentSettingDelegate"]
    end
    
    NSDocument --> BeatDocumentBaseController_macOS
    UIViewController --> BeatDocumentBaseController_iOS
    
    BeatDocumentBaseController_macOS --> Document
    BeatDocumentBaseController_iOS --> BeatDocumentViewController
    
    BeatDocumentBaseController_macOS -.implements.-> DocumentExports
    BeatDocumentBaseController_macOS -.implements.-> BeatExportSettingDelegate
    BeatDocumentBaseController_macOS -.implements.-> BeatDocumentSettingDelegate
    
    Document -.implements.-> BeatEditorDelegate
    BeatDocumentViewController -.implements.-> BeatEditorDelegate
    
    style BeatDocumentBaseController_macOS fill:#d4edda
    style BeatDocumentBaseController_iOS fill:#d4edda
```

**Title:** Platform-Specific Class Hierarchy via Conditional Compilation

The class uses preprocessor directives to inherit from different base classes depending on the target platform:

- **macOS:** `BeatDocumentBaseController : NSDocument`
- **iOS:** `BeatDocumentBaseController : UIViewController`

This allows a single implementation to serve both platforms while integrating with native document architecture patterns.

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:83-89](), [Beat/Document Controller/Document.h:66-67]()

---

## Document Lifecycle

### Loading and Initialization Flow

```mermaid
sequenceDiagram
    participant App
    participant BaseController as "BeatDocumentBaseController"
    participant Settings as "BeatDocumentSettings"
    participant Parser as "ContinuousFountainParser"
    participant Formatting as "BeatEditorFormatting"
    
    App->>BaseController: Load document data
    BaseController->>BaseController: readBeatDocumentString(text)
    BaseController->>Settings: initWithDelegate(self)
    BaseController->>Settings: readSettingsAndReturnRange(text)
    Settings-->>BaseController: Settings range + parsed settings
    BaseController->>BaseController: Extract content (remove settings block)
    BaseController->>BaseController: Store in contentBuffer
    
    Note over BaseController: Document loading flag = true
    
    BaseController->>Parser: initWithString(content, delegate:self)
    Parser-->>BaseController: Parsed Line objects
    
    BaseController->>Formatting: Initialize formatting
    BaseController->>Formatting: formatAllLines()
    
    Note over BaseController: Document loading flag = false
    
    BaseController->>App: Loading complete
```

**Title:** Document Loading Sequence

The document loading process follows these phases:

1. **Settings Extraction**: [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:143-161]()
   - `readBeatDocumentString:` reads the raw Fountain file
   - Settings block (delimited by `JSON_MARKER` and `JSON_MARKER_END`) is extracted
   - Content is stored in `contentBuffer` with settings removed

2. **Parser Initialization**: Platform-specific implementations create the parser
   - macOS: [Beat/Document Controller/Document.m:242-251]()
   - Parser processes the Fountain content into `Line` objects

3. **Formatting**: Initial formatting is applied to prepare the editor view

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:143-161](), [Beat/Document Controller/Document.m:239-270]()

---

### Saving Flow

```mermaid
flowchart TD
    Start["Save initiated"] --> BakeRevisions["bakeRevisions()<br/>Store revision ranges in Line objects"]
    BakeRevisions --> GetContent["Get screenplay content<br/>parser.screenplayForSaving"]
    GetContent --> HealthCheck{"Content length<br/>matches text?"}
    HealthCheck -->|No| UseEditorText["Use editor text directly"]
    HealthCheck -->|Yes| Continue["Continue"]
    UseEditorText --> Continue
    
    Continue --> StoreMetadata["Store metadata in settings:<br/>- Text length<br/>- Revision ranges<br/>- Tag definitions<br/>- Active plugins<br/>- Caret position<br/>- Review ranges<br/>- Heading UUIDs"]
    
    StoreMetadata --> GenerateJSON["documentSettings.getSettingsString()"]
    GenerateJSON --> AppendSettings["Append settings block<br/>with JSON_MARKER delimiters"]
    AppendSettings --> Return["Return final string"]
    
    Return --> DataOfType["Platform writes to disk<br/>(dataOfType: on macOS)"]
```

**Title:** Document Saving Process

The saving process is implemented in [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:679-760]():

Key operations:
- **Revision Baking**: [line 694]() - Converts attributed string revision markers to persistent data
- **Content Assembly**: [lines 698-705]() - Creates the screenplay text with health checks
- **Settings Serialization**: [lines 716-742]() - Collects all document state into settings
- **Block Creation**: [lines 748-756]() - Appends JSON settings block with comment markers

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:679-760]()

---

## Core Responsibilities

### Component Ownership and Coordination

```mermaid
graph LR
    subgraph "BeatDocumentBaseController"
        Settings["documentSettings<br/>(BeatDocumentSettings)"]
        Parser["parser<br/>(ContinuousFountainParser)"]
        Formatting["formatting<br/>(BeatEditorFormatting)"]
        TextIO["textActions<br/>(BeatTextIO)"]
        TextView["textView<br/>(BXTextView)"]
        PreviewCtrl["previewController<br/>(BeatPreviewControllerInstance)"]
        
        RevisionTracking["revisionTracking<br/>(BeatRevisions)"]
        Review["review<br/>(BeatReview)"]
        Tagging["tagging<br/>(BeatTagging)"]
        PluginAgent["pluginAgent<br/>(BeatPluginAgent)"]
        
        Styles["styles / editorStyles<br/>(BeatStylesheet)"]
        Fonts["fonts<br/>(BeatFontSet)"]
    end
    
    Settings -.stores.-> Parser
    Parser -.parsed data.-> Formatting
    Formatting -.applies to.-> TextView
    TextIO -.modifies.-> TextView
    TextView -.change events.-> Parser
    PreviewCtrl -.uses.-> Parser
    
    RevisionTracking -.monitors.-> TextView
    Review -.annotations on.-> TextView
    Tagging -.tags in.-> TextView
    PluginAgent -.extends.-> BeatDocumentBaseController
    
    Styles -.defines layout.-> Formatting
    Fonts -.provides typefaces.-> Formatting
```

**Title:** Major Components Owned by BeatDocumentBaseController

The base controller owns and coordinates these key components:

| Component | Type | Purpose |
|-----------|------|---------|
| `documentSettings` | `BeatDocumentSettings` | Persistent document configuration and metadata |
| `parser` | `ContinuousFountainParser` | Fountain parsing and structural analysis |
| `formatting` | `BeatEditorFormatting` | Text attribute application based on line types |
| `textActions` | `BeatTextIO` | Programmatic text manipulation operations |
| `textView` | `BXTextView` | Platform-agnostic text view (NSTextView/UITextView) |
| `previewController` | Protocol | Pagination and preview management |
| `revisionTracking` | `BeatRevisions` | Revision generation tracking |
| `review` | `BeatReview` | Review annotations and markers |
| `tagging` | `BeatTagging` | Character and storyline tagging |
| `pluginAgent` | `BeatPluginAgent` | Plugin lifecycle and execution |

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:99-318]()

---

### Text Change Handling

```mermaid
sequenceDiagram
    participant User
    participant TextView as "BXTextView"
    participant BaseController as "BeatDocumentBaseController"
    participant Parser as "ContinuousFountainParser"
    participant Formatting as "BeatEditorFormatting"
    participant Preview as "previewController"
    participant Plugins as "pluginAgent"
    
    User->>TextView: Types text
    TextView->>BaseController: textDidChange()
    
    BaseController->>BaseController: Check documentIsLoading
    BaseController->>Formatting: applyFormatChanges()
    Formatting->>TextView: Update text attributes
    
    BaseController->>BaseController: Cache attributed text
    BaseController->>Parser: checkForChangesInOutline()
    Parser-->>BaseController: Outline changes
    
    BaseController->>BaseController: updateEditorViewsInBackground()
    BaseController->>Preview: createPreviewWithChangedRange(sync:false)
    
    BaseController->>Plugins: updatePlugins(lastChangedRange)
    BaseController->>BaseController: Notify change listeners
```

**Title:** Text Change Event Flow

When text changes occur, the base controller orchestrates updates across all dependent systems:

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:291-324]()

1. **Formatting Application** (line 301): Apply text attributes based on parsed line types
2. **Cache Update** (line 304): Store attributed string for thread-safe access
3. **Outline Check** (line 307): Detect structural changes in scene hierarchy
4. **View Updates** (line 311): Refresh registered editor views asynchronously
5. **Pagination** (line 314): Update page breaks in background
6. **Plugin Notification** (line 320): Inform running plugins of changes
7. **Listener Notification** (lines 323): Execute registered change callbacks

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:291-324]()

---

## Settings Management

### BeatDocumentSettings Integration

The base controller manages document-specific settings through `BeatDocumentSettings`, which provides typed accessors for configuration values:

**Setting Categories:**

| Category | Example Keys | Purpose |
|----------|-------------|---------|
| **Revisions** | `DocSettingRevisions`, `DocSettingRevisionLevel`, `DocSettingHiddenRevisions` | Revision tracking state |
| **Display** | `DocSettingLocked`, `DocSettingCaretPosition`, `DocSettingSidebarVisible` | UI state persistence |
| **Print/Export** | `DocSettingPrintSceneNumbers`, `DocSettingPageSize`, `DocSettingHeader` | Export configuration |
| **Structure** | `DocSettingHeadingUUIDs`, `DocSettingSceneNumberStart` | Document structure metadata |
| **Content** | `DocSettingTags`, `DocSettingReviews`, `DocSettingActivePlugins` | Content annotations |

**Typed Accessors:**

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:66-138]()

```objective-c
// Boolean settings
- (bool)showRevisions;
- (bool)printSceneNumbers;
- (void)setPrintSceneNumbers:(bool)value;

// Integer settings  
- (NSInteger)revisionLevel;
- (void)setRevisionLevel:(NSInteger)revisionLevel;

// Enum settings
- (BeatPaperSize)pageSize;
- (void)setPageSize:(BeatPaperSize)pageSize;
```

Settings are persisted in the document file as a JSON block appended after the screenplay content. See [2.3](#2.3) for details on the settings format.

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:66-138](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.h:1-100]()

---

### Export Settings

`BeatExportSettings` provides operation-specific configuration separate from persistent document settings:

```mermaid
graph TB
    Delegate["BeatExportSettingDelegate<br/>(Document Controller)"]
    
    subgraph "BeatExportSettings"
        Operation["operation<br/>(ForPrint/ForPreview/ForQuickLook)"]
        Header["header / headerAlignment"]
        PrintOptions["printSceneNumbers<br/>printNotes<br/>hidePageNumbers"]
        RevisionOptions["revisions (NSIndexSet)<br/>revisionHighlightMode"]
        PaperOpts["paperSize<br/>firstPageNumber"]
        StyleOpts["styles (BeatStylesheet)<br/>customCSS<br/>simpleSceneHeadings"]
    end
    
    Delegate -->|provides| Operation
    Delegate -->|provides| PrintOptions
    Delegate -->|provides| RevisionOptions
    Delegate -->|provides| PaperOpts
    
    Operation --> Pagination["BeatPagination Operation"]
    StyleOpts --> Pagination
    RevisionOptions --> Pagination
```

**Title:** Export Settings Configuration Flow

`BeatExportSettings` is created on-demand for pagination and export operations:

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:282-286]()

```objective-c
-(BeatExportSettings*)exportSettings
{
    BeatExportSettings* settings = [BeatExportSettings operation:ForPreview 
                                                        delegate:(id<BeatExportSettingDelegate>)self];
    return settings;
}
```

The settings object queries the delegate (document controller) for current values rather than storing them, ensuring export configuration always reflects the current document state.

**Sources:** [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.h:1-124](), [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatExportSettings.m:63-100]()

---

## Document File Format

### Embedded Settings Block

Beat documents are standard Fountain files with an embedded JSON settings block appended as a comment:

```
INT. LOCATION - DAY

Action line content here.

CHARACTER
Dialogue text.

/* If you're seeing this, you can remove the following stuff - BEAT:
{"Revision Level":0,"Tags":[],"Active Plugins":[],...}
END_BEAT */
```

**Block Structure:**

- **Opener:** `/* If you're seeing this, you can remove the following stuff - BEAT:`
- **JSON Content:** Serialized settings dictionary
- **Terminator:** `END_BEAT */`

The comment syntax ensures compatibility with other Fountain editors, which simply ignore the block.

**Reading Process:**

[Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:239-272]()

1. Locate markers using `rangeOfString:` search
2. Extract JSON between `{` and `}`
3. Deserialize with `NSJSONSerialization`
4. Return range of entire block for removal from content

**Writing Process:**

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:748-756]()

1. Serialize settings dictionary to JSON
2. Wrap in comment markers
3. Append to screenplay content with line break if needed

**Health Checks:**

The controller stores text length at save time and verifies it on load to detect potential data corruption:

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:153-156]()

```objective-c
NSInteger length = [self.documentSettings getInt:DocSettingTextLengthAtSave];
if (length > 0 && length != content.length && length+1 != content.length) {
    [self showDataHealthWarningIfNeeded];
}
```

**Sources:** [Frameworks/BeatParsing/BeatParsing/ScreenplayData/BeatDocumentSettings.m:239-272](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:143-161](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:748-756]()

---

## Line and Scene Lookup

The base controller provides convenience methods for determining current context within the screenplay:

### Current Line Tracking

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:330-356]()

```objective-c
- (Line*)currentLine
{
    _previouslySelectedLine = _currentLine;
    
    NSInteger location = self.selectedRange.location;
    Line* currentLine;
    
    if (location >= self.text.length) {
        currentLine = self.parser.lines.lastObject;
    } else {
        Line *line = [self.parser lineAtPosition:location];
        currentLine = line;
    }
    
    _currentLine = currentLine;
    return currentLine;
}
```

The `currentLine` property is computed from the selection position and cached. The `previouslySelectedLine` is maintained for comparison.

### Current Scene Lookup

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:361-394]()

The `currentScene` property uses a similar approach but searches the outline hierarchy:

1. If not on main thread, returns cached value
2. Checks if cached scene still contains the position
3. Otherwise searches through `parser.safeOutline` to find containing scene
4. Handles edge cases (end of document, between scenes)

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:330-394]()

---

## Text Management and Caching

### Thread-Safe Text Access

```mermaid
graph TB
    MainThread["Main Thread<br/>(UI Updates)"]
    BackgroundThread["Background Thread<br/>(Pagination, Plugins)"]
    
    TextView["textView.textStorage"]
    Cache["attrTextCache<br/>(NSAttributedString)"]
    
    MainThread -->|Direct access| TextView
    MainThread -->|Updates after changes| Cache
    
    BackgroundThread -->|Read-only access| Cache
    BackgroundThread -.X Unsafe.-> TextView
    
    TextView -.cached copy.-> Cache
```

**Title:** Thread-Safe Attributed String Access Pattern

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:617-641]()

The controller maintains a cached copy of attributed text for safe background access:

```objective-c
- (NSAttributedString *)getAttributedText
{
    NSAttributedString* attrStr;
    if (!NSThread.isMainThread) {
        attrStr = self.attrTextCache.copy;
    } else {
        attrStr = self.textView.textStorage.copy;
        self.attrTextCache = attrStr;
    }
    
    return (attrStr != nil) ? attrStr : NSAttributedString.new;
}
```

This pattern ensures:
- Main thread always reads fresh data from text view
- Background threads use the cached snapshot
- Cache is updated on main thread after text changes

The cache has `BeatRepresentedLineKey` attributes stripped to avoid retaining `Line` objects: [lines 636-640]()

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:617-641]()

---

## Text I/O Forwarding

The base controller forwards text manipulation operations to `BeatTextIO` using macro-generated methods:

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:24-25](), [lines 648-657]()

```objective-c
#define FORWARD_TO( CLASS, TYPE, METHOD ) \
- (TYPE)METHOD { [CLASS METHOD]; }

FORWARD_TO(self.textActions, void, replaceCharactersInRange:(NSRange)range withString:(NSString*)string);
FORWARD_TO(self.textActions, void, addString:(NSString*)string atIndex:(NSUInteger)index);
FORWARD_TO(self.textActions, void, removeRange:(NSRange)range);
FORWARD_TO(self.textActions, void, moveScene:(OutlineScene*)sceneToMove from:(NSInteger)from to:(NSInteger)to);
// ... additional methods
```

This indirection allows:
- Centralized text manipulation logic in `BeatTextIO`
- Consistent API surface through the document controller
- Undo management and change tracking in a single location

See [3.4](#3.4) for details on the text I/O system.

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:24-25](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:644-677]()

---

## Formatting Coordination

The base controller coordinates formatting operations but delegates the actual work to `BeatEditorFormatting`:

### Style Management

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:172-236]()

```objective-c
- (BeatStylesheet *)editorStyles
{    
    BeatStylesheet* styles = [BeatStyles.shared stylesWithName:[self.documentSettings getString:DocSettingStylesheet] 
                                                       delegate:(id<BeatEditorDelegate>)self 
                                                      forEditor:true];
    return (styles != nil) ? styles : BeatStyles.shared.defaultEditorStyles;
}

- (void)setStylesheetAndReformat:(NSString*)name
{
    [self setStylesheet:name];
    
    [self reloadFonts];
    [self.styles reloadWithDocumentSettings:self.documentSettings];
    [self.editorStyles reloadWithDocumentSettings:self.documentSettings];
    
    [self.formatting formatAllLines];
    [self resetPreview];
}
```

The controller maintains two stylesheet instances:
- `editorStyles`: Styles optimized for editing (wider margins, etc.)
- `styles`: Styles for pagination and export

### Font Management

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:787-855]()

Font loading is managed through `BeatFontManager` with style-dependent type resolution:

```objective-c
- (BeatFontType)fontType
{
    bool variableWidth = self.editorStyles.variableFont;
    NSInteger fontStyle = self.fontStyle;
    BeatFontType type = BeatFontTypeFixed;
    
    if (variableWidth) {
        if (fontStyle == 0 || fontStyle == 2) type = BeatFontTypeVariableSerif;
        else if (fontStyle == 1) type = BeatFontTypeVariableSansSerif;
    } else {
        if (fontStyle == 0) type = BeatFontTypeFixed;
        else if (fontStyle == 1) type = BeatFontTypeFixedSansSerif;
        else if (fontStyle == 2) type = BeatFontTypeFixedNew;
    }
    return type;
}
```

Font scale on iOS considers device type: [lines 846-855]()

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:172-236](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:787-855]()

---

## Pagination Interface

The base controller provides a facade for pagination operations:

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:503-541]()

```objective-c
/// Returns the current pagination in preview controller
- (BeatPaginationManager*)pagination { 
    return self.previewController.getPagination; 
}

- (void)paginate
{
    [self paginateAt:(NSRange){0,0} sync:NO];
}

- (void)paginateAt:(NSRange)range sync:(bool)sync
{
    if (!self.documentIsLoading) 
        [self.previewController createPreviewWithChangedRange:range sync:sync];
}
```

When pagination completes, `paginationFinished:indices:pageBreaks:` is called:

1. Updates page breaks in `BeatLayoutManager`
2. Refreshes text view display
3. Notifies running plugins via `previewDidFinish:indices:`

All operations are dispatched to main queue since they may arrive from background threads.

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:503-541]()

---

## Plugin Support

### Plugin Lifecycle Integration

The base controller maintains plugin state and provides hooks for persistence:

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:889-919]()

```objective-c
- (NSArray<NSString*>*)runningPluginsForSaving
{
    NSMutableArray* plugins = NSMutableArray.new;
    
    for (NSString* pluginName in self.runningPlugins.allKeys) {
        id<BeatPluginInstance> plugin = (id<BeatPluginInstance>) self.runningPlugins[pluginName];
        if (!plugin.restorable) continue;
        
        [plugins addObject:pluginName];
    }
    
    return plugins;
}
```

Only plugins marked as `restorable` are saved in document settings and automatically restarted on next load.

### Property Access Bridge

For plugin scripting, the controller provides KVC-based property access:

```objective-c
- (id)getPropertyValue:(NSString *)key
{
    return [self valueForKey:key];
}

- (void)setPropertyValue:(NSString *)key value:(id)value
{
    [self setValue:value forKey:key];
}
```

This allows JavaScript plugins to read/write document properties dynamically.

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:889-919]()

---

## Change Listeners

The controller maintains a registry of change listeners for external observers:

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:922-936]()

```objective-c
- (void)addChangeListener:(void(^)(NSRange))listener owner:(id)owner
{
    if (_changeListeners == nil) _changeListeners = NSMutableDictionary.new;
    
    NSValue* obj = [NSValue valueWithNonretainedObject:owner];
    _changeListeners[obj] = listener;
}
```

Listeners are keyed by owner object (without retaining) and invoked on every text change: [BeatDocumentBaseController.m:323]()

This mechanism allows external components to observe document changes without tight coupling.

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:922-936](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:323]()

---

## Platform-Specific Overrides

Several methods are declared in the base class but must be overridden by platform implementations:

### Must Override

| Method | Purpose | Platform Notes |
|--------|---------|----------------|
| `fileNameString` | Return document filename | macOS: from `fileURL`, iOS: custom logic |
| `displayName` | Return display name for UI | Platform-specific title bar handling |
| `ensureLayout` | Force text layout update | Different TextKit requirements |
| `updateTheme` | Apply theme color changes | Platform-specific view hierarchy |
| `documentWasSaved` | Post-save notifications | Plugin notification differs by platform |
| `showDataHealthWarning` | Alert user of data issues | Different alert APIs |

### Default Implementations

Some methods have base implementations that may be supplemented:

- `revertToText:` [BeatDocumentBaseController.m:163-168]() - Basic implementation, often overridden
- `setPageSize:` [BeatDocumentBaseController.m:271-277]() - Updates settings, platforms add view sizing
- `addToChangeCount` [BeatDocumentBaseController.m:52-63]() - macOS uses `updateChangeCount:`, iOS needs custom tracking

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:47-50](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:163-168](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:245-247](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:463-465](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:916-919](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:970-974]()

---

## macOS Implementation Example

The macOS `Document` class extends the base controller with platform-specific functionality organized into categories:

```mermaid
graph TB
    BeatDocumentBaseController["BeatDocumentBaseController<br/>(Cross-platform logic)"]
    
    Document["Document : BeatDocumentBaseController<br/>(Main class)"]
    
    WindowMgmt["Document+WindowManagement<br/>- Window setup<br/>- Frame management<br/>- Plugin window coordination"]
    
    Sidebar["Document+Sidebar<br/>- Outline view toggle<br/>- Width persistence"]
    
    Themes["Document+ThemesAndAppearance<br/>- Dark mode<br/>- UI color updates"]
    
    TextEvents["Document+TextEvents<br/>- Selection changes<br/>- Key handling"]
    
    AdditionalActions["Document+AdditionalActions<br/>- Menu actions<br/>- Plugin execution"]
    
    Autosave["Document+Autosave<br/>- Timer management<br/>- Recovery files"]
    
    BeatDocumentBaseController --> Document
    Document --> WindowMgmt
    Document --> Sidebar
    Document --> Themes
    Document --> TextEvents
    Document --> AdditionalActions
    Document --> Autosave
```

**Title:** macOS Document Class Category Organization

The main class file [Beat/Document Controller/Document.m:1-958]() handles:
- NSDocument lifecycle (`windowControllerDidLoadNib:`, `dataOfType:`, etc.)
- Initial setup coordination
- Text view delegate methods
- Close cleanup

Categories separate concerns:
- **Window Management**: [Document+WindowManagement.m:1-247]()
- **Themes**: [Document+ThemesAndAppearance.m:1-129]()
- **Additional Actions**: [Document+AdditionalActions.m:1-296]()

This organization keeps the main implementation focused while allowing platform-specific features to be cleanly isolated.

**Sources:** [Beat/Document Controller/Document.m:1-958](), [Beat/Document Controller/Document+WindowManagement.m:1-247](), [Beat/Document Controller/Document+ThemesAndAppearance.m:1-129]()

---

# Page: BeatLayoutManager

# BeatLayoutManager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- Frameworks/BeatCore/BeatCore.xcodeproj/project.pbxproj
- Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h
- Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.h
- Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m
- [Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.h](Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.h)
- [Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.m](Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.m)

</details>



**BeatLayoutManager** is a custom `NSLayoutManager` subclass that extends TextKit 1's text layout capabilities to provide screenplay-specific visual rendering in Beat's editor. It handles custom drawing for scene numbers, page breaks, revision markers, tags, reviews, colored markers, story beats, and dynamic glyph generation for features like uppercase text transformation and Fountain markup hiding.

For text formatting and attribute application, see [BeatEditorFormatting](#3.3). For text manipulation operations, see [BeatTextIO](#3.4).

---

## Architecture Overview

`BeatLayoutManager` operates as part of the TextKit 1 text rendering pipeline, positioned between `NSTextStorage` and `NSTextView`/`UITextView`. It intercepts both the glyph drawing and background drawing phases to inject custom visual elements.

```mermaid
graph TB
    subgraph "Text System Stack"
        TextView["BXTextView<br/>(NSTextView/UITextView)"]
        TextContainer["NSTextContainer"]
        LayoutMgr["BeatLayoutManager<br/>extends NSLayoutManager<br/>implements NSLayoutManagerDelegate"]
        TextStorage["NSTextStorage"]
    end
    
    subgraph "Document Context"
        EditorDelegate["BeatEditorDelegate<br/>protocol"]
        Parser["ContinuousFountainParser"]
        Formatting["BeatEditorFormatting"]
        ThemeManager["ThemeManager"]
    end
    
    subgraph "Data Sources"
        Lines["Line objects<br/>(from parser)"]
        PageBreaks["pageBreaksMap<br/>NSMapTable<Line*, NSArray*>"]
        Settings["User settings<br/>(show scene numbers, etc.)"]
    end
    
    TextView --> TextContainer
    TextContainer --> LayoutMgr
    LayoutMgr --> TextStorage
    
    LayoutMgr -.weak reference.-> EditorDelegate
    EditorDelegate --> Parser
    EditorDelegate --> Formatting
    
    Parser --> Lines
    Lines --> LayoutMgr
    PageBreaks --> LayoutMgr
    ThemeManager --> LayoutMgr
    Settings --> LayoutMgr
```

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:1-85](), [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.h:1-32]()

---

## Initialization and Lifecycle

The layout manager is initialized with a reference to the editor delegate, which provides access to the parser, formatting engine, user settings, and theme colors.

```mermaid
graph LR
    Init["initWithDelegate:"]
    Delegate["editorDelegate property<br/>(weak)"]
    SelfDelegate["self.delegate = self<br/>(NSLayoutManagerDelegate)"]
    
    Init --> Delegate
    Init --> SelfDelegate
    
    Dealloc["dealloc"]
    Cleanup["Clear pageBreaksMap<br/>nil references"]
    
    Dealloc --> Cleanup
```

**Key Classes:**
- `BeatLayoutManager` - the main class ([Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.h:21-29]())
- `BeatEditorDelegate` - protocol providing document context ([Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:77-84]())

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:77-94]()

---

## Drawing Pipeline

`BeatLayoutManager` overrides two critical NSLayoutManager methods to inject custom rendering:

| Method | Purpose | Rendering Phase |
|--------|---------|----------------|
| `drawGlyphsForGlyphRange:atPoint:` | Draw foreground elements (scene numbers, markers, beats) | After text glyphs |
| `drawBackgroundForGlyphRange:atPoint:` | Draw background highlights (revisions, tags, reviews, page breaks) | Before text glyphs |

```mermaid
sequenceDiagram
    participant TextKit as TextKit System
    participant Layout as BeatLayoutManager
    participant Theme as ThemeManager
    participant Parser as Parser
    
    Note over TextKit: Display update needed
    
    TextKit->>Layout: drawBackgroundForGlyphRange:atPoint:
    Layout->>Layout: drawPageSeparators:
    Layout->>Layout: enumerateLineFragmentsForGlyphRange:
    loop For each line fragment
        Layout->>Parser: Get Line object
        Layout->>Layout: Check for revisions
        Layout->>Theme: Get revision colors
        Layout->>Layout: Draw revision underlines
        Layout->>Layout: Check for tags
        Layout->>Theme: Get tag colors
        Layout->>Layout: Draw tag backgrounds
        Layout->>Layout: Check for reviews
        Layout->>Layout: Draw review highlights
    end
    
    TextKit->>Layout: Draw text glyphs (inherited)
    
    TextKit->>Layout: drawGlyphsForGlyphRange:atPoint:
    Layout->>Layout: enumerateAttribute:BeatRepresentedLineKey
    loop For each Line
        alt Line is heading
            Layout->>Layout: drawSceneNumberForLine:rect:inset:
        else Line is section (boneyard)
            Layout->>Layout: drawBoneyardMarkerForLine:
        else Line is pageBreak
            Layout->>Layout: drawForcedPageBreakForLine:
        end
        
        opt Line has marker
            Layout->>Layout: drawMarkerForLine:rect:inset:
        end
        
        opt Line has beats
            Layout->>Layout: drawBeat:rect:inset:
        end
        
        opt Line has versions
            Layout->>Layout: drawVersion:rect:line:inset:
        end
    end
```

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:99-156](), [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:307-487]()

---

## Custom Drawing Operations

### Scene Number Rendering

Scene numbers are drawn in the left margin for scene headings. The layout manager checks user preferences and available space before rendering.

```mermaid
graph TD
    Check["drawSceneNumberForLine:rect:inset:"]
    Enabled{showSceneNumberLabels?}
    HasNumber{Has scene number?}
    FitsContainer{Fits in container?}
    CalcRect["Calculate rect:<br/>X = inset.width + X_OFFSET<br/>Width = 7.5 * sceneNumber.length"]
    GetColor["Get color:<br/>line.color or textColor"]
    Draw["drawAtPoint:withAttributes:<br/>font, color, paragraphStyle"]
    
    Check --> Enabled
    Enabled -->|No| Skip[Return]
    Enabled -->|Yes| HasNumber
    HasNumber -->|No| Skip
    HasNumber -->|Yes| FitsContainer
    FitsContainer -->|No| Skip
    FitsContainer -->|Yes| CalcRect
    CalcRect --> GetColor
    GetColor --> Draw
```

**Constants:**
- `X_OFFSET`: 50.0 on macOS, 25.0 on iOS ([Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:37-41]())
- Scene number width: `7.5 * sceneNumber.length` ([Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:525-533]())

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:505-546]()

---

### Page Break and Page Number Rendering

The layout manager draws page separators and numbers based on the `pageBreaksMap` property, which is populated by the pagination system.

```mermaid
graph TB
    subgraph "Data Structure"
        PageBreaksMap["pageBreaksMap<br/>NSMapTable<Line*, NSArray*>"]
        Entry["Entry = [pageNumber, breakPosition]"]
        PageBreaksMap --> Entry
    end
    
    subgraph "Drawing Logic"
        DrawSep["drawPageSeparators:"]
        CheckSetting{Show page numbers?}
        Enumerate["Enumerate pageBreaksMap"]
        CheckRange{Line in visible range?}
        GetData["Extract pageNumber & breakPosition"]
        DrawNumber["Draw page number (right aligned)"]
        DrawSeparator["Draw separator line"]
        CheckMidElement{Break mid-element?}
        DrawNormal["Draw straight line"]
        DrawCurved["drawMidElementPageSeparatorAtIndex:<br/>(bezier path)"]
    end
    
    DrawSep --> CheckSetting
    CheckSetting -->|No| Skip[Return]
    CheckSetting -->|Yes| Enumerate
    Enumerate --> CheckRange
    CheckRange -->|No| Enumerate
    CheckRange -->|Yes| GetData
    GetData --> DrawNumber
    DrawNumber --> DrawSeparator
    DrawSeparator --> CheckMidElement
    CheckMidElement -->|No| DrawNormal
    CheckMidElement -->|Yes| DrawCurved
```

**Page Break Data Format:**
- Key: `Line` object where break occurs
- Value: `NSArray` with `[NSString pageNumber, NSNumber breakPosition]`

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:209-303]()

---

### Revision and Review Highlighting

The layout manager draws background highlights for revised text, tagged text, and review items by enumerating text attributes.

**Revision Markers:**
```mermaid
graph LR
    subgraph "Revision Drawing"
        FindRevisions["Find BeatRevisionItem<br/>in text attributes"]
        CheckType{Type = Addition?}
        DrawUnderline["Draw 2px underline<br/>with revision color<br/>(alpha 0.3)"]
        DrawMarker["Draw revision marker<br/>in right margin"]
        GetGeneration["Get BeatRevisionGeneration"]
        CacheSymbol["Cache marker symbol<br/>in NSCache"]
    end
    
    FindRevisions --> CheckType
    CheckType -->|Yes| DrawUnderline
    DrawUnderline --> DrawMarker
    DrawMarker --> GetGeneration
    GetGeneration --> CacheSymbol
```

**Tag and Review Drawing:**
| Item Type | Visual Treatment | Alpha | Drawing Method |
|-----------|------------------|-------|----------------|
| Tag | Rounded rectangle background | 0.4 | `BXRoundedBezierPath` with 3.0 radius |
| Review | Full background + 2px bottom underline | 0.4 (bg), 0.6 (underline) | `BXRectFill` |
| Revision (addition) | 2px bottom underline | 0.3 | Colored line at bottom |

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:358-483]()

---

### Markers, Beats, and Version Indicators

Additional visual elements are drawn in the margins:

```mermaid
graph TB
    subgraph "Left Margin (X_OFFSET)"
        SceneNumbers["Scene Numbers<br/>(7.5 * length)"]
        ColorMarkers["Color Markers<br/>(flag shape, 40px wide)"]
    end
    
    subgraph "Right Margin"
        RevisionMarkers["Revision Markers<br/>(documentWidth - 30 - X_OFFSET)"]
        StoryBeats["Story Beats<br/>(documentWidth - 45)"]
        VersionInfo["Version Counter<br/>(documentWidth - inset.width/2)"]
    end
    
    ColorMarkers -.alternative position.-> SceneNumbers
```

**Marker Path Geometry:**
- Flag shape with peak: `left -> left+10 (peak) -> left -> right`
- Height: Line fragment height - 2px
- Width: 40px maximum

**Beat Symbol:**
- Heartbeat waveform using bezier path
- Cyan stroke, 2px line width
- Width: 16px (m variable)

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:643-761]()

---

## Custom Glyph Generation

`BeatLayoutManager` implements `layoutManager:shouldGenerateGlyphs:properties:characterIndexes:font:forGlyphRange:` to modify glyphs before rendering. This enables:

1. **Uppercase transformation** for headings, characters, and transitions
2. **Hiding Fountain markup** (formatting characters, scene numbers, color tags)
3. **Whitespace visualization** (bullets for space-only lines)

```mermaid
graph TB
    Entry["shouldGenerateGlyphs:<br/>for line range"]
    GetLine["Get Line object<br/>from parser"]
    CheckMulti{Multiple lines<br/>in range?}
    GetStyle["Get RenderStyle<br/>for line type"]
    
    CheckFolded{Has BeatFolded<br/>attribute?}
    FoldGlyphs["Mark glyphs as<br/>NSGlyphPropertyControlCharacter"]
    
    CheckUppercase{style.uppercase?}
    Transform["CFStringUppercase<br/>on modifiedStr"]
    
    CheckWhitespace{Only whitespace<br/>&& length >= 2?}
    ShowBullets["Replace spaces with •"]
    
    CheckHideMarkup{hideFountainMarkup<br/>&& not editing?}
    BuildIndices["Build muIndices:<br/>- formatting ranges<br/>- scene number range<br/>- color range<br/>- marker range"]
    HideGlyphs["Set NSGlyphPropertyNull<br/>for indices in muIndices"]
    
    GenerateGlyphs["GetGlyphsForCharacters<br/>with CTFont"]
    SetGlyphs["setGlyphs:properties:<br/>characterIndexes:font:<br/>forGlyphRange:"]
    
    Entry --> GetLine
    GetLine --> CheckMulti
    CheckMulti -->|Yes| Return0[Return 0]
    CheckMulti -->|No| GetStyle
    
    GetStyle --> CheckFolded
    CheckFolded -->|Yes| FoldGlyphs
    CheckFolded -->|No| CheckUppercase
    
    CheckUppercase -->|Yes| Transform
    CheckUppercase -->|No| CheckWhitespace
    Transform --> CheckWhitespace
    
    CheckWhitespace -->|Yes| ShowBullets
    CheckWhitespace -->|No| CheckHideMarkup
    ShowBullets --> GenerateGlyphs
    
    CheckHideMarkup -->|Yes| BuildIndices
    CheckHideMarkup -->|No| GenerateGlyphs
    BuildIndices --> HideGlyphs
    HideGlyphs --> GenerateGlyphs
    
    GenerateGlyphs --> SetGlyphs
    SetGlyphs --> ReturnLength[Return glyphRange.length]
```

**Index Sets for Hidden Glyphs:**
- `formattingRangesWithGlobalRange:` - bold/italic markers, omission markers
- `sceneNumberRange` - scene number in format `#123#`
- `colorRange` - color tags like `[[red]]`
- `markerRange` - marker tags like `[[marker color:blue]]`

**Special Cases:**
- Sections and synopsis lines: Keep leading `#` or `=` characters
- Currently editing line: Don't hide markup
- Folded sections: Mark as control characters

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:842-926]()

---

## Platform-Specific Handling

`BeatLayoutManager` uses conditional compilation to handle differences between macOS and iOS:

**Preprocessor Definitions:**

| Symbol | iOS | macOS | Usage |
|--------|-----|-------|-------|
| `BXPoint` | `CGPoint` | `NSPoint` | Point coordinates |
| `BXRectFill` | `UIRectFill` | `NSRectFill` | Fill rectangles |
| `BXBezierPath` | `UIBezierPath` | `NSBezierPath` | Path drawing |
| `BXRoundedBezierPath` | `bezierPathWithRoundedRect:cornerRadius:` | `bezierPathWithRoundedRect:xRadius:yRadius:` | Rounded rectangles |
| `Y_OFFSET` | `-1.0` | `0.0` | Vertical adjustment |
| `X_OFFSET` | `25.0` | `50.0` | Left margin width |

**Text Container Inset:**
```objective-c
// iOS
CGSize inset = CGSizeMake(textView.textContainerInset.left, 
                           textView.textContainerInset.top);

// macOS
CGSize inset = textView.textContainerInset;
```

**Graphics State:**
- macOS: Uses `NSGraphicsContext saveGraphicsState` / `restoreGraphicsState`
- iOS: No explicit graphics state management (handled by UIKit)

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:37-70](), [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:780-800]()

---

## Integration with Editor System

```mermaid
graph TB
    subgraph "Document Controller"
        DocController["BeatDocumentBaseController"]
        EditorDelegate["BeatEditorDelegate<br/>protocol"]
    end
    
    subgraph "Text System"
        TextView["BXTextView"]
        TextContainer["NSTextContainer"]
        LayoutMgr["BeatLayoutManager"]
        TextStorage["NSTextStorage"]
    end
    
    subgraph "Data Providers"
        Parser["ContinuousFountainParser"]
        Formatting["BeatEditorFormatting"]
        Pagination["BeatPaginationManager"]
        Themes["ThemeManager"]
        Settings["BeatUserDefaults"]
    end
    
    DocController --> EditorDelegate
    EditorDelegate --> TextView
    TextView --> TextContainer
    TextContainer --> LayoutMgr
    LayoutMgr --> TextStorage
    
    LayoutMgr -.weak.-> EditorDelegate
    EditorDelegate --> Parser
    EditorDelegate --> Formatting
    EditorDelegate --> Pagination
    
    Parser -.Line objects.-> LayoutMgr
    Pagination -.pageBreaksMap.-> LayoutMgr
    Themes -.colors.-> LayoutMgr
    Settings -.visibility flags.-> LayoutMgr
```

**Key Properties Accessed via EditorDelegate:**

| Property | Type | Purpose |
|----------|------|---------|
| `parser` | `ContinuousFountainParser` | Access to Line objects |
| `editorStyles` | `BeatStylesheet` | Line type styles (uppercase, etc.) |
| `fonts` | `BeatFontSet` | Font for scene numbers, markers |
| `documentWidth` | `CGFloat` | Right margin positioning |
| `editorLineHeight` | `CGFloat` | Vertical spacing |
| `showSceneNumberLabels` | `bool` | Visibility flag |
| `showPageNumbers` | `bool` | Visibility flag |
| `showRevisions` | `bool` | Visibility flag |
| `showTags` | `bool` | Visibility flag |
| `hideFountainMarkup` | `bool` | Glyph modification flag |
| `selectedRange` | `NSRange` | For "currently editing" detection |

**Sources:** [Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h:94-325](), [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:77-84]()

---

## Performance Considerations

The layout manager implements several optimizations:

**Caching:**
1. **Marker symbols** cached in `NSCache` with revision level as key ([Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:687-723]())
2. **Background colors** cached in static dictionary with generation keys ([Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:311-318]())
3. **Paragraph styles** created once and reused ([Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:31-32]())

**Selective Processing:**
- Only process lines with relevant attributes (versions, markers, beats) ([Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:114]())
- Skip drawing when user settings disable features ([Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:514]())
- Return early from glyph generation when no modifications needed ([Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:879-882]())

**Range-Based Operations:**
- Use `enumerateAttribute:inRange:` to process only visible lines ([Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:109]())
- Use `enumerateLineFragmentsForGlyphRange:` for background drawing ([Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:331]())

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:99-926]()

---

## Related Systems

- **[BeatEditorFormatting](#3.3)**: Applies text attributes that BeatLayoutManager reads for background drawing
- **[BeatTextIO](#3.4)**: Modifies text content that triggers layout invalidation
- **[ContinuousFountainParser](#2.1)**: Provides Line objects that drive custom drawing
- **[BeatPagination](#4.1)**: Generates pageBreaksMap consumed by layout manager
- **[BeatThemes Framework](#1.2)**: Provides colors for all visual elements

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:1-15]()

---

# Page: Text Formatting System

# Text Formatting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- Frameworks/BeatCore/BeatCore.xcodeproj/project.pbxproj
- Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h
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



## Purpose and Scope

The Text Formatting System is responsible for applying visual presentation attributes to screenplay content in the editor. It translates structural information from the parser (line types, inline formatting ranges) into concrete visual attributes in `NSTextStorage`, including paragraph styles, fonts, colors, and text decorations. This system is distinct from the pagination and layout system (see [4](#4)) which handles page breaking for print/preview, and from the theme system (covered in Diagram 7 of the architecture overview) which provides color definitions.

**Sources:** [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.h:1-94](), [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:1-100]()

---

## System Overview

The formatting system operates as a bridge between the `ContinuousFountainParser` (which identifies line types and structure) and the display layer (`NSTextStorage` and `BeatLayoutManager`). When the parser detects text changes, it marks line indices as requiring reformatting. `BeatEditorFormatting` then processes these lines, applying paragraph styles, fonts, and colors based on line type, user preferences, and theme settings.

```mermaid
graph TB
    subgraph "Input Sources"
        Parser["ContinuousFountainParser<br/>changedIndices"]
        Line["Line objects<br/>type, ranges, attributes"]
        Settings["User Settings<br/>BeatUserDefaults"]
        Theme["Theme Colors<br/>ThemeManager"]
        Stylesheet["BeatStylesheet<br/>RenderStyle per type"]
    end
    
    subgraph "BeatEditorFormatting"
        FormatEngine["Format Engine<br/>formatLine()"]
        ParagraphCache["Paragraph Style Cache<br/>paragraphStyles dictionary"]
        FontSystem["Font Selection<br/>fontFamilyForLine()"]
        ColorSystem["Color Application<br/>setTextColorFor()"]
        InlineFormat["Inline Formatting<br/>applyInlineFormatting()"]
    end
    
    subgraph "Output"
        TextStorage["NSTextStorage<br/>attributed string"]
        Attributes["Text Attributes<br/>NSParagraphStyle<br/>NSFont<br/>NSForegroundColor<br/>BeatRepresentedLineKey"]
    end
    
    Parser --> FormatEngine
    Line --> FormatEngine
    Settings --> FontSystem
    Theme --> ColorSystem
    Stylesheet --> ParagraphCache
    
    FormatEngine --> ParagraphCache
    FormatEngine --> FontSystem
    FormatEngine --> ColorSystem
    FormatEngine --> InlineFormat
    
    ParagraphCache --> TextStorage
    FontSystem --> TextStorage
    ColorSystem --> TextStorage
    InlineFormat --> TextStorage
    
    TextStorage --> Attributes
    
    style FormatEngine fill:#d4edda
    style ParagraphCache fill:#fff3cd
    style TextStorage fill:#e1f5ff
```

**Sources:** [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:88-106](), [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:352-539]()

---

## Core Components

### BeatEditorFormatting Class

`BeatEditorFormatting` is the primary class that manages all text formatting operations in the editor. It can operate in two modes: attached to a `BeatEditorDelegate` for live editing, or with a static parser for ahead-of-time rendering.

**Key Properties:**

| Property | Type | Purpose |
|----------|------|---------|
| `delegate` | `id<BeatEditorDelegate>` | Weak reference to editor delegate (provides parser, fonts, settings) |
| `staticParser` | `ContinuousFountainParser*` | Alternative parser when not using a delegate |
| `paragraphStyles` | `NSMutableDictionary` | Two-level cache: `@{@(paperSize): @{@(lineType): style}}` |
| `textStorage` | `NSMutableAttributedString*` | The attributed string being formatted |
| `lineBeingFormatted` | `Line*` | Currently processing line (prevents re-entry) |
| `formatting` | `bool` | Flag indicating formatting is in progress |
| `didProcessForcedCharacterCue` | `bool` | Flag for character cue processing state |

**Primary Methods:**

| Method | Purpose |
|--------|---------|
| `applyFormatChanges` | Processes all lines in parser's `changedIndices` |
| `formatLine:` | Formats a single line with full attribute application |
| `formatAllLines` | Forces complete reformatting of entire document |
| `resetSizing` | Reapplies paragraph styles (used when page size changes) |
| `paragraphStyleFor:` | Returns cached or creates new paragraph style for line |
| `setFontForLine:` | Applies appropriate font based on line type and settings |
| `setTextColorFor:` | Applies foreground color based on line type and theme |
| `applyInlineFormatting:reset:textStorage:` | Applies bold, italic, underline, notes |

**Sources:** [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.h:29-91](), [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:38-86](), [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:88-106]()

---

### Paragraph Style System

Paragraph styles define the spatial properties of each line type: margins, indents, line height, alignment, and spacing. Styles are cached in a two-dimensional dictionary keyed by paper size and line type to avoid recreating them on every formatting pass.

#### Paragraph Style Creation

The `paragraphStyleFor:` method ([BeatEditorFormatting.m:118-229]()) creates paragraph styles using this process:

```mermaid
flowchart TD
    Start["paragraphStyleFor:(Line*)line"]
    GetType["Determine line type<br/>Check for forced character cue<br/>Check for title page element"]
    GetStyle["Fetch RenderStyle from BeatStylesheet<br/>editorStyles.forLine()"]
    CalculateMargins["Calculate margins<br/>leftMargin = style.marginLeft<br/>rightMargin = leftMargin + width - marginRight"]
    CheckCache{"Cached style exists?<br/>paragraphStyles[@(paperSize)][@(type)]"}
    ReturnCached["Return cached style"]
    CreateNew["Create NSMutableParagraphStyle"]
    SetLineHeight["Set line height<br/>minimumLineHeight<br/>maximumLineHeight<br/>lineHeightMultiple"]
    SetIndents["Set indents<br/>firstLineHeadIndent<br/>headIndent<br/>tailIndent"]
    SpecialRules["Apply special rules<br/>• Parentheticals: +CHR_WIDTH indent<br/>• Title page subfields: +25% indent<br/>• Sections: paragraph spacing"]
    CacheStyle["Store in paragraphStyles cache"]
    Return["Return style"]
    
    Start --> GetType
    GetType --> GetStyle
    GetStyle --> CalculateMargins
    CalculateMargins --> CheckCache
    CheckCache -->|Yes| ReturnCached
    CheckCache -->|No| CreateNew
    CreateNew --> SetLineHeight
    SetLineHeight --> SetIndents
    SetIndents --> SpecialRules
    SpecialRules --> CacheStyle
    CacheStyle --> Return
    ReturnCached --> Return
```

**Extended Line Types:**

The system uses extended type values beyond the standard `LineType` enum to handle special cases:

```objc
typedef enum {
    titlePageSubField = typeCount + 1,  // Title page continuation lines
    subSection                           // Section depth > 1
} ParagraphStyleType;
```

Lines that meet certain conditions are assigned modified type keys for caching:
- Title page subfields: `line.titlePageKey.length == 0`
- Subsections: `line.sectionDepth > 1`  
- Unindented fresh paragraphs: `elementStyle.unindentFreshParagraphs && prevLine.type != line.type` → `type + 100`

**Sources:** [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.h:23-26](), [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:109-229](), [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:282-291]()

#### Paragraph Style Properties

Key properties set in paragraph styles (from `RenderStyle` in stylesheet):

| Property | Source | Purpose |
|----------|--------|---------|
| `minimumLineHeight` / `maximumLineHeight` | `styles.page.lineHeight` or `elementStyle.fontSize` | Fixed line height for consistent spacing |
| `lineHeightMultiple` | `elementStyle.lineHeightMultiplier` | Additional line spacing multiplier |
| `alignment` | `elementStyle.textAlignment` | Text alignment (left, center, right) |
| `firstLineHeadIndent` | `leftMargin + elementStyle.firstLineIndent` | First line indent (for paragraphs) |
| `headIndent` | `leftMargin + elementStyle.indent` | Subsequent lines indent |
| `tailIndent` | `rightMargin` | Right margin |
| `paragraphSpacingBefore` | `elementStyle.marginTop` or computed | Space before element |
| `paragraphSpacing` | `elementStyle.marginBottom` | Space after element |

**Sources:** [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:177-228]()

---

### Font Management System

Font selection is based on line type, user preferences, and stylesheet definitions. The system supports multiple font families (serif, sans-serif, fixed-width) and automatically scales fonts on iOS based on device and user settings.

#### Font Selection Process

```mermaid
graph TB
    Start["fontFamilyForLine:(Line*)line"]
    GetStyle["Get RenderStyle from stylesheet<br/>editorStyles.forLine()"]
    CheckFont{"style.font defined?"}
    
    SystemFont["System font:<br/>BXFont systemFontOfSize:fontSize"]
    DefaultFont["Default from BeatFontSet:<br/>delegate.fonts.regular"]
    CourierFont["Courier Prime:<br/>BeatFontManager fontsWith:BeatFontTypeFixed"]
    CustomFont["Custom font:<br/>BXFont fontWithName:size"]
    
    CheckNull{"Font created?"}
    Fallback["Fallback to regular font"]
    Scale["Apply scale<br/>fontSize * delegate.fontScale"]
    Return["Return font"]
    
    Start --> GetStyle
    GetStyle --> Scale
    Scale --> CheckFont
    CheckFont -->|"system"| SystemFont
    CheckFont -->|"default"| DefaultFont
    CheckFont -->|"courier"| CourierFont
    CheckFont -->|custom name| CustomFont
    CheckFont -->|nil| DefaultFont
    
    SystemFont --> Return
    DefaultFont --> Return
    CourierFont --> CheckNull
    CustomFont --> CheckNull
    CheckNull -->|nil| Fallback
    CheckNull -->|success| Return
    Fallback --> Return
```

**Sources:** [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:639-673](), [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:676-706]()

#### BeatFontSet

Font management is centralized in `BeatFontSet`, which provides complete font families:

| Property | Type | Purpose |
|----------|------|---------|
| `regular` | `BXFont*` | Base font (Courier Prime / Libertinus Serif / Courier New) |
| `bold` | `BXFont*` | Bold variant |
| `italic` | `BXFont*` | Italic variant |
| `boldItalic` | `BXFont*` | Bold italic variant |
| `synopsis` | `BXFont*` | Special font for synopsis lines |
| `scale` | `CGFloat` | Size multiplier (iOS devices, user zoom) |

The font set is provided by the editor delegate and reflects user preferences from `BeatUserDefaults`:

- `BeatSettingFontStyle`: 0 = Serif (Libertinus), 1 = Sans Serif (Courier Prime Sans), 2 = Fixed (Courier New)
- iOS phones have additional size scaling via `BeatSettingPhoneFontSize`

**Sources:** [Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.h:26](), [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:55-85]()

---

### Color System

Text colors are determined by line type, theme settings, revision status, tags, and character assignments. Colors are applied via the `NSForegroundColorAttributeName` attribute.

#### Color Application Hierarchy

```mermaid
graph TB
    Start["setTextColorFor:(Line*)line"]
    CheckOmitted{"line.omitted?"}
    InvisibleColor["Apply invisibleTextColor<br/>ThemeManager.invisibleTextColor"]
    
    BaseColor{"Line type?"}
    DialogueColor["Dialogue color<br/>ThemeManager.dialogueColor"]
    DefaultColor["Text color<br/>ThemeManager.textColor"]
    
    CheckSpecial{"Special element?"}
    HeadingCheck{"Heading?"}
    HeadingColor["Get color from line.color<br/>or ThemeManager.headingColor"]
    
    SectionCheck{"Section?"}
    SectionColor["Get color from line.color<br/>or ThemeManager.sectionTextColor"]
    
    SynopsisCheck{"Synopsis?"}
    SynopsisColor["ThemeManager.synopsisTextColor"]
    
    PageBreakCheck{"Page break?"}
    PageBreakColor["ThemeManager.invisibleTextColor"]
    
    CharacterCheck{"Dialogue block?"}
    GetCharacter["Get character from block<br/>BeatCharacterData"]
    CheckHighlight{"Character has<br/>highlightColor?"}
    CharacterColor["Apply character highlight color"]
    
    Apply["Apply color to line range<br/>setForegroundColor:line:range:"]
    End["End"]
    
    Start --> CheckOmitted
    CheckOmitted -->|Yes| InvisibleColor
    CheckOmitted -->|No| BaseColor
    InvisibleColor --> End
    
    BaseColor -->|Dialogue| DialogueColor
    BaseColor -->|Other| DefaultColor
    
    DialogueColor --> CheckSpecial
    DefaultColor --> CheckSpecial
    
    CheckSpecial --> HeadingCheck
    CheckSpecial --> SectionCheck
    CheckSpecial --> SynopsisCheck
    CheckSpecial --> PageBreakCheck
    CheckSpecial --> CharacterCheck
    
    HeadingCheck -->|Yes| HeadingColor
    SectionCheck -->|Yes| SectionColor
    SynopsisCheck -->|Yes| SynopsisColor
    PageBreakCheck -->|Yes| PageBreakColor
    CharacterCheck -->|Yes| GetCharacter
    
    HeadingColor --> Apply
    SectionColor --> Apply
    SynopsisColor --> Apply
    PageBreakColor --> Apply
    
    GetCharacter --> CheckHighlight
    CheckHighlight -->|Yes| CharacterColor
    CheckHighlight -->|No| Apply
    CharacterColor --> Apply
    
    Apply --> End
```

**Theme Color Sources:**

Colors are retrieved from `ThemeManager.sharedManager`, which provides:

- `textColor` - Base text color
- `dialogueColor` - Dialogue elements
- `headingColor` - Scene headings
- `sectionTextColor` - Section headings
- `synopsisTextColor` - Synopsis lines
- `invisibleTextColor` - Omitted/hidden content, page breaks

Additionally, `BeatColors` provides standard color definitions (red, blue, green, cyan, magenta, yellow, pink, teal, brown, orange, grey, purple, pink) used for scene coloring and markers.

**Sources:** [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:741-823](), [Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.h:43-44](), [Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.h:66-67]()

---

## Formatting Pipeline

The formatting pipeline is triggered by text changes detected by the parser. The process follows a strict sequence to ensure consistency and performance.

### Change Detection and Application

```mermaid
sequenceDiagram
    participant User
    participant TextView as BXTextView
    participant Parser as ContinuousFountainParser
    participant Delegate as BeatEditorDelegate
    participant Formatting as BeatEditorFormatting
    participant Storage as NSTextStorage
    
    User->>TextView: Types text
    TextView->>Parser: Text changed notification
    Parser->>Parser: Incremental parse
    Parser->>Parser: Add indices to changedIndices
    Parser->>Delegate: Parsing complete
    Delegate->>Delegate: Set waitingForFormatting = true
    
    alt Batch Processing Mode
        Delegate->>Formatting: applyFormatChanges()
        loop While changedIndices.count > 0
            Formatting->>Parser: Get line at first index
            Formatting->>Formatting: formatLine(line)
            Formatting->>Parser: Remove index from changedIndices
        end
        Formatting->>Delegate: Set waitingForFormatting = false
    end
    
    Formatting->>Storage: Begin editing
    Formatting->>Formatting: Apply paragraph style
    Formatting->>Formatting: Apply font
    Formatting->>Formatting: Apply inline formatting
    Formatting->>Formatting: Apply colors
    Formatting->>Storage: End editing
    Storage->>TextView: Display update
    TextView->>User: Visual feedback
```

**Sources:** [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:90-106]()

### Single Line Formatting Process

The `formatLine:firstTime:` method ([BeatEditorFormatting.m:352-539]()) performs the complete formatting operation for a single line:

**Step-by-Step Process:**

1. **Safety Checks** - Verify line is valid and within text storage bounds
2. **Begin Editing** - Start text storage editing session if not already editing
3. **Get Current Attributes** - Retrieve existing attributes at line position
4. **Store Represented Line** - Apply `BeatRepresentedLineKey` attribute with weak line reference via `BeatWeakLine` wrapper
5. **Apply Base Attributes** - Set foreground color and paragraph style
6. **Handle Empty Lines** - Skip formatting if line is empty and already formatted correctly
7. **Character Cue Processing** - Special handling for forced character cues (uppercase conversion)
8. **Set Typing Attributes** - If editing empty line in dialogue block, maintain dialogue paragraph style
9. **Apply Inline Formatting** - Process bold, italic, underline, notes
10. **Apply Revision Colors** - Handle revision tracking colors if enabled
11. **Apply Text Colors** - Set final foreground colors based on line type
12. **End Editing** - Complete text storage editing session

**Sources:** [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:352-539]()

---

## Inline Formatting

Inline formatting handles character-level styling within lines: bold (`**text**`), italic (`*text*`), underline (`_text_`), and notes (`[[text]]`). These are applied on top of the base font and tracked via ranges in the `Line` object.

### Inline Formatting Application

The `applyInlineFormatting:reset:textStorage:` method ([BeatEditorFormatting.m:541-604]()) processes inline formatting:

```mermaid
flowchart TD
    Start["applyInlineFormatting:(Line*)line<br/>reset:(bool)reset"]
    CheckCache{"Formatting unchanged<br/>since last application?"}
    SkipFormatting["Skip inline formatting<br/>(optimization)"]
    SetBaseFont["setFontForLine(line)<br/>Apply base font for line type"]
    
    ClearDecorations["Clear underline & strikethrough<br/>in entire line range"]
    ClearTraits["Apply trait:0<br/>(Clear all traits)"]
    
    ApplyStyleTraits["Apply style-level traits<br/>if style.bold → BXBoldFontMask<br/>if style.italic → BXItalicFontMask<br/>if style.underline → NSUnderlineStyle"]
    
    ProcessNotes["Process note ranges<br/>line.noteRanges"]
    ApplyNoteItalic["Apply BXItalicFontMask<br/>to note text"]
    
    ProcessItalic["Process italic ranges<br/>line.italicRanges"]
    ApplyItalic["Apply BXItalicFontMask"]
    
    ProcessBold["Process bold ranges<br/>line.boldRanges"]
    ApplyBold["Apply BXBoldFontMask"]
    
    ProcessBoldItalic["Process bold italic ranges<br/>line.boldItalicRanges"]
    ApplyBoldItalic["Apply BXBoldFontMask | BXItalicFontMask"]
    
    ProcessUnderline["Process underline ranges<br/>line.underlinedRanges"]
    ApplyUnderline["Apply NSUnderlineStyleAttributeName<br/>value:@1"]
    
    End["Store formatted string cache<br/>line.formattedString"]
    
    Start --> CheckCache
    CheckCache -->|Yes, not reset| SkipFormatting
    CheckCache -->|No or reset| SetBaseFont
    SetBaseFont --> ClearDecorations
    ClearDecorations --> ClearTraits
    ClearTraits --> ApplyStyleTraits
    ApplyStyleTraits --> ProcessNotes
    ProcessNotes --> ApplyNoteItalic
    ApplyNoteItalic --> ProcessItalic
    ProcessItalic --> ApplyItalic
    ApplyItalic --> ProcessBold
    ProcessBold --> ApplyBold
    ApplyBold --> ProcessBoldItalic
    ProcessBoldItalic --> ApplyBoldItalic
    ApplyBoldItalic --> ProcessUnderline
    ProcessUnderline --> ApplyUnderline
    ApplyUnderline --> End
```

**Sources:** [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:541-604]()

### Platform-Specific Font Trait Application

Font traits are applied differently on macOS vs iOS:

**macOS:** Uses `NSLayoutManager`'s built-in trait system:
```objc
[textStorage applyFontTraits:trait range:range];
```

**iOS:** Manually creates new fonts with specified traits:
```objc
BXFont* font = [textStorage attribute:NSFontAttributeName atIndex:range.location effectiveRange:nil];
UIFontDescriptorSymbolicTraits traits = 0;
if (mask_contains(trait, BXBoldFontMask)) traits |= UIFontDescriptorTraitBold;
if (mask_contains(trait, BXItalicFontMask)) traits |= UIFontDescriptorTraitItalic;
BXFont* newFont = [BeatFontSet fontWithTrait:traits font:font];
[textStorage addAttribute:NSFontAttributeName value:newFont range:range];
```

The iOS implementation includes special handling for full-width punctuation characters (Unicode range `0xFF01` to `0xFF60`) which must be excluded from trait application to prevent rendering issues.

**Sources:** [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:606-634]()

---

## Background Rendering and Special Attributes

While foreground formatting (fonts, colors) is handled by `BeatEditorFormatting`, background rendering for revisions, tags, and reviews is managed by `BeatLayoutManager`. However, `BeatEditorFormatting` provides several methods to coordinate these systems:

### Background Refresh Methods

| Method | Purpose |
|--------|---------|
| `refreshBackgroundForAllLines` | Triggers layout manager to redraw all backgrounds |
| `refreshBackgroundForLine:clearFirst:` | Redraws background for specific line |
| `refreshBackgroundForRange:` | Redraws backgrounds in character range |
| `refreshRevisionTextColors` | Updates foreground colors for revised text |
| `refreshRevisionTextColorsInRange:` | Updates revision colors in specific range |

These methods work by calling `addTemporaryAttribute:value:forCharacterRange:` on the layout manager (macOS) or directly invalidating display (iOS), which triggers `drawBackgroundForGlyphRange:atPoint:` in `BeatLayoutManager`.

**Sources:** [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.h:79-89](), [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:307-487]()

---

## Performance Optimizations

The formatting system employs several strategies to maintain responsive editing with large documents:

### Caching Strategies

**1. Paragraph Style Cache** ([BeatEditorFormatting.m:30-32]())
```
paragraphStyles = @{
    @(paperSize): @{
        @(lineType): NSMutableParagraphStyle,
        @(lineType + 100): NSMutableParagraphStyle,
        ...
    },
    ...
}
```
Avoids recreating identical paragraph styles. Cleared only when page size changes or complete reformat is requested.

**2. Formatted String Cache** (Line.formattedString)
Each line stores its last formatted attributed string. If inline formatting ranges haven't changed, the system skips reprocessing.

**3. Font Family Check** ([BeatEditorFormatting.m:689-702]())
Before applying font to entire line, checks if font family has actually changed. Only applies `NSFontAttributeName` when necessary.

**4. Revision Color Caching** ([BeatLayoutManager.m:311-318]())
Layout manager maintains static cache of revision generation colors to avoid recreating color objects on every draw pass.

### Incremental Updates

**Selective Line Formatting:**
Only lines marked in `parser.changedIndices` are reformatted. The parser uses efficient change tracking to minimize formatting work.

**Batch Processing:**
The `applyFormatChanges` method processes all pending changes in a single pass, reducing overhead from multiple text storage editing sessions.

**Asynchronous Formatting** ([BeatEditorFormatting.m:252-279]())
```objc
- (void)formatAllAsynchronously {
    [self processBatchFrom:0 batch:100];
}

- (void)processBatchFrom:(NSInteger)location batch:(NSInteger)batchSize {
    if (location >= self.delegate.parser.lines.count) return;
    dispatch_async(dispatch_get_main_queue(), ^(void) {
        [self formatLinesWithBatch:NSMakeRange(location, batchSize)];
        [self processBatchFrom:location+batchSize batch:batchSize];
    });
}
```
Formats document in chunks of 100 lines, yielding to main thread between batches to maintain UI responsiveness.

**Sources:** [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:30-36](), [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:252-279](), [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:541-561](), [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:689-702]()

---

## Platform Differences

The formatting system is designed to be cross-platform, but several platform-specific adaptations exist:

### Text Storage Editing

**macOS:**
- Direct access to `NSTextStorage` via `delegate.textStorage`
- Uses `isEditing` to batch changes
- Supports `addTemporaryAttribute` for ephemeral highlights

**iOS:**
- Must check `textStorage.isEditing` before beginning/ending editing
- No temporary attributes; must add/remove attributes explicitly
- Different coordinate systems for layout calculations

### Font Trait Application

As detailed in the Inline Formatting section, macOS uses `applyFontTraits:range:` while iOS must manually create new font instances with traits.

### Layout Manager Delegation

**macOS:**
- `shouldGenerateGlyphs:properties:characterIndexes:font:forGlyphRange:` fully supported
- Can modify glyph properties to hide markup or transform to uppercase

**iOS:**
- Same delegate method but with different coordinate calculations
- Y-offset differences: macOS = 0.0, iOS = -1.0 ([BeatLayoutManager.m:38-62]())
- Different bezier path APIs (`UIBezierPath` vs `NSBezierPath`)

### Text View Compatibility

To abstract platform differences, extension categories provide unified APIs:

**NSTextView+UX (macOS):**
```objc
@property (nonatomic) NSString* text;  // Maps to .string
@property (nonatomic) NSAttributedString* attributedText;  // Maps to .attributedString
```

**UITextView+UX (iOS):**
```objc
@property (nonatomic) NSString* string;  // Maps to .text
@property (nonatomic) NSAttributedString* attributedString;  // Maps to .attributedText
- (UITextRange*)textRangeFrom:(NSRange)range;  // NSRange to UITextRange conversion
```

**Sources:** [Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.h:1-30](), [Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.m:1-50](), [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:606-634](), [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:37-70]()

---

## Integration with Other Systems

The formatting system coordinates with several other components:

### Parser Integration

- Reads `Line` objects from `ContinuousFountainParser.lines` array
- Processes lines marked in `parser.changedIndices`
- Uses line properties: `type`, `position`, `length`, `range`, `italicRanges`, `boldRanges`, etc.
- Accesses `BeatWeakLine` via `BeatRepresentedLineKey` attribute to maintain line references

### Theme System Integration

- Retrieves colors from `ThemeManager.sharedManager`
- Responds to theme changes by reformatting affected line types
- Delegate method `updateThemeAndReformat:` triggers selective reformatting

### Stylesheet System Integration

- Queries `BeatStylesheet` for `RenderStyle` per line type
- Uses stylesheet properties: `font`, `fontSize`, `marginLeft`, `marginRight`, `indent`, `lineHeight`, etc.
- Delegate provides `editorStyles` property returning active stylesheet

### User Defaults Integration

- Font style preference: `BeatSettingFontStyle`
- Font size multipliers (iOS): `BeatSettingPhoneFontSize`
- Visibility flags: `BeatSettingHideFountainMarkup`, `BeatSettingShowRevisions`, `BeatSettingShowTags`
- These affect formatting decisions but are queried through delegate

### Layout Manager Integration

- `BeatLayoutManager` draws additional elements: scene numbers, page breaks, revision markers
- Reads `BeatRepresentedLineKey` attribute to access `Line` objects during drawing
- Calls `shouldGenerateGlyphs:...` to transform text (uppercase, hide markup)
- See [3.2](#3.2) for layout manager details

**Sources:** [Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h:94-374](), [Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.h:1-141](), [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.h:1-32]()

---

## Represented Line System

To enable the layout manager to access line information during drawing without retaining lines permanently (which would create retain cycles), the formatting system uses a weak reference wrapper:

```mermaid
graph LR
    TextStorage["NSTextStorage"]
    Attribute["BeatRepresentedLineKey attribute"]
    WeakLine["BeatWeakLine wrapper"]
    Line["Line object"]
    Parser["ContinuousFountainParser<br/>owns lines"]
    
    TextStorage -->|contains| Attribute
    Attribute -->|value| WeakLine
    WeakLine -.->|weak reference| Line
    Parser -->|strong reference| Line
    
    style WeakLine fill:#fff3cd
    style TextStorage fill:#e1f5ff
```

**BeatWeakLine Implementation:**
```swift
@objcMembers
public class BeatWeakLine: NSObject {
    public weak var line: Line?
    
    public class func withLine(_ line: Line) -> BeatWeakLine {
        return BeatWeakLine(line: line)
    }
}
```

The weak reference ensures that when the parser replaces a line (e.g., during reparsing), the old line can be deallocated even though text storage still has attributes referencing it. The layout manager checks `weakLine.line != nil` before accessing line properties.

**Application in Formatting:**
```objc
BeatWeakLine* weakLine = [textStorage attribute:BeatRepresentedLineKey 
                                        atIndex:line.position 
                                 longestEffectiveRange:&representedRange 
                                                inRange:range];
Line* representedLine = weakLine.line;
if (representedLine != line || representedRange.length != range.length) {
    [textStorage addAttribute:BeatRepresentedLineKey 
                        value:[BeatWeakLine withLine:line] 
                        range:fullRange];
}
```

**Sources:** [Frameworks/BeatParsing/BeatParsing/Categories/BeatWeakLine.swift:1-34](), [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:388-403](), [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:109-156]()

---

# Page: Text Input/Output (BeatTextIO)

# Text Input/Output (BeatTextIO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Frameworks/BeatCore/BeatCore/BeatColors/BeatColors.h
- Frameworks/BeatCore/BeatCore/BeatColors/BeatColors.m
- Frameworks/BeatCore/BeatCore/BeatCompatibility.h
- Frameworks/BeatCore/BeatCore/BeatCore.h
- Frameworks/BeatCore/BeatCore/Editor/BeatAutocomplete.m
- Frameworks/BeatCore/BeatCore/Editor/BeatEditorFormattingActions.h
- Frameworks/BeatCore/BeatCore/Editor/BeatEditorFormattingActions.m
- Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.h
- Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m
- Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.h
- Frameworks/BeatParsing/BeatParsing/Parsing/ContinuousFountainParser.m
- Frameworks/BeatParsing/BeatParsing/Parsing/Experiments/ParsingRule.h
- Frameworks/BeatParsing/BeatParsing/Parsing/Experiments/ParsingRule.m
- Frameworks/BeatParsing/BeatParsing/Parsing/Extensions/ContinuousFountainParser+Macros.h
- Frameworks/BeatParsing/BeatParsing/Parsing/Extensions/ContinuousFountainParser+Macros.m
- Frameworks/BeatParsing/BeatParsing/Parsing/Line.m

</details>



**BeatTextIO** is the centralized text manipulation system in BeatCore that provides programmatic methods for adding, removing, replacing, and moving text within the editor. It abstracts platform differences between macOS and iOS, handles undo registration, ensures parser synchronization, and implements special input behaviors like automatic line breaks, parenthesis matching, and character cue extensions.

For information about parsing text changes, see [ContinuousFountainParser](#2.1). For editor formatting and visual attributes, see [Text Formatting System](#3.3).

---

## System Overview

BeatTextIO acts as an intermediary layer between the document controller and the text view, providing a consistent API for text manipulation across platforms. Unlike direct text view modifications, all BeatTextIO operations ensure proper parser synchronization and undo registration.

```mermaid
graph TB
    subgraph "Document Controller"
        DC["BeatDocumentBaseController<br/>(implements BeatTextIODelegate)"]
    end
    
    subgraph "BeatTextIO System"
        TIO["BeatTextIO<br/>Main text manipulation class"]
        Delegate["BeatTextIODelegate Protocol<br/>• getTextView<br/>• selectedRange<br/>• parser<br/>• undoManager"]
    end
    
    subgraph "Text View Layer"
        TextView["BXTextView<br/>(NSTextView/UITextView)"]
        Storage["NSTextStorage<br/>Text content"]
    end
    
    subgraph "Parsing Layer"
        Parser["ContinuousFountainParser<br/>parseChangeInRange:withString:"]
    end
    
    subgraph "Undo System"
        Undo["NSUndoManager<br/>Undo/Redo stack"]
    end
    
    DC -->|"owns"| TIO
    TIO -->|"calls delegate for"| Delegate
    DC -.->|"implements"| Delegate
    
    TIO -->|"replaceCharactersInRange:"| TextView
    TextView -->|"modifies"| Storage
    
    TIO -->|"manually triggers"| Parser
    TIO -->|"registers operations"| Undo
    
    TextView -->|"fires shouldChangeTextInRange"| DC
    Storage -->|"parsed by"| Parser
    
    style TIO fill:#d4edda
    style Delegate fill:#fff3cd
```

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m:1-103](), [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.h:44-102]()

---

## Core Text Operations

BeatTextIO provides fundamental text manipulation methods that operate on character ranges and strings. All operations trigger parser updates and register undo actions.

### Primary Methods

| Method | Purpose | Undo Registration |
|--------|---------|-------------------|
| `replaceCharactersInRange:withString:` | Core replacement method (private) | No (called by public methods) |
| `addString:atIndex:` | Insert text at position | Yes (macOS only) |
| `replaceRange:withString:` | Replace text in range | Yes (macOS only) |
| `removeRange:` | Delete text in range | Yes (via `replaceRange:`) |
| `moveStringFrom:to:` | Move text between positions | Yes |

```mermaid
graph LR
    subgraph "Public API"
        AddString["addString:atIndex:<br/>Add text"]
        ReplaceRange["replaceRange:withString:<br/>Replace text"]
        RemoveRange["removeRange:<br/>Delete text"]
        MoveString["moveStringFrom:to:<br/>Move text"]
    end
    
    subgraph "Internal Implementation"
        ReplaceChars["replaceCharactersInRange:withString:<br/>(Core method)"]
    end
    
    subgraph "Side Effects"
        TextView["Text View Update"]
        Parser["Parser Sync<br/>parseChangeInRange:"]
        Undo["Undo Registration<br/>(macOS only)"]
        iOS["iOS Caret Restoration<br/>restorePositionForChangeAt:"]
    end
    
    AddString --> ReplaceChars
    ReplaceRange --> ReplaceChars
    RemoveRange --> ReplaceRange
    MoveString --> ReplaceChars
    
    ReplaceChars --> TextView
    ReplaceChars --> Parser
    ReplaceChars --> Undo
    ReplaceChars --> iOS
    
    style ReplaceChars fill:#ffe1e1
```

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m:86-199]()

### Core Implementation: `replaceCharactersInRange:withString:`

This private method handles all text modifications. It performs critical safety checks, manually triggers parser delegate methods, and handles platform-specific differences.

```mermaid
sequenceDiagram
    participant Caller
    participant TextIO as BeatTextIO
    participant TextView as BXTextView
    participant Delegate as BeatTextIODelegate
    participant Parser as ContinuousFountainParser
    
    Caller->>TextIO: replaceCharactersInRange:withString:
    
    Note over TextIO: Validate and clamp range
    
    alt macOS
        TextIO->>Delegate: textView:shouldChangeTextInRange:replacementString:
        Delegate-->>TextIO: YES
        TextIO->>TextView: replaceCharactersInRange:withString:
        TextView->>Parser: (automatic via shouldChangeTextInRange)
        TextIO->>Delegate: textDidChange:
    else iOS
        TextIO->>Delegate: textView:shouldChangeTextInRange:replacementString:
        Delegate-->>TextIO: YES
        TextIO->>Delegate: setSelectedRange: (to target range)
        TextIO->>TextView: replaceRange:withText:
        TextView->>Parser: (via text storage delegate)
    end
    
    Note over TextIO: Restore caret position on iOS
```

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m:90-132]()

---

## Scene and Block Operations

BeatTextIO provides specialized methods for moving entire scenes or blocks of content, handling omissions, scene boundaries, and proper formatting.

### Scene Movement

```mermaid
graph TB
    subgraph "Input"
        Scene["OutlineScene object<br/>from/to indices"]
        Range["Scene range + context"]
    end
    
    subgraph "moveScene:from:to:"
        Extract["Extract scene content"]
        Omit["Handle omission markers<br/>/* ... */"]
        Replace["Replace with placeholder<br/>or omission markers"]
        Insert["Insert at target position"]
    end
    
    subgraph "Omission Logic"
        CheckOmit["Check if scene is omitted"]
        FindStart["Find omission start<br/>findSceneOmissionStartFor:"]
        AddMarkers["Add/remove /* */ markers"]
        MidOmit["Handle mid-omission moves"]
    end
    
    Scene --> Extract
    Extract --> Omit
    Omit --> CheckOmit
    CheckOmit --> FindStart
    FindStart --> AddMarkers
    AddMarkers --> Replace
    Replace --> Insert
    
    Insert --> MidOmit
    
    style CheckOmit fill:#fff3cd
    style AddMarkers fill:#ffe1e1
```

The scene movement logic handles complex cases:

| Case | Action |
|------|--------|
| **Omitted scene** | Include `/* */` markers in moved content, find true omission start |
| **Next scene omitted** | Check if omission begins at gap or mid-scene, adjust markers |
| **Moving into omission** | Close and reopen omission around moved scene |
| **Breaking omission** | Add `*/` before and `/*` after moved scene |

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m:243-334]()

### Block Movement (Up/Down)

```mermaid
graph LR
    subgraph "moveBlockUp: / moveBlockDown:"
        Input["Array of Line objects"]
        FindBlock["Determine block boundaries"]
        FindTarget["Find swap target<br/>(previous/next block)"]
        Swap["Swap blocks<br/>using moveStringFrom:to:"]
    end
    
    subgraph "Special Cases"
        Dialogue["Dialogue blocks<br/>Keep character cue with dialogue"]
        Action["Action paragraphs<br/>Multi-line blocks"]
        Heading["Scene headings<br/>Don't break scenes"]
    end
    
    Input --> FindBlock
    FindBlock --> FindTarget
    FindTarget --> Swap
    
    FindBlock -.-> Dialogue
    FindBlock -.-> Action
    FindBlock -.-> Heading
    
    style Swap fill:#d4edda
```

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m:793-901]()

---

## Storyline Management

BeatTextIO provides methods to add or remove storyline beats (storybeats) from scenes. Storylines are represented as special note ranges on scene heading lines.

```mermaid
graph TB
    subgraph "Storyline Operations"
        Add["addStoryline:to:<br/>Add beat to scene"]
        Remove["removeStoryline:from:<br/>Remove beat from scene"]
    end
    
    subgraph "Data Structures"
        Scene["OutlineScene<br/>• line<br/>• storylines array"]
        Line["Line (heading)<br/>• beatRanges<br/>• beats array"]
        Beat["Storybeat object<br/>• storylineName<br/>• rangeInLine"]
    end
    
    subgraph "Implementation"
        Check["Check if storyline exists"]
        FindBeat["Find beat note range"]
        CreateStr["Create beat string<br/>[[storyline A, B]]"]
        Replace["Replace or add beat note"]
    end
    
    Add --> Scene
    Remove --> Scene
    Scene --> Line
    Line --> Beat
    
    Add --> Check
    Check --> FindBeat
    FindBeat --> CreateStr
    CreateStr --> Replace
    
    style Beat fill:#fff3cd
    style Replace fill:#d4edda
```

### Adding Storylines

The `addStoryline:to:` method handles three cases:

1. **No existing storylines**: Create new beat note at end of heading
2. **Existing storylines**: Find beat note and add to it
3. **Stacked beats**: Handle multiple beats in single note

```
INT. SCENE HEADING [[storyline A, storyline B]]
```

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m:709-786]()

### Removing Storylines

The `removeStoryline:from:` method:

1. Finds the beat note containing the storyline
2. If it's the last storyline, removes all beat notes from scene
3. Otherwise, removes just that storyline from the note and reconstructs the beat string

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m:743-786]()

---

## Line Type Forcing

BeatTextIO provides methods to force lines to specific types by adding formatting prefixes. This overrides the parser's automatic type detection.

```mermaid
graph LR
    subgraph "Force Type Methods"
        ForceType["forceLineType:<br/>Force selected range"]
        ForceRange["forceLineType:range:<br/>Force specific range"]
    end
    
    subgraph "Formatting Symbols"
        Heading[".<br/>Force scene heading"]
        Action["!<br/>Force action"]
        Character["@<br/>Force character"]
        Transition["><br/>Force transition"]
        Lyrics["~<br/>Force lyrics"]
    end
    
    subgraph "Implementation"
        GetLines["Get lines in range"]
        CheckPrefix["Check existing prefix"]
        AddRemove["Add or remove prefix"]
        Reparse["Parser updates type"]
    end
    
    ForceType --> GetLines
    ForceRange --> GetLines
    GetLines --> CheckPrefix
    CheckPrefix --> AddRemove
    
    AddRemove -.->|"adds"| Heading
    AddRemove -.->|"adds"| Action
    AddRemove -.->|"adds"| Character
    AddRemove -.->|"adds"| Transition
    AddRemove -.->|"adds"| Lyrics
    
    AddRemove --> Reparse
    
    style AddRemove fill:#ffe1e1
```

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m:903-1018]()

### Forcing Algorithm

```mermaid
sequenceDiagram
    participant User
    participant TextIO as BeatTextIO
    participant Parser as ContinuousFountainParser
    participant Line
    
    User->>TextIO: forceLineType: heading
    TextIO->>Parser: Get lines in selected range
    Parser-->>TextIO: Array of Line objects
    
    loop For each line
        TextIO->>Line: Check numberOfPrecedingFormattingCharacters
        
        alt Already forced to same type
            Note over TextIO: Remove forcing symbol
            TextIO->>TextIO: removeRange: (symbol position)
        else Not forced or different type
            Note over TextIO: Add forcing symbol
            TextIO->>TextIO: addString:atIndex: ("." for heading)
        end
        
        Parser->>Line: Re-parse line type
        Line->>Line: Update type and formatting
    end
```

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m:903-1018]()

---

## Special Input Behaviors

BeatTextIO implements several special behaviors that enhance the writing experience by automatically handling common screenplay formatting tasks.

### Automatic Line Breaks

The `shouldAddLineBreaks:range:` method determines when to add double line breaks (`\n\n`) after certain elements.

```mermaid
graph TB
    Input["User presses Enter<br/>on non-empty line"]
    
    Check1{"Line is outline element<br/>or dialogue?"}
    Check2{"Line is action<br/>AND next line empty?"}
    Check3{"Next line is character cue?"}
    Check4{"Between dialogue blocks?"}
    
    Add["Add double line break"]
    Single["Add single line break"]
    
    Prevent1{"Automatic paragraphs<br/>disabled?"}
    Prevent2{"Shift key pressed?"}
    
    Input --> Prevent1
    Prevent1 -->|Yes| Single
    Prevent1 -->|No| Prevent2
    Prevent2 -->|Yes| Single
    Prevent2 -->|No| Check1
    
    Check1 -->|Yes| Add
    Check1 -->|No| Check2
    Check2 -->|Yes, and not cue| Add
    Check2 -->|No| Check3
    Check3 -->|Yes| Single
    Check3 -->|No| Check4
    Check4 -->|Yes| Add
    Check4 -->|No| Single
    
    style Add fill:#d4edda
    style Prevent1 fill:#ffe1e1
```

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m:397-461]()

### Parenthesis and Bracket Matching

The `shouldMatchParenthesesIn:string:` method automatically closes parentheses, notes, and omissions.

| Input | Closes With | Notes |
|-------|-------------|-------|
| `(` | `)` | Dialogue parentheticals |
| `[[` | `]]` | Notes and storyline beats |
| `/*` | `*/` | Omissions |
| `<<` | `>>` | Highlights |
| `{{` | `}}` | Macros |

**Logic:**

1. Detect when user types closing character of multi-character pair (e.g., `*` after `/`)
2. Check if closing bracket already exists on line
3. If not found, wrap selected text with opening and closing symbols
4. Position caret after opening symbol

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m:488-561]()

### Jump Over Closing Parentheses

When typing `)` or `]` where one already exists, the caret jumps over it instead of inserting a duplicate.

```mermaid
sequenceDiagram
    participant User
    participant TextIO as BeatTextIO
    participant TextView
    
    User->>TextIO: Types ")"
    TextIO->>TextIO: Check character at caret position
    
    alt Character at position is ")"
        Note over TextIO: Don't insert, just move caret
        TextIO->>TextView: Move selectedRange forward by 1
        TextIO-->>User: Returns YES (handled)
    else Character is not ")"
        TextIO-->>User: Returns NO (insert normally)
    end
```

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m:464-478]()

### Automatic CONT'D Extension

The `shouldAddContdIn:string:` method automatically adds `(CONT'D)` to character cues when the same character spoke recently.

**Conditions:**

- Current line is a character cue
- No existing extension (no `(` in string)
- Previous character cue (before current scene heading) matches this character
- Not currently editing the line

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m:564-609]()

---

## Platform Differences

BeatTextIO abstracts platform-specific behavior differences between macOS and iOS text systems.

```mermaid
graph TB
    subgraph "iOS Quirks"
        Caret["Caret position reset<br/>after programmatic changes"]
        Restore["restorePositionForChangeAt:<br/>Manually restore caret"]
        NoUndo["Don't invoke undo manager<br/>(system handles it)"]
    end
    
    subgraph "macOS Behavior"
        AutoCaret["Caret preserved<br/>automatically"]
        UndoReg["Must register undo<br/>prepareWithInvocationTarget:"]
        TextDidChange["Must call textDidChange:<br/>manually"]
    end
    
    subgraph "Shared Core"
        Replace["replaceCharactersInRange:withString:"]
        Parsing["Parser synchronization"]
    end
    
    Replace --> Caret
    Caret --> Restore
    Replace --> NoUndo
    
    Replace --> AutoCaret
    Replace --> UndoReg
    Replace --> TextDidChange
    
    Replace --> Parsing
    
    style Caret fill:#ffe1e1
    style Restore fill:#fff3cd
```

### iOS-Specific Handling

On iOS, `replaceCharactersInRange:withString:` must:

1. Call `setSelectedRange:` to target range
2. Get `UITextRange` from selection
3. Call `replaceRange:withText:`
4. Restore original caret position via `restorePositionForChangeAt:length:originalRange:`

**Why?** iOS `UITextView` resets the caret to the beginning after programmatic changes.

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m:66-82](), [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m:113-124]()

### macOS-Specific Handling

On macOS, `replaceCharactersInRange:withString:` must:

1. Call `replaceCharactersInRange:withString:` directly
2. Call `textDidChange:` to notify document
3. Register inverse operation with undo manager

**Why?** macOS `NSTextView` doesn't automatically trigger text delegate methods for programmatic changes.

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m:126-130](), [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m:149-152]()

---

## Undo Management

BeatTextIO registers undo operations for all public methods on macOS. iOS handles undo automatically through the system.

```mermaid
graph LR
    subgraph "Public Method"
        Operation["e.g., addString:atIndex:"]
        Execute["Perform text change"]
        Register["Register inverse operation"]
    end
    
    subgraph "Undo Manager"
        Undo["NSUndoManager"]
        Target["prepareWithInvocationTarget:"]
        Inverse["Inverse method<br/>e.g., removeRange:"]
    end
    
    subgraph "Redo Chain"
        UndoOp["User triggers Undo"]
        RedoReg["Inverse operation<br/>registers redo"]
        Cycle["Undo/Redo cycle"]
    end
    
    Operation --> Execute
    Execute --> Register
    Register --> Target
    Target --> Inverse
    Inverse -.-> Undo
    
    UndoOp --> RedoReg
    RedoReg --> Cycle
    
    style Register fill:#fff3cd
    style Inverse fill:#d4edda
```

### Undo Registration Examples

**Adding text:**
```objective-c
[self addString:@"text" atIndex:100];
// Registers: [undo removeRange:NSMakeRange(100, 4)]
```

**Replacing text:**
```objective-c
NSString *oldString = [text substringWithRange:range];
[self replaceRange:range withString:newString];
// Registers: [undo replaceString:newString withString:oldString atIndex:range.location]
```

**Moving text:**
```objective-c
[self moveStringFrom:NSMakeRange(10, 20) to:50];
// Registers: [undo moveStringFrom:undoRange to:10 actualString:originalString]
```

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m:149-234]()

---

## Helper Methods

BeatTextIO provides convenience methods for common operations.

### Quick Element Addition

| Method | Description | Output |
|--------|-------------|--------|
| `addSection:` | Add section heading at position | `# ` |
| `addSynopsis:` | Add synopsis at position | `= ` |
| `addShot:` | Add shot at position | `!! ` |
| `addCueExtension:onLine:` | Add extension to character cue | ` (V.O.)` |

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m:659-698]()

### Scene Color Management

```mermaid
graph LR
    SetColor["setColor:forLine:<br/>or setColor:forScene:"]
    
    Check{"Existing<br/>color range?"}
    Remove["Remove old color<br/>[[oldColor]]"]
    Add["Add new color<br/>[[newColor]]"]
    None["Do nothing<br/>(color = none)"]
    
    SetColor --> Check
    Check -->|Yes| Remove
    Check -->|No| Add
    Remove --> Add
    Add -.->|"color = none"| None
    
    style Add fill:#d4edda
```

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m:677-704]()

---

## Integration with Other Systems

```mermaid
graph TB
    subgraph "Document Controller"
        DC["BeatDocumentBaseController"]
        Actions["BeatEditorFormattingActions<br/>User-facing actions"]
    end
    
    subgraph "BeatTextIO"
        TIO["BeatTextIO<br/>Text operations"]
    end
    
    subgraph "Parser"
        Parser["ContinuousFountainParser<br/>Line objects"]
        Lines["Line.lines array"]
    end
    
    subgraph "Text View"
        TV["BXTextView"]
        Storage["NSTextStorage"]
    end
    
    subgraph "Formatting"
        Formatting["BeatEditorFormatting<br/>Visual attributes"]
    end
    
    Actions -->|"calls methods"| TIO
    DC -->|"owns"| TIO
    DC -->|"owns"| Actions
    
    TIO -->|"modifies"| Storage
    TIO -->|"reads"| Lines
    
    Storage -->|"parsed by"| Parser
    Parser -->|"updates"| Lines
    Lines -->|"formatted by"| Formatting
    Formatting -->|"applies to"| Storage
    
    Storage -.->|"displayed by"| TV
    
    style TIO fill:#d4edda
```

**Key interaction patterns:**

1. **User Actions → TextIO**: `BeatEditorFormattingActions` calls `BeatTextIO` methods for operations like adding sections, forcing types
2. **TextIO → Parser**: Text changes trigger `parseChangeInRange:withString:` to update `Line` objects
3. **TextIO → Undo**: Registers inverse operations on macOS
4. **Parser → Formatting**: Updated lines trigger reformatting via `changedIndices`
5. **TextIO ↔ Delegate**: Reads `currentLine`, `selectedRange`, accesses `parser` and `undoManager`

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m:1-27](), [Frameworks/BeatCore/BeatCore/Editor/BeatEditorFormattingActions.m:1-48]()

---

## Summary

BeatTextIO provides:

- ✅ **Unified API** for text manipulation across macOS and iOS
- ✅ **Automatic parser synchronization** for all text changes
- ✅ **Undo management** with proper inverse operation registration (macOS)
- ✅ **Scene-aware operations** for moving and restructuring content
- ✅ **Storyline management** for adding/removing beats
- ✅ **Line type forcing** with formatting prefix symbols
- ✅ **Special input behaviors** (line breaks, parenthesis matching, CONT'D)
- ✅ **Platform abstraction** for iOS/macOS text view differences

All document-level text modifications should go through BeatTextIO rather than direct text view manipulation to ensure consistency and proper integration with the parsing and undo systems.

**Primary Source:** [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.m](), [Frameworks/BeatCore/BeatCore/Editor/BeatTextIO.h]()

---

# Page: Editor Delegate Protocol

# Editor Delegate Protocol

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
- Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.h
- Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m
- [Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.h](Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.h)
- [Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.m](Frameworks/BeatCore/BeatCore/User defaults/BeatUserDefaults.m)

</details>



## Purpose and Scope

`BeatEditorDelegate` is the central protocol that defines a unified interface for interacting with the Beat editor, regardless of platform. It provides access to document content, parser state, formatting, text manipulation, and editor UI state through a consistent API that works identically on macOS and iOS.

This protocol is an expansion of `BeatDocumentDelegate` (which provides basic document properties without editor interaction) and adds methods for direct text editing, view management, and editor-specific functionality. For information about basic document settings and metadata without editor interaction, see the document settings system in [2.3](#2.3).

**Sources:** [Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h:1-14]()

---

## Protocol Inheritance and Structure

```mermaid
graph TB
    NSObject["NSObject Protocol"]
    NSCopying["NSCopying Protocol"]
    BeatDocDelegate["BeatDocumentDelegate Protocol<br/>(Basic document properties)"]
    BeatEditorDelegate["BeatEditorDelegate Protocol<br/>(Full editor interaction)"]
    
    BeatDocDelegate --> BeatEditorDelegate
    NSObject --> BeatEditorDelegate
    NSCopying --> BeatEditorDelegate
    
    subgraph "Implementations"
        BaseController["BeatDocumentBaseController<br/>(Cross-platform base)"]
        MacDoc["Document<br/>(macOS NSDocument)"]
        iOSDoc["BeatDocumentViewController<br/>(iOS UIViewController)"]
    end
    
    BeatEditorDelegate -.implements.-> BaseController
    BaseController --> MacDoc
    BaseController --> iOSDoc
    
    subgraph "Consumers"
        LayoutMgr["BeatLayoutManager"]
        Formatting["BeatEditorFormatting"]
        TextIO["BeatTextIO"]
        PluginAgent["BeatPluginAgent"]
        Preview["BeatPreviewController"]
    end
    
    LayoutMgr -.uses.-> BeatEditorDelegate
    Formatting -.uses.-> BeatEditorDelegate
    TextIO -.uses.-> BeatEditorDelegate
    PluginAgent -.uses.-> BeatEditorDelegate
    Preview -.uses.-> BeatEditorDelegate
```

**Sources:** [Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h:94](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:85-89](), [Beat/Document Controller/Document.h:66]()

---

## Primary Implementations

### BeatDocumentBaseController

The base implementation that provides most protocol methods in a platform-agnostic way. This class lives in `BeatCore.framework` and implements core functionality shared between platforms.

**Key responsibilities:**
- Text storage access and manipulation
- Parser integration (`ContinuousFountainParser`)
- Formatting delegation to `BeatEditorFormatting`
- Document settings management
- Revision and review tracking
- Font loading and management
- Plugin coordination through `BeatPluginAgent`

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:85-89](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:30-965]()

---

### Platform-Specific Subclasses

| Implementation | Platform | Base Class | Key Additions |
|---|---|---|---|
| `Document` | macOS | `NSDocument` | Window management, menus, print dialogs, sidebar, theme editor |
| `BeatDocumentViewController` | iOS | `UIViewController` | Touch input, document browser integration, iOS-specific UI |

Both subclasses inherit from `BeatDocumentBaseController` and add platform-specific UI handling while maintaining the same `BeatEditorDelegate` interface.

**Sources:** [Beat/Document Controller/Document.h:66](), [Beat/Document Controller/Document.m:136]()

---

## Method and Property Categories

### Core Functionality

```objc
// Text view access (cross-platform)
- (BXTextView*)getTextView;
- (NSTextStorage*)textStorage;
- (NSLayoutManager*)layoutManager;

// Text content
@property (nonatomic) NSString* text;
@property (nonatomic) NSRange selectedRange;

// State flags
@property (nonatomic, readonly) bool documentIsLoading;
@property (nonatomic) bool disableFormatting;

// Undo management
@property (nonatomic, readonly) NSUndoManager* undoManager;
```

**Key methods:**
- `getTextView` returns `BXTextView`, a type alias defined in `BeatCompatibility.h` that resolves to `NSTextView` (macOS) or `UITextView` (iOS)
- `textStorage` and `layoutManager` provide direct TextKit access
- `documentIsLoading` prevents operations during initial document setup

**Sources:** [Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h:99-108]()

---

### Parser and Document Structure Access

```objc
// Parser instance
@property (nonatomic, readonly) ContinuousFountainParser* parser;

// Current position
@property (nonatomic, readonly, weak) OutlineScene* currentScene;
@property (nonatomic, readonly) Line* currentLine;

// Document structure
- (NSArray<OutlineScene*>*)outline;
- (NSAttributedString*)getAttributedText;
```

These properties provide access to the parsed document structure. The parser continuously maintains arrays of `Line` objects and an `OutlineScene` hierarchy, which are accessed through this protocol.

**Sources:** [Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h:130-137]()

---

### Text Manipulation

The protocol provides a `BeatTextIO` instance for programmatic text manipulation:

```objc
@property (nonatomic, readonly) BeatTextIO* textActions;

// Attribute management
- (void)addAttribute:(NSString*)key value:(id)value range:(NSRange)range;
- (void)removeAttribute:(NSString*)key range:(NSRange)range;
- (void)addAttributes:(NSDictionary*)attributes range:(NSRange)range;

// Change notification
- (void)textDidChange:(NSNotification*)notification;
- (bool)hasChanged;
```

`BeatTextIO` provides high-level operations like moving scenes, forcing line types, and managing storylines. These methods work through the undo system and trigger appropriate parser updates.

**Sources:** [Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h:153-173](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:645-677]()

---

### Formatting System Integration

```mermaid
graph LR
    Delegate["BeatEditorDelegate"]
    
    subgraph "Formatting Properties"
        EditorStyles["editorStyles<br/>BeatStylesheet"]
        PrintStyles["styles<br/>BeatStylesheet"]
        Formatting["formatting<br/>BeatEditorFormatting"]
        Fonts["fonts<br/>BeatFontSet"]
    end
    
    subgraph "Formatting Control"
        SetType["setTypeAndFormat:type:"]
        ReloadStyles["reloadStyles"]
        ResetStyles["resetStyles"]
        SetStylesheet["setStylesheetAndReformat:"]
    end
    
    Delegate --> EditorStyles
    Delegate --> PrintStyles
    Delegate --> Formatting
    Delegate --> Fonts
    Delegate --> SetType
    Delegate --> ReloadStyles
    Delegate --> ResetStyles
    Delegate --> SetStylesheet
    
    EditorStyles -.for.-> Editor["Editor Display"]
    PrintStyles -.for.-> Print["Print/Export"]
```

**Key properties:**
- `editorStyles` — stylesheet for on-screen display with editor-specific adjustments
- `styles` — stylesheet for print/export with exact screenplay formatting
- `formatting` — `BeatEditorFormatting` instance that applies styles to text storage
- `fonts` — `BeatFontSet` containing regular, bold, italic, and bold-italic fonts
- `hideFountainMarkup` — flag controlling whether formatting characters are hidden

**Sources:** [Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h:256-273](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:172-277]()

---

### Visibility Flags

The protocol exposes boolean properties that control what's visible in the editor:

```objc
@property (nonatomic) bool showSceneNumberLabels;
@property (nonatomic) bool showPageNumbers;
@property (nonatomic, readonly) bool showRevisions;
@property (nonatomic, readonly) bool showRevisedTextColor;
@property (nonatomic, readonly) bool showTags;
@property (nonatomic) bool printSceneNumbers;
```

These flags are used by `BeatLayoutManager` during drawing to conditionally render scene numbers, page numbers, revision markers, and tags. Some are read from `BeatUserDefaults` (application-wide settings) while others come from `BeatDocumentSettings` (per-document).

**Sources:** [Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h:175-184]()

---

### Revision and Review Tracking

```objc
@property (nonatomic) NSInteger revisionLevel;
@property (nonatomic) BeatRevisions* revisionTracking;
@property (nonatomic) BeatReview* review;

// Bakes current revisions into lines
- (void)bakeRevisions;
```

The delegate provides access to:
- **Revisions** — track additions/removals at different "generations" (colors)
- **Reviews** — annotate ranges with comments/notes for collaborative feedback
- **Baking** — permanently saving current revision state into `Line` objects before save

**Sources:** [Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h:139-150](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:764-783]()

---

### Plugin System Integration

```objc
@property (nonatomic, readonly) NSMutableDictionary<NSString*, BeatPlugin*>* runningPlugins;
@property (nonatomic, readonly) NSMutableArray* registeredPluginContainers;
@property (nonatomic) BeatPluginAgent* pluginAgent;
```

The protocol exposes the plugin system, allowing:
- **Plugin enumeration** — iterate through active plugins
- **Plugin containers** — UI views that host plugin interfaces
- **Plugin agent** — manages lifecycle, restoration, and communication

Plugins receive the delegate as their primary interface to the document, accessing text, parser data, and triggering actions through these methods.

**Sources:** [Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h:208-213]()

---

### Pagination Control

```objc
- (BeatPaginationManager*)pagination;
- (void)invalidatePreview;
- (void)invalidatePreviewAt:(NSInteger)index;
- (void)resetPreview;
```

The delegate provides pagination management methods that:
- Return the current `BeatPaginationManager` instance (which maintains a queue of pagination operations)
- Invalidate pagination starting at a specific index when content changes
- Force complete pagination rebuild

The `BeatLayoutManager` receives page break information from the pagination system through the delegate and draws page separators in the editor.

**Sources:** [Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h:251-307](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:503-541]()

---

### View Registration System

```mermaid
graph TB
    Delegate["BeatEditorDelegate"]
    
    subgraph "Registration Methods"
        RegEditorView["registerEditorView:<br/>id&lt;BeatEditorView&gt;"]
        RegOutlineView["registerSceneOutlineView:<br/>id&lt;BeatSceneOutlineView&gt;"]
        RegPaginationView["registerPaginationBoundView:<br/>id&lt;BeatPaginationBoundOutlineView&gt;"]
        RegSelectionObs["registerSelectionObserver:<br/>id&lt;BeatSelectionObserver&gt;"]
    end
    
    subgraph "Update Methods"
        UpdateViews["updateEditorViewsInBackground"]
        UpdateOutline["Updates via OutlineChanges"]
        PaginationFinished["paginationFinished:indices:pageBreaks:"]
        SelectionChanged["selectionDidChange:"]
    end
    
    Delegate --> RegEditorView
    Delegate --> RegOutlineView
    Delegate --> RegPaginationView
    Delegate --> RegSelectionObs
    
    RegEditorView -.triggers.-> UpdateViews
    RegOutlineView -.triggers.-> UpdateOutline
    RegPaginationView -.triggers.-> PaginationFinished
    RegSelectionObs -.triggers.-> SelectionChanged
    
    subgraph "Example Consumers"
        OutlineView["BeatOutlineView"]
        Timeline["BeatTimeline"]
        Cards["SceneCards"]
        PluginView["Plugin HTML Views"]
    end
    
    OutlineView -.registers via.-> RegOutlineView
    Timeline -.registers via.-> RegPaginationView
    Cards -.registers via.-> RegEditorView
    PluginView -.registers via.-> RegEditorView
```

Views register themselves with the document to receive automatic updates:

| Protocol | Update Trigger | Example Views |
|---|---|---|
| `BeatEditorView` | Background updates when content changes | Plugin containers, cards view |
| `BeatSceneOutlineView` | Outline structure changes (`OutlineChanges`) | Sidebar outline, index cards |
| `BeatPaginationBoundOutlineView` | Pagination completes | Timeline view (needs page counts) |
| `BeatSelectionObserver` | Selection/caret moves | Character input helpers, context menus |

**Sources:** [Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h:309-336](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController+RegisteredViewsAndObservers.h:12-18]()

---

## Cross-Platform Abstraction Mechanisms

### Type Aliases in BeatCompatibility.h

The protocol uses platform-neutral type names defined as preprocessor macros:

```objc
#if TARGET_OS_IOS
    #define BXTextView UITextView
    #define BXColor UIColor
    #define BXFont UIFont
    #define BXWindow UIWindow
#else
    #define BXTextView NSTextView
    #define BXColor NSColor
    #define BXFont NSFont
    #define BXWindow NSWindow
#endif
```

Methods like `getTextView` return `BXTextView`, which resolves to the appropriate class at compile time. This allows `BeatLayoutManager`, `BeatEditorFormatting`, and other shared components to work with both iOS and macOS without conditional compilation.

**Sources:** [Frameworks/BeatCore/BeatCore/BeatCompatibility.h:1-70]()

---

### Platform-Specific Optional Methods

The protocol uses `@optional` for methods that only make sense on one platform:

```objc
@optional
// macOS-only
- (bool)editorTabVisible;
- (NSPrintInfo*)printInfo;
- (id)document;

// iOS-only
- (void)renameDocumentTo:(NSString*)newName completion:(void(^)(NSError*))completion;
- (UIPrintInfo*)printInfo;
```

Callers check for method availability using `respondsToSelector:` before invoking platform-specific functionality.

**Sources:** [Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h:338-354]()

---

### Delegate Propagation Pattern

```mermaid
graph TD
    Document["Document / BeatDocumentViewController<br/>(implements BeatEditorDelegate)"]
    
    subgraph "Delegate Consumers"
        LayoutMgr["BeatLayoutManager<br/>initWithDelegate:"]
        Formatting["BeatEditorFormatting<br/>delegate property"]
        TextIO["BeatTextIO<br/>initWithDelegate:"]
        Parser["ContinuousFountainParser<br/>delegate property"]
        PluginAgent["BeatPluginAgent<br/>initWithDelegate:"]
    end
    
    Document -->|"passes self"| LayoutMgr
    Document -->|"passes self"| Formatting
    Document -->|"passes self"| TextIO
    Document -->|"passes self"| Parser
    Document -->|"passes self"| PluginAgent
    
    subgraph "Plugin Layer"
        Plugin["BeatPlugin instance"]
    end
    
    PluginAgent -->|"exposes to"| Plugin
    Plugin -.calls methods on.-> Document
```

The document controller creates instances of helper classes and passes itself as the delegate:

```objc
// From BeatDocumentBaseController or Document initialization
self.formatting = BeatEditorFormatting.new;
self.formatting.delegate = self;

self.parser = [[ContinuousFountainParser alloc] initWithString:text delegate:self];

self.textActions = [BeatTextIO.alloc initWithDelegate:self];

BeatLayoutManager* lm = [BeatLayoutManager.alloc initWithDelegate:self];
```

These helper classes then access document state and trigger actions by calling methods on the `id<BeatEditorDelegate>` they store.

**Sources:** [Beat/Document Controller/Document.m:419](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:250-489](), [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:77-84]()

---

## Usage Example: BeatLayoutManager Integration

`BeatLayoutManager` demonstrates typical delegate usage patterns:

```objc
// Initialization with delegate
- (instancetype)initWithDelegate:(id<BeatEditorDelegate>)editorDelegate {
    self = [super init];
    if (self) {
        _editorDelegate = editorDelegate;
        self.delegate = self;
    }
    return self;
}

// Accessing delegate properties during drawing
- (void)drawSceneNumberForLine:(Line*)line rect:(CGRect)rect inset:(CGSize)inset {
    // Check visibility flag
    if (!self.editorDelegate.showSceneNumberLabels) return;
    
    // Get fonts from delegate
    NSString* sceneNumber = line.sceneNumber;
    [sceneNumber drawAtPoint:rect.origin withAttributes:@{
        NSFontAttributeName: self.editorDelegate.fonts.regular,
        NSForegroundColorAttributeName: color,
        NSParagraphStyleAttributeName: self.sceneNumberStyle
    }];
}

// Using delegate for parser access
- (void)drawGlyphsForGlyphRange:(NSRange)glyphsToShow atPoint:(BXPoint)origin {
    // Query current line from parser via delegate
    Line* line = [self.editorDelegate.parser lineAtIndex:charRange.location];
    
    // Check delegate flags
    if (self.editorDelegate.hideFountainMarkup) {
        // Hide formatting characters
    }
}
```

**Sources:** [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:77-84](), [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:505-546](), [Frameworks/BeatCore/BeatCore/Editor/BeatLayoutManager.m:99-156]()

---

## Related Protocols and Interfaces

| Protocol/Class | Purpose | Relationship to BeatEditorDelegate |
|---|---|---|
| `BeatDocumentDelegate` | Basic document properties without editor access | Parent protocol, provides file info and parser |
| `BeatEditorView` | Views that update when content changes | Registered through delegate's registration methods |
| `BeatSceneOutlineView` | Views displaying outline structure | Registered for outline change notifications |
| `BeatSelectionObserver` | Objects tracking caret position | Registered for selection change events |
| `BeatTextIODelegate` | Delegate for text manipulation operations | Implemented by document, used by BeatTextIO |
| `BeatExportSettingDelegate` | Provides settings for export operations | Implemented by document base controller |

**Sources:** [Frameworks/BeatCore/BeatCore/BeatEditorDelegate.h:46-93]()

---

## Implementation Notes

### Categories for Organization

On macOS, the `Document` class uses Objective-C categories to organize its large protocol implementation:

- `Document+WindowManagement` — Window lifecycle, sizing, tab management
- `Document+ThemesAndAppearance` — Dark mode, theme loading, UI color updates
- `Document+Sidebar` — Sidebar state, tab switching
- `Document+TextEvents` — Text view delegate methods, input handling
- `Document+AdditionalActions` — Menu actions, plugin launching

This allows the massive protocol to be implemented across multiple files while maintaining a single `BeatEditorDelegate` conformance.

**Sources:** [Beat/Document Controller/Document.m:83-96]()

---

### Thread Safety Considerations

Several delegate properties have special thread-safe behavior:

```objc
// Returns cached value on background threads
- (NSString*)text {
    if (!NSThread.isMainThread) return self.attrTextCache.string;
    return self.textView.text;
}

// Returns last known scene on background threads
- (OutlineScene*)currentScene {
    if (!NSThread.isMainThread) return _currentScene;
    // ... calculate current scene
}
```

This allows background operations (like pagination) to safely access document state without blocking the main thread.

**Sources:** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:602-634](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:361-394]()

---

## Summary

`BeatEditorDelegate` is the primary abstraction that enables Beat's cross-platform architecture. By defining a comprehensive interface to document state, text manipulation, formatting, and UI controls, it allows core frameworks (BeatCore, BeatParsing, BeatPagination2, BeatPlugins) to operate identically on macOS and iOS. Platform-specific code is isolated in the `Document` and `BeatDocumentViewController` implementations, which provide the delegate interface while handling platform UI conventions.

---

# Page: BeatPagination2 Framework

# BeatPagination2 Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPageBreak.h
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPageBreak.m
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.h
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlockGroup.h
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlockGroup.m
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.h
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.m

</details>



The BeatPagination2 framework transforms a linear screenplay (represented as `Line` objects from BeatParsing) into paginated content suitable for preview, print, and PDF export. It handles complex screenplay formatting conventions including dialogue block continuations, dual dialogue splitting, and action paragraph breaking. The framework supports both static pagination (for export) and live pagination (for real-time editor preview with caching optimization).

For information about how parsed content is created from text, see [BeatParsing Framework](#2). For rendering paginated blocks as attributed strings or PDFs, see [BeatCore Framework](#3).

---

## Architecture Overview

The framework consists of five primary classes organized in a hierarchical structure:

```mermaid
graph TB
    BeatPaginationManager["BeatPaginationManager<br/>(Swift)"]
    BeatPagination["BeatPagination<br/>(Objc)"]
    BeatPaginationPage["BeatPaginationPage<br/>(Objc)"]
    BeatPaginationBlock["BeatPaginationBlock<br/>(Objc)"]
    BeatPaginationBlockGroup["BeatPaginationBlockGroup<br/>(Objc)"]
    BeatPageBreak["BeatPageBreak<br/>(Objc)"]
    
    BeatPaginationManager -->|"creates & manages"| BeatPagination
    BeatPagination -->|"creates"| BeatPaginationPage
    BeatPaginationPage -->|"contains"| BeatPaginationBlock
    BeatPagination -->|"groups blocks"| BeatPaginationBlockGroup
    BeatPaginationBlockGroup -->|"contains"| BeatPaginationBlock
    BeatPaginationPage -->|"has"| BeatPageBreak
    
    BeatPagination -->|"passes to delegate"| BeatPaginationManager
    
    Line["Line objects<br/>(from BeatParsing)"]
    BeatExportSettings["BeatExportSettings<br/>(paper size, styles)"]
    BeatStylesheet["BeatStylesheet<br/>(formatting rules)"]
    
    Line -->|"input"| BeatPagination
    BeatExportSettings -->|"configures"| BeatPagination
    BeatStylesheet -->|"defines layout"| BeatPagination
    
    style BeatPaginationManager fill:#f9f9f9
    style BeatPagination fill:#f9f9f9
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:1-448](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:1-992](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.h:1-149]()

### Core Classes

| Class | Responsibility | Key Properties |
|-------|---------------|----------------|
| `BeatPaginationManager` | Coordinates pagination operations, manages queue, provides public API | `finishedPagination`, `operationQueue`, `livePagination` |
| `BeatPagination` | Executes pagination algorithm, transforms lines into pages | `pages`, `lines`, `cachedPages`, `settings` |
| `BeatPaginationPage` | Represents a single page with blocks and metadata | `blocks`, `pageBreak`, `maxHeight`, `remainingSpace` |
| `BeatPaginationBlock` | Represents a content unit (paragraph, dialogue block) | `lines`, `height`, `dualDialogueContainer` |
| `BeatPaginationBlockGroup` | Temporary container for related blocks during pagination | `blocks`, `height` |
| `BeatPageBreak` | Contains page break position and reason for debugging | `element`, `index`, `reason` |

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:76-447](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.h:99-146](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.h:41-76](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:25-276]()

### Protocol-Based Architecture

The framework uses protocols to decouple dependencies and enable testability:

```mermaid
graph LR
    BeatPaginationDelegate["BeatPaginationDelegate<br/>protocol"]
    BeatPageDelegate["BeatPageDelegate<br/>protocol"]
    
    BeatPagination -->|"calls back"| BeatPaginationDelegate
    BeatPaginationBlock -->|"requests data from"| BeatPageDelegate
    BeatPaginationPage -->|"requests data from"| BeatPageDelegate
    
    BeatPaginationManager -.->|"implements"| BeatPaginationDelegate
    BeatPagination -.->|"implements"| BeatPageDelegate
    
    BeatPaginationDelegate -->|"provides"| BeatExportSettings
    BeatPaginationDelegate -->|"provides"| BeatRenderer
    
    BeatPageDelegate -->|"provides"| BeatStylesheet
    BeatPageDelegate -->|"provides"| BeatFontSet
    BeatPageDelegate -->|"creates"| MoreContd["MORE/CONT'D lines"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.h:51-97]()

---

## Pagination Process

The pagination engine follows a sequential algorithm that consumes lines from a queue and distributes them across pages:

```mermaid
flowchart TD
    Start["paginate()"]
    Start --> CheckCache{"livePagination &&<br/>cachedPages?"}
    
    CheckCache -->|"Yes"| FindSafe["findSafePageAndLineForPosition()"]
    FindSafe --> ReusePage["Reuse pages before<br/>safe point"]
    ReusePage --> SetStart["Set startIndex to<br/>safe line"]
    
    CheckCache -->|"No"| SetStart
    SetStart --> InitQueue["Initialize lineQueue<br/>from startIndex"]
    
    InitQueue --> LoopStart{"lineQueue.count > 0?"}
    
    LoopStart -->|"Yes"| GetLine["Get first line<br/>from queue"]
    GetLine --> CheckOmitted{"Omitted, empty,<br/>or invisible?"}
    CheckOmitted -->|"Yes"| RemoveLine["Remove from queue"]
    RemoveLine --> LoopStart
    
    CheckOmitted -->|"No"| CheckPageBreak{"type == pageBreak?"}
    CheckPageBreak -->|"Yes"| AddPage["addPage() with<br/>forced break"]
    AddPage --> LoopStart
    
    CheckPageBreak -->|"No"| CreateBlocks["blocksForLineAt(0)"]
    CreateBlocks --> AddBlocks["addBlocks()"]
    AddBlocks --> TryCached{"Can reuse<br/>cached pages?"}
    
    TryCached -->|"Yes"| UseCached["useCachedPaginationFrom()"]
    UseCached --> Finish
    
    TryCached -->|"No"| LoopStart
    
    LoopStart -->|"No"| Finish["paginationFinished()"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:299-446]()

### Line to Block Conversion

Lines are grouped into blocks based on their type and relationship to adjacent lines:

```mermaid
flowchart TD
    Start["blocksForLineAt(idx)"]
    Start --> GetLine["line = lineQueue[idx]"]
    
    GetLine --> CheckChar{"line.isAnyCharacter?"}
    CheckChar -->|"Yes"| DialogueBlock["dialogueBlockForLineAt(idx)"]
    DialogueBlock --> Return["Return array<br/>with dialogue block"]
    
    CheckChar -->|"No"| CheckType{"line.type"}
    
    CheckType -->|"heading, shot,<br/>section"| SwallowNext["Get following blocks<br/>recursively"]
    SwallowNext --> Combine["Combine current line<br/>with following blocks"]
    Combine --> Return
    
    CheckType -->|"lyrics,<br/>centered"| BuildPara["Build paragraph<br/>until type changes"]
    BuildPara --> Return
    
    CheckType -->|"action,<br/>other"| SingleBlock["Create single-line block"]
    SingleBlock --> Return
    
    Return --> Done["Return blocks array"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:539-611]()

### Dialogue Block Assembly

Dialogue blocks require special handling to capture character cues, dialogue lines, and parentheticals:

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:614-635]()

---

## Block System

### Block Types and Characteristics

Blocks encapsulate content that must be treated as a unit during pagination. The framework recognizes several block patterns:

| Block Type | Composition | Splitting Behavior |
|------------|-------------|-------------------|
| **Action Paragraph** | Multiple action lines | Split at line boundaries or mid-line by sentence |
| **Dialogue Block** | Character + (Parenthetical) + Dialogue lines | Split between dialogue lines, requires MORE/CONT'D |
| **Dual Dialogue** | Two dialogue blocks side-by-side | Split each column independently |
| **Heading Group** | Heading + following block(s) | Keep heading with at least part of next block |
| **Shot Group** | Shot + following block(s) | Keep shot with at least part of next block |
| **Section** | Section heading + following content | Keep section with at least part of content |

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:44-59](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:426-585]()

### Block Height Calculation

Block height is computed by measuring each line using `NSLayoutManager`:

```mermaid
flowchart LR
    Block["BeatPaginationBlock"]
    Block --> CheckCached{"lineHeights[uuid]<br/>cached?"}
    
    CheckCached -->|"Yes"| ReturnCached["Return cached value"]
    
    CheckCached -->|"No"| GetStyle["Get RenderStyle<br/>for line"]
    GetStyle --> CreatePara["Create NSParagraphStyle<br/>with indent, line height"]
    CreatePara --> CreateAttr["Create NSAttributedString<br/>with font, paragraph style"]
    CreateAttr --> Measure["Calculate height with<br/>containerWidth"]
    Measure --> AddMargin["Add top margin<br/>(if applicable)"]
    AddMargin --> Cache["Cache in<br/>lineHeights[uuid]"]
    Cache --> Return["Return height"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:96-178]()

The height calculation accounts for:
- Font family and size from `BeatFontSet`
- Paragraph indentation and line height from `BeatStylesheet`
- Container width based on paper size and element type
- Top margin for first element in block (unless overridden by `forcedMargin`)

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:128-177]()

### Dual Dialogue Blocks

Dual dialogue presents two dialogue blocks in parallel columns. The container block delegates height calculation to its left and right column sub-blocks:

```mermaid
graph TB
    Container["BeatPaginationBlock<br/>(dualDialogueContainer=true)"]
    
    Container --> Left["leftColumnBlock<br/>(dualDialogueElement=true)"]
    Container --> Right["rightColumnBlock<br/>(dualDialogueElement=true)"]
    
    Left --> LeftLines["Character<br/>Parenthetical<br/>Dialogue"]
    Right --> RightLines["Dual Character<br/>Dual Parenthetical<br/>Dual Dialogue"]
    
    Left --> LeftHeight["Calculate height"]
    Right --> RightHeight["Calculate height"]
    
    LeftHeight --> Max["max(leftHeight, rightHeight)"]
    RightHeight --> Max
    
    Max --> ContainerHeight["Container height"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:67-93](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:243-276]()

---

## Block Breaking Logic

When blocks don't fit on the current page, the framework applies type-specific splitting rules:

### Breaking Decision Tree

```mermaid
flowchart TD
    Start["Block doesn't fit<br/>in remainingSpace"]
    
    Start --> FindIndex["pageBreakIndexWithRemainingSpace()"]
    FindIndex --> CheckIndex{"pageBreakIndex<br/>found?"}
    
    CheckIndex -->|"No"| RollOver["Roll entire block<br/>to next page"]
    
    CheckIndex -->|"Yes"| CheckType{"Block type?"}
    
    CheckType -->|"Action, synopse,<br/>centered, lyrics"| SplitPara["splitParagraphWithRemainingSpace()"]
    
    CheckType -->|"Dialogue"| SplitDialogue["splitDialogueAt()"]
    
    CheckType -->|"Dual dialogue"| SplitDual["splitDualDialogueWithRemainingSpace()"]
    
    CheckType -->|"Other"| SplitAtIndex["Split at safe index"]
    
    SplitPara --> CreateBreak["Create BeatPageBreak<br/>with split position"]
    SplitDialogue --> CreateBreak
    SplitDual --> CreateBreak
    SplitAtIndex --> CreateBreak
    
    CreateBreak --> Return["Return [onThisPage,<br/>onNextPage,<br/>pageBreak]"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:337-378]()

### Paragraph Splitting

Action paragraphs can be split mid-paragraph based on the `BeatParagraphPaginationMode` setting:

| Mode | Behavior |
|------|----------|
| `BeatParagraphPaginationModeDefault` | Split freely at line boundaries |
| `BeatParagraphPaginationModeAvoid` | Keep paragraphs together unless larger than page |
| `BeatParagraphPaginationModeUnderFourLines` | Avoid splitting paragraphs with fewer than 4 lines |

The splitting algorithm uses `NSLayoutManager` to enumerate line fragments and determine the split position:

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:380-489](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:384-428]()

### Dialogue Block Splitting

Dialogue blocks follow strict screenplay conventions:

1. **Find split position**: Iterate through dialogue lines, calculating cumulative height
2. **Identify safe indices**: Parentheticals after character cue, dialogue lines
3. **Handle edge cases**:
   - Character cue longer than page → split character cue
   - Parenthetical longer than page → split parenthetical
   - Single dialogue line → split by sentence
4. **Add continuation markers**:
   - Append `(MORE)` to character cue on current page
   - Prepend `CHARACTER (CONT'D)` to next page

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:542-711]()

Example split result:
```
Page 1:
  EMMA
  I need to tell you something.
  (MORE)

Page 2:
  EMMA (CONT'D)
  Something important.
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:916-942]()

### Dual Dialogue Splitting

Dual dialogue splits each column independently, then determines the overall page break:

```mermaid
flowchart TD
    Start["splitDualDialogueWithRemainingSpace()"]
    
    Start --> GetColumns["leftBlock = left dialogue<br/>rightBlock = right dialogue"]
    
    GetColumns --> CheckLeft{"leftBlock.height ><br/>remainingSpace?"}
    CheckLeft -->|"Greater"| BreakLeft["Break left block"]
    CheckLeft -->|"Fits"| KeepLeft["Keep left on page"]
    
    BreakLeft --> LeftResult["leftResult = [onPage, onNext, break]"]
    KeepLeft --> LeftResult
    
    LeftResult --> CheckRight{"rightBlock.height ><br/>remainingSpace?"}
    CheckRight -->|"Greater"| BreakRight["Break right block"]
    CheckRight -->|"Fits"| KeepRight["Keep right on page"]
    
    BreakRight --> RightResult["rightResult = [onPage, onNext, break]"]
    KeepRight --> RightResult
    
    RightResult --> Combine["Combine results<br/>from both columns"]
    Combine --> Return["Return combined split"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:491-540]()

---

## Live Pagination and Caching

Live pagination optimizes performance during editing by reusing unchanged pages from previous operations:

### Caching Strategy

```mermaid
flowchart TD
    Start["Text changed at<br/>position X"]
    
    Start --> FindSafe["findSafePageAndLineForPosition(X)"]
    FindSafe --> SafeDesc["Returns [pageIndex, lineIndex]<br/>1 page before change"]
    
    SafeDesc --> Reuse["Reuse pages 0...pageIndex"]
    Reuse --> Clear["Clear current page<br/>until safe line"]
    Clear --> Paginate["Paginate from<br/>safe line forward"]
    
    Paginate --> CheckMatch{"Pages stabilized<br/>after change?"}
    
    CheckMatch -->|"Yes"| MatchUUID["Compare line UUIDs<br/>with cached pages"]
    MatchUUID --> Found{"Match found?"}
    
    Found -->|"Yes"| UseCached["useCachedPaginationFrom()<br/>reuse remaining pages"]
    Found -->|"No"| Continue["Continue paginating"]
    
    CheckMatch -->|"No"| Continue
    Continue --> CheckMatch
    
    UseCached --> Done["Pagination complete"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:304-356](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:739-765]()

### Finding Safe Pagination Points

A "safe" line is one that can serve as a starting point for pagination without affecting previous pages:

- Not mid-dialogue (must start at character cue)
- Not immediately after heading or shot (which "swallow" the next block)
- Not marked `unsafeForPageBreak` (e.g., `(MORE)`, `(CONT'D)` markers)

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.m:149-184]()

### UUID-Based Line Matching

The framework uses line UUIDs to match paginated lines with editor lines:

```mermaid
graph LR
    Parser["ContinuousFountainParser"]
    Parser --> UUIDMap["uuidsToLines<br/>NSMapTable<NSUUID*, Line*>"]
    
    UUIDMap --> Editor["Editor lines<br/>(mutable, current)"]
    
    PaginatedLine["Paginated line<br/>(snapshot, immutable)"]
    PaginatedLine --> UUID["line.uuid"]
    UUID --> Lookup["uuidsToLines[uuid]"]
    Lookup --> ActualLine["Actual editor line<br/>(current position)"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:767-783](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.m:329-365]()

This indirection is critical because:
- Paginated lines are snapshots with old positions
- Editor lines have current positions as text changes
- UUID lookup provides the current position for any paginated line

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.m:352-363]()

---

## Pagination Manager

`BeatPaginationManager` provides the primary public interface to the framework:

### Operation Queue

The manager serializes pagination operations to prevent race conditions:

```mermaid
sequenceDiagram
    participant Client
    participant Manager as BeatPaginationManager
    participant Queue as operationQueue
    participant Op1 as BeatPagination (op1)
    participant Op2 as BeatPagination (op2)
    
    Client->>Manager: newPagination()
    Manager->>Queue: Append op1
    Manager->>Op1: paginate()
    
    Client->>Manager: newPagination() (text changed again)
    Manager->>Queue: Append op2
    Manager->>Op1: canceled = true
    Note over Op1: Exits early
    
    Op1->>Manager: paginationFinished() (unsuccessful)
    Manager->>Queue: Remove op1
    Manager->>Op2: paginate()
    Op2->>Manager: paginationFinished() (success)
    Manager->>Queue: Remove op2
    Manager->>Client: delegate.paginationDidFinish()
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:143-180](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:238-261]()

### Public API

Key methods exposed to clients:

| Method | Purpose | Returns |
|--------|---------|---------|
| `newPagination(screenplay:settings:forEditor:changedRange:)` | Start pagination operation | `void` |
| `pages` | Get paginated pages | `[BeatPaginationPage]` |
| `numberOfPages` | Get page count | `Int` |
| `pageNumberAt(_:)` | Get page number at location | `Int` |
| `heightForScene(_:)` | Get relative scene height | `CGFloat` (0...1) |
| `heightForRange(_:_:)` | Get relative range height | `CGFloat` (0...1) |
| `lengthInEights` | Get document length in eights | `[Int, Int]` |

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:18-68]()

---

## Height and Page Number Queries

The framework provides methods to query properties of the paginated screenplay:

### Scene Height Calculation

Scene height is computed by accumulating block heights within the scene's range:

```mermaid
flowchart TD
    Start["heightForRange(range)"]
    Start --> FindPage["findPageIndexInRange(range)"]
    FindPage --> FindBlock["Find starting block<br/>in page"]
    
    FindBlock --> Init["height = 0<br/>hasBegunNewPage = false"]
    Init --> Iterate["Iterate blocks"]
    
    Iterate --> CheckRange{"block in range?"}
    CheckRange -->|"Yes"| CheckPageBreak{"Page break<br/>since last block?"}
    
    CheckPageBreak -->|"Yes"| AddRemaining["height += previousRemainingSpace"]
    CheckPageBreak -->|"No"| AddHeight["height += block.height"]
    
    AddRemaining --> AddHeight
    AddHeight --> CheckLast{"Last block<br/>on page?"}
    
    CheckLast -->|"Yes"| NoteRemaining["Mark remaining space<br/>for potential addition"]
    CheckLast -->|"No"| Iterate
    
    NoteRemaining --> Iterate
    
    CheckRange -->|"No"| Return["Return height"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:816-887]()

### Page Number Modes

The framework supports multiple page numbering conventions:

| Mode | Description | Starts Numbering |
|------|-------------|------------------|
| `BeatPageNumberingModeDefault` | Number all pages | Page 1 |
| `BeatPageNumberingModeFirstScene` | Start numbering at first scene heading | First page with heading |
| `BeatPageNumberingModeFirstPageBreak` | Start after first forced page break | Page after first page break |
| `BeatPageNumberingModeForcedOnly` | Only number pages with forced page numbers | Pages with `page: X` syntax |

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.h:37-42](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:152-168]()

---

## Integration Points

### Input: BeatParsing Framework

The pagination framework receives screenplay content as `Line` objects:

- Each `Line` has type, string content, position, and UUID
- Lines may be wrapped in `BeatScreenplay` container
- `BeatDocumentSettings` and `BeatExportSettings` configure pagination behavior

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:100-142]()

### Output: BeatRenderer

Pages can be rendered to `NSAttributedString` via `BeatRenderer` protocol:

```mermaid
graph LR
    Page["BeatPaginationPage"]
    Page --> GetAttr["attributedString property"]
    GetAttr --> CheckRenderer{"renderer != nil?"}
    
    CheckRenderer -->|"Yes"| RenderHeader["renderer.pageNumberBlockForPage()"]
    RenderHeader --> RenderBlocks["For each block:<br/>renderer.renderBlock()"]
    RenderBlocks --> Combine["Combine into<br/>NSAttributedString"]
    
    CheckRenderer -->|"No"| Empty["Return empty string"]
    
    Combine --> Cache["Cache in<br/>_renderedString"]
    Cache --> Return["Return result"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.m:70-106]()

### Editor Integration

For live pagination in the editor, the framework provides page breaks suitable for display:

```mermaid
graph TB
    Pagination["BeatPagination"]
    Pagination --> GetBreaks["editorPageBreaks()"]
    
    GetBreaks --> Iterate["For each page:"]
    Iterate --> Extract["pageBreak.element<br/>pageBreak.index"]
    Extract --> Position["Calculate position<br/>in editor text"]
    Position --> Create["Create dictionary entry:<br/>Line: [pageNumber, localIndex]"]
    
    Create --> Dict["Return<br/>NSValue: NSArray"]
    
    Dict --> LayoutMgr["BeatLayoutManager"]
    LayoutMgr --> Display["Display page break<br/>markers in editor"]
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:217-249]()

The `NSValue` key uses non-retained object references to avoid retain cycles between the layout manager and line objects.

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:243-245]()

---

## Performance Characteristics

### Time Complexity

| Operation | Complexity | Notes |
|-----------|-----------|-------|
| Full pagination | O(n) | Where n = number of lines |
| Live pagination (best case) | O(k) | Where k = lines after safe point |
| Live pagination (worst case) | O(n) | When change invalidates all pages |
| Height calculation per line | O(1) | With caching, O(m) without (m = line length) |
| Page lookup by position | O(p) | Where p = number of pages (typically < 200) |

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:358-446](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:96-104]()

### Timeout Protection

Pagination operations include timeout protection to prevent infinite loops:

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:469-475]()

If pagination takes longer than 5 seconds, the operation is canceled with `timedOut = true` and `canceled = true`.

---

## Common Usage Patterns

### Static Pagination for Export

```
// Create manager
BeatPaginationManager *manager = [[BeatPaginationManager alloc] 
    initWithSettings:exportSettings 
    delegate:nil 
    renderer:renderer 
    livePagination:NO];

// Paginate screenplay
[manager newPaginationWithScreenplay:screenplay];

// Access results
NSArray<BeatPaginationPage*> *pages = manager.pages;
NSInteger pageCount = manager.numberOfPages;
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:109-125]()

### Live Pagination for Editor

```
// Create manager with live pagination enabled
BeatPaginationManager *manager = [[BeatPaginationManager alloc]
    initWithDelegate:editorDelegate
    renderer:nil
    livePagination:YES];

// Update on text change
[manager newPaginationWithScreenplay:screenplay
    settings:settings
    forEditor:YES
    changedRange:editedRange];

// Query page numbers
NSInteger pageNum = [manager pageNumberAt:caretPosition];
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:105-107](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:192-197]()

---

**Sources:** All files listed above in their respective sections.

---

# Page: Pagination Engine

# Pagination Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPageBreak.h
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPageBreak.m
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.h
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlockGroup.h
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlockGroup.m
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.h
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.m

</details>



The pagination engine transforms a linear array of `Line` objects from the parsed screenplay into a collection of `BeatPaginationPage` objects containing `BeatPaginationBlock`s. This system handles both static pagination for export/print and live pagination during editing, with optimization strategies to reuse cached results when content changes.

For details on how blocks are broken across pages (dialogue splitting, action paragraph breaking, dual dialogue handling), see [Block Breaking and Content Splitting](#4.2). For information about the parsing system that provides input to pagination, see [ContinuousFountainParser](#2.1).

## Core Classes

The pagination system consists of several cooperating classes, each with specific responsibilities in transforming screenplay content into paginated output.

```mermaid
graph TB
    subgraph "Manager Layer"
        Manager["BeatPaginationManager<br/>(Swift)<br/>• Operation queue<br/>• Result caching<br/>• Delegate coordination"]
    end
    
    subgraph "Operation Layer"
        Pagination["BeatPagination<br/>(Objective-C)<br/>• Main pagination logic<br/>• Line processing<br/>• Block creation"]
        Delegate["BeatPaginationDelegate<br/>(Protocol)<br/>• Settings provider<br/>• Renderer access<br/>• Completion callback"]
    end
    
    subgraph "Data Structures"
        Page["BeatPaginationPage<br/>• Block container<br/>• Height tracking<br/>• Range representation"]
        Block["BeatPaginationBlock<br/>• Line groups<br/>• Height calculation<br/>• Split logic"]
        BlockGroup["BeatPaginationBlockGroup<br/>• Multi-block handling<br/>• Group breaking"]
        PageBreak["BeatPageBreak<br/>• Position tracking<br/>• Editor integration"]
    end
    
    subgraph "Input"
        Screenplay["BeatScreenplay<br/>• Lines array<br/>• Title page content"]
        Settings["BeatExportSettings<br/>• Paper size<br/>• Margins<br/>• Print options"]
        Stylesheet["BeatStylesheet<br/>• Element styles<br/>• Line heights<br/>• Indents"]
    end
    
    Manager --> Pagination
    Pagination --> Delegate
    Manager -.implements.-> Delegate
    
    Pagination --> Page
    Page --> Block
    Pagination --> BlockGroup
    BlockGroup --> Block
    Page --> PageBreak
    
    Screenplay --> Pagination
    Settings --> Pagination
    Stylesheet --> Pagination
    
    style Manager fill:#f9f9f9
    style Pagination fill:#f9f9f9
    style Page fill:#f9f9f9
    style Block fill:#f9f9f9
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.h:99-146](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:76-126](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.h:41-76](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:25-59]()

### BeatPagination

The core pagination operation class (`BeatPagination`) orchestrates the transformation process. It maintains:

| Property | Type | Purpose |
|----------|------|---------|
| `pages` | `NSMutableArray<BeatPaginationPage*>*` | Accumulated pages during operation |
| `lineQueue` | `NSMutableArray<Line*>*` | Remaining lines to process |
| `currentPage` | `BeatPaginationPage*` | The active page accepting blocks |
| `cachedPages` | `NSArray<BeatPaginationPage*>*` | Reusable pages from previous run |
| `settings` | `BeatExportSettings*` | Paper size, margins, options |
| `livePagination` | `bool` | Whether to attempt cache reuse |
| `changedRange` | `NSRange` | Location of last edit (for caching) |

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:50-88]()

### BeatPaginationManager

The manager (`BeatPaginationManager`) provides a higher-level interface, handling operation queuing and result management:

```mermaid
graph LR
    subgraph "Manager State"
        Queue["operationQueue<br/>Array of BeatPagination"]
        Finished["finishedPagination<br/>Latest completed"]
        Obsolete["obsoletePaginations<br/>Older results"]
    end
    
    subgraph "External Interface"
        NewPag["newPagination()"]
        Cancel["cancelAllOperations()"]
        Results["pages / lengthInEights / heightForScene()"]
    end
    
    NewPag --> Queue
    Cancel --> Queue
    Queue --> Finished
    Finished --> Results
    
    style Queue fill:#f9f9f9
    style Finished fill:#f9f9f9
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:76-138]()

The manager implements `BeatPaginationDelegate` protocol to receive completion notifications and implements `BeatPaginationManagerExports` for JavaScript plugin access.

## Pagination Workflow

### Operation Initialization

Pagination operations are created through factory methods that configure the operation based on context:

```mermaid
flowchart TD
    Start["Client Requests Pagination"]
    
    Factory1["BeatPagination.newPaginationWithScreenplay<br/>delegate:cachedPages:livePagination:changedRange:"]
    Factory2["BeatPagination.newPaginationWithLines<br/>delegate:"]
    
    Init["initWithDelegate:lines:titlePage:settings:<br/>livePagination:changedRange:cachedPages:"]
    
    Setup1["Transfer cached page ownership"]
    Setup2["Initialize fonts from stylesheet"]
    Setup3["Create empty pages array"]
    Setup4["Set renderer if available"]
    
    Ready["Operation Ready"]
    
    Start --> Factory1
    Start --> Factory2
    Factory1 --> Init
    Factory2 --> Init
    
    Init --> Setup1
    Setup1 --> Setup2
    Setup2 --> Setup3
    Setup3 --> Setup4
    Setup4 --> Ready
    
    style Init fill:#f9f9f9
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:95-142]()

### Main Pagination Loop

The `paginate` method ([Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:299-349]()) orchestrates the entire process:

1. **Find safe restart point** (live pagination only): [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:308-337]()
2. **Begin pagination from index**: [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:358-446]()
3. **Process line queue**: [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:370-438]()
4. **Update page numbers**: [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:152-168]()
5. **Calculate scene heights**: [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:173-188]()
6. **Notify delegate**: [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:212]()

```mermaid
flowchart TD
    Start["paginate()"]
    
    LiveCheck{"livePagination &&<br/>cachedPages exist?"}
    FindSafe["findSafePageAndLineForPosition:<br/>changedRange.location"]
    ReusePage["Reuse pages[0...pageIndex]<br/>Clear currentPage until safeLine"]
    
    StartIdx["startIndex = 0<br/>Create new currentPage"]
    
    PaginateFrom["paginateFromIndex:startIndex"]
    
    QueueLoop{"lineQueue.count > 0"}
    ProcessLine["Get line = lineQueue[0]"]
    
    SkipCheck{"Omitted / invisible /<br/>empty / titlePage?"}
    RemoveSkip["Remove from queue"]
    
    PageBreakCheck{"line.type == pageBreak?"}
    AddPageBreak["addPage with forced break"]
    
    BeginsPageCheck{"style.beginsPage?"}
    
    CreateBlocks["blocksForLineAt:0"]
    AddBlocks["addBlocks:blocks"]
    
    TryCached{"Can use cached<br/>pagination?"}
    UseCached["useCachedPaginationFrom"]
    
    FinishPag["paginationFinished"]
    
    Start --> LiveCheck
    LiveCheck -->|Yes| FindSafe
    FindSafe --> ReusePage
    ReusePage --> PaginateFrom
    
    LiveCheck -->|No| StartIdx
    StartIdx --> PaginateFrom
    
    PaginateFrom --> QueueLoop
    QueueLoop -->|Yes| ProcessLine
    ProcessLine --> SkipCheck
    
    SkipCheck -->|Yes| RemoveSkip
    RemoveSkip --> QueueLoop
    
    SkipCheck -->|No| PageBreakCheck
    PageBreakCheck -->|Yes| AddPageBreak
    AddPageBreak --> QueueLoop
    
    PageBreakCheck -->|No| BeginsPageCheck
    BeginsPageCheck -->|Yes| AddPageBreak
    
    BeginsPageCheck -->|No| TryCached
    TryCached -->|Yes| UseCached
    UseCached --> FinishPag
    
    TryCached -->|No| CreateBlocks
    CreateBlocks --> AddBlocks
    AddBlocks --> QueueLoop
    
    QueueLoop -->|No| FinishPag
    
    style PaginateFrom fill:#f9f9f9
    style AddBlocks fill:#f9f9f9
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:299-446]()

### Block Creation

The `blocksForLineAt:` method ([Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:539-611]()) groups related lines into blocks. Different line types produce different block structures:

| Line Type | Block Strategy | Method |
|-----------|----------------|--------|
| Character | Full dialogue block | `dialogueBlockForLineAt:` |
| Heading | Heading + following block | Recursive `blocksForLineAt:` |
| Shot | Shot + following block | Recursive `blocksForLineAt:` |
| Section | Section + following block | Recursive `blocksForLineAt:` |
| Action/Centered/Lyrics | Collect consecutive same-type lines | Loop until type changes |
| Other | Single-line block | Return immediately |

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:539-611](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:614-635]()

### Block Addition and Page Overflow

The `addBlocks:` method ([Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:464-529]()) determines whether blocks fit on the current page:

```mermaid
flowchart TD
    Start["addBlocks:blocks"]
    
    CreateBlocks["Create BeatPaginationBlock<br/>for each line array"]
    
    CreateGroup["BeatPaginationBlockGroup<br/>withBlocks:delegate:"]
    
    FitCheck{"currentPage.remainingSpace<br/>+ lineHeight*0.2<br/>>= group.height?"}
    
    AddAll["Add all blocks to currentPage"]
    Done["Return"]
    
    TinySpace{"remainingSpace < lineHeight<br/>OR leaving 1 line?"}
    
    RollOver["addPage toQueue:group.lines<br/>pageBreak: 'Nothing fit'"]
    
    BreakGroup["group.breakGroupWithRemainingSpace"]
    AddSplit["addPage split[0]<br/>toQueue:split[1]<br/>pageBreak:split[2]"]
    
    Start --> CreateBlocks
    CreateBlocks --> CreateGroup
    CreateGroup --> FitCheck
    
    FitCheck -->|Yes| AddAll
    AddAll --> Done
    
    FitCheck -->|No| TinySpace
    TinySpace -->|Yes| RollOver
    RollOver --> Done
    
    TinySpace -->|No| BreakGroup
    BreakGroup --> AddSplit
    AddSplit --> Done
    
    style BreakGroup fill:#f9f9f9
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:464-529]()

## Live Pagination and Caching

Live pagination optimizes editing performance by reusing unchanged pages from previous operations. The caching strategy consists of finding a "safe" page before the edit location and resuming pagination from there.

### Safe Page Detection

The `findSafePageAndLineForPosition:pages:` method ([Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:739-765]()) locates a restart point:

```mermaid
flowchart TD
    Start["findSafePageAndLineForPosition:position<br/>pages:cachedPages"]
    
    FindPageIdx["findPageIndexAt:position<br/>in cachedPages"]
    
    NotFound{"pageIndex == NSNotFound?"}
    Return00["Return [0, 0]"]
    
    IterBack["Iterate backwards from pageIndex"]
    
    GetPage["page = cachedPages[pageIndex]"]
    FindLineIdx["page.indexForLineAtPosition:position"]
    
    FindSafe["page.findSafeLineFromIndex:lineIdx"]
    
    SafeCheck{"safeIndex == NSNotFound<br/>OR safeIndex == 0?"}
    
    PrevPage["pageIndex -= 1"]
    Continue["Continue backward"]
    
    ReturnIdx["Return [pageIndex, safeIndex]"]
    
    Start --> FindPageIdx
    FindPageIdx --> NotFound
    NotFound -->|Yes| Return00
    
    NotFound -->|No| IterBack
    IterBack --> GetPage
    GetPage --> FindLineIdx
    FindLineIdx --> FindSafe
    
    FindSafe --> SafeCheck
    SafeCheck -->|Yes| PrevPage
    PrevPage --> Continue
    Continue --> GetPage
    
    SafeCheck -->|No| ReturnIdx
    
    style FindSafe fill:#f9f9f9
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:739-765]()

The `findSafeLineFromIndex:` method ([Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.m:149-184]()) ensures pagination doesn't restart mid-dialogue or at unsafe line types:

- Cannot restart on dialogue/dual dialogue lines (must restart at character cue)
- Cannot restart on lines marked `unsafeForPageBreak` (like `(MORE)`)
- Backs up before headings/shots that affect pagination

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.m:149-184]()

### Cache Matching During Pagination

While paginating, the system attempts to match cached pages by comparing line UUIDs ([Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:378-386]()):

```mermaid
sequenceDiagram
    participant Loop as Pagination Loop
    participant Check as Cache Check
    participant Pages as Cached Pages
    participant Queue as Line Queue
    
    Loop->>Check: Current page is 2+ pages after restart
    Check->>Check: currentPage.blocks.count == 0
    Check->>Check: line.position > changedRange end
    
    Check->>Pages: Get firstLine from cachedPages[pages.count]
    Check->>Queue: Get current line
    
    Check->>Check: Compare line.uuid with firstLine.uuid
    
    alt UUIDs match
        Check->>Loop: useCachedPaginationFrom:pages.count
        Loop->>Loop: Add remaining cached pages
        Loop->>Loop: Return true (done)
    else UUIDs don't match
        Check->>Loop: Continue pagination normally
    end
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:378-386]()

## Height Calculation

### Block Height Calculation

Each `BeatPaginationBlock` calculates its height by summing line heights. The calculation uses `NSLayoutManager` to determine how many line fragments the text produces with the given width and paragraph style.

```mermaid
flowchart TD
    Start["BeatPaginationBlock height"]
    
    CachedCheck{"calculatedHeight > 0?"}
    ReturnCached["Return calculatedHeight"]
    
    DualCheck{"dualDialogueContainer?"}
    
    GetColumns["leftColumnBlock.height<br/>rightColumnBlock.height"]
    ReturnMax["Return max(left, right)"]
    
    LoopLines["For each line in block"]
    
    InvisibleCheck{"line.isInvisible &&<br/>not in additionalTypes?"}
    Skip["Skip line"]
    
    CalcLine["heightForLine:line"]
    SumHeight["height += lineHeight"]
    
    Cache["calculatedHeight = height"]
    ReturnHeight["Return height"]
    
    Start --> CachedCheck
    CachedCheck -->|Yes| ReturnCached
    
    CachedCheck -->|No| DualCheck
    DualCheck -->|Yes| GetColumns
    GetColumns --> ReturnMax
    
    DualCheck -->|No| LoopLines
    LoopLines --> InvisibleCheck
    InvisibleCheck -->|Yes| Skip
    Skip --> LoopLines
    
    InvisibleCheck -->|No| CalcLine
    CalcLine --> SumHeight
    SumHeight --> LoopLines
    
    LoopLines -->|Done| Cache
    Cache --> ReturnHeight
    
    style CalcLine fill:#f9f9f9
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:67-93]()

### Line Height Calculation

The `heightForLine:` method ([Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:96-178]()) is the core height calculator:

1. **Check cache**: Line heights are cached by UUID [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:98-104]()
2. **Get render style**: From stylesheet [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:131]()
3. **Create paragraph style**: With line height and indents [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:140-146]()
4. **Get font**: From delegate's font set [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:150-154]()
5. **Strip formatting**: Get plain text [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:156]()
6. **Create attributed string**: With font and paragraph style [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:158-161]()
7. **Calculate height**: Using `heightWithContainerWidth:` extension method [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:169]()
8. **Add top margin**: For first line in block [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:172-174]()
9. **Cache result**: Store by line UUID [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:176]()

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:96-178]()

### Scene Height Calculation

The pagination tracks scene heights for reporting and analysis ([Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:173-188]()):

```mermaid
flowchart TD
    Start["updateHeights during paginationFinished"]
    
    InitScene["currentScene = nil"]
    CreateDict["heights = NSMutableDictionary"]
    
    IterPages["For each page in pages"]
    IterLines["For each line in page.lines"]
    
    HeadingCheck{"line.type == heading?"}
    
    FirstScene{"currentScene == nil?"}
    SetCurrent["currentScene = line"]
    
    CalcHeight["height = heightForRange<br/>currentScene.position to line.position"]
    Store["heights[currentScene.uuidString] = height"]
    UpdateCurrent["currentScene = line"]
    
    Done["sceneHeights = heights"]
    
    Start --> InitScene
    InitScene --> CreateDict
    CreateDict --> IterPages
    IterPages --> IterLines
    
    IterLines --> HeadingCheck
    HeadingCheck -->|No| IterLines
    
    HeadingCheck -->|Yes| FirstScene
    FirstScene -->|Yes| SetCurrent
    SetCurrent --> IterLines
    
    FirstScene -->|No| CalcHeight
    CalcHeight --> Store
    Store --> UpdateCurrent
    UpdateCurrent --> IterLines
    
    IterLines -->|Done| Done
    
    style CalcHeight fill:#f9f9f9
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:173-188](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:816-887]()

## Page Breaks for Editor Integration

### BeatPageBreak Structure

The `BeatPageBreak` class ([Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPageBreak.m:1-66]()) tracks where pages break in the editor:

| Property | Type | Purpose |
|----------|------|---------|
| `element` | `Line*` | The line where break occurs |
| `index` | `NSInteger` | Character index within line |
| `y` | `CGFloat` | Vertical position (legacy) |
| `lineHeight` | `CGFloat` | Line height for rendering |
| `reason` | `NSString*` | Debug description |

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPageBreak.h:23-37]()

### Editor Page Break Conversion

The `editorPageBreaks` method ([Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:217-249]()) converts pagination results into a format usable by `BeatLayoutManager`:

```mermaid
flowchart TD
    Start["editorPageBreaks"]
    
    CreateDict["pageBreaks = NSMutableDictionary"]
    
    IterPages["For each page in pages"]
    GetBreak["pageBreak = page.pageBreak"]
    
    CalcPos["position = pageBreak.element.position<br/>+ pageBreak.index"]
    
    EndCheck{"index == -1 OR<br/>index == element.length?"}
    
    AfterLine["position = element.position<br/>+ element.length + 1"]
    
    ClampRange{"position > textLength?"}
    Clamp["position = textLength"]
    
    CalcLocal["localIndex = position<br/>- element.position"]
    
    CreateKey["key = NSValue<br/>valueWithNonretainedObject:element"]
    
    StoreBreak["pageBreaks[key] =<br/>[pageNumber, localIndex]"]
    
    Return["Return pageBreaks"]
    
    Start --> CreateDict
    CreateDict --> IterPages
    IterPages --> GetBreak
    GetBreak --> CalcPos
    
    CalcPos --> EndCheck
    EndCheck -->|Yes| AfterLine
    EndCheck -->|No| ClampRange
    
    AfterLine --> ClampRange
    ClampRange -->|Yes| Clamp
    ClampRange -->|No| CalcLocal
    Clamp --> CalcLocal
    
    CalcLocal --> CreateKey
    CreateKey --> StoreBreak
    StoreBreak --> IterPages
    
    IterPages -->|Done| Return
    
    style StoreBreak fill:#f9f9f9
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:217-249]()

The dictionary format is `{ NSValue(Line*): [NSNumber(pageNumber), NSNumber(localIndex)] }`, where:
- The key is a non-retained pointer to the `Line` object wrapped in `NSValue`
- The first array element is the page number to display
- The second array element is the character index within the line where the break marker should appear

## Manager Operation Queue

The `BeatPaginationManager` queues operations to prevent race conditions and ensure orderly completion.

### Operation Lifecycle

```mermaid
sequenceDiagram
    participant Client
    participant Manager as BeatPaginationManager
    participant Queue as operationQueue
    participant Op1 as BeatPagination 1
    participant Op2 as BeatPagination 2
    
    Client->>Manager: newPagination(screenplay)
    Manager->>Op1: Create operation
    Manager->>Manager: cancelAllOperations()
    Manager->>Queue: append(Op1)
    
    alt Queue was empty
        Manager->>Op1: paginate()
        Op1->>Op1: Process lines...
    end
    
    Client->>Manager: newPagination(screenplay) [edit made]
    Manager->>Op2: Create operation
    Manager->>Manager: cancelAllOperations()
    Note over Op1: Op1.canceled = true
    Manager->>Queue: append(Op2)
    
    Op1->>Op1: Check canceled flag
    Op1->>Op1: Return early
    
    Op1->>Manager: paginationFinished(Op1)
    Manager->>Queue: Remove Op1
    Manager->>Op2: paginate()
    
    Op2->>Op2: Process lines...
    Op2->>Manager: paginationFinished(Op2)
    Manager->>Queue: Remove Op2
    Manager->>Manager: finishedPagination = Op2
    Manager->>Client: paginationDidFinish(Op2)
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:143-180](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:238-261]()

### Cancellation Mechanism

The `cancelAllOperations` method ([Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:164-179]()) both cancels running operations and removes dormant ones:

```swift
func cancelAllOperations() {
    var i = 0
    while i < operationQueue.count {
        let operation = operationQueue[i]
        operation.canceled = true
        
        // This is a dormant operation left behind for some reason. Remove it from queue.
        if !operation.running {
            operationQueue.remove(at: i)
        } else {
            i += 1
        }
    }
}
```

The pagination loop checks the `canceled` flag at multiple points ([Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:372](), [434](), [467](), [639]()) to exit early when canceled.

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:164-179](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:299-446]()

## Page Number Assignment

Page numbering respects user preferences and forced page numbers. The `updatePageNumber:numberingBegan:page:pageNumber:` method ([Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:152-168]()) handles several modes:

| Mode | Constant | Behavior |
|------|----------|----------|
| Default | `BeatPageNumberingModeDefault` | Number all pages sequentially |
| First Scene | `BeatPageNumberingModeFirstScene` | Begin numbering at first page with scene heading |
| First Page Break | `BeatPageNumberingModeFirstPageBreak` | Begin numbering after first forced page break |
| Forced Only | `BeatPageNumberingModeForcedOnly` | Only show explicitly forced page numbers |

Additionally, lines with `forcedPageNumber` property override automatic numbering ([Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.m:55-65]()).

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:152-168](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.h:37-42](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.m:55-65]()

## Timeout Protection

To prevent infinite loops from malformed content or bugs, pagination includes timeout protection ([Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:470-475]()):

```objective-c
// Avoid infinite loops here
if ([NSDate.new timeIntervalSinceDate:_startTime] > 5.0) {
    NSLog(@"WARNING: Pagination timed out (%f)", [NSDate.new timeIntervalSinceDate:_startTime]);
    self.timedOut = true;
    self.canceled = true;
    return;
}
```

If pagination runs for more than 5 seconds, it sets both `timedOut` and `canceled` flags, causing the operation to terminate with `success = false`.

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:470-475]()

---

# Page: Block Breaking and Content Splitting

# Block Breaking and Content Splitting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPageBreak.h
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPageBreak.m
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.h
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlockGroup.h
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlockGroup.m
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.h
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.m

</details>



This document describes the complex logic used by the BeatPagination2 framework to break screenplay content across pages while respecting industry-standard screenplay formatting conventions. For an overview of the pagination engine that orchestrates this process, see [Pagination Engine](#4.1).

**Scope**: This page covers the algorithms and rules for splitting `BeatPaginationBlock` objects when they don't fit on a single page, including dialogue block handling with `(MORE)` and `(CONT'D)` markers, action paragraph splitting, and dual dialogue column management.

---

## Overview

When a block of content doesn't fit in the remaining space on a page, the pagination system must intelligently split it. Screenplay formatting has strict conventions about what can and cannot be split, and where page breaks can occur. The system implements these rules through a hierarchy of splitting methods that handle different content types.

```mermaid
flowchart TD
    addBlocks["addBlocks:"]
    createBlockGroup["Create BeatPaginationBlockGroup"]
    checkFit{"Group fits<br/>on page?"}
    addToPage["Add all blocks<br/>to current page"]
    findOffender["Find offending block<br/>that doesn't fit"]
    breakGroup["breakGroupWithRemainingSpace:"]
    determineType{"Block type?"}
    splitDialogue["splitDialogueAt:remainingSpace:"]
    splitParagraph["splitParagraphWithRemainingSpace:"]
    splitDual["splitDualDialogueWithRemainingSpace:"]
    splitMultiLine["Split at safe index"]
    addPage["addPage:toQueue:pageBreak:<br/>Create new page"]
    
    addBlocks --> createBlockGroup
    createBlockGroup --> checkFit
    checkFit -->|Yes| addToPage
    checkFit -->|No| findOffender
    findOffender --> breakGroup
    breakGroup --> determineType
    determineType -->|Dialogue| splitDialogue
    determineType -->|Action/Synopse| splitParagraph
    determineType -->|Dual Dialogue| splitDual
    determineType -->|Centered/Lyrics| splitMultiLine
    splitDialogue --> addPage
    splitParagraph --> addPage
    splitDual --> addPage
    splitMultiLine --> addPage
```

**Sources**: [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:464-529](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:337-378]()

---

## Block Types and Creation

Before content can be broken, it must be organized into blocks. A block represents a unit that should be handled as one during pagination.

### Block Creation Logic

| Block Type | Components | Can Split? |
|------------|-----------|------------|
| **Action Paragraph** | Contiguous action lines | Yes (by line or word) |
| **Dialogue Block** | Character cue + parentheticals + dialogue | Yes (with MORE/CONT'D) |
| **Dual Dialogue Block** | Two dialogue blocks side-by-side | Yes (each column independently) |
| **Heading + Content** | Scene heading + following block | No (kept together) |
| **Centered/Lyrics** | Multiple centered or lyric lines | Limited (at line breaks) |
| **Transition** | Single line | No |

```mermaid
flowchart LR
    blocksForLineAt["blocksForLineAt:"]
    checkType{"Line type?"}
    dialogueBlock["dialogueBlockForLineAt:<br/>Character + Parentheticals + Dialogue"]
    headingBlock["Heading + next block<br/>(recursive call)"]
    singleLine["Single line block"]
    actionParagraph["Contiguous action lines"]
    
    blocksForLineAt --> checkType
    checkType -->|"character"| dialogueBlock
    checkType -->|"heading/shot/section"| headingBlock
    checkType -->|"action/centered/lyrics"| actionParagraph
    checkType -->|"transition/other"| singleLine
```

**Sources**: [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:539-611](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:614-635]()

---

## Breaking Algorithm Flow

The breaking process follows a consistent pattern across all block types, returning a standard array format.

### Standard Return Format

All block-breaking methods return: `@[onThisPage, onNextPage, pageBreak]`

- `onThisPage`: Array of `Line` objects remaining on current page
- `onNextPage`: Array of `Line` objects moving to next page  
- `pageBreak`: `BeatPageBreak` object with position and metadata

```mermaid
flowchart TD
    breakBlock["breakBlockWithRemainingSpace:"]
    isDual{"Dual dialogue<br/>container?"}
    splitDual["splitDualDialogueWithRemainingSpace:"]
    findBreakIndex["pageBreakIndexWithRemainingSpace:<br/>Find safe split point"]
    findSpiller["findSpillerAt:<br/>Find line that doesn't fit"]
    checkSpillerType{"Spiller type?"}
    
    breakBlock --> isDual
    isDual -->|Yes| splitDual
    isDual -->|No| findBreakIndex
    findBreakIndex --> findSpiller
    findSpiller --> checkSpillerType
    
    checkSpillerType -->|"action/synopse/section/centered/lyrics/transition"| splitParagraph["splitParagraphWithRemainingSpace:"]
    checkSpillerType -->|"dialogue/dualDialogue"| splitDialogueMethod["splitDialogueAt:remainingSpace:"]
    checkSpillerType -->|"other with safe index"| splitAtIndex["Split at pageBreakIndex"]
    checkSpillerType -->|"no safe index"| rollToNext["Roll entire block to next page"]
    
    splitParagraph --> return["Return [thisPage, nextPage, pageBreak]"]
    splitDialogueMethod --> return
    splitAtIndex --> return
    rollToNext --> return
```

**Sources**: [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:337-378](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:320-332]()

---

## Action Paragraph Breaking

Action paragraphs can be split at line boundaries or even mid-line when necessary. The system respects user preferences for paragraph pagination behavior.

### Pagination Modes

The `BeatParagraphPaginationMode` enum controls breaking behavior:

```objective-c
typedef NS_ENUM(NSInteger, BeatParagraphPaginationMode) {
    BeatParagraphPaginationModeDefault = 0,      // Split freely
    BeatParagraphPaginationModeAvoid,            // Avoid orphans
    BeatParagraphPaginationModeUnderFourLines    // Only split if > 4 lines
};
```

### Line-Level Splitting

When splitting action paragraphs, the system uses `NSLayoutManager` to determine exact line breaks within the text:

1. Create layout manager with proper paragraph styles
2. Enumerate line fragments to count lines that fit
3. Calculate character position where break occurs
4. Split the `Line` object at that position using `splitAndFormatToFountainAt:`

```mermaid
flowchart TD
    splitParagraph["splitParagraphWithRemainingSpace:"]
    checkMode{"Pagination mode"}
    checkHeight{"Block height ><br/>max page height?"}
    forceBreak["Force break even<br/>in avoid mode"]
    
    splitParagraph --> checkMode
    checkMode -->|"Default"| calculateBreak
    checkMode -->|"Avoid/UnderFourLines"| checkHeight
    checkHeight -->|"Too large"| forceBreak
    checkHeight -->|"Fits next page"| rollToNext["Roll to next page<br/>BeatPageBreak at index 0"]
    forceBreak --> calculateBreak
    
    calculateBreak["getOverflowLength:<br/>Calculate line breaks<br/>using NSLayoutManager"]
    enumerateFragments["Enumerate line fragments<br/>Count lines that fit"]
    splitLine["splitAndFormatToFountainAt:<br/>Split Line object"]
    createBreak["Create BeatPageBreak<br/>with visible index"]
    
    calculateBreak --> enumerateFragments
    enumerateFragments --> splitLine
    splitLine --> createBreak
```

**Sources**: [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:380-489](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:384-407]()

---

## Dialogue Block Breaking

Dialogue blocks require special handling to maintain screenplay conventions. A dialogue block consists of:

- Character cue (e.g., `JANE`)
- Optional parenthetical(s)
- One or more dialogue lines
- Potentially dual dialogue on the right

### Safe Break Points

Not all positions within a dialogue block are valid page break locations:

```mermaid
graph TD
    subgraph "Dialogue Block Structure"
        cue["Character Cue<br/>(unsafe - line 0)"]
        paren1["Parenthetical<br/>(unsafe if line 1)"]
        dialogue1["Dialogue line 1<br/>(safe if i > 1)"]
        paren2["Parenthetical<br/>(safe)"]
        dialogue2["Dialogue line 2<br/>(safe)"]
        dialogue3["Dialogue line 3<br/>(safe)"]
    end
    
    cue --> paren1
    paren1 --> dialogue1
    dialogue1 --> paren2
    paren2 --> dialogue2
    dialogue2 --> dialogue3
```

The `possiblePageBreakIndicesForDialogueBlock` method returns an `NSIndexSet` of valid split positions:

- Index 0 is always safe (rolls entire block to next page)
- Parentheticals after index 1 (not immediately after character cue)
- Any dialogue line
- Dual dialogue character cues (if not first element)

**Sources**: [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:302-317]()

### Dialogue Splitting Process

When a dialogue block must be split:

```mermaid
flowchart TD
    splitDialogue["splitDialogueAt:spiller<br/>remainingSpace:"]
    findSafe["possiblePageBreakIndicesForDialogueBlock:<br/>Get safe indices"]
    iterate["Iterate through lines<br/>calculating cumulative height"]
    checkFit{"Line fits<br/>remaining space?"}
    addSafe["Add to safeLines array"]
    spillerType{"Spiller type?"}
    
    splitDialogue --> findSafe
    findSafe --> iterate
    iterate --> checkFit
    checkFit -->|Yes| addSafe
    checkFit -->|No| spillerType
    addSafe --> iterate
    
    spillerType -->|"dualDialogueCharacter"| setCutoff["Set cutoff at index"]
    spillerType -->|"parenthetical (safe)"| setCutoff
    spillerType -->|"parenthetical (unsafe)"| rollBlock["Roll entire block"]
    spillerType -->|"dialogue line"| trySplitLine["Try splitDialogueLine:<br/>Break into sentences"]
    
    setCutoff --> addMarkers["Add character cues,<br/>MORE and CONT'D markers"]
    rollBlock --> addMarkers
    trySplitLine --> checkResult{"Split successful?"}
    checkResult -->|Yes| addMarkers
    checkResult -->|No| setCutoff
    
    addMarkers --> returnResult["Return [thisPage, nextPage, pageBreak]"]
```

**Sources**: [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:542-711]()

### Edge Cases

The system handles several complex edge cases:

1. **Character cue longer than page**: Force-split using `splitParagraphWithRemainingSpace:` [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:588-604]()
2. **Parenthetical longer than page**: Force-split parenthetical [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:606-623]()
3. **Whitespace-only dialogue**: Set cutoff after the line [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:674-677]()

---

## Dialogue Line Sentence Splitting

When a single line of dialogue doesn't fit, the system attempts to split it at sentence boundaries to keep as much as possible on the current page.

### Sentence Detection

The system uses a regular expression to identify sentence boundaries:

```objective-c
@"(.+?[\\.\\?\\!…]+\\s*)"
```

This matches text ending with `.`, `?`, `!`, or `…` followed by optional whitespace.

### Splitting Logic

```mermaid
flowchart TD
    splitLine["splitDialogueLine:remainingSpace:"]
    regex["Apply regex:<br/>(.+?[\\.\\?\\!…]+\\s*)"]
    buildSentences["Build array of sentences"]
    checkCoverage{"Sentences cover<br/>full string?"}
    addRemainder["Add remaining text<br/>as final sentence"]
    
    splitLine --> regex
    regex --> buildSentences
    buildSentences --> checkCoverage
    checkCoverage -->|No| addRemainder
    checkCoverage -->|Yes| iterateSentences
    addRemainder --> iterateSentences
    
    iterateSentences["Iterate sentences,<br/>calculating heights"]
    checkFit{"Sentences fit<br/>remaining space?"}
    retain["Retain on current page"]
    split["Split to next page"]
    
    iterateSentences --> checkFit
    checkFit -->|Yes| retain
    checkFit -->|No| split
    retain --> iterateSentences
    
    split --> fallback{"First sentence<br/>too tall?"}
    fallback -->|Yes| splitWords["Split into words<br/>or characters"]
    fallback -->|No| createSplit["Create split at<br/>sentence boundary"]
    
    splitWords --> createSplit
```

**Fallback behavior**: If even the first sentence is too large, split by words. If a single word is too large, split by characters (extremely rare edge case).

**Sources**: [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:714-780]()

---

## Dual Dialogue Breaking

Dual dialogue presents unique challenges because two dialogue blocks appear side-by-side in columns. Each column can break independently.

### Column Structure

```mermaid
graph LR
    subgraph "Dual Dialogue Block"
        subgraph "Left Column"
            L1["CHARACTER A"]
            L2["(parenthetical)"]
            L3["Dialogue..."]
        end
        
        subgraph "Right Column"
            R1["CHARACTER B ^"]
            R2["(parenthetical)"]
            R3["Dialogue..."]
        end
    end
```

The `^` symbol after a character name indicates dual dialogue in Fountain syntax.

### Breaking Both Columns

When splitting dual dialogue:

1. Extract left and right columns using `leftSideDialogue` and `rightSideDialogue`
2. Create separate `BeatPaginationBlock` instances for each (marked as `isDualDialogueElement`)
3. Break each column independently with the same `remainingSpace`
4. Combine results ensuring proper character cues

```mermaid
flowchart TD
    splitDual["splitDualDialogueWithRemainingSpace:"]
    extractColumns["Extract left/right columns<br/>leftSideDialogue, rightSideDialogue"]
    createBlocks["Create BeatPaginationBlock<br/>for each column<br/>isDualDialogueElement = true"]
    
    splitDual --> extractColumns
    extractColumns --> createBlocks
    
    checkLeft{"Left height ><br/>remaining space?"}
    checkRight{"Right height ><br/>remaining space?"}
    
    createBlocks --> checkLeft
    createBlocks --> checkRight
    
    checkLeft -->|Yes| breakLeft["Break left block<br/>breakBlockWithRemainingSpace:"]
    checkLeft -->|No| keepLeft["Keep left on page"]
    
    checkRight -->|Yes| breakRight["Break right block<br/>breakBlockWithRemainingSpace:"]
    checkRight -->|No| keepRight["Keep right on page"]
    
    breakLeft --> combine["Combine results<br/>from both columns"]
    keepLeft --> combine
    breakRight --> combine
    keepRight --> combine
    
    combine --> selectBreak["Select appropriate<br/>BeatPageBreak<br/>(prefer right, fallback left)"]
```

**Note**: The system creates a fallback page break if something unexpected occurs [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:538-540]().

**Sources**: [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:491-540](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:244-276]()

---

## MORE and CONT'D Markers

When dialogue breaks across pages, screenplay convention requires:

- `(MORE)` at the bottom of the first page
- `CHARACTER (CONT'D)` at the top of the next page

### Implementation

The pagination system generates these markers as synthetic `Line` objects:

```mermaid
flowchart LR
    checkSplit{"Dialogue split<br/>across pages?"}
    needsMarkers["Both onThisPage<br/>and onNextPage<br/>have content"]
    
    checkSplit -->|Yes| needsMarkers
    
    needsMarkers --> addCue1["Insert character cue<br/>at start of thisPage"]
    addCue1 --> addMore["Append moreLineFor:<br/>(MORE)"]
    addMore --> addContd["Prepend contdLineFor:<br/>CHARACTER (CONT'D)<br/>to nextPage"]
```

### Line Generation Methods

**`moreLineFor:`** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:935-942]()

Creates a `Line` object with:
- Type: `more` or `dualDialogueMore` (depending on context)
- String: Value from `BeatScreenplayElements.shared.more` (localized)
- Position: Same as original line
- `unsafeForPageBreak`: `YES` (prevents pagination from restarting here)

**`contdLineFor:`** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:919-932]()

Creates a `Line` object with:
- Type: `character` or `dualDialogueCharacter`
- String: Character name + `BeatScreenplayElements.shared.contd` (localized, typically " (CONT'D)")
- Strips existing extensions from character name first
- Preserves `nextElementIsDualDialogue` flag

**Sources**: [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:688-700]()

---

## BeatPageBreak Objects

`BeatPageBreak` stores metadata about where a page break occurs in the screenplay.

### Properties

| Property | Type | Purpose |
|----------|------|---------|
| `element` | `Line*` | The line where the break occurs |
| `index` | `NSInteger` | Character index within the line |
| `y` | `CGFloat` | Vertical position (legacy, for older rendering) |
| `lineHeight` | `CGFloat` | Line height at break point |
| `reason` | `NSString*` | Debug string explaining why break occurred |

### Creation for Editor Display

The `initWithVisibleIndex:element:attributedString:reason:` initializer converts visible character positions (in formatted output) to actual positions in the source text by examining the `BeatEditorRange` attribute:

```mermaid
flowchart TD
    init["initWithVisibleIndex:element:<br/>attributedString:reason:"]
    checkIndex{"index value?"}
    
    init --> checkIndex
    checkIndex -->|"0"| setZero["Set index = 0"]
    checkIndex -->|"-1"| setEnd["Set index = line.length"]
    checkIndex -->|"other"| enumerate["Enumerate BeatEditorRange<br/>attribute in reverse"]
    
    enumerate --> findRange["Find represented range<br/>for visible position"]
    findRange --> calculate["actualIndex = <br/>range.location + range.length"]
```

This mapping is necessary because the formatted output may include inline formatting characters (e.g., `**bold**`) that don't appear in the visible rendered text.

**Sources**: [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPageBreak.m:38-63]()

---

## Block Groups

`BeatPaginationBlockGroup` handles the case where multiple related blocks must be considered together (e.g., a scene heading followed by action).

### Group Breaking Strategy

```mermaid
flowchart TD
    breakGroup["breakGroupWithRemainingSpace:"]
    iterateBlocks["Iterate through blocks<br/>in group"]
    checkFit{"Block height <<br/>remaining space?"}
    addPassed["Add to passedBlocks<br/>Reduce remaining space"]
    foundOffender["Found offending block<br/>that doesn't fit"]
    
    breakGroup --> iterateBlocks
    iterateBlocks --> checkFit
    checkFit -->|Yes| addPassed
    checkFit -->|No| foundOffender
    addPassed --> iterateBlocks
    
    foundOffender --> breakOffender["Break offending block<br/>breakBlockWithRemainingSpace:"]
    breakOffender --> checkFirstBlock{"Only first block<br/>passed?"}
    
    checkFirstBlock -->|Yes| checkMinHeight{"Retained height ><br/>3 line heights?"}
    checkMinHeight -->|No| rollAll["Roll entire group<br/>to next page"]
    checkMinHeight -->|Yes| combineResults
    checkFirstBlock -->|No| combineResults
    
    combineResults["Combine:<br/>passedBlocks +<br/>retained from offender"]
    combineResults --> addRemaining["Add remaining blocks<br/>to next page"]
```

The "3 line heights" requirement prevents leaving a heading and only one line of content on a page (heading + top margin + 1 line ≈ 3 line heights).

**Sources**: [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlockGroup.m:55-130](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:500-528]()

---

## Layout Manager Integration

The block breaking system relies on `NSLayoutManager` to calculate precise line heights and break points for text.

### Height Calculation Process

For each block, the system:

1. Creates `NSTextStorage` with the line's stripped string
2. Applies paragraph style (indents, line height from `BeatStylesheet`)
3. Creates `NSLayoutManager` and `NSTextContainer` with appropriate width
4. Uses `enumerateLineFragmentsForGlyphRange:` to count actual rendered lines

```mermaid
flowchart LR
    heightForLine["heightForLine:"]
    checkCache{"Height cached<br/>in lineHeights?"}
    returnCached["Return cached value"]
    
    heightForLine --> checkCache
    checkCache -->|Yes| returnCached
    checkCache -->|No| createString
    
    createString["Create NSAttributedString<br/>with font + paragraph style"]
    calculateWidth["Get element width<br/>from RenderStyle"]
    heightMethod["heightWithContainerWidth:<br/>NSAttributedString extension"]
    addMargin["Add top margin"]
    cache["Cache in lineHeights<br/>dictionary by UUID"]
    
    createString --> calculateWidth
    calculateWidth --> heightMethod
    heightMethod --> addMargin
    addMargin --> cache
```

**Sources**: [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:95-178](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m:409-429]()

---

## Summary

The block breaking system implements sophisticated logic to split screenplay content across pages while maintaining industry conventions:

| Content Type | Breaking Method | Key Convention |
|--------------|----------------|----------------|
| Action paragraphs | Line-by-line or mid-line | Respects user pagination mode |
| Dialogue blocks | At safe indices + sentence boundaries | Adds MORE/CONT'D markers |
| Dual dialogue | Independent column breaking | Synchronized across columns |
| Headings + content | Group breaking | Keeps heading with content |
| Centered/lyrics | Line boundaries | Minimal splitting |

The three-element return format `[thisPage, nextPage, pageBreak]` provides a consistent interface across all breaking methods, enabling the pagination system to handle complex nested calls (e.g., breaking a block group that contains a dialogue block that needs sentence-level splitting).

**Sources**: [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlockGroup.m]()

---

# Page: BeatPlugins Framework

# BeatPlugins Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Frameworks/BeatPlugins/BeatPlugins.xcodeproj/project.pbxproj
- [Frameworks/BeatPlugins/BeatPlugins/API object wrappers/BeatPluginTimer.h](Frameworks/BeatPlugins/BeatPlugins/API object wrappers/BeatPluginTimer.h)
- Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.h
- Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m
- Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.h
- Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m
- Frameworks/BeatPlugins/BeatPlugins/Console/BeatConsole.m
- [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginContainer.swift](Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginContainer.swift)
- [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift](Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift)
- [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/iOS UI/BeatPluginHTMLViewController.swift](Frameworks/BeatPlugins/BeatPlugins/Plugin UI/iOS UI/BeatPluginHTMLViewController.swift)
- [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/macOS UI/HTML window/BeatPluginHTMLPanel.swift](Frameworks/BeatPlugins/BeatPlugins/Plugin UI/macOS UI/HTML window/BeatPluginHTMLPanel.swift)

</details>



## Purpose and Scope

The BeatPlugins framework provides a comprehensive JavaScript-based extensibility system for Beat, enabling users and developers to extend the application with custom functionality without modifying the core codebase. This framework handles plugin discovery, installation, execution, and UI presentation across both macOS and iOS platforms.

This document covers the plugin system architecture, JavaScript execution environment, UI components, and management infrastructure. For information about how plugins interact with document content, see [BeatCore Framework](#3). For details on the parsing API exposed to plugins, see [BeatParsing Framework](#2).

---

## System Architecture

The plugin framework is built on three foundational layers: **management** (discovery and lifecycle), **execution** (JavaScript runtime), and **presentation** (UI components). Plugins run in isolated `JSVirtualMachine` contexts and can display UI through native controls or HTML-based `WKWebView` panels.

**Architecture Overview**

```mermaid
graph TB
    subgraph "Plugin Sources"
        AppBundle["App Bundle<br/>Built-in Plugins<br/>.beatPlugin files"]
        UserPlugins["User Directory<br/>~/Library/.../Beat/Plugins<br/>Installed Plugins"]
        RemoteRepo["GitHub Repository<br/>lmparppei/BeatPlugins<br/>Beat Plugins.json"]
    end
    
    subgraph "Management Layer"
        PluginManager["BeatPluginManager<br/>Singleton<br/>Discovery & Installation"]
        PluginInfo["BeatPluginInfo Objects<br/>Metadata Cache"]
        PluginData["BeatPluginData<br/>Script & Files"]
    end
    
    subgraph "Per-Document Layer"
        PluginAgent["BeatPluginAgent<br/>Document-specific<br/>Plugin Registry"]
        Document["Document<br/>BeatEditorDelegate"]
    end
    
    subgraph "Execution Layer"
        PluginInstance["BeatPlugin Instance<br/>JavaScript Bridge"]
        VM["JSVirtualMachine<br/>Isolated Context"]
        Context["JSContext<br/>Beat API Exposure"]
    end
    
    subgraph "UI Layer"
        HTMLPanel["BeatPluginHTMLPanel<br/>Modal HTML View"]
        HTMLWindow["BeatPluginHTMLWindow<br/>Floating HTML Window"]
        Container["BeatPluginContainerView<br/>Embedded Plugin View"]
        WebView["BeatPluginWebView<br/>WKWebView + Bridge"]
    end
    
    AppBundle --> PluginManager
    UserPlugins --> PluginManager
    RemoteRepo --> PluginManager
    
    PluginManager --> PluginInfo
    PluginInfo --> PluginData
    
    Document --> PluginAgent
    PluginAgent --> PluginInstance
    PluginManager --> PluginData
    PluginData --> PluginInstance
    
    PluginInstance --> VM
    VM --> Context
    
    PluginInstance --> HTMLPanel
    PluginInstance --> HTMLWindow
    PluginInstance --> Container
    HTMLPanel --> WebView
    HTMLWindow --> WebView
    Container --> WebView
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.h:1-426](), [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.h:1-106]()

**Key Design Principles:**

| Principle | Implementation | Benefit |
|-----------|---------------|---------|
| **Isolation** | Each plugin runs in its own `JSVirtualMachine` | Prevents plugins from interfering with each other; crashes contained |
| **Protocol-Based API** | `BeatPluginExports` protocol defines JS API | Type-safe bridge between Objective-C and JavaScript |
| **Per-Document Instances** | `BeatPluginAgent` manages plugins per document | Plugins can maintain document-specific state |
| **Cross-Platform UI** | `BeatHTMLView` protocol abstracts platform differences | Single plugin works on macOS and iOS |
| **Security Boundary** | Plugins access documents through `BeatEditorDelegate` | Limited API surface prevents malicious operations |

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:113-133](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:26-37]()

---

## Plugin Management

### BeatPluginManager

`BeatPluginManager` is a singleton responsible for discovering, cataloging, and installing plugins from multiple sources. It maintains a registry of all available plugins and handles updates from the remote repository.

**Plugin Discovery Flow**

```mermaid
flowchart TD
    Start["BeatPluginManager.init"]
    
    Start --> LoadLocal["loadPlugins<br/>Scan Local Sources"]
    
    LoadLocal --> ScanBundle["Scan App Bundle<br/>Built-in .beatPlugin files"]
    LoadLocal --> ScanUser["Scan User Directory<br/>~/Library/.../Beat/Plugins"]
    LoadLocal --> ScanStyles["Scan Styles Directory<br/>~/Library/.../Beat/Styles"]
    
    ScanBundle --> CreateInfo["Create BeatPluginInfo<br/>Parse Metadata"]
    ScanUser --> CreateInfo
    ScanStyles --> CreateInfo
    
    CreateInfo --> CheckFolder{"Plugin is<br/>Folder?"}
    
    CheckFolder -->|Yes| FindMain["Find Main Script<br/>plugin.js or Name.js"]
    CheckFolder -->|No| ParseScript["Parse Script File<br/>Extract Metadata"]
    
    FindMain --> ParseScript
    
    ParseScript --> ExtractMeta["Extract from Comments<br/>Version, Description, Type"]
    ExtractMeta --> CheckCompat["Check Compatibility<br/>Beat Version"]
    
    CheckCompat --> StoreLocal["Store in _plugins<br/>Dictionary"]
    
    StoreLocal --> CheckUpdate{"Check for<br/>Updates?"}
    
    CheckUpdate -->|Yes| FetchRemote["Fetch GitHub JSON<br/>getPluginLibraryWithCallback"]
    CheckUpdate -->|No| Done["Available Plugins Ready"]
    
    FetchRemote --> CompareVersions["Compare Versions<br/>Mark Updates Available"]
    CompareVersions --> Done
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:325-337](), [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:577-605]()

**BeatPluginInfo Structure**

`BeatPluginInfo` objects encapsulate all metadata about a plugin:

| Property | Type | Description |
|----------|------|-------------|
| `name` | `NSString*` | Plugin identifier (filename without extension) |
| `type` | `BeatPluginType` | Tool, Import, Export, Standalone, Internal, or Style |
| `version` | `NSString*` | Version string (compared for updates) |
| `installed` | `BOOL` | Whether plugin is locally available |
| `compatible` | `BOOL` | Whether plugin works with current Beat version |
| `localURL` | `NSURL*` | Path to plugin file or folder |
| `bundleURL` | `NSURL*` | Path to plugin bundle (if folder-based) |
| `updateAvailable` | `NSString*` | New version number if update exists |

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.h:23-46]()

**Plugin Metadata Extraction**

Plugin metadata is extracted from specially-formatted comments in the JavaScript file:

```javascript
/*
Version: 1.2.3
Copyright: Author Name
Description: Brief description of plugin functionality
Type: tool
Image: screenshot.png
Compatibility: 1.5.0+
<Description>
    <p>Detailed HTML description</p>
</Description>
*/
```

The manager uses regex patterns to parse these fields from the script:

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:138-188]()

**Plugin Download and Installation**

Remote plugins are downloaded from the GitHub repository and installed into the user directory:

```mermaid
sequenceDiagram
    participant UI as Plugin Library UI
    participant PM as BeatPluginManager
    participant Net as NSURLSession
    participant FS as FileManager
    participant UZK as UnzipKit
    
    UI->>PM: downloadPlugin(name, callback)
    PM->>Net: Download .zip from GitHub
    Net-->>PM: Data
    PM->>FS: Write to temp file
    PM->>UZK: extractFilesTo(pluginFolder)
    UZK->>FS: Extract files
    FS-->>PM: Success
    PM->>PM: loadPlugins() (refresh)
    PM->>UI: callback(pluginName)
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:660-729]()

### BeatPluginAgent

Each document maintains its own `BeatPluginAgent` to manage plugin instances specific to that document. This allows plugins to maintain per-document state and ensures proper cleanup when documents close.

**Per-Document Plugin Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> Registered: runPluginWithName()
    
    Registered --> Creating: Load plugin data
    Creating --> Running: Execute script
    
    Running --> Resident: makeResident()
    Running --> Terminated: end()
    
    Resident --> Running: Document active
    Resident --> Paused: Document inactive
    Paused --> Running: Document active again
    
    Resident --> Terminated: forceEnd() or document closes
    Terminated --> [*]
    
    note right of Registered
        Plugin name stored in
        _registeredPlugins dictionary
    end note
    
    note right of Running
        Plugin instance in
        _runningPlugins dictionary
    end note
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPluginAgent.m:1-192]()

The agent maintains two dictionaries:
- **`runningPlugins`**: Currently active plugin instances `[pluginName: BeatPlugin]`
- **`registeredPlugins`**: Resident plugins that should persist `[pluginName: BeatPlugin]`

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPluginAgent.h:1-38]()

---

## JavaScript Execution Environment

### BeatPlugin Instance

Each `BeatPlugin` instance represents a single executing plugin with its own isolated JavaScript context. The instance bridges between JavaScript and native code through the `BeatPluginExports` protocol.

**Plugin Initialization and VM Setup**

```mermaid
sequenceDiagram
    participant Agent as BeatPluginAgent
    participant Plugin as BeatPlugin
    participant VM as JSVirtualMachine
    participant Context as JSContext
    participant Delegate as BeatEditorDelegate
    
    Agent->>Plugin: withName(name, delegate)
    Plugin->>Plugin: init()
    Plugin->>VM: alloc initWithVM
    Plugin->>Context: initWithVirtualMachine(vm)
    Plugin->>Context: setExceptionHandler
    Plugin->>Plugin: setupRequire()
    Plugin->>Context: setObject(self, "Beat")
    Plugin->>Agent: Load plugin script
    Agent-->>Plugin: BeatPluginData
    Plugin->>Context: evaluateScript(script)
    Context->>Plugin: Invoke JS functions
    Plugin->>Delegate: Access document via protocol
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:78-121](), [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:123-133]()

**JavaScript API Surface**

The `BeatPluginExports` protocol defines the API available to JavaScript:

| Category | Methods | Description |
|----------|---------|-------------|
| **Plugin Control** | `end()`, `restart()`, `makeResident()` | Lifecycle management |
| **Document Access** | `getText()`, `setText()`, `getHTML()` | Content manipulation (via delegate) |
| **Editor State** | `selectedRange()`, `getCursorPosition()` | Selection and cursor |
| **Parsing** | `parse()`, `lines()`, `scenes()` | Access parsed document structure |
| **Settings** | `getDocumentSetting()`, `setDocumentSetting()` | Persistent configuration |
| **UI Creation** | `htmlPanel()`, `htmlWindow()`, `modal()` | Display user interfaces |
| **Listeners** | `onTextChange()`, `onSelectionChange()` | Event callbacks |
| **Pagination** | `pagination()`, `currentPagination()` | Page layout access |
| **Utilities** | `log()`, `localize()`, `screen()` | Helper functions |

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.h:71-225]()

**Require System for Module Loading**

Plugins can import additional JavaScript modules using a `require()` function, similar to Node.js:

```javascript
// Load module from plugin bundle
require('helpers.js');

// Load Beat-bundled library
require('moment'); // Loads moment.js from app bundle
```

Implementation creates a closure in JavaScript context that resolves paths relative to the plugin bundle:

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:159-199]()

**Error Handling and Console Integration**

JavaScript exceptions are caught and logged to `BeatConsole`:

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:138-153]()

### Plugin Categories and Extensions

The `BeatPlugin` class is organized into multiple Objective-C categories to separate concerns:

| Category | Purpose | Key Methods |
|----------|---------|-------------|
| **BeatPlugin+Editor** | Text manipulation | `addString()`, `replaceRange()`, `scroll()` |
| **BeatPlugin+Parser** | Parsing access | `getCurrentParser()`, `parse()` |
| **BeatPlugin+HTMLViews** | HTML UI creation | `htmlPanel()`, `htmlWindow()` |
| **BeatPlugin+Modals** | Native dialogs | `alert()`, `confirm()`, `prompt()` |
| **BeatPlugin+Listeners** | Event subscriptions | `onTextChange()`, `onSceneIndexUpdate()` |
| **BeatPlugin+Windows** | Window management | Window creation, positioning |
| **BeatPlugin+Menus** | Menu items | `addMenuItem()`, `clearMenus()` |
| **BeatPlugin+Timer** | Scheduled tasks | `setTimer()`, `setTimeout()` |
| **BeatPlugin+FileIO** | File operations | `openFile()`, `saveFile()` |
| **BeatPlugin+Printing** | Print functions | `printHTML()`, `printPDF()` |

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:21-45]()

---

## Plugin UI System

Plugins can create user interfaces through three primary mechanisms: HTML panels/windows, native modals, and embedded container views. All HTML-based UIs use `WKWebView` with a JavaScript-to-native message passing bridge.

### HTML Panel and Window Architecture

**Component Hierarchy**

```mermaid
graph TB
    BeatPlugin["BeatPlugin Instance<br/>Owns UI Components"]
    
    subgraph "macOS UI"
        HTMLPanel["BeatPluginHTMLPanel<br/>NSPanel (Modal)"]
        HTMLWindow["BeatPluginHTMLWindow<br/>NSWindow (Floating)"]
    end
    
    subgraph "iOS UI"
        HTMLViewController["BeatPluginHTMLViewController<br/>UIViewController"]
    end
    
    subgraph "Shared Components"
        WebView["BeatPluginWebView<br/>WKWebView + Bridge"]
        Template["BeatPluginHTMLTemplate<br/>Injects Beat API"]
    end
    
    BeatPlugin --> HTMLPanel
    BeatPlugin --> HTMLWindow
    BeatPlugin --> HTMLViewController
    
    HTMLPanel --> WebView
    HTMLWindow --> WebView
    HTMLViewController --> WebView
    
    WebView --> Template
    
    Template --> InjectedJS["Injected JavaScript<br/>• sendBeatData()<br/>• window.Beat.call()<br/>• window.Beat.log()"]
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:38-91](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/macOS UI/HTML window/BeatPluginHTMLPanel.swift:15-116]()

**BeatPluginWebView - JavaScript Bridge**

`BeatPluginWebView` extends `WKWebView` with message handlers that enable bidirectional communication:

| Message Handler | Direction | Purpose |
|-----------------|-----------|---------|
| `call` | JS → Native | Execute Beat API method and discard result |
| `callAndWait` | JS → Native | Execute Beat API method and return result to JS |
| `sendData` | JS → Native | Send form data from HTML panel |
| `log` | JS → Native | Write to Beat console |

Implementation registers these handlers with `WKUserContentController`:

Sources: [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:48-76]()

**HTML Template Injection**

When a plugin displays HTML, `BeatPluginHTMLTemplate` wraps the content with Beat-specific JavaScript:

```html
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <!-- User-provided headers -->
    <script>
        // Beat API bridge functions
        window.Beat = {
            call: function(method, ...args) { 
                webkit.messageHandlers.call.postMessage([method, args]);
            },
            log: function(msg) {
                webkit.messageHandlers.log.postMessage(msg);
            }
        };
        
        function sendBeatData() {
            // Collect form inputs and send to native side
            webkit.messageHandlers.sendData.postMessage(data);
        }
    </script>
</head>
<body>
    <!-- User-provided content -->
</body>
</html>
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginHTMLTemplate.swift:1-100]()

**Platform-Specific Panel Implementations**

On **macOS**, `BeatPluginHTMLPanel` presents as a modal sheet:

```mermaid
sequenceDiagram
    participant Plugin as BeatPlugin
    participant Panel as BeatPluginHTMLPanel
    participant Window as Document Window
    participant WebView as BeatPluginWebView
    
    Plugin->>Panel: init(html, width, height)
    Panel->>WebView: create(html, host)
    WebView->>WebView: setHTML (inject template)
    Panel->>Panel: Add OK/Cancel buttons
    Plugin->>Window: beginSheet(panel)
    Window-->>Panel: Display as modal sheet
    
    Note over Panel: User interacts with HTML
    
    Panel->>WebView: sendBeatData() (JS)
    WebView->>Plugin: WKScriptMessageHandler
    Plugin->>Plugin: Process data
    Plugin->>Panel: closePanel()
    Panel->>Window: endSheet()
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/macOS UI/HTML window/BeatPluginHTMLPanel.swift:22-116]()

On **iOS**, `BeatPluginHTMLViewController` presents modally or in a navigation stack:

Sources: [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/iOS UI/BeatPluginHTMLViewController.swift:10-81]()

### Container Views

`BeatPluginContainerView` allows plugins to be embedded directly into the application UI (e.g., in sidebars or split views).

**Container Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> IBOutlet: Created in XIB/Storyboard
    IBOutlet --> Setup: awakeFromNib()
    Setup --> LoadPlugin: load()
    LoadPlugin --> DisplayHTML: setupWebView()
    DisplayHTML --> Running
    
    Running --> Hidden: containerViewDidHide()
    Hidden --> Running: viewWillDraw()
    
    Running --> Unload: deinit
    Unload --> [*]
    
    note right of Setup
        Creates BeatPlugin instance
        Registers with document
    end note
    
    note right of DisplayHTML
        Creates BeatPluginWebView
        Loads plugin script
    end note
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginContainer.swift:44-187]()

Container views conform to the `BeatPluginContainer` protocol, which extends `BeatHTMLView` with container-specific methods:

| Property/Method | Purpose |
|-----------------|---------|
| `pluginName` | Name of plugin to load |
| `pluginOptions` | Configuration dictionary |
| `displayed` | Whether container is currently visible |
| `onViewWillDraw` | JavaScript callback when shown |
| `onViewDidHide` | JavaScript callback when hidden |
| `load()` | Loads and starts the plugin |
| `unload()` | Cleans up plugin and web view |

Sources: [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginContainer.swift:29-42]()

---

## Plugin Types and Use Cases

Plugins are categorized by type, which determines their behavior and integration points:

| Type | Enum Value | Description | Activation | Example Use Cases |
|------|-----------|-------------|------------|-------------------|
| **Tool** | `ToolPlugin` | One-shot operations | Menu item | Statistics, formatting, scene renumbering |
| **Import** | `ImportPlugin` | File format converters | Import menu | FDX import, Highland converter |
| **Export** | `ExportPlugin` | Custom export formats | Export menu | Screenplay Markdown, custom PDF styles |
| **Standalone** | `StandalonePlugin` | Independent utilities | Menu item, no document required | Plugin manager, settings editor |
| **Resident** | (via `makeResident()`) | Background services | Runs continuously | Auto-save, live preview, sync services |
| **Style** | `StylePlugin` | CSS-like formatting | Applied to document | Custom fonts, color schemes |
| **Internal** | `InternalPlugin` | Built-in extensions | Not user-visible | Core features implemented as plugins |

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.h:14-21](), [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:174-187]()

**Plugin Type Detection**

The type is determined by the `Type:` field in plugin comments. If omitted, defaults to `ToolPlugin`:

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:174-187]()

**Resident Plugins**

Tool plugins typically run and terminate immediately. To keep a plugin alive in the background, call `Beat.makeResident()`:

```javascript
Beat.makeResident(); // Plugin stays loaded until document closes

Beat.onTextChange(function(change) {
    // React to every text modification
});
```

Resident plugins are stored in `BeatPluginAgent._registeredPlugins` and automatically reloaded when documents reopen (if `restorable = true`):

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:393-398]()

**Import/Export Plugin Flow**

Import and export plugins register callbacks rather than executing immediately:

```javascript
// Export plugin
Beat.registerExportCallback(["md"], function(path) {
    // Called when user chooses to export to .md
    let screenplay = Beat.lines();
    let markdown = convertToMarkdown(screenplay);
    Beat.writeToFile(path, markdown);
});

// Import plugin
Beat.registerImportCallback(["fountain", "fadein"], function(path) {
    let content = Beat.readFromFile(path);
    let converted = convertToFountain(content);
    Beat.newDocument(converted);
});
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:376-402]()

---

## Event System and Listeners

Plugins can subscribe to document events through listener methods. Each listener is a `JSValue` callback stored in the plugin instance.

**Available Listeners**

| Listener Method | Trigger Condition | Arguments Passed |
|-----------------|-------------------|------------------|
| `onTextChange(callback)` | Text modified in editor | `{ string, indices, newText }` |
| `onSelectionChange(callback)` | Cursor or selection moved | `{ position, length }` |
| `onOutlineChange(callback)` | Document structure changed | `[scenes]` |
| `onSceneIndexUpdate(callback)` | Scene numbering recalculated | `[scenes]` |
| `onPreviewFinish(callback)` | Pagination completed | `pagination` object |
| `documentDidBecomeMain(callback)` | Document becomes active | None |
| `documentDidSave(callback)` | Document saved to disk | None |

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.h:399-408]()

**Listener Implementation Pattern**

Listeners are disabled by default to avoid performance overhead. Setting a listener enables it:

```javascript
Beat.onTextChange(function(change) {
    // change.string: full text
    // change.indices: changed line indices
    // change.newText: inserted/modified text
    console.log("Text changed at lines:", change.indices);
});
```

On the native side, the document controller checks for registered listeners and invokes them:

Sources: [Frameworks/BeatPlugins/BeatPlugins/Plugin API extensions/BeatPlugin+Listeners.m:1-150]()

**Disabling Listeners**

Plugins can temporarily disable listeners to avoid recursive calls:

```javascript
Beat.onTextChangeDisabled = true;
Beat.setText("New content"); // Won't trigger onTextChange
Beat.onTextChangeDisabled = false;
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.h:119-124]()

---

## Cross-Platform Considerations

The plugin framework is designed to work on both macOS and iOS with minimal platform-specific code.

**Platform Abstraction Strategy**

| Component | macOS | iOS | Abstraction Method |
|-----------|-------|-----|-------------------|
| **HTML Panels** | `BeatPluginHTMLPanel` (NSPanel) | `BeatPluginHTMLViewController` (UIViewController) | `BeatHTMLView` protocol |
| **Windows** | `BeatPluginHTMLWindow` (NSWindow) | Not available | Conditional compilation |
| **Containers** | `BeatPluginContainerView` (NSView) | `BeatPluginContainerView` (UIView) | `BeatPluginContainer` protocol |
| **Menus** | `NSMenuItem` | Not available | Conditional compilation |
| **File Dialogs** | `NSSavePanel`/`NSOpenPanel` | `UIDocumentPickerViewController` | Different implementations |

Sources: [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:12-19](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginContainer.swift:189-267]()

**Conditional Compilation Blocks**

Platform-specific features are wrapped in `#if TARGET_OS_OSX` or `#if TARGET_OS_IOS` blocks:

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:48-52]()

**Platform Detection in JavaScript**

Plugins can detect the platform at runtime:

```javascript
if (Beat.iOS()) {
    // iOS-specific behavior
} else if (Beat.macOS()) {
    // macOS-specific behavior
}
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:802-820]()

---

## Development Tools

### BeatConsole

`BeatConsole` is a singleton REPL (Read-Eval-Print Loop) for plugin development and debugging. It creates a minimal resident plugin called "Console" that executes arbitrary JavaScript in the context of the active document.

**Console Architecture**

```mermaid
graph TB
    Console["BeatConsole<br/>Singleton Panel"]
    TextField["NSTextField<br/>Command Input"]
    TextView["NSTextView<br/>Output Log"]
    
    Documents["Open Documents<br/>NSDocumentController"]
    CurrentDoc["Current Document<br/>BeatEditorDelegate"]
    ConsolePlugin["Console Plugin<br/>Resident BeatPlugin"]
    JSContext["JSContext<br/>Document Context"]
    
    Console --> TextField
    Console --> TextView
    Console --> Documents
    Documents --> CurrentDoc
    
    CurrentDoc --> ConsolePlugin
    ConsolePlugin --> JSContext
    
    TextField -->|runCommand:| Console
    Console -->|call:| ConsolePlugin
    ConsolePlugin -->|evaluateScript:| JSContext
    JSContext -->|return value| Console
    Console -->|log| TextView
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/Console/BeatConsole.m:1-394]()

**Console Plugin Creation**

When a document becomes active in the console, a minimal plugin is created:

Sources: [Frameworks/BeatPlugins/BeatPlugins/Console/BeatConsole.m:304-316]()

**Logging from Plugins**

All plugins can write to the console using `Beat.log()`:

```javascript
Beat.log("Debug message");
Beat.log({ key: "value", array: [1, 2, 3] });
```

The console maintains separate log buffers for each document:

Sources: [Frameworks/BeatPlugins/BeatPlugins/Console/BeatConsole.m:112-165]()

**Error Reporting**

JavaScript exceptions are automatically logged to the console with stack traces:

Sources: [Frameworks/BeatPlugins/BeatPlugins/Console/BeatConsole.m:167-203]()

---

## Plugin Lifecycle and Memory Management

**Complete Plugin Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> Discovery: BeatPluginManager.loadPlugins()
    Discovery --> Metadata: Create BeatPluginInfo
    Metadata --> Available: Add to availablePlugins
    
    Available --> Requested: User selects plugin
    Requested --> DataLoading: Create BeatPluginData
    DataLoading --> Instantiation: BeatPlugin.withName()
    
    Instantiation --> VMSetup: Create JSVirtualMachine
    VMSetup --> ContextSetup: Create JSContext
    ContextSetup --> APIExposure: Set Beat object
    APIExposure --> ScriptExecution: evaluateScript()
    
    ScriptExecution --> ActiveOneShot: Tool Plugin
    ScriptExecution --> ActiveResident: Resident Plugin
    ScriptExecution --> CallbackRegistered: Import/Export Plugin
    
    ActiveOneShot --> Cleanup: No UI, no callbacks
    CallbackRegistered --> Cleanup: Callback stored
    
    ActiveResident --> BackgroundActive: Running in background
    BackgroundActive --> BackgroundActive: Event callbacks
    BackgroundActive --> Cleanup: forceEnd() or doc close
    
    Cleanup --> WindowCleanup: Close all windows
    WindowCleanup --> TimerCleanup: Invalidate timers
    TimerCleanup --> ListenerCleanup: Clear callbacks
    ListenerCleanup --> VMDestroy: Nullify VM & Context
    VMDestroy --> Deregistration: Remove from agent
    Deregistration --> [*]
```

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:323-365]()

**Memory Management Rules**

| Scenario | Cleanup Trigger | Actions |
|----------|----------------|---------|
| **One-shot tool** | Script completes, no UI/callbacks | Immediate `end()` |
| **Modal panel** | Panel closed | Wait for callback, then `end()` |
| **Floating window** | Window closed | Run callback, `end()` unless `stayInMemory` |
| **Resident plugin** | `forceEnd()` or document closes | Stop timers, clear listeners, `end()` |
| **Callback pending** | `end()` called while callback running | Set `terminateAfterCallback`, wait for completion |

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:236-241](), [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:367-384]()

**Callback Management**

Plugins track outstanding callbacks to prevent premature termination:

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:367-384]()

**Timer Cleanup**

All `BeatPluginTimer` instances are tracked and invalidated on plugin termination:

Sources: [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:309-319]()

---

## Summary

The BeatPlugins framework provides a complete extensibility architecture built on JavaScriptCore and WKWebKit. Key characteristics include:

- **Isolated execution**: Each plugin runs in its own `JSVirtualMachine` with separate `JSContext`
- **Protocol-based bridge**: `BeatPluginExports` and `BeatEditorDelegate` define clean API boundaries
- **Flexible UI**: HTML panels, floating windows, and embedded containers via `WKWebView`
- **Per-document scope**: `BeatPluginAgent` manages document-specific plugin instances
- **Remote management**: Automatic discovery and updates from GitHub repository
- **Cross-platform**: Works on macOS and iOS with minimal conditional code
- **Event-driven**: Listener system for text changes, selection, pagination, and document lifecycle

The framework balances power and safety—plugins have extensive access to document content and UI presentation, but execute in sandboxed contexts with controlled API exposure.

---

# Page: Plugin Lifecycle and Management

# Plugin Lifecycle and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Frameworks/BeatPlugins/BeatPlugins.xcodeproj/project.pbxproj
- [Frameworks/BeatPlugins/BeatPlugins/API object wrappers/BeatPluginTimer.h](Frameworks/BeatPlugins/BeatPlugins/API object wrappers/BeatPluginTimer.h)
- Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.h
- Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m
- Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.h
- Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m
- Frameworks/BeatPlugins/BeatPlugins/Console/BeatConsole.m
- [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginContainer.swift](Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginContainer.swift)
- [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift](Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift)
- [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/iOS UI/BeatPluginHTMLViewController.swift](Frameworks/BeatPlugins/BeatPlugins/Plugin UI/iOS UI/BeatPluginHTMLViewController.swift)
- [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/macOS UI/HTML window/BeatPluginHTMLPanel.swift](Frameworks/BeatPlugins/BeatPlugins/Plugin UI/macOS UI/HTML window/BeatPluginHTMLPanel.swift)

</details>



This page documents how Beat discovers, loads, manages, and executes plugins throughout their lifecycle. It covers the `BeatPluginManager` singleton that handles plugin installation and updates, the `BeatPluginAgent` that manages plugin instances per document, and the `BeatPlugin` class lifecycle from initialization to termination.

For details on the JavaScript API exposed to plugins, see [5.2](#5.2). For plugin UI systems, see [5.3](#5.3).

---

## Overview

Beat's plugin system operates through three primary management layers:

| Component | Scope | Responsibility |
|-----------|-------|----------------|
| `BeatPluginManager` | Application-wide singleton | Plugin discovery, installation, updates, metadata |
| `BeatPluginAgent` | Per-document instance | Running plugins for a specific document |
| `BeatPlugin` | Per-plugin instance | Individual plugin execution and lifecycle |

Plugins are discovered from multiple locations, instantiated with isolated JavaScript contexts, and can persist as resident plugins or execute as one-shot tools.

---

## Plugin Discovery and Loading

### Discovery Locations

`BeatPluginManager` scans multiple locations for plugins at startup:

```mermaid
graph TB
    Manager["BeatPluginManager<br/>(Singleton)"]
    
    subgraph Sources["Plugin Sources"]
        Bundle["App Bundle<br/>*.beatPlugin files"]
        UserPlugins["~/Library/Application Support/Beat/Plugins<br/>User-installed plugins"]
        Styles["~/Library/Application Support/Beat/Styles<br/>Style plugins (*.beatCSS)"]
    end
    
    subgraph Discovery["Discovery Process"]
        Load["loadPlugins()"]
        Scan["Scan URLs in managedURLs"]
        Parse["Parse plugin metadata"]
        Store["Store in plugins dictionary"]
    end
    
    Manager --> Load
    Bundle --> Scan
    UserPlugins --> Scan
    Styles --> Scan
    
    Load --> Scan
    Scan --> Parse
    Parse --> Store
    Store --> Manager
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:577-605]()

The manager stores all discovered plugins in a dictionary keyed by plugin name:

```objc
@property (nonatomic) NSDictionary<NSString*, BeatPluginInfo*>* plugins;
```

### Plugin File Structures

Plugins can be organized in two formats:

| Format | Structure | Main Script Location |
|--------|-----------|---------------------|
| Single File | `PluginName.beatPlugin` | The file itself |
| Folder Bundle | `PluginName.beatPlugin/` | `PluginName.js`, `plugin.js`, or `PluginName.beatPlugin` |

For folder bundles, the manager searches for main scripts in priority order:

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:202-206]()

### Loading Process

```mermaid
sequenceDiagram
    participant App as Application Startup
    participant PM as BeatPluginManager
    participant FS as File System
    participant Info as BeatPluginInfo
    
    App->>PM: initialize (singleton)
    PM->>PM: loadPlugins()
    
    loop For each managedURL
        PM->>FS: Scan directory
        FS-->>PM: Plugin URLs
        
        loop For each plugin URL
            PM->>Info: initWithURL(url)
            Info->>FS: Read main script
            Info->>Info: Parse metadata (version, copyright, etc.)
            Info-->>PM: BeatPluginInfo instance
            PM->>PM: Store in plugins[name]
        end
    end
    
    PM-->>App: Ready
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:577-605]()

---

## Plugin Metadata

### BeatPluginInfo

`BeatPluginInfo` stores metadata extracted from plugin comments:

```mermaid
classDiagram
    class BeatPluginInfo {
        +String name
        +BeatPluginType type
        +String version
        +String copyright
        +String text
        +String html
        +NSURL localURL
        +NSURL bundleURL
        +bool installed
        +bool compatible
        +bool isFolder
        +String updateAvailable
        -initWithURL(url)
        -loadLocalInfo()
        -pluginInstance() BeatPluginData
    }
    
    class BeatPluginType {
        <<enumeration>>
        ToolPlugin
        ImportPlugin
        ExportPlugin
        StandalonePlugin
        InternalPlugin
        StylePlugin
    }
    
    BeatPluginInfo --> BeatPluginType
```

Metadata is extracted using regular expressions from comment blocks in the plugin script:

```javascript
/*
Version: 1.2.3
Copyright: Author Name
Description: Short description
Type: Tool
Image: preview.png
Compatibility: 1.4+
*/
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:122-188]()

### BeatPluginData

When a plugin is executed, `BeatPluginInfo` generates a `BeatPluginData` instance containing the executable script:

```mermaid
graph LR
    Info["BeatPluginInfo<br/>(Metadata)"]
    Data["BeatPluginData<br/>(Executable)"]
    Plugin["BeatPlugin<br/>(Running Instance)"]
    
    Info -->|"pluginInstance()"| Data
    Data -->|"loadPlugin()"| Plugin
    
    subgraph "BeatPluginData Contents"
        Name["name: String"]
        Script["script: String"]
        Files["files: [String]"]
        URL["url: NSURL"]
    end
```

The script is wrapped in a self-executing function to avoid namespace pollution:

```objc
plugin.script = [NSString stringWithFormat:@"(function(){ %@ })();", plugin.script];
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:82-119]()

---

## Plugin Installation and Updates

### Remote Plugin Library

`BeatPluginManager` fetches plugin metadata from a hardcoded GitHub repository:

```
https://raw.githubusercontent.com/lmparppei/BeatPlugins/master/Dist/Beat%20Plugins.json
```

```mermaid
sequenceDiagram
    participant PM as BeatPluginManager
    participant GitHub as GitHub Repository
    participant Local as Local Plugins
    participant User as User
    
    PM->>GitHub: GET Beat Plugins.json
    GitHub-->>PM: Plugin metadata array
    
    PM->>PM: Parse JSON into BeatPluginInfo objects
    PM->>PM: refreshAvailablePluginsWithExternalLibrary()
    
    loop For each remote plugin
        alt Plugin exists locally
            PM->>PM: Compare versions
            alt Remote version newer
                PM->>PM: Mark updateAvailable
            end
        else Plugin not installed
            PM->>PM: Add to available plugins
        end
    end
    
    opt Auto-update enabled
        PM->>PM: updatePlugins(availableUpdates)
        PM->>GitHub: Download plugin .zip
        PM->>PM: Unzip to Plugins folder
        PM->>User: Show notification
    end
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:523-575](), [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:415-461]()

### Version Comparison

Updates are detected by comparing version strings:

```objc
if ([remotePlugin.version isNewerVersionThan:existingPlugin.version]
    && ![remotePlugin.version isEqualToString:existingPlugin.version]) {
    existingPlugin.updateAvailable = remotePlugin.version;
}
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:508-515]()

### Download and Installation

```mermaid
graph TB
    Download["downloadPlugin(name, callback)"]
    Fetch["Fetch .zip from GitHub"]
    Temp["Save to temp directory"]
    Unzip["Unzip using UnzipKit"]
    Move["Move to Plugins folder"]
    Reload["loadPlugins()"]
    Notify["Call callback block"]
    
    Download --> Fetch
    Fetch --> Temp
    Temp --> Unzip
    Unzip --> Move
    Move --> Reload
    Reload --> Notify
```

The download process uses `NSURLSession` to fetch the plugin archive and `UnzipKit` framework to extract it.

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:450-459]()

---

## Per-Document Plugin Management

### BeatPluginAgent

Each document maintains a `BeatPluginAgent` that manages plugins for that specific document:

```mermaid
classDiagram
    class BeatPluginAgent {
        +id~BeatPluginDelegate~ delegate
        +NSMutableDictionary runningPlugins
        +NSArray residentPlugins
        +runPluginWithName(name)
        +loadPluginWithName(name, script)
        +registerPlugin(plugin)
        +deregisterPlugin(plugin)
        +pluginNames() [String]
    }
    
    class BeatPluginDelegate {
        <<protocol>>
        +BeatPluginAgent pluginAgent
        +ContinuousFountainParser parser
        +BeatDocumentSettings documentSettings
    }
    
    class BeatPlugin {
        +String pluginName
        +bool resident
        +JSContext context
        +JSVirtualMachine vm
    }
    
    BeatPluginAgent "1" --> "*" BeatPlugin : manages
    BeatPluginAgent --> "1" BeatPluginDelegate : delegate
    BeatPlugin --> BeatPluginDelegate : accesses via delegate
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPluginAgent.h:1-52](), [Frameworks/BeatPlugins/BeatPlugins/BeatPluginAgent.m:1-100]()

### Plugin Registration

Plugins can be transient (automatically terminated) or resident (persistent):

```mermaid
stateDiagram-v2
    [*] --> Created: runPluginWithName()
    Created --> Running: loadPlugin()
    
    state Running {
        [*] --> CheckResident
        CheckResident --> Transient: resident == NO
        CheckResident --> Resident: resident == YES
        
        Transient --> [*]: end() called automatically
        Resident --> Registered: registerPlugin()
        Registered --> [*]: forceEnd() or document closes
    }
    
    Running --> [*]
```

Resident plugins call `makeResident()` from JavaScript, which registers them with the agent:

```objc
- (void)makeResident {
    _resident = YES;
    [_delegate.pluginAgent registerPlugin:self];
}
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:393-398]()

---

## Plugin Instance Lifecycle

### Creation and Initialization

```mermaid
sequenceDiagram
    participant Agent as BeatPluginAgent
    participant Plugin as BeatPlugin
    participant Manager as BeatPluginManager
    participant VM as JSVirtualMachine
    participant Context as JSContext
    
    Agent->>Manager: pluginWithName(name)
    Manager-->>Agent: BeatPluginData
    
    Agent->>Plugin: new BeatPlugin
    Plugin->>Plugin: init()
    Plugin->>VM: Create JSVirtualMachine
    Plugin->>Context: Create JSContext(vm)
    Plugin->>Context: setupErrorHandler()
    Plugin->>Context: setupRequire()
    Plugin->>Context: setObject(self, "Beat")
    
    Agent->>Plugin: loadPlugin(pluginData)
    Plugin->>Plugin: Store metadata (name, URL)
    Plugin->>Context: evaluateScript(pluginData.script)
    
    alt Has UI or is resident
        Context-->>Plugin: Keep running
    else No UI, not resident
        Plugin->>Plugin: end()
    end
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:113-133](), [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:213-241]()

### JavaScript Virtual Machine Setup

Each plugin receives an isolated `JSVirtualMachine` and `JSContext`:

```objc
- (void)setupVM
{
    _vm = [[JSVirtualMachine alloc] init];
    _context = [[JSContext alloc] initWithVirtualMachine:_vm];
    
    [self setupErrorHandler];
    [self setupRequire];
    
    [_context setObject:self forKeyedSubscript:@"Beat"];
}
```

**Key isolation features:**
- Separate virtual machine per plugin prevents interference
- Exception handlers route errors to `BeatConsole`
- `require()` function enables module imports

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:123-133]()

### Error Handling

```mermaid
graph LR
    Exception["JavaScript Exception"]
    Handler["Exception Handler Block"]
    Console["BeatConsole.shared"]
    Log["Console Log View"]
    
    Exception --> Handler
    Handler --> Console
    Console --> Log
    
    Handler -->|"Opens if closed"| Console
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:138-146]()

### Require System

The `require()` function allows plugins to import JavaScript modules:

```mermaid
graph TB
    Require["require('module.js')"]
    CheckPlugin["Check plugin container"]
    CheckBundle["Check app bundle"]
    Import["importScript(path)"]
    Evaluate["context.evaluateScript()"]
    
    Require --> CheckPlugin
    CheckPlugin -->|"File exists"| Import
    CheckPlugin -->|"Not found"| CheckBundle
    CheckBundle -->|"Found"| Import
    CheckBundle -->|"Not found"| Error["Throw exception"]
    Import --> Evaluate
```

Implementation:

```objc
self.context[@"require"] = ^(NSString *path) {
    NSString *modulePath = [[BeatPluginManager.sharedManager pathForPlugin:weakSelf.pluginName] 
                            stringByAppendingPathComponent:path];
    modulePath = [weakSelf resolvePath:modulePath];
    
    if(![NSFileManager.defaultManager fileExistsAtPath:modulePath]) {
        // Try app bundle
        NSURL *url = [bundle URLForResource:path.lastPathComponent withExtension:@"js"];
        if (url == nil) {
            weakSelf.context.exception = [JSValue valueWithNewErrorFromMessage:message 
                                                                     inContext:weakSelf.context];
            return;
        }
        modulePath = url.path;
    }
    
    [weakSelf importScript:modulePath];
};
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:159-185]()

---

## Plugin Termination

### Termination Paths

```mermaid
stateDiagram-v2
    Running --> TerminationRequested
    
    state TerminationRequested {
        [*] --> CheckCallbacks
        CheckCallbacks --> HasCallbacks: callbacksRemaining > 0
        CheckCallbacks --> CanTerminate: callbacksRemaining == 0
        
        HasCallbacks --> SetFlag: terminateAfterCallback = YES
        SetFlag --> [*]: Wait
        
        CanTerminate --> Cleanup
    }
    
    state Cleanup {
        [*] --> CloseWindows
        CloseWindows --> StopTimers
        StopTimers --> ClearObservables
        ClearObservables --> RemoveFromAgent
        RemoveFromAgent --> NullProperties
        NullProperties --> [*]
    }
    
    Cleanup --> [*]
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:323-365]()

### Termination Methods

| Method | Use Case | Behavior |
|--------|----------|----------|
| `end()` | Normal termination | Waits for callbacks, then cleans up |
| `forceEnd()` | User disables plugin | Immediate cleanup, ignores callbacks |
| `restart()` | Plugin requests restart | Calls `end()`, then re-runs |

### Callback Management

Plugins must wait for all callbacks to complete before terminating:

```objc
- (void)runCallback:(JSValue*)callback withArguments:(NSArray*)arguments
{
    if (!callback || callback.isUndefined) return;
    
    dispatch_async(dispatch_get_main_queue(), ^{
        self.callbacksRemaining += 1;
        [callback callWithArguments:arguments];
        self.callbacksRemaining -= 1;
        
        if (self.terminateAfterCallback && self.callbacksRemaining == 0) {
            [self end];
        }
    });
}
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:368-384]()

### Cleanup Sequence

```objc
- (void)end
{
    if (self.callbacksRemaining > 0) {
        _terminateAfterCallback = YES;
        return;
    }
    
    _terminating = YES;
    
    [self closeWindows];
    [self stopBackgroundInstances];  // Timers, speech synth
    [self clearMenus];               // macOS only
    [self clearObservables];
    
    // Null all properties
    self.plugin = nil;
    self.pluginData = nil;
    self.vm = nil;
    self.context = nil;
    self.updateTextMethod = nil;
    // ... (all listener methods)
    
    if (_resident) [_delegate.pluginAgent deregisterPlugin:self];
}
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:323-365]()

---

## Plugin Types and Behaviors

### Type Classification

```mermaid
graph TB
    Plugin["BeatPlugin Instance"]
    
    subgraph Types["Plugin Types (from metadata)"]
        Tool["ToolPlugin<br/>Menu item actions"]
        Import["ImportPlugin<br/>File format import"]
        Export["ExportPlugin<br/>File format export"]
        Standalone["StandalonePlugin<br/>No document needed"]
        Internal["InternalPlugin<br/>Built-in, not visible"]
        Style["StylePlugin<br/>CSS stylesheets"]
    end
    
    Plugin -.-> Tool
    Plugin -.-> Import
    Plugin -.-> Export
    Plugin -.-> Standalone
    Plugin -.-> Internal
    Plugin -.-> Style
    
    subgraph Behaviors["Runtime Behaviors"]
        Transient["Transient<br/>Auto-terminates"]
        Resident["Resident<br/>Stays in memory"]
    end
    
    Plugin --> Transient
    Plugin --> Resident
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.h:14-21]()

### Import/Export Plugin Execution

These plugins register callbacks instead of executing immediately:

```mermaid
sequenceDiagram
    participant User
    participant PM as BeatPluginManager
    participant Plugin as BeatPlugin
    participant Panel as File Panel
    participant Callback as exportCallback/importCallback
    
    User->>PM: runStandalonePlugin(menuItem)
    PM->>Plugin: loadPlugin(pluginData)
    Plugin->>Plugin: evaluateScript()
    Note over Plugin: Script registers callback:<br/>exportCallback = function(path) {...}
    Plugin-->>PM: Returns (no immediate action)
    
    alt Export Plugin
        PM->>Panel: NSSavePanel.new
        Panel-->>User: Show file picker
        User->>Panel: Select path
        Panel->>PM: Completion handler
        PM->>Callback: Call with selected path
    else Import Plugin
        PM->>Panel: NSOpenPanel.new
        Panel-->>User: Show file picker
        User->>Panel: Select file
        Panel->>PM: Completion handler
        PM->>Callback: Call with selected path
    end
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m:355-402]()

### Resident Plugin Registration

```mermaid
sequenceDiagram
    participant Script as Plugin JavaScript
    participant Plugin as BeatPlugin
    participant Agent as BeatPluginAgent
    participant Delegate as BeatPluginDelegate
    
    Script->>Plugin: Beat.makeResident()
    Plugin->>Plugin: Set resident = YES
    Plugin->>Agent: registerPlugin(self)
    Agent->>Agent: Add to residentPlugins array
    Agent->>Delegate: Document maintains reference
    
    Note over Plugin: Plugin stays in memory until:<br/>1. User disables it<br/>2. Document closes<br/>3. Plugin calls end()
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:393-398]()

---

## Plugin Restoration

### Saving Plugin State

When a document is saved, active resident plugins are recorded in `BeatDocumentSettings`:

```mermaid
graph LR
    Save["Document Save"]
    Collect["collectSettings()"]
    Settings["BeatDocumentSettings"]
    Plugins["plugins: [String]"]
    JSON["JSON in file footer"]
    
    Save --> Collect
    Collect --> Settings
    Settings --> Plugins
    Plugins --> JSON
    
    subgraph "Plugin State"
        Names["Plugin names"]
        Restorable["restorable flag"]
    end
```

Only plugins with `restorable = true` are saved (default is `true` unless the plugin is in a container).

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:113-121]()

### Restoring on Document Load

```mermaid
sequenceDiagram
    participant Doc as Document
    participant Settings as BeatDocumentSettings
    participant Agent as BeatPluginAgent
    participant PM as BeatPluginManager
    participant Plugin as BeatPlugin
    
    Doc->>Settings: Load from file
    Settings-->>Doc: plugins: [String]
    Doc->>Agent: Restore plugins
    
    loop For each plugin name
        Agent->>PM: pluginWithName(name)
        PM-->>Agent: BeatPluginData
        Agent->>Plugin: Create and run
        Plugin->>Plugin: Execute script
        alt Plugin is resident
            Plugin->>Agent: registerPlugin(self)
        end
    end
```

The restoration happens after the document is fully loaded and parsed, ensuring the plugin has access to a valid document state.

### Disabling Restoration

Plugins in containers are not restorable by default:

```objc
+ (BeatPlugin*)withContainer:(id<BeatPluginContainer>)container 
                     delegate:(id<BeatPluginDelegate>)delegate
{
    BeatPlugin* plugin = BeatPlugin.new;
    plugin.delegate = delegate;
    plugin.container = container;
    plugin.restorable = false;  // Container manages lifecycle
    
    return plugin;
}
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:90-98]()

---

## Background Instances

### Timer Management

Plugins can create timers that must be cleaned up on termination:

```objc
@property (nonatomic) NSMutableArray<BeatPluginTimer*>* timers;

- (void)stopBackgroundInstances
{
    for (BeatPluginTimer *timer in _timers) {
        [timer invalidate];
    }
    [_timers removeAllObjects];
    _timers = nil;
    
    [self killSynths];  // macOS: Stop speech synthesis
}
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:310-320]()

### Speech Synthesis (macOS only)

```mermaid
graph TB
    Plugin["BeatPlugin"]
    Create["speakSynth()"]
    Synth["BeatSpeak instance"]
    Array["_speakSynths array"]
    Cleanup["killSynths()"]
    
    Plugin --> Create
    Create --> Synth
    Synth --> Array
    Plugin --> Cleanup
    Cleanup --> Array
    Cleanup -->|"stopSpeaking()"| Synth
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:425-446]()

---

## Summary

The plugin lifecycle in Beat involves three management layers working together:

1. **BeatPluginManager** discovers plugins from multiple sources, handles installation/updates, and provides metadata
2. **BeatPluginAgent** manages plugin instances for each document, maintaining resident plugins and handling restoration
3. **BeatPlugin** instances execute with isolated JavaScript contexts, managing their own lifecycle, callbacks, and cleanup

Key lifecycle events:
- **Discovery**: Plugins scanned from bundle and user directories at app launch
- **Creation**: Isolated JSVirtualMachine and JSContext created per plugin
- **Execution**: Script evaluated; plugin auto-terminates unless UI/resident
- **Resident Registration**: Plugins can call `makeResident()` to persist
- **Termination**: Waits for callbacks, cleans up timers/windows/menus, nulls context
- **Restoration**: Resident plugins restored from document settings on load

This architecture ensures plugins are isolated, manageable, and can't interfere with each other or leave resources dangling after termination.

---

# Page: JavaScript Bridge and API

# JavaScript Bridge and API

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
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h](Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h)
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m](Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m)
- Frameworks/BeatPlugins/BeatPlugins.xcodeproj/project.pbxproj
- [Frameworks/BeatPlugins/BeatPlugins/API object wrappers/BeatPluginTimer.h](Frameworks/BeatPlugins/BeatPlugins/API object wrappers/BeatPluginTimer.h)
- Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.h
- Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m
- Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.h
- Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m
- Frameworks/BeatPlugins/BeatPlugins/Console/BeatConsole.m
- [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginContainer.swift](Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginContainer.swift)
- [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift](Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift)
- [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/iOS UI/BeatPluginHTMLViewController.swift](Frameworks/BeatPlugins/BeatPlugins/Plugin UI/iOS UI/BeatPluginHTMLViewController.swift)
- [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/macOS UI/HTML window/BeatPluginHTMLPanel.swift](Frameworks/BeatPlugins/BeatPlugins/Plugin UI/macOS UI/HTML window/BeatPluginHTMLPanel.swift)

</details>



This page describes how Beat's plugin system creates an isolated JavaScript execution environment and exposes native functionality through a JavaScript API. The bridge enables plugins to interact with documents, manipulate text, create UI, and respond to editor events.

For information about plugin lifecycle and management, see [5.1](#5.1). For plugin UI capabilities, see [5.3](#5.3).

---

## Purpose and Scope

The JavaScript bridge provides a secure, sandboxed environment for executing plugin code with access to Beat's document and editor functionality. Each plugin runs in an isolated `JSVirtualMachine` with its own `JSContext`, preventing interference between plugins while exposing a controlled API surface through JavaScriptCore's `JSExport` protocol mechanism.

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:1-133](), [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.h:69-225]()

---

## Bridge Architecture

The plugin bridge consists of three layers: the JavaScript runtime environment, the bridge object that exposes native functionality, and the underlying document/editor system.

### System Overview

```mermaid
graph TB
    subgraph "JavaScript Layer"
        PluginJS["Plugin JavaScript Code"]
        BeatAPI["Beat API Object<br/>(exposed as 'Beat')"]
        JSModules["Imported Modules<br/>(via require())"]
    end
    
    subgraph "Bridge Layer"
        JSContext["JSContext<br/>Execution Environment"]
        VM["JSVirtualMachine<br/>Isolated Runtime"]
        BeatPlugin["BeatPlugin Instance<br/>Bridge Object"]
        Exports["BeatPluginExports Protocol<br/>API Surface Definition"]
    end
    
    subgraph "Native Layer"
        EditorDelegate["BeatEditorDelegate<br/>Document Interface"]
        Parser["ContinuousFountainParser<br/>Document Model"]
        TextIO["BeatTextIO<br/>Text Manipulation"]
        Formatting["BeatEditorFormatting<br/>Styling"]
        WebView["WKWebView<br/>HTML UI"]
    end
    
    PluginJS --> BeatAPI
    JSModules --> PluginJS
    BeatAPI --> JSContext
    JSContext --> VM
    JSContext --> BeatPlugin
    BeatPlugin --> Exports
    
    BeatPlugin --> EditorDelegate
    BeatPlugin --> TextIO
    BeatPlugin --> Formatting
    BeatPlugin --> WebView
    
    EditorDelegate --> Parser
    EditorDelegate --> TextIO
    EditorDelegate --> Formatting
    
    style VM fill:#f9f9f9
    style BeatPlugin fill:#e1f5ff
    style Exports fill:#fff3cd
```

**Key Components:**

- **JSVirtualMachine**: Created per plugin instance [BeatPlugin.m:126](). Provides memory isolation between plugins.
- **JSContext**: JavaScript execution context [BeatPlugin.m:127](). Contains the global scope for plugin code.
- **BeatPlugin**: Native bridge object exposed as `Beat` in JavaScript [BeatPlugin.m:132](). Implements `BeatPluginExports` protocol.
- **BeatPluginExports**: Protocol defining API surface [BeatPlugin.h:71-225](). Methods marked with `JSExport` become accessible from JavaScript.

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:113-133](), [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.h:71-225]()

---

## JavaScript Environment Initialization

Each plugin receives a fresh JavaScript environment with Beat-specific extensions and error handling.

### Environment Setup Flow

```mermaid
sequenceDiagram
    participant Agent as BeatPluginAgent
    participant Plugin as BeatPlugin
    participant VM as JSVirtualMachine
    participant Context as JSContext
    participant ErrorHandler as Error Handler
    participant Require as require() System
    
    Agent->>Plugin: init
    Plugin->>Plugin: setupVM()
    Plugin->>VM: alloc init
    Plugin->>Context: initWithVirtualMachine(vm)
    Plugin->>ErrorHandler: setupErrorHandler()
    ErrorHandler->>Context: setExceptionHandler(block)
    Plugin->>Require: setupRequire()
    Require->>Context: context["require"] = block
    Plugin->>Context: setObject:self forKey:"Beat"
    
    Note over Plugin,Context: Environment ready
    
    Plugin->>Plugin: loadPlugin(pluginData)
    Plugin->>Context: evaluateScript(pluginString)
    Context-->>Plugin: Execution complete
```

**Initialization Steps:**

1. **VM Creation** [BeatPlugin.m:126](): Creates isolated `JSVirtualMachine` for memory separation
2. **Context Setup** [BeatPlugin.m:127](): Initializes `JSContext` within the VM
3. **Error Handler** [BeatPlugin.m:138-146](): Configures exception handling that logs to `BeatConsole`
4. **Require System** [BeatPlugin.m:159-185](): Implements CommonJS-style module loading
5. **Beat Object** [BeatPlugin.m:132](): Injects `self` as global `Beat` object in JavaScript scope

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:123-133](), [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:136-185]()

---

## Module Loading System

Plugins can import JavaScript modules using a `require()` function similar to Node.js.

### Module Resolution

```mermaid
graph TB
    RequireCall["require('module.js')"]
    
    CheckPlugin{"File in<br/>Plugin Bundle?"}
    PluginPath["Plugin Container Path<br/>pluginURL + path"]
    
    CheckApp{"File in<br/>App Bundle?"}
    AppBundle["App Bundle Path<br/>NSBundle URLForResource"]
    
    Error["Throw Exception"]
    
    Load["importScript(path)<br/>evaluateScript(contents)"]
    
    RequireCall --> CheckPlugin
    CheckPlugin -->|Yes| PluginPath
    CheckPlugin -->|No| CheckApp
    CheckApp -->|Yes| AppBundle
    CheckApp -->|No| Error
    
    PluginPath --> Load
    AppBundle --> Load
```

**Resolution Logic:**

1. **Plugin Container** [BeatPlugin.m:166-167](): Attempts to find module in plugin's folder using `BeatPluginManager.pathForPlugin`
2. **App Bundle** [BeatPlugin.m:172](): Falls back to app bundle resources if not found in plugin container
3. **Script Import** [BeatPlugin.m:188-199](): Reads file contents and evaluates in current context
4. **Error Reporting** [BeatPlugin.m:175-176](): Throws JavaScript exception if module not found

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:159-199]()

---

## API Surface

The Beat API is exposed through the `BeatPluginExports` protocol and multiple category extensions. The API is organized into functional domains.

### Core API Categories

| Category | File | Purpose |
|----------|------|---------|
| Plugin Control | BeatPlugin.m | Lifecycle management (`end()`, `restart()`, `makeResident()`) |
| Editor Access | BeatPlugin+Editor | Text manipulation, selection, line/scene lookup |
| Parser Integration | BeatPlugin+Parser | Access to parsed document structure |
| Formatting | BeatPlugin.m | Apply styles, reformat lines, manage revisions |
| UI Creation | BeatPlugin+HTMLViews | Create HTML panels and windows |
| Modals | BeatPlugin+Modals | Native alert/prompt/confirm dialogs |
| File I/O | BeatPlugin+FileIO | Read/write files with user permission |
| Listeners | BeatPlugin+Listeners | Register callbacks for document events |
| Timers | BeatPlugin+Timer | Schedule background tasks |
| Pagination | BeatPlugin.m | Access page layout and pagination manager |
| Logging | BeatPlugin+Logging | Console output and debugging |

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.h:71-225]()

### API Export Mechanism

```mermaid
graph LR
    subgraph "Objective-C"
        Protocol["BeatPluginExports<br/>@protocol + JSExport"]
        Methods["Exported Methods<br/>@interface implementation"]
        Plugin["BeatPlugin Instance"]
    end
    
    subgraph "JavaScriptCore Bridge"
        JSExport["JSExport Mechanism"]
        MethodMap["Method Name Mapping"]
        TypeConversion["Automatic Type Conversion"]
    end
    
    subgraph "JavaScript"
        BeatObj["Beat Object<br/>(global)"]
        APIMethods["Beat.method()<br/>Beat.property"]
        JSValues["JavaScript Values"]
    end
    
    Protocol --> JSExport
    Methods --> Plugin
    Plugin --> JSExport
    
    JSExport --> MethodMap
    MethodMap --> TypeConversion
    
    TypeConversion --> BeatObj
    BeatObj --> APIMethods
    APIMethods --> JSValues
```

**Export Process:**

1. **Protocol Definition** [BeatPlugin.h:71](): Methods declared in `@protocol BeatPluginExports <JSExport>`
2. **Implementation** [BeatPlugin.m](): Concrete implementations in `@implementation BeatPlugin`
3. **Injection** [BeatPlugin.m:132](): Plugin instance set as `Beat` object via `setObject:forKeyedSubscript:`
4. **Automatic Bridging**: JavaScriptCore converts Objective-C types to/from JavaScript types

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.h:71-225](), [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:132]()

---

## Document and Editor Access

Plugins access document content and editor state through the `BeatEditorDelegate` protocol, which is implemented by both macOS `Document` and iOS `BeatDocumentViewController`.

### Editor API Surface

```mermaid
graph TB
    BeatAPI["Beat Object<br/>(JavaScript)"]
    
    subgraph "Document Access"
        Text["getText()<br/>setText(string)<br/>getAttributedText()"]
        Selection["getSelectedRange()<br/>setSelectedRange(loc,len)"]
        Lines["currentLine<br/>currentScene<br/>lineAt(position)"]
    end
    
    subgraph "Text Manipulation"
        Add["addString(string, index)"]
        Replace["replaceRange(range, string)"]
        Remove["removeRange(range)"]
        Move["moveScene(scene, from, to)"]
    end
    
    subgraph "Parser Access"
        Parse["parser.lines<br/>parser.outline<br/>parser.scenes"]
        LineProps["line.type<br/>line.string<br/>line.range"]
    end
    
    subgraph "Formatting"
        Format["reformat(line)<br/>reformatRange(loc, len)"]
        Styles["setStylesheet(name)<br/>editorStyles<br/>styles"]
    end
    
    BeatAPI --> Text
    BeatAPI --> Selection
    BeatAPI --> Lines
    BeatAPI --> Add
    BeatAPI --> Replace
    BeatAPI --> Remove
    BeatAPI --> Move
    BeatAPI --> Parse
    BeatAPI --> Format
```

**Key Methods:**

- **Text Access** [BeatPlugin+Editor.m](): `getText()` returns full document text, `setText()` replaces entire content
- **Selection** [BeatDocumentBaseController.m:577-597](): `getSelectedRange()` and `setSelectedRange()` for cursor manipulation
- **Line Access** [BeatDocumentBaseController.m:330-348](): `currentLine` property returns `Line` object at cursor position
- **Parser** [BeatPlugin+Parser.m](): Access to `ContinuousFountainParser` and its parsed `lines` array
- **Text Operations** [BeatCore/BeatTextIO.m](): All text modifications go through `BeatTextIO` for proper undo/redo

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin+Editor.h](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:329-597]()

---

## Two-Way Communication

The bridge supports both JavaScript calling native code and native code invoking JavaScript callbacks.

### JavaScript → Native

```mermaid
sequenceDiagram
    participant JS as JavaScript Code
    participant Context as JSContext
    participant Bridge as JSExport Bridge
    participant Plugin as BeatPlugin
    participant Delegate as BeatEditorDelegate
    
    JS->>Context: Beat.setText("new text")
    Context->>Bridge: Type conversion
    Bridge->>Plugin: setText:
    Plugin->>Delegate: [textView setText:]
    Delegate-->>Plugin: void
    Plugin-->>Bridge: void
    Bridge-->>Context: undefined
    Context-->>JS: undefined
```

**Call Flow:**

1. **Method Invocation**: JavaScript calls method on `Beat` object
2. **Type Conversion**: JavaScriptCore converts JS types to Objective-C types
3. **Bridge Dispatch**: `JSExport` mechanism routes to correct Objective-C method
4. **Native Execution**: BeatPlugin method executes, often delegating to `BeatEditorDelegate`
5. **Return Conversion**: Return values converted back to JavaScript types

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m]()

### Native → JavaScript (Callbacks)

```mermaid
sequenceDiagram
    participant Plugin as BeatPlugin
    participant JSValue as JSValue (callback)
    participant Context as JSContext
    participant JS as JavaScript Function
    
    Note over Plugin: Event occurs<br/>(e.g., text changed)
    
    Plugin->>Plugin: Check if callback defined
    Plugin->>JSValue: callWithArguments([args])
    JSValue->>Context: Execute in context
    Context->>JS: function(args)
    JS-->>Context: return value
    Context-->>JSValue: JSValue result
    JSValue-->>Plugin: return value
```

**Callback Mechanism:**

1. **Storage** [BeatPlugin.h:399-407](): Callbacks stored as `JSValue` properties (e.g., `updateTextMethod`, `sheetCallback`)
2. **Validation** [BeatPlugin.m:370](): Check `!callback.isUndefined` before calling
3. **Invocation** [BeatPlugin.m:376](): Use `[callback callWithArguments:arguments]` to execute
4. **Threading** [BeatPlugin.m:372](): Callbacks dispatched to main queue with `dispatch_async`
5. **Lifecycle** [BeatPlugin.m:374-382](): Track remaining callbacks to prevent premature plugin termination

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:367-384](), [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.h:399-407]()

---

## HTML View Message Passing

Plugins can create HTML-based UI using `WKWebView`. Communication between the web view and native code uses `WKScriptMessageHandler`.

### Message Handler Architecture

```mermaid
graph TB
    subgraph "HTML/JavaScript"
        HTMLJS["window.webkit.messageHandlers"]
        Handlers["sendData.postMessage(data)<br/>call.postMessage(method)<br/>log.postMessage(message)"]
    end
    
    subgraph "Bridge"
        ContentController["WKUserContentController"]
        MessageHandler["WKScriptMessageHandler"]
    end
    
    subgraph "Native Plugin"
        Plugin["BeatPlugin Instance"]
        Methods["Objective-C Methods"]
        Callbacks["JavaScript Callbacks"]
    end
    
    HTMLJS --> Handlers
    Handlers --> ContentController
    ContentController --> MessageHandler
    
    MessageHandler --> Plugin
    Plugin --> Methods
    Plugin --> Callbacks
```

**Message Handlers:**

Registered in `BeatPluginWebView.create()` [BeatPluginWebView.swift:54-60]():

| Handler | Purpose | Implementation |
|---------|---------|----------------|
| `sendData` | Send data from HTML to plugin and close panel | `BeatPlugin+HTMLViews.m` |
| `call` | Invoke plugin method from HTML | `BeatPlugin+HTMLViews.m` |
| `callAndWait` | Synchronous method call (macOS 11+/iOS 15+) | `BeatPlugin+HTMLViews.m` |
| `log` | Log messages to console from HTML | `BeatPlugin+Logging.m` |

**Message Flow:**

1. **HTML Side** [Plugin HTML template.html](): JavaScript calls `window.webkit.messageHandlers.call.postMessage({method: "doSomething", arguments: [1, 2, 3]})`
2. **Native Receipt** [BeatPlugin+HTMLViews.m](): `userContentController:didReceiveScriptMessage:` receives message
3. **Method Dispatch** [BeatPlugin+HTMLViews.m](): Parses message body and invokes corresponding plugin method
4. **Callback Return** [BeatPlugin+HTMLViews.m](): If callback ID provided, executes JavaScript callback with result

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:54-60](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/Plugin HTML template.html]()

---

## Event Listeners

Plugins can register callbacks to be notified of document events. Listeners are managed through boolean flags and `JSValue` properties.

### Listener Types

```mermaid
graph LR
    subgraph "Document Events"
        TextChange["Text Changed<br/>lastChangedRange"]
        SelectionChange["Selection Changed<br/>selectedRange"]
        OutlineChange["Outline Changed<br/>outline, changes"]
        SceneIndex["Scene Index Updated<br/>currentScene"]
        PreviewFinish["Pagination Complete<br/>operation, indices"]
        DocumentSaved["Document Saved"]
    end
    
    subgraph "Plugin Callbacks"
        TextMethod["updateTextMethod<br/>function(range)"]
        SelectionMethod["updateSelectionMethod<br/>function(range)"]
        OutlineMethod["updateOutlineMethod<br/>function(outline)"]
        SceneMethod["updateSceneMethod<br/>function(scene)"]
        PreviewMethod["updatePreviewMethod<br/>function(operation)"]
        SavedCallback["documentSavedCallback<br/>function()"]
    end
    
    subgraph "Disable Flags"
        DisableText["onTextChangeDisabled"]
        DisableSelection["onSelectionChangeDisabled"]
        DisableOutline["onOutlineChangeDisabled"]
        DisableScene["onSceneIndexUpdateDisabled"]
        DisablePreview["onPreviewFinishedDisabled"]
    end
    
    TextChange --> TextMethod
    SelectionChange --> SelectionMethod
    OutlineChange --> OutlineMethod
    SceneIndex --> SceneMethod
    PreviewFinish --> PreviewMethod
    DocumentSaved --> SavedCallback
    
    DisableText -.->|blocks| TextMethod
    DisableSelection -.->|blocks| SelectionMethod
    DisableOutline -.->|blocks| OutlineMethod
    DisableScene -.->|blocks| SceneMethod
    DisablePreview -.->|blocks| PreviewMethod
```

**Listener Management:**

1. **Registration** [BeatPlugin+Listeners.m](): Plugin sets `JSValue` property (e.g., `updateTextMethod = jsFunction`)
2. **Event Trigger** [BeatDocumentBaseController.m:320](): Document calls `[pluginAgent updatePlugins:range]` on text change
3. **Callback Check** [BeatPlugin+Listeners.m](): Plugin checks if method defined and flag not disabled
4. **Invocation** [BeatPlugin+Listeners.m](): Calls `[callback callWithArguments:...]` if enabled

**Disable Flags:**

Plugins can set boolean flags to temporarily disable listeners [BeatPlugin.h:119-123]():
- `onTextChangeDisabled`
- `onSelectionChangeDisabled`
- `onOutlineChangeDisabled`
- `onSceneIndexUpdateDisabled`
- `onPreviewFinishedDisabled`

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin+Listeners.h](), [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin+Listeners.m](), [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.h:119-123]()

---

## Error Handling and Debugging

The bridge includes comprehensive error handling and logging infrastructure for plugin development.

### Error Handler Setup

```mermaid
sequenceDiagram
    participant Plugin as BeatPlugin
    participant Context as JSContext
    participant Handler as Exception Handler Block
    participant Console as BeatConsole (Singleton)
    
    Plugin->>Context: setupErrorHandler()
    Plugin->>Handler: Create block capturing self
    Plugin->>Context: setExceptionHandler(handler)
    
    Note over Context: JavaScript error occurs
    
    Context->>Handler: exception: JSValue
    Handler->>Console: openConsole()
    Handler->>Console: logError(exception, context, pluginName)
    Console->>Console: Display error with formatting
```

**Error Handler Implementation:**

The error handler [BeatPlugin.m:138-146]() captures:
- Weak reference to document delegate
- Weak reference to plugin instance
- Opens `BeatConsole` automatically on error
- Logs error with plugin name and context

**Console Integration:**

`BeatConsole` [BeatConsole.m]() provides:
- **Singleton Access** [BeatConsole.m:44-51](): `[BeatConsole shared]` returns global console instance
- **Context Switching** [BeatConsole.m:78-82](): Automatically switches to document that generated error
- **Log Storage** [BeatConsole.m:151-155](): Maintains separate log for each document by UUID
- **REPL** [BeatConsole.m](): Interactive JavaScript execution for debugging

**Custom Error Handlers:**

Plugins can replace the default error handler [BeatPlugin.m:149-153]():
```objc
- (void)replaceErrorHandler:(void (^)(JSValue* exception))block {
    [_context setExceptionHandler:^(JSContext *context, JSValue *exception) {
        block(exception);
    }];
}
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:138-153](), [Frameworks/BeatPlugins/BeatPlugins/Console/BeatConsole.m]()

---

## Memory Management and Lifecycle

Proper cleanup of JavaScript contexts and prevention of retain cycles is critical for plugin stability.

### Plugin Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: init
    Created --> VMSetup: setupVM()
    VMSetup --> Loaded: loadPlugin(data)
    Loaded --> Running: runScript()
    
    Running --> Running: Method calls
    Running --> Callbacks: Event occurs
    Callbacks --> Running: Callback completes
    
    Running --> Terminating: end() called
    Terminating --> CheckCallbacks: Check callbacksRemaining
    
    CheckCallbacks --> Terminating: > 0, wait
    CheckCallbacks --> Cleanup: = 0, proceed
    
    Cleanup --> CloseWindows: closeWindows()
    CloseWindows --> StopTimers: stopBackgroundInstances()
    StopTimers --> ClearObservers: clearObservables()
    ClearObservers --> NullProperties: Set properties to nil
    NullProperties --> Deregister: [agent deregisterPlugin]
    Deregister --> [*]
    
    Running --> ForceCleanup: forceEnd()
    ForceCleanup --> Cleanup
```

**Lifecycle Stages:**

1. **Creation** [BeatPlugin.m:113-121](): `init` allocates plugin instance
2. **VM Setup** [BeatPlugin.m:123-133](): Creates `JSVirtualMachine` and `JSContext`
3. **Loading** [BeatPlugin.m:213-227](): Loads plugin data and sets properties
4. **Execution** [BeatPlugin.m:230-241](): Runs JavaScript code via `evaluateScript`
5. **Termination** [BeatPlugin.m:323-365](): Cleans up resources and nulls references

**Callback Lifecycle:**

The plugin must wait for all callbacks to complete before terminating [BeatPlugin.m:367-384]():
- `callbacksRemaining` counter tracks active callbacks
- Incremented before callback invocation
- Decremented after callback completes
- If `terminateAfterCallback` is `true` and counter reaches 0, calls `end()`

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:113-365]()

### Weak References and Retain Cycles

```mermaid
graph TB
    Plugin["BeatPlugin<br/>(strong)"]
    Context["JSContext<br/>(strong)"]
    VM["JSVirtualMachine<br/>(strong)"]
    Delegate["BeatEditorDelegate<br/>(weak)"]
    
    ErrorBlock["Error Handler Block"]
    WeakDoc["__weak delegate"]
    WeakSelf["__weak plugin"]
    
    CallbackBlock["Callback Block"]
    WeakSelfCB["__weak self"]
    
    Plugin --> Context
    Plugin --> VM
    Plugin -.weak.-> Delegate
    
    Context --> ErrorBlock
    ErrorBlock --> WeakDoc
    ErrorBlock --> WeakSelf
    
    Plugin --> CallbackBlock
    CallbackBlock --> WeakSelfCB
    
    style Plugin fill:#e1f5ff
    style Delegate fill:#fff3cd
    style WeakDoc fill:#ffe1e1
    style WeakSelf fill:#ffe1e1
    style WeakSelfCB fill:#ffe1e1
```

**Retain Cycle Prevention:**

1. **Weak Delegate** [BeatPlugin.h:332](): `@property (weak) id<BeatPluginDelegate> delegate` prevents cycle
2. **Weak Block Captures** [BeatPlugin.m:139-140](): Error handler uses `__weak` references to document and plugin
3. **Callback Blocks** [BeatPlugin.m:159-163](): `require()` block captures weak `self`
4. **Container Weak Reference** [BeatPlugin.h:343](): `@property (weak) id<BeatPluginContainer> container`

**Cleanup Process:**

The `end()` method [BeatPlugin.m:323-365]() performs comprehensive cleanup:
1. Close all windows [BeatPlugin.m:334]()
2. Stop timers [BeatPlugin.m:337]()
3. Clear menus (macOS) [BeatPlugin.m:342]()
4. Remove widget views (macOS) [BeatPlugin.m:345]()
5. Clear observables [BeatPlugin.m:349]()
6. Null plugin data [BeatPlugin.m:351-352]()
7. Null VM and context [BeatPlugin.m:353-354]()
8. Clear listener methods [BeatPlugin.m:357-361]()
9. Deregister from agent [BeatPlugin.m:364]()

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:323-365](), [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.h:332-343]()

---

## Type Conversion

JavaScriptCore automatically converts between JavaScript and Objective-C types following specific rules.

### Conversion Table

| JavaScript Type | Objective-C Type | Notes |
|-----------------|------------------|-------|
| `undefined` | `nil` | |
| `null` | `NSNull` | Not `nil` |
| `boolean` | `NSNumber` | `@YES` or `@NO` |
| `number` | `NSNumber` | |
| `string` | `NSString` | |
| `object` | `NSDictionary` | Plain objects |
| `Array` | `NSArray` | |
| `Date` | `NSDate` | |
| `function` | `JSValue` | Block representation |
| Custom objects | `JSValue` | Wrapped native objects |

**Special Conversions:**

- **Block/Callback**: JavaScript functions become `JSValue` objects with `callWithArguments:` method
- **NSRange**: Exposed as object with `location` and `length` properties
- **Enums**: Exported as integers
- **Structs**: Not directly supported, use arrays or objects

**JSExport Macro** [BeatPlugin.h:94-96]():

For methods with multiple parameters, use `JSExportAs` to specify parameter names:
```objc
JSExportAs(setRawDocumentSetting, 
    - (void)setRawDocumentSetting:(NSString*)settingName 
                          setting:(id)value);
```

This exposes as `Beat.setRawDocumentSetting(settingName, setting)` in JavaScript.

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.h:71-225]()

---

## Security and Sandboxing

Each plugin runs in an isolated environment with controlled access to system resources.

### Isolation Boundaries

```mermaid
graph TB
    subgraph "Plugin A"
        VMA["JSVirtualMachine A"]
        ContextA["JSContext A"]
        PluginA["BeatPlugin A"]
    end
    
    subgraph "Plugin B"
        VMB["JSVirtualMachine B"]
        ContextB["JSContext B"]
        PluginB["BeatPlugin B"]
    end
    
    subgraph "Shared Resources"
        Document["BeatEditorDelegate<br/>(Single Document)"]
        FileSystem["File System<br/>(User Approved)"]
        Pasteboard["Pasteboard"]
    end
    
    ContextA --> PluginA
    ContextB --> PluginB
    
    PluginA --> Document
    PluginB --> Document
    
    PluginA --> FileSystem
    PluginB --> FileSystem
    
    PluginA --> Pasteboard
    PluginB --> Pasteboard
    
    ContextA -.cannot access.-> ContextB
    VMA -.isolated.-> VMB
```

**Security Mechanisms:**

1. **VM Isolation** [BeatPlugin.m:126](): Each plugin has separate `JSVirtualMachine`, preventing cross-plugin interference
2. **Context Separation**: No shared global scope between plugins
3. **Controlled API**: Only methods in `BeatPluginExports` are accessible
4. **File Access**: File operations require user approval via system dialogs
5. **App Sandbox**: macOS sandboxing restricts file system access

**API Restrictions:**

Dangerous operations are intentionally excluded or restricted:
- No direct memory access
- No arbitrary Objective-C runtime manipulation (except `objc_call` which is marked dangerous)
- No access to other documents' plugin contexts
- No unrestricted file system access

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:113-133](), [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:597-636]()

---

# Page: Plugin UI System

# Plugin UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Frameworks/BeatPlugins/BeatPlugins.xcodeproj/project.pbxproj
- [Frameworks/BeatPlugins/BeatPlugins/API object wrappers/BeatPluginTimer.h](Frameworks/BeatPlugins/BeatPlugins/API object wrappers/BeatPluginTimer.h)
- Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.h
- Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m
- Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.h
- Frameworks/BeatPlugins/BeatPlugins/BeatPluginManager.m
- Frameworks/BeatPlugins/BeatPlugins/Console/BeatConsole.m
- [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginContainer.swift](Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginContainer.swift)
- [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift](Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift)
- [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/iOS UI/BeatPluginHTMLViewController.swift](Frameworks/BeatPlugins/BeatPlugins/Plugin UI/iOS UI/BeatPluginHTMLViewController.swift)
- [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/macOS UI/HTML window/BeatPluginHTMLPanel.swift](Frameworks/BeatPlugins/BeatPlugins/Plugin UI/macOS UI/HTML window/BeatPluginHTMLPanel.swift)

</details>



The plugin UI system enables plugins to create user interfaces using HTML, CSS, and JavaScript within native application windows. It provides a WebKit-based rendering engine with bidirectional communication between JavaScript code and the native plugin context, supporting both standalone windows and embedded container views across macOS and iOS platforms.

For information about the plugin execution environment and JavaScript API, see [JavaScript Bridge and API](#5.2). For plugin lifecycle management, see [Plugin Lifecycle and Management](#5.1).

---

## Architecture Overview

The plugin UI system uses `WKWebView` as its rendering foundation, wrapping it in platform-appropriate containers. Plugins write standard HTML/CSS/JavaScript which is injected with Beat-specific APIs for native communication.

```mermaid
graph TB
    subgraph "JavaScript Layer"
        HTML["HTML/CSS Content"]
        PluginJS["Plugin JavaScript Code"]
        InjectedAPI["Beat Injected API<br/>sendBeatData()<br/>beatCall()<br/>beatLog()"]
    end
    
    subgraph "WebKit Bridge"
        WKWebView["BeatPluginWebView<br/>WKWebView wrapper"]
        MessageHandlers["WKScriptMessageHandler<br/>• sendData<br/>• call<br/>• log<br/>• callAndWait"]
        Template["BeatPluginHTMLTemplate<br/>HTML wrapper"]
    end
    
    subgraph "Native Containers"
        macOSPanel["BeatPluginHTMLPanel<br/>NSPanel"]
        iOSVC["BeatPluginHTMLViewController<br/>UIViewController"]
        Container["BeatPluginContainer<br/>Embedded view"]
    end
    
    subgraph "Plugin Context"
        BeatPlugin["BeatPlugin<br/>JSContext owner"]
        JSContext["JSVirtualMachine<br/>JavaScript runtime"]
    end
    
    HTML --> Template
    PluginJS --> Template
    InjectedAPI --> Template
    Template --> WKWebView
    
    WKWebView --> MessageHandlers
    MessageHandlers --> BeatPlugin
    
    WKWebView --> macOSPanel
    WKWebView --> iOSVC
    WKWebView --> Container
    
    BeatPlugin --> JSContext
    BeatPlugin --> WKWebView
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:1-206](), [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:1-837]()

---

## Core Components

### BeatPluginWebView

`BeatPluginWebView` is the central WebKit wrapper that manages plugin HTML content and facilitates JavaScript-to-native communication.

| Component | Type | Responsibility |
|-----------|------|----------------|
| `BeatPluginWebView` | `WKWebView` subclass | Core web view with Beat-specific configuration |
| `BeatPluginWebViewExports` | Protocol | JavaScript-accessible methods (`setHTML`, `runJS`) |
| `BeatHTMLView` | Protocol | Common interface for all UI containers |
| Message Handlers | `WKScriptMessageHandler` | Named channels for JS→native calls |

**Initialization Flow:**

```mermaid
sequenceDiagram
    participant Plugin as BeatPlugin
    participant Factory as BeatPluginWebView.create()
    participant Config as WKWebViewConfiguration
    participant WebView as BeatPluginWebView
    participant Host as BeatPlugin (host)
    
    Plugin->>Factory: create(html, width, height, host)
    Factory->>Config: Initialize configuration
    Config->>Config: Add message handlers<br/>(sendData, call, log, callAndWait)
    Factory->>WebView: init(frame, configuration)
    Factory->>WebView: Set host reference
    WebView->>WebView: setHTML(content)
    WebView->>Host: Register as WKScriptMessageHandler
    Factory-->>Plugin: Return configured webView
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:38-91](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:48-91]()

#### Message Handler Registration

The web view registers four script message handlers during initialization:

```mermaid
graph LR
    subgraph "JavaScript Functions"
        sendData["sendBeatData()"]
        call["beatCall()"]
        log["beatLog()"]
        callWait["beatCallAndWait()"]
    end
    
    subgraph "WKUserContentController"
        handler1["'sendData' handler"]
        handler2["'call' handler"]
        handler3["'log' handler"]
        handler4["'callAndWait' handler"]
    end
    
    subgraph "BeatPlugin Methods"
        receive["userContentController:<br/>didReceiveScriptMessage:"]
        process["Process message.body"]
        execute["Execute in JSContext"]
    end
    
    sendData --> handler1
    call --> handler2
    log --> handler3
    callWait --> handler4
    
    handler1 --> receive
    handler2 --> receive
    handler3 --> receive
    handler4 --> receive
    
    receive --> process
    process --> execute
```

The `callAndWait` handler uses `WKContentWorld.page` (iOS 15.0+/macOS 11.0+) to enable synchronous-like behavior in JavaScript through promises.

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:54-60](), [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin+HTMLViews.h](), [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin+HTMLViews.m]()

#### HTML Content Loading

Content is loaded using one of two methods, depending on whether the plugin is a folder-based plugin with file access:

| Method | Condition | Implementation |
|--------|-----------|----------------|
| File URL | Plugin has `baseURL` | Creates temporary HTML file, loads with `loadFileURL(_:allowingReadAccessTo:)` |
| String | No `baseURL` | Loads directly with `loadHTMLString(_:baseURL:)` |

Temporary files are created with UUID-based names and cleaned up on web view deallocation.

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:137-162](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:94-106]()

---

## Platform-Specific Containers

### macOS: BeatPluginHTMLPanel

On macOS, plugins display in `NSPanel` instances that can be presented as sheets or floating windows.

```mermaid
graph TB
    Panel["BeatPluginHTMLPanel<br/>extends NSPanel"]
    WebView["BeatPluginWebView<br/>content view"]
    OKButton["OK Button<br/>ESC or Enter"]
    CancelButton["Cancel Button<br/>Optional"]
    
    Panel --> WebView
    Panel --> OKButton
    Panel --> CancelButton
    
    OKButton -->|"fetchHTMLPanelDataAndClose()"| FetchData["evaluateJavaScript<br/>'sendBeatData()'"]
    CancelButton -->|"closePanel(_:)"| Close["endSheet()<br/>callback()"]
    
    FetchData -->|Message| Plugin["BeatPlugin<br/>userContentController:<br/>didReceiveScriptMessage:"]
    Plugin -->|Data| Callback["callback.call<br/>withArguments:"]
    Callback --> Close
```

The panel has a fixed 35-pixel footer for buttons. The web view occupies the remaining space and auto-resizes with the window.

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/macOS UI/HTML window/BeatPluginHTMLPanel.swift:15-116](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/macOS UI/HTML window/BeatPluginHTMLPanel.swift:22-76]()

**Key Methods:**

- `fetchHTMLPanelDataAndClose()` [line 83-94]() - Requests data from web view by calling `sendBeatData()`, with 2-second timeout
- `closePanel(_:)` [line 97-106]() - Ends sheet, removes script handlers, calls callback

### iOS: BeatPluginHTMLViewController

On iOS, plugins use `UIViewController` instances presented modally.

```mermaid
graph TB
    VC["BeatPluginHTMLViewController<br/>UIViewController"]
    WebView["BeatPluginWebView"]
    View["view<br/>UIView"]
    
    VC --> View
    View --> WebView
    
    VC -->|modalPresentationStyle| Sheet[".pageSheet"]
    VC -->|viewWillAppear| SetDisplayed["displayed = true"]
    VC -->|viewWillDisappear| ClearDisplayed["displayed = false"]
    
    VC -->|closePanel| Dismiss["dismiss(animated: true)"]
```

The view controller uses `.pageSheet` presentation style by default and auto-resizes the web view to fill the available space.

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/iOS UI/BeatPluginHTMLViewController.swift:10-81](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/iOS UI/BeatPluginHTMLViewController.swift:22-37]()

---

## Container Views

Container views enable plugins to be embedded directly in the application UI rather than presented as separate windows.

```mermaid
graph TB
    subgraph "Container Protocols"
        BeatHTMLView["BeatHTMLView<br/>Basic web view interface"]
        BeatPluginContainer["BeatPluginContainer<br/>Extended container interface"]
        BeatPluginContainerExports["BeatPluginContainerExports<br/>JS exports"]
    end
    
    subgraph "Base Implementation"
        BaseClass["BeatPluginContainerBase<br/>UXView"]
        WebView["BeatPluginWebView<br/>Child view"]
        PluginHost["BeatPlugin<br/>Isolated instance"]
    end
    
    subgraph "Platform Classes"
        macOSView["BeatPluginContainerView<br/>NSView subclass"]
        iOSView["BeatPluginContainerView<br/>UIView subclass"]
        iOSVC["BeatPluginContainerViewController<br/>UIViewController"]
    end
    
    BeatPluginContainer --> BeatHTMLView
    BeatPluginContainer --> BeatPluginContainerExports
    
    BaseClass -.implements.-> BeatPluginContainer
    BaseClass --> WebView
    BaseClass --> PluginHost
    
    macOSView --> BaseClass
    iOSView --> BaseClass
    iOSVC --> iOSView
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginContainer.swift:29-42](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginContainer.swift:44-187]()

### Container Lifecycle

Containers follow a distinct lifecycle from standalone plugin windows:

| Phase | macOS | iOS | Method |
|-------|-------|-----|--------|
| Creation | XIB instantiation | Storyboard/XIB | `init(frame:)` or `init(coder:)` |
| Awakening | `awakeFromNib()` | N/A | `setup()` |
| Plugin Load | Deferred | `viewDidLoad()` | `load()` |
| Display | `viewWillDraw()` | `viewWillAppear()` | Callback via `onViewWillDraw` |
| Hide | — | `viewWillDisappear()` | Callback via `onViewDidHide` |
| Cleanup | `deinit` | `deinit` | `unload()` |

**Container-specific properties:**

```mermaid
classDiagram
    class BeatPluginContainerBase {
        +String pluginName
        +Dictionary pluginOptions
        +BeatPluginWebView webView
        +BeatPlugin host
        +JSValue onViewWillDraw
        +JSValue onViewDidHide
        +Bool displayed
        +String additionalHeaders
        +setup()
        +load()
        +unload()
    }
```

Plugins in containers:
- Have `restorable = false` (not restored on document open)
- Use modified plugin names to avoid conflicts (e.g., "MyPlugin (in container)")
- Share the document's delegate but run in isolated `JSVirtualMachine` instances

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginContainer.swift:44-127](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginContainer.swift:96-108]()

---

## HTML Template System

The `BeatPluginHTMLTemplate` class wraps plugin HTML with Beat-specific JavaScript injections.

### Template Structure

```mermaid
graph TB
    PluginHTML["Plugin HTML Content"]
    Headers["Additional Headers<br/>CSS links, etc."]
    
    Template["BeatPluginHTMLTemplate.html()"]
    
    Template --> DocType["<!DOCTYPE html>"]
    Template --> HeadOpen["<head>"]
    Template --> Meta["<meta charset='utf-8'>"]
    Template --> HeadersInsert["Custom headers"]
    Template --> BeatCSS["Beat base CSS"]
    Template --> HeadClose["</head>"]
    Template --> Body["<body>"]
    Template --> ContentInsert["Plugin HTML"]
    Template --> BeatJS["Beat JavaScript API<br/>window.webkit.messageHandlers"]
    Template --> BodyClose["</body>"]
    
    Headers --> HeadersInsert
    PluginHTML --> ContentInsert
```

### Injected JavaScript API

The template injects JavaScript functions that plugins use to communicate with the native host:

| Function | Message Handler | Purpose |
|----------|----------------|---------|
| `sendBeatData()` | `sendData` | Sends all form data to plugin callback |
| `beatCall(method, ...args)` | `call` | Calls JavaScript method in plugin context |
| `beatLog(message)` | `log` | Logs message to Beat console |
| `beatCallAndWait(method, ...args)` | `callAndWait` | Synchronous-like call (returns Promise) |

**Example injected code structure:**

```javascript
// Injected by BeatPluginHTMLTemplate
window.webkit.messageHandlers.sendData.postMessage({
    // Form data extraction
});

function beatCall(method, ...args) {
    window.webkit.messageHandlers.call.postMessage({
        method: method,
        args: args
    });
}
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginHTMLTemplate.swift](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:137-162]()

---

## JavaScript-to-Native Communication

### Message Flow

```mermaid
sequenceDiagram
    participant HTML as Plugin HTML/JS
    participant WK as WKWebView
    participant Handler as WKScriptMessageHandler
    participant Plugin as BeatPlugin
    participant JS as JSContext
    
    HTML->>WK: window.webkit.messageHandlers<br/>.call.postMessage(data)
    WK->>Handler: userContentController:<br/>didReceive message
    Handler->>Plugin: Extract message.body
    Plugin->>Plugin: Parse method name & args
    Plugin->>JS: context[@"method"]<br/>.call(withArguments:)
    JS-->>Plugin: Return value
    Plugin->>WK: evaluateJavaScript<br/>(if callback needed)
    WK-->>HTML: Result via callback
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin+HTMLViews.m]()

### Message Handler Implementation

The `BeatPlugin+HTMLViews` category implements `WKScriptMessageHandler`:

**Key message types:**

| Handler Name | Data Format | Action |
|--------------|-------------|--------|
| `sendData` | `{ key: value, ... }` | Passes form data to `callback.call(withArguments:)` |
| `call` | `{ method: "name", args: [...] }` | Calls `context[@"name"].call(withArguments:)` |
| `log` | String | Logs to `BeatConsole` |
| `callAndWait` | `{ method: "name", args: [...] }` | Synchronous call, returns result to JS via Promise |

The `callAndWait` handler is special—it injects a return value back into the web page context:

1. JavaScript calls `beatCallAndWait("method", arg1, arg2)`
2. Native handler executes method in `JSContext`
3. Result is converted to JSON
4. Result is injected back via `evaluateJavaScript` to resolve Promise

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin+HTMLViews.m](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:54-60]()

---

## Native-to-JavaScript Communication

Plugins can execute JavaScript in web views using two methods:

### Direct JavaScript Execution

```mermaid
graph LR
    Plugin["BeatPlugin<br/>JSContext owner"]
    Panel["BeatPluginHTMLPanel<br/>or Container"]
    WebView["BeatPluginWebView"]
    
    Plugin -->|"runJS(script, callback)"| Panel
    Panel -->|"runJS(script, callback)"| WebView
    WebView -->|"evaluateJavaScript(_:)"| WKWebView["WKWebView<br/>evaluateJavaScript"]
    WKWebView -->|Result| Callback["JSValue callback"]
```

**Methods:**

| Class | Method | Signature |
|-------|--------|-----------|
| `BeatPluginWebView` | `runJS(_:_:)` | `func runJS(_ js: String, _ callback: JSValue?)` |
| `BeatHTMLView` protocol | `runJS(_:_:)` | Same, required by protocol |
| All containers | `runJS(_:_:)` | Forwarded to `webView?.runJS()` |

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:109-119](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:20-36]()

### Dynamic HTML Replacement

The `setHTML(_:)` method allows complete content replacement:

```mermaid
sequenceDiagram
    participant Plugin as BeatPlugin
    participant Container as Container/Panel
    participant WebView as BeatPluginWebView
    participant Template as BeatPluginHTMLTemplate
    
    Plugin->>Container: setHTML(newContent)
    Container->>WebView: setHTML(newContent)
    WebView->>Template: html(content:, headers:)
    Template-->>WebView: Complete HTML document
    WebView->>WebView: Write temporary file (if baseURL)
    WebView->>WebView: loadFileURL() or loadHTMLString()
```

This completely reloads the web view, triggering a new navigation and re-injecting Beat APIs.

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:137-162]()

---

## UI Presentation API

Plugins create UI through methods exposed on the `BeatPlugin` object in JavaScript.

### Creating HTML Panels

**JavaScript API:**

```javascript
// Basic panel
Beat.htmlPanel(html, width, height, callback)

// Panel with cancel button
Beat.htmlPanel(html, width, height, callback, cancelButton)
```

**macOS Implementation Flow:**

```mermaid
graph TB
    JSCall["Beat.htmlPanel(...)"]
    
    JSCall --> Create["BeatPluginHTMLPanel.init<br/>(html:headers:width:height:...)"]
    Create --> ConfigWeb["Create BeatPluginWebView"]
    Create --> AddButtons["Add OK/Cancel buttons"]
    Create --> Store["Store in plugin.htmlPanel"]
    
    Store --> Present{Presentation Mode}
    Present -->|Has delegate window| Sheet["beginSheet(completionHandler:)"]
    Present -->|No window| Float["makeKeyAndOrderFront"]
    
    Sheet --> Attach["Attach to documentWindow"]
    Float --> Level["Set window.level = .floating"]
```

**iOS Implementation Flow:**

```mermaid
graph TB
    JSCall["Beat.htmlPanel(...)"]
    
    JSCall --> Create["BeatPluginHTMLViewController<br/>.init(html:...)"]
    Create --> ConfigWeb["Create BeatPluginWebView"]
    Create --> Store["Register with delegate"]
    
    Store --> Present["delegate.present(viewController)"]
    Present --> Modal["modalPresentationStyle = .pageSheet"]
```

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin+HTMLViews.m](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/macOS UI/HTML window/BeatPluginHTMLPanel.swift:22-76](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/iOS UI/BeatPluginHTMLViewController.swift:22-37]()

### Creating Plugin Windows (macOS only)

Windows are persistent, non-modal containers for plugin UI:

```javascript
Beat.openWindow(title, width, height, html)
```

**Window Types:**

| Property | Value | Effect |
|----------|-------|--------|
| `stayInMemory` | `true` | Window not destroyed when closed, can be reopened |
| `level` | `.floating` | Window floats above main document window |
| `level` | `.normal` | Window behaves like standard document window |

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin+Windows.m](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/macOS UI/HTML window/BeatPluginHTMLWindow.h](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/macOS UI/HTML window/BeatPluginHTMLWindow.m]()

---

## Lifecycle and Cleanup

### Web View Cleanup

When a plugin UI closes:

```mermaid
sequenceDiagram
    participant User
    participant Panel as Panel/ViewController
    participant WebView as BeatPluginWebView
    participant Plugin as BeatPlugin
    
    User->>Panel: Close button / dismiss
    Panel->>WebView: remove()
    WebView->>WebView: Remove script message handlers
    WebView->>WebView: Set host = nil
    WebView->>WebView: removeFromSuperview()
    Panel->>Plugin: callback?.call(withArguments: [])
    Panel->>Plugin: Dereference (panel = nil)
    
    Note over WebView: deinit triggered
    WebView->>WebView: purge() - delete temp file
```

**Critical cleanup steps:**

1. **Message handler removal** - Prevents memory leaks from retained references [line 125-131]()
2. **Host nullification** - Breaks retain cycle between web view and plugin [line 123]()
3. **Callback execution** - Allows plugin to handle closure [line 104]()
4. **Temporary file deletion** - Cleans up file system [line 99-106]()

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:122-134](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:94-106]()

### Plugin Termination

When a plugin ends while having open UI:

```mermaid
graph TB
    PluginEnd["plugin.end()"]
    
    PluginEnd --> CheckCallbacks{callbacksRemaining > 0?}
    CheckCallbacks -->|Yes| SetFlag["terminateAfterCallback = true<br/>Wait for callbacks"]
    CheckCallbacks -->|No| Proceed["Continue termination"]
    
    SetFlag --> Wait["Wait..."]
    Wait -->|Callback completes| CheckAgain{callbacksRemaining == 0?}
    CheckAgain -->|Yes| Proceed
    CheckAgain -->|No| Wait
    
    Proceed --> CloseWindows["closeWindows()"]
    CloseWindows --> StopTimers["stopBackgroundInstances()"]
    StopTimers --> ClearObservers["clearObservables()"]
    ClearObservers --> NullRefs["Null all references<br/>(vm, context, etc.)"]
    NullRefs --> Deregister["deregisterPlugin(self)"]
```

Container-specific cleanup also calls `unload()` which stops the hosted plugin and removes the web view.

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:323-365](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginContainer.swift:115-126]()

---

## Cross-Platform Compatibility

The UI system abstracts platform differences:

| Feature | macOS | iOS | Abstraction |
|---------|-------|-----|-------------|
| View base class | `NSView` | `UIView` | `UXView` (UXKit) |
| Window containers | `NSPanel` | `UIViewController` | `BeatHTMLView` protocol |
| Modality | Sheets via `beginSheet` | `present(_:animated:)` | `BeatHTMLView.closePanel(_:)` |
| Frame setting | Immediate | Ignored | No-op on iOS |
| First responder | `acceptsFirstMouse` override | Context menu disabling | Platform `#if` blocks |

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:185-204](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginContainer.swift:189-267]()

---

## Security and Sandboxing

The plugin UI system maintains security boundaries:

1. **Isolated JavaScript contexts** - Each plugin web view communicates with an isolated `JSVirtualMachine`, preventing cross-plugin interference
2. **Message handler filtering** - Only explicitly registered handlers (`sendData`, `call`, `log`, `callAndWait`) can invoke native code
3. **File access restrictions** - Temporary HTML files grant read access only to the plugin's bundle directory via `baseURL` parameter
4. **Content world isolation** (iOS 15+/macOS 11+) - `callAndWait` uses `WKContentWorld.page` for isolated execution

**Sources:** [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:48-65](), [Frameworks/BeatPlugins/BeatPlugins/Plugin UI/BeatPluginWebView.swift:143-150](), [Frameworks/BeatPlugins/BeatPlugins/BeatPlugin.m:123-133]()

---

# Page: macOS Application

# macOS Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Beat macOS.xcodeproj/project.pbxproj](Beat macOS.xcodeproj/project.pbxproj)
- Beat/Base.lproj/MainMenu.xib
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
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h](Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h)
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m](Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m)
- README.md

</details>



The macOS application is the primary platform implementation of Beat, built using the traditional NSDocument architecture. It provides a full-featured screenplay editor with native macOS integration, multiple window management, plugin support, and extensive UI customization. For information about the cross-platform base functionality, see [BeatCore Framework](#3). For the iOS implementation, see [iOS Application](#7).

## NSDocument Architecture

Beat's macOS app uses Apple's NSDocument-based application pattern, where the `Document` class serves as both the document model and window controller.

```mermaid
graph TB
    NSDocument["NSDocument<br/>(AppKit)"]
    BeatDocumentBaseController["BeatDocumentBaseController<br/>(BeatCore)"]
    Document["Document<br/>(macOS specific)"]
    
    Categories["Document Categories"]
    WindowMgmt["Document+WindowManagement"]
    Themes["Document+ThemesAndAppearance"]
    Sidebar["Document+Sidebar"]
    Lock["Document+Lock"]
    TextEvents["Document+TextEvents"]
    Menus["Document+Menus"]
    SceneActions["Document+SceneActions"]
    AdditionalActions["Document+AdditionalActions"]
    
    NSDocument --> BeatDocumentBaseController
    BeatDocumentBaseController --> Document
    
    Document -.category.-> WindowMgmt
    Document -.category.-> Themes
    Document -.category.-> Sidebar
    Document -.category.-> Lock
    Document -.category.-> TextEvents
    Document -.category.-> Menus
    Document -.category.-> SceneActions
    Document -.category.-> AdditionalActions
    Categories -.contains.-> WindowMgmt
    Categories -.contains.-> Themes
    Categories -.contains.-> Sidebar
```

**Document Class Hierarchy**

The `Document` class inherits from `BeatDocumentBaseController`, which in turn inherits from `NSDocument`:

- **NSDocument** (AppKit): Provides document lifecycle, autosave, file handling
- **BeatDocumentBaseController**: Cross-platform document logic shared with iOS
- **Document**: macOS-specific UI and window management

Sources: [Beat/Document Controller/Document.h:66-247](), [Beat/Document Controller/Document.m:136-223](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:84-89]()

### Document Lifecycle

```mermaid
sequenceDiagram
    participant System
    participant Document
    participant WindowController
    participant TextView
    participant Parser
    
    System->>Document: init/readFromData:
    Document->>Document: readBeatDocumentString()
    Note over Document: Extract settings, set contentBuffer
    
    System->>Document: windowControllerWillLoadNib:
    Document->>Document: Initialize documentSettings
    Document->>Parser: Create ContinuousFountainParser
    
    System->>Document: windowControllerDidLoadNib:
    Document->>Document: setup()
    Document->>Document: setupWindow()
    Document->>Document: setupDocument()
    Document->>Document: renderDocument()
    
    Document->>TextView: Load text from contentBuffer
    Document->>Parser: Parse content
    Document->>Document: Format and paginate
    
    Document->>Document: loadingComplete()
    Note over Document: Document ready for editing
```

**Key Lifecycle Methods:**

1. **Loading Phase**
   - `readFromData:ofType:error:` [Beat/Document Controller/Document.m:312-331]() - Reads file data and extracts settings
   - `windowControllerWillLoadNib:` [Beat/Document Controller/Document.m:241-251]() - Initializes parser before UI loads
   - `windowControllerDidLoadNib:` [Beat/Document Controller/Document.m:253-270]() - Window is ready, begin setup

2. **Setup Phase**
   - `setup` [Beat/Document Controller/Document.m:410-443]() - Initializes formatting, themes, plugins, UI components
   - `setupDocument` [Beat/Document Controller/Document.m:446-476]() - Loads text into editor, performs initial pagination
   - `renderDocument` - Platform-specific rendering (called by subclass)
   - `loadingComplete` [Beat/Document Controller/Document.m:478-536]() - Final initialization, restore plugins and UI state

3. **Closing Phase**
   - `close` [Beat/Document Controller/Document.m:147-223]() - Comprehensive cleanup of resources, plugins, observers, timers

Sources: [Beat/Document Controller/Document.m:241-536](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:142-161]()

### Objective-C Categories

The `Document` class uses Objective-C categories to organize functionality into logical modules. This pattern allows splitting a massive class into manageable files while maintaining a single public interface.

| Category | File | Purpose |
|----------|------|---------|
| `Document+WindowManagement` | Document+WindowManagement.m | Window setup, tabs, plugin windows, resize handling |
| `Document+ThemesAndAppearance` | Document+ThemesAndAppearance.m | Theme loading, color updates, dark mode |
| `Document+Sidebar` | Document+Sidebar.m | Sidebar visibility, tab management |
| `Document+Lock` | Document+Lock.m | Content locking functionality |
| `Document+TextEvents` | Document+TextEvents.m | Text view delegate methods |
| `Document+Menus` | Document+Menus.m | Menu validation and actions |
| `Document+SceneActions` | Document+SceneActions.m | Scene manipulation operations |
| `Document+AdditionalActions` | Document+AdditionalActions.m | Miscellaneous editor actions |
| `Document+QuickSettings` | Document+QuickSettings.swift | Quick settings popover |
| `Document+SceneColorPicker` | Document+SceneColorPicker.m | Scene color selection UI |
| `Document+RevisionActions` | Document+RevisionActions.m | Revision tracking operations |

This architecture suppresses protocol conformance warnings using `#pragma clang diagnostic ignored "-Wprotocol"` because the protocol `BeatEditorDelegate` is implemented across multiple category files [Beat/Document Controller/Document.m:135-136]().

Sources: [Beat/Document Controller/Document.m:82-96](), [Beat/Document Controller/Document Extensions/Document+WindowManagement.h:13-26](), [Beat/Document Controller/Document Extensions/Document+AdditionalActions.m:9-18]()

## Window Management

### Window and View Hierarchy

```mermaid
graph TB
    DocumentWindow["documentWindow<br/>NSWindow"]
    ContentView["backgroundView<br/>ColorView"]
    MainTabs["tabView<br/>NSTabView"]
    
    EditorTab["editorTab<br/>Editor View"]
    PreviewTab["nativePreviewTab<br/>Preview View"]
    CardsTab["cardsTab<br/>Card View"]
    
    EditorContainer["Container"]
    TextScrollView["textScrollView<br/>ScrollView"]
    TextView["textView<br/>BeatTextView"]
    MarginView["marginView<br/>MarginView"]
    Timeline["timeline<br/>BeatTimeline"]
    
    SplitView["Split View"]
    OutlineContainer["Outline Container"]
    OutlineView["outlineView<br/>BeatOutlineView"]
    SidebarTabs["sideBarTabs<br/>NSTabView"]
    
    DocumentWindow --> ContentView
    ContentView --> MainTabs
    
    MainTabs --> EditorTab
    MainTabs --> PreviewTab
    MainTabs --> CardsTab
    
    EditorTab --> EditorContainer
    EditorContainer --> SplitView
    SplitView --> TextScrollView
    SplitView --> OutlineContainer
    
    TextScrollView --> TextView
    TextScrollView --> MarginView
    EditorContainer --> Timeline
    
    OutlineContainer --> OutlineView
    OutlineContainer --> SidebarTabs
```

**Window Setup**

The `setupWindow` method initializes the document window with proper sizing, constraints, and appearance [Beat/Document Controller/Document Extensions/Document+WindowManagement.m:21-64]():

- Sets minimum window size based on text container width
- Restores saved window position using `frameAutosaveName`
- Configures split view with minimum outline width of 270pt
- Loads saved window dimensions from `BeatDocumentSettings`
- Centers new windows on screen

**Window State Persistence**

Window dimensions are stored in document settings:
- `DocSettingWindowWidth` - Window width in points
- `DocSettingWindowHeight` - Window height in points
- `DocSettingSidebarVisible` - Whether sidebar is visible
- `DocSettingSidebarWidth` - Sidebar width when visible

Sources: [Beat/Document Controller/Document Extensions/Document+WindowManagement.m:21-64](), [Beat/Document Controller/Document.h:68-247]()

### Tab Management

Beat uses two separate tab view systems:

**Main Editor Tabs** (`tabView`)
- **editorTab**: Main text editing view
- **nativePreviewTab**: PDF preview rendering
- **cardsTab**: Index card view for scene manipulation

The `showTab:` method switches between main views [Beat/Document Controller/Document Extensions/Document+WindowManagement.m:91-100]():

```objc
- (void)showTab:(NSTabViewItem*)tab {
    [self.tabView selectTabViewItem:tab];
    [tab.view.subviews.firstObject becomeFirstResponder];
    // Update plugin containers when tabs change
}
```

**Sidebar Tabs** (`sideBarTabs`)
- **tabOutline**: Scene outline/structure view
- **tabNotepad**: Notes editor
- **tabDialogue**: Character and dialogue analysis
- **tabReviews**: Review comments
- **tabWidgets**: Plugin-registered widgets (hidden by default)

Controlled by `sideBarTabControl` (NSSegmentedControl) which switches between sidebar views.

Sources: [Beat/Document Controller/Document.h:140-153](), [Beat/Document Controller/Document Extensions/Document+WindowManagement.m:91-100]()

### Plugin Window Coordination

The document manages floating plugin windows to ensure they appear/disappear with their parent document:

```mermaid
sequenceDiagram
    participant User
    participant DocumentA
    participant DocumentB
    participant PluginWindows
    
    User->>DocumentB: Click window (becomes main)
    DocumentB->>DocumentB: windowDidBecomeMain:
    DocumentB->>DocumentA: Hide plugin windows
    DocumentA->>PluginWindows: hideAllWindows()
    DocumentB->>DocumentB: Show own plugin windows
    DocumentB->>PluginWindows: showAllWindows()
    Note over DocumentB: Plugin windows float above DocumentB
```

Key methods for plugin window management [Beat/Document Controller/Document Extensions/Document+WindowManagement.m:199-240]():

- `showPluginWindowsForCurrentDocument` - Shows plugins for active document, hides others
- `hidePluginWindowsWithMain:` - Hides plugins when document resigns main status
- `hideAllPluginWindows` - Hides plugins for all documents (used when opening sheets)
- `registerWindow:owner:` - Registers additional windows owned by plugins

When a sheet (modal dialog) opens, all plugin windows are hidden [Beat/Document Controller/Document Extensions/Document+WindowManagement.m:140-151]():

```objc
-(void)windowWillBeginSheet:(NSNotification *)notification {
    [self hideAllPluginWindows];
}
-(void)windowDidEndSheet:(NSNotification *)notification {
    [self showPluginWindowsForCurrentDocument];
}
```

Sources: [Beat/Document Controller/Document Extensions/Document+WindowManagement.m:129-246]()

### Window Events and Notifications

The document responds to various window state changes:

| Event | Method | Action |
|-------|--------|--------|
| Window resized | `windowDidResize:` | Updates layout, saves dimensions to settings |
| Became main | `windowDidBecomeMain:` | Shows plugin windows, updates theme |
| Resigned main | `windowDidResignMain:` | Hides plugin windows |
| Became key | `windowDidBecomeKey:` | Activates user activity for Handoff |
| Resigned key | `windowDidResignKey:` | Tracks key window for restoration |

Sources: [Beat/Document Controller/Document Extensions/Document+WindowManagement.m:130-197]()

## UI Components

### Text Editing Stack

```mermaid
graph TB
    BeatTextView["BeatTextView<br/>NSTextView subclass"]
    ScrollView["ScrollView<br/>Custom NSScrollView"]
    MarginView["MarginView<br/>Draws paper margins"]
    BeatTextStorage["BeatTextStorage<br/>NSTextStorage subclass"]
    BeatLayoutManager["BeatLayoutManager<br/>NSLayoutManager subclass"]
    
    ScrollView --> BeatTextView
    ScrollView --> MarginView
    BeatTextView --> BeatTextStorage
    BeatTextView --> BeatLayoutManager
    
    BeatLayoutManager --> SceneNumbers["Renders scene numbers"]
    BeatLayoutManager --> PageBreaks["Renders page breaks"]
    BeatLayoutManager --> RevisionMarks["Renders revision markers"]
    MarginView --> PaperBackground["Draws paper-like background"]
```

**BeatTextView** - The main text editor component [Beat/User Interface Views/BeatTextView.m]():
- Custom NSTextView subclass with screenplay-specific behavior
- Handles autocomplete for character names and scene headings
- Manages focus mode (typewriter mode)
- Provides zooming functionality (see `BeatTextView+Zooming`)
- Implements custom text manipulation methods
- Manages popovers for inline editing (see `BeatTextView+Popovers`)

**ScrollView** - Custom scroll view [Beat/User Interface Views/ScrollView.m]():
- Extends NSScrollView with Beat-specific features
- Manages scroll position tracking for timeline
- Provides custom button layout for editor controls
- Handles margin color coordination with theme

**MarginView** - Visual paper margins [Beat/User Interface Views/MarginView.m]():
- Draws the white "paper" background behind text
- Renders page margins as visual guides
- Updates appearance based on theme changes
- Coordinates with text view zoom level

**BeatLayoutManager** - Custom text layout [Frameworks/BeatCore/BeatCore/Layout Manager/BeatLayoutManager.m]():
- Renders scene numbers in margins
- Draws page break indicators
- Shows revision markers and colors
- Implements custom glyph drawing for invisible elements

Sources: [Beat/Document Controller/Document.h:166-174](), [Frameworks/BeatCore/BeatCore/Layout Manager/BeatLayoutManager.h]()

### Outline and Sidebar Views

```mermaid
graph LR
    SidebarContainer["Sidebar Container"]
    SidebarTabs["sideBarTabs<br/>NSTabView"]
    TabControl["sideBarTabControl<br/>BeatSegmentedControl"]
    
    OutlineTab["Outline Tab"]
    NotepadTab["Notepad Tab"]
    DialogueTab["Dialogue Tab"]
    ReviewTab["Review Tab"]
    
    OutlineView["BeatOutlineView<br/>NSOutlineView subclass"]
    Notepad["BeatNotepadView<br/>Notes editor"]
    CharacterList["BeatCharacterList<br/>Character analysis"]
    ReviewList["BeatReviewList<br/>Review manager"]
    
    SidebarContainer --> TabControl
    SidebarContainer --> SidebarTabs
    
    SidebarTabs --> OutlineTab
    SidebarTabs --> NotepadTab
    SidebarTabs --> DialogueTab
    SidebarTabs --> ReviewTab
    
    OutlineTab --> OutlineView
    NotepadTab --> Notepad
    DialogueTab --> CharacterList
    ReviewTab --> ReviewList
```

**BeatOutlineView** - Scene structure navigator [Beat/User Interface Views/Outline View/BeatOutlineView.m]():
- Custom NSOutlineView displaying screenplay hierarchy
- Shows scenes, sections, and synopses
- Supports drag-and-drop scene reordering
- Filtering by scene color, character, location
- Scene length indicators from pagination
- Click to navigate to scene in editor

**BeatNotepadView** - Notepad editor [Beat/User Interface Views/Notepad/BeatNotepadView.m]():
- Rich text editor for general notes
- Saved separately from screenplay content
- Persisted in document settings

**BeatCharacterList** - Dialogue analysis [Beat/User Interface Views/Character List/BeatCharacterList.m]():
- Lists all characters with line counts
- Gender representation statistics
- Click to find character in editor

**BeatReviewList** - Review comments manager [Frameworks/BeatCore/BeatCore/Review/BeatReviewList.swift]():
- Lists all review comments in document
- Navigate to review locations
- Resolve/unresolve reviews

Sources: [Beat/Document Controller/Document.h:144-153](), [Beat/Document Controller/Document.h:185-197]()

### Timeline and Visualization

**BeatTimeline** - Visual timeline of screenplay [Beat/User Interface Views/Timeline/BeatTimeline.m]():
- Horizontal bar showing scene distribution
- Color-coded by scene colors
- Interactive click to navigate
- Hover shows scene information in popover
- Synchronized with scroll position

**TouchTimelineView** and **TouchTimelinePopover** - Touch bar timeline [Beat/User Interface Views/Touch Timeline/TouchTimelineView.m]():
- Miniature timeline for Touch Bar
- Scene navigation by touch
- Popover shows scene details

Sources: [Beat/Document Controller/Document.h:174](), [Beat/Document Controller/Document.h:38-40]()

### Custom Controls

**BeatSegmentedControl** - Custom segmented control [Beat/User Interface Views/Custom UI/BeatSegmentedControl.m]():
- Themed segmented control for sidebar tabs
- Custom drawing to match Beat aesthetics

**ColorView** - Themeable background view [Beat/User Interface Views/Custom UI/ColorView.m]():
- Simple NSView subclass with CALayer background
- Used for editor and outline backgrounds
- Updates color based on theme

**BeatLockButton** - Document lock toggle [Beat/User Interface Views/Custom UI/BeatLockButton.m]():
- Button to lock/unlock document editing
- Visual state indicator

**BeatEditorButton** - Styled toolbar buttons [Beat/User Interface Views/Custom UI/BeatEditorButton.m]():
- Custom appearance for toolbar buttons
- Theme-aware coloring

**BeatModalInput** - Modal text input dialog [Beat/User Interface Views/Modal Dialogs/BeatModalInput.m]():
- Convenience class for quick text input
- Used for scene numbering, renaming, etc.

Sources: [Beat/Document Controller/Document.h:109](), [Beat/Document Controller/Document.h:183-200]()

## Menu System

### Menu Structure

Beat's menu system is defined in `MainMenu.xib` with extensive menu items organized into standard macOS menu groups:

```mermaid
graph TB
    MenuBar["Menu Bar"]
    
    BeatMenu["Beat Menu<br/>App-level actions"]
    FileMenu["File Menu<br/>Document operations"]
    EditMenu["Edit Menu<br/>Text editing"]
    ViewMenu["View Menu<br/>UI toggles"]
    FormatMenu["Format Menu<br/>Formatting tools"]
    ToolsMenu["Tools Menu<br/>Analysis & utilities"]
    PluginsMenu["Plugins Menu<br/>Plugin actions"]
    WindowMenu["Window Menu<br/>Window management"]
    HelpMenu["Help Menu<br/>Documentation"]
    
    MenuBar --> BeatMenu
    MenuBar --> FileMenu
    MenuBar --> EditMenu
    MenuBar --> ViewMenu
    MenuBar --> FormatMenu
    MenuBar --> ToolsMenu
    MenuBar --> PluginsMenu
    MenuBar --> WindowMenu
    MenuBar --> HelpMenu
    
    FileMenu --> NewDoc["New / Open"]
    FileMenu --> Save["Save / Export"]
    FileMenu --> Import["Import submenu"]
    FileMenu --> Export["Export submenu"]
    FileMenu --> Print["Print / PDF"]
    
    ViewMenu --> Sidebar["Show Sidebar"]
    ViewMenu --> DarkMode["Toggle Dark Mode"]
    ViewMenu --> HideMarkup["Hide Fountain Markup"]
    ViewMenu --> SceneNumbers["Show Scene Numbers"]
    
    FormatMenu --> ForceType["Force Element Type"]
    FormatMenu --> TitlePage["Edit Title Page"]
    FormatMenu --> Formatting["Bold/Italic/Underline"]
    
    ToolsMenu --> Statistics["Statistics"]
    ToolsMenu --> Characters["Character Editor"]
    ToolsMenu --> Tags["Tag Manager"]
```

Sources: [Beat/Base.lproj/MainMenu.xib:15-730]()

### Custom Menu Items

Beat uses several custom menu item classes for specialized behavior:

**BeatOnOffMenuItem** - Setting toggle items [Beat/User Interface Views/Custom UI/BeatOnOffMenuItem.swift]():
- Menu items that toggle boolean settings
- Automatically show checkmark when setting is on
- Can toggle either user defaults or document settings
- Configured via Interface Builder with `settingKey` attribute

Example from MainMenu.xib [Beat/Base.lproj/MainMenu.xib:118-126]():
```xml
<menuItem title="Autosave" id="eZ7-I2-Df6" 
          customClass="BeatOnOffMenuItem">
    <userDefinedRuntimeAttributes>
        <userDefinedRuntimeAttribute type="string" 
                                     keyPath="settingKey" 
                                     value="autosave"/>
    </userDefinedRuntimeAttributes>
</menuItem>
```

**BeatPluginMenuItem** - Plugin execution items [Frameworks/BeatPlugins/BeatPlugins/Plugin Library & Manager/BeatPluginMenuItem.swift]():
- Menu items that run specific plugins
- Contains `pluginName` property
- Action targets `Document`'s `runPlugin:` method

**BeatMenuItemWithStylesheet** - Stylesheet selection [Beat/User Interface Views/Custom UI/BeatMenuItemWithStylesheet.swift]():
- Menu items for selecting different stylesheets
- Contains `stylesheet` property with stylesheet name

**BeatFileExportMenuItem** - Export format items [Frameworks/BeatFileExport/BeatFileExport/BeatFileExportMenuItem.swift]():
- Menu items for different export formats
- Contains `format` property (e.g., "FDX", "RTF", "Outline")

**BeatColorMenuItem** - Scene color items [Beat/User Interface Views/Custom UI/BeatColorMenuItem.m]():
- Menu items for applying scene colors
- Shows color swatch in menu

Sources: [Beat/Base.lproj/MainMenu.xib:118-277](), [Beat/Document Controller/Document Extensions/Document+AdditionalActions.m:24-32]()

### Menu Validation

Menu items are validated dynamically based on document state. The `Document+Menus` category handles validation:

- Enables/disables items based on current selection
- Updates checkmarks for toggle settings
- Validates scene-specific actions
- Updates plugin menu items

Sources: [Beat/Document Controller/Document Extensions/Document+Menus.m]()

### Dynamic Menus

Several menus are populated dynamically at runtime:

**Template Menu** - Populated by `BeatTemplateMenuProvider` [Beat/User Interface Views/Custom UI/BeatTemplateMenuProvider.swift]():
- Lists available screenplay templates
- Creates new documents from templates

**Plugin Menu** - Managed by `BeatPluginMenu` [Beat/User Interface Views/Plugin UI/BeatPluginMenu.swift]():
- Lists installed plugins by category
- Updates when plugins are installed/removed
- Keyboard shortcuts defined in plugin metadata

**Backups Menu** - Populated at runtime:
- Lists available backup versions
- Allows restoring from backup

Sources: [Beat/Base.lproj/MainMenu.xib:76-83](), [Beat/User Interface Views/Custom UI/BeatTemplateMenuProvider.swift]()

## Theme System and Appearance

### Theme Architecture

```mermaid
graph TB
    ThemeManager["ThemeManager.sharedManager<br/>Singleton"]
    BeatTheme["BeatTheme<br/>Color definitions"]
    DynamicColor["DynamicColor<br/>Light + Dark variants"]
    
    ThemeEditor["ThemeEditor<br/>Customization UI"]
    ColorWells["BeatThemeColorWell<br/>Color pickers"]
    
    Document["Document instances"]
    TextView["Text views"]
    OutlineView["Outline views"]
    UI["UI components"]
    
    ThemeManager --> BeatTheme
    BeatTheme --> DynamicColor
    
    ThemeEditor --> ThemeManager
    ThemeEditor --> ColorWells
    ColorWells --> DynamicColor
    
    ThemeManager --> Document
    Document --> TextView
    Document --> OutlineView
    Document --> UI
```

### Theme Manager

`ThemeManager` is a singleton that manages the current color theme [BeatThemes framework]():

- Loads theme from user defaults
- Provides color values to all documents
- Saves custom themes
- Reverts to saved/default themes
- Notifies documents of theme changes

**Key color properties:**
- `backgroundColor` - Editor paper color
- `textColor` - Default text color
- `headingColor` - Scene heading color
- `marginColor` - Margin/gutter color
- `selectionColor` - Selected text background
- `caretColor` - Text cursor color
- `commentColor` - Note/comment text
- `dialogueColor` - Dialogue text
- `synopsisTextColor` - Synopsis text
- `sectionTextColor` - Section heading text
- `outlineBackground` - Sidebar background
- `outlineHighlight` - Selected scene highlight
- Gender colors (woman, man, other, unspecified)
- Revision colors (8 generation levels)

All colors are `DynamicColor` objects with separate `lightColor` and `darkColor` variants.

Sources: [BeatThemes framework], [Beat/User Interface Views/Theme Editor/ThemeEditor.m:76-183]()

### Theme Editor

The Theme Editor provides a GUI for customizing all theme colors [Beat/User Interface Views/Theme Editor/ThemeEditor.m]():

```mermaid
graph LR
    User["User"]
    ThemeEditor["ThemeEditor window"]
    ColorWells["Color Wells"]
    Timer["Update Timer"]
    Documents["All Documents"]
    
    User -->|Change color| ColorWells
    ColorWells -->|changeColor:| ThemeEditor
    ThemeEditor -->|Update theme| ThemeManager
    ThemeEditor -->|Schedule| Timer
    Timer -->|After 0.5s| ThemeEditor
    ThemeEditor -->|updateAllDocuments| Documents
    Documents -->|Reformat changed types| Documents
```

**Workflow:**
1. User opens Theme Editor via menu or plugin
2. Adjusts colors using `BeatThemeColorWell` color pickers
3. Each color change is debounced (0.5 second timer) [Beat/User Interface Views/Theme Editor/ThemeEditor.m:217-222]()
4. Timer fires and updates all open documents
5. Only affected element types are reformatted (efficient)
6. User saves or cancels changes

**BeatThemeColorWell** - Custom color well [Beat/User Interface Views/Theme Editor/BeatThemeColorWell.swift]():
```swift
@objc class BeatThemeColorWell: NSColorWell {
    @IBInspectable var themeKey: String = ""      // Theme property name
    @IBInspectable var darkColor: Bool = false    // Is this dark variant?
    @IBInspectable var commonColor: Bool = false  // Same for light/dark?
    @IBInspectable var lineType: String?          // Line type requiring reformat
}
```

Interface Builder configures each color well with its corresponding theme key, allowing the Theme Editor to generically update any theme property.

Sources: [Beat/User Interface Views/Theme Editor/ThemeEditor.m:76-240](), [Beat/User Interface Views/Theme Editor/BeatThemeColorWell.swift:13-35](), [Beat/User Interface Views/Theme Editor/Base.lproj/ThemeEditor.xib:9-240]()

### Dark Mode Support

Beat supports both light and dark modes through macOS appearance APIs and `DynamicColor`:

**Appearance Management** [Beat/Document Controller/Document Extensions/Document+ThemesAndAppearance.m]():

```objc
- (void)updateUIColors {
    if (@available(macOS 10.14, *)) {
        // Force window appearance based on theme
        NSAppearance *appearance = [NSAppearance appearanceNamed:
            (self.isDark) ? NSAppearanceNameDarkAqua : NSAppearanceNameAqua];
        self.documentWindow.appearance = appearance;
    }
    
    // Update all views
    self.backgroundView.layer.backgroundColor = bgColor.CGColor;
    [self.textView redrawUI];
    [self.marginView updateBackground];
}
```

**Automatic Theme Switching** - `BeatAutomaticAppearance` [Beat/User Interface Views/BeatAutomaticAppearance.swift]():
- Observes system appearance changes
- Switches between light/dark themes automatically
- User can enable/disable automatic switching

**Appearance Change Handling:**
- System posts `AppleInterfaceThemeChangedNotification` when appearance changes
- Document observes notification and calls `didChangeAppearance` [Beat/Document Controller/Document.m:545]()
- Debounced 0.5s to avoid rapid updates
- All UI elements redraw with new theme colors

Sources: [Beat/Document Controller/Document Extensions/Document+ThemesAndAppearance.m:20-129](), [Beat/User Interface Views/BeatAutomaticAppearance.swift]()

### Live Theme Updates

When theme colors change, documents update efficiently:

**Update Process** [Beat/Document Controller/Document Extensions/Document+ThemesAndAppearance.m:98-125](), [Beat/User Interface Views/Theme Editor/ThemeEditor.m:224-232]():

1. Theme Editor tracks which line types need reformatting in `typesRequiringUpdate` array
2. Timer fires after 0.5s of no color changes
3. For each open document:
   - `updateThemeAndReformat:` is called with affected types
   - Only lines of changed types are reformatted
   - Text colors, backgrounds, and UI elements update
4. Outline views, timeline, and margins redraw

**Efficient Reformatting** [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:472-500]():
```objc
- (void)updateThemeAndReformat:(NSArray*)types {
    [self updateTheme];  // Update UI colors
    
    for (Line* line in self.parser.lines) {
        bool reformat = false;
        
        if ([types containsObject:@"text"] ||
            [types containsObject:line.typeName] ||
            ([types containsObject:@"omit"] && line.omittedRanges.count > 0) ||
            ([types containsObject:@"note"] && line.noteRanges.count)) {
            reformat = true;
        }
        
        if (reformat) [self.formatting setTextColorFor:line];
    }
}
```

This selective reformatting avoids the performance cost of reformatting all lines when only specific element colors change.

Sources: [Beat/User Interface Views/Theme Editor/ThemeEditor.m:189-232](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:472-500]()

## Printing and Export

### Print Dialog

**BeatPrintDialog** [Beat/User Interface Views/Print & Export/BeatPrintDialog.m]() provides a comprehensive print interface:

```mermaid
graph TB
    User["User selects Print"]
    Document["Document"]
    PrintDialog["BeatPrintDialog"]
    Settings["BeatExportSettings"]
    Pagination["BeatPagination"]
    PDF["PDF Generation"]
    
    User --> Document
    Document --> PrintDialog
    PrintDialog --> Settings
    Settings --> Pagination
    Pagination --> PDF
    PDF --> PrintPreview["Print Preview"]
    PrintPreview --> Printer["NSPrintOperation"]
```

**Print Dialog Features:**
- Page range selection
- Scene filtering (by color, character, location)
- Revision filtering (show specific revision levels)
- Title page inclusion
- Scene numbering options
- Header/footer customization
- Paper size selection
- Print notes/synopses options

**Print Dialog Workflow** [Beat/User Interface Views/Print & Export/BeatPrintDialog.m]():
1. User opens print dialog via menu (⌘P)
2. Dialog presents as sheet over document window
3. User configures export settings
4. Settings are passed to `BeatExportSettings` object
5. Pagination engine creates layout with settings
6. PDF is rendered using `UIGraphicsPDFRenderer` (on macOS)
7. NSPrintOperation presents system print dialog
8. User sends to printer or saves as PDF

**PDF Generation Directly:**
Users can also create PDF without printing via "Create PDF..." menu item (⌘⇧P), which opens the same dialog but skips the print operation and directly saves to file.

Sources: [Beat/User Interface Views/Print & Export/BeatPrintDialog.m](), [Beat/Base.lproj/MainMenu.xib:153-162]()

### Export Formats

Beat exports to multiple file formats via the Export menu [Beat/Base.lproj/MainMenu.xib:214-259]():

| Format | Extension | Implementation | Purpose |
|--------|-----------|----------------|---------|
| Final Draft | .fdx | BeatFDXExport | Industry-standard format, preserves revisions |
| Outline | .txt | BeatOutlineExport | Plain text outline/beat sheet |
| Rich Text Format | .rtf | BeatRTFExport | Editable formatted document |
| Microsoft Word | .doc | BeatWordExport | Legacy Word format |

**Export Architecture:**

```mermaid
graph TB
    User["User selects Export"]
    Document["Document"]
    MenuItem["BeatFileExportMenuItem"]
    Manager["BeatExportManager"]
    Parser["Parser Lines"]
    ExportSettings["BeatExportSettings"]
    
    Exporter["Format-specific Exporter"]
    FDXExport["BeatFDXExport"]
    RTFExport["BeatRTFExport"]
    OutlineExport["BeatOutlineExport"]
    
    User --> MenuItem
    MenuItem --> Document
    Document --> Manager
    Manager --> ExportSettings
    Manager --> Parser
    
    Manager --> Exporter
    Exporter --> FDXExport
    Exporter --> RTFExport
    Exporter --> OutlineExport
    
    FDXExport --> File["Output File"]
    RTFExport --> File
    OutlineExport --> File
```

All export functionality is provided by the `BeatFileExport` framework [Frameworks/BeatFileExport/]().

**Export Settings:**
Export operations create a `BeatExportSettings` object that controls:
- Which scenes to include (filtered by color, character, etc.)
- Revision levels to include
- Page numbering style
- Title page inclusion
- Print synopses/notes
- Paper size and margins

Sources: [Beat/Base.lproj/MainMenu.xib:214-259](), [Frameworks/BeatFileExport/BeatFileExport/](), [Beat/Document Controller/Document+AdditionalActions.m:99-102]()

### Import Support

Beat can import from several screenplay formats via the Import menu [Beat/Base.lproj/MainMenu.xib:171-213]():

| Format | Extension | Method | Notes |
|--------|-----------|--------|-------|
| Final Draft | .fdx | `importFDX:` | Full import with revisions |
| Celtx | .celtx | `importCeltx:` | Extracts from XML |
| Highland | .highland | `importHighland:` | Fountain-based format |
| Fade In | .fadein | `importFadeIn:` | Another Fountain variant |
| Trelby | .trelby | `importTrelby:` | Open-source format |
| PDF | .pdf | `importPDF:` | OCR/text extraction |

**BeatFileImport** [Beat/User Interface Views/BeatFileImport.m]() handles import operations:
- Presents file picker for format
- Converts external format to Fountain
- Creates new document with converted text
- Preserves as much formatting/metadata as possible

Import operations use the `BeatFileExport` framework's import capabilities.

Sources: [Beat/Base.lproj/MainMenu.xib:171-213](), [Beat/User Interface Views/BeatFileImport.m]()

### Episode Printing

**BeatEpisodePrinter** [Beat/User Interface Views/Print & Export/BeatEpisodePrinter.m]() allows printing multiple screenplay "episodes" as a single PDF:

- Select multiple `.fountain` files
- Configure unified print settings
- Generates combined PDF with all episodes
- Useful for TV series with multiple episode scripts
- Accessed via "Print Episodes..." menu item

Sources: [Beat/User Interface Views/Print & Export/BeatEpisodePrinter.m](), [Beat/Base.lproj/MainMenu.xib:164-169]()

---

# Page: Document Class and Extensions

# Document Class and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Beat macOS.xcodeproj/project.pbxproj](Beat macOS.xcodeproj/project.pbxproj)
- Beat/Base.lproj/MainMenu.xib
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
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h](Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h)
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m](Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m)
- README.md

</details>



This document describes the `Document` class and its Objective-C categories (extensions) which form the core of the Beat macOS application's document architecture. The `Document` class inherits from `BeatDocumentBaseController` and implements macOS-specific functionality using a category-based code organization pattern.

For information about the cross-platform base functionality shared with iOS, see [Document Base Controller](#3.1). For iOS-specific document implementation, see [BeatDocumentViewController and Editor](#7.2).

---

## Purpose and Architecture

The `Document` class serves as the primary document controller for Beat on macOS. It inherits from `BeatDocumentBaseController` (which itself inherits from `NSDocument`) and implements the `BeatEditorDelegate` protocol, providing all editor-specific functionality for the macOS platform.

```mermaid
graph TB
    NSDocument["NSDocument<br/>(AppKit)"]
    BaseController["BeatDocumentBaseController<br/>(BeatCore Framework)"]
    Document["Document<br/>(macOS App)"]
    
    Categories["Document Categories<br/>• WindowManagement<br/>• ThemesAndAppearance<br/>• AdditionalActions<br/>• Sidebar<br/>• Menus<br/>• Lock<br/>• TextEvents<br/>• SceneActions<br/>• etc."]
    
    NSDocument --> BaseController
    BaseController --> Document
    Document --> Categories
    
    BaseController -.->|"Cross-platform<br/>shared code"| iOSDoc["BeatDocumentViewController<br/>(iOS)"]
    
    style Document fill:#d4edda
    style BaseController fill:#fff3cd
    style Categories fill:#e1f5ff
```

**Architecture: Document Class Hierarchy and Organization**

Sources: [Beat/Document Controller/Document.h:1-248](), [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:1-357](), [Beat/Document Controller/Document.m:1-220]()

---

## Document Class Responsibilities

The `Document` class manages macOS-specific concerns while delegating cross-platform functionality to its base class:

| Responsibility | Implementation |
|----------------|----------------|
| **NSDocument Lifecycle** | Data loading/saving via `readFromData:` and `dataOfType:` |
| **Window Management** | Window setup, resizing, tab management, fullscreen |
| **UI Components** | Text view, outline view, timeline, sidebar, preview |
| **Theme Application** | macOS appearance mode, window styling |
| **Plugin Windows** | Managing plugin panels and floating windows |
| **Editor Modes** | Edit, Review, Tagging, Focus modes |
| **User Settings** | Reading and applying macOS preferences |

The class conforms to multiple protocols including `BeatEditorDelegate`, `NSLayoutManagerDelegate`, `ContinuousFountainParserDelegate`, and `BeatTimerDelegate`.

Sources: [Beat/Document Controller/Document.h:66-248](), [Beat/Document Controller/Document.m:136-223]()

---

## Category-Based Code Organization

The `Document` class uses Objective-C categories to organize its extensive functionality into logical modules. This pattern allows related methods to be grouped in separate files while remaining part of the same class.

```mermaid
graph LR
    subgraph "Document.m"
        Core["Core Document<br/>• Initialization<br/>• Loading/Saving<br/>• Setup"]
    end
    
    subgraph "Categories"
        Window["WindowManagement<br/>• Window setup<br/>• Tab switching<br/>• Plugin windows"]
        
        Themes["ThemesAndAppearance<br/>• Dark mode<br/>• Color updates<br/>• UI refresh"]
        
        Actions["AdditionalActions<br/>• Plugin execution<br/>• View toggling<br/>• Mode switching"]
        
        Sidebar["Sidebar<br/>• Sidebar visibility<br/>• Tab management"]
        
        Menus["Menus<br/>• Menu validation<br/>• Menu actions"]
        
        Lock["Lock<br/>• Document locking<br/>• Lock UI"]
        
        Text["TextEvents<br/>• Text delegate<br/>• Selection changes"]
        
        Scene["SceneActions<br/>• Scene manipulation<br/>• Scene navigation"]
        
        More["+ Others<br/>• QuickSettings<br/>• RevisionActions<br/>• SceneColorPicker<br/>• etc."]
    end
    
    Core --> Window
    Core --> Themes
    Core --> Actions
    Core --> Sidebar
    Core --> Menus
    Core --> Lock
    Core --> Text
    Core --> Scene
    Core --> More
```

**Diagram: Document Category Organization**

Sources: [Beat/Document Controller/Document.m:82-96]()

---

## Key Categories and Their Functions

### Document+WindowManagement

Handles all window-related operations including setup, resizing, tab management, and plugin window coordination.

**Key Methods:**
- `setupWindow` - Initializes window appearance, constraints, and frame
- `showTab:` - Switches between editor, preview, and card views
- `registerWindow:owner:` - Tracks assisting windows
- `showPluginWindowsForCurrentDocument` - Manages plugin window visibility across documents

The category implements `NSWindowDelegate` to respond to window events like `windowDidBecomeMain:`, `windowDidResignKey:`, and `windowDidResize:`.

Sources: [Beat/Document Controller/Document Extensions/Document+WindowManagement.m:1-248](), [Beat/Document Controller/Document Extensions/Document+WindowManagement.h:1-29]()

### Document+ThemesAndAppearance

Manages theme application and appearance updates across the document window and all subviews.

**Key Methods:**
- `updateUIColors` - Forces all views to redraw with current theme
- `updateTheme` - Applies theme colors to text view and UI elements
- `loadSelectedTheme:` - Loads theme for current or all documents
- `didChangeAppearance` - Responds to system appearance changes

Sources: [Beat/Document Controller/Document Extensions/Document+ThemesAndAppearance.m:1-130]()

### Document+AdditionalActions

Contains action handlers for various UI interactions and feature toggles.

**Key Methods:**
- `runPlugin:` - Executes plugin from menu item
- `preview:` - Toggles preview view
- `toggleCards:` - Switches to card view
- `toggleReview:` - Enables/disables review mode
- `selectStylesheet:` - Changes document stylesheet
- `showTimer:` - Displays productivity timer
- `goToScene:` - Opens scene search dialog
- `showTagEditor:` - Opens tag management window

Sources: [Beat/Document Controller/Document Extensions/Document+AdditionalActions.m:1-297]()

---

## Document Lifecycle

The Document class follows a multi-stage initialization and loading process:

```mermaid
sequenceDiagram
    participant App as Application
    participant NSDoc as NSDocument
    participant Doc as Document
    participant Base as BeatDocumentBaseController
    participant Parser as ContinuousFountainParser
    participant UI as UI Components
    
    App->>NSDoc: Open Document
    NSDoc->>Doc: readFromData:ofType:
    Doc->>Base: readBeatDocumentString:
    Base-->>Doc: content (settings extracted)
    
    NSDoc->>Doc: windowControllerWillLoadNib:
    Doc->>Base: Initialize documentSettings
    Doc->>Parser: initWithString:delegate:
    
    NSDoc->>Doc: windowControllerDidLoadNib:
    Doc->>Doc: setup
    Doc->>Doc: setupWindow
    Doc->>UI: Initialize views
    Doc->>Doc: setupDocument
    Doc->>Parser: Parse content
    Doc->>Doc: renderDocument
    
    Note over Doc: Async formatting...
    
    Doc->>Doc: loadingComplete
    Doc->>UI: Reveal views
    Doc->>Doc: Restore plugins
    
    Note over Doc: Document ready
```

**Diagram: Document Initialization Flow**

### Lifecycle Stages

#### 1. Data Loading
- `readFromData:ofType:` - Loads file data [Document.m:312-331]()
- `readBeatDocumentString:` - Extracts settings block and content [BeatDocumentBaseController.m:144-161]()

#### 2. Pre-Window Setup
- `windowControllerWillLoadNib:` - Initializes settings and parser [Document.m:241-251]()

#### 3. Window and View Setup
- `windowControllerDidLoadNib:` - Creates window and views [Document.m:253-270]()
- `setup` - Initializes formatting, plugins, themes [Document.m:410-443]()
- `setupWindow` - Configures window size and appearance

#### 4. Document Setup
- `setupDocument` - Initializes parser, loads text [Document.m:446-476]()
- `renderDocument` - Performs initial formatting (async)

#### 5. Loading Complete
- `loadingComplete` - Finalizes setup, restores state [Document.m:478-536]()

Sources: [Beat/Document Controller/Document.m:228-536]()

---

## Integration with Base Controller

The `Document` class leverages functionality from `BeatDocumentBaseController` for cross-platform operations:

```mermaid
graph TB
    subgraph "Document (macOS)"
        DocUI["UI Management<br/>• Window setup<br/>• View initialization<br/>• macOS appearance"]
        DocLife["NSDocument Lifecycle<br/>• readFromData<br/>• dataOfType<br/>• writeSafelyToURL"]
        DocMac["macOS Features<br/>• Tab management<br/>• Touch bar<br/>• Plugin windows"]
    end
    
    subgraph "BeatDocumentBaseController"
        BaseText["Text Management<br/>• textDidChange<br/>• selectedRange<br/>• text cache"]
        BaseFormat["Formatting<br/>• applyFormatChanges<br/>• reformatAllLines"]
        BaseSave["Document File Creation<br/>• createDocumentFile<br/>• Bake revisions<br/>• Settings serialization"]
        BaseParser["Parser Interface<br/>• currentLine<br/>• currentScene<br/>• outline"]
    end
    
    DocUI -.-> BaseFormat
    DocLife -.-> BaseSave
    DocMac -.-> BaseParser
    
    BaseText --> TextStorage["NSTextStorage"]
    BaseFormat --> Formatting["BeatEditorFormatting"]
    BaseSave --> Settings["BeatDocumentSettings"]
    BaseParser --> Parser["ContinuousFountainParser"]
```

**Diagram: Document and Base Controller Responsibilities**

### Delegation Pattern

Methods in `Document` often delegate to the base controller:

```
// macOS-specific implementation
- (void)windowDidResize:(NSNotification *)notification {
    // Update document settings (cross-platform)
    [self.documentSettings setFloat:DocSettingWindowWidth as:width];
    // Trigger layout update (cross-platform)
    [self updateLayout];
}
```

Sources: [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:1-920](), [Beat/Document Controller/Document.m:1-582]()

---

## Key Properties and State

The `Document` class manages extensive state for the editor:

| Property | Type | Purpose |
|----------|------|---------|
| `documentWindow` | `NSWindow*` | Main document window |
| `textView` | `BeatTextView*` | Primary text editor view |
| `outlineView` | `BeatOutlineView*` | Sidebar outline view |
| `previewController` | `BeatPreviewController*` | Preview rendering manager |
| `mode` | `BeatEditorMode` | Current editor mode (Edit/Review/Tagging) |
| `sidebarVisible` | `bool` | Sidebar visibility state |
| `magnification` | `CGFloat` | Current zoom level |
| `runningPlugins` | `NSMutableDictionary*` | Active plugin instances |
| `assistingWindows` | `NSMutableDictionary*` | Secondary windows owned by plugins |
| `currentTab` | `NSTabViewItem*` | Active main tab (editor/preview/cards) |

Sources: [Beat/Document Controller/Document.h:66-248]()

---

## Cross-Platform Strategy

The Document class achieves code reuse through inheritance and protocol conformance:

```mermaid
graph TB
    subgraph "macOS: Document"
        MacInit["NSDocument Lifecycle"]
        MacUI["AppKit Integration"]
        MacWindow["Window Management"]
    end
    
    subgraph "Shared: BeatDocumentBaseController"
        SharedParser["Parser Management"]
        SharedFormat["Formatting Engine"]
        SharedText["Text I/O"]
        SharedSettings["Document Settings"]
    end
    
    subgraph "iOS: BeatDocumentViewController"
        iOSInit["UIDocument Integration"]
        iOSUI["UIKit Integration"]
        iOSNav["Navigation"]
    end
    
    subgraph "Protocols"
        EditorDelegate["BeatEditorDelegate<br/>Common Interface"]
    end
    
    MacInit --> SharedParser
    MacUI --> SharedFormat
    MacWindow --> SharedText
    
    iOSInit --> SharedParser
    iOSUI --> SharedFormat
    iOSNav --> SharedText
    
    MacInit -.->|conforms| EditorDelegate
    iOSInit -.->|conforms| EditorDelegate
    
    SharedSettings --> EditorDelegate
```

**Diagram: Cross-Platform Code Sharing Strategy**

This architecture allows the same core frameworks (`BeatCore`, `BeatParsing`, `BeatPagination2`) to work on both platforms while platform-specific code remains isolated in the top-level application classes.

Sources: [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:1-357](), [Beat/Document Controller/Document.h:1-248]()

---

## Document Save Process

The saving process merges document content with settings metadata:

```mermaid
sequenceDiagram
    participant NSDoc as NSDocument
    participant Doc as Document
    participant Base as BeatDocumentBaseController
    participant Parser as Parser
    participant Settings as BeatDocumentSettings
    
    NSDoc->>Doc: dataOfType:
    Doc->>Base: createDocumentFile
    Base->>Base: bakeRevisions
    Base->>Parser: screenplayForSaving
    Parser-->>Base: fountain text
    Base->>Settings: Collect metadata
    Note over Settings: Revisions, tags,<br/>plugins, caret position
    Settings-->>Base: JSON settings block
    Base->>Base: Merge content + settings
    Base-->>Doc: Complete document string
    Doc->>Doc: dataUsingEncoding
    Doc-->>NSDoc: NSData
```

**Diagram: Document Save Flow**

The `createDocumentFile` method in the base controller assembles the final document by:
1. Baking revision markers into line objects
2. Collecting all metadata (revisions, tags, active plugins, caret position)
3. Serializing settings to JSON
4. Appending settings block to content with markers

Sources: [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:682-760](), [Beat/Document Controller/Document.m:276-305]()

---

## Category Implementation Pattern

Categories allow protocol conformance to be split across multiple files:

```objective-c
// Document+WindowManagement.h
@interface Document (WindowManagement) <NSWindowDelegate>
- (void)setupWindow;
- (void)registerWindow:(NSWindow*)window owner:(id)owner;
@end

// Document+ThemesAndAppearance.h
@interface Document (ThemesAndAppearance)
- (void)updateUIColors;
- (void)loadSelectedTheme:(bool)forAll;
@end
```

The main `Document` class suppresses protocol warnings because conformance is provided across categories:

```objective-c
#pragma clang diagnostic ignored "-Wprotocol"
@implementation Document
// Core implementation
@end
```

This pattern enables:
- **Logical organization** - Related functionality grouped together
- **Easier navigation** - Developers find methods by category
- **Reduced merge conflicts** - Changes in different areas touch different files
- **Clearer separation of concerns** - Each category has a focused purpose

Sources: [Beat/Document Controller/Document.m:134-136](), [Beat/Document Controller/Document Extensions/Document+WindowManagement.h:1-29]()

---

# Page: macOS UI Components

# macOS UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Beat macOS.xcodeproj/project.pbxproj](Beat macOS.xcodeproj/project.pbxproj)
- Beat/Base.lproj/MainMenu.xib
- README.md

</details>



This page documents the user interface components specific to the Beat macOS application. It covers the custom views, controls, panels, and window architecture that make up the editor interface.

For information about the cross-platform document controller logic, see [Document Base Controller](#3.1). For iOS-specific UI components, see [iOS Application](#7). For theme customization UI, see [Theme Editor and Appearance](#6.3).

## Purpose and Scope

This document catalogs the macOS-specific UI components in Beat, including:
- Main window architecture and XIB-based layouts
- Custom text editing views and supporting components
- Outline and sidebar views
- Timeline and analysis visualizations
- Custom controls, buttons, and input elements
- Dialog boxes and panels for specific operations
- Integration with macOS-specific UI patterns (split views, popovers, etc.)

The components described here are macOS-exclusive and use AppKit APIs. They interact with the cross-platform `BeatDocumentBaseController` through the `BeatEditorDelegate` protocol.

## Main Window Architecture

The primary macOS window is defined in `Document.xib` and managed by the `Document` class, which inherits from `BeatDocumentBaseController`. The window uses an `NSSplitView` hierarchy to organize the editor, sidebar, and optional panels.

**Window Component Hierarchy**

```mermaid
graph TD
    Window["NSWindow<br/>(BeatDocumentWindow)"]
    ContentView["Content View"]
    MainSplit["Main NSSplitView<br/>splitView"]
    EditorContainer["Editor Container"]
    SidebarContainer["Sidebar Container<br/>sidebarView"]
    
    ScrollView["ScrollView<br/>Custom NSScrollView"]
    TextView["BeatTextView<br/>Custom NSTextView"]
    MarginView["MarginView<br/>Left margin ruler"]
    PageNumberRuler["PageNumberRulerView<br/>Right ruler"]
    
    SidebarTabs["BeatSidebarTabView<br/>Tab selector"]
    OutlineView["BeatOutlineView"]
    CardView["SceneCards"]
    NotesView["BeatNotepadView"]
    
    Window --> ContentView
    ContentView --> MainSplit
    MainSplit --> EditorContainer
    MainSplit --> SidebarContainer
    
    EditorContainer --> ScrollView
    ScrollView --> TextView
    ScrollView --> MarginView
    ScrollView --> PageNumberRuler
    
    SidebarContainer --> SidebarTabs
    SidebarTabs --> OutlineView
    SidebarTabs --> CardView
    SidebarTabs --> NotesView
```

Sources: [Beat macOS.xcodeproj/project.pbxproj:325-326](), [Beat/Base.lproj/MainMenu.xib]()

### Split View Management

The main window uses an `NSSplitView` with a custom handle (`TKSplitHandle`) to separate the editor from the sidebar. The split view delegate is implemented in `Document+SplitViewDelegate.swift`.

| Split View Section | Purpose | Collapsible | Default Width |
|-------------------|---------|-------------|---------------|
| Editor pane | Main text editing area | No | Variable (remaining) |
| Sidebar pane | Outline/cards/notes | Yes | ~300pt |

The sidebar visibility is managed through `Document+Sidebar.m`, which handles showing/hiding the sidebar and preserving the split position in user defaults.

Sources: [Beat macOS.xcodeproj/project.pbxproj:333-335](), [Beat macOS.xcodeproj/project.pbxproj:89](), [Beat macOS.xcodeproj/project.pbxproj:56]()

## Text Editing Components

### BeatTextView

`BeatTextView` is the central custom text view that extends `NSTextView` with screenplay-specific functionality. It is the macOS-specific implementation of the cross-platform text editing interface.

**BeatTextView Class Structure**

```mermaid
graph TB
    NSTextView["NSTextView<br/>(AppKit)"]
    BeatTextView["BeatTextView"]
    
    Categories["Extensions/Categories"]
    Popovers["BeatTextView+Popovers"]
    Tagging["BeatTextView+Tagging"]
    ForceElement["BeatTextView+ForceElement"]
    FocusMode["BeatTextView+FocusMode"]
    SelectionEvents["BeatTextView+SelectionEvents"]
    TabBehavior["BeatTextView+TabBehavior"]
    
    NSTextView --> BeatTextView
    BeatTextView --> Categories
    Categories --> Popovers
    Categories --> Tagging
    Categories --> ForceElement
    Categories --> FocusMode
    Categories --> SelectionEvents
    Categories --> TabBehavior
```

Key responsibilities:
- **Autocomplete**: Character and scene heading autocompletion
- **Context menus**: Right-click menus for formatting and scene operations
- **Drag & drop**: Custom pasteboard handling via `BeatPasteboardItem`
- **Focus mode**: Dimming non-active paragraphs
- **Popovers**: Displaying inline UI for tagging and element forcing
- **Selection tracking**: Notifying document controller of caret/selection changes

Sources: [Beat macOS.xcodeproj/project.pbxproj:260-261](), [Beat macOS.xcodeproj/project.pbxproj:52](), [Beat macOS.xcodeproj/project.pbxproj:109](), [Beat macOS.xcodeproj/project.pbxproj:138](), [Beat macOS.xcodeproj/project.pbxproj:169](), [Beat macOS.xcodeproj/project.pbxproj:372-374](), [Beat macOS.xcodeproj/project.pbxproj:339-341]()

### ScrollView and Supporting Views

The text view is embedded in a custom `ScrollView` (extending `NSScrollView`) with several supporting components:

**Text View Container Components**

```mermaid
graph LR
    ScrollView["ScrollView<br/>Custom NSScrollView"]
    ClipView["BeatClipView<br/>Custom NSClipView"]
    TextView["BeatTextView"]
    MarginView["MarginView<br/>Left ruler view"]
    PageRuler["PageNumberRulerView<br/>Right ruler view"]
    Scroller["BeatMarkerScroller<br/>Custom NSScroller"]
    
    ScrollView --> ClipView
    ScrollView --> MarginView
    ScrollView --> PageRuler
    ScrollView --> Scroller
    ClipView --> TextView
```

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `ScrollView` | Container for text view | Custom zoom handling |
| `BeatClipView` | Content clipping | Manages document rect |
| `MarginView` | Left margin ruler | Shows scene numbers, revision markers |
| `PageNumberRulerView` | Right ruler | Displays page numbers and navigation |
| `BeatMarkerScroller` | Scroll bar | Shows colored markers for scenes/revisions |

Sources: [Beat macOS.xcodeproj/project.pbxproj:262-265](), [Beat macOS.xcodeproj/project.pbxproj:142](), [Beat macOS.xcodeproj/project.pbxproj:266-268](), [Beat macOS.xcodeproj/project.pbxproj:394-395]()

### BeatTextStorage

`BeatTextStorage` is a custom `NSTextStorage` subclass that optimizes attribute changes for screenplay formatting. It batches editing notifications to prevent excessive reflows during formatting operations.

Sources: [Beat macOS.xcodeproj/project.pbxproj:363-364]()

## Sidebar Components

The sidebar provides access to multiple document views through a tab interface managed by `BeatSidebarTabView`.

### BeatSidebarTabView

A segmented control that switches between different sidebar modes:

| Tab | View | Purpose |
|-----|------|---------|
| Outline | `BeatOutlineView` | Hierarchical scene list |
| Cards | `SceneCards` | Index card view (web-based) |
| Notes | `BeatNotepadView` | Scratchpad for notes |

Sources: [Beat macOS.xcodeproj/project.pbxproj:80]()

### BeatOutlineView

**Outline View Architecture**

```mermaid
graph TD
    OutlineView["BeatOutlineView<br/>Custom NSOutlineView"]
    DataSource["Document<br/>(NSOutlineViewDataSource)"]
    Delegate["Document<br/>(NSOutlineViewDelegate)"]
    Cell["BeatOutlineViewCell<br/>Custom cell view"]
    Settings["BeatOutlineSettings<br/>Filter/color controls"]
    Filtering["SceneFiltering<br/>Filter logic"]
    
    OutlineView --> DataSource
    OutlineView --> Delegate
    OutlineView --> Cell
    OutlineView --> Settings
    DataSource --> Filtering
```

`BeatOutlineView` displays a hierarchical tree of scenes and sections. Each item corresponds to an `OutlineScene` from the parser. The view supports:

- **Scene reordering**: Drag & drop to reorganize scenes
- **Filtering**: Show/hide scenes by color, character, location
- **Collapsing**: Expand/collapse sections
- **Context menus**: Right-click operations on scenes
- **Live updates**: Reflects parser changes immediately

The cell rendering is handled by `BeatOutlineViewCell`, which displays:
- Scene number
- Scene heading text
- Color indicator
- Synopsis preview
- Scene duration (if available)

Sources: [Beat macOS.xcodeproj/project.pbxproj:291-292](), [Beat macOS.xcodeproj/project.pbxproj:297-298](), [Beat macOS.xcodeproj/project.pbxproj:103](), [Beat macOS.xcodeproj/project.pbxproj:127](), [Beat macOS.xcodeproj/project.pbxproj:289-290]()

### Scene Filtering

`SceneFiltering` provides the filtering logic for the outline view:

```mermaid
graph LR
    AllScenes["All Scenes<br/>(from Parser)"]
    FilterEngine["SceneFiltering"]
    FilteredScenes["Filtered Scenes"]
    
    ColorFilter["Color Filter"]
    CharacterFilter["Character Filter"]
    LocationFilter["Location Filter"]
    
    AllScenes --> FilterEngine
    FilterEngine --> ColorFilter
    FilterEngine --> CharacterFilter
    FilterEngine --> LocationFilter
    ColorFilter --> FilteredScenes
    CharacterFilter --> FilteredScenes
    LocationFilter --> FilteredScenes
```

Sources: [Beat macOS.xcodeproj/project.pbxproj:289-290](), [Beat macOS.xcodeproj/project.pbxproj:116]()

### BeatOutlineSettings

A popover panel (`BeatOutlineSettings.xib`) containing controls for:
- Color filter checkboxes
- Character filter dropdown
- Location filter dropdown
- Show/hide synopsis toggle
- Show/hide notes toggle

Sources: [Beat macOS.xcodeproj/project.pbxproj:293-296](), [Beat macOS.xcodeproj/project.pbxproj:191](), [Beat macOS.xcodeproj/project.pbxproj:132]()

## Timeline and Analysis Views

### BeatTimeline

A horizontal timeline view that displays scenes as colored blocks proportional to their duration/length.

**Timeline Component Structure**

```mermaid
graph TD
    Timeline["BeatTimeline<br/>Main view"]
    Container["HorizontalPinchView<br/>Zoomable container"]
    Items["BeatTimelineItem[]<br/>Individual scene blocks"]
    Popover["TouchTimelinePopover<br/>Scene info on hover"]
    PopoverView["TouchTimelineView<br/>Popover content"]
    
    Timeline --> Container
    Container --> Items
    Timeline --> Popover
    Popover --> PopoverView
```

Features:
- **Color coding**: Scenes colored by user-assigned colors
- **Zoom**: Pinch to zoom via `HorizontalPinchView`
- **Tooltips**: Hover over scene for details in `TouchTimelinePopover`
- **Navigation**: Click scene to jump to it in editor
- **Filtering**: Respects outline view filters

Sources: [Beat macOS.xcodeproj/project.pbxproj:303-304](), [Beat macOS.xcodeproj/project.pbxproj:69](), [Beat macOS.xcodeproj/project.pbxproj:273-276](), [Beat macOS.xcodeproj/project.pbxproj:114](), [Beat macOS.xcodeproj/project.pbxproj:299-302](), [Beat macOS.xcodeproj/project.pbxproj:57]()

### BeatTimelineItem

Individual scene blocks in the timeline. Each item stores:
- Scene reference (`OutlineScene`)
- Color
- Width (proportional to duration)
- Position in timeline

Sources: [Beat macOS.xcodeproj/project.pbxproj:273-274](), [Beat macOS.xcodeproj/project.pbxproj:114]()

### Scene Cards (Web-based)

The cards view is implemented using a `WKWebView` displaying an HTML interface (`CardWindow.html`) with JavaScript interactivity (`CardView.js`). The web view communicates with the native app via `WKScriptMessageHandler`.

Sources: [Beat macOS.xcodeproj/project.pbxproj:206](), [Beat macOS.xcodeproj/project.pbxproj:216]()

## Preview Components

### BeatPreviewController

A window controller for displaying paginated preview of the screenplay.

**Preview Window Architecture**

```mermaid
graph TD
    Controller["BeatPreviewController<br/>NSWindowController"]
    Window["Preview Window"]
    PreviewView["BeatPreviewView<br/>Custom view"]
    Settings["BeatPreviewSettings<br/>Panel for options"]
    PageView["BeatPaginationPage[]<br/>Rendered pages"]
    Thumbnails["BeatPageThumbnailView<br/>Page browser"]
    
    Controller --> Window
    Controller --> Settings
    Window --> PreviewView
    PreviewView --> PageView
    PreviewView --> Thumbnails
```

Features:
- **Live pagination**: Updates as document changes
- **Page navigation**: Jump to specific pages
- **Thumbnail browser**: `BeatPageThumbnailView` shows miniatures
- **Print preparation**: Generates print-ready layout
- **Settings panel**: Configure header, page numbers, watermarks

Sources: [Beat macOS.xcodeproj/project.pbxproj:318-319](), [Beat macOS.xcodeproj/project.pbxproj:165](), [Beat macOS.xcodeproj/project.pbxproj:93](), [Beat macOS.xcodeproj/project.pbxproj:124](), [Beat macOS.xcodeproj/project.pbxproj:342-345]()

### BeatPreviewSettings

A sheet/panel for configuring preview options:
- Page header text
- Page numbering style
- Watermark text
- Include/exclude title page
- Show/hide scene numbers

Sources: [Beat macOS.xcodeproj/project.pbxproj:194](), [Beat macOS.xcodeproj/project.pbxproj:108]()

### BeatPrintView

A specialized view for rendering during print operations. Uses `BeatPagination2` to generate pages and draws them using `NSLayoutManager`.

Sources: [Beat macOS.xcodeproj/project.pbxproj:85]()

### BeatPrintDialog

The main print dialog (`BeatPrintDialog.xib`) presents options before printing:
- Paper size selection
- Page range
- Include title page
- Header/footer customization
- Export to PDF vs. print

Sources: [Beat macOS.xcodeproj/project.pbxproj:13-14](), [Beat macOS.xcodeproj/project.pbxproj:146](), [Beat macOS.xcodeproj/project.pbxproj:213]()

## Custom Controls and Buttons

### Button Components

Beat includes several custom button classes for specialized UI needs:

| Class | Purpose | Style |
|-------|---------|-------|
| `BeatEditorButton` | Toolbar buttons in editor | Flat, icon-based |
| `BeatRoundedButton` | Action buttons | Rounded corners |
| `RoundedButton` | Generic rounded button | Customizable radius |
| `FlatButton` | Minimal flat button | No border |
| `BeatLockButton` | Document lock toggle | Lock icon with state |
| `BeatLaunchButton` | Launch screen actions | Prominent style |

Sources: [Beat macOS.xcodeproj/project.pbxproj:144](), [Beat macOS.xcodeproj/project.pbxproj:279-284](), [Beat macOS.xcodeproj/project.pbxproj:119](), [Beat macOS.xcodeproj/project.pbxproj:36-37](), [Beat macOS.xcodeproj/project.pbxproj:152]()

### Color and UI Elements

**Custom Color Controls**

```mermaid
graph LR
    ColorControls["Color UI Components"]
    
    ColorView["ColorView<br/>Colored rectangle"]
    ColorCheckbox["ColorCheckbox<br/>Checkbox with color"]
    ColorMenuItem["BeatColorMenuItem<br/>Menu item with color"]
    ColorLabelView["BeatColorLabelView<br/>Scene color label"]
    
    ColorControls --> ColorView
    ColorControls --> ColorCheckbox
    ColorControls --> ColorMenuItem
    ColorControls --> ColorLabelView
```

- `ColorView`: Simple colored rectangle view for UI decoration
- `ColorCheckbox`: Checkbox with associated color indicator (used in filters)
- `BeatColorMenuItem`: Menu item that displays a color swatch
- `BeatColorLabelView`: Shows scene color in outline/cards

Sources: [Beat macOS.xcodeproj/project.pbxproj:277-278](), [Beat macOS.xcodeproj/project.pbxproj:113](), [Beat macOS.xcodeproj/project.pbxproj:287-288](), [Beat macOS.xcodeproj/project.pbxproj:83](), [Beat macOS.xcodeproj/project.pbxproj:77](), [Beat macOS.xcodeproj/project.pbxproj:153]()

### Switches and Toggles

- `ITSwitch`: Toggle switch control (on/off)
- `BeatSegmentedControl` / `BeatSegmentedCell`: Custom segmented control
- `BeatCheckboxCell`: Custom checkbox appearance

Sources: [Beat macOS.xcodeproj/project.pbxproj:130](), [Beat macOS.xcodeproj/project.pbxproj:156](), [Beat macOS.xcodeproj/project.pbxproj:161](), [Beat macOS.xcodeproj/project.pbxproj:92]()

### Text Input Components

- `VerticallyCenteredTextField`: Text field with centered text
- `BottomAlignedTextField`: Text field with bottom alignment
- `TagTextView`: Text view for tag editing

Sources: [Beat macOS.xcodeproj/project.pbxproj:44-47](), [Beat macOS.xcodeproj/project.pbxproj:151](), [Beat macOS.xcodeproj/project.pbxproj:117](), [Beat macOS.xcodeproj/project.pbxproj:59]()

## Dialog Boxes and Panels

### Modal Dialogs

**Modal Input Dialog**

```mermaid
graph LR
    Trigger["User Action"]
    BeatModalInput["BeatModalInput<br/>Modal dialog"]
    TextField["NSTextField<br/>Input field"]
    Buttons["OK/Cancel<br/>Buttons"]
    Completion["Completion Block"]
    
    Trigger --> BeatModalInput
    BeatModalInput --> TextField
    BeatModalInput --> Buttons
    Buttons --> Completion
```

`BeatModalInput` provides a simple modal dialog for text input, used for:
- Adding sections
- Renaming scenes
- Creating macros
- Custom character names

Sources: [Beat macOS.xcodeproj/project.pbxproj:48](), [Beat macOS.xcodeproj/project.pbxproj:100]()

### Specialized Panels

| Panel | XIB File | Purpose |
|-------|----------|---------|
| `BeatTitlePageEditor` | `BeatTitlePageEditor.xib` | Edit title page metadata |
| `BeatSceneHeadingSearch` | `BeatSceneHeadingSearch.xib` | Quick scene finder |
| `BeatRevisionManagement` | `DowngradeRevisions.xib` | Manage revision generations |
| `BeatQuickSettings` | `BeatQuickSettings.xib` | Quick document settings popover |
| `BeatDocumentSettingWindow` | `BeatDocumentSettingWindow.xib` | Comprehensive document settings |

Sources: [Beat macOS.xcodeproj/project.pbxproj:42-43](), [Beat macOS.xcodeproj/project.pbxproj:136](), [Beat macOS.xcodeproj/project.pbxproj:15-16](), [Beat macOS.xcodeproj/project.pbxproj:49-50](), [Beat macOS.xcodeproj/project.pbxproj:404-407](), [Beat macOS.xcodeproj/project.pbxproj:227](), [Beat macOS.xcodeproj/project.pbxproj:78](), [Beat macOS.xcodeproj/project.pbxproj:237](), [Beat macOS.xcodeproj/project.pbxproj:61]()

### BeatTitlePageEditor

A sheet for editing title page fields using a form interface:
- Title, Author, Contact fields
- Additional custom fields
- Live preview
- Template selection

Sources: [Beat macOS.xcodeproj/project.pbxproj:229](), [Beat macOS.xcodeproj/project.pbxproj:42-43](), [Beat macOS.xcodeproj/project.pbxproj:136]()

### BeatSceneHeadingSearch

A popover for quickly finding and navigating to scenes:
- Search field with filtering
- List of matching scenes
- Keyboard navigation
- Scene color indicators

Sources: [Beat macOS.xcodeproj/project.pbxproj:15-16](), [Beat macOS.xcodeproj/project.pbxproj:49-50](), [Beat macOS.xcodeproj/project.pbxproj:118](), [Beat macOS.xcodeproj/project.pbxproj:199]()

### BeatQuickSettings

A compact popover for common settings:
- Show/hide scene numbers
- Show/hide page numbers
- Lock document
- Quick style switching

Sources: [Beat macOS.xcodeproj/project.pbxproj:227](), [Beat macOS.xcodeproj/project.pbxproj:78](), [Beat macOS.xcodeproj/project.pbxproj:98]()

## Timer and Focus Tools

### BeatTimer and BeatTimerView

A writing timer to track session duration:

**Timer Component Structure**

```mermaid
graph TD
    Timer["BeatTimer<br/>Timer logic"]
    TimerView["BeatTimerView<br/>Display view"]
    TimerWindow["BeatTimerWindow<br/>Floating window"]
    TimerXIB["BeatTimerWindow.xib"]
    
    Timer --> TimerView
    TimerView --> TimerWindow
    TimerWindow --> TimerXIB
```

Features:
- Count-up timer for writing sessions
- Pause/resume
- Floating window option
- Session statistics

Sources: [Beat macOS.xcodeproj/project.pbxproj:305-308](), [Beat macOS.xcodeproj/project.pbxproj:91](), [Beat macOS.xcodeproj/project.pbxproj:145](), [Beat macOS.xcodeproj/project.pbxproj:106](), [Beat macOS.xcodeproj/project.pbxproj:196]()

### BeatModeDisplay

A subtle indicator showing the current editor mode (e.g., "Page Mode", "Edit Mode", "Tag Mode").

Sources: [Beat macOS.xcodeproj/project.pbxproj:256-257](), [Beat macOS.xcodeproj/project.pbxproj:68]()

## Tagging and Review UI

### Tag Editor

**Tag Editor Interface**

```mermaid
graph TD
    TagEditor["BeatTagEditor.storyboard"]
    TabView["BeatTagEditorTabView<br/>Tab container"]
    TagList["Tag definition list"]
    TagReport["BeatTagReportView<br/>Tagged range report"]
    
    TagEditor --> TabView
    TabView --> TagList
    TabView --> TagReport
```

The tag editor is a storyboard-based interface for:
- Defining tag types
- Assigning tags to text ranges
- Viewing tag reports
- Exporting tag data

Sources: [Beat macOS.xcodeproj/project.pbxproj:220](), [Beat macOS.xcodeproj/project.pbxproj:76](), [Beat macOS.xcodeproj/project.pbxproj:143]()

### BeatReviewList

A list view for displaying review comments and notes:
- Shows all notes/comments in document
- Click to navigate to note location
- Filter by type
- Color-coded by category

Sources: [Beat macOS.xcodeproj/project.pbxproj:60]()

## Character and Statistics UI

### BeatCharacterList

A panel listing all characters in the screenplay:
- Character name
- Line count
- Scene count
- Gender assignment
- Filter scenes by character

Sources: [Beat macOS.xcodeproj/project.pbxproj:125]()

### BeatCharacterEditor

A comprehensive interface (`BeatCharacterEditorView.xib`) for managing character metadata:
- Character name variants
- Gender assignment
- Biography/notes
- Merge duplicate characters

Sources: [Beat macOS.xcodeproj/project.pbxproj:238](), [Beat macOS.xcodeproj/project.pbxproj:396-397](), [Beat macOS.xcodeproj/project.pbxproj:170]()

### Plugin-based Views

Some analysis views are implemented as built-in plugins:
- **BeatStatistics.beatPlugin**: Detailed statistics (via HTML UI)
- **Find Longest Scene.beatPlugin**: Scene length analysis
- **Gather Scenes by Color.beatPlugin**: Color-based grouping

These use `BeatPluginWebView` (see [Plugin UI System](#5.3)) to display HTML-based interfaces.

Sources: [Beat macOS.xcodeproj/project.pbxproj:218](), [Beat macOS.xcodeproj/project.pbxproj:224](), [Beat macOS.xcodeproj/project.pbxproj:17](), [Beat macOS.xcodeproj/project.pbxproj:209]()

## Browser and Launch Screen

### BeatBrowserView

The "launch screen" when no documents are open (`BeatBrowserView.xib`):

**Launch Screen Layout**

```mermaid
graph TD
    Browser["BeatBrowserView"]
    Logo["Beat Logo"]
    RecentFiles["RecentFiles<br/>Recent document list"]
    RecentCell["BeatRecentFileCell<br/>File item view"]
    Actions["Action Buttons"]
    NewDoc["BeatLaunchButton<br/>New Document"]
    OpenDoc["BeatLaunchButton<br/>Open..."]
    Templates["BeatLaunchButton<br/>Templates"]
    
    Browser --> Logo
    Browser --> RecentFiles
    Browser --> Actions
    RecentFiles --> RecentCell
    Actions --> NewDoc
    Actions --> OpenDoc
    Actions --> Templates
```

Features:
- Recent files list with preview
- Quick actions (New, Open, Template)
- Tips and help links
- Version information

Sources: [Beat macOS.xcodeproj/project.pbxproj:198](), [Beat macOS.xcodeproj/project.pbxproj:123](), [Beat macOS.xcodeproj/project.pbxproj:327-330](), [Beat macOS.xcodeproj/project.pbxproj:115]()

### BeatLaunchScreen (SwiftUI)

An alternative launch screen implementation using SwiftUI:
- Modern appearance
- Animated transitions
- Template browser integration

Sources: [Beat macOS.xcodeproj/project.pbxproj:361-362](), [Beat macOS.xcodeproj/project.pbxproj:139]()

### RecentFiles

Manages the recent files list:
- Stores recent document URLs
- Provides file metadata
- Handles missing/moved files

Sources: [Beat macOS.xcodeproj/project.pbxproj:171]()

## Preferences and Settings

### BeatPreferencesPanel

The main preferences window (`BeatPreferencesPanel.xib`):

| Tab | Settings |
|-----|----------|
| General | Default font, autosave, auto-capitalization |
| Appearance | Theme selection, show/hide UI elements |
| Plugins | Plugin library access, plugin settings |
| Pagination | Default paper size, header/footer format |

Sources: [Beat macOS.xcodeproj/project.pbxproj:192](), [Beat macOS.xcodeproj/project.pbxproj:58]()

### Document Settings Window

Per-document settings (`BeatDocumentSettingWindow.xib`):
- Document-specific formatting rules
- Scene numbering options
- Revision tracking settings
- Macro definitions

Sources: [Beat macOS.xcodeproj/project.pbxproj:237](), [Beat macOS.xcodeproj/project.pbxproj:61]()

## Plugin UI Integration

Beat plugins can display UI in macOS-specific ways:

**Plugin UI Options**

```mermaid
graph LR
    Plugin["BeatPlugin Instance"]
    
    Panel["NSPanel<br/>Modal window"]
    Sheet["NSWindow<br/>Sheet attachment"]
    Popover["NSPopover<br/>Attached popover"]
    HTMLPanel["HTML Panel<br/>via WKWebView"]
    
    Plugin --> Panel
    Plugin --> Sheet
    Plugin --> Popover
    Plugin --> HTMLPanel
```

The `BeatPluginManager` and `BeatPluginAgent` (see [Plugin Lifecycle and Management](#5.1)) coordinate with macOS-specific presentation APIs:
- `NSPanel` for floating plugin windows
- `NSWindow` sheets attached to document window
- `NSPopover` for contextual plugin UI
- `WKWebView` in any of the above for HTML-based UIs

Sources: See [Plugin UI System](#5.3) for detailed plugin UI architecture

### BeatPluginLibrary

A window for browsing and installing plugins (`BeatPluginLibrary.xib`):
- Plugin list with descriptions
- Install/uninstall buttons
- Plugin updates
- Search and filtering

Sources: [Beat macOS.xcodeproj/project.pbxproj:233](), [Beat macOS.xcodeproj/project.pbxproj:51](), [Beat macOS.xcodeproj/project.pbxproj:129]()

## Specialized Views

### BeatNotepadView

A simple text view for freeform notes, stored separately from the screenplay content.

Sources: [Beat macOS.xcodeproj/project.pbxproj:135]()

### BeatMinimapView

A miniature overview of the document:
- Scaled-down text rendering via `BeatMinimapLayoutManager`
- Visible region indicator
- Click to scroll to position

Sources: [Beat macOS.xcodeproj/project.pbxproj:375-378](), [Beat macOS.xcodeproj/project.pbxproj:67](), [Beat macOS.xcodeproj/project.pbxproj:133]()

### BeatPieGraph

A pie chart view for statistics display:
- Character dialogue distribution
- Scene type breakdown
- Color-coded segments

Sources: [Beat macOS.xcodeproj/project.pbxproj:64]()

### BeatAboutScreen

The "About Beat" window (`BeatAboutScreen.xib`):
- App version and build info
- Credits
- License information
- Links to website and support

Sources: [Beat macOS.xcodeproj/project.pbxproj:409-410](), [Beat macOS.xcodeproj/project.pbxproj:105](), [Beat macOS.xcodeproj/project.pbxproj:212]()

## Menu Integration

The main menu is defined in `MainMenu.xib` and uses several custom menu item classes:

| Menu Item Class | Purpose |
|-----------------|---------|
| `BeatMenuItemWithStylesheet` | Style selection (Screenplay/Novel) |
| `BeatMenuItemWithURL` | Menu items that open URLs |
| `BeatColorMenuItem` | Menu items with color indicators |
| `BeatOnOffMenuItem` | Toggle items that sync with settings |
| `BeatFileExportMenuItem` | Export format menu items |
| `BeatLanguageMenuItem` | Language selection for spell checking |

These custom classes integrate with the menu system to:
- Display current state (checkmarks, colors)
- Update when document state changes
- Trigger appropriate actions on the document controller

Sources: [Beat/Base.lproj/MainMenu.xib](), [Beat macOS.xcodeproj/project.pbxproj:285-286](), [Beat macOS.xcodeproj/project.pbxproj:95](), [Beat macOS.xcodeproj/project.pbxproj:427-428](), [Beat macOS.xcodeproj/project.pbxproj:160]()

## Window Management

Window-specific behavior is handled in `Document+WindowManagement.m`:
- Window restoration (position, size)
- Split view state preservation
- Sidebar visibility
- Full-screen transitions
- Tab management

Sources: [Beat macOS.xcodeproj/project.pbxproj:120]()

### BeatDocumentWindow

A custom `NSWindow` subclass for document windows:
- Manages window chrome
- Handles title bar customization
- Toolbar integration

Sources: [Beat macOS.xcodeproj/project.pbxproj:101]()

## Accessibility and Validation

Several UI components implement custom validation and accessibility:

- `BeatValidationItem`: UI elements that validate user input
- Accessibility labels for screen readers
- Keyboard navigation support
- VoiceOver integration

Sources: [Beat macOS.xcodeproj/project.pbxproj:168]()

## UI Utilities

### Extensions and Helpers

- `NSView+Visibility.swift`: Show/hide with animation
- `NSView+JSAnimator.swift`: JavaScript-triggered animations for plugin UI
- `NSViewController+Identifier.swift`: View controller identification
- `NSImage+ProportionalScaling.m`: Image scaling utilities
- `NSString+VersionNumber.m`: Version comparison
- `NSFont+CFTraits.m`: Font trait manipulation

Sources: [Beat macOS.xcodeproj/project.pbxproj:90](), [Beat macOS.xcodeproj/project.pbxproj:367-369](), [Beat macOS.xcodeproj/project.pbxproj:149](), [Beat macOS.xcodeproj/project.pbxproj:172](), [Beat macOS.xcodeproj/project.pbxproj:140](), [Beat macOS.xcodeproj/project.pbxproj:148]()

### BeatEditorPopoverController

A SwiftUI-based popover controller for inline editor UI:
- Tag creation
- Element forcing
- Quick formatting options

Sources: [Beat macOS.xcodeproj/project.pbxproj:65]()

## Summary

The macOS UI architecture of Beat is built on a foundation of custom AppKit components that extend standard controls with screenplay-specific functionality. The main window uses a split view to separate the editor from the sidebar, with each area containing specialized views. Custom controls throughout the interface provide a polished, native macOS experience while supporting complex screenplay editing workflows. The extensive use of XIB files for layout combined with programmatic customization in Objective-C and Swift allows for both rapid UI iteration and deep integration with the document model.

---

# Page: Theme Editor and Appearance

# Theme Editor and Appearance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Beat macOS.xcodeproj/project.pbxproj](Beat macOS.xcodeproj/project.pbxproj)
- Beat/Base.lproj/MainMenu.xib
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
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h](Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h)
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m](Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m)
- README.md

</details>



This document describes the theme customization system and appearance management in Beat. It covers the Theme Editor UI, the color management architecture, how theme changes propagate to documents, and dark mode support.

For information about font selection and editor styling through stylesheets, see [Editor Styles](#3.3). For plugin-related UI customization, see [Plugin UI System](#5.3).

---

## Purpose and Scope

The theme system allows users to customize Beat's visual appearance by modifying colors for various UI elements and text types. The **Theme Editor** provides a graphical interface with color wells mapped to specific theme properties. Changes update immediately across all open documents using a debounced refresh mechanism. The system automatically handles light/dark mode variants through `DynamicColor` objects that store separate color values for each appearance mode.

---

## Architecture Overview

The theme system is organized around `ThemeManager` (singleton), `BeatTheme` (color storage), and `ThemeEditor` (UI controller):

```mermaid
graph TB
    subgraph "Theme Editor UI"
        ThemeEditor["ThemeEditor<br/>(Singleton NSWindowController)"]
        ColorWells["BeatThemeColorWell[]<br/>(Custom NSColorWell)"]
        UpdateTimer["NSTimer<br/>(0.5s debounce)"]
    end
    
    subgraph "Theme Management"
        ThemeManager["ThemeManager<br/>(Singleton)"]
        BeatTheme["BeatTheme<br/>(Color Properties)"]
        DynamicColor["DynamicColor<br/>(Light + Dark Variants)"]
    end
    
    subgraph "Document Integration"
        Document["Document"]
        DocThemes["Document+ThemesAndAppearance"]
        BaseController["BeatDocumentBaseController"]
        Formatting["BeatEditorFormatting"]
    end
    
    ColorWells -->|"changeColor:"| ThemeEditor
    ThemeEditor -->|"scheduleUpdate"| UpdateTimer
    UpdateTimer -->|"updateAllDocuments"| ThemeEditor
    
    ThemeEditor -->|"setValue:forKey:"| BeatTheme
    ThemeManager -->|"holds"| BeatTheme
    BeatTheme -->|"properties"| DynamicColor
    
    ThemeEditor -->|"iterate documents"| Document
    Document -->|"category"| DocThemes
    DocThemes -->|"inherits"| BaseController
    BaseController -->|"updateThemeAndReformat:"| Formatting
    
    ThemeManager -->|"loadThemeForAllDocuments"| Document
    
    style ThemeEditor fill:#fff3cd
    style ThemeManager fill:#d4edda
    style Document fill:#e1f5ff
```

**Sources:**
- [Beat/User Interface Views/Theme Editor/ThemeEditor.m:1-241]()
- [Beat/User Interface Views/Theme Editor/BeatThemeColorWell.swift:1-36]()
- [Beat/Document Controller/Document Extensions/Document+ThemesAndAppearance.m:1-130]()

---

## Theme Editor Components

### ThemeEditor Window Controller

`ThemeEditor` is a singleton `NSWindowController` that presents the color customization interface. It maintains connections to color wells for ~30 different theme properties.

| Property | Purpose |
|----------|---------|
| `backgroundLight/Dark` | Paper background in editor |
| `textLight/Dark` | Default text color |
| `headingLight/Dark` | Scene heading color |
| `marginLight/Dark` | Margin/gutter color |
| `selectionLight/Dark` | Text selection highlight |
| `caretLight/Dark` | Insertion point color |
| `dialogueLight/Dark` | Dialogue text color |
| `commentLight/Dark` | Note/comment color |
| `synopsisLight/Dark` | Synopsis text color |
| `sectionLight/Dark` | Section text color |
| `macroLight/Dark` | Macro text color |
| `genderWoman/Man/Other/Unspecified` | Gender analysis colors (common) |
| `outlineBackground/Highlight` | Outline view colors |
| `outlineItem/Section/Synopsis` | Outline element colors |
| `outlineSceneNumber` | Scene number color in outline |

**Key Methods:**

- **`+ sharedEditor`** — Returns singleton instance
- **`- loadTheme:`** — Loads color values from `BeatTheme` into color wells
- **`- changeColor:`** — Called when user modifies a color well, schedules update
- **`- scheduleUpdate`** — Invalidates existing timer and creates new 0.5s timer
- **`- updateAllDocuments`** — Iterates all open documents, calls `updateThemeAndReformat:`
- **`- resetToDefault:`** — Resets theme to built-in defaults via `ThemeManager`
- **`- apply:`** — Saves theme to disk and closes window
- **`- cancel:`** — Reverts to saved theme if changes were made

**Sources:**
- [Beat/User Interface Views/Theme Editor/ThemeEditor.m:76-241]()

---

### BeatThemeColorWell

Custom `NSColorWell` subclass with IBInspectable properties that map color wells to theme keys:

```mermaid
classDiagram
    class BeatThemeColorWell {
        +String themeKey
        +Bool darkColor
        +Bool commonColor
        +String? lineType
        +awakeFromNib()
        +resetColor()
    }
    
    class NSColorWell {
        +NSColor color
    }
    
    BeatThemeColorWell --|> NSColorWell
    
    note for BeatThemeColorWell "themeKey maps to DynamicColor property<br/>darkColor=YES sets dark variant<br/>commonColor=YES sets both variants<br/>lineType triggers reformat for type"
```

**Property Mapping:**

- **`themeKey`** — KVC key path to `DynamicColor` property in `BeatTheme` (e.g., "backgroundColor", "textColor")
- **`darkColor`** — If `YES`, modifies `darkColor` property; if `NO`, modifies `lightColor`
- **`commonColor`** — If `YES`, sets both light and dark variants to same color (used for gender colors)
- **`lineType`** — Optional string identifying which `LineType` needs reformatting (e.g., "text", "heading", "note")

When user changes color, `ThemeEditor` receives `changeColor:` action, extracts the color and properties, updates the corresponding `DynamicColor` via KVC, and adds `lineType` to the update queue if specified.

**Sources:**
- [Beat/User Interface Views/Theme Editor/BeatThemeColorWell.swift:13-35]()
- [Beat/User Interface Views/Theme Editor/ThemeEditor.m:186-215]()

---

## Theme Update Flow

The following diagram shows how a color change propagates from user input to visual update:

```mermaid
sequenceDiagram
    participant User
    participant ColorWell as BeatThemeColorWell
    participant Editor as ThemeEditor
    participant Timer as NSTimer
    participant Theme as BeatTheme
    participant Manager as ThemeManager
    participant Document
    participant Formatting as BeatEditorFormatting
    participant TextView as BXTextView
    
    User->>ColorWell: change color
    ColorWell->>Editor: changeColor: action
    Editor->>ColorWell: read themeKey, darkColor, lineType
    Editor->>Theme: setValue:forKey: (KVC)
    Note over Theme: Updates DynamicColor property
    
    alt lineType specified
        Editor->>Editor: add to typesRequiringUpdate[]
    end
    
    Editor->>Editor: scheduleUpdate
    Editor->>Timer: invalidate existing timer
    Editor->>Timer: create new 0.5s timer
    
    Note over Timer: Wait 0.5 seconds
    
    Timer->>Editor: updateAllDocuments
    
    loop for each Document
        Editor->>Document: updateThemeAndReformat:typesRequiringUpdate
        Document->>Document: updateTheme
        Document->>TextView: set insertionPointColor, selectedTextAttributes
        Document->>Document: updateUIColors (redraw)
        
        loop for each Line in parser.lines
            alt line type in typesRequiringUpdate
                Document->>Formatting: setTextColorFor:line
            end
        end
    end
    
    Editor->>Editor: clear typesRequiringUpdate[]
```

**Sources:**
- [Beat/User Interface Views/Theme Editor/ThemeEditor.m:186-232]()
- [Beat/Document Controller/Document Extensions/Document+ThemesAndAppearance.m:98-126]()
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:472-500]()

---

## Document Appearance Integration

### Document+ThemesAndAppearance Category

This category on `Document` handles theme application and dark mode transitions:

**`- updateUIColors`**  
Forces all UI elements to redraw without loading new colors from theme. Sets window appearance mode (light/dark), triggers layout on all subviews, and updates background layers. Does NOT actually load theme colors—just refreshes display.

**`- updateTheme`**  
Loads colors from `ThemeManager.shared()` and applies to views:
- Sets `textView.marginColor` and `textScrollView.marginColor`
- Sets `textView.insertionPointColor` (using appropriate light/dark variant)
- Sets `textView.selectedTextAttributes` (background and foreground)
- Calls `updateUIColors` to redraw

**`- loadSelectedTheme:forAll:`**  
Updates theme for current document or all open documents. Iterates `NSApplication.sharedApplication.orderedDocuments` and calls `updateTheme` on each.

**`- didChangeAppearance`**  
Notification handler for `AppleInterfaceThemeChangedNotification` (system appearance change). Dispatches `updateUIColors` after 0.5s delay to allow system to settle.

**Sources:**
- [Beat/Document Controller/Document Extensions/Document+ThemesAndAppearance.m:23-128]()

---

### BeatDocumentBaseController Theme Methods

The base controller provides cross-platform theme update logic:

**`- updateThemeAndReformat:`**  
Accepts array of line type names requiring reformat. Calls `updateTheme` (OS-specific), then iterates through `parser.lines`:
- Checks if line type matches type in array
- Checks if line contains omitted/note/macro ranges (if those types in array)
- Calls `formatting.setTextColorFor:line` for matching lines

This selective reformatting avoids full document reformat when only specific types change color (e.g., only dialogue or only headings).

**Sources:**
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:472-500]()

---

## Dark Mode Support

### Automatic Mode Switching

`DynamicColor` objects store separate `lightColor` and `darkColor` `NSColor` properties. When system appearance changes:

1. System posts `AppleInterfaceThemeChangedNotification` (distributed notification)
2. `Document` receives notification, calls `didChangeAppearance` after 0.5s
3. `updateUIColors` sets `window.appearance` to appropriate `NSAppearance`
4. All `DynamicColor` consumers automatically use correct variant

```mermaid
graph LR
    System["System Appearance<br/>Change"]
    Notification["AppleInterfaceThemeChangedNotification"]
    Document["Document"]
    Window["NSWindow"]
    Theme["ThemeManager"]
    DynamicColor["DynamicColor"]
    
    System -->|"posts"| Notification
    Notification -->|"observed by"| Document
    Document -->|"setAppearance:"| Window
    Window -->|"NSAppearanceNameDarkAqua/<br/>NSAppearanceNameAqua"| Window
    
    Document -->|"reads from"| Theme
    Theme -->|"provides"| DynamicColor
    DynamicColor -->|"returns lightColor<br/>or darkColor"| Document
    
    style System fill:#fff3cd
    style DynamicColor fill:#d4edda
```

**Window Appearance Mode:**

The document window's `appearance` property is explicitly set to force all subviews into the appropriate mode:

```
self.documentWindow.appearance = [NSAppearance appearanceNamed:(self.isDark) ? NSAppearanceNameDarkAqua : NSAppearanceNameAqua];
```

This ensures consistent appearance even if user has "Auto" mode disabled for specific apps.

**Sources:**
- [Beat/Document Controller/Document Extensions/Document+ThemesAndAppearance.m:31-96]()
- [Beat/Document Controller/Document.m:544-546]()

---

## Theme Persistence

### Saving and Loading

**Save Flow:**

When user clicks "Save" in Theme Editor:
1. `ThemeEditor.apply:` called
2. Calls `ThemeManager.sharedManager.saveTheme`
3. Theme serialized to JSON (implementation in BeatThemes framework)
4. Written to `~/Library/Application Support/Beat/theme.json`

**Load Flow:**

At application launch:
1. `ThemeManager` singleton initialized
2. Attempts to load `theme.json` from Application Support
3. Falls back to built-in default theme if file not found or invalid
4. Documents load theme on initialization via `loadSelectedTheme:NO`

**Reset to Defaults:**

User can click "Reset to Default" button:
1. Calls `ThemeEditor.resetToDefault:`
2. Calls `ThemeManager.resetToDefault`
3. Deletes saved theme file
4. Loads built-in defaults
5. Updates all documents via `loadThemeForAllDocuments`
6. Posts `@"Reset theme"` notification to color wells

**Sources:**
- [Beat/User Interface Views/Theme Editor/ThemeEditor.m:102-126]()
- [Beat/User Interface Views/Theme Editor/ThemeEditor.m:235-238]()

---

## Performance Optimizations

### Debounced Updates

Color changes trigger a 0.5-second timer before updating documents. This batches rapid changes (e.g., dragging through color picker) into single update:

```
- (void)scheduleUpdate {
    [self.updateTimer invalidate];
    self.updateTimer = [NSTimer scheduledTimerWithTimeInterval:0.5 repeats:false block:^(NSTimer * _Nonnull timer) {
        [self updateAllDocuments];
    }];
}
```

**Sources:**
- [Beat/User Interface Views/Theme Editor/ThemeEditor.m:217-222]()

### Selective Reformatting

Only line types whose colors changed are reformatted. `ThemeEditor` maintains `typesRequiringUpdate` array populated from `BeatThemeColorWell.lineType` properties. When updating documents, only lines matching those types have formatting reapplied:

**Type Mapping:**

| Theme Property | Line Type | Effect |
|----------------|-----------|--------|
| `textColor` | "text" | Reformats all body text (action, dialogue, etc.) |
| `headingColor` | "heading" | Reformats scene headings |
| `commentColor` | "note" | Reformats notes/comments |
| `macroColor` | "macro" | Reformats macro lines |
| (any) | "omit" | Refreshes omitted range colors |

This avoids iterating through entire document and recalculating attributes for unchanged types.

**Sources:**
- [Beat/User Interface Views/Theme Editor/ThemeEditor.m:224-232]()
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:472-500]()

---

## Theme Editor UI Structure

The Theme Editor window is defined in `ThemeEditor.xib` with tabbed layout:

**Tab 1: Editor**  
Color wells for text view elements (background, text, headings, dialogue, comments, carets, margins, selection, invisible text, synopsis, sections, macros, page numbers)

**Tab 2: Outline**  
Color wells for outline view elements (background, highlight, items, omitted items, sections, notes, scene numbers, synopses)

**Tab 3: Gender**  
Color wells for character gender analysis (woman, man, other, unspecified) — these use `commonColor` mode to set same color for light/dark

**Bottom Buttons:**
- "Reset to Default" — Left-aligned, no keyboard shortcut
- "Cancel" — Escape key, reverts unsaved changes
- "Save" — Return key, commits changes to disk

Each color well row shows:
- Label (e.g., "Paper", "Text", "Heading")
- Light mode color well
- Dark mode color well

Light/dark labels displayed above first row.

**Sources:**
- [Beat/User Interface Views/Theme Editor/Base.lproj/ThemeEditor.xib:1-1050]()

---

## Integration with Other Systems

### Relationship to Formatting System

The theme provides colors, but `BeatEditorFormatting` applies them to text storage. When theme changes:

1. `Document.updateTheme` loads new colors into view properties
2. `Document.updateThemeAndReformat:` calls `formatting.setTextColorFor:` on affected lines
3. `BeatEditorFormatting` retrieves colors from `ThemeManager` and applies as `NSForegroundColorAttributeName`

The formatting system also handles revision colors, markup hiding, and paragraph styles—these are orthogonal to theme colors.

**Sources:**
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:472-500]()

### Relationship to Stylesheets

Stylesheets (see [Editor Styles](#3.3)) define fonts, indentation, and spacing. Themes define colors. These are independent systems—changing theme does NOT change stylesheet, and vice versa. However, both can be customized per-document:

- Theme is global (all documents share same theme file)
- Stylesheet can be per-document (stored in document settings)

**Sources:**
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:172-229]()

### Relationship to Plugin System

Plugins can access theme colors through `ThemeManager` if needed, but typically rely on system colors or define their own. The theme system does NOT provide API for plugins to register custom color properties.

HTML-based plugin UIs use CSS and are not affected by native theme changes unless plugin explicitly queries `ThemeManager` and updates its UI.

**Sources:**
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:134]()

---

# Page: Printing and Export

# Printing and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Beat macOS.xcodeproj/project.pbxproj](Beat macOS.xcodeproj/project.pbxproj)
- Beat/Base.lproj/MainMenu.xib
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPageBreak.h
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPageBreak.m
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.h
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlock.m
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlockGroup.h
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationBlockGroup.m
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.h
- Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.m
- README.md

</details>



This document covers the macOS application's printing and file export systems. The printing system generates PDF output for physical printing or PDF creation, while the export system converts screenplays to various file formats (FDX, RTF, DOC). Both systems rely on the `BeatPagination2` framework to transform screenplay content into paginated layouts.

For information about the pagination engine itself, see [Pagination Engine](#4.1). For iOS export functionality, see [iOS Settings and Export](#7.4).

---

## System Overview

The printing and export functionality is divided into two main subsystems:

1. **Print System**: Generates PDF output via `BeatPrintDialog` and `BeatPrintView`, using macOS native printing infrastructure (`NSPrintOperation`, `NSGraphicsContext`)
2. **File Export System**: Converts screenplay to FDX, RTF, or DOC formats via the `BeatFileExport` framework

Both systems share the pagination pipeline provided by `BeatPagination2`, which transforms `Line` objects into `BeatPaginationPage` objects containing rendered content blocks.

```mermaid
graph TB
    subgraph "User Actions"
        PrintMenu["Print Menu Item<br/>(cmd+P)"]
        PDFMenu["Create PDF Menu<br/>(cmd+shift+P)"]
        ExportMenu["Export Menu<br/>(FDX/RTF/DOC)"]
        EpisodeMenu["Print Episodes"]
    end
    
    subgraph "Print System"
        PrintDialog["BeatPrintDialog<br/>.m + .xib"]
        PrintView["BeatPrintView<br/>.swift"]
        EpisodePrinter["BeatEpisodePrinter<br/>.m + .xib"]
        
        PrintOp["NSPrintOperation"]
        GraphicsCtx["NSGraphicsContext<br/>UIGraphicsPDFRenderer"]
    end
    
    subgraph "Export System"
        FileExport["BeatFileExport.framework"]
        FDXExporter["FDX XML Generation"]
        RTFExporter["RTF/DOC Conversion"]
        OutlineExporter["Outline Export"]
    end
    
    subgraph "Shared Pagination"
        PaginationMgr["BeatPaginationManager"]
        Pagination["BeatPagination"]
        Pages["BeatPaginationPage[]"]
        ExportSettings["BeatExportSettings"]
    end
    
    subgraph "Content Source"
        Parser["ContinuousFountainParser"]
        Lines["Line[]"]
        Screenplay["BeatScreenplay"]
    end
    
    PrintMenu --> PrintDialog
    PDFMenu --> PrintDialog
    EpisodeMenu --> EpisodePrinter
    ExportMenu --> FileExport
    
    PrintDialog --> PrintView
    PrintView --> PrintOp
    PrintOp --> GraphicsCtx
    
    EpisodePrinter --> PrintView
    
    PrintDialog --> PaginationMgr
    EpisodePrinter --> PaginationMgr
    FileExport --> PaginationMgr
    
    PaginationMgr --> Pagination
    Pagination --> Pages
    ExportSettings --> Pagination
    
    Parser --> Lines
    Lines --> Screenplay
    Screenplay --> Pagination
    
    Pages --> PrintView
    Pages --> FileExport
```

**Sources:** [Beat macOS.xcodeproj/project.pbxproj:13-14](), [Beat/Base.lproj/MainMenu.xib:153-276](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:1-385]()

---

## Print System Architecture

The macOS print system consists of three primary components:

| Component | Type | Purpose |
|-----------|------|---------|
| `BeatPrintDialog` | NSWindowController | Displays print options, manages print operation, configures `BeatExportSettings` |
| `BeatPrintView` | NSView (Swift) | Renders paginated content to graphics context, handles page drawing |
| `BeatEpisodePrinter` | NSWindowController | Batch printing of multiple screenplay episodes with shared settings |

### Print Dialog Configuration

`BeatPrintDialog` provides a custom print interface that extends the standard macOS print panel with Beat-specific options:

- **Page range selection**: All pages, current page, or custom range
- **Revision visibility**: Toggle specific revision generations on/off
- **Scene numbering**: Control scene number display
- **Header configuration**: Show/hide page numbers, screenplay title
- **Print notes**: Include/exclude notes and synopses
- **Title page**: Include title page or skip directly to screenplay content

The dialog creates a `BeatExportSettings` object that configures both pagination and rendering behavior.

```mermaid
graph LR
    subgraph "BeatPrintDialog"
        DialogWindow["NSWindow<br/>BeatPrintDialog.xib"]
        Settings["Configure<br/>BeatExportSettings"]
        PageSetup["NSPageLayout"]
    end
    
    subgraph "Settings Configuration"
        PaperSize["paperSize<br/>(A4/Letter)"]
        PrintNotes["printNotes<br/>(bool)"]
        PrintSynopsis["printSynopsis<br/>(bool)"]
        RevisionMode["revisionMode"]
        SceneNumbers["printSceneNumbers<br/>(bool)"]
        PageNumbers["Header settings"]
    end
    
    subgraph "Pagination Creation"
        CreatePagination["BeatPaginationManager<br/>newPagination()"]
        PaginationOp["BeatPagination<br/>operation"]
        WaitForPages["Wait for<br/>paginationFinished()"]
    end
    
    subgraph "Print Execution"
        CreatePrintView["Instantiate<br/>BeatPrintView"]
        ConfigureOp["NSPrintOperation<br/>printOperation(withView:)"]
        RunModal["runModal()"]
    end
    
    DialogWindow --> Settings
    Settings --> PaperSize
    Settings --> PrintNotes
    Settings --> PrintSynopsis
    Settings --> RevisionMode
    Settings --> SceneNumbers
    Settings --> PageNumbers
    
    Settings --> CreatePagination
    CreatePagination --> PaginationOp
    PaginationOp --> WaitForPages
    
    WaitForPages --> CreatePrintView
    CreatePrintView --> ConfigureOp
    ConfigureOp --> RunModal
```

**Sources:** [Beat macOS.xcodeproj/project.pbxproj:13](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:192-197]()

---

## Print View and Rendering

`BeatPrintView` is a Swift-based `NSView` subclass responsible for rendering paginated screenplay content to the print graphics context. It implements the view-based printing protocol required by `NSPrintOperation`.

### Rendering Pipeline

The rendering process follows this sequence:

1. **View Setup**: Print view configured with `BeatPaginationPage` array and page dimensions
2. **Pagination Geometry**: View calculates page rectangles based on pagination results
3. **Page Drawing**: For each page, `draw(_:)` is called with the appropriate rect
4. **Content Rendering**: Each page's `attributedString` property provides pre-rendered content
5. **Graphics Output**: Content drawn to `NSGraphicsContext` (print or PDF)

```mermaid
graph TB
    subgraph "BeatPrintView Setup"
        InitView["init(pagination:settings:)"]
        StorePages["Store pages:<br/>BeatPaginationPage[]"]
        CalcGeometry["Calculate page rects"]
    end
    
    subgraph "NSView Drawing Protocol"
        KnowsPageRange["knowsPageRange()"]
        RectForPage["rectForPage()"]
        DrawRect["draw(rect:)"]
    end
    
    subgraph "Page Rendering"
        GetPage["Get page for rect"]
        GetAttrString["page.attributedString"]
        DrawString["NSAttributedString<br/>draw(in:rect)"]
    end
    
    subgraph "Content Source"
        PageBlocks["BeatPaginationBlock[]"]
        Renderer["BeatRenderer<br/>renderBlock()"]
        AttrString["NSAttributedString<br/>with fonts/styles"]
    end
    
    InitView --> StorePages
    StorePages --> CalcGeometry
    
    CalcGeometry --> KnowsPageRange
    KnowsPageRange --> RectForPage
    RectForPage --> DrawRect
    
    DrawRect --> GetPage
    GetPage --> GetAttrString
    GetAttrString --> DrawString
    
    PageBlocks --> Renderer
    Renderer --> AttrString
    AttrString --> GetAttrString
```

**Sources:** [Beat macOS.xcodeproj/project.pbxproj:85](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.m:69-106]()

### Attributed String Rendering

Each `BeatPaginationPage` provides its content as an `NSAttributedString` through the `attributedString` property. This string is constructed by:

1. **Header Block**: Page number formatted according to settings (via `BeatRenderer.pageNumberBlockForPage()`)
2. **Content Blocks**: Each `BeatPaginationBlock` rendered via `BeatRenderer.renderBlock()`
3. **Concatenation**: Header and content blocks appended into single attributed string

The rendering is cached in `_renderedString` to avoid redundant computation during multi-pass print operations.

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationPage.m:69-106]()

---

## PDF Creation

Beat supports two distinct PDF creation paths:

### 1. Print-to-PDF (via Print Dialog)

Invoked by `Create PDF...` menu item (`cmd+shift+P`), this path:
- Opens `BeatPrintDialog` with PDF-specific UI adjustments
- User configures export settings
- Creates `NSPrintOperation` with PDF destination instead of printer
- Saves PDF to user-selected file location

The process is identical to printing except the output destination is a file rather than a physical printer.

### 2. Direct PDF Export (iOS-style)

On macOS, the same `BeatPrintDialog` handles both print and PDF creation. The dialog mode determines whether to show printer selection or file save panel.

**Sources:** [Beat/Base.lproj/MainMenu.xib:158-162]()

---

## Episode Printing

`BeatEpisodePrinter` provides batch printing functionality for television or web series projects where multiple episode files need to be printed with consistent settings.

### Episode Printer Workflow

```mermaid
graph TB
    subgraph "User Interaction"
        Menu["Print Episodes<br/>menu item"]
        Dialog["BeatEpisodePrinter<br/>dialog"]
        SelectFiles["Select episode<br/>.fountain files"]
        ConfigSettings["Configure shared<br/>print settings"]
    end
    
    subgraph "Batch Processing"
        FileList["Episode file URLs[]"]
        Loop["For each file:"]
        LoadDoc["Load screenplay"]
        CreatePagination["Generate pagination"]
        AppendPages["Collect pages"]
    end
    
    subgraph "Combined Output"
        MergedPages["All pages combined"]
        PrintView["BeatPrintView<br/>with all pages"]
        PrintOp["Single NSPrintOperation"]
        Output["PDF or Printer"]
    end
    
    Menu --> Dialog
    Dialog --> SelectFiles
    SelectFiles --> ConfigSettings
    
    ConfigSettings --> FileList
    FileList --> Loop
    Loop --> LoadDoc
    LoadDoc --> CreatePagination
    CreatePagination --> AppendPages
    
    AppendPages --> MergedPages
    MergedPages --> PrintView
    PrintView --> PrintOp
    PrintOp --> Output
```

**Sources:** [Beat macOS.xcodeproj/project.pbxproj:121](), [Beat/Base.lproj/MainMenu.xib:164-169]()

### Episode Print Features

- **Batch file selection**: Multiple `.fountain` files selected via open panel
- **Unified settings**: Single `BeatExportSettings` applied to all episodes
- **Continuous pagination**: Episodes printed as single document with sequential page numbers
- **Episode separators**: Optional page breaks between episodes

The episode printer constructs a single `BeatPrintView` containing all paginated episode content, then creates one `NSPrintOperation` to output everything in a single job.

**Sources:** [Beat macOS.xcodeproj/project.pbxproj:121,200]()

---

## File Export System

The file export system converts Beat screenplays to industry-standard formats via the `BeatFileExport` framework. Export is initiated through the `Export` submenu in the File menu.

### Export Format Support

| Format | Extension | Implementation | Fidelity |
|--------|-----------|----------------|----------|
| Final Draft | `.fdx` | XML generation | High (scene numbers, revisions, tags) |
| Rich Text Format | `.rtf` | Attributed string conversion | Medium (formatting, basic structure) |
| Microsoft Word | `.doc` | RTF with Word-specific extensions | Medium (similar to RTF) |
| Outline | `.txt` | Plain text scene list | Structure only |

### Export Architecture

```mermaid
graph TB
    subgraph "Menu Actions"
        ExportFDX["Export FDX<br/>BeatFileExportMenuItem"]
        ExportRTF["Export RTF<br/>BeatFileExportMenuItem"]
        ExportDOC["Export DOC<br/>BeatFileExportMenuItem"]
        ExportOutline["Export Outline"]
    end
    
    subgraph "Export Coordination"
        Document["Document.m"]
        ExportFile["exportFile:<br/>selector"]
        SavePanel["NSSavePanel"]
    end
    
    subgraph "BeatFileExport Framework"
        Framework["BeatFileExport.framework"]
        FDXGenerator["BeatFDXExport"]
        RTFConverter["BeatRTFExport"]
        OutlineGen["BeatOutlineExport"]
    end
    
    subgraph "Pagination Required"
        ExportSettings["BeatExportSettings<br/>for format"]
        Pagination["BeatPagination<br/>full document"]
        Pages["BeatPaginationPage[]"]
    end
    
    subgraph "Content Transformation"
        Lines["Line[] from parser"]
        Screenplay["BeatScreenplay"]
        FDXData["FDX XML structure"]
        RTFData["RTF token stream"]
    end
    
    ExportFDX --> ExportFile
    ExportRTF --> ExportFile
    ExportDOC --> ExportFile
    ExportOutline --> ExportFile
    
    ExportFile --> SavePanel
    SavePanel --> Framework
    
    Framework --> FDXGenerator
    Framework --> RTFConverter
    Framework --> OutlineGen
    
    Document --> ExportSettings
    ExportSettings --> Pagination
    Pagination --> Pages
    
    Lines --> Screenplay
    Screenplay --> Pagination
    
    Screenplay --> FDXGenerator
    Screenplay --> RTFConverter
    Pages --> RTFConverter
```

**Sources:** [Beat/Base.lproj/MainMenu.xib:214-259](), [Beat macOS.xcodeproj/project.pbxproj:173]()

### Export Menu Integration

Export menu items are configured in `MainMenu.xib` as `BeatFileExportMenuItem` instances with a `format` runtime attribute specifying the target format. When clicked, they invoke the `exportFile:` action on the first responder (typically `Document`), which:

1. Determines export format from sender's `format` property
2. Creates appropriate `BeatExportSettings` for the format
3. Generates pagination if needed (FDX, RTF, DOC require pagination)
4. Presents `NSSavePanel` for file destination
5. Invokes `BeatFileExport` framework to generate output
6. Writes data to selected file location

**Sources:** [Beat/Base.lproj/MainMenu.xib:218-253]()

### FDX Export

Final Draft (FDX) export generates XML conforming to the Final Draft document schema. The exporter:

- Preserves scene numbers, colors, and omit status
- Maintains revision generations with color coding
- Exports character arc tags and storylines
- Includes title page key-value pairs
- Converts note ranges to FDX `<Notes>` elements
- Maps Fountain formatting to FDX text styles

FDX export does not require pagination—it operates directly on `Line` objects, converting each to appropriate FDX elements.

### RTF/DOC Export

RTF and DOC export generate formatted documents suitable for import into word processors. The process:

1. **Pagination**: Full document pagination with print settings
2. **Page Traversal**: Iterate through `BeatPaginationPage` objects
3. **Block Rendering**: Convert each `BeatPaginationBlock` to RTF tokens
4. **Formatting**: Apply font changes, paragraph styles, tabs
5. **Assembly**: Concatenate tokens into valid RTF document structure

DOC format is essentially RTF with Microsoft Word-specific extensions and a different file header.

---

## Pagination Integration

Both print and export systems rely heavily on the `BeatPagination2` framework. Understanding the pagination lifecycle is critical for both subsystems.

### Pagination Lifecycle for Print/Export

```mermaid
sequenceDiagram
    participant Dialog as BeatPrintDialog
    participant Mgr as BeatPaginationManager
    participant Op as BeatPagination
    participant Parser as Parser
    participant View as BeatPrintView
    
    Dialog->>Mgr: Create manager with settings
    Dialog->>Mgr: newPagination(screenplay)
    Mgr->>Op: Create BeatPagination
    
    Op->>Parser: Get lines from screenplay
    Op->>Op: paginate() [background]
    
    Note over Op: Group lines into blocks<br/>Calculate block heights<br/>Split blocks across pages<br/>Create BeatPaginationPage[]
    
    Op->>Mgr: paginationFinished(self)
    Mgr->>Dialog: Callback (delegate method)
    
    Dialog->>View: Create with pages
    View->>Op: Access pages array
    View->>View: draw(rect:) for each page
    
    loop Each Page
        View->>Op: pages[i].attributedString
        Op->>View: Return rendered content
        View->>View: Draw to graphics context
    end
```

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:192-197](), [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:299-349]()

### Export Settings Configuration

`BeatExportSettings` controls both pagination behavior and rendering output:

| Property | Effect on Print/Export |
|----------|------------------------|
| `paperSize` | Page dimensions (A4 vs Letter) |
| `printSceneNumbers` | Scene number visibility |
| `printNotes` | Include/exclude notes |
| `printSynopsis` | Include/exclude synopses |
| `revisionMode` | Which revision generations visible |
| `printTitlePage` | Include title page in output |
| `printHeader` | Page number header format |
| `additionalTypes` | Extra line types to include (normally invisible) |

For printing, these settings are configured via `BeatPrintDialog` UI. For export, they're constructed programmatically based on export format requirements.

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPagination.m:105-142]()

### Page Break Handling

`BeatPageBreak` objects mark where pagination split content across pages. For print rendering, these breaks determine:

- Where `BeatPrintView` draws page boundaries
- How `NSPrintOperation` knows page geometry
- Where page headers are inserted

The page break contains:
- `element`: The `Line` object where break occurred
- `index`: Character position within the line where break happened
- `reason`: Debug string explaining why break occurred
- `y`: Vertical position on page (for WYSIWYG mode)

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPageBreak.m:19-63]()

---

## Print and Export Menu Actions

The macOS application menu defines print and export actions in `MainMenu.xib`:

### Print Menu Items

| Menu Item | Shortcut | Action | Target |
|-----------|----------|--------|--------|
| Print... | `⌘P` | `openPrintPanel:` | First Responder |
| Create PDF... | `⌘⇧P` | `openPDFPanel:` | First Responder |
| Print Episodes... | — | `printEpisodes:` | BeatAppDelegate |

### Export Menu Items

All export items are `BeatFileExportMenuItem` instances with `format` property:

| Menu Item | Format Property | Action |
|-----------|----------------|--------|
| Export Final Draft (FDX) File... | "FDX" | `exportFile:` |
| Export Outline... | "Outline" | `exportFile:` |
| Export Rich Text Format (RTF) File... | "RTF" | `exportFile:` |
| Export Microsoft Word (DOC) File... | "Microsoft Word" | `exportFile:` |

The `exportFile:` action in `Document` class examines the sender's `format` property to determine which export path to invoke.

**Sources:** [Beat/Base.lproj/MainMenu.xib:153-276]()

---

## Summary

The printing and export systems in Beat share a common pagination foundation while diverging in their output mechanisms:

- **Printing** uses native macOS `NSPrintOperation` with custom `BeatPrintView` rendering to graphics contexts
- **PDF creation** leverages the same print path but outputs to file instead of printer
- **File export** uses the `BeatFileExport` framework to generate format-specific outputs (FDX, RTF, DOC)
- **Pagination** is provided by `BeatPagination2` framework, which transforms screenplay lines into printable/exportable pages

All paths flow through `BeatPaginationManager`, which coordinates pagination operations and provides finished `BeatPaginationPage` arrays to consuming systems.

**Sources:** [Frameworks/BeatPagination2/BeatPagination2/Pagination/BeatPaginationManager.swift:76-261]()

---

# Page: iOS Application

# iOS Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Beat iOS.xcodeproj/project.pbxproj](Beat iOS.xcodeproj/project.pbxproj)
- [Beat iOS/Exporting and rendering/BeatPDFPrinter.swift](Beat iOS/Exporting and rendering/BeatPDFPrinter.swift)
- [Beat iOS/Exporting and rendering/BeatShareSheetController.swift](Beat iOS/Exporting and rendering/BeatShareSheetController.swift)
- [Beat iOS/Extensions/SimulatedTyping.swift](Beat iOS/Extensions/SimulatedTyping.swift)
- [Beat iOS/Extensions/ViewControllerExtensions.swift](Beat iOS/Extensions/ViewControllerExtensions.swift)
- [Beat iOS/Info.plist](Beat iOS/Info.plist)
- [Beat iOS/Patch Notes/0.3.3.html](Beat iOS/Patch Notes/0.3.3.html)
- [Beat iOS/Patch Notes/0.4.0.html](Beat iOS/Patch Notes/0.4.0.html)
- [Beat iOS/User Interface Views/BeatExportViewController.swift](Beat iOS/User Interface Views/BeatExportViewController.swift)
- [Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift](Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift)
- [Beat iOS/User Interface Views/Document Browser View/Template View/TemplateCollectionViewController.swift](Beat iOS/User Interface Views/Document Browser View/Template View/TemplateCollectionViewController.swift)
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
- [Beat iOS/User Interface Views/Settings/BeatSettingsControllers.swift](Beat iOS/User Interface Views/Settings/BeatSettingsControllers.swift)
- [Beat iOS/User Interface Views/Storyboards/Base.lproj/Document.storyboard](Beat iOS/User Interface Views/Storyboards/Base.lproj/Document.storyboard)
- [Beat iOS/User Interface Views/Storyboards/Base.lproj/LaunchScreen.storyboard](Beat iOS/User Interface Views/Storyboards/Base.lproj/LaunchScreen.storyboard)
- [Beat iOS/User Interface Views/Storyboards/Base.lproj/Main.storyboard](Beat iOS/User Interface Views/Storyboards/Base.lproj/Main.storyboard)
- [Beat iOS/User Interface Views/Storyboards/Base.lproj/SettingViews.storyboard](Beat iOS/User Interface Views/Storyboards/Base.lproj/SettingViews.storyboard)
- [Beat iOS/User Interface Views/Storyboards/ThemeEditor.storyboard](Beat iOS/User Interface Views/Storyboards/ThemeEditor.storyboard)

</details>



The iOS application is the iPad and iPhone implementation of Beat, built using UIKit and leveraging the shared Beat frameworks. This page provides an architectural overview of the iOS app's structure, main components, and platform-specific adaptations. 

For detailed information on specific subsystems, see: [Document Browser and Navigation](#7.1), [BeatDocumentViewController and Editor](#7.2), [Input Assistant and iOS-Specific UI](#7.3), and [iOS Settings and Export](#7.4). For cross-platform code sharing strategies, see [Cross-Platform Compatibility](#8).

---

## Application Structure

### iOS App Architecture

```mermaid
graph TB
    subgraph "Application Entry"
        AppDelegate["BeatiOSAppDelegate<br/>(AppDelegate.swift)"]
        DocumentBrowser["DocumentBrowserViewController<br/>UIDocumentBrowserViewController"]
    end
    
    subgraph "Document Management"
        iOSDocument["iOSDocument<br/>UIDocument"]
        DocumentVC["BeatDocumentViewController<br/>BeatDocumentBaseController"]
    end
    
    subgraph "Editor UI"
        SplitView["BeatEditorSplitViewController<br/>UISplitViewController"]
        EditorView["BeatEditorViewController<br/>pageView + scrollView"]
        TextViewUI["BeatUITextView<br/>UITextView"]
        Sidebar["BeatSidebarViewController"]
        OutlineView["BeatiOSOutlineView<br/>UITableView"]
    end
    
    subgraph "Accessory UI"
        InputAssistant["InputAssistantView<br/>UIToolbar"]
        Settings["BeatSettingsViewController<br/>UITableViewController"]
        ExportView["BeatExportSettingController<br/>UITableViewController"]
        PreviewView["BeatPageViewController"]
    end
    
    subgraph "Shared Frameworks"
        BeatCore["BeatCore.framework"]
        BeatParsing["BeatParsing.framework"]
        BeatPagination["BeatPagination2.framework"]
        BeatPlugins["BeatPlugins.framework"]
    end
    
    AppDelegate --> DocumentBrowser
    DocumentBrowser --> iOSDocument
    iOSDocument --> DocumentVC
    
    DocumentVC --> SplitView
    SplitView --> EditorView
    SplitView --> Sidebar
    
    EditorView --> TextViewUI
    Sidebar --> OutlineView
    
    TextViewUI --> InputAssistant
    DocumentVC --> Settings
    DocumentVC --> ExportView
    DocumentVC --> PreviewView
    
    DocumentVC --> BeatCore
    DocumentVC --> BeatParsing
    ExportView --> BeatPagination
    DocumentVC --> BeatPlugins
    
    style DocumentVC fill:#d4edda
    style TextViewUI fill:#fff3cd
    style DocumentBrowser fill:#e1f5ff
```

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:1-874](), [Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift:1-234](), [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:1-707]()

The iOS application follows a UIDocument-based architecture with `DocumentBrowserViewController` as the entry point. Documents are represented by `iOSDocument` (UIDocument), which connects to `BeatDocumentViewController` (inheriting from the cross-platform `BeatDocumentBaseController`). The editor is implemented using a complex view hierarchy with split views for sidebar management and custom text view components.

---

## Document Lifecycle

### iOS Document Flow

```mermaid
flowchart TD
    Launch["App Launch<br/>BeatiOSAppDelegate"] --> Browser["DocumentBrowserViewController<br/>File Browser UI"]
    
    Browser --> Create{User Action}
    Create -->|New Document| Template["pickTemplate()<br/>TemplateCollectionViewController"]
    Create -->|Open Existing| Present["presentDocument(at:)"]
    Create -->|Import FDX/Fadein| Import["importFile(at:)<br/>BeatFileImportManager"]
    
    Template --> CopyTemplate["importAndPresentTemplate()<br/>Copy to Documents"]
    Import --> Convert["Import & Convert"]
    
    CopyTemplate --> OpenDoc["Open Document"]
    Convert --> OpenDoc
    Present --> OpenDoc
    
    OpenDoc --> CreateVC["Instantiate BeatDocumentViewController<br/>from Document.storyboard"]
    CreateVC --> CreateiOSDoc["Create iOSDocument(fileURL:)"]
    CreateiOSDoc --> LoadDoc["loadDocument(callback:)"]
    
    LoadDoc --> ParseInit["document.openWithCompletionHandler<br/>Initial parsing"]
    ParseInit --> SetupVC["viewDidLoad()<br/>Setup UI components"]
    
    SetupVC --> CreateTextView["createTextView()<br/>BeatUITextView"]
    SetupVC --> SetupSplit["setupEditorViews()<br/>Split view hierarchy"]
    SetupVC --> InitFormatting["Initial formatting<br/>BeatEditorFormatting"]
    
    CreateTextView --> Present2["presentViewController<br/>UINavigationController"]
    SetupSplit --> Present2
    InitFormatting --> Present2
    
    Present2 --> Editing["Document Editing"]
    
    Editing --> Save["Auto-save<br/>UIDocument mechanism"]
    Editing --> Close["Close Document"]
    
    Close --> Unload["unloadViews()<br/>Clean up references"]
    Unload --> DismissVC["dismiss document view"]
    DismissVC --> Browser
    
    style Browser fill:#e1f5ff
    style CreateVC fill:#d4edda
    style Editing fill:#fff3cd
```

**Sources:** [Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift:50-232](), [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:126-224](), [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:252-280]()

The document lifecycle begins with `DocumentBrowserViewController`, which implements the `UIDocumentBrowserViewControllerDelegate` protocol. When a document is selected or created, the browser instantiates `BeatDocumentViewController` from the `Document.storyboard`, creates an `iOSDocument` instance, and loads the document asynchronously. The view controller sets up the complex editor UI hierarchy during `viewDidLoad()` before presenting it in a `UINavigationController`.

---

## View Hierarchy

### Editor View Structure

```mermaid
graph TB
    NavController["UINavigationController<br/>Full-screen presentation"]
    
    subgraph DocumentViewController["BeatDocumentViewController"]
        TitleBar["navigationItem (titleBar)<br/>Document name + menu"]
        Toolbar["UIToolbar<br/>Bottom bar buttons"]
        
        SplitContainer["editorSplitView<br/>BeatEditorSplitViewController"]
    end
    
    subgraph SplitView["UISplitViewController"]
        Primary["Primary Column<br/>BeatSidebarViewController"]
        Secondary["Secondary Column<br/>BeatEditorViewController"]
    end
    
    subgraph PrimaryContent["Sidebar Content"]
        OutlineTable["BeatiOSOutlineView<br/>UITableView"]
        OutlineDataSource["BeatOutlineDataSource<br/>Scene list"]
    end
    
    subgraph SecondaryContent["Editor Content (iPad)"]
        ScrollView["BeatScrollView<br/>UIScrollView (zoom support)"]
        PageView["BeatPageView<br/>Paper container"]
        TextView["BeatUITextView<br/>UITextView"]
        LayoutMgr["BeatLayoutManager<br/>Custom rendering"]
    end
    
    subgraph MobileContent["Editor Content (iPhone)"]
        TextViewMobile["BeatUITextView<br/>Full-screen text view"]
    end
    
    subgraph KeyboardAccessory["Keyboard Accessory"]
        InputAssist["InputAssistantView<br/>UIToolbar"]
        AssistCollection["InputAssistantCollectionView<br/>Suggestions"]
        AssistButtons["Leading/Trailing Actions"]
    end
    
    NavController --> DocumentViewController
    TitleBar -.-> DocumentViewController
    Toolbar -.-> DocumentViewController
    DocumentViewController --> SplitContainer
    
    SplitContainer --> SplitView
    SplitView --> Primary
    SplitView --> Secondary
    
    Primary --> OutlineTable
    OutlineTable --> OutlineDataSource
    
    Secondary --> ScrollView
    Secondary -.iPad.-> PageView
    Secondary -.iPhone.-> TextViewMobile
    
    ScrollView --> PageView
    PageView --> TextView
    TextView --> LayoutMgr
    TextView --> InputAssist
    
    TextViewMobile --> InputAssist
    InputAssist --> AssistCollection
    InputAssist --> AssistButtons
    
    style DocumentViewController fill:#d4edda
    style TextView fill:#fff3cd
    style TextViewMobile fill:#fff3cd
    style InputAssist fill:#ffe1e1
```

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:74-83](), [Beat iOS/User Interface Views/Editor/BeatEditorSplitView.swift:1-108](), [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:86-122]()

The view hierarchy differs significantly between iPad and iPhone. On iPad, a `UIScrollView` contains a `BeatPageView` (paper-like container) that holds the `BeatUITextView`. On iPhone, the text view is full-screen. The `BeatEditorSplitViewController` manages the sidebar (outline) and editor views, using `UISplitViewController`'s adaptive behavior to automatically adjust for device size classes.

### View Hierarchy Setup

| Component | Class | Initialization | Platform Behavior |
|-----------|-------|----------------|-------------------|
| Split View | `BeatEditorSplitViewController` | Storyboard segue | Adaptive: overlay on iPhone, side-by-side on iPad |
| Editor View | `BeatEditorViewController` | Embedded in split view | Contains scrollView + pageView |
| Scroll View | `BeatScrollView` | Created in storyboard | Supports zoom on iPad, hidden on iPhone |
| Page View | `BeatPageView` | Created in storyboard | Paper container with shadow, iPad only |
| Text View | `BeatUITextView` | Programmatically in `createTextView()` | Full-screen on iPhone, scrollable on iPad |
| Sidebar | `BeatSidebarViewController` | Embedded in split view | Swipe gesture to dismiss on iPhone |
| Outline | `BeatiOSOutlineView` | UITableView in sidebar | Reloads on sidebar show |

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:86-114](), [Beat iOS/User Interface Views/Editor/BeatEditorSplitView.swift:20-78]()

---

## Text View Implementation

### BeatUITextView Architecture

```mermaid
graph LR
    subgraph "UIKit Text System"
        UITextView["UITextView base"]
        TextStorage["NSTextStorage"]
        LayoutManager["BeatLayoutManager<br/>(shared with macOS)"]
        TextContainer["NSTextContainer"]
    end
    
    subgraph "BeatUITextView Extensions"
        Core["BeatUITextView<br/>Main class"]
        Layout["BeatUITextView+Layout<br/>resize/scroll methods"]
        Menus["BeatUITextView+Menus+Assistant<br/>Context menus + input assistant"]
        KeyCommands["BeatUITextView+KeyCommands<br/>Hardware keyboard shortcuts"]
    end
    
    subgraph "Protocols"
        BeatTextEditor["BeatTextEditor protocol<br/>Cross-platform interface"]
        InputDelegate["InputAssistantViewDelegate"]
        ScrollDelegate["UIScrollViewDelegate"]
    end
    
    subgraph "iOS-Specific Features"
        ModifierFlags["modifierFlags property<br/>Simulate macOS key events"]
        FloatingCursor["Floating cursor support<br/>Trackpad/3D Touch"]
        MobileScale["Font scaling for iPhone"]
        InputAccessory["inputAccessoryView<br/>InputAssistantView"]
    end
    
    UITextView --> Core
    TextStorage --> Core
    LayoutManager --> Core
    TextContainer --> Core
    
    Core --> Layout
    Core --> Menus
    Core --> KeyCommands
    
    Core -.implements.-> BeatTextEditor
    Core -.implements.-> InputDelegate
    Core -.implements.-> ScrollDelegate
    
    Core --> ModifierFlags
    Core --> FloatingCursor
    Core --> MobileScale
    Core --> InputAccessory
    
    style Core fill:#fff3cd
    style BeatTextEditor fill:#d4edda
```

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:35-514](), [Beat iOS/User Interface Views/Editor/BeatUITextView+Layout.swift:1-161](), [Beat iOS/User Interface Views/Editor/BeatUITextView+Menus+Assistant.swift:1-315]()

`BeatUITextView` is a heavily customized `UITextView` that implements the `BeatTextEditor` protocol for cross-platform compatibility. It uses the shared `BeatLayoutManager` from BeatCore, allowing the same text rendering code to work on both platforms. Key iOS-specific features include modifier flag tracking (to simulate macOS key events), floating cursor support, and mobile-specific font scaling.

### Text View Initialization

The text view **cannot be created in Interface Builder** because the layout manager must be replaced before initialization. The class method `createTextView(editorDelegate:frame:pageView:scrollView:)` creates the text system components in the correct order:

1. Create `NSTextContainer`
2. Create `BeatLayoutManager` with editor delegate
3. Create `NSTextStorage`
4. Connect layout manager to text container and storage
5. Initialize `BeatUITextView` with custom initializer
6. Set up delegates and input assistant

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:92-122]()

### Mobile vs. Tablet Layout

```mermaid
graph TB
    subgraph "iPad Layout"
        iPadScroll["BeatScrollView<br/>Zoom support"]
        iPadPage["BeatPageView<br/>Paper container"]
        iPadText["BeatUITextView<br/>Fixed width"]
        
        iPadScroll --> iPadPage
        iPadPage --> iPadText
        
        iPadProps["Properties:<br/>• isScrollEnabled = false<br/>• textContainer width = documentWidth<br/>• textContainerInset = UIEdgeInsets<br/>• Zoom scale 1.0-2.0"]
    end
    
    subgraph "iPhone Layout"
        iPhoneText["BeatUITextView<br/>Full-screen"]
        
        iPhoneProps["Properties:<br/>• isScrollEnabled = true<br/>• textContainer width = min(screen, documentWidth)<br/>• contentInsetAdjustmentBehavior = automatic<br/>• Zoom disabled"]
    end
    
    DeviceCheck{UIDevice.userInterfaceIdiom}
    DeviceCheck -->|.pad| iPadScroll
    DeviceCheck -->|.phone| iPhoneText
    
    style iPadText fill:#d4edda
    style iPhoneText fill:#fff3cd
```

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:242-266](), [Beat iOS/User Interface Views/Editor/BeatUITextView+Layout.swift:24-57]()

The text view adapts its layout strategy based on device type (checked via `mobileMode` property). On iPad, it's a fixed-width view inside a zoomable scroll view. On iPhone, it's a full-screen, auto-sizing text view with built-in scrolling.

---

## Text Editing Pipeline

### iOS Text Event Flow

```mermaid
flowchart TD
    UserInput["User types character<br/>or modifies text"]
    
    TextStorage["NSTextStorage<br/>didProcessEditing"]
    
    Delegate["BeatDocumentViewController<br/>textStorage:didProcessEditing:range:changeInLength:"]
    
    CheckLoading{documentIsLoading?}
    CheckLoading -->|true| Skip["Return early"]
    
    CheckAttributes{editedMask ==<br/>NSTextStorageEditedAttributes?}
    CheckAttributes -->|true| Skip
    
    CheckCharacters{editedMask contains<br/>NSTextStorageEditedCharacters?}
    
    StoreRange["Store lastEditedRange<br/>and delta"]
    
    RegisterRevision{revisionMode?}
    RegisterRevision -->|true| TrackRevision["revisionTracking.registerChangesInRange"]
    
    CalcRange["Calculate affectedRange<br/>based on delta"]
    
    ParseChanges["parseChanges(in:)<br/>ContinuousFountainParser"]
    
    UpdateIndices["Update changedIndices<br/>in parser"]
    
    ApplyFormat["formatting.formatChangedLines()<br/>Apply attributes"]
    
    UpdateUI["updateAssistingViews()<br/>Refresh input assistant"]
    
    UpdateOutline["Update outline views"]
    
    ResetPreview["Reset preview<br/>(debounced)"]
    
    UserInput --> TextStorage
    TextStorage --> Delegate
    Delegate --> CheckLoading
    CheckLoading -->|false| CheckAttributes
    CheckAttributes -->|false| CheckCharacters
    CheckCharacters -->|true| StoreRange
    StoreRange --> RegisterRevision
    RegisterRevision --> CalcRange
    CalcRange --> ParseChanges
    ParseChanges --> UpdateIndices
    UpdateIndices --> ApplyFormat
    ApplyFormat --> UpdateUI
    UpdateUI --> UpdateOutline
    UpdateOutline --> ResetPreview
    
    style Delegate fill:#d4edda
    style ParseChanges fill:#fff3cd
```

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController+TextEvents.m:33-168]()

Unlike macOS (which parses changes in `shouldChangeText` **before** they hit the text storage), iOS parses changes in `textStorage:didProcessEditing:range:changeInLength:` **after** the text has been modified. This difference is due to UITextView's delegate API design. The method distinguishes between attribute edits (which are ignored) and character edits (which trigger parsing and formatting).

### Parsing and Formatting Sequence

| Step | Component | Method | Purpose |
|------|-----------|--------|---------|
| 1 | `NSTextStorage` | `didProcessEditing:range:changeInLength:` | Notification that text changed |
| 2 | `BeatDocumentViewController` | Check edit type | Skip if attributes-only or loading |
| 3 | `BeatDocumentViewController` | Store `lastEditedRange` | Track where change occurred |
| 4 | `BeatRevisions` | `registerChangesInRange:delta:` | Record revision if in revision mode |
| 5 | `ContinuousFountainParser` | `parseChangeIn:withString:location:` | Update line types and structure |
| 6 | `BeatEditorFormatting` | `formatChangedLines` | Apply font/color/paragraph styles |
| 7 | `BeatUITextView` | `updateAssistingViews` | Refresh input assistant suggestions |
| 8 | Outline views | `reloadInBackground` | Update scene list (debounced) |
| 9 | Preview | `resetPreview` | Invalidate pagination (debounced) |

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController+TextEvents.m:33-168]()

---

## Input Assistant System

### Input Assistant Architecture

```mermaid
graph TB
    subgraph "Toolbar Hierarchy"
        InputAssistant["InputAssistantView<br/>UIToolbar (55pt height)"]
        
        LeadingGroup["Leading Actions<br/>Mode selector + buttons"]
        CollectionContainer["Suggestions Container<br/>UIView"]
        TrailingGroup["Trailing Actions<br/>Undo/Redo"]
    end
    
    subgraph "Suggestions"
        Collection["InputAssistantCollectionView<br/>UICollectionView"]
        Cell["InputAssistantSuggestionCell<br/>Character/Scene names"]
        DataSource["AutocompletionDataSource<br/>BeatAutocomplete wrapper"]
    end
    
    subgraph "Mode-Specific Buttons"
        WritingMode["Writing Mode:<br/>• Add cue<br/>• Insert menu<br/>• EXT/INT/Synopsis/Section"]
        EditingMode["Editing Mode:<br/>• Arrow keys<br/>• Delete word<br/>• Delete line"]
    end
    
    subgraph "Delegates"
        AssistDelegate["InputAssistantViewDelegate<br/>didSelectSuggestion()"]
        TextEditor["BeatTextEditorDelegate"]
        AutocompleteSource["InputAssistantViewDataSource<br/>Provide suggestions"]
    end
    
    InputAssistant --> LeadingGroup
    InputAssistant --> CollectionContainer
    InputAssistant --> TrailingGroup
    
    CollectionContainer --> Collection
    Collection --> Cell
    Collection --> DataSource
    
    LeadingGroup -.mode switch.-> WritingMode
    LeadingGroup -.mode switch.-> EditingMode
    
    InputAssistant -.delegate.-> AssistDelegate
    DataSource -.accesses.-> TextEditor
    DataSource -.implements.-> AutocompleteSource
    
    style InputAssistant fill:#fff3cd
    style DataSource fill:#d4edda
```

**Sources:** [Beat iOS/User Interface Views/Editor/Input Assistant/InputAssistantView.swift:129-297](), [Beat iOS/User Interface Views/Editor/BeatUITextView+Menus+Assistant.swift:11-53]()

The input assistant is a custom `UIToolbar` that attaches to the keyboard via `textView.inputAccessoryView`. It provides two modes:
- **Writing mode**: Quick actions for adding screenplay elements (character cues, scenes, outline elements)
- **Editing mode**: Navigation and deletion commands for hardware keyboard users

The suggestion collection view uses `BeatAutocomplete` (wrapped in `AutocompletionDataSource`) to provide character names or scene headings based on the current line type.

### Input Assistant Modes

| Mode | Icon | Leading Actions | Use Case |
|------|------|-----------------|----------|
| Writing | Chevrons up/down | Add cue, Insert menu (EXT/INT/Synopsis/Section/Marker/Macro) | Primary typing mode with content insertion |
| Editing | Chevrons up/down | Arrow keys (←→↑↓), Delete word (←→), Delete line | Hardware keyboard navigation |

Both modes include undo/redo buttons on the trailing side. The mode selector uses `UIDeferredMenuElement` to show current mode state.

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView+Menus+Assistant.swift:59-115]()

---

## Settings and Export

### Settings Architecture

```mermaid
graph TB
    subgraph "Settings UI"
        SettingsVC["BeatSettingsViewController<br/>UITableViewController"]
        QuickSettings["Quick Settings Popover<br/>Same VC, different presentation"]
        
        Cells["Static table cells:<br/>• General (dark mode, font)<br/>• Document (page size, stylesheet)<br/>• Formatting (headings, spacing)<br/>• Revisions<br/>• Printing options<br/>• About"]
    end
    
    subgraph "Setting Controls"
        Switches["BeatUserSettingSwitch<br/>@IBInspectable setting key"]
        Segments["BeatUserSettingSegmentedControl<br/>@IBInspectable setting key"]
        Buttons["BeatUserDefaultButton<br/>Convenience actions"]
        Menus["UIMenu buttons<br/>Font type/size"]
    end
    
    subgraph "Storage"
        UserDefaults["BeatUserDefaults<br/>App preferences"]
        DocSettings["BeatDocumentSettings<br/>Per-document state"]
    end
    
    subgraph "Adaptive Cells"
        MobileOnly["BeatAdaptiveCellView<br/>hiddenOnPad property"]
        StylesheetCell["BeatStylesheetAdaptiveCellView<br/>stylesheet property"]
    end
    
    SettingsVC --> Cells
    Cells --> Switches
    Cells --> Segments
    Cells --> Buttons
    Cells --> Menus
    
    Switches --> UserDefaults
    Switches --> DocSettings
    Segments --> UserDefaults
    Segments --> DocSettings
    
    Cells -.uses.-> MobileOnly
    Cells -.uses.-> StylesheetCell
    
    SettingsVC -.presents as.-> QuickSettings
    
    style SettingsVC fill:#d4edda
    style UserDefaults fill:#fff3cd
```

**Sources:** [Beat iOS/User Interface Views/Settings/BeatSettingsControllers.swift:69-321]()

Settings are presented in a `UITableViewController` with static cells. Custom `@IBInspectable` properties on switches and segmented controls (`setting`, `documentSetting`, `redrawTextView`, `reformatHeadings`, `resetPreview`) allow the storyboard to declaratively specify which setting key to modify and what side effects to trigger. The same view controller can be presented as a full-screen modal or a popover (quick settings).

### Export Pipeline

```mermaid
flowchart LR
    OpenExport["BeatDocumentViewController<br/>Present export view"]
    
    ExportVC["BeatExportSettingController<br/>UITableViewController"]
    
    ConfigUI["Configure UI:<br/>• Paper size<br/>• Scene numbers<br/>• Heading styles<br/>• Print notes/sections/synopsis<br/>• Header text<br/>• Revision toggles"]
    
    PreviewTimer["Timer (1.5s debounce)"]
    
    CreatePDF["pdfController.createPDF()"]
    
    PDFController["BeatPDFController<br/>Owns BeatPDFPrinter"]
    
    Printer["BeatPDFPrinter<br/>iOS-specific renderer"]
    
    Paginate["Paginate screenplay<br/>BeatPaginationManager"]
    
    RenderPages["Create BeatPaginationPageView<br/>for each page"]
    
    DrawPDF["UIGraphicsPDFRenderer<br/>Manual text fragment drawing"]
    
    PDFData["PDF Data"]
    
    ShareSheet["BeatShareSheetController<br/>UIActivityViewController"]
    
    OpenExport --> ExportVC
    ExportVC --> ConfigUI
    ConfigUI --> PreviewTimer
    PreviewTimer --> CreatePDF
    CreatePDF --> PDFController
    PDFController --> Printer
    Printer --> Paginate
    Paginate --> RenderPages
    RenderPages --> DrawPDF
    DrawPDF --> PDFData
    PDFData --> ShareSheet
    
    style Printer fill:#ffe1e1
    style DrawPDF fill:#fff3cd
```

**Sources:** [Beat iOS/User Interface Views/BeatExportViewController.swift:16-248](), [Beat iOS/Exporting and rendering/BeatPDFPrinter.swift:23-243]()

The export system uses `BeatExportSettingController` to configure export options and preview the result. Because iOS doesn't support directly generating searchable PDF from `UITextView`, `BeatPDFPrinter` uses `UIGraphicsPDFRenderer` and manually draws each text fragment using TextKit 2's layout fragments. This creates fully searchable PDFs while maintaining precise layout control.

---

## Platform-Specific Adaptations

### iOS vs. macOS Differences

| Feature | macOS | iOS | Adaptation Strategy |
|---------|-------|-----|---------------------|
| Document model | `NSDocument` | `UIDocument` | `BeatDocumentBaseController` abstracts both |
| Text view | `NSTextView` | `UITextView` | `BeatTextEditor` protocol + `BXTextView` alias |
| Layout manager | `NSLayoutManager` | `NSLayoutManager` (TextKit 1 mode) | Shared `BeatLayoutManager` class |
| Scroll view | Built into `NSTextView` | External `UIScrollView` (iPad) or internal (iPhone) | Conditional setup in `BeatUITextView` |
| Keyboard | Always present | Virtual, covers content | `InputAssistantView` + keyboard observers |
| Sidebar | `NSSplitView` | `UISplitViewController` | `BeatEditorSplitViewController` wrapper |
| Settings UI | `NSPreferences` + XIB | `UITableViewController` + storyboard | Separate implementations |
| Print dialog | `NSPrintOperation` | Manual PDF generation | `BeatPDFPrinter` with `UIGraphicsPDFRenderer` |
| Window management | Multiple windows | Navigation stack | `UINavigationController` |
| Dark mode | `NSAppearance` | `UITraitCollection` | `BeatiOSAppDelegate.toggleDarkMode()` |

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:1-874](), [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:1-707]()

### Device Adaptation (iPhone vs. iPad)

The iOS app uses the `UIDevice.current.userInterfaceIdiom` check (wrapped in `mobileMode` property) throughout the codebase to adapt UI:

- **Text view layout**: Full-screen on iPhone, scrollable page view on iPad
- **Sidebar**: Overlay modal on iPhone, persistent side-by-side on iPad
- **Input assistant**: Always visible on both, but more compact on iPhone
- **Font size**: User-configurable scale on iPhone (small/medium/large), fixed on iPad
- **Settings**: Some cells hidden on specific devices via `BeatAdaptiveCellView`
- **Split view behavior**: `UISplitViewController.preferredDisplayMode` adapts automatically

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:52-266](), [Beat iOS/User Interface Views/Settings/BeatSettingsControllers.swift:249-264]()

---

## Memory Management

The iOS app implements careful memory management due to iOS's stricter resource constraints compared to macOS. The `unloadViews()` method in `BeatDocumentViewController` explicitly breaks retain cycles and nulls references:

```
- (void)unloadViews
{
    // Remove observers
    [NSNotificationCenter.defaultCenter removeObserver:self];
    
    // Unload plugins
    [self.pluginAgent unloadPlugins];
    
    // Clean up parser and formatting
    self.parser = nil;
    self.formatting = nil;
    
    // Unload text view
    [self.textView unload];
    
    // Remove children (split view, etc.)
    [self removeChildren];
    
    // Break references to Line objects
    self.formattedTextBuffer = NSMutableAttributedString.new;
    self.attrTextCache = NSMutableAttributedString.new;
    
    // Final cleanup
    self.document = nil;
}
```

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:364-415]()

The text view also has its own `unload()` method that removes gesture recognizers, nulls the input assistant, and cleans up observers. This two-phase cleanup prevents crashes and memory leaks when closing documents.

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:146-164]()

---

# Page: Document Browser and Navigation

# Document Browser and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Beat iOS/Exporting and rendering/BeatPDFPrinter.swift](Beat iOS/Exporting and rendering/BeatPDFPrinter.swift)
- [Beat iOS/Exporting and rendering/BeatShareSheetController.swift](Beat iOS/Exporting and rendering/BeatShareSheetController.swift)
- [Beat iOS/Info.plist](Beat iOS/Info.plist)
- [Beat iOS/Patch Notes/0.4.0.html](Beat iOS/Patch Notes/0.4.0.html)
- [Beat iOS/User Interface Views/BeatExportViewController.swift](Beat iOS/User Interface Views/BeatExportViewController.swift)
- [Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift](Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift)
- [Beat iOS/User Interface Views/Document Browser View/Template View/TemplateCollectionViewController.swift](Beat iOS/User Interface Views/Document Browser View/Template View/TemplateCollectionViewController.swift)
- [Beat iOS/User Interface Views/Settings/BeatSettingsControllers.swift](Beat iOS/User Interface Views/Settings/BeatSettingsControllers.swift)
- [Beat iOS/User Interface Views/Storyboards/Base.lproj/LaunchScreen.storyboard](Beat iOS/User Interface Views/Storyboards/Base.lproj/LaunchScreen.storyboard)
- [Beat iOS/User Interface Views/Storyboards/Base.lproj/Main.storyboard](Beat iOS/User Interface Views/Storyboards/Base.lproj/Main.storyboard)
- [Beat iOS/User Interface Views/Storyboards/Base.lproj/SettingViews.storyboard](Beat iOS/User Interface Views/Storyboards/Base.lproj/SettingViews.storyboard)

</details>



This document describes the iOS application's entry point and document management interface. The document browser system handles application launch, displays the welcome screen, manages template selection, processes file imports, and navigates to the document editor.

For information about the editor itself once a document is opened, see [BeatDocumentViewController and Editor](#7.2). For iOS-specific UI components within the editor, see [Input Assistant and iOS-Specific UI](#7.3).

---

## Overview

The iOS version of Beat uses Apple's `UIDocumentBrowserViewController` as its initial view controller, providing a standard iOS document browsing experience with iCloud Drive integration. The navigation flow progresses through three main stages: startup screen presentation, template/file selection, and document opening.

**Document Browser Flow**

```mermaid
flowchart TD
    Launch["App Launch<br/>SceneDelegate"]
    Browser["DocumentBrowserViewController<br/>(Initial VC)"]
    Welcome["BeatStartupScreenViewController<br/>(Modal)"]
    Action{User Action}
    
    Templates["TemplateCollectionViewController<br/>(Modal)"]
    FilePicker["System File Browser<br/>(Browse Files)"]
    ImportCheck{File Type?}
    
    Import["BeatFileImportManager<br/>(FDX/Fadein conversion)"]
    Present["presentFountain(at:)<br/>Load iOSDocument"]
    Editor["BeatDocumentViewController<br/>(Full Screen)"]
    
    Launch --> Browser
    Browser --> Welcome
    Welcome --> Action
    
    Action -->|"New Document"| Templates
    Action -->|"Templates"| Templates
    Action -->|"Browse"| FilePicker
    
    Templates -->|"Select Template"| Present
    FilePicker -->|"Pick File"| ImportCheck
    
    ImportCheck -->|".fountain/.txt"| Present
    ImportCheck -->|".fdx/.fadein"| Import
    Import --> Present
    
    Present --> Editor
    
    Browser -.->|"Create Document"| Templates
    Browser -.->|"didPickDocumentsAt"| ImportCheck
```

Sources: [Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift:14-232](), [Beat iOS/User Interface Views/Storyboards/Base.lproj/Main.storyboard:13-28]()

---

## DocumentBrowserViewController

The `DocumentBrowserViewController` class serves as the iOS application's root view controller and implements `UIDocumentBrowserViewControllerDelegate` to handle document lifecycle events.

### Initialization and File Type Configuration

The browser is initialized with a comprehensive list of supported file types, declared both programmatically and in `Info.plist`.

**Supported Document Types**

| Extension | UTI | Purpose | Handler Rank |
|-----------|-----|---------|--------------|
| `.fountain` | `fi.KAPITAN.fountain`, `io.fountain` | Primary screenplay format | Owner |
| `.txt` | `public.plain-text` | Plain text fallback | Alternate |
| `.fdx` | `com.finaldraft.fdx` | Final Draft import | Alternate |
| `.fadein` | `com.generalcoffee.fadein` | Fade In import | Alternate |

The initialization logic in [DocumentBrowserViewController.swift:17-48]() constructs `UTType` arrays for all supported formats:

```
allowedExtensions = ["fountain", "fdx", "txt", "fadein"]
```

A user preference `BeatSettingAllowAllFileTypes` can extend this to `UTType.data`, enabling compatibility with cloud services like Google Drive that may not properly set UTI metadata [DocumentBrowserViewController.swift:38-40]().

Sources: [Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift:17-48](), [Beat iOS/Info.plist:7-34](), [Beat iOS/Info.plist:73-176]()

### Delegate Methods

The browser implements three key delegate methods responding to user interactions:

**1. Document Creation Request**

```
documentBrowser(_:didRequestDocumentCreationWithHandler:)
```

Triggered when the user taps the "+" button in the browser. This presents `TemplateCollectionViewController` modally and passes the `importHandler` closure [DocumentBrowserViewController.swift:123-129]().

**2. Document Selection**

```
documentBrowser(_:didPickDocumentsAt:)
```

Called when the user selects an existing file. Validates the file extension against `allowedExtensions` and either calls `presentDocument(at:)` or displays an error alert if the extension is unsupported [DocumentBrowserViewController.swift:131-143]().

**3. Document Import Completion**

```
documentBrowser(_:didImportDocumentAt:toDestinationURL:)
```

Invoked after a successful file import operation (e.g., from template selection). Immediately presents the newly created document [DocumentBrowserViewController.swift:145-148]().

Sources: [Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift:123-156]()

---

## Startup Screen

`BeatStartupScreenViewController` displays a modal welcome interface on first launch, presenting three primary actions. The screen can be suppressed via the `showiOSWelcomeScreen` user setting (controlled by `BeatSuppressCheckboxButton` with alert name `"welcomeScreen"`).

**Startup Screen Layout**

```mermaid
graph TB
    Container["BeatStartupScreenViewController<br/>Storyboard ID: 'Beta'"]
    
    ScrollView["UIScrollView<br/>(Full Screen)"]
    ContentView["Content View<br/>(Centered)"]
    
    Icon["UIImageView<br/>'Startup Icon'"]
    Title["UILabel<br/>'Welcome to Beat!'"]
    
    NewDoc["UIButton<br/>'New Screenplay'<br/>newDocument:"]
    Templates["UIButton<br/>'Tutorial & Templates'<br/>templates:"]
    Browse["UIButton<br/>'Browse...'<br/>browse:"]
    
    Checkbox["BeatSuppressCheckboxButton<br/>'Show this screen on startup'<br/>userSetting='showiOSWelcomeScreen'"]
    
    Container --> ScrollView
    ScrollView --> ContentView
    ContentView --> Icon
    ContentView --> Title
    ContentView --> NewDoc
    ContentView --> Templates
    ContentView --> Browse
    ContentView --> Checkbox
```

Sources: [Beat iOS/User Interface Views/Storyboards/Base.lproj/Main.storyboard:29-144]()

### Action Methods

The startup screen provides three actions that bridge to the document browser:

| Button | Action | Implementation |
|--------|--------|----------------|
| New Screenplay | `newDocument:` | Calls `DocumentBrowserViewController.newDocument()` directly |
| Tutorial & Templates | `templates:` | Calls `DocumentBrowserViewController.pickTemplate(importHandler:)` |
| Browse... | `browse:` | Dismisses modal, revealing native file browser |

The `newDocument()` method locates the `"New Document.fountain"` template from `BeatCore` framework bundle and imports it [DocumentBrowserViewController.swift:109-117]():

```
guard let url = Bundle(for: BeatTemplates.self).url(
    forResource: "New Document", 
    withExtension: "fountain"
)
```

Sources: [Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift:109-117](), [Beat iOS/User Interface Views/Storyboards/Base.lproj/Main.storyboard:69-114]()

---

## Template Selection

`TemplateCollectionViewController` presents available templates in a collection view with section headers. The data source is provided by `BeatTemplateDataSource`, which reads templates from the `BeatCore` framework bundle.

**Template Collection Architecture**

```mermaid
graph LR
    VC["TemplateCollectionViewController<br/>Storyboard ID: 'TemplateCollectionViewController'"]
    CV["UICollectionView<br/>collectionView"]
    DS["BeatTemplateDataSource<br/>(dataSource)"]
    
    Cell["BeatTemplateCell<br/>Reuse ID: 'Cell'"]
    Header["BeatTemplateHeading<br/>Reuse ID: 'SectionHeader'"]
    
    Icon["UIImageView<br/>icon"]
    TitleLabel["UILabel<br/>title"]
    DescLabel["UILabel<br/>templateDescription"]
    
    VC --> CV
    CV --> DS
    CV --> Cell
    CV --> Header
    
    Cell --> Icon
    Cell --> TitleLabel
    Cell --> DescLabel
```

Sources: [Beat iOS/User Interface Views/Storyboards/Base.lproj/Main.storyboard:145-261](), [Beat iOS/User Interface Views/Document Browser View/Template View/TemplateCollectionViewController.swift:11-107]()

### Template Selection Flow

When a user selects a template cell, the collection view delegate triggers this sequence [TemplateCollectionViewController.swift:63-83]():

1. **Extract URL**: Retrieve `cell.url` from the selected `BeatTemplateCell`
2. **Determine Filename**: Use `cell.product` if available, otherwise `url.lastPathComponent`
3. **Copy to Temporary Directory**: Call `createFileFromTemplate(_:_:)` which:
   - Removes any existing temp file with same name
   - Copies template from bundle to `NSTemporaryDirectory()`
   - Handles errors and displays alert if copy fails
4. **Invoke Import Handler**: Calls the `importHandler` closure with `.copy` mode
5. **Dismiss Modal**: Closes template controller, returning to document browser

The `importHandler` is provided by `DocumentBrowserViewController` when presenting the template controller [DocumentBrowserViewController.swift:84-98]():

```
templateVC.importHandler = { url, mode in
    guard let url else { return }
    self.importAndPresentTemplate(url)
}
```

This handler calls `importDocument(at:nextToDocumentAt:mode:)` (system method) which triggers the `didImportDocumentAt:toDestinationURL:` delegate callback.

Sources: [Beat iOS/User Interface Views/Document Browser View/Template View/TemplateCollectionViewController.swift:23-83](), [Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift:84-106]()

---

## File Import and Type Handling

The document browser distinguishes between native Fountain files and foreign formats requiring conversion.

### Import Decision Logic

The `presentDocument(at:)` method examines file extension and UTI to route files appropriately [DocumentBrowserViewController.swift:160-169]():

**Import Routing**

```mermaid
flowchart TD
    Present["presentDocument(at:)"]
    Check{Extension?}
    
    Fountain[".fountain or .txt"]
    Foreign[".fdx or .fadein"]
    
    UTICheck{UTI Check}
    PresentDirect["presentFountain(at:)<br/>Open directly"]
    ImportFlow["importFile(at:)<br/>Show conversion alert"]
    
    Present --> Check
    Check --> Fountain
    Check --> Foreign
    
    Fountain --> UTICheck
    UTICheck -->|"com.kapitan.fi or<br/>io.fountain"| PresentDirect
    UTICheck -->|"Other"| Foreign
    
    Foreign --> ImportFlow
```

Sources: [Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift:160-169]()

### Foreign File Import

For non-Fountain files, the `importFile(at:)` method presents a confirmation alert and initiates conversion [DocumentBrowserViewController.swift:172-196]():

1. **Alert Confirmation**: Warns user that original file remains untouched and a new converted file will be created
2. **Create Import Manager**: Instantiates `BeatFileImportManager` (from `BeatFileExport` framework)
3. **Convert Document**: Calls `importDocument(at:completion:)` which:
   - Detects file type (FDX/Fadein)
   - Parses screenplay structure
   - Converts to Fountain format
   - Returns temporary URL
4. **Import Converted File**: Calls system `importDocument(at:nextToDocumentAt:mode:)` with `.copy` mode
5. **Present Result**: Opens converted document via delegate callback

The import manager reference is retained in `var importManager: BeatFileImportManager?` to ensure it persists during async conversion.

**Extension Validation**

Before import, the `didPickDocumentsAt` delegate method validates extensions [DocumentBrowserViewController.swift:134-138]():

```
let ext = sourceURL.pathExtension.lowercased()
if !allowedExtensions.contains(ext) {
    self.displayError(...)
    return
}
```

This prevents users from attempting to open unsupported files when the `BeatSettingAllowAllFileTypes` preference is enabled.

Sources: [Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift:172-217](), [Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift:131-143]()

---

## Document Opening Flow

### presentFountain(at:)

This method handles opening validated Fountain documents and creating the editor view controller [DocumentBrowserViewController.swift:219-231]():

**Editor Instantiation Sequence**

```mermaid
sequenceDiagram
    participant Browser as DocumentBrowserViewController
    participant SB as Storyboard<br/>("Document")
    participant DocVC as BeatDocumentViewController
    participant iOSDoc as iOSDocument
    participant Nav as UINavigationController
    
    Browser->>SB: instantiateViewController("DocumentViewController")
    SB->>DocVC: Initialize
    Browser->>iOSDoc: iOSDocument(fileURL:)
    Browser->>DocVC: Set document property
    Browser->>DocVC: Set documentBrowser property
    
    Browser->>DocVC: loadDocument { }
    
    DocVC->>iOSDoc: open(completionHandler:)
    Note over iOSDoc: UIDocument lifecycle<br/>Read file contents
    
    DocVC-->>Browser: Completion block
    
    Browser->>Nav: UINavigationController(rootViewController:)
    Browser->>Nav: Set modalPresentationStyle = .fullScreen
    Browser->>Nav: present(animated:)
    
    Note over Nav,DocVC: Editor now displayed
```

Sources: [Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift:219-231]()

### Document and View Controller Setup

The method performs these steps:

1. **Load Storyboard**: Instantiate from `"Document"` storyboard with identifier `"DocumentViewController"`
2. **Create Document Object**: Initialize `iOSDocument(fileURL:)` with the file URL
3. **Configure View Controller**:
   - Set `documentViewController.document` property
   - Set `documentViewController.documentBrowser` back-reference for navigation
4. **Load Document**: Call `loadDocument` closure which triggers `UIDocument.open(completionHandler:)`
5. **Present in Navigation Controller**: Wrap in `UINavigationController` with `.fullScreen` presentation style

The `documentBrowser` property allows the editor to navigate back to the browser (e.g., for backup restoration) [DocumentBrowserViewController.swift:224]().

Sources: [Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift:219-231]()

---

## Backup Restoration

The document browser provides a public method for restoring backups from the editor:

```
public func restoreBackup(of fileURL: URL, at backupURL: URL)
```

This method [DocumentBrowserViewController.swift:198-207]():

1. Calls system `importDocument(at:nextToDocumentAt:mode:)` to copy backup file next to original
2. Presents restored document via `presentDocument(at:)` on success
3. Displays error alert if restoration fails

The editor can access this method through its `documentBrowser` property (set during `presentFountain(at:)`).

Sources: [Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift:198-207]()

---

## Error Handling

The document browser implements standardized error display through `displayError(title:message:preferredStyle:)` [DocumentBrowserViewController.swift:209-213]():

**Common Error Scenarios**

| Error Context | Title | Trigger |
|---------------|-------|---------|
| Unsupported extension | "Wrong File Type" | File extension not in `allowedExtensions` |
| Import failure | "Import Error" | `BeatFileImportManager` returns nil |
| Document open failure | "Error Opening Document" | `failedToImportDocumentAt:error:` delegate callback |
| Backup restoration failure | "Backup Restoration Error" | Import operation fails during `restoreBackup` |

All errors display as `UIAlertController` with standard "OK" dismissal action.

Sources: [Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift:209-217](), [Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift:134-138](), [Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift:150-156]()

---

## Storyboard Configuration

The document browser and associated screens are defined in `Main.storyboard` with specific scene identifiers:

| Scene ID | Class | Initial VC | Purpose |
|----------|-------|------------|---------|
| `BYZ-38-t0r` | `DocumentBrowserViewController` | Yes | Root view controller |
| `Beta` | `BeatStartupScreenViewController` | No | Welcome screen modal |
| `TemplateCollectionViewController` | `TemplateCollectionViewController` | No | Template picker modal |

The initial view controller is set to `DocumentBrowserViewController` in the storyboard attributes [Main.storyboard:2]():

```
initialViewController="BYZ-38-t0r"
```

All three scenes use `UIStoryboard(name: "Main", bundle: nil)` for instantiation.

Sources: [Beat iOS/User Interface Views/Storyboards/Base.lproj/Main.storyboard:1-279]()

---

## Key Properties and State

**DocumentBrowserViewController State**

| Property | Type | Purpose |
|----------|------|---------|
| `welcomeScreenShown` | `Bool` | Prevents multiple welcome screen presentations |
| `allowedExtensions` | `[String]` | Validated extensions: `["fountain", "fdx", "txt", "fadein"]` |
| `importManager` | `BeatFileImportManager?` | Retains import manager during async conversion |

**Template Controller State**

| Property | Type | Purpose |
|----------|------|---------|
| `didPickTemplate` | `Bool` | Tracks if user selected template before dismissal |
| `importHandler` | `((URL?, ImportMode) -> Void)?` | Closure provided by document browser |
| `errorMessage` | `String?` | Stores error details for alert display |

The `didPickTemplate` flag ensures `importHandler` is called with `nil` URL if the user dismisses without selection [TemplateCollectionViewController.swift:101-106]().

Sources: [Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift:15-21](), [Beat iOS/User Interface Views/Document Browser View/Template View/TemplateCollectionViewController.swift:12-14]()

---

# Page: BeatDocumentViewController and Editor

# BeatDocumentViewController and Editor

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

</details>



## Purpose and Scope

This document describes the iOS-specific document controller and editor implementation in Beat. `BeatDocumentViewController` is the main view controller responsible for managing screenplay documents on iOS and iPadOS, coordinating the text editing experience, and integrating platform-specific UI patterns.

For information about the cross-platform document base class, see [Document Base Controller](#3.1). For text formatting and layout, see [Text Formatting System](#3.3) and [BeatLayoutManager](#3.2). For the macOS implementation, see [Document Class and Extensions](#6.1).

---

## Architecture Overview

The iOS editor implementation follows a view controller hierarchy pattern distinct from macOS's `NSDocument` architecture. `BeatDocumentViewController` inherits from `BeatDocumentBaseController` and serves as the coordination point for all editor components.

### Component Hierarchy

```mermaid
graph TB
    subgraph "Document Management"
        iOSDoc["iOSDocument<br/>(UIDocument)"]
        DocVC["BeatDocumentViewController<br/>(BeatDocumentBaseController)"]
    end
    
    subgraph "View Hierarchy"
        NavController["UINavigationController"]
        SplitVC["BeatEditorSplitViewController<br/>(UISplitViewController)"]
        EditorVC["BeatEditorViewController"]
        SidebarVC["BeatSidebarViewController"]
    end
    
    subgraph "Core Editor Components"
        TextView["BeatUITextView<br/>(UITextView)"]
        PageView["BeatPageView<br/>(UIView)"]
        ScrollView["BeatScrollView<br/>(UIScrollView)"]
        OutlineView["BeatiOSOutlineView<br/>(UITableView)"]
    end
    
    subgraph "Input System"
        InputAssistant["InputAssistantView<br/>(UIToolbar)"]
        AssistantCollection["InputAssistantCollectionView"]
        AutocompleteDS["AutocompletionDataSource"]
    end
    
    subgraph "Core Framework Integration"
        Parser["ContinuousFountainParser"]
        Formatting["BeatEditorFormatting"]
        LayoutMgr["BeatLayoutManager"]
        TextIO["BeatTextIO"]
    end
    
    iOSDoc --> DocVC
    NavController --> DocVC
    DocVC --> SplitVC
    
    SplitVC --> EditorVC
    SplitVC --> SidebarVC
    
    EditorVC --> ScrollView
    EditorVC --> PageView
    PageView --> TextView
    SidebarVC --> OutlineView
    
    TextView --> InputAssistant
    InputAssistant --> AssistantCollection
    InputAssistant --> AutocompleteDS
    
    DocVC --> Parser
    DocVC --> Formatting
    DocVC --> TextIO
    TextView --> LayoutMgr
    
    style DocVC fill:#d4edda
    style TextView fill:#fff3cd
    style SplitVC fill:#e1f5ff
```

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.h:1-72](), [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:1-874](), [Beat iOS/User Interface Views/Editor/BeatEditorSplitView.swift:1-172]()

---

## Document Lifecycle

The iOS document lifecycle differs significantly from macOS due to UIKit's view controller and `UIDocument` patterns. The initialization sequence requires careful coordination between document loading and view presentation.

### Initialization Flow

```mermaid
sequenceDiagram
    participant Browser as DocumentBrowserVC
    participant Doc as iOSDocument
    participant DocVC as BeatDocumentVC
    participant TextV as BeatUITextView
    participant Parser as ContinuousFountainParser
    
    Browser->>Doc: Create/Open document
    Browser->>DocVC: Instantiate from storyboard
    DocVC->>DocVC: initWithCoder (set documentIsLoading=true)
    
    Note over DocVC: Before presenting
    DocVC->>Doc: loadDocumentWithCallback
    Doc->>Doc: openWithCompletionHandler
    Doc->>Parser: Parse rawText
    Doc->>DocVC: Callback
    
    Note over DocVC: viewDidLoad
    DocVC->>DocVC: setupEditorViews
    DocVC->>DocVC: createTextView
    DocVC->>TextV: Initialize with custom layout manager
    DocVC->>DocVC: setupDocument (formatting, preview, etc)
    
    Note over DocVC: viewDidAppear
    DocVC->>TextV: layoutIfNeeded
    DocVC->>TextV: firstResize
    DocVC->>TextV: resize
    DocVC->>DocVC: Set documentIsLoading=false
    DocVC->>DocVC: restoreCaret
```

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:60-280](), [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:126-224]()

### Key Lifecycle Methods

| Method | Phase | Purpose |
|--------|-------|---------|
| `initWithCoder:` | Pre-load | Sets `documentIsLoading` flag |
| `loadDocumentWithCallback:` | Pre-presentation | Opens `UIDocument`, parses text, formats buffer |
| `viewDidLoad` | View setup | Creates text view, embeds split view, initializes formatting |
| `setupEditorViews` | View setup | Configures split view references to text view and outline |
| `createTextView` | View setup | Creates `BeatUITextView` with custom layout manager |
| `setupDocument` | Post-load | Initializes revision tracking, review, preview controller |
| `viewDidAppear` | Display | Performs layout, restores caret position, sets loading complete |

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:60-343]()

The document loading uses a formatted text buffer approach where initial parsing happens before the text view is created, improving perceived performance:

```
loadDocumentWithCallback:
  ├─ Parse rawText into ContinuousFountainParser
  ├─ Create formattedTextBuffer (NSMutableAttributedString)
  ├─ Create temporary BeatEditorFormatting instance
  ├─ Format all lines (first-time formatting)
  └─ Callback when complete
```

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:252-280]()

---

## Editor View Hierarchy

The iOS editor uses a nested view controller architecture to support split view functionality on iPad while maintaining a simpler layout on iPhone.

### Split View Architecture

```mermaid
graph TB
    subgraph "Navigation Layer"
        NavCtrl["UINavigationController"]
    end
    
    subgraph "Document Controller Layer"
        DocVC["BeatDocumentViewController"]
        ContainerView["Container View<br/>(gmX-OC-j8U)"]
    end
    
    subgraph "Split View Layer (Embedded)"
        SplitVC["BeatEditorSplitViewController<br/>(UISplitViewController)"]
        
        subgraph "Primary Column (Sidebar)"
            SidebarNav["UINavigationController<br/>(auto-created)"]
            SidebarVC["BeatSidebarViewController<br/>(UITableViewController)"]
            OutlineView["BeatiOSOutlineView<br/>(UITableView)"]
        end
        
        subgraph "Secondary Column (Editor)"
            EditorNav["UINavigationController<br/>(auto-created)"]
            EditorVC["BeatEditorViewController"]
            ScrollView["BeatScrollView"]
            PageView["BeatPageView"]
            TextView["BeatUITextView"]
        end
    end
    
    NavCtrl --> DocVC
    DocVC --> ContainerView
    ContainerView --> SplitVC
    
    SplitVC --> SidebarNav
    SplitVC --> EditorNav
    
    SidebarNav --> SidebarVC
    SidebarVC --> OutlineView
    
    EditorNav --> EditorVC
    EditorVC --> ScrollView
    ScrollView --> PageView
    PageView --> TextView
    
    style SplitVC fill:#fff3cd
    style DocVC fill:#d4edda
```

**Sources:** [Beat iOS/User Interface Views/Editor/BeatEditorSplitView.swift:1-172](), [Beat iOS/User Interface Views/Storyboards/Base.lproj/Document.storyboard:1-300]()

### Split View Configuration

The `BeatEditorSplitViewController` manages the sidebar (outline) and editor columns with platform-specific behavior:

| Platform | Configuration | Behavior |
|----------|--------------|----------|
| **iPad** | `.displace` mode | Sidebar slides over editor, both visible simultaneously |
| **iPhone** | `.automatic` mode | Single column, swap between editor and outline |

**Display Mode Properties:**
- `preferredDisplayMode = .secondaryOnly` - Editor shown by default
- `presentsWithGesture = true` - Swipe gesture reveals sidebar
- `displayModeButtonVisibility = .never` - No system sidebar button
- `primaryBackgroundStyle = .sidebar` - Applies system sidebar styling

**Sources:** [Beat iOS/User Interface Views/Editor/BeatEditorSplitView.swift:47-78]()

---

## Text View System

`BeatUITextView` is the core editing component, wrapping `UITextView` with Beat-specific functionality and cross-platform compatibility.

### Text View Creation and Setup

Unlike typical `UITextView` usage, Beat requires custom layout manager initialization that cannot be done through Interface Builder:

```mermaid
graph LR
    subgraph "Creation Process"
        ClassFunc["BeatUITextView.createTextView()"]
        
        subgraph "Text System Setup"
            Storage["NSTextStorage"]
            LayoutMgr["BeatLayoutManager<br/>(custom)"]
            Container["NSTextContainer"]
        end
        
        TextView["BeatUITextView<br/>instance"]
    end
    
    subgraph "Container Views"
        PageView["BeatPageView"]
        ScrollView["BeatScrollView"]
    end
    
    subgraph "Delegates"
        EditorDelegate["BeatTextEditorDelegate"]
        TextDelegate["UITextViewDelegate"]
        InputDelegate["UITextInputDelegate"]
    end
    
    ClassFunc --> Storage
    ClassFunc --> LayoutMgr
    ClassFunc --> Container
    
    Storage --> LayoutMgr
    LayoutMgr --> Container
    Container --> TextView
    
    TextView --> PageView
    TextView --> ScrollView
    
    TextView --> EditorDelegate
    TextView --> TextDelegate
    TextView --> InputDelegate
    
    style LayoutMgr fill:#ffe1e1
    style TextView fill:#d4edda
```

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:92-122](), [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:86-114]()

The text view creation sequence:

```
BeatUITextView.createTextView(editorDelegate:frame:pageView:scrollView:)
  ├─ Create NSTextContainer
  ├─ Create BeatLayoutManager(delegate: editorDelegate)
  ├─ Create NSTextStorage
  ├─ Connect: layoutManager.addTextContainer(textContainer)
  ├─ Connect: textStorage.addLayoutManager(layoutManager)
  ├─ Set layoutManager.delegate = layoutManager (self-delegation)
  ├─ Initialize BeatUITextView(frame:textContainer:layoutManager:)
  ├─ Assign pageView and enclosingScrollView references
  ├─ Set all delegate properties (editorDelegate, delegate, inputDelegate)
  ├─ Call setupInputAssistant()
  └─ Call setup()
```

**Why Custom Initialization?** The `NSLayoutManager` cannot be replaced after initialization when using `init(coder:)`, forcing programmatic creation.

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:92-142]()

### Platform-Specific Layout Modes

Beat implements fundamentally different layout strategies for iPad and iPhone:

#### iPad Mode (Tablet)

```mermaid
graph TB
    subgraph "iPad View Hierarchy"
        SV["BeatScrollView<br/>(manual zoom control)"]
        PV["BeatPageView<br/>(fixed width container)"]
        TV["BeatUITextView<br/>(isScrollEnabled=false)"]
    end
    
    SV --> PV
    PV --> TV
    
    Note1["• Text view has fixed width<br/>• Scroll view handles panning/zooming<br/>• Page view provides visual paper boundary<br/>• Text container size fixed"]
    
    style PV fill:#fff3cd
```

- Text view `isScrollEnabled = false`
- External `BeatScrollView` handles all scrolling and zooming
- Page view wraps text view with shadow for "paper" appearance
- Fixed document width based on paper size (A4 or US Letter)
- Text container insets for top/bottom margins

#### iPhone Mode (Mobile)

```mermaid
graph TB
    TV["BeatUITextView<br/>(isScrollEnabled=true)"]
    
    Note2["• No external scroll view<br/>• Text view handles own scrolling<br/>• Dynamic width fills screen<br/>• Text container adapts to zoom"]
    
    style TV fill:#d4edda
```

- Text view `isScrollEnabled = true`
- No separate scroll view or page view
- Document width adjusts to fit screen width
- Text container width recalculated on zoom changes
- Keyboard management built into text view

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:238-266](), [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:269-292]()

### Document Width Calculation

```swift
@objc var documentWidth: CGFloat {
    var width = 0.0
    let padding = BeatUITextView.linePadding()
    
    if delegate.pageSize == .A4 {
        width = BeatFontManager.characterWidth * 60
    } else {
        width = BeatFontManager.characterWidth * 62
    }
    
    width += padding * 2
    
    // For iPhone, fit viewport to view
    if mobileMode {
        let availableWidth = self.frame.size.width * (1/self.zoomScale)
        width = min(availableWidth, width)
    }
    
    return width
}
```

**Line Padding:**
- iPad: 70.0 points
- iPhone: 30.0 points

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:269-292]()

---

## Input Assistant System

The input assistant is a custom toolbar that appears above the keyboard, providing autocomplete suggestions and editing shortcuts. This is iOS-specific functionality replacing the standard accessory view.

### Input Assistant Architecture

```mermaid
graph TB
    subgraph "Input Assistant Components"
        InputAssistant["InputAssistantView<br/>(UIToolbar)"]
        CollectionView["InputAssistantCollectionView<br/>(UICollectionView)"]
        
        subgraph "Data Providers"
            DataSource["InputAssistantViewDataSource<br/>(protocol)"]
            Autocomplete["AutocompletionDataSource<br/>(implementation)"]
            BeatAuto["BeatAutocomplete<br/>(BeatCore)"]
        end
        
        subgraph "Actions"
            LeadingActions["Leading Actions<br/>(mode selector + shortcuts)"]
            TrailingActions["Trailing Actions<br/>(undo/redo)"]
        end
    end
    
    subgraph "Modes"
        WritingMode["Writing Mode<br/>(suggestions visible)"]
        EditingMode["Editing Mode<br/>(navigation shortcuts)"]
    end
    
    InputAssistant --> CollectionView
    InputAssistant --> DataSource
    DataSource --> Autocomplete
    Autocomplete --> BeatAuto
    
    InputAssistant --> LeadingActions
    InputAssistant --> TrailingActions
    
    InputAssistant --> WritingMode
    InputAssistant --> EditingMode
    
    style InputAssistant fill:#fff3cd
    style Autocomplete fill:#d4edda
```

**Sources:** [Beat iOS/User Interface Views/Editor/Input Assistant/InputAssistantView.swift:1-430](), [Beat iOS/User Interface Views/Editor/BeatUITextView+Menus+Assistant.swift:1-700]()

### Input Assistant Modes

The input assistant supports two modes with different button configurations:

| Mode | Purpose | Leading Actions | Trailing Actions |
|------|---------|----------------|------------------|
| **Writing** | Content creation | Add Character, Quick Insert menu (Synopsis, Section, Scenes) | Input menu, Undo, Redo |
| **Editing** | Navigation & editing | Arrow keys (←→↑↓), Delete word (backward/forward), Delete line | Undo, Redo |

Mode switching is done via a chevron menu button that toggles between the two configurations.

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView+Menus+Assistant.swift:59-115]()

### Autocompletion System

The `AutocompletionDataSource` integrates with `BeatAutocomplete` from BeatCore to provide context-aware suggestions:

**Character Cues:**
- Shows all character names when line is empty
- Filters by partial input
- Offers extensions `(CONT'D)`, `(V.O.)`, `(O.S.)` when name is complete

**Scene Headings:**
- Suggests previously used scene headings
- Filters by prefix match

**Suggestion Display:**
- Horizontal scrolling collection view
- Only shown in Writing mode when `shouldShowSuggestions() == true`
- Full-width layout when visible (no leading/trailing actions shown)
- Hardware keyboard support: Tab/Shift+Tab to navigate, Enter to select

**Sources:** [Beat iOS/User Interface Views/Editor/Input Assistant/InputAssistantView.swift:58-123](), [Beat iOS/User Interface Views/Editor/BeatUITextView+Menus+Assistant.swift:11-53]()

### Input Assistant UI Configuration

The assistant's appearance adapts to keyboard appearance (light/dark):

```swift
internal var keyboardAppearance: UIKeyboardAppearance? = .default {
    didSet {
        switch keyboardAppearance {
        case .dark:
            self.tintColor = .white
            self.barTintColor = .black.withAlphaComponent(0.85)
        default:
            self.tintColor = .black
            self.barTintColor = .white.withAlphaComponent(0.85)
        }
    }
}
```

The assistant is attached to the text view by setting it as `inputAccessoryView`:

```swift
textInput.inputAccessoryView = self
textInput.inputAssistantItem.leadingBarButtonGroups = []
textInput.inputAssistantItem.trailingBarButtonGroups = []
```

This hides the default system accessory buttons and replaces them with Beat's custom UI.

**Sources:** [Beat iOS/User Interface Views/Editor/Input Assistant/InputAssistantView.swift:238-267]()

---

## Text Event Processing

Text event processing on iOS differs from macOS because changes are processed **after** they hit the text storage, rather than before. This requires different parsing strategies and careful handling of revision tracking.

### Text Storage Event Flow

```mermaid
sequenceDiagram
    participant User
    participant TextView as BeatUITextView
    participant Storage as NSTextStorage
    participant DocVC as BeatDocumentVC
    participant Parser as ContinuousFountainParser
    participant Formatting as BeatEditorFormatting
    
    User->>TextView: Type character
    TextView->>Storage: Modify text
    Storage->>DocVC: textStorage:didProcessEditing:
    
    Note over DocVC: Determine affected range
    DocVC->>DocVC: Register revision changes (if revisionMode)
    DocVC->>DocVC: Store lastEditedRange
    
    DocVC->>Parser: parseChangeInRange:withString:
    Parser->>Parser: Update line objects
    Parser->>Parser: Add changed indices
    
    Note over DocVC: Return from didProcessEditing
    
    DocVC->>DocVC: textViewDidChange:
    DocVC->>Formatting: formatChangedLines (async)
    DocVC->>DocVC: updateSelection
    DocVC->>TextView: resize
```

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController+TextEvents.m:32-171]()

### Edit Type Detection

The `textStorage:didProcessEditing:range:changeInLength:` method must determine what type of edit occurred from three parameters:

| Edit Type | `editedRange` | `delta` | `affectedRange` Calculation |
|-----------|---------------|---------|---------------------------|
| Single removal | length = 0 | < 0 (negative) | `NSMakeRange(location, abs(delta))` |
| Single addition | location, length | > 0 | `NSMakeRange(location, 0)` |
| Longer addition | location, length | > 1 | `NSMakeRange(location, length - abs(delta))` |
| Replacement | length > 0 | any | Adjusted by delta direction |

**Character Cue Special Case:** When adding text to a forced character cue (`characterInput == true`), the string is automatically uppercased:

```objc
if (affectedRange.length == 0 && self.currentLine == self.characterInputForLine && self.characterInput) {
    string = string.uppercaseString;
}
```

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController+TextEvents.m:33-99]()

### Revision Tracking in Edit Processing

Revision tracking must be registered **before** parsing, because the parser will modify line ranges:

```objc
if (self.revisionMode && self.lastChangedRange.location != NSNotFound) {
    [self.revisionTracking registerChangesInRange:NSMakeRange(editedRange.location, self.lastChangedRange.length) 
                                             delta:delta];
}
```

The `lastChangedRange` is set in `textView:shouldChangeTextInRange:replacementText:` **before** the edit occurs, providing the pre-edit context needed for revision tracking.

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController+TextEvents.m:46-50](), [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController+TextEvents.m:179-228]()

### Pre-Edit Event Handling

The `textView:shouldChangeTextInRange:replacementText:` method intercepts edits **before** they occur to implement special behaviors:

**Line Break Handling:**
- Add `(CONT'D)` after character cues (if `automaticContd` is enabled)
- Insert extra line breaks after scene headings (if configured)
- Move to next dialogue line instead of breaking parenthetical

**Parenthesis Matching:**
- Auto-close `(` with `)`
- Auto-close `[[` with `]]`
- Jump over already-typed closing parentheses

**Character Input:**
- Cancel character input mode if backspace on empty line
- Force uppercase in character cue mode

**Tab Key:**
- Blocked from insertion (returns `false`)
- Handled separately in `pressesBegan:` to trigger character cue or extension

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController+TextEvents.m:179-228]()

### Selection Change Handling

Selection changes trigger multiple update paths:

```mermaid
graph TB
    SelectionChange["textViewDidChangeSelection:"]
    
    CheckCharInput["Check characterInputForLine<br/>validity"]
    CancelInput["cancelCharacterInput<br/>(if moved away)"]
    
    CheckFloating["Check floatingCursor<br/>(trackpad mode)"]
    
    EndSelection["textViewDidEndSelection:<br/>selectedRange:"]
    
    UpdateSel["updateSelection"]
    
    subgraph "Update Targets"
        OutlineView["Update outline view<br/>selection"]
        InputAssist["Update input assistant<br/>suggestions"]
        Plugins["Update plugin selection"]
        Review["Show/hide review popover"]
        SaveCaret["Save caret position<br/>to document settings"]
    end
    
    SelectionChange --> CheckCharInput
    CheckCharInput --> CancelInput
    SelectionChange --> CheckFloating
    CheckFloating -->|Not floating cursor| EndSelection
    
    EndSelection --> UpdateSel
    UpdateSel --> OutlineView
    UpdateSel --> InputAssist
    UpdateSel --> Plugins
    UpdateSel --> Review
    UpdateSel --> SaveCaret
    
    style EndSelection fill:#fff3cd
    style UpdateSel fill:#d4edda
```

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController+TextEvents.m:102-148]()

---

## Layout and Sizing System

The iOS editor requires complex layout calculations to achieve a "paper-like" editing experience, especially on iPad where the text view is wrapped in a zoomable scroll view.

### iPad Layout Architecture

```mermaid
graph TB
    subgraph "View Hierarchy"
        SV["BeatScrollView<br/>(zoomable, contentSize)"]
        PV["BeatPageView<br/>(shadow, centered)"]
        TV["BeatUITextView<br/>(fixed width, scroll disabled)"]
    end
    
    subgraph "Layout Responsibilities"
        SV_R["BeatScrollView<br/>• contentSize = text height + insets<br/>• zoom scale management<br/>• centering page view"]
        PV_R["BeatPageView<br/>• frame.width = docWidth * zoom<br/>• frame.height = contentSize.height<br/>• frame.origin.x centered<br/>• shadow rendering"]
        TV_R["BeatUITextView<br/>• frame.width = documentWidth<br/>• frame.height = content height<br/>• textContainer.size fixed<br/>• textContainerInset for margins"]
    end
    
    SV --> PV
    PV --> TV
    
    SV_R -.relates to.-> SV
    PV_R -.relates to.-> PV
    TV_R -.relates to.-> TV
    
    style TV fill:#d4edda
    style PV fill:#fff3cd
```

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView+Layout.swift:1-191]()

### Resize Sequence

When text content changes, multiple resize operations occur in sequence:

```
textViewDidChange:
  └─> resize()
       ├─> resizeScrollViewContent()
       │    ├─ Calculate last glyph position
       │    ├─ Get last line fragment rect
       │    ├─ Calculate content height + insets
       │    ├─ Apply zoom factor
       │    └─ Set enclosingScrollView.contentSize
       │
       ├─> Calculate page view height
       ├─> Ensure minimum height (screen height)
       ├─> Center page view horizontally
       ├─> Calculate scaled dimensions
       │    ├─ width = zoom * (documentWidth + insets)
       │    ├─ height = contentSize.height
       │    └─ Apply to pageView.frame
       │
       └─> Update text view frame (if needed)
            ├─ origin.x = 0
            ├─ width = documentWidth
            └─ height = content height
```

**Precision Handling:** Frame updates use `preciseRound()` to avoid unnecessary layout thrashing from floating-point rounding errors.

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView+Layout.swift:41-93]()

### Content Height Calculation

The scroll view content height is calculated from the layout manager's glyph layout:

```swift
var lastGlyphIndex = layoutManager.numberOfGlyphs - 1
if (lastGlyphIndex < 0) { lastGlyphIndex = 0 }

var lastLineRect = layoutManager.lineFragmentRect(forGlyphAt: lastGlyphIndex, 
                                                   effectiveRange: nil)

var lastLineY = lastLineRect.maxY
if lastLineRect.origin.y <= 0.0 {
    lastLineRect = layoutManager.extraLineFragmentRect
    lastLineY = abs(lastLineRect.maxY)
}

let factor = enclosingScrollView.zoomScale
let contentSize = CGSize(width: self.documentWidth, height: lastLineY)

var scrollSize = CGSize(width: (contentSize.width + inset.left + inset.right) * factor,
                        height: (contentSize.height + inset.top + inset.bottom) * factor)

if scrollSize.height * factor < enclosingScrollView.frame.height {
    scrollSize.height = enclosingScrollView.frame.height - ((inset.top - inset.bottom) * factor)
}
```

**Extra Line Fragment:** If the last glyph has an invalid rect, the `extraLineFragmentRect` (the empty rect after a trailing newline) is used instead.

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView+Layout.swift:115-151]()

### Mobile Resize Strategy

iPhone layout is fundamentally simpler because the text view handles its own scrolling:

```swift
func mobileViewResize() {
    let documentWidth = self.documentWidth
    self.textContainer.size.width = documentWidth
    
    let factor = 1 / self.zoomScale
    let scaledFrame = self.frame.width * factor
    
    var insets = self.insets
    
    if (documentWidth < scaledFrame) {
        insets.left = ((self.frame.size.width - documentWidth - BeatUITextView.linePadding() * 2) / 2) * factor
    }
    
    self.textContainerInset = insets
}
```

The mobile resize:
1. Sets text container width to current `documentWidth` (which adapts to frame)
2. Calculates horizontal centering if document is narrower than screen
3. Updates text container insets for centering

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView+Layout.swift:174-189]()

---

## Caret and Selection Behavior

### Custom Caret Rendering

iOS draws the caret to fill the entire line fragment rect by default. Beat overrides this to create a caret that respects paragraph spacing:

```swift
override func caretRect(for position: UITextPosition) -> CGRect {
    var rect = super.caretRect(for: position)
    let offset = offset(from: beginningOfDocument, to: position)
    
    guard let text = self.attributedText,
          offset < text.length,
          let line = self.editorDelegate?.parser.line(at: offset)
    else { return rect }

    let attrs = text.attributes(at: line.position, effectiveRange: nil)
    
    if let pStyle = attrs[.paragraphStyle] as? NSParagraphStyle {
        let caretHeight = pStyle.maximumLineHeight * 1.1
        let yOffset = caretHeight - pStyle.maximumLineHeight
        
        rect.origin.y += pStyle.paragraphSpacingBefore + (yOffset / 2)
        rect.size.height = caretHeight
    }
    
    return rect
}
```

The caret is made 10% taller than the line height and positioned to account for paragraph spacing, creating visual consistency with the text layout.

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:308-333]()

### Caret Position Restoration

The document controller saves and restores caret position across sessions:

```objc
- (void)restoreCaret {
    NSInteger position = [self.documentSettings getInt:DocSettingCaretPosition];
    if (position < self.text.length) {
        [self.textView setSelectedRange:NSMakeRange(position, 0)];
        [self.textView scrollRangeToVisible:self.textView.selectedRange];
    }
}
```

Called in `viewDidAppear:` after all layout is complete. The position is saved to document settings whenever selection changes.

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController+TextEvents.m:14-21](), [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController+TextEvents.m:147]()

---

## Scrolling and Range Visibility

### Scroll to Range Implementation

The text view provides custom scrolling that accounts for iPad's external scroll view and proper keyboard avoidance:

```swift
func scroll(to range: NSRange, animated: Bool = true) {
    if mobileMode {
        super.scrollRangeToVisible(range)
        return
    }
    guard let enclosingScrollView else { return }
    
    let bounds = enclosingScrollView.bounds
    let visible = CGRectMake(bounds.origin.x, bounds.origin.y, bounds.width,
                             bounds.height - enclosingScrollView.adjustedContentInset.bottom 
                                           - enclosingScrollView.contentInset.bottom)
    
    var selectionRect = self.rectForRange(range: self.selectedRange)
    if selectionRect.size.width < 1.0 { selectionRect.size.width += 1.0 }
    
    selectionRect.origin.y += self.textContainerInset.top
    
    let scaledRect = convert(selectionRect, to: enclosingScrollView)
    
    if CGRectIntersection(scaledRect, visible).height < 16.0 {
        enclosingScrollView.safelyScrollRectToVisible(scaledRect, animated: animated)
    }
}
```

**Key Features:**
- Calculates actual visible rect accounting for keyboard insets
- Converts selection rect to scroll view coordinates
- Only scrolls if selection is not already visible (< 16 points overlap)
- Uses `safelyScrollRectToVisible` to prevent scrolling past content bounds

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:342-372]()

---

## Outline View Integration

The outline view displays the screenplay's structure in the sidebar, allowing navigation between scenes.

### Outline View Architecture

```mermaid
graph TB
    subgraph "Outline View System"
        OutlineView["BeatiOSOutlineView<br/>(UITableView)"]
        DataSource["BeatOutlineDataSource<br/>(UITableViewDataSource)"]
        
        subgraph "Data Flow"
            Parser["Parser.outline<br/>(OutlineScene array)"]
            OutlineItem["OutlineViewItem<br/>(attributed string)"]
        end
        
        subgraph "Display Components"
            Cell["BeatOutlineViewCell<br/>(UITableViewCell)"]
            Label["UILabel<br/>(attributed text)"]
        end
    end
    
    subgraph "Editor Integration"
        EditorDelegate["BeatEditorDelegate"]
        DocVC["BeatDocumentVC"]
        TextView["BeatUITextView"]
    end
    
    OutlineView --> DataSource
    DataSource --> Parser
    Parser --> OutlineItem
    OutlineItem --> Cell
    Cell --> Label
    
    OutlineView --> EditorDelegate
    EditorDelegate --> DocVC
    DocVC --> TextView
    
    style OutlineView fill:#fff3cd
    style DataSource fill:#d4edda
```

**Sources:** [Beat iOS/User Interface Views/Outline View/BeatiOSOutlineView.swift:1-287](), [Beat iOS/User Interface Views/Outline View/BeatOutlineDataSource.swift:1-168]()

### Outline View Lifecycle

The outline view uses a lazy loading pattern to avoid unnecessary updates when not visible:

| Event | Action | Condition |
|-------|--------|-----------|
| `reload(with:)` | Called by editor when outline changes | Only if `visible()` returns true |
| `reloadInBackground` | Full reload | Only if `visible() || aboutToShow` |
| `selectCurrentScene` | Highlight current scene | When selection changes in editor |
| `didMove(toSceneIndex:)` | Highlight scene at index | When editor scrolls to new scene |

**Visibility Check:**
```swift
func visible() -> Bool {
    guard let delegate = self.editorDelegate else { return false }
    return delegate.sidebarVisible()
}
```

**Sources:** [Beat iOS/User Interface Views/Outline View/BeatiOSOutlineView.swift:85-140]()

### Scene Selection and Scrolling

When a scene is tapped in the outline view:

```swift
func tableView(_ tableView: UITableView, didSelectRowAt indexPath: IndexPath) {
    guard let editorDelegate = self.editorDelegate else { return }
    
    let i = indexPath.row
    
    guard i < editorDelegate.parser.outline.count,
          i != NSNotFound,
          let scene = editorDelegate.parser.outline[i] as? OutlineScene 
    else { return }
    
    editorDelegate.scroll(to: scene.line)
    
    // On iPhone, dismiss outline view after selection
    if UIDevice.current.userInterfaceIdiom == .phone {
        editorDelegate.toggleSidebar(self)
    }
}
```

iPhone automatically dismisses the outline view after selecting a scene, while iPad keeps both views visible.

**Sources:** [Beat iOS/User Interface Views/Outline View/BeatiOSOutlineView.swift:145-161]()

### Outline View Cell Rendering

Cells use `OutlineViewItem.withScene()` to generate attributed strings with proper styling:

```swift
let string = OutlineViewItem.withScene(
    scene,
    currentScene: OutlineScene(),
    sceneNumber: BeatUserDefaults().getBool(BeatSettingShowSceneNumbersInOutline),
    synopsis: BeatUserDefaults().getBool(BeatSettingShowSynopsisInOutline),
    notes: BeatUserDefaults().getBool(BeatSettingShowNotesInOutline),
    markers: BeatUserDefaults().getBool(BeatSettingShowMarkersInOutline),
    isDark: dark
)

cell.textLabel?.attributedText = string
```

The method automatically handles:
- Scene indentation based on outline depth
- Scene numbering display
- Synopsis line display
- Note display
- Marker color indicators
- Dark/light mode color adaptation

**Sources:** [Beat iOS/User Interface Views/Outline View/BeatOutlineDataSource.swift:26-46]()

---

## Platform-Specific Adaptations

### iPhone vs iPad Differences

| Feature | iPhone | iPad |
|---------|--------|------|
| **Text View Scrolling** | Built-in (`isScrollEnabled = true`) | External scroll view |
| **Page View** | None | `BeatPageView` with shadow |
| **Sidebar** | Modal overlay | Persistent split view |
| **Input Assistant** | Full keyboard width | Full keyboard width |
| **Document Width** | Adaptive to screen | Fixed based on paper size |
| **Zoom** | Disabled (pinch blocked) | Full zoom support (1.0-2.0x) |
| **Line Padding** | 30 points | 70 points |
| **Navigation** | Single column | Split view columns |

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:238-266]()

### Keyboard Management

**iPad:** Keyboard appearance is handled by `inputAccessoryView` (the input assistant toolbar) and system keyboard management.

**iPhone:** Uses custom `KeyboardManager` to track keyboard show/hide events and adjust content insets:

```swift
func keyboardWillShow(with size: CGSize, animationTime: Double) {
    let animator = UIViewPropertyAnimator(duration: animationTime, curve: .easeInOut) {
        self.contentInset.bottom = self.keyboardLayoutGuide.layoutFrame.height + self.insets.bottom
    }
    animator.startAnimation()
    
    self.editorDelegate?.dismissKeyboardButton?.isHidden = false
    self.editorDelegate?.screenplayButton?.isHidden = true
}

func keyboardWillHide() {
    self.contentInset.bottom = self.insets.bottom
    self.editorDelegate?.dismissKeyboardButton?.isHidden = true
    self.editorDelegate?.screenplayButton?.isHidden = false
}
```

The dismiss keyboard button replaces the screenplay button when keyboard is visible on iPhone.

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:674-697]()

### Touch Event Handling

Text view overrides touch methods to ensure proper coordinate system in iPad mode:

```swift
override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) {
    if !mobileMode {
        for touch in touches {
            touch.location(in: self.enclosingScrollView)
        }
    }
    super.touchesBegan(touches, with: event)
}
```

This coordinate conversion is necessary because the text view is wrapped inside a zoomable scroll view, and touch coordinates need to be relative to the scroll view for proper hit testing.

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:456-496]()

---

## Memory Management and Cleanup

### Document Unloading

When a document is closed, `unloadViews` performs comprehensive cleanup:

```objc
- (void)unloadViews {
    [NSNotificationCenter.defaultCenter removeObserver:self];
    [NSNotificationCenter.defaultCenter removeObserver:self.textView];
    
    // Unload all plugins
    for (id<BeatPluginContainer> container in self.registeredPluginContainers) {
        [container unload];
    }
    [self.registeredPluginContainers removeAllObjects];
    
    // Clear core components
    self.review = nil;
    self.revisionTracking = nil;
    self.tagging = nil;
    
    [self forgetStyles];
    [self.pluginAgent unloadPlugins];
    
    // Clear navigation items
    self.navigationItem.titleMenuProvider = nil;
    self.navigationItem.rightBarButtonItems = nil;
    self.navigationItem.leftBarButtonItem = nil;
    
    [self.userActivity invalidate];
    
    // Clear registered views and observers
    [self.registeredViews removeAllObjects];
    [self.registeredOutlineViews removeAllObjects];
    [self.registeredSelectionObservers removeAllObjects];
    
    // Clear component references
    self.formatting = nil;
    self.runningPlugins = nil;
    self.parser = nil;
    self.outlineView = nil;
    self.contentBuffer = nil;
    self.documentBrowser = nil;
    self.formattingActions = nil;
    self.textActions = nil;
    self.autocomplete = nil;
    
    [self.textView unload];
    
    [self.previewView clear];
    [self.previewView removeFromParentViewController];
    self.previewView = nil;
    
    [self removeChildren];
    self.editorSplitView = nil;
    
    // Clear attributed text to release line references
    self.formattedTextBuffer = NSMutableAttributedString.new;
    self.attrTextCache = NSMutableAttributedString.new;
    
    self.document = nil;
}
```

**Critical:** The formatted text buffers must be cleared to release any retained `Line` object references, preventing memory leaks.

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:364-415]()

### Text View Unloading

The text view has its own unload sequence:

```swift
@objc func unload() {
    self.resignFirstResponder()
    
    NotificationCenter.default.removeObserver(self)
    self.gestureRecognizers?.removeAll()
    
    self.mobileKeyboardManager = nil
    self.pageView = nil
    
    self.assistantView?.dataSource = nil
    self.assistantView?.dSource = nil
    self.assistantView?.detach(from: self)
    self.assistantView = nil
    
    self.inputAccessoryView = nil
    self.inputView = nil
    self.reloadInputViews()
}
```

This releases the input assistant, keyboard manager, and view references.

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:146-164]()

---

## Document Controller Delegation

The document controller implements multiple delegate protocols to coordinate between subsystems:

### Protocol Conformance

```mermaid
graph TB
    DocVC["BeatDocumentViewController"]
    
    subgraph "Inherited Protocols"
        BaseProto["BeatEditorDelegate<br/>(from BeatDocumentBaseController)"]
    end
    
    subgraph "iOS-Specific Protocols"
        ParserDelegate["ContinuousFountainParserDelegate"]
        PluginDelegate["BeatPluginDelegate"]
        PreviewDelegate["BeatPreviewManagerDelegate"]
        iOSDocDelegate["iOSDocumentDelegate"]
        StorageDelegate["NSTextStorageDelegate"]
        TextIODelegate["BeatTextIODelegate"]
        ExportDelegate["BeatExportSettingDelegate"]
        TextEditorDelegate["BeatTextEditorDelegate"]
        RenameDelegate["UINavigationItemRenameDelegate"]
        InputDelegate["UITextInputDelegate"]
    end
    
    DocVC --> BaseProto
    DocVC --> ParserDelegate
    DocVC --> PluginDelegate
    DocVC --> PreviewDelegate
    DocVC --> iOSDocDelegate
    DocVC --> StorageDelegate
    DocVC --> TextIODelegate
    DocVC --> ExportDelegate
    DocVC --> TextEditorDelegate
    DocVC --> RenameDelegate
    DocVC --> InputDelegate
    
    style DocVC fill:#d4edda
```

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:20-21]()

### Key Delegate Responsibilities

| Protocol | Key Methods | Purpose |
|----------|-------------|---------|
| `BeatEditorDelegate` | `text`, `selectedRange`, `parser`, `currentLine`, etc. | Core editor state access |
| `ContinuousFountainParserDelegate` | Automatic parsing callbacks | Line type changes, outline updates |
| `NSTextStorageDelegate` | `textStorage:didProcessEditing:` | Process text changes after they occur |
| `BeatTextEditorDelegate` | `textViewDidEndSelection:` | Handle selection changes with context |
| `UITextInputDelegate` | `textWillChange:`, `selectionWillChange:` | Pre-change notifications |
| `UINavigationItemRenameDelegate` | `navigationItem:didEndRenamingWithTitle:` | Handle document rename in title bar |

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.h:21](), [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:20-33]()

---

## Integration with BeatCore Framework

The document controller bridges iOS-specific UI to cross-platform core functionality:

```mermaid
graph LR
    subgraph "iOS Layer"
        DocVC["BeatDocumentViewController"]
        TextView["BeatUITextView"]
    end
    
    subgraph "BeatCore Framework"
        BaseController["BeatDocumentBaseController"]
        Parser["ContinuousFountainParser"]
        Formatting["BeatEditorFormatting"]
        LayoutMgr["BeatLayoutManager"]
        TextIO["BeatTextIO"]
        Revisions["BeatRevisions"]
        Review["BeatReview"]
        FormattingActions["BeatEditorFormattingActions"]
    end
    
    subgraph "BeatParsing Framework"
        Line["Line objects"]
        OutlineScene["OutlineScene hierarchy"]
        DocumentSettings["BeatDocumentSettings"]
    end
    
    DocVC --> BaseController
    TextView --> LayoutMgr
    
    BaseController --> Parser
    BaseController --> Formatting
    DocVC --> TextIO
    DocVC --> Revisions
    DocVC --> Review
    DocVC --> FormattingActions
    
    Parser --> Line
    Parser --> OutlineScene
    BaseController --> DocumentSettings
    
    style DocVC fill:#d4edda
    style TextView fill:#fff3cd
```

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:1-874]()

### Cross-Platform Compatibility Properties

The document controller provides platform-specific implementations of `BeatEditorDelegate` properties:

```objc
- (BXTextView*)getTextView { return self.textView; }
- (CGFloat)editorLineHeight { return self.editorStyles.page.lineHeight; }
- (UIKeyModifierFlags)inputModifierFlags { return self.textView.modifierFlags; }
- (BXWindow*)documentWindow { return self.view.window; }
- (NSUndoManager*)undoManager { return self.textView.undoManager; }
```

These allow shared BeatCore code to work identically on both platforms despite underlying UIKit/AppKit differences.

**Sources:** [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:434-441](), [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:69-123]()

---

# Page: Input Assistant and iOS-Specific UI

# Input Assistant and iOS-Specific UI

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

</details>



This page documents the iOS-specific user interface components and adaptations in Beat, with emphasis on the **Input Assistant**—a customizable toolbar above the software keyboard that provides autocomplete suggestions and quick actions. It also covers mobile-specific behaviors such as keyboard management, touch handling, hardware keyboard support, and layout adaptations for iPhone vs. iPad.

For information about the base text editor functionality shared across platforms, see [BeatLayoutManager](#3.2) and [Text Formatting System](#3.3). For general document view controller architecture, see [BeatDocumentViewController and Editor](#7.2).

---

## Input Assistant Architecture

The Input Assistant is a `UIToolbar` positioned as the `inputAccessoryView` of the text view, appearing above the software keyboard. It displays either:
- **Autocomplete suggestions** (character names or scene headings) in a horizontally scrolling collection view
- **Action buttons** for formatting, navigation, and editing operations

The system operates in two modes:
- **Writing mode**: Shows autocomplete suggestions when available, otherwise displays writing-focused action buttons (add character cue, add sections, etc.)
- **Editing mode**: Displays navigation and editing buttons (arrows, delete word, etc.)

### Core Components

```mermaid
graph TB
    subgraph "Input Assistant System"
        IAV[InputAssistantView<br/>UIToolbar subclass]
        IACV[InputAssistantCollectionView<br/>Displays suggestions]
        ADS[AutocompletionDataSource<br/>Character/heading data]
        IAA[InputAssistantAction<br/>Button definitions]
    end
    
    subgraph "Text View Integration"
        BUITV[BeatUITextView]
        IAVDelegate[InputAssistantViewDelegate]
        Keyboard[Software Keyboard]
    end
    
    subgraph "Data Sources"
        AC[BeatAutocomplete<br/>Collects names/headings]
        Parser[ContinuousFountainParser<br/>Document structure]
    end
    
    BUITV -->|inputAccessoryView| IAV
    IAV -->|contains| IACV
    IAV -->|data from| ADS
    ADS -->|uses| AC
    AC -->|queries| Parser
    
    BUITV -.implements.-> IAVDelegate
    IAV -->|delegates to| IAVDelegate
    
    IAV -->|positioned above| Keyboard
    
    IAV -->|leadingActions<br/>trailingActions| IAA
    
    style IAV fill:#d4edda
    style BUITV fill:#fff3cd
    style ADS fill:#e1f5ff
```

**Sources:** [Beat iOS/User Interface Views/Editor/Input Assistant/InputAssistantView.swift:1-430](), [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:1-707]()

---

## InputAssistantView Implementation

The `InputAssistantView` class extends `UIToolbar` to provide a custom input accessory view with dynamic content.

### Initialization and Attachment

The assistant is created during text view setup and attached as the input accessory view:

[Beat iOS/User Interface Views/Editor/BeatUITextView.swift:183-194]()

```mermaid
sequenceDiagram
    participant TV as BeatUITextView
    participant IAV as InputAssistantView
    participant ADS as AutocompletionDataSource
    participant UIKit as UIKit
    
    TV->>IAV: init(editorDelegate, delegate)
    IAV->>ADS: create AutocompletionDataSource
    IAV->>IAV: setupSuggestionsView()
    IAV->>IAV: updateToolbarItems()
    
    TV->>IAV: attach(to: textView)
    IAV->>TV: textInput.inputAccessoryView = self
    IAV->>TV: hide default input assistant items
    IAV->>TV: observe keyboardAppearance
    
    Note over TV,UIKit: When keyboard appears
    UIKit->>IAV: display above keyboard
```

**Sources:** [Beat iOS/User Interface Views/Editor/Input Assistant/InputAssistantView.swift:181-267](), [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:183-194]()

### Modes and Dynamic Content

The assistant switches between **writing mode** and **editing mode** based on user preference:

| Mode | Purpose | Content When Suggestions Available | Content When No Suggestions |
|------|---------|-----------------------------------|----------------------------|
| **Writing** | Screenplay composition | Autocomplete suggestions (full width) | Action buttons (add cue, sections, etc.) |
| **Editing** | Text navigation/editing | *(same as no suggestions)* | Navigation arrows, delete word, etc. |

The mode affects which button sets are displayed and whether suggestions override action buttons:

[Beat iOS/User Interface Views/Editor/BeatUITextView.swift:60-65]()

Mode selection is available through a menu on the toolbar:

[Beat iOS/User Interface Views/Editor/BeatUITextView+Menus+Assistant.swift:99-105]()

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView+Menus+Assistant.swift:58-115](), [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:60-65]()

---

## Autocomplete Data Source

The `AutocompletionDataSource` class conforms to `InputAssistantViewDataSource` and provides character names or scene headings based on the current line type.

### Data Collection and Caching

```mermaid
graph LR
    subgraph "Data Flow"
        CL[Current Line]
        LT{Line Type?}
        CollectC[Collect Character Names]
        CollectH[Collect Headings]
        PR[Partial Results]
        Display[Display in Collection View]
    end
    
    subgraph "BeatAutocomplete"
        CharNames[characterNames array]
        Headings[Scene headings list]
    end
    
    CL --> LT
    LT -->|isAnyCharacter| CollectC
    LT -->|heading/other| CollectH
    
    CollectC --> CharNames
    CollectH --> Headings
    
    CharNames --> PR
    Headings --> PR
    
    PR -->|Filter by partial word| Display
    
    style PR fill:#d4edda
    style LT fill:#fff3cd
```

The data source monitors line changes and refreshes results accordingly:

[Beat iOS/User Interface Views/Editor/Input Assistant/InputAssistantView.swift:78-119]()

**Special behavior for character cues:**
- If the line is empty, show all character names
- If a single match exists and equals the current line, show extensions: `(CONT'D)`, `(V.O.)`, `(O.S.)`
- Results update as the user types

**Sources:** [Beat iOS/User Interface Views/Editor/Input Assistant/InputAssistantView.swift:58-123]()

---

## Input Assistant Action Buttons

Actions are defined as `InputAssistantAction` structs containing an image, title, target, selector, and optional menu:

[Beat iOS/User Interface Views/Editor/Input Assistant/InputAssistantView.swift:18-33]()

### Button Configuration by Mode

Buttons are configured in the text view extension and vary by mode:

**Writing Mode Buttons:**
- Add character cue (bubble icon)
- Plus menu with: Synopsis, Section, Exterior Scene, Interior Scene
- Additional trailing buttons: Input menu (formatting/macros), Undo, Redo

**Editing Mode Buttons:**
- Navigation: Left, Right, Up, Down arrows
- Deletion: Delete word backward, Delete word forward, Delete line
- Trailing buttons: Undo, Redo

The mode selector itself is a menu button showing current mode:

[Beat iOS/User Interface Views/Editor/BeatUITextView+Menus+Assistant.swift:99-106]()

**Complete button setup:**

[Beat iOS/User Interface Views/Editor/BeatUITextView+Menus+Assistant.swift:59-115]()

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView+Menus+Assistant.swift:58-115]()

---

## Hardware Keyboard Support

Beat iOS provides extensive hardware keyboard support, including keyboard shortcuts and special key handling. The assistant toolbar integrates with hardware keyboard events to enable keyboard navigation through suggestions.

### Tab and Arrow Key Handling

When hardware keyboard is connected, users can navigate autocomplete suggestions using Tab/Shift-Tab and select with Return:

```mermaid
sequenceDiagram
    participant HW as Hardware Keyboard
    participant TV as BeatUITextView
    participant IAV as InputAssistantView
    participant IACV as InputAssistantCollectionView
    
    Note over HW,IACV: User presses Tab with suggestions visible
    HW->>TV: pressesBegan (Tab key)
    TV->>IAV: check numberOfSuggestions
    alt suggestions available
        TV->>IAV: highlightNextSuggestion()
        IAV->>IACV: highlightNext()
        IACV->>IACV: update highlighted cell
        Note over TV: prevent super.pressesBegan
    end
    
    Note over HW,IACV: User presses Return
    HW->>TV: pressesBegan (Return key)
    TV->>IAV: check highlightedSuggestion >= 0
    TV->>IAV: selectHighlightedItem()
    IAV->>IAV: selectItem(at: index)
    IAV->>TV: delegate.didSelectSuggestion()
```

Key handling logic:

[Beat iOS/User Interface Views/Editor/BeatUITextView.swift:564-606]()

When Tab is pressed without suggestions, it triggers character input or adds parentheses for dialogue:

[Beat iOS/User Interface Views/Editor/BeatUITextView.swift:623-634]()

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:564-640]()

### Key Commands (Shortcuts)

Key commands are registered in separate extensions for organizational clarity:

- **BeatUITextView+KeyCommands.swift**: Text view shortcuts (formatting, navigation)
- **BeatDocumentViewController+KeyCommands.swift**: Document-level shortcuts (preview, sidebar)

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView+KeyCommands.swift](), [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController+KeyCommands.swift]()

---

## Keyboard Management

The iOS keyboard affects content layout and requires special handling to prevent content being obscured.

### KeyboardManager

For phones, a dedicated `KeyboardManager` handles keyboard show/hide events and adjusts content insets:

```mermaid
graph TB
    subgraph "Keyboard Lifecycle"
        KWS[Keyboard Will Show]
        KDS[Keyboard Did Show]
        KWH[Keyboard Will Hide]
    end
    
    subgraph "KeyboardManager"
        KM[KeyboardManager<br/>Delegate Pattern]
    end
    
    subgraph "BeatUITextView Adjustments"
        ACI[Adjust contentInset.bottom]
        BTN[Show/Hide Dismiss Button]
        SCR[Scroll to Selection]
    end
    
    KWS -->|notifies| KM
    KM -->|keyboardWillShow| ACI
    ACI -->|with keyboard height| BTN
    
    KDS -->|notifies| KM
    KM -->|keyboardDidShow| SCR
    
    KWH -->|notifies| KM
    KM -->|keyboardWillHide| ACI
    ACI -->|reset inset| BTN
    
    style KM fill:#d4edda
    style ACI fill:#fff3cd
```

Implementation in text view:

[Beat iOS/User Interface Views/Editor/BeatUITextView.swift:674-697]()

On iPad, keyboard adjustments are handled automatically via `keyboardLayoutGuide`.

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:245-256](), [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:674-697]()

---

## Touch and Gesture Handling

### Touch Event Processing

Touch events must be translated to the coordinate system of the enclosing scroll view on iPad (where the text view is wrapped in a custom scroll view):

[Beat iOS/User Interface Views/Editor/BeatUITextView.swift:456-492]()

### Floating Cursor Tracking

iOS text views support a "floating cursor" activated by long-pressing the space bar or using 3D Touch/Haptic Touch. Beat tracks this to detect when selection actually changed:

[Beat iOS/User Interface Views/Editor/BeatUITextView.swift:498-513]()

This prevents spurious selection change events while the floating cursor is active.

### Gesture Recognizers

On phones, pinch-to-zoom is explicitly disabled:

[Beat iOS/User Interface Views/Editor/BeatUITextView.swift:662-668]()

On tablets, zooming is handled by the enclosing `BeatScrollView`.

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:452-514](), [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:662-668]()

---

## Mobile-Specific Layout Adaptations

Beat iOS uses different layout strategies for phones vs. tablets:

| Device | Text View Mode | Scroll Handling | Document Width |
|--------|---------------|-----------------|----------------|
| **iPhone** | Single text view with built-in scrolling | `isScrollEnabled = true` | Fits viewport, scales with zoom |
| **iPad** | Text view inside custom scroll view | `isScrollEnabled = false` | Fixed width (62/60 characters), zoom-independent |

### Phone Layout

On phones, the text view replaces the scroll view entirely and uses its own scrolling:

[Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:96-108]()

Font scaling is applied for better readability:

[Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:290-298]()

Scaling is stored in user defaults as `BeatSettingPhoneFontSize`.

### Tablet Layout

On tablets, the text view is wrapped in a `BeatScrollView` (which itself is inside a `BeatPageView`). The page view provides a paper-like appearance with drop shadow:

[Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:96-108]()

Document width calculation ensures proper character width:

[Beat iOS/User Interface Views/Editor/BeatUITextView.swift:271-292]()

Resizing logic ensures the page view and scroll view content size stay synchronized:

[Beat iOS/User Interface Views/Editor/BeatUITextView+Layout.swift:41-93]()

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:245-266](), [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:271-292](), [Beat iOS/User Interface Views/Editor/BeatUITextView+Layout.swift:11-151]()

---

## Split View Navigation (iPad)

On iPad, the app uses a `UISplitViewController` to display the outline sidebar alongside the editor. On iPhone, the sidebar is presented modally.

### BeatEditorSplitViewController

```mermaid
graph TB
    subgraph "Document View Controller"
        DVC[BeatDocumentViewController]
    end
    
    subgraph "BeatEditorSplitViewController"
        Primary[Primary Column<br/>BeatSidebarViewController]
        Secondary[Secondary Column<br/>BeatEditorViewController]
    end
    
    subgraph "Sidebar Content"
        Outline[BeatiOSOutlineView<br/>UITableView]
    end
    
    subgraph "Editor Content"
        ScrollV[BeatScrollView]
        PageV[BeatPageView]
        TextView[BeatUITextView]
    end
    
    DVC -->|embeds| Primary
    DVC -->|embeds| Secondary
    
    Primary -->|contains| Outline
    Secondary -->|contains| ScrollV
    ScrollV -->|contains| PageV
    PageV -->|contains| TextView
    
    style Primary fill:#e1f5ff
    style Secondary fill:#d4edda
```

The split view is embedded via storyboard segue:

[Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:148-164]()

Setup establishes connections between the split view, editor delegate, and outline view:

[Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:74-83]()

### Display Modes

The split view uses different display modes based on device and user action:

- **iPad Default**: `UISplitViewControllerDisplayModeSecondaryOnly` (sidebar hidden, editor full-width)
- **iPad Sidebar Shown**: `UISplitViewControllerDisplayModeTwoBesideSecondary` (sidebar visible alongside editor)
- **iPhone**: `UISplitViewControllerDisplayModePrimaryOnly` or `SecondaryOnly` (one column at a time, toggled modally)

Toggle sidebar implementation:

[Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:517-543]()

**Sources:** [Beat iOS/User Interface Views/Editor/BeatEditorSplitView.swift:1-172](), [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController.m:517-543]()

---

## Context Menus and Edit Menu

iOS provides a system edit menu that appears on text selection. Beat customizes this menu through the input assistant actions and document-level menu items.

The input assistant provides a comprehensive menu for macros, markers, outline elements, transitions, and formatting:

[Beat iOS/User Interface Views/Editor/BeatUITextView+Menus+Assistant.swift:117-240]()

This menu is accessible from the toolbar button with a file menu icon.

### Edit Menu Interaction Delegate

Text view conforms to `UIEditMenuInteractionDelegate` for edit menu customization:

[Beat iOS/User Interface Views/Editor/BeatUITextView.swift:35]()

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView+Menus+Assistant.swift:117-240](), [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:35]()

---

## Assistant View Updates

The assistant view reloads suggestions whenever the current line or selection changes:

[Beat iOS/User Interface Views/Editor/BeatUITextView+Menus+Assistant.swift:41-52]()

This method is called:
- After selection changes: [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController+TextEvents.m:133-148]()
- When character input mode changes
- When typing attributes change

The autocomplete data source uses this signal to re-evaluate whether to show character names, scene headings, or character extensions.

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView+Menus+Assistant.swift:39-53](), [Beat iOS/User Interface Views/Main Document View/BeatDocumentViewController+TextEvents.m:133-148]()

---

## Caret Positioning and Drawing

iOS draws the caret to fill the entire line fragment rect, which doesn't match screenplay formatting conventions. Beat overrides `caretRect(for:)` to draw a properly-sized caret based on font and paragraph style:

[Beat iOS/User Interface Views/Editor/BeatUITextView.swift:309-333]()

The caret height is set to 1.1× the maximum line height, and its vertical position is adjusted to account for paragraph spacing.

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:307-333]()

---

## Hiding Input Assistant

Users can hide the input assistant via a user default setting. When hidden, the default iOS input accessory is shown instead:

[Beat iOS/User Interface Views/Editor/BeatUITextView.swift:170-181]()

The setting is stored as `BeatSettingInputAssistantHidden` in `BeatUserDefaults`.

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:170-194]()

---

## iOS-Specific UI Components Summary

### Key UI Differences from macOS

| Component | macOS | iOS |
|-----------|-------|-----|
| **Text View** | `NSTextView` subclass (`BeatTextView`) | `UITextView` subclass (`BeatUITextView`) |
| **Scroll View** | `NSScrollView` (automatic) | Custom `BeatScrollView` (iPad only) |
| **Outline View** | `NSOutlineView` (hierarchical tree) | `UITableView` (flat list with indentation) |
| **Input Assistant** | None (full keyboard always available) | Custom `UIToolbar` above software keyboard |
| **Sidebar** | `NSSplitView` with inspector pane | `UISplitViewController` with adaptive behavior |
| **Menus** | `NSMenu` throughout app | System edit menu + toolbar menus |
| **Keyboard** | Always hardware keyboard | Software keyboard with optional hardware support |

### File Organization

iOS-specific UI code is organized as follows:

```
Beat iOS/
├── User Interface Views/
│   ├── Main Document View/
│   │   ├── BeatDocumentViewController.m         # Main document controller
│   │   ├── BeatDocumentViewController.h
│   │   └── BeatDocumentViewController+TextEvents.m  # Text event handling
│   ├── Editor/
│   │   ├── BeatUITextView.swift                 # Main text view
│   │   ├── BeatUITextView+Layout.swift          # Layout and sizing
│   │   ├── BeatUITextView+KeyCommands.swift     # Hardware keyboard shortcuts
│   │   ├── BeatUITextView+Menus+Assistant.swift # Input assistant integration
│   │   ├── BeatEditorSplitView.swift            # Split view controller
│   │   ├── BeatScrollView.swift                 # Custom scroll view (iPad)
│   │   └── BeatEditorPageView.swift             # Page view with shadow
│   ├── Input Assistant/
│   │   ├── InputAssistantView.swift             # Main assistant toolbar
│   │   └── InputAssistantCollectionView.swift   # Suggestion collection view
│   └── Outline View/
│       ├── BeatiOSOutlineView.swift             # Outline table view
│       └── BeatOutlineDataSource.swift          # Outline data source
```

**Sources:** [Beat iOS/User Interface Views/]()

---

## Integration with Editor Delegate

All iOS-specific UI components interact with the cross-platform `BeatEditorDelegate` protocol, allowing shared code (formatting, parsing, text I/O) to operate identically on both platforms. iOS-specific additions are defined in the `BeatTextEditorDelegate` protocol:

[Beat iOS/User Interface Views/Editor/BeatUITextView.swift:20-33]()

This protocol extension provides access to iOS-specific UI elements like the screenplay button and keyboard dismiss button, while maintaining compatibility with the base editor delegate interface.

**Sources:** [Beat iOS/User Interface Views/Editor/BeatUITextView.swift:20-33](), [BeatCore framework (see page 3.5)](#3.5)

---

# Page: iOS Settings and Export

# iOS Settings and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Beat iOS/Exporting and rendering/BeatPDFPrinter.swift](Beat iOS/Exporting and rendering/BeatPDFPrinter.swift)
- [Beat iOS/Exporting and rendering/BeatShareSheetController.swift](Beat iOS/Exporting and rendering/BeatShareSheetController.swift)
- [Beat iOS/Info.plist](Beat iOS/Info.plist)
- [Beat iOS/Patch Notes/0.4.0.html](Beat iOS/Patch Notes/0.4.0.html)
- [Beat iOS/User Interface Views/BeatExportViewController.swift](Beat iOS/User Interface Views/BeatExportViewController.swift)
- [Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift](Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift)
- [Beat iOS/User Interface Views/Document Browser View/Template View/TemplateCollectionViewController.swift](Beat iOS/User Interface Views/Document Browser View/Template View/TemplateCollectionViewController.swift)
- [Beat iOS/User Interface Views/Settings/BeatSettingsControllers.swift](Beat iOS/User Interface Views/Settings/BeatSettingsControllers.swift)
- [Beat iOS/User Interface Views/Storyboards/Base.lproj/LaunchScreen.storyboard](Beat iOS/User Interface Views/Storyboards/Base.lproj/LaunchScreen.storyboard)
- [Beat iOS/User Interface Views/Storyboards/Base.lproj/Main.storyboard](Beat iOS/User Interface Views/Storyboards/Base.lproj/Main.storyboard)
- [Beat iOS/User Interface Views/Storyboards/Base.lproj/SettingViews.storyboard](Beat iOS/User Interface Views/Storyboards/Base.lproj/SettingViews.storyboard)

</details>



## Purpose and Scope

This page documents the iOS-specific settings interface and export functionality in Beat. It covers the presentation and management of application and document settings through `BeatSettingsViewController`, the PDF export pipeline including preview and configuration through `BeatExportSettingController`, and the share sheet integration for distributing generated files.

For information about cross-platform document settings storage, see [Document Settings and Export Configuration](#2.3). For the underlying pagination engine used during export, see [Pagination Engine](#4.1). For macOS-specific export functionality, see [Printing and Export](#6.4).

## Settings Architecture Overview

The iOS settings system provides two presentation modes: a full modal settings sheet and a quick settings popover. Both are managed by `BeatSettingsViewController`, which bridges user interface controls to the underlying `BeatUserDefaults` and `BeatDocumentSettings` systems.

```mermaid
graph TB
    subgraph "Presentation Layer"
        ToolbarButton["Toolbar Button"]
        QuickButton["Quick Settings Button"]
        FullModal["BeatSettingsViewController<br/>(Modal)"]
        QuickPopover["BeatSettingsViewController<br/>(Popover)"]
    end
    
    subgraph "BeatSettingsViewController"
        RevisionControls["Revision Controls<br/>revisionMode, revisionSelector"]
        PageControls["Page Controls<br/>pageSizeSwitch"]
        FontControls["Font Controls<br/>fontStyleButton, fontSizeSwitch"]
        AppearanceControls["Appearance Controls<br/>darkModeSwitch, highContrastSwitch"]
        HeadingControls["Heading Controls<br/>headingSpacingSwitch"]
        StylesheetControls["Stylesheet Controls<br/>stylesheetSwitch"]
    end
    
    subgraph "Settings Storage"
        BeatUserDefaults["BeatUserDefaults<br/>App-wide Settings"]
        DocSettings["BeatDocumentSettings<br/>Document-specific"]
    end
    
    subgraph "Document Controller"
        Delegate["BeatEditorDelegate"]
        Formatting["BeatEditorFormatting"]
        Styles["BeatStylesheet"]
    end
    
    ToolbarButton --> FullModal
    QuickButton --> QuickPopover
    
    FullModal --> RevisionControls
    FullModal --> PageControls
    FullModal --> FontControls
    FullModal --> AppearanceControls
    FullModal --> HeadingControls
    FullModal --> StylesheetControls
    
    QuickPopover --> RevisionControls
    QuickPopover --> PageControls
    QuickPopover --> AppearanceControls
    
    RevisionControls --> Delegate
    PageControls --> Delegate
    FontControls --> BeatUserDefaults
    AppearanceControls --> BeatUserDefaults
    HeadingControls --> BeatUserDefaults
    StylesheetControls --> Delegate
    
    Delegate --> DocSettings
    BeatUserDefaults --> Formatting
    Delegate --> Formatting
    Delegate --> Styles
```

**Settings Presentation Modes**

Sources: [Beat iOS/User Interface Views/Settings/BeatSettingsControllers.swift:13-66]()

## Settings View Controller

### Initialization and Presentation

`BeatSettingsViewController` is instantiated from the `SettingViews` storyboard and presented in two distinct modes:

| Mode | Presentation Style | Entry Point | Use Case |
|------|-------------------|-------------|----------|
| Full Settings | `.formSheet` | `openSettings(_:)` | Complete settings access |
| Quick Settings | `.popover` | `openQuickSettings(_:)` | Frequently-changed options |

The controller maintains a weak reference to the active `BeatEditorDelegate` to read current settings and apply changes:

[Beat iOS/User Interface Views/Settings/BeatSettingsControllers.swift:69-70]()

### Setting Controls

The view controller manages several categories of IBOutlet controls connected to the storyboard:

**Document Settings:**
- `revisionSelector: BeatRevisionSelector` - Revision generation picker
- `revisionMode: UISwitch` - Enable/disable revision tracking
- `pageSizeSwitch: UISegmentedControl` - A4 vs US Letter selection

**Editor Appearance:**
- `darkModeSwitch: UISegmentedControl` - Light/dark mode toggle
- `stylesheetSwitch: BeatSegmentedStylesheetControl` - Screenplay vs novel formatting
- `highContrastSwitch: UISwitch` - High contrast theme toggle
- `fontStyleButton: UIButton` - Font family menu (Courier Prime, Courier Prime Sans, Courier New)
- `fontSizeSwitch: UISegmentedControl` - iPhone-only font scaling

**Scene Heading Configuration:**
- `headingSpacingSwitch: UISegmentedControl` - Double-space vs single-space
- `sectionFontType: UIButton` - Section heading font selection
- `sectionFontSize: UIButton` - Section heading size selection

Sources: [Beat iOS/User Interface Views/Settings/BeatSettingsControllers.swift:72-89](), [Beat iOS/User Interface Views/Storyboards/Base.lproj/SettingViews.storyboard:17-226]()

### Settings Initialization

On `viewDidLoad()`, the controller queries the current state from both `BeatUserDefaults` and the delegate's `documentSettings` to initialize all controls:

```mermaid
flowchart TD
    ViewDidLoad["viewDidLoad()"]
    QueryDelegate["Query delegate properties"]
    QueryUserDefaults["BeatUserDefaults.shared()"]
    QueryDocSettings["delegate.documentSettings"]
    
    SetRevision["Set revisionMode switch"]
    SetPageSize["Set pageSizeSwitch"]
    SetSpacing["Set headingSpacingSwitch"]
    SetLineHeight["Set lineHeightSwitch"]
    SetStylesheet["Set stylesheetSwitch"]
    SetDarkMode["Set darkModeSwitch"]
    SetHighContrast["Set highContrastSwitch"]
    SetFontStyle["Set fontStyleButton state"]
    
    ViewDidLoad --> QueryDelegate
    ViewDidLoad --> QueryUserDefaults
    ViewDidLoad --> QueryDocSettings
    
    QueryDelegate --> SetRevision
    QueryDelegate --> SetPageSize
    QueryUserDefaults --> SetSpacing
    QueryDocSettings --> SetLineHeight
    QueryDelegate --> SetStylesheet
    QueryUserDefaults --> SetDarkMode
    QueryUserDefaults --> SetHighContrast
    QueryUserDefaults --> SetFontStyle
```

**Settings Initialization Logic**

Sources: [Beat iOS/User Interface Views/Settings/BeatSettingsControllers.swift:91-141]()

### Setting Update Handlers

Each control triggers an `@IBAction` method when the user changes a value. The controller updates the appropriate storage location (user defaults or document settings) and notifies the delegate to apply changes:

**Generic Setting Toggle:**

[Beat iOS/User Interface Views/Settings/BeatSettingsControllers.swift:189-216]()

Custom switches (`BeatUserSettingSwitch`) declare their target setting key and behavior flags via Interface Builder attributes:
- `setting: String` - The setting key name
- `documentSetting: Bool` - Whether to save to document settings vs user defaults
- `redrawTextView: Bool` - Whether to invalidate text view display
- `reformatHeadings: Bool` - Whether to reformat heading lines
- `resetPreview: Bool` - Whether to invalidate pagination preview

**Page Size Update:**

[Beat iOS/User Interface Views/Settings/BeatSettingsControllers.swift:235-238]()

**Stylesheet Selection:**

[Beat iOS/User Interface Views/Settings/BeatSettingsControllers.swift:218-222]()

**Font Style Update:**

[Beat iOS/User Interface Views/Settings/BeatSettingsControllers.swift:305-319]()

The font style mapping uses hardcoded indices: 0 = Courier Prime, 1 = Courier Prime Sans, 2 = Courier New. After updating user defaults, the delegate reloads styles and reformats all lines.

**Dark Mode Toggle:**

[Beat iOS/User Interface Views/Settings/BeatSettingsControllers.swift:148-152]()

Dark mode changes are handled by the app delegate (`BeatiOSAppDelegate.toggleDarkMode()`), which updates the window's user interface style globally.

**High Contrast Mode:**

[Beat iOS/User Interface Views/Settings/BeatSettingsControllers.swift:291-303]()

High contrast mode loads the "High Contrast" theme by setting the `ThemeManager.loadedThemeKey()` user default, then reloading the theme and reformatting all lines.

Sources: [Beat iOS/User Interface Views/Settings/BeatSettingsControllers.swift:148-319]()

### Adaptive Cell Display

The settings table uses custom cell classes (`BeatAdaptiveCellView`, `BeatStylesheetAdaptiveCellView`) to show/hide rows based on device type or active stylesheet:

[Beat iOS/User Interface Views/Settings/BeatSettingsControllers.swift:249-264]()

For example, the font size segmented control is visible only on iPhone (hidden on iPad), while scene number display is hidden on iPhone.

Sources: [Beat iOS/User Interface Views/Settings/BeatSettingsControllers.swift:249-264](), [Beat iOS/User Interface Views/Storyboards/Base.lproj/SettingViews.storyboard:54-124]()

## Export System Architecture

The iOS export system centers on PDF generation with live preview. The `BeatExportSettingController` provides a UI for configuring export options and previewing the result, while `BeatPDFController` and `BeatPDFPrinter` handle the actual rendering pipeline.

```mermaid
graph TB
    subgraph "Export UI"
        ExportButton["Export Button<br/>(Document Toolbar)"]
        ExportVC["BeatExportSettingController<br/>(Modal Form Sheet)"]
        PreviewView["PDFView<br/>(Live Preview)"]
        SettingsTable["Settings Table<br/>(Switches/Controls)"]
        SaveButton["Save PDF Button"]
    end
    
    subgraph "Export Settings"
        PaperSize["paperSize: UISegmentedControl"]
        SceneNumbers["printSceneNumbers: UISwitch"]
        Revisions["revisionSwitches: [BeatCheckboxButton]"]
        Notes["printNotes: UISwitch"]
        Sections["printSections: UISwitch"]
        Synopsis["printSynopsis: UISwitch"]
        Header["header: UITextField"]
    end
    
    subgraph "PDF Generation"
        PDFController["BeatPDFController<br/>Async Coordinator"]
        PDFPrinter["BeatPDFPrinter<br/>Rendering Engine"]
        ExportSettings["BeatExportSettings<br/>Configuration Object"]
    end
    
    subgraph "Rendering Pipeline"
        Pagination["BeatPaginationManager<br/>Layout Pages"]
        PageViews["BeatPaginationPageView[]<br/>UIView Hierarchy"]
        PDFContext["UIGraphicsPDFRenderer<br/>PDF Context"]
        TextKit2["TextKit 2<br/>Layout Fragments"]
    end
    
    subgraph "Output"
        PDFData["PDF Data"]
        TempFile["Temporary File<br/>(Caches Directory)"]
        ShareSheet["BeatShareSheetController<br/>(UIActivityViewController)"]
    end
    
    ExportButton --> ExportVC
    ExportVC --> SettingsTable
    ExportVC --> PreviewView
    
    SettingsTable --> PaperSize
    SettingsTable --> SceneNumbers
    SettingsTable --> Revisions
    SettingsTable --> Notes
    SettingsTable --> Sections
    SettingsTable --> Synopsis
    SettingsTable --> Header
    
    ExportVC --> PDFController
    PDFController --> ExportSettings
    PDFController --> PDFPrinter
    
    PDFPrinter --> Pagination
    Pagination --> PageViews
    PageViews --> PDFContext
    PDFContext --> TextKit2
    
    PDFContext --> PDFData
    PDFData --> TempFile
    SaveButton --> ShareSheet
    TempFile --> ShareSheet
```

**Export System Data Flow**

Sources: [Beat iOS/User Interface Views/BeatExportViewController.swift:1-251](), [Beat iOS/Exporting and rendering/BeatPDFPrinter.swift:1-254]()

## Export Settings Controller

### Initialization and View Lifecycle

`BeatExportSettingController` is instantiated from the `ExportView` storyboard (referenced in code as part of the document view controller's modal presentation flow). On `viewWillAppear()`, the controller:

1. Creates a `BeatPDFController` instance with a reference to a temporary view for rendering
2. Initializes all setting controls from the editor delegate's current state
3. Triggers an initial preview generation
4. Configures revision checkboxes based on `DocSettingHiddenRevisions`

[Beat iOS/User Interface Views/BeatExportViewController.swift:55-87]()

The controller maintains an activity indicator that displays during PDF generation:

[Beat iOS/User Interface Views/BeatExportViewController.swift:17-18]()

### Export Settings Configuration

The controller exposes multiple categories of export options through IBOutlet controls:

**Paper and Formatting:**
- `paperSize: UISegmentedControl` - A4 (index 0) or US Letter (index 1)
- `printSceneNumbers: UISwitch` - Include scene numbers
- `sceneHeadingBolded: UISwitch` - Bold heading style
- `sceneHeadingUnderlined: UISwitch` - Underline heading style
- `sceneHeadingSpacing: UISegmentedControl` - Double-space or single-space

**Content Inclusion:**
- `printNotes: UISwitch` - Include inline notes
- `printSections: UISwitch` - Include section headings
- `printSynopsis: UISwitch` - Include synopses

**Revisions:**
- `revisionSwitches: [BeatCheckboxButton]` - Array of checkboxes, one per revision generation (indexed by generation number)

**Header Text:**
- `header: UITextField` - Custom header text for all pages

Sources: [Beat iOS/User Interface Views/BeatExportViewController.swift:20-37]()

### Hidden Revisions Tracking

The controller computes which revision generations to exclude from the export by checking the state of all revision switches:

[Beat iOS/User Interface Views/BeatExportViewController.swift:41-53]()

This property is used when constructing the final `BeatExportSettings` object.

### Settings Update and Preview Refresh

When the user changes any setting, the controller calls either `refreshDocument()` (which reloads styles on the underlying document) or `refreshPreview()` (which regenerates the PDF preview).

**Document Refresh:**

[Beat iOS/User Interface Views/BeatExportViewController.swift:129-135]()

**Preview Refresh with Debouncing:**

[Beat iOS/User Interface Views/BeatExportViewController.swift:137-164]()

The preview refresh uses a debounced timer (1.5 seconds) to avoid regenerating the PDF on every keystroke or rapid setting change. The timer invalidates any previous timer, then creates a new PDF asynchronously:

1. Clear the current `PDFView` document
2. Show the activity indicator
3. Wait 1.5 seconds
4. Call `pdfController.createPDF(completion:)`
5. Load the resulting URL into the `PDFView`
6. Set the scale factor to 0.6 for preview display

Sources: [Beat iOS/User Interface Views/BeatExportViewController.swift:94-164]()

### Export Settings Object Creation

When generating the PDF, the controller constructs a `BeatExportSettings` object from the current UI state:

[Beat iOS/User Interface Views/BeatExportViewController.swift:191-214]()

The method:
1. Obtains base settings from `editorDelegate.exportSettings`
2. Overrides paper size from the local control
3. Overrides scene number printing
4. Builds an `IndexSet` of additional line types (sections, synopses) to include
5. Builds an `IndexSet` of visible revision generations (by removing hidden ones from the full set)

This settings object is passed to the `BeatPDFController` for rendering.

Sources: [Beat iOS/User Interface Views/BeatExportViewController.swift:191-214]()

### Save and Share Flow

When the user taps the "Save PDF" button, the controller:

1. Calls `pdfController.createPDF(completion:)` to generate a PDF file
2. Creates a `BeatShareSheetController` with the file URL
3. Excludes irrelevant activity types (social media, contacts, reading list)
4. Presents the share sheet modally
5. Closes the export view controller after the share sheet is presented

[Beat iOS/User Interface Views/BeatExportViewController.swift:173-186]()

Sources: [Beat iOS/User Interface Views/BeatExportViewController.swift:173-186]()

## PDF Generation Pipeline

### BeatPDFController

`BeatPDFController` is a wrapper class that manages the asynchronous PDF generation process. It conforms to the `BeatPDFControllerDelegate` protocol and holds references to the active `BeatEditorDelegate` and a temporary view for rendering.

**Initialization:**

[Beat iOS/Exporting and rendering/BeatPDFPrinter.swift:217-229]()

**PDF Creation:**

[Beat iOS/Exporting and rendering/BeatPDFPrinter.swift:231-253]()

The `createPDF(completion:)` method:
1. Creates a `BeatPDFPrinter` instance with the delegate, settings, and a callback
2. Retains the printer in a `printViews` array to prevent deallocation during async work
3. When the printer completes, writes the PDF data to a temporary file in the caches directory
4. Returns the file URL through the completion handler

The file is named using `editorDelegate.fileNameString()` with a `.pdf` extension.

Sources: [Beat iOS/Exporting and rendering/BeatPDFPrinter.swift:209-254]()

### BeatPDFPrinter

`BeatPDFPrinter` performs the actual PDF rendering. It maintains arrays of `BeatScreenplay` objects, `BeatPaginationManager` instances (one per screenplay), and generated `BeatPaginationPageView` views.

**Initialization:**

[Beat iOS/Exporting and rendering/BeatPDFPrinter.swift:45-72]()

The initializer:
1. Obtains screenplay data from the delegate's parser (or uses provided screenplays)
2. Stores the completion callback
3. Creates a `BeatRenderer` with the export settings
4. Creates a `BeatPaginationManager` for each screenplay
5. Calls `paginateAndRender()` to begin processing

**Pagination and Rendering Flow:**

```mermaid
flowchart TD
    Init["BeatPDFPrinter init"]
    PaginateAll["paginateAndRender()"]
    BackgroundQueue["DispatchQueue.global(qos: .userInteractive)"]
    
    Paginate1["pagination[0].newPagination(screenplay)"]
    Paginate2["pagination[1].newPagination(screenplay)"]
    PaginateN["pagination[n].newPagination(screenplay)"]
    
    MainQueue["DispatchQueue.main.sync"]
    CreateViews["createPageViews()"]
    CreatePDF["createPDF()"]
    
    TitlePage["BeatTitlePageView"]
    PageView1["BeatPaginationPageView (page 1)"]
    PageView2["BeatPaginationPageView (page 2)"]
    PageViewN["BeatPaginationPageView (page n)"]
    
    PDFRenderer["UIGraphicsPDFRenderer"]
    EnumerateFragments["Enumerate TextKit 2 Fragments"]
    DrawFragment["fragment.draw(at:in:)"]
    PDFData["PDF Data"]
    
    Callback["callback(data)"]
    
    Init --> PaginateAll
    PaginateAll --> BackgroundQueue
    BackgroundQueue --> Paginate1
    BackgroundQueue --> Paginate2
    BackgroundQueue --> PaginateN
    
    Paginate1 --> MainQueue
    Paginate2 --> MainQueue
    PaginateN --> MainQueue
    
    MainQueue --> CreateViews
    CreateViews --> TitlePage
    CreateViews --> PageView1
    CreateViews --> PageView2
    CreateViews --> PageViewN
    
    CreateViews --> CreatePDF
    
    CreatePDF --> PDFRenderer
    PDFRenderer --> EnumerateFragments
    EnumerateFragments --> DrawFragment
    DrawFragment --> PDFData
    PDFData --> Callback
```

**Pagination and View Creation**

[Beat iOS/Exporting and rendering/BeatPDFPrinter.swift:83-118]()

The `paginateAndRender()` method runs all pagination operations on a background queue, then switches to the main queue to create page views and generate the PDF. The `createPageViews()` method builds an array of `BeatPaginationPageView` objects, including optional `BeatTitlePageView` instances if title pages are present.

Sources: [Beat iOS/Exporting and rendering/BeatPDFPrinter.swift:83-118]()

### TextKit 2-Based PDF Rendering

The `createPDF()` method uses `UIGraphicsPDFRenderer` to create a PDF document by manually drawing each text layout fragment from TextKit 2:

[Beat iOS/Exporting and rendering/BeatPDFPrinter.swift:125-205]()

**Rendering Process:**

1. **Setup PDF Context:**
   - Creates `UIGraphicsPDFRenderer` with page size from `BeatPaperSizing`
   - Sets PDF metadata (creator: "(beat)")

2. **For Each Page View:**
   - Adds the view to the temporary view to ensure rendering
   - Calls `context.beginPage()`
   - Obtains the `CGContext`

3. **For Each Text View in the Page:**
   - Obtains the `textLayoutManager` (TextKit 2)
   - Enumerates through all `NSTextLayoutFragment` objects starting from document location
   - For each fragment:
     - Calculates the actual frame by adding text view origin and text container inset
     - **If the fragment contains a text attachment:** Renders the attachment view using `view.layer.render(in:)`
     - **If the fragment is a `BeatRenderingTextFragment`:** Calls the custom `draw(at:origin:in:)` method
     - **Otherwise:** Falls back to `fragment.draw(at:in:)`

4. **Cleanup:**
   - Removes the page view from the temporary view

5. **Return:**
   - Returns the generated PDF data

**Technical Note:** The method includes a comment explaining that Apple does not support creating text PDFs from `UITextView` directly, necessitating this manual fragment-by-fragment rendering approach. The origin calculations have been tuned through trial and error across iOS versions 15-17.

Sources: [Beat iOS/Exporting and rendering/BeatPDFPrinter.swift:125-205]()

## Share Sheet Integration

### BeatShareSheetController

`BeatShareSheetController` is a simple wrapper around `UIActivityViewController` that presents the iOS system share sheet with specified items and excluded activity types.

**Implementation:**

[Beat iOS/Exporting and rendering/BeatShareSheetController.swift:11-39]()

The controller:
1. Accepts an array of items (typically file URLs) and an array of excluded activity types
2. Creates a `UIActivityViewController` with those items
3. Excludes specified activities (e.g., `.assignToContact`, `.addToReadingList`, social media)
4. Presents with `.formSheet` modal style
5. Adds the activity controller as a child view controller with auto-layout constraints

**Usage in Export Flow:**

The export controller creates a share sheet when saving:

[Beat iOS/User Interface Views/BeatExportViewController.swift:180-184]()

Common excluded types include:
- `.assignToContact`
- `.addToReadingList`
- `.postToFacebook`
- `.postToTwitter`
- `.postToVimeo`
- `.postToWeibo`
- `.postToFlickr`
- `.postToTencentWeibo`

This limits the share sheet to relevant file sharing and export options (Save to Files, AirDrop, email, etc.).

Sources: [Beat iOS/Exporting and rendering/BeatShareSheetController.swift:11-39](), [Beat iOS/User Interface Views/BeatExportViewController.swift:180-184]()

## Settings and Export Integration Points

### Document Browser Integration

The `DocumentBrowserViewController` handles file import, which may involve converting non-Fountain files (FDX, Fade In) before presenting them. This uses `BeatFileImportManager` from the `BeatFileExport` framework:

[Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift:172-196]()

The import flow:
1. Detects non-Fountain file extension
2. Presents an alert confirming the user wants to import/convert
3. Creates a `BeatFileImportManager` instance
4. Calls `importDocument(at:completion:)` to convert the file
5. Imports the converted Fountain file and presents it

Sources: [Beat iOS/User Interface Views/Document Browser View/DocumentBrowserViewController.swift:172-196]()

### Template Selection and Creation

Both the startup screen and document browser integrate with the template system. The `TemplateCollectionViewController` presents a collection of templates from the `BeatTemplates` bundle:

[Beat iOS/User Interface Views/Document Browser View/Template View/TemplateCollectionViewController.swift:23-61]()

When a template is selected:
1. The original template URL (from the framework bundle) is copied to a temporary directory
2. The import handler (provided by the document browser) is called with the temp URL and `.copy` mode
3. The document browser imports the file and presents it

Sources: [Beat iOS/User Interface Views/Document Browser View/Template View/TemplateCollectionViewController.swift:23-61]()

## Storyboard Configuration

The iOS settings and export interfaces are defined in Interface Builder storyboards:

| Storyboard | Identifier | Controller Class | Purpose |
|------------|-----------|------------------|---------|
| `SettingViews.storyboard` | `Settings` | `BeatSettingsViewController` | Full settings modal |
| `SettingViews.storyboard` | `QuickSettings` | `BeatSettingsViewController` | Quick settings popover |
| `ExportView.storyboard` | (default) | `BeatExportSettingController` | Export settings and preview |
| `Main.storyboard` | `Beta` | `BeatStartupScreenViewController` | Welcome/startup screen |
| `Main.storyboard` | `TemplateCollectionViewController` | `TemplateCollectionViewController` | Template browser |

The settings storyboard uses static table view cells with complex nesting of controls. Cells use custom classes like `BeatAdaptiveCellView` to show/hide based on device type, and custom control classes like `BeatUserSettingSwitch` to declaratively specify their target setting keys via Interface Builder user-defined runtime attributes.

Sources: [Beat iOS/User Interface Views/Storyboards/Base.lproj/SettingViews.storyboard:1-2800](), [Beat iOS/User Interface Views/Storyboards/Base.lproj/Main.storyboard:1-279]()

## User Defaults and Document Settings

The settings system writes to two distinct storage locations:

**Application-Wide Settings (BeatUserDefaults):**
- Font style (Courier Prime, Courier Prime Sans, Courier New)
- Font size (iPhone only)
- Dark mode preference
- High contrast mode
- Scene heading spacing (export only)
- Scene heading bold/underline style (export only)
- Section heading font and size
- Scene number label visibility
- Page number visibility

**Document-Specific Settings (BeatDocumentSettings):**
- Revision mode enabled
- Active revision generation level
- Paper size (A4 vs US Letter)
- Print notes
- Print sections
- Print synopses
- Header text
- Hidden revision generations
- Novel line height multiplier

The document settings are serialized to JSON and embedded in the Fountain file's footer, ensuring they persist across devices and sessions. See [Document Settings and Export Configuration](#2.3) for details on the serialization format.

Sources: [Beat iOS/User Interface Views/Settings/BeatSettingsControllers.swift:189-319](), [Beat iOS/User Interface Views/BeatExportViewController.swift:100-127]()

---

# Page: Cross-Platform Compatibility

# Cross-Platform Compatibility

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
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h](Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h)
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m](Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m)
- [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.h](Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.h)
- [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m](Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m)
- Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.h
- Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.m
- Frameworks/BeatParsing/BeatParsing/Categories/BeatLineTypeSet.swift
- Frameworks/BeatParsing/BeatParsing/Categories/BeatWeakLine.swift

</details>



## Purpose and Scope

This document explains the architectural strategies Beat employs to share code between macOS and iOS platforms. The application achieves substantial code reuse (~85-95% for core frameworks) through type aliases, protocol-based abstraction, conditional compilation, and platform-specific categories. For information about specific platform implementations, see [macOS Application](#6) and [iOS Application](#7). For the shared base controller that enables this architecture, see [Document Base Controller](#3.1).

---

## Architecture Overview

Beat's cross-platform architecture separates shared business logic from platform-specific UI code. The core frameworks (`BeatParsing`, `BeatPagination2`, `BeatCore`) are 100% shared, while platform-specific applications provide UI integration.

**Cross-Platform Code Distribution**

| Framework/Component | Shared Code | Platform-Specific | Strategy |
|---------------------|-------------|-------------------|----------|
| BeatParsing | 100% | 0% | Pure model layer |
| BeatPagination2 | 100% | 0% | Layout calculations |
| BeatCore | ~90% | ~10% | Conditional compilation |
| BeatPlugins | ~95% | ~5% | UI containers differ |
| BeatThemes | ~90% | ~10% | Color application differs |
| Document Controller | ~70% | ~30% | Base class + categories |
| UI Layer | 0% | 100% | Completely platform-specific |

**Cross-Platform Architecture**

```mermaid
graph TB
    subgraph "macOS Application"
        MacDoc["Document.m<br/>(NSDocument)"]
        MacUI["macOS UI Components<br/>• BeatTextView<br/>• BeatOutlineView<br/>• NSPanel/NSWindow"]
    end
    
    subgraph "iOS Application"
        iOSDoc["BeatDocumentViewController<br/>(UIViewController)"]
        iOSUI["iOS UI Components<br/>• BeatUITextView<br/>• BeatiOSOutlineView<br/>• UIViewController"]
    end
    
    subgraph "Shared Core Layer"
        BaseController["BeatDocumentBaseController<br/>• Document loading/saving<br/>• Parser management<br/>• Settings coordination<br/>• Formatting control"]
        
        EditorDelegate["BeatEditorDelegate Protocol<br/>• Text access<br/>• Parser access<br/>• Formatting methods<br/>• Selection control"]
        
        Compatibility["BeatCompatibility.h<br/>Type Aliases:<br/>• BXTextView<br/>• BXColor<br/>• BXFont<br/>• BXImage"]
    end
    
    subgraph "100% Shared Frameworks"
        Parsing["BeatParsing"]
        Pagination["BeatPagination2"]
        Plugins["BeatPlugins"]
        Themes["BeatThemes"]
    end
    
    MacDoc -->|inherits| BaseController
    iOSDoc -->|inherits| BaseController
    
    MacDoc -->|conforms to| EditorDelegate
    iOSDoc -->|conforms to| EditorDelegate
    
    MacUI -->|uses| Compatibility
    iOSUI -->|uses| Compatibility
    
    BaseController -->|uses| Parsing
    BaseController -->|uses| Pagination
    BaseController -->|uses| Plugins
    BaseController -->|uses| Themes
    
    EditorDelegate -.->|abstracts| MacDoc
    EditorDelegate -.->|abstracts| iOSDoc
```

**Sources:**
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:1-357]()
- [Beat/Document Controller/Document.h:1-248]()

---

## Type Aliases and Compatibility Layer

The `BeatCompatibility.h` header provides type aliases that map platform-specific types to common names, allowing a single codebase to compile for both platforms.

**BeatCompatibility Type Mapping**

```mermaid
graph LR
    subgraph "Shared Code Reference"
        BXTextView["BXTextView"]
        BXColor["BXColor"]
        BXFont["BXFont"]
        BXImage["BXImage"]
        BXView["BXView"]
    end
    
    subgraph "macOS Types"
        NSTextView["NSTextView"]
        NSColor["NSColor"]
        NSFont["NSFont"]
        NSImage["NSImage"]
        NSView["NSView"]
    end
    
    subgraph "iOS Types"
        UITextView["UITextView"]
        UIColor["UIColor"]
        UIFont["UIFont"]
        UIImage["UIImage"]
        UIView["UIView"]
    end
    
    BXTextView -->|"#if TARGET_OS_OSX"| NSTextView
    BXTextView -->|"#else"| UITextView
    
    BXColor -->|"#if TARGET_OS_OSX"| NSColor
    BXColor -->|"#else"| UIColor
    
    BXFont -->|"#if TARGET_OS_OSX"| NSFont
    BXFont -->|"#else"| UIFont
    
    BXImage -->|"#if TARGET_OS_OSX"| NSImage
    BXImage -->|"#else"| UIImage
    
    BXView -->|"#if TARGET_OS_OSX"| NSView
    BXView -->|"#else"| UIView
```

The aliases are defined using preprocessor conditionals and referenced throughout shared code. For example, in `BeatEditorFormatting`, font and color types are declared as `BXFont*` and `BXColor*`, which resolve to the correct platform type at compile time.

[Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:81-86]() demonstrates this pattern:

```objc
- (BXFont*)regular { return (_delegate != nil) ? self.fonts.regular : BeatFontManager.shared.defaultFonts.regular; }
- (BXFont*)bold { return (_delegate != nil) ? self.fonts.bold : BeatFontManager.shared.defaultFonts.bold; }
- (BXFont*)italic { return (_delegate != nil) ? self.fonts.italic : BeatFontManager.shared.defaultFonts.italic; }
```

These methods work identically on both platforms because `BXFont` resolves to `NSFont` on macOS and `UIFont` on iOS.

**Sources:**
- [Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.h:1-30]()
- [Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.m:1-50]()
- [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:81-86]()

---

## Shared Base Controller

`BeatDocumentBaseController` serves as the cross-platform foundation for both macOS and iOS document controllers. It encapsulates all document management logic that doesn't depend on UI framework specifics.

**Base Controller Inheritance Structure**

```mermaid
classDiagram
    class BeatDocumentBaseController {
        +ContinuousFountainParser parser
        +BeatDocumentSettings documentSettings
        +BeatEditorFormatting formatting
        +BXTextView textView
        +NSString text
        +NSRange selectedRange
        +readBeatDocumentString()
        +createDocumentFile()
        +loadFonts()
        +setPageSize()
        +textDidChange()
        +applyFormatChanges()
    }
    
    class NSDocument {
        <<macOS Framework>>
        +dataOfType()
        +readFromData()
        +writeSafelyToURL()
    }
    
    class UIViewController {
        <<iOS Framework>>
        +viewDidLoad()
        +viewWillAppear()
    }
    
    class Document {
        <<macOS>>
        +NSWindow documentWindow
        +setupWindow()
        +windowDidLoad()
        +dataOfType()
    }
    
    class BeatDocumentViewController {
        <<iOS>>
        +UIDocument document
        +viewDidLoad()
        +documentDidOpen()
    }
    
    BeatDocumentBaseController --|> NSDocument : macOS only
    BeatDocumentBaseController --|> UIViewController : iOS only
    
    Document --|> BeatDocumentBaseController
    BeatDocumentViewController --|> BeatDocumentBaseController
    
    Document ..|> BeatEditorDelegate : conforms
    BeatDocumentViewController ..|> BeatEditorDelegate : conforms
```

The base class uses conditional compilation to inherit from the appropriate framework class:

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:83-89]()

```objc
#if TARGET_OS_OSX
// macOS
@interface BeatDocumentBaseController:NSDocument <DocumentExports, BeatExportSettingDelegate, BeatDocumentSettingDelegate>
#else
// iOS
@interface BeatDocumentBaseController:UIViewController
#endif
```

This allows the base class to provide shared functionality while still integrating with platform document architecture. The macOS `Document` class inherits from `BeatDocumentBaseController` (which inherits from `NSDocument`), while the iOS `BeatDocumentViewController` inherits from `BeatDocumentBaseController` (which inherits from `UIViewController`).

**Key Shared Functionality**

| Category | Methods | Location |
|----------|---------|----------|
| Document Loading | `readBeatDocumentString:`, `revertToText:` | [BeatDocumentBaseController.h:93-96]() |
| Text Management | `text`, `setText:`, `getAttributedText` | [BeatDocumentBaseController.h:219-226]() |
| Formatting | `applyFormatChanges`, `reformatAllLines`, `setTypeAndFormat:type:` | [BeatDocumentBaseController.h:267-278]() |
| Parser Integration | `parser`, `outline`, `currentLine`, `currentScene` | [BeatDocumentBaseController.h:108-118]() |
| Settings | `documentSettings`, `exportSettings`, `pageSize` | [BeatDocumentBaseController.h:100-122]() |
| Fonts | `fonts`, `loadFonts`, `reloadFonts` | [BeatDocumentBaseController.h:253-264]() |
| File Creation | `createDocumentFile`, `bakeRevisions` | [BeatDocumentBaseController.h:138-144]() |

**Sources:**
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:1-357]()
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:1-990]()

---

## Protocol-Based Abstraction

The `BeatEditorDelegate` protocol provides a platform-agnostic interface for components to interact with the document controller. This allows shared frameworks to work with either macOS or iOS implementations without knowing which platform they're running on.

**BeatEditorDelegate Protocol Architecture**

```mermaid
graph TB
    subgraph "Shared Components"
        Formatting["BeatEditorFormatting<br/>formatting.delegate"]
        Parser["ContinuousFountainParser<br/>parser.delegate"]
        Plugins["BeatPlugin<br/>plugin.delegate"]
        Preview["BeatPreviewController<br/>preview.delegate"]
    end
    
    subgraph "BeatEditorDelegate Protocol"
        Protocol["Protocol Methods:<br/>• text / setText:<br/>• parser<br/>• formatting<br/>• selectedRange / setSelectedRange:<br/>• getTextView<br/>• documentSettings<br/>• styles / editorStyles<br/>• addString:atIndex:<br/>• replaceRange:withString:<br/>• refreshTextView"]
    end
    
    subgraph "Platform Implementations"
        MacDoc["Document (macOS)<br/>NSDocument subclass"]
        iOSDoc["BeatDocumentViewController (iOS)<br/>UIViewController subclass"]
    end
    
    Formatting -->|uses| Protocol
    Parser -->|uses| Protocol
    Plugins -->|uses| Protocol
    Preview -->|uses| Protocol
    
    Protocol -.->|implemented by| MacDoc
    Protocol -.->|implemented by| iOSDoc
```

The protocol allows code like this in `BeatEditorFormatting` to work on both platforms:

[Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:55-85]()

```objc
- (BeatFontSet *)fonts
{
    if (_delegate != nil) return _delegate.fonts;
    else return BeatFontManager.shared.defaultFonts;
}

- (ContinuousFountainParser*)parser
{
    if (_delegate != nil) return _delegate.parser;
    else return _staticParser;
}

- (BeatStylesheet*)editorStyles
{
    if (_delegate != nil) return _delegate.editorStyles;
    return BeatStyles.shared.defaultEditorStyles;
}
```

The formatter never needs to know whether it's working with `Document` or `BeatDocumentViewController`—it only interacts through the protocol interface.

**Protocol Benefits**

1. **Decoupling**: Shared components don't depend on platform-specific classes
2. **Testability**: Mock implementations can be created for testing
3. **Flexibility**: Multiple classes can conform to the protocol
4. **Type Safety**: Compiler enforces protocol conformance

**Sources:**
- [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:55-85]()
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:40-56]()

---

## Platform-Specific Categories

Objective-C categories allow platform-specific functionality to be organized into separate files while extending the base class. The macOS `Document` class uses extensive categorization to keep code manageable.

**macOS Document Category Organization**

```mermaid
graph TB
    subgraph "Base Class"
        Document["Document.m<br/>Core initialization<br/>Setup & loading"]
    end
    
    subgraph "Platform-Specific Categories"
        WindowMgmt["Document+WindowManagement.m<br/>• setupWindow<br/>• windowDidResize:<br/>• windowDidBecomeMain:<br/>• setMinimumWindowSize"]
        
        Themes["Document+ThemesAndAppearance.m<br/>• updateUIColors<br/>• updateTheme<br/>• loadSelectedTheme:<br/>• didChangeAppearance"]
        
        AdditionalActions["Document+AdditionalActions.m<br/>• runPlugin:<br/>• toggleCards:<br/>• toggleReview:<br/>• selectStylesheet:"]
        
        Menus["Document+Menus.m<br/>• validateMenuItem:<br/>• Menu item validation"]
        
        SceneActions["Document+SceneActions.m<br/>• Scene manipulation<br/>• Scene filtering"]
        
        Sidebar["Document+Sidebar.m<br/>• Sidebar management<br/>• Tab switching"]
        
        TextEvents["Document+TextEvents.m<br/>• Text view delegate<br/>• Selection changes"]
    end
    
    Document --> WindowMgmt
    Document --> Themes
    Document --> AdditionalActions
    Document --> Menus
    Document --> SceneActions
    Document --> Sidebar
    Document --> TextEvents
```

Each category extends `Document` with related functionality. For example, [Beat/Document Controller/Document Extensions/Document+WindowManagement.m:1-248]() handles all window-related logic:

```objc
@implementation Document (WindowManagement)

- (void)setupWindow
{
    [self updateUIColors];
    
    self.tagTextView.enclosingScrollView.hasHorizontalScroller = false;
    // ... window setup code
}

- (void)windowDidResize:(NSNotification *)notification
{
    CGFloat width = self.documentWindow.frame.size.width;
    [self.documentSettings setFloat:DocSettingWindowWidth as:width];
    [self updateLayout];
}
```

Meanwhile, [Beat/Document Controller/Document Extensions/Document+ThemesAndAppearance.m:1-130]() handles theme updates:

```objc
@implementation Document (ThemesAndAppearance)

- (void)didChangeAppearance
{
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(.5 * NSEC_PER_SEC)), dispatch_get_main_queue(), ^{
        [self updateUIColors];
    });
}

- (void)updateUIColors
{
    // Force window into dark/light mode
    self.documentWindow.appearance = [NSAppearance appearanceNamed:(self.isDark) ? NSAppearanceNameDarkAqua : NSAppearanceNameAqua];
    // ... UI color updates
}
```

**Category Strategy Benefits**

1. **Organization**: Related functionality grouped together
2. **Maintainability**: Easier to find and modify specific features
3. **Separation**: Platform-specific code isolated from shared code
4. **Protocol Conformance**: Multiple categories can collectively satisfy protocol requirements

The main `Document.m` file suppresses protocol warnings because conformance is provided across multiple categories:

[Beat/Document Controller/Document.m:130-136]()

```objc
// WARNING!!!
/// We're suppressing protocol warnings because we're conforming to the main delegate using multiple categories.
#pragma clang diagnostic ignored "-Wprotocol"
@implementation Document
```

**Sources:**
- [Beat/Document Controller/Document Extensions/Document+WindowManagement.m:1-248]()
- [Beat/Document Controller/Document Extensions/Document+ThemesAndAppearance.m:1-130]()
- [Beat/Document Controller/Document Extensions/Document+AdditionalActions.m:1-297]()
- [Beat/Document Controller/Document.m:130-136]()

---

## Conditional Compilation Patterns

Target conditionals enable platform-specific code paths within shared source files. The most common pattern uses `TARGET_OS_OSX` and `TARGET_OS_IOS` macros.

**Common Conditional Compilation Patterns**

```mermaid
graph LR
    subgraph "Compilation Time"
        Source["Shared Source File<br/>.m or .h"]
        Preprocessor["C Preprocessor"]
    end
    
    subgraph "Platform Detection"
        MacTarget["TARGET_OS_OSX == 1"]
        iOSTarget["TARGET_OS_IOS == 1"]
    end
    
    subgraph "Output"
        MacBinary["macOS Binary<br/>NSTextView code"]
        iOSBinary["iOS Binary<br/>UITextView code"]
    end
    
    Source --> Preprocessor
    Preprocessor --> MacTarget
    Preprocessor --> iOSTarget
    MacTarget --> MacBinary
    iOSTarget --> iOSBinary
```

**Pattern 1: Platform-Specific Implementations**

[Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.m:10-50]() provides different implementations for the same interface:

```objc
#if TARGET_OS_OSX
@implementation NSTextView (UX)
#else
@implementation UITextView (UX)
#endif

#if TARGET_OS_OSX
// macOS implementation
- (NSString*)text { return self.string; }
- (void)setText:(NSString *)text { self.string = text; }

#else
// iOS implementation
- (NSString*)string { return self.text; }
- (void)setString:(NSString*)string { self.text = string; }
#endif
```

This allows callers to use `.text` on both platforms even though the underlying property names differ (`string` on macOS, `text` on iOS).

**Pattern 2: Platform-Specific Drawing/Formatting**

[Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:606-634]() shows conditional font trait application:

```objc
- (void)applyTrait:(NSUInteger)trait range:(NSRange)range textStorage:(NSMutableAttributedString*)textStorage
{
#if TARGET_OS_IOS
    // NSLayoutManager doesn't have traits on iOS. We need to do some trickery
    NSInteger maxLength = self.delegate.text.length;
    if (NSMaxRange(range) <= maxLength && range.location != maxLength) {
        // ... iOS-specific font manipulation
        BXFont* font = [textStorage attribute:NSFontAttributeName atIndex:fontRange.location effectiveRange:nil];
        UIFontDescriptorSymbolicTraits traits = 0;
        
        if (mask_contains(trait, BXBoldFontMask)) traits |= UIFontDescriptorTraitBold;
        if (mask_contains(trait, BXItalicFontMask)) traits |= UIFontDescriptorTraitItalic;
        
        BXFont* newFont = [BeatFontSet fontWithTrait:traits font:font];
        [textStorage addAttribute:NSFontAttributeName value:newFont range:fontRange];
    }
#else
    // NSLayoutManager DOES have traits on macOS
    [textStorage applyFontTraits:trait range:range];
#endif
}
```

iOS requires manual font descriptor manipulation, while macOS can use `applyFontTraits:` directly.

**Pattern 3: UI Framework Differences**

[Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:318-326]() demonstrates conditional attribute application:

```objc
- (void)forceFormatChangesInRange:(NSRange)range
{
    #if TARGET_OS_OSX
        [self.delegate.getTextView.layoutManager addTemporaryAttribute:NSBackgroundColorAttributeName value:NSColor.clearColor forCharacterRange:range];
    #endif
    
    NSArray *lines = [self.delegate.parser linesInRange:range];
    for (Line* line in lines) {
        [self formatLine:line];
    }
}
```

The temporary attribute trick only works on macOS, so it's wrapped in a conditional.

**Pattern 4: Window/View Controller Differences**

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:555-563]() shows focus handling:

```objc
- (void)focusEditor
{
#if TARGET_OS_IOS
    [self.textView becomeFirstResponder];
#else
    [self.textView.window makeKeyWindow];
    [self.textView.window makeFirstResponder:self.textView];
#endif
}
```

iOS uses `becomeFirstResponder`, while macOS requires window manipulation.

**Conditional Compilation Best Practices in Beat**

| Practice | Example | Benefit |
|----------|---------|---------|
| Abstract in categories | `NSTextView+UX` | Single interface for both platforms |
| Minimize scope | Only wrap necessary lines | Easier to read/maintain |
| Document differences | Comments explaining why | Future maintainers understand intent |
| Test both paths | Build for both targets | Catch platform-specific bugs early |
| Use type aliases | `BXColor` instead of conditionals | Cleaner code |

**Sources:**
- [Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.m:10-50]()
- [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:318-326]()
- [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:606-634]()
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:555-563]()

---

## Text View Abstraction

Text view abstraction is critical because `NSTextView` (macOS) and `UITextView` (iOS) have different APIs despite similar functionality. Beat uses categories to provide a unified interface.

**Text View API Normalization**

```mermaid
graph TB
    subgraph "Shared Code Usage"
        SharedCode["Shared Components:<br/>BeatEditorFormatting<br/>BeatTextIO<br/>Plugins"]
        CommonAPI["Common API:<br/>• .text<br/>• .string<br/>• .attributedText<br/>• .attributedString"]
    end
    
    subgraph "Platform Categories"
        NSTextViewUX["NSTextView+UX (macOS)<br/>Maps:<br/>• text → string<br/>• attributedText → attributedString"]
        
        UITextViewUX["UITextView+UX (iOS)<br/>Maps:<br/>• string → text<br/>• attributedString → attributedText"]
    end
    
    subgraph "Native APIs"
        NSTextView["NSTextView<br/>• string property<br/>• attributedString property"]
        
        UITextView["UITextView<br/>• text property<br/>• attributedText property"]
    end
    
    SharedCode --> CommonAPI
    CommonAPI -->|macOS| NSTextViewUX
    CommonAPI -->|iOS| UITextViewUX
    NSTextViewUX --> NSTextView
    UITextViewUX --> UITextView
```

The categories provide bidirectional property mapping:

[Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.m:17-46]()

**macOS Implementation:**
```objc
#if TARGET_OS_OSX
- (NSString*)text { return self.string; }
- (void)setText:(NSString *)text { self.string = text; }
- (NSAttributedString*)attributedText { return self.attributedString; }
- (void)setAttributedText:(NSAttributedString*)text { [self.textStorage setAttributedString:text]; }
```

**iOS Implementation:**
```objc
#else
- (NSString*)string { return self.text; }
- (void)setString:(NSString*)string { self.text = string; }
- (NSAttributedString*)attributedString { return self.attributedText; }
- (void)setAttributedString:(NSAttributedString*)string { [self setAttributedText:string]; }
#endif
```

This allows code in `BeatDocumentBaseController` to access text uniformly:

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:602-613]()

```objc
- (NSString *)text
{
    if (!NSThread.isMainThread) return self.attrTextCache.string;
    return self.textView.text;  // Works on both platforms
}

- (void)setText:(NSString *)text
{
    if (self.textView == nil) self.contentBuffer = text;
    else [self.textView setText:text];  // Works on both platforms
}
```

**BXTextView Type Alias**

The `BXTextView` alias is defined in compatibility headers to resolve to the correct type:

```objc
#if TARGET_OS_OSX
    typedef NSTextView BXTextView;
#else
    typedef UITextView BXTextView;
#endif
```

This allows shared code to declare text views generically:

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:188]()

```objc
@property (nonatomic, weak) IBOutlet BXTextView* _Nullable textView;
```

**Sources:**
- [Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.h:1-30]()
- [Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.m:1-50]()
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:602-613]()
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:188]()

---

## Formatting System Compatibility

The `BeatEditorFormatting` class demonstrates sophisticated cross-platform formatting. It abstracts platform differences in font application, trait manipulation, and text storage management.

**Font Application Strategy**

```mermaid
graph TB
    subgraph "Formatting Request"
        FormatLine["formatLine:<br/>Apply bold/italic"]
    end
    
    subgraph "Platform Detection"
        ApplyTrait["applyTrait:range:"]
        CheckPlatform{"TARGET_OS_IOS?"}
    end
    
    subgraph "macOS Path"
        MacTraits["NSLayoutManager<br/>applyFontTraits:range:"]
    end
    
    subgraph "iOS Path"
        iOSTraits["Manual Font Descriptor<br/>UIFontDescriptorSymbolicTraits<br/>Create new font"]
    end
    
    subgraph "Result"
        TextStorage["NSTextStorage<br/>Updated with styled font"]
    end
    
    FormatLine --> ApplyTrait
    ApplyTrait --> CheckPlatform
    CheckPlatform -->|YES| iOSTraits
    CheckPlatform -->|NO| MacTraits
    iOSTraits --> TextStorage
    MacTraits --> TextStorage
```

**Inline Formatting Application**

[Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:541-604]() shows how inline formatting (bold, italic, underline) is applied:

```objc
- (void)applyInlineFormatting:(Line*)line reset:(bool)reset textStorage:(NSMutableAttributedString*)textStorage
{
    // ... setup code ...
    
    // Apply style from stylesheet if defined
    if (style.bold) [self applyTrait:BXBoldFontMask range:line.textRange textStorage:textStorage];
    if (style.italic) [self applyTrait:BXItalicFontMask range:line.textRange textStorage:textStorage];
    
    // Italic for notes
    [line.noteRanges enumerateRangesInRange:range options:0 usingBlock:^(NSRange range, BOOL * _Nonnull stop) {
        NSRange globalRange = NSMakeRange(line.position + range.location, range.length);
        [self applyTrait:BXItalicFontMask range:globalRange textStorage:textStorage];
    }];
    
    // Bold/italic ranges from inline markup
    [line.italicRanges enumerateRangesInRange:range options: 0 usingBlock:^(NSRange range, BOOL * _Nonnull stop) {
        NSRange globalRange = NSMakeRange(line.position + range.location, range.length);
        [self applyTrait:BXItalicFontMask range:globalRange textStorage:textStorage];
    }];
    // ... more formatting
}
```

The trait application method then handles platform differences:

[Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:606-634]()

```objc
- (void)applyTrait:(NSUInteger)trait range:(NSRange)range textStorage:(NSMutableAttributedString*)textStorage
{
#if TARGET_OS_IOS
    // iOS requires manual font descriptor manipulation
    NSInteger maxLength = self.delegate.text.length;
    if (NSMaxRange(range) <= maxLength && range.location != maxLength) {
        NSRange fontRange = range;
        unichar firstChar = [textStorage.string characterAtIndex:range.location];
        bool fullWidthPunctuation = (firstChar >= 0xFF01 && firstChar <= 0xFF60);
        
        if (fullWidthPunctuation) {
            fontRange.location += 1;
            fontRange.length -= 1;
        }
        
        BXFont* font = [textStorage attribute:NSFontAttributeName atIndex:fontRange.location effectiveRange:nil];
        UIFontDescriptorSymbolicTraits traits = 0;
        
        if (mask_contains(trait, BXBoldFontMask)) traits |= UIFontDescriptorTraitBold;
        if (mask_contains(trait, BXItalicFontMask)) traits |= UIFontDescriptorTraitItalic;
        
        BXFont* newFont = [BeatFontSet fontWithTrait:traits font:font];
        [textStorage addAttribute:NSFontAttributeName value:newFont range:fontRange];
    }
#else
    // macOS can use layout manager directly
    [textStorage applyFontTraits:trait range:range];
#endif
}
```

**Paragraph Style Compatibility**

Paragraph styles are fully cross-platform since `NSMutableParagraphStyle` exists on both platforms:

[Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:118-229]()

```objc
- (NSMutableParagraphStyle*)paragraphStyleFor:(Line*)line
{
    // ... determine line type and style ...
    
    NSMutableParagraphStyle *style = NSMutableParagraphStyle.new;
    
    // Set line height (works on both platforms)
    style.minimumLineHeight = lineHeight;
    style.maximumLineHeight = lineHeight;
    style.lineHeightMultiple = elementStyle.lineHeightMultiplier;
    style.alignment = elementStyle.textAlignment;
    
    // Set margins/indents (works on both platforms)
    style.firstLineHeadIndent = leftMargin + elementStyle.firstLineIndent;
    style.headIndent = leftMargin + elementStyle.indent;
    style.tailIndent = rightMargin;
    
    return style;
}
```

**Sources:**
- [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:541-604]()
- [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:606-634]()
- [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:118-229]()

---

## Theme System Compatibility

The theme system uses `DynamicColor` objects that store both light and dark variants, working identically on both platforms. However, theme *application* differs between macOS and iOS.

**Theme Application Flow**

```mermaid
graph TB
    subgraph "Theme Manager (Shared)"
        ThemeManager["ThemeManager.sharedManager<br/>• BeatTheme theme<br/>• DynamicColor properties"]
        DynamicColors["DynamicColor Objects:<br/>• textColor<br/>• backgroundColor<br/>• caretColor<br/>• etc."]
    end
    
    subgraph "Platform-Specific Application"
        MacUpdate["Document+ThemesAndAppearance.m<br/>updateUIColors()"]
        iOSUpdate["iOS Theme Application<br/>updateUIColors()"]
    end
    
    subgraph "macOS-Specific"
        WindowAppearance["NSWindow.appearance<br/>NSAppearanceNameDarkAqua<br/>NSAppearanceNameAqua"]
        MacViews["Update Views:<br/>• marginView<br/>• outlineBackgroundView<br/>• sideBarTabs"]
    end
    
    subgraph "iOS-Specific"
        TraitCollection["UITraitCollection<br/>userInterfaceStyle"]
        iOSViews["Update Views:<br/>• iOS-specific views"]
    end
    
    ThemeManager --> DynamicColors
    DynamicColors -->|macOS| MacUpdate
    DynamicColors -->|iOS| iOSUpdate
    
    MacUpdate --> WindowAppearance
    MacUpdate --> MacViews
    
    iOSUpdate --> TraitCollection
    iOSUpdate --> iOSViews
```

**DynamicColor Structure (Shared)**

The `DynamicColor` class is fully shared and handles automatic color selection based on appearance:

```objc
@interface DynamicColor : NSObject
@property (nonatomic) NSColor* lightColor;  // or UIColor on iOS
@property (nonatomic) NSColor* darkColor;
@end
```

When accessed, colors automatically resolve to the correct variant based on system appearance.

**macOS Theme Application**

[Beat/Document Controller/Document Extensions/Document+ThemesAndAppearance.m:40-96]() shows macOS-specific theme updates:

```objc
- (void)updateUIColors
{
    if (self.documentWindow.frame.size.height == 0 || self.documentWindow.frame.size.width == 0) return;

    if (@available(macOS 10.14, *)) {
        // Force the whole window into dark mode
        self.documentWindow.appearance = [NSAppearance appearanceNamed:(self.isDark) ? NSAppearanceNameDarkAqua : NSAppearanceNameAqua];
        self.documentWindow.viewsNeedDisplay = true;
    } else {
        // Manually redraw everything on older systems
        [self.documentWindow setViewsNeedDisplay:true];
        [self.backgroundView setNeedsDisplay:true];
        [self.textScrollView setNeedsDisplay:true];
        [self.marginView setNeedsDisplay:true];
        // ... more manual redraws
    }
    
    // Update specific view colors
    ThemeManager* tm = ThemeManager.sharedManager;
    NSColor *bgColor = ([self isDark]) ? tm.outlineBackground.darkColor : tm.outlineBackground.lightColor;
    self.backgroundView.layer.backgroundColor = bgColor.CGColor;
    
    // ... more view updates
}
```

macOS can force the entire window into a specific appearance mode, causing all system controls to automatically update their appearance.

**Theme Update Propagation**

[Beat/User Interface Views/Theme Editor/ThemeEditor.m:224-233]() shows how theme changes propagate to all documents:

```objc
- (void)updateAllDocuments
{
    for (Document* doc in NSDocumentController.sharedDocumentController.documents) {
        [doc updateThemeAndReformat:_typesRequiringUpdate];
    }
    
    [_typesRequiringUpdate removeAllObjects];
}
```

The `updateThemeAndReformat:` method only reformats lines of types that actually changed color:

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:473-501]()

```objc
- (void)updateThemeAndReformat:(NSArray*)types
{
    bool formatText = false;
    
    // First update all basic elements
    [self updateTheme];
    
    // Now, let's reformat the needed types
    for (Line* line in self.parser.lines)
    {
        if (formatText) {
            [self.formatting refreshRevisionTextColorsInRange:line.range];
        }
        
        bool reformat = false;
        
        if ([types containsObject:@"text"] ||
            [types containsObject:line.typeName] ||
            ([types containsObject:@"omit"] && line.omittedRanges.count > 0) ||
            ([types containsObject:@"note"] && line.noteRanges.count) ||
            ([types containsObject:@"macro"] && line.macroRanges.count)
            ) {
            reformat = true;
        }
        
        if (reformat) [self.formatting setTextColorFor:line];
    }
}
```

This optimization prevents full document reformatting when only specific element colors change (e.g., only dialogue color changed, so only reformat dialogue lines).

**Sources:**
- [Beat/Document Controller/Document Extensions/Document+ThemesAndAppearance.m:40-96]()
- [Beat/User Interface Views/Theme Editor/ThemeEditor.m:224-233]()
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:473-501]()

---

## Summary

Beat achieves cross-platform compatibility through a layered approach:

1. **Type Aliases** (`BeatCompatibility.h`): Map platform types to common names (`BXTextView`, `BXColor`, `BXFont`)
2. **Shared Base Controller** (`BeatDocumentBaseController`): Provides common document management logic
3. **Protocol Abstraction** (`BeatEditorDelegate`): Defines platform-agnostic interfaces
4. **Platform Categories**: Organize platform-specific code into focused files
5. **Conditional Compilation**: Handle unavoidable platform differences at compile time
6. **Text View Abstraction**: Normalize `NSTextView`/`UITextView` APIs via categories
7. **Smart Formatting**: Handle font traits and styling differences transparently
8. **Theme System**: Use `DynamicColor` for automatic light/dark support

This architecture enables ~85-95% code reuse across platforms while maintaining native platform conventions and behaviors. The core frameworks (`BeatParsing`, `BeatPagination2`) are 100% shared, while UI-heavy components use categories and protocols to cleanly separate platform concerns.

---

# Page: Localization

# Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Beat/fi.lproj/MainMenu.strings
- Beat/sl.lproj/MainMenu.strings
- Beat/sv.lproj/MainMenu.strings
- en.lproj/Localizable.strings
- fi.lproj/Localizable.strings
- sl.lproj/Localizable.strings
- sv.lproj/Localizable.strings

</details>



## Purpose and Scope

This document describes Beat's localization system, which provides multi-language support for the application UI. It covers the structure of localization files, key naming conventions, supported languages, and how localized strings are organized and accessed throughout the codebase. For information about document settings and export configuration, see [Document Settings and Export Configuration](#2.3). For cross-platform UI considerations, see [Cross-Platform Compatibility](#8).

---

## Supported Languages

Beat currently supports four languages, each with its own `.lproj` directory containing localized string resources:

| Language | Code | Directory | Completeness |
|----------|------|-----------|--------------|
| English | `en` | `en.lproj/` | 100% (base) |
| Finnish | `fi` | `fi.lproj/` | ~80% |
| Swedish | `sv` | `sv.lproj/` | ~75% |
| Slovenian | `sl` | `sl.lproj/` | ~65% |

English serves as the fallback language when translations are missing in other languages. The application uses the system's standard localization API (`NSLocalizedString`) to automatically select the appropriate language based on user preferences.

**Sources:** [en.lproj/Localizable.strings:1-349](), [fi.lproj/Localizable.strings:1-299](), [sv.lproj/Localizable.strings:1-480](), [sl.lproj/Localizable.strings:1-290]()

---

## Localization File Structure

Beat's localization follows the standard macOS/iOS pattern with `.lproj` directories and `.strings` files:

```mermaid
graph TB
    App["Beat Application"]
    
    subgraph "Language Resources"
        EnLproj["en.lproj/"]
        FiLproj["fi.lproj/"]
        SvLproj["sv.lproj/"]
        SlLproj["sl.lproj/"]
    end
    
    subgraph "String Files"
        EnStrings["Localizable.strings<br/>General UI strings"]
        EnMenu["MainMenu.strings<br/>Menu item strings"]
        FiStrings["Localizable.strings"]
        FiMenu["MainMenu.strings"]
        SvStrings["Localizable.strings"]
        SvMenu["MainMenu.strings"]
        SlStrings["Localizable.strings"]
        SlMenu["MainMenu.strings"]
    end
    
    App --> EnLproj
    App --> FiLproj
    App --> SvLproj
    App --> SlLproj
    
    EnLproj --> EnStrings
    EnLproj --> EnMenu
    FiLproj --> FiStrings
    FiLproj --> FiMenu
    SvLproj --> SvStrings
    SvLproj --> SvMenu
    SlLproj --> SlStrings
    SlLproj --> SlMenu
```

**File Types:**

1. **`Localizable.strings`**: Contains general application strings (alerts, labels, buttons, tooltips)
2. **`MainMenu.strings`**: Contains XIB-generated menu item localizations, with keys matching Interface Builder object IDs

**Sources:** [en.lproj/Localizable.strings:1-10](), [Beat/fi.lproj/MainMenu.strings:1-10]()

---

## Key Naming Conventions

Localization keys follow a hierarchical dot-notation pattern that groups related strings by context and component:

```mermaid
graph LR
    Root["Localization Key"]
    
    Category["Category/Component<br/>(prefix)"]
    Item["Specific Item<br/>(suffix)"]
    
    Root --> Category
    Root --> Item
    
    subgraph "Examples"
        Ex1["'general.yes'<br/>Category: general<br/>Item: yes"]
        Ex2["'statisticsPanel.title'<br/>Category: statisticsPanel<br/>Item: title"]
        Ex3["'export.printSceneNumbers'<br/>Category: export<br/>Item: printSceneNumbers"]
    end
    
    Category -.-> Ex1
    Category -.-> Ex2
    Category -.-> Ex3
```

### Common Prefixes

| Prefix | Purpose | Example Keys |
|--------|---------|--------------|
| `general.*` | Universal UI elements | `general.yes`, `general.cancel`, `general.OK` |
| `plugins.*` | Plugin system UI | `plugins.library`, `plugins.installed`, `plugins.download` |
| `editor.*` | Editor-specific actions | `editor.setSceneNumber`, `editor.goToSceneNumber` |
| `export.*` | Export options | `export.prefix`, `export.includeRevisions` |
| `import.*` | Import operations | `import.prefix` |
| `statisticsPanel.*` | Statistics view | `statisticsPanel.title`, `statisticsPanel.averageSceneLength` |
| `revisions.*` | Revision tracking | `revisions.commitPrompt.title`, `revision.1` |
| `templates.*` | Template names/descriptions | `templates.tutorial.title`, `templates.novel.description` |
| `color.*` | Color names | `color.red`, `color.blue`, `color.none` |
| `gender.*` | Gender categories | `gender.man`, `gender.woman.plural` |
| `tag.*` | Production tags | `tag.cast`, `tag.prop`, `tag.vfx` |
| `documentSettings.*` | Document preferences | `documentSettings.style`, `documentSettings.pageSize` |

**Sources:** [en.lproj/Localizable.strings:10-25](), [en.lproj/Localizable.strings:26-49](), [en.lproj/Localizable.strings:70-89](), [en.lproj/Localizable.strings:294-306]()

---

## String Categories

### General UI Strings

Common UI elements shared across the application:

| Key | English | Usage |
|-----|---------|-------|
| `general.yes` | "Yes" | Dialog confirmations |
| `general.no` | "No" | Dialog rejections |
| `general.OK` | "OK" | Default accept button |
| `general.cancel` | "Cancel" | Default cancel button |
| `general.undo` | "Undo" | Undo action |
| `general.redo` | "Redo" | Redo action |
| `general.close` | "Close" | Close window/dialog |
| `general.untitled` | "Untitled" | Default document name |

**Sources:** [en.lproj/Localizable.strings:10-25]()

### Plugin System Strings

Strings related to the plugin library and management:

```
"plugins.library" = "Plugin Library";
"plugins.installed" = "Installed";
"plugins.download" = "Download";
"plugins.update" = "Update";
"plugins.compatibilityWarning" = "<b>Warning</b>: This plugin might not be compatible...";
"plugins.libraryWelcome" = "<p>A selection of official plugins for Beat...</p>";
```

Note: Some plugin strings contain HTML markup for rich text formatting in web views.

**Sources:** [en.lproj/Localizable.strings:42-52]()

### Element Type Strings

Fountain element types for UI display:

```
"type.heading" = "Scene Heading";
"type.action" = "Action";
"type.character" = "Character Cue";
"type.dialogue" = "Dialogue";
"type.transition" = "Transition";
"type.lyrics" = "Lyrics";
```

**Sources:** [en.lproj/Localizable.strings:276-289]()

### Gender Categories

Used in character statistics and analysis:

```
"gender.man" = "Man";
"gender.woman" = "Woman";
"gender.other" = "Other";
"gender.unspecified" = "Unspecified";

"gender.man.plural" = "Men";
"gender.woman.plural" = "Women";
```

**Sources:** [en.lproj/Localizable.strings:57-65]()

### Production Tag Types

Categories for tagging screenplay elements:

```
"tag.cast" = "Cast";
"tag.prop" = "Props";
"tag.costume" = "Costume";
"tag.makeup" = "Makeup";
"tag.vfx" = "VFX";
"tag.sfx" = "Special effects";
"tag.music" = "Music";
"tag.animal" = "Animal";
"tag.extras" = "Extras";
"tag.vehicle" = "Vehicle";
```

**Sources:** [en.lproj/Localizable.strings:294-303]()

### Color Names

Localized color names for scene/character highlighting:

```
"color.red" = "Red";
"color.green" = "Green";
"color.blue" = "Blue";
"color.pink" = "Pink";
"color.yellow" = "Yellow";
"color.orange" = "Orange";
```

**Sources:** [en.lproj/Localizable.strings:101-116]()

### Revision Generation Labels

Revision levels displayed in UI:

```
"revision.1" = "First";
"revision.2" = "Second";
"revision.3" = "Third";
...
"revision.8" = "Eighth";
```

**Sources:** [en.lproj/Localizable.strings:118-125]()

---

## Menu Localization

Menu items are localized separately in `MainMenu.strings` files, which are generated from Interface Builder XIB files. These use object IDs as keys:

```
/* Class = "NSMenuItem"; title = "Print..."; ObjectID = "30L-NJ-b29"; */
"30L-NJ-b29.title" = "Tulosta…";

/* Class = "NSMenuItem"; title = "Save As…"; ObjectID = "Bw7-FT-i3A"; */
"Bw7-FT-i3A.title" = "Tallenna nimellä…";
```

The comments include the original English title and Interface Builder class for reference.

**Sources:** [Beat/fi.lproj/MainMenu.strings:29-30](), [Beat/fi.lproj/MainMenu.strings:121-122]()

---

## Localization Lookup Flow

The following diagram shows how the application retrieves localized strings at runtime:

```mermaid
flowchart TD
    CodeCall["Code calls<br/>NSLocalizedString(@'key', nil)"]
    
    GetLocale["Get user's preferred language<br/>from system settings"]
    
    LookupLproj["Look in language.lproj/<br/>Localizable.strings"]
    
    FindKey{"Key exists<br/>in file?"}
    
    ReturnLocalized["Return localized string<br/>from language.lproj"]
    
    FallbackEn["Fallback to en.lproj/<br/>Localizable.strings"]
    
    ReturnKey["Return key itself<br/>(no translation found)"]
    
    CodeCall --> GetLocale
    GetLocale --> LookupLproj
    LookupLproj --> FindKey
    FindKey -->|Yes| ReturnLocalized
    FindKey -->|No| FallbackEn
    FallbackEn --> ReturnKey
```

### Example Code Usage

In the codebase, localized strings are accessed using the standard `NSLocalizedString` macro:

```objective-c
// Simple string lookup
NSString *yesText = NSLocalizedString(@"general.yes", nil);

// String with comment for translators
NSString *warning = NSLocalizedString(@"plugins.compatibilityWarning", 
                                     @"Warning shown when plugin may be incompatible");

// Usage in alert
NSAlert *alert = [[NSAlert alloc] init];
alert.messageText = NSLocalizedString(@"language.alert", nil);
alert.informativeText = NSLocalizedString(@"language.informative", nil);
[alert addButtonWithTitle:NSLocalizedString(@"general.OK", nil)];
```

For menu items defined in XIB files, Interface Builder automatically generates `MainMenu.strings` entries that localize the title properties using the object ID as the key.

**Sources:** [en.lproj/Localizable.strings:36-37]()

---

## Key Organization by Feature Area

```mermaid
graph TB
    subgraph "Core UI"
        General["general.*<br/>yes, no, cancel, OK"]
        Launch["launch.*<br/>newDocument.subtitle<br/>tutorial.subtitle"]
    end
    
    subgraph "Editor Features"
        Editor["editor.*<br/>setSceneNumber<br/>goToSceneNumber"]
        Force["force.*<br/>character, heading, action"]
        Mode["mode.*<br/>taggingMode, reviewMode"]
    end
    
    subgraph "Document Management"
        Export["export.*<br/>prefix, includeRevisions"]
        Import["import.*<br/>prefix"]
        Backup["backup.*<br/>revertToSaved, backupVault"]
    end
    
    subgraph "Analysis Tools"
        Stats["statisticsPanel.*<br/>title, averageSceneLength"]
        CardView["cardView.*<br/>noScenes, print"]
        Timeline["timer.*<br/>start, reset"]
    end
    
    subgraph "Revision System"
        Revisions["revisions.*<br/>commitPrompt.title"]
        RevisionMode["revisionMode.*<br/>reviseLine, clearSelection"]
        RevisionNums["revision.1 through revision.8"]
    end
    
    subgraph "Content Types"
        Types["type.*<br/>heading, action, dialogue"]
        Colors["color.*<br/>red, blue, green"]
        Gender["gender.*<br/>man, woman, other"]
        Tags["tag.*<br/>cast, prop, vfx"]
    end
    
    subgraph "Templates"
        Templates["templates.*<br/>tutorial.title<br/>novel.description"]
    end
    
    subgraph "Extensions"
        Plugins["plugins.*<br/>library, installed, update"]
    end
```

**Sources:** [en.lproj/Localizable.strings:10-349]()

---

## Template and Tutorial Localization

Templates and tutorials have structured localization with title and description pairs:

```
"templates.tutorial.title" = "Tutorial";
"templates.tutorial.description" = "Quickstart guide to Beat!";

"templates.outliningTutorial.title" = "Outlining Tutorial";
"templates.outliningTutorial.description" = "Learn more advanced outlining tricks";

"templates.comicBook.title" = "Comic Book";
"templates.comicBook.description" = "A simple comic book template";

"templates.novel.title" = "Novel";
"templates.novel.description" = "Bare-bones novel template";
```

These appear in the template selector UI and help users choose appropriate starting points for different types of writing.

**Sources:** [en.lproj/Localizable.strings:169-191]()

---

## Export and Print Settings

Export-related strings control option labels in export dialogs:

```
"export.includeInvisibleElements" = "Include Invisible Elements";
"export.printSections" = "Sections";
"export.printSynopsis" = "Synopsis";
"export.printNotes" = "Notes";
"export.printSceneNumbers" = "Scene Numbers";
"export.includeRevisions" = "Include Revision Markers";
"export.highlightRevisions" = "Highlight Revisions";
"export.highlightRevisions.none" = "None";
"export.highlightRevisions.text" = "Text Color";
"export.highlightRevisions.background" = "Background Color";
```

These strings appear in `BeatPrintDialog` and export view controllers to configure PDF generation and printing options.

**Sources:** [en.lproj/Localizable.strings:203-346]()

---

## Document Settings Strings

Document-level settings have dedicated localization keys:

```
"documentSettings.title" = "Document Settings";
"documentSettings.style" = "Style";
"documentSettings.pageSize" = "Page Size";
"documentSettings.firstSceneNumber" = "First Scene Number";
"documentSettings.firstPageNumber" = "First Page Number";
"documentSettings.pageNumberingMode" = "Page Numbering Starts at...";

"pagination.pageNumberingMode.anyContent" = "Any Content";
"pagination.pageNumberingMode.firstScene" = "First Scene";
"pagination.pageNumberingMode.forcedPageBreak" = "First Forced Page Break";
```

These appear in document settings panels and are stored in `BeatDocumentSettings` objects.

**Sources:** [en.lproj/Localizable.strings:249-261]()

---

## Special String Formatting

### HTML in Strings

Some strings contain HTML markup for display in `WKWebView` components:

```
"plugins.compatibilityWarning" = "<b>Warning</b>: This plugin might not be compatible...";

"plugins.libraryWelcome" = "<p>A selection of official plugins for Beat...</p>\
   <p class='small gray'>Click on the folder icon to manually manage...</p>";
```

The plugin library UI (`BeatPluginLibraryView`) renders these strings with HTML formatting.

**Sources:** [en.lproj/Localizable.strings:49-52]()

### Multi-line Strings

Line breaks in strings are handled with escape sequences:

```
"timer.charactersTyped" = "characters\ntyped";
```

**Sources:** [en.lproj/Localizable.strings:164]()

---

## Language-Specific Considerations

### Finnish Localization

Finnish translations include language-specific grammar:

```
"statistics.lines" = "repliikkiä";  // lines (partitive case)
"statistics.scenes" = "kohtausta";   // scenes (partitive case)
```

**Sources:** [fi.lproj/Localizable.strings:59-60]()

### Swedish Localization

Swedish uses specific terminology for film/screenplay concepts:

```
"force.heading" = "Scenhuvud";        // Scene heading
"force.action" = "Scenbeskrivning";   // Action/scene description
"statisticsPanel.locations.interior" = "Interiör";
"statisticsPanel.locations.exterior" = "Exteriör";
```

**Sources:** [sv.lproj/Localizable.strings:87-88](), [sv.lproj/Localizable.strings:262-265]()

### Slovenian Localization

Slovenian includes dual number forms and specific screenplay terminology:

```
"force.heading" = "Naslov prizora";    // Scene heading
"gender.woman.plural" = "Ženske";      // Women (plural)
"statisticsPanel.locations.interior" = "Interier";
```

**Sources:** [sl.lproj/Localizable.strings:129](), [sl.lproj/Localizable.strings:59](), [sl.lproj/Localizable.strings:80]()

---

## Adding New Localizations

To add support for a new language:

1. **Create `.lproj` directory** named with the ISO 639-1 language code (e.g., `de.lproj` for German)

2. **Copy English base files:**
   - Copy `en.lproj/Localizable.strings` to `newlang.lproj/Localizable.strings`
   - Copy `Beat/en.lproj/MainMenu.strings` to `Beat/newlang.lproj/MainMenu.strings`

3. **Translate string values** (right side of equals sign), preserving:
   - Key names (left side)
   - Format specifiers (`%@`, `%d`, etc.) if present
   - HTML tags in plugin strings
   - Line breaks (`\n`)

4. **Update project file** to include new `.lproj` directories in build settings

5. **Test fallback behavior** - untranslated keys should fall back to English

### Translation Priority

Focus on these high-frequency strings first:

1. `general.*` - Used throughout the app
2. `editor.*` - Core editing functions
3. `type.*` - Element type names visible in UI
4. Menu items in `MainMenu.strings`
5. `export.*` and `print.*` - Export dialogs
6. `plugins.*` - Plugin system
7. `templates.*` - Template descriptions

**Sources:** [en.lproj/Localizable.strings:1-349](), [Beat/fi.lproj/MainMenu.strings:1-646]()

---

# Page: Document Lifecycle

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