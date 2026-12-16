<!-- source: DeepWiki mcp.deepwiki.com · repo praveen-palanisamy/macad-gym · page 9 Visualization and Rendering · fetched 2026-12-07 -->

# Visualization and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/macad_gym/carla/multi_env.py](src/macad_gym/carla/multi_env.py)
- [src/macad_gym/core/controllers/keyboard_control.py](src/macad_gym/core/controllers/keyboard_control.py)
- [src/macad_gym/core/sensors/camera_manager.py](src/macad_gym/core/sensors/camera_manager.py)
- [src/macad_gym/core/sensors/hud.py](src/macad_gym/core/sensors/hud.py)
- [src/macad_gym/envs/follow_leading_vehicle.py](src/macad_gym/envs/follow_leading_vehicle.py)
- [src/macad_gym/viz/render.py](src/macad_gym/viz/render.py)
- [tests/test_render.py](tests/test_render.py)

</details>



## Purpose and Scope

This document describes the visualization and rendering system in MACAD-Gym, which is responsible for displaying simulation output to the screen and recording images to disk. The rendering system provides multi-view display capabilities where each actor's camera feed can be shown simultaneously in a grid layout, along with optional HUD overlays showing diagnostic information.

For information about:
- Camera sensors and image capture, see [Observation System](#6)
- Camera configuration and sensor types, see [Camera Manager and Sensors](#6.2)
- Manual keyboard control integration, see [Control Modes](#7.2)

## Overview

The rendering system in MACAD-Gym consists of three primary components that work together to visualize the simulation:

1. **`Render` class** ([src/macad_gym/viz/render.py:8-156]()): Static utility class managing the pygame display window and multi-view layout
2. **`HUD` class** ([src/macad_gym/core/sensors/hud.py:15-155]()): On-screen information overlay displaying vehicle telemetry and simulation statistics
3. **`CameraManager` class** ([src/macad_gym/core/sensors/camera_manager.py:21-183]()): Handles sensor callbacks, image conversion, and pygame surface generation

The rendering system operates in two modes:
- **Standard mode**: Displays grid of actor camera views (84x84 or configured resolution)
- **Manual control mode**: Adds a large render view (800x600 or configured resolution) for the manually controlled actor

Sources: [src/macad_gym/viz/render.py:1-156](), [src/macad_gym/carla/multi_env.py:88-134](), [src/macad_gym/carla/multi_env.py:315-354]()

## Rendering Architecture

```mermaid
graph TB
    subgraph "MultiCarlaEnv Integration"
        MCE["MultiCarlaEnv<br/>_render flag<br/>_render_x_res, _render_y_res"]
        Init["__init__()<br/>Initialize rendering"]
        Step["step()<br/>Render each frame"]
    end
    
    subgraph "Render System (Static)"
        RenderClass["Render Class<br/>(Static Methods)"]
        Screen["_screen<br/>pygame.display"]
        ResizeScreen["resize_screen(resX, resY)"]
        GetScreen["get_screen()"]
        GetPoses["get_surface_poses()<br/>Calculate layout"]
        MultiView["multi_view_render()<br/>Composite views"]
        DummyEvent["dummy_event_handler()"]
    end
    
    subgraph "Surface Generation"
        CamMgr["CameraManager<br/>per actor"]
        ParseImage["_parse_image()<br/>Sensor callback"]
        Surface["_surface<br/>pygame.Surface"]
        Recording["Recording options<br/>_recording, _memory_record"]
    end
    
    subgraph "HUD Overlay"
        HUDClass["HUD Class"]
        Tick["tick(world, vehicle)"]
        InfoText["_info_text[]<br/>Telemetry data"]
        HUDRender["render(display, pose)"]
    end
    
    subgraph "PyGame Display"
        Window["PyGame Window<br/>MACAD-Gym"]
        Blits["pygame.display.blits()"]
        Flip["pygame.display.flip()"]
    end
    
    MCE --> Init
    MCE --> Step
    
    Init --> ResizeScreen
    Init --> GetPoses
    
    Step --> CamMgr
    CamMgr --> ParseImage
    ParseImage --> Surface
    ParseImage --> Recording
    
    Step --> MultiView
    MultiView --> GetScreen
    GetScreen --> Screen
    GetScreen --> Window
    
    Surface --> MultiView
    
    MultiView --> Blits
    Blits --> Flip
    Flip --> Window
    
    Step --> HUDClass
    HUDClass --> Tick
    Tick --> InfoText
    InfoText --> HUDRender
    HUDRender --> Window
    
    Step --> DummyEvent
    DummyEvent --> Window
```

**Rendering Architecture**: This diagram shows how the three main components integrate with `MultiCarlaEnv` and pygame to provide visualization. The `Render` class manages the pygame window lifecycle, `CameraManager` generates surfaces from sensor data, and `HUD` provides optional overlays.

Sources: [src/macad_gym/viz/render.py:8-156](), [src/macad_gym/carla/multi_env.py:315-354](), [src/macad_gym/core/sensors/hud.py:15-155]()

## Rendering Pipeline

The following sequence diagram illustrates the flow of rendering operations during a single environment step:

```mermaid
sequenceDiagram
    participant Env as MultiCarlaEnv
    participant World as CARLA World
    participant CamSensor as Camera Sensors
    participant CamMgr as CameraManager._parse_image
    participant Render as Render.multi_view_render
    participant PyGame as pygame.display
    
    Env->>World: world.tick()
    World->>CamSensor: Fire sensor callbacks
    CamSensor->>CamMgr: image callback
    CamMgr->>CamMgr: Convert raw_data to array
    CamMgr->>CamMgr: Create pygame.Surface
    Note over CamMgr: self._surface = pygame.surfarray.make_surface(array)
    
    alt Recording enabled
        CamMgr->>CamMgr: Save to disk (CARLA_OUT_PATH)
    end
    
    Env->>Env: Check if self._render enabled
    
    alt Render enabled
        Env->>Render: multi_view_render(images, poses)
        Render->>Render: Convert images to surfaces
        Note over Render: surface_seq = ((surf, pose), ...)
        Render->>PyGame: screen.blits(surface_seq)
        Render->>PyGame: pygame.display.flip()
        PyGame-->>Env: Display updated
        
        alt Manual control disabled
            Env->>Render: dummy_event_handler()
            Render->>PyGame: pygame.event.get()
        end
    end
```

**Rendering Pipeline Sequence**: Shows the flow from CARLA sensor callbacks through surface generation to final display. The `_parse_image` callback in `CameraManager` is triggered by `world.tick()`, creates pygame surfaces, and optionally saves to disk. The `Render.multi_view_render` method composites all actor views and updates the display.

Sources: [src/macad_gym/carla/multi_env.py:1049-1088](), [src/macad_gym/core/sensors/camera_manager.py:146-183](), [src/macad_gym/viz/render.py:109-142]()

## Key Components

### Render Class

The `Render` class ([src/macad_gym/viz/render.py:8-156]()) is implemented as a static utility class with class-level variables managing a single pygame display window:

| Attribute/Method | Purpose | Key Details |
|-----------------|---------|-------------|
| `_screen` | Pygame display surface | Singleton screen instance |
| `resX`, `resY` | Window dimensions | Updated via `resize_screen()` |
| `resize_screen(resX, resY)` | Set window size | Deferred until `get_screen()` called |
| `get_screen()` | Get/create display | Lazy initialization with size update |
| `get_surface_poses()` | Calculate layout | Returns pose dict and total dimensions |
| `multi_view_render()` | Composite display | Blits all actor surfaces to screen |
| `dummy_event_handler()` | Handle pygame events | Keeps window responsive when manual control disabled |

The static design allows all environment instances to share a single display window.

Sources: [src/macad_gym/viz/render.py:8-156]()

### HUD Class

The `HUD` class ([src/macad_gym/core/sensors/hud.py:15-155]()) provides on-screen information overlays:

```python
# Key attributes in HUD
self.dim = (width, height)           # Display dimensions
self._font_mono                       # Monospace font for text
self._info_text = []                  # List of strings/tuples to render
self._show_info = True                # Toggle display
```

The `tick()` method ([src/macad_gym/core/sensors/hud.py:41-91]()) populates `_info_text` with:
- Server/client FPS
- Vehicle name and type
- Speed, heading, location
- Throttle, steer, brake values
- Collision history visualization
- Nearby vehicle list

The `render()` method ([src/macad_gym/core/sensors/hud.py:108-154]()) draws this information as semi-transparent overlays with bars for analog values.

Sources: [src/macad_gym/core/sensors/hud.py:15-155]()

### CameraManager Integration

While detailed in [Camera Manager and Sensors](#6.2), the rendering-relevant aspects are:

- **`_parse_image` callback** ([src/macad_gym/core/sensors/camera_manager.py:146-183]()): Converts CARLA image to pygame surface
- **`_surface` attribute**: Stores the pygame surface for rendering
- **Recording options**: `_recording` saves to disk immediately, `_memory_record` saves to list

The `CameraManager` creates surfaces in the callback, which are then used by `Render.multi_view_render()`.

Sources: [src/macad_gym/core/sensors/camera_manager.py:21-183]()

## Multi-View Layout System

The layout algorithm in `Render.get_surface_poses()` ([src/macad_gym/viz/render.py:63-106]()) arranges actor views in a grid:

```mermaid
graph LR
    subgraph "Input"
        UnitDim["unit_dimension<br/>[x_res, y_res]<br/>e.g., [84, 84]"]
        ActorConfigs["actor_configs<br/>{actor_id: {render: bool}}"]
    end
    
    subgraph "Layout Algorithm"
        CountRender["Count actors<br/>with render=True"]
        CheckWidth["subwindow_num * unit_x<br/>> Render.resX?"]
        CalcRows["row_num = ceil(sqrt(N))<br/>OR row_num = 1"]
        CalcMaxDims["max_x = row_num * unit_x<br/>max_y = row_num * unit_y"]
        AssignPoses["For each actor:<br/>x = floor(i/row_num) * unit_x<br/>y = floor(i%row_num) * unit_y"]
    end
    
    subgraph "Output"
        Poses["poses dict<br/>{actor_id: [x, y]}"]
        WindowDim["window_dim<br/>[max_x, max_y]"]
    end
    
    UnitDim --> CountRender
    ActorConfigs --> CountRender
    CountRender --> CheckWidth
    CheckWidth -->|Yes, multi-row| CalcRows
    CheckWidth -->|No, single row| CalcRows
    CalcRows --> CalcMaxDims
    CalcMaxDims --> AssignPoses
    AssignPoses --> Poses
    CalcMaxDims --> WindowDim
```

**Layout Algorithm Flow**: The `get_surface_poses()` method determines grid layout based on number of actors and window constraints. If all views fit in a single row, they're arranged horizontally. Otherwise, a square-ish grid is created using `ceil(sqrt(N))` rows.

**Layout Example**:

| Scenario | Window Size | Unit Size | Actors | Layout | Result Dimensions |
|----------|-------------|-----------|--------|--------|-------------------|
| Single row fits | 640x480 | 84x84 | 4 | 1 row x 4 cols | 336x84 |
| Multi-row needed | 240x120 | 84x84 | 4 | 2 rows x 2 cols | 168x168 |
| No render actors | 640x480 | 84x84 | 0 | N/A | 0x0 |

Sources: [src/macad_gym/viz/render.py:63-106](), [tests/test_render.py:20-81]()

## Pygame Integration

### Initialization

The pygame subsystem is initialized in multiple places:

1. **Module-level init** ([src/macad_gym/viz/render.py:4-5]()): `pygame.init()` and window caption set
2. **Font init for HUD** ([src/macad_gym/carla/multi_env.py:332]()): `pygame.font.init()` called in `MultiCarlaEnv.__init__()`
3. **Screen creation** ([src/macad_gym/viz/render.py:33-39]()): Lazy initialization in `get_screen()`

```python
# Screen creation with hardware acceleration
Render._screen = pygame.display.set_mode(
    (Render.resX, Render.resY), 
    pygame.HWSURFACE | pygame.DOUBLEBUF
)
```

Sources: [src/macad_gym/viz/render.py:4-39](), [src/macad_gym/carla/multi_env.py:332]()

### Display Update Methods

The system uses pygame's efficient batch blitting:

**`multi_view_render()` implementation** ([src/macad_gym/viz/render.py:109-142]()):

```python
def multi_view_render(images, poses, enable_save=False):
    surface_seq = ()
    
    # Convert images to surfaces with positions
    for actor_id, im in images.items():
        if isinstance(im, pygame.Surface):
            surface = im
        else:
            surface = pygame.surfarray.make_surface(im)
        
        surface_seq += ((surface, (poses[actor_id][0], poses[actor_id][1])),)
    
    # Batch blit for efficiency
    Render.get_screen().blits(blit_sequence=surface_seq, doreturn=1)
    pygame.display.flip()
```

The `blits()` method is more efficient than multiple `blit()` calls for multi-view scenarios.

Sources: [src/macad_gym/viz/render.py:109-142]()

### Event Handling

Two event handling paths exist:

1. **Manual control mode** ([src/macad_gym/core/controllers/keyboard_control.py:48-94]()): `KeyboardControl.parse_events()` processes input
2. **Autonomous mode** ([src/macad_gym/viz/render.py:144-156]()): `dummy_event_handler()` clears event queue to keep window responsive

```python
@staticmethod
def dummy_event_handler():
    """Keeps pygame window responsive without processing events"""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()
```

Sources: [src/macad_gym/viz/render.py:144-156](), [src/macad_gym/core/controllers/keyboard_control.py:48-94]()

## Manual Control Rendering

When an actor has `manual_control=True` in its configuration, special rendering logic applies:

### Layout Adjustment

```mermaid
graph TB
    CountManual["Count manual_control actors<br/>(max 1 allowed)"]
    GetPoses["Render.get_surface_poses()<br/>for non-manual actors"]
    CheckManual{"manual_control_count > 0?"}
    
    CountManual --> CheckManual
    GetPoses --> CheckManual
    
    CheckManual -->|No| StandardResize["Resize to window_dim<br/>from get_surface_poses()"]
    CheckManual -->|Yes| ManualLayout["Set manual_control_render_pose<br/>= (0, window_dim[1])"]
    
    ManualLayout --> ManualResize["Resize to:<br/>width = max(render_x_res, window_dim[0])<br/>height = render_y_res + window_dim[1]"]
    
    StandardResize --> FinalWindow["Final pygame window"]
    ManualResize --> FinalWindow
```

**Manual Control Layout Logic**: When manual control is enabled, the window is enlarged to accommodate both the large manual control view (top) and the grid of agent views (bottom). The manual control view uses `render_x_res x render_y_res` (typically 800x600).

Sources: [src/macad_gym/carla/multi_env.py:343-354]()

### Rendering Flow

The manual control actor has special rendering in the `step()` method ([src/macad_gym/carla/multi_env.py:1049-1088]()):

1. **Agent views**: Rendered via `multi_view_render()` with calculated poses
2. **Manual control view**: Rendered separately using `camera_manager.render()` at `manual_control_render_pose`
3. **HUD overlay**: Added on top of manual control view

```python
# Manual control rendering snippet
if self._manual_controller is not None:
    # Render manual control camera at top
    self._manual_control_camera_manager.render(
        Render.get_screen(), 
        render_pose=self._manual_control_render_pose
    )
    # Update HUD
    self._hud.tick(
        self, 
        self._actors[self._manual_controller.actor_id],
        self._collisions[self._manual_controller.actor_id],
        self._control_clock
    )
    self._hud.render(
        Render.get_screen(), 
        render_pose=self._manual_control_render_pose
    )
```

Sources: [src/macad_gym/carla/multi_env.py:1049-1088]()

## Recording and Saving

The system supports two recording modes configured via `CameraManager.set_recording_option()` ([src/macad_gym/core/sensors/camera_manager.py:86-103]()):

### Recording Modes

| Option | Mode | Behavior | Use Case |
|--------|------|----------|----------|
| 1 | Immediate disk write | Saves each frame to disk in `_parse_image` callback | Real-time recording, limited episodes |
| 2 | Memory buffer | Appends to `image_list`, saves on exit | Post-processing, many episodes |
| None | No recording | Images not saved | Training without recording overhead |

### Save Paths

Images are saved to `CARLA_OUT_PATH` ([src/macad_gym/core/sensors/camera_manager.py:10-12]()):

```python
CARLA_OUT_PATH = os.environ.get("CARLA_OUT", os.path.expanduser("~/carla_out"))
```

The directory structure is: `{CARLA_OUT_PATH}/images/{actor_id}/{frame_number:04d}.png`

Sources: [src/macad_gym/core/sensors/camera_manager.py:10-12](), [src/macad_gym/core/sensors/camera_manager.py:173-180]()

### Recording Configuration

Recording is enabled per-actor in configuration:

```python
"actors": {
    "vehicle1": {
        "log_images": False,              # Enable/disable recording
        "convert_images_to_video": False, # Video conversion flag
        # ... other config
    }
}
```

The `log_images` flag is checked during `CameraManager` setup in `_reset()` ([src/macad_gym/carla/multi_env.py:946-950]()):

```python
if actor_config["log_images"]:
    camera_manager.set_recording_option(1)
```

Sources: [src/macad_gym/carla/multi_env.py:946-950](), [src/macad_gym/carla/multi_env.py:88-134]()

## Integration with MultiCarlaEnv

The rendering system integrates with `MultiCarlaEnv` through these key touchpoints:

### Initialization Phase

```mermaid
graph TD
    Init["MultiCarlaEnv.__init__()"]
    PygameFont["pygame.font.init()"]
    CreateHUD["self._hud = HUD(render_x_res, render_y_res)"]
    ResizeScreen["Render.resize_screen(render_x_res, render_y_res)"]
    GetPoses["Render.get_surface_poses(unit_dim, actor_configs)"]
    StorePoses["self._camera_poses = poses"]
    AdjustManual["Adjust window size<br/>for manual control"]
    
    Init --> PygameFont
    PygameFont --> CreateHUD
    CreateHUD --> ResizeScreen
    ResizeScreen --> GetPoses
    GetPoses --> StorePoses
    StorePoses --> AdjustManual
```

**Initialization Integration**: During environment initialization, pygame and rendering components are set up before any actors are spawned. The layout is pre-calculated based on configuration.

Sources: [src/macad_gym/carla/multi_env.py:332-354]()

### Step Phase Rendering

In each `step()` call ([src/macad_gym/carla/multi_env.py:1049-1088]()):

1. **Check render flag**: `if self._env_config["render"]:`
2. **Collect surfaces**: Gather `camera._surface` from each actor's `CameraManager`
3. **Render grid**: Call `Render.multi_view_render(surfaces, self._camera_poses)`
4. **Manual control**: If enabled, render large view and HUD overlay
5. **Event handling**: Call `dummy_event_handler()` if no manual control

### Render Configuration

Key configuration parameters affecting rendering:

```python
"env": {
    "render": True,              # Enable/disable rendering
    "render_x_res": 800,         # Manual control view width
    "render_y_res": 600,         # Manual control view height
    "x_res": 84,                 # Agent camera width
    "y_res": 84,                 # Agent camera height
}

"actors": {
    "vehicle1": {
        "render": True,          # Include this actor in grid
        "manual_control": False, # Enable manual control mode
        "log_images": False,     # Record to disk
    }
}
```

Sources: [src/macad_gym/carla/multi_env.py:88-134](), [src/macad_gym/carla/multi_env.py:1049-1088]()

## Performance Considerations

### Rendering Overhead

- **Synchronous mode**: Rendering blocks the step loop until display updates complete
- **Headless mode**: When `render=False`, no pygame windows are created, saving CPU cycles
- **Batch blitting**: Using `blits()` instead of multiple `blit()` calls improves multi-view performance

### Frame Rate Limiting

The CARLA server runs at fixed FPS ([src/macad_gym/carla/multi_env.py:543-555]()):

```python
"-benchmark",
"-fps=20",  # Fixed 20 FPS
```

Combined with `fixed_delta_seconds=0.05` in synchronous mode, this provides deterministic simulation regardless of rendering speed.

Sources: [src/macad_gym/carla/multi_env.py:543-555](), [src/macad_gym/carla/multi_env.py:598-604]()

### Memory Management

- **Immediate recording** (option 1): Constant memory, but I/O overhead
- **Memory recording** (option 2): Growing memory usage, batch I/O
- **No recording**: Minimal memory footprint, only current frame surfaces

For long training runs, `render=False` and `log_images=False` are recommended for optimal performance.

Sources: [src/macad_gym/core/sensors/camera_manager.py:86-103](), [src/macad_gym/core/sensors/camera_manager.py:173-180]()

---

