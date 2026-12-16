<!-- source: DeepWiki mcp.deepwiki.com · repo Immediate-Mode-UI/Nuklear · page 4 Widgets and UI Elements · fetched 2026-11-12 -->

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

