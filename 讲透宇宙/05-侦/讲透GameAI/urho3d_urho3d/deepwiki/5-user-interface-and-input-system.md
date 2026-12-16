<!-- source: DeepWiki mcp.deepwiki.com · repo urho3d/urho3d · page 5 User Interface and Input System · fetched 2026-11-12 -->

# User Interface and Input System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Samples/48_Hello3DUI/CMakeLists.txt
- Source/Samples/48_Hello3DUI/Hello3DUI.cpp
- Source/Samples/48_Hello3DUI/Hello3DUI.h
- Source/Urho3D/AngelScript/SceneAPI.cpp
- Source/Urho3D/Core/Attribute.h
- Source/Urho3D/Graphics/ParticleEffect.cpp
- Source/Urho3D/Graphics/ParticleEffect.h
- Source/Urho3D/Input/Input.cpp
- Source/Urho3D/Input/Input.h
- Source/Urho3D/Input/InputEvents.h
- Source/Urho3D/Scene/SceneEvents.h
- Source/Urho3D/UI/ProgressBar.cpp
- Source/Urho3D/UI/ProgressBar.h
- Source/Urho3D/UI/UI.cpp
- Source/Urho3D/UI/UI.h
- Source/Urho3D/UI/UIComponent.cpp
- Source/Urho3D/UI/UIComponent.h
- Source/Urho3D/UI/UIEvents.h
- Source/Urho3D/Urho2D/ParticleEffect2D.cpp
- bin/Data/EditorStrings.json
- bin/Data/Particle/Burst.xml
- bin/Data/Scripts/48_Hello3DUI.as
- bin/Data/Scripts/Editor.as
- bin/Data/Scripts/Editor/AttributeEditor.as
- bin/Data/Scripts/Editor/EditorActions.as
- bin/Data/Scripts/Editor/EditorColorWheel.as
- bin/Data/Scripts/Editor/EditorCubeCapture.as
- bin/Data/Scripts/Editor/EditorEventsHandlers.as
- bin/Data/Scripts/Editor/EditorHierarchyWindow.as
- bin/Data/Scripts/Editor/EditorInspectorWindow.as
- bin/Data/Scripts/Editor/EditorLayers.as
- bin/Data/Scripts/Editor/EditorParticleEffect.as
- bin/Data/Scripts/Editor/EditorPreferences.as
- bin/Data/Scripts/Editor/EditorResourceBrowser.as
- bin/Data/Scripts/Editor/EditorScene.as
- bin/Data/Scripts/Editor/EditorSettings.as
- bin/Data/Scripts/Editor/EditorSpawn.as
- bin/Data/Scripts/Editor/EditorUI.as
- bin/Data/Scripts/Editor/EditorUIElement.as
- bin/Data/Scripts/Editor/EditorView.as
- bin/Data/Textures/Editor/HSV20.png
- bin/Data/UI/EditorColorWheel.xml
- bin/Data/UI/EditorLayersWindow.xml
- bin/Data/UI/EditorParticleEffectWindow.xml
- bin/Data/UI/EditorPreferencesDialog.xml
- bin/Data/UI/EditorSettingsDialog.xml
- bin/Data/UI/EditorSpawnWindow.xml

</details>



This page documents Urho3D's UI and Input systems which provide the foundation for user interaction with applications built on the engine. The Input system handles keyboard, mouse, touch, and joystick inputs across platforms, while the UI system provides a framework for creating and managing hierarchical UI elements with styling and event handling. Together, they enable interactive applications that combine 3D content with 2D interfaces.

