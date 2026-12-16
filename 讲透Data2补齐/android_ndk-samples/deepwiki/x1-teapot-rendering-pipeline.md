<!-- source: DeepWiki mcp.deepwiki.com · repo android/ndk-samples · extra page Teapot Rendering Pipeline · fetched 2026-11-22 -->

# Teapot Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [camera/basic/src/main/cpp/android_main.cpp](camera/basic/src/main/cpp/android_main.cpp)
- [endless-tunnel/app/src/main/cpp/native_engine.cpp](endless-tunnel/app/src/main/cpp/native_engine.cpp)
- [endless-tunnel/app/src/main/cpp/native_engine.hpp](endless-tunnel/app/src/main/cpp/native_engine.hpp)
- [teapots/choreographer-30fps/src/main/assets/Shaders/ShaderPlain.fsh](teapots/choreographer-30fps/src/main/assets/Shaders/ShaderPlain.fsh)
- [teapots/choreographer-30fps/src/main/cpp/CMakeLists.txt](teapots/choreographer-30fps/src/main/cpp/CMakeLists.txt)
- [teapots/classic-teapot/src/main/assets/Shaders/ShaderPlain.fsh](teapots/classic-teapot/src/main/assets/Shaders/ShaderPlain.fsh)
- [teapots/classic-teapot/src/main/cpp/CMakeLists.txt](teapots/classic-teapot/src/main/cpp/CMakeLists.txt)
- [teapots/classic-teapot/src/main/cpp/TeapotNativeActivity.cpp](teapots/classic-teapot/src/main/cpp/TeapotNativeActivity.cpp)
- [teapots/classic-teapot/src/main/cpp/TeapotRenderer.cpp](teapots/classic-teapot/src/main/cpp/TeapotRenderer.cpp)
- [teapots/classic-teapot/src/main/cpp/TeapotRenderer.h](teapots/classic-teapot/src/main/cpp/TeapotRenderer.h)
- [teapots/common/ndk_helper/GLContext.cpp](teapots/common/ndk_helper/GLContext.cpp)
- [teapots/common/ndk_helper/GLContext.h](teapots/common/ndk_helper/GLContext.h)
- [teapots/image-decoder/src/main/cpp/TeapotNativeActivity.cpp](teapots/image-decoder/src/main/cpp/TeapotNativeActivity.cpp)
- [teapots/more-teapots/src/main/assets/Shaders/ShaderPlain.fsh](teapots/more-teapots/src/main/assets/Shaders/ShaderPlain.fsh)
- [teapots/more-teapots/src/main/assets/Shaders/ShaderPlainES3.fsh](teapots/more-teapots/src/main/assets/Shaders/ShaderPlainES3.fsh)
- [teapots/more-teapots/src/main/assets/Shaders/VS_ShaderPlain.vsh](teapots/more-teapots/src/main/assets/Shaders/VS_ShaderPlain.vsh)
- [teapots/more-teapots/src/main/cpp/CMakeLists.txt](teapots/more-teapots/src/main/cpp/CMakeLists.txt)
- [teapots/more-teapots/src/main/cpp/MoreTeapotsNativeActivity.cpp](teapots/more-teapots/src/main/cpp/MoreTeapotsNativeActivity.cpp)
- [teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.cpp](teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.cpp)
- [teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.h](teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.h)
- [teapots/textured-teapot/src/main/cpp/CMakeLists.txt](teapots/textured-teapot/src/main/cpp/CMakeLists.txt)
- [teapots/textured-teapot/src/main/cpp/TeapotNativeActivity.cpp](teapots/textured-teapot/src/main/cpp/TeapotNativeActivity.cpp)

</details>



## Purpose and Scope
This document provides a technical deep dive into the graphics rendering architecture used across the Android NDK teapot sample modules (`classic-teapot`, `more-teapots`, `textured-teapot`, `image-decoder`, and `choreographer-30fps`). It covers context management via `ndk_helper::GLContext`, shader parameter encapsulation through `SHADER_PARAMS`, Vertex Buffer Object (VBO) and Index Buffer Object (IBO) initialization, and hardware-accelerated instanced rendering via `MoreTeapotsRenderer`.

Sources: `teapots/classic-teapot/src/main/cpp/CMakeLists.txt:1-45` [teapots/classic-teapot/src/main/cpp/CMakeLists.txt](), `teapots/more-teapots/src/main/cpp/CMakeLists.txt:1-52` [teapots/more-teapots/src/main/cpp/CMakeLists.txt]()

---

## 1. OpenGL Context and EGL Lifecycle (`GLContext`)
The `ndk_helper::GLContext` singleton manages the underlying `EGLDisplay`, `EGLSurface`, `EGLContext`, and rendering surface size. It acts as the bridge between native activity window lifecycle events (`ANativeWindow`) and OpenGL ES initialization.

When the application window is created or resumed, `Engine::InitDisplay` invokes `GLContext::Init()` or `GLContext::Resume()` to set up the EGL configuration (preferring 24-bit depth buffers with a fallback to 16-bit) and initialize the OpenGL ES context.

