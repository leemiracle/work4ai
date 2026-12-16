<!-- source: DeepWiki mcp.deepwiki.com · repo Immediate-Mode-UI/Nuklear · page 1 Overview · fetched 2026-11-12 -->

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

