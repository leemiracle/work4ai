<!-- source: DeepWiki mcp.deepwiki.com · repo metadriverse/metadrive · page 11 Rendering and Asset System · fetched 2026-11-13 -->

# Rendering and Asset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [metadrive/component/block/base_block.py](metadrive/component/block/base_block.py)
- [metadrive/component/sensors/rgb_camera.py](metadrive/component/sensors/rgb_camera.py)
- [metadrive/component/sensors/semantic_camera.py](metadrive/component/sensors/semantic_camera.py)
- [metadrive/engine/asset_loader.py](metadrive/engine/asset_loader.py)
- [metadrive/engine/core/sky_box.py](metadrive/engine/core/sky_box.py)
- [metadrive/examples/Basic_MetaDrive_Usages.ipynb](metadrive/examples/Basic_MetaDrive_Usages.ipynb)
- [metadrive/pull_asset.py](metadrive/pull_asset.py)
- [metadrive/tests/vis_functionality/vis_rgb_cam.py](metadrive/tests/vis_functionality/vis_rgb_cam.py)
- [metadrive/third_party/simplepbr/__init__.py](metadrive/third_party/simplepbr/__init__.py)
- [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl](metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl)
- [metadrive/third_party/simplepbr/shaders/tonemap.frag.glsl](metadrive/third_party/simplepbr/shaders/tonemap.frag.glsl)
- [metadrive/version.py](metadrive/version.py)
- [setup.py](setup.py)

</details>



This document covers MetaDrive's graphics pipeline and asset management infrastructure. It explains how 3D models, textures, and shaders are downloaded, loaded, and used during rendering. For details on specific camera implementations and CUDA acceleration, see [Sensors and Observations](#6). For terrain-specific rendering, see [Terrain System](#7.3) and [Terrain Shaders](#7.4).

## Overview and Architecture

MetaDrive separates rendering assets from code to enable efficient distribution and versioning. Assets (3D models, textures, shaders) are stored in GitHub releases and downloaded on-demand. The rendering system supports multiple backends: Panda3D with SimplePBR for realistic 3D graphics, and Pygame for efficient 2D top-down views. Semantic rendering enables pixel-perfect segmentation for perception research.

```mermaid
graph TB
    subgraph "Asset Distribution"
        GithubRelease["GitHub Release<br/>MetaDrive-{VERSION}"]
        AssetsZip["assets.zip"]
    end
    
    subgraph "Asset Management"
        PullAsset["pull_asset.py<br/>download_script"]
        FileLock["FileLock<br/>assets.lock"]
        AssetLoader["AssetLoader<br/>runtime_access"]
        VersionTxt["assets/version.txt"]
    end
    
    subgraph "Runtime Loading"
        Panda3DLoader["Panda3D Loader<br/>AssetLoader.loader"]
        ModelFiles["3D Models<br/>.gltf/.bam"]
        TextureFiles["Textures<br/>.jpg/.png"]
        ShaderFiles["Shaders<br/>.glsl"]
    end
    
    subgraph "Rendering Pipeline"
        SimplePBR["SimplePBR Pipeline<br/>PBR shader"]
        SkyBox["SkyBox<br/>skybox shader"]
        Terrain["Terrain<br/>terrain shader"]
        SemanticCam["SemanticCamera<br/>tag state system"]
    end
    
    GithubRelease --> AssetsZip
    AssetsZip --> PullAsset
    PullAsset --> FileLock
    PullAsset --> VersionTxt
    
    VersionTxt --> AssetLoader
    AssetLoader --> Panda3DLoader
    
    Panda3DLoader --> ModelFiles
    Panda3DLoader --> TextureFiles
    Panda3DLoader --> ShaderFiles
    
    ShaderFiles --> SimplePBR
    ShaderFiles --> SkyBox
    ShaderFiles --> Terrain
    ShaderFiles --> SemanticCam
    
    ModelFiles --> SimplePBR
    TextureFiles --> SimplePBR
```

