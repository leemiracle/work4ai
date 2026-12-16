<!-- source: DeepWiki mcp.deepwiki.com · repo MorvanZhou/Reinforcement-learning-with-tensorflow · page 4 Environments · fetched 2026-11-13 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RL_cover.jpg](RL_cover.jpg)
- [contents/Curiosity_Model/Curiosity.png](contents/Curiosity_Model/Curiosity.png)

</details>



This page provides an overview of the different environments used for testing and training reinforcement learning algorithms in this repository. Environments are essential components of reinforcement learning systems as they provide the interface between agents and the world they're learning to navigate.

## Environment Types

The repository contains three main categories of environments:

1. **Maze Environments**: Grid-based environments used primarily with tabular methods like Q-Learning and SARSA
2. **OpenAI Gym Environments**: Standard benchmark environments used with deep reinforcement learning algorithms
3. **Custom Environments**: Specialized environments created for specific tasks or experiments

Each environment type follows the standard reinforcement learning interaction pattern: the agent takes an action, the environment returns a new state and reward, and this process repeats until learning is complete.

```mermaid
flowchart TD
    subgraph "Environment-Agent Interaction"
        Agent["Agent"] --> |"Action"| Environment["Environment"]
        Environment --> |"State, Reward, Done"| Agent
    end
```

Sources: README.md

## Maze Environments

Maze environments are grid-based worlds where agents must navigate from a starting position to a goal while avoiding obstacles. These environments are primarily used with the tabular methods implemented in the repository.

### Key Features

- **Grid Structure**: Environments are represented as 2D grids
- **Visual Rendering**: Provides graphical representation of the maze
- **Simple State Space**: States are represented as coordinates in the grid
- **Discrete Action Space**: Typically four actions (up, down, left, right)
- **Terminal States**: Clear goal states that end the episode

### Maze Environment Implementation

The maze environments are implemented in the repository in multiple locations, with similar structure but adapted for specific algorithms:

```mermaid
classDiagram
    class MazeEnv {
        +__init__(height, width, start_point, end_point)
        +reset()
        +step(action)
        +render()
        -build_maze()
        -get_state()
    }
    
    class QLearningMaze {
        +maze: array
        +state: tuple
        +action_space: dict
    }
    
    class SarsaMaze {
        +maze: array
        +state: tuple
        +action_space: dict
    }
    
    class SarsaLambdaMaze {
        +maze: array
        +state: tuple
        +action_space: dict
    }
    
    MazeEnv <|-- QLearningMaze
    MazeEnv <|-- SarsaMaze
    MazeEnv <|-- SarsaLambdaMaze
```

Sources: README.md

The core maze environment is used in multiple algorithm implementations:

- Q-Learning maze environment: used in the Q-Learning algorithm
- SARSA maze environment: used in the SARSA algorithm
- SARSA-λ maze environment: used in the SARSA with eligibility traces algorithm

These maze environments provide a simple but effective testbed for demonstrating the core concepts of reinforcement learning.

## OpenAI Gym Environments

