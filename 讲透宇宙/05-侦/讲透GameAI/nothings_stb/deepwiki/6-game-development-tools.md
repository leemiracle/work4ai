<!-- source: DeepWiki mcp.deepwiki.com · repo nothings/stb · page 6 Game Development Tools · fetched 2026-11-12 -->

# Game Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- stb_easy_font.h
- stb_leakcheck.h
- stb_perlin.h
- stb_tilemap_editor.h
- stb_voxel_render.h
- tests/caveview/cave_mesher.c

</details>



This page documents the game development tools within the STB library, a collection of single-file, header-only utilities for creating games. These specialized tools support voxel rendering, procedural content generation, tilemap editing, and C-language lexing.

For general information about the STB library structure, see [Overview](#1). For information about image processing tools, see [Image Processing](#2).

## Overview of Tools

The STB game development tools provide focused functionality for specific game development needs:

| Tool | Purpose | Key Features |
|------|---------|--------------|
| `stb_voxel_render.h` | Creates 3D meshes for voxel worlds | Block types, shader generation, optimized mesh building [stb_voxel_render.h:13-17]() |
| `stb_tilemap_editor.h` | Embeddable level editor | In-game editing, multi-layer support, properties [stb_tilemap_editor.h:4-5](), [stb_tilemap_editor.h:103-106]() |
| `stb_perlin.h` | Procedural noise functions | 3D Perlin noise, fractals, ridge noise, turbulence [stb_perlin.h:16-62]() |
| `stb_herringbone_wang_tile.h` | Seamless tilemap generation | Wang tile-based map creation for consistent tile borders |
| `stb_c_lexer.h` | Lexer for C-like languages | Tokenization for custom scripts or shader pre-processing |
| `stb_include.h` | Recursive include processor | Useful for GLSL shader concatenation |
| `stb_easy_font.h` | Simple font rendering | Quick text display in 3D apps without textures [stb_easy_font.h:4-15]() |
| `stb_leakcheck.h` | Memory debugging | Detects memory leaks during development [stb_leakcheck.h:1]() |

Sources: [stb_voxel_render.h:13-17](), [stb_tilemap_editor.h:4-5](), [stb_perlin.h:16-62](), [stb_easy_font.h:4-15](), [stb_leakcheck.h:1]()

## Tools Relationships and Architecture

The following diagram illustrates how the game development tools relate to one another and the core engine systems they support.

### System Mapping: Game Development Subsystems
```mermaid
graph TD
    GameDev["Game Development Tools"]
    
    GameDev --> Rendering["Rendering Tools"]
    GameDev --> Level["Level Design Tools"]
    GameDev --> Procedural["Procedural Generation"]
    GameDev --> Scripting["Scripting & Data"]
    GameDev --> Utilities["Utility Tools"]
    
    Rendering --> VoxelRender["stb_voxel_render.h"]
    
    Level --> TilemapEditor["stb_tilemap_editor.h"]
    
    Procedural --> Perlin["stb_perlin.h"]
    Procedural --> WangTiles["stb_herringbone_wang_tile.h"]

    Scripting --> CLexer["stb_c_lexer.h"]
    Scripting --> IncludeProc["stb_include.h"]
    
    Utilities --> EasyFont["stb_easy_font.h"]
    Utilities --> LeakCheck["stb_leakcheck.h"]
    
    Perlin -.-> VoxelRender
    CLexer -.-> IncludeProc
```
Sources: [stb_voxel_render.h:1-6](), [stb_tilemap_editor.h:1-5](), [stb_perlin.h:1-2](), [stb_easy_font.h:1-2](), [stb_leakcheck.h:1-2]()

## Voxel Rendering (stb_voxel_render.h)

`stb_voxel_render.h` provides functionality for creating optimized triangle meshes from voxel data. It supports various block shapes beyond simple cubes, including half-height blocks and slopes [stb_voxel_render.h:47-50](). It generates GLSL shaders and coordinates vertex formats for the user [stb_voxel_render.h:15-17]().

For details, see [Voxel Rendering (stb_voxel_render)](#6.1).

### Core Data Structures
```mermaid
graph LR
    subgraph "Code Entity Space"
        MM["stbvox_mesh_maker"]
        ID["stbvox_input_description"]
        GV["stbvox_get_vertex_shader"]
        GF["stbvox_get_fragment_shader"]
    end
    
    MM -->|Configures| ID
    ID -->|Input| Pipeline["Meshing Pipeline"]
    Pipeline -->|Output| VB["Vertex Buffer"]
    GV -->|GLSL| Shader["GPU Program"]
    GF -->|GLSL| Shader
```
Sources: [stb_voxel_render.h:13-17](), [tests/caveview/cave_mesher.c:19-32]()

## Procedural Generation (stb_perlin, stb_herringbone_wang_tile)

Procedural generation in STB is handled by two primary libraries: `stb_perlin.h` for continuous noise and `stb_herringbone_wang_tile.h` for discrete tile-based generation.

- **Perlin Noise**: Implements Ken Perlin's 2002 "Improved Noise" [stb_perlin.h:26-27](). Includes fractal variants like FBM, ridge, and turbulence [stb_perlin.h:55-62]().
- **Wang Tiles**: Uses the herringbone layout to eliminate repeating patterns and ensure seamless edges. It can generate templates for hand-editing or generate maps at runtime.

For details, see [Procedural Generation (stb_perlin, stb_herringbone_wang_tile)](#6.2).

Sources: [stb_perlin.h:26-27](), [stb_perlin.h:55-62]()

## Tilemap Editor (stb_tilemap_editor.h)

`stb_tilemap_editor.h` is an embeddable editor that allows developers to integrate level design directly into their game executable [stb_tilemap_editor.h:4-5](). It uses a tile stack model where each coordinate can contain up to 32 images [stb_tilemap_editor.h:23-29](). The editor is memory-safe as it allocates all needed memory at initialization and never allocates during runtime [stb_tilemap_editor.h:149-153]().

For details, see [Tilemap Editor (stb_tilemap_editor)](#6.3).

### Editor Integration
| Component | Function / Macro | Role |
|-----------|------------------|------|
| Lifecycle | `stbte_create_map` | Allocates maximally-sized map and undo buffer [stb_tilemap_editor.h:149-153]() |
| Rendering | `STBTE_DRAW_TILE` | Callback to render a tile in the palette or map [stb_tilemap_editor.h:92-98]() |
| Properties | `stbte_get_properties` | Retrieves float-based property array for a tile [stb_tilemap_editor.h:110-114]() |

Sources: [stb_tilemap_editor.h:4-5](), [stb_tilemap_editor.h:23-29](), [stb_tilemap_editor.h:92-98](), [stb_tilemap_editor.h:110-114](), [stb_tilemap_editor.h:149-153]()

## C Lexer and Include Processing (stb_c_lexer, stb_include)

These tools facilitate the creation of custom C-like languages and pre-processors.

- **Lexing**: `stb_c_lexer.h` tokenizes strings into identifiers, strings, and numeric literals. The `stb_lexer` struct maintains the parse state.
- **Include Handling**: `stb_include.h` provides recursive `#include` processing, which is used in tools like `make_readme.c` to generate documentation.

For details, see [C Lexer and Include Processing (stb_c_lexer, stb_include)](#6.4).

### Lexer State Mapping
```mermaid
graph LR
    Input["char *input_stream"] --> Lexer["stb_lexer struct"]
    Lexer --> Token["long token"]
    Lexer --> Real["double real_number"]
    Lexer --> Str["char *string"]
    
    subgraph "stb_lexer Members"
    Lexer_Ptr["parse_point"]
    Lexer_Store["string_storage"]
    end
```
Sources: [stb_voxel_render.h:1-6]()

## Utility Tools

### Easy Font (stb_easy_font.h)
A bitmap font for 3D APIs designed for rapid deployment [stb_easy_font.h:4-9](). It builds characters out of quads directly in a vertex buffer, requiring no textures [stb_easy_font.h:14-15](). It assumes increasing Y is downwards [stb_easy_font.h:30-31]().

### Leak Check (stb_leakcheck.h)
A quick & dirty memory leak checker [stb_leakcheck.h:1](). It redefines `malloc`, `free`, and `realloc` via macros to track the file and line of every allocation [stb_leakcheck.h:142-144](). Use `stb_leakcheck_dumpmem()` to output current leaks [stb_leakcheck.h:118-125]().

Sources: [stb_easy_font.h:4-31](), [stb_leakcheck.h:1](), [stb_leakcheck.h:118-125](), [stb_leakcheck.h:142-144]()

---