**Sources:** [metadrive/engine/asset_loader.py:1-151](), [metadrive/pull_asset.py:1-126](), [metadrive/version.py:1-19]()

## Asset Management

### Version Synchronization

MetaDrive enforces strict version matching between code and assets. The `VERSION` constant in [metadrive/version.py:3]() must match the version string in `assets/version.txt`. On first import, MetaDrive checks asset availability using `AssetLoader.should_update_asset()` [metadrive/engine/asset_loader.py:93-103](). If assets are missing or outdated, users must run `python -m metadrive.pull_asset`.

| Component | Location | Purpose |
|-----------|----------|---------|
| `VERSION` | [metadrive/version.py:3]() | Code version string |
| `asset_version()` | [metadrive/version.py:6-18]() | Reads assets/version.txt |
| `should_update_asset()` | [metadrive/engine/asset_loader.py:93-103]() | Checks version match + critical files |

**Sources:** [metadrive/version.py:1-19](), [metadrive/engine/asset_loader.py:93-103]()

### Download and Locking Mechanism

The `pull_asset.py` script [metadrive/pull_asset.py:1-126]() downloads assets from GitHub releases using the URL pattern:
```
https://github.com/metadriverse/metadrive/releases/download/MetaDrive-{VERSION}/assets.zip
```

**Locking Protocol:**
```mermaid
sequenceDiagram
    participant P1 as "Process 1"
    participant Lock as "assets.lock"
    participant P2 as "Process 2"
    participant GH as "GitHub Release"
    participant FS as "File System"
    
    P1->>Lock: acquire(timeout=1s)
    Lock-->>P1: acquired
    P2->>Lock: acquire(timeout=1s)
    Lock-->>P2: Timeout exception
    
    P1->>GH: download assets.zip
    GH-->>P1: assets.zip
    P1->>FS: extract to temp_assets/
    P1->>FS: move to assets/
    P1->>Lock: release
    
    P2->>P2: wait_asset_lock()
    loop "Every 10s"
        P2->>FS: check assets/version.txt exists?
        FS-->>P2: not yet...
    end
    
    FS-->>P2: version.txt exists
    P2->>P2: continue
```

The script uses `filelock.FileLock` [metadrive/pull_asset.py:73]() with a 1-second timeout. If the lock is held, other processes wait by polling for `assets/version.txt` existence [metadrive/pull_asset.py:42-53](). This prevents race conditions during parallel installations.

**Sources:** [metadrive/pull_asset.py:1-126](), [metadrive/pull_asset.py:42-53](), [metadrive/pull_asset.py:73-101]()

### AssetLoader Class

`AssetLoader` [metadrive/engine/asset_loader.py:11-151]() provides static methods for runtime asset access:

```mermaid
classDiagram
    class AssetLoader {
        +loader: Loader$ [static]
        +asset_path: Path$ [static]
        +init_loader(engine)$ 
        +get_loader()$ Loader
        +file_path(*path_string, unix_style=True)$ str
        +load_model(file_path)$ NodePath
        +should_update_asset()$ bool
        +windows_style2unix_style(win_path)$ str
    }
    
    class BaseEngine {
        +loader: Loader
        +win: GraphicsWindow
    }
    
    class PandaLoader {
        +loadModel(path) NodePath
        +loadTexture(path) Texture
    }
    
    AssetLoader --> BaseEngine: "initialized_from"
    AssetLoader --> PandaLoader: "wraps"
    
    note for AssetLoader "Static singleton pattern\nInitialized once per process"
```

**Key Methods:**

| Method | Signature | Purpose |
|--------|-----------|---------|
| `init_loader()` | [metadrive/engine/asset_loader.py:21-30]() | Stores reference to engine.loader |
| `file_path()` | [metadrive/engine/asset_loader.py:66-76]() | Resolves paths relative to assets/ |
| `load_model()` | [metadrive/engine/asset_loader.py:79-86]() | Loads .gltf/.bam models |
| `should_update_asset()` | [metadrive/engine/asset_loader.py:93-103]() | Checks version + critical files |

