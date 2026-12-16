<!-- source: DeepWiki mcp.deepwiki.com · repo loerting/dalvikus · page 2 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composeApp/src/commonMain/composeResources/values/strings.xml](composeApp/src/commonMain/composeResources/values/strings.xml)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/RightPanel.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/RightPanel.kt)
- [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tabs/TabContentRenderer.kt](composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tabs/TabContentRenderer.kt)

</details>



This document covers the Dalvikus user interface architecture, including the main application window layout, navigation system, panel structure, and content rendering. It focuses on the Compose Multiplatform implementation that provides the primary user interaction layer for Android reverse engineering operations.

For information about specific editor functionality and text editing features, see [Code Editor System](#3). For details about APK file browsing and tree navigation, see [File Tree and Navigation](#2.2).

## Application Window Architecture

The Dalvikus UI is built around a scaffold-based layout with a top application bar, navigation rail, and split-pane content area. The main application structure centers on the `App` composable function which orchestrates all UI components.

### Main Application Structure

```mermaid
graph TB
    App["App()"] --> Scaffold["Scaffold"]
    Scaffold --> TopBar["TopBar()"]
    Scaffold --> Content["Content()"] 
    Scaffold --> SnackbarHost["SnackbarHost"]
    
    Content --> Row["Row Layout"]
    Row --> NavColumn["Navigation Column"]
    Row --> SplitPane["HorizontalSplitPane"]
    
    NavColumn --> NavigationRail["NavigationRail"]
    NavigationRail --> NavItems["Navigation Items"]
    NavigationRail --> SearchButton["Search Button"]
    NavigationRail --> TreeButton["Tree Toggle Button"]
    
    SplitPane --> LeftPanel["Left Panel (Tree)"]
    SplitPane --> RightPanel["Right Panel (Content)"]
    
    LeftPanel --> LeftPanelContent["LeftPanelContent()"]
    RightPanel --> RightPanelContent["RightPanelContent()"]
```

The application uses a `Scaffold` with `HazeState` for visual effects and integrates a snackbar system for user feedback. The layout employs a split-pane design with animated transitions.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:64-122](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:162-282]()

### Navigation System

The navigation is implemented through a `NavigationRail` with predefined navigation items stored in a list structure:

| Navigation Item | Icon | String Resource | Purpose |
|----------------|------|----------------|---------|
| `Editor` | `Icons.Default.Edit` | `nav_editor` | Code editing interface |
| `Decompiler` | `Icons.Default.Coffee` | `nav_decompiler` | Decompiled code view |
| `Resources` | `Icons.Default.ThreadUnread` | `nav_resources` | APK resource browser |
| `Packaging` | `Icons.Default.Key` | `nav_signing` | APK signing and deployment |
| `Settings` | `Icons.Default.Settings` | `nav_settings` | Application configuration |

```mermaid
graph LR
    selectedNavItem["selectedNavItem (global state)"] --> RightPanelContent["RightPanelContent()"]
    
    NavItems["navItems list"] --> NavigationRail["NavigationRail"]
    NavigationRail --> NavRailItem1["Editor"]
    NavigationRail --> NavRailItem2["Decompiler"] 
    NavigationRail --> NavRailItem3["Resources"]
    NavigationRail --> NavRailItem4["Packaging"]
    NavigationRail --> NavRailItem5["Settings"]
    
    NavRailItem1 --> UpdateState["onClick: selectedNavItem = item.key"]
    NavRailItem2 --> UpdateState
    NavRailItem3 --> UpdateState
    NavRailItem4 --> UpdateState
    NavRailItem5 --> UpdateState
    
    UpdateState --> RightPanelContent
```

The navigation state is managed through a global `selectedNavItem` variable that controls which content view is displayed in the right panel.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:167-173](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:194-204](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:160]()

## Panel Layout System

### Split Pane Implementation

The main content area uses `HorizontalSplitPane` with animated positioning to show/hide the left panel containing the file tree:

```mermaid
graph TB
    HorizontalSplitPane["HorizontalSplitPane"] --> FirstPane["first(minSize: 200.dp or 0.dp)"]
    HorizontalSplitPane --> SecondPane["second(minSize: 400.dp)"]
    
    FirstPane --> AnimatedVisibility["AnimatedVisibility(visible: showTree)"]
    AnimatedVisibility --> Card["Card(surfaceContainerLow)"]
    Card --> LeftPanelContent["LeftPanelContent()"]
    
    SecondPane --> RightPanelContent["RightPanelContent()"]
    
    showTree["showTree state"] --> AnimatedVisibility
    showTree --> animatedSplit["animatedSplit (0f or 0.25f)"]
    animatedSplit --> splitPaneState["splitPaneState.positionPercentage"]
```

The split pane position animates between 0% (hidden) and 25% (visible) based on the `showTree` state, with smooth transitions using `animateFloatAsState`.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:250-278](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:174-175]()

### Right Panel Content Routing

The right panel uses `AnimatedContent` to switch between different views based on the selected navigation item:

