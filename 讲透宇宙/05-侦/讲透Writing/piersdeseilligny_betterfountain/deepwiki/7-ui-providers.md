<!-- source: DeepWiki mcp.deepwiki.com · repo piersdeseilligny/betterfountain · page 7 UI Providers · fetched 2026-11-12 -->

# UI Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- package.json
- src/extension.ts
- src/providers/Outline.ts

</details>



## Purpose and Scope

This document provides an overview of the UI provider system in BetterFountain, which integrates custom views into VS Code's interface. These providers display screenplay structure, characters, locations, commands, and reference information in the Activity Bar sidebar. The system consists of four tree view providers and one webview view provider that consume parsed screenplay data and present it through VS Code's native UI components.

For detailed implementation of the outline tree structure, see [Outline Provider](#7.1). For character and location tracking systems, see [Characters and Locations Providers](#7.2). For the commands list and cheatsheet webview, see [Commands and Cheatsheet Views](#7.3). For information about other webview panels (statistics, previews), see [Statistics System](#6) and [Preview Systems](#5).

**Sources:** [src/extension.ts:1-347]()

## Provider Architecture Overview

The following diagram illustrates the complete provider ecosystem and how it integrates with VS Code's extension points:

```mermaid
graph TB
    subgraph VSCode["VS Code Extension Points"]
        ActivityBar["Activity Bar<br/>fountain-view container"]
        ViewsAPI["Views API<br/>registerTreeDataProvider"]
        WebviewAPI["Webview API<br/>registerWebviewViewProvider"]
    end
    
    subgraph Providers["Provider Implementations"]
        OutlineProvider["FountainOutlineTreeDataProvider<br/>fountain-outline view"]
        CharProvider["FountainCharacterTreeDataProvider<br/>fountain-characters view"]
        LocProvider["FountainLocationTreeDataProvider<br/>fountain-locations view"]
        CmdProvider["FountainCommandTreeDataProvider<br/>fountain-commands view"]
        CheatProvider["FountainCheatSheetWebviewViewProvider<br/>fountain-cheatsheet view"]
    end
    
    subgraph DataSources["Data Sources"]
        ParsedDocs["parsedDocuments Map"]
        ActiveDoc["activeParsedDocument()"]
        Config["FountainUIPersistence"]
    end
    
    subgraph Registration["Registration Functions"]
        RegOutline["registerOutlineTreeView()"]
        RegChars["registerCharactersTreeView()"]
        RegLocs["registerLocationsTreeView()"]
        RegCmds["registerCommandTreeView()"]
        RegCheat["registerCheatsheetWebView()"]
    end
    
    ActivityBar --> ViewsAPI
    ActivityBar --> WebviewAPI
    
    ViewsAPI --> OutlineProvider
    ViewsAPI --> CharProvider
    ViewsAPI --> LocProvider
    ViewsAPI --> CmdProvider
    WebviewAPI --> CheatProvider
    
    RegOutline --> OutlineProvider
    RegChars --> CharProvider
    RegLocs --> LocProvider
    RegCmds --> CmdProvider
    RegCheat --> CheatProvider
    
    OutlineProvider --> ActiveDoc
    CharProvider --> ActiveDoc
    LocProvider --> ActiveDoc
    CmdProvider -.->|static data| CmdProvider
    
    ActiveDoc --> ParsedDocs
    OutlineProvider --> Config
    
    ParsedDocs -.->|update trigger| OutlineProvider
    ParsedDocs -.->|update trigger| CharProvider
    ParsedDocs -.->|update trigger| LocProvider
```

**Sources:** [src/extension.ts:42-150](), [package.json:60-92]()

## Provider Types

### Tree View Providers

BetterFountain implements four tree view providers that extend VS Code's `TreeDataProvider` interface:

| Provider Class | View ID | Purpose | Update Trigger |
|---|---|---|---|
| `FountainOutlineTreeDataProvider` | `fountain-outline` | Displays screenplay structure (sections, scenes, notes, synopses) | `parseDocument()` |
| `FountainCharacterTreeDataProvider` | `fountain-characters` | Lists characters with scene appearances and dialogue counts | `parseDocument()` |
| `FountainLocationTreeDataProvider` | `fountain-locations` | Lists locations from scene headers | `parseDocument()` |
| `FountainCommandTreeDataProvider` | `fountain-commands` | Static list of available Fountain commands | N/A (static) |

All tree providers implement the standard `vscode.TreeDataProvider<vscode.TreeItem>` interface with methods:
- `getTreeItem(element)`: Returns the tree item representation
- `getChildren(element?)`: Returns child items for a given element
- `getParent(element)`: Returns parent item (required for `reveal()` functionality)

**Sources:** [src/extension.ts:42-45](), [package.json:69-92]()

### Webview View Provider

The cheatsheet provider differs from tree providers by rendering HTML content:

**`FountainCheatSheetWebviewViewProvider`**: Displays Fountain syntax reference as an interactive webview embedded in the sidebar. Unlike panel webviews (statistics, previews), this webview view is constrained to the sidebar and cannot be moved to the editor area.

**Sources:** [src/extension.ts:19,127-130](), [package.json:87-91]()

## Registration and Initialization

Providers are registered during extension activation through dedicated registration functions:

```mermaid
sequenceDiagram
    participant Activate as "activate(context)"
    participant VSCode as "VS Code API"
    participant Providers as "Provider Instances"
    
    Note over Activate: Extension Activation
    
    Activate->>Providers: new FountainOutlineTreeDataProvider()
    Activate->>Providers: new FountainCharacterTreeDataProvider()
    Activate->>Providers: new FountainLocationTreeDataProvider()
    Activate->>Providers: new FountainCommandTreeDataProvider()
    
    Activate->>Activate: registerOutlineTreeView()
    Activate->>VSCode: window.registerTreeDataProvider("fountain-outline", ...)
    Activate->>VSCode: window.createTreeView("fountain-outline", {...})
    Note over Activate: TreeView stored in provider.treeView
    
    Activate->>Activate: registerCharactersTreeView()
    Activate->>VSCode: window.registerTreeDataProvider("fountain-characters", ...)
    Activate->>VSCode: window.createTreeView("fountain-characters", {showCollapseAll: true})
    
    Activate->>Activate: registerLocationsTreeView()
    Activate->>VSCode: window.registerTreeDataProvider("fountain-locations", ...)
    Activate->>VSCode: window.createTreeView("fountain-locations", {showCollapseAll: true})
    
    Activate->>Activate: registerCommandTreeView()
    Activate->>VSCode: window.registerTreeDataProvider("fountain-commands", ...)
    Activate->>VSCode: window.createTreeView("fountain-commands", ...)
    
    Activate->>Activate: registerCheatsheetWebView()
    Activate->>Providers: new FountainCheatSheetWebviewViewProvider(extensionUri)
    Activate->>VSCode: window.registerWebviewViewProvider("fountain-cheatsheet", ...)
```

**Key Implementation Details:**

The outline provider stores its `TreeView` reference for programmatic control:
```typescript
// From registerOutlineTreeView()
outlineViewProvider.treeView = vscode.window.createTreeView("fountain-outline", { 
    treeDataProvider: outlineViewProvider, 
    showCollapseAll: true 
});
```

This stored reference enables the `reveal()` command to navigate the tree programmatically [src/extension.ts:91-94]().

Characters and locations providers include `showCollapseAll: true` to provide collapse-all toolbar buttons, useful when these trees become large with many characters or locations.

**Sources:** [src/extension.ts:59-150](), [package.json:69-92]()

## Data Flow Architecture

The following diagram shows how parsed screenplay data flows from the parser to UI providers:

```mermaid
graph LR
    subgraph Parsing["Document Parsing"]
        Doc["Fountain Document"]
        Parser["afterparser.parse()"]
        ParsedMap["parsedDocuments Map<br/>uri → parseoutput"]
    end
    
    subgraph Access["Data Access Layer"]
        ActiveFn["activeParsedDocument()"]
        Properties["parseoutput.properties"]
    end
    
    subgraph Providers["UI Providers"]
        Outline["OutlineProvider<br/>reads .structure"]
        Chars["CharactersProvider<br/>reads .characters"]
        Locs["LocationsProvider<br/>reads .scenes"]
        Commands["CommandsProvider<br/>static data"]
    end
    
    subgraph Updates["Update Flow"]
        ParseDoc["parseDocument()"]
        UpdateOutline["outlineViewProvider.update()"]
        UpdateChars["charactersViewProvider.update()"]
        UpdateLocs["locationsViewProvider.update()"]
    end
    
    Doc --> Parser
    Parser --> ParsedMap
    ParsedMap --> ActiveFn
    ActiveFn --> Properties
    
    Properties -.->|structure| Outline
    Properties -.->|characters| Chars
    Properties -.->|scenes| Locs
    
    ParseDoc --> Parser
    ParseDoc --> UpdateOutline
    ParseDoc --> UpdateChars
    ParseDoc --> UpdateLocs
    
    UpdateOutline --> Outline
    UpdateChars --> Chars
    UpdateLocs --> Locs
```

**Data Access Pattern:**

Providers access parsed data through the `activeParsedDocument()` helper function [src/extension.ts:218-226](), which:
1. Gets the active Fountain editor
2. Retrieves the `parseoutput` from `parsedDocuments` Map using the document URI
3. Falls back to the last parsed URI if no active editor

The `parseoutput.properties` object contains screenplay structure information:
- `structure`: Hierarchical array of `StructToken` objects (sections, scenes, synopses, notes)
- `characters`: Map of character names to line numbers where they appear
- `scenes`: Array of scene information with headers and locations
- `titleKeys`: Array of title page keys

**Update Trigger:**

All tree providers are refreshed when `parseDocument()` executes [src/extension.ts:300-303]():
```typescript
if (document.languageId == "fountain") {
    outlineViewProvider.update();
    charactersViewProvider.update();
    locationsViewProvider.update();
}
```

The `update()` method in each provider fires the `onDidChangeTreeData` event, causing VS Code to re-query the provider's tree structure.

**Sources:** [src/extension.ts:246-314](), [src/providers/Outline.ts:33-36,52-59]()

## VS Code Integration Points

### Views Container Configuration

The extension defines a custom Activity Bar container in `package.json`:

```json
"viewsContainers": {
    "activitybar": [
        {
            "id": "fountain-view",
            "icon": "flaticon.svg",
            "title": "Fountain"
        }
    ]
}
```

This creates the Fountain icon in VS Code's Activity Bar. When clicked, it displays all five registered views in the sidebar.

**Sources:** [package.json:60-67]()

### View Definitions

Each view is declared in the `views` contribution point:

| View ID | Name | Type | Features |
|---|---|---|---|
| `fountain-outline` | Outline | tree | Visibility controls, reveal command |
| `fountain-characters` | Characters | tree | Collapse all, click to navigate |
| `fountain-locations` | Locations | tree | Collapse all, click to navigate |
| `fountain-commands` | Commands | tree | Static command list |
| `fountain-cheatsheet` | Cheat Sheet | webview | Interactive HTML reference |

**Sources:** [package.json:69-92]()

### View Menus and Commands

The outline view provides toolbar commands via the `view/title` menu:

```mermaid
graph LR
    OutlineView["fountain-outline View"]
    
    VisibleBtn["Eye Icon Button<br/>fountain.outline.visibleitems"]
    RevealBtn["Remote Icon Button<br/>fountain.outline.reveal"]
    
    OutlineView -->|navigation@1| VisibleBtn
    OutlineView -->|navigation@2| RevealBtn
    
    VisibleBtn --> VisDialog["Quick Pick Dialog<br/>Toggle Sections/Scenes/Notes/Synopses"]
    RevealBtn --> RevealLogic["Find closest node ≤ cursor line<br/>treeView.reveal()"]
```

**Command Registration:**

Both commands are registered in `activate()` [src/extension.ts:90-94]():
- `fountain.outline.visibleitems`: Opens a quick pick menu to toggle visibility of outline elements
- `fountain.outline.reveal`: Navigates the outline tree to the closest element at or before the cursor position

**Sources:** [package.json:94-112](), [src/extension.ts:90-94]()

## Common Patterns Across Providers

### Event-Driven Updates

All tree providers implement the change notification pattern:

```typescript
public readonly onDidChangeTreeDataEmitter: vscode.EventEmitter<vscode.TreeItem | null> = 
    new vscode.EventEmitter<vscode.TreeItem | null>();
public readonly onDidChangeTreeData: vscode.Event<vscode.TreeItem | null> = 
    this.onDidChangeTreeDataEmitter.event;

update(): void {
    // Rebuild tree structure from parsed data
    this.onDidChangeTreeDataEmitter.fire(void 0);
}
```

Firing `void 0` (undefined) signals VS Code to refresh the entire tree. Firing a specific element would refresh only that subtree.

**Sources:** [src/providers/Outline.ts:7-36]()

### Navigation Commands

Tree items include commands to navigate to their source location:

```typescript
this.command = {
    command: 'fountain.jumpto',
    title: '',
    arguments: [this.lineNumber]
};
```

When a user clicks a tree item, the `fountain.jumpto` command executes, moving the cursor to the corresponding line in the editor [src/providers/Outline.ts:131-136]().

**Sources:** [src/providers/Outline.ts:120-138]()

### Icon Differentiation

Providers use SVG icons to visually distinguish item types:

| Item Type | Icon Path | Visual Indicator |
|---|---|---|
| Section (depth 1-5) | `assets/section{depth}.svg` | Color-coded by depth |
| Scene | `assets/scene.svg` | Standard scene marker |
| Note | `assets/note_{light\|dark}_offset.svg` | Theme-aware note icon |
| Synopsis | `assets/synopse_offset.svg` | Synopsis marker |

**Sources:** [src/providers/Outline.ts:159,170,181-184,194]()

## Configuration and UI Persistence

### Visibility Controls

The outline provider respects four UI persistence flags stored in VS Code's global state:

```typescript
export interface FountainUIPersistence {
    outline_visibleSections: boolean;
    outline_visibleScenes: boolean;
    outline_visibleNotes: boolean;
    outline_visibleSynopses: boolean;
}
```

These settings determine which elements appear in the outline tree. When an element type is hidden but has children, its children are "passed through" to the parent level, maintaining tree connectivity [src/providers/Outline.ts:73,78-79]().

**Implementation Example:**

```typescript
let passthrough = (token.section && !config.uiPersistence.outline_visibleSections) || 
                  (!token.section && !config.uiPersistence.outline_visibleScenes);

if (passthrough)
    parent.children.push(...token.children.map(tok => makeTreeItem(tok, parent)));
else
    item.children.push(...token.children.map(tok => makeTreeItem(tok, item)));
```

This logic ensures that if sections are hidden, their scenes appear at the parent level; if scenes are hidden, their notes/synopses appear at the section level.

**Sources:** [src/providers/Outline.ts:66-117](), [src/configloader.ts]()

### Persistence Management

UI persistence state is initialized during activation:

```typescript
initFountainUIPersistence(context); // creates the UI persistence save file
```

The `fountain.outline.visibleitems` command allows users to toggle these settings interactively, which updates the global state and triggers a tree refresh.

**Sources:** [src/extension.ts:89-90]()

## Provider Lifecycle Summary

The complete lifecycle of UI providers follows this sequence:

```mermaid
graph TD
    Activate["Extension activate()"]
    Instantiate["Instantiate all providers"]
    Register["Register with VS Code APIs"]
    InitialParse["Initial document parse"]
    
    Activate --> Instantiate
    Instantiate --> Register
    Register --> InitialParse
    
    InitialParse --> UpdateProviders["Update all providers"]
    
    subgraph Runtime["Runtime Operation"]
        TextChange["Document text change"]
        ActiveChange["Active editor change"]
        SaveDoc["Document save"]
        
        TextChange --> ParseDoc["parseDocument()"]
        ActiveChange --> ParseDoc
        SaveDoc -.->|if configured| ParseDoc
        
        ParseDoc --> UpdateAll["Update all providers"]
        UpdateAll --> TreeRefresh["VS Code refreshes trees"]
    end
    
    UpdateProviders --> Runtime
```

**Key Lifecycle Events:**

1. **Activation** [src/extension.ts:55-150](): Providers instantiated and registered
2. **Initial Parse** [src/extension.ts:120-121](): If a Fountain document is active, parse it immediately
3. **Document Changes** [src/extension.ts:197-203](): Text changes trigger re-parsing
4. **Editor Changes** [src/extension.ts:316-326](): Switching to a Fountain editor triggers re-parsing
5. **Document Save** [src/extension.ts:328-343](): Save events trigger conditional updates (statistics, PDF preview)
6. **Document Close** [src/extension.ts:345-347](): Parsed data cleaned up from `parsedDocuments` Map

**Sources:** [src/extension.ts:55-347]()

---

