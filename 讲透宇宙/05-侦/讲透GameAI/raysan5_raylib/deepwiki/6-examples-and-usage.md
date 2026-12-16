<!-- source: DeepWiki mcp.deepwiki.com · repo raysan5/raylib · page 6 Examples and Usage · fetched 2026-11-12 -->

# Examples and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/Makefile
- examples/Makefile.Web
- examples/README.md
- examples/audio/resources/LICENSE.md
- examples/core/core_clipboard_text.c
- examples/core/core_clipboard_text.png
- examples/core/resources/LICENSE.md
- examples/examples_list.txt
- examples/examples_template.c
- examples/models/resources/LICENSE.md
- examples/models/resources/models/gltf/LICENSE
- examples/shapes/shapes_easings_testbed.c
- examples/shapes/shapes_easings_testbed.png
- examples/text/resources/LICENSE.md
- examples/textures/resources/LICENSE.md
- examples/textures/resources/raybunny.png
- examples/textures/textures_bunnymark.png
- projects/VS2022/raylib.sln
- src/Makefile
- tools/rexm/reports/examples_issues.md
- tools/rexm/reports/examples_validation.md

</details>



This document provides an overview of the `examples/` directory structure, naming conventions, and build instructions for the raylib examples collection. These examples serve as the primary learning resource for understanding how to use the library across various functional domains.

## Directory Structure and Naming

Raylib examples are organized into subdirectories based on the primary module they demonstrate. Each example consists of a single `.c` source file and an accompanying `.png` screenshot used for the web gallery and documentation.

### Category Overview
The examples are divided into the following categories:
*   **core**: Window management, input (keyboard, mouse, gamepad, touch), and camera systems [examples/README.md:22-25]().
*   **shapes**: 2D primitive drawing, collision detection, and easing functions [examples/README.md:61-63]().
*   **textures**: Image loading, procedural generation, and texture manipulation [examples/README.md:120-122]().
*   **text**: Font loading (TTF/OTF), Unicode support, and text rendering techniques [examples/README.md:162-164]().
*   **models**: 3D primitives, model loading (OBJ, GLTF, IQM), and skeletal animation [examples/README.md:188-190]().
*   **shaders**: GLSL shader integration, post-processing, and custom uniforms [examples/README.md:238-240]().
*   **audio**: Sound effects, music streaming, and raw audio buffer synthesis [examples/README.md:267-269]().

### Naming Conventions
Files follow the pattern `<category>_<description>.c` (e.g., `core_basic_window.c`). All words are lowercase and separated by underscores [examples/examples_template.c:7-10]().

Sources: [examples/README.md:22-269](), [examples/examples_template.c:7-10]()

## Building Examples

Raylib supports multiple build systems for its examples. It is assumed that the core library has already been built in the `src/` directory [examples/README.md:3-4]().

### Build System Comparison

| System | Command Example | Best For |
| :--- | :--- | :--- |
| **GNU Make** | `make core/core_basic_window` | Standard desktop development [examples/README.md:9]() |
| **Zig** | `zig build core_basic_window` | Easy cross-compilation and "compile-and-run" workflow [examples/README.md:18]() |
| **CMake** | `cmake --build .` | Integration with IDEs and complex project structures |
| **Visual Studio** | Open `raylib.sln` | Windows-native development [projects/VS2022/raylib.sln:2-10]() |

### Build Command Mapping
Below is the mapping between high-level build intentions and the underlying build system code entities.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        b1["Build all desktop examples via Make"]
        b2["Build module examples via Zig"]
        b3["Web platform compilation script"]
    end

    subgraph "Code Entity Space"
        mk["examples/Makefile"]
        zb["build.zig"]
        mkw["examples/Makefile.Web"]
    end

    b1 --> mk
    b2 --> zb
    b3 --> mkw
