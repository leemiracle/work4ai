<!-- source: DeepWiki mcp.deepwiki.com · repo seedds/nxnative · extra page Vulkan and OpenGL Guest Backends · fetched 2026-11-16 -->

# Vulkan and OpenGL Guest Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/gfx/gl/hle_gl.m](dm/gfx/gl/hle_gl.m)
- [dm/gfx/nvn/nvn_hmap.h](dm/gfx/nvn/nvn_hmap.h)
- [dm/gfx/tests/t_gl_imports.m](dm/gfx/tests/t_gl_imports.m)
- [dm/gfx/tests/t_stencil_view.m](dm/gfx/tests/t_stencil_view.m)
- [dm/gfx/tests/t_view_levels.m](dm/gfx/tests/t_view_levels.m)
- [dm/gfx/tests/t_view_swizzle.m](dm/gfx/tests/t_view_swizzle.m)
- [dm/gfx/tests/t_vk_desc.m](dm/gfx/tests/t_vk_desc.m)
- [dm/gfx/tests/t_vk_dontcare.m](dm/gfx/tests/t_vk_dontcare.m)
- [dm/gfx/tests/test_dmsh_wrapv.py](dm/gfx/tests/test_dmsh_wrapv.py)
- [dm/gfx/tools/gl_shaders.py](dm/gfx/tools/gl_shaders.py)
- [dm/gfx/tools/vk_shaders.py](dm/gfx/tools/vk_shaders.py)
- [dm/gfx/vk/hle_vk.m](dm/gfx/vk/hle_vk.m)
- [dm/ios/tools/ios_metal.py](dm/ios/tools/ios_metal.py)
- [dm/tools/tests/test_shader_pch.py](dm/tools/tests/test_shader_pch.py)

</details>



## Purpose and Scope
While the majority of high-performance Nintendo Switch titles target the NVN graphics API (mapped to Metal 4 via the host runtime), certain games utilize standard cross-platform graphics APIs such as Vulkan, OpenGL, or EGL. The `nxnative` runtime provides a dedicated translation and hosting layer located under `dm/gfx/vk/` and `dm/gfx/gl/` to support non-NVN guest modules. This page documents the architecture of `dm/gfx/vk/hle_vk.m` and `dm/gfx/gl/hle_gl.m`, the parsing pipelines for Vulkan and OpenGL shaders (`vk_shaders.py` and `gl_shaders.py`), the handling of binary GLSLC compiler containers, and how graphics API selection flows through the build configuration system.

---

## 1. Vulkan and EGL Translation Layer (`hle_vk.m`)

Non-NVN titles link against standard Khronos loader symbols provided by the NintendoSDK. The host intercepts these dynamic imports at runtime via `dm/gfx/vk/hle_vk.m` and `nso_syms.py` [dm/gfx/vk/hle_vk.m:1-3](). 

The symbol hooking mechanism scans host definition files and maps guest Vulkan/EGL function pointers to host-implemented wrappers. Functions such as `vkCreateInstance` and `eglGetProcAddress` are detected in guest NSOs using dynamic symbol tables parsed by `dm/tools/nso_syms.py`.

To handle thread stack constraints when calling into Metal from guest threads, `hle_vk.m` defines macro helpers like `VK` for standard wrappers and `VKB` for functions that transition onto the host's large stack (`_dm_bigstack_enter`) [dm/gfx/vk/hle_vk.m:40-53]().

```mermaid
graph TD
    subgraph Guest["Guest NSO ExeFS"]
    guestSyms["nso_syms.py"] -->|Import Lookup| hostHooks["hle_ent swhle"]
    end
    subgraph Host["Host Runtime"]
    hostHooks -->|VKB / VK Macros| hleVk["dm/gfx/vk/hle_vk.m"]
    hleVk -->|Device & Queue Interception| mtlDevice["MTLDevice / mtl_device()"]
    end

    Sources["Sources: dm/tools/nso_syms.py:58-69, dm/gfx/vk/hle_vk.m:40-54"]
```

When a guest initializes Vulkan, `hle_vk.m` intercepts the driver entry points and bridges physical/logical device creation with the underlying Apple Silicon Metal device acquired through the host runtime (`dm/gfx/nvn/nvn_mtl.h`) [dm/gfx/vk/hle_vk.m:1-15](). Swapchain presentations are similarly piped into the Metal windowing infrastructure via registered extension textures (`mtl_ext_tex`) [dm/gfx/vk/hle_vk.m:1-14]().

Sources: `dm/tools/nso_syms.py:58-69`, `dm/gfx/nvn/nvn_mtl.h:48-52`, `dm/gfx/vk/hle_vk.m:1-54`

---

## 2. OpenGL and EGL Translation Layer (`hle_gl.m`)

Similarly, titles using OpenGL ES or desktop OpenGL through EGL (such as *Digimon Story Cyber Sleuth: Complete Edition* or *Balatro*) link via `dm/gfx/gl/hle_gl.m` [dm/gfx/gl/hle_gl.m:1-8](). EGL and GL functions are registered into the host symbol table (`swhle`) using `GL`, `GLB`, and `EGL` macros, which wrap calls onto the big-stack infrastructure where necessary [dm/gfx/gl/hle_gl.m:47-64]().

