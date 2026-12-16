<!-- source: DeepWiki mcp.deepwiki.com · repo stepjam/RLBench · page 6 Integration · fetched 2026-11-13 -->

# Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rlbench_gym.py](examples/rlbench_gym.py)
- [tests/unit/test_gym.py](tests/unit/test_gym.py)

</details>



This page documents how to integrate RLBench with other frameworks and libraries, particularly reinforcement learning frameworks. RLBench is designed to work seamlessly with external tools to facilitate research and development in robotic manipulation. For information about specific tools included with RLBench, see [Tools](#7).

## Integration Architecture

RLBench is designed with a modular architecture that enables integration with popular reinforcement learning and robotics frameworks. The core integration approach involves exposing RLBench's task environments through standardized interfaces that other frameworks can consume.

```mermaid
graph TD
    subgraph "RLBench Core"
        ENV["Environment"]
        TASK_ENV["TaskEnvironment"]
        TASK["Task"]
        OBS["Observation"]
        ACT["ActionMode"]
    end

    subgraph "Integration Layer"
        GYM_ENV["Gymnasium Environment Wrapper"]
        OTHER["Other Framework Adapters"]
    end

    subgraph "External Frameworks"
        GYM["Gymnasium"]
        OTHER_FRAMEWORKS["Other RL/Robotics Frameworks"]
    end

    ENV --> TASK_ENV
    TASK_ENV --> TASK
    TASK_ENV --> OBS
    TASK_ENV --> ACT
    
    TASK_ENV --> GYM_ENV
    TASK_ENV --> OTHER
    
    GYM_ENV --> GYM
    OTHER --> OTHER_FRAMEWORKS
```

Sources: [examples/rlbench_gym.py]()

## Gymnasium Integration

RLBench provides built-in integration with the Gymnasium (formerly Gym) reinforcement learning framework, allowing you to use RLBench environments with standard Gymnasium-compatible RL algorithms and tools.

### Environment Registration

RLBench tasks are registered as Gymnasium environments following a consistent naming pattern:

```
rlbench/{task_name}-{observation_mode}-v0
```

Where:
- `task_name`: The name of the RLBench task (e.g., "reach_target", "stack_blocks")
- `observation_mode`: The type of observations provided by the environment (e.g., "state", "vision")
- `v0`: Version number of the environment

```mermaid
classDiagram
    class "gym.Env" {
        +reset()
        +step(action)
        +render()
        +close()
    }

    class "RLBenchEnv" {
        -task_env: TaskEnvironment
        -observation_mode: str
        -action_mode: ActionMode
        +reset()
        +step(action)
        +render()
        +close()
    }

    class "TaskEnvironment" {
        +reset()
        +step(action)
        +get_observation()
    }

    "gym.Env" <|-- "RLBenchEnv"
    "RLBenchEnv" --> "TaskEnvironment"
```

Sources: [tests/unit/test_gym.py:1-14](), [examples/rlbench_gym.py:1-5]()

### Using RLBench with Gymnasium

To use a RLBench task with Gymnasium, simply use the `gym.make()` function with the appropriate environment ID:

```python
import gymnasium as gym
import rlbench

# Create a RLBench environment with state-based observations
env = gym.make('rlbench/reach_target-state-v0')

# Or with vision-based observations
env = gym.make('rlbench/reach_target-vision-v0', render_mode="rgb_array")
```

Once created, you can interact with the environment using the standard Gymnasium interface:

```python
obs, info = env.reset()
action = env.action_space.sample()  # Random action
obs, reward, terminated, truncated, info = env.step(action)
```

Sources: [examples/rlbench_gym.py](), [tests/unit/test_gym.py:9-24]()

### Available Observation Modes

RLBench Gymnasium environments support different observation modes:

| Mode | Description | Observation Space |
|------|-------------|------------------|
| `state` | Low-dimensional state representation | Dict containing joint positions, gripper state, and task-specific low-dim state |
| `vision` | Vision-based observations | Dict containing camera images and low-dim state |

### Example: Basic Training Loop

Here's an example of a basic training loop using RLBench with Gymnasium:

```mermaid
sequenceDiagram
    participant Agent
    participant GymEnv as Gymnasium Environment
    participant RLBench as RLBench TaskEnvironment
    
    Agent->>GymEnv: gym.make('rlbench/reach_target-vision-v0')
    GymEnv->>RLBench: Create TaskEnvironment
    
    loop Training Loop
        Agent->>GymEnv: reset()
        GymEnv->>RLBench: reset()
        RLBench-->>GymEnv: observation
        GymEnv-->>Agent: observation
        
        loop Episode
            Agent->>Agent: policy(observation)
            Agent->>GymEnv: step(action)
            GymEnv->>RLBench: step(action)
            RLBench-->>GymEnv: observation, reward, terminated
            GymEnv-->>Agent: observation, reward, terminated, truncated, info
            
            alt terminated or truncated
                Agent->>GymEnv: reset()
                GymEnv->>RLBench: reset()
                RLBench-->>GymEnv: observation
                GymEnv-->>Agent: observation
            end
        end
    end
```

Sources: [examples/rlbench_gym.py:8-21]()

## Performance Considerations

When integrating RLBench with external frameworks, consider these performance aspects:

1. **Rendering**: Rendering increases step time, which may impact training speed
2. **Observation modes**: Vision-based observations require more computation than state-based ones
3. **Parallel environments**: Consider using parallel environments for faster training

The example below demonstrates how to benchmark the performance of a RLBench Gymnasium environment:

```python
from gymnasium.utils.performance import benchmark_step
fps = benchmark_step(env, target_duration=10)
print(f"FPS: {fps:.2f}")
```

Sources: [examples/rlbench_gym.py:19-20]()

## Integration with Other Frameworks

While Gymnasium integration is provided out-of-the-box, RLBench's modular design allows for integration with other frameworks by:

1. Creating a wrapper class that translates between RLBench's TaskEnvironment API and the target framework's interface
2. Handling observation and action space conversions between systems
3. Managing environment lifecycle (creation, reset, stepping, and closing)

```mermaid
graph TD
    subgraph "Your Integration"
        WRAPPER["Custom Framework Wrapper"]
        CONVERTERS["Observation/Action Converters"]
    end
    
    subgraph "RLBench"
        TASK_ENV["TaskEnvironment"]
        OBS_CONFIG["ObservationConfig"]
        ACTION_MODE["ActionMode"]
    end
    
    subgraph "Target Framework"
        FRAMEWORK["Framework Environment Interface"]
        AGENTS["Learning Agents"]
    end
    
    WRAPPER --> TASK_ENV
    WRAPPER --> OBS_CONFIG
    WRAPPER --> ACTION_MODE
    WRAPPER --> CONVERTERS
    WRAPPER --> FRAMEWORK
    FRAMEWORK --> AGENTS
```

The key components for creating custom integrations include:

1. **Environment Creation**: Initializing the RLBench Environment and TaskEnvironment
2. **Observation Space Definition**: Mapping RLBench observations to the target framework's format
3. **Action Space Definition**: Converting actions from the target framework to RLBench-compatible format
4. **Step and Reset Logic**: Managing environment stepping and reset operations

Sources: [examples/rlbench_gym.py]()

## Testing Integrations

RLBench includes tests for verifying the correctness of its Gymnasium integration, which can serve as a template for testing custom integrations:

```python
# Key aspects to test in an integration:
# 1. Environment creation
# 2. Reset functionality (including seed reproduction)
# 3. Step functionality
# 4. Rendering
# 5. Action and observation space compatibility
```

Sources: [tests/unit/test_gym.py:9-24]()

---

