<!-- source: DeepWiki mcp.deepwiki.com · repo libgdx/libgdx · page 4 Scene2D Framework · fetched 2026-11-12 -->

# Scene2D Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/actions/Actions.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Cell.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Container.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/HorizontalGroup.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Table.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Value.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/VerticalGroup.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Widget.java
- gdx/src/com/badlogic/gdx/scenes/scene2d/ui/WidgetGroup.java
- gdx/src/com/badlogic/gdx/utils/PoolManager.java
- gdx/src/com/badlogic/gdx/utils/Pools.java
- tests/gdx-tests/src/com/badlogic/gdx/tests/GroupTest.java

</details>



Scene2D is a 2D scene graph framework for building user interfaces and 2D scenes in LibGDX. It provides a hierarchical structure of actors, input event handling, and a comprehensive set of UI widgets for building game interfaces.

## Overview

The Scene2D framework is designed around the concept of a stage containing actors in a hierarchical structure. It supports:

- Hierarchical scene organization
- Event handling through an event propagation system
- Layout management through specialized containers
- Rich set of UI widgets (buttons, labels, text fields, etc.)
- Skinning system for customized visual appearance

```mermaid
graph TD
    A["Scene2D Framework"] --> B["Stage"]
    A --> C["Actors"]
    A --> D["Event System"]
    A --> E["UI Widgets"]
    
    B --> B1["Viewport Management"]
    B --> B2["Input Processing"]
    B --> B3["Rendering"]
    
    C --> C1["Actor"]
    C --> C2["Group"]
    C --> C3["Widget"]
    
    D --> D1["Listeners"]
    D --> D2["Event Propagation"]
    
    E --> E1["Button"]
    E --> E2["TextField"]
    E --> E3["Label"]
    E --> E4["Table"]
    E --> E5["ScrollPane"]
    E --> E6["Window"]
    E --> E7["List/SelectBox"]
```

Sources: 
- [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:51-65]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:41-58]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Table.java:38-47]()

## Core Components

### Stage

The `Stage` is the root container for all actors and manages rendering and input processing. It maintains a hierarchical structure of actors and distributes input events to them. A `Stage` can be initialized with a `Viewport` and a `Batch` [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:108-122](). If no `Batch` is provided, it defaults to `SpriteBatch` [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:92-95]().

Key responsibilities:
- Managing viewport and coordinate systems [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:53-54]()
- Handling input events (touch, keyboard, etc.) [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:56-58]()
- Rendering actors with proper transformations [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:131-133]()
- Managing focus for keyboard and scroll events [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:81-81]()

```java
// Creating a stage with default viewport
Stage stage = new Stage(); // Uses ScalingViewport and SpriteBatch [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:92-95]()

// Creating a stage with a custom viewport
Stage stage = new Stage(new ScalingViewport(Scaling.stretch, Gdx.graphics.getWidth(), Gdx.graphics.getHeight(), new OrthographicCamera())); // Uses SpriteBatch [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:100-103]()

// Setting the stage as the input processor
Gdx.input.setInputProcessor(stage);
```

