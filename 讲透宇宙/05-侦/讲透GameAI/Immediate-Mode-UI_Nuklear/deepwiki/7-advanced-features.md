<!-- source: DeepWiki mcp.deepwiki.com · repo Immediate-Mode-UI/Nuklear · page 7 Advanced Features · fetched 2026-11-12 -->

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

