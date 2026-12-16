<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PARL · page 2 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.cn.md](README.cn.md)
- [README.md](README.md)
- [examples/DDPG/mujoco_agent.py](examples/DDPG/mujoco_agent.py)
- [examples/DDPG/mujoco_model.py](examples/DDPG/mujoco_model.py)
- [examples/DDPG/train.py](examples/DDPG/train.py)
- [examples/DQN/train.py](examples/DQN/train.py)
- [examples/OAC/train.py](examples/OAC/train.py)
- [examples/QuickStart/train.py](examples/QuickStart/train.py)
- [examples/SAC/train.py](examples/SAC/train.py)
- [examples/TD3/train.py](examples/TD3/train.py)
- [parl/__init__.py](parl/__init__.py)
- [parl/algorithms/__init__.py](parl/algorithms/__init__.py)

</details>



The Core Architecture section explains the fundamental design pattern that forms the foundation of PARL (PaddlePaddle Reinforcement Learning). This framework is built around a three-tier architecture that separates concerns in reinforcement learning algorithms, making them more reusable, maintainable, and modular.

## Overview of the Model-Algorithm-Agent Pattern

PARL's core architecture is centered around a three-tier design pattern that separates neural network definition, reinforcement learning algorithms, and environment interaction:

```mermaid
graph TD
    subgraph "PARL Core Architecture"
        direction TB
        Model["Model<br>(Neural Network Definition)"] --> |defines network structure| Algorithm["Algorithm<br>(Learning Method)"]
        Algorithm --> |provides learning capability| Agent["Agent<br>(Environment Interaction)"]
        Agent --> |updates parameters| Algorithm
        Algorithm --> |updates weights| Model
    end
    
    Environment["Environment"] <--> |actions/observations/rewards| Agent
```

This separation of concerns allows developers to:
1. Reuse neural network architectures across different algorithms
2. Apply the same algorithm with different network architectures 
3. Create agents with various exploration strategies while reusing algorithms
4. Swap components independently without affecting the entire system

Sources: [README.md:38-51](), [docs/tutorial/getting_started.rst:22-52](), [docs/zh_CN/tutorial/module.md:1-45]()

## Model Component

### Purpose and Requirements

The `Model` class is responsible for defining the neural network architecture (policy network or value function) that takes the environment state as input. Models must:

1. Inherit from `parl.Model`
2. Initialize network layers in the `__init__` method
3. Implement a `forward` method that defines the computation flow

```mermaid
classDiagram
    class Model {
        +__init__(self, *args, **kwargs)
        +forward(self, obs) : output
        +get_weights() : dict
        +set_weights(weights: dict) : None
        +sync_weights_to(target_model, decay=1.0) : None
    }
    
    class CustomModel {
        +Layer1
        +Layer2
        +LayerN
        +__init__(self, obs_dim, act_dim)
        +forward(self, x) : output
    }
    
    Model <|-- CustomModel : inherits
```

**Example Implementation:**

```python
class CartpoleModel(parl.Model):
    def __init__(self, obs_dim, act_dim):
        super(CartpoleModel, self).__init__()
        hid1_size = act_dim * 10
        self.fc1 = nn.Linear(obs_dim, hid1_size)
        self.fc2 = nn.Linear(hid1_size, act_dim)

    def forward(self, x):
        out = paddle.tanh(self.fc1(x))
        prob = F.softmax(self.fc2(out), axis=-1)
        return prob
```

Sources: [examples/QuickStart/cartpole_agent.py:14-81](), [docs/zh_CN/tutorial/module.md:16-36]()

## Algorithm Component

### Purpose and Requirements

The `Algorithm` class defines how to update the parameters of the `Model` based on data collected from the environment. It contains:

1. At least one `Model` object
2. Learning rate and other hyperparameters
3. Methods for learning from data and predicting actions

```mermaid
classDiagram
    class Algorithm {
        +model
        +__init__(self, model, *args, **kwargs)
        +predict(self, obs) : action
        +learn(self, *args, **kwargs) : loss
    }
    
    class PolicyGradient {
        +model
        +__init__(self, model, lr)
        +predict(self, obs) : action_probs
        +learn(self, obs, actions, rewards) : loss
    }
    
    class DQN {
        +model
        +target_model
        +__init__(self, model, gamma, lr)
        +predict(self, obs) : q_values
        +learn(self, obs, action, reward, next_obs, terminal) : loss
        +sync_target() : None
    }
    
    Algorithm <|-- PolicyGradient : inherits
    Algorithm <|-- DQN : inherits
```

