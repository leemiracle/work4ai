<!-- source: DeepWiki mcp.deepwiki.com · repo rlcode/reinforcement-learning · extra page Grid World Environment · fetched 2026-12-07 -->

# Grid World Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1-grid-world/1-policy-iteration/environment.py](1-grid-world/1-policy-iteration/environment.py)
- [1-grid-world/2-value-iteration/environment.py](1-grid-world/2-value-iteration/environment.py)
- [1-grid-world/3-monte-carlo/environment.py](1-grid-world/3-monte-carlo/environment.py)
- [1-grid-world/3-monte-carlo/mc_agent.py](1-grid-world/3-monte-carlo/mc_agent.py)
- [1-grid-world/4-sarsa/environment.py](1-grid-world/4-sarsa/environment.py)
- [1-grid-world/4-sarsa/sarsa_agent.py](1-grid-world/4-sarsa/sarsa_agent.py)
- [1-grid-world/5-q-learning/environment.py](1-grid-world/5-q-learning/environment.py)
- [1-grid-world/README.md](1-grid-world/README.md)

</details>



This document provides a comprehensive overview of the Grid World environment used in the reinforcement learning repository. Grid World serves as the fundamental testbed for a variety of reinforcement learning algorithms, from basic tabular methods (such as policy iteration, value iteration, Monte Carlo, SARSA, and Q-learning) to deep reinforcement learning approaches.

