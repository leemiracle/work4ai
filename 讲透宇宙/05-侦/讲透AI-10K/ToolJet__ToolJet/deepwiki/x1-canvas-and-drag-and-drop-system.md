<!-- source: DeepWiki mcp.deepwiki.com · repo ToolJet/ToolJet · extra page Canvas and Drag-and-Drop System · fetched 2026-11-19 -->

# Canvas and Drag-and-Drop System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/assets/images/dynamic-height-info.svg](frontend/assets/images/dynamic-height-info.svg)
- [frontend/src/AppBuilder/AppCanvas/AppCanvas.jsx](frontend/src/AppBuilder/AppCanvas/AppCanvas.jsx)
- [frontend/src/AppBuilder/AppCanvas/ConfigHandle/ConfigHandle.jsx](frontend/src/AppBuilder/AppCanvas/ConfigHandle/ConfigHandle.jsx)
- [frontend/src/AppBuilder/AppCanvas/ConfigHandle/configHandle.scss](frontend/src/AppBuilder/AppCanvas/ConfigHandle/configHandle.scss)
- [frontend/src/AppBuilder/AppCanvas/Container.jsx](frontend/src/AppBuilder/AppCanvas/Container.jsx)
- [frontend/src/AppBuilder/AppCanvas/GhostWidgets.jsx](frontend/src/AppBuilder/AppCanvas/GhostWidgets.jsx)
- [frontend/src/AppBuilder/AppCanvas/Grid/Grid.css](frontend/src/AppBuilder/AppCanvas/Grid/Grid.css)
- [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx](frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx)
- [frontend/src/AppBuilder/AppCanvas/Grid/gridUtils.js](frontend/src/AppBuilder/AppCanvas/Grid/gridUtils.js)
- [frontend/src/AppBuilder/AppCanvas/Grid/helpers/dragEnd.js](frontend/src/AppBuilder/AppCanvas/Grid/helpers/dragEnd.js)
- [frontend/src/AppBuilder/AppCanvas/Grid/hooks/useCanvasAutoScroll.js](frontend/src/AppBuilder/AppCanvas/Grid/hooks/useCanvasAutoScroll.js)
- [frontend/src/AppBuilder/AppCanvas/Grid/hooks/useDropVirtualMoveableGhost.js](frontend/src/AppBuilder/AppCanvas/Grid/hooks/useDropVirtualMoveableGhost.js)
- [frontend/src/AppBuilder/AppCanvas/Grid/hooks/useElementGuidelines.js](frontend/src/AppBuilder/AppCanvas/Grid/hooks/useElementGuidelines.js)
- [frontend/src/AppBuilder/AppCanvas/Hooks/useAppPageSidebarHeight.js](frontend/src/AppBuilder/AppCanvas/Hooks/useAppPageSidebarHeight.js)
- [frontend/src/AppBuilder/AppCanvas/Hooks/useCanvasDropHandler.js](frontend/src/AppBuilder/AppCanvas/Hooks/useCanvasDropHandler.js)
- [frontend/src/AppBuilder/AppCanvas/Selecto.jsx](frontend/src/AppBuilder/AppCanvas/Selecto.jsx)
- [frontend/src/AppBuilder/AppCanvas/WidgetWrapper.jsx](frontend/src/AppBuilder/AppCanvas/WidgetWrapper.jsx)
- [frontend/src/AppBuilder/AppCanvas/appCanvas.scss](frontend/src/AppBuilder/AppCanvas/appCanvas.scss)
- [frontend/src/AppBuilder/AppCanvas/appCanvasConstants.js](frontend/src/AppBuilder/AppCanvas/appCanvasConstants.js)
- [frontend/src/AppBuilder/AppCanvas/appCanvasUtils.js](frontend/src/AppBuilder/AppCanvas/appCanvasUtils.js)
- [frontend/src/AppBuilder/AppCanvas/selecto.scss](frontend/src/AppBuilder/AppCanvas/selecto.scss)
- [frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/DragLayer.jsx](frontend/src/AppBuilder/RightSideBar/ComponentManagerTab/DragLayer.jsx)
- [frontend/src/AppBuilder/Widgets/Listview/Listview.jsx](frontend/src/AppBuilder/Widgets/Listview/Listview.jsx)
- [frontend/src/AppBuilder/Widgets/Listview/ListviewSubcontainer.jsx](frontend/src/AppBuilder/Widgets/Listview/ListviewSubcontainer.jsx)
- [frontend/src/AppBuilder/Widgets/ModalV2/ModalV2.jsx](frontend/src/AppBuilder/Widgets/ModalV2/ModalV2.jsx)
- [frontend/src/AppBuilder/_stores/slices/appSlice.js](frontend/src/AppBuilder/_stores/slices/appSlice.js)
- [frontend/src/AppBuilder/_stores/slices/gridSlice.js](frontend/src/AppBuilder/_stores/slices/gridSlice.js)
- [frontend/src/AppBuilder/_stores/utils/dynamicHeightReflow.js](frontend/src/AppBuilder/_stores/utils/dynamicHeightReflow.js)
- [frontend/src/AppBuilder/_stores/utils/dynamicHeightReflowFlexContainer.js](frontend/src/AppBuilder/_stores/utils/dynamicHeightReflowFlexContainer.js)
- [frontend/src/_components/ConfigHandleButton.jsx](frontend/src/_components/ConfigHandleButton.jsx)
- [frontend/src/_components/_styles/config-handle-button.scss](frontend/src/_components/_styles/config-handle-button.scss)
- [frontend/src/_hooks/useDynamicHeight.jsx](frontend/src/_hooks/useDynamicHeight.jsx)
- [frontend/src/_stores/gridStore.js](frontend/src/_stores/gridStore.js)