- **Context and Synchronization**: Manages a single active context model where GL commands are translated directly into Metal command buffers per frame, committed at `eglSwapBuffers` [dm/gfx/gl/hle_gl.m:8-10]().
- **State and Orientation**: Preserves GL coordinate orientation by flipping viewports, reversing winding orders, and applying lower-left origin settings (`mtl_set_origin_lower_left`) [dm/gfx/gl/hle_gl.m:10-13]().

Sources: `dm/gfx/gl/hle_gl.m:1-64`, `dm/gfx/tests/t_gl_imports.m:1-45`

---

## 3. Shader Processing Pipelines (`vk_shaders.py` and `gl_shaders.py`)

Titles using OpenGL or Vulkan embed shader text or compiled SPIR-V binaries within RomFS archives or dynamic modules (`main`). The host build and analysis framework uses `dm/gfx/tools/gl_shaders.py` and `vk_shaders.py` to discover, parse, and translate these assets into Metal-compatible libraries (`.metallib`) and symbol tables (`.tsv`).

- **OpenGL Path (`gl_shaders.py`)**: Scans RomFS archives, `.mvgl` packages, and embedded NSO strings for `#version` headers [dm/gfx/tools/gl_shaders.py:1-55](). It performs GLSL fixups and runs `glslang` combined with `spirv-cross` to produce MSL code [dm/gfx/tools/gl_shaders.py:70-110]().
- **Vulkan Path (`vk_shaders.py`)**: Extracts SPIR-V binary modules (identified by magic bytes `0x07230203`) from RomFS and cache directories, hashing the words to generate unique function keys (`vk_<key>`) [dm/gfx/tools/vk_shaders.py:1-88](). It remaps descriptor bindings and handles vertex-Y flipping (`--flip-vert-y`) to align Vulkan clip space with Metal [dm/gfx/tools/vk_shaders.py:1-15]().

```mermaid
graph TD
    romfsScan["RomFS / NSO Scan"] -->|File Extension Filter| checkType{"Shader Source Type?"}
    checkType -->|GLSL / .mvgl / .vert| glShader["gl_shaders.py"]
    checkType -->|SPIR-V Binary| vkShader["vk_shaders.py"]
    glShader -->|glslang & spirv-cross| transChain["MSL Generation"]
    vkShader -->|spirv-cross --reflect| transChain
    transChain --> mslOutput["Metallib & TSV Output"]

    Sources["Sources: dm/games/profile_guess.py:27-45, dm/gfx/tools/gl_shaders.py:1-70, dm/gfx/tools/vk_shaders.py:1-90"]
```

Sources: `dm/games/profile_guess.py:27-45`, `dm/gfx/tools/gl_shaders.py:1-110`, `dm/gfx/tools/vk_shaders.py:1-90`

---

## 4. GLSLC Containers

NintendoSDK tooling frequently compiles shaders using NVIDIA's GLSLC compiler into proprietary binary containers. These containers are recognized in the codebase by container header signatures and parsed via tools under `dm/gfx/tools/`.

During extraction and profiling (`profile_guess.py`), container scanners check for embedded GLSLC payloads:
- `shader_split.py` handles the unpacking of multi-shader binary blobs, separating vertex, fragment, and compute programs.
- The provisional profiler identifies GLSLC imports and shader block signatures within `main` or sub-SDK modules to determine whether a game requires specialized compiler translation passes.

Sources: `dm/games/profile_guess.py:27-29`, `dm/tools/profile_guess.py`

---

## 5. GFXAPI Selection Flow Through the Build

The selection of whether a game runs via NVN-on-Metal or through the Vulkan/OpenGL translation backends is data-driven, flowing from automated asset profiling down to the build configuration.

1. **Discovery (`profile_guess.py`)**: During NSP extraction and static survey, `facts_of()` scans dynamic symbols and markers. The presence of `vkCreateInstance` or `eglGetProcAddress` markers directs the provisional profile generator to flag non-NVN requirements.
2. **Configuration (`game.tsv`)**: The resolved backend parameters, memory limits, and shader profile requirements are written into `game.tsv`.
3. **Build Integration (`build_ipa_from_nsp.py`)**: The build script reads the profile configuration to determine which shader translation backends and host libraries (`hle_vk.m`, `hle_gl.m`, vs `nvn_mtl.m`) must be linked into the final application package or macOS bundle.

```mermaid
graph TD
    nspExtract["nx_extract / NSP Input"] --> factsOf["profile_guess.py:facts_of()"]
    factsOf --> markerScan{"MARKERS Scan"}
    markerScan -->|nvnBootstrapLoader| nvnFlow["NVN-on-Metal Backend"]
    markerScan -->|vkCreateInstance / egl| vkFlow["Vulkan/GL HLE Backend (hle_vk.m / hle_gl.m)"]
    nvnFlow --> gameTsv["game.tsv Configuration"]
    vkFlow --> gameTsv
    gameTsv --> buildScript["scripts/build_ipa_from_nsp.py"]
    buildScript --> finalBundle["Target Application Package"]

    Sources["Sources: dm/games/profile_guess.py:24-26, scripts/build_ipa_from_nsp.py, dm/gfx/vk/hle_vk.m"]
```

Sources: `dm/games/profile_guess.py:24-26`, `scripts/build_ipa_from_nsp.py`, `dm/gfx/vk/hle_vk.m`, `dm/gfx/gl/hle_gl.m`

---

