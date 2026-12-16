<!-- source: DeepWiki mcp.deepwiki.com · repo 4ian/GDevelop · extra page Instances Editor and Rendering · fetched 2026-11-12 -->

# Instances Editor and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- newIDE/app/src/InstancesEditor/InstancesAdder.js
- newIDE/app/src/InstancesEditor/InstancesMover.js
- newIDE/app/src/InstancesEditor/InstancesRenderer/LayerRenderer.js
- newIDE/app/src/InstancesEditor/InstancesRenderer/index.js
- newIDE/app/src/InstancesEditor/InstancesResizer.js
- newIDE/app/src/InstancesEditor/InstancesRotator.js
- newIDE/app/src/InstancesEditor/InstancesSelection.js
- newIDE/app/src/InstancesEditor/InstancesSelection.spec.js
- newIDE/app/src/InstancesEditor/SelectedInstances.js
- newIDE/app/src/InstancesEditor/SelectionRectangle.js
- newIDE/app/src/InstancesEditor/ViewPosition.js
- newIDE/app/src/InstancesEditor/WindowBorder.js
- newIDE/app/src/InstancesEditor/WindowMask.js
- newIDE/app/src/InstancesEditor/index.js
- newIDE/app/src/UI/KeyboardShortcuts/index.js
- newIDE/app/src/Utils/GridHelpers.js
- newIDE/app/src/Utils/Rectangle.js

</details>