</details>



The Canvas and Drag-and-Drop System is the core visual editor interface of ToolJet that allows users to build applications by placing, positioning, and configuring UI components. It manages a complex coordinate system based on a 43-column grid, handles real-time layout reflow for dynamic-height widgets, and coordinates selection and movement via `react-dnd` and `react-moveable`.

## Overview

The Canvas System provides a visual workspace where users can drag widgets from the Component Library and position them on a grid. The system supports both desktop and mobile layouts, allowing developers to create responsive applications.

### System Architecture Diagram

```mermaid
flowchart TD
    subgraph "Canvas Core"
        AppCanvas["AppCanvas.jsx"] --> Grid["Grid.jsx"]
        AppCanvas --> Container["Container.jsx"]
        Grid --> Moveable["react-moveable"]
    end
    
    subgraph "Widget Pipeline"
        Container --> WidgetWrapper["WidgetWrapper.jsx"]
        WidgetWrapper --> RenderWidget["RenderWidget.jsx"]
        RenderWidget --> Component["Actual Widget Component"]
    end
    
    subgraph "State & Reflow"
        GridSlice["gridSlice.js (Zustand)"] -- "temporaryLayouts" --> WidgetWrapper
        ReflowEngine["dynamicHeightReflow.js"] -- "buildReflowPatch" --> GridSlice
        ComponentsSlice["componentsSlice.js"] -- "canonical layouts" --> WidgetWrapper
    end
    
    Grid -- "drag/resize events" --> ReflowEngine
```

Sources:
- [frontend/src/AppBuilder/AppCanvas/AppCanvas.jsx:1-153]()
- [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:1-150]()
- [frontend/src/AppBuilder/AppCanvas/WidgetWrapper.jsx:30-100]()
- [frontend/src/AppBuilder/_stores/slices/gridSlice.js:1-48]()

## Grid System and Layout

The ToolJet canvas uses a fixed-column grid system for positioning components.

### Grid Configuration
- **Column Count**: The canvas is divided into 43 columns, defined by the `NO_OF_GRIDS` constant [frontend/src/AppBuilder/AppCanvas/appCanvasConstants.js:10]().
- **Grid Height**: The vertical unit of measurement is 10 pixels, defined by the `GRID_HEIGHT` constant [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:77]().
- **Snapping**: Positions are snapped to the nearest grid unit during drag-and-drop operations using the `snapToGrid` utility, which rounds horizontal positions to `canvasWidth / 43` and vertical positions to multiples of 10 [frontend/src/AppBuilder/AppCanvas/appCanvasUtils.js:22-28]().

### Coordinate System Mapping
Components store layout data for multiple breakpoints (desktop/mobile). Each layout object contains:
- `top`: Vertical position in pixels.
- `left`: Horizontal position in grid units (0-42).
- `width`: Width in grid units.
- `height`: Height in pixels.

Sources:
- [frontend/src/AppBuilder/AppCanvas/appCanvasConstants.js:1-20]()
- [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:77-110]()
- [frontend/src/AppBuilder/AppCanvas/appCanvasUtils.js:22-28]()
- [frontend/src/AppBuilder/AppCanvas/WidgetWrapper.jsx:150-170]()

## Dynamic Height Reflow Engine

ToolJet features a dynamic height system where components (like Tables, ListViews, or TextAreas) can grow based on their content, pushing down components below them to prevent overlap.

### Reflow Process
1. **Measurement**: When a widget's content changes, its height is measured in the DOM.
2. **Scheduling**: The `scheduleReflow` function in `gridSlice.js` batches these requests using `requestAnimationFrame` to prevent layout thrashing [frontend/src/AppBuilder/_stores/slices/gridSlice.js:56-71]().
3. **Reflow Calculation**: The engine in `dynamicHeightReflow.js` calculates a "patch" of temporary layout overrides. If a component grows, it identifies "blockers" (widgets canonically below it that horizontally overlap) and shifts their `top` position [frontend/src/AppBuilder/_stores/utils/dynamicHeightReflow.js:25-52]().
4. **Temporary Layouts**: These overrides are stored in `temporaryLayouts` within the `gridSlice` [frontend/src/AppBuilder/_stores/slices/gridSlice.js:38]().

