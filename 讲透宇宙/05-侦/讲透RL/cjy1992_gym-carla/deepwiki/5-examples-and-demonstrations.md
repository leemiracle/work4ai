<!-- source: DeepWiki mcp.deepwiki.com · repo cjy1992/gym-carla · page 5 Examples and Demonstrations · fetched 2026-12-07 -->

# Examples and Demonstrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figures/DRL.gif](figures/DRL.gif)
- [figures/obs.png](figures/obs.png)
- [figures/perception.gif](figures/perception.gif)
- [figures/roundabout.gif](figures/roundabout.gif)
- [figures/town.gif](figures/town.gif)

</details>



This page provides visual examples and demonstrations of the gym-carla environment in action, showcasing key functionality including multi-modal perception, route planning, and autonomous driving scenarios. The examples illustrate how the `CarlaEnv` wrapper integrates with CARLA simulation to provide rich observation data for reinforcement learning applications.

For configuration details and parameter customization, see [Configuration and Parameters](#4). For detailed explanation of observation types, see [Observation Space](#2.1).

## Environment Setup and Basic Operation

The gym-carla environment demonstrates standard OpenAI Gym interface compatibility while providing CARLA-specific autonomous driving functionality. The basic operation follows the standard reinforcement learning loop with environment reset, step execution, and observation collection.

```mermaid
graph TB
    subgraph "Basic Operation Flow"
        A["`gym.make('carla-v0')`"] --> B["`env.reset()`"]
        B --> C["`CarlaEnv._reset()`"]
        C --> D["`world.tick()`"]
        D --> E["`get_observation()`"]
        E --> F["Multi-modal Observation Dict"]
        F --> G["`env.step(action)`"]
        G --> H["`apply_control()`"]
        H --> D
    end
    
    subgraph "Core Components"
        I["RoutePlanner"] --> E
        J["BirdeyeRender"] --> E
        K["MapImage"] --> J
        L["Misc utilities"] --> E
    end
```

The environment initialization creates connections to the CARLA server and spawns the ego vehicle along with background traffic and pedestrians according to the configured parameters.

**Sources:** [gym_carla/envs/carla_env.py:1-50](), [test.py:1-30]()

## Town Navigation Demonstration

The system supports multiple CARLA towns with different road layouts and complexity levels. The town demonstration shows the ego vehicle navigating through urban environments with proper lane following and traffic interaction.

```mermaid
graph LR
    subgraph "Town Scenario Components"
        A["CARLA World"] --> B["`CarlaEnv.get_observation()`"]
        B --> C["`BirdeyeRender.render()`"]
        B --> D["`RoutePlanner.run_step()`"]
        C --> E["Birdeye View Image"]
        D --> F["Waypoint Navigation"]
        
        G["`params['town']`"] --> A
        H["`params['number_of_vehicles']`"] --> A
        I["`params['number_of_walkers']`"] --> A
    end
```

The town navigation demonstrates:
- Dynamic traffic scenarios with multiple vehicles
- Pedestrian interactions
- Lane keeping and route following
- Real-time birdeye view rendering

**Sources:** [figures/town.gif](), [gym_carla/envs/carla_env.py:150-200](), [gym_carla/envs/route_planner.py:1-50]()

## Roundabout Scenario Example

The roundabout scenario represents a complex driving situation requiring sophisticated decision-making and vehicle coordination. This demonstration showcases the environment's ability to handle multi-agent interactions in challenging traffic scenarios.

```mermaid
graph TB
    subgraph "Roundabout Navigation"
        A["Ego Vehicle Entry"] --> B["`RoutePlanner.get_waypoint()`"]
        B --> C["Yield to Traffic"]
        C --> D["Enter Roundabout"]
        D --> E["Navigate to Exit"]
        E --> F["Exit Roundabout"]
        
        G["`collision_sensor`"] --> H["Collision Detection"]
        I["`lane_invasion_sensor`"] --> J["Lane Violation Check"]
        K["Background Vehicles"] --> C
    end
    
    subgraph "Observation Generation"
        L["`get_camera_img()`"] --> M["RGB Camera View"]
        N["`get_lidar_img()`"] --> O["LiDAR Point Cloud"]
        P["`BirdeyeRender.render()`"] --> Q["Semantic Birdeye View"]
        R["`get_state_info()`"] --> S["State Vector"]
    end
```

Key features demonstrated:
- Complex multi-vehicle coordination
- Sensor fusion from camera, LiDAR, and semantic views
- Real-time decision making under uncertainty
- Collision avoidance and traffic rule compliance

**Sources:** [figures/roundabout.gif](), [gym_carla/envs/carla_env.py:250-300](), [gym_carla/envs/misc.py:1-100]()

## Multi-Modal Observation Examples

The environment provides rich multi-modal observations combining visual, spatial, and state information. Each observation type captures different aspects of the driving environment.

| Observation Type | Source Function | Description |
|------------------|----------------|-------------|
| Camera Image | `get_camera_img()` | RGB front-facing camera view |
| LiDAR Birdeye | `get_lidar_img()` | Top-down LiDAR point cloud visualization |
| Birdeye Render | `BirdeyeRender.render()` | Semantic segmentation with route overlay |
| State Vector | `get_state_info()` | Vehicle dynamics and navigation metrics |
| PIXOR (optional) | Various PIXOR functions | Object detection and tracking data |

```mermaid
graph TB
    subgraph "Observation Pipeline"
        A["CARLA Sensors"] --> B["`CarlaEnv.get_observation()`"]
        B --> C["`get_camera_img()`"]
        B --> D["`get_lidar_img()`"]
        B --> E["`BirdeyeRender.render()`"]
        B --> F["`get_state_info()`"]
        
        C --> G["RGB Image Array"]
        D --> H["LiDAR Intensity Map"]
        E --> I["Semantic Birdeye View"]
        F --> J["State Feature Vector"]
        
        K["`params['pixor']`"] --> L["`get_pixor_observation()`"]
        L --> M["Object Detection Data"]
    end
    
    subgraph "State Information"
        N["Lateral Distance"] --> J
        O["Heading Error"] --> J
        P["Vehicle Speed"] --> J
        Q["Distance to Vehicle"] --> J
    end
```

The state vector includes normalized metrics for:
- **Lateral Distance**: Deviation from lane center
- **Heading Error**: Angular difference from desired direction  
- **Speed**: Current velocity magnitude
- **Vehicle Front**: Distance to leading vehicle

**Sources:** [gym_carla/envs/carla_env.py:400-500](), [gym_carla/envs/misc.py:150-250]()

## Rendering System Visualization

The `BirdeyeRender` system provides real-time top-down visualization combining static map elements with dynamic scene information. This rendering system supports both human observation and algorithmic processing.

```mermaid
graph LR
    subgraph "Rendering Components"
        A["`MapImage.generate()`"] --> B["Static Map Layer"]
        C["`BirdeyeRender.render()`"] --> D["Dynamic Scene Layer"]
        
        E["CARLA Map"] --> A
        F["Vehicle Positions"] --> C
        G["Waypoint Route"] --> C
        H["Pedestrians"] --> C
        
        B --> I["`pygame.Surface`"]
        D --> I
        I --> J["Composite Birdeye View"]
    end
    
    subgraph "Coordinate Systems"
        K["`world_to_pixel()`"] --> L["Pixel Coordinates"]
        M["CARLA World Coords"] --> K
        N["Camera Transform"] --> O["Ego-Centric View"]
    end
```

The rendering pipeline:
1. **Static Layer**: Pre-rendered road network from `MapImage`
2. **Dynamic Layer**: Real-time vehicle and pedestrian positions
3. **Route Overlay**: Planned waypoint sequence visualization
4. **Coordinate Transformation**: World coordinates to pixel space mapping

**Sources:** [gym_carla/envs/render.py:1-100](), [gym_carla/envs/render.py:200-300](), [gym_carla/envs/misc.py:200-250]()

## Deep Reinforcement Learning Training Example

The environment integrates seamlessly with deep reinforcement learning frameworks, supporting both discrete and continuous action spaces for autonomous driving policy training.

```mermaid
graph TB
    subgraph "DRL Training Loop"
        A["RL Agent"] --> B["`env.step(action)`"]
        B --> C["`CarlaEnv._step()`"]
        C --> D["`apply_control()`"]
        D --> E["CARLA Vehicle Control"]
        E --> F["`world.tick()`"]
        F --> G["`get_observation()`"]
        G --> H["Multi-Modal Obs"]
        H --> I["`compute_reward()`"]
        I --> J["Reward Signal"]
        J --> A
    end
    
    subgraph "Action Processing"
        K["Discrete Actions"] --> L["`DISCRETE_ACTIONS`"]
        L --> M["Throttle/Brake/Steer"]
        N["Continuous Actions"] --> O["Direct Control Values"]
        O --> M
        M --> D
    end
    
    subgraph "Reward Components"
        P["Speed Reward"] --> I
        Q["Distance Traveled"] --> I
        R["Collision Penalty"] --> I
        S["Lane Departure Penalty"] --> I
    end
```

Training features:
- **Action Spaces**: Support for both discrete and continuous control
- **Multi-Modal Input**: Camera, LiDAR, and state vector observations
- **Reward Shaping**: Configurable reward components for different behaviors
- **Episode Management**: Automatic reset on collision or completion

**Sources:** [figures/DRL.gif](), [gym_carla/envs/carla_env.py:300-400](), [test.py:50-100]()

## Example Output Data Structure

The environment returns observations in a structured dictionary format compatible with modern RL frameworks:

```python
observation = {
    'camera': np.array,      # RGB image (height, width, 3)
    'lidar': np.array,       # LiDAR birdeye view (height, width, 3) 
    'birdeye': np.array,     # Semantic birdeye view (height, width, 3)
    'state': np.array,       # State vector [lateral_dist, heading_error, speed, vehicle_front]
}

# Optional PIXOR observations when enabled
if params['pixor']:
    observation.update({
        'vh_clas': np.array,     # Vehicle classification
        'vh_regr': np.array,     # Vehicle regression  
        'roadmap': np.array,     # Road network map
        'pixor_state': np.array  # Ego vehicle state
    })
```

This standardized observation format enables seamless integration with popular RL libraries like Stable-Baselines3, Ray RLlib, and custom training frameworks.

**Sources:** [gym_carla/envs/carla_env.py:500-550](), [gym_carla/envs/carla_env.py:600-650]()

---

