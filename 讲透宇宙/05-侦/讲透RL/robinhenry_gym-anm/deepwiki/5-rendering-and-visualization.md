<!-- source: DeepWiki mcp.deepwiki.com · repo robinhenry/gym-anm · page 5 Rendering and Visualization · fetched 2026-12-07 -->

# Rendering and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/topics/quickstart.rst](docs/source/topics/quickstart.rst)
- [gym_anm/envs/anm6_env/anm6.py](gym_anm/envs/anm6_env/anm6.py)
- [gym_anm/envs/anm6_env/rendering/index.html](gym_anm/envs/anm6_env/rendering/index.html)
- [gym_anm/envs/anm6_env/rendering/py/rendering.py](gym_anm/envs/anm6_env/rendering/py/rendering.py)
- [gym_anm/envs/anm6_env/rendering/py/servers.py](gym_anm/envs/anm6_env/rendering/py/servers.py)

</details>



## Purpose and Scope

This page documents the rendering and visualization system in the `gym-anm` framework. The system provides a web-based visualization of the power grid state during the interaction between an agent and an environment. It allows users to observe changes in the distribution network's state in real-time, including power flows, bus voltages, device operation, and constraints.

The visualization system consists of server-side components that run in parallel with the environment simulation and a client-side web interface that displays the network state graphically.

## System Architecture

The rendering system in `gym-anm` follows a client-server architecture where the environment (server) communicates with a web browser (client) to visualize the state of the power grid.

### Architecture Diagram

```mermaid
graph TD
    subgraph "Environment Process"
        ANMEnv["ANMEnv / ANM6 Class"]
        Render["Rendering Module"]
        WSServer["WebSocket Server"]
        HTTPServer["HTTP Server"]
    end
    
    subgraph "Browser Process"
        Browser["Web Browser"]
        HTMLPage["HTML/CSS/JS Frontend"]
        SVG["SVG Network Visualization"]
        JS["JavaScript Handlers"]
    end
    
    ANMEnv -- "calls" --> Render
    Render -- "starts/updates" --> WSServer
    Render -- "starts" --> HTTPServer
    WSServer -- "sends state data" --> JS
    HTTPServer -- "serves" --> HTMLPage
    HTMLPage -- "includes" --> SVG
    JS -- "updates" --> SVG
    Browser -- "loads" --> HTMLPage
```

Sources: [gym_anm/envs/anm6_env/rendering/py/rendering.py:11-107](), [gym_anm/envs/anm6_env/rendering/py/servers.py:14-197](), [gym_anm/envs/anm6_env/anm6.py:46-112]()

### Communication Flow

```mermaid
sequenceDiagram
    participant Env as ANMEnv/ANM6
    participant Rendering as rendering module
    participant HTTP as HttpServer
    participant WS as WsServer
    participant Browser

    Env->>Env: render() called
    Env->>Rendering: _init_render()
    Rendering->>HTTP: create HttpServer
    Rendering->>WS: create WsServer
    Rendering->>Browser: open browser window
    Rendering->>WS: send init message
    WS-->>Browser: init message
    
    loop Each render() call
        Env->>Rendering: _update_render()
        Rendering->>WS: update() with current state
        WS-->>Browser: state update message
        Browser->>Browser: update visualization
    end
    
    Env->>Rendering: close()
    Rendering->>HTTP: terminate process
    Rendering->>WS: terminate process
```

Sources: [gym_anm/envs/anm6_env/anm6.py:46-238](), [gym_anm/envs/anm6_env/rendering/py/rendering.py:12-165]()

## Key Components

### Server-Side Components

#### 1. HTTP Server

The `HttpServer` class starts an HTTP server to serve static content (HTML, CSS, JavaScript, SVG files) for the visualization:

- Runs in a separate process to avoid blocking the environment execution
- Uses the Python `http.server` module
- Serves content from the `gym_anm/envs/anm6_env/rendering` directory

```mermaid
classDiagram
    class HttpServer {
        +HOST: str
        +PORT: int
        +address: str
        +process: Process
        +__init__()
        -_start_http_process()
        -_start_http_server()
    }
```

Sources: [gym_anm/envs/anm6_env/rendering/py/servers.py:144-197]()

#### 2. WebSocket Server

The `WsServer` class starts a WebSocket server for real-time bidirectional communication between the environment and the browser:

- Runs in a separate process
- Handles client connections and message passing
- Broadcasts state updates to all connected clients

```mermaid
classDiagram
    class WsServer {
        +HOST: str
        +PORT: int
        +address: str
        +clients: dict
        +init_message: str
        +init_client: dict
        +process: Process
        +__init__()
        -_start_process()
        -_start_server()
        +new_client()
        +msg_received()
        +client_left()
    }
```

Sources: [gym_anm/envs/anm6_env/rendering/py/servers.py:14-143]()

#### 3. Rendering Module

The rendering module provides the main functions to start, update, and close the visualization:

