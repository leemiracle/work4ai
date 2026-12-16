<!-- source: DeepWiki mcp.deepwiki.com · repo ToolJet/ToolJet · extra page Inspector Panel · fetched 2026-11-13 -->

# Inspector Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/assets/images/icons/trash.svg](frontend/assets/images/icons/trash.svg)
- [frontend/assets/images/icons/widgets/index.jsx](frontend/assets/images/icons/widgets/index.jsx)
- [frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx](frontend/src/AppBuilder/AppCanvas/RenderWidget.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebar.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebar.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/ArrayNode.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/ArrayNode.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/BooleanNode.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/BooleanNode.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/FunctionNode.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/FunctionNode.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/NullNode.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/NullNode.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/NumberNode.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/NumberNode.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/ObjectNode.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/ObjectNode.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/Row.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/Row.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/StringNode.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/Components/StringNode.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/styles.scss](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/CustomJSONViewer/styles.scss)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/DefaultCopyIcon.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/DefaultCopyIcon.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/HiddenOptions.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/HiddenOptions.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/JSONTreeViewerV2.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/JSONTreeViewerV2.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/LeftSidebarInspector.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/LeftSidebarInspector.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/Node.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/Node.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/TreeViewHeader.jsx](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/TreeViewHeader.jsx)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/styles.scss](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/styles.scss)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/useCallbackActions.js](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/useCallbackActions.js)
- [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/utils.js](frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/utils.js)
- [frontend/src/AppBuilder/QueryPanel/QueryPanel.jsx](frontend/src/AppBuilder/QueryPanel/QueryPanel.jsx)
- [frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/sectionConfig.js](frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/sectionConfig.js)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Components/DefaultComponent.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Components/DefaultComponent.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx](frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx)
- [frontend/src/AppBuilder/RightSideBar/Inspector/Utils.js](frontend/src/AppBuilder/RightSideBar/Inspector/Utils.js)
- [frontend/src/AppBuilder/RightSideBar/RightSideBar.jsx](frontend/src/AppBuilder/RightSideBar/RightSideBar.jsx)
- [frontend/src/AppBuilder/RightSideBar/WidgetBox/WidgetBox.jsx](frontend/src/AppBuilder/RightSideBar/WidgetBox/WidgetBox.jsx)
- [frontend/src/AppBuilder/WidgetManager/configs/widgetConfig.js](frontend/src/AppBuilder/WidgetManager/configs/widgetConfig.js)
- [frontend/src/AppBuilder/WidgetManager/widgets/index.js](frontend/src/AppBuilder/WidgetManager/widgets/index.js)
- [frontend/src/AppBuilder/_helpers/editorHelpers.js](frontend/src/AppBuilder/_helpers/editorHelpers.js)
- [frontend/src/AppBuilder/_stores/slices/componentsSlice.js](frontend/src/AppBuilder/_stores/slices/componentsSlice.js)
- [frontend/src/AppBuilder/_stores/slices/inspectorSlice.js](frontend/src/AppBuilder/_stores/slices/inspectorSlice.js)
- [frontend/src/AppBuilder/_stores/slices/leftSideBarSlice.js](frontend/src/AppBuilder/_stores/slices/leftSideBarSlice.js)
- [frontend/src/_components/CopyToClipboard/CopyToClipboard.jsx](frontend/src/_components/CopyToClipboard/CopyToClipboard.jsx)
- [frontend/src/_components/OverflowTooltip.jsx](frontend/src/_components/OverflowTooltip.jsx)
- [frontend/src/_styles/components.scss](frontend/src/_styles/components.scss)
- [frontend/src/_styles/left-sidebar.scss](frontend/src/_styles/left-sidebar.scss)
- [frontend/src/_styles/license.scss](frontend/src/_styles/license.scss)
- [frontend/src/_styles/popover.scss](frontend/src/_styles/popover.scss)
- [frontend/src/_ui/Icon/solidIcons/AITopup.jsx](frontend/src/_ui/Icon/solidIcons/AITopup.jsx)
- [frontend/src/_ui/Icon/solidIcons/AITopupGrey.jsx](frontend/src/_ui/Icon/solidIcons/AITopupGrey.jsx)
- [frontend/src/_ui/Icon/solidIcons/AITopupWhite.jsx](frontend/src/_ui/Icon/solidIcons/AITopupWhite.jsx)
- [frontend/src/_ui/Icon/solidIcons/index.js](frontend/src/_ui/Icon/solidIcons/index.js)
- [frontend/src/_ui/JSONTreeViewer/JSONNode.jsx](frontend/src/_ui/JSONTreeViewer/JSONNode.jsx)
- [frontend/src/_ui/JSONTreeViewer/JSONNodeArray.jsx](frontend/src/_ui/JSONTreeViewer/JSONNodeArray.jsx)
- [frontend/src/_ui/JSONTreeViewer/JSONNodeValue.jsx](frontend/src/_ui/JSONTreeViewer/JSONNodeValue.jsx)
- [frontend/src/_ui/JSONTreeViewer/JSONTreeViewer.jsx](frontend/src/_ui/JSONTreeViewer/JSONTreeViewer.jsx)
- [frontend/src/_ui/Popover/index.jsx](frontend/src/_ui/Popover/index.jsx)
- [server/src/modules/app-history/module.ts](server/src/modules/app-history/module.ts)
- [server/src/modules/app-history/util.service.ts](server/src/modules/app-history/util.service.ts)
- [server/src/modules/apps/services/widget-config/index.js](server/src/modules/apps/services/widget-config/index.js)