**Path Resolution:** On Windows, Panda3D requires Unix-style paths. `file_path()` automatically converts `C:\path\to\file` to `/c/path/to/file` [metadrive/engine/asset_loader.py:52-76]().

**Sources:** [metadrive/engine/asset_loader.py:11-151](), [metadrive/engine/asset_loader.py:21-30](), [metadrive/engine/asset_loader.py:66-76]()

## Rendering Backends

### SimplePBR Pipeline

MetaDrive uses a physically-based rendering (PBR) pipeline implemented in [metadrive/third_party/simplepbr/]() for realistic material appearance. The pipeline supports:

- **PBR Materials:** Base color, metallic, roughness, normal maps [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:22-27]()
- **Lighting:** Up to 8 dynamic lights with attenuation [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:29-36]()
- **Shadows:** Parallel-Split Shadow Maps (PSSM) [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:14-20]()
- **Tonemapping:** HDR to LDR conversion [metadrive/third_party/simplepbr/shaders/tonemap.frag.glsl:1-18]()

```mermaid
graph LR
    subgraph "Shader Compilation"
        ShaderStr["_load_shader_str()<br/>load .glsl files"]
        Defines["Add Defines<br/>MAX_LIGHTS, USE_NORMAL_MAP"]
        Compile["Shader.make()<br/>compile GLSL"]
    end
    
    subgraph "Pipeline Stages"
        Scene["Scene Geometry<br/>+ Materials"]
        PBRShader["simplepbr.frag.glsl<br/>lighting + shadows"]
        HDRBuffer["HDR Render Target<br/>F_rgba16 float"]
        TonemapShader["tonemap.frag.glsl<br/>exposure correction"]
        LDROutput["Final Display<br/>8-bit RGBA"]
    end
    
    ShaderStr --> Defines
    Defines --> Compile
    Compile --> PBRShader
    Compile --> TonemapShader
    
    Scene --> PBRShader
    PBRShader --> HDRBuffer
    HDRBuffer --> TonemapShader
    TonemapShader --> LDROutput
```

**Pipeline Initialization:** [metadrive/third_party/simplepbr/__init__.py:81-145]()

The `Pipeline` class manages shader compilation and render target creation. Configuration options:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `max_lights` | int | Maximum simultaneous lights | 8 |
| `use_normal_maps` | bool | Enable normal mapping | False |
| `use_emission_maps` | bool | Enable emissive materials | True |
| `msaa_samples` | int | Anti-aliasing samples | 4 |
| `exposure` | float | Tonemapping exposure | 1.0 |
| `enable_fog` | bool | Exponential distance fog | False |

**Sources:** [metadrive/third_party/simplepbr/__init__.py:81-318](), [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:1-270]()

### PBR Shader Details

The fragment shader [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl]() implements Cook-Torrance BRDF:

**BRDF Components:**
```
f(l, v) = diffuse + specular
diffuse = albedo / π
specular = (D * F * G) / (4 * n·l * n·v)

where:
  D = GGX microfacet distribution
  F = Schlick's Fresnel approximation  
  G = Smith GGX visibility term
```

**Shadow Mapping:** PSSM splits the view frustum into cascades [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:176-220]():

1. Determine which split contains the current pixel [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:182-190]()
2. Project pixel to light's view [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:199]()
3. Apply fixed bias to reduce acne [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:202]()
4. PCF sampling with 3x3 kernel [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:206-214]()

**Sources:** [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:1-270](), [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:92-125]()

### Tonemapping

HDR to LDR conversion [metadrive/third_party/simplepbr/shaders/tonemap.frag.glsl:10-17]() uses a modified Reinhard operator:

```glsl
color *= exposure;
color = max(vec3(0.0), color - vec3(0.004));  // Black level
color = (color * (6.2 * color + 0.5)) / 
        (color * (6.2 * color + 1.7) + 0.06);  // Filmic curve
```

