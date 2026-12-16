<!-- source: DeepWiki mcp.deepwiki.com · repo blender/blender · page 1 Overview · fetched 2026-11-12 -->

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

