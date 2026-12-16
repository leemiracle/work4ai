<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/football · page 4 Game Engine Architecture · fetched 2026-11-24 -->

# Game Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gfootball/dump_to_txt.py](gfootball/dump_to_txt.py)
- [third_party/gfootball_engine/CMakeLists.txt](third_party/gfootball_engine/CMakeLists.txt)
- [third_party/gfootball_engine/src/ai/ai_keyboard.cpp](third_party/gfootball_engine/src/ai/ai_keyboard.cpp)
- [third_party/gfootball_engine/src/base/math/bluntmath.cpp](third_party/gfootball_engine/src/base/math/bluntmath.cpp)
- [third_party/gfootball_engine/src/cmake/backtrace.cpp](third_party/gfootball_engine/src/cmake/backtrace.cpp)
- [third_party/gfootball_engine/src/game_env.cpp](third_party/gfootball_engine/src/game_env.cpp)
- [third_party/gfootball_engine/src/main.cpp](third_party/gfootball_engine/src/main.cpp)
- [third_party/gfootball_engine/src/main.hpp](third_party/gfootball_engine/src/main.hpp)
- [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.cpp](third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.cpp)
- [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.hpp](third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.hpp)

</details>



This document provides a detailed overview of the C++ game engine architecture that powers the Google Research Football (GRF) environment. It covers the core systems, rendering pipeline, physics, and game state management that enable the football simulation. For information about the Python API and environment wrappers, see [Environment API](#3).

## Core Architecture Overview

The GRF game engine is a complex C++ system that provides a realistic football (soccer) simulation environment. It is designed to support reinforcement learning research by providing a customizable, deterministic, and high-performance football simulation.

```mermaid
graph TD
    subgraph "Core Engine Components"
        GameEnv["GameEnv"] --> GameContext["GameContext"]
        GameContext --> GameTask["GameTask"]
        GameTask --> Match["Match"]
        GameContext --> GraphicsSystem["GraphicsSystem"]
        GraphicsSystem --> Renderer3D["OpenGLRenderer3D"]
        GameContext --> Scene2D["Scene2D"]
        GameContext --> Scene3D["Scene3D"]
        
        Match --> Physics["Physics System"]
        Match --> Referee["Referee Logic"]
        Match --> Players["Players & Humanoids"]
        Match --> Ball["Ball"]
    end
    
    subgraph "Resource Management"
        GameContext --> GeometryManager["geometry_manager"]
        GameContext --> SurfaceManager["surface_manager"]
        GameContext --> TextureManager["texture_manager"]
        GameContext --> VerticesManager["vertices_manager"]
    end
    
    subgraph "Controller System"
        GameContext --> Controllers["controllers[]"]
        Controllers --> AIControlledKeyboard["AIControlledKeyboard"]
    end
```

Sources:
- [third_party/gfootball_engine/src/game_env.cpp:94-119]()
- [third_party/gfootball_engine/src/main.hpp:240-286]()

The engine is organized around a hierarchical structure with the `GameEnv` class at the top, which contains a `GameContext` that manages all game resources and systems. The `GameTask` handles the main game loop and contains the `Match` object that implements the football simulation rules, physics, and player behaviors.

## Engine Initialization and Components

```mermaid
sequenceDiagram
    participant GameEnv as "GameEnv"
    participant Context as "GameContext"
    participant Graphics as "GraphicsSystem"
    participant Scene2D as "Scene2D"
    participant Scene3D as "Scene3D"
    participant Game as "GameTask"
    participant Menu as "MenuTask"
    
    GameEnv->>GameEnv: start_game()
    GameEnv->>Context: Create new GameContext
    GameEnv->>Context: run_game(config, render)
    Context->>Graphics: Initialize(render, resolution_x, resolution_y)
    Context->>Scene2D: Create 2D Scene
    Context->>Scene3D: Create 3D Scene
    Context->>Context: Initialize Controllers
    Context->>Game: Create GameTask
    Context->>Menu: Create MenuTask
    GameEnv->>GameEnv: reset(scenario_config)
    GameEnv->>Game: StartMatch()
```

Sources:
- [third_party/gfootball_engine/src/game_env.cpp:93-119]()
- [third_party/gfootball_engine/src/main.cpp:110-162]()

The engine is initialized through the `start_game()` method of `GameEnv`, which creates a new `GameContext` and initializes all necessary systems. The `run_game()` function sets up the graphics system, creates 2D and 3D scenes, initializes controllers, and creates game and menu tasks. Finally, the engine is reset with a specific scenario configuration and the match is started.

## Build System and Library Dependencies

The GRF game engine relies on several external libraries and is built using CMake. The main dependencies include:

- OpenGL for rendering
- SDL2 (with SDL2_image, SDL2_ttf, and SDL2_gfx) for window management and image processing
- Boost (for Python bindings, file system operations, and random number generation)
- Python development libraries

```mermaid
graph TD
    subgraph "Build System"
        CMake["CMakeLists.txt"]
        CMake --> Lib["game library"]
        CMake --> Python["Python Module"]
        
        Lib --> Base["baselib"]
        Lib --> Graphics["systemsgraphicslib"]
        Lib --> Loaders["loaderslib"]
        Lib --> Types["typeslib"]
        Lib --> Scene["scenelib"]
        Lib --> Utils["utilslib"]
        Lib --> GUI["gui2lib"]
        
        Lib --> Blunted["blunted2"]
        Lib --> GameLib["gamelib"]
        Lib --> MenuLib["menulib"]
        Lib --> DataLib["datalib"]
    end
    
    subgraph "External Dependencies"
        OpenGL["OpenGL"]
        SDL["SDL2, SDL2_image, SDL2_ttf, SDL2_gfx"]
        BoostPython["Boost.Python"]
        BoostOther["Boost.Filesystem, Boost.System, Boost.Thread"]
    end
    
    Lib --> OpenGL
    Lib --> SDL
    Python --> BoostPython
    Lib --> BoostOther
```

Sources:
- [third_party/gfootball_engine/CMakeLists.txt:135-173]()

The engine is structured as a collection of static libraries that are combined into a single shared library. This design allows for modular development and easier maintenance of the codebase.

## Rendering System Architecture

The rendering system is built around the `OpenGLRenderer3D` class, which provides a modern OpenGL-based rendering pipeline. It supports both on-screen rendering (using SDL) and off-screen rendering (using EGL on Linux).

```mermaid
graph TD
    subgraph "Rendering Pipeline"
        Renderer["OpenGLRenderer3D"]
        Renderer --> Context["CreateContext()"]
        Context --> SDL["CreateContextSdl()"]
        Context --> EGL["CreateContextEgl()"]
        
        Renderer --> Shader["LoadShader()"]
        Renderer --> Buffer["CreateVertexBuffer()"]
        Renderer --> Texture["CreateTexture()"]
        Renderer --> FrameBuffer["CreateFrameBuffer()"]
        
        Renderer --> Views["Views[]"]
        Views --> GBuffer["G-Buffer"]
        Views --> AccumBuffer["Accumulation Buffer"]
        
        Renderer --> RenderVertexBuffer["RenderVertexBuffer()"]
        Renderer --> RenderLights["RenderLights()"]
        Renderer --> RenderOverlay["RenderOverlay2D()"]
        
        RenderVertexBuffer --> SwapBuffers["SwapBuffers()"]
    end
```

Sources:
- [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.hpp:28-162]()
- [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.cpp:378-583]()

The renderer supports modern rendering techniques such as deferred shading with G-Buffers, post-processing, and multi-pass rendering. It also provides abstractions for vertex buffers, textures, and frame buffers to simplify the rendering code.

### Rendering Process

```mermaid
sequenceDiagram
    participant GameEnv as "GameEnv"
    participant Task as "gameTask"
    participant Graphics as "graphicsSystem"
    participant Renderer as "OpenGLRenderer3D"
    
    GameEnv->>GameEnv: render(swap_buffer)
    GameEnv->>Task: PrepareRender()
    GameEnv->>Graphics: GetTask()->Render(swap_buffer)
    Graphics->>Renderer: BindFrameBuffer() (G-Buffer)
    Graphics->>Renderer: RenderVertexBuffer() (Geometry Pass)
    Graphics->>Renderer: BindFrameBuffer() (Accumulation Buffer)
    Graphics->>Renderer: RenderLights() (Lighting Pass)
    Graphics->>Renderer: BindFrameBuffer(0) (Final Pass)
    Graphics->>Renderer: RenderOverlay2D() (UI Elements)
    Renderer->>Renderer: SwapBuffers()
```

Sources:
- [third_party/gfootball_engine/src/game_env.cpp:358-363]()
- [third_party/gfootball_engine/src/systems/graphics/rendering/opengl_renderer3d.cpp:80-139]()

The rendering process follows a deferred shading approach with multiple passes:
1. Geometry pass: Renders scene geometry to G-Buffers
2. Lighting pass: Applies lighting to the G-Buffers and stores results in accumulation buffer
3. Final pass: Combines everything and applies post-processing
4. Overlay pass: Renders 2D UI elements on top

## Game State Management

The game state is managed through a hierarchical structure of objects, with `GameEnv` at the top level. State synchronization between the Python layer and C++ engine is handled through serialization mechanisms.

```mermaid
graph TD
    subgraph "Game State Components"
        GameEnv["GameEnv"]
        GameEnv --> GameContext["GameContext"]
        GameEnv --> ScenarioConfig["scenario_config"]
        GameEnv --> GameConfig["game_config"]
        
        GameContext --> Step["step"]
        GameContext --> RNG["rng (deterministic)"]
        GameContext --> RNGNonDet["rng_non_deterministic"]
        
        GameEnv --> EnvState["EnvState"]
        EnvState --> GetState["GetState()"]
        EnvState --> SetState["SetState()"]
        EnvState --> ProcessState["ProcessState()"]
    end
```

Sources:
- [third_party/gfootball_engine/src/game_env.cpp:283-302]()
- [third_party/gfootball_engine/src/main.hpp:63-231]()
- [third_party/gfootball_engine/src/main.cpp:216-235]()

The engine provides mechanisms for saving and loading the complete game state, allowing for deterministic replay and analysis of gameplay. The state includes all necessary information about player positions, ball state, game score, and other relevant data.

## Controllers and Input System

The input system is based on the `AIControlledKeyboard` class, which provides an interface for controlling players through programmatic inputs. This allows both human and AI control of players.

```mermaid
graph TD
    subgraph "Controller System"
        AIControlledKeyboard["AIControlledKeyboard"]
        AIControlledKeyboard --> Buttons["buttons_pressed_[]"]
        AIControlledKeyboard --> Direction["direction_"]
        AIControlledKeyboard --> Mirror["mirror"]
        AIControlledKeyboard --> Disabled["disabled_"]
        
        Actions["GameEnv::action()"]
        Actions --> SetDirection["SetDirection()"]
        Actions --> SetButton["SetButton()"]
        Actions --> SetDisabled["SetDisabled()"]
        
        StickyActions["GameEnv::sticky_action_state()"]
        StickyActions --> GetButton["GetButton()"]
        StickyActions --> GetOriginalDirection["GetOriginalDirection()"]
    end
```

Sources:
- [third_party/gfootball_engine/src/ai/ai_keyboard.cpp:16-88]()
- [third_party/gfootball_engine/src/game_env.cpp:135-281]()

The controller system supports various actions such as movement, passing, shooting, and special actions like sliding tackles. The system is designed to be flexible, allowing for both "sticky" actions (that remain active until explicitly disabled) and "non-sticky" actions (that are active for a single frame).

## Physics and Simulation Step

The engine's simulation is updated through discrete steps, with each environment step consisting of multiple physics steps to ensure smooth and realistic simulation.

```mermaid
sequenceDiagram
    participant Env as "GameEnv"
    participant Context as "GameContext"
    participant GameTask as "gameTask"
    participant Match as "Match"
    
    Env->>Env: step()
    Note over Env: Calculate steps_to_do based on physics_steps_per_frame
    loop For each physics step
        Env->>Env: do_step(1)
        Env->>GameTask: ProcessPhase()
        GameTask->>Match: Update Physics & Game State
        
        alt Render current step (based on real_time)
            Env->>Env: render()
        end
    end
    
    alt Match IsInPlay
        Env->>Context: context->step++
        Env->>Controllers: ResetNotSticky()
    end
```

Sources:
- [third_party/gfootball_engine/src/game_env.cpp:32-41]()
- [third_party/gfootball_engine/src/game_env.cpp:304-349]()

The simulation is advanced in small time steps, with physics calculations performed for each step. In real-time mode, the engine adjusts the number of rendered frames based on performance to maintain a consistent simulation speed.

## Error Handling and Debugging

The engine includes a stacktrace system for debugging and error reporting, which helps identify issues in the C++ code when crashes occur.

```mermaid
graph TD
    subgraph "Error Handling"
        Stacktrace["install_stacktrace()"]
        Stacktrace --> SignalHandler["signal(SIGSEGV, handler)"]
        SignalHandler --> PrintStacktrace["print_stacktrace()"]
        
        Validation["DoValidation()"]
        Validation --> Tracker["tracker.verify()"]
        Tracker --> VerifySnapshot["verify_snapshot()"]
    end
```

Sources:
- [third_party/gfootball_engine/src/cmake/backtrace.cpp:14-41]()
- [third_party/gfootball_engine/src/main.cpp:51-56]()
- [third_party/gfootball_engine/src/main.cpp:188-214]()

The engine also provides a validation system that can be enabled for debugging purposes. When enabled, it verifies that the simulation steps are deterministic and consistent, which is crucial for reinforcement learning applications.

## Integration with Python

The game engine is exposed to Python through Boost.Python bindings, allowing it to be used as a reinforcement learning environment. The Python interface provides methods for controlling players, observing the game state, and managing the simulation.

```mermaid
graph TD
    subgraph "Python Integration"
        BoostPython["Boost.Python"]
        BoostPython --> GameEnvBindings["GameEnv Python Bindings"]
        
        GameEnvBindings --> StartGame["start_game()"]
        GameEnvBindings --> Reset["reset()"]
        GameEnvBindings --> Step["step()"]
        GameEnvBindings --> Action["action()"]
        GameEnvBindings --> GetInfo["get_info()"]
        GameEnvBindings --> GetFrame["get_frame()"]
        GameEnvBindings --> GetState["get_state()"]
        GameEnvBindings --> SetState["set_state()"]
    end
```

Sources:
- [third_party/gfootball_engine/CMakeLists.txt:103-124]()
- [third_party/gfootball_engine/src/game_env.cpp:64-303]()

These bindings allow the C++ engine to be controlled from Python, enabling researchers to use familiar machine learning frameworks with the football simulation.

## Conclusion

The Google Research Football game engine is a sophisticated system designed for reinforcement learning research. Its architecture balances performance, realism, and flexibility, making it suitable for a wide range of research applications. The engine's modular design and deterministic simulation capabilities are particularly valuable for machine learning experiments, allowing researchers to focus on algorithm development rather than environment implementation details.

---

