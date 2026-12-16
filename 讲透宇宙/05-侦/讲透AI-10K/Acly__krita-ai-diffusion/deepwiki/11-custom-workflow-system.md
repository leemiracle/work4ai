<!-- source: DeepWiki mcp.deepwiki.com · repo Acly/krita-ai-diffusion · page 11 Custom Workflow System · fetched 2026-11-19 -->

# Custom Workflow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_diffusion/persistence.py](ai_diffusion/persistence.py)
- [ai_diffusion/ui/custom_workflow.py](ai_diffusion/ui/custom_workflow.py)
- [ai_diffusion/ui/diffusion.py](ai_diffusion/ui/diffusion.py)
- [docs/public/resources/krita-inpaint-workflow.json](docs/public/resources/krita-inpaint-workflow.json)
- [docs/src/assets/custom-graph/krita-output.png](docs/src/assets/custom-graph/krita-output.png)
- [docs/src/assets/custom-graph/krita-selection.png](docs/src/assets/custom-graph/krita-selection.png)
- [docs/src/assets/custom-graph/krita-style-prompt.png](docs/src/assets/custom-graph/krita-style-prompt.png)
- [docs/src/content/docs/custom-graph.mdx](docs/src/content/docs/custom-graph.mdx)
- [tests/test_custom_workflow.py](tests/test_custom_workflow.py)
- [tests/test_model.py](tests/test_model.py)
- [tests/test_persistence.py](tests/test_persistence.py)

</details>



The Custom Workflow System enables users to import and execute arbitrary ComfyUI workflow graphs within the plugin. It provides automatic parameter extraction, dynamic UI generation, and integration with the plugin's job execution pipeline. This system supports three workflow sources: local JSON files, remote workflows published from the ComfyUI web interface, and workflows embedded in Krita documents.

