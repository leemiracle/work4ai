<!-- source: DeepWiki mcp.deepwiki.com · repo bkaradzic/bgfx · page 4 Tools · fetched 2026-11-12 -->

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .editorconfig
- .gitattributes
- .github/workflows/main.yml
- 3rdparty/native_app_glue/android_native_app_glue.c
- 3rdparty/native_app_glue/android_native_app_glue.h
- 3rdparty/stb/LICENSE
- LICENSE
- README.md
- docs/build.rst
- docs/examples.rst
- docs/license.rst
- docs/overview.rst
- docs/tools.rst
- examples/29-debugdraw/debugdraw.cpp
- examples/32-particles/particles.cpp
- examples/36-sky/sky.cpp
- examples/common/args.h
- examples/common/bgfx_utils.cpp
- examples/common/bgfx_utils.h
- examples/common/debugdraw/debugdraw.cpp
- examples/common/debugdraw/debugdraw.h
- examples/common/ps/particle_system.cpp
- examples/common/ps/particle_system.h
- makefile
- tools/geometryc/geometryc.cpp
- tools/geometryv/geometryv.cpp
- tools/texturev/texturev.cpp

</details>



This page provides an overview of the tools included with the bgfx rendering library. These tools facilitate the compilation, processing, and debugging of shaders, textures, and geometry assets, enabling efficient content preparation tailored to bgfx’s runtime environment.

## Overview

The bgfx toolchain comprises several command-line and GUI utilities designed to convert source assets into optimized, platform-specific binary formats consumable by bgfx applications. The primary tools are:

- **Shader Compiler (`shaderc`)**: Translates high-level shader source code (GLSL, HLSL, Metal) into backend-specific shader binary formats, handling preprocessors, varying definitions, and cross-compilation.

- **Texture Tools (`texturec`, `texturev`)**: `texturec` converts image assets to optimized GPU-ready texture formats, including signed distance fields and special HDR encodings. `texturev` is an interactive viewer for inspecting textures, supporting cube maps, 3D textures, and various pixel formats.

- **Geometry Tools (`geometryc`, `geometryv`)**: `geometryc` imports 3D model formats like OBJ and glTF, applies optimizations like vertex cache reordering, coordinate system conversion, compression, and outputs a custom binary mesh format. `geometryv` serves as a viewer for compiled geometry data.

These tools collectively enable a streamlined content pipeline: source assets → optimized binary blobs → bgfx runtime.

```mermaid
flowchart LR
    subgraph "Source Assets"
        GLSL["GLSL Shaders"]
        HLSL["HLSL Shaders"]
        Metal["Metal Shaders"]
        Images["Image Files"]
        Models["3D Models"]
    end

    subgraph "bgfx Tools"
        ShaderC["shaderc\nShader Compiler"]
        TextureC["texturec\nTexture Compiler"]
        TextureV["texturev\nTexture Viewer"]
        GeometryC["geometryc\nGeometry Compiler"]
        GeometryV["geometryv\nGeometry Viewer"]
    end

    subgraph "Binary Assets"
        BinShaders["Binary Shaders"]
        BinTextures["Binary Textures"]
        BinGeometry["Binary Geometry"]
    end

    subgraph "Application"
        bgfxApp["bgfx Application"]
    end

    GLSL --> ShaderC
    HLSL --> ShaderC
    Metal --> ShaderC
    ShaderC --> BinShaders

    Images --> TextureC
    TextureC --> BinTextures
    BinTextures --> TextureV

    Models --> GeometryC
    GeometryC --> BinGeometry
    BinGeometry --> GeometryV

    BinShaders --> bgfxApp
    BinTextures --> bgfxApp
    BinGeometry --> bgfxApp
```

Sources: [tools/shaderc/shaderc.cpp:17-23](), [tools/texturev/texturev.cpp:53-54](), [tools/geometryc/geometryc.cpp:23-24]()

---

## Shader Compiler (`shaderc`)

The `shaderc` tool compiles shader source files written in GLSL, HLSL, or Metal Shading Language, into platform-specific binary shader programs compatible with bgfx’s runtime. It incorporates unified preprocessing and handles varying configuration, backend-specific compilation paths, and binary output formatting.

### High-Level Architecture

