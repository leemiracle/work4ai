<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/TRELLIS.2 · page 7 Assets · fetched 2026-11-19 -->

# Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The `assets/` directory contains static resources used throughout TRELLIS.2 for rendering, UI display, and demonstration. This includes HDRI environment maps for PBR lighting, UI icons for mode selection, and example images for testing.

**Related Documentation:**
- [HDRI Environments](#7.1) - Detailed catalog of environment maps
- [UI Assets](#7.2) - Mode selector icons
- [Example Images](#7.3) - Demo input images
- [Rendering System](#5) - How assets are used in rendering
- [PBR Rendering Pipeline](#5.1) - Environment map integration
- [Interactive Preview System](#5.3) - UI icon integration
</thinking>

**Sources:** [README.md:1-224](), [app.py:1-645]()

## Directory Structure

The `assets/` directory contains three subdirectories, each serving a distinct purpose in the application workflow.

**Directory Structure and Contents:**

```mermaid
graph TD
    Root["assets/"]
    
    AppDir["app/"]
    HDRIDir["hdri/"]
    ExampleDir["example_image/"]
    
    subgraph "UI_Icons" ["UI Mode Selector Icons"]
        BaseColor["basecolor.png"]
        Clay["clay.png"]
        Normal["normal.png"]
    end
    
    subgraph "HDRI_Files" ["HDRI Environment Maps"]
        Forest["forest.exr"]
        Sunset["sunset.exr"]
        Courtyard["courtyard.exr"]
        City["city.exr"]
        Interior["interior.exr"]
        Night["night.exr"]
        Studio["studio.exr"]
        Sunrise["sunrise.exr"]
    end
    
    subgraph "Examples" ["Example Input Images"]
        ExampleFiles["*.webp files"]
    end
    
    Root --> AppDir
    Root --> HDRIDir
    Root --> ExampleDir
    
    AppDir --> BaseColor
    AppDir --> Clay
    AppDir --> Normal
    
    HDRIDir --> Forest
    HDRIDir --> Sunset
    HDRIDir --> Courtyard
    HDRIDir --> City
    HDRIDir --> Interior
    HDRIDir --> Night
    HDRIDir --> Studio
    HDRIDir --> Sunrise
    
    ExampleDir --> ExampleFiles
```

**Sources:** [app.py:24-31](), [app.py:566-576](), [app.py:630-643]()

## Asset Inventory

### Summary Table

| Directory | File Type | Purpose | Count | Load Time |
|-----------|-----------|---------|-------|-----------|
| `assets/app/` | PNG (64×64) | UI mode selector icons | 3 | Startup |
| `assets/hdri/` | EXR (HDR) | Environment maps for PBR rendering | 8 | Startup (3 in web app) |
| `assets/example_image/` | WebP | Example input images | 18+ | On-demand |

**Sources:** [app.py:24-31](), [app.py:566-576](), [app.py:630-643]()

### UI Mode Selector Icons

Three PNG icons used in the interactive preview interface to select rendering modes.

| File | Dimensions | Render Mode | Loaded via | Used in |
|------|------------|-------------|------------|---------|
| `assets/app/normal.png` | 64×64 | Normal Map | `MODES[0]['icon']` | Preview mode selector |
| `assets/app/clay.png` | 64×64 | Clay Render | `MODES[1]['icon']` | Preview mode selector |
| `assets/app/basecolor.png` | 64×64 | Base Color | `MODES[2]['icon']` | Preview mode selector |

Icons are loaded at startup via `Image.open()`, converted to base64 JPEG strings, and embedded in the HTML preview interface.

**Sources:** [app.py:24-31](), [app.py:622-625]()

### HDRI Environment Maps

Eight OpenEXR environment maps for PBR lighting. The web application (`app.py`) loads three; all eight are available for programmatic use.

| File | Description | Lighting Characteristics | Loaded in app.py |
|------|-------------|-------------------------|------------------|
| `assets/hdri/forest.exr` | Forest scene | Natural outdoor, diffuse forest lighting | ✓ |
| `assets/hdri/sunset.exr` | Sunset scene | Warm directional golden hour lighting | ✓ |
| `assets/hdri/courtyard.exr` | Courtyard scene | Mixed indoor/outdoor architectural lighting | ✓ |
| `assets/hdri/city.exr` | City scene | Urban environment with varied light sources | ✗ |
| `assets/hdri/interior.exr` | Interior scene | Indoor diffuse lighting | ✗ |
| `assets/hdri/night.exr` | Night scene | Low-key night scene lighting | ✗ |
| `assets/hdri/studio.exr` | Studio scene | Controlled studio lighting | ✗ |
| `assets/hdri/sunrise.exr` | Sunrise scene | Cool-toned morning lighting | ✗ |

Environment maps are loaded via `cv2.imread()` with `cv2.IMREAD_UNCHANGED` flag, converted to RGB, and wrapped in `EnvMap` objects on CUDA device.

**Sources:** [app.py:630-643](), [README.md:132-136]()

### Example Input Images

WebP images in `assets/example_image/` directory serve as quick-start test content. Files are automatically discovered at runtime and displayed in a paginated gallery (18 per page) via `gr.Examples`.

Example images are processed through `pipeline.preprocess_image()` when selected, which handles background removal and resizing.

**Sources:** [app.py:566-576]()

## Asset Loading Flow

**Asset Loading and Consumption Pipeline:**

```mermaid
graph LR
    UIIcons["assets/app/*.png"]
    HDRIFiles["assets/hdri/*.exr"]
    ExampleFiles["assets/example_image/*.webp"]
    
    AppInit["app.py startup<br/>lines 618-644"]
    
    IconLoad["Image.open()"]
    Base64Conv["image_to_base64()"]
    MODESDict["MODES dict<br/>line 24-31"]
    
    HDRILoad["cv2.imread()"]
    EnvMapWrap["EnvMap()"]
    EnvMapDict["envmap dict<br/>line 630-643"]
    
    ExampleLoad["gr.Examples()"]
    ExampleGallery["Gradio gallery UI"]
    
    HTMLPreview["preview_output<br/>gr.HTML"]
    RenderSnapshot["render_utils.render_snapshot()"]
    
    UIIcons --> IconLoad
    IconLoad --> Base64Conv
    Base64Conv --> MODESDict
    MODESDict --> HTMLPreview
    
    HDRIFiles --> HDRILoad
    HDRILoad --> EnvMapWrap
    EnvMapWrap --> EnvMapDict
    EnvMapDict --> RenderSnapshot
    
    ExampleFiles --> ExampleLoad
    ExampleLoad --> ExampleGallery
    
    AppInit -.initializes.-> IconLoad
    AppInit -.initializes.-> HDRILoad
    AppInit -.initializes.-> ExampleLoad
```

**Sources:** [app.py:24-31](), [app.py:293-298](), [app.py:566-576](), [app.py:618-644]()

## Loading Implementation

### UI Icon Loading

Icons are loaded at startup, converted to base64 JPEG data URIs (85% quality), and stored in the `MODES` dictionary for HTML embedding.

**Loading Code:**
- Icon loading loop: [app.py:622-625]()
- Base64 conversion: [app.py:293-298]()

**Process:**
1. `Image.open()` reads PNG file
2. `image_to_base64()` converts to JPEG base64 string
3. String stored in `MODES[i]['icon_base64']`
4. Embedded in HTML via `preview_output` component

**Sources:** [app.py:293-298](), [app.py:622-625]()

### HDRI Environment Map Loading

Environment maps are loaded as 32-bit floating-point OpenEXR files and wrapped in `EnvMap` objects on CUDA.

**Loading Code:** [app.py:630-643]()

**Loading Steps:**
1. `cv2.imread('path.exr', cv2.IMREAD_UNCHANGED)` - Read HDR data
2. `cv2.cvtColor(img, cv2.COLOR_BGR2RGB)` - Convert color space
3. `torch.tensor(img, dtype=torch.float32, device='cuda')` - Create GPU tensor
4. `EnvMap(tensor)` - Wrap for rendering utilities

**Memory Location:** CUDA device memory (persistent)

**Sources:** [app.py:630-643](), [README.md:132-136]()

### Example Image Loading

Example images are dynamically discovered and displayed via `gr.Examples` component.

**Loading Code:** [app.py:566-576]()

**Features:**
- Directory scan: `os.listdir("assets/example_image")`
- Gallery pagination: 18 images per page
- Click handler: `fn=preprocess_image`
- Auto-processing: Image background removal and resizing on selection

**Sources:** [app.py:566-576]()

## Runtime Usage Flow

**Sequence Diagram: Asset Usage in Generation Workflow:**

```mermaid
sequenceDiagram
    participant User
    participant app_py["app.py"]
    participant MODES["MODES dict"]
    participant envmap_dict["envmap dict"]
    participant render_utils["render_utils"]
    
    Note over app_py: Startup Phase
    app_py->>MODES: Load icons, convert to base64
    app_py->>envmap_dict: Load forest.exr, sunset.exr, courtyard.exr
    MODES-->>app_py: Base64 icon strings
    envmap_dict-->>app_py: EnvMap objects on CUDA
    
    Note over User,app_py: Generation Phase
    User->>app_py: Click Generate button
    app_py->>render_utils: render_snapshot(mesh, envmap)
    render_utils-->>app_py: 48 images (6 modes × 8 angles)
    
    Note over app_py: HTML Construction
    app_py->>MODES: Get icon_base64 and render_key
    MODES-->>app_py: Mode metadata
    app_py->>User: Display preview_output HTML
    
    Note over User,app_py: Interaction
    User->>app_py: Click mode selector icon
    app_py->>User: Switch to pre-rendered view (client-side)
```

**Sources:** [app.py:24-31](), [app.py:402](), [app.py:630-643]()

## MODES Configuration

The `MODES` list at [app.py:24-31]() defines the mapping between UI icons, render mode names, and rendering keys.

**MODES Structure:**

| Index | `name` | `icon` | `render_key` | Purpose |
|-------|--------|--------|--------------|---------|
| 0 | "Normal" | `assets/app/normal.png` | `"normal"` | Normal map visualization |
| 1 | "Clay render" | `assets/app/clay.png` | `"clay"` | Unlit geometry visualization |
| 2 | "Base color" | `assets/app/basecolor.png` | `"base_color"` | Base color texture only |
| 3 | "HDRI forest" | `assets/app/hdri_forest.png` | `"shaded_forest"` | PBR with forest environment |
| 4 | "HDRI sunset" | `assets/app/hdri_sunset.png` | `"shaded_sunset"` | PBR with sunset environment |
| 5 | "HDRI courtyard" | `assets/app/hdri_courtyard.png` | `"shaded_courtyard"` | PBR with courtyard environment |

**Dictionary Fields:**

| Field | Type | Usage |
|-------|------|-------|
| `name` | `str` | Display name in UI tooltip |
| `icon` | `str` | Path to 64×64 PNG icon |
| `icon_base64` | `str` | JPEG base64 string (added at runtime) |
| `render_key` | `str` | Key in render result dictionary |

**Sources:** [app.py:24-31]()

## File Format Specifications

### UI Icons (`assets/app/*.png`)

| Property | Value |
|----------|-------|
| Format | PNG |
| Dimensions | 64×64 pixels |
| Color Space | RGB or RGBA |
| On-disk encoding | PNG compression |
| Runtime encoding | JPEG base64 (85% quality) |
| Usage | HTML data URI embedding |

**Sources:** [app.py:293-298]()

### HDRI Environment Maps (`assets/hdri/*.exr`)

| Property | Value |
|----------|-------|
| Format | OpenEXR |
| Bit depth | 32-bit float per channel |
| Channels | RGB (3 channels) |
| Color space | RGB (converted from BGR at load) |
| Runtime storage | `torch.float32` tensors on CUDA |
| Container class | `EnvMap` |

**Sources:** [app.py:630-643]()

### Example Images (`assets/example_image/*.webp`)

| Property | Value |
|----------|-------|
| Format | WebP |
| Processing | `pipeline.preprocess_image()` |
| Output format | RGBA PNG |
| UI display height | 400px |
| Purpose | Quick-start demo content |

**Sources:** [app.py:526](), [app.py:566-576]()

## Memory Management

**Asset Lifetime and Memory Location:**

| Asset Type | Load Time | Memory Location | Size | Cleanup |
|------------|-----------|-----------------|------|---------|
| UI Icons | Startup | Python heap (base64 str) | ~50KB total | Never |
| HDRI EnvMaps | Startup | CUDA device memory | ~50-100MB (3 maps) | Never |
| Example Images | On-demand | Disk-referenced | 0 (not cached) | N/A |

**Memory Characteristics:**

- **UI Icons:** Loaded once, converted to base64, stored in `MODES` dictionary
- **HDRI Maps:** Persistent CUDA tensors in `envmap` dictionary for every render operation
- **Example Images:** File paths only; processed on-demand when clicked

**CUDA Memory:** The web application (`app.py`) loads three environment maps (forest, sunset, courtyard) that remain resident on GPU throughout execution.

**Sources:** [app.py:618-645]()

## Integration with Rendering System

**Asset Integration in Rendering Pipeline:**

```mermaid
graph TB
    Pipeline["Trellis2ImageTo3DPipeline.run()"]
    Mesh["Generated Mesh"]
    
    Snapshot["render_utils.render_snapshot()"]
    EnvMapDict["envmap dict"]
    
    RenderResult["Render result dict"]
    NormalKey["'normal'"]
    ClayKey["'clay'"]
    BaseColorKey["'base_color'"]
    ShadedForestKey["'shaded_forest'"]
    ShadedSunsetKey["'shaded_sunset'"]
    ShadedCourtyardKey["'shaded_courtyard'"]
    
    Images48["48 images<br/>6 modes × 8 angles"]
    
    MODESIcons["MODES[i]['icon_base64']"]
    HTMLPreview["preview_output<br/>gr.HTML component"]
    
    Pipeline --> Mesh
    Mesh --> Snapshot
    EnvMapDict --> Snapshot
    
    Snapshot --> RenderResult
    RenderResult --> NormalKey
    RenderResult --> ClayKey
    RenderResult --> BaseColorKey
    RenderResult --> ShadedForestKey
    RenderResult --> ShadedSunsetKey
    RenderResult --> ShadedCourtyardKey
    
    NormalKey --> Images48
    ClayKey --> Images48
    BaseColorKey --> Images48
    ShadedForestKey --> Images48
    ShadedSunsetKey --> Images48
    ShadedCourtyardKey --> Images48
    
    Images48 --> HTMLPreview
    MODESIcons --> HTMLPreview
```

**Integration Points:**

1. **Generation:** `Trellis2ImageTo3DPipeline.run()` produces mesh
2. **Rendering:** `render_utils.render_snapshot()` uses `envmap` dict
3. **Result Keys:** Six render keys map to `MODES[i]['render_key']`
4. **HTML Display:** Icons and images combined in `preview_output` component

**Sources:** [app.py:402](), [app.py:406-469]()

## File Access Patterns

### Read-Only Access Model

All assets are read-only; no runtime modification occurs.

**Access Pattern by Asset Type:**

| Asset Type | Read Frequency | Processing | Storage |
|------------|----------------|------------|---------|
| UI Icons | Once (startup) | Base64 conversion | `MODES` dict |
| HDRI Files | Once (startup) | `EnvMap` wrapping | `envmap` dict |
| Example Images | On-demand | `preprocess_image()` | None (transient) |

**Sources:** [app.py:24-31](), [app.py:566-576](), [app.py:622-625](), [app.py:630-643]()

### Path Resolution

All asset paths are relative to repository root:

```
assets/app/normal.png
assets/app/clay.png
assets/app/basecolor.png

assets/hdri/forest.exr
assets/hdri/sunset.exr
assets/hdri/courtyard.exr
assets/hdri/city.exr
assets/hdri/interior.exr
assets/hdri/night.exr
assets/hdri/studio.exr
assets/hdri/sunrise.exr

assets/example_image/*.webp
```

**Code References:**
- UI icons: [app.py:24-31]()
- HDRI maps: [app.py:630-643]()
- Example images: [app.py:566-576]()

**Sources:** [app.py:24-31](), [app.py:566-576](), [app.py:630-643]()

## Related Components

For information on how assets are used in specific contexts:
- [Interactive Preview System](#5.3) - How UI icons and rendered views create the preview interface
- [Environment Maps](#5.2) - Detailed explanation of HDRI lighting system
- [Rendering Utilities](#6.3) - API for using environment maps in rendering operations
- [Web Application](#2.3) - Overall web interface architecture using these assets

---

