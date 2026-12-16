<!-- source: DeepWiki mcp.deepwiki.com · repo Immediate-Mode-UI/Nuklear · page 8 Examples and Demos · fetched 2026-11-12 -->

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

