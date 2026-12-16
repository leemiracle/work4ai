<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-vla · page 6 Teleoperation System · fetched 2026-11-22 -->

# Teleoperation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_vla/teleop/__init__.py](src/verl_vla/teleop/__init__.py)
- [src/verl_vla/teleop/config.py](src/verl_vla/teleop/config.py)
- [src/verl_vla/teleop/devices/__init__.py](src/verl_vla/teleop/devices/__init__.py)
- [src/verl_vla/teleop/obs_server/html/index.html](src/verl_vla/teleop/obs_server/html/index.html)
- [src/verl_vla/teleop/obs_server/html/xr_renderer.js](src/verl_vla/teleop/obs_server/html/xr_renderer.js)
- [src/verl_vla/teleop/obs_server/server.py](src/verl_vla/teleop/obs_server/server.py)
- [src/verl_vla/teleop/obs_server/teleop_server.py](src/verl_vla/teleop/obs_server/teleop_server.py)
- [src/verl_vla/teleop/strategies/__init__.py](src/verl_vla/teleop/strategies/__init__.py)
- [src/verl_vla/teleop/strategies/registry.py](src/verl_vla/teleop/strategies/registry.py)
- [src/verl_vla/teleop/strategies/xr_controller_arena.py](src/verl_vla/teleop/strategies/xr_controller_arena.py)
- [src/verl_vla/teleop/teleop_controller.py](src/verl_vla/teleop/teleop_controller.py)

</details>



The `verl-vla` teleoperation system provides a real-time, browser-based interface for controlling robots (simulated or real) and recording expert demonstrations. It is designed to support a variety of input devices—including keyboards, gamepads, and XR controllers—and allows for human intervention during autonomous rollouts (DAgger).

## System Architecture

The teleoperation infrastructure is built around three primary components: the `TeleopController` (which manages logic and device mapping), the `TeleopServer` (a FastAPI-based observation and input relay), and a browser-based frontend for visualization and input capture.

### Component Relationship

The following diagram illustrates how the core classes and processes interact to bridge the gap between environment observations and user inputs.

```mermaid
graph TD
    subgraph "Environment Process (Python)"
        A["TeleopController"] -- "manages" --> B["TeleopServer"]
        A -- "wraps" --> C["InterventionStrategyBase"]
        A -- "polls" --> D["DeviceBase"]
    end

    subgraph "TeleopServer Internals"
        B -- "holds" --> E["ObsStore"]
        B -- "runs" --> F["TeleopObsServer (FastAPI)"]
    end

    subgraph "Browser (Frontend)"
        G["index.html"] -- "WS: /ws/obs" --> E
        G -- "WS: /ws/input" --> F
        H["Keyboard/Gamepad/XR JS"] -- "sends events" --> G
    end

    subgraph "Data Flow"
        I["Env Observations"] --> A
        A -- "publish_obs()" --> B
        B -- "JPEG Encode" --> E
        F -- "Event Queue" --> D
    end
```

**Sources:**
- `TeleopController` definition: [src/verl_vla/teleop/teleop_controller.py:33-44]()
- `TeleopServer` initialization: [src/verl_vla/teleop/obs_server/teleop_server.py:149-165]()
- `TeleopObsServer` (FastAPI) creation: [src/verl_vla/teleop/obs_server/server.py:112-118]()

---

## TeleopController

The `TeleopController` acts as the primary API for environments to interact with the teleoperation system. It is responsible for:
1.  **Observation Publishing**: Encoding and sending environment images and states to the `TeleopServer` via `publish_obs()` [src/verl_vla/teleop/teleop_controller.py:93-109]().
2.  **Intervention Detection**: Determining if a human user has taken control via `is_intervening()`, which checks all active input devices [src/verl_vla/teleop/teleop_controller.py:111-115]().
3.  **Action Overriding**: Replacing or modifying autonomous model actions with human inputs using environment-specific `strategies` [src/verl_vla/teleop/teleop_controller.py:117-124]().
4.  **Record Control**: Handling meta-commands like "restart episode", "stop recording", or "manual reward" triggered by device buttons through `_pop_record_control()` [src/verl_vla/teleop/teleop_controller.py:149-158]().

