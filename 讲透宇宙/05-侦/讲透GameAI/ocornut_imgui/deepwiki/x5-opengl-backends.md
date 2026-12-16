<!-- source: DeepWiki mcp.deepwiki.com · repo ocornut/imgui · extra page OpenGL Backends · fetched 2026-11-12 -->

# OpenGL Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/imgui_impl_allegro5.cpp
- backends/imgui_impl_metal.mm
- backends/imgui_impl_opengl2.cpp
- backends/imgui_impl_opengl2.h
- backends/imgui_impl_opengl3.cpp
- backends/imgui_impl_opengl3.h
- backends/imgui_impl_opengl3_loader.h

</details>



This page documents Dear ImGui's OpenGL renderer backends, which translate ImGui draw commands into OpenGL API calls. These backends handle shader compilation, buffer management, texture uploads, and render state configuration for OpenGL-based rendering.

For information about platform backends (GLFW, SDL, Win32, etc.) that work alongside these renderer backends, see [Platform Backends](#3.2). For other renderer backends (Vulkan, DirectX, Metal, etc.), see [Renderer Backends](#3.3).

## Overview and Backend Selection

Dear ImGui provides two OpenGL renderer backends:

| Backend | File | Use Case | GL Versions | Pipeline |
|---------|------|----------|-------------|----------|
| **OpenGL 3** | `imgui_impl_opengl3.cpp/h` | Modern applications | Desktop: 2.x, 3.x, 4.x<br/>ES: 2.0, 3.0<br/>WebGL: 1.0, 2.0 | Programmable (shaders) |
| **OpenGL 2** | `imgui_impl_opengl2.cpp/h` | Legacy/reference | Desktop: 1.x, 2.x | Fixed-function |

**Recommendation**: Use `imgui_impl_opengl3` for all new projects. The OpenGL 2 backend is provided primarily as a reference implementation and for very old systems that cannot support shaders.

**Key Features**:
- `ImGuiBackendFlags_RendererHasVtxOffset`: Large mesh support (64k+ vertices) - Desktop GL 3.2+ only [backends/imgui_impl_opengl3.cpp:8]()
- `ImGuiBackendFlags_RendererHasTextures`: Dynamic font atlas texture updates [backends/imgui_impl_opengl3.cpp:9]()
- User texture binding via `GLuint` texture identifiers [backends/imgui_impl_opengl3.cpp:7]()

Sources: [backends/imgui_impl_opengl3.cpp:1-119](), [backends/imgui_impl_opengl2.cpp:1-49]()

## OpenGL 3 Backend Architecture

### Backend Data Structure

```mermaid
graph TB
    subgraph "ImGui_ImplOpenGL3_Data"
        GlVersion["GlVersion<br/>(e.g., 320 for GL 3.2)"]
        GlslVersionString["GlslVersionString<br/>(e.g., '#version 130')"]
        ProfileFlags["GlProfileIsES2<br/>GlProfileIsES3<br/>GlProfileIsCompat"]
        
        Shaders["ShaderHandle<br/>(Compiled GLSL program)"]
        Attribs["AttribLocationVtxPos<br/>AttribLocationVtxUV<br/>AttribLocationVtxColor"]
        Uniforms["AttribLocationTex<br/>AttribLocationProjMtx"]
        
        Buffers["VboHandle<br/>ElementsHandle"]
        BufferSizes["VertexBufferSize<br/>IndexBufferSize"]
        
        Capabilities["HasPolygonMode<br/>HasBindSampler<br/>HasClipOrigin"]
    end
    
    GlVersion --> Capabilities
    GlslVersionString --> Shaders
    Shaders --> Attribs
    Shaders --> Uniforms
    Buffers --> BufferSizes
```

**ImGui_ImplOpenGL3_Data** stores all backend state including:
- **GL version detection**: Runtime GL version and profile detection [backends/imgui_impl_opengl3.cpp:232-257]()
- **Shader handles**: Compiled vertex/fragment shaders with attribute/uniform locations [backends/imgui_impl_opengl3.cpp:232-257]()
- **Buffer objects**: Vertex and index buffers with dynamic sizing [backends/imgui_impl_opengl3.cpp:232-257]()
- **Capability flags**: Feature detection (polygon mode, sampler binding, clip origin) [backends/imgui_impl_opengl3.cpp:232-257]()

Sources: [backends/imgui_impl_opengl3.cpp:232-257]()

### Initialization and GL Loader

```mermaid
graph LR
    App["Application"] --> Init["ImGui_ImplOpenGL3_Init(glsl_version)"]
    Init --> Loader["ImGui_ImplOpenGL3_InitLoader()"]
    Loader --> imgl3w["Embedded imgl3w Loader"]
    
    Init --> Detect["GL Version Detection"]
    Detect --> Parse["Parse GL_VERSION string"]
    Detect --> Query["glGetIntegerv(GL_MAJOR_VERSION)"]
    
    Init --> Profile["Profile Detection"]
    Profile --> ES["OpenGL ES 2/3"]
    Profile --> Compat["Compatibility Profile"]
    Profile --> Core["Core Profile"]
    
    Init --> Flags["Set Backend Flags"]
    Flags --> VtxOffset["ImGuiBackendFlags_RendererHasVtxOffset<br/>(Desktop GL 3.2+)"]
    Flags --> Textures["ImGuiBackendFlags_RendererHasTextures"]
```

**Initialization Process**:

1.  **GL Loader**: The backend includes an embedded minimal GL loader (`imgui_impl_opengl3_loader.h`) to avoid external dependencies. This is automatically used unless you define `IMGUI_IMPL_OPENGL_LOADER_CUSTOM`. [backends/imgui_impl_opengl3_loader.h:1-26]()
2.  **Version Detection**: The backend detects GL version and profile at runtime:
    *   Desktop GL 2.x: Falls back to parsing `GL_VERSION` string [backends/imgui_impl_opengl3.cpp:314-427]()
    *   Desktop GL 3.0+: Uses `glGetIntegerv(GL_MAJOR_VERSION/GL_MINOR_VERSION)` [backends/imgui_impl_opengl3.cpp:314-427]()
    *   OpenGL ES: Detected via version string or compile-time defines [backends/imgui_impl_opengl3.cpp:314-427]()
3.  **GLSL Version**: You can specify the GLSL version string or let the backend choose defaults:
    *   Desktop: `"#version 130"` (or `"#version 150"` on macOS) [backends/imgui_impl_opengl3.cpp:25-28]()
    *   ES 2.0: `"#version 100"` (WebGL 1.0) [backends/imgui_impl_opengl3.cpp:25-28]()
    *   ES 3.0: `"#version 300 es"` (WebGL 2.0) [backends/imgui_impl_opengl3.cpp:25-28]()

**Example Initialization**:
```cpp
ImGui_ImplOpenGL3_Init("#version 330 core");  // Explicit GLSL version
ImGui_ImplOpenGL3_Init(nullptr);              // Auto-detect
```

Sources: [backends/imgui_impl_opengl3.cpp:314-427](), [backends/imgui_impl_opengl3.cpp:291-311]()

### GLSL Version Configuration

The following table shows the correspondence between OpenGL and GLSL versions:

| OpenGL Version | GLSL Version | String |
|----------------|--------------|--------|
| 2.0 | 110 | `"#version 110"` |
| 2.1 | 120 | `"#version 120"` |
| 3.0 | 130 | `"#version 130"` |
| 3.1 | 140 | `"#version 140"` |
| 3.2 | 150 | `"#version 150"` |
| 3.3 | 330 | `"#version 330 core"` |
| 4.0+ | 400+ | `"#version 400 core"` |
| ES 2.0 | 100 | `"#version 100"` |
| ES 3.0 | 300 | `"#version 300 es"` |

**Compile-Time Defines**:
- `IMGUI_IMPL_OPENGL_ES2`: Force OpenGL ES 2.0 mode (auto-detected on Emscripten) [backends/imgui_impl_opengl3.h:48-63]()
- `IMGUI_IMPL_OPENGL_ES3`: Force OpenGL ES 3.0 mode [backends/imgui_impl_opengl3.h:48-63]()
- `IMGUI_IMPL_OPENGL_LOADER_CUSTOM`: Disable embedded GL loader [backends/imgui_impl_opengl3_loader.h:17]()

Sources: [backends/imgui_impl_opengl3.cpp:102-118](), [backends/imgui_impl_opengl3.cpp:386-400]()

### Shader Implementation

```mermaid
graph TB
    subgraph "Vertex Shader"
        VInput["Input:<br/>vec2 aPos<br/>vec2 aUV<br/>vec4 aColor"]
        VUniforms["Uniforms:<br/>mat4 ProjMtx"]
        VOutput["Output:<br/>vec4 gl_Position<br/>vec2 Frag_UV<br/>vec4 Frag_Color"]
        
        VInput --> VTransform["Transform:<br/>ProjMtx * vec4(aPos, 0, 1)"]
        VUniforms --> VTransform
        VTransform --> VOutput
    end
    
    subgraph "Fragment Shader"
        FInput["Input:<br/>vec2 Frag_UV<br/>vec4 Frag_Color"]
        FUniforms["Uniforms:<br/>sampler2D Texture"]
        FOutput["Output:<br/>vec4 Out_Color"]
        
        FInput --> FSample["texture(Texture, Frag_UV)"]
        FUniforms --> FSample
        FSample --> FMultiply["Multiply with Frag_Color"]
        FMultiply --> FOutput
    end
    
    VOutput --> FInput
```

The shaders are simple and perform:
-   **Vertex shader**: Orthographic projection transformation, pass-through of UV and color [backends/imgui_impl_opengl3.cpp:601-715]()
-   **Fragment shader**: Texture sampling multiplied by vertex color [backends/imgui_impl_opengl3.cpp:601-715]()

Shaders are compiled at device object creation time with appropriate version strings and precision qualifiers for ES contexts. [backends/imgui_impl_opengl3.cpp:601-715]()

Sources: [backends/imgui_impl_opengl3.cpp:601-715]()

### Rendering Pipeline

```mermaid
sequenceDiagram
    participant App
    participant Backend as ImGui_ImplOpenGL3
    participant GL as OpenGL
    
    App->>Backend: ImGui_ImplOpenGL3_NewFrame()
    Backend->>Backend: Initialize GL loader
    Backend->>Backend: Create device objects if needed
    
    Note over App: UI construction...
    App->>ImGui: ImGui::Render()
    
    App->>Backend: ImGui_ImplOpenGL3_RenderDrawData(draw_data)
    Backend->>Backend: Check for texture updates
    
    loop For each ImTextureData
        Backend->>Backend: ImGui_ImplOpenGL3_UpdateTexture(tex)
        Backend->>GL: glBindTexture / glTexSubImage2D
    end
    
    Backend->>GL: Backup GL state
    Backend->>Backend: Create/resize vertex & index buffers
    Backend->>GL: glBufferData (vertex & index data)
    
    Backend->>GL: ImGui_ImplOpenGL3_SetupRenderState()
    Backend->>GL: Set blend, depth, scissor, viewport
    Backend->>GL: Bind shader, VAO, VBO, IBO
    Backend->>GL: Set uniforms (projection matrix)
    
    loop For each draw command
        alt UserCallback
            Backend->>App: Execute custom callback
        else Normal draw
            Backend->>GL: glBindTexture (texture ID)
            Backend->>GL: glScissor (clip rect)
            Backend->>GL: glDrawElementsBaseVertex or glDrawElements
        end
    end
    
    Backend->>GL: Restore GL state
```

**Key Rendering Steps**:

1.  **Texture Updates**: Process pending texture updates from `draw_data->Textures` list [backends/imgui_impl_opengl3.cpp:535-785]()
2.  **Buffer Management**: Dynamically grow vertex/index buffers if needed [backends/imgui_impl_opengl3.cpp:535-785]()
3.  **State Setup**: Configure blend modes, depth testing, scissor testing, viewport [backends/imgui_impl_opengl3.cpp:535-785]()
4.  **Draw Commands**: Iterate through draw lists and issue draw calls [backends/imgui_impl_opengl3.cpp:535-785]()
5.  **State Restore**: Restore all modified GL state (viewport, scissor, blend, textures, etc.) [backends/imgui_impl_opengl3.cpp:535-785]()

Sources: [backends/imgui_impl_opengl3.cpp:535-785]()

### State Management

The backend saves and restores extensive GL state to avoid interfering with the application:

**State Backup & Restore**:
-   Blend: blend equation, blend func, blend func separate [backends/imgui_impl_opengl3.cpp:787-984]()
-   Culling: cull face mode [backends/imgui_impl_opengl3.cpp:787-984]()
-   Depth: depth test, depth func [backends/imgui_impl_opengl3.cpp:787-984]()
-   Scissor: scissor test, scissor rect [backends/imgui_impl_opengl3.cpp:787-984]()
-   Viewport: viewport rect [backends/imgui_impl_opengl3.cpp:787-984]()
-   Polygon mode (Desktop GL only) [backends/imgui_impl_opengl3.cpp:787-984]()
-   Primitive restart (Desktop GL 3.1+) [backends/imgui_impl_opengl3.cpp:787-984]()
-   Clip origin (Desktop GL 4.5+) [backends/imgui_impl_opengl3.cpp:787-984]()
-   Texture binding: active texture unit, texture bindings [backends/imgui_impl_opengl3.cpp:787-984]()
-   Sampler binding (GL 3.3+) [backends/imgui_impl_opengl3.cpp:787-984]()
-   Buffers: array buffer, element array buffer, pixel unpack buffer [backends/imgui_impl_opengl3.cpp:787-984]()
-   Vertex array: VAO binding (or vertex attribute state for ES 2.0) [backends/imgui_impl_opengl3.cpp:787-984]()
-   Shader: current program [backends/imgui_impl_opengl3.cpp:787-984]()

Sources: [backends/imgui_impl_opengl3.cpp:787-984]()

### Texture Management

```mermaid
graph TB
    subgraph "Texture Update Workflow"
        WantCreate["ImTextureStatus_WantCreate"]
        WantUpdate["ImTextureStatus_WantUpdate"]
        WantDestroy["ImTextureStatus_WantDestroy"]
        
        WantCreate --> Create["Create GL texture"]
        Create --> Upload["glTexImage2D"]
        Upload --> SetID["Set ImTextureData::TexID = (GLuint)texture"]
        
        WantUpdate --> Update["Update existing texture"]
        Update --> SubUpload["glTexSubImage2D"]
        
        WantDestroy --> Delete["glDeleteTextures"]
        Delete --> ClearID["Set TexID = ImTextureID_Invalid"]
    end
    
    subgraph "Configuration"
        TexParams["Texture Parameters:<br/>MIN_FILTER = LINEAR<br/>MAG_FILTER = LINEAR<br/>WRAP_S/T = CLAMP_TO_EDGE"]
        Alignment["glPixelStorei:<br/>UNPACK_ROW_LENGTH = 0<br/>UNPACK_ALIGNMENT = 1"]
    end
```

**Texture Update Process**:

1.  **ImGui_ImplOpenGL3_UpdateTexture()** is called during `RenderDrawData()` for textures with non-OK status [backends/imgui_impl_opengl3.cpp:987-1094]()
2.  **Creation**: Allocates GL texture, uploads RGBA32 data with `glTexImage2D` [backends/imgui_impl_opengl3.cpp:987-1094]()
3.  **Updates**: Uses `glTexSubImage2D` for partial updates [backends/imgui_impl_opengl3.cpp:987-1094]()
4.  **Destruction**: Calls `glDeleteTextures` and clears texture ID [backends/imgui_impl_opengl3.cpp:987-1094]()
5.  **Sampling**: Linear filtering with clamp-to-edge addressing (changed from repeat in v1.92+) [backends/imgui_impl_opengl3.cpp:42]()

**Pixel Store State**: The backend sets `GL_UNPACK_ALIGNMENT` to 1 before texture operations to handle tightly packed RGBA data. [backends/imgui_impl_opengl3.cpp:29]()

Sources: [backends/imgui_impl_opengl3.cpp:987-1094]()

### Buffer Management

The backend uses dynamic vertex and index buffers that grow as needed:

**Buffer Sizing Strategy**:
-   Initial vertex buffer: 5000 vertices [backends/imgui_impl_opengl3.cpp:458-530]()
-   Initial index buffer: 10000 indices [backends/imgui_impl_opengl3.cpp:458-530]()
-   Growth: `TotalVtxCount + 5000` / `TotalIdxCount + 10000` [backends/imgui_impl_opengl3.cpp:458-530]()
-   Usage: `GL_STREAM_DRAW` (data changes every frame) [backends/imgui_impl_opengl3.cpp:458-530]()

**Vertex Format** (`ImDrawVert`):
```
Attribute 0 (aPos):   2 floats at offset 0
Attribute 1 (aUV):    2 floats at offset 8
Attribute 2 (aColor): 4 ubytes at offset 16 (normalized)
```

**Large Mesh Support**: Desktop GL 3.2+ supports `ImGuiBackendFlags_RendererHasVtxOffset` via `glDrawElementsBaseVertex()`, allowing meshes with 64k+ vertices even with 16-bit indices. [backends/imgui_impl_opengl3.cpp:8]()

Sources: [backends/imgui_impl_opengl3.cpp:1096-1166](), [backends/imgui_impl_opengl3.cpp:458-530]()

### Platform-Specific Handling

```mermaid
graph TB
    subgraph "Platform Detection"
        Desktop["Desktop GL 2.x/3.x/4.x"]
        ES2["OpenGL ES 2.0<br/>(WebGL 1.0)"]
        ES3["OpenGL ES 3.0+<br/>(WebGL 2.0)"]
    end
    
    subgraph "Features by Platform"
        Desktop --> PolygonMode["Polygon Mode:<br/>glPolygonMode()"]
        Desktop --> Extensions["Extension Query:<br/>GL_NUM_EXTENSIONS"]
        Desktop --> VtxOffset["Base Vertex:<br/>glDrawElementsBaseVertex()"]
        
        ES2 --> NoVAO["No VAO<br/>(use OES_vertex_array extension on Emscripten)"]
        ES2 --> LowPrecision["lowp/mediump precision"]
        
        ES3 --> VAO["VAO Support"]
        ES3 --> HighPrecision["highp precision"]
        ES3 --> BindSampler["glBindSampler()"]
    end
    
    subgraph "Defines"
        ImplES2["IMGUI_IMPL_OPENGL_ES2<br/>(auto on iOS/Android/Emscripten)"]
        ImplES3["IMGUI_IMPL_OPENGL_ES3"]
        
        ImplES2 --> ES2
        ImplES3 --> ES3
    end
```

**Desktop GL**:
-   Full feature support including polygon mode, primitive restart, clip origin [backends/imgui_impl_opengl3.cpp:152-220]()
-   Extension-based feature detection via `GL_NUM_EXTENSIONS` [backends/imgui_impl_opengl3.cpp:152-220]()
-   Base vertex support for large meshes (3.2+) [backends/imgui_impl_opengl3.cpp:8]()

**OpenGL ES 2.0 / WebGL 1.0**:
-   No VAO support (except on Emscripten via `OES_vertex_array_object`) [backends/imgui_impl_opengl3.cpp:64]()
-   Limited to 16-bit indices without base vertex [backends/imgui_impl_opengl3.cpp:8]()
-   Requires precision qualifiers in shaders (`lowp`, `mediump`) [backends/imgui_impl_opengl3.cpp:61]()
-   No `GL_UNPACK_ROW_LENGTH` (except with pixel unpack buffer) [backends/imgui_impl_opengl3.cpp:29]()

**OpenGL ES 3.0 / WebGL 2.0**:
-   VAO support [backends/imgui_impl_opengl3.cpp:50]()
-   `highp` precision available [backends/imgui_impl_opengl3.cpp:61]()
-   `glBindSampler()` support [backends/imgui_impl_opengl3.cpp:50]()
-   `GL_UNPACK_ROW_LENGTH` available [backends/imgui_impl_opengl3.cpp:29]()

Sources: [backends/imgui_impl_opengl3.cpp:152-220](), [backends/imgui_impl_opengl3.cpp:408-424]()

## OpenGL 2 Backend (Legacy)

The OpenGL 2 backend (`imgui_impl_opengl2.cpp/h`) uses the fixed-function pipeline and is provided primarily for reference and very old systems. [backends/imgui_impl_opengl2.cpp:1-2]()

### When to Use OpenGL 2 Backend

**Use Cases**:
-   Systems that cannot support shaders at all [backends/imgui_impl_opengl2.cpp:19-26]()
-   Learning/reference implementation (simpler code) [backends/imgui_impl_opengl2.cpp:19-26]()
-   Integration into legacy codebases using fixed-function pipeline [backends/imgui_impl_opengl2.cpp:19-26]()

**Limitations**:
-   No `ImGuiBackendFlags_RendererHasVtxOffset` (cannot handle 64k+ vertex meshes efficiently) [backends/imgui_impl_opengl2.cpp:8]()
-   Cannot reset shader state (no `glUseProgram(0)`) [backends/imgui_impl_opengl2.cpp:25]()
-   Requires application to be in "compatible" GL state [backends/imgui_impl_opengl2.cpp:25]()
-   More invasive state management (cannot fully isolate from app) [backends/imgui_impl_opengl2.cpp:25]()

### Implementation Differences

```mermaid
graph LR
    subgraph "OpenGL 3 (Programmable)"
        GL3Shader["Vertex/Fragment Shaders"]
        GL3VAO["VAO/VBO/IBO"]
        GL3State["Modern State Management"]
        
        GL3Shader --> GL3Draw["glDrawElementsBaseVertex"]
        GL3VAO --> GL3Draw
    end
    
    subgraph "OpenGL 2 (Fixed Pipeline)"
        GL2Matrix["Matrix Stack<br/>(glMatrixMode, glLoadIdentity)"]
        GL2Client["Client State<br/>(glVertexPointer, etc.)"]
        GL2Immediate["Vertex Arrays<br/>(not VBO)"]
        
        GL2Matrix --> GL2Draw["glDrawElements"]
        GL2Client --> GL2Draw
        GL2Immediate --> GL2Draw
    end
```

**Key Differences**:

| Aspect | OpenGL 3 | OpenGL 2 |
|--------|----------|----------|
| Pipeline | Programmable (shaders) | Fixed-function |
| Vertex Data | VBO/VAO | Client-side arrays |
| Projection | Uniform matrix | Matrix stack (`glOrtho`) |
| Drawing | `glDrawElements[BaseVertex]` | `glDrawElements` |
| Texture | Shader sampling | Fixed-function units |
| State Isolation | Full backup/restore | Limited (no shader reset) |

**OpenGL 2 Rendering Setup**:
-   Uses `glMatrixMode(GL_PROJECTION)` and `glOrtho()` for orthographic projection [backends/imgui_impl_opengl2.cpp:91-272]()
-   Uses `glEnableClientState()` and `glVertexPointer/glTexCoordPointer/glColorPointer` [backends/imgui_impl_opengl2.cpp:91-272]()
-   Relies on `GL_TEXTURE_ENV` and fixed-function texture units [backends/imgui_impl_opengl2.cpp:44]()
-   Cannot call `glUseProgram(0)` or reset shader state [backends/imgui_impl_opengl2.cpp:25]()

Sources: [backends/imgui_impl_opengl2.cpp:91-272]()

## API Reference

### OpenGL 3 Backend Functions

```cpp
// Initialization
IMGUI_IMPL_API bool     ImGui_ImplOpenGL3_Init(const char* glsl_version = nullptr);
IMGUI_IMPL_API void     ImGui_ImplOpenGL3_Shutdown();

// Per-frame
IMGUI_IMPL_API void     ImGui_ImplOpenGL3_NewFrame();
IMGUI_IMPL_API void     ImGui_ImplOpenGL3_RenderDrawData(ImDrawData* draw_data);

// Device objects (called automatically)
IMGUI_IMPL_API bool     ImGui_ImplOpenGL3_CreateDeviceObjects();
IMGUI_IMPL_API void     ImGui_ImplOpenGL3_DestroyDeviceObjects();

// Advanced: Manual texture updates
IMGUI_IMPL_API void     ImGui_ImplOpenGL3_UpdateTexture(ImTextureData* tex);

// [BETA] Selected render state data shared with callbacks.
// This is temporarily stored in GetPlatformIO().Renderer_RenderState during the ImGui_ImplOpenGL3_RenderDrawData() call.
// (Please open an issue if you feel you need access to more data)
struct ImGui_ImplOpenGL3_RenderState
{
    bool            UseBindSampler;
    bool            UseTexParameterFilter;
    unsigned int    CurrentSampler;                 // (GLuint) Used if UseBindSampler == true (and are available), otherwise always 0
    unsigned int    CurrentTexParameterFilter;      // (GLuint) Used if UseTexParameterFilter == true
};
IMGUI_IMPL_API ImGui_ImplOpenGL3_RenderState* ImGui_ImplOpenGL3_GetRenderState();
```

Sources: [backends/imgui_impl_opengl3.h:34-80]()

### OpenGL 2 Backend Functions

```cpp
// Initialization
IMGUI_IMPL_API bool     ImGui_ImplOpenGL2_Init();
IMGUI_IMPL_API void     ImGui_ImplOpenGL2_Shutdown();

// Per-frame
IMGUI_IMPL_API void     ImGui_ImplOpenGL2_NewFrame();
IMGUI_IMPL_API void     ImGui_ImplOpenGL2_RenderDrawData(ImDrawData* draw_data);

// Device objects
IMGUI_IMPL_API bool     ImGui_ImplOpenGL2_CreateDeviceObjects();
IMGUI_IMPL_API void     ImGui_ImplOpenGL2_DestroyDeviceObjects();

// Advanced: Manual texture updates
IMGUI_IMPL_API void     ImGui_ImplOpenGL2_UpdateTexture(ImTextureData* tex);
```

Sources: [backends/imgui_impl_opengl2.h:31-43]()

## Configuration and Customization

### Compile-Time Configuration

Define these in your `imconfig.h` or before including the backend:

```cpp
// Force OpenGL ES 2.0 mode (auto-detected on iOS/Android/Emscripten)
#define IMGUI_IMPL_OPENGL_ES2

// Force OpenGL ES 3.0 mode
#define IMGUI_IMPL_OPENGL_ES3

// Use custom GL loader instead of embedded imgl3w
#define IMGUI_IMPL_OPENGL_LOADER_CUSTOM

// Enable debug output
#define IMGUI_IMPL_OPENGL_DEBUG
```

Sources: [backends/imgui_impl_opengl3.h:46-58](), [backends/imgui_impl_opengl3.cpp:57]()

### Runtime Configuration

**Backend Flags** (set automatically):
-   `ImGuiBackendFlags_RendererHasVtxOffset`: Set on Desktop GL 3.2+ for large mesh support [backends/imgui_impl_opengl3.cpp:8]()
-   `ImGuiBackendFlags_RendererHasTextures`: Always set, enables dynamic font atlas [backends/imgui_impl_opengl3.cpp:9]()

**Texture IDs**: User textures should be passed as `(ImTextureID)(intptr_t)texture_id` where `texture_id` is a `GLuint` OpenGL texture name. [backends/imgui_impl_opengl3.cpp:7]()

Sources: [backends/imgui_impl_opengl3.cpp:375-379](), [backends/imgui_impl_opengl3.h:46-58]()

## Embedded GL Loader

The OpenGL 3 backend includes a minimal GL function loader to eliminate external dependencies: [backends/imgui_impl_opengl3_loader.h:1-2]()

**Features**:
-   Based on stripped-down gl3w [backends/imgui_impl_opengl3_loader.h:29]()
-   Only loads functions used by the backend [backends/imgui_impl_opengl3_loader.h:5-7]()
-   Automatically initializes on first use [backends/imgui_impl_opengl3.cpp:41]()
-   Can be disabled with `IMGUI_IMPL_OPENGL_LOADER_CUSTOM` [backends/imgui_impl_opengl3_loader.h:17]()

**Supported Loaders**: If you prefer external loaders, the backend is compatible with:
-   GLEW
-   glad / glad2
-   glbinding 2.x / 3.x
-   gl3w
-   Custom loaders via `IMGUI_IMPL_OPENGL_LOADER_CUSTOM` [backends/imgui_impl_opengl3_loader.h:17]()

**Regeneration**: The loader can be regenerated using the gl3w_stripped project if new GL functions are needed. [backends/imgui_impl_opengl3_loader.h:20-21]()

Sources: [backends/imgui_impl_opengl3_loader.h:1-26](), [backends/imgui_impl_opengl3.cpp:291-311]()

---

