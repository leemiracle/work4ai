<!-- source: DeepWiki mcp.deepwiki.com · repo Immediate-Mode-UI/Nuklear · page 3 Core Architecture · fetched 2026-11-12 -->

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