For information about the rendering pipeline that renders the UI, see the [Rendering System](#4) page.

## Architecture Overview

The UI and Input systems are separate but tightly integrated subsystems in Urho3D. The following diagram shows their relationship:

```mermaid
flowchart TD
    OS["Operating System"] --> SDL["SDL Events"]
    SDL --> Input["Input Subsystem"]
    Input --> Engine["Urho3D Engine Events"]
    Input --> UI["UI Subsystem"]
    UI --> UIElements["UI Elements"]
    
    subgraph "Input Events"
        MouseEvents["Mouse Events"]
        KeyboardEvents["Keyboard Events"]
        TouchEvents["Touch Events"]
        JoystickEvents["Joystick Events"]
    end
    
    Input --> MouseEvents
    Input --> KeyboardEvents
    Input --> TouchEvents
    Input --> JoystickEvents
    
    subgraph "UI Events"
        UIMouseEvents["UI Mouse Events"]
        UIFocusEvents["UI Focus Events"]
        UIDragEvents["UI Drag Events"]
    end
    
    UI --> UIMouseEvents
    UI --> UIFocusEvents
    UI --> UIDragEvents
```

Sources: [Source/Urho3D/Input/Input.h](), [Source/Urho3D/UI/UI.h](), [Source/Urho3D/UI/UIEvents.h](), [Source/Urho3D/Input/InputEvents.h]()

## Input System

The Input system handles user input from devices like keyboards, mice, touchscreens, and game controllers, converting raw SDL events into Urho3D-specific input events.

### Core Components

```mermaid
classDiagram
    class Object {
        +SendEvent()
        +SubscribeToEvent()
    }
    class Input {
        -mouseButtonDown_ : int
        -mouseButtonPress_ : int
        -mousePosition_ : IntVector2
        -mouseMode_ : MouseMode
        -touches_ : HashMap
        -joysticks_ : HashMap
        -keyDown_ : bool[]
        -keyPress_ : bool[]
        +Update()
        +SetMouseVisible(bool)
        +SetMouseMode(MouseMode)
        +GetKeyDown(Key) : bool
        +GetMouseButtonDown(int) : bool
        +GetMousePosition() : IntVector2
    }
    Object <|-- Input
    
    class TouchState {
        +touchID_ : int
        +position_ : IntVector2
        +lastPosition_ : IntVector2
        +delta_ : IntVector2
        +pressure_ : float
        +GetTouchedElement() : UIElement*
    }
    
    class JoystickState {
        +joystick_ : SDL_Joystick*
        +joystickID_ : SDL_JoystickID
        +controller_ : SDL_GameController*
        +screenJoystick_ : UIElement*
        +name_ : String
        +buttons_ : Vector~bool~
        +axes_ : Vector~float~
        +hats_ : Vector~int~
    }
    
    Input "1" *-- "0..*" TouchState : Contains
    Input "1" *-- "0..*" JoystickState : Contains
```

Sources: [Source/Urho3D/Input/Input.h:142-831](), [Source/Urho3D/Input/Input.h:39-57](), [Source/Urho3D/Input/Input.h:59-135]()

### Mouse Modes

The Input system supports different mouse modes that control cursor behavior:

| Mouse Mode | Description |
|------------|-------------|
| MM_ABSOLUTE | Default mode - cursor is visible and can move freely |
| MM_RELATIVE | Used for camera control - cursor is invisible and confined to window |
| MM_WRAP | Cursor wraps around window edges |
| MM_FREE | Cursor is not confined even when invisible |

Mouse modes can be changed using `Input::SetMouseMode()`:

```cpp
input->SetMouseMode(MM_RELATIVE); // For camera control
input->SetMouseMode(MM_ABSOLUTE); // For UI interaction
```

Sources: [Source/Urho3D/Input/Input.h:20-27](), [Source/Urho3D/Input/Input.cpp:833-911]()

### Input Events

The Input system generates the following events:

| Event | Description | Parameters |
|-------|-------------|------------|
| E_MOUSEBUTTONDOWN | Mouse button pressed | Button, Buttons, Qualifiers, Clicks |
| E_MOUSEBUTTONUP | Mouse button released | Button, Buttons, Qualifiers |
| E_MOUSEMOVE | Mouse moved | X, Y, DX, DY, Buttons, Qualifiers |
| E_MOUSEWHEEL | Mouse wheel moved | Wheel, Buttons, Qualifiers |
| E_KEYDOWN | Key pressed | Key, Scancode, Buttons, Qualifiers, Repeat |
| E_KEYUP | Key released | Key, Scancode, Buttons, Qualifiers |
| E_TEXTINPUT | Text input | Text |
| E_TOUCHBEGIN | Touch began | TouchID, X, Y, Pressure |
| E_TOUCHEND | Touch ended | TouchID, X, Y |
| E_TOUCHMOVE | Touch moved | TouchID, X, Y, DX, DY, Pressure |

Example of subscribing to input events:

```cpp
SubscribeToEvent(E_KEYDOWN, URHO3D_HANDLER(MyClass, HandleKeyDown));
SubscribeToEvent(E_MOUSEBUTTONDOWN, URHO3D_HANDLER(MyClass, HandleMouseButtonDown));
```

Sources: [Source/Urho3D/Input/InputEvents.h:13-267]()

### Input Update Cycle

The Input update cycle processes input events and maintains input state:

```mermaid
flowchart TD
    Start["Input::Update()"] --> PollEvents["Poll SDL Events"]
    PollEvents --> HandleEvents["Process SDL Events"]
    HandleEvents --> UpdateDrag["Handle Drag Events"]
    UpdateDrag --> ProcessHover["Process Hover State"]
    ProcessHover --> ProcessTouch["Process Touch Input"]
    ProcessTouch --> End["Send Events"]
```

Sources: [Source/Urho3D/Input/Input.cpp:391-538]()

### Touch and Joystick Support

The Input system provides comprehensive support for touch and joystick input:

- Touch input represented by `TouchState` objects
- Joysticks/controllers represented by `JoystickState` objects
- Screen joystick support (virtual joysticks for touch devices)
- Touch emulation for testing touch interfaces on desktop

Screen joysticks can be created from XML layouts:

```cpp
SDL_JoystickID joystickId = input->AddScreenJoystick(
    cache->GetResource<XMLFile>("UI/ScreenJoystick.xml"),
    cache->GetResource<XMLFile>("UI/DefaultStyle.xml")
);
```

Sources: [Source/Urho3D/Input/Input.cpp:969-1073](), [Source/Urho3D/Input/Input.cpp:312-335]()

## UI System

The UI system manages a hierarchy of UI elements, renders them, and processes input events to handle UI interactions.

### Core Components

```mermaid
classDiagram
    class Object {
        +SendEvent()
        +SubscribeToEvent()
    }
    class UI {
        -rootElement_ : UIElement*
        -rootModalElement_ : UIElement*
        -cursor_ : Cursor*
        -focusElement_ : UIElement*
        -batches_ : PODVector~UIBatch~
        -vertexData_ : PODVector~float~
        +Update(timeStep)
        +Render()
        +SetCursor(cursor)
        +SetFocusElement(element)
        +LoadLayout(XMLFile*) : UIElement*
        +SaveLayout(UIElement*) : bool
    }
    Object <|-- UI
    
    class UIElement {
        -position_ : IntVector2
        -size_ : IntVector2
        -minSize_ : IntVector2
        -style_ : String
        -visible_ : bool
        -children_ : Vector~UIElement*~
        +Update(timeStep)
        +LoadXML(XMLElement)
        +SetStyle(style)
        +SetSize(width, height)
        +SetPosition(x, y)
        +AddChild(element)
    }
    
    class Cursor {
        -shape_ : String
        -useSystemShapes_ : bool
        +SetShape(shape)
        +SetPosition(position)
    }
    
    UI "1" *-- "1" UIElement : rootElement_
    UI "1" *-- "1" UIElement : rootModalElement_
    UI "1" o-- "0..1" Cursor : cursor_
    UIElement "1" *-- "0..*" UIElement : children_
```

Sources: [Source/Urho3D/UI/UI.h:41-719](), [Source/Urho3D/UI/UI.cpp:73-133]()

### UI Element Hierarchy

The UI system uses a hierarchical structure where every UI element can contain child elements:

```mermaid
flowchart TD
    Root["UI.rootElement_"] --> A["Window A"]
    Root --> B["Window B"]
    A --> A1["Button"]
    A --> A2["Text"]
    B --> B1["ListView"]
    B1 --> B1a["ListItem 1"]
    B1 --> B1b["ListItem 2"]
```

The `UI` class manages two root elements:
- `rootElement_`: Contains all regular UI elements
- `rootModalElement_`: Contains modal elements that block interaction with the regular UI

Sources: [Source/Urho3D/UI/UI.cpp:73-76](), [Source/Urho3D/UI/UI.cpp:290-296]()

### UI Element Types

Urho3D provides many built-in UI element types:

| Element Type | Description |
|--------------|-------------|
| UIElement | Base class for all UI elements |
| BorderImage | Image with a border |
| Button | Clickable button |
| CheckBox | Toggle button |
| Cursor | Mouse cursor |
| DropDownList | List with drop-down selection |
| LineEdit | Single-line text editor |
| ListView | Scrollable list |
| Menu | Menu that can be expanded |
| ScrollBar | Scrollbar for scrollable content |
| Slider | Adjustable slider |
| Text | Text display |
| ToolTip | Tooltip popup |
| View3D | 3D scene view within UI |
| Window | Window with title bar and close button |

Sources: [Source/Urho3D/UI/UI.cpp](), [bin/Data/UI/DefaultStyle.xml]()

### UI Events

The UI system generates events for UI interactions:

| Event | Description | Parameters |
|-------|-------------|------------|
| E_UIMOUSECLICK | Mouse click on UI element | Element, X, Y, Button, Buttons, Qualifiers |
| E_UIMOUSECLICKEND | Mouse click end on UI element | Element, X, Y, Button, Buttons, Qualifiers |
| E_HOVERBEGIN | Mouse hover begins on element | Element |
| E_HOVEREND | Mouse hover ends on element | Element |
| E_DRAGBEGIN | Drag operation begins | Element, X, Y, ElementX, ElementY, Buttons, Qualifiers |
| E_DRAGMOVE | Drag operation moves | Element, X, Y, ElementX, ElementY, Buttons, Qualifiers, DX, DY |
| E_DRAGEND | Drag operation ends | Element, X, Y, ElementX, ElementY, Buttons, Qualifiers |
| E_DRAGCANCEL | Drag operation canceled | Element, X, Y, ElementX, ElementY, Buttons, Qualifiers |
| E_FOCUSED | Element gained focus | Element, ByKey |
| E_DEFOCUSED | Element lost focus | Element |

Example of subscribing to UI events:

```cpp
SubscribeToEvent(button, E_RELEASED, URHO3D_HANDLER(MyClass, HandleButtonClick));
```

Sources: [Source/Urho3D/UI/UIEvents.h:10-150]()

### UI Rendering

The UI system renders elements by generating batches of textured quads:

```mermaid
flowchart LR
    Update["UI.Update()"] --> RenderUpdate["UI.RenderUpdate()"]
    RenderUpdate --> GetBatches["Generate UI Batches"]
    GetBatches --> VertexData["Fill Vertex Data"]
    VertexData --> Render["UI.Render()"]
    Render --> Draw["Draw UI Batches"]
    
    UIElement["UIElement.GetBatches()"] --> GetBatches
```

The rendering process:
1. `UI::RenderUpdate()` collects UI batches from all visible elements
2. UI batches are converted to vertex data
3. `UI::Render()` renders the batches using the vertex data

Sources: [Source/Urho3D/UI/UI.cpp:394-524]()

## Integration Between UI and Input

The UI and Input systems are tightly integrated to handle user interaction with UI elements.

### Event Processing Flow

```mermaid
sequenceDiagram
    participant OS as Operating System
    participant SDL as SDL
    participant Input as Input System
    participant UI as UI System
    participant UIElement as UI Element
    
    OS->>SDL: Raw Input
    SDL->>Input: SDL_Event
    Input->>Input: Process Event
    Input->>UI: E_MOUSEBUTTONDOWN
    UI->>UI: GetElementAt(position)
    UI->>UIElement: RouteMouseEvent
    UIElement->>UI: E_UIMOUSECLICK
```

The UI system subscribes to input events to process UI interactions:

```cpp
SubscribeToEvent(E_MOUSEBUTTONDOWN, URHO3D_HANDLER(UI, HandleMouseButtonDown));
SubscribeToEvent(E_MOUSEBUTTONUP, URHO3D_HANDLER(UI, HandleMouseButtonUp));
SubscribeToEvent(E_MOUSEMOVE, URHO3D_HANDLER(UI, HandleMouseMove));
SubscribeToEvent(E_MOUSEWHEEL, URHO3D_HANDLER(UI, HandleMouseWheel));
SubscribeToEvent(E_TOUCHBEGIN, URHO3D_HANDLER(UI, HandleTouchBegin));
SubscribeToEvent(E_TOUCHEND, URHO3D_HANDLER(UI, HandleTouchEnd));
SubscribeToEvent(E_TOUCHMOVE, URHO3D_HANDLER(UI, HandleTouchMove));
SubscribeToEvent(E_KEYDOWN, URHO3D_HANDLER(UI, HandleKeyDown));
SubscribeToEvent(E_TEXTINPUT, URHO3D_HANDLER(UI, HandleTextInput));
```

Sources: [Source/Urho3D/UI/UI.cpp:118-127](), [Source/Urho3D/UI/UI.cpp:298-388]()

### Focus Management

The UI system manages keyboard focus between UI elements:

```mermaid
flowchart TD
    Input["Input Event"] --> FocusCheck["Element Focusable?"]
    FocusCheck -->|Yes| RemoveFocus["Remove Focus from Current Element"]
    RemoveFocus --> SetFocus["Set Focus to New Element"]
    SetFocus --> SendEvents["Send Focus Events"]
    FocusCheck -->|No| End["End"]
```

When UI focus changes:
1. The previously focused element loses focus (E_DEFOCUSED)
2. The new element gains focus (E_FOCUSED)
3. The UI sends a focus change event (E_FOCUSCHANGED)

Sources: [Source/Urho3D/UI/UI.cpp:160-214]()

### Modal Elements

The UI system supports modal elements (like dialog windows) that take priority in input handling:

```mermaid
flowchart TD
    SetModal["SetModalElement(element, true)"] --> AddToRoot["Add to rootModalElement_"]
    AddToRoot --> BlockInput["Block Input to Other Elements"]
    BlockInput --> WaitForDismiss["Wait for Modal Dismissal"]
    WaitForDismiss --> Restore["Restore Original Parent"]
```

Modal elements block input to other UI elements until they are dismissed.

Sources: [Source/Urho3D/UI/UI.cpp:216-288]()

## Additional Features

### Layout Systems

UI elements support several layout modes:

| Layout Mode | Description |
|-------------|-------------|
| LM_FREE | Elements positioned freely |
| LM_HORIZONTAL | Elements arranged horizontally |
| LM_VERTICAL | Elements arranged vertically |
| LM_HORIZ_FLOW | Elements wrap horizontally when needed |
| LM_VERT_FLOW | Elements wrap vertically when needed |

Example:
```cpp
UIElement* container = new UIElement(context);
container->SetLayout(LM_VERTICAL, 8); // Vertical layout with 8px spacing
```

Sources: [Source/Urho3D/UI/UIElement.h]()

### Style System

The UI system supports XML-defined styles:

```mermaid
flowchart LR
    StyleXML["Style XML File"] --> ParseStyles["Parse Styles"]
    ParseStyles --> StyleMap["Style Map"]
    StyleMap --> ApplyStyle["Apply Style to Elements"]
```

Styles define visual properties like colors, fonts, textures, and layout properties.

Example:
```cpp
button->SetStyleAuto(); // Apply default style based on element type
button->SetStyle("RedButton"); // Apply specific style
```

Sources: [Source/Urho3D/UI/UI.cpp:553-602](), [bin/Data/UI/DefaultStyle.xml]()

### UI Component

The `UIComponent` allows rendering UI elements on 3D objects:

```mermaid
flowchart LR
    UIComponent["UIComponent"] --> UIElement["Root UIElement"]
    UIComponent --> Texture["Texture"]
    Texture --> Material["Material"]
    Material --> Model["Model in Scene"]
```

This enables UI interfaces on 3D objects within the scene.

Sources: [Source/Urho3D/UI/UIComponent.cpp:33-104]()

## Common Use Cases

### Creating UI Elements

```cpp
// Create a window
Window* window = ui->GetRoot()->CreateChild<Window>();
window->SetSize(300, 200);
window->SetPosition(100, 100);
window->SetStyleAuto();

// Add a button to the window
Button* button = window->CreateChild<Button>();
button->SetSize(100, 30);
button->SetPosition(100, 50);
button->SetStyleAuto();

// Add text to the button
Text* text = button->CreateChild<Text>();
text->SetAlignment(HA_CENTER, VA_CENTER);
text->SetText("Click Me");
text->SetStyleAuto();
```

### Loading UI Layouts

```cpp
// Load a UI layout from XML
SharedPtr<UIElement> layout = ui->LoadLayout(
    cache->GetResource<XMLFile>("UI/MyLayout.xml"), 
    cache->GetResource<XMLFile>("UI/DefaultStyle.xml")
);
ui->GetRoot()->AddChild(layout);
```

### Handling UI Events

```cpp
// Subscribe to button click
SubscribeToEvent(button, E_RELEASED, URHO3D_HANDLER(MyClass, HandleButtonClick));

// Event handler
void MyClass::HandleButtonClick(StringHash eventType, VariantMap& eventData)
{
    // Button was clicked, take action
}
```

### Configuring Input for 3D Camera Control

```cpp
// Setup for 3D camera control
input->SetMouseVisible(false);
input->SetMouseMode(MM_RELATIVE);

// Restore for UI interaction
input->SetMouseVisible(true);
input->SetMouseMode(MM_ABSOLUTE);
```

## Urho3D Editor Implementation

The Urho3D editor provides a practical example of combining UI and Input systems:

```mermaid
flowchart TD
    EditorUI["Editor UI"] --> MenuBar["Menu Bar"]
    EditorUI --> ToolBar["Tool Bar"]
    EditorUI --> Windows["Editor Windows"]
    Windows --> Hierarchy["Hierarchy Window"]
    Windows --> Inspector["Inspector Window"]
    Windows --> ResourceBrowser["Resource Browser"]
    EditorUI --> Viewport["Viewport UI"]
    Viewport --> Gizmo["Manipulation Gizmo"]
```

The editor implements:
- Menu system for commands
- Hierarchical scene view
- Property inspector
- Resource browser
- 3D viewport with gizmo manipulation
- Multiple input modes (camera control, object manipulation)

Sources: [bin/Data/Scripts/Editor/EditorUI.as:69-102](), [bin/Data/Scripts/Editor/EditorView.as:76-509]()

## Conclusion

Urho3D's UI and Input systems provide a comprehensive framework for creating interactive applications. The Input system manages user input from various devices, while the UI system provides a flexible hierarchy of UI elements with styling and event handling. These systems integrate tightly to enable seamless user interaction with both 2D interfaces and 3D content.

Sources: [Source/Urho3D/Input/Input.h](), [Source/Urho3D/UI/UI.h](), [Source/Urho3D/UI/UIEvents.h](), [Source/Urho3D/Input/InputEvents.h]()

---