This provides smooth highlights and prevents oversaturation. The `exposure` parameter [metadrive/third_party/simplepbr/__init__.py:122]() controls overall brightness.

**Sources:** [metadrive/third_party/simplepbr/shaders/tonemap.frag.glsl:1-18](), [metadrive/third_party/simplepbr/__init__.py:250-289]()

### Render Modes

MetaDrive supports three rendering modes controlled by `use_render` and `image_observation` config:

| Mode | Config | Window | Use Case |
|------|--------|--------|----------|
| **Onscreen** | `use_render=True` | Yes | Human visualization, manual control |
| **Offscreen** | `use_render=False`<br/>`image_observation=True` | No | Headless training with image observations |
| **None** | `use_render=False`<br/>`image_observation=False` | No | Physics-only simulation |

**Onscreen Rendering:** Creates a visible window with interactive camera control. Used by examples like [metadrive/examples/Basic_MetaDrive_Usages.ipynb:473-489]().

**Offscreen Rendering:** Creates invisible render targets (`GraphicsBuffer`) for each camera. Images are captured without displaying a window, enabling deployment on headless servers [.github/workflows/main.yml:207-210]() using `xvfb`.

**Sources:** [metadrive/examples/Basic_MetaDrive_Usages.ipynb:462-500](), [.github/workflows/main.yml:207-221]()

### SkyBox Rendering

The `SkyBox` class [metadrive/engine/core/sky_box.py:9-63]() renders a distant environment sphere:

```mermaid
graph TB
    SkyBoxModel["skybox.bam<br/>sphere model"]
    SkyBoxTex["skybox.jpg<br/>equirectangular"]
    SkyBoxShader["skybox.frag.glsl<br/>custom shader"]
    
    SkyBoxModel --> Origin["origin NodePath<br/>scale=20000"]
    SkyBoxTex --> Origin
    SkyBoxShader --> Origin
    
    Origin --> Render["render graph<br/>Z=-4400"]
    
    note["Animated rotation<br/>0.0035 degrees/frame"]
```

The skybox uses a custom shader [metadrive/engine/core/sky_box.py:43-48]() instead of SimplePBR to avoid lighting calculations. It's positioned at Z=-4400 and scaled to 20000 units [metadrive/engine/core/sky_box.py:25-52](), ensuring it appears infinitely distant. The `step()` method [metadrive/engine/core/sky_box.py:54-62]() slowly rotates it for dynamic atmosphere.

**Sources:** [metadrive/engine/core/sky_box.py:1-63](), [metadrive/engine/core/sky_box.py:16-52]()

## Semantic Rendering

### Tag State System

`SemanticCamera` [metadrive/component/sensors/semantic_camera.py:8-69]() generates pixel-perfect segmentation by assigning colors to object classes. Panda3D's tag state system applies per-material overrides:

```mermaid
graph TB
    subgraph "Object Creation"
        BaseObject["BaseObject.origin"]
        Tag["setTag('Semantic', label)"]
    end
    
    subgraph "Camera Setup"
        SemanticCam["SemanticCamera"]
        TagKey["setTagStateKey('Semantic')"]
        States["setTagState(label, RenderState)"]
    end
    
    subgraph "Per-Label States"
        Vehicle["'VEHICLE'<br/>ColorAttrib(red)"]
        Pedestrian["'PEDESTRIAN'<br/>ColorAttrib(blue)"]
        Road["'LANE'<br/>ColorAttrib(gray)"]
        Terrain["'TERRAIN'<br/>custom shader"]
    end
    
    BaseObject --> Tag
    Tag --> SemanticCam
    
    SemanticCam --> TagKey
    TagKey --> States
    
    States --> Vehicle
    States --> Pedestrian
    States --> Road
    States --> Terrain
    
    Render["Final Render<br/>each object colored by tag"]
    Vehicle --> Render
    Pedestrian --> Render
    Road --> Render
    Terrain --> Render
```

