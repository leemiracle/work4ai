<!-- source: DeepWiki mcp.deepwiki.com · repo beancount/fava · page 3 Key Components · fetched 2026-11-12 -->

# Key Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fava/core/__init__.py](src/fava/core/__init__.py)
- [src/fava/core/charts.py](src/fava/core/charts.py)
- [src/fava/core/tree.py](src/fava/core/tree.py)
- [src/fava/json_api.py](src/fava/json_api.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_core.py](tests/test_core.py)
- [tests/test_json_api.py](tests/test_json_api.py)

</details>



This page introduces the main functional components of Fava, focusing on the core subsystems that make up the application. For details on overall architecture, see [Core Architecture](#2), and for deeper dives into specific components, refer to the corresponding subpages ([Ledger System](#3.1), [Chart System](#3.2), etc.).

## Core Component Overview 

Fava is structured around several key components that work together to provide a web interface for Beancount accounting data. The following diagram shows the major components and their relationships:

```mermaid
graph TD
    subgraph "Core Components"
        [FavaLedger]
        [FilteredLedger]
        [json_api]
        [FileModule]
        [ChartModule]
        [ExtensionModule]
        [Tree]
    end

    [FavaLedger] --> [FilteredLedger]
    [FavaLedger] --> [ChartModule]
    [FavaLedger] --> [FileModule]
    [FavaLedger] --> [ExtensionModule]
    [FavaLedger] --> [Tree]
    
    [json_api] <--> [FavaLedger]
    
    subgraph "Frontend Consumers"
        [BarChart.svelte]
        [LineChart.svelte]
        [HierarchyContainer.svelte]
        [Editor]
        [EntryForms]
    end
    
    [json_api] <--> [BarChart.svelte]
    [json_api] <--> [LineChart.svelte]
    [json_api] <--> [HierarchyContainer.svelte]
    [json_api] <--> [Editor]
    [json_api] <--> [EntryForms]
```

Sources: [src/fava/core/__init__.py:28-50](), [src/fava/json_api.py:72-88](), [src/fava/core/charts.py:99-112]()

## Ledger System

At the core of Fava is the ledger system, which manages Beancount data through two primary classes. For details, see [Ledger System](#3.1).

### FavaLedger

`FavaLedger` is the central component that loads, processes, and provides access to Beancount files. It initializes and coordinates all other modules.

Key responsibilities:
- Loading and parsing Beancount files via `load_uncached` [src/fava/beans/load.py:25]().
- Maintaining the list of all entries in `all_entries`.
- Managing file changes through the `Watcher` [src/fava/core/watcher.py:48-49]().

```mermaid
classDiagram
    class FavaLedger {
        +all_entries: Sequence[Directive]
        +options: BeancountOptions
        +fava_options: FavaOptions
        +charts: ChartModule
        +file: FileModule
        +extensions: ExtensionModule
        +watcher: Watcher
        +accounts: AccountDict
        +get_entry(entry_hash)
        +paths_to_watch()
    }
    
    FavaLedger --> FilteredLedger: creates
    FavaLedger --> ChartModule: has
    FavaLedger --> FileModule: has
    FavaLedger --> ExtensionModule: has
    FavaLedger --> AccountDict: has
```

Sources: [src/fava/core/__init__.py:205-301]()

### FilteredLedger

`FilteredLedger` provides a filtered view of the ledger data based on specific criteria like time period, account, or custom BQL-like filters.

Key responsibilities:
- Applying `AccountFilter`, `AdvancedFilter`, and `TimeFilter` to entries [src/fava/core/__init__.py:146-154]().
- Creating the `root_tree` for hierarchical reports [src/fava/core/__init__.py:193-195]().
- Providing interval-based data via `interval_ranges` [src/fava/core/__init__.py:204-220]().

Sources: [src/fava/core/__init__.py:103-203](), [src/fava/core/tree.py:111-125]()

## API and Routing System

Fava's API system bridges the Python backend with the Svelte frontend. For details, see [API and Routing](#3.5).

### JSON API

The `json_api` Blueprint provides endpoints that serve data to the frontend and handle requests for modifying the ledger.

Key features:
- `SuccessResponse` and `ErrorResponse` structures for consistent communication [src/fava/json_api.py:76-88]().
- Typed decoding of request bodies using `msgspec` [src/fava/json_api.py:223-236]().
- Internal API wrappers like `get_ledger_data` and `ChartApi` [src/fava/json_api.py:47-49]().

Sources: [src/fava/json_api.py:1-100](), [tests/test_json_api.py:125-220]()

## File and Data Management

Fava includes a robust system for managing Beancount files and their associated documents. For details, see [File and Data Management](#3.4).

### FileModule

The `FileModule` handles source file operations, including reading, writing, and entry manipulation.

Key capabilities:
- Saving and deleting entry slices [src/fava/core/file.py:17-41]().
- Inserting metadata and entries into the ledger files.
- Managing document uploads via `add_document` API [src/fava/json_api.py:392-425]().

Sources: [src/fava/core/file.py:96-278](), [src/fava/json_api.py:37-45]()

## Chart System

Fava provides rich visualization capabilities through its chart system. For details, see [Chart System](#3.2).

### Backend Chart Module

The `ChartModule` prepares data for various chart types like hierarchies, line charts, and bar charts. It uses `msgspec` for high-performance JSON serialization [src/fava/core/charts.py:57-68]().

```mermaid
classDiagram
    class ChartModule {
        +hierarchy(filtered, account_name, conversion)
        +interval_totals(filtered, interval, accounts, conversion)
        +linechart(filtered, account_name, conversion)
    }
    
    ChartModule --> DateAndBalance: produces
    ChartModule --> DateAndBalanceWithBudget: produces
```

Sources: [src/fava/core/charts.py:99-191]()

## Account and Tree System

Fava organizes financial data into hierarchical trees of accounts using the `Tree` and `TreeNode` classes.

Key features:
- Hierarchical representation of accounts using `TreeNode` [src/fava/core/tree.py:44-60]().
- Balance aggregation (individual vs. cumulative children balance) [src/fava/core/tree.py:55-57]().
- Serialization to `SerialisedTreeNode` for the frontend [src/fava/core/tree.py:32-42]().

```mermaid
classDiagram
    class Tree {
        +accounts: List[str]
        +insert(name, balance)
        +get(name, insert)
    }
    
    class TreeNode {
        +name: str
        +children: List[TreeNode]
        +balance: CounterInventory
        +balance_children: CounterInventory
        +serialise(conversion, prices, end)
    }
    
    Tree --> TreeNode: contains
```

Sources: [src/fava/core/tree.py:32-207]()

## Extension System

Fava is extensible through its extension system, which allows for custom functionality through hooks and reports. It is managed by the `ExtensionModule`. For more details, see [Extension System](#4).

Sources: [src/fava/core/extensions.py:34-100]()

## Component Interaction Example

To illustrate how these components interact, here's a typical flow for displaying a chart:

```mermaid
sequenceDiagram
    participant FE as "Frontend Svelte Component"
    participant API as "json_api.py"
    participant CM as "ChartModule"
    participant FL as "FilteredLedger"
    participant T as "Tree"

    FE->>API: GET /api/chart/hierarchy
    API->>CM: hierarchy(filtered, account, conv)
    CM->>FL: root_tree
    FL->>T: get(account_name)
    T-->>CM: TreeNode
    CM->>CM: serialise()
    CM-->>API: SerialisedTreeNode
    API-->>FE: JSON Response
```

Sources: [src/fava/json_api.py:545-653](), [src/fava/core/charts.py:102-112](), [src/fava/core/tree.py:61-99]()

## Summary

| Component | Primary Responsibility | Code Reference |
|-----------|------------------------|----------------|
| `FavaLedger` | Central data management | [src/fava/core/__init__.py:205]() |
| `FilteredLedger` | Data filtering and ranges | [src/fava/core/__init__.py:103]() |
| `json_api` | Backend-Frontend bridge | [src/fava/json_api.py:72]() |
| `FileModule` | Filesystem operations | [src/fava/core/file.py:96]() |
| `ChartModule` | Data visualization prep | [src/fava/core/charts.py:99]() |
| `Tree` | Account hierarchy | [src/fava/core/tree.py:111]() |

---