### Diagram: GLContext Lifecycle and Initialization Flow

```mermaid
graph TD
    A["Engine::InitDisplay(android_app*)"] --> B["ndk_helper::GLContext::Init(ANativeWindow*)"]
    B --> C["GLContext::InitEGLSurface()"]
    B --> D["GLContext::InitEGLContext()"]
    B --> E["GLContext::InitGLES()"]
    C --> F["eglCreateWindowSurface()"]
    D --> G["eglCreateContext()"]
    E --> H{"OpenGL ES 3.0?"}
    H -- Yes --> I["gl3stubInit() & Set es3_supported_ = true"]
    H -- No --> J["Fallback to OpenGL ES 2.0"]
    I --> K["TeapotRenderer::Init()"]
    J --> K
```
Sources: `teapots/common/ndk_helper/GLContext.cpp:39-85` [teapots/common/ndk_helper/GLContext.cpp](), `teapots/classic-teapot/src/main/cpp/TeapotNativeActivity.cpp:121-162` [teapots/classic-teapot/src/main/cpp/TeapotNativeActivity.cpp]()

---

## 2. TeapotRenderer and SHADER_PARAMS
The `TeapotRenderer` class handles shader compilation, attribute bindings, matrix transformations, and the draw calls for the classic teapot sample. 

The shader configuration is bound to the `SHADER_PARAMS` structure, which caches OpenGL program IDs and uniform locations for lighting matrices, projection matrices, view matrices, and material attributes.

```cpp
struct SHADER_PARAMS {
  GLuint program_;
  GLuint light0_;
  GLuint material_diffuse_;
  GLuint material_ambient_;
  GLuint material_specular_;

  GLuint matrix_projection_;
  GLuint matrix_view_;
};
```

Attributes are bound to fixed locations defined by `SHADER_ATTRIBUTES`:
- `ATTRIB_VERTEX` (Position coordinates)
- `ATTRIB_NORMAL` (Normal vectors)
- `ATTRIB_UV` (Texture coordinates, where applicable)

Sources: `teapots/classic-teapot/src/main/cpp/TeapotRenderer.h:43-96` [teapots/classic-teapot/src/main/cpp/TeapotRenderer.h]()

---

## 3. VBO and IBO Setup
Geometry data originating from `teapot.inl` (containing `teapotPositions`, `teapotNormals`, and `teapotIndices`) is uploaded to GPU memory via Vertex Buffer Objects (`vbo_`) and Index Buffer Objects (`ibo_`).

In `MoreTeapotsRenderer::Init`, vertex arrays are interleaved into `TEAPOT_VERTEX` structs consisting of 3-component positions and 3-component normals:

```cpp
struct TEAPOT_VERTEX {
  float pos[3];
  float normal[3];
};
```

Buffer creation steps:
1. **IBO Creation**: `glGenBuffers` and `glBufferData` load `teapotIndices` using `GL_ELEMENT_ARRAY_BUFFER` and `GL_STATIC_DRAW`.
2. **VBO Creation**: Interleaved vertex data (`TEAPOT_VERTEX* p`) is allocated and uploaded via `GL_ARRAY_BUFFER`.

### Diagram: Buffer Object Pipeline Architecture

```mermaid
graph TD
    A["teapot.inl (teapotPositions, teapotNormals, teapotIndices)"] --> B["MoreTeapotsRenderer::Init()"]
    B --> C["Interleave Vertex Data into TEAPOT_VERTEX[]"]
    C --> D["glGenBuffers(1, &ibo_)"]
    C --> E["glGenBuffers(1, &vbo_)"]
    D --> F["glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, ibo_)"]
    F --> G["glBufferData(..., teapotIndices, GL_STATIC_DRAW)"]
    E --> H["glBindBuffer(GL_ARRAY_BUFFER, vbo_)"]
    H --> I["glBufferData(..., p, GL_STATIC_DRAW)"]
```
Sources: `teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.cpp:66-93` [teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.cpp](), `teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.h:72-114` [teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.h]()

---

## 4. MoreTeapotsRenderer Instancing and Uniform Buffer Objects (UBO)
The `MoreTeapotsRenderer` class extends the rendering pipeline to draw a 3D grid of multiple teapots (e.g., $8 \times 8 \times 8$) efficiently. It checks for OpenGL ES 3.0 support or required extensions (`GL_NV_draw_instanced`, `GL_NV_uniform_buffer_object`).

### Instancing and Uniform Blocks
- **Model Matrices**: A vector `vec_mat_models_` holds transformation matrices for each teapot instance, calculated with dynamic offsets and randomized rotation increments (`vec_rotations_`, `vec_current_rotations_`).
- **Uniform Buffer Object (`ubo_`)**: Configuration parameters and transformation matrices are mapped to uniform blocks (`ParamBlock`) via `glUniformBlockBinding` to minimize uniform state changes across draw calls.

Sources: `teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.cpp:49-169` [teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.cpp](), `teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.h:72-114` [teapots/more-teapots/src/main/cpp/MoreTeapotsRenderer.h]()

---