**Implementation:** [metadrive/component/sensors/semantic_camera.py:23-68]()

1. Camera registers tag key: `cam.setTagStateKey("Semantic")` [metadrive/component/sensors/semantic_camera.py:31]()
2. For each semantic class, create a `RenderState` with flat color [metadrive/component/sensors/semantic_camera.py:62-68]()
3. Register state: `cam.setTagState(label, state)` [metadrive/component/sensors/semantic_camera.py:62]()
4. Objects tag themselves during creation

**Sources:** [metadrive/component/sensors/semantic_camera.py:8-69](), [metadrive/component/sensors/semantic_camera.py:23-68]()

### Semantics Enum

The `Semantics` class defines color mappings [metadrive/constants.py](). Each class has a label string and RGB color:

| Class | Label | RGB Color | Usage |
|-------|-------|-----------|-------|
| `TERRAIN` | `"TERRAIN"` | Custom shader | Procedural ground rendering |
| `VEHICLE` | `"VEHICLE"` | (128, 64, 128) | All vehicle types |
| `PEDESTRIAN` | `"PEDESTRIAN"` | (220, 20, 60) | Pedestrians, cyclists |
| `SIDEWALK` | `"SIDEWALK"` | (244, 35, 232) | Raised curbs |
| `LANE` | `"LANE"` | (128, 128, 128) | Drivable surface |
| `LINE` | `"LINE"` | (255, 255, 255) | Lane markings |
| `CROSSWALK` | `"CROSSWALK"` | (140, 140, 200) | Pedestrian crossings |

**Special Case - Terrain:** Unlike other classes which use flat colors, terrain uses `Terrain.make_render_state()` to apply a custom fragment shader `terrain_semantics.frag.glsl` [metadrive/component/sensors/semantic_camera.py:36-38](). This enables procedural semantic mapping based on heightmap features.

**Special Case - Pedestrians:** For high-fidelity pedestrian models (Synbody dataset), the shader preserves clothing/accessories by using `MaterialAttrib` instead of pure `ColorAttrib` [metadrive/component/sensors/semantic_camera.py:41-59]().

**Sources:** [metadrive/component/sensors/semantic_camera.py:32-68](), [metadrive/constants.py]()

### SemanticCamera Configuration

```mermaid
graph LR
    Config["Config<br/>sensors={<br/>'semantic_camera': (SemanticCamera, w, h)<br/>}"]
    
    Engine["BaseEngine<br/>create sensors"]
    
    Buffer["FrameBufferProperties<br/>8-bit RGBA<br/>no multisampling"]
    
    TagSetup["Tag State Setup<br/>for each Semantics class"]
    
    CamMask["CamMask.SemanticCam<br/>only sees tagged objects"]
    
    Config --> Engine
    Engine --> Buffer
    Buffer --> TagSetup
    TagSetup --> CamMask
```

**Buffer Properties:** [metadrive/component/sensors/semantic_camera.py:11-21]()
- RGBA: 8 bits per channel (no HDR needed)
- Depth: 8 bits
- Multisampling: disabled (0 samples) - preserves sharp edges
- sRGB: disabled - linear color space for exact RGB matching

Unlike `RGBCamera` which enables multisampling [metadrive/component/sensors/rgb_camera.py:46-48](), `SemanticCamera` must preserve exact pixel values for downstream processing.

**Sources:** [metadrive/component/sensors/semantic_camera.py:8-69](), [metadrive/component/sensors/semantic_camera.py:11-21]()

## Shader Loading Infrastructure

### Shader File Organization

MetaDrive includes shaders from multiple sources packaged via [MANIFEST.in:1-15]():

```
metadrive/shaders/               # Core shaders
  ├── skybox.vert.glsl
  ├── skybox.frag.glsl
  ├── terrain.vert.glsl
  ├── terrain.frag.glsl
  └── terrain_semantics.frag.glsl

metadrive/third_party/simplepbr/shaders/  # PBR pipeline
  ├── simplepbr.vert.glsl
  ├── simplepbr.frag.glsl
  ├── post.vert.glsl
  └── tonemap.frag.glsl
```

