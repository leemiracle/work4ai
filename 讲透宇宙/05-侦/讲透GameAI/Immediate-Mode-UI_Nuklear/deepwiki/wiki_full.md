# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Readme.md
- clib.json
- nuklear.h
- src/CHANGELOG
- src/nuklear.h
- src/nuklear_contextual.c
- src/nuklear_knob.c
- src/nuklear_panel.c
- src/nuklear_property.c
- src/nuklear_selectable.c
- src/nuklear_text.c
- src/nuklear_tooltip.c
- src/nuklear_tree.c

</details>



Nuklear is a minimal-state, immediate mode graphical user interface toolkit written in ANSI C. It is designed as a simple embeddable user interface library for applications, focusing only on the UI layer without imposing platform-specific dependencies or rendering backends. Nuklear uses a straightforward approach: it takes input state and produces draw commands describing primitive shapes, making it highly portable across different platforms and rendering engines.

Unlike traditional retained mode GUI libraries that maintain their own internal widget state, Nuklear follows the immediate mode paradigm where the entire UI is rebuilt every frame, simplifying state management and creating a more direct programming model.

For detailed implementation information, see [Getting Started](#2), [Core Architecture](#3), and [Widgets and UI Elements](#4).

## Key Features

| Feature | Description |
|---------|-------------|
| **Architecture** | Immediate mode GUI (entire UI is redefined each frame) |
| **Implementation** | Single-header library written in C89 (ANSI C) |
| **Size** | Small codebase (~18kLOC) |
| **Dependencies** | None (not even the standard library if configured properly) |
| **Customization** | Fully skinnable and customizable with user-defined styling |
| **Memory** | Low memory footprint with configurable memory management |
| **Text Support** | UTF-8 support for internationalization |
| **State Management** | No global or hidden state |
| **Modularity** | Customizable library modules (compile only what you need) |
| **Rendering** | Optional font baker and vertex buffer output |

Sources: [nuklear.h:29-36](), [Readme.md:4-12](), [Readme.md:16-28]()

## Architecture Overview

### Core System Architecture

```mermaid
flowchart TD
    App["Application"] --> NkCtx["nk_context"]
    NkCtx --> InputSys["Input System"]
    NkCtx --> WindowSys["Window Management"]
    NkCtx --> WidgetSys["Widget System"]
    WidgetSys --> LayoutSys["Layout System"]
    WidgetSys --> DrawSys["Drawing System"]
    
    InputSys --> CmdBuffer["Command Buffer"]
    WindowSys --> CmdBuffer
    LayoutSys --> CmdBuffer
    DrawSys --> CmdBuffer
    
    CmdBuffer --> Backend["Backend Renderer"]
```

Nuklear follows an immediate mode architecture where the application defines the UI every frame. The central component is the `nk_context` which manages windows, handles input, and coordinates the widget systems. The library generates drawing commands that are processed by a backend renderer.

Sources: [nuklear.h:541-707](), [src/nuklear_panel.c:8-17]()

### Application Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant Ctx as nk_context
    participant Input as Input System
    participant Win as Window System
    participant Draw as Draw Commands
    participant Backend as Rendering Backend
    
    App->>Ctx: Initialize (nk_init_*)
    App->>Ctx: Set font (nk_font_*)
    
    loop Each Frame
        App->>Ctx: Begin input (nk_input_begin)
        App->>Input: Process events (nk_input_*)
        App->>Ctx: End input (nk_input_end)
        
        App->>Win: Begin window (nk_begin)
        App->>Win: Layout elements (nk_layout_*)
        App->>Win: Add widgets (nk_button, nk_label, etc.)
        App->>Win: End window (nk_end)
        
        Ctx->>Draw: Generate commands
        Draw->>Backend: Render (backend-specific)
        Backend->>App: Present to screen
    end
    
    App->>Ctx: Cleanup (nk_free)
```

This diagram illustrates the typical application flow when using Nuklear. After initialization, the application enters a render loop where it processes input, defines the UI, and renders it to the screen. The immediate mode design means the entire UI is redefined each frame.

Sources: [nuklear.h:559-692](), [nuklear.h:776-956]()

### Memory Management

```mermaid
flowchart TD
    NkCtx["nk_context"] --> MemMgmt["Memory Management"]
    
    MemMgmt --> DefaultAlloc["Default Allocator\n(stdlib malloc/free)\nNK_INCLUDE_DEFAULT_ALLOCATOR"]
    MemMgmt --> FixedAlloc["Fixed Memory Allocator\nnk_init_fixed"]
    MemMgmt --> CustomAlloc["Custom Allocator\nnk_init"]
    
    NkCtx --> BufferMgmt["Buffer Management"]
    BufferMgmt --> CmdBuffer["Command Buffer\n(draw commands)"]
    BufferMgmt --> MemPool["Memory Pool\n(windows/panels/tables)"]
```

Nuklear offers flexible memory management options. The context can use the standard library allocator, a fixed-size memory buffer, or a custom allocator. Command buffers store drawing instructions, while memory pools manage UI elements.

Sources: [nuklear.h:516-520](), [nuklear.h:599-644]()

## Widget System

```mermaid
flowchart TD
    WidgetSys["Widget System"] --> Basic["Basic Widgets"]
    WidgetSys --> Complex["Complex Widgets"]
    WidgetSys --> Layout["Layout System"]
    
    Basic --> Buttons["Buttons\nnk_button_*"]
    Basic --> Labels["Labels\nnk_label_*"]
    Basic --> Progress["Progress\nnk_progress_*"]
    Basic --> Slider["Sliders\nnk_slider_*"]
    
    Complex --> Combo["Combo Boxes\nnk_combo_*"]
    Complex --> Property["Property\nnk_property_*"]
    Complex --> Selectable["Selectables\nnk_selectable_*"]
    Complex --> Tree["Tree\nnk_tree_*"]
    Complex --> Context["Contextual\nnk_contextual_*"]
    
    Layout --> RowStatic["Static Rows\nnk_layout_row_static"]
    Layout --> RowDynamic["Dynamic Rows\nnk_layout_row_dynamic"]
    Layout --> RowBegin["Custom Layout\nnk_layout_row_begin"]
```

Nuklear provides a comprehensive set of widgets for building user interfaces. Widgets are organized into basic elements (buttons, labels) and complex components (combo boxes, property editors). The layout system allows for flexible UI arrangement.

Sources: [src/nuklear_property.c:8-424](), [src/nuklear_tree.c:8-352](), [src/nuklear_contextual.c:8-226](), [src/nuklear_selectable.c:8-333](), [src/nuklear_text.c:8-292]()

## Backend Integration

```mermaid
flowchart TD
    NkDrawCmds["Nuklear Drawing Commands"] --> RenderInt["Backend Integration"]
    
    RenderInt --> SDL["SDL Backends"]
    RenderInt --> GLFW["GLFW Backends"]
    RenderInt --> Direct["Direct Graphics Backends"]
    RenderInt --> Platform["Other Platform Backends"]
    
    SDL --> SDLGL2["SDL OpenGL2"]
    SDL --> SDLGL3["SDL OpenGL3"]
    SDL --> SDLR["SDL Renderer"]
    
    GLFW --> GLFWGL2["GLFW OpenGL2"]
    GLFW --> GLFWGL3["GLFW OpenGL3"]
    
    Direct --> GDI["Windows GDI"]
    Direct --> D3D9["Direct3D 9"]
    Direct --> D3D11["Direct3D 11"]
    
    Platform --> X11["X11/Xlib"]
    Platform --> Allegro["Allegro5"]
```

Nuklear achieves platform independence through various backend integrations that translate its drawing commands into platform-specific or graphics API-specific calls. The most common backends support SDL, GLFW, and direct graphics APIs like GDI or DirectX.

Sources: [nuklear.h:103-111]()

## Usage Example

Here's a basic example demonstrating Nuklear's usage pattern:

```c
// Initialize context
struct nk_context ctx;
nk_init_fixed(&ctx, memory, memory_size, &font);

// Main loop
while (running) {
    // Input
    nk_input_begin(&ctx);
    // Process input events here
    nk_input_end(&ctx);
    
    // UI Definition
    if (nk_begin(&ctx, "Window Title", nk_rect(50, 50, 220, 220),
        NK_WINDOW_BORDER|NK_WINDOW_MOVABLE|NK_WINDOW_CLOSABLE)) {
        
        // Static row layout
        nk_layout_row_static(&ctx, 30, 80, 1);
        if (nk_button_label(&ctx, "Button")) {
            // Handle button press
        }
        
        // Dynamic row layout
        nk_layout_row_dynamic(&ctx, 30, 2);
        if (nk_option_label(&ctx, "Option 1", option == 1)) option = 1;
        if (nk_option_label(&ctx, "Option 2", option == 2)) option = 2;
        
        // Slider
        nk_layout_row_begin(&ctx, NK_STATIC, 30, 2);
        {
            nk_layout_row_push(&ctx, 50);
            nk_label(&ctx, "Value:", NK_TEXT_LEFT);
            nk_layout_row_push(&ctx, 110);
            nk_slider_float(&ctx, 0, &value, 1.0f, 0.1f);
        }
        nk_layout_row_end(&ctx);
    }
    nk_end(&ctx);
    
    // Render
    // Render commands using your backend
    
    // Reset context for next frame
    nk_clear(&ctx);
}

// Cleanup
nk_free(&ctx);
```

Sources: [nuklear.h:180-213](), [Readme.md:57-91]()

## Integration with Graphics Systems

```mermaid
flowchart LR
    NkDrawCmds["Nuklear Drawing Commands"] --> BackendConv["Backend Converter"]
    
    BackendConv --> VBO["Vertex/Index Buffers\nNK_INCLUDE_VERTEX_BUFFER_OUTPUT"]
    BackendConv --> Direct["Direct Drawing Calls"]
    
    VBO --> HardwareAccel["Hardware Accelerated\nOpenGL/DirectX/Vulkan"]
    Direct --> Software["Software Rendering\nGDI/Cairo"]
```

Nuklear's drawing commands can be processed in two main ways: converted to vertex/index buffers for hardware-accelerated rendering or translated to direct drawing calls for software rendering. This flexibility allows Nuklear to work efficiently across different graphics systems.

Sources: [nuklear.h:104-105]()

## Configuration Options

Nuklear is highly configurable through compilation flags. These flags determine which features are included and how the library behaves.

| Flag Category | Examples | Description |
|---------------|----------|-------------|
| **Core Flags** | `NK_PRIVATE`, `NK_INCLUDE_FIXED_TYPES` | Control internal behavior and type definitions |
| **Feature Flags** | `NK_INCLUDE_DEFAULT_ALLOCATOR`, `NK_INCLUDE_VERTEX_BUFFER_OUTPUT` | Enable optional features like standard allocators or vertex buffer output |
| **Font Flags** | `NK_INCLUDE_FONT_BAKING`, `NK_INCLUDE_DEFAULT_FONT` | Control font handling capabilities |
| **Behavior Flags** | `NK_BUTTON_TRIGGER_ON_RELEASE`, `NK_KEYSTATE_BASED_INPUT` | Configure input handling behavior |
| **Dependency Flags** | `NK_MEMSET`, `NK_MEMCPY`, `NK_SQRT` | Redefine standard functions with custom implementations |

Sources: [nuklear.h:95-176]()

## Summary

Nuklear is a lightweight, immediate mode GUI toolkit designed for simplicity and flexibility. Its major advantages include:

1. **Minimal Dependencies**: Works without additional libraries
2. **Portability**: Runs on virtually any platform with a C compiler
3. **Flexibility**: Integrates with different rendering backends
4. **Customizability**: Configurable memory management and styling
5. **Simplicity**: Immediate mode design simplifies state management

The library provides a wide range of widgets and layout options while maintaining a small footprint and high performance. Its design makes it particularly suitable for embedded systems, games, and applications requiring custom UI solutions.

Sources: [nuklear.h:28-37](), [Readme.md:4-12]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Readme.md
- demo/allegro5/Makefile
- demo/glfw_opengl2/Makefile
- demo/glfw_opengl3/Makefile
- example/Makefile
- nuklear.h
- src/CHANGELOG
- src/nuklear.h

</details>



This page provides instructions for quickly integrating the Nuklear immediate-mode GUI library into your application. It covers installation, basic setup, and essential usage patterns. For a conceptual overview of the library, see [Overview](#1).

## Integration Methods

Nuklear is designed as a single-header library that can be used in two ways:

### Header-Only Mode (Default)
```c
#include "nuklear.h"
```

### Implementation Mode
```c
#define NK_IMPLEMENTATION
#include "nuklear.h"
```

**Important**: You must define the same compilation flags every time you include the header. Inconsistent flags can lead to compiler errors or stack corruption.

Sources: [nuklear.h:76-94](), [Readme.md:32-44]()

## Integration Flow

The following diagram shows the essential lifecycle of Nuklear in your application:

```mermaid
flowchart TD
    A["Include nuklear.h"] --> B["Initialize context (nk_init_*)"]
    B --> C["Setup font"]
    C --> D["Start main loop"]
    
    D --> E["Begin input (nk_input_begin)"]
    E --> F["Process events (nk_input_*)"]
    F --> G["End input (nk_input_end)"]
    G --> H["Define UI (nk_begin/nk_end)"]
    H --> I["Render (backend-specific)"]
    I --> J["Clear context (nk_clear)"]
    J --> D

    K["Application exit"] --> L["Free resources (nk_free)"]
```

Sources: [nuklear.h:335-344](), [nuklear.h:521-538](), [Readme.md:56-91]()

## Context Initialization

Nuklear provides several initialization functions based on your memory management requirements:

| Function | Description | Use Case |
|----------|-------------|----------|
| `nk_init_default` | Uses standard library (malloc/free) | Simple integration |
| `nk_init_fixed` | Uses a fixed memory block | Memory-constrained systems |
| `nk_init` | Uses custom allocator callbacks | Custom memory management |
| `nk_init_custom` | Uses separate buffers for commands and UI state | Advanced control |

Basic initialization example:

```c
struct nk_context ctx;
struct nk_user_font font;
// Font setup code omitted

// Using default allocator
nk_init_default(&ctx, &font);

// Or using fixed memory
void *memory = calloc(1, MAX_MEMORY);
nk_init_fixed(&ctx, memory, MAX_MEMORY, &font);
```

Sources: [nuklear.h:585-624](), [Readme.md:58-60]()

## Application Flow

This diagram illustrates the typical application flow when using Nuklear:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant NK as "Nuklear Context"
    participant Backend as "Rendering Backend"
    
    App->>NK: nk_init_xxx(&ctx, ...)
    App->>NK: Configure font
    
    loop Each Frame
        App->>NK: nk_input_begin(&ctx)
        App->>NK: Process events (nk_input_*)
        App->>NK: nk_input_end(&ctx)
        
        App->>NK: nk_begin(&ctx, "Window", rect, flags)
        App->>NK: Layout widgets (nk_layout_*)
        App->>NK: Add widgets (nk_button, nk_slider, etc.)
        App->>NK: nk_end(&ctx)
        
        NK->>Backend: Convert drawing commands
        Backend->>App: Render to screen
        
        App->>NK: nk_clear(&ctx)
    end
    
    App->>NK: nk_free(&ctx)
```

Sources: [nuklear.h:500-538](), [Readme.md:56-91]()

## Input Handling

Nuklear doesn't directly handle input from the OS or window system. You must manually provide input state to the library:

```mermaid
flowchart LR
    A["Platform Events"] --> B["nk_input_begin()"]
    B --> C["Process Events"]
    C --> Mouse["nk_input_motion()
    nk_input_button()
    nk_input_scroll()"]
    C --> Keyboard["nk_input_key()
    nk_input_char()
    nk_input_unicode()"]
    Mouse & Keyboard --> D["nk_input_end()"]
    D --> E["UI Logic"]
```

Example input handling:

```c
nk_input_begin(&ctx);
while (get_platform_event(&evt)) {
    if (evt.type == MOUSE_MOVE)
        nk_input_motion(&ctx, evt.motion.x, evt.motion.y);
    else if (evt.type == MOUSE_BUTTON)
        nk_input_button(&ctx, evt.button, evt.x, evt.y, evt.down);
    else if (evt.type == KEY_PRESS)
        nk_input_key(&ctx, map_to_nk_key(evt.key), 1);
    else if (evt.type == TEXT_INPUT)
        nk_input_char(&ctx, evt.character);
}
nk_input_end(&ctx);
```

Sources: [nuklear.h:714-761](), [nuklear.h:831-945]()

## Basic UI Definition

After handling input, you define your UI elements within window contexts:

```c
// Start a window
if (nk_begin(&ctx, "Demo", nk_rect(50, 50, 220, 220),
             NK_WINDOW_BORDER|NK_WINDOW_MOVABLE|NK_WINDOW_CLOSABLE)) {
    
    // Static layout with one widget per row (30px high, 80px wide)
    nk_layout_row_static(&ctx, 30, 80, 1);
    if (nk_button_label(&ctx, "Button")) {
        // Button was clicked - handle event
    }
    
    // Dynamic layout with two widgets per row
    nk_layout_row_dynamic(&ctx, 30, 2);
    if (nk_option_label(&ctx, "Option A", option == OPTION_A)) option = OPTION_A;
    if (nk_option_label(&ctx, "Option B", option == OPTION_B)) option = OPTION_B;
    
    // Mixed layout
    nk_layout_row_begin(&ctx, NK_STATIC, 30, 2);
    {
        nk_layout_row_push(&ctx, 50);
        nk_label(&ctx, "Volume:", NK_TEXT_LEFT);
        nk_layout_row_push(&ctx, 110);
        nk_slider_float(&ctx, 0, &volume, 1.0f, 0.1f);
    }
    nk_layout_row_end(&ctx);
}
nk_end(&ctx);
```

Sources: [nuklear.h:180-213](), [Readme.md:56-91]()

## Rendering Architecture

Nuklear doesn't provide rendering functionality itself. Instead, it generates drawing commands that must be processed by a backend renderer:

```mermaid
graph TD
    A["nk_context"] --> B["Drawing Commands"]
    B --> C["Backend Specific Conversion"]
    
    C --> D["Hardware Rendering"]
    C --> E["Software Rendering"]
    
    D --> D1["OpenGL"]
    D --> D2["Direct3D"]
    D --> D3["Vulkan"]
    D --> D4["Metal"]
    
    E --> E1["GDI"]
    E --> E2["X11/Cairo"]
    E --> E3["Software Rasterizer"]
    
    F1["SDL Backends"] --> C
    F2["GLFW Backends"] --> C
    F3["Native Platform Backends"] --> C
```

The Nuklear repository includes implementations for various backends:

- SDL (with OpenGL2, OpenGL3, Software renderer)
- GLFW (with OpenGL2, OpenGL3, Vulkan)
- Windows GDI and DirectX
- X11/Xlib
- And more

Sources: [demo/glfw_opengl3/Makefile:1-26](), [demo/allegro5/Makefile:1-22](), [demo/glfw_opengl2/Makefile:1-25]()

## Memory Management

Nuklear provides flexible memory management options:

1. **Standard Allocator**: Uses `malloc`/`free` (requires `NK_INCLUDE_DEFAULT_ALLOCATOR`)
2. **Fixed Memory**: Pre-allocates a fixed memory block for minimal fragmentation
3. **Custom Allocator**: Provides your own memory allocation functions
4. **Custom Buffers**: Separates command and state memory for more control

For memory-constrained systems, the fixed memory approach is recommended:

```c
#define MAX_MEMORY (1024 * 1024)  // 1MB
void *memory = calloc(1, MAX_MEMORY);
nk_init_fixed(&ctx, memory, MAX_MEMORY, &font);

// After application exits
free(memory);
```

Sources: [nuklear.h:510-625](), [nuklear.h:358-377]()

## Configuration Flags

Nuklear's behavior can be customized with compilation flags:

| Flag | Description |
|------|-------------|
| `NK_INCLUDE_FIXED_TYPES` | Use `stdint.h` for fixed-size types |
| `NK_INCLUDE_DEFAULT_ALLOCATOR` | Include standard library allocator |
| `NK_INCLUDE_STANDARD_IO` | Include stdio.h functionality |
| `NK_INCLUDE_FONT_BAKING` | Include font baking capability |
| `NK_INCLUDE_DEFAULT_FONT` | Include ProggyClean.ttf font |
| `NK_INCLUDE_VERTEX_BUFFER_OUTPUT` | Include vertex buffer output |
| `NK_BUTTON_TRIGGER_ON_RELEASE` | Trigger buttons on release rather than press |
| `NK_ZERO_COMMAND_MEMORY` | Zero memory for command buffers |

Example with configuration flags:

```c
#define NK_INCLUDE_FIXED_TYPES
#define NK_INCLUDE_DEFAULT_ALLOCATOR
#define NK_INCLUDE_STANDARD_IO
#define NK_INCLUDE_FONT_BAKING
#define NK_INCLUDE_DEFAULT_FONT
#define NK_IMPLEMENTATION
#include "nuklear.h"
```

Sources: [nuklear.h:95-131](), [Readme.md:87-96]()

## Basic Example

Here's a simple example showing the complete lifecycle:

```c
// Initialize
struct nk_context ctx;
nk_init_fixed(&ctx, calloc(1, MAX_MEMORY), MAX_MEMORY, &font);

// Main loop
while (running) {
    // Input handling
    nk_input_begin(&ctx);
    // Process inputs here with nk_input_* functions
    nk_input_end(&ctx);

    // UI definition
    if (nk_begin(&ctx, "Show", nk_rect(50, 50, 220, 220),
                NK_WINDOW_BORDER|NK_WINDOW_MOVABLE|NK_WINDOW_CLOSABLE)) {
        
        // Static widget row
        nk_layout_row_static(&ctx, 30, 80, 1);
        if (nk_button_label(&ctx, "Button")) {
            // Button pressed
        }

        // Dynamic widget row
        nk_layout_row_dynamic(&ctx, 30, 2);
        if (nk_option_label(&ctx, "Easy", op == EASY)) op = EASY;
        if (nk_option_label(&ctx, "Hard", op == HARD)) op = HARD;

        // Mixed layout row
        nk_layout_row_begin(&ctx, NK_STATIC, 30, 2);
        {
            nk_layout_row_push(&ctx, 50);
            nk_label(&ctx, "Volume:", NK_TEXT_LEFT);
            nk_layout_row_push(&ctx, 110);
            nk_slider_float(&ctx, 0, &value, 1.0f, 0.1f);
        }
        nk_layout_row_end(&ctx);
    }
    nk_end(&ctx);

    // Render (backend-specific)
    render_function(&ctx);
    
    nk_clear(&ctx);
}

// Cleanup
nk_free(&ctx);
```

Sources: [nuklear.h:180-213](), [Readme.md:57-91]()

## Next Steps

After getting familiar with the basic integration, you may want to explore:

- Advanced widgets and UI elements - see [Widgets and UI Elements](#4)
- Layout system in detail - see [Layout System](#4.1)
- Styling and customization - see [Styling System](#4.4)
- Font handling - see [Font System](#5)
- Backend integrations - see [Backend Integrations](#6)

For practical examples, refer to the `demo` and `example` directories in the repository.

Sources: [example/Makefile:1-45](), [demo/glfw_opengl3/Makefile:1-26]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Makefile
- demo/allegro5/Makefile
- demo/glfw_opengl2/Makefile
- demo/glfw_opengl3/Makefile
- doc/Doxyfile
- example/Makefile
- src/HEADER.md
- src/Readme.md
- src/paq.bat
- src/paq.sh

</details>



This document provides detailed instructions for building the Nuklear immediate mode GUI library from its source code. For information about using the pre-built library in your applications, see [Basic Usage Example](#2.2).

## Overview

Nuklear is designed as a single-header library, which means the entire library can be included in your project by adding just one file: `nuklear.h`. However, during development, the codebase is split into multiple source files that are combined into the single header during the build process.

This page covers:
- Prerequisites for building Nuklear
- Building the single-header file
- Configuration options and customization
- Building the demo applications

## Prerequisites

To build Nuklear from source, you need:

1. Git (to clone the repository)
2. Python 3 (for the build script)
3. Standard build tools:
   - Windows: MinGW, MSVC, or similar build environment
   - Linux/macOS: GCC or Clang, Make

For building the demo applications, you'll need additional dependencies depending on the backend:
- GLFW (for OpenGL demos)
- SDL2 (for SDL demos)
- Allegro 5 (for Allegro demos)
- OpenGL/DirectX development libraries
- Platform-specific dependencies (e.g., X11 for Linux)

Sources: [Makefile:1-34](), [example/Makefile:1-21]()

## Building the Single-Header File

Nuklear uses a Python script to combine multiple source files into a single header file.

### On Linux/macOS

```bash
# Navigate to the source directory
cd src

# Run the packer script
./paq.sh
```

### On Windows

```batch
# Navigate to the source directory
cd src

# Run the packer batch script
paq.bat
```

These scripts execute the Python build script with appropriate parameters to generate the `nuklear.h` file in the root directory.

Sources: [src/Readme.md:1-5](), [src/paq.sh:1-3](), [src/paq.bat:1-2]()

### Build Process

The following diagram illustrates how the Nuklear build process works:

```mermaid
flowchart TD
    A["Source Files (src/*.c, src/*.h)"] --> B["Python Build Script\n(build.py)"]
    B --> C["Single Header File\n(nuklear.h)"]
    
    D["Build Configuration\n(Macro Definitions)"] --> B
    
    E["External Dependencies\n(stb_*.h)"] --> B
    
    subgraph "Source Components"
        F["Header (HEADER.md)"]
        G["Public Interface (nuklear.h)"]
        H["Internal Headers\n(nuklear_internal.h)"]
        I["Implementation Files\n(nuklear_*.c)"]
        J["External Files\n(stb_*.h)"]
        K["Documentation\n(LICENSE, CHANGELOG, CREDITS)"]
    end
    
    F --> A
    G --> A
    H --> A
    I --> A
    J --> E
    K --> A
```

Sources: [Makefile:1-34](), [Makefile:52-56](), [src/paq.sh:1-3](), [src/paq.bat:1-2]()

## Configuration Options

Nuklear offers numerous configuration options through preprocessor macros that control which features are included in the build. These options need to be defined when you include the header in your application.

### Basic Configuration Flags

The key configuration flags are:

| Flag | Description |
|------|-------------|
| `NK_IMPLEMENTATION` | Define this in exactly one C file to include the implementation |
| `NK_PRIVATE` | Makes all functions static (limits scope to the file) |
| `NK_INCLUDE_FIXED_TYPES` | Include `<stdint.h>` for fixed-size types |
| `NK_INCLUDE_DEFAULT_ALLOCATOR` | Include `<stdlib.h>` and default memory functions |
| `NK_INCLUDE_STANDARD_IO` | Include `<stdio.h>` for file operations |
| `NK_INCLUDE_VERTEX_BUFFER_OUTPUT` | Enable vertex buffer output for hardware rendering |
| `NK_INCLUDE_FONT_BAKING` | Include font baking capabilities |
| `NK_INCLUDE_DEFAULT_FONT` | Include the default ProggyClean font |

Sources: [src/HEADER.md:73-108]()

### Configuration Diagram

The following diagram shows how configuration options affect the library components:

```mermaid
graph TD
    A["nuklear.h\n(Single Header)"] --> B["Core Components\n(Always Included)"]
    A --> C["Optional Components\n(Based on Config Flags)"]
    
    B --> B1["Basic Types"]
    B --> B2["Data Structures"]
    B --> B3["Input Handling"]
    B --> B4["Drawing Commands"]
    B --> B5["Widget System"]
    
    C --> C1["Font Baking\n(NK_INCLUDE_FONT_BAKING)"]
    C --> C2["Default Font\n(NK_INCLUDE_DEFAULT_FONT)"]
    C --> C3["Vertex Buffer Output\n(NK_INCLUDE_VERTEX_BUFFER_OUTPUT)"]
    C --> C4["Standard I/O\n(NK_INCLUDE_STANDARD_IO)"]
    C --> C5["Default Allocator\n(NK_INCLUDE_DEFAULT_ALLOCATOR)"]
    
    C1 --> D1["stb_truetype.h"]
    C1 --> D2["stb_rect_pack.h"]
    C3 --> D3["Hardware Rendering Support"]
    C5 --> D4["stdlib.h"]
    C4 --> D5["stdio.h"]
```

Sources: [src/HEADER.md:97-130]()

## Building the Demo Applications

Nuklear includes several demo applications that showcase various features and backends. You can build these demos using the provided Makefiles.

### Building All Demos

From the root directory:

```bash
make demos
```

### Building Specific Demos

Navigate to a specific demo directory and run make:

```bash
cd demo/glfw_opengl3
make
```

### Demo Structure

The demos are organized by backend technology:

```mermaid
graph TD
    A["Nuklear Demos"] --> B["GLFW Demos"]
    A --> C["SDL Demos"]
    A --> D["Allegro Demos"]
    A --> E["Platform-specific Demos"]
    
    B --> B1["GLFW OpenGL2"]
    B --> B2["GLFW OpenGL3"]
    
    C --> C1["SDL OpenGL2"]
    C --> C2["SDL OpenGL3"]
    C --> C3["SDL Renderer"]
    
    E --> E1["GDI"]
    E --> E2["X11"]
    
    subgraph "Build System"
        F["Root Makefile"]
        G["Demo-specific Makefiles"]
    end
    
    F --> G
    G --> B1
    G --> B2
    G --> C1
    G --> C2
    G --> C3
    G --> D
    G --> E1
    G --> E2
```

Sources: [Makefile:39-82](), [demo/glfw_opengl3/Makefile:1-27](), [demo/allegro5/Makefile:1-23](), [demo/glfw_opengl2/Makefile:1-26]()

## Building Documentation

Nuklear uses Doxygen to generate API documentation.

```bash
make docs
```

This will create documentation in HTML format in the `doc/html` directory.

Sources: [Makefile:62-74](), [doc/Doxyfile:1-40]()

## Advanced Build Customization

For advanced users who need to customize the build process:

1. **Custom Packing**: You can modify the `paq.sh` or `paq.bat` scripts to include or exclude specific files
2. **Direct Python Build**: Run the Python build script directly with custom parameters
3. **Custom Makefile**: Create your own Makefile that invokes the build script with your preferred options

Example of directly using the Python build script:

```bash
python3 src/build.py --macro NK --intro src/HEADER.md --pub src/nuklear.h --priv1 "src/nuklear_internal.h src/nuklear_math.c" --extern "src/stb_rect_pack.h" --priv2 "src/nuklear_font.c src/nuklear_input.c" --outro "src/LICENSE" > nuklear.h
```

Sources: [Makefile:55-56](), [src/paq.sh:1-3](), [src/paq.bat:1-2]()

## Troubleshooting

Common issues when building Nuklear:

1. **Python Not Found**: Ensure Python 3 is installed and in your PATH
2. **Missing Dependencies**: For demos, ensure all required libraries are installed
3. **Build Script Errors**: Check that you're running the build scripts from the correct directory
4. **Inconsistent Flags**: If you get strange behavior or compilation errors, ensure you're using consistent preprocessor flags across your project

## Conclusion

Building Nuklear from source gives you the flexibility to customize the library to your specific needs. By understanding the build process and configuration options, you can create a version of Nuklear that includes only the features you need, potentially reducing code size and improving performance.

---

# Page: Basic Usage Example

# Basic Usage Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Readme.md
- demo/common/overview.c
- demo/common/style.c
- demo/glfw_opengl2/main.c
- demo/glfw_opengl3/main.c
- demo/sdl_opengl2/main.c
- demo/sdl_opengl3/main.c
- demo/x11_opengl2/main.c
- demo/x11_opengl3/main.c
- src/nuklear_button.c
- src/nuklear_chart.c
- src/nuklear_input.c
- src/nuklear_progress.c
- src/nuklear_slider.c
- src/nuklear_toggle.c

</details>



This page demonstrates how to implement a basic Nuklear GUI application. It covers the essential steps needed to initialize Nuklear, create windows, add widgets, and render the user interface. For more detailed information about specific backend integrations, see [Backend Integrations](#6).

## Overview of Nuklear Application Flow

A typical Nuklear application follows a simple flow pattern consisting of initialization, a main loop that processes input and renders the UI, and a cleanup phase when the application ends.

```mermaid
graph TB
    subgraph "Initialization Phase"
        A["Initialize Platform<br>(SDL/GLFW/etc)"] --> B["Create nk_context<br>(nk_init_*)"]
        B --> C["Set up Font<br>(nk_font_*)"]
    end
    
    subgraph "Main Loop"
        D["Begin Input<br>(nk_input_begin)"] --> E["Process Events<br>(nk_input_*)"]
        E --> F["End Input<br>(nk_input_end)"]
        F --> G["Begin Window<br>(nk_begin)"]
        G --> H["Define Layout<br>(nk_layout_*)"]
        H --> I["Add Widgets<br>(nk_button, nk_label, etc.)"]
        I --> J["End Window<br>(nk_end)"]
        J --> K["Render<br>(backend-specific)"]
        K --> D
    end
    
    subgraph "Cleanup Phase"
        L["Free Resources<br>(nk_free)"]
    end
    
    C --> D
    K -.-> L
```

Sources: [Readme.md:55-91](), [demo/sdl_opengl3/main.c:82-238](), [demo/glfw_opengl3/main.c:84-213]()

## Core Components

The following diagram illustrates the key components involved in a basic Nuklear application:

```mermaid
graph LR
    A["Application"] --> B["nk_context"]
    B --> C["nk_window"]
    C --> D["Widgets"]
    D --> E["Layout"]
    
    B --> F["Input System"]
    F --> G["nk_input"]
    
    B --> H["Drawing"]
    H --> I["Command Buffer"]
    I --> J["Backend Renderer"]
    
    style B fill:#f9f,stroke:#333,stroke-width:1px
    style C fill:#f9f,stroke:#333,stroke-width:1px
    style I fill:#f9f,stroke:#333,stroke-width:1px
```

Sources: [Readme.md:55-91](), [demo/sdl_opengl3/main.c:82-97](), [demo/glfw_opengl3/main.c:84-96]()

## Initialization

To use Nuklear, you need to:

1. Include the library properly
2. Initialize a Nuklear context
3. Set up a font

### Including Nuklear

Nuklear is a single-header library. In your implementation file, define `NK_IMPLEMENTATION` before including the header:

```c
#define NK_IMPLEMENTATION
#include "nuklear.h"
```

You can also define additional preprocessor macros to enable specific features:

| Define | Purpose |
|--------|---------|
| `NK_INCLUDE_FIXED_TYPES` | Include fixed width types |
| `NK_INCLUDE_STANDARD_IO` | Include standard I/O functions |
| `NK_INCLUDE_DEFAULT_ALLOCATOR` | Use standard library allocator |
| `NK_INCLUDE_VERTEX_BUFFER_OUTPUT` | Include vertex buffer output |
| `NK_INCLUDE_FONT_BAKING` | Include font baking functionality |
| `NK_INCLUDE_DEFAULT_FONT` | Include default font |

Sources: [demo/sdl_opengl3/main.c:15-25](), [demo/glfw_opengl3/main.c:15-25]()

### Creating a Context

Initialize a Nuklear context using an appropriate initialization function for your backend. In general, you'll need to:

1. Define a context variable
2. Call an initialization function

Examples for various backends:

- For SDL:
  ```c
  struct nk_context *ctx;
  ctx = nk_sdl_init(win);
  ```

- For GLFW:
  ```c
  struct nk_context *ctx;
  ctx = nk_glfw3_init(&glfw, win, NK_GLFW3_INSTALL_CALLBACKS);
  ```

- For a platform-independent approach using fixed memory:
  ```c
  struct nk_context ctx;
  nk_init_fixed(&ctx, calloc(1, MAX_MEMORY), MAX_MEMORY, &font);
  ```

Sources: [Readme.md:58-60](), [demo/sdl_opengl3/main.c:124](), [demo/glfw_opengl3/main.c:122]()

### Setting Up Fonts

To set up fonts in Nuklear, use the font atlas API:

```c
struct nk_font_atlas *atlas;
nk_sdl_font_stash_begin(&atlas);
// Load fonts here if needed
// struct nk_font *my_font = nk_font_atlas_add_from_file(atlas, "path/to/font.ttf", 14, 0);
nk_sdl_font_stash_end();
// Optional: Set active font
// nk_style_set_font(ctx, &my_font->handle);
```

If you don't load any custom fonts, Nuklear will use its default font.

Sources: [demo/sdl_opengl3/main.c:126-137](), [demo/glfw_opengl3/main.c:125-135]()

## Main Loop

The main loop of a Nuklear application consists of three key parts:

1. Input processing
2. UI definition
3. Rendering

### Input Processing

At the beginning of each frame, start input processing with `nk_input_begin()`:

```c
nk_input_begin(ctx);
```

Then process events from your platform (e.g., SDL, GLFW) and pass them to Nuklear:

```c
// Example for SDL
SDL_Event evt;
while (SDL_PollEvent(&evt)) {
    nk_sdl_handle_event(&evt);
}
```

End input processing with `nk_input_end()`:

```c
nk_input_end(ctx);
```

Sources: [demo/sdl_opengl3/main.c:157-164](), [demo/glfw_opengl3/main.c:142]()

### UI Definition

Define your UI for each frame:

1. Begin a window with `nk_begin()`
2. Define layout and add widgets
3. End the window with `nk_end()`

```c
if (nk_begin(ctx, "Window Title", nk_rect(50, 50, 230, 250),
             NK_WINDOW_BORDER|NK_WINDOW_MOVABLE|NK_WINDOW_SCALABLE|
             NK_WINDOW_MINIMIZABLE|NK_WINDOW_TITLE))
{
    // Set up layout
    nk_layout_row_static(ctx, 30, 80, 1);
    
    // Add widgets
    if (nk_button_label(ctx, "Button")) {
        // Handle button press
    }
    
    // More layout and widgets...
}
nk_end(ctx);
```

Sources: [Readme.md:67-90](), [demo/sdl_opengl3/main.c:167-198](), [demo/glfw_opengl3/main.c:145-177]()

### Layout System

Nuklear provides several layout methods:

1. `nk_layout_row_static()`: Fixed widget pixel width
2. `nk_layout_row_dynamic()`: Widget width as a ratio of window width
3. `nk_layout_row_begin()` / `nk_layout_row_push()` / `nk_layout_row_end()`: Custom layout

```c
// Fixed widget width
nk_layout_row_static(ctx, 30, 80, 1); // height, width, columns

// Dynamic widget width
nk_layout_row_dynamic(ctx, 30, 2); // height, columns

// Custom widget width
nk_layout_row_begin(ctx, NK_STATIC, 30, 2);
nk_layout_row_push(ctx, 50); // First widget width
nk_layout_row_push(ctx, 130); // Second widget width
nk_layout_row_end(ctx);
```

Sources: [Readme.md:69-88]()

### Common Widgets

Nuklear provides many widgets for building interfaces:

| Widget | Function | Purpose |
|--------|----------|---------|
| Label | `nk_label()` | Display text |
| Button | `nk_button_label()` | Clickable button |
| Checkbox | `nk_checkbox_label()` | Toggle option |
| Radio Button | `nk_option_label()` | Exclusive selection |
| Slider | `nk_slider_float()` | Value adjustment |
| Progress Bar | `nk_progress()` | Show progress |
| Property | `nk_property_int()` | Editable value |
| Color Picker | `nk_color_picker()` | Select color |

Sources: [Readme.md:70-87](), [demo/sdl_opengl3/main.c:174-195](), [demo/glfw_opengl3/main.c:152-174](), [src/nuklear_toggle.c:200-438](), [src/nuklear_slider.c:207-261](), [src/nuklear_progress.c:121-157]()

### Rendering

After defining the UI, render it using the appropriate backend-specific rendering function:

```c
// Clear the screen
glClear(GL_COLOR_BUFFER_BIT);

// Render Nuklear UI
// For SDL OpenGL3:
nk_sdl_render(NK_ANTI_ALIASING_ON, MAX_VERTEX_MEMORY, MAX_ELEMENT_MEMORY);

// For GLFW OpenGL3:
nk_glfw3_render(&glfw, NK_ANTI_ALIASING_ON, MAX_VERTEX_BUFFER, MAX_ELEMENT_BUFFER);

// Swap buffers
SDL_GL_SwapWindow(win); // or glfwSwapBuffers(win);
```

Sources: [demo/sdl_opengl3/main.c:198-229](), [demo/glfw_opengl3/main.c:198-208]()

## Complete Example

Here's a walkthrough of a complete basic example, based on the example in the Nuklear README:

1. **Initialize the context**:
   ```c
   struct nk_context ctx;
   nk_init_fixed(&ctx, calloc(1, MAX_MEMORY), MAX_MEMORY, &font);
   ```

2. **Define variables for widgets**:
   ```c
   enum {EASY, HARD};
   static int op = EASY;
   static float value = 0.6f;
   static int i = 20;
   ```

3. **Create a window and add widgets**:
   ```c
   if (nk_begin(&ctx, "Show", nk_rect(50, 50, 220, 220),
       NK_WINDOW_BORDER|NK_WINDOW_MOVABLE|NK_WINDOW_CLOSABLE)) {
       // Button with fixed width
       nk_layout_row_static(&ctx, 30, 80, 1);
       if (nk_button_label(&ctx, "button")) {
           // Handle button press
       }

       // Radio buttons with dynamic width
       nk_layout_row_dynamic(&ctx, 30, 2);
       if (nk_option_label(&ctx, "easy", op == EASY)) op = EASY;
       if (nk_option_label(&ctx, "hard", op == HARD)) op = HARD;

       // Slider with custom layout
       nk_layout_row_begin(&ctx, NK_STATIC, 30, 2);
       {
           nk_layout_row_push(&ctx, 50);
           nk_label(&ctx, "Volume:", NK_TEXT_LEFT);
           nk_layout_row_push(&ctx, 110);
           nk_slider_float(&ctx, 0, &value, 1.0f, 0.1f);
       }
       nk_layout_row_end(&ctx);
   }
   nk_end(&ctx);
   ```

4. **Render the UI** (backend-specific)

5. **Cleanup when done**:
   ```c
   nk_free(&ctx);
   ```

Sources: [Readme.md:58-91]()

## Key Immediate Mode Concepts

Nuklear uses an immediate mode GUI (IMGUI) approach, which differs from retained mode GUIs in several ways:

| Immediate Mode | Retained Mode |
|----------------|---------------|
| UI is rebuilt every frame | UI elements persist between frames |
| State is stored in the application | State is stored in UI elements |
| Simple procedural API | Object-oriented API |
| Low abstraction | High abstraction |
| More control, less automation | Less control, more automation |

In an immediate mode GUI like Nuklear:

1. You must call widget functions every frame to draw them
2. Widget state is determined by function return values
3. You control the flow of UI code directly
4. There's no event binding or callbacks (beyond simple button presses)

This approach makes Nuklear very flexible and easy to integrate with game loops or other rendering systems.

Sources: [Readme.md:5-12]()

## Memory Management

Nuklear supports multiple memory management approaches:

1. **Default allocator**: Uses standard C library `malloc()` and `free()`
   ```c
   #define NK_INCLUDE_DEFAULT_ALLOCATOR
   ```

2. **Fixed memory allocator**: Uses a pre-allocated chunk of memory
   ```c
   nk_init_fixed(&ctx, memory_chunk, MEMORY_SIZE, &font);
   ```

3. **Custom allocator**: Provides custom allocation functions
   ```c
   nk_init(&ctx, &my_allocator, &font);
   ```

The fixed memory approach is particularly useful for embedded systems or when you need tight control over memory usage.

Sources: [Readme.md:58-60]()

## Common Window Flags

When creating windows with `nk_begin()`, you can specify various flags to control window behavior:

| Flag | Description |
|------|-------------|
| `NK_WINDOW_BORDER` | Draw a border around the window |
| `NK_WINDOW_MOVABLE` | Allow the window to be moved by dragging |
| `NK_WINDOW_SCALABLE` | Allow the window to be resized |
| `NK_WINDOW_CLOSABLE` | Show a close button |
| `NK_WINDOW_MINIMIZABLE` | Show a minimize button |
| `NK_WINDOW_TITLE` | Show a title bar |
| `NK_WINDOW_SCROLL_AUTO_HIDE` | Hide scrollbars when not needed |

You can combine these flags using the bitwise OR operator (`|`).

Sources: [Readme.md:68](), [demo/common/overview.c:9]()

## Important Notes

1. **State persistence**: Since Nuklear is an immediate mode GUI library, you need to manage state (variables) yourself in your application code.

2. **Frame timing**: The entire UI is reconstructed every frame, so your application needs to call all the necessary Nuklear functions each frame.

3. **Backend specifics**: The exact initialization and rendering code will vary depending on which backend (SDL, GLFW, etc.) you're using.

4. **Memory management**: Be careful when using the fixed memory allocator to ensure you allocate enough memory for your UI needs.

5. **Widget behavior**: Many widgets return a boolean value indicating whether they were activated (clicked, changed, etc.) in the current frame.

Sources: [Readme.md:5-12](), [demo/sdl_opengl3/main.c:154-229](), [demo/glfw_opengl3/main.c:138-208]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- clib.json
- nuklear.h
- src/CHANGELOG
- src/nuklear.h
- src/nuklear_buffer.c
- src/nuklear_color.c
- src/nuklear_combo.c
- src/nuklear_contextual.c
- src/nuklear_draw.c
- src/nuklear_font.c
- src/nuklear_internal.h
- src/nuklear_knob.c
- src/nuklear_layout.c
- src/nuklear_panel.c
- src/nuklear_popup.c
- src/nuklear_property.c
- src/nuklear_selectable.c
- src/nuklear_string.c
- src/nuklear_style.c
- src/nuklear_text.c
- src/nuklear_tooltip.c
- src/nuklear_tree.c
- src/nuklear_widget.c
- src/nuklear_window.c

</details>



This document describes the fundamental architecture of the Nuklear immediate mode GUI library, explaining its core components and how they interact to create a flexible, lightweight UI system. For information about specific subsystems like memory management or font handling, see [Memory Management](#3.1) and [Font System](#5).

## Overview

Nuklear is designed as a minimal, immediate mode GUI toolkit written in ANSI C with no dependencies. The library uses "immediate mode" rather than "retained mode," which means the entire UI state is rebuilt every frame rather than stored persistently. This approach simplifies state management and leads to a more direct UI creation process.

```mermaid
graph TD
    A["Application Code"] --> B["nk_context"]
    B --> C["Input Processing"]
    B --> D["Window Management"]
    B --> E["Widget System"]
    B --> F["Layout System"]
    B --> G["Drawing Command Generation"]
    G --> H["Backend Renderer<br>(User-provided)"]
    
    classDef core fill:#f9f9f9,stroke:#333,stroke-width:1px
    class B,C,D,E,F,G core
```

Sources: nuklear.h:541-607, nuklear.h:713-777

## Core Components

### Context (nk_context)

The `nk_context` structure is the central hub of Nuklear's architecture. It contains all the state required for UI operations and must be passed to nearly every function in the library.

```mermaid
graph TD
    A["nk_context"] --> B["Memory Allocators"]
    A --> C["Input State"]
    A --> D["Style Configuration"]
    A --> E["Window List"]
    A --> F["Command Buffer"]
    A --> G["Draw List"]
    A --> H["Text Edit State"]
    
    E --> E1["Active Window"]
    E --> E2["Window Stack"]
    
    F --> F1["Drawing Commands"]
```

Sources: nuklear.h:541-692, nuklear_internal.h:182-191

The context initialization is a critical first step when using Nuklear:

```mermaid
sequenceDiagram
    participant App as Application 
    participant Ctx as nk_context
    
    App->>Ctx: nk_init_xxx(&ctx, ...)
    Note over Ctx: Context initialized with<br>memory allocators and font
    
    loop Each Frame
        App->>Ctx: nk_input_begin(&ctx)
        App->>Ctx: Process Input (nk_input_xxx)
        App->>Ctx: nk_input_end(&ctx)
        
        App->>Ctx: Define UI (nk_begin, widgets, nk_end)
        Ctx->>App: Return drawing commands
        
        App->>Ctx: nk_clear(&ctx)
    end
    
    App->>Ctx: nk_free(&ctx)
```

Sources: nuklear.h:580-692, nuklear.h:713-956

### Memory Management

Nuklear offers flexible memory management through multiple allocation strategies:

1. **Default allocator**: Uses standard C library functions (malloc/free)
2. **Fixed memory**: Uses a single pre-allocated block of memory
3. **Custom allocator**: Uses user-provided allocation functions
4. **Custom buffer**: Uses separate buffers for commands and UI state

```mermaid
graph TD
    A["Memory Management Options"] --> B["Default Allocator<br>(malloc/free)"]
    A --> C["Fixed Memory<br>(Single Block)"]
    A --> D["Custom Allocator<br>(User Callbacks)"]
    A --> E["Separate Command/State Buffers"]
    
    B --> F["nk_init_default()"]
    C --> G["nk_init_fixed()"]
    D --> H["nk_init()"]
    E --> I["nk_init_custom()"]
```

Sources: nuklear.h:598-665, nuklear_buffer.c:9-30

### Input System

The input system collects and manages user interactions:

```mermaid
graph LR
    A["Input System"] --> B["Mouse Input<br>(Position, Buttons)"]
    A --> C["Keyboard Input<br>(Keys, Modifiers)"]
    A --> D["Text Input<br>(UTF-8 Characters)"]
    A --> E["Scroll Input"]
    
    B --> F["nk_input_motion()"]
    B --> G["nk_input_button()"]
    C --> H["nk_input_key()"]
    D --> I["nk_input_char()"]
    D --> J["nk_input_unicode()"]
    E --> K["nk_input_scroll()"]
```

Sources: nuklear.h:776-956, nuklear_widget.c:68-111

### Window & Panel System

Nuklear uses a hierarchical window and panel system:

```mermaid
graph TD
    A["nk_context"] --> B["Window List"]
    B --> C["Window 1 (nk_window)"]
    B --> D["Window 2 (nk_window)"]
    B --> E["Window N..."]
    
    C --> F["Layout (nk_panel)"]
    F --> G["Panels"]
    F --> H["Rows"]
    
    C --> I["Command Buffer"]
    C --> J["Tables (State Storage)"]
    C --> K["Popup Windows"]
```

Sources: nuklear_window.c:9-140, nuklear_panel.c:9-205

Windows contain state, content, and layout information. They're created with `nk_begin()` or specialized functions like `nk_popup_begin()`. Panels are sub-divisions within windows that handle layout and clipping.

### Widget & Layout System

The widget system provides UI elements, while the layout system positions them:

```mermaid
graph TD
    A["Widget System"] --> B["Basic Widgets<br>(Button, Label, etc.)"]
    A --> C["Composite Widgets<br>(Combo, Popup, etc.)"]
    A --> D["Input Widgets<br>(Slider, Edit, etc.)"]
    
    E["Layout System"] --> F["Row-based Layouts"]
    E --> G["Dynamic Layouts"]
    E --> H["Static Layouts"]
    E --> I["Free Layouts (Space)"]
    
    F --> F1["nk_layout_row_xxx()"]
    G --> G1["nk_layout_row_dynamic()"]
    H --> H1["nk_layout_row_static()"]
    I --> I1["nk_layout_space_xxx()"]
```

Sources: nuklear_layout.c:9-136, nuklear_widget.c:9-67

### Drawing System

The drawing system converts UI elements to rendering commands:

```mermaid
graph LR
    A["UI Elements"] --> B["Command Generation"]
    B --> C["Command Buffer"]
    C --> D["Backend-specific Conversion"]
    D --> E["Backend Rendering"]
    
    C --> C1["nk_command_xxx"]
    D --> D1["User-provided Renderer"]
```

Sources: nuklear_draw.c:9-34

## Execution Flow

The execution flow in Nuklear follows a consistent pattern:

```mermaid
sequenceDiagram
    participant App as Application
    participant Ctx as nk_context
    participant Win as Windows
    participant Wid as Widgets
    participant Draw as Drawing
    
    App->>Ctx: Initialize (nk_init_xxx)
    
    loop Each Frame
        App->>Ctx: nk_input_begin()
        App->>Ctx: Process Input Events
        App->>Ctx: nk_input_end()
        
        App->>Win: nk_begin("Window Title", bounds, flags)
        
        loop Window Content
            App->>Win: nk_layout_row_xxx()
            App->>Wid: Widget Functions (nk_button, nk_slider, etc.)
            Note over Wid: Command Buffer Updated
        end
        
        App->>Win: nk_end()
        
        App->>Draw: Render Commands (backend-specific)
        
        App->>Ctx: nk_clear()
    end
    
    App->>Ctx: nk_free()
```

Sources: nuklear.h:580-692, nuklear.h:713-956

### Key Architectural Patterns

1. **Command Pattern**: UI elements generate drawing commands that are collected and executed later
2. **Immediate Mode**: The entire UI is redefined each frame
3. **Single Owner**: The context owns all state
4. **Factory Functions**: Functions like `nk_begin()` act as factories creating windows and panels
5. **Builder Pattern**: UI is built incrementally with each function call adding to the command buffer

```mermaid
graph TD
    A["Application Loop"] --> B["Input Phase<br>(nk_input_xxx)"]
    B --> C["Layout Phase<br>(nk_layout_xxx)"]
    C --> D["Widget Phase<br>(nk_xxx widget functions)"]
    D --> E["Command Generation<br>(internal to widgets)"]
    E --> F["Command Buffer"]
    F --> G["Backend Rendering<br>(user-provided)"]
    G --> A
```

Sources: nuklear.h:580-692, nuklear.h:713-956

## Memory Structure

Nuklear's memory allocation strategy is designed to be flexible:

```mermaid
graph TD
    A["nk_context"] --> B["Command Buffer<br>(Drawing Commands)"]
    A --> C["Memory Pool<br>(Windows, Panels, Tables)"]
    
    B --> D["Buffer Allocator<br>(nk_allocator)"]
    C --> E["Pool Allocator<br>(nk_allocator)"]
    
    D --> F["Fixed/Dynamic/Custom"]
    E --> G["Fixed/Dynamic/Custom"]
```

Sources: nuklear.h:510-520, nuklear_buffer.c:9-30

## Advanced Features

Nuklear includes several advanced architectural features:

1. **Hash-based State Storage**: Uses string hashing for efficient state lookup
2. **Clipping System**: Handles visibility and content overflow
3. **Custom Styling**: Extensive style configuration with fallbacks
4. **Font System**: Supports custom font rendering and scaling
5. **Backend Agnosticism**: Drawing commands are designed for translation to any rendering backend

```mermaid
graph TD
    A["Core Architecture"] --> B["Configuration Macros<br>(Feature Toggles)"]
    A --> C["Extension Points<br>(Callbacks/Plugins)"]
    A --> D["Memory Management<br>(Allocation Strategies)"]
    A --> E["Drawing Commands<br>(Backend Translation)"]
```

Sources: nuklear.h:81-194, nuklear.h:510-520

## Code to Architecture Mapping

| Core Concept | Primary Structures | Key Functions |
|--------------|-------------------|---------------|
| Context | `nk_context` | `nk_init_xxx()`, `nk_clear()`, `nk_free()` |
| Memory | `nk_buffer`, `nk_allocator` | `nk_buffer_init()`, `nk_buffer_alloc()` |
| Input | `nk_input` | `nk_input_begin()`, `nk_input_motion()`, `nk_input_end()` |
| Windows | `nk_window` | `nk_begin()`, `nk_end()` |
| Panels | `nk_panel` | `nk_panel_begin()`, `nk_panel_end()` |
| Layout | `nk_row_layout` | `nk_layout_row_xxx()` |
| Widgets | Various | `nk_button()`, `nk_slider()`, etc. |
| Drawing | `nk_command_buffer` | `nk_draw_xxx()` |
| Style | `nk_style` | `nk_style_xxx()` |

Sources: nuklear.h:234-317, nuklear_internal.h:160-172

## Conclusion

Nuklear's core architecture is designed around simplicity, flexibility, and minimalism. Its immediate mode approach eliminates much of the complexity found in traditional retained-mode GUI libraries, while still providing a comprehensive set of features. The architecture's clean separation between UI definition, command generation, and rendering allows Nuklear to work across many platforms and rendering backends.

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Readme.md
- nuklear.h
- src/CHANGELOG
- src/nuklear.h

</details>



Nuklear provides a flexible memory management system that allows developers to control exactly how memory is allocated and freed throughout the GUI lifecycle. This page covers the different memory allocation strategies available, how to configure them, and best practices for optimizing memory usage within the Nuklear library.

For information about buffer management, which builds on these memory allocation primitives, see [Drawing System](#3.3).

## Overview of Memory Management Options

Nuklear offers four distinct memory management strategies, each with different tradeoffs between simplicity, performance, and control:

```mermaid
flowchart TD
    A["Memory Management\nStrategies"]
    A --> B["Standard Library\n(malloc/free)"]
    A --> C["Fixed Memory Block"]
    A --> D["Custom Allocator"]
    A --> E["Dual Buffer System"]
    
    B --> B1["Simple to use"]
    B --> B2["Automatic management"]
    B --> B3["#define NK_INCLUDE_DEFAULT_ALLOCATOR"]
    
    C --> C1["Complete memory control"]
    C --> C2["No dynamic allocation"]
    C --> C3["Best for embedded systems"]
    
    D --> D1["Custom allocation callbacks"]
    D --> D2["Memory monitoring/tracking"]
    D --> D3["Custom memory pools"]
    
    E --> E1["Separate command buffer"]
    E --> E2["Separate layout buffer"]
    E --> E3["Fine-grained control"]
```

Sources: [nuklear.h:542-665](), [Readme.md:1-126]()

## Memory Allocator Structure

At the core of Nuklear's memory management is the `nk_allocator` struct, which defines a memory allocation interface with callbacks for allocation and deallocation operations:

```mermaid
classDiagram
    class nk_allocator {
        nk_handle userdata
        nk_plugin_alloc alloc
        nk_plugin_free free
    }
    
    class nk_handle {
        void* ptr
        int id
    }
    
    class nk_plugin_alloc {
        <<function>>
        void*(nk_handle, void* old, nk_size)
    }
    
    class nk_plugin_free {
        <<function>>
        void(nk_handle, void* old)
    }
    
    nk_allocator --> nk_handle
    nk_allocator --> nk_plugin_alloc
    nk_allocator --> nk_plugin_free
```

Sources: [nuklear.h:510-520](), [nuklear.h:516-520]()

## Initialization Methods

Nuklear provides several initialization functions to set up different memory management strategies:

| Function | Description | Use Case |
|----------|-------------|----------|
| `nk_init_default` | Uses standard C library allocation functions (malloc/free) | Simple applications where memory management isn't critical |
| `nk_init_fixed` | Uses a single fixed-size memory block | Resource-constrained environments or when precise memory control is needed |
| `nk_init` | Uses custom allocator callbacks | Applications requiring custom memory management, tracking, or pools |
| `nk_init_custom` | Uses two separate buffers for commands and UI state | Advanced use cases requiring separate management of draw commands vs. UI state |

Sources: [nuklear.h:582-665]()

## Memory Initialization Flow

The following diagram shows the typical flow of initializing memory in a Nuklear application:

```mermaid
sequenceDiagram
    participant App as Application
    participant NK as Nuklear Context
    participant Alloc as Memory Allocator
    
    Note over App,NK: Standard Library Allocation
    App->>NK: nk_init_default(&ctx, &font)
    NK->>Alloc: Internal malloc/free usage
    
    Note over App,NK: Fixed Memory Block
    App->>App: buffer = allocate_memory(MAX_SIZE)
    App->>NK: nk_init_fixed(&ctx, buffer, MAX_SIZE, &font)
    NK->>NK: Internal memory management
    
    Note over App,NK: Custom Allocator
    App->>App: allocator.userdata = custom_data
    App->>App: allocator.alloc = custom_alloc_func
    App->>App: allocator.free = custom_free_func
    App->>NK: nk_init(&ctx, &allocator, &font)
    NK->>Alloc: custom_alloc_func(custom_data, size)
    NK->>Alloc: custom_free_func(custom_data, ptr)
    
    Note over App,NK: Dual Buffer System
    App->>App: cmds = nk_buffer_init(...)
    App->>App: pool = nk_buffer_init(...)
    App->>NK: nk_init_custom(&ctx, cmds, pool, &font)
    NK->>NK: Separate buffer management
```

Sources: [nuklear.h:582-665](), [Readme.md:57-61]()

## Fixed Memory Allocation Example

The fixed memory allocation approach is particularly useful for embedded systems or applications with strict memory requirements:

```mermaid
graph LR
    A["Application"] --> B["Fixed Memory Block\n(e.g., 64KB)"]
    B --> C["Nuklear Context"]
    C --> D["Command Buffer\nRegion"]
    C --> E["Window/Panel\nRegion"]
    C --> F["State Tables\nRegion"]
    
    style A fill:#f5f5f5,stroke:#333
    style B fill:#f5f5f5,stroke:#333
    style C fill:#f5f5f5,stroke:#333
    style D fill:#f5f5f5,stroke:#333
    style E fill:#f5f5f5,stroke:#333
    style F fill:#f5f5f5,stroke:#333
```

Sources: [nuklear.h:601-625](), [Readme.md:57-61]()

## Custom Memory Allocator Implementation

When implementing a custom allocator, you need to provide functions that match these prototypes:

```c
void* custom_alloc(nk_handle handle, void *old, nk_size size);
void custom_free(nk_handle handle, void *old);
```

The custom allocator pattern allows for memory tracking, specialized allocation strategies, or integration with existing memory management systems.

Sources: [nuklear.h:510-520](), [nuklear.h:627-645]()

## Memory Management Lifecycle

Memory in Nuklear follows a specific lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Initialization
    Initialization --> Active
    Active --> Cleanup
    Cleanup --> [*]
    
    state Initialization {
        [*] --> SelectStrategy
        SelectStrategy --> Default : nk_init_default
        SelectStrategy --> Fixed : nk_init_fixed
        SelectStrategy --> Custom : nk_init
        SelectStrategy --> DualBuffer : nk_init_custom
        Default --> [*]
        Fixed --> [*]
        Custom --> [*]
        DualBuffer --> [*]
    }
    
    state Active {
        [*] --> FrameAllocations
        FrameAllocations --> FrameCleanup : nk_clear
        FrameCleanup --> FrameAllocations
        FrameCleanup --> [*]
    }
    
    state Cleanup {
        [*] --> FreeResources : nk_free
        FreeResources --> [*]
    }
```

Sources: [nuklear.h:666-692](), [nuklear.h:541-665]()

## Memory Management in Context

The memory management system is a fundamental component of the Nuklear architecture, interacting with windows, input, widgets, and the drawing system:

```mermaid
graph TD
    A["Application"] --> B["Nuklear Context (nk_context)"]
    B --> C["Memory Management"]
    B --> D["Window Management"]
    B --> E["Input System"]
    B --> F["Widget System"]
    
    C --> G["Allocator (nk_allocator)"]
    C --> H["Command Buffer"]
    C --> I["Window/Panel Pool"]
    
    G --> G1["Standard Library Allocator"]
    G --> G2["Fixed Memory Allocator"]
    G --> G3["Custom Allocator"]
    
    D --> H
    F --> H
    
    H --> J["Backend Renderer"]
```

Sources: [nuklear.h:457-469](), [nuklear.h:516-520]()

## Memory Management Flags

Nuklear provides several compile-time flags to control memory management behavior:

| Flag | Description |
|------|-------------|
| `NK_INCLUDE_DEFAULT_ALLOCATOR` | Includes standard library allocator (malloc/free) |
| `NK_BUFFER_DEFAULT_INITIAL_SIZE` | Initial size for buffers when using default allocator |
| `NK_ZERO_COMMAND_MEMORY` | Zeroes memory for each draw command (useful for comparing buffers) |
| `NK_INCLUDE_FIXED_TYPES` | Include fixed-size types (uint32_t, etc.) for consistent memory layout |
| `NK_INCLUDE_STANDARD_IO` | Include standard I/O functions |

Sources: [nuklear.h:92-115](), [nuklear.h:134-144]()

## Best Practices

1. **Choose the right memory strategy for your needs**:
   - Default allocator for simplicity in desktop applications
   - Fixed memory for embedded systems or predictable memory usage
   - Custom allocator for specialized memory management requirements

2. **Optimize buffer sizes**:
   - Start with a reasonable estimate and adjust based on profiling
   - Avoid frequent reallocations by choosing appropriate initial sizes

3. **Consider memory fragmentation**:
   - Fixed memory allocation can help avoid fragmentation
   - Custom allocators can implement strategies to minimize fragmentation

4. **Memory optimization for redrawing**:
   - Use `NK_ZERO_COMMAND_MEMORY` to optimize for conditional redrawing
   - Only redraw when content changes to reduce memory operations

5. **Clean up properly**:
   - Always call `nk_clear` at the end of each frame
   - Call `nk_free` when shutting down

Sources: [nuklear.h:1071-1122](), [Readme.md:30-45]()

## Examples

### Standard Library Allocation

```c
struct nk_context ctx;
if (nk_init_default(&ctx, &font)) {
    // Nuklear is now using malloc/free internally
    // ... use Nuklear ...
    nk_free(&ctx);
}
```

### Fixed Memory Allocation

```c
struct nk_context ctx;
void *memory = calloc(1, MAX_MEMORY);
if (nk_init_fixed(&ctx, memory, MAX_MEMORY, &font)) {
    // Nuklear manages memory internally within the provided block
    // ... use Nuklear ...
    nk_free(&ctx);
    free(memory); // Free the original block
}
```

### Custom Allocator

```c
struct nk_context ctx;
struct nk_allocator allocator;
allocator.userdata.ptr = &my_allocator;
allocator.alloc = my_custom_alloc;
allocator.free = my_custom_free;
if (nk_init(&ctx, &allocator, &font)) {
    // Nuklear uses custom allocator
    // ... use Nuklear ...
    nk_free(&ctx);
}
```

Sources: [nuklear.h:582-645](), [Readme.md:57-61]()

## Memory Optimization Example for Reduced Drawing

This example demonstrates optimizing for redrawing only when content changes:

```c
#define NK_ZERO_COMMAND_MEMORY
#include "nuklear.h"

// Setup
struct nk_context ctx;
void *last = calloc(1, MEMORY_SIZE);
void *buf = calloc(1, MEMORY_SIZE);
nk_init_fixed(&ctx, buf, MEMORY_SIZE, &font);

// Main loop
while (1) {
    // ... input and UI code ...
    
    // Check if command buffer has changed
    void *cmds = nk_buffer_memory(&ctx.memory);
    if (memcmp(cmds, last, ctx.memory.allocated)) {
        // Only redraw if content has changed
        memcpy(last, cmds, ctx.memory.allocated);
        // ... draw commands ...
    }
    nk_clear(&ctx);
}
```

Sources: [nuklear.h:1071-1122]()

By providing these flexible memory management options, Nuklear enables efficient GUI development across a wide range of platforms and requirements, from resource-constrained embedded systems to full-featured desktop applications.

---

# Page: Event Handling

# Event Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demo/common/overview.c
- demo/common/style.c
- demo/glfw_opengl2/main.c
- demo/glfw_opengl3/main.c
- demo/sdl_opengl2/main.c
- demo/sdl_opengl3/main.c
- demo/x11_opengl2/main.c
- demo/x11_opengl3/main.c
- nuklear.h
- src/CHANGELOG
- src/nuklear.h
- src/nuklear_button.c
- src/nuklear_chart.c
- src/nuklear_input.c
- src/nuklear_progress.c
- src/nuklear_slider.c
- src/nuklear_toggle.c

</details>



This page describes how Nuklear processes input events and converts them into widget interactions. The Nuklear library uses an immediate mode GUI approach where the application feeds platform-specific input events to Nuklear, which then uses this information when determining widget states during rendering.

## Input System Overview

Nuklear's event handling system abstracts away platform-specific input details, allowing the same core code to work across different platforms and backends. The system follows a clear input processing cycle for each frame.

```mermaid
flowchart TD
    A["Application Event Loop"] --> B["Input Begin (nk_input_begin)"]
    B --> C["Process Platform Events"]
    C --> D["Input End (nk_input_end)"]
    D --> E["UI Definition and Rendering"]
    E --> B
    
    C -->|"Mouse Move"| F["nk_input_motion()"]
    C -->|"Mouse Button"| G["nk_input_button()"]
    C -->|"Key Press/Release"| H["nk_input_key()"]
    C -->|"Text Input"| I["nk_input_char()"]
    C -->|"Scrolling"| J["nk_input_scroll()"]
    
    style B fill:#f5f5f5
    style D fill:#f5f5f5
    style F fill:#f5f5f5 
    style G fill:#f5f5f5
    style H fill:#f5f5f5
    style I fill:#f5f5f5
    style J fill:#f5f5f5
```

Sources:
- [nuklear.h:713-775]()
- [nuklear_input.c:9-43]()
- [demo/sdl_opengl3/main.c:158-164]()
- [demo/glfw_opengl3/main.c:140-142]()

## Input State Management

Nuklear maintains the current input state in the `nk_input` structure within the `nk_context`. This structure keeps track of mouse position, button states, keyboard keys, text input, and scroll values.

```mermaid
classDiagram
    class nk_context {
        nk_input input
    }
    
    class nk_input {
        nk_mouse mouse
        nk_keyboard keyboard
    }
    
    class nk_mouse {
        nk_vec2 pos
        nk_vec2 prev
        nk_vec2 delta
        nk_vec2 scroll_delta
        nk_mouse_button buttons[NK_BUTTON_MAX]
        nk_bool grabbed
        nk_bool ungrab
        nk_bool grab
    }
    
    class nk_keyboard {
        nk_key keys[NK_KEY_MAX]
        char text[NK_INPUT_MAX]
        int text_len
    }
    
    nk_context --> nk_input
    nk_input --> nk_mouse
    nk_input --> nk_keyboard
```

Sources:
- [nuklear.h:777-811]()
- [nuklear_input.c:9-43]()

## Input Lifecycle

The input handling process follows a specific lifecycle that must be adhered to for proper event processing:

```mermaid
sequenceDiagram
    participant App as Application
    participant NK as Nuklear Context
    participant Input as nk_input
    
    App->>NK: nk_input_begin()
    activate NK
    NK->>Input: Reset clicked states
    NK->>Input: Reset text buffer
    NK->>Input: Store previous mouse position
    deactivate NK
    
    loop For each platform event
        App->>NK: nk_input_motion(), nk_input_button(), etc.
        activate NK
        NK->>Input: Update input state
        deactivate NK
    end
    
    App->>NK: nk_input_end()
    activate NK
    NK->>Input: Finalize input state
    deactivate NK
    
    Note over App, Input: UI Definition Phase
    
    loop For each UI widget
        App->>NK: Widget API calls (buttons, sliders, etc.)
        activate NK
        NK->>Input: Query input state
        NK->>NK: Determine widget state and behavior
        NK-->>App: Return widget interactions
        deactivate NK
    end
```

Sources:
- [nuklear.h:776-956]()
- [nuklear_input.c:9-43]()
- [demo/sdl_opengl3/main.c:158-164]()
- [demo/glfw_opengl3/main.c:140-142]()

## Input Processing Functions

Nuklear provides several functions for feeding different types of input events:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `nk_input_begin` | Starts the input processing for a frame | `struct nk_context *ctx` |
| `nk_input_motion` | Reports mouse cursor position | `struct nk_context *ctx, int x, int y` |
| `nk_input_key` | Reports key press/release events | `struct nk_context *ctx, enum nk_keys key, nk_bool down` |
| `nk_input_button` | Reports mouse button events | `struct nk_context *ctx, enum nk_buttons btn, int x, int y, nk_bool down` |
| `nk_input_scroll` | Reports scrolling events | `struct nk_context *ctx, struct nk_vec2 val` |
| `nk_input_char` | Adds a single ASCII character | `struct nk_context *ctx, char c` |
| `nk_input_glyph` | Adds a UTF-8 character | `struct nk_context *ctx, const nk_glyph g` |
| `nk_input_unicode` | Adds a Unicode codepoint | `struct nk_context *ctx, nk_rune unicode` |
| `nk_input_end` | Finalizes input processing | `struct nk_context *ctx` |

Sources:
- [nuklear.h:820-943]()
- [nuklear_input.c:9-141]()

## Widget Input Behavior

Widgets query the input state to determine their behavior. For example, a button checks if the mouse is hovering over it and if the mouse button was clicked within its bounds.

```mermaid
flowchart TD
    A["nk_button_label() called"] --> B["Widget layout space allocated"]
    B --> C["nk_button_behavior() called"]
    
    C --> D["Query input state\n- Is mouse hovering?\n- Is mouse button down?\n- Was mouse clicked in rect?"]
    D --> E["Determine widget state\n- NK_WIDGET_STATE_INACTIVE\n- NK_WIDGET_STATE_HOVERED\n- NK_WIDGET_STATE_ACTIVE"]
    E --> F["Draw button with appropriate state"]
    F --> G["Return whether button was activated"]
    
    style C fill:#f5f5f5
    style D fill:#f5f5f5
    style E fill:#f5f5f5
```

Each widget type has its own behavior function that defines how it reacts to input:

- Buttons: `nk_button_behavior()`
- Toggles/Checkboxes: `nk_toggle_behavior()`
- Sliders: `nk_slider_behavior()`
- Progress bars: `nk_progress_behavior()`

Sources:
- [nuklear_button.c:75-101]()
- [nuklear_toggle.c:9-23]()
- [nuklear_slider.c:9-49]()
- [nuklear_progress.c:9-38]()

## Input Query Functions

Nuklear provides functions to query the input state for common interactions:

| Function | Purpose |
|----------|---------|
| `nk_input_has_mouse_click` | Checks if a mouse button was clicked |
| `nk_input_has_mouse_click_in_rect` | Checks if a mouse button was clicked in a rectangle |
| `nk_input_is_mouse_click_in_rect` | Checks if a mouse button was clicked and released in a rectangle |
| `nk_input_is_mouse_hovering_rect` | Checks if the mouse is hovering over a rectangle |
| `nk_input_is_mouse_down` | Checks if a mouse button is currently pressed |
| `nk_input_is_mouse_pressed` | Checks if a mouse button was just pressed |
| `nk_input_is_mouse_released` | Checks if a mouse button was just released |
| `nk_input_is_key_pressed` | Checks if a key was just pressed |
| `nk_input_is_key_released` | Checks if a key was just released |
| `nk_input_is_key_down` | Checks if a key is currently pressed |

Sources:
- [nuklear_input.c:142-290]()

## Platform Integration

To integrate Nuklear with your platform, you need to:

1. Initialize the Nuklear context
2. Begin input processing at the start of each frame
3. Translate platform-specific events to Nuklear input calls
4. End input processing
5. Define and render your UI

Here's how it looks in practice for SDL:

```mermaid
sequenceDiagram
    participant App as Application
    participant SDL as SDL Events
    participant NK as Nuklear
    
    loop Each Frame
        App->>NK: nk_input_begin(ctx)
        App->>SDL: SDL_PollEvent(&evt)
        loop For each event
            SDL-->>App: Return event
            App->>NK: nk_sdl_handle_event(&evt)
            Note right of NK: Translates SDL events to Nuklear input
        end
        App->>NK: nk_input_end(ctx)
        
        App->>NK: Define UI (nk_begin, widget calls, nk_end)
        NK-->>App: Return widget states
        
        App->>NK: nk_sdl_render()
        App->>SDL: SDL_GL_SwapWindow()
    end
```

The platform-specific backend translates native events to Nuklear input calls. For example, an SDL mouse motion event would be translated to a call to `nk_input_motion()`.

Sources:
- [demo/sdl_opengl3/main.c:158-164]()
- [demo/glfw_opengl3/main.c:140-142]()
- [demo/x11_opengl3/main.c:273-281]()

## Special Configuration Options

Nuklear provides several configuration options that affect input handling:

| Option | Description |
|--------|-------------|
| `NK_KEYSTATE_BASED_INPUT` | For platforms that report key state rather than key events |
| `NK_BUTTON_TRIGGER_ON_RELEASE` | Makes buttons trigger when released rather than when pressed |
| `NK_INPUT_MAX` | Maximum number of bytes for text input in a single frame (default: 16) |

Sources:
- [nuklear.h:111-112]()
- [nuklear.h:246-248]()
- [nuklear_input.c:63-69]()
- [nuklear_button.c:89-93]()

## Event Handling Flow

The complete event handling flow in Nuklear illustrates how input events propagate through the system and affect widget states:

```mermaid
flowchart TB
    A["Platform Event\n(mouse, keyboard, etc.)"] --> B["Application Event Loop"]
    B --> C["nk_input_begin()"]
    C --> D["Platform Event Translation"]
    D --> E["nk_input_motion()\nnk_input_button()\nnk_input_key()\netc."]
    E --> F["nk_input_end()"]
    
    F --> G["UI Definition Phase"]
    G --> H["Widget Behavior Functions"]
    H --> I["Input State Queries"]
    I --> J["Widget State Updates"]
    J --> K["Widget Visual Rendering"]
    
    L["nk_input Structure"] -.-> I
    
    style C fill:#f5f5f5
    style E fill:#f5f5f5
    style F fill:#f5f5f5
    style H fill:#f5f5f5
    style I fill:#f5f5f5
    style L fill:#f5f5f5
```

Sources:
- [nuklear.h:713-775]()
- [nuklear_input.c:9-290]()
- [nuklear_button.c:75-101]()
- [nuklear_toggle.c:9-23]()
- [demo/sdl_opengl3/main.c:158-164]()

## Best Practices

When working with Nuklear's event handling system:

1. Always call `nk_input_begin()` at the start of the frame and `nk_input_end()` after processing all events
2. Process all platform events before defining your UI
3. Be aware that Nuklear processes input in immediate mode - events are evaluated when a widget is defined, not stored for later processing
4. For text input, use the appropriate function based on your character encoding (`nk_input_char()`, `nk_input_glyph()`, or `nk_input_unicode()`)
5. If you need to modify how widgets respond to input (e.g., buttons triggering on press vs. release), use the appropriate configuration options

Sources:
- [nuklear.h:713-775]()
- [src/CHANGELOG:25-30]()
- [nuklear_button.c:89-93]()
- [nuklear_input.c:63-69]()

---

# Page: Drawing System

# Drawing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demo/glfw_opengl2/main.c
- demo/glfw_opengl3/main.c
- demo/sdl_opengl2/main.c
- demo/sdl_opengl3/main.c
- demo/x11_opengl2/main.c
- demo/x11_opengl3/main.c
- nuklear.h
- src/CHANGELOG
- src/nuklear.h
- src/nuklear_buffer.c
- src/nuklear_color.c
- src/nuklear_combo.c
- src/nuklear_draw.c
- src/nuklear_font.c
- src/nuklear_internal.h
- src/nuklear_layout.c
- src/nuklear_popup.c
- src/nuklear_string.c
- src/nuklear_style.c
- src/nuklear_widget.c
- src/nuklear_window.c

</details>



The Nuklear Drawing System is responsible for translating high-level UI widget descriptions into rendering commands that can be processed by various graphics backends. This system serves as the bridge between Nuklear's immediate mode UI logic and the actual rendering of UI elements on screen. Unlike direct rendering libraries, Nuklear separates the description of what to draw from the actual drawing implementation, allowing it to work across different graphics APIs and platforms.

For information about the layout system that positions elements before drawing, see [Layout System](#4.1).

## Overview

The drawing system in Nuklear follows a command buffer architecture. Instead of immediately rendering UI elements when they are defined, Nuklear accumulates drawing commands in a buffer. At the end of each frame, these commands are processed by a backend-specific renderer, which translates them into API-specific calls (OpenGL, DirectX, etc.).

```mermaid
flowchart TD
    A["Application Code"] --> B["Nuklear Context (nk_context)"]
    B --> C["Widget System"]
    C --> D["Drawing Commands (nk_command_buffer)"]
    D --> E["Backend Renderer"]
    E --> F["Graphics API (OpenGL, DirectX, etc.)"]
    
    subgraph "Drawing System"
        D
        G["Command Types"]
        D --- G
        G --> G1["Shapes (rect, circle, etc.)"]
        G --> G2["Text"]
        G --> G3["Images"]
        G --> G4["Custom"]
    end
```

Sources: [nuklear.h:736-753](), [src/nuklear_draw.c:9-54]()

## Command Buffer Architecture

The command buffer is the core of Nuklear's drawing system. It stores a sequence of drawing commands that describe what should be rendered on screen.

### Command Structure

All drawing commands derive from a base command structure and are stored sequentially in memory.

```mermaid
classDiagram
    class nk_command {
        enum nk_command_type type
        struct nk_rect clip
    }
    
    class nk_command_line {
        struct nk_command header
        float line_thickness
        struct nk_vec2i begin
        struct nk_vec2i end
        struct nk_color color
    }
    
    class nk_command_rect {
        struct nk_command header
        ushort rounding
        ushort line_thickness
        short x, y
        ushort w, h
        struct nk_color color
    }
    
    class nk_command_text {
        struct nk_command header
        const struct nk_user_font* font
        struct nk_color background
        struct nk_color foreground
        short x, y
        ushort w, h
        float height
        int length
        char string[1]
    }
    
    nk_command <|-- nk_command_line
    nk_command <|-- nk_command_rect
    nk_command <|-- nk_command_text
```

Sources: [nuklear.h:3051-3270](), [src/nuklear_draw.c:35-54]()

### Command Buffer Operations

The command buffer provides operations for initializing, pushing commands, and processing the buffer:

1. **Initialization**: Setting up a new command buffer with `nk_command_buffer_init`
2. **Pushing Commands**: Adding new drawing commands with `nk_command_buffer_push`
3. **Reset**: Clearing the buffer with `nk_command_buffer_reset`

```mermaid
sequenceDiagram
    participant App as Application
    participant Ctx as Nuklear Context
    participant CB as Command Buffer
    participant Backend as Backend Renderer
    
    App->>Ctx: nk_begin(ctx, "Window", rect, flags)
    Ctx->>CB: nk_command_buffer_init(&win->buffer)
    App->>Ctx: Define widgets (buttons, labels, etc.)
    Ctx->>CB: nk_xxx_yyy (e.g., nk_stroke_line, nk_fill_rect)
    Note over CB: Commands accumulated
    App->>Ctx: nk_end(ctx)
    App->>Backend: Process commands (e.g., nk_sdl_render)
    Backend->>CB: Iterate through commands
    Backend->>App: Render to screen
    App->>Ctx: nk_clear(ctx)
    Ctx->>CB: nk_command_buffer_reset(buffer)
```

Sources: [src/nuklear_draw.c:9-54](), [nuklear.h:1816-1868]()

## Drawing Commands

Nuklear provides a comprehensive set of drawing primitives that cover most UI needs. These commands are accessible through the public API and internally add appropriate commands to the command buffer.

### Basic Shape Commands

| Command | Description | Signature |
|---------|-------------|-----------|
| `nk_stroke_line` | Draws a line outline | `void nk_stroke_line(struct nk_command_buffer *b, float x0, float y0, float x1, float y1, float line_thickness, struct nk_color c)` |
| `nk_stroke_rect` | Draws a rectangle outline | `void nk_stroke_rect(struct nk_command_buffer *b, struct nk_rect rect, float rounding, float line_thickness, struct nk_color c)` |
| `nk_fill_rect` | Fills a rectangle | `void nk_fill_rect(struct nk_command_buffer *b, struct nk_rect rect, float rounding, struct nk_color c)` |
| `nk_fill_circle` | Fills a circle | `void nk_fill_circle(struct nk_command_buffer *b, struct nk_rect rect, struct nk_color c)` |
| `nk_stroke_circle` | Draws a circle outline | `void nk_stroke_circle(struct nk_command_buffer *b, struct nk_rect rect, float line_thickness, struct nk_color c)` |

Sources: [nuklear.h:1870-2057](), [src/nuklear_draw.c]()

### Text and Image Commands

| Command | Description | Signature |
|---------|-------------|-----------|
| `nk_draw_text` | Draws text | `void nk_draw_text(struct nk_command_buffer *b, struct nk_rect r, const char *text, int len, const struct nk_user_font *font, struct nk_color bg, struct nk_color fg)` |
| `nk_draw_image` | Draws an image | `void nk_draw_image(struct nk_command_buffer *b, struct nk_rect r, const struct nk_image *img, struct nk_color c)` |
| `nk_draw_nine_slice` | Draws a nine-slice image | `void nk_draw_nine_slice(struct nk_command_buffer *b, struct nk_rect r, const struct nk_nine_slice *slice, struct nk_color c)` |

Sources: [nuklear.h:2060-2110](), [src/nuklear_draw.c]()

## Vertex Buffer Output

For hardware-accelerated rendering, Nuklear provides a mechanism to convert drawing commands into vertex buffers, which are more efficient for modern graphics APIs.

```mermaid
flowchart LR
    A["Command Buffer"] --> B{"nk_convert()"}
    B --> C["Vertex Buffer"]
    B --> D["Index Buffer"]
    B --> E["Draw Commands"]
    
    C --> F["Backend Renderer"]
    D --> F
    E --> F
    F --> G["Graphics API"]
```

This conversion process is optional and can be enabled with the `NK_INCLUDE_VERTEX_BUFFER_OUTPUT` define. The function `nk_convert` processes the command buffer and outputs vertices, indices, and draw commands suitable for hardware rendering.

Sources: [nuklear.h:750-753](), [nuklear.h:3272-3449]()

### Vertex Format Configuration

The vertex format is configurable to accommodate different backend requirements:

```c
struct nk_convert_config {
    float global_alpha;
    enum nk_anti_aliasing line_AA;
    enum nk_anti_aliasing shape_AA;
    unsigned int circle_segment_count;
    unsigned int arc_segment_count;
    unsigned int curve_segment_count;
    struct nk_draw_null_texture null;
    const struct nk_draw_vertex_layout_element *vertex_layout;
    nk_size vertex_size;
    nk_size vertex_alignment;
};
```

Sources: [nuklear.h:3357-3370]()

## Backend Integration

The drawing system is designed to be backend-agnostic. Nuklear provides multiple backend implementations for various platforms and graphics APIs:

```mermaid
flowchart LR
    A["Nuklear Drawing Commands"] --> B{"Backend Integration"}
    
    B --> C["SDL Backends"]
    B --> D["GLFW Backends"]
    B --> E["X11 Backends"]
    B --> F["Win32 Backends"]
    
    C --> C1["SDL OpenGL2"]
    C --> C2["SDL OpenGL3"]
    
    D --> D1["GLFW OpenGL2"]
    D --> D2["GLFW OpenGL3"]
    
    E --> E1["X11 OpenGL2"]
    E --> E2["X11 OpenGL3"]
    
    F --> F1["Win32 GDI"]
    F --> F2["Win32 DirectX"]
```

Each backend implementation is responsible for:
1. Processing the command buffer
2. Translating commands to API-specific calls
3. Handling clipping and state management
4. Actual rendering to the screen

Sources: [demo/sdl_opengl3/main.c:227-228](), [demo/glfw_opengl3/main.c:206-207](), [demo/x11_opengl3/main.c]()

## Usage Example

Below is a simplified example showing how the drawing system is used in practice:

```c
/* Initialize Nuklear context */
struct nk_context ctx;
nk_init_xxx(&ctx, ...);

/* Main loop */
while (running) {
    /* Input handling */
    nk_input_begin(&ctx);
    /* Process input events */
    nk_input_end(&ctx);
    
    /* UI definition */
    if (nk_begin(&ctx, "Window", nk_rect(50, 50, 200, 200),
        NK_WINDOW_BORDER|NK_WINDOW_MOVABLE))
    {
        /* UI widgets automatically add drawing commands to the buffer */
        nk_layout_row_dynamic(&ctx, 30, 1);
        if (nk_button_label(&ctx, "Button"))
            fprintf(stdout, "Button pressed\n");
        
        /* Can also manually add drawing commands */
        struct nk_command_buffer *canvas = nk_window_get_canvas(&ctx);
        nk_fill_rect(canvas, nk_rect(10, 10, 20, 20), 0, nk_rgb(255, 0, 0));
    }
    nk_end(&ctx);
    
    /* Render */
    backend_render(&ctx); /* e.g., nk_sdl_render() or nk_glfw3_render() */
    
    /* Clear context for next frame */
    nk_clear(&ctx);
}

/* Clean up */
nk_free(&ctx);
```

Sources: [demo/sdl_opengl3/main.c:153-229](), [demo/glfw_opengl3/main.c:138-208]()

## Drawing System Internals

Internally, the drawing system maintains several important structures:

1. **Command Buffer**: Stores drawing commands (initialized with `nk_command_buffer_init`)
2. **Clipping Rectangle**: Each command has an associated clipping rectangle to prevent drawing outside intended areas
3. **Memory Management**: Commands are allocated from a memory buffer managed by Nuklear

When a drawing function is called (e.g., `nk_fill_rect`), it:
1. Allocates memory for the command in the buffer
2. Initializes the command with the provided parameters
3. Updates the command buffer's metadata

During rendering, the backend:
1. Iterates through the commands in the buffer
2. Sets up the appropriate state (color, line thickness, etc.)
3. Translates each command to the appropriate API calls
4. Handles clipping and other graphics state management

Sources: [src/nuklear_draw.c:35-54](), [nuklear.h:3051-3270]()

## Conclusion

The Nuklear Drawing System provides a flexible and powerful abstraction for rendering UI elements across different platforms and graphics APIs. By separating the description of what to draw from the actual drawing implementation, it enables Nuklear to be used with virtually any rendering backend while maintaining a consistent API for defining UI elements.

The command buffer architecture allows for efficient batching of drawing operations, and the vertex buffer output option provides good performance with hardware-accelerated rendering. The rich set of drawing primitives covers most UI needs, from simple shapes to text and images.

---

# Page: Widgets and UI Elements

# Widgets and UI Elements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- clib.json
- demo/common/overview.c
- demo/common/style.c
- nuklear.h
- src/CHANGELOG
- src/nuklear.h
- src/nuklear_button.c
- src/nuklear_chart.c
- src/nuklear_contextual.c
- src/nuklear_input.c
- src/nuklear_knob.c
- src/nuklear_panel.c
- src/nuklear_progress.c
- src/nuklear_property.c
- src/nuklear_selectable.c
- src/nuklear_slider.c
- src/nuklear_text.c
- src/nuklear_toggle.c
- src/nuklear_tooltip.c
- src/nuklear_tree.c

</details>



This page provides a comprehensive overview of the various UI elements (widgets) available in Nuklear, their usage patterns, and how they interact with the input and rendering systems. For information about the layout system that positions these widgets, see [Layout System](#4.1).

## Widget System Overview

Nuklear is an immediate-mode GUI library, which means UI elements must be defined during each frame. Unlike retained-mode GUI systems, widgets in Nuklear don't persist between frames - they are declared, processed, and rendered within a single frame.

```mermaid
flowchart TD
    A["Application Frame Start"] --> B["Input Processing"]
    B --> C["UI Definition"]
    C --> D["Widget Declaration"]
    D --> E["Widget Behavior Processing"]
    E --> F["Widget State Update"]
    F --> G["Layout Processing"]
    G --> H["Command Generation"]
    H --> I["Backend Rendering"]
    I --> J["Frame End"]
    J --> A
```

Each widget follows a consistent pattern in its implementation:

1. **Behavior functions** (`nk_xxx_behavior`) - Process input and determine widget state
2. **Drawing functions** (`nk_draw_xxx`) - Generate drawing commands based on widget state
3. **User API functions** (`nk_xxx`) - Combine behavior and drawing into a simple API

Sources: [src/nuklear_button.c:75-101](), [src/nuklear_toggle.c:9-23](), [src/nuklear_slider.c:9-50]()

## Widget States

All widgets in Nuklear share a common state system that determines their visual appearance and behavior.

```mermaid
stateDiagram-v2
    [*] --> Default
    Default --> Hovered: Mouse over widget
    Hovered --> Active: Mouse down on widget
    Active --> Hovered: Mouse released but still hovering
    Hovered --> Default: Mouse leaves widget
    Active --> Default: Mouse released and left widget
    
    state Default {
        [*] --> Normal
        Normal --> Disabled: Widget disabled
    }
```

Widget states are represented by flags in the `nk_widget_state`:

| State Flag | Description |
|------------|-------------|
| `NK_WIDGET_STATE_MODIFIED` | Widget has been modified |
| `NK_WIDGET_STATE_INACTIVE` | Widget is inactive |
| `NK_WIDGET_STATE_ENTERED` | Mouse entered the widget |
| `NK_WIDGET_STATE_HOVER` | Mouse is hovering over the widget |
| `NK_WIDGET_STATE_ACTIVE` | Widget is currently active (e.g., button pressed) |
| `NK_WIDGET_STATE_LEFT` | Mouse left the widget |

Sources: [nuklear.h:75-101](), [src/nuklear_button.c:75-101](), [src/nuklear_toggle.c:9-23]()

## Basic Widgets

### Buttons

Nuklear provides several button types, including text buttons, image buttons, symbol buttons, and combinations.

```c
if (nk_button_label(ctx, "Click Me")) {
    // Button was clicked, perform action
}
```

Button variants:
- `nk_button_label` - Text-only button
- `nk_button_symbol` - Symbol-only button
- `nk_button_image` - Image-only button
- `nk_button_symbol_label` - Combined symbol and text
- `nk_button_image_label` - Combined image and text
- `nk_button_color` - Color button

Buttons also support different behaviors:
- `NK_BUTTON_DEFAULT` - Normal button behavior
- `NK_BUTTON_REPEATER` - Triggers repeatedly while pressed

Sources: [src/nuklear_button.c:178-201](), [demo/common/overview.c:194-224]()

### Labels and Text

Labels display static text with various alignment options:

```c
nk_label(ctx, "Left aligned text", NK_TEXT_LEFT);
nk_label(ctx, "Centered text", NK_TEXT_CENTERED);
nk_label(ctx, "Right aligned text", NK_TEXT_RIGHT);
```

Text variants:
- `nk_label` - Basic text label
- `nk_label_colored` - Colored text
- `nk_text` - Text with specific length
- `nk_text_wrap` - Text with automatic wrapping
- `nk_text_colored` - Colored text with specific length

Sources: [src/nuklear_text.c:9-53](), [demo/common/overview.c:176-191]()

### Selectable

Selectable widgets are clickable text items that can be toggled between selected and unselected states:

```c
static nk_bool selected = nk_false;
if (nk_selectable_label(ctx, "Selectable Item", NK_TEXT_LEFT, &selected)) {
    // Selection state changed
}
```

Sources: [src/nuklear_selectable.c:9-67](), [demo/common/overview.c:324-353]()

## Input Widgets

### Checkboxes and Radio Buttons

Checkboxes and radio buttons allow users to toggle boolean states:

```c
static nk_bool check = nk_true;
if (nk_checkbox_label(ctx, "Checkbox", &check)) {
    // Checkbox state changed
}

static int option = OPTION_A;
option = nk_option_label(ctx, "Option A", option == OPTION_A) ? OPTION_A : option;
option = nk_option_label(ctx, "Option B", option == OPTION_B) ? OPTION_B : option;
```

Variants:
- `nk_checkbox_label` - Standard checkbox
- `nk_checkbox_flags` - Checkbox for modifying bit flags
- `nk_option_label` - Radio button option

Sources: [src/nuklear_toggle.c:195-333](), [demo/common/overview.c:248-262]()

### Sliders

Sliders allow selecting a value within a range:

```c
static float value = 0.5f;
nk_slider_float(ctx, 0.0f, &value, 1.0f, 0.01f);
```

Variants:
- `nk_slider_float` - Floating-point slider
- `nk_slider_int` - Integer slider

Sources: [src/nuklear_slider.c:9-50](), [demo/common/overview.c:266-269]()

### Progress Bars

Progress bars visualize completion status:

```c
static nk_size progress_value = 40;
nk_progress(ctx, &progress_value, 100, NK_MODIFIABLE);
```

The `NK_MODIFIABLE` flag allows users to change the progress value by clicking or dragging.

Sources: [src/nuklear_progress.c:9-38](), [demo/common/overview.c:270-271]()

### Properties

Property widgets combine a label, value display, and increment/decrement buttons:

```c
static int property_int = 10;
nk_property_int(ctx, "Property:", 0, &property_int, 100, 1, 1);
```

Variants:
- `nk_property_int` - Integer property
- `nk_property_float` - Floating-point property
- `nk_property_double` - Double precision property

Sources: [src/nuklear_property.c:9-324](), [demo/common/overview.c:281-286]()

### Knobs

Knobs provide a circular control for adjusting values:

```c
static int knob_value = 5;
nk_knob_int(ctx, 0, &knob_value, 10, 1, NK_DOWN, 60.0f);
```

Sources: [src/nuklear_knob.c:10-75](), [demo/common/overview.c:273-277]()

## Container Widgets

### Combo Boxes

Combo boxes (dropdowns) allow selecting from a list of options:

```c
static int current_item = 0;
const char* items[] = {"Option 1", "Option 2", "Option 3"};
current_item = nk_combo(ctx, items, NK_LEN(items), current_item, 25, nk_vec2(200, 200));
```

Advanced combo boxes can contain arbitrary widgets:

```c
if (nk_combo_begin_color(ctx, nk_rgb(color.r, color.g, color.b), nk_vec2(200, 400))) {
    // Add widgets to combo content here
    nk_combo_end(ctx);
}
```

Sources: [nuklear.h](), [demo/common/overview.c:397-414]()

### Trees

Trees provide collapsible hierarchical structures:

```c
if (nk_tree_push(ctx, NK_TREE_TAB, "Section Title", NK_MINIMIZED)) {
    // Content inside the tree
    nk_tree_pop(ctx);
}
```

Trees have two main types:
- `NK_TREE_NODE` - Standard tree node
- `NK_TREE_TAB` - Tab-style tree node

Sources: [src/nuklear_tree.c:9-121](), [demo/common/overview.c:150-162]()

### Contextual Menus

Contextual menus appear when right-clicking in a specific area:

```c
if (nk_contextual_begin(ctx, 0, nk_vec2(150, 300), trigger_bounds)) {
    nk_contextual_item_label(ctx, "Menu Item 1", NK_TEXT_CENTERED);
    nk_contextual_item_label(ctx, "Menu Item 2", NK_TEXT_CENTERED);
    nk_contextual_end(ctx);
}
```

Sources: [src/nuklear_contextual.c:9-72]()

### Tooltips

Tooltips display additional information when hovering over a widget:

```c
nk_tooltip(ctx, "This is a tooltip");
```

For custom tooltip content:

```c
if (nk_tooltip_begin(ctx, 200)) {
    nk_layout_row_dynamic(ctx, 25, 1);
    nk_label(ctx, "Complex tooltip content", NK_TEXT_LEFT);
    // Add more widgets here
    nk_tooltip_end(ctx);
}
```

Sources: [src/nuklear_tooltip.c:9-46](), [nuklear.h]()

## Complex Widgets

### Charts

Nuklear supports several chart types, including lines and columns:

```c
if (nk_chart_begin(ctx, NK_CHART_LINES, 10, 0.0f, 1000.0f)) {
    nk_chart_push(ctx, 100.0f);
    nk_chart_push(ctx, 500.0f);
    nk_chart_push(ctx, 750.0f);
    // Add more data points
    nk_chart_end(ctx);
}
```

Chart types:
- `NK_CHART_LINES` - Line chart
- `NK_CHART_COLUMN` - Column chart

Sources: [src/nuklear_chart.c:9-56](), [demo/common/overview.c:100-110]()

## Widget Hierarchy Diagram

Below is a diagram showing the various categories of widgets in Nuklear:

```mermaid
graph TD
    W["Nuklear Widgets"]
    W --> B["Basic Widgets"]
    W --> I["Input Widgets"]
    W --> C["Container Widgets"]
    W --> D["Complex Widgets"]
    
    B --> B1["Buttons\nnk_button_*"]
    B --> B2["Labels\nnk_label, nk_text"]
    B --> B3["Selectable\nnk_selectable_*"]
    B --> B4["Spacer\nnk_spacer"]
    
    I --> I1["Checkbox/Toggle\nnk_checkbox_*"]
    I --> I2["Radio Button\nnk_option_*"]
    I --> I3["Slider\nnk_slider_*"]
    I --> I4["Progress\nnk_progress"]
    I --> I5["Property\nnk_property_*"]
    I --> I6["Knob\nnk_knob_*"]
    I --> I7["Edit\nnk_edit_*"]
    
    C --> C1["Window\nnk_begin/nk_end"]
    C --> C2["Group\nnk_group_*"]
    C --> C3["Tree\nnk_tree_*"]
    C --> C4["Combo\nnk_combo_*"]
    C --> C5["Menu\nnk_menu_*"]
    C --> C6["Contextual\nnk_contextual_*"]
    C --> C7["Tooltip\nnk_tooltip_*"]
    
    D --> D1["Chart\nnk_chart_*"]
    D --> D2["Color Picker\nnk_color_picker"]
```

Sources: [nuklear.h](), [src/nuklear_button.c](), [src/nuklear_toggle.c](), [src/nuklear_slider.c](), [src/nuklear_chart.c]()

## Widget Behavior and Styling

Nuklear widgets use a consistent styling system that allows customization of various visual aspects. Each widget accesses style information through the `nk_style` structure in the context.

```mermaid
flowchart TD
    A["Widget API Call\nnk_xxx()"]
    B["Widget State Handling\nnk_widget_*"]
    C["Behavior Function\nnk_xxx_behavior()"]
    D["Draw Function\nnk_draw_xxx()"]
    E["Command Generation"]
    F["Style Information\nnk_style_xxx"]
    
    A --> B
    B --> C
    C --> B
    B --> D
    D --> E
    F --> D
    
    subgraph "Widget Processing"
        B
        C
        D
    end
```

Each widget type has its own style structure that controls its appearance. For example, buttons use `nk_style_button`, which includes properties like:

| Property | Description |
|----------|-------------|
| `normal` | Button appearance in normal state |
| `hover` | Button appearance when hovered |
| `active` | Button appearance when pressed |
| `border` | Border width |
| `rounding` | Corner rounding |
| `padding` | Internal padding |
| `text_background` | Text background color |
| `text_normal` | Text color in normal state |
| `text_hover` | Text color when hovered |
| `text_active` | Text color when pressed |

These properties can be modified to customize the appearance of widgets.

Sources: [nuklear.h:234-258](), [src/nuklear_button.c:102-127](), [demo/common/style.c:15-623]()

## Best Practices

1. **Keep the Immediate Mode Mindset**: Remember that widgets must be declared every frame.

2. **Check Return Values**: Most widgets return a value indicating whether they were activated.

3. **Maintain Widget State**: Store widget states (values, selections) in your application, not in Nuklear.

4. **Use Proper Layout**: Always define an appropriate layout before adding widgets.

5. **Handle Widget Interactions**: Process widget return values to respond to user interactions.

Example of proper widget usage pattern:
```c
struct nk_context ctx;
// Initialize context

while (running) {
    // Input processing
    nk_input_begin(&ctx);
    // Process input events
    nk_input_end(&ctx);
    
    // UI definition
    if (nk_begin(&ctx, "Window Title", nk_rect(10, 10, 200, 200), 
                 NK_WINDOW_BORDER|NK_WINDOW_MOVABLE|NK_WINDOW_SCALABLE)) {
        // Layout definition
        nk_layout_row_dynamic(&ctx, 30, 1);
        
        // Widget definition with state handling
        static int checkbox_value = 0;
        if (nk_checkbox_label(&ctx, "Option", &checkbox_value)) {
            // Handle state change
        }
        
        // More widgets...
    }
    nk_end(&ctx);
    
    // Rendering
    // Convert commands to backend-specific drawing calls
}

// Cleanup
nk_free(&ctx);
```

Sources: [demo/common/overview.c:5-520]()

## Widget Input and Event Flow

The following diagram shows how input events flow through the Nuklear widget system:

```mermaid
sequenceDiagram
    participant App as Application
    participant Ctx as nk_context
    participant Input as Input System
    participant Widget as Widget System
    participant Render as Rendering Backend
    
    App->>Ctx: nk_input_begin()
    loop For each input event
        App->>Ctx: nk_input_xxx()
    end
    App->>Ctx: nk_input_end()
    
    App->>Ctx: nk_begin()
    loop For each widget
        App->>Widget: nk_xxx() (widget call)
        Widget->>Input: Check input state
        Input->>Widget: Return input state
        Widget->>Ctx: Update widget state
        Widget->>Ctx: Generate draw commands
    end
    App->>Ctx: nk_end()
    
    App->>Render: Convert and render commands
```

Sources: [nuklear.h:775-761](), [src/nuklear_input.c:9-56]()

## Conclusion

Nuklear's widget system provides a comprehensive set of UI elements for building interactive applications. By understanding the immediate-mode pattern and the widget lifecycle, you can effectively use these components to create responsive and customizable interfaces.

For more detailed information on specific aspects of the widget system:
- See [Layout System](#4.1) for details on positioning widgets
- See [Basic Widgets](#4.2) for a deeper dive into fundamental widgets
- See [Advanced Widgets](#4.3) for complex interactive elements
- See [Styling System](#4.4) for customizing widget appearance

---

# Page: Layout System

# Layout System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demo/common/overview.c
- demo/common/style.c
- nuklear.h
- src/CHANGELOG
- src/nuklear.h
- src/nuklear_button.c
- src/nuklear_chart.c
- src/nuklear_input.c
- src/nuklear_progress.c
- src/nuklear_slider.c
- src/nuklear_toggle.c

</details>



The Nuklear Layout System is responsible for positioning and arranging UI elements (widgets) within windows. It provides a flexible row-based approach for organizing interface components while abstracting away the complexities of manual positioning and sizing. This page covers the core layout mechanisms, available layout functions, and best practices for creating responsive UI layouts in Nuklear.

For information about basic widgets that can be used with these layouts, see [Basic Widgets](#4.2).

## Layout System Overview

The Nuklear Layout System provides a structured way to organize UI elements within windows. Unlike retained mode GUI systems that use complex layout managers, Nuklear uses an immediate mode approach with a simple row-based layout model.

```mermaid
flowchart TD
    A["nk_context"] --> B["Window Management"]
    B --> C["Panel System"]
    C --> D["Layout System"]
    D --> E["Widget Positioning"]
    D --> F["Row Layout"]
    D --> G["Space Layout"]
    F --> H["Static Rows"]
    F --> I["Dynamic Rows"]
    F --> J["Mixed Rows"]
    G --> K["Absolute Positioning"]
```

Sources: [nuklear.h:1-500](), [src/nuklear.h:1-250]()

The layout system works in conjunction with the window and panel system to determine the position and size of widgets within the UI. Nuklear provides two main layout approaches:

1. **Row Layout**: Widgets are arranged in horizontal rows with automatic positioning
2. **Space Layout**: Widgets are positioned with absolute coordinates within a defined space

## Row-Based Layout

The primary layout mechanism in Nuklear is row-based. Widgets are arranged horizontally within rows, and rows are stacked vertically within the window. Each row has a height, and widgets within a row can have different width allocation strategies.

```mermaid
flowchart TD
    subgraph "Window"
        Row1["Row 1 (30px height)"]
        Row2["Row 2 (25px height)"]
        Row3["Row 3 (40px height)"]
        Row1 --> Row2
        Row2 --> Row3
        
        subgraph "Row 1 Contents"
            W1["Widget 1\n(100px)"]
            W2["Widget 2\n(100px)"]
            W3["Widget 3\n(100px)"]
        end
        
        subgraph "Row 2 Contents"
            W4["Widget 4\n(33%)"]
            W5["Widget 5\n(33%)"]
            W6["Widget 6\n(33%)"]
        end
        
        subgraph "Row 3 Contents"
            W7["Widget 7\n(150px)"]
            W8["Widget 8\n(Remaining Width)"]
        end
    end
```

Sources: [demo/common/overview.c:150-220](), [nuklear.h:2000-2500]()

## Layout Formats

Nuklear supports two fundamental layout formats:

| Format | Enum Value | Description |
|--------|------------|-------------|
| Static | `NK_STATIC` | Fixed-size widgets measured in pixels |
| Dynamic | `NK_DYNAMIC` | Proportional widgets measured as ratios of available space |

Sources: [nuklear.h:507](), [src/nuklear.h:284]()

## Basic Layout Functions

### Static Layout

Static layouts use fixed pixel dimensions for widgets. Ideal for UIs that need precise sizing.

```c
// Create a static row with height 30px and 3 widgets of 100px each
nk_layout_row_static(ctx, 30, 100, 3);
```

When using static layout, you specify:
1. Row height in pixels
2. Item width in pixels 
3. Number of items in the row

If there's not enough space for all items, they will automatically wrap to the next line.

Sources: [demo/common/overview.c:197]()

### Dynamic Layout

Dynamic layouts use proportional sizing based on the available width. Ideal for responsive UIs.

```c
// Create a dynamic row with height 30px and 2 equally sized widgets
nk_layout_row_dynamic(ctx, 30, 2);
```

When using dynamic layout, you specify:
1. Row height in pixels
2. Number of items to divide the width among

Each item receives 1/n of the available width within the row.

Sources: [demo/common/overview.c:198-199]()

## Layout Behavior

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Win as "Window"
    participant Layout as "Layout System"
    participant Widget as "Widget"
    
    App->>Win: Begin window
    Win->>Layout: Initialize layout
    
    App->>Layout: Call nk_layout_row_xxx
    Layout->>Layout: Calculate row dimensions
    
    App->>Widget: Call widget function
    Widget->>Layout: Request widget space
    Layout->>Widget: Provide widget rect
    Widget->>Win: Draw in provided rect
    
    App->>Win: End window
```

Sources: [nuklear.h:500-600](), [demo/common/overview.c:190-210]()

## Advanced Layout Techniques

### Mixed Layouts

For more complex UIs, Nuklear allows mixing different widget widths within a single row using the `nk_layout_row_begin` and `nk_layout_row_push` functions.

```c
// Begin a row with fixed-size widgets
nk_layout_row_begin(ctx, NK_STATIC, 30, 2);
{
    // First widget with 50px width
    nk_layout_row_push(ctx, 50);
    nk_label(ctx, "Label:", NK_TEXT_LEFT);
    
    // Second widget with 110px width
    nk_layout_row_push(ctx, 110); 
    nk_slider_float(ctx, 0, &value, 1.0f, 0.1f);
}
nk_layout_row_end(ctx);
```

Mixed layouts must be wrapped with `nk_layout_row_begin` and `nk_layout_row_end` and can use either static or dynamic formats.

Sources: [demo/common/overview.c:203-210]()

### Space Layout

For absolute positioning of widgets, Nuklear provides space layout. This gives you complete control over widget positioning.

```c
// Begin a space with 140px height
nk_layout_space_begin(ctx, NK_STATIC, 140, widget_count);
{
    // Position widget at specific coordinates
    nk_layout_space_push(ctx, nk_rect(10, 10, 100, 30));
    nk_button_label(ctx, "Button");
    
    // Position another widget at different coordinates
    nk_layout_space_push(ctx, nk_rect(120, 10, 100, 30));
    nk_button_label(ctx, "Another");
}
nk_layout_space_end(ctx);
```

Sources: [nuklear.h:2700-2800]()

## Layout Hierarchies

Nuklear allows nested layouts through groups, which can be used to create complex interface hierarchies:

```mermaid
graph TD
    W["Window"] --> R1["Row Layout"]
    W --> G1["Group"]
    G1 --> R2["Row Layout in Group"]
    G1 --> R3["Row Layout in Group"]
    G1 --> G2["Nested Group"]
    G2 --> R4["Row Layout in Nested Group"]
    W --> R5["Row Layout"]
```

Sources: [demo/common/overview.c:300-350]()

## Row Layout Functions Reference

| Function | Description |
|----------|-------------|
| `nk_layout_row_static(ctx, height, item_width, cols)` | Fixed-width items |
| `nk_layout_row_dynamic(ctx, height, cols)` | Equal-width items |
| `nk_layout_row(ctx, format, height, cols, ratio[])` | Width based on ratio array |
| `nk_layout_row_begin(ctx, format, height, cols)` | Begin row with custom widths |
| `nk_layout_row_push(ctx, width)` | Add item with specified width to row |
| `nk_layout_row_end(ctx)` | End custom row definition |
| `nk_layout_space_begin(ctx, format, height, widget_count)` | Begin absolute positioning |
| `nk_layout_space_push(ctx, rect)` | Set position and size of next widget |
| `nk_layout_space_end(ctx)` | End absolute positioning |

Sources: [nuklear.h:2500-2800]()

## Best Practices

1. **Choose the right layout type**:
   - Use static layouts for fixed-size UIs
   - Use dynamic layouts for responsive UIs
   - Use mixed layouts for complex arrangements
   - Use space layouts when precise positioning is required

2. **Row height considerations**:
   - Set row height based on font size and widget requirements
   - Add extra space for padding and visual separation

3. **Nesting layouts**:
   - Use groups to create complex nested layouts
   - Each group can have its own independent layout system

4. **Responsive design**:
   - Combine dynamic layouts with ratios to create responsive interfaces
   - Use window size to adjust layout parameters dynamically

Sources: [demo/common/overview.c:150-350]()

## Layout System Internals

Internally, the layout system calculates widget positions and sizes based on the current row configuration and available space. Each call to a widget function triggers a layout calculation that determines where that widget should be placed.

```mermaid
graph TD
    A["nk_layout_xxx"] --> B["Set current row configuration"]
    B --> C["Store row type, height, item count"]
    D["Widget function call"] --> E["nk_widget()"]
    E --> F["Calculate widget rectangle"]
    F --> G["Return widget bounds to widget"]
    G --> H["Widget draws in allocated space"]
```

The layout system maintains state about the current row configuration and uses this to calculate positions for widgets as they are added to the UI.

Sources: [nuklear.h:2000-2200]()

## Layout Usage Example

Below is a simplified example showing how to create a form layout with labels and controls:

```c
// Begin a window
if (nk_begin(ctx, "Layout Example", nk_rect(50, 50, 300, 200),
    NK_WINDOW_BORDER|NK_WINDOW_MOVABLE|NK_WINDOW_TITLE))
{
    // Create a row with fixed-width items
    nk_layout_row_static(ctx, 30, 80, 1);
    nk_label(ctx, "Fixed Width:", NK_TEXT_LEFT);
    
    // Create a row with dynamic (proportional) items
    nk_layout_row_dynamic(ctx, 30, 2);
    if (nk_option_label(ctx, "Option A", option == 0)) option = 0;
    if (nk_option_label(ctx, "Option B", option == 1)) option = 1;
    
    // Create a mixed layout row
    nk_layout_row_begin(ctx, NK_STATIC, 30, 2);
    {
        nk_layout_row_push(ctx, 80);
        nk_label(ctx, "Name:", NK_TEXT_LEFT);
        
        nk_layout_row_push(ctx, 170);
        nk_edit_string(ctx, NK_EDIT_SIMPLE, buffer, &len, 64, nk_filter_default);
    }
    nk_layout_row_end(ctx);
}
nk_end(ctx);
```

Sources: [demo/common/overview.c:200-250]()

## Related Components

The layout system works closely with other components of Nuklear:

1. **Window System**: Provides the container for layouts
2. **Panel System**: Manages scrolling and clipping for layouts
3. **Widget System**: Consumes the rectangles provided by the layout system
4. **Style System**: Provides spacing and padding values that affect layout calculations

Understanding these relationships is important for effective use of the layout system.

Sources: [nuklear.h:1-1000]()

---

# Page: Basic Widgets

# Basic Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demo/common/overview.c
- demo/common/style.c
- nuklear.h
- src/CHANGELOG
- src/nuklear.h
- src/nuklear_button.c
- src/nuklear_chart.c
- src/nuklear_input.c
- src/nuklear_progress.c
- src/nuklear_slider.c
- src/nuklear_toggle.c

</details>



This page documents the fundamental UI elements (widgets) provided by Nuklear. These basic building blocks form the core interactive components of any Nuklear-based GUI. For more complex widgets like combo boxes, charts, and property editors, see [Advanced Widgets](#4.3). For information about positioning and arranging widgets, see [Layout System](#4.1).

## Widget Framework Overview

All Nuklear widgets share a common underlying framework that handles state management, input processing, and rendering. Understanding this common architecture is essential before diving into specific widget types.

```mermaid
flowchart TB
    A["User Application"] --> B["nk_widget()"]
    B --> C["Widget State Determination"]
    C --> D["Widget-specific Function"]
    D --> E["nk_do_xxx() Internal Function"]
    E --> F["State Management"]
    F --> G["Draw Commands"]
    E --> H["Input Handling"]
    
    subgraph "Per-widget Implementation"
        I["nk_do_button()/nk_do_toggle()/etc."]
        J["Widget-specific Behavior"]
        K["Widget-specific Drawing"]
    end
    
    E --- I
    J --- F
    J --- H
    K --- G
```

Sources: [nuklear.h:4002-4400](), [src/nuklear_button.c:75-101]()

### Widget States

Each widget has a state that determines its appearance and behavior. The state is represented by the `nk_flags` type and can include combinations of the following values:

```mermaid
stateDiagram-v2
    [*] --> INACTIVE
    INACTIVE --> HOVERED: Mouse over widget
    HOVERED --> ACTIVE: Mouse pressed on widget
    ACTIVE --> INACTIVE: Mouse released outside
    ACTIVE --> HOVERED: Mouse released on widget
    HOVERED --> INACTIVE: Mouse moved away
    
    state ACTIVE {
        [*] --> PRESSED
        PRESSED --> HOLD: Mouse held down
    }
    
    state "Widget State Flags" as note
    note: NK_WIDGET_STATE_INACTIVE
    note: NK_WIDGET_STATE_HOVERED
    note: NK_WIDGET_STATE_ACTIVE
    note: NK_WIDGET_STATE_LEFT
    note: NK_WIDGET_STATE_ENTERED
```

Sources: [nuklear.h:7980-8000](), [src/nuklear_button.c:75-101]()

## Button Widgets

Buttons are clickable elements that trigger actions when pressed. Nuklear provides several variants of buttons, including text buttons, symbol buttons, and image buttons.

### Button Types and API

```mermaid
classDiagram
    class "Button Base" {
        nk_button_label()
        nk_button_color()
        nk_button_symbol()
        nk_button_image()
        nk_button_symbol_label()
        nk_button_image_label()
    }
    
    class "Button Behavior" {
        NK_BUTTON_DEFAULT
        NK_BUTTON_REPEATER
    }
    
    class "Button Implementation" {
        nk_do_button()
        nk_button_behavior()
        nk_draw_button()
    }
    
    "Button Base" --> "Button Implementation"
    "Button Behavior" --> "Button Implementation"
```

Sources: [src/nuklear_button.c:9-349]()

### Button API Functions

| Function | Description |
|----------|-------------|
| `nk_button_label()` | Simple text button |
| `nk_button_color()` | Button displaying a color |
| `nk_button_symbol()` | Button displaying a symbol |
| `nk_button_image()` | Button displaying an image |
| `nk_button_symbol_label()` | Button with both symbol and text |
| `nk_button_image_label()` | Button with both image and text |
| `nk_button_set_behavior()` | Sets button behavior (default or repeater) |

A basic button can be created with:

```c
if (nk_button_label(ctx, "Click Me")) {
    // Button was clicked, perform action
}
```

The button returns `nk_true` when clicked, allowing for simple conditional action execution.

Sources: [src/nuklear_button.c:350-601](), [demo/common/overview.c:196-224]()

### Button Symbols

Buttons can display various predefined symbols:

| Symbol | Description |
|--------|-------------|
| `NK_SYMBOL_X` | X mark |
| `NK_SYMBOL_UNDERSCORE` | Underscore |
| `NK_SYMBOL_CIRCLE_SOLID` | Filled circle |
| `NK_SYMBOL_CIRCLE_OUTLINE` | Hollow circle |
| `NK_SYMBOL_RECT_SOLID` | Filled rectangle |
| `NK_SYMBOL_RECT_OUTLINE` | Hollow rectangle |
| `NK_SYMBOL_TRIANGLE_UP` | Upward triangle |
| `NK_SYMBOL_TRIANGLE_DOWN` | Downward triangle |
| `NK_SYMBOL_TRIANGLE_LEFT` | Leftward triangle |
| `NK_SYMBOL_TRIANGLE_RIGHT` | Rightward triangle |
| `NK_SYMBOL_PLUS` | Plus sign |
| `NK_SYMBOL_MINUS` | Minus sign |

Sources: [nuklear.h:298-317](), [src/nuklear_button.c:9-74]()

## Label & Text Widgets

Labels display non-interactive text on the screen. They support different alignment options and can have color.

### Label API Functions

| Function | Description |
|----------|-------------|
| `nk_label()` | Display text with alignment |
| `nk_label_colored()` | Display colored text with alignment |
| `nk_label_wrap()` | Display text that wraps to multiple lines |
| `nk_labelf()` | Display formatted text (printf style) |
| `nk_text()` | Display text without null termination |

Example usage:

```c
nk_label(ctx, "Left aligned text", NK_TEXT_LEFT);
nk_label(ctx, "Centered text", NK_TEXT_CENTERED);
nk_label(ctx, "Right aligned text", NK_TEXT_RIGHT);
nk_label_colored(ctx, "Colored text", NK_TEXT_LEFT, nk_rgb(255,0,0));
```

Text alignment can be one of: `NK_TEXT_LEFT`, `NK_TEXT_CENTERED`, or `NK_TEXT_RIGHT`.

Sources: [demo/common/overview.c:176-191]()

## Toggle Widgets

Toggle widgets represent binary or multiple-choice options. Nuklear provides two main types of toggle widgets: checkboxes and radio buttons.

```mermaid
flowchart TB
    A["Toggle Widgets"] --> B["Checkbox"]
    A --> C["Radio Button"]
    
    subgraph "Implementation"
        D["nk_toggle_behavior()"]
        E["nk_do_toggle()"]
    end
    
    B --> F["nk_checkbox_label()"]
    B --> G["nk_checkbox_flags_label()"]
    C --> H["nk_option_label()"]
    C --> I["nk_radio_label()"]
    
    F --> E
    G --> E
    H --> E
    I --> E
    E --> D
```

Sources: [src/nuklear_toggle.c:9-194]()

### Checkbox API

Checkboxes represent binary (on/off) choices.

| Function | Description |
|----------|-------------|
| `nk_checkbox_label()` | Checkbox with label that modifies a boolean |
| `nk_checkbox_flags_label()` | Checkbox that modifies bit flags |
| `nk_check_label()` | Checkbox with label that returns current state |
| `nk_check_flags_label()` | Checkbox that returns modified flags |

Usage example for a simple checkbox:

```c
static nk_bool show_details = nk_false;
if (nk_checkbox_label(ctx, "Show Details", &show_details)) {
    // The checkbox was toggled
}
```

Usage example for flags:

```c
enum modes {MODE_A = 1, MODE_B = 2, MODE_C = 4};
static int flags = MODE_A | MODE_C;

nk_checkbox_flags_label(ctx, "Mode A", &flags, MODE_A);
nk_checkbox_flags_label(ctx, "Mode B", &flags, MODE_B);
nk_checkbox_flags_label(ctx, "Mode C", &flags, MODE_C);
```

Sources: [src/nuklear_toggle.c:195-333](), [demo/common/overview.c:248-252]()

### Radio Button API

Radio buttons represent mutually exclusive choices within a group.

| Function | Description |
|----------|-------------|
| `nk_option_label()` | Radio button that returns if active |
| `nk_radio_label()` | Radio button that modifies value |

Usage example:

```c
enum options {OPTION_A, OPTION_B, OPTION_C};
static int current_option = OPTION_A;

current_option = nk_option_label(ctx, "Option A", current_option == OPTION_A) ? OPTION_A : current_option;
current_option = nk_option_label(ctx, "Option B", current_option == OPTION_B) ? OPTION_B : current_option;
current_option = nk_option_label(ctx, "Option C", current_option == OPTION_C) ? OPTION_C : current_option;
```

Sources: [src/nuklear_toggle.c:334-438](), [demo/common/overview.c:254-262]()

## Slider Widgets

Sliders allow users to select a value from a continuous range by dragging a handle along a track.

```mermaid
flowchart TB
    A["Slider Widgets"] --> B["nk_slider_float()"]
    A --> C["nk_slider_int()"]
    A --> D["nk_slide_float()"]
    A --> E["nk_slide_int()"]
    
    subgraph "Implementation"
        F["nk_do_slider()"]
        G["nk_slider_behavior()"]
        H["nk_draw_slider()"]
    end
    
    B --> F
    C --> F
    D --> B
    E --> C
    F --> G
    F --> H
```

Sources: [src/nuklear_slider.c:9-117]()

### Slider API Functions

| Function | Description |
|----------|-------------|
| `nk_slider_float()` | Float slider that modifies value and returns if changed |
| `nk_slider_int()` | Integer slider that modifies value and returns if changed |
| `nk_slide_float()` | Float slider that returns the new value |
| `nk_slide_int()` | Integer slider that returns the new value |

Example of a float slider:

```c
static float value = 0.5f;
if (nk_slider_float(ctx, 0.0f, &value, 1.0f, 0.1f)) {
    // Slider value changed
}
```

Example of an integer slider:

```c
static int volume = 50;
if (nk_slider_int(ctx, 0, &volume, 100, 5)) {
    // Volume changed
}
```

Sources: [src/nuklear_slider.c:118-261](), [demo/common/overview.c:264-269]()

## Progress Widgets

Progress widgets display a completion status for operations, typically through a filled bar.

```mermaid
flowchart TB
    A["Progress Widget"] --> B["nk_progress()"]
    A --> C["nk_prog()"]
    
    subgraph "Implementation"
        D["nk_do_progress()"]
        E["nk_progress_behavior()"]
        F["nk_draw_progress()"]
    end
    
    B --> D
    C --> B
    D --> E
    D --> F
```

Sources: [src/nuklear_progress.c:9-84]()

### Progress API Functions

| Function | Description |
|----------|-------------|
| `nk_progress()` | Progress bar that modifies a value and returns if changed |
| `nk_prog()` | Progress bar that returns the current value |

Usage example:

```c
static nk_size progress_value = 50;
nk_bool changed = nk_progress(ctx, &progress_value, 100, NK_MODIFIABLE);
```

The parameters are:
- A pointer to the current value
- The maximum value
- Whether the progress is modifiable by the user

If the progress is modifiable, users can drag the filled area to change the value.

Sources: [src/nuklear_progress.c:85-157](), [demo/common/overview.c:270-271]()

## Common Widget Properties

All basic widgets share some common properties and behaviors:

1. **State Management**: All widgets have states (inactive, hovered, active)
2. **Input Handling**: Widgets respond to mouse and keyboard input
3. **Styling**: All widgets can be styled through the `nk_style` structure
4. **Layout Integration**: Widgets are positioned by the layout system
5. **Disabling Mechanism**: Widgets can be disabled using `nk_widget_disable_begin()` and `nk_widget_disable_end()`

Example of disabling widgets:

```c
nk_widget_disable_begin(ctx);
// All widgets here will be disabled
nk_button_label(ctx, "Disabled Button");
nk_widget_disable_end(ctx);
```

Sources: [demo/common/overview.c:164-166](), [demo/common/overview.c:311-320]()

## Widget Anatomy

At their core, all widgets follow a similar structure and behavior pattern:

```mermaid
flowchart TB
    subgraph "Widget Lifecycle"
        direction TB
        A["Widget Space Allocation \nnk_widget()"] --> B["Widget State Determination"]
        B --> C["Widget-specific Behavior"]
        C --> D["Widget Drawing"]
        D --> E["Command Generation"]
    end
    
    subgraph "Widget Visuals"
        direction TB
        F["Background"]
        G["Content Area"]
        H["Border"]
        I["Interaction Elements"]
    end
    
    subgraph "Widget States"
        direction TB
        J["Inactive"]
        K["Hovered"]
        L["Active"]
    end
    
    A -.-> F
    C -.-> J
    C -.-> K
    C -.-> L
    D -.-> F
    D -.-> G
    D -.-> H
    D -.-> I
```

Sources: [nuklear.h:7590-7630](), [src/nuklear_button.c:102-127](), [src/nuklear_toggle.c:24-66](), [src/nuklear_slider.c:51-117](), [src/nuklear_progress.c:39-89]()

---

# Page: Advanced Widgets

# Advanced Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demo/common/overview.c
- demo/common/style.c
- nuklear.h
- src/CHANGELOG
- src/nuklear.h
- src/nuklear_button.c
- src/nuklear_chart.c
- src/nuklear_context.c
- src/nuklear_edit.c
- src/nuklear_input.c
- src/nuklear_pool.c
- src/nuklear_progress.c
- src/nuklear_slider.c
- src/nuklear_text_editor.c
- src/nuklear_toggle.c
- src/nuklear_util.c

</details>



This document provides a detailed overview of advanced widgets in the Nuklear immediate mode GUI library. Advanced widgets offer more complex functionality beyond basic elements, enabling richer user interactions and data visualization in your applications. This guide covers combo boxes, charts, property editors, color pickers, and other sophisticated UI components available in Nuklear.

For information about basic widgets such as buttons, labels, and checkboxes, see [Basic Widgets](#4.2). For layout information that affects all widgets, see [Layout System](#4.1).

## Overview of Advanced Widgets

Advanced widgets in Nuklear provide specialized functionality for specific user interaction patterns. These components handle more complex data structures and user interactions than basic widgets.

```mermaid
graph TD
    A["nk_context"] --> B["Advanced Widgets"]
    
    B --> C["Combo Boxes"]
    B --> D["Charts"]
    B --> E["Property Editors"]
    B --> F["Color Pickers"]
    B --> G["Text Editors"]
    B --> H["Progress/Sliders"]
    
    C --> C1["nk_combo"]
    C --> C2["nk_combo_begin_xxx"]
    
    D --> D1["nk_chart_begin"]
    D --> D2["nk_chart_push"]
    
    E --> E1["nk_property_xxx"]
    
    F --> F1["nk_color_picker"]
    
    G --> G1["nk_edit_xxx"]
    
    H --> H1["nk_progress"]
    H --> H2["nk_slider_xxx"]
```

Sources: [nuklear.h:1-457], [src/nuklear_chart.c:1-120], [src/nuklear_edit.c:1-100], [src/nuklear_progress.c:1-120], [src/nuklear_slider.c:1-115]

## Combo Boxes

Combo boxes in Nuklear provide dropdown selection functionality. They can be used in simple form (predefined items) or as abstract containers (custom content).

### Simple Combo Box

The simplest form displays a list of text items for selection:

```c
const char *items[] = {"Item 1", "Item 2", "Item 3"};
static int selected_item = 0;
selected_item = nk_combo(ctx, items, NK_LEN(items), selected_item, 25, nk_vec2(200,200));
```

### Advanced Combo Box

For more complex use cases, Nuklear provides a begin/end pattern that allows custom content inside the combo popup:

```mermaid
flowchart TD
    A["Application Code"] --> B["nk_combo_begin_xxx()"]
    B --> C["Custom Widget Content"]
    C --> D["nk_combo_end()"]
    D --> E["Selected Value"]
    
    subgraph "Combo Box Structure"
        F["Header/Button"] --- G["Popup Content"]
    end
```

Example patterns include color selection combos:

```c
if (nk_combo_begin_color(ctx, combo_color, nk_vec2(200,200))) {
    // Inside the popup: provide custom controls
    nk_layout_row_dynamic(ctx, 30, 2);
    // Add sliders or other color controls
    nk_combo_end(ctx);
}
```

Sources: [demo/common/overview.c:397-414], [nuklear.h:3572-3640]

## Charts

Nuklear provides chart widgets for data visualization with support for line charts and column/bar charts.

### Chart Types and Usage

```mermaid
flowchart LR
    A["Chart Begin"] --> B["Chart Type"]
    B --> C["NK_CHART_LINES"]
    B --> D["NK_CHART_COLUMN"]
    
    A --> E["Data Push Loop"]
    E --> F["nk_chart_push()"]
    F --> G["Chart End"]
    
    subgraph "Chart Events"
        H["NK_CHART_HOVERING"]
        I["NK_CHART_CLICKED"]
    end
```

Basic chart usage follows this pattern:

```c
if (nk_chart_begin(ctx, NK_CHART_LINES, 10, 0.0f, 100.0f)) {
    // Push data points in a loop
    for (int i = 0; i < 10; ++i) {
        // Returns event flags (hovering/clicked)
        nk_flags event = nk_chart_push(ctx, data[i]);
        if (event & NK_CHART_CLICKED) {
            // Handle click on specific data point
        }
    }
    nk_chart_end(ctx);
}
```

Charts can have multiple data series by using `nk_chart_add_slot()` to add additional data slots.

Sources: [src/nuklear_chart.c:9-120], [demo/common/overview.c:100-111]

## Property Editors

Property editors combine a label, value display, and adjustment controls into a single widget, ideal for adjusting numeric parameters.

### Property Types

Nuklear supports different data types for properties:

- Integer: `nk_property_int`
- Float: `nk_property_float`
- Double: `nk_property_double`

```mermaid
flowchart LR
    A["Property Widget"] --> B["Label"]
    A --> C["Value Display/Edit"]
    A --> D["Decrement Button"]
    A --> E["Increment Button"]
    
    subgraph "Property Behavior"
        F["Click Buttons"] --> G["Change by Step"]
        H["Edit Value"] --> I["Direct Modification"]
        J["Drag Value"] --> K["Continuous Change"]
    end
```

Example usage:

```c
static float property_value = 2.0f;
nk_property_float(ctx, "Property:", 0, &property_value, 10.0f, 0.1f, 0.2f);
// Parameters: context, label, min, value pointer, max, step, increment per pixel
```

Properties support direct value editing, button increments/decrements, and drag modification.

Sources: [demo/common/overview.c:280-292], [nuklear.h:7000-7100]

## Color Pickers

Color pickers allow visual selection of colors with various formats and modes.

### Color Picker Types

```mermaid
flowchart TD
    A["nk_color_picker"] --> B["Format Options"]
    B --> C["NK_RGB"]
    B --> D["NK_RGBA"]
    
    A --> E["Color Representation"]
    E --> F["nk_color (byte)"]
    E --> G["nk_colorf (float)"]
    
    subgraph "Color Picker UI"
        H["Color Wheel/Matrix"]
        I["Alpha Slider"]
        J["RGB/HSV Controls"]
    end
```

Example usage within a combo box:

```c
if (nk_combo_begin_color(ctx, nk_rgb_cf(color), nk_vec2(200,400))) {
    nk_layout_row_dynamic(ctx, 120, 1);
    color = nk_color_picker(ctx, color, NK_RGBA);
    
    // Optional additional controls
    nk_layout_row_dynamic(ctx, 25, 2);
    r = nk_propertyf(ctx, "#R:", 0, r, 1.0f, 0.01f, 0.005f);
    g = nk_propertyf(ctx, "#G:", 0, g, 1.0f, 0.01f, 0.005f);
    b = nk_propertyf(ctx, "#B:", 0, b, 1.0f, 0.01f, 0.005f);
    
    nk_combo_end(ctx);
}
```

Sources: [demo/common/overview.c:416-427], [nuklear.h:7100-7150]

## Text Editing

Nuklear provides rich text editing capabilities with customizable filters and behaviors.

### Text Editor Features

```mermaid
flowchart TD
    A["Text Editor"] --> B["Edit Modes"]
    B --> C["NK_TEXT_EDIT_MODE_VIEW"]
    B --> D["NK_TEXT_EDIT_MODE_INSERT"]
    B --> E["NK_TEXT_EDIT_MODE_REPLACE"]
    
    A --> F["Input Filters"]
    F --> G["nk_filter_default"]
    F --> H["nk_filter_ascii"]
    F --> I["nk_filter_float"]
    F --> J["nk_filter_decimal"]
    F --> K["nk_filter_hex"]
    
    A --> L["Edit Flags"]
    L --> M["NK_EDIT_DEFAULT"]
    L --> N["NK_EDIT_READ_ONLY"]
    L --> O["NK_EDIT_MULTILINE"]
    L --> P["NK_EDIT_ALLOW_TAB"]
</flowchart>
```

The text editor supports various modes and features:

- Single-line and multiline editing
- Read-only mode
- Input filtering
- Selection, copy, paste operations
- Different activation behaviors

Example usage:

```c
static char text[256] = "Edit text here";
static int text_len = 14;

// Simple usage with returned state flags
nk_flags state = nk_edit_string_fixed_size(ctx, NK_EDIT_FIELD, 
                                         text, &text_len, 256, nk_filter_default);
                             
// Check for specific events
if (state & NK_EDIT_COMMITED) {
    // User pressed Enter
}
```

### Text Input Filters

Nuklear provides built-in filters to restrict input:

| Filter Function      | Purpose                          |
|----------------------|----------------------------------|
| `nk_filter_default`  | Allows all characters            |
| `nk_filter_ascii`    | Only ASCII characters            |
| `nk_filter_float`    | Numbers, decimal point, and minus|
| `nk_filter_decimal`  | Numbers and minus                |
| `nk_filter_hex`      | Hexadecimal characters           |
| `nk_filter_oct`      | Octal characters                 |
| `nk_filter_binary`   | Binary digits (0, 1)             |

Sources: [src/nuklear_edit.c:1-115], [src/nuklear_text_editor.c:1-415], [nuklear.h:7150-7300]

## Progress Bars and Sliders

Progress bars and sliders provide visual representation and control of numeric values.

### Progress Bars

Progress bars display a value's progress toward a maximum:

```c
static nk_size value = 40;
nk_progress(ctx, &value, 100, NK_MODIFIABLE); // Returns modified value
```

The `NK_MODIFIABLE` flag allows users to change the value by clicking/dragging.

### Sliders

Sliders provide interactive control for adjusting values within a range:

```mermaid
flowchart LR
    A["Slider Widget"] --> B["Track/Bar"]
    A --> C["Cursor/Handle"]
    
    subgraph "Slider Types"
        D["nk_slider_float"]
        E["nk_slider_int"]
    end
    
    subgraph "Interaction"
        F["Dragging"] --> G["Continuous Update"]
        H["Click"] --> I["Jump to Position"]
    end
```

Example usage:

```c
static float float_value = 0.5f;
nk_slider_float(ctx, 0.0f, &float_value, 1.0f, 0.01f);
// Parameters: context, min, value pointer, max, step
```

Sources: [src/nuklear_progress.c:9-120], [src/nuklear_slider.c:9-115], [demo/common/overview.c:265-277]

## Selectable Lists and Grids

Nuklear provides widgets for creating selectable items in lists or grid layouts.

```mermaid
flowchart TD
    A["Selectable Widgets"] --> B["List Layout"]
    A --> C["Grid Layout"]
    
    B --> D["nk_selectable_label()"]
    C --> E["Matrix of Selectable Items"]
    
    subgraph "Selection State"
        F["Individual State Variables"]
        G["Boolean Array"]
    end
```

Example list usage:

```c
static nk_bool selected[4] = {nk_false, nk_false, nk_true, nk_false};
nk_layout_row_static(ctx, 18, 100, 1);
nk_selectable_label(ctx, "Selectable", NK_TEXT_LEFT, &selected[0]);
nk_selectable_label(ctx, "Selectable", NK_TEXT_LEFT, &selected[1]);
```

Example grid usage:

```c
static nk_bool selected[16] = {1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1};
nk_layout_row_static(ctx, 50, 50, 4);
for (i = 0; i < 16; ++i) {
    if (nk_selectable_label(ctx, "Z", NK_TEXT_CENTERED, &selected[i])) {
        // Handle selection logic
    }
}
```

Sources: [demo/common/overview.c:327-352]

## Inactive/Disabled Widgets

Nuklear provides a way to disable widgets temporarily:

```c
static nk_bool inactive = nk_true;
nk_checkbox_label(ctx, "Inactive", &inactive);

// If inactive is true, disable the following widgets
if (inactive) {
    nk_widget_disable_begin(ctx);
}

// Disabled widgets still render but don't respond to input
nk_button_label(ctx, "Disabled Button");

// End the disabled section
nk_widget_disable_end(ctx);
```

Sources: [demo/common/overview.c:305-320], [demo/common/overview.c:164-165]

## Customizing Advanced Widgets

Advanced widgets can be customized using Nuklear's styling system. The style associated with each widget type controls its appearance.

```mermaid
flowchart TD
    A["Widget Style Structure"] --> B["Normal State"]
    A --> C["Hover State"]
    A --> D["Active State"]
    
    B --> E["Colors"]
    B --> F["Border"]
    B --> G["Rounding"]
    B --> H["Padding"]
    
    subgraph "Style Components"
        I["nk_style_button"]
        J["nk_style_toggle"]
        K["nk_style_selectable"]
        L["nk_style_slider"]
        M["nk_style_progress"]
        N["nk_style_property"]
        O["nk_style_edit"]
        P["nk_style_chart"]
        Q["nk_style_combo"]
    end
```

Example of customizing a combo box style:

```c
struct nk_style_combo *combo = &ctx->style.combo;
combo->normal = nk_style_item_color(nk_rgb(150, 150, 150));
combo->hover = nk_style_item_color(nk_rgb(170, 170, 170));
combo->active = nk_style_item_color(nk_rgb(190, 190, 190));
combo->border_color = nk_rgb(0, 0, 0);
combo->border = 1.0f;
combo->rounding = 4.0f;
combo->padding = nk_vec2(4.0f, 4.0f);
```

Nuklear also supports theming via `nk_style_from_table()` for consistent appearance across all widgets.

Sources: [demo/common/style.c:15-50], [nuklear.h:470-480]

## Best Practices for Advanced Widgets

When working with advanced widgets in Nuklear, follow these best practices:

1. **Memory Management**: For widgets that create popups (combo boxes, color pickers), ensure proper begin/end pairing.

2. **Input Validation**: Use appropriate filters for text input to prevent invalid data.

3. **Layout Considerations**: Advanced widgets often need more space than basic ones. Plan your layouts accordingly.

4. **Error Handling**: Always check return values from widget functions to detect user interactions.

5. **State Persistence**: Keep widget state in static variables or persistent storage between frames.

6. **Performance**: Complex widgets like color pickers and charts can impact performance. Use them judiciously.

7. **Usability**: Provide clear labels and reasonable defaults for advanced widgets to improve user experience.

Sources: [nuklear.h:1-220], [demo/common/overview.c:356-414]

## Related Topics

For more information on related aspects of Nuklear, see:

- [Styling System](#4.4) - For detailed information on customizing the appearance of all widgets
- [Layout System](#4.1) - For controlling widget positioning and sizing
- [Font System](#5) - For text rendering options in widgets
- [Custom Drawing](#7.2) - For creating entirely custom widget appearances

---

# Page: Styling System

# Styling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demo/common/overview.c
- demo/common/style.c
- example/canvas.c
- example/extended.c
- example/file_browser.c
- example/skinning.c
- nuklear.h
- src/CHANGELOG
- src/nuklear.h
- src/nuklear_button.c
- src/nuklear_chart.c
- src/nuklear_input.c
- src/nuklear_progress.c
- src/nuklear_slider.c
- src/nuklear_toggle.c

</details>



The Nuklear styling system enables customization of the appearance of all UI widgets and elements within the library. This page covers the structure of style components, how to modify styles, and techniques for creating consistent themes across your application.

For information about font customization, see [Font System](#5).

## Overview

Nuklear's styling system is organized hierarchically, with a main style structure containing individual style configurations for each widget type. Each widget style defines appearance properties for different states (normal, hover, active) and visual attributes like colors, borders, and spacing.

```mermaid
graph TD
    A["nk_context"] --> B["nk_style"]
    B --> C1["nk_style_button"]
    B --> C2["nk_style_toggle"]
    B --> C3["nk_style_slider"]
    B --> C4["nk_style_progress"]
    B --> C5["nk_style_window"]
    B --> C6["Other Widget Styles..."]
    
    C1 --> D1["normal (style_item)"]
    C1 --> D2["hover (style_item)"]
    C1 --> D3["active (style_item)"]
    C1 --> D4["border_color"]
    C1 --> D5["rounding"]
    C1 --> D6["padding"]
    C1 --> D7["color_factor"]
```

Sources: nuklear.h:245-257, [nuklear.h:482-481]()

## Style Items

The fundamental building block of Nuklear's styling system is the `nk_style_item`. This versatile structure can represent visual elements as colors, images, or nine-slice scaled images.

```mermaid
graph TD
    A["nk_style_item"] --> B["type (enum)"]
    A --> C["data (union)"]
    
    B --> D1["NK_STYLE_ITEM_COLOR"]
    B --> D2["NK_STYLE_ITEM_IMAGE"]
    B --> D3["NK_STYLE_ITEM_NINE_SLICE"]
    
    C --> E1["color (nk_color)"]
    C --> E2["image (nk_image)"]
    C --> E3["slice (nk_nine_slice)"]
```

Sources: nuklear.h:462, nuklear_button.c:114-126

## Widget Style Structures

Each widget type has its own style structure containing properties for different visual states. For example, buttons have:

```c
struct nk_style_button {
    struct nk_style_item normal;      // Normal state appearance
    struct nk_style_item hover;       // Hover state appearance
    struct nk_style_item active;      // Active state appearance
    struct nk_color border_color;     // Border color
    struct nk_color text_normal;      // Text color in normal state
    struct nk_color text_hover;       // Text color in hover state
    struct nk_color text_active;      // Text color in active state
    float border;                     // Border width
    float rounding;                   // Corner rounding
    struct nk_vec2 padding;           // Internal padding
    // ...additional properties...
};
```

Similar structures exist for all widget types, each with properties specific to that widget's appearance needs.

Sources: nuklear.h:469, nuklear_button.c:102-127

## State-Based Styling Flow

When rendering a widget, Nuklear automatically selects the appropriate style properties based on the widget's current state:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Widget as "Widget Function"
    participant Do as "nk_do_xxx"
    participant Draw as "nk_draw_xxx"
    participant Style as "Style Selection"
    participant Buffer as "Command Buffer"
    
    App->>Widget: Call widget function (e.g., nk_button_label)
    Widget->>Do: Internal widget handling
    Do->>Style: Determine widget state (normal/hover/active)
    Style->>Style: Select appropriate style properties 
    Style->>Draw: Apply selected style
    Draw->>Buffer: Generate drawing commands
```

Sources: nuklear_button.c:75-101, nuklear_toggle.c:9-23

## Style Modification Methods

### Direct Property Modification

The simplest way to modify styling is by directly changing properties in the style structure:

```c
// Change button colors
ctx->style.button.normal = nk_style_item_color(nk_rgb(100, 150, 200));
ctx->style.button.hover = nk_style_item_color(nk_rgb(120, 170, 220));
ctx->style.button.active = nk_style_item_color(nk_rgb(80, 130, 180));
ctx->style.button.text_normal = nk_rgb(255, 255, 255);
ctx->style.button.border = 1.0f;
ctx->style.button.rounding = 4.0f;
```

### Style Stacks for Temporary Changes

For temporary style changes that should automatically revert, use style stack functions:

```c
// Push current property to stack
nk_style_push_color(ctx, &ctx->style.button.normal.data.color, nk_rgb(255, 0, 0));
nk_style_push_float(ctx, &ctx->style.button.rounding, 0.0f);

// Use modified style for some widgets
if (nk_button_label(ctx, "Red Button")) { /* handle button click */ }

// Restore previous style values
nk_style_pop_float(ctx);
nk_style_pop_color(ctx);
```

### Color Tables for Complete Themes

For comprehensive theming, use the color table approach:

```c
struct nk_color table[NK_COLOR_COUNT];
table[NK_COLOR_TEXT] = nk_rgba(190, 190, 190, 255);
table[NK_COLOR_WINDOW] = nk_rgba(30, 33, 40, 215);
table[NK_COLOR_HEADER] = nk_rgba(181, 45, 69, 220);
table[NK_COLOR_BORDER] = nk_rgba(51, 55, 67, 255);
table[NK_COLOR_BUTTON] = nk_rgba(181, 45, 69, 255);
// ... set all other colors ...

// Apply the theme
nk_style_from_table(ctx, table);
```

Sources: demo/common/style.c:15-504

## Style Components

### Colors and Style Items

For simple color-based styling, create style items from colors:

```c
// Create a style item from a color
struct nk_style_item item = nk_style_item_color(nk_rgb(100, 150, 200));

// Assign to a widget style property
ctx->style.button.normal = item;
```

### Using Images for Styling

For more advanced styling, you can use images:

```c
// Load an image (implementation depends on your rendering backend)
struct nk_image image = nk_image_id(your_texture_id);

// Create a style item from the image
struct nk_style_item item = nk_style_item_image(image);

// Assign to a widget style property
ctx->style.button.normal = item;
```

### Nine-Slice Scaling for Resizable Elements

Nine-slice scaling is ideal for UI elements that need to resize while maintaining proper borders:

```c
// Define a nine-slice image
struct nk_nine_slice slice;
slice.img = image;
slice.l = 10; // left border width
slice.t = 10; // top border height  
slice.r = 10; // right border width
slice.b = 10; // bottom border height

// Create a style item from the nine-slice image
struct nk_style_item item = nk_style_item_nine_slice(slice);

// Assign to a widget style property
ctx->style.window.fixed_background = item;
```

Sources: nuklear_button.c:114-126, nuklear_slider.c:94-116, nuklear_progress.c:62-88

## Style Properties by Widget Type

Different widgets have different style properties. Here's an overview of key properties for common widgets:

| Widget Type | Key Style Properties |
|-------------|---------------------|
| Button      | normal, hover, active, text_normal, text_hover, text_active, border, rounding, padding |
| Toggle/Checkbox | normal, hover, active, cursor_normal, cursor_hover, text_normal, text_hover, text_active |
| Slider      | normal, hover, active, bar_normal, bar_hover, bar_active, bar_filled, cursor_normal, cursor_hover |
| Progress    | normal, hover, active, cursor_normal, cursor_hover, cursor_active, rounding, border |
| Edit (Text Input) | normal, hover, active, cursor_normal, cursor_hover, text_normal, text_hover, text_active |
| Window      | background, fixed_background, header, border_color, padding, spacing, rounding, border |

Sources: nuklear.h:469-481

## Color Factors

Nuklear includes a color factor system that allows modifying colors during rendering. This is often used for effects like making disabled widgets appear dimmed:

```c
// Example from internal drawing functions
nk_fill_rect(out, *bounds, style->rounding, 
    nk_rgb_factor(background->data.color, style->color_factor));
```

Each widget style structure has color factor properties that control this behavior.

Sources: nuklear_toggle.c:50-51, nuklear_button.c:122-123

## Creating Complete Themes

The demo code includes several complete themes that can be used as starting points:

```mermaid
graph TD
    A["setStyle(ctx, themeIndex)"] --> B["Define Color Table"]
    B --> C["Set Values for All NK_COLOR_XXX Constants"]
    C --> D["Call nk_style_from_table(ctx, table)"]
    D --> E["Add Additional Custom Styling"]
    E --> F["Theme Applied"]
```

The predefined themes include:
- Black (dark theme with black background)
- White (light theme with white background)
- Red (dark theme with red accents)
- Blue (light theme with blue accents)
- Dark (modern dark UI theme)
- Dracula (dark theme with purple accents)
- Catppuccin variants (Latte, Frappe, Macchiato, Mocha)

Sources: demo/common/style.c:1-504, demo/common/overview.c:135-146

## Example: Styling a Button

Let's go through a complete example of styling a button:

```c
// Store original style for restoration later
struct nk_style_button old_style = ctx->style.button;

// Change button colors
ctx->style.button.normal = nk_style_item_color(nk_rgb(100, 150, 200));
ctx->style.button.hover = nk_style_item_color(nk_rgb(120, 170, 220));
ctx->style.button.active = nk_style_item_color(nk_rgb(80, 130, 180));

// Change text colors
ctx->style.button.text_normal = nk_rgb(255, 255, 255);
ctx->style.button.text_hover = nk_rgb(255, 255, 255);
ctx->style.button.text_active = nk_rgb(240, 240, 240);

// Adjust appearance
ctx->style.button.border = 1.0f;
ctx->style.button.rounding = 4.0f;
ctx->style.button.padding = nk_vec2(10.0f, 5.0f);

// Use the styled button
if (nk_button_label(ctx, "Styled Button")) {
    // Handle button click
}

// Restore original style when done
ctx->style.button = old_style;
```

Sources: example/extended.c:284-303

## Practical Tips

1. **Consistency**: Define a set of base colors and reuse them across different widgets for a consistent look.

2. **State Differentiation**: Ensure there's enough visual difference between normal, hover, and active states for good user feedback.

3. **Theme Organization**: For larger applications, consider creating a theme management system that allows switching between multiple themes.

4. **Style Inheritance**: Most widget styles share common attributes (like colors and borders). When creating a theme, set these common properties first.

5. **Performance**: Changing styles frequently can increase CPU usage. For temporary changes, use style stacks, and for permanent themes, apply them once at initialization.

## Conclusion

The Nuklear styling system provides extensive control over the visual appearance of your UI. By understanding the style hierarchy and the different ways to modify styles, you can create cohesive, attractive user interfaces that match your application's aesthetic needs.

---

# Page: Font System

# Font System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- example/stb_image.h
- nuklear.h
- src/CHANGELOG
- src/nuklear.h
- src/nuklear_buffer.c
- src/nuklear_color.c
- src/nuklear_combo.c
- src/nuklear_draw.c
- src/nuklear_font.c
- src/nuklear_internal.h
- src/nuklear_layout.c
- src/nuklear_popup.c
- src/nuklear_string.c
- src/nuklear_style.c
- src/nuklear_widget.c
- src/nuklear_window.c

</details>



The Font System in Nuklear provides functionality for text rendering, font management, and glyph handling within the immediate mode GUI library. It includes support for custom fonts, font atlases, TTF font baking, and Unicode text rendering. This page documents the core components of the font system, their relationships, and how to utilize them in your application.

For information about text editing widgets, see the Widgets and UI Elements page instead.

## Overview

Nuklear's font system is designed to be flexible, supporting multiple approaches to font handling:

1. Using the built-in default font (when `NK_INCLUDE_DEFAULT_FONT` is defined)
2. Loading custom fonts from TTF files (when `NK_INCLUDE_FONT_BAKING` is defined) 
3. Implementing custom font rendering through callbacks

The font system centers around font atlases, which are textures containing all glyphs from one or more fonts, packed efficiently to minimize texture space.

```mermaid
graph TD
    A["Font System"] --> B["Font Atlas"]
    B --> C["Font Baking<br>NK_INCLUDE_FONT_BAKING"]
    B --> D["Default Font<br>NK_INCLUDE_DEFAULT_FONT"]
    
    C --> E["TTF Loading<br>stb_truetype.h"]
    C --> F["Glyph Packing<br>stb_rect_pack.h"]
    
    B --> G["Custom Font"]
    G --> H["User Font Callbacks"]
```

Sources: [nuklear.h:104-107](), [src/nuklear_font.c:4-21]()

## Core Components

The font system consists of several interrelated structures that work together to manage and render text:

```mermaid
classDiagram
    class nk_user_font {
        width(handle, h, text, len): float
        height: float
        userdata: nk_handle
        texture: nk_handle
        query(handle, h, glyph, codepoint, next_codepoint)
    }
    
    class nk_font {
        info: nk_baked_font
        scale: float
        glyphs: nk_font_glyph*
        fallback: nk_font_glyph*
        fallback_codepoint: nk_rune
        texture: nk_handle
        config: nk_font_config*
        handle: nk_user_font
    }
    
    class nk_font_atlas {
        pixel: void*
        tex_width: int
        tex_height: int
        permanent: nk_allocator
        temporary: nk_allocator
        custom: nk_recti
        cursors: nk_cursor[NK_CURSOR_COUNT]
        glyph_count: int
        glyphs: nk_font_glyph*
        fonts: nk_font*
        config: nk_font_config*
        font_num: int
    }
    
    class nk_font_glyph {
        codepoint: nk_rune
        xadvance: float
        x0,y0,x1,y1: float
        w,h: float
        u0,v0,u1,v1: float
    }
    
    nk_font_atlas *-- nk_font : contains
    nk_font *-- nk_font_glyph : contains
    nk_font --> nk_user_font : exposes
```

Sources: [nuklear.h:465](), [src/nuklear_font.c:28-48](), [src/nuklear_font.c:445-562]()

### Key Structures

1. **nk_user_font**: The main interface between the application and Nuklear's text rendering system
2. **nk_font_atlas**: Container for multiple fonts that manages the texture atlas
3. **nk_font**: Internal representation of a font with all its metrics and glyphs
4. **nk_font_glyph**: Contains data for a single character glyph including position, size, and texture coordinates

## Font Atlas Usage

The font atlas is the central component for managing fonts in Nuklear. It stores one or more fonts in a shared texture. Here's the typical workflow for setting up and using fonts:

```mermaid
sequenceDiagram
    participant App as Application
    participant Atlas as nk_font_atlas
    participant CTX as nk_context
    participant GPU as GPU (Your Renderer)
    
    App->>Atlas: nk_font_atlas_init()
    App->>Atlas: nk_font_atlas_begin()
    
    Note over App,Atlas: Add one or more fonts
    App->>Atlas: nk_font_atlas_add() or nk_font_atlas_add_default()
    
    App->>Atlas: nk_font_atlas_end()
    Atlas-->>App: Return atlas image
    
    App->>GPU: Upload atlas image as texture
    
    App->>Atlas: Set texture handle in atlas
    
    Note over App,CTX: Use atlas when initializing Nuklear context
    App->>CTX: nk_init_xxx(ctx, font->handle)
```

Sources: [src/nuklear_font.c:116-147](), [src/nuklear_font.c:148-161](), [src/nuklear_font.c:534-562]()

### Basic Font Atlas Setup

Here's how to set up a font atlas with the default font:

```c
struct nk_font_atlas atlas;
// Initialize the atlas
nk_font_atlas_init(&atlas, &your_allocator);

// Begin adding fonts
nk_font_atlas_begin(&atlas);

// Add the default font
struct nk_font *default_font = nk_font_atlas_add_default(&atlas, 13.0f, NULL);

// Finish the atlas and generate the texture data
const void *image_data = nk_font_atlas_bake(&atlas, &width, &height, NK_FONT_ATLAS_RGBA32);

// Upload texture to your rendering backend and get a handle
your_texture_handle = your_texture_upload_function(image_data, width, height);

// Tell the atlas about the texture
nk_font_atlas_end(&atlas, nk_handle_id(your_texture_handle), NULL);

// Use the font when initializing Nuklear context
nk_init_xxx(&ctx, &default_font->handle);
```

Sources: [nuklear.h:104-106](), [src/nuklear_font.c:27-42]()

## Font Baking

Font baking is the process of converting TTF fonts into a texture atlas containing rendered glyphs. This is enabled with the `NK_INCLUDE_FONT_BAKING` define.

```mermaid
flowchart TD
    A["Load TTF File"] --> B["nk_font_atlas_add"]
    B --> C["nk_font_bake_pack"]
    C --> D["Calculate Atlas Size"]
    D --> E["Allocate Atlas Memory"]
    E --> F["nk_font_bake"]
    F --> G["Render Glyphs to Atlas"]
    G --> H["Process Font Metrics"]
    H --> I["Return Font"]
```

Sources: [src/nuklear_font.c:10-22](), [src/nuklear_font.c:162-279](), [src/nuklear_font.c:280-392]()

### Adding a Custom TTF Font

To add a custom TTF font to your atlas:

```c
// Load TTF file data into memory
FILE *file = fopen("your_font.ttf", "rb");
fseek(file, 0, SEEK_END);
size_t file_size = ftell(file);
fseek(file, 0, SEEK_SET);
char *font_data = malloc(file_size);
fread(font_data, file_size, 1, file);
fclose(file);

// Configure the font
struct nk_font_config config = nk_font_config(15.0f); // 15 pixel height
config.range = nk_font_default_glyph_ranges(); // Basic Latin characters

// Add the font to the atlas
struct nk_font *custom_font = nk_font_atlas_add_from_memory(&atlas, font_data, file_size, 15.0f, &config);

// Continue with baking and ending the atlas as shown in the previous example
```

Sources: [src/nuklear_font.c:162-279](), [src/nuklear_font.c:280-392]()

## Glyph Ranges

Nuklear provides several predefined glyph ranges that define which Unicode characters a font should support:

| Function Name | Purpose | Unicode Range |
|---------------|---------|---------------|
| `nk_font_default_glyph_ranges()` | Basic Latin characters | 0x0020 - 0x00FF |
| `nk_font_chinese_glyph_ranges()` | Latin + Chinese/Japanese/Korean | Multiple ranges |
| `nk_font_cyrillic_glyph_ranges()` | Latin + Cyrillic | 0x0020 - 0x00FF, 0x0400 - 0x052F, etc. |
| `nk_font_korean_glyph_ranges()` | Latin + Korean Hangul | 0x0020 - 0x00FF, 0x3131 - 0x3163, 0xAC00 - 0xD79D |

Sources: [src/nuklear_font.c:74-115]()

## Font Finding and Text Measurement

Once fonts are set up, Nuklear provides functions to find glyphs and measure text:

1. `nk_font_find_glyph`: Finds a glyph by Unicode codepoint
2. `nk_font_text_width`: Calculates the width of text when rendered with the font

```mermaid
flowchart LR
    A["Text"] --> B["nk_font_text_width"]
    B --> C["Calculate width by summing each glyph"]
    C --> D1["nk_utf_decode"] 
    C --> D2["nk_font_find_glyph"]
    D2 --> E["Return glyph"]
    E --> F["Sum glyph.xadvance * scale"]
```

Sources: [src/nuklear_font.c:446-477](), [src/nuklear_font.c:506-533]()

## Integration with Rendering Backends

Nuklear doesn't render fonts directly but provides all necessary information for backend renderers. When using the vertex buffer output, Nuklear queries font glyphs via the `nk_font_query_font_glyph` function, which provides vertex/texture information for rendering.

```mermaid
sequenceDiagram
    participant App as Application
    participant Nuklear as Nuklear Context
    participant Font as nk_font
    participant Backend as Rendering Backend
    
    App->>Nuklear: Define UI (with text elements)
    Nuklear->>Font: Query text dimensions (nk_font_text_width)
    Nuklear->>Font: Query glyph data (nk_font_find_glyph)
    Nuklear->>Nuklear: Generate draw commands
    App->>Nuklear: nk_convert() to generate vertices
    Nuklear->>Font: nk_font_query_font_glyph() for each character
    App->>Backend: Render vertices using font atlas texture
```

Sources: [src/nuklear_font.c:478-505]()

## Default Font

When `NK_INCLUDE_DEFAULT_FONT` is defined, Nuklear includes ProggyClean.ttf (12px) as a built-in font, allowing applications to use the library without providing their own font.

```c
// Simple default font usage
struct nk_font_atlas atlas;
nk_font_atlas_init_default(&atlas);
nk_font_atlas_begin(&atlas);
struct nk_font *default_font = nk_font_atlas_add_default(&atlas, 13.0f, NULL);
// Continue with baking the atlas...
```

Sources: [nuklear.h:106](), [src/nuklear_font.c:564-583]()

## Performance Considerations

- Font baking is typically performed once during initialization, not during rendering
- The font atlas texture should be uploaded to GPU memory for efficient rendering
- For larger Unicode ranges, atlas size increases significantly

## Conclusion

Nuklear's font system provides a flexible approach to text rendering in immediate mode GUIs. By understanding the font atlas, font baking process, and glyph management, you can efficiently render text in various languages and styles within your Nuklear application.

---

# Page: Font Atlas

# Font Atlas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- nuklear.h
- src/CHANGELOG
- src/nuklear.h
- src/nuklear_buffer.c
- src/nuklear_color.c
- src/nuklear_combo.c
- src/nuklear_draw.c
- src/nuklear_font.c
- src/nuklear_internal.h
- src/nuklear_layout.c
- src/nuklear_popup.c
- src/nuklear_string.c
- src/nuklear_style.c
- src/nuklear_widget.c
- src/nuklear_window.c

</details>



The Font Atlas system in Nuklear is a core component responsible for managing fonts and efficiently rendering text. It provides a mechanism to load, process, and organize glyphs from TrueType fonts into a single texture atlas for optimized rendering. This page covers the font atlas structure, initialization process, and how fonts are added, baked, and utilized within the GUI system.

For information about general font configuration and usage, see [Font System](#5).
For specific details on font baking from TTF files, see [Font Baking](#5.2).

## Overview

The Font Atlas is a texture that contains all glyphs from all fonts loaded into Nuklear. This approach significantly improves performance by:

1. Minimizing texture switches during rendering
2. Maximizing memory efficiency through glyph packing
3. Providing a centralized system for font management

The system leverages STB TrueType and STB Rect Pack libraries for font loading and glyph packing, wrapped in a convenient API for integration with the Nuklear UI library.

```mermaid
graph TD
    A["Application"] --> B["nk_context"]
    B --> C["Font System"]
    C --> D["Font Atlas"]
    D --> E["Font Baking"]
    D --> F["Glyph Packing"]
    D --> G["Font Config"]
    
    E --> H["TrueType Parsing"]
    F --> I["Rectangle Packing"]
    
    D --> J["Renderer"]
    
    style D fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [src/nuklear_font.c:1-12](), [nuklear.h:460-495]()

## Font Atlas Structure

The Font Atlas is comprised of several key data structures that work together to manage fonts and glyphs.

### Key Components

```mermaid
classDiagram
    class nk_font_atlas {
        +struct nk_allocator permanent
        +struct nk_allocator temporary
        +struct nk_recti custom
        +struct nk_cursor* cursors
        +struct nk_font_config* config
        +struct nk_font* fonts
        +nk_handle texture
        +int tex_width
        +int tex_height
    }
    
    class nk_font {
        +struct nk_user_font handle
        +struct nk_baked_font info
        +struct nk_font_glyph* glyphs
        +const struct nk_font_glyph* fallback
        +float scale
        +nk_handle texture
    }
    
    class nk_font_config {
        +const void* ttf_blob
        +nk_size ttf_size
        +float size
        +enum nk_font_coord_type coord_type
        +const nk_rune* range
        +nk_bool merge_mode
    }
    
    class nk_font_glyph {
        +nk_rune codepoint
        +float xadvance
        +float x0, y0, x1, y1
        +float u0, v0, u1, v1
        +float w, h
    }
    
    class nk_user_font {
        +float height
        +nk_handle userdata
        +nk_text_width_f width
        +nk_query_font_glyph_f query
        +nk_handle texture
    }
    
    nk_font_atlas --> nk_font_config: "config"
    nk_font_atlas --> nk_font: "fonts"
    nk_font --> nk_font_glyph: "glyphs"
    nk_font --> nk_user_font: "handle"
```

Sources: [nuklear.h:460-495](), [src/nuklear_font.c:28-47]()

## Font Atlas Workflow

The Font Atlas follows a specific workflow to initialize, configure, and finalize the font system.

### Initialization and Usage Sequence

```mermaid
sequenceDiagram
    participant App as Application
    participant Atlas as nk_font_atlas
    participant Baker as Font Baker
    participant Config as Font Config
    
    App->>Atlas: Initialize (nk_font_atlas_init)
    App->>Atlas: Begin (nk_font_atlas_begin)
    
    loop For Each Font
        App->>Config: Create font configuration
        App->>Atlas: Add font (nk_font_atlas_add)
    end
    
    App->>Atlas: Bake (nk_font_atlas_bake)
    Atlas->>Baker: Calculate memory requirements
    Atlas->>Baker: Pack glyphs
    Atlas->>Baker: Render glyphs to texture
    
    App->>Atlas: End (nk_font_atlas_end)
    Atlas-->>App: Return default font
    
    App->>App: Set font in nk_context
```

Sources: [src/nuklear_font.c:116-147](), [src/nuklear_font.c:162-279](), [src/nuklear_font.c:280-392]()

## Font Atlas API

The Font Atlas API provides functions to manage the entire lifecycle of fonts in Nuklear.

### Core Functions

| Function | Description |
|----------|-------------|
| `nk_font_atlas_init` | Initializes the font atlas with specified allocators |
| `nk_font_atlas_begin` | Begins the font atlas building process |
| `nk_font_atlas_add` | Adds a font to the atlas using configuration |
| `nk_font_atlas_bake` | Bakes all added fonts into a texture atlas |
| `nk_font_atlas_end` | Finalizes the atlas and returns the default font |
| `nk_font_atlas_cleanup` | Frees all temporary resources |

Sources: [nuklear.h:4105-4264]()

### Font Configuration

The `nk_font_config` structure controls how fonts are added to the atlas:

```c
struct nk_font_config {
    void *ttf_blob;          /* TTF file data (or NULL) */
    nk_size ttf_size;        /* TTF file size */
    float height;            /* Font height in pixels */
    float spacing;           /* Extra character spacing */
    const nk_rune *range;    /* Array of unicode ranges (2 values per range, zero terminated) */
    nk_font_coordinate_type coordinate_type; /* PIXEL or UV coordinates */
    enum nk_allocation_type allocation_type; /* Per-font or shared allocation */
    nk_bool merge_mode;      /* Merge font with previous font */
    nk_bool pixel_snap;      /* Align glyphs to pixel boundary */
    struct nk_font *font;    /* (Optional) user-provided font to configure */
};
```

Sources: [nuklear.h:4105-4130]()

### Font Glyph Ranges

Nuklear provides predefined glyph ranges for different character sets:

| Function | Character Set |
|----------|---------------|
| `nk_font_default_glyph_ranges` | ASCII (0x0020-0x00FF) |
| `nk_font_chinese_glyph_ranges` | Chinese and common |
| `nk_font_cyrillic_glyph_ranges` | Cyrillic and common |
| `nk_font_korean_glyph_ranges` | Korean and common |

Sources: [src/nuklear_font.c:74-115]()

## Font Baking Process

The font baking process involves several steps to transform font data into renderable glyphs.

### Internal Baking Structure

```mermaid
graph TD
    A["nk_font_atlas_begin"] --> B["Calculate memory requirements"]
    B --> C["Allocate temporary memory for baking"]
    C --> D["Setup font baker"]
    
    E["nk_font_atlas_add"] --> F["Setup font configurations"]
    F --> G["Store font configurations in atlas"]
    
    H["nk_font_atlas_bake"] --> I["Calculate texture size"]
    I --> J["Pack font glyphs"]
    J --> K["Render glyphs to texture"]
    
    L["nk_font_atlas_end"] --> M["Create font objects"]
    M --> N["Initialize font metrics"]
    N --> O["Set up glyph data"]
    O --> P["Clean up temporary resources"]
    P --> Q["Return default font"]
```

Sources: [src/nuklear_font.c:116-147](), [src/nuklear_font.c:148-280](), [src/nuklear_font.c:281-392]()

### Glyph Packing Algorithm

The font atlas uses STB Rect Pack to efficiently arrange glyphs in the texture:

1. First, it calculates the total number of glyphs across all fonts
2. For each font, it extracts glyph metrics and generates rectangles
3. The packing algorithm arranges these rectangles to minimize wasted space
4. Finally, each glyph is rendered into its allocated rectangle

This approach maximizes texture utilization and rendering performance.

Sources: [src/nuklear_font.c:162-279]()

## Memory Management

The Font Atlas uses two allocators:

1. **Permanent Allocator**: Used for long-term storage of font data that persists throughout the application lifetime
2. **Temporary Allocator**: Used during the baking process and cleaned up afterward

This dual-allocator approach allows for efficient memory usage while providing flexibility for custom memory management.

```mermaid
graph LR
    A["Font Atlas"] --> B["Permanent Allocator"]
    A --> C["Temporary Allocator"]
    
    B --> D["Font Objects"]
    B --> E["Glyph Data"]
    B --> F["Font Configuration"]
    
    C --> G["Baking Structures"]
    C --> H["Temporary Rectangles"]
    C --> I["Glyph Packing Data"]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [nuklear.h:4105-4130](), [src/nuklear_font.c:116-147]()

## Usage Example

### Basic Font Atlas Setup

This pseudo-code example demonstrates the typical flow for initializing a font atlas:

```c
// Initialize font atlas
struct nk_font_atlas atlas;
nk_font_atlas_init_default(&atlas);
nk_font_atlas_begin(&atlas);

// Add a font with default configuration
struct nk_font_config config = nk_font_config(0);
config.size = 14.0f;
config.range = nk_font_default_glyph_ranges();
struct nk_font *font = nk_font_atlas_add(&atlas, "path/to/font.ttf", 14.0f, &config);

// Bake the font atlas into a texture
const void *image_data;
int width, height;
image_data = nk_font_atlas_bake(&atlas, &width, &height, NK_FONT_ATLAS_RGBA32);

// Upload texture to GPU (backend-specific)
int tex_id = upload_texture(image_data, width, height);

// End the font atlas building process
nk_font_atlas_end(&atlas, nk_handle_id(tex_id), NULL);

// Set the font in the Nuklear context
nk_style_set_font(&ctx, &font->handle);
```

Sources: [nuklear.h:4105-4264]()

## Advanced Features

### Font Merging

Font merging allows combining multiple fonts into a single logical font:

```c
struct nk_font_config config1 = nk_font_config(0);
config1.range = nk_font_default_glyph_ranges();
struct nk_font *primary_font = nk_font_atlas_add(&atlas, "primary.ttf", 14.0f, &config1);

struct nk_font_config config2 = nk_font_config(0);
config2.merge_mode = nk_true;  // Enable merge mode
config2.range = nk_font_cyrillic_glyph_ranges();
nk_font_atlas_add(&atlas, "cyrillic.ttf", 14.0f, &config2);
```

When a glyph isn't found in the primary font, Nuklear will search for it in the merged fonts.

Sources: [src/nuklear_font.c:280-392]()

### Custom Font Callbacks

For advanced cases, you can create custom font implementations by providing your own font callbacks:

```c
float my_text_width(nk_handle handle, float height, const char *text, int len) {
    // Custom text width calculation
}

void my_query_glyph(nk_handle handle, float height, struct nk_user_font_glyph *glyph, 
                    nk_rune codepoint, nk_rune next_codepoint) {
    // Custom glyph information
}

struct nk_user_font custom_font;
custom_font.userdata = nk_handle_ptr(my_font_data);
custom_font.height = 15.0f;
custom_font.width = my_text_width;
custom_font.query = my_query_glyph;
```

Sources: [src/nuklear_font.c:446-533]()

## Implementation Details

The font atlas takes advantage of several optimization techniques:

1. **Deferred baking**: Fonts are added to the atlas but not processed until explicitly baked
2. **Efficient packing**: Maximizes texture space utilization through rectangle packing
3. **Memory control**: Separate temporary and permanent allocators for different phases
4. **Font fallbacks**: Support for fallback characters when glyphs aren't found
5. **Flexible coordinates**: Support for both pixel and UV coordinates

These optimizations make the font atlas system both powerful and efficient for real-time GUI rendering.

Sources: [src/nuklear_font.c:162-279](), [src/nuklear_font.c:280-392](), [src/nuklear_font.c:534-562]()

---

# Page: Font Baking

# Font Baking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- example/stb_image.h
- nuklear.h
- src/CHANGELOG
- src/nuklear.h
- src/nuklear_buffer.c
- src/nuklear_color.c
- src/nuklear_combo.c
- src/nuklear_draw.c
- src/nuklear_font.c
- src/nuklear_internal.h
- src/nuklear_layout.c
- src/nuklear_popup.c
- src/nuklear_string.c
- src/nuklear_style.c
- src/nuklear_widget.c
- src/nuklear_window.c

</details>



Font baking in Nuklear is the process of converting font files (such as TTF) into a format that can be efficiently rendered by the GUI library. It involves generating a texture atlas containing all necessary glyphs and their associated metrics for fast text rendering. This page covers the font baking process, its components, and how to use it in your applications.

For information about the general font system and using fonts after they're baked, see [Font System](#5).

## Purpose

Nuklear's font baking system serves the following purposes:

1. Convert vector font formats (TTF/OTF) into texture-based raster glyphs
2. Pack multiple glyphs efficiently into a texture atlas
3. Generate metrics for each glyph to enable proper text rendering
4. Support Unicode text through customizable glyph ranges
5. Allow custom data (like icons) to be integrated into font textures

Font baking is optional in Nuklear and only available when the `NK_INCLUDE_FONT_BAKING` flag is defined, as it depends on `stb_truetype` and `stb_rect_pack` to load and process font files.

Sources: [nuklear.h:104-106](), [src/nuklear_font.c:4-21]()

## Font Baking Process Overview

The font baking process transforms vector font files into texture atlases containing rasterized glyphs with associated metrics. Here's an overview of how it works:

```mermaid
flowchart TD
    A["Application"] --> B["1. Configure Font"]
    B --> C["2. Calculate Memory"]
    C --> D["3. Initialize Font Baker"]
    D --> E["4. Pack Glyphs"]
    E --> F["5. Render Glyphs"]
    F --> G["6. Convert Output Format"]
    G --> H["7. Initialize Font"]
    H --> I["Ready for Text Rendering"]
    
    style A stroke-width:1px
    style I stroke-width:1px
```

1. **Configure Font**: Set up font parameters, select glyph ranges, and specify font size
2. **Calculate Memory**: Determine memory requirements using `nk_font_baker_memory()`
3. **Initialize Font Baker**: Set up the baker with `nk_font_baker()`
4. **Pack Glyphs**: Arrange glyphs in the texture using `nk_font_bake_pack()`
5. **Render Glyphs**: Render each glyph into the texture using `nk_font_bake()`
6. **Convert Output Format**: Convert to desired pixel format using `nk_font_bake_convert()`
7. **Initialize Font**: Set up the font with `nk_font_init()` for use in rendering

Sources: [src/nuklear_font.c:27-392]()

## Key Data Structures

The font baking process involves several important structures that manage different aspects of font handling:

```mermaid
classDiagram
    class nk_font_baker {
      struct nk_allocator alloc
      stb_pack_context spc
      struct nk_font_bake_data* build
      stbtt_packedchar* packed_chars
      struct stbrp_rect* rects
      stbtt_pack_range* ranges
    }
    
    class nk_font_bake_data {
      struct stbtt_fontinfo info
      struct stbrp_rect* rects
      stbtt_pack_range* ranges
      nk_rune range_count
    }
    
    class nk_font_config {
      void* ttf_blob
      nk_size ttf_size
      float height
      float merge_mode
      const nk_rune* range
      float oversample_h
      float oversample_v
      nk_bool pixel_snap
      struct nk_vec2 spacing
    }
    
    class nk_font {
      float height
      float scale
      struct nk_user_font handle
      struct nk_baked_font info
      nk_handle atlas
      struct nk_font_glyph* glyphs
      const nk_rune* fallback_glyph
    }
    
    class nk_font_atlas {
      struct nk_allocator permanent
      struct nk_allocator temporary
      struct nk_recti custom
      struct nk_cursor cursors[NK_CURSOR_COUNT]
      int glyph_count
      struct nk_font_glyph* glyphs
      struct nk_font** fonts
      struct nk_font_config* config
      int font_num
    }
    
    nk_font_baker --> nk_font_bake_data: contains
    nk_font_atlas --> nk_font: contains
    nk_font_atlas --> nk_font_config: contains
    nk_font --> "nk_font_glyph": references
```

Sources: [src/nuklear_font.c:28-42](), [nuklear.h:3863-3878](), [nuklear.h:3963-3996]()

## Font Configuration

Before baking a font, you need to configure it using a `struct nk_font_config`. This structure defines how the font will be processed, including:

- Font size (`height`)
- Glyph ranges to include (`range`)
- Oversampling factors (`oversample_h`, `oversample_v`)
- Spacing between glyphs (`spacing`)
- Pixel snapping option (`pixel_snap`)

### Glyph Ranges

Nuklear provides several predefined glyph ranges for common character sets:

| Function | Description | Unicode Range |
|----------|-------------|--------------|
| `nk_font_default_glyph_ranges()` | ASCII characters | 0x0020-0x00FF |
| `nk_font_chinese_glyph_ranges()` | Chinese characters plus ASCII | Multiple ranges |
| `nk_font_cyrillic_glyph_ranges()` | Cyrillic characters plus ASCII | Multiple ranges |
| `nk_font_korean_glyph_ranges()` | Korean characters plus ASCII | Multiple ranges |

You can also define custom glyph ranges by creating an array of `nk_rune` pairs, where each pair represents the start and end of a Unicode range, terminated by 0.

```c
// Example of a custom glyph range
static const nk_rune custom_range[] = {
    0x0020, 0x007F,  // Basic Latin
    0x00A0, 0x00FF,  // Latin-1 Supplement
    0x0100, 0x017F,  // Latin Extended-A
    0
};
```

Sources: [src/nuklear_font.c:74-115](), [nuklear.h:3963-3979]()

## Memory Management

Font baking requires memory for various operations. Nuklear provides functions to calculate and allocate this memory:

```mermaid
flowchart LR
    A["nk_font_baker_memory()"] --> B["Calculate required memory"]
    B --> C["Allocate temporary workspace"]
    C --> D["nk_font_baker()"]
    D --> E["Set up baker structures"]
    
    subgraph "Memory Usage"
        F["Glyph Rectangles"]
        G["Pack Ranges"]
        H["Packed Characters"]
        I["Bake Data"]
        J["Baker Structure"]
    end
    
    E --> F
    E --> G
    E --> H
    E --> I
    E --> J
```

The `nk_font_baker_memory()` function calculates the total memory required for:
- Rectangles for each glyph in the stb_rect_pack algorithm
- Pack ranges for different Unicode ranges
- Packed character data for each glyph
- Font bake data for each font being baked
- The font baker structure itself

All memory is allocated in a single block and then partitioned for different purposes, making memory management simpler.

Sources: [src/nuklear_font.c:116-161]()

## Texture Atlas Generation

The texture atlas is generated through a multi-step process:

1. **Pack Planning**: Determine the size of the texture atlas and plan glyph placement
2. **Rectangle Packing**: Use a rectangle packing algorithm to efficiently arrange glyphs
3. **Glyph Rendering**: Render each glyph into its allocated rectangle
4. **Custom Data Insertion**: Optionally add custom data to the atlas

```mermaid
flowchart TD
    A["nk_font_bake_pack()"] --> B["Determine Atlas Size"]
    B --> C["Initialize Packer"]
    C --> D["Add Custom Rectangle (optional)"]
    D --> E["For Each Font"]
    E --> F["Gather Font Rectangles"]
    F --> G["Pack Rectangles"]
    G --> H["Update Atlas Height"]
    
    I["nk_font_bake()"] --> J["For Each Font"]
    J --> K["Set Pixel Buffer"]
    K --> L["Render Glyphs"]
    L --> M["Generate Glyph Metrics"]
```

The packing algorithm tries to fit all glyphs in a compact arrangement, starting with a width of 512 or 1024 pixels depending on the number of glyphs, and increasing the height as needed. The resulting texture atlas contains all glyphs positioned to maximize space usage.

Sources: [src/nuklear_font.c:162-278](), [src/nuklear_font.c:280-392]()

## Glyph Rendering and Metrics

After planning the atlas layout, Nuklear renders each glyph and computes its metrics:

```mermaid
flowchart LR
    A["stbtt_PackFontRangesRenderIntoRects()"] --> B["Render each glyph"]
    
    B --> C["For each glyph"] 
    C --> D["Create packed quad"]
    D --> E["Calculate metrics"]
    
    subgraph "Glyph Metrics"
        F["Position (x0,y0,x1,y1)"]
        G["Texture Coordinates (u0,v0,u1,v1)"]
        H["Advance Width (xadvance)"]
    end
    
    E --> F
    E --> G
    E --> H
```

Each glyph in the atlas has associated metrics stored in a `struct nk_font_glyph`:
- Position and size in pixels
- Texture coordinates in the atlas
- Advance width for proper character spacing
- Codepoint for character identification

These metrics are essential for correctly positioning glyphs when rendering text.

Sources: [src/nuklear_font.c:315-389]()

## Custom Data in Font Atlas

The font atlas can also include custom data like icons alongside glyphs. This is handled by:

```mermaid
flowchart LR
    A["nk_font_bake_custom_data()"] --> B["Input custom bitmap data"]
    B --> C["Place in reserved atlas region"]
    C --> D["Use white/black pixel values"]
    
    E["Custom icon/data"] --> F["Application code"]
    F --> A
    D --> G["Custom data in atlas"]
    G --> H["Use with nk_image in UI"]
```

To add custom data:
1. Reserve space in the atlas during packing with a custom rectangle
2. Use `nk_font_bake_custom_data()` to copy pixel data into the reserved space
3. Use the region as an image in your UI (icons, custom graphics, etc.)

Sources: [src/nuklear_font.c:393-420]()

## Converting Font Data

After baking, the font data may need to be converted to a specific format for rendering:

```mermaid
flowchart TD
    A["Raw Pixels"] --> B["nk_font_bake_convert()"]
    B --> C["Convert to RGBA Format"]
    C --> D["Ready for GPU Upload"]
```

The `nk_font_bake_convert()` function converts the raw pixel data from the font baking process into a format that is suitable for GPU texture upload, typically 32-bit RGBA pixels.

Sources: [src/nuklear_font.c:421-439]()

## Using Baked Fonts

After baking, initialize the font with `nk_font_init()` to make it ready for text rendering:

```mermaid
flowchart LR
    A["nk_font_init()"] --> B["Set up font metrics"]
    B --> C["Link to atlas texture"]
    C --> D["Configure fallback glyph"]
    D --> E["Set up user font handle"]
```

The initialized font can then be used for text rendering, with the metrics and texture coordinates enabling proper glyph placement and rendering.

Sources: [src/nuklear_font.c:534-562]()

## Example Usage

Here's a simplified example of the font baking process:

```c
struct nk_font_atlas atlas;
nk_font_atlas_init_default(&atlas);
nk_font_atlas_begin(&atlas);

// Configure font
struct nk_font_config config = nk_font_config(0);
config.range = nk_font_default_glyph_ranges();
config.height = 15.0f;
config.oversample_h = 3;
config.oversample_v = 2;

// Add font to atlas
struct nk_font *font = nk_font_atlas_add_from_file(&atlas, "path/to/font.ttf", 
                                                 15.0f, &config);

// Bake and finalize atlas
const void *image_data;
int width, height;
image_data = nk_font_atlas_bake(&atlas, &width, &height, NK_FONT_ATLAS_RGBA32);

// Upload texture to graphics API
int texture_id = upload_texture(image_data, width, height);

// Set up atlas with texture
nk_font_atlas_end(&atlas, nk_handle_id(texture_id), NULL);

// Set default font in context
nk_init_default(&ctx, &font->handle);
```

This example demonstrates the basic steps to load a font file, bake it into an atlas, upload the atlas texture to your graphics API, and use the resulting font in your Nuklear context.

Sources: [nuklear.h:4125-4180]()

## Advanced Topics

### Multiple Fonts

You can bake multiple fonts into a single atlas by adding them before baking:

```mermaid
flowchart TD
    A["Font Atlas"] --> B["Add Font 1"]
    A --> C["Add Font 2"]
    A --> D["Add Font 3"]
    B --> E["Bake Atlas"]
    C --> E
    D --> E
    E --> F["Single Texture"]
    F --> G["Multiple Font Handles"]
```

Each font gets its own region in the atlas texture and its own `struct nk_font` instance, but they all share the same texture, saving GPU memory and texture bindings.

### Merged Fonts

Nuklear supports merging multiple fonts by setting `merge_mode = nk_true` in the font configuration:

```c
struct nk_font_config config1 = nk_font_config(0);
config1.range = nk_font_default_glyph_ranges();
struct nk_font *latin_font = nk_font_atlas_add_from_file(&atlas, "latin.ttf", 15.0f, &config1);

struct nk_font_config config2 = nk_font_config(0);
config2.merge_mode = nk_true;  // Merge with previous font
config2.range = nk_font_japanese_glyph_ranges();
nk_font_atlas_add_from_file(&atlas, "japanese.ttf", 15.0f, &config2);
```

This creates a single font that combines glyphs from multiple font files, useful for supporting multiple languages with specialized fonts.

Sources: [nuklear.h:4001-4048](), [src/nuklear_font.c:314-390]()

## Performance Considerations

Font baking can be memory and CPU-intensive. Consider these performance tips:

1. **Limit Glyph Ranges**: Only include the character ranges your application needs
2. **Optimize Atlas Size**: Smaller atlases load faster but may have lower quality glyphs
3. **Caching**: Bake fonts once and serialize the atlas to avoid re-baking on startup
4. **Oversampling**: Higher oversampling values improve quality but increase memory usage
5. **Font Size**: Smaller font sizes require less memory and rendering time

Sources: [src/nuklear_font.c:259-270](), [nuklear.h:3963-3979]()

## Conclusion

Font baking is a crucial part of Nuklear's text rendering pipeline. By converting vector fonts to texture atlases, it enables efficient text rendering while maintaining quality and flexibility. The process is highly configurable, allowing applications to optimize for their specific needs and supported languages.

When implementing font baking in your application, consider your target platforms, language requirements, and performance constraints to make appropriate choices for font configuration and atlas generation.

---

# Page: Backend Integrations

# Backend Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demo/d3d11/nuklear_d3d11.h
- demo/d3d12/nuklear_d3d12.h
- demo/d3d9/build.bat
- demo/d3d9/nuklear_d3d9.h
- demo/gdi/nuklear_gdi.h
- demo/gdip/nuklear_gdip.h
- demo/glfw_opengl2/nuklear_glfw_gl2.h
- demo/glfw_opengl3/nuklear_glfw_gl3.h
- demo/glfw_opengl4/Makefile
- demo/glfw_opengl4/main.c
- demo/glfw_opengl4/nuklear_glfw_gl4.h
- demo/sdl_opengl2/nuklear_sdl_gl2.h
- demo/sdl_opengl3/nuklear_sdl_gl3.h
- demo/sdl_opengles2/nuklear_sdl_gles2.h
- demo/sdl_renderer/main.c
- demo/sdl_renderer/nuklear_sdl_renderer.h
- demo/sdl_vulkan/nuklear_sdl_vulkan.h

</details>



This page provides an overview of Nuklear's backend integration system, which allows the immediate mode GUI library to be used with various windowing systems and rendering APIs. Nuklear's design separates its core GUI logic from platform-specific rendering code, enabling the library to work across different graphics APIs and environments.

## Overview

Nuklear provides backend integrations for multiple windowing systems and rendering APIs, allowing developers to use the library with their preferred graphics pipeline. Each backend handles the conversion of Nuklear's abstract drawing commands into API-specific rendering calls.

```mermaid
graph TD
    subgraph "Nuklear Core"
        A["Nuklear Context"]
        B["Drawing Commands"]
    end
    
    subgraph "Backend Integrations"
        C1["SDL Backends"]
        C2["GLFW Backends"]
        C3["Windows-specific Backends"]
        C4["DirectX Backends"]
    end
    
    subgraph "Graphics APIs"
        D1["OpenGL 2/3/4"]
        D2["OpenGL ES 2"]
        D3["Vulkan"]
        D4["Direct3D 9/11/12"]
        D5["GDI/GDI+"]
        D6["SDL Renderer"]
    end
    
    A --> B
    B --> C1
    B --> C2
    B --> C3
    B --> C4
    
    C1 --> D1
    C1 --> D2
    C1 --> D3
    C1 --> D6
    C2 --> D1
    C3 --> D5
    C4 --> D4
```

Sources: [demo/glfw_opengl3/nuklear_glfw_gl3.h:1-75](), [demo/sdl_opengl3/nuklear_sdl_gl3.h:1-40](), [demo/gdi/nuklear_gdi.h:1-35]()

## Integration Architecture

Each backend integration provides a similar set of functions to initialize, render, and handle input for Nuklear. The backends translate Nuklear's platform-agnostic drawing commands into API-specific rendering instructions.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant NK as "Nuklear Context"
    participant Backend as "Backend Integration"
    participant Renderer as "Graphics API"
    
    App->>Backend: Initialize (nk_xxx_init)
    Backend->>NK: Create context
    App->>Backend: Setup fonts (nk_xxx_font_stash_begin/end)
    
    loop Each Frame
        App->>Backend: Process events (nk_xxx_handle_event)
        Backend->>NK: Input events
        App->>NK: Define UI (nk_begin/nk_layout/nk_end)
        NK->>Backend: Generate draw commands
        Backend->>Renderer: Convert & execute draw commands
        Renderer->>App: Present to screen
    end
    
    App->>Backend: Shutdown (nk_xxx_shutdown)
    Backend->>NK: Free resources
```

Sources: [demo/glfw_opengl3/nuklear_glfw_gl3.h:60-65](), [demo/sdl_opengl2/nuklear_sdl_gl2.h:214-225](), [demo/sdl_opengl3/nuklear_sdl_gl3.h:188-296]()

## Backend Components

Each backend integration typically consists of the following components:

```mermaid
classDiagram
    class "Backend Integration" {
        +struct nk_xxx_device
        +struct nk_xxx_vertex
        +nk_xxx_init()
        +nk_xxx_shutdown()
        +nk_xxx_handle_event()
        +nk_xxx_render()
        +nk_xxx_font_stash_begin()
        +nk_xxx_font_stash_end()
    }
    
    class "Device State" {
        +buffer cmds
        +nulltexture tex_null
        +vertex/index buffers
        +shaders/programs
        +API-specific resources
    }
    
    class "Vertex Structure" {
        +position[2]
        +uv[2]
        +color[4]
    }
    
    "Backend Integration" --> "Device State" : contains
    "Backend Integration" --> "Vertex Structure" : uses
    "Backend Integration" --> "nk_context" : manages
```

Sources: [demo/glfw_opengl3/nuklear_glfw_gl3.h:27-57](), [demo/sdl_opengl3/nuklear_sdl_gl3.h:45-63](), [demo/gdi/nuklear_gdi.h:45-59]()

## Available Backend Integrations

Nuklear provides numerous backend integrations for different platforms and rendering APIs:

| Category | Backend | Description | Header File |
|----------|---------|-------------|------------|
| **SDL** | SDL + OpenGL 2 | SDL with OpenGL 2 renderer | nuklear_sdl_gl2.h |
| | SDL + OpenGL 3 | SDL with OpenGL 3 renderer | nuklear_sdl_gl3.h |
| | SDL + OpenGL ES 2 | SDL with OpenGL ES 2 renderer | nuklear_sdl_gles2.h |
| | SDL Renderer | SDL's built-in renderer | nuklear_sdl_renderer.h |
| | SDL + Vulkan | SDL with Vulkan renderer | nuklear_sdl_vulkan.h |
| **GLFW** | GLFW + OpenGL 2 | GLFW with OpenGL 2 renderer | nuklear_glfw_gl2.h |
| | GLFW + OpenGL 3 | GLFW with OpenGL 3 renderer | nuklear_glfw_gl3.h |
| | GLFW + OpenGL 4 | GLFW with OpenGL 4 renderer | nuklear_glfw_gl4.h |
| **Windows** | GDI | Windows GDI renderer | nuklear_gdi.h |
| | GDI+ | Windows GDI+ renderer | nuklear_gdip.h |
| **DirectX** | Direct3D 9 | Direct3D 9 renderer | nuklear_d3d9.h |
| | Direct3D 11 | Direct3D 11 renderer | nuklear_d3d11.h |
| | Direct3D 12 | Direct3D 12 renderer | nuklear_d3d12.h |

Sources: All source files provided

## Backend Usage Pattern

While each backend has its specific initialization process, they generally follow a similar usage pattern:

### 1. Initialization

```c
// Example with GLFW + OpenGL 3
struct nk_context* ctx = nk_glfw3_init(window, NK_GLFW3_INSTALL_CALLBACKS);
```

### 2. Font Setup

```c
// Example with SDL + OpenGL 3
struct nk_font_atlas* atlas;
nk_sdl_font_stash_begin(&atlas);
// Add fonts to atlas
nk_sdl_font_stash_end();
```

### 3. Main Loop

```c
// Example with GLFW + OpenGL 3
while (!glfwWindowShouldClose(window)) {
    // Input
    glfwPollEvents();
    nk_glfw3_new_frame();
    
    // GUI definition
    if (nk_begin(ctx, "Demo", nk_rect(50, 50, 230, 250), NK_WINDOW_BORDER|NK_WINDOW_MOVABLE)) {
        // Define UI elements
        nk_layout_row_static(ctx, 30, 80, 1);
        if (nk_button_label(ctx, "Button"))
            printf("Button pressed\n");
        nk_end(ctx);
    }
    
    // Render
    nk_glfw3_render(NK_ANTI_ALIASING_ON);
    glfwSwapBuffers(window);
}
```

### 4. Shutdown

```c
// Example with GLFW + OpenGL 3
nk_glfw3_shutdown();
```

Sources: [demo/glfw_opengl4/main.c:81-146](), [demo/sdl_renderer/main.c:77-150]()

## Backend Implementation Details

### Event Handling

Backend integrations translate platform-specific input events into Nuklear events:

```mermaid
graph TD
    A["Platform Event\n(e.g., SDL_Event, GLFW callback)"]
    B["Backend Event Handler\n(e.g., nk_sdl_handle_event)"]
    C["Nuklear Input System"]
    D["Nuklear Widget State Updates"]
    
    A --> B
    B --> |"Translates to Nuklear input"| C
    C --> D
```

For example, mouse clicks are translated into Nuklear button events:

```c
// From SDL backend
case SDL_MOUSEBUTTONDOWN:
    nk_input_button(ctx, NK_BUTTON_LEFT, x, y, down);
    break;
```

Sources: [demo/glfw_opengl3/nuklear_glfw_gl3.h:377-392](), [demo/sdl_opengl3/nuklear_sdl_gl3.h:372-465]()

### Rendering Process

The rendering process in backend integrations typically follows these steps:

```mermaid
graph TD
    A["Setup Render State\n(Blending, Viewport, etc.)"]
    B["Convert Nuklear Commands\nto Vertex Data"]
    C["Setup Shaders/Programs"]
    D["Bind Buffers/Textures"]
    E["Execute Draw Commands"]
    F["Restore Original Render State"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

This process involves:
1. Setting up the appropriate rendering state (blending, viewport, etc.)
2. Converting Nuklear's commands to vertices and indices
3. Setting up shaders and uniforms
4. Binding vertex and index buffers
5. Iterating through draw commands and executing them
6. Restoring the original rendering state

Sources: [demo/glfw_opengl3/nuklear_glfw_gl3.h:107-315](), [demo/sdl_opengl3/nuklear_sdl_gl3.h:177-296](), [demo/gdi/nuklear_gdi.h:535-551]()

## Creating Custom Backend Integrations

To create a custom backend integration, you need to implement several components:

1. **Device State**: A structure to hold backend-specific rendering resources
2. **Vertex Structure**: Defines the format of vertices for your renderer
3. **Core Functions**:
   - Initialization function
   - Font setup functions
   - Event handling function
   - Rendering function
   - Shutdown function

The key steps are:
1. Initialize Nuklear context with appropriate callbacks
2. Set up vertex/index buffers compatible with your renderer
3. Create a conversion mechanism from Nuklear commands to renderer commands
4. Implement proper event translation from your windowing system to Nuklear
5. Ensure proper cleanup of all resources

Sources: All backend implementation files

## Typical Backend Implementation

A simplified view of a backend implementation includes:

```mermaid
graph TD
    subgraph "Backend Header"
        A1["API Declarations"]
        A2["Data Structures"]
    end
    
    subgraph "Implementation Section"
        B1["Device Creation/Management"]
        B2["Font Handling"]
        B3["Input Processing"]
        B4["Command Conversion"]
        B5["Rendering Logic"]
        B6["Resource Cleanup"]
    end
    
    A1 --> B1
    A1 --> B2
    A1 --> B3
    A1 --> B5
    A1 --> B6
    
    A2 --> B1
    A2 --> B4
    
    B1 --> B5
    B2 --> B5
    B3 --> B4
    B4 --> B5
```

Sources: [demo/glfw_opengl3/nuklear_glfw_gl3.h:13-565](), [demo/sdl_opengl3/nuklear_sdl_gl3.h:13-477]()

## Conclusion

Nuklear's backend integration system allows the library to work with a wide range of windowing systems and rendering APIs. By understanding the integration architecture and following the established patterns, developers can use Nuklear with their preferred graphics pipeline or even create custom integrations for specific platforms or rendering systems.

For more information about specific backend implementations, refer to the header files in the demo directory of the Nuklear repository. For information about the core Nuklear API, see [Core Architecture](#3).

---

# Page: SDL Integration

# SDL Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demo/glfw_opengl2/main.c
- demo/glfw_opengl3/main.c
- demo/sdl_opengl2/main.c
- demo/sdl_opengl2/nuklear_sdl_gl2.h
- demo/sdl_opengl3/main.c
- demo/sdl_opengl3/nuklear_sdl_gl3.h
- demo/sdl_opengles2/nuklear_sdl_gles2.h
- demo/sdl_renderer/nuklear_sdl_renderer.h
- demo/sdl_vulkan/nuklear_sdl_vulkan.h
- demo/x11_opengl2/main.c
- demo/x11_opengl3/main.c

</details>



This page documents the integration of Nuklear with the SDL (Simple DirectMedia Layer) library. Nuklear provides several SDL backend implementations, allowing users to render Nuklear GUIs using various graphics APIs via SDL. For other platform integrations, see [Backend Integrations](#6).

## Overview of SDL Backends

Nuklear offers four primary SDL backend implementations, each targeting different graphics APIs:

| Backend | Header File | Graphics API | Use Case |
|---------|-------------|--------------|----------|
| SDL OpenGL 2 | nuklear_sdl_gl2.h | OpenGL 2.1 | Legacy compatibility |
| SDL OpenGL 3 | nuklear_sdl_gl3.h | OpenGL 3.0+ | Modern desktop platforms |
| SDL Renderer | nuklear_sdl_renderer.h | SDL's Renderer API | Hardware-agnostic rendering |
| SDL OpenGL ES 2 | nuklear_sdl_gles2.h | OpenGL ES 2.0 | Mobile/embedded platforms |

**SDL Integration Architecture**

```mermaid
graph TD
    A["Application"] --> B["Nuklear Context (nk_context)"]
    B --> C["SDL Integration Layer"]
    C --> D1["SDL OpenGL2 Backend"] & D2["SDL OpenGL3 Backend"] & D3["SDL Renderer Backend"] & D4["SDL GLES2 Backend"]
    D1 --> E["OpenGL 2.1"]
    D2 --> F["OpenGL 3.0+"]
    D3 --> G["SDL Renderer"]
    D4 --> H["OpenGL ES 2.0"]
    E & F & G & H --> I["Graphics Hardware"]
```

Sources:
- [demo/sdl_opengl2/nuklear_sdl_gl2.h]()
- [demo/sdl_opengl3/nuklear_sdl_gl3.h]()
- [demo/sdl_renderer/nuklear_sdl_renderer.h]()
- [demo/sdl_opengles2/nuklear_sdl_gles2.h]()

## Common API

All SDL backends share a common set of core functions, making it easy to switch between rendering backends while maintaining the same application code.

### Core API Functions

```mermaid
graph TD
    A["nk_sdl_init"] --> B["Initialize Nuklear context"]
    C["nk_sdl_font_stash_begin/end"] --> D["Setup font system"]
    E["nk_sdl_handle_event"] --> F["Process input events"]
    G["nk_sdl_render"] --> H["Render GUI"]
    I["nk_sdl_handle_grab"] --> J["Handle mouse grabbing"]
    K["nk_sdl_shutdown"] --> L["Clean up resources"]
```

| Function | Description |
|----------|-------------|
| `nk_sdl_init()` | Initializes Nuklear with SDL window |
| `nk_sdl_font_stash_begin()` | Begins font atlas setup |
| `nk_sdl_font_stash_end()` | Finalizes font atlas setup |
| `nk_sdl_handle_event()` | Processes SDL events for Nuklear |
| `nk_sdl_handle_grab()` | Handles mouse cursor grabbing/ungrabbing |
| `nk_sdl_render()` | Renders the Nuklear GUI |
| `nk_sdl_shutdown()` | Frees all resources |

Sources:
- [demo/sdl_opengl2/nuklear_sdl_gl2.h:16-24]()
- [demo/sdl_opengl3/nuklear_sdl_gl3.h:19-27]()
- [demo/sdl_renderer/nuklear_sdl_renderer.h:18-24]()
- [demo/sdl_opengles2/nuklear_sdl_gles2.h:22-30]()

### Typical Application Flow

**Initialization and Main Loop Flow**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant SDL as "SDL"
    participant NK as "Nuklear Context"
    participant Backend as "Rendering Backend"
    
    App->>SDL: SDL_Init()
    App->>SDL: SDL_CreateWindow()
    App->>SDL: SDL_GL_CreateContext()
    App->>NK: nk_sdl_init()
    
    App->>NK: nk_sdl_font_stash_begin()
    Note over App,NK: Load fonts if needed
    App->>NK: nk_sdl_font_stash_end()
    
    loop Main Loop
        App->>NK: nk_input_begin()
        loop Process Events
            App->>SDL: SDL_PollEvent()
            App->>NK: nk_sdl_handle_event()
        end
        App->>NK: nk_sdl_handle_grab()
        App->>NK: nk_input_end()
        
        Note over App,NK: Define UI with Nuklear API
        
        App->>Backend: nk_sdl_render()
        App->>SDL: SDL_GL_SwapWindow()
    end
    
    App->>NK: nk_sdl_shutdown()
    App->>SDL: SDL_GL_DeleteContext()
    App->>SDL: SDL_DestroyWindow()
    App->>SDL: SDL_Quit()
```

Sources:
- [demo/sdl_opengl3/main.c:82-214]()
- [demo/sdl_opengl2/main.c:78-214]()

## SDL OpenGL 2 Integration

The SDL OpenGL 2 backend is ideal for legacy support and simpler rendering needs. It uses fixed-function OpenGL pipeline.

### Core Functions

```c
struct nk_context* nk_sdl_init(SDL_Window *win);
void nk_sdl_font_stash_begin(struct nk_font_atlas **atlas);
void nk_sdl_font_stash_end(void);
int nk_sdl_handle_event(SDL_Event *evt);
void nk_sdl_render(enum nk_anti_aliasing);
void nk_sdl_shutdown(void);
void nk_sdl_handle_grab(void);
```

**Implementation Details**

The OpenGL 2 backend maintains state in a static `nk_sdl` structure containing:
- SDL window reference
- OpenGL device data
- Nuklear context
- Font atlas
- Timing information

Sources:
- [demo/sdl_opengl2/nuklear_sdl_gl2.h:16-24]()
- [demo/sdl_opengl2/nuklear_sdl_gl2.h:49-55]()

## SDL OpenGL 3 Integration

The SDL OpenGL 3 backend utilizes modern OpenGL features for improved performance. It requires OpenGL 3.0+ and uses shader-based rendering.

### Core Functions

```c
struct nk_context* nk_sdl_init(SDL_Window *win);
void nk_sdl_font_stash_begin(struct nk_font_atlas **atlas);
void nk_sdl_font_stash_end(void);
int nk_sdl_handle_event(SDL_Event *evt);
void nk_sdl_render(enum nk_anti_aliasing, int max_vertex_buffer, int max_element_buffer);
void nk_sdl_shutdown(void);
void nk_sdl_device_destroy(void);
void nk_sdl_device_create(void);
void nk_sdl_handle_grab(void);
```

**Implementation Details**

Compared to the OpenGL 2 backend, this implementation:
- Uses Vertex Array Objects (VAO)
- Implements custom GLSL shaders
- Provides more efficient rendering with uniform buffers
- Supports different shader versions for different platforms

Sources:
- [demo/sdl_opengl3/nuklear_sdl_gl3.h:19-27]()
- [demo/sdl_opengl3/nuklear_sdl_gl3.h:44-71]()
- [demo/sdl_opengl3/nuklear_sdl_gl3.h:73-104]()

## SDL Renderer Integration

The SDL Renderer backend uses SDL's hardware-accelerated 2D rendering API, making it more portable across different platforms and graphics hardware.

### Core Functions

```c
struct nk_context* nk_sdl_init(SDL_Window *win, SDL_Renderer *renderer);
void nk_sdl_font_stash_begin(struct nk_font_atlas **atlas);
void nk_sdl_font_stash_end(void);
int nk_sdl_handle_event(SDL_Event *evt);
void nk_sdl_render(enum nk_anti_aliasing);
void nk_sdl_shutdown(void);
void nk_sdl_handle_grab(void);
```

**Implementation Details**

This backend:
- Uses SDL's `SDL_RenderGeometryRaw` for rendering
- Includes special handling for clip rectangles
- Has compatibility fixes for older SDL versions with Metal rendering

Sources:
- [demo/sdl_renderer/nuklear_sdl_renderer.h:18-24]()
- [demo/sdl_renderer/nuklear_sdl_renderer.h:26-34]()
- [demo/sdl_renderer/nuklear_sdl_renderer.h:49-68]()

## SDL OpenGL ES 2 Integration

This backend targets mobile and embedded platforms by using OpenGL ES 2.0.

### Core Functions

```c
struct nk_context* nk_sdl_init(SDL_Window *win);
void nk_sdl_font_stash_begin(struct nk_font_atlas **atlas);
void nk_sdl_font_stash_end(void);
int nk_sdl_handle_event(SDL_Event *evt);
void nk_sdl_render(enum nk_anti_aliasing, int max_vertex_buffer, int max_element_buffer);
void nk_sdl_shutdown(void);
void nk_sdl_device_destroy(void);
void nk_sdl_device_create(void);
void nk_sdl_handle_grab(void);
```

**Implementation Details**

Similar to the OpenGL 3 backend but:
- Uses GLES 2.0 compatible shaders
- Modified for mobile/embedded compatibility
- Uses slightly different buffer management techniques

Sources:
- [demo/sdl_opengles2/nuklear_sdl_gles2.h:22-30]()
- [demo/sdl_opengles2/nuklear_sdl_gles2.h:46-75]()
- [demo/sdl_opengles2/nuklear_sdl_gles2.h:78-106]()

## Event Handling

All SDL backends share similar event handling code, translating SDL events to Nuklear input events.

**Event Handling Process**

```mermaid
flowchart TD
    A["SDL_Event"] --> B["nk_sdl_handle_event()"]
    B --> C{Event Type?}
    C -->|SDL_KEYUP/KEYDOWN| D["Process key input"]
    C -->|SDL_MOUSEBUTTONUP/DOWN| E["Process mouse button input"]
    C -->|SDL_MOUSEMOTION| F["Process mouse movement"]
    C -->|SDL_TEXTINPUT| G["Process text input"]
    C -->|SDL_MOUSEWHEEL| H["Process scroll input"]
    D & E & F & G & H --> I["Update Nuklear input state"]
```

The event handler:
1. Takes an SDL_Event
2. Identifies the event type
3. Translates it to appropriate Nuklear input calls
4. Returns 1 if the event was handled, 0 otherwise

Key handling maps SDL key codes to Nuklear key codes, with special handling for modifier keys like Ctrl for text operations (copy, paste, etc.).

Sources:
- [demo/sdl_opengl2/nuklear_sdl_gl2.h:262-356]()
- [demo/sdl_opengl3/nuklear_sdl_gl3.h:372-466]()
- [demo/sdl_renderer/nuklear_sdl_renderer.h:295-389]()
- [demo/sdl_opengles2/nuklear_sdl_gles2.h:372-466]()

## Rendering Implementation

Each backend implements rendering differently but follows the same general pattern.

**Rendering Process**

```mermaid
flowchart TD
    A["nk_sdl_render()"] --> B["Set up global graphics state"]
    B --> C["Create viewport/projection"]
    C --> D["Prepare vertex/index buffers"]
    D --> E["Convert Nuklear commands to vertex data"]
    E --> F["Process each draw command"]
    F --> G["Apply scissor rectangle"]
    G --> H["Draw primitives"]
    H --> I["Restore graphics state"]
```

The rendering implementation:
1. Sets up the rendering environment with appropriate state
2. Converts Nuklear's draw commands to graphics API-specific commands
3. Processes each draw command with proper clipping/scissoring
4. Restores the graphics state to its original condition

Sources:
- [demo/sdl_opengl2/nuklear_sdl_gl2.h:69-187]()
- [demo/sdl_opengl3/nuklear_sdl_gl3.h:189-296]()
- [demo/sdl_renderer/nuklear_sdl_renderer.h:85-200]()
- [demo/sdl_opengles2/nuklear_sdl_gles2.h:176-296]()

## Font System Integration

All SDL backends use the same approach for font handling, integrated with Nuklear's font atlas system.

**Font Loading Process**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Atlas as "Font Atlas"
    participant Backend as "SDL Backend"
    
    App->>Backend: nk_sdl_font_stash_begin(&atlas)
    App->>Atlas: nk_font_atlas_add_from_file()
    App->>Backend: nk_sdl_font_stash_end()
    Backend->>Atlas: nk_font_atlas_bake()
    Backend->>Backend: nk_sdl_device_upload_atlas()
    Backend->>Atlas: nk_font_atlas_end()
    opt If default font exists
        Backend->>Backend: nk_style_set_font()
    end
```

The font system allows:
- Loading custom TTF fonts
- Using the default font if no custom fonts are loaded
- Converting font glyphs to a texture atlas
- Uploading the texture to the graphics API

Sources:
- [demo/sdl_opengl2/nuklear_sdl_gl2.h:227-244]()
- [demo/sdl_opengl3/nuklear_sdl_gl3.h:336-353]()
- [demo/sdl_renderer/nuklear_sdl_renderer.h:260-277]()
- [demo/sdl_opengles2/nuklear_sdl_gles2.h:336-353]()

## Clipboard Integration

All SDL backends integrate with SDL's clipboard functionality to provide copy/paste support in Nuklear interfaces.

```c
static void nk_sdl_clipboard_paste(nk_handle usr, struct nk_text_edit *edit);
static void nk_sdl_clipboard_copy(nk_handle usr, const char *text, int len);
```

This integration:
- Uses `SDL_GetClipboardText()` and `SDL_SetClipboardText()`
- Properly handles memory allocation and cleanup
- Supports text editing features in Nuklear widgets

Sources:
- [demo/sdl_opengl2/nuklear_sdl_gl2.h:189-212]()
- [demo/sdl_opengl3/nuklear_sdl_gl3.h:298-321]()
- [demo/sdl_renderer/nuklear_sdl_renderer.h:202-225]()
- [demo/sdl_opengles2/nuklear_sdl_gles2.h:298-321]()

## Implementation Example

Here's a simplified overview of how to use the SDL backend in an application:

1. **Initialize SDL and create window**
```c
SDL_Init(SDL_INIT_VIDEO);
SDL_Window *win = SDL_CreateWindow("Nuklear Demo", 
    SDL_WINDOWPOS_CENTERED, SDL_WINDOWPOS_CENTERED,
    WINDOW_WIDTH, WINDOW_HEIGHT, 
    SDL_WINDOW_OPENGL|SDL_WINDOW_SHOWN|SDL_WINDOW_ALLOW_HIGHDPI);
SDL_GLContext glContext = SDL_GL_CreateContext(win);
```

2. **Initialize Nuklear with SDL**
```c
struct nk_context *ctx = nk_sdl_init(win);
```

3. **Set up fonts**
```c
struct nk_font_atlas *atlas;
nk_sdl_font_stash_begin(&atlas);
// Add fonts if needed, e.g.:
// struct nk_font *font = nk_font_atlas_add_from_file(atlas, "path/to/font.ttf", 16, 0);
nk_sdl_font_stash_end();
```

4. **Main loop**
```c
while (running) {
    // Input
    SDL_Event evt;
    nk_input_begin(ctx);
    while (SDL_PollEvent(&evt)) {
        if (evt.type == SDL_QUIT) goto cleanup;
        nk_sdl_handle_event(&evt);
    }
    nk_sdl_handle_grab();
    nk_input_end(ctx);

    // UI definition
    if (nk_begin(ctx, "Demo", nk_rect(50, 50, 230, 250),
        NK_WINDOW_BORDER|NK_WINDOW_MOVABLE|NK_WINDOW_SCALABLE|
        NK_WINDOW_MINIMIZABLE|NK_WINDOW_TITLE))
    {
        // Add UI widgets here
        // ...
    }
    nk_end(ctx);

    // Render
    nk_sdl_render(NK_ANTI_ALIASING_ON);
    SDL_GL_SwapWindow(win);
}
```

5. **Cleanup**
```c
cleanup:
    nk_sdl_shutdown();
    SDL_GL_DeleteContext(glContext);
    SDL_DestroyWindow(win);
    SDL_Quit();
```

Sources:
- [demo/sdl_opengl3/main.c:82-238]()
- [demo/sdl_opengl2/main.c:78-214]()

## Performance Considerations

When selecting an SDL backend, consider:

1. **OpenGL 2 vs OpenGL 3**:
   - OpenGL 3 typically offers better performance but requires modern hardware
   - OpenGL 2 has wider compatibility but lower performance

2. **SDL Renderer**:
   - More portable across platforms
   - Generally less performant than direct OpenGL integration
   - Good choice when hardware acceleration details should be abstracted

3. **OpenGL ES 2**:
   - Best for mobile/embedded targets
   - Compatible with WebGL for web applications
   - Optimized for power-efficient GPUs

For all backends, the `max_vertex_buffer` and `max_element_buffer` parameters (where applicable) can be tuned for performance. Larger values reduce the number of draw calls but increase memory usage.

Sources:
- [demo/sdl_opengl3/main.c:30-32]()
- [demo/sdl_opengl3/nuklear_sdl_gl3.h:23]()
- [demo/sdl_opengles2/nuklear_sdl_gles2.h:26]()

---

# Page: GLFW Integration

# GLFW Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Makefile
- demo/glfw_opengl2/nuklear_glfw_gl2.h
- demo/glfw_opengl3/nuklear_glfw_gl3.h
- demo/glfw_opengl4/Makefile
- demo/glfw_opengl4/main.c
- demo/glfw_opengl4/nuklear_glfw_gl4.h
- demo/sdl_renderer/main.c

</details>



This page documents the integration between Nuklear and GLFW (Graphics Library Framework), explaining how to use Nuklear's GLFW backends to create immediate-mode graphical user interfaces. The integration handles window management, input processing, and rendering through various OpenGL versions. For other backend integrations such as SDL or direct platform APIs, see [Backend Integrations](#6).

## Overview

Nuklear provides multiple backend implementations for GLFW, differentiated by the OpenGL version they use:

- OpenGL 2 Backend: Legacy OpenGL implementation
- OpenGL 3 Backend: Modern OpenGL 3.x implementation
- OpenGL 4 Backend: Advanced OpenGL 4.x implementation with features like bindless textures

These backends follow a consistent API pattern while accommodating the differences between OpenGL versions.

```mermaid
flowchart TD
    A["Application Code"] --> B["GLFW (Window Management)"]
    A --> C["Nuklear Context (UI Definition)"]
    B --> D["OpenGL Context"]
    C --> E["Nuklear GLFW Integration"]
    E --> D
    E --> C
    
    subgraph "Nuklear GLFW Integration"
        E1["nk_glfw3_init()"]
        E2["nk_glfw3_new_frame()"]
        E3["nk_glfw3_render()"]
        E4["Input Callbacks"]
        E5["Font Management"]
        E6["nk_glfw3_shutdown()"]
    end
```

Sources: [demo/glfw_opengl3/nuklear_glfw_gl3.h](), [demo/glfw_opengl2/nuklear_glfw_gl2.h](), [demo/glfw_opengl4/nuklear_glfw_gl4.h]()

## Integration Architecture

The GLFW integration provides a bridge between Nuklear's immediate-mode GUI system and GLFW's event-based window management. The backends are designed to handle:

1. Window creation and management using GLFW
2. Input processing (mouse, keyboard, text input)
3. Rendering Nuklear commands via OpenGL
4. Resource management (textures, fonts, buffers)

```mermaid
sequenceDiagram
    participant App as Application
    participant GLFW as GLFW
    participant NK as Nuklear Context
    participant Render as Renderer
    
    App->>GLFW: glfwInit()
    App->>GLFW: glfwCreateWindow()
    App->>NK: nk_glfw3_init()
    App->>NK: nk_glfw3_font_stash_begin/end()
    
    loop Each Frame
        App->>GLFW: glfwPollEvents()
        GLFW-->>NK: Event Callbacks
        App->>NK: nk_glfw3_new_frame()
        App->>NK: Define UI (nk_begin, nk_button, etc.)
        App->>Render: nk_glfw3_render()
        App->>GLFW: glfwSwapBuffers()
    end
    
    App->>NK: nk_glfw3_shutdown()
    App->>GLFW: glfwTerminate()
```

Sources: [demo/glfw_opengl3/nuklear_glfw_gl3.h:60-65](), [demo/glfw_opengl4/main.c:147-234]()

## Key Data Structures

The GLFW integration uses several key data structures to manage state:

### Core Structures

```mermaid
classDiagram
    class nk_glfw {
        GLFWwindow *win
        int width, height
        int display_width, display_height
        struct nk_glfw_device ogl
        struct nk_context ctx
        struct nk_font_atlas atlas
        struct nk_vec2 fb_scale
        unsigned int text[NK_GLFW_TEXT_MAX]
        int text_len
        struct nk_vec2 scroll
    }
    
    class nk_glfw_device {
        struct nk_buffer cmds
        struct nk_draw_null_texture tex_null
        GLuint font_tex or font_tex_index
        GLuint vbo, vao, ebo
        GLuint prog
        GLuint vert_shdr, frag_shdr
    }
    
    nk_glfw --> nk_glfw_device : contains
    nk_glfw --> nk_context : contains
    nk_glfw --> nk_font_atlas : contains
```

Sources: [demo/glfw_opengl3/nuklear_glfw_gl3.h:27-57](), [demo/glfw_opengl2/nuklear_glfw_gl2.h:58-86](), [demo/glfw_opengl4/nuklear_glfw_gl4.h:72-108]()

## Basic Usage Flow

Using Nuklear with GLFW follows this general pattern:

1. **Initialize GLFW and create a window**
2. **Initialize Nuklear with GLFW**
3. **Set up fonts**
4. **Enter the main loop**
   - Process input events
   - Create a new frame
   - Define UI elements
   - Render the frame
5. **Clean up resources**

### Initialization

```c
// Initialize GLFW and create window
glfwInit();
GLFWwindow* window = glfwCreateWindow(width, height, "Title", NULL, NULL);
glfwMakeContextCurrent(window);

// Initialize Nuklear with GLFW
struct nk_context* ctx = nk_glfw3_init(window, NK_GLFW3_INSTALL_CALLBACKS);

// Initialize fonts
struct nk_font_atlas* atlas;
nk_glfw3_font_stash_begin(&atlas);
// Add fonts as needed
nk_glfw3_font_stash_end();
```

Sources: [demo/glfw_opengl4/main.c:99-135]()

### Main Loop

```c
while (!glfwWindowShouldClose(window)) {
    // Process events and start new frame
    glfwPollEvents();
    nk_glfw3_new_frame();
    
    // Define UI elements
    if (nk_begin(ctx, "Demo", nk_rect(50, 50, 230, 250),
        NK_WINDOW_BORDER|NK_WINDOW_MOVABLE|NK_WINDOW_SCALABLE)) {
        
        // UI content here
        nk_layout_row_static(ctx, 30, 80, 1);
        if (nk_button_label(ctx, "Button"))
            printf("Button pressed\n");
        
        nk_end(ctx);
    }
    
    // Render and swap buffers
    nk_glfw3_render(NK_ANTI_ALIASING_ON);
    glfwSwapBuffers(window);
}
```

Sources: [demo/glfw_opengl4/main.c:148-229]()

### Cleanup

```c
nk_glfw3_shutdown();
glfwTerminate();
```

Sources: [demo/glfw_opengl4/main.c:231-233]()

## Backend-Specific Details

### OpenGL 3 Backend

The OpenGL 3 backend uses modern OpenGL features and shader-based rendering. It's suitable for most contemporary applications.

Key features:
- Modern shader-based pipeline
- Vertex buffer objects for efficient rendering
- Supports high-DPI displays through framebuffer scaling

#### Initialization Structure

```mermaid
flowchart TD
    A["nk_glfw3_init(struct nk_glfw*, GLFWwindow*, enum nk_glfw_init_state)"] --> B["Set window user pointer"]
    B --> C{"NK_GLFW3_INSTALL_CALLBACKS?"}
    C -->|"Yes"| D["Install GLFW callbacks"]
    C -->|"No"| E["Skip callback installation"]
    D --> F["Initialize Nuklear context"]
    E --> F
    F --> G["Setup clipboard handlers"]
    G --> H["Initialize device (OpenGL)"]
    H --> I["Return Nuklear context"]
```

Sources: [demo/glfw_opengl3/nuklear_glfw_gl3.h:418-442]()

#### Rendering Pipeline

```mermaid
flowchart TD
    A["nk_glfw3_render()"] --> B["Set up OpenGL state"]
    B --> C["Calculate orthographic projection"]
    C --> D["Set up vertex/element buffers"]
    D --> E["Convert Nuklear commands to vertices"]
    E --> F["For each draw command:"]
    F --> G["Bind texture"]
    G --> H["Set scissor rectangle"]
    H --> I["Draw elements"]
    I --> J["Reset OpenGL state"]
```

Sources: [demo/glfw_opengl3/nuklear_glfw_gl3.h:217-315]()

#### Input Handling

OpenGL 3 backend supports GLFW input callbacks for:
- Character input (`nk_glfw3_char_callback`)
- Keyboard events (`nk_glfw3_key_callback`)
- Scroll wheel (`nk_gflw3_scroll_callback`)
- Mouse buttons (`nk_glfw3_mouse_button_callback`)

New input is processed each frame in `nk_glfw3_new_frame()`.

Sources: [demo/glfw_opengl3/nuklear_glfw_gl3.h:317-375](), [demo/glfw_opengl3/nuklear_glfw_gl3.h:463-552]()

### OpenGL 2 Backend

The OpenGL 2 backend uses the fixed-function pipeline for rendering. It's useful for compatibility with older systems.

Key differences from OpenGL 3:
- Uses fixed-function pipeline instead of shaders
- Uses glVertexPointer, glTexCoordPointer, glColorPointer
- Uses matrix stack (glMatrixMode, glPushMatrix, etc.)

Sources: [demo/glfw_opengl2/nuklear_glfw_gl2.h:100-205]()

### OpenGL 4 Backend

The OpenGL 4 backend utilizes advanced OpenGL 4.x features.

Key features:
- Bindless textures for efficient texture handling
- Persistent mapped buffers for better performance
- More advanced shader features
- GPU synchronization with fence syncs

```mermaid
flowchart TD
    A["nk_glfw3_init()"] --> B["Initialize Nuklear context"]
    B --> C["Initialize device with versioned shaders"]
    C --> D["Create bindless textures and persistent buffers"]
    
    E["nk_glfw3_new_frame()"] --> F["Update window dimensions"]
    F --> G["Process input and events"]
    
    H["nk_glfw3_render()"] --> I["Wait for buffer synchronization"]
    I --> J["Convert commands to vertices"]
    J --> K["For each draw command:"]
    K --> L["Make texture handle resident"]
    L --> M["Render with bindless textures"]
    M --> N["Create fence sync for GPU synchronization"]
```

Sources: [demo/glfw_opengl4/nuklear_glfw_gl4.h:113-254](), [demo/glfw_opengl4/nuklear_glfw_gl4.h:284-404]()

## Font Management

All GLFW backends share a similar approach to font management:

```mermaid
flowchart TD
    A["nk_glfw3_font_stash_begin()"] --> B["Initialize font atlas"]
    B --> C["Return atlas pointer for font loading"]
    
    D["Font loading (by application code)"] --> E["Add fonts to atlas"]
    
    F["nk_glfw3_font_stash_end()"] --> G["Bake font atlas to texture"]
    G --> H["Upload atlas to GPU"]
    H --> I["Set default font if available"]
```

Sources: [demo/glfw_opengl3/nuklear_glfw_gl3.h:444-461](), [demo/glfw_opengl2/nuklear_glfw_gl2.h:336-353](), [demo/glfw_opengl4/nuklear_glfw_gl4.h:542-559]()

## Callback Installation Options

When initializing the GLFW integration, you can control callback installation with the `nk_glfw_init_state` enum:

| Value | Description |
|-------|-------------|
| `NK_GLFW3_DEFAULT` | No callbacks installed; application must forward events manually |
| `NK_GLFW3_INSTALL_CALLBACKS` | Automatically install all GLFW event callbacks |

Sources: [demo/glfw_opengl3/nuklear_glfw_gl3.h:18-21](), [demo/glfw_opengl2/nuklear_glfw_gl2.h:18-21](), [demo/glfw_opengl4/nuklear_glfw_gl4.h:19-22]()

## Complete Integration Example

Here's a complete minimal example showing Nuklear integration with GLFW:

```c
#define NK_INCLUDE_FIXED_TYPES
#define NK_INCLUDE_STANDARD_IO
#define NK_INCLUDE_STANDARD_VARARGS
#define NK_INCLUDE_DEFAULT_ALLOCATOR
#define NK_INCLUDE_VERTEX_BUFFER_OUTPUT
#define NK_INCLUDE_FONT_BAKING
#define NK_INCLUDE_DEFAULT_FONT
#define NK_IMPLEMENTATION
#define NK_GLFW_GL3_IMPLEMENTATION
#include "nuklear.h"
#include "nuklear_glfw_gl3.h"

// Initialize GLFW, create window, setup Nuklear
GLFWwindow* win = glfwCreateWindow(800, 600, "Nuklear GLFW", NULL, NULL);
struct nk_context* ctx = nk_glfw3_init(win, NK_GLFW3_INSTALL_CALLBACKS);

// Setup fonts
struct nk_font_atlas* atlas;
nk_glfw3_font_stash_begin(&atlas);
// Add fonts here if needed
nk_glfw3_font_stash_end();

// Main loop
while (!glfwWindowShouldClose(win)) {
    glfwPollEvents();
    nk_glfw3_new_frame();
    
    // UI definition
    if (nk_begin(ctx, "Demo Window", nk_rect(50, 50, 200, 200), NK_WINDOW_BORDER|NK_WINDOW_MOVABLE)) {
        nk_layout_row_dynamic(ctx, 30, 1);
        nk_label(ctx, "Hello Nuklear GLFW", NK_TEXT_CENTERED);
        
        nk_layout_row_dynamic(ctx, 30, 2);
        if (nk_button_label(ctx, "Button 1"))
            printf("Button 1 pressed\n");
        if (nk_button_label(ctx, "Button 2"))
            printf("Button 2 pressed\n");
    }
    nk_end(ctx);
    
    // Render
    glClear(GL_COLOR_BUFFER_BIT);
    nk_glfw3_render(NK_ANTI_ALIASING_ON);
    glfwSwapBuffers(win);
}

// Cleanup
nk_glfw3_shutdown();
glfwTerminate();
```

Sources: [demo/glfw_opengl4/main.c:81-234]()

## Conclusion

The GLFW integration provides a straightforward way to use Nuklear for creating cross-platform GUIs. By offering different OpenGL version backends, it balances performance with compatibility. The consistent API across all backends makes it easy to switch between them based on your requirements.

For more information about other backend integrations and how they compare to the GLFW integration, refer to the [Backend Integrations](#6) page.

---

# Page: Windows GDI/GDI+ Integration

# Windows GDI/GDI+ Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demo/d3d11/nuklear_d3d11.h
- demo/d3d12/nuklear_d3d12.h
- demo/d3d9/build.bat
- demo/d3d9/nuklear_d3d9.h
- demo/gdi/nuklear_gdi.h
- demo/gdip/nuklear_gdip.h

</details>



This page documents how to integrate Nuklear with Windows GDI and GDI+ backends. These backends provide a way to use Nuklear in Windows applications without requiring OpenGL, DirectX, or other graphics APIs, making them ideal for simple applications or legacy Windows software.

## Overview

The Windows GDI (Graphics Device Interface) and GDI+ backends allow Nuklear to render UI elements directly using Windows' native graphics APIs. Two separate implementations are provided:

1. **GDI Backend**: A lightweight implementation using the traditional Windows GDI API
2. **GDI+ Backend**: A more feature-rich implementation using the enhanced GDI+ API with improved graphics support

```mermaid
graph TD
    A["Application"] --> B["Nuklear Context"]
    B --> C["Drawing Commands"]
    C --> D1["GDI Backend"]
    C --> D2["GDI+ Backend"]
    
    D1 --> E1["Windows GDI API"]
    D2 --> E2["Windows GDI+ API"]
    
    E1 --> F["Windows Display"]
    E2 --> F
```

Sources: [demo/gdi/nuklear_gdi.h:1-30](), [demo/gdip/nuklear_gdip.h:1-38]()

## Backend Architecture

Both backends convert Nuklear's abstract drawing commands into specific Windows GDI/GDI+ API calls. They handle initialization, event processing, rendering, and cleanup.

```mermaid
graph LR
    A["Nuklear Context"] --> B["Drawing Commands"]
    B --> C["Backend Renderer"]
    
    subgraph "GDI Backend"
        C --> D1["nk_gdi_render()"]
        D1 --> E1["GDI Drawing Functions"]
        E1 --> F1["BitBlt to Window DC"]
    end
    
    subgraph "GDI+ Backend"
        C --> D2["nk_gdip_render()"]
        D2 --> E2["GDI+ Drawing Functions"] 
        E2 --> F2["GDI+ Draw to Window"]
    end
```

Sources: [demo/gdi/nuklear_gdi.h:889-980](), [demo/gdip/nuklear_gdip.h:1088-1173]()

### Memory Structure

Both backends maintain their state in static structures that hold device contexts, graphics resources, and the Nuklear context.

#### GDI Backend Structure

```mermaid
classDiagram
    class "gdi struct" {
        HBITMAP bitmap
        HDC window_dc
        HDC memory_dc
        unsigned int width
        unsigned int height
        struct nk_context ctx
    }
```

Sources: [demo/gdi/nuklear_gdi.h:52-59]()

#### GDI+ Backend Structure

```mermaid
classDiagram
    class "gdip struct" {
        ULONG_PTR token
        GpGraphics *window
        GpGraphics *memory
        GpImage *bitmap
        GpPen *pen
        GpSolidFill *brush
        GpStringFormat *format
        GpFontCollection *fontCollection[10]
        INT curFontCollection
        struct nk_context ctx
    }
```

Sources: [demo/gdip/nuklear_gdip.h:405-418]()

## Initialization and Setup

### GDI Backend Initialization

To initialize the GDI backend:

```c
GdiFont *font = nk_gdifont_create("Arial", 14);
struct nk_context *ctx = nk_gdi_init(font, hdc, width, height);
```

The initialization process:
1. Creates a memory DC compatible with the window DC
2. Creates a bitmap for double-buffering
3. Initializes the Nuklear context with default values
4. Sets up clipboard functions

Sources: [demo/gdi/nuklear_gdi.h:656-674]()

### GDI+ Backend Initialization

To initialize the GDI+ backend:

```c
struct nk_context *ctx = nk_gdip_init(hwnd, width, height);
GdipFont *font = nk_gdipfont_create("Arial", 14);
nk_gdip_set_font(font);
```

The initialization process:
1. Starts up the GDI+ library
2. Creates graphics objects from the window handle
3. Creates a bitmap for rendering
4. Initializes drawing tools (pen, brush, etc.)
5. Initializes the Nuklear context

Sources: [demo/gdip/nuklear_gdip.h:839-863]()

## Font Handling

Both backends provide functions to create and manage fonts.

### GDI Font Handling

```mermaid
graph TD
    A["nk_gdifont_create()"] --> B["CreateFontA()"]
    B --> C["GdiFont structure"]
    C --> D["nk_gdi_set_font()"]
    D --> E["nk_style_set_font()"]
```

The GDI backend creates fonts using the Windows `CreateFontA` function and stores them in a `GdiFont` structure that includes the font handle and metrics.

Sources: [demo/gdi/nuklear_gdi.h:554-567](), [demo/gdi/nuklear_gdi.h:677-685]()

### GDI+ Font Handling

```mermaid
graph TD
    A["nk_gdipfont_create()"] --> B["GdipCreateFontFamilyFromName()"]
    B --> C["GdipCreateFont()"]
    C --> D["GdipFont structure"]
    D --> E["nk_gdip_set_font()"]
    E --> F["nk_style_set_font()"]
    
    G["nk_gdipfont_create_from_file()"] --> H["GdipPrivateAddFontFile()"]
    H --> I["nk_gdipfont_create_from_collection()"]
    I --> D
    
    J["nk_gdipfont_create_from_memory()"] --> K["GdipPrivateAddMemoryFont()"]
    K --> I
```

The GDI+ backend provides more extensive font handling:
1. Load fonts by name from the system
2. Load fonts from files
3. Load fonts from memory

Sources: [demo/gdip/nuklear_gdip.h:694-740](), [demo/gdip/nuklear_gdip.h:865-872]()

## Event Handling

Both backends provide a function to handle Windows events and translate them into Nuklear input events.

```mermaid
flowchart TD
    A["Windows Message Loop"] --> B["nk_gdi_handle_event()"]
    A --> C["nk_gdip_handle_event()"]
    
    B --> D["Process Mouse Events"]
    B --> E["Process Keyboard Events"]
    B --> F["Process Clipboard Events"]
    
    C --> D
    C --> E
    C --> F
    
    D --> G["nk_input_button()"]
    E --> H["nk_input_key()"]
    E --> I["nk_input_unicode()"]
    F --> J["nk_input_key(NK_KEY_COPY/PASTE)"]
```

The event handlers process:
1. Mouse movement and button events
2. Keyboard input (special keys and Unicode text input)
3. Clipboard operations (copy/paste)
4. Window resize events

Sources: [demo/gdi/nuklear_gdi.h:687-879](), [demo/gdip/nuklear_gdip.h:875-1069]()

## Rendering Process

The rendering process for both backends follows a similar pattern but uses different APIs.

### GDI Rendering Process

```mermaid
flowchart TD
    A["nk_gdi_render()"] --> B["Select Stock Objects"]
    B --> C["Clear Background"]
    C --> D["Process Commands"]
    D --> E1["Draw Primitives with GDI"]
    E1 --> F["BitBlt to Window DC"]
```

The GDI rendering process:
1. Selects appropriate GDI objects (pens, brushes)
2. Clears the background
3. Iterates through Nuklear commands
4. Translates each command to GDI drawing functions
5. Blits the memory DC to the window DC

Sources: [demo/gdi/nuklear_gdi.h:889-980]()

### GDI+ Rendering Process

```mermaid
flowchart TD
    A["nk_gdip_render()"] --> B["Set Rendering Hints"]
    B --> C["Process Commands"]
    C --> D["Draw Primitives with GDI+"]
    D --> E["Draw to Window"]
```

The GDI+ rendering process:
1. Sets appropriate rendering hints (antialiasing, text quality)
2. Iterates through Nuklear commands
3. Translates each command to GDI+ drawing functions
4. Draws to the window

Sources: [demo/gdip/nuklear_gdip.h:1088-1173]()

## Drawing Primitives Implementation

Both backends implement the same set of drawing primitives, but use different APIs.

### Common Drawing Primitives

| Nuklear Command | GDI Implementation | GDI+ Implementation |
|-----------------|-------------------|---------------------|
| Line | `nk_gdi_stroke_line` | `nk_gdip_stroke_line` |
| Rectangle | `nk_gdi_stroke_rect` | `nk_gdip_stroke_rect` |
| Filled Rectangle | `nk_gdi_fill_rect` | `nk_gdip_fill_rect` |
| Circle | `nk_gdi_stroke_circle` | `nk_gdip_stroke_circle` |
| Filled Circle | `nk_gdi_fill_circle` | `nk_gdip_fill_circle` |
| Triangle | `nk_gdi_stroke_triangle` | `nk_gdip_stroke_triangle` |
| Filled Triangle | `nk_gdi_fill_triangle` | `nk_gdip_fill_triangle` |
| Polygon | `nk_gdi_stroke_polygon` | `nk_gdip_stroke_polygon` |
| Filled Polygon | `nk_gdi_fill_polygon` | `nk_gdip_fill_polygon` |
| Polyline | `nk_gdi_stroke_polyline` | `nk_gdip_stroke_polyline` |
| Text | `nk_gdi_draw_text` | `nk_gdip_draw_text` |
| Curve | `nk_gdi_stroke_curve` | `nk_gdip_stroke_curve` |
| Arc | `nk_gdi_stroke_arc` | `nk_gdip_stroke_arc` |
| Filled Arc | `nk_gdi_fill_arc` | `nk_gdip_fill_arc` |

Sources: [demo/gdi/nuklear_gdi.h:142-483](), [demo/gdip/nuklear_gdip.h:427-602]()

## Image Support

### GDI Image Support

The GDI backend offers basic image support using Windows bitmaps (HBITMAP).

```mermaid
flowchart TD
    A["nk_create_image()"] --> B["CreateDIBSection()"]
    B --> C["SetDIBits()"]
    C --> D["struct nk_image"]
    
    E["nk_gdi_draw_image()"] --> F["CreateCompatibleDC()"]
    F --> G["SelectObject()"]
    G --> H["StretchBlt()"]
    
    I["nk_delete_image()"] --> J["DeleteObject()"]
```

Sources: [demo/gdi/nuklear_gdi.h:61-134]()

### GDI+ Image Support

The GDI+ backend provides more extensive image handling with support for loading from files and memory.

```mermaid
flowchart TD
    A["nk_gdip_load_image_from_file()"] --> B["GdipLoadImageFromFile()"]
    B --> C["nk_gdip_image_to_nk()"]
    C --> D["struct nk_image"]
    
    E["nk_gdip_load_image_from_memory()"] --> F["SHCreateMemStream()"]
    F --> G["GdipLoadImageFromStream()"]
    G --> C
    
    H["nk_gdip_draw_image()"] --> I["GdipDrawImageRectI()"]
    
    J["nk_gdip_image_free()"] --> K["GdipDisposeImage()"]
```

Sources: [demo/gdip/nuklear_gdip.h:647-692]()

## Cleanup and Shutdown

Both backends provide a function to clean up resources when the application exits.

### GDI Cleanup

```c
nk_gdifont_del(font);
nk_gdi_shutdown();
```

The GDI cleanup process:
1. Deletes the memory DC
2. Deletes the bitmap
3. Frees the Nuklear context

Sources: [demo/gdi/nuklear_gdi.h:881-887]()

### GDI+ Cleanup

```c
nk_gdipfont_del(font);
nk_gdip_shutdown();
```

The GDI+ cleanup process:
1. Deletes all font collections
2. Deletes graphics objects (window, memory, bitmap, pen, brush)
3. Deletes the string format
4. Shuts down the GDI+ subsystem
5. Frees the Nuklear context

Sources: [demo/gdip/nuklear_gdip.h:1071-1086]()

## Usage Example

Here's a basic example of using the GDI backend:

```c
// Create a font
GdiFont *font = nk_gdifont_create("Arial", 14);

// Initialize Nuklear with GDI backend
struct nk_context *ctx = nk_gdi_init(font, GetDC(hwnd), width, height);

// Main loop
while (running) {
    // Process Windows messages
    MSG msg;
    while (PeekMessage(&msg, NULL, 0, 0, PM_REMOVE)) {
        // Handle Nuklear input
        if (nk_gdi_handle_event(hwnd, msg.message, msg.wParam, msg.lParam))
            continue;
        
        TranslateMessage(&msg);
        DispatchMessage(&msg);
    }
    
    // GUI code
    if (nk_begin(ctx, "Demo", nk_rect(50, 50, 200, 200),
                NK_WINDOW_BORDER|NK_WINDOW_MOVABLE|NK_WINDOW_SCALABLE|
                NK_WINDOW_CLOSABLE|NK_WINDOW_MINIMIZABLE|NK_WINDOW_TITLE))
    {
        nk_layout_row_static(ctx, 30, 80, 1);
        if (nk_button_label(ctx, "Button")) {
            // Button pressed
        }
    }
    nk_end(ctx);
    
    // Render
    nk_gdi_render(nk_rgb(240, 240, 240));
}

// Cleanup
nk_gdifont_del(font);
nk_gdi_shutdown();
```

Similar usage applies to the GDI+ backend with appropriate function substitutions.

## Feature Comparison

| Feature | GDI Backend | GDI+ Backend |
|---------|------------|--------------|
| Anti-aliasing | Limited | Yes |
| Alpha blending | Limited | Yes |
| Image support | Basic | Advanced |
| Custom fonts | System fonts | System, file, and memory fonts |
| Performance | Faster | More features but slower |
| Memory usage | Lower | Higher |

## Limitations and Considerations

1. **Performance**: Both GDI and GDI+ are software renderers and are generally slower than hardware-accelerated backends like Direct3D or OpenGL.

2. **GDI Limitations**:
   - Limited alpha blending
   - Limited anti-aliasing
   - Basic image support

3. **GDI+ Considerations**:
   - Better graphics quality but higher overhead
   - Requires GDI+ runtime (included in Windows XP and later)
   - More complex font management
   
4. **When to Choose**:
   - Use GDI for simpler UIs or legacy systems where performance is important
   - Use GDI+ when better graphics quality and advanced features are required

For other Windows-based rendering backends, see the DirectX integration guides:
- [DirectX 9 Integration](#6.5)
- [DirectX 11 Integration](#6.5)
- [DirectX 12 Integration](#6.5)

Sources: [demo/gdi/nuklear_gdi.h](), [demo/gdip/nuklear_gdip.h]()

---

# Page: X11/Xlib Integration

# X11/Xlib Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- demo/x11/nuklear_xlib.h
- demo/x11_opengl2/nuklear_xlib_gl2.h
- demo/x11_opengl3/nuklear_xlib_gl3.h
- demo/x11_xft/nuklear_xlib.h
- demo/xcb_cairo/Makefile
- demo/xcb_cairo/main.c
- demo/xcb_cairo/nuklear_xcb.h

</details>



This page documents Nuklear's integration with the X11/Xlib API, which enables creating GUI applications using Nuklear on Linux and other Unix-like systems that use the X Window System. For other X-based backends like XCB/Cairo, see [Other Backends](#6.5).

## Overview

The X11/Xlib integration allows Nuklear applications to:
- Create and manage windows using the X Window System
- Handle X11 input events (keyboard, mouse, etc.)
- Render Nuklear UI elements directly to X11 windows
- Manage clipboard operations in an X11 environment

The implementation uses the standard Xlib API for communicating with the X server and doesn't require any additional rendering libraries, making it a lightweight option for X11-based applications.

```mermaid
graph TD
    subgraph "Nuklear Core"
        NK["nk_context"] --> CMD["Drawing Commands"]
    end
    
    subgraph "X11/Xlib Backend"
        XLIB["xlib (Global State)"] --> XSURF["XSurface"]
        XLIB --> FONT["XFont"]
        XSURF --> RENDER["nk_xlib_render()"]
        XLIB --> EVENT["nk_xlib_handle_event()"]
    end
    
    NK --> XLIB
    
    subgraph "X Window System"
        XWIN["X Window"] --> XDISPLAY["X Display"]
    end
    
    RENDER --> XWIN
    XWIN --> EVENT
```

Sources: demo/x11/nuklear_xlib.h:100-117, demo/x11/nuklear_xlib.h:19-27

## Core Structures

### Global State

The X11/Xlib backend maintains global state in the `xlib` structure:

```mermaid
classDiagram
    class xlib {
        char* clipboard_data
        int clipboard_len
        struct nk_text_edit* clipboard_target
        Atom xa_clipboard
        Atom xa_targets
        Atom xa_text
        Atom xa_utf8_string
        struct nk_context ctx
        struct XSurface* surf
        Cursor cursor
        Display* dpy
        Window root
        double last_button_click
        double time_of_last_frame
    }
```

Sources: demo/x11/nuklear_xlib.h:100-117

### Surface and Font Structures

Two key structures for rendering:

```mermaid
classDiagram
    class XSurface {
        GC gc
        Display* dpy
        int screen
        Window root
        Drawable drawable
        unsigned int w, h
    }
    
    class XFont {
        int ascent
        int descent
        int height
        XFontSet set
        XFontStruct* xfont
        struct nk_user_font handle
    }
    
    class XImageWithAlpha {
        XImage* ximage
        GC clipMaskGC
        Pixmap clipMask
    }
    
    XFont -- XSurface: used for rendering text
    XSurface -- XImageWithAlpha: used for image rendering
```

Sources: demo/x11/nuklear_xlib.h:78-99

## API Functions

The X11/Xlib backend provides the following core API functions:

| Function | Description |
|----------|-------------|
| `nk_xlib_init()` | Initialize Nuklear with X11/Xlib |
| `nk_xlib_handle_event()` | Process X11 events and update Nuklear input state |
| `nk_xlib_render()` | Render the Nuklear UI to an X11 drawable |
| `nk_xlib_shutdown()` | Clean up resources |
| `nk_xlib_set_font()` | Set the font for rendering |
| `nk_xlib_push_font()` | Temporarily switch to a different font |
| `nk_xlib_paste()` | Handle clipboard paste operations |
| `nk_xlib_copy()` | Handle clipboard copy operations |

Sources: demo/x11/nuklear_xlib.h:19-27

## Initialization Process

The X11/Xlib integration is initialized with `nk_xlib_init()`, which sets up the Nuklear context and X11 resources.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant NK as "Nuklear Context"
    participant X11 as "X11/Xlib Backend"
    participant Xserver as "X Server"
    
    App->>X11: nk_xfont_create(dpy, fontname)
    X11->>Xserver: XCreateFontSet or XLoadQueryFont
    Xserver-->>X11: font resources
    App->>X11: nk_xlib_init(xfont, dpy, screen, root, w, h)
    X11->>X11: Setup global state
    X11->>X11: Configure locale
    X11->>Xserver: Intern atoms for clipboard
    X11->>X11: Create invisible cursor
    X11->>X11: Create surface with nk_xsurf_create()
    X11->>NK: nk_init_default()
    X11-->>App: Return Nuklear context
```

Sources: demo/x11/nuklear_xlib.h:637-668, demo/x11/nuklear_xlib.h:571-604

## Event Handling

The X11/Xlib backend processes X11 events and translates them into Nuklear input events using `nk_xlib_handle_event()`:

```mermaid
flowchart TD
    Start["nk_xlib_handle_event()"] --> Check{"Event Type?"}
    
    Check -->|"KeyPress/KeyRelease"| KeyEvent["Process key event"]
    KeyEvent --> KeyCode["Get key symbol"]
    KeyCode --> KeyMap{Map to nk_keys}
    KeyMap --> InputKey["nk_input_key()"]
    
    Check -->|"ButtonPress/ButtonRelease"| MouseEvent["Process mouse event"]
    MouseEvent --> ButtonCheck{Which button?}
    ButtonCheck -->|"Button1 (left)"| LeftClick["nk_input_button(NK_BUTTON_LEFT)"]
    ButtonCheck -->|"Button2 (middle)"| MiddleClick["nk_input_button(NK_BUTTON_MIDDLE)"]
    ButtonCheck -->|"Button3 (right)"| RightClick["nk_input_button(NK_BUTTON_RIGHT)"]
    ButtonCheck -->|"Button4/5 (scroll)"| Scroll["nk_input_scroll()"]
    
    Check -->|"MotionNotify"| Motion["Process mouse motion"]
    Motion --> InputMotion["nk_input_motion()"]
    
    Check -->|"ConfigureNotify"| Configure["Window resized"]
    Configure --> Resize["nk_xsurf_resize()"]
    
    Check -->|"Clipboard events"| Clipboard["Process clipboard event"]
```

Sources: demo/x11/nuklear_xlib.h:716-894

## Rendering Pipeline

The rendering process in the X11/Xlib backend:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant NK as "Nuklear Context"
    participant XS as "XSurface"
    participant X11 as "X11/Xlib"
    
    App->>X11: nk_xlib_render(screen, clear_color)
    X11->>NK: Get delta time
    X11->>XS: nk_xsurf_clear(color)
    X11->>NK: nk_foreach(cmd)
    loop For each command
        NK-->>X11: Command (scissor, line, rect, etc.)
        
        alt Scissor Command
            X11->>XS: nk_xsurf_scissor()
        else Line Command
            X11->>XS: nk_xsurf_stroke_line()
        else Rectangle Command
            X11->>XS: nk_xsurf_stroke_rect()
        else Filled Rectangle Command
            X11->>XS: nk_xsurf_fill_rect()
        else Text Command
            X11->>XS: nk_xsurf_draw_text()
        else Image Command
            X11->>XS: nk_xsurf_draw_image()
        end
    end
    X11->>NK: nk_clear()
    X11->>XS: nk_xsurf_blit(screen)
```

Sources: demo/x11/nuklear_xlib.h:905-1000

## Surface Drawing Operations

The X11/Xlib backend provides various drawing operations on `XSurface`:

| Function | Description |
|----------|-------------|
| `nk_xsurf_create()` | Create a new surface |
| `nk_xsurf_resize()` | Resize the surface |
| `nk_xsurf_scissor()` | Set clipping rectangle |
| `nk_xsurf_stroke_line()` | Draw a line |
| `nk_xsurf_stroke_rect()` | Draw a rectangle outline |
| `nk_xsurf_fill_rect()` | Draw a filled rectangle |
| `nk_xsurf_stroke_circle()` | Draw a circle outline |
| `nk_xsurf_fill_circle()` | Draw a filled circle |
| `nk_xsurf_stroke_triangle()` | Draw a triangle outline |
| `nk_xsurf_fill_triangle()` | Draw a filled triangle |
| `nk_xsurf_stroke_polygon()` | Draw a polygon outline |
| `nk_xsurf_fill_polygon()` | Draw a filled polygon |
| `nk_xsurf_stroke_polyline()` | Draw connected lines |
| `nk_xsurf_draw_text()` | Draw text |
| `nk_xsurf_draw_image()` | Draw an image |

Sources: demo/x11/nuklear_xlib.h:137-476

## Font Handling

The X11/Xlib backend supports font rendering through XFontSet or XFontStruct:

```mermaid
flowchart TD
    CreateFont["nk_xfont_create()"] --> TryFontSet["Try XCreateFontSet()"]
    TryFontSet -->|"Success"| SetupFontSet["Setup from XFontSet"]
    TryFontSet -->|"Failure"| TryXFont["Try XLoadQueryFont()"]
    TryXFont -->|"Success"| SetupXFont["Setup from XFontStruct"]
    TryXFont -->|"Failure"| TryFixed["Try 'fixed' font"]
    
    SetupFontSet --> SetFontMetrics1["Set ascent, descent, height"]
    SetupXFont --> SetFontMetrics2["Set ascent, descent, height"]
    TryFixed --> SetFontMetrics2
    
    SetFontMetrics1 --> CreateUserFont["Create nk_user_font handle"]
    SetFontMetrics2 --> CreateUserFont
    
    subgraph "Text Rendering"
        GetWidth["nk_xfont_get_text_width()"]
        DrawText["nk_xsurf_draw_text()"]
    end
    
    CreateUserFont --> GetWidth
    CreateUserFont --> DrawText
```

Sources: demo/x11/nuklear_xlib.h:571-635, demo/x11/nuklear_xlib.h:414-429, demo/x11/nuklear_xlib.h:606-624

## Image Support

The X11/Xlib backend provides optional image support with STB Image:

```mermaid
flowchart TD
    LoadImage["nk_xsurf_load_image_from_file() or nk_xsurf_load_image_from_memory()"] --> STBLoad["stbi_load..."]
    STBLoad --> Convert["nk_stbi_image_to_xsurf()"]
    
    Convert --> SetupXImage["Setup XImage"]
    Convert --> SwapRB["Swap R and B channels"]
    Convert --> CreateAlphaMask["Create alpha mask Pixmap (if has alpha)"]
    
    SetupXImage --> CreateNkImage["Create nk_image structure"]
    SwapRB --> CreateNkImage
    CreateAlphaMask --> CreateNkImage
    
    subgraph "Image Rendering"
        DrawImage["nk_xsurf_draw_image()"]
        FreeImage["nk_xsurf_image_free()"]
    end
    
    CreateNkImage --> DrawImage
    CreateNkImage --> FreeImage
```

Sources: demo/x11/nuklear_xlib.h:429-547, demo/x11/nuklear_xlib.h:519-547

## Clipboard Operations

The X11/Xlib backend provides clipboard support:

```mermaid
flowchart TD
    Copy["nk_xlib_copy()"] --> StoreData["Store data in xlib.clipboard_data"]
    StoreData --> SetOwner["XSetSelectionOwner()"]
    
    Paste["nk_xlib_paste()"] --> SaveTarget["Save target text edit"]
    SaveTarget --> RequestClipboard["XConvertSelection()"]
    
    subgraph "X11 Event Handler"
        OnSelectionClear["Handle SelectionClear"]
        OnSelectionRequest["Handle SelectionRequest"]
        OnSelectionNotify["Handle SelectionNotify"]
    end
    
    SetOwner --> OnSelectionClear
    RequestClipboard --> OnSelectionNotify
    OnSelectionRequest --> SendClipboard["Send clipboard data"]
    OnSelectionNotify --> InsertText["Insert text into target"]
```

Sources: demo/x11/nuklear_xlib.h:691-713, demo/x11/nuklear_xlib.h:838-892

## Typical Application Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant NK as "Nuklear Context"
    participant X11 as "X11/Xlib Backend"
    participant XSrv as "X Server"
    
    App->>X11: nk_xfont_create(dpy, fontname)
    App->>X11: nk_xlib_init(font, dpy, screen, root, w, h)
    X11->>NK: Create context
    
    loop Main Application Loop
        XSrv->>App: X Event
        App->>X11: nk_xlib_handle_event(event)
        X11->>NK: Update input state
        
        App->>NK: nk_begin(...)
        App->>NK: Layout and widget calls
        App->>NK: nk_end()
        
        App->>X11: nk_xlib_render(drawable, clear_color)
        X11->>NK: Process drawing commands
        X11->>XSrv: Render to X11 window
    end
    
    App->>X11: nk_xlib_shutdown()
    App->>X11: nk_xfont_del(font)
```

Sources: demo/x11/nuklear_xlib.h:637-668, demo/x11/nuklear_xlib.h:716-894, demo/x11/nuklear_xlib.h:905-1000

## Example Usage

Here's a simplified example of how to use the X11/Xlib backend:

1. Initialize X11 and Nuklear:
```c
Display *dpy = XOpenDisplay(NULL);
int screen = DefaultScreen(dpy);
Window root = RootWindow(dpy, screen);
Window win = /* create window */;

XFont *font = nk_xfont_create(dpy, "fixed");
struct nk_context *ctx = nk_xlib_init(font, dpy, screen, root, width, height);
```

2. Main loop:
```c
while (running) {
    XEvent evt;
    
    /* Input */
    while (XPending(dpy)) {
        XNextEvent(dpy, &evt);
        if (nk_xlib_handle_event(&evt))
            continue;
        /* handle other events */
    }
    
    /* GUI */
    if (nk_begin(ctx, "Demo", nk_rect(50, 50, 200, 200),
        NK_WINDOW_BORDER|NK_WINDOW_MOVABLE|NK_WINDOW_SCALABLE|
        NK_WINDOW_CLOSABLE|NK_WINDOW_MINIMIZABLE|NK_WINDOW_TITLE))
    {
        nk_layout_row_static(ctx, 30, 80, 1);
        if (nk_button_label(ctx, "Button"))
            printf("Button pressed!\n");
        /* Add more widgets... */
    }
    nk_end(ctx);
    
    /* Render */
    nk_xlib_render(win, nk_rgb(30, 30, 30));
}
```

3. Cleanup:
```c
nk_xlib_shutdown();
nk_xfont_del(dpy, font);
XCloseDisplay(dpy);
```

This basic pattern can be extended to create more complex applications with the X11/Xlib backend.

Sources: demo/xcb_cairo/main.c:82-180

## Comparison with Other X11 Backends

Nuklear provides several different X11-based backends:

| Backend | Description | Graphics Rendering | Font Rendering |
|---------|-------------|-------------------|----------------|
| X11/Xlib | Basic X11 integration using Xlib | Xlib drawing primitives | XFontSet or XFontStruct |
| X11/Xlib with XFT | X11 with improved font rendering | Xlib drawing primitives | XFT fonts (TrueType/OpenType) |
| X11/OpenGL2 | X11 with OpenGL 2.0 rendering | OpenGL 2.0 | Nuklear font atlas |
| X11/OpenGL3 | X11 with OpenGL 3.0+ rendering | OpenGL 3.0+ | Nuklear font atlas |
| XCB/Cairo | XCB with Cairo rendering | Cairo graphics | Cairo/FreeType fonts |

The X11/Xlib backend is the most basic and doesn't require any additional libraries beyond Xlib itself, making it a good choice for simple applications or environments with limited dependencies.

Sources: demo/x11/nuklear_xlib.h:1-40, demo/x11_xft/nuklear_xlib.h:1-40, demo/x11_opengl2/nuklear_xlib_gl2.h:1-25, demo/x11_opengl3/nuklear_xlib_gl3.h:1-26, demo/xcb_cairo/nuklear_xcb.h:1-75

---

# Page: Other Backends

# Other Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demo/allegro5/main.c
- demo/allegro5/nuklear_allegro5.h
- demo/d3d11/main.c
- demo/gdi/main.c
- demo/gdip/main.c
- demo/sdl_opengles2/main.c
- demo/sfml_opengl2/main.cpp
- demo/sfml_opengl2/nuklear_sfml_gl2.h
- demo/sfml_opengl3/main.cpp
- demo/sfml_opengl3/nuklear_sfml_gl3.h
- demo/x11/main.c

</details>



This page documents additional rendering backends available for Nuklear beyond the main ones covered in separate pages. While [SDL Integration](#6.1), [GLFW Integration](#6.2), [Windows GDI/GDI+ Integration](#6.3), and [X11/Xlib Integration](#6.4) have dedicated documentation, this page focuses on Allegro5, SFML, and other less common backends that enable Nuklear to work with different graphics libraries and platforms.

## Backend Architecture Overview

Before diving into specific backends, it's important to understand how Nuklear's backend architecture works:

```mermaid
flowchart TD
    A["Application"] --> B["Nuklear Context (nk_context)"]
    B --> C["Nuklear Drawing Commands"]
    C --> D["Backend-Specific Integration Layer"]
    D --> E["Graphics Library\n(Allegro5, SFML, etc.)"]
    E --> F["Platform Rendering\n(GPU/Hardware)"]
    
    subgraph "Backend Integration"
        D
        G["Event Translation"] --> D
        H["Font Handling"] --> D
        I["Rendering Logic"] --> D
    end
```

Sources: [demo/allegro5/nuklear_allegro5.h:1-534](), [demo/sfml_opengl2/nuklear_sfml_gl2.h:1-376](), [demo/sfml_opengl3/nuklear_sfml_gl3.h:1-483]()

Every backend follows a similar integration pattern, with these key components:
- Event translation: Converts platform-specific events to Nuklear input events
- Font handling: Manages font resources for text rendering
- Rendering logic: Translates Nuklear drawing commands to backend-specific rendering calls

## Allegro5 Backend

Allegro5 is a cross-platform game programming library that provides low-level access to common game-related tasks. The Nuklear Allegro5 backend enables immediate-mode GUI creation in Allegro5 applications.

### Key Structures and Functions

```mermaid
classDiagram
    class NkAllegro5Font {
        struct nk_user_font nk
        ALLEGRO_FONT *font
    }
    
    class nk_allegro5 {
        ALLEGRO_DISPLAY *dsp
        unsigned int width
        unsigned int height
        int is_touch_down
        int touch_down_id
        struct nk_context ctx
        struct nk_buffer cmds
        float delta_time_seconds_last
    }
    
    class "API Functions" {
        nk_allegro5_init()
        nk_allegro5_handle_event()
        nk_allegro5_shutdown()
        nk_allegro5_render()
        nk_allegro5_font_create_from_file()
        nk_allegro5_font_del()
        nk_allegro5_font_set_font()
        nk_allegro5_create_image()
        nk_allegro5_del_image()
    }
    
    "API Functions" --> NkAllegro5Font
    "API Functions" --> nk_allegro5
```

Sources: [demo/allegro5/nuklear_allegro5.h:23-39](), [demo/allegro5/nuklear_allegro5.h:56-70]()

### Integration Flow

The typical usage pattern for the Allegro5 backend is:

```mermaid
sequenceDiagram
    participant App as Application
    participant AL as Allegro5
    participant NK as Nuklear
    
    App->>AL: Initialize Allegro5
    App->>AL: Create display
    App->>AL: Register event sources
    App->>NK: Create font (nk_allegro5_font_create_from_file)
    App->>NK: Initialize Nuklear (nk_allegro5_init)
    
    loop Each Frame
        App->>NK: Begin input (nk_input_begin)
        loop Process Events
            App->>AL: Get event
            App->>NK: Handle event (nk_allegro5_handle_event)
        end
        App->>NK: End input (nk_input_end)
        
        App->>NK: Define UI (nk_begin, widgets, nk_end)
        App->>AL: Clear screen
        App->>NK: Render UI (nk_allegro5_render)
        App->>AL: Flip display
    end
    
    App->>NK: Cleanup (nk_allegro5_shutdown)
    App->>NK: Delete font (nk_allegro5_font_del)
```

Sources: [demo/allegro5/main.c:81-203]()

### Key Functions

| Function | Description |
|----------|-------------|
| `nk_allegro5_init` | Initializes Nuklear with Allegro5, creating a context |
| `nk_allegro5_handle_event` | Processes Allegro5 events and updates Nuklear input state |
| `nk_allegro5_render` | Renders Nuklear UI commands to the Allegro5 display |
| `nk_allegro5_shutdown` | Cleans up resources created by the backend |
| `nk_allegro5_font_create_from_file` | Creates a Nuklear-compatible font from a file |
| `nk_allegro5_font_del` | Deletes a font created with the previous function |
| `nk_allegro5_font_set_font` | Sets the active font for rendering |
| `nk_allegro5_create_image` | Creates a Nuklear image from an Allegro5 bitmap |
| `nk_allegro5_del_image` | Deletes a previously created image |

Sources: [demo/allegro5/nuklear_allegro5.h:24-38]()

### Example Usage

Here's a condensed example of initializing and using the Allegro5 backend:

```c
// Initialize Allegro5
al_init();
al_install_mouse();
al_install_keyboard();

// Create display and event queue
ALLEGRO_DISPLAY *display = al_create_display(width, height);
ALLEGRO_EVENT_QUEUE *event_queue = al_create_event_queue();
al_register_event_source(event_queue, al_get_display_event_source(display));
al_register_event_source(event_queue, al_get_mouse_event_source());
al_register_event_source(event_queue, al_get_keyboard_event_source());

// Initialize Nuklear with Allegro5
NkAllegro5Font *font = nk_allegro5_font_create_from_file("font.ttf", 12, 0);
struct nk_context *ctx = nk_allegro5_init(font, display, width, height);

// Main loop
while (running) {
    ALLEGRO_EVENT evt;
    
    // Input
    nk_input_begin(ctx);
    while (al_get_next_event(event_queue, &evt)) {
        nk_allegro5_handle_event(&evt);
    }
    nk_input_end(ctx);
    
    // GUI definition
    if (nk_begin(ctx, "Window", nk_rect(50, 50, 200, 200), NK_WINDOW_BORDER|NK_WINDOW_TITLE)) {
        // Define widgets here
        nk_layout_row_static(ctx, 30, 80, 1);
        if (nk_button_label(ctx, "Button")) {
            // Button pressed
        }
    }
    nk_end(ctx);
    
    // Render
    al_clear_to_color(al_map_rgb(background_r, background_g, background_b));
    nk_allegro5_render();
    al_flip_display();
}

// Cleanup
nk_allegro5_font_del(font);
nk_allegro5_shutdown();
```

Sources: [demo/allegro5/main.c:81-203]()

## SFML Backend

SFML (Simple and Fast Multimedia Library) is a cross-platform development library designed for creating games and multimedia applications. Nuklear provides two variants of SFML backends: one for OpenGL 2 and another for OpenGL 3.

### SFML Backend Variants

```mermaid
flowchart LR
    A["Nuklear Core"] --> B["SFML Backend"]
    B --> C["SFML OpenGL2\n(nuklear_sfml_gl2.h)"]
    B --> D["SFML OpenGL3\n(nuklear_sfml_gl3.h)"]
    
    C --> E["OpenGL 2.x\nLegacy Pipeline"]
    D --> F["OpenGL 3.x\nModern Pipeline"]
```

Sources: [demo/sfml_opengl2/nuklear_sfml_gl2.h:1-376](), [demo/sfml_opengl3/nuklear_sfml_gl3.h:1-483]()

### Key Structures and Functions

Both SFML backends share similar structures with some implementation differences:

```mermaid
classDiagram
    class nk_sfml_device {
        struct nk_buffer cmds
        struct nk_draw_null_texture tex_null
        GLuint font_tex
        
        %% OpenGL3-specific
        GLuint vbo, vao, ebo
        GLuint prog
        GLuint vert_shdr, frag_shdr
        GLint attrib_pos, attrib_uv, attrib_col
        GLint uniform_tex, uniform_proj
    }
    
    class nk_sfml {
        sf::Window* window
        struct nk_sfml_device ogl
        struct nk_context ctx
        struct nk_font_atlas atlas
        sf::Clock* frame_delta_clock
    }
    
    class "API Functions" {
        nk_sfml_init()
        nk_sfml_font_stash_begin()
        nk_sfml_font_stash_end()
        nk_sfml_handle_event()
        nk_sfml_render()
        nk_sfml_shutdown()
        
        %% OpenGL3-specific
        nk_sfml_device_create()
        nk_sfml_device_destroy()
    }
    
    "API Functions" --> nk_sfml_device
    "API Functions" --> nk_sfml
```

Sources: [demo/sfml_opengl2/nuklear_sfml_gl2.h:38-56](), [demo/sfml_opengl3/nuklear_sfml_gl3.h:45-70]()

### OpenGL 2 vs OpenGL 3 Differences

| Feature | OpenGL 2 Backend | OpenGL 3 Backend |
|---------|-----------------|------------------|
| Rendering Pipeline | Legacy immediate-mode | Modern shader-based |
| Vertex Buffer | Uses client-side vertex arrays | Uses VBOs, VAOs |
| API Version | OpenGL 2.x compatibility | OpenGL 3.3+ / ES 3.0+ |
| Shaders | None (fixed-function) | Custom vertex/fragment shaders |
| Additional Functions | None | `nk_sfml_device_create`, `nk_sfml_device_destroy` |

Sources: [demo/sfml_opengl2/nuklear_sfml_gl2.h:71-186](), [demo/sfml_opengl3/nuklear_sfml_gl3.h:78-163]()

### Integration Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant SFML as SFML Window
    participant NK as Nuklear
    
    App->>SFML: Initialize SFML window
    App->>NK: Initialize Nuklear (nk_sfml_init)
    App->>NK: Begin font stash (nk_sfml_font_stash_begin)
    App->>NK: Add fonts (optional)
    App->>NK: End font stash (nk_sfml_font_stash_end)
    
    loop Each Frame
        App->>NK: Begin input (nk_input_begin)
        loop Process Events
            App->>SFML: Poll event
            App->>NK: Handle event (nk_sfml_handle_event)
        end
        App->>NK: End input (nk_input_end)
        
        App->>NK: Define UI (nk_begin, widgets, nk_end)
        App->>SFML: Clear screen
        App->>NK: Render UI (nk_sfml_render)
        App->>SFML: Display window
    end
    
    App->>NK: Cleanup (nk_sfml_shutdown)
```

Sources: [demo/sfml_opengl2/main.cpp:78-191](), [demo/sfml_opengl3/main.cpp:80-198]()

### Key Functions

| Function | Description |
|----------|-------------|
| `nk_sfml_init` | Initializes Nuklear with SFML |
| `nk_sfml_font_stash_begin` | Begins font atlas creation process |
| `nk_sfml_font_stash_end` | Finalizes font atlas and uploads it to GPU |
| `nk_sfml_handle_event` | Processes SFML events and updates Nuklear input state |
| `nk_sfml_render` | Renders Nuklear UI commands to the SFML window |
| `nk_sfml_shutdown` | Cleans up resources created by the backend |
| `nk_sfml_device_create` | (GL3 only) Creates OpenGL 3 device resources |
| `nk_sfml_device_destroy` | (GL3 only) Destroys OpenGL 3 device resources |

Sources: [demo/sfml_opengl2/nuklear_sfml_gl2.h:19-24](), [demo/sfml_opengl3/nuklear_sfml_gl3.h:22-30]()

### Example Usage

Here's a condensed example for the SFML OpenGL3 backend:

```cpp
// Initialize SFML
sf::ContextSettings settings(24, 8, 4, 3, 3);
sf::Window win(sf::VideoMode(width, height), "Demo", sf::Style::Default, settings);
win.setVerticalSyncEnabled(true);
win.setActive(true);

// Initialize Nuklear with SFML
struct nk_context *ctx = nk_sfml_init(&win);

// Setup fonts
struct nk_font_atlas *atlas;
nk_sfml_font_stash_begin(&atlas);
// Optionally add custom fonts:
// struct nk_font *font = nk_font_atlas_add_from_file(atlas, "path/to/font.ttf", 14, 0);
nk_sfml_font_stash_end();

// Main loop
while (win.isOpen()) {
    // Input
    sf::Event evt;
    nk_input_begin(ctx);
    while(win.pollEvent(evt)) {
        if(evt.type == sf::Event::Closed)
            win.close();
        else if(evt.type == sf::Event::Resized)
            glViewport(0, 0, evt.size.width, evt.size.height);
        
        nk_sfml_handle_event(&evt);
    }
    nk_input_end(ctx);
    
    // GUI definition
    if (nk_begin(ctx, "Demo", nk_rect(50, 50, 230, 250), 
                 NK_WINDOW_BORDER|NK_WINDOW_MOVABLE|NK_WINDOW_TITLE)) {
        // Define widgets here
        nk_layout_row_static(ctx, 30, 80, 1);
        if (nk_button_label(ctx, "Button")) {
            // Button pressed
        }
    }
    nk_end(ctx);
    
    // Render
    win.setActive(true);
    glClear(GL_COLOR_BUFFER_BIT);
    nk_sfml_render(NK_ANTI_ALIASING_ON, MAX_VERTEX_BUFFER, MAX_ELEMENT_BUFFER);
    win.display();
}

// Cleanup
nk_sfml_shutdown();
```

Sources: [demo/sfml_opengl3/main.cpp:80-198]()

## Backend Integration Pattern

If you need to use Nuklear with a graphics library that doesn't have an existing backend, understanding the common integration pattern will help you create your own.

### Backend Integration Components

```mermaid
flowchart TD
    A["Backend Header File\n(nuklear_xxx.h)"] --> B["Initialization\n(nk_xxx_init)"]
    A --> C["Input Handling\n(nk_xxx_handle_event)"]
    A --> D["Rendering\n(nk_xxx_render)"]
    A --> E["Cleanup\n(nk_xxx_shutdown)"]
    A --> F["Font Management\n(nk_xxx_font_xxx)"]
    
    subgraph "Required Implementation"
        B
        C
        D
        E
    end
    
    subgraph "Optional Components"
        F
        G["Image Loading\n(nk_xxx_image_xxx)"]
        H["Clipboard Handling\n(nk_xxx_clipboard_xxx)"]
    end
    
    A --> G
    A --> H
```

Sources: [demo/allegro5/nuklear_allegro5.h:24-38](), [demo/sfml_opengl2/nuklear_sfml_gl2.h:19-24](), [demo/sfml_opengl3/nuklear_sfml_gl3.h:22-30]()

### Common Implementation Steps

1. **Define Backend Structures:**
   - Create structures to hold backend-specific resources and state
   - Typically includes a device structure and font wrapper

2. **Implement Context Initialization:**
   - Create the `nk_xxx_init` function that initializes the Nuklear context
   - Set up backend-specific rendering resources
   - Configure default callbacks for clipboard, input, etc.

3. **Implement Event Handling:**
   - Create the `nk_xxx_handle_event` function
   - Map backend-specific input events to Nuklear input functions
   - Handle keyboard, mouse, and touch events as needed

4. **Implement Rendering:**
   - Create the `nk_xxx_render` function
   - Convert Nuklear drawing commands to backend-specific drawing calls
   - Handle vertex and index buffer generation if needed

5. **Implement Font Handling:**
   - Create functions for loading and managing fonts
   - Implement atlas baking and texture upload

6. **Implement Cleanup:**
   - Create the `nk_xxx_shutdown` function
   - Free all allocated resources

Sources: [demo/allegro5/nuklear_allegro5.h:1-534](), [demo/sfml_opengl2/nuklear_sfml_gl2.h:1-376](), [demo/sfml_opengl3/nuklear_sfml_gl3.h:1-483]()

## Other Available Backends

While not covered in detail in this document, Nuklear also provides backends for:

| Backend | Description | Header File |
|---------|-------------|------------|
| DirectX 9 | Windows DirectX 9 integration | nuklear_d3d9.h |
| DirectX 11 | Windows DirectX 11 integration | nuklear_d3d11.h |
| DirectX 12 | Windows DirectX 12 integration | nuklear_d3d12.h |
| Metal | Apple Metal integration | nuklear_metal.h |
| NanoVG | NanoVG vector graphics library integration | nuklear_nanovg.h |
| Software Rasterizer | Software rendering without hardware acceleration | nuklear_softraster.h |
| Cairo | Cairo graphics library integration | nuklear_xlib_cairo.h |

Sources: Based on repository file structure and architecture diagrams

## Conclusion

Nuklear's flexible backend architecture allows it to integrate with a wide variety of graphics libraries and platforms. The "Other Backends" covered in this document—particularly Allegro5 and SFML—follow the same general integration pattern as the more common backends.

When using a Nuklear backend, remember these key points:

1. Each backend provides its own initialization, event handling, and rendering functions
2. The backend translates between Nuklear's abstract drawing commands and the specific graphics API
3. Font and image handling is backend-specific
4. The immediate-mode paradigm of Nuklear remains consistent regardless of which backend you use

If your preferred graphics library doesn't have a pre-built backend, you can create your own by following the common integration pattern described in this document.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- nuklear.h
- src/CHANGELOG
- src/nuklear.h
- src/nuklear_context.c
- src/nuklear_edit.c
- src/nuklear_pool.c
- src/nuklear_text_editor.c
- src/nuklear_util.c

</details>



This document covers the advanced capabilities of the Nuklear immediate mode GUI library, focusing on features that extend beyond basic layout and widgets. These advanced features enable sophisticated UI interactions, custom rendering, and performance optimization that allow developers to build complex applications while maintaining Nuklear's lightweight nature.

For basic usage of Nuklear, see [Getting Started](#2), and for core architecture concepts, see [Core Architecture](#3).

## Text Editing System

Nuklear provides a robust text editing system that offers features comparable to professional text editors, including cursor manipulation, text selection, clipboard operations, and custom filtering.

### Text Filters

Text filters allow you to restrict input to specific character types, making them ideal for specialized entry fields like numeric inputs or hex values.

```mermaid
flowchart TD
    A["User Input"] --> B["Text Filter"]
    B --> C{"Filter Check"}
    C -->|"Accept"| D["Text Buffer"]
    C -->|"Reject"| E["Discard"]
    
    subgraph "Available Filters"
        F["nk_filter_default"]
        G["nk_filter_ascii"]
        H["nk_filter_float"]
        I["nk_filter_decimal"]
        J["nk_filter_hex"]
        K["nk_filter_oct"]
        L["nk_filter_binary"]
    end
```

Nuklear provides several built-in filter functions:

| Filter Function | Description | Use Case |
|-----------------|-------------|----------|
| `nk_filter_default` | Accepts all input characters | General text |
| `nk_filter_ascii` | Only ASCII characters (0-127) | ASCII text only |
| `nk_filter_float` | Decimal numbers with `.` and `-` | Float values |
| `nk_filter_decimal` | Integer numbers with `-` | Integer values |
| `nk_filter_hex` | Hexadecimal characters (0-9, a-f, A-F) | Hex color/values |
| `nk_filter_oct` | Octal characters (0-7) | Octal values |
| `nk_filter_binary` | Binary characters (0,1) | Binary values |

Sources: [src/nuklear_edit.c:9-64]()

### Text Editing Capabilities

The text editing system supports advanced operations like cursor positioning, selection, and keyboard navigation.

```mermaid
graph TD
    A["Text Edit State<br>nk_text_edit"] --> B["Text Buffer<br>nk_str"]
    A --> C["Selection<br>start/end"]
    A --> D["Cursor Position"]
    A --> E["Filters"]
    A --> F["Mode<br>View/Insert/Replace"]
    
    G["Input Events"] --> H["nk_textedit_key"]
    H --> I["Navigation<br>Arrow keys, Home, End"]
    H --> J["Editing<br>Delete, Backspace"]
    H --> K["Selection<br>Shift+Arrow"]
    
    L["Mouse Events"] --> M["nk_textedit_click<br>nk_textedit_drag"]
    M --> D
    M --> C
```

Key features of the text editing system include:

1. **Multiple Edit Modes**:
   - View mode (read-only)
   - Insert mode
   - Replace mode

2. **Selection Management**:
   - Select all (`nk_textedit_select_all`)
   - Delete selection (`nk_textedit_delete_selection`)
   - Selection drag with mouse

3. **Navigation**:
   - Character-by-character (arrow keys)
   - Word-by-word (ctrl+arrow keys)
   - Line start/end
   - Document start/end

4. **Clipboard Operations**:
   - Cut (`nk_textedit_cut`)
   - Copy and paste functionality

Sources: [src/nuklear_text_editor.c:10-242](), [src/nuklear_text_editor.c:416-528]()

### Text Edit Implementation

The text edit widget (`nk_edit`) combines the lower-level text editing capabilities with rendering and input handling:

```mermaid
flowchart TD
    A["nk_do_edit"] --> B["Input Handling"]
    A --> C["State Management"]
    A --> D["Text Rendering"]
    
    B --> B1["Mouse Click/Drag"]
    B --> B2["Key Processing"]
    B --> B3["Clipboard Operations"]
    
    C --> C1["Cursor Position"]
    C --> C2["Selection State"]
    C --> C3["Scrollbar Position"]
    
    D --> D1["Text Drawing"]
    D --> D2["Cursor Drawing"]
    D --> D3["Selection Highlight"]
```

The text edit widget handles:

- Text input processing and filtering
- Multiline editing with automatic scrolling
- Cursor and selection rendering
- Widget state (active, hovered, etc.)
- Integration with the clipboard system

Sources: [src/nuklear_edit.c:71-153](), [src/nuklear_edit.c:154-550]()

## Custom Drawing

Nuklear provides advanced drawing capabilities through a custom command buffer system that abstracts rendering from the actual drawing implementation.

### Canvas API

The canvas API allows direct drawing operations on a command buffer, providing fine-grained control over rendering.

```mermaid
flowchart TD
    A["Application"] --> B["Canvas Commands"]
    B --> C["Command Buffer"]
    C --> D["Backend Renderer"]
    
    subgraph "Canvas Commands"
        E["nk_stroke_line"]
        F["nk_stroke_curve"]
        G["nk_stroke_rect"]
        H["nk_stroke_circle"]
        I["nk_stroke_arc"]
        J["nk_stroke_triangle"]
        K["nk_stroke_polyline"]
        L["nk_stroke_polygon"]
        
        M["nk_fill_rect"]
        N["nk_fill_circle"]
        O["nk_fill_arc"]
        P["nk_fill_triangle"]
        Q["nk_fill_polygon"]
        
        R["nk_draw_image"]
        S["nk_draw_text"]
    end
```

With the canvas API, you can create custom widgets or complex visual elements by directly issuing drawing commands to the command buffer.

### Command Buffer Architecture

The command buffer is the core of Nuklear's drawing system:

```mermaid
graph TD
    A["Application"] -->|"Push Commands"| B["Command Buffer"]
    B -->|"Convert"| C["Draw Commands"]
    C -->|"Render"| D["Backend Renderer"]
    
    B --> E["Command Memory<br>nk_buffer"]
    
    subgraph "Command Types"
        F["nk_command_scissor"]
        G["nk_command_line"]
        H["nk_command_curve"]
        I["nk_command_rect"]
        J["nk_command_rect_filled"]
        K["nk_command_circle"]
        L["nk_command_circle_filled"]
        M["nk_command_text"]
        N["nk_command_image"]
        O["nk_command_custom"]
    end
```

Custom drawing provides several advantages:

1. **Direct control** over visual appearance
2. **Custom widgets** without modifying Nuklear's core
3. **Visual effects** like gradients, patterns, and animations
4. **Complex shapes** beyond the built-in primitives

Sources: [nuklear.h:739-754]()

### Custom Draw Command

Nuklear allows registering custom draw commands that can be processed by your renderer:

```c
struct nk_command_custom {
    struct nk_command header;
    short x, y, w, h;
    nk_handle callback_data;
    nk_command_custom_callback callback;
};
```

This enables rendering effects that aren't natively supported by Nuklear, such as gradients, patterns, or platform-specific rendering.

## Advanced Memory Management

Nuklear offers sophisticated memory management features that enable fine-grained control over allocation patterns, making it suitable for environments with limited resources or specific memory requirements.

### Pool Allocation System

For efficient memory management, Nuklear provides a pool allocation system:

```mermaid
flowchart TD
    A["nk_pool"] --> B["Pages"]
    B --> C["Page Elements"]
    
    D["nk_pool_init"] --> E["Dynamic Pool"]
    F["nk_pool_init_fixed"] --> G["Fixed Pool"]
    
    A --> H["Allocator<br>nk_allocator"]
    A --> I["Capacity"]
    A --> J["Buffer Type"]
    
    K["nk_pool_alloc"] --> L["Element Allocation"]
    M["nk_pool_free"] --> N["Memory Release"]
```

The pool allocator offers:
- Fixed-size element allocation
- Page-based growth strategy
- Efficient memory reuse
- Support for both dynamic and fixed memory pools

Sources: [src/nuklear_pool.c:9-65]()

### Memory Optimization Strategies

There are several approaches to memory management in Nuklear:

| Strategy | API | Best For | Trade-offs |
|----------|-----|----------|------------|
| Default Allocator | `nk_init_default` | General use | Uses malloc/free |
| Fixed Memory | `nk_init_fixed` | Embedded systems | Limited by initial allocation |
| Custom Allocator | `nk_init` | Memory tracking | Requires allocator implementation |
| Custom Buffers | `nk_init_custom` | Advanced control | Separate command/state buffers |

For highly constrained environments, the fixed memory approach prevents any dynamic allocation after initialization:

```c
void* memory = malloc(MAX_MEMORY);
nk_init_fixed(&ctx, memory, MAX_MEMORY, &font);
```

Sources: [src/nuklear_context.c:9-53]()

## Command Buffer Optimization

The command buffer is the heart of Nuklear's rendering system, and optimizing it can significantly improve performance.

### Zero Command Memory

Setting `NK_ZERO_COMMAND_MEMORY` will zero out the memory for each drawing command, which enables efficient comparison to detect unchanged frames:

```mermaid
flowchart TD
    A["Application Frame"] --> B{"Command Buffer<br>Changed?"}
    B -->|"Yes"| C["Render Frame"]
    B -->|"No"| D["Skip Rendering"]
    
    E["NK_ZERO_COMMAND_MEMORY"] --> F["Zero Commands"]
    F --> G["memcmp Commands"]
    G --> B
```

This optimization is especially useful for static UIs or when rendering is expensive.

Sources: [nuklear.h:107-111]()

### Vertex Buffer Output

For hardware-accelerated rendering, Nuklear provides a vertex buffer conversion system:

```mermaid
flowchart TD
    A["Command Buffer"] --> B["nk_convert"]
    B --> C["Vertex Buffer"]
    B --> D["Index Buffer"]
    B --> E["Draw Commands"]
    
    F["Backend Renderer"] --> G["Draw Primitives"]
    
    C --> G
    D --> G
    E --> G
```

Key optimization techniques:

1. **Batched Drawing**: Minimize draw calls by batching similar commands
2. **Clipping Optimization**: Skip rendering of off-screen elements
3. **Command Buffer Reuse**: Reset without reallocation
4. **Custom Vertex Format**: Tailor vertex data to your renderer

Sources: [nuklear.h:104-105]()

## Integration with External Systems

Nuklear is designed to work with external systems through various plugin interfaces.

### Text Input and Clipboard

```mermaid
flowchart TD
    A["nk_context"] --> B["Plugin Interfaces"]
    
    B --> C["nk_plugin_filter"]
    B --> D["nk_plugin_paste"]
    B --> E["nk_plugin_copy"]
    
    F["Application"] --> G["Clipboard System"]
    G --> D
    G --> E
    
    H["Text Edit"] --> C
    H --> D
    H --> E
```

Nuklear can integrate with the system clipboard through the following callbacks:

```c
// Custom filter to validate input characters
nk_bool custom_filter(const struct nk_text_edit*, nk_rune unicode);

// Copy text to system clipboard
void custom_copy(nk_handle userdata, const char* text, int len);

// Paste text from system clipboard
void custom_paste(nk_handle userdata, struct nk_text_edit*);
```

Sources: [nuklear.h:510-514]()

### Custom Input Handling

Nuklear's input system can be customized for various input sources:

```mermaid
flowchart TD
    A["nk_input_begin"] --> B["Input Processing"]
    B --> C["nk_input_end"]
    
    B --> D["nk_input_motion"]
    B --> E["nk_input_key"]
    B --> F["nk_input_button"]
    B --> G["nk_input_scroll"]
    B --> H["nk_input_char/glyph/unicode"]
    
    I["Application Input Events"] --> B
```

Advanced input features include:
- Key state-based input (`NK_KEYSTATE_BASED_INPUT`)
- Custom word boundary detection (`NK_IS_WORD_BOUNDARY`)
- Button click behavior customization (`NK_BUTTON_TRIGGER_ON_RELEASE`)

Sources: [nuklear.h:776-944]()

## Debug and Development Tools

Nuklear includes features to assist with debugging and development:

### Command Userdata

The `NK_INCLUDE_COMMAND_USERDATA` option adds a userdata pointer to each command, which can be useful for tracking command origins or associating metadata:

```c
// Set userdata for all commands
nk_set_user_data(&ctx, my_handle);
```

This can be used for:
- Shader selection based on widget type
- Debugging to trace command origins
- Custom rendering optimizations

Sources: [nuklear.h:107](), [src/nuklear_context.c:77-86]()

## Performance Considerations

When using Nuklear's advanced features, keep these performance guidelines in mind:

1. **Memory Management**:
   - Use fixed memory pools for predictable performance
   - Minimize allocations during frame rendering
   - Consider custom allocators for specific needs

2. **Command Buffer Optimization**:
   - Limit the number of draw commands
   - Use clipping to avoid processing off-screen elements
   - Consider using `NK_ZERO_COMMAND_MEMORY` to skip unchanged frames

3. **Text Editing**:
   - Large text buffers can impact performance
   - Use appropriate filters to validate input early
   - Consider limiting maximum input length for specialized fields

4. **Custom Drawing**:
   - Complex custom drawing can increase command buffer size
   - Batch similar drawing operations when possible
   - Balance between custom drawing and built-in widgets

By carefully applying these advanced features and optimization techniques, you can build complex and performant user interfaces while maintaining Nuklear's lightweight and flexible nature.

---

# Page: Text Editing

# Text Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- nuklear.h
- src/CHANGELOG
- src/nuklear.h
- src/nuklear_context.c
- src/nuklear_edit.c
- src/nuklear_pool.c
- src/nuklear_text_editor.c
- src/nuklear_util.c

</details>



This page documents Nuklear's text editing capabilities, which provide a complete system for handling user input in text fields, edit boxes, and other text-based widgets. Text editing in Nuklear supports features such as cursor movement, text selection, clipboard operations, and input filtering. For information about general widget styling, see [Styling System](#4.4).

## Overview

Nuklear's text editing system is composed of several integrated components that handle everything from low-level text manipulation to rendering and user interaction. The system provides:

- Single-line and multi-line text input
- Text selection, cursor positioning, and navigation
- Copy, cut, and paste operations
- Input filtering for specialized text fields (numbers, decimals, etc.)
- Undo/redo functionality

The text editing functionality is used by various widgets like `nk_edit`, `nk_property`, and others that require text input.

```mermaid
flowchart TD
    A["nk_context"] --> B["Input System"]
    A --> C["Widget System"]
    C --> D["Text Editing System"]
    D --> E["nk_text_edit Structure"]
    E --> F["Text Storage (nk_str)"]
    E --> G["Cursor & Selection"]
    E --> H["Undo System"]
    D --> I["Input Filters"]
    D --> J["Key Handlers"]
    D --> K["Drawing Functions"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [src/nuklear_text_editor.c:1-50](), [nuklear.h:457-464]()

## Core Architecture

The central component of Nuklear's text editing system is the `struct nk_text_edit`, which manages text contents, cursor state, selection, and operation mode.

### Text Edit Structure

```mermaid
classDiagram
    class nk_text_edit {
        +nk_str string
        +int cursor
        +int select_start
        +int select_end
        +nk_scroll scrollbar
        +nk_bool has_preferred_x
        +float preferred_x
        +nk_text_edit_type mode
        +nk_plugin_filter filter
        +nk_undo_state undo
        +nk_clipboard clip
    }

    class nk_str {
        +buffer text storage
        +methods for string manipulation
    }

    class nk_undo_state {
        +undo history
        +redo functionality
    }
    
    nk_text_edit --> nk_str
    nk_text_edit --> nk_undo_state
```

Sources: [nuklear.h:462-464](), [src/nuklear_text_editor.c:10-25]()

Key Components:
- `string`: Text storage using the `nk_str` data structure
- `cursor`: Current cursor position (index within text)
- `select_start`/`select_end`: Start and end indices of text selection
- `mode`: One of three modes - VIEW (read-only), INSERT, or REPLACE
- `filter`: Optional function pointer to validate character input
- `undo`: Manages undo/redo history
- `clip`: Clipboard handling (copy/paste)

## Text Input Handling

The text editing system processes input through several interlinked methods.

### Input Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant NK as nk_context
    participant Edit as nk_text_edit
    participant Filter as Input Filter
    
    App->>NK: Input events (key presses, mouse, etc.)
    NK->>Edit: nk_textedit_text() for character input
    Edit->>Filter: Check if character is allowed
    Filter-->>Edit: Allow/reject character
    Edit->>Edit: Update text content
    NK->>Edit: nk_textedit_key() for navigation/commands
    Edit->>Edit: Move cursor/selection
    NK-->>App: Return edit status (active/inactive/changed)
```

Sources: [src/nuklear_text_editor.c:367-415](), [src/nuklear_text_editor.c:416-623]()

### Input Filtering

Nuklear provides several built-in input filters that can be applied to edit fields:

| Filter Function | Description |
|-----------------|-------------|
| `nk_filter_default` | Accepts all characters |
| `nk_filter_ascii` | Only accepts ASCII characters (0-127) |
| `nk_filter_float` | Only accepts characters valid in floating-point numbers |
| `nk_filter_decimal` | Only accepts digits and minus sign |
| `nk_filter_hex` | Only accepts hexadecimal characters (0-9, a-f, A-F) |
| `nk_filter_oct` | Only accepts octal characters (0-7) |
| `nk_filter_binary` | Only accepts binary characters (0-1) |

Sources: [src/nuklear_edit.c:9-64]()

Custom filters can be created by implementing the `nk_plugin_filter` function type:

```c
typedef nk_bool(*nk_plugin_filter)(const struct nk_text_edit*, nk_rune unicode);
```

## Text Navigation and Selection

Nuklear provides comprehensive text navigation capabilities with support for:

- Cursor movement by character, word, or line
- Text selection with mouse or keyboard
- Automatic scrolling to keep cursor in view

### Navigation Commands

```mermaid
flowchart TD
    A["nk_textedit_key()"] --> B{"Key Type?"}
    
    B -->|"Arrow Keys"| C["Cursor Movement"]
    C --> C1["Left/Right (by character)"]
    C --> C2["Up/Down (by line)"]
    C --> C3["Word Left/Right (by word)"]
    
    B -->|"Home/End"| D["Line Navigation"]
    D --> D1["TEXT_LINE_START"]
    D --> D2["TEXT_LINE_END"]
    
    B -->|"Ctrl+Home/End"| E["Document Navigation"]
    E --> E1["TEXT_START"]
    E --> E2["TEXT_END"]
    
    B -->|"Shift+Movement"| F["Selection"]
    
    B -->|"Editing Keys"| G["Text Modification"]
    G --> G1["Delete/Backspace"]
    G --> G2["Cut/Copy/Paste"]
    G --> G3["Insert/Replace Mode"]
```

Sources: [src/nuklear_text_editor.c:416-623](), [nuklear.h:776-810]()

### Mouse Interaction

Mouse events drive several editing operations:

1. **Click**: Sets cursor position and clears selection
2. **Drag**: Extends selection from cursor to current position
3. **Double-click**: Selects word under cursor
4. **Scrolling**: Navigates through text in multi-line editors

Sources: [src/nuklear_text_editor.c:123-144]()

## Clipboard Operations

Nuklear text editing supports standard clipboard operations:

1. **Copy**: Copies selected text to clipboard
2. **Cut**: Removes selected text and copies it to clipboard
3. **Paste**: Inserts clipboard content at cursor position

These operations are implemented through the following functions:

- `nk_textedit_cut`: Deletes selected text (can be copied to clipboard if enabled)
- `nk_textedit_paste`: Inserts text at current cursor position

For clipboard functionality to work, the application must provide clipboard handlers:

```c
typedef void(*nk_plugin_paste)(nk_handle, struct nk_text_edit*);
typedef void(*nk_plugin_copy)(nk_handle, const char*, int len);
```

Sources: [src/nuklear_text_editor.c:329-366](), [nuklear.h:512-514]()

## Rendering and Drawing

Nuklear's text editing system includes specialized drawing functions to render text with appropriate styling and visual feedback.

### Drawing Process

```mermaid
flowchart TD
    A["nk_do_edit()"] --> B["Calculate Visible Area"]
    B --> C["Draw Background"]
    C --> D["Determine Text Colors"]
    D --> E{"Has Selection?"}
    
    E -->|"Yes"| F["Draw Text in Chunks"]
    F --> F1["Before Selection"]
    F --> F2["Selection (Highlighted)"]
    F --> F3["After Selection"]
    
    E -->|"No"| G["Draw All Text"]
    
    G --> H["Draw Cursor"]
    F3 --> H
    
    H --> I["Draw Scrollbar"]
    I --> J["Handle Mouse Input"]
```

Sources: [src/nuklear_edit.c:71-152](), [src/nuklear_edit.c:154-757]()

The text editor draws:
- Background according to widget state (normal/hover/active)
- Text with appropriate coloring
- Selection highlighting
- Text cursor
- Scrollbars for multi-line editors

## Usage and Integration

### Edit Widget Flags

Text editing widgets can be configured with various flags:

| Flag | Description |
|------|-------------|
| `NK_EDIT_DEFAULT` | Single-line editor |
| `NK_EDIT_MULTILINE` | Multi-line editor |
| `NK_EDIT_READ_ONLY` | Text cannot be modified |
| `NK_EDIT_AUTO_SELECT` | Text is selected when activated |
| `NK_EDIT_SIG_ENTER` | A signal will be triggered when Enter is pressed |
| `NK_EDIT_ALLOW_TAB` | Tab key will insert a tab character instead of changing focus |
| `NK_EDIT_NO_CURSOR` | No visual cursor will be shown |
| `NK_EDIT_SELECTABLE` | Text can be selected but not edited |
| `NK_EDIT_CLIPBOARD` | Clipboard functionality is enabled |
| `NK_EDIT_CTRL_ENTER_NEWLINE` | Ctrl+Enter creates a new line |
| `NK_EDIT_NO_HORIZONTAL_SCROLL` | Horizontal scrolling is disabled |
| `NK_EDIT_ALWAYS_INSERT_MODE` | Always use insert mode |
| `NK_EDIT_FILTER_*` | Various filtering options |

Sources: [nuklear.h:5110-5140]()

### Example Implementation

When implementing a text editing widget like `nk_edit`, Nuklear performs these steps:

1. Initialize edit state if not already active
2. Process input events (key presses, mouse, etc.)
3. Filter incoming text according to configured filters
4. Handle clipboard operations
5. Draw the edit field with current text, selection, and cursor
6. Return status (active/inactive/changed)

## Integration with Other Widgets

Nuklear's text editing system is integrated into several other widgets:

- `nk_property`: Editable numerical properties
- `nk_combo`: Combo box with editable text fields
- `nk_popup`: Can contain text editing widgets
- `nk_filter_*`: Input filtering for specialized fields

This integration ensures consistent behavior across all text input widgets in the library.

Sources: [nuklear.h:5139-5240]()

## Performance Considerations

For optimal performance:

1. Avoid unnecessarily large editors for small text fields
2. Use appropriate input filters to prevent invalid input
3. For custom rendering, implement efficient clipboard handlers
4. Consider using fixed-size buffers when text length is known in advance

The text editor is designed to be efficient in the context of immediate mode GUI, with careful handling of text buffer allocation and minimal state updates.

---

# Page: Custom Drawing

# Custom Drawing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demo/common/overview.c
- demo/common/style.c
- nuklear.h
- src/CHANGELOG
- src/nuklear.h
- src/nuklear_button.c
- src/nuklear_chart.c
- src/nuklear_input.c
- src/nuklear_progress.c
- src/nuklear_slider.c
- src/nuklear_toggle.c

</details>



Custom drawing in Nuklear refers to the ability to draw arbitrary shapes, images, and other visual elements directly using the command buffer system, rather than relying solely on the built-in widgets. This functionality allows for greater flexibility in creating unique UI elements and visual effects that aren't possible with standard widgets alone.

For information about the general drawing system architecture, see [Drawing System](#3.3).

## Overview of Nuklear's Drawing System

Nuklear follows an immediate mode GUI pattern where drawing commands are generated and stored in command buffers, which are later processed by a backend renderer. Custom drawing gives you direct access to this command system.

```mermaid
flowchart TD
    A["Application"] --> B["nk_context"]
    B --> C["Command Buffer<br>nk_command_buffer"]
    C --> D["Drawing Commands"]
    D --> E["Backend Renderer"]
    
    F["Custom Drawing<br>Functions"] --> C
    
    subgraph "Custom Drawing Commands"
        F
    end
    
    subgraph "Command Processing"
        D
        E
    end
```

Sources: [nuklear.h:712-750](), [nuklear.h:4000-4100]()

## Accessing the Command Buffer

To perform custom drawing in Nuklear, you need access to a command buffer. There are several ways to obtain a command buffer:

1. **Window Command Buffer**: Available during window building
2. **Canvas Widget**: A dedicated widget for custom drawing
3. **Custom Widget**: When implementing custom widgets

### The Canvas Widget

The most common way to perform custom drawing is through the canvas widget, which provides a rectangular area dedicated to custom drawing operations.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant NK as "Nuklear"
    participant Canvas as "Canvas Widget"
    participant CmdBuf as "Command Buffer"
    
    App->>NK: Begin Window
    App->>NK: nk_layout_row_xxx()
    App->>NK: nk_canvas_begin()
    NK->>Canvas: Create Canvas
    Canvas->>CmdBuf: Provide Command Buffer
    App->>CmdBuf: Draw Primitive Shapes
    App->>CmdBuf: Draw Complex Shapes
    App->>CmdBuf: Draw Images
    App->>NK: nk_canvas_end()
    App->>NK: End Window
```

Sources: [nuklear.h:4520-4610]()

## Basic Drawing Primitives

Nuklear provides several functions to draw basic shapes directly to the command buffer.

| Function | Description |
|----------|-------------|
| `nk_stroke_line` | Draws a line between two points with specified thickness |
| `nk_stroke_curve` | Draws a bezier curve with specified control points |
| `nk_stroke_rect` | Draws an outlined rectangle with specified rounding |
| `nk_stroke_circle` | Draws an outlined circle |
| `nk_stroke_arc` | Draws an arc/part of a circle outline |
| `nk_stroke_triangle` | Draws an outlined triangle |
| `nk_stroke_polyline` | Draws a series of connected lines |
| `nk_stroke_polygon` | Draws an outlined polygon |
| `nk_fill_rect` | Draws a filled rectangle with optional rounding |
| `nk_fill_circle` | Draws a filled circle |
| `nk_fill_arc` | Draws a filled arc/part of a circle |
| `nk_fill_triangle` | Draws a filled triangle |
| `nk_fill_polygon` | Draws a filled polygon |

Sources: [nuklear.h:4250-4500]()

## Advanced Drawing Operations

### Drawing Images

You can draw images using the `nk_draw_image` function, which takes an image handle previously loaded through Nuklear's image handling system.

```c
nk_draw_image(cmd, rect, &image, nk_white);
```

### Text Rendering

You can render text directly to the command buffer using functions like `nk_draw_text`.

```c
nk_draw_text(cmd, rect, text, len, font, background_color, foreground_color);
```

### Custom Shapes and Paths

For more complex shapes, you can combine multiple primitive drawing operations to create custom shapes and visual elements.

Sources: [nuklear.h:4700-4800](), [src/nuklear_button.c:10-74]()

## Usage Example: Custom Canvas Drawing

The most common way to implement custom drawing is using the canvas widget, which provides a dedicated drawing area within a window.

```mermaid
graph TD
    A["Begin Window<br>nk_begin()"] --> B["Layout Setup<br>nk_layout_row_xxx()"]
    B --> C["Begin Canvas<br>nk_canvas_begin()"]
    C --> D["Get Command Buffer<br>struct nk_command_buffer*"]
    D --> E["Draw Operations<br>nk_stroke_xxx(), nk_fill_xxx()"]
    E --> F["End Canvas<br>nk_canvas_end()"]
    F --> G["End Window<br>nk_end()"]
```

The general pattern for using the canvas is:

1. Begin a window with `nk_begin()`
2. Set up layout for the canvas using layout functions
3. Begin a canvas with `nk_canvas_begin()`
4. Perform drawing operations on the returned command buffer
5. End the canvas with `nk_canvas_end()`
6. End the window with `nk_end()`

Sources: [demo/common/overview.c:140-220]()

## Drawing in Widgets and Custom Controls

Custom drawing is also useful when implementing custom widgets or extending existing ones. In these cases, you typically use the command buffer provided to widget implementation functions.

### Symbols and Symbol Drawing

Nuklear has built-in support for drawing common symbols through the `nk_draw_symbol` function, which is used internally for buttons and other widgets that display symbols.

```c
nk_draw_symbol(cmd, type, content, background, foreground, border_width, font);
```

Sources: [src/nuklear_button.c:10-74]()

## Coordinate Systems and Transformations

When working with custom drawing, it's important to understand Nuklear's coordinate system:

- The origin (0,0) is at the top-left corner
- X coordinates increase to the right
- Y coordinates increase downward
- Coordinates are specified in pixels

Nuklear doesn't provide matrix-based transformations, so any transformations (rotation, scaling, etc.) must be calculated by the application before drawing.

Sources: [nuklear.h:4100-4200]()

## Best Practices

When implementing custom drawing in Nuklear:

1. **Minimize Drawing Commands**: Each drawing operation adds to the command buffer, affecting performance.
2. **Batch Similar Operations**: Try to group similar drawing operations together.
3. **Use Clipping**: Apply clipping to avoid drawing outside the intended area.
4. **Handle Different DPI Settings**: Consider screen DPI when specifying sizes and positions.
5. **Disable Widgets When Drawing**: Set `NK_WINDOW_NO_INPUT` for windows that only contain custom drawing if no interaction is needed.

## Integration with Backend Renderers

Custom drawing commands are processed like any other commands in Nuklear. The backend renderer converts these commands into actual drawing calls (e.g., OpenGL, DirectX, etc.).

```mermaid
flowchart LR
    A["Application"] --> B["Nuklear Context"]
    B --> C["Command Buffer"]
    C --> D["Drawing Commands"]
    
    D --> E["nk_convert()"]
    E --> F["Vertex Buffer"]
    F --> G["Backend Renderer<br>OpenGL/DirectX/etc."]
    
    subgraph "Nuklear Command Generation"
        A
        B
        C
        D
    end
    
    subgraph "Backend Rendering"
        E
        F
        G
    end
```

When using custom drawing, the drawing commands you issue are added to the command buffer and then processed by the backend renderer just like commands from standard widgets.

Sources: [nuklear.h:735-756]()

## Limitations

While Nuklear's custom drawing system is powerful, it has some limitations:

1. No hardware acceleration for custom paths or complex shapes
2. Limited support for anti-aliasing (depends on the backend)
3. No built-in support for gradients or complex fill patterns
4. No direct support for transformations (rotation, scaling, etc.)

For advanced graphics effects beyond what Nuklear provides, consider rendering directly to a texture and then using Nuklear's image drawing capabilities to display it.

---

# Page: Optimization Techniques

# Optimization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Readme.md
- example/canvas.c
- example/extended.c
- example/file_browser.c
- example/skinning.c
- nuklear.h
- src/CHANGELOG
- src/nuklear.h

</details>



This page documents various strategies and techniques for optimizing the performance of Nuklear in your applications. Since Nuklear is an immediate mode GUI library that rebuilds the entire UI every frame, performance optimization is crucial for applications with complex interfaces or resource constraints.

For information about optimizing specific backends, see [Backend Integrations](#6).

## Memory Management Optimization

One of the most significant factors affecting Nuklear's performance is memory management. Nuklear provides several memory allocation strategies with different performance characteristics.

```mermaid
flowchart TD
    A["Memory Management Options"]
    B["Default Allocator\n(Standard Library)"]
    C["Fixed Memory\n(Single Memory Block)"]
    D["Custom Allocator\n(User-Defined)"]
    E["Custom Buffers\n(Separate Command/Panel Buffers)"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> B1["nk_init_default()"]
    C --> C1["nk_init_fixed()"]
    D --> D1["nk_init()"]
    E --> E1["nk_init_custom()"]
    
    style A stroke-width:2px
```

Sources: [nuklear.h:575-645]()

### Standard Library Allocator

The default allocator uses standard library functions (malloc/free). While convenient, this approach can lead to memory fragmentation and unpredictable performance due to dynamic allocations during runtime.

```c
struct nk_context ctx;
nk_init_default(&ctx, &font->handle);
```

This initialization method requires defining `NK_INCLUDE_DEFAULT_ALLOCATOR` and is suitable for non-performance-critical applications.

### Fixed Memory Allocator

For improved performance and memory control, use a fixed-size memory block:

```c
void *memory = calloc(1, MAX_MEMORY);
struct nk_context ctx;
nk_init_fixed(&ctx, memory, MAX_MEMORY, &font);
```

This approach eliminates dynamic memory allocations during runtime, resulting in more predictable performance and is especially beneficial for embedded systems or applications with strict memory requirements.

### Custom Memory Allocator

For maximum control, you can implement custom allocation strategies:

```c
struct nk_allocator alloc;
alloc.userdata.ptr = &my_allocator;
alloc.alloc = my_alloc_function;
alloc.free = my_free_function;
nk_init(&ctx, &alloc, &font);
```

This approach allows you to implement specialized memory management like pool allocators or arena allocators tailored to your application's needs.

Sources: [nuklear.h:358-445]()

## Command Buffer Optimization

Nuklear generates drawing commands for each frame, which are then translated into rendering commands. Optimizing this process can significantly improve performance.

```mermaid
graph LR
    A["UI Definition"]
    B["Command Generation"]
    C["Command Buffer"]
    D["Vertex/Index Conversion"]
    E["Renderer Backend"]
    
    A -->|"nk_xxx widgets"| B
    B -->|"nk_command_xxx"| C
    C -->|"nk_convert()"| D
    D -->|"Backend Specific"| E
    
    F["Optimization Points"]
    F -->|"NK_ZERO_COMMAND_MEMORY"| C
    F -->|"NK_INCLUDE_VERTEX_BUFFER_OUTPUT"| D
    F -->|"Custom Command Processing"| E
    
    style F stroke-width:2px
```

Sources: [nuklear.h:96-110]()

### Command Memory Zero-ing

Enabling `NK_ZERO_COMMAND_MEMORY` zeroes out memory for each drawing command added to the command buffer:

```c
#define NK_ZERO_COMMAND_MEMORY
```

This allows for fast comparison between frames using `memcmp()` to detect if the UI has changed, potentially skipping rendering completely when the interface remains static.

Sources: [nuklear.h:108-109](), [src/CHANGELOG:85-88]()

### Vertex Buffer Optimization

When `NK_INCLUDE_VERTEX_BUFFER_OUTPUT` is defined, Nuklear can output optimized vertex and index buffers suitable for hardware-accelerated rendering:

```c
struct nk_convert_config config;
// Configure vertex layout
nk_convert(ctx, &cmds, &vbuf, &ebuf, &config);
```

This is essential for performance in OpenGL, DirectX, Vulkan, or other GPU-accelerated backends.

Sources: [nuklear.h:104-105](), [example/extended.c:676-686]()

## Layout and UI Construction Optimization

The way you structure your UI can have a significant impact on performance.

```mermaid
graph TD
    A["UI Construction Optimization"]
    B["Layout Strategy"]
    C["Widget Management"]
    D["Window Management"]
    
    A --> B
    A --> C
    A --> D
    
    B --> B1["Static Layouts\nnk_layout_row_static()"]
    B --> B2["Dynamic Layouts\nnk_layout_row_dynamic()"]
    
    C --> C1["Group Similar Widgets"]
    C --> C2["Minimize Style Changes"]
    
    D --> D1["Use NK_WINDOW_NO_INPUT"]
    D --> D2["Collapsed Window Optimization"]
    D --> D3["Window Visibility Checks"]
    
    style A stroke-width:2px
```

Sources: [example/extended.c:190-215](), [example/canvas.c:354-394]()

### Layout Strategy Optimization

Choose the most efficient layout method for your needs:

- **Static layouts** are more efficient than dynamic layouts:
  ```c
  nk_layout_row_static(ctx, 30, 80, 4); // Fixed width columns
  ```

- **Dynamic layouts** recalculate sizes but are more flexible:
  ```c
  nk_layout_row_dynamic(ctx, 30, 4); // Proportionally sized columns
  ```

- **Use row templates** for complex layouts that don't change frequently:
  ```c
  nk_layout_row_template_begin(ctx, 30);
  nk_layout_row_template_push_static(ctx, 80);
  nk_layout_row_template_push_variable(ctx, 80);
  nk_layout_row_template_end(ctx);
  ```

### Minimize State Changes

Group widgets with similar styles together to reduce state changes during rendering. Each state change can cause additional processing and potentially new draw commands.

### Window Optimization

- Use `NK_WINDOW_NO_INPUT` flag for non-interactive windows:
  ```c
  nk_begin(ctx, "Display Only", rect, NK_WINDOW_NO_INPUT);
  ```

- Check for window visibility before building UI:
  ```c
  if (nk_window_is_hidden(ctx, "Window Name"))
      return; // Skip building this window
  ```

- Use minimized state to skip rendering window contents:
  ```c
  if (nk_window_is_collapsed(ctx, "Window Name"))
      // Skip creating complex UI elements
  ```

Sources: [example/skinning.c:735-763]()

## Memory Buffer Sizing

Properly sizing your buffers can prevent reallocations and improve performance:

```c
// Recommended buffer sizes for moderate UIs
#define MAX_VERTEX_MEMORY 512 * 1024
#define MAX_ELEMENT_MEMORY 128 * 1024

// For complex UIs, increase these values
// #define MAX_VERTEX_MEMORY 4 * 1024 * 1024
// #define MAX_ELEMENT_MEMORY 1 * 1024 * 1024
```

For `nk_init_fixed()`, ensure the memory block is large enough to avoid running out of memory but not excessively large to waste resources.

Sources: [example/canvas.c:31-33](), [example/extended.c:31-32]()

## Scrollbar Optimization

Nuklear provides scrollbar auto-hiding to reduce drawing commands:

```c
#define NK_SCROLLBAR_HIDING_TIMEOUT 4.0f // Default timeout in seconds
```

To enable this feature, set the delta time in your context:

```c
ctx.delta_time_seconds = delta_time;
```

This feature reduces draw calls when scrollbars are not in use.

Sources: [nuklear.h:29-31]()

## Backend-Specific Optimizations

Different rendering backends have unique optimization strategies:

### OpenGL Optimization

- Use Vertex Array Objects (VAO) for faster state changes
- Implement scissor testing to avoid drawing off-screen content
- Consider using texture atlases for UI elements

### Software Rendering Optimization

- Use fast memory operations for pixel manipulation
- Implement dirty rectangle tracking to avoid redrawing unchanged areas
- Consider fixed-point math instead of floating-point for embedded systems

Sources: [example/canvas.c:208-306](), [example/extended.c:632-754]()

## Platform-Specific Considerations

### Mobile Platforms

- Minimize draw calls and state changes
- Use smaller buffer sizes to reduce memory footprint
- Consider using fixed memory allocation

### Embedded Systems

- Eliminate all dynamic memory allocations
- Use static layouts exclusively
- Minimize floating-point operations where possible

### Desktop Applications

- Leverage multi-threading for UI construction and rendering
- Use larger buffer sizes to accommodate complex UIs
- Take advantage of hardware acceleration

## Advanced Techniques

### Custom Draw Command Processing

For advanced use cases, implement custom draw command processing to optimize specifically for your rendering backend:

```c
nk_draw_foreach(cmd, ctx, cmds) {
    // Custom optimization for specific command types
    if (cmd->type == NK_COMMAND_RECT_FILLED) {
        // Specialized fast path for filled rectangles
    } else {
        // Default handling
    }
}
```

### Batching Similar Commands

In custom backends, you can implement batching of similar commands to reduce state changes:

```c
// Group all text commands together
// Group all rectangle commands together
// etc.
```

### Zero-Copy Rendering

For ultimate performance, implement zero-copy techniques to avoid buffer copying between CPU and GPU:

```c
// Map GPU buffers directly
// Write commands directly to mapped memory
// Submit without additional copies
```

Sources: [example/extended.c:660-675]()

## Profiling and Measurement

To effectively optimize Nuklear:

1. Measure baseline performance with representative UI
2. Identify bottlenecks using profiling tools
3. Apply optimization techniques targeting these bottlenecks
4. Re-measure to verify improvements
5. Repeat until performance goals are met

Sources: [nuklear.h:20-177](), [Readme.md:5-18]()

## Tips for Immediate Mode Performance

Since Nuklear is an immediate mode GUI library, certain techniques apply specifically to this paradigm:

1. **Minimize Conditionals**: Reduce branching in your UI code when possible
2. **Cache Calculations**: Calculate values used in UI layout only when they change
3. **Throttle Updates**: For complex UIs, consider updating different sections at different rates
4. **Profile UI Sections**: Identify which UI elements are most expensive to render
5. **Consider UI Pruning**: Don't build UI elements that are off-screen or not visible

By applying these optimization techniques, you can significantly improve the performance of Nuklear in your applications while maintaining its immediate mode simplicity and flexibility.

---

# Page: Examples and Demos

# Examples and Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demo/allegro5/Makefile
- demo/common/overview.c
- demo/common/style.c
- demo/glfw_opengl2/Makefile
- demo/glfw_opengl2/main.c
- demo/glfw_opengl3/Makefile
- demo/glfw_opengl3/main.c
- demo/sdl_opengl2/main.c
- demo/sdl_opengl3/main.c
- demo/x11_opengl2/main.c
- demo/x11_opengl3/main.c
- example/Makefile
- src/nuklear_button.c
- src/nuklear_chart.c
- src/nuklear_input.c
- src/nuklear_progress.c
- src/nuklear_slider.c
- src/nuklear_toggle.c

</details>



This page provides a comprehensive overview of the example applications and demo code included with Nuklear. These examples demonstrate how to integrate Nuklear into different environments and showcase the library's widgets and features.

## Demo Architecture

Nuklear's demo system is designed to showcase the library's capabilities across different platforms and rendering backends. The demos are organized into common functionality and backend-specific implementations.

### Overall Structure

```mermaid
graph TD
    A["Application Entry Point"]
    B["Backend Initialization"]
    C["Nuklear Context Setup"]
    D["Demo Content"]
    E["Rendering Loop"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E -- "Next Frame" --> D
    
    B1["SDL Backend"]
    B2["GLFW Backend"]
    B3["X11 Backend"]
    B4["Allegro Backend"]
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    
    D1["Overview Demo"]
    D2["Calculator Demo"]
    D3["Canvas Demo"]
    D4["Style Configurator"]
    D5["Node Editor"]
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    D --> D5
```

Sources: [demo/sdl_opengl3/main.c](), [demo/glfw_opengl3/main.c](), [demo/x11_opengl2/main.c](), [demo/allegro5/Makefile]()

### Demo Modules and Features

```mermaid
graph LR
    A["Common Demo Content"] --> B["overview.c"]
    A --> C["calculator.c"]
    A --> D["canvas.c"] 
    A --> E["style_configurator.c"]
    A --> F["node_editor.c"]
    A --> G["file_browser.c"]
    
    B --> B1["Widgets showcase"]
    B --> B2["Layout examples"]
    B --> B3["Styling examples"]
    
    C --> C1["Calculator UI"]
    
    D --> D1["Custom drawing"]
    
    E --> E1["Theme customization"]
    
    F --> F1["Node connections"]
    F --> F2["Drag and drop"]
    
    G --> G1["File navigation"]
    G --> G2["Icon handling"]
```

Sources: [demo/common/overview.c](), [demo/sdl_opengl3/main.c:201-215]()

## Building and Running Demos

Each demo application is organized by backend and rendering API. The project includes example implementations for:

- SDL with OpenGL2/3
- GLFW with OpenGL2/3
- X11 with OpenGL2/3
- Allegro5

### Building the Demos

Most demos use makefiles for compilation. Here's a general approach to building them:

1. Navigate to the specific demo directory:
   ```
   cd demo/[backend]
   ```
2. Compile using make:
   ```
   make
   ```
3. Run the resulting binary:
   ```
   ./bin/demo
   ```

For example, to build and run the SDL OpenGL3 demo:

```
cd demo/sdl_opengl3
make
./bin/demo
```

The build process relies on the platform's native development tools and dependencies like SDL, GLFW, or X11 development libraries.

Sources: [demo/glfw_opengl3/Makefile](), [demo/sdl_opengl3/main.c](), [example/Makefile]()

## Demo Examples

Nuklear includes several examples that showcase different aspects of the library. These examples are often configurable through compile-time flags in the main.c files.

### Overview Demo

The overview demo is the most comprehensive example, showcasing most of Nuklear's widgets and layout capabilities. It includes examples of:

- Buttons, checkboxes, and radio buttons
- Text input fields
- Sliders and progress bars
- Combo boxes and drop-downs
- Menus and contextual menus
- Charts and graphs
- Color pickers
- Property editors
- Date and time pickers

This demo is defined in [demo/common/overview.c]() and is included in most backend demonstrations.

To enable it, the `INCLUDE_OVERVIEW` flag is defined in the main file:

```c
#define INCLUDE_OVERVIEW
```

Sources: [demo/common/overview.c](), [demo/sdl_opengl3/main.c:45](), [demo/glfw_opengl3/main.c:44]()

### Demo Structure and Flow

The typical flow of a Nuklear demo is illustrated below:

```mermaid
sequenceDiagram
    participant App as "Main App"
    participant Backend as "Backend (SDL/GLFW/etc.)"
    participant NK as "Nuklear Context"
    participant Demo as "Demo Module"
    
    App->>Backend: Initialize platform
    Backend-->>App: Create window
    App->>NK: Initialize Nuklear context
    App->>NK: Set up fonts
    
    loop Each Frame
        App->>Backend: Poll events
        Backend-->>NK: Convert platform events to Nuklear input
        App->>NK: Begin input
        App->>NK: Process input
        App->>NK: End input
        
        App->>Demo: Call demo function (overview, calculator, etc.)
        Demo->>NK: Create windows and UI elements
        NK-->>Demo: Handle widget interactions
        
        App->>NK: Render UI to backend
        Backend->>App: Present to screen
    end
    
    App->>NK: Clean up Nuklear
    App->>Backend: Clean up platform
```

Sources: [demo/sdl_opengl3/main.c:152-230](), [demo/glfw_opengl3/main.c:138-208]()

## Available Demo Modules

### Overview Demo

The overview demo showcases most of Nuklear's widgets and features in a single window. It demonstrates:

- Window management with flags (movable, scalable, etc.)
- Menu bars and dropdown menus
- Various button types (normal, symbol, image)
- Checkboxes and radio buttons
- Sliders and progress bars
- Text widgets and alignment options
- Property editors
- Charts (line, column, mixed)
- Combo boxes with different content types
- Selectable items
- Text editing

The overview demo provides a comprehensive showcase of what Nuklear is capable of and serves as a reference for how to use different widgets.

Sources: [demo/common/overview.c]()

### Calculator Demo

A simple calculator application that demonstrates:

- Layout organization
- Button grids
- Text display
- Basic application logic

Sources: [demo/sdl_opengl3/main.c:202]()

### Canvas Demo

Demonstrates custom drawing capabilities:

- Direct drawing to a canvas
- Line drawing
- Shape drawing
- Custom interaction handling

Sources: [demo/sdl_opengl3/main.c:205]()

### Style Configurator

A tool for interactively customizing Nuklear's visual style:

- Color scheme editing
- Widget appearance customization
- Real-time preview

Sources: [demo/sdl_opengl3/main.c:211]()

### Node Editor

Demonstrates complex interactive UI with:

- Node-based interface
- Connection handling
- Drag and drop functionality
- Custom rendering

Sources: [demo/sdl_opengl3/main.c:214]()

### File Browser

A file system browser demo (in some backends):

- Directory navigation
- File type detection and icons
- File selection

Sources: [demo/glfw_opengl2/main.c:202]()

## Integration Methods

The demo applications demonstrate different methods of integrating Nuklear with various backends. This typically follows a pattern:

1. Initialize the backend (SDL, GLFW, X11, etc.)
2. Create a window and OpenGL/rendering context
3. Initialize Nuklear with the appropriate backend
4. Set up fonts and styling
5. Enter the main loop:
   - Process input events and convert to Nuklear input
   - Define the UI for each frame
   - Render the UI using the backend renderer
   - Present the frame

### Backend-specific Integration

```mermaid
graph TD
    A["Backend Selection"]
    
    B1["SDL Integration"]
    B2["GLFW Integration"]
    B3["X11 Integration"]
    B4["Allegro Integration"]
    
    A --> B1
    A --> B2
    A --> B3
    A --> B4
    
    B1 --> C1["SDL OpenGL2"]
    B1 --> C2["SDL OpenGL3"]
    B1 --> C3["SDL Software Renderer"]
    
    B2 --> D1["GLFW OpenGL2"]
    B2 --> D2["GLFW OpenGL3"]
    
    B3 --> E1["X11 OpenGL2"]
    B3 --> E2["X11 OpenGL3"]
    
    C1 --> F["Nuklear Demo Content"]
    C2 --> F
    C3 --> F
    D1 --> F
    D2 --> F
    E1 --> F
    E2 --> F
    B4 --> F
```

Sources: [demo/sdl_opengl3/main.c](), [demo/glfw_opengl3/main.c](), [demo/glfw_opengl2/main.c](), [demo/x11_opengl2/main.c]()

## Customizing and Extending Demos

The demos are designed to be modular and extensible. You can:

1. Add new demo modules by creating new files in the `demo/common/` directory
2. Include them in the main.c file with an appropriate define
3. Call your demo function in the main loop

For example, to add a new "MyDemo" feature:

1. Create `demo/common/my_demo.c` with a `my_demo()` function
2. Add `#define INCLUDE_MYDEMO` in the main.c file
3. Include your file with `#include "../../demo/common/my_demo.c"`
4. Call your function in the main loop with `my_demo(ctx);`

### Demo Configuration

Most demos allow you to configure which examples to include by modifying the defines at the top of the main.c file:

```c
/* Uncomment to enable specific demos */
/*#define INCLUDE_ALL */
/*#define INCLUDE_STYLE */
/*#define INCLUDE_CALCULATOR */
/*#define INCLUDE_CANVAS */
#define INCLUDE_OVERVIEW
/*#define INCLUDE_CONFIGURATOR */
/*#define INCLUDE_NODE_EDITOR */
```

This allows you to focus on specific examples or include all of them.

Sources: [demo/sdl_opengl3/main.c:41-47](), [demo/glfw_opengl3/main.c:40-46]()

## Styling in Demos

Nuklear demos showcase different styles and themes. The `style.c` file contains multiple theme implementations:

- Black theme
- White theme
- Red theme
- Blue theme
- Dark theme
- Dracula theme
- Catppuccin themes (Latte, Frappe, Macchiato, Mocha)

These themes demonstrate how to customize Nuklear's appearance comprehensively.

Sources: [demo/common/style.c](), [demo/sdl_opengl3/main.c:140-151]()

## Key Demo Components

### Widget Demonstrations

The overview demo shows how to use and combine various Nuklear widgets:

| Widget Type | Examples |
|-------------|----------|
| **Basic Widgets** | Buttons, labels, checkboxes, radio buttons |
| **Input Widgets** | Text input, numeric input, property editors |
| **Complex Widgets** | Charts, combo boxes, selectable lists, color pickers |
| **Layout Systems** | Row layouts, dynamic layouts, tree nodes, groups |
| **Containers** | Windows, popups, contextual menus, menu bars |

Each widget is demonstrated with various configurations and interactions.

Sources: [demo/common/overview.c:167-662]()

### Input Handling

The demos show how to handle user input through Nuklear's input system:

1. Platform events are translated to Nuklear events
2. Input events are processed at the beginning of each frame
3. Widget interaction is automatically handled based on input

This unified input approach allows Nuklear to work consistently across different platforms.

Sources: [src/nuklear_input.c](), [demo/sdl_opengl3/main.c:157-164]()

## Conclusion

Nuklear's demo system provides a comprehensive showcase of the library's capabilities and integration methods. By studying and modifying these examples, you can learn how to:

1. Integrate Nuklear with different rendering backends
2. Create complex user interfaces with various widgets
3. Customize the visual appearance of your application
4. Handle user input consistently across platforms

The examples serve both as a reference implementation and as a starting point for your own applications.

For more information about specific aspects of Nuklear, refer to the other sections of this documentation:

- For UI elements and how to use them, see [Widgets and UI Elements](#4)
- For layout systems, see [Layout System](#4.1)
- For backend integrations, see [Backend Integrations](#6)

---

# Page: Version History and Changes

# Version History and Changes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- example/canvas.c
- example/extended.c
- example/file_browser.c
- example/skinning.c
- nuklear.h
- src/CHANGELOG
- src/nuklear.h

</details>



This page documents the evolution of the Nuklear library through its version history. It provides a chronological record of changes, enhancements, bug fixes, and API modifications that have occurred throughout the development of the library. For information about the specific features and components of Nuklear, please refer to the relevant sections in the [Overview](#1) and [Core Architecture](#3) pages.

## Versioning System

Nuklear follows semantic versioning with a three-component version number format (X.Y.Z):

- **X**: Major version number - incremented for API and library breaking changes
- **Y**: Minor version number - incremented for non-breaking API and library changes
- **Z**: Patch version number - incremented for bug fixes with no direct changes to the API

```mermaid
graph LR
    A["Version: X.Y.Z"] --> B["X: Major Version"]
    A --> C["Y: Minor Version"]
    A --> D["Z: Patch Version"]
    
    B --> B1["Breaking API Changes"]
    C --> C1["Non-breaking Additions/Changes"]
    D --> D1["Bug Fixes"]
```

Sources: [src/CHANGELOG:1-9]()

## Version Timeline

The following diagram illustrates the major version transitions of Nuklear, highlighting significant architectural shifts in the library:

```mermaid
flowchart LR
    A["v1.x.x
    (2016-2017)
    Initial Release"] --> B["v2.x.x
    (2017-2018)
    Window Position & Size API"]
    
    B --> C["v3.x.x
    (2018)
    Color System Changes"]
    
    C --> D["v4.x.x
    (2018-Present)
    Buffer Management
    & Type System"]
    
    style A fill:#f5f5f5
    style B fill:#f5f5f5
    style C fill:#f5f5f5
    style D fill:#f5f5f5
```

Sources: [src/CHANGELOG:85-104](), [src/CHANGELOG:95-107](), [src/CHANGELOG:109-113]()

## Major Version Milestones

### Version 4.x.x (2018-Present)

Version 4 introduced substantial changes to how Nuklear handles buffers and memory management. This major version also introduced improved type handling and significantly enhanced many core components of the library.

#### Key Changes in 4.x

- **Memory Management**: Changed how buffers are cleared and handled, removing automatic buffer clearing in `nk_draw_list_clear` [src/CHANGELOG:86-88]()
- **Boolean Type**: Added `nk_bool` with `NK_INCLUDE_STANDARD_BOOL` flag [src/CHANGELOG:57-58]()
- **Font System**: Improved memory handling for font atlas [src/CHANGELOG:55-56]()
- **9-Slice Scaling**: Added 9-slice scaling support for widget styles [src/CHANGELOG:43-44]()
- **Input Handling**: Added `NK_KEYSTATE_BASED_INPUT` to improve state-based backends [src/CHANGELOG:83-84]()
- **Widget Accessibility**: Added widget disable functionality with `nk_widget_disable_begin()` and `nk_widget_disable_end()` [src/CHANGELOG:18-19]()
- **Font Rendering**: Fixed font baking and merging issues [src/CHANGELOG:44-47]()

### Version 3.x.x (2018)

Version 3 introduced significant changes to the color system and improved many visual elements.

#### Key Changes in 3.x

- **Color System**: Revamped the color picker API, adding conversion between float and byte color representations [src/CHANGELOG:95-100]()
- **Panel Window**: Fixed border drawing and cursor data calculation [src/CHANGELOG:90-92]()
- **Group API**: Added `nk_group_begin_titled` for separated group identifier and title [src/CHANGELOG:93-94]()

### Version 2.x.x (2017)

Version 2 represented a significant API change in how window positioning and sizing works.

#### Key Changes in 2.x

- **Window API**: Changed window positioning and sizing API to require window name and operate outside the window building process [src/CHANGELOG:109-112]()
- **Window Flags**: Added `NK_WINDOW_NO_INPUT` and `NK_WINDOW_NOT_INTERACTIVE` flags [src/CHANGELOG:145-146]()
- **Scrolling**: Added horizontal scrolling support [src/CHANGELOG:149-150]()
- **Window Management**: Fixed issues with window closing behavior [src/CHANGELOG:108-109]()

### Version 1.x.x (2016-2017)

The initial major version of Nuklear established the foundation of the library.

#### Key Changes in 1.x

- **Layout System**: Added various layout improvements including auto layout with minimum row height [src/CHANGELOG:126-132]()
- **Font System**: Simplified font atlas memory management [src/CHANGELOG:345-348]()
- **Widget Features**: Added text wrapping, property editing, file browser, and other UI components [src/CHANGELOG:164-165](), [src/CHANGELOG:142-143]()
- **Window Management**: Added scrollbar hiding, software cursor support, and other window features [src/CHANGELOG:339-343]()

## Component Evolution

The following diagram illustrates how key components of Nuklear have evolved across versions:

```mermaid
graph TD
    subgraph "Core Evolution"
        A1["Window Management"] --> A2["v1.x: Basic Scrolling"]
        A2 --> A3["v2.x: Position API Change"]
        A3 --> A4["v3.x: Panel Improvements"]
        A4 --> A5["v4.x: Enhanced Window Flags"]
        
        B1["Font System"] --> B2["v1.x: Initial Implementation"]
        B2 --> B3["v2.x: Font Improvements"]
        B3 --> B4["v3.x: Font Merging Fixes"]
        B4 --> B5["v4.x: Font Atlas Allocator"]
        
        C1["Input System"] --> C2["v1.x: Basic Input"]
        C2 --> C3["v2.x: Key & Button Improvements"]
        C3 --> C4["v3.x: Mouse & Key Fixes"]
        C4 --> C5["v4.x: State-Based Input"]
    end
```

Sources: [src/CHANGELOG:149-150](), [src/CHANGELOG:109-112](), [src/CHANGELOG:92-93](), [src/CHANGELOG:83-84](), [src/CHANGELOG:345-349](), [src/CHANGELOG:55-56]()

## Release Frequency

The following table summarizes the release pace of Nuklear across years:

| Year | Major Versions | Minor Versions | Patch Versions | Notable Changes |
|------|---------------|----------------|----------------|-----------------|
| 2016 | 1.x           | 1.00 - 1.40    | Multiple       | Initial library establishment |
| 2017 | 1.x → 2.x     | 1.41 - 2.00    | Multiple       | Window API revision |
| 2018 | 2.x → 3.x → 4.x | 2.01 - 4.01    | Multiple       | Color system, buffer management |
| 2019 | 4.x           | 4.01 - 4.04    | Multiple       | Font baking, scrolling API |
| 2020 | 4.x           | 4.04 - 4.06    | Multiple       | Boolean type, combo system |
| 2021 | 4.x           | 4.06 - 4.09    | Multiple       | 9-slice scaling, spacer widget |
| 2022 | 4.x           | 4.09 - 4.10    | Multiple       | Rule widget, window fixes |
| 2023 | 4.x           | 4.10 - 4.12    | Multiple       | Widget alignment, disable API |
| 2024-2025 | 4.x       | 4.12          | Multiple       | Type conversion fixes, scrolling fixes |

Sources: [src/CHANGELOG:10-62]()

## Backward Compatibility Considerations

Nuklear provides guidance on backward compatibility through its changelog when breaking changes occur. Major version changes (e.g., 1.x → 2.x) typically introduce breaking changes to the API. The most significant backward compatibility considerations to be aware of include:

1. **Window API (v2.0.0)**: Changed how window position and size are modified, requiring the window name and function calls to happen outside the window building process [src/CHANGELOG:109-112]()

2. **Color API (v3.0.0)**: Changed the color picker API due to issues with conversion between float and byte color representations [src/CHANGELOG:95-100]()

3. **Buffer Management (v4.0.0)**: Changed how `nk_draw_list_clear` works, no longer clearing provided buffers [src/CHANGELOG:86-88]()

4. **Type System (v4.04.0)**: Added `nk_bool` type, which may impact code that assumed boolean types [src/CHANGELOG:57-58]()

```mermaid
flowchart TD
    A[Code Migration] --> B{Major Version Change?}
    B -->|Yes| C["Check Changelog for Breaking Changes"]
    B -->|No| D["Check for Relevant Bug Fixes"]
    
    C --> E["Update Code to Comply with API Changes"]
    C --> F["Test All UI Functionality"]
    
    D --> G["Apply Relevant Bug Fixes"]
    D --> H["Minimal Testing Required"]
    
    E --> I["Full Regression Testing"]
    G --> I
```

Sources: [src/CHANGELOG:109-112](), [src/CHANGELOG:95-100](), [src/CHANGELOG:86-88](), [src/CHANGELOG:57-58]()

## Fixing Memory Issues

Over time, Nuklear has addressed various memory-related issues:

1. **Memory Leaks**: Fixed memory leaks caused by popups, panels, and repeated closing [src/CHANGELOG:168-169]()

2. **Buffer Management**: Improved handling of command buffers and fixed issues with buffer allocation sizes [src/CHANGELOG:58-59]()

3. **Font System**: Enhanced memory management for font atlas and fixed segmentation faults during font rebaking [src/CHANGELOG:78-80]()

4. **Window Pool**: Moved window/table pool into the header to simplify memory management [src/CHANGELOG:336-338]()

Sources: [src/CHANGELOG:168-169](), [src/CHANGELOG:58-59](), [src/CHANGELOG:78-80](), [src/CHANGELOG:336-338]()

## Common Bug Fixes

Throughout its development, Nuklear has resolved numerous bugs. Some of the most significant categories of fixes include:

1. **Layout Issues**: Fixed row spacing, panel padding, and widget positioning problems [src/CHANGELOG:143-144](), [src/CHANGELOG:312-313]()

2. **Input Handling**: Improved keyboard input, mouse interactions, and event processing [src/CHANGELOG:272-274](), [src/CHANGELOG:141-142]()

3. **Drawing Glitches**: Fixed rendering issues with various widgets and visual elements [src/CHANGELOG:178-179](), [src/CHANGELOG:118-119]()

4. **Window Behavior**: Addressed issues with window closing, minimizing, and focus management [src/CHANGELOG:108-109](), [src/CHANGELOG:165-166]()

5. **Text Editing**: Fixed numerous text input, cursor, and editing bugs [src/CHANGELOG:194-196](), [src/CHANGELOG:151-153]()

Sources: [src/CHANGELOG:143-144](), [src/CHANGELOG:312-313](), [src/CHANGELOG:272-274](), [src/CHANGELOG:141-142](), [src/CHANGELOG:178-179](), [src/CHANGELOG:118-119](), [src/CHANGELOG:108-109](), [src/CHANGELOG:165-166](), [src/CHANGELOG:194-196](), [src/CHANGELOG:151-153]()

## Contributing to Nuklear

When contributing to Nuklear, it's important to understand how version numbers are incremented. The project follows these guidelines:

1. **Major Version (X)**: Incremented for API or library breaking changes that require users to update their code
2. **Minor Version (Y)**: Incremented for non-breaking API additions or changes that maintain backward compatibility
3. **Patch Version (Z)**: Incremented for bug fixes that do not change the API

The changelog in Nuklear is maintained in the `src/CHANGELOG` file with the format:
```
[date] ([x.y.z]) - [description]
- [changes]
```

All contributors should ensure their changes are properly documented in this format.

Sources: [src/CHANGELOG:1-9]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- doc/Doxyfile
- example/stb_image.h
- nuklear.h
- src/CHANGELOG
- src/HEADER.md
- src/Readme.md
- src/nuklear.h
- src/paq.bat
- src/paq.sh

</details>



This page provides a comprehensive reference of the Nuklear immediate mode GUI toolkit's application programming interface (API). It documents all public functions, data structures, enums, and constants that developers can use to integrate and work with Nuklear in their applications. For conceptual explanations and usage examples, please refer to other pages in this wiki such as [Getting Started](#2), [Core Architecture](#3), and [Widgets and UI Elements](#4).

## Overview of the API Structure

Nuklear's API is organized into several functional areas corresponding to different aspects of GUI programming. The library follows an immediate mode paradigm, where the UI is rebuilt every frame, driven by a central context object that manages state.

```mermaid
graph TD
    subgraph "API Components"
        A["Context API"] --> B["Input API"]
        A --> C["Window API"]
        A --> D["Layout API"]
        A --> E["Widget API"]
        A --> F["Drawing API"]
        
        C --> G["Popup API"]
        C --> H["Contextual Menu API"]
        C --> I["Combo Box API"]
        
        E --> J["Basic Widgets"]
        E --> K["Complex Widgets"]
        
        L["Style API"] --- A
        M["Font API"] --- A
    end
```

Sources: [nuklear.h:541-743](), [nuklear.h:452-484]()

## Core Data Types

Nuklear defines several basic types to ensure consistent behavior across different platforms:

| Type | Description | Definition |
|------|-------------|------------|
| `nk_char` | Signed character | `NK_INT8` |
| `nk_uchar` | Unsigned character | `NK_UINT8` |
| `nk_byte` | Unsigned 8-bit value | `NK_UINT8` |
| `nk_short` | Signed 16-bit value | `NK_INT16` |
| `nk_ushort` | Unsigned 16-bit value | `NK_UINT16` |
| `nk_int` | Signed 32-bit value | `NK_INT32` |
| `nk_uint` | Unsigned 32-bit value | `NK_UINT32` |
| `nk_size` | Size type for memory operations | `NK_SIZE_TYPE` |
| `nk_ptr` | Pointer size type | `NK_POINTER_TYPE` |
| `nk_bool` | Boolean type | `NK_BOOL` |
| `nk_hash` | Hash value | `nk_uint` |
| `nk_flags` | Flags value | `nk_uint` |
| `nk_rune` | Unicode rune/codepoint | `nk_uint` |

Sources: [nuklear.h:419-432](), [src/nuklear.h:196-209]()

### Common Data Structures

The API provides several fundamental structures:

```mermaid
classDiagram
    class nk_color {
        +nk_byte r
        +nk_byte g
        +nk_byte b
        +nk_byte a
    }
    
    class nk_colorf {
        +float r
        +float g
        +float b
        +float a
    }
    
    class nk_vec2 {
        +float x
        +float y
    }
    
    class nk_vec2i {
        +short x
        +short y
    }
    
    class nk_rect {
        +float x
        +float y
        +float w
        +float h
    }
    
    class nk_recti {
        +short x
        +short y
        +short w
        +short h
    }
    
    class nk_handle {
        +void* ptr
        +int id
    }
    
    class nk_image {
        +nk_handle handle
        +nk_ushort w
        +nk_ushort h
        +nk_ushort region[4]
    }
```

Sources: [nuklear.h:483-495](), [src/nuklear.h:260-272]()

## Context Management

The `nk_context` is the central structure in Nuklear, containing all state information for the GUI. It must be initialized before use and cleaned up when finished.

### Initialization Functions

| Function | Description |
|----------|-------------|
| `nk_init_default` | Initializes context with standard library allocators |
| `nk_init_fixed` | Initializes context with a fixed-size memory block |
| `nk_init` | Initializes context with custom memory allocators |
| `nk_init_custom` | Initializes context with separate command and memory buffers |
| `nk_clear` | Resets context state for the next frame |
| `nk_free` | Frees all memory allocated by the context |

```mermaid
sequenceDiagram
    participant App as "Application"
    participant NK as "nk_context"
    
    App->>NK: nk_init_xxx()
    activate NK
    Note over NK: Context initialized
    
    loop Each Frame
        App->>NK: nk_input_begin()
        App->>NK: Process input
        App->>NK: nk_input_end()
        
        App->>NK: Define UI (windows, widgets)
        
        App->>NK: Draw UI
        
        App->>NK: nk_clear()
        Note over NK: State reset for next frame
    end
    
    App->>NK: nk_free()
    deactivate NK
    Note over NK: Resources freed
```

Sources: [nuklear.h:580-692](), [src/nuklear.h:357-469]()

## Input Handling

Nuklear requires manual input feeding through its API, allowing integration with any input system.

### Input Functions

| Function | Description |
|----------|-------------|
| `nk_input_begin` | Begins input collection for current frame |
| `nk_input_motion` | Provides current mouse position |
| `nk_input_key` | Reports key state (pressed/released) |
| `nk_input_button` | Reports mouse button state |
| `nk_input_scroll` | Provides scroll values |
| `nk_input_char` | Adds a single ASCII character |
| `nk_input_glyph` | Adds a UTF-8 character |
| `nk_input_unicode` | Adds a Unicode codepoint |
| `nk_input_end` | Ends input collection |

### Key and Button Enums

```mermaid
classDiagram
    class nk_keys {
        <<enumeration>>
        NK_KEY_NONE
        NK_KEY_SHIFT
        NK_KEY_CTRL
        NK_KEY_DEL
        NK_KEY_ENTER
        NK_KEY_TAB
        NK_KEY_BACKSPACE
        NK_KEY_COPY
        NK_KEY_CUT
        NK_KEY_PASTE
        NK_KEY_UP
        NK_KEY_DOWN
        NK_KEY_LEFT
        NK_KEY_RIGHT
        ...more keys...
    }
    
    class nk_buttons {
        <<enumeration>>
        NK_BUTTON_LEFT
        NK_BUTTON_MIDDLE
        NK_BUTTON_RIGHT
        NK_BUTTON_DOUBLE
    }
```

Sources: [nuklear.h:775-818](), [nuklear.h:831-956](), [src/nuklear.h:554-595](), [src/nuklear.h:608-733]()

## Window Management

Windows are the primary containers for widgets in Nuklear.

### Window Functions

| Function | Description |
|----------|-------------|
| `nk_begin` | Begins a new window |
| `nk_begin_titled` | Begins a window with separate title and ID |
| `nk_end` | Ends current window |
| `nk_window_find` | Finds a window by name |
| `nk_window_get_bounds` | Gets window position and size |
| `nk_window_get_position` | Gets window position |
| `nk_window_get_size` | Gets window size |
| `nk_window_get_width` | Gets window width |
| `nk_window_get_height` | Gets window height |
| `nk_window_get_panel` | Gets window internal panel |
| `nk_window_get_content_region` | Gets window's usable space |
| `nk_window_get_content_region_min` | Gets minimum point of content region |
| `nk_window_get_content_region_max` | Gets maximum point of content region |
| `nk_window_get_content_region_size` | Gets size of content region |
| `nk_window_get_canvas` | Gets command buffer for custom drawing |
| `nk_window_get_scroll` | Gets scroll offset of window |
| `nk_window_has_focus` | Checks if window is focused |
| `nk_window_is_collapsed` | Checks if window is collapsed |
| `nk_window_is_closed` | Checks if window is closed |
| `nk_window_is_hidden` | Checks if window is hidden |
| `nk_window_is_active` | Checks if window is currently active |
| `nk_window_is_hovered` | Checks if window is hovered |
| `nk_window_is_any_hovered` | Checks if any window is hovered |
| `nk_item_is_any_active` | Checks if any window or widget is active |

### Window Flags

```mermaid
classDiagram
    class nk_panel_flags {
        <<enumeration>>
        NK_WINDOW_BORDER
        NK_WINDOW_MOVABLE
        NK_WINDOW_SCALABLE
        NK_WINDOW_CLOSABLE
        NK_WINDOW_MINIMIZABLE
        NK_WINDOW_NO_SCROLLBAR
        NK_WINDOW_TITLE
        NK_WINDOW_SCROLL_AUTO_HIDE
        NK_WINDOW_BACKGROUND
        NK_WINDOW_SCALE_LEFT
        NK_WINDOW_NO_INPUT
    }
```

Sources: This section is based on the overall API structure visible in the provided files, especially [nuklear.h]() which contains the window management functions.

## Popup and Contextual Windows

Nuklear provides specialized window types for popups, contextual menus, and combo boxes.

### Popup Functions

| Function | Description |
|----------|-------------|
| `nk_popup_begin` | Begins a popup window |
| `nk_popup_close` | Marks popup as closed |
| `nk_popup_end` | Ends a popup window |
| `nk_popup_get_scroll` | Gets popup scroll position |
| `nk_popup_set_scroll` | Sets popup scroll position |

### Contextual Menu Functions

| Function | Description |
|----------|-------------|
| `nk_contextual_begin` | Begins a contextual menu |
| `nk_contextual_item_text` | Adds a text-only item |
| `nk_contextual_item_label` | Adds a labeled item |
| `nk_contextual_item_image_label` | Adds an image+label item |
| `nk_contextual_item_symbol_label` | Adds a symbol+label item |
| `nk_contextual_item_symbol_text` | Adds a symbol+text item |
| `nk_contextual_close` | Marks contextual menu as closed |
| `nk_contextual_end` | Ends a contextual menu |

### Combo Box Functions

| Function | Description |
|----------|-------------|
| `nk_combo` | Begins a combo box selection |
| `nk_combo_begin_text` | Begins a combo box with text items |
| `nk_combo_begin_label` | Begins a combo box with label items |
| `nk_combo_begin_color` | Begins a combo box with color header |
| `nk_combo_begin_symbol` | Begins a combo box with symbol header |
| `nk_combo_begin_symbol_label` | Begins a combo box with symbol+label |
| `nk_combo_begin_symbol_text` | Begins a combo box with symbol+text |
| `nk_combo_begin_image` | Begins a combo box with image header |
| `nk_combo_begin_image_label` | Begins a combo box with image+label |
| `nk_combo_begin_image_text` | Begins a combo box with image+text |
| `nk_combo_item_label` | Adds a label item to combo |
| `nk_combo_item_text` | Adds a text item to combo |
| `nk_combo_item_image_label` | Adds image+label item to combo |
| `nk_combo_item_image_text` | Adds image+text item to combo |
| `nk_combo_item_symbol_label` | Adds symbol+label item to combo |
| `nk_combo_item_symbol_text` | Adds symbol+text item to combo |
| `nk_combo_close` | Closes the combo box |
| `nk_combo_end` | Ends a combo box |

Sources: This section is based on the overall API structure visible in the provided files, especially [nuklear.h]() which contains the popup, contextual, and combo box functions.

## Layout System

Nuklear uses a row-based layout system to position widgets.

### Layout Functions

| Function | Description |
|----------|-------------|
| `nk_layout_row_dynamic` | Creates a row with dynamically sized items |
| `nk_layout_row_static` | Creates a row with statically sized items |
| `nk_layout_row_begin` | Begins a row with custom item sizing |
| `nk_layout_row_push` | Pushes a widget into the current row |
| `nk_layout_row_end` | Ends a custom row |
| `nk_layout_row` | Creates a row from an array of sizes |
| `nk_layout_row_template_begin` | Begins a template row |
| `nk_layout_row_template_push_dynamic` | Adds a dynamic width column |
| `nk_layout_row_template_push_variable` | Adds a variable width column |
| `nk_layout_row_template_push_static` | Adds a static width column |
| `nk_layout_row_template_end` | Ends a template row |
| `nk_layout_space_begin` | Begins a pixel-perfect layout space |
| `nk_layout_space_push` | Pushes a rectangle into layout space |
| `nk_layout_space_end` | Ends a layout space |
| `nk_layout_space_bounds` | Gets bounds of layout space |
| `nk_layout_space_to_screen` | Converts layout to screen coordinates |
| `nk_layout_space_to_local` | Converts screen to layout coordinates |
| `nk_layout_space_rect_to_screen` | Converts layout rectangle to screen |
| `nk_layout_space_rect_to_local` | Converts screen rectangle to layout |

```mermaid
flowchart TD
    subgraph "Layout Types"
        A["Row-based Layouts"]
        B["Space Layouts"]
        
        A --> A1["Dynamic Row"]
        A --> A2["Static Row"]
        A --> A3["Custom Row"]
        A --> A4["Template Row"]
        
        B --> B1["Pixel-perfect positioning"]
    end
```

Sources: This section is based on the overall API structure visible in the provided files, especially [nuklear.h]() which contains the layout system functions.

## Group and Tree System

Nuklear provides grouping and tree widgets for organizing UI elements.

### Group Functions

| Function | Description |
|----------|-------------|
| `nk_group_begin` | Begins a group with auto-scrollbars |
| `nk_group_begin_titled` | Begins a group with title and ID |
| `nk_group_end` | Ends a group |
| `nk_group_scrolled_offset_begin` | Begins group with external scrolling |
| `nk_group_scrolled_begin` | Begins group with controlled scrolling |
| `nk_group_scrolled_end` | Ends scrollable group |
| `nk_group_get_scroll` | Gets group scroll position |
| `nk_group_set_scroll` | Sets group scroll position |

### Tree Functions

| Function | Description |
|----------|-------------|
| `nk_tree_push_hashed` | Begins a collapsible tree node with hash |
| `nk_tree_image_push_hashed` | Begins a tree with image and hash |
| `nk_tree_pop` | Ends a tree node |
| `nk_tree_state_push` | Begins tree with external state |
| `nk_tree_state_image_push` | Begins image tree with external state |
| `nk_tree_state_pop` | Ends a state tree node |

Sources: This section is based on the overall API structure visible in the provided files, especially [nuklear.h]() which contains the group and tree functions.

## Basic Widgets

Nuklear provides a variety of basic widgets for user interaction.

### Text & Label Widgets

| Function | Description |
|----------|-------------|
| `nk_text` | Adds text with specified alignment |
| `nk_text_colored` | Adds colored text |
| `nk_text_wrap` | Adds word-wrapped text |
| `nk_text_wrap_colored` | Adds colored word-wrapped text |
| `nk_label` | Adds a label with specified alignment |
| `nk_label_colored` | Adds a colored label |
| `nk_label_wrap` | Adds a word-wrapped label |
| `nk_label_colored_wrap` | Adds a colored word-wrapped label |

### Button Widgets

| Function | Description |
|----------|-------------|
| `nk_button_text` | Creates a text button |
| `nk_button_label` | Creates a label button |
| `nk_button_color` | Creates a color button |
| `nk_button_symbol` | Creates a symbol button |
| `nk_button_image` | Creates an image button |
| `nk_button_symbol_label` | Creates a symbol+label button |
| `nk_button_symbol_text` | Creates a symbol+text button |
| `nk_button_image_label` | Creates an image+label button |
| `nk_button_image_text` | Creates an image+text button |

### Toggle & Checkbox Widgets

| Function | Description |
|----------|-------------|
| `nk_checkbox_label` | Creates a checkbox with label |
| `nk_checkbox_text` | Creates a checkbox with text |
| `nk_checkbox_flags_label` | Creates a flags checkbox with label |
| `nk_checkbox_flags_text` | Creates a flags checkbox with text |
| `nk_radio_label` | Creates a radio button with label |
| `nk_radio_text` | Creates a radio button with text |
| `nk_option_label` | Creates an option button with label |
| `nk_option_text` | Creates an option button with text |

Sources: This section is based on the overall API structure visible in the provided files, especially [nuklear.h]() which contains the basic widget functions.

## Advanced Widgets

Nuklear includes several advanced widgets for complex interactions.

### Slider & Progress Widgets

| Function | Description |
|----------|-------------|
| `nk_slider_float` | Creates a float slider |
| `nk_slider_int` | Creates an integer slider |
| `nk_progress` | Creates a progress bar |

### Property Widgets

| Function | Description |
|----------|-------------|
| `nk_property_int` | Creates an integer property |
| `nk_property_float` | Creates a float property |
| `nk_property_double` | Creates a double property |
| `nk_propertyi` | Creates an integer property with format |
| `nk_propertyf` | Creates a float property with format |
| `nk_propertyd` | Creates a double property with format |

### Edit Widgets

| Function | Description |
|----------|-------------|
| `nk_edit_string` | Creates a string editor |
| `nk_edit_string_zero_terminated` | Creates a null-terminated string editor |
| `nk_edit_buffer` | Creates a text editor using nk_text_edit |
| `nk_edit_focus` | Sets focus to specified editor |
| `nk_edit_unfocus` | Removes focus from current editor |

### Selectable & List Widgets

| Function | Description |
|----------|-------------|
| `nk_select_label` | Creates a selectable label |
| `nk_select_text` | Creates a selectable text |
| `nk_select_image_label` | Creates a selectable image+label |
| `nk_select_image_text` | Creates a selectable image+text |
| `nk_select_symbol_label` | Creates a selectable symbol+label |
| `nk_select_symbol_text` | Creates a selectable symbol+text |
| `nk_list_view_begin` | Begins a list view |
| `nk_list_view_end` | Ends a list view |

Sources: This section is based on the overall API structure visible in the provided files, especially [nuklear.h]() which contains the advanced widget functions.

## Complex Widgets

Nuklear provides several complex widgets for specialized purposes.

### Chart Widgets

| Function | Description |
|----------|-------------|
| `nk_chart_begin` | Begins a chart |
| `nk_chart_begin_colored` | Begins a colored chart |
| `nk_chart_add_slot` | Adds a slot to the chart |
| `nk_chart_add_slot_colored` | Adds a colored slot to chart |
| `nk_chart_push` | Pushes a value into the chart |
| `nk_chart_push_slot` | Pushes a value to specified slot |
| `nk_chart_end` | Ends a chart |
| `nk_plot` | Creates a chart from an array |
| `nk_plot_function` | Creates a chart from a function |

### Color Picker Widgets

| Function | Description |
|----------|-------------|
| `nk_color_picker` | Creates a color picker |
| `nk_color_pick` | Creates a color picker with behavior |
| `nk_property_color` | Creates a color property |

### Image Widgets

| Function | Description |
|----------|-------------|
| `nk_image` | Displays an image |
| `nk_image_color` | Displays a colored image |

Sources: This section is based on the overall API structure visible in the provided files, especially [nuklear.h]() which contains the complex widget functions.

## Style System

Nuklear's style system allows for complete customization of the visual appearance.

### Style Structures

```mermaid
classDiagram
    class nk_style {
        +nk_style_text text
        +nk_style_button button
        +nk_style_toggle option
        +nk_style_toggle checkbox
        +nk_style_selectable selectable
        +nk_style_slider slider
        +nk_style_progress progress
        +nk_style_property property
        +nk_style_edit edit
        +nk_style_chart chart
        +nk_style_scrollbar scrollbar
        +nk_style_tab tab
        +nk_style_combo combo
        +nk_style_window window
    }
    
    nk_style --> nk_style_window
    nk_style --> nk_style_button
    nk_style --> nk_style_toggle
    nk_style --> nk_style_selectable
    nk_style --> nk_style_slider
    nk_style --> nk_style_progress
    nk_style --> nk_style_property
    nk_style --> nk_style_edit
    nk_style --> nk_style_chart
```

### Style Functions

| Function | Description |
|----------|-------------|
| `nk_style_default` | Sets style to default theme |
| `nk_style_from_table` | Sets style from color table |
| `nk_style_load_cursor` | Loads cursor style |
| `nk_style_load_all_cursors` | Loads all cursor styles |
| `nk_style_get_color_by_name` | Gets color name as string |
| `nk_style_set_font` | Sets active font |
| `nk_style_set_cursor` | Sets active cursor |
| `nk_style_show_cursor` | Shows cursor |
| `nk_style_hide_cursor` | Hides cursor |
| `nk_style_push_font` | Temporarily changes font |
| `nk_style_push_float` | Temporarily changes float property |
| `nk_style_push_vec2` | Temporarily changes vec2 property |
| `nk_style_push_style_item` | Temporarily changes style item |
| `nk_style_push_flags` | Temporarily changes flags |
| `nk_style_push_color` | Temporarily changes color |
| `nk_style_pop_font` | Reverts temporary font change |
| `nk_style_pop_float` | Reverts temporary float change |
| `nk_style_pop_vec2` | Reverts temporary vec2 change |
| `nk_style_pop_style_item` | Reverts temporary style item change |
| `nk_style_pop_flags` | Reverts temporary flags change |
| `nk_style_pop_color` | Reverts temporary color change |

Sources: This section is based on the overall API structure visible in the provided files, especially [nuklear.h]() which contains the style system functions.

## Drawing System

Nuklear's drawing system generates commands which need to be processed by a rendering backend.

### Command Buffer Functions

| Function | Description |
|----------|-------------|
| `nk_command_buffer_init` | Initializes a command buffer |
| `nk_command_buffer_reset` | Resets a command buffer |
| `nk_command_buffer_clear` | Clears a command buffer |
| `nk_command_buffer_push` | Pushes a command to buffer |
| `nk_command_buffer_draw_text` | Draws text |
| `nk_command_buffer_draw_image` | Draws an image |
| `nk_command_buffer_draw_nine_slice` | Draws a 9-slice image |
| `nk_command_buffer_draw_rect` | Draws a rectangle |
| `nk_command_buffer_draw_rect_filled` | Draws a filled rectangle |
| `nk_command_buffer_draw_rect_multi_color` | Draws a multi-colored rectangle |
| `nk_command_buffer_draw_circle` | Draws a circle |
| `nk_command_buffer_draw_circle_filled` | Draws a filled circle |
| `nk_command_buffer_draw_arc` | Draws an arc |
| `nk_command_buffer_draw_arc_filled` | Draws a filled arc |
| `nk_command_buffer_draw_triangle` | Draws a triangle |
| `nk_command_buffer_draw_triangle_filled` | Draws a filled triangle |
| `nk_command_buffer_draw_polygon` | Draws a polygon |
| `nk_command_buffer_draw_polygon_filled` | Draws a filled polygon |
| `nk_command_buffer_draw_polyline` | Draws a polyline |
| `nk_command_buffer_draw_curve` | Draws a bezier curve |

### Converting to Vertex Buffer

| Function | Description |
|----------|-------------|
| `nk_convert` | Converts command buffer to vertex buffer |
| `nk_draw_begin` | Begins command buffer iteration |
| `nk_draw_end` | Ends command buffer iteration |
| `nk_draw_next` | Gets next command in buffer |

```mermaid
flowchart TD
    A["nk_context"] --> B["Command Buffer"]
    B --> C["Drawing Commands"]
    C --> D["Vertex Buffer"]
    D --> E["Backend Renderer"]
    
    subgraph "Command Types"
        F["nk_command_scissor"]
        G["nk_command_line"]
        H["nk_command_rect"]
        I["nk_command_circle"]
        J["nk_command_triangle"]
        K["nk_command_text"]
        L["nk_command_image"]
    end
    
    C --> F & G & H & I & J & K & L
```

Sources: This section is based on the overall API structure visible in the provided files, especially [nuklear.h]() which contains the drawing system functions.

## Font Handling

Nuklear's font system allows for using custom fonts or the included default font.

### Font Atlas Functions

| Function | Description |
|----------|-------------|
| `nk_font_atlas_init` | Initializes font atlas |
| `nk_font_atlas_init_custom` | Initializes atlas with custom allocator |
| `nk_font_atlas_begin` | Begins building atlas |
| `nk_font_atlas_add` | Adds a font to atlas |
| `nk_font_atlas_add_default` | Adds default font |
| `nk_font_atlas_add_from_memory` | Adds font from memory |
| `nk_font_atlas_add_compressed` | Adds compressed font |
| `nk_font_atlas_add_compressed_base85` | Adds base85 compressed font |
| `nk_font_atlas_bake` | Bakes all fonts into atlas |
| `nk_font_atlas_end` | Ends atlas building |
| `nk_font_atlas_cleanup` | Cleans up atlas resources |
| `nk_font_atlas_clear` | Clears all fonts from atlas |

### Font Configuration

| Function | Description |
|----------|-------------|
| `nk_font_config` | Creates default font config |
| `nk_font_config_set_oversample_v` | Sets vertical oversampling |
| `nk_font_config_set_oversample_h` | Sets horizontal oversampling |
| `nk_font_config_set_pixel_snap` | Enables pixel snapping |
| `nk_font_config_set_size` | Sets font size |
| `nk_font_config_set_fallback_glyph` | Sets fallback glyph |

```mermaid
flowchart TD
    A["nk_font_atlas"] --> B1["Font 1"]
    A --> B2["Font 2"]
    A --> B3["Default Font"]
    
    B1 --> C["Atlas Texture"]
    B2 --> C
    B3 --> C
    
    C --> D["Renderer"]
    
    subgraph "Font Loading Process"
        E["nk_font_atlas_init"]
        E --> F["nk_font_atlas_begin"]
        F --> G["nk_font_atlas_add"]
        G --> H["nk_font_atlas_bake"]
        H --> I["nk_font_atlas_end"]
    end
```

Sources: This section is based on the overall API structure visible in the provided files, especially [nuklear.h]() which contains the font handling functions.

## Memory Management

Nuklear provides several memory management approaches, from automatic allocation using the standard library to fully customized allocation.

### Buffer Functions

| Function | Description |
|----------|-------------|
| `nk_buffer_init` | Initializes buffer with allocator |
| `nk_buffer_init_fixed` | Initializes fixed-size buffer |
| `nk_buffer_info` | Gets buffer information |
| `nk_buffer_clear` | Clears buffer content |
| `nk_buffer_free` | Frees buffer memory |
| `nk_buffer_push` | Pushes data to buffer |
| `nk_buffer_mark` | Marks position in buffer |
| `nk_buffer_reset` | Resets to marked position |
| `nk_buffer_memory` | Gets buffer memory pointer |
| `nk_buffer_memory_const` | Gets const buffer memory pointer |
| `nk_buffer_total` | Gets total allocation size |

### Allocator Functions

| Function | Description |
|----------|-------------|
| `nk_allocator_new` | Creates new allocator |
| `nk_allocator_free` | Frees allocator memory |
| `nk_allocator_get_pool` | Gets allocator's memory pool |
| `nk_allocator_alloc` | Allocates memory from allocator |
| `nk_allocator_realloc` | Reallocates memory from allocator |

Sources: This section is based on the overall API structure visible in the provided files, especially [nuklear.h]() which contains the memory management functions.

## Compilation Flags and Constants

Nuklear offers many compile-time options to customize its behavior.

### Compilation Flags

| Flag | Description |
|------|-------------|
| `NK_PRIVATE` | Makes all functions static |
| `NK_INCLUDE_FIXED_TYPES` | Includes stdint.h for fixed-size types |
| `NK_INCLUDE_DEFAULT_ALLOCATOR` | Includes stdlib.h for memory allocation |
| `NK_INCLUDE_STANDARD_IO` | Includes stdio.h for file operations |
| `NK_INCLUDE_STANDARD_VARARGS` | Includes stdarg.h for varargs functions |
| `NK_INCLUDE_STANDARD_BOOL` | Includes stdbool.h for boolean type |
| `NK_INCLUDE_VERTEX_BUFFER_OUTPUT` | Adds vertex buffer output support |
| `NK_INCLUDE_FONT_BAKING` | Adds font baking support |
| `NK_INCLUDE_DEFAULT_FONT` | Includes default font (ProggyClean.ttf) |
| `NK_INCLUDE_COMMAND_USERDATA` | Adds userdata pointer to commands |
| `NK_BUTTON_TRIGGER_ON_RELEASE` | Triggers buttons on release instead of press |
| `NK_ZERO_COMMAND_MEMORY` | Zeros command memory for equality checking |
| `NK_UINT_DRAW_INDEX` | Uses 32-bit indices instead of 16-bit |
| `NK_KEYSTATE_BASED_INPUT` | Uses key state instead of events |

### Constants

| Constant | Description |
|----------|-------------|
| `NK_BUFFER_DEFAULT_INITIAL_SIZE` | Default initial buffer size |
| `NK_MAX_NUMBER_BUFFER` | Maximum number conversion buffer size |
| `NK_INPUT_MAX` | Maximum text input bytes per frame |
| `NK_SCROLLBAR_HIDING_TIMEOUT` | Time before auto-hiding scrollbars |

Sources: [nuklear.h:96-131](), [nuklear.h:133-144]()

## Conclusion

This API Reference provides a comprehensive overview of the Nuklear immediate mode GUI toolkit's public interface. For more detailed usage examples and conceptual explanations, please refer to other pages in this wiki, particularly [Getting Started](#2) and [Widgets and UI Elements](#4).

Remember that Nuklear follows an immediate mode design pattern where the entire UI is defined every frame, which differs from traditional retained mode GUI libraries. This approach offers simplicity and flexibility but requires understanding the core concepts of immediate mode GUI programming.

Sources: [nuklear.h](), [src/nuklear.h]()