```mermaid
graph LR
    RightPanelContent["RightPanelContent()"] --> AnimatedContent["AnimatedContent(targetState: selectedNavItem)"]
    
    AnimatedContent --> EditorDecompiler["Editor/Decompiler → DefaultCard { TabView() }"]
    AnimatedContent --> ResourcesRoute["Resources → ResourcesView()"]
    AnimatedContent --> PackagingRoute["Packaging → PackagingView()"]
    AnimatedContent --> SettingsRoute["Settings → SettingsView()"]
    
    EditorDecompiler --> TabView["TabView"]
    ResourcesRoute --> ResourcesView["ResourcesView"]
    PackagingRoute --> PackagingView["PackagingView"]
    SettingsRoute --> SettingsView["SettingsView"]
```

Both "Editor" and "Decompiler" navigation items route to the same `TabView` component, which handles displaying different types of file content through tabs.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/RightPanel.kt:17-33]()

## Tab Content System

### Tab Type Rendering

The tab system supports multiple content types through the `TabContentRenderer` function:

```mermaid
graph TD
    TabContentRenderer["TabContentRenderer(tab: TabElement)"] --> WelcomeTabRoute["WelcomeTab → WelcomeView()"]
    TabContentRenderer --> CodeTabRoute["CodeTab → EditorView(tab)"]
    TabContentRenderer --> SmaliTabRoute["SmaliTab → EditorView(tab)"]
    TabContentRenderer --> ImageTabRoute["ImageTab → ImageView(tab)"]
    
    WelcomeTabRoute --> WelcomeView["WelcomeView"]
    CodeTabRoute --> EditorView1["EditorView"]
    SmaliTabRoute --> EditorView2["EditorView"]
    ImageTabRoute --> ImageView["ImageView"]
```

The renderer pattern allows different tab types to be handled by appropriate view components, with both `CodeTab` and `SmaliTab` using the same `EditorView` component.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tabs/TabContentRenderer.kt:18-28]()

### Tab Element Types

| Tab Type | Purpose | Renderer Component |
|----------|---------|-------------------|
| `WelcomeTab` | Application introduction | `WelcomeView()` |
| `CodeTab` | Generic code editing | `EditorView(tab)` |
| `SmaliTab` | Smali assembly editing | `EditorView(tab)` |
| `ImageTab` | Image resource viewing | `ImageView(tab)` |

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/ui/tabs/TabContentRenderer.kt:20-27]()

## Top Application Bar

The top bar provides application branding, theme toggle, update notifications, and deployment actions:

```mermaid
graph LR
    TopBar["TopBar()"] --> CenterAlignedTopAppBar["CenterAlignedTopAppBar"]
    
    CenterAlignedTopAppBar --> NavigationIcon["Theme Toggle Button"]
    CenterAlignedTopAppBar --> Title["App Title & Description"]
    CenterAlignedTopAppBar --> Actions["Actions Section"]
    
    Title --> AppName["dalvikus"]
    Title --> AppDesc["Bewitch your apps."]
    
    Actions --> UpdateButton["Update Button (conditional)"]
    Actions --> DeployButton["DeployButton()"]
    
    DeployButton --> DropdownMenu["APK Selection Dropdown"]
    DropdownMenu --> ApkItems["sign_deploy_app items"]
```

The deployment functionality integrates with APK signing and ADB deployment through the top bar actions.

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:284-397](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:399-432]()

## Global UI Systems

### Drag and Drop Integration

The file tree navigation rail item implements drag and drop functionality for loading APK files:

```mermaid
graph TB
    TreeButton["Files Navigation Item"] --> DragAndDropTarget["dragAndDropTarget modifier"]
    DragAndDropTarget --> TreeDragAndDropTarget["TreeDragAndDropTarget"]
    TreeDragAndDropTarget --> SnackbarManager["SnackbarManager feedback"]
    TreeDragAndDropTarget --> FileValidation["File type validation"]
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:242-246](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:181-182]()

### Keyboard Shortcuts

Global keyboard shortcuts are mapped through the `keyActionMap`:

| Shortcut | Action | Implementation |
|----------|--------|---------------|
| `shortcutToggleEditorDecompiler` | Toggle between Editor/Decompiler views | Updates `selectedNavItem` |
| `shortcutTreeAdd` | Show file add dialog | Sets `showTreeAddFileDialog = true` |

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:434-443]()

### Snackbar System

User feedback is managed through a centralized `SnackbarManager` with localized resources:

```mermaid
graph LR
    SnackbarResources["SnackbarResources"] --> SnackbarManager["SnackbarManager"]
    SnackbarManager --> SnackbarHostState["SnackbarHostState"]
    SnackbarHostState --> SnackbarHost["SnackbarHost in Scaffold"]
    
    LocalSnackbarManager["LocalSnackbarManager"] --> ComponentAccess["Component access via LocalSnackbarManager.current"]
```

Sources: [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:125-149](), [composeApp/src/commonMain/kotlin/me/lkl/dalvikus/App.kt:130-139]()

---

