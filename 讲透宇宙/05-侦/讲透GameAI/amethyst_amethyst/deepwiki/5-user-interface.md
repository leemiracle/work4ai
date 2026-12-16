<!-- source: DeepWiki mcp.deepwiki.com · repo amethyst/amethyst · page 5 User Interface · fetched 2026-11-12 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- amethyst_ui/src/action_components.rs
- amethyst_ui/src/bundle.rs
- amethyst_ui/src/button/actions.rs
- amethyst_ui/src/button/builder.rs
- amethyst_ui/src/button/mod.rs
- amethyst_ui/src/button/retrigger.rs
- amethyst_ui/src/image.rs
- amethyst_ui/src/label.rs
- amethyst_ui/src/layout.rs
- amethyst_ui/src/lib.rs
- amethyst_ui/src/pass.rs
- amethyst_ui/src/text.rs
- amethyst_ui/src/transform.rs
- examples/ui/main.rs

</details>



This page documents the user interface system of the Amethyst engine, which provides components and systems for creating in-game user interfaces. The UI system enables developers to create, position, and interact with UI elements such as buttons, labels, and text fields. For information about input handling, see [Input and Controls](#6).

## Core Architecture

The UI system in Amethyst follows a component-based design that integrates with the Entity Component System (ECS). UI elements are composed of entities with various UI-specific components that determine their appearance, position, and behavior.

```mermaid
graph TD
    A["UiBundle"] --> B["UI Components"]
    A --> C["UI Systems"]
    
    B --> D["UiTransform"]
    B --> E["UiText"]
    B --> F["UiImage"]
    B --> G["Interactable"]
    
    C --> I["UiTransformSystem"]
    C --> J["UiMouseSystem"]
    C --> K["UiButtonSystem"]
    C --> L["TextEditingSystem"]
    
    M["RenderUi"] --> N["DrawUi"]
    
    O["UI Events"] --> P["EventChannel<UiEvent>"]
    P --> J
    P --> K
```

Sources:
- [amethyst_ui/src/lib.rs:1-71]()
- [amethyst_ui/src/bundle.rs:1-162]()
- [amethyst_ui/src/pass.rs:50-95]()

## UI Components

### UiTransform

The `UiTransform` component is the foundation of UI element positioning and sizing. It defines where and how a UI element appears on the screen.

```mermaid
classDiagram
    class UiTransform {
        +String id
        +Anchor anchor
        +Anchor pivot
        +Stretch stretch
        +float local_x
        +float local_y
        +float local_z
        +float width
        +float height
        +float pixel_x
        +float pixel_y
        +float global_z
        +float pixel_width
        +float pixel_height
        +ScaleMode scale_mode
        +bool opaque
        +bool transparent_target
        +position_inside()
    }
```

Key features of UiTransform:
- **Positioning**: Local coordinates (local_x, local_y) and global coordinates (pixel_x, pixel_y)
- **Sizing**: Width and height in pixels or percentage
- **Layering**: Z-order for determining which elements appear on top
- **Anchoring**: Positioning relative to parent or screen edges

Sources:
- [amethyst_ui/src/transform.rs:27-188]()
- [amethyst_ui/src/layout.rs:18-27]()

### UiText

The `UiText` component enables text rendering in the UI system.

```mermaid
classDiagram
    class UiText {
        +String text
        +float font_size
        +Array[4] color
        +Option~Handle~FontAsset~~ font
        +bool password
        +LineMode line_mode
        +Anchor align
        +Vector~CachedGlyph~ cached_glyphs
    }
    
    class LineMode {
        Single
        Wrap
    }
    
    UiText --> LineMode
```

Sources:
- [amethyst_ui/src/text.rs:33-101]()

### UiImage

The `UiImage` component is used to display images in the UI.

```mermaid
classDiagram
    class UiImage {
        <<enumeration>>
        Texture(Handle~Texture~)
        PartialTexture
        Sprite(SpriteRender)
        NineSlice
        SolidColor([f32;4])
    }
```

Sources:
- [amethyst_ui/src/image.rs:5-70]()

## UI Layout System

The UI layout system calculates the position and size of UI elements based on their parent-child relationships, anchors, and stretching behavior.

### Anchors and Pivots

Anchors define where a UI element is positioned relative to its parent, while pivots define the reference point on the element itself.

```mermaid
graph TD
    A["Anchor"] --> TL["TopLeft"]
    A --> TM["TopMiddle"]
    A --> TR["TopRight"]
    A --> ML["MiddleLeft"]
    A --> M["Middle (default)"]
    A --> MR["MiddleRight"]
    A --> BL["BottomLeft"]
    A --> BM["BottomMiddle"]
    A --> BR["BottomRight"]
```

Sources:
- [amethyst_ui/src/layout.rs:28-93]()

### Stretching

The `Stretch` enum controls how UI elements resize to fill their parent container.

```mermaid
graph TD
    S["Stretch"] --> NS["NoStretch (default)"]
    S --> X["X (horizontal stretch)"]
    S --> Y["Y (vertical stretch)"]
    S --> XY["XY (both directions)"]
```

Sources:
- [amethyst_ui/src/layout.rs:95-121]()

### UiTransformSystem

The `UiTransformSystem` is responsible for calculating the global positions and sizes of UI elements based on their local transformations, parent-child relationships, and screen dimensions.

```mermaid
flowchart TD
    A["Screen dimensions change<br>or UiTransform modified"] --> B["UiTransformSystem"]
    B --> C["Process root elements"]
    B --> D["Process elements with parents"]
    C --> E["Calculate global position<br>based on screen size"]
    D --> F["Calculate global position<br>based on parent"]
    F --> G["Apply stretching if needed"]
    E --> H["Final global positions<br>and sizes"]
    G --> H
```

Sources:
- [amethyst_ui/src/layout.rs:125-339]()
- [amethyst_ui/src/layout.rs:341-398]()

## UI Interaction

The UI system includes components and systems for handling user interactions with UI elements.

### UI Events

UI interaction is event-based, with events being generated when users interact with UI elements.

```mermaid
flowchart TD
    A["Input Events<br>(mouse, keyboard)"] --> B["UiMouseSystem"]
    B --> C["EventChannel<UiEvent>"]
    C --> D["UiEventType"]
    D --> E["ClickStart"]
    D --> F["ClickStop"]
    D --> G["HoverStart"]
    D --> H["HoverStop"]
```

Sources:
- [amethyst_ui/src/bundle.rs:99-102]()
- [examples/ui/main.rs:75-81]()

### Text Editing

The UI system supports text editing for creating input fields.

```mermaid
classDiagram
    class TextEditing {
        +isize cursor_position
        +usize max_length
        +isize highlight_vector
        +Array[4] selected_text_color
        +Array[4] selected_background_color
        +bool use_block_cursor
        +float cursor_blink_timer
    }
    
    class TextEditingMouseSystem {
        +process_input_events()
        +update_cursor_position()
        +handle_text_selection()
    }
    
    TextEditingMouseSystem --> TextEditing
```

Sources:
- [amethyst_ui/src/text.rs:104-148]()
- [amethyst_ui/src/text.rs:152-286]()

## UI Widgets

Amethyst provides several built-in UI widgets that can be easily created and customized.

### UiButton

Buttons are interactive UI elements that respond to user clicks.

```mermaid
classDiagram
    class UiButton {
        +Entity text_entity
        +Entity image_entity
    }
    
    class UiButtonBuilder {
        +with_text()
        +with_position()
        +with_size()
        +with_anchor()
        +with_image()
        +with_hover_image()
        +with_press_image()
        +build_from_world()
    }
    
    UiButtonBuilder ..> UiButton : creates
```

Sources:
- [amethyst_ui/src/button/mod.rs:25-41]()
- [amethyst_ui/src/button/builder.rs:32-449]()

### UiLabel

Labels are non-interactive UI elements that display text.

```mermaid
classDiagram
    class UiLabel {
        +Entity text_entity
    }
    
    class UiLabelBuilder {
        +with_text()
        +with_position()
        +with_size()
        +with_anchor()
        +with_font()
        +build_from_world_and_resources()
    }
    
    UiLabelBuilder ..> UiLabel : creates
```

Sources:
- [amethyst_ui/src/label.rs:26-36]()
- [amethyst_ui/src/label.rs:46-263]()

## UI Rendering

UI rendering is handled by the `RenderUi` plugin and `DrawUi` render group.

```mermaid
flowchart TD
    A["RenderingBundle"] --> B["RenderUi plugin"]
    B --> C["DrawUi render group"]
    C --> D["Prepare UI elements"]
    D --> E["Sort by Z-order"]
    E --> F["Create vertex/uniform data"]
    F --> G["Batch render commands"]
    G --> H["Draw UI elements"]
```

The rendering process:
1. The `RenderUi` plugin registers the `DrawUi` render group
2. UI elements are collected and sorted by Z-order
3. Vertex and uniform data are prepared
4. UI elements are rendered as textured quads

Sources:
- [amethyst_ui/src/pass.rs:50-95]()
- [amethyst_ui/src/pass.rs:138-492]()
- [amethyst_ui/src/pass.rs:494-540]()

## Usage Examples

### Creating a Button

Here's an example of creating a UI button:

```mermaid
flowchart LR
    A["UiButtonBuilder"] --> B["Set properties<br>(position, size, text)"]
    B --> C["Add interaction<br>(hover/click effects)"]
    C --> D["build_from_world()"]
    D --> E["UiButton Entity"]
```

Example usage from the example file:

```
let (button_id, _) = UiButtonBuilder::<(), u32>::new("Button Text")
    .with_font_size(32.0)
    .with_position(0.0, -256.0)
    .with_size(384.0, 64.0)
    .with_anchor(Anchor::TopMiddle)
    .with_image(UiImage::SolidColor([0.8, 0.6, 0.3, 1.0]))
    .with_hover_image(UiImage::SolidColor([0.1, 0.1, 0.1, 0.5]))
    .build_from_world(&world);
```

Sources:
- [examples/ui/main.rs:44-53]()
- [amethyst_ui/src/button/builder.rs:98-257]()

### Loading UI from a File

UI can also be loaded from a RON (Rusty Object Notation) file:

```
world.exec(|mut creator: UiCreator<'_>| {
    creator.create("ui/example.ron", ());
});
```

Sources:
- [examples/ui/main.rs:61-63]()

### Handling UI Events

UI events can be handled through the `StateEvent::Ui` event or by creating a custom system:

```mermaid
flowchart LR
    A["EventChannel<UiEvent>"] --> B["UiEventHandlerSystem"]
    B --> C["Process events<br>(clicks, hovers)"]
    C --> D["Update game state"]
```

Sources:
- [examples/ui/main.rs:169-189]()

## Integration with ECS

The UI system integrates with Amethyst's ECS through the `UiBundle`, which registers all necessary UI components and systems.

```mermaid
flowchart TD
    A["GameData Builder"] --> B["add_bundle(UiBundle::new())"]
    B --> C["Register UI Components"]
    B --> D["Register UI Systems"]
    D --> E["UiTransformSystem"]
    D --> F["UiMouseSystem"]
    D --> G["UiButtonSystem"]
    D --> H["TextEditingSystem"]
    D --> I["Other UI Systems"]
```

Sources:
- [examples/ui/main.rs:147]()
- [amethyst_ui/src/bundle.rs:42-122]()

In the example, the UI systems are added to the game data:

```
.add_bundle(UiBundle::new())?
```

To render UI elements, the `RenderUi` plugin is added to the rendering bundle:

```
.with_plugin(RenderUi::default())
```

Sources:
- [examples/ui/main.rs:147-158]()

---