**Include Pattern:** The `MANIFEST.in` [MANIFEST.in:1-15]() uses platform-specific paths:
- Unix: `recursive-include metadrive/shaders/ *`
- Windows: `recursive-include metadrive\\shaders\\ *`
- Alternative: `recursive-include metadrive\shaders\ *`

This ensures shaders are included in wheel distributions for all platforms.

**Sources:** [MANIFEST.in:1-15](), [setup.py:94]()

### Dynamic Shader Compilation

The `_load_shader_str()` function [metadrive/third_party/simplepbr/__init__.py:42-78]() loads and preprocesses GLSL:

```mermaid
sequenceDiagram
    participant Code as "Python Code"
    participant Loader as "_load_shader_str()"
    participant FS as "File System"
    participant Preprocessor as "Define Injection"
    participant Panda as "Shader.make()"
    
    Code->>Loader: shaderpath='simplepbr.frag'<br/>defines={'MAX_LIGHTS': 8}
    Loader->>FS: read simplepbr.frag.glsl
    FS-->>Loader: shader string
    
    Loader->>Preprocessor: extract #version line
    Preprocessor->>Preprocessor: insert #define MAX_LIGHTS 8
    Preprocessor-->>Loader: modified string
    
    Loader->>Panda: Shader.make(SL_GLSL, ...)
    Panda-->>Code: compiled shader
```

**Define Processing:** [metadrive/third_party/simplepbr/__init__.py:17-39]()
1. Extract `#version` directive
2. Generate `#define` lines from dict
3. Reconstruct: `[version] + [defines] + [#line 1] + [shader code]`

This enables runtime feature toggling (normal maps, emission, fog) without maintaining multiple shader files.

**Version Adaptation:** For OpenGL 3.3+, the function automatically converts GLSL 120 to 330 syntax [metadrive/third_party/simplepbr/__init__.py:70-76]():
- `varying` → `out` (vertex) or `in` (fragment)
- `attribute` → `in`

**Sources:** [metadrive/third_party/simplepbr/__init__.py:42-78](), [metadrive/third_party/simplepbr/__init__.py:17-39]()

### Material and Texture Loading

Objects load textures during block construction [metadrive/component/block/base_block.py:75-87]():

```python
# Sidewalk texture loading
self.side_texture = self.loader.loadTexture(
    AssetLoader.file_path("textures", "sidewalk", "color.png")
)
self.side_texture.setWrapU(Texture.WM_repeat)
self.side_texture.setWrapV(Texture.WM_repeat)
self.side_texture.setMinfilter(SamplerState.FT_linear_mipmap_linear)
```

**Texture Configuration:**
- **Wrap mode:** `WM_repeat` for seamless tiling [metadrive/component/block/base_block.py:79-80]()
- **Filtering:** `FT_linear_mipmap_linear` for smooth minification [metadrive/component/block/base_block.py:81]()
- **Anisotropic:** 1x (disabled) for performance [metadrive/component/block/base_block.py:82]()

**Normal Maps:** Applied via `TextureStage` [metadrive/component/block/base_block.py:239-241]():
```python
ts = TextureStage("normal")
ts.setMode(TextureStage.MNormal)
self.sidewalk_node_path.setTexture(ts, self.side_normal)
```

**Sources:** [metadrive/component/block/base_block.py:75-87](), [metadrive/component/block/base_block.py:236-243]()

## Integration with Engine