For information about the built-in workflow generation system, see [Core Workflow Execution System](#3). For the UI workspace management, see [Main Widget and Workspace Management](#5.1).

## Architecture Overview

The system consists of four major components: workflow collection management, parameter extraction and metadata, execution orchestration, and dynamic UI generation.

```mermaid
graph TB
    subgraph "Workflow Sources"
        LocalFiles["Local JSON Files<br/>~/.local/share/krita-ai-diffusion/workflows/"]
        RemoteWF["Remote Workflows<br/>Connection.workflows dict"]
        DocumentWF["Document Workflows<br/>Embedded in .kra"]
    end
    
    subgraph "Collection Management"
        WFC["WorkflowCollection<br/>QAbstractListModel"]
        CW["CustomWorkflow<br/>id, source, workflow, path"]
        SortedWF["SortedWorkflows<br/>QSortFilterProxyModel"]
    end
    
    subgraph "Parameter System"
        WFP["workflow_parameters()<br/>Generator function"]
        CP["CustomParam<br/>kind, name, default, min, max"]
        PK["ParamKind enum<br/>image_layer, mask_layer,<br/>number_*, toggle, text,<br/>prompt_*, choice, style"]
    end
    
    subgraph "Execution & State"
        CWS["CustomWorkspace<br/>ObservableProperties"]
        CollectParams["collect_parameters()<br/>Layer pixel extraction"]
        PrepMask["prepare_mask()<br/>Selection handling"]
        Generator["ImageGenerator callable<br/>async workflow execution"]
    end
    
    subgraph "UI Layer"
        CWW["CustomWorkflowWidget<br/>Main workspace UI"]
        WPW["WorkflowParamsWidget<br/>Dynamic param widgets"]
        ParamWidgets["LayerSelect, IntParamWidget,<br/>FloatParamWidget, BoolParamWidget,<br/>PromptParamWidget, etc."]
    end
    
    LocalFiles --> WFC
    RemoteWF --> WFC
    DocumentWF --> WFC
    
    WFC --> CW
    WFC --> SortedWF
    
    CW --> WFP
    WFP --> CP
    CP --> PK
    
    CWS --> WFC
    CWS --> CollectParams
    CWS --> PrepMask
    CWS --> Generator
    
    CP --> WPW
    WPW --> ParamWidgets
    CWS --> CWW
    WPW --> CWW
```

**Sources:** [ai_diffusion/model/custom_workflow.py:42-694](), [ai_diffusion/ui/custom_workflow.py:1-1475]()

## Workflow Collection and Sources

`WorkflowCollection` is a `QAbstractListModel` that manages workflows from multiple sources. It monitors the connection state, local file system, and document workflows, automatically loading and updating workflows as they become available [ai_diffusion/model/custom_workflow.py:60-77]().

For details, see [Custom Workflow Architecture](#11.1).

### Workflow Components

| Component | Type | Purpose |
|-----------|------|---------|
| `WorkflowCollection` | `QAbstractListModel` | Central registry for all available workflows [ai_diffusion/model/custom_workflow.py:60]() |
| `CustomWorkflow` | `dataclass` | Immutable workflow representation with `id`, `source`, `workflow`, `path` [ai_diffusion/model/custom_workflow.py:48-53]() |
| `WorkflowSource` | `Enum` | `document`, `remote`, `local` [ai_diffusion/model/custom_workflow.py:42-45]() |
| `SortedWorkflows` | `QSortFilterProxyModel` | Sorted view: document → remote → local (alphabetical) [ai_diffusion/model/custom_workflow.py:236-252]() |

**Sources:** [ai_diffusion/model/custom_workflow.py:42-252]()

## Parameter System and Metadata Extraction

The parameter system extracts metadata from special ComfyUI nodes (ETN nodes) in the workflow graph. These nodes act as placeholders that are replaced during workflow expansion.

### Parameter Extraction: workflow_parameters()

The `workflow_parameters()` generator function iterates through workflow nodes and yields `CustomParam` instances for recognized parameter types [ai_diffusion/model/custom_workflow.py:312-368]().

**CustomParam Structure:**

| Field | Type | Purpose |
|-------|------|---------|
| `kind` | `ParamKind` | Parameter type enum (e.g., `number_int`, `text`, `image_layer`) [ai_diffusion/model/custom_workflow.py:270]() |
| `name` | `str` | Parameter identifier, may include group prefix [ai_diffusion/model/custom_workflow.py:271]() |
| `default` | `Any` | Default value from node definition [ai_diffusion/model/custom_workflow.py:272]() |
| `min` / `max` | `float` | Range for numeric types [ai_diffusion/model/custom_workflow.py:273-274]() |

For details, see [Parameter System and UI Generation](#11.3).

**Sources:** [ai_diffusion/model/custom_workflow.py:269-368]()

## CustomWorkspace: State and Orchestration

`CustomWorkspace` manages the execution state for custom workflows. It extends `ObservableProperties` to provide reactive bindings for the UI [ai_diffusion/model/custom_workflow.py:380]().

### State and Execution Flow

```mermaid
sequenceDiagram
    participant UI as CustomWorkflowWidget
    participant WS as CustomWorkspace
    participant Coll as WorkflowCollection
    participant Client as ComfyClient
    
    UI->>WS: set_workflow_id(id)
    WS->>Coll: find(id)
    WS->>WS: workflow_parameters(graph)
    WS->>UI: Update dynamic parameters
    
    UI->>WS: generate()
    WS->>WS: collect_parameters()
    Note over WS: Resolves Layer IDs to Pixel Data
    WS->>Client: enqueue(CustomWorkflowInput)
    Client-->>WS: Progress/Result Events
    WS->>UI: Update progress bar / results
```

The `collect_parameters()` method gathers all parameter values, performing special handling for layer and style parameters [ai_diffusion/model/custom_workflow.py:523-574]().

For details, see [Custom Workflow Execution](#11.2).

**Sources:** [ai_diffusion/model/custom_workflow.py:380-619]()

## UI Generation and Persistence

The UI system dynamically generates widgets based on extracted parameter metadata in `WorkflowParamsWidget` [ai_diffusion/ui/custom_workflow.py:414-555]().

- **Specialized Widgets**: Includes `LayerSelect` [ai_diffusion/ui/custom_workflow.py:59](), `IntParamWidget` [ai_diffusion/ui/custom_workflow.py:112](), and `PromptParamWidget` [ai_diffusion/ui/custom_workflow.py:307]().
- **Persistence**: `ModelSync` handles serializing `CustomWorkspace` state into the `ui.json` document annotation [ai_diffusion/persistence.py:153]().

For details, see [Parameter System and UI Generation](#11.3).

**Sources:** [ai_diffusion/ui/custom_workflow.py:59-555](), [ai_diffusion/persistence.py:153-164]()

---

