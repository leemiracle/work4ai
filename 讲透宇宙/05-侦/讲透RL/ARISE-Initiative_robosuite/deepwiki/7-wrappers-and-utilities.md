<!-- source: DeepWiki mcp.deepwiki.com · repo ARISE-Initiative/robosuite · page 7 Wrappers and Utilities · fetched 2026-11-13 -->

# Wrappers and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [robosuite/scripts/playback_demonstrations_from_hdf5.py](robosuite/scripts/playback_demonstrations_from_hdf5.py)
- [robosuite/scripts/tune_joints.py](robosuite/scripts/tune_joints.py)
- [robosuite/utils/mjcf_utils.py](robosuite/utils/mjcf_utils.py)
- [robosuite/wrappers/data_collection_wrapper.py](robosuite/wrappers/data_collection_wrapper.py)
- [robosuite/wrappers/demo_sampler_wrapper.py](robosuite/wrappers/demo_sampler_wrapper.py)

</details>



Robosuite provides an extensive system of wrappers and utilities that extend core environment functionality for research applications. These include environment adapters for external frameworks, data collection tools for demonstration learning, domain randomization for sim-to-real transfer, and utilities for MJCF model manipulation. The system is designed to be modular and composable.

## Architecture Overview

### Wrapper System Design

The wrapper system follows a decorator pattern where each wrapper extends environment functionality while preserving the base interface. All wrappers inherit from the base `Wrapper` class in `robosuite.wrappers`.

```mermaid
graph TB
    subgraph "Core Environment Hierarchy"
        A[MujocoEnv] --> B[RobotEnv] 
        B --> C[ManipulationEnv]
        C --> D["Task Environments<br/>(Lift, Stack, etc.)"]
    end
    
    subgraph "Wrapper Layer"
        E[Wrapper] --> F1[DataCollectionWrapper]
        E --> F2[GymWrapper] 
        E --> F3[DemoSamplerWrapper]
        E --> F4[DomainRandomizationWrapper]
        E --> F5[VisualizationWrapper]
    end
    
    subgraph "Utility Modules"
        G[mjcf_utils] --> H1[new_element]
        G --> H2[add_prefix]
        G --> H3[CustomMaterial]
        I[log_utils] --> J1[ROBOSUITE_DEFAULT_LOGGER]
        I --> J2[rs_assert]
    end
    
    D --> E
    F1 --> K["Demo Collection Pipeline"]
    F2 --> L["RL Framework Integration"]
    F3 --> M["Learning from Demonstrations"]
```

### Core Wrapper Methods

All wrappers implement the standard environment interface by forwarding calls to the wrapped environment and optionally modifying behavior:

| Method | Purpose |
|--------|---------|
| `reset()` | Environment initialization with wrapper-specific logic |
| `step(action)` | Action execution with data capture or modification |
| `render()` | Visualization with potential wrapper enhancements |
| `close()` | Cleanup including wrapper-specific resource management |

Sources: [robosuite/wrappers/data_collection_wrapper.py:16-27](), [robosuite/wrappers/demo_sampler_wrapper.py:18-90]()

## Key Wrappers

### GymWrapper

The `GymWrapper` adapts robosuite environments to be compatible with the OpenAI Gym/Gymnasium API, making it easy to use robosuite with learning frameworks that expect Gym-like interfaces.

```mermaid
classDiagram
    class Wrapper {
        +env
        +reset()
        +step(action)
        +render()
        +close()
    }
    
    class GymWrapper {
        +env
        +observation_space
        +action_space
        +flatten_obs
        +keys
        +reset(seed)
        +step(action)
        +compute_reward()
        +close()
        -_flatten_obs()
        -_filter_obs()
    }
    
    Wrapper <|-- GymWrapper
    GymWrapper --|> gym.Env
```

Key features:
- Supports both Gymnasium and legacy Gym interfaces
- Handles flattening of observation dictionaries if desired
- Properly converts action and observation spaces to Gym format
- Provides standardized reset and step methods that return data in Gym format

Example usage:

```python
# Create a robosuite environment with the GymWrapper
env = GymWrapper(
    suite.make(
        "Lift",
        robots="Panda",
        has_renderer=True,
        use_camera_obs=False
    )
)

# Now usable with standard Gym/Gymnasium patterns
obs, info = env.reset(seed=0)
action = env.action_space.sample()
obs, reward, terminated, truncated, info = env.step(action)
```