```
Sources: [examples/README.md:7-21](), [examples/Makefile:5-34](), [examples/Makefile.Web:5-32]()

### Web Compilation
For the web platform, a specific `Makefile.Web` is provided to handle Emscripten toolchain requirements, including memory heap sizing and resource bundling via `--preload-file` [examples/Makefile.Web:104-108]().

Sources: [examples/README.md:3-21](), [projects/VS2022/raylib.sln:2-10](), [examples/Makefile.Web:104-108]()

## Example Metadata and Template

Every example follows a strict template to ensure consistency. This includes a standardized header with complexity ratings and a specific code structure [examples/examples_template.c:16-18]().

### Standard Code Sections
1.  **[Initialization]**: Setup window, load resources [examples/examples_template.c:82-92]().
2.  **[Update]**: Logic and input processing (no drawing) [examples/examples_template.c:97-100]().
3.  **[Draw]**: All rendering between `BeginDrawing()` and `EndDrawing()` [examples/examples_template.c:102-115]().
4.  **[De-Initialization]**: Unload resources and close window [examples/examples_template.c:118-124]().

### Complexity Rating
Examples are rated from 1 to 4 stars:
*   `★☆☆☆`: Basic windowing and input [examples/examples_list.txt:12]().
*   `★★☆☆`: Intermediate logic (e.g., clipboard handling) [examples/core/core_clipboard_text.c:5]().
*   `★★★☆`: Advanced math or complex modules (e.g., easings testbed) [examples/shapes/shapes_easings_testbed.c:5]().
*   `★★★★`: Expert level systems (e.g., custom frame control) [examples/examples_list.txt:44]().

Sources: [examples/examples_template.c:16-124](), [examples/examples_list.txt:12-44](), [examples/core/core_clipboard_text.c:5](), [examples/shapes/shapes_easings_testbed.c:5]()

## The Example Manager (rexm)

The `rexm` tool is a dedicated utility for managing the collection. It uses `examples_list.txt` as a master manifest to validate that every example has a source file, a screenshot, and entries in all supported build systems [examples/examples_list.txt:10-12]().

### Validation Space Mapping

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        req1["Must have source code"]
        req2["Must have a screenshot"]
        req3["Must be in VS Solution"]
        req4["Must be in Makefile"]
    end

    subgraph "Code Entity Space"
        C[".c file"]
        PNG[".png file"]
        SLN["raylib.sln"]
        MK["Makefile"]
        EX_LIST["examples_list.txt"]
    end

    req1 --> C
    req2 --> PNG
    req3 --> SLN
    req4 --> MK
    EX_LIST -- "References" --> C
    EX_LIST -- "References" --> PNG
    SLN -- "Includes" --> C
    MK -- "Targets" --> C
```
Sources: [tools/rexm/reports/examples_validation.md:6-20](), [examples/examples_list.txt:8-12](), [projects/VS2022/raylib.sln:8-23]()

## Detailed Example Walkthroughs

For in-depth analysis of specific modules, see the following child pages:

*   **[Core and Input Examples](#6.1)**: Windowing, high DPI, and multi-platform input.
*   **[2D Drawing and Text Examples](#6.2)**: Primitive shapes, splines, and font rendering.
*   **[3D and Model Examples](#6.3)**: Meshes, skeletal animation, and 3D collisions.
*   **[Shader Examples](#6.4)**: Post-processing and custom GLSL effects.
*   **[Audio Examples](#6.5)**: Music streaming and positional audio.

### Example Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant App as "raylib Example main"
    participant Core as "rcore.c"
    participant Drawing as "rshapes.c / rtextures.c"

    User->>App: Launch Executable
    App->>Core: InitWindow()
    loop Main Loop
        App->>Core: WindowShouldClose()
        App->>Core: Input Polling
        App->>Core: BeginDrawing()
        App->>Drawing: Draw primitives
        App->>Core: EndDrawing()
    end
    App->>Core: CloseWindow()
```
Sources: [examples/examples_template.c:80-127](), [examples/core/core_clipboard_text.c:66-156]()

---