For details, see [Stage and Actors](#4.1).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java:66-896]()

### Actor

`Actor` is the base class for all elements in a Scene2D hierarchy. It provides:
- Position, size, scale, rotation properties [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:79-83]()
- Drawing and event handling capabilities [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:96-167]()
- Parent-child relationships through the `parent` field [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:71]()

Every UI element in Scene2D extends from `Actor`.

```mermaid
classDiagram
    Actor <|-- Group
    Group <|-- WidgetGroup
    WidgetGroup <|-- Table
    WidgetGroup <|-- Container
    WidgetGroup <|-- HorizontalGroup
    WidgetGroup <|-- VerticalGroup
    Actor <|-- Widget
    Widget <|-- Button
    Widget <|-- Label
    Widget <|-- TextField
    Button <|-- TextButton
    Button <|-- ImageButton
    
    class Actor {
        +float x, y
        +float width, height
        +float scaleX, scaleY
        +float rotation
        +Color color
        +draw(Batch, float)
        +act(float)
        +hit(float, float, boolean)
        +fire(Event)
    }
    
    class Group {
        +children: SnapshotArray<Actor>
        +addActor(Actor)
        +removeActor(Actor)
    }

    class WidgetGroup {
        +layout()
        +invalidate()
        +invalidateHierarchy()
    }
```

For details, see [Stage and Actors](#4.1).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:59-591]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/Group.java:36-442]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/WidgetGroup.java:36-170]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Table.java:48-512]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Container.java:20-53]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/HorizontalGroup.java:40-52]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/VerticalGroup.java:40-52]()

## Event System

Scene2D has a comprehensive event handling system that allows actors to respond to user input. Events propagate through the actor hierarchy in two phases:

1.  **Capture Phase**: Events travel from the root down to the target actor, notifying `captureListeners` [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:151-155]().
2.  **Bubble Phase**: Events travel from the target actor back up to the root, notifying regular `listeners` if `event.getBubbles()` is true [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:157-161]().

```mermaid
sequenceDiagram
    participant User
    participant Stage
    participant Parent as "Parent Actor (Group)"
    participant Child as "Child Actor (Target)"
    
    User->>Stage: touchDown(x, y, pointer, button)
    Stage->>Stage: Find target actor at (x,y) using hit()
    Stage->>Parent: Event.setTarget(Child)
    Parent->>Parent: Notify captureListeners
    Parent->>Child: Event.setTarget(Child)
    Child->>Child: Notify captureListeners
    Note over Child: Target actor processes event
    Child->>Child: Notify regular listeners
    Child->>Parent: Event.setTarget(Child) (if event.bubbles)
    Parent->>Parent: Notify regular listeners (if event.bubbles)
    Parent->>Stage: Event.setTarget(Child) (if event.bubbles)
```

Key event listeners:
- `InputListener`: Base listener for input events.
- `ClickListener`: Detects clicks, over states, etc. [gdx/src/com/badlogic/gdx/scenes/scene2d/utils/ClickListener.java]()
- `ActorGestureListener`: Detects gestures like tap, longPress, fling, etc. [gdx/src/com/badlogic/gdx/scenes/scene2d/utils/ActorGestureListener.java]()

For details, see [Stage and Actors](#4.1).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java:126-167]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/utils/ClickListener.java]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/utils/ActorGestureListener.java]()

## UI Widgets

Scene2D provides a comprehensive set of UI widgets for creating interfaces. Each widget has a corresponding style class that defines its visual appearance.

### Core Widgets

#### Label

A text display widget that can display wrapped or clipped text.

```java
// Creating a label
Label label = new Label("Hello, World!", skin);

// Setting alignment
label.setAlignment(Align.center);

// Enabling word wrap
label.setWrap(true);
```

For details, see [UI Components](#4.2).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Label.java:33-307]()

#### Button

A clickable widget with pressed, unpressed, and checked states.

```java
// Creating a button
Button button = new Button(skin);

// Adding a click listener
button.addListener(new ClickListener() {
    @Override
    public void clicked(InputEvent event, float x, float y) {
        // Handle click
    }
});
```

For details, see [UI Components](#4.2).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Button.java:44-227]()

#### TextField

A single-line text input field with copy/paste and cursor navigation.

```java
// Creating a text field
TextField textField = new TextField("", skin);

// Setting placeholder text
textField.setMessageText("Enter text...");

// Adding a listener for text changes
textField.setTextFieldListener((textField, c) -> {
    // Handle text changes
});
```

For details, see [UI Components](#4.2).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/TextField.java:65-1105]()

#### ScrollPane

A scrollable container for actors that exceed its bounds.

```java
// Creating a scroll pane with a large content actor
Table content = new Table();
// Add many elements to content...
ScrollPane scrollPane = new ScrollPane(content, skin);

// Configure scrolling behavior
scrollPane.setScrollingDisabled(true, false); // Disable horizontal scrolling
scrollPane.setFadeScrollBars(false); // Always show scrollbars
```

For details, see [Advanced UI Components](#4.3).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/ScrollPane.java:48-859]()

#### SelectBox

A dropdown list for selecting one of multiple values.

```java
// Creating a select box
SelectBox<String> selectBox = new SelectBox<>(skin);
selectBox.setItems("Option 1", "Option 2", "Option 3");

// Adding a selection change listener
selectBox.addListener(new ChangeListener() {
    @Override
    public void changed(ChangeEvent event, Actor actor) {
        String selected = selectBox.getSelected();
        // Handle selection
    }
});
```

For details, see [UI Components](#4.2).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/SelectBox.java:56-400]()

## Layout System

Scene2D provides a powerful layout system for organizing UI elements, primarily through the `Table` widget, which implements a rows and columns based layout similar to HTML tables.

### Table

`Table` is the most versatile layout container in Scene2D. It arranges actors in rows and columns, similar to HTML tables or CSS flexbox [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Table.java:38-47]().

```java
// Creating a table
Table table = new Table();
table.setFillParent(true); // Make table fill the stage

// Adding components with various constraints
table.add(new Label("Name:", skin)).right().padRight(10);
table.add(new TextField("", skin)).width(150).row();

table.add(new Label("Address:", skin)).right().padRight(10);
table.add(new TextField("", skin)).width(150).row();

// Adding a button that spans both columns
table.add(new TextButton("Submit", skin)).colspan(2).center();
```

Key `Table` features:
- Automatic row and column sizing [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Table.java:69-72]()
- Cell-based constraints (padding, alignment, expansion) [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Cell.java:23-32]()
- Spanning multiple columns or rows using `colspan` [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Cell.java:31]()
- Nested tables for complex layouts

```mermaid
graph TD
    A["Table Layout System"] --> B["Rows & Columns"]
    A --> C["Cell Properties"]
    A --> D["Nesting Support"]
    
    B --> B1["Automatic sizing"]
    B --> B2["Manual sizing"]
    
    C --> C1["minWidth/prefWidth/maxWidth"]
    C --> C2["minHeight/prefHeight/maxHeight"]
    C --> C3["spaceTop/spaceLeft/spaceBottom/spaceRight"]
    C --> C4["padTop/padLeft/padBottom/padRight"]
    C --> C5["fillX/fillY"]
    C --> C6["align"]
    C --> C7["expandX/expandY"]
    C --> C8["colspan"]
    
    D --> D1["Nested Tables"]
    D --> D2["Complex Layouts"]
```

For details, see [Advanced UI Components](#4.3).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Table.java:48-512]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Cell.java:14-43]()

### Other Layout Containers

#### Container

A simple layout that contains a single widget with various positioning options [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Container.java:17-18]().

```java
// Creating a container with a label
Container<Label> container = new Container<>(new Label("Centered", skin));
container.center(); // Center the content
container.fill(); // Make content fill the container
```

For details, see [Advanced UI Components](#4.3).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Container.java:20-53]()

#### HorizontalGroup and VerticalGroup

Simple layout containers that arrange children in horizontal or vertical orientations, respectively [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/HorizontalGroup.java:28-30](), [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/VerticalGroup.java:28-30]().

```java
// Creating a horizontal group
HorizontalGroup hGroup = new HorizontalGroup();
hGroup.space(10); // Space between components
hGroup.addActor(new TextButton("Button 1", skin));
hGroup.addActor(new TextButton("Button 2", skin));
hGroup.addActor(new TextButton("Button 3", skin));
```

For details, see [Advanced UI Components](#4.3).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/HorizontalGroup.java]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/VerticalGroup.java]()

## Styling and Skinning

Scene2D uses a skin system for styling UI components. A `Skin` holds resources like textures, fonts, colors, and style definitions.

```mermaid
graph TD
    A["Skin System"] --> B["Resources"]
    A --> C["Styles"]
    A --> D["Resource Loading"]
    
    B --> B1["Textures/Regions"]
    B --> B2["BitmapFonts"]
    B --> B3["Colors"]
    B --> B4["Drawables"]
    
    C --> C1["TextButtonStyle"]
    C --> C2["LabelStyle"]
    C3["TextFieldStyle"]
    C4["WindowStyle"]
    
    D --> D1["JSON Loading"]
    D --> D2["Atlas Integration"]
```

Each widget has a corresponding style class that defines its visual appearance:

| Widget | Style Class | Key Properties |
|--------|-------------|----------------|
| Label | `LabelStyle` | `font`, `fontColor`, `background` |
| Button | `ButtonStyle` | `up`, `down`, `checked`, `disabled` drawables |
| TextField | `TextFieldStyle` | `font`, `fontColor`, `background`, `cursor`, `selection` |
| Window | `WindowStyle` | `titleFont`, `titleFontColor`, `background` |
| ScrollPane | `ScrollPaneStyle` | `background`, `scrollBars`, `knobs` |

For details, see [UI Components](#4.2).

Sources:
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/TextField.java:1105-1130]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/ui/Button.java:231-271]()

## Putting It All Together

Here's how the Scene2D components are typically integrated in a game:

```mermaid
graph TD
    A["Game Screen"] --> B["Stage"]
    B --> C["Root Table"]
    C --> D["UI Elements"]
    
    D --> D1["Window"]
    D --> D2["Buttons"]
    D --> D3["Labels"]
    
    D1 --> E1["Window Content"]
    E1 --> F1["ScrollPane"]
    F1 --> G1["Content Table"]
    
    A -- "1. Input" --> H["Input Processing"]
    H -- "2. Pass to" --> B
    B -- "3. Handle Events" --> D
    
    A -- "4. Update" --> I["Update Logic"]
    I -- "5. stage.act(delta)" --> B
    
    A -- "6. Render" --> J["Rendering"]
    J -- "7. stage.draw()" --> B
```

## Basic Usage Example

Here's a typical integration of Scene2D in a LibGDX screen:

```java
public class GameScreen implements Screen {
    private Stage stage;
    private Skin skin;
    
    @Override
    public void show() {
        // Create stage with viewport
        stage = new Stage(new FitViewport(800, 480));
        
        // Set stage as input processor
        Gdx.input.setInputProcessor(stage);
        
        // Load skin
        skin = new Skin(Gdx.files.internal("uiskin.json"));
        
        // Create root table
        Table root = new Table();
        root.setFillParent(true);
        stage.addActor(root);
        
        // Add UI elements
        Label titleLabel = new Label("Game Title", skin, "title");
        root.add(titleLabel).pad(20).row();
        
        TextButton playButton = new TextButton("Play", skin);
        playButton.addListener(new ClickListener() {
            @Override
            public void clicked(InputEvent event, float x, float y) {
                // Handle play button click
            }
        });
        root.add(playButton).pad(10).row();
        
        TextButton optionsButton = new TextButton("Options", skin);
        root.add(optionsButton).pad(10).row();
        
        TextButton exitButton = new TextButton("Exit", skin);
        root.add(exitButton).pad(10);
    }
    
    @Override
    public void render(float delta) {
        // Clear screen
        Gdx.gl.glClearColor(0.2f, 0.2f, 0.2f, 1);
        Gdx.gl.glClear(GL20.GL_COLOR_BUFFER_BIT);
        
        // Update stage
        stage.act(delta);
        
        // Draw stage
        stage.draw();
    }
    
    @Override
    public void resize(int width, int height) {
        // Update viewport
        stage.getViewport().update(width, height, true);
    }
    
    @Override
    public void dispose() {
        // Dispose resources
        stage.dispose();
        skin.dispose();
    }
    
    // Other Screen methods...
}
```

## Summary

The Scene2D framework provides a comprehensive solution for building UIs in LibGDX applications:

1.  **Hierarchical Actor System**: Organize UI elements in a parent-child hierarchy.
2.  **Event Handling**: Robust event system with capture and bubble phases.
3.  **Layout Management**: Flexible layout options, especially with `Table`.
4.  **Styling System**: Customize appearance with skins and style classes.
5.  **Rich Widget Set**: Buttons, labels, text fields, lists, and more.

For detailed information on specific topics, refer to the child pages:
- [Stage and Actors](#4.1)
- [UI Components](#4.2)
- [Advanced UI Components](#4.3)

Sources:
- [tests/gdx-tests/src/com/badlogic/gdx/tests/GroupTest.java]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/Stage.java]()
- [gdx/src/com/badlogic/gdx/scenes/scene2d/Actor.java]()

---

