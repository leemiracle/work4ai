<!-- source: DeepWiki mcp.deepwiki.com · repo 4sval/FModel · page 5 3D Visualization (Snooper) · fetched 2026-11-16 -->

# 3D Visualization (Snooper)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Views/Snooper/Camera.cs](FModel/Views/Snooper/Camera.cs)
- [FModel/Views/Snooper/Options.cs](FModel/Views/Snooper/Options.cs)
- [FModel/Views/Snooper/Renderer.cs](FModel/Views/Snooper/Renderer.cs)
- [FModel/Views/Snooper/Shading/Material.cs](FModel/Views/Snooper/Shading/Material.cs)
- [FModel/Views/Snooper/Shading/Texture.cs](FModel/Views/Snooper/Shading/Texture.cs)
- [FModel/Views/Snooper/Shading/TextureHelper.cs](FModel/Views/Snooper/Shading/TextureHelper.cs)
- [FModel/Views/Snooper/SnimGui.cs](FModel/Views/Snooper/SnimGui.cs)
- [FModel/Views/Snooper/Snooper.cs](FModel/Views/Snooper/Snooper.cs)

</details>



## Purpose

This page provides an overview of the **Snooper** 3D viewer subsystem, explaining its purpose, architecture, and integration with the main FModel application. Snooper is FModel's built-in 3D visualization tool that allows users to preview Unreal Engine assets such as static meshes, skeletal meshes, materials, animations, and complete game worlds in an interactive OpenGL-based viewport with an ImGui user interface.

