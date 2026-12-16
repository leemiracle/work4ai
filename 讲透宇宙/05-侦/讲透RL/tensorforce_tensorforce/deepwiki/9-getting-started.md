<!-- source: DeepWiki mcp.deepwiki.com · repo tensorforce/tensorforce · page 9 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/basics/features.md](docs/basics/features.md)
- [docs/basics/getting-started.md](docs/basics/getting-started.md)
- [examples/quickstart.py](examples/quickstart.py)
- [test/test_documentation.py](test/test_documentation.py)
- [test/test_examples.py](test/test_examples.py)

</details>



This document provides a practical introduction to using the Tensorforce library, a modular reinforcement learning framework. You'll learn how to set up environments, create agents, and train/evaluate your reinforcement learning models. For advanced features like parallel execution or action masking, see [Advanced Features](#10).

## Framework Overview

Tensorforce is built around three core abstractions that work together to implement reinforcement learning algorithms:

```mermaid
graph TD
    subgraph "Core Components"
        Agent["Agent"]
        Environment["Environment"]
        Runner["Runner"]
    end
    
    Runner --> Agent
    Runner --> Environment
    Agent --> Environment
    
    subgraph "Training Loop"
        Reset["reset()"] --> State["state"]
        State --> Act["act(state)"]
        Act --> Action["action"]
        Action --> Execute["execute(action)"]
        Execute --> Reward["reward"]
        Execute --> NextState["next state"]
        Execute --> Terminal["terminal?"]
        Reward --> Observe["observe(reward, terminal)"]
        Terminal --> Observe
        Observe --> Update["update()"]
        NextState --> Act
        Terminal -->|"Yes"| Reset
    end
```

Sources: [examples/quickstart.py:57-61](), [test/test_examples.py:101-107]()

## Installation

Install Tensorforce using pip:

```bash
pip install tensorforce
```

For the latest development version, you can install directly from GitHub:

```bash
pip install git+https://github.com/tensorforce/tensorforce.git
```

## Creating Environments

Environments define the reinforcement learning problem by providing states, accepting actions, and returning rewards.

### Using OpenAI Gym

The simplest way to get started is with OpenAI Gym environments:

```python
from tensorforce.environments import Environment

# Basic environment creation
environment = Environment.create(
    environment='gym', level='CartPole-v1'
)

# With additional parameters
environment = Environment.create(
    environment='gym', level='CartPole-v1', max_episode_timesteps=500
)
```

Sources: [test/test_documentation.py:25-35](), [docs/basics/getting-started.md:8-28]()

### Custom Environments

You can implement custom environments by extending the `Environment` class:

```mermaid
classDiagram
    class Environment {
        +states()
        +actions()
        +reset()
        +execute(actions)
        +close()
        +max_episode_timesteps()
    }
    
    class CustomEnvironment {
        +states()
        +actions()
        +reset()
        +execute(actions)
    }
    
    Environment <|-- CustomEnvironment
```

When implementing a custom environment, you need to define:
- `states()`: Returns the state space specification
- `actions()`: Returns the action space specification
- `reset()`: Resets the environment and returns the initial state
- `execute(actions)`: Performs one step and returns next_state, terminal flag, and reward

Example custom environment implementation:

```python
class CustomEnvironment(Environment):
    def __init__(self):
        super().__init__()

    def states(self):
        return dict(type='float', shape=(8,))

    def actions(self):
        return dict(type='int', num_values=4)

    def reset(self):
        state = np.random.random(size=(8,))
        return state

    def execute(self, actions):
        next_state = np.random.random(size=(8,))
        terminal = False
        reward = np.random.random()
        return next_state, terminal, reward
```

Sources: [docs/basics/getting-started.md:49-93]()

## Creating Agents

Agents implement reinforcement learning algorithms that learn to solve the problem defined by the environment.

```mermaid
graph TD
    subgraph "Agent Creation"
        Create["Agent.create()"]
        Environment["Environment"]
        PPO["'ppo' agent"]
        DQN["'dqn' agent"]
        Tensorforce["'tensorforce' agent"]
        Config["JSON config file"]
        
        Create --> PPO
        Create --> DQN
        Create --> Tensorforce
        Create --> Config
        Environment --> Create
    end
```

### Basic Agent Creation

You can create an agent using the `Agent.create()` function:

```python
from tensorforce.agents import Agent

# Create a PPO agent
agent = Agent.create(
    agent='ppo',
    environment=environment,
    batch_size=10,
    learning_rate=3e-4
)

# Create the generic Tensorforce agent with more control
agent = Agent.create(
    agent='tensorforce',
    environment=environment,
    update=64,
    optimizer=dict(optimizer='adam', learning_rate=1e-3),
    objective='policy_gradient',
    reward_estimation=dict(horizon=20)
)
```

Sources: [test/test_documentation.py:53-69](), [docs/basics/getting-started.md:105-129]()

### Agent Configuration via JSON

You can also define agents via JSON configuration files:

```json
{
    "agent": "tensorforce",
    "update": 64,
    "optimizer": {
        "optimizer": "adam",
        "learning_rate": 1e-3
    },
    "objective": "policy_gradient",
    "reward_estimation": {
        "horizon": 20
    }
}
```