</details>



The Inspector Panel is the primary interface for examining and modifying the runtime state and configuration of components in ToolJet. It is split across two main locations: the **Right Sidebar** (for editing component properties, styles, and event handlers) and the **Left Sidebar State Inspector** (for debugging real-time values and the global dependency tree).

## Right Sidebar Inspector

The Right Sidebar contains the `Inspector` component, which dynamically renders property editors based on the selected component's type. It manages the data flow between the UI inputs and the underlying component definition in the application store.

### Architecture and Data Flow

When a user selects a component on the canvas, its ID is stored in the `selectedComponents` array. The `Inspector` component retrieves the component's definition and metadata to render the appropriate controls.

Title: Inspector Panel Data Flow
```mermaid
graph TD
    subgraph "State Management (Zustand Store)"
        Store["useStore"]
        CompSlice["componentsSlice.js"]
        ResSlice["resolvedSlice.js"]
    end

    subgraph "Inspector Panel (Right Sidebar)"
        InspectorComp["Inspector.jsx"]
        DefaultComp["DefaultComponent.jsx"]
        PropertyControls["Property/Style Controls"]
    end

    Canvas["App Canvas"] -- "setSelectedComponents()" --> CompSlice
    CompSlice -- "selectedComponentId" --> InspectorComp
    InspectorComp -- "getComponentDefinition()" --> Store
    InspectorComp --> DefaultComp
    DefaultComp -- "renderElement()" --> PropertyControls
    PropertyControls -- "setComponentProperty()" --> CompSlice
    CompSlice -- "Triggers Re-resolution" --> ResSlice
    ResSlice -- "Updated Values" --> Canvas
```

Sources: [frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx:160-195](), [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:166-167](), [frontend/src/AppBuilder/RightSideBar/Inspector/Utils.js:151-170]()

### Implementation Details

- **Dynamic Component Mapping**: The `Inspector` component checks the `componentType` of the selected widget. It maps complex widgets to specialized inspectors (e.g., `Table`, `Chart`, `Form`) or falls back to `DefaultComponent` for standard property rendering [frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx:98-158]().
- **Property Management**: Component properties are categorized into sections like `Data`, `Events`, `Layout`, and `Additional Actions` [frontend/src/AppBuilder/RightSideBar/Inspector/Components/DefaultComponent.jsx:178-227]().
- **Resolution Loop**: When a property is updated via `setComponentProperty`, the `componentsSlice` updates the source definition. This triggers the `resolvedSlice` to re-evaluate any JavaScript expressions within the properties, ensuring the canvas reflects the new state [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:12-21]().