Sources: [robosuite/wrappers/gym_wrapper.py:26-179](robosuite/wrappers/gym_wrapper.py:26-179), [robosuite/demos/demo_gym_functionality.py:30-61](robosuite/demos/demo_gym_functionality.py:30-61)

## Data Collection System

### DataCollectionWrapper Implementation

The `DataCollectionWrapper` captures simulation trajectories for demonstration collection and imitation learning. It implements a sophisticated episode management system with configurable data collection and storage frequencies.

```mermaid
flowchart TD
    A[reset] --> B["_start_new_episode()"]
    B --> C["Store _current_task_instance_xml"]
    B --> D["Store _current_task_instance_state"]  
    B --> E[has_interaction = False]
    
    F[step] --> G{has_interaction?}
    G -->|No| H["_on_first_interaction()"]
    G -->|Yes| I["Normal step processing"]
    
    H --> J["Create ep_directory with timestamp"]
    H --> K["Save model.xml to disk"]
    H --> L["Save ep_meta.json"]
    H --> M["Store initial state"]
    
    I --> N{t % collect_freq == 0?}
    N -->|Yes| O["Append sim state to self.states"]
    N -->|Yes| P["Store action info to self.action_infos"]
    
    I --> Q{env._check_success()?}
    Q -->|Yes| R["Set self.successful = True"]
    
    I --> S{t % flush_freq == 0?}
    S -->|Yes| T["_flush() - Save data to .npz file"]
    T --> U["Clear self.states and self.action_infos"]
```

### Data Storage Format

The wrapper creates a structured directory layout for each episode:

| File | Content |
|------|---------|
| `model.xml` | MuJoCo model definition for the episode |
| `ep_meta.json` | Episode metadata from `env.get_ep_meta()` |
| `state_*.npz` | Simulation states, actions, and success flag |

### Key Implementation Details

The `DataCollectionWrapper` implements several critical features:

- **Deterministic Playback**: Uses `env.reset_from_xml_string()` and `env.sim.set_state_from_flattened()` to ensure recorded trajectories can be replayed deterministically [robosuite/wrappers/data_collection_wrapper.py:78-84]()

- **Memory Management**: Flushes data to disk every `flush_freq` steps to prevent memory overflow during long collection sessions [robosuite/wrappers/data_collection_wrapper.py:194-196]()

- **Episode Tracking**: Creates unique episode directories using timestamps to avoid conflicts [robosuite/wrappers/data_collection_wrapper.py:100-104]()

- **Action Information**: Stores both relative actions and absolute actions (if available) for comprehensive replay capability [robosuite/wrappers/data_collection_wrapper.py:180-188]()

### Integration with Demonstration Scripts

The collected data integrates with `playback_demonstrations_from_hdf5.py` for trajectory visualization and verification:

```mermaid
graph LR
    A[DataCollectionWrapper] --> B[Episode directories]
    B --> C[model.xml + states.npz]
    C --> D[convert_to_hdf5.py]
    D --> E[demo.hdf5]
    E --> F[playback_demonstrations_from_hdf5.py]
    F --> G[Trajectory visualization]
```

Sources: [robosuite/wrappers/data_collection_wrapper.py:16-207](), [robosuite/scripts/playback_demonstrations_from_hdf5.py:26-110]()

### DomainRandomizationWrapper

The `DomainRandomizationWrapper` adds support for domain randomization, which is crucial for sim-to-real transfer by randomizing visual and physical properties of the simulation.

```mermaid
graph TD
    subgraph "DomainRandomizationWrapper"
        A["Randomize Domain"] --> B1["TextureModder"]
        A --> B2["CameraModder"]
        A --> B3["LightingModder"]
        A --> B4["DynamicsModder"]
        
        B1 --> C1["Randomize Colors"]
        B1 --> C2["Randomize Textures"]
        
        B2 --> D1["Randomize Position"]
        B2 --> D2["Randomize Rotation"]
        B2 --> D3["Randomize FOV"]
        
        B3 --> E1["Randomize Light Position"]
        B3 --> E2["Randomize Light Direction"]
        B3 --> E3["Randomize Light Properties"]
        
        B4 --> F1["Randomize Mass/Inertia"]
        B4 --> F2["Randomize Friction"]
        B4 --> F3["Randomize Joint Properties"]
    end
```