Then load the configuration:

```python
agent = Agent.create(agent='agent.json', environment=environment)
```

Sources: [docs/basics/getting-started.md:131-152]()

## Training and Evaluation

Tensorforce provides multiple ways to train and evaluate agents:

### Using the Runner Utility

The recommended approach for training and evaluation is using the `Runner` utility:

```python
from tensorforce.execution import Runner

# Create a runner with an agent and environment
runner = Runner(
    agent='ppo',
    environment=dict(environment='gym', level='CartPole-v1'),
    max_episode_timesteps=500
)

# Train for 200 episodes
runner.run(num_episodes=200)

# Evaluate for 100 episodes
runner.run(num_episodes=100, evaluation=True)

# Close the runner
runner.close()
```

Sources: [examples/quickstart.py:57-62](), [test/test_documentation.py:75-85](), [docs/basics/getting-started.md:166-181]()

### Manual Training Loop (Act-Observe Pattern)

For more control, you can implement a custom training loop:

```python
# Create agent and environment separately
environment = Environment.create(
    environment='gym', level='CartPole-v1', max_episode_timesteps=500
)
agent = Agent.create(agent='ppo', environment=environment)

# Train for 100 episodes
for _ in range(100):
    states = environment.reset()
    terminal = False
    while not terminal:
        actions = agent.act(states=states)
        states, terminal, reward = environment.execute(actions=actions)
        agent.observe(terminal=terminal, reward=reward)

# Remember to close both
agent.close()
environment.close()
```

Sources: [test/test_documentation.py:95-109](), [docs/basics/getting-started.md:202-217]()

### Advanced: Act-Experience-Update Pattern

For maximum flexibility, Tensorforce offers an alternative interaction pattern:

```python
# Train for 100 episodes
for _ in range(100):
    # Record episode experience
    episode_states = list()
    episode_internals = list()
    episode_actions = list()
    episode_terminal = list()
    episode_reward = list()

    # Episode using independent-act and agent.initial_internals()
    states = environment.reset()
    internals = agent.initial_internals()
    terminal = False
    while not terminal:
        episode_states.append(states)
        episode_internals.append(internals)
        actions, internals = agent.act(states=states, internals=internals, independent=True)
        episode_actions.append(actions)
        states, terminal, reward = environment.execute(actions=actions)
        episode_terminal.append(terminal)
        episode_reward.append(reward)

    # Feed recorded experience to agent
    agent.experience(
        states=episode_states, internals=episode_internals, actions=episode_actions,
        terminal=episode_terminal, reward=episode_reward
    )
    
    # Perform update
    agent.update()
```

Sources: [test/test_examples.py:214-246](), [docs/basics/getting-started.md:219-250]()

### Evaluation

To evaluate your trained agent:

```python
# Evaluate for 100 episodes
sum_rewards = 0.0
for _ in range(100):
    states = environment.reset()
    internals = agent.initial_internals()
    terminal = False
    while not terminal:
        actions, internals = agent.act(
            states=states, internals=internals,
            independent=True, deterministic=True
        )
        states, terminal, reward = environment.execute(actions=actions)
        sum_rewards += reward

print('Mean episode reward:', sum_rewards / 100)
```

Sources: [test/test_examples.py:247-258](), [docs/basics/getting-started.md:254-271]()

## Quickstart Example

Here's a complete example that trains a PPO agent on the CartPole environment:

```python
from tensorforce import Runner

# OpenAI-Gym environment specification
environment = dict(environment='gym', level='CartPole-v1')

# PPO agent specification
agent = dict(
    agent='ppo',
    # Automatically configured network
    network='auto',
    # PPO optimization parameters
    batch_size=10, update_frequency=2, learning_rate=3e-4, multi_step=10,
    subsampling_fraction=0.33,
    # Reward estimation
    likelihood_ratio_clipping=0.2, discount=0.99, predict_terminal_values=False,
    # Baseline network and optimizer
    baseline=dict(type='auto', size=32, depth=1),
    baseline_optimizer=dict(optimizer='adam', learning_rate=1e-3, multi_step=10),
    # Preprocessing
    state_preprocessing='linear_normalization'
)

# Initialize the runner
runner = Runner(agent=agent, environment=environment, max_episode_timesteps=500)

# Train for 200 episodes
runner.run(num_episodes=200)
runner.close()
```

Sources: [examples/quickstart.py:16-62]()

## Saving and Loading Models

You can save and load your trained agents:

```python
# Save agent during training with a saver
agent = Agent.create(
    agent='ppo', environment=environment,
    saver=dict(directory='models', frequency=10, max_checkpoints=5)
)

# Or save explicitly
agent.save(directory='models', format='numpy')

# Load a saved agent
agent = Agent.load(directory='models', environment=environment)
```

Sources: [examples/quickstart.py:44-52](), [test/test_examples.py:673-686]()

## Next Steps

After getting comfortable with the basics, you can explore:

1. Different agent implementations like PPO, DQN, or A2C
2. Advanced environment configurations 
3. Custom network architectures
4. Optimizers and hyperparameter tuning
5. [Advanced features](#10) like action masking, parallel execution, and more

---