For detailed information about specific Snooper subsystems, see:
- Architecture and window management: [Snooper Architecture & Window](#5.1)
- Rendering pipeline and shaders: [Rendering Engine](#5.2)
- Scene state and management: [Scene State Management](#5.3)
- 3D models and geometry: [Model System](#5.4)
- Skeletal animations: [Animation System](#5.5)
- Camera controls: [Camera & Input](#5.6)
- User interface panels: [ImGui Interface](#5.7)

---

## What is Snooper?

Snooper is a standalone 3D viewer window that runs alongside FModel's main application window. It provides:

- **Real-time 3D rendering** using OpenGL with PBR (Physically Based Rendering) shaders.
- **Interactive ImGui interface** with multiple inspection panels (Outliner, Details, Timeline, Material Inspector, etc.).
- **Asset preview capabilities** for meshes, materials, skeletal animations, and entire game levels.
- **Multi-instance support** where a single mesh can be displayed multiple times with different transforms.
- **Socket attachment system** for hierarchical model relationships.
- **Animation playback** with timeline controls and prop attachments.

The name "Snooper" reflects its purpose: to "snoop" into game assets and provide an accurate preview of how they appear in-engine.

**Sources:** [FModel/Views/Snooper/Snooper.cs:19-234]()

---

## High-Level Architecture

The Snooper subsystem follows a clear separation of concerns between window management, rendering, and UI:

### Snooper System Components

```mermaid
graph TB
    subgraph "Main Application"
        CUE4ParseVM["CUE4ParseViewModel<br/>(Asset Manager)"]
        ThreadWorker["ThreadWorkerViewModel<br/>(Async Operations)"]
    end
    
    subgraph "Snooper Window (GameWindow)"
        Snooper["Snooper<br/>OpenTK GameWindow"]
        Framebuffer["FramebufferObject<br/>Off-screen Rendering"]
    end
    
    subgraph "Rendering Layer"
        Renderer["Renderer<br/>Scene Manager"]
        Camera["Camera<br/>FlyCam/Arcball"]
        Picking["PickingTexture<br/>Object Selection"]
        Shaders["Shaders<br/>default/outline/light/bone"]
    end
    
    subgraph "State Management"
        Options["Options<br/>Scene State"]
        Models["Models Dictionary"]
        Lights["Lights List"]
        Animations["Animations List"]
        Icons["Icons Dictionary"]
    end
    
    subgraph "UI Layer"
        SnimGui["SnimGui<br/>ImGui Controller"]
        ImGuiController["ImGuiController<br/>OpenTK Integration"]
        Windows["UI Windows<br/>Outliner/Details/Timeline/etc"]
    end
    
    CUE4ParseVM -->|TryLoadExport| Snooper
    ThreadWorker -->|Async Load| Renderer
    
    Snooper --> Framebuffer
    Snooper --> Renderer
    Snooper --> SnimGui
    
    Renderer --> Camera
    Renderer --> Picking
    Renderer --> Shaders
    Renderer --> Options
    
    Options --> Models
    Options --> Lights
    Options --> Animations
    Options --> Icons
    
    SnimGui --> ImGuiController
    SnimGui --> Windows
    SnimGui -->|Read/Write| Options
```

**Sources:** [FModel/Views/Snooper/Snooper.cs:19-60](), [FModel/Views/Snooper/Renderer.cs:45-80](), [FModel/Views/Snooper/SnimGui.cs:60-91](), [FModel/Views/Snooper/Options.cs:16-65]()

---

## Core Components

### Snooper (GameWindow)

The `Snooper` class is the top-level container, inheriting from OpenTK's `GameWindow`. It orchestrates the render loop, window lifecycle, and coordinates between the renderer and UI.

| Property | Type | Purpose |
|----------|------|---------|
| `Framebuffer` | `FramebufferObject` | Off-screen render target for viewport [FModel/Views/Snooper/Snooper.cs:21]() |
| `Renderer` | `Renderer` | Core 3D rendering engine [FModel/Views/Snooper/Snooper.cs:22]() |
| `_gui` | `SnimGui` | ImGui interface layer [FModel/Views/Snooper/Snooper.cs:24]() |

Key methods:
- `TryLoadExport()`: Entry point for loading assets from main application [FModel/Views/Snooper/Snooper.cs:37]().
- `WindowShouldClose()`: Controls window visibility and game loop [FModel/Views/Snooper/Snooper.cs:43]().
- `Run()`: Starts the render loop (called from main thread) [FModel/Views/Snooper/Snooper.cs:61]().

**Sources:** [FModel/Views/Snooper/Snooper.cs:19-70]()

### Renderer

The `Renderer` class manages the 3D scene, including models, lights, animations, and camera. It implements the rendering pipeline with multiple passes.

| Property | Type | Purpose |
|----------|------|---------|
| `CameraOp` | `Camera` | Camera position and viewing matrices [FModel/Views/Snooper/Renderer.cs:63]() |
| `Picking` | `PickingTexture` | Object selection via mouse click [FModel/Views/Snooper/Renderer.cs:64]() |
| `Options` | `Options` | Central scene state manager [FModel/Views/Snooper/Renderer.cs:65]() |
| `ShowSkybox` | `bool` | Toggle skybox rendering [FModel/Views/Snooper/Renderer.cs:56]() |
| `ShowGrid` | `bool` | Toggle grid plane rendering [FModel/Views/Snooper/Renderer.cs:57]() |
| `ShowLights` | `bool` | Toggle light gizmo rendering [FModel/Views/Snooper/Renderer.cs:58]() |
| `Color` | `VertexColor` | Vertex color visualization mode [FModel/Views/Snooper/Renderer.cs:61]() |

**Sources:** [FModel/Views/Snooper/Renderer.cs:45-115]()

### SnimGui

The `SnimGui` class provides the ImGui-based user interface layer. It manages multiple window panels and handles user interactions.

| Component | Purpose |
|-----------|---------|
| `Controller` | `ImGuiController` - OpenTK/ImGui integration [FModel/Views/Snooper/SnimGui.cs:62]() |
| `_swapper` | `Swap` - Modal dialog for material/animation swapping [FModel/Views/Snooper/SnimGui.cs:63]() |
| `_saver` | `Save` - Modal dialog for save operations [FModel/Views/Snooper/SnimGui.cs:64]() |

**Sources:** [FModel/Views/Snooper/SnimGui.cs:60-116]()

### Options

The `Options` class serves as the central state manager for the scene. It maintains the collections of objects and the selection state.

| Field/Property | Type | Purpose |
|----------------|------|---------|
| `Models` | `Dictionary<FGuid, UModel>` | All loaded models in the scene [FModel/Views/Snooper/Options.cs:23]() |
| `Textures` | `Dictionary<FGuid, Texture>` | Cache of loaded textures [FModel/Views/Snooper/Options.cs:24]() |
| `Lights` | `List<Light>` | Active point and spot lights [FModel/Views/Snooper/Options.cs:25]() |
| `Animations` | `List<Animation>` | Loaded skeletal animations [FModel/Views/Snooper/Options.cs:28]() |
| `Tracker` | `TimeTracker` | Logic for animation timing and playback [FModel/Views/Snooper/Options.cs:27]() |
| `SelectedModel`| `FGuid` | GUID of the currently active model [FModel/Views/Snooper/Options.cs:18]() |

**Sources:** [FModel/Views/Snooper/Options.cs:16-41]()

---

## Integration with Main Application

Snooper integrates with FModel's main application through `CUE4ParseViewModel`, which serves as the bridge between asset extraction and 3D visualization.

### Data Flow and Interaction

```mermaid
sequenceDiagram
    participant User
    participant MainWindow
    participant CUE4ParseVM
    participant Snooper
    participant Renderer
    participant Options
    
    User->>MainWindow: Double-click mesh asset
    MainWindow->>CUE4ParseVM: Extract(entry)
    
    alt Should Preview in 3D
        CUE4ParseVM->>Snooper: TryLoadExport(dummy, export)
        Snooper->>Renderer: Load(cancellation, dummy, export)
        Renderer->>Options: Add Models/Lights
        Snooper->>Snooper: Run()
        Snooper-->>User: Display 3D window
    end
    
    User->>Snooper: Press Z (animate)
    Snooper->>Snooper: WindowShouldClose(true, false)
    Note over Snooper, CUE4ParseVM: Waiting for animation extraction
    User->>MainWindow: Double-click animation
    CUE4ParseVM->>Renderer: Animate(animSequence)
    Renderer->>Options: AddAnimation(animation)
    Snooper->>Snooper: Run()
    Snooper-->>User: Resume 3D window with animation
```

**Sources:** [FModel/Views/Snooper/Renderer.cs:82-115](), [FModel/Views/Snooper/Renderer.cs:124-162](), [FModel/Views/Snooper/Snooper.cs:37-70]()

---

## Rendering Pipeline

The `Renderer.Render()` method executes multiple rendering passes each frame, coordinating the `Shader` programs and `FramebufferObject`.

| Pass | Description |
|------|-------------|
| **Background** | `GL.Clear` of the window and `Framebuffer` [FModel/Views/Snooper/Snooper.cs:125-127] |
| **Skybox/Grid** | Renders environmental helpers if enabled [FModel/Views/Snooper/Renderer.cs:252-257] |
| **Models** | Main geometry pass using `_shader` (PBR) [FModel/Views/Snooper/Renderer.cs:259-268] |
| **Lighting** | Light gizmos and calculations using `_light` [FModel/Views/Snooper/Renderer.cs:270-279] |
| **Debug/Selection**| Renders `_outline`, `_bone`, or `_collision` shaders [FModel/Views/Snooper/Renderer.cs:281-294] |
| **Picking** | Renders object IDs to `PickingTexture` for selection [FModel/Views/Snooper/Renderer.cs:296-299] |
| **UI** | `SnimGui.Render()` overlays the ImGui interface [FModel/Views/Snooper/Snooper.cs:134] |

**Sources:** [FModel/Views/Snooper/Snooper.cs:119-136](), [FModel/Views/Snooper/Renderer.cs:249-301]()

---

## Update Loop

The `Renderer.Update()` method is called every frame to update animations, handle input, and process keyboard commands.

1. **Animation Tracking**: Updates the `TimeTracker` and skeletal bone matrices [FModel/Views/Snooper/Renderer.cs:307-319]().
2. **Camera Update**: Processes `CameraOp.Modify` based on keyboard state [FModel/Views/Snooper/Renderer.cs:330]().
3. **Hotkeys**:
    - `Z`: Trigger animation wait state [FModel/Views/Snooper/Renderer.cs:332-337]().
    - `Space`: Toggle playback pause [FModel/Views/Snooper/Renderer.cs:338]().
    - `Delete`: Remove selected model [FModel/Views/Snooper/Renderer.cs:339]().
    - `Escape`: Close window and clear state [FModel/Views/Snooper/Renderer.cs:342]().

**Sources:** [FModel/Views/Snooper/Renderer.cs:303-345](), [FModel/Views/Snooper/Camera.cs:103-170]()

---

## Asset Type Support

Snooper supports loading various Unreal Engine asset types through the `Renderer.Load()` method:

| UObject Type | Action |
|--------------|-----------|
| `UStaticMesh` | Loads static geometry via `LoadStaticMesh` [FModel/Views/Snooper/Renderer.cs:89]() |
| `USkeletalMesh` | Loads animated mesh via `LoadSkeletalMesh` [FModel/Views/Snooper/Renderer.cs:92]() |
| `USkeleton` | Loads bone hierarchy via `LoadSkeleton` [FModel/Views/Snooper/Renderer.cs:95]() |
| `UMaterialInstance`| Loads material preview on a cube via `LoadMaterialInstance` [FModel/Views/Snooper/Renderer.cs:98]() |
| `UWorld` | Loads level geometry via `LoadWorld` [FModel/Views/Snooper/Renderer.cs:101]() |
| `UPaperSprite` | Loads 2D sprite via `LoadPaperSprite` [FModel/Views/Snooper/Renderer.cs:108]() |

**Sources:** [FModel/Views/Snooper/Renderer.cs:82-115]()

---

## Performance Considerations

Snooper implements several performance optimizations:

1. **Off-screen rendering**: Uses `FramebufferObject` to render to texture, allowing ImGui to overlay on top without re-rendering [FModel/Views/Snooper/Snooper.cs:126-132]().
2. **Texture Caching**: The `Options.Textures` dictionary prevents redundant loading of the same asset [FModel/Views/Snooper/Options.cs:192]().
3. **Selective Updates**: Only updates skeleton vertices when the Skeleton Tree is actually open [FModel/Views/Snooper/Renderer.cs:326]().
4. **Multisampling**: Uses `GL.Enable(EnableCap.Multisample)` and `TexImage2DMultisample` for anti-aliasing [FModel/Views/Snooper/Snooper.cs:104](), [FModel/Views/Snooper/Shading/Texture.cs:63]().

**Sources:** [FModel/Views/Snooper/Snooper.cs:100-136](), [FModel/Views/Snooper/Renderer.cs:303-345](), [FModel/Views/Snooper/Options.cs:189-210]()

---