Key features:
- Supports randomization of visual elements (colors, textures, camera parameters, lighting)
- Supports randomization of physical properties (mass, friction, joint parameters)
- Can randomize on reset or at specified intervals during episodes
- Provides control over randomization parameters
- Maintains default values to restore original environment state

Example usage:

```python
# Create a robosuite environment with the DomainRandomizationWrapper
env = DomainRandomizationWrapper(
    suite.make(
        "Lift",
        robots="Panda",
        has_renderer=True
    ),
    randomize_color=True,
    randomize_camera=True,
    randomize_lighting=True,
    randomize_dynamics=True,
    randomize_on_reset=True
)

# Environment interaction with randomization
env.reset()  # Domain is randomized on reset
for _ in range(1000):
    action = ...  # Your control policy
    obs, reward, done, info = env.step(action)  # Domain may be randomized during steps
    if done:
        break
```

Sources: [robosuite/wrappers/domain_randomization_wrapper.py:84-275](robosuite/wrappers/domain_randomization_wrapper.py:84-275), [robosuite/demos/demo_domain_randomization.py:1-78](robosuite/demos/demo_domain_randomization.py:1-78), [robosuite/utils/mjmod.py:20-779](robosuite/utils/mjmod.py:20-779)

### DemoSamplerWrapper

The `DemoSamplerWrapper` provides functionality to initialize environment states from demonstrations, which is useful for learning from demonstration or curriculum learning approaches.

```mermaid
graph TD
    subgraph "DemoSamplerWrapper Sampling Methods"
        A["sample()"] --> B{{"Sampling Scheme"}}
        B -->|"random"| C["_random_sample()"]
        B -->|"uniform"| D["_uniform_sample()"]
        B -->|"forward"| E["_forward_sample_open_loop()"]
        B -->|"reverse"| F["_reverse_sample_open_loop()"]
        
        C --> G["Normal env.reset()"]
        D --> H["Uniform state from demonstrations"]
        E --> I["States from beginning window"]
        F --> J["States from ending window"]
        
        I --> K["Growing window size"]
        J --> K
    end
```

Key features:
- Supports multiple sampling schemes for initializing environments from demonstrations
- Can mix normal environment resets with demonstration sampling
- Provides curriculum-like functionality with "forward" and "reverse" sampling schemes
- Compatible with demonstrations collected using the DataCollectionWrapper

Example usage:

```python
# Create a robosuite environment with the DemoSamplerWrapper
env = DemoSamplerWrapper(
    suite.make(
        "Lift",
        robots="Panda",
        has_renderer=True
    ),
    demo_path="path/to/demos",
    sampling_schemes=("uniform", "random"),
    scheme_ratios=(0.8, 0.2)
)

# Environment states will be sampled from demonstrations on reset
obs = env.reset()  # 80% chance of sampling from demonstrations, 20% normal reset
```

Sources: [robosuite/wrappers/demo_sampler_wrapper.py:18-316](robosuite/wrappers/demo_sampler_wrapper.py:18-316)

## Utilities for Domain Randomization

Robosuite includes several utility classes for domain randomization that are used by the `DomainRandomizationWrapper`. These modders provide fine-grained control over different aspects of the simulation.

```mermaid
classDiagram
    class BaseModder {
        +sim
        +random_state
        +update_sim(sim)
        +model
    }
    
    class TextureModder {
        +randomize()
        +save_defaults()
        +restore_defaults()
        +rand_rgb()
        +rand_checker()
        +rand_noise()
        +rand_gradient()
        +whiten_materials()
    }
    
    class LightingModder {
        +randomize()
        +save_defaults()
        +restore_defaults()
        +get_pos()
        +set_pos()
        +get_dir()
        +set_dir()
        +get_active()
        +set_active()
        +get_specular()
        +set_specular()
        +get_ambient()
        +set_ambient()
        +get_diffuse()
        +set_diffuse()
    }
    
    class CameraModder {
        +randomize()
        +save_defaults()
        +restore_defaults()
        +get_fovy()
        +set_fovy()
        +get_quat()
        +set_quat()
        +get_pos()
        +set_pos()
    }
    
    class DynamicsModder {
        +randomize()
        +save_defaults()
        +restore_defaults()
        +randomize_density()
        +randomize_body()
        +randomize_geom()
        +randomize_joint()
    }
    
    BaseModder <|-- TextureModder
    BaseModder <|-- LightingModder
    BaseModder <|-- CameraModder
    BaseModder <|-- DynamicsModder
```