```mermaid
flowchart TD
    InputShaders["Input Shader Files (GLSL/HLSL/Metal)"] --> Preprocessor["Preprocessor (pp.h)"]
    Preprocessor --> ShaderCompiler["Shader Compiler Logic\n(tools/shaderc/shaderc.cpp)"]

    subgraph Backends
        HLSLCompiler["HLSL Backend\n(tools/shaderc/shaderc_hlsl.cpp)"]
        GLSLCompiler["GLSL Backend\n(tools/shaderc/shaderc_glsl.cpp)"]
        SPIRVGenerator["SPIR-V Backend\n(tools/shaderc/shaderc_spirv.cpp)"]
        MetalCompiler["Metal Backend\n(tools/shaderc/shaderc_metal.cpp)"]
    end

    ShaderCompiler --> |"select by target platform"| HLSLCompiler
    ShaderCompiler --> |"select by target platform"| GLSLCompiler
    ShaderCompiler --> |"select by target platform"| SPIRVGenerator
    ShaderCompiler --> |"select by target platform"| MetalCompiler

    HLSLCompiler --> BinaryOutput["Compiled Shader Binary"]
    GLSLCompiler --> BinaryOutput
    SPIRVGenerator --> BinaryOutput
    MetalCompiler --> BinaryOutput

    BinaryOutput --> BgfxShaderHandle["bgfx::ShaderHandle compatible binary"]
```

The shaderc tool supports producing binaries for a variety of profile targets, including Direct3D bytecode (DXBC, DXIL), SPIR-V, Metal Shading Language (MSL), and GLSL/ESSL variants. It acts as a critical part of bgfx’s cross-platform shader abstraction.

