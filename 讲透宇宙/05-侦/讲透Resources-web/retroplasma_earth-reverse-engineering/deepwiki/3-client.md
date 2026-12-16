<!-- source: DeepWiki mcp.deepwiki.com · repo retroplasma/earth-reverse-engineering · page 3 Client · fetched 2026-11-16 -->

# Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/README.md](client/README.md)
- [client/main.cpp](client/main.cpp)

</details>



The Client is a 3D viewer component of the Earth Reverse Engineering project that renders geographical data retrieved from Google Earth servers. It allows users to explore and navigate 3D terrain in real-time using a fly camera interface. This document describes the architecture, rendering pipeline, data management, and usage of the Client component.

For information on exporting 3D models, see [Exporter](#4).

## Architecture Overview

The Client is built as a standalone application using SDL2 for window management and input handling, and OpenGL for 3D rendering. It communicates with Google Earth servers to download geographical data on-demand based on the current view.

```mermaid
flowchart TD
    subgraph "Client Components"
        mainLoop["Main Loop\n(mainloop)"]
        renderer["Renderer\n(drawPlanet)"]
        dataLoader["Data Loader\n(loadPlanet)"]
        glInit["OpenGL Initialization\n(initGL)"]
    end
    
    subgraph "External Components"
        google["Google Earth Servers"]
        planetoid["Planetoid Data Structure"]
    end
    
    subgraph "User Interaction"
        input["User Input\n(Keyboard/Mouse)"]
    end
    
    mainLoop --> renderer
    renderer --> planetoid
    planetoid <--> google
    dataLoader --> planetoid
    glInit --> renderer
    input --> mainLoop
```

Sources: [client/main.cpp:30-45](), [client/main.cpp:89-106](), [client/main.cpp:407-427](), [client/main.cpp:429-494]()

## Client Initialization Process

The Client follows a specific initialization sequence to set up the rendering environment and load initial data before entering the main rendering loop.

```mermaid
sequenceDiagram
    participant main as "main()"
    participant SDL as "SDL"
    participant GL as "OpenGL"
    participant loadPlanet as "loadPlanet()"
    participant Server as "Google Earth Servers"
    
    main->>SDL: SDL_Init(SDL_INIT_VIDEO)
    main->>SDL: SDL_CreateWindow()
    main->>SDL: SDL_GL_CreateContext()
    main->>GL: initGL()
    main->>loadPlanet: loadPlanet()
    loadPlanet->>Server: getPlanetoid()
    Server-->>loadPlanet: PlanetoidMetadata
    loadPlanet->>Server: getBulk(root_bulk)
    main->>SDL: SDL_SetRelativeMouseMode(TRUE)
    main->>main: Enter main loop
```

Sources: [client/main.cpp:429-494](), [client/main.cpp:30-45](), [client/main.cpp:47-87]()

## Rendering Pipeline

The rendering pipeline handles the process of drawing the terrain based on the camera position and view. It implements level-of-detail (LOD) selection and frustum culling to efficiently render only what's visible.

### Rendering Pipeline Flow

```mermaid
flowchart TD
    start["Start drawPlanet()"]
    checkData{"Planetoid Downloaded?"}
    updateCamera["Update Camera Position"]
    calcMatrix["Calculate View & Projection Matrices"]
    getFrustum["Calculate Frustum Planes"]
    cullingLOD["Perform Frustum Culling & LOD Selection"]
    downloadNodes["Request Missing Node Downloads"]
    unbufferNodes["Unbuffer Obsolete Nodes"]
    purgeObsolete["Purge Obsolete Bulks"]
    renderVisible["Render Visible Nodes"]
    end["End drawPlanet()"]
    
    start --> checkData
    checkData -->|No| end
    checkData -->|Yes| updateCamera
    updateCamera --> calcMatrix
    calcMatrix --> getFrustum
    getFrustum --> cullingLOD
    cullingLOD --> downloadNodes
    downloadNodes --> unbufferNodes
    unbufferNodes --> purgeObsolete
    purgeObsolete --> renderVisible
    renderVisible --> end
```

Sources: [client/main.cpp:93-405]()

### Key Rendering Components

The main rendering function (`drawPlanet`) manages several key operations:

1. **Camera Management**: Updates camera position based on user input (WASD keys and mouse)
2. **View Frustum Calculation**: Determines what is potentially visible to the camera
3. **Node Selection**: Uses breadth-first search to find nodes that should be rendered
4. **Level of Detail**: Selects appropriate detail level based on distance and screen space
5. **Resource Management**: Unbuffers meshes and purges data that's no longer needed
6. **OpenGL Rendering**: Buffers, binds, and draws meshes with appropriate transformations

Sources: [client/main.cpp:93-405]()

## Data Management

The Client uses a hierarchical data structure to manage geographical data at different detail levels.

### Data Structure Hierarchy

```mermaid
classDiagram
    class rocktree_t {
        PlanetoidMetadata* metadata
        bulk_t* root_bulk
        bool downloaded
    }
    
    class bulk_t {
        BulkMetadata* metadata
        map~string, node_t*~ nodes
        map~string, bulk_t*~ bulks
        dl_state_t dl_state
        setStartedDownloading()
        setDeleted()
    }
    
    class node_t {
        NodeData* _data
        vector~mesh_t~ meshes
        obb_t obb
        Matrix4d matrix_globe_from_mesh
        dl_state_t dl_state
        bool can_have_data
        setStartedDownloading()
        setDeleted()
    }
    
    class mesh_t {
        vector vertices
        vector indices
        GLuint vbo
        GLuint ibo
        GLuint texture
        bool buffered
    }
    
    rocktree_t "1" --> "1" bulk_t: root_bulk
    bulk_t "1" --> "*" bulk_t: bulks
    bulk_t "1" --> "*" node_t: nodes
    node_t "1" --> "*" mesh_t: meshes
```

Sources: [client/main.cpp:29-33](), [client/main.cpp:93-118](), [client/main.cpp:192-404]()

### Data Fetching and Caching

The Client dynamically fetches data from Google Earth servers based on the current camera position and view. It implements a caching mechanism to avoid redundant downloads.

1. **Initial Load**: Fetches PlanetoidMetadata and root BulkMetadata
2. **On-Demand Loading**: Downloads additional BulkMetadata and NodeData as needed
3. **Resource Management**: 
   - Unbuffers obsolete meshes to free GPU memory
   - Purges obsolete bulk data to free system memory

Sources: [client/main.cpp:192-368]()

## User Interface and Controls

The Client provides a first-person-style camera interface for navigating the 3D terrain.

| Control | Action |
|---------|--------|
| Mouse movement | Rotate camera view |
| W | Move forward |
| A | Move left |
| S | Move backward |
| D | Move right |
| Shift | Speed boost |
| Escape | Exit application |

The movement speed automatically scales with altitude, allowing for efficient navigation at different heights.

Sources: [client/main.cpp:110-186](), [client/README.md:9-9]()

## Building and Running the Client

The Client can be compiled for both native platforms and WebAssembly.

### Native Build (macOS, Linux, Windows)

1. Clone the repository with submodules
2. Install dependencies: g++, SDL2, protobuf, and GLEW
3. Build using the build script: `./build.sh`
4. Run the application: `./main`

### WebAssembly Build

The Client can also be compiled to WebAssembly for running in web browsers. Two versions are available:
- Single-threaded version
- Multi-threaded version (currently requires Chrome due to SharedArrayBuffer support)

Sources: [client/README.md:5-17]()

## Future Improvements

Several enhancements are planned for the Client:

1. Improved download order for node data
2. Ability to abort in-progress downloads
3. More efficient branch purging
4. Web worker implementation for WebAssembly version instead of shared memory

Sources: [client/README.md:19-27](), [client/main.cpp:198-202]()

## Technical Details

### OpenGL Shader Implementation

The Client uses a simple shader program that handles the rendering of textured meshes. The vertex shader transforms vertices based on the model-view-projection matrix and applies UV mapping. The fragment shader samples from the texture to determine pixel color.

Sources: [client/main.cpp:47-87]()

### Memory Management Strategy

The Client implements a sophisticated memory management approach to handle the potentially unlimited size of terrain data:

1. **Node Culling**: Uses frustum culling to avoid processing nodes outside the view
2. **Obsolescence Detection**: Tracks which nodes are no longer needed based on current view
3. **GPU Resource Management**: Unbuffers meshes that are no longer visible
4. **Data Purging**: Removes obsolete bulk data from memory when no longer needed

Sources: [client/main.cpp:299-368]()

---