PARL provides many algorithm implementations (DQN, DDPG, TD3, SAC, PPO, etc.) that can be imported directly. For most use cases, you don't need to implement your own algorithm.

**Example Usage:**

```python
model = CartpoleModel(obs_dim=obs_dim, act_dim=act_dim)
algorithm = parl.algorithms.PolicyGradient(model, lr=LEARNING_RATE)
```

Sources: [examples/DQN/train.py:96-97](), [docs/zh_CN/tutorial/module.md:39-49](), [examples/QuickStart/train.py:86-89]()

## Agent Component

### Purpose and Requirements

The `Agent` class is responsible for:
- Interacting with the environment to generate training data
- Preprocessing data before feeding it to the algorithm
- Providing exploration and exploitation strategies

Every agent must:
1. Inherit from `parl.Agent`
2. Call `super(AgentClassName, self).__init__(algorithm)` in `__init__`
3. Implement three core methods:
   - `predict`: Return deterministic actions for evaluation
   - `sample`: Return exploratory actions for training
   - `learn`: Process data and call algorithm's learn method

```mermaid
classDiagram
    class AgentBase {
        +alg
        +__init__(self, algorithm)
        +predict(self, *args, **kwargs)* : action
        +sample(self, *args, **kwargs)* : action
        +learn(self, *args, **kwargs)* : loss
        +get_weights() : dict
        +set_weights(weights) : None
        +save(save_path) : None
        +restore(save_path) : None
        +train() : None
        +eval() : None
    }
    
    class CustomAgent {
        +alg
        +__init__(self, algorithm, *args, **kwargs)
        +predict(self, obs) : action
        +sample(self, obs) : action
        +learn(self, obs, action, reward, *args) : loss
    }
    
    AgentBase <|-- CustomAgent : inherits
```

**Example Implementation:**

```python
class CartpoleAgent(parl.Agent):
    def __init__(self, algorithm):
        super(CartpoleAgent, self).__init__(algorithm)

    def sample(self, obs):
        obs = paddle.to_tensor(obs, dtype='float32')
        prob = self.alg.predict(obs)
        prob = prob.numpy()
        act = np.random.choice(len(prob), 1, p=prob)[0]
        return act

    def predict(self, obs):
        obs = paddle.to_tensor(obs, dtype='float32')
        prob = self.alg.predict(obs)
        act = int(prob.argmax())
        return act

    def learn(self, obs, act, reward):
        act = np.expand_dims(act, axis=-1)
        reward = np.expand_dims(reward, axis=-1)
        obs = paddle.to_tensor(obs, dtype='float32')
        act = paddle.to_tensor(act, dtype='int32')
        reward = paddle.to_tensor(reward, dtype='float32')
        loss = self.alg.learn(obs, act, reward)
        return float(loss)
```

Sources: [examples/QuickStart/cartpole_agent.py:14-81](), [parl/core/agent_base.py:14-89](), [docs/zh_CN/tutorial/module.md:52-108]()

## Data Flow and Component Integration

The following diagram illustrates how the components interact during a training cycle:

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Agent
    participant Alg as Algorithm
    participant Model
    
    Agent->>Env: action = agent.sample(obs)
    Env->>Agent: next_obs, reward, done = env.step(action)
    Agent->>Agent: Store experience in replay memory
    
    loop Training
        Agent->>Agent: Retrieve batch from replay memory
        Agent->>Agent: Preprocess data (convert to tensor, etc.)
        Agent->>Alg: loss = alg.learn(obs, action, reward, ...)
        Alg->>Model: predictions = model(obs)
        Model-->>Alg: Return predictions
        Alg->>Alg: Calculate loss based on predictions
        Alg->>Model: Update model parameters
        Model-->>Alg: Updated model
        Alg-->>Agent: Return loss
    end
    
    note over Agent,Model: For evaluation (no updates)
    Agent->>Alg: action = alg.predict(obs)
    Alg->>Model: predictions = model(obs)
    Model-->>Alg: Return predictions
    Alg-->>Agent: Return best action
```

Sources: [examples/DQN/train.py:35-56](), [examples/QuickStart/train.py:28-42](), [examples/DDPG/train.py:36-66]()

## Parameter Management

PARL provides several methods for managing model parameters:

### Saving and Loading

Agents provide methods to save and load model parameters:

```python
# Save parameters
agent.save('./model_dir')

