<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/json-render · page 12 @json-render/devtools · fetched 2026-11-19 -->

# @json-render/devtools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/devtools-react/package.json](packages/devtools-react/package.json)
- [packages/devtools-solid/package.json](packages/devtools-solid/package.json)
- [packages/devtools-svelte/package.json](packages/devtools-svelte/package.json)
- [packages/devtools-vue/package.json](packages/devtools-vue/package.json)
- [packages/devtools/package.json](packages/devtools/package.json)

</details>



The `@json-render/devtools` suite provides a framework-agnostic toolkit for inspecting, debugging, and profiling `json-render` applications. It allows developers to visualize the `Spec` tree, monitor state changes, track AI streaming patches, and browse component catalogs through a drop-in UI panel [packages/devtools/package.json:5-5]().

The suite is divided into a core logic package and several framework-specific adapters (React, Vue, Svelte, Solid) that provide a seamless `<JsonRenderDevtools />` component experience [packages/devtools-react/package.json:5-5](), [packages/devtools-vue/package.json:5-5](), [packages/devtools-svelte/package.json:5-5](), [packages/devtools-solid/package.json:5-5]().

### Core Architecture

The devtools architecture centers around a centralized event store that captures the lifecycle of a Generative UI session. It uses a push-based model where various parts of the system (renderers, state stores, and AI streams) emit events into a ring buffer managed by `createEventStore()` [packages/devtools/package.json:5-5]().

**Devtools Data Flow and Entity Mapping**
```mermaid
graph TD
    subgraph "ApplicationSpace"
        Renderer["Renderer"] -- "renders" --> DOM_Elements["DOM_Elements"]
        StateStore["StateStore"] -- "emits" --> StateSet["state-set event"]
        ActionProvider["ActionProvider"] -- "emits" --> ActionDispatched["action-dispatched event"]
        AI_Stream -- "tapped by" --> tapJsonRenderStream["tapJsonRenderStream()"]
    end

    subgraph "DevtoolsCoreSpace"
        tapJsonRenderStream -- "pushes" --> createEventStore["createEventStore()"]
        StateSet -- "pushes" --> createEventStore
        ActionDispatched -- "pushes" --> createEventStore
        
        createEventStore -- "populates" --> createPanel["createPanel()"]
        createPanel -- "manages" --> PanelTabs["Panel_Tabs"]
        
        PanelTabs --> specTab["specTab"]
        PanelTabs --> stateTab["stateTab"]
        PanelTabs --> streamTab["streamTab"]
        
        startPicker["startPicker()"] -- "inspects" --> DOM_Elements
        startPicker -- "links to" --> specTab
    end

    JsonRenderDevtools_Adapter["JsonRenderDevtools Component"] -- "instantiates" --> createPanel
```
Sources: [packages/devtools/package.json:1-52]()

### Key Capabilities

The devtools suite provides several specialized tabs for deep inspection of the `json-render` lifecycle.

| Feature | Description | Code Entity |
|:---|:---|:---|
| **Spec Inspection** | Interactive tree view of the `Spec` with prop details and validation errors. | `specTab` |
| **State Debugging** | View of the `StateStore` with path-based inspection via `flattenToPointers`. | `stateTab` |
| **Action Timeline** | Log of all dispatched actions tracked via the action observer. | `actionsTab` |
| **Stream Monitoring** | Real-time visualization of JSON patches and text chunks. | `streamTab` |
| **Catalog Browser** | Reference for all components and actions available to the AI. | `catalogTab` |
| **DOM Picking** | Visual "Point and Click" to find elements in the Spec tree via `data-jr-key`. | `pickerTab` |

Sources: [packages/devtools/package.json:5-5]()

### Production Guard and Safety

A core design principle of the devtools is **production safety**. The suite is designed to be tree-shaken out of production bundles to prevent leaking internal schemas or state to end-users.

*   **Production Guard**: Utility checks against `process.env.NODE_ENV` to ensure zero runtime overhead in production builds.
*   **Shadow DOM Isolation**: The panel is mounted within a Shadow DOM to ensure styles do not conflict with host application stylesheets.
*   **Capped Event Store**: `createEventStore` uses a buffer size limit (default 500) to prevent memory accumulation during long-running sessions.

Sources: [packages/devtools/package.json:39-43]()

### Sub-Packages

The devtools suite is distributed across several modular packages to minimize dependency bloat:

#### [Devtools Core Package](#12.1)
The `@json-render/devtools` package contains the framework-agnostic logic, including `createEventStore` for ring-buffered events, the `createPanel` factory for UI construction, the DOM picker (`startPicker`), and stream tap utilities like `tapJsonRenderStream` [packages/devtools/package.json:5-5]().
For details, see [Devtools Core Package](#12.1).

#### [Framework Adapters](#12.2)
Adapters provide high-level components for specific frameworks. These components handle the mounting lifecycle and automatically wire up the devtools to the framework's renderer and state providers [packages/devtools-react/package.json:5-5](), [packages/devtools-vue/package.json:5-5](), [packages/devtools-svelte/package.json:5-5](), [packages/devtools-solid/package.json:5-5]().
For details, see [Framework Adapters](#12.2).

**System Integration Diagram**
```mermaid
graph LR
    subgraph "CorePackage"
        A["@json-render/devtools"]
    end

    subgraph "FrameworkAdapters"
        B["@json-render/devtools-react"] --> A
        C["@json-render/devtools-vue"] --> A
        D["@json-render/devtools-svelte"] --> A
        E["@json-render/devtools-solid"] --> A
    end

    subgraph "ConsumerApps"
        F["ReactApp"] --> B
        G["VueApp"] --> C
        H["SvelteApp"] --> D
        I["SolidApp"] --> E
    end
```
Sources: [packages/devtools-react/package.json:45-49](), [packages/devtools-vue/package.json:45-49](), [packages/devtools-svelte/package.json:48-52](), [packages/devtools-solid/package.json:46-50]()

---

