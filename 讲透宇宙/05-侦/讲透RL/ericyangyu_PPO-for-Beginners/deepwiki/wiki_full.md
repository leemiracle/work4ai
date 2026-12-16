# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [graph_code/ppo_for_beginners/ppo.py](graph_code/ppo_for_beginners/ppo.py)
- [main.py](main.py)
- [ppo.py](ppo.py)

</details>



This document provides an overview of the PPO for Beginners repository, which offers a clean, well-documented implementation of the Proximal Policy Optimization (PPO) algorithm using PyTorch. The repository is designed for educational purposes, making it accessible for those who want to understand how PPO works at a practical level.

## Purpose and Scope

The PPO for Beginners repository aims to:

1. Provide a clear, minimalist implementation of the PPO algorithm
2. Follow the standard PPO pseudocode from OpenAI's Spinning Up
3. Include detailed comments explaining each step
4. Demonstrate how to build, train, and evaluate reinforcement learning agents using PPO

This page covers the high-level architecture of the codebase. For detailed information about the PPO algorithm implementation, see [PPO Algorithm Implementation](#2).

Sources: [README.md:3-17]()

## Repository Structure

The repository consists of several key components that work together to implement the PPO algorithm:

```mermaid
graph TD
    A["main.py"] -->|"Entry point"| B["ppo.py"]
    B -->|"Uses"| C["network.py"]
    A -->|"Calls"| D["eval_policy.py"]
    E["arguments.py"] -->|"Configures"| A
    
    B -->|"Implements"| F["PPO Algorithm"]
    C -->|"Defines"| G["Actor-Critic Networks"]
    D -->|"Enables"| H["Policy Testing"]
    E -->|"Provides"| I["CLI Arguments"]
    
    subgraph "Visualization Tools"
        J["graph_code/"]
    end
```

### Key Components

| File | Purpose |
|------|---------|
| `main.py` | Entry point that initializes environment and model, handles training/testing |
| `ppo.py` | Core implementation of the PPO algorithm and associated methods |
| `network.py` | Defines neural network architecture for policy and value functions |
| `eval_policy.py` | Standalone module for evaluating trained policies |
| `arguments.py` | Parses command-line arguments |
| `graph_code/` | Tools for performance analysis and visualization |

Sources: [README.md:47-58](), [main.py:1-117]()

## PPO Algorithm Implementation

The PPO algorithm in this repository closely follows the standard PPO pseudocode with line-by-line comments referencing the original algorithm steps.

```mermaid
flowchart TD
    A["Initialize PPO"] --> B["Create actor & critic networks"]
    B --> C["Start training loop"]
    C --> D["rollout(): Collect trajectories"]
    D --> E["compute_rtgs(): Calculate rewards-to-go"]
    E --> F["evaluate(): Calculate advantages"]
    F --> G["For multiple epochs"]
    G --> H["Update actor and critic networks"]
    H --> I["Log performance metrics"]
    I --> J{"Save model?"}
    J -->|"Yes"| K["Save networks"]
    J -->|"No"| L{"Done?"}
    K --> L
    L -->|"No"| C
    L -->|"Yes"| M["End training"]
```

The implementation follows an actor-critic architecture, where:
- Actor network: Determines the policy (which actions to take)
- Critic network: Estimates the value function (how good states are)

Sources: [ppo.py:1-67](), [ppo.py:67-150]()

## Code Structure to PPO Algorithm Mapping

This diagram shows how the code structure maps to PPO algorithm concepts:

```mermaid
graph TD
    A["PPO Class<br>(ppo.py)"] -->|"Creates"| B["Actor Network<br>(FeedForwardNN)"]
    A -->|"Creates"| C["Critic Network<br>(FeedForwardNN)"]
    
    A -->|"learn()"| D["Main PPO Algorithm"]
    A -->|"rollout()"| E["Experience Collection"]
    A -->|"compute_rtgs()"| F["Rewards-to-Go Calculation"]
    A -->|"evaluate()"| G["Value & Policy Evaluation"]
    A -->|"get_action()"| H["Action Sampling"]
    
    E -->|"Produces"| I["batch_obs<br>batch_acts<br>batch_log_probs"]
    F -->|"Computes"| J["batch_rtgs"]
    G -->|"Computes"| K["Advantages (A_k)"]
    
    D -->|"Uses"| L["PPO Clipped Objective"]
    L -->|"Implements"| M["ratio = π_θ(a|s)/π_θ_old(a|s)"]
    L -->|"Implements"| N["L = min(ratio*A, clip(ratio,1-ε,1+ε)*A)"]
```

Sources: [ppo.py:17-66](), [ppo.py:67-150](), [ppo.py:151-231]()

## Data Flow During Training

The following diagram illustrates the data flow during PPO training:

```mermaid
sequenceDiagram
    participant Main as main.py
    participant PPO as PPO class
    participant Actor as Actor Network
    participant Critic as Critic Network
    participant Env as Environment
    
    Main->>PPO: train(hyperparameters)
    loop Until max timesteps
        PPO->>Env: Collect experience (rollout)
        Env->>PPO: States, actions, rewards
        PPO->>PPO: Compute rewards-to-go
        PPO->>Critic: Evaluate states
        Critic->>PPO: State values
        PPO->>PPO: Calculate advantages
        
        loop For n_updates_per_iteration
            PPO->>Actor: Get action distributions
            Actor->>PPO: Action means
            PPO->>PPO: Calculate policy ratios
            PPO->>PPO: Compute losses
            PPO->>Actor: Update policy
            PPO->>Critic: Update value function
        end
        
        PPO->>PPO: Log metrics
        PPO->>Main: Save models (if needed)
    end
```

Sources: [ppo.py:67-150](), [main.py:15-49]()

## Key Concepts Implemented

### Actor-Critic Architecture

The implementation uses two neural networks:
1. **Actor Network** - Outputs the mean of a Gaussian policy distribution
2. **Critic Network** - Estimates the value function

Both networks use the same architecture (defined in `network.py`) but with different output dimensions.

### Policy Distribution

The code uses a multivariate Gaussian distribution with:
- Mean: output from the actor network
- Covariance: diagonal matrix with constant variance

This allows for continuous action spaces, sampling actions during training, and calculating log probabilities for the PPO update.

### PPO Update

The core of PPO is the clipped surrogate objective:
```
L = min(ratio * advantage, clip(ratio, 1-ε, 1+ε) * advantage)
```

Where `ratio = π_θ(a|s) / π_θ_old(a|s)` represents how the current policy compares to the policy that collected the data.

Sources: [ppo.py:96-141]()

## Usage

The repository can be used in three primary ways:

1. **Training from scratch**:
   ```
   python main.py
   ```

2. **Testing a trained model**:
   ```
   python main.py --mode test --actor_model ppo_actor.pth
   ```

3. **Continuing training with existing models**:
   ```
   python main.py --actor_model ppo_actor.pth --critic_model ppo_critic.pth
   ```

Hyperparameters can be configured in `main.py`.

Sources: [README.md:21-44](), [main.py:84-117]()

## Environment Requirements

The implementation works with Gymnasium environments that have:
- Box observation spaces
- Box action spaces

This makes it suitable for continuous control tasks like the Pendulum-v1 environment used in the examples.

Sources: [ppo.py:21-44](), [main.py:108-111]()

---

# Page: PPO Algorithm Implementation

# PPO Algorithm Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [graph_code/ppo_for_beginners/ppo.py](graph_code/ppo_for_beginners/ppo.py)
- [main.py](main.py)
- [ppo.py](ppo.py)

</details>



This page provides a high-level overview of how the Proximal Policy Optimization (PPO) algorithm is implemented in this repository. It explains the core components, workflow, and key mechanisms that enable PPO to efficiently train reinforcement learning agents.

For detailed explanations of the neural network architecture, see [Neural Network Architecture](#2.2). For more information about the training process details, see [Training Process](#2.3).

## Overview

The PPO implementation in this repository follows the standard PPO algorithm as described in OpenAI's Spinning Up documentation. The code is deliberately designed to be straightforward and educational, with extensive comments and minimal optimization tricks to keep the core algorithm clear.

The implementation consists of a `PPO` class in `ppo.py` that handles the complete training process, from collecting environment interactions to updating the actor and critic networks.

```mermaid
flowchart TD
    A["main.py"] -->|"initializes"| B["PPO Class"]
    B -->|"creates"| C["Actor Network"]
    B -->|"creates"| D["Critic Network"]
    B -->|"interacts with"| E["Environment"]
    B -->|"implements"| F["PPO Algorithm"]
    F -->|"consists of"| G["Rollout Collection"]
    F -->|"consists of"| H["Advantage Calculation"]
    F -->|"consists of"| I["Policy Update"]
    G -->|"feeds into"| H
    H -->|"feeds into"| I
    I -->|"updates"| C
    I -->|"updates"| D
```

Sources: [ppo.py](). [main.py]().

## Core Components

The PPO implementation consists of the following core components:

| Component | Description | Location |
|-----------|-------------|----------|
| PPO Class | Main algorithm implementation that handles training | [ppo.py:17-403]() |
| Actor Network | Policy network that maps states to actions | Created at [ppo.py:46]() |
| Critic Network | Value network that estimates state values | Created at [ppo.py:47]() |
| Environment Interface | Handles interactions with OpenAI Gym environments | Used throughout [ppo.py]() |
| Training Loop | Main loop that runs the PPO algorithm | [ppo.py:67-149]() |
| Rollout Collection | Gathers experience from the environment | [ppo.py:151-231]() |
| Advantage Calculation | Computes advantages for policy updates | [ppo.py:96-103]() |
| Policy Update | Updates actor and critic networks based on collected data | [ppo.py:106-141]() |

Sources: [ppo.py]().

## Algorithm Workflow

The PPO algorithm implementation follows a specific workflow that aligns with the pseudocode referenced in the file header at [ppo.py:1-5]().

```mermaid
flowchart TD
    A["Initialize PPO"] -->|"ALG STEP 1"| B["Create actor & critic networks"]
    B --> C["Start training loop"]
    C -->|"ALG STEP 2"| D["Continue until max timesteps"]
    D -->|"ALG STEP 3"| E["Collect batch data via rollout()"]
    E -->|"ALG STEP 4"| F["Compute rewards-to-go"]
    F -->|"ALG STEP 5"| G["Calculate advantages"]
    G -->|"ALG STEP 6 & 7"| H["For n_updates_per_iteration"]
    H --> I["Evaluate observations & actions"]
    I --> J["Calculate policy ratios"]
    J --> K["Compute surrogate losses"]
    K --> L["Update actor & critic networks"]
    L --> M["Log performance metrics"]
    H --> N["Done with updates?"]
    N -->|"No"| H
    N -->|"Yes"| O["Save model if needed"]
    O --> P["Continue training?"]
    P -->|"No"| Q["End training"]
    P -->|"Yes"| C
```

Sources: [ppo.py:17-149]().

## Initialization Process

The PPO class is initialized with a policy class, environment, and hyperparameters. The initialization process includes:

1. Environment compatibility checks
2. Hyperparameter initialization
3. Actor and critic network creation
4. Optimizer setup
5. Covariance matrix initialization for action sampling
6. Logger setup

```mermaid
sequenceDiagram
    participant M as "main.py"
    participant P as "PPO Class"
    participant A as "Actor Network"
    participant C as "Critic Network"
    participant O as "Optimizers"
    
    M->>P: Create PPO instance with hyperparameters
    P->>P: Check environment compatibility
    P->>P: Initialize hyperparameters
    P->>A: Create actor network
    P->>C: Create critic network
    P->>O: Initialize Adam optimizers
    P->>P: Setup covariance matrix
    P->>P: Initialize logger
    P->>M: Return initialized PPO instance
```

Sources: [ppo.py:21-65](), [main.py:31-48]().

## Training Process

The main training process is initiated by the `learn()` method and follows these steps:

1. Run until the specified total timesteps are reached
2. Collect batches of data through environment interaction (rollout)
3. Calculate advantages from the collected data
4. Perform multiple policy updates for each batch of data
5. Log performance metrics
6. Save the model periodically

Key hyperparameters that control this process include:
- `timesteps_per_batch`: Number of timesteps to collect before updating
- `max_timesteps_per_episode`: Maximum episode length
- `n_updates_per_iteration`: Number of policy updates per batch of data
- `lr`: Learning rate
- `gamma`: Discount factor
- `clip`: PPO clipping parameter

Sources: [ppo.py:67-149](), [main.py:97-106]().

## Data Collection (Rollout)

The `rollout()` method collects fresh batches of data by interacting with the environment:

```mermaid
flowchart TD
    A["Start rollout()"] --> B["Initialize batch data structures"]
    B --> C["Set t = 0 (timesteps counter)"]
    C --> D{"t < timesteps_per_batch?"}
    D -->|"No"| E["Process collected data"]
    D -->|"Yes"| F["Reset environment"]
    F --> G["Start episode loop"]
    G --> H["Get action from policy"]
    H --> I["Take step in environment"]
    I --> J["Record observation, action, reward, log_prob"]
    J --> K{"Episode done?"}
    K -->|"No"| L["t++"]
    L --> G
    K -->|"Yes"| M["Record episode length and rewards"]
    M --> C
    E --> N["Convert data to tensors"]
    N --> O["Compute rewards-to-go"]
    O --> P["Update logger"]
    P --> Q["Return collected batch data"]
```

Sources: [ppo.py:151-231]().

## Policy Updates

For each batch of data, the policy is updated multiple times (`n_updates_per_iteration`). Each update consists of:

1. Evaluating observations and actions with the current policy
2. Calculating the probability ratio between new and old policies
3. Computing surrogate losses using PPO's clipped objective
4. Updating actor and critic networks using gradient descent

```mermaid
flowchart TD
    A["Start policy update"] --> B["Evaluate observations & actions"]
    B --> C["Calculate policy ratios"]
    C --> D["Compute surrogate losses"]
    D --> E["Calculate actor loss (min of surrogate losses)"]
    D --> F["Calculate critic loss (MSE)"]
    E --> G["Update actor network"]
    F --> H["Update critic network"]
    G --> I["Log actor loss"]
    H --> I
    I --> J["Return to training loop"]
```

Sources: [ppo.py:106-141]().

## Advantage Calculation

Advantages are calculated as the difference between rewards-to-go and value function estimates. This implementation also includes a normalization step to improve stability:

```mermaid
flowchart TD
    A["Calculate advantages"] --> B["Get value estimates V from critic"]
    B --> C["A_k = batch_rtgs - V"]
    C --> D["Normalize advantages"]
    D --> E["Return normalized advantages"]
```

Sources: [ppo.py:96-103]().

## Action Sampling

The `get_action()` method samples actions from a multivariate normal distribution based on the mean action predicted by the actor network:

```mermaid
flowchart TD
    A["get_action(obs)"] --> B["Query actor for mean action"]
    B --> C["Create multivariate normal distribution"]
    C --> D["Sample action from distribution"]
    D --> E["Calculate log probability of action"]
    E --> F["Return action and log probability"]
```

Sources: [ppo.py:263-289]().

## Rewards-to-Go Calculation

The `compute_rtgs()` method calculates discounted rewards-to-go for each timestep in the batch:

```mermaid
flowchart TD
    A["compute_rtgs(batch_rews)"] --> B["Initialize batch_rtgs array"]
    B --> C["Loop through episodes in reverse"]
    C --> D["Set discounted_reward = 0"]
    D --> E["Loop through rewards in episode in reverse"]
    E --> F["discounted_reward = reward + gamma * discounted_reward"]
    F --> G["Add discounted_reward to batch_rtgs"]
    G --> H{"More rewards in episode?"}
    H -->|"Yes"| E
    H -->|"No"| I{"More episodes?"}
    I -->|"Yes"| C
    I -->|"No"| J["Convert batch_rtgs to tensor"]
    J --> K["Return batch_rtgs"]
```

Sources: [ppo.py:233-261]().

## PPO Code Structure

The `PPO` class has a clear structure with methods corresponding to different parts of the algorithm:

| Method | Purpose | Algorithm Step |
|--------|---------|---------------|
| `__init__` | Initialize networks and hyperparameters | ALG STEP 1 |
| `learn` | Main training loop | ALG STEP 2 |
| `rollout` | Collect experience data | ALG STEP 3 |
| `compute_rtgs` | Calculate rewards-to-go | ALG STEP 4 |
| `evaluate` | Evaluate observations and actions | Used in ALG STEP 5-7 |
| `get_action` | Sample actions from policy | Used in rollout |
| `_init_hyperparameters` | Set up hyperparameters | Support function |
| `_log_summary` | Log training progress | Support function |

Sources: [ppo.py:17-403]().

## Integration with Main Program

The PPO implementation integrates with the main program as follows:

```mermaid
flowchart TD
    A["main.py"] -->|"parse arguments"| B["get_args()"]
    B --> C{"mode == 'train'?"}
    C -->|"Yes"| D["train() function"]
    C -->|"No"| E["test() function"]
    D --> F["Create PPO instance"]
    F --> G["Load existing model if specified"]
    G --> H["Call PPO.learn()"]
    E --> I["Load actor model"]
    I --> J["Call eval_policy()"]
```

Sources: [main.py:1-122]().

## Conclusion

This PPO implementation follows the standard algorithm steps while maintaining clarity and educational value. It provides a solid foundation for understanding PPO and can be extended or optimized for specific use cases.

For more details on the neural network architecture, see [Neural Network Architecture](#2.2), and for an in-depth look at the training process, refer to [Training Process](#2.3).

Sources: [ppo.py](), [main.py]().

---

# Page: Core PPO Algorithm

# Core PPO Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graph_code/ppo_for_beginners/ppo.py](graph_code/ppo_for_beginners/ppo.py)
- [main.py](main.py)
- [ppo.py](ppo.py)

</details>



This document provides a detailed explanation of the Proximal Policy Optimization (PPO) algorithm implementation within the repository. It focuses on the core PPO class, its components, and how it implements the critical steps of the PPO algorithm. For information about the neural network architecture used by PPO, see [Neural Network Architecture](#2.2).

## Overview of the PPO Class

The PPO implementation is centered around the `PPO` class in `ppo.py`, which handles the entire training process from data collection to policy updates. The implementation closely follows the original PPO algorithm pseudocode as referenced in the source code comments.

```mermaid
flowchart TD
    A["PPO Class"] --> B["Initialize Networks"]
    B --> C["Main Training Loop"]
    C --> D["Rollout: Collect Trajectories"]
    D --> E["Compute Advantages"]
    E --> F["Policy Update Loop"]
    F --> G["Network Updates"]
    G --> C
    C --> H["Save Models"]
```

Sources: [ppo.py:17-403]()

## Initialization and Setup

Upon initialization, the PPO class performs several important setup steps:

1. **Environment validation**: Ensures the environment has compatible observation and action spaces
2. **Hyperparameter initialization**: Sets up default and custom training parameters
3. **Network creation**: Initializes actor and critic networks
4. **Optimizer setup**: Creates optimizers for both networks
5. **Covariance matrix initialization**: For action sampling from a multivariate normal distribution
6. **Logging preparation**: Sets up tracking for performance metrics

```mermaid
flowchart LR
    A["__init__"] --> B["Validate Environment"]
    A --> C["Initialize Hyperparameters"]
    A --> D["Create Actor Network"]
    A --> E["Create Critic Network"]
    A --> F["Setup Optimizers"]
    A --> G["Initialize Covariance Matrix"]
    A --> H["Setup Logger"]
    
    subgraph "Actor-Critic Structure"
        D --> I["Action Distribution"]
        E --> J["State Value Estimation"]
    end
```

Sources: [ppo.py:21-65]()

The initialization extracts environment dimensions, creates policy networks, and prepares for training:

```
self.obs_dim = env.observation_space.shape[0]
self.act_dim = env.action_space.shape[0]

self.actor = policy_class(self.obs_dim, self.act_dim)
self.critic = policy_class(self.obs_dim, 1)
```

Sources: [ppo.py:40-47]()

## Main Learning Algorithm

The PPO learning process is implemented in the `learn()` method, which orchestrates the entire training loop until the specified total timesteps are reached. Each iteration consists of:

1. Collecting experience through rollouts
2. Computing advantages
3. Updating policy and value networks multiple times on the same batch of data
4. Logging performance metrics

```mermaid
sequenceDiagram
    participant Main as "learn()"
    participant Rollout as "rollout()"
    participant Advantage as "Advantage Calculation"
    participant Update as "Policy Update Loop"
    participant Log as "Logging"
    
    Main->>Main: Initialize counters
    loop Until total_timesteps reached
        Main->>Rollout: Collect experiences
        Rollout->>Main: Return trajectories
        Main->>Advantage: Calculate advantages
        Main->>Update: Update for n epochs
        loop n_updates_per_iteration
            Update->>Update: Compute current policy values
            Update->>Update: Calculate policy ratios
            Update->>Update: Compute clipped objective
            Update->>Update: Update actor network
            Update->>Update: Update critic network
        end
        Main->>Log: Log performance
        alt save_freq reached
            Main->>Main: Save model checkpoints
        end
    end
```

Sources: [ppo.py:67-149]()

## Rollout: Experience Collection

The `rollout()` method is responsible for collecting experience by interacting with the environment. This is a critical step as PPO is an on-policy algorithm that requires fresh data for each policy update.

```mermaid
flowchart TD
    A["rollout()"] --> B["Initialize batch containers"]
    B --> C["Run episodes until batch filled"]
    
    subgraph "Episode Collection"
        C --> D["Reset environment"]
        D --> E["For each step in episode"]
        E --> F["Get action from policy"]
        F --> G["Execute action in environment"]
        G --> H["Store observation, action, reward, log_prob"]
        H --> I{"Done or max steps?"}
        I -->|"No"| E
        I -->|"Yes"| J["Record episode stats"]
        J --> K{"Batch full?"}
        K -->|"No"| C
        K -->|"Yes"| L["Process batch data"]
    end
    
    L --> M["Compute rewards-to-go"]
    M --> N["Return batch data"]
```

Sources: [ppo.py:151-231](), [ppo.py:233-257]()

During rollout, the algorithm:

1. Collects observations, actions, rewards, and log probabilities
2. Runs multiple episodes until the batch size is reached
3. Computes rewards-to-go for each timestep in the batch
4. Converts collected data to tensors for further processing

The `get_action()` method is used during rollout to sample actions from the current policy:

```
mean = self.actor(obs)
dist = MultivariateNormal(mean, self.cov_mat)
action = dist.sample()
log_prob = dist.log_prob(action)
```

Sources: [ppo.py:259-290]()

## Advantage Calculation

After collecting a batch of experiences, the algorithm calculates advantages, which measure how much better an action is compared to the average action in a given state:

```
V, _ = self.evaluate(batch_obs, batch_acts)
A_k = batch_rtgs - V.detach()
```

The implementation also normalizes advantages to improve training stability:

```
A_k = (A_k - A_k.mean()) / (A_k.std() + 1e-10)
```

Sources: [ppo.py:95-103]()

## Policy Optimization

The core of PPO is its policy optimization step, which updates the actor and critic networks multiple times per batch of data:

```mermaid
flowchart TD
    A["Policy Update Loop"] --> B["Evaluate current policy"]
    B --> C["Calculate probability ratios"]
    C --> D["Compute surrogate objectives"]
    D --> E["Calculate actor loss"]
    D --> F["Calculate critic loss"]
    E --> G["Update actor network"]
    F --> H["Update critic network"]
```

Sources: [ppo.py:105-141]()

The critical components of the policy update include:

1. **Policy Ratio Calculation**: Computes how the current policy's action probabilities compare to the ones used during data collection
   ```
   ratios = torch.exp(curr_log_probs - batch_log_probs)
   ```

2. **Clipped Surrogate Objective**: Implements PPO's key innovation - limiting the policy update size
   ```
   surr1 = ratios * A_k
   surr2 = torch.clamp(ratios, 1 - self.clip, 1 + self.clip) * A_k
   actor_loss = (-torch.min(surr1, surr2)).mean()
   ```

3. **Value Function Update**: Minimizes the mean squared error between predicted values and rewards-to-go
   ```
   critic_loss = nn.MSELoss()(V, batch_rtgs)
   ```

Sources: [ppo.py:107-128]()

## Rewards-to-Go Computation

The `compute_rtgs()` method calculates the discounted sum of future rewards for each timestep:

```mermaid
flowchart LR
    A["compute_rtgs()"] --> B["For each episode"]
    B --> C["For each step (in reverse)"]
    C --> D["Compute discounted reward"]
    D --> E["Store rewards-to-go"]
    E --> F["Return batch_rtgs tensor"]
```

The implementation uses a reverse iteration for efficient calculation:

```
for ep_rews in reversed(batch_rews):
    discounted_reward = 0
    for rew in reversed(ep_rews):
        discounted_reward = rew + discounted_reward * self.gamma
        batch_rtgs.insert(0, discounted_reward)
```

Sources: [ppo.py:233-257]()

## Hyperparameters

The implementation uses several key hyperparameters that control the algorithm's behavior:

| Parameter | Default | Description |
|-----------|---------|-------------|
| timesteps_per_batch | 4800 | Number of timesteps to collect per batch |
| max_timesteps_per_episode | 1600 | Maximum timesteps per episode |
| n_updates_per_iteration | 5 | Number of policy update epochs per batch |
| lr | 0.005 | Learning rate for both actor and critic |
| gamma | 0.95 | Discount factor for rewards-to-go calculation |
| clip | 0.2 | Clipping parameter for limiting policy update size |
| render | True | Whether to render the environment during training |
| save_freq | 10 | Save model checkpoint every N iterations |

These hyperparameters can be customized when initializing the PPO class:

```
model = PPO(policy_class=FeedForwardNN, env=env, **hyperparameters)
```

Sources: [ppo.py:320-357](), [main.py:97-106]()

## Integration with Neural Networks

The PPO implementation works with any policy class that follows a specific structure. In this repository, the `FeedForwardNN` class from `network.py` is used for both actor and critic networks:

```mermaid
flowchart TD
    A["PPO"] --> B["Actor Network (FeedForwardNN)"]
    A --> C["Critic Network (FeedForwardNN)"]
    
    B --> D["Action Distribution"]
    C --> E["State Value"]
    
    F["Training Loop"] --> G["Actor Loss"]
    F --> H["Critic Loss"]
    
    G --> B
    H --> C
```

The actor network outputs action means used to create a multivariate normal distribution, while the critic network estimates state values. These networks share the same architecture but serve different purposes in the PPO algorithm.

Sources: [ppo.py:46-47](), [main.py:31]()

## Logging and Evaluation

The implementation includes comprehensive logging to track training progress:

```
self.logger = {
    'delta_t': time.time_ns(),
    't_so_far': 0,          # timesteps so far
    'i_so_far': 0,          # iterations so far
    'batch_lens': [],       # episodic lengths in batch
    'batch_rews': [],       # episodic returns in batch
    'actor_losses': [],     # losses of actor network in current iteration
}
```

After each iteration, the `_log_summary()` method reports key metrics including:
- Average episode length
- Average episode return
- Average actor loss
- Total timesteps
- Iteration time

Sources: [ppo.py:58-65](), [ppo.py:359-402]()

---

# Page: Neural Network Architecture

# Neural Network Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arguments.py](arguments.py)
- [graph_code/ppo_for_beginners/ppo.py](graph_code/ppo_for_beginners/ppo.py)
- [main.py](main.py)
- [network.py](network.py)
- [ppo.py](ppo.py)
- [requirements.txt](requirements.txt)

</details>



This document provides a detailed explanation of the neural network architecture used in the PPO for Beginners implementation. It covers the feed-forward neural network design, how actor and critic networks are structured, and how they integrate with the overall PPO algorithm. For information about the core PPO algorithm implementation, see [Core PPO Algorithm](#2.1).

## Overview of Neural Network Architecture

The PPO implementation uses a dual-network architecture consisting of an actor network and a critic network. Both networks share the same underlying architecture, but serve different functions:

1. **Actor Network**: Produces action probabilities given observations (policy function)
2. **Critic Network**: Estimates the value of states (value function)

This diagram shows the high-level neural network architecture used in the implementation:

```mermaid
graph TD
    subgraph "Neural Network Components"
        A["FeedForwardNN"] --> B["Actor Network"]
        A --> C["Critic Network"]
        
        B -->|"Outputs action<br>distribution parameters"| D["MultivariateNormal<br>Distribution"]
        C -->|"Outputs state<br>value estimates"| E["Value (V)"]
        
        D -->|"Sample"| F["Actions"]
        E -->|"Used to compute"| G["Advantages"]
        
        F --> H["Environment<br>Interaction"]
        G --> I["PPO Loss<br>Calculation"]
    end
```

Sources: [network.py:11-50](), [ppo.py:46-47]()

## FeedForwardNN Implementation

The `FeedForwardNN` class implements a standard 3-layer neural network with two hidden layers. This network is used for both the actor and critic networks.

```mermaid
graph LR
    subgraph "FeedForwardNN Architecture"
        A["Input Layer<br>(obs_dim)"] -->|"Linear + ReLU"| B["Hidden Layer 1<br>(64 units)"]
        B -->|"Linear + ReLU"| C["Hidden Layer 2<br>(64 units)"]
        C -->|"Linear"| D["Output Layer<br>(out_dim)"]
    end
```

### Network Structure Details

The network architecture has the following components:

| Layer | Size | Activation | Description |
|-------|------|------------|-------------|
| Input | Variable (`in_dim`) | None | Takes environment observations |
| Hidden 1 | 64 | ReLU | First hidden layer |
| Hidden 2 | 64 | ReLU | Second hidden layer |
| Output | Variable (`out_dim`) | None | Action means (actor) or state values (critic) |

This network structure is intentionally simple and serves as an educational example. The network includes automatic tensor conversion for numpy arrays, making it easier to use with environments that return numpy observations.

Sources: [network.py:11-50]()

## Actor-Critic Architecture

In the PPO implementation, two separate networks with identical architecture are created:

```mermaid
graph TD
    subgraph "PPO Neural Network Integration"
        A["Environment<br>observation_space"] -->|"obs_dim"| B["Actor Network<br>FeedForwardNN(obs_dim, act_dim)"]
        A -->|"obs_dim"| C["Critic Network<br>FeedForwardNN(obs_dim, 1)"]
        
        D["Environment<br>action_space"] -->|"act_dim"| B
        
        B -->|"Produces action<br>distribution means"| E["Action<br>Distribution"]
        C -->|"Estimates<br>state value"| F["V(state)"]
        
        E --> G["Action<br>Sampling"]
        F --> H["Advantage<br>Calculation"]
        
        G --> I["Environment<br>Interaction"]
        H --> J["PPO Update"]
        
        J -->|"Backpropagation"| B
        J -->|"Backpropagation"| C
    end
```

### Actor Network
- **Input**: State observation (dimension = `obs_dim`)
- **Output**: Mean of action distribution (dimension = `act_dim`)
- **Purpose**: Policy function π(a|s) that outputs action probabilities

### Critic Network
- **Input**: State observation (dimension = `obs_dim`)
- **Output**: Single scalar value (dimension = 1)
- **Purpose**: Value function V(s) that estimates state value

Sources: [ppo.py:46-47](), [ppo.py:263-289](), [ppo.py:291-317]()

## Network Initialization

The neural networks are initialized in the PPO constructor:

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant PPO as "PPO Class"
    participant Actor as "Actor Network"
    participant Critic as "Critic Network"
    
    Main->>PPO: Create PPO instance with FeedForwardNN
    PPO->>PPO: Extract env dimensions (obs_dim, act_dim)
    PPO->>Actor: Initialize actor = FeedForwardNN(obs_dim, act_dim)
    PPO->>Critic: Initialize critic = FeedForwardNN(obs_dim, 1)
    PPO->>PPO: Configure optimizers with learning rate
    PPO->>PPO: Initialize covariance matrix for action distribution
```

The network initialization involves:
1. Extracting observation and action dimensions from the environment
2. Creating the actor network with output dimension matching the action space
3. Creating the critic network with a single output (state value)
4. Initializing separate Adam optimizers for each network
5. Setting up the covariance matrix for the multivariate normal distribution

Sources: [ppo.py:21-65](), [main.py:31-31]()

## Action Generation

The actor network is used to generate actions through a stochastic policy:

```mermaid
graph TD
    A["Observation<br>from Environment"] -->|"Input"| B["Actor Network<br>FeedForwardNN"]
    B -->|"Output"| C["Mean Vector<br>of Action Distribution"]
    D["Covariance Matrix<br>torch.diag(cov_var)"] --> E["MultivariateNormal<br>Distribution"]
    C --> E
    E -->|"Sample"| F["Action<br>to take in environment"]
    E -->|"log_prob"| G["Log Probability<br>for training"]
```

The key steps in action generation:
1. The actor network processes the observation to output mean values
2. These means, along with a predefined covariance matrix, define a multivariate normal distribution
3. An action is sampled from this distribution, introducing exploration
4. The log probability of the sampled action is stored for later use in the PPO update

Sources: [ppo.py:263-289]()

## Value Estimation

The critic network estimates state values used for advantage calculation:

```mermaid
graph TD
    A["Batch of<br>Observations"] -->|"Input"| B["Critic Network<br>FeedForwardNN"]
    B -->|"Output"| C["State Values V"]
    D["Batch of<br>Rewards-to-go"] --> E["Advantage<br>Calculation"]
    C --> E
    E -->|"A = RTG - V"| F["Advantages<br>for PPO Update"]
```

The critic network's value estimates are used to:
1. Calculate advantages by subtracting the value estimates from rewards-to-go
2. Create the critic loss based on mean squared error between predicted values and rewards-to-go

Sources: [ppo.py:95-103](), [ppo.py:291-317]()

## Network Training

Both networks are trained using separate optimizers but with the same learning rate:

```mermaid
sequenceDiagram
    participant PPO as "PPO learn() method"
    participant Actor as "Actor Network"
    participant Critic as "Critic Network"
    
    PPO->>PPO: Collect batch of rollout data
    PPO->>PPO: Compute rewards-to-go
    PPO->>PPO: Calculate advantages
    
    loop For n_updates_per_iteration
        PPO->>Actor: Forward pass: compute action log probs
        PPO->>Critic: Forward pass: compute state values
        PPO->>PPO: Calculate policy ratios
        PPO->>PPO: Compute clipped surrogate objective
        PPO->>PPO: Calculate actor loss
        PPO->>PPO: Calculate critic loss (MSE)
        
        PPO->>Actor: Backpropagation with actor loss
        PPO->>Critic: Backpropagation with critic loss
    end
```

The training process involves:
1. Using the current actor network to collect a batch of data
2. Computing advantages using the critic network
3. For multiple epochs per batch:
   - Evaluating the batch with both networks
   - Computing the PPO clipped objective for the actor
   - Computing the MSE loss for the critic
   - Updating both networks through backpropagation

Sources: [ppo.py:67-150](), [ppo.py:105-141]()

## Practical Implementation Details

### Network Hyperparameters

The neural networks have few directly tunable hyperparameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| Learning rate | 0.005 | Learning rate for Adam optimizer |
| Hidden layer size | 64 | Size of both hidden layers |
| Action covariance | 0.5 | Fixed variance for exploration |

These parameters are deliberately simple to facilitate understanding of the core PPO algorithm.

### Input/Output Processing

The `FeedForwardNN` class handles several practical details:
- Automatic conversion from numpy arrays to PyTorch tensors
- No output activation function, allowing:
  - Unconstrained outputs for action means (actor)
  - Direct value predictions (critic)

### Covariance Matrix Configuration

The PPO implementation uses a fixed diagonal covariance matrix for action sampling:

```python
self.cov_var = torch.full(size=(self.act_dim,), fill_value=0.5)
self.cov_mat = torch.diag(self.cov_var)
```

This simplification means:
- Each action dimension has the same variance (0.5)
- Action dimensions are independent (no covariance)
- The exploration noise is fixed rather than learned

Sources: [ppo.py:54-55](), [ppo.py:273-286]()

## Conclusion

The neural network architecture in this PPO implementation is intentionally straightforward, consisting of identical feed-forward networks for both the actor and critic components. This design prioritizes clarity and educational value over performance optimization, making it ideal for understanding the fundamental mechanics of PPO.

Sources: [network.py:11-50](), [ppo.py:46-47]()

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graph_code/ppo_for_beginners/ppo.py](graph_code/ppo_for_beginners/ppo.py)
- [main.py](main.py)
- [ppo.py](ppo.py)

</details>



## Purpose and Scope

This document explains the training process in the PPO for Beginners implementation. It covers how the agent collects experience data, calculates advantages, and updates neural networks to improve its policy. This page focuses on the training loop mechanics and data flow during learning.

For information about the core PPO algorithm design, see [Core PPO Algorithm](#2.1). For details about the neural network structures used, see [Neural Network Architecture](#2.2).

## Training Loop Overview

The PPO training process follows an iterative approach where the agent repeatedly collects experience, computes advantages, and updates its policy. The main loop continues until reaching a specified total number of timesteps.

```mermaid
flowchart TD
    A["Initialize PPO"] --> B["Main Training Loop"]
    B --> C["Rollout: Collect Experience"]
    C --> D["Calculate Advantages"]
    D --> E["Multiple Policy Updates"]
    E --> F["Log Progress"]
    F --> G{"Save Model?"}
    G -->|"Yes"| H["Save Actor & Critic Networks"]
    G -->|"No"| I{"Done?"}
    H --> I
    I -->|"No"| B
    I -->|"Yes"| J["End Training"]
```

Title: PPO Training Loop Overview

Sources: [ppo.py:67-149]()

The training loop is implemented in the `learn()` method of the PPO class. Each iteration of this loop represents one complete cycle of data collection and policy improvement. The process terminates when the total number of simulation timesteps meets or exceeds the specified `total_timesteps` parameter.

## Rollout Phase: Data Collection

The rollout phase is where the agent interacts with the environment to collect experience data. This is a critical component of PPO as an on-policy algorithm, requiring fresh experience for each policy update.

```mermaid
flowchart TD
    A["Start Rollout"] --> B["Initialize Batch Data Arrays"]
    B --> C["Reset Environment"]
    C --> D["Episode Loop"]
    D --> E["Get Action from Current Policy"]
    E --> F["Take Action in Environment"]
    F --> G["Store Experience Data"]
    G --> H{"Episode Done?"}
    H -->|"Yes"| I["Record Episode Stats"]
    H -->|"No"| D
    I --> J{"Enough Timesteps?"}
    J -->|"No"| C
    J -->|"Yes"| K["Process Batch Data"]
    K --> L["Compute Rewards-To-Go"]
    L --> M["End Rollout"]
```

Title: Rollout Process for Experience Collection

Sources: [ppo.py:151-231]()

During rollout, the following data structures are populated:
- `batch_obs`: Observations from the environment
- `batch_acts`: Actions taken by the agent
- `batch_log_probs`: Log probabilities of those actions
- `batch_rews`: Rewards received from the environment
- `batch_lens`: Lengths of each episode

The rollout continues until the batch collects at least `timesteps_per_batch` timesteps (specified as a hyperparameter).

### Action Selection

During rollout, actions are selected using the current policy network (actor):

```mermaid
flowchart LR
    A["Observation"] --> B["Actor Network"]
    B --> C["Mean Action"]
    C --> D["Distribution"]
    D --> E["Sample Action"]
    E --> F["Log Probability"]
    G["Covariance Matrix"] --> D
    A --> H["Environment Step"]
    E --> H
```

Title: Action Selection Process

Sources: [ppo.py:259-290]()

The agent samples actions from a multivariate normal distribution where:
- The mean is determined by the actor network
- The covariance matrix is defined at initialization (diagonal with 0.5 on all entries)

## Rewards-To-Go Calculation

After collecting batch data, the algorithm computes "rewards-to-go" (RTG) - the sum of discounted future rewards for each timestep:

```mermaid
flowchart LR
    A["Batch Rewards"] --> B["Iterate Episodes"]
    B --> C["Iterate Timesteps\n(Backwards)"]
    C --> D["Compute Discounted Reward"]
    D --> E["Prepend to batch_rtgs"]
    E --> F["Return Rewards-To-Go Tensor"]
```

Title: Rewards-To-Go Computation

Sources: [ppo.py:233-261]()

The rewards-to-go are calculated by:
1. Working backwards through each episode
2. Computing discounted rewards: `R_t = r_t + gamma * R_{t+1}`
3. Storing these values as the expected return from each timestep

## Advantage Calculation

Advantages measure how much better an action was compared to the critic's value estimate:

```mermaid
flowchart TD
    A["Batch Observations"] --> C["Critic Network"]
    C --> D["Value Predictions (V)"]
    B["Rewards-To-Go (RTG)"] --> E["Calculate Advantage"]
    D --> E
    E --> F["A_k = RTG - V"]
    F --> G["Normalize Advantages"]
```

Title: Advantage Calculation Process

Sources: [ppo.py:96-103]()

The code computes advantages as `A_k = batch_rtgs - V.detach()` and then normalizes them to reduce variance:
```
A_k = (A_k - A_k.mean()) / (A_k.std() + 1e-10)
```

This normalization step, while not in the original PPO paper, helps stabilize training by reducing the variance of the advantage estimates.

## Network Updates

The policy update phase is where learning happens. The PPO algorithm performs multiple updates to the actor and critic networks using the collected batch data:

```mermaid
flowchart TD
    A["Start Updates"] --> B["For n_updates_per_iteration"]
    B --> C["Re-evaluate Values and Log Probs"]
    C --> D["Calculate Policy Ratios"]
    D --> E["Compute Surrogate Objectives"]
    E --> F["Calculate Actor Loss"]
    F --> G["Calculate Critic Loss"]
    G --> H["Update Actor Network"]
    H --> I["Update Critic Network"]
    I --> J["Log Losses"]
    J --> K{"More Updates?"}
    K -->|"Yes"| B
    K -->|"No"| L["End Updates"]
```

Title: Network Update Process

Sources: [ppo.py:106-141]()

### Loss Calculation

PPO uses two key loss functions:

1. **Actor Loss**: Based on the clipped surrogate objective
   ```
   surr1 = ratios * A_k
   surr2 = torch.clamp(ratios, 1 - self.clip, 1 + self.clip) * A_k
   actor_loss = (-torch.min(surr1, surr2)).mean()
   ```

2. **Critic Loss**: Mean squared error between value predictions and rewards-to-go
   ```
   critic_loss = nn.MSELoss()(V, batch_rtgs)
   ```

The clipped surrogate objective is central to PPO as it prevents too large policy updates, maintaining stability.

Sources: [ppo.py:119-128]()

### Network Optimization

Both networks are updated using their respective loss functions:

| Network | Optimizer | Loss Function |
|---------|-----------|---------------|
| Actor   | Adam      | Clipped surrogate objective |
| Critic  | Adam      | Mean squared error |

Each optimizer performs backpropagation and gradient descent to update the network parameters:

```
# Actor update
self.actor_optim.zero_grad()
actor_loss.backward(retain_graph=True)
self.actor_optim.step()

# Critic update
self.critic_optim.zero_grad()
critic_loss.backward()
self.critic_optim.step()
```

Sources: [ppo.py:130-138]()

## Progress Tracking and Model Saving

The implementation includes functionality to track training progress and save model checkpoints:

```mermaid
flowchart LR
    A["Training Iteration"] --> B["Update Logger"]
    B --> C["Log Summary"]
    C --> D{"Save Frequency\nReached?"}
    D -->|"Yes"| E["Save Actor Model"]
    D -->|"Yes"| F["Save Critic Model"]
```

Title: Logging and Model Saving Process

Sources: [ppo.py:142-149](), [ppo.py:359-402]()

### Logger Structure

The logger tracks various metrics throughout training:

| Metric         | Description                                      |
|----------------|--------------------------------------------------|
| t_so_far       | Total timesteps simulated so far                 |
| i_so_far       | Total iterations completed                       |
| batch_lens     | Episode lengths in current batch                 |
| batch_rews     | Episode rewards in current batch                 |
| actor_losses   | Actor network losses in current iteration        |

After each iteration, the `_log_summary()` method calculates and displays:
- Average episode length
- Average episode return
- Average actor loss
- Total timesteps
- Time taken for the iteration

Sources: [ppo.py:58-65](), [ppo.py:359-396]()

### Model Saving

The implementation periodically saves the actor and critic networks based on the `save_freq` hyperparameter:

```
if i_so_far % self.save_freq == 0:
    torch.save(self.actor.state_dict(), './ppo_actor.pth')
    torch.save(self.critic.state_dict(), './ppo_critic.pth')
```

These saved models can be loaded later for continued training or evaluation.

Sources: [ppo.py:147-149]()

## Hyperparameters Affecting Training

Several hyperparameters significantly influence the training process:

| Hyperparameter            | Default | Description                                       |
|---------------------------|---------|---------------------------------------------------|
| timesteps_per_batch       | 4800    | Number of timesteps to collect per batch          |
| max_timesteps_per_episode | 1600    | Maximum timesteps allowed in a single episode     |
| n_updates_per_iteration   | 5       | Number of policy updates per batch                |
| lr                        | 0.005   | Learning rate for both actor and critic           |
| gamma                     | 0.95    | Discount factor for rewards-to-go calculation     |
| clip                      | 0.2     | PPO clipping parameter                            |

These parameters can be customized when creating a PPO instance through the `hyperparameters` dictionary in `main.py`.

Sources: [ppo.py:321-357](), [main.py:97-106]()

## Integration with Main Training Flow

The training process is initiated from `main.py`, which creates the PPO model and starts the training:

```mermaid
flowchart TD
    A["main.py"] --> B["Parse Arguments"]
    B --> C["Create Environment"]
    C --> D["Initialize PPO Model"]
    D --> E["Load Existing Models\n(if specified)"]
    E --> F["Call model.learn()"]
    F --> G["Training Loop in ppo.py"]
```

Title: Training Process Initialization

Sources: [main.py:15-48]()

When training from scratch, `main.py` creates a new PPO instance with specified hyperparameters and calls its `learn()` method to begin training. If continuing training from existing models, it first loads the actor and critic states before starting the training loop.

---

# Page: Policy Evaluation

# Policy Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval_policy.py](eval_policy.py)

</details>



## Purpose and Scope

This document explains how trained policies are evaluated in the PPO for Beginners repository. Policy evaluation is the process of testing a trained reinforcement learning agent in its environment to assess its performance without further training. This page focuses specifically on the implementation of the evaluation system that allows users to test their trained PPO policies.

For information about the training process itself, see [Training Process](#2.3).

## Overview of Policy Evaluation

In reinforcement learning, policy evaluation serves as a crucial step to measure how well a trained policy performs in its target environment. The PPO for Beginners repository implements a standalone evaluation module that:

1. Loads a trained policy (actor) model
2. Runs the policy in the environment for multiple episodes
3. Collects and displays performance metrics such as episode length and return
4. Operates independently from the training process

```mermaid
flowchart TD
    A["Training Process"] -->|"Produces"| B["Trained Policy (Actor Model)"]
    B -->|"Input to"| C["Policy Evaluation"]
    C -->|"Uses"| D["Environment"]
    D -->|"Provides"| E["Observations"]
    E -->|"Fed to"| B
    B -->|"Produces"| F["Actions"]
    F -->|"Applied to"| D
    C -->|"Generates"| G["Performance Metrics"]
```

Sources: [eval_policy.py:82-103]()

## Evaluation Implementation

The policy evaluation system is completely independent of the training algorithm. This separation allows users to test trained policies without requiring the training code, demonstrating how trained policies exist as standalone components.

The implementation is contained in `eval_policy.py` and consists of three main functions:

| Function | Purpose |
|----------|---------|
| `eval_policy()` | Main evaluation function that coordinates the process |
| `rollout()` | Generator that simulates episodes and yields results |
| `_log_summary()` | Helper function to display episode statistics |

```mermaid
classDiagram
    class eval_policy {
        +eval_policy(policy, env, render=False)
    }
    
    class rollout {
        +rollout(policy, env, render)
        yield ep_len, ep_ret
    }
    
    class _log_summary {
        +_log_summary(ep_len, ep_ret, ep_num)
    }
    
    eval_policy --> rollout : calls
    eval_policy --> _log_summary : calls for each episode
```

Sources: [eval_policy.py:1-103]()

## Evaluation Process in Detail

The evaluation process follows a straightforward workflow:

```mermaid
sequenceDiagram
    participant M as "Main Script"
    participant E as "eval_policy()"
    participant R as "rollout()"
    participant Env as "Environment"
    participant P as "Policy"
    participant L as "_log_summary()"
    
    M->>E: Call with trained policy
    activate E
    E->>R: Initialize generator
    activate R
    loop For each episode
        R->>Env: Reset environment
        Env-->>R: Initial observation
        loop Until episode ends
            R->>P: Determine action
            P-->>R: Return action
            R->>Env: Execute action
            Env-->>R: New observation, reward, done
            R->>R: Accumulate reward
        end
        R-->>E: Yield episode length and return
        E->>L: Log episode summary
        L-->>E: Print statistics
    end
    deactivate R
    deactivate E
```

Sources: [eval_policy.py:31-103]()

### The Rollout Generator

The core of the evaluation process is the `rollout()` function, which is implemented as a Python generator. This design choice allows for an indefinite evaluation process that can be stopped at any time by the user.

For each episode, the rollout function:

1. Resets the environment to get an initial observation
2. Runs the trained policy until the episode terminates
3. Tracks the episode length and accumulated reward
4. Yields these metrics back to the caller

```mermaid
flowchart TD
    A["rollout() starts"] --> B["Reset environment"]
    B --> C["Get initial observation"]
    C --> D["Initialize episode metrics"]
    D --> E{"Is episode done?"}
    E -->|"No"| F["Query action from policy"]
    F --> G["Execute action in environment"]
    G --> H["Update observation and reward"]
    H --> E
    E -->|"Yes"| I["Yield episode length and return"]
    I --> J["Begin next episode"]
    J --> B
```

Sources: [eval_policy.py:31-82]()

### Action Determination

During evaluation, the trained policy is used deterministically, meaning the most likely action is chosen without exploration noise. This is implemented in line 71 of `eval_policy.py`:

```python
action = policy(obs).detach().numpy()
```

The policy network takes the current observation as input and outputs an action (or action distribution parameters). The `.detach().numpy()` operations convert the PyTorch tensor to a NumPy array that can be used by the environment.

Sources: [eval_policy.py:71-71]()

## Running Policy Evaluation

The evaluation process is triggered using the main script with the `test` mode flag and specifying the path to a trained actor model:

```bash
python main.py --mode test --actor_model ppo_actor.pth
```

This command:
1. Loads the specified actor model
2. Creates the environment
3. Calls `eval_policy.eval_policy()` to begin the evaluation process

The evaluation will continue indefinitely until manually terminated by the user (typically with Ctrl+C).

Sources: [README.md:34-37]()

### Rendering Options

By default, environment rendering is disabled during evaluation to increase performance. However, rendering can be enabled by modifying the call to `eval_policy()` in `main.py` or by adding a command-line argument to set the `render` parameter to `True`.

## Interpreting Evaluation Results

The evaluation outputs two key metrics for each episode:

| Metric | Description |
|--------|-------------|
| Episode Length | The number of timesteps the episode lasted |
| Episode Return | The total accumulated reward during the episode |

```
-------------------- Episode #0 --------------------
Episodic Length: 1000
Episodic Return: 2468.21
------------------------------------------------------
```

Higher returns generally indicate better policy performance. For environments with fixed-length episodes (like many continuous control tasks), the episode length will remain constant. For environments where episodes can terminate early (like some survival tasks), longer episode lengths typically indicate better performance.

These metrics can be tracked across multiple episodes to assess the consistency and overall performance of the trained policy.

Sources: [eval_policy.py:9-29]()

## Connection to Training Process

While the evaluation module exists independently, it closely relates to the training process. The primary connections are:

1. The trained actor model saved during training becomes the input policy for evaluation
2. Both use the same environment interface
3. The evaluation metrics mirror those collected during training

This separation of concerns allows for a clean modular design where training and evaluation can be performed independently.

```mermaid
flowchart LR
    subgraph "Training"
        A["PPO Algorithm"] -->|"Improves"| B["Actor Network"]
        A -->|"Saves"| C["ppo_actor.pth"]
    end
    
    subgraph "Evaluation"
        D["eval_policy.py"] -->|"Uses"| E["Loaded Actor Model"]
        F["main.py (test mode)"] -->|"Loads"| E
        F -->|"Calls"| D
    end
    
    C -->|"Loaded as"| E
```

Sources: [README.md:47-56](), [eval_policy.py:1-7]()

## Summary

The policy evaluation system in PPO for Beginners provides a clean, independent mechanism for testing trained policies. Its generator-based design allows for indefinite evaluation while collecting key performance metrics. The separation between training and evaluation code demonstrates the modularity of reinforcement learning systems where trained policies can operate as standalone components once training is complete.

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [graph_code/ppo_for_beginners/ppo.py](graph_code/ppo_for_beginners/ppo.py)
- [main.py](main.py)
- [ppo.py](ppo.py)

</details>



## Purpose and Scope

This guide provides comprehensive instructions on how to use the PPO for Beginners implementation to train and test reinforcement learning agents. It covers the practical aspects of setting up, training, and evaluating models using this PPO implementation. For detailed information about the PPO algorithm implementation itself, see [PPO Algorithm Implementation](#2), and for tools to analyze agent performance, see [Performance Analysis Tools](#4).

## Getting Started

### Installation

To set up the environment and install all necessary dependencies:

```bash
# Create and activate a Python virtual environment
python -m venv venv
source venv/bin/activate  # On Windows, use: venv\Scripts\activate

# Install required dependencies
pip install -r requirements.txt
```

Sources: [README.md:22-27]()

### System Architecture Overview

The following diagram shows the main components involved in training and testing PPO models:

```mermaid
flowchart TB
    User(["User"])
    User -->|"python main.py [args]"| Main["main.py"]
    
    subgraph "Configuration"
        Args["arguments.py"]
        HParams["Hyperparameters"]
    end
    
    subgraph "Core Components"
        PPO["ppo.py (PPO Class)"]
        Network["network.py (FeedForwardNN)"]
        Eval["eval_policy.py"]
    end
    
    subgraph "Environment"
        Gym["Gymnasium Environment"]
    end
    
    Main --> Args
    Main --> HParams
    Main -->|"train()"| PPO
    Main -->|"test()"| Eval
    
    PPO --> Network
    PPO <-->|"interact"| Gym
    Eval <-->|"evaluate"| Gym
    
    PPO -->|"save models"| Models["Model Files\n(ppo_actor.pth\nppo_critic.pth)"]
    Eval -->|"load model"| Models
```

Sources: [main.py:15-117](), [ppo.py:17-67]()

## Basic Usage

### Training a New Model

To train a model from scratch:

```bash
python main.py
```

This will start training with default parameters on the Pendulum-v1 environment and save models periodically.

Sources: [README.md:29-32](), [main.py:84-117]()

### Testing a Trained Model

To evaluate a previously trained model:

```bash
python main.py --mode test --actor_model ppo_actor.pth
```

This loads the specified actor model and runs it in the environment with rendering enabled.

Sources: [README.md:34-37](), [main.py:50-82]()

### Continuing Training from Existing Models

To continue training from previously saved models:

```bash
python main.py --actor_model ppo_actor.pth --critic_model ppo_critic.pth
```

This initializes the PPO with the provided actor and critic networks and continues training from there.

Sources: [README.md:39-42](), [main.py:15-48]()

## Command Line Interface

The application accepts several command line arguments through `arguments.py`:

```mermaid
flowchart LR
    CLI["Command Line\nArguments"]
    
    subgraph "arguments.py"
        Parser["ArgumentParser"]
        Args["args"]
    end
    
    CLI -->|"parses"| Parser
    Parser -->|"returns"| Args
    
    Args --> Mode["mode\n(train/test)"]
    Args --> ActorModel["actor_model\n(path to .pth file)"]
    Args --> CriticModel["critic_model\n(path to .pth file)"]
    
    Mode -->|"determines"| Behavior["Training or Testing"]
    ActorModel -->|"used for"| Loading["Loading actor network"]
    CriticModel -->|"used for"| LoadingCritic["Loading critic network"]
```

The command line arguments include:

| Argument | Default | Description |
|----------|---------|-------------|
| `--mode` | `train` | Mode to run the program in (`train` or `test`) |
| `--actor_model` | `''` | Path to the actor model file (.pth) |
| `--critic_model` | `''` | Path to the critic model file (.pth) |

Sources: [main.py:119-121](), [README.md:34-42]()

## Configuration Options

### Hyperparameters

The PPO implementation uses several hyperparameters that can be configured to optimize performance for different environments. The default hyperparameters are defined in the PPO class initialization, and can be overridden in the `main.py` file.

Key hyperparameters include:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `timesteps_per_batch` | 4800 | Number of timesteps collected per batch |
| `max_timesteps_per_episode` | 1600 | Maximum timesteps per episode |
| `n_updates_per_iteration` | 5 | Update iterations for each batch |
| `lr` | 0.005 | Learning rate for optimizer |
| `gamma` | 0.95 | Discount factor for rewards |
| `clip` | 0.2 | Clip parameter for PPO objective |
| `render` | True | Whether to render the environment |
| `render_every_i` | 10 | Render every nth iteration |
| `save_freq` | 10 | Save model every n iterations |

Example of setting hyperparameters in `main.py`:

```python
hyperparameters = {
    'timesteps_per_batch': 2048, 
    'max_timesteps_per_episode': 200, 
    'gamma': 0.99, 
    'n_updates_per_iteration': 10,
    'lr': 3e-4, 
    'clip': 0.2,
    'render': True,
    'render_every_i': 10
}
```

Sources: [main.py:94-106](), [ppo.py:320-357]()

### Configuring Environments

The repository is set up to work with Gymnasium environments that have continuous observation and action spaces. The environment is initialized in `main.py`:

```python
env = gym.make('Pendulum-v1', render_mode='human' if args.mode == 'test' else 'rgb_array')
```

To use a different environment, modify this line with your desired environment name. Make sure the environment has compatible observation and action spaces:

```mermaid
flowchart TD
    Main["main.py"] -->|"creates"| Environment["gym.make(env_name)"]
    Environment -->|"must have"| BoxObs["gymnasium.spaces.Box\nObservation Space"]
    Environment -->|"must have"| BoxAct["gymnasium.spaces.Box\nAction Space"]
    
    PPO["PPO Class"] -->|"validates"| Compatibility["Environment Compatibility\nassert(type(env.observation_space) == gym.spaces.Box)\nassert(type(env.action_space) == gym.spaces.Box)"]
```

Sources: [main.py:108-111](), [ppo.py:33-35]()

## Training Process Workflow

The training process follows this workflow:

```mermaid
sequenceDiagram
    participant User
    participant Main as main.py
    participant PPO as ppo.py
    participant Env as Environment
    
    User->>Main: python main.py
    Main->>PPO: Create PPO model
    Main->>PPO: model.learn(total_timesteps)
    
    loop Until total_timesteps
        PPO->>PPO: rollout()
        
        loop Until batch is filled
            PPO->>Env: reset()
            Env->>PPO: initial observation
            
            loop Episode steps
                PPO->>PPO: get_action(obs)
                PPO->>Env: env.step(action)
                Env->>PPO: obs, reward, done, info
                PPO->>PPO: Store transition
                alt if done
                    PPO->>PPO: Break episode
                end
            end
        end
        
        PPO->>PPO: compute_rtgs(batch_rews)
        PPO->>PPO: Calculate advantages
        
        loop n_updates_per_iteration
            PPO->>PPO: Evaluate current policy
            PPO->>PPO: Update actor and critic networks
        end
        
        PPO->>PPO: _log_summary()
        
        alt if i_so_far % save_freq == 0
            PPO->>PPO: Save actor and critic models
        end
    end
    
    Main->>User: Training complete
```

Sources: [ppo.py:67-150](), [ppo.py:151-231]()

## Model Evaluation

When testing a trained model, the following process is used:

```mermaid
flowchart TD
    Start["Start Testing"] --> LoadModel["Load Actor Model"]
    LoadModel --> CreatePolicy["Create FeedForwardNN Policy"]
    CreatePolicy --> EvalPolicy["Run eval_policy()"]
    
    subgraph "eval_policy.py"
        EvalPolicy --> ResetEnv["Reset Environment"]
        ResetEnv --> Loop["For each episode"]
        Loop --> GetAction["Get deterministic action\nfrom policy"]
        GetAction --> StepEnv["Step environment"]
        StepEnv --> RenderEnv["Render environment"]
        RenderEnv --> CheckDone{"Done?"}
        CheckDone -->|"No"| GetAction
        CheckDone -->|"Yes"| NextEpisode{"More episodes?"}
        NextEpisode -->|"Yes"| ResetEnv
        NextEpisode -->|"No"| End["End Evaluation"]
    end
```

Sources: [main.py:50-82](), [README.md:34-37]()

## Saving and Loading Models

Models are automatically saved during training according to the `save_freq` parameter:

```python
if i_so_far % self.save_freq == 0:
    torch.save(self.actor.state_dict(), './ppo_actor.pth')
    torch.save(self.critic.state_dict(), './ppo_critic.pth')
```

To load these models for testing or continued training, use the `--actor_model` and `--critic_model` command line arguments.

Sources: [ppo.py:146-149](), [main.py:33-38]()

## Common Usage Examples

Here are some common usage examples:

### Basic Training for 200M Timesteps

```bash
python main.py
```

### Training with Custom Hyperparameters

Modify the hyperparameters dictionary in `main.py` to customize training parameters:

```python
hyperparameters = {
    'timesteps_per_batch': 4096,      # Double the default batch size
    'max_timesteps_per_episode': 400, # Longer episodes
    'gamma': 0.99,                    # Higher discount factor
    'lr': 1e-4,                       # Lower learning rate
    'clip': 0.1,                      # Tighter clipping
    'seed': 42                        # Set seed for reproducibility
}
```

### Testing with Rendering

```bash
python main.py --mode test --actor_model ppo_actor.pth
```

This loads the saved actor model and runs it in the environment with full rendering enabled.

Sources: [main.py:94-106](), [README.md:29-37]()

## Limitations and Compatible Environments

This PPO implementation only works with environments that have:
1. Continuous observation spaces (`gym.spaces.Box`)
2. Continuous action spaces (`gym.spaces.Box`)

For a list of compatible environments, see the [Gymnasium documentation](https://gymnasium.farama.org/environments/classic_control/). Popular environments that work with this implementation include:

- Pendulum-v1
- MountainCarContinuous-v0
- LunarLanderContinuous-v2
- BipedalWalker-v3
- Various MuJoCo environments (HalfCheetah-v4, Hopper-v4, etc.)

Sources: [README.md:63-66](), [ppo.py:33-35]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [arguments.py](arguments.py)
- [network.py](network.py)
- [requirements.txt](requirements.txt)

</details>



This document describes the command-line interface (CLI) for the PPO for Beginners repository. The CLI allows users to configure basic training and testing options through command-line arguments. For detailed information about the training process itself, see [Training a Model](#3.2), and for testing procedures, see [Testing a Model](#3.3).

## Overview

The command-line interface for PPO for Beginners is intentionally minimal, providing only essential arguments to control:
- Whether to train or test a model
- Which pre-trained models to load (if any)

Most hyperparameters and environment configurations are set directly in the source code rather than through command-line arguments, which keeps commands concise and simple.

```mermaid
flowchart LR
    A["User Command"] --> B["arguments.py"]
    B --> C["Parsed Arguments"]
    C --> D["main.py"]
    D --> E{{"Mode?"}}
    E -->|"train"| F["Train Model"]
    E -->|"test"| G["Test Model"]
```

Sources: [arguments.py:1-27](), [README.md:21-42]()

## Available Arguments

The CLI offers three primary arguments:

| Argument | Description | Default | Possible Values |
|----------|-------------|---------|----------------|
| `--mode` | Determines whether to train or test a model | `train` | `train`, `test` |
| `--actor_model` | Path to a saved actor model file | `''` (empty) | Any valid path to a `.pth` file |
| `--critic_model` | Path to a saved critic model file | `''` (empty) | Any valid path to a `.pth` file |

These arguments are defined and processed in the `get_args()` function:

```mermaid
classDiagram
    class arguments.py {
        +get_args()
    }
    class ArgumentParser {
        +add_argument()
        +parse_args()
    }
    class ParsedArgs {
        +mode: str
        +actor_model: str
        +critic_model: str
    }
    
    arguments.py --> ArgumentParser: creates
    ArgumentParser --> ParsedArgs: produces
```

Sources: [arguments.py:8-27]()

## Usage Examples

### Training a New Model

To train a model from scratch:

```
python main.py
```

This command uses the default `mode` argument value (`train`) and no pre-existing models.

### Testing a Trained Model

To evaluate a trained actor model:

```
python main.py --mode test --actor_model ppo_actor.pth
```

This command switches to test mode and loads the specified actor model file.

### Continuing Training from Existing Models

To continue training using previously saved models:

```
python main.py --actor_model ppo_actor.pth --critic_model ppo_critic.pth
```

This command loads both actor and critic models and continues training from where they left off.

Sources: [README.md:29-42]()

## Argument Processing Flow

The following diagram illustrates how command-line arguments are processed within the system:

```mermaid
sequenceDiagram
    participant User
    participant Main as "main.py"
    participant Args as "arguments.py"
    participant PPO as "ppo.py"
    participant Eval as "eval_policy.py"
    
    User->>Main: python main.py [arguments]
    Main->>Args: get_args()
    Args->>Main: return parsed arguments
    
    alt mode == "train"
        Main->>PPO: Initialize PPO
        
        alt actor_model and critic_model provided
            Main->>PPO: Load actor and critic models
        end
        
        Main->>PPO: learn()
    else mode == "test"
        Main->>Eval: Initialize evaluation
        Main->>Eval: Load actor model
        Main->>Eval: Evaluate policy
    end
```

Sources: [arguments.py:8-27](), [README.md:47-56]()

## Command Line Integration with System Components

The following diagram shows how the CLI arguments integrate with the main system components:

```mermaid
graph TD
    A["Command Line Arguments"] --> B["arguments.py::get_args()"]
    B --> C["Parsed Arguments"]
    
    C --> D["main.py"]
    D --> E["Environment"]
    D --> F["PPO Model"]
    
    G["--mode"] --> C
    H["--actor_model"] --> C
    I["--critic_model"] --> C
    
    F --> J["network.py"]
    
    C -->|"mode=test"| K["eval_policy.py"]
```

Sources: [README.md:47-56](), [arguments.py:1-27]()

## Hyperparameter Configuration

It's important to note that, as mentioned in the README, most hyperparameters for the PPO algorithm are not exposed as command-line arguments. Instead, they must be modified directly in the source code:

> NOTE: to change hyperparameters, environments, etc. do it in [main.py]; I didn't have them as command line arguments because I don't like how long it makes the command.

For information about tuning these hyperparameters, refer to [Hyperparameter Tuning](#5.2).

Sources: [README.md:44-44]()

## Environment Setup

Before using the command-line interface, you should set up your environment as follows:

```
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

This creates a virtual environment and installs all the required dependencies listed in the requirements.txt file.

Sources: [README.md:22-27](), [requirements.txt:1-28]()

## Summary

The command-line interface for PPO for Beginners is designed to be simple and focused on the most essential functionality:
1. Choosing between training and testing modes
2. Loading pre-trained models when needed

This minimalist approach aligns with the repository's goal of providing a clear and accessible implementation of PPO for educational purposes.

Sources: [README.md:21-44]()

---

# Page: Training a Model

# Training a Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [graph_code/ppo_for_beginners/ppo.py](graph_code/ppo_for_beginners/ppo.py)
- [main.py](main.py)
- [ppo.py](ppo.py)

</details>



This document provides a comprehensive guide on how to train a PPO (Proximal Policy Optimization) agent using the PPO for Beginners implementation. It covers both training a new model from scratch and continuing training from an existing model. For information about testing a trained model, see [Testing a Model](#3.3).

## 1. Training Process Overview

The PPO training process follows these general steps:

1. Initialize the PPO agent with actor and critic networks
2. Collect experience data by running the agent in the environment
3. Compute advantages and rewards-to-go
4. Update the policy using the PPO algorithm
5. Repeat steps 2-4 until convergence or reaching the maximum timesteps
6. Save the trained model for later use

```mermaid
flowchart TD
    A["Initialize PPO Agent"] --> B["Collect Experience (Rollout)"]
    B --> C["Compute Advantages"]
    C --> D["Policy Update Loop"]
    D --> E["Log Training Progress"]
    E --> F{"Save Checkpoint?"}
    F -->|"Yes"| G["Save Actor & Critic Models"]
    F -->|"No"| H{"Max Timesteps Reached?"}
    G --> H
    H -->|"No"| B
    H -->|"Yes"| I["Training Complete"]
```

Sources: [ppo.py:67-149](), [main.py:15-48]()

## 2. Training a New Model from Scratch

### 2.1 Command Line Usage

To train a new model from scratch, use the following command:

```
python main.py
```

By default, this will train a PPO agent on the Pendulum-v1 environment without loading any existing models.

### 2.2 Training Workflow

```mermaid
sequenceDiagram
    participant User
    participant Main as "main.py"
    participant PPO as "PPO Class"
    participant Env as "Gymnasium Environment"
    participant Actor as "Actor Network"
    participant Critic as "Critic Network"
    
    User->>Main: python main.py
    Main->>PPO: Initialize PPO with hyperparameters
    PPO->>Actor: Create actor network
    PPO->>Critic: Create critic network
    PPO->>Env: Interact with environment
    
    loop Until max timesteps reached
        PPO->>Env: Reset environment
        loop Episodes
            PPO->>Actor: Get action for observation
            Actor->>PPO: Return action and log probability
            PPO->>Env: Execute action
            Env->>PPO: Return next observation, reward, done
            Note over PPO: Store trajectory data
        end
        PPO->>PPO: Compute rewards-to-go
        PPO->>Critic: Evaluate states
        PPO->>PPO: Calculate advantages
        loop n_updates_per_iteration
            PPO->>Actor: Update policy
            PPO->>Critic: Update value function
        end
        PPO->>PPO: Log training progress
        alt Every save_freq iterations
            PPO->>PPO: Save model checkpoints
        end
    end
    Main->>User: Training complete
```

Sources: [main.py:15-48](), [ppo.py:67-149](), [ppo.py:151-231]()

## 3. Continuing Training from Existing Models

### 3.1 Command Line Usage

To continue training from existing models, use the following command:

```
python main.py --actor_model ppo_actor.pth --critic_model ppo_critic.pth
```

This will load the specified actor and critic models and continue training from their current state.

### 3.2 Model Loading Process

When continuing training from existing models:
1. The PPO agent is initialized with new networks
2. The saved model weights are loaded into these networks
3. Training continues as normal, but with the network weights already optimized to some degree

```mermaid
flowchart TD
    A["User provides model paths"] --> B["Initialize PPO with new networks"]
    B --> C["Load saved weights into actor network"]
    C --> D["Load saved weights into critic network"]
    D --> E["Continue training process"]
    E --> F["Save updated models"]
```

Sources: [main.py:32-38]()

## 4. Training Parameters and Hyperparameters

The training process is configured through hyperparameters defined in `main.py`. These control various aspects of the PPO algorithm and training process.

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `timesteps_per_batch` | 2048 | Number of timesteps to collect per batch |
| `max_timesteps_per_episode` | 200 | Maximum length of each episode |
| `gamma` | 0.99 | Discount factor for future rewards |
| `n_updates_per_iteration` | 10 | Number of policy updates per batch |
| `lr` | 3e-4 | Learning rate for actor and critic optimizers |
| `clip` | 0.2 | PPO clipping parameter for limiting policy update size |
| `render` | True | Whether to render the environment during training |
| `render_every_i` | 10 | Render every n iterations |

These hyperparameters can be modified in the `hyperparameters` dictionary in [main.py:97-106]().

In addition, the PPO class has its own default hyperparameters that will be used if not overridden:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `timesteps_per_batch` | 4800 | Number of timesteps to run per batch |
| `max_timesteps_per_episode` | 1600 | Max number of timesteps per episode |
| `n_updates_per_iteration` | 5 | Number of times to update actor/critic per iteration |
| `lr` | 0.005 | Learning rate of actor optimizer |
| `gamma` | 0.95 | Discount factor for rewards-to-go calculation |
| `clip` | 0.2 | Clipping parameter for PPO objective |
| `save_freq` | 10 | How often (in iterations) to save model checkpoints |

Sources: [ppo.py:320-356](), [main.py:97-106]()

## 5. Core Training Components

### 5.1 The `learn` Method

The heart of the PPO training process is the `learn` method in the PPO class. This method:

1. Runs for a specified number of total timesteps
2. Collects batches of experience data through the `rollout` method
3. Calculates advantages based on the critic's value estimates
4. Updates the actor and critic networks multiple times per batch
5. Logs training progress and saves models periodically

The main training loop is implemented in [ppo.py:67-149]().

### 5.2 Data Collection and Rollout

The `rollout` method collects experience data by running the policy in the environment:

```mermaid
flowchart TD
    A["Start Rollout"] --> B["Reset Environment"]
    B --> C["Run Episode Loop"]
    C --> D["Get Action from Policy"]
    D --> E["Execute Action in Environment"]
    E --> F["Store observation, action, reward, log_prob"]
    F --> G{"Episode Done?"}
    G -->|"No"| D
    G -->|"Yes"| H{"Enough Timesteps?"}
    H -->|"No"| B
    H -->|"Yes"| I["Compute Rewards-To-Go"]
    I --> J["Return Batch Data"]
```

Sources: [ppo.py:151-231](), [ppo.py:233-261]()

### 5.3 Policy Update Process

After collecting experience data, the PPO algorithm updates the policy through multiple epochs:

```mermaid
flowchart TD
    A["Start Update"] --> B["Calculate Advantages"]
    B --> C["Normalize Advantages"]
    C --> D["Begin Update Loop"]
    D --> E["Re-evaluate Actions with Current Policy"]
    E --> F["Calculate Probability Ratios"]
    F --> G["Compute PPO Surrogate Objectives"]
    G --> H["Calculate Actor Loss"]
    H --> I["Calculate Critic Loss"]
    I --> J["Update Actor Network"]
    J --> K["Update Critic Network"]
    K --> L{"More Updates?"}
    L -->|"Yes"| E
    L -->|"No"| M["End Update"]
```

Sources: [ppo.py:96-141]()

## 6. Monitoring Training Progress

During training, performance metrics are logged after each iteration:

1. Average episode length
2. Average episode return (sum of rewards)
3. Average actor loss
4. Total timesteps so far
5. Time taken for the iteration

These logs help monitor the training progress and determine when the model has converged.

Sample training log output:
```
-------------------- Iteration #10 --------------------
Average Episodic Length: 200.0
Average Episodic Return: -1265.48
Average Loss: 0.01584
Timesteps So Far: 20480
Iteration took: 1.25 secs
------------------------------------------------------
```

Sources: [ppo.py:359-402]()

## 7. Saving and Loading Models

Models are automatically saved during training at regular intervals (controlled by the `save_freq` parameter):

```mermaid
flowchart LR
    A["Training Loop"] --> B{"i_so_far % save_freq == 0?"}
    B -->|"Yes"| C["Save Actor Model"]
    B -->|"No"| E["Continue Training"]
    C --> D["Save Critic Model"]
    D --> E
```

By default, models are saved as:
- `ppo_actor.pth` - The policy network
- `ppo_critic.pth` - The value function network

These files are saved in the current working directory and can be used later for both continued training and evaluation.

Sources: [ppo.py:147-149](), [main.py:32-38]()

## 8. Complete Training Flow Diagram

```mermaid
flowchart TD
    A["main.py"] --> B["Initialize Environment"]
    A --> C["Set Hyperparameters"]
    B --> D["Create PPO Agent"]
    C --> D
    D --> E["Load Existing Models (if specified)"]
    E --> F["Start learn() Method"]
    
    F --> G["Rollout Phase"]
    G --> H["Collect Experience"]
    H --> I["Compute Rewards-To-Go"]
    I --> J["Compute Advantages"]
    
    J --> K["Policy Update Phase"]
    K --> L["Multiple Network Updates"]
    L --> M["Log Performance"]
    M --> N{"Save Checkpoint?"}
    
    N -->|"Yes"| O["Save Models"]
    N -->|"No"| P{"Done?"}
    O --> P
    
    P -->|"No"| G
    P -->|"Yes"| Q["Training Complete"]
```

Sources: [main.py:15-48](), [ppo.py:67-149]()

This comprehensive guide provides all the information needed to successfully train a PPO agent using the PPO for Beginners implementation, whether starting from scratch or continuing from existing models.

---

# Page: Testing a Model

# Testing a Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval_policy.py](eval_policy.py)

</details>



This document explains how to evaluate a trained PPO agent's performance after the training phase has been completed. It covers how to load and test a saved policy model and how to interpret the test results. For information about training a model from scratch, see [Training a Model](#3.2).

## Overview

Once you've trained a reinforcement learning agent using PPO, you'll want to evaluate its performance to verify how well it has learned to solve the target environment. The testing process is completely independent of the training algorithm and uses a separate module (`eval_policy.py`) to ensure clean separation of concerns.

```mermaid
flowchart LR
    A["main.py\n(test mode)"] -->|"loads"| B["Trained\nActor Model"]
    B -->|"used by"| C["eval_policy.py"]
    C -->|"interacts with"| D["Environment"]
    D -->|"provides\nobservations/rewards"| C
    C -->|"outputs"| E["Performance\nMetrics"]
```

Sources: [README.md:34-37](). [eval_policy.py:1-7]()

## How to Test a Model

Testing a trained model is straightforward and can be done with a single command:

```
python main.py --mode test --actor_model ppo_actor.pth
```

This command launches the evaluation process with the following parameters:

| Parameter | Description |
|-----------|-------------|
| `--mode test` | Sets the operation mode to testing rather than training |
| `--actor_model ppo_actor.pth` | Specifies the path to the saved actor model file |

The system will then load the saved policy model and run it through multiple episodes in the environment, displaying performance statistics after each episode.

Sources: [README.md:34-37]()

## Evaluation Process in Detail

The evaluation workflow follows these steps:

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Policy as "Trained Policy"
    participant Evaluator as "eval_policy.py"
    participant Env as "Environment"
    
    Main->>Policy: "Load model from file"
    Main->>Evaluator: "Call eval_policy()"
    
    loop For each episode
        Evaluator->>Env: "Reset environment"
        Env->>Evaluator: "Initial observation"
        
        loop Until episode ends
            Evaluator->>Policy: "Get action(observation)"
            Policy->>Evaluator: "Return action"
            Evaluator->>Env: "Execute action"
            Env->>Evaluator: "New observation, reward, done"
            Evaluator->>Evaluator: "Track episodic return"
        end
        
        Evaluator->>Evaluator: "Calculate episode statistics"
        Evaluator->>Main: "Log episode results"
    end
```

Sources: [eval_policy.py:31-102]()

### Key Components of the Evaluation System

The testing system consists of these primary components:

1. **Policy (Actor Model)**: The trained neural network that maps observations to actions
2. **Environment**: The Gymnasium environment the agent interacts with
3. **Rollout Generator**: A generator function that executes episodes and yields results
4. **Evaluation Loop**: The main loop that runs episodes and logs performance

```mermaid
classDiagram
    class EvaluationSystem {
        +eval_policy(policy, env, render)
    }
    
    class RolloutGenerator {
        +rollout(policy, env, render)
        +yield episode_length, episode_return
    }
    
    class Logger {
        +_log_summary(ep_len, ep_ret, ep_num)
    }
    
    class Policy {
        +forward(observation)
        +return action
    }
    
    class Environment {
        +reset()
        +step(action)
        +render()
    }
    
    EvaluationSystem --> RolloutGenerator : uses
    EvaluationSystem --> Logger : uses
    RolloutGenerator --> Policy : queries
    RolloutGenerator --> Environment : interacts with
```

Sources: [eval_policy.py:9-29](), [eval_policy.py:31-82](), [eval_policy.py:84-103]()

## Understanding the Rollout Function

The heart of the testing mechanism is the `rollout()` function, which is a Python generator that yields the episodic length and return for each completed episode:

1. The environment is reset to get an initial observation
2. The policy is queried to get an action based on the current observation
3. The action is executed in the environment
4. The resulting reward is added to the episodic return
5. Steps 2-4 repeat until the episode terminates
6. The function yields episodic length and return
7. The process repeats for the next episode

Sources: [eval_policy.py:31-82]()

## Interpreting Test Results

After each episode, the system logs performance statistics including:

1. **Episode Number**: The sequential number of the completed episode
2. **Episodic Length**: The number of timesteps the episode lasted
3. **Episodic Return**: The total accumulated reward during the episode

Higher episodic returns generally indicate better performance, though this depends on the specific environment's reward structure. You can compare these metrics against:

- Results from the training phase
- Baseline models or random policies
- Known optimal or human performance (if available)

The evaluation will continue running episodes indefinitely until you manually terminate the process, allowing you to gather performance statistics over many episodes.

Sources: [eval_policy.py:9-29]()

## Rendering the Environment

By default, the environment rendering is turned off during testing to speed up evaluation. If you want to visualize the agent's behavior, you can modify your test command to enable rendering:

```python
# In main.py, when calling eval_policy, set render=True
eval_policy(actor_model, env, render=True)
```

This allows you to visually inspect how the agent behaves in the environment, which can be helpful for understanding its strategy and identifying potential issues.

Sources: [eval_policy.py:66-68]()

## Example Test Output

When testing a model, you'll see output similar to this after each episode:

```
-------------------- Episode #0 --------------------
Episodic Length: 1000.0
Episodic Return: 235.15
------------------------------------------------------

-------------------- Episode #1 --------------------
Episodic Length: 1000.0
Episodic Return: 245.83
------------------------------------------------------
```

The system will continue running episodes and logging results until you manually stop the process (typically with Ctrl+C).

Sources: [eval_policy.py:9-29]()

## Technical Implementation Details

The evaluation system is designed to be completely independent of the training algorithm, allowing you to test your models without any dependency on the training code:

1. The `rollout()` function returns a generator object that yields episode results one at a time
2. Actions are executed deterministically during testing (unlike during training where actions may include exploration noise)
3. The environment interface follows the Gymnasium API with `reset()` and `step()` methods
4. The trained policy is expected to take an observation as input and return an action as output

```mermaid
flowchart TD
    A["eval_policy()"] -->|"calls"| B["rollout()"]
    B -->|"yields"| C["ep_len, ep_ret"]
    A -->|"calls"| D["_log_summary()"]
    
    subgraph "For each timestep"
        E["Get observation"] --> F["Query policy"]
        F --> G["Execute action"]
        G --> H["Calculate reward"]
        H --> I["Check if done"]
        I -->|"No"| E
        I -->|"Yes"| J["Yield results"]
    end
    
    B --> E
```

Sources: [eval_policy.py:31-82](), [eval_policy.py:84-103]()

## Summary

Testing a trained PPO model involves running the model in the target environment and collecting performance metrics over multiple episodes. The testing process is:

1. Load the trained actor model using the main script
2. Run the model through multiple episodes using the evaluation module
3. Analyze the episodic returns to assess performance

This approach allows you to verify the effectiveness of your trained policy in a clean, separated manner from the training process.

Sources: [README.md:34-37](), [eval_policy.py:1-7]()

---

# Page: Performance Analysis Tools

# Performance Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graph_code/README.md](graph_code/README.md)
- [graph_code/generate_data.bash](graph_code/generate_data.bash)
- [graph_code/make_graph.py](graph_code/make_graph.py)
- [graph_code/run.py](graph_code/run.py)

</details>



This document describes the performance analysis tools provided in the PPO for Beginners repository. These tools allow users to generate, collect, and visualize performance data to compare the PPO implementation against other implementations (specifically Stable Baselines PPO2). The primary focus is on evaluating agent performance across multiple environments and random seeds.

> **Warning**: As noted in the documentation, the code in the `graph_code` directory is out of date but is still useful for understanding performance analysis methodologies.

Sources: [graph_code/README.md:1-5]()

## Overview of Performance Analysis Components

The performance analysis system consists of several key components that work together to generate comparative performance data and visualizations.

```mermaid
flowchart TD
    A["generate_data.bash"] -->|"Executes with seeds"| B["run.py"]
    B -->|"Training with custom PPO"| C["PPO for Beginners"]
    B -->|"Training with baseline"| D["Stable Baselines PPO2"]
    C -->|"Writes logs"| E["graph_data directory"]
    D -->|"Writes logs"| E
    E -->|"Provides data to"| F["make_graph.py"]
    F -->|"Generates"| G["Performance Comparison Graphs"]
```

**Performance Analysis System Components**

Sources: [graph_code/README.md:28-33](), [graph_code/generate_data.bash:32-37]()

The tools primarily enable:
1. Running multiple training sessions with different random seeds
2. Collecting performance metrics from both PPO implementations
3. Processing and analyzing the collected data
4. Visualizing performance comparisons with statistical significance

## Data Generation Process

The data generation process uses shell scripting to automate multiple training runs across different environments and random seeds.

### Using generate_data.bash

The `generate_data.bash` script handles the generation of performance data by:
1. Creating random seeds within specified bounds
2. Setting up directory structure for data collection
3. Running both PPO implementations with identical seeds and environments
4. Saving output logs to organized directories

Basic usage:

```
./generate_data.bash <environment name 1> <environment name 2> ...
```

Example:

```
./generate_data.bash Pendulum-v0 BipedalWalker-v3
```

Configuration parameters (can be modified in the script):
- `NUM_SEEDS`: Number of random seeds to test per environment (default: 5)
- `SEED_LOWER_BOUND`: Lower bound of random seeds (default: 0)
- `SEED_UPPER_BOUND`: Upper bound of random seeds (default: 1000)

Sources: [graph_code/README.md:9-26](), [graph_code/generate_data.bash:1-40]()

### Data Generation Workflow

```mermaid
sequenceDiagram
    participant User
    participant GenScript as "generate_data.bash"
    participant RunScript as "run.py"
    participant PFB as "PPO for Beginners"
    participant SB as "Stable Baselines PPO2"
    participant DataDir as "graph_data/{env}/"
    
    User->>GenScript: ./generate_data.bash Pendulum-v0
    GenScript->>GenScript: Generate random seeds
    GenScript->>DataDir: Create directory structure
    GenScript->>DataDir: Save seed list to seeds.txt
    
    loop For each seed
        GenScript->>RunScript: Run with stable_baselines_ppo2
        RunScript->>SB: Train with parameters for environment
        SB->>DataDir: Output logs to stable_baselines/seed_X.txt
        
        GenScript->>RunScript: Run with ppo_for_beginners
        RunScript->>PFB: Train with parameters for environment
        PFB->>DataDir: Output logs to ppo_for_beginners/seed_X.txt
    end
    
    GenScript->>User: Notify completion
```

**Data Generation Sequence**

Sources: [graph_code/generate_data.bash:16-40](), [graph_code/run.py:94-107]()

### Implementation Details

The `run.py` script serves as an intermediary that calls either the Stable Baselines PPO2 or PPO for Beginners implementation based on command-line arguments. It sets appropriate hyperparameters for each environment:

| Environment | Timesteps | PPO for Beginners Parameters | Stable Baselines Parameters |
|-------------|-----------|------------------------------|----------------------------|
| Pendulum-v0 | 1,005,000 | timesteps_per_batch: 2048, gamma: 0.99, lr: 3e-4 | n_steps: 2048, gamma: 0.99, learning_rate: 3e-4 |
| BipedalWalker-v3 | 1,405,000 | timesteps_per_batch: 2048, gamma: 0.99, lr: 2.5e-4 | n_steps: 2048, gamma: 0.99, learning_rate: 2.5e-4 |
| LunarLanderContinuous-v2 | 1,005,000 | timesteps_per_batch: 1024, gamma: 0.999, lr: 2.5e-4 | n_steps: 1024, gamma: 0.999, learning_rate: not specified |
| MountainCarContinuous-v0 | 405,000 | timesteps_per_batch: 256, gamma: 0.99, lr: 5e-3 | n_steps: 256, gamma: 0.99, learning_rate: not specified |

Sources: [graph_code/run.py:10-92]()

## Data Organization

The generated data is organized in a hierarchical directory structure to facilitate easy analysis and comparison.

```mermaid
graph TD
    A["graph_data/"] -->|"Environment 1"| B["Pendulum-v0/"]
    A -->|"Environment 2"| C["BipedalWalker-v3/"]
    A -->|"Environment N"| D["..."]
    
    B --> B1["seeds.txt"]
    B --> B2["stable_baselines/"]
    B --> B3["ppo_for_beginners/"]
    
    B2 --> B21["seed_1.txt"]
    B2 --> B22["seed_2.txt"]
    B2 --> B23["..."]
    
    B3 --> B31["seed_1.txt"]
    B3 --> B32["seed_2.txt"]
    B3 --> B33["..."]
```

**Data Organization Structure**

Each environment directory contains:
- `seeds.txt`: A list of all random seeds used for training
- `stable_baselines/`: Directory containing output logs from Stable Baselines PPO2
- `ppo_for_beginners/`: Directory containing output logs from PPO for Beginners

Each log file (e.g., `seed_1.txt`) contains the training output for a specific seed, including timesteps and episodic rewards.

Sources: [graph_code/README.md:34-38](), [graph_code/generate_data.bash:16-25]()

## Data Visualization

The visualization component (`make_graph.py`) processes the generated data and creates comparative performance graphs.

### Using make_graph.py

After generating data with `generate_data.bash`, you can create visualizations with:

```
python make_graph.py
```

This script will:
1. Locate and read all data files in the `graph_data` directory
2. Extract performance metrics (timesteps and average episodic returns)
3. Calculate statistical measures (means, upper and lower bounds)
4. Generate plots comparing PPO for Beginners vs. Stable Baselines PPO2

Sources: [graph_code/README.md:14-17](), [graph_code/make_graph.py:341-355]()

### Visualization Process

```mermaid
flowchart TD
    A["make_graph.py"] -->|"1. Find data files"| B["get_file_locations()"]
    B -->|"Return file paths"| C["extract_data()"]
    
    C -->|"2a. Process PPO data"| D["extract_ppo_for_beginners_data()"]
    C -->|"2b. Process SB data"| E["extract_stable_baselines_data()"]
    
    D -->|"Timesteps/rewards"| F["clip_data()"]
    E -->|"Timesteps/rewards"| F
    
    F -->|"3a. Calculate statistics"| G["calculate_means()"]
    F -->|"3b. Calculate statistics"| H["calculate_lower_bounds()"]
    F -->|"3c. Calculate statistics"| I["calculate_upper_bounds()"]
    
    G -->|"Statistical data"| J["graph_data()"]
    H -->|"Statistical data"| J
    I -->|"Statistical data"| J
    
    J -->|"4. Generate visualization"| K["matplotlib plots"]
```

**Visualization Data Processing**

Sources: [graph_code/make_graph.py:8-339]()

### Generated Visualizations

The visualization system creates plots showing:
- Average episodic return over training timesteps
- Performance comparison between PPO for Beginners and Stable Baselines PPO2
- Statistical variance across multiple seeds (shown as shaded regions)

Each plot includes:
- Blue line: Stable Baselines PPO2 average performance
- Green line: PPO for Beginners average performance
- Shaded regions: Variance across seeds (indicating robustness)
- X-axis: Average total timesteps
- Y-axis: Average episodic return

This allows users to visually assess:
1. Which implementation performs better on average
2. Whether the performance difference is statistically significant
3. How performance evolves during training
4. Consistency across random seeds

Sources: [graph_code/make_graph.py:298-339]()

## Extracting and Processing Data

The data extraction process involves parsing log files to extract relevant performance metrics.

```mermaid
flowchart TD
    A["Training log file"] --> B{"Log source?"}
    
    B -->|"PPO for Beginners"| C["extract_ppo_for_beginners_data()"]
    B -->|"Stable Baselines"| D["extract_stable_baselines_data()"]
    
    C -->|"Parse format:\nTimesteps So Far: X\nAverage Episodic Return: Y"| E["Timesteps/Returns arrays"]
    D -->|"Parse format:\ntotal_timesteps | X\nep_reward_mean | Y"| E
    
    E --> F["Statistical processing"]
    F --> G["clip_data()"]
    G --> H["calculate_means()"]
    G --> I["calculate_lower_bounds()"]
    G --> J["calculate_upper_bounds()"]
```

**Data Extraction and Processing**

The system handles different log formats:
- PPO for Beginners logs (lines containing "Timesteps So Far" and "Average Episodic Return")
- Stable Baselines logs (lines containing "total_timesteps" and "ep_reward_mean")

The extracted data is then:
1. Clipped to ensure consistent lengths across trials
2. Processed to calculate statistical measures (means, bounds)
3. Prepared for visualization

Sources: [graph_code/make_graph.py:63-175]()

## Comparing Implementations

The performance analysis tools are specifically designed to enable direct comparison between:
1. The PPO for Beginners implementation
2. The Stable Baselines PPO2 implementation (as a baseline)

This comparison helps:
- Validate the correctness of the PPO for Beginners implementation
- Understand performance characteristics across different environments
- Identify areas for potential improvement

The system ensures fair comparison by:
- Using identical random seeds for both implementations
- Running on the same environments
- Using comparable hyperparameters
- Showing statistical significance through variance visualization

Sources: [graph_code/README.md:5-7](), [graph_code/run.py:10-92]()

## Summary

The performance analysis tools provide a comprehensive framework for evaluating and comparing PPO implementations:

1. **Data Generation**: Automated through `generate_data.bash`, running multiple training sessions
2. **Data Organization**: Structured hierarchically by environment and implementation
3. **Data Processing**: Extracting metrics and calculating statistics with `make_graph.py`
4. **Visualization**: Creating comparative performance plots with statistical significance

These tools enable both visual assessment and rigorous performance comparison, helping users understand the characteristics and effectiveness of the PPO implementation across different environments.

For information on actually training models, see [Training Process](#2.3).

Sources: [graph_code/README.md:1-41]()

---

# Page: Data Generation

# Data Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graph_code/README.md](graph_code/README.md)
- [graph_code/generate_data.bash](graph_code/generate_data.bash)
- [graph_code/make_graph.py](graph_code/make_graph.py)
- [graph_code/run.py](graph_code/run.py)
- [part4/generate_data.bash](part4/generate_data.bash)

</details>



The Data Generation system in PPO for Beginners enables systematic collection of performance metrics by running both the PPO for Beginners implementation and the Stable Baselines PPO2 implementation across different environments and random seeds. This facilitates meaningful comparisons between the two implementations, allowing users to visualize and analyze performance differences with statistical significance.

For information about visualizing the generated data with graphs and charts, see [Visualization](#4.2).

## System Architecture

The data generation system consists of the following key components:

```mermaid
flowchart TD
    GDB["generate_data.bash"] -->|"Executes with env args"| RP["run.py"]
    RP -->|"--code='ppo_for_beginners'"| PFB["train_ppo_for_beginners()"]
    RP -->|"--code='stable_baselines_ppo2'"| SB["train_stable_baselines()"]
    PFB -->|"Creates & trains"| PFBM["PPO model"]
    SB -->|"Creates & trains"| SBM["PPO2 model"] 
    PFBM -->|"Outputs logs"| PFBL["graph_data/env/ppo_for_beginners/seed_X.txt"]
    SBM -->|"Outputs logs"| SBL["graph_data/env/stable_baselines/seed_X.txt"]
    SEEDS["Random Seeds"] -->|"Stored in"| ST["graph_data/env/seeds.txt"]
    SEEDS -->|"Used by"| RP
    ENV["Environment Parameters"] -->|"Configure"| RP
```

Sources: [graph_code/README.md:28-33](), [graph_code/generate_data.bash:1-40](), [graph_code/run.py:1-120]()

## Data Generation Components

### 1. `generate_data.bash`

This Bash script is the entry point for data generation. It takes environment names as command-line arguments and executes the following workflow:

```mermaid
flowchart TD
    START["Start generate_data.bash"] --> PARAMS["Process Environment Parameters"]
    PARAMS --> SEEDS["Generate Random Seeds"]
    SEEDS --> MKDIRS["Create Directory Structure"]
    MKDIRS --> SAVESEED["Save Seeds to seeds.txt"]
    SAVESEED --> LOOP["For each Environment & Seed"]
    LOOP --> RUNSTABLE["Run Stable Baselines PPO2"]
    RUNSTABLE --> RUNPPO["Run PPO for Beginners"]
    RUNPPO --> CHECKLOOP{"More Seeds?"}
    CHECKLOOP -->|"Yes"| LOOP
    CHECKLOOP -->|"No"| END["End"]
```

Sources: [graph_code/generate_data.bash:6-40]()

Key configuration parameters in `generate_data.bash`:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `NUM_SEEDS` | 5 | Number of random seeds to test per environment |
| `SEED_LOWER_BOUND` | 0 | Lower bound for random seed generation |
| `SEED_UPPER_BOUND` | 1000 | Upper bound for random seed generation |

Sources: [graph_code/generate_data.bash:5-8]()

### 2. `run.py`

The `run.py` script handles the actual training process for both implementations. It accepts command-line arguments to specify:
- Which implementation to run (`--code`)
- Which environment to use (`--env`)
- Which random seed to set (`--seed`)

```mermaid
flowchart TD
    START["Start run.py"] --> PARSE["Parse Arguments:\n--code\n--seed\n--env"]
    PARSE --> CHECK{"Which code?"}
    CHECK -->|"stable_baselines_ppo2"| SB["train_stable_baselines()"]
    CHECK -->|"ppo_for_beginners"| PFB["train_ppo_for_beginners()"]
    SB --> SBHP["Set hyperparameters\nbased on environment"]
    PFB --> PFBHP["Set hyperparameters\nbased on environment"]
    SBHP --> SBENV["Create environment"]
    PFBHP --> PFBENV["Create environment"]
    SBENV --> SBMODEL["Create PPO2 model"]
    PFBENV --> PFBMODEL["Create PPO model"]
    SBMODEL --> SBTRAIN["Train model and\noutput logs"]
    PFBMODEL --> PFBTRAIN["Train model and\noutput logs"]
    SBTRAIN --> END["End"]
    PFBTRAIN --> END
```

Sources: [graph_code/run.py:94-119]()

The script configures environment-specific hyperparameters for both implementations. Here's an example of how hyperparameters vary by environment for PPO for Beginners:

| Environment | Key Hyperparameters | Total Timesteps |
|-------------|----------------|----------------|
| Pendulum-v0 | `timesteps_per_batch`: 2048, `lr`: 3e-4 | 1,005,000 |
| BipedalWalker-v3 | `timesteps_per_batch`: 2048, `lr`: 2.5e-4 | 1,405,000 |
| LunarLanderContinuous-v2 | `timesteps_per_batch`: 1024, `lr`: 2.5e-4 | 1,005,000 |
| MountainCarContinuous-v0 | `timesteps_per_batch`: 256, `lr`: 5e-3 | 405,000 |

Sources: [graph_code/run.py:72-87]()

### 3. Generated Data Structure

The data is organized in a specific directory structure:

```
graph_data/
├── <environment_name>/
│   ├── seeds.txt                         # Records all seeds used
│   ├── stable_baselines/
│   │   ├── seed_<seed1>.txt              # Logs from Stable Baselines PPO2
│   │   ├── seed_<seed2>.txt
│   │   └── ...
│   └── ppo_for_beginners/
│       ├── seed_<seed1>.txt              # Logs from PPO for Beginners
│       ├── seed_<seed2>.txt
│       └── ...
```

Sources: [graph_code/generate_data.bash:19-30](), [graph_code/README.md:35-39]()

### 4. Output Data Format

The training process outputs logs in different formats for each implementation:

#### PPO for Beginners Log Format:
```
Average Episodic Return: <value>
Timesteps So Far: <value>
...
```

#### Stable Baselines PPO2 Log Format:
```
| ep_reward_mean | <value> |
| total_timesteps | <value> |
...
```

These different formats are handled by specific parsing functions in `make_graph.py`:
- `extract_ppo_for_beginners_data()` - [graph_code/make_graph.py:63-89]()
- `extract_stable_baselines_data()` - [graph_code/make_graph.py:91-116]()

## Execution Flow

The complete execution flow of the data generation process is shown below:

```mermaid
sequenceDiagram
    participant User
    participant GDB as generate_data.bash
    participant RP as run.py
    participant PPO as PPO/PPO2 Models
    participant FS as FileSystem
    
    User->>GDB: ./generate_data.bash <env1> <env2>
    GDB->>GDB: Generate random seeds
    GDB->>FS: Create directory structure
    GDB->>FS: Write seeds to seeds.txt
    
    loop For each environment
        loop For each seed
            GDB->>RP: python run.py --code 'stable_baselines_ppo2' --env <env> --seed <seed>
            RP->>PPO: Initialize and train model
            PPO->>RP: Return training logs
            RP->>FS: Write logs to graph_data/<env>/stable_baselines/seed_<seed>.txt
            
            GDB->>RP: python run.py --code 'ppo_for_beginners' --env <env> --seed <seed>
            RP->>PPO: Initialize and train model
            PPO->>RP: Return training logs
            RP->>FS: Write logs to graph_data/<env>/ppo_for_beginners/seed_<seed>.txt
        end
    end
    
    GDB->>User: "Successfully generated all data..."
```

Sources: [graph_code/generate_data.bash:32-40](), [graph_code/run.py:94-107]()

## Usage Guide

To generate data for specific environments:

```bash
# Make the script executable (if needed)
chmod u+x generate_data.bash

# Run data generation for specified environments
./generate_data.bash Pendulum-v0 BipedalWalker-v3
```

This will:
1. Generate 5 random seeds (by default)
2. Run both PPO implementations on each environment with each seed
3. Store the results in the `graph_data` directory

Sources: [graph_code/README.md:9-26]()

## Performance Considerations

The data generation process can be time-consuming:
- Running 5 seeds across 2 environments means 20 total training runs (5 seeds × 2 environments × 2 implementations)
- Each training run can take hours depending on the environment and total timesteps
- For the graphs in the original Medium article, data generation took approximately 10 hours

To avoid this lengthy process, you can use the pre-generated data in the `graph_data` directory, which contains the same data used for the graphs in the Medium article.

Sources: [graph_code/README.md:6-7]()

## Relationship to Visualization System

The data generation system works in conjunction with the visualization system, which creates performance comparison graphs from the generated data:

```mermaid
graph LR
    DG["Data Generation\ngenerate_data.bash, run.py"] -->|"Produces"| DD["Data Directory\ngraph_data"]
    DD -->|"Read by"| VIS["Visualization\nmake_graph.py"]
    VIS -->|"Creates"| GRAPHS["Performance Comparison Graphs"]
```

The visualization system reads the generated data, calculates statistics (mean, upper/lower bounds), and plots the performance of both implementations for visual comparison. For more details on this process, see [Visualization](#4.2).

Sources: [graph_code/README.md:14-17](), [graph_code/make_graph.py:1-355]()

---

# Page: Visualization

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graph_code/README.md](graph_code/README.md)
- [graph_code/generate_data.bash](graph_code/generate_data.bash)
- [graph_code/make_graph.py](graph_code/make_graph.py)
- [graph_code/run.py](graph_code/run.py)

</details>



This document explains the visualization system in the PPO for Beginners repository. It covers how to generate performance data, process it, and create visual comparisons between the custom PPO implementation and Stable Baselines PPO2. For information about data generation itself, see [Data Generation](#4.1).

## Overview

The visualization system allows users to generate comparative performance graphs showing how PPO for Beginners performs against Stable Baselines PPO2 implementation across different environments and random seeds. The system processes training logs and creates plots that display average episodic returns over time with variance indicators.

**Note**: As mentioned in the codebase, the visualization code is more advanced than the main PPO implementation and less focused on readability for beginners.

```mermaid
flowchart TB
    subgraph "Visualization System"
        A["generate_data.bash"] -->|"Generates training data"| B["graph_data/"]
        B -->|"Provides data for"| C["make_graph.py"]
        C -->|"Creates"| D["Performance Graphs"]
    end
```

Sources: [graph_code/README.md:1-8](), [graph_code/make_graph.py:1-3]()

## Data Structure

The visualization system organizes performance data in a hierarchical directory structure. Understanding this structure is essential for working with the visualization tools.

```mermaid
flowchart TD
    A["graph_data/"] -->|"Contains"| B["Environment Folders"]
    B -->|"Contains"| C["seeds.txt"]
    B -->|"Contains"| D["stable_baselines/"]
    B -->|"Contains"| E["ppo_for_beginners/"]
    D -->|"Contains"| F["seed_xxx.txt files"]
    E -->|"Contains"| G["seed_xxx.txt files"]
```

Each environment folder contains:
- `seeds.txt`: Lists all random seeds used for training
- `stable_baselines/`: Directory with performance logs for Stable Baselines PPO2
- `ppo_for_beginners/`: Directory with performance logs for PPO for Beginners

Each seed file contains timestep information and corresponding performance metrics (average episodic return).

Sources: [graph_code/README.md:35-39](), [graph_code/make_graph.py:8-61]()

## Data Generation Process

The data generation process is managed by the `generate_data.bash` script, which automates training runs across multiple environments and seeds.

```mermaid
sequenceDiagram
    participant User
    participant GenerateData as "generate_data.bash"
    participant RunPy as "run.py"
    participant PPOBeginners as "PPO for Beginners"
    participant StableBaselines as "Stable Baselines PPO2"
    participant GraphData as "graph_data/"
    
    User->>GenerateData: "./generate_data.bash Env1 Env2 ..."
    GenerateData->>GenerateData: Generate random seeds
    GenerateData->>GraphData: Create directory structure
    loop For each environment
        loop For each seed
            GenerateData->>RunPy: Train stable_baselines_ppo2
            RunPy->>StableBaselines: Configure & run training
            StableBaselines->>GraphData: Write performance logs
            
            GenerateData->>RunPy: Train ppo_for_beginners
            RunPy->>PPOBeginners: Configure & run training
            PPOBeginners->>GraphData: Write performance logs
        end
    end
    GenerateData->>User: "Successfully generated all data"
```

Key aspects of data generation:
- Configurable number of seeds (default: 5)
- Environment-specific hyperparameters
- Consistent training timesteps between implementations
- Automated logging of performance metrics

Sources: [graph_code/generate_data.bash:1-40](), [graph_code/run.py:1-120](), [graph_code/README.md:28-33]()

## Data Processing Pipeline

The `make_graph.py` script processes the generated data through several steps:

```mermaid
flowchart TB
    A["get_file_locations()"] -->|"Provides file paths"| B["extract_data()"]
    B -->|"For each environment"| C["Extract timesteps & returns"]
    C --> D["Clip data to shortest trial"]
    D --> E["Calculate means"]
    D --> F["Calculate lower bounds"]
    D --> G["Calculate upper bounds"]
    E & F & G -->|"Provide processed data"| H["graph_data()"]
    H -->|"For each environment"| I["Plot performance curves"]
```

The data processing workflow:
1. Locate all data files by environment and implementation
2. Extract timesteps and average episodic returns from log files
3. Normalize data by clipping to the shortest trial length
4. Calculate statistical measures (mean, upper/lower bounds)
5. Prepare data for visualization

Sources: [graph_code/make_graph.py:63-297]()

## Visualization Output

The `make_graph.py` script generates visual comparisons between PPO implementations with the following elements:

| Element | Description |
|---------|-------------|
| Mean curves | Solid lines showing average performance across seeds |
| Variance regions | Shaded areas showing the range between lower and upper bounds |
| X-axis | Average total timesteps so far |
| Y-axis | Average episodic return |
| Title | Environment name and random seeds used |
| Legend | Distinguishes between implementations |

The visualization function plots these elements using matplotlib:

```mermaid
flowchart LR
    A["extract_data()"] -->|"Processed data"| B["graph_data()"]
    B -->|"For each environment"| C["Plot curves"]
    C --> D["Add variance regions"]
    D --> E["Set axes & labels"]
    E --> F["Display graph"]
```

Sources: [graph_code/make_graph.py:298-340]()

## Data Extraction Functions

The visualization system includes specialized functions for extracting data from different log formats:

1. **PPO for Beginners data extraction**:
   - Parses colon-separated log entries
   - Extracts "Average Episodic Return" and "Timesteps So Far"

2. **Stable Baselines data extraction**:
   - Parses pipe-separated log entries
   - Extracts "ep_reward_mean" and "total_timesteps"

This dual extraction system allows for consistent comparison despite different logging formats.

Sources: [graph_code/make_graph.py:63-116]()

## Using the Visualization System

The visualization system is designed for easy use with straightforward commands:

1. **Generate performance data**:
```
./generate_data.bash <environment1> <environment2> ...
```

2. **Create visualization graphs**:
```
python make_graph.py
```

Example workflow for multiple environments:
```
chmod u+x generate_data.bash
./generate_data.bash Pendulum-v0 BipedalWalker-v3
python make_graph.py
```

The generated graphs will be displayed on screen for users to screenshot or save.

Sources: [graph_code/README.md:9-26](), [graph_code/make_graph.py:341-355]()

## Implementation Details

```mermaid
classDiagram
    class make_graph {
        +get_file_locations()
        +extract_ppo_for_beginners_data(env, filename)
        +extract_stable_baselines_data(env, filename)
        +calculate_lower_bounds(x_s, y_s)
        +calculate_upper_bounds(x_s, y_s)
        +calculate_means(x_s, y_s)
        +clip_data(x_s, y_s)
        +extract_data(paths)
        +graph_data(paths)
        +main()
    }
```

Key implementation details:
- The system uses a generator pattern in `extract_data()` to iteratively process environments
- Data is normalized using the `clip_data()` function to handle varying trial lengths
- Statistical measures (mean, bounds) are calculated across all seeds for robust comparison
- Visualization includes both mean performance and variance information

Sources: [graph_code/make_graph.py:8-357]()

## Supported Environments

The visualization system is pre-configured for several Gymnasium environments:

| Environment | Timesteps | Notes |
|-------------|-----------|-------|
| Pendulum-v0 | 1,005,000 | Basic continuous control environment |
| BipedalWalker-v3 | 1,405,000 | More complex locomotion task |
| LunarLanderContinuous-v2 | 1,005,000 | Spacecraft landing task |
| MountainCarContinuous-v0 | 405,000 | Special y-axis limits (-70 to 100) |

Each environment uses carefully matched hyperparameters between implementations to ensure fair comparison.

Sources: [graph_code/run.py:10-92](), [graph_code/make_graph.py:324-325]()

## Limitations and Considerations

- The visualization code is marked as "out of date" in the repository
- The system is optimized for the specific environments listed above
- Data generation can be time-intensive (~10 hours of training)
- Pre-generated data is available in the repository to avoid regeneration

Sources: [graph_code/README.md:3-7]()

---

# Page: Comparing Implementations

# Comparing Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graph_code/generate_data.bash](graph_code/generate_data.bash)
- [graph_code/make_graph.py](graph_code/make_graph.py)
- [graph_code/run.py](graph_code/run.py)
- [part4/ppo_for_beginners/ppo_optimized.py](part4/ppo_for_beginners/ppo_optimized.py)

</details>



## Purpose

This page documents how the PPO for Beginners implementation compares with Stable Baselines PPO2 implementation in terms of performance, design differences, and features. The comparison tools in this repository allow users to benchmark both implementations across different environments to understand their relative strengths and limitations. For information about the visualization tools themselves, see [Visualization](#4.2).

## Comparison Methodology

The repository includes a comprehensive framework for generating comparative performance data between the PPO for Beginners implementation and the Stable Baselines PPO2 implementation.

### Data Generation Process

The comparison process follows this workflow:

```mermaid
flowchart LR
    A["generate_data.bash"] -->|"Seeds & Environments"| B["run.py"]
    B -->|"Run PPO for Beginners"| C["PPO Implementation"]
    B -->|"Run Stable Baselines"| D["PPO2 Implementation"]
    C -->|"Log Results"| E["Output Files"]
    D -->|"Log Results"| E
    E -->|"Process Data"| F["make_graph.py"]
    F -->|"Create Visualizations"| G["Performance Graphs"]
```

Sources: [graph_code/generate_data.bash](), [graph_code/run.py](), [graph_code/make_graph.py]()

The comparison process starts with the `generate_data.bash` script that:

1. Accepts a list of environment names as command-line arguments
2. Generates a specified number of random seeds (default: 5)
3. Creates directory structures for storing results
4. Executes both implementations on each environment with each seed
5. Stores the output logs for later analysis

Sources: [graph_code/generate_data.bash:5-41]()

### Environments and Hyperparameters

The comparison framework is designed to test both implementations on several continuous control environments:

| Environment | PPO for Beginners Parameters | Total Timesteps |
|-------------|------------------------------|-----------------|
| Pendulum-v0 | timesteps_per_batch: 2048<br>gamma: 0.99<br>n_updates_per_iteration: 10<br>lr: 3e-4<br>clip: 0.2 | 1,005,000 |
| BipedalWalker-v3 | timesteps_per_batch: 2048<br>gamma: 0.99<br>n_updates_per_iteration: 10<br>lr: 2.5e-4<br>clip: 0.2 | 1,405,000 |
| LunarLanderContinuous-v2 | timesteps_per_batch: 1024<br>gamma: 0.999<br>n_updates_per_iteration: 4<br>lr: 2.5e-4<br>clip: 0.2 | 1,005,000 |
| MountainCarContinuous-v0 | timesteps_per_batch: 256<br>gamma: 0.99<br>n_updates_per_iteration: 4<br>lr: 5e-3<br>clip: 0.2 | 405,000 |

Equivalent hyperparameters are used for the Stable Baselines implementation to ensure a fair comparison.

Sources: [graph_code/run.py:29-87]()

## Implementation Differences

### Core Component Comparison

```mermaid
flowchart TB
    subgraph "PPO for Beginners"
        PFB_PPO["PPO Class"] --> PFB_ACTOR["Actor Network"]
        PFB_PPO --> PFB_CRITIC["Critic Network"]
        PFB_PPO --> PFB_ROLLOUT["rollout()"]
        PFB_PPO --> PFB_LEARN["learn()"]
        PFB_PPO --> PFB_ADV["calculate_gae()"]
    end
    
    subgraph "Stable Baselines PPO2"
        SB_PPO["PPO2 Class"] --> SB_POLICY["MlpPolicy"]
        SB_PPO --> SB_LEARN["learn()"]
        SB_PPO --> SB_RUNNER["Runner"]
    end
    
    DATA["Performance Data"] --- PFB_PPO
    DATA --- SB_PPO
```

Sources: [graph_code/run.py:10-92](), [part4/ppo_for_beginners/ppo_optimized.py:19-70]()

### Key Differences Between Implementations

1. **Architecture**:
   - PPO for Beginners: Uses separate actor and critic networks implemented in a more modular fashion
   - Stable Baselines: Uses a shared feature extractor with separate output heads for policy and value functions

2. **Data Collection**:
   - PPO for Beginners: Implements rollout explicitly in the `rollout()` method
   - Stable Baselines: Uses a Runner class to collect experiences in parallel environments

3. **Advantage Calculation**:
   - PPO for Beginners: Explicitly implements Generalized Advantage Estimation (GAE) in `calculate_gae()`
   - Stable Baselines: Incorporates GAE within its learning procedure

4. **Optimization**:
   - PPO for Beginners: Focuses on clarity and educational value
   - Stable Baselines: Focuses on performance and efficiency

Sources: [part4/ppo_for_beginners/ppo_optimized.py:198-224](), [graph_code/run.py:10-92]()

## Performance Analysis Process

The repository provides tools to visualize and compare the performance of both implementations.

### Data Extraction and Processing Workflow

```mermaid
sequenceDiagram
    participant Script as "make_graph.py"
    participant Data as "graph_data directory"
    participant Plot as "matplotlib"
    
    Script->>Data: get_file_locations()
    Data-->>Script: Return paths to data files
    
    loop For each environment
        Script->>Data: extract_data()
        Data-->>Script: Return performance data
        
        Script->>Script: extract_ppo_for_beginners_data()
        Script->>Script: extract_stable_baselines_data()
        
        Script->>Script: clip_data()
        Script->>Script: calculate_means()
        Script->>Script: calculate_lower_bounds()
        Script->>Script: calculate_upper_bounds()
        
        Script->>Plot: plot performance graphs
        Plot-->>Script: Display comparison visualization
    end
```

Sources: [graph_code/make_graph.py:8-297]()

### Performance Metrics

The comparison focuses on two primary metrics:

1. **Average Episodic Return**: The mean reward obtained per episode, which indicates how well the agent performs the task.
2. **Total Timesteps**: The number of environment interactions used for training, which indicates training efficiency.

The data visualization includes:

- Mean performance curves for both implementations
- Upper and lower bounds (min/max across seeds) to show variance
- Training progress over time

Sources: [graph_code/make_graph.py:118-175](), [graph_code/make_graph.py:298-339]()

## Example of Comparison Output

Running the comparison tools generates performance graphs that look like this:

```mermaid
graph TD
    A["Performance Graph"] --- B["X-axis: Average Total Timesteps So Far"]
    A --- C["Y-axis: Average Episodic Return"]
    A --- D["Blue line: Stable Baselines PPO2"]
    A --- E["Green line: PPO for Beginners"]
    A --- F["Shaded areas: Performance bounds across seeds"]
```

The data processing pipeline ensures that the comparison is fair by:

1. Aligning hyperparameters between implementations
2. Using the same random seeds for both implementations
3. Clipping data to the shortest trial length to ensure comparable timeframes
4. Calculating means and bounds across multiple seeds to account for variance

Sources: [graph_code/make_graph.py:177-204](), [graph_code/make_graph.py:298-339]()

## Running the Comparison

To compare implementations across environments:

1. Execute the data generation script:
   ```bash
   ./generate_data.bash Pendulum-v0 BipedalWalker-v3 LunarLanderContinuous-v2 MountainCarContinuous-v0
   ```

2. Run the graph generation script:
   ```bash
   python make_graph.py
   ```

This will display performance graphs for each environment tested, allowing visual comparison of both implementations.

Sources: [graph_code/generate_data.bash:17-40](), [graph_code/make_graph.py:341-355]()

## Typical Findings

When comparing the implementations, users typically observe:

1. **Similar final performance**: Both implementations generally achieve comparable final performance on most environments
2. **Different learning curves**: The learning trajectory may differ due to implementation details
3. **Variance across seeds**: Both implementations show some sensitivity to random seeds, which is visualized through the bounded areas
4. **Environment-specific differences**: Some environments may show more pronounced differences between implementations than others

The comparison tools provided in this repository help understand these nuances and can guide users in choosing between the educational clarity of PPO for Beginners and the optimized performance of Stable Baselines.

Sources: [graph_code/make_graph.py:320-338]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graph_code/ppo_for_beginners/ppo.py](graph_code/ppo_for_beginners/ppo.py)
- [main.py](main.py)
- [part4/ppo_for_beginners/ppo_optimized.py](part4/ppo_for_beginners/ppo_optimized.py)
- [ppo.py](ppo.py)

</details>



This document covers advanced features and optimization techniques for the PPO for Beginners implementation. It explores the optimized PPO implementation with its enhancements and provides guidance on hyperparameter tuning for different environments. This page is intended for users who are already familiar with the basic PPO implementation and want to improve performance or customize the algorithm for specific use cases.

For basic understanding of the PPO algorithm implementation, refer to [PPO Algorithm Implementation](#2).

## Optimized PPO Implementation

The repository includes an optimized version of the PPO algorithm that incorporates several advanced techniques from reinforcement learning literature to improve stability, sample efficiency, and overall performance.

### Key Enhancements in the Optimized Implementation

```mermaid
flowchart TB
    A["Standard PPO (ppo.py)"] --> B["Optimized PPO (ppo_optimized.py)"]
    
    B --> C["Generalized Advantage\nEstimation (GAE)"]
    B --> D["Mini-batch Updates"]
    B --> E["Learning Rate\nAnnealing"]
    B --> F["Entropy\nRegularization"]
    B --> G["Gradient Clipping"]
    B --> H["KL Divergence\nEarly Stopping"]
    
    C --> I["Improved Stability"]
    D --> J["Better Sample Efficiency"]
    E --> K["Improved Convergence"]
    F --> L["Better Exploration"]
    G --> M["Training Stability"]
    H --> N["Policy Update Control"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
```

Sources: [part4/ppo_for_beginners/ppo_optimized.py:1-456](), [ppo.py:1-403]()

#### 1. Generalized Advantage Estimation (GAE)

The optimized implementation uses GAE for more stable policy updates, which reduces variance in the advantage estimates while controlling bias.

```mermaid
flowchart LR
    A["Standard Advantage"] --> B["A = R - V(s)"]
    C["GAE"] --> D["A = δ + γλδ(t+1) + γ²λ²δ(t+2) + ..."]
    D --> E["δ = r + γV(s') - V(s)"]
    
    subgraph "Advantage Calculation"
        A
        C
    end
```

The GAE calculation is implemented in the `calculate_gae` method:

Sources: [part4/ppo_for_beginners/ppo_optimized.py:198-224]()

#### 2. Mini-batch Updates

The standard implementation updates the policy using the entire batch of collected experience. The optimized version uses mini-batch updates for better data efficiency:

```mermaid
sequenceDiagram
    participant Batch as "Full Batch (Standard)"
    participant Mini as "Mini-batch (Optimized)"
    
    Note over Batch: One update per batch
    
    Batch->>Batch: Process all data
    Batch->>Batch: Update networks once
    
    Note over Mini: Multiple smaller updates
    
    Mini->>Mini: Shuffle data indices
    loop For each mini-batch
        Mini->>Mini: Extract mini-batch
        Mini->>Mini: Update networks
    end
```

Mini-batch implementation can be found here:

Sources: [part4/ppo_for_beginners/ppo_optimized.py:110-113](), [part4/ppo_for_beginners/ppo_optimized.py:127-168]()

#### 3. Learning Rate Annealing

The optimized implementation gradually decreases the learning rate over time, which helps with convergence:

```python
# Learning Rate Annealing
frac = (t_so_far - 1.0) / total_timesteps
new_lr = self.lr * (1.0 - frac)
```

Sources: [part4/ppo_for_beginners/ppo_optimized.py:117-125]()

#### 4. Entropy Regularization

Entropy regularization is added to encourage exploration by penalizing the policy for being too deterministic:

```python
# Entropy Regularization
entropy_loss = entropy.mean()
# Discount entropy loss by given coefficient
actor_loss = actor_loss - self.ent_coef * entropy_loss
```

Sources: [part4/ppo_for_beginners/ppo_optimized.py:165-167]()

#### 5. Gradient Clipping

To prevent large policy updates that might destabilize training, gradient clipping is used:

```python
# Gradient Clipping with given threshold
nn.utils.clip_grad_norm_(self.actor.parameters(), self.max_grad_norm)
```

Sources: [part4/ppo_for_beginners/ppo_optimized.py:173](), [part4/ppo_for_beginners/ppo_optimized.py:179]()

#### 6. KL Divergence Early Stopping

Early stopping based on approximated KL divergence prevents the policy from changing too much in a single update:

```python
# Approximating KL Divergence
if approx_kl > self.target_kl:
    break # if kl aboves threshold
```

Sources: [part4/ppo_for_beginners/ppo_optimized.py:183-185]()

### Comparison of Standard vs. Optimized Implementation

| Feature | Standard PPO | Optimized PPO |
|---------|-------------|---------------|
| Advantage Estimation | Simple TD error | Generalized Advantage Estimation |
| Update Mechanism | Full batch | Mini-batch |
| Learning Rate | Constant | Annealing schedule |
| Exploration | Basic action sampling | Entropy regularization |
| Gradient Updates | Unconstrained | Clipped gradients |
| Policy Updates Control | No early stopping | KL divergence threshold |
| Hyperparameters | 6 core parameters | 10+ parameters |

Sources: [ppo.py:320-344](), [part4/ppo_for_beginners/ppo_optimized.py:365-395]()

### Using the Optimized Implementation

To use the optimized PPO implementation, simply replace the import statement in your main script:

```python
# Instead of
from ppo import PPO

# Use
from part4.ppo_for_beginners.ppo_optimized import PPO
```

Additional hyperparameters available in the optimized implementation:

```python
# New hyperparameters in optimized implementation
self.lam = 0.98                   # Lambda Parameter for GAE 
self.num_minibatches = 6          # Number of mini-batches for Mini-batch Update
self.ent_coef = 0                 # Entropy coefficient for Entropy Regularization
self.target_kl = 0.02             # KL Divergence threshold
self.max_grad_norm = 0.5          # Gradient Clipping threshold
```

Sources: [part4/ppo_for_beginners/ppo_optimized.py:384-388]()

## Hyperparameter Tuning

Tuning hyperparameters is crucial for achieving optimal performance with PPO. This section provides guidance on how to approach hyperparameter tuning for different environments.

### Key Hyperparameters and Their Impact

```mermaid
graph TD
    A["Hyperparameters"] --> B["Learning Rate (lr)"]
    A --> C["Timesteps per Batch"]
    A --> D["Gamma (Discount Factor)"]
    A --> E["Clip Range"]
    A --> F["Updates per Iteration"]
    
    B --> G["Controls step size\nToo high: unstable\nToo low: slow learning"]
    C --> H["Data collection\nToo high: inefficient updates\nToo low: high variance"]
    D --> I["Future reward importance\nHigh: long-term rewards\nLow: immediate rewards"]
    E --> J["Policy update constraint\nToo high: unstable\nToo low: slow progress"]
    F --> K["Data reuse\nToo high: overfitting\nToo low: sample inefficient"]
    
    A --> L["Advanced Parameters\n(Optimized Version)"]
    L --> M["Lambda (GAE)"]
    L --> N["Entropy Coefficient"]
    L --> O["Target KL"]
    L --> P["Max Gradient Norm"]
    
    M --> Q["Bias-variance tradeoff\nin advantage estimation"]
    N --> R["Exploration vs. exploitation"]
    O --> S["Limits policy change\nper iteration"]
    P --> T["Restricts gradient magnitude\nfor stability"]
```

Sources: [ppo.py:320-344](), [part4/ppo_for_beginners/ppo_optimized.py:365-395]()

### Recommended Hyperparameter Ranges

| Hyperparameter | Typical Range | Notes |
|----------------|---------------|-------|
| Learning Rate | 1e-5 to 5e-3 | Lower for complex tasks, higher for simple tasks |
| Timesteps per Batch | 1024 to 8192 | Larger for more stable updates |
| Gamma | 0.9 to 0.999 | Higher for sparse reward tasks |
| Clip Range | 0.1 to 0.3 | 0.2 is a good default |
| Updates per Iteration | 3 to 10 | More for better sample efficiency |
| Lambda (GAE) | 0.9 to 0.99 | Higher values reduce bias, increase variance |
| Entropy Coefficient | 0 to 0.01 | Higher for exploration-heavy tasks |
| Target KL | 0.01 to 0.05 | Lower for more conservative updates |
| Max Gradient Norm | 0.5 to 1.0 | Lower for more stable gradients |

Sources: [ppo.py:331-337](), [part4/ppo_for_beginners/ppo_optimized.py:378-388](), [main.py:97-106]()

### Environment-Specific Tuning Recommendations

Different types of environments may require different hyperparameter settings:

#### 1. Classic Control Environments (e.g., Pendulum)

```python
hyperparameters = {
    'timesteps_per_batch': 2048, 
    'max_timesteps_per_episode': 200, 
    'gamma': 0.99, 
    'n_updates_per_iteration': 10,
    'lr': 3e-4, 
    'clip': 0.2,
}
```

Sources: [main.py:97-106]()

#### 2. Continuous Control Environments (e.g., MuJoCo)

For more complex continuous control environments, consider:

- Lower learning rate (1e-4 to 5e-4)
- Higher timesteps per batch (4096 to 8192)
- Higher gamma (0.99 to 0.999)
- Using the optimized implementation with GAE

#### 3. Exploration-Heavy Environments

For environments requiring significant exploration:

- Enable entropy regularization with entropy coefficient of 0.001 to 0.01
- Use a higher learning rate initially with annealing
- Consider larger batch sizes for more stable learning

### Systematic Hyperparameter Tuning Process

```mermaid
flowchart TB
    A["Start with Baseline\nHyperparameters"] --> B["Run Initial Experiment"]
    B --> C["Identify Performance\nBottlenecks"]
    C --> D{"Is learning stable?"}
    D -->|No| E["Adjust learning rate\nand clip range"]
    D -->|Yes| F{"Is learning too slow?"}
    F -->|Yes| G["Increase batch size\nor learning rate"]
    F -->|No| H{"Is policy converging\nto suboptimal solution?"}
    H -->|Yes| I["Add entropy bonus\nor adjust gamma"]
    H -->|No| J["Fine-tune remaining\nparameters"]
    E --> B
    G --> B
    I --> B
    J --> K["Final Hyperparameter Set"]
```

Sources: [ppo.py:320-344](), [part4/ppo_for_beginners/ppo_optimized.py:365-395]()

### Monitoring Training Progress

When tuning hyperparameters, it's important to monitor key metrics:

1. **Average Episodic Return** - The primary performance metric
2. **Average Episodic Length** - Indicates how long the agent survives
3. **Actor Loss** - Should generally decrease over time
4. **Policy KL Divergence** - Measures policy change (optimized version only)

These metrics are logged in the `_log_summary` method:

Sources: [ppo.py:359-402](), [part4/ppo_for_beginners/ppo_optimized.py:410-455]()

## Using Advanced Features Together

To achieve the best results, combine the optimized implementation with appropriate hyperparameter tuning:

```mermaid
graph TD
    A["Initial Problem\nAssessment"] --> B["Simple or Complex?"]
    
    B -->|"Simple"| C["Standard PPO\nwith Default\nHyperparameters"]
    B -->|"Complex"| D["Optimized PPO\nwith Environment-Specific\nHyperparameters"]
    
    C --> E["Monitor Performance"]
    D --> E
    
    E --> F["Adjust Hyperparameters\nBased on Metrics"]
    F --> E
    
    E --> G["Satisfactory\nPerformance?"]
    G -->|"No"| F
    G -->|"Yes"| H["Deploy Final Model"]
    
    style A fill:#f9f9f9,stroke:#333
    style H fill:#f9f9f9,stroke:#333
```

Sources: [ppo.py:1-403](), [part4/ppo_for_beginners/ppo_optimized.py:1-456](), [main.py:1-122]()

By combining the optimized PPO implementation with careful hyperparameter tuning, you can achieve significantly better performance than the basic implementation, especially for complex or challenging environments.

---

# Page: Optimized Implementation

# Optimized Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graph_code/ppo_for_beginners/ppo.py](graph_code/ppo_for_beginners/ppo.py)
- [main.py](main.py)
- [part4/ppo_for_beginners/ppo_optimized.py](part4/ppo_for_beginners/ppo_optimized.py)
- [ppo.py](ppo.py)

</details>



This page documents the optimized version of the PPO algorithm in the repository, focusing on enhancements that improve training stability, efficiency, and performance. For information about the core PPO algorithm implementation, see [Core PPO Algorithm](#2.1).

## Overview

The optimized PPO implementation extends the basic algorithm with several advanced techniques that have been proven to enhance performance in reinforcement learning tasks. These optimizations address common challenges in policy optimization, such as:

- High variance in policy gradients
- Inefficient sample utilization
- Premature convergence to suboptimal policies
- Training instability at scale

The optimized implementation is located in the `part4/ppo_for_beginners/ppo_optimized.py` file, while the standard implementation is in the root `ppo.py` file.

Sources: [part4/ppo_for_beginners/ppo_optimized.py:1-456](), [ppo.py:1-403]()

## Key Optimizations

The following table summarizes the key differences between the standard and optimized implementations:

| Feature | Standard Implementation | Optimized Implementation | Benefit |
|---------|------------------------|--------------------------|---------|
| Advantage Estimation | Basic TD(0) | Generalized Advantage Estimation (GAE) | Improved bias-variance tradeoff |
| Batch Processing | Full batch | Mini-batch updates | Better memory efficiency and training stability |
| Learning Rate | Fixed | Annealing schedule | Improved convergence |
| Policy Update Control | Clipping only | Clipping + KL divergence threshold | Prevents excessive policy changes |
| Exploration | Basic sampling | Entropy regularization | Avoids premature convergence |
| Gradient Updates | Unconstrained | Gradient clipping | Training stability |

Sources: [part4/ppo_for_beginners/ppo_optimized.py:70-196](), [ppo.py:67-149]()

## Architecture Comparison

### Standard vs Optimized Implementation

```mermaid
flowchart LR
    subgraph "Standard PPO"
        S1["Collect experience\nrollout()"] --> S2["Calculate simple\nadvantages\nA_k = batch_rtgs - V"]
        S2 --> S3["Normalize\nadvantages"]
        S3 --> S4["Update networks\nfor n epochs"]
        S4 --> S5["Log & save"]
    end

    subgraph "Optimized PPO"
        O1["Collect experience\nrollout()"] --> O2["Calculate GAE\ncalculate_gae()"]
        O2 --> O3["Normalize\nadvantages"]
        O3 --> O4["Learning rate\nannealing"]
        O4 --> O5["Mini-batch\nupdates"]
        O5 --> O6["Entropy\nregularization"]
        O6 --> O7["Gradient\nclipping"]
        O7 --> O8["KL divergence\nthreshold check"]
        O8 --> O9["Log & save"]
    end
```

Sources: [part4/ppo_for_beginners/ppo_optimized.py:70-196](), [ppo.py:67-149]()

## Generalized Advantage Estimation (GAE)

The optimized implementation uses GAE instead of simple TD(0) advantage estimation. GAE better balances bias and variance in advantage estimation.

### GAE Implementation

```mermaid
flowchart TD
    A["Input: rewards, values, dones"] --> B["For each episode"]
    B --> C["Initialize last_advantage = 0"]
    C --> D["For each timestep t in reverse order"]
    D --> E{"Is t the last timestep?"}
    E -->|"Yes"| F["delta = reward_t - value_t"]
    E -->|"No"| G["delta = reward_t + gamma * value_t+1 * (1-done_t+1) - value_t"]
    F --> H["Calculate advantage using GAE equation"]
    G --> H
    H --> I["advantage = delta + gamma * lambda * (1-done_t) * last_advantage"]
    I --> J["Store advantage"]
    J --> K["last_advantage = advantage"]
    K --> L["Continue loop"]
    L -->|"More timesteps"| D
    L -->|"Done with episode"| M["Next episode"]
    M -->|"More episodes"| B
    M -->|"All done"| N["Return batch_advantages tensor"]
```

Key components:
- **Lambda parameter** (`self.lam`): Controls the trade-off between TD(0) and Monte Carlo estimates
- **Delta calculation**: Temporal difference between predicted and actual values
- **Advantage accumulation**: Weighted combination of current TD error and future advantages

Sources: [part4/ppo_for_beginners/ppo_optimized.py:198-224]()

## Mini-batch Processing

The optimized implementation divides the collected batch into mini-batches for more efficient and stable updates.

```mermaid
flowchart LR
    A["Full batch data"] --> B["Shuffle indices"]
    B --> C["Split into mini-batches"]
    C --> D["Process one mini-batch"]
    D --> E["Update networks"]
    E --> F{"More mini-batches?"}
    F -->|"Yes"| C
    F -->|"No"| G{"More epochs?"}
    G -->|"Yes"| B
    G -->|"No"| H["End updates"]
```

Implementation details:
- Mini-batch size is determined by dividing total batch size by `num_minibatches` parameter
- Random shuffling of indices ensures different data combinations across epochs
- Each mini-batch is processed independently, reducing memory requirements

Sources: [part4/ppo_for_beginners/ppo_optimized.py:110-138]()

## Learning Rate Annealing

The optimized implementation gradually reduces the learning rate over time, helping with convergence in later training stages.

```mermaid
flowchart TD
    A["Current timestep t_so_far"] --> B["Calculate training progress\nfrac = (t_so_far - 1.0) / total_timesteps"]
    B --> C["Determine new learning rate\nnew_lr = self.lr * (1.0 - frac)"]
    C --> D["Ensure learning rate is positive\nnew_lr = max(new_lr, 0.0)"]
    D --> E["Update optimizer learning rates"]
    E --> F["Log new learning rate"]
```

Benefits:
- Larger steps early in training for faster progress
- Smaller steps later to fine-tune policy without overshooting
- Helps prevent oscillations around optima

Sources: [part4/ppo_for_beginners/ppo_optimized.py:117-125]()

## KL Divergence Constraint

The optimized implementation adds an approximate KL divergence check to prevent excessive policy updates.

```mermaid
flowchart TD
    A["Calculate policy ratios\nratios = exp(curr_log_probs - old_log_probs)"] --> B["Compute approx KL divergence\napprox_kl = ((ratios - 1) - log_ratios).mean()"]
    B --> C{"approx_kl > target_kl?"}
    C -->|"Yes"| D["Break from update loop\nearly stopping"]
    C -->|"No"| E["Continue with updates"]
```

This helps maintain policy stability by:
- Preventing too large policy changes in a single iteration
- Complementing the clipping mechanism with a more direct constraint
- Adaptive early stopping based on actual policy changes

Sources: [part4/ppo_for_beginners/ppo_optimized.py:151, 183-185]()

## Entropy Regularization

The optimized implementation adds entropy regularization to encourage exploration.

```mermaid
flowchart LR
    A["Calculate policy distribution\ndist = MultivariateNormal(mean, cov_mat)"] --> B["Compute entropy of distribution\nentropy = dist.entropy()"]
    B --> C["Calculate entropy loss\nentropy_loss = entropy.mean()"]
    C --> D["Apply to actor loss\nactor_loss = actor_loss - ent_coef * entropy_loss"]
```

Benefits:
- Discourages premature convergence to deterministic policies
- Maintains exploration throughout training
- Controlled by entropy coefficient (`ent_coef`) hyperparameter

Sources: [part4/ppo_for_beginners/ppo_optimized.py:140, 164-167]()

## Gradient Clipping

The optimized implementation applies gradient clipping to prevent extreme parameter updates.

```mermaid
flowchart LR
    A["Calculate gradients"] --> B["Clip gradients by norm\nnn.utils.clip_grad_norm_(parameters, max_grad_norm)"]
    B --> C["Apply clipped gradients"]
```

This optimization:
- Prevents exploding gradients
- Stabilizes training with high learning rates
- Controls the magnitude of parameter updates

Sources: [part4/ppo_for_beginners/ppo_optimized.py:173, 178]()

## Implementation Details

### Class Structure Comparison

```mermaid
classDiagram
    class PPO_Standard {
        +learn()
        +rollout()
        +get_action()
        +evaluate()
        +compute_rtgs()
        -_init_hyperparameters()
        -_log_summary()
    }
    
    class PPO_Optimized {
        +learn()
        +rollout()
        +get_action()
        +evaluate()
        +calculate_gae()
        -_init_hyperparameters()
        -_log_summary()
    }
    
    PPO_Standard <|-- PPO_Optimized : extends
```

Key differences:
- `calculate_gae()` replaces `compute_rtgs()` for advantage calculation
- Enhanced `evaluate()` returns entropy in addition to values and log probabilities
- Additional parameters in `_init_hyperparameters()`

Sources: [part4/ppo_for_beginners/ppo_optimized.py:19-456](), [ppo.py:17-403]()

### Additional Hyperparameters

The optimized implementation introduces several new hyperparameters:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `lam` | 0.98 | Lambda parameter for GAE |
| `num_minibatches` | 6 | Number of mini-batches for updates |
| `ent_coef` | 0 | Entropy coefficient for regularization |
| `target_kl` | 0.02 | KL divergence threshold |
| `max_grad_norm` | 0.5 | Gradient clipping threshold |

Sources: [part4/ppo_for_beginners/ppo_optimized.py:384-388](), [ppo.py:331-338]()

## Rollout Process Changes

The optimized implementation extends the rollout process to collect additional data needed for GAE.

```mermaid
flowchart TD
    A["Initialize batch data containers"] --> B["While t < timesteps_per_batch"]
    B --> C["Reset environment"]
    C --> D["Run episode for max_timesteps_per_episode"]
    D --> E["Collect obs, action, reward, value, done flags"]
    E --> F["Episode complete?"]
    F -->|"Yes"| G["Store batch data"]
    F -->|"No"| D
    G --> H{"Collected enough timesteps?"}
    H -->|"Yes"| I["Return batch data"]
    H -->|"No"| B
```

Key differences:
- Collection of state values during rollout
- Tracking of done flags for GAE calculation
- Returning raw rewards instead of pre-calculated rewards-to-go

Sources: [part4/ppo_for_beginners/ppo_optimized.py:227-299](), [ppo.py:151-231]()

## Performance Considerations

The optimized implementation offers several advantages but also introduces computational overhead:

| Optimization | Computational Impact | Memory Impact | Training Stability Impact |
|--------------|----------------------|---------------|---------------------------|
| GAE | Moderate increase | Slight increase | Significant improvement |
| Mini-batching | Slight increase | Significant decrease | Moderate improvement |
| Learning rate annealing | Negligible | None | Moderate improvement |
| KL constraint | Slight increase | None | Significant improvement |
| Entropy regularization | Negligible | None | Moderate improvement |
| Gradient clipping | Slight increase | None | Significant improvement |

Overall, the optimized implementation is recommended for:
- Complex environments with high-dimensional observation/action spaces
- Tasks requiring fine-grained control policies
- Situations where training stability is critical
- Cases where memory efficiency is important

Sources: [part4/ppo_for_beginners/ppo_optimized.py:1-456](), [ppo.py:1-403]()

## Integration with Main System

To use the optimized implementation instead of the standard one, you need to:

1. Import the optimized class: `from part4.ppo_for_beginners.ppo_optimized import PPO`
2. Adjust hyperparameters in `main.py` to include the new parameters
3. Update any code that directly interfaces with the PPO class to accommodate the changes in return values or method signatures

```mermaid
flowchart LR
    A["main.py"] --> B{"Standard or\nOptimized?"}
    B -->|"Standard"| C["ppo.py"]
    B -->|"Optimized"| D["part4/ppo_for_beginners/ppo_optimized.py"]
    C --> E["FeedForwardNN\nnetwork.py"]
    D --> E
    E --> F["Training/Evaluation"]
```

Sources: [main.py:1-122](), [part4/ppo_for_beginners/ppo_optimized.py:1-456](), [ppo.py:1-403]()

---

# Page: Hyperparameter Tuning

# Hyperparameter Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [graph_code/ppo_for_beginners/ppo.py](graph_code/ppo_for_beginners/ppo.py)
- [main.py](main.py)
- [ppo.py](ppo.py)

</details>



## Purpose and Scope

This document provides guidance on tuning hyperparameters for the PPO implementation in the repository. It covers key hyperparameters, their effects on algorithm performance, and strategies for finding optimal values for different environments. For details about the core PPO algorithm implementation, see [Core PPO Algorithm](#2.1), and for the overall training process, see [Training Process](#2.3).

## Hyperparameters Overview

Hyperparameters significantly impact the performance, stability, and convergence speed of the PPO algorithm. The repository provides default values that work reasonably well across many environments, but optimal values often vary by environment and task complexity.

```mermaid
flowchart TD
    A["Hyperparameter Sources"] --> B["User-Defined in main.py"]
    A --> C["Default Values in ppo.py"]
    
    B --> D["Hyperparameter Initialization"]
    C --> D
    
    D --> E["PPO Algorithm"]
    
    subgraph "Algorithm Components"
        E --> F["Policy Network Updates"]
        E --> G["Value Network Updates"]
        E --> H["Advantage Calculation"]
        E --> I["Exploration vs Exploitation"]
    end
```

Sources: [ppo.py:320-356](), [main.py:94-106]()

## Key Hyperparameters

### Algorithm Hyperparameters

These parameters directly influence the core PPO learning algorithm:

| Hyperparameter | Default Value | Description | Effect on Training |
|----------------|---------------|-------------|-------------------|
| `lr` | 0.005 | Learning rate for actor/critic optimizers | Higher values speed up learning but may cause instability |
| `gamma` | 0.95 | Discount factor for rewards | Higher values (closer to 1) prioritize long-term rewards |
| `clip` | 0.2 | Clipping parameter in PPO objective | Controls how far the new policy can deviate from the old |
| `n_updates_per_iteration` | 5 | Number of policy updates per batch | More updates can utilize data better but risk overfitting |

```mermaid
flowchart LR
    subgraph "PPO Update Process"
        A["Collect Experience"] --> B["Calculate Advantages"]
        B --> C["Policy Updates"]
        
        subgraph "Policy Update Parameters"
            D["lr: Learning Rate"]
            E["clip: Policy Constraint"]
            F["n_updates_per_iteration: Update Frequency"]
        end
        
        C --- D
        C --- E
        C --- F
    end
    
    subgraph "Reward Processing"
        G["Raw Rewards"] --> H["Rewards-to-Go Calculation"]
        H --- I["gamma: Discount Factor"]
    end
```

Sources: [ppo.py:332-337](), [ppo.py:120-138]()

### Batch and Episode Settings

These parameters control the data collection process:

| Hyperparameter | Default Value | Description | Effect on Training |
|----------------|---------------|-------------|-------------------|
| `timesteps_per_batch` | 4800 | Timesteps to collect before policy update | Larger batches provide more stable gradients but slower updates |
| `max_timesteps_per_episode` | 1600 | Maximum length of each episode | Prevents excessively long episodes during training |

```mermaid
flowchart TD
    A["Training Process"] --> B["Rollout (Data Collection)"]
    B --> C["Policy Updates"]
    C --> A
    
    B --- D["timesteps_per_batch: 4800"]
    B --- E["max_timesteps_per_episode: 1600"]
    
    subgraph "Batch Collection Logic"
        F["Initialize Batch"] --> G["Run Episodes"]
        G --> H["Episode Complete or Max Length Reached?"]
        H -->|"No"| G
        H -->|"Yes"| I["Batch Size Reached?"]
        I -->|"No"| G
        I -->|"Yes"| J["Process Batch & Update Policy"]
    end
```

Sources: [ppo.py:67-149](), [ppo.py:151-231]()

### Miscellaneous Parameters

Additional parameters for training control:

| Hyperparameter | Default Value | Description |
|----------------|---------------|-------------|
| `render` | False | Whether to render environment during training |
| `render_every_i` | 10 | How often to render (every N iterations) |
| `save_freq` | 10 | How often to save model (every N iterations) |
| `seed` | None | Random seed for reproducibility |

Sources: [ppo.py:340-343](), [ppo.py:146-149]()

## Hyperparameter Configuration

Hyperparameters can be configured in `main.py` in the `hyperparameters` dictionary:

```mermaid
flowchart TD
    A["main.py hyperparameters Dictionary"] --> B["PPO.__init__"]
    B --> C["_init_hyperparameters Method"]
    C --> D["Set Default Values"]
    C --> E["Override with User Values"]
    
    subgraph "Hyperparameter Processing"
        D --> F["self.timesteps_per_batch = 4800"]
        D --> G["self.max_timesteps_per_episode = 1600"]
        D --> H["self.n_updates_per_iteration = 5"]
        D --> I["self.lr = 0.005"]
        D --> J["self.gamma = 0.95"]
        D --> K["self.clip = 0.2"]
        E --> L["Override Any Parameters Specified by User"]
    end
```

Sources: [main.py:94-106](), [ppo.py:320-356]()

## Environment-Specific Recommendations

Different environments often require different hyperparameter settings for optimal performance. The repository provides example values in `main.py` for the Pendulum-v1 environment:

| Environment | `timesteps_per_batch` | `max_timesteps_per_episode` | `gamma` | `n_updates_per_iteration` | `lr` | `clip` |
|-------------|------------------------|----------------------------|---------|---------------------------|------|--------|
| Pendulum-v1 | 2048 | 200 | 0.99 | 10 | 3e-4 | 0.2 |

For other environments, refer to the [hyperparameters repository](https://github.com/araffin/rl-baselines-zoo/blob/master/hyperparams/ppo2.yml) mentioned in the README.

Sources: [main.py:97-106](), [README.md:66]()

## Tuning Strategies

### Systematic Approach to Tuning

When tuning hyperparameters, follow this systematic process:

```mermaid
flowchart TD
    A["Start with Default Values"] --> B["Run Training with Current Configuration"]
    B --> C["Analyze Training Performance"]
    C --> D["Identify Performance Issues"]
    
    D -->|"Slow Learning"| E["Increase Learning Rate"]
    D -->|"Instability/Divergence"| F["Decrease Learning Rate or Increase Batch Size"]
    D -->|"Policy Collapses"| G["Reduce Clip Value"]
    D -->|"Poor Long-term Planning"| H["Increase Gamma"]
    D -->|"Underfitting"| I["Increase Updates per Iteration"]
    D -->|"Overfitting"| J["Decrease Updates per Iteration"]
    
    E --> B
    F --> B
    G --> B
    H --> B
    I --> B
    J --> B
    
    C -->|"Satisfactory Performance"| K["Finalize Hyperparameters"]
```

Sources: [ppo.py:320-356](), [main.py:94-106]()

### Monitoring Performance

The PPO implementation provides performance metrics for each training iteration through the `_log_summary` method. Key metrics to monitor include:

- Average episode length
- Average episode rewards
- Actor loss
- Training stability

Use these metrics to guide hyperparameter adjustments.

Sources: [ppo.py:359-395]()

### Effect of Advantages Normalization

The implementation includes advantage normalization, which is critical for stable training:

```mermaid
flowchart LR
    A["Calculate Advantages"] --> B["A_k = batch_rtgs - V"]
    B --> C["Normalize Advantages"]
    C --> D["A_k = (A_k - mean) / (std + 1e-10)"]
    D --> E["Use in PPO Objective"]
    
    subgraph "Why Normalize?"
        F["Reduces Variance"]
        G["Improves Stability"]
        H["Faster Convergence"]
    end
```

This normalization step significantly improves training stability and should be kept enabled, especially when tuning other hyperparameters.

Sources: [ppo.py:95-103]()

## Common Tuning Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Training doesn't converge | Learning rate too high | Reduce `lr` |
| Learning too slow | Learning rate too low | Increase `lr` |
| High variance in returns | Batch size too small | Increase `timesteps_per_batch` |
| Agent ignores long-term rewards | Gamma too low | Increase `gamma` closer to 1.0 |
| Premature convergence to suboptimal policy | Too few policy updates | Increase `n_updates_per_iteration` |
| Policy collapse (always same action) | Clip value too high | Reduce `clip` value |

Sources: [ppo.py:320-356](), [ppo.py:66-149]()

## Reproducibility

For reproducible results, always set the `seed` parameter to a fixed integer value. This ensures consistent results across multiple runs with the same hyperparameters.

```python
hyperparameters = {
    # Other parameters...
    'seed': 42  # Sets a fixed random seed
}
```

The implementation handles the seed by setting PyTorch's random number generator:

```
torch.manual_seed(self.seed)
```

Sources: [ppo.py:350-356](), [main.py:94-106]()

## Conclusion

Hyperparameter tuning is crucial for achieving optimal performance with PPO. Start with the default values provided, monitor performance metrics during training, and make incremental adjustments based on observed behavior. Remember that optimal hyperparameters vary across environments, so environment-specific tuning is often necessary.

For further optimization techniques beyond hyperparameter tuning, see [Optimized Implementation](#5.1).