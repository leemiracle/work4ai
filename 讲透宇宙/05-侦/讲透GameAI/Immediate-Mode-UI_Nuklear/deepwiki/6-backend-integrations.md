<!-- source: DeepWiki mcp.deepwiki.com · repo Immediate-Mode-UI/Nuklear · page 6 Backend Integrations · fetched 2026-11-12 -->

# Backend Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- demo/d3d11/nuklear_d3d11.h
- demo/d3d12/nuklear_d3d12.h
- demo/d3d9/build.bat
- demo/d3d9/nuklear_d3d9.h
- demo/gdi/nuklear_gdi.h
- demo/gdip/nuklear_gdip.h
- demo/glfw_opengl2/nuklear_glfw_gl2.h
- demo/glfw_opengl3/nuklear_glfw_gl3.h
- demo/glfw_opengl4/Makefile
- demo/glfw_opengl4/main.c
- demo/glfw_opengl4/nuklear_glfw_gl4.h
- demo/sdl_opengl2/nuklear_sdl_gl2.h
- demo/sdl_opengl3/nuklear_sdl_gl3.h
- demo/sdl_opengles2/nuklear_sdl_gles2.h
- demo/sdl_renderer/main.c
- demo/sdl_renderer/nuklear_sdl_renderer.h
- demo/sdl_vulkan/nuklear_sdl_vulkan.h

</details>



This page provides an overview of Nuklear's backend integration system, which allows the immediate mode GUI library to be used with various windowing systems and rendering APIs. Nuklear's design separates its core GUI logic from platform-specific rendering code, enabling the library to work across different graphics APIs and environments.

## Overview

Nuklear provides backend integrations for multiple windowing systems and rendering APIs, allowing developers to use the library with their preferred graphics pipeline. Each backend handles the conversion of Nuklear's abstract drawing commands into API-specific rendering calls.

```mermaid
graph TD
    subgraph "Nuklear Core"
        A["Nuklear Context"]
        B["Drawing Commands"]
    end
    
    subgraph "Backend Integrations"
        C1["SDL Backends"]
        C2["GLFW Backends"]
        C3["Windows-specific Backends"]
        C4["DirectX Backends"]
    end
    
    subgraph "Graphics APIs"
        D1["OpenGL 2/3/4"]
        D2["OpenGL ES 2"]
        D3["Vulkan"]
        D4["Direct3D 9/11/12"]
        D5["GDI/GDI+"]
        D6["SDL Renderer"]
    end
    
    A --> B
    B --> C1
    B --> C2
    B --> C3
    B --> C4
    
    C1 --> D1
    C1 --> D2
    C1 --> D3
    C1 --> D6
    C2 --> D1
    C3 --> D5
    C4 --> D4
```

Sources: [demo/glfw_opengl3/nuklear_glfw_gl3.h:1-75](), [demo/sdl_opengl3/nuklear_sdl_gl3.h:1-40](), [demo/gdi/nuklear_gdi.h:1-35]()

## Integration Architecture

Each backend integration provides a similar set of functions to initialize, render, and handle input for Nuklear. The backends translate Nuklear's platform-agnostic drawing commands into API-specific rendering instructions.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant NK as "Nuklear Context"
    participant Backend as "Backend Integration"
    participant Renderer as "Graphics API"
    
    App->>Backend: Initialize (nk_xxx_init)
    Backend->>NK: Create context
    App->>Backend: Setup fonts (nk_xxx_font_stash_begin/end)
    
    loop Each Frame
        App->>Backend: Process events (nk_xxx_handle_event)
        Backend->>NK: Input events
        App->>NK: Define UI (nk_begin/nk_layout/nk_end)
        NK->>Backend: Generate draw commands
        Backend->>Renderer: Convert & execute draw commands
        Renderer->>App: Present to screen
    end
    
    App->>Backend: Shutdown (nk_xxx_shutdown)
    Backend->>NK: Free resources
