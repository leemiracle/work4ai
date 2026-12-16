<!-- source: DeepWiki mcp.deepwiki.com · repo grumpycoders/pcsx-redux · extra page OpenGL Hardware Renderer · fetched 2026-11-16 -->

# OpenGL Hardware Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/OpenGL_GPU/gpu_opengl.cc](src/core/OpenGL_GPU/gpu_opengl.cc)
- [src/core/OpenGL_GPU/gpu_opengl.h](src/core/OpenGL_GPU/gpu_opengl.h)
- [src/core/display.cc](src/core/display.cc)
- [src/core/gpu.cc](src/core/gpu.cc)
- [src/core/gpu.h](src/core/gpu.h)
- [src/gpu/soft/draw.cc](src/gpu/soft/draw.cc)
- [src/gpu/soft/gpu.cc](src/gpu/soft/gpu.cc)
- [src/gpu/soft/interface.h](src/gpu/soft/interface.h)
- [src/support/opengl.h](src/support/opengl.h)

</details>



The purpose and scope of this page is to detail the `OpenGL_GPU` backend (`src/core/OpenGL_GPU/gpu_opengl.cc` and `src/core/OpenGL_GPU/gpu_opengl.h`), which implements a hardware-accelerated PlayStation 1 GPU renderer using modern OpenGL (OpenGL 3.3 Core Profile). This backend replaces the legacy plugin architecture with a tightly integrated OpenGL rendering pipeline supporting vertex batching, custom GLSL shaders, CLUT and texpage management, semi-transparency blending modes, multisample anti-aliasing (MSAA), and VRAM texture synchronization.

---

## 1. Backend Initialization and VRAM Framebuffer Setup

The `OpenGL_GPU` class inherits from the core `GPU` base interface (`src/core/gpu.h`). Initialization occurs within `PCSX::OpenGL_GPU::initBackend()`, which configures vertex attributes, creates OpenGL vertex/index buffers, sets up framebuffer objects (FBOs), and initializes the emulated VRAM texture storage.

If MSAA is enabled via the emulator settings (`Emulator::SettingMSAA`), a multisampled VRAM texture and multisampled FBO are allocated alongside a resolve target [src/core/OpenGL_GPU/gpu_opengl.cc:108-115](). Otherwise, a standard 2D RGBA8 texture is bound to the VRAM framebuffer [src/core/OpenGL_GPU/gpu_opengl.cc:116-120]().

```mermaid
graph TD
    A["initBackend(UI*)"] --> B["m_vertices.resize(vertexBufferSize)"]
    B --> C["m_vbo.createFixedSize()"]
    C --> D["m_vao.create() & Attribute Pointers"]
    D --> E{{"MSAA Enabled?"}}
    E -- Yes --> F["m_vramTexture.createMSAA() & m_fbo.createWithTextureMSAA()"]
    E -- No --> G["m_vramTexture.create() & m_fbo.createWithTexture()"]
    F --> H["m_sampleTexture.create() & Framebuffer Check"]
    G --> H
    H --> I["Pixel Store Alignment (GL_UNPACK_ALIGNMENT)"]
```
*Sources: [src/core/OpenGL_GPU/gpu_opengl.cc:81-144](), [src/core/OpenGL_GPU/gpu_opengl.h:30-49]()*

---

## 2. Vertex Batching Pipeline

To minimize draw call overhead, the renderer uses a dynamic vertex batching system. Primitives are accumulated into an internal host-side buffer (`m_vertices`) before being flushed to the GPU via `renderBatch()`.

The `Vertex` struct defines the layout passed to the vertex buffer object (`m_vbo`) and vertex array object (`m_vao`):
- `positions`: Signed 11-bit X and Y coordinates (`OpenGL::ivec2`) [src/core/OpenGL_GPU/gpu_opengl.h:53]()
- `colour`: BGR888 packed color with top 8 bits trimmed (`uint32_t`) [src/core/OpenGL_GPU/gpu_opengl.h:54]()
- `texpage`: Texture page metadata, utilizing bit 15 (`c_untexturedPrimitiveTexpage`) as a flag to indicate untextured primitives [src/core/OpenGL_GPU/gpu_opengl.h:55-60]()
- `clut`: CLUT (Color Look-Up Table) palette coordinates (`uint16_t`) [src/core/OpenGL_GPU/gpu_opengl.h:56]()
- `uv`: Texture coordinates (`OpenGL::Vector<uint16_t, 2>`) [src/core/OpenGL_GPU/gpu_opengl.h:57]()

```mermaid
graph TD
    A["GP0 Command Parser"] --> B["maybeRenderBatch<count>()"]
    B --> C{{"m_vertexCount + count >= vertexBufferSize?"}}
    C -- Yes --> D["renderBatch() -> glBufferSubData & glDrawArrays"]
    C -- No --> E["Append to m_vertices"]
    D --> E
```
*Sources: [src/core/OpenGL_GPU/gpu_opengl.cc:81-120](), [src/core/OpenGL_GPU/gpu_opengl.h:52-79](), [src/core/OpenGL_GPU/gpu_opengl.h:150-154]()`*

---

## 3. Shader Pipeline and Rendering Logic

The OpenGL pipeline relies on custom GLSL 330 Core shaders compiled and managed by `OpenGL::Program`. The vertex shader unpacks PlayStation attributes—such as BGR888 colors, 11-bit signed coordinates, CLUT offsets, and texpage bitfields—applying drawing offsets and hardware-accurate half-pixel corrections [src/core/OpenGL_GPU/gpu_opengl.cc:146-168]().

Textured primitives reference the main VRAM texture (`m_vramTexture`) inside the fragment shader, performing palette lookups (4-bit, 8-bit, or 15-bit direct) dynamically using the `clut` and `texpage` attributes.

```mermaid
graph TD
    A["Vertex Data (ivec2 inPos, uint inColor, int inClut, int inTexpage, vec2 inUV)"] --> B["OpenGL Vertex Shader"]
    B --> C["Transform to Clip Space & Pass Flat/Smooth Attributes"]
    C --> D["OpenGL Fragment Shader"]
    D --> E{{"Untextured Primitives? (Bit 15 set)"}}
    E -- Yes --> F["Output Interpolated/Flat Color"]
    E -- No --> G["Sample VRAM Texture using Texpage & Decode CLUT Palette"]
    G --> H["Apply Semi-Transparency & Blending Equations"]
    F --> H
    H --> I["Write to VRAM Framebuffer (m_vramTexture)"]
```
*Sources: [src/core/OpenGL_GPU/gpu_opengl.cc:81-168](), [src/core/OpenGL_GPU/gpu_opengl.h:95-115]()`*

---

## 4. Semi-Transparency Blending and State Management

PlayStation 1 hardware supports four semi-transparency blending modes (alpha blending variations mixing source and destination pixels with ratios like $0.5\text{Src} + 0.5\text{Dst}$, $1.0\text{Src} + 1.0\text{Dst}$, $1.0\text{Src} - 1.0\text{Dst}$, and $1.0\text{Src} + 0.25\text{Dst}$). 

`OpenGL_GPU` tracks these modes via `m_blendFactors` and `m_lastTransparency`, updating OpenGL blend functions dynamically during batch flushes or state changes [src/core/OpenGL_GPU/gpu_opengl.cc:39-60](). Polygon fill modes, scissor boxes (`m_scissorBox`), and drawing areas (`m_drawAreaLeft`, `m_drawAreaRight`, `m_drawAreaTop`, `m_drawAreaBottom`) are mapped directly to OpenGL scissor tests and viewports [src/core/OpenGL_GPU/gpu_opengl.cc:47-50]().

*Sources: [src/core/OpenGL_GPU/gpu_opengl.cc:36-63](), [src/core/OpenGL_GPU/gpu_opengl.h:115-149]()`*

---

## 5. VRAM Texture Synchronization and 2D Management

The emulated VRAM is backed by `m_vramTexture`, maintaining a constant $1024 \times 1024$ RGBA8 structure regardless of 1MB retail or 2MB expanded fitment modes [src/core/OpenGL_GPU/gpu_opengl.h:87-92](). 

When CPU-to-VRAM transfers occur via GP0 commands or direct memory writes, `partialUpdateVRAM` or texture upload paths update regions of VRAM. Configuration changes—such as GP1(09h) bank gate toggles—mark `m_vramConfigDirty`, triggering `pushVRAMConfig()` before rendering batches to update shader uniforms (`m_vramMaskYLoc`, `m_texpage2MBLoc`) [src/core/OpenGL_GPU/gpu_opengl.h:135-140]().

```mermaid
graph TD
    A["GP1(09h) / Fitment Change"] --> B["vramConfigChanged() sets m_vramConfigDirty = true"]
    B --> C["renderBatch() invoked"]
    C --> D{{"m_vramConfigDirty?"}}
    D -- Yes --> E["pushVRAMConfig() updates Uniforms (m_vramMaskYLoc, m_texpage2MBLoc)"]
    D -- No --> F["Proceed with Draw Call"]
    E --> F
```
*Sources: [src/core/OpenGL_GPU/gpu_opengl.cc:36-63](), [src/core/OpenGL_GPU/gpu_opengl.h:135-156]()`*

---

