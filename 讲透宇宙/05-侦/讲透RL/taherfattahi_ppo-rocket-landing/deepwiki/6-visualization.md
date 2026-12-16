<!-- source: DeepWiki mcp.deepwiki.com · repo taherfattahi/ppo-rocket-landing · page 6 Visualization · fetched 2026-12-07 -->

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__pycache__/rocket.cpython-311.pyc](__pycache__/rocket.cpython-311.pyc)
- [__pycache__/utils.cpython-311.pyc](__pycache__/utils.cpython-311.pyc)

</details>



This page provides a comprehensive overview of the visualization components in the PPO Rocket Landing system. The visualization system serves two primary purposes: rendering the rocket environment during simulation and displaying training metrics to track learning progress. 

For information about the underlying physics simulation, see [Physics Simulation](#4.3). For details about evaluating trained models, see [Testing and Evaluation](#5.2).

## Visualization Architecture

The visualization system in this codebase is divided into two main components: environment rendering and training metrics visualization. These components work together to provide a complete visual representation of both the rocket's behavior and the training progress.

```mermaid
flowchart TD
    subgraph "Visualization Components"
        direction TB
        env["Environment Rendering"]
        metrics["Training Metrics"]
    end

    subgraph "Environment Rendering Components"
        rocket_render["Rocket.render()"]
        bg_img["Background Images"]
        polygon_creation["Polygon Creation"]
        trajectory["Trajectory Visualization"]
        text_overlay["Text Information"]
    end

    subgraph "Metrics Components"
        rewards["Rewards Plotting"]
        episodes["Episode Statistics"]
    end

    env --> rocket_render
    env --> bg_img
    rocket_render --> polygon_creation
    rocket_render --> trajectory
    rocket_render --> text_overlay
    
    metrics --> rewards
    metrics --> episodes
    
    classDef component stroke-width:2px;
    class env,metrics,rocket_render component;
```

Sources: [__pycache__/rocket.cpython-311.pyc:153-195]()

## Environment Rendering System

The environment rendering system uses OpenCV to create a visual representation of the rocket and its environment. The rendering pipeline transforms world coordinates to pixel coordinates, creates polygons for various objects, and applies visual effects.

```mermaid
sequenceDiagram
    participant Main as Main Script
    participant Rocket as Rocket Class
    participant Utils as Utilities
    participant CV2 as OpenCV
    
    Main->>Rocket: Call render() method
    Rocket->>Rocket: create_polygons()
    Rocket->>Utils: load_bg_img() if needed
    Rocket->>Rocket: draw_trajectory() if enabled
    Rocket->>Rocket: draw_text() for state info
    
    Rocket->>Rocket: wd2pxl() (world to pixel conversion)
    Rocket->>Rocket: draw_a_polygon() for each object
    Rocket->>Rocket: crop_alongwith_camera() if tracking enabled
    
    Rocket->>CV2: imshow() to display frame
    CV2-->>Main: Return rendered frame
```

Sources: [__pycache__/rocket.cpython-311.pyc:163-167](), [__pycache__/utils.cpython-311.pyc:13-22]()

### Coordinate Transformation

The visualization system uses a coordinate transformation from world space (physical simulation) to pixel space (rendering). This is handled by the `wd2pxl` method which maps physical positions to screen coordinates.

```mermaid
flowchart LR
    subgraph "World Coordinates"
        world_state["Physical State"]
        physics["Physics Simulation"]
    end
    
    subgraph "Pixel Coordinates"
        pixels["Screen Pixels"]
        render["Visual Rendering"]
    end
    
    world_state --> physics
    physics --> transform["wd2pxl() Transform"]
    transform --> pixels
    pixels --> render
```

Sources: [__pycache__/rocket.cpython-311.pyc:244-246]()

### Visual Elements

The environment renderer creates various visual elements to represent the rocket, its trajectory, and environmental features.

#### Polygon Creation

The system creates polygons for different visual elements:

1. Rocket body - Represented by polygons based on the rocket type (falcon or starship)
2. Engine fire - Visualized when thrusters are active
3. Landing/target zone - Shown as markers for the desired landing area
4. Trajectory lines - Visualizing the path of the rocket

```mermaid
flowchart TD
    subgraph "Polygon Creation"
        create_polygons["create_polygons()"]
        rocket_type{"Rocket Type"}
        
        create_polygons --> rocket_type
        
        rocket_type -->|"falcon"| falcon["Create Falcon Model"]
        rocket_type -->|"starship"| starship["Create Starship Model"]
        
        falcon --> draw["Draw Polygons"]
        starship --> draw
    end
    
    subgraph "Helper Functions"
        rect["create_rectangle_poly()"]
        circle["create_circle_poly()"]
        ellipse["create_ellipse_poly()"]
    end
    
    draw --> rect
    draw --> circle
    draw --> ellipse
```

Sources: [__pycache__/rocket.cpython-311.pyc:198-236](), [__pycache__/utils.cpython-311.pyc:23-39]()

## Training Metrics Visualization

The training process generates metrics that are visualized to help monitor and evaluate the learning progress. The system tracks and displays metrics including:

1. Episode rewards
2. Average rewards over time
3. Episode lengths
4. Policy loss and value loss

```mermaid
flowchart LR
    subgraph "Training Process"
        training["train.py"]
        ppo["PPO Algorithm"]
        rollout["Rollout Buffer"]
    end
    
    subgraph "Metrics Tracking"
        rewards["Episode Rewards"]
        avg_rewards["Moving Average"]
        losses["Policy/Value Loss"]
    end
    
    subgraph "Visualization"
        plotting["Plotting Functions"]
        display["Display/Save Plots"]
    end
    
    training --> ppo
    ppo --> rollout
    rollout --> rewards
    rewards --> avg_rewards
    ppo --> losses
    
    rewards --> plotting
    avg_rewards --> plotting
    losses --> plotting
    
    plotting --> display
```

Sources: [__pycache__/utils.cpython-311.pyc:7-11]()

### Moving Average for Smoothed Metrics

The visualization system uses a moving average function to smooth out the noisy reward signals, providing a clearer view of the training progress. This is implemented in the `moving_avg` function in `utils.py`.

```mermaid
flowchart LR
    raw["Raw Rewards"] --> moving_avg["moving_avg()"]
    moving_avg --> smoothed["Smoothed Rewards"]
    smoothed --> plot["Plot Generation"]
```

Sources: [__pycache__/utils.cpython-311.pyc:7-11]()

## Implementation Details

### Render Method

The `render` method in the `Rocket` class is the main entry point for environment visualization. It takes several parameters:

| Parameter | Description |
|-----------|-------------|
| `window_name` | Name of the display window |
| `wait_time` | Milliseconds to wait between frames |
| `with_trajectory` | Whether to show trajectory path |
| `with_camera_tracking` | Whether to follow the rocket |

The method creates a canvas, generates polygons for the rocket and environment, draws the trajectory (if enabled), adds text information, and displays the resulting frame.

Sources: [__pycache__/rocket.cpython-311.pyc:163-167]()

### Key Components for Visualization

1. **Background Images**: Loaded using `load_bg_img` for different scenarios (hover vs. landing)

2. **Polygon Drawing**: The process of drawing objects follows these steps:
   - Create polygon vertices in world space
   - Transform vertices to pixel space using `wd2pxl`
   - Draw polygons with OpenCV using `draw_a_polygon`

3. **Text Overlay**: Status information is displayed using `draw_text`, showing:
   - Simulation time
   - Step count
   - Position (x, y)
   - Velocity (vx, vy)
   - Angle and angular velocity

4. **Trajectory Visualization**: The `draw_trajectory` method creates a visual representation of the rocket's path by:
   - Creating a trajectory panel
   - Plotting points from the state buffer
   - Scaling and transforming coordinates

Sources: [__pycache__/rocket.cpython-311.pyc:237-245](), [__pycache__/rocket.cpython-311.pyc:247-286](), [__pycache__/rocket.cpython-311.pyc:287-316]()

### Camera Tracking

When camera tracking is enabled, the `crop_alongwith_camera` method creates a view that follows the rocket:

1. Calculates the rocket's position in pixel space
2. Determines the appropriate region to display
3. Crops the canvas to keep the rocket in view

This gives a more focused view of the rocket as it moves through the environment.

Sources: [__pycache__/rocket.cpython-311.pyc:307-315]()

## Visualization During Training and Testing

During training and testing, visualization is used differently:

1. **Training**: Environment rendering is typically disabled or used sparingly to increase training speed, while metrics visualizations are used to monitor progress.

2. **Testing**: Environment rendering is enabled to observe the trained agent's behavior, with options for trajectory visualization and camera tracking.

The level of visualization detail can be controlled through parameters passed to the `render` method.

```mermaid
flowchart TD
    subgraph "Training Mode"
        train["train.py"]
        metrics_vis["Metrics Visualization"]
        limited_render["Limited Environment Rendering"]
    end
    
    subgraph "Testing Mode"
        test["test.py"]
        full_render["Full Environment Rendering"]
        trajectory["Trajectory Visualization"]
        camera["Camera Tracking"]
    end
    
    train --> metrics_vis
    train -->|"Optional"| limited_render
    
    test --> full_render
    full_render --> trajectory
    full_render --> camera
```

Sources: [__pycache__/rocket.cpython-311.pyc:163-167]()

## Conclusion

The visualization system in the PPO Rocket Landing project provides comprehensive tools for both monitoring the training process and observing the agent's behavior. The environment rendering system creates a visual representation of the rocket and its environment, while the metrics visualization helps track and evaluate the learning progress.

---

