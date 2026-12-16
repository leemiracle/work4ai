<!-- source: DeepWiki mcp.deepwiki.com · repo gfx-rs/wgpu · extra page GLES and WebGL Backend · fetched 2026-11-18 -->

# GLES and WebGL Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wgpu-hal/examples/raw-gles.rs](wgpu-hal/examples/raw-gles.rs)
- [wgpu-hal/src/gles/adapter.rs](wgpu-hal/src/gles/adapter.rs)
- [wgpu-hal/src/gles/command.rs](wgpu-hal/src/gles/command.rs)
- [wgpu-hal/src/gles/conv.rs](wgpu-hal/src/gles/conv.rs)
- [wgpu-hal/src/gles/device.rs](wgpu-hal/src/gles/device.rs)
- [wgpu-hal/src/gles/egl.rs](wgpu-hal/src/gles/egl.rs)
- [wgpu-hal/src/gles/mod.rs](wgpu-hal/src/gles/mod.rs)
- [wgpu-hal/src/gles/queue.rs](wgpu-hal/src/gles/queue.rs)
- [wgpu-hal/src/gles/web.rs](wgpu-hal/src/gles/web.rs)
- [wgpu-hal/src/gles/wgl.rs](wgpu-hal/src/gles/wgl.rs)

</details>



The OpenGL ES (GLES) and WebGL backend in `wgpu-hal` provides cross-platform support for OpenGL ES 3.0+ and WebGL 2.0. It bridges WebGPU concepts—such as explicit bind groups, pipeline layouts, and deferred command submission—onto the imperative and stateful GL API model using the `glow` crate for OpenGL function loading. 

This section details platform-specific context creation (EGL, WGL, and Web), adapter probing, device resource allocation, program compilation/reflection, and the deferred command execution architecture managed by `Queue`.

---

## 1. Context Creation: EGL, WGL, and Web

To interact with a display surface or offscreen target, the GLES backend relies on platform-specific context providers that manage OpenGL context lifetime, thread association, and function loading.

### EGL (Linux, Android, and ANGLE on Windows)
Managed in `wgpu-hal/src/gles/egl.rs`, EGL handles configuration selection via `choose_config`, which iterates through offscreen and windowed tiers to find an acceptable framebuffer configuration supporting ES2/ES3 and optional sRGB surfaces [wgpu-hal/src/gles/egl.rs:93-177]. It also hooks into `EGL_KHR_debug` extensions to route runtime errors and warnings through the `log` facade (`egl_debug_proc`) [wgpu-hal/src/gles/egl.rs:55-80].

### WGL (Native Windows)
Managed in `wgpu-hal/src/gles/wgl.rs`, the WGL provider wraps `HGLRC` contexts. The `AdapterContext` structure guards thread access using a `Mutex` with timeout protection to prevent deadlocks [wgpu-hal/src/gles/wgl.rs:42-77]. Function pointers are loaded dynamically via `wglGetProcAddress` with fallbacks to standard module exports [wgpu-hal/src/gles/wgl.rs:190-199].

### Web / WebGL (Wasm Browsers)
Managed in `wgpu-hal/src/gles/web.rs`, the WebGL provider interfaces directly with `web_sys::WebGl2RenderingContext`. `Instance::create_surface_from_canvas` extracts the WebGL2 context from HTML canvas elements or offscreen canvases using `canvas.get_context_with_context_options("webgl2", ...)` [wgpu-hal/src/gles/web.rs:36-52]. The resulting `AdapterContext` wraps a `glow::Context` initialized from the web context [wgpu-hal/src/gles/web.rs:12-28].

```mermaid
graph TD
  A["Instance"] -->|wgpu-hal/src/gles/egl.rs| B["EglContext"]
  A -->|wgpu-hal/src/gles/wgl.rs| C["WglContext"]
  A -->|wgpu-hal/src/gles/web.rs| D["AdapterContext (WebGL)"]
  B --> E["glow::Context"]
  C --> E
  D --> E
```
*Sources: [wgpu-hal/src/gles/egl.rs:55-177](), [wgpu-hal/src/gles/wgl.rs:42-199](), [wgpu-hal/src/gles/web.rs:12-108]()*

---

## 2. Adapter Probing and Capabilities

Adapter probing queries the underlying GL driver for version strings, renderer information, and extension support. 

### Version Parsing
`Adapter::parse_version` and `Adapter::parse_full_version` extract major and minor version numbers from strings returned by `gl::VERSION` and `gl::SHADING_LANGUAGE_VERSION`, handling vendor-specific prefixes and WebGL signatures (e.g., mapping WebGL 2.0 to OpenGL ES 3.0) [wgpu-hal/src/gles/adapter.rs:25-110].

### Adapter Information and Inference
`Adapter::make_info` constructs a `wgt::AdapterInfo` struct [wgpu-hal/src/gles/adapter.rs:112-179]. Because standard OpenGL does not provide a direct query for device type (Discrete vs. Integrated), `wgpu-hal` inspects the vendor and renderer strings against heuristic lists (e.g., detecting `tegra`, `intel`, `swiftshader`, or `mali`) to assign appropriate `wgt::DeviceType` values [wgpu-hal/src/gles/adapter.rs:116-179].

