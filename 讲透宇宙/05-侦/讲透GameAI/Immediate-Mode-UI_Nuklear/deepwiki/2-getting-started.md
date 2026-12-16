<!-- source: DeepWiki mcp.deepwiki.com · repo Immediate-Mode-UI/Nuklear · page 2 Getting Started · fetched 2026-11-12 -->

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

