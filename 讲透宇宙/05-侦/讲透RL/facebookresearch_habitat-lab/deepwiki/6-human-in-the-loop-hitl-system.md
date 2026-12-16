<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/habitat-lab · page 6 Human-in-the-Loop (HITL) System · fetched 2026-11-13 -->

# Human-in-the-Loop (HITL) System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hitl/basic_viewer/README.md](examples/hitl/basic_viewer/README.md)
- [examples/hitl/basic_viewer/config/basic_viewer.yaml](examples/hitl/basic_viewer/config/basic_viewer.yaml)
- [examples/hitl/minimal/README.md](examples/hitl/minimal/README.md)
- [examples/hitl/pick_throw_vr/README.md](examples/hitl/pick_throw_vr/README.md)
- [examples/hitl/rearrange/README.md](examples/hitl/rearrange/README.md)
- [examples/hitl/rearrange_v2/README.md](examples/hitl/rearrange_v2/README.md)
- [examples/hitl/rearrange_v2/app_data/demo.json.gz](examples/hitl/rearrange_v2/app_data/demo.json.gz)
- [examples/hitl/sim_viewer/README.md](examples/hitl/sim_viewer/README.md)
- [examples/hitl/sim_viewer/config/sim_viewer.yaml](examples/hitl/sim_viewer/config/sim_viewer.yaml)
- [examples/hitl/sim_viewer/sim_viewer.py](examples/hitl/sim_viewer/sim_viewer.py)
- [habitat-hitl/INTERNALS.md](habitat-hitl/INTERNALS.md)
- [habitat-hitl/habitat_hitl/_internal/app_driver.py](habitat-hitl/habitat_hitl/_internal/app_driver.py)
- [habitat-hitl/habitat_hitl/_internal/image_framebuffer_drawer.py](habitat-hitl/habitat_hitl/_internal/image_framebuffer_drawer.py)
- [habitat-hitl/habitat_hitl/_internal/lab_driver.py](habitat-hitl/habitat_hitl/_internal/lab_driver.py)
- [habitat-hitl/habitat_hitl/_internal/sim_driver.py](habitat-hitl/habitat_hitl/_internal/sim_driver.py)
- [habitat-hitl/habitat_hitl/app_states/app_service.py](habitat-hitl/habitat_hitl/app_states/app_service.py)
- [habitat-hitl/habitat_hitl/core/debug_video_writer.py](habitat-hitl/habitat_hitl/core/debug_video_writer.py)
- [habitat-hitl/habitat_hitl/core/hitl_main.py](habitat-hitl/habitat_hitl/core/hitl_main.py)

</details>



This document provides a technical overview of the Human-in-the-Loop (HITL) system within Habitat-Lab. The HITL system enables real-time human interaction with Habitat simulations, allowing users to directly control agents, manipulate objects, and participate in collaborative tasks within simulated environments. The system is designed to be modular, supporting various applications and interaction modalities, including VR.

