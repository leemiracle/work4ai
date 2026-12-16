<!-- source: DeepWiki mcp.deepwiki.com · repo UE-Explorer/UE-Explorer · page 8 Tab Management · fetched 2026-11-16 -->

# Tab Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/UI/Tabs/TabsCollection.cs](UE Explorer/UI/Tabs/TabsCollection.cs)
- [UE Explorer/UI/Tabs/UC_CacheExtractor.Designer.cs](UE Explorer/UI/Tabs/UC_CacheExtractor.Designer.cs)
- [UE Explorer/UI/Tabs/UC_CacheExtractor.cs](UE Explorer/UI/Tabs/UC_CacheExtractor.cs)
- [UE Explorer/UI/Tabs/UC_ModExplorer.cs](UE Explorer/UI/Tabs/UC_ModExplorer.cs)
- [UE Explorer/UI/Tabs/UserControl_Tab.cs](UE Explorer/UI/Tabs/UserControl_Tab.cs)

</details>



## Purpose and Scope

The Tab Management system provides the infrastructure for displaying multiple concurrent views within UE Explorer's main window. This system wraps the third-party Storm.TabControl library and provides a standardized interface for creating, displaying, and managing tabbed user interface components.

For information about the main application window that hosts the tab system, see [Application Lifecycle](#3). For details about specific tab implementations like the Package Explorer or Hex Viewer, see [Package Explorer](#4) and [Hex Viewer System](#5).

**Sources:** [UE Explorer/UI/Tabs/TabsCollection.cs:1-99]()

## Architecture Overview

The tab management system consists of three primary layers: the Storm.TabControl wrapper, a component interface contract, and concrete tab implementations. The `TabsCollection` class serves as the primary API for the application to interact with tabs, while individual tab components implement either the `ITabComponent` interface or extend the `UserControl_Tab` base class.

### Component Relationship Diagram

```mermaid
graph TB
    subgraph "Application Layer"
        ProgramForm["ProgramForm<br/>(Main Window)"]
    end
    
    subgraph "Tab Management API"
        TabsCollection["TabsCollection<br/>(Tab Manager)"]
        ITabComponent["ITabComponent<br/>(Interface)"]
        UserControl_Tab["UserControl_Tab<br/>(Base Class)"]
    end
    
    subgraph "Third-Party Library"
        TabStrip["Storm.TabControl.TabStrip<br/>(UI Control)"]
        TabStripItem["TabStripItem<br/>(Individual Tab)"]
    end
    
    subgraph "Concrete Tab Implementations"
        UC_PackageExplorer["UC_PackageExplorer"]
        UC_UClassFile["UC_UClassFile"]
        UC_CacheExtractor["UC_CacheExtractor"]
        UC_ModExplorer["UC_ModExplorer"]
        UC_Default["UC_Default"]
    end
    
    ProgramForm --> TabsCollection
    TabsCollection --> TabStrip
    TabStrip --> TabStripItem
    
    ITabComponent -.->|"implements"| UserControl_Tab
    UserControl_Tab -.->|"extends"| UC_PackageExplorer
    UserControl_Tab -.->|"extends"| UC_UClassFile
    UserControl_Tab -.->|"extends"| UC_CacheExtractor
    UserControl_Tab -.->|"extends"| UC_ModExplorer
    UserControl_Tab -.->|"extends"| UC_Default
    
    TabsCollection -.->|"queries"| ITabComponent
    TabStripItem --> ITabComponent
```

**Sources:** [UE Explorer/UI/Tabs/TabsCollection.cs:1-99](), [UE Explorer/UI/Tabs/UserControl_Tab.cs:1-22]()

## Core Components

### TabsCollection Class

The `TabsCollection` class is the central coordinator for tab management, providing a facade over the Storm.TabControl library. It is marked with a `TODO: Deprecate` comment, suggesting planned refactoring, but remains the active implementation.

**Key Responsibilities:**
- Wrapping the `TabStrip` control from Storm.TabControl
- Creating and adding new tabs programmatically
- Managing tab selection and lifecycle events
- Providing access to the currently selected tab component

**Class Structure:**

| Member | Type | Purpose |
|--------|------|---------|
| `_TabStrip` | `TabStrip` | Reference to the underlying Storm TabStrip control |
| `SelectedComponent` | `ITabComponent` | Property exposing the currently selected tab's component |
| `GetTab(string)` | Method | Retrieves a tab by its unique name |
| `HasTab(string)` | Method | Checks if a tab with the given name exists |
| `InsertTab(Type, string)` | Method | Creates a tab from a component type |
| `AddTab(Control, string, string)` | Method | Adds a pre-constructed control as a tab |
| `CloseTab(TabStripItem)` | Method | Removes a tab from the strip |

**Sources:** [UE Explorer/UI/Tabs/TabsCollection.cs:18-99]()

### ITabComponent Interface

The `ITabComponent` interface defines the contract that all tab components must fulfill to integrate with the tab management system. Like `TabsCollection`, it is marked for deprecation but remains in active use.

```mermaid
classDiagram
    class ITabComponent {
        <<interface>>
        +TabSave() void
        +TabFind() void
        +TabSelected(bool isSelected) void
    }
    
    class UserControl_Tab {
        +TabSave() void
        +TabFind() void
        +TabSelected(bool isSelected) void
    }
    
    class UC_PackageExplorer {
        +TabSave() void
        +TabFind() void
        +TabSelected(bool isSelected) void
    }
    
    class UC_CacheExtractor {
        +TabSave() void
        +TabFind() void
        +TabSelected(bool isSelected) void
    }
    
    ITabComponent <|.. UserControl_Tab : implements
    UserControl_Tab <|-- UC_PackageExplorer : extends
    UserControl_Tab <|-- UC_CacheExtractor : extends
```

**Interface Methods:**

| Method | Parameters | Purpose |
|--------|-----------|---------|
| `TabSave()` | None | Invoked when the user triggers a save operation while this tab is active |
| `TabFind()` | None | Invoked when the user triggers a find operation while this tab is active |
| `TabSelected(bool)` | `isSelected` - whether this tab is now selected | Notification when tab selection state changes |

**Sources:** [UE Explorer/UI/Tabs/TabsCollection.cs:10-15](), [UE Explorer/UI/Tabs/UserControl_Tab.cs:1-22]()

### UserControl_Tab Base Class

`UserControl_Tab` is an abstract base class that implements `ITabComponent` and extends `System.Windows.Forms.UserControl`. It provides default (empty) implementations of all interface methods, allowing derived classes to override only the methods they need.

**Characteristics:**
- Marked with `[ComVisible(false)]` to prevent COM interop
- All interface methods are virtual, enabling selective override
- Default implementations are no-ops, providing safe fallback behavior

**Sources:** [UE Explorer/UI/Tabs/UserControl_Tab.cs:1-22]()

## Tab Lifecycle

### Creating and Adding Tabs

Tabs can be created in two ways: by instantiating a component type dynamically, or by adding a pre-constructed control.

**Type-Based Creation:**

The `InsertTab` method creates a tab by specifying the component type and caption. It performs duplicate checking using the type name as a unique identifier.

```mermaid
sequenceDiagram
    participant Caller
    participant TabsCollection
    participant Activator
    participant TabStrip
    
    Caller->>TabsCollection: InsertTab(Type, caption)
    TabsCollection->>TabsCollection: HasTab(typeName)?
    alt Tab Already Exists
        TabsCollection-->>Caller: return (no action)
    else Tab Does Not Exist
        TabsCollection->>Activator: CreateInstance(componentType)
        Activator-->>TabsCollection: Control instance
        TabsCollection->>TabsCollection: AddTab(control, caption, typeName)
        TabsCollection->>TabStrip: AddTab(tabItem, false)
        TabsCollection->>TabStrip: Set SelectedItem
        TabsCollection-->>Caller: Tab created and selected
    end
```

The method uses `Debug.Assert` to verify that the provided type is a subclass of `Control` at [UE Explorer/UI/Tabs/TabsCollection.cs:50]().

**Direct Control Addition:**

The `AddTab` method accepts a pre-constructed control, providing more flexibility:

1. Makes the `TabStrip` visible
2. Sets the control's `Dock` property to `DockStyle.Fill`
3. Creates a new `TabStripItem` with the specified caption
4. Assigns a unique name (either provided or derived from the control type)
5. Adds the tab to the strip
6. Adds the control to the tab item's controls collection
7. Selects the newly added tab

**Sources:** [UE Explorer/UI/Tabs/TabsCollection.cs:48-79]()

### Tab Selection and Event Handling

Tab selection triggers a cascade of notifications through the `TabStripItemSelectionChanged` event handler. When a tab's selection state changes, the system notifies all tab components implementing `ITabComponent`.

**Selection Event Flow:**

```mermaid
sequenceDiagram
    participant User
    participant TabStrip
    participant TabsCollection
    participant OldTab as "Previous Tab<br/>(ITabComponent)"
    participant NewTab as "New Tab<br/>(ITabComponent)"
    
    User->>TabStrip: Click tab
    TabStrip->>TabsCollection: TabStripItemSelectionChanged event
    TabsCollection->>TabsCollection: Check ChangeType == SelectionChanged
    
    loop For Each Tab in TabStrip.Items
        alt Tab is Selected Item
            TabsCollection->>NewTab: TabSelected(true)
        else Tab is Not Selected
            TabsCollection->>OldTab: TabSelected(false)
        end
    end
```

The event handler at [UE Explorer/UI/Tabs/TabsCollection.cs:86-97]() iterates through all tabs and calls `TabSelected()` on each component, passing `true` for the selected tab and `false` for all others. This allows each tab to respond to selection state changes (e.g., pausing background operations when deselected).

**Sources:** [UE Explorer/UI/Tabs/TabsCollection.cs:86-97]()

### Accessing Active Tab

The `SelectedComponent` property provides read-only access to the currently active tab's component. It uses a concise implementation that navigates the Storm.TabControl hierarchy:

```
SelectedComponent => (ITabComponent)_TabStrip.SelectedItem?.Controls[0];
```

This assumes that each `TabStripItem` contains exactly one control at index 0, which is the tab's content component. The null-conditional operator (`?.`) safely handles cases where no tab is selected.

**Sources:** [UE Explorer/UI/Tabs/TabsCollection.cs:29]()

### Closing Tabs

The `CloseTab` method provides a simple wrapper around the Storm.TabControl's `RemoveTab` method. It accepts a `TabStripItem` reference and delegates the removal to the underlying `TabStrip`.

**Note:** The current implementation does not:
- Dispose of the tab's control resources
- Prompt the user for confirmation if unsaved changes exist
- Notify the tab component before removal

These lifecycle management concerns are handled by the calling code, typically in `ProgramForm`.

**Sources:** [UE Explorer/UI/Tabs/TabsCollection.cs:81-84]()

## Integration with Storm.TabControl

UE Explorer uses the Storm.TabControl library (LGPL 2.1 licensed) as its underlying tab rendering and interaction system. The `TabsCollection` class acts as an adapter, providing a simplified API tailored to UE Explorer's needs.

### Dependency Structure

```mermaid
graph LR
    subgraph "UE Explorer Code"
        TabsCollection["TabsCollection"]
        ProgramForm["ProgramForm"]
    end
    
    subgraph "Storm.TabControl.dll"
        TabStrip["TabStrip<br/>(Visual Control)"]
        TabStripItem["TabStripItem<br/>(Tab Container)"]
        TabStripItemChangedEventArgs["TabStripItemChangedEventArgs"]
        TabStripItemChangeTypes["TabStripItemChangeTypes"]
    end
    
    ProgramForm --> TabsCollection
    TabsCollection --> TabStrip
    TabStrip --> TabStripItem
    TabStrip --> TabStripItemChangedEventArgs
    TabStripItemChangedEventArgs --> TabStripItemChangeTypes
```

**Key Storm.TabControl Types Used:**

| Type | Purpose in UE Explorer |
|------|------------------------|
| `TabStrip` | The main container control that renders the tab bar and hosts tab content |
| `TabStripItem` | Represents an individual tab with caption, icon, and child controls |
| `TabStripItemChangedEventArgs` | Event arguments for tab state changes (selection, addition, removal) |
| `TabStripItemChangeTypes` | Enumeration specifying the type of change (e.g., `SelectionChanged`) |

The `TabsCollection` constructor subscribes to the `TabStripItemSelectionChanged` event at [UE Explorer/UI/Tabs/TabsCollection.cs:26](), and properly unsubscribes during disposal at [UE Explorer/UI/Tabs/TabsCollection.cs:33]() to prevent memory leaks.

**Sources:** [UE Explorer/UI/Tabs/TabsCollection.cs:1-36]()

## Example Implementations

### UC_CacheExtractor

`UC_CacheExtractor` is a tab component that provides a UI for browsing and extracting Unreal Engine cache files. It demonstrates standard tab implementation patterns.

**Implementation Details:**

| Aspect | Implementation |
|--------|---------------|
| Base Class | `UserControl_Tab` |
| Purpose | Extract and manage Unreal Engine cache entries (.uxx files) |
| Key Components | `DataGridView` for cache file listing, context menu for operations |
| Tab Methods | Uses inherited default implementations (no overrides) |

The class stores a reference to an `UnrealCache` object at [UE Explorer/UI/Tabs/UC_CacheExtractor.cs:13]() and populates a grid with cache entries. User interactions are handled through button clicks and context menu items rather than through the `ITabComponent` interface methods.

**Sources:** [UE Explorer/UI/Tabs/UC_CacheExtractor.cs:1-145]()

### UC_ModExplorer

`UC_ModExplorer` is a simpler tab component that demonstrates minimal tab implementation. It extends `UserControl_Tab` and provides a UI for exploring mod files.

**Key Characteristics:**
- Extends `UserControl_Tab` at [UE Explorer/UI/Tabs/UC_ModExplorer.cs:7]()
- Stores a `FileName` property for tracking the associated file
- Implements export functionality through toolbar buttons
- Uses inherited default implementations for all `ITabComponent` methods

This component shows that tab implementations can be lightweight, relying primarily on standard Windows Forms event handling rather than the tab-specific interface methods.

**Sources:** [UE Explorer/UI/Tabs/UC_ModExplorer.cs:1-30]()

## Tab Naming and Uniqueness

The tab management system enforces uniqueness based on tab names. Both `InsertTab` and `AddTab` assign a unique name to each tab, stored in the `TabStripItem.Name` property.

**Naming Strategy:**

```mermaid
flowchart TD
    Start["Tab Creation Requested"]
    CheckType{"InsertTab<br/>(type-based)?"}
    UseTypeName["uniqueName = componentType.Name"]
    CheckProvided{"uniqueName<br/>provided?"}
    UseProvided["Use provided name"]
    UseControlType["uniqueName = component.GetType.Name"]
    CheckExists["HasTab(uniqueName)?"]
    Abort["Return without creating tab"]
    Create["Create TabStripItem with uniqueName"]
    
    Start --> CheckType
    CheckType -->|Yes| UseTypeName
    CheckType -->|No| CheckProvided
    CheckProvided -->|Yes| UseProvided
    CheckProvided -->|No| UseControlType
    UseTypeName --> CheckExists
    UseProvided --> Create
    UseControlType --> Create
    CheckExists -->|Exists| Abort
    CheckExists -->|New| Create
```

The `GetTab` and `HasTab` methods query tabs by name using the `Controls` collection's string indexer at [UE Explorer/UI/Tabs/TabsCollection.cs:38-46]().

**Sources:** [UE Explorer/UI/Tabs/TabsCollection.cs:38-79]()

## Disposal and Cleanup

The `TabsCollection` class implements `IDisposable` to ensure proper cleanup of event subscriptions. The disposal pattern prevents memory leaks by unsubscribing from the Storm.TabControl events.

**Disposal Sequence:**

1. Unsubscribe from `TabStripItemSelectionChanged` event
2. Nullify the `_TabStrip` reference

**Note:** The current implementation does not dispose of individual tab components or the `TabStrip` control itself. These are managed by their parent containers through standard Windows Forms disposal chains.

**Sources:** [UE Explorer/UI/Tabs/TabsCollection.cs:31-36]()

---

