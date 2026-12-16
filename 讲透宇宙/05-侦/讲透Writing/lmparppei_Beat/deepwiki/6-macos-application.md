<!-- source: DeepWiki mcp.deepwiki.com · repo lmparppei/Beat · page 6 macOS Application · fetched 2026-11-12 -->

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