For information on specific algorithm implementations using Grid World, see [Dynamic Programming Methods](#4.1), [SARSA Implementation](#4.2), [Q-Learning Implementation](#4.3), [Deep SARSA Implementation](#4.4), and [REINFORCE Implementation for Grid World](#4.5).

## Environment Overview

The Grid World environment implements a simple 5×5 grid where an agent (represented by a rectangle) must navigate to a goal (represented by a circle) while avoiding obstacles (represented by triangles). This environment provides a visual interface using Tkinter and is designed to clearly demonstrate how reinforcement learning algorithms explore and learn optimal policies.

### Grid World Layout

```mermaid
graph TD
    subgraph "Grid World"
        A0["Rectangle (Agent)"] --> G["Circle (Goal)"]
        A0 -.-> O1["Triangle (Obstacle)"]
        A0 -.-> O2["Triangle (Obstacle)"]
    end
    
    subgraph "Grid Coordinates"
        S["Start (0,0)"]
        GC["Goal (2,2): +100 reward"]
        O1C["Obstacle (1,2): -100 reward"]
        O2C["Obstacle (2,1): -100 reward"]
    end
```

Sources: [1-grid-world/4-sarsa/environment.py:36-40](), [1-grid-world/4-sarsa/environment.py:125-134]()

## Environment Implementation

The Grid World environment is implemented as a class that inherits from `tk.Tk`, creating a graphical interface using Tkinter. The environment maintains the state of the grid, handles agent actions, calculates rewards, and renders the visual display.

### Core Components and Structure

```mermaid
classDiagram
    class Env {
        +action_space: list["u", "d", "l", "r"]
        +n_actions: int
        +shapes: tuple
        +canvas: Canvas
        +rectangle: Image
        +triangle1: Image
        +triangle2: Image
        +circle: Image
        +__init__()
        +_build_canvas(): Canvas
        +load_images(): tuple
        +coords_to_state(coords): list
        +reset(): list
        +step(action): list, reward, done
        +render()
    }
```

Sources: [1-grid-world/4-sarsa/environment.py:13-143]()

### Environment Initialization

When initialized, the Grid World environment:

1. Sets up a 5×5 grid (500×500 pixels, with each cell being 100×100 pixels)
2. Defines four possible actions: up, down, left, right
3. Loads images for the agent (rectangle), obstacles (triangles), and goal (circle)
4. Places these elements on the canvas

The initialization code sets up the visual components as well as the internal representation of the environment's state.

Sources: [1-grid-world/4-sarsa/environment.py:14-45]()

### State Representation and Coordinate System

The environment uses two coordinate systems:

1. **Canvas coordinates**: Pixel positions within the Tkinter canvas (e.g., rectangle at (50, 50))
2. **Grid coordinates**: Logical positions within the 5×5 grid (e.g., agent at [0, 0])

The `coords_to_state` method converts from canvas coordinates to grid coordinates:

```mermaid
graph LR
    subgraph "Coordinate Systems"
        C["Canvas Coordinates (pixels)"] -->|"coords_to_state()"| G["Grid Coordinates [x,y]"]
    end
```

Sources: [1-grid-world/4-sarsa/environment.py:87-90](), [1-grid-world/5-q-learning/environment.py:92-95]()

## Core Functionality

### Environment Reset

The `reset()` method:
1. Moves the agent back to the starting position (0,0)
2. Returns the initial state of the environment

Sources: [1-grid-world/4-sarsa/environment.py:91-98]()

### Action Execution

The `step(action)` method:
1. Takes an action index (0: up, 1: down, 2: left, 3: right)
2. Calculates the new position based on the action and boundary conditions
3. Moves the agent to the new position
4. Calculates the reward and determines if the episode is complete
5. Returns the new state, reward, and done flag

```mermaid
flowchart TD
    A["step(action)"] --> B{"Boundary Check"}
    B -->|"Valid Movement"| C["Move Agent"]
    C --> D{"State Check"}
    D -->|"Goal State"| E["reward=100, done=True"]
    D -->|"Obstacle State"| F["reward=-100, done=True"]
    D -->|"Normal State"| G["reward=0, done=False"]
    E & F & G --> H["Return next_state, reward, done"]
```

Sources: [1-grid-world/4-sarsa/environment.py:100-138]()

### Reward Structure

The reward structure is defined as:

| State | Reward | Episode Termination |
|-------|--------|---------------------|
| Goal (circle) | +100 | Yes |
| Obstacle (triangle) | -100 | Yes |
| Other states | 0 | No |

Sources: [1-grid-world/4-sarsa/environment.py:124-134]()

### Rendering

The `render()` method:
1. Adds a small delay (30ms) to make the visualization viewable
2. Updates the Tkinter window to show the current state of the environment

Sources: [1-grid-world/4-sarsa/environment.py:140-142]()

## Agent Interaction Pattern

Agents interact with the Grid World environment following a standard reinforcement learning loop:

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    
    Agent->>Environment: reset()
    Environment->>Agent: initial_state
    
    loop Until done is True
        Agent->>Agent: get_action(state)
        Agent->>Environment: step(action)
        Environment->>Agent: next_state, reward, done
        Agent->>Agent: learn(state, action, reward, next_state, ...)
        Agent->>Agent: state = next_state
    end
```

This pattern is implemented in all agent files that interact with the environment, such as the SARSA agent:

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:49-78]()

## Value Visualization

The environment includes functionality to visualize Q-values or state values directly on the grid:

1. `text_value()`: Displays a single value at a specific position
2. `print_value_all()`: Displays all values from a Q-table on the grid

This feature allows for real-time visualization of how algorithms learn and update their value functions throughout training.

Sources: [1-grid-world/4-sarsa/environment.py:57-84]()

## Environment Variants

While the core Grid World implementation remains consistent across different algorithms, there are minor variations in the environment implementation for specific algorithms:

### Policy/Value Iteration Environment

For model-based methods (policy and value iteration), the environment includes additional functionality to:
- Define transition probabilities
- Calculate rewards for state-action pairs
- Provide a list of all possible states

Sources: [1-grid-world/1-policy-iteration/environment.py:208-245](), [1-grid-world/2-value-iteration/environment.py:224-261]()

## Usage Example

Below is a simplified example of how an agent interacts with the Grid World environment:

```python
# Create environment and agent
env = Env()
agent = SomeAgent(actions=list(range(env.n_actions)))

# Training loop
for episode in range(1000):
    # Reset environment for new episode
    state = env.reset()
    
    # Episode loop
    while True:
        # Visualize current state
        env.render()
        
        # Agent selects action
        action = agent.get_action(state)
        
        # Execute action in environment
        next_state, reward, done = env.step(action)
        
        # Agent learns from experience
        agent.learn(state, action, reward, next_state)
        
        # Update state
        state = next_state
        
        # Check if episode is complete
        if done:
            break
```

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:49-78](), [1-grid-world/3-monte-carlo/mc_agent.py:87-111]()

## Summary

The Grid World environment provides:

1. A simple but effective testbed for reinforcement learning algorithms
2. A visual interface to observe agent behavior
3. Clear reward signals for goal achievement and obstacle avoidance
4. Standard methods for environment-agent interaction
5. Visualization tools for understanding algorithm learning progress

This environment serves as the foundation for implementing and comparing various reinforcement learning approaches, from basic tabular methods to more sophisticated function approximation techniques.

---