Sources: [frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx:169-170](), [frontend/src/AppBuilder/RightSideBar/Inspector/Components/DefaultComponent.jsx:137-156]()

## Left Sidebar State Inspector

The `LeftSidebarInspector` (State Inspector) provides a read-only, hierarchical view of the application's entire runtime state. It is accessible via the "Inspect" icon in the `BaseLeftSidebar`.

### State Hierarchy and JSON Tree

The state is visualized using a `JSONTreeViewer`, which recursively renders the `currentState` object. This tree allows developers to navigate through component values, query results, and global variables.

Title: State Inspector Logic Space Mapping
```mermaid
graph LR
    subgraph "Code Entity Space"
        JS_STATE["currentStateStore.js"]
        HOOK["useCurrentState()"]
        VIEWER["JSONTreeViewer.jsx"]
        NODE["JSONNode.jsx"]
    end

    subgraph "Natural Language Space"
        DATA["Runtime Data Tree"]
        EXPOSED["Exposed Values"]
        PATH["JSON Path"]
    end

    DATA --- JS_STATE
    EXPOSED --- HOOK
    EXPOSED --- VIEWER
    PATH --- NODE
```

Sources: [frontend/src/AppBuilder/LeftSidebar/LeftSidebar.jsx:107-115](), [frontend/src/_ui/JSONTreeViewer/JSONTreeViewer.jsx:1-15](), [frontend/src/_ui/JSONTreeViewer/JSONNode.jsx:14-38]()

### Debugging Runtime State

| Category | Description | Implementation Detail |
| :--- | :--- | :--- |
| **components** | Real-time values of all widgets (e.g., `textinput1.value`). | Resolved in `resolvedSlice` and exposed to `currentStateStore`. |
| **queries** | Current data, metadata, and loading states of all queries. | Managed by `dataQueriesStore`. |
| **globals** | System-wide variables like `currentUser`, `theme`, and `constants`. | Injected into the evaluation context by the `resolver`. |

Developers can use the `JSONNode` component to interact with the state tree, including copying paths to the clipboard and navigating directly to components by clicking on their IDs in the debugger [frontend/src/_ui/JSONTreeViewer/JSONNode.jsx:72-82]().

Sources: [frontend/src/AppBuilder/LeftSidebar/LeftSidebarInspector/LeftSidebarInspector.jsx:23-55](), [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:118-123]()

## Key Classes and Functions

### Inspector Rendering & Logic
- `DefaultComponent`: The standard inspector layout that uses an `Accordion` to group property controls [frontend/src/AppBuilder/RightSideBar/Inspector/Components/DefaultComponent.jsx:104-157]().
- `renderElement`: A utility function that determines which UI control (Code editor, Toggle, Select) to render for a given property based on its metadata [frontend/src/AppBuilder/RightSideBar/Inspector/Utils.js:151-165]().
- `EventManager`: Specialized sub-component within the inspector for adding, removing, and configuring event handlers (e.g., `On click`, `On change`) [frontend/src/AppBuilder/RightSideBar/Inspector/Components/DefaultComponent.jsx:261-270]().

### State Observation
- `buildRowScopedResolver`: Applied when inspecting components inside a `ListView`. It ensures that expressions like `{{currentItem}}` are resolved correctly for the specific row context [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:130-149]().
- `JSONNode`: The core recursive component of the `JSONTreeViewer`. It handles the rendering of different data types (`Object`, `Array`, `String`, `Function`) and manages the expansion state of nodes [frontend/src/_ui/JSONTreeViewer/JSONNode.jsx:142-192]().

Sources: [frontend/src/AppBuilder/RightSideBar/Inspector/Inspector.jsx:1-15](), [frontend/src/AppBuilder/LeftSidebar/LeftSidebar.jsx:144-154](), [frontend/src/AppBuilder/_stores/slices/componentsSlice.js:118-123]()

---

