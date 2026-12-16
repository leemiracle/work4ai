<!-- source: DeepWiki mcp.deepwiki.com · repo mpSchrader/gym-sokoban · page 4 Examples & Usage · fetched 2026-12-07 -->

# Examples & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/.gitignore](examples/.gitignore)
- [examples/Human_Playing_Commandline.py](examples/Human_Playing_Commandline.py)
- [examples/Profile_Performance.py](examples/Profile_Performance.py)
- [examples/Random_Sampling.py](examples/Random_Sampling.py)
- [gym_sokoban/envs/sokoban_env.py](gym_sokoban/envs/sokoban_env.py)

</details>



This document provides practical examples of how to use the Gym-Sokoban environments. It demonstrates typical usage patterns, showing how both automated agents and human players can interact with the environments. For information about the core environment functionality and available variations, see [Core Environment](#2) and [Environment Variations](#3).

## Basic Environment Interaction

Using Gym-Sokoban follows the standard OpenAI Gym pattern. Here's the basic workflow:

1. Import the necessary packages
2. Create an environment using `gym.make()`
3. Reset the environment to get the initial observation
4. Enter the main loop:
   - Take actions
   - Process observations, rewards, and other feedback
   - Render the environment (optional)
   - Check if the episode is complete

```mermaid
sequenceDiagram
    participant "Agent" as agent
    participant "gym" as gym
    participant "SokobanEnv" as env
    
    agent->>gym: gym.make("Sokoban-v0")
    gym->>env: Create environment
    gym-->>agent: Return environment
    
    agent->>env: reset()
    env-->>agent: Return initial observation
    
    loop Until episode ends
        agent->>env: step(action)
        env->>env: Update state
        env->>env: Calculate reward
        env->>env: Check if done
        env-->>agent: Return (observation, reward, done, info)
        
        agent->>env: render()
        env-->>agent: Display visualization
    end
    
    agent->>env: close()
```

*Basic interaction flow with the Sokoban environment*

Sources: [gym_sokoban/envs/sokoban_env.py:54-92](), [examples/Random_Sampling.py:8-34]()

## Example 1: Random Agent

The simplest way to interact with the environment is to use random actions. This approach requires minimal setup and is useful for testing and understanding the environment's dynamics.

```mermaid
graph TD
    A["Import Libraries"] --> B["Create Environment"]
    B --> C["Reset Environment"]
    C --> D["Main Loop"]
    
    subgraph "Main Loop"
        D1["Sample Random Action"] --> D2["Execute Action via step()"]
        D2 --> D3["Render Environment"]
        D3 --> D4["Check if Done"]
        D4 --> |"No"| D1
        D4 --> |"Yes"| E["Close Environment"]
    end
```

*Random agent interaction flow*

### Code Walkthrough

Here's how to implement a random agent:

1. **Setup**: Import the necessary libraries and create the environment

```python
import gym
import gym_sokoban
import time

env_name = 'Sokoban-v0'
env = gym.make(env_name)
```

2. **Get Action Meanings**: For interpretability, retrieve the action mapping

```python
ACTION_LOOKUP = env.unwrapped.get_action_lookup()
```

3. **Interaction Loop**: Repeatedly sample and execute random actions

```python
observation = env.reset()

for t in range(100):
    env.render(mode='human')
    action = env.action_space.sample()
    
    observation, reward, done, info = env.step(action)
    
    if done:
        print("Episode finished after {} timesteps".format(t+1))
        break
```

Sources: [examples/Random_Sampling.py:1-34]()

## Example 2: Human Playing via Command Line

Gym-Sokoban includes a command-line interface for human players to interact with the environment directly. This is valuable for game testing, understanding the environment dynamics, and generating demonstration data.

```mermaid
flowchart TD
    A["Environment Setup"] --> B["Reset Environment"]
    B --> C["Enter Game Loop"]
    
    subgraph "Game Loop"
        C1["Render Current State"] --> C2["Prompt for Action Input"]
        C2 --> C3["Process Input"]
        C3 --> |"Invalid"| C2
        C3 --> |"Valid"| C4["Execute Action"]
        C4 --> C5["Display Results"]
        C5 --> C6["Check if Done"]
        C6 --> |"No"| C1
        C6 --> |"Yes"| D["Close Environment"]
    end
    
    subgraph "Optional"
        C4 --> E["Save Images"]
        D --> F["Generate GIFs"]
    end
```

*Human player interaction flow*

### Command Line Arguments

The human playing script supports several command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `--rounds`, `-r` | Number of rounds to play | 1 |
| `--steps`, `-s` | Maximum steps per round | 300 |
| `--env`, `-e` | Environment ID to load | 'Sokoban-v0' |
| `--save` | Save images of each step | False |
| `--gifs` | Generate GIF files from images | False |
| `--render_mode`, `-m` | Rendering mode | 'human' |

### Implementation Details

The human playing interface works by:

1. Creating a Sokoban environment with the specified parameters
2. Displaying the current state using the requested render mode
3. Prompting for input via the command line
4. Converting the input to an action and executing it
5. Displaying the results (action name, reward, done status, info)
6. Optionally saving screenshots and generating GIFs

When an invalid action is entered, the system displays a list of available actions:

```
Action out of Range!
Available Actions:
Key: 0 - Action: no operation
Key: 1 - Action: push up
Key: 2 - Action: push down
Key: 3 - Action: push left
Key: 4 - Action: push right
Key: 5 - Action: move up
Key: 6 - Action: move down
Key: 7 - Action: move left
Key: 8 - Action: move right
```

Sources: [examples/Human_Playing_Commandline.py:1-111](), [gym_sokoban/envs/sokoban_env.py:271-282]()

## Advanced Usage Patterns

### Environment Observation Modes

Gym-Sokoban supports multiple observation and rendering modes:

```mermaid
graph TD
    A["env.render(mode)"] --> B{"Render Mode?"}
    
    B -->|"rgb_array"| C["room_to_rgb()"]
    B -->|"tiny_rgb_array"| D["room_to_tiny_world_rgb()"]
    B -->|"human"| E["Display Image via viewer"]
    B -->|"tiny_human"| F["Display Tiny Image via viewer"]
    B -->|"raw"| G["Return Raw Arrays"]
    
    C --> H["Return RGB Image"]
    D --> H
    
    subgraph "Raw Mode Returns"
        G1["Walls Array"] 
        G2["Goals Array"]
        G3["Boxes Array"]
        G4["Player Array"]
    end
    
    G --> G1
    G --> G2
    G --> G3
    G --> G4
```

*Rendering modes and their processing paths*

### Handling Environment Feedback

When calling `env.step(action)`, the environment returns a tuple with four elements:

| Return Value | Type | Description |
|--------------|------|-------------|
| observation | varies | State representation (depends on render mode) |
| reward | float | Reward for the action taken |
| done | boolean | Whether the episode has ended |
| info | dict | Additional information about the current state |

The `info` dictionary contains:
- `action.name`: The name of the action taken
- `action.moved_player`: Whether the player moved
- `action.moved_box`: Whether a box was moved
- Additional keys when the episode ends:
  - `maxsteps_used`: Whether the episode ended due to reaching max steps
  - `all_boxes_on_target`: Whether all boxes are on targets

Sources: [gym_sokoban/envs/sokoban_env.py:54-92](), [gym_sokoban/envs/sokoban_env.py:222-256]()

### Reward Structure

Understanding the reward structure is crucial for reinforcement learning agents:

```mermaid
flowchart TD
    A["Step Penalty"] -->|"Applied every step"| R["Total Reward"]
    B["Box on Target"] -->|"+1 for each new box on target"| R
    C["Box off Target"] -->|"-1 for each box moved off target"| R
    D["Game Completion"] -->|"+10 if all boxes on targets"| R
```

*Reward components in Sokoban*

The reward calculation process:
1. Start with the step penalty (-0.1 by default)
2. Add rewards for boxes pushed onto targets 
3. Add penalties for boxes pushed off targets
4. Add completion reward if the game is won

Sources: [gym_sokoban/envs/sokoban_env.py:158-186]()

## Practical Tips

1. **Environment Selection**: Choose the appropriate environment variation based on your needs. For example, use `Sokoban-v0` for the standard game or `PushAndPull-Sokoban-v0` for environments where boxes can be both pushed and pulled.

2. **Performance Profiling**: For resource-intensive applications, you may want to profile the environment's performance. The repository includes a profiling script that measures reset times.

3. **Custom Configuration**: You can modify environment parameters like room size, number of boxes, and maximum steps by passing arguments to the environment constructor:
   ```python
   env = gym.make('Sokoban-v0')
   env.unwrapped.set_maxsteps(200)
   ```

4. **Saving Gameplay**: When using the human playing script, you can save individual frames and generate GIFs of your gameplay using the `--save` and `--gifs` flags.

Sources: [examples/Profile_Performance.py:1-35](), [gym_sokoban/envs/sokoban_env.py:16-48](), [gym_sokoban/envs/sokoban_env.py:262-263]()

---