```

Sources: [demo/glfw_opengl3/nuklear_glfw_gl3.h:60-65](), [demo/sdl_opengl2/nuklear_sdl_gl2.h:214-225](), [demo/sdl_opengl3/nuklear_sdl_gl3.h:188-296]()

## Backend Components

Each backend integration typically consists of the following components:

```mermaid
classDiagram
    class "Backend Integration" {
        +struct nk_xxx_device
        +struct nk_xxx_vertex
        +nk_xxx_init()
        +nk_xxx_shutdown()
        +nk_xxx_handle_event()
        +nk_xxx_render()
        +nk_xxx_font_stash_begin()
        +nk_xxx_font_stash_end()
    }
    
    class "Device State" {
        +buffer cmds
        +nulltexture tex_null
        +vertex/index buffers
        +shaders/programs
        +API-specific resources
    }
    
    class "Vertex Structure" {
        +position[2]
        +uv[2]
        +color[4]
    }
    
    "Backend Integration" --> "Device State" : contains
    "Backend Integration" --> "Vertex Structure" : uses
    "Backend Integration" --> "nk_context" : manages
```

Sources: [demo/glfw_opengl3/nuklear_glfw_gl3.h:27-57](), [demo/sdl_opengl3/nuklear_sdl_gl3.h:45-63](), [demo/gdi/nuklear_gdi.h:45-59]()

## Available Backend Integrations

Nuklear provides numerous backend integrations for different platforms and rendering APIs:

| Category | Backend | Description | Header File |
|----------|---------|-------------|------------|
| **SDL** | SDL + OpenGL 2 | SDL with OpenGL 2 renderer | nuklear_sdl_gl2.h |
| | SDL + OpenGL 3 | SDL with OpenGL 3 renderer | nuklear_sdl_gl3.h |
| | SDL + OpenGL ES 2 | SDL with OpenGL ES 2 renderer | nuklear_sdl_gles2.h |
| | SDL Renderer | SDL's built-in renderer | nuklear_sdl_renderer.h |
| | SDL + Vulkan | SDL with Vulkan renderer | nuklear_sdl_vulkan.h |
| **GLFW** | GLFW + OpenGL 2 | GLFW with OpenGL 2 renderer | nuklear_glfw_gl2.h |
| | GLFW + OpenGL 3 | GLFW with OpenGL 3 renderer | nuklear_glfw_gl3.h |
| | GLFW + OpenGL 4 | GLFW with OpenGL 4 renderer | nuklear_glfw_gl4.h |
| **Windows** | GDI | Windows GDI renderer | nuklear_gdi.h |
| | GDI+ | Windows GDI+ renderer | nuklear_gdip.h |
| **DirectX** | Direct3D 9 | Direct3D 9 renderer | nuklear_d3d9.h |
| | Direct3D 11 | Direct3D 11 renderer | nuklear_d3d11.h |
| | Direct3D 12 | Direct3D 12 renderer | nuklear_d3d12.h |

Sources: All source files provided

## Backend Usage Pattern

While each backend has its specific initialization process, they generally follow a similar usage pattern:

### 1. Initialization

```c
// Example with GLFW + OpenGL 3
struct nk_context* ctx = nk_glfw3_init(window, NK_GLFW3_INSTALL_CALLBACKS);
```

### 2. Font Setup

```c
// Example with SDL + OpenGL 3
struct nk_font_atlas* atlas;
nk_sdl_font_stash_begin(&atlas);
// Add fonts to atlas
nk_sdl_font_stash_end();
```

### 3. Main Loop

```c
// Example with GLFW + OpenGL 3
while (!glfwWindowShouldClose(window)) {
    // Input
    glfwPollEvents();
    nk_glfw3_new_frame();
    
    // GUI definition
    if (nk_begin(ctx, "Demo", nk_rect(50, 50, 230, 250), NK_WINDOW_BORDER|NK_WINDOW_MOVABLE)) {
        // Define UI elements
        nk_layout_row_static(ctx, 30, 80, 1);
        if (nk_button_label(ctx, "Button"))
            printf("Button pressed\n");
        nk_end(ctx);
    }
    
    // Render
    nk_glfw3_render(NK_ANTI_ALIASING_ON);
    glfwSwapBuffers(window);
}
```

### 4. Shutdown

```c
// Example with GLFW + OpenGL 3
nk_glfw3_shutdown();
```

Sources: [demo/glfw_opengl4/main.c:81-146](), [demo/sdl_renderer/main.c:77-150]()

## Backend Implementation Details

### Event Handling

Backend integrations translate platform-specific input events into Nuklear events:

```mermaid
graph TD
    A["Platform Event\n(e.g., SDL_Event, GLFW callback)"]
    B["Backend Event Handler\n(e.g., nk_sdl_handle_event)"]
    C["Nuklear Input System"]
    D["Nuklear Widget State Updates"]
    
    A --> B
    B --> |"Translates to Nuklear input"| C
    C --> D