Each modder follows a common pattern:
1. `save_defaults()` - Records the original parameters
2. `randomize()` - Applies randomization to the simulation
3. `restore_defaults()` - Reverts back to the original parameters

These utilities can be used independently or in combination with the `DomainRandomizationWrapper`.

Sources: [robosuite/utils/mjmod.py:20-779](robosuite/utils/mjmod.py:20-779)

## MJCF Utilities System

### XML Model Manipulation

The `mjcf_utils` module provides comprehensive tools for programmatic MJCF (MuJoCo XML Format) manipulation, essential for model generation and modification in robosuite.

```mermaid
graph TB
    subgraph "mjcf_utils Core Functions"
        A[new_element] --> B["Create ET.Element with attributes"]
        C[new_joint] --> D["Generate joint XML elements"]
        E[new_actuator] --> F["Create actuator elements with transmission"]
        G[new_site] --> H["Generate site markers for visualization"]
        I[new_geom] --> J["Create geometry elements"]
        K[new_body] --> L["Generate body containers"]
        M[new_inertial] --> N["Define mass and inertia properties"]
    end
    
    subgraph "Material and Texture System"
        O[CustomMaterial] --> P["Procedural material generation"]
        P --> Q["texture + material attribute pairs"]
        R[add_material] --> S["Apply materials to visual geoms"]
        T[recolor_collision_geoms] --> U["Modify collision geometry colors"]
    end
    
    subgraph "XML Tree Operations"
        V[add_prefix] --> W["Namespace management for model composition"]
        X[sort_elements] --> Y["Group elements by type and properties"]
        Z[find_elements] --> AA["Search XML tree by tag/attributes"]
        BB[find_parent] --> CC["Navigate XML hierarchy"]
    end
```

### Material and Texture Management

The `CustomMaterial` class enables procedural generation of textures and materials with sophisticated attribute handling:

| Texture Type | Implementation | Use Case |
|--------------|----------------|----------|
| File-based | `TEXTURES` dictionary mapping | Pre-defined textures from assets |
| RGBA procedural | PIL Image generation | Runtime color specification |
| Built-in patterns | `builtin="flat"` etc. | MuJoCo native patterns |

### XML Element Factory Functions

The utility provides factory functions for all major MuJoCo elements with automatic attribute conversion:

```mermaid
classDiagram
    class ElementFactory {
        +new_element(tag, name, **kwargs)
        +convert_to_string(inp)
        +array_to_string(array)
        +string_to_array(string)
    }
    
    class SpecificFactories {
        +new_joint(name, **kwargs)
        +new_actuator(name, joint, act_type)
        +new_site(name, rgba, pos, size)
        +new_geom(name, type, size, pos, group)
        +new_body(name, pos)
        +new_inertial(pos, mass)
    }
    
    ElementFactory <|-- SpecificFactories
```

### Advanced XML Manipulation

#### Prefix Management for Model Composition

The `add_prefix()` function enables safe model composition by adding namespace prefixes to named attributes:

- Searches through `MUJOCO_NAMED_ATTRIBUTES` set [robosuite/utils/mjcf_utils.py:61-91]()
- Applies prefixes to prevent naming conflicts during model merging
- Supports exclude filters for selective prefix application

#### Element Sorting and Organization  

The `sort_elements()` function uses `_element_filter()` to categorize XML elements:

| Category | Elements | Purpose |
|----------|----------|---------|
| `root_body` | Top-level body | Main robot/object structure |
| `bodies` | Nested body elements | Kinematic hierarchy |
| `joints` | Joint definitions | DOF specification |
| `actuators` | Motor elements | Control interface |
| `contact_geoms` | Group 0 geoms | Collision detection |
| `visual_geoms` | Group 1 geoms | Rendering |
| `sensors` | Sensor elements | Observation interface |

### Utilities for Model Persistence

The module includes functions for saving and loading simulation models:

- `save_sim_model(sim, fname)` - Exports current simulation state to XML [robosuite/utils/mjcf_utils.py:861-870]()
- `xml_path_completion(xml_path, root)` - Resolves relative asset paths [robosuite/utils/mjcf_utils.py:236-255]()
- `get_ids(sim, elements, element_type)` - Converts element names to MuJoCo IDs [robosuite/utils/mjcf_utils.py:873-912]()

Sources: [robosuite/utils/mjcf_utils.py:1-913]()

## Integration and Usage Patterns