```mermaid
graph TD
  S["gl::GetString"] -->|Version String| P["Adapter::parse_version"]
  S -->|Renderer String| I["Adapter::make_info"]
  P --> V["Major / Minor Version"]
  I --> T["wgt::DeviceType Inference"]
  I --> D["Vendor ID Mapping"]
```
*Sources: [wgpu-hal/src/gles/adapter.rs:25-179]()*

---

## 3. Device Resource Creation and Shader Reflection

The GLES backend maps WebGPU resources to OpenGL handles (textures, buffers, query sets) and manages shader compilation and reflection.

### Native and External Interop
Devices can wrap pre-existing OpenGL resources via unsafe interop methods like `Device::texture_from_raw` and `Device::texture_from_raw_renderbuffer`, which accept raw `NonZeroU32` handles and optional drop callbacks [wgpu-hal/src/gles/device.rs:134-178].

### Shader Compilation and Reflection (`CompilationContext`)
During pipeline creation, `CompilationContext::consume_reflection` processes reflection data from `naga::back::glsl` [wgpu-hal/src/gles/device.rs:37-124]:
1. **Uniform and Storage Buffers**: Maps global variables to uniform buffer objects (UBOs) or shader storage buffer objects (SSBOs) and records their layout slots [wgpu-hal/src/gles/device.rs:46-71].
2. **Textures and Samplers**: Associates texture bindings with sampler linear indices in `SamplerBindMap` to accommodate GL's combined texture-sampler model [wgpu-hal/src/gles/device.rs:73-96].
3. **Attributes and Varyings**: Binds vertex attribute locations (`gl.bind_attrib_location`) and fragment data outputs (`gl.bind_frag_data_location`) [wgpu-hal/src/gles/device.rs:98-116].

```mermaid
graph TD
  CM["Naga Shader Module"] --> CC["CompilationContext::consume_reflection"]
  CC -->|Uniform / Storage| UB["Name Binding Map"]
  CC -->|Textures / Samplers| SB["Sampler Bind Map"]
  CC -->|Varyings| AT["Attrib / Frag Data Locations"]
```
*Sources: [wgpu-hal/src/gles/device.rs:37-124], [wgpu-hal/src/gles/device.rs:134-178]*

---

## 4. Deferred Command Stream and Queue Execution

Unlike native APIs with immediate command buffer recording, GLES is stateful and immediate. `wgpu-hal` implements a deferred command stream where recording operations append abstract `Command` variants to a `CommandBuffer` [wgpu-hal/src/gles/command.rs:76-99].

### Command Recording and State Tracking
`CommandEncoder` tracks internal pipeline states (topology, vertex buffers, blend state, samplers) inside a `State` struct [wgpu-hal/src/gles/command.rs:8-43]. When vertex data or bindings change, dirty masks trigger updates (e.g., `CommandEncoder::rebind_vertex_data` handles instance offsets and strides depending on whether `VERTEX_BUFFER_LAYOUT` private capabilities are available) [wgpu-hal/src/gles/command.rs:134-177].

### Queue Execution (`Queue::process`)
When commands are submitted, `Queue` executes the recorded command stream by issuing corresponding `glow` API calls. This phase handles:
- Framebuffer attachment setup (`Queue::set_attachment`) [wgpu-hal/src/gles/queue.rs:107-174].
- Manual shader clears (`Queue::perform_shader_clear`) as workarounds for driver-specific clearing bugs on Mesa [wgpu-hal/src/gles/queue.rs:55-86].
- Resetting rendering states between passes [wgpu-hal/src/gles/queue.rs:88-105].

```mermaid
graph TD
  CE["CommandEncoder"] -->|Records Commands| CB["CommandBuffer"]
  CB -->|Submitted to| Q["Queue::process"]
  Q -->|Invokes glow calls| GL["glow::Context"]
  GL -->|State changes| DRV["OpenGL Driver"]
```
*Sources: [wgpu-hal/src/gles/command.rs:8-99], [wgpu-hal/src/gles/queue.rs:53-174]*

---

## 5. Program Cache and Binding Model

The GLES backend addresses architectural mismatches between WebGPU and OpenGL through specialized binding strategies:

| Feature | WebGPU Model | GLES Backend Strategy |
| :--- | :--- | :--- |
| **Samplers** | Independent bind group entries | Combined texture-sampler objects tracked via `SamplerBindMap` [wgpu-hal/src/gles/mod.rs:16-26] |
| **Vertex Buffers** | Separate layout and buffer bindings | Lazy binding with stride/offset tracking; emulation for `first_instance` via uniform adjustments or attribute offset modification [wgpu-hal/src/gles/mod.rs:35-80] |
| **Capabilities** | Core feature flags | `PrivateCapabilities` bitflags managing `BUFFER_ALLOCATION`, `SHADER_BINDING_LAYOUT`, etc. [wgpu-hal/src/gles/mod.rs:194-202] |

*Sources: [wgpu-hal/src/gles/mod.rs:16-202]*

---

