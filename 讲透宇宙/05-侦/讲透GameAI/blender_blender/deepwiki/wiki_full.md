# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- CMakeLists.txt
- build_files/build_environment/cmake/download.cmake
- build_files/cmake/macros.cmake
- build_files/cmake/platform/platform_apple.cmake
- build_files/cmake/platform/platform_unix.cmake
- build_files/cmake/platform/platform_win32.cmake
- build_files/cmake/testing.cmake
- intern/cycles/CMakeLists.txt
- intern/cycles/device/CMakeLists.txt
- intern/cycles/device/oneapi/device.cpp
- intern/cycles/kernel/device/cpu/CMakeLists.txt
- intern/cycles/kernel/device/cpu/kernel_arch_impl.h
- intern/cycles/kernel/device/gpu/parallel_active_index.h
- intern/cycles/kernel/device/gpu/parallel_sorted_index.h
- intern/cycles/kernel/device/metal/context_end.h
- intern/cycles/kernel/device/oneapi/CMakeLists.txt
- intern/cycles/kernel/device/oneapi/context_begin.h
- intern/cycles/kernel/device/oneapi/context_end.h
- intern/cycles/kernel/image.h
- intern/cycles/kernel/util/image.h
- intern/ghost/intern/GHOST_ContextSDL.cc
- intern/ghost/intern/GHOST_ContextWGL.cc
- intern/ghost/intern/GHOST_ContextWGL.hh
- intern/ghost/intern/GHOST_SystemHeadless.hh
- intern/ghost/intern/GHOST_SystemSDL.cc
- intern/ghost/intern/GHOST_SystemWin32.cc
- intern/ghost/intern/GHOST_SystemX11.cc
- intern/ghost/intern/GHOST_WindowSDL.cc
- intern/ghost/intern/GHOST_WindowWin32.cc
- intern/ghost/intern/GHOST_WindowWin32.hh
- intern/ghost/intern/GHOST_WindowX11.cc
- intern/ghost/intern/GHOST_WindowX11.hh
- intern/opensubdiv/CMakeLists.txt
- release/bin/blender-launcher
- release/datafiles/splash.png
- release/datafiles/userdef/userdef_default_theme.c
- release/freedesktop/snap/blender-wrapper
- scripts/presets/interface_theme/Blender_Light.xml
- scripts/startup/bl_ui/properties_collection.py
- scripts/startup/bl_ui/space_userpref.py
- source/blender/blenkernel/BKE_blender_version.h
- source/blender/blenkernel/BKE_global.hh
- source/blender/blenloader/intern/versioning_500.cc
- source/blender/blenloader/intern/versioning_userdef.cc
- source/blender/editors/include/UI_resources.hh
- source/blender/editors/interface/resources.cc
- source/blender/editors/interface/templates/interface_template_operator_property.cc
- source/blender/editors/space_clip/clip_dopesheet_draw.cc
- source/blender/gpu/GPU_context.hh
- source/blender/gpu/intern/gpu_context.cc
- source/blender/gpu/intern/gpu_context_private.hh
- source/blender/gpu/opengl/gl_context.cc
- source/blender/gpu/opengl/gl_framebuffer.cc
- source/blender/gpu/opengl/gl_framebuffer.hh
- source/blender/makesdna/DNA_theme_types.h
- source/blender/makesdna/DNA_userdef_types.h
- source/blender/makesrna/intern/rna_userdef.cc
- source/blender/python/intern/CMakeLists.txt
- source/creator/CMakeLists.txt
- source/creator/creator.cc
- source/creator/creator_args.cc
- source/creator/creator_intern.h
- source/creator/creator_signals.cc
- tests/CMakeLists.txt
- tests/python/modules/test_utils.py

</details>



## Introduction

Blender is a 3D content creation application built on a multi-layered architecture that separates data structures (DNA), data manipulation (BKE/Kernel), user interface (Editors/UI), and platform abstraction (GHOST/Window Manager). This page provides a roadmap to understanding how these layers interact, with concrete references to key classes and files.

## Wiki Structure

This wiki documents Blender's major subsystems in hierarchical order:

| Page | Subsystem | Key Components |
|---|---|---|
| [Node System](#2) | **Node System** | `bNodeTree`, `bNode`, `bNodeSocket`, node evaluation engines |
| [Node Tree Core and Versioning](#2.1) | Node Tree Core | `bNodeTreeRuntime`, update propagation, versioning |
| [Node Editor and Execution](#2.2) | Node Editor & Execution | `SpaceNode`, lazy function graphs, compositor jobs |
| [User Interface Framework](#3) | **User Interface** | `ui::Block`, `ui::Button`, layout system, event handling |
| [Layout and Event Handling](#3.1) | Layout & Events | `ui::Layout`, `HandleButtonData`, button state machine |
| [GHOST and Window Management](#3.2) | GHOST & Window Mgmt | `GHOST_ISystem`, `wmWindow`, `wmEvent` processing |
| [Screen and Area Management](#3.3) | Screen & Areas | `bScreen`, `ScrArea`, `ARegion`, workspace management |
| [User Preferences and Themes](#3.4) | Preferences & Themes | `UserDef`, `bTheme`, RNA exposure |
| [Input and Tool System](#4) | **Input & Tools** | Keymaps, tool system, brush management |
| [Painting and Sculpting](#5) | **Painting & Sculpting** | Brush engines, stroke processing, PBVH |
| [GPU Rendering Pipeline](#6) | **GPU Pipeline** | GPU abstraction, Vulkan/Metal/OpenGL backends |
| [Shader Preprocessing System](#6.2) | Shader Preprocessing | BSL→GLSL/MSL, `shader_tool`, dependency system |
| [File Management](#7) | **File Management** | `.blend` format, serialization, versioning |
| [Development Infrastructure](#8) | **Development Infra** | Build system, testing framework |
| [Rendering Engines](#9) | **Rendering** | Cycles, EEVEE, Compositor |
| [Animation and Rigging](#10) | **Animation** | Dependency Graph (`DEG`), F-Curves, Actions |
| [Geometry and Mesh Systems](#11) | **Geometry** | `Mesh`, `BMesh`, Attributes, Grease Pencil |

## Architectural Layers

Blender's codebase is organized into distinct layers, each with specific responsibilities.

### System Architecture Overview

Title: Blender Subsystem Interaction
```mermaid
graph TB
    subgraph "Python_Layer" ["Python Layer (scripts/)"]
        node_add_menu_geometry["node_add_menu_geometry.py<br/>NODE_MT_gn_attribute_base"]
        node_add_menu_compositor["node_add_menu_compositor.py<br/>NODE_MT_compositor_node_input_base"]
        user_pref_ui["space_userpref.py<br/>USERPREF_HT_header"]
    end
    
    subgraph "RNA_Bridge" ["RNA Bridge (makesrna/)"]
        rna_nodetree["rna_nodetree.cc<br/>rna_enum_node_socket_data_type_items"]
        rna_userdef["rna_userdef.cc<br/>rna_enum_preference_section_items"]
    end
    
    subgraph "Kernel_Layer" ["Kernel (blenkernel/)"]
        node_cc["node.cc<br/>node_copy_with_mapping()<br/>ntree_init_data()"]
        bke_version["BKE_blender_version.h<br/>BKE_blender_version_string()"]
    end
    
    subgraph "DNA_Layer" ["DNA (makesdna/)"]
        DNA_node["DNA_node_types.h<br/>bNodeTree<br/>bNode<br/>bNodeSocket"]
        DNA_userdef["DNA_userdef_types.h<br/>UserDef<br/>eUserPref_Flag"]
    end
    
    subgraph "Window_Manager" ["Window Manager (windowmanager/)"]
        wm_header["space_node.py<br/>NODE_HT_header"]
    end
    
    node_add_menu_geometry --> rna_nodetree
    node_add_menu_compositor --> rna_nodetree
    rna_nodetree --> node_cc
    node_cc --> DNA_node
    wm_header --> rna_nodetree
    user_pref_ui --> rna_userdef
    rna_userdef --> DNA_userdef
```

**Sources:** [source/blender/makesrna/intern/rna_userdef.cc:44-82](), [source/blender/makesdna/DNA_userdef_types.h:32-64](), [scripts/startup/bl_ui/space_userpref.py:23-43](), [source/blender/blenkernel/BKE_blender_version.h:46-46]()

### Layer Responsibilities

| Layer | Location | Key Types | Responsibility |
|---|---|---|---|
| **DNA** | `makesdna/` | `bNodeTree`, `bNode`, `Scene`, `Mesh`, `UserDef` | Serializable C structs, `.blend` file format |
| **Kernel (BKE)** | `blenkernel/` | `bke::bNodeTreeType`, `Main`, `Global` | Core data operations, business logic |
| **RNA** | `makesrna/` | `PointerRNA`, `PropertyRNA` | Python↔C++ bridge, introspection |
| **Editors** | `editors/` | `SpaceType`, `ARegion`, `ui::Block` | User interaction, drawing, event handling |
| **Window Manager** | `windowmanager/` | `wmWindowManager`, `wmOperator` | Top-level event dispatch, operator execution |
| **GPU** | `gpu/` | `GPUBackend`, `GPUShader` | Rendering abstraction, shader compilation |
| **Python** | `scripts/` | `bpy.types.Header`, `bpy.types.Menu` | UI layout definitions, user-facing operators |

**Sources:** [source/blender/makesdna/DNA_userdef_types.h:32-64](), [source/blender/makesrna/intern/rna_userdef.cc:44-82](), [scripts/startup/bl_ui/space_userpref.py:60-66]()

### DNA Layer: Serializable Data Structures

DNA defines all persistent data structures in `makesdna/DNA_*_types.h`. These are pure C structs that can be serialized to `.blend` files.

**Critical DNA Types:**

| DNA Type | File | Purpose | Key Members |
|---|---|---|---|
| `bNodeTree` | `DNA_node_types.h` | Node graph container | `nodes: ListBase`, `links: ListBase` |
| `bNode` | `DNA_node_types.h` | Individual node | `identifier: int32_t`, `inputs/outputs: ListBase` |
| `UserDef` | `DNA_userdef_types.h` | User Preferences | `flag: int`, `uiflag: uint32_t`, `themes: ListBase` |

**Sources:** [source/blender/makesdna/DNA_userdef_types.h:32-64]()

### Kernel Layer: Data Operations (BKE)

The kernel in `blenkernel/` provides the core API for manipulating Blender data. All functions are typically prefixed with `BKE_`.

**Key Kernel Functions:**

```cpp
// Node operations (source/blender/blenkernel/intern/node.cc)
bNode *node_copy_with_mapping(bNodeTree *ntree_dst, const bNode *src_node, 
                               int flag, const char *name, const char *identifier,
                               Map<const bNodeSocket *, bNodeSocket *> &socket_map);

static void ntree_init_data(ID *id);
```

### RNA Bridge: Python ↔ C++ Interface

RNA exposes C++ data to Python via `PointerRNA` and `PropertyRNA`. Each DNA struct gets an RNA definition with properties and methods.

Title: RNA Property and Enum Mapping
```mermaid
graph LR
    subgraph "Python_Entity_Space" ["Python Space"]
        bpy_type["bpy.types.NodeSocket<br/>.type"]
        bpy_pref["bpy.context.preferences<br/>.active_section"]
    end
    
    subgraph "RNA_Entity_Space" ["RNA Space (makesrna/)"]
        rna_enum_socket["rna_enum_node_socket_data_type_items<br/>rna_nodetree.cc:49"]
        rna_enum_pref["rna_enum_preference_section_items<br/>rna_userdef.cc:44"]
    end
    
    subgraph "DNA_Entity_Space" ["DNA Space (makesdna/)"]
        dna_enum_socket["eNodeSocketDatatype<br/>DNA_node_types.h:86"]
        dna_pref["eUserPref_Section<br/>DNA_userdef_enums.h"]
    end
    
    bpy_type --> rna_enum_socket
    rna_enum_socket --> dna_enum_socket
    bpy_pref --> rna_enum_pref
    rna_enum_pref --> dna_pref
```

**Key RNA Definitions:**

```cpp
// rna_userdef.cc:44-79
const EnumPropertyItem rna_enum_preference_section_items[] = {
    {USER_SECTION_INTERFACE, "INTERFACE", 0, "Interface", ""},
    {USER_SECTION_VIEWPORT, "VIEWPORT", 0, "Viewport", ""},
    {USER_SECTION_THEME, "THEMES", 0, "Themes", "Edit and save themes installed via Extensions"},
    {0, nullptr, 0, nullptr, nullptr},
};
```

**Sources:** [source/blender/makesrna/intern/rna_userdef.cc:44-82]()

## Core Data Patterns

### Runtime vs. Persistent Data Separation

DNA structs are serializable, while Runtime structs cache computed data that is not saved to disk.

| Subsystem | Persistent (DNA) | Runtime (C++) | File |
|---|---|---|---|
| **Node Tree** | `bNodeTree` | `bNodeTreeRuntime` | `DNA_node_types.h`, `node.cc` |
| **Node** | `bNode` | `bNodeRuntime` | `DNA_node_types.h`, `node.cc` |

**Runtime Data Initialization:**

```cpp
// source/blender/blenkernel/intern/node.cc:145-152
static void ntree_init_data(ID *id)
{
  bNodeTree *ntree = reinterpret_cast<bNodeTree *>(id);
  ntree->tree_interface.init_data();
  ntree->runtime = MEM_new<bNodeTreeRuntime>(__func__);
}
```

## Versioning and Compatibility

Blender maintains backward compatibility through a robust versioning system. Files written in newer versions contain a `BLENDER_FILE_VERSION` which is checked during loading.

**Version Constants:**

```cpp
// source/blender/blenkernel/BKE_blender_version.h:23-43
#define BLENDER_VERSION 504
#define BLENDER_VERSION_PATCH 0
#define BLENDER_VERSION_CYCLE alpha
#define BLENDER_VERSION_SUFFIX
#define BLENDER_FILE_VERSION BLENDER_VERSION
#define BLENDER_FILE_SUBVERSION 1
#define BLENDER_FILE_MIN_VERSION 405
#define BLENDER_FILE_MIN_SUBVERSION 85
```

**Versioning Logic:**
Versioning functions in `blenloader/intern/versioning_*.cc` migrate old data structures to the current format. For example, `version_system_idprops_nodes_generate` handles the migration of node properties to a split system/user property model [source/blender/blenloader/intern/versioning_500.cc:152-163](). The `do_versions_theme` function in `versioning_userdef.cc` demonstrates how themes are updated across different Blender versions [source/blender/blenloader/intern/versioning_userdef.cc:71-206]().

```cpp
// source/blender/blenloader/intern/versioning_500.cc:152-163
void version_system_idprops_nodes_generate(Main *bmain)
{
  FOREACH_NODETREE_BEGIN (bmain, node_tree, id_owner) {
    for (bNode &node : node_tree->nodes) {
      idprops_process(node.prop, &node.system_properties);
    }
  }
  FOREACH_NODETREE_END;
}
```

**Sources:** [source/blender/blenkernel/BKE_blender_version.h:23-43](), [source/blender/blenloader/intern/versioning_500.cc:152-163](), [source/blender/blenloader/intern/versioning_userdef.cc:71-206]()

## GPU and Shader Pipeline

Blender's GPU module provides an abstraction over Vulkan, OpenGL, and Metal. Shaders are preprocessed at build-time or run-time. User preferences allow selecting the GPU backend via `rna_enum_preference_gpu_backend_items` [source/blender/makesrna/intern/rna_userdef.cc:207-212](). The `eUserPref_GPUBackendType` enum defines the available backends [source/blender/makesdna/DNA_userdef_types.h:207-218]().

**Shader Preprocessing:**
The `shader_tool` is a build-time utility used for preprocessing shaders, converting Blender Shading Language (BSL) or GLSL snippets into target backend code.

**Sources:** [source/blender/makesdna/DNA_userdef_types.h:207-218]()

## Build System

Blender uses CMake for its build configuration, supporting multiple platforms and optional features. It enforces out-of-source builds to prevent source tree pollution [CMakeLists.txt:11-27]().

**Core Build Logic:**

```cmake
# CMakeLists.txt:74-76
project(Blender)
enable_testing()
```

The build system includes checks for minimum compiler versions (GCC 14.0+, Clang 17.0+, MSVC 2019) [CMakeLists.txt:103-138]() and verifies Git LFS checkouts for critical binary assets like `startup.blend` [CMakeLists.txt:89-95](). Platform-specific configurations are handled in files like `build_files/cmake/platform/platform_win32.cmake` [build_files/cmake/platform/platform_win32.cmake:1-4](), `build_files/cmake/platform/platform_unix.cmake` and `build_files/cmake/platform/platform_apple.cmake`.

**Sources:** [CMakeLists.txt:11-27](), [CMakeLists.txt:74-76](), [CMakeLists.txt:89-95](), [CMakeLists.txt:103-138](), [build_files/cmake/macros.cmake:9-20](), [build_files/cmake/platform/platform_win32.cmake:1-4]()

---

# Page: Source Tree Layout and Dependencies

# Source Tree Layout and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitea/CODEOWNERS
- CMakeLists.txt
- build_files/build_environment/cmake/jolt.cmake
- build_files/build_environment/cmake/ktx.cmake
- build_files/build_environment/cmake/versions.cmake
- build_files/build_environment/patches/jolt_debug_asset.diff
- build_files/cmake/macros.cmake
- build_files/cmake/platform/platform_apple.cmake
- build_files/cmake/platform/platform_unix.cmake
- build_files/cmake/platform/platform_win32.cmake
- build_files/cmake/testing.cmake
- intern/cycles/CMakeLists.txt
- intern/cycles/device/CMakeLists.txt
- intern/cycles/kernel/device/cpu/CMakeLists.txt
- intern/cycles/kernel/device/cpu/kernel_arch_impl.h
- intern/cycles/kernel/device/gpu/parallel_active_index.h
- intern/cycles/kernel/device/gpu/parallel_sorted_index.h
- intern/cycles/kernel/device/metal/context_end.h
- intern/cycles/kernel/device/oneapi/CMakeLists.txt
- intern/cycles/kernel/device/oneapi/context_begin.h
- intern/cycles/kernel/device/oneapi/context_end.h
- intern/cycles/kernel/image.h
- intern/cycles/kernel/util/image.h
- intern/draco_bridge/CMakeLists.txt
- intern/meshoptimizer_bridge/CMakeLists.txt
- intern/meshoptimizer_bridge/intern/common.cpp
- intern/meshoptimizer_bridge/intern/common.h
- intern/meshoptimizer_bridge/intern/decoder.cpp
- intern/meshoptimizer_bridge/intern/decoder.h
- intern/meshoptimizer_bridge/intern/encoder.cpp
- intern/meshoptimizer_bridge/intern/encoder.h
- intern/opensubdiv/CMakeLists.txt
- scripts/addons_core/io_scene_gltf2/blender/imp/draco_compression_extension.py
- scripts/addons_core/io_scene_gltf2/io/com/library.py
- scripts/addons_core/io_scene_gltf2/io/exp/draco.py
- source/blender/python/intern/CMakeLists.txt
- source/creator/CMakeLists.txt
- source/creator/creator_intern.h
- source/creator/creator_signals.cc
- tests/CMakeLists.txt
- tests/python/modules/test_utils.py

</details>



This document details the layout of the Blender source repository and provides an in-depth overview of how the source directories correspond to Blender’s subsystems. It also covers the organization and role of third-party libraries bundled in the `extern/` and `intern/` directories, along with the usage of precompiled libraries in the `lib/` packages. This page serves as a foundational reference to understand where implementation components reside and how dependencies are integrated within Blender’s codebase.

---

## Repository Directory Mapping to Subsystems

The Blender source repository is organized into several top-level directories that together define the scope of Blender’s functionalities and infrastructure. Below is a mapping of these directories to Blender’s major subsystems:

| Directory             | Purpose / Key Subsystems                                      |
|-----------------------|-------------------------------------------------------------|
| `source/blender`      | Core Blender runtime: scene data management (`blenkernel`), editors, UI, animation, rendering integration, and Python API (RNA). Contains most of Blender’s internal libraries and tools. |
| `intern`              | Platform-independent internal libraries and third-party integrations maintained by Blender Foundation, such as Cycles rendering engine, Libmv for motion tracking, and Mantaflow. |
| `extern`              | Bundled external third-party libraries not maintained directly by Blender. Examples include math libraries, compression, or other dependencies needed by Blender components. |
| `scripts`             | Python scripts and add-ons for Blender’s UI, tools, and exporters/importers. The startup scripts and Blender’s embedded Python modules reside here. |
| `release`             | Files related to release packaging, icons, startup data files, and platform-specific release configurations. |
| `tests`               | Continuous integration and automated test scripts, including unit tests and functional tests for various Blender subsystems. |
| `tools`               | Developer utilities and helper tools, including scripts for maintenance, code checking, and build support. |
| `doc`                 | Documentation source files, including guides and reference material for Blender development and usage. |
| `locale`              | Localization resources: translation catalogs (`.po` files) and related infrastructure. |
| `assets`              | Asset files such as icons, brushes, materials, and presets, used by Blender’s UI and features at runtime. |

### Overview by Directory with Key Details

#### `source/blender`
This is the main source directory where Blender’s core subsystems are implemented, including:

- **Core Kernel (`blenkernel/`)**: Scene data management, Object handling, Collections, and Library management.
- **Editors**: The UI and various editors like the 3D View, Node Editor, Sequence Editor, Grease Pencil, etc.
- **Animation and Rigging**: Implementation of the animation system, actions, the dependency graph, and pose systems.
- **Rendering Interface**: Integration layer to internal renderers, including Cycles and EEVEE.
- **Python API (`python/` internal)**: Exposes Blender data structures and operators to Python (via RNA).
- **Operators and UI**: Tools, operators, keymaps, and user interface widget implementations.

#### `intern`
Home to internally maintained external libraries and Blender’s large subsystems built with external code, including:

- **Cycles Renderer (`cycles/`)**: Path-tracer and ray tracing engine's source code, device kernels, integrators, and shader evaluation.
- **Libmv (`libmv/`)**: Motion tracking library used for camera and object tracking features.
- **Mantaflow**: Fluid simulation backend (externally developed but internally integrated).
- **OpenSubdiv, Embree, OpenImageDenoise**, etc.: Larger third-party libraries maintained under the Blender Foundation’s control.

#### `extern`
This directory contains third-party dependencies bundled as source or prebuilt binaries, such as:

- Libraries for image decoding/encoding (JPEG, PNG),
- Compression libraries (Zlib, Brotli),
- Graphics-related utilities,
- Python dependencies required for scripting and extensions,
- Optional features such as Freetype, OpenJPEG, material libraries, and more.

These are typically included as external projects but are patched or adapted to Blender’s needs.

#### `scripts`
The directory contains:

- Core Python scripts for Blender’s startup and UI initialization.
- Add-ons and module code in Python.
- Startup files defining preset interfaces and tools.
- Modules for exporters and importers (e.g., USD, glTF).

#### `release`
Contains data relevant for build releases:

- Data files such as `startup.blend` which contain default scenes and configuration.
- Icons and platform-specific assets for installers.
- Release packaging instructions and scripts.

#### `tests`
Automated test suites for verifying Blender’s core and subsystem functionality, including:

- Unit tests (e.g., in C++ and Python),
- Render regression tests,
- Python add-on tests for scripting interface,
- UI functionality tests.

#### `tools`
Developer-focused utilities such as:

- Source code linting and validation tools,
- Maintenance scripts,
- IDE integration helpers,
- Synthetic data generation and debug tools.

#### `doc`
Documentation source material formatted for Sphinx and Doxygen, including:

- API documentation,
- Development guides,
- How-Tos for building and contributing to Blender.

#### `locale`
Translation files for internationalization, containing:

- PO catalogs for various languages,
- Translation handling infrastructure,
- Scripts for extracting and merging translations.

#### `assets`
Blender runtime asset files such as UI icons, brush files, material presets, and node assets. These enhance the default experience and provide shared resources.

---

## Third-Party Libraries in `extern/` and `intern/`

Blender bundles many third-party libraries for functionality ranging from image I/O, GUI support, to computational kernels. These are integrated either as source code that Blender builds or as precompiled libraries referenced in build scripts.

### Bundled Third-Party Libraries (`extern/`)
Typical examples include:

- **Image Formats**: libjpeg, libpng, OpenJPEG, and TinyEXR for image formats.
- **Compression**: zlib and Brotli libraries for compression/decompression.
- **OpenColorIO**: Color management system integration for advanced color profiles.
- **SDL**: Cross-platform multimedia library for input and windowing.
- **FFmpeg**: Handling video decoding and encoding pipelines.
- **Freetype/Harfbuzz/Fribidi**: Font rendering and text layout libraries.
- **OpenSubdiv**: Hierarchical subdivision surfaces optimized for GPU.

The libraries in `extern/` are typically maintained as submodules or vendor snapshots. Blender applies patches or custom build instructions as needed.

### Internally Managed Third-Party Code (`intern/`)
Some larger third-party projects or highly integrated libraries are placed in `intern/` but maintained by Blender contributors, e.g.:

- **Cycles Rendering Engine** (`intern/cycles/`): Maintains Cycles as a part of Blender's core with custom build management.
- **Libmv Motion Tracking** (`intern/libmv/`): Integrated for motion tracking functions.
- **OpenSubdiv Backends**, **Embree Integration**, **Meshoptimizer**, **Draco Compression**: These collate parts of external dependencies with Blender-specific modifications.

### Precompiled Library Packages (`lib/`)

The Blender build system supports using precompiled libraries, stored in `lib/` directories specific to each platform. This optimizes build time and ensures consistency with tested configurations.

- The precompiled libraries include builds for key dependencies such as OpenEXR, LLVM/Clang, OpenColorIO, MaterialX, and others.
- Platform-specific precompiled libs reside in paths like `lib/linux_x64`, `lib/macos_x64`, and `lib/windows_x64`.
- The build system auto-detects these directories and configures link paths accordingly when `WITH_LIBS_PRECOMPILED` is enabled. This is configured in platform CMake files like `platform_unix.cmake` and `platform_apple.cmake` and `platform_win32.cmake`.

```mermaid
%% Directory to Subsystems Mermaid Diagram
graph LR
  subgraph Source Tree
    SB[source/blender]
    INT[intern]
    EXT[extern]
    SCR[scripts]
    REL[release]
    TES[tests]
    TOOLS[tools]
    DOC[doc]
    LOC[locale]
    ASSETS[assets]
  end

  SB -->|Core runtime| BKE[blenkernel, editors, RNA, operators]
  SB -->|Python API| PY[python/intern]
  INT -->|Cycles Renderer| CYC[intern/cycles]
  INT -->|Libmv Motion Tracking| LMV[intern/libmv]
  INT -->|Other internal libs| OINT[intern/other libs]
  EXT -->|Third-party libraries| TPL[libraries: LibJPEG, OpenColorIO, OpenEXR...]
  SCR -->|Python scripts and add-ons| PS[modules, startup scripts]
  REL -->|Release assets| RA[startup.blend, icons...]
  TES -->|Tests| TS[unittests, render tests, python tests]
  TOOLS -->|Developer utilities| DEV[tools scripts]
  DOC -->|Docs| D[docs source]
  LOC -->|Localization| L[Translation catalog files]
  ASSETS -->|Runtime assets| AS[icons, brushes, materials]

  %% Show links between subsystems
  PY -->|uses| BKE
  CYC -->|build dependency for| SB
  LMV -->|integrated with| BKE
  TPL -->|used by| BKE
  DEV -->|supports building| SB
```

Sources: `CMakeLists.txt`, `source/creator/CMakeLists.txt`, `intern/cycles/CMakeLists.txt`, `build_files/cmake/platform/platform_unix.cmake`, `build_files/cmake/platform/platform_apple.cmake`, `.gitea/CODEOWNERS` (mapping of many directories), and general repository layout.

---

## Data Flow and Implementation Highlights

### Core Source Layout: `source/blender`

The `source/blender` directory is the central hub of Blender’s code implementation:

- **blenkernel/**: Contains core scene graph, object, collection, and data-block management (`BKE_*` functions and structures). It manages serialization, undo, and ID systems.
- **editors/**: Implements UI editors/modules (grease pencil, sculpt, animation editors).
- **makesrna/**: RNA definitions and code generation, exposing C structs as Python-accessible properties.
- **python/intern/**: Python C API binding code; exposes RNA and operators.
- **compositor/**: Node-based compositor implementation.
- **depsgraph/** (in `source/blender/depsgraph`): Evaluates data dependencies for updates.
- **functions/**: Geometry and shading nodes, multi-function system.
- **render/**: Interfaces to rendering engines, visualization tools, and rendering pipelines.

#### Key Data Structures and Files

- `BKE_main` manages the Main database that holds all ID data-blocks.
- `BKE_scene` holds scene management functions.
- `RNA_*` C files implement the RNA system.
- `bpy.cc` and `bpy_interface.cc` implement Python API integration.

### `intern/` Subsystems

- The **Cycles Renderer** (`intern/cycles/`) contains device kernels (CPU, GPU, OptiX, HIP, OneAPI, Metal), integrator logic, and GPU shader code. Cycles is built as part of Blender but with dedicated CMake targets and a defined API for interfacing with the main Blender source.
- **Libmv** provides camera motion tracking features integrated into Blender's compositor and tracking tools.
- Other intern components include third-party projects ported or customized for Blender needs.

### Third-Party Libraries and Precompiled Libs Management

- The CMake build system ([build_files/cmake/platform/*.cmake]()) configures search paths and linking for bundled third-party libs.
- **Precompiled libraries** are promoted for faster builds and reproducibility. Their usage is toggled by `WITH_LIBS_PRECOMPILED` and discovered in platform-specific `lib/` directories.
- Search and linking to precompiled libs are handled automatically in CMake platform modules (`platform_unix.cmake`, `platform_apple.cmake`, `platform_win32.cmake`).
- Blender builds many external deps from source if precompiled libs are not present but encourages using precompiled libs for official releases.

---

## Build System and Dependency Integration

Blender uses CMake extensively to manage its complex dependencies with a modular approach:

- Each subsystem defines include paths and link libraries in its own `CMakeLists.txt`, referencing internal and external dependencies.
- The build system instructs which third-party libraries to link against, whether statically or dynamically.
- Platform-specific settings (Windows, Linux, macOS) are handled in custom CMake platform files, enabling proper handling of system libs, compiler features, and runtime environment.

### Example: Creator Module Dependencies

The `source/creator/CMakeLists.txt` demonstrates how dependencies are managed:

- Lists core Blender libraries (`blenkernel`, `blenlib`, `depsgraph`, `dna`, `gpu`, etc.)
- Integrates optional dependencies if enabled (Cycles, USD, TBB).
- Defines compiler flags based on platform (e.g., Windows-specific defines).
- Indicates importance of linking order and PLATFORM_LINKLIBS for native platform behavior.

This modularity ensures each subsystem can be built in isolation or fully integrated within Blender.

---

## Code-Entity to Subsystem Mapping Diagrams

### Blender Source Subsystems with Key Code Entities

```mermaid
graph TB
  SB["source/blender"] --> BKE["blenkernel: BKE_main, BKE_scene, BKE_object"]
  SB --> RNA["makesrna: RNA_definitions, RNA_property"]
  SB --> PYAPI["python/intern: bpy.cc, bpy_rna.cc"]
  SB --> UI["editors/grease_pencil, editors/sculpt_paint, editors/animation"]
  SB --> DEPS["depsgraph: DEG_eval, DEG_build"]
  SB --> COMPOSITOR["compositor: CMP nodes, CMP_scheduler"]
  SB --> FUNCTIONS["functions/: geometry nodes multi-function framework"]
  SB --> RENDER["render/: RenderEngine API, engine integration"]
  SB --> WM["windowmanager/: event handling, operators"]

  INT["intern"] --> CYCLES["cycles/: kernel, device backends, integrator"]
  INT --> LIBMV["libmv/: Motion tracking core"]
  INT --> OTH["other internal libs: embree_bridge, draco_bridge, meshoptimizer_bridge"]

  EXT["extern"] --> IMG["image libraries: libjpeg, libpng, OpenJPEG"]
  EXT --> COLOR["color: OpenColorIO"]
  EXT --> AUDIO["audio libs: openal-soft, miniaudio"]
  EXT --> VIDEO["video: ffmpeg, openexr"]

  LIBPRE["lib/ precompiled binaries"] -.-> EXT
  LIBPRE -.-> INT

  SB -->|Depends on| INT
  SB -->|Depends on| EXT
  SB -->|Python scripts at run-time| SCR["scripts/"]

  SCR -->|Startup scripts, Add-ons| PYAPI
```

### Precompiled Libraries Integration in Build (CMake perspective)

```mermaid
graph LR
  PLAT_CFG["platform_*.cmake (platform_unix.cmake, platform_win32.cmake)"] --> LIBDIR[Lib Directory for Precompiled libs]
  LIBDIR --> LIB_JPEG["libjpeg.a/dll"]
  LIBDIR --> LIB_PNG["libpng.a/dll"]
  LIBDIR --> LIB_OPENEXR["libOpenEXR.a/dll"]
  LIBDIR --> LIB_MATERIALX["MaterialX libs"]
  LIBDIR --> LIB_VULKAN["vulkan libs"]
  LIBDIR --> LIB_SHADERC["shaderc libs"]

  CMAKE["CMake configuration"]
  CMAKE --> |Detect & link| LIBDIR
  CMAKE --> |Defines AND Includes| SOURCE_MODULES["source/blender/intern modules"]
  CMAKE --> |Defines AND Includes| EXTERNAL_MODULES["extern libs"]

  SOURCE_MODULES --> |Uses| LIBDIR
  EXTERNAL_MODULES --> |Uses| LIBDIR
```

Sources: `source/creator/CMakeLists.txt` (dependency management example), `build_files/cmake/platform/platform_unix.cmake`, `build_files/cmake/platform/platform_apple.cmake`, `build_files/cmake/platform/platform_win32.cmake`, `intern/cycles/CMakeLists.txt`.

---

## Summary

This overview clarifies how Blender’s repository layout reflects its modular architecture:

- The `source/blender` directory implements Blender’s core runtime, UI, operators, and Python bindings.
- The `intern` directory manages large-scale subsystems and internally maintained third-party libraries.
- The `extern` directory holds bundled third-party source dependencies.
- The build system uses CMake with platform-specific configurations to assemble modules and link precompiled libraries where possible.
- Scripts, tests, tools, docs, locales, and assets are organized in separate folders to aid development, localization, and runtime resource management.

Understanding this layout and dependency structure is critical for navigating Blender’s complex codebase, extending functionality, or integrating new subsystems efficiently.

---

**Sources:**

- [CMakeLists.txt:1-187]()
- [source/creator/CMakeLists.txt:1-240]()
- [build_files/cmake/platform/platform_unix.cmake:1-195]()
- [build_files/cmake/platform/platform_apple.cmake:1-237]()
- [build_files/cmake/platform/platform_win32.cmake:1-183]()
- [intern/cycles/CMakeLists.txt:1-181]()
- [.gitea/CODEOWNERS:1-149]()

---

# Page: Getting Started: Building and Running

# Getting Started: Building and Running

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- build_files/cmake/macros.cmake
- build_files/cmake/platform/platform_apple.cmake
- build_files/cmake/platform/platform_unix.cmake
- build_files/cmake/platform/platform_win32.cmake
- build_files/cmake/testing.cmake
- doc/python_api/check_stubs.py
- doc/python_api/conf.py
- doc/python_api/rst/include__bpy_app_handlers.rst
- doc/python_api/rst_from_bmesh_opdefines.py
- doc/python_api/sphinx_doc_gen.py
- doc/python_api/sphinx_stub_gen.py
- doc/python_api/sphinx_stub_validate.py
- intern/cycles/CMakeLists.txt
- intern/cycles/device/CMakeLists.txt
- intern/cycles/device/oneapi/device.cpp
- intern/cycles/kernel/device/cpu/CMakeLists.txt
- intern/cycles/kernel/device/cpu/kernel_arch_impl.h
- intern/cycles/kernel/device/gpu/parallel_active_index.h
- intern/cycles/kernel/device/gpu/parallel_sorted_index.h
- intern/cycles/kernel/device/metal/context_end.h
- intern/cycles/kernel/device/oneapi/CMakeLists.txt
- intern/cycles/kernel/device/oneapi/context_begin.h
- intern/cycles/kernel/device/oneapi/context_end.h
- intern/cycles/kernel/image.h
- intern/cycles/kernel/util/image.h
- intern/ghost/intern/GHOST_ContextSDL.cc
- intern/ghost/intern/GHOST_ContextWGL.cc
- intern/ghost/intern/GHOST_ContextWGL.hh
- intern/ghost/intern/GHOST_SystemHeadless.hh
- intern/ghost/intern/GHOST_SystemSDL.cc
- intern/ghost/intern/GHOST_SystemWin32.cc
- intern/ghost/intern/GHOST_SystemX11.cc
- intern/ghost/intern/GHOST_WindowSDL.cc
- intern/ghost/intern/GHOST_WindowWin32.cc
- intern/ghost/intern/GHOST_WindowWin32.hh
- intern/ghost/intern/GHOST_WindowX11.cc
- intern/ghost/intern/GHOST_WindowX11.hh
- intern/opensubdiv/CMakeLists.txt
- release/bin/blender-launcher
- release/freedesktop/snap/blender-wrapper
- scripts/modules/_rna_info.py
- source/blender/blenkernel/BKE_callbacks.hh
- source/blender/blenkernel/BKE_global.hh
- source/blender/blenkernel/intern/callbacks.cc
- source/blender/gpu/GPU_context.hh
- source/blender/gpu/intern/gpu_context.cc
- source/blender/gpu/intern/gpu_context_private.hh
- source/blender/gpu/opengl/gl_context.cc
- source/blender/gpu/opengl/gl_framebuffer.cc
- source/blender/gpu/opengl/gl_framebuffer.hh
- source/blender/python/intern/CMakeLists.txt
- source/blender/python/intern/bpy_app_handlers.cc
- source/creator/CMakeLists.txt
- source/creator/creator.cc
- source/creator/creator_args.cc
- source/creator/creator_intern.h
- source/creator/creator_signals.cc
- tests/CMakeLists.txt
- tests/python/bl_pyapi_doc_gen.py
- tests/python/modules/test_utils.py
- tests/python/system_python/load_tool_scripts.py

</details>



This page details the process of configuring and building Blender from source using CMake, covering platform-specific considerations. It also explains how Blender handles command-line arguments via `creator_args.cc` [source/creator/creator_args.cc](), the role of startup scripts, and an overview of developer tools found in the `tools/` directory.

## Building Blender

Blender uses CMake for its build system, which allows for cross-platform configuration and generation of build files (e.g., Makefiles, Visual Studio projects).

### CMake Configuration

The primary configuration file for the Blender build system is `CMakeLists.txt` [CMakeLists.txt](). It handles initial setup, compiler checks, and option declarations.

#### Out-of-Source Builds

Blender strictly enforces out-of-source builds to prevent issues with `CMakeCache.txt` and build artifacts polluting the source directory [CMakeLists.txt:11-27](). If an in-source build is attempted, CMake will issue a fatal error unless `WITH_IN_SOURCE_BUILD` is explicitly defined [CMakeLists.txt:25-26]().

#### Minimum CMake Version

A minimum CMake version of 3.21 is required [CMakeLists.txt:29]().

#### Compiler Requirements

The build system checks for minimum supported compiler versions:
*   **GCC**: Version 14.0.0 or newer [CMakeLists.txt:104-115]().
*   **Clang**: Version 17.0 or newer (excluding AppleClang) [CMakeLists.txt:117-130]().
*   **MSVC**: Version 2019 (internal version 1928) or newer [CMakeLists.txt:131-139](). For Windows ARM64, MSVC 2022 version 17.14.23 or greater is required [build_files/cmake/platform/platform_win32.cmake:50-71]().

#### Build Options

Many aspects of Blender's build can be customized using CMake options. These options are typically declared using `option()` [CMakeLists.txt:184]() and can be toggled during the CMake configuration step.

A key option is `WITH_BLENDER`, which, when disabled, allows building only Cycles stand-alone [CMakeLists.txt:184-185]().

#### Platform-Specific Configurations

Blender includes platform-specific CMake files to handle OS-dependent settings, libraries, and compiler flags.

*   **Windows**: `build_files/cmake/platform/platform_win32.cmake` [build_files/cmake/platform/platform_win32.cmake]()
    *   Defines `WIN32` [build_files/cmake/platform/platform_win32.cmake:7]().
    *   Sets up linker flags and definitions specific to MSVC, including `/utf-8` for source file encoding [build_files/cmake/platform/platform_win32.cmake:100-101]() and `/SAFESEH:NO /ignore:4099` for linker warnings [build_files/cmake/platform/platform_win32.cmake:105-107]().
    *   Handles bundling of the C Runtime (CRT) with `WITH_WINDOWS_BUNDLE_CRT` [build_files/cmake/platform/platform_win32.cmake:169-177]().
*   **macOS (Apple)**: `build_files/cmake/platform/platform_apple.cmake` [build_files/cmake/platform/platform_apple.cmake]()
    *   Uses system-provided libraries like ZLIB and BZip2 [build_files/cmake/platform/platform_apple.cmake:29-31]().
    *   Requires pre-compiled libraries located in `lib/macos_x64` or `lib/macos_arm64` [build_files/cmake/platform/platform_apple.cmake:50-58]().
    *   Appends specific compiler and linker flags, such as `-pipe -funsigned-char -fno-strict-aliasing -ffp-contract=off` for CFLAGS and various framework links for LINKFLAGS [build_files/cmake/platform/platform_apple.cmake:161-166]().
*   **Unix-like Systems (Linux)**: `build_files/cmake/platform/platform_unix.cmake` [build_files/cmake/platform/platform_unix.cmake]()
    *   Detects and uses pre-compiled libraries from `lib/linux_x64` or `lib/linux_arm64` if `WITH_LIBS_PRECOMPILED` is enabled [build_files/cmake/platform/platform_unix.cmake:9-66]().
    *   Provides `find_package_static` and `find_library_static` macros to prefer static libraries [build_files/cmake/platform/platform_unix.cmake:120-143]().
    *   Includes checks for Freetype with Brotli support [build_files/cmake/platform/platform_unix.cmake:173-191]().

#### Pre-compiled Libraries

Blender can be built using pre-compiled third-party libraries, which are typically located in the `lib/` directory of the source tree. The `LIBDIR` variable in CMake points to this location [build_files/cmake/platform/platform_unix.cmake:12-18](). When `WITH_LIBS_PRECOMPILED` is enabled, the build system prioritizes these pre-compiled libraries over system-installed ones [build_files/cmake/platform/platform_unix.cmake:133-135]().

#### Cycles Build Flags

The `intern/cycles/CMakeLists.txt` [intern/cycles/CMakeLists.txt]() file configures specific build flags for the Cycles render engine, including vectorization support (SSE4.2, AVX2, F16C) and math optimizations [intern/cycles/CMakeLists.txt:30-181]().

#### Build Information

When `WITH_BUILDINFO` is enabled, Blender generates `buildinfo_static.h` [source/creator/CMakeLists.txt:208-213]() and `buildinfo.h` [source/creator/CMakeLists.txt:240]() files containing details about the build environment, such as platform, build type, and compiler flags.

### Build Process

After configuring with CMake, the actual build process involves compiling the source code.

1.  **Configure**: Run `cmake` in a separate build directory, pointing to the Blender source directory. This generates the build system files.
    ```bash
    mkdir build
    cd build
    cmake ../blender
    ```
2.  **Build**: Use the generated build system (e.g., `make` for Makefiles, `msbuild` for Visual Studio) to compile Blender.
    ```bash
    make -j$(nproc) # For Unix-like systems
    # or
    cmake --build . --config Release # For multi-config generators like Visual Studio
    ```

### Diagram: Blender Build System Overview

```mermaid
graph TD
    A[User] --> B{Configure with CMake}
    B -- "cmake ../blender" --> C[Build Directory]
    C -- "Generates" --> D[Build System Files (e.g., Makefiles, .sln)]
    D -- "Reads" --> E[CMakeLists.txt]
    E -- "Includes" --> F[build_files/cmake/macros.cmake]
    E -- "Includes" --> G[build_files/cmake/platform/platform_*.cmake]
    G -- "Detects OS" --> G1[platform_win32.cmake]
    G -- "Detects OS" --> G2[platform_apple.cmake]
    G -- "Detects OS" --> G3[platform_unix.cmake]
    E -- "Checks" --> H[Compiler Versions]
    E -- "Checks" --> I[Git LFS for startup.blend]
    E -- "Sets" --> J[Build Options (e.g., WITH_BLENDER, WITH_PYTHON)]
    J -- "Influences" --> K[Source Code Compilation]
    K -- "Uses" --> L[Pre-compiled Libraries (LIBDIR)]
    K -- "Generates" --> M[blender Executable]
    B -- "make -jN / cmake --build" --> M
```
Sources: `CMakeLists.txt` [CMakeLists.txt:1-187](), `build_files/cmake/platform/platform_win32.cmake` [build_files/cmake/platform/platform_win32.cmake:1-183](), `build_files/cmake/platform/platform_apple.cmake` [build_files/cmake/platform/platform_apple.cmake:1-237](), `build_files/cmake/platform/platform_unix.cmake` [build_files/cmake/platform/platform_unix.cmake:1-195](), `intern/cycles/CMakeLists.txt` [intern/cycles/CMakeLists.txt:1-181](), `source/creator/CMakeLists.txt` [source/creator/CMakeLists.txt:208-240]()

## Running Blender

### Command Line Arguments

Blender's command-line argument parsing is primarily handled by `source/creator/creator_args.cc` [source/creator/creator_args.cc](). This file defines the `BuildDefs` structure [source/creator/creator_args.cc:96]() to conditionally enable or disable arguments based on build configurations (e.g., `WITH_CYCLES`, `WITH_FFMPEG`).

The `blender::ApplicationState` struct [source/creator/creator.cc:181]() stores various application-level settings, including signal handling preferences and exit codes, which can be influenced by command-line arguments.

#### Argument Parsing Logic

The `creator_args.cc` file contains utility functions for parsing different types of arguments:
*   `parse_int_relative()`: Parses integer values, supporting relative adjustments (e.g., `+5`, `-2`) [source/creator/creator_args.cc:163-199]().
*   `parse_int_range_sep_search()` and `parse_int_range_relative()`: Handle integer ranges (e.g., `1..4`) [source/creator/creator_args.cc:201-238]().
*   `parse_int_relative_clamp()`: Parses integers with clamping to a specified min/max range [source/creator/creator_args.cc:240-248]().

These parsing utilities are used to interpret various command-line options that control Blender's behavior, such as rendering frames, running scripts, or setting display modes.

### Startup Scripts

Blender can execute Python scripts at startup. This is often used for automation, testing, or custom initialization.

#### `bpy.app.handlers`

The `bpy.app.handlers` module in Python provides a way to register functions that are called at specific points during Blender's lifecycle, such as loading files, rendering, or exiting. These handlers are defined in `source/blender/python/intern/bpy_app_handlers.cc` and exposed to Python.

#### `sphinx_doc_gen.py`

The `doc/python_api/sphinx_doc_gen.py` [doc/python_api/sphinx_doc_gen.py]() script is an example of a Python script designed to be run with Blender's `--background` and `--python` arguments. Its purpose is to generate reStructuredText (RST) files for the Python API documentation, which are then used by Sphinx to build HTML or PDF documentation [doc/python_api/sphinx_doc_gen.py:5-37]().

To run this script:
```bash
blender --background --factory-startup --python doc/python_api/sphinx_doc_gen.py
```
This script imports the `bpy` module [doc/python_api/sphinx_doc_gen.py:65]() and uses `_rna_info` [doc/python_api/sphinx_doc_gen.py:71]() to extract information about Blender's RNA (Runtime Nucleic Acid) data structures, properties, and functions. The `_rna_info.py` [scripts/modules/_rna_info.py]() module provides classes like `InfoStructRNA`, `InfoPropertyRNA`, and `InfoFunctionRNA` to represent Blender's internal data in a Python-friendly way for documentation generation [scripts/modules/_rna_info.py:8-12]().

### Developer Tooling

The `tools/` directory contains various utilities for developers.

#### `tools/utils_ide/natvis/Blender.natvis`

For Visual Studio users, `tools/utils_ide/natvis/Blender.natvis` provides debugger visualizers [source/creator/CMakeLists.txt:160-161](). These files help in visualizing custom data types in the debugger, making it easier to inspect Blender's internal structures during development.

### Diagram: Blender Startup and Argument Handling

```mermaid
graph TD
    A[User Executes blender] --> B[Command Line Arguments]
    B -- "Parsed by" --> C[creator_args.cc]
    C -- "Initializes" --> D[blender::ApplicationState]
    D -- "Influences" --> E[Core Blender Initialization]
    B -- "--python <script.py>" --> F[Python Interpreter]
    F -- "Executes" --> G[Startup Scripts (e.g., sphinx_doc_gen.py)]
    G -- "Interacts with" --> H[bpy Module]
    H -- "Uses" --> I[_rna_info.py]
    I -- "Extracts" --> J[RNA Data (Structs, Properties, Functions)]
    E -- "Sets up" --> K[GPU Context (GPU_context_create)]
    K -- "Uses" --> L[GPU Backend (OpenGL, Vulkan, Metal)]
    L -- "Initialized by" --> M[gpu_backend_create()]
    M -- "Managed by" --> N[num_backend_users counter]
    E -- "Registers" --> O[bpy.app.handlers]
    O -- "Callbacks for" --> P[Blender Lifecycle Events]
```
Sources: `source/creator/creator_args.cc` [source/creator/creator_args.cc:1-3438](), `source/creator/creator.cc` [source/creator/creator.cc:181](), `doc/python_api/sphinx_doc_gen.py` [doc/python_api/sphinx_doc_gen.py:5-37](), `scripts/modules/_rna_info.py` [scripts/modules/_rna_info.py:8-12](), `source/blender/gpu/intern/gpu_context.cc` [source/blender/gpu/intern/gpu_context.cc:193-209](), `source/blender/python/intern/bpy_app_handlers.cc`(), `source/creator/CMakeLists.txt` [source/creator/CMakeLists.txt:160-161]()

### GPU Context Initialization

The GPU context is a critical component for Blender's rendering and display. The `GPU_context_create()` function [source/blender/gpu/intern/gpu_context.cc:193]() is responsible for initializing a new GPU context.

#### `GPU_context_create`

This function is called when the first GPU context is needed. It increments a `num_backend_users` counter [source/blender/gpu/intern/gpu_context.cc:197](). If this is the first user, it calls `gpu_backend_create()` [source/blender/gpu/intern/gpu_context.cc:199]() to initialize the underlying GPU backend (OpenGL, Vulkan, or Metal).

The `blender::gpu::Context` class [source/blender/gpu/intern/gpu_context.cc:73]() manages thread-local GPU state, including matrix states and texture pools. Each `Context` object is associated with a specific thread [source/blender/gpu/intern/gpu_context.cc:75]().

#### `GPU_context_discard`

When a GPU context is no longer needed, `GPU_context_discard()` [source/blender/gpu/intern/gpu_context.cc:217]() is called. This function decrements `num_backend_users` [source/blender/gpu/intern/gpu_context.cc:235](). When the counter reaches zero, `gpu_backend_discard()` [source/blender/gpu/intern/gpu_context.cc:239]() is invoked to release the GPU backend resources.

#### GPU Backends

Blender supports multiple GPU backends:
*   **OpenGL**: Implemented in `gl_backend.cc` and `gl_context.cc` [source/blender/gpu/opengl/gl_context.cc](). Enabled with `WITH_OPENGL_BACKEND` [source/creator/CMakeLists.txt:66-68]().
*   **Vulkan**: Implemented in `vk_backend.hh`(). Enabled with `WITH_VULKAN_BACKEND` [source/creator/CMakeLists.txt:70-72]().
*   **Metal**: Implemented in `mtl_backend.hh`().

The choice of backend is determined at compile time through CMake options.

Sources: `source/blender/gpu/intern/gpu_context.cc` [source/blender/gpu/intern/gpu_context.cc:1-257](), `source/blender/gpu/GPU_context.hh`(), `source/creator/CMakeLists.txt` [source/creator/CMakeLists.txt:66-72]()

---

# Page: Node System

# Node System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/startup/bl_operators/node.py
- scripts/startup/bl_ui/node_add_menu.py
- scripts/startup/bl_ui/node_add_menu_compositor.py
- scripts/startup/bl_ui/node_add_menu_geometry.py
- scripts/startup/bl_ui/node_add_menu_shader.py
- scripts/startup/bl_ui/space_node.py
- source/blender/blenkernel/BKE_node.hh
- source/blender/blenkernel/BKE_node_tree_interface.hh
- source/blender/blenkernel/BKE_node_tree_interface_convert.hh
- source/blender/blenkernel/CMakeLists.txt
- source/blender/blenkernel/intern/node.cc
- source/blender/blenkernel/intern/node_tree_interface.cc
- source/blender/blenkernel/intern/node_tree_structure_type_inferencing.cc
- source/blender/editors/include/ED_node.hh
- source/blender/editors/interface/templates/interface_template_node_tree_interface.cc
- source/blender/editors/space_node/node_add.cc
- source/blender/editors/space_node/node_copy_util.cc
- source/blender/editors/space_node/node_group.cc
- source/blender/editors/space_node/node_intern.hh
- source/blender/editors/space_node/node_ops.cc
- source/blender/editors/space_node/node_relationships.cc
- source/blender/editors/space_node/node_tree_interface_ui.cc
- source/blender/editors/transform/transform_convert_node.cc
- source/blender/makesdna/DNA_node_tree_interface_types.h
- source/blender/makesdna/DNA_node_types.h
- source/blender/makesrna/intern/rna_node_socket.cc
- source/blender/makesrna/intern/rna_node_tree_interface.cc
- source/blender/makesrna/intern/rna_nodetree.cc
- source/blender/nodes/CMakeLists.txt
- source/blender/nodes/NOD_register.hh
- source/blender/nodes/NOD_socket.hh
- source/blender/nodes/composite/node_composite_tree.cc
- source/blender/nodes/function/CMakeLists.txt
- source/blender/nodes/geometry/CMakeLists.txt
- source/blender/nodes/intern/node_common.cc
- source/blender/nodes/intern/node_register.cc
- source/blender/nodes/intern/node_socket.cc
- tests/files/node_group/node_copy_operators.blend
- tests/python/bl_node_copy_operators.py

</details>



This page provides an overview of Blender's node-based systems, covering the fundamental architecture, data structures, and evaluation mechanisms shared by all node tree types (Shader, Compositor, Geometry Nodes, and Texture). For details on core data structures and versioning, see [Node Tree Core and Versioning](#2.1). For information on the node editor UI and execution engines, see [Node Editor and Execution](#2.2).

## Overview

Blender's node system provides a graph-based dataflow programming interface used across multiple domains: shader networks (materials, world, lights), compositing, geometry procedural generation, and texture generation. The system consists of persistent DNA data structures, runtime caches for performance, a change propagation system, and domain-specific evaluation engines.

## Node Tree Types

Blender supports four primary node tree types, each with domain-specific functionality. These are defined by the `bNodeTreeType` structure.

| Tree Type | Identifier | Purpose | Evaluation Context |
|-----------|-----------|---------|-------------------|
| Shader | `NTREE_SHADER` | Material/world/light shading | GPU compilation via `GPU_material.h` |
| Compositor | `NTREE_COMPOSIT` | Image compositing | CPU/GPU via Realtime Compositor |
| Geometry | `NTREE_GEOMETRY` | Procedural geometry generation | Lazy function evaluation |
| Texture | `NTREE_TEXTURE` | Procedural texture generation | Legacy texture evaluation |

Sources: [source/blender/makesdna/DNA_node_types.h:268-277](), [source/blender/makesrna/intern/rna_nodetree.cc:49-75](), [source/blender/editors/space_node/node_add.cc:135-154]()

## Core Data Architecture

The node system uses a dual-layer architecture: persistent DNA structures for file storage and runtime structures for cached computed state.

Title: DNA to Runtime Relationship
```mermaid
graph TB
    subgraph "DNA Layer - Persistent (DNA_node_types.h)"
        bNodeTree["bNodeTree<br/>- nodes: ListBase<br/>- links: ListBase<br/>- tree_interface"]
        bNode["bNode<br/>- identifier<br/>- inputs/outputs<br/>- storage<br/>- location[2]"]
        bNodeSocket["bNodeSocket<br/>- type: eNodeSocketDatatype<br/>- default_value<br/>- link: bNodeLink*"]
        bNodeLink["bNodeLink<br/>- fromnode/fromsock<br/>- tonode/tosock"]
    end
    
    subgraph "Runtime Layer - Computed (BKE_node_runtime.hh)"
        bNodeTreeRuntime["bNodeTreeRuntime<br/>- nodes_by_id<br/>- topology_cache<br/>- field_inferencing_interface<br/>- previews"]
        bNodeRuntime["bNodeRuntime<br/>- index_in_tree<br/>- declaration<br/>- changed_flags"]
        bNodeSocketRuntime["bNodeSocketRuntime<br/>- location[2]<br/>- total_inputs<br/>- declaration"]
    end
    
    bNodeTree --> bNode
    bNodeTree --> bNodeLink
    bNode --> bNodeSocket
    bNodeLink --> bNodeSocket
    
    bNodeTree -. "runtime" .-> bNodeTreeRuntime
    bNode -. "runtime" .-> bNodeRuntime
    bNodeSocket -. "runtime" .-> bNodeSocketRuntime
```

Sources: [source/blender/makesdna/DNA_node_types.h:442-1083](), [source/blender/blenkernel/intern/node.cc:144-151](), [source/blender/blenkernel/BKE_node.hh:1-50]()

### Socket Data Types

Sockets support diverse data types for different node tree domains, defined in the `eNodeSocketDatatype` enum. These are used to determine visual representation (colors/shapes) and execution compatibility.

Title: Socket Type System
```mermaid
graph LR
    subgraph "Generic Types (eNodeSocketDatatype)"
        SOCK_FLOAT["SOCK_FLOAT"]
        SOCK_VECTOR["SOCK_VECTOR"]
        SOCK_RGBA["SOCK_RGBA"]
        SOCK_INT["SOCK_INT"]
        SOCK_BOOLEAN["SOCK_BOOLEAN"]
        SOCK_STRING["SOCK_STRING"]
    end
    
    subgraph "Geometry Types"
        SOCK_GEOMETRY["SOCK_GEOMETRY"]
        SOCK_OBJECT["SOCK_OBJECT"]
        SOCK_COLLECTION["SOCK_COLLECTION"]
        SOCK_MATERIAL["SOCK_MATERIAL"]
    end
    
    subgraph "Shader Types"
        SOCK_SHADER["SOCK_SHADER"]
        SOCK_CLOSURE["SOCK_CLOSURE"]
    end
    
    subgraph "Special Types"
        SOCK_ROTATION["SOCK_ROTATION"]
        SOCK_MATRIX["SOCK_MATRIX"]
        SOCK_MENU["SOCK_MENU"]
        SOCK_BUNDLE["SOCK_BUNDLE"]
    end
```

Sources: [source/blender/makesdna/DNA_node_types.h:88-115](), [source/blender/makesrna/intern/rna_nodetree.cc:54-79]()

## Update and Change Propagation System

The node system uses a deferred tag-and-update approach for efficient recalculation. Changes are tagged via `BKE_ntree_update_tag_*` and processed in batches during `BKE_ntree_update_main()`.

Title: Update System Flow
```mermaid
graph TD
    Change["User Modification<br/>(via RNA/Operators)"] --> Tag["BKE_ntree_update_tag_*<br/>Set changed flags"]
    Tag --> FlagNode["NODE_UPDATE_ID<br/>NODE_UPDATE"]
    FlagNode --> MainUpdate["BKE_ntree_update_main<br/>(BKE_node_tree_update.hh)"]
    
    MainUpdate --> IterTrees["Iterate tagged trees<br/>ntree_update_single"]
    
    IterTrees --> SyncSockets["Sync socket declarations<br/>node_verify_sockets"]
    SyncSockets --> UpdateLinks["Update link validity<br/>ntree_update_link_socket"]
    UpdateLinks --> RebuildCaches["Rebuild topology cache<br/>ensure_topology_cache"]
    RebuildCaches --> Inferencing["Field/structure type<br/>inferencing"]
    Inferencing --> RefLifetimes["Reference lifetimes<br/>calculation"]
    RefLifetimes --> Notify["Send notifiers<br/>WM_main_add_notifier"]
    
    Notify --> Evaluation["Evaluation Systems<br/>(Geometry/Compositor/Shader)"]
```

Sources: [source/blender/blenkernel/intern/node_tree_update.cc:1-1500](), [source/blender/blenkernel/intern/node.cc:77-78]()

## Runtime Caching Systems

The node system maintains several runtime caches for performance optimization, stored primarily within `bNodeTreeRuntime`.

Title: Runtime Cache Architecture
```mermaid
graph TB
    subgraph "bNodeTreeRuntime Caches (intern/node.cc)"
        NodesById["nodes_by_id<br/>Map<int, bNode*><br/>Fast node lookup"]
        TopologyCache["topology_cache<br/>Parent/child relationships<br/>Direct links"]
        FieldInference["field_inferencing_interface<br/>Field input/output dependencies"]
        StructureType["structure_type_interface<br/>Bundle type information"]
        Previews["previews<br/>Map<bNode*, PreviewImage*>"]
        RefLifetimes["reference_lifetimes_info<br/>Memory management data"]
    end
    
    subgraph "Geometry Nodes Specific"
        LazyFunction["lazy_function_graph<br/>Compiled execution graph"]
        GizmoDeps["gizmo_dependencies<br/>Active gizmos"]
        GeoDeps["geometry_nodes_eval_dependencies<br/>ID dependencies"]
    end
    
    TopologyCache --> FieldInference
    TopologyCache --> StructureType
    FieldInference --> LazyFunction
    StructureType --> LazyFunction
```

Sources: [source/blender/blenkernel/intern/node.cc:148-151](), [source/blender/blenkernel/intern/node_tree_update.cc:200-800]()

## Node Declaration System

Nodes use a declaration system to define their interface programmatically. The `bNodeType` contains a `build_declaration_fn` that populates a `NodeDeclaration`.

Title: Node Declaration Architecture
```mermaid
graph LR
    NodeType["bNodeType<br/>Static node type info"] --> BuildDecl["build_declaration_fn<br/>Called once per type"]
    BuildDecl --> NodeDeclaration["NodeDeclaration<br/>- inputs/outputs<br/>- panels<br/>- is_function_node"]
    
    NodeDeclaration --> SocketDecl["SocketDeclaration<br/>- name, identifier<br/>- in_out, hide_value<br/>- custom_draw_fn"]
    
    NodeDeclaration --> PanelDecl["PanelDeclaration<br/>- identifier<br/>- collapsed default<br/>- items"]
    
    NodeInstance["bNode instance"] -. "uses" .-> NodeDeclaration
    NodeInstance --> RuntimeSockets["Runtime bNodeSocket list<br/>Synced from declaration"]
```

Sources: [source/blender/blenkernel/intern/node.cc:104-124](), [source/blender/blenkernel/intern/node_tree_update.cc:400-600]()

## Evaluation Systems Overview

Each node tree type has a specialized evaluation system:

### Shader Nodes
- Compiled to GPU shaders via `GPU_material_from_nodetree()`.
- Uses `GPUMaterial` and `GPUNodeStack` for shader graph compilation.
- Previews can be enabled experimentally via `use_shader_node_previews`. For details, see [Node Editor and Execution](#2.2).

Sources: [source/blender/makesrna/intern/rna_nodetree.cc:93-100](), [scripts/startup/bl_ui/node_add_menu_shader.py:19-29]()

### Compositor Nodes
- Realtime compositor uses `RE_compositor_execute()` with render backend.
- Per-node execution profiling via `compositor::Profiler` is tracked in `TreeDrawContext`. For details, see [Node Editor and Execution](#2.2).

Sources: [scripts/startup/bl_ui/node_add_menu_compositor.py:12-35](), [source/blender/nodes/composite/node_composite_tree.cc:1-100]()

### Geometry Nodes
- Lazy function graph evaluation via `NOD_geometry_nodes_lazy_function.hh`.
- Supports simulation zones, repeat zones, and field evaluation.
- Viewer nodes are active based on the specific path in the node group hierarchy. For details, see [Node Editor and Execution](#2.2).

Sources: [source/blender/blenkernel/intern/node.cc:91-102](), [source/blender/nodes/geometry/CMakeLists.txt:32-192](), [scripts/startup/bl_ui/node_add_menu_geometry.py:13-170]()

## RNA Interface and Scripting

The RNA system provides Python API access and UI property exposure. All node modifications through Python or the UI trigger RNA update callbacks.

Title: RNA Integration
```mermaid
graph TB
    RNANodeTree["RNA_NodeTree (rna_nodetree.cc)<br/>- nodes collection<br/>- links collection<br/>- interface"] --> PropertyGet["Property getters/setters<br/>rna_Node_*"]
    
    PropertyGet --> UpdateCallback["Update callbacks<br/>rna_Node_update<br/>rna_NodeTree_update"]
    
    UpdateCallback --> TagUpdate["BKE_ntree_update_tag_*"]
    
    Python["Python API<br/>bpy.data.node_groups"] --> RNANodeTree
    UI["UI Property Widgets<br/>layout.prop()"] --> RNANodeTree
    
    RNANodeTree --> DNAData["DNA bNodeTree<br/>Persistent data"]
```

Sources: [source/blender/makesrna/intern/rna_nodetree.cc:1-100](), [source/blender/makesrna/intern/rna_node_tree_interface.cc:1-100](), [source/blender/makesrna/intern/rna_node_socket.cc:1-100]()

## Node Editor Integration

The `SpaceNode` editor provides visual node graph editing. It maintains a tree path stack for navigating into and out of node groups. For details, see [Node Editor and Execution](#2.2).

| Component | Purpose |
|-----------|---------|
| `SpaceNode` | Editor space data, tree path stack (`treepath`) |
| `bNodeTreePath` | Navigation breadcrumbs for nested groups |
| `TreeDrawContext` | Cached info for drawing (previews, labels, logs) |
| `node_draw.cc` | Node/socket rendering and UI layout |

Sources: [scripts/startup/bl_ui/space_node.py:41-177](), [source/blender/editors/space_node/node_group.cc:62-129](), [source/blender/makesdna/DNA_node_types.h:203-245]()

## Versioning System

Node tree versioning handles file format changes across Blender versions. This includes splitting system properties from user properties and handling attribute renames. For details, see [Node Tree Core and Versioning](#2.1).

- **Subversioning**: Blender uses `BLENDER_FILE_VERSION` and `BLENDER_FILE_SUBVERSION` to track format changes.
- **System Properties**: Recent versions implement a split between `node.prop` and `node.system_properties` to separate user data from engine-managed properties.
- **Node Specifics**: Versioning code handles specific node updates, such as Glare node clamp inputs or Star node option changes.

Sources: [source/blender/blenkernel/intern/node.cc:21-22](), [source/blender/blenkernel/intern/node.cc:152-215]()

---

# Page: Node Tree Core and Versioning

# Node Tree Core and Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/startup/bl_operators/node.py
- scripts/startup/bl_ui/node_add_menu.py
- scripts/startup/bl_ui/node_add_menu_compositor.py
- scripts/startup/bl_ui/node_add_menu_geometry.py
- scripts/startup/bl_ui/node_add_menu_shader.py
- scripts/startup/bl_ui/space_node.py
- source/blender/blenkernel/BKE_node.hh
- source/blender/blenkernel/BKE_node_tree_interface.hh
- source/blender/blenkernel/BKE_node_tree_interface_convert.hh
- source/blender/blenkernel/CMakeLists.txt
- source/blender/blenkernel/intern/node.cc
- source/blender/blenkernel/intern/node_tree_interface.cc
- source/blender/blenkernel/intern/node_tree_structure_type_inferencing.cc
- source/blender/draw/engines/eevee/eevee_world.cc
- source/blender/editors/include/ED_node.hh
- source/blender/editors/interface/templates/interface_template_node_tree_interface.cc
- source/blender/editors/space_node/node_add.cc
- source/blender/editors/space_node/node_copy_util.cc
- source/blender/editors/space_node/node_group.cc
- source/blender/editors/space_node/node_intern.hh
- source/blender/editors/space_node/node_ops.cc
- source/blender/editors/space_node/node_relationships.cc
- source/blender/editors/space_node/node_tree_interface_ui.cc
- source/blender/editors/transform/transform_convert_node.cc
- source/blender/gpu/GPU_material.hh
- source/blender/gpu/intern/gpu_codegen.cc
- source/blender/gpu/intern/gpu_material.cc
- source/blender/gpu/intern/gpu_node_graph.cc
- source/blender/gpu/intern/gpu_node_graph.hh
- source/blender/gpu/intern/gpu_uniform_buffer.cc
- source/blender/gpu/metal/mtl_shader_interface_type.hh
- source/blender/makesdna/DNA_node_tree_interface_types.h
- source/blender/makesdna/DNA_node_types.h
- source/blender/makesdna/DNA_text_types.h
- source/blender/makesdna/DNA_world_types.h
- source/blender/makesrna/intern/rna_node_socket.cc
- source/blender/makesrna/intern/rna_node_tree_interface.cc
- source/blender/makesrna/intern/rna_nodetree.cc
- source/blender/nodes/CMakeLists.txt
- source/blender/nodes/NOD_register.hh
- source/blender/nodes/NOD_shader_nodes_inline.hh
- source/blender/nodes/NOD_socket.hh
- source/blender/nodes/composite/node_composite_tree.cc
- source/blender/nodes/function/CMakeLists.txt
- source/blender/nodes/geometry/CMakeLists.txt
- source/blender/nodes/geometry/node_geometry_tree.cc
- source/blender/nodes/intern/node_common.cc
- source/blender/nodes/intern/node_register.cc
- source/blender/nodes/intern/node_socket.cc
- source/blender/nodes/intern/shader_nodes_inline.cc
- source/blender/nodes/shader/node_shader_tree.cc
- source/blender/nodes/texture/node_texture_tree.cc
- tests/files/node_group/node_copy_operators.blend
- tests/python/bl_node_copy_operators.py

</details>



This document explains the core `bNodeTree`, `bNode`, and `bNodeSocket` DNA data structures, their RNA exposure to Python, the versioning system for backward compatibility, and the node tree update lifecycle. The node system forms the foundation for Blender's visual programming capabilities across shader, compositor, geometry, and texture editing workflows.

For information about the visual node editor interface and geometry nodes execution, see **2.2 Node Editor and Execution**.

## Core DNA Data Structures

The node system is built around DNA structures that are serializable to `.blend` files. The `bNodeTree` serves as the main container, holding collections of `bNode` objects connected via `bNodeLink` structures through their `bNodeSocket` endpoints.

### Node Tree DNA Layout

**Diagram: DNA Data Structure Hierarchy**

```mermaid
graph TB
    subgraph "DNA Structures (Serialized)"
        bNodeTree["bNodeTree<br/>DNA_node_types.h"]
        bNode["bNode<br/>DNA_node_types.h"]
        bNodeSocket["bNodeSocket<br/>DNA_node_types.h"]
        bNodeLink["bNodeLink<br/>DNA_node_types.h"]
        bNodeTreeInterface["bNodeTreeInterface<br/>DNA_node_tree_interface_types.h"]
    end
    
    subgraph "Runtime Structures (Non-Serialized)"
        bNodeTreeRuntime["bNodeTreeRuntime<br/>BKE_node_runtime.hh"]
        bNodeRuntime["bNodeRuntime<br/>BKE_node_runtime.hh"]
        bNodeSocketRuntime["bNodeSocketRuntime<br/>BKE_node_runtime.hh"]
    end
    
    subgraph "Type Definitions (Registration)"
        bNodeTreeType["bNodeTreeType<br/>BKE_node.hh"]
        bNodeType["bNodeType<br/>BKE_node.hh"]
        bNodeSocketType["bNodeSocketType<br/>BKE_node.hh"]
    end
    
    bNodeTree -- "runtime*" --> bNodeTreeRuntime
    bNodeTree -- "tree_interface" --> bNodeTreeInterface
    bNodeTree -- "nodes" --> bNode
    bNodeTree -- "links" --> bNodeLink
    
    bNode -- "runtime*" --> bNodeRuntime
    bNode -- "inputs/outputs" --> bNodeSocket
    bNode -- "typeinfo*" --> bNodeType
    
    bNodeSocket -- "runtime*" --> bNodeSocketRuntime
    bNodeSocket -- "typeinfo*" --> bNodeSocketType
    
    bNodeLink -- "fromsock/tosock*" --> bNodeSocket
```
Sources: [source/blender/makesdna/DNA_node_types.h:573-647](), [source/blender/blenkernel/intern/node.cc:145-152]()

The `bNodeTree` structure contains the node tree's ID data, type identifier, and collections of nodes and links. The `runtime` pointer holds transient caches that are rebuilt on file load.

| DNA Member | Type | Purpose |
|------------|------|---------|
| `id` | `ID` | Datablock identification and name |
| `type` | `int` | Tree type: `NTREE_SHADER`, `NTREE_COMPOSIT`, etc. |
| `nodes` | `ListBase` | Collection of `bNode` structures |
| `links` | `ListBase` | Collection of `bNodeLink` structures |
| `tree_interface` | `bNodeTreeInterface` | Input/output socket definitions |
| `runtime` | `bNodeTreeRuntime*` | Runtime cache (never serialized) |

Sources: [source/blender/makesdna/DNA_node_types.h:573-647]()

### bNode and bNodeSocket Structure

The `bNode` structure represents individual nodes in the tree. It includes a `typeinfo` pointer to its static definition and a `storage` pointer for node-specific parameters.

| DNA Member | Type | Purpose |
|------------|------|---------|
| `typeinfo` | `bNodeType*` | Type definition (set at load time) |
| `type_legacy` | `short` | Legacy integer type identifier |
| `idname` | `char[64]` | String identifier (e.g., "GeometryNodeMeshBoolean") |
| `identifier` | `int32_t` | Unique runtime identifier for this node instance |
| `inputs` | `ListBase` | Input sockets |
| `outputs` | `ListBase` | Output sockets |
| `storage` | `void*` | Node-specific storage data |
| `prop` | `IDProperty*` | Custom properties (User defined) |
| `system_properties` | `IDProperty*` | Properties managed by the system |
| `parent` | `bNode*` | Parent frame node |

Sources: [source/blender/makesdna/DNA_node_types.h:86-113](), [source/blender/makesdna/DNA_node_types.h:330-471]()

The `bNodeSocket` structure represents connection endpoints. Socket data types are defined by the `eNodeSocketDatatype` enum, including `SOCK_FLOAT`, `SOCK_VECTOR`, `SOCK_GEOMETRY`, etc.

Sources: [source/blender/makesdna/DNA_node_types.h:500-571]()

## RNA Exposure and Type Registration

The node system exposes its DNA structures to Python through the RNA system, enabling script-driven node tree manipulation and UI generation.

### RNA Type Registration Flow

**Diagram: RNA Type Registration Flow**

```mermaid
graph TD
    subgraph "C++ Type System"
        bNodeTreeType["bNodeTreeType<br/>NodeTreeTypeUndefined"]
        bNodeType["bNodeType<br/>NodeTypeUndefined"]
        bNodeSocketType["bNodeSocketType<br/>NodeSocketTypeUndefined"]
    end
    
    subgraph "RNA Definition"
        RNA_define["RNA_define.hh<br/>RNA definition macros"]
        rna_NodeTree_refine["rna_NodeTree_refine()<br/>Type refinement"]
        rna_Node_refine["rna_Node_refine()<br/>Node type refinement"]
    end
    
    subgraph "RNA Structs"
        RNA_NodeTree["RNA_NodeTree<br/>Base struct"]
        RNA_ShaderNodeTree["RNA_ShaderNodeTree<br/>Shader-specific"]
        RNA_GeometryNodeTree["RNA_GeometryNodeTree<br/>Geometry-specific"]
    end
    
    subgraph "Python Access"
        bpy_types["bpy.types<br/>Python module"]
        NodeTree_py["NodeTree Python class"]
    end
    
    bNodeTreeType --> RNA_define
    bNodeType --> RNA_define
    
    RNA_define --> rna_NodeTree_refine
    RNA_define --> rna_Node_refine
    
    rna_NodeTree_refine --> RNA_NodeTree
    RNA_NodeTree --> RNA_ShaderNodeTree
    RNA_NodeTree --> RNA_GeometryNodeTree
    
    RNA_NodeTree --> bpy_types
    bpy_types --> NodeTree_py
```
Sources: [source/blender/makesrna/intern/rna_nodetree.cc:53-79](), [source/blender/makesrna/intern/rna_nodetree.cc:81-104]()

The RNA system creates property definitions for each DNA member. Type refinement functions return specialized RNA types based on the tree's `type` field. Enums like `rna_enum_node_socket_data_type_items` provide the mapping for socket types in the UI and Python API.

Sources: [source/blender/makesrna/intern/rna_nodetree.cc:53-79](), [source/blender/makesrna/intern/rna_nodetree.cc:81-104]()

## Node Tree Lifecycle Management

Node tree management follows a structured lifecycle with distinct phases for initialization, copying, and cleanup.

### Node Tree Creation and Initialization

```mermaid
graph TD
    subgraph "Creation Flow"
        ntree_init_data["ntree_init_data()<br/>Initialize DNA data"]
        bNodeTreeRuntime_new["MEM_new&lt;bNodeTreeRuntime&gt;<br/>Allocate runtime"]
        tree_interface_init["tree_interface.init_data()<br/>Initialize interface"]
        ntree_set_typeinfo["ntree_set_typeinfo()<br/>Set type info"]
    end
    
    subgraph "Copy Flow"
        ntree_copy_data["ntree_copy_data()<br/>Deep copy operation"]
        socket_map["Map&lt;bNodeSocket*, bNodeSocket*&gt;<br/>Socket mapping"]
        node_copy_with_mapping["node_copy_with_mapping()<br/>Copy nodes"]
        update_node_parents["Update node parent pointers<br/>Fix relationships"]
    end
    
    ntree_init_data --> bNodeTreeRuntime_new
    ntree_init_data --> tree_interface_init
    ntree_init_data --> ntree_set_typeinfo
    
    ntree_copy_data --> socket_map
    ntree_copy_data --> node_copy_with_mapping
    ntree_copy_data --> update_node_parents
```
Sources: [source/blender/blenkernel/intern/node.cc:143-150](), [source/blender/blenkernel/intern/node.cc:152-248]()

The initialization process sets up both persistent DNA data and transient runtime caches. Copy operations maintain referential integrity through socket mapping tables and ensure node identifiers remain unique.

Sources: [source/blender/blenkernel/intern/node.cc:143-150](), [source/blender/blenkernel/intern/node.cc:152-248]()

## Versioning and Backward Compatibility

Blender maintains a robust versioning system to handle file format changes across releases.

### Version System Architecture

**Diagram: Versioning System Structure**

```mermaid
graph TB
    subgraph "Version Constants"
        BLENDER_VERSION["BLENDER_VERSION<br/>BKE_blender_version.h"]
        BLENDER_FILE_VERSION["BLENDER_FILE_VERSION<br/>Current file format"]
        BLENDER_FILE_MIN_VERSION["BLENDER_FILE_MIN_VERSION<br/>Minimum readable version"]
    end
    
    subgraph "Versioning Files"
        versioning_260["versioning_260.cc"]
        versioning_300["versioning_300.cc"]
        versioning_400["versioning_400.cc"]
        versioning_500["versioning_500.cc"]
    end
    
    subgraph "Iteration Macros"
        FOREACH_NODETREE_BEGIN["FOREACH_NODETREE_BEGIN(bmain, ntree, id_owner)<br/>Iterate all node trees"]
        FOREACH_NODETREE_END["FOREACH_NODETREE_END<br/>End iteration"]
    end
    
    subgraph "Node Versioning Helpers"
        node_socket_find["node_socket_find()<br/>Locate sockets"]
        ntree_update_tag_all["ntree_update_tag_all()<br/>Trigger rebuild"]
    end
    
    BLENDER_VERSION --> versioning_500
    versioning_500 --> FOREACH_NODETREE_BEGIN
    FOREACH_NODETREE_BEGIN --> node_socket_find
    FOREACH_NODETREE_BEGIN --> ntree_update_tag_all
    FOREACH_NODETREE_BEGIN --> FOREACH_NODETREE_END
```
Sources: [source/blender/blenkernel/BKE_blender_version.h:22-43](), [source/blender/blenloader/intern/versioning_500.cc:157-162]()

Versioning logic is spread across dedicated files in `source/blender/blenloader/intern/`. Each major release (e.g., 3.0, 4.0, 5.0) contains logic to migrate data structures, such as moving node properties to input sockets or renaming socket identifiers. For example, `version_system_idprops_nodes_generate` in `versioning_500.cc` handles `IDProperty` migration for nodes.

Sources: [source/blender/blenloader/intern/versioning_500.cc:152-163]()

## Node Tree Update Lifecycle

The node tree update system manages cache invalidation and rebuilding when the tree structure or properties change.

### Update Tagging and Propagation

The update system uses flags to track modifications at the tree, node, and socket levels. Update tags are applied using functions in `node_tree_update.cc`. These functions ensure that relevant runtime caches (like `topology_cache_mutex` and `tree_zones_cache_mutex`) are invalidated.

Sources: [source/blender/blenkernel/intern/node_tree_update.cc:1-100](), [source/blender/blenkernel/intern/node.cc:235-236]()

### Internal Linkage and Socket Syncing

For complex nodes (like group nodes or math nodes), the system maintains "internal links" to define how data flows through the node for UI features like muted node bypass. The priority of these links is determined by socket data types and the `NodeDeclaration`.

Sources: [source/blender/blenkernel/intern/node_tree_update.cc:111-207](), [source/blender/nodes/intern/node_declaration.cc:1-50]()

## Runtime Data Organization

Runtime data provides efficient access patterns and caches computed information that is not suitable for serialization.

### bNodeTreeRuntime Layout

The `bNodeTreeRuntime` structure caches tree-wide information:

| Member | Purpose |
|--------|---------|
| `nodes_by_id` | O(1) node lookup by identifier [source/blender/blenkernel/intern/node.cc:169]() |
| `previews` | Node preview images (Shader/Compositor) |
| `index_in_tree` | Per-node index for fast array lookups [source/blender/blenkernel/intern/node.cc:180]() |

Sources: [source/blender/blenkernel/intern/node.cc:164-183](), [source/blender/blenkernel/BKE_node_runtime.hh:1-50]()

### Storage and Serialization

When writing `.blend` files, the `BlendWriter` system handles node-specific data. `write_node_socket_default_value` ensures that socket-specific values (like floats or vectors) are correctly serialized into the file block.

Sources: [source/blender/blenkernel/intern/node.cc:127-128]()

---

# Page: Node Editor and Execution

# Node Editor and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/startup/bl_ui/space_outliner.py
- source/blender/blenkernel/BKE_compute_context_cache.hh
- source/blender/blenkernel/BKE_compute_contexts.hh
- source/blender/blenkernel/BKE_node_runtime.hh
- source/blender/blenkernel/BKE_packedFile.hh
- source/blender/blenkernel/BKE_volume_grid_multi_function_eval.hh
- source/blender/blenkernel/intern/bake_geometry_nodes_modifier.cc
- source/blender/blenkernel/intern/bake_geometry_nodes_modifier_pack.cc
- source/blender/blenkernel/intern/compute_contexts.cc
- source/blender/blenkernel/intern/node_runtime.cc
- source/blender/blenkernel/intern/node_tree_reference_lifetimes.cc
- source/blender/blenkernel/intern/node_tree_update.cc
- source/blender/blenkernel/intern/volume_grid_multi_function_eval.cc
- source/blender/blenlib/BLI_bit_group_vector.hh
- source/blender/blenlib/tests/BLI_bit_group_vector_test.cc
- source/blender/blenloader/intern/versioning_503.cc
- source/blender/compositor/intern/group_node_operation.cc
- source/blender/editors/geometry/node_group_operator.cc
- source/blender/editors/include/ED_node_c.hh
- source/blender/editors/object/object_bake_simulation.cc
- source/blender/editors/object/object_relations.cc
- source/blender/editors/render/render_internal.cc
- source/blender/editors/space_image/space_image.cc
- source/blender/editors/space_node/CMakeLists.txt
- source/blender/editors/space_node/drawnode.cc
- source/blender/editors/space_node/node_compositor_job.cc
- source/blender/editors/space_node/node_draw.cc
- source/blender/editors/space_node/node_edit.cc
- source/blender/editors/space_node/node_gizmo.cc
- source/blender/editors/space_node/node_socket_tooltip.cc
- source/blender/editors/space_node/space_node.cc
- source/blender/editors/util/ed_viewer_path.cc
- source/blender/freestyle/intern/blender_interface/FRS_freestyle.cpp
- source/blender/freestyle/intern/system/RenderMonitor.h
- source/blender/geometry/intern/add_curves_on_mesh.cc
- source/blender/makesdna/DNA_modifier_types.h
- source/blender/makesdna/DNA_space_enums.h
- source/blender/makesdna/DNA_space_types.h
- source/blender/makesrna/intern/rna_modifier.cc
- source/blender/makesrna/intern/rna_space.cc
- source/blender/modifiers/intern/MOD_explode.cc
- source/blender/modifiers/intern/MOD_nodes.cc
- source/blender/nodes/NOD_compositor_gizmos.hh
- source/blender/nodes/NOD_geometry_nodes_execute.hh
- source/blender/nodes/NOD_geometry_nodes_lazy_function.hh
- source/blender/nodes/NOD_node_declaration.hh
- source/blender/nodes/NOD_socket_usage_inference.hh
- source/blender/nodes/NOD_socket_value_inference.hh
- source/blender/nodes/function/nodes/node_fn_format_string.cc
- source/blender/nodes/geometry/include/NOD_geo_bake.hh
- source/blender/nodes/geometry/include/NOD_geo_closure_to_list.hh
- source/blender/nodes/geometry/include/NOD_geo_field_to_list.hh
- source/blender/nodes/geometry/nodes/node_geo_attribute_capture.cc
- source/blender/nodes/geometry/nodes/node_geo_closure.cc
- source/blender/nodes/geometry/nodes/node_geo_combine_bundle.cc
- source/blender/nodes/geometry/nodes/node_geo_enable_output.cc
- source/blender/nodes/geometry/nodes/node_geo_evaluate_closure.cc
- source/blender/nodes/geometry/nodes/node_geo_field_to_grid.cc
- source/blender/nodes/geometry/nodes/node_geo_field_to_list.cc
- source/blender/nodes/geometry/nodes/node_geo_repeat.cc
- source/blender/nodes/geometry/nodes/node_geo_separate_bundle.cc
- source/blender/nodes/geometry/nodes/node_geo_viewer.cc
- source/blender/nodes/intern/compositor_gizmos.cc
- source/blender/nodes/intern/compositor_nodes_srna.cc
- source/blender/nodes/intern/dependencies.cc
- source/blender/nodes/intern/geometry_nodes_caller_ui.cc
- source/blender/nodes/intern/geometry_nodes_closure_zone.cc
- source/blender/nodes/intern/geometry_nodes_foreach_geometry_element_zone.cc
- source/blender/nodes/intern/geometry_nodes_gizmos.cc
- source/blender/nodes/intern/geometry_nodes_lazy_function.cc
- source/blender/nodes/intern/geometry_nodes_repeat_zone.cc
- source/blender/nodes/intern/geometry_nodes_srna.cc
- source/blender/nodes/intern/inverse_eval.cc
- source/blender/nodes/intern/node_declaration.cc
- source/blender/nodes/intern/partial_eval.cc
- source/blender/nodes/intern/socket_usage_inference.cc
- source/blender/nodes/intern/socket_value_inference.cc
- source/blender/nodes/intern/volume_grid_function_eval.cc
- source/blender/nodes/shader/materialx/node_item.cc
- source/blender/nodes/shader/materialx/node_item.h
- source/blender/nodes/shader/materialx/node_parser.cc
- source/blender/render/RE_compositor.hh
- source/blender/render/RE_pipeline.h
- source/blender/render/intern/pipeline.cc
- source/blender/render/intern/pipeline.hh
- source/blender/render/intern/render_types.cc
- source/blender/render/intern/render_types.h
- tests/files/modeling/geometry_nodes/closure/closure_capture_geometry.blend
- tests/files/modeling/geometry_nodes/closure/closure_to_list_anonymous_attributes.blend
- tests/files/modeling/geometry_nodes/closure/passed_in_anonymous_attribute.blend
- tests/files/modeling/geometry_nodes/closure/recursive_closure.blend
- tests/files/modeling/geometry_nodes/list/closure_to_list.blend
- tests/files/modeling/geometry_nodes/utilities/format_string_unescaped_brace.blend
- tests/python/bl_node_tool.py

</details>



This document covers the `SpaceNode` editor for visual node editing, the node drawing system, and the execution engines, with a primary focus on the Geometry Nodes lazy function framework, physics integration, and Compositor execution.

## Node Editor UI Architecture

The node editor is implemented as a standard Blender space (`SpaceNode`), managing the visual representation and user interaction with node trees.

### SpaceNode and Runtime State

The `SpaceNode` struct defines the persistent state of a node editor instance, while `SpaceNode_Runtime` handles non-persistent UI state like cursor positions and active link dragging.

| Entity | Role | Source |
| :--- | :--- | :--- |
| `SpaceNode` | Persistent editor data (tree type, pinned ID, view offsets). | [source/blender/makesdna/DNA_space_types.h:894-964]() |
| `SpaceNode_Runtime` | Transient UI state (link dragging, aspect ratio). | [source/blender/blenkernel/BKE_node_runtime.hh:100-146]() |
| `TreeDrawContext` | Context passed during drawing to cache logs, errors, and previews. | [source/blender/editors/space_node/node_draw.cc:126-180]()

Sources:
[source/blender/blenkernel/BKE_node_runtime.hh]()
[source/blender/editors/space_node/node_draw.cc]()
[source/blender/makesdna/DNA_space_types.h]()

### Node Drawing System

Drawing is managed in `node_draw.cc`. The system utilizes a `TreeDrawContext` to pass information about execution logs, errors, and previews across functions.

**Node Editor Drawing Pipeline**
```mermaid
graph TD
    subgraph "Editor Drawing Entry"
        node_draw_space["node_draw_space()"]
        node_uiblocks_init["node_uiblocks_init()"]
    end

    subgraph "Node Layout & Widgets"
        node_update_basis["node_update_basis()"]
        node_draw_buttons["node_draw_buttons()"]
        node_draw_extra_info["node_draw_extra_info()"]
    end

    subgraph "Socket Rendering"
        node_socket_add_tooltip_in_node_editor["node_socket_add_tooltip_in_node_editor()"]
        node_socket_draw["node_socket_draw()"]
        node_socket_color_get["node_socket_color_get()"]
    end

    node_draw_space --> node_uiblocks_init
    node_uiblocks_init --> node_update_basis
    node_update_basis --> node_draw_buttons
    node_update_basis --> node_draw_extra_info
    node_update_basis --> node_socket_draw
    node_socket_draw --> node_socket_color_get
    node_socket_draw --> node_socket_add_tooltip_in_node_editor
```
Sources: [source/blender/editors/space_node/node_draw.cc:359-378](), [source/blender/editors/space_node/node_draw.cc:323-345](), [source/blender/editors/space_node/node_draw.cc:126-180](), [source/blender/editors/space_node/node_draw.cc:201-201](), [source/blender/editors/space_node/node_socket_tooltip.cc:24-24]()

## Execution Engines

Blender utilizes different execution models depending on the node tree type. Geometry Nodes use a "Lazy Function" graph, while the Compositor uses a job-based system.

### Geometry Nodes: Lazy Functions

The Geometry Nodes engine converts a `bNodeTree` into a `blender::nodes::lf::LazyFunctionGraph`. This allows for partial evaluation where only nodes required for the requested output are executed.

**Geometry Nodes Lazy Function Graph Construction and Execution**
```mermaid
graph TD
    subgraph "Translation Layer"
        bNodeTree["bNodeTree (DNA)"]
        GraphBuilder["ensure_geometry_nodes_lazy_function_graph()"]
        LFGraph["lf::LazyFunctionGraph"]
    end

    subgraph "Node Wrappers"
        LazyNode["LazyFunctionForGeometryNode"]
        LazyMultiInput["LazyFunctionForMultiInput"]
        LazyZone["LazyFunctionForZone"]
    end

    subgraph "Execution"
        GraphExecutor["lf::GraphExecutor"]
        GeoExec["geometry_node_execute()"]
    end

    bNodeTree --> GraphBuilder
    GraphBuilder --> LFGraph
    LFGraph --> LazyNode
    LFGraph --> LazyMultiInput
    LFGraph --> LazyZone
    LazyNode --> GraphExecutor
    GraphExecutor --> GeoExec
```
Sources: [source/blender/nodes/intern/geometry_nodes_lazy_function.cc:8-21](), [source/blender/nodes/intern/geometry_nodes_lazy_function.cc:123-185](), [source/blender/nodes/intern/geometry_nodes_lazy_function.cc:306-335]()

#### Socket Usage Inference
To optimize execution, the system infers which sockets are "used" or "disabled" before full evaluation. This is handled by the `SocketUsageInferencerImpl` class.

- **Usage Task:** `is_socket_used()` determines if a socket's value contributes to any active output by traversing the graph backwards from outputs. [source/blender/nodes/intern/socket_usage_inference.cc:120-147]()
- **Disabled State:** `is_disabled_output()` checks if a socket is logically disabled (e.g., via a Switch node [source/blender/nodes/geometry/nodes/node_geo_switch.cc](), Index Switch node [source/blender/nodes/geometry/nodes/node_geo_index_switch.cc](), or Menu Switch node [source/blender/nodes/geometry/nodes/node_geo_menu_switch.cc]()) or if it belongs to an unavailable link cycle. [source/blender/nodes/intern/socket_usage_inference.cc:164-185]()
- **Muting:** The inferencer can optionally ignore top-level node muting when computing UI visibility (grayed-out sockets). [source/blender/nodes/intern/socket_usage_inference.cc:75-78]()
Sources: [source/blender/nodes/intern/socket_usage_inference.cc:31-89]()

#### Geometry Nodes Bundles, Closures, and Simulation Zones

Geometry Nodes utilize a sophisticated system for managing data flow and state, including bundles, closures, and simulation zones.

##### Bundles
Bundles (`blender::nodes::FlatBundleType`, `blender::nodes::NestedBundleType`) group related data attributes. They are used extensively for physics simulations.

- **Definition:** Bundles are registered with `BundleTypeRegistry`. For example, the XPBD Solver defines a "Blender.XPBDSolverWorld" nested bundle. [source/blender/nodes/geometry/nodes/node_geo_xpbd_solver.cc:104-107]()
- **Usage:** Nodes like "Combine Bundle" (`node_geo_combine_bundle.cc`) and "Separate Bundle" (`node_geo_separate_bundle.cc`) allow manual manipulation of these collections. [source/blender/nodes/geometry/nodes/node_geo_combine_bundle.cc:11-30](), [source/blender/nodes/geometry/nodes/node_geo_separate_bundle.cc:11-30]()
Sources: [source/blender/nodes/intern/geometry_nodes_bundle.cc](), [source/blender/nodes/NOD_geometry_nodes_bundle.hh]()

##### Closures
Closures (`blender::nodes::GeometryNodesClosure`) represent deferred computations or functions passed through the tree.

- **Evaluation:** The `node_geo_evaluate_closure.cc` node triggers the execution of these deferred operations. [source/blender/nodes/geometry/nodes/node_geo_evaluate_closure.cc:12-40]()
- **Creation:** `ClosureZoneValue` is used internally during shader node inlining to represent a closure zone. [source/blender/nodes/intern/shader_nodes_inline.cc:97-99]()
Sources: [source/blender/nodes/geometry/nodes/node_geo_closure.cc](), [source/blender/nodes/intern/geometry_nodes_closure_zone.cc]()

##### Simulation Zones
Simulation zones (`bke::bNodeTreeZone`) define iterative processes.

- **Structure:** Managed by `bNodeTreeZones` in the node tree runtime. [source/blender/blenkernel/intern/node_tree_zones.cc:10-40]()
- **Lazy Function Conversion:** During graph construction, zones are converted into specialized `LazyFunctionForZone` instances to manage state across iterations. [source/blender/nodes/intern/geometry_nodes_lazy_function.cc:8-21]()
- **Preserved Zones:** `PreservedZone` is a concept used during shader node inlining to handle zones that are not immediately inlined. `preserved_repeat_zone_iteration` is a special value indicating a preserved repeat zone. [source/blender/nodes/intern/shader_nodes_inline.cc:189-201]()
Sources: [source/blender/nodes/geometry/nodes/node_geo_simulation.cc](), [source/blender/nodes/geometry/nodes/node_geo_repeat.cc]()

#### XPBD Physics Solver Node
The XPBD (eXtended Position-Based Dynamics) Solver node (`node_geo_xpbd_solver.cc`) uses bundles to represent the physical world state.

- **Data Bundles:** It defines bundles for `DampingBundle`, `MeshColliderBundle`, and `PinPositionBundle`. [source/blender/nodes/geometry/nodes/node_geo_xpbd_solver.cc:88-98]()
- **Solver Logic:** The node manages constraints (e.g., `RodStretchShearConstraint`) and processes them over "Substeps" and "Constraint Iterations". [source/blender/nodes/geometry/nodes/node_geo_xpbd_solver.cc:110-145]()
Sources: [source/blender/nodes/geometry/nodes/node_geo_xpbd_solver.cc]()

### Compositor Execution

The Compositor execution manages execution contexts and result caching.

- **Context Management:** `blender::render::Context` manages render data and GPU/CPU backend selection. [source/blender/render/intern/compositor.cc:92-136]()
- **Result Writing:** Compositing results are transferred to `RenderResult` image buffers, handling GPU texture reads if necessary. [source/blender/render/intern/compositor.cc:173-211]()
- **Node Operations:** Each compositor node has a corresponding `NodeOperation` (e.g., `CombineBundleOperation` for the Combine Bundle node [source/blender/nodes/geometry/nodes/node_geo_combine_bundle.cc:176-200]()) that defines its execution logic.
- **Interactive Compositor Renders:** `RenderGlobal.interactive_compositor_renders` stores special renders for interactive compositing, allowing a persistent dedicated GPU context. [source/blender/render/intern/pipeline.cc:145-148]()
Sources: [source/blender/render/intern/compositor.cc](), [source/blender/render/intern/pipeline.cc:145-148]()

## Tree Navigation and Context

The editor maintains a "Tree Path" to handle nested node groups.

| Function | Description | Source |
| :--- | :--- | :--- |
| `ED_node_tree_push` | Navigates into a node group, adding it to the `treepath`. | [source/blender/editors/space_node/space_node.cc:127-168]() |
| `ED_node_tree_pop` | Returns to the parent node tree. | [source/blender/editors/space_node/space_node.cc:170-198]() |
| `snode_set_context` | Updates the active `ntree` based on editor mode (Shader, Geo, etc.). | [source/blender/editors/space_node/node_edit.cc:191-233]() |
Sources: [source/blender/editors/space_node/space_node.cc](), [source/blender/editors/space_node/node_edit.cc]()

## Interaction and Operators

### Group and Tool Operators
- **Edit Group:** `NODE_OT_group_edit` pushes or pops the tree stack. [source/blender/editors/space_node/node_group.cc:176-192]()
- **Geometry Node Tools:** Registered as operators via `OperatorTypeData`, allowing node groups to behave like built-in tools. `WM_operator_idname_ok_or_report` validates the operator ID name. [source/blender/editors/geometry/node_group_operator.cc:121-146](), [source/blender/editors/geometry/node_group_operator.cc:200-216]()
Sources: [source/blender/editors/space_node/node_group.cc](), [source/blender/editors/geometry/node_group_operator.cc]()

### Modifier Integration
The Nodes Modifier (`NodesModifierData`) serves as a primary caller for geometry node trees.
- **UI Search:** `layer_name_search_update_fn` suggests attribute names by searching the execution log's `ValueLog`. [source/blender/nodes/intern/geometry_nodes_caller_ui.cc:174-199]()
- **Dependencies:** `update_depsgraph` gathers dependencies for the modifier, including linked node groups, objects, collections, and other IDs. [source/blender/modifiers/intern/MOD_nodes.cc:171-219]()
- **RNA Definition:** The `rna_enum_object_modifier_type_items` array defines the RNA properties for various modifiers, including `eModifierType_Nodes` for Geometry Nodes. [source/blender/makesrna/intern/rna_modifier.cc:168]()
Sources: [source/blender/nodes/intern/geometry_nodes_caller_ui.cc](), [source/blender/modifiers/intern/MOD_nodes.cc](), [source/blender/makesrna/intern/rna_modifier.cc]()

---

# Page: User Interface Framework

# User Interface Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/blender/editors/include/UI_interface_c.hh
- source/blender/editors/include/UI_interface_layout.hh
- source/blender/editors/interface/CMakeLists.txt
- source/blender/editors/interface/buttons/interface_textbox.cc
- source/blender/editors/interface/buttons/interface_textbox.hh
- source/blender/editors/interface/interface.cc
- source/blender/editors/interface/interface_handlers.cc
- source/blender/editors/interface/interface_intern.hh
- source/blender/editors/interface/interface_layout.cc
- source/blender/editors/interface/interface_ops.cc
- source/blender/editors/interface/interface_panel.cc
- source/blender/editors/interface/interface_query.cc
- source/blender/editors/interface/interface_widgets.cc
- source/blender/editors/interface/regions/interface_region_color_picker.cc
- source/blender/editors/interface/regions/interface_region_menu_pie.cc
- source/blender/editors/interface/regions/interface_region_menu_popup.cc
- source/blender/editors/interface/regions/interface_region_popover.cc
- source/blender/editors/interface/regions/interface_region_popup.cc
- source/blender/editors/interface/templates/interface_template_color_picker.cc
- source/blender/editors/interface/templates/interface_template_filepath.cc
- source/blender/makesrna/intern/rna_ui_api.cc

</details>



## Purpose and Scope

This document describes Blender's core User Interface (UI) Framework, the foundation for all interactive UI elements in the application. The framework encompasses the Layout/Block/Button creation system, event handling and state management, screen/window/area organization, and user preferences storage.

For detailed coverage of specific subsystems, see:
- [Layout and Event Handling](#3.1) — Detail the UI widget system (Button, Layout, Block, Panel), tooltips, tree/grid views, event handling pipeline, and how user interactions are processed.
- [GHOST and Window Management](#3.2) — Explain the GHOST abstraction layer for OS-specific windowing, input handling, drag & drop, and the Window Manager's event/operator system.
- [Screen and Area Management](#3.3) — Document the screen layout system (bScreen, ScrArea, ARegion), dynamic splitting/joining, workspaces, and the Outliner/File Browser editors.
- [User Preferences and Themes](#3.4) — Cover the user preferences system (UserDef), theme management, RNA exposure, color/curve widgets, and versioning of settings.

This page provides the architectural overview connecting these subsystems.

---

## Architecture Overview

The UI Framework consists of several interconnected layers that manage the full lifecycle of user interface elements, from Python-defined layouts to GPU-accelerated widget rendering.

### System Architecture

```mermaid
graph TD
    subgraph "Python Layer"
        SpaceScripts["space_userpref.py<br/>USERPREF_PT_navigation_bar"]
        LayoutAPI["UI_interface_layout.hh<br/>layout.prop()"]
    end
    
    subgraph "C++ Interface Core"
        Block["ui::Block<br/>UI_interface_c.hh<br/>Button container"]
        Button["ui::Button<br/>interface_intern.hh<br/>Individual UI element"]
        Layout["ui::Layout<br/>interface_layout.cc<br/>LayoutRow/LayoutColumn"]
        HandleButtonData["HandleButtonData<br/>interface_handlers.cc<br/>Interaction state"]
        WidgetStyle["ui::WidgetStyle<br/>interface_widgets.cc<br/>Visual style"]
    end
    
    subgraph "Screen Management"
        bScreen["bScreen<br/>DNA_screen_types.h"]
        ScrArea["ScrArea<br/>DNA_screen_types.h<br/>Editor Area"]
        ARegion["ARegion<br/>DNA_screen_types.h<br/>UI Region"]
    end
    
    subgraph "Event System"
        GHOST_ISystem["GHOST_ISystem<br/>GHOST_ISystem.hh<br/>OS Abstraction"]
        wmEvent["wmEvent<br/>WM_types.hh<br/>Input Event"]
        WM_api["WM_api.hh<br/>Window Manager API"]
        RegionHandler["handle_region_semi_modal_buttons<br/>interface_handlers.cc"]
    end
    
    subgraph "Data & Preferences"
        UserDef["UserDef<br/>DNA_userdef_types.h<br/>User Preferences"]
        RNA["PointerRNA/PropertyRNA<br/>RNA_access.hh<br/>Data API"]
    end
    
    SpaceScripts -->|defines| LayoutAPI
    LayoutAPI -->|instantiates| Layout
    Layout -->|populates| Block
    Block -->|contains| Button
    Button -->|styled by| WidgetStyle
    
    Button -->|binds to| RNA
    RNA -->|accesses| UserDef
    
    GHOST_ISystem -->|generates| wmEvent
    wmEvent -->|dispatched by| WM_api
    WM_api -->|dispatches to| RegionHandler
    RegionHandler -->|updates| HandleButtonData
    
    bScreen -->|contains| ScrArea
    ScrArea -->|contains| ARegion
    ARegion -->|owns| Block
```

**Figure: UI Framework Architecture** - Core data structures and their relationships. Layouts populate Blocks with Buttons, which bind to RNA data. Events are dispatched through the Window Manager to UI handlers.
Sources: [source/blender/editors/interface/interface_layout.cc:84-124](), [source/blender/editors/interface/interface_intern.hh:195-250](), [source/blender/editors/interface/interface_handlers.cc:163-181](), [source/blender/editors/include/UI_interface_c.hh:84-93](), [source/blender/makesdna/DNA_screen_types.h](), [source/blender/makesdna/DNA_userdef_types.h](), [source/blender/windowmanager/WM_api.hh](), [source/blender/windowmanager/WM_types.hh](), [source/blender/GHOST/GHOST_ISystem.hh](), [source/blender/editors/interface/interface_widgets.cc:75-126]()

---

## Button System

The button system is the fundamental building block of Blender's UI. Every interactive element (buttons, sliders, text fields, etc.) is represented as a `Button` structure contained within a `Block`.

### Core Data Structures

*   **ui::Button**: Represents an individual UI element. It holds information about its type, visual appearance, and associated data or actions.
    *   `type`: An enum `ButtonType` defining the button's visual and functional style (e.g., `BUT_TOGGLE`, `BUT_NUM`, `BUT_MENU`). [source/blender/editors/interface/interface_intern.hh:204]()
    *   `flag`: A bitmask `int64_t` containing various states like `UI_SELECT` (pressed), `UI_HOVER` (mouse over), `UI_HIDDEN`. [source/blender/editors/interface/interface_intern.hh:199](), [source/blender/editors/interface/interface_intern.hh:82-108]()
    *   `rect`: An `rctf` defining the button's bounding box in block-relative coordinates. [source/blender/editors/interface/interface_intern.hh:235]()
    *   `str`: A `std::string` for the button's display text. [source/blender/editors/interface/interface_intern.hh:229]()
    *   `poin`: A `char *` pointer, often to an RNA property, which the button manipulates. [source/blender/editors/interface/interface_intern.hh:237]()
    *   `apply_func`, `func`: Function pointers for custom button behavior. [source/blender/editors/interface/interface_intern.hh:243-250]()

*   **ui::Block**: A container for a group of related `Button`s. It manages the overall behavior and rendering of its contained UI elements.
    *   `flag`: A bitmask `int` with flags like `BLOCK_LOOP` (for modal popups), `BLOCK_KEEP_OPEN`, `BLOCK_MOVEMOUSE_QUIT`. [source/blender/editors/include/UI_interface_c.hh:157-219]()
    *   `buttons`: A `ListBase` of `Button`s. [source/blender/editors/interface/interface_intern.hh:239]()
    *   `winmat`: A 4x4 matrix for coordinate transformations within the block. [source/blender/editors/interface/interface.cc:130]()

*   **ui::Layout**: An abstract base class for organizing UI elements. Concrete implementations like `LayoutRow` and `LayoutColumn` define how child items are arranged.
    *   `type_`: An `ItemType` enum indicating the layout strategy (e.g., `LayoutRow`, `LayoutColumn`, `LayoutOverlap`). [source/blender/editors/interface/interface_layout.cc:104-129]()
    *   `root_`: A pointer to the `LayoutRoot` which holds global layout context. [source/blender/editors/interface/interface_layout.cc:200]()
    *   `items_`: A `Vector<Item *>` of `Item`s (which can be `Button`s or other `Layout`s). [source/blender/editors/interface/interface_layout.cc:130]()

**Sources:** [source/blender/editors/interface/interface_intern.hh:195-250](), [source/blender/editors/interface/interface_layout.cc:84-255](), [source/blender/editors/include/UI_interface_c.hh:93-219](), [source/blender/editors/interface/interface.cc:130]()

### Button Creation Flow

```mermaid
sequenceDiagram
    participant RNA_API as rna_ui_api.cc<br/>rna_uiItemR
    participant Layout as ui::Layout<br/>interface_layout.cc
    participant RNA as RNA_struct_find_property<br/>RNA_access.hh
    participant Block as ui::Block<br/>interface.cc
    participant Button as ui::Button<br/>interface_intern.hh
    
    RNA_API->>Layout: `layout.prop(ptr, propname)` [source/blender/makesrna/intern/rna_ui_api.cc:174-192]()
    Layout->>RNA: Query `PropertyRNA` metadata for `propname` [source/blender/makesrna/intern/rna_ui_api.cc:195]()
    RNA-->>Layout: Returns `PropertyRNA` (type, subtype, min/max, etc.)
    Layout->>Layout: Determines appropriate `ButtonType`
    Layout->>Block: `layout_add_but(layout, but)` [source/blender/editors/interface/interface_layout.cc:179]()
    Block->>Button: Allocates and initializes `ui::Button`
    Button-->>Block: New `ui::Button` instance
    Block-->>Layout: `ui::Button` added to layout's item list
```

**Figure: Button Creation Sequence** - RNA-based creation triggers C++ logic that queries property metadata to instantiate specific button types.
Sources: [source/blender/editors/interface/interface_layout.cc:177-185](), [source/blender/editors/interface/interface.cc:84-93](), [source/blender/makesrna/intern/rna_ui_api.cc](), [source/blender/makesrna/RNA_access.hh]()

---

## Event Handling and Interaction

Button interaction is managed through a semi-modal state machine that handles the lifecycle from mouse hover to value commitment. The `wmEvent` structure carries input data, which is processed by the Window Manager and dispatched to UI handlers.

### Interaction Logic
- **Event Dispatch**: The `wm_event_system.cc` module receives raw events from GHOST and dispatches them. [source/blender/windowmanager/intern/wm_event_system.cc:185-198]()
- **Hovering**: The `UI_HOVER` flag in `ButtonFlagInternal` indicates when a button is under the mouse cursor, triggering visual feedback. [source/blender/editors/interface/interface_intern.hh:93]()
- **Activation**: User interactions (e.g., mouse clicks) are processed by functions like `handle_region_semi_modal_buttons`, which determines the target button and initiates its action. [source/blender/editors/interface/interface_handlers.cc:194]()
- **Editing**: For numerical inputs, features like `USE_DRAG_MULTINUM` allow dragging multiple number buttons simultaneously. Text input fields use `TextEdit` structures for managing cursor position and selection. [source/blender/editors/interface/interface_handlers.cc:106](), [source/blender/editors/interface/interface_handlers.cc:164]()
- **Exit Logic**: The `do_but_EXIT` function is responsible for finalizing button actions, committing values, and cleaning up interaction states. [source/blender/editors/interface/interface_handlers.cc:166]()
- **Modal Behavior**: `Block` flags like `BLOCK_LOOP` and `BLOCK_MOVEMOUSE_QUIT` control the modal behavior of popups and menus, including keyboard navigation and dismissal rules. [source/blender/editors/include/UI_interface_c.hh:157-219]()

**Sources:** [source/blender/editors/interface/interface_handlers.cc:87-217](), [source/blender/editors/interface/interface_intern.hh:82-108](), [source/blender/windowmanager/intern/wm_event_system.cc:185-198](), [source/blender/editors/include/UI_interface_c.hh:157-219]()

---

## Layout Engine

The layout engine automatically positions and sizes UI elements based on hierarchical rules. Layout happens in two phases: estimation (calculate sizes) and resolution (assign positions).

### Layout Types

| Class | ItemType | Description |
|-------|----------|-------------|
| `LayoutRow` | `ItemType::LayoutRow` | Arranges items horizontally. [source/blender/editors/interface/interface_layout.cc:207]() |
| `LayoutColumn` | `ItemType::LayoutColumn` | Stacks items vertically. [source/blender/editors/interface/interface_layout.cc:215]() |
| `LayoutGridFlow` | `ItemType::LayoutGridFlow` | Arranges items in a grid, flowing to new rows/columns as needed. [source/blender/editors/interface/interface_layout.cc:113]() |
| `LayoutOverlap` | `ItemType::LayoutOverlap` | Allows items to be layered on top of each other. [source/blender/editors/interface/interface_layout.cc:228]() |
| `LayoutRadial` | `ItemType::LayoutRadial` | Used for pie menus, arranging items radially. [source/blender/editors/interface/interface_layout.cc:236]()
| `LayoutAbsolute` | `ItemType::LayoutAbsolute` | Positions items using absolute coordinates. [source/blender/editors/interface/interface_layout.cc:112]()

### Resolution Process
1.  **Estimation**: The `estimate_impl()` method for each `Layout` type calculates the minimum required width and height based on its child items. This phase determines the ideal size without committing to final positions. [source/blender/editors/interface/interface_layout.cc:211]()
2.  **Resolution**: The `resolve_impl()` method then takes the estimated sizes and the available space to calculate the final `x`, `y`, `w`, `h` coordinates for all child `Button`s and nested `Layout`s. These coordinates are applied to the `rect` member of each `Button`. [source/blender/editors/interface/interface_layout.cc:212]()

**Sources:** [source/blender/editors/interface/interface_layout.cc:99-255]()

---

## User Preferences and Themes

User settings and visual styles are centralized in the `UserDef` structure and theme definitions, providing a customizable experience.

*   **UserDef**: This is the root structure (`DNA_userdef_types.h`) that holds all user preferences, including interface scaling (`U.widget_unit`), input settings, and a list of available themes. [source/blender/makesdna/DNA_userdef_types.h:31]()
*   **Themes**: Visual themes are managed through `bTheme` structures. Blender includes a versioning system (`versioning_userdef.cc`) to ensure that themes remain compatible and are updated correctly across different Blender versions, handling changes like new color definitions for specific UI elements (e.g., sequencer or node editor). [source/blender/blenloader/intern/versioning_userdef.cc:71-212]()
*   **Preferences UI**: The user preferences interface itself is largely defined in Python scripts (e.g., `bl_ui/space_userpref.py`). These scripts organize settings into logical sections like "Interface", "Viewport", and "System", using the UI layout system to present the `UserDef` properties. [source/blender/scripts/startup/bl_ui/space_userpref.py:23-90]()
*   **RNA Exposure**: All user preferences stored in `UserDef` are exposed to the UI and Python API through Blender's RNA (Runtime New API) system. The `rna_userdef.cc` file defines the RNA properties and structures that allow the UI to read and modify these settings. [source/blender/makesrna/intern/rna_userdef.cc:10]()

**Sources:** [source/blender/makesdna/DNA_userdef_types.h:31](), [source/blender/blenloader/intern/versioning_userdef.cc:71-212](), [source/blender/makesrna/intern/rna_userdef.cc:44-79]()

---

# Page: Layout and Event Handling

# Layout and Event Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/blender/animrig/ANIM_armature.hh
- source/blender/blenfont/BLF_api.hh
- source/blender/blenfont/BLF_enums.hh
- source/blender/blenfont/CMakeLists.txt
- source/blender/blenfont/intern/blf.cc
- source/blender/blenfont/intern/blf_default.cc
- source/blender/blenfont/intern/blf_font.cc
- source/blender/blenfont/intern/blf_glyph.cc
- source/blender/blenfont/intern/blf_glyph_curves.cc
- source/blender/blenfont/intern/blf_internal.hh
- source/blender/blenfont/intern/blf_internal_types.hh
- source/blender/blenfont/intern/blf_thumbs.cc
- source/blender/blenfont/tests/BLF_tests.cc
- source/blender/blenkernel/intern/blendfile.cc
- source/blender/blenkernel/intern/image_gen.cc
- source/blender/blenlib/BLI_math_color_c.hh
- source/blender/blenlib/intern/math_color.cc
- source/blender/blenlib/intern/math_color_inline.cc
- source/blender/blenlib/tests/BLI_math_color_test.cc
- source/blender/editors/armature/bone_collections.cc
- source/blender/editors/armature/pose_select.cc
- source/blender/editors/asset/intern/asset_ui_utils.cc
- source/blender/editors/include/UI_abstract_view.hh
- source/blender/editors/include/UI_grid_view.hh
- source/blender/editors/include/UI_interface_c.hh
- source/blender/editors/include/UI_interface_layout.hh
- source/blender/editors/include/UI_tree_view.hh
- source/blender/editors/interface/CMakeLists.txt
- source/blender/editors/interface/buttons/interface_textbox.cc
- source/blender/editors/interface/buttons/interface_textbox.hh
- source/blender/editors/interface/interface.cc
- source/blender/editors/interface/interface_drop.cc
- source/blender/editors/interface/interface_handlers.cc
- source/blender/editors/interface/interface_intern.hh
- source/blender/editors/interface/interface_layout.cc
- source/blender/editors/interface/interface_ops.cc
- source/blender/editors/interface/interface_panel.cc
- source/blender/editors/interface/interface_query.cc
- source/blender/editors/interface/interface_widgets.cc
- source/blender/editors/interface/regions/interface_region_color_picker.cc
- source/blender/editors/interface/regions/interface_region_menu_pie.cc
- source/blender/editors/interface/regions/interface_region_menu_popup.cc
- source/blender/editors/interface/regions/interface_region_popover.cc
- source/blender/editors/interface/regions/interface_region_popup.cc
- source/blender/editors/interface/regions/interface_region_tooltip.cc
- source/blender/editors/interface/templates/interface_template_color_picker.cc
- source/blender/editors/interface/templates/interface_template_filepath.cc
- source/blender/editors/interface/templates/interface_template_list.cc
- source/blender/editors/interface/templates/interface_template_recent_files.cc
- source/blender/editors/interface/templates/interface_template_running_jobs.cc
- source/blender/editors/interface/views/abstract_view.cc
- source/blender/editors/interface/views/abstract_view_item.cc
- source/blender/editors/interface/views/grid_view.cc
- source/blender/editors/interface/views/tree_view.cc
- source/blender/editors/space_file/file_draw.cc
- source/blender/editors/space_node/node_view.cc
- source/blender/editors/space_outliner/outliner_dragdrop.cc
- source/blender/editors/space_outliner/outliner_draw.cc
- source/blender/editors/space_outliner/outliner_edit.cc
- source/blender/editors/space_outliner/outliner_intern.hh
- source/blender/editors/space_outliner/outliner_select.cc
- source/blender/editors/space_outliner/outliner_sync.cc
- source/blender/editors/space_outliner/outliner_tools.cc
- source/blender/editors/space_outliner/outliner_utils.cc
- source/blender/editors/space_sequencer/sequencer_channels_draw.cc
- source/blender/editors/space_spreadsheet/spreadsheet_layout.cc
- source/blender/imbuf/IMB_thumbs.hh
- source/blender/imbuf/intern/thumbs.cc
- source/blender/imbuf/intern/thumbs_font.cc
- source/blender/makesdna/DNA_screen_types.h
- source/blender/makesrna/intern/rna_ui_api.cc
- source/blender/sequencer/intern/effects/effect_text.cc

</details>



This document details Blender's UI layout and event handling systems. It covers how UI elements are arranged in hierarchical layouts and how user interactions are processed through a sophisticated event pipeline.

For information about the GHOST platform abstraction layer and window management, see GHOST and Window Management. For screen and region organization, see Screen and Area Management.

## Purpose and Scope

The layout system provides a declarative API for arranging UI widgets (buttons, labels, menus) in rows, columns, grids, and other containers. The event handling system processes mouse and keyboard input, routing events to active UI elements and managing interactive states like dragging, text editing, and modal operations.

**Key responsibilities:**
- Hierarchical layout construction and constraint solving.
- Two-pass layout algorithm (estimate and resolve).
- Event routing from window system to specific buttons.
- Button activation, state management, and interaction modes.
- Modal event handling for operations like dragging and text input.

## Core Data Structures

### Layout Hierarchy

The layout system uses a tree of `Item` objects, where each item is either a `Layout` container or a `ButtonItem` leaf node.

Title: Layout Hierarchy and Code Entities
```mermaid
classDiagram
    class Item {
        <<abstract>>
        +ItemType type_
        +ItemInternalFlag flag_
        +size() int2
        +offset() int2
        +fixed_size() bool
    }
    
    class Layout {
        +LayoutRoot* root_
        +Layout* parent_
        +Vector~Item*~ items_
        +int x_, y_, w_, h_
        +bool align_
        +LayoutAlign alignment_
        +estimate_impl() void
        +resolve_impl() void
        +row() Layout&
        +column() Layout&
        +split() Layout&
    }
    
    class ButtonItem {
        +Button* but
    }
    
    class LayoutRow {
        +estimate_impl() override
        +resolve_impl() override
    }
    
    class LayoutColumn {
        +estimate_impl() override
        +resolve_impl() override
    }
    
    class LayoutRoot {
        +LayoutType type
        +wm::OpCallContext opcontext
        +Block* block
        +Layout* layout
        +uiStyle* style
    }
    
    Item <|-- Layout
    Item <|-- ButtonItem
    Layout <|-- LayoutRow
    Layout <|-- LayoutColumn
    Layout <|-- LayoutRootPieMenu
    Layout o-- LayoutRoot
    Layout o-- Layout : "parent_"
    Layout *-- Item : "items_"
    ButtonItem o-- Button
```
Sources: [source/blender/editors/interface/interface_layout.cc:84-242](), [source/blender/editors/include/UI_interface_layout.hh:68-148]()

### Button and Block Structures

A `Block` acts as a container for a group of buttons (e.g., in a panel or menu). It handles the mapping between window coordinates and button coordinates using a transformation matrix `winmat`.

Title: Button Interaction and State Management
```mermaid
classDiagram
    class Block {
        +ListBase buttons
        +LayoutRoot* root
        +rctf rect
        +float winmat[4][4]
        +int flag
        +Panel* panel
        +PopupBlockHandle* handle
    }
    
    class Button {
        +Layout* layout
        +ButtonType type
        +int64_t flag
        +int drawflag
        +rctf rect
        +string str
        +HandleButtonData* active
        +ButtonHandleFunc func
        +wmOperatorType* optype
    }
    
    class HandleButtonData {
        +HandleButtonState state
        +bool interactive
        +bool cancel
        +double value
        +double origvalue
        +TextEdit text_edit
        +PopupBlockHandle* menu
    }
    
    Block *-- Button : "contains"
    Button o-- HandleButtonData : "active"
    Button o-- Layout : "layout"
```
Sources: [source/blender/editors/interface/interface_intern.hh:195-250](), [source/blender/editors/interface/interface_handlers.cc:163-166](), [source/blender/editors/include/UI_interface_c.hh:82-92]()

## Layout Construction Process

### Two-Pass Algorithm

Layout operates in two phases: **estimation** calculates minimum sizes, and **resolution** assigns final positions.

Title: Layout Resolution Pipeline
```mermaid
flowchart TD
    Start["Layout API Call (e.g. uiItemR)"] --> CreateLayout["Create Layout Container"]
    CreateLayout --> AddItems["Add Items (Buttons/Sub-layouts)"]
    AddItems --> MoreItems{More Items?}
    MoreItems -->|Yes| AddItems
    MoreItems -->|No| BeginEstimate["LayoutInternal::layout_estimate()"]
    
    BeginEstimate --> EstimateChildren["Recursively call estimate_impl()"]
    EstimateChildren --> CalcMinSize["Calculate minimum width/height"]
    CalcMinSize --> EndEstimate["Store estimated size in Item"]
    
    EndEstimate --> BeginResolve["LayoutInternal::layout_resolve()"]
    BeginResolve --> AllocSpace["Allocate available space based on alignment"]
    AllocSpace --> PositionChildren["Position child items with offsets"]
    PositionChildren --> UpdateButtons["Update Button::rect positions"]
    UpdateButtons --> End["Layout Complete"]
```
Sources: [source/blender/editors/interface/interface_layout.cc:172-250]()

**Key Functions:**
- `LayoutInternal::layout_estimate()`: Phase 1: recursive size calculation [source/blender/editors/interface/interface_layout.cc:182-182]().
- `LayoutInternal::layout_resolve()`: Phase 2: recursive position assignment [source/blender/editors/interface/interface_layout.cc:183-183]().
- `LayoutRow::estimate_impl()`: Row-specific estimation logic [source/blender/editors/interface/interface_layout.cc:211-211]().

### Layout Types and Methods

The system supports various layout types including rows, columns, flows, and boxes.

| Layout Type | Description |
|---|---|
| `LayoutRow` | Horizontal arrangement of items [source/blender/editors/interface/interface_layout.cc:207-213](). |
| `LayoutColumn` | Vertical arrangement of items [source/blender/editors/interface/interface_layout.cc:215-221](). |
| `LayoutItemFlow` | Flow arrangement that wraps items based on available width [source/blender/editors/interface/interface_layout.cc:249-251](). |
| `LayoutAbsolute` | Explicit coordinate-based placement [source/blender/editors/interface/interface_layout.cc:242-247](). |
| `LayoutOverlap` | Items stacked on top of each other [source/blender/editors/interface/interface_layout.cc:228-233](). |

Sources: [source/blender/editors/interface/interface_layout.cc:201-255]()

## Event Handling Pipeline

### Event Flow Overview

Events flow from the window manager through regions to blocks and finally to individual buttons. Coordinate conversion is performed via `block_to_window` and `window_to_block`.

Title: Input Event Pipeline
```mermaid
sequenceDiagram
    participant WM as "Window Manager (wm_event_system.hh)"
    participant Region as "ARegion (interface_handlers.cc)"
    participant Block as "ui::Block (interface_intern.hh)"
    participant Button as "ui::Button (interface_intern.hh)"
    participant Handler as "HandleButtonData (interface_handlers.cc)"
    
    WM->>Region: "wmEvent (mouse/keyboard)"
    Region->>Region: "handle_region_semi_modal_buttons()"
    Region->>Block: "Find block at mouse position"
    Block->>Block: "Find button at mouse position"
    
    alt "Button not active"
        Block->>Button: "button_activate_init()"
        Button->>Handler: "Create HandleButtonData"
        Button->>Button: "Set Button::active"
    end
    
    Button->>Handler: "Event routing based on HandleButtonState"
    
    alt "BUTTON_STATE_TEXT_EDITING"
        Handler->>Handler: "do_but_TEX()"
    end
    
    Handler->>Handler: "Update button value"
    Handler->>Button: "Apply changes via apply_func"
    Button->>WM: "Return status (OPERATOR_FINISHED/PASS_THROUGH)"
```
Sources: [source/blender/editors/interface/interface_handlers.cc:194-194](), [source/blender/editors/interface/interface.cc:148-157](), [source/blender/editors/interface/interface.cc:227-236]()

### Button Activation States

When a button is interacted with, it transitions through states defined by `HandleButtonState`.

Title: Button State Machine
```mermaid
stateDiagram-v2
    [*] --> BUTTON_STATE_INIT
    BUTTON_STATE_INIT --> BUTTON_STATE_HIGHLIGHT : "Mouse hover (UI_HOVER)"
    BUTTON_STATE_HIGHLIGHT --> BUTTON_STATE_WAIT_RELEASE : "Mouse press"
    BUTTON_STATE_WAIT_RELEASE --> BUTTON_STATE_WAIT_FLASH : "Release (BUTTON_FLASH_DELAY)"
    
    BUTTON_STATE_HIGHLIGHT --> BUTTON_STATE_NUM_EDITING : "Start drag (number)"
    BUTTON_STATE_HIGHLIGHT --> BUTTON_STATE_TEXT_EDITING : "Click (text)"
    
    BUTTON_STATE_NUM_EDITING --> BUTTON_STATE_EXIT : "Confirm/Cancel"
    BUTTON_STATE_TEXT_EDITING --> BUTTON_STATE_EXIT : "Confirm/Cancel"
    
    BUTTON_STATE_EXIT --> [*]
```
Sources: [source/blender/editors/interface/interface_handlers.cc:217-221](), [source/blender/editors/interface/interface_handlers.cc:202-202]()

## Interactive Button Features

### Multi-Button Editing
The `USE_DRAG_MULTINUM` feature allows dragging multiple aligned number buttons simultaneously [source/blender/editors/interface/interface_handlers.cc:106-106](). This is managed by logic that detects vertical gestures and applies relative changes to all selected buttons.

### Search Box and Popups
Search buttons create a popup region with live filtering. The `ButtonSearch` structure stores filtering and update callbacks.
- `BLOCK_SEARCH_MENU`: Flag identifying a search menu with live filtering [source/blender/editors/include/UI_interface_c.hh:239-239]().

### Tooltips
Tooltips are managed as special regions. The system tracks a `button_tooltip_timer` to reset and show tooltips after a hover delay [source/blender/editors/interface/interface_handlers.cc:169-169](). The `TooltipData` struct holds all information for rendering a tooltip, including text fields, images, and formatting [source/blender/editors/interface/regions/interface_region_tooltip.cc:115-121](). The `tooltip_text_field_add` function is used to populate the tooltip with text content [source/blender/editors/interface/regions/interface_region_tooltip.cc:125-143]().

Sources: [source/blender/editors/interface/interface_handlers.cc:169-169](), [source/blender/editors/include/UI_interface_c.hh:239-239](), [source/blender/editors/interface/regions/interface_region_tooltip.cc:115-143]()

## Tree Views

Blender provides an abstract tree view system for hierarchical data display, used in the Outliner and Asset Browser.

Title: Tree View Architecture
```mermaid
classDiagram
    class AbstractTreeView {
        +foreach_view_item(iter_fn) void
        +page_scroll(C, direction) void
    }
    class TreeViewItemContainer {
        +add_tree_item(item) AbstractTreeViewItem&
        +foreach_item_recursive(iter_fn, options) void
        +children_ Vector~unique_ptr~
    }
    class AbstractTreeViewItem {
        +label() StringRefNull
        +is_collapsed() bool
        +is_filtered_visible() bool
    }
    
    TreeViewItemContainer <|-- AbstractTreeView
    TreeViewItemContainer <|-- AbstractTreeViewItem
    AbstractTreeViewItem o-- AbstractTreeView : "root_"
```
Sources: [source/blender/editors/interface/views/tree_view.cc:44-117](), [source/blender/editors/include/UI_tree_view.hh:25-25]()

**Key Mechanisms:**
- `foreach_item_recursive`: Traverses visible items for layout and drawing [source/blender/editors/interface/views/tree_view.cc:67-85]().
- `page_scroll`: Handles vertical navigation through large trees [source/blender/editors/interface/views/tree_view.cc:210-232]().
- `navigate_left/right/up/down`: Provides keyboard-based tree traversal [source/blender/editors/interface/views/tree_view.cc:157-208]().

## Summary of Key Functions

| Function | File | Description |
|---|---|---|
| `block_to_window` | `interface.cc` | Converts block-local coordinates to window pixels [source/blender/editors/interface/interface.cc:148-157](). |
| `window_to_block` | `interface.cc` | Converts window pixels back to block-local coordinates [source/blender/editors/interface/interface.cc:227-236](). |
| `layout_estimate` | `interface_layout.cc` | Calculates required size for a layout tree [source/blender/editors/interface/interface_layout.cc:182-182](). |
| `layout_resolve` | `interface_layout.cc` | Finalizes positions for all items in a layout [source/blender/editors/interface/interface_layout.cc:183-183](). |
| `copy_data_path_button_exec` | `interface_ops.cc` | Operator callback to copy RNA paths from UI buttons [source/blender/editors/interface/interface_ops.cc:137-176](). |
| `handle_region_semi_modal_buttons` | `interface_handlers.cc` | Handles events for semi-modal buttons within a region [source/blender/editors/interface/interface_handlers.cc:194-194](). |

Sources: [source/blender/editors/interface/interface.cc:148-236](), [source/blender/editors/interface/interface_layout.cc:172-191](), [source/blender/editors/interface/interface_ops.cc:137-176](), [source/blender/editors/interface/interface_handlers.cc:194-194]()

---

# Page: GHOST and Window Management

# GHOST and Window Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- intern/ghost/CMakeLists.txt
- intern/ghost/GHOST_ISystem.hh
- intern/ghost/intern/GHOST_System.cc
- intern/ghost/intern/GHOST_System.hh
- intern/ghost/intern/GHOST_SystemDBusUnix.cc
- intern/ghost/intern/GHOST_SystemDBusUnix.hh
- intern/ghost/intern/GHOST_SystemWayland.cc
- intern/ghost/intern/GHOST_SystemWayland.hh
- intern/ghost/intern/GHOST_WaylandUtils.hh
- intern/ghost/intern/GHOST_WindowWayland.cc
- intern/ghost/intern/GHOST_WindowWayland.hh
- intern/ghost/intern/GHOST_WindowWaylandCSD.cc
- intern/ghost/intern/GHOST_WindowWaylandCSD.hh
- intern/ghost/intern/GHOST_utildefines.hh
- intern/wayland_dynload/extern/wayland_dynload_client.h
- scripts/modules/bl_keymap_utils/keymap_from_toolbar.py
- scripts/modules/bl_keymap_utils/keymap_hierarchy.py
- scripts/startup/bl_operators/wm.py
- scripts/startup/bl_ui/space_toolsystem_common.py
- scripts/startup/bl_ui/space_topbar.py
- source/blender/editors/grease_pencil/intern/grease_pencil_ops.cc
- source/blender/editors/interface/interface_dropboxes.cc
- source/blender/editors/interface/views/interface_view.cc
- source/blender/editors/io/io_ops.cc
- source/blender/editors/io/io_otio_ops.cc
- source/blender/editors/io/io_otio_ops.hh
- source/blender/editors/space_view3d/view3d_dropboxes.cc
- source/blender/io/otio/CMakeLists.txt
- source/blender/io/otio/IO_otio.cc
- source/blender/io/otio/IO_otio.hh
- source/blender/io/otio/importer/otio_import.cc
- source/blender/io/otio/importer/otio_import.hh
- source/blender/io/otio/importer/otio_import_kdenlive.cc
- source/blender/io/otio/importer/otio_import_kdenlive.hh
- source/blender/io/otio/intern/otio_metadata.cc
- source/blender/io/otio/intern/otio_metadata.hh
- source/blender/windowmanager/CMakeLists.txt
- source/blender/windowmanager/WM_api.hh
- source/blender/windowmanager/intern/wm_dragdrop.cc
- source/blender/windowmanager/intern/wm_event_system.cc
- source/blender/windowmanager/intern/wm_operators.cc
- source/blender/windowmanager/intern/wm_playanim.cc
- source/blender/windowmanager/intern/wm_window.cc
- source/blender/windowmanager/intern/wm_window_csd_draw.cc
- source/blender/windowmanager/intern/wm_window_csd_layout.cc
- source/blender/windowmanager/intern/wm_window_private.hh
- source/blender/windowmanager/wm_event_system.hh

</details>



## Purpose and Scope

This page documents Blender's platform abstraction layer (GHOST) and the Window Manager's integration with it. GHOST (Generic Handy Operating System Toolkit) provides cross-platform abstractions for windowing, input handling (keyboard, mouse, tablet, NDOF), and drawing context management. The Window Manager (WM) sits above GHOST, translating platform-specific events into Blender's internal event system and managing application-level window instances.

**Sources:**
- [intern/ghost/GHOST_ISystem.hh:1-50]()
- [source/blender/windowmanager/intern/wm_window.cc:5-9]()
- [source/blender/windowmanager/intern/wm_event_system.cc:5-11]()

---

## Architecture Overview

GHOST provides OS-level windowing and input abstraction, while the Window Manager coordinates application-level window and event management.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Operating_System"
        OS["OS Display Server<br/>(X11/Wayland/Win32/Cocoa)"]
    end
    
    subgraph "GHOST_Abstraction_Layer"
        GSystem["GHOST_ISystem<br/>Platform factory & event loop"]
        GWindow["GHOST_IWindow<br/>Native window wrapper"]
        GContext["GHOST_IContext<br/>Drawing context (GL/VK/MTL)"]
        GEvents["GHOST Event Queue<br/>Keyboard/Mouse/Tablet"]
    end
    
    subgraph "Window_Manager"
        WM["wmWindowManager<br/>Application-level coordination"]
        wmWin["wmWindow<br/>Blender window instance"]
        wmEvent["wmEvent<br/>Processed input events"]
        EventQueue["win->runtime->event_queue<br/>Pending events"]
    end
    
    subgraph "Screen_&_UI"
        bScreen["bScreen<br/>Layout container"]
        ScrArea["ScrArea<br/>Editor areas"]
    end
    
    OS --> GSystem
    GSystem --> GWindow
    GSystem --> GEvents
    GWindow --> GContext
    
    GSystem -.creates.-> WM
    GWindow --> wmWin
    GEvents --> EventQueue
    EventQueue --> wmEvent
    
    WM --> wmWin
    wmWin --> bScreen
    bScreen --> ScrArea
```

**Sources:** 
- [source/blender/windowmanager/intern/wm_window.cc:113-150]()
- [intern/ghost/GHOST_ISystem.hh:1-50]()
- [source/blender/windowmanager/WM_types.hh:21-60]()

---

## GHOST System Layer

### GHOST_ISystem Interface

`GHOST_ISystem` is the main factory interface for creating windows and processing events. Each platform has a concrete implementation.

```mermaid
graph TB
    ISystem["GHOST_ISystem<br/>(Abstract Interface)"]
    
    SystemWayland["GHOST_SystemWayland"]
    SystemWin32["GHOST_SystemWin32"]
    SystemCocoa["GHOST_SystemCocoa"]
    SystemX11["GHOST_SystemX11"]
    SystemSDL["GHOST_SystemSDL"]
    SystemHeadless["GHOST_SystemHeadless"]
    
    ISystem --> SystemWayland
    ISystem --> SystemWin32
    ISystem --> SystemCocoa
    ISystem --> SystemX11
    ISystem --> SystemSDL
    ISystem --> SystemHeadless
    
    SystemWayland -.manages.-> WaylandDisplay["wl_display*<br/>wl_compositor*<br/>xdg_wm_base*"]
```

**Key Responsibilities:**
- Platform initialization and cleanup.
- Window creation via `createWindow()` [intern/ghost/GHOST_ISystem.hh:120-120]().
- Event dispatching via `processEvents()` [intern/ghost/GHOST_ISystem.hh:130-130]() and `dispatchEvents()` [intern/ghost/GHOST_ISystem.hh:131-131]().
- System-level queries like `getMainDisplayDimensions()` [source/blender/windowmanager/intern/wm_window.cc:204-204]().

**Sources:**
- [intern/ghost/GHOST_ISystem.hh:1-200]()
- [intern/ghost/intern/GHOST_System.cc:1-100]()
- [intern/ghost/intern/GHOST_SystemWayland.cc:9-40]()
- [source/blender/windowmanager/intern/wm_window.cc:204-204]()
- [intern/ghost/intern/GHOST_SystemHeadless.hh:1-100]()

### Platform Implementations

| Platform | Implementation | Native Types / Protocols |
|----------|----------------|--------------|
| Wayland | `GHOST_SystemWayland` | `wl_display`, `xdg_shell`, `zwp_tablet_v2` [intern/ghost/intern/GHOST_SystemWayland.cc:66-85]() |
| Windows | `GHOST_SystemWin32` | `HWND`, `MSG`, `WNDPROC` |
| macOS | `GHOST_SystemCocoa` | `NSApplication`, `NSWindow`, `NSEvent` |
| X11 | `GHOST_SystemX11` | `Display*`, `Window`, `XEvent` |
| SDL | `GHOST_SystemSDL` | `SDL_Window`, `SDL_Event` |
| Headless | `GHOST_SystemHeadless` | No native windowing system |

**Sources:**
- [intern/ghost/intern/GHOST_SystemWayland.cc:1-100]()
- [intern/ghost/CMakeLists.txt:142-156]()
- [intern/ghost/CMakeLists.txt:162-170]()
- [intern/ghost/CMakeLists.txt:180-198]()
- [intern/ghost/intern/GHOST_SystemHeadless.hh:1-100]()

---

## Window Management

### GHOST_IWindow and wmWindow

Each Blender window wraps a platform-native window via `GHOST_IWindow`, which is then wrapped by `wmWindow`. The `wmWindow` structure contains a `runtime` pointer to `wmWindowRuntime` (via `win->runtime`) which holds the actual GHOST pointers.

**Sources:**
- [source/blender/windowmanager/intern/wm_window.cc:244-260]()
- [source/blender/windowmanager/WM_types.hh:12-16]()

### Window Creation and Lifecycle

Window creation follows this pattern:
1. `wm_window_new()`: Allocates the `wmWindow` structure.
2. `wm_window_ghostwindow_ensure()`: Calls `g_system->createWindow()` to instantiate the native window.
3. `wm_ghostwindow_destroy()`: Handles cleanup of the native window and its drawing context by calling `activateDrawingContext()` and `GPU_context_active_set()` before destruction [source/blender/windowmanager/intern/wm_window.cc:244-264]().

**Sources:**
- [source/blender/windowmanager/intern/wm_window.cc:193-326]()
- [source/blender/windowmanager/intern/wm_window.cc:244-264]()

---

## Event Processing

### Event Flow Pipeline

Events flow from the OS through GHOST to the Window Manager's event queue.

```mermaid
graph LR
    subgraph "OS_Platform"
        OSEvent["Platform Event<br/>(WM_*, wl_event)"]
    end
    
    subgraph "GHOST_Layer"
        GHOSTCallback["GHOST event callback<br/>(processEvent)"]
        GHOSTEvent["GHOST_Event*<br/>(Button/Key/Cursor/Wheel)"]
    end
    
    subgraph "Window_Manager"
        WMDispatch["wm_event_add_ghostevent()"]
        WMEvent["wmEvent"]
        WMQueue["win->runtime->event_queue"]
        EventLoop["wm_event_do_handlers()"]
    end
    
    OSEvent --> GHOSTCallback
    GHOSTCallback --> GHOSTEvent
    GHOSTEvent --> WMDispatch
    WMDispatch --> WMEvent
    WMEvent --> WMQueue
    WMQueue --> EventLoop
```

**Sources:**
- [source/blender/windowmanager/intern/wm_event_system.cc:1-100]()
- [source/blender/windowmanager/intern/wm_window.cc:30-35]()

### Event Types and Translation

GHOST defines platform-independent event types in `GHOST_Types.hh` which are translated into `wmEvent` types.

| GHOST Event Type | Description | wmEvent Type |
|------------------|-------------|--------------|
| `GHOST_kEventKeyDown` | Key pressed | `EVT_*KEY` |
| `GHOST_kEventKeyUp` | Key released | `EVT_*KEY` |
| `GHOST_kEventCursorMove` | Mouse moved | `MOUSEMOVE` [source/blender/windowmanager/intern/wm_event_system.cc:212-212]() |
| `GHOST_kEventButtonDown` | Mouse click | `LEFTMOUSE`, `RIGHTMOUSE`, etc. |
| `GHOST_kEventWheel` | Scroll wheel | `WHEELUPMOUSE`, `WHEELDOWNMOUSE` |
| `GHOST_kEventImeData` | IME Input | `wmIMEData` [source/blender/windowmanager/intern/wm_event_system.cc:113-114]() |

**Sources:**
- [source/blender/windowmanager/intern/wm_event_system.cc:113-114]()
- [source/blender/windowmanager/intern/wm_event_system.cc:212-215]()

---

## Drawing Contexts

GHOST abstracts drawing contexts to support multiple graphics backends (OpenGL, Vulkan, Metal).

### GHOST_IContext Hierarchy

```mermaid
graph TB
    IContext["GHOST_IContext<br/>(Abstract Interface)"]
    
    ContextNone["GHOST_ContextNone"]
    ContextEGL["GHOST_ContextEGL"]
    ContextWGL["GHOST_ContextWGL"]
    ContextVK["GHOST_ContextVK"]
    ContextMTL["GHOST_ContextMTL"]
    ContextSDL["GHOST_ContextSDL"]
    ContextGLX["GHOST_ContextGLX"]
    
    IContext --> ContextNone
    IContext --> ContextEGL
    IContext --> ContextWGL
    IContext --> ContextVK
    IContext --> ContextMTL
    IContext --> ContextSDL
    IContext --> ContextGLX
```

**Sources:**
- [intern/ghost/intern/GHOST_WindowWayland.cc:18-24]()
- [intern/ghost/intern/GHOST_SystemWayland.cc:24-30]()
- [intern/ghost/CMakeLists.txt:151-155]()
- [intern/ghost/CMakeLists.txt:201-205]()
- [intern/ghost/CMakeLists.txt:87-90]()

---

## Input Handling and Cursors

### Cursor Management

Blender supports OS-provided cursors and internal custom cursors defined in SVG.

- **OS Cursors**: Preferred if available via `GHOST_HasCursorShape()`. Standard cursors are converted via `convert_to_ghost_standard_cursor` [source/blender/windowmanager/intern/wm_cursors.cc:87-164]().
- **Custom Cursors**: Defined in `g_cursors` using SVG sources [source/blender/windowmanager/intern/wm_cursors.cc:84-84](). Cursors are rasterized from SVG via `cursor_bitmap_from_svg` [source/blender/windowmanager/intern/wm_cursors.cc:217-221]().
- **Software Cursors**: Used when hardware warping is not supported (e.g., Wayland) or for specific drawing hacks like `USE_GNOME_CONFINE_HACK` [source/blender/windowmanager/intern/wm_draw.cc:202-205](), [intern/ghost/intern/GHOST_SystemWayland.cc:178-185]().

**Sources:**
- [source/blender/windowmanager/intern/wm_cursors.cc:10-19]()
- [source/blender/windowmanager/intern/wm_cursors.cc:84-84]()
- [source/blender/windowmanager/intern/wm_draw.cc:156-166]()
- [source/blender/windowmanager/intern/wm_draw.cc:202-205]()
- [intern/ghost/intern/GHOST_SystemWayland.cc:178-185]()

### Tablet Support

Tablet data (pressure, tilt) is captured by GHOST and passed to `wmEvent`.

```mermaid
graph TD
    GHOST_TEventTabletData[("GHOST_TEventTabletData")]
    wmTabletData[("wmTabletData")]

    GHOST_TEventTabletData -- "pressure" --> wmTabletData
    GHOST_TEventTabletData -- "tilt" --> wmTabletData

    subgraph "GHOST_Layer"
        GHOST_TEventTabletData
    end

    subgraph "Window_Manager"
        wmTabletData
    end
```

**Sources:**
- [source/blender/windowmanager/WM_api.hh:75-75]()
- [intern/ghost/intern/GHOST_EventTrackpad.hh:1-49]()

---

## Drag and Drop System

The Window Manager manages internal drag operations and OS-level drops.

### Drag and Drop Data Flow

| Component | Function | File |
|-----------|----------|------|
| `wmDrag` | Core structure for a drag operation | [source/blender/windowmanager/WM_api.hh:57-57]() |
| `wmDropBox` | Target region/area that accepts a specific drag type | [source/blender/windowmanager/WM_api.hh:58-58]() |
| `WM_dropboxmap_find` | Finds or creates a `ListBaseT<wmDropBox>` for a given space/region | [source/blender/windowmanager/intern/wm_dragdrop.cc:112-129]() |
| `WM_dropbox_add` | Adds a `wmDropBox` to a `ListBaseT<wmDropBox>` | [source/blender/windowmanager/intern/wm_dragdrop.cc:131-161]() |
| `WM_drag_global_prefetch_handler_add` | Registers a global handler for drag start events | [source/blender/windowmanager/intern/wm_dragdrop.cc:163-172]()

**Sources:**
- [source/blender/windowmanager/WM_api.hh:57-61]()
- [source/blender/windowmanager/intern/wm_dragdrop.cc:76-76]()
- [source/blender/windowmanager/intern/wm_dragdrop.cc:112-129]()
- [source/blender/windowmanager/intern/wm_dragdrop.cc:131-161]()
- [source/blender/windowmanager/intern/wm_dragdrop.cc:163-172]()

---

## Capability Queries

The Window Manager queries platform capabilities via `WM_capabilities_flag()` to adapt behavior.

| Capability Flag | Description |
|-----------------|-------------|
| `WM_CAPABILITY_CURSOR_WARP` | Ability to set cursor location [source/blender/windowmanager/WM_api.hh:190-190]() |
| `WM_CAPABILITY_WINDOW_POSITION` | Support for window position access [source/blender/windowmanager/WM_api.hh:204-204]() |
| `WM_CAPABILITY_INPUT_IME` | Support for IME input methods [source/blender/windowmanager/WM_api.hh:219-219]() |
| `WM_CAPABILITY_CLIPBOARD_IMAGE` | Ability to copy/paste system clipboard images [source/blender/windowmanager/WM_api.hh:222-222]() |
| `WM_CAPABILITY_DESKTOP_SAMPLE` | Ability to sample a color outside of Blender windows [source/blender/windowmanager/WM_api.hh:224-224]() |
| `WM_CAPABILITY_TRACKPAD_PHYSICAL_DIRECTION` | Trackpad physical scroll detection [source/blender/windowmanager/WM_api.hh:221-221]() |
| `WM_CAPABILITY_MULTIMONITOR_PLACEMENT` | Ability to save/restore windows among multiple monitors [source/blender/windowmanager/WM_api.hh:231-231]() |

**Sources:**
- [source/blender/windowmanager/WM_api.hh:188-235]()
- [source/blender/windowmanager/intern/wm_draw.cc:158-158]()

---

# Page: Screen and Area Management

# Screen and Area Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/startup/bl_ui/space_time.py
- source/blender/blenkernel/BKE_lib_remap.hh
- source/blender/blenkernel/BKE_scene.hh
- source/blender/blenkernel/BKE_screen.hh
- source/blender/blenkernel/BKE_workspace.hh
- source/blender/blenkernel/intern/scene.cc
- source/blender/blenkernel/intern/scene_test.cc
- source/blender/blenkernel/intern/screen.cc
- source/blender/editors/asset/intern/asset_list.cc
- source/blender/editors/include/ED_screen.hh
- source/blender/editors/interface/interface_context_menu.cc
- source/blender/editors/interface/regions/interface_region_hud.cc
- source/blender/editors/interface/templates/interface_template_id.cc
- source/blender/editors/screen/area.cc
- source/blender/editors/screen/screen_edit.cc
- source/blender/editors/screen/screen_geometry.cc
- source/blender/editors/screen/screen_intern.hh
- source/blender/editors/screen/screen_ops.cc
- source/blender/editors/screen/workspace_layout_edit.cc
- source/blender/editors/space_file/CMakeLists.txt
- source/blender/editors/space_file/asset_catalog_tree_view.cc
- source/blender/editors/space_file/file_banner.cc
- source/blender/editors/space_file/file_banner.hh
- source/blender/editors/space_file/file_banner_remote_assets.cc
- source/blender/editors/space_file/file_intern.hh
- source/blender/editors/space_file/file_ops.cc
- source/blender/editors/space_file/file_panels.cc
- source/blender/editors/space_file/filelist.hh
- source/blender/editors/space_file/filelist/filelist.cc
- source/blender/editors/space_file/filelist/filelist_filter.cc
- source/blender/editors/space_file/filelist/filelist_intern.hh
- source/blender/editors/space_file/filelist/filelist_readjob.cc
- source/blender/editors/space_file/filelist/filelist_readjob_asset_library_essentials.cc
- source/blender/editors/space_file/filelist/filelist_readjob_common.cc
- source/blender/editors/space_file/filelist/filelist_readjob_directories.cc
- source/blender/editors/space_file/filesel.cc
- source/blender/editors/space_file/space_file.cc
- source/blender/makesdna/DNA_scene_types.h
- source/blender/makesrna/intern/rna_scene.cc
- source/blender/makesrna/intern/rna_screen.cc
- source/blender/makesrna/intern/rna_ui.cc
- source/blender/makesrna/intern/rna_wm.cc
- source/blender/windowmanager/intern/wm_draw.cc

</details>



## Purpose and Scope

This document covers Blender's screen and window management system, which organizes the application's user interface into hierarchical layouts. The system manages the division of windows into screens, areas, and regions, handles interactive layout changes through action zones, and propagates UI updates through a notifier system.

For event handling and operator execution, see Layout and Event Handling. For workspace-level management that switches between screen layouts, see the workspace system documentation.

---

## Core Data Structures

The window management system uses a four-level hierarchy to organize UI elements:

Title: UI Hierarchy and Data Relationships
```mermaid
graph TB
    WM["wmWindowManager"]
    WIN["wmWindow"]
    SCR["bScreen"]
    AREA["ScrArea"]
    RGN["ARegion"]
    
    WM -->|"windows list"| WIN
    WIN -->|"workspace_hook→screen"| SCR
    SCR -->|"areabase list"| AREA
    AREA -->|"regionbase list"| RGN
    
    VERTS["ScrVert"]
    EDGES["ScrEdge"]
    
    SCR -->|"vertbase list"| VERTS
    SCR -->|"edgebase list"| EDGES
    AREA -->|"v1, v2, v3, v4"| VERTS
    
    style WM fill:none
    style WIN fill:none
    style SCR fill:none
    style AREA fill:none
```
Sources: `wmWindowManager` in `DNA_windowmanager_types.h`, `bScreen` in `DNA_screen_types.h`, `ScrArea` in `DNA_screen_types.h`

### wmWindow
The `wmWindow` structure represents a platform window managed by GHOST. Each window has:

| Field | Type | Purpose |
|-------|------|---------|
| `scene` | `Scene*` | Active scene displayed in this window |
| `workspace_hook` | `WorkSpaceInstanceHook*` | Connects to workspace and screen |
| `global_areas` | `ScrAreaMap` | Top bar and status bar areas |
| `winid` | `int` | Unique window identifier |
| `sizex, sizey` | `short` | Window dimensions in pixels |

Sources: `DNA_windowmanager_types.h`

### bScreen
A `bScreen` defines a screen layout—a specific arrangement of areas within a window. Screens are stored in the workspace and can be switched. The screen uses a geometric representation with vertices and edges:

| Field | Type | Purpose |
|-------|------|---------|
| `vertbase` | `ListBase` | List of `ScrVert` defining corner positions |
| `edgebase` | `ListBase` | List of `ScrEdge` connecting vertices |
| `areabase` | `ListBase` | List of `ScrArea` (editor areas) |
| `active_region` | `ARegion*` | Currently active region for input |
| `state` | `eScreen_State` | Normal, fullscreen, or maximized state |

Sources: `DNA_screen_types.h`

### ScrArea
A `ScrArea` represents a rectangular editor area (e.g., 3D Viewport, Node Editor). Each area is defined by four corner vertices:

| Field | Type | Purpose |
|-------|------|---------|
| `v1, v2, v3, v4` | `ScrVert*` | Corner vertices (bottom-left, top-left, top-right, bottom-right) |
| `spacetype` | `char` | Type of editor (SPACE_VIEW3D, SPACE_NODE, etc.) |
| `spacedata` | `ListBase` | Stack of `SpaceLink` structures |
| `regionbase` | `ListBase` | List of `ARegion` within this area |

Sources: `DNA_screen_types.h`, [source/blender/editors/screen/screen_edit.cc:70-75]()

### ARegion
An `ARegion` is a subdivision of an area (e.g., header, toolbar, main viewport). It contains runtime data including `uiblocks` for widget rendering and `v2d` for coordinate transformations.

Sources: `DNA_screen_types.h`, [source/blender/editors/screen/area.cc:129-131]()

---

## Screen Geometry and Editing

The screen layout uses a vertex-edge-area model for geometric calculations. Vertices (`ScrVert`) store coordinates in `vec2s vec` and are shared between adjacent areas.

### Area Splitting
The `area_split` function divides an area into two areas along a horizontal or vertical axis. It creates new `ScrVert` and `ScrEdge` entities to maintain the topological integrity of the screen layout.

Title: Area Split Logic Flow
```mermaid
sequenceDiagram
    participant Op as "area_split()"
    participant GeomV as "screen_geom_vertex_add()"
    participant GeomE as "screen_geom_edge_add()"
    participant Area as "screen_addarea()"
    
    Op->>GeomV: Create new vertices at split point
    Op->>GeomE: Create 5 new edges connecting vertices
    Note over GeomE: [source/blender/editors/screen/screen_edit.cc:132-136]()
    
    Op->>Area: Create new ScrArea (screen_addarea)
    Note over Area: Inherits spacetype from parent
    
    Op->>Op: ED_area_data_copy()
    Note over Op: Copies spacedata and regions
    
    Op->>Op: BKE_screen_remove_double_scredges()
    Note over Op: Cleanup redundant geometry
```
Sources: [source/blender/editors/screen/screen_edit.cc:102-193]()

### Area Joining
The join operation combines two adjacent areas. The function `area_getorientation` determines if two areas are neighbors and their relative positions based on overlapping coordinates and shared edges.

Sources: [source/blender/editors/screen/screen_edit.cc:222-295]()

---

## Workspace and Space Types

Blender organizes different editor functionalities into "Space Types". These are defined in `DNA_space_types.h` and registered via RNA.

### Common Space Types
| Space Type | RNA Identifier | Description |
|------------|----------------|-------------|
| `SPACE_VIEW3D` | `VIEW_3D` | 3D Viewport for object manipulation. |
| `SPACE_NODE` | `NODE_EDITOR` | Shading and compositing nodes. |
| `SPACE_OUTLINER` | `OUTLINER` | Scene graph and data-block overview. |
| `SPACE_PROPERTIES`| `PROPERTIES` | Active object and data properties. |
| `SPACE_FILE` | `FILE_BROWSER` | Browsing files and assets. |

Sources: `rna_space.cc`, `DNA_space_types.h`

### SpaceType Definition
The `SpaceType` struct in `BKE_screen.hh` defines the interface for each editor type. It includes callbacks for creation, freeing, initialization, event listening, drawing, and operator registration.

Title: SpaceType Structure and Callbacks
```mermaid
classDiagram
    class SpaceType {
        +char name[BKE_ST_MAXNAME]
        +int spaceid
        +int iconid
        +SpaceLink* create(const ScrArea*, const Scene*)
        +void free(SpaceLink*)
        +void init(wmWindowManager*, ScrArea*)
        +void exit(wmWindowManager*, ScrArea*)
        +void listener(const wmSpaceTypeListenerParams*)
        +void deactivate(ScrArea*)
        +void refresh(const bContext*, ScrArea*)
        +void draw_pre(const bContext*, ScrArea*)
        +void draw_post(const bContext*, ScrArea*)
        +SpaceLink* duplicate(SpaceLink*)
        +void operatortypes()
        +void keymap(wmKeyConfig*)
        +void dropboxes()
        +void gizmos()
        +bContextDataCallback context
        +void id_remap(ScrArea*, SpaceLink*, const bke::id::IDRemapper&)
        +void foreach_id(SpaceLink*, LibraryForeachIDData*)
        +int space_subtype_get(ScrArea*)
        +void space_subtype_set(ScrArea*, int)
        +StringRefNull space_name_get(const ScrArea*)
        +int space_icon_get(const ScrArea*)
        +void blend_read_data(BlendDataReader*, SpaceLink*)
        +void blend_read_after_liblink(BlendLibReader*, ID*, SpaceLink*)
        +void blend_write(BlendWriter*, SpaceLink*)
        +ListBaseT~ARegionType~ regiontypes
        +int keymapflag
    }
    class SpaceLink {
        <<abstract>>
    }
    SpaceType ..> SpaceLink : creates/manages
```
Sources: [source/blender/blenkernel/BKE_screen.hh:101-195]()

### File Browser (`SPACE_FILE`)
The File Browser is implemented as a `SpaceFile` which inherits from `SpaceLink`. It manages file listings, asset libraries, and folder history. Key functions include `file_create` for initialization and `file_free` for cleanup. The `file_refresh` function handles updates to the file list and parameters.

Sources: [source/blender/editors/space_file/space_file.cc:61-114](), [source/blender/editors/space_file/space_file.cc:117-140](), [source/blender/editors/space_file/space_file.cc:205-226]()

---

## Drawing and Visual Feedback

### Region Drawing
Drawing is coordinated by the Window Manager. The system uses gradients and roundboxes for headers and overlapping regions. For example, `region_draw_gradient` handles the visual fade for header overflow.

Sources: [source/blender/editors/screen/area.cc:75-94]()

### Action Zones (AZones)
AZones are hotspots for user interaction:
- `area_draw_azone`: Draws the grip icon for splitting/joining in the header. [source/blender/editors/screen/area.cc:183-196]().
- `draw_azone_arrow`: Renders arrows for hidden regions (like toolbars) using `GPU_PRIM_TRI_FAN`. [source/blender/editors/screen/area.cc:201-250]().

---

## Poll Functions and Context

The screen system provides API functions to verify the active context before executing operators. These functions check for valid pointers in the `bContext` structure.

| Function | Purpose |
|----------|---------|
| `ED_operator_regionactive` | Validates active window, screen, and region. |
| `ED_operator_areaactive` | Validates active window, screen, and area. |
| `ED_operator_screenactive` | Validates active window and screen. |
| `ED_operator_objectmode` | Validates that the context is in Object Mode and the scene is editable. |

Sources: [source/blender/editors/screen/screen_ops.cc:111-123](), [source/blender/editors/screen/screen_ops.cc:125-137](), [source/blender/editors/screen/screen_ops.cc:139-148](), [source/blender/editors/screen/screen_ops.cc:245-263]()

### Implementation of Context Polling
The system checks the `bContext` for specific UI state. For example, `ED_operator_areaactive` verifies that the `wmWindow`, `bScreen`, and `ScrArea` pointers are non-null in the current context.

Title: Context Verification Pipeline
```mermaid
graph LR
    CTX["bContext"]
    WIN["CTX_wm_window(C)"]
    SCR["CTX_wm_screen(C)"]
    AREA["CTX_wm_area(C)"]
    RGN["CTX_wm_region(C)"]
    
    CTX --> WIN
    WIN --> SCR
    SCR --> AREA
    AREA --> RGN
    
    style CTX stroke-dasharray: 5 5
```
Sources: [source/blender/editors/screen/screen_ops.cc:111-123]()

---

# Page: User Preferences and Themes

# User Preferences and Themes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- build_files/build_environment/cmake/download.cmake
- release/datafiles/splash.png
- release/datafiles/userdef/userdef_default_theme.c
- scripts/modules/_bl_i18n_utils/bl_extract_messages.py
- scripts/presets/interface_theme/Blender_Light.xml
- scripts/startup/bl_ui/__init__.py
- scripts/startup/bl_ui/asset_shelf.py
- scripts/startup/bl_ui/properties_collection.py
- scripts/startup/bl_ui/properties_particle.py
- scripts/startup/bl_ui/properties_render.py
- scripts/startup/bl_ui/space_userpref.py
- source/blender/blenkernel/BKE_blender_version.h
- source/blender/blenkernel/BKE_colortools.hh
- source/blender/blenkernel/BKE_curveprofile.h
- source/blender/blenkernel/intern/colortools.cc
- source/blender/blenloader/intern/versioning_500.cc
- source/blender/blenloader/intern/versioning_userdef.cc
- source/blender/blentranslation/BLT_translation.hh
- source/blender/editors/include/UI_interface.hh
- source/blender/editors/include/UI_resources.hh
- source/blender/editors/interface/interface_context_path.cc
- source/blender/editors/interface/interface_draw.cc
- source/blender/editors/interface/interface_ops_color.cc
- source/blender/editors/interface/resources.cc
- source/blender/editors/interface/templates/interface_template_color_ramp.cc
- source/blender/editors/interface/templates/interface_template_curve_mapping.cc
- source/blender/editors/interface/templates/interface_template_curve_profile.cc
- source/blender/editors/interface/templates/interface_template_icon.cc
- source/blender/editors/interface/templates/interface_template_operator_property.cc
- source/blender/editors/space_clip/clip_dopesheet_draw.cc
- source/blender/editors/space_node/node_context_path.cc
- source/blender/makesdna/DNA_color_types.h
- source/blender/makesdna/DNA_curveprofile_types.h
- source/blender/makesdna/DNA_theme_types.h
- source/blender/makesdna/DNA_userdef_types.h
- source/blender/makesrna/intern/rna_color.cc
- source/blender/makesrna/intern/rna_userdef.cc
- source/blender/nodes/geometry/nodes/node_geo_mesh_to_volume.cc
- source/blender/nodes/geometry/nodes/node_geo_points_to_sdf_grid.cc
- source/blender/nodes/geometry/nodes/node_geo_points_to_volume.cc
- source/blender/nodes/geometry/nodes/node_geo_volume_to_mesh.cc
- source/blender/windowmanager/intern/wm_files_colorspace.cc

</details>



This document covers Blender's user preferences system and theme customization infrastructure. The preferences system manages persistent application settings (UI scale, keymaps, file paths, etc.) while the theme system controls the visual appearance of the interface (colors, widget styles, fonts).

## Purpose and Scope

The user preferences and themes system provides:
- **Persistent Settings Storage**: Application-wide configuration saved to `userpref.blend`.
- **Theme Customization**: Color schemes and widget appearance for all UI elements.
- **RNA Exposure**: Python/UI access to all preference settings via the `bpy.context.preferences` API.
- **Versioning**: Automatic migration of preferences and themes when loading older files.
- **Extension Management**: Integration with the extension system for themes and add-ons.

## System Architecture

The following diagram bridges the high-level architecture to the specific code entities responsible for preference management.

### Architecture Overview
```mermaid
graph TB
    subgraph "DNA_Layer_Persistent_Data"
        UserDef["UserDef (DNA_userdef_types.h)"]
        bTheme["bTheme (DNA_theme_types.h)"]
        ThemeUI["ThemeUI (DNA_theme_types.h)"]
        ThemeSpace["ThemeSpace (DNA_theme_types.h)"]
    end
    
    subgraph "RNA_Layer_Introspection"
        RNA_UserDef["RNA_Preferences (rna_userdef.cc)"]
        RNA_Theme["RNA_Theme (rna_userdef.cc)"]
        RNA_Props["Property_Definitions"]
    end
    
    subgraph "UI_Layer_Python"
        PrefsWindow["Preferences_Window (space_userpref.py)"]
        NavigationBar["USERPREF_PT_navigation_bar"]
        InterfacePanels["Interface_Panels"]
        ThemePanels["Theme_Editor"]
        SaveLoad["USERPREF_MT_save_load"]
    end
    
    subgraph "Backend_Systems"
        FileIO["BLO_Read_Write"]
        Versioning["versioning_userdef.cc"]
        Resources["resources.cc"]
        Defaults["userdef_default_theme.c"]
    end
    
    UserDef --> RNA_UserDef
    bTheme --> RNA_Theme
    ThemeUI --> RNA_Theme
    ThemeSpace --> RNA_Theme
    
    RNA_UserDef --> RNA_Props
    RNA_Theme --> RNA_Props
    
    RNA_Props --> PrefsWindow
    PrefsWindow --> NavigationBar
    PrefsWindow --> InterfacePanels
    PrefsWindow --> ThemePanels
    PrefsWindow --> SaveLoad
    
    UserDef --> FileIO
    bTheme --> FileIO
    FileIO --> Versioning
    Defaults --> bTheme
    
    RNA_Props --> Resources
    bTheme --> Resources
```
Sources: [source/blender/makesdna/DNA_userdef_types.h:548-610](), [source/blender/makesrna/intern/rna_userdef.cc:44-79](), [scripts/startup/bl_ui/space_userpref.py:23-65](), [source/blender/editors/interface/resources.cc:80-95]()

## Core Data Structures

### UserDef Structure
The `UserDef` structure contains all user preferences. It is globally available as the symbol `U`.

| Field | Type | Purpose |
|-------|------|---------|
| `versionfile` | `int` | Version for backward compatibility [source/blender/makesdna/DNA_userdef_types.h:548]() |
| `flag` | `int` | Global flags like `USER_AUTOSAVE` or `USER_TOOLTIPS` [source/blender/makesdna/DNA_userdef_types.h:32-62]() |
| `uiflag` | `uint32_t` | UI behavior flags like `USER_WHEELZOOMDIR` [source/blender/makesdna/DNA_userdef_types.h:138-177]() |
| `themes` | `ListBase` | List of `bTheme` structures [source/blender/makesdna/DNA_userdef_types.h:603]() |
| `uistyles` | `ListBase` | Font styles (`uiStyle`) [source/blender/makesdna/DNA_theme_types.h:85-111]() |
| `gpu_backend` | `short` | Preferred backend (`USER_GPU_BACKEND_VULKAN`, etc.) [source/blender/makesdna/DNA_userdef_types.h:207-218]() |

Sources: [source/blender/makesdna/DNA_userdef_types.h:32-218](), [source/blender/makesdna/DNA_userdef_types.h:548-610](), [source/blender/makesdna/DNA_theme_types.h:85-111]()

### Theme Data Hierarchy
Themes are structured to allow both global widget styling and per-editor overrides.

```mermaid
graph TD
    bTheme["bTheme (DNA_theme_types.h)"]
    
    ThemeUI["ThemeUI (tui)"]
    ThemeRegions["ThemeRegions"]
    ThemeCommon["ThemeCommon"]
    ThemeSpaces["ThemeSpace_structures"]
    
    bTheme --> ThemeUI
    bTheme --> ThemeRegions
    bTheme --> ThemeCommon
    bTheme --> ThemeSpaces
    
    ThemeUI --> wcol_regular["uiWidgetColors_wcol_regular"]
    ThemeUI --> wcol_state["uiWidgetStateColors"]
    
    ThemeRegions --> asset_shelf["ThemeRegionsAssetShelf"]
    ThemeRegions --> sidebars["ThemeRegionsSidebars"]
    
    ThemeCommon --> anim["ThemeCommonAnim"]
    ThemeCommon --> curves["ThemeCommonCurves"]
    
    ThemeSpaces --> space_view3d["ThemeSpace_space_view3d"]
    ThemeSpaces --> space_node["space_node"]
```
Sources: [source/blender/makesdna/DNA_theme_types.h:136-224](), [source/blender/makesdna/DNA_theme_types.h:217-260]()

### Widget Color Definition
The `uiWidgetColors` structure defines the visual state of buttons, sliders, and menus.

```mermaid
graph LR
    uiWidgetColors["uiWidgetColors (DNA_theme_types.h)"]
    
    uiWidgetColors --> outline["outline[4]"]
    uiWidgetColors --> inner["inner[4]"]
    uiWidgetColors --> item["item[4]"]
    uiWidgetColors --> text["text[4]"]
    uiWidgetColors --> roundness["roundness"]
```
Sources: [source/blender/makesdna/DNA_theme_types.h:184-196]()

## RNA Exposure System

The RNA system in `rna_userdef.cc` exposes C structures to Python and defines update callbacks that react to user changes [source/blender/makesrna/intern/rna_userdef.cc:1-42]().

### Section Definitions
The preferences sections are defined in `rna_enum_preference_section_items` [source/blender/makesrna/intern/rna_userdef.cc:44-79]().

| Section | RNA Enum | Description |
|---------|----------|-------------|
| Interface | `USER_SECTION_INTERFACE` | UI scaling and translation |
| Themes | `USER_SECTION_THEME` | Color management |
| System | `USER_SECTION_SYSTEM` | GPU, Sound, and Memory |
| Extensions | `USER_SECTION_EXTENSIONS` | Browse and manage extensions [source/blender/makesrna/intern/rna_userdef.cc:51-55]() |

### Update Callbacks
When a property is changed in the UI, RNA triggers update functions to synchronize the application state.

- **Dirty Flagging**: Most preference changes set `prefs.is_dirty` to prompt the user to save if auto-save is disabled [scripts/startup/bl_ui/space_userpref.py:40-42]().
- **GPU Backend**: Preferences allow switching between OpenGL, Metal, and Vulkan backends [source/blender/makesrna/intern/rna_userdef.cc:207-212]().

Sources: [source/blender/makesrna/intern/rna_userdef.cc:207-212](), [scripts/startup/bl_ui/space_userpref.py:23-42]()

## Theme Color Retrieval

The editor interface retrieves colors using `get_color_ptr` in `resources.cc`. This function resolves symbolic color IDs based on the current space and region context.

### Color Lookup Logic
```mermaid
sequenceDiagram
    participant Widget as UI_Drawing_Code
    participant Res as resources.cc_get_color_ptr
    participant State as g_theme_state
    participant Theme as bTheme
    
    Widget->>Res: Request_TH_BACK_for_SPACE_VIEW3D
    Res->>State: Check_current_regionid
    alt Region is HEADER
        Res->>Theme: return ts->header
    else Region is WINDOW
        Res->>Theme: return ts->back
    end
    Res-->>Widget: uchar[4]_color
```
Sources: [source/blender/editors/interface/resources.cc:80-219](), [source/blender/editors/interface/resources.cc:43-47]()

## Versioning and Defaults

### Default Theme
The built-in default theme is defined in C as `U_theme_default`. It provides the baseline for all colors if no user preferences are found [release/datafiles/userdef/userdef_default_theme.c:19-212]().

### Versioning Logic
When a `.blend` file (or `userpref.blend`) is loaded from an older version, `do_versions_theme` in `versioning_userdef.cc` patches the data to maintain visual consistency or adopt new defaults [source/blender/blenloader/intern/versioning_userdef.cc:71-205]().

```c
if (!USER_VERSION_ATLEAST(402, 13)) {
    FROM_DEFAULT_V4_UCHAR(space_text.hilite);
    FROM_DEFAULT_V4_UCHAR(space_console.console_cursor);
}
```
This snippet from `do_versions_theme` [source/blender/blenloader/intern/versioning_userdef.cc:132-135]() demonstrates how theme colors for text highlighting and console cursor are updated if the preferences file is older than version 4.02.13. The `USER_VERSION_ATLEAST` macro [source/blender/blenloader/intern/versioning_userdef.cc:73]() checks the `versionfile` field of the `UserDef` struct against the current Blender version [source/blender/blenkernel/BKE_blender_version.h:23-33]().

Sources: [source/blender/blenloader/intern/versioning_userdef.cc:71-205](), [source/blender/blenloader/intern/versioning_userdef.cc:132-135](), [source/blender/blenloader/intern/versioning_userdef.cc:73](), [source/blender/blenkernel/BKE_blender_version.h:23-33]()

## UI Implementation (Python)

The Preferences window is implemented in `space_userpref.py` [scripts/startup/bl_ui/space_userpref.py:1-50]().

- **Navigation**: The sidebar uses `USERPREF_PT_navigation_bar` to switch between categories using `active_section` [scripts/startup/bl_ui/space_userpref.py:60-89]().
- **Save/Load Menu**: `USERPREF_MT_save_load` handles auto-save toggling, reverting to saved, and factory resets [scripts/startup/bl_ui/space_userpref.py:114-153]().
- **Panel Layout**: Panels inherit from `CenterAlignMixIn` to ensure consistent horizontal alignment across different UI scales and window widths [scripts/startup/bl_ui/space_userpref.py:183-211]().

Sources: [scripts/startup/bl_ui/space_userpref.py:60-211]()

## Extensions Integration

Blender 4.2+ introduced an extension system that handles add-ons and themes. The preferences UI provides a dedicated section for this [source/blender/makesrna/intern/rna_userdef.cc:51-58]().

- **UI Exposure**: The "Extensions" section in Preferences allows browsing and managing local and remote repositories [source/blender/makesrna/intern/rna_userdef.cc:51-55]().
- **Theme Management**: Themes installed via extensions can be edited and saved in the "Themes" section [source/blender/makesrna/intern/rna_userdef.cc:58]().

Sources: [source/blender/makesrna/intern/rna_userdef.cc:51-58]()

---

# Page: Input and Tool System

# Input and Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- release/datafiles/icons_svg/download_done.svg
- release/datafiles/icons_svg/import_export.svg
- scripts/presets/keyconfig/keymap_data/blender_default.py
- scripts/presets/keyconfig/keymap_data/industry_compatible_data.py
- scripts/startup/bl_ui/space_toolsystem_toolbar.py
- source/blender/blenkernel/BKE_preview_image.hh
- source/blender/blenkernel/BKE_wm_runtime.hh
- source/blender/blenkernel/intern/light.cc
- source/blender/blenkernel/intern/multires_reshape_subdivide.cc
- source/blender/blenkernel/intern/preview_image.cc
- source/blender/blenkernel/intern/texture.cc
- source/blender/blenkernel/intern/wm_runtime.cc
- source/blender/blenkernel/intern/world.cc
- source/blender/editors/curve/CMakeLists.txt
- source/blender/editors/datafiles/CMakeLists.txt
- source/blender/editors/include/ED_render.hh
- source/blender/editors/include/ED_undo.hh
- source/blender/editors/include/UI_icons.hh
- source/blender/editors/interface/eyedroppers/eyedropper_colorband.cc
- source/blender/editors/interface/interface_icons.cc
- source/blender/editors/render/render_preview.cc
- source/blender/editors/screen/CMakeLists.txt
- source/blender/editors/screen/screen_draw.cc
- source/blender/editors/space_node/node_shader_preview.cc
- source/blender/editors/space_sequencer/sequencer_ops.cc
- source/blender/editors/undo/CMakeLists.txt
- source/blender/editors/undo/ed_undo.cc
- source/blender/editors/undo/memfile_undo.cc
- source/blender/imbuf/intern/thumbs_blend.cc
- source/blender/makesdna/DNA_meshdata_types.h
- source/blender/makesdna/DNA_windowmanager_types.h

</details>



## Purpose and Scope

This page provides an architectural overview of Blender's Input and Tool System. This subsystem is responsible for translating low-level platform input events into structured user actions, managing active tools across different editors, and driving the brush data structures and asset workflows used in painting, sculpting, and modeling.

For deep technical details on keymap binding creation, default configurations, and template-based generators, see [Keymap Configuration](#4.1). For details on tool system integration, brush metadata, icons, and asset shelf management, see [Tool and Brush Management](#4.2).

---

## System Architecture

The Input and Tool System bridges user input to domain-specific operations through three main subsystems: the GHOST event layer, the Python-driven keymap configuration layer, and the C++ tool/brush management layer.

Title: Input and Tool System Architecture
```mermaid
graph TD
    subgraph "Input Layer"
        KeyPress["User Input Event<br/>(LEFTMOUSE, G, etc)"]
        GHOST["GHOST Input System"]
    end
    
    subgraph "Keymap Layer"
        Params["Params Configuration<br/>(scripts/presets/keyconfig/keymap_data/blender_default.py)"]
        KeymapGen["generate_keymaps()"]
        KeymapData["Keymap Items<br/>(type, value, properties)"]
    end
    
    subgraph "Tool Layer"
        ToolDef["ToolDef<br/>(scripts/startup/bl_ui/space_toolsystem_toolbar.py)"]
        ToolActive["ToolSelectPanelHelper<br/>(Active Tool State)"]
        ToolKeymap["Tool-Specific Keymap"]
    end
    
    subgraph "Brush Layer"
        BrushData["Brush DNA<br/>(DNA_brush_types.h)"]
        BrushAsset["BrushAssetShelf<br/>(bl_ui/properties_paint_common.py)"]
        PaintSettings["UnifiedPaintPanel<br/>(Paint Settings)"]
    end
    
    subgraph "Execution Layer"
        Operator["WM Operator<br/>(wm.tool_set_by_id, etc)"]
        BrushOp["Brush Operations<br/>(paint, sculpt, etc)"]
    end
    
    KeyPress --> GHOST
    GHOST --> KeymapGen
    Params --> KeymapGen
    KeymapGen --> KeymapData
    
    KeymapData --> Operator
    KeymapData --> ToolActive
    
    ToolDef --> ToolActive
    ToolActive --> ToolKeymap
    ToolKeymap --> BrushOp
    
    ToolActive --> BrushAsset
    BrushAsset --> BrushData
    PaintSettings --> BrushData
    
    Operator --> ToolActive
    BrushData --> BrushOp
```

**System Flow**: User input events from GHOST are matched against keymap items generated from configuration parameters (`Params`). Keymap items either invoke window manager operators directly or activate tools via `ToolSelectPanelHelper`. Active tools determine which brush operations are executed and configure brush settings via the asset system.

Sources: [scripts/presets/keyconfig/keymap_data/blender_default.py:5-102](), [scripts/startup/bl_ui/space_toolsystem_toolbar.py:1-20](), [scripts/startup/bl_ui/properties_paint_common.py:16-164]()

---

## Keymap Configuration System

### Params Class
The `Params` class defined in `scripts/presets/keyconfig/keymap_data/blender_default.py` and `scripts/presets/keyconfig/keymap_data/industry_compatible_data.py` centralizes user-facing configuration options that control keymap generation. It defines high-level preferences such as selection button mapping, emulation modes, and navigation modifiers.

| Parameter | Code Entity | Purpose |
|-----------|-------------|---------|
| Select Mouse | `self.select_mouse` | Primary selection button (`LEFTMOUSE` / `RIGHTMOUSE`) [scripts/presets/keyconfig/keymap_data/blender_default.py:137-161]() |
| Tool Mouse | `self.tool_mouse` | Button used for active tool interaction [scripts/presets/keyconfig/keymap_data/blender_default.py:140-164]() |
| Space Action | `self.spacebar_action` | Maps Spacebar to `TOOL`, `PLAY`, or `SEARCH` [scripts/presets/keyconfig/keymap_data/blender_default.py:112]() |
| Fallback Tool | `self.use_fallback_tool` | Enables tool fallback logic for RMB select [scripts/presets/keyconfig/keymap_data/blender_default.py:117]() |

Sources: [scripts/presets/keyconfig/keymap_data/blender_default.py:25-102](), [scripts/presets/keyconfig/keymap_data/industry_compatible_data.py:8-28]()

### Keymap Generation
Keymaps are compiled dynamically using template functions that iterate over configuration parameters to build binding collections. Templates such as `_template_items_basic_tools` enforce uniform shortcuts across distinct editor modes.

Title: Keymap Item Generation Flow
```mermaid
graph LR
    Params["Params Instance"] --> Templates["Template Functions<br/>(_template_items_*)"]
    Templates --> KMIGen["Keymap Item Generation"]
    
    KMIGen --> OpTool["op_tool()<br/>wm.tool_set_by_id"]
    KMIGen --> OpMenu["op_menu()<br/>wm.call_menu"]
    
    OpTool --> KMList["Keymap Items List"]
    OpMenu --> KMList
    
    KMList --> KeymapTuple["(name, space_type, items)"]
```

For details, see [Keymap Configuration](#4.1).

Sources: [scripts/presets/keyconfig/keymap_data/blender_default.py:135-173](), [scripts/presets/keyconfig/keymap_data/industry_compatible_data.py:43-65](), [scripts/presets/keyconfig/keymap_data/industry_compatible_data.py:115-125]()

---

## Tool and Brush Management

### Tool System Architecture
Blender relies on an active tool paradigm where tools define their own keymaps, cursor representations, and property panels. Tools are registered using `ToolDef` instances and managed by `ToolSelectPanelHelper` [scripts/startup/bl_ui/space_toolsystem_toolbar.py:29-32]().

Tools can bind directly to operators or manage brushes. Workspace toolbars query the active context to render appropriate tool settings and popup asset shelves.

### Brush Asset System
Brushes are data-blocks managed through the Asset System. The `BrushAssetShelf` UI component provides visual selection and filtering of brushes based on the active tool type and workspace mode [scripts/startup/bl_ui/properties_paint_common.py:33-35]().

Title: Tool to Brush Asset Association
```mermaid
graph TD
    subgraph "UI Layer"
        ActiveTool["ToolSelectPanelHelper<br/>tool_active_from_context()"]
        AssetShelf["BrushAssetShelf<br/>bl_activate_operator"]
    end
    
    subgraph "Data Layer"
        ToolData["ToolDef<br/>idname: builtin.brush.draw"]
        BrushID["Brush (DNA_brush_types.h)<br/>sculpt_brush_type: DRAW"]
        AssetMeta["AssetMetaData<br/>brush_type_prop: 'sculpt_brush_type'"]
    end
    
    ActiveTool --> ToolData
    ToolData --> AssetShelf
    AssetShelf --> AssetMeta
    AssetMeta --> BrushID
```

For details, see [Tool and Brush Management](#4.2).

Sources: [scripts/startup/bl_ui/properties_paint_common.py:16-164](), [scripts/startup/bl_ui/space_view3d.py:77-81](), [source/blender/makesrna/intern/rna_brush.cc:148-183]()

---

## Brush Data Structures

The core `Brush` DNA structure encapsulates parameters for all painting, sculpting, and shading operations, utilizing specialized substructures for distinct modes.

| Sub-Structure | Code Entity | Role |
|---------------|-------------|------|
| `Brush` | `struct Brush` | Primary data-block for all brush types. |
| `GpencilSettings` | `BrushGpencilSettings` | Settings specific to Grease Pencil workflows. |
| `SculptSettings` | `BrushCurvesSculptSettings` | Settings for Curves Sculpt mode. |
| `AutoMasking` | `MeshAutomaskingSettings` | Topology and face set masking parameters. |

Brush initialization routines set up default falloff curves, cavity profiles, and unified paint randomization settings upon creation.

Sources: [source/blender/blenkernel/intern/scene.cc:141-207](), [source/blender/makesrna/intern/rna_brush.cc:148-183](), [source/blender/makesrna/intern/rna_brush.cc:95-146]()

---

# Page: Keymap Configuration

# Keymap Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- release/datafiles/icons_svg/download_done.svg
- release/datafiles/icons_svg/import_export.svg
- scripts/modules/bl_keymap_utils/keymap_from_toolbar.py
- scripts/modules/bl_keymap_utils/keymap_hierarchy.py
- scripts/presets/keyconfig/keymap_data/blender_default.py
- scripts/presets/keyconfig/keymap_data/industry_compatible_data.py
- scripts/startup/bl_operators/wm.py
- scripts/startup/bl_ui/space_toolsystem_common.py
- scripts/startup/bl_ui/space_toolsystem_toolbar.py
- scripts/startup/bl_ui/space_topbar.py
- source/blender/blenkernel/BKE_preview_image.hh
- source/blender/blenkernel/BKE_wm_runtime.hh
- source/blender/blenkernel/intern/light.cc
- source/blender/blenkernel/intern/multires_reshape_subdivide.cc
- source/blender/blenkernel/intern/preview_image.cc
- source/blender/blenkernel/intern/texture.cc
- source/blender/blenkernel/intern/wm_runtime.cc
- source/blender/blenkernel/intern/world.cc
- source/blender/editors/curve/CMakeLists.txt
- source/blender/editors/datafiles/CMakeLists.txt
- source/blender/editors/grease_pencil/intern/grease_pencil_ops.cc
- source/blender/editors/include/ED_render.hh
- source/blender/editors/include/ED_undo.hh
- source/blender/editors/include/UI_icons.hh
- source/blender/editors/interface/eyedroppers/eyedropper_colorband.cc
- source/blender/editors/interface/interface_icons.cc
- source/blender/editors/io/io_ops.cc
- source/blender/editors/io/io_otio_ops.cc
- source/blender/editors/io/io_otio_ops.hh
- source/blender/editors/render/render_preview.cc
- source/blender/editors/screen/CMakeLists.txt
- source/blender/editors/screen/screen_draw.cc
- source/blender/editors/space_node/node_shader_preview.cc
- source/blender/editors/space_sequencer/sequencer_ops.cc
- source/blender/editors/undo/CMakeLists.txt
- source/blender/editors/undo/ed_undo.cc
- source/blender/editors/undo/memfile_undo.cc
- source/blender/imbuf/intern/thumbs_blend.cc
- source/blender/io/otio/CMakeLists.txt
- source/blender/io/otio/IO_otio.cc
- source/blender/io/otio/IO_otio.hh
- source/blender/io/otio/importer/otio_import.cc
- source/blender/io/otio/importer/otio_import.hh
- source/blender/io/otio/importer/otio_import_kdenlive.cc
- source/blender/io/otio/importer/otio_import_kdenlive.hh
- source/blender/io/otio/intern/otio_metadata.cc
- source/blender/io/otio/intern/otio_metadata.hh
- source/blender/makesdna/DNA_meshdata_types.h
- source/blender/makesdna/DNA_windowmanager_types.h

</details>



## Purpose and Scope

This document covers Blender's **keymap configuration system**, which defines keyboard and mouse input bindings for operators and tools throughout the application. The keymap system is template-based, allowing the generation of multiple keymap presets (default, industry-compatible) from parameterized Python scripts.

**Related pages:**
- For tool system integration and brush activation, see [Tool and Brush Management (4.2)]()
- For low-level input event handling and the Window Manager event system, see [GHOST and Window Management (3.2)]()
- For UI widget event processing, see [Layout and Event Handling (3.1)]()

Sources: [scripts/presets/keyconfig/keymap_data/blender_default.py:1-20]()

---

## System Overview

Blender's keymap configuration system uses a **template-based generation approach** where Python scripts generate complete keymaps from configurable parameters. This architecture separates the definition of input logic from the specific key assignments, enabling multiple keymap presets (default, industry-compatible) derived from the same logic and parameterized variations via the `Params` class.

### Keymap Data Flow: Generation to Runtime

The following diagram bridges the Python-based configuration logic to the C++ runtime entities, mapping natural language subsystem names directly to code entities (`class Params`, `struct wmWindowManager`, `struct wmKeyMap`, etc.).

**Diagram: Keymap Generation and Runtime Association**

```mermaid
graph TB
    subgraph "Python_Configuration_Space"
        Params["class Params (blender_default.py)"]
        DefaultGen["generate_keymaps() (blender_default.py)"]
        IndustryGen["generate_keymaps() (industry_compatible_data.py)"]
        Templates["_template_items_* functions"]
    end
    
    subgraph "C++_Runtime_Space_Window_Manager"
        WM["struct wmWindowManager (DNA_windowmanager_types.h)"]
        KM["struct wmKeyMap (DNA_windowmanager_types.h)"]
        KMI["struct wmKeyMapItem (DNA_windowmanager_types.h)"]
        Handlers["struct wmEventHandler_Keymap (WM_api.hh)"]
    end
    
    subgraph "Input_Processing_Space"
        GHOST["GHOST_ISystem Event"]
        WM_Event["struct wmEvent (wm_event_types.hh)"]
    end

    DefaultGen -->|Returns_list_of_tuples| Params
    IndustryGen -->|Returns_list_of_tuples| Params
    Templates --> DefaultGen
    
    DefaultGen -->|Loaded_into| WM
    WM -->|Contains_list_of| KM
    KM -->|Contains_list_of| KMI
    
    GHOST -->|Converted_to| WM_Event
    WM_Event -->|Matched_against| Handlers
    Handlers -->|References| KM
```

Sources: [scripts/presets/keyconfig/keymap_data/blender_default.py:5-20](), [scripts/presets/keyconfig/keymap_data/industry_compatible_data.py:8-29]()

---

## Params Configuration Class

The `Params` class in `blender_default.py` encapsulates all configurable keymap parameters. It is used to drive the conditional logic inside keymap generator functions. The industry-compatible keymap uses a separate `Params` implementation with fixed defaults for a left-click workflow.

### Core Parameters and Logic

The class uses `__slots__` for performance and defines defaults for selection behavior, tool activation, and experimental features.

| Parameter | Default | Purpose |
| :--- | :--- | :--- |
| `select_mouse` | `'RIGHT'` | Primary selection button (`'LEFT'` or `'RIGHT'`). [scripts/presets/keyconfig/keymap_data/blender_default.py:108]() |
| `spacebar_action` | `'TOOL'` | Action for Spacebar (`'TOOL'`, `'PLAY'`, `'SEARCH'`). [scripts/presets/keyconfig/keymap_data/blender_default.py:112]() |
| `use_fallback_tool` | `False` | Use fallback tool (e.g., box select) instead of tweak for RMB select. [scripts/presets/keyconfig/keymap_data/blender_default.py:117]() |
| `use_v3d_tab_menu` | `False` | Swap Tab and Ctrl-Tab for Pie Menu access. [scripts/presets/keyconfig/keymap_data/blender_default.py:119]() |
| `use_alt_navigation` | `True` | Change modal keys to avoid conflicts with Alt-navigation. [scripts/presets/keyconfig/keymap_data/blender_default.py:125]() |

Sources: [scripts/presets/keyconfig/keymap_data/blender_default.py:25-129](), [scripts/presets/keyconfig/keymap_data/industry_compatible_data.py:8-29]()

### Derived Event State

The `Params` class computes complex event dictionaries during initialization to simplify binding definitions. For example, it determines whether the context menu is bound to `W` (Right Mouse Select) or `RIGHTMOUSE` (Left Mouse Select) [scripts/presets/keyconfig/keymap_data/blender_default.py:146-173]().

```python
# Derived in blender_default.py
self.select_tweak_event = {"type": self.select_mouse, "value": 'CLICK_DRAG'}
self.tool_tweak_event = {"type": self.tool_mouse, "value": 'CLICK_DRAG'}
self.tool_maybe_tweak_event = {"type": self.tool_mouse, "value": self.tool_maybe_tweak_value}
```

Sources: [scripts/presets/keyconfig/keymap_data/blender_default.py:89-102](), [scripts/presets/keyconfig/keymap_data/blender_default.py:146-173]()

---

## Keymap Item Structure and Templates

A Keymap Item (KMI) is defined as a tuple: `(operator_idname, event_dict, properties_dict)`. In the industry-compatible preset, wrappers like `op_menu` and `op_tool` are used to generate these tuples consistently [scripts/presets/keyconfig/keymap_data/industry_compatible_data.py:43-64]().

### Template Functions

Templates are used to generate standard sets of bindings for common operations.

*   **`_template_items_context_menu`**: Generates bindings for context menus, supporting both a primary key and the `APP` (Menu) key [scripts/presets/keyconfig/keymap_data/industry_compatible_data.py:70-74]().
*   **`_template_items_tool_select`**: Standardizes selection behavior, including "deselect all" on click and "extend" on shift-click [scripts/presets/keyconfig/keymap_data/industry_compatible_data.py:128-134]().
*   **`_template_items_editmode_mesh_select_mode`**: Generates vertex/edge/face mode toggle bindings for the number keys [scripts/presets/keyconfig/keymap_data/industry_compatible_data.py:164-175]().

Sources: [scripts/presets/keyconfig/keymap_data/industry_compatible_data.py:43-175]()

### Selection Logic Diagram

The logic for selection varies significantly based on whether Left or Right mouse selection is active.

**Diagram: Selection Event Mapping Logic**

```mermaid
graph TD
    Start["_template_items_tool_select()"]
    CheckLMB{"params.select_mouse == 'LEFTMOUSE'?"}
    
    subgraph "Left_Mouse_Selection_Path"
        LMB_Click["Select CLICK"]
        LMB_Tweak["Transform CLICK_DRAG"]
        RMB_Context["Context Menu RIGHTMOUSE PRESS"]
    end
    
    subgraph "Right_Mouse_Selection_Path"
        RMB_Press["Select RIGHTMOUSE PRESS"]
        LMB_Tool["Active Tool LEFTMOUSE PRESS"]
        W_Key["Context Menu W Key PRESS"]
    end
    
    CheckLMB -->|Yes| LMB_Click
    CheckLMB -->|Yes| LMB_Tweak
    CheckLMB -->|Yes| RMB_Context
    
    CheckLMB -->|No| RMB_Press
    CheckLMB -->|No| LMB_Tool
    CheckLMB -->|No| W_Key
```

Sources: [scripts/presets/keyconfig/keymap_data/blender_default.py:135-173]()

---

## Tool System Integration

The keymap system is tightly coupled with the `ToolSystem`. Each tool definition specifies a `keymap` name which must match a generated keymap in the configuration scripts [scripts/startup/bl_ui/space_toolsystem_toolbar.py:118-170]().

### Tool and Keymap Association

Tools are defined using the `ToolDef` class and linked to specific keymaps. The UI header in the 3D View dynamically retrieves the active tool and its associated settings [scripts/startup/bl_ui/space_topbar.py:78-87]().

| Tool ID | Space Type | Keymap Name (Derived) |
| :--- | :--- | :--- |
| `builtin.cursor` | `VIEW_3D` | `3D View Tool: Cursor` [scripts/startup/bl_ui/space_toolsystem_toolbar.py:130]() |
| `builtin.measure` | `VIEW_3D` | `3D View Tool: Measure` [scripts/startup/bl_ui/space_toolsystem_toolbar.py:169]() |

Sources: [scripts/startup/bl_ui/space_topbar.py:78-87](), [scripts/startup/bl_ui/space_toolsystem_toolbar.py:118-170]()

---

## Paint and Brush Configuration

Keymaps for painting and sculpting are context-dependent and interact with the `Brush` and `ToolSettings` data structures [scripts/startup/bl_ui/space_topbar.py:99-104]().

### Brush Data and Falloff
Brushes use curve mappings for falloff and pressure sensitivity. The system supports various brush categories and data block attributes [source/blender/editors/render/render_preview.cc:49]().

| Struct Member | Type | Purpose |
| :--- | :--- | :--- |
| `curve_rand_hue` | `CurveMapping` | Random hue variation per stroke [source/blender/editors/render/render_preview.cc:51]() |
| `curve_strength` | `CurveMapping` | Pressure/Distance to strength mapping [source/blender/editors/render/render_preview.cc:51]() |

Sources: [source/blender/editors/render/render_preview.cc:49-51]()

### Runtime Configuration Association

The following diagram bridges the UI layout components to the underlying C++ data structures for paint and brush management, connecting code entities such as `ToolSettings`, `Brush`, and `PreviewImage`.

**Diagram: UI to Paint Configuration Mapping**

```mermaid
graph LR
    UI["TOPBAR_PT_tool_fallback (space_topbar.py)"]
    Settings["ToolSettings (DNA_scene_types.h)"]
    Brush["struct Brush (DNA_brush_types.h)"]
    Shelf["BrushAssetShelf (properties_paint_common.py)"]
    Prv["PreviewImage (BKE_preview_image.hh)"]
    
    UI -->|Accesses| Settings
    UI -->|Draws| Shelf
    Shelf -->|Activates| Brush
    Brush -->|HasPreview| Prv
```

Sources: [scripts/startup/bl_ui/space_topbar.py:99-104](), [source/blender/blenkernel/intern/preview_image.cc:23-38]()

---

## Asset-Based Brushes

Blender introduces an asset-based brush system where brushes are managed via an `AssetShelf`. The `BrushAssetShelf` class handles filtering brushes by tool compatibility and mode (Sculpt, Paint, etc.) [scripts/startup/bl_ui/space_toolsystem_toolbar.py:33-35]().

*   **Filtering**: Brushes are filtered to ensure only brushes compatible with the active tool are displayed [scripts/startup/bl_ui/space_toolsystem_toolbar.py:33-35]().
*   **Activation**: Specialized operators handle brush selection and activation from the shelf interface.

Sources: [scripts/startup/bl_ui/space_toolsystem_toolbar.py:29-35]()

---

# Page: Tool and Brush Management

# Tool and Brush Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- release/datafiles/icons_svg/download_done.svg
- release/datafiles/icons_svg/import_export.svg
- scripts/presets/keyconfig/keymap_data/blender_default.py
- scripts/presets/keyconfig/keymap_data/industry_compatible_data.py
- scripts/startup/bl_ui/properties_paint_common.py
- scripts/startup/bl_ui/space_toolsystem_toolbar.py
- scripts/startup/bl_ui/space_view3d.py
- scripts/startup/bl_ui/space_view3d_toolbar.py
- source/blender/blenkernel/BKE_brush.hh
- source/blender/blenkernel/BKE_preview_image.hh
- source/blender/blenkernel/BKE_wm_runtime.hh
- source/blender/blenkernel/intern/brush.cc
- source/blender/blenkernel/intern/light.cc
- source/blender/blenkernel/intern/multires_reshape_subdivide.cc
- source/blender/blenkernel/intern/preview_image.cc
- source/blender/blenkernel/intern/texture.cc
- source/blender/blenkernel/intern/wm_runtime.cc
- source/blender/blenkernel/intern/world.cc
- source/blender/bmesh/CMakeLists.txt
- source/blender/bmesh/intern/bmesh_opdefines.cc
- source/blender/bmesh/intern/bmesh_operators.hh
- source/blender/bmesh/intern/bmesh_operators_private.hh
- source/blender/bmesh/operators/bmo_fit_edge_loops_to_annotation.cc
- source/blender/editors/curve/CMakeLists.txt
- source/blender/editors/datafiles/CMakeLists.txt
- source/blender/editors/include/ED_render.hh
- source/blender/editors/include/ED_undo.hh
- source/blender/editors/include/UI_icons.hh
- source/blender/editors/interface/eyedroppers/eyedropper_colorband.cc
- source/blender/editors/interface/interface_icons.cc
- source/blender/editors/mesh/CMakeLists.txt
- source/blender/editors/mesh/editmesh_fit_edge_loops_to_annotation.cc
- source/blender/editors/mesh/mesh_intern.hh
- source/blender/editors/mesh/mesh_ops.cc
- source/blender/editors/render/render_preview.cc
- source/blender/editors/screen/CMakeLists.txt
- source/blender/editors/screen/screen_draw.cc
- source/blender/editors/space_node/node_shader_preview.cc
- source/blender/editors/space_sequencer/sequencer_ops.cc
- source/blender/editors/undo/CMakeLists.txt
- source/blender/editors/undo/ed_undo.cc
- source/blender/editors/undo/memfile_undo.cc
- source/blender/imbuf/intern/thumbs_blend.cc
- source/blender/makesdna/DNA_brush_enums.h
- source/blender/makesdna/DNA_brush_types.h
- source/blender/makesdna/DNA_meshdata_types.h
- source/blender/makesdna/DNA_windowmanager_types.h
- source/blender/makesrna/intern/rna_brush.cc
- source/blender/makesrna/intern/rna_sculpt_paint.cc

</details>



This page documents how Blender manages tools and brushes across painting and sculpting modes. It covers the tool system's integration with brush assets, the data structures used to represent brushes, icon and preview management, and how tools are activated and configured.

For information about keymap configuration and tool binding, see [Keymap Configuration](#4.1). For details on paint stroke execution and PBVH integration, see [Paint System Architecture](#5.1) and [Stroke Processing and PBVH](#5.2).

## Tool System Architecture

The tool system provides a unified framework for activating and managing tools across different modes. Tools can use brushes or operate independently. The system is defined primarily in Python with integration points in C/C++.

### Tool Definition and Registration

Tools are defined using the `ToolDef` class and registered through `ToolSelectPanelHelper`. Each space type (`VIEW_3D`, `IMAGE_EDITOR`, etc.) has its own tool definitions organized by mode. The tool header in the 3D Viewport (`VIEW3D_HT_tool_header`) dynamically draws settings based on the active tool and mode [scripts/startup/bl_ui/space_view3d.py:59-82]().

**Tool Definition Flow**

```mermaid
graph TD
    ToolDef["ToolDef Class<br/>(bl_ui.space_toolsystem_common.ToolDef)"]
    ToolRegistry["Tool Registry<br/>Per Space & Mode"]
    ToolHelper["ToolSelectPanelHelper"]
    wmOperator["wm.tool_set_by_id"]
    ActiveTool["Active Tool Context<br/>WorkSpace.tools"]
    ToolHeader["VIEW3D_HT_tool_header<br/>(scripts/startup/bl_ui/space_view3d.py)"]
    
    ToolDef -->|"Registers"| ToolRegistry
    ToolHelper -->|"Manages"| ToolRegistry
    wmOperator -->|"Activates"| ActiveTool
    ToolRegistry -->|"Provides"| ActiveTool
    
    ActiveTool -->|"tool.use_brushes"| BrushSystem["Brush System"]
    ActiveTool -->|"tool.idname"| Keymap["Tool Keymap"]
    ActiveTool -->|"draw_tool_settings()"| ToolHeader
```
Sources: [scripts/startup/bl_ui/space_view3d.py:59-82](), [scripts/startup/bl_ui/properties_paint_common.py:46-71](), [scripts/startup/bl_ui/space_view3d.py:126-154]()

**Tool Definition Structure**

| Property | Type | Purpose |
|----------|------|---------|
| `idname` | str | Unique identifier (e.g., `"builtin.brush"`) |
| `label` | str | Display name |
| `icon` | str | Icon identifier |
| `use_brushes` | bool | Whether tool uses brush system |
| `brush_type` | str | Required brush type for this tool (e.g. `'DRAW'`, `'ANY'`) |

Sources: [scripts/startup/bl_ui/properties_paint_common.py:46-71](), [scripts/startup/bl_ui/space_view3d.py:130-154]()

Sources: [scripts/startup/bl_ui/space_view3d.py:59-184](), [scripts/startup/bl_ui/properties_paint_common.py:46-71]()

---

## Brush Data Structures

Brushes are stored as ID datablocks (`ID_BR`) and contain settings for painting, sculpting, and other artistic operations. The brush system supports multiple modes, each with specialized settings stored in the `Brush` struct.

### Brush ID Datablock Structure

The `Brush` structure includes core settings like size and color, along with specialized sub-structs for different modes like Grease Pencil (`BrushGpencilSettings`) or Curves Sculpting (`BrushCurvesSculptSettings`). These are initialized via `brush_init_data` [source/blender/blenkernel/intern/brush.cc:58-79]().

**Core Brush Components**

```mermaid
graph TB
    Brush["Brush (ID_BR)<br/>(source/blender/makesdna/DNA_brush_types.h)"]
    Init["brush_init_data()<br/>(source/blender/blenkernel/intern/brush.cc)"]
    
    subgraph "Core Settings"
        Size["size<br/>alpha<br/>strength"]
        Color["rgb[3]<br/>secondary_rgb[3]"]
        Texture["mtex (MTex)<br/>mask_mtex (MTex)"]
    end
    
    subgraph "Mode Settings"
        GPencil["gpencil_settings<br/>(BrushGpencilSettings)"]
        Curves["curves_sculpt_settings<br/>(BrushCurvesSculptSettings)"]
        Automasking["mesh_automasking_settings<br/>(MeshAutomaskingSettings)"]
    end
    
    subgraph "Asset Data"
        Preview["preview (PreviewImage)"]
        AssetRef["brush_asset_reference<br/>(AssetWeakReference)"]
    end
    
    Init -->|"Allocates/Sets Defaults"| Brush
    Brush --> Size
    Brush --> Color
    Brush --> Texture
    Brush --> GPencil
    Brush --> Curves
    Brush --> Automasking
    Brush --> Preview
    Brush --> AssetRef
```
Sources: [source/blender/makesdna/DNA_brush_types.h:1-100](), [source/blender/blenkernel/intern/brush.cc:58-79](), [source/blender/makesrna/intern/rna_brush.cc:11-30]()

### Brush Type System

Each mode has its own brush type enumeration that determines the brush's behavior. These are defined in RNA and mapped to DNA constants. For example, `SCULPT_BRUSH_TYPE_DRAW` defines a standard sculpt draw brush [source/blender/makesrna/intern/rna_brush.cc:148-187]().

| Mode | Property | Enum Type | Example Values |
|------|----------|-----------|----------------|
| Sculpt | `sculpt_brush_type` | `rna_enum_brush_sculpt_brush_type_items` | DRAW, CLAY, GRAB, SMOOTH, CLOTH |
| Grease Pencil | `gpencil_brush_type` | `rna_enum_gpencil_brush_type` | DRAW, FILL, ERASE, TINT |
| Sculpt Curves | `curves_sculpt_brush_type` | `rna_enum_brush_curves_sculpt_brush_type_items` | ADD, COMB, DELETE, SNAKE_HOOK |

Sources: [source/blender/makesrna/intern/rna_brush.cc:148-187](), [scripts/startup/bl_ui/space_view3d.py:130-154]()

Sources: [source/blender/blenkernel/intern/brush.cc:58-152](), [source/blender/makesrna/intern/rna_brush.cc:32-187]()

---

## Brush Asset Management and Previews

Blender integrates brushes deeply with the asset system and maintains robust icon/preview generation pipelines for UI feedback.

### Brush Asset Shelf System

The `BrushAssetShelf` class provides a context-aware UI for brush selection, appearing as a tray at the bottom of the viewport in paint modes [scripts/startup/bl_ui/properties_paint_common.py:16-30](). It uses `bl_activate_operator = "BRUSH_OT_asset_activate"` to handle asset activation [scripts/startup/bl_ui/properties_paint_common.py:25]().

**Asset Shelf Architecture**

```mermaid
graph TD
    AssetShelf["BrushAssetShelf<br/>(scripts/startup/bl_ui/properties_paint_common.py)"]
    
    subgraph "Shelf Per Mode"
        SculptShelf["VIEW3D_AST_brush_sculpt"]
        VPaintShelf["VIEW3D_AST_brush_vertex_paint"]
        WPaintShelf["VIEW3D_AST_brush_weight_paint"]
        TPaintShelf["VIEW3D_AST_brush_texture_paint"]
        GPaintShelf["VIEW3D_AST_brush_gpencil_paint"]
    end
    
    AssetShelf --> SculptShelf
    AssetShelf --> VPaintShelf
    AssetShelf --> WPaintShelf
    AssetShelf --> TPaintShelf
    AssetShelf --> GPaintShelf
    
    AssetShelf -->|"bl_activate_operator"| ActivateOp["BRUSH_OT_asset_activate"]
    AssetShelf -->|"asset_poll()"| FilterLogic["Brush Type Filtering"]
    AssetShelf -->|"get_active_asset()"| ActiveBrush["Active Brush Display"]
```
Sources: [scripts/startup/bl_ui/properties_paint_common.py:16-30](), [scripts/startup/bl_ui/properties_paint_common.py:146-172]()

### Icon and Preview Rendering Architecture

Previews for brushes and icons are managed via `ShaderPreview`, `IconPreview`, and centralized icon structures defined in the interface subsystem (`source/blender/editors/interface/interface_icons.cc`) [source/blender/editors/render/render_preview.cc:117-164](), [source/blender/editors/interface/interface_icons.cc:65-114]().

- **`ED_preview_ensure_dbase`**: Initializes background main databases for rendering previews (such as shader balls or custom brush setups) [source/blender/editors/render/render_preview.cc:194-212]().
- **`DrawInfo`**: Stores type-specific data for UI icon rendering (`ICON_TYPE_SVG_MONO`, `ICON_TYPE_VECTOR`, `ICON_TYPE_BUFFER`, etc.) [source/blender/editors/interface/interface_icons.cc:87-114]().

Sources: [scripts/startup/bl_ui/properties_paint_common.py:16-172](), [source/blender/editors/render/render_preview.cc:110-212](), [source/blender/editors/interface/interface_icons.cc:65-114]()

---

## Tool Activation and Configuration

Tools are activated via the window manager, which updates the scene's tool settings and triggers UI refreshes.

### Unified Paint Settings

Blender maintains unified settings for paint modes within the `Scene` datablock. The `ToolSettings` struct inside `Scene` holds unified colors, curves, and brush references. These settings are initialized with default curves for randomization and falloff during scene creation.

| Setting | Purpose |
|---------|---------|
| `unified_paint_settings` | Shared size/color across modes |
| `gp_sculpt.cur_falloff` | Default falloff for Grease Pencil |
| `particle.brush` | Brush array for particle editing |

Sources: [scripts/startup/bl_ui/space_view3d.py:155-184]()

---

## Paint Stroke Execution

The stroke system manages the lifecycle of a painting or sculpting operation, handling input sampling, step updates, and immediate cursor feedback.

### Stroke Configuration

Brushes define how strokes are applied via `stroke_method` (e.g., `DOTS`, `SPACE`, `AIRBRUSH`) [source/blender/makesrna/intern/rna_brush.cc:38-67]().

**Paint Stroke Update Flow**

```mermaid
graph TD
    Start["PaintStroke::update(bContext *C, Brush &brush, PaintMode mode, ...)"]
    
    A[/"Get Scene and Paint Data<br/>(CTX_data_scene, BKE_paint_get_active_from_paintmode)"/]
    B{{"Brush Requires Location?<br/>(paint_brush_type_require_location)"}}
    C{{"Brush Requires In-between Events?<br/>(paint_brush_type_require_inbetween_mouse_events)"}}
    D{{"Use Scene Spacing?<br/>(paint_stroke_use_scene_spacing)"}}
    E[/"Sample Location<br/>(paint_sample_location)"/]
    F[/"Apply Randomization<br/>(do_random, do_random_mask)"/]
    G[/"Process Stroke Step<br/>(paint_stroke_step)"/]
    H[/"Update Last Mouse Position<br/>(last_mouse_position)"/]
    End["Return success/failure"]

    Start --> A
    A --> B
    B -- "Yes" --> E
    B -- "No" --> C
    E --> C
    C -- "Yes" --> D
    C -- "No" --> G
    D -- "Yes" --> G
    D -- "No" --> G
    G --> F
    F --> H
    H --> End
```
Sources: [source/blender/editors/sculpt_paint/paint_stroke.cc:227-235](), [source/blender/editors/sculpt_paint/paint_stroke.cc:153-173]()

Sources: [source/blender/makesrna/intern/rna_brush.cc:38-67]()

---

## Summary

The Tool and Brush system in Blender combines:
1.  **Data Layer**: DNA `Brush` structures and scene datablocks [source/blender/blenkernel/intern/brush.cc:58-79]().
2.  **Asset & Preview Layer**: `BrushAssetShelf` and `ShaderPreview`/`IconPreview` rendering subsystems [scripts/startup/bl_ui/properties_paint_common.py:16-30](), [source/blender/editors/render/render_preview.cc:117-164]().
3.  **UI Layer**: `VIEW3D_HT_tool_header` and icon definitions (`DrawInfo`) [scripts/startup/bl_ui/space_view3d.py:59-82](), [source/blender/editors/interface/interface_icons.cc:87-114]().
4.  **Execution Layer**: `PaintStroke` update loops and input configurations [source/blender/editors/sculpt_paint/paint_stroke.cc:227-235]().

Sources: [source/blender/blenkernel/intern/brush.cc](), [scripts/startup/bl_ui/properties_paint_common.py](), [source/blender/editors/render/render_preview.cc](), [source/blender/editors/interface/interface_icons.cc]()

---

# Page: Painting and Sculpting

# Painting and Sculpting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/blender/blenkernel/BKE_paint.hh
- source/blender/blenkernel/BKE_paint_types.hh
- source/blender/blenkernel/intern/paint.cc
- source/blender/editors/sculpt_paint/curves/sculpt_add.cc
- source/blender/editors/sculpt_paint/curves/sculpt_density.cc
- source/blender/editors/sculpt_paint/curves/sculpt_ops.cc
- source/blender/editors/sculpt_paint/grease_pencil/draw_ops.cc
- source/blender/editors/sculpt_paint/mesh/brushes/clay_strips.cc
- source/blender/editors/sculpt_paint/mesh/brushes/draw_vector_displacement.cc
- source/blender/editors/sculpt_paint/mesh/brushes/mask.cc
- source/blender/editors/sculpt_paint/mesh/brushes/plane.cc
- source/blender/editors/sculpt_paint/mesh/brushes/relax.cc
- source/blender/editors/sculpt_paint/mesh/brushes/surface_smooth.cc
- source/blender/editors/sculpt_paint/mesh/mesh_brush_common.hh
- source/blender/editors/sculpt_paint/mesh/mesh_paint.cc
- source/blender/editors/sculpt_paint/mesh/mesh_paint.hh
- source/blender/editors/sculpt_paint/mesh/paint_cursor.cc
- source/blender/editors/sculpt_paint/mesh/paint_image_ops_paint.cc
- source/blender/editors/sculpt_paint/mesh/paint_vertex.cc
- source/blender/editors/sculpt_paint/mesh/paint_weight.cc
- source/blender/editors/sculpt_paint/mesh/sculpt.cc
- source/blender/editors/sculpt_paint/mesh/sculpt_cloth.hh
- source/blender/editors/sculpt_paint/mesh/sculpt_color.hh
- source/blender/editors/sculpt_paint/mesh/sculpt_intern.hh
- source/blender/editors/sculpt_paint/mesh/sculpt_paint_color.cc
- source/blender/editors/sculpt_paint/mesh/vw_paint_intern.hh
- source/blender/editors/sculpt_paint/paint_cursor.cc
- source/blender/editors/sculpt_paint/paint_intern.hh
- source/blender/editors/sculpt_paint/paint_sample_color.cc
- source/blender/editors/sculpt_paint/paint_stroke.cc

</details>



The Painting and Sculpting system provides interactive mesh deformation and surface attribute modification capabilities. This encompasses sculpting (geometric deformation), vertex painting (color attributes), weight painting (vertex groups), and texture painting (image-based painting). All modes share common infrastructure for brush management, stroke processing, and paint settings while implementing mode-specific operations.

## System Overview

The system is divided into a shared core for brush/stroke logic and specialized backends for different data types (Mesh, BMesh, Grids). Sculpting uses the `bke::pbvh::Tree` spatial acceleration structure [source/blender/editors/sculpt_paint/mesh/sculpt_intern.hh:158-160](), while painting modes apply attributes to vertices or image textures.

### Common Architecture

The following diagram illustrates how shared infrastructure relates to mode-specific implementations and the UI.

```mermaid
graph TD
    subgraph "Shared_Infrastructure"
        BrushDNA["Brush (DNA_brush_types.h)"] --> PaintStruct["Paint (BKE_paint.hh)"]
        PaintStruct --> UnifiedPaintSettings["UnifiedPaintSettings"]
        PaintStrokeStruct["PaintStroke (paint_intern.hh)"] --> PaintStruct
    end

    subgraph "Mode_Implementations"
        PaintStrokeStruct --> SculptMode["Sculpt Mode"]
        PaintStrokeStruct --> VertexPaint["Vertex Paint"]
        PaintStrokeStruct --> WeightPaint["Weight Paint"]
        PaintStrokeStruct --> TexturePaint["Texture Paint"]
    end

    subgraph "UI_and_Input"
        WMToolsSystem["WM_toolsystem"] --> BrushDNA
        PaintCursorCC["paint_cursor.cc"] --> PaintStruct
    end
```
Sources: [source/blender/editors/sculpt_paint/paint_stroke.cc:64-75](), [source/blender/editors/sculpt_paint/paint_intern.hh:109-130](), [source/blender/blenkernel/intern/paint.cc:154-183]()

## Paint System Architecture

The paint system architecture handles the lifecycle of paint data and the visual feedback provided during an active stroke. Brushes and paint states are coordinated through central data structures and managed across modes like vertex painting, weight painting, and texture painting [source/blender/editors/sculpt_paint/mesh/paint_vertex.cc:162-174]().

*   **Data Structures**: The `Paint` struct and its derivatives store mode-specific settings such as cavity curves, symmetry flags, and active brushes [source/blender/blenkernel/BKE_paint.hh:70]().
*   **Brush Management**: Brushes are `ID` data-blocks managed via `BKE_paint_brush_for_read` and related helpers [source/blender/blenkernel/BKE_paint.hh:177-179]().
*   **Cursor & Overlays**: Rendering of the brush circle, smoothing lines, and stroke indicators is handled via immediate mode graphics and modal handlers [source/blender/editors/sculpt_paint/paint_stroke.cc:59-98]().

For detailed information on data structures, mode management, and texture painting, see [Paint System Architecture](#5.1).

Sources: [source/blender/blenkernel/BKE_paint.hh:70-179](), [source/blender/editors/sculpt_paint/paint_stroke.cc:59-150]()

## Stroke Processing and PBVH

The stroke processing system translates raw input (mouse or tablet events) into geometric or attribute modifications. 

*   **Stroke Modal**: The `PaintStroke` class manages the modal event loop, handling sample collection, pressure sensitivity, and spacing [source/blender/editors/sculpt_paint/paint_intern.hh:197-212]().
*   **PBVH Acceleration**: Sculpting relies on the Paint Bounding Volume Hierarchy (`bke::pbvh::Tree`) to accelerate spatial queries across meshes, BMeshes, and multiresolution grids [source/blender/editors/sculpt_paint/mesh/sculpt.cc:165-174]().
*   **Mesh Modification**: Brush actions compute deformations or attribute changes locally, updating vertex positions, colors, or weights through optimized parallel tasks [source/blender/editors/sculpt_paint/mesh/paint_vertex.cc:175-185]().

### Stroke to Code Mapping

This diagram maps the natural language "Stroke Step" to specific code entities involved in the modification of a mesh.

```mermaid
graph TD
    subgraph "Input_Phase"
        wmEvent["wmEvent"] --> PaintStrokeModal["PaintStroke::modal (paint_intern.hh)"]
        PaintStrokeModal --> PaintStrokeUpdate["PaintStroke::update (paint_stroke.cc)"]
    end

    subgraph "Processing_Phase"
        PaintStrokeUpdate --> GetLocation["PaintStroke::get_location"]
        GetLocation --> StrokeCache["StrokeCache (sculpt_intern.hh)"]
        StrokeCache --> SculptBrushAction["sculpt_brush_action (sculpt.cc)"]
    end

    subgraph "Execution_Phase"
        SculptBrushAction --> PBVHSearchNodes["bke::pbvh::search_nodes"]
        PBVHSearchNodes --> MeshModification["Mesh Modification"]
    end

    PaintStrokeModal:::code
    PaintStrokeUpdate:::code
    StrokeCache:::code
    PBVHSearchNodes:::code
    classDef code font-family:monospace
```
Sources: [source/blender/editors/sculpt_paint/paint_intern.hh:197-212](), [source/blender/editors/sculpt_paint/paint_stroke.cc:234-238](), [source/blender/editors/sculpt_paint/mesh/sculpt_intern.hh:194-225](), [source/blender/editors/sculpt_paint/mesh/sculpt.cc:162-176]()

For detailed information on stroke handling, spatial structures, and dynamic topology, see [Stroke Processing and PBVH](#5.2).

## Integration and Undo

Painting and sculpting systems integrate closely with Blender's global undo, dependency graph, and tool systems.

*   **Undo System**: Undo operations are handled per-mode. Sculpting utilizes PBVH-based undo nodes, while image and vertex painting manage state backups via dedicated undo steps [source/blender/editors/sculpt_paint/mesh/paint_image_ops_paint.cc:163-166]().
*   **Tool System**: The tool system integrates with `WM_toolsystem` to bind specific brushes to tool definitions and handle runtime activation [source/blender/blenkernel/BKE_paint.hh:190-200]().

Sources: [source/blender/editors/sculpt_paint/mesh/paint_image_ops_paint.cc:163-166](), [source/blender/blenkernel/BKE_paint.hh:190-200]()

---

# Page: Paint System Architecture

# Paint System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/blender/blenkernel/BKE_image_wrappers.hh
- source/blender/blenkernel/BKE_paint.hh
- source/blender/blenkernel/BKE_paint_bvh.hh
- source/blender/blenkernel/BKE_paint_bvh_pixels.hh
- source/blender/blenkernel/BKE_paint_types.hh
- source/blender/blenkernel/intern/paint.cc
- source/blender/blenkernel/intern/paint_canvas.cc
- source/blender/blenkernel/intern/pbvh.cc
- source/blender/blenkernel/intern/pbvh_intern.hh
- source/blender/blenkernel/intern/pbvh_pixels.cc
- source/blender/blenkernel/intern/pbvh_pixels_copy.cc
- source/blender/blenkernel/intern/pbvh_pixels_rasterize.hh
- source/blender/blenkernel/intern/pbvh_uv_islands.cc
- source/blender/blenkernel/intern/pbvh_uv_islands.hh
- source/blender/blenlib/BLI_ordered_edge.hh
- source/blender/editors/sculpt_paint/curves/sculpt_add.cc
- source/blender/editors/sculpt_paint/curves/sculpt_density.cc
- source/blender/editors/sculpt_paint/curves/sculpt_ops.cc
- source/blender/editors/sculpt_paint/grease_pencil/draw_ops.cc
- source/blender/editors/sculpt_paint/mesh/brushes/clay_strips.cc
- source/blender/editors/sculpt_paint/mesh/brushes/draw_vector_displacement.cc
- source/blender/editors/sculpt_paint/mesh/brushes/mask.cc
- source/blender/editors/sculpt_paint/mesh/brushes/plane.cc
- source/blender/editors/sculpt_paint/mesh/brushes/relax.cc
- source/blender/editors/sculpt_paint/mesh/brushes/surface_smooth.cc
- source/blender/editors/sculpt_paint/mesh/image_paint_intern.hh
- source/blender/editors/sculpt_paint/mesh/mesh_brush_common.hh
- source/blender/editors/sculpt_paint/mesh/mesh_paint.cc
- source/blender/editors/sculpt_paint/mesh/mesh_paint.hh
- source/blender/editors/sculpt_paint/mesh/paint_cursor.cc
- source/blender/editors/sculpt_paint/mesh/paint_image_3d.cc
- source/blender/editors/sculpt_paint/mesh/paint_image_ops_paint.cc
- source/blender/editors/sculpt_paint/mesh/paint_vertex.cc
- source/blender/editors/sculpt_paint/mesh/paint_weight.cc
- source/blender/editors/sculpt_paint/mesh/sculpt.cc
- source/blender/editors/sculpt_paint/mesh/sculpt_cloth.hh
- source/blender/editors/sculpt_paint/mesh/sculpt_color.hh
- source/blender/editors/sculpt_paint/mesh/sculpt_detail.cc
- source/blender/editors/sculpt_paint/mesh/sculpt_intern.hh
- source/blender/editors/sculpt_paint/mesh/sculpt_paint_color.cc
- source/blender/editors/sculpt_paint/mesh/vw_paint_intern.hh
- source/blender/editors/sculpt_paint/paint_cursor.cc
- source/blender/editors/sculpt_paint/paint_intern.hh
- source/blender/editors/sculpt_paint/paint_sample_color.cc
- source/blender/editors/sculpt_paint/paint_stroke.cc
- tests/python/sculpt_paint/texture_paint_brushes_test.py

</details>



## Purpose and Scope

This document describes the core paint system architecture in Blender, providing the foundational infrastructure for all painting and sculpting modes. This includes paint mode management, brush data structures, asset handling, runtime state tracking, stroke execution via `PaintStroke` [source/blender/editors/sculpt_paint/paint_intern.hh:111](), cursor/overlay rendering systems, and 2D/3D texture painting via PBVH pixels (`source/blender/blenkernel/intern/pbvh_pixels.cc`()).

For information about stroke processing algorithms and geometry acceleration structures, see Stroke Processing and PBVH. For tool system integration and keymap configuration, see Tool and Brush Management.

## Overview

The paint system provides a unified architecture across multiple paint modes (Sculpt, Vertex Paint, Weight Paint, Texture Paint, Grease Pencil, and Curves Sculpt). It manages:

- **Paint Mode Management**: Identification and switching via the `PaintMode` enum [source/blender/blenkernel/BKE_paint_types.hh:21-41]().
- **Data Encapsulation**: Active and eraser brush management via the asset system (`AssetWeakReference`).
- **Runtime State**: Tracking of active stroke parameters (texture coordinates, rotation, size) in `bke::PaintRuntime` [source/blender/blenkernel/BKE_paint_types.hh:44-100]() and `StrokeCache` [source/blender/editors/sculpt_paint/mesh/sculpt_intern.hh:194-245]().
- **Visual Feedback**: Cursor and texture overlay rendering with invalidation tracking using `ePaintOverlayControlFlags` [source/blender/blenkernel/BKE_paint.hh:90-98]().
- **Unified Settings**: Shared settings across modes via `UnifiedPaintSettings`.

### Architecture and Code Entity Mapping

The following diagram bridges natural language subsystem descriptions to exact code entities (`struct` definitions and source files) within the codebase.

```mermaid
graph TB
    subgraph "Scene & Tool Settings (DNA_scene_types.h)"
        ToolSettings["ToolSettings"]
        Sculpt["Sculpt struct<br/>sculpt->paint"]
        VPaint["VPaint struct<br/>vpaint->paint"]
        WPaint["WPaint struct<br/>wpaint->paint"]
    end
    
    subgraph "Core Paint Structures (BKE_paint_types.hh)"
        Paint["Paint struct<br/>BKE_paint.hh"]
        BrushPtr["Brush* brush<br/>DNA_brush_types.h"]
        PaintRuntime["bke::PaintRuntime<br/>runtime"]
    end
    
    subgraph "Stroke Operator & Cache (paint_intern.hh & sculpt_intern.hh)"
        PaintStroke["ed::sculpt_paint::PaintStroke<br/>paint_stroke.cc"]
        StrokeCache["ed::sculpt_paint::StrokeCache<br/>sculpt_intern.hh"]
    end

    ToolSettings --> Sculpt
    ToolSettings --> VPaint
    ToolSettings --> WPaint
    
    Sculpt --> Paint
    VPaint --> Paint
    WPaint --> Paint
    
    Paint --> BrushPtr
    Paint --> PaintRuntime
    
    PaintStroke --> StrokeCache
    PaintStroke --> Paint
    PaintStroke --> BrushPtr
```

Sources:
- [source/blender/blenkernel/BKE_paint.hh:90-103]()
- [source/blender/blenkernel/BKE_paint_types.hh:21-100]()
- [source/blender/editors/sculpt_paint/paint_intern.hh:111-225]()
- [source/blender/editors/sculpt_paint/mesh/sculpt_intern.hh:194-245]()

## Paint Data Structure

The `Paint` structure is the base type embedded in all paint mode settings within `ToolSettings`. It contains brush references, palette, and unified settings shared across tools.

### Paint Structure Layout

| Field | Type | Description |
|-------|------|-------------|
| `brush` | `Brush*` | Currently active brush pointer [source/blender/blenkernel/BKE_paint_types.hh:103]() |
| `brush_asset_reference` | `AssetWeakReference*` | Asset reference for active brush restoration |
| `eraser_brush` | `Brush*` | Secondary eraser brush (GPencil modes) |
| `palette` | `Palette*` | Active color palette [source/blender/blenkernel/BKE_paint.hh:135-146]() |
| `unified_paint_settings` | `UnifiedPaintSettings` | Settings shared across modes (size, strength, color) |
| `runtime` | `bke::PaintRuntime*` | Runtime state, allocated on-demand [source/blender/blenkernel/BKE_paint_types.hh:99]() |

### Runtime State (`PaintRuntime`)

The `PaintRuntime` structure maintains per-stroke state that is not serialized to files.

**Key Runtime Fields:**
- **Texture Coordinates**: `tex_mouse` and `mask_tex_mouse` track texture sampling positions in screen space [source/blender/blenkernel/BKE_paint_types.hh:71-72]().
- **Rotation**: `brush_rotation` and `brush_rotation_sec` for primary and secondary texture rotation [source/blender/blenkernel/BKE_paint_types.hh:73-74]().
- **Pressure Handling**: `size_pressure_value` and `strength_pressure_value` cache the tablet pressure effect for the current stroke segment [source/blender/blenkernel/BKE_paint_types.hh:77-78]().
- **Hit Detection**: `last_hit` (boolean) and `last_location` (float3) track the last successful ray-cast result on the geometry [source/blender/blenkernel/BKE_paint_types.hh:82-83]().

Sources:
- [source/blender/blenkernel/BKE_paint_types.hh:44-100]()
- [source/blender/blenkernel/BKE_paint.hh:135-146]()

## Paint Mode System

Blender supports multiple paint modes, each with distinct tools and behaviors. The mode system provides consistent APIs for mode detection and paint structure retrieval.

### Paint Mode Enumeration

The `PaintMode` enum defines all supported modes [source/blender/blenkernel/BKE_paint_types.hh:21-41]():
- `Sculpt`: 3D mesh sculpting.
- `Vertex`: Vertex color painting.
- `Weight`: Vertex weight painting.
- `Texture3D`: Painting directly on 3D mesh textures.
- `Texture2D`: Painting in the Image Editor.
- `GPencil`: Grease Pencil painting.
- `Curves`: Curves sculpting (Geometry Nodes based).

### Mode Detection and Retrieval

The system provides several utility functions to identify the current mode and fetch the corresponding `Paint` data:

- `BKE_paintmode_get_active_from_context(C)`: Detects the active paint mode based on object mode and editor context [source/blender/blenkernel/BKE_paint.hh:185]().
- `BKE_paint_get_active_from_paintmode(scene, mode)`: Maps a `PaintMode` to the specific `Paint` struct in `ToolSettings` [source/blender/blenkernel/BKE_paint.hh:178]().

Sources:
- [source/blender/blenkernel/BKE_paint.hh:176-190]()
- [source/blender/blenkernel/BKE_paint_types.hh:21-41]()
- [source/blender/blenkernel/intern/paint.cc:632-645]()

## Brush and Asset Management

Brushes are stored in asset libraries and referenced via `AssetWeakReference` pointers.

### Brush Data Structure

The `Brush` struct (defined in `DNA_brush_types.h`) contains settings for the brush engine:
- **Stroke Method**: Controlled by `stroke_method` (e.g., `BRUSH_STROKE_SPACE`, `BRUSH_STROKE_DRAG_DOT`) [source/blender/editors/sculpt_paint/paint_stroke.cc:193-194]().
- **Falloff Curves**: Brushes use `CurveMapping` for custom falloff shapes.
- **Sculpt Types**: Brushes specify their type (e.g., `SCULPT_BRUSH_TYPE_GRAB`, `SCULPT_BRUSH_TYPE_CLOTH`) which determines the modification logic [source/blender/editors/sculpt_paint/paint_stroke.cc:156-163]().

### Brush Activation Logic

When a brush is activated:
1. `BKE_paint_brush_set()` is called to update the `Paint.brush` pointer [source/blender/blenkernel/BKE_paint.hh:204-206]().
2. The `Paint.brush_asset_reference` is updated to ensure the brush can be restored after file reloads [source/blender/blenkernel/BKE_paint.hh:207-212]().
3. `BKE_paint_can_use_brush()` verifies compatibility between the brush and the active mode [source/blender/blenkernel/BKE_paint.hh:201]().

Sources:
- [source/blender/blenkernel/BKE_paint.hh:191-215]()
- [source/blender/editors/sculpt_paint/paint_stroke.cc:152-178]()

## Stroke Execution Architecture (`PaintStroke`)

Interactive painting and sculpting operators are driven by the `PaintStroke` class (`source/blender/editors/sculpt_paint/paint_intern.hh`) [source/blender/editors/sculpt_paint/paint_intern.hh:111](). It coordinates modal event loops, stroke input sampling, and dispatching steps to mode-specific implementations (e.g., `GreasePencilPaintStroke` [source/blender/editors/sculpt_paint/grease_pencil/draw_ops.cc:84]()).

### Modal Loop Workflow

The modal callback `PaintStroke::modal()` [source/blender/editors/sculpt_paint/paint_intern.hh:210]() performs the following sequence during an interactive stroke:
1. **Initialization**: Sets up initial mouse position, pressure, and stroke cache invariants in `StrokeCache` [source/blender/editors/sculpt_paint/mesh/sculpt_intern.hh:194]().
2. **Sampling**: Collects tablet input and mouse samples up to `PAINT_MAX_INPUT_SAMPLES` for smoothing [source/blender/editors/sculpt_paint/paint_intern.hh:151]().
3. **Location Raycasting**: Invokes virtual `get_location()` to map screen coordinates to object/world space [source/blender/editors/sculpt_paint/paint_intern.hh:202]().
4. **Step Updates**: Calls `update_step()` to execute brush modifications on geometry or image buffers [source/blender/editors/sculpt_paint/paint_intern.hh:204]().
5. **Finalization**: Triggers `done()` upon release or cancellation to commit undo steps and clean up temporary allocations [source/blender/editors/sculpt_paint/paint_intern.hh:208]().

Sources:
- [source/blender/editors/sculpt_paint/paint_intern.hh:111-225]()
- [source/blender/editors/sculpt_paint/paint_stroke.cc:234-245]()

## Texture Painting and PBVH Pixels Architecture

Texture painting (both 2D Image Editor painting and 3D viewport texture painting) utilizes PBVH pixel extraction (`source/blender/blenkernel/intern/pbvh_pixels.cc` and `source/blender/blenkernel/intern/pbvh_uv_islands.cc`) to rasterize brush strokes directly onto image buffers without relying on BMesh overhead.

### UV Islands and Mesh Data Layout

The `uv_islands::MeshData` struct converts mesh topology into efficient spans for UV-space operations [source/blender/blenkernel/intern/pbvh_uv_islands.hh:47-83]():
- **Topology Mapping**: Groups primitives into `UVIsland` structures connected through shared UV edges [source/blender/blenkernel/intern/pbvh_uv_islands.cc:154-162]().
- **Rasterization**: `extract_barycentric_pixels()` iterates over triangle bounding boxes in UV space, computing mask coverage and row spans (`BuildPixelRow`) [source/blender/blenkernel/intern/pbvh_pixels.cc:94-146]().
- **Affine Mapping**: `calc_pixel_to_position_map()` constructs a `float3x3` matrix transforming image pixel coordinates directly to object space positions [source/blender/blenkernel/intern/pbvh_pixels.cc:46-78]().

### PBVH Pixel Architecture Diagram

```mermaid
graph TB
    subgraph "UV Islands & Topology (pbvh_uv_islands.cc)"
        MeshData["uv_islands::MeshData"]
        UVIsland["UVIsland struct"]
        UVPrimitive["UVPrimitive struct"]
    end

    subgraph "Pixel Extraction & Rasterization (pbvh_pixels.cc)"
        Rasterizer["TriRasterizer"]
        ExtractPixels["extract_barycentric_pixels"]
        PixelRow["BuildPixelRow struct"]
        AffineMap["calc_pixel_to_position_map"]
    end

    subgraph "Image Buffer & Canvas (paint_canvas.cc)"
        ImBuf["ImBuf image buffer"]
        PartialUpdate["IMB_partial_update"]
    end

    MeshData --> UVIsland
    UVIsland --> UVPrimitive
    UVPrimitive --> Rasterizer
    Rasterizer --> ExtractPixels
    ExtractPixels --> PixelRow
    ExtractPixels --> AffineMap
    PixelRow --> ImBuf
    ImBuf --> PartialUpdate
```

Sources:
- [source/blender/blenkernel/intern/pbvh_uv_islands.hh:47-83]()
- [source/blender/blenkernel/intern/pbvh_uv_islands.cc:154-192]()
- [source/blender/blenkernel/intern/pbvh_pixels.cc:46-146]()

## Overlay and Cursor System

The paint system renders cursor overlays showing brush size, texture influence, and falloff curves. This system uses cached GPU textures with invalidation flags.

### Overlay Invalidation Architecture

The system tracks invalidation via `ePaintOverlayControlFlags` [source/blender/blenkernel/BKE_paint.hh:90-97]().

| Flag | Purpose |
|------|---------|
| `PAINT_OVERLAY_INVALID_TEXTURE_PRIMARY` | Primary brush texture needs reload. |
| `PAINT_OVERLAY_INVALID_TEXTURE_SECONDARY` | Mask texture needs reload. |
| `PAINT_OVERLAY_INVALID_CURVE` | Falloff curve needs regeneration. |

**Invalidation API:**
- `BKE_paint_invalidate_overlay_tex()`: Marks specific textures as invalid [source/blender/blenkernel/BKE_paint.hh:120-123]().
- `BKE_paint_invalidate_cursor_overlay()`: Marks falloff curves as invalid [source/blender/blenkernel/BKE_paint.hh:124-127]().

### Cursor Drawing

Cursor rendering logic is implemented in `source/blender/editors/sculpt_paint/paint_cursor.cc` and `paint_stroke.cc`.
- **Smooth Cursor**: `paint_draw_smooth_cursor()` draws connecting lines for stabilized strokes using `GPU_SHADER_3D_UNIFORM_COLOR` [source/blender/editors/sculpt_paint/paint_stroke.cc:59-98]().
- **Line Cursor**: `paint_draw_line_cursor()` draws dashed lines for constrained strokes using `GPU_SHADER_3D_LINE_DASHED_UNIFORM_COLOR` [source/blender/editors/sculpt_paint/paint_stroke.cc:100-150]().

Sources:
- [source/blender/blenkernel/BKE_paint.hh:90-132]()
- [source/blender/editors/sculpt_paint/paint_stroke.cc:59-150]()

## Data Persistence and ID Types

The paint system integrates with Blender's ID system for data-blocks like Palettes and Paint Curves.

### Palette Management
`Palette` (defined by `IDType_ID_PAL`) stores `PaletteColor` items [source/blender/blenkernel/intern/paint.cc:159-189]().
- `BKE_palette_add()`: Creates a new palette in the main database [source/blender/blenkernel/BKE_paint.hh:124]().
- `palette_blend_write()`: Serializes the palette and its colors to `.blend` files [source/blender/blenkernel/intern/paint.cc:132-140]().

### Paint Curves
`PaintCurve` allows users to define custom stroke response curves [source/blender/blenkernel/intern/paint.cc:191-228]().
- `paint_curve_free_data()`: Handles memory cleanup for curve points [source/blender/blenkernel/intern/paint.cc:206-212]().

Sources:
- [source/blender/blenkernel/intern/paint.cc:92-228]()
- [source/blender/blenkernel/BKE_paint.hh:124-146]()

---

# Page: Stroke Processing and PBVH

# Stroke Processing and PBVH

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/blender/blenkernel/BKE_image_wrappers.hh
- source/blender/blenkernel/BKE_paint.hh
- source/blender/blenkernel/BKE_paint_bvh.hh
- source/blender/blenkernel/BKE_paint_bvh_pixels.hh
- source/blender/blenkernel/BKE_paint_types.hh
- source/blender/blenkernel/intern/paint.cc
- source/blender/blenkernel/intern/paint_canvas.cc
- source/blender/blenkernel/intern/pbvh.cc
- source/blender/blenkernel/intern/pbvh_intern.hh
- source/blender/blenkernel/intern/pbvh_pixels.cc
- source/blender/blenkernel/intern/pbvh_pixels_copy.cc
- source/blender/blenkernel/intern/pbvh_pixels_rasterize.hh
- source/blender/blenkernel/intern/pbvh_uv_islands.cc
- source/blender/blenkernel/intern/pbvh_uv_islands.hh
- source/blender/blenlib/BLI_ordered_edge.hh
- source/blender/editors/sculpt_paint/curves/sculpt_add.cc
- source/blender/editors/sculpt_paint/curves/sculpt_density.cc
- source/blender/editors/sculpt_paint/curves/sculpt_ops.cc
- source/blender/editors/sculpt_paint/grease_pencil/draw_ops.cc
- source/blender/editors/sculpt_paint/mesh/brushes/clay_strips.cc
- source/blender/editors/sculpt_paint/mesh/brushes/draw_vector_displacement.cc
- source/blender/editors/sculpt_paint/mesh/brushes/mask.cc
- source/blender/editors/sculpt_paint/mesh/brushes/plane.cc
- source/blender/editors/sculpt_paint/mesh/brushes/relax.cc
- source/blender/editors/sculpt_paint/mesh/brushes/surface_smooth.cc
- source/blender/editors/sculpt_paint/mesh/image_paint_intern.hh
- source/blender/editors/sculpt_paint/mesh/mesh_brush_common.hh
- source/blender/editors/sculpt_paint/mesh/mesh_paint.cc
- source/blender/editors/sculpt_paint/mesh/mesh_paint.hh
- source/blender/editors/sculpt_paint/mesh/paint_cursor.cc
- source/blender/editors/sculpt_paint/mesh/paint_image_3d.cc
- source/blender/editors/sculpt_paint/mesh/paint_image_ops_paint.cc
- source/blender/editors/sculpt_paint/mesh/paint_vertex.cc
- source/blender/editors/sculpt_paint/mesh/paint_weight.cc
- source/blender/editors/sculpt_paint/mesh/sculpt.cc
- source/blender/editors/sculpt_paint/mesh/sculpt_cloth.hh
- source/blender/editors/sculpt_paint/mesh/sculpt_color.hh
- source/blender/editors/sculpt_paint/mesh/sculpt_detail.cc
- source/blender/editors/sculpt_paint/mesh/sculpt_intern.hh
- source/blender/editors/sculpt_paint/mesh/sculpt_paint_color.cc
- source/blender/editors/sculpt_paint/mesh/vw_paint_intern.hh
- source/blender/editors/sculpt_paint/paint_cursor.cc
- source/blender/editors/sculpt_paint/paint_intern.hh
- source/blender/editors/sculpt_paint/paint_sample_color.cc
- source/blender/editors/sculpt_paint/paint_stroke.cc
- tests/python/sculpt_paint/texture_paint_brushes_test.py

</details>



This page documents the stroke processing system and PBVH (Partitioning Bounding Volume Hierarchy) integration in Blender's painting and sculpting modes. It covers how user input events are converted into paint strokes, how strokes are sampled and processed, and how the PBVH spatial acceleration structure enables efficient mesh queries and modifications.

**Scope**: This page focuses on the stroke handling pipeline and PBVH spatial queries. For information about specific brush algorithms and mesh modification, see [Paint System Architecture](#5.1). For cursor rendering and overlays, those are covered here as part of the stroke system. For tool system integration that activates these strokes, see [Input and Tool System](#4).

## Overview

The stroke processing system translates continuous user input (mouse/tablet movement and pressure) into discrete brush applications on 3D geometry. The PBVH tree provides spatial acceleration for two critical operations:
1. **Ray casting** - Finding where the cursor intersects the mesh surface.
2. **Spatial queries** - Efficiently finding which mesh vertices/faces are affected by the brush.

The system supports multiple stroke methods (dots, spacing, airbrush, line, curve, anchored) and handles tablet pressure, stroke smoothing, spacing calculations, and jitter.

Sources: [source/blender/editors/sculpt_paint/paint_stroke.cc:1-40](), [source/blender/editors/sculpt_paint/mesh/sculpt.cc:1-40]()

## Stroke Processing Architecture

The stroke processing flow begins when window manager events trigger the paint operator's modal handler. Each input event is processed to determine the surface location, calculate spacing and jitter, and trigger brush application when appropriate.

### Stroke Data Flow and Code Entities

The following diagram bridges natural language concepts to specific code entities in the stroke and PBVH systems.

Title: "Stroke and PBVH Entity Mapping"
```mermaid
graph TD
    Input["User Input wmEvent"]
    PaintOp["Paint Operator Modal PaintStroke::modal"]
    PaintStroke["PaintStroke Struct paint_intern.hh"]
    
    subgraph "Stroke Logic"
        Modal["PaintStroke::modal() paint_stroke.cc"]
        Update["PaintStroke::update() paint_stroke.cc"]
        Method["Stroke Method BRUSH_STROKE_DOTS"]
        GetLoc["PaintStroke::get_location() paint_stroke.cc"]
    end
    
    subgraph "Spatial Acceleration"
        PBVHTree["bke::pbvh::Tree BKE_paint_bvh.hh"]
        PBVHType["pbvh::Type Mesh, BMesh, Grids"]
        Search["bke::pbvh::search_nodes BKE_paint_bvh.hh"]
    end
    
    Input --> PaintOp
    PaintOp --> PaintStroke
    PaintStroke --> Modal
    Modal --> Update
    Update --> Method
    Update --> GetLoc
    GetLoc --> Search
    Search --> PBVHTree
    PBVHTree --> PBVHType
```

Sources: [source/blender/editors/sculpt_paint/paint_stroke.cc:198-250](), [source/blender/editors/sculpt_paint/paint_intern.hh:109-212](), [source/blender/editors/sculpt_paint/mesh/sculpt.cc:163-174]()

## PBVH Integration

The PBVH (Partitioning Bounding Volume Hierarchy) is the primary spatial acceleration structure for sculpting and painting. It is integrated into the `SculptSession` and managed through the `bke::pbvh` namespace.

### PBVH Structure and Data Access

The PBVH tree supports different underlying geometry types through the `bke::pbvh::Type` enum. It handles standard meshes, BMesh (for Dyntopo), and Multires grids.

| PBVH Type | Underlying Data | Usage |
|-----------|-----------------|-------|
| `bke::pbvh::Type::Mesh` | `Mesh` (DNA) | Standard sculpting and vertex painting [source/blender/editors/sculpt_paint/mesh/sculpt.cc:166-169]() |
| `bke::pbvh::Type::BMesh` | `BMesh` | Dynamic Topology (Dyntopo) [source/blender/editors/sculpt_paint/mesh/sculpt.cc:170-171]() |
| `bke::pbvh::Type::Grids` | `SubdivCCG` | Multiresolution sculpting [source/blender/editors/sculpt_paint/mesh/sculpt.cc:172-173]() |

Sources: [source/blender/editors/sculpt_paint/mesh/sculpt.cc:163-174]()

### PBVH Pixel Mapping (Texture Paint)

For texture painting, the PBVH nodes store pixel information mapped to UV islands. This allows the stroke system to find which image pixels correspond to the 3D surface under the brush.

- **`PixelNode`**: Stores pixel data for a PBVH node, including UDIM tiles and affine maps from pixel coordinates to object space [source/blender/blenkernel/BKE_paint_bvh_pixels.hh:86-107]().
- **`calc_pixel_to_position_map`**: Computes the affine map for a triangle to translate image space pixels to 3D positions [source/blender/blenkernel/intern/pbvh_pixels.cc:46-79]().
- **`extract_barycentric_pixels`**: Extracts pixel rows covered by triangles using a `TriRasterizer` [source/blender/blenkernel/intern/pbvh_pixels.cc:94-146]().

Sources: [source/blender/blenkernel/BKE_paint_bvh_pixels.hh:34-154](), [source/blender/blenkernel/intern/pbvh_pixels.cc:46-146]()

## UV Island and Seam Handling

To ensure smooth painting across UV seams, the system identifies UV islands and generates border extension triangles.

- **`MeshData`**: A specialized structure containing topology and UV mapping optimized for PBVH pixel extraction [source/blender/blenkernel/intern/pbvh_uv_islands.hh:47-83]().
- **`mesh_data_init_primitive_uv_island_ids`**: Uses an `AtomicDisjointSet` to group primitives into UV islands based on shared UV edges [source/blender/blenkernel/intern/pbvh_uv_islands.cc:154-192]().
- **`build_border_triangles`**: Builds a map from original triangles to border extension triangles that duplicate them on the border of another island [source/blender/blenkernel/intern/pbvh_pixels.cc:158-191]().

Sources: [source/blender/blenkernel/intern/pbvh_uv_islands.hh:47-83](), [source/blender/blenkernel/intern/pbvh_uv_islands.cc:154-192](), [source/blender/blenkernel/intern/pbvh_pixels.cc:158-191]()

## Brush and Stroke Settings

Brushes contain the parameters that drive the stroke processing. The `PaintStroke` structure caches critical runtime data to avoid recomputing values during the modal loop.

### Stroke Methods and Cursors
Blender supports several stroke application methods. Cursor drawing is handled in `paint_stroke.cc`.
- `BRUSH_STROKE_ANCHORED`: The brush is anchored to the initial location [source/blender/editors/sculpt_paint/paint_stroke.cc:200-201]().
- `BRUSH_STROKE_DRAG_DOT`: Allows a single dot to be positioned [source/blender/editors/sculpt_paint/paint_stroke.cc:200-201]().
- `paint_draw_smooth_cursor`: Draws the line connecting the mouse to the smoothed stroke position [source/blender/editors/sculpt_paint/paint_stroke.cc:59-98]().
- `paint_draw_line_cursor`: Draws a dashed line for line-based strokes [source/blender/editors/sculpt_paint/paint_stroke.cc:100-150]().

Sources: [source/blender/editors/sculpt_paint/paint_stroke.cc:59-201]()

## Sculpt-Specific Systems

### Automasking

Automasking restricts brush influence based on mesh properties like topology connectivity or surface curvature.

Title: "Automasking Logic Flow"
```mermaid
graph LR
    Check["is_enabled sculpt_automasking.cc"]
    Bits["calc_effective_bits sculpt_automasking.cc"]
    Factors["needs_factors_cache sculpt_automasking.cc"]
    
    Check --> Bits
    Bits --> Factors
    
    subgraph "Masking Types"
        Topo["BRUSH_AUTOMASKING_TOPOLOGY"]
        FaceSet["BRUSH_AUTOMASKING_FACE_SETS"]
        Norm["BRUSH_AUTOMASKING_BRUSH_NORMAL"]
    end
    
    Factors -.-> Topo
    Factors -.-> FaceSet
    Factors -.-> Norm
```

Sources: [source/blender/editors/sculpt_paint/mesh/sculpt.cc:88-100]()

### Dynamic Topology (Dyntopo)

Dyntopo allows the mesh to be tessellated on the fly. This is handled by checking if the stroke uses dynamic topology, bypassing standard PBVH logic in favor of a BMesh-based approach.

- `bke::object::pbvh_get(object)->type()`: Returns `bke::pbvh::Type::BMesh` when Dyntopo is active [source/blender/editors/sculpt_paint/mesh/sculpt.cc:157-160]().

Sources: [source/blender/editors/sculpt_paint/mesh/sculpt.cc:154-161]()

## Mesh Modification and Face Sets

Face Sets provide a way to group geometry spatially for visibility and masking.

- `active_face_set_get`: Retrieves the face set ID under the cursor based on the PBVH node hit [source/blender/editors/sculpt_paint/mesh/sculpt.cc:202-214]().

Sources: [source/blender/editors/sculpt_paint/mesh/sculpt.cc:202-225]()

## Stroke Smoothing and Interpolation

For high-quality strokes, Blender applies smoothing to the input samples.

- `PaintSample`: Stores mouse position and pressure for a single input event [source/blender/editors/sculpt_paint/paint_intern.hh:98-101]().
- `PAINT_MAX_INPUT_SAMPLES`: The maximum number of samples used for smoothing.

Sources: [source/blender/editors/sculpt_paint/paint_intern.hh:98-155]()

---

# Page: GPU Rendering Pipeline

# GPU Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/addons_core/viewport_vr_preview/configs/default.py
- source/blender/blenlib/CMakeLists.txt
- source/blender/editors/sculpt_paint/CMakeLists.txt
- source/blender/gpu/CMakeLists.txt
- source/blender/gpu/GPU_capabilities.hh
- source/blender/gpu/GPU_shader_builtin.hh
- source/blender/gpu/dummy/dummy_backend.hh
- source/blender/gpu/intern/gpu_backend.hh
- source/blender/gpu/intern/gpu_capabilities.cc
- source/blender/gpu/intern/gpu_capabilities_private.hh
- source/blender/gpu/intern/gpu_shader_builtin.cc
- source/blender/gpu/intern/gpu_texture_mipmap.cc
- source/blender/gpu/metal/mtl_backend.hh
- source/blender/gpu/metal/mtl_backend.mm
- source/blender/gpu/opengl/gl_backend.cc
- source/blender/gpu/opengl/gl_backend.hh
- source/blender/gpu/shader_tool/CMakeLists.txt
- source/blender/gpu/shaders/CMakeLists.txt
- source/blender/gpu/shaders/bsl_shader_linting.cc
- source/blender/gpu/shaders/common/gpu_shader_fullscreen_vert.glsl
- source/blender/gpu/shaders/gpu_shader_sequencer_scope.bsl.hh
- source/blender/gpu/vulkan/vk_backend.hh
- source/blender/io/usd/CMakeLists.txt
- source/blender/render/hydra/CMakeLists.txt

</details>



## Purpose and Scope

This document describes Blender's GPU rendering pipeline, which provides an abstract interface for GPU operations and implements backend-specific rendering paths. The pipeline encompasses:

- **GPU Module Abstraction**: Backend-agnostic interfaces for textures, buffers, shaders, and framebuffers.
- **Backend Implementations**: Primary GPU backends for Vulkan, OpenGL, and Metal.
- **Shader Preprocessing System**: BSL (Blender Shading Language) to GLSL/MSL conversion via the `shader_tool`.
- **Resource Management**: Buffer, texture, and descriptor set lifecycle management.
- **Render Graph**: Command recording and submission infrastructure (primarily in Vulkan).
- **Platform Integration**: GHOST layer for windowing and context creation.

For details on the Vulkan implementation, see [Vulkan Backend](#6.1). For shader processing, see [Shader Preprocessing System](#6.2). For high-level viewport orchestration, see [Draw Engines and Overlays](#6.3).

---

## Architecture Overview

The GPU rendering pipeline is organized into layers that separate high-level drawing logic from platform-specific hardware commands.

### Code-to-System Mapping
The following diagram maps high-level rendering concepts to the specific C++ classes and files that implement them.

```mermaid
graph TB
    subgraph "Application & Draw Management"
        DRW["DRWContext<br/>draw_context.cc"]
        Engines["EEVEE / Workbench<br/>eevee_engine.cc"]
    end
    
    subgraph "GPU Abstraction (source/blender/gpu)"
        GPU_Shader["blender::gpu::Shader Class<br/>gpu_shader.cc"]
        GPU_Context["blender::gpu::Context Singleton<br/>gpu_context.cc"]
        GPU_Backend["blender::gpu::GPUBackend Base<br/>gpu_backend.hh"]
    end
    
    subgraph "Backend Implementation (Vulkan Example)"
        VK_Backend["blender::gpu::VKBackend<br/>vk_backend.cc"]
        VK_Device["blender::gpu::VKDevice<br/>vk_device.cc"]
        VK_Context["blender::gpu::VKContext<br/>vk_context.cc"]
        VK_Graph["blender::gpu::render_graph::VKRenderGraph<br/>vk_render_graph.hh"]
    end
    
    subgraph "Platform Abstraction (GHOST)"
        GHOST_VK["GHOST_ContextVK<br/>GHOST_ContextVK.cc"]
        GHOST_Dev["GHOST_DeviceVK<br/>GHOST_ContextVK.cc"]
    end
    
    Engines --> DRW
    DRW --> GPU_Shader
    DRW --> GPU_Context
    
    GPU_Backend <|-- VK_Backend
    GPU_Context <|-- VK_Context
    
    VK_Backend --> VK_Device
    VK_Context --> VK_Graph
    VK_Device --> GHOST_Dev
    GHOST_Dev --> GHOST_VK
```

Sources:
- [source/blender/gpu/intern/gpu_shader.cc:112-125]()
- [source/blender/gpu/vulkan/vk_backend.cc:39-45]()
- [source/blender/gpu/vulkan/vk_context.cc:28-48]()
- [source/blender/gpu/vulkan/vk_device.cc:138-174]()
- [intern/ghost/intern/GHOST_ContextVK.cc:198-225]()

---

## GPU Module Abstraction

The GPU module provides backend-agnostic interfaces defined in `source/blender/gpu/`. Concrete backends implement these interfaces to allow the rest of Blender to remain agnostic of the underlying graphics API.

### Core Interfaces

| Interface | Purpose | Vulkan Implementation | OpenGL Implementation |
|-----------|---------|----------------------|-----------------------|
| `GPUContext` | Per-thread GPU state | `VKContext` | `GLContext` |
| `GPUBackend` | Backend factory/lifecycle | `VKBackend` | `GLBackend` |
| `GPUShader` | Shader program management | `VKShader` | `GLShader` |
| `GPUTexture` | Image resources | `VKTexture` | `GLTexture` |
| `GPUFrameBuffer` | Render targets | `VKFrameBuffer` | `GLFrameBuffer` |

### Backend Selection and Capability Detection
Blender selects the backend at startup based on user preferences and driver compatibility. For Vulkan, `GPU_vulkan_is_supported_driver` [source/blender/gpu/vulkan/vk_backend.cc:53-140]() performs rigorous checks for known faulty drivers, such as Intel Iris on 10th gen CPUs [source/blender/gpu/vulkan/vk_backend.cc:63-87]() or older NVIDIA drivers on Linux [source/blender/gpu/vulkan/vk_backend.cc:89-118](). 

`GPU_capabilities.hh` defines the `GCaps` structure which tracks hardware features like `hdr_viewport_support` [source/blender/gpu/vulkan/vk_context.cc:107-111]() and various extensions via `VKExtensions` [source/blender/gpu/vulkan/vk_device.hh:34-111]().

Sources:
- [source/blender/gpu/vulkan/vk_backend.cc:53-140]()
- [source/blender/gpu/vulkan/vk_context.cc:67-113]()
- [source/blender/gpu/vulkan/vk_device.cc:34-111]()
- [source/blender/gpu/vulkan/vk_device.hh:34-111]()

---

## Vulkan Backend <a name="6.1"></a>

The Vulkan backend is Blender's modern high-performance path. It uses a **Render Graph** [source/blender/gpu/vulkan/vk_context.cc:126-137]() to defer command recording, allowing for automatic synchronization and optimization of pipeline barriers.

`VKDevice` [source/blender/gpu/vulkan/vk_device.cc:140-177]() manages the logical device (`vk_device_`), queues, and global resource pools. It initializes support for features like `dynamic_rendering_local_read` [source/blender/gpu/vulkan/vk_device.hh:52-54]() to support modern Vulkan rendering paths.

Resource lifecycle is managed via a timeline-based submission system. `VKContext::flush_render_graph` [source/blender/gpu/vulkan/vk_context.cc:169-201]() submits work to the device, ensuring resources are only destroyed after the GPU has finished processing them. Pipelines are managed via `VKPipelinePool` [source/blender/gpu/vulkan/vk_pipeline_pool.cc:1-20]().

For details, see [Vulkan Backend](#6.1).

Sources:
- [source/blender/gpu/vulkan/vk_device.cc:140-177]()
- [source/blender/gpu/vulkan/vk_context.cc:169-201]()
- [source/blender/gpu/vulkan/vk_device.hh:149-223]()
- [source/blender/gpu/vulkan/vk_device.hh:52-54]()

---

## Shader Preprocessing System <a name="6.2"></a>

Blender uses a unified shading approach where source code is defined via `ShaderCreateInfo` [source/blender/gpu/intern/gpu_shader_create_info.hh:99-103]() and then processed for specific backends.

### Shader Compilation Flow
The shader compilation pipeline transitions from high-level metadata to backend-specific code.

```mermaid
graph LR
    subgraph "Input Definitions"
        SCI["blender::gpu::shader::ShaderCreateInfo<br/>gpu_shader_create_info.hh"]
        BSL_Src["BSL Source<br/>eevee_bxdf.bsl.hh"]
    end
    
    subgraph "Preprocessing"
        ST["shader_tool<br/>intern/gpu/shader_tool"]
        Pre["GPU_shader_preprocess_source()<br/>gpu_shader.cc"]
    end
    
    subgraph "Backend Implementation"
        VKC["VKShader<br/>vk_shader.cc"]
        GLC["GLShader<br/>gl_shader.cc"]
        MTLC["MTLShader<br/>mtl_shader.mm"]
    end
    
    SCI --> Pre
    BSL_Src --> Pre
    Pre --> VKC
    Pre --> GLC
    Pre --> MTLC
```

Sources:
- [source/blender/gpu/intern/gpu_shader_create_info.hh:99-103]()
- [source/blender/gpu/intern/gpu_shader.cc:233-236]()
- [source/blender/gpu/vulkan/vk_shader.cc:35-36]()
- [source/blender/gpu/opengl/gl_shader.cc:35-36]()
- [source/blender/gpu/metal/mtl_shader.mm:35-36]()

### Shader Preprocessing Details
The `shader_tool` is a build-time executable [source/blender/gpu/shader_tool/CMakeLists.txt:1-10]() that processes Blender Shading Language (BSL) files. The `SourceProcessor` class [source/blender/gpu/shader_tool/processor.hh:30-32]() handles the conversion of BSL to target languages like GLSL or MSL. For example, `convert_glsl()` [source/blender/gpu/shader_tool/processor.cc:28-51]() and `convert_msl()` [source/blender/gpu/shader_tool/processor.cc:53-83]() perform transformations such as removing comments, handling threadgroup variables, and injecting argument decorators.

Key features:
- **Standard Defines**: `standard_defines` [source/blender/gpu/intern/gpu_shader.cc:134-183]() injects API-specific macros like `GPU_VULKAN`, `GPU_METAL`, or `GPU_OPENGL`.
- **BSL Integration**: Modern EEVEE shaders use `.bsl` headers which are linted as C++ for IDE integration [source/blender/draw/engines/eevee/shaders/bsl_shader_linting.cc:1-101]().
- **Named Interfaces**: The system uses macros like `GPU_SHADER_INTERFACE_INFO` to define block structures shared between stages [source/blender/gpu/intern/gpu_shader_create_info.hh:94-98]().

For details, see [Shader Preprocessing System](#6.2).

Sources:
- [source/blender/gpu/intern/gpu_shader.cc:134-183]()
- [source/blender/gpu/intern/gpu_shader_create_info.hh:88-114]()
- [source/blender/draw/engines/eevee/shaders/bsl_shader_linting.cc:9-101]()
- [source/blender/gpu/shader_tool/CMakeLists.txt:1-10]()
- [source/blender/gpu/shader_tool/processor.hh:30-32]()
- [source/blender/gpu/shader_tool/processor.cc:28-51]()
- [source/blender/gpu/shader_tool/processor.cc:53-83]()

---

## Draw Engines and Overlays <a name="6.3"></a>

The **Draw Manager (DRW)** orchestrates high-level rendering by grouping geometry into passes. The `DRWContext` tracks the state required for rendering a specific region or viewport.

Engines like **EEVEE** manage their own shader modules [source/blender/draw/engines/eevee/eevee_shader.cc:36-61](). EEVEE performs asynchronous specialization and compilation to prevent UI stalls [source/blender/draw/engines/eevee/eevee_shader.cc:85-110](). Shaders are often created from named `ShaderCreateInfo` blocks using `GPU_shader_create_from_info_name` [source/blender/gpu/intern/gpu_shader.cc:214-224]().

For details, see [Draw Engines and Overlays](#6.3).

Sources:
- [source/blender/draw/engines/eevee/eevee_shader.cc:36-110]()
- [source/blender/gpu/intern/gpu_shader.cc:214-224]()
- [source/blender/draw/CMakeLists.txt:25-152]()

---

## Platform and Context Management

The `GHOST` layer provides the bridge between the OS and the GPU backends. 

### Vulkan Context Lifecycle
For Vulkan, `GHOST_ContextVK` [intern/ghost/intern/GHOST_ContextVK.cc:198-231]() manages the `VkInstance` and `VkPhysicalDevice`.
- **Swapchain**: `GHOST_SwapchainImage` [intern/ghost/intern/GHOST_ContextVK.cc:78-83]() and `GHOST_Frame` [intern/ghost/intern/GHOST_ContextVK.cc:99-106]() manage the synchronization primitives (semaphores/fences) required for presenting images.
- **Syncing**: `VKContext::sync_backbuffer` [source/blender/gpu/vulkan/vk_context.cc:67-113]() detects window resize events from GHOST and recreates the `surface_texture_` and internal framebuffers to match the new window extent.

Sources:
- [intern/ghost/intern/GHOST_ContextVK.cc:78-106]()
- [intern/ghost/intern/GHOST_ContextVK.cc:198-231]()
- [source/blender/gpu/vulkan/vk_context.cc:67-113]()

---

# Page: Vulkan Backend

# Vulkan Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- intern/ghost/intern/GHOST_ContextVK.cc
- intern/ghost/intern/GHOST_ContextVK.hh
- source/blender/gpu/GPU_framebuffer.hh
- source/blender/gpu/GPU_texture.hh
- source/blender/gpu/intern/gpu_framebuffer.cc
- source/blender/gpu/intern/gpu_framebuffer_private.hh
- source/blender/gpu/intern/gpu_texture.cc
- source/blender/gpu/intern/gpu_texture_private.hh
- source/blender/gpu/metal/mtl_texture.hh
- source/blender/gpu/metal/mtl_texture.mm
- source/blender/gpu/opengl/gl_texture.cc
- source/blender/gpu/opengl/gl_texture.hh
- source/blender/gpu/tests/framebuffer_test.cc
- source/blender/gpu/tests/shader_create_info_test.cc
- source/blender/gpu/tests/texture_view_test.cc
- source/blender/gpu/vulkan/render_graph/nodes/vk_pipeline_data.cc
- source/blender/gpu/vulkan/render_graph/nodes/vk_pipeline_data.hh
- source/blender/gpu/vulkan/render_graph/tests/vk_render_graph_test_types.hh
- source/blender/gpu/vulkan/render_graph/vk_command_buffer_wrapper.cc
- source/blender/gpu/vulkan/render_graph/vk_command_buffer_wrapper.hh
- source/blender/gpu/vulkan/vk_backend.cc
- source/blender/gpu/vulkan/vk_common.cc
- source/blender/gpu/vulkan/vk_common.hh
- source/blender/gpu/vulkan/vk_context.cc
- source/blender/gpu/vulkan/vk_context.hh
- source/blender/gpu/vulkan/vk_descriptor_set.cc
- source/blender/gpu/vulkan/vk_descriptor_set.hh
- source/blender/gpu/vulkan/vk_device.cc
- source/blender/gpu/vulkan/vk_device.hh
- source/blender/gpu/vulkan/vk_device_submission.cc
- source/blender/gpu/vulkan/vk_framebuffer.cc
- source/blender/gpu/vulkan/vk_framebuffer.hh
- source/blender/gpu/vulkan/vk_graphics_pipeline.hh
- source/blender/gpu/vulkan/vk_image_view.cc
- source/blender/gpu/vulkan/vk_image_view.hh
- source/blender/gpu/vulkan/vk_pipeline_pool.cc
- source/blender/gpu/vulkan/vk_pipeline_pool.hh
- source/blender/gpu/vulkan/vk_resource_pool.cc
- source/blender/gpu/vulkan/vk_resource_pool.hh
- source/blender/gpu/vulkan/vk_shader.cc
- source/blender/gpu/vulkan/vk_shader.hh
- source/blender/gpu/vulkan/vk_state_manager.cc
- source/blender/gpu/vulkan/vk_state_manager.hh
- source/blender/gpu/vulkan/vk_texture.cc
- source/blender/gpu/vulkan/vk_texture.hh

</details>



The Vulkan backend provides Blender's GPU abstraction layer implementation using the Vulkan API. This system handles device initialization, resource management, command buffer building, and rendering operations through a modern graphics API designed for explicit control and multi-threading.

For information about the overall rendering pipeline architecture, see Rendering Pipeline. For draw manager and overlay systems that use this backend, see Draw Manager and Overlay Engine.

## Architecture Overview

The Vulkan backend follows a layered architecture with clear separation between device management, per-context operations, and resource lifecycle tracking. The `VKDevice` is a singleton managing the logical device and global resources, while `VKContext` instances handle per-window rendering state and command submission.

### Device and Context Relationship

```mermaid
graph TB
    subgraph "Global Device Singleton [VKDevice]"
    VKDevice["VKDevice"]
    vk_device["vk_device_: VkDevice"]
    vk_queue["vk_queue_: VkQueue"]
    queue_mutex["queue_mutex_: std::mutex*"]
    mem_allocator["mem_allocator_: VmaAllocator"]
    submission_thread["submission_thread_: std::thread"]
    vk_timeline_semaphore["vk_timeline_semaphore_: VkSemaphore"]
    timeline_value["timeline_value_: TimelineValue"]
    end

    subgraph "Per-Context Resources [VKContext]"
    VKContext1["VKContext (Window 1)"]
    VKContext2["VKContext (Window 2)"]
    render_graph1["render_graph_: VKRenderGraph"]
    render_graph2["render_graph_: VKRenderGraph"]
    discard_pool1["discard_pool: VKDiscardPool"]
    discard_pool2["discard_pool: VKDiscardPool"]
    end

    subgraph "Per-Thread Resources [VKThreadData]"
    VKThreadData["VKThreadData"]
    descriptor_pools["descriptor_pools: VKDescriptorPools"]
    descriptor_set["descriptor_set: VKDescriptorSetTracker"]
    end

    subgraph "Global Resource Tracking"
    orphaned_data["orphaned_data: VKDiscardPool"]
    orphaned_data_render["orphaned_data_render: VKDiscardPool"]
    resources["resources: VKResourceStateTracker"]
    end

    VKDevice --> vk_device
    VKDevice --> vk_queue
    VKDevice --> queue_mutex
    VKDevice --> mem_allocator
    VKDevice --> submission_thread
    VKDevice --> vk_timeline_semaphore
    VKDevice --> timeline_value
    VKDevice --> orphaned_data
    VKDevice --> orphaned_data_render
    VKDevice --> resources

    VKContext1 --> render_graph1
    VKContext1 --> discard_pool1
    VKContext1 --> VKThreadData
    VKContext2 --> render_graph2
    VKContext2 --> discard_pool2
    VKContext2 --> VKThreadData

    VKThreadData --> descriptor_pools
    VKThreadData --> descriptor_set

    VKContext1 -.registers with.-> VKDevice
    VKContext2 -.registers with.-> VKDevice
```

**Key ownership patterns:**
- `VKDevice` is created once per application and manages the `VkDevice`, `VkQueue`, and `VmaAllocator` [source/blender/gpu/vulkan/vk_device.hh:152-199]().
- Each `VKContext` registers with `VKDevice` and owns its render graph and discard pool [source/blender/gpu/vulkan/vk_context.cc:28-48]().
- `VKThreadData` is created per-thread and cached in `VKDevice::thread_data_` [source/blender/gpu/vulkan/vk_device.hh:155-173]().
- Timeline semaphore (`vk_timeline_semaphore_`) provides global GPU work synchronization [source/blender/gpu/vulkan/vk_device.hh:202-208]().

Sources: [source/blender/gpu/vulkan/vk_device.hh:155-199](), [source/blender/gpu/vulkan/vk_context.cc:28-48](), [source/blender/gpu/vulkan/vk_device.cc:150-187]()

## Core Components

### VKBackend Class

The `VKBackend` class serves as the primary interface implementing Blender's `GPUBackend` interface. It manages device detection, capability checking, and resource allocation.

The backend performs comprehensive driver validation in `GPU_vulkan_is_supported_driver()`, checking for known faulty versions like Intel Iris on 10th gen CPUs or specific NVIDIA Linux drivers [source/blender/gpu/vulkan/vk_backend.cc:55-142](). It also identifies missing capabilities such as swapchain, dynamic rendering, or timeline semaphore extensions [source/blender/gpu/vulkan/vk_backend.cc:144-171]().

Sources: [source/blender/gpu/vulkan/vk_backend.cc:55-142](), [source/blender/gpu/vulkan/vk_backend.cc:144-171]()

### VKDevice Management

The `VKDevice` class encapsulates Vulkan physical and logical device management and coordinates render graph submission across all contexts.

| Component | Purpose | Key Members |
|-----------|---------|-------------|
| **Device Handles** | Core Vulkan objects | `vk_instance_`, `vk_physical_device_`, `vk_device_`, `vk_queue_` [source/blender/gpu/vulkan/vk_device.hh:178-182]() |
| **Device Properties** | Hardware capability detection | `vk_physical_device_properties_`, `vk_physical_device_features_` [source/blender/gpu/vulkan/vk_device.hh:228-230]() |
| **Extensions** | Feature availability tracking | `VKExtensions extensions_`, `VKWorkarounds workarounds_` [source/blender/gpu/vulkan/vk_device.hh:34-150]() |
| **Memory Management** | VMA allocator integration | `mem_allocator_`, `vma_pools` [source/blender/gpu/vulkan/vk_device.hh:127-225]() |
| **Submission System** | Background submission thread | `submission_thread_`, `vk_timeline_semaphore_`, `timeline_value_` [source/blender/gpu/vulkan/vk_device.hh:193-208]() |

**Submission Runner**: The `submission_runner` is a dedicated thread that consumes submitted render graphs and performs the actual Vulkan API calls for command recording and queue submission [source/blender/gpu/vulkan/vk_device_submission.cc:134-186]().

Sources: [source/blender/gpu/vulkan/vk_device.cc:150-187](), [source/blender/gpu/vulkan/vk_device.hh:34-230]()

### VKContext and Swapchain Handling

`VKContext` coordinates with GHOST's swapchain management. The backbuffer is synchronized via `sync_backbuffer()`, which handles resizing and format changes by recreating the `surface_texture_` [source/blender/gpu/vulkan/vk_context.cc:67-113]().

```mermaid
graph TB
    ghost_window_["ghost_window_: GHOST_IWindow*"]
    ghost_context_["ghost_context_: GHOST_IContext*"]
    surface_texture_["surface_texture_: Texture*"] 
    vk_extent_["vk_extent_: VkExtent2D"]
    swap_chain_format_["swap_chain_format_: VkSurfaceFormatKHR"]

    subgraph "VKContext-GHOST Bridge"
    ghost_window_
    ghost_context_
    surface_texture_
    vk_extent_
    swap_chain_format_
    end
    
    subgraph "Swapchain Data Flow"
    getVulkanSwapChainFormat["GHOST_IWindow::getVulkanSwapChainFormat()"]
    sync_backbuffer["VKContext::sync_backbuffer()"]
    GPU_texture_create_2d["GPU_texture_create_2d()"]
    back_left_attachment_set["back_left->attachment_set()"]
    front_left_attachment_set["front_left->attachment_set()"]
    end
    
    ghost_window_ --> getVulkanSwapChainFormat
    getVulkanSwapChainFormat --> sync_backbuffer
    sync_backbuffer --> GPU_texture_create_2d
    GPU_texture_create_2d --> surface_texture_
    sync_backbuffer --> back_left_attachment_set
    sync_backbuffer --> front_left_attachment_set
    getVulkanSwapChainFormat -- "returns VkSurfaceFormatKHR" --> swap_chain_format_
```

Sources: [source/blender/gpu/vulkan/vk_context.cc:67-113](), [source/blender/gpu/vulkan/vk_context.cc:28-48]()

## Resource Lifecycle

### Timeline Semaphores and Discard Pools

Blender uses a timeline semaphore for resource synchronization. When a resource is "freed", it is moved to a `VKDiscardPool` tagged with a future timeline value. It is only physically destroyed once the GPU reaches that timeline value [source/blender/gpu/vulkan/vk_device_submission.cc:163-166]().

```mermaid
sequenceDiagram
    participant Context as VKContext
    participant Device as VKDevice
    participant Discard as VKDiscardPool
    participant GPU as VkQueue
    participant Runner as Submission Runner Thread
    
    Context->>Discard: discard_image(vk_image)
    Note over Discard: Resource stored with current timeline
    Context->>Device: render_graph_submit()
    Device->>Device: ++timeline_value_
    Device->>Runner: Push VKRenderGraphSubmitTask
    Runner->>GPU: vkQueueSubmit(timeline_semaphore, signal=N)
    Runner->>Device: submission_finished_timeline_get()
    Runner->>Discard: destroy_discarded_resources(finished_timeline)
    Note over Discard: vmaDestroyImage() for old resources
```

Sources: [source/blender/gpu/vulkan/vk_device_submission.cc:47-97](), [source/blender/gpu/vulkan/vk_device_submission.cc:163-166](), [source/blender/gpu/vulkan/vk_texture.cc:44-51](), [source/blender/gpu/vulkan/vk_resource_pool.hh:1-50]()

### Pipeline and Shader Management

The Vulkan backend implements a robust pipeline caching system to minimize stutter.

- **VKPipelinePool**: Manages pipeline lifecycle and caching [source/blender/gpu/vulkan/vk_pipeline_pool.cc:33-44](). It uses two `VkPipelineCache` objects: `vk_pipeline_cache_static_` for static shaders and `vk_pipeline_cache_non_static_` for dynamic ones [source/blender/gpu/vulkan/vk_pipeline_pool.cc:36-44]().
- **VKDescriptorSetTracker**: Manages descriptor set allocation and binding. It uses `update_descriptor_set` to determine if a new set is needed or if the previous one can be reused [source/blender/gpu/vulkan/vk_descriptor_set.cc:26-62]().

Sources: [source/blender/gpu/vulkan/vk_pipeline_pool.cc:33-44](), [source/blender/gpu/vulkan/vk_descriptor_set.cc:26-62]()

### Texture and Buffer Management

- **VKTexture**: Manages `VkImage` and `VmaAllocation`. It handles mipmap generation via `generate_mipmap()` which adds a `VKUpdateMipmapsNode` to the render graph [source/blender/gpu/vulkan/vk_texture.cc:53-81]().
- **VKResourceStateTracker**: Tracks the current layout and access state of all active resources to insert necessary pipeline barriers [source/blender/gpu/vulkan/vk_device.hh:18-19]().
- **VmaAllocator**: The backend uses the Vulkan Memory Allocator library for all buffer and image allocations [source/blender/gpu/vulkan/vk_device.cc:160]().

Sources: [source/blender/gpu/vulkan/vk_texture.cc:44-81](), [source/blender/gpu/vulkan/vk_device.hh:18-19](), [source/blender/gpu/vulkan/vk_device.cc:150-162]()

## Render Graph and Submission

The render graph system decouples command recording from submission. Nodes are added to a `VKRenderGraph` and later processed by the `submission_runner`.

### Submission Runner

The `submission_runner` is a background task that:
1. Pops submitted render graphs from a queue [source/blender/gpu/vulkan/vk_device_submission.cc:158-160]().
2. Performs garbage collection of discarded resources via `orphaned_data.destroy_discarded_resources` [source/blender/gpu/vulkan/vk_device_submission.cc:163-166]().
3. Builds Vulkan command buffers and manages their lifecycle, reusing them once the GPU has finished execution [source/blender/gpu/vulkan/vk_device_submission.cc:168-186]().

Sources: [source/blender/gpu/vulkan/vk_device_submission.cc:134-186](), [source/blender/gpu/vulkan/vk_context.cc:169-191]()

## Swapchain Handling (GHOST)

The `GHOST_ContextVK` class manages the platform-specific Vulkan surface and swapchain.

| Struct | Role |
|--------|------|
| `GHOST_Frame` | Holds synchronization primitives (`VkFence`, `VkSemaphore`) for a single frame in flight [intern/ghost/intern/GHOST_ContextVK.cc:104-111](). |
| `GHOST_SwapchainImage` | Wraps the `VkImage` provided by the swapchain and its present semaphore [intern/ghost/intern/GHOST_ContextVK.cc:83-88](). |
| `GHOST_FrameDiscard` | Container for old swapchains and semaphores that need destruction after the GPU is finished [intern/ghost/intern/GHOST_ContextVK.cc:90-102](). |

Sources: [intern/ghost/intern/GHOST_ContextVK.cc:83-111]()

---

# Page: Shader Preprocessing System

# Shader Preprocessing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- doc/blender_file_format/BlendFileDnaExporter_25.py
- source/blender/blenlib/tests/BLI_string_utf8_test.cc
- source/blender/gpu/GPU_shader.hh
- source/blender/gpu/intern/gpu_pass.cc
- source/blender/gpu/intern/gpu_shader.cc
- source/blender/gpu/intern/gpu_shader_create_info.cc
- source/blender/gpu/intern/gpu_shader_create_info.hh
- source/blender/gpu/intern/gpu_shader_dependency.cc
- source/blender/gpu/intern/gpu_shader_dependency_private.hh
- source/blender/gpu/intern/gpu_shader_interface.cc
- source/blender/gpu/intern/gpu_shader_interface.hh
- source/blender/gpu/intern/gpu_shader_log.cc
- source/blender/gpu/intern/gpu_shader_preprocessor.cc
- source/blender/gpu/intern/gpu_shader_private.hh
- source/blender/gpu/metal/mtl_push_constant.cc
- source/blender/gpu/metal/mtl_shader.mm
- source/blender/gpu/metal/mtl_shader_log.mm
- source/blender/gpu/opengl/gl_context.hh
- source/blender/gpu/opengl/gl_shader.cc
- source/blender/gpu/opengl/gl_shader_interface.cc
- source/blender/gpu/opengl/gl_shader_log.cc
- source/blender/gpu/opengl/gl_storage_buffer.cc
- source/blender/gpu/opengl/gl_uniform_buffer.cc
- source/blender/gpu/shader_tool/ast.cc
- source/blender/gpu/shader_tool/ast.hh
- source/blender/gpu/shader_tool/attribute.cc
- source/blender/gpu/shader_tool/bsl/codegen.cc
- source/blender/gpu/shader_tool/bsl/constexpr.hh
- source/blender/gpu/shader_tool/bsl/diagnostic.hh
- source/blender/gpu/shader_tool/bsl/grammar.cc
- source/blender/gpu/shader_tool/bsl/operator.cc
- source/blender/gpu/shader_tool/bsl/resource.cc
- source/blender/gpu/shader_tool/bsl/resource.hh
- source/blender/gpu/shader_tool/bsl/symbol.cc
- source/blender/gpu/shader_tool/bsl/symbol_class.cc
- source/blender/gpu/shader_tool/bsl/symbol_function.hh
- source/blender/gpu/shader_tool/bsl/symbol_table.hh
- source/blender/gpu/shader_tool/bsl/symbol_template.cc
- source/blender/gpu/shader_tool/bsl/symbol_variable.cc
- source/blender/gpu/shader_tool/bsl/symbol_variable.hh
- source/blender/gpu/shader_tool/bsl/type_checker.cc
- source/blender/gpu/shader_tool/bsl/type_checker.hh
- source/blender/gpu/shader_tool/enum.cc
- source/blender/gpu/shader_tool/flow_control.cc
- source/blender/gpu/shader_tool/function.cc
- source/blender/gpu/shader_tool/grammar.cc
- source/blender/gpu/shader_tool/intermediate.cc
- source/blender/gpu/shader_tool/intermediate.hh
- source/blender/gpu/shader_tool/lexit/lexit.cc
- source/blender/gpu/shader_tool/lexit/lexit.hh
- source/blender/gpu/shader_tool/lexit/tables.hh
- source/blender/gpu/shader_tool/lexit/types.hh
- source/blender/gpu/shader_tool/metadata.cc
- source/blender/gpu/shader_tool/metadata.hh
- source/blender/gpu/shader_tool/namespace.cc
- source/blender/gpu/shader_tool/processor.cc
- source/blender/gpu/shader_tool/processor.hh
- source/blender/gpu/shader_tool/resource_table.cc
- source/blender/gpu/shader_tool/scope.hh
- source/blender/gpu/shader_tool/string.cc
- source/blender/gpu/shader_tool/struct.cc
- source/blender/gpu/shader_tool/template.cc
- source/blender/gpu/shader_tool/tests/resource_table_test.cc
- source/blender/gpu/shader_tool/tests/shader_preprocess_test.cc
- source/blender/gpu/shader_tool/tests/struct_test.cc
- source/blender/gpu/shader_tool/tests/syntax_test.cc
- source/blender/gpu/shader_tool/token.hh
- source/blender/gpu/shader_tool/token_stream.hh
- source/blender/gpu/shader_tool/union.cc
- source/blender/gpu/shader_tool/utils.hh
- source/blender/gpu/shaders/common/gpu_shader_print_lib.glsl
- source/blender/gpu/shaders/compat/gpu_shader_cxx_attribute.hh
- source/blender/gpu/vulkan/vk_shader_compiler.cc
- source/blender/gpu/vulkan/vk_shader_interface.cc
- source/blender/gpu/vulkan/vk_shader_interface.hh
- source/blender/gpu/vulkan/vk_shader_log.cc
- source/blender/gpu/vulkan/vk_shader_module.cc
- source/blender/gpu/vulkan/vk_shader_module.hh

</details>



The Shader Preprocessing System is Blender's pipeline for transforming, analyzing, and compiling shaders across multiple graphics backends. It processes BSL (Blender Shading Language) — a C++-like superset of GLSL — converting high-level constructs into standard GLSL for OpenGL and Vulkan, or MSL (Metal Shading Language) for Apple's Metal backend. This page details the build-time `shader_tool` pipeline, intermediate representation parsing, BSL feature lowering, runtime dependency resolution via `GPUSource`, and backend-specific compilation driven by `ShaderCreateInfo`.

Sources: [source/blender/gpu/shader_tool/processor.cc:30-97](), [source/blender/gpu/intern/gpu_shader.cc:214-226]()

---

## Architecture Overview

The preprocessing pipeline spans two distinct operational domains: **build-time translation** via the standalone `shader_tool` binary (which parses BSL files into raw GLSL/MSL datatocs and metadata) and **runtime integration** via `gpu_shader_dependency.cc` and `gpu_shader_create_info.cc` where `#include` graphs, builtins, and definitions are resolved dynamically.

### Data Flow and Pipeline

The following diagram maps the build-time and runtime entities involved in shader preprocessing and compilation.

**Shader Transformation and Compilation Pipeline**
```mermaid
graph TB
    subgraph "Build Time (shader_tool)"
        BSL["BSL Source Files (.glsl, .hh, .bsl)"]
        PROC["SourceProcessor::convert_bsl_legacy()"]
        GEN["Generated Code & Metadata (*_info.hh)"]
        DATATOC["Embedded Source datatoc_*.c"]
    end
    
    subgraph "Runtime Initialization"
        DEP["gpu_shader_dependency_init()"]
        DICT["GPUSourceDictionary"]
        SRC["GPUSource struct"]
    end
    
    subgraph "Backend Shader Creation"
        INFO["ShaderCreateInfo::finalize()"]
        GLSL_BACK["GLShader::init()"]
        MTL_BACK["MTLShader::patch_create_info()"]
    end
    
    BSL --> PROC
    PROC --> GEN
    PROC --> DATATOC
    DATATOC --> DEP
    GEN --> INFO
    DEP --> DICT
    DICT --> SRC
    SRC --> GLSL_BACK
    SRC --> MTL_BACK
```
Sources: [source/blender/gpu/shader_tool/processor.cc:99-205](), [source/blender/gpu/intern/gpu_shader_dependency.cc:125-218](), [source/blender/gpu/intern/gpu_shader_create_info.cc:135-180]()

---

## Build-Time Preprocessing (`shader_tool`)

The `shader_tool` library (`source/blender/gpu/shader_tool/`) tokenizes and lowers high-level C++ constructs into backend-compatible shading languages. The core coordinator is the `SourceProcessor` class defined in `processor.cc`.

### The `SourceProcessor` Pipeline

`SourceProcessor` executes sequential lowering passes depending on the target language (`convert_glsl()`, `convert_msl()`, or `convert_bsl_legacy()`). 

**SourceProcessor Execution Flow**
```mermaid
graph LR
    INPUT["Source String"] --> COMM["remove_comments()"]
    COMM --> PARSE["Parser::Parser()"]
    
    subgraph "Lowering Passes (processor.cc)"
        PARSE --> TEMPL["lower_templates()"]
        TEMPL --> UNIONS["lower_unions()"]
        UNIONS --> ENUMS["lower_enums()"]
        ENUMS --> SRT["lower_srt_member_access()"]
        SRT --> METHODS["lower_method_definitions()"]
    end
    
    methods --> CLEAN["cleanup_whitespace()"]
    CLEAN --> RESULT["SourceProcessor::Result"]
```
Sources: [source/blender/gpu/shader_tool/processor.cc:30-205](), [source/blender/gpu/shader_tool/processor.hh:20-55]()

### Intermediate Form and Token Streams

Instead of raw string manipulation, `shader_tool` parses files into an array-based token and scope representation (`IntermediateForm` and `MutableString`).

| Class / Struct | Code Location | Role |
|----------------|---------------|------|
| `MutableString` | `source/blender/gpu/shader_tool/intermediate.hh:43` | Tracks string ranges and records non-overlapping `Mutation` operations. |
| `Token` | `source/blender/gpu/shader_tool/token.hh` | Lightweight reference to a lexical token with accessors like `str()`, `next()`, `prev()`, and `scope()`. |
| `Scope` | `source/blender/gpu/shader_tool/scope.hh` | Represents delimited blocks (`{}`, `()`, `[]`) supporting pattern matching via `foreach_match()`. |
| `ErrorHandler` | `source/blender/gpu/shader_tool/intermediate.hh` | Records compilation errors with exact file, line, and column diagnostics. |

Sources: [source/blender/gpu/shader_tool/intermediate.hh:43-188](), [source/blender/gpu/shader_tool/intermediate.cc:133-188]()

---

## BSL Language Features and Transformation

BSL extends GLSL with C++ syntactic sugar. The preprocessing passes systematically lower these features into constructs accepted by strict GLSL/MSL compilers.

### Templates and Specialization
C++ templates for functions and structs are handled via name mangling and AST-based instantiation.
- **Mangling**: `SourceProcessor::template_arguments_mangle` transforms template argument lists into unique suffixes (e.g. replacing minus signs with underscores). [source/blender/gpu/shader_tool/template.cc:20-36]()
- **Instantiation**: `SourceProcessor::lower_template_instantiation` instantiates template definitions by injecting `#line` directives and replacing parameters inside the body scope. [source/blender/gpu/shader_tool/template.cc:90-175]()

### Unions and Bit-Casting
BSL supports `union_t` for host-shared structures. Because GLSL lacks native unions, `lower_unions` generates helper accessor functions to perform safe bit-casting. [source/blender/gpu/shader_tool/processor.cc:178-179]()

### Shader Resource Tables (SRT) and Accessors
Resource bindings are structured using `[[resource_table]]` attributes and wrapped via `srt_t<T>` templates. The preprocessor lints these declarations and flattens member accesses into `srt_access(...)` helper calls.
- **Validation**: `SourceProcessor::lower_srt_accessor_templates` ensures `srt_t` is only used on valid resource table members. [source/blender/gpu/shader_tool/resource_table.cc:33-75]()
- **Lowering**: `SourceProcessor::lower_srt_member_access` converts member selections on SRT instances into global resource lookups. [source/blender/gpu/shader_tool/resource_table.cc:128-189]()

Sources: [source/blender/gpu/shader_tool/template.cc:20-175](), [source/blender/gpu/shader_tool/resource_table.cc:33-189]()

---

## Runtime Dependency System and Metadata

At runtime, shaders included via `#include` directives are managed by the `gpu` module using `GPUSource` structures.

### `GPUSource` and Dependency Graphs

**Runtime GPU Source Management**
```mermaid
classDiagram
    class GPUSource {
        +StringRefNull fullpath
        +StringRefNull filename
        +StringRefNull source
        +std::string patched_source
        +Vector~GPUSource*~ dependencies
        +BuiltinBits builtins
        +bool generated
    }
    
    class GPUSourceDictionary {
        +Map~StringRef, GPUSource*~ sources
    }

    class Shader {
        +char name[64]
        +ShaderInterface *interface
        +dump_source_to_disk()
        +defines_declare()
    }

    GPUSourceDictionary "1" *-- "many" GPUSource : contains
    GPUSource "1" o-- "many" GPUSource : dependencies
    Shader --> GPUSource : compiles
```
Sources: [source/blender/gpu/intern/gpu_shader_dependency.cc:128-143](), [source/blender/gpu/intern/gpu_shader.cc:43-115]()

### Builtin Detection and Standard Defines
The dependency parser inspects shader text for builtin symbols, mapping them via `convert_builtin_bit` to `BuiltinBits` (such as `FRAG_COORD`, `GLOBAL_INVOCATION_ID`, or `USE_PRINTF`). [source/blender/gpu/intern/gpu_shader_dependency.cc:65-121]()
Additionally, `standard_defines` injects configuration macros into every compilation unit:
- **Environment**: `#define GPU_SHADER` and device vendor macros (`GPU_NVIDIA`, `GPU_ATI`, `GPU_INTEL`, `GPU_APPLE`). [source/blender/gpu/intern/gpu_shader.cc:134-156]()
- **OS Platform**: `#define OS_WIN`, `OS_MAC`, or `OS_UNIX`. [source/blender/gpu/intern/gpu_shader_dependency.cc:157-166]()
- **API Backend**: `#define GPU_OPENGL`, `#define GPU_METAL`, or `#define GPU_VULKAN`. [source/blender/gpu/intern/gpu_shader.cc:168-182]()

Sources: [source/blender/gpu/intern/gpu_shader_dependency.cc:65-121](), [source/blender/gpu/intern/gpu_shader.cc:134-182]()

---

## Backend Shader Compilation and Create Info

Shaders are defined declaratively via `ShaderCreateInfo` descriptors [source/blender/gpu/intern/gpu_shader_create_info.hh](). These descriptors specify interface attributes, uniform buffers, storage buffers, samplers, and specialization constants.

### Declarative Macros

| Macro | Description |
|-------|-------------|
| `VERTEX_IN(slot, type, name)` | Declares vertex attribute inputs and binding slots. [source/blender/gpu/intern/gpu_shader_create_info.hh:125]() |
| `UNIFORM_BUF(slot, type_name, name)` | Declares a Uniform Buffer Object (UBO). [source/blender/gpu/intern/gpu_shader_create_info.hh:160]() |
| `STORAGE_BUF(slot, qual, type_name, name)` | Declares a Shader Storage Buffer Object (SSBO). [source/blender/gpu/intern/gpu_shader_create_info.hh:164]() |
| `SAMPLER(slot, type, name)` | Declares a texture sampler binding. [source/blender/gpu/intern/gpu_shader_create_info.hh:173]() |
| `SPECIALIZATION_CONSTANT(type, name, val)` | Declares a pipeline-creation-time constant. [source/blender/gpu/intern/gpu_shader_create_info.hh:148]() |

Sources: [source/blender/gpu/intern/gpu_shader_create_info.hh:125-190]()

### Finalization and Validation
Before compilation, `ShaderCreateInfo::finalize()` recursively merges additional header includes, resolves vertex attributes, deduplicates inputs/outputs, and validates cross-backend compatibility (such as Vulkan interpolation rules). [source/blender/gpu/intern/gpu_shader_create_info.cc:48-211]()

Sources: [source/blender/gpu/intern/gpu_shader_create_info.cc:48-211]()

---

# Page: Draw Engines and Overlays

# Draw Engines and Overlays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- intern/cycles/blender/addon/__init__.py
- scripts/startup/bl_ui/properties_data_lightprobe.py
- source/blender/blenlib/BLI_rect.hh
- source/blender/blenlib/intern/rct.cc
- source/blender/blenloader/intern/versioning_defaults.cc
- source/blender/draw/CMakeLists.txt
- source/blender/draw/DRW_engine.hh
- source/blender/draw/engines/eevee/eevee_ambient_occlusion.hh
- source/blender/draw/engines/eevee/eevee_camera.cc
- source/blender/draw/engines/eevee/eevee_camera.hh
- source/blender/draw/engines/eevee/eevee_defines.hh
- source/blender/draw/engines/eevee/eevee_film.cc
- source/blender/draw/engines/eevee/eevee_film.hh
- source/blender/draw/engines/eevee/eevee_film_shared.hh
- source/blender/draw/engines/eevee/eevee_instance.cc
- source/blender/draw/engines/eevee/eevee_instance.hh
- source/blender/draw/engines/eevee/eevee_lightprobe_planar.cc
- source/blender/draw/engines/eevee/eevee_lightprobe_planar.hh
- source/blender/draw/engines/eevee/eevee_lightprobe_sphere.cc
- source/blender/draw/engines/eevee/eevee_lightprobe_sphere.hh
- source/blender/draw/engines/eevee/eevee_material.cc
- source/blender/draw/engines/eevee/eevee_material.hh
- source/blender/draw/engines/eevee/eevee_pipeline.cc
- source/blender/draw/engines/eevee/eevee_pipeline.hh
- source/blender/draw/engines/eevee/eevee_renderbuffers.cc
- source/blender/draw/engines/eevee/eevee_renderbuffers.hh
- source/blender/draw/engines/eevee/eevee_renderbuffers_shared.hh
- source/blender/draw/engines/eevee/eevee_sampling.cc
- source/blender/draw/engines/eevee/eevee_sampling.hh
- source/blender/draw/engines/eevee/eevee_shader.cc
- source/blender/draw/engines/eevee/eevee_shader.hh
- source/blender/draw/engines/eevee/eevee_shadow.cc
- source/blender/draw/engines/eevee/eevee_shadow.hh
- source/blender/draw/engines/eevee/eevee_shadow_shared.hh
- source/blender/draw/engines/eevee/eevee_sync.cc
- source/blender/draw/engines/eevee/eevee_uniform_shared.hh
- source/blender/draw/engines/eevee/eevee_velocity_shared.hh
- source/blender/draw/engines/eevee/eevee_view.cc
- source/blender/draw/engines/eevee/shaders/CMakeLists.txt
- source/blender/draw/engines/eevee/shaders/bsl_shader_linting.cc
- source/blender/draw/engines/eevee/shaders/eevee_cryptomatte_sort.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_debug.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_deferred_combine.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_deferred_eval.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_fast_gi.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_film.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_gbuffer_read.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_gbuffer_write.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_hiz_update.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_light_culling.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_light_eval.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_light_shadow_setup.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_light_shape_display.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_lightprobe_sphere_bake.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_lightprobe_sphere_culling.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_lightprobe_volume_bake.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_lightprobe_volume_load.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_material_variants.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_motion_blur.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_ray_denoise.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_ray_generate.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_ray_tile.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_ray_trace.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_shadow_page_allocate.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_shadow_page_defrag.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_shadow_page_free.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_shadow_page_mask.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_shadow_page_ops.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_shadow_tag_update.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_shadow_tag_usage.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_shadow_tag_usage_transparent.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_shadow_tilemap_amend.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_shadow_tilemap_bounds.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_shadow_tilemap_finalize.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_shadow_tilemap_init.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_shadow_tracing.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_subsurface.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_surfel_cluster.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_surfel_light.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_surfel_list.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_surfel_ray.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_velocity.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_volume.bsl.hh
- source/blender/draw/engines/eevee/shaders/eevee_volume_lib.bsl.hh
- source/blender/draw/engines/external/external_engine.cc
- source/blender/draw/engines/gpencil/gpencil_antialiasing.cc
- source/blender/draw/engines/gpencil/gpencil_engine_c.cc
- source/blender/draw/engines/gpencil/gpencil_engine_private.hh
- source/blender/draw/engines/gpencil/gpencil_shader.hh
- source/blender/draw/engines/gpencil/shaders/gpencil_depth_pass_merge_frag.glsl
- source/blender/draw/engines/overlay/overlay_grid.hh
- source/blender/draw/engines/overlay/overlay_instance.cc
- source/blender/draw/engines/overlay/overlay_shader_shared.hh
- source/blender/draw/engines/overlay/shaders/CMakeLists.txt
- source/blender/draw/engines/overlay/shaders/bsl_shader_linting.cc
- source/blender/draw/engines/overlay/shaders/infos/overlay_edit_mode_infos.hh
- source/blender/draw/engines/overlay/shaders/overlay_common.bsl.hh
- source/blender/draw/engines/overlay/shaders/overlay_edit_mesh.bsl.hh
- source/blender/draw/engines/overlay/shaders/overlay_grid_common_lib.glsl
- source/blender/draw/engines/overlay/shaders/overlay_grid_frag.glsl
- source/blender/draw/engines/overlay/shaders/overlay_grid_vert.glsl
- source/blender/draw/intern/DRW_render.hh
- source/blender/draw/intern/draw_cache.cc
- source/blender/draw/intern/draw_cache.hh
- source/blender/draw/intern/draw_cache_impl.hh
- source/blender/draw/intern/draw_cache_impl_lattice.cc
- source/blender/draw/intern/draw_context.cc
- source/blender/draw/intern/draw_gpu_context.cc
- source/blender/draw/intern/shaders/CMakeLists.txt
- source/blender/draw/intern/shaders/bsl_shader_linting.cc
- source/blender/draw/intern/shaders/draw_command_generate.bsl.hh
- source/blender/draw/intern/shaders/draw_debug_draw.bsl.hh
- source/blender/draw/intern/shaders/draw_debug_draw_display.bsl.hh
- source/blender/draw/intern/shaders/draw_debug_shape.bsl.hh
- source/blender/draw/intern/shaders/draw_model_lib.glsl
- source/blender/draw/intern/shaders/draw_resource_finalize.bsl.hh
- source/blender/draw/intern/shaders/draw_view_finalize.bsl.hh
- source/blender/draw/intern/shaders/draw_view_infos.hh
- source/blender/draw/intern/shaders/draw_visibility.bsl.hh
- source/blender/draw/tests/eevee_test.cc
- source/blender/editors/include/ED_sequencer.hh
- source/blender/editors/space_view3d/space_view3d.cc
- source/blender/editors/space_view3d/view3d_draw.cc
- source/blender/editors/space_view3d/view3d_edit.cc
- source/blender/editors/space_view3d/view3d_navigate_view_camera.cc
- source/blender/editors/space_view3d/view3d_project.cc
- source/blender/gpu/opengl/gl_storage_buffer.hh
- source/blender/gpu/shaders/material/gpu_shader_material_tex_sky.bsl.hh
- source/blender/makesdna/DNA_view3d_types.h
- source/blender/makesrna/intern/rna_animation.cc
- source/blender/makesrna/intern/rna_render.cc
- source/blender/python/gpu/gpu_py.cc
- source/blender/python/gpu/gpu_py_api.cc
- source/blender/render/RE_engine.h
- source/blender/render/intern/engine.cc
- source/blender/windowmanager/intern/wm.cc
- source/blender/windowmanager/intern/wm_init_exit.cc
- tests/files/render/integrator/eevee_renders/light_path_is_singular_ray.png
- tests/files/render/light/eevee_renders/light_texture.png
- tests/files/render/light/eevee_renders/light_texture_no_shadow.png
- tests/files/render/light/eevee_renders/world_use_shadows_off.png
- tests/files/render/light/eevee_renders/world_use_shadows_on.png
- tests/files/render/principled_bsdf/eevee_renders/principled_bsdf_thin_subsurface.png
- tests/files/render/render_layer/aov_consecutive_view_layers.blend
- tests/files/render/render_layer/cycles_renders/aov_consecutive_view_layers.png
- tests/files/render/render_layer/eevee_renders/aov_consecutive_view_layers.png
- tests/files/render/render_layer/workbench_renders/aov_consecutive_view_layers.png
- tests/files/render/shader/eevee_renders/camera_data_vector.png

</details>



The Draw Manager (`DRW`) is Blender's unified system for managing GPU rendering in the viewport and for final renders. It abstracts the complexities of geometry extraction, resource management, and command submission, allowing different engines (EEVEE, Workbench, Overlays) to share data and execution pipelines efficiently [source/blender/draw/intern/draw_context.cc:118-170]().

## Draw Manager Architecture

The system is centered around the `DRWContext`, which holds the state for a single render pass, including the dependency graph, scene data, and viewport references [source/blender/draw/intern/draw_context.cc:118-125](). The manager coordinates three primary phases: **Sync**, **Extraction**, and **Draw**.

### System Entities and Code Mapping

The following diagram maps high-level draw concepts to their implementation structures and functions.

**Draw Manager Entity Map**
```mermaid
graph TD
    subgraph "Context_&_State"
        DC["DRWContext (draw_context.cc)"]
        DV["draw::View (draw_view.hh)"]
        DVP["GPUViewport (GPU_viewport.hh)"]
    end

    subgraph "Engines"
        EEVEE["eevee::Instance (eevee_instance.hh)"]
        OV["overlay::Grid (overlay_grid.hh)"]
        WB["WorkbenchEngine (workbench_engine.cc)"]
        GP["GPencilEngine (gpencil_engine_c.cc)"]
        EXT["ExternalEngine (external_engine.cc)"]
        COMP["CompositorEngine (compositor_engine.cc)"]
        IMG["ImageEngine (image_engine.cc)"]
        SEL["SelectEngine (select_engine.hh)"]
    end

    subgraph "Execution_&_Data"
        DM["draw::Manager (draw_manager.hh)"]
        DP["draw::Pass (draw_pass.hh)"]
        DBC["MeshBatchCache (draw_cache_impl_mesh.cc)"]
    end

    DC -->|Refers| DVP
    DC -->|Owns| DV
    DM -->|Executes| DP
    EEVEE -->|Populates| DP
    OV -->|Populates| DP
    DBC -->|Feeds| DM
    WB -->|Populates| DP
    GP -->|Populates| DP
    EXT -->|Populates| DP
    COMP -->|Populates| DP
    IMG -->|Populates| DP
    SEL -->|Populates| DP
```
Sources: [source/blender/draw/intern/draw_context.cc:118-170](), [source/blender/draw/DRW_engine.hh:1-157](), [source/blender/draw/engines/eevee/eevee_instance.cc:1-50](), [source/blender/draw/engines/overlay/overlay_grid.hh:31-43](), [source/blender/draw/CMakeLists.txt:25-155]()

## Geometry Extraction and Batching

Blender does not send raw mesh data to the GPU every frame. Instead, it uses an extraction system to convert Blender's internal data structures (`Mesh`, `Curves`, `PointCloud`) into GPU-ready batches [source/blender/draw/CMakeLists.txt:26-71]().

### Mesh Batch Cache
Each mesh object maintains a batch cache to store GPU resources like Vertex Buffer Objects (VBOs) and Index Buffer Objects (IBOs) [source/blender/draw/CMakeLists.txt:26-60]().
*   **VBO Extraction:** Handled by specialized extractors for positions, normals, UVs, and custom attributes (e.g., `extract_mesh_vbo_pos.cc`, `extract_mesh_vbo_vnor.cc`) [source/blender/draw/CMakeLists.txt:39-60]().
*   **IBO Extraction:** Generates index buffers for different primitives such as triangles, lines, points, and edit UVs (`extract_mesh_ibo_tris.cc`, `extract_mesh_ibo_lines.cc`) [source/blender/draw/CMakeLists.txt:32-38]().
*   **Attribute Conversion:** The system uses attribute conversion utilities to map mesh custom data layers to GPU-expected layouts [source/blender/draw/CMakeLists.txt:26]().

### Curves and Point Clouds
Curves and point clouds utilize dedicated implementation files in the draw cache subsystem (`draw_cache_impl_curves.cc`, `draw_cache_impl_pointcloud.cc`) [source/blender/draw/CMakeLists.txt:63-69](). These caches handle both evaluated geometry for rendering and edit-mode control points [source/blender/draw/CMakeLists.txt:62-70]().

### Threaded Extraction
To prevent UI stutters, geometry extraction is offloaded to task graphs managed through Blender's thread pool and draw context evaluation pipelines [source/blender/draw/intern/draw_context.cc:118-178]().

**Extraction Pipeline**
```mermaid
sequenceDiagram
    participant DEG as Depsgraph (DEG_depsgraph.hh)
    participant DM as Draw Manager (draw_manager.cc)
    participant EX as Mesh Extractors (extract_mesh.cc)
    participant GPU as GPU Backend (GPU_vertex_buffer.hh)

    DEG->>DM: Object Update Tag
    DM->>DM: Ensure Cache Synced
    loop Parallel Extraction (Task Graph)
        EX->>EX: extract_mesh_vbo_pos.cc
        EX->>EX: extract_mesh_ibo_tris.cc
    end
    EX->>GPU: Upload Buffers (GPU_vertbuf_data_alloc)
    DM->>GPU: Create Batch (GPU_batch_create)
```
Sources: [source/blender/draw/CMakeLists.txt:26-71](), [source/blender/draw/intern/draw_context.cc:118-178]()

## EEVEE Render Engine Integration

EEVEE is implemented as a `DrawEngine` that plugs into the DRW system [source/blender/draw/CMakeLists.txt:98-128](). It manages its own `eevee::Instance` which tracks the lifecycle of render buffers, sampling state, and shaders [source/blender/draw/engines/eevee/eevee_instance.cc:1-49]().

### Camera and View Sync
The EEVEE camera module handles projection and view matrices, incorporating support for camera borders and pan/zoom factors [source/blender/draw/engines/eevee/eevee_instance.cc:66-140](). Matrices are updated per view and pushed to uniform buffers [source/blender/draw/engines/eevee/eevee_instance.cc:142-164]().

### Render Pipeline and Shaders
The `eevee::Instance` initializes the rendering context for each frame [source/blender/draw/engines/eevee/eevee_instance.cc:66-140]().
*   **Shaders:** Managed by `ShaderModule`, which handles static shaders, asynchronous compilation, and specialization handles [source/blender/draw/engines/eevee/eevee_shader.cc:36-76]().
*   **Static Shaders:** Common passes like `RENDERPASS_CLEAR`, `FILM_COPY`, and deferred lighting/tile classification shaders are loaded via `static_shaders_load` [source/blender/draw/engines/eevee/eevee_shader.cc:85-140]().
*   **Pipelines:** Shading passes for backgrounds, world probes, and world volumes are encapsulated in pipeline classes such as `BackgroundPipeline` and `WorldVolumePipeline` [source/blender/draw/engines/eevee/eevee_pipeline.cc:32-175]().
*   **Shadows:** The shadow module (`ShadowTileMap`, `ShadowTileMapPool`) manages shadow update tagging, tile allocation, and projection matrices [source/blender/draw/engines/eevee/eevee_shadow.cc:30-196]().

### BSL Shader System
Blender uses BSL (Blender Shading Language) for modern EEVEE shaders. To ensure IDE support and linting, shader files are compiled as C++ compilation units via `bsl_shader_linting.cc` [source/blender/draw/engines/eevee/shaders/bsl_shader_linting.cc:1-97](). CMake configuration controls C++ shader compilation flags and source inclusion [source/blender/draw/engines/eevee/shaders/CMakeLists.txt:31-39]().

Sources: [source/blender/draw/engines/eevee/eevee_shader.cc:36-197](), [source/blender/draw/engines/eevee/eevee_pipeline.cc:32-178](), [source/blender/draw/engines/eevee/eevee_shadow.cc:30-196](), [source/blender/draw/engines/eevee/eevee_instance.cc:66-202](), [source/blender/draw/engines/eevee/shaders/bsl_shader_linting.cc:1-97](), [source/blender/draw/engines/eevee/shaders/CMakeLists.txt:31-39]()

## Overlay Engine

The Overlay engine draws non-renderable scene elements like grids, gizmos, and edit mode geometry [source/blender/draw/CMakeLists.txt:150-155](). It reuses depth information from the main render engine for correct occlusion.

### Grid and Axes
The grid rendering system is managed through procedural geometry in the `Grid` class [source/blender/draw/engines/overlay/overlay_grid.hh:31-44]().
*   **Procedural Generation:** Grid lines are drawn procedurally using line primitives. The vertex shader `overlay_grid_vert.glsl` decodes `gl_VertexID` into grid positions, levels, and axes [source/blender/draw/engines/overlay/shaders/overlay_grid_vert.glsl:21-65]().
*   **Dynamic Levels:** The system computes fractional grid levels based on camera zoom to smoothly fade grid subdivisions [source/blender/draw/engines/overlay/overlay_grid.hh:186-198]().
*   **Image Editor:** In the UV/Image editor, the grid can be rendered over the image or as a background quad with custom borders [source/blender/draw/engines/overlay/overlay_grid.hh:61-120]().

Sources: [source/blender/draw/engines/overlay/overlay_grid.hh:31-131](), [source/blender/draw/engines/overlay/shaders/overlay_grid_vert.glsl:1-165]()

## Data Flow Summary

| Stage | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Setup** | `DRWContext` | Initialize view matrices, viewport textures, and scene pointers [source/blender/draw/intern/draw_context.cc:118-178]() |
| **Extraction** | `MeshBatchCache` / Extractors | Convert Mesh/Curves into GPU VBOs/IBOs via `extract_mesh.cc` [source/blender/draw/CMakeLists.txt:26-60]() |
| **Shader Management** | `ShaderModule` | Manage static shaders, compilation, and async specializations in EEVEE [source/blender/draw/engines/eevee/eevee_shader.cc:36-76]() |
| **Submission** | `Manager::submit` | Send `PassSimple` / render passes to the GPU backend [source/blender/draw/engines/overlay/overlay_grid.hh:122-131]() |

Sources: [source/blender/draw/intern/draw_context.cc:118-178](), [source/blender/draw/CMakeLists.txt:26-60](), [source/blender/draw/engines/eevee/eevee_shader.cc:36-76](), [source/blender/draw/engines/overlay/overlay_grid.hh:122-131]()

---

# Page: File Management

# File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- doc/doxygen/Doxyfile
- doc/python_api/sphinx_changelog_gen.py
- scripts/addons_core/ui_translate/settings.py
- scripts/addons_core/ui_translate/update_ui.py
- scripts/modules/_animsys_refactor.py
- scripts/modules/_bl_console_utils/__init__.py
- scripts/modules/_bl_console_utils/autocomplete/__init__.py
- source/blender/blenkernel/BKE_volume_grid_process.hh
- source/blender/blenkernel/intern/attribute_storage.cc
- source/blender/blenkernel/intern/curves.cc
- source/blender/blenkernel/intern/pointcloud.cc
- source/blender/blenkernel/intern/volume_grid.cc
- source/blender/blenloader/BLO_read_write.hh
- source/blender/blenloader/CMakeLists.txt
- source/blender/blenloader/intern/readfile.cc
- source/blender/blenloader/intern/readfile.hh
- source/blender/blenloader/intern/versioning_504.cc
- source/blender/blenloader/intern/versioning_xxx_template.cc
- source/blender/blenloader/intern/writefile.cc
- source/blender/nodes/geometry/nodes/node_geo_grid_deactivate_voxels.cc
- tests/files/modeling/geometry_nodes/volume/deactivate_voxels.blend
- tests/files/modeling/geometry_nodes/volume/grid_deactivate_voxels.blend
- tools/check_source/static_check_cppcheck.py
- tools/utils_maintenance/code_clean.py

</details>



## Purpose and Scope

This page provides a high-level overview of Blender's file management system, which handles reading and writing `.blend` files, the primary file format for storing Blender data. The system encompasses file format structure, serialization/deserialization pipelines, versioning for backward compatibility, and an optimized memory-based undo system.

This is a parent page. For detailed technical information, refer to the following child pages:
- [Blend File I/O and Versioning](#7.1) — Document the blend file format (`BHead` blocks), reading/writing pipelines, the `SDNA`/`makesdna` system, and versioning for backward compatibility.
- [Data-Block and ID System](#7.2) — Explain the `ID` data-block system (`Main` database, `lib_id`, `lib_override`), linking/appending, and the library override mechanism.

Sources: [source/blender/blenloader/intern/readfile.cc:1-122](), [source/blender/blenloader/intern/writefile.cc:1-60]()

## .blend File Format Structure

The `.blend` file format uses an IFF-style (Interchange File Format) structure, consisting of a header followed by data blocks. Each block has a header (`BHead`) that describes the layout and size of the data that follows [source/blender/blenloader/intern/writefile.cc:13-23]().

### File Header Format

Blender supports two header formats:
- **Historic Format (pre-5.0)**: Fixed 12-byte length beginning with `BLENDER_V100` [source/blender/blenloader/intern/writefile.cc:17-19]().
- **Current Format (5.0+)**: Variable-length header beginning with `BLENDER17-01v0500` [source/blender/blenloader/intern/writefile.cc:20-21]().

### Block Structure Mapping

```mermaid
graph TD
    FileHeader["BlendFileHeader<br/>source/blender/blenloader/intern/writefile.cc"] --> BHeadStruct["BHead<br/>source/blender/blenloader/BLO_core_bhead.hh"]
    BHeadStruct --> CodeField["bhead.code<br/>Block type identifier"]
    BHeadStruct --> LenField["bhead.len<br/>Data size in bytes"]
    BHeadStruct --> OldField["bhead.old<br/>Original address"]
    BHeadStruct --> SDNAField["bhead.SDNAnr<br/>Struct index in DNA"]
```
Sources: [source/blender/blenloader/intern/writefile.cc:10-33]()

## File Reading Pipeline

The reading process is managed via the `FileData` context, which tracks `SDNA` information and address mapping for pointer resolution [source/blender/blenloader/intern/readfile.cc:196-198](). Modern geometry types like `Mesh` and `Curves` utilize `AttributeStorage` for efficient attribute loading [source/blender/blenkernel/intern/attribute_storage.cc:148-197]() [source/blender/blenkernel/intern/curves.cc:134-145]().

### Reading Flow Architecture

```mermaid
graph TD
    ReadEntry["BLO_read_from_file()<br/>source/blender/blenloader/intern/readfile.cc"] --> FileDataStruct["FileData<br/>source/blender/blenloader/intern/readfile.hh"]
    FileDataStruct --> ReadSDNA["read_SDNA()<br/>source/blender/blenloader/intern/readfile.cc"]
    ReadSDNA --> ReadStruct["read_struct()<br/>source/blender/blenloader/intern/readfile.cc"]
    ReadStruct --> LinkData["link_direct_data()<br/>source/blender/blenloader/intern/readfile.cc"]
    LinkData --> JoinMains["join_all_Mains()<br/>source/blender/blenloader/intern/readfile.cc"]
```

Sources: [source/blender/blenloader/intern/readfile.cc:129-172](), [source/blender/blenloader/intern/readfile.hh:82-213]()

### Address Translation (`OldNewMap`)

When reading a file, pointers in the serialized data reference old memory addresses. The system translates these to new runtime addresses using maps stored in `FileData` [source/blender/blenloader/intern/readfile.hh:152-162]().
- `datamap`: For regular data blocks [source/blender/blenloader/intern/readfile.hh:152-152]().
- `globmap`: For global/shared data [source/blender/blenloader/intern/readfile.hh:153-153]().
- `libmap`: For library-linked IDs [source/blender/blenloader/intern/readfile.hh:162-162]().

Sources: [source/blender/blenloader/intern/readfile.cc:129-176](), [source/blender/blenloader/intern/readfile.hh:152-162]()

## File Writing Pipeline

The `BlendWriter` struct provides the interface for serializing structs and arrays [source/blender/blenloader/BLO_read_write.hh:132-155](). It abstracts low-level file operations and handles compression, such as ZSTD [source/blender/blenloader/intern/writefile.cc:223-239]().

Sources: [source/blender/blenloader/intern/writefile.cc:39-60](), [source/blender/blenloader/BLO_read_write.hh:89-155]()

## Versioning and Compatibility

Blender's versioning system ensures files from older versions can be read and automatically upgraded to current data structures.

### SDNA (Structure DNA)
The `SDNA` system provides runtime type information that enables reading files created by different Blender versions with differing struct layouts [source/blender/blenloader/intern/writefile.cc:35-38](). It compares the file's `filesdna` with the runtime `memsdna` to handle field offsets and size changes [source/blender/blenloader/intern/readfile.hh:109-110]().

### Versioning Mechanisms
Versioning logic is invoked during the read process to patch data structures (`do_versions`) [source/blender/blenloader/intern/readfile.cc:129-172](). Specialized systems like `CustomData` and `AttributeStorage` also implement data migration for internal attributes [source/blender/blenkernel/intern/attribute_storage.cc:148-197]().

Sources: [source/blender/blenloader/intern/readfile.cc:129-172](), [source/blender/blenloader/intern/readfile.hh:109-121]()

## Implicit Sharing and Undo

To optimize memory usage, especially for undo/redo, Blender uses an **Implicit Sharing** system for large data blocks [source/blender/blenloader/BLO_read_write.hh:41-46](). This is heavily used by the attribute system in `AttributeStorage` [source/blender/blenkernel/intern/attribute_storage.cc:40-70]().

- **Sharing**: When data is unmodified between undo steps, reference counts are incremented instead of duplicating raw memory buffers.
- **Undo Detection**: The `FileData` struct tracks `undo_direction` to choose the correct flag for detecting unchanged data from memfiles [source/blender/blenloader/intern/readfile.hh:92-97]().

Sources: [source/blender/blenloader/intern/readfile.hh:92-97](), [source/blender/blenloader/BLO_read_write.hh:160-166](), [source/blender/blenkernel/intern/attribute_storage.cc:40-93]()

## Data Management and Linking

Blender manages data through the `Main` structure, which acts as the root database for a running context. For details on how data-blocks are referenced, linked from external files, and overridden, see [Data-Block and ID System](#7.2).

Sources: [source/blender/blenloader/intern/readfile.cc:129-176]()

---

# Page: Blend File I/O and Versioning

# Blend File I/O and Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- doc/doxygen/Doxyfile
- doc/python_api/sphinx_changelog_gen.py
- scripts/addons_core/ui_translate/settings.py
- scripts/addons_core/ui_translate/update_ui.py
- scripts/modules/_animsys_refactor.py
- scripts/modules/_bl_console_utils/__init__.py
- scripts/modules/_bl_console_utils/autocomplete/__init__.py
- source/blender/blenkernel/BKE_volume_grid_process.hh
- source/blender/blenkernel/intern/attribute_storage.cc
- source/blender/blenkernel/intern/curve_poly.cc
- source/blender/blenkernel/intern/curves.cc
- source/blender/blenkernel/intern/gtest_setup.cc
- source/blender/blenkernel/intern/pointcloud.cc
- source/blender/blenkernel/intern/text.cc
- source/blender/blenkernel/intern/volume_grid.cc
- source/blender/blenkernel/intern/workspace.cc
- source/blender/blenlib/intern/array_store_rle.cc
- source/blender/blenloader/BLO_read_write.hh
- source/blender/blenloader/BLO_readfile.hh
- source/blender/blenloader/CMakeLists.txt
- source/blender/blenloader/intern/readblenentry.cc
- source/blender/blenloader/intern/readfile.cc
- source/blender/blenloader/intern/readfile.hh
- source/blender/blenloader/intern/versioning_250.cc
- source/blender/blenloader/intern/versioning_260.cc
- source/blender/blenloader/intern/versioning_270.cc
- source/blender/blenloader/intern/versioning_280.cc
- source/blender/blenloader/intern/versioning_290.cc
- source/blender/blenloader/intern/versioning_300.cc
- source/blender/blenloader/intern/versioning_400.cc
- source/blender/blenloader/intern/versioning_504.cc
- source/blender/blenloader/intern/versioning_common.cc
- source/blender/blenloader/intern/versioning_xxx_template.cc
- source/blender/blenloader/intern/writefile.cc
- source/blender/blenloader/tests/blendfile_loading_base_test.cc
- source/blender/blenloader/versioning_common.hh
- source/blender/editors/gpencil_legacy/annotate_draw.cc
- source/blender/editors/gpencil_legacy/annotate_paint.cc
- source/blender/editors/render/render_opengl.cc
- source/blender/makesdna/CMakeLists.txt
- source/blender/makesdna/DNA_genfile.h
- source/blender/makesdna/DNA_sdna_pointers.hh
- source/blender/makesdna/DNA_sdna_types.h
- source/blender/makesdna/intern/CMakeLists.txt
- source/blender/makesdna/intern/dna_genfile.cc
- source/blender/makesdna/intern/dna_parse.cc
- source/blender/makesdna/intern/dna_parse.h
- source/blender/makesdna/intern/dna_rename_defs.h
- source/blender/makesdna/intern/dna_utils.cc
- source/blender/makesdna/intern/dna_utils.h
- source/blender/makesdna/intern/makesdna.cc
- source/blender/makesdna/tests/dna/dna_test.h
- source/blender/makesdna/tests/makesdna_test.cc
- source/blender/makesrna/intern/rna_defaults.hh
- source/blender/nodes/geometry/nodes/node_geo_grid_deactivate_voxels.cc
- tests/files/modeling/geometry_nodes/volume/deactivate_voxels.blend
- tests/files/modeling/geometry_nodes/volume/grid_deactivate_voxels.blend
- tools/check_source/static_check_cppcheck.py
- tools/utils_maintenance/code_clean.py

</details>



This document covers the `.blend` file format, serialization/deserialization pipeline, SDNA-based structure versioning, and the versioning mechanisms that maintain backward compatibility across Blender versions. This includes both on-disk blend file I/O and in-memory undo/redo storage.

---

## 1. File Format Structure

The `.blend` file format uses an IFF-style (Interchange File Format) structure. The format consists of a header followed by a sequence of data blocks called `BHead`.

### File Header

The header contains magic bytes, pointer size (8 or 4 bytes), endianness (`'v'` for little-endian, `'V'` for big-endian), and the Blender version. Starting with Blender 5.0, the header format has been updated to support variable-length metadata `[source/blender/blenloader/intern/writefile.cc:17-22]()`.

```mermaid
graph LR
    subgraph "HeaderStructure"
        Magic["'BLENDER' (7 bytes)"]
        PtrSize["Pointer Size (1 byte)<br/>'-' = 64bit, '_' = 32bit"]
        Endian["Endianness (1 byte)<br/>'v' = Little, 'V' = Big"]
        Version["Version (3 bytes)<br/>e.g., '503'"]
    end
    
    Magic --> PtrSize
    PtrSize --> Endian
    Endian --> Version
    Version --> FileBody["File Body<br/>(BHead blocks)"]
```
Sources: `[source/blender/blenloader/intern/readfile.cc:191-193]()`, `[source/blender/blenloader/intern/writefile.cc:15-22]()`

### Data Block Structure (BHead)

Each data block in the file has a header (`BHead`) followed by the actual data payload. Blender uses `BHeadN` internally to manage these blocks in memory during the reading process `[source/blender/blenloader/intern/readfile.cc:204-214]()`.

| Field | Type | Description |
|-------|------|-------------|
| `code` | `char[4]` | Block type (e.g., `DATA`, `DNA1`, or ID codes like `OB`, `ME`) `[source/blender/blenloader/intern/writefile.cc:25-25]()` |
| `len` | `int32` | Length of data after `BHead` in bytes `[source/blender/blenloader/intern/writefile.cc:26-26]()` |
| `old` | `void*` | The memory address of the data at the time of writing (used for pointer translation) `[source/blender/blenloader/intern/writefile.cc:27-27]()` |
| `SDNAnr` | `int32` | Index into the SDNA structs array defining this block's type `[source/blender/blenloader/intern/writefile.cc:28-28]()` |
| `nr` | `int32` | Number of items (for arrays) `[source/blender/blenloader/intern/writefile.cc:29-29]()` |

Sources: `[source/blender/blenloader/intern/readfile.cc:200-214]`, `[source/blender/blenloader/intern/writefile.cc:23-33]()`

---

## 2. SDNA System (Structure DNA)

SDNA allows Blender to be forward and backward compatible. Every `.blend` file contains a full description of every C-struct used by the version of Blender that wrote the file, stored in the `DNA1` block.

### DNA Comparison and Reconstruction

During loading, Blender compares the file's SDNA (`filesdna`) with the current binary's SDNA (`memsdna`). If a struct's layout has changed (fields added, removed, or reordered), Blender performs field-by-field reconstruction via comparison flags `[source/blender/blenloader/intern/readfile.cc:111-115]()`.

```mermaid
graph TD
    subgraph "SDNAResolution"
        FDNA["FileData::filesdna<br/>(Parsed from DNA1 block)"]
        MDNA["FileData::memsdna<br/>(Current binary DNA)"]
        
        Compare["DNA_struct_get_compareflags"]
        
        FDNA --> Compare
        MDNA --> Compare
        Compare --> Results["Comparison Flags<br/>(SDNA_CMP_EQUAL / NOT_EQUAL)"]
    end
```
Sources: `[source/blender/blenloader/intern/readfile.cc:111-115]`, `[source/blender/makesdna/intern/dna_genfile.cc:1-73]()`

---

## 3. Reading Pipeline

The reading process is split into reading physical blocks, translating addresses, and "linking" pointers between IDs.

### Implementation Logic and Flow

1. **Block Reading:** Blocks are read into memory. If `USE_BHEAD_READ_ON_DEMAND` is enabled, data is only pulled from disk when accessed to reduce memory overhead `[source/blender/blenloader/intern/readfile.cc:180-186]()`.
2. **Pointer Translation:** The `datamap` (an `OldNewMap`) is used to map the `old` addresses stored in the file to the new memory addresses allocated by Blender `[source/blender/blenloader/intern/readfile.cc:154-154]()`.
3. **Versioning:** Versioning functions (`do_versions`) are called to update data structures to the current version's requirements.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserOpen["User opens .blend file"]
        ReadReq["Parse File Blocks"]
    end

    subgraph "CodeEntitySpace"
        FD["FileData"]
        DNA["read_file_dna"]
        BHeads["ListBaseT<BHeadN>"]
        Structs["read_struct"]
        Link["lib_link_all"]
    end

    UserOpen --> ReadReq
    ReadReq --> FD
    FD --> DNA
    DNA --> BHeads
    BHeads --> Structs
    Structs --> Link
```
Sources: `[source/blender/blenloader/intern/readfile.cc:82-172]`, `[source/blender/blenloader/intern/readfile.cc:196-214]()`

---

## 4. Writing Pipeline

The writing system uses a high-level `BlendWriter` API to handle struct serialization using SDNA metadata. It also supports Zstandard (Zstd) compression for reduced file sizes `[source/blender/blenloader/intern/writefile.cc:146-170]()`.

### Implementation Components

| Entity | Role |
|-------|------|
| `BlendWriter` | High-level API used by data-blocks to write structs and arrays `[source/blender/blenloader/BLO_read_write.hh:132-135]()`. |
| `RawWriteWrap` | Handles raw uncompressed file output `[source/blender/blenloader/intern/writefile.cc:191-221]()`. |
| `ZstdWriteWrap` | Handles multi-threaded Zstd compression during the write process `[source/blender/blenloader/intern/writefile.cc:223-250]()`. |

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserAction["User saves .blend file"]
        WriteReq["Serialize ID Data-Blocks"]
    end

    subgraph "CodeEntitySpace"
        BW["BlendWriter"]
        RWW["RawWriteWrap"]
        ZWW["ZstdWriteWrap"]
        SDNA["SDNA Structure Metadata"]
    end

    UserAction --> WriteReq
    WriteReq --> BW
    BW --> SDNA
    BW --> RWW
    BW --> ZWW
```
Sources: `[source/blender/blenloader/BLO_read_write.hh:132-182]`, `[source/blender/blenloader/intern/writefile.cc:181-250]()`

---

## 5. Data Versioning Mechanisms

Versioning handles changes in data models between Blender releases. It is divided into pre-linking (struct manipulation) and post-linking (pointer resolution) stages.

### Versioning Logic Examples
* **ID Transformations:** Migration of legacy data-block types (such as older Grease Pencil structures to new versions) handled in `do_versions_new_to_old_idcode_get` `[source/blender/blenloader/intern/versioning_common.cc:60-69]()`.
* **Socket and Node Updates:** Socket renames and identifier alignments in node trees handled via helper functions like `version_node_socket_name` `[source/blender/blenloader/intern/versioning_common.cc:185-196]()`.
* **Workspaces and Screens:** Converting legacy screen layouts into modern `WorkSpace` structures during file opening `[source/blender/blenloader/intern/versioning_280.cc:206-222]()`.

Sources: `[source/blender/blenloader/intern/versioning_common.cc:60-196]`, `[source/blender/blenloader/intern/versioning_280.cc:206-222]()`

---

## 6. Key Implementation Files

| File | Purpose |
|------|---------|
| `readfile.cc` | Primary logic for parsing `.blend` files and translating old pointers `[source/blender/blenloader/intern/readfile.cc:132-172]()`. |
| `writefile.cc` | Logic for writing blocks, including header generation and Zstd compression `[source/blender/blenloader/intern/writefile.cc:15-60]()`. |
| `versioning_common.cc` | Common helpers and node/socket versioning functions `[source/blender/blenloader/intern/versioning_common.cc:1-60]()`. |
| `BLO_read_write.hh` | Interface definitions for `BlendWriter` and structural serialization callbacks `[source/blender/blenloader/BLO_read_write.hh:1-30]()`. |
| `dna_genfile.cc` | Low-level SDNA decoding and layout comparison algorithms `[source/blender/makesdna/intern/dna_genfile.cc:1-73]()`. |

Sources: `[source/blender/blenloader/intern/readfile.cc:1-10]`, `[source/blender/blenloader/intern/writefile.cc:1-10]`, `[source/blender/makesdna/intern/dna_genfile.cc:1-15]()`

---

# Page: Data-Block and ID System

# Data-Block and ID System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/blender/blenkernel/BKE_blendfile_link_append.hh
- source/blender/blenkernel/BKE_id_hash.hh
- source/blender/blenkernel/BKE_lib_id.hh
- source/blender/blenkernel/BKE_lib_override.hh
- source/blender/blenkernel/BKE_lib_query.hh
- source/blender/blenkernel/BKE_library.hh
- source/blender/blenkernel/BKE_main.hh
- source/blender/blenkernel/intern/blendfile_link_append.cc
- source/blender/blenkernel/intern/id_hash.cc
- source/blender/blenkernel/intern/lib_id.cc
- source/blender/blenkernel/intern/lib_id_delete.cc
- source/blender/blenkernel/intern/lib_override.cc
- source/blender/blenkernel/intern/lib_query.cc
- source/blender/blenkernel/intern/lib_query_test.cc
- source/blender/blenkernel/intern/lib_remap_test.cc
- source/blender/blenkernel/intern/library.cc
- source/blender/blenkernel/intern/main.cc
- source/blender/blenkernel/intern/main_test.cc
- source/blender/blenloader/intern/blend_validate.cc
- source/blender/editors/asset/ED_asset_import.hh
- source/blender/editors/asset/intern/asset_import.cc
- source/blender/editors/interface/templates/interface_template_status.cc
- source/blender/editors/object/CMakeLists.txt
- source/blender/editors/render/render_update.cc
- source/blender/editors/scene/scene_edit.cc
- source/blender/editors/screen/workspace_edit.cc
- source/blender/editors/space_outliner/tree/tree_element_overrides.cc
- source/blender/editors/space_outliner/tree/tree_element_overrides.hh
- source/blender/makesdna/DNA_ID.h
- source/blender/makesdna/DNA_ID_enums.h
- source/blender/makesrna/intern/rna_ID.cc
- source/blender/makesrna/intern/rna_access_compare_override.cc
- source/blender/makesrna/intern/rna_light.cc
- source/blender/makesrna/intern/rna_main.cc
- source/blender/makesrna/intern/rna_main_api.cc
- source/blender/nodes/intern/node_iterator_tests.cc
- source/blender/nodes/intern/node_structure_type_inferencing_tests.cc
- source/blender/sequencer/SEQ_relations.hh
- source/blender/sequencer/intern/strip_relations.cc
- source/blender/windowmanager/intern/wm_files_link.cc

</details>



## Purpose and Scope
This page documents Blender's core data management architecture: the `ID` data-block system, the `Main` database container, library linking and appending mechanisms, and the library override system. These subsystems handle memory management, persistence, inter-datablock dependencies, and differential modification of linked assets.

Sources: [source/blender/blenkernel/BKE_main.hh:8-21](), [source/blender/blenkernel/BKE_lib_id.hh:8-14]()

---

## The ID Structure and Main Database

All persistent data-blocks in Blender are headed by the `ID` structure and stored in a global or partitioned database container known as `Main` (`bmain`). The `Main` struct maintains a collection of `ListBase` linked lists, where each list contains data-blocks of a specific type (e.g., meshes, objects, materials).

### Implementation Details
- **`Main`**: The root container for all scene databases, managing partitioned lists, name maps, and session states. [source/blender/blenkernel/BKE_main.hh:8-14]()
- **`ID`**: The universal header struct present at the beginning of every data-block type, containing fields for name, library references, user counts, runtime tags, and property groups. [source/blender/makesdna/DNA_ID.h:1015-1065]()
- **`IDTypeInfo`**: A registry of function pointers defining static behaviors (allocation, copying, freeing, file I/O callbacks) for each data-block type. [source/blender/blenkernel/intern/lib_id.cc:89-118]()
- **`MainIDRelations`**: Caches directional dependency relations (`from` and `to` pointers) between data-blocks in a given `Main` instance. [source/blender/blenkernel/BKE_main.hh:138-218]()

| Entity | Code Symbol / Struct | Role | Sources |
| :--- | :--- | :--- | :--- |
| Database Root | `Main` | Root container holding `ListBase` arrays for all ID types. | [source/blender/blenkernel/BKE_main.hh:8-14]() |
| Data-Block Header | `ID` | Base structure prepended to every Blender data-block. | [source/blender/makesdna/DNA_ID.h:1015-1065]() |
| Type Descriptor | `IDTypeInfo` | Dispatches lifecycle and I/O callbacks for specific ID types. | [source/blender/blenkernel/intern/lib_id.cc:89-118]() |
| Relation Cache | `MainIDRelations` | Maps users and used data-blocks for dependency traversal. | [source/blender/blenkernel/BKE_main.hh:138-218]() |

### System Map: Data-Block Lifecycle and Main Container
```mermaid
graph TD
    subgraph "Main Database Space"
        Main_Struct["Main"]
        List_Mesh["ListBase<Mesh>"]
        List_Object["ListBase<Object>"]
        Main_Struct --> List_Mesh
        Main_Struct --> List_Object
    end

    subgraph "BKE Initialization Space"
        BKE_id_new["BKE_id_new(Main *bmain, short type, const char *name)"]
        BKE_libblock_alloc["BKE_libblock_alloc(Main *bmain, short type, const char *name, int flag)"]
        BKE_libblock_init_empty["BKE_libblock_init_empty(ID *id)"]
    end

    BKE_id_new --> BKE_libblock_alloc
    BKE_libblock_alloc --> BKE_libblock_init_empty
    BKE_libblock_init_empty --> List_Object
```
Sources: [source/blender/blenkernel/BKE_main.hh:8-14](), [source/blender/blenkernel/intern/lib_id.cc:89-118](), [source/blender/blenkernel/BKE_lib_id.hh:119-122]()

---

## Library Linking and Data Management

Blender supports referencing data-blocks from external `.blend` files via **Library Linking** or embedding them via **Appending**. 

### Linking and Appending Workflow
High-level linking and appending operations are orchestrated using `BlendfileLinkAppendContext` and library items, which manage the opening of external `.blend` files through `BlendHandle` abstractions.

- **Library Data-Blocks (`Library`)**: Represent external `.blend` files. Linked IDs maintain a non-null `id->lib` pointer pointing to their parent `Library` struct [source/blender/blenkernel/intern/library.cc:62-76]().
- **Path Remapping**: When IDs are made local or moved between libraries, internal paths (e.g., textures or caches) are adjusted using `lib_id_library_local_paths` and `BPathForeachPathData` callbacks [source/blender/blenkernel/intern/lib_id.cc:181-194]().
- **User Counts & Reference Counting**: User counts are adjusted via `id_us_plus()` and `id_us_min()`. When user counts drop to zero, data-blocks are eligible for garbage collection or deletion.

Sources: [source/blender/blenkernel/intern/blendfile_link_append.cc:79-127](), [source/blender/blenkernel/intern/lib_id.cc:181-194](), [source/blender/blenkernel/intern/library.cc:62-76]()

---

## Library Overrides

The library override system allows users to locally customize properties of linked data-blocks without breaking the link to the upstream reference file.

### Core Architecture
An overridden ID points to an `IDOverrideLibrary` struct containing:
1.  **Reference**: The upstream linked ID (`reference`) [source/blender/blenkernel/intern/lib_override.cc:189-192]().
2.  **Properties**: A collection of override properties (`IDOverrideLibraryProperty`) that record which properties deviate from the reference [source/blender/blenkernel/intern/lib_override.cc:96-98]().
3.  **Operations**: Specific property operations (`IDOverrideLibraryPropertyOperation`) such as `LIBOVERRIDE_OP_REPLACE` or `LIBOVERRIDE_OP_INSERT_AFTER` [source/blender/makesdna/DNA_ID.h:182-212]().

### System Map: Library Override Structure
```mermaid
graph LR
    subgraph "Code Entity Space"
        Init["BKE_lib_override_library_init(ID *local_id, ID *reference_id)"]
        Get["BKE_lib_override_library_get(Main *bmain, ID *id, ID *owner_id_hint, ID **r_owner_id)"]
        Runtime["IDOverrideLibraryRuntime"]
    end

    subgraph "Data Structure Space"
        Local_ID["Local ID"]
        Override_Lib["IDOverrideLibrary"]
        Reference_ID["Linked Reference ID"]
        Runtime --> Override_Lib
        Local_ID -- "override_library" --> Override_Lib
        Override_Lib -- "reference" --> Reference_ID
    end

    Init --> Override_Lib
    Get --> Override_Lib
```
Sources: [source/blender/blenkernel/intern/lib_override.cc:95-100](), [source/blender/blenkernel/intern/lib_override.cc:146-165](), [source/blender/blenkernel/intern/lib_override.cc:181-199]()

---

## Serialization and File I/O

Persistence in Blender relies on serialization of the `Main` database lists into IFF-structured `.blend` files.

### Serialization and Deserialization Pipeline
- **Writing**: Handled by `BlendWriter` and type-specific callbacks like `library_blend_write_data`, which serialize structures while clearing runtime-only pointers [source/blender/blenkernel/intern/library.cc:169-195]().
- **Reading**: Handled by `BlendDataReader`. During reading, `library_blend_read_data` re-allocates runtime structures, and pointer remapping resolves cross-references between data-blocks [source/blender/blenkernel/intern/library.cc:197-207]().

Sources: [source/blender/blenkernel/intern/library.cc:169-207]()

---

# Page: Development Infrastructure

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitea/CODEOWNERS
- CMakeLists.txt
- build_files/cmake/macros.cmake
- build_files/cmake/platform/platform_apple.cmake
- build_files/cmake/platform/platform_unix.cmake
- build_files/cmake/platform/platform_win32.cmake
- build_files/cmake/testing.cmake
- intern/cycles/CMakeLists.txt
- intern/cycles/device/CMakeLists.txt
- intern/cycles/kernel/device/cpu/CMakeLists.txt
- intern/cycles/kernel/device/cpu/kernel_arch_impl.h
- intern/cycles/kernel/device/gpu/parallel_active_index.h
- intern/cycles/kernel/device/gpu/parallel_sorted_index.h
- intern/cycles/kernel/device/metal/context_end.h
- intern/cycles/kernel/device/oneapi/CMakeLists.txt
- intern/cycles/kernel/device/oneapi/context_begin.h
- intern/cycles/kernel/device/oneapi/context_end.h
- intern/cycles/kernel/image.h
- intern/cycles/kernel/util/image.h
- intern/draco_bridge/CMakeLists.txt
- intern/meshoptimizer_bridge/CMakeLists.txt
- intern/meshoptimizer_bridge/intern/common.cpp
- intern/meshoptimizer_bridge/intern/common.h
- intern/meshoptimizer_bridge/intern/decoder.cpp
- intern/meshoptimizer_bridge/intern/decoder.h
- intern/meshoptimizer_bridge/intern/encoder.cpp
- intern/meshoptimizer_bridge/intern/encoder.h
- intern/opensubdiv/CMakeLists.txt
- scripts/addons_core/io_scene_gltf2/blender/imp/draco_compression_extension.py
- scripts/addons_core/io_scene_gltf2/io/com/library.py
- scripts/addons_core/io_scene_gltf2/io/exp/draco.py
- source/blender/python/intern/CMakeLists.txt
- source/creator/CMakeLists.txt
- source/creator/creator_intern.h
- source/creator/creator_signals.cc
- tests/CMakeLists.txt
- tests/python/modules/test_utils.py

</details>



This page documents Blender's development infrastructure, including the CMake build system, Python-based testing framework, UI simulation testing, build-time tools, and documentation generation. 

As a parent page, this section provides a high-level overview. For detailed technical information, refer to the following child pages:
- [Testing Framework](#8.1) — Detailed documentation on the Python-based testing infrastructure, UI simulation tests, render regression tests, performance benchmarks, and CMake test orchestration.
- [Build System and Tools](#8.2) — In-depth guide to CMake build configuration, platform files, precompiled libraries, and development utilities in `tools/`.
- [Documentation and Localization](#8.3) — Coverage of Python API documentation generation (`sphinx_doc_gen`), Doxygen configuration, and translation catalogs.

---

## Build System Architecture

Blender uses CMake as its primary build system orchestrator, with specialized platform files for Windows, Linux, and macOS to handle compiler checks and external dependency paths.

### CMake Build Organization

The build system starts from the root `CMakeLists.txt`, which establishes global policies, minimum toolchain requirements, and prohibits in-source builds to prevent `CMakeCache.txt` pollution [CMakeLists.txt:11-30](). Common path manipulation, target inclusion, and compiler wrappers are defined in `build_files/cmake/macros.cmake` [build_files/cmake/macros.cmake:9-224]().

**Natural Language to Code Entity Space: Build System Orchestration**

```mermaid
graph TB
    Root["Root Configuration<br/>'CMakeLists.txt'"]
    Macros["Macro Library<br/>'macros.cmake'"]
    
    subgraph "Platform Specifics"
        Win["'platform_win32.cmake'"]
        Unix["'platform_unix.cmake'"]
        Apple["'platform_apple.cmake'"]
    end

    subgraph "Core Build Targets"
        Creator["Creator Executable<br/>'source/creator/CMakeLists.txt'"]
        Testing["Testing Orchestration<br/>'build_files/cmake/testing.cmake'"]
    end

    Root --> Macros
    Root --> Win
    Root --> Unix
    Root --> Apple
    
    Win --> Creator
    Unix --> Creator
    Apple --> Creator
    Root --> Testing
```

**Sources:** [CMakeLists.txt:11-30](), [build_files/cmake/macros.cmake:9-224](), [source/creator/CMakeLists.txt:1-150]()

### Platform Support and Compiler Requirements
Blender enforces strict compiler versions across all platforms to support modern C++ standards:
*   **GCC**: Minimum version 14.0.0 [CMakeLists.txt:104-110]().
*   **Clang**: Minimum version 17.0 (excluding Apple Clang) [CMakeLists.txt:117-124]().
*   **MSVC**: Minimum Visual Studio 2019 (16.9.16) [CMakeLists.txt:131-139](), with Windows builds requiring MSVC 2022 17.14.14 or newer [build_files/cmake/platform/platform_win32.cmake:42-46](), and ARM64 requiring VS2022 17.14.23+ [build_files/cmake/platform/platform_win32.cmake:50-71]().

**Sources:** [CMakeLists.txt:104-139](), [build_files/cmake/platform/platform_win32.cmake:42-71]()

---

## Testing Framework

Blender's test suite integrates CTest with Python-based test runners to execute unit tests, regression tests, and interactive UI simulations.

**Natural Language to Code Entity Space: Testing Orchestration**

```mermaid
graph LR
    TestingCMake["'build_files/cmake/testing.cmake'"]
    
    subgraph "Test Execution Entities"
        BSE["blender_test_set_envvars()"]
        BSG["blender_src_gtest_ex()"]
        BAC["blender_add_ctests()"]
    end

    subgraph "Validation Outputs"
        ASAN["ASAN/LSAN Options"]
        Cov["Code Coverage Profiles"]
    end

    TestingCMake --> BSE
    TestingCMake --> BSG
    TestingCMake --> BAC
    
    BSE --> ASAN
    BSE --> Cov
```

For full details on test categories, UI simulation pipelines, and sandbox orchestration, see [Testing Framework](#8.1).

**Sources:** [build_files/cmake/testing.cmake:1-167]()

---

## Build-Time Tools and Generation

The build system relies on several standalone generators and utilities to process assets and generate bindings:
*   **makesdna / makesrna**: Parse C headers to construct data structures for `.blend` serialization and expose types to the `bpy` Python API.
*   **Build Information**: `source/creator/CMakeLists.txt` configures a custom target that embeds build metadata, Git hashes, and compilation flags into `buildinfo.h` [source/creator/CMakeLists.txt:184-213]().

For detailed coverage of build utilities, dependency management via precompiled `lib/` packages, and maintenance tools in `tools/`, see [Build System and Tools](#8.2).

**Sources:** [source/creator/CMakeLists.txt:184-213]()

---

## Documentation and Localization

Blender provides automated generation tools for the Python API reference and manages translation catalogs for internationalization.

*   **Python API Docs**: Generated via Sphinx extensions located in `doc/python_api`.
*   **Localization**: Uses GNU gettext `.po` files located in `locale/` extracted via translation utilities.

For comprehensive instructions on generating documentation and updating translation templates, see [Documentation and Localization](#8.3).

---

## Related Child Pages
*   [Testing Framework](#8.1) — Detailed documentation on Python tests, UI simulation, and test orchestration.
*   [Build System and Tools](#8.2) — Deep dive into CMake configuration, platform files, and build-time utilities.
*   [Documentation and Localization](#8.3) — Overview of Python API doc generation and translation workflows.

Sources: [CMakeLists.txt:1-140](), [build_files/cmake/macros.cmake:9-224](), [build_files/cmake/platform/platform_win32.cmake:40-75](), [build_files/cmake/testing.cmake:1-167](), [source/creator/CMakeLists.txt:1-215]().

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/blender/python/gpu/gpu_py_platform.cc
- source/blender/python/gpu/gpu_py_platform.hh
- source/blender/python/gpu/gpu_py_types.cc
- source/blender/python/gpu/gpu_py_types.hh
- tests/files/imbuf_io/broken_images/readme.txt
- tests/files/paint/multipaint_test_results.txt
- tests/files/ui_tests/test_search_in_editors.blend
- tests/performance/api/__init__.py
- tests/performance/api/bisect.py
- tests/performance/api/common.py
- tests/performance/api/config.py
- tests/performance/api/device.py
- tests/performance/api/environment.py
- tests/performance/api/graph.py
- tests/performance/api/graph.template.html
- tests/performance/api/table.py
- tests/performance/api/test.py
- tests/performance/benchmark.py
- tests/performance/tests/animation.py
- tests/performance/tests/blend_load.py
- tests/performance/tests/bpy_rna.py
- tests/performance/tests/compositor.py
- tests/performance/tests/cycles.py
- tests/performance/tests/eevee.py
- tests/performance/tests/grease_pencil.py
- tests/python/CMakeLists.txt
- tests/python/bl_io_curve_svg_test.py
- tests/python/compositor_render_tests.py
- tests/python/cycles_render_tests.py
- tests/python/eevee_render_tests.py
- tests/python/modules/global_report.py
- tests/python/modules/render_report.py
- tests/python/overlay_render_tests.py
- tests/python/sculpt_brush_render_tests.py
- tests/python/sequencer_render_tests.py
- tests/python/sequencer_video_output_tests.py
- tests/python/storm_render_tests.py
- tests/python/ui_screenshot_tests.py
- tests/python/ui_simulate/modules/ui_test_utils.py
- tests/python/ui_simulate/test_editor_types.py
- tests/python/ui_simulate/test_fullscreen.py
- tests/python/ui_simulate/test_operator_poll.py
- tests/python/ui_simulate/test_sculpt.py
- tests/python/ui_simulate/test_search_in_editors.py
- tests/python/ui_simulate/test_tools.py
- tests/python/ui_simulate/test_undo.py
- tests/python/ui_simulate/test_workspace.py
- tests/python/workbench_render_tests.py
- tools/check_source/check_licenses.py

</details>



## Purpose and Scope
Blender's testing framework provides a comprehensive quality assurance infrastructure covering render regression testing, Python API validation, UI simulation, performance benchmarking, and build-time shader verification. The framework supports automated comparison of outputs against reference data, generating detailed HTML reports for regression detection across multiple platforms and GPU backends (OpenGL, Vulkan, Metal).

Sources: [tests/python/CMakeLists.txt:1-186](), [tests/performance/benchmark.py:1-10]()

## Test Infrastructure Architecture
The testing system is built around CMake-based test orchestration (`tests/python/CMakeLists.txt`) with Python-based test execution and reporting modules (`tests/python/modules/render_report.py`, `tests/performance/api/`).

Title: Test Infrastructure Data Flow
```mermaid
graph TB
    subgraph "CMake Test Orchestration"
        CMakeLists["tests/python/CMakeLists.txt"] --> AddTest["add_blender_test"]
        CMakeLists --> AddRender["add_render_test"]
        CMakeLists --> AddUITest["add_blender_test_ui"]
    end

    subgraph "Python Execution Modules"
        AddRender --> CyclesReport["CyclesReport"]
        AddRender --> EEVEEReport["EEVEEReport"]
        AddUITest --> Headless["blender_headless.py"]
        Headless --> UndoTest["test_undo.py"]
        Benchmark["benchmark.py"] --> TestEnv["TestEnvironment"]
    end

    CMakeLists --> AddImpl["add_blender_test_impl"]
```

**Test Infrastructure Components:**

| Component | Purpose | Key Code Entities |
|-----------|---------|-------------------|
| **Test Orchestration** | Define and execute test suites via CMake | `add_blender_test_impl` [tests/python/CMakeLists.txt:41-47](), `add_blender_test_ui` [tests/python/CMakeLists.txt:138-160]() |
| **Render Testing** | Visual regression testing against reference images | `add_render_test` [tests/python/CMakeLists.txt:178-186](), `CyclesReport` [tests/python/cycles_render_tests.py:141-172](), `EEVEEReport` [tests/python/eevee_render_tests.py:14-23]() |
| **UI Simulation** | User interaction and event playback | `ui_test_utils` [tests/python/ui_simulate/modules/ui_test_utils.py:1-1](), `test_undo.py` [tests/python/ui_simulate/test_undo.py:8-14]() |
| **Performance** | Automated benchmarking and result aggregation | `TestEnvironment` [tests/performance/api/environment.py:39-54](), `TestConfig` [tests/performance/api/config.py:127-151]() |

Sources: [tests/python/CMakeLists.txt:41-186](), [tests/performance/api/environment.py:39-54](), [tests/python/cycles_render_tests.py:141-172](), [tests/python/eevee_render_tests.py:14-23]()

## Render Regression Testing System
The render testing infrastructure compares rendered images against reference outputs using OpenImageIO (`oiiotool`) and generates HTML reports.

- **CMake Integration**: `add_render_test` [tests/python/CMakeLists.txt:178-186]() checks for the existence of `oiiotool` [tests/python/CMakeLists.txt:20-25]() and constructs the execution command.
- **Engine-Specific Reports**: Specialized report classes such as `CyclesReport` [tests/python/cycles_render_tests.py:141-172](), `EEVEEReport` [tests/python/eevee_render_tests.py:14-23](), `WorkbenchReport` [tests/python/workbench_render_tests.py:15-34](), and `StormReport` [tests/python/storm_render_tests.py:14-21]() manage engine-specific arguments and variation tokens (e.g., `metal`, `vulkan`).
- **Blocklist Management**: Tests use explicit blocklists (`BLOCKLIST`, `BLOCKLIST_METAL`, `BLOCKLIST_VULKAN`) to skip scenarios that are non-deterministic or known to fail on specific hardware (e.g., `tests/python/eevee_render_tests.py:41-94](), `tests/python/cycles_render_tests.py:15-34]()`).
- **Image Comparison (`oiiotool`)**: `diff_output` [tests/python/modules/render_report.py:132-210]() runs `oiiotool` with `--fail` and `--failpercent` thresholds, parsing output to compute max error statistics and generate diff images.

Sources: [tests/python/CMakeLists.txt:20-186](), [tests/python/cycles_render_tests.py:15-184](), [tests/python/eevee_render_tests.py:41-146](), [tests/python/modules/render_report.py:132-210](), [tests/python/workbench_render_tests.py:15-115]()

## UI Simulation and Undo Testing
The UI testing system simulates user interactions by generating events and verifying the application state.

- **UI Test Execution**: `blender_headless.py` manages the environment, supporting headless GPU testing via `weston` on Wayland [tests/python/CMakeLists.txt:81-106](). `add_blender_test_ui_backend` [tests/python/CMakeLists.txt:112-137]() configures window sizes, disables native pixels/window frames, and passes `--gpu-backend` flags [tests/python/CMakeLists.txt:126-130]().
- **Undo Logic and Validation**: `test_undo.py` [tests/python/ui_simulate/test_undo.py:1-8]() coordinates tests like `text_editor_simple` [tests/python/ui_simulate/test_undo.py:125-141]() and `text_editor_edit_mode_mix` [tests/python/ui_simulate/test_undo.py:143-199]() to ensure text edits and mesh edit-mode changes coexist correctly and rollback cleanly via the global undo stack.

Sources: [tests/python/CMakeLists.txt:75-161](), [tests/python/ui_simulate/test_undo.py:1-199]()

## Performance Benchmarking Framework
Blender includes a performance testing API (`tests/performance/`) for tracking regressions in frame rates, render times, and build performance.

Title: Performance Test Execution Flow
```mermaid
graph TD
    subgraph "Configuration Space"
        ConfigFile["config.py"] --> TestConfig["TestConfig"]
        TestConfig --> TestQueue["TestQueue"]
    end

    subgraph "Execution Space"
        BenchmarkPy["benchmark.py"] --> TestEnv["TestEnvironment"]
        TestEnv --> TestMachine["TestMachine"]
        TestCollection["TestCollection"] --> TestEntry["TestEntry"]
    end

    subgraph "Output Space"
        TestQueue --> ResultsJson["results.json"]
        TestGraph["TestGraph"] --> GraphTemplate["graph.template.html"]
    end

    TestConfig --> TestCollection
    TestQueue --> TestGraph
```

- **Environment Management**: `TestEnvironment` [tests/performance/api/environment.py:39-54]() handles Git worktree creation [tests/performance/api/environment.py:79-81](), CMake configuration [tests/performance/api/environment.py:88-89](), and automated building [tests/performance/api/environment.py:126-166]().
- **Hardware Detection**: `TestMachine` detects available hardware, querying both CPU names and GPU backends.
- **Queue and Results**: `TestQueue` [tests/performance/api/config.py:62-80]() manages entries and persists to `results.json`, while `benchmark.py` formats results into Markdown tables [tests/performance/benchmark.py:153-167]() and summary logs.
- **Graph Visualization**: `TestGraph` [tests/performance/api/graph.py:11-69]() aggregates JSON results across revisions and devices, embedding datasets into `graph.template.html` [tests/performance/api/graph.template.html:1-28]() for Chart.js visualization.

Sources: [tests/performance/api/environment.py:39-166](), [tests/performance/api/config.py:62-80](), [tests/performance/benchmark.py:1-10](), [tests/performance/api/graph.py:11-69](), [tests/performance/api/graph.template.html:1-28]()

## Python API and System Testing
The framework validates the `bpy` module and Python property behaviors to ensure API stability.

- **System Python Validation**: `add_system_python_test` [tests/python/CMakeLists.txt:190-201]() allows running scripts against the system's default Python interpreter rather than Blender's bundled version (e.g., loading tool scripts [tests/python/CMakeLists.txt:207-211]()).

Sources: [tests/python/CMakeLists.txt:190-211]()

---

# Page: Build System and Tools

# Build System and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- build_files/build_environment/cmake/jolt.cmake
- build_files/build_environment/cmake/ktx.cmake
- build_files/build_environment/cmake/versions.cmake
- build_files/build_environment/patches/jolt_debug_asset.diff
- build_files/cmake/macros.cmake
- build_files/cmake/platform/platform_apple.cmake
- build_files/cmake/platform/platform_unix.cmake
- build_files/cmake/platform/platform_win32.cmake
- build_files/cmake/testing.cmake
- intern/cycles/CMakeLists.txt
- intern/cycles/device/CMakeLists.txt
- intern/cycles/kernel/device/cpu/CMakeLists.txt
- intern/cycles/kernel/device/cpu/kernel_arch_impl.h
- intern/cycles/kernel/device/gpu/parallel_active_index.h
- intern/cycles/kernel/device/gpu/parallel_sorted_index.h
- intern/cycles/kernel/device/metal/context_end.h
- intern/cycles/kernel/device/oneapi/CMakeLists.txt
- intern/cycles/kernel/device/oneapi/context_begin.h
- intern/cycles/kernel/device/oneapi/context_end.h
- intern/cycles/kernel/image.h
- intern/cycles/kernel/util/image.h
- intern/opensubdiv/CMakeLists.txt
- scripts/addons_core/viewport_vr_preview/configs/default.py
- source/blender/blenlib/CMakeLists.txt
- source/blender/editors/sculpt_paint/CMakeLists.txt
- source/blender/gpu/CMakeLists.txt
- source/blender/gpu/GPU_shader_builtin.hh
- source/blender/gpu/intern/gpu_shader_builtin.cc
- source/blender/gpu/intern/gpu_texture_mipmap.cc
- source/blender/gpu/shader_tool/CMakeLists.txt
- source/blender/gpu/shaders/CMakeLists.txt
- source/blender/gpu/shaders/bsl_shader_linting.cc
- source/blender/gpu/shaders/common/gpu_shader_fullscreen_vert.glsl
- source/blender/gpu/shaders/gpu_shader_sequencer_scope.bsl.hh
- source/blender/io/usd/CMakeLists.txt
- source/blender/python/intern/CMakeLists.txt
- source/blender/render/hydra/CMakeLists.txt
- source/creator/CMakeLists.txt
- source/creator/creator_intern.h
- source/creator/creator_signals.cc
- tests/CMakeLists.txt
- tests/python/modules/test_utils.py

</details>



## Overview and Purpose

This document covers Blender's CMake-based build system, platform-specific build files, the `build_environment` dependency build infrastructure, precompiled `lib/` package management, and build-time tools. 

For information about the runtime shader system and GPU backend, see [GPU Rendering Pipeline](#6). For information about the testing framework execution, see [Testing Framework](#8.1).

---

## CMake Build Architecture

Blender uses CMake as its primary build system generator, requiring a minimum version of `3.21` [CMakeLists.txt:29](). The build enforces out-of-source builds to prevent `CMakeCache.txt` pollution in the source directory [CMakeLists.txt:8-27]().

Title: Build System Data Flow
```mermaid
graph TD
    RootCMake["CMakeLists.txt<br/>Root build configuration"]
    
    Macros["build_files/cmake/macros.cmake<br/>blender_target_include_dirs()"]
    PlatformWin["platform_win32.cmake<br/>MSVC configuration"]
    PlatformUnix["platform_unix.cmake<br/>Linux / Unix lib detection"]
    PlatformApple["platform_apple.cmake<br/>macOS frameworks"]
    Versions["versions.cmake<br/>Dependency versions"]
    
    Creator["source/creator/CMakeLists.txt<br/>Executable & buildinfo"]
    GPU["source/blender/gpu/CMakeLists.txt<br/>Shader tool & GPU backend"]
    Cycles["intern/cycles/CMakeLists.txt<br/>Cycles render engine"]
    
    BlenderExe["blender executable<br/>Final linked binary"]
    
    RootCMake --> Macros
    RootCMake --> PlatformWin
    RootCMake --> PlatformUnix
    RootCMake --> PlatformApple
    RootCMake --> Versions
    RootCMake --> Creator
    RootCMake --> GPU
    RootCMake --> Cycles
    
    PlatformWin --> BlenderExe
    PlatformUnix --> BlenderExe
    PlatformApple --> BlenderExe
    Creator --> BlenderExe
    GPU --> BlenderExe
    Cycles --> BlenderExe
```

### Platform Files and Configuration

Platform-specific integration is handled via dedicated configuration scripts loaded during CMake generation:
- **Windows (`platform_win32.cmake`)**: Configures MSVC compiler flags, handles Windows SDK requirements, maps imported configurations (e.g., mapping missing `RelWithDebInfo` to Release libs to avoid MSVC linking conflicts) [build_files/cmake/platform/platform_win32.cmake:13-20](), and manages C Runtime (CRT) bundling [build_files/cmake/platform/platform_win32.cmake:169-180]().
- **Unix (`platform_unix.cmake`)**: Detects `LIBDIR` based on architecture (`linux_x64`, `linux_arm64`), configures `CMAKE_PREFIX_PATH` to prioritize precompiled dependencies over system packages [build_files/cmake/platform/platform_unix.cmake:12-31](), and handles static library wrapping (`find_package_wrapper`) [build_files/cmake/platform/platform_unix.cmake:119-125]().
- **macOS (`platform_apple.cmake`)**: Sets `LIBDIR` according to `CMAKE_OSX_ARCHITECTURES` [build_files/cmake/platform/platform_apple.cmake:51-56](), disables system search frameworks to enforce precompiled library usage [build_files/cmake/platform/platform_apple.cmake:66-89](), and injects required macOS system frameworks (`Cocoa`, `Metal`, `CoreVideo`, etc.) [build_files/cmake/platform/platform_apple.cmake:162-166]().

Sources: [CMakeLists.txt:8-37](), [build_files/cmake/platform/platform_win32.cmake:13-180](), [build_files/cmake/platform/platform_unix.cmake:12-125](), [build_files/cmake/platform/platform_apple.cmake:51-166]()

---

## Precompiled Libraries and Dependency Builds

Blender relies on precompiled library packages (`lib/` directory trees) to ensure binary reproducibility and consistent dependency versions across platforms.

### Version Tracking
Dependency versions and hashes are centralized in `build_files/build_environment/cmake/versions.cmake` [build_files/build_environment/cmake/versions.cmake:1-164]().

| Library | Version | Purpose |
| :--- | :--- | :--- |
| **ZLIB** | 1.3.1 | Compression [build_files/build_environment/cmake/versions.cmake:42-46]() |
| **PNG** | 1.6.58 | PNG image format support [build_files/build_environment/cmake/versions.cmake:65-70]() |
| **JPEG** | 2.1.3 | libjpeg-turbo image support [build_files/build_environment/cmake/versions.cmake:82-87]() |
| **OpenEXR** | 3.4.10 | HDR image format support [build_files/build_environment/cmake/versions.cmake:158-162]() |

Sources: [build_files/build_environment/cmake/versions.cmake:1-164]()

---

## Build-Time Code Generation and Tools

Blender uses standalone utilities compiled during the configuration and build phase to prepare shader code and system metadata.

### shader_tool Preprocessing

The `shader_tool` utility (located in `source/blender/gpu/shader_tool/`) parses and preprocesses Blender Shading Language (BSL) files into backend-compliant GLSL or MSL code [source/blender/gpu/CMakeLists.txt:112-129]().

Title: shader_tool Data Flow
```mermaid
graph LR
    BSLFiles["*.bsl / *.glsl source files"] --> ShaderTool["shader_tool executable<br/>processor.cc"]
    ShaderTool --> Lexer["SimpleLexer<br/>lexit.cc"]
    ShaderTool --> Parser["SourceProcessor<br/>processor.cc"]
    Parser --> ProcessedOutput["Backend GLSL / MSL Code"]
```

### Build Information Generation (`buildinfo`)

The executable target configured in `source/creator/CMakeLists.txt` generates compile-time metadata [source/creator/CMakeLists.txt:184-240](). It configures `buildinfo_static.h` using CMake's `configure_file` with string escaping [source/creator/CMakeLists.txt:208-213](), capturing compiler flags, build platform, and build type into the final binary.

Sources: [source/blender/gpu/CMakeLists.txt:112-129](), [source/creator/CMakeLists.txt:184-240]()

---

## Cycles Build Configuration

Cycles configures SIMD vectorization and math optimizations conditionally during CMake generation [intern/cycles/CMakeLists.txt:34-180]().

### SIMD and Vectorization Flags
- **x86_64**: Automatically detects and enables SSE4.2 (`-msse4.2`) and AVX2 (`-mavx2 -mf16c`) instruction sets [intern/cycles/CMakeLists.txt:91-102]().
- **ARM**: Utilizes `SSE2NEON` translation layers when compiling SSE kernels for ARM NEON architecture [intern/cycles/CMakeLists.txt:70-75]().
- **Math Optimizations**: Applies fast math flags under MSVC (`/fp:fast`) [intern/cycles/CMakeLists.txt:149]() and targeted precision flags (`-fno-math-errno`, `-fno-signed-zeros`, `-freciprocal-math`) under GCC and Clang [intern/cycles/CMakeLists.txt:163-177]().

Sources: [intern/cycles/CMakeLists.txt:34-180]()

---

## Development Utilities

The build system provides reusable macro definitions and maintenance helpers in `build_files/cmake/macros.cmake`:
- `list_assert_duplicates`: Validates list integrity by checking for unintended duplicate entries [build_files/cmake/macros.cmake:38-54]().
- `path_ensure_trailing_slash` / `path_strip_trailing_slash`: Normalizes directory path strings across platforms [build_files/cmake/macros.cmake:63-85]().
- `target_link_libraries_optimized` / `target_link_libraries_debug`: Manages configuration-specific library linking [build_files/cmake/macros.cmake:146-164]().

Sources: [build_files/cmake/macros.cmake:38-164]()

---

# Page: Documentation and Localization

# Documentation and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- doc/python_api/check_stubs.py
- doc/python_api/conf.py
- doc/python_api/rst/include__bpy_app_handlers.rst
- doc/python_api/rst_from_bmesh_opdefines.py
- doc/python_api/sphinx_doc_gen.py
- doc/python_api/sphinx_stub_gen.py
- doc/python_api/sphinx_stub_validate.py
- scripts/modules/_bl_i18n_utils/bl_extract_messages.py
- scripts/modules/_rna_info.py
- scripts/startup/bl_ui/__init__.py
- scripts/startup/bl_ui/asset_shelf.py
- scripts/startup/bl_ui/properties_particle.py
- scripts/startup/bl_ui/properties_render.py
- source/blender/blenkernel/BKE_callbacks.hh
- source/blender/blenkernel/BKE_colortools.hh
- source/blender/blenkernel/BKE_curveprofile.h
- source/blender/blenkernel/intern/callbacks.cc
- source/blender/blenkernel/intern/colortools.cc
- source/blender/blentranslation/BLT_translation.hh
- source/blender/editors/include/UI_interface.hh
- source/blender/editors/interface/interface_context_path.cc
- source/blender/editors/interface/interface_draw.cc
- source/blender/editors/interface/interface_ops_color.cc
- source/blender/editors/interface/templates/interface_template_color_ramp.cc
- source/blender/editors/interface/templates/interface_template_curve_mapping.cc
- source/blender/editors/interface/templates/interface_template_curve_profile.cc
- source/blender/editors/interface/templates/interface_template_icon.cc
- source/blender/editors/space_node/node_context_path.cc
- source/blender/makesdna/DNA_color_types.h
- source/blender/makesdna/DNA_curveprofile_types.h
- source/blender/makesrna/intern/rna_color.cc
- source/blender/nodes/geometry/nodes/node_geo_mesh_to_volume.cc
- source/blender/nodes/geometry/nodes/node_geo_points_to_sdf_grid.cc
- source/blender/nodes/geometry/nodes/node_geo_points_to_volume.cc
- source/blender/nodes/geometry/nodes/node_geo_volume_to_mesh.cc
- source/blender/python/intern/bpy_app_handlers.cc
- source/blender/windowmanager/intern/wm_files_colorspace.cc
- tests/python/bl_pyapi_doc_gen.py
- tests/python/system_python/load_tool_scripts.py

</details>



### Purpose and Scope
This page details Blender's infrastructure for generating developer and user-facing documentation alongside its internationalization (i18n) and localization systems. It covers the Python API documentation pipeline driven by `doc/python_api/sphinx_doc_gen.py` and `scripts/modules/_rna_info.py`, C++ code documentation configurations via Doxygen, and the translation message extraction (`scripts/modules/_bl_i18n_utils/bl_extract_messages.py`) and PO catalog workflow under `locale/`.

---

## 1. Python API Documentation Generation

Blender's Python API documentation is generated by executing Blender in background mode with a script that inspects internal RNA (RNA Numeric Architecture) metadata and Python type bindings, outputting Sphinx-compatible ReStructuredText (`.rst`) files.

### Core Execution Flow
The entry point for API dump generation is `doc/python_api/sphinx_doc_gen.py`. It requires a compiled Blender executable where the `bpy` module and `_rna_info` are available.

```mermaid
graph TD
    A[BlenderExecutable] -->|"--python doc/python_api/sphinx_doc_gen.py"| B[sphinx_doc_gen.py:main]
    B -->|Calls| C[_rna_info.BuildRNAInfo]
    C -->|Inspects RNA Types| D[scripts/modules/_rna_info.py:InfoStructRNA]
    D -->|Generates RST Files| E[doc/python_api/sphinx-in/]
    E -->|Sphinx Build| F[doc/python_api/sphinx-out/]

    subcode ["Code Entity Space"]
    style subcode fill:none,stroke:none
    classDef code font-family:monospace;
    class B,C,D code
```
*Diagram 1: Python API documentation data flow connecting the generation script to RNA extraction utilities and Sphinx input directories.*

Sources: `doc/python_api/sphinx_doc_gen.py:1-222`, `scripts/modules/_rna_info.py:1-164`

### Key Components and Metadata Inspection
- **`doc/python_api/sphinx_doc_gen.py`**: Coordinates the documentation generation pipeline. It defines command-line parsing arguments such as `--output`, `--partial` (for targeted module debugging), and flag configuration via the `Global` named tuple [doc/python_api/sphinx_doc_gen.py:195-215]().
- **`_rna_info.BuildRNAInfo()`**: Defined in `scripts/modules/_rna_info.py` [scripts/modules/_rna_info.py:8-14](), this function queries registered RNA structures, functions, operators, and properties directly from `bpy.types` and exposes them via wrapper protocols like `stub.InfoStructRNA` and `stub.InfoFunctionRNA` [doc/python_api/sphinx_doc_gen.py:143-162]().
- **`InfoStructRNA`**: Manages properties, base classes, python class resolution (`get_py_class_from_rna`), and docstring formatting [scripts/modules/_rna_info.py:119-160]().

---

## 2. C++ Source Documentation (Doxygen)

C++ code documentation across Blender's source tree (`source/blender`, `intern`, `extern`) is maintained via Doxygen configuration files (`doc/doxygen/Doxyfile`). 

- **Subsystem Coverage**: The Doxygen setup parses header files annotated with Javadoc-style documentation blocks (e.g., `/** \file \ingroup ... */`) and extracts class hierarchies, namespace structures (`namespace blender`), and function contracts.
- **Integration**: Build configurations configure custom CMake targets (`docs` or similar) to execute `doxygen` if available, generating HTML-based C++ developer documentation referencing source files and internal APIs.

Sources: `source/blender/blenkernel/intern/colortools.cc:1-15`

---

## 3. Localization and Translation Architecture

Blender's localization system handles extraction, translation storage in PO catalogs (`locale/`), and runtime lookups using translation contexts.

### Translation Extraction Pipeline
The message extraction utility (`scripts/modules/_bl_i18n_utils/bl_extract_messages.py`) aggregates translatable strings from three primary sources:
1. **RNA definitions**: Struct names, property labels, tooltips, and enum descriptions.
2. **Python UI code**: Messages marked via context/translation functions.
3. **C/C++ source code**: Strings wrapped in internationalization macros.

```mermaid
graph TD
    A[SourceFilesAndRNA] -->|Extract Messages| B[bl_extract_messages.py:dump_addon_messages]
    B -->|Check Context & Rules| C[_bl_i18n_utils/bl_extract_messages.py:check]
    C -->|Generate POT/PO Catalogs| D[locale/ PO Files]
    D -->|Runtime Loading| E[BLT_translation.hh]

    subcode ["Code Entity Space"]
    style subcode fill:none,stroke:none
    classDef code font-family:monospace;
    class B,C,E code
```
*Diagram 2: Localization pipeline mapping message extraction scripts to translation catalog storage and runtime integration.*

Sources: `scripts/modules/_bl_i18n_utils/bl_extract_messages.py:1-50`, `source/blender/blentranslation/BLT_translation.hh`

### Translation Contexts and Macros
Translations rely on strict context definitions to disambiguate identical words used in different areas of the software (e.g., "Scale" as a transformation vs. "Scale" as a factor).
- **`IFACE_()`**: Translates UI strings (button labels, menu items) within the default or specific interface context.
- **`TIP_()`**: Translates tooltips and descriptions.
- **`BLT_I18NCONTEXT_*`**: Constants defining translation contexts (such as color management or sculpt mode) used during UI layout rendering [source/blender/editors/interface/interface_ops_color.cc:175-189]().

Sources: `source/blender/makesdna/intern/rna_color.cc:14-18`, `source/blender/editors/interface/interface_ops_color.cc:170-190`

---

# Page: Rendering Engines

# Rendering Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- intern/cycles/blender/addon/engine.py
- intern/cycles/blender/addon/properties.py
- intern/cycles/blender/addon/ui.py
- intern/cycles/device/denoise.cpp
- intern/cycles/device/denoise.h
- intern/cycles/integrator/denoiser.cpp
- intern/cycles/integrator/denoiser.h
- intern/cycles/integrator/denoiser_dlss.cpp
- intern/cycles/integrator/denoiser_gpu.cpp
- intern/cycles/integrator/denoiser_gpu.h
- intern/cycles/integrator/denoiser_oidn.cpp
- intern/cycles/integrator/denoiser_oidn.h
- intern/cycles/integrator/denoiser_oidn_gpu.cpp
- intern/cycles/integrator/denoiser_oidn_gpu.h
- intern/cycles/integrator/denoiser_optix.cpp
- intern/cycles/integrator/denoiser_optix.h
- intern/cycles/integrator/pass_accessor_gpu.cpp
- intern/cycles/integrator/path_trace.cpp
- intern/cycles/integrator/path_trace_work_gpu.cpp
- intern/cycles/integrator/path_trace_work_gpu.h
- intern/cycles/integrator/render_scheduler.cpp
- intern/cycles/integrator/render_scheduler.h
- intern/cycles/kernel/data_template.h
- intern/cycles/kernel/device/gpu/kernel.h
- intern/cycles/kernel/features.h
- intern/cycles/kernel/film/data_passes.h
- intern/cycles/kernel/film/denoising_passes.h
- intern/cycles/kernel/types.h
- intern/cycles/scene/film.cpp
- intern/cycles/scene/integrator.cpp
- intern/cycles/scene/integrator.h
- intern/cycles/scene/light.cpp
- intern/cycles/scene/light.h
- intern/cycles/scene/pass.cpp
- intern/cycles/scene/scene.cpp
- intern/cycles/scene/scene.h
- scripts/startup/bl_ui/space_outliner.py
- source/blender/blenloader/intern/versioning_503.cc
- source/blender/editors/include/ED_node_c.hh
- source/blender/editors/object/object_relations.cc
- source/blender/editors/render/render_internal.cc
- source/blender/editors/space_image/space_image.cc
- source/blender/editors/space_node/CMakeLists.txt
- source/blender/editors/space_node/node_compositor_job.cc
- source/blender/editors/space_node/node_draw.cc
- source/blender/editors/space_node/node_edit.cc
- source/blender/editors/space_node/node_gizmo.cc
- source/blender/editors/space_node/space_node.cc
- source/blender/freestyle/intern/blender_interface/FRS_freestyle.cpp
- source/blender/freestyle/intern/system/RenderMonitor.h
- source/blender/geometry/intern/add_curves_on_mesh.cc
- source/blender/makesdna/DNA_space_enums.h
- source/blender/makesdna/DNA_space_types.h
- source/blender/makesrna/intern/rna_space.cc
- source/blender/nodes/NOD_compositor_gizmos.hh
- source/blender/nodes/intern/compositor_gizmos.cc
- source/blender/render/RE_compositor.hh
- source/blender/render/RE_pipeline.h
- source/blender/render/intern/pipeline.cc
- source/blender/render/intern/pipeline.hh
- source/blender/render/intern/render_types.cc
- source/blender/render/intern/render_types.h
- tests/files/render/integrator/underwater_caustics.blend

</details>



Blender features multiple rendering subsystems designed for different use cases: **Cycles** for physically-based path tracing, **EEVEE** for real-time GPU-accelerated rendering, and the **Compositor** for post-processing and image manipulation. These engines integrate into the Blender core through the draw manager and the render pipeline, consuming data synchronized from the Depsgraph.

### Engine Integration Architecture

Render engines in Blender are managed via a unified interface that abstracts the underlying implementation from the UI and scene data. Engines are typically registered and called through the `DRW` (Draw Manager) for viewport display or the `RE` (Render Engine) API for final frame output. The `RE_pipeline` manages the lifecycle of a render, from initialization to file saving [source/blender/render/intern/pipeline.cc:110-131]().

The following diagram illustrates how different engines interface with the core data and the GPU:

**Diagram: "RenderEngineDataFlow"**
```mermaid
graph TD
    subgraph "CoreDataSpace"
        DNA["DNA_Scene_Data"]
        DEG["Depsgraph_DEG"]
    end

    subgraph "DrawManagerSpace"
        DRW_M["draw_manager.cc"]
        DRW_E["DRW_engine.hh"]
    end

    subgraph "EngineEntities"
        EEVEE["EEVEE_Engine"]
        CYC["Cycles_External_Engine"]
        COMP["Compositor_Engine"]
    end

    DNA --> DEG
    DEG -->|"Sync"| EEVEE
    DEG -->|"Sync"| CYC
    
    DRW_M --> DRW_E
    DRW_E --> EEVEE
    DRW_E -->|"RE_EXTERNAL"| CYC
    
    EEVEE -->|"RenderBuffers"| COMP
    CYC -->|"RenderPasses"| COMP
    
    COMP -->|"FinalPixels"| GPU["GPU_Texture / ImBuf"]
```
Sources: [source/blender/render/intern/compositor.cc:27-29](), [source/blender/draw/engines/compositor/compositor_engine.cc:25-27]()

---

### Cycles Render Engine

Cycles is Blender's production-grade path tracer. It operates by synchronizing Blender's internal data into its own internal scene graph. It supports multiple hardware backends including CUDA, OptiX, HIP, Metal, and OneAPI [intern/cycles/blender/addon/properties.py:174-181]().

*   **Synchronization:** Cycles monitors the Depsgraph for updates, mapping Blender IDs to Cycles internal nodes using dedicated mapping structures. It handles complex updates for geometry, materials, and lights based on recalc flags.
*   **Object and Geometry Mapping:** Objects are synchronized by evaluating modifiers, determining if geometry changes or transform updates require re-dicing for adaptive subdivision.
*   **Kernel and Integration:** The rendering kernel handles path tracing, volume integration, and SVM (Shader Virtual Machine) evaluation. It uses specialized sampling patterns like Sobol-Burley and Blue Noise.

**Diagram: "CyclesSceneEntityMapping"**
```mermaid
graph LR
    subgraph "Blender_Entities"
        B_OB["blender::Object"]
        B_ME["blender::Mesh"]
        B_MA["blender::Material"]
    end

    subgraph "Cycles_BlenderSync"
        S_MAP["BlenderSync::object_map"]
        G_MAP["BlenderSync::geometry_map"]
        SH_MAP["BlenderSync::shader_map"]
    end

    subgraph "Cycles_Internal_Scene"
        C_OBJ["ccl::Object"]
        C_GEO["ccl::Geometry"]
        C_SHA["ccl::Shader"]
    end

    B_OB --> S_MAP
    B_ME --> G_MAP
    B_MA --> SH_MAP

    S_MAP -->|"sync_object"| C_OBJ
    G_MAP -->|"sync_mesh"| C_GEO
    SH_MAP -->|"sync_shader"| C_SHA
```
Sources: [intern/cycles/blender/sync.cpp:62-66](), [intern/cycles/blender/sync.cpp:148-160]()

For details, see [Cycles Render Engine](#9.1).

---

### EEVEE Real-time Renderer

EEVEE is a high-quality real-time renderer built on top of Blender's GPU abstraction layer. It is integrated as a draw engine within the `DRW` module.

*   **Architecture:** EEVEE uses a deferred shading approach, managing complex effects through specialized shader modules.
*   **Viewport Integration:** In the 3D Viewport, EEVEE provides immediate feedback by utilizing the `GPU` module's backends, handling geometry extraction and batching for GPU rendering.
*   **Compositor Interaction:** EEVEE can output its render buffers directly to the Viewport Compositor for real-time post-processing.

Sources: [source/blender/editors/space_image/space_image.cc:61-62]()

---

### Compositor

The Compositor is responsible for post-processing render passes. It supports a GPU-accelerated backend for real-time compositing in the 3D Viewport and a CPU-based path for final renders [source/blender/render/intern/pipeline.cc:49-50]().

*   **Result System:** Data is passed between operations using result containers that abstract storage as either a GPU texture or a CPU buffer. Results are reference counted and support implicit sharing to avoid unnecessary copies.
*   **Context Management:** Execution contexts manage the lifecycle of cached GPU and CPU passes, ensuring proper resource cleanup.
*   **Domain and Realization:** Domain management defines the resolution and transformation of the compositing space, handling scaling and transforming inputs to match target domains.
*   **Sequencer Integration:** The compositor is integrated as a modifier for the Video Sequence Editor (VSE), allowing node-based effects on video strips.

**Diagram: "CompositorExecutionLogic"**
```mermaid
graph TD
    subgraph "Execution_Core"
        C_CTX["blender::render::Context"]
        C_DRW["blender::draw::compositor_engine::Context"]
    end

    subgraph "Operations"
        SH_OP["ShaderOperation"]
        RL_OP["RealizeOnDomainOperation"]
        GRP_OP["NodeGroupOperation"]
    end

    subgraph "Data_Storage"
        C_RES["blender::compositor::Result"]
        GPU_TX["gpu::Texture"]
        CPU_BUF["ImBuf_GSpan"]
    end

    C_CTX --> GRP_OP
    C_DRW --> SH_OP
    
    SH_OP -->|"bind_as_texture"| C_RES
    GRP_OP -->|"write_output"| C_RES
    
    C_RES -->|"use_gpu"| GPU_TX
    C_RES -->|"cpu_data"| CPU_BUF
```
Sources: [source/blender/render/intern/pipeline.cc:49-50](), [source/blender/editors/space_node/space_node.cc:32-33]()

For details, see [Compositor](#9.2).

---

### Integration with Scene Data Pipeline

Rendering engines interact with the rest of Blender primarily through the **Depsgraph** and the **Render Pipeline**.

1.  **Data Acquisition:** Engines receive updates when the Depsgraph notifies them of ID changes.
2.  **Pass Management:** Render results are organized into layers and passes for node socket mapping.
3.  **Output Processing:** Final output is handled by nodes that substitute path templates and manage image format settings [source/blender/render/intern/pipeline.cc:107-108]().

**Code Entity Mapping**
| System | Code Identifier | Description |
| :--- | :--- | :--- |
| **Cycles Sync** | `BlenderSync` | Bridges Blender DNA/Depsgraph to Cycles Scene |
| **Compositor Context** | `BKE_compositor` | Manages compositor execution and pass caching [source/blender/render/intern/pipeline.cc:49-50]() |
| **Path Templates** | `bke::path_templates` | Substitutes variables in output file paths [source/blender/render/intern/pipeline.cc:107-108]() |

Sources: [source/blender/render/intern/pipeline.cc:49-50](), [source/blender/render/intern/pipeline.cc:107-108]()

---

# Page: Cycles Render Engine

# Cycles Render Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- intern/cycles/app/cycles_xml.cpp
- intern/cycles/blender/addon/engine.py
- intern/cycles/blender/addon/properties.py
- intern/cycles/blender/addon/ui.py
- intern/cycles/blender/curves.cpp
- intern/cycles/blender/device.cpp
- intern/cycles/blender/geometry.cpp
- intern/cycles/blender/id_map.h
- intern/cycles/blender/image.cpp
- intern/cycles/blender/image.h
- intern/cycles/blender/light.cpp
- intern/cycles/blender/mesh.cpp
- intern/cycles/blender/object.cpp
- intern/cycles/blender/object_cull.cpp
- intern/cycles/blender/object_cull.h
- intern/cycles/blender/particles.cpp
- intern/cycles/blender/pointcloud.cpp
- intern/cycles/blender/python.cpp
- intern/cycles/blender/session.cpp
- intern/cycles/blender/session.h
- intern/cycles/blender/shader.cpp
- intern/cycles/blender/sync.cpp
- intern/cycles/blender/sync.h
- intern/cycles/blender/util.h
- intern/cycles/blender/viewport.cpp
- intern/cycles/blender/viewport.h
- intern/cycles/blender/volume.cpp
- intern/cycles/bvh/build.cpp
- intern/cycles/bvh/bvh2.cpp
- intern/cycles/bvh/hiprt.cpp
- intern/cycles/bvh/hiprt.h
- intern/cycles/device/cpu/device_impl.cpp
- intern/cycles/device/cpu/device_impl.h
- intern/cycles/device/cuda/device_impl.cpp
- intern/cycles/device/cuda/device_impl.h
- intern/cycles/device/cuda/queue.cpp
- intern/cycles/device/cuda/queue.h
- intern/cycles/device/denoise.cpp
- intern/cycles/device/denoise.h
- intern/cycles/device/device.cpp
- intern/cycles/device/device.h
- intern/cycles/device/hip/device_impl.cpp
- intern/cycles/device/hip/device_impl.h
- intern/cycles/device/hip/queue.cpp
- intern/cycles/device/hip/queue.h
- intern/cycles/device/hiprt/device_impl.cpp
- intern/cycles/device/hiprt/device_impl.h
- intern/cycles/device/memory.cpp
- intern/cycles/device/memory.h
- intern/cycles/device/metal/bvh.mm
- intern/cycles/device/metal/device.mm
- intern/cycles/device/metal/device_impl.h
- intern/cycles/device/metal/device_impl.mm
- intern/cycles/device/metal/graphics_interop.mm
- intern/cycles/device/metal/kernel.h
- intern/cycles/device/metal/kernel.mm
- intern/cycles/device/metal/queue.h
- intern/cycles/device/metal/queue.mm
- intern/cycles/device/metal/util.h
- intern/cycles/device/metal/util.mm
- intern/cycles/device/multi/device.cpp
- intern/cycles/device/oneapi/device_impl.cpp
- intern/cycles/device/oneapi/device_impl.h
- intern/cycles/device/oneapi/queue.cpp
- intern/cycles/device/oneapi/queue.h
- intern/cycles/hydra/curves.cpp
- intern/cycles/hydra/mesh.cpp
- intern/cycles/hydra/plugin.cpp
- intern/cycles/hydra/plugin.h
- intern/cycles/hydra/pointcloud.cpp
- intern/cycles/integrator/denoiser.cpp
- intern/cycles/integrator/denoiser.h
- intern/cycles/integrator/denoiser_dlss.cpp
- intern/cycles/integrator/denoiser_gpu.cpp
- intern/cycles/integrator/denoiser_gpu.h
- intern/cycles/integrator/denoiser_oidn.cpp
- intern/cycles/integrator/denoiser_oidn.h
- intern/cycles/integrator/denoiser_oidn_gpu.cpp
- intern/cycles/integrator/denoiser_oidn_gpu.h
- intern/cycles/integrator/denoiser_optix.cpp
- intern/cycles/integrator/denoiser_optix.h
- intern/cycles/integrator/pass_accessor_gpu.cpp
- intern/cycles/integrator/path_trace.cpp
- intern/cycles/integrator/path_trace_work_gpu.cpp
- intern/cycles/integrator/path_trace_work_gpu.h
- intern/cycles/integrator/render_scheduler.cpp
- intern/cycles/integrator/render_scheduler.h
- intern/cycles/kernel/CMakeLists.txt
- intern/cycles/kernel/bake/bake.h
- intern/cycles/kernel/bvh/bvh.h
- intern/cycles/kernel/bvh/intersect_filter.h
- intern/cycles/kernel/bvh/shadow_all.h
- intern/cycles/kernel/bvh/util.h
- intern/cycles/kernel/camera/camera.h
- intern/cycles/kernel/closure/alloc.h
- intern/cycles/kernel/closure/bsdf.h
- intern/cycles/kernel/closure/bsdf_ashikhmin_shirley.h
- intern/cycles/kernel/closure/bsdf_ashikhmin_velvet.h
- intern/cycles/kernel/closure/bsdf_burley.h
- intern/cycles/kernel/closure/bsdf_diffuse.h
- intern/cycles/kernel/closure/bsdf_diffuse_ramp.h
- intern/cycles/kernel/closure/bsdf_hair.h
- intern/cycles/kernel/closure/bsdf_microfacet.h
- intern/cycles/kernel/closure/bsdf_oren_nayar.h
- intern/cycles/kernel/closure/bsdf_sheen.h
- intern/cycles/kernel/closure/bsdf_util.h
- intern/cycles/kernel/closure/bssrdf.h
- intern/cycles/kernel/closure/volume.h
- intern/cycles/kernel/data_arrays.h
- intern/cycles/kernel/data_template.h
- intern/cycles/kernel/device/cpu/bvh.h
- intern/cycles/kernel/device/cpu/globals.h
- intern/cycles/kernel/device/cuda/globals.h
- intern/cycles/kernel/device/gpu/kernel.h
- intern/cycles/kernel/device/hip/globals.h
- intern/cycles/kernel/device/hiprt/bvh.h
- intern/cycles/kernel/device/hiprt/globals.h
- intern/cycles/kernel/device/metal/bvh.h
- intern/cycles/kernel/device/metal/compat.h
- intern/cycles/kernel/device/metal/context_begin.h
- intern/cycles/kernel/device/metal/function_constants.h
- intern/cycles/kernel/device/metal/globals.h
- intern/cycles/kernel/device/metal/kernel.metal
- intern/cycles/kernel/device/oneapi/globals.h
- intern/cycles/kernel/device/optix/bvh.h
- intern/cycles/kernel/device/optix/globals.h
- intern/cycles/kernel/features.h
- intern/cycles/kernel/film/data_passes.h
- intern/cycles/kernel/film/denoising_passes.h
- intern/cycles/kernel/geom/curve_intersect.h
- intern/cycles/kernel/geom/shader_data.h
- intern/cycles/kernel/integrator/guiding.h
- intern/cycles/kernel/integrator/init_from_bake.h
- intern/cycles/kernel/integrator/intersect_shadow.h
- intern/cycles/kernel/integrator/intersect_volume_stack.h
- intern/cycles/kernel/integrator/mnee.h
- intern/cycles/kernel/integrator/path_state.h
- intern/cycles/kernel/integrator/shade_background.h
- intern/cycles/kernel/integrator/shade_dedicated_light.h
- intern/cycles/kernel/integrator/shade_light.h
- intern/cycles/kernel/integrator/shade_surface.h
- intern/cycles/kernel/integrator/shade_volume.h
- intern/cycles/kernel/integrator/shadow_state_template.h
- intern/cycles/kernel/integrator/state.h
- intern/cycles/kernel/integrator/state_flow.h
- intern/cycles/kernel/integrator/state_template.h
- intern/cycles/kernel/integrator/state_util.h
- intern/cycles/kernel/integrator/subsurface.h
- intern/cycles/kernel/integrator/subsurface_random_walk.h
- intern/cycles/kernel/integrator/surface_shader.h
- intern/cycles/kernel/integrator/volume_shader.h
- intern/cycles/kernel/light/distribution.h
- intern/cycles/kernel/light/light.h
- intern/cycles/kernel/light/sample.h
- intern/cycles/kernel/light/tree.h
- intern/cycles/kernel/osl/closures.cpp
- intern/cycles/kernel/osl/closures_setup.h
- intern/cycles/kernel/osl/closures_template.h
- intern/cycles/kernel/osl/osl.h
- intern/cycles/kernel/osl/shaders/CMakeLists.txt
- intern/cycles/kernel/osl/shaders/node_principled_bsdf.osl
- intern/cycles/kernel/osl/shaders/stdcycles.h
- intern/cycles/kernel/svm/bump.h
- intern/cycles/kernel/svm/closure.h
- intern/cycles/kernel/svm/convert.h
- intern/cycles/kernel/svm/displace.h
- intern/cycles/kernel/svm/geometry.h
- intern/cycles/kernel/svm/math.h
- intern/cycles/kernel/svm/node_types.h
- intern/cycles/kernel/svm/node_types_template.h
- intern/cycles/kernel/svm/svm.h
- intern/cycles/kernel/svm/types.h
- intern/cycles/kernel/types.h
- intern/cycles/kernel/util/image_2d.h
- intern/cycles/scene/CMakeLists.txt
- intern/cycles/scene/attribute.cpp
- intern/cycles/scene/attribute.h
- intern/cycles/scene/camera.cpp
- intern/cycles/scene/camera.h
- intern/cycles/scene/devicescene.cpp
- intern/cycles/scene/devicescene.h
- intern/cycles/scene/film.cpp
- intern/cycles/scene/geometry.cpp
- intern/cycles/scene/geometry.h
- intern/cycles/scene/geometry_attributes.cpp
- intern/cycles/scene/geometry_mesh.cpp
- intern/cycles/scene/hair.cpp
- intern/cycles/scene/hair.h
- intern/cycles/scene/image.cpp
- intern/cycles/scene/image.h
- intern/cycles/scene/image_cache.cpp
- intern/cycles/scene/image_cache.h
- intern/cycles/scene/image_loader.h
- intern/cycles/scene/image_oiio.cpp
- intern/cycles/scene/image_oiio.h
- intern/cycles/scene/image_sky.cpp
- intern/cycles/scene/image_sky.h
- intern/cycles/scene/image_vdb.cpp
- intern/cycles/scene/image_vdb.h
- intern/cycles/scene/integrator.cpp
- intern/cycles/scene/integrator.h
- intern/cycles/scene/light.cpp
- intern/cycles/scene/light.h
- intern/cycles/scene/light_tree.cpp
- intern/cycles/scene/mesh.cpp
- intern/cycles/scene/mesh.h
- intern/cycles/scene/mesh_displace.cpp
- intern/cycles/scene/mesh_subdivision.cpp
- intern/cycles/scene/osl.cpp
- intern/cycles/scene/osl.h
- intern/cycles/scene/pass.cpp
- intern/cycles/scene/pointcloud.cpp
- intern/cycles/scene/pointcloud.h
- intern/cycles/scene/scene.cpp
- intern/cycles/scene/scene.h
- intern/cycles/scene/shader.cpp
- intern/cycles/scene/shader.h
- intern/cycles/scene/shader_graph.h
- intern/cycles/scene/shader_nodes.cpp
- intern/cycles/scene/shader_nodes.h
- intern/cycles/scene/svm.cpp
- intern/cycles/scene/svm.h
- intern/cycles/subd/dice.cpp
- intern/cycles/subd/interpolation.cpp
- intern/cycles/test/CMakeLists.txt
- intern/cycles/test/render_graph_finalize_test.cpp
- intern/cycles/test/util_cache_limiter_test.cpp
- intern/cycles/test/util_colorspace_test.cpp
- intern/cycles/test/util_half_test.h
- intern/cycles/test/util_simd_test.cpp
- intern/cycles/util/CMakeLists.txt
- intern/cycles/util/aligned_malloc.cpp
- intern/cycles/util/aligned_malloc.h
- intern/cycles/util/cache_limiter.h
- intern/cycles/util/colorspace.cpp
- intern/cycles/util/colorspace.h
- intern/cycles/util/debug.cpp
- intern/cycles/util/debug.h
- intern/cycles/util/half.h
- intern/cycles/util/image.h
- intern/cycles/util/image_impl.h
- intern/cycles/util/image_maketx.cpp
- intern/cycles/util/image_metadata.cpp
- intern/cycles/util/image_metadata.h
- intern/cycles/util/optimization.h
- intern/cycles/util/types_image.h
- release/darwin/Blender.app/Contents/Info.plist
- release/darwin/Blender.app/Contents/PlugIns/blender-thumbnailer.appex/Contents/Info.plist
- scripts/addons_core/bl_pkg/tests/test_blender_asset_auth.py
- source/blender/blenloader/intern/readfile_tempload.cc
- source/blender/draw/engines/overlay/shaders/overlay_gsplat.bsl.hh
- source/blender/imbuf/IMB_imbuf_enums.h
- source/blender/imbuf/opencolorio/OCIO_matrix.hh
- source/blender/nodes/shader/nodes/node_shader_bsdf_principled.cc
- source/blender/nodes/shader/nodes/node_shader_subsurface_scattering.cc
- tests/files/render/bsdf/cycles_renders/ray_portal.png
- tests/files/render/displacement/cycles_renders/bump_glass.png
- tests/files/render/displacement/cycles_renders/bump_glossy.png
- tests/files/render/displacement/cycles_renders/bump_normal_texture.png
- tests/files/render/gsplat/cycles_renders/gsplat_missing_attr.png
- tests/files/render/gsplat/gsplat_missing_attr.blend
- tests/files/render/hair/cycles_renders/transparent_shadow_hair_colored.png
- tests/files/render/hair/eevee_renders/transparent_shadow_hair_colored.png
- tests/files/render/hair/storm_renders/transparent_shadow_hair_colored.png
- tests/files/render/hair/transparent_shadow_hair_colored.blend
- tests/files/render/image_data_types/cycles_renders/image_cmyk_jpeg.png
- tests/files/render/image_data_types/eevee_renders/image_cmyk_jpeg.png
- tests/files/render/image_data_types/image_cmyk_jpeg.blend
- tests/files/render/image_data_types/textures/image_cmyk_jpeg.jpg
- tests/files/render/image_data_types/workbench_renders/image_cmyk_jpeg.png
- tests/files/render/image_mipmap/cycles_renders/image_mipmap_incomplete_derivs.png
- tests/files/render/image_mipmap/image_mipmap_incomplete_derivs.blend
- tests/files/render/instancing/cycles_renders/instance_bvh2_split_displace.png
- tests/files/render/instancing/eevee_renders/instance_bvh2_split_displace.png
- tests/files/render/instancing/instance_bvh2_split_displace.blend
- tests/files/render/instancing/storm_renders/instance_bvh2_split_displace.png
- tests/files/render/instancing/workbench_renders/instance_bvh2_split_displace.png
- tests/files/render/integrator/underwater_caustics.blend
- tests/files/render/light_linking/cycles_renders/shadow_link_emissive_curves_points.png
- tests/files/render/light_linking/eevee_renders/shadow_link_emissive_curves_points.png
- tests/files/render/light_linking/shadow_link_emissive_curves_points.blend
- tests/files/render/light_linking/storm_hydra_renders/shadow_link_emissive_curves_points.png
- tests/files/render/light_linking/storm_renders/shadow_link_emissive_curves_points.png
- tests/files/render/osl/cycles_renders/osl_dielectric_closures.png
- tests/files/render/osl/osl_dielectric_closures.blend
- tests/files/render/principled_bsdf/cycles_renders/principled_bsdf_emission.png
- tests/files/render/principled_bsdf/cycles_renders/principled_bsdf_thin_subsurface.png
- tests/files/render/principled_bsdf/cycles_renders/principled_bsdf_transmission.png
- tests/files/render/principled_bsdf/principled_bsdf_thin_subsurface.blend
- tests/files/render/reports/cycles_renders/filter_glossy_refraction_45609.png
- tests/files/render/reports/cycles_renders/volume_phase_mix_background_mis_161678.png
- tests/files/render/reports/volume_phase_mix_background_mis_161678.blend
- tests/files/render/shader/cycles_renders/input_vector_bsdf.png
- tests/files/render/shader/eevee_renders/input_vector_bsdf.png
- tests/files/render/shader/input_vector_bsdf.blend
- tests/files/render/sss/cycles_renders/subsurface_random_walk_anisotropy.png
- tests/files/render/sss/eevee_renders/subsurface_random_walk_anisotropy.png
- tests/files/render/sss/subsurface_random_walk_anisotropy.blend

</details>



Cycles is Blender's physically-based production renderer, designed for realistic rendering through path tracing. This page details its architecture, covering scene synchronization, device backends, BVH traversal, integrator kernels, and shader/SVM/OSL evaluation.

## Architecture Overview

Cycles operates by simulating the path of light rays through a scene. The core rendering process involves:

1. **Scene Synchronization**: Transferring Blender's scene data to Cycles' internal data structures.
2. **Device Backends**: Utilizing various hardware (CPU, GPU) for computation.
3. **BVH Traversal**: Efficiently finding ray intersections with scene geometry.
4. **Shader/SVM/OSL Evaluation**: Determining how light interacts with surfaces and volumes using node-based shaders compiled into a Shader Virtual Machine or executed via OSL.

The rendering process is managed by a `Session` object, which orchestrates the `Device` and internal `Scene` components, coordinating rendering tasks and resource management.

```mermaid
graph TD
    B["Blender Scene Data"]
    S["Cycles Scene (Scene *, Shader *, Object *, Mesh *, etc.)"]
    D["Device Backend (CPU, CUDA, HIP, Metal, OptiX, OneAPI)"]
    R["Render Kernels (Integrator, BVH Traversal, Shader Evaluation)"]
    U["User Interaction / UI (Render Settings, Viewport, Preferences)"]

    B -->|Scene Synchronization| S
    S -->|Data Upload, Commands| D
    D -->|Execute Kernels| R
    U -->|Configure| B
    U -->|Configure| D
```

Sources:
* [intern/cycles/blender/session.cpp]()
* [intern/cycles/device/device.h]()
* [intern/cycles/scene/scene.h]()

---

## Scene Synchronization from Blender

The synchronization of Blender's scene data to the Cycles internal representation is performed by the `BlenderSync` class. It monitors Blender's Dependency Graph (`b_depsgraph`) for changes and selectively updates Cycles' scene data structures.

### Key Responsibilities

- **Shader Map**: Caches and synchronizes materials and lights (`shader_map`).
- **Object Map**: Tracks objects' transforms, instancing, and geometry (`object_map`).
- **Geometry Map**: Manages detailed geometry assets like meshes, curves, volumes (`geometry_map`).
- **Procedural and Particle Systems**: Supports special geometry variants.
- **World and Camera Sync**: Updates global scene settings and camera parameters.

### Workflow Highlights

- Changes in Blender IDs (`Material`, `Object`, `Mesh`, `Light`, `World`) trigger marking those objects for recalculation.
- Adaptive subdivision and dicing rates are adjusted based on viewport or rendering contexts.
- Special handling for light emissive surfaces and shader nodes integration.
- Support for baking targets and selection synchronization.

### Synchronization Code Entities

- `BlenderSync::sync_recalc` detects updated data and tags system maps accordingly.
- `BlenderSync::find_shader` retrieves Cycles shader objects for shading updates.
- `shader_map`, `object_map`, `geometry_map` encapsulate update tracking and data conversion logic.

#### Diagram: Cycles Scene Synchronization Flow

```mermaid
graph TD
    BD["Blender Data (b_data, b_scene)"]
    BS["BlenderSync [intern/cycles/blender/sync.h]"]
    SR["BlenderSync::sync_recalc [intern/cycles/blender/sync.cpp:106-109]"]
    SM["shader_map (Materials, Lights)"]
    OM["object_map (Objects, Transforms)"]
    GM["geometry_map (Meshes, Curves, Volumes)"]
    FS["BlenderSync::find_shader [intern/cycles/blender/shader.cpp:48-57]"]
    OCAN["object_can_have_geometry [intern/cycles/blender/object.cpp:84]"]

    BD --> BS
    BS --> SR
    SR -->|tags updated| SM
    SR -->|tags updated| OM
    SR -->|tags updated| GM
    BS --> FS
    SR --> OCAN
```

Sources:
* [intern/cycles/blender/sync.h:32-63]()
* [intern/cycles/blender/sync.cpp:106-178]()
* [intern/cycles/blender/shader.cpp:48-57]()
* [intern/cycles/blender/object.cpp:84-102]()

---

## Device Backends

Cycles supports multiple device backends targeting CPUs and different GPU APIs, allowing flexible rendering on diverse hardware platforms. These backends handle kernel compilation, command queue management, memory allocation, and optionally hardware-accelerated ray tracing.

### Supported Backends

| Backend | Description                          | Implementation File                       |
|---------|------------------------------------|-----------------------------------------|
| CPU     | Multithreaded CPU path-tracer      | `device/cpu/device_impl.cpp`             |
| CUDA    | NVIDIA GPU with CUDA                | `device/cuda/device_impl.cpp`            |
| OptiX   | NVIDIA OptiX ray tracing           | `device/optix/device_impl.cpp`           |
| HIP     | AMD GPU with HIP                   | `device/hip/device_impl.cpp`             |
| HIPRT   | HIP with hardware ray tracing (AMD) | `device/hiprt/device_impl.cpp`           |
| Metal   | Apple Metal GPU backend             | `device/metal/device_impl.mm`             |
| OneAPI  | Intel GPUs with SYCL and Embree    | `device/oneapi/device_impl.cpp`          |

### Common Design

- Each backend inherits from either `Device` or `GPUDevice` base classes.
- Devices manage kernel compilation options, memory transfers, and device-specific ray tracing acceleration structures.
- Some devices support hardware ray tracing using APIs like Embree (OneAPI), HIPRT, or OptiX.
- Backend support is exposed in Blender UI via `enum_device_type` [intern/cycles/blender/addon/properties.py:172-179]().

### Pivotal Classes and Methods

- `OneapiDevice` initializes SYCL queues and manages device memory allocations with USM, handles Embree GPU BVH layouts [device_impl.cpp:40-152]().
- `HIPRTDevice` creates HIPRT context and function table to use hardware-accelerated BVH traversal [device_impl.cpp:110-175]().
- `MetalDevice` creates device queues that dispatch Metal compute shaders and manage kernel execution [queue.mm:24-129]().

#### Diagram: Device Backend Hierarchy and Main Code Entities

```mermaid
graph TD
    subgraph "Device Implementations"
        D["Device [intern/cycles/device/device.h]"]
        GD["GPUDevice [intern/cycles/device/device.h]"]
        OD["OptiXDevice [intern/cycles/device/optix/device_impl.cpp]"]
        HD["HIPDevice [intern/cycles/device/hip/device_impl.cpp]"]
        HRTD["HIPRTDevice [intern/cycles/device/hiprt/device_impl.h]"]
        MD["MetalDevice [intern/cycles/device/metal/device_impl.mm]"]
        OAD["OneapiDevice [intern/cycles/device/oneapi/device_impl.cpp]"]
        CD["CPUDevice [intern/cycles/device/cpu/device_impl.cpp]"]
    end

    D --> GD
    D --> CD
    GD --> OD
    GD --> HD
    GD --> MD
    GD --> OAD
    HD --> HRTD

    MD --> MQ["MetalDeviceQueue [intern/cycles/device/metal/queue.mm:24-25]"]
    OAD -- "Uses" --> SQ["sycl::queue [intern/cycles/device/oneapi/device_impl.cpp:68-75]"]
    OAD -- "Allocates" --> KG["kg_memory_ [intern/cycles/device/oneapi/device_impl.cpp:126-129]"]
    HRTD -- "Uses" --> HC["hiprtContext [intern/cycles/device/hiprt/device_impl.cpp:132]"]
    HRTD -- "Manages" --> HS["hiprtScene [intern/cycles/device/hiprt/device_impl.cpp:168]"]
```

Sources:
* [intern/cycles/blender/addon/properties.py:172-179]()
* [intern/cycles/device/oneapi/device_impl.cpp:52-189]()
* [intern/cycles/device/metal/queue.mm:24-129]()
* [intern/cycles/device/device.h:1]()
* [intern/cycles/device/hiprt/device_impl.h:1]()
* [intern/cycles/device/hiprt/device_impl.cpp:132]()
* [intern/cycles/device/hiprt/device_impl.cpp:168]()

---

## BVH Traversal and Volume Acceleration

Cycles uses bounding volume hierarchies (BVHs) to accelerate ray tracing by efficiently culling large portions of the scene geometry.

### BVH Types and Builds

- BVH layout options include classic BVH2 and Embree-compatible layouts.
- The `get_bvh_layout_mask` method selects the appropriate BVH layout per backend and feature support. For example, OneAPI prefers EmbreeGPU layout if hardware ray tracing is enabled [device_impl.cpp:179-197]().
- The `Geometry::need_build_bvh` method assesses if the BVH needs rebuilding depending on backend and geometry state [scene/geometry.cpp:160-168]().
- HIPRT device exclusively uses its own BVH layout type (`BVH_LAYOUT_HIPRT`) for hardware acceleration [device_impl.cpp:103-106]().

### Volume Octree Traversal

For volume rendering, an optimized hierarchical DDA algorithm performs efficient ray tracing through an octree structure of volume density data.

- The `OctreeTracing` struct [shade_volume.h:150-188]() handles ray traversal in octree space [1, 2), converting rays with negative direction for traversal.
- It maintains current leaf node, active ray segment interval, position and direction within the octree, scale, and octant mask.
- This method avoids the use of stacks for parent nodes to optimize GPU performance.

### Volume Mesh Generation

- The `VolumeMeshBuilder` constructs a mesh proxy from OpenVDB grids defining the volume bounds.
- It applies padding (dilation) around active voxels to generate a padded bounding box for the volume's render domain [scene/volume.cpp:150-211]().

#### Diagram: BVH and Volume Ray Traversal Flow

```mermaid
graph LR
    Ray["Incoming Ray"]
    BVH["BVH Node (AABB or OBB)"]
    Traversal["BVH Traversal Algorithm"]
    Intersection["Intersection Test"]
    Hit["Hit Geometry"]
    Miss["Miss Ray"]

    Ray --> Traversal
    Traversal --> BVH
    BVH --> Intersection
    Intersection -- Hit --> Hit
    Intersection -- Miss --> Miss

    subgraph Volume Ray Tracing
      Octree["Octree Node"]
      OctreeTraversal["OctreeTracing (Hierarchical DDA)"]
      RayVolume["Ray in Octree Space [1, 2)"]
      OctreeTraversal --> Octree
      RayVolume --> OctreeTraversal
    end
```

Sources:
* [intern/cycles/scene/geometry.cpp:160-168]()
* [intern/cycles/kernel/integrator/shade_volume.h:135-188]()
* [intern/cycles/scene/volume.cpp:150-211]()
* [intern/cycles/blender/addon/properties.py:37-39]()

---

## Shader, SVM, and OSL Evaluation

Shaders in Cycles are defined with a node-based system and executed via a Shader Virtual Machine (SVM) or Open Shading Language (OSL) interpreters, depending on the device backend.

### Shader Virtual Machine (SVM)

The SVM compiles shader node graphs into stack machine instructions executed efficiently on both CPU and GPU.

- **Texture Mapping**: Handled by `TextureMapping` class compiling transformations and clamping operations into nodes like `NODE_TEXTURE_MAPPING` and `NODE_MIN_MAX` [scene/shader_nodes.cpp:83-166]().
- **Closures**: BSDF closures are handled by switching over closure types to allocate and process the appropriate data structures [kernel/svm/closure.h:29-91]().
- **Principled BSDF**: Complex closure supporting layers like transparent, coat, sheen layers, including emission, handled via stack data loading and SVM closure setup [kernel/svm/closure.h:93-157]().

### Sampling and Path State

Path tracing uses carefully specified path flags and visibility bits to guide sampling and light transport:

- `PathRayVisibilityFlag` enumerates ray visibility types for camera, diffuse, glossy, volume scatter, shadows, etc. [kernel/types.h:163-193]()
- `PathTraceDimension` defines per-bounce unique indices for random number generations for various integrator events [kernel/types.h:80-131]().
- Sampling patterns available include Sobol-Burley, Tabulated Sobol, Blue-Noise, configurable in the UI [intern/cycles/blender/addon/properties.py:73-120]().

### Open Shading Language (OSL) Support

OSL shaders are supported primarily on CPU backends:

- The `OSLManager` encapsulates shading system initialization, compiling OSL shaders and managing shading groups [scene/osl.cpp:30-60, 140-162]().
- OSL can be used to define custom camera projections and complex shading logic that cannot be easily encoded in SVM.
- OSL shaders interact with Cycles kernel through generated shader groups and bind variables for evaluation during rendering.

#### Diagram: Shading Evaluation Model Bridging Natural Language and Code Entities

```mermaid
graph TD
    NodeGraph["Node-Based Shader Graph"]
    SVMCompiler["SVMCompiler [scene/shader_nodes.cpp]"]
    TextureMapping["TextureMapping::compile (NODE_TEXTURE_MAPPING)"]
    NodeClosures["SVM Closures (e.g. Principled BSDF) [kernel/svm/closure.h]"]
    Kernel["Integrator & Kernel Loop [kernel/integrator/path_trace.cpp]"]
    OSLManager["OSLManager [scene/osl.cpp]"]
    ShaderData["ShaderData structs"]
    Sampler["Sampler (Sobol, Blue-Noise) [kernel/types.h]"]

    NodeGraph --> SVMCompiler
    SVMCompiler --> TextureMapping
    SVMCompiler --> NodeClosures
    NodeClosures --> Kernel
    Sampler -. Used by .-> Kernel
    Kernel --> ShaderData
    OSLManager -. Alternative backend .-> Kernel
```

Sources:
* [intern/cycles/scene/shader_nodes.cpp:80-180]()
* [intern/cycles/kernel/svm/closure.h:29-176]()
* [intern/cycles/kernel/types.h:79-131]()
* [intern/cycles/scene/osl.cpp:40-162]()
* [intern/cycles/blender/addon/properties.py:73-120]()

---

# Summary

The Cycles Render Engine orchestrates complex interactions between Blender scene data and hardware-accelerated rendering backends. It performs intelligent scene synchronization, supports multiple device backends with hardware ray tracing extensions, executes efficient BVH-based ray tracing, and evaluates shaders via the SVM or OSL. This modular design enables Cycles to deliver physically accurate rendering on a broad range of hardware configurations.

# End of Cycles Render Engine Page (9.1)

---

# Page: Compositor

# Compositor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/blender/blenkernel/BKE_compositor.hh
- source/blender/blenkernel/intern/compositor.cc
- source/blender/compositor/CMakeLists.txt
- source/blender/compositor/COM_context.hh
- source/blender/compositor/COM_multi_function_procedure_operation.hh
- source/blender/compositor/COM_node_group_operation.hh
- source/blender/compositor/COM_node_operation.hh
- source/blender/compositor/COM_pixel_operation.hh
- source/blender/compositor/COM_render_context.hh
- source/blender/compositor/COM_result.hh
- source/blender/compositor/COM_scheduler.hh
- source/blender/compositor/COM_shader_operation.hh
- source/blender/compositor/algorithms/COM_algorithm_downsampled_gaussian_blur.hh
- source/blender/compositor/algorithms/intern/convolve.cc
- source/blender/compositor/algorithms/intern/downsampled_gaussian_blur.cc
- source/blender/compositor/algorithms/intern/jump_flooding.cc
- source/blender/compositor/algorithms/intern/smaa.cc
- source/blender/compositor/algorithms/intern/symmetric_separable_blur_variable_size.cc
- source/blender/compositor/cached_resources/COM_cached_mask.hh
- source/blender/compositor/cached_resources/intern/cached_mask.cc
- source/blender/compositor/intern/context.cc
- source/blender/compositor/intern/conversion_operation.cc
- source/blender/compositor/intern/multi_function_procedure_operation.cc
- source/blender/compositor/intern/node_group_operation.cc
- source/blender/compositor/intern/node_operation.cc
- source/blender/compositor/intern/pixel_operation.cc
- source/blender/compositor/intern/realize_on_domain_operation.cc
- source/blender/compositor/intern/render_context.cc
- source/blender/compositor/intern/result.cc
- source/blender/compositor/intern/scene_compositor_effects_operation.cc
- source/blender/compositor/intern/scheduler.cc
- source/blender/compositor/intern/shader_node.cc
- source/blender/compositor/intern/shader_operation.cc
- source/blender/compositor/intern/single_value_node_input_operation.cc
- source/blender/compositor/intern/utilities.cc
- source/blender/compositor/shaders/CMakeLists.txt
- source/blender/compositor/shaders/bsl_shader_linting.cc
- source/blender/compositor/shaders/compositor_downsampled_gaussian_downsample.bsl.hh
- source/blender/compositor/shaders/compositor_downsampled_gaussian_filter.bsl.hh
- source/blender/compositor/shaders/compositor_downsampled_gaussian_reconstruct.bsl.hh
- source/blender/compositor/shaders/compositor_realize_on_domain.glsl
- source/blender/compositor/shaders/infos/compositor_realize_on_domain_infos.hh
- source/blender/compositor/shaders/library/gpu_shader_compositor_store.glsl
- source/blender/compositor/shaders/library/gpu_shader_compositor_store_output.glsl
- source/blender/draw/engines/compositor/compositor_engine.cc
- source/blender/draw/engines/image/image_buffer_cache.hh
- source/blender/gpu/shader_tool/shader_tool.cc
- source/blender/nodes/NOD_composite.hh
- source/blender/nodes/composite/CMakeLists.txt
- source/blender/nodes/composite/nodes/node_composite_blank_image.cc
- source/blender/nodes/composite/nodes/node_composite_blur.cc
- source/blender/nodes/composite/nodes/node_composite_corner_pin.cc
- source/blender/nodes/composite/nodes/node_composite_cryptomatte.cc
- source/blender/nodes/composite/nodes/node_composite_defocus.cc
- source/blender/nodes/composite/nodes/node_composite_depth_combine.cc
- source/blender/nodes/composite/nodes/node_composite_despeckle.cc
- source/blender/nodes/composite/nodes/node_composite_displace.cc
- source/blender/nodes/composite/nodes/node_composite_file_output.cc
- source/blender/nodes/composite/nodes/node_composite_filter.cc
- source/blender/nodes/composite/nodes/node_composite_glare.cc
- source/blender/nodes/composite/nodes/node_composite_image.cc
- source/blender/nodes/composite/nodes/node_composite_keying.cc
- source/blender/nodes/composite/nodes/node_composite_keying_screen.cc
- source/blender/nodes/composite/nodes/node_composite_map_uv.cc
- source/blender/nodes/composite/nodes/node_composite_mask.cc
- source/blender/nodes/composite/nodes/node_composite_mask_to_sdf.cc
- source/blender/nodes/composite/nodes/node_composite_movie_clip.cc
- source/blender/nodes/composite/nodes/node_composite_movie_distortion.cc
- source/blender/nodes/composite/nodes/node_composite_plane_track_deform.cc
- source/blender/nodes/composite/nodes/node_composite_render_layers.cc
- source/blender/nodes/composite/nodes/node_composite_rotate.cc
- source/blender/nodes/composite/nodes/node_composite_scale.cc
- source/blender/nodes/composite/nodes/node_composite_split.cc
- source/blender/nodes/composite/nodes/node_composite_stabilize_2d.cc
- source/blender/nodes/composite/nodes/node_composite_switch_view.cc
- source/blender/nodes/composite/nodes/node_composite_track_position.cc
- source/blender/nodes/composite/nodes/node_composite_transform.cc
- source/blender/nodes/composite/nodes/node_composite_translate.cc
- source/blender/nodes/composite/nodes/node_composite_viewer.cc
- source/blender/render/intern/compositor.cc
- source/blender/sequencer/intern/compositor.cc
- source/blender/sequencer/intern/compositor.hh
- source/blender/sequencer/intern/effects/effect_compositor.cc
- source/blender/sequencer/intern/modifiers/MOD_compositor.cc
- tests/python/compositor_file_output_tests.py

</details>



The Blender Compositor is a node-based post-processing system that operates on render layers, images, and movie clips. It supports two distinct execution backends: a legacy CPU-based tiled compositor and a modern, high-performance GPU-based compositor. The modern system utilizes a graph of operations, a unified domain system for coordinate spaces, and shader-based execution for real-time viewport compositing and final renders [source/blender/render/intern/compositor.cc:81-124]().

## Operation Graph and Execution

The compositor transforms a `bNodeTree` into an internal operation graph. Each node in the tree corresponds to one or more `Operation` objects managed via `Context`, which handles resource allocation, device selection (CPU/GPU), and domain resolution [source/blender/render/intern/compositor.cc:68-124]().

### Key Classes and Data Flow

*   **`blender::compositor::Context`**: The central state manager for an execution pass. It provides access to the scene, render data, and the GPU texture pool [source/blender/compositor/COM_context.hh:44-46](). Subclasses like `render::Context` and `draw::compositor_engine::Context` integrate the compositor with the render pipeline and the 3D viewport respectively [source/blender/render/intern/compositor.cc:68-93](); [source/blender/draw/engines/compositor/compositor_engine.cc:47-65]().
*   **`blender::compositor::Result`**: Represents the computed value of an operation output. It can store single values (e.g., float, color, or IDs like `Object` or `Image`) or 2D images [source/blender/compositor/COM_result.hh:53-78](). Image data is stored as a `gpu::Texture` on the GPU or a `GSpan` on the CPU [source/blender/compositor/COM_result.hh:86-94](). Results are reference-counted and managed via `ImplicitSharingPtr` [source/blender/compositor/COM_result.hh:155-160]().
*   **`blender::compositor::Operation`**: The base unit of work, linked via inputs and results [source/blender/compositor/COM_node_operation.hh:44-47]().
*   **`blender::compositor::ShaderOperation`**: A specialized operation executing a GPU material by collapsing a compile unit of nodes into a single compute shader pass [source/blender/compositor/intern/shader_operation.cc:50-58]().
*   **`blender::compositor::MultiFunctionProcedureOperation`**: Executes node logic on the CPU using the `MultiFunction` framework [source/blender/compositor/intern/multi_function_procedure_operation.cc:50-60]().

### Execution Flow Diagram

**System Translation: Node Tree to Operation Graph**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserNode["bNode (Blur Node)"]
        Tree["bNodeTree (Compositing)"]
    end

    subgraph "CodeEntitySpace"
        NodeTree["bNodeTree"] -- "translated by" --> Context["blender::compositor::Context"]
        Context -- "instantiates" --> Op["blender::compositor::Operation"]
        Op -- "produces" --> Result["blender::compositor::Result"]
        Result -- "wraps" --> Tex["gpu::Texture"]
        
        ShaderOp["blender::compositor::ShaderOperation"] -- "calls" --> GPUMat["GPU_material_from_callbacks"]
        GPUMat -- "generates" --> GLSL["Compute Shader"]
    end

    UserNode -.-> NodeTree
    Tree -.-> NodeTree
```
Sources: [source/blender/compositor/COM_context.hh:44-46](), [source/blender/compositor/COM_result.hh:138-160](), [source/blender/compositor/intern/shader_operation.cc:50-58](), [source/blender/compositor/COM_result.hh:86-94](), [source/blender/compositor/intern/multi_function_procedure_operation.cc:50-60]()

Sources: [source/blender/render/intern/compositor.cc:68-124](), [source/blender/compositor/COM_context.hh:44-46](), [source/blender/compositor/COM_result.hh:53-160](), [source/blender/compositor/intern/shader_operation.cc:50-58]()

## Result and Domain System

The compositor uses a `Domain` system to handle different resolutions, offsets, and transformations across the node graph [source/blender/compositor/COM_domain.hh:52-65]().

### The Domain
A `Domain` defines the virtual compositing space for a `Result`, containing:
*   **`display_size`**: The resolution of the display window [source/blender/compositor/COM_domain.hh:54-55]().
*   **`data_size`**: The actual resolution of the pixel data [source/blender/compositor/COM_domain.hh:56-57]().
*   **`data_offset`**: The offset of the data window relative to the display window [source/blender/compositor/COM_domain.hh:58-59]().
*   **`transformation`**: A 3x3 matrix representing spatial transformations applied to the domain [source/blender/compositor/COM_domain.hh:61-62]().

### Realization
When an operation requires an input to be in a specific domain, `RealizeOnDomainOperation` is invoked [source/blender/compositor/intern/realize_on_domain_operation.cc:29-32](). This operation handles coordinate mapping, interpolation (Nearest, Bilinear, Bicubic), and boundary extension [source/blender/compositor/intern/realize_on_domain_operation.cc:62-161]().

Sources: [source/blender/compositor/COM_domain.hh:52-65](), [source/blender/compositor/intern/realize_on_domain_operation.cc:29-161]()

## Shader-Based Operations

Modern compositor operations are implemented using the GPU. Simple per-pixel operations are collapsed into a single `ShaderOperation` [source/blender/compositor/intern/shader_operation.cc:50-58]().

### Shader Compilation and Binding
`ShaderOperation` uses the `GPUMaterial` system to generate GLSL compute code from a compile unit of nodes [source/blender/compositor/intern/shader_operation.cc:50-58](), [source/blender/compositor/intern/shader_operation.cc:126-139]().

**Data Mapping for Shaders**
| Compositor Entity | GPU Resource | Implementation Detail |
| :--- | :--- | :--- |
| `Result` (Image) | `image2D` / `sampler2D` | Bound via `bind_as_image` or `bind_as_texture` [source/blender/compositor/intern/shader_operation.cc:113-124]() |
| `Result` (Value) | `uniform` | Stored in variants or 1x1 textures [source/blender/compositor/COM_result.hh:163-183]() |
| `bNode` Storage | `Uniform Buffer` | Node settings passed via UBOs [source/blender/compositor/intern/shader_operation.cc:90-97]() |

Sources: [source/blender/compositor/intern/shader_operation.cc:50-139](), [source/blender/compositor/COM_result.hh:163-183]()

## Integration with Pipeline

The compositor integrates into three main subsystems: the Render Pipeline, the Viewport (Draw Engine), and the Sequencer [source/blender/render/intern/compositor.cc:141-218](); [source/blender/draw/engines/compositor/compositor_engine.cc:101-184](); [source/blender/sequencer/intern/modifiers/MOD_compositor.cc:77-185]().

### Render Pipeline Integration
During final renders, `render::Context` manages execution and writes outputs back to the `RenderResult` via `write_output_image` [source/blender/render/intern/compositor.cc:141-213]().

### Viewport Compositor
`compositor_engine::Context` runs the compositor in the 3D viewport, binding results directly to the viewport's color texture using specialized output shaders [source/blender/draw/engines/compositor/compositor_engine.cc:47-184]().

### Sequencer (VSE) Integration
The Sequencer applies compositor node groups as modifiers via `CompositorModifierContext`, mapping VSE data to compositor results [source/blender/sequencer/intern/modifiers/MOD_compositor.cc:77-185]().

**Pipeline Integration Diagram**
```mermaid
graph LR
    subgraph "Engines"
        RE["RE_engine_render"]
        DRW["DRW_engine_compositor"]
        SEQ["SEQ_modifier_compositor"]
    end

    subgraph "CompositorContexts"
        RenderCtx["blender::render::Context"]
        DrawCtx["blender::draw::compositor_engine::Context"]
        SeqMod["SequencerCompositorModifierData"]
    end

    RE --> RenderCtx
    DRW --> DrawCtx
    SEQ --> SeqMod

    RenderCtx -- "writes to" --> RR["RenderResult"]
    DrawCtx -- "writes to" --> ViewportTex["GPUTexture (color)"]
    SeqMod -- "provides" --> RNA["PointerRNA Properties"]
```
Sources: [source/blender/render/intern/compositor.cc:141-218](), [source/blender/draw/engines/compositor/compositor_engine.cc:47-184](), [source/blender/sequencer/intern/modifiers/MOD_compositor.cc:77-185]()

---

# Page: Animation and Rigging

# Animation and Rigging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/blender/animrig/ANIM_action.hh
- source/blender/animrig/ANIM_action_iterators.hh
- source/blender/animrig/ANIM_action_legacy.hh
- source/blender/animrig/ANIM_animdata.hh
- source/blender/animrig/intern/action.cc
- source/blender/animrig/intern/action_iterators.cc
- source/blender/animrig/intern/action_iterators_test.cc
- source/blender/animrig/intern/action_legacy.cc
- source/blender/animrig/intern/action_legacy_test.cc
- source/blender/animrig/intern/action_test.cc
- source/blender/animrig/intern/animdata.cc
- source/blender/animrig/intern/keyframing.cc
- source/blender/animrig/intern/pose.cc
- source/blender/blenkernel/BKE_animsys.hh
- source/blender/blenkernel/BKE_fcurve.hh
- source/blender/blenkernel/BKE_fcurve_driver.h
- source/blender/blenkernel/intern/action_bones.cc
- source/blender/blenkernel/intern/action_mirror.cc
- source/blender/blenkernel/intern/anim_data.cc
- source/blender/blenkernel/intern/anim_sys.cc
- source/blender/blenkernel/intern/fcurve.cc
- source/blender/blenkernel/intern/fcurve_driver.cc
- source/blender/blenkernel/intern/fmodifier.cc
- source/blender/blenlib/BLI_listbase.hh
- source/blender/editors/animation/anim_draw_test.cc
- source/blender/editors/animation/fmodifier_ui.cc
- source/blender/editors/animation/keyingsets.cc
- source/blender/editors/armature/armature_add.cc
- source/blender/editors/armature/armature_naming.cc
- source/blender/editors/armature/armature_ops.cc
- source/blender/editors/armature/armature_relations.cc
- source/blender/editors/curve/editcurve.cc
- source/blender/editors/interface/interface_ops_test.cc
- source/blender/editors/interface/templates/interface_template_preview.cc
- source/blender/editors/space_graph/graph_buttons.cc
- source/blender/editors/space_graph/graph_draw.cc
- source/blender/makesdna/DNA_anim_enums.h
- source/blender/makesdna/DNA_anim_types.h
- source/blender/python/intern/bpy_rna_driver.cc

</details>



This page provides a high-level overview of Blender's animation and rigging subsystems. It covers the data structures that store animation (`bAction`, `FCurve`), the evaluation pipeline driven by the dependency graph (`Depsgraph`), and the rigging systems (`Armature`, `bPoseChannel`) that allow for complex character deformation and movement.

As a PARENT page, this document outlines the high-level architecture and links to child pages for deep technical details:
- For data models, keyframing, and channel filtering, see [Animation Data and Actions](#10.1).
- For dependency graph evaluation and DAG construction, see [Dependency Graph](#10.2).
- For armature data, pose evaluation, and transform tools, see [Armatures, Posing and Objects](#10.3).

---

## Core Animation Data Model

Blender's animation system is built around the `AnimData` (`adt`) structure. Any ID data-block that can be animated (Objects, Materials, Lights, etc.) contains a pointer to an `AnimData` block [source/blender/blenkernel/intern/anim_data.cc:93-105](). This block serves as the central hub for an ID's animation, linking it to Actions, Drivers, and NLA tracks.

### Key Entities

| Entity | Code Symbol | Description |
| :--- | :--- | :--- |
| **Animation Data** | `AnimData` | The container for all animation-related data for a specific ID [source/blender/blenkernel/intern/anim_data.cc:115-128](). |
| **Action** | `bAction` | A reusable data-block containing animation channels (`FCurve`) or layered strip data [source/blender/blenkernel/intern/anim_data.cc:135-162](). |
| **F-Curve** | `FCurve` | Represents the animation of a single RNA property over time using keyframes [source/blender/blenkernel/intern/fcurve.cc:66-71](). |
| **Keyframe** | `BezTriple` | A point in time with a value and handles for interpolation. |
| **F-Modifier** | `FModifier` | Modifiers applied to F-Curves for procedural repetition, noise, or extrapolation [source/blender/blenkernel/BKE_fcurve.hh:147-159](). |

For details on the data structures and the keyframing API, see [Animation Data and Actions](#10.1).

Sources: [source/blender/blenkernel/intern/anim_data.cc:69-131](), [source/blender/blenkernel/intern/fcurve.cc:66-118](), [source/blender/blenkernel/BKE_fcurve.hh:147-159]().

---

## Evaluation Pipeline

The animation evaluation pipeline calculates the state of the scene at any given time. This process is driven by the **Dependency Graph (Depsgraph)**, which ensures that data-blocks are updated in the correct order based on their relationships. Evaluation is triggered by changes in the scene frame or data edits via tagging [source/blender/blenkernel/intern/anim_data.cc:157-160]().

### Code-to-Entity Mapping: Evaluation Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        Time["Current Frame / Scrubbing"]
        AnimEval["Animation Evaluation"]
        RigEval["Rigging/Pose Evaluation"]
    end

    subgraph "Code Entity Space"
        DEG["DEG_id_tag_update(ID_RECALC_ANIMATION)"]
        Animsys["BKE_animsys_eval_context_construct()"]
        DriverMap["BKE_animdata_build_driver_target_map()"]
        ActionFix["BKE_action_fix_paths_rename()"]
    end

    Time --> DEG
    DEG --> Animsys
    AnimEval --> Animsys
    Animsys --> DriverMap
    RigEval --> ActionFix
```

For details on how Blender builds the dependency graph and schedules updates, see [Dependency Graph](#10.2).

Sources: [source/blender/blenkernel/intern/anim_data.cc:153-161](), [source/blender/blenkernel/BKE_animsys.hh:50-64](), [source/blender/editors/armature/armature_relations.cc:160-163]().

---

## Rigging and Armatures

Rigging revolves around the `bArmature` object and its associated pose data. Armatures consist of `EditBone` (static definition used in Edit Mode) and `bPoseChannel` (runtime animated state) [source/blender/editors/armature/armature_add.cc:65-104]().

### Armature and Pose Components

*   **Bones:** Defined as `Bone` for the rest state and `bPoseChannel` for the evaluated pose state.
*   **Edit Bones:** `EditBone` structures are used exclusively in Edit Mode for defining the rig hierarchy and rest positions [source/blender/editors/armature/armature_add.cc:65-104]().
*   **Constraints:** Logic layers that modify bone transforms (e.g., IK, Action constraints). Constraints are evaluated during the pose update cycle and handle path remapping on rename [source/blender/editors/armature/armature_relations.cc:74-128]().
*   **Bone Collections:** Groups for organizing and controlling visibility and assignments of edit bones [source/blender/editors/armature/armature_add.cc:125-127]().

For details on pose evaluation, bone tools, object relations, and transforms, see [Armatures, Posing and Objects](#10.3).

Sources: [source/blender/editors/armature/armature_add.cc:65-130](), [source/blender/editors/armature/armature_relations.cc:74-128]().

---

## Animation Editors and UI

The animation system is exposed through specialized editors such as the Graph Editor (`SPACE_GRAPH`), Dopesheet (`SPACE_ACTION`), and NLA Editor (`SPACE_NLA`) [source/blender/editors/animation/fmodifier_ui.cc:61-78]().

### Code-to-Entity Mapping: Animation Context and Modifiers

```mermaid
graph LR
    subgraph "UI Space"
        Graph["SpaceGraph (Graph Editor)"]
        Nla["SpaceNla (NLA Editor)"]
    end

    subgraph "Abstraction Layer"
        GraphContext["ANIM_graph_context_fcurve()"]
        NlaContext["ANIM_nla_context_strip()"]
    end

    subgraph "Data Layer"
        FCurve["FCurve"]
        Modifiers["ListBaseT<FModifier>"]
        Strip["NlaStrip"]
    end

    Graph --> GraphContext
    Nla --> NlaContext
    GraphContext --> FCurve
    FCurve --> Modifiers
    NlaContext --> Strip
    Strip --> Modifiers
```

Sources: [source/blender/editors/animation/fmodifier_ui.cc:61-78](), [source/blender/editors/space_graph/graph_buttons.cc:97-105]().

---

## Python API Integration

The animation system is heavily exposed to Python via RNA:
*   **Action Management:** Scripts manage Actions through data collections and assignment helpers [source/blender/blenkernel/intern/anim_data.cc:135-162]().
*   **Path Resolution:** Animation data uses RNA paths parsed via `ParsedRNAPath` to identify properties [source/blender/blenkernel/intern/fcurve.cc:174-200]().
*   **Keying Sets:** The `KeyingSet` and `KS_Path` systems allow grouping multiple properties for batch keyframe insertion [source/blender/blenkernel/intern/anim_sys.cc:87-133]().

Sources: [source/blender/blenkernel/intern/anim_data.cc:135-162](), [source/blender/blenkernel/intern/fcurve.cc:174-200](), [source/blender/blenkernel/intern/anim_sys.cc:87-133]().

---

# Page: Animation Data and Actions

# Animation Data and Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- doc/python_api/examples/bpy.types.Menu.1.py
- pyproject.toml
- scripts/addons_core/io_mesh_uv_layout/export_uv_svg.py
- scripts/addons_core/io_scene_fbx/encode_bin.py
- scripts/addons_core/io_scene_fbx/fbx2json.py
- scripts/addons_core/io_scene_fbx/fbx_utils_threading.py
- scripts/addons_core/io_scene_fbx/json2fbx.py
- scripts/addons_core/io_scene_fbx/parse_fbx.py
- scripts/addons_core/ui_translate/update_addon.py
- scripts/modules/bpy/path.py
- scripts/modules/bpy_extras/anim_utils.py
- scripts/presets/sequencer/text_style/Corner_Title.py
- scripts/presets/sequencer/text_style/Main_Title.py
- scripts/presets/sequencer/text_style/Subtitle.py
- scripts/startup/bl_operators/anim.py
- scripts/startup/bl_operators/presets.py
- scripts/startup/bl_ui/space_console.py
- scripts/startup/bl_ui/space_dopesheet.py
- scripts/startup/bl_ui/space_graph.py
- scripts/startup/bl_ui/space_nla.py
- source/blender/animrig/ANIM_action.hh
- source/blender/animrig/ANIM_action_iterators.hh
- source/blender/animrig/ANIM_action_legacy.hh
- source/blender/animrig/ANIM_animdata.hh
- source/blender/animrig/ANIM_keyframing.hh
- source/blender/animrig/ANIM_nla.hh
- source/blender/animrig/intern/action.cc
- source/blender/animrig/intern/action_iterators.cc
- source/blender/animrig/intern/action_iterators_test.cc
- source/blender/animrig/intern/action_legacy.cc
- source/blender/animrig/intern/action_legacy_test.cc
- source/blender/animrig/intern/action_test.cc
- source/blender/animrig/intern/animdata.cc
- source/blender/animrig/intern/keyframing.cc
- source/blender/animrig/intern/keyframing_auto.cc
- source/blender/animrig/intern/nla.cc
- source/blender/animrig/intern/pose.cc
- source/blender/blenkernel/BKE_animsys.hh
- source/blender/blenkernel/BKE_fcurve.hh
- source/blender/blenkernel/BKE_fcurve_driver.h
- source/blender/blenkernel/BKE_scene_context.hh
- source/blender/blenkernel/intern/action_bones.cc
- source/blender/blenkernel/intern/action_mirror.cc
- source/blender/blenkernel/intern/anim_data.cc
- source/blender/blenkernel/intern/anim_sys.cc
- source/blender/blenkernel/intern/fcurve.cc
- source/blender/blenkernel/intern/fcurve_driver.cc
- source/blender/blenkernel/intern/fmodifier.cc
- source/blender/blenkernel/intern/scene_context.cc
- source/blender/blenlib/BLI_listbase.hh
- source/blender/depsgraph/intern/eval/deg_eval_runtime_backup_animation.cc
- source/blender/editors/animation/anim_channels_defines.cc
- source/blender/editors/animation/anim_channels_edit.cc
- source/blender/editors/animation/anim_convert.cc
- source/blender/editors/animation/anim_deps.cc
- source/blender/editors/animation/anim_draw.cc
- source/blender/editors/animation/anim_draw_test.cc
- source/blender/editors/animation/anim_filter.cc
- source/blender/editors/animation/anim_ops.cc
- source/blender/editors/animation/fmodifier_ui.cc
- source/blender/editors/animation/keyframes_general.cc
- source/blender/editors/animation/keyframes_general_intern.hh
- source/blender/editors/animation/keyframes_general_test.cc
- source/blender/editors/animation/keyframing.cc
- source/blender/editors/animation/keyingsets.cc
- source/blender/editors/armature/armature_add.cc
- source/blender/editors/armature/armature_naming.cc
- source/blender/editors/armature/armature_ops.cc
- source/blender/editors/armature/armature_relations.cc
- source/blender/editors/curve/editcurve.cc
- source/blender/editors/interface/eyedroppers/eyedropper_datablock.cc
- source/blender/editors/interface/eyedroppers/eyedropper_depth.cc
- source/blender/editors/interface/interface_ops_test.cc
- source/blender/editors/interface/templates/interface_template_preview.cc
- source/blender/editors/space_action/action_draw.cc
- source/blender/editors/space_buttons/buttons_ops.cc
- source/blender/editors/space_graph/graph_buttons.cc
- source/blender/editors/space_graph/graph_draw.cc
- source/blender/editors/space_nla/nla_buttons.cc
- source/blender/makesdna/DNA_anim_enums.h
- source/blender/makesdna/DNA_anim_types.h
- source/blender/makesrna/intern/rna_action.cc
- source/blender/makesrna/intern/rna_fcurve.cc
- source/blender/makesrna/rna_cleanup/rna_update.sh
- source/blender/nodes/composite/nodes/node_composite_channel_key.cc
- source/blender/nodes/geometry/nodes/node_geo_bone_info.cc
- source/blender/nodes/geometry/nodes/node_geo_grid_dilate_erode.cc
- source/blender/nodes/geometry/nodes/node_geo_mesh_bevel.cc
- source/blender/nodes/geometry/nodes/node_geo_rename_attribute.cc
- source/blender/python/intern/bpy_rna_driver.cc
- source/blender/python/intern/bpy_utils_units.cc
- tests/files/animation/remap_action.blend
- tests/python/bl_animation_action.py
- tests/python/bl_animation_fcurves.py
- tests/python/bl_animation_keyframing.py
- tests/python/bl_animation_nla_strip.py
- tests/python/bl_pose_assets.py

</details>



This page details Blender's animation data model, focusing on Actions, F-Curves, and the NLA (Non-Linear Animation) system. It covers how animation data is structured, the API for keyframing, the animation evaluation pipeline, and the role of the `animrig` module in managing this data.

## Animation Data Model Overview

Blender's animation system is built around several core data structures: `AnimData`, `bAction`, `FCurve`, and `NlaTrack`. These structures work together to define, store, and apply animation to various data-blocks (`ID`s) within Blender.

At the highest level, an `ID` (e.g., an `Object`, `Material`, `Light`) can have an associated `AnimData` block. This `AnimData` block acts as a container for all animation-related information for that `ID`.

The `AnimData` block can hold:
*   An active `bAction` (or `animrig::Action` in the modern C++ API).
*   A list of `NlaTrack`s, which are used for non-linear animation blending.
*   A list of `FCurve`s that act as drivers, allowing properties to be animated based on other properties or external data.

### AnimData

The `AnimData` structure (`DNA_anim_types.h`) is the central hub for animation on any `ID` data-block. Not all `ID` types can have `AnimData`; this is checked by `id_type_can_have_animdata()` [source/blender/blenkernel/intern/anim_data.cc:69-76]() and `id_can_have_animdata()` [source/blender/blenkernel/intern/anim_data.cc:78-91](). If an `ID` can have `AnimData`, it is typically stored immediately after the `ID` block itself, following the `IdAdtTemplate` pattern [source/blender/blenkernel/intern/anim_data.cc:93-105]().

The `BKE_animdata_ensure_id()` function [source/blender/blenkernel/intern/anim_data.cc:107-131]() is responsible for allocating and attaching an `AnimData` block to an `ID` if one doesn't already exist.

### Actions, Layers, and Slots

An `bAction` represents a reusable animation sequence. The modern `animrig::Action` class provides a wrapper around the legacy `bAction` structure.

Actions are structured with layers, strips, and slots:
*   **`ActionLayer`**: A container for `ActionStrip`s, allowing for hierarchical organization of animation [source/blender/blenkernel/intern/action.cc:180-186]().
*   **`ActionStrip`**: Represents a segment of animation within a layer. The primary type is `KEYFRAME` [source/blender/makesdna/DNA_action_types.h:45-58]().
*   **`ActionSlot`**: Defines a target for animation within an `Action`. It specifies the `ID` type it's intended for (e.g., `OBJECT`, `LIGHT`). `ActionSlot` handles are used to associate an `AnimData` block with a specific animation target within the action [source/blender/blenkernel/intern/anim_data.cc:235-240]().
*   **`ActionChannelbag`**: A container within a strip that holds the actual `FCurve`s for a specific slot [source/blender/makesdna/DNA_action_types.h:46-46]().

Sources:
* [source/blender/blenkernel/intern/anim_data.cc:69-131]()
* [source/blender/makesdna/DNA_action_types.h:42-66]()
* [source/blender/blenkernel/intern/action.cc:127-207]()

### Data Structure Relationships

The following diagram bridges the natural language concepts to the specific C++ entities and DNA structures used in the animation system.

```mermaid
graph TD
    subgraph "DNA_Entity_Space"
        ID["ID (DNA_ID.h)"] -- "adt" --> ADT["AnimData (DNA_anim_types.h)"]
        ADT -- "action" --> bAct["bAction (DNA_action_types.h)"]
        ADT -- "drivers" --> FCD["ListBase_drivers (FCurve)"]
        ADT -- "nla_tracks" --> NLT["ListBase_nla_tracks (NlaTrack)"]
        bAct -- "layer_array" --> AL["ActionLayer"]
        AL -- "strip_array" --> AS["ActionStrip"]
        AS -- "channelbag_array" --> ACB["ActionChannelbag"]
        ACB -- "curves" --> FC["ListBase_curves (FCurve)"]
    end

    subgraph "animrig_Module_Space"
        bAct -- "wrap()" --> AR_Act["animrig::Action"]
        AL -- "wrap()" --> AR_Lay["animrig::Layer"]
        AS -- "wrap()" --> AR_Str["animrig::Strip"]
        ACB -- "wrap()" --> AR_CB["animrig::Channelbag"]
    end

    AR_Act -.->|"Manages"| AR_Lay
    AR_Lay -.->|"Contains"| AR_Str
    AR_Str -.->|"Contains"| AR_CB
```
**Diagram: Animation Data Structure Relationships**

Sources:
* [source/blender/blenkernel/intern/anim_data.cc:93-105]()
* [source/blender/blenkernel/intern/anim_data.cc:235-240]()
* [source/blender/blenkernel/intern/action.cc:127-207]()
* [source/blender/makesdna/DNA_action_types.h:42-66]()

## Keyframing API

Blender provides a comprehensive API for inserting and modifying keyframes.

### Keyframe Insertion Pipeline

The `insert_key_with_keyingset()` function [source/blender/editors/animation/keyframing.cc:177-240]() is the primary entry point for UI-driven keyframing. It utilizes the `animrig` namespace to apply keying sets.

The process involves:
1.  **Context Resolution**: Determining the active scene and object [source/blender/editors/animation/keyframing.cc:179-184]().
2.  **Mode Management**: If in edit mode, it may temporarily switch to object mode via `ed::object::mode_set()` to ensure correct property evaluation [source/blender/editors/animation/keyframing.cc:192-195]().
3.  **Application**: Applying the keying set via `animrig::apply_keyingset()` with `ModifyKeyMode::INSERT` [source/blender/editors/animation/keyframing.cc:198-199]().
4.  **Update**: Tagging the ID for recalculation via `DEG_id_tag_update()` and adding notifiers [source/blender/editors/animation/keyframing.cc:221-223]().

### Low-Level Keyframe Operations

*   **`ED_keyframes_add()`**: Handles the allocation of new keyframes (`BezTriple`) within an `FCurve`, setting default handles to `HD_AUTO_ANIM` [source/blender/editors/animation/keyframing.cc:123-145]().
*   **`update_autoflags_fcurve()`**: Resolves the RNA path for an F-Curve and updates its internal flags (e.g., cycle-aware) [source/blender/editors/animation/keyframing.cc:87-119]().

Sources:
* [source/blender/editors/animation/keyframing.cc:87-145]()
* [source/blender/editors/animation/keyframing.cc:177-240]()

```mermaid
graph TD
    Op["Operator: ANIM_OT_keyframe_insert"] --> IKS["insert_key_with_keyingset (keyframing.cc)"]
    IKS --> AKS["animrig::apply_keyingset (ANIM_keyframing.hh)"]
    AKS --> FK["animrig::fcurve_find_or_create (ANIM_fcurve.hh)"]
    FK --> EKA["ED_keyframes_add (keyframing.cc)"]
    EKA --> Mem["MEM_realloc_zeroed(fcu->bezt)"]
    IKS --> Tag["DEG_id_tag_update(ID_RECALC_ANIMATION)"]
```
**Diagram: Keyframe Insertion Code Path**

Sources:
* [source/blender/editors/animation/keyframing.cc:123-145]()
* [source/blender/editors/animation/keyframing.cc:177-240]()
* [source/blender/blenkernel/intern/anim_data.cc:156-162]()

## Animation Context and Filtering

The animation editors use a filtering system to provide an abstraction between animation data sources and tools.

### AnimContext (`bAnimContext`)

The `bAnimContext` structure acts as a bridge between the Blender context and animation-specific data. `ANIM_active_action_from_area()` [source/blender/editors/animation/anim_filter.cc:104-152]() determines the action being edited based on the editor mode (e.g., `SACTCONT_ACTION` for the Action Editor or `SACTCONT_SHAPEKEY` for shape keys).

The `actedit_get_context()` function [source/blender/editors/animation/anim_filter.cc:178-220]() populates the `bAnimContext` with relevant data based on the `SpaceAction` mode. This includes setting the `dopesheet_mode`, `datatype`, and `data` pointers, as well as initializing filters.

### Channel Selection and Pose Management

In the context of armatures, selection is managed via the `animrig` namespace.
*   **Selection**: `animrig::bone_select()` and `animrig::bone_deselect()` are the primary functions for modifying pose bone selection states [source/blender/editors/armature/pose_select.cc:71-88]().
*   **Visibility**: Visibility checks for bones are performed using `animrig::bone_is_visible()` [source/blender/editors/armature/armature_add.cc:154-157]().

The `DopesheetFilterPopoverBase` class in Python [scripts/startup/bl_ui/space_dopesheet.py:53-169]() defines common filtering options for animation editors, including filtering by selection, hidden elements, and various data types (scenes, objects, armatures, etc.). These filters are applied to the `dopesheet` property of the `SpaceDopeSheet` data.

Sources:
* [source/blender/editors/animation/anim_filter.cc:104-220]()
* [scripts/startup/bl_ui/space_dopesheet.py:53-169]()

```mermaid
graph TD
    UserInteraction["User Interaction (e.g., Dopesheet Editor)"] --> UI_Filter_Props["UI Properties (bpy.types.DopeSheet.show_only_selected, etc.)"]
    UI_Filter_Props --> DopesheetFilterPopoverBase["Python: DopesheetFilterPopoverBase.draw_generic_filters (space_dopesheet.py)"]
    DopesheetFilterPopoverBase --> bAnimContext_Filters["bAnimContext.filters (C++)"]
    bAnimContext_Filters --> ANIM_animdata_filter["ANIM_animdata_filter (anim_filter.cc)"]
    ANIM_animdata_filter --> bAnimListElem_Generation["Filtered bAnimListElem List"]
    bAnimListElem_Generation --> EditorDisplay["Animation Editor Display"]

    subgraph "C++ Context Setup"
        CTX_wm_area["CTX_wm_area (bContext)"] --> ANIM_active_action_from_area["ANIM_active_action_from_area (anim_filter.cc)"]
        ANIM_active_action_from_area --> actedit_get_context["actedit_get_context (anim_filter.cc)"]
        actedit_get_context --> bAnimContext_Populated["Populated bAnimContext"]
    end
```
**Diagram: Animation Context and Filtering Flow**

Sources:
* [source/blender/editors/animation/anim_filter.cc:104-152]()
* [source/blender/editors/animation/anim_filter.cc:178-220]()
* [scripts/startup/bl_ui/space_dopesheet.py:53-169]()

## Animation Evaluation and NLA

Animation evaluation is driven by the dependency graph (Depsgraph).

### Evaluation Pipeline
1.  **Tagging**: Changes to animation data trigger `DEG_id_tag_update(id, ID_RECALC_ANIMATION)` [source/blender/blenkernel/intern/anim_data.cc:159]().
2.  **NLA Blending**: If NLA tracks exist, they are evaluated and blended.
3.  **F-Curve Evaluation**: `FCurve`s are evaluated at the current scene time.
4.  **Drivers**: Drivers are evaluated after the base animation. They are stored as a list of F-Curves in `AnimData->drivers` [source/blender/blenkernel/intern/anim_data.cc:211-214]().

### NLA Tweak Mode
`BKE_animdata_action_editable()` [source/blender/blenkernel/intern/anim_data.cc:164-170]() checks if an action is currently being tweaked in the NLA. If tweak mode is active (`ADT_NLA_EDIT_ON`), standard assignment via `BKE_animdata_set_action()` is restricted [source/blender/blenkernel/intern/anim_data.cc:150-154]().

Sources:
* [source/blender/blenkernel/intern/anim_data.cc:150-170]()
* [source/blender/blenkernel/intern/anim_data.cc:211-214]()
* [source/blender/makesdna/DNA_anim_types.h:200-220]()

## The `animrig` Module

The `animrig` module (located in `source/blender/animrig`) manages the modern C++ implementation of animation data and rigging utilities.

| Component | Responsibility |
| :--- | :--- |
| `animrig::Action` | Modern C++ wrapper for `bAction`, managing layers, slots, and strips [source/blender/blenkernel/intern/action.cc:128-131](). |
| `animrig::assign_action` | High-level logic for assigning an action to an ID [source/blender/blenkernel/intern/anim_data.cc:156-157](). |
| `animrig::Slot` | Manages animation targets and handles mapping to IDs [source/blender/blenkernel/intern/action.cc:196-199](). |
| `animrig::unassign_action` | Safely removes an action assignment and updates user counts [source/blender/blenkernel/intern/anim_data.cc:191-195](). |
| `animrig::bone_select` | Standardized function for selecting bones in pose mode [source/blender/editors/armature/pose_select.cc:73-74](). |
| `animrig::get_pose_bone_rna_path` | Generates the RNA path for a given pose bone [source/blender/makesrna/intern/rna_pose.cc:140-143](). |
| `animrig::get_keyable_id_property_paths` | Retrieves keyable ID property paths for a given RNA pointer [source/blender/editors/animation/anim_asset_ops.cc:109](). |

Sources:
* [source/blender/blenkernel/intern/anim_data.cc:156-157]()
* [source/blender/blenkernel/intern/anim_data.cc:191-195]()
* [source/blender/makesrna/intern/rna_pose.cc:140-143]()

---

# Page: Dependency Graph

# Dependency Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- intern/cycles/util/math_intersect.h
- intern/mikktspace/mikktspace.hh
- source/blender/blenkernel/BKE_lib_query.hh
- source/blender/blenkernel/BKE_object.hh
- source/blender/blenkernel/BKE_object_types.hh
- source/blender/blenkernel/intern/dynamicpaint.cc
- source/blender/blenkernel/intern/fluid.cc
- source/blender/blenkernel/intern/geometry_component_edit_data.cc
- source/blender/blenkernel/intern/lib_query.cc
- source/blender/blenkernel/intern/lib_query_test.cc
- source/blender/blenkernel/intern/lib_remap.cc
- source/blender/blenkernel/intern/lib_remap_test.cc
- source/blender/blenkernel/intern/object.cc
- source/blender/blenlib/BLI_kdtree_types.hh
- source/blender/depsgraph/DEG_depsgraph_physics.hh
- source/blender/depsgraph/intern/depsgraph.cc
- source/blender/depsgraph/intern/depsgraph.hh
- source/blender/depsgraph/intern/depsgraph_physics.cc
- source/blender/depsgraph/intern/eval/deg_eval_copy_on_write.h
- source/blender/depsgraph/intern/node/deg_node_id.cc
- source/blender/depsgraph/intern/node/deg_node_id.hh
- source/blender/editors/animation/keyframes_edit.cc
- source/blender/editors/include/ED_keyframes_edit.hh
- source/blender/editors/include/ED_select_utils.hh
- source/blender/editors/render/render_update.cc
- source/blender/editors/scene/scene_edit.cc
- source/blender/editors/space_nla/nla_edit.cc
- source/blender/freestyle/intern/winged_edge/WXEdge.cpp
- source/blender/geometry/GEO_add_curves_on_mesh.hh
- source/blender/makesdna/DNA_particle_types.h
- source/blender/makesrna/intern/rna_light.cc
- source/blender/makesrna/intern/rna_main_api.cc
- source/blender/nodes/intern/node_iterator_tests.cc
- source/blender/nodes/intern/node_structure_type_inferencing_tests.cc
- source/blender/sequencer/SEQ_relations.hh
- source/blender/sequencer/intern/strip_relations.cc
- source/blender/windowmanager/gizmo/intern/wm_gizmo.cc

</details>



The Dependency Graph (DEG) system in Blender is responsible for managing and evaluating data dependencies within a scene. It constructs a directed acyclic graph (DAG) of all data-blocks and their relationships, ensuring that updates are processed in the correct order. This system is crucial for animation, modifiers, constraints, and any other feature that involves data transformation or interaction, ultimately driving the scene evaluation for rendering and interactive editing.

## Core Concepts

The Dependency Graph operates on several core concepts:

*   **ID Data-blocks**: All fundamental data in Blender is organized into `ID` data-blocks (e.g., `Object`, `Mesh`, `Material`, `Scene`). The DEG tracks dependencies between these `ID`s [source/blender/blenkernel/intern/object.cc:192-196]().
*   **Nodes**: Within the DEG, each `ID` data-block or a significant part of it is represented as a node. High-level `IDNode` structures contain `ComponentNode`s (e.g., Geometry, Transform), which in turn contain `OperationNode`s representing specific tasks.
*   **Dependencies**: Relationships between nodes are established as edges. For example, an object's transform may depend on its parent's transform [source/blender/blenkernel/intern/object.cc:158-168]().
*   **Evaluation**: When a change occurs, the DEG identifies the affected nodes and re-evaluates them in a topological order.
*   **Directed Acyclic Graph (DAG)**: The system detects and prevents circular dependencies during graph building.

Sources:
- [source/blender/blenkernel/intern/object.cc:158-196]()

## Building and Querying the Graph

The Dependency Graph is built by identifying relationships between `ID` data-blocks and their internal components.

1.  **Graph Construction**: Functions provide the interface for building the graph, such as ensuring a scene has an active depsgraph via `BKE_scene_ensure_depsgraph` [source/blender/editors/scene/scene_edit.cc:182]().
2.  **Evaluated State**: The graph maintains "evaluated" versions of IDs. `DEG_get_evaluated` returns the state of an ID after all dependencies have been processed, which is used extensively by the Draw Manager and render pipelines [source/blender/editors/render/render_update.cc:170]().
3.  **View Layer Integration**: The DEG ensures that the evaluated view layer is synced before drawing or updating frames [source/blender/editors/scene/scene_edit.cc:180-195]().

### Natural Language to Code Entity Space: Graph Building

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Scene["SceneStructure"]
        NL_Update["DataChange"]
        NL_Result["EvaluatedData"]
    end

    subgraph "CodeEntitySpace"
        BKE_scene_ensure_depsgraph["BKE_scene_ensure_depsgraph()"]
        DEG_graph_relations_update["DEG_graph_relations_update()"]
        DEG_id_tag_update["DEG_id_tag_update()"]
        DEG_get_evaluated["DEG_get_evaluated()"]
        Depsgraph_struct["Depsgraph (struct)"]
    end

    NL_Scene --> BKE_scene_ensure_depsgraph
    BKE_scene_ensure_depsgraph --> Depsgraph_struct
    Depsgraph_struct --> DEG_graph_relations_update
    NL_Update --> DEG_id_tag_update
    DEG_id_tag_update --> Depsgraph_struct
    Depsgraph_struct --> DEG_get_evaluated
    DEG_get_evaluated --> NL_Result
```

Sources:
- [source/blender/editors/scene/scene_edit.cc:180-192]()
- [source/blender/editors/render/render_update.cc:168-183]()

## Evaluation Pipeline

The evaluation process is triggered by changes in the scene, tagged via recalculation flags.

### Recalculation and Updates
*   **ID Tagging**: IDs are tagged for update when properties change using functions like `DEG_id_tag_update` [source/blender/makesrna/intern/rna_light.cc:68]().
*   **Scene Evaluation**: The scene update cycle coordinates render engine view updates and compositor re-evaluation [source/blender/editors/render/render_update.cc:185-222](). Specifically, `update_compositor` checks `scene->id.recalc & ID_RECALC_COMPOSITOR` to execute compositor jobs [source/blender/editors/render/render_update.cc:168-183]().

### Simulation and Physics
The DEG manages physics evaluation by ensuring simulation steps are performed after the preceding geometry and transforms are ready.
*   **Fluid Simulation**: Reallocation and state management for fluid domains are handled through specialized API functions like `BKE_fluid_reallocate_fluid` [source/blender/blenkernel/intern/fluid.cc:108-124]().

Sources:
- [source/blender/makesrna/intern/rna_light.cc:64-70]()
- [source/blender/editors/render/render_update.cc:168-222]()
- [source/blender/blenkernel/intern/fluid.cc:108-124]()

## Key Data Structures and Implementation

### Code Entity Mapping: Node Hierarchy

The following diagram maps the internal relationships between the Depsgraph and the Blender Scene data structures in code entity space.

```mermaid
graph TD
    subgraph "GraphCore"
        Depsgraph_struct["Depsgraph (struct)"]
        IDNode_struct["IDNode (struct)"]
        ComponentNode_struct["ComponentNode (struct)"]
        OperationNode_struct["OperationNode (struct)"]
    end

    subgraph "SceneContext"
        Scene_struct["Scene (struct)"]
        SceneRuntime_class["bke::SceneRuntime (class)"]
    end

    subgraph "ObjectEvaluation"
        BKE_object_visibility["BKE_object_visibility()"]
        ObjectRuntime_class["bke::ObjectRuntime (class)"]
    end

    Scene_struct --> SceneRuntime_class
    SceneRuntime_class --> Depsgraph_struct
    Depsgraph_struct --> IDNode_struct
    IDNode_struct --> ComponentNode_struct
    ComponentNode_struct --> OperationNode_struct
    Depsgraph_struct --> BKE_object_visibility
    BKE_object_visibility --> ObjectRuntime_class
```

Sources:
- [source/blender/blenkernel/intern/object.cc:183]()
- [source/blender/blenkernel/BKE_object.hh:152-163]()

### Threading and Safety
Blender's dependency graph evaluation is parallelized, but certain legacy structures require explicit synchronization.
*   **Vertex Parent Lock**: Modifications to original structures during vertex parenting use `vparent_lock` to ensure thread safety [source/blender/blenkernel/intern/object.cc:158-168]().
*   **Object Runtime**: Transient data for evaluation is managed via `bke::ObjectRuntime`, initialized and reset during data copies [source/blender/blenkernel/intern/object.cc:176-200]().

Sources:
- [source/blender/blenkernel/intern/object.cc:158-200]()

## Evaluation Entry Points

The DEG drives data flow for rendering, physics, and editing modes across multiple subsystems.

| System | Key Function / Pointer | Purpose |
| :--- | :--- | :--- |
| **Draw Manager** | `DEG_get_evaluated` | Fetches evaluated scene data for viewport rendering [source/blender/editors/render/render_update.cc:170]() |
| **Scene Management** | `BKE_scene_ensure_depsgraph` | Ensures a valid depsgraph exists for the given scene and view layer [source/blender/editors/scene/scene_edit.cc:182]() |
| **Compositor** | `ED_node_compositor_job` | Executes compositor node evaluation tasks upon scene recalculation tags [source/blender/editors/render/render_update.cc:181-183]() |
| **Fluid Simulation** | `BKE_fluid_reallocate_fluid` | Allocates or reallocates fluid solver domain states [source/blender/blenkernel/intern/fluid.cc:108-124]() |

Sources:
- [source/blender/editors/scene/scene_edit.cc:180-192]()
- [source/blender/editors/render/render_update.cc:168-183]()
- [source/blender/blenkernel/intern/fluid.cc:108-124]()

---

# Page: Armatures, Posing and Objects

# Armatures, Posing and Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- release/datafiles/icons_svg/con_geometryattribute.svg
- scripts/addons_core/io_curve_svg/__init__.py
- scripts/startup/bl_operators/copy_global_transform.py
- scripts/startup/bl_ui/properties_animviz.py
- scripts/startup/bl_ui/properties_constraint.py
- scripts/startup/bl_ui/properties_data_bone.py
- scripts/startup/bl_ui/properties_object.py
- scripts/startup/bl_ui/space_view3d_sidebar.py
- source/blender/animrig/ANIM_rna.hh
- source/blender/animrig/CMakeLists.txt
- source/blender/animrig/intern/anim_rna.cc
- source/blender/animrig/intern/anim_rna_test.cc
- source/blender/animrig/intern/fcurve.cc
- source/blender/animrig/intern/pose_test.cc
- source/blender/blenkernel/BKE_action.hh
- source/blender/blenkernel/BKE_anim_visualization.h
- source/blender/blenkernel/BKE_armature.hh
- source/blender/blenkernel/BKE_bvhutils.hh
- source/blender/blenkernel/BKE_collection.hh
- source/blender/blenkernel/BKE_curve.hh
- source/blender/blenkernel/BKE_editmesh.hh
- source/blender/blenkernel/BKE_file_handler.hh
- source/blender/blenkernel/BKE_lattice.hh
- source/blender/blenkernel/BKE_mesh.h
- source/blender/blenkernel/BKE_mesh_types.hh
- source/blender/blenkernel/BKE_modifier.hh
- source/blender/blenkernel/intern/action.cc
- source/blender/blenkernel/intern/anim_visualization.cc
- source/blender/blenkernel/intern/armature.cc
- source/blender/blenkernel/intern/armature_deform.cc
- source/blender/blenkernel/intern/armature_deform_test.cc
- source/blender/blenkernel/intern/bvh.cc
- source/blender/blenkernel/intern/bvhutils.cc
- source/blender/blenkernel/intern/collection.cc
- source/blender/blenkernel/intern/crazyspace.cc
- source/blender/blenkernel/intern/cryptomatte.cc
- source/blender/blenkernel/intern/curve_deform.cc
- source/blender/blenkernel/intern/file_handler.cc
- source/blender/blenkernel/intern/file_handler_test.cc
- source/blender/blenkernel/intern/lattice_deform.cc
- source/blender/blenkernel/intern/mesh_data_update.cc
- source/blender/blenkernel/intern/mesh_runtime.cc
- source/blender/blenkernel/intern/modifier.cc
- source/blender/blenlib/intern/math_matrix_c.cc
- source/blender/bmesh/intern/bmesh_mesh_convert.cc
- source/blender/bmesh/intern/bmesh_mesh_convert.hh
- source/blender/bmesh/intern/bmesh_operator_api.hh
- source/blender/bmesh/intern/bmesh_operators.cc
- source/blender/depsgraph/intern/depsgraph_query_foreach.cc
- source/blender/depsgraph/intern/eval/deg_eval_runtime_backup_animation.h
- source/blender/depsgraph/intern/node/deg_node.hh
- source/blender/draw/engines/overlay/overlay_bounds.hh
- source/blender/draw/engines/overlay/overlay_motion_path.hh
- source/blender/editors/animation/CMakeLists.txt
- source/blender/editors/animation/anim_intern.hh
- source/blender/editors/animation/anim_motion_paths.cc
- source/blender/editors/animation/transformable.cc
- source/blender/editors/animation/transformable_test.cc
- source/blender/editors/armature/armature_intern.hh
- source/blender/editors/armature/pose_edit.cc
- source/blender/editors/armature/pose_lib_2.cc
- source/blender/editors/armature/pose_slide.cc
- source/blender/editors/armature/pose_transform.cc
- source/blender/editors/armature/pose_utils.cc
- source/blender/editors/include/ED_anim_api.hh
- source/blender/editors/include/ED_transform.hh
- source/blender/editors/include/ED_transform_snap_object_context.hh
- source/blender/editors/interface/templates/interface_template_color_management.cc
- source/blender/editors/interface/templates/interface_template_matrix.cc
- source/blender/editors/interface/templates/interface_template_scopes.cc
- source/blender/editors/mesh/editmesh_automerge.cc
- source/blender/editors/object/object_collection.cc
- source/blender/editors/object/object_edit.cc
- source/blender/editors/object/object_intern.hh
- source/blender/editors/object/object_ops.cc
- source/blender/editors/object/object_utils.cc
- source/blender/editors/sculpt_paint/paint_curve.cc
- source/blender/editors/space_view3d/view3d_buttons.cc
- source/blender/editors/space_view3d/view3d_gizmo_preselect_type.cc
- source/blender/editors/transform/CMakeLists.txt
- source/blender/editors/transform/transform.cc
- source/blender/editors/transform/transform.hh
- source/blender/editors/transform/transform_convert.cc
- source/blender/editors/transform/transform_convert_armature.cc
- source/blender/editors/transform/transform_convert_mesh.cc
- source/blender/editors/transform/transform_convert_object.cc
- source/blender/editors/transform/transform_convert_particle.cc
- source/blender/editors/transform/transform_generics.cc
- source/blender/editors/transform/transform_mode.cc
- source/blender/editors/transform/transform_mode.hh
- source/blender/editors/transform/transform_mode_snapsource.cc
- source/blender/editors/transform/transform_ops.cc
- source/blender/editors/transform/transform_snap.cc
- source/blender/editors/transform/transform_snap_object.cc
- source/blender/editors/transform/transform_snap_object.hh
- source/blender/editors/transform/transform_snap_object_camera.cc
- source/blender/editors/transform/transform_snap_object_editmesh.cc
- source/blender/editors/transform/transform_snap_object_mesh.cc
- source/blender/editors/util/CMakeLists.txt
- source/blender/makesdna/DNA_action_types.h
- source/blender/makesdna/DNA_collection_types.h
- source/blender/makesdna/DNA_mesh_types.h
- source/blender/makesrna/intern/rna_armature.cc
- source/blender/makesrna/intern/rna_collection.cc
- source/blender/makesrna/intern/rna_object.cc
- source/blender/makesrna/intern/rna_pose.cc
- source/blender/makesrna/intern/rna_scene_api.cc
- source/blender/modifiers/intern/MOD_grease_pencil_util.cc
- tests/files/animation/world_space_copy_paste.blend
- tests/files/constraints/constraints.blend
- tests/python/bl_animation_copy_paste.py
- tests/python/bl_animation_drivers.py
- tests/python/bl_constraints.py
- tests/python/io_collections_test.py
- tests/python/ui_simulate/test_transform.py

</details>



This page documents Blender's animation rigging, armature and bone data structures, pose evaluation pipelines, pose manipulation tools, object relations, transform systems, collections, and object-level operators. It covers how skeletal structures are defined, evaluated via the dependency graph, and manipulated within the editor.

---

## 1. Armature and Bone Data Structures

Armatures in Blender are defined at two levels: the static data-block (`bArmature` containing `Bone` hierarchies) and the dynamic evaluation state (`bPose` containing `bPoseChannel` instances). 

### Static vs. Dynamic Bone Representations
- **`bArmature`**: The data-block structure (`DNA_armature_types.h`) holding bone lists, display options, and armature-level flags [source/blender/blenkernel/intern/action.cc:99-108]().
- **`Bone`**: The template bone structure defining rest-position head/tail coordinates, roll, parent-child relationships, and flags. Bones are organized in a tree via `ListBase` pointers.
- **`EditBone`**: Used exclusively during Edit Mode (`ED_armature.hh`), allowing interactive creation, extrusion, and transformation of bones before committing them back to the static `Bone` list.
- **`bPose` & `bPoseChannel`**: When an armature object is instantiated or evaluated, a `bPose` is allocated. Each bone in the rest structure has a corresponding `bPoseChannel` (`bPoseChannel` in `DNA_armature_types.h`) which stores local transformation matrices (translation, rotation quaternion/euler, scale), constraints, custom shape references, and animation channels.

```mermaid
graph TD
    sub5["Code Entity Space: Armature Structs"]
    ID["ID id"] --> Armature["bArmature"]
    Armature --> BoneList["ListBase bonebase (Template Bones)"]
    BoneList --> Bone["Bone (Rest Pose Data)"]
    
    Object["Object"] --> Pose["bPose"]
    Pose --> PChanList["ListBase chanbase"]
    PChanList --> PChan["bPoseChannel (Runtime Pose State)"]
    Bone -.->|"referenced by name"| PChan
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [source/blender/makesdna/DNA_action_types.h](), [source/blender/blenkernel/intern/action.cc]()*

---

## 2. Pose Evaluation and Kinematics

Pose evaluation transforms local bone channels into world-space transformations through hierarchical forward kinematics (FK) and inverse kinematics (IK).

### Pose Evaluation Pipeline
The core evaluation function `BKE_pose_where_is` iterates through the `bPoseChannel` evaluation list (pre-sorted by dependency order) and calculates bone matrices.
- **Local Matrix Construction**: For each `bPoseChannel`, local transformations (location, rotation, scale) are combined into a local matrix `pchan->chan_mat`.
- **Constraint Stack Evaluation**: Constraints (such as Copy Location, IK, Stretch To) are evaluated sequentially, modifying `pchan->chan_mat` or bone lengths.
- **Parent Space Composition**: The evaluated matrix is multiplied by the parent bone's evaluated tail/matrix to yield the final pose space matrix (`pchan->pose_mat`) [source/blender/editors/armature/pose_transform.cc:1-50]().

### Pose Sliding and Transformation Tools
Pose editing relies on specialized transform tools in `pose_transform.cc` and `pose_slide.cc`. Tools like **Pose Breakdowner** interpolate between the current pose and the rest pose or extreme keyframes. Auto-IK is handled dynamically during transform sessions by temporarily injecting constraint data into `bPoseChannel` structures:
- `pose_grab_with_ik_add()` dynamically appends temporary kinematic constraints (`CONSTRAINT_TYPE_KINEMATIC` with `CONSTRAINT_IK_TEMP`) when grabbing bones with Auto-IK enabled [source/blender/editors/transform/transform_convert_armature.cc:77-135]().

```mermaid
graph TD
    sub6["Code Entity Space: Pose Evaluation Flow"]
    DEG["DEG_evaluate_on_refresh"] --> PoseWhereIs["BKE_pose_where_is"]
    PoseWhereIs --> Iter["Iterate bPoseChannel List"]
    Iter --> LocalMat["Build chan_mat from Translation/Rotation/Scale"]
    LocalMat --> Constraints["Apply bConstraint Stack"]
    Constraints --> IK["Evaluate BIK_api / IK Solvers"]
    IK --> ParentMult["Multiply by Parent Matrix pose_mat"]
    ParentMult --> Final["Compute pose_head and pose_tail"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [source/blender/editors/transform/transform_convert_armature.cc](), [source/blender/editors/armature/pose_transform.cc]()*

---

## 3. Object Relations and Transform System

The `Object` struct (`DNA_object_types.h`) manages spatial placement, instancing, modifier stacks, and relational links within a scene.

### Object Transformations and Matrices
Every object maintains transformation data in several forms:
- **`loc`, `rot`, `scale`**: User-facing transform properties.
- **`obmat` (Object Matrix)**: The combined world-space transformation matrix (`object_to_world()`).
- **`parent` / `parsubstr` / `partype`**: Defines object-level parenting relationships. Supported parent types (`parent_type_items` in `rna_object.cc`) include:
  - `PAROBJECT`: Standard object-to-object matrix inheritance.
  - `PARSKEL` / `PARBONE`: Armature bone parenting (`PARBONE` binds an object to a specific `bPoseChannel` by name).
  - `PARVERT1` / `PARVERT3`: Vertex-based parenting for mesh objects [source/blender/makesrna/intern/rna_object.cc:155-165]().

Sources: [source/blender/makesrna/intern/rna_object.cc](), [source/blender/editors/transform/transform.cc]()

---

## 4. Collections and Object-Level Operators

Collections (`Collection` struct in `DNA_collection_types.h`) organize scene hierarchies independently of spatial layers or parenting structures.

### Collection Architecture & Management
- Collections can contain other collections (`children` `ListBase`) and objects (`gobject` `ListBase`).
- **`BKE_collection_object_add` / `BKE_collection_object_remove`**: Manage object membership while validating against cyclic dependencies via `BKE_collection_object_cyclic_check()` [source/blender/editors/object/object_collection.cc:150-175]().
- **Object Operators**: Operators like `COLLECTION_OT_objects_add_active` query the active object's collection membership and synchronize selected editable bases into those collections, triggering dependency graph updates via `DEG_relations_tag_update()` [source/blender/editors/object/object_collection.cc:133-192]().

```mermaid
graph TD
    sub7["Code Entity Space: Collection and Object Operations"]
    Op["COLLECTION_OT_objects_add_active"] --> Ctx["CTX_data_main & Scene"]
    Ctx --> FindColl["BKE_collection_object_find"]
    FindColl --> CheckCycle["BKE_collection_object_cyclic_check"]
    CheckCycle --> AddObj["BKE_collection_object_add"]
    AddObj --> TagEval["DEG_id_tag_update (ID_RECALC_SYNC_TO_EVAL)"]
    TagEval --> RelUpdate["DEG_relations_tag_update"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [source/blender/editors/object/object_collection.cc](), [source/blender/editors/object/object_edit.cc]()*

---

# Page: Geometry and Mesh Systems

# Geometry and Mesh Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/startup/bl_operators/object_quick_effects.py
- source/blender/blenkernel/BKE_curves.hh
- source/blender/blenkernel/intern/curve_bezier.cc
- source/blender/blenkernel/intern/curve_catmull_rom.cc
- source/blender/blenkernel/intern/curve_nurbs.cc
- source/blender/blenkernel/intern/curves_geometry.cc
- source/blender/blenkernel/intern/curves_geometry_test.cc
- source/blender/blenkernel/intern/mesh.cc
- source/blender/blenlib/BLI_math_base.hh
- source/blender/blenlib/BLI_math_vector.hh
- source/blender/blenlib/intern/math_vec.cc
- source/blender/editors/object/object_transform.cc
- source/blender/editors/space_clip/tracking_ops_intern.hh
- source/blender/geometry/intern/transform.cc
- tests/files/modeling/geometry_nodes/curves/fillet_limit_radius.blend
- tools/triage/gitea_utils.py
- tools/triage/issues_module_listing.py

</details>



This page provides a high-level overview of Blender's core geometry data types, the BMesh editing kernel, the attribute system, and various geometry processing algorithms. Detailed explanations of each component are provided in linked child pages.

Blender handles several fundamental geometry types, including `Mesh`, `Curves`, `PointCloud`, and `GreasePencil`. These types are central to 3D modeling, sculpting, animation, and 2D drawing within Blender. A robust attribute system underpins these geometry types, allowing for flexible storage and manipulation of data associated with vertices, edges, faces, and other domains. For interactive editing, the BMesh kernel provides a powerful half-edge data structure and an operator system.

Sources: [source/blender/blenkernel/intern/mesh.cc:90-105](), [source/blender/blenkernel/BKE_curves.hh:150-168]()

## Geometry Data Types

Blender supports several distinct geometry data types, each optimized for different use cases. These types are managed as `ID` data-blocks, allowing them to be stored in `.blend` files and linked or appended via the library system.

### Mesh
The `Mesh` data type (`Mesh` struct) is the primary representation for polygonal models. It stores vertices, edges, and faces, along with various attributes. The `Mesh` struct includes legacy `CustomData` arrays (`vert_data`, `edge_data`, `face_data`, `corner_data`) [source/blender/blenkernel/intern/mesh.cc:94-98](), and an `attribute_storage` wrapper for modern attribute management [source/blender/blenkernel/intern/mesh.cc:100-100](). It also maintains a `MeshRuntime` instance for transient caches like normals and bounding boxes [source/blender/blenkernel/intern/mesh.cc:101-101]().
For details, see [Mesh and Attribute System](#11.1).

### Curves
The `Curves` data type (`CurvesGeometry` class [source/blender/blenkernel/BKE_curves.hh:156-156]()) represents spline-based geometry, used for hair, ropes, and procedural curvilinear elements. It stores control points and curve offsets, along with attributes like `position`, `radius`, and `tilt`. 
For details, see [Grease Pencil and Curves](#11.3).

### PointCloud
The `PointCloud` data type (`PointCloud` struct) is designed for storing large collections of points. It primarily stores point positions and can have various attributes per point, managed via the `AttributeStorage` system [source/blender/geometry/intern/transform.cc:47-51]().

### Grease Pencil
The `GreasePencil` data type (v3) organizes drawings into layers and groups. Strokes are stored as `CurvesGeometry` within drawing blocks, allowing them to leverage the same attribute and curve processing pipelines [source/blender/geometry/intern/transform.cc:69-78]().
For details, see [Grease Pencil and Curves](#11.3).

Sources: [source/blender/blenkernel/intern/mesh.cc:90-105](), [source/blender/blenkernel/BKE_curves.hh:156-168](), [source/blender/geometry/intern/transform.cc:47-78]()

## BMesh Editing Kernel

The BMesh kernel is a mesh editing system that operates on a half-edge data structure. This structure provides efficient access to topological relationships between vertices, edges, and faces.

### BMesh Data Structure
BMesh uses a representation where elements like `BMVert`, `BMEdge`, `BMFace`, and `BMLoop` are linked via pointers. This allows for complex topological changes during interactive modeling. The BMesh system is used in "Edit Mode" where the mesh is converted from the standard `Mesh` DNA structure into a `BMesh` for editing.

### Operators and Selection
BMesh operations are exposed through an operator system. Selection state is handled via flags and dedicated selection functions. BMesh also supports a custom data system that mirrors the `CustomData` system used in standard meshes.

For details, see [BMesh Editing Kernel](#11.2).

Sources: [source/blender/blenkernel/intern/mesh.cc:142-143]()

## Attribute System

Blender's attribute system provides a flexible way to store arbitrary data on various domains of geometry (`Point`, `Edge`, `Face`, `Corner`, `Curve`).

### CustomData and AttributeStorage
Historically, Blender used `CustomData` for storing per-element data. The modern system uses `AttributeStorage` [source/blender/blenkernel/intern/mesh.cc:100-100](), which stores generic attributes efficiently. Domains correspond to different topological levels of the underlying geometry.

### Attribute Access API
The system provides a unified access layer via `AttributeAccessor` and `MutableAttributeAccessor` [source/blender/geometry/intern/transform.cc:47-49](). Functions bridge DNA types to C++ types, allowing procedural access to data like UVs, colors, and weights across different geometry types.

For details, see [Mesh and Attribute System](#11.1).

Sources: [source/blender/blenkernel/intern/mesh.cc:90-105](), [source/blender/geometry/intern/transform.cc:47-51]()

## Geometry Processing Algorithms

### Realization and Joining
Geometry realization (e.g., in Geometry Nodes) involves flattening instances into a single mesh, curve, or point cloud. Joining operations merge vertex groups, positions, and normals, often requiring coordinate space transformations handled by `math::transform_points` [source/blender/geometry/intern/transform.cc:60-67]().

### Remeshing and Normals
Blender provides various remeshing algorithms and spatial acceleration structures (such as the PBVH for sculpting). Normal processing includes handling custom loop normals and transforming normals during geometry modifications.

For details, see [Geometry Nodes Processing and BLI Foundations](#11.4).

Sources: [source/blender/geometry/intern/transform.cc:60-67]()

## System Architecture Diagram

```mermaid
graph TD
    subgraph "Editor Layer (ED)"
        ED_obj["ed::object (object_transform.cc)"]
    end

    subgraph "Geometry Processing (GEO)"
        GEO_trans["geometry::transform (transform.cc)"]
    end

    subgraph "Kernel Layer (BKE)"
        BKE_mesh["BKE_mesh (mesh.cc)"]
        BKE_curves["BKE_curves (curves_geometry.cc)"]
    end

    subgraph "Data Layer (DNA)"
        Mesh_DNA["Mesh (DNA_mesh_types.h)"]
        Curves_DNA["Curves (DNA_curves_types.h)"]
    end

    ED_obj --> GEO_trans
    GEO_trans --> BKE_mesh
    GEO_trans --> BKE_curves
    
    BKE_mesh -- "manages" --> Mesh_DNA
    BKE_curves -- "manages" --> Curves_DNA
```
**Geometry and Mesh Systems Architecture**
Sources: [source/blender/blenkernel/intern/mesh.cc:90-105](), [source/blender/blenkernel/intern/curves_geometry.cc:67-79](), [source/blender/geometry/intern/transform.cc:60-67]()

## Code Entity Relationship Diagram

```mermaid
graph TD
    subgraph "DNA Structures"
        Mesh["Mesh (DNA_mesh_types.h)"]
        Curves["Curves (DNA_curves_types.h)"]
        PointCloud["PointCloud (DNA_pointcloud_types.h)"]
    end

    subgraph "BKE Logic"
        AttrStorage["AttributeStorage (BKE_attribute_storage.hh)"]
        CurvesGeometry["CurvesGeometry (BKE_curves.hh)"]
        MeshRuntime["MeshRuntime (BKE_mesh_runtime.hh)"]
    end

    subgraph "Math & Processing"
        MutableAttrAccessor["MutableAttributeAccessor (BKE_attribute.hh)"]
        TransformPoints["transform_points (GEO_transform.hh)"]
    end

    Mesh *-- AttrStorage : "attribute_storage"
    Mesh *-- MeshRuntime : "runtime"
    CurvesGeometry *-- AttrStorage : "attribute_storage"
    
    MutableAttrAccessor -- "queries" --> AttrStorage
    TransformPoints -- "updates" --> MutableAttrAccessor
```
**Geometry System Code Entities**
Sources: [source/blender/blenkernel/intern/mesh.cc:90-105](), [source/blender/blenkernel/BKE_curves.hh:156-178](), [source/blender/geometry/intern/transform.cc:60-67]()

---

# Page: Mesh and Attribute System

# Mesh and Attribute System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitattributes
- release/datafiles/startup.blend
- scripts/addons_core/rigify/utils/objects.py
- scripts/startup/bl_app_templates_system/2D_Animation/__init__.py
- scripts/startup/bl_app_templates_system/Storyboarding/__init__.py
- scripts/startup/bl_app_templates_system/Storyboarding/startup.blend
- scripts/startup/bl_app_templates_system/VFX/startup.blend
- scripts/startup/bl_ui/properties_material_gpencil.py
- source/blender/blenkernel/BKE_attribute.h
- source/blender/blenkernel/BKE_attribute.hh
- source/blender/blenkernel/BKE_ccg.hh
- source/blender/blenkernel/BKE_customdata.hh
- source/blender/blenkernel/BKE_deform.hh
- source/blender/blenkernel/BKE_geometry_compare.hh
- source/blender/blenkernel/BKE_material.hh
- source/blender/blenkernel/BKE_mesh.hh
- source/blender/blenkernel/BKE_mesh_legacy_convert.hh
- source/blender/blenkernel/BKE_multires.hh
- source/blender/blenkernel/BKE_subdiv_eval.hh
- source/blender/blenkernel/BKE_subdiv_foreach.hh
- source/blender/blenkernel/BKE_tracking.hh
- source/blender/blenkernel/intern/attribute.cc
- source/blender/blenkernel/intern/attribute_access.cc
- source/blender/blenkernel/intern/attribute_storage_access.cc
- source/blender/blenkernel/intern/curveprofile.cc
- source/blender/blenkernel/intern/curves_attributes.cc
- source/blender/blenkernel/intern/customdata.cc
- source/blender/blenkernel/intern/data_transfer.cc
- source/blender/blenkernel/intern/data_transfer_intern.hh
- source/blender/blenkernel/intern/deform.cc
- source/blender/blenkernel/intern/grease_pencil_attributes.cc
- source/blender/blenkernel/intern/instances_attributes.cc
- source/blender/blenkernel/intern/material.cc
- source/blender/blenkernel/intern/mesh_attributes.cc
- source/blender/blenkernel/intern/mesh_calc_edges.cc
- source/blender/blenkernel/intern/mesh_legacy_convert.cc
- source/blender/blenkernel/intern/mesh_validate.cc
- source/blender/blenkernel/intern/multires.cc
- source/blender/blenkernel/intern/multires_reshape.cc
- source/blender/blenkernel/intern/multires_reshape.hh
- source/blender/blenkernel/intern/multires_reshape_apply_base.cc
- source/blender/blenkernel/intern/multires_reshape_util.cc
- source/blender/blenkernel/intern/multires_reshape_vertcos.cc
- source/blender/blenkernel/intern/multires_unsubdivide.cc
- source/blender/blenkernel/intern/multires_unsubdivide.hh
- source/blender/blenkernel/intern/nla.cc
- source/blender/blenkernel/intern/pointcloud_attributes.cc
- source/blender/blenkernel/intern/subdiv_deform.cc
- source/blender/blenkernel/intern/subdiv_eval.cc
- source/blender/blenkernel/intern/subdiv_foreach.cc
- source/blender/blenkernel/intern/subdiv_mesh.cc
- source/blender/blenloader/intern/writefile.hh
- source/blender/compositor/cached_resources/COM_distortion_grid.hh
- source/blender/compositor/cached_resources/intern/distortion_grid.cc
- source/blender/compositor/cached_resources/intern/morphological_distance_feather_weights.cc
- source/blender/compositor/cached_resources/intern/symmetric_blur_weights.cc
- source/blender/compositor/cached_resources/intern/symmetric_separable_blur_weights.cc
- source/blender/draw/intern/draw_cache_impl_subdivision.cc
- source/blender/draw/intern/draw_subdivision.hh
- source/blender/editors/geometry/geometry_attributes.cc
- source/blender/editors/include/ED_pointcloud.hh
- source/blender/editors/mesh/mesh_data.cc
- source/blender/editors/mesh/mesh_join.cc
- source/blender/editors/object/object_bake_api.cc
- source/blender/editors/object/object_multires_modifier.cc
- source/blender/editors/render/render_shading.cc
- source/blender/editors/sculpt_paint/curves/sculpt_selection.cc
- source/blender/freestyle/intern/blender_interface/BlenderStrokeRenderer.cpp
- source/blender/freestyle/intern/blender_interface/BlenderStrokeRenderer.h
- source/blender/io/fbx/importer/fbx_import.cc
- source/blender/io/fbx/importer/fbx_import_armature.cc
- source/blender/io/fbx/importer/fbx_import_mesh.cc
- source/blender/io/ply/importer/ply_import_mesh.cc
- source/blender/io/stl/importer/stl_import.cc
- source/blender/io/wavefront_obj/importer/obj_import_mesh.cc
- source/blender/io/wavefront_obj/importer/obj_import_mesh.hh
- source/blender/makesdna/DNA_material_types.h
- source/blender/makesrna/RNA_enum_items.hh
- source/blender/makesrna/intern/rna_attribute.cc
- source/blender/makesrna/intern/rna_grease_pencil.cc
- source/blender/makesrna/intern/rna_grease_pencil_api.cc
- source/blender/makesrna/intern/rna_internal.hh
- source/blender/makesrna/intern/rna_material.cc
- source/blender/makesrna/intern/rna_mesh.cc
- source/blender/makesrna/intern/rna_nla.cc
- source/blender/makesrna/intern/rna_world.cc
- source/blender/modifiers/intern/MOD_grease_pencil_tint.cc
- source/blender/modifiers/intern/MOD_multires.cc
- source/blender/nodes/intern/geometry_nodes_execute.cc
- source/blender/nodes/intern/node_tree_defaults.cc
- tests/files/io_tests/fbx/issue43141_skinned_rabbit.fbx_DISABLED
- tests/files/io_tests/fbx/reference/ufbx_max_geometry_transform_instances_77b.txt
- tests/files/sculpting/Cube.btx
- tests/files/sculpting/invalid_mdisp_cube.blend
- tests/python/bl_geometry_attributes.py
- tests/python/bl_pyapi_grease_pencil.py
- tests/python/mesh_join.py
- tests/python/mesh_validate.py

</details>



This page details Blender's mesh data structure, the underlying attribute storage system, how mesh normals are handled, the implementation of subdivision surfaces, and the generic attribute access API used across various geometry types.

## Mesh Data Structure

The primary mesh data structure in Blender is `Mesh` [source/blender/makesdna/DNA_mesh_types.h:100-100](). It is an `ID` data-block and contains geometric data such as vertices, edges, and faces, along with various associated attributes.

The `Mesh` struct includes:
*   `verts_num`, `edges_num`, `faces_num`, `corners_num`: Counts of vertices, edges, faces, and face corners.
*   `vert_data`, `edge_data`, `fdata_legacy`, `face_data`, `corner_data`: `CustomData` structures for storing per-element attributes [source/blender/blenkernel/intern/mesh.cc:95-99](). `fdata_legacy` is for older face data, while `face_data` is for the newer face attributes.
*   `attribute_storage`: A modern `AttributeStorage` system for generic attributes [source/blender/blenkernel/intern/mesh.cc:101-101]().
*   `runtime`: A `MeshRuntime` struct [source/blender/blenkernel/BKE_mesh_runtime.hh:30-30]() containing cached data (like normals and bounds) and runtime flags.

The `Mesh` data is initialized by `mesh_init_data` [source/blender/blenkernel/intern/mesh.cc:90-105](), which resets `CustomData` and initializes `AttributeStorage`. When a `Mesh` is copied, `mesh_copy_data` [source/blender/blenkernel/intern/mesh.cc:107-184]() duplicates its runtime data and shares derived caches (e.g., `vert_normals_cache`, `bounds_cache`) for performance.

### Mesh Elements
The core geometric elements are:
*   **Vertices**: Represented by positions in the `vert_data` domain.
*   **Edges**: Defined by indices to two vertices.
*   **Faces**: Defined by a range of face corners.
*   **Face Corners (Loops)**: Represent the corners of a face, linking to a vertex and an edge.

Sources:
* [source/blender/blenkernel/intern/mesh.cc:90-184]()
* [source/blender/makesdna/DNA_mesh_types.h:100-100]()
* [source/blender/blenkernel/BKE_mesh_runtime.hh:30-30]()

## CustomData and AttributeStorage Layers

Blender uses two primary systems for storing attributes on geometry: the older `CustomData` system and the newer `AttributeStorage` system.

### CustomData System

The `CustomData` system [source/blender/blenkernel/intern/customdata.cc:7-10]() is a flexible way to attach arbitrary data layers to mesh elements. It is defined by the `CustomData` struct [source/blender/makesdna/DNA_customdata_types.h:30-30](), containing an array of `CustomDataLayer`.

Key aspects:
*   **Layer Types (`eCustomDataType`)**: Defined by an enum (e.g., `CD_MDEFORMVERT`, `CD_PROP_FLOAT`) [source/blender/makesrna/intern/rna_attribute.cc:33-51]().
*   **LayerTypeInfo**: Each type has a `LayerTypeInfo` [source/blender/blenkernel/intern/customdata.cc:113-196]() specifying size, alignment, and functions for `copy`, `free`, and `interp`.
*   **Access**: Functions like `CustomData_add_layer` [source/blender/blenkernel/intern/customdata.cc:75-75]() are used to allocate new data layers.

### AttributeStorage System

The `AttributeStorage` system [source/blender/blenkernel/BKE_attribute_storage.hh:30-30]() is a modern, generic approach that unifies attribute handling across `Mesh`, `CurvesGeometry`, `PointCloud`, and `GreasePencil`.

Key aspects:
*   **`Attribute`**: Represents a single attribute with a name, domain (`AttrDomain`), and data type (`AttrType`). It stores data as `ArrayData` or `SingleData` [source/blender/blenkernel/intern/attribute_storage.cc:148-158]().
*   **Implicit Sharing**: Uses `ImplicitSharingPtr` [source/blender/blenkernel/intern/attribute_storage.cc:89-89]() to allow multiple geometry blocks to share the same attribute data until a write occurs. `Attribute::data_for_write()` [source/blender/blenkernel/intern/attribute_storage.cc:148-174]() handles copy-on-write logic by checking `is_mutable()`.
*   **Legacy Conversion**: `mesh_convert_customdata_to_storage` [source/blender/blenkernel/intern/mesh_legacy_convert.cc:100-100]() moves generic attributes from legacy `CustomData` to `AttributeStorage`.

#### Diagram: Natural Language to Code Entity (Attribute System)

```mermaid
graph LR
    subgraph "NaturalLanguageConcepts"
        A["Attribute Domain"]
        B["Attribute Type"]
        C["Data Storage"]
        D["Geometry Owner"]
    end

    subgraph "CodeEntitySpace"
        A1["blender::bke::AttrDomain"]
        B1["blender::bke::AttrType"]
        C1["blender::bke::AttributeStorage"]
        C2["blender::bke::Attribute::ArrayData"]
        D1["blender::bke::AttributeOwner"]
    end

    A --> A1
    B --> B1
    C --> C1
    C --> C2
    D --> D1

    C1 -->|"contains"| C2
    D1 -->|"get_storage()"| C1
```

Sources:
* [source/blender/blenkernel/BKE_attribute_storage.hh:30-39]()
* [source/blender/blenkernel/intern/attribute_storage.cc:1-225]()
* [source/blender/blenkernel/intern/attribute_legacy_convert.cc:1-234]()
* [source/blender/blenkernel/intern/mesh_legacy_convert.cc:100-100]()
* [source/blender/blenkernel/intern/attribute.cc:45-125]()
* [source/blender/makesrna/intern/rna_attribute.cc:33-51]()

## Mesh Normals

Blender handles vertex, face, and corner (split) normals.

### Calculation
*   **Face Normals**: `face_normal_calc` [source/blender/blenkernel/intern/mesh_normals.cc:143-169]() computes normals for triangles, quads, and N-gons. `normals_calc_faces` [source/blender/blenkernel/intern/mesh_normals.cc:180-191]() performs this in parallel.
*   **Vertex Normals**: `normals_calc_verts` [source/blender/blenkernel/intern/mesh_normals.cc:193-222]() averages face normals weighted by corner angles.
*   **Corner Normals**: Used for custom shading and sharp edges. `mix_normals_corner_to_vert` [source/blender/blenkernel/intern/mesh_normals.cc:226-235]() interpolates these to vertices.

### Caching
Normals are cached in `MeshRuntime` using `NormalsCache` [source/blender/blenkernel/intern/mesh_normals.cc:50-96](). Caches like `vert_normals_cache` and `face_normals_cache` [source/blender/blenkernel/intern/mesh.cc:149-152]() are marked dirty when geometry changes.

Sources:
* [source/blender/blenkernel/intern/mesh_normals.cc:1-235]()
* [source/blender/blenkernel/intern/mesh.cc:149-152]()

## Subdivision Surfaces

Subdivision is managed via the `Subdiv` system, which generates a high-resolution `subdiv_mesh` from a `coarse_mesh`.

### `SubdivMeshContext`
The `SubdivMeshContext` [source/blender/blenkernel/intern/subdiv_mesh.cc:42-124]() manages the mapping between the base mesh and the subdivided result.
*   **Position Interpolation**: `subdiv_positions` are calculated from `coarse_positions` [source/blender/blenkernel/intern/subdiv_mesh.cc:146-150]().
*   **Attribute Interpolation**: Generic attributes on vertices, edges, and corners are interpolated using `GSpanAttributeWriter` [source/blender/blenkernel/intern/subdiv_mesh.cc:69-79]().
*   **Legacy Layers**: Special handling for `CD_MVERT_SKIN`, `CD_NORMAL`, and `CD_ORIGINDEX` [source/blender/blenkernel/intern/subdiv_mesh.cc:155-195]().

Sources:
* [source/blender/blenkernel/intern/subdiv_mesh.cc:38-195]()

## Attribute Access API

The `AttributeOwner` and `AttributeAccessor` classes provide a unified interface for attribute operations across geometry types.

### `AttributeOwner`
The `AttributeOwner` class [source/blender/blenkernel/intern/attribute.cc:45-62]() wraps a geometry pointer (Mesh, Curves, PointCloud, GreasePencil) and provides access to its storage.
*   `get_storage()`: Returns the `AttributeStorage` for the ID [source/blender/blenkernel/intern/attribute.cc:109-125]().
*   `get_accessor()`: Returns a `MutableAttributeAccessor` for modifying attributes [source/blender/blenkernel/intern/attribute.cc:127-145]().

### Attribute Accessor
`AttributeAccessor` and `MutableAttributeAccessor` are the primary interfaces for lookups.
*   `lookup()`: Retrieves a read-only attribute [source/blender/blenkernel/intern/attribute.cc:172-175]().
*   `lookup_or_add_for_write_only_span<T>()`: Adds or retrieves a typed span for writing [source/blender/editors/mesh/mesh_join.cc:139-140]().

#### Diagram: Geometry Data Flow (Mesh Join)

```mermaid
graph TD
    subgraph "InputObjects"
        Obj1["Object1 (Mesh)"]
        Obj2["Object2 (Mesh)"]
    end

    subgraph "JoinLogic"
        JP["join_positions()"]
        JN["join_normals()"]
        JA["join_attributes"]
    end

    subgraph "OutputMesh"
        DstMesh["DestinationMesh"]
        DstAttr["MutableAttributeAccessor"]
    end

    Obj1 -->|"src_positions"| JP
    Obj2 -->|"src_positions"| JP
    JP -->|"blender::math::transform_points()"| DstMesh

    Obj1 -->|"custom_normal"| JN
    Obj2 -->|"custom_normal"| JN
    JN -->|"lookup_or_add_for_write_only_span()"| DstAttr

    DstAttr -->|"writes to"| DstMesh
```

Sources:
* [source/blender/blenkernel/intern/attribute.cc:45-145]()
* [source/blender/editors/mesh/mesh_join.cc:104-190]()
* [source/blender/blenkernel/intern/attribute_access.cc:1-110]()

---

# Page: BMesh Editing Kernel

# BMesh Editing Kernel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- intern/opensubdiv/internal/topology/topology_refiner_factory.cc
- intern/opensubdiv/internal/topology/topology_refiner_impl_compare.cc
- intern/opensubdiv/opensubdiv_converter_capi.hh
- scripts/startup/bl_operators/mesh.py
- scripts/startup/bl_ui/properties_grease_pencil_common.py
- scripts/startup/bl_ui/space_image.py
- source/blender/blenkernel/BKE_attribute_legacy_convert.hh
- source/blender/blenkernel/BKE_attribute_math.hh
- source/blender/blenkernel/BKE_mesh_mapping.hh
- source/blender/blenkernel/intern/attribute_legacy_convert.cc
- source/blender/blenkernel/intern/attribute_math.cc
- source/blender/blenkernel/intern/bake_items_serialize.cc
- source/blender/blenkernel/intern/bake_items_serialize_test.cc
- source/blender/blenkernel/intern/mesh_mapping.cc
- source/blender/blenkernel/intern/multires_reshape_smooth.cc
- source/blender/blenkernel/intern/multires_versioning.cc
- source/blender/blenkernel/intern/subdiv.cc
- source/blender/blenkernel/intern/subdiv_converter_mesh.cc
- source/blender/blenlib/BLI_allocator.hh
- source/blender/blenlib/BLI_math_vector_c.hh
- source/blender/blenlib/intern/math_vector.cc
- source/blender/blenlib/intern/math_vector_inline.cc
- source/blender/blenlib/intern/scanfill.cc
- source/blender/bmesh/intern/bmesh_marking.cc
- source/blender/bmesh/intern/bmesh_marking.hh
- source/blender/bmesh/operators/bmo_subdivide.cc
- source/blender/editors/include/ED_mesh.hh
- source/blender/editors/include/ED_uvedit.hh
- source/blender/editors/mesh/editmesh_select.cc
- source/blender/editors/mesh/editmesh_tools.cc
- source/blender/editors/mesh/editmesh_utils.cc
- source/blender/editors/object/object_hook.cc
- source/blender/editors/object/object_vgroup.cc
- source/blender/editors/sculpt_paint/mesh/sculpt_smooth.cc
- source/blender/editors/uvedit/uvedit_intern.hh
- source/blender/editors/uvedit/uvedit_ops.cc
- source/blender/editors/uvedit/uvedit_path.cc
- source/blender/editors/uvedit/uvedit_rip.cc
- source/blender/editors/uvedit/uvedit_select.cc
- source/blender/editors/uvedit/uvedit_smart_stitch.cc
- source/blender/editors/uvedit/uvedit_unwrap_ops.cc
- source/blender/geometry/intern/mesh_boolean.cc
- source/blender/geometry/intern/mesh_boolean_intern.hh
- source/blender/geometry/intern/mesh_boolean_manifold.cc
- source/blender/io/usd/intern/usd_utils.cc
- source/blender/io/usd/intern/usd_utils.hh
- source/blender/io/usd/intern/usd_writer_mesh.cc
- source/blender/io/usd/intern/usd_writer_pointinstancer.cc
- source/blender/io/usd/intern/usd_writer_points.cc
- source/blender/io/usd/tests/usd_export_test.cc
- source/blender/modifiers/intern/MOD_build.cc
- source/blender/windowmanager/WM_types.hh
- tests/files/modeling/geometry_nodes/mesh/subdivision/color_attribute.blend
- tests/files/usd/usd_materials_attributes.blend
- tests/files/usd/usd_mesh_normals.blend

</details>



The BMesh editing kernel is the core component responsible for mesh manipulation in Blender's Edit Mode. It provides a robust half-edge data structure, a powerful operator system for geometric operations, and mechanisms for selection management. This system underpins many of Blender's advanced modeling tools, including bevel, dissolve, and boolean operations.

## 1. BMesh Data Structure

BMesh (`BMesh` struct) is Blender's primary mesh representation for editing. It is a half-edge data structure, which is particularly well-suited for topological operations because it explicitly stores relationships between vertices, edges, and faces.

### 1.1. Core Elements

The fundamental building blocks of a BMesh are:
*   **Vertices (`BMVert`)**: Represent points in 3D space. Each vertex stores its coordinates (`co`) and a normal vector (`no`).
*   **Edges (`BMEdge`)**: Connect two vertices. Each edge stores pointers to its two constituent vertices (`v1`, `v2`) and a pointer to one of its half-edges (`l`).
*   **Faces (`BMFace`)**: Planar polygons defined by a cycle of loops. Each face stores a pointer to one of its loops (`l_first`) and its length (`len`), which is the number of vertices/edges in the face.
*   **Loops (`BMLoop`)**: Represent the "corner" of a face. A loop connects a vertex to an edge within the context of a specific face. Each loop stores pointers to its vertex (`v`), edge (`e`), and face (`f`). Crucially, loops also link to the next and previous loops in the face (`next`, `prev`) and to the next loop around the same edge (`radial_next`), forming the half-edge structure.

This half-edge structure allows for efficient traversal of mesh topology. For example, from a `BMVert`, you can easily find all incident edges and faces. From a `BMEdge`, you can find the two faces it separates (if it's not a boundary edge). From a `BMFace`, you can iterate through its edges and vertices in order.

Sources:
- [source/blender/editors/include/ED_mesh.hh:24-30]()

### 1.2. Custom Data and Attributes

BMesh elements (vertices, edges, faces, loops) store arbitrary custom data using Blender's `CustomData` system. This is crucial for storing information like UV coordinates, vertex colors, and other per-element attributes.
*   UV coordinates are typically stored as `float2` data on `BMLoop` elements.
*   The system uses offsets (`BMUVOffsets`) to access these layers efficiently during iteration [source/blender/editors/uvedit/uvedit_rip.cc:204-211]().
*   Attributes are handled across different domains (Point, Edge, Face, Corner) [source/blender/geometry/intern/mesh_boolean_manifold.cc:178-180]().

Sources:
- [source/blender/editors/uvedit/uvedit_rip.cc:204-211]()
- [source/blender/geometry/intern/mesh_boolean_manifold.cc:178-180]()

### 1.3. BMesh to Mesh Conversion

The `BMesh` structure is optimized for editing. For rendering and other operations, it needs to be converted to the more compact `Mesh` data structure.
*   This conversion is handled by functions like `EDBM_mesh_make` and `EDBM_mesh_load` [source/blender/editors/include/ED_mesh.hh:114-128]().
*   The `EDBM_update` function [source/blender/editors/include/ED_mesh.hh:166-171]() is a common entry point for tools to trigger this conversion and update the mesh after modifications, often specifying parameters like `calc_looptris` or `is_destructive` [source/blender/editors/include/ED_mesh.hh:157-161]().

Sources:
- [source/blender/editors/include/ED_mesh.hh:114-171]()

Title: "BMesh Data Structure and Conversion"
```mermaid
graph TD
    subgraph "BMesh_Data_Structure"
        BMesh[("BMesh")] --> BMVert[("BMVert")]
        BMesh --> BMEdge[("BMEdge")]
        BMesh --> BMFace[("BMFace")]
        BMesh --> BMLoop[("BMLoop")]

        BMVert -- "co, no" --> Vec3[("float[3]")]
        BMEdge -- "v1, v2" --> BMVert
        BMEdge -- "l (one half-edge)" --> BMLoop
        BMFace -- "l_first, len" --> BMLoop

        BMLoop -- "v (vertex)" --> BMVert
        BMLoop -- "e (edge)" --> BMEdge
        BMLoop -- "f (face)" --> BMFace
        BMLoop -- "next, prev (in face)" --> BMLoop
        BMLoop -- "radial_next (around edge)" --> BMLoop

        BMesh -- "vdata, edata, pdata, ldata" --> CustomData[("CustomData Layers")]
    end

    subgraph "Conversion_and_Update"
        BMEditMesh[("BMEditMesh")] -- "Contains" --> BMesh
        Object[("Object")] -- "ob->data (Mesh)" --> Mesh[("Mesh")]

        BMEditMesh -- "EDBM_mesh_make_from_mesh" --> Mesh
        BMEditMesh -- "EDBM_mesh_make" --> Mesh
        BMEditMesh -- "EDBM_update" --> Mesh
        Mesh -- "BKE_editmesh_from_object" --> BMEditMesh
    end
```

Sources:
- [source/blender/editors/include/ED_mesh.hh:114-171]()
- [source/blender/editors/uvedit/uvedit_rip.cc:204-211]()
- [source/blender/geometry/intern/mesh_boolean_manifold.cc:178-180]()

## 2. BMesh Operator System

The BMesh operator system (`bmo_` functions) provides a standardized way to perform geometric modifications on a BMesh. Operators are designed to be modular and can be chained together.

### 2.1. Operator Definition and Execution

Operators are defined using `BMOpDefine` structures [source/blender/bmesh/intern/bmesh_opdefines.cc:145-174](). They typically have an `exec` callback function. For example, the `MESH_OT_subdivide` operator's execution logic is in `edbm_subdivide_exec` [source/blender/editors/mesh/editmesh_tools.cc:89-139](), which calls the internal `BM_mesh_esubdivide` [source/blender/editors/mesh/editmesh_tools.cc:116-129]().

Operators interact with the BMesh through `BMOperator` and `BMOpSlot` structures. `BMOpSlot`s are used to pass input parameters and retrieve results. The `EDBM_op_callf` and `EDBM_op_call_and_selectf` functions provide convenient wrappers for initializing, executing, and finishing BMesh operators, including handling selection updates [source/blender/editors/mesh/editmesh_utils.cc:183-246]().

Sources:
- [source/blender/editors/mesh/editmesh_tools.cc:89-139]()
- [source/blender/editors/mesh/editmesh_utils.cc:183-246]()

### 2.2. Common Operator Patterns

Many operators follow a similar pattern:
1.  **Get `BMEditMesh`**: Retrieve the `BMEditMesh` from the active object in edit mode using `BKE_editmesh_from_object` [source/blender/editors/mesh/editmesh_tools.cc:110]().
2.  **Read Properties**: Access operator properties using RNA functions like `RNA_int_get`, `RNA_float_get`, `RNA_enum_get` [source/blender/editors/mesh/editmesh_tools.cc:91-101]().
3.  **Perform BMesh Operations**: Call low-level `BM_` functions or other `bmo_` operators to modify the mesh.
4.  **Update Mesh**: After modifications, call `EDBM_update` [source/blender/editors/mesh/editmesh_tools.cc:135]() to convert the modified `BMesh` back to a `Mesh`.

Sources:
- [source/blender/editors/mesh/editmesh_tools.cc:89-139]()
- [source/blender/editors/mesh/editmesh_utils.cc:183-246]()

Title: "BMesh Operator Execution Flow"
```mermaid
graph TD
    UserAction["User Action"] --> WM_Operator["wmOperator MESH_OT_subdivide"]
    WM_Operator -- "ot->exec callback" --> ExecFunc["edbm_subdivide_exec"]
    ExecFunc -- "CTX_data_edit_object" --> Object["Object obedit"]
    ExecFunc -- "BKE_editmesh_from_object" --> EM["BMEditMesh em"]
    ExecFunc -- "RNA_int_get number_cuts" --> OperatorParams["Operator Parameters"]
    OperatorParams --> BM_Mesh_Op["BM_mesh_esubdivide"]
    BM_Mesh_Op -- "Modifies" --> BMesh_Inst["BMesh em->bm"]
    BMesh_Inst -- "EDBM_update" --> Mesh_Inst["Mesh DNA"]
    ExecFunc -- "return OPERATOR_FINISHED" --> WM_Operator
```

Sources:
- [source/blender/editors/mesh/editmesh_tools.cc:89-139]()
- [source/blender/editors/mesh/editmesh_utils.cc:183-246]()

## 3. Selection System

BMesh supports selection of vertices, edges, and faces. The selection state is stored directly on the `BM_ELEM_SELECT` flag of each `BMElem`.

### 3.1. Selection Modes

Blender's Edit Mode allows switching between vertex, edge, and face selection modes (`SCE_SELECT_VERTEX`, `SCE_SELECT_EDGE`, `SCE_SELECT_FACE`). The `BMEditMesh` struct stores the current selection mode in its `selectmode` field [source/blender/editors/mesh/editmesh_select.cc:82-84]().

Sources:
- [source/blender/editors/mesh/editmesh_select.cc:82-84]()

### 3.2. Selection Propagation and Mirroring

*   **Flushing**: Selection states are propagated between element types using `EDBM_selectmode_flush` [source/blender/editors/include/ED_mesh.hh:138-139]().
*   **Mirroring**: `EDBM_select_mirrored` handles symmetrical selection by using a mirror cache initiated by `EDBM_verts_mirror_cache_begin` [source/blender/editors/mesh/editmesh_select.cc:141-176](). It iterates through elements and selects their mirrored counterparts found via `EDBM_verts_mirror_get` [source/blender/editors/mesh/editmesh_select.cc:190-192]().
*   **UV Selection**: Selection in the UV Editor can be synchronized with the 3D view selection (`UV_FLAG_SELECT_SYNC`). This is managed by tracking selection history and flushing states between loops and faces [source/blender/editors/uvedit/uvedit_select.cc:118-125](). The `ED_uvedit_foreach_uv` function iterates over UVs, optionally skipping invisible or non-selected elements, and applies a user-defined function [source/blender/editors/uvedit/uvedit_ops.cc:188-217]().

Sources:
- [source/blender/editors/mesh/editmesh_select.cc:141-244]()
- [source/blender/editors/include/ED_mesh.hh:138-146]()
- [source/blender/editors/uvedit/uvedit_select.cc:118-125]()
- [source/blender/editors/uvedit/uvedit_ops.cc:188-217]()

### 3.3. Selection Utilities

The selection system includes utilities for counting and matching elements:
*   **Comparison**: `is_count_a_match` compares element counts (e.g., for selecting faces by number of sides) [source/blender/editors/mesh/editmesh_select.cc:116-133]().
*   **Symmetry**: `EditMeshSymmetryHelper` provides high-level methods like `apply_on_mirror_verts` to synchronize selection across symmetry axes [source/blender/editors/include/ED_mesh.hh:54-68]().

Sources:
- [source/blender/editors/mesh/editmesh_select.cc:116-133]()
- [source/blender/editors/include/ED_mesh.hh:54-68]()

Title: "BMesh Selection Flow"
```mermaid
graph TD
    UserInteraction["User Interaction"] --> WM_Operator["wmOperator Select"]
    WM_Operator -- "ot->exec callback" --> SelectExecFunc["Selection Exec Function"]
    SelectExecFunc -- "BKE_editmesh_from_object" --> EM["BMEditMesh em"]
    EM -- "selectmode" --> SelectionMode["Selection Mode"]

    subgraph "Selection_Logic"
        SelectExecFunc -- "BM_mesh_elem_hflag_enable" --> BMElemFlags["BM_ELEM_SELECT flags"]
        BMElemFlags -- "EDBM_selectmode_flush" --> PropagateSelection["Propagate Selection"]
        BMElemFlags -- "EDBM_select_mirrored" --> MirrorSelection["Mirror Selection"]
    end

    BMElemFlags -- "Update UI" --> Viewport["3D Viewport"]
    BMElemFlags -- "Update UV Editor" --> UVEditor["UV Editor"]
```

Sources:
- [source/blender/editors/mesh/editmesh_select.cc:141-244]()
- [source/blender/editors/include/ED_mesh.hh:138-146]()

## 4. Key Edit Mode Mesh Operations

### 4.1. Boolean Operations

Blender integrates the Manifold library for high-performance, robust boolean operations [source/blender/geometry/intern/mesh_boolean_manifold.cc:42-45](). The `blender::geometry::boolean::manifold_boolean` function serves as the entry point for these operations.
*   **Data Conversion**: Meshes are converted to `MeshGL` format, storing vertex properties and triangle indices [source/blender/geometry/intern/mesh_boolean_manifold.cc:118-132]().
*   **Attribute Transfer**: Attributes are propagated from the source meshes to the result by mapping domains such as point, edge, and face [source/blender/geometry/intern/mesh_boolean_manifold.cc:178-203]().

Sources:
- [source/blender/geometry/intern/mesh_boolean_manifold.cc:42-203]()

Title: "Manifold Boolean Operation Data Flow"
```mermaid
graph TD
    InputMeshA["Mesh A BKE_mesh"] --> ConvertA["Convert to MeshGL"]
    InputMeshB["Mesh B BKE_mesh"] --> ConvertB["Convert to MeshGL"]

    ConvertA -- "vertProperties, triVerts" --> ManifoldLib["manifold Library"]
    ConvertB -- "vertProperties, triVerts" --> ManifoldLib

    ManifoldLib -- "Boolean Operation" --> ResultManifold["manifold Result"]

    ResultManifold --> ConvertBack["Convert back to BKE_mesh"]
    ConvertBack --> OutputMesh["Output Mesh BKE_mesh"]

    subgraph "Attribute_Handling"
        InputMeshA -- "Attributes" --> AttrTransfer["Attribute Transfer Logic"]
        InputMeshB -- "Attributes" --> AttrTransfer
        AttrTransfer -- "Domain Mapping" --> OutputMesh
    end
```

Sources:
- [source/blender/geometry/intern/mesh_boolean_manifold.cc:42-203]()

### 4.2. Bevel Operation

The bevel tool modifies edges and vertices by creating new faces along the profile of the bevel. The `BM_mesh_bevel` function is the primary entry point for this operation.
*   **EdgeHalf**: Tracks data for one end of an edge involved in a bevel, including its profile index and offset.
*   **Profile**: Defines the geometric shape of the bevel.
*   **MathLayerInfo**: Handles custom loop data like UVs, especially when an odd number of segments leads to ambiguous face choices.

Sources:
- [source/blender/bmesh/tools/bmesh_bevel.cc:84-201]()

### 4.3. UV Editing and Unwrapping

UV editing is tightly integrated with BMesh through loop-based custom data.
*   **Live Unwrap**: Tools like `uvedit_live_unwrap_update` allow for real-time UV updates during mesh manipulation [source/blender/editors/uvedit/uvedit_ops.cc:173-180]().
*   **Selection Mapping**: `BM_uv_element_map_create` generates a specialized map used for operations like stitching, which groups UV vertices based on topology and winding [source/blender/editors/include/ED_mesh.hh:175-180]().
*   **UV Selection**: The `IMAGE_MT_select` menu in the UV Editor provides various selection operators, including `uv.select_all`, `uv.select_box`, `uv.select_similar`, and `uv.select_linked` [scripts/startup/bl_ui/space_image.py:144-174](). These operators interact with the BMesh UV data to modify selection flags.

Sources:
- [source/blender/editors/uvedit/uvedit_ops.cc:173-180]()
- [source/blender/editors/include/ED_mesh.hh:175-180]()
- [scripts/startup/bl_ui/space_image.py:144-174]()

---

# Page: Grease Pencil and Curves

# Grease Pencil and Curves

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- release/datafiles/icons/ops.gpencil.carver.dat
- release/datafiles/icons/ops.gpencil.stroke_trim.dat
- release/datafiles/icons_blend/toolbar.blend
- scripts/startup/bl_ui/properties_data_curve.py
- source/blender/blenkernel/BKE_curves_utils.hh
- source/blender/blenkernel/BKE_displist.h
- source/blender/blenkernel/BKE_grease_pencil.hh
- source/blender/blenkernel/BKE_grease_pencil_fills.hh
- source/blender/blenkernel/BKE_vfont.hh
- source/blender/blenkernel/BKE_vfontdata.hh
- source/blender/blenkernel/intern/curve.cc
- source/blender/blenkernel/intern/curves_utils.cc
- source/blender/blenkernel/intern/displist.cc
- source/blender/blenkernel/intern/grease_pencil.cc
- source/blender/blenkernel/intern/grease_pencil_fills.cc
- source/blender/blenkernel/intern/mask_rasterize.cc
- source/blender/blenkernel/intern/object_dupli.cc
- source/blender/blenkernel/intern/vfont.cc
- source/blender/blenkernel/intern/vfont_curve.cc
- source/blender/blenkernel/intern/vfontdata_freetype.cc
- source/blender/blenlib/BLI_delaunay_2d.hh
- source/blender/blenlib/BLI_index_mask_expression.hh
- source/blender/blenlib/intern/array_store.cc
- source/blender/blenlib/intern/delaunay_2d.cc
- source/blender/blenlib/intern/mesh_intersect.cc
- source/blender/blenlib/tests/BLI_delaunay_2d_test.cc
- source/blender/draw/engines/overlay/overlay_paint.hh
- source/blender/draw/engines/overlay/overlay_text.hh
- source/blender/draw/intern/draw_cache_impl_grease_pencil.cc
- source/blender/editors/curve/curve_intern.hh
- source/blender/editors/curve/editfont.cc
- source/blender/editors/curves/intern/curves_masks.cc
- source/blender/editors/curves/intern/curves_ops.cc
- source/blender/editors/curves/intern/curves_selection.cc
- source/blender/editors/grease_pencil/CMakeLists.txt
- source/blender/editors/grease_pencil/intern/grease_pencil_boolean.cc
- source/blender/editors/grease_pencil/intern/grease_pencil_carver.cc
- source/blender/editors/grease_pencil/intern/grease_pencil_edit.cc
- source/blender/editors/grease_pencil/intern/grease_pencil_geom.cc
- source/blender/editors/grease_pencil/intern/grease_pencil_merge.cc
- source/blender/editors/grease_pencil/intern/grease_pencil_primitive.cc
- source/blender/editors/grease_pencil/intern/grease_pencil_segments_geom.cc
- source/blender/editors/grease_pencil/intern/grease_pencil_select.cc
- source/blender/editors/grease_pencil/intern/grease_pencil_trim.cc
- source/blender/editors/grease_pencil/intern/grease_pencil_utils.cc
- source/blender/editors/grease_pencil/tests/grease_pencil_boolean_test.cc
- source/blender/editors/grease_pencil/tests/grease_pencil_trim_test.cc
- source/blender/editors/include/ED_curves.hh
- source/blender/editors/include/ED_grease_pencil.hh
- source/blender/editors/interface/eyedroppers/eyedropper_grease_pencil_color.cc
- source/blender/editors/lattice/editlattice_select.cc
- source/blender/editors/mesh/editmesh_knife.cc
- source/blender/editors/mesh/editmesh_knife_project.cc
- source/blender/editors/pointcloud/intern/selection.cc
- source/blender/editors/sculpt_paint/grease_pencil/erase.cc
- source/blender/editors/sculpt_paint/grease_pencil/fill.cc
- source/blender/editors/sculpt_paint/grease_pencil/paint.cc
- source/blender/editors/sculpt_paint/grease_pencil/paint_cursor.cc
- source/blender/geometry/GEO_curves_remove_and_split.hh
- source/blender/geometry/intern/curves_remove_and_split.cc
- source/blender/geometry/intern/merge_layers.cc
- source/blender/geometry/intern/subdivide_curves.cc
- source/blender/geometry/intern/trim_curves.cc
- source/blender/io/wavefront_obj/importer/importer_mesh_utils.cc
- source/blender/makesdna/DNA_curve_enums.h
- source/blender/makesdna/DNA_curve_types.h
- source/blender/modifiers/intern/MOD_grease_pencil_armature.cc
- source/blender/nodes/geometry/nodes/node_geo_curve_fill.cc
- source/blender/nodes/geometry/nodes/node_geo_string_to_curves.cc
- source/blender/python/mathutils/mathutils_geometry.cc
- tests/files/io_tests/obj/faces_invalid_or_with_holes.obj
- tests/files/io_tests/obj/reference/faces_invalid_or_with_holes.txt

</details>



This page details the data model for Grease Pencil 3 (layers, drawings, strokes), the Curves geometry type, and their associated editing operators and rendering integration within Blender.

## Grease Pencil 3 Data Model

Grease Pencil 3 (GPv3) represents 2D animation and drawing data within Blender. It is built upon the `CurvesGeometry` data structure, allowing it to leverage many of the same tools and concepts as other curve-based geometry.

### GreasePencil ID

The top-level data block for Grease Pencil is the `GreasePencil` ID type. This ID contains all the layers, drawings, and associated data for a Grease Pencil object.

```mermaid
graph TD
    A["GreasePencil ID (DNA_grease_pencil_types.h)"] --> B["Layer Groups"]
    A --> C["Layers"]
    A --> D["Drawings"]
    A --> E["Attribute Storage"]
```
Sources:
- [source/blender/blenkernel/intern/grease_pencil.cc:104-104]()

### Layer Groups and Layers

Grease Pencil data is organized into `greasepencil::LayerGroup` and `greasepencil::Layer` structures. Layers are contained within layer groups, forming a hierarchical structure. Each layer can contain multiple drawings.

- **`greasepencil::LayerGroup`**: Represents a container for organizing layers and other layer groups. It has properties like visibility and animation status.
- **`greasepencil::Layer`**: Contains the actual drawing data. It holds a `ListBase` of `GreasePencilDrawingFrame` objects, which in turn reference `GreasePencilDrawing` data [source/blender/blenkernel/BKE_grease_pencil.hh:100-100](). Layers also manage their transformation into world space via `to_world_space` [source/blender/editors/grease_pencil/intern/grease_pencil_utils.cc:54-55]().

The visibility of layers and groups can be animated, which is tracked by `is_visibility_animated_` runtime flags [source/blender/blenkernel/intern/grease_pencil.cc:143-169]().

```mermaid
graph TD
    GP["GreasePencil ID"] --> LG["greasepencil::LayerGroup"]
    LG --> LG2["greasepencil::LayerGroup"]
    LG --> L["greasepencil::Layer (BKE_grease_pencil.hh)"]
    LG2 --> L2["greasepencil::Layer"]
    L --> DF["GreasePencilDrawingFrame"]
    DF --> D["GreasePencilDrawing"]
```
Sources:
- [source/blender/blenkernel/intern/grease_pencil.cc:107-108]()
- [source/blender/blenkernel/intern/grease_pencil.cc:129-130]()
- [source/blender/blenkernel/intern/grease_pencil.cc:143-169]()
- [source/blender/blenkernel/BKE_grease_pencil.hh:100-100]()
- [source/blender/editors/grease_pencil/intern/grease_pencil_utils.cc:54-55]()

### Drawings and Strokes

A `GreasePencilDrawing` object holds the actual stroke data for a specific frame. This stroke data is stored as a `bke::CurvesGeometry` instance [source/blender/blenkernel/BKE_grease_pencil.hh:110-110]().

- **`GreasePencilDrawing`**: Contains a `bke::CurvesGeometry` object, which is the core representation of the strokes. It provides access to attributes like opacities and radii.
- **`bke::CurvesGeometry`**: This is a generic geometry type used for various curve-based data in Blender. For Grease Pencil, it stores the individual strokes. It manages points, curves (strokes), and their attributes.

```mermaid
graph TD
    D["GreasePencilDrawing (BKE_grease_pencil.hh)"] --> CG["bke::CurvesGeometry (BKE_curves.hh)"]
    CG --> P["Points"]
    CG --> C["Curves (Strokes)"]
    CG --> A["Attributes"]
```
Sources:
- [source/blender/blenkernel/BKE_grease_pencil.hh:110-110]()

### Attributes

Both `GreasePencil` and `CurvesGeometry` utilize the `bke::AttributeStorage` system for managing various data attributes. This system allows for flexible storage of data associated with different domains (e.g., point, curve).

Key attributes for Grease Pencil strokes stored in `CurvesGeometry` include:
- `position`: `float3` for point coordinates [source/blender/blenkernel/intern/curves_geometry.cc:79-79]()
- `radius`: `float` for stroke thickness [source/blender/blenkernel/intern/curves_geometry.cc:80-80]()
- `opacity`: `float` for stroke transparency [source/blender/editors/grease_pencil/intern/grease_pencil_edit.cc:150-150]()
- `cyclic`: `bool` indicating if a curve is closed [source/blender/blenkernel/intern/curves_geometry.cc:82-82]()
- `material_index`: `int` for material assignment.
- `.selection`: `bool` for point selection status [source/blender/editors/grease_pencil/intern/grease_pencil_edit.cc:133-134]()

Sources:
- [source/blender/blenkernel/intern/grease_pencil.cc:111-112]()
- [source/blender/editors/grease_pencil/intern/grease_pencil_edit.cc:150-150]()
- [source/blender/editors/grease_pencil/intern/grease_pencil_edit.cc:133-134]()
- [source/blender/blenkernel/intern/curves_geometry.cc:79-80]()
- [source/blender/blenkernel/intern/curves_geometry.cc:82-82]()

## Curves Geometry Type

The `bke::CurvesGeometry` class is a fundamental data structure for representing curve-based geometry in Blender. It is used by Grease Pencil, as well as other curve objects like the new Hair system and evaluated text.

### Structure of CurvesGeometry

A `CurvesGeometry` object stores:
- `point_num`: Total number of points across all curves [source/blender/blenkernel/intern/curves_geometry.cc:120-120]().
- `curve_num`: Total number of curves (strokes) [source/blender/blenkernel/intern/curves_geometry.cc:121-121]().
- `curve_offsets`: An array storing the starting index of each curve's points in the global point array [source/blender/blenkernel/intern/curves_geometry.cc:86-86]().
- `attribute_storage`: The modern `bke::AttributeStorage` for all curve and point attributes [source/blender/blenkernel/intern/curves_geometry.cc:122-122]().

```mermaid
graph TD
    CG["bke::CurvesGeometry (BKE_curves.hh)"] --> PN["point_num: int"]
    CG --> CN["curve_num: int"]
    CG --> CO["curve_offsets: int*"]
    CG --> AS["attribute_storage: bke::AttributeStorage"]
    CG --> PD["point_data: CustomData"]
    CG --> CL["curve_data_legacy: CustomData"]
```
Sources:
- [source/blender/blenkernel/intern/curves_geometry.cc:120-122]()
- [source/blender/blenkernel/intern/curves_geometry.cc:86-86]()

### Selection and Point Management

The system supports multiple curve types (Poly, Bezier, NURBS). For Bezier curves, selection attributes are split to handle handles independently.

| Attribute Name | Domain | Type | Purpose |
| :--- | :--- | :--- | :--- |
| `.selection` | Point/Curve | Bool | Primary selection state |
| `.selection_handle_left` | Point | Bool | Bezier left handle selection |
| `.selection_handle_right` | Point | Bool | Bezier right handle selection |

Sources:
- [source/blender/editors/curves/intern/curves_selection.cc:126-149]()
- [source/blender/editors/include/ED_curves.hh:159-173]()

## VFont and Text to Curves

Blender provides utilities to convert `VFont` (Vector Fonts) into curves, which is heavily used by the "String to Curves" Geometry Node and Text objects.

### Font Handling Pipeline
The `blf` (Blender Font) and `BKE_vfont` subsystems interact with FreeType to generate curve data.
- **`vfont_char_ensure_with_lock`**: Lazily initializes font data and loads specific characters using FreeType [source/blender/blenkernel/intern/vfont_curve.cc:128-156]().
- **`blf_glyph_ensure`**: Manages the glyph cache, creating or loading rendered bitmap glyphs or curve outlines [source/blender/blenfont/intern/blf_glyph.cc:195-197]().

### String to Curves Node
The `node_geo_string_to_curves.cc` implementation converts text strings into `CurvesGeometry` instances, supporting alignment and spacing.
- **Pivot Modes**: Supports various pivot points like `MIDPOINT`, `TOP_LEFT`, etc. [source/blender/nodes/geometry/nodes/node_geo_string_to_curves.cc:107-128]().
- **Overflow Handling**: Options for `SCALE_TO_FIT` or `TRUNCATE` based on text box dimensions [source/blender/nodes/geometry/nodes/node_geo_string_to_curves.cc:33-51]().

Sources:
- [source/blender/blenkernel/intern/vfont_curve.cc:128-156]()
- [source/blender/nodes/geometry/nodes/node_geo_string_to_curves.cc:33-128]()

## Editing Operators

Grease Pencil and Curves share many editing operators, often leveraging the same underlying geometry processing functions.

### Selection Systems
Selection is managed via boolean attributes on the `Point` or `Curve` domains.
- **`retrieve_selected_points`**: Returns an `IndexMask` of selected points for a given `CurvesGeometry` [source/blender/editors/curves/intern/curves_selection.cc:79-84]().
- **`retrieve_selected_curves`**: Determines if a curve is selected based on its points or curve-domain selection attribute [source/blender/editors/curves/intern/curves_selection.cc:28-71]().
- **`apply_mask_as_selection`**: Applies an `IndexMask` to the selection attribute using a specific `eSelectOp` (Set, Add, Subtract) [source/blender/editors/grease_pencil/intern/grease_pencil_select.cc:115-137]().

### Geometry Processing
Editing operators frequently call into the `geometry` namespace for smoothing, resampling, and subdividing.
- **Smoothing**: `grease_pencil_stroke_smooth_exec` uses `geometry::smooth_curve_attribute` to iteratively relax positions, opacities, or radii [source/blender/editors/grease_pencil/intern/grease_pencil_edit.cc:95-178]().
- **Pen Tool**: The `PenToolOperation` class provides a common interface for interactive curve editing, including projection from screen to layer space [source/blender/editors/include/ED_curves.hh:73-139]().

Sources:
- [source/blender/editors/curves/intern/curves_selection.cc:28-71]()
- [source/blender/editors/curves/intern/curves_selection.cc:79-84]()
- [source/blender/editors/grease_pencil/intern/grease_pencil_select.cc:115-137]()
- [source/blender/editors/grease_pencil/intern/grease_pencil_edit.cc:95-178]()
- [source/blender/editors/include/ED_curves.hh:73-139]()

## Materials and Shading

Grease Pencil materials are unique in that they support both stroke and fill properties within a single `Material` ID.

### Material Data Structure
The `Material` struct contains GP-specific settings within its `gp_style` member, which is a `MaterialGPencilStyle` struct [source/blender/makesdna/DNA_material_types.h:100-100]().
- **Stroke**: Managed via `stroke_rgba` and stroke style (Solid, Texture, etc.) [source/blender/makesdna/DNA_material_types.h:102-102]().
- **Fill**: Managed via `fill_rgba` and fill style [source/blender/makesdna/DNA_material_types.h:103-103]().

```mermaid
graph LR
    MAT["Material (DNA_material_types.h)"] -- "gp_style" --> GP_STYLE["MaterialGPencilStyle (DNA_material_types.h)"]
    GP_STYLE --> S_COL["stroke_rgba: float[4]"]
    GP_STYLE --> F_COL["fill_rgba: float[4]"]
    GP_STYLE --> MIX_COL["mix_rgba: float[4]"]
```
Sources:
- [source/blender/makesdna/DNA_material_types.h:100-100]()
- [source/blender/makesdna/DNA_material_types.h:102-103]()

## Rendering and GPU Integration

### Glyph Batching
For high-performance text rendering, the `blf` system uses a batching mechanism.
- **`blf_batch_draw_begin`**: Initializes the `BatchBLF` and sets up the storage buffer for glyph data [source/blender/blenfont/intern/blf_font.cc:208-230]().
- **`g_batch`**: A global `BatchBLF` structure that groups strings together to minimize draw calls [source/blender/blenfont/intern/blf_font.cc:61-61]().

### Grease Pencil Batch Cache
The `GreasePencilBatchCache` stores GPU-ready data for Grease Pencil objects, including vertex buffers and index buffers. It is invalidated when geometry changes (e.g., via `ID_RECALC_GEOMETRY`) [source/blender/editors/grease_pencil/intern/grease_pencil_edit.cc:181-182](). The cache is managed by `grease_pencil_batch_cache_get`, `grease_pencil_batch_cache_init`, and `grease_pencil_batch_cache_clear` functions [source/blender/draw/intern/draw_cache_impl_grease_pencil.cc:152-218]().

```mermaid
graph TD
    GP_ID["GreasePencil ID"] --> CACHE_GET["grease_pencil_batch_cache_get (draw_cache_impl_grease_pencil.cc)"]
    CACHE_GET --> VALIDATE{"Cache Valid?"}
    VALIDATE -- No --> CLEAR["grease_pencil_batch_cache_clear (draw_cache_impl_grease_pencil.cc)"]
    CLEAR --> INIT["grease_pencil_batch_cache_init (draw_cache_impl_grease_pencil.cc)"]
    INIT --> FILL["Fill VBO/IBO from CurvesGeometry"]
    VALIDATE -- Yes --> BATCH["Return gpu::Batch"]
```
Sources:
- [source/blender/blenfont/intern/blf_font.cc:61-230]()
- [source/blender/editors/grease_pencil/intern/grease_pencil_edit.cc:181-182]()
- [source/blender/draw/intern/draw_cache_impl_grease_pencil.cc:152-218]()

---

# Page: Geometry Nodes Processing and BLI Foundations

# Geometry Nodes Processing and BLI Foundations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/blender/blenkernel/BKE_geometry_set.hh
- source/blender/blenkernel/BKE_volume_grid.hh
- source/blender/blenkernel/intern/boids.cc
- source/blender/blenkernel/intern/geometry_set.cc
- source/blender/blenkernel/intern/mesh_convert.cc
- source/blender/blenlib/BLI_array_utils.hh
- source/blender/blenlib/BLI_kdtree.hh
- source/blender/blenlib/BLI_offset_indices.hh
- source/blender/blenlib/intern/array_utils.cc
- source/blender/blenlib/intern/offset_indices.cc
- source/blender/blenlib/tests/BLI_kdtree_test.cc
- source/blender/blenlib/tests/BLI_offset_indices_test.cc
- source/blender/bmesh/operators/bmo_removedoubles.cc
- source/blender/bmesh/tools/bmesh_decimate_collapse.cc
- source/blender/editors/curve/editcurve_select.cc
- source/blender/editors/curves/intern/curves_edit.cc
- source/blender/editors/curves/intern/join.cc
- source/blender/editors/grease_pencil/tests/grease_pencil_merge_test.cc
- source/blender/editors/mesh/editmesh_select_similar.cc
- source/blender/editors/metaball/mball_edit.cc
- source/blender/editors/object/object_add.cc
- source/blender/editors/object/object_modifier.cc
- source/blender/editors/pointcloud/intern/join.cc
- source/blender/editors/space_spreadsheet/spreadsheet_column_values.hh
- source/blender/editors/util/select_utils.cc
- source/blender/functions/FN_field.hh
- source/blender/functions/intern/field.cc
- source/blender/functions/intern/field_evaluation.cc
- source/blender/functions/tests/FN_field_test.cc
- source/blender/geometry/GEO_join_geometries.hh
- source/blender/geometry/GEO_merge_layers.hh
- source/blender/geometry/GEO_realize_instances.hh
- source/blender/geometry/GEO_reorder.hh
- source/blender/geometry/intern/join_geometries.cc
- source/blender/geometry/intern/mesh_to_curve_convert.cc
- source/blender/geometry/intern/realize_instances.cc
- source/blender/geometry/intern/reorder.cc
- source/blender/geometry/tests/GEO_realize_instances_test.cc
- source/blender/modifiers/intern/MOD_grease_pencil_array.cc
- source/blender/modifiers/intern/MOD_grease_pencil_mirror.cc
- source/blender/modifiers/intern/MOD_grease_pencil_multiply.cc
- source/blender/nodes/function/nodes/node_fn_boolean_math.cc
- source/blender/nodes/function/nodes/node_fn_random_value.cc
- source/blender/nodes/function/nodes/node_fn_rotate_euler.cc
- source/blender/nodes/geometry/nodes/node_geo_distribute_points_on_faces.cc
- source/blender/nodes/geometry/nodes/node_geo_filter_list.cc
- source/blender/nodes/geometry/nodes/node_geo_grease_pencil_to_curves.cc
- source/blender/nodes/geometry/nodes/node_geo_index_of_nearest.cc
- source/blender/nodes/geometry/nodes/node_geo_input_curve_tilt.cc
- source/blender/nodes/geometry/nodes/node_geo_input_edge_smooth.cc
- source/blender/nodes/geometry/nodes/node_geo_input_face_smooth.cc
- source/blender/nodes/geometry/nodes/node_geo_input_instance_transform.cc
- source/blender/nodes/geometry/nodes/node_geo_input_material_index.cc
- source/blender/nodes/geometry/nodes/node_geo_input_position.cc
- source/blender/nodes/geometry/nodes/node_geo_input_radius.cc
- source/blender/nodes/geometry/nodes/node_geo_instance_on_points.cc
- source/blender/nodes/geometry/nodes/node_geo_mesh_to_points.cc
- source/blender/nodes/geometry/nodes/node_geo_points_to_vertices.cc
- source/blender/nodes/geometry/nodes/node_geo_realize_instances.cc
- source/blender/nodes/geometry/nodes/node_geo_set_nurbs_order.cc
- source/blender/nodes/geometry/nodes/node_geo_set_position.cc
- source/blender/nodes/geometry/nodes/node_geo_sort_elements.cc
- source/blender/nodes/geometry/nodes/node_geo_sort_list.cc
- source/blender/nodes/geometry/nodes/node_geo_tool_set_selection.cc
- tests/files/compositor/utilities/compositor_renders/node_utility_random_value.png
- tests/files/compositor/utilities/node_utility_random_value.blend
- tests/files/modeling/geometry_nodes/attributes/capture_attribute_selection.blend
- tests/files/modeling/geometry_nodes/geometry/array_rotation.blend
- tests/files/modeling/geometry_nodes/geometry/mesh_to_points_empty_selection.blend
- tests/files/modeling/geometry_nodes/instance/realize_instances_preserve_normals.blend
- tests/files/modeling/geometry_nodes/list/filter.blend
- tests/files/modeling/geometry_nodes/list/sort_reverse_list.blend
- tests/files/modeling/geometry_nodes/simulation/empty_pointcloud_realization.blend
- tests/files/modeling/geometry_nodes/utilities/nan_value.blend

</details>



## Purpose and Scope

This page documents Blender's geometry processing subsystem, the foundational data structures and algorithms in `blenlib` (`BLI`), and the fields and multi-function evaluation framework in `functions/`. It details how geometry nodes evaluate expressions across element domains, how spatial structures like KD-trees accelerate geometry queries, and how algorithms like instance realization and point distribution are implemented in C++.

---

## 1. Core BLI Utilities for Geometry Processing

Blender's geometry algorithms rely heavily on core library (`BLI`) utilities designed for high-performance array manipulation, sparse indexing, and spatial partitioning.

### Array Utilities (`BLI_array_utils.hh`)
The `blender::array_utils` namespace provides optimized parallel and serial routines for copying, gathering, scattering, and counting array data [source/blender/blenlib/BLI_array_utils.hh:24-194]().
- **`copy`**: Copies elements between `VArray` and `MutableSpan` with automatic grain-size determination based on execution mode [source/blender/blenlib/BLI_array_utils.hh:53-85]().
- **`gather`**: Gathers indexed values from a source array or virtual array into a destination span [source/blender/blenlib/BLI_array_utils.hh:177-194](). Implementation details handle threading via `blender::threading::parallel_for` [source/blender/blenlib/intern/array_utils.cc:63-80]().
- **`scatter`**: Writes source span elements into destination indices [source/blender/blenlib/BLI_array_utils.hh:141-172]().
- **`count_indices`**: Computes histogram counts for index arrays, dynamically selecting between serial, atomic, and thread-local enumerable strategies based on group and index scale [source/blender/blenlib/intern/array_utils.cc:102-188]().

```mermaid
graph TD
    A["array_utils::gather"] --> B["GVArray::materialize_compressed"]
    B --> C["threading::parallel_for"]
    C --> D["GMutableSpan dst"]
```
*Sources:* `source/blender/blenlib/BLI_array_utils.hh:53-194](), `source/blender/blenlib/intern/array_utils.cc:27-188`()

### KD-Tree Spatial Search (`BLI_kdtree.hh`)
Spatial queries, such as nearest neighbor searches during point distribution or geometry welding, use `KDTree` [source/blender/blenlib/BLI_kdtree.hh:9-212]().
- **`kdtree_new`**: Allocates and initializes a KD-tree for a maximum node capacity [source/blender/blenlib/BLI_kdtree.hh:65-82]().
- **`kdtree_insert`**: Appends coordinate entries with an associated index [source/blender/blenlib/BLI_kdtree.hh:95-116]().
- **`kdtree_balance`**: Recursively sorts nodes around a median axis using a quick-sort style partitioning step to ensure spatial balance [source/blender/blenlib/BLI_kdtree.hh:120-198]().
- **`kdtree_find_nearest_cb`**: Traverses the balanced tree using a stack-based algorithm, executing a filter callback on candidate nodes [source/blender/blenlib/BLI_kdtree.hh:207-246]().

*Sources:* `source/blender/blenlib/BLI_kdtree.hh:9-246`()

---

## 2. Fields and Multi-Function Framework (`functions/`)

The `functions` subsystem (`fn`) implements Blender's anonymous attribute and geometry fields architecture. A field represents a lazily-evaluated function mapping element contexts to values [source/blender/functions/FN_field.hh:11-27]().

### `GField` and `Field<T>`
- **`GField`**: A runtime-typed field abstraction holding a variant of different node types: `Input`, `MultiFn`, `FieldRef`, `ConstantRef`, `TrivialInlineConstant`, or `OwnedConstant` [source/blender/functions/FN_field.hh:55-112]().
- **`Field<T>`**: A type-safe wrapper over `GField` that shares an identical bit-level layout [source/blender/functions/FN_field.hh:187-191]().
- **Constants**: `GField::from_constant` inspects whether a type fits within a `TrivialInlineConstant` (16 bytes, 8-byte alignment) or allocates an `OwnedConstant` [source/blender/functions/intern/field.cc:24-35]().
- **Deep Hashing**: `FieldHashDeep` performs a post-order DFS traversal with cycle and diamond-dependency detection using `XXH3_128bits` to uniquely identify identical sub-graphs [source/blender/functions/intern/field.cc:113-173]().

```mermaid
graph TD
    A["GField"] --> B["Variant"]
    B --> C["GField::Input"]
    B --> D["GField::MultiFn"]
    B --> E["GField::ConstantRef"]
    B --> F["GField::TrivialInlineConstant"]
```
*Sources:* `source/blender/functions/FN_field.hh:37-191](), `source/blender/functions/intern/field.cc:19-173`()

---

## 3. Geometry Processing Algorithms

Geometry processing operations consume field evaluations, domain domains, and spatial structures to transform geometry sets.

### Realize Instances (`realize_instances.cc`)
The realization node flattens geometry instance hierarchies into concrete components (meshes, curves, point clouds) [source/blender/geometry/intern/realize_instances.cc:9-47]().
- **`RealizeMeshTask` & `MeshRealizeInfo`**: Collect vertex positions, edge spans, face offset indices, and attributes across instances, applying cumulative `float4x4` transformations [source/blender/geometry/intern/realize_instances.cc:109-136]().
- **`AttributeFallbacksArray`**: Manages attribute values used as fallbacks when target geometries lack specific attributes present on the parent instance [source/blender/geometry/intern/realize_instances.cc:67-77]().

```mermaid
graph TD
    A["geometry::realize_instances"] --> B["RealizeMeshTask"]
    B --> C["MeshRealizeInfo"]
    C --> D["AttributeFallbacksArray"]
    D --> E["MeshElementStartIndices"]
```
*Sources:* `source/blender/geometry/intern/realize_instances.cc:39-223`()

### Point Distribution (`node_geo_distribute_points_on_faces.cc`)
The distribute points node places points across mesh faces using either random or Poisson disk sampling [source/blender/nodes/geometry/nodes/node_geo_distribute_points_on_faces.cc:32-91]().
- **`calc_tri_point_offsets`**: Calculates probabilistic point counts per corner triangle using face area, density fields, and a hashed random number generator (`RandomNumberGenerator`, `noise::hash`) [source/blender/nodes/geometry/nodes/node_geo_distribute_points_on_faces.cc:113-162]().
- **`sample_bary_coords`**: Computes barycentric coordinates and interpolated normals to map distributed points onto mesh surface triangles [source/blender/nodes/geometry/nodes/node_geo_distribute_points_on_faces.cc:164-174]().

*Sources:* `source/blender/nodes/geometry/nodes/node_geo_distribute_points_on_faces.cc:32-174`()

### Mesh to Points Conversion (`node_geo_mesh_to_points.cc`)
Converts mesh vertices, edges, faces, or corners into point clouds [source/blender/nodes/geometry/nodes/node_geo_mesh_to_points.cc:29-47]().
- **`geometry_set_mesh_to_points`**: Evaluates position, radius, and selection fields using `fn::FieldEvaluator` on a `bke::MeshFieldContext` [source/blender/nodes/geometry/nodes/node_geo_mesh_to_points.cc:61-95]().
- **Array Sharing**: Checks whether positions can be shared directly via `bke::AttributeInitShared` or if elements must be gathered using `array_utils::gather` [source/blender/nodes/geometry/nodes/node_geo_mesh_to_points.cc:96-126]().

```mermaid
graph TD
    A["NodeGeometryMeshToPoints::node_geo_exec"] --> B["geometry_set_mesh_to_points"]
    B --> C["bke::MeshFieldContext"]
    C --> D["fn::FieldEvaluator"]
    D --> E["array_utils::gather"]
    E --> F["PointCloud"]
```
*Sources:* `source/blender/nodes/geometry/nodes/node_geo_mesh_to_points.cc:61-176](), `source/blender/blenkernel/intern/geometry_set.cc`()

---

# Page: Python API and Scripting

# Python API and Scripting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- source/blender/blenlib/intern/mesh_boolean.cc
- source/blender/imbuf/movie/CMakeLists.txt
- source/blender/makesrna/RNA_access.hh
- source/blender/makesrna/RNA_define.hh
- source/blender/makesrna/RNA_path.hh
- source/blender/makesrna/RNA_types.hh
- source/blender/makesrna/intern/CMakeLists.txt
- source/blender/makesrna/intern/makesrna.cc
- source/blender/makesrna/intern/rna_access.cc
- source/blender/makesrna/intern/rna_define.cc
- source/blender/makesrna/intern/rna_internal_types.hh
- source/blender/makesrna/intern/rna_path.cc
- source/blender/makesrna/intern/rna_path_test.cc
- source/blender/makesrna/intern/rna_rna.cc
- source/blender/python/intern/bpy_props.cc
- source/blender/python/intern/bpy_rna.cc
- source/blender/python/intern/bpy_rna.hh
- tests/python/bl_pyapi_idprop.py
- tests/python/bl_pyapi_prop.py
- tests/python/bl_pyapi_prop_array.py

</details>



Blender offers comprehensive Python integration, allowing users and developers to automate tasks, build custom tools, and extend core features. The Python API bridges user scripts with Blender's underlying data structures via the RNA (Runtime New API) system, and provides specialized high-performance modules for mathematics, mesh manipulation, and GPU operations [source/blender/python/intern/bpy_rna.cc:8-13]().

This page provides a high-level overview of Blender's Python architecture. Child pages cover the technical details of individual subsystems.

---

## RNA System and bpy

The `bpy` module serves as the primary bridge between Python scripts and Blender's internal data structures [source/blender/python/intern/bpy_rna.cc:8-13](). At its core, the RNA system maps C structs and properties into runtime descriptors represented by `StructRNA` and `PropertyRNA` [source/blender/makesrna/intern/rna_access.cc:90-108](). In Python, these are exposed through wrapper types such as `BPy_StructRNA` and `BPy_PropertyRNA` [source/blender/python/intern/bpy_rna.cc:11-13]().

Through `bpy`, scripts can access the active scene context (`bContext`), evaluate animation paths, register custom operators or panels, and define custom properties using `bpy.props` [source/blender/python/intern/bpy_props.cc:8-11](). The RNA system is initialized at startup via `RNA_init`, which builds global hash maps of all available public structures [source/blender/makesrna/intern/rna_access.cc:88-108]().

For details, see [RNA System and bpy](#12.1).

Title: RNA-to-Python Bridge Architecture
```mermaid
graph TD
    subgraph "C++ Core"
        DNA["DNA Data Structures (DNA_*.h)"]
        RNA_System["RNA System (RNA_access.cc)"]
        Context["Context Management (BKE_context.hh)"]
        DNA --- RNA_System
    end

    subgraph "Python Integration Layer"
        BPy_Struct["BPy_StructRNA (bpy_rna.cc)"]
        BPy_Prop["BPy_PropertyRNA (bpy_rna.cc)"]
        BPy_Props["bpy.props Module (bpy_props.cc)"]
        RNA_Init["RNA_init() (rna_access.cc)"]
    end

    subgraph "Python Scripting Space"
        Python_API["bpy.data / bpy.context / bpy.ops"]
    end

    RNA_System -- "Registers StructRNA" --> BPy_Struct
    RNA_System -- "Registers PropertyRNA" --> BPy_Prop
    Context -- "Exposed via" --> Python_API
    BPy_Struct -- "Wraps PointerRNA" --> Python_API
    BPy_Props -- "Defines Custom Properties" --> BPy_Struct
    RNA_Init -- "Populates structs_map" --> RNA_System
```
Sources: [source/blender/python/intern/bpy_rna.cc:8-13](), [source/blender/makesrna/intern/rna_access.cc:88-108](), [source/blender/python/intern/bpy_props.cc:8-11]()

---

## Python Modules and Add-ons

In addition to core data access via `bpy`, Blender bundles several specialized Python modules implemented in C++ for maximum performance during numerical and geometric operations [source/blender/python/intern/bpy_rna.cc:81-83](). 

Key modules include:
* **`mathutils`**: High-performance vector, matrix, quaternion, and euler arithmetic operations [source/blender/python/mathutils/mathutils.hh:1-10]().
* **`bmesh`**: Low-level topological mesh editing kernel exposing vertices, edges, and faces to Python scripts [source/blender/python/bmesh/bmesh_py_api.hh:1-10]().
* **`gpu`**: Direct access to Blender's GPU drawing abstraction, shader compilation, and buffer management [source/blender/python/gpu/gpu_py_api.hh:1-10]().

Add-ons and extensions are integrated using package management utilities (`bl_pkg`) that handle registration, dependencies, and user preferences.

For details, see [Python Modules and Add-ons](#12.2).

Title: Python Extension Modules to C++ Subsystems
```mermaid
graph TD
    subgraph "C++ Backend Engines"
        MathLib["BLI Math Subsystem (BLI_math_base_c.hh)"]
        BMeshKernel["BMesh Editing Kernel (bmesh.hh)"]
        GPUBackend["GPU Abstraction Layer (gpu_py_api.hh)"]
    end

    subgraph "Python Module Space"
        MathUtils["mathutils Module (mathutils.hh)"]
        BMeshPy["bmesh Module (bmesh_py_api.hh)"]
        GPUPy["gpu Module (gpu_py_api.hh)"]
    end

    subgraph "Python User Script"
        Script["User Add-on / Script"]
    end

    MathLib -- "Accelerates" --> MathUtils
    BMeshKernel -- "Exposes API" --> BMeshPy
    GPUBackend -- "Wraps context" --> GPUPy
    MathUtils --> Script
    BMeshPy --> Script
    GPUPy --> Script
```
Sources: [source/blender/python/intern/bpy_rna.cc:81-83](), [source/blender/python/mathutils/mathutils.hh:1-10](), [source/blender/python/bmesh/bmesh_py_api.hh:1-10](), [source/blender/python/gpu/gpu_py_api.hh:1-10]()

---

## Documentation and Code Generation

Blender's Python API definitions and associated documentation are largely maintained and verified via automated build tools. The `makesrna` utility parses structural C++ definitions during the build process to generate the necessary registration code and header files (such as `rna_prototypes_gen.hh`) [source/blender/makesrna/intern/CMakeLists.txt:147-155]() [source/blender/makesrna/intern/makesrna.cc:1-10](). This guarantees complete synchronization between internal C data types and the attributes exposed in `bpy.types`.

| Module / Tool | Purpose | Primary Code Entity / File |
| :--- | :--- | :--- |
| `makesrna` | Code generator for RNA types | `source/blender/makesrna/intern/makesrna.cc` [source/blender/makesrna/intern/makesrna.cc:1-10]() |
| `bpy.rna` | Runtime Python-to-RNA bridge | `source/blender/python/intern/bpy_rna.cc` [source/blender/python/intern/bpy_rna.cc:8-13]() |
| `bpy.props` | Custom property definitions | `source/blender/python/intern/bpy_props.cc` [source/blender/python/intern/bpy_props.cc:8-11]() |
| `mathutils` | Matrix and vector math types | `source/blender/python/mathutils/mathutils.hh` [source/blender/python/mathutils/mathutils.hh:1-10]() |

Sources: [source/blender/makesrna/intern/makesrna.cc:1-10](), [source/blender/makesrna/intern/CMakeLists.txt:147-155](), [source/blender/python/intern/bpy_rna.cc:8-13](), [source/blender/python/intern/bpy_props.cc:8-11](), [source/blender/python/mathutils/mathutils.hh:1-10]()

---

# Page: RNA System and bpy

# RNA System and bpy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/modules/bpy/ops.py
- source/blender/blenlib/intern/mesh_boolean.cc
- source/blender/bmesh/intern/bmesh_log.hh
- source/blender/editors/transform/transform_gizmo.hh
- source/blender/editors/transform/transform_orientations.hh
- source/blender/imbuf/movie/CMakeLists.txt
- source/blender/makesdna/DNA_shader_fx_types.h
- source/blender/makesrna/RNA_access.hh
- source/blender/makesrna/RNA_define.hh
- source/blender/makesrna/RNA_path.hh
- source/blender/makesrna/RNA_types.hh
- source/blender/makesrna/intern/CMakeLists.txt
- source/blender/makesrna/intern/makesrna.cc
- source/blender/makesrna/intern/rna_access.cc
- source/blender/makesrna/intern/rna_define.cc
- source/blender/makesrna/intern/rna_internal_types.hh
- source/blender/makesrna/intern/rna_path.cc
- source/blender/makesrna/intern/rna_path_test.cc
- source/blender/makesrna/intern/rna_rna.cc
- source/blender/python/BPY_extern_python.hh
- source/blender/python/generic/CMakeLists.txt
- source/blender/python/generic/imbuf_py_api.cc
- source/blender/python/generic/py_capi_utils.cc
- source/blender/python/generic/py_capi_utils.hh
- source/blender/python/generic/python_compat.cc
- source/blender/python/generic/python_compat.hh
- source/blender/python/intern/bpy_driver.cc
- source/blender/python/intern/bpy_driver.hh
- source/blender/python/intern/bpy_driver_bytecode.cc
- source/blender/python/intern/bpy_driver_bytecode.hh
- source/blender/python/intern/bpy_interface_atexit.cc
- source/blender/python/intern/bpy_operator.cc
- source/blender/python/intern/bpy_operator_function.cc
- source/blender/python/intern/bpy_operator_function.hh
- source/blender/python/intern/bpy_props.cc
- source/blender/python/intern/bpy_rna.cc
- source/blender/python/intern/bpy_rna.hh
- tests/python/bl_imbuf_py_api.py
- tests/python/bl_operator_function_py_api.py
- tests/python/bl_operator_wrap_py_api.py
- tests/python/bl_pyapi_bpy_driver_secure_eval.py
- tests/python/bl_pyapi_idprop.py
- tests/python/bl_pyapi_prop.py
- tests/python/bl_pyapi_prop_array.py
- tools/debug/lldb/blender_lldb_formatter.py

</details>



The RNA (Runtime New API) system is Blender's core mechanism for exposing internal C data structures and functionality to both its own C/C++ codebase and the Python API (`bpy`). It acts as a bridge, allowing consistent access, manipulation, and introspection of Blender's data and operations. This page details how C data structures are registered, how properties are defined, the role of callbacks, and the `makesrna` code generator in creating this interface.

## Overview of RNA

RNA provides a unified way to describe and interact with Blender's data. Instead of directly accessing C structs, both internal C/C++ code and Python scripts interact with data through the RNA layer. This abstraction offers several benefits:
*   **Consistency**: All data access follows a defined API, regardless of the underlying C implementation.
*   **Validation**: Properties can have defined types, ranges, and update callbacks, ensuring data integrity.
*   **Extensibility**: New properties and functions can be added without breaking existing code.
*   **Python Integration**: RNA is the foundation for `bpy`, Blender's Python API, making almost all of Blender's data and functionality accessible to scripting.
*   **UI Generation**: The RNA definitions are used to automatically generate parts of Blender's user interface.

At its core, RNA defines `StructRNA` and `PropertyRNA` types. `StructRNA` describes a C data structure, while `PropertyRNA` describes individual members (properties) of that structure.

Sources:
* [source/blender/python/intern/bpy_rna.cc:8-13]()

## RNA Data Structures

The primary data structures in the RNA system are `StructRNA` and `PropertyRNA`.

### `StructRNA`

A `StructRNA` object represents a C data structure that is exposed to the RNA system. It contains metadata about the structure, including its name, properties, functions, and callbacks.

*   `identifier`: A unique string name for the structure (e.g., `"Object"`, `"Mesh"`).
*   `properties`: A list of `PropertyRNA` objects describing the members of this structure.
*   `functions`: A list of `FunctionRNA` objects describing operations that can be performed on this structure.
*   `refine`: A callback function (`StructRefineFunc`) that can dynamically change the `StructRNA` type of a `PointerRNA` based on its data. This is used for polymorphism. [source/blender/makesrna/intern/rna_access.cc:133-141]()
*   `flag`: Various flags indicating properties of the structure, such as `STRUCT_ID` for ID data-blocks.

The `RNA_init()` function initializes the `BlenderRNA` singleton, reserving space for `structs_map` and populating it with `StructRNA` definitions [source/blender/makesrna/intern/rna_access.cc:88-108]().

Sources:
* [source/blender/makesrna/intern/rna_access.cc:88-108]()
* [source/blender/makesrna/intern/rna_define.cc:145-155]()

### `PropertyRNA`

A `PropertyRNA` object describes a single property (member) within a `StructRNA`. It holds information about the property's type, data access methods, default values, limits, and UI hints.

Key fields include:
*   `identifier`: The name of the property.
*   `type`: The data type of the property (e.g., `PROP_BOOLEAN`, `PROP_INT`, `PROP_FLOAT`, `PROP_STRING`, `PROP_ENUM`, `PROP_POINTER`, `PROP_COLLECTION`).
*   `subtype`: A more specific classification within a type (e.g., `PROP_COLOR`, `PROP_ANGLE`, `PROP_TRANSLATION`). [source/blender/makesrna/intern/rna_rna.cc:88-104]()
*   `flag`: Various flags indicating property behavior (e.g., `PROP_READ_ONLY`, `PROP_HIDDEN`). [source/blender/makesrna/intern/rna_rna.cc:165-173]()

Sources:
* [source/blender/makesrna/intern/rna_access.cc:99-104]()
* [source/blender/makesrna/intern/rna_rna.cc:165-173]()
* [source/blender/makesrna/intern/rna_rna.cc:88-104]()

## `PointerRNA`

`PointerRNA` is a fundamental concept in the RNA system. It's a lightweight structure that points to a specific instance of a C data structure and its corresponding `StructRNA` definition. It acts as a dynamic reference to data within Blender's memory.

A `PointerRNA` contains:
*   `owner_id`: A pointer to the `ID` data-block that owns the data.
*   `type`: A pointer to the `StructRNA` definition.
*   `data`: A `void*` pointer to the actual C data structure in memory.
*   `ancestors`: A chain of parent pointers used for path resolution.

The `rna_pointer_create_with_ancestors` function is used to construct a `PointerRNA` with its hierarchical context [source/blender/makesrna/intern/rna_access.cc:143-163](). The `rna_pointer_refine` function is called to ensure the `PointerRNA`'s `type` field points to the most specific `StructRNA` available by traversing the `refine` callbacks [source/blender/makesrna/intern/rna_access.cc:132-141]().

Sources:
* [source/blender/makesrna/intern/rna_access.cc:132-163]()

## `makesrna` Code Generator

The `makesrna` utility is a code generator that reads C/C++ source files containing RNA definitions and generates C code (`rna_*_gen.cc` files) that registers these definitions with the RNA system at runtime. This process happens during Blender's build.

The `makesrna.cc` file [source/blender/makesrna/intern/makesrna.cc]() contains the logic for this generation. It includes functions like `rna_generate_static_parameter_prototypes` [source/blender/makesrna/intern/makesrna.cc:100-104]() which are responsible for writing the generated C code. The `replace_if_different` function [source/blender/makesrna/intern/makesrna.cc:126-267]() handles updating the generated files only if their content has changed, utilizing a `use_makefile_workaround` to optimize incremental builds [source/blender/makesrna/intern/makesrna.cc:193-193]().

### RNA Definition Process

1.  **Define C Structs**: Developers define their C data structures (DNA).
2.  **Annotate with RNA Macros**: Macros like `RNA_def_struct` and `RNA_def_property` are used within C files (e.g., `rna_mesh.cc`).
3.  **`makesrna` Execution**: During the build process, `makesrna` scans these annotated files.
4.  **Code Generation**: `makesrna` generates C code containing `StructRNA` and `PropertyRNA` definitions.
5.  **Runtime Registration**: At Blender startup, `RNA_init()` [source/blender/makesrna/intern/rna_access.cc:88-108]() registers all defined RNA types into the `BlenderRNA` structure.

TITLE: "makesrna Code Generation Workflow"
```mermaid
graph TD
    A["SourceFilesAnnotated[\"C/C++ Source Files\"]"] --> B["makesrna[\"makesrna.cc\"]"];
    B -- "rna_generate_static_parameter_prototypes" --> C["GeneratedFiles[\"rna_*_gen.cc Files\"]"];
    C --> D["BuildSystem[\"Blender Build System\"]"];
    D -- Compiles & Links --> E["BlenderExecutable[\"Blender Executable\"]"];
    E -- "RNA_init()" --> F["BlenderRNASingleton[\"BlenderRNA Singleton\"]"];
    F -- Exposes to --> G["bpyPythonModule[\"bpy Python Module\"]"];

    subgraph "Key Code Entities"
        B
        F
        E["source/blender/makesrna/intern/rna_access.cc"]
    end
```
Sources:
* [source/blender/makesrna/intern/makesrna.cc:100-104]()
* [source/blender/makesrna/intern/makesrna.cc:126-267]()
* [source/blender/makesrna/intern/rna_access.cc:88-108]()
* [source/blender/makesrna/intern/makesrna.cc:193-193]()

## Property Definitions and Callbacks

RNA properties are defined with various attributes, including data type, subtype, and access methods.

### Property Storage and Python Integration

Custom properties defined via Python use specific storage and callback mechanisms. The `bpy_props.cc` file defines how these are handled through `BPyPropStore` [source/blender/python/intern/bpy_props.cc:124-177]().

### Getters and Setters

Properties can have custom getter and setter callbacks. In RNA, these are often function pointers of types like `PropBooleanGetFunc` or `PropFloatSetFunc` [source/blender/makesrna/intern/rna_internal_types.hh:95-108]().

### Update Callbacks

Properties can also have update callbacks of type `UpdateFunc` [source/blender/makesrna/intern/rna_internal_types.hh:79-82](). These functions are executed after a property's value has been successfully set.

Sources:
* [source/blender/python/intern/bpy_props.cc:124-177]()
* [source/blender/makesrna/intern/rna_internal_types.hh:79-82]()
* [source/blender/makesrna/intern/rna_internal_types.hh:95-108]()

## `bpy` Python Module

The `bpy` module is the Python interface to Blender's RNA system. It provides Python classes and functions that mirror the `StructRNA` and `PropertyRNA` definitions.

### `BPy_StructRNA` and `BPy_PropertyRNA`

In the C++ implementation, `BPy_StructRNA` and `BPy_PropertyRNA` are the core types that bridge the C RNA definitions to Python objects [source/blender/python/intern/bpy_rna.cc:11-13]().
*   `BPy_StructRNA` wraps a `PointerRNA`.
*   `BPy_PropertyRNA` wraps a `PropertyRNA` and its parent `PointerRNA`.

The `bpy_rna.cc` file is the main interface for this bridge, exposing RNA to Python so Blender data can be accessed in a Pythonic way [source/blender/python/intern/bpy_rna.cc:8-13]().

TITLE: "bpy and RNA Interaction"
```mermaid
graph TD
    A["PythonScript[\"Python Script (addon.py)\"]"] --> B["bpyModule[\"bpy Module\"]"];
    B -- "BPy_StructRNA" --> C["PointerRNA[\"PointerRNA Structure\"]"];
    C -- "rna_pointer_refine" --> D["CDataStruct[\"C Data Struct (DNA_*)\"]"];
    B -- "BPy_PropertyRNA" --> E["PropertyRNA[\"PropertyRNA Definition\"]"];
    E -- "Getter/Setter Callbacks" --> D;

    subgraph "Python to C Bridge"
        B["source/blender/python/intern/bpy_rna.cc"] --> C;
        B --> E;
    end

    subgraph "Internal C Structures"
        C["source/blender/makesrna/intern/rna_access.cc"] --> D;
    end
```

Sources:
* [source/blender/python/intern/bpy_rna.cc:8-13]()
* [source/blender/python/intern/bpy_rna.cc:11-13]()
* [source/blender/makesrna/intern/rna_access.cc:132-141]()

---

# Page: Python Modules and Add-ons

# Python Modules and Add-ons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- release/datafiles/icons_svg/extension.svg
- scripts/addons_core/bl_pkg/Makefile
- scripts/addons_core/bl_pkg/__init__.py
- scripts/addons_core/bl_pkg/bl_extension_cli.py
- scripts/addons_core/bl_pkg/bl_extension_notify.py
- scripts/addons_core/bl_pkg/bl_extension_ops.py
- scripts/addons_core/bl_pkg/bl_extension_ui.py
- scripts/addons_core/bl_pkg/bl_extension_utils.py
- scripts/addons_core/bl_pkg/cli/blender_ext.py
- scripts/addons_core/bl_pkg/extensions_map_from_legacy_addons.py
- scripts/addons_core/bl_pkg/tests/modules/http_server_context.py
- scripts/addons_core/bl_pkg/tests/test_cli.py
- scripts/addons_core/bl_pkg/tests/test_cli_blender.py
- scripts/addons_core/bl_pkg/tests/test_path_pattern_match.py
- scripts/addons_core/io_anim_bvh/__init__.py
- scripts/addons_core/io_anim_bvh/export_bvh.py
- scripts/addons_core/io_anim_bvh/import_bvh.py
- scripts/addons_core/io_curve_svg/svg_util.py
- scripts/addons_core/io_scene_fbx/__init__.py
- scripts/addons_core/io_scene_fbx/export_fbx_bin.py
- scripts/addons_core/io_scene_fbx/fbx_utils.py
- scripts/addons_core/io_scene_fbx/import_fbx.py
- scripts/addons_core/node_wrangler/__init__.py
- scripts/addons_core/node_wrangler/interface.py
- scripts/addons_core/node_wrangler/operators/__init__.py
- scripts/addons_core/node_wrangler/operators/add_image_sequence.py
- scripts/addons_core/node_wrangler/operators/add_principled_setup.py
- scripts/addons_core/node_wrangler/operators/add_reroutes.py
- scripts/addons_core/node_wrangler/operators/add_texture_setup.py
- scripts/addons_core/node_wrangler/operators/align_selected.py
- scripts/addons_core/node_wrangler/operators/change_factor.py
- scripts/addons_core/node_wrangler/operators/copy_label.py
- scripts/addons_core/node_wrangler/operators/delete_unused.py
- scripts/addons_core/node_wrangler/operators/detach_outputs.py
- scripts/addons_core/node_wrangler/operators/labels_clear.py
- scripts/addons_core/node_wrangler/operators/labels_modify.py
- scripts/addons_core/node_wrangler/operators/lazy_connect.py
- scripts/addons_core/node_wrangler/operators/lazy_mix.py
- scripts/addons_core/node_wrangler/operators/link_active_to_selected.py
- scripts/addons_core/node_wrangler/operators/link_to_output.py
- scripts/addons_core/node_wrangler/operators/merge_selected.py
- scripts/addons_core/node_wrangler/operators/reset_selected.py
- scripts/addons_core/node_wrangler/operators/save_viewer_image.py
- scripts/addons_core/node_wrangler/operators/swap_links.py
- scripts/addons_core/node_wrangler/preferences.py
- scripts/addons_core/node_wrangler/utils/constants.py
- scripts/addons_core/node_wrangler/utils/nodes.py
- scripts/addons_core/ui_translate/update_repo.py
- scripts/modules/_bl_console_utils/autocomplete/complete_namespace.py
- scripts/modules/_bl_console_utils/autocomplete/intellisense.py
- scripts/modules/addon_utils.py
- scripts/modules/bl_app_template_utils.py
- scripts/startup/bl_ui/properties_workspace.py
- source/blender/blenkernel/intern/layer_test.cc
- source/blender/makesrna/intern/rna_context.cc
- source/blender/makesrna/intern/rna_wm_gizmo_api.cc
- source/blender/makesrna/intern/rna_workspace.cc
- source/blender/python/bmesh/bmesh_py_types.cc
- source/blender/python/bmesh/bmesh_py_types_customdata.cc
- source/blender/python/bmesh/bmesh_py_types_meshdata.cc
- source/blender/python/bmesh/bmesh_py_types_select.cc
- source/blender/python/bmesh/bmesh_py_utils.cc
- source/blender/python/generic/blf_py_api.cc
- source/blender/python/generic/idprop_py_api.cc
- source/blender/python/mathutils/mathutils.cc
- source/blender/python/mathutils/mathutils_Color.cc
- source/blender/python/mathutils/mathutils_Euler.cc
- source/blender/python/mathutils/mathutils_Matrix.cc
- source/blender/python/mathutils/mathutils_Quaternion.cc
- source/blender/python/mathutils/mathutils_Vector.cc
- source/blender/python/mathutils/mathutils_bvhtree.cc
- source/blender/python/mathutils/mathutils_kdtree.cc
- source/blender/python/mathutils/mathutils_noise.cc
- tests/python/bl_pyapi_mathutils.py

</details>



This page details Blender's Python ecosystem, focusing on core modules like `mathutils`, `bmesh`, and `gpu`, as well as the add-on/extension system (`bl_pkg`) and prominent bundled add-ons. It covers their architecture, how they expose Blender's internal data and functionality to Python, and how add-ons are structured and managed.

## 1. Python Modules

Blender provides several Python modules that expose core functionalities and data structures to scripts and add-ons. These modules are implemented in C/C++ for performance and exposed to Python.

### 1.1. `mathutils`

The `mathutils` module provides a suite of mathematical utilities optimized for 3D graphics, including vector, matrix, quaternion, and Euler angle operations. These types are implemented in C++ for performance and exposed to Python.

#### 1.1.1. Core Types

- **`mathutils.Vector`**: Represents 2D, 3D, or 4D vectors. It supports standard vector operations such as dot product, cross product, and normalization. The creation logic is handled by `Vector_vectorcall`, which processes arguments and allocates the vector appropriately [source/blender/python/mathutils/mathutils_Vector.cc:143-188]().
- **`mathutils.Matrix`**: Represents matrices typically used for transformations (up to 4x4). Supports operations like inversion, transposition, and determinant computation. For example, `matrix_determinant_internal` computes the determinant depending on the dimension (2x2, 3x3, or 4x4) [source/blender/python/mathutils/mathutils_Matrix.cc:128-149]().
- **`mathutils.Quaternion`**: Encapsulates quaternion rotations for 3D space, advantageous for avoiding gimbal lock [source/blender/python/mathutils/mathutils_Quaternion.cc:1-20]().
- **`mathutils.Euler`**: Represents Euler angles for rotation. Interoperates with quaternions and matrices [source/blender/python/mathutils/mathutils_Euler.cc:1-20]().
- **`mathutils.Color`**: RGB(A) color representation, supporting color conversions and manipulation [source/blender/python/mathutils/mathutils_Color.cc:1-20]().

#### 1.1.2. Geometry Utilities

`mathutils.geometry` provides geometric functions useful in 3D computations:

- **`intersect_ray_tri`**: Returns the intersection between a ray and a triangle. It handles optional clipping to the triangular area [source/blender/python/mathutils/mathutils_geometry.cc:62-147]().
- **`intersect_line_line`**: Returns a tuple with the points on each line respectively closest to the other, or `None` if the lines are parallel [source/blender/python/mathutils/mathutils_geometry.cc:168-212]().

#### 1.1.3. Spatial Data Structures

- **`mathutils.kdtree`**: Implements a K-D Tree for spatial searches such as nearest neighbor queries, defined by `PyKDTree` and initialized via `PyKDTree__tp_init` [source/blender/python/mathutils/mathutils_kdtree.cc:29-145]().
- **`mathutils.bvhtree`**: Implements a Bounding Volume Hierarchy that accelerates raycasts and collision detections [source/blender/python/mathutils/mathutils_bvhtree.cc:1-20]().

### Sources:
- [source/blender/python/mathutils/mathutils_Vector.cc:143-188]()
- [source/blender/python/mathutils/mathutils_Matrix.cc:128-149]()
- [source/blender/python/mathutils/mathutils_geometry.cc:62-212]()
- [source/blender/python/mathutils/mathutils_bvhtree.cc:1-20]()
- [source/blender/python/mathutils/mathutils_kdtree.cc:29-145]()
- [source/blender/python/mathutils/mathutils_Quaternion.cc:1-20]()
- [source/blender/python/mathutils/mathutils_Euler.cc:1-20]()
- [source/blender/python/mathutils/mathutils_Color.cc:1-20]()

---

### 1.2. `bmesh`

The `bmesh` module provides a Python API for Blender's BMesh editing kernel, allowing direct manipulation of mesh data structures during edit mode.

#### 1.2.1. BMesh Data Structures

The module exposes core BMesh data types to Python:

- **`bmesh.types.BMesh`**: The main mesh data structure managed by `BPy_BMesh` [source/blender/python/bmesh/bmesh_py_types.hh:42-45]().
- **`bmesh.types.BMVert`, `BMEdge`, `BMFace`, `BMLoop`**: Represent primitives of the mesh geometry. These expose properties like selection state (`select`), hidden state (`hide`), and tags via flag APIs [source/blender/python/bmesh/bmesh_py_types.cc:159-186]().
- **Custom Data Layers**: Managed in `bmesh_py_types_customdata.cc`, these allow access to vertex colors, UVs, and other attributes [source/blender/python/bmesh/bmesh_py_types_customdata.cc:1-30]().

#### 1.2.2. Data Flow and Usage

Python `bmesh` API uses sequences to access mesh elements. For example, `bpy_bmvertseq_get` returns the vertex sequence for a mesh [source/blender/python/bmesh/bmesh_py_types.cc:242-246](). Element flags like selection are retrieved via `bpy_bm_elem_hflag_get` [source/blender/python/bmesh/bmesh_py_types.cc:159-166]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Mesh["Mesh Data"]
        NL_Vert["Vertex"]
        NL_Select["Selection State"]
    end

    subgraph "CodeEntitySpace"
        CE_BMesh["BPy_BMesh bmesh_py_types.hh"]
        CE_BMVert["BPy_BMElem bmesh_py_types.cc"]
        CE_BMFlag["BM_ELEM_SELECT bmesh_py_types.cc:84"]
        CE_GetFlag["bpy_bm_elem_hflag_get bmesh_py_types.cc:159"]
        CE_SetFlag["bpy_bm_elem_hflag_set bmesh_py_types.cc:168"]
    end

    NL_Mesh --> CE_BMesh
    NL_Vert --> CE_BMVert
    NL_Select --> CE_BMFlag
    CE_BMFlag --> CE_GetFlag
    CE_BMFlag --> CE_SetFlag
```
**Diagram: BMesh Code Mapping**

### Sources:
- [source/blender/python/bmesh/bmesh_py_types.cc:159-246]()
- [source/blender/python/bmesh/bmesh_py_types.hh:42-45]()
- [source/blender/python/bmesh/bmesh_py_types_customdata.cc:1-30]()
- [source/blender/python/bmesh/bmesh_py_types_meshdata.cc]()
- [source/blender/python/bmesh/bmesh_py_types_select.cc]()
- [source/blender/python/bmesh/bmesh_py_ops.cc]()
- [source/blender/python/bmesh/bmesh_py_utils.cc]()

---

### 1.3. `gpu` Python Module

The `gpu` module provides Python bindings for Blender’s GPU-related functionality, enabling custom drawing.

#### 1.3.1. Core Components

- **`gpu.types.GPUShader`**: Encapsulates a GPU shader program. Built-in shader enums are mapped in `pygpu_shader_builtin_items` [source/blender/python/gpu/gpu_py_shader.cc:80-95]().
- **`gpu.types.GPUBatch`**: Represents a batch of geometry to be drawn [source/blender/python/gpu/gpu_py_batch.cc:1-20]().
- **`gpu.types.GPUTexture`**: Represents GPU textures [source/blender/python/gpu/gpu_py_texture.cc:1-20]().
- **`gpu.types.GPUBuffer`**: Represents GPU buffers [source/blender/python/gpu/gpu_py_buffer.cc:1-20]().
- **`gpu.types.GPUFramebuffer`**: Represents GPU framebuffers [source/blender/python/gpu/gpu_py_framebuffer.cc:1-20]().
- **`gpu.types.GPUOffScreen`**: Represents offscreen rendering surfaces [source/blender/python/gpu/gpu_py_offscreen.cc:1-20]().

#### 1.3.2. Uniforms and Creation

Uniform locations are retrieved via `pygpu_shader_uniform_location_get` [source/blender/python/gpu/gpu_py_shader.cc:103-114](). Shader creation uses `ShaderCreateInfo` structures to encapsulate shader definitions [source/blender/python/gpu/gpu_py_shader_create_info.cc:29-36]().

```mermaid
graph TD
    A["Python Script"] --> B["gpu.shader.from_builtin()"]
    B --> C["BPyGPUShader gpu_py_shader.cc"]
    C -- "bind()" --> D["GPU_shader_bind gpu_py_shader.cc:130"]
    C -- "uniform_from_name()" --> E["pygpu_shader_uniform_location_get gpu_py_shader.cc:103"]
    E --> F["GPU_shader_get_uniform"]
```
**Diagram: GPU Shader Execution Path**

### Sources:
- [source/blender/python/gpu/gpu_py_shader.cc:80-160]()
- [source/blender/python/gpu/gpu_py_shader_create_info.cc:29-36]()
- [source/blender/python/gpu/gpu_py_batch.cc:1-20]()
- [source/blender/python/gpu/gpu_py_texture.cc:1-20]()
- [source/blender/python/gpu/gpu_py_buffer.cc:1-20]()
- [source/blender/python/gpu/gpu_py_framebuffer.cc:1-20]()
- [source/blender/python/gpu/gpu_py_offscreen.cc:1-20]()
- [source/blender/python/gpu/gpu_py_types.cc]()

---

## 2. Add-on and Extension System (`bl_pkg`)

The `bl_pkg` module provides the infrastructure for managing extensions.

### 2.1. Add-on Structure and `bl_info`

Each add-on defines a `bl_info` dictionary with metadata [scripts/addons_core/bl_pkg/__init__.py:5-18](). This dictionary contains essential information such as `name`, `author`, `version`, `blender` compatibility, `location`, `description`, `warning`, `doc_url`, `support`, and `category`.

### 2.2. Extension Management Operations

- **Command Line Tool**: `blender_ext.py` manages extensions from the CLI, parsing manifests like `blender_manifest.toml` [scripts/addons_core/bl_pkg/cli/blender_ext.py:67](). It supports various commands for installing, uninstalling, listing, and updating extensions.
- **Operators**: `bl_extension_ops.py` defines UI-triggered operators for installing or enabling extensions, using properties like `enable_on_install` [scripts/addons_core/bl_pkg/bl_extension_ops.py:55-62](). The `OperatorNonBlockingSyncHelper` [scripts/addons_core/bl_pkg/bl_extension_ops.py:209-223]() assists in non-blocking operations that update the UI during synchronization.
- **UI Integration**: `bl_extension_ui.py` handles the user interface for extension management within Blender's preferences [scripts/addons_core/bl_pkg/bl_extension_ui.py:1-20]().

### 2.3. Data Flow and Validation

Manifest validation checks compatibility with Blender versions and platforms using functions like `pkg_manifest_params_compatible_or_error_for_this_system` [scripts/addons_core/bl_pkg/__init__.py:163-169](). The `manifest_compatible_with_wheel_data_or_error` function [scripts/addons_core/bl_pkg/__init__.py:114-188]() performs comprehensive checks, including Python version compatibility derived from wheels. The `pkg_manifest_skip_for_future_compat` function [scripts/addons_core/bl_pkg/cli/blender_ext.py:90-102]() allows skipping unknown extension types for forward compatibility.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Pkg["Extension Package"]
        NL_Manifest["Manifest TOML"]
        NL_Repo["Repository"]
        NL_User_Action["User Action CLI/UI"]
    end

    subgraph "CodeEntitySpace"
        CE_BlPkg["bl_pkg __init__.py"]
        CE_CLI["blender_ext.py cli/blender_ext.py"]
        CE_Manifest_File["PKG_MANIFEST_FILENAME_TOML cli/blender_ext.py:67"]
        CE_Ops["bl_extension_ops.py"]
        CE_UI["bl_extension_ui.py"]
        CE_Manifest_Compat["pkg_manifest_params_compatible_or_error_for_this_system __init__.py:163"]
        CE_Manifest_Skip["pkg_manifest_skip_for_future_compat blender_ext.py:90"]
    end

    NL_User_Action --> CE_CLI
    NL_User_Action --> CE_Ops
    CE_Ops --> CE_UI
    CE_CLI --> CE_Manifest_File
    CE_Ops --> CE_Manifest_File
    CE_Manifest_File --> CE_Manifest_Compat
    CE_Manifest_File --> CE_Manifest_Skip
    CE_BlPkg -- "Initializes" --> CE_Ops
    CE_BlPkg -- "Initializes" --> CE_UI
    NL_Pkg --> CE_BlPkg
    NL_Manifest --> CE_Manifest_File
    NL_Repo --> CE_Ops
```
**Diagram: Extension System Code Mapping**

### Sources:
- [scripts/addons_core/bl_pkg/__init__.py:5-188]()
- [scripts/addons_core/bl_pkg/cli/blender_ext.py:61-102]()
- [scripts/addons_core/bl_pkg/bl_extension_ops.py:49-62]()
- [scripts/addons_core/bl_pkg/bl_extension_ops.py:209-223]()
- [scripts/addons_core/bl_pkg/bl_extension_ui.py:1-20]()
- [scripts/addons_core/bl_pkg/tests/test_cli_blender.py]()
- [scripts/addons_core/bl_pkg/bl_extension_utils.py]()

---

## 3. Bundled Add-ons

### 3.1. glTF I/O and FBX I/O

Blender ships with high-performance exporters. The FBX exporter uses `export_fbx_bin.py` to define templates for global settings and models. The glTF I/O add-on is also a core bundled add-on, providing robust import and export capabilities for the glTF format.

### 3.2. Node Wrangler

Node Wrangler provides UI helpers and operators for node editing, such as `merge_selected.py` and `align_selected.py` [scripts/addons_core/node_wrangler/operators/merge_selected.py:1-28](). It significantly enhances the workflow for working with shader, compositor, and geometry nodes. The `NodeWranglerPanel` [scripts/addons_core/node_wrangler/interface.py:85-101]() and `NodeWranglerMenu` [scripts/addons_core/node_wrangler/interface.py:106-113]() define the UI elements for accessing its functionalities. Preferences are structured under `NWNodeWrangler` [scripts/addons_core/node_wrangler/preferences.py:72-107]().

### Sources:
- [scripts/addons_core/node_wrangler/operators/merge_selected.py:1-28]()
- [scripts/addons_core/node_wrangler/operators/align_selected.py]()
- [scripts/addons_core/node_wrangler/interface.py:85-113]()
- [scripts/addons_core/node_wrangler/preferences.py:72-107]()

---

# Page: I/O and Asset System

# I/O and Asset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/addons_core/io_scene_gltf2/__init__.py
- scripts/addons_core/io_scene_gltf2/blender/com/conversion.py
- scripts/addons_core/io_scene_gltf2/blender/com/extras.py
- scripts/addons_core/io_scene_gltf2/blender/com/gltf2_blender_ui.py
- scripts/addons_core/io_scene_gltf2/blender/com/gltf2_blender_utils.py
- scripts/addons_core/io_scene_gltf2/blender/com/material_helpers.py
- scripts/addons_core/io_scene_gltf2/blender/exp/animation/sampled/data/channels.py
- scripts/addons_core/io_scene_gltf2/blender/exp/animation/sampled/data/keyframes.py
- scripts/addons_core/io_scene_gltf2/blender/exp/animation/sampled/data/sampler.py
- scripts/addons_core/io_scene_gltf2/blender/exp/animation/sampled/object/channels.py
- scripts/addons_core/io_scene_gltf2/blender/exp/attribute_utils.py
- scripts/addons_core/io_scene_gltf2/blender/exp/cameras.py
- scripts/addons_core/io_scene_gltf2/blender/exp/export.py
- scripts/addons_core/io_scene_gltf2/blender/exp/exporter.py
- scripts/addons_core/io_scene_gltf2/blender/exp/gather.py
- scripts/addons_core/io_scene_gltf2/blender/exp/material/extensions/dispersion.py
- scripts/addons_core/io_scene_gltf2/blender/exp/material/extensions/iridescence.py
- scripts/addons_core/io_scene_gltf2/blender/exp/material/image.py
- scripts/addons_core/io_scene_gltf2/blender/exp/material/materials.py
- scripts/addons_core/io_scene_gltf2/blender/exp/material/search_node_tree.py
- scripts/addons_core/io_scene_gltf2/blender/exp/material/texture_info.py
- scripts/addons_core/io_scene_gltf2/blender/exp/material/unlit.py
- scripts/addons_core/io_scene_gltf2/blender/exp/nodes.py
- scripts/addons_core/io_scene_gltf2/blender/exp/obj_data.py
- scripts/addons_core/io_scene_gltf2/blender/exp/pointcloud.py
- scripts/addons_core/io_scene_gltf2/blender/exp/primitive_extract.py
- scripts/addons_core/io_scene_gltf2/blender/exp/primitives.py
- scripts/addons_core/io_scene_gltf2/blender/exp/sampler.py
- scripts/addons_core/io_scene_gltf2/blender/exp/tree.py
- scripts/addons_core/io_scene_gltf2/blender/imp/animation.py
- scripts/addons_core/io_scene_gltf2/blender/imp/animation_pointer.py
- scripts/addons_core/io_scene_gltf2/blender/imp/material.py
- scripts/addons_core/io_scene_gltf2/blender/imp/pbrMetallicRoughness.py
- source/blender/blenlib/BLI_hash.hh
- source/blender/blenlib/BLI_hash_fwd.hh
- source/blender/io/usd/hydra/util.hh
- source/blender/io/usd/intern/usd_attribute_utils.cc
- source/blender/io/usd/intern/usd_attribute_utils.hh
- source/blender/io/usd/intern/usd_colorspace_utils.cc
- source/blender/io/usd/intern/usd_colorspace_utils.hh
- source/blender/io/usd/intern/usd_mesh_utils.cc
- source/blender/io/usd/intern/usd_reader_curve.cc
- source/blender/io/usd/intern/usd_reader_pointinstancer.cc
- source/blender/io/usd/intern/usd_reader_points.cc
- source/blender/io/usd/intern/usd_reader_shape.cc
- source/blender/io/usd/intern/usd_reader_shape.hh
- source/blender/io/usd/intern/usd_writer_abstract.hh
- source/blender/io/usd/intern/usd_writer_curves.cc
- source/blender/io/usd/intern/usd_writer_hair.cc
- source/blender/io/usd/intern/usd_writer_points.hh
- tests/files/io_tests/gltf/export/01_dispersion.blend
- tests/files/io_tests/gltf/export/24_material_partial_VC.blend
- tests/files/io_tests/gltf/export/38_pointcloud_GN.blend
- tests/files/io_tests/gltf/export/38_pointcloud_object.blend
- tests/files/io_tests/gltf/export/reference/22_node_groups.txt
- tests/files/io_tests/gltf/export/reference/24_material_partial_VC.txt
- tests/files/io_tests/gltf/export/reference/38_pointcloud_GN.txt
- tests/files/io_tests/gltf/export/reference/38_pointcloud_object.txt
- tests/files/io_tests/gltf/export/reference/39_iridescence.txt
- tests/files/usd/compare/reference/usd_curve_bspline_all.txt
- tests/files/usd/compare/usd_curve_bspline_all.usda
- tests/files/usd/usd_attribute_test.blend
- tests/files/usd/usd_attribute_varying_test.blend
- tests/files/usd/usd_curves_empty.blend
- tests/files/usd/usd_point_ids.blend
- tests/files/usd/usd_shapes_test.usda
- tests/python/bl_usd_export_test.py
- tests/python/bl_usd_import_test.py

</details>



This page provides a high-level overview of Blender's file import/export subsystems and the Asset System. The I/O subsystems handle reading and writing various 3D file formats, enabling interoperability with other software. The Asset System provides tools for managing, browsing, and reusing data-block assets within Blender and across projects.

## File Import/Export Formats

Blender supports a wide range of file formats for importing and exporting 3D data. The implementation for each format varies, with some being core C/C++ modules (like USD, Alembic, OBJ) and others being Python add-ons (like glTF 2.0, FBX).

The glTF 2.0 format is implemented as a core Python add-on [scripts/addons_core/io_scene_gltf2/__init__.py:5-19](). It manages complex tasks like Draco compression [scripts/addons_core/io_scene_gltf2/__init__.py:160-167]() and MeshOptimizer support [scripts/addons_core/io_scene_gltf2/__init__.py:169-176](). The glTF exporter also includes UI elements for managing material variants [scripts/addons_core/io_scene_gltf2/blender/com/gltf2_blender_ui.py:72-134]().

Universal Scene Description (USD) is a major C++ subsystem. The `USD_export` and `USD_import` functions [tests/python/bl_usd_export_test.py:51-52]() drive the process. The USD import process reads various USD primitives like meshes [tests/python/bl_usd_import_test.py:108-114](), materials [tests/python/bl_usd_export_test.py:140-141](), and curves [source/blender/io/usd/intern/usd_writer_curves.cc:123-158](). USD parameters are encapsulated in `USDExportParams` and `USDImportParams` [tests/python/bl_usd_export_test.py:45-48]().

For details on specific format implementations, see [File Import/Export Formats](#13.1).

Sources:
- [scripts/addons_core/io_scene_gltf2/__init__.py:5-19]()
- [scripts/addons_core/io_scene_gltf2/__init__.py:160-176]()
- [scripts/addons_core/io_scene_gltf2/blender/com/gltf2_blender_ui.py:72-134]()
- [source/blender/io/usd/intern/usd_writer_curves.cc:123-158]()
- [tests/python/bl_usd_export_test.py:45-48]()
- [tests/python/bl_usd_export_test.py:51-52]()
- [tests/python/bl_usd_export_test.py:140-141]()
- [tests/python/bl_usd_import_test.py:108-114]()

### Diagram: glTF Add-on Structure

```mermaid
graph TD
    A["scripts/addons_core/io_scene_gltf2/__init__.py"] --> B["bl_info"]
    A --> C["reload_package()"]
    A --> D["ensure_filepath_matches_export_format()"]
    A --> E["on_export_format_changed()"]
    A --> F["on_export_action_filter_changed()"]
    A --> G["get_format_items()"]
    A --> H["is_draco_available()"]
    A --> I["is_meshopt_available()"]

    subgraph UI_Components
        M["scripts/addons_core/io_scene_gltf2/blender/com/gltf2_blender_ui.py"] --> N["NODE_OT_GLTF_SETTINGS"]
        M --> O["SCENE_UL_gltf2_variants"]
        M --> P["SCENE_PT_gltf2_variants"]
    end

    subgraph Logic_Modules
        V["blender/exp/exporter.py"]
        W["blender/imp/material.py"]
        X["blender/exp/material/materials.py"]
        Y["blender/exp/primitive_extract.py"]
        Z["blender/exp/tree.py"]
        AA["blender/exp/nodes.py"]
        BB["blender/imp/animation_pointer.py"]
    end

    A --> V
    A --> W
    A --> X
    A --> Y
    A --> Z
    A --> AA
    A --> BB
```
Sources:
- [scripts/addons_core/io_scene_gltf2/__init__.py]()
- [scripts/addons_core/io_scene_gltf2/blender/com/gltf2_blender_ui.py]()
- [scripts/addons_core/io_scene_gltf2/blender/exp/exporter.py]()
- [scripts/addons_core/io_scene_gltf2/blender/imp/material.py]()
- [scripts/addons_core/io_scene_gltf2/blender/exp/material/materials.py]()
- [scripts/addons_core/io_scene_gltf2/blender/exp/primitive_extract.py]()
- [scripts/addons_core/io_scene_gltf2/blender/exp/tree.py]()
- [scripts/addons_core/io_scene_gltf2/blender/exp/nodes.py]()
- [scripts/addons_core/io_scene_gltf2/blender/imp/animation_pointer.py]()

### Diagram: USD I/O Architecture

```mermaid
graph TD
    A["bpy.ops.wm.usd_export()"] --> B["USDExportParams (kwargs)"]
    A --> C["USDExportTest.export_and_validate()"]
    C --> C1["Usd.Stage.Open()"]
    C --> C2["UsdValidation.ValidationContext()"]
    C --> C3["UsdValidation.ValidationContext.Validate()"]

    D["bpy.ops.wm.usd_import()"] --> E["USDImportParams (kwargs)"]
    D --> F["USDImportTest.test_import_notfound()"]
    D --> G["USDImportTest.test_import_xform_and_mesh_merged_false()"]
    D --> H["USDImportTest.test_import_mesh_topology()"]

    subgraph USD_Internals
        I1["usd_writer_curves.cc"]
        I2["usd_attribute_utils.hh"]
        I3["usd_colorspace_utils.cc"]
        I4["usd_mesh_utils.cc"]
        I5["usd_reader_curve.cc"]
        I6["usd_reader_points.cc"]
        I7["usd_reader_shape.hh"]
        I8["usd_writer_hair.cc"]
    end

    C1 --> I1
    C1 --> I2
    C1 --> I3
    C1 --> I4
    C1 --> I8
    F --> I5
    G --> I6
    H --> I7
```
Sources:
- [source/blender/io/usd/intern/usd_attribute_utils.hh]()
- [source/blender/io/usd/intern/usd_colorspace_utils.cc]()
- [source/blender/io/usd/intern/usd_mesh_utils.cc]()
- [source/blender/io/usd/intern/usd_reader_curve.cc]()
- [source/blender/io/usd/intern/usd_reader_points.cc]()
- [source/blender/io/usd/intern/usd_reader_shape.hh]()
- [source/blender/io/usd/intern/usd_writer_curves.cc]()
- [source/blender/io/usd/intern/usd_writer_hair.cc]()
- [tests/python/bl_usd_export_test.py:45-48]()
- [tests/python/bl_usd_export_test.py:51-52]()
- [tests/python/bl_usd_export_test.py:63-66]()
- [tests/python/bl_usd_import_test.py:63-72]()
- [tests/python/bl_usd_import_test.py:73-96]()
- [tests/python/bl_usd_import_test.py:97-143]()

## Asset System

The Asset System manages data-blocks as reusable assets. It handles libraries, catalogs, and metadata. The core functionality for marking and unmarking assets is handled by operators like `ASSET_OT_mark` [source/blender/editors/asset/intern/asset_ops.cc:214-229]() and `ASSET_OT_unmark` [source/blender/editors/asset/intern/asset_ops.cc:251-266](). These operators use `AssetMarkHelper` [source/blender/editors/asset/intern/asset_ops.cc:116-131]() to process selected data-blocks.

Key components include:
- **Asset Libraries**: Managed by `AssetLibrary` [source/blender/asset_system/intern/asset_library.cc:218-228](). Types include `OnDiskAssetLibrary`, `RemoteAssetLibrary` [source/blender/asset_system/intern/library_types/remote_library.cc:69-77](), and `EssentialsAssetLibrary`.
- **Remote Libraries**: Supports downloading assets from URLs. `RemoteAssetLibrary` handles `force_remote_listing_download()` [source/blender/asset_system/intern/library_types/remote_library.cc:79-82]() and tracks progress via `ProgressTracker` [source/blender/asset_system/intern/library_types/remote_library.cc:207-223](). The UI for running jobs, including asset library loading, is handled by `template_running_jobs` [source/blender/editors/interface/templates/interface_template_running_jobs.cc:208-222]().
- **Asset Service**: `AssetLibraryService` [source/blender/asset_system/intern/asset_library_service.cc:56-62]() is the singleton manager for all libraries. It resolves `AssetLibraryReference` [source/blender/asset_system/intern/asset_library_service.cc:73-76]() to actual library instances.
- **Catalogs**: Hierarchy for organizing assets, represented by `AssetCatalogService` [source/blender/asset_system/intern/asset_library.cc:226-228]().
- **Asset Representations**: Assets are represented by `AssetRepresentation` [source/blender/asset_system/AS_asset_representation.hh:37-47](), which stores metadata and links to the actual data-block.

For a detailed explanation of the Asset System's architecture, see [Asset System](#13.2).

Sources:
- [source/blender/asset_system/AS_asset_representation.hh:37-47]()
- [source/blender/asset_system/intern/asset_library.cc:218-228]()
- [source/blender/asset_system/intern/asset_library.cc:226-228]()
- [source/blender/asset_system/intern/asset_library_service.cc:56-62]()
- [source/blender/asset_system/intern/asset_library_service.cc:73-76]()
- [source/blender/asset_system/intern/library_types/remote_library.cc:69-77]()
- [source/blender/asset_system/intern/library_types/remote_library.cc:79-82]()
- [source/blender/asset_system/intern/library_types/remote_library.cc:207-223]()
- [source/blender/editors/asset/intern/asset_ops.cc:116-131]()
- [source/blender/editors/asset/intern/asset_ops.cc:214-229]()
- [source/blender/editors/asset/intern/asset_ops.cc:251-266]()
- [source/blender/editors/interface/templates/interface_template_running_jobs.cc:208-222]()

### Diagram: Asset Library Hierarchy

```mermaid
graph TD
    subgraph "Asset System Core"
        ALS["AssetLibraryService"]
        AL["AssetLibrary"]
    end

    ALS -->|"get_asset_library()"| AL

    AL <|-- ODL["OnDiskAssetLibrary"]
    AL <|-- RL["RemoteAssetLibrary"]
    
    RL <|-- PRL["PreferencesRemoteAssetLibrary"]
    RL <|-- OEL["OnlineEssentialsLibrary"]

    ODL <|-- EAL["EssentialsAssetLibrary"]
    ODL <|-- PODL["PreferencesOnDiskAssetLibrary"]

    subgraph "Data Structures"
        ALR["AssetLibraryReference"]
        AR["AssetRepresentation"]
    end

    ALS --> ALR
    AL --> AR
```
Sources:
- [source/blender/asset_system/intern/asset_library.cc:218-228]()
- [source/blender/asset_system/intern/asset_library_service.cc:73-130]()
- [source/blender/asset_system/intern/library_types/remote_library.cc:69-118]()

### Diagram: Asset Marking Process

```mermaid
graph TD
    User["User Action (e.g., Mark as Asset)"] --> Operator["ASSET_OT_mark / ASSET_OT_mark_single"]
    Operator --> GetIDs["ED_operator_get_ids_from_context_as_vec()"]
    GetIDs --> IDVecStats["asset_operation_get_id_vec_stats_from_ids()"]
    IDVecStats -- "Poll Check" --> OperatorPoll["asset_mark_poll()"]
    OperatorPoll -- "True" --> AssetMarkHelper["AssetMarkHelper::operator()"]
    AssetMarkHelper --> MarkID["mark_id(ID*)"]
    MarkID --> GeneratePreview["generate_preview()"]
    AssetMarkHelper --> ReportResults["AssetMarkHelper::reportResults()"]
    ReportResults --> WMNotifier["WM_main_add_notifier(NC_ASSET | NA_ADDED)"]
    OperatorPoll -- "False" --> ReportError["BKE_report(RPT_ERROR)"]
```
Sources:
- [source/blender/editors/asset/intern/asset_ops.cc:72-100]()
- [source/blender/editors/asset/intern/asset_ops.cc:116-131]()
- [source/blender/editors/asset/intern/asset_ops.cc:183-199]()
- [source/blender/editors/asset/intern/asset_ops.cc:201-211]()
- [source/blender/editors/asset/intern/asset_ops.cc:214-229]()
- [source/blender/editors/asset/intern/asset_ops.cc:232-250]()

---

# Page: File Import/Export Formats

# File Import/Export Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/addons_core/io_anim_bvh/__init__.py
- scripts/addons_core/io_anim_bvh/export_bvh.py
- scripts/addons_core/io_anim_bvh/import_bvh.py
- scripts/addons_core/io_curve_svg/svg_util.py
- scripts/addons_core/io_scene_fbx/__init__.py
- scripts/addons_core/io_scene_fbx/export_fbx_bin.py
- scripts/addons_core/io_scene_fbx/fbx_utils.py
- scripts/addons_core/io_scene_fbx/import_fbx.py
- scripts/addons_core/io_scene_gltf2/__init__.py
- scripts/addons_core/io_scene_gltf2/blender/com/conversion.py
- scripts/addons_core/io_scene_gltf2/blender/com/extras.py
- scripts/addons_core/io_scene_gltf2/blender/com/gltf2_blender_ui.py
- scripts/addons_core/io_scene_gltf2/blender/com/gltf2_blender_utils.py
- scripts/addons_core/io_scene_gltf2/blender/com/material_helpers.py
- scripts/addons_core/io_scene_gltf2/blender/exp/animation/sampled/data/channels.py
- scripts/addons_core/io_scene_gltf2/blender/exp/animation/sampled/data/keyframes.py
- scripts/addons_core/io_scene_gltf2/blender/exp/animation/sampled/data/sampler.py
- scripts/addons_core/io_scene_gltf2/blender/exp/animation/sampled/object/channels.py
- scripts/addons_core/io_scene_gltf2/blender/exp/attribute_utils.py
- scripts/addons_core/io_scene_gltf2/blender/exp/cameras.py
- scripts/addons_core/io_scene_gltf2/blender/exp/export.py
- scripts/addons_core/io_scene_gltf2/blender/exp/exporter.py
- scripts/addons_core/io_scene_gltf2/blender/exp/gather.py
- scripts/addons_core/io_scene_gltf2/blender/exp/material/extensions/dispersion.py
- scripts/addons_core/io_scene_gltf2/blender/exp/material/extensions/iridescence.py
- scripts/addons_core/io_scene_gltf2/blender/exp/material/image.py
- scripts/addons_core/io_scene_gltf2/blender/exp/material/materials.py
- scripts/addons_core/io_scene_gltf2/blender/exp/material/search_node_tree.py
- scripts/addons_core/io_scene_gltf2/blender/exp/material/texture_info.py
- scripts/addons_core/io_scene_gltf2/blender/exp/material/unlit.py
- scripts/addons_core/io_scene_gltf2/blender/exp/nodes.py
- scripts/addons_core/io_scene_gltf2/blender/exp/obj_data.py
- scripts/addons_core/io_scene_gltf2/blender/exp/pointcloud.py
- scripts/addons_core/io_scene_gltf2/blender/exp/primitive_extract.py
- scripts/addons_core/io_scene_gltf2/blender/exp/primitives.py
- scripts/addons_core/io_scene_gltf2/blender/exp/sampler.py
- scripts/addons_core/io_scene_gltf2/blender/exp/tree.py
- scripts/addons_core/io_scene_gltf2/blender/imp/animation.py
- scripts/addons_core/io_scene_gltf2/blender/imp/animation_pointer.py
- scripts/addons_core/io_scene_gltf2/blender/imp/material.py
- scripts/addons_core/io_scene_gltf2/blender/imp/pbrMetallicRoughness.py
- scripts/addons_core/node_wrangler/__init__.py
- scripts/addons_core/node_wrangler/interface.py
- scripts/addons_core/node_wrangler/operators/__init__.py
- scripts/addons_core/node_wrangler/operators/add_image_sequence.py
- scripts/addons_core/node_wrangler/operators/add_principled_setup.py
- scripts/addons_core/node_wrangler/operators/add_reroutes.py
- scripts/addons_core/node_wrangler/operators/add_texture_setup.py
- scripts/addons_core/node_wrangler/operators/align_selected.py
- scripts/addons_core/node_wrangler/operators/change_factor.py
- scripts/addons_core/node_wrangler/operators/copy_label.py
- scripts/addons_core/node_wrangler/operators/delete_unused.py
- scripts/addons_core/node_wrangler/operators/detach_outputs.py
- scripts/addons_core/node_wrangler/operators/labels_clear.py
- scripts/addons_core/node_wrangler/operators/labels_modify.py
- scripts/addons_core/node_wrangler/operators/lazy_connect.py
- scripts/addons_core/node_wrangler/operators/lazy_mix.py
- scripts/addons_core/node_wrangler/operators/link_active_to_selected.py
- scripts/addons_core/node_wrangler/operators/link_to_output.py
- scripts/addons_core/node_wrangler/operators/merge_selected.py
- scripts/addons_core/node_wrangler/operators/reset_selected.py
- scripts/addons_core/node_wrangler/operators/save_viewer_image.py
- scripts/addons_core/node_wrangler/operators/swap_links.py
- scripts/addons_core/node_wrangler/preferences.py
- scripts/addons_core/node_wrangler/utils/constants.py
- scripts/addons_core/node_wrangler/utils/nodes.py
- scripts/addons_core/ui_translate/update_repo.py
- source/blender/blenkernel/BKE_mesh.hh
- source/blender/blenkernel/intern/layer_test.cc
- source/blender/blenkernel/intern/mesh_validate.cc
- source/blender/blenlib/BLI_hash.hh
- source/blender/blenlib/BLI_hash_fwd.hh
- source/blender/freestyle/intern/blender_interface/BlenderStrokeRenderer.cpp
- source/blender/freestyle/intern/blender_interface/BlenderStrokeRenderer.h
- source/blender/io/fbx/importer/fbx_import.cc
- source/blender/io/fbx/importer/fbx_import_armature.cc
- source/blender/io/fbx/importer/fbx_import_mesh.cc
- source/blender/io/ply/importer/ply_import_mesh.cc
- source/blender/io/stl/importer/stl_import.cc
- source/blender/io/usd/hydra/util.hh
- source/blender/io/usd/intern/usd_attribute_utils.cc
- source/blender/io/usd/intern/usd_attribute_utils.hh
- source/blender/io/usd/intern/usd_colorspace_utils.cc
- source/blender/io/usd/intern/usd_colorspace_utils.hh
- source/blender/io/usd/intern/usd_mesh_utils.cc
- source/blender/io/usd/intern/usd_reader_curve.cc
- source/blender/io/usd/intern/usd_reader_pointinstancer.cc
- source/blender/io/usd/intern/usd_reader_points.cc
- source/blender/io/usd/intern/usd_reader_shape.cc
- source/blender/io/usd/intern/usd_reader_shape.hh
- source/blender/io/usd/intern/usd_writer_abstract.hh
- source/blender/io/usd/intern/usd_writer_curves.cc
- source/blender/io/usd/intern/usd_writer_hair.cc
- source/blender/io/usd/intern/usd_writer_points.hh
- source/blender/io/wavefront_obj/importer/obj_import_mesh.cc
- source/blender/io/wavefront_obj/importer/obj_import_mesh.hh
- tests/files/io_tests/fbx/reference/ufbx_max_geometry_transform_instances_77b.txt
- tests/files/io_tests/gltf/export/01_dispersion.blend
- tests/files/io_tests/gltf/export/24_material_partial_VC.blend
- tests/files/io_tests/gltf/export/38_pointcloud_GN.blend
- tests/files/io_tests/gltf/export/38_pointcloud_object.blend
- tests/files/io_tests/gltf/export/reference/22_node_groups.txt
- tests/files/io_tests/gltf/export/reference/24_material_partial_VC.txt
- tests/files/io_tests/gltf/export/reference/38_pointcloud_GN.txt
- tests/files/io_tests/gltf/export/reference/38_pointcloud_object.txt
- tests/files/io_tests/gltf/export/reference/39_iridescence.txt
- tests/files/sculpting/invalid_mdisp_cube.blend
- tests/files/usd/compare/reference/usd_curve_bspline_all.txt
- tests/files/usd/compare/usd_curve_bspline_all.usda
- tests/files/usd/usd_attribute_test.blend
- tests/files/usd/usd_attribute_varying_test.blend
- tests/files/usd/usd_curves_empty.blend
- tests/files/usd/usd_point_ids.blend
- tests/files/usd/usd_shapes_test.usda
- tests/python/bl_usd_export_test.py
- tests/python/bl_usd_import_test.py
- tests/python/mesh_validate.py

</details>



This page details the major file import and export format implementations within Blender. It covers Universal Scene Description (USD) with its Hydra integration, glTF 2.0, FBX, Alembic, OBJ/MTL, STL, PLY, OTIO, and SVG export. For each format, the implementation details, data flow, and key code entities are described.

## Universal Scene Description (USD)

Blender's USD integration allows robust interchange of complex scene data, including geometry, materials, lights, cameras, and animation, leveraging Pixar's USD library.

### USD Data Flow

The USD import and export process maps between Blender's data blocks (like `Object`, `Mesh`, `Material`, `Scene`) and USD primitives and attributes.

#### USD Import

- **Process**: USD files (`.usd`, `.usda`, `.usdz`) are opened as USD stages, iterating over primitives (prims). Each prim type is dispatched to corresponding importer classes that create Blender data-blocks.

- **Mesh Import**: The `USDMeshReader` class reads vertex positions, face indices, face vertex counts, and optionally normals from USD prims, filling Blender mesh structures. Normals may be read from standard attributes or USD primvars.

- **Material Import**: The `USDMaterialReader` class creates Blender Material data-blocks from USD materials such as `UsdPreviewSurface`. It translates USD material inputs like diffuse color, metallic, roughness, opacity, and normal maps into Blender shader node trees. Texture nodes are created from `UsdUVTexture` inputs, including handling UDIM tiled textures.

- **Lights and Cameras**: USD lights and cameras are imported similarly using specialized readers creating Blender light and camera objects.

**USD Import Data Flow**
```mermaid
graph TD
    USD_File["USD File (usd, usda, usdz)"]
    USD_Stage["USD Stage Reader"]
    Prim_Traversal["Primitive Traversal"]
    USDMeshReader["USDMeshReader"]
    USDMaterialReader["USDMaterialReader"]
    USDLightReader["USDLightReader"]
    USDCameraReader["USDCameraReader"]
    BlenderMesh["Blender Mesh Object"]
    BlenderMaterial["Blender Material"]
    BlenderLight["Blender Light Object"]
    BlenderCamera["Blender Camera Object"]
    BlenderScene["Blender Scene"]

    USD_File --> USD_Stage
    USD_Stage --> Prim_Traversal
    Prim_Traversal --> USDMeshReader
    Prim_Traversal --> USDMaterialReader
    Prim_Traversal --> USDLightReader
    Prim_Traversal --> USDCameraReader
    USDMeshReader --> BlenderMesh
    USDMaterialReader --> BlenderMaterial
    USDLightReader --> BlenderLight
    USDCameraReader --> BlenderCamera
    BlenderMesh & BlenderMaterial & BlenderLight & BlenderCamera --> BlenderScene
```

Key import parameters and controls are encapsulated in the `USDImportParams` struct, managing scale, frame range, and what primitives to import [source/blender/io/usd/usd.hh:183-239]().

#### USD Export

- **Process**: Blender data-blocks are traversed to create corresponding USD primitives within a USD stage, saved to a `.usd` file with options for ASCII (`.usda`) or zipped (`.usdz`) formats.

- **Mesh Export**: `USDWriterMesh` converts Blender mesh data (positions, normals, UVs, vertex colors) into `UsdGeomMesh` prims. Supports exporting subdivision surfaces with different modes (base mesh, tessellated, or subdiv scheme matching) [source/blender/editors/io/io_usd.cc:119-136](). 

- **Material Export**: `USDWriterMaterial` handles material export to USD, supporting generation of `UsdPreviewSurface` shaders and optional MaterialX networks. The export parameters allow toggling of these features [source/blender/io/usd/usd.hh:115-181]().

- **Lights and Cameras**: `USDWriterLight` and `USDWriterCamera` convert Blender light and camera objects to USD prims.

- **World Environment**: Conversion of Blender world shader nodes to `UsdLuxDomeLight` is done, optionally exporting environment textures [source/blender/io/usd/intern/usd_light_convert.cc:144-214](). 

**USD Export Data Flow**
```mermaid
graph TD
    BlenderScene["Blender Scene"]
    USDStageWriter["USD Stage Writer"]
    USDWriterMesh["USDWriterMesh"]
    USDWriterLight["USDWriterLight"]
    USDWriterCamera["USDWriterCamera"]
    USDWriterMaterial["USDWriterMaterial"]
    UsdGeomMesh["UsdGeomMesh"]
    UsdLuxLight["UsdLuxLight"]
    UsdGeomCamera["UsdGeomCamera"]
    UsdShadeMaterial["UsdShadeMaterial"]
    USDStage["USD Stage"]
    USDFile["USD File"]

    BlenderScene --> USDStageWriter
    USDStageWriter --> USDWriterMesh
    USDStageWriter --> USDWriterLight
    USDStageWriter --> USDWriterCamera
    USDStageWriter --> USDWriterMaterial
    USDWriterMesh --> UsdGeomMesh
    USDWriterLight --> UsdLuxLight
    USDWriterCamera --> UsdGeomCamera
    USDWriterMaterial --> UsdShadeMaterial
    UsdGeomMesh & UsdLuxLight & UsdGeomCamera & UsdShadeMaterial --> USDStage
    USDStage --> USDFile
```

#### Hydra Integration

Blender's USD implementation integrates with Hydra, Pixar's rendering architecture, enabling viewport rendering with Hydra delegates. This is housed in `source/blender/io/usd/hydra/` with modules for camera, curves, instancer, light, material, mesh, volume, and world.

Sources:
- [source/blender/io/usd/intern/usd_reader_mesh.cc:174-220]()
- [source/blender/io/usd/intern/usd_reader_material.cc:103-202]()
- [source/blender/io/usd/usd.hh:115-239]()
- [source/blender/io/usd/intern/usd_light_convert.cc:144-214]()
- [source/blender/editors/io/io_usd.cc:52-198]()
- [source/blender/io/usd/intern/usd_capi_export.cc:145-154]()
- [source/blender/io/usd/CMakeLists.txt:169-182]()

---

## glTF 2.0

Blender's glTF 2.0 import and export is implemented via a comprehensive Python add-on `io_scene_gltf2`. It supports glTF 2.0 features including PBR materials, animations, Draco compression, and extensions.

### glTF Add-on Structure

The add-on resides in `scripts/addons_core/io_scene_gltf2/` and is organized into import (`blender/imp`), export (`blender/exp`), and common utilities (`blender/com`).

```mermaid
graph TD
    A["io_scene_gltf2"]
    B["__init__.py"]
    C["blender/"]
    D["blender/exp/"]
    E["blender/imp/"]
    F["blender/com/"]
    B --> C
    C --> D
    C --> E
    C --> F
    D --> D1["tree.py (export logic)"]
    D --> D2["nodes.py"]
    D --> D3["lights.py"]
    D --> D4["primitives.py"]
    D --> D5["primitive_extract.py"]
    E --> E1["mesh.py (import logic)"]
    E --> E2["vnode.py"]
    E --> E3["blender_gltf.py"]
    F --> F1["gltf2_blender_ui.py"]
    F --> F2["gltf2_blender_utils.py"]
```

The `__init__.py` module defines the add-on info, manages script reloading, and registers import-export operators [scripts/addons_core/io_scene_gltf2/__init__.py:1-189]().

### Import/Export Operators

- Export and import operators are registered with Blender, exposing properties such as:
  - `export_format`: `GLB` (binary), `GLTF_SEPARATE` (JSON + separate files), and optionally `GLTF_EMBEDDED` (embedded JSON) [scripts/addons_core/io_scene_gltf2/__init__.py:70-88, 137-156]().
  - Options for animations, materials, textures, compression (Draco, MeshOpt).
- Helper functions like `ensure_filepath_matches_export_format` ensure filenames get appropriate extensions based on chosen format [scripts/addons_core/io_scene_gltf2/__init__.py:70-89]().
- Callbacks like `on_export_format_changed` update the file browser filters when formats change [scripts/addons_core/io_scene_gltf2/__init__.py:90-118]().

### Material Handling and UI

- `NODE_OT_GLTF_SETTINGS` adds a "glTF Material Output" node to shader node trees to facilitate glTF export settings [scripts/addons_core/io_scene_gltf2/blender/com/gltf2_blender_ui.py:19-43]().
- Support for the `KHR_materials_variants` extension allows users to define material variants for export. This is implemented via custom `PropertyGroup` classes and UI panels for managing variants [scripts/addons_core/io_scene_gltf2/blender/com/gltf2_blender_ui.py:65-134]().

Sources:
- [scripts/addons_core/io_scene_gltf2/__init__.py:1-189]()
- [scripts/addons_core/io_scene_gltf2/blender/com/gltf2_blender_ui.py:19-134]()

---

## FBX

Blender's FBX import and export is implemented via a mix of Python scripts and a C++ backend utilizing the `ufbx` library.

### FBX Import

- Implemented mostly in C++, e.g., `source/blender/io/fbx/importer/fbx_import_mesh.cc`.
- Imports mesh geometry, UV maps, vertex colors by reading FBX node attributes.
- Vertex positions: `import_vertex_positions` reads vertex array from `ufbx_mesh` [source/blender/io/fbx/importer/fbx_import_mesh.cc:53-77]().
- Faces: `import_faces` converts FBX polygon and triangle data to Blender corner vertices [source/blender/io/fbx/importer/fbx_import_mesh.cc:79-94]().
- UVs and Vertex Colors: `import_uvs` and `import_colors` map layers to Blender mesh data [source/blender/io/fbx/importer/fbx_import_mesh.cc:157-200]().

### FBX Export

- Mostly a Python implementation in `scripts/addons_core/io_scene_fbx/export_fbx_bin.py`.
- Converts Blender's object hierarchy, mesh geometry, armatures, materials, and animations into FBX binary nodes.
- Templates for FBX node defaults like `fbx_template_def_model` and global settings are defined for structuring the exported file [scripts/addons_core/io_scene_fbx/export_fbx_bin.py:89-156]().

Sources:
- [source/blender/io/fbx/importer/fbx_import_mesh.cc:53-200]()
- [scripts/addons_core/io_scene_fbx/export_fbx_bin.py:89-156]()
- [scripts/addons_core/io_scene_fbx/__init__.py]()

---

## Alembic

Blender supports import and export of Alembic (`.abc`) format primarily through C++ implementation.

- Alembic is used for geometry and animated data interchange.
- Supports mesh, curves, points, and various properties per ABC specification.
- Implementation focuses on efficient handling of animated geometry with support for baked animation and multiple time samples.

Sources:
- `source/blender/io/alembic/`

---

## OBJ/MTL

Blender implements import/export for Wavefront OBJ/MTL, including support for NURBS curves.

### NURBS Import

- Handled in `source/blender/io/wavefront_obj/importer/obj_import_nurbs.cc`.
- Functions include:
  - `create_curve_object` — creates a legacy curve object from OBJ NURBS data [source/blender/io/wavefront_obj/importer/obj_import_nurbs.cc:38-68]().
  - `create_nurbs` overloads for:
    - Legacy `Nurb` structure filling [source/blender/io/wavefront_obj/importer/obj_import_nurbs.cc:93-139]().
    - New `bke::CurvesGeometry` creation [source/blender/io/wavefront_obj/importer/obj_import_nurbs.cc:141-186]().
- Knot multiplicity and mode computation are performed with utility functions [source/blender/io/wavefront_obj/importer/obj_import_nurbs.cc:86-87,112-114]().

Sources:
- [source/blender/io/wavefront_obj/importer/obj_import_nurbs.cc:38-186]()
- [source/blender/io/wavefront_obj/importer/obj_importer.cc]()

---

## STL and PLY

STL and PLY formats are supported for 3D printing and scanned data.

- STL importer/exporter supports mesh topology and normals.
- PLY importer/exporter handles vertex attributes including vertex colors and custom properties.
- Mesh validation utilities (e.g., checking for invalid edges and faces) are often used post-import to ensure data integrity [source/blender/blenkernel/intern/mesh_validate.cc:89-184]().

Sources:
- [source/blender/blenkernel/intern/mesh_validate.cc:89-184]()
- `source/blender/io/stl/`
- `source/blender/io/ply/`

---

## OpenTimelineIO (OTIO)

Blender includes rudimentary support for OTIO, allowing import and export of timeline and clip data for video editing workflows.

- OTIO bindings and functionality are mainly in Python scripts/addons.
- Enables importing complex timeline sequences for the Video Sequence Editor (VSE).

Sources:
- `scripts/addons_core/io_scene_otio/` (not fully detailed here)

---

## Grease Pencil SVG Export

Blender can export Grease Pencil data to vector formats like SVG, ideal for 2D animations and illustration.

### SVG Export Flow

- Implemented in `source/blender/io/grease_pencil/intern/grease_pencil_io_*` files.
- Export handled by `SVGExporter` which inherits base `GreasePencilExporter`.
- Uses pugixml for building SVG XML document.
- Supports exporting based on frame mode (active frame, selected frames, entire scene).
- Strokes are converted to SVG `<path>` elements with attributes set for stroke colors, opacity, line joins, and caps.

**Grease Pencil SVG Export Data Flow**
```mermaid
graph TD
    GP_Object["Blender Grease Pencil Object"]
    GP_Exporter["GreasePencilExporter"]
    SVG_Exporter["SVGExporter"]
    Export_Scene["export_scene()"]
    Write_Header["write_document_header()"]
    Write_Main_Node["write_main_node()"]
    Export_Objects["export_grease_pencil_objects()"]
    Export_Layer["export_grease_pencil_layer()"]
    Write_Path["write_path()"]
    SVG_Document["SVG XML Document (pugixml)"]
    Write_To_File["write_to_file()"]
    SVG_File["SVG File"]

    GP_Object --> GP_Exporter
    GP_Exporter --> SVG_Exporter
    SVG_Exporter --> Export_Scene
    Export_Scene --> Write_Header
    Export_Scene --> Write_Main_Node
    Export_Scene --> Export_Objects
    Export_Objects --> Export_Layer
    Export_Layer --> Write_Path
    Write_Path --> SVG_Document
    SVG_Document --> Write_To_File
    Write_To_File --> SVG_File
```

- Helper functions include `write_stroke_color_attribute()` to set stroke colors and `rgb_to_hexstr()` for color conversion.
- Bounding box calculations with `compute_screen_space_drawing_bounds()` and `compute_objects_bounds()` ensure the SVG's viewport matches content.

Sources:
- [source/blender/io/grease_pencil/intern/grease_pencil_io_export_svg.cc:43-175]()
- [source/blender/io/grease_pencil/intern/grease_pencil_io.cc:128-210]()
- [source/blender/io/grease_pencil/intern/grease_pencil_io_intern.hh]()

---

# Summary Diagram: Major File Import/Export Systems to Code Entities

```mermaid
graph TD
    subgraph USD
        USD_Import["USD Import"]
        USD_Export["USD Export"]
        USD_Import --> USDMeshReader["USDMeshReader (usd_reader_mesh.cc)"]
        USD_Import --> USDMaterialReader["USDMaterialReader (usd_reader_material.cc)"]
        USD_Export --> USDWriterMesh["USDWriterMesh (usd_writer_mesh.hh)"]
        USD_Export --> USDWriterMaterial["USDWriterMaterial (usd_writer_material.hh)"]
    end

    subgraph glTF2_Addon
        Init["__init__.py"]
        BlenderExp["blender/exp/*"]
        BlenderImp["blender/imp/*"]
        BlenderCom["blender/com/*"]
        Init --> BlenderExp
        Init --> BlenderImp
        Init --> BlenderCom
    end

    subgraph FBX
        FBX_Import["FBX Import C++ (fbx_import_mesh.cc)"]
        FBX_Export["FBX Export Python (export_fbx_bin.py)"]
    end

    subgraph OBJ
        OBJ_NURBS["OBJ NURBS Import (obj_import_nurbs.cc)"]
    end

    subgraph GPencil
        GP_Exporter["GreasePencilExporter (grease_pencil_io.cc)"]
        SVG_Exporter["SVGExporter (grease_pencil_io_export_svg.cc)"]
    end

    USD_Import --> USD_Export
    BlenderExp --> Init
    BlenderImp --> Init
    BlenderCom --> Init
```

---

# References

- [source/blender/io/usd/intern/usd_reader_mesh.cc:174-220]()
- [source/blender/io/usd/intern/usd_reader_material.cc:103-202]()
- [source/blender/io/usd/usd.hh:115-239]()
- [source/blender/io/usd/intern/usd_light_convert.cc:144-214]()
- [source/blender/io/usd/intern/usd_capi_export.cc:145-154]()
- [scripts/addons_core/io_scene_gltf2/__init__.py:1-189]()
- [scripts/addons_core/io_scene_gltf2/blender/com/gltf2_blender_ui.py:19-134]()
- [source/blender/io/fbx/importer/fbx_import_mesh.cc:53-200]()
- [scripts/addons_core/io_scene_fbx/export_fbx_bin.py:89-156]()
- [source/blender/io/wavefront_obj/importer/obj_import_nurbs.cc:38-186]()
- [source/blender/io/grease_pencil/intern/grease_pencil_io_export_svg.cc:43-175]()
- [source/blender/io/grease_pencil/intern/grease_pencil_io.cc:128-210]()
- [source/blender/blenkernel/intern/mesh_validate.cc:89-184]()

---

# Page: Asset System

# Asset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/blender_assets.cats.txt
- assets/brushes/essentials_brushes-mesh_texture.blend
- assets/nodes/compositing_nodes_essentials.blend
- assets/nodes/geometry_nodes_dynamics_assets.blend
- assets/nodes/geometry_nodes_essentials.blend
- assets/nodes/principal_components.blend
- assets/nodes/procedural_hair_node_assets.blend
- assets/nodes/shading_nodes_essentials.blend
- scripts/addons_core/pose_library/gui.py
- scripts/modules/_bpy_internal/assets/remote_library/asset_downloader.py
- scripts/modules/_bpy_internal/assets/remote_library/blender_asset_library_openapi.py
- scripts/modules/_bpy_internal/assets/remote_library/blender_asset_library_openapi.yaml
- scripts/modules/_bpy_internal/assets/remote_library/cli_listing_generator_asset_finder.py
- scripts/modules/_bpy_internal/assets/remote_library/listing_downloader.py
- scripts/modules/_bpy_internal/extensions/stale_file_manager.py
- scripts/startup/bl_ui/space_filebrowser.py
- source/blender/asset_system/AS_asset_catalog_path.hh
- source/blender/asset_system/AS_asset_library.hh
- source/blender/asset_system/AS_asset_representation.hh
- source/blender/asset_system/AS_essentials_library.hh
- source/blender/asset_system/AS_remote_library.hh
- source/blender/asset_system/CMakeLists.txt
- source/blender/asset_system/intern/asset_catalog_path.cc
- source/blender/asset_system/intern/asset_library.cc
- source/blender/asset_system/intern/asset_library_service.cc
- source/blender/asset_system/intern/asset_library_service.hh
- source/blender/asset_system/intern/asset_representation.cc
- source/blender/asset_system/intern/library_types/all_library.cc
- source/blender/asset_system/intern/library_types/all_library.hh
- source/blender/asset_system/intern/library_types/essentials_library.cc
- source/blender/asset_system/intern/library_types/essentials_library.hh
- source/blender/asset_system/intern/library_types/on_disk_library.cc
- source/blender/asset_system/intern/library_types/on_disk_library.hh
- source/blender/asset_system/intern/library_types/preferences_on_disk_library.cc
- source/blender/asset_system/intern/library_types/preferences_on_disk_library.hh
- source/blender/asset_system/intern/library_types/remote_library.cc
- source/blender/asset_system/intern/library_types/remote_library.hh
- source/blender/asset_system/intern/library_types/runtime_library.cc
- source/blender/blenkernel/BKE_asset_edit.hh
- source/blender/blenkernel/intern/asset.cc
- source/blender/blenkernel/intern/asset_edit.cc
- source/blender/editors/animation/anim_asset_ops.cc
- source/blender/editors/asset/ED_asset_shelf.hh
- source/blender/editors/asset/intern/asset_indexer.cc
- source/blender/editors/asset/intern/asset_indexer_remote_file_status.cc
- source/blender/editors/asset/intern/asset_library_reference_enum.cc
- source/blender/editors/asset/intern/asset_list.cc
- source/blender/editors/asset/intern/asset_ops.cc
- source/blender/editors/interface/regions/interface_region_hud.cc
- source/blender/editors/sculpt_paint/brush_asset_ops.cc
- source/blender/editors/space_file/CMakeLists.txt
- source/blender/editors/space_file/asset_catalog_tree_view.cc
- source/blender/editors/space_file/file_banner.cc
- source/blender/editors/space_file/file_banner.hh
- source/blender/editors/space_file/file_banner_remote_assets.cc
- source/blender/editors/space_file/file_intern.hh
- source/blender/editors/space_file/file_ops.cc
- source/blender/editors/space_file/file_panels.cc
- source/blender/editors/space_file/filelist.hh
- source/blender/editors/space_file/filelist/filelist.cc
- source/blender/editors/space_file/filelist/filelist_filter.cc
- source/blender/editors/space_file/filelist/filelist_intern.hh
- source/blender/editors/space_file/filelist/filelist_readjob.cc
- source/blender/editors/space_file/filelist/filelist_readjob_asset_library_essentials.cc
- source/blender/editors/space_file/filelist/filelist_readjob_common.cc
- source/blender/editors/space_file/filelist/filelist_readjob_directories.cc
- source/blender/editors/space_file/filesel.cc
- source/blender/editors/space_file/space_file.cc
- source/blender/makesdna/DNA_asset_types.h
- source/blender/makesrna/intern/rna_asset.cc
- source/blender/makesrna/intern/rna_wm_api.cc
- tests/files/modeling/geometry_nodes/essentials/curve_to_tube_custom_caps.blend
- tests/python/assets/remote_library/listing_downloader_test.py

</details>



The purpose of this page is to explain the Blender Asset System architecture, covering asset libraries (on-disk, remote, and essentials), catalogs, asset representations, file browser integration, the asset shelf UI, and bundled assets.

## 1. Asset Library Architecture

The core of the system is the `AssetLibrary`, which manages a collection of assets and their organizational metadata (catalogs) [source/blender/asset_system/AS_asset_library.hh:44-46]().

### Asset Library Types
Blender supports several specialized library implementations inheriting from the base `AssetLibrary` class [source/blender/asset_system/AS_asset_library.hh:44-58]():
*   **On-Disk Libraries**: Standard libraries where assets are stored in `.blend` files within a directory hierarchy [source/blender/asset_system/intern/library_types/preferences_on_disk_library.cc:25-30]().
*   **Remote Libraries**: Metadata is fetched from a URL, and assets are downloaded on demand [source/blender/asset_system/intern/library_types/remote_library.cc:68-76](). These utilize a Python-based downloader for background HTTP requests [scripts/modules/_bpy_internal/assets/remote_library/asset_downloader.py:1-10]().
*   **Essentials Library**: A built-in library providing standard assets (like brushes and node groups) bundled in the `assets/` directory [source/blender/asset_system/intern/library_types/essentials_library.cc:25-30](). This includes `geometry_nodes_essentials.blend` [assets/nodes/geometry_nodes_essentials.blend:1-3]() and `compositing_nodes_essentials.blend` [assets/nodes/compositing_nodes_essentials.blend:1-3]().
*   **Current File**: A dynamic library representing assets marked within the currently open session [source/blender/asset_system/intern/asset_library_service.cc:94-96]().

### Asset Library Service
The `AssetLibraryService` is a singleton that manages the lifecycle of these libraries. It handles caching and ensures that libraries are only loaded when needed [source/blender/asset_system/intern/asset_library_service.cc:56-62]().

**Key Entity Mapping: Library Management**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        L1["AssetLibrary"]
        L2["LibraryManager"]
        L3["RemoteStorage"]
    end

    subgraph "CodeEntitySpace"
        C1["blender::asset_system::AssetLibrary"]
        C2["blender::asset_system::AssetLibraryService"]
        C3["blender::asset_system::RemoteAssetLibrary"]
        C4["AssetLibraryReference"]
    end

    L1 --- C1
    L2 --- C2
    L3 --- C3
    
    C2 -- "get_asset_library()" --> C1
    C4 -- "identifies" --> C1
    C1 <|-- C3
```
Sources: [source/blender/asset_system/AS_asset_library.hh:44-58](), [source/blender/asset_system/intern/asset_library.cc:48-53](), [source/blender/asset_system/intern/asset_library_service.cc:73-124]()

## 2. Asset Representations and Metadata

Assets are not loaded as full ID data-blocks until explicitly requested for import. Instead, the system uses `AssetRepresentation` to store lightweight metadata.

### AssetRepresentation
This class contains information required to display an asset in the UI without opening the source `.blend` file:
*   **Name and ID Type**: The name of the data-block and its type (e.g., Object, Material, Action) [source/blender/asset_system/AS_asset_representation.hh:116-125]().
*   **Metadata**: Stored in `AssetMetaData`, including descriptions, authors, and tags [source/blender/makesdna/DNA_asset_types.h:120-130]().
*   **Preview Image**: A `PreviewImage` used for thumbnails in the Asset Browser [source/blender/asset_system/AS_asset_representation.hh:150-160]().

### Data Flow: Asset Activation
When an asset (such as a brush or node group) is activated:
1.  The `FileList` identifies the entry as an asset [source/blender/editors/space_file/filelist/filelist.cc:80-84]().
2.  `AssetRepresentation` provides the library path via `full_library_path()` [source/blender/editors/space_file/filelist/filelist.cc:89-93]().
3.  If it's a remote asset, the system checks `remote_file_status()` [source/blender/editors/space_file/filelist/filelist.cc:102-105]() and may trigger a download via `remote_library_request_download` [source/blender/asset_system/intern/library_types/remote_library.cc:96-100]().

Sources: [source/blender/asset_system/AS_asset_representation.hh:38-50](), [source/blender/asset_system/intern/library_types/remote_library.cc:96-100](), [source/blender/editors/space_file/filelist/filelist.cc:77-112]()

## 3. Asset Catalogs

Catalogs provide a virtual folder structure for assets, independent of their physical location on disk.

### Catalog Definition
Catalogs are defined in `.cats.txt` files [assets/blender_assets.cats.txt:1-5](). The `AssetCatalogService` manages these definitions [source/blender/asset_system/intern/asset_library.cc:226-229]().
*   **UUID**: Each catalog has a unique identifier (`bUUID`) to maintain organization even if the path name changes [source/blender/asset_system/AS_asset_catalog.hh:150-160]().
*   **Path**: A slash-separated string defining its position in the UI tree [source/blender/asset_system/AS_asset_catalog.hh:150-160]().
*   **Filtering**: `filelist_set_asset_catalog_filter_options` updates the file list visibility based on selected catalogs [source/blender/editors/space_file/filelist/filelist.cc:163-180]().

Sources: [source/blender/asset_system/AS_asset_catalog.hh:150-160](), [source/blender/asset_system/intern/asset_library.cc:218-229](), [source/blender/editors/space_file/filelist/filelist.cc:163-180]()

## 4. File Browser and Asset List Integration

The Asset Browser is a specialized mode of the `SpaceFile` (File Browser), identified by `FILE_BROWSE_MODE_ASSETS` [source/blender/makesdna/DNA_space_enums.h:225-226]().

### FileList and AssetList
The `FileList` structure is extended to support assets. It tracks the current `asset_library_ref` and handles refreshing when libraries switch [source/blender/editors/space_file/filelist/filelist.cc:203-224](). The `SpaceFile` itself can switch between `FILE_BROWSE_MODE_FILES` and `FILE_BROWSE_MODE_ASSETS` [source/blender/editors/space_file/space_file.cc:203-214]().

**Code Entity Space: Asset Retrieval Pipeline**
```mermaid
graph LR
    subgraph "UILayer"
        U1["SpaceFile"]
        U2["AssetShelf"]
        U3["FILEBROWSER_HT_header"]
    end

    subgraph "ProcessingLayer"
        P1["FileList"]
        P2["filelist_readjob"]
        P3["ED_fileselect_ensure_active_params"]
    end

    subgraph "DataLayer"
        D1["blender::asset_system::AssetLibrary"]
        D2["blender::asset_system::AssetRepresentation"]
    end

    U1 --> P1
    P3 -- "retrieves" --> P1
    P1 -- "manages" --> P2
    P2 -- "queries" --> D1
    D1 -- "returns" --> D2
    U2 -- "queries" --> P1
    U3 -- "draw_asset_browser_buttons()" --> U1
```
Sources: [source/blender/editors/space_file/space_file.cc:203-214](), [source/blender/editors/space_file/filelist/filelist.cc:186-201](), [scripts/startup/bl_ui/space_filebrowser.py:16-56]()

### Import Methods
Assets can be imported using several methods, tracked via `AssetLibrary` settings [source/blender/asset_system/intern/asset_library.cc:167-181]():
*   **Link**: Data remains in the source file.
*   **Append**: Data is copied into the current file.
*   **Append (Reuse)**: Data is copied, but existing identical data-blocks are reused.
*   **Pack**: For remote assets, data is downloaded and packed into the `.blend` file [source/blender/asset_system/intern/library_types/remote_library.cc:102-108]().

Sources: [source/blender/asset_system/intern/asset_library.cc:167-214](), [source/blender/asset_system/intern/library_types/remote_library.cc:102-108]()

## 5. UI Integration: Asset Shelf and Progress Tracking

### Asset Shelf
The Asset Shelf provides a region for quick asset access within editors like the 3D Viewport. It utilizes the `AssetLibrary` back-end but presents a compact, filtered view. The `ensure_asset_ui_visible` function can automatically open the asset shelf in the current 3D view if no asset UI is visible [source/blender/editors/animation/anim_asset_ops.cc:190-201]().

### Progress and Tooltips
*   **Progress Tracking**: `ProgressData` and related structures in the remote library system monitor active downloads [source/blender/asset_system/intern/library_types/remote_library.cc:215-224]().
*   **UI Feedback**: Progress is reported to the Window Manager via `rna_progress_update` during long-running tasks [source/blender/makesrna/intern/rna_wm_api.cc:218-221]().

Sources: [source/blender/asset_system/intern/library_types/remote_library.cc:215-224](), [source/blender/makesrna/intern/rna_wm_api.cc:218-221](), [source/blender/editors/animation/anim_asset_ops.cc:190-201]()

---

# Page: Sequencer and Video Editing

# Sequencer and Video Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/startup/bl_ui/properties_strip.py
- scripts/startup/bl_ui/space_sequencer.py
- source/blender/editors/animation/keyframes_keylist.cc
- source/blender/editors/space_sequencer/sequencer_add.cc
- source/blender/editors/space_sequencer/sequencer_clipboard.cc
- source/blender/editors/space_sequencer/sequencer_drag_drop.cc
- source/blender/editors/space_sequencer/sequencer_edit.cc
- source/blender/editors/space_sequencer/sequencer_intern.hh
- source/blender/editors/space_sequencer/sequencer_retiming.cc
- source/blender/editors/space_sequencer/sequencer_retiming_draw.cc
- source/blender/editors/space_sequencer/sequencer_select.cc
- source/blender/editors/space_sequencer/sequencer_thumbnails.cc
- source/blender/editors/space_sequencer/sequencer_timeline_draw.cc
- source/blender/editors/space_sequencer/space_sequencer.cc
- source/blender/editors/transform/transform_convert_sequencer.cc
- source/blender/editors/transform/transform_convert_sequencer_image.cc
- source/blender/editors/transform/transform_convert_sequencer_retiming.cc
- source/blender/editors/transform/transform_gizmo_2d.cc
- source/blender/editors/transform/transform_snap_sequencer.cc
- source/blender/makesdna/DNA_sequence_types.h
- source/blender/makesrna/intern/rna_sequencer.cc
- source/blender/makesrna/intern/rna_sequencer_api.cc
- source/blender/sequencer/SEQ_add.hh
- source/blender/sequencer/SEQ_edit.hh
- source/blender/sequencer/SEQ_iterator.hh
- source/blender/sequencer/SEQ_retiming.hh
- source/blender/sequencer/SEQ_sequencer.hh
- source/blender/sequencer/SEQ_time.hh
- source/blender/sequencer/SEQ_transform.hh
- source/blender/sequencer/SEQ_utils.hh
- source/blender/sequencer/intern/iterator.cc
- source/blender/sequencer/intern/sequencer.cc
- source/blender/sequencer/intern/strip_add.cc
- source/blender/sequencer/intern/strip_edit.cc
- source/blender/sequencer/intern/strip_retiming.cc
- source/blender/sequencer/intern/strip_time.cc
- source/blender/sequencer/intern/strip_time.hh
- source/blender/sequencer/intern/strip_transform.cc

</details>



The Video Sequence Editor (VSE) is Blender's multi-track video editing system. It allows users to assemble various media types—videos, images, audio, and Blender scenes—into a timeline, apply effects, and render the final result. The system is split between the `blender::seq` namespace (core logic, rendering, and data management) and the `blender::ed::vse` namespace (UI, operators, and timeline drawing).

### Core Architecture and Data Model

The sequencer's data model is centered around the `Editing` struct, which is stored within a `Scene` [source/blender/sequencer/intern/sequencer.cc:205-207](). The primary unit of data is the `Strip` (represented by the `Strip` struct), which can contain various types of media or effects [source/blender/makesdna/DNA_sequence_types.h:13-14]().

| Entity | Code Symbol | Description |
| :--- | :--- | :--- |
| **Sequencer Data** | `Editing` | Root container for strips, channels, and VSE-specific scene settings [source/blender/makesdna/DNA_sequence_types.h:34-35](). |
| **Sequence Strip** | `Strip` | Individual timeline element (Movie, Image, Sound, Effect, etc.) [source/blender/makesdna/DNA_sequence_types.h:10-11](). |
| **Strip Element** | `StripElem` | Represents individual frames/files within a strip (e.g., image sequences) [source/blender/makesrna/intern/rna_sequencer.cc:209-213](). |
| **Timeline Channel** | `SeqTimelineChannel` | Horizontal track for organizing strips; supports locking and muting [source/blender/makesdna/DNA_sequence_types.h:222-227](). |

The following diagram illustrates the relationship between the Scene, the Editing state, and the underlying Strip data structures:

**Sequencer Data Entity Relationship**
```mermaid
graph TD
    subgraph "DNA_scene_types.h"
        Scene["struct Scene"]
    end

    subgraph "DNA_sequence_types.h"
        Scene -- "ed" --> Editing["struct Editing"]
        Editing -- "seqbase (ListBase)" --> Strip["struct Strip"]
        Editing -- "channels (ListBase)" --> SeqTimelineChannel["struct SeqTimelineChannel"]
        
        Strip -- "data" --> StripData["struct StripData"]
        StripData -- "stripdata (void*)" --> StripElem["struct StripElem"]
        Strip -- "proxy" --> StripProxy["struct StripProxy"]
    end

    subgraph "BKE / SEQ Namespaces"
        Strip -- "calls" --> BKE_sound["BKE_sound_..."]
        Strip -- "processed by" --> SEQ_render["SEQ_render_..."]
    end
```
Sources: [source/blender/makesdna/DNA_sequence_types.h:40-270](), [source/blender/sequencer/intern/sequencer.cc:127-164]()

### Strip Types and Effects

Strips are categorized by their source or function. Core types include:
*   **Media Strips**: `STRIP_TYPE_MOVIE`, `STRIP_TYPE_IMAGE`, `STRIP_TYPE_SOUND` [source/blender/makesdna/DNA_sequence_types.h:122-126]().
*   **Blender Integration**: `STRIP_TYPE_SCENE` (renders a 3D scene directly into the timeline) and `STRIP_TYPE_MASK` [source/blender/makesdna/DNA_sequence_types.h:124-129]().
*   **Effect Strips**: `STRIP_TYPE_CROSS`, `STRIP_TYPE_COLOR`, `STRIP_TYPE_GAUSSIAN_BLUR`, etc. [source/blender/makesdna/DNA_sequence_types.h:131-153]().

Effects are managed via the `SEQ_effects.hh` interface. Some effects are "internal" (built into the core), while others are handled as modifiers via `StripModifierData` [source/blender/makesrna/intern/rna_sequencer.cc:50-64](). The `rna_enum_strip_modifier_type_items` array defines the available video and audio modifiers [source/blender/makesrna/intern/rna_sequencer.cc:66-80]().

For details on the rendering pipeline and effect processing, see [Sequencer Core and Rendering](#14.1).

### Timeline and Rendering Pipeline

The rendering pipeline in the VSE is a stack-based evaluator. It iterates through channels from bottom to top, blending strips based on their `blend_mode` (e.g., `STRIP_BLEND_ALPHAOVER`, `STRIP_BLEND_ADD`) [source/blender/makesdna/DNA_sequence_types.h:162-193]().

**Key Rendering Components:**
*   **Prefetch System**: A background job (`PrefetchJob`) that pre-renders frames around the playhead into a cache to ensure smooth playback [source/blender/sequencer/intern/prefetch.cc:63-104]().
*   **Cache Management**: Multiple cache levels exist, including `source_image_cache`, `intra_frame_cache`, and `final_image_cache` (composited frames) [source/blender/sequencer/intern/render.cc:73-75]().
*   **Retiming**: A system for non-linear time warping of strips using `retiming_keys` [source/blender/makesdna/DNA_sequence_types.h:61]().

**Rendering Pipeline Overview**
```mermaid
graph LR
    InputMedia[("Input Media (Movie, Image, Sound)")] --> Read[("MOV_read / IMB_imbuf")]
    Read --> Transform["SEQ_transform_..."]
    Transform --> Effects["SEQ_effects_..."]
    Effects --> Blending["seq_render_strip_stack"]
    Blending --> Cache["Final Image Cache"]
    Cache --> Display["SpaceSeq Preview"]

    subgraph "Code Entities"
        SEQ_render["source/blender/sequencer/intern/render.cc"]
        SEQ_prefetch["source/blender/sequencer/intern/prefetch.cc"]
        SEQ_transform["source/blender/sequencer/intern/render.cc:68"]
        SEQ_effects["source/blender/sequencer/intern/render.cc:60"]
    end
```
Sources: [source/blender/sequencer/intern/render.cc:89-94](), [source/blender/sequencer/intern/prefetch.cc:209-216](), [source/blender/sequencer/intern/render.cc:73-75]()

### User Interface and Interaction

The VSE UI is defined in `space_sequencer.cc`. It consists of several regions:
*   **Timeline (RGN_TYPE_WINDOW)**: The main area for manipulating strips [source/blender/editors/space_sequencer/space_sequencer.cc:165-168]().
*   **Preview (RGN_TYPE_PREVIEW)**: Visual output of the current frame [source/blender/editors/space_sequencer/space_sequencer.cc:144-147]().
*   **Channels (RGN_TYPE_CHANNELS)**: UI for track headers and management [source/blender/editors/space_sequencer/space_sequencer.cc:135-138]().

The interface utilizes the `View2D` system for zooming and panning the timeline and preview [source/blender/editors/space_sequencer/space_sequencer.cc:149-162](). Selection logic is handled in `sequencer_select.cc`, supporting box selection, handle selection, and linked time selection [source/blender/editors/space_sequencer/sequencer_select.cc:77-114]().

The `SpaceSeq` struct holds the editor's runtime data, including `view_type` (e.g., `SEQUENCER`, `PREVIEW`, `SEQUENCER_PREVIEW`) and display options [source/blender/editors/space_sequencer/sequencer_intern.hh:45](). UI elements like headers and panels are defined in `scripts/startup/bl_ui/space_sequencer.py`, using `bpy.types.Header` and `bpy.types.Panel` [scripts/startup/bl_ui/space_sequencer.py:7-9]().

For details on the UI framework and editor regions, see [Sequencer UI and Timeline](#14.2).

### Audio Integration

Audio strips (`STRIP_TYPE_SOUND`) interface with Blender's sound system via `BKE_sound`. The sequencer manages volume, pitch, and panning animation through F-Curves [source/blender/makesdna/DNA_sequence_types.h:69-73](). It also supports pitch correction and waveform drawing, controlled by flags like `SEQ_AUDIO_DRAW_WAVEFORM` and `SEQ_AUDIO_PITCH_CORRECTION` [source/blender/makesdna/DNA_sequence_types.h:72-81](). Audio modifiers like `SOUND_EQUALIZER` and `PITCH` are defined in `rna_sequencer.cc` [source/blender/makesrna/intern/rna_sequencer.cc:60-63]().

Sources: [source/blender/makesdna/DNA_sequence_types.h:69-81](), [source/blender/makesrna/intern/rna_sequencer.cc:60-63](), [source/blender/editors/space_sequencer/sequencer_edit.cc:37-40]()

---
**Child Pages:**
- [Sequencer Core and Rendering](#14.1) — Detailed documentation of the data model, prefetch/cache systems, and rendering stack.
- [Sequencer UI and Timeline](#14.2) — Deep dive into the VSE editor UI, View2D synchronization, and timeline interaction operators.

---

# Page: Sequencer Core and Rendering

# Sequencer Core and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- extern/audaspace/bindings/C/AUD_Special.cpp
- extern/audaspace/bindings/C/AUD_Special.h
- extern/audaspace/include/file/FileWriter.h
- extern/audaspace/src/file/FileWriter.cpp
- scripts/startup/bl_ui/properties_strip.py
- scripts/startup/bl_ui/space_sequencer.py
- source/blender/blenkernel/BKE_sound.hh
- source/blender/blenkernel/intern/sound.cc
- source/blender/depsgraph/intern/eval/deg_eval_runtime_backup_sequence.cc
- source/blender/depsgraph/intern/eval/deg_eval_runtime_backup_sequence.h
- source/blender/depsgraph/intern/eval/deg_eval_runtime_backup_sound.cc
- source/blender/depsgraph/intern/eval/deg_eval_runtime_backup_sound.h
- source/blender/editors/animation/keyframes_keylist.cc
- source/blender/editors/sound/sound_ops.cc
- source/blender/editors/space_sequencer/sequencer_add.cc
- source/blender/editors/space_sequencer/sequencer_clipboard.cc
- source/blender/editors/space_sequencer/sequencer_drag_drop.cc
- source/blender/editors/space_sequencer/sequencer_edit.cc
- source/blender/editors/space_sequencer/sequencer_intern.hh
- source/blender/editors/space_sequencer/sequencer_preview.cc
- source/blender/editors/space_sequencer/sequencer_preview_draw.cc
- source/blender/editors/space_sequencer/sequencer_retiming.cc
- source/blender/editors/space_sequencer/sequencer_retiming_draw.cc
- source/blender/editors/space_sequencer/sequencer_scopes.cc
- source/blender/editors/space_sequencer/sequencer_scopes.hh
- source/blender/editors/space_sequencer/sequencer_select.cc
- source/blender/editors/space_sequencer/sequencer_text_edit.cc
- source/blender/editors/space_sequencer/sequencer_thumbnails.cc
- source/blender/editors/space_sequencer/sequencer_timeline_draw.cc
- source/blender/editors/space_sequencer/sequencer_view.cc
- source/blender/editors/space_sequencer/space_sequencer.cc
- source/blender/editors/transform/transform_convert_sequencer.cc
- source/blender/editors/transform/transform_convert_sequencer_image.cc
- source/blender/editors/transform/transform_convert_sequencer_retiming.cc
- source/blender/editors/transform/transform_gizmo_2d.cc
- source/blender/editors/transform/transform_snap_sequencer.cc
- source/blender/makesdna/DNA_sequence_types.h
- source/blender/makesdna/DNA_sound_types.h
- source/blender/makesrna/intern/rna_sequencer.cc
- source/blender/makesrna/intern/rna_sequencer_api.cc
- source/blender/sequencer/CMakeLists.txt
- source/blender/sequencer/SEQ_add.hh
- source/blender/sequencer/SEQ_edit.hh
- source/blender/sequencer/SEQ_effects.hh
- source/blender/sequencer/SEQ_iterator.hh
- source/blender/sequencer/SEQ_modifiertypes.hh
- source/blender/sequencer/SEQ_preview_cache.hh
- source/blender/sequencer/SEQ_render.hh
- source/blender/sequencer/SEQ_retiming.hh
- source/blender/sequencer/SEQ_sequencer.hh
- source/blender/sequencer/SEQ_sound.hh
- source/blender/sequencer/SEQ_time.hh
- source/blender/sequencer/SEQ_transform.hh
- source/blender/sequencer/SEQ_utils.hh
- source/blender/sequencer/intern/cache/final_image_cache.cc
- source/blender/sequencer/intern/cache/final_image_cache.hh
- source/blender/sequencer/intern/cache/intra_frame_cache.cc
- source/blender/sequencer/intern/cache/intra_frame_cache.hh
- source/blender/sequencer/intern/cache/preview_cache.cc
- source/blender/sequencer/intern/cache/source_image_cache.cc
- source/blender/sequencer/intern/cache/source_image_cache.hh
- source/blender/sequencer/intern/effects/effects.cc
- source/blender/sequencer/intern/effects/effects.hh
- source/blender/sequencer/intern/iterator.cc
- source/blender/sequencer/intern/modifiers/MOD_sound_echo.cc
- source/blender/sequencer/intern/modifiers/MOD_sound_pitch.cc
- source/blender/sequencer/intern/prefetch.cc
- source/blender/sequencer/intern/render.cc
- source/blender/sequencer/intern/render.hh
- source/blender/sequencer/intern/sequencer.cc
- source/blender/sequencer/intern/sound.cc
- source/blender/sequencer/intern/strip_add.cc
- source/blender/sequencer/intern/strip_edit.cc
- source/blender/sequencer/intern/strip_retiming.cc
- source/blender/sequencer/intern/strip_time.cc
- source/blender/sequencer/intern/strip_time.hh
- source/blender/sequencer/intern/strip_transform.cc

</details>



The Sequencer (Video Sequence Editor or VSE) core manages the data model, timeline evaluation, and rendering pipeline for video editing in Blender. It supports a multi-channel timeline with various strip types, real-time previewing via a prefetch/cache system, and a flexible retiming engine.

## Sequencer Data Model

The sequencer data is anchored in the `Editing` struct, which is stored within a `Scene` [source/blender/makesdna/DNA_scene_types.h:541-541](). The primary unit of data is the `Strip` (represented by the `Sequence` struct in DNA) [source/blender/makesdna/DNA_sequence_types.h:444-444]().

### Core Structures
- **`Editing`**: Contains the `seqbase` (list of top-level strips) and channel definitions [source/blender/makesdna/DNA_sequence_types.h:730-785](). It also maintains the `act_strip` (active strip) pointer [source/blender/makesdna/DNA_sequence_types.h:735-735]().
- **`Sequence` (Strip)**: Represents a single piece of media or effect. It contains timing information (`start`, `len`), rendering properties (`blend_mode`, `opacity`), and a pointer to the actual data [source/blender/makesdna/DNA_sequence_types.h:444-630]().
- **`StripData`**: Holds media-specific references such as `bSound`, `MovieClip`, or `Scene` pointers, along with transform and crop settings [source/blender/makesdna/DNA_sequence_types.h:313-332]().
- **`StripElem`**: Used primarily for image sequences to store individual filenames and metadata [source/blender/makesdna/DNA_sequence_types.h:234-240]().
- **`SeqTimelineChannel`**: Defines properties for individual timeline channels, such as name, lock status, and mute status [source/blender/makesdna/DNA_sequence_types.h:698-713]().

### Strip Types and Hierarchy
Strips are categorized into media sources and effects.
- **Media Strips**: `STRIP_TYPE_IMAGE`, `STRIP_TYPE_META`, `STRIP_TYPE_SCENE`, `STRIP_TYPE_MOVIE`, `STRIP_TYPE_SOUND`, `STRIP_TYPE_MOVIECLIP`, `STRIP_TYPE_MASK`, `STRIP_TYPE_COLOR`, `STRIP_TYPE_TEXT` [source/blender/makesdna/DNA_sequence_types.h:122-153]().
- **Effect Strips**: `STRIP_TYPE_CROSS`, `STRIP_TYPE_ADD`, `STRIP_TYPE_SUB`, `STRIP_TYPE_ALPHAOVER`, `STRIP_TYPE_ALPHAUNDER`, `STRIP_TYPE_GAMCROSS`, `STRIP_TYPE_MUL`, `STRIP_TYPE_COMPOSITOR`, `STRIP_TYPE_WIPE`, `STRIP_TYPE_GLOW`, `STRIP_TYPE_SPEED`, `STRIP_TYPE_MULTICAM`, `STRIP_TYPE_ADJUSTMENT`, `STRIP_TYPE_GAUSSIAN_BLUR`, `STRIP_TYPE_COLORMIX` [source/blender/makesdna/DNA_sequence_types.h:122-153]().
- **Meta Strips**: `STRIP_TYPE_META` allows nesting by containing its own `seqbase` [source/blender/makesdna/DNA_sequence_types.h:123-123]().

### Code-to-Entity Mapping: Data Model
The following diagram illustrates how DNA structures map to the Sequencer's logical entities.

Title: Sequencer Data Model Entity Mapping
```mermaid
graph TD
    subgraph "DNA_Space"
        Scene["Scene (DNA_scene_types.h)"]
        Editing["Editing (DNA_sequence_types.h)"]
        Sequence["Sequence / Strip (DNA_sequence_types.h)"]
        StripData["StripData (DNA_sequence_types.h)"]
        SeqTimelineChannel["SeqTimelineChannel (DNA_sequence_types.h)"]
    end

    Scene -- "scene->ed" --> Editing
    Editing -- "ed->seqbase (ListBase)" --> Sequence
    Editing -- "ed->channels (ListBase)" --> SeqTimelineChannel
    Sequence -- "strip->data" --> StripData
    Sequence -- "strip->seqbase (Meta)" --> Sequence
```
Sources: [source/blender/makesdna/DNA_scene_types.h:541-541](), [source/blender/makesdna/DNA_sequence_types.h:444-444](), [source/blender/makesdna/DNA_sequence_types.h:730-785](), [source/blender/makesdna/DNA_sequence_types.h:122-153]()

---

## Rendering Pipeline

The VSE rendering pipeline converts the timeline state at a specific frame into an `ImBuf` (Image Buffer). This process involves resolving the strip stack, applying modifiers, and executing effect logic.

### Execution Flow
1.  **Entry Point**: `sequencer_ibuf_get` is the high-level call to retrieve a frame for preview [source/blender/editors/space_sequencer/sequencer_intern.hh:168-168]().
2.  **Context Setup**: `render_new_render_data` initializes the `RenderData` context, including dimensions, depsgraph, and preview render size [source/blender/sequencer/intern/render.cc:191-215]().
3.  **Stack Evaluation**: `seq_render_strip_stack` iterates through visible channels, compositing them based on their `blend_mode` [source/blender/sequencer/intern/render.cc:89-94]().
4.  **Strip Rendering**: For each strip, `seq_render_strip` fetches the raw media. It performs color space conversions via `ensure_ibuf_is_sequencer_space` [source/blender/sequencer/intern/render.cc:171-175]().

### Prefetch and Caching
To ensure smooth playback, Blender utilizes a background prefetch system and multiple cache layers.
-   **Prefetch Engine**: `PrefetchJob` runs in a separate thread, evaluating upcoming frames into the cache [source/blender/sequencer/intern/prefetch.cc:63-104](). It uses a secondary GPU context via `GPU_create_secondary_context` for hardware-accelerated frames [source/blender/sequencer/intern/prefetch.cc:276-279]().
-   **Cache Layers**:
    -   **Source Cache**: Stores raw frames from disk/movies [source/blender/sequencer/intern/cache/source_image_cache.cc:29-29]().
    -   **Final Image Cache**: Stores the fully composited result of the timeline [source/blender/sequencer/intern/cache/final_image_cache.cc:29-29]().
    -   **Intra-frame Cache**: Temporary storage for intermediate results during a single frame's evaluation [source/blender/sequencer/intern/render.cc:74-74]().

### Code-to-Entity Mapping: Rendering Pipeline
Title: VSE Rendering Pipeline Data Flow
```mermaid
graph LR
    subgraph "Execution_Logic"
        Entry["sequencer_ibuf_get()"]
        Stack["seq_render_strip_stack()"]
        Effect["effects_render_strip()"]
    end

    subgraph "Caching_System"
        FinalCache["final_image_cache_get()"]
        SourceCache["source_image_cache_get()"]
        Prefetch["PrefetchJob::init_depsgraph()"]
    end

    Entry --> FinalCache
    FinalCache -- "Miss" --> Stack
    Stack --> SourceCache
    Stack --> Effect
    Prefetch -- "Background_Evaluation" --> FinalCache
```
Sources: [source/blender/sequencer/intern/render.cc:89-94](), [source/blender/sequencer/intern/prefetch.cc:63-104](), [source/blender/sequencer/intern/render.cc:191-215](), [source/blender/editors/space_sequencer/sequencer_intern.hh:168-168](), [source/blender/sequencer/intern/cache/source_image_cache.cc:29-29](), [source/blender/sequencer/intern/cache/final_image_cache.cc:29-29]()

---

## Retiming System

The retiming system allows for non-linear speed changes of strips. It decouples the timeline time from the media source time by interpolating through user-defined keys.

-   **Data Structure**: Retiming is managed via `SeqRetimingKey` stored in `strip->retiming_keys` [source/blender/makesdna/DNA_sequence_types.h:509-511]().
-   **Evaluation**: The system calculates which media frame corresponds to a timeline frame. This logic is exposed to RNA for UI interaction [source/blender/makesrna/intern/rna_sequencer.cc:190-190]().
-   **Flags**: Controlled by DNA flags such as `SEQ_SHOW_RETIMING` [source/blender/makesdna/DNA_sequence_types.h:61-61]() and `SEQ_AUTO_PLAYBACK_RATE` [source/blender/makesdna/DNA_sequence_types.h:59-59]().

Sources: [source/blender/makesdna/DNA_sequence_types.h:509-511](), [source/blender/makesdna/DNA_sequence_types.h:59-61](), [source/blender/makesrna/intern/rna_sequencer.cc:190-190]()

---

## Effects Processing

Effects are specialized strips that take one or more input strips and produce a modified output image.

### Implementation
-   **Effect Info**: RNA defines effect metadata, including the number of inputs required [source/blender/makesrna/intern/rna_sequencer.cc:40-46]().
-   **Processing Modes**:
    -   **ColorMix**: Blends two inputs using modes like `STRIP_BLEND_OVERLAY` or `STRIP_BLEND_MUL` [source/blender/makesdna/DNA_sequence_types.h:175-203]().
    -   **Compositor Strip**: Forwards the rendering task to the Blender Compositor node tree [source/blender/makesdna/DNA_sequence_types.h:150-150]().
-   **Dispatcher**: `effects_render_strip` manages the execution of specific effect logic [source/blender/sequencer/intern/effects/effects.cc:100-100]().

### Sequence Rendering with Effects
| Function | Description |
| :--- | :--- |
| `effects_render_strip` | Main dispatcher for all effect rendering logic [source/blender/sequencer/intern/effects/effects.cc:100-100](). |
| `seq_render_strip_stack` | Renders the timeline stack, resolving dependencies [source/blender/sequencer/intern/render.cc:89-94](). |
| `seq_imbuf_assign_sequencer_space` | Ensures the resulting `ImBuf` has correct color space metadata for the sequencer workspace [source/blender/sequencer/intern/render.cc:103-114](). |

Sources: [source/blender/sequencer/intern/render.cc:89-94](), [source/blender/makesrna/intern/rna_sequencer.cc:40-46](), [source/blender/sequencer/intern/render.cc:103-114](), [source/blender/makesdna/DNA_sequence_types.h:175-203](), [source/blender/sequencer/intern/effects/effects.cc:100-100]()

---

## Audio Integration

Audio in the sequencer is managed via the `bSound` data-block and the Audaspace library.

-   **Sound Runtime**: `SoundRuntime` handles the `AUD_Sound` handles for playback and caching [source/blender/blenkernel/intern/sound.cc:134-148]().
-   **Waveform Rendering**: Waveforms are generated and stored in the sound runtime [source/blender/blenkernel/intern/sound.cc:145-145](). The sequencer draws these in the timeline via `seq_draw_waveforms_poll` [source/blender/editors/space_sequencer/sequencer_timeline_draw.cc:138-154]().
-   **Volume and Pitch**: DNA flags track if audio properties like volume or pitch are animated [source/blender/makesdna/DNA_sequence_types.h:69-70]().

Sources: [source/blender/blenkernel/intern/sound.cc:134-148](), [source/blender/editors/space_sequencer/sequencer_timeline_draw.cc:138-154](), [source/blender/makesdna/DNA_sequence_types.h:69-70]()

---

# Page: Sequencer UI and Timeline

# Sequencer UI and Timeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/startup/bl_ui/properties_strip.py
- scripts/startup/bl_ui/space_sequencer.py
- source/blender/editors/animation/keyframes_keylist.cc
- source/blender/editors/animation/time_scrub_ui.cc
- source/blender/editors/include/ED_time_scrub_ui.hh
- source/blender/editors/include/UI_view2d.hh
- source/blender/editors/interface/view2d/view2d.cc
- source/blender/editors/interface/view2d/view2d_draw.cc
- source/blender/editors/space_action/space_action.cc
- source/blender/editors/space_clip/clip_graph_draw.cc
- source/blender/editors/space_clip/space_clip.cc
- source/blender/editors/space_graph/space_graph.cc
- source/blender/editors/space_nla/space_nla.cc
- source/blender/editors/space_sequencer/sequencer_add.cc
- source/blender/editors/space_sequencer/sequencer_clipboard.cc
- source/blender/editors/space_sequencer/sequencer_drag_drop.cc
- source/blender/editors/space_sequencer/sequencer_edit.cc
- source/blender/editors/space_sequencer/sequencer_intern.hh
- source/blender/editors/space_sequencer/sequencer_retiming.cc
- source/blender/editors/space_sequencer/sequencer_retiming_draw.cc
- source/blender/editors/space_sequencer/sequencer_select.cc
- source/blender/editors/space_sequencer/sequencer_thumbnails.cc
- source/blender/editors/space_sequencer/sequencer_timeline_draw.cc
- source/blender/editors/space_sequencer/space_sequencer.cc
- source/blender/editors/transform/transform_convert_sequencer.cc
- source/blender/editors/transform/transform_convert_sequencer_image.cc
- source/blender/editors/transform/transform_convert_sequencer_retiming.cc
- source/blender/editors/transform/transform_gizmo_2d.cc
- source/blender/editors/transform/transform_snap_sequencer.cc
- source/blender/editors/uvedit/uvedit_draw.cc
- source/blender/makesdna/DNA_sequence_types.h
- source/blender/makesrna/intern/rna_sequencer.cc
- source/blender/makesrna/intern/rna_sequencer_api.cc
- source/blender/sequencer/SEQ_add.hh
- source/blender/sequencer/SEQ_edit.hh
- source/blender/sequencer/SEQ_iterator.hh
- source/blender/sequencer/SEQ_retiming.hh
- source/blender/sequencer/SEQ_sequencer.hh
- source/blender/sequencer/SEQ_time.hh
- source/blender/sequencer/SEQ_transform.hh
- source/blender/sequencer/SEQ_utils.hh
- source/blender/sequencer/intern/iterator.cc
- source/blender/sequencer/intern/sequencer.cc
- source/blender/sequencer/intern/strip_add.cc
- source/blender/sequencer/intern/strip_edit.cc
- source/blender/sequencer/intern/strip_retiming.cc
- source/blender/sequencer/intern/strip_time.cc
- source/blender/sequencer/intern/strip_time.hh
- source/blender/sequencer/intern/strip_transform.cc

</details>



The Video Sequence Editor (VSE) user interface is a multi-modal workspace designed for video editing, compositing, and timing. It leverages Blender's `View2D` system to provide a zoomable and pannable timeline, integrating with the broader animation editor ecosystem (Dopesheet, Graph Editor, NLA) for consistent time scrubbing, snapping, and marker management.

---

## 1. Overview of the VSE Space Editor

The VSE interface is defined as `SPACE_SEQ` and supports multiple view types:
- **`SEQUENCER`**: Timeline with strip editing.
- **`PREVIEW`**: Preview render of the current frame.
- **`SEQUENCER_PREVIEW`**: Combined timeline and preview view.

These are defined and checked in `_space_view_types` function in `scripts/startup/bl_ui/space_sequencer.py` [28-33]().

### UI Structure and Layout

The VSE UI consists of several standard Blender regions initialized in the `sequencer_create` function of `source/blender/editors/space_sequencer/space_sequencer.cc` [71-199](), where region types and `View2D` defaults are configured:

| Region Type      | Description                                                                                               | File Reference                                             |
|------------------|-----------------------------------------------------------------------------------------------------------|------------------------------------------------------------|
| **Header**       | Contains view controls like view mode, snapping toggles, and menus.                                       | [scripts/startup/bl_ui/space_sequencer.py:79-138]()       |
| **Tool Header**  | Displays active tool settings for the sequencer, e.g. select and transform tools.                         | [scripts/startup/bl_ui/space_sequencer.py:53-78]()        |
| **Timeline (Window)** | The main area where strips are drawn and `View2D` enables timeline zoom/pan.                              | [source/blender/editors/space_sequencer/space_sequencer.cc:117-152]() |
| **Channels**     | Shows channel headers on the left side (names, mute/lock status).                                        | [source/blender/editors/space_sequencer/space_sequencer.cc:105-118]()  |
| **Footer**       | Contains playback controls such as play, pause, and frame navigation buttons.                            | [scripts/startup/bl_ui/space_sequencer.py:140-148]()       |
| **Scrubbing**    | Special region for time scrubbing UI.                                                                    | [source/blender/editors/space_sequencer/space_sequencer.cc:116-121]() |

The timeline and channels regions use `View2D` for zoom and pan, and vertical synchronization (`V2D_VIEWSYNC_AREA_VERTICAL`) keeps these aligned horizontally [source/blender/editors/space_sequencer/space_sequencer.cc:143]().

---

### Data Flow for Preview Rendering

The preview region draws overlays and controls based on user settings, including gizmos, metadata, and compositing overlays. Key UI panels involved are `SEQUENCER_PT_preview_overlay` and `SEQUENCER_PT_gizmo_display` in `scripts/startup/bl_ui/space_sequencer.py` [177-220]().

```mermaid
graph TD
    UI_Layer["UI Layer (space_sequencer.py)"]
    Header_Draw["SEQUENCER_HT_header.draw()"]
    Tool_Helper["bl_ui.space_toolsystem_common.ToolSelectPanelHelper"]
    Preview_Overlay["SEQUENCER_PT_preview_overlay.draw()"]
    Gizmo_Display["SEQUENCER_PT_gizmo_display.draw()"]
    Space_Data["RNA: SpaceSequencer (st)"]

    UI_Layer --> Header_Draw
    Header_Draw --> Space_Data
    UI_Layer --> Tool_Helper
    UI_Layer --> Preview_Overlay
    UI_Layer --> Gizmo_Display
```

**Description**: The UI Layer calls header drawing and tool helper classes that use the SpaceSequencer RNA data to reflect the current view mode and overlay options. The preview overlay panel draws additional metadata over the video preview.

Sources: [scripts/startup/bl_ui/space_sequencer.py:28-148,177-220](), [source/blender/editors/space_sequencer/space_sequencer.cc:59-154]()

---

## 2. Timeline Drawing and View2D

The timeline editor uses horizontal coordinates for time frames and vertical coordinates for sequence channels (layers), coordinated through the `View2D` system.

### View2D Coordinate Mapping

- **Horizontal axis** corresponds to frame indices.
- **Vertical axis** corresponds to channel numbers.
- Synchronization and limits are set during sequencer area creation to ensure smooth scrolling and zooming [source/blender/editors/space_sequencer/space_sequencer.cc:170-190]().

### Drawing Timeline Elements

The main drawing entry point is `draw_timeline_seq` which is responsible for composite drawing of timeline components [source/blender/editors/space_sequencer/sequencer_timeline_draw.cc:93-210](), [source/blender/editors/space_sequencer/sequencer_view.cc:117-153]().

Key drawing components:

- **Grid & Rulers**: Based on `View2D`, the grid uses prime factor based stepping (factors 2,3,5) for adaptive line spacing, implemented inside `view2d_draw.cc` [50-201]().
- **Playhead**: The playhead cursor is drawn with label boxes showing frame/time [animation/time_scrub_ui.cc:121-166]() using GPU immediate mode.
- **Background**: `sequencer_draw_background` draws the sequencer background, adapting for preview and timelines.
- **Borders Overlay**: Safety borders are drawn via `sequencer_draw_borders_overlay`.
- **Grease Pencil Overlay**: Draws annotations on timeline/preview [sequencer_preview_draw.cc:191-201]().
- **Strips**: `draw_strips` renders each strip considering type (`StripType`), transformations, and flags. It uses the `StripDrawContext` to calculate strip geometry and draw overlays [DNA_sequence_types.h:40-85](), [sequencer_timeline_draw.cc:200-216]().
- **Thumbnails**: `draw_strip_thumbnails` fetches image buffers via `sequencer_ibuf_get` and uses GPU batches (`SeqQuadsBatch`) for efficient rendering [sequencer_thumbnails.cc:177-179](), [sequencer_preview_draw.cc:117-162]().
- **Retiming Overlay**: If retiming is enabled on a strip (flag `SEQ_SHOW_RETIMING`), drawing keys and curves is performed by `draw_retiming_overlay` [sequencer_retiming_draw.cc].

```mermaid
graph TD
    WindowRegion[ARegion (RGN_TYPE_WINDOW)]
    View2D[v2d View2D System]
    SceneData[Scene & Editing Data]
    DrawTimeline[draw_timeline_seq(C, region)]
    DrawGrid[ui::view2d_draw_grid_lines()]
    DrawRulers[ui::view2d_draw_rulers()]
    DrawBackground[sequencer_draw_background()]
    DrawBorders[sequencer_draw_borders_overlay()]
    DrawGPencil[sequencer_draw_gpencil_overlay()]
    DrawStrips[draw_strips(...)]
    DrawThumbnails[draw_strip_thumbnails(...)]
    DrawRetiming[draw_retiming_overlay(...)]
    DrawPlayhead[ED_time_scrub_draw_playhead()]

    WindowRegion --> DrawTimeline
    DrawTimeline --> View2D
    DrawTimeline --> SceneData
    DrawTimeline --> DrawGrid
    DrawTimeline --> DrawRulers
    DrawTimeline --> DrawBackground
    DrawTimeline --> DrawBorders
    DrawTimeline --> DrawGPencil
    DrawTimeline --> DrawStrips
    DrawStrips --> DrawThumbnails
    DrawStrips --> DrawRetiming
    DrawTimeline --> DrawPlayhead
```

**Description**: The timeline draw function utilizes View2D coordinates for rendering grids and rulers, renders backgrounds and overlays, draws strips and thumbnails, and displays retiming information if available. Playhead rendering is handled separately but drawn as part of the timeline update.

Sources:  
[source/blender/editors/interface/view2d/view2d_draw.cc:50-201](),  
[source/blender/editors/space_sequencer/space_sequencer.cc:117-152](),  
[source/blender/editors/animation/time_scrub_ui.cc:121-166](),  
[source/blender/editors/space_sequencer/sequencer_timeline_draw.cc:93-210](),  
[source/blender/makesdna/DNA_sequence_types.h:40-85](),  
[source/blender/editors/space_sequencer/sequencer_preview_draw.cc:117-162](),  
[source/blender/editors/space_sequencer/sequencer_thumbnails.cc:177-179](),  
[source/blender/editors/space_sequencer/sequencer_retiming_draw.cc]()

---

## 3. Animation Editors Integration

The VSE timeline and animation editors (Dopesheet, Graph Editor, NLA) share foundational UI and data filtering infrastructure to ensure consistent animation editing experience.

### Shared UI Components and Filtering

- Filtering UI panels such as `DopesheetFilterPopoverBase` handle options across editors, allowing filtering by selection, visibility, and data types [scripts/startup/bl_ui/space_dopesheet.py:53-169]().

| Editor          | Role                   | Space Type | Sub-mode/Context      |
|-----------------|------------------------|------------|----------------------|
| Dopesheet       | Keyframe management    | `SPACE_ACTION` | `SACTCONT_DOPESHEET` |
| Action Editor   | Single action editing  | `SPACE_ACTION` | `SACTCONT_ACTION`    |
| Timeline        | Scene playback         | `SPACE_ACTION` | `SACTCONT_TIMELINE`  |
| Graph Editor    | F-Curve editing        | `SPACE_GRAPH` | `SIPO_MODE_ANIMATION`|
| NLA Editor      | Non-Linear Animation   | `SPACE_NLA`   | N/A                  |

### VSE-Specific Animation Data Handling

The VSE supports animation of strip properties:
- `sequencer_fcurves_targets_color_strip` function identifies FCurves targeting strip color properties for animation [source/blender/editors/space_sequencer/sequencer_edit.cc:136-147]().
- `has_playback_animation` checks if the scene contains playback-affecting animation on strips [source/blender/editors/space_sequencer/sequencer_edit.cc:149-165]().

```mermaid
graph TD
    AnimEditors["Animation Editors"]
    Dopesheet["Dopesheet"]
    GraphEditor["Graph Editor"]
    NLAEditor["NLA Editor"]
    VSE["Video Sequence Editor (VSE)"]

    FilterBase["DopesheetFilterPopoverBase (UI Filter Panels)"]
    FCurveTarget["sequencer_fcurves_targets_color_strip()"]
    PlaybackAnim["has_playback_animation()"]

    AnimEditors --> Dopesheet
    AnimEditors --> GraphEditor
    AnimEditors --> NLAEditor
    AnimEditors --> VSE

    Dopesheet --> FilterBase
    GraphEditor --> FilterBase
    NLAEditor --> FilterBase
    VSE --> FilterBase

    VSE --> FCurveTarget
    VSE --> PlaybackAnim
```

**Description**: Animation editors share filtering UI bases, but the VSE contains sequencer-specific animation checks and domain logic to control playback and animation of strip properties.

Sources:  
[scripts/startup/bl_ui/space_dopesheet.py:30-45,53-169,98-148](),  
[source/blender/editors/space_action/space_action.cc:59-90](),  
[source/blender/editors/space_sequencer/sequencer_edit.cc:136-147,149-165]()

---

## 4. Time Scrubbing and Playhead Control

Time scrubbing provides interactive frame navigation by dragging the timeline ruler or designated scrubbing areas, with snapping and feedback.

### Playhead Drawing and Dimensions

- The playhead is drawn using GPU immediate mode with a popup label showing the current frame or timecode.
- `get_playhead_dimensions` calculates frame label size related to UI scale and frame string length [source/blender/editors/animation/time_scrub_ui.cc:98-140]().
- The `get_current_time_str` supports different display formats (frames, seconds, etc.) based on user preferences [animation/time_scrub_ui.cc:68-83]().
- The scrubbing background area is rendered via `draw_background` [animation/time_scrub_ui.cc:52-66]().
- VSE scrubbing area draws using `sequencer_scrubbing_region_draw` [source/blender/editors/space_sequencer/sequencer_timeline_draw.cc:140-160]().

### Playback UI Controls

Playback controls in the VSE footer reuse the common time playback controls defined in `scripts/startup/bl_ui/space_time.py:40-137`(), with toggles for automatic keyframe insertion and snap-to-keyframe during playback and scrubbing.

### Snapping During Scrubbing

- The operator poll function `change_frame_poll` [source/blender/editors/animation/anim_ops.cc:113-152]() enables frame change operations only in valid contexts.
- To snap the frame during scrubbing, `ensure_change_frame_keylist` populates an `AnimKeylist` with keyframes and retiming keys relevant to the current scene, including visualization of retiming data from the sequencer strip [anim_ops.cc:163-242]() and `sequencer_strip_to_keylist` [anim_ops.cc:182-183]().
- `get_snap_threshold` computes the snap sensitivity in screen space [anim_ops.cc:154-160]().

Sources:  
[source/blender/editors/animation/time_scrub_ui.cc:39-192](),  
[scripts/startup/bl_ui/space_time.py:40-137](),  
[source/blender/editors/space_sequencer/sequencer_timeline_draw.cc:140-160](),  
[source/blender/editors/animation/anim_ops.cc:113-152,154-160,163-242](),  
[source/blender/editors/animation/anim_ops.cc:182-183]()

---

## 5. Markers System

Markers are time-based metadata used to define significant frames or events, manageable in the VSE timeline and shared with other animation editors.

### Marker Operations and UI

Markers are managed through a generic set of operators and menus primarily from the `scripts/startup/bl_ui/space_time.py` module [168-210]():

- `marker.add`: Adds a new marker at the current frame.
- `marker.delete`: Removes selected markers.
- `marker.move`: Enables interactive translation of markers in time.
- `marker.camera_bind`: Binds the active camera to a marker for easy scene switching.

In the VSE, marker visibility is controlled by `show_markers` flag in `SpaceSeq` [scripts/startup/bl_ui/space_sequencer.py:163-164]().

```mermaid
graph LR
    subgraph DNA_RNA_Data
        TM[TimeMarker (Scene Data)]
    end

    subgraph Operators
        AddOp[marker.add]
        JumpOp[screen.marker_jump]
        MoveOp[marker.move]
    end

    subgraph Menus
        BaseMenu[TIME_MT_marker (Generic)]
        SeqMenu[SEQUENCER_MT_marker]
    end

    TM --> AddOp
    AddOp --> BaseMenu
    JumpOp --> BaseMenu
    MoveOp --> BaseMenu
    BaseMenu --> SeqMenu
```

**Description**: Marker data resides in the Scene's `markers` list; operators act on these markers, and menus present UI controls. The VSE provides dedicated marker menus to integrate marker management in timeline editing flows.

Sources:  
[scripts/startup/bl_ui/space_time.py:168-210](),  
[scripts/startup/bl_ui/space_sequencer.py:150-172,163-164]()

---

## 6. Selection and Editing Operators

VSE strip selection and editing share common utilities and mechanisms with other Blender editors, interacting closely with data-blocks and the Outliner.

### Strip Selection

- Selection is managed in `sequencer_select.cc` with utilities such as `strip_under_mouse_get` which maps mouse coordinates (via `View2D`) to strips under the cursor [source/blender/editors/space_sequencer/sequencer_select.cc:96-114]().
- `deselect_all_strips` clears the selection flags on all strips [sequencer_select.cc:78-94]().
- Flags such as `SEQ_SELECT`, `SEQ_LEFTSEL`, and `SEQ_RIGHTSEL` indicate selection status of strips and their handles [DNA_sequence_types.h:41-43]().
- Mouse-based selection of strip sides uses helper functions like `select_active_side` and `select_active_side_range` [sequencer_select.cc:172-232]().

### Data-block Management via UI Templates

- The UI provides templates such as `template_ID` allowing browsing and manipulation of linked data-blocks such as Scenes, Actions, and Clips [interface_template_id.cc:61-72]().
- The ID search callback filters data-blocks for selection [interface_template_id.cc:159-186]().
- The Outliner also integrates tight coupling with sequencer strips via the `tree_element_seq.hh` framework, enabling display and selection [outliner_draw.cc:83-91]().

### Drag and Drop System

- Drag-and-drop in the Outliner supports inserting items into the Sequencer, with the closest insertion point calculated based on mouse position relative to tree element Y-coordinates [outliner_dragdrop.cc:115-179]().
- The sequencer drag drop poll function `sequencer_drag_drop_poll` confirms valid drop targets [source/blender/editors/space_sequencer/sequencer_drag_drop.cc:100-109]().

```mermaid
classDiagram
    direction TB
    class SpaceSeq {
        +View2D v2d
        +int view_type
        +Editing *ed
    }
    class TreeElement {
        +float ys
        +TreeStoreElem store_elem
    }
    class View2D {
        +rctf tot
        +rctf cur
    }
    class Strip {
        +eStripFlag flag
        +int channel
    }
    class Editing {
        +ListBaseT~Strip~ seqbase
    }
    class OutlinerDragDrop {
        +outliner_drop_insert_find()
    }
    class SequencerDragDrop {
        +sequencer_drag_drop_poll()
    }

    SpaceSeq --> View2D : "manages timeline view"
    OutlinerDragDrop ..> TreeElement : "finds drop target"
    SpaceSeq --> Editing : "holds edits and seqbase"
    Editing --> Strip : "seqbase list"
    SequencerDragDrop --> SpaceSeq : "polls drop validity"
```

**Description**: The SpaceSeq space manages timeline and editing data, interacting with the Editing/Strip lists. The Outliner provides drag-drop support leveraging TreeElement data. Drag-drop polling ensures valid interactions between UI components.

Sources:  
[source/blender/editors/interface/templates/interface_template_id.cc:50-241](),  
[source/blender/editors/space_outliner/outliner_dragdrop.cc:115-179](),  
[source/blender/editors/space_outliner/outliner_draw.cc:83-91](),  
[source/blender/editors/space_sequencer/sequencer_select.cc:78-114,172-232](),  
[source/blender/makesdna/DNA_sequence_types.h:41-43](),  
[source/blender/editors/space_sequencer/sequencer_drag_drop.cc:100-109]()

---

# Summary

The Sequencer UI and timeline systems are tightly integrated with Blender's multi-editor animation framework. The VSE space editor uses a multi-region layout leveraging `View2D` for zooming and panning across time and channels. Timeline drawing coordinates the rendering of grid backgrounds, strips, thumbnails, and retiming overlays with performant GPU batches.

The VSE shares animation filtering and time scrubbing infrastructure with other editors, while also managing unique strip data and retiming. Marker systems integrate tightly for annotation and playback cues. Selection and data-block management leverage shared UI components and Outliner interactions, supporting drag-and-drop workflows for intuitive editing.

This architecture promotes a consistent user experience across Blender's animation and video editing tools while accommodating VSE-specific features like strip retiming, preview overlays, and multi-channel timeline management.

# References

- `source/blender/editors/space_sequencer/space_sequencer.cc` [59-199]()
- `source/blender/editors/space_sequencer/sequencer_edit.cc` [90-180]()
- `source/blender/editors/space_sequencer/sequencer_timeline_draw.cc` [1-216]()
- `source/blender/editors/space_sequencer/sequencer_select.cc` [60-231]()
- `source/blender/editors/space_sequencer/sequencer_drag_drop.cc` [90-110]()
- `source/blender/editors/space_sequencer/sequencer_thumbnails.cc` [170-180]()
- `source/blender/editors/animation/time_scrub_ui.cc` [30-192]()
- `scripts/startup/bl_ui/space_sequencer.py` [1-220]()
- `scripts/startup/bl_ui/space_dopesheet.py` [30-150]()
- `scripts/startup/bl_ui/space_time.py` [150-210]()
- `source/blender/editors/interface/templates/interface_template_id.cc` [50-240]()
- `source/blender/editors/space_outliner/outliner_dragdrop.cc` [100-180]()
- `source/blender/editors/space_outliner/outliner_draw.cc` [80-100]()
- `source/blender/makesdna/DNA_sequence_types.h` [40-90]()

---

# Page: Color Management and Image Buffer

# Color Management and Image Buffer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- release/datafiles/colormanagement/config.ocio
- release/datafiles/colormanagement/icc/srgb_rec709_display.icc
- release/datafiles/colormanagement/luts/AgX_Rec2100-HLG_p3_lim.cube
- scripts/startup/bl_ui/properties_output.py
- source/blender/gpu/intern/gpu_viewport.cc
- source/blender/imbuf/IMB_colormanagement.hh
- source/blender/imbuf/intern/colormanagement.cc
- source/blender/imbuf/movie/intern/movie_write.cc
- source/blender/imbuf/movie/intern/movie_write.hh
- source/blender/imbuf/movie/intern/movie_write_audio.cc
- source/blender/imbuf/opencolorio/CMakeLists.txt
- source/blender/imbuf/opencolorio/OCIO_colorspace.hh
- source/blender/imbuf/opencolorio/OCIO_config.hh
- source/blender/imbuf/opencolorio/OCIO_display.hh
- source/blender/imbuf/opencolorio/OCIO_gpu_shader_binder.hh
- source/blender/imbuf/opencolorio/OCIO_role_names.hh
- source/blender/imbuf/opencolorio/OCIO_view.hh
- source/blender/imbuf/opencolorio/intern/gpu_shader_binder.cc
- source/blender/imbuf/opencolorio/intern/gpu_shader_binder_internal.hh
- source/blender/imbuf/opencolorio/intern/libocio/libocio_colorspace.cc
- source/blender/imbuf/opencolorio/intern/libocio/libocio_colorspace.hh
- source/blender/imbuf/opencolorio/intern/libocio/libocio_config.cc
- source/blender/imbuf/opencolorio/intern/libocio/libocio_config.hh
- source/blender/imbuf/opencolorio/intern/libocio/libocio_display.cc
- source/blender/imbuf/opencolorio/intern/libocio/libocio_display.hh
- source/blender/imbuf/opencolorio/intern/libocio/libocio_display_processor.cc
- source/blender/imbuf/opencolorio/intern/libocio/libocio_gpu_shader_binder.cc
- source/blender/imbuf/opencolorio/intern/libocio/libocio_view.hh
- source/blender/imbuf/opencolorio/shaders/gpu_shader_display_transform_fallback_lib.glsl
- source/blender/imbuf/opencolorio/shaders/gpu_shader_display_transform_frag.glsl
- source/blender/imbuf/opencolorio/shaders/gpu_shader_display_transform_lib.glsl
- source/blender/imbuf/tests/IMB_colormanagement_test.cc
- source/blender/windowmanager/intern/wm_files.cc
- tests/files/sequence_editing/video_output/video_output_hlg_12bit_agx_mov.blend
- tests/files/sequence_editing/video_output/video_output_pq_12bit_agx_mov.blend

</details>



This section covers Blender's systems for processing color data and managing image/video buffers. The architecture is split between the **OpenColorIO (OCIO)** integration for color space transformations and the **ImBuf** system for in-memory image representation and media I/O.

## Overview

Blender utilizes a linear color pipeline where most internal calculations (rendering, compositing, mixing) occur in a scene-linear color space. The color management system ensures that data from various sources (images, videos, colors) is correctly transformed into this linear space and subsequently transformed for display or file output.

The **ImBuf (Image Buffer)** system serves as the primary data structure for pixel data in RAM, handling both static images and video frames. It integrates with **FFmpeg** for movie file I/O and provides the infrastructure for proxy generation to improve performance in the Sequencer and Movie Clip Editor.

### Color Management and Image Buffer Data Flow

The following diagram illustrates how color management settings and image buffers interact during a typical render-to-display or file-output cycle.

```mermaid
graph TD
    subgraph "ColorManagement_OCIO"
        Config["ocio::Config"]
        Processor["ColormanageProcessor"]
        ViewSettings["ColorManagedViewSettings"]
    end

    subgraph "ImageBufferSystem_ImBuf"
        IBuf["ImBuf (struct)"]
        DisplayBuf["GPU Texture (Cache)"]
        FFmpegIO["FFmpeg (movie_write.cc)"]
    end

    IBuf -->|Input Transform| Processor
    Processor -->|Scene Linear Data| IBuf
    IBuf -->|Display Transform| Processor
    Processor -->|View/Look Applied| DisplayBuf
    IBuf -->|Encoding| FFmpegIO
    ViewSettings --> Processor
    Config --> Processor
```
Sources: [source/blender/imbuf/intern/colormanagement.cc:152-209](), [source/blender/imbuf/IMB_colormanagement.hh:47-63](), [source/blender/imbuf/movie/intern/movie_write.cc:57-90]()

## OpenColorIO and Color Spaces

Blender uses the **OpenColorIO (OCIO)** library to handle all color space conversions. This includes transforming textures from sRGB or non-color data to scene-linear, applying "Looks," and performing the final display transform (e.g., Filmic or AgX) for the user's monitor.

### Key Components
*   **Global Config**: Blender maintains a global OCIO configuration, typically loaded from `config.ocio` [source/blender/imbuf/IMB_colormanagement.hh:19-19](). The `IMB_colormanagement_get_config()` function provides access to this configuration [source/blender/imbuf/IMB_colormanagement.hh:80-80](). The active configuration is stored in `g_config_active` [source/blender/imbuf/intern/colormanagement.cc:119-123]().
*   **Processors**: The system creates `ocio::CPUProcessor` for software-based pixel manipulation [source/blender/imbuf/intern/colormanagement.cc:140-144]() and uses GLSL shaders for high-performance GPU-based display transforms [source/blender/imbuf/opencolorio/intern/libocio/libocio_display_processor.cc:1-1](). The `ColormanageProcessor` class encapsulates these transformations [source/blender/imbuf/IMB_colormanagement.hh:27-27]().
*   **Roles**: Standardized color spaces are assigned to roles such as `OCIO_ROLE_DATA`, `OCIO_ROLE_SCENE_LINEAR`, and `OCIO_ROLE_COLOR_PICKING` [source/blender/imbuf/intern/colormanagement.cc:147-155](). These roles are exposed via `IMB_colormanagement_role_colorspace_name_get()` [source/blender/imbuf/IMB_colormanagement.hh:130-130]().
*   **Built-in Fallbacks**: Blender can detect if a color space is scene-linear or sRGB by testing it against known identity transforms [source/blender/imbuf/opencolorio/intern/libocio/libocio_colorspace.cc:176-181](), [source/blender/imbuf/opencolorio/intern/libocio/libocio_colorspace.cc:183-188]().
*   **CICP Support**: For video and HDR workflows, Blender supports CICP (Coding-Independent Code Points) for describing color spaces [source/blender/imbuf/IMB_colormanagement.hh:161-167]().

For details, see [OpenColorIO and Color Spaces](#15.1).

## Image Buffer and Media I/O

The `ImBuf` struct is the fundamental unit of image data in Blender. It supports various pixel formats, including `byte_buffer` (RGBA8) and `float_buffer` (RGBA32), and manages GPU texture synchronization via the `ImBufGPU` structure [source/blender/imbuf/IMB_imbuf_types.hh:136-161]() within the `ImageRuntime` [source/blender/blenkernel/BKE_image.hh:67-96]().

### Media I/O and FFmpeg
Blender relies on **FFmpeg** for reading and writing movie files. The `movie_read.cc` and `movie_write.cc` [source/blender/imbuf/movie/intern/movie_write.cc:10-10]() logic encapsulates the complexities of stream management and codec selection.

*   **Reading**: The `MovieReader` structure maintains the FFmpeg context (`pFormatCtx`, `pCodecCtx`) for frame-by-frame access.
*   **Writing**: The system handles container-specific extensions (e.g., `.mp4`, `.mov`, `.mkv`) [source/blender/imbuf/movie/intern/movie_write.cc:94-155]() and supports HDR metadata injection during the encoding process [source/blender/imbuf/movie/intern/movie_write.cc:161-213]().
*   **Metadata**: Image and movie metadata (EXIF, FFmpeg tags) is managed via the `IMB_metadata` API [source/blender/imbuf/IMB_imbuf_types.hh:246-246]().

### Code Entity Map: ImBuf and Media
This diagram bridges high-level I/O concepts to the specific code structures and functions.

```mermaid
graph LR
    subgraph "Core Data Structures"
        IBuf["ImBuf (struct)"]
        ImageID["Image (ID struct)"]
        MovieReader["MovieReader (struct)"]
        ImBufGPU["ImBufGPU (struct)"]
        ImageRuntime["bke::ImageRuntime (struct)"]
        MovieWriter["MovieWriter (struct)"]
    end

    subgraph "I/O Implementations"
        MovieWriteCC["movie_write.cc"]
        MovieReadCC["movie_read.cc"]
        BKEImageCC["image.cc"]
        IMBImbufHH["IMB_imbuf.hh"]
    end

    subgraph "Key Functions"
        MOV_open_file["MOV_open_file()"]
        BKE_image_free_buffers["BKE_image_free_buffers()"]
        probe_video_colorspace["probe_video_colorspace()"]
        add_hdr_mastering_display_metadata["add_hdr_mastering_display_metadata()"]
        IMB_allocImBuf["IMB_allocImBuf()"]
        IMB_load_image_from_filepath["IMB_load_image_from_filepath()"]
        IMB_save_image["IMB_save_image()"]
        IMB_ensure_host_buffer["IMB_ensure_host_buffer()"]
    end

    ImageID -- "contains" --> ImageRuntime
    ImageRuntime -- "manages cache of" --> IBuf
    IBuf -- "contains" --> ImBufGPU
    IBuf -- "allocated by" --> IMB_allocImBuf[source/blender/imbuf/IMB_imbuf.hh:130-130]()
    ImageID -- "acquires" --> BKE_image_acquire_ibuf[source/blender/blenkernel/BKE_image.hh:197-197]()
    MovieReadCC -- "uses" --> MOV_open_file
    MovieReadCC -- "determines" --> probe_video_colorspace
    MovieWriteCC -- "uses" --> MovieWriter
    MovieWriter -- "writes metadata" --> add_hdr_mastering_display_metadata[source/blender/imbuf/movie/intern/movie_write.cc:161-161]()
    BKEImageCC -- "frees" --> BKE_image_free_buffers
    IMBImbufHH -- "loads" --> IMB_load_image_from_filepath[source/blender/imbuf/IMB_imbuf.hh:63-63]()
    IMBImbufHH -- "saves" --> IMB_save_image[source/blender/imbuf/IMB_imbuf.hh:70-70]()
    IMBImbufHH -- "syncs GPU" --> IMB_ensure_host_buffer[source/blender/imbuf/IMB_imbuf.hh:167-167]()
```
Sources: [source/blender/imbuf/movie/intern/movie_read.cc:142-177](), [source/blender/imbuf/movie/intern/movie_write.cc:161-213](), [source/blender/blenkernel/intern/image.cc:190-218](), [source/blender/blenkernel/BKE_image.hh:108-108](), [source/blender/imbuf/IMB_imbuf_types.hh:136-161](), [source/blender/blenkernel/BKE_image.hh:67-96](), [source/blender/imbuf/IMB_imbuf.hh:130-130](), [source/blender/imbuf/IMB_imbuf.hh:63-63](), [source/blender/imbuf/IMB_imbuf.hh:70-70](), [source/blender/imbuf/IMB_imbuf.hh:167-167](), [source/blender/imbuf/movie/intern/movie_write.hh:48-90]()

For details, see [Image Buffer and Media I/O](#15.2).

## Pipeline Integration

Color management and image buffers are integrated across multiple subsystems:

*   **View3D Navigation**: The NDOF (3D Mouse) system uses viewport information to calculate pan speeds and leveling, which affects how images are perceived during navigation.
*   **UI Integration**: The `SpaceImage` editor manages zoom and aspect ratios for displaying `ImBuf` data, with runtime state stored in `ImageRuntime` [source/blender/blenkernel/BKE_image.hh:72-73]().
*   **Render Result**: Render slots in the `Image` ID type store `RenderResult` pointers, which contain the actual pixel data generated by engines like Cycles or EEVEE. The `RenderResult` itself contains `ImBuf` instances for each render pass.
*   **Partial Updates**: To optimize GPU performance, the system tracks "dirty" regions of an image for partial texture updates using `imbuf::partial_update::Tracker` [source/blender/imbuf/IMB_imbuf_types.hh:231-232]().

Sources: [source/blender/editors/space_view3d/view3d_navigate_view_ndof.cc:78-87](), [source/blender/blenkernel/BKE_image.hh:72-73](), [source/blender/blenkernel/intern/image.cc:168-170](), [source/blender/render/intern/render_result.cc:198-206](), [source/blender/imbuf/IMB_imbuf_types.hh:231-232]()

---

# Page: OpenColorIO and Color Spaces

# OpenColorIO and Color Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- intern/cycles/blender/image.cpp
- intern/cycles/blender/image.h
- intern/cycles/scene/CMakeLists.txt
- intern/cycles/scene/image_loader.h
- intern/cycles/scene/image_oiio.cpp
- intern/cycles/scene/image_oiio.h
- intern/cycles/scene/image_sky.cpp
- intern/cycles/scene/image_sky.h
- intern/cycles/scene/image_vdb.cpp
- intern/cycles/scene/image_vdb.h
- intern/cycles/test/CMakeLists.txt
- intern/cycles/test/util_cache_limiter_test.cpp
- intern/cycles/test/util_colorspace_test.cpp
- intern/cycles/test/util_simd_test.cpp
- intern/cycles/util/CMakeLists.txt
- intern/cycles/util/cache_limiter.h
- intern/cycles/util/colorspace.cpp
- intern/cycles/util/colorspace.h
- intern/cycles/util/debug.cpp
- intern/cycles/util/debug.h
- intern/cycles/util/image_maketx.cpp
- intern/cycles/util/image_metadata.cpp
- intern/cycles/util/image_metadata.h
- release/datafiles/colormanagement/config.ocio
- release/datafiles/colormanagement/icc/srgb_rec709_display.icc
- release/datafiles/colormanagement/luts/AgX_Rec2100-HLG_p3_lim.cube
- scripts/addons_core/bl_pkg/tests/test_blender_asset_auth.py
- scripts/startup/bl_ui/properties_output.py
- source/blender/blenloader/intern/readfile_tempload.cc
- source/blender/draw/engines/overlay/shaders/overlay_gsplat.bsl.hh
- source/blender/gpu/intern/gpu_viewport.cc
- source/blender/imbuf/IMB_colormanagement.hh
- source/blender/imbuf/IMB_imbuf_enums.h
- source/blender/imbuf/intern/colormanagement.cc
- source/blender/imbuf/movie/intern/movie_write.cc
- source/blender/imbuf/movie/intern/movie_write.hh
- source/blender/imbuf/movie/intern/movie_write_audio.cc
- source/blender/imbuf/opencolorio/CMakeLists.txt
- source/blender/imbuf/opencolorio/OCIO_colorspace.hh
- source/blender/imbuf/opencolorio/OCIO_config.hh
- source/blender/imbuf/opencolorio/OCIO_display.hh
- source/blender/imbuf/opencolorio/OCIO_gpu_shader_binder.hh
- source/blender/imbuf/opencolorio/OCIO_matrix.hh
- source/blender/imbuf/opencolorio/OCIO_role_names.hh
- source/blender/imbuf/opencolorio/OCIO_view.hh
- source/blender/imbuf/opencolorio/intern/gpu_shader_binder.cc
- source/blender/imbuf/opencolorio/intern/gpu_shader_binder_internal.hh
- source/blender/imbuf/opencolorio/intern/libocio/libocio_colorspace.cc
- source/blender/imbuf/opencolorio/intern/libocio/libocio_colorspace.hh
- source/blender/imbuf/opencolorio/intern/libocio/libocio_config.cc
- source/blender/imbuf/opencolorio/intern/libocio/libocio_config.hh
- source/blender/imbuf/opencolorio/intern/libocio/libocio_display.cc
- source/blender/imbuf/opencolorio/intern/libocio/libocio_display.hh
- source/blender/imbuf/opencolorio/intern/libocio/libocio_display_processor.cc
- source/blender/imbuf/opencolorio/intern/libocio/libocio_gpu_shader_binder.cc
- source/blender/imbuf/opencolorio/intern/libocio/libocio_view.hh
- source/blender/imbuf/opencolorio/shaders/gpu_shader_display_transform_fallback_lib.glsl
- source/blender/imbuf/opencolorio/shaders/gpu_shader_display_transform_frag.glsl
- source/blender/imbuf/opencolorio/shaders/gpu_shader_display_transform_lib.glsl
- source/blender/imbuf/tests/IMB_colormanagement_test.cc
- source/blender/windowmanager/intern/wm_files.cc
- tests/files/render/image_data_types/cycles_renders/image_cmyk_jpeg.png
- tests/files/render/image_data_types/eevee_renders/image_cmyk_jpeg.png
- tests/files/render/image_data_types/image_cmyk_jpeg.blend
- tests/files/render/image_data_types/textures/image_cmyk_jpeg.jpg
- tests/files/render/image_data_types/workbench_renders/image_cmyk_jpeg.png
- tests/files/sequence_editing/video_output/video_output_hlg_12bit_agx_mov.blend
- tests/files/sequence_editing/video_output/video_output_pq_12bit_agx_mov.blend

</details>



This page documents Blender's color management architecture, centered around the integration of **OpenColorIO (OCIO)**. It covers the transformation pipeline between color spaces, the implementation of display and view transforms, GPU-accelerated color processing, and the fallback mechanisms used when OCIO is unavailable or unconfigured.

## Architecture Overview

Blender uses OpenColorIO as its primary engine for color space conversions and display transformations. The system is designed to handle high-dynamic-range (HDR) data throughout the pipeline, converting from various input spaces (textures, video) to an internal **Scene Linear** reference space, and finally to a **Display Space** for the user interface and viewport.

### Core Components
- **OCIO Config Management**: Handles loading `config.ocio` files and managing global state. The configuration is stored in a `std::unique_ptr<ocio::Config>` and accessed via `g_config()` [source/blender/imbuf/intern/colormanagement.cc:92-96]().
- **Processors**: Abstract entities that encapsulate a specific transform. They exist as `CPUProcessor` for software pixel processing [source/blender/imbuf/IMB_colormanagement.hh:36]() and `GPUDisplayShader` for real-time viewport drawing.
- **Fallback Path**: A hardcoded color management implementation used if no OCIO config is found, typically defaulting to sRGB/Rec.709 [source/blender/imbuf/opencolorio/intern/fallback/fallback_config.cc:31-35]().

Sources: [source/blender/imbuf/intern/colormanagement.cc:92-96](), [source/blender/imbuf/IMB_colormanagement.hh:36](), [source/blender/imbuf/opencolorio/intern/fallback/fallback_config.cc:31-35]()

## Data Flow and Transformation Pipeline

The transformation pipeline follows a sequence to ensure color accuracy across different devices and file formats. Input buffers are transformed into a reference space (typically Scene Linear) before applying "Looks" and finally transforming to the display device's color space.

### Transformation Sequence Diagram
The following diagram illustrates the path from an input image buffer (`ImBuf`) to the final display output.

Title: Color Management Data Flow
```mermaid
graph TD
    subgraph "Input_Space"
        A["ImBuf (Byte/Float)"] -- "Source Color Space" --> B["ColormanageProcessor"]
    end

    subgraph "Reference_Space"
        B -- "OCIO_to_scene_linear" --> C["Scene Linear (Working Space)"]
        C -- "OCIO_Look" --> D["Look-Modified Linear"]
    end

    subgraph "Display_Space"
        D -- "OCIO_to_display" --> E["Display Space (sRGB/P3/HDR)"]
        E -- "CurveMapping" --> F["Final Output"]
    end

    style C stroke-width:4px
```
Sources: [source/blender/imbuf/intern/colormanagement.cc:2308-2325](), [source/blender/imbuf/opencolorio/shaders/gpu_shader_display_transform_frag.glsl:150-176]()

## OpenColorIO Integration (libocio)

The `blender::ocio` namespace wraps the OpenColorIO SDK to provide a Blender-friendly API. This layer manages the conversion of OCIO data types into Blender's internal representation.

### Key Classes and Roles
| Class | File | Role |
| :--- | :--- | :--- |
| `LibOCIOConfig` | [source/blender/imbuf/opencolorio/intern/libocio/libocio_config.cc:52-69]() | Manages the OCIO `ConstConfigRcPtr`, initializes color spaces, looks, and displays. |
| `LibOCIOColorSpace` | [source/blender/imbuf/opencolorio/intern/libocio/libocio_colorspace.cc:22-114]() | Represents an OCIO color space, handling metadata like "interop IDs" for cross-config compatibility [source/blender/imbuf/opencolorio/intern/libocio/libocio_colorspace.cc:33-100](). |
| `LibOCIODisplay` | [source/blender/imbuf/opencolorio/intern/libocio/libocio_display.cc:44-55]() | Manages display-specific views and detects HDR capabilities via encoding strings [source/blender/imbuf/opencolorio/intern/libocio/libocio_display.cc:116-119](). |
| `LibOCIOView` | [source/blender/imbuf/opencolorio/intern/libocio/libocio_view.hh:15-20]() | Represents a specific view (e.g., "Filmic", "Standard") under a display. |

### Scene Linear Reference
Blender identifies the "Scene Linear" role from the OCIO config to use as its internal working space. If the config defines `OCIO_ROLE_SCENE_LINEAR`, Blender extracts the primary coefficients to calculate luminance and initializes global matrices like `colorspace::xyz_to_scene_linear` [source/blender/imbuf/intern/colormanagement.cc:196-205]().

Sources: [source/blender/imbuf/opencolorio/intern/libocio/libocio_config.cc:52-69](), [source/blender/imbuf/opencolorio/intern/libocio/libocio_colorspace.cc:22-114](), [source/blender/imbuf/intern/colormanagement.cc:196-205]()

## GPU Shader-Based Color Processing

For the viewport and UI, color transforms are executed on the GPU using shaders generated by OCIO. This ensures that the high-bit-depth color accuracy is maintained without the performance overhead of CPU-side pixel loops.

### GPU Binding Process
The `GPUShaderCache` manages the lifecycle of color-management shaders to avoid redundant recompilation when view settings change.

Title: GPU Shader Creation and Binding
```mermaid
sequenceDiagram
    participant V as "GPU_Viewport"
    participant B as "LibOCIOGPUShaderBinder"
    participant C as "GPUShaderCache"
    participant O as "OCIO_SDK"

    V->>B: IMB_colormanagement_setup_gpu()
    B->>C: get(GPUDisplayParameters)
    alt Cache Miss
        C->>O: extractGpuShaderInfo()
        O-->>C: GLSL Source + Texture LUTs
        C->>B: construct_shader_for_processors()
    end
    B->>V: GPU_shader_bind() + GPU_texture_bind()
```
Sources: [source/blender/imbuf/opencolorio/intern/gpu_shader_binder.cc:170-182](), [source/blender/imbuf/opencolorio/intern/libocio/libocio_gpu_shader_binder.cc:177-195]()

### Extended sRGB and HDR Support
Blender supports HDR displays by utilizing "Extended sRGB" (scRGB) buffers. On macOS (Metal) and Windows (Vulkan), the system encodes linear values into these buffers. The `system_extended_srgb_transfer_function` determines whether to use a Gamma 2.2 or piecewise sRGB transfer function based on the OS and backend [source/blender/imbuf/opencolorio/intern/libocio/libocio_display_processor.cc:29-72]().

Sources: [source/blender/imbuf/opencolorio/intern/libocio/libocio_display_processor.cc:29-72](), [source/blender/imbuf/opencolorio/intern/gpu_shader_binder.cc:170-182]()

## Image Buffer (ImBuf) Integration

Color management is tightly integrated with `ImBuf`, Blender's internal image structure.

- **Storage**: `ImBuf` stores color space information in `ibuf->rect_colorspace` (for byte data) and `ibuf->float_colorspace` (for float data) [source/blender/imbuf/intern/colormanagement.cc:1270-1285]().
- **Processor Cache**: To speed up CPU-side transforms, Blender caches `CPUProcessor` instances. For color picking, it uses `global_color_picking_state` [source/blender/imbuf/intern/colormanagement.cc:145-152]().
- **Curve Mapping**: User-defined `CurveMapping` structures [source/blender/blenkernel/intern/colortools.cc:47-53]() are rasterized into a 1D texture (`OCIOCurveMap`) and evaluated in the fragment shader using `curvemap_evaluateF` [source/blender/imbuf/opencolorio/shaders/gpu_shader_display_transform_frag.glsl:53-86]().

### Key Functions
- `IMB_colormanagement_imbuf_to_float_display()`: Converts an image buffer to a float buffer in display space [source/blender/imbuf/intern/colormanagement.cc:2308-2325]().
- `IMB_colormanagement_setup_gpu()`: Prepares the GPU state and binds the appropriate OCIO shader for display [source/blender/imbuf/intern/colormanagement.cc:3154-3170]().

Sources: [source/blender/imbuf/intern/colormanagement.cc:1270-1285](), [source/blender/imbuf/IMB_colormanagement.hh:71-118](), [source/blender/imbuf/opencolorio/shaders/gpu_shader_display_transform_frag.glsl:53-86](), [source/blender/blenkernel/intern/colortools.cc:47-53]()

## Movie and Video I/O Integration

Blender handles color spaces for video files by interpreting metadata via FFmpeg.

- **Probing**: The `probe_video_colorspace` function uses CICP (Coding-Independent Code Points) to determine the color space of a video stream.
- **HDR Metadata**: When writing video, Blender adds mastering display metadata (Max Nits, primaries) to the stream if the output is Rec.2020 [source/blender/imbuf/movie/intern/movie_write.cc:157-211]().
- **Conversion**: Video writing uses `IMB_colormanagement_view_max_nits` to determine the appropriate brightness levels for HDR formats like HLG or PQ [source/blender/imbuf/movie/intern/movie_write.cc:166-175]().

Sources: [source/blender/imbuf/movie/intern/movie_write.cc:157-211]()

## Fallback Color Management

When no OCIO configuration is present, Blender falls back to a built-in implementation in `intern/fallback`.

- **Reference Space**: Hardcoded as Rec.709 primaries with a D65 white point [source/blender/imbuf/opencolorio/intern/fallback/fallback_config.cc:31-35]().
- **Standard Transforms**: Includes basic Gamma 2.2 and sRGB piecewise transforms.
- **GPU Fallback**: Uses a simplified GLSL library (`gpu_shader_display_transform_fallback_lib.glsl`) to perform basic exposure, offset, and gamma corrections.

Sources: [source/blender/imbuf/opencolorio/intern/fallback/fallback_config.cc:31-35](), [source/blender/imbuf/opencolorio/intern/fallback/fallback_gpu_shader_binder.cc:22-40]()

---

# Page: Image Buffer and Media I/O

# Image Buffer and Media I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- release/datafiles/colormanagement/config.ocio
- release/datafiles/colormanagement/icc/srgb_rec709_display.icc
- release/datafiles/colormanagement/luts/AgX_Rec2100-HLG_p3_lim.cube
- scripts/startup/bl_ui/properties_output.py
- source/blender/blenkernel/BKE_image.hh
- source/blender/blenkernel/BKE_image_format.hh
- source/blender/blenkernel/BKE_image_gpu.hh
- source/blender/blenkernel/intern/image.cc
- source/blender/blenkernel/intern/image_format.cc
- source/blender/blenkernel/intern/image_gpu.cc
- source/blender/blenkernel/intern/image_save.cc
- source/blender/draw/engines/image/image_drawing_mode_screen_space.cc
- source/blender/draw/engines/image/image_partial_updater.hh
- source/blender/editors/include/ED_image.hh
- source/blender/editors/include/ED_paint.hh
- source/blender/editors/sculpt_paint/mesh/paint_image.cc
- source/blender/editors/sculpt_paint/mesh/paint_image_2d.cc
- source/blender/editors/sculpt_paint/mesh/paint_image_proj.cc
- source/blender/editors/space_image/image_buttons.cc
- source/blender/editors/space_image/image_draw.cc
- source/blender/editors/space_image/image_edit.cc
- source/blender/editors/space_image/image_intern.hh
- source/blender/editors/space_image/image_ops.cc
- source/blender/editors/space_image/image_undo.cc
- source/blender/gpu/intern/gpu_viewport.cc
- source/blender/imbuf/IMB_colormanagement.hh
- source/blender/imbuf/IMB_imbuf.hh
- source/blender/imbuf/IMB_imbuf_types.hh
- source/blender/imbuf/IMB_openexr.hh
- source/blender/imbuf/IMB_partial_update.hh
- source/blender/imbuf/intern/allocimbuf.cc
- source/blender/imbuf/intern/colormanagement.cc
- source/blender/imbuf/intern/openexr/openexr_api.cpp
- source/blender/imbuf/intern/partial_update.cc
- source/blender/imbuf/intern/rectop.cc
- source/blender/imbuf/intern/rotate.cc
- source/blender/imbuf/intern/scaling.cc
- source/blender/imbuf/intern/util_gpu.cc
- source/blender/imbuf/movie/intern/movie_write.cc
- source/blender/imbuf/movie/intern/movie_write.hh
- source/blender/imbuf/movie/intern/movie_write_audio.cc
- source/blender/imbuf/opencolorio/CMakeLists.txt
- source/blender/imbuf/opencolorio/OCIO_colorspace.hh
- source/blender/imbuf/opencolorio/OCIO_config.hh
- source/blender/imbuf/opencolorio/OCIO_display.hh
- source/blender/imbuf/opencolorio/OCIO_gpu_shader_binder.hh
- source/blender/imbuf/opencolorio/OCIO_role_names.hh
- source/blender/imbuf/opencolorio/OCIO_view.hh
- source/blender/imbuf/opencolorio/intern/gpu_shader_binder.cc
- source/blender/imbuf/opencolorio/intern/gpu_shader_binder_internal.hh
- source/blender/imbuf/opencolorio/intern/libocio/libocio_colorspace.cc
- source/blender/imbuf/opencolorio/intern/libocio/libocio_colorspace.hh
- source/blender/imbuf/opencolorio/intern/libocio/libocio_config.cc
- source/blender/imbuf/opencolorio/intern/libocio/libocio_config.hh
- source/blender/imbuf/opencolorio/intern/libocio/libocio_display.cc
- source/blender/imbuf/opencolorio/intern/libocio/libocio_display.hh
- source/blender/imbuf/opencolorio/intern/libocio/libocio_display_processor.cc
- source/blender/imbuf/opencolorio/intern/libocio/libocio_gpu_shader_binder.cc
- source/blender/imbuf/opencolorio/intern/libocio/libocio_view.hh
- source/blender/imbuf/opencolorio/shaders/gpu_shader_display_transform_fallback_lib.glsl
- source/blender/imbuf/opencolorio/shaders/gpu_shader_display_transform_frag.glsl
- source/blender/imbuf/opencolorio/shaders/gpu_shader_display_transform_lib.glsl
- source/blender/imbuf/tests/IMB_colormanagement_test.cc
- source/blender/imbuf/tests/IMB_partial_update_test.cc
- source/blender/makesdna/DNA_image_types.h
- source/blender/makesrna/intern/rna_image.cc
- source/blender/makesrna/intern/rna_image_api.cc
- source/blender/makesrna/intern/rna_sound_api.cc
- source/blender/makesrna/intern/rna_vfont_api.cc
- source/blender/render/intern/render_result.cc
- source/blender/windowmanager/intern/wm_files.cc
- tests/files/sequence_editing/video_output/video_output_hlg_12bit_agx_mov.blend
- tests/files/sequence_editing/video_output/video_output_pq_12bit_agx_mov.blend

</details>



This page documents Blender's **ImBuf** (Image Buffer) system for in-memory image data management, the lifecycle and GPU upload of the Image datablock, OpenEXR/render results handling, and movie reading/writing using FFmpeg.

---

## 1. The ImBuf System

The ImBuf system provides an abstraction for image pixel data in memory, handling different color depths, formats, and GPU textures. It is central to image loading, manipulation, and caching in Blender.

### 1.1 ImBuf Data Structures

At its core is the struct `ImBuf` (defined in `IMB_imbuf_types.hh`), which holds pixel data in multiple forms and metadata.

- **Byte Buffer (`byte_buffer`)**: 8-bit per channel RGBA image data. It uses `ImBufByteBuffer` structure which contains a pointer to the pixel data, an implicit sharing pointer managing ownership, and a colorspace pointer. This is usually used for UI previews and standard color images.

- **Float Buffer (`float_buffer`)**: 32-bit floating-point per channel linear RGB(A) data stored using `ImBufFloatBuffer`. Used mainly for HDR images and internally linear workflows.

- **GPU Texture (`gpu`)**: Wraps an optional `gpu::Texture` for GPU-accelerated display. This is managed asynchronously and can have associated synchronization primitives.

- **Partial Update Tracker**: The ImBuf supports partial updates (region invalidation), tracked with `partial_update::Tracker` and protected by mutexes.

- **Other metadata and flags**: Dimensions (`x`, `y`), number of channels, color mode, usage flags, color space info, etc.

```mermaid
classDiagram
    class ImBuf {
        +int x
        +int y
        +int channels
        +ImColorMode color_mode
        +ImBufFlags flags
        +ImBufByteBuffer byte_buffer
        +ImBufFloatBuffer float_buffer
        +ImBufGPU gpu
        +imbuf::partial_update::Tracker* partial_update
        +Mutex partial_update_mutex
        +double ppm[2]
        +float dither
        +int64_t lastused
        +int userflags
        +IDProperty* metadata_ptr
        +ImbFormatOptions foptions
    }

    class ImBufByteBuffer {
        +const uint8_t* data
        +ImplicitSharingPtr~void~ sharing_info
        +const ColorSpace* colorspace
    }

    class ImBufFloatBuffer {
        +const float* data
        +ImplicitSharingPtr~void~ sharing_info
        +const ColorSpace* colorspace
    }

    class ImBufGPU {
        +std::atomic~gpu::Texture*~ texture
        +int64_t lastused
        +ImBufGPUFlag flag
        +std::atomic~int64_t~ partial_update_changeset
        +Mutex mutex
    }

    ImBuf "1" *-- "1" ImBufByteBuffer : contains
    ImBuf "1" *-- "1" ImBufFloatBuffer : contains
    ImBuf "1" *-- "1" ImBufGPU : contains
```

This separation allows efficient memory usage and processing paths depending on image data type and usage.

### 1.2 ImBuf Lifecycle and Memory Management

**Allocation and freeing:**

- `IMB_allocImBuf(x, y, flags)`: Allocate a new ImBuf with given size and flags.
- `IMB_freeImBuf(ImBuf *)`: Decrease reference count and free when no longer used.

**Reference Counting:**

- `IMB_refImBuf(ImBuf *)`: Increment reference count to share ownership.
- `IMB_makeSingleUser(ImBuf *)`: Create a unique copy if shared (refcount > 1).

**GPU Texture Management:**

- `IMB_assign_gpu_texture(ImBuf *, gpu::Texture *)`: Assign or replace the GPU texture backing this ImBuf.
- `IMB_ensure_host_buffer(ImBuf *)`: Synchronize GPU texture data back to CPU buffer if needed.

These functions ensure efficient memory and resource management, minimizing duplication and synchronizing GPU/CPU copies when needed.

**Partial Update System:** 

- The ImBuf locally tracks dirty regions to allow efficient redraws and compositing only of changed image areas.

**Summary table of key functions:**

| Function                  | Role                                              |
|---------------------------|--------------------------------------------------|
| `IMB_allocImBuf`          | Allocate a new empty image buffer                 |
| `IMB_freeImBuf`           | Free or dereference an ImBuf                       |
| `IMB_refImBuf`            | Increment ImBuf reference count                    |
| `IMB_makeSingleUser`      | Get a unique copy of ImBuf for modification       |
| `IMB_assign_gpu_texture`  | Assign GPU texture to ImBuf                         |
| `IMB_ensure_host_buffer`  | Ensure float buffer is up to date with GPU data   |

Sources: [source/blender/imbuf/IMB_imbuf_types.hh:95-200](), [source/blender/imbuf/IMB_imbuf.hh:130-190]().

---

## 2. Image ID Data-Block Lifecycle and GPU Upload

Blender's `Image` ID-block (`DNA_image_types.h`) manages metadata and persistent state for images loaded into Blender. It wraps multiple `ImBuf`s inside its runtime data and controls GPU resource management.

### 2.1 Image Buffer Acquisition and Caching

The kernel handles acquiring image buffers via:

- `BKE_image_acquire_ibuf(Image *ima, ImageUser *iuser, ReportList *reports)`: Returns a cached or newly loaded `ImBuf` based on the `ImageUser` settings (frame, layer, pass, tile, etc). If not cached, triggers pixel data loading via `IMB_load_image_from_filepath` or other loaders depending on the image source.

- `IMB_load_image_from_filepath(const char *filepath, ImBufFlags flags, ColorManagedColorspaceSettings *colorspace_settings)`: Loads pixel data from the disk image file using appropriate format loader (OpenEXR, PNG, JPEG, etc).

The buffer is cached in the image's runtime cache for reuse.

```mermaid
graph TD
    BKE_GetImBuf["BKE_image_acquire_ibuf()"]
    CacheCheck{"Is ImBuf Cached?"}
    LoadImage["IMB_load_image_from_filepath()"]
    FileTypeDetect["IMB_test_image_type()"]
    FormatLoad["Format-specific Loaders (OpenEXR, PNG...)"]
    CacheStore["Store ImBuf in Image Runtime Cache"]
    ReturnBuf["Return ImBuf"]

    BKE_GetImBuf --> CacheCheck
    CacheCheck -- No --> LoadImage --> FileTypeDetect --> FormatLoad --> CacheStore --> ReturnBuf
    CacheCheck -- Yes --> ReturnBuf
```

### 2.2 Image ID Management

Blender manages the `Image` ID with the standard ID lifecycle functions implemented in `source/blender/blenkernel/intern/image.cc`:

- **Initialization (`image_init_data`)**: Sets a default source (usually `IMA_SRC_GENERATED`) and type (`IMA_TYPE_UV_TEST`) for new images.

- **Copying (`image_copy_data`)**: Deep copies settings like color space, packed files, stereo formats, views, render slots. Allocates new runtime struct for the copy.

- **Freeing (`image_free_data`)**: Frees pixel buffers including animations and render results, packed files, views, previews, and GPU caches.

### 2.3 GPU Upload for Image Buffers

Upload of `ImBuf` to GPU textures is managed in `source/blender/blenkernel/intern/image_gpu.cc`. The system:

- Retrieves ImBufs for UDIM tiles or standard images.
- Creates or updates `gpu::Texture` objects from pixel data using appropriate formats depending on float/byte, colorspace, and compression.
- Supports creating atlases (tile arrays) for multi-tile UDIM images.
- Manages reference and cache mutexes for thread-safety.

```mermaid
flowchart TD
    ImageRuntime["Image->runtime"]
    ImBufCache["ImBuf cache"]
    GPUTextureCreate["GPU Texture Creation"]
    UDIMHandling["UDIM tile handling"]
    TextureAtlas["Atlas texture for tiles"]
    UseInShaders["Texture used in rendering/shader"]

    ImageRuntime --> ImBufCache
    ImBufCache --> UDIMHandling
    UDIMHandling --> TextureAtlas
    TextureAtlas --> GPUTextureCreate
    GPUTextureCreate --> UseInShaders
```

Sources: [source/blender/blenkernel/intern/image.cc:130-230](), [source/blender/blenkernel/intern/image_gpu.cc:40-230]().

---

## 3. OpenEXR and Render Result Handling

Blender supports the OpenEXR image format extensively as a high-dynamic-range image format with many features (deep data, multi-layer, multi-view).

### 3.1 OpenEXR I/O Abstraction

The OpenEXR module (`imbuf/intern/openexr/openexr_api.cpp`) defines custom input streams derived from `Imf::IStream` such as:

- `IMemStream`: Reads EXR data from memory buffers.
- `IMMapStream`: Memory-mapped file input for performance.
- `IFileStream`: Standard file input with path handling.

These streams provide seamless integration into OpenEXR SDK for loading frames and layers directly from files or memory.

### 3.2 Multi-part and Multi-view Support

Functions check and handle multi-part/multi-view EXR files, enabling:

- Layered rendering outputs.
- Stereo or multi-camera images.
- Determining channels, alpha presence, and compression types.

### 3.3 Render Results Integration

Render results (`RenderResult`) are specialized image buffers for rendered layers/passes, mapped into `Image`'s render slots (`image->renderslots`). They are managed during image freeing and copying, and can be acquired for compositor or UI display.

Sources: [source/blender/imbuf/intern/openexr/openexr_api.cpp:105-288](), [source/blender/blenkernel/intern/image.cc:180-210]().

---

## 4. Movie Reading and Writing via FFmpeg

Blender uses FFmpeg (when enabled) for reading and writing movie files, supporting a wide range of containers and codecs.

### 4.1 Movie Reading (Decoding)

The movie reading module wraps FFmpeg contexts to handle video streams, extracting frames as `ImBuf`s for sequencer playback and image texture animation.

- Functions to open and read video streams integrate with the ImBuf system to decode frames on demand.
- Color management is applied during decoding to handle different video color spaces correctly.

### 4.2 Movie Writing (Encoding)

The movie writer (`movie_write.cc`, `movie_write.hh`) implements:

- Initialization of encoding contexts with user-selected containers, codecs, and settings.
- Writing HDR mastering display metadata for compatible formats based on Blender's color management.
- Embedding stereoscopic metadata if outputting 3D movies.
- Frame conversion from ImBuf to AVFrame (via swscale) before encoding.
- Handling autosplit of files if exceeding size limits.
- Finalization and resource cleanup.

```mermaid
graph TD
    Start["Start Movie Writing"] --> Init["Initialize MovieWriter"]
    Init --> CodecConfig["Configure FFmpeg Codecs"]
    CodecConfig --> HDRMetadata["Add HDR Mastering Display Metadata"]
    HDRMetadata --> Stereo3DMetadata["Add Stereo3D Metadata If Needed"]
    Stereo3DMetadata --> OpenFile["Open Output File"]
    OpenFile --> FrameLoop["Loop Through Frames"]
    FrameLoop --> ConvertFrame["Convert ImBuf to AVFrame"]
    ConvertFrame --> EncodeVideo["Encode Video Frame"]
    EncodeVideo --> EncodeAudio["Encode Audio Frame (optional)"]
    EncodeAudio --> FrameLoop
    FrameLoop -- End --> Finalize["Finalize and Close"]
    Finalize --> Done["Movie Writing Complete"]

    %% Key code connections
    Init -->|`MovieWriter::open()`| movie_write.hh
    CodecConfig -->|`ffmpeg_movie_open()`| movie_write.cc
    HDRMetadata -->|`add_hdr_mastering_display_metadata()`| movie_write.cc
    Stereo3DMetadata --> movie_write.cc
    ConvertFrame -->|`ffmpeg_swscale_imbuf_to_avframe()`| ffmpeg_swscale.hh
    EncodeVideo --> movie_write.cc
    Finalize -->|`ffmpeg_movie_close()`| movie_write.cc
```

Sources: [source/blender/imbuf/movie/intern/movie_write.cc:56-230](), [source/blender/imbuf/movie/intern/movie_write.hh]().

---

## 5. Image and Media I/O Integration with UI and Compositor

### 5.1 Image User and Multi-layer Access

The `ImageUser` struct allows specifying which frame, layer, pass, and view of an image is accessed, enabling the compositor and UI to work with multi-layer images or render results.

**ImageUser Access Flow**

```mermaid
graph LR
    UserInput["User Selects Layer/Pass/View"] --> IUSER["ImageUser Struct"]
    IUSER --> BKE_IMAGE_ACQUIRE["BKE_image_acquire_ibuf()"]
    BKE_IMAGE_ACQUIRE --> RENDER_RESULT_ACQUIRE["BKE_image_acquire_renderresult() (for render results)"]
    RENDER_RESULT_ACQUIRE --> RL_GET["RE_GetRenderLayer() for layer/frame data"]
```

### 5.2 Render Slots and UI Integration

Images that store render results have multiple slots (`image->renderslots`) that users can cycle through in the UI.

- The kernel manages freeing these slots properly to avoid memory leaks.
- UI code interacts with `ImageUser` to update active slot/layer selections.

Sources: [source/blender/editors/space_image/image_buttons.cc:70-230](), [source/blender/blenkernel/BKE_image.hh:210-230]().

---

## 6. Output Settings, Proxy Generation, and Thumbnails

### 6.1 Output Format and Settings Validation

The `ImageFormatData` struct (kernel) controls saving options. Functions:

- `BKE_image_format_set`: Validates and sets default bit depths, planes, and color spaces for a given format.
- Automatically switches media type among Image, Multi-Layer EXR, and Video depending on chosen format.

### 6.2 Proxy and Thumbnail Management

- The Sequencer creates proxy proxies of video/image files for faster scrubbing.
- The thumbnail loading functions (`IMB_thumb_load_image`) safely load downscaled images with size limits.

Sources: [source/blender/blenkernel/intern/image_format.cc:60-180](), [source/blender/imbuf/IMB_imbuf.hh:110-130](), [source/blender/sequencer/intern/proxy.cc:1-100]().

---

# Summary of Code Organization for ImBuf and Media I/O

```mermaid
graph TB
    subgraph "ImBuf System"
        ImBufTypes["IMB_imbuf_types.hh (struct ImBuf etc)"]
        ImBufAPI["IMB_imbuf.hh (API functions: alloc, ref, free, load)"]
        ImBufGPU["intern/util_gpu.cc (GPU texture format handling)"]
    end

    subgraph "Image ID Block & Kernel"
        ImageID["DNA_image_types.h (Image struct)"]
        ImageKernel["blenkernel/intern/image.cc (Image ID API: init, copy, free)"]
        ImageGPUKernel["blenkernel/intern/image_gpu.cc (GPU upload/cache)"]
    end

    subgraph "OpenEXR Integration"
        OpenEXRAPI["imbuf/intern/openexr/openexr_api.cpp (custom IStream wrappers, multi-part)"]
    end

    subgraph "Movie I/O via FFmpeg"
        MovieWriteHH["imbuf/movie/intern/movie_write.hh (MovieWriter definition)"]
        MovieWriteCC["imbuf/movie/intern/movie_write.cc (Encoding, metadata)"]
        FFmpegSwscale["imbuf/movie/intern/ffmpeg_swscale.hh (Frame conversion)"]
    end

    subgraph "UI and Compositor"
        ImageUserUI["editors/space_image/image_buttons.cc (UI menus, ImageUser)"]
        CompositorAcquire["blenkernel/BKE_image.hh (ImageUser access functions)"]
    end

    ImBufAPI --> ImBufTypes
    ImageKernel --> ImageID
    ImageGPUKernel --> ImageKernel
    MovieWriteCC --> MovieWriteHH
    MovieWriteCC --> FFmpegSwscale
    CompositorAcquire --> ImageKernel
    ImageUserUI --> CompositorAcquire
    ImageUserUI --> ImageKernel
```

This diagram helps relate subsystems to their key source files for navigating the Blender codebase related to image buffers and media processing.

---

# References

- `IMB_imbuf_types.hh`, lines 1-250
- `IMB_imbuf.hh`, lines 10-190
- `blenkernel/intern/image.cc`, lines 1-230
- `blenkernel/intern/image_gpu.cc`, lines 1-230
- `imbuf/intern/openexr/openexr_api.cpp`, lines 1-288
- `imbuf/movie/intern/movie_write.cc`, lines 1-230
- `imbuf/movie/intern/movie_write.hh`
- `editors/space_image/image_buttons.cc`, lines 70-230
- `blenkernel/BKE_image.hh`, lines 210-230
- `imbuf/intern/util_gpu.cc`, entire file
- `imbuf/IMB_colormanagement.hh`, selected function declarations

Sources:  
[source/blender/imbuf/IMB_imbuf_types.hh:1-250](),  
[source/blender/imbuf/IMB_imbuf.hh:10-190](),  
[source/blender/blenkernel/intern/image.cc:1-230](),  
[source/blender/blenkernel/intern/image_gpu.cc:1-230](),  
[source/blender/imbuf/intern/openexr/openexr_api.cpp:1-288](),  
[source/blender/imbuf/movie/intern/movie_write.cc:1-230](),  
[source/blender/imbuf/movie/intern/movie_write.hh](),  
[source/blender/editors/space_image/image_buttons.cc:70-230](),  
[source/blender/blenkernel/BKE_image.hh:210-230](),  
[source/blender/imbuf/intern/util_gpu.cc:1-174](),  
[source/blender/imbuf/IMB_colormanagement.hh:1-180]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/startup/bl_operators/node.py
- scripts/startup/bl_ui/node_add_menu.py
- scripts/startup/bl_ui/node_add_menu_compositor.py
- scripts/startup/bl_ui/node_add_menu_geometry.py
- scripts/startup/bl_ui/node_add_menu_shader.py
- scripts/startup/bl_ui/space_node.py
- scripts/startup/bl_ui/space_time.py
- source/blender/blenkernel/BKE_lib_id.hh
- source/blender/blenkernel/BKE_lib_override.hh
- source/blender/blenkernel/BKE_lib_remap.hh
- source/blender/blenkernel/BKE_main.hh
- source/blender/blenkernel/BKE_node.hh
- source/blender/blenkernel/BKE_node_tree_interface.hh
- source/blender/blenkernel/BKE_node_tree_interface_convert.hh
- source/blender/blenkernel/BKE_scene.hh
- source/blender/blenkernel/BKE_screen.hh
- source/blender/blenkernel/BKE_workspace.hh
- source/blender/blenkernel/CMakeLists.txt
- source/blender/blenkernel/intern/lib_id.cc
- source/blender/blenkernel/intern/lib_id_delete.cc
- source/blender/blenkernel/intern/lib_override.cc
- source/blender/blenkernel/intern/main.cc
- source/blender/blenkernel/intern/main_test.cc
- source/blender/blenkernel/intern/node.cc
- source/blender/blenkernel/intern/node_tree_interface.cc
- source/blender/blenkernel/intern/node_tree_structure_type_inferencing.cc
- source/blender/blenkernel/intern/scene.cc
- source/blender/blenkernel/intern/scene_test.cc
- source/blender/blenkernel/intern/screen.cc
- source/blender/blenloader/intern/blend_validate.cc
- source/blender/editors/include/ED_node.hh
- source/blender/editors/include/ED_screen.hh
- source/blender/editors/include/UI_interface_c.hh
- source/blender/editors/include/UI_interface_layout.hh
- source/blender/editors/interface/CMakeLists.txt
- source/blender/editors/interface/buttons/interface_textbox.cc
- source/blender/editors/interface/buttons/interface_textbox.hh
- source/blender/editors/interface/interface.cc
- source/blender/editors/interface/interface_context_menu.cc
- source/blender/editors/interface/interface_handlers.cc
- source/blender/editors/interface/interface_intern.hh
- source/blender/editors/interface/interface_layout.cc
- source/blender/editors/interface/interface_ops.cc
- source/blender/editors/interface/interface_panel.cc
- source/blender/editors/interface/interface_query.cc
- source/blender/editors/interface/interface_widgets.cc
- source/blender/editors/interface/regions/interface_region_color_picker.cc
- source/blender/editors/interface/regions/interface_region_menu_pie.cc
- source/blender/editors/interface/regions/interface_region_menu_popup.cc
- source/blender/editors/interface/regions/interface_region_popover.cc
- source/blender/editors/interface/regions/interface_region_popup.cc
- source/blender/editors/interface/templates/interface_template_color_picker.cc
- source/blender/editors/interface/templates/interface_template_filepath.cc
- source/blender/editors/interface/templates/interface_template_id.cc
- source/blender/editors/interface/templates/interface_template_node_tree_interface.cc
- source/blender/editors/interface/templates/interface_template_status.cc
- source/blender/editors/screen/area.cc
- source/blender/editors/screen/screen_edit.cc
- source/blender/editors/screen/screen_geometry.cc
- source/blender/editors/screen/screen_intern.hh
- source/blender/editors/screen/screen_ops.cc
- source/blender/editors/screen/workspace_layout_edit.cc
- source/blender/editors/space_node/node_add.cc
- source/blender/editors/space_node/node_copy_util.cc
- source/blender/editors/space_node/node_group.cc
- source/blender/editors/space_node/node_intern.hh
- source/blender/editors/space_node/node_ops.cc
- source/blender/editors/space_node/node_relationships.cc
- source/blender/editors/space_node/node_tree_interface_ui.cc
- source/blender/editors/space_outliner/tree/tree_element_overrides.cc
- source/blender/editors/space_outliner/tree/tree_element_overrides.hh
- source/blender/editors/transform/transform_convert_node.cc
- source/blender/makesdna/DNA_ID.h
- source/blender/makesdna/DNA_node_tree_interface_types.h
- source/blender/makesdna/DNA_node_types.h
- source/blender/makesdna/DNA_scene_types.h
- source/blender/makesrna/intern/rna_ID.cc
- source/blender/makesrna/intern/rna_access_compare_override.cc
- source/blender/makesrna/intern/rna_main.cc
- source/blender/makesrna/intern/rna_node_socket.cc
- source/blender/makesrna/intern/rna_node_tree_interface.cc
- source/blender/makesrna/intern/rna_nodetree.cc
- source/blender/makesrna/intern/rna_scene.cc
- source/blender/makesrna/intern/rna_screen.cc
- source/blender/makesrna/intern/rna_ui.cc
- source/blender/makesrna/intern/rna_ui_api.cc
- source/blender/makesrna/intern/rna_wm.cc
- source/blender/nodes/CMakeLists.txt
- source/blender/nodes/NOD_register.hh
- source/blender/nodes/NOD_socket.hh
- source/blender/nodes/composite/node_composite_tree.cc
- source/blender/nodes/function/CMakeLists.txt
- source/blender/nodes/geometry/CMakeLists.txt
- source/blender/nodes/intern/node_common.cc
- source/blender/nodes/intern/node_register.cc
- source/blender/nodes/intern/node_socket.cc
- source/blender/windowmanager/intern/wm_draw.cc
- tests/files/node_group/node_copy_operators.blend
- tests/python/bl_node_copy_operators.py

</details>



This page provides a comprehensive reference for Blender-specific terminology, architectural concepts, and jargon used throughout the C/C++ codebase. It is intended to help onboarding engineers map common domain terms, UI concepts, and data structures to relevant implementation details in the codebase.

---

## 1. Core Data & Versioning

### BLENDER_VERSION
The primary versioning macro used to identify the current Blender release, typically a three-digit integer representing major/minor versions concatenated (e.g., `502` for Blender 5.2).

- **File format versioning:** `BLENDER_FILE_VERSION` and `BLENDER_FILE_SUBVERSION` macros track the .blend file format version, ensuring backward compatibility.  
- **Version cycle/suffix:** Captures build stages (alpha, beta, rc) and optional tags (LTS) affecting compatibility checks.  
- **Key functions:** Runtime version query utilities like `BKE_blender_version_string()`.  
- **References:** [source/blender/blenkernel/BKE_blender_version.h:22-70]()

### DNA (Data Network Architecture)
The serialization system defining Blender's in-memory data layout saved into .blend files, ensuring cross-platform compatibility and versioning.

- **SDNA:** Serialized DNA data structures embedded in .blend files describing data layout.  
- **Versioning and migration:** Managed during file loading by versioning callbacks to migrate old data to current formats.  
- **References:** [source/blender/blenloader/intern/readfile.cc:130-170](), [source/blender/blenloader/intern/versioning_500.cc:90-186]()

### RNA (Runtime New API)
The dynamic API system exposing Blender’s internal data to the UI and Python. RNA offers reflection, property access, enums, type-safety, and dynamic UI generation.

- **PointerRNA:** Generic handle to any Blender data structure or property.  
- **Enums and properties:** RNA defines comprehensive enum items for node socket types, math operations, and more.  
- **References:** [source/blender/makesrna/intern/rna_nodetree.cc:49-165]()

---

## 2. Node System Terminology

Blender's node system is a graph-based data-processing architecture used across shading, compositing, and geometry nodes.

| Term       | Implementation        | Description                                                |
|------------|-----------------------|------------------------------------------------------------|
| **Node Tree** | `bNodeTree`             | Container for a node graph, with runtime data and update propagation. [DNA_node_types.h:425-425]() |
| **Node**    | `bNode`                 | Individual functional unit performing a specific operation. [DNA_node_types.h:352-352]()           |
| **Socket**  | `bNodeSocket`           | Node input/output interface points; define data flow ports. [DNA_node_types.h:269-269]()          |
| **Link**   | `bNodeLink`             | Connections between output and input sockets. [DNA_node_types.h:341-341]()                         |
| **Muting** | `NODE_MUTED` flag       | A flag to disable node evaluation, bypassing the node logic. [DNA_node_types.h:215-215]()         |

### Node Data and Runtime

- Each `bNodeTree` includes a `bNodeTreeRuntime` structure maintaining mappings and evaluation state.  
- Nodes have persistent unique identifiers (`identifier`) to facilitate safe copy and remapping of sockets and links.  
- Copying a node tree involves mapping corresponding sockets and updating links to maintain graph integrity.  
- The node runtime maintains bidirectional maps between node IDs and nodes for efficient lookups.  

### Mapping Diagram: Nodes — From Natural Language to Code Entities

```mermaid
graph TD
  "Node Graph" --> "bNodeTree [DNA_node_types.h]"
  "Node" --> "bNode [DNA_node_types.h]"
  "Input/Output Port" --> "bNodeSocket [DNA_node_types.h]"
  "Connection (Wire)" --> "bNodeLink [DNA_node_types.h]"
  "bNodeTree" --> "bNodeTreeRuntime [BKE_node_runtime.hh]"
  "bNode" --> "bNodeSocket"
```

Sources: [DNA_node_types.h:269-425](), [source/blender/blenkernel/intern/node.cc:140-220]()

---

## 3. User Interface & Layout

### User Preferences (`UserDef`)
The `UserDef` struct stores global configuration including UI preferences, themes, interface settings, keymaps, and system paths.

- Organized into sections like Interface, Themes, System, defined with RNA enums `rna_enum_preference_section_items` for UI tabbing.  
- Themes are defined by `bTheme` structs controlling UI visual style (colors, sizes, fonts).  
- Versioning functions (`do_versions_theme`) handle changes in theme structure across versions.

### Layout (`uiLayout`)
The UI system uses a flexible layout abstraction to arrange widgets hierarchically.

- Supports various layout types: rows, columns, boxes, splits, radial (pie menus). The `ItemType` enum differentiates them.  
- `property_split` controls spacing behavior splitting label and property widget.  
- Navigation bars and tabs (e.g. in preferences) rely on enum-driven property tabs.  

### Mapping Diagram: UI Concepts to Code Entities

```mermaid
graph LR
  "User Interface Layout" --> "Layout (uiLayout) [interface_layout.cc]"
  "UI Widget" --> "Button [UI_interface_c.hh]"
  "UX Preferences" --> "UserDef [DNA_userdef_types.h]"
  "UI Theme" --> "bTheme [DNA_userdef_types.h]"
  "Button Draw State" --> "WidgetStateInfo [interface_widgets.cc]"
```

Sources: [source/blender/makesrna/intern/rna_userdef.cc:42-77](), [source/blender/editors/interface/interface_layout.cc:103-140]()

---

## 4. GHOST (Generic Handy Operating System Toolkit)

GHOST is Blender's cross-platform abstraction layer managing windows, context, and input events across OSes and window servers.

- **System Backend:** Separate implementations for different platforms, e.g., `GHOST_SystemWayland` to handle Wayland windowing and input. It handles Wayland protocols, seat/input devices, and compositor interaction.  
- **Event Handling:** Translates low-level OS events into Blender’s common event types (`GHOST_EventKey`, `GHOST_EventButton`, etc.).  
- **Graphics Context:** Manages creation and lifecycle of GPU context for OpenGL, Vulkan, Metal backends.  
- **Wayland Compositor Workarounds:** Specific hacks for compositor bugs in GNOME (`USE_GNOME_CONFINE_HACK`) and KDE (`USE_KDE_TABLET_HIDDEN_CURSOR_HACK`).  
- **Vulkan Backend (`GHOST_ContextVK`):** Handles Vulkan device creation, checking for extensions, device features, queues, and swapchain management including surface formats and swapchain recreation.  

### Mapping Diagram: UI, OS, and Graphics Abstraction

```mermaid
graph LR
  "OS Windowing System" --> "GHOST_Window (e.g. GHOST_WindowWayland.cc)"
  "OS Input Events" --> "GHOST_Event (GHOST_Event.hh)"
  "UI Layout System" --> "uiLayout and Button (interface_layout.cc/interface_c.hh)"
  "User Preferences" --> "UserDef (DNA_userdef_types.h)"
  "UI Theme Data" --> "bTheme (DNA_userdef_types.h)"
  "Graphics Backend" --> "GHOST_ContextVK (GHOST_ContextVK.cc)"
  "Vulkan Context" --> "VkPhysicalDevice"
  "Vulkan Device" --> "VkDevice"
```

Sources: [intern/ghost/intern/GHOST_SystemWayland.cc:9-21](), [intern/ghost/intern/GHOST_ContextVK.cc:202-243](), [DNA_userdef_types.h:1115-1115]()

---

## 5. Sequencer Terminology

Blender's Video Sequence Editor (VSE) is a timeline-based editor for video/audio editing and compositing.

| Term        | Implementation   | Description                                                  |
|-------------|------------------|--------------------------------------------------------------|
| **Strip**   | `Strip`          | Basic element representing media (video, audio, effect, etc.) on the timeline. [DNA_sequence_types.h]() |
| **Editing** | `Editing`        | Container for all strips and sequencer-specific settings per scene. [DNA_sequence_types.h]() |
| **SpaceSeq**| `SpaceSeq`       | Editor space data storing display modes, overlays, and UI state for the sequencer. [DNA_space_types.h]() |
| **Preview** | `SEQ_VIEW_PREVIEW` | Display mode showing rendered output preview of the sequence.  
| **Channels**| `RGN_TYPE_CHANNELS` | Region type showing strip channels UI.  
| **Overlay** | `preview_overlay` | Visual overlays on preview (waveform, metadata, outlines).  

### Sequencer Data Flow and UI

- Operates on a `Scene`'s `sequence_editor` data pointer containing the editing data.  
- Operators use polling functions (`sequencer_edit_poll`, `sequencer_strip_editable_poll`) to check context validity.  
- UI elements include headers (`SEQUENCER_HT_header`) and overlay panels (`SEQUENCER_PT_overlay`).  

### Mapping Diagram: Sequencer UI and Data Model

```mermaid
graph TD
  "Sequencer Editor UI" --> "SpaceSeq [DNA_space_types.h]"
  "SpaceSeq" --> "view_type (SEQ_VIEW_PREVIEW, SEQ_VIEW_SEQUENCE)"
  "SpaceSeq" --> "show_overlays"
  "SpaceSeq" --> "preview_overlay"
  "Scene Data" --> "Editing [DNA_sequence_types.h]"
  "Editing" --> "Strip [DNA_sequence_types.h]"
  "Editing" --> "act_strip"
  "UI Header" --> "SEQUENCER_HT_header [bl_ui/space_sequencer.py]"
  "UI Panel" --> "SEQUENCER_PT_overlay [bl_ui/space_sequencer.py]"
  "Operator Poll Context" --> "sequencer_edit_poll [sequencer_edit.cc]"
  "Operator Poll Context" --> "sequencer_strip_editable_poll [sequencer_edit.cc]"
```

Sources: [DNA_sequence_types.h:10-10](), [DNA_space_types.h:10-10](), [scripts/startup/bl_ui/space_sequencer.py:79-219](), [source/blender/editors/space_sequencer/sequencer_edit.cc:168-240]()

---

## 6. Common Abbreviations & Acronyms

| Abbreviation | Full Name           | Context / Description                                             |
|--------------|---------------------|------------------------------------------------------------------|
| **BKE**      | Blender Kernel      | Core logic and data management layer providing access to Blender data structures and functionality. [source/blender/blenkernel/BKE_blender_version.h:12-12]() |
| **DNA**      | Data Network Architecture | Serialization system for Blender's file format (.blend). [source/blender/blenloader/intern/readfile.cc:136-136]() |
| **RNA**      | Runtime New API     | Reflective API exposing Blender data to UI and Python. [source/blender/makesrna/intern/rna_nodetree.cc:6-6]() |
| **WM**       | Window Manager      | Manages windows, event handling, and operators. [source/blender/makesrna/intern/rna_userdef.cc:36-36]() |
| **BLO**      | Blender Loader      | File I/O and versioning subsystem. [source/blender/blenloader/intern/readfile.cc:6-6]() |
| **ID**       | Identifier          | Base struct for all top-level data-blocks like Mesh, Material. [source/blender/blenloader/intern/versioning_500.cc:105-106]() |
| **SEQ**      | Sequencer           | Related to the Video Sequence Editor and its data structures. [source/blender/sequencer/intern/render.cc:6-6]() |
| **ED**       | Editor subsystem    | Prefix used for editor module functions (e.g., `ED_screen`). [source/blender/editors/screen/screen_ops.cc:72-72]() |

Sources: [source/blender/blenkernel/BKE_blender_version.h:12-12](), [source/blender/blenloader/intern/readfile.cc:6-136](), [source/blender/makesrna/intern/rna_nodetree.cc:6-6](), [source/blender/sequencer/intern/render.cc:6-6](), [source/blender/editors/screen/screen_ops.cc:72-72]()

---

This glossary page consolidates key Blender domain concepts and their code counterparts, enabling efficient navigation and understanding of the source. For details on each subsystem, please refer to their dedicated documentation pages within this wiki. 

Sources:  
[source/blender/blenkernel/intern/node.cc:130-205](),  
[source/blender/makesrna/intern/rna_nodetree.cc:45-165](),  
[source/blender/editors/interface/interface_layout.cc:103-140](),  
[intern/ghost/intern/GHOST_SystemWayland.cc:9-86](),  
[intern/ghost/intern/GHOST_ContextVK.cc:202-243](),  
[source/blender/editors/space_sequencer/sequencer_edit.cc:168-240]()