### Widget Wrapper Pipeline
The `WidgetWrapper` acts as a middleware that intercepts the canonical layout from the store and merges it with `temporaryLayouts` before rendering the actual widget [frontend/src/AppBuilder/AppCanvas/WidgetWrapper.jsx:78-81]().

### Data Flow: Natural Language to Code Entities

```mermaid
sequenceDiagram
    participant W as "Widget Component"
    participant S as "scheduleReflow (gridSlice.js)"
    participant E as "buildReflowPatch (dynamicHeightReflow.js)"
    participant GS as "temporaryLayouts (gridSlice.js)"
    participant WW as "WidgetWrapper.jsx"

    W->>S: "Content height changed"
    S->>E: "flushReflows()"
    E->>E: "Calculate new T.top based on blockers"
    E->>GS: "setTemporaryLayouts(patch)"
    GS->>WW: "Re-render triggered by Zustand"
    WW->>WW: "merge(canonicalLayout, temporaryLayout)"
    WW->>W: "Render with new top/height"
```

Sources:
- [frontend/src/AppBuilder/_stores/slices/gridSlice.js:50-100]()
- [frontend/src/AppBuilder/AppCanvas/WidgetWrapper.jsx:77-100]()
- [frontend/src/AppBuilder/_stores/utils/dynamicHeightReflow.js:1-150]()

## Drag-and-Drop Implementation

The system integrates `react-dnd` for dragging new widgets into the canvas and `react-moveable` for manipulating existing components.

### Dragging New Components
- **Source**: Components dragged from the sidebar use `react-dnd`.
- **Ghost Preview**: The `useDropVirtualMoveableGhost` hook manages a virtual ghost element that follows the cursor, providing a preview of the widget's landing spot [frontend/src/AppBuilder/AppCanvas/Container.jsx:86-140]().
- **Drop Handling**: The `addNewWidgetToTheEditor` function in `appCanvasUtils.js` generates a new component definition, including a unique UUID, default properties, and layout coordinates based on the drop position [frontend/src/AppBuilder/AppCanvas/appCanvasUtils.js:31-169]().

### Moveable Integration
The `Grid.jsx` component renders the `Moveable` overlay when components are selected [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:3-4]().
- **Handles**: Supports 8-direction resizing handles (`nw`, `n`, `ne`, `w`, `e`, `sw`, `s`, `se`) [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:72-75]().
- **Guidelines**: Alignment is aided by `elementGuidelines`, which provide visual snapping cues relative to other components on the canvas [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:151]().

Sources:
- [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:1-150]()
- [frontend/src/AppBuilder/AppCanvas/Container.jsx:92-140]()
- [frontend/src/AppBuilder/AppCanvas/appCanvasUtils.js:31-169]()
- [frontend/src/AppBuilder/AppCanvas/Grid/hooks/useDropVirtualMoveableGhost.js:1-20]()

## Component Selection and Multi-Select

Selection is managed via the `componentsSlice` and visualized in the `Grid`.

- **Single Selection**: Updates the `selectedComponents` array in the store.
- **Multi-Select**: Handled by `Selecto.jsx`, which allows users to draw a selection box to select multiple widgets simultaneously [frontend/src/AppBuilder/AppCanvas/Selecto.jsx:1-30]().
- **Group Operations**: When multiple components are selected, `Moveable` targets the group, allowing simultaneous movement and resizing [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:134-139]().

Sources:
- [frontend/src/AppBuilder/AppCanvas/Grid/Grid.jsx:122-140]()
- [frontend/src/AppBuilder/AppCanvas/Selecto.jsx:1-30]()

## Canvas Scaling and Responsiveness

The canvas dynamically calculates its width and height based on the viewport and the current layout mode.

- **Mobile Layout**: If `currentLayout` is set to `mobile`, the canvas width is constrained. `WidgetWrapper` reads the `mobile` layout object for positioning [frontend/src/AppBuilder/AppCanvas/AppCanvas.jsx:65-70]().
- **Canvas Bottom Height**: The `updateCanvasBottomHeight` function in `appSlice.js` calculates the total height of the canvas by finding the component with the largest `top + height` value. This ensures the scroll area (`canvas-content`) always accommodates all widgets, including those pushed down by the reflow engine [frontend/src/AppBuilder/_stores/slices/appSlice.js:124-171]().
- **Module Scaling**: For embedded modules with dynamic height, the inner canvas sizes itself to its reflowed content so the parent `ModuleViewer` can measure it and reflow accordingly [frontend/src/AppBuilder/_stores/slices/appSlice.js:187-200]().

Sources:
- [frontend/src/AppBuilder/AppCanvas/AppCanvas.jsx:45-153]()
- [frontend/src/AppBuilder/_stores/slices/appSlice.js:124-200]()
- [frontend/src/AppBuilder/AppCanvas/appCanvasUtils.js:114-120]()

---

