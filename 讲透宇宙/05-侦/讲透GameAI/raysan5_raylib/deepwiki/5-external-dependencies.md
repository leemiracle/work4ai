<!-- source: DeepWiki mcp.deepwiki.com · repo raysan5/raylib · page 5 External Dependencies · fetched 2026-11-12 -->

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/textures/textures_image_generation.c
- src/external/cgltf.h
- src/external/dr_flac.h
- src/external/dr_mp3.h
- src/external/dr_wav.h
- src/external/miniaudio.h
- src/external/stb_image.h
- src/external/stb_image_write.h
- src/external/stb_perlin.h
- src/external/stb_rect_pack.h
- src/external/stb_truetype.h
- src/external/stb_vorbis.c

</details>



This page documents the third-party libraries that raylib incorporates and their organization within the codebase. Raylib follows a distinctive design philosophy of bundling all required dependencies within the library itself, eliminating the need for users to separately install or manage external libraries.

## Philosophy and Approach

Raylib's approach to dependencies is guided by the following principles:

- **Self-contained**: All dependencies are included within raylib itself.
- **Minimal overhead**: Dependencies are primarily single-header C libraries to maintain raylib's lightweight nature.
- **Transparency**: Users can see exactly which libraries are used and how they're integrated in `src/external/`.
- **Configurability**: Most dependencies can be enabled/disabled through configuration flags in `config.h`.

The library separates dependencies into categories based on functionality: audio, images/textures, models, and utility.

Sources: [src/raylib.h:29-58]()

## Bundled Library Overview

All dependencies are physically located in `src/external/`. The table below lists the primary libraries, their purpose, and their licenses.

| File | Used By | Purpose | License |
|------|---------|---------|---------|
| `miniaudio.h` | `raudio.c` | Audio device backend + high-level engine | Public domain / MIT-0 |
| `dr_wav.h` | `raudio.c` | WAV decoding | Public domain / MIT-0 |
| `dr_flac.h` | `raudio.c` | FLAC decoding | Public domain / MIT-0 |
| `dr_mp3.h` | `raudio.c` | MP3 decoding | Public domain / MIT-0 |
| `stb_vorbis.c` | `raudio.c` | Ogg Vorbis decoding | Public domain |
| `jar_xm.h` | `raudio.c` | XM tracker module playback | WTFPL |
| `jar_mod.h` | `raudio.c` | MOD tracker module playback | WTFPL |
| `qoa.h` | `raudio.c` | QOA lossy audio codec | MIT |
| `stb_image.h` | `rtextures.c` | Image loading (PNG, JPEG, BMP, TGA, …) | Public domain |
| `stb_image_write.h` | `rtextures.c` | Image writing (PNG, BMP, TGA, JPEG) | Public domain |
| `stb_image_resize2.h` | `rtextures.c` | Image resampling | Public domain |
| `stb_perlin.h` | `rtextures.c` | Perlin noise generation | Public domain |
| `rltexgpu.h` | `rtextures.c` | GPU-compressed textures | zlib/libpng |
| `stb_truetype.h` | `rtext.c` | TrueType/OpenType font rasterization | Public domain |
| `stb_rect_pack.h` | `rtext.c` | Rectangle bin-packing for font atlases | Public domain |
| `cgltf.h` | `rmodels.c` | glTF 2.0 parsing | MIT |
| `tinyobj_loader_c.h` | `rmodels.c` | Wavefront OBJ / MTL parsing | MIT |
| `sinfl.h` | `rcore.c` | Deflate (RFC 1951) decompression | MIT / Public domain |
| `sdefl.h` | `rcore.c` | Deflate (RFC 1951) compression | MIT / Public domain |
| `rprand.h` | `rcore.c` | Pseudo-random number generation | MIT |

### Mapping from Libraries to Modules

The diagram below maps each `src/external/` file to its consuming raylib module:

```mermaid
flowchart LR
    subgraph "src/external/ - Audio"
        miniaudio["miniaudio.h"]
        dr_wav["dr_wav.h"]
        dr_flac["dr_flac.h"]
        dr_mp3["dr_mp3.h"]
        stb_vorbis["stb_vorbis.c"]
        jar_xm["jar_xm.h"]
        jar_mod["jar_mod.h"]
        qoa["qoa.h"]
    end

    subgraph "src/external/ - Image/Font"
        stb_image["stb_image.h"]
        stb_image_write["stb_image_write.h"]
        stb_image_resize2["stb_image_resize2.h"]
        stb_perlin["stb_perlin.h"]
        rltexgpu["rltexgpu.h"]
        stb_truetype["stb_truetype.h"]
        stb_rect_pack["stb_rect_pack.h"]
    end

    subgraph "src/external/ - Model"
        cgltf["cgltf.h"]
        tinyobj["tinyobj_loader_c.h"]
    end

    subgraph "src/external/ - Utility"
        sinfl["sinfl.h"]
        sdefl["sdefl.h"]
        rprand["rprand.h"]
    end

    raudio["src/raudio.c"]
    rtextures["src/rtextures.c"]
    rtext["src/rtext.c"]
    rmodels["src/rmodels.c"]
    rcore["src/rcore.c"]

    miniaudio & dr_wav & dr_flac & dr_mp3 & stb_vorbis & jar_xm & jar_mod & qoa --> raudio
    stb_image & stb_image_write & stb_image_resize2 & stb_perlin & rltexgpu --> rtextures
    stb_truetype & stb_rect_pack --> rtext
    cgltf & tinyobj --> rmodels
    sinfl & sdefl & rprand --> rcore
```

Sources: [src/external/miniaudio.h:1-10](), [src/external/dr_wav.h:1-10](), [src/external/dr_flac.h:1-10](), [src/external/dr_mp3.h:1-10](), [src/external/stb_vorbis.c:1-10](), [src/external/jar_xm.h:1-15](), [src/external/jar_mod.h:1-15](), [src/external/qoa.h:1-10](), [src/external/stb_image.h:1-10](), [src/external/stb_image_write.h:1-10](), [src/external/stb_image_resize2.h:1-10](), [src/external/stb_perlin.h:1-10](), [src/external/stb_truetype.h:1-10](), [src/external/stb_rect_pack.h:1-10](), [src/external/cgltf.h:1-10](), [src/external/tinyobj_loader_c.h:1-10]()

## Sub-Topic Detail Pages

Raylib's dependencies are grouped by functional area. For deep technical details on each group, refer to the following child pages:

- **[Audio Libraries](#5.1)** — Detail the bundled audio dependencies: `miniaudio`, `dr_wav`/`dr_flac`/`dr_mp3`, `stb_vorbis`, `jar_xm`, `jar_mod`, `qoa`/`qoaplay`.
- **[Image and Model Libraries](#5.2)** — Detail the bundled image/model dependencies: `stb_image`, `stb_image_write`, `stb_image_resize2`, `stb_truetype`, `stb_rect_pack`, `rltexgpu.h`, `cgltf`, `tinyobj_loader_c`, `vox_loader`, `m3d.h`, `par_shapes`, `qoi.h`.
- **[Windowing Libraries](#5.3)** — Document GLFW (bundled as `rglfw.c` with full source in `src/external/glfw/`) and RGFW, including Wayland/X11/Cocoa/Win32 support and the interface each presents to `rcore`.
- **[Compression and Misc Libraries](#5.4)** — Document `sinfl`/`sdefl`, `rprand`, `stb_perlin`, `glad`/`glad_gles2`, `dirent.h`, `win32_clipboard.h`, and `fix_win32_compatibility.h`.

## Dependency Integration Mechanism

All libraries in `src/external/` follow a standard three-step pattern when consumed by a raylib module:

1. **Feature gate**: The inclusion is wrapped in a `#if defined(SUPPORT_FILEFORMAT_*)` block driven by `config.h`.
2. **Memory redirection**: The library's allocator macros are redefined to raylib's internal macros (e.g., `RL_MALLOC`) before inclusion.
3. **Implementation trigger**: A specific `LIBRARY_IMPLEMENTATION` macro is defined immediately before the `#include` to compile function bodies.

### Memory Redirection Flow

Raylib ensures all third-party libraries use its memory management layer by mapping their specific allocator macros to raylib's internal `RL_MALLOC`, `RL_FREE`, etc.

```mermaid
flowchart LR
    subgraph "Dependency Allocator Macros"
        STBI_MALLOC["STBI_MALLOC"]
        DRWAV_MALLOC["DRWAV_MALLOC"]
        CGLTF_MALLOC["CGLTF_MALLOC"]
        TINYOBJ_MALLOC["TINYOBJ_MALLOC"]
        JARXM_MALLOC["JARXM_MALLOC"]
    end

    subgraph "Raylib Memory Layer"
        RL_MALLOC["RL_MALLOC"]
        RL_FREE["RL_FREE"]
    end

    subgraph "C Standard Library"
        malloc_fn["malloc / free"]
    end

    STBI_MALLOC & DRWAV_MALLOC & CGLTF_MALLOC & TINYOBJ_MALLOC & JARXM_MALLOC --> RL_MALLOC
    RL_MALLOC --> malloc_fn
```

Sources: [src/external/stb_image.h:16-17](), [src/external/tinyobj_loader_c.h:115-130](), [src/external/jar_xm.h:66-71](), [src/external/jar_mod.h:85-90](), [src/external/dr_wav.h:190-220]()

### Single-Header Inclusion Pattern

The standard way a dependency is included in a `.c` file:

```c
// Example: Including stb_image in rtextures.c
#define STBI_MALLOC RL_MALLOC
#define STBI_FREE RL_FREE
#define STB_IMAGE_IMPLEMENTATION
#include "external/stb_image.h"
```

Sources: [src/external/stb_image.h:5-13](), [src/external/dr_wav.h:13-18](), [src/external/jar_xm.h:27-30](), [src/external/cgltf.h:10-15]()

## Runtime Interaction

The diagram below shows the call paths from public API functions down to specific library functions at runtime:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant rtextures as "rtextures.c"
    participant raudio as "raudio.c"
    participant stbi as "stb_image.h"
    participant ma as "miniaudio.h"

    App->>rtextures: "LoadImage(fileName)"
    rtextures->>stbi: "stbi_load(fileName, ...)"
    stbi-->>rtextures: "unsigned char* pixels"
    rtextures-->>App: "Image struct"

    App->>raudio: "InitAudioDevice()"
    raudio->>ma: "ma_device_init(...)"
    ma-->>raudio: "MA_SUCCESS"
    raudio-->>App: "void"
```

Sources: [src/external/stb_image.h:140-147](), [src/external/miniaudio.h:59-88](), [src/external/dr_wav.h:23-34](), [src/external/jar_xm.h:40-50]()

---