### Initialization Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Env as "BaseEnv"
    participant Engine as "BaseEngine"
    participant AssetLoader as "AssetLoader"
    participant Version as "version.py"
    participant SimplePBR as "SimplePBR"
    
    User->>Env: __init__(config)
    Env->>Engine: __init__()
    
    Engine->>AssetLoader: init_loader(self)
    AssetLoader->>Version: asset_version()
    Version-->>AssetLoader: version string
    AssetLoader->>AssetLoader: check should_update_asset()
    
    alt Assets missing/outdated
        AssetLoader-->>Engine: Warning logged
        note right of Engine: User must run<br/>python -m metadrive.pull_asset
    end
    
    AssetLoader->>AssetLoader: loader = engine.loader
    
    Engine->>SimplePBR: Pipeline(render_node, window)
    SimplePBR->>SimplePBR: _recompile_pbr()
    SimplePBR->>SimplePBR: _setup_tonemapping()
    SimplePBR-->>Engine: pipeline ready
    
    Engine-->>User: environment ready
```

**Key Steps:**
1. **Asset version check:** [metadrive/engine/asset_loader.py:93-103]() verifies version match
2. **Loader initialization:** [metadrive/engine/asset_loader.py:21-30]() stores Panda3D loader reference
3. **Pipeline setup:** SimplePBR compiles shaders with current settings [metadrive/third_party/simplepbr/__init__.py:138-144]()

**Sources:** [metadrive/engine/asset_loader.py:106-124](), [metadrive/third_party/simplepbr/__init__.py:85-144]()

### Camera Registration

Cameras register during vehicle creation:

```mermaid
graph TB
    VehicleConfig["vehicle_config<br/>sensors={'rgb_camera': (RGBCamera, w, h)}"]
    
    BaseVehicle["BaseVehicle.__init__()"]
    
    CreateSensors["create_sensors()"]
    
    RGBCam["RGBCamera(w, h, engine, cuda=False)"]
    
    Buffer["_create_buffer()<br/>makeTextureBuffer()"]
    
    SetupEffect["_setup_effect()<br/>SimplePBR + tonemapping"]
    
    Register["engine.sensors[name] = camera"]
    
    VehicleConfig --> BaseVehicle
    BaseVehicle --> CreateSensors
    CreateSensors --> RGBCam
    RGBCam --> Buffer
    Buffer --> SetupEffect
    SetupEffect --> Register
```

Each camera creates its own render target and shader configuration. Multiple cameras can coexist with different settings (e.g., RGB + semantic).

**Sources:** [metadrive/component/sensors/rgb_camera.py:12-86](), [metadrive/component/sensors/semantic_camera.py:8-69]()

## Performance Considerations

### Asset Caching

Once loaded, models and textures remain in GPU memory for the simulation lifetime. Panda3D's `ModelPool` and `TexturePool` automatically deduplicate repeated loads of the same file.

### Shader Compilation

Shaders compile once during engine initialization [metadrive/third_party/simplepbr/__init__.py:138-144](). Dynamic recompilation occurs only when pipeline settings change (e.g., enabling normal maps) [metadrive/third_party/simplepbr/__init__.py:200-214]().

### Render Target Memory

Each camera allocates:
- **Color buffer:** width × height × 4 bytes (RGBA8) or 8 bytes (RGBA16F for HDR)
- **Depth buffer:** width × height × 3 bytes (24-bit depth)
- **MSAA:** Multiplies memory by sample count (typically 4x or 16x)

For offscreen training with many parallel environments, consider reducing resolution or disabling MSAA.

**Sources:** [metadrive/component/sensors/rgb_camera.py:69-85](), [metadrive/third_party/simplepbr/__init__.py:266-274]()

## Testing and CI

GitHub Actions [.github/workflows/main.yml:196-221]() tests rendering on headless Ubuntu runners using `xvfb`:

```bash
sudo apt-get -y install xvfb
sudo /usr/bin/Xvfb :0 -screen 0 1280x1024x24 &
```

This creates a virtual framebuffer, enabling OpenGL rendering without a physical display. Tests verify:
- Asset downloading [.github/workflows/main.yml:96]()
- Sensor pipeline functionality [.github/workflows/main.yml:221]()
- Example notebooks with rendering [.github/workflows/main.yml:250]()

**Sources:** [.github/workflows/main.yml:196-221](), [.github/workflows/main.yml:207-221]()

---