The wrappers in robosuite are designed to be composable, allowing you to stack multiple wrappers to achieve combined functionality.

```mermaid
graph LR
    A["Base Environment"] --> B["DataCollectionWrapper"]
    B --> C["DomainRandomizationWrapper"]
    C --> D["GymWrapper"]
    D --> E["RL Training Loop"]
```

Common usage patterns include:

1. **Using GymWrapper for RL frameworks**:
   ```python
   env = GymWrapper(suite.make("Lift", robots="Panda"))
   # Now compatible with Stable Baselines, RLlib, etc.
   ```

2. **Collecting demonstrations**:
   ```python
   env = DataCollectionWrapper(
       suite.make("Lift", robots="Panda"),
       directory="demos"
   )
   # Run environment with human or scripted policy
   ```

3. **Learning from demonstrations**:
   ```python
   env = DemoSamplerWrapper(
       suite.make("Lift", robots="Panda"),
       demo_path="demos"
   )
   # Train policy with states sampled from demonstrations
   ```

4. **Sim-to-real transfer with domain randomization**:
   ```python
   env = DomainRandomizationWrapper(
       suite.make("Lift", robots="Panda"),
       randomize_dynamics=True
   )
   # Train robust policy that can handle parameter variations
   ```

5. **Combined usage for imitation learning with domain randomization**:
   ```python
   base_env = suite.make("Lift", robots="Panda")
   env = GymWrapper(
       DomainRandomizationWrapper(
           DemoSamplerWrapper(
               base_env,
               demo_path="demos"
           ),
           randomize_dynamics=True
       )
   )
   # Train with demonstrations, domain randomization, and Gym compatibility
   ```

Sources: [robosuite/wrappers/gym_wrapper.py:26-179](robosuite/wrappers/gym_wrapper.py:26-179), [robosuite/wrappers/data_collection_wrapper.py:16-206](robosuite/wrappers/data_collection_wrapper.py:16-206), [robosuite/wrappers/domain_randomization_wrapper.py:84-275](robosuite/wrappers/domain_randomization_wrapper.py:84-275), [robosuite/wrappers/demo_sampler_wrapper.py:18-316](robosuite/wrappers/demo_sampler_wrapper.py:18-316), [robosuite/demos/demo_gym_functionality.py:30-61](robosuite/demos/demo_gym_functionality.py:30-61)

## Demonstration and Utility Tools

### Demonstration Playback System

The `playback_demonstrations_from_hdf5.py` script provides comprehensive demonstration replay capabilities with two operational modes:

```mermaid
flowchart TD
    A[Load demo.hdf5] --> B[Extract env_name and env_info]
    B --> C[Create robosuite environment]
    C --> D{Playback Mode}
    
    D -->|"--use-actions"| E[Action Replay Mode]
    D -->|Default| F[State Replay Mode]
    
    E --> G["Load initial state with sim.set_state_from_flattened()"]
    G --> H["Execute actions with env.step()"]
    H --> I["Verify state consistency with recorded states"]
    
    F --> J["Iterate through recorded states"]
    J --> K["Force states with sim.set_state_from_flattened()"]
    K --> L["Update visualization with sim.forward()"]
```

#### Implementation Details

**Action Replay Mode** (`--use-actions` flag):
- Loads initial state from `states[0]` [robosuite/scripts/playback_demonstrations_from_hdf5.py:82-83]()
- Executes recorded actions through `env.step()` [robosuite/scripts/playback_demonstrations_from_hdf5.py:89-91]()
- Validates deterministic execution by comparing resulting states [robosuite/scripts/playback_demonstrations_from_hdf5.py:95-98]()

**State Replay Mode** (default):
- Directly applies recorded states without action execution [robosuite/scripts/playback_demonstrations_from_hdf5.py:103-105]()
- Useful for visualization when action determinism is not required

### Interactive Joint Tuning

The `tune_joints.py` script provides real-time robot joint position adjustment through keyboard control:

```mermaid
classDiagram
    class KeyboardHandler {
        +env: MujocoEnv
        +delta: float
        +active_robot_num: int
        +active_arm_joint: int
        +active_arm: str
        +current_joints_pos: np.array
        +listener: Listener
        +on_press(key)
        +on_release(key)
        +set_joint_positions(qpos)
        -_check_valid_joint(i)
        -_toggle_arm()
        -_update_joint_position(i, delta)
    }
    
    class ControlMapping {
        +"1-9": "Select active joint"
        +"UP/DOWN": "Increment/decrement joint"
        +"LEFT/RIGHT": "Adjust delta value"
        +"t": "Toggle robot/arm"
        +"r": "Reset joints to zero"
    }
    
    KeyboardHandler --> ControlMapping
```