```

For example, mouse clicks are translated into Nuklear button events:

```c
// From SDL backend
case SDL_MOUSEBUTTONDOWN:
    nk_input_button(ctx, NK_BUTTON_LEFT, x, y, down);
    break;
```

Sources: [demo/glfw_opengl3/nuklear_glfw_gl3.h:377-392](), [demo/sdl_opengl3/nuklear_sdl_gl3.h:372-465]()

### Rendering Process

The rendering process in backend integrations typically follows these steps:

```mermaid
graph TD
    A["Setup Render State\n(Blending, Viewport, etc.)"]
    B["Convert Nuklear Commands\nto Vertex Data"]
    C["Setup Shaders/Programs"]
    D["Bind Buffers/Textures"]
    E["Execute Draw Commands"]
    F["Restore Original Render State"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

This process involves:
1. Setting up the appropriate rendering state (blending, viewport, etc.)
2. Converting Nuklear's commands to vertices and indices
3. Setting up shaders and uniforms
4. Binding vertex and index buffers
5. Iterating through draw commands and executing them
6. Restoring the original rendering state

Sources: [demo/glfw_opengl3/nuklear_glfw_gl3.h:107-315](), [demo/sdl_opengl3/nuklear_sdl_gl3.h:177-296](), [demo/gdi/nuklear_gdi.h:535-551]()

## Creating Custom Backend Integrations

To create a custom backend integration, you need to implement several components:

1. **Device State**: A structure to hold backend-specific rendering resources
2. **Vertex Structure**: Defines the format of vertices for your renderer
3. **Core Functions**:
   - Initialization function
   - Font setup functions
   - Event handling function
   - Rendering function
   - Shutdown function

The key steps are:
1. Initialize Nuklear context with appropriate callbacks
2. Set up vertex/index buffers compatible with your renderer
3. Create a conversion mechanism from Nuklear commands to renderer commands
4. Implement proper event translation from your windowing system to Nuklear
5. Ensure proper cleanup of all resources

Sources: All backend implementation files

## Typical Backend Implementation

A simplified view of a backend implementation includes:

```mermaid
graph TD
    subgraph "Backend Header"
        A1["API Declarations"]
        A2["Data Structures"]
    end
    
    subgraph "Implementation Section"
        B1["Device Creation/Management"]
        B2["Font Handling"]
        B3["Input Processing"]
        B4["Command Conversion"]
        B5["Rendering Logic"]
        B6["Resource Cleanup"]
    end
    
    A1 --> B1
    A1 --> B2
    A1 --> B3
    A1 --> B5
    A1 --> B6
    
    A2 --> B1
    A2 --> B4
    
    B1 --> B5
    B2 --> B5
    B3 --> B4
    B4 --> B5
```

Sources: [demo/glfw_opengl3/nuklear_glfw_gl3.h:13-565](), [demo/sdl_opengl3/nuklear_sdl_gl3.h:13-477]()

## Conclusion

Nuklear's backend integration system allows the library to work with a wide range of windowing systems and rendering APIs. By understanding the integration architecture and following the established patterns, developers can use Nuklear with their preferred graphics pipeline or even create custom integrations for specific platforms or rendering systems.

For more information about specific backend implementations, refer to the header files in the demo directory of the Nuklear repository. For information about the core Nuklear API, see [Core Architecture](#3).

---

