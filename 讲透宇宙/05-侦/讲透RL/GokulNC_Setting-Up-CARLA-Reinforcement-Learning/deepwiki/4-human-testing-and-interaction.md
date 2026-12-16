<!-- source: DeepWiki mcp.deepwiki.com · repo GokulNC/Setting-Up-CARLA-Reinforcement-Learning · page 4 Human Testing and Interaction · fetched 2026-12-07 -->

# Human Testing and Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Environment/renderer.py](Environment/renderer.py)
- [human_play.py](human_play.py)

</details>



This document covers the human interface components that enable manual testing and debugging of the CARLA reinforcement learning environment. The system provides keyboard-based vehicle control and visual feedback through camera rendering, allowing developers to manually drive the vehicle and observe the simulation state.

For information about the core environment interface, see [Core Environment System](#3). For configuration of camera sensors and visual settings, see [Configuration System](#5.1).

## Overview

The human testing interface consists of two main components:

- **Manual Control System** (`human_play.py`) - Provides keyboard-based vehicle control with real-time input handling
- **Rendering System** (`Environment/renderer.py`) - Displays camera feeds and sensor data using pygame

These components work together to enable human operators to interact directly with the CARLA simulation environment for testing, debugging, and data collection purposes.

## Manual Control System

The manual control system is implemented in `human_play.py`, which provides a complete interface for human operators to control the vehicle using keyboard input. The system uses a multi-threaded architecture to handle real-time input processing while maintaining the simulation loop.

### Control Architecture

```mermaid
graph TB
    subgraph "Human Control Thread"
        KL["keyboard.Listener"] --> OP["on_press()"]
        KL --> OR["on_release()"]
        OP --> GA["global action"]
        OR --> GA
    end
    
    subgraph "Main Simulation Thread" 
        ML["Main Loop"] --> AM["action_map lookup"]
        AM --> ES["env.step()"]
        ES --> RW["reward calculation"]
        RW --> ER["episode reset"]
    end
    
    subgraph "Global State"
        GA --> GAR["action [0.0, 0.0]"]
        RST["reset flag"] --> ER
        TR["total_reward"] --> RW
    end
    
    subgraph "Action Mapping System"
        AM --> AC0["0: (0.0, 0.0) - No Action"]
        AM --> AC1["1: (0.0, -0.5) - Left"]
        AM --> AC2["2: (0.0, 0.5) - Right"] 
        AM --> AC3["3: (1.0, 0.0) - Accelerate"]
        AM --> AC4["4: (-0.5, 0.0) - Brake"]
        AM --> AC5["5: (1.0, -0.5) - Accel + Left"]
        AM --> AC6["6: (1.0, 0.5) - Accel + Right"]
        AM --> AC7["7: (-0.5, -0.5) - Brake + Left"]
        AM --> AC8["8: (-0.5, 0.5) - Brake + Right"]
    end
    
    GAR -.-> AM
    
    style KL fill:#f9f9f9
    style ES fill:#e8f4f8
    style AM fill:#fff2e8
```

Sources: [human_play.py:41-63](), [human_play.py:20-30]()

### Keyboard Input Handling

The system uses the `pynput` library to capture keyboard events in a separate thread. Input handling is implemented through event callbacks that modify global state variables:

| Key | Action | Effect |
|-----|--------|---------|
| Up Arrow | Accelerate | Sets `action[0] = gas_strength` (1.0) |
| Down Arrow | Brake | Sets `action[0] = brake_strength` (-0.5) |
| Left Arrow | Steer Left | Sets `action[1] = -steering_strength` (-0.5) |
| Right Arrow | Steer Right | Sets `action[1] = steering_strength` (0.5) |
| Spacebar | Reset Episode | Sets `reset = True` |

The key press and release handlers maintain smooth control by setting action values on press and resetting them to 0.0 on release.

Sources: [human_play.py:45-51](), [human_play.py:53-57]()

### Action Mapping System

The control system maps continuous action values to discrete action indices using a bidirectional mapping system:

```mermaid
graph LR
    subgraph "Continuous Actions"
        CA["action = [throttle, steering]<br/>Range: [-0.5 to 1.0, -0.5 to 0.5]"]
    end
    
    subgraph "Discrete Action Space"
        D0["0: (0.0, 0.0)"]
        D1["1: (0.0, -0.5)"] 
        D2["2: (0.0, 0.5)"]
        D3["3: (1.0, 0.0)"]
        D4["4: (-0.5, 0.0)"]
        D5["5: (1.0, -0.5)"]
        D6["6: (1.0, 0.5)"]
        D7["7: (-0.5, -0.5)"]
        D8["8: (-0.5, 0.5)"]
    end
    
    subgraph "Environment Interface"
        ES["env.step(action_index)"]
        CEW["CarlaEnvironmentWrapper"]
    end
    
    CA --> AM["action_map[tuple(action)]"]
    AM --> D0
    AM --> D1 
    AM --> D2
    AM --> D3
    AM --> D4
    AM --> D5
    AM --> D6
    AM --> D7
    AM --> D8
    
    D0 --> ES
    D1 --> ES
    D2 --> ES
    D3 --> ES
    D4 --> ES
    D5 --> ES
    D6 --> ES
    D7 --> ES
    D8 --> ES
    
    ES --> CEW
```

Sources: [human_play.py:20-30](), [human_play.py:89]()

### Frame Processing and Performance

The system implements frame skipping to balance responsiveness with computational efficiency:

- **Frame Skip**: Configurable number of simulation steps per human input (default: 5)
- **Debug Logging**: Optional FPS monitoring and action logging for performance analysis
- **Reward Tracking**: Accumulates episode rewards and displays totals on episode completion

Sources: [human_play.py:32](), [human_play.py:87-95](), [human_play.py:36-39]()

## Rendering and Visualization System

The `Renderer` class provides pygame-based visualization capabilities for displaying camera feeds and sensor data from the CARLA simulation. It supports real-time display of RGB, depth, and segmentation images with automatic scaling and normalization.

### Renderer Architecture

```mermaid
graph TB
    subgraph "Renderer Class Components"
        RC["Renderer()"] --> CS["create_screen()"]
        RC --> RI["render_image()"]
        RC --> NI["normalize_image()"]
        RC --> GE["get_events()"]
    end
    
    subgraph "Pygame Integration"
        CS --> PD["pygame.display.set_mode()"]
        RI --> PS["pygame.surfarray.make_surface()"]
        PS --> PT["pygame.transform.scale()"]
        GE --> PE["pygame.event.get()"]
    end
    
    subgraph "Image Processing Pipeline"
        IMG["Input Image<br/>[H, W, C] or [H, W]"] --> NI
        NI --> NORM["Normalized [0-255]"]
        NORM --> RI
        RI --> SURF["pygame Surface"]
        SURF --> DISP["Display Window"]
    end
    
    subgraph "Event System" 
        PE --> KD["KEYDOWN events"]
        PE --> KU["KEYUP events"] 
        PE --> QU["QUIT events"]
        KD --> ESC["ESC -> close()"]
        QU --> CL["Window close"]
    end
    
    style IMG fill:#f9f9f9
    style DISP fill:#e8f4f8
    style RC fill:#fff2e8
```

Sources: [Environment/renderer.py:6-14](), [Environment/renderer.py:37-54](), [Environment/renderer.py:56-71]()

### Image Processing Pipeline

The renderer handles multiple image formats and applies automatic normalization and scaling:

**Supported Input Formats:**
- Grayscale images `[H, W]`
- Color images with channels-first `[3, H, W]` or `[1, H, W]`
- Color images with channels-last `[H, W, 3]`

**Processing Steps:**
1. **Normalization**: Values scaled to 0-255 range using min-max scaling
2. **Channel Management**: Grayscale converted to 3-channel RGB, channels reordered as needed
3. **Surface Creation**: NumPy array converted to pygame surface with axis swapping
4. **Scaling**: Image scaled to match window dimensions

Sources: [Environment/renderer.py:28-35](), [Environment/renderer.py:44-52]()

### Window Management

The renderer provides complete window lifecycle management:

| Method | Purpose | Implementation |
|--------|---------|---------------|
| `create_screen()` | Initialize pygame window | Sets display mode, caption, and opens window |
| `render_image()` | Display processed image | Handles image pipeline and screen updates |
| `get_events()` | Process window events | Handles keyboard input and window closing |
| `close()` | Clean shutdown | Sets closed flag and calls `pygame.quit()` |

The event system captures ESC key presses and window close events for graceful shutdown.

Sources: [Environment/renderer.py:16-26](), [Environment/renderer.py:81-87]()

## Integration with CarlaEnvironmentWrapper

The human testing components integrate with the main environment through shared interfaces and optional rendering capabilities:

```mermaid
graph TB
    subgraph "Human Interface Layer"
        HP["human_play.py"] --> KI["Keyboard Input Thread"]
        HP --> ML["Main Control Loop"]
    end
    
    subgraph "Environment Layer"
        CEW["CarlaEnvironmentWrapper"] --> SR["step() / reset()"]
        CEW --> RS["Renderer Support"]
        RS --> R["Renderer()"]
    end
    
    subgraph "CARLA Integration"
        SR --> CS["CARLA Client"]
        CS --> SENS["Camera Sensors"]
        SENS --> RGB["RGB Camera"]
        SENS --> DEP["Depth Camera"] 
        SENS --> SEG["Segmentation Camera"]
    end
    
    subgraph "Data Flow"
        KI --> GA["Global Action State"]
        ML --> AM["Action Mapping"]
        AM --> SR
        
        RGB --> R
        DEP --> R
        SEG --> R
        
        R --> DISP["pygame Display"]
    end
    
    style HP fill:#f3e5f5
    style CEW fill:#e1f5fe  
    style R fill:#fff3e0
```

Sources: [human_play.py:67](), [human_play.py:89](), [Environment/renderer.py:37-54]()

### Environment Configuration for Human Testing

The human testing script configures the environment with specific settings optimized for interactive use:

- **Rendering**: Disabled by default (`is_render_enabled=False`) for performance
- **Cameras**: Multi-modal sensor setup `['SceneFinal', 'Depth', 'SemanticSegmentation']`
- **Offscreen Mode**: Disabled (`run_offscreen=False`) to allow window display
- **Speedup Steps**: Configured for responsiveness (`num_speedup_steps = 10`)
- **Screen Saving**: Optional screenshot capture disabled by default

Sources: [human_play.py:67]()

Human Testing and Interaction

Human Testing and Interaction provides the interface layer between human operators and the CARLA simulation environment, enabling manual control for testing, debugging, and demonstration purposes through keyboard input and real-time visual feedback.

---