#### Multi-Robot and Multi-Arm Support

The system handles complex robot configurations:

- **Single-arm robots**: Toggle between different robots using `active_robot_num` [robosuite/scripts/tune_joints.py:182-183]()
- **Dual-arm robots**: Toggle between left/right arms using `active_arm` [robosuite/scripts/tune_joints.py:184-186]()
- **Joint indexing**: 1-indexed joint selection with validation [robosuite/scripts/tune_joints.py:160-175]()

### Demonstration Sampling Integration

The `DemoSamplerWrapper` enables curriculum learning through configurable demonstration sampling schemes:

```mermaid
graph TB
    A[DemoSamplerWrapper] --> B[Load demo.hdf5]
    B --> C[Validate environment compatibility]
    C --> D{Sampling Scheme Selection}
    
    D -->|"random"| E["_random_sample()"]
    D -->|"uniform"| F["_uniform_sample()"]  
    D -->|"forward"| G["_forward_sample_open_loop()"]
    D -->|"reverse"| H["_reverse_sample_open_loop()"]
    
    E --> I["Return None - normal env.reset()"]
    F --> J["Uniform random state from any demonstration"]
    G --> K["Sample from growing window at demo start"]
    H --> L["Sample from growing window at demo end"]
    
    J --> M[sim.set_state_from_flattened]
    K --> M
    L --> M
```

#### Curriculum Learning Implementation

**Open-loop sampling schemes** provide progressive difficulty:

- `forward`: Starts from demonstration beginnings, gradually exposes later states [robosuite/wrappers/demo_sampler_wrapper.py:276-290]()
- `reverse`: Starts from demonstration endings, gradually exposes earlier states [robosuite/wrappers/demo_sampler_wrapper.py:239-253]()
- Window size increases every `open_loop_increment_freq` samples [robosuite/wrappers/demo_sampler_wrapper.py:249-253]()

#### XML Model Handling

For demonstrations with varied object properties (`need_xml=True`):
- Retrieves model XML from `demo_file["data/{}"].attrs["model_file"]` [robosuite/wrappers/demo_sampler_wrapper.py:312]()
- Applies model through `env.reset_from_xml_string()` [robosuite/wrappers/demo_sampler_wrapper.py:159]()
- Ensures environment matches demonstration conditions

Sources: [robosuite/scripts/playback_demonstrations_from_hdf5.py:26-110](), [robosuite/scripts/tune_joints.py:26-316](), [robosuite/wrappers/demo_sampler_wrapper.py:18-317]()

## Logging Utilities

Robosuite provides logging utilities for structured logging, error handling, and assertions. These utilities help with debugging and tracking the execution of your application.

```mermaid
classDiagram
    class DefaultLogger {
        +logger_name
        +__init__(logger_name, console_logging_level, file_logging_level)
        +get_logger()
    }
    
    class FileFormatter {
        +format(record)
    }
    
    class ConsoleFormatter {
        +format(record)
    }
    
    DefaultLogger --> FileFormatter
    DefaultLogger --> ConsoleFormatter
```

Key features:
- Color-coded log levels for better readability
- File logging for persistent records
- Console logging for immediate feedback
- Assertion utilities for validating conditions

Example usage:

```python
from robosuite.utils.log_utils import rs_assert, ROBOSUITE_DEFAULT_LOGGER

# Use the default logger
ROBOSUITE_DEFAULT_LOGGER.info("Starting simulation")

# Use the assertion utility
rs_assert(valid_condition, "Invalid condition encountered")
```

Sources: [robosuite/utils/log_utils.py:1-150](robosuite/utils/log_utils.py:1-150)

## Summary

Robosuite's wrappers and utilities provide a comprehensive toolkit for:
- Framework compatibility (GymWrapper)
- Data collection and demonstration learning (DataCollectionWrapper, DemoSamplerWrapper)
- Domain randomization for sim-to-real transfer (DomainRandomizationWrapper)
- MuJoCo model manipulation (MJCF utilities)
- Debugging and logging (Logging utilities)

These components can be used individually or combined to create sophisticated robotics research applications. They are designed to be modular, composable, and easy to use, extending the core functionality of robosuite environments.

---

