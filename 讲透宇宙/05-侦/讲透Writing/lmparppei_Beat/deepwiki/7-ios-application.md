<!-- source: DeepWiki mcp.deepwiki.com · repo lmparppei/Beat · page 7 iOS Application · fetched 2026-11-12 -->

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