- `start()`: Initializes the servers, opens a browser window, and sends the initial setup data
- `update()`: Sends updated state information to the browser via WebSocket
- `close()`: Terminates the server processes
- `write_html()`: Generates the HTML file for the visualization

Sources: [gym_anm/envs/anm6_env/rendering/py/rendering.py:12-222]()

### Client-Side Components

The client-side consists of HTML, CSS, and JavaScript files that render the power grid state:

1. **HTML Structure** (`index.html`): Defines the basic page structure and loads necessary scripts and styles
2. **CSS Styles**: Provides styling for the visualization
3. **JavaScript Modules**:
   - `init.js`: Initializes the visualization and WebSocket connection
   - `devices.js`: Handles device-specific rendering
   - `graph.js`: Updates graphs for power flows, voltages, etc.
   - `dateTime.js`: Updates the date/time display
   - `reward.js`: Visualizes reward components
   - `text.js`: Updates text elements in the visualization
4. **SVG Network Diagram**: Visual representation of the power grid topology

Sources: [gym_anm/envs/anm6_env/rendering/index.html:1-27](), [gym_anm/envs/anm6_env/rendering/py/rendering.py:184-222]()

## Using the Rendering System

### Enabling Rendering

Rendering is built into the environment classes that inherit from `ANM6`. To enable rendering:

```python
import gymnasium as gym
import time

env = gym.make('gym_anm:ANM6Easy-v0')
obs, _ = env.reset()

for i in range(100):
    action = env.action_space.sample()
    obs, reward, terminated, truncated, info = env.step(action)
    env.render()  # This enables and updates the visualization
    time.sleep(0.5)  # Add delay to make visualization easier to follow

env.close()  # This closes the rendering servers
```

Sources: [docs/source/topics/quickstart.rst:1-34]()

### Render Method Parameters

The `render()` method accepts two parameters:

1. `mode`: Currently only supports `"human"` (renders in a browser window)
2. `skip_frames`: Controls how often the visualization updates (e.g., `skip_frames=3` updates every 4 calls)

```python
env.render(mode="human", skip_frames=3)
```

Note that setting `skip_frames` to a non-zero value can make the visualization easier to follow, as the state changes might be too fast to observe otherwise.

Sources: [gym_anm/envs/anm6_env/anm6.py:46-95]()

## Implementation Details

### Initialization Process

When `render()` is first called, the following steps occur:

1. The render mode is set and the frame skip counter is initialized
2. The `_init_render()` method is called to set up the visualization
3. The HTTP and WebSocket servers are started in separate processes
4. The HTML file for the visualization is generated
5. A browser window is opened with the visualization URL
6. An initialization message with network specifications is sent to the browser

Sources: [gym_anm/envs/anm6_env/anm6.py:148-187]()

### Update Process

When `render()` is called after initialization:

1. The frame skip counter is updated
2. If it's time to update the visualization (based on `skip_frames`):
   - The current state information is gathered from the simulator
   - The `_update_render()` method sends this information to the WebSocket server
   - The browser receives the update and refreshes the visualization

Sources: [gym_anm/envs/anm6_env/anm6.py:96-111](), [gym_anm/envs/anm6_env/anm6.py:189-227]()

### Data Format

The data sent to the browser consists of JSON messages with the following information:

1. **Initialization data**:
   - Device types
   - Power limits (P, Q)
   - Line ratings
   - Voltage bounds
   - Battery capacity limits
   - Reward scaling information
   - Environment title

2. **Update data**:
   - Current date and time
   - Year count
   - Real power injections (P)
   - Reactive power injections (Q)
   - Line flows (S)
   - Battery state of charge (SOC)
   - Potential renewable generation
   - Bus voltage magnitudes
   - Reward components
   - Network convergence status

Sources: [gym_anm/envs/anm6_env/rendering/py/rendering.py:88-158]()

### Closing the Rendering

When `close()` is called on the environment:

1. Both the HTTP and WebSocket server processes are terminated
2. The render mode is reset to None

Sources: [gym_anm/envs/anm6_env/anm6.py:229-239]()

## Integration with Environment Classes

The rendering system is integrated into the `ANM6` environment class, which serves as the base for specific environment implementations like `ANM6Easy`. The class handles:

1. Storing and updating the date/time for rendering purposes
2. Tracking the year count for long-running simulations
3. Maintaining rendering state between environment resets
4. Converting simulator state into a format suitable for visualization

Sources: [gym_anm/envs/anm6_env/anm6.py:30-44](), [gym_anm/envs/anm6_env/anm6.py:113-141]()

## Summary

The rendering and visualization system in `gym-anm` provides a way to observe the state of the power grid during environment interactions. It uses a client-server architecture with HTTP and WebSocket servers to communicate between the environment and a web-based visualization. The system is designed to:

1. Run in parallel with the environment without blocking simulation
2. Provide real-time updates of the network state
3. Allow control over update frequency for better human comprehension
4. Display key metrics such as power flows, voltage levels, device states, and rewards

This visualization capability is particularly valuable for debugging, understanding agent behavior, and presentations or demonstrations of reinforcement learning algorithms for power grid control.

---

