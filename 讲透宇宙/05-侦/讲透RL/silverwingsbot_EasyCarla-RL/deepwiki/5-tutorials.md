<!-- source: DeepWiki mcp.deepwiki.com · repo silverwingsbot/EasyCarla-RL · page 5 Tutorials · fetched 2026-12-07 -->

# Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This section provides practical guides for using EasyCarla-RL in different scenarios. These tutorials will walk you through the process of setting up, training, and evaluating reinforcement learning agents within the EasyCarla environment. For a general overview of the EasyCarla-RL framework, see [Overview](#1). For details about the environment structure, see [EasyCarla Environment](#2).

## Prerequisites

Before proceeding with the tutorials, ensure you have:

1. CARLA simulator installed and running (see [Installation and Requirements](#1.1))
2. EasyCarla-RL package installed
3. Required dependencies installed

```bash
# Install EasyCarla-RL
git clone https://github.com/silverwingsbot/EasyCarla-RL.git
cd EasyCarla-RL
pip install -r requirements.txt
pip install -e .
```

Sources: [README.md:23-44]()

## Basic Usage Tutorial

### Creating and Configuring the Environment

The first step in using EasyCarla-RL is creating and configuring the environment. The following example demonstrates the basic setup:

```python
import gym
import easycarla

# Create the environment
env = gym.make('CarlaEnv-v0')

# Reset the environment to get initial observation
obs = env.reset()
```

The environment configuration can be customized by passing parameters during creation:

```python
env = gym.make('CarlaEnv-v0', 
               num_vehicles=20,  # Number of background vehicles
               lidar_range=40,   # LiDAR detection range
               enable_traffic_lights=True)  # Whether to enable traffic lights
```

When you've finished using the environment, make sure to close it properly:

```python
env.close()
```

Sources: [README.md:48-61]()

### Environment Interaction Workflow

The following diagram illustrates the basic workflow for interacting with the EasyCarla environment:

**Environment Interaction Workflow**
```mermaid
flowchart TD
    subgraph "Environment Setup"
        A["Create Environment: gym.make('CarlaEnv-v0')"]
        B["Reset Environment: env.reset()"]
    end
    
    subgraph "Agent-Environment Loop"
        C["Get Action from Agent: action"]
        D["Step Environment: env.step(action)"]
        E["Receive: obs, reward, done, info"]
    end
    
    subgraph "Termination"
        F["Environment Cleanup: env.close()"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E -->|"if done"| F
    E -->|"if not done"| C
```

Sources: [README.md:48-61]()

## Training Agents with EasyCarla

### Training Process Overview

The following diagram shows the general process for training a reinforcement learning agent with EasyCarla-RL:

**Training Process Overview**
```mermaid
flowchart TD
    subgraph "Environment Setup"
        A["Initialize CarlaEnv"]
        B["Create Agent"]
        C["Initialize Training Parameters"]
    end
    
    subgraph "Training Loop"
        D["Reset Environment: env.reset()"]
        E["Sample Action: agent.get_action(obs)"]
        F["Environment Step: env.step(action)"]
        G["Store Experience"]
        H["Update Agent"]
    end
    
    subgraph "Model Management"
        I["Evaluate Performance"]
        J["Save Checkpoint"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H -->|"Episode continues"| E
    H -->|"Episode ends"| I
    I --> J
    J --> D
```

Sources: [README.md:63-77]()

### Implementing a Training Script

Here's a basic structure for a training script using EasyCarla-RL:

```python
import gym
import easycarla
import numpy as np

# Create the environment
env = gym.make('CarlaEnv-v0')

# Initialize your agent
agent = YourAgent()  # Replace with your agent implementation

# Training parameters
n_episodes = 1000
max_steps = 500

for episode in range(n_episodes):
    obs = env.reset()
    episode_reward = 0
    episode_cost = 0
    
    for step in range(max_steps):
        # Select action from agent
        action = agent.get_action(obs)
        
        # Take action in environment
        next_obs, reward, done, info = env.step(action)
        
        # Extract cost from info
        cost = info.get('cost', 0)
        
        # Store experience in agent
        agent.store_experience(obs, action, reward, next_obs, done, cost)
        
        # Update agent
        if step % update_frequency == 0:
            agent.update()
        
        obs = next_obs
        episode_reward += reward
        episode_cost += cost
        
        if done:
            break
    
    # Log progress
    print(f"Episode {episode}: Reward = {episode_reward}, Cost = {episode_cost}")
    
    # Save model periodically
    if episode % save_frequency == 0:
        agent.save_model(f"model_checkpoint_{episode}")

# Clean up
env.close()
```

This template illustrates the core components needed for training an RL agent with EasyCarla-RL. You'll need to implement the `YourAgent` class with methods for action selection, experience storage, and model updates.

### Connection Between RL Concepts and Code Entities

The following diagram maps reinforcement learning concepts to their implementation within the EasyCarla-RL framework:

**RL Concepts to Code Entities**
```mermaid
graph TD
    subgraph "RL Components"
        A["Environment"]
        B["Agent"]
        C["Observation Space"]
        D["Action Space"]
        E["Reward Function"]
        F["Cost Function"]
    end
    
    subgraph "EasyCarla Code Entities"
        G["CarlaEnv"]
        H["Your RL Agent Implementation"]
        I["CarlaEnv._get_obs()"]
        J["CarlaEnv.action_space"]
        K["CarlaEnv._get_reward()"]
        L["CarlaEnv._get_cost()"]
    end
    
    A --- G
    B --- H
    C --- I
    D --- J
    E --- K
    F --- L
```

Sources: [README.md:9-21]()

### Example: Training with Diffusion Q-Learning

For advanced RL implementations, EasyCarla-RL provides an example of using Diffusion Q-Learning (DQL) in the `example` directory. The implementation details are available in the repository under `example/agents/` directory.

To train a DQL agent:

1. Configure the parameters in the `example/params_dql/` directory
2. Run the training script located in the example directory

Sources: [README.md:63-77]()

## Evaluating Agents

### Evaluation Process

The evaluation process involves running your trained agent in the environment and measuring its performance. The following diagram illustrates this process:

**Agent Evaluation Process**
```mermaid
flowchart TD
    subgraph "Setup"
        A["Load Trained Agent"]
        B["Initialize CarlaEnv"]
        C["Initialize Metrics"]
    end
    
    subgraph "Evaluation Loop"
        D["Reset Environment: env.reset()"]
        E["Agent Selects Action"]
        F["Environment Step: env.step(action)"]
        G["Record Metrics"]
    end
    
    subgraph "Analysis"
        H["Calculate Performance Statistics"]
        I["Visualize Results"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G -->|"Episode continues"| E
    G -->|"Episode ends"| H
    H --> I
```

Sources: [README.md:63-77]()

### Implementing an Evaluation Script

Here's a template for evaluating a trained agent:

```python
import gym
import easycarla
import numpy as np

# Create the environment
env = gym.make('CarlaEnv-v0')

# Load your trained agent
agent = YourAgent()
agent.load_model("path_to_model_checkpoint")

# Evaluation parameters
n_eval_episodes = 10
max_steps = 500

# Metrics storage
episode_rewards = []
episode_costs = []
success_rate = 0

for episode in range(n_eval_episodes):
    obs = env.reset()
    episode_reward = 0
    episode_cost = 0
    success = False
    
    for step in range(max_steps):
        # Select action from agent (typically without exploration)
        action = agent.get_action(obs, evaluation=True)
        
        # Take action in environment
        next_obs, reward, done, info = env.step(action)
        
        # Extract cost and additional info
        cost = info.get('cost', 0)
        
        obs = next_obs
        episode_reward += reward
        episode_cost += cost
        
        if done:
            # Check if the episode was successful
            if info.get('success', False):
                success = True
                success_rate += 1
            break
    
    # Store episode metrics
    episode_rewards.append(episode_reward)
    episode_costs.append(episode_cost)
    
    print(f"Episode {episode}: Reward = {episode_reward}, Cost = {episode_cost}, Success = {success}")

# Calculate and report overall metrics
avg_reward = np.mean(episode_rewards)
avg_cost = np.mean(episode_costs)
success_rate = success_rate / n_eval_episodes * 100

print(f"Average Reward: {avg_reward}")
print(f"Average Cost: {avg_cost}")
print(f"Success Rate: {success_rate}%")

# Clean up
env.close()
```

### Example: Evaluating a Pre-trained Diffusion Q-Learning Agent

EasyCarla-RL provides an example script for evaluating a pre-trained Diffusion Q-Learning agent:

```bash
cd example
python run_dql_in_carla.py
```

This script loads a pre-trained model from the `example/params_dql/` directory and evaluates it in the EasyCarla environment. Make sure your CARLA server is running before executing this script.

Sources: [README.md:63-77]()

### Performance Metrics

When evaluating an autonomous driving agent in EasyCarla-RL, consider the following metrics:

| Metric | Description | How to Calculate |
|--------|-------------|-----------------|
| Success Rate | Percentage of episodes where the agent reaches the destination | Count successful episodes / Total episodes |
| Average Reward | Mean reward across evaluation episodes | Sum of episode rewards / Number of episodes |
| Average Cost | Mean cost across evaluation episodes | Sum of episode costs / Number of episodes |
| Collisions | Number of collisions with vehicles, pedestrians, or objects | Count collision events |
| Lane Deviations | Time spent outside the correct lane | Sum time steps where agent is outside lane |
| Traffic Light Violations | Number of traffic light violations | Count red light crossings |
| Average Speed | Mean speed of the vehicle during evaluation | Sum of velocities / Number of time steps |

These metrics provide a comprehensive evaluation of your agent's performance, covering both task completion and safety aspects.

Sources: [README.md:14-20]()

## Advanced Topics

### Customizing the Environment

The CarlaEnv can be customized to suit specific research needs. You can modify observation spaces, reward functions, or add additional sensors by extending the base environment.

### Combining with Other RL Libraries

EasyCarla-RL follows the OpenAI Gym interface, making it compatible with popular RL libraries like Stable Baselines3, Ray RLlib, and others. The environment can be wrapped and used with these libraries with minimal modification.

### Running on Multiple Machines

For distributed training, you can run the CARLA server on one machine and the EasyCarla-RL environment with your agent on another. This requires proper network configuration between the machines.

Sources: [README.md:9-21]()

---