# Load parameters
agent.restore('./model_dir')
```

### Weight Synchronization 

For algorithms requiring target networks (like DQN, DDPG):

```python
# Common pattern in DQN agents
if self.global_step % self.update_target_steps == 0:
    self.alg.sync_target()
```

### Weight Transfer (for Distributed Training)

For parallel training and actor-critic architectures:

```python
# Get weights from learner
weights = agent.get_weights()

# Set weights on remote actors
actor.set_weights(weights)
```

### Exporting for Inference

PARL provides a way to export models for deployment:

```python
# Save inference model (full model)
agent.save_inference_model(
    './inference_model', 
    [[None, obs_dim]], 
    ['float32']
)

# For actor-critic models, save only the actor
agent.save_inference_model(
    './inference_model',
    [[None, obs_dim]],
    ['float32'],
    agent.alg.model.actor_model
)
```

Sources: [parl/core/paddle/agent.py:91-209](), [docs/zh_CN/tutorial/param.md:1-36](), [examples/DQN/train.py:121-128]()

## Deep Learning Framework Support

PARL supports multiple deep learning frameworks as backends:

```mermaid
graph TD
    subgraph "Backend Framework Selection"
        Start["PARL Initialization"] --> EnvVar{"PARL_BACKEND<br>environment variable<br>set?"}
        EnvVar -->|Yes| UseEnvVar["Use specified backend:<br>paddle, fluid, or torch"]
        EnvVar -->|No| CheckFrameworks{"Check installed<br>frameworks"}
        CheckFrameworks -->|PaddlePaddle found| UsePaddle["Use paddle backend"]
        CheckFrameworks -->|Only Fluid found| UseFluid["Use fluid backend"]
        CheckFrameworks -->|Only PyTorch found| UseTorch["Use torch backend"]
        CheckFrameworks -->|Multiple found| UseDefault["Use paddle by default<br>(with warning)"]
    end
```

When creating custom models, algorithms, and agents, the base classes are automatically imported from the appropriate backend module, making the code backend-agnostic.

Sources: [parl/__init__.py:23-51](), [parl/algorithms/__init__.py:15-39]()

## Training Loop Example

Here's how the components work together in a typical training loop:

```python
# Initialize components
model = CartpoleModel(obs_dim=obs_dim, act_dim=act_dim)
algorithm = parl.algorithms.PolicyGradient(model, lr=LEARNING_RATE)
agent = CartpoleAgent(algorithm)

# Training loop
for episode in range(num_episodes):
    obs = env.reset()
    episode_reward = 0
    
    # Collect episode data
    obs_list, action_list, reward_list = [], [], []
    while True:
        obs_list.append(obs)
        action = agent.sample(obs)  # Exploration
        action_list.append(action)
        
        obs, reward, done, _ = env.step(action)
        reward_list.append(reward)
        episode_reward += reward
        
        if done:
            break
    
    # Process rewards (e.g., calculate discounted returns)
    processed_rewards = calculate_returns(reward_list)
    
    # Learn from collected data
    agent.learn(
        np.array(obs_list),
        np.array(action_list),
        np.array(processed_rewards)
    )
    
    # Periodically evaluate
    if episode % eval_interval == 0:
        evaluate(agent, env)
```

Sources: [examples/QuickStart/train.py:77-125](), [examples/DQN/train.py:97-129]()

## Key Features of Model-Algorithm-Agent Pattern

1. **Clear Separation of Concerns**:
   - Model: Neural network architecture
   - Algorithm: Learning method
   - Agent: Environment interaction and exploration

2. **Composability**:
   - Same model can be used with different algorithms
   - Same algorithm can be used with different models and agents
   - Same agent structure can be used with different algorithm-model pairs

3. **Reusability**:
   - Basic building blocks can be reused across different RL tasks
   - Implementations of standard algorithms can be reused with custom models

4. **Extensibility**:
   - New models, algorithms, and agents can be added by inheriting from base classes
   - Custom components can be integrated with existing ones

Sources: [README.md:38-51](), [docs/tutorial/getting_started.rst:22-52](), [README.cn.md:39-51]()

The Core Architecture of PARL provides a solid foundation for implementing reinforcement learning algorithms in a structured and modular way. By following this pattern, developers can focus on specific aspects of their implementation without having to rebuild everything from scratch.

---

