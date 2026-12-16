<!-- source: DeepWiki mcp.deepwiki.com · repo rl-tools/raptor · extra page l2f Simulator Integration · fetched 2026-12-07 -->

# l2f Simulator Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/logo.svg](media/logo.svg)

</details>



This document covers the integration of the Raptor foundation policy with the l2f simulator, including vectorized environment operations and UI server visualization. For integrating Raptor with your own custom simulator, see [Custom Simulator Integration](#3.1.1). For the general Python API reference, see [Python API](#3.1).

## Purpose and Scope

The l2f simulator is the physics environment used to train the Raptor foundation policy. This integration enables:

- **Vectorized simulation**: Running multiple parallel environments for efficient evaluation
- **Real-time visualization**: WebSocket-based 3D rendering through the `ui-server` component
- **Demonstration and testing**: Visualizing policy behavior with realistic physics
- **Research workflows**: Evaluating policy performance across multiple dynamic configurations simultaneously

---

## System Overview

The l2f integration consists of three main components that work together to provide simulation and visualization capabilities:

**Component Architecture**

```mermaid
graph TB
    subgraph "Python Process"
        Policy["Raptor Policy<br/>foundation_policy.Raptor"]
        L2FDevice["l2f.Device<br/>Computation Backend"]
        VectorEnv["vector.VectorEnvironment<br/>N_ENVIRONMENTS parallel sims"]
        VectorParams["vector.VectorParameters<br/>Dynamics configurations"]
        VectorState["vector.VectorState<br/>Position, velocity, orientation"]
        VectorRng["vector.VectorRng<br/>Random number generator"]
    end
    
    subgraph "UI Server Process"
        UIServer["ui-server<br/>localhost:13337"]
        WebSocket["WebSocket Endpoint<br/>/backend"]
    end
    
    subgraph "Web Browser"
        ThreeJS["3D Visualization<br/>Three.js rendering"]
    end
    
    Policy -->|"evaluate_step(observation)"| Policy
    VectorEnv -->|"vector.observe()"| Policy
    Policy -->|"action"| VectorEnv
    VectorEnv -->|"vector.step()"| VectorState
    VectorRng -->|"sample_initial_state()"| VectorState
    VectorRng -->|"sample_initial_parameters()"| VectorParams
    L2FDevice -->|"manages"| VectorEnv
    VectorState -->|"vector.set_state_action_message()"| WebSocket
    VectorParams -->|"vector.set_parameters_message()"| WebSocket
    WebSocket -->|"JSON over WebSocket"| UIServer
    UIServer -->|"renders"| ThreeJS
    
    style Policy fill:#e1f5ff
    style VectorEnv fill:#fff4e1
    style UIServer fill:#c8e6c9
```

Sources: [README.md:39-114]()

---

## Installation Requirements

The l2f integration requires three Python packages with specific version constraints:

| Package | Version | Purpose |
|---------|---------|---------|
| `l2f` | 2.0.18 | Physics simulator with vectorized operations |
| `ui-server` | 0.0.13 | WebSocket server for 3D visualization |
| `foundation-policy` | 1.0.1 | Raptor policy implementation |

Installation command:
```bash
pip install l2f==2.0.18 ui-server==0.0.13 foundation-policy==1.0.1
```

After installation, start the UI server in a separate terminal:
```bash
ui-server
```

The server will listen on [http://localhost:13337](http://localhost:13337). Open this URL in a web browser to view the 3D visualization.

Sources: [README.md:41-47]()

---

## Core Components and Initialization

**Initialization Sequence Diagram**

```mermaid
sequenceDiagram
    participant Script as "Python Script"
    participant Device as "l2f.Device"
    participant RNG as "VectorRng"
    participant Env as "VectorEnvironment"
    participant Params as "VectorParameters"
    participant State as "VectorState"
    
    Script->>Device: device = l2f.Device()
    Script->>RNG: rng = vector.VectorRng()
    Script->>Env: env = vector.VectorEnvironment()
    Script->>Params: params = vector.VectorParameters()
    Script->>State: state = vector.VectorState()
    
    Script->>RNG: vector.initialize_rng(device, rng, seed=0)
    Script->>Env: vector.initialize_environment(device, env)
    Script->>Params: vector.sample_initial_parameters(device, env, params, rng)
    Note over Params: Samples dynamics parameters<br/>(mass, inertia, drag, etc.)
    Script->>State: vector.sample_initial_state(device, env, params, state, rng)
    Note over State: Samples initial position,<br/>velocity, orientation
```

### Component Descriptions

**`l2f.Device`**
- Manages computation backend (CPU/CUDA)
- Coordinates memory allocation for vectorized operations
- Referenced in all vector operations as the first parameter

**`vector.VectorRng`**
- Random number generator for reproducible simulations
- Initialized with seed value for deterministic behavior
- Used in `sample_initial_parameters()` and `sample_initial_state()`

**`vector.VectorEnvironment`**
- Container for `N_ENVIRONMENTS` parallel simulation instances
- Default configuration: 8 parallel environments (vector8)
- Provides `OBSERVATION_DIM` constant (value: 22)

**`vector.VectorParameters`**
- Stores dynamics parameters for each environment
- Includes: mass, inertia tensor, drag coefficients, motor characteristics
- Sampled from distributions defined during training

**`vector.VectorState`**
- Tracks state for all parallel environments
- Contains: position (3D), orientation (rotation matrix), linear velocity (3D), angular velocity (3D)
- Updated by `vector.step()` on each simulation tick

Sources: [README.md:57-70]()

---

## Vectorization Architecture

The l2f simulator uses vectorized operations to efficiently run multiple parallel environments. The most common configuration is `vector8`, which runs 8 simultaneous simulations.

**Vectorization Data Flow**

```mermaid
graph LR
    subgraph "Input Arrays"
        Obs["observation<br/>shape: (8, 22)<br/>numpy array"]
    end
    
    subgraph "Policy Processing"
        RaptorEval["policy.evaluate_step()"]
    end
    
    subgraph "Output Arrays"
        Act["action<br/>shape: (8, 4)<br/>motor commands"]
    end
    
    subgraph "Parallel Environments"
        Env0["Environment 0"]
        Env1["Environment 1"]
        Env2["Environment 2"]
        Env3["Environment 3"]
        Env4["Environment 4"]
        Env5["Environment 5"]
        Env6["Environment 6"]
        Env7["Environment 7"]
    end
    
    Obs -->|"batch input"| RaptorEval
    RaptorEval -->|"batch output"| Act
    
    Act -->|"action[0]"| Env0
    Act -->|"action[1]"| Env1
    Act -->|"action[2]"| Env2
    Act -->|"action[3]"| Env3
    Act -->|"action[4]"| Env4
    Act -->|"action[5]"| Env5
    Act -->|"action[6]"| Env6
    Act -->|"action[7]"| Env7
```

**Key Arrays**

| Array Name | Shape | Data Type | Purpose |
|------------|-------|-----------|---------|
| `observation` | `(8, 22)` | `float32` | Input observations for all environments |
| `action` | `(8, 4)` | `float32` | Motor commands output by policy |
| `state.states` | List of 8 `State` objects | Struct | Individual state for each environment |

**Important Note**: The observation array from `vector.observe()` has shape `(env.N_ENVIRONMENTS, env.OBSERVATION_DIM)`. However, when calling `policy.evaluate_step()`, only the first 22 dimensions are used: `policy.evaluate_step(observation[:, :22])`, as the full observation may include additional context that the policy doesn't consume.

Sources: [README.md:64, 106]()

---

## WebSocket Communication Protocol

The UI server communicates via WebSocket on port 13337 to provide real-time 3D visualization.

**WebSocket Message Flow**

```mermaid
sequenceDiagram
    participant Script as "Python Script"
    participant WS as "WebSocket<br/>ws://localhost:13337/backend"
    participant Server as "ui-server"
    participant Browser as "Web Browser"
    
    Script->>WS: connect()
    WS->>Script: handshake message (JSON)
    Note over Script: Extract namespace from handshake
    Script->>Script: ui.ns = namespace
    
    Script->>WS: set_ui_message(device, env, ui)
    Note over WS,Server: UI configuration
    Script->>WS: set_parameters_message(device, env, params, ui)
    Note over WS,Server: Dynamics parameters + 3D model
    
    loop Every Simulation Step
        Script->>Script: vector.observe() → observation
        Script->>Script: policy.evaluate_step() → action
        Script->>Script: vector.step() → next_state
        Script->>WS: set_state_action_message(device, env, params, ui, state, action)
        WS->>Server: State + action JSON
        Server->>Browser: Render update
        Script->>Script: await asyncio.sleep(dts[-1])
    end
```

### Message Types

**1. Handshake Message (Received)**
- Direction: Server → Client
- Contains: `{"channel": "handshake", "data": {"namespace": "..."}}`
- Purpose: Establish namespace for subsequent communication

**2. UI Configuration Message (Sent)**
- Function: `vector.set_ui_message(device, env, ui)`
- Purpose: Initialize UI settings and rendering parameters

**3. Parameters Message (Sent)**
- Function: `vector.set_parameters_message(device, env, params, ui)`
- Purpose: Send dynamics parameters and 3D model configuration
- Can be customized with `configure_3d_model()` helper

**4. State-Action Message (Sent)**
- Function: `vector.set_state_action_message(device, env, params, ui, state, action)`
- Purpose: Update quadrotor positions, orientations, and motor states
- Sent at simulation rate (typically 100 Hz with time scaling)

Sources: [README.md:81-110]()

---

## Complete Integration Example

**Main Control Loop**

```mermaid
flowchart TD
    Start["Start"] --> InitAsync["async with websockets.connect()"]
    InitAsync --> Handshake["Receive handshake<br/>Extract namespace"]
    Handshake --> SendUI["Send UI message<br/>vector.set_ui_message()"]
    SendUI --> SendParams["Send parameters message<br/>vector.set_parameters_message()"]
    SendParams --> InitRender["Initial render<br/>await render(state, zeros)"]
    InitRender --> ResetPolicy["policy.reset()"]
    ResetPolicy --> LoopStart{"Loop 500 steps"}
    
    LoopStart -->|"continue"| Observe["vector.observe()<br/>Generate observation array"]
    Observe --> Evaluate["policy.evaluate_step(observation[:, :22])<br/>Get action"]
    Evaluate --> Step["vector.step(state, action, next_state)<br/>Returns dt array"]
    Step --> UpdateState["state.assign(next_state)"]
    UpdateState --> Render["await render(websocket, state, action)<br/>Send state-action message"]
    Render --> Sleep["await asyncio.sleep(dts[-1])<br/>Real-time sync"]
    Sleep --> LoopStart
    
    LoopStart -->|"done"| End["End"]
```

### Code Walkthrough

The complete integration follows this structure:

1. **Setup Phase** [README.md:50-70]()
   - Import modules: `l2f`, `foundation_policy`, `asyncio`, `websockets`, `numpy`
   - Instantiate core objects: `Device`, `VectorRng`, `VectorEnvironment`, `VectorParameters`, `VectorState`, `Raptor`
   - Initialize RNG with seed for reproducibility
   - Sample initial parameters and state

2. **Helper Functions** [README.md:72-86]()
   - `configure_3d_model()`: Customizes 3D model appearance (optional)
   - `render()`: Wraps state-action message sending with visualization spacing

3. **Async Main Loop** [README.md:88-113]()
   - Connect to WebSocket at `ws://localhost:13337/backend`
   - Exchange handshake and setup messages
   - Reset policy hidden state
   - Run 500-step simulation loop:
     - `vector.observe()`: Generate 22-dimensional observation
     - `policy.evaluate_step()`: Compute 4-dimensional action
     - `vector.step()`: Advance physics simulation
     - `render()`: Send visualization update
     - `asyncio.sleep()`: Synchronize with real-time

Sources: [README.md:48-113]()

---

## Visualization Customization

The UI supports custom 3D models for the quadrotor. The default model can be replaced using the `configure_3d_model()` helper function.

**3D Model Configuration**

```python
def configure_3d_model(parameters_message):
    parameters_message = json.loads(parameters_message)
    for d in parameters_message["data"]:
        d["ui"] = {
            "model": "95d22881d444145176db6027d44ebd3a15e9699a",  # Model hash
            "name": "x500"  # Model name
        }
    return json.dumps(parameters_message)
```

To enable custom models:
```python
parameters_message = vector.set_parameters_message(device, env, params, ui)
parameters_message = configure_3d_model(parameters_message)  # Apply custom model
await websocket.send(parameters_message)
```

**Visualization Spacing**

When rendering multiple parallel environments, the `render()` helper adds horizontal spacing to prevent overlap:

```python
for i, s in enumerate(ui_state.states):
    s.position[0] += i * 0.1  # 0.1 meter spacing per environment
```

This creates a line of quadrotors, each representing a different vectorized environment.

Sources: [README.md:72-79, 82-84, 97]()

---

## Performance Characteristics

**Timing Synchronization**

The simulation uses `asyncio.sleep(dts[-1])` to synchronize with real-time. The `dts` array returned by `vector.step()` contains the actual time deltas for each environment. Using `dts[-1]` (the last environment's dt) ensures proper timing.

**Control Frequency**

- Native training frequency: 100 Hz (10 ms intervals)
- The l2f C++ backend [README.md:36]() demonstrates running at higher frequencies (e.g., 400 Hz) by advancing the policy's latent state every N steps
- For details on frequency synchronization, see [Control Frequency and Synchronization](#5.3)

**Vectorization Benefits**

Running 8 parallel environments provides:
- Efficient batch inference through the neural network
- Statistical evaluation across multiple initial conditions
- Reduced wall-clock time for evaluation campaigns

Sources: [README.md:36, 107-110]()

---

## Observation Format

The `vector.observe()` function generates observations compatible with the Raptor policy. The observation vector contains:

| Indices | Dimension | Content | Units |
|---------|-----------|---------|-------|
| 0-2 | 3 | Position (x, y, z) | meters |
| 3-11 | 9 | Orientation (flattened rotation matrix) | dimensionless |
| 12-14 | 3 | Linear velocity (vx, vy, vz) | m/s |
| 15-17 | 3 | Angular velocity (ωx, ωy, ωz) | rad/s |
| 18-21 | 4 | Previous action | normalized [-1, 1] |

The observation uses FLU (Forward-Left-Up) coordinate conventions, where:
- x-axis: forward
- y-axis: left  
- z-axis: up

**Note**: While the full observation may include additional dimensions, the policy consumes only the first 22 dimensions: `observation[:, :22]`.

For complete observation specifications, see [Observation and Action Specifications](#5.4). For custom simulator integration using different observation sources, see [Custom Simulator Integration](#3.1.1).

Sources: [README.md:23-33, 106]()

---

## Common Integration Patterns

**Pattern 1: Batch Evaluation**
```python
# Evaluate multiple environments simultaneously
observation = np.zeros((env.N_ENVIRONMENTS, env.OBSERVATION_DIM), dtype=np.float32)
vector.observe(device, env, params, state, observation, rng)
action = policy.evaluate_step(observation[:, :22])  # Batch inference
vector.step(device, env, params, state, action, next_state, rng)
```

**Pattern 2: Parameter Sweeps**
```python
# Resample dynamics parameters between episodes
vector.sample_initial_parameters(device, env, params, rng)
vector.sample_initial_state(device, env, params, state, rng)
policy.reset()  # Reset policy hidden state
# Run episode...
```

**Pattern 3: Visualization Toggle**
```python
# Run with or without visualization
USE_VISUALIZATION = True

if USE_VISUALIZATION:
    # Full async loop with websocket
    asyncio.run(main())
else:
    # Synchronous loop without UI server
    policy.reset()
    for _ in range(500):
        vector.observe(device, env, params, state, observation, rng)
        action = policy.evaluate_step(observation[:, :22])
        vector.step(device, env, params, state, action, next_state, rng)
        state.assign(next_state)
```

Sources: [README.md:104-110]()

---

## Relationship to Other Deployment Contexts

The l2f integration represents one of three primary deployment contexts for the Raptor policy:

| Context | Environment | Frequency | Use Case |
|---------|-------------|-----------|----------|
| l2f Simulator | Python/l2f | 100 Hz | Visualization, testing, research |
| Custom Simulator | Python/User-defined | Variable | Algorithm development, custom physics |
| Embedded C++ | Flight controller | 100-400 Hz | Real hardware deployment |

For custom simulator integration with user-defined physics, see [Custom Simulator Integration](#3.1.1).

For embedded deployment on flight controllers, see [C++ Embedded Deployment](#3.2).

For the C++ reference implementation of high-frequency control using l2f conventions, see [rl_tools/inference/applications/l2f/c_backend.h]() as mentioned in [README.md:36]().

Sources: [README.md:14-36, 39-114, 116-176]()

---

