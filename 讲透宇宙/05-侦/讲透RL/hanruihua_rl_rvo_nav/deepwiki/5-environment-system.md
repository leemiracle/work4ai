<!-- source: DeepWiki mcp.deepwiki.com · repo hanruihua/rl_rvo_nav · page 5 Environment System · fetched 2026-12-07 -->

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_env/gym_env/envs/mrnav.py](gym_env/gym_env/envs/mrnav.py)
- [gym_env/readme.md](gym_env/readme.md)

</details>



## Purpose and Scope

The Environment System provides the multi-robot navigation simulation environment for reinforcement learning training and evaluation. It implements a Gym-compatible interface that wraps the intelligent-robot-simulator v2.5, integrating RVO-based collision avoidance rewards and supporting various world configurations for different training scenarios.

For detailed Gym implementation specifics, see [Gym Environment Implementation](#5.1). For RVO collision avoidance mechanics, see [RVO Collision Avoidance](#5.2). For world configuration options, see [Environment Configuration](#5.3).

## Architecture Overview

The Environment System follows a layered architecture where the `mrnav` class provides the standard Gym interface, while `ir_gym` handles the core simulation logic and RVO integration.

### Environment System Architecture

```mermaid
graph TB
    subgraph "Gym Interface Layer"
        mrnav["mrnav<br/>Gym.Env Wrapper"]
    end
    
    subgraph "Core Simulation Layer" 
        ir_gym["ir_gym<br/>Core Environment Engine"]
        rvo_inter["rvo_inter<br/>RVO Integration"]
        rvo_base["reciprocal_vel_obs<br/>RVO Algorithm"]
    end
    
    subgraph "External Dependencies"
        intelligent_robot_simulator["intelligent-robot-simulator<br/>Physics & Rendering"]
        gym["OpenAI Gym<br/>Standard Interface"]
    end
    
    subgraph "Configuration System"
        world_configs["World Configuration Files<br/>YAML-based Setup"]
    end
    
    mrnav --> ir_gym
    ir_gym --> rvo_inter
    rvo_inter --> rvo_base
    ir_gym --> intelligent_robot_simulator
    mrnav --> gym
    world_configs --> ir_gym
    
    mrnav --> |"Standard Gym API"| training_evaluation["Training & Evaluation Systems"]
```

Sources: [gym_env/gym_env/envs/mrnav.py:1-46](), [gym_env/readme.md:1-24]()

## Core Components

### mrnav Gym Wrapper

The `mrnav` class serves as the primary Gym environment interface, implementing the standard `gym.Env` methods while delegating simulation logic to the underlying `ir_gym` engine.

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `__init__` | Initialize environment | `world_name`, `neighbors_region`, `neighbors_num` |
| `step_ir` | Execute environment step | `action`, `vel_type`, `stop` |
| `reset` | Reset environment state | `mode`, `circular`, `square`, `interval` |
| `render` | Visualize environment | `mode`, `save`, `path` |

The initialization process configures key environment parameters:

```python
def __init__(self, world_name=None, neighbors_region=5, neighbors_num=10, **kwargs):
    self.ir_gym = ir_gym(world_name, neighbors_region, neighbors_num, **kwargs)
    self.observation_space = self.ir_gym.observation_space
    self.action_space = self.ir_gym.action_space
```

Sources: [gym_env/gym_env/envs/mrnav.py:4-16]()

### ir_gym Integration

The `mrnav` wrapper delegates core simulation functionality to the `ir_gym` engine, which handles robot physics, obstacle dynamics, and environment state management. The integration maintains the Gym interface while providing access to RVO-specific features.

### RVO Reward System Integration

The environment integrates RVO-based collision avoidance through a dual reward system that combines movement rewards with RVO-shaped rewards:

```python
def step_ir(self, action, vel_type='omni', stop=True, **kwargs):
    rvo_reward_list = self.ir_gym.rvo_reward_list_cal(action)
    self.ir_gym.robot_step(action, vel_type=vel_type, stop=stop)
    self.ir_gym.obs_cirs_step()
    obs_list, mov_reward, done_list, info_list = self.ir_gym.obs_move_reward_list(action, **kwargs)
    
    reward_list = [x+y for x, y in zip(rvo_reward_list, mov_reward)]
    return obs_list, reward_list, done_list, info_list
```

Sources: [gym_env/gym_env/envs/mrnav.py:18-30]()

## Environment Features

### Multi-Robot State Management

The environment supports configurable numbers of robots with neighbor-based observation systems:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `neighbors_region` | 5 | Detection radius for neighboring robots |
| `neighbors_num` | 10 | Maximum number of neighbors to observe |
| `circular` | [5, 5, 4] | Circular initialization parameters |
| `square` | [0, 0, 10, 10] | Square boundary parameters |
| `interval` | 1 | Reset interval configuration |

### Rendering and Visualization

The environment provides comprehensive visualization capabilities through the `render` method:

- Real-time visualization with configurable update rates
- Optional figure saving for result analysis  
- Integration with the intelligent-robot-simulator rendering engine

```python
def render(self, mode='human', save=False, path=None, i=0, **kwargs):
    self.ir_gym.render(0.01, **kwargs)
    if save:
        self.ir_gym.save_fig(path, i)
```

Sources: [gym_env/gym_env/envs/mrnav.py:32-36]()

### Reset Mechanisms

The environment supports flexible reset configurations for different training scenarios:

- Global environment reset with configurable initialization modes
- Individual robot reset capabilities for selective resets
- Support for circular and square initialization patterns

Sources: [gym_env/gym_env/envs/mrnav.py:38-44]()

## Environment Data Flow

### Step Execution Process

```mermaid
flowchart TD
    action_input["Action Input<br/>List of Robot Actions"]
    rvo_calculation["rvo_reward_list_cal()<br/>Calculate RVO Rewards"]
    robot_step["robot_step()<br/>Execute Robot Actions"]
    obs_step["obs_cirs_step()<br/>Update Dynamic Obstacles"]
    obs_reward["obs_move_reward_list()<br/>Calculate Movement Rewards"]
    combine_rewards["Combine Rewards<br/>RVO + Movement"]
    return_step["Return Step Results<br/>obs_list, reward_list, done_list, info_list"]
    
    action_input --> rvo_calculation
    action_input --> robot_step
    robot_step --> obs_step
    obs_step --> obs_reward
    rvo_calculation --> combine_rewards
    obs_reward --> combine_rewards
    combine_rewards --> return_step
```

Sources: [gym_env/gym_env/envs/mrnav.py:18-30]()

The Environment System provides a robust foundation for multi-robot navigation research, combining standard Gym interfaces with specialized RVO-based collision avoidance and comprehensive simulation capabilities through the intelligent-robot-simulator integration.

---