The Instances Editor is the visual canvas component that displays and allows manipulation of object instances in a scene or layout. It provides the core interactive editing experience for positioning, resizing, rotating, and selecting instances on a 2D or 3D canvas. For event-based programming logic, see [Events Sheet](#3.3). For object configuration and behaviors, see [Object Editor](#3.4).

## Purpose and Scope

This system handles:
- Rendering object instances using PIXI.js (2D) and Three.js (3D)
- Coordinate transformations between canvas and scene space
- Interactive instance manipulation (move, resize, rotate)
- Selection visualization and management
- Grid snapping and alignment
- Layer-based rendering with Z-ordering
- 2D+3D hybrid rendering support

Sources: [newIDE/app/src/InstancesEditor/index.js:1-100]()

## Component Architecture

The InstancesEditor is structured as a React component that orchestrates multiple rendering and interaction subsystems.

```mermaid
graph TB
    InstancesEditor["InstancesEditor<br/>(index.js)"]
    
    subgraph "Rendering System"
        InstancesRenderer["InstancesRenderer<br/>(InstancesRenderer/index.js)"]
        LayerRenderer["LayerRenderer[]<br/>(LayerRenderer.js)"]
        RenderedInstance["RenderedInstance<br/>(from ObjectsRenderingService)"]
    end
    
    subgraph "Coordinate System"
        ViewPosition["ViewPosition<br/>(ViewPosition.js)"]
    end
    
    subgraph "Interaction Tools"
        SelectedInstances["SelectedInstances<br/>(SelectedInstances.js)"]
        InstancesMover["InstancesMover<br/>(InstancesMover.js)"]
        InstancesResizer["InstancesResizer<br/>(InstancesResizer.js)"]
        InstancesRotator["InstancesRotator<br/>(InstancesRotator.js)"]
        SelectionRectangle["SelectionRectangle<br/>(SelectionRectangle.js)"]
    end
    
    subgraph "Visual Elements"
        Grid["Grid<br/>(Grid.js)"]
        WindowBorder["WindowBorder<br/>(WindowBorder.js)"]
        WindowMask["WindowMask<br/>(WindowMask.js)"]
        Background["Background<br/>(Background.js)"]
    end
    
    subgraph "Input Handling"
        KeyboardShortcuts["KeyboardShortcuts<br/>(KeyboardShortcuts/index.js)"]
        PinchHandler["PinchHandler<br/>(PinchHandler.js)"]
        CanvasCursor["CanvasCursor<br/>(CanvasCursor.js)"]
    end
    
    InstancesEditor --> InstancesRenderer
    InstancesEditor --> ViewPosition
    InstancesEditor --> SelectedInstances
    InstancesEditor --> InstancesMover
    InstancesEditor --> InstancesResizer
    InstancesEditor --> InstancesRotator
    InstancesEditor --> SelectionRectangle
    InstancesEditor --> Grid
    InstancesEditor --> WindowBorder
    InstancesEditor --> KeyboardShortcuts
    
    InstancesRenderer --> LayerRenderer
    LayerRenderer --> RenderedInstance
    
    SelectedInstances --> InstancesResizer
    SelectedInstances --> InstancesRotator
    InstancesMover --> ViewPosition
    InstancesResizer --> ViewPosition
```

Sources: [newIDE/app/src/InstancesEditor/index.js:149-241](), [newIDE/app/src/InstancesEditor/InstancesRenderer/index.js:24-104]()

## Core Components

### InstancesEditor

The main React component managing the canvas and all editor subsystems.

**Key responsibilities:**
- Canvas initialization with PIXI.js and Three.js renderers
- Orchestration of all subsystems
- Event handling and delegation
- Animation frame loop management

**Initialization flow:**

```mermaid
graph TD
    ComponentMount["componentDidMount()"]
    InitCanvas["_initializeCanvasAndRenderer()"]
    CreateRenderers["Create PIXI/THREE renderers"]
    CreateContainers["Create PIXI containers:<br/>uiPixiContainer<br/>backgroundPixiContainer"]
    InitViewPosition["Initialize ViewPosition"]
    MountEditors["_mountEditorComponents()"]
    StartRender["_renderScene()"]
    
    ComponentMount --> InitCanvas
    InitCanvas --> CreateRenderers
    CreateRenderers --> CreateContainers
    CreateContainers --> InitViewPosition
    InitViewPosition --> MountEditors
    MountEditors --> StartRender
```

Sources: [newIDE/app/src/InstancesEditor/index.js:193-445]()

**Rendering modes:**

The editor supports two rendering configurations:

| Mode | Description | Renderers Used |
|------|-------------|----------------|
| 2D Only | Traditional 2D scene editing | PIXI.Renderer only |
| 2D+3D | Hybrid rendering for 3D objects | PIXI.Renderer + THREE.WebGLRenderer sharing GL context |

When `showObjectInstancesIn3D` is enabled, both renderers share the same WebGL context:

Sources: [newIDE/app/src/InstancesEditor/index.js:227-256]()

### InstancesRenderer

Manages rendering of all instances across multiple layers.

**Key responsibilities:**
- Layer-based rendering organization
- Coordination between PIXI.js and Three.js rendering
- Instance culling and visibility management
- Profiling counter aggregation

```mermaid
graph LR
    subgraph "InstancesRenderer"
        LayerRenderers["layersRenderers<br/>{string: LayerRenderer}"]
        PixiContainer["pixiContainer<br/>(interaction only)"]
        InstanceMeasurer["instanceMeasurer<br/>(interface)"]
    end
    
    subgraph "Per Layer"
        LayerRenderer1["LayerRenderer<br/>(layer 'Base')"]
        LayerRenderer2["LayerRenderer<br/>(layer 'UI')"]
    end
    
    LayerRenderers --> LayerRenderer1
    LayerRenderers --> LayerRenderer2
    
    InstanceMeasurer --> LayerRenderer1
    InstanceMeasurer --> LayerRenderer2
```

Sources: [newIDE/app/src/InstancesEditor/InstancesRenderer/index.js:24-180]()

### LayerRenderer

Renders all instances on a single layer, handling both 2D and 3D objects.

**Key properties:**

| Property | Type | Purpose |
|----------|------|---------|
| `renderedInstances` | `{[number]: RenderedInstance}` | Map of instance ptr to renderer |
| `pixiContainer` | `PIXI.Container` | Container for 2D rendering |
| `_threeScene` | `THREE.Scene` | Scene for 3D objects |
| `_threeGroup` | `THREE.Group` | Group for 3D instance objects |
| `_threeCamera` | `THREE.PerspectiveCamera` | Camera for 3D rendering |
| `_renderTexture` | `PIXI.RenderTexture` | Texture for 2D layer in 3D space |

Sources: [newIDE/app/src/InstancesEditor/InstancesRenderer/LayerRenderer.js:27-93]()

**3D Rendering Setup:**

For layers with 3D objects, LayerRenderer creates a complete Three.js scene:

```mermaid
graph TB
    Setup["_setup3dRendering()"]
    ThreeScene["Create THREE.Scene<br/>(Y-axis mirrored)"]
    ThreeGroup["Create THREE.Group<br/>(rotation order ZYX)"]
    Light["Add HemisphereLight"]
    Camera["Create PerspectiveCamera"]
    RenderTexture["Create PIXI.RenderTexture"]
    PlaneGeometry["Create THREE.PlaneGeometry"]
    PlaneMesh["Create THREE.Mesh<br/>(displays 2D layer)"]
    
    Setup --> ThreeScene
    ThreeScene --> ThreeGroup
    ThreeScene --> Light
    ThreeScene --> Camera
    ThreeScene --> RenderTexture
    RenderTexture --> PlaneGeometry
    PlaneGeometry --> PlaneMesh
    ThreeScene --> PlaneMesh
```

Sources: [newIDE/app/src/InstancesEditor/InstancesRenderer/LayerRenderer.js:604-712]()

## Coordinate Systems

The editor maintains two coordinate systems with transformations managed by `ViewPosition`.

### Coordinate Spaces

| Space | Description | Units | Origin |
|-------|-------------|-------|--------|
| Scene | Game world coordinates | Game units | Scene-defined |
| Canvas | Screen pixel coordinates | Pixels | Top-left of canvas |

### ViewPosition

Handles all coordinate transformations and camera positioning.

**Key methods:**

```mermaid
graph LR
    subgraph "Transformations"
        ToScene["toSceneCoordinates(x,y)<br/>[number,number]"]
        ToCanvas["toCanvasCoordinates(x,y)<br/>[number,number]"]
        ToSceneScale["toSceneScale(a)<br/>number"]
        ToCanvasScale["toCanvasScale(a)<br/>number"]
    end
    
    subgraph "State"
        ViewX["viewX<br/>(scene center X)"]
        ViewY["viewY<br/>(scene center Y)"]
        ZoomFactor["zoomFactor<br/>(from settings)"]
        Width["width"]
        Height["height"]
    end
    
    ViewX --> ToScene
    ViewY --> ToScene
    ZoomFactor --> ToScene
    Width --> ToScene
    Height --> ToScene
    
    ViewX --> ToCanvas
    ViewY --> ToCanvas
    ZoomFactor --> ToCanvas
    Width --> ToCanvas
    Height --> ToCanvas
```

Sources: [newIDE/app/src/InstancesEditor/ViewPosition.js:16-120]()

**Transformation formulas:**

Scene to Canvas:
```
canvasX = (sceneX - viewX) * zoomFactor + width/2
canvasY = (sceneY - viewY) * zoomFactor + height/2
```

Canvas to Scene:
```
sceneX = (canvasX - width/2) / zoomFactor + viewX
sceneY = (canvasY - height/2) / zoomFactor + viewY
```

Sources: [newIDE/app/src/InstancesEditor/ViewPosition.js:68-120]()

**PIXI and Three.js transformations:**

ViewPosition applies transformations differently for 2D and 3D rendering:

```mermaid
graph TB
    subgraph "PIXI Transformation"
        PixiContainer["PIXI.Container"]
        PixiPosition["position.x/y = -view * zoom + size/2"]
        PixiScale["scale.x/y = zoom"]
    end
    
    subgraph "THREE Transformation"
        ThreeCamera["THREE.Camera"]
        CameraPosition["position.x/y = view coordinates"]
        CameraZ["position.z = computed from FOV"]
        PlaneMesh["Plane Mesh"]
        PlaneScale["scale matches canvas size"]
    end
    
    PixiContainer --> PixiPosition
    PixiContainer --> PixiScale
    
    ThreeCamera --> CameraPosition
    ThreeCamera --> CameraZ
    PlaneMesh --> PlaneScale
```

Sources: [newIDE/app/src/InstancesEditor/ViewPosition.js:153-194]()

## Rendering Pipeline

The rendering pipeline executes on each animation frame, updating both 2D and 3D content.

### Render Loop

```mermaid
sequenceDiagram
    participant RAF as requestAnimationFrame
    participant IE as InstancesEditor
    participant IR as InstancesRenderer
    participant LR as LayerRenderer
    participant PIXI as PIXI.Renderer
    participant THREE as THREE.WebGLRenderer
    
    RAF->>IE: _renderScene()
    IE->>PIXI: Clear background
    IE->>IR: render()
    
    loop For each layer
        IR->>LR: render()
        LR->>LR: _computeViewBounds()
        LR->>LR: iterateOverInstancesWithZOrdering()
        
        alt 3D Mode
            LR->>PIXI: renderOnPixiRenderTexture()
            LR->>LR: updateThreePlaneTextureFromPixiRenderTexture()
            LR->>THREE: render(threeScene, threeCamera)
        else 2D Mode
            IR->>PIXI: render(layerContainer)
        end
    end
    
    IR->>PIXI: render(uiPixiContainer)
    IE->>RAF: Schedule next frame
```

Sources: [newIDE/app/src/InstancesEditor/index.js:1316-1425](), [newIDE/app/src/InstancesEditor/InstancesRenderer/index.js:194-354]()

### Instance Rendering

Each instance is rendered through a functor callback:

```mermaid
graph TD
    IterateInstances["iterateOverInstancesWithZOrdering()"]
    InvokeFunctor["instancesRenderer.invoke(instancePtr)"]
    GetOrCreate["getOrCreateRendererOfInstance()"]
    CheckVisibility["_isInstanceVisible()"]
    UpdateInstance["renderedInstance.update()"]
    UpdateZOrder["Update zOrder property"]
    AddToThree["Add to THREE.Group if 3D"]
    
    IterateInstances --> InvokeFunctor
    InvokeFunctor --> GetOrCreate
    GetOrCreate --> CheckVisibility
    CheckVisibility --> UpdateInstance
    UpdateInstance --> UpdateZOrder
    UpdateZOrder --> AddToThree
```

Sources: [newIDE/app/src/InstancesEditor/InstancesRenderer/LayerRenderer.js:163-235]()

### Culling

Instances outside the view are hidden to improve performance:

**View bounds calculation:**
- Compute visible area in scene coordinates
- Add 1000px margin to handle cursor movement and 3D object bounds
- Store as `viewTopLeft` and `viewBottomRight`

**Visibility check:**
- Get instance AABB (Axis-Aligned Bounding Box)
- Test if AABB intersects with view bounds
- Set `pixiObject.visible` and `threeObject.visible` accordingly

Sources: [newIDE/app/src/InstancesEditor/InstancesRenderer/LayerRenderer.js:547-596]()

## Instance Manipulation

The editor provides interactive tools for transforming instances.

### Selection System

**InstancesSelection** tracks selected instances:

```mermaid
graph TB
    Selection["InstancesSelection<br/>(array of gdInitialInstance)"]
    
    subgraph "Selection Operations"
        SelectSingle["selectInstance(instance, multiSelect)"]
        SelectMultiple["selectInstances(instances[])"]
        Unselect["unselectInstance(instance)"]
        Clear["clearSelection()"]
    end
    
    subgraph "Filters"
        LayerLocks["layersLocks: {string: boolean}"]
        SealedCheck["Check instance.isSealed()"]
    end
    
    Selection --> SelectSingle
    Selection --> SelectMultiple
    Selection --> Unselect
    Selection --> Clear
    
    SelectSingle --> LayerLocks
    SelectSingle --> SealedCheck
```

Sources: [newIDE/app/src/InstancesEditor/InstancesSelection.js:7-129]()

**SelectedInstances** renders selection visualization:

- Blue/red rectangles around selected instances
- Resize handles at 8 positions (corners and edges)
- Rotate handle above selection
- Hit areas for interaction

Sources: [newIDE/app/src/InstancesEditor/SelectedInstances.js:73-421]()

### InstancesMover

Handles translation of instances with grid snapping.

**Move operation:**

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Moving: startMove(startX, startY)
    Moving --> Moving: moveBy(deltaX, deltaY)
    Moving --> Idle: endMove()
    
    note right of Moving
        - Store initial positions
        - Accumulate deltas
        - Calculate magnet corner
        - Round to grid
        - Update instance positions
    end note
```

Sources: [newIDE/app/src/InstancesEditor/InstancesMover.js:7-171]()

**Grid snapping logic:**

The mover identifies the "magnet corner" based on the grabbing position:
1. Determine which corner is nearest to the initial grab point
2. Apply cumulative delta to that corner
3. Round the corner to grid
4. Offset all instances by the rounded delta

This keeps the corner under the cursor aligned to the grid while maintaining relative positions.

Sources: [newIDE/app/src/InstancesEditor/InstancesMover.js:73-149]()

### InstancesResizer

Handles scaling instances from 8 grab handles.

**Resize grabbing locations:**

| Location | X Movement | Y Movement | Shape |
|----------|-----------|-----------|-------|
| TopLeft | Yes | Yes | Square |
| TopRight | Yes | Yes | Square |
| BottomLeft | Yes | Yes | Square |
| BottomRight | Yes | Yes | Square |
| Top | No | Yes | Rectangle |
| Bottom | No | Yes | Rectangle |
| Left | Yes | No | Rectangle |
| Right | Yes | No | Rectangle |

Sources: [newIDE/app/src/InstancesEditor/InstancesResizer.js:7-43]()

**Resize algorithm:**

```mermaid
graph TD
    StartResize["resizeBy(deltaX, deltaY, location)"]
    GetSelection["Get selection AABB"]
    RoundGrabPos["Round grab position to grid"]
    CalcScale["Calculate scaleX, scaleY"]
    CheckProportional["Proportional resize?"]
    CheckRotated["Any rotated instances?"]
    MatchScales["Match scaleX = scaleY"]
    ClampScale["Clamp to minimum scale"]
    ApplyTransform["Transform each instance"]
    
    StartResize --> GetSelection
    GetSelection --> RoundGrabPos
    RoundGrabPos --> CalcScale
    CalcScale --> CheckProportional
    CheckProportional --> CheckRotated
    CheckRotated --> MatchScales
    MatchScales --> ClampScale
    ClampScale --> ApplyTransform
```

Sources: [newIDE/app/src/InstancesEditor/InstancesResizer.js:136-372]()

**Rotation handling:**

For instances rotated by 90° or 270°, the resizer swaps X and Y scale factors to account for the rotated coordinate system while maintaining the visual resize direction.

Sources: [newIDE/app/src/InstancesEditor/InstancesResizer.js:316-347]()

### InstancesRotator

Handles rotation of instances around a fixed point.

**Rotation state:**

```mermaid
graph LR
    subgraph "Initial State"
        InitialAngles["_instanceAngles<br/>{ptr: angle}"]
        InitialPositions["_instancePositions<br/>{ptr: {x,y}}"]
        InitialAABBs["_instanceAABBs<br/>{ptr: Rectangle}"]
        FixedPoint["_fixedPoint<br/>[x,y] (selection center)"]
    end
    
    subgraph "Rotation State"
        TotalDeltaX["totalDeltaX"]
        TotalDeltaY["totalDeltaY"]
    end
    
    subgraph "Computed"
        NewAngle["New angle from atan2"]
        NewPosition["Rotate position around fixed point"]
    end
    
    TotalDeltaX --> NewAngle
    TotalDeltaY --> NewAngle
    InitialAngles --> NewAngle
    
    FixedPoint --> NewPosition
    InitialPositions --> NewPosition
    InitialAABBs --> NewPosition
```

Sources: [newIDE/app/src/InstancesEditor/InstancesRotator.js:5-150]()

**Proportional rotation:**

When shift is pressed, angles snap to 15° increments:
```
proportionalAngle = round(angle / 15) * 15
```

Sources: [newIDE/app/src/InstancesEditor/InstancesRotator.js:32-43]()

## Event Handling

User interactions are processed through multiple event handlers.

### Mouse and Touch Events

```mermaid
graph TB
    subgraph "Background Events"
        MouseDown["_onDownBackground()"]
        MouseUp["_onUpBackground()"]
        MouseMove["_onMouseMove()"]
        PanMove["_onPanMove()"]
        PanEnd["_onPanEnd()"]
    end
    
    subgraph "Instance Events"
        InstanceClick["_onInstanceClicked()"]
        InstanceDown["_onDownInstance()"]
        InstanceUp["_onUpInstance()"]
        InstanceMove["_onMoveInstance()"]
        InstanceDouble["_onInstanceDoubleClicked()"]
    end
    
    subgraph "Actions"
        StartSelection["Start selection rectangle"]
        MoveInstances["Move selected instances"]
        SelectInstance["Select instance"]
        OpenProperties["Open instance properties"]
    end
    
    MouseDown --> StartSelection
    PanMove --> MoveInstances
    InstanceClick --> SelectInstance
    InstanceDouble --> OpenProperties
```

Sources: [newIDE/app/src/InstancesEditor/index.js:1490-1883]()

### Keyboard Shortcuts

**KeyboardShortcuts** manages modifier keys and shortcuts:

| Key | Action | Modifier Check |
|-----|--------|----------------|
| Arrow Keys | Move selection | `onMove` |
| Delete/Backspace | Delete selection | `onDelete` |
| Ctrl/Cmd+C | Copy | `onCopy` |
| Ctrl/Cmd+V | Paste | `onPaste` |
| Ctrl/Cmd+D | Duplicate | `onDuplicate` |
| Ctrl/Cmd+Z | Undo | `onUndo` |
| Ctrl/Cmd+Shift+Z | Redo | `onRedo` |
| Space | Pan view | `shouldMoveView()` |
| Shift | Multi-select / Proportional resize | `shouldMultiSelect()` |
| Alt | Disable grid snap | `shouldNotSnapToGrid()` |

Sources: [newIDE/app/src/UI/KeyboardShortcuts/index.js:35-378]()

### Interaction Modes

The editor switches between interaction modes based on modifier keys and mouse buttons:

```mermaid
stateDiagram-v2
    [*] --> Default
    Default --> SelectionRect: Shift+Drag on background
    Default --> PanView: Space held or middle mouse
    Default --> MoveInstances: Drag on instance
    Default --> ResizeInstances: Drag resize handle
    Default --> RotateInstances: Drag rotate handle
    
    SelectionRect --> Default: Release
    PanView --> Default: Release space/middle mouse
    MoveInstances --> Default: Release
    ResizeInstances --> Default: Release
    RotateInstances --> Default: Release
```

Sources: [newIDE/app/src/InstancesEditor/index.js:1490-1883]()

## Grid and Snapping

Grid snapping is controlled by `InstancesEditorSettings` and implemented in `GridHelpers`.

**Grid types:**

| Type | Description | Snap Behavior |
|------|-------------|---------------|
| `rectangular` | Standard orthogonal grid | Round to nearest grid intersection |
| `isometric` | Diamond-shaped grid | Round to diamond cell center (half-cells) |

Sources: [newIDE/app/src/Utils/GridHelpers.js:35-101]()

**Snap operations:**

```mermaid
graph TD
    CheckSettings["Check snap && grid enabled"]
    CheckAlt["Check Alt key (disable snap)"]
    GetPosition["Get position to snap"]
    RoundPos["roundPositionsToGrid()"]
    IsometricCheck{"Grid type?"}
    RectSnap["Round to grid cell"]
    IsoSnap["Round to half-cell<br/>(avoiding odd-sum cells)"]
    
    CheckSettings --> CheckAlt
    CheckAlt --> GetPosition
    GetPosition --> RoundPos
    RoundPos --> IsometricCheck
    IsometricCheck -->|rectangular| RectSnap
    IsometricCheck -->|isometric| IsoSnap
```

Sources: [newIDE/app/src/Utils/GridHelpers.js:5-131]()

## 2D+3D Hybrid Rendering

When `showObjectInstancesIn3D` is enabled, the editor uses a hybrid rendering approach.

### Shared WebGL Context

Both PIXI.js and Three.js share the same WebGL context:

```mermaid
graph TB
    Canvas["HTMLCanvasElement"]
    ThreeRenderer["THREE.WebGLRenderer"]
    PixiRenderer["PIXI.Renderer"]
    GLContext["Shared WebGLRenderingContext"]
    
    Canvas --> ThreeRenderer
    ThreeRenderer --> GLContext
    GLContext --> PixiRenderer
    PixiRenderer --> Canvas
```

Sources: [newIDE/app/src/InstancesEditor/index.js:231-254]()

### Layer Rendering Process

For layers with both 2D and 3D objects:

```mermaid
sequenceDiagram
    participant LR as LayerRenderer
    participant PIXI as PIXI.Renderer
    participant RT as RenderTexture
    participant THREE as THREE.WebGLRenderer
    participant Plane as Plane Mesh
    
    LR->>PIXI: Reset state
    LR->>PIXI: renderOnPixiRenderTexture()
    PIXI->>RT: Render 2D layer
    
    LR->>LR: updateThreePlaneTextureFromPixiRenderTexture()
    LR->>Plane: Set texture = RT WebGL texture
    
    LR->>PIXI: Reset state
    LR->>THREE: Reset state
    LR->>THREE: render(threeScene, threeCamera)
    THREE->>Plane: Render plane with 2D texture
    THREE->>THREE: Render 3D objects
```

Sources: [newIDE/app/src/InstancesRenderer/index.js:289-330](), [newIDE/app/src/InstancesEditor/InstancesRenderer/LayerRenderer.js:749-804]()

### Texture Sharing

The 2D rendering is made available to Three.js by sharing the internal WebGL texture:

```javascript
// Get PixiJS internal WebGL texture
const glTexture = renderTexture.baseTexture._glTextures[pixiRenderer.CONTEXT_UID];

// Share with Three.js by setting internal reference
const threeTexture = threeRenderer.properties.get(threePlaneTexture);
threeTexture.__webglTexture = glTexture.texture;
```

Sources: [newIDE/app/src/InstancesEditor/InstancesRenderer/LayerRenderer.js:786-804]()

## Performance Considerations

The rendering system includes several optimization strategies:

**Culling:**
- Instances outside view bounds are set to `visible = false`
- 1000px margin added to view bounds for edge cases
- Reduces PIXI/Three.js rendering load

**FPS Limiting:**
- Active editing: 60 FPS
- Idle: 10 FPS
- Interactions trigger fps limiter

**State Management:**
- WebGL state reset between PIXI/Three.js renders
- Prevents state bleed and rendering artifacts

**Profiling:**
- BasicProfilingCounters track rendering times per object type
- Visible in ProfilerBar when enabled

Sources: [newIDE/app/src/InstancesEditor/index.js:154](), [newIDE/app/src/InstancesEditor/InstancesRenderer/LayerRenderer.js:565-596](), [newIDE/app/src/InstancesEditor/InstancesRenderer/BasicProfilingCounters.js]()

---

