<!-- source: DeepWiki mcp.deepwiki.com · repo StanfordVL/GibsonEnv · page 8 Development and Examples · fetched 2026-11-13 -->

# Development and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/demo/play_husky_camera.py](examples/demo/play_husky_camera.py)

</details>



This document provides practical guidance for developers working with GibsonEnv, including example usage patterns, development workflows, and common development tasks. It focuses on how to effectively use the existing demonstration scripts and develop new applications on top of the GibsonEnv framework.

For information about specific training algorithms and reinforcement learning setup, see [Training and Learning](#5). For details about ROS integration and real robot deployment, see [ROS Integration](#6.1). For Docker-based deployment strategies, see [Docker Deployment](#8.2).

## Development Workflow Overview

GibsonEnv provides a structured development approach that progresses from simple demonstrations to production deployments. The workflow typically involves configuration-driven environment setup, interactive testing, and systematic evaluation.

```mermaid
flowchart TD
    A[config_file] --> B["HuskyNavigateEnv(config=config_file)"]
    B --> C["play(env, zoom=4)"]
    
    D[YAML_Configuration] --> E["BaseRobotEnv.__init__()"]
    E --> F["CameraRobotEnv.reset()"]
    F --> G["Environment.step()"]
    
    H["demo/play_husky_camera.py"] --> I["utils.play.play()"]
    I --> J["Interactive_Control"]
    
    K["examples/configs/play/"] --> L["Environment_Parameters"]
    L --> M["Robot_Configuration"]
    L --> N["Scene_Selection"]
    
    A --> D
    H --> A
    K --> A
    
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#fbf,stroke:#333,stroke-width:2px
```

**Development Workflow: From Configuration to Interactive Environment**

The development process begins with YAML configuration files that define environment parameters, robot specifications, and scene selections. These configurations drive the instantiation of specific environment classes like `HuskyNavigateEnv`, which inherit from the base environment hierarchy. The `play()` function provides interactive control for testing and demonstration purposes.

Sources: [examples/demo/play_husky_camera.py:1-18]()

## Example Usage Patterns

### Basic Environment Instantiation

The most common development pattern involves creating environment instances through configuration files and command-line arguments. The standard approach uses argparse for flexible parameter handling:

```mermaid
graph LR
    A["argparse.ArgumentParser"] --> B["parser.add_argument()"]
    B --> C["args.parse_args()"]
    C --> D["HuskyNavigateEnv(config=args.config)"]
    
    E["config_file_path"] --> F["os.path.join()"]
    F --> G["os.path.dirname()"]
    G --> H["realpath(__file__)"]
    
    I["play_husky_camera.yaml"] --> J["Environment_Config"]
    J --> K["gpu_idx_parameter"]
    
    E --> D
    I --> D
    C --> L["play(env, zoom=4)"]
    
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#bbf,stroke:#333,stroke-width:2px
```

**Environment Instantiation Pattern**

This diagram shows the typical pattern for creating GibsonEnv environments. Configuration files are located using path manipulation, command-line arguments provide runtime parameters, and the resulting environment is passed to utility functions like `play()` for interactive control.

Sources: [examples/demo/play_husky_camera.py:5-6](), [examples/demo/play_husky_camera.py:10-14](), [examples/demo/play_husky_camera.py:17-18]()

### Configuration-Driven Development

GibsonEnv emphasizes configuration-driven development where environment behavior is controlled through YAML files rather than hard-coded parameters. This approach enables rapid experimentation and deployment flexibility:

| Configuration Aspect | File Location | Key Parameters |
|----------------------|---------------|----------------|
| Robot Specification | `configs/play/` | Robot type, sensors, control modes |
| Scene Selection | `configs/play/` | Dataset, floor, starting position |
| Rendering Settings | `configs/play/` | Resolution, camera parameters, GPU assignment |
| Physics Parameters | `configs/play/` | Timestep, frame skip, physics engine settings |

### Interactive Development and Testing

The `play()` function provides a standardized interface for interactive environment testing. This utility accepts environment instances and provides keyboard-based control for navigation and testing:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Script as "play_husky_camera.py"
    participant Env as "HuskyNavigateEnv"
    participant Play as "utils.play.play()"
    participant Render as "Rendering_System"
    
    Dev->>Script: "python play_husky_camera.py --config config.yaml"
    Script->>Env: "HuskyNavigateEnv(config=args.config, gpu_idx=args.gpu)"
    Env-->>Script: "Environment_Instance"
    Script->>Play: "play(env, zoom=4)"
    Play->>Env: "reset()"
    Env-->>Play: "initial_observation"
    loop Interactive_Control
        Play->>Env: "step(action)"
        Env->>Render: "render_request"
        Render-->>Env: "visual_data"
        Env-->>Play: "observation, reward, done, info"
        Play->>Dev: "display_output"
    end
```

**Interactive Development Sequence**

This sequence diagram illustrates the typical development workflow using the demonstration scripts. The developer invokes a script with configuration parameters, which creates an environment instance and passes it to the interactive play system. The play function then handles the observation-action loop with visual feedback.

Sources: [examples/demo/play_husky_camera.py:17](), [examples/demo/play_husky_camera.py:18]()

## Common Development Tasks

### Environment Customization

Developers typically start with existing demonstration scripts and modify them for specific use cases. The modular design allows for easy customization of robot types, sensor configurations, and task parameters:

```mermaid
graph TD
    A["BaseRobotEnv"] --> B["CameraRobotEnv"]
    B --> C["HuskyNavigateEnv"]
    B --> D["AntNavigateEnv"] 
    B --> E["HumanoidNavigateEnv"]
    
    F["config.yaml"] --> G["robot_config"]
    F --> H["scene_config"]
    F --> I["sensor_config"]
    
    G --> C
    H --> C
    I --> C
    
    J["Custom_Environment"] --> K["Inherit_from_CameraRobotEnv"]
    K --> L["Override_step()"]
    K --> M["Override_reset()"]
    K --> N["Custom_reward_function()"]
    
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#bbf,stroke:#333,stroke-width:2px
```

**Environment Hierarchy and Customization Points**

The environment class hierarchy provides clear extension points for custom development. Developers can inherit from `CameraRobotEnv` or specific robot environments and override key methods to implement custom behaviors while maintaining compatibility with the configuration system.

### GPU Management and Performance

GibsonEnv provides GPU assignment capabilities for optimal performance across multiple development scenarios. The `gpu_idx` parameter allows developers to specify GPU resources:

| Development Scenario | GPU Assignment | Typical Usage |
|---------------------|----------------|---------------|
| Single GPU Development | `gpu_idx=0` | Default for most development tasks |
| Multi-GPU Systems | `gpu_idx=1,2,3...` | Parallel environment instances |
| CPU-Only Testing | GPU rendering disabled | Debugging and CI/CD environments |
| Production Deployment | Dynamic assignment | Container-based scaling |

### Debugging and Profiling

The demonstration scripts provide a foundation for debugging and performance analysis. Common debugging approaches include:

- **Visual Inspection**: Using the `play()` function with interactive control to verify environment behavior
- **Configuration Validation**: Testing different YAML configurations to isolate parameter effects
- **Performance Monitoring**: GPU utilization and rendering performance analysis
- **Integration Testing**: Verifying compatibility between robot models and scene configurations

Sources: [examples/demo/play_husky_camera.py:12-14](), [examples/demo/play_husky_camera.py:17]()

---

