<!-- source: DeepWiki mcp.deepwiki.com · repo Immediate-Mode-UI/Nuklear · page 10 API Reference · fetched 2026-11-12 -->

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