For in-depth coverage, see [Shader Compiler (shaderc)](#4.1).

#### Supported Shader Profiles Example

| Language | Profiles & Versions          | Description                   |
|----------|-----------------------------|-------------------------------|
| ESSL     | `300_es`, `310_es`, `320_es` | OpenGL ES Shading Language    |
| HLSL     | `s_4_0`, `s_5_0`            | High-Level Shading Language    |
| DXIL     | `s_6_0` to `s_6_9`          | DirectX Intermediate Language  |
| Metal    | `metal`, `metal20-11`, etc. | Apple Metal Shading Language   |
| SPIR-V   | `spirv`, `spirv15-12`, etc. | SPIR-V Intermediate Representation |

Sources: [tools/shaderc/shaderc.cpp:6-11](), [tools/shaderc/shaderc.cpp:117-159](), [tools/shaderc/shaderc_hlsl.cpp:32-73](), [tools/shaderc/shaderc_glsl.cpp:28-29](), [tools/shaderc/shaderc_spirv.cpp:66-67]()

---

## Texture Tools (`texturec`, `texturev`)

### Texture Compiler (`texturec`)

`texturec` converts image files into optimized texture formats best-suited for GPU usage. It supports:

- Conversion to multiple compressed/uncompressed formats,
- Generation of mipmaps,
- Signed Distance Field (SDF) and Multi-channel SDF (MSDF) rendering,
- HDR formats and exposure control.

The output is a binary representation optimized for fast runtime loading.

### Texture Viewer (`texturev`)

`texturev` is an interactive graphical tool built on bgfx that allows inspection of texture assets. It supports:

- Viewing standard 2D textures, cube maps, 3D textures, and texture arrays,
- HDR exposure adjustment,
- Channel masking (R, G, B, A),
- Different geometry representations (quad, cross, hexagon),
- Embedded viewer shaders specific to texture type.

Keyboard bindings expose user controls to navigate and modify the viewing experience.

#### Key Viewer Commands (from input binding definitions)

| Keys               | Action                            | Code Reference                    |
|--------------------|---------------------------------|---------------------------------|
| `1`                | Zoom fit / reset zoom to 1.0    | `s_bindingApp` [tools/texturev/texturev.cpp:156-179]() |
| `0`                | Reset all view parameters        | `s_resetCmd` [tools/texturev/texturev.cpp:145-152]()   |
| `+`/`-`            | Zoom in/out                     | `s_bindingApp` [tools/texturev/texturev.cpp:177-178]() |
| `R`, `G`, `B`, `A` | Toggle red/green/blue/alpha channels | `s_bindingApp` [tools/texturev/texturev.cpp:186-189]() |
| `Space`            | Toggle geometry shape (Quad/Cross/Hex) | `s_bindingView` [tools/texturev/texturev.cpp:215-216]()|

For complete details, see [Texture Tools](#4.2).

Sources: [tools/texturev/texturev.cpp:53-218]()

---

## Geometry Tools (`geometryc`, `geometryv`)

The geometry toolset provides conversion and inspection for 3D model data.

### Geometry Compiler (`geometryc`)

- Imports 3D model formats such as OBJ and glTF,
- Converts and optimizes geometry for bgfx consumption,
- Implements vertex cache optimization using `meshoptimizer`,
- Supports vertex fetch optimization and vertex/index buffer compression,
- Can convert coordinate system conventions using user-specified mappings (e.g., right-handed/up-y, left-handed/up-z),
- Outputs a chunked binary mesh format for runtime loading.

##### Optimization Functions Excerpts

- Reorder indices for vertex cache saving with `meshopt_optimizeVertexCache`.  
- Optimize vertex fetch order with `meshopt_optimizeVertexFetch`.  
- Compression of vertex and index buffers using `meshopt_encodeVertexBuffer` and `meshopt_encodeIndexBuffer`.

##### Binary Geometry Chunk Types

| Chunk Name         | FourCC Code    | Purpose                     |
|--------------------|---------------|-----------------------------|
| Vertex Buffer      | `'VB  '`      | Raw vertex data             |
| Compressed VB      | `'VBC '`      | Compressed vertex buffer    |
| Index Buffer       | `'IB  '`      | Raw index data              |
| Compressed IB      | `'IBC '`      | Compressed index data       |
| Primitive          | `'PRI '`      | Primitive mesh/group header |

Coordinate system conversion and handedness are handled by mappings like `"lh-up+y"`, `"rh-up+z"`, etc.

### Geometry Viewer (`geometryv`)

Displays compiled binary geometry files interactively, allowing inspection of mesh groups, vertex layouts, and topology.

For full technical coverage, see [Geometry Tools](#4.3).

Sources: [tools/geometryc/geometryc.cpp:133-139](), [tools/geometryc/geometryc.cpp:154-158](), [tools/geometryc/geometryc.cpp:160-232]()

---

## Integration into Build System and Loading Assets

### Building Tools

These tools are built along with the bgfx library when the tools project is enabled during GENie project generation. The build system compiles `shaderc`, `texturec`, and `geometryc` executables for your platform and configuration.

```mermaid
flowchart TD
    GENie["GENie Build System\n(scripts and configuration)"] --> ProjectGen["Project Generation"]
    ProjectGen --> Compile["Compiler / Build System\n(MSVC / Make / Ninja)"]

    Compile --> ShaderCBin["shaderc executable"]
    Compile --> TextureCBin["texturec executable"]
    Compile --> GeometryCBin["geometryc executable"]
```

Sources: [makefile:27-51](), [tools/shaderc/shaderc.cpp:6-11]()

### Loading Compiled Assets at Runtime

Utility functions found in the `examples/common/bgfx_utils.cpp` provide examples of loading compiled binary assets:

- **Shaders**: The utility function `loadShader()` loads binary shader files and creates `bgfx::ShaderHandle`s according to the current renderer backend. It looks in platform-specific subfolders like `shaders/dxbc` or `shaders/spirv`.  
- **Programs**: `loadProgram()` loads paired vertex and fragment shaders to create a `bgfx::ProgramHandle`.  
- **Textures**: `loadTexture()` parses image data and creates the appropriate `bgfx::TextureHandle`, including support for cube maps and 3D textures.

```cpp
// Loads shader from platform-specific folder and creates shader handle.
bgfx::ShaderHandle loadShader(const bx::StringView& _name);

// Loads vertex and fragment shaders and creates program.
bgfx::ProgramHandle loadProgram(const bx::StringView& _vsName, const bx::StringView& _fsName);

// Loads a texture file and creates texture handle.
bgfx::TextureHandle loadTexture(bx::FileReaderI* _reader, const bx::FilePath& _filePath, uint64_t _flags, uint8_t _skip, bgfx::TextureInfo* _info, bimg::Orientation::Enum* _orientation, bx::Error* _err);
```

These helper APIs simplify asset management by abstracting file loading and format detection.

Sources: [examples/common/bgfx_utils.cpp:99-248]()

---

# Summary

The bgfx tools provide a comprehensive pipeline for shader, texture, and geometry processing:

- `shaderc` compiles cross-platform shaders to backend-specific binaries.
- `texturec` compiles images to GPU-ready textures; `texturev` lets you preview these textures.
- `geometryc` compiles and optimizes 3D model data; `geometryv` provides a viewer for compiled meshes.

They are integrated into the build system by GENie and have corresponding utility loading code in examples for runtime use.

You can explore these tools in more depth on their dedicated child pages:

- [Shader Compiler (shaderc)](#4.1)
- [Texture Tools](#4.2)
- [Geometry Tools](#4.3)

Sources:  
[tools/shaderc/shaderc.cpp]()  
[tools/shaderc/shaderc_hlsl.cpp]()  
[tools/shaderc/shaderc_glsl.cpp]()  
[tools/shaderc/shaderc_spirv.cpp]()  
[tools/shaderc/shaderc_metal.cpp]()  
[tools/texturev/texturev.cpp]()  
[tools/geometryc/geometryc.cpp]()  
[examples/common/bgfx_utils.cpp]()  
[makefile]()

---