For implementation details on observation stores and clock calibration, see **[TeleopController and Observation Server](#6.1)**.

---

## TeleopServer and Browser Dashboard

The `TeleopServer` hosts a FastAPI web application that serves the teleoperation dashboard. 

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Observation Stream** | `/ws/obs` | WebSocket that streams JPEG-encoded frames from the `ObsStore` [src/verl_vla/teleop/obs_server/server.py:169-185](). |
| **Input Stream** | `/ws/input` | WebSocket that receives JSON events from the browser and updates `DeviceBase` states [src/verl_vla/teleop/obs_server/server.py:227-241](). |
| **Console** | `/ws/console` | Bidirectional text stream for logging and interactive prompts managed by `WebConsoleSession` [src/verl_vla/teleop/obs_server/server.py:45-53](). |
| **Frontend** | `index.html` | A responsive dashboard featuring a multi-camera grid, state viewer, and XR entry button [src/verl_vla/teleop/obs_server/html/index.html:16-69](). |

### Input to Action Mapping

The system maps browser events to environment-specific actions through a registry of strategies.

```mermaid
graph LR
    subgraph "Browser Space"
        JS_EV["JS KeyboardEvent/XRFrame"]
    end

    subgraph "Code Entity Space"
        SRV["TeleopObsServer (FastAPI)"]
        DEV["KeyboardDevice / XRControllerDevice"]
        REG["InterventionStrategyRegistry"]
        STRAT["LiberoKeyboardStrategy / ArenaXRControllerStrategy"]
    end

    JS_EV -- "JSON via WebSocket" --> SRV
    SRV -- "update_state()" --> DEV
    DEV -- "passed to" --> STRAT
    REG -- "get_strategy()" --> STRAT
    STRAT -- "apply_action()" --> ACT["Final Environment Action"]
```

**Sources:**
- Strategy Registry: [src/verl_vla/teleop/strategies/registry.py:27-41]()
- Input handling loop: [src/verl_vla/teleop/obs_server/server.py:227-241]()
- Action override logic: [src/verl_vla/teleop/teleop_controller.py:117-124]()

---

## Input Devices and Intervention

The system supports multiple embodiment-specific teleoperation strategies. Each strategy defines how raw device inputs (e.g., thumbstick axes, key presses) translate into robot actions (e.g., end-effector deltas, joint velocities).

### Supported Devices
- **Keyboard**: Standard WASD/Arrow key mapping for spatial control [src/verl_vla/teleop/devices/keyboard.py]().
- **Gamepad**: Standard controller support via the browser Gamepad API [src/verl_vla/teleop/devices/gamepad.py]().
- **XR Controller**: 6-DOF tracking using WebXR (e.g., Meta Quest) for intuitive 3D manipulation [src/verl_vla/teleop/devices/xr_controller.py]().
- **LeRobot**: Support for specialized hardware like the SO-101 leader arm via browser-side `TeleopLerobotDevice` [src/verl_vla/teleop/obs_server/html/index.html:95-98]().

### Intervention Strategies
Strategies are registered in `InterventionStrategyRegistry` based on the `env_type` and `device_type` [src/verl_vla/teleop/strategies/registry.py:44-51](). For example:
- `LiberoKeyboardStrategy`: Maps keys to 7D actions for LIBERO tasks.
- `ArenaXRControllerStrategy`: Uses relative controller motion and IK to control humanoid robots in Isaac Lab Arena, returning a 50D joint action [src/verl_vla/teleop/strategies/xr_controller_arena.py:31-38]().

For a full list of mappings and instructions on adding new devices, see **[Input Devices and Intervention Strategies](#6.2)**.

---

## Configuration

Teleoperation is configured via the `TeleopConfig` dataclass, which includes settings for the server, device sensitivities, and SSL requirements for XR [src/verl_vla/teleop/config.py:93-101]().

**Key Configuration Parameters:**
- `enable`: Global toggle for teleop infrastructure [src/verl_vla/teleop/config.py:94]().
- `server.base_port`: The starting port for the web server; actual port is calculated in `TeleopServer.port()` based on rank, stage, and env_id [src/verl_vla/teleop/obs_server/teleop_server.py:195-198]().
- `server.ssl_certfile`: Required for WebXR (HTTPS) [src/verl_vla/teleop/config.py:110-111]().
- `devices`: A tuple of enabled device types (e.g., `("keyboard", "xr_controller")`) [src/verl_vla/teleop/config.py:96]().

**Sources:**
- Teleop Configuration: [src/verl_vla/teleop/config.py:1-112]()
- Teleop Controller Setup: [src/verl_vla/teleop/teleop_controller.py:34-67]()

---