For more detailed information about specific aspects of the HITL system, refer to the companion pages:
- [HITL Architecture](#6.1)
- [Networking and Remote Clients](#6.2)
- [UI and Interaction](#6.3)
- [Session Management](#6.4)
- [RearrangeV2 Application](#6.5)

## System Overview

The HITL system bridges human input with the Habitat simulation environment, providing mechanisms for user interaction, networking for remote client connections, and interfaces for object and environment manipulation. The system supports both single-user scenarios and multiplayer collaborative tasks.

### HITL System Architecture

The core of the HITL system revolves around the `AppService` [habitat-hitl/habitat_hitl/app_states/app_service.py:29-163]() which acts as a central hub, providing various utilities and interfaces to application-specific states. Applications like `pick_throw_vr` [examples/hitl/pick_throw_vr/README.md]() or `rearrange_v2` [examples/hitl/rearrange_v2/README.md]() build upon this architecture.

```mermaid
graph TD
    subgraph "Habitat Core"
        HabitatLab["Habitat-Lab"]
        HabitatSim["Habitat-Sim"]
        Env["habitat.Env"]
    end
    
    subgraph "HITL System"
        AppService["AppService\n(habitat_hitl/app_states/app_service.py)\nCentral service hub"]
        AppState_ABC["AppState (habitat_hitl/app_states/app_state_abc.py)\nAbstract Base Class for App States"]
        AppStates["Concrete App States\n(e.g., AppStateRearrangeV2)"]
        ClientMsgManager["ClientMessageManager\n(habitat_hitl/core/client_message_manager.py)\nServer-client messaging"]
        RemoteClientState["RemoteClientState\n(habitat_hitl/core/remote_client_state.py)\nTracking remote clients"]
        NetworkManager["NetworkManager\n(habitat_hitl/_internal/networking/networking_process.py)\nWebSocket server"]
        GuiApplication["GuiApplication\n(habitat_hitl/_internal/gui_application.py)\nGUI application loop"]
        ReplayGuiAppRenderer["ReplayGuiAppRenderer\n(habitat_hitl/_internal/replay_gui_app_renderer.py)\nRendering and UI"]
        LabDriver["LabDriver\n(habitat_hitl/_internal/lab_driver.py)\nHabitat-Lab environment driver"]
        SimDriver["SimDriver\n(habitat-hitl/habitat_hitl/_internal/sim_driver.py)\nHabitat-Sim environment driver"]
    end
    
    HabitatLab --> Env
    HabitatSim --> LabDriver
    Env --> LabDriver
    
    LabDriver --> AppService
    SimDriver --> AppService
    
    AppService --> AppState_ABC
    AppState_ABC <|-- AppStates
    AppService --> ClientMsgManager
    AppService --> RemoteClientState
    RemoteClientState --> NetworkManager
    
    GuiApplication --> LabDriver
    GuiApplication --> ReplayGuiAppRenderer
    
    LabDriver --> GuiApplication
    SimDriver --> GuiApplication
    
    GuiApplication -- "Manages" --> GuiInput["GuiInput\n(habitat_hitl/core/gui_input.py)"]
    ReplayGuiAppRenderer -- "Uses" --> GuiDrawer["GuiDrawer\n(habitat_hitl/core/gui_drawer.py)"]
    ReplayGuiAppRenderer -- "Uses" --> TextDrawer["AbstractTextDrawer\n(habitat_hitl/core/text_drawer.py)"]
    ReplayGuiAppRenderer -- "Uses" --> UIManager["UIManager\n(habitat_hitl/core/ui_elements.py)"]
    
    AppService -- "Provides access to" --> GuiInput
    AppService -- "Provides access to" --> GuiDrawer
    AppService -- "Provides access to" --> TextDrawer
    AppService -- "Provides access to" --> UIManager
```

Sources:
- [habitat-hitl/habitat_hitl/app_states/app_service.py:29-163]()
- [habitat-hitl/habitat_hitl/_internal/lab_driver.py:58-94]()
- [habitat-hitl/habitat_hitl/_internal/sim_driver.py]()
- [habitat-hitl/habitat_hitl/_internal/gui_application.py]()
- [habitat-hitl/habitat_hitl/_internal/replay_gui_app_renderer.py]()
- [habitat-hitl/habitat_hitl/core/gui_input.py]()
- [habitat-hitl/habitat_hitl/core/gui_drawer.py]()
- [habitat-hitl/habitat_hitl/core/text_drawer.py]()
- [habitat-hitl/habitat_hitl/core/ui_elements.py]()
- [habitat-hitl/habitat_hitl/core/client_message_manager.py]()
- [habitat-hitl/habitat_hitl/core/remote_client_state.py]()
- [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py]()

## Core Components

The HITL system consists of several interconnected components:

1.  **`AppService`**: A central service hub (`AppService` [habitat-hitl/habitat_hitl/app_states/app_service.py:29-163]()) that provides application states with access to simulation, configuration, GUI input, networking, and other HITL components.
2.  **Application States**: Classes inheriting from `AppState` [habitat-hitl/habitat_hitl/app_states/app_state_abc.py]() that encapsulate application-specific logic, such as `AppStateRearrangeV2` for the rearrangement task.
3.  **Drivers**: `LabDriver` [habitat-hitl/habitat_hitl/_internal/lab_driver.py:58-94]() for `habitat-lab` environments and `SimDriver` [habitat-hitl/habitat_hitl/_internal/sim_driver.py]() for `habitat-sim` only environments, responsible for initializing and stepping the simulation.
4.  **GUI Application Loop**: The `GuiApplication` [habitat-hitl/habitat_hitl/_internal/gui_application.py]() manages the OS window, input handling, and rendering loop for headed applications.
5.  **Networking**: Components like `ClientMessageManager` [habitat-hitl/habitat_hitl/core/client_message_manager.py]() and `NetworkManager` [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py]() handle communication with remote clients, particularly for VR applications.
6.  **UI and Interaction**: Modules for GUI drawing (`GuiDrawer` [habitat-hitl/habitat_hitl/core/gui_drawer.py]()), text rendering (`AbstractTextDrawer` [habitat-hitl/habitat_hitl/core/text_drawer.py]()), and managing UI elements (`UIManager` [habitat-hitl/habitat_hitl/core/ui_elements.py]()).

For details on these components, see [HITL Architecture](#6.1).

### Component Relationship Diagram

This diagram illustrates how the `AppService` connects various core HITL components, enabling application-specific logic within `AppState` implementations.

```mermaid
graph TD
    subgraph "HITL Application Entry Point"
        hitl_main["hitl_main()\n(habitat_hitl/core/hitl_main.py)"]
    end

    subgraph "Core Drivers"
        GuiApplication["GuiApplication\n(habitat_hitl/_internal/gui_application.py)\nManages GLFW window & input"]
        LabDriver["LabDriver\n(habitat_hitl/_internal/lab_driver.py)\nHabitat-Lab Env Driver"]
        SimDriver["SimDriver\n(habitat_hitl/_internal/sim_driver.py)\nHabitat-Sim Only Driver"]
    end

    subgraph "App State & Services"
        AppState_ABC["AppState\n(habitat_hitl/app_states/app_state_abc.py)\nAbstract Base Class"]
        AppService["AppService\n(habitat_hitl/app_states/app_service.py)\nProvides core utilities to AppState"]
        GuiInput["GuiInput\n(habitat_hitl/core/gui_input.py)\nOS input abstraction"]
        GuiDrawer["GuiDrawer\n(habitat_hitl/core/gui_drawer.py)\n2D GUI drawing"]
        TextDrawer["AbstractTextDrawer\n(habitat_hitl/core/text_drawer.py)\nText rendering"]
        UIManager["UIManager\n(habitat_hitl/core/ui_elements.py)\nManages UI elements"]
        ClientMessageManager["ClientMessageManager\n(habitat_hitl/core/client_message_manager.py)\nManages client messages"]
        RemoteClientState["RemoteClientState\n(habitat_hitl/core/remote_client_state.py)\nTracks remote client data"]
        EpisodeHelper["EpisodeHelper\n(habitat_hitl/environment/episode_helper.py)\nEpisode management"]
        BaseRecorder["BaseRecorder\n(habitat_hitl/core/serialize_utils.py)\nSession recording interface"]
    end

    subgraph "Rendering"
        ReplayGuiAppRenderer["ReplayGuiAppRenderer\n(habitat_hitl/_internal/replay_gui_app_renderer.py)\nScene & UI rendering"]
    end

    hitl_main --> GuiApplication
    hitl_main --> LabDriver
    hitl_main --> SimDriver

    GuiApplication -- "Instantiates & runs" --> LabDriver
    GuiApplication -- "Instantiates & runs" --> SimDriver
    GuiApplication -- "Uses" --> ReplayGuiAppRenderer

    LabDriver -- "Initializes with" --> AppService
    SimDriver -- "Initializes with" --> AppService

    AppService -- "Provides" --> GuiInput
    AppService -- "Provides" --> GuiDrawer
    AppService -- "Provides" --> TextDrawer
    AppService -- "Provides" --> UIManager
    AppService -- "Provides" --> ClientMessageManager
    AppService -- "Provides" --> RemoteClientState
    AppService -- "Provides" --> EpisodeHelper
    AppService -- "Provides" --> BaseRecorder
    AppService -- "Provides" --> Env["habitat.Env"]
    AppService -- "Provides" --> Sim["RearrangeSim"]

    LabDriver -- "Creates" --> Env
    LabDriver -- "Creates" --> Sim
    SimDriver -- "Creates" --> Sim

    LabDriver -- "Passes to AppService" --> Env
    LabDriver -- "Passes to AppService" --> Sim
    SimDriver -- "Passes to AppService" --> Sim

    LabDriver -- "Creates" --> AppState_ABC
    SimDriver -- "Creates" --> AppState_ABC

    AppState_ABC -- "Accesses services via" --> AppService
```

Sources:
- [habitat-hitl/habitat_hitl/app_states/app_service.py:29-163]()
- [habitat-hitl/habitat_hitl/_internal/lab_driver.py:58-94]()
- [habitat-hitl/habitat_hitl/_internal/sim_driver.py]()
- [habitat-hitl/habitat_hitl/_internal/gui_application.py]()
- [habitat-hitl/habitat_hitl/_internal/replay_gui_app_renderer.py]()
- [habitat-hitl/habitat_hitl/core/hitl_main.py:49-64]()
- [habitat-hitl/habitat_hitl/app_states/app_state_abc.py]()

## Networking System

The HITL networking system enables remote clients, such as VR headsets, to connect to a Habitat server, creating a distributed system for collaborative interaction. This is particularly relevant for applications like `pick_throw_vr` [examples/hitl/pick_throw_vr/README.md]().

For a detailed explanation of the networking process, keyframes, interprocess records, and client helpers, see [Networking and Remote Clients](#6.2).

## UI and Interaction

The HITL system provides a comprehensive UI for user interaction with the simulated environment. This includes GUI drawing primitives, text rendering, and a manager for UI elements. It also offers helpers for camera control, navigation, object picking, and throwing, along with robust input handling.

For more information on GUI drawing, text rendering, UI elements, selection, and input handling, see [UI and Interaction](#6.3).

## Session Management and Data Recording

The HITL system includes capabilities for recording user sessions, capturing agent and object states, and managing episode progression. This is crucial for data collection and analysis, as seen in applications like `rearrange` [examples/hitl/rearrange/README.md]().

For details on the `rearrange_v2` app state machine, session recording, metrics, S3 upload, and episode lifecycle, see [Session Management](#6.4).

## Flagship Applications

Habitat-HITL provides several example applications demonstrating its capabilities:

*   **`rearrange_v2`**: An experimental application for evaluating rearrangement experiments, supporting single-user, multi-user, and user-agent settings [examples/hitl/rearrange_v2/README.md](). This is the flagship multi-user application.
*   **`pick_throw_vr`**: An example application allowing a user to interact with a scene, controlling a human avatar with mouse/keyboard or a VR headset [examples/hitl/pick_throw_vr/README.md]().
*   **`rearrange`**: A collaborative rearrangement task where a user-controlled human and a policy-controlled robot work together in HSSD scenes [examples/hitl/rearrange/README.md]().
*   **`basic_viewer`**: Allows inspection of Habitat environments, episodes, and agent policy evaluation in real time with a user-controlled free camera [examples/hitl/basic_viewer/README.md]().
*   **`sim_viewer`**: A basic viewer application using only the `habitat-sim` Simulator, without a `habitat-lab` environment [examples/hitl/sim_viewer/README.md]().
*   **`minimal`**: A minimal application that loads and steps a Habitat environment with a fixed overhead camera [examples/hitl/minimal/README.md]().

For a deep dive into the `rearrange_v2` application, including its world model, UI, object state manipulation, and configurations, see [RearrangeV2 Application](#6.5).

## Configuration

The HITL system is configured through Hydra/OmegaConf YAML files, allowing flexible setup of various parameters. The `hitl_main` function [habitat-hitl/habitat_hitl/core/hitl_main.py:49-64]() handles the initialization based on these configurations, supporting both headed and headless modes. Headless mode can be used for automated data collection or server-side processing, optionally saving debug videos using `DebugVideoWriter` [habitat-hitl/habitat_hitl/core/debug_video_writer.py:8-49]().

### Core HITL Configuration

The base configuration for HITL applications is defined in `habitat_hitl/config/hitl_defaults.yaml`.

```yaml
habitat_hitl:
  # Driver type: LabDriver or SimDriver
  driver: "LabDriver" # [habitat-hitl/habitat_hitl/core/hitl_main.py:130-134]()
  # Window settings for headed applications
  window:
    title: "Habitat HITL Application"
    width: 1280
    height: 720
    display_font_size: 24 # [habitat-hitl/habitat_hitl/core/hitl_main.py:108]()
    display_font_path: "data/fonts/DejaVuSansMono.ttf" # [habitat-hitl/habitat_hitl/core/hitl_main.py:109]()
  # Networking settings for remote clients
  networking:
    enable: False
    max_client_count: 1
    port: 18000
  # Target simulation steps per second
  target_sps: 30 # [habitat-hitl/habitat_hitl/core/hitl_main.py:80]()
  # Experimental features, e.g., headless mode
  experimental:
    headless:
      do_headless: False # [habitat-hitl/habitat_hitl/core/hitl_main.py:61]()
      debug_video_writer:
        num_frames_to_save: 0 # [habitat-hitl/habitat_hitl/core/hitl_main.py:160]()
        filepath_base: "debug_video"
```

Sources:
- [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml]()
- [habitat-hitl/habitat_hitl/core/hitl_main.py:49-64]()
- [habitat-hitl/habitat_hitl/core/debug_video_writer.py:8-49]()

### Application-Specific Configuration

Each HITL application can define its own configuration, often extending `hitl_defaults`. For example, `sim_viewer` [examples/hitl/sim_viewer/README.md]() uses `SimDriver` and specifies a dataset and scene:

```yaml
# @package _global_

defaults:
  - hitl_defaults
  - _self_

habitat_hitl:
  driver: "SimDriver" # [examples/hitl/sim_viewer/config/sim_viewer.yaml:8]()
  disable_policies_and_stepping: True
  window:
    title: "Sim Viewer"

sim_viewer:
  dataset: "data/hssd-hab/hssd-hab-articulated.scene_dataset_config.json" # [examples/hitl/sim_viewer/config/sim_viewer.yaml:14]()
  scene: "102817140.scene_instance.json" # [examples/hitl/sim_viewer/config/sim_viewer.yaml:15]()
```

Sources:
- [examples/hitl/sim_viewer/config/sim_viewer.yaml]()
- [examples/hitl/rearrange_v2/rearrange_v2.py:529-570]() - `RearrangeV2Config` class
- [examples/hitl/pick_throw_vr/config/pick_throw_vr.yaml]() - Example app config

## Integration with Habitat Core

The HITL system integrates with Habitat's core components through the `AppService` [habitat-hitl/habitat_hitl/app_states/app_service.py:29-163](), which provides access to:

1.  **Habitat Environment**: The `habitat.Env` instance [habitat-hitl/habitat_hitl/app_states/app_service.py:116]().
2.  **Simulator**: The `habitat.tasks.rearrange.rearrange_sim.RearrangeSim` instance [habitat-hitl/habitat_hitl/app_states/app_service.py:120]().
3.  **Episode Information**: Access to episode data via `EpisodeHelper` [habitat-hitl/habitat_hitl/app_states/app_service.py:145]().
4.  **Agent Controllers**: Controllers for agents in the simulation, including `GuiController` [habitat-hitl/habitat_hitl/app_states/app_service.py:152]() and `Controller` [habitat-hitl/habitat_hitl/app_states/app_service.py:156]() instances.

Sources:
- [habitat-hitl/habitat_hitl/app_states/app_service.py:29-163]()

---