The repository integrates with [OpenAI Gym](https://gym.openai.com/), a widely-used toolkit for developing and comparing reinforcement learning algorithms. Gym provides a standardized API for environments and a collection of benchmark problems.

### Supported Gym Environments

The repository primarily uses the following Gym environments:

| Environment | Description | Action Space | State Space | Used with Algorithms |
|-------------|-------------|-------------|-------------|----------------------|
| CartPole-v0 | Balance a pole on a cart | Discrete (2) | Continuous (4) | DQN, A3C |
| Pendulum-v0 | Swing up and balance an inverted pendulum | Continuous (1) | Continuous (3) | DDPG, Policy Gradient, A3C |
| BipedalWalker-v2 | Make a 2D biped walker walk | Continuous (4) | Continuous (24) | DDPG, PPO |

### Environment Integration

The repository connects to Gym environments through a consistent interface, allowing the reinforcement learning algorithms to interact with them in a standardized way:

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "Gym Environment"
    
    Agent->>Env: env = gym.make("Environment-v0")
    Agent->>Env: state = env.reset()
    loop Episode
        Agent->>Agent: action = select_action(state)
        Agent->>Env: state_next, reward, done, info = env.step(action)
        Agent->>Agent: learn(state, action, reward, state_next, done)
        Agent->>Agent: state = state_next
        alt done == True
            Agent->>Env: state = env.reset()
        end
    end
```

Sources: README.md

## Custom Environments

The repository also includes several custom environments created for specific experiments or to demonstrate particular reinforcement learning concepts.

### 2D Car Environment

A 2D car simulation environment where the agent must learn to drive a car to a target position while avoiding obstacles.

```mermaid
classDiagram
    class Car2D {
        +reset()
        +step(action)
        +render()
        -car_dynamics
        -collision_detection
        -compute_reward()
    }
```

Sources: README.md

### Robot Arm Environment

A robot arm simulation where the agent must learn to control a multi-joint arm to reach target positions.

```mermaid
classDiagram
    class RobotArm {
        +reset()
        +step(action)
        +render()
        -forward_kinematics()
        -compute_reward()
    }
```

Sources: README.md

## Environment-Algorithm Compatibility

Different reinforcement learning algorithms are designed to work with specific types of environments, particularly with respect to discrete vs. continuous action and state spaces. The following table shows the compatibility between algorithms and environment types:

| Algorithm | Discrete Action Spaces | Continuous Action Spaces | Used Environments |
|-----------|------------------------|--------------------------|-------------------|
| Q-Learning | ✓ | ✗ | Maze |
| SARSA | ✓ | ✗ | Maze |
| SARSA-λ | ✓ | ✗ | Maze |
| DQN Family | ✓ | ✗ | CartPole |
| Policy Gradient | ✓ | ✓ | CartPole, Pendulum |
| DDPG | ✗ | ✓ | Pendulum, Robot Arm, 2D Car |
| A3C | ✓ | ✓ | CartPole, Pendulum |
| PPO | ✓ | ✓ | Pendulum, BipedalWalker |

The environment-algorithm relationship can be visualized as follows:

```mermaid
graph TD
    subgraph "Environments"
        Maze["Maze"]
        CartPole["CartPole"]
        Pendulum["Pendulum"]
        BipWalk["BipedalWalker"]
        RobArm["Robot Arm"]
        Car2D["2D Car"]
    end

    subgraph "Algorithms"
        subgraph "Value-Based Methods"
            QL["Q-Learning"]
            SARSA["SARSA"]
            SARSALam["SARSA-λ"]
            DQN["DQN Family"]
        end
        
        subgraph "Policy-Based Methods"
            PG["Policy Gradient"]
            PPO["PPO"]
        end
        
        subgraph "Actor-Critic Methods"
            AC["Actor-Critic"]
            A3C["A3C"]
            DDPG["DDPG"]
        end
    end

    QL --- Maze
    SARSA --- Maze
    SARSALam --- Maze
    
    DQN --- CartPole
    
    PG --- CartPole
    PG --- Pendulum
    
    AC --- Pendulum
    
    A3C --- CartPole
    A3C --- Pendulum
    
    DDPG --- Pendulum
    DDPG --- RobArm
    DDPG --- Car2D
    DDPG --- BipWalk
    
    PPO --- Pendulum
    PPO --- BipWalk
```

Sources: README.md

## Common Environment Interface

All environments in the repository follow a similar interface pattern, which aligns with the standard gym interface:

```mermaid
classDiagram
    class Environment {
        +reset(): state
        +step(action): state, reward, done, info
        +render()
        +close()
    }
```

### Core Methods

1. `reset()`: Resets the environment to an initial state and returns the initial observation.
2. `step(action)`: Takes an action in the current environment state, and returns:
   - `state`: The new state after taking the action
   - `reward`: The reward received for the action
   - `done`: Boolean flag indicating if the episode has terminated
   - `info`: Additional information (optional)
3. `render()`: Visualizes the current state of the environment
4. `close()`: Cleans up resources when the environment is no longer needed

This consistent interface allows algorithm implementations to work with different environments through a standardized API, making the code more modular and extensible.

Sources: README.md

## Conclusion

Environments are a critical component of the reinforcement learning framework in this repository. They provide the interface that agents interact with to learn optimal behaviors. The repository supports a range of environments from simple maze environments to complex custom simulations, allowing for experimentation with different reinforcement learning algorithms across various problem domains.

For more details on specific reinforcement learning algorithms and how they interact with these environments, see:
- [Basic Value-Based Methods](#2.1)
- [Deep Q-Network (DQN) Family](#2.2)
- [Policy-Based and Actor-Critic Methods](#2.3)

---

