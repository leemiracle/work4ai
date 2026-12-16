# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The TensorFlow-Reinforce repository is an educational collection of reinforcement learning algorithm implementations built with TensorFlow 1.0 and evaluated in OpenAI Gym environments. This framework provides reference implementations of fundamental RL algorithms ranging from tabular methods to deep policy gradient approaches.

This document provides a high-level overview of the repository structure and available algorithms. For installation and setup instructions, see [Getting Started](#5). For detailed algorithm implementations, see [Core Algorithm Implementations](#2). For practical usage examples, see [Training Examples and Usage](#3).

**Important:** These implementations are designed for educational purposes to understand deep reinforcement learning concepts. They are not production-ready and may require modifications for specific RL problems.

## Repository Architecture

The repository follows a modular structure with core algorithms separated from training examples and supporting infrastructure.

### Core Algorithm Module Structure

```mermaid
graph TB
    subgraph "rl_module" ["rl/ Module"]
        tabular["tabular_q_learner.py<br/>\"QLearner class\""]
        neural["neural_q_learner.py<br/>\"NeuralQLearner class\""]
        reinforce["pg_reinforce.py<br/>\"PolicyGradient class\""]
        actor_critic["pg_actor_critic.py<br/>\"PolicyGradient class\""]
        ddpg["pg_ddpg.py<br/>\"DDPG class\""]
        replay["replay_buffer.py<br/>\"ReplayBuffer class\""]
    end
    
    subgraph "training_scripts" ["Training Scripts"]
        cem_script["run_cem_cartpole.py"]
        ql_script["run_ql_cartpole.py"]
        dqn_script["run_dqn_cartpole.py"]
        reinforce_script["run_reinforce_cartpole.py"]
        ac_script["run_actor_critic_acrobot.py"]
        ddpg_script["run_ddpg_mujoco.py"]
    end
    
    ql_script --> tabular
    dqn_script --> neural
    reinforce_script --> reinforce
    ac_script --> actor_critic
    ddpg_script --> ddpg
    
    neural --> replay
    ddpg --> replay
```

**Repository Structure Mapping**
The codebase organizes algorithms into the `rl/` module with corresponding training scripts in the root directory. Each algorithm class is instantiated and configured through dedicated training scripts that handle environment setup and hyperparameter configuration.

Sources: [README.md:1-23]()

### Algorithm Classification by Learning Paradigm

```mermaid
graph TB
    subgraph "value_based" ["Value-Based Methods"]
        tabular_ql["QLearner<br/>tabular_q_learner.py"]
        neural_ql["NeuralQLearner<br/>neural_q_learner.py"]
        double_dqn["NeuralQLearner<br/>double_dqn=True"]
    end
    
    subgraph "policy_based" ["Policy-Based Methods"] 
        reinforce_pg["PolicyGradient<br/>pg_reinforce.py"]
        actor_critic_pg["PolicyGradient<br/>pg_actor_critic.py"]
        ddpg_continuous["DDPG<br/>pg_ddpg.py"]
    end
    
    subgraph "model_free_opt" ["Model-Free Optimization"]
        cem_method["CrossEntropyMethod<br/>run_cem_cartpole.py"]
    end
    
    subgraph "supporting_infra" ["Supporting Infrastructure"]
        replay_buffer["ReplayBuffer<br/>replay_buffer.py"]
        tf_session["tf.Session"]
        gym_env["gym.make()"]
    end
    
    neural_ql --> replay_buffer
    double_dqn --> replay_buffer
    ddpg_continuous --> replay_buffer
    
    tabular_ql --> gym_env
    neural_ql --> tf_session
    reinforce_pg --> tf_session
    actor_critic_pg --> tf_session
    ddpg_continuous --> tf_session
```

**Algorithm Implementation Categories**
The framework implements three categories of RL algorithms: value-based methods that learn action-value functions, policy-based methods that directly optimize policies, and evolutionary optimization methods. Off-policy algorithms (`NeuralQLearner`, `DDPG`) utilize the `ReplayBuffer` class for experience storage.

Sources: [README.md:10-18]()

## Available Algorithm Implementations

The repository provides implementations of seven distinct reinforcement learning approaches:

| Algorithm | Implementation File | Class/Method | Environment Compatibility |
|-----------|-------------------|--------------|-------------------------|
| Cross-Entropy Method | `run_cem_cartpole.py` | Direct implementation | Discrete action spaces |
| Tabular Q-Learning | `rl/tabular_q_learner.py` | `QLearner` | Discrete state-action spaces |
| Deep Q Network (DQN) | `rl/neural_q_learner.py` | `NeuralQLearner` | Discrete actions, continuous states |
| Double DQN | `rl/neural_q_learner.py` | `NeuralQLearner(double_dqn=True)` | Discrete actions, continuous states |
| REINFORCE | `rl/pg_reinforce.py` | `PolicyGradient` | Discrete actions, continuous states |
| Actor-Critic | `rl/pg_actor_critic.py` | `PolicyGradient` | Discrete actions, continuous states |
| DDPG | `rl/pg_ddpg.py` | `DDPG` | Continuous actions and states |

### Algorithm-Environment Pairing

The training scripts demonstrate specific algorithm-environment combinations optimized for different control problems:

- **CartPole-v0**: Supports CEM, tabular Q-learning, DQN, and REINFORCE implementations
- **Acrobot-v1**: Uses Actor-Critic policy gradient methods
- **MuJoCo environments**: Requires DDPG for continuous control tasks

Sources: [README.md:10-18]()

## Technical Dependencies and Compatibility

### Core Dependencies

The framework requires the following technical stack:

```mermaid
graph TB
    subgraph "runtime_env" ["Runtime Environment"]
        python27["Python 2.7"]
        python35["Python 3.5"]
    end
    
    subgraph "ml_framework" ["ML Framework"]
        tf10["TensorFlow 1.0<br/>tf.Session<br/>tf.placeholder<br/>tf.Variable"]
    end
    
    subgraph "rl_environment" ["RL Environment"]
        gym["OpenAI Gym<br/>gym.make()<br/>env.step()<br/>env.reset()"]
    end
    
    subgraph "algorithms" ["Algorithm Classes"]
        ql_class["QLearner"]
        nql_class["NeuralQLearner"] 
        pg_class["PolicyGradient"]
        ddpg_class["DDPG"]
    end
    
    python27 --> tf10
    python35 --> tf10
    tf10 --> nql_class
    tf10 --> pg_class
    tf10 --> ddpg_class
    gym --> ql_class
    gym --> nql_class
    gym --> pg_class
    gym --> ddpg_class
```

**Framework Dependencies**
All neural network-based algorithms (`NeuralQLearner`, `PolicyGradient`, `DDPG`) depend on TensorFlow 1.0 for computation graphs and session management. Environment interaction is standardized through the OpenAI Gym interface across all implementations.

### Environment Compatibility Matrix

The algorithms support different action and state space types:

- **Discrete Actions**: CEM, tabular Q-learning, DQN, Double DQN, REINFORCE, Actor-Critic
- **Continuous Actions**: DDPG only
- **Discrete States**: Tabular Q-learning only  
- **Continuous States**: All neural network-based methods

Sources: [README.md:6]()

## Usage Patterns and Training Pipeline

### Standard Training Flow

All training scripts follow a consistent pattern for algorithm initialization and training execution:

1. **Environment Setup**: `gym.make()` creates the environment instance
2. **Network Definition**: Algorithm-specific neural network architectures  
3. **Agent Instantiation**: Algorithm class initialization with hyperparameters
4. **Training Loop**: Episode-based interaction with environment and model updates
5. **Performance Monitoring**: Reward tracking and convergence evaluation

### Common Training Script Structure

Training scripts implement the following typical structure:
- Hyperparameter configuration sections
- TensorFlow session management (`tf.Session()`)
- Algorithm class instantiation 
- Episode loop with `env.step()` interactions
- Performance logging and model checkpointing

For specific implementation details of each algorithm, see [Core Algorithm Implementations](#2). For step-by-step training examples, see [Training Examples and Usage](#3).

Sources: [README.md:1-23]()

---

# Page: Core Algorithm Implementations

# Core Algorithm Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rl/neural_q_learner.py](rl/neural_q_learner.py)
- [rl/pg_actor_critic.py](rl/pg_actor_critic.py)
- [rl/pg_reinforce.py](rl/pg_reinforce.py)

</details>



This document provides a comprehensive overview of the reinforcement learning algorithms implemented in the `rl/` module. The implementations include both value-based and policy-based methods, covering classic approaches like Q-learning as well as modern deep reinforcement learning techniques. Each algorithm is implemented as a standalone class with standardized interfaces for training and action selection.

For environment-specific training examples that demonstrate these algorithms in action, see [Training Examples and Usage](#3). For supporting infrastructure like experience replay, see [Supporting Infrastructure](#4).

## Algorithm Classification and Core Classes

The framework implements reinforcement learning algorithms across two primary learning paradigms, with each algorithm encapsulated in its own class:

```mermaid
graph TB
    subgraph "Value-Based Methods"
        NQL["NeuralQLearner<br/>rl/neural_q_learner.py<br/>Deep Q-Networks"]
        TQL["QLearner<br/>rl/tabular_q_learner.py<br/>Tabular Q-Learning"]
    end
    
    subgraph "Policy-Based Methods"
        PGR["PolicyGradientREINFORCE<br/>rl/pg_reinforce.py<br/>REINFORCE Algorithm"]
        PGAC["PolicyGradientActorCritic<br/>rl/pg_actor_critic.py<br/>Actor-Critic Method"]
        PGDDPG["PolicyGradientDDPG<br/>rl/pg_ddpg.py<br/>DDPG for Continuous Control"]
    end
    
    subgraph "Supporting Infrastructure"
        RB["ReplayBuffer<br/>rl/replay_buffer.py<br/>Experience Storage"]
    end
    
    NQL -.->|"uses"| RB
    PGDDPG -.->|"uses"| RB
    
    subgraph "Action Space Compatibility"
        DISCRETE["Discrete Actions<br/>0, 1, 2, ..."]
        CONTINUOUS["Continuous Actions<br/>Real-valued vectors"]
    end
    
    NQL --> DISCRETE
    TQL --> DISCRETE
    PGR --> DISCRETE
    PGAC --> DISCRETE
    PGDDPG --> CONTINUOUS
```

**Sources:** [README.md:10-18](), [rl/neural_q_learner.py:6](), [rl/pg_reinforce.py:5](), [rl/pg_actor_critic.py:5]()

## Common Interface Pattern

All algorithm implementations follow a consistent interface pattern with standardized method signatures and initialization parameters:

```mermaid
graph LR
    subgraph "Algorithm Interface"
        INIT["__init__()<br/>• session<br/>• optimizer<br/>• network(s)<br/>• hyperparameters"]
        ACTION["Action Selection<br/>• sampleAction() / eGreedyAction()<br/>• Exploration strategies"]
        STORE["Experience Storage<br/>• storeRollout() / storeExperience()<br/>• Buffer management"]
        UPDATE["Model Updates<br/>• updateModel()<br/>• Gradient computation<br/>• Network updates"]
        RESET["resetModel()<br/>• Variable reinitialization<br/>• Exploration reset"]
    end
    
    INIT --> ACTION
    ACTION --> STORE
    STORE --> UPDATE
    UPDATE --> ACTION
    RESET -.-> INIT
```

**Sources:** [rl/pg_reinforce.py:7-19](), [rl/pg_actor_critic.py:7-20](), [rl/neural_q_learner.py:8-25]()

## Value-Based Methods

### Neural Q-Learning (DQN/DDQN)

The `NeuralQLearner` class implements both Deep Q-Network (DQN) and Double Deep Q-Network (DDQN) algorithms through a configurable architecture:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| Q-Network | `q_network` parameter | Action-value function approximation |
| Target Network | `target_network` scope | Stable Q-learning targets |
| Experience Replay | `ReplayBuffer` integration | Off-policy learning |
| Double Q-Learning | `double_q_learning` flag | Reduced overestimation bias |

The class uses separate networks for action selection and evaluation when `double_q_learning=True`, implementing the Double DQN algorithm where action selection uses the main Q-network while action evaluation uses the target network.

**Sources:** [rl/neural_q_learner.py:6-26](), [rl/neural_q_learner.py:88-100]()

### Tabular Q-Learning

The `QLearner` class provides a tabular implementation for discrete state-action spaces, suitable for environments where states can be enumerated or discretized.

**Sources:** [README.md:13]()

## Policy-Based Methods

### REINFORCE Policy Gradient

The `PolicyGradientREINFORCE` class implements the classic REINFORCE algorithm using Monte Carlo policy gradients:

```mermaid
graph TD
    subgraph "REINFORCE Architecture"
        PN["policy_network<br/>Neural network function"]
        STATES["states placeholder<br/>tf.placeholder(tf.float32)"]
        ACTIONS["taken_actions placeholder<br/>tf.placeholder(tf.int32)"]
        REWARDS["discounted_rewards placeholder<br/>tf.placeholder(tf.float32)"]
        
        STATES --> PN
        PN --> LOGPROBS["logprobs<br/>Action probabilities"]
        LOGPROBS --> CELOSS["cross_entropy_loss<br/>Policy gradient computation"]
        ACTIONS --> CELOSS
        CELOSS --> PG["pg_loss<br/>Policy gradient loss"]
        
        REWARDS --> GRAD["Gradient weighting<br/>grad * discounted_rewards"]
        PG --> GRAD
    end
```

Key characteristics:
- **Rollout Buffer**: Stores complete episodes in `state_buffer`, `action_buffer`, and `reward_buffer`
- **Reward Normalization**: Uses running statistics to normalize discounted rewards
- **Exploration**: Implements epsilon-greedy exploration with linear annealing

**Sources:** [rl/pg_reinforce.py:45-52](), [rl/pg_reinforce.py:114-116](), [rl/pg_reinforce.py:171-174]()

### Actor-Critic Methods

The `PolicyGradientActorCritic` class extends REINFORCE by adding a value function to reduce variance:

```mermaid
graph TD
    subgraph "Actor-Critic Architecture"
        AN["actor_network<br/>Policy function"]
        CN["critic_network<br/>Value function"]
        
        STATES["states"] --> AN
        STATES --> CN
        
        AN --> ACTOR_OUT["policy_outputs<br/>Action probabilities"]
        CN --> CRITIC_OUT["value_outputs<br/>State values"]
        
        ACTOR_OUT --> ACTOR_LOSS["actor_loss<br/>Policy gradient loss"]
        CRITIC_OUT --> CRITIC_LOSS["critic_loss<br/>Value function loss"]
        
        ADVANTAGES["advantages<br/>R - V(s)"] --> ACTOR_GRAD["Actor gradients<br/>weighted by advantages"]
        ACTOR_LOSS --> ACTOR_GRAD
        
        CRITIC_LOSS --> CRITIC_GRAD["Critic gradients<br/>MSE loss"]
        
        ACTOR_GRAD --> COMBINED["Combined gradients"]
        CRITIC_GRAD --> COMBINED
    end
```

The actor-critic approach computes advantages as `advantages = tf.reduce_sum(self.discounted_rewards - self.estimated_values)` and uses these to weight policy gradients, providing lower variance updates compared to REINFORCE.

**Sources:** [rl/pg_actor_critic.py:28-29](), [rl/pg_actor_critic.py:117](), [rl/pg_actor_critic.py:124-127]()

### Deep Deterministic Policy Gradient (DDPG)

The `PolicyGradientDDPG` class implements DDPG for continuous action spaces, combining actor-critic methods with deterministic policies and experience replay.

**Sources:** [README.md:18]()

## Training and Update Mechanisms

### Gradient Computation and Clipping

All policy-based methods implement gradient clipping to prevent exploding gradients:

```mermaid
graph LR
    subgraph "Gradient Processing Pipeline"
        COMPUTE["compute_gradients()<br/>Optimizer computation"]
        WEIGHT["Gradient Weighting<br/>• Policy: discounted_rewards<br/>• Actor-Critic: advantages"]
        CLIP["Gradient Clipping<br/>tf.clip_by_norm(grad, max_gradient)"]
        APPLY["apply_gradients()<br/>Parameter updates"]
    end
    
    COMPUTE --> WEIGHT
    WEIGHT --> CLIP
    CLIP --> APPLY
```

**Sources:** [rl/pg_reinforce.py:114-116](), [rl/pg_actor_critic.py:133-136](), [rl/neural_q_learner.py:127-129]()

### Exploration Strategies

The framework implements different exploration strategies depending on the algorithm:

| Algorithm | Exploration Method | Implementation |
|-----------|-------------------|----------------|
| `NeuralQLearner` | ε-greedy | `eGreedyAction()` method |
| `PolicyGradientREINFORCE` | ε-greedy + stochastic policy | `sampleAction()` method |
| `PolicyGradientActorCritic` | ε-greedy + stochastic policy | `sampleAction()` method |

All algorithms implement linear exploration annealing through the `annealExploration()` method, reducing exploration probability from `init_exp` to `final_exp` over `anneal_steps` training iterations.

**Sources:** [rl/neural_q_learner.py:164-168](), [rl/pg_reinforce.py:149-156](), [rl/pg_actor_critic.py:171-178](), [rl/pg_reinforce.py:210-212]()

---

# Page: REINFORCE Policy Gradient

# REINFORCE Policy Gradient

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl/pg_reinforce.py](rl/pg_reinforce.py)

</details>



This document covers the REINFORCE policy gradient algorithm implementation in the TensorFlow-Reinforce framework. REINFORCE is a Monte Carlo policy gradient method that directly optimizes a parameterized policy by following the gradient of expected returns. The implementation provides a complete vanilla policy gradient agent with variance reduction techniques.

For Actor-Critic methods that combine policy gradients with value function learning, see [Actor-Critic Methods](#2.2). For continuous control policy gradients, see [Deep Deterministic Policy Gradient (DDPG)](#2.4).

## Algorithm Overview

REINFORCE implements the fundamental policy gradient theorem, where the policy parameters are updated in the direction of the gradient of expected returns. The algorithm collects complete episodes, computes discounted rewards, and uses these as targets to update the policy network via gradient ascent.

```mermaid
graph TB
    subgraph "REINFORCE Algorithm Flow"
        START["Episode Start"]
        STATE["Observe State s_t"]
        POLICY["Policy Network π(a|s;θ)"]
        ACTION["Sample Action a_t ~ π(a|s;θ)"]
        ENV["Environment Step"]
        REWARD["Receive Reward r_t"]
        STORE["Store (s_t, a_t, r_t)"]
        TERMINAL{"Episode Complete?"}
        
        COMPUTE["Compute Discounted Returns G_t"]
        BASELINE["Apply Baseline Subtraction"]
        GRADIENTS["Compute Policy Gradients ∇J(θ)"]
        UPDATE["Update Parameters θ ← θ + α∇J(θ)"]
        
        START --> STATE
        STATE --> POLICY
        POLICY --> ACTION
        ACTION --> ENV
        ENV --> REWARD
        REWARD --> STORE
        STORE --> TERMINAL
        TERMINAL -->|No| STATE
        TERMINAL -->|Yes| COMPUTE
        
        COMPUTE --> BASELINE
        BASELINE --> GRADIENTS
        GRADIENTS --> UPDATE
        UPDATE --> START
    end
```

Sources: [rl/pg_reinforce.py:1-223]()

## Implementation Architecture

The `PolicyGradientREINFORCE` class encapsulates the complete REINFORCE implementation with TensorFlow integration and exploration strategies.

```mermaid
graph TB
    subgraph "PolicyGradientREINFORCE Class Structure"
        INIT["__init__()"]
        CREATE["create_variables()"]
        SAMPLE["sampleAction()"]
        UPDATE["updateModel()"]
        STORE["storeRollout()"]
        RESET["resetModel()"]
        ANNEAL["annealExploration()"]
        CLEANUP["cleanUp()"]
        
        subgraph "TensorFlow Graph Components"
            STATES["states placeholder"]
            POLICY_NET["policy_network()"]
            ACTION_SCORES["action_scores"]
            TAKEN_ACTIONS["taken_actions placeholder"]
            DISCOUNTED_REWARDS["discounted_rewards placeholder"]
            LOSS["pg_loss + reg_loss"]
            TRAIN_OP["train_op"]
        end
        
        subgraph "Experience Buffers"
            STATE_BUFFER["state_buffer[]"]
            ACTION_BUFFER["action_buffer[]"]
            REWARD_BUFFER["reward_buffer[]"]
            ALL_REWARDS["all_rewards[]"]
        end
        
        INIT --> CREATE
        CREATE --> STATES
        CREATE --> POLICY_NET
        CREATE --> ACTION_SCORES
        CREATE --> TAKEN_ACTIONS
        CREATE --> DISCOUNTED_REWARDS
        CREATE --> LOSS
        CREATE --> TRAIN_OP
        
        SAMPLE --> ACTION_SCORES
        STORE --> STATE_BUFFER
        STORE --> ACTION_BUFFER  
        STORE --> REWARD_BUFFER
        UPDATE --> ALL_REWARDS
        UPDATE --> TRAIN_OP
    end
```

Sources: [rl/pg_reinforce.py:5-223]()

## Key Components

### Initialization Parameters

The `PolicyGradientREINFORCE` constructor accepts several key configuration parameters:

| Parameter | Purpose | Default | Line Reference |
|-----------|---------|---------|----------------|
| `policy_network` | Neural network function for policy | Required | [rl/pg_reinforce.py:9]() |
| `state_dim` | Dimensionality of state space | Required | [rl/pg_reinforce.py:10]() |
| `num_actions` | Number of discrete actions | Required | [rl/pg_reinforce.py:11]() |
| `discount_factor` | Reward discount factor γ | 0.99 | [rl/pg_reinforce.py:15]() |
| `init_exp` | Initial exploration probability | 0.5 | [rl/pg_reinforce.py:12]() |
| `final_exp` | Final exploration probability | 0.0 | [rl/pg_reinforce.py:13]() |
| `anneal_steps` | Steps for exploration annealing | 10000 | [rl/pg_reinforce.py:14]() |
| `reg_param` | L2 regularization coefficient | 0.001 | [rl/pg_reinforce.py:16]() |

Sources: [rl/pg_reinforce.py:7-19]()

### TensorFlow Computational Graph

The `create_variables()` method constructs the TensorFlow computational graph with three main sections:

```mermaid
graph LR
    subgraph "TensorFlow Graph Architecture"
        subgraph "Model Inputs"
            STATES_PH["states: tf.placeholder<br/>(None, state_dim)"]
        end
        
        subgraph "Policy Network Forward Pass"
            POLICY_SCOPE["variable_scope: policy_network"]
            POLICY_OUTPUTS["policy_outputs = policy_network(states)"]
            ACTION_SCORES["action_scores = tf.identity(policy_outputs)"]
        end
        
        subgraph "Policy Gradient Computation"
            ACTIONS_PH["taken_actions: tf.placeholder<br/>(None,)"]
            REWARDS_PH["discounted_rewards: tf.placeholder<br/>(None,)"]
            REUSE_SCOPE["variable_scope: policy_network, reuse=True"]
            LOGPROBS["logprobs = policy_network(states)"]
            CE_LOSS["cross_entropy_loss = sparse_softmax_cross_entropy"]
            PG_LOSS["pg_loss = reduce_mean(cross_entropy_loss)"]
            REG_LOSS["reg_loss = sum(square(policy_network_variables))"]
            TOTAL_LOSS["loss = pg_loss + reg_param * reg_loss"]
            GRADIENTS["gradients = optimizer.compute_gradients(loss)"]
            WEIGHTED_GRADS["gradients[i] = (grad * discounted_rewards, var)"]
            TRAIN_OP["train_op = optimizer.apply_gradients(gradients)"]
        end
        
        STATES_PH --> POLICY_OUTPUTS
        POLICY_OUTPUTS --> ACTION_SCORES
        
        STATES_PH --> LOGPROBS
        LOGPROBS --> CE_LOSS
        ACTIONS_PH --> CE_LOSS
        CE_LOSS --> PG_LOSS
        PG_LOSS --> TOTAL_LOSS
        REG_LOSS --> TOTAL_LOSS
        TOTAL_LOSS --> GRADIENTS
        GRADIENTS --> WEIGHTED_GRADS
        REWARDS_PH --> WEIGHTED_GRADS
        WEIGHTED_GRADS --> TRAIN_OP
    end
```

Sources: [rl/pg_reinforce.py:74-134]()

### Action Selection Strategy

The `sampleAction()` method implements epsilon-greedy exploration combined with policy sampling:

```mermaid
graph TD
    subgraph "Action Selection Process"
        INPUT["Input: states"]
        RANDOM_CHECK{"random() < exploration?"}
        RANDOM_ACTION["return random.randint(0, num_actions-1)"]
        
        FORWARD["action_scores = session.run(action_scores, {states: states})"]
        SOFTMAX["action_probs = softmax(action_scores) - 1e-5"]
        MULTINOMIAL["action = argmax(random.multinomial(1, action_probs))"]
        
        INPUT --> RANDOM_CHECK
        RANDOM_CHECK -->|Yes| RANDOM_ACTION
        RANDOM_CHECK -->|No| FORWARD
        FORWARD --> SOFTMAX
        SOFTMAX --> MULTINOMIAL
    end
```

Sources: [rl/pg_reinforce.py:136-156]()

## Training Process

### Experience Collection and Reward Computation

The training process follows a complete episode collection approach:

1. **Rollout Storage**: The `storeRollout()` method accumulates `(state, action, reward)` tuples during episode execution
2. **Discounted Return Calculation**: `updateModel()` computes discounted future rewards working backward from episode end
3. **Baseline Subtraction**: Returns are normalized using running statistics for variance reduction

```mermaid
graph TB
    subgraph "REINFORCE Training Loop"
        EPISODE_START["Episode Start"]
        COLLECT["Collect Experience:<br/>storeRollout(state, action, reward)"]
        EPISODE_END["Episode Complete"]
        
        COMPUTE_RETURNS["Compute Discounted Returns:<br/>r = reward[t] + γ * r<br/>discounted_rewards[t] = r"]
        
        NORMALIZE["Baseline Subtraction:<br/>discounted_rewards -= mean(all_rewards)<br/>discounted_rewards /= std(all_rewards)"]
        
        BATCH_UPDATE["For each timestep t:<br/>Update policy with<br/>(state[t], action[t], discounted_rewards[t])"]
        
        ANNEAL["Anneal Exploration:<br/>exploration = (init_exp - final_exp) * ratio + final_exp"]
        
        CLEANUP["Clean Up Buffers:<br/>state_buffer = []<br/>action_buffer = []<br/>reward_buffer = []"]
        
        EPISODE_START --> COLLECT
        COLLECT --> EPISODE_END
        EPISODE_END --> COMPUTE_RETURNS
        COMPUTE_RETURNS --> NORMALIZE
        NORMALIZE --> BATCH_UPDATE
        BATCH_UPDATE --> ANNEAL
        ANNEAL --> CLEANUP
        CLEANUP --> EPISODE_START
    end
```

Sources: [rl/pg_reinforce.py:158-208]()

### Policy Gradient Update Mechanism

The core policy gradient update implements the REINFORCE theorem by weighting the cross-entropy loss with discounted returns:

```python
# Policy gradient computation from lines 114-116
for i, (grad, var) in enumerate(self.gradients):
    if grad is not None:
        self.gradients[i] = (grad * self.discounted_rewards, var)
```

This transforms the standard supervised learning gradients into policy gradients by multiplying each gradient component with the corresponding discounted return, implementing the policy gradient theorem: `∇J(θ) = E[∇log π(a|s;θ) * G_t]`.

Sources: [rl/pg_reinforce.py:114-116]()

## Variance Reduction Techniques

The implementation includes several variance reduction strategies:

| Technique | Implementation | Purpose |
|-----------|----------------|---------|
| **Baseline Subtraction** | `discounted_rewards -= np.mean(self.all_rewards)` | Reduces gradient variance without introducing bias |
| **Reward Normalization** | `discounted_rewards /= np.std(self.all_rewards)` | Stabilizes training across different reward scales |
| **Running Statistics** | `self.all_rewards` buffer with max length | Maintains reward statistics across episodes |
| **L2 Regularization** | `reg_loss = tf.reduce_sum([tf.reduce_sum(tf.square(x)) for x in policy_network_variables])` | Prevents overfitting and improves stability |

Sources: [rl/pg_reinforce.py:170-174](), [rl/pg_reinforce.py:107]()

## Usage Integration

The REINFORCE implementation integrates with the training framework through a standard interface:

1. **Initialization**: Create agent with policy network and hyperparameters
2. **Episode Loop**: Use `sampleAction()` for action selection during environment interaction
3. **Experience Storage**: Call `storeRollout()` after each environment step
4. **Training**: Call `updateModel()` at episode completion
5. **Reset**: Use `resetModel()` to reinitialize for fresh training runs

The agent maintains internal state through experience buffers and automatically handles exploration annealing and baseline computation across training iterations.

Sources: [rl/pg_reinforce.py:67-73](), [rl/pg_reinforce.py:214-222]()

---

# Page: Actor-Critic Methods

# Actor-Critic Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl/pg_actor_critic.py](rl/pg_actor_critic.py)

</details>



This document covers the Actor-Critic algorithm implementation in the TensorFlow-Reinforce framework. The Actor-Critic method combines policy-based and value-based reinforcement learning by maintaining separate neural networks for policy estimation (actor) and value function approximation (critic). This hybrid approach reduces the variance of policy gradient methods while maintaining their ability to handle continuous action spaces.

For information about the basic REINFORCE policy gradient method, see [REINFORCE Policy Gradient](#2.1). For continuous control with deterministic policies, see [Deep Deterministic Policy Gradient (DDPG)](#2.4).

## Algorithm Architecture

The Actor-Critic implementation uses a dual-network architecture where the actor network learns the policy π(a|s) and the critic network learns the state value function V(s). The critic's value estimates are used to compute advantages that guide the actor's policy updates.

### Core Architecture Diagram

```mermaid
graph TB
    subgraph "PolicyGradientActorCritic Class"
        subgraph "Network Components"
            AN["actor_network(states)"]
            CN["critic_network(states)"]
            PO["policy_outputs"]
            VO["value_outputs"]
        end
        
        subgraph "Training Components"
            SB["state_buffer[]"]
            AB["action_buffer[]"]
            RB["reward_buffer[]"]
            DR["discounted_rewards"]
            ADV["advantages = R - V(s)"]
        end
        
        subgraph "Loss Functions"
            AL["actor_loss = pg_loss + reg_loss"]
            CL["critic_loss = mse_loss + reg_loss"]
            PGL["pg_loss = cross_entropy_loss"]
            MSE["mean_square_loss"]
        end
        
        subgraph "Gradients & Updates"
            AG["actor_gradients"]
            CG["critic_gradients"]
            CLIP["clip_by_norm(grad, max_gradient)"]
            TO["train_op"]
        end
    end
    
    AN --> PO
    CN --> VO
    
    SB --> DR
    AB --> PGL
    RB --> DR
    DR --> ADV
    VO --> ADV
    
    PGL --> AL
    MSE --> CL
    
    AL --> AG
    CL --> CG
    AG --> CLIP
    CG --> CLIP
    CLIP --> TO
    
    ADV --> AG
```

Sources: [rl/pg_actor_critic.py:5-236]()

## Core Components

### PolicyGradientActorCritic Class

The main class `PolicyGradientActorCritic` implements the complete Actor-Critic algorithm with the following key components:

| Component | Type | Purpose |
|-----------|------|---------|
| `actor_network` | Neural Network | Outputs action probability distributions |
| `critic_network` | Neural Network | Estimates state values V(s) |
| `state_buffer` | List | Stores states from current episode |
| `action_buffer` | List | Stores taken actions from current episode |
| `reward_buffer` | List | Stores received rewards from current episode |

The class constructor requires both network functions and training hyperparameters [rl/pg_actor_critic.py:7-20]():

```python
def __init__(self, session, optimizer, actor_network, critic_network, 
             state_dim, num_actions, init_exp=0.1, final_exp=0.0, 
             anneal_steps=1000, discount_factor=0.99, reg_param=0.001, 
             max_gradient=5, summary_writer=None, summary_every=100)
```

Sources: [rl/pg_actor_critic.py:5-64]()

### Network Architecture

The implementation creates separate TensorFlow variable scopes for the actor and critic networks [rl/pg_actor_critic.py:81-84]():

- **Actor Network**: Outputs action logits through `policy_outputs` 
- **Critic Network**: Outputs state value estimates through `value_outputs`

Both networks are reused during training for gradient computation [rl/pg_actor_critic.py:102-107]().

Sources: [rl/pg_actor_critic.py:72-95]()

### Rollout Buffer System

The algorithm uses three synchronized buffers to store episode trajectories:

- `state_buffer`: Stores environment states
- `action_buffer`: Stores selected actions  
- `reward_buffer`: Stores received rewards

Data is stored via `storeRollout()` [rl/pg_actor_critic.py:227-230]() and cleared after each update via `cleanUp()` [rl/pg_actor_critic.py:232-235]().

Sources: [rl/pg_actor_critic.py:47-50](), [rl/pg_actor_critic.py:227-235]()

## Training Process

### Action Selection and Exploration

The algorithm uses epsilon-greedy exploration combined with policy sampling [rl/pg_actor_critic.py:158-178]():

```mermaid
graph TD
    subgraph "sampleAction Method"
        RS["random.random()"]
        EPS["exploration threshold"]
        RA["random.randint(0, num_actions-1)"]
        
        AS["action_scores = session.run(policy_outputs)"]
        SM["softmax(action_scores)"]
        MN["np.random.multinomial(1, action_probs)"]
        AM["np.argmax(multinomial_result)"]
    end
    
    RS --> EPS
    EPS -->|"< exploration"| RA
    EPS -->|">= exploration"| AS
    AS --> SM
    SM --> MN
    MN --> AM
```

The exploration probability is annealed linearly from `init_exp` to `final_exp` over `anneal_steps` training iterations [rl/pg_actor_critic.py:223-225]().

Sources: [rl/pg_actor_critic.py:158-178](), [rl/pg_actor_critic.py:223-225]()

### Model Updates and Loss Computation

The training process occurs in `updateModel()` [rl/pg_actor_critic.py:180-221]():

### Training Flow Diagram

```mermaid
graph TD
    subgraph "Training Update Process"
        RB["reward_buffer"]
        DR["compute discounted_rewards"]
        
        subgraph "Actor Updates"
            CE["cross_entropy_loss"]
            REG_A["actor_reg_loss"]
            AL["actor_loss = pg_loss + reg_param * reg_loss"]
            AG["actor_gradients"]
            ADV["advantages = discounted_rewards - estimated_values"]
        end
        
        subgraph "Critic Updates"
            MSE["mean_square_loss = (rewards - values)²"]
            REG_C["critic_reg_loss"]
            CL["critic_loss = mse_loss + reg_param * reg_loss"]
            CG["critic_gradients"]
        end
        
        subgraph "Gradient Processing"
            CONCAT["gradients = actor_gradients + critic_gradients"]
            CLIP["clip_by_norm(grad, max_gradient)"]
            APPLY["optimizer.apply_gradients()"]
        end
    end
    
    RB --> DR
    DR --> CE
    DR --> MSE
    DR --> ADV
    
    CE --> AL
    REG_A --> AL
    AL --> AG
    ADV --> AG
    
    MSE --> CL
    REG_C --> CL
    CL --> CG
    
    AG --> CONCAT
    CG --> CONCAT
    CONCAT --> CLIP
    CLIP --> APPLY
```

Sources: [rl/pg_actor_critic.py:180-221]()

### Advantage Computation

The advantage function is computed as the temporal difference error [rl/pg_actor_critic.py:117]():

```
advantages = discounted_rewards - estimated_values
```

This advantage is used to scale the policy gradients, providing a baseline that reduces variance in the gradient estimates [rl/pg_actor_critic.py:119-121]().

Sources: [rl/pg_actor_critic.py:116-121]()

### Loss Functions

The algorithm optimizes two separate loss functions:

**Actor Loss** [rl/pg_actor_critic.py:109-112]():
- Primary: Cross-entropy loss between policy and taken actions
- Regularization: L2 penalty on actor network weights
- Scaling: Gradients multiplied by computed advantages

**Critic Loss** [rl/pg_actor_critic.py:124-126]():
- Primary: Mean squared error between predicted and actual returns
- Regularization: L2 penalty on critic network weights

Sources: [rl/pg_actor_critic.py:108-127]()

## Implementation Details

### Gradient Clipping and Regularization

All gradients are clipped by norm to prevent exploding gradients [rl/pg_actor_critic.py:133-136]():

```python
self.gradients[i] = (tf.clip_by_norm(grad, self.max_gradient), var)
```

L2 regularization is applied to both networks with weight `reg_param` [rl/pg_actor_critic.py:111](), [rl/pg_actor_critic.py:125]().

Sources: [rl/pg_actor_critic.py:132-136](), [rl/pg_actor_critic.py:111](), [rl/pg_actor_critic.py:125]()

### TensorBoard Integration

The implementation includes comprehensive logging for training visualization [rl/pg_actor_critic.py:139-149]():

- Gradient histograms for all trainable variables
- Loss values for both actor and critic
- Estimated value distributions
- Combined regularization losses

Sources: [rl/pg_actor_critic.py:138-155]()

### Session Management

The class manages TensorFlow session lifecycle including variable initialization [rl/pg_actor_critic.py:54-58]() and model reset functionality [rl/pg_actor_critic.py:65-70]().

Sources: [rl/pg_actor_critic.py:52-70]()

---

# Page: Neural Q-Learning (DQN/DDQN)

# Neural Q-Learning (DQN/DDQN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl/__init__.py](rl/__init__.py)
- [rl/neural_q_learner.py](rl/neural_q_learner.py)
- [rl/replay_buffer.py](rl/replay_buffer.py)

</details>



This document covers the neural Q-learning implementation in the TensorFlow-Reinforce framework, specifically the `NeuralQLearner` class that implements both Deep Q-Networks (DQN) and Double Deep Q-Networks (DDQN) algorithms. This implementation provides value-based reinforcement learning for discrete action spaces using neural function approximation with experience replay and target networks.

For tabular Q-learning without neural approximation, see [Tabular Q-Learning](#2.5). For policy-based methods, see [REINFORCE Policy Gradient](#2.1) and [Actor-Critic Methods](#2.2).

## Architecture Overview

The neural Q-learning implementation consists of several interconnected components that work together to implement the DQN/DDQN algorithm:

### Core System Architecture

```mermaid
graph TB
    subgraph "NeuralQLearner Class Structure"
        NQL["NeuralQLearner<br/>rl/neural_q_learner.py"]
        
        subgraph "Network Components"
            QNet["Q Network<br/>q_network(states)"]
            TargetNet["Target Network<br/>target_network(next_states)"]
        end
        
        subgraph "Experience Management"
            ReplayBuf["ReplayBuffer<br/>rl/replay_buffer.py<br/>deque-based storage"]
            Experience["Experience Tuple<br/>(state, action, reward, next_state, done)"]
        end
        
        subgraph "Action Selection"
            EpsilonGreedy["eGreedyAction()<br/>exploration vs exploitation"]
            ActionPred["predicted_actions<br/>argmax(Q-values)"]
        end
        
        subgraph "Learning Components"
            TDLoss["Temporal Difference Loss<br/>td_loss"]
            TargetUpdate["Target Network Update<br/>target_network_update"]
            Optimizer["TensorFlow Optimizer<br/>RMSProp/Adam"]
        end
    end
    
    NQL --> QNet
    NQL --> TargetNet
    NQL --> ReplayBuf
    NQL --> EpsilonGreedy
    
    ReplayBuf --> Experience
    EpsilonGreedy --> ActionPred
    QNet --> ActionPred
    
    QNet --> TDLoss
    TargetNet --> TDLoss
    TDLoss --> Optimizer
    Optimizer --> TargetUpdate
```

**Sources:** [rl/neural_q_learner.py:6-220](), [rl/replay_buffer.py:4-35]()

### DQN vs DDQN Implementation Differences

The implementation supports both standard DQN and Double DQN through the `double_q_learning` parameter:

| Feature | DQN Implementation | DDQN Implementation |
|---------|-------------------|---------------------|
| Action Selection | Target network selects and evaluates | Q network selects, target network evaluates |
| Overestimation Bias | Present due to max operator | Reduced through decoupled selection/evaluation |
| Code Branch | [rl/neural_q_learner.py:101-108]() | [rl/neural_q_learner.py:88-100]() |
| Target Computation | `max(target_outputs)` | `target_outputs * action_selection_mask` |

```mermaid
graph LR
    subgraph "DQN Target Value Computation"
        DQN_Next["next_states"]
        DQN_Target["target_network"]
        DQN_Max["tf.reduce_max"]
        DQN_Value["target_values"]
        
        DQN_Next --> DQN_Target
        DQN_Target --> DQN_Max
        DQN_Max --> DQN_Value
    end
    
    subgraph "DDQN Target Value Computation"
        DDQN_Next["next_states"]
        DDQN_Q["q_network<br/>(action selection)"]
        DDQN_Target["target_network<br/>(action evaluation)"]
        DDQN_Mask["action_selection_mask"]
        DDQN_Value["target_values"]
        
        DDQN_Next --> DDQN_Q
        DDQN_Next --> DDQN_Target
        DDQN_Q --> DDQN_Mask
        DDQN_Target --> DDQN_Value
        DDQN_Mask --> DDQN_Value
    end
```

**Sources:** [rl/neural_q_learner.py:88-108]()

## Key Components

### Neural Network Architecture

The `NeuralQLearner` class manages two identical neural networks with different update schedules:

```mermaid
graph TB
    subgraph "Network Variable Scopes"
        QScope["tf.variable_scope('q_network')<br/>Primary Q-function approximator"]
        TargetScope["tf.variable_scope('target_network')<br/>Stable target for TD learning"]
    end
    
    subgraph "Network Operations"
        States["self.states<br/>tf.placeholder(tf.float32)"]
        NextStates["self.next_states<br/>tf.placeholder(tf.float32)"]
        
        QOutputs["self.q_outputs<br/>Q-values for current states"]
        TargetOutputs["self.target_outputs<br/>Q-values for next states"]
        
        ActionScores["self.action_scores<br/>tf.identity(q_outputs)"]
        PredictedActions["self.predicted_actions<br/>tf.argmax(action_scores)"]
    end
    
    States --> QScope
    QScope --> QOutputs
    QOutputs --> ActionScores
    ActionScores --> PredictedActions
    
    NextStates --> TargetScope
    TargetScope --> TargetOutputs
```

**Sources:** [rl/neural_q_learner.py:70-82](), [rl/neural_q_learner.py:96-108]()

### Experience Replay Buffer

The `ReplayBuffer` class implements a circular buffer for storing and sampling experience tuples:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `add()` | Store experience tuple | [rl/replay_buffer.py:19-26]() |
| `getBatch()` | Random sampling | [rl/replay_buffer.py:12-14]() |
| `count()` | Current buffer size | [rl/replay_buffer.py:28-31]() |

```mermaid
graph LR
    subgraph "Experience Storage Flow"
        Env["Environment<br/>gym step()"]
        Store["storeExperience()<br/>neural_q_learner.py:158"]
        Buffer["ReplayBuffer.add()<br/>replay_buffer.py:19"]
        Deque["collections.deque<br/>circular buffer"]
        
        Env --> Store
        Store --> Buffer
        Buffer --> Deque
    end
    
    subgraph "Experience Sampling Flow"
        Update["updateModel()<br/>neural_q_learner.py:174"]
        Sample["getBatch()<br/>replay_buffer.py:12"]
        Batch["random.sample()<br/>uniform sampling"]
        Training["TD loss computation"]
        
        Update --> Sample
        Sample --> Batch
        Deque --> Batch
        Batch --> Training
    end
```

**Sources:** [rl/neural_q_learner.py:158-162](), [rl/replay_buffer.py:12-26]()

### Target Network Updates

The target network is updated using a soft update mechanism to maintain training stability:

```mermaid
graph TB
    subgraph "Target Network Update Mechanism"
        QVars["q_network_variables<br/>tf.get_collection(TRAINABLE_VARIABLES)"]
        TargetVars["target_network_variables<br/>tf.get_collection(TRAINABLE_VARIABLES)"]
        
        UpdateRate["target_update_rate<br/>default: 0.01"]
        UpdateOp["v_target.assign_sub()<br/>soft update operation"]
        GroupOp["tf.group(*update_ops)<br/>target_network_update"]
        
        QVars --> UpdateOp
        TargetVars --> UpdateOp
        UpdateRate --> UpdateOp
        UpdateOp --> GroupOp
    end
    
    subgraph "Update Formula"
        Formula["target = target - α * (target - source)<br/>equivalent to: target = (1-α) * target + α * source"]
    end
```

**Sources:** [rl/neural_q_learner.py:138-147]()

## Training Process

### Temporal Difference Learning

The core learning mechanism computes temporal difference errors and updates the Q-network:

```mermaid
graph TB
    subgraph "TD Loss Computation Flow"
        ActionMask["action_mask<br/>one-hot encoded actions"]
        QScores["action_scores<br/>Q-network outputs"]
        MaskedQ["masked_action_scores<br/>Q(s,a) for taken actions"]
        
        FutureRewards["future_rewards<br/>r + γ * max Q(s',a')"]
        TempDiff["temp_diff<br/>Q(s,a) - target"]
        TDLoss["td_loss<br/>mean squared error"]
        
        ActionMask --> MaskedQ
        QScores --> MaskedQ
        MaskedQ --> TempDiff
        FutureRewards --> TempDiff
        TempDiff --> TDLoss
    end
    
    subgraph "Loss Components"
        RegLoss["reg_loss<br/>L2 regularization"]
        TotalLoss["total_loss<br/>td_loss + reg_loss"]
        Gradients["clipped_gradients<br/>max_gradient: 5"]
        
        TDLoss --> TotalLoss
        RegLoss --> TotalLoss
        TotalLoss --> Gradients
    end
```

**Sources:** [rl/neural_q_learner.py:114-135]()

### Training Loop Integration

The `updateModel()` method orchestrates the complete training step:

| Step | Operation | Code Reference |
|------|-----------|----------------|
| 1. Check buffer size | `replay_buffer.count() < batch_size` | [rl/neural_q_learner.py:176]() |
| 2. Sample batch | `replay_buffer.getBatch()` | [rl/neural_q_learner.py:179]() |
| 3. Prepare arrays | State/action/reward arrays | [rl/neural_q_learner.py:180-194]() |
| 4. Run training op | `session.run([loss, train_op])` | [rl/neural_q_learner.py:199-209]() |
| 5. Update target | `session.run(target_network_update)` | [rl/neural_q_learner.py:212]() |
| 6. Anneal exploration | `annealExploration()` | [rl/neural_q_learner.py:218]() |

**Sources:** [rl/neural_q_learner.py:174-219]()

## Configuration Parameters

The `NeuralQLearner` constructor accepts numerous hyperparameters for fine-tuning:

| Parameter Category | Parameters | Default Values |
|-------------------|------------|----------------|
| **Exploration** | `init_exp`, `final_exp`, `anneal_steps` | 0.5, 0.1, 10000 |
| **Experience Replay** | `replay_buffer_size`, `store_replay_every` | 10000, 5 |
| **Learning** | `batch_size`, `discount_factor` | 32, 0.9 |
| **Network Updates** | `target_update_rate`, `max_gradient` | 0.01, 5 |
| **Algorithm Variant** | `double_q_learning` | False |

**Sources:** [rl/neural_q_learner.py:8-25]()

### Exploration Strategy

The implementation uses ε-greedy exploration with linear annealing:

```mermaid
graph LR
    subgraph "Epsilon-Greedy Action Selection"
        ExploreCheck["random.random() < exploration"]
        RandomAction["random.randint(0, num_actions-1)"]
        GreedyAction["session.run(predicted_actions)"]
        
        ExploreCheck -->|"True"| RandomAction
        ExploreCheck -->|"False"| GreedyAction
    end
    
    subgraph "Exploration Annealing"
        TrainIter["train_iteration"]
        AnnealSteps["anneal_steps"]
        Ratio["max((anneal_steps - iter) / anneal_steps, 0)"]
        NewExploration["(init_exp - final_exp) * ratio + final_exp"]
        
        TrainIter --> Ratio
        AnnealSteps --> Ratio
        Ratio --> NewExploration
    end
```

**Sources:** [rl/neural_q_learner.py:164-172]()

---

# Page: Deep Deterministic Policy Gradient (DDPG)

# Deep Deterministic Policy Gradient (DDPG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl/__init__.py](rl/__init__.py)
- [rl/pg_ddpg.py](rl/pg_ddpg.py)
- [rl/replay_buffer.py](rl/replay_buffer.py)

</details>



## Purpose and Scope

This document covers the Deep Deterministic Policy Gradient (DDPG) algorithm implementation for continuous control tasks. DDPG combines the actor-critic approach with deep neural networks to handle environments with continuous action spaces. For discrete action space algorithms, see [Neural Q-Learning (DQN/DDQN)](#2.3) and [Tabular Q-Learning](#2.5). For other policy gradient methods with discrete actions, see [REINFORCE Policy Gradient](#2.1) and [Actor-Critic Methods](#2.2).

The DDPG implementation is designed specifically for continuous control problems where actions are real-valued vectors rather than discrete choices. It uses an off-policy approach with experience replay and target networks for stable learning.

## Algorithm Overview

DDPG is an actor-critic algorithm that maintains four neural networks: an actor network, a critic network, and corresponding target networks. The actor network learns a deterministic policy that maps states to actions, while the critic network learns the Q-function to evaluate state-action pairs. Target networks provide stable learning targets and are updated slowly using soft updates.

### Key Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Actor Network | Maps states to deterministic actions | `self.actor_network` in variable scope `"actor_network"` |
| Critic Network | Evaluates Q-values for state-action pairs | `self.critic_network` in variable scope `"critic_network"` |
| Target Actor | Provides stable policy targets | Variable scope `"target_actor_network"` |
| Target Critic | Provides stable Q-value targets | Variable scope `"target_critic_network"` |
| Experience Replay | Stores and samples past experiences | `ReplayBuffer` instance |
| OU Noise | Exploration noise for continuous actions | Ornstein-Uhlenbeck process |

Sources: [rl/pg_ddpg.py:6-248]()

## DDPG Architecture Components

```mermaid
graph TB
    subgraph "DeepDeterministicPolicyGradient Class"
        INIT["__init__()"]
        CREATE_VARS["create_variables()"]
        SAMPLE["sampleAction()"]
        UPDATE["updateModel()"]
        STORE["storeExperience()"]
    end
    
    subgraph "Network Components"
        ACTOR["actor_network"]
        CRITIC["critic_network"]
        TARGET_ACTOR["target_actor_network"]
        TARGET_CRITIC["target_critic_network"]
    end
    
    subgraph "Supporting Systems"
        REPLAY["ReplayBuffer"]
        NOISE["OU Noise Process"]
        OPTIMIZER["TensorFlow Optimizer"]
        SESSION["TensorFlow Session"]
    end
    
    subgraph "TensorFlow Variables"
        STATES["self.states"]
        ACTIONS["self.action"]
        NEXT_STATES["self.next_states"]
        REWARDS["self.rewards"]
        POLICY_OUTPUTS["self.policy_outputs"]
        VALUE_OUTPUTS["self.value_outputs"]
    end
    
    INIT --> CREATE_VARS
    CREATE_VARS --> ACTOR
    CREATE_VARS --> CRITIC
    CREATE_VARS --> TARGET_ACTOR
    CREATE_VARS --> TARGET_CRITIC
    CREATE_VARS --> STATES
    CREATE_VARS --> ACTIONS
    CREATE_VARS --> POLICY_OUTPUTS
    CREATE_VARS --> VALUE_OUTPUTS
    
    SAMPLE --> ACTOR
    SAMPLE --> NOISE
    UPDATE --> REPLAY
    UPDATE --> CRITIC
    UPDATE --> TARGET_ACTOR
    UPDATE --> TARGET_CRITIC
    STORE --> REPLAY
    
    INIT --> REPLAY
    INIT --> OPTIMIZER
    INIT --> SESSION
```

Sources: [rl/pg_ddpg.py:6-67](), [rl/pg_ddpg.py:68-174]()

## Network Architecture and Data Flow

```mermaid
graph TD
    subgraph "Input Layer"
        STATE["State Input<br/>self.states<br/>shape: (None, state_dim)"]
        ACTION_INPUT["Action Input<br/>self.action<br/>shape: (None, action_dim)"]
    end
    
    subgraph "Actor Network Path"
        ACTOR_NET["actor_network()<br/>scope: 'actor_network'"]
        POLICY_OUT["self.policy_outputs<br/>Deterministic Actions"]
        PREDICTED["self.predicted_actions"]
    end
    
    subgraph "Critic Network Path"
        CRITIC_NET["critic_network()<br/>scope: 'critic_network'"]
        VALUE_OUT["self.value_outputs<br/>Q-values"]
        ACTION_GRAD["self.action_gradients<br/>∇_a Q(s,a)"]
    end
    
    subgraph "Target Networks"
        TARGET_ACTOR_NET["target_actor_network()<br/>scope: 'target_actor_network'"]
        TARGET_CRITIC_NET["target_critic_network()<br/>scope: 'target_critic_network'"]
        TARGET_OUT["self.target_critic_outputs"]
    end
    
    subgraph "Training Targets"
        NEXT_STATES["self.next_states"]
        REWARDS["self.rewards"]
        FUTURE_REWARDS["self.future_rewards<br/>r + γ * Q'(s', μ'(s'))"]
    end
    
    STATE --> ACTOR_NET
    ACTOR_NET --> POLICY_OUT
    POLICY_OUT --> PREDICTED
    
    STATE --> CRITIC_NET
    ACTION_INPUT --> CRITIC_NET
    CRITIC_NET --> VALUE_OUT
    VALUE_OUT --> ACTION_GRAD
    
    NEXT_STATES --> TARGET_ACTOR_NET
    TARGET_ACTOR_NET --> TARGET_CRITIC_NET
    TARGET_CRITIC_NET --> TARGET_OUT
    REWARDS --> FUTURE_REWARDS
    TARGET_OUT --> FUTURE_REWARDS
```

Sources: [rl/pg_ddpg.py:68-110](), [rl/pg_ddpg.py:76-89](), [rl/pg_ddpg.py:94-109]()

## Training Process

The DDPG training process involves several coordinated steps that update both the actor and critic networks using experiences from the replay buffer.

### Training Loop Flow

```mermaid
graph TD
    START["Start Training Iteration"]
    
    subgraph "Experience Sampling"
        CHECK_BUFFER["Check Buffer Size<br/>replay_buffer.count() >= batch_size"]
        SAMPLE_BATCH["Get Batch<br/>replay_buffer.getBatch(batch_size)"]
        PREPARE_DATA["Prepare Training Data<br/>states, actions, rewards, next_states"]
    end
    
    subgraph "Forward Pass"
        COMPUTE_POLICY["Compute Policy Actions<br/>policy_outs = session.run(policy_outputs)"]
        COMPUTE_GRADS["Compute Action Gradients<br/>action_grads = session.run(action_gradients)"]
    end
    
    subgraph "Network Updates"
        UPDATE_NETWORKS["Apply Gradients<br/>session.run(train_op)"]
        UPDATE_TARGETS["Soft Update Target Networks<br/>session.run(target_network_update)"]
    end
    
    subgraph "Monitoring"
        CALC_SUMMARIES["Calculate Summaries<br/>train_iteration % summary_every == 0"]
        WRITE_SUMMARIES["Write TensorBoard Summaries"]
    end
    
    START --> CHECK_BUFFER
    CHECK_BUFFER -->|"Buffer too small"| END["Return Early"]
    CHECK_BUFFER -->|"Sufficient data"| SAMPLE_BATCH
    SAMPLE_BATCH --> PREPARE_DATA
    PREPARE_DATA --> COMPUTE_POLICY
    COMPUTE_POLICY --> COMPUTE_GRADS
    COMPUTE_GRADS --> UPDATE_NETWORKS
    UPDATE_NETWORKS --> UPDATE_TARGETS
    UPDATE_TARGETS --> CALC_SUMMARIES
    CALC_SUMMARIES --> WRITE_SUMMARIES
    WRITE_SUMMARIES --> END
```

Sources: [rl/pg_ddpg.py:186-242]()

### Loss Functions and Gradients

The DDPG algorithm uses two different loss functions for the actor and critic networks:

**Critic Loss**: Mean squared error between predicted Q-values and target Q-values, with L2 regularization:
- Temporal difference error: `self.temp_diff = self.value_outputs[:,0] - self.future_rewards`
- MSE loss: `self.mean_square_loss = tf.reduce_mean(tf.square(self.temp_diff))`
- Regularization: `self.critic_reg_loss = tf.reduce_sum([tf.reduce_sum(tf.square(x)) for x in critic_network_variables])`
- Total critic loss: `self.critic_loss = self.mean_square_loss + self.reg_param * self.critic_reg_loss`

**Actor Gradients**: Policy gradient using the deterministic policy gradient theorem:
- Action gradients from critic: `self.action_gradients = tf.gradients(self.value_outputs, self.action)[0]`
- Actor policy gradients: `tf.gradients(self.policy_outputs, actor_network_variables, -self.q_action_grad)`

Sources: [rl/pg_ddpg.py:112-148]()

## Key Parameters

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `batch_size` | 32 | Number of experiences per training batch |
| `replay_buffer_size` | 1,000,000 | Maximum number of stored experiences |
| `discount_factor` | 0.99 | Discount factor (γ) for future rewards |
| `target_update_rate` | 0.01 | Soft update rate (τ) for target networks |
| `reg_param` | 0.01 | L2 regularization weight for critic |
| `max_gradient` | 5 | Maximum gradient norm for clipping |
| `noise_sigma` | 0.20 | Standard deviation for OU noise |
| `noise_theta` | 0.15 | Mean reversion rate for OU noise |

Sources: [rl/pg_ddpg.py:8-24]()

## Ornstein-Uhlenbeck Exploration Noise

DDPG uses Ornstein-Uhlenbeck (OU) noise for exploration in continuous action spaces. This provides temporally correlated noise that is more suitable for physical control tasks than uncorrelated Gaussian noise.

The OU noise process is implemented as:
- `self.noise_var = tf.Variable(tf.zeros([1, action_dim]))`
- `noise_random = tf.random_normal([1, action_dim], stddev=noise_sigma)`
- `self.noise = self.noise_var.assign_sub((noise_theta) * self.noise_var - noise_random)`

The noise is added to actions during exploration: `policy_outs + ou_noise if exploration else policy_outs`

Sources: [rl/pg_ddpg.py:45-48](), [rl/pg_ddpg.py:175-184]()

## Experience Replay Integration

DDPG uses experience replay through the `ReplayBuffer` class to store and sample past experiences for off-policy learning:

### Replay Buffer Operations

```mermaid
graph LR
    subgraph "Experience Storage"
        ENV_STEP["Environment Step<br/>(state, action, reward, next_state, done)"]
        STORE_EXP["storeExperience()<br/>Add to buffer every store_replay_every steps"]
        BUFFER["ReplayBuffer<br/>Fixed-size circular buffer"]
    end
    
    subgraph "Training Sampling"
        CHECK_SIZE["Check buffer.count() >= batch_size"]
        GET_BATCH["buffer.getBatch(batch_size)"]
        RANDOM_SAMPLE["Random sampling without replacement"]
    end
    
    ENV_STEP --> STORE_EXP
    STORE_EXP --> BUFFER
    BUFFER --> CHECK_SIZE
    CHECK_SIZE --> GET_BATCH
    GET_BATCH --> RANDOM_SAMPLE
```

The replay buffer stores experiences as tuples: `(state, action, reward, next_state, done)` and provides random sampling for breaking temporal correlations in the training data.

Sources: [rl/pg_ddpg.py:243-248](), [rl/replay_buffer.py:4-35]()

## Target Network Updates

DDPG uses soft updates for target networks to provide stable learning targets. Instead of copying weights directly, target networks are updated gradually:

Target update formula: `target = (1-τ) * target + τ * source`

Implementation:
- `update_op = v_target.assign_sub(self.target_update_rate * (v_target - v_source))`
- Applied to both actor and critic target networks
- Update rate controlled by `target_update_rate` parameter (typically 0.01)

This approach provides more stable learning compared to hard updates used in DQN.

Sources: [rl/pg_ddpg.py:149-171]()

## Usage Pattern

The typical usage pattern for DDPG involves:

1. **Initialization**: Create DDPG instance with actor/critic networks, session, and optimizer
2. **Action Selection**: Use `sampleAction(states, exploration=True)` during training
3. **Experience Storage**: Call `storeExperience(state, action, reward, next_state, done)` after each step
4. **Training**: Call `updateModel()` to perform gradient updates using replay buffer
5. **Evaluation**: Use `sampleAction(states, exploration=False)` for deterministic policy evaluation

The algorithm is specifically designed for continuous control tasks and is commonly used with MuJoCo physics simulation environments.

Sources: [rl/pg_ddpg.py:175-248]()

---

# Page: Tabular Q-Learning

# Tabular Q-Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl/tabular_q_learner.py](rl/tabular_q_learner.py)

</details>



This document covers the tabular Q-learning implementation in the TensorFlow-Reinforce framework. Tabular Q-learning is a model-free reinforcement learning algorithm that maintains explicit Q-values for all state-action pairs in a lookup table, making it suitable for problems with discrete and relatively small state-action spaces.

For neural network-based Q-learning approaches that handle larger state spaces, see [Neural Q-Learning (DQN/DDQN)](#2.3). For practical usage examples with the CartPole environment, see [Q-Learning CartPole Tutorial](#3.1).

## Algorithm Overview

Tabular Q-learning learns optimal action-value functions by iteratively updating Q-values stored in a table. Unlike deep Q-learning approaches, this implementation assumes both states and actions are discrete and enumerable, allowing direct indexing into a Q-table.

The algorithm combines temporal difference learning with epsilon-greedy exploration to balance exploitation of learned knowledge with exploration of new state-action pairs.

```mermaid
graph TD
    subgraph "Tabular Q-Learning Process"
        State["Current State (s)"]
        QTable["Q-Table\n[state_dim × num_actions]"]
        EpsilonGreedy["ε-greedy Action Selection"]
        Action["Selected Action (a)"]
        Environment["Environment Step"]
        Reward["Reward (r)"]
        NextState["Next State (s')"]
        QUpdate["Q-Value Update\nQ(s,a) ← Q(s,a) + α[r + γ max Q(s',a') - Q(s,a)]"]
        ExplorationDecay["Exploration Annealing"]
    end
    
    State --> QTable
    QTable --> EpsilonGreedy
    EpsilonGreedy --> Action
    Action --> Environment
    Environment --> Reward
    Environment --> NextState
    Reward --> QUpdate
    NextState --> QUpdate
    QUpdate --> QTable
    QUpdate --> ExplorationDecay
    ExplorationDecay --> EpsilonGreedy
    NextState --> State
```

**Tabular Q-Learning Algorithm Flow**

Sources: [rl/tabular_q_learner.py:1-62]()

## QLearner Class Architecture

The `QLearner` class implements the core tabular Q-learning algorithm with configurable hyperparameters and built-in exploration management.

```mermaid
graph TB
    subgraph "QLearner Class Structure"
        QLearner["QLearner"]
        
        subgraph "Initialization Parameters"
            StateDim["state_dim\nNumber of discrete states"]
            NumActions["num_actions\nNumber of possible actions"]
            InitExp["init_exp\nInitial exploration probability"]
            FinalExp["final_exp\nFinal exploration probability"]
            AnnealSteps["anneal_steps\nSteps for exploration decay"]
            Alpha["alpha\nLearning rate (0.2)"]
            DiscountFactor["discount_factor\nFuture reward discount (0.9)"]
        end
        
        subgraph "Core Methods"
            InitializeState["initializeState(state)\nSet initial state and action"]
            EGreedyAction["eGreedyAction(state)\nε-greedy action selection"]
            UpdateModel["updateModel(state, reward)\nQ-value update and learning"]
            AnnealExploration["annealExploration()\nDecay exploration rate"]
        end
        
        subgraph "Internal State"
            QTable["qtable\nnp.array[state_dim, num_actions]"]
            TrainIteration["train_iteration\nTraining step counter"]
            Exploration["exploration\nCurrent ε value"]
            CurrentState["state\nCurrent agent state"]
            CurrentAction["action\nCurrent agent action"]
        end
    end
    
    QLearner --> StateDim
    QLearner --> NumActions
    QLearner --> InitExp
    QLearner --> Alpha
    
    InitializeState --> QTable
    EGreedyAction --> QTable
    EGreedyAction --> Exploration
    UpdateModel --> QTable
    UpdateModel --> AnnealExploration
    AnnealExploration --> Exploration
```

**QLearner Class Component Relationships**

Sources: [rl/tabular_q_learner.py:6-31]()

## Q-Table Structure and Initialization

The Q-table is implemented as a 2D NumPy array where each element `qtable[state][action]` represents the expected cumulative reward for taking action `action` in state `state`.

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| **Shape** | `(state_dim, num_actions)` | Accommodates all state-action pairs |
| **Initialization** | `np.random.uniform(low=-1, high=1)` | Random initialization to break symmetry |
| **Access Pattern** | `qtable[state].argsort()[-1]` | Find best action for given state |
| **Update Rule** | Direct indexing: `qtable[state, action] = ...` | Efficient Q-value updates |

The initialization uses uniform random values between -1 and 1 to provide initial Q-value estimates and encourage exploration during early training phases.

Sources: [rl/tabular_q_learner.py:30](), [rl/tabular_q_learner.py:34](), [rl/tabular_q_learner.py:42]()

## Action Selection Strategy

The `eGreedyAction` method implements epsilon-greedy exploration, balancing exploitation of learned Q-values with random exploration.

```mermaid
graph LR
    subgraph "Epsilon-Greedy Action Selection"
        RandomCheck["random.random() < exploration"]
        RandomAction["Random Action\nrandom.randint(0, num_actions-1)"]
        GreedyAction["Greedy Action\nqtable[state].argsort()[-1]"]
        ActionOutput["Selected Action"]
    end
    
    RandomCheck -->|"True (explore)"| RandomAction
    RandomCheck -->|"False (exploit)"| GreedyAction
    RandomAction --> ActionOutput
    GreedyAction --> ActionOutput
```

**Epsilon-Greedy Decision Process**

The exploration probability starts at `init_exp` and linearly decays to `final_exp` over `anneal_steps` training iterations, implemented in the `annealExploration` method.

Sources: [rl/tabular_q_learner.py:37-43](), [rl/tabular_q_learner.py:59-61]()

## Learning Process and Updates

The `updateModel` method performs the core Q-learning update using the temporal difference learning rule. This method combines action selection, Q-value updates, and state transitions in a single operation.

### Q-Learning Update Rule

The implementation uses the standard Q-learning update formula:

```
Q(s,a) ← (1-α) * Q(s,a) + α * [r + γ * max_a' Q(s',a')]
```

Where:
- `α` (alpha): Learning rate controlling update magnitude
- `r`: Immediate reward from environment
- `γ` (discount_factor): Future reward discount factor
- `s,a`: Current state-action pair
- `s'`: Next state

### Update Process Flow

| Step | Operation | Code Location |
|------|-----------|---------------|
| **1. Action Selection** | Choose next action using ε-greedy | [rl/tabular_q_learner.py:47]() |
| **2. Counter Increment** | Update training iteration counter | [rl/tabular_q_learner.py:49]() |
| **3. Exploration Decay** | Anneal exploration probability | [rl/tabular_q_learner.py:50]() |
| **4. Q-Value Update** | Apply temporal difference update | [rl/tabular_q_learner.py:51]() |
| **5. State Transition** | Update current state and action | [rl/tabular_q_learner.py:53-54]() |

Sources: [rl/tabular_q_learner.py:46-56]()

## Exploration Annealing

The `annealExploration` method implements linear decay of the exploration rate to gradually shift from exploration to exploitation during training.

```mermaid
graph TD
    subgraph "Exploration Annealing Process"
        TrainIteration["train_iteration"]
        AnnealSteps["anneal_steps"]
        Ratio["ratio = max((anneal_steps - train_iteration) / anneal_steps, 0)"]
        NewExploration["exploration = (init_exp - final_exp) * ratio + final_exp"]
        
        InitExp["init_exp\nInitial exploration (0.5)"]
        FinalExp["final_exp\nFinal exploration (0.0)"]
    end
    
    TrainIteration --> Ratio
    AnnealSteps --> Ratio
    Ratio --> NewExploration
    InitExp --> NewExploration
    FinalExp --> NewExploration
```

**Linear Exploration Decay Schedule**

The annealing ensures exploration probability decreases linearly from `init_exp` to `final_exp` over the specified number of training steps, with the ratio clamped to prevent negative values.

Sources: [rl/tabular_q_learner.py:59-61]()

## Usage Characteristics

The tabular Q-learning implementation is optimized for:

- **Discrete State Spaces**: States must be enumerable integers from 0 to `state_dim-1`
- **Discrete Action Spaces**: Actions must be enumerable integers from 0 to `num_actions-1`  
- **Small-Scale Problems**: Memory usage scales as O(state_dim × num_actions)
- **Exact Value Functions**: No function approximation errors unlike neural approaches

For environments requiring state discretization or continuous action spaces, consider the neural Q-learning approaches documented in [Neural Q-Learning (DQN/DDQN)](#2.3).

Sources: [rl/tabular_q_learner.py:1-62]()

---

# Page: Training Examples and Usage

# Training Examples and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_cem_cartpole.py](run_cem_cartpole.py)
- [run_ql_cartpole.py](run_ql_cartpole.py)

</details>



This document provides an overview of the training scripts that demonstrate practical usage of the reinforcement learning algorithms implemented in the tensorflow-reinforce framework. These scripts serve as complete examples showing how to integrate the core algorithm implementations with OpenAI Gym environments for end-to-end training workflows.

For detailed information about the specific algorithm implementations, see [Core Algorithm Implementations](#2). For step-by-step tutorials of individual scripts, see the subsections [Q-Learning CartPole Tutorial](#3.1), [CartPole Algorithm Comparison](#3.2), and [Advanced Environment Examples](#3.3).

## Training Script Architecture

The training scripts follow a consistent architectural pattern that integrates algorithm classes with environment interfaces and training loops.

### Script-Algorithm-Environment Integration Flow

```mermaid
graph TD
    subgraph "Training Scripts Layer"
        runQLCart["run_ql_cartpole.py"]
        runCEMCart["run_cem_cartpole.py"]
        runDQNCart["run_dqn_cartpole.py"]
        runREINCart["run_reinforce_cartpole.py"]
        runACActro["run_actor_critic_acrobot.py"]
        runDDPGMuj["run_ddpg_mujoco.py"]
    end
    
    subgraph "Algorithm Classes (rl/ module)"
        QLearner["QLearner"]
        NeuralQLearner["NeuralQLearner"]
        PolicyGradientREINFORCE["PolicyGradientREINFORCE"]
        PolicyGradientActorCritic["PolicyGradientActorCritic"]
        PolicyGradientDDPG["PolicyGradientDDPG"]
    end
    
    subgraph "Environment Interface"
        CartPoleEnv["gym.make('CartPole-v0')"]
        AcrobotEnv["gym.make('Acrobot-v1')"]
        MujocoEnv["gym.make('MuJoCo-*')"]
    end
    
    subgraph "Training Components"
        StateDiscretize["digitalizeState()"]
        EpisodeLoop["Episode Training Loop"]
        RewardTracking["episode_history deque"]
        ConvergenceCheck["mean_rewards >= threshold"]
    end
    
    runQLCart --> QLearner
    runQLCart --> CartPoleEnv
    runQLCart --> StateDiscretize
    
    runCEMCart --> CartPoleEnv
    runCEMCart --> EpisodeLoop
    
    runDQNCart --> NeuralQLearner
    runDQNCart --> CartPoleEnv
    
    runREINCart --> PolicyGradientREINFORCE
    runREINCart --> CartPoleEnv
    
    runACActro --> PolicyGradientActorCritic
    runACActro --> AcrobotEnv
    
    runDDPGMuj --> PolicyGradientDDPG
    runDDPGMuj --> MujocoEnv
    
    runQLCart --> EpisodeLoop
    runCEMCart --> RewardTracking
    runDQNCart --> EpisodeLoop
    runREINCart --> EpisodeLoop
    runACActro --> EpisodeLoop
    runDDPGMuj --> EpisodeLoop
    
    EpisodeLoop --> RewardTracking
    RewardTracking --> ConvergenceCheck
```

Sources: [README.md:10-18](), [run_ql_cartpole.py:1-66](), [run_cem_cartpole.py:1-57]()

## Algorithm-Environment Compatibility Matrix

The training scripts demonstrate specific algorithm-environment pairings based on action space requirements and algorithmic capabilities.

| Training Script | Algorithm Class | Environment | Action Space | State Space | Key Features |
|---|---|---|---|---|---|
| `run_ql_cartpole.py` | `QLearner` | CartPole-v0 | Discrete (2) | Continuous → Discretized | State digitization, tabular Q-table |
| `run_cem_cartpole.py` | Built-in CEM | CartPole-v0 | Discrete (2) | Continuous | Evolutionary optimization, no neural network |
| `run_dqn_cartpole.py` | `NeuralQLearner` | CartPole-v0 | Discrete (2) | Continuous | Deep Q-Network, experience replay |
| `run_reinforce_cartpole.py` | `PolicyGradientREINFORCE` | CartPole-v0 | Discrete (2) | Continuous | Monte Carlo policy gradient |
| `run_actor_critic_acrobot.py` | `PolicyGradientActorCritic` | Acrobot-v1 | Discrete (3) | Continuous | Actor-critic architecture |
| `run_ddpg_mujoco.py` | `PolicyGradientDDPG` | MuJoCo environments | Continuous | Continuous | Continuous control, noise injection |

Sources: [README.md:10-18]()

## Common Training Patterns

### Standard Training Loop Structure

All training scripts implement a consistent episode-based training loop with performance monitoring and convergence detection.

```mermaid
graph TD
    subgraph "Training Loop Pattern"
        InitEnv["env = gym.make(env_name)"]
        InitAgent["agent = AlgorithmClass(...)"]
        InitTracking["episode_history = deque(maxlen=100)"]
        
        subgraph "Episode Loop (MAX_EPISODES)"
            ResetEnv["observation = env.reset()"]
            ProcessState["state = process_observation(observation)"]
            InitAction["action = agent.initializeState(state)"]
            
            subgraph "Step Loop (MAX_STEPS)"
                EnvStep["observation, reward, done, _ = env.step(action)"]
                ProcessNewState["state = process_observation(observation)"]
                UpdateAgent["action = agent.updateModel(state, reward)"]
                CheckDone["if done: break"]
            end
            
            TrackReward["episode_history.append(total_rewards)"]
            CalcMean["mean_rewards = np.mean(episode_history)"]
            CheckConvergence["if mean_rewards >= threshold: break"]
        end
    end
    
    InitEnv --> InitAgent
    InitAgent --> InitTracking
    InitTracking --> ResetEnv
    
    ResetEnv --> ProcessState
    ProcessState --> InitAction
    InitAction --> EnvStep
    
    EnvStep --> ProcessNewState
    ProcessNewState --> UpdateAgent
    UpdateAgent --> CheckDone
    CheckDone --> EnvStep
    CheckDone --> TrackReward
    
    TrackReward --> CalcMean
    CalcMean --> CheckConvergence
    CheckConvergence --> ResetEnv
```

Sources: [run_ql_cartpole.py:23-65](), [run_cem_cartpole.py:26-56]()

### State Processing Variations

Different algorithms require different state preprocessing approaches, demonstrated across the training scripts.

```mermaid
graph LR
    subgraph "State Processing Strategies"
        RawState["Raw Observation\n(continuous values)"]
        
        subgraph "Tabular Q-Learning"
            Discretize["digitalizeState()\nBin continuous values"]
            StateID["Integer state ID\nfor Q-table indexing"]
        end
        
        subgraph "Neural Methods"
            DirectFeed["Direct observation\nto neural network"]
            NetworkInput["Continuous state vector"]
        end
        
        subgraph "CEM Method"
            PolicyInput["observation_to_action()\nDirect policy evaluation"]
            ActionOutput["Deterministic action selection"]
        end
    end
    
    RawState --> Discretize
    RawState --> DirectFeed
    RawState --> PolicyInput
    
    Discretize --> StateID
    DirectFeed --> NetworkInput
    PolicyInput --> ActionOutput
```

Sources: [run_ql_cartpole.py:15-16](), [run_ql_cartpole.py:32-35](), [run_cem_cartpole.py:9-13]()

## Training Script Implementation Details

### Q-Learning CartPole State Discretization

The `run_ql_cartpole.py` script demonstrates a complete state discretization approach for tabular Q-learning:

```mermaid
graph TD
    subgraph "State Discretization Process"
        ContObs["Continuous Observation\n[cart_pos, pole_angle, cart_vel, angle_rate]"]
        
        subgraph "Binning Configuration"
            CartPosBins["cart_position_bins\nnp.linspace(-2.4, 2.4, 11)"]
            PoleAngleBins["pole_angle_bins\nnp.linspace(-2, 2, 11)"]
            CartVelBins["cart_velocity_bins\nnp.linspace(-1, 1, 11)"]
            AngleRateBins["angle_rate_bins\nnp.linspace(-3.5, 3.5, 11)"]
        end
        
        subgraph "Digitization Process"
            DigitizeOp["np.digitize() for each dimension"]
            ConcatState["Concatenate digit indices"]
            StateID["digitalizeState()\nint(''.join(str(o) for o in observation))"]
        end
        
        QLTable["QLearner Q-table lookup\nstate_dim = 10^4"]
    end
    
    ContObs --> CartPosBins
    ContObs --> PoleAngleBins
    ContObs --> CartVelBins
    ContObs --> AngleRateBins
    
    CartPosBins --> DigitizeOp
    PoleAngleBins --> DigitizeOp
    CartVelBins --> DigitizeOp
    AngleRateBins --> DigitizeOp
    
    DigitizeOp --> ConcatState
    ConcatState --> StateID
    StateID --> QLTable
```

Sources: [run_ql_cartpole.py:10-16](), [run_ql_cartpole.py:32-36](), [run_ql_cartpole.py:18-21]()

### Cross-Entropy Method Implementation

The `run_cem_cartpole.py` script shows a parameter-space search approach without neural networks:

```mermaid
graph TD
    subgraph "CEM Training Process"
        InitTheta["theta_mean = zeros\ntheta_std = ones"]
        
        subgraph "Batch Sampling"
            SampleTheta["theta_sample = tile(theta_mean) +\ntile(theta_std) * randn()"]
            BatchSize["batch_size = 25 parameter vectors"]
        end
        
        subgraph "Evaluation Phase"
            ThetaRollout["theta_rollout(env, theta, MAX_STEPS)"]
            PolicyEval["observation_to_action(ob, theta)\nob.dot(W1) + b1 < 0"]
            RewardCollection["reward_sample for each theta"]
        end
        
        subgraph "Selection and Update"
            TopSelection["top_idx = argsort(-reward_sample)\ntop 20% performers"]
            UpdateDistribution["theta_mean = top_theta.mean()\ntheta_std = top_theta.std()"]
        end
    end
    
    InitTheta --> SampleTheta
    SampleTheta --> BatchSize
    BatchSize --> ThetaRollout
    ThetaRollout --> PolicyEval
    PolicyEval --> RewardCollection
    RewardCollection --> TopSelection
    TopSelection --> UpdateDistribution
    UpdateDistribution --> SampleTheta
```

Sources: [run_cem_cartpole.py:28-44](), [run_cem_cartpole.py:9-13](), [run_cem_cartpole.py:15-24]()

## Performance Monitoring and Convergence

All training scripts implement standardized performance tracking using rolling averages and convergence thresholds.

### Performance Tracking Pattern

| Component | Implementation | Purpose |
|---|---|---|
| Episode History | `deque(maxlen=100)` | Store recent episode rewards |
| Running Average | `np.mean(episode_history)` | Calculate performance over window |
| Convergence Threshold | `mean_rewards >= 195.0` | CartPole solving criterion |
| Progress Logging | Episode number, timesteps, rewards | Training monitoring |

The convergence check pattern appears consistently across scripts:

- Initialize: `episode_history = deque(maxlen=100)` [run_ql_cartpole.py:26]()
- Track: `episode_history.append(total_rewards)` [run_ql_cartpole.py:56]()
- Evaluate: `mean_rewards = np.mean(episode_history)` [run_ql_cartpole.py:57]()
- Converge: `if mean_rewards >= 195.0: break` [run_ql_cartpole.py:63-65]()

Sources: [run_ql_cartpole.py:26](), [run_ql_cartpole.py:56-65](), [run_cem_cartpole.py:36](), [run_cem_cartpole.py:47-56]()

---

# Page: Q-Learning CartPole Tutorial

# Q-Learning CartPole Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl/tabular_q_learner.py](rl/tabular_q_learner.py)
- [run_ql_cartpole.py](run_ql_cartpole.py)

</details>



## Purpose and Scope

This document provides a step-by-step walkthrough of the tabular Q-learning implementation for the CartPole-v0 environment. The tutorial demonstrates how to discretize continuous state spaces, implement the Q-learning algorithm using lookup tables, and train an agent to solve the CartPole balancing task. 

This tutorial focuses specifically on the tabular approach using the `QLearner` class. For neural network-based Q-learning approaches, see [Neural Q-Learning (DQN/DDQN)](#2.3). For comparisons with other CartPole algorithms, see [CartPole Algorithm Comparison](#3.2).

## State Discretization Strategy

The CartPole environment provides continuous state observations, but tabular Q-learning requires discrete states. The implementation uses a binning strategy to convert the 4-dimensional continuous state space into discrete state indices.

### Discretization Bins

The state space is discretized using predefined bins for each state component:

| State Component | Range | Number of Bins | Bin Array |
|---|---|---|---|
| Cart Position | [-2.4, 2.4] | 10 | `cart_position_bins` |
| Pole Angle | [-2, 2] | 10 | `pole_angle_bins` |  
| Cart Velocity | [-1, 1] | 10 | `cart_velocity_bins` |
| Angle Rate | [-3.5, 3.5] | 10 | `angle_rate_bins` |

### State Encoding Process

```mermaid
graph TD
    subgraph "State Discretization Pipeline"
        CONT_STATE["Continuous State<br/>[cart_pos, pole_angle, cart_vel, angle_rate]"]
        
        BIN1["np.digitize(cart_position, cart_position_bins)"]
        BIN2["np.digitize(pole_angle, pole_angle_bins)"]
        BIN3["np.digitize(cart_velocity, cart_velocity_bins)"]
        BIN4["np.digitize(angle_rate, angle_rate_bins)"]
        
        DIGIT_LIST["Discretized List<br/>[bin1, bin2, bin3, bin4]"]
        
        DIGITALIZE["digitalizeState(observation)<br/>Convert to string then int"]
        
        STATE_INT["Integer State Index<br/>Used for Q-table lookup"]
    end
    
    CONT_STATE --> BIN1
    CONT_STATE --> BIN2  
    CONT_STATE --> BIN3
    CONT_STATE --> BIN4
    
    BIN1 --> DIGIT_LIST
    BIN2 --> DIGIT_LIST
    BIN3 --> DIGIT_LIST
    BIN4 --> DIGIT_LIST
    
    DIGIT_LIST --> DIGITALIZE
    DIGITALIZE --> STATE_INT
```

The `digitalizeState()` function concatenates the discretized values into a single integer state identifier.

Sources: [run_ql_cartpole.py:10-16](), [run_ql_cartpole.py:32-35](), [run_ql_cartpole.py:44-47]()

## QLearner Implementation Overview

The `QLearner` class implements tabular Q-learning with epsilon-greedy exploration and linear exploration annealing.

### Core Architecture

```mermaid
graph TB
    subgraph "QLearner Class Architecture"
        INIT["__init__(state_dim, num_actions, ...)<br/>Initialize Q-table and parameters"]
        
        QTABLE["self.qtable<br/>np.array(state_dim, num_actions)<br/>Random initialization [-1, 1]"]
        
        INIT_STATE["initializeState(state)<br/>Set initial state and greedy action"]
        
        EGREEDY["eGreedyAction(state)<br/>Epsilon-greedy action selection"]
        
        UPDATE["updateModel(state, reward)<br/>Q-value update and exploration anneal"]
        
        ANNEAL["annealExploration()<br/>Linear exploration decay"]
    end
    
    INIT --> QTABLE
    INIT_STATE --> QTABLE
    EGREEDY --> QTABLE
    UPDATE --> QTABLE
    UPDATE --> EGREEDY
    UPDATE --> ANNEAL
```

### Key Parameters

| Parameter | Default Value | Purpose |
|---|---|---|
| `init_exp` | 0.5 | Initial exploration probability |
| `final_exp` | 0.0 | Final exploration probability |
| `anneal_steps` | 500 | Steps for exploration decay |
| `alpha` | 0.2 | Learning rate |
| `discount_factor` | 0.9 | Future reward discount |

Sources: [rl/tabular_q_learner.py:6-31]()

### Q-Learning Update Rule

The Q-table update follows the standard Q-learning equation implemented in `updateModel()`:

```
Q(s,a) ← (1-α) * Q(s,a) + α * (r + γ * max Q(s',a'))
```

Where the next state's best action is selected using `eGreedyAction()`.

Sources: [rl/tabular_q_learner.py:46-56]()

## Training Loop Architecture

The training script implements the standard reinforcement learning training loop with episode-based learning and performance tracking.

### Training Flow

```mermaid
graph TD
    subgraph "Training Loop (MAX_EPISODES=10000)"
        ENV_RESET["env.reset()<br/>Get initial observation"]
        
        STATE_DISC["digitalizeState()<br/>Convert to discrete state"]
        
        INIT_ACTION["q_learner.initializeState(state)<br/>Get initial action"]
        
        subgraph "Episode Loop (MAX_STEPS=200)"
            ENV_STEP["env.step(action)<br/>Execute action in environment"]
            
            REWARD_NORM["Reward normalization<br/>done: reward = -200"]
            
            UPDATE_MODEL["q_learner.updateModel(state, reward)<br/>Q-learning update + next action"]
            
            CHECK_DONE["if done: break<br/>Episode termination check"]
        end
        
        PERF_TRACK["episode_history.append(total_rewards)<br/>Performance tracking"]
        
        CONVERGENCE["mean_rewards >= 195.0<br/>Convergence check"]
    end
    
    ENV_RESET --> STATE_DISC
    STATE_DISC --> INIT_ACTION
    INIT_ACTION --> ENV_STEP
    ENV_STEP --> REWARD_NORM
    REWARD_NORM --> UPDATE_MODEL
    UPDATE_MODEL --> CHECK_DONE
    CHECK_DONE --> ENV_STEP
    CHECK_DONE --> PERF_TRACK
    PERF_TRACK --> CONVERGENCE
    CONVERGENCE --> ENV_RESET
```

### Environment Configuration

The training uses the following environment setup:

- **Environment**: `CartPole-v0` from OpenAI Gym
- **State dimensions**: `10^4 = 10000` discrete states  
- **Action space**: 2 actions (left/right)
- **Episode limit**: 200 steps maximum
- **Training episodes**: Up to 10,000 episodes

Sources: [run_ql_cartpole.py:7-25]()

### Training Loop Implementation

The main training loop structure:

1. **Episode Initialization** - Reset environment and discretize initial state
2. **Action Selection** - Use `initializeState()` for first action  
3. **Step Execution** - Execute action with `env.step()`
4. **Reward Processing** - Apply reward normalization (done episodes get -200)
5. **Model Update** - Call `updateModel()` for Q-learning update and next action
6. **Episode Tracking** - Record episode performance

Sources: [run_ql_cartpole.py:27-55]()

## Performance Monitoring and Convergence

The implementation includes comprehensive performance tracking and convergence detection.

### Performance Metrics

```mermaid
graph LR
    subgraph "Performance Tracking System"
        EPISODE_HIST["episode_history<br/>deque(maxlen=100)<br/>Rolling window of episode rewards"]
        
        TOTAL_REWARDS["total_rewards<br/>Cumulative reward per episode"]
        
        MEAN_REWARDS["mean_rewards<br/>np.mean(episode_history)<br/>Average of last 100 episodes"]
        
        CONVERGENCE_CHECK["mean_rewards >= 195.0<br/>CartPole solving criteria"]
    end
    
    TOTAL_REWARDS --> EPISODE_HIST
    EPISODE_HIST --> MEAN_REWARDS
    MEAN_REWARDS --> CONVERGENCE_CHECK
```

### Convergence Criteria

The CartPole environment is considered solved when the agent achieves an average reward of 195.0 or higher over the last 100 episodes. This corresponds to the standard CartPole-v0 solving threshold.

### Training Output

Each episode prints comprehensive training statistics:
- Episode number
- Episode duration (timesteps)  
- Episode reward
- Rolling 100-episode average reward
- Convergence status

Sources: [run_ql_cartpole.py:56-65]()

## Key Implementation Details

### State Space Size Calculation

The discrete state space size is computed as `10^4 = 10000` states, derived from 10 bins per state dimension across 4 dimensions.

### Exploration Strategy

The implementation uses:
- **Epsilon-greedy** action selection in `eGreedyAction()`
- **Linear annealing** from 0.5 to 0.0 over 500 training iterations
- **Greedy initialization** using `qtable[state].argsort()[-1]`

### Reward Engineering

The implementation applies reward normalization where terminal states (pole falls) receive a penalty of -200 instead of the default reward structure.

Sources: [run_ql_cartpole.py:51](), [rl/tabular_q_learner.py:37-43](), [rl/tabular_q_learner.py:59-61]()

---

# Page: CartPole Algorithm Comparison

# CartPole Algorithm Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_cem_cartpole.py](run_cem_cartpole.py)
- [run_dqn_cartpole.py](run_dqn_cartpole.py)
- [run_reinforce_cartpole.py](run_reinforce_cartpole.py)

</details>



This document compares three different reinforcement learning approaches applied to the CartPole-v0 environment: Cross-Entropy Method (CEM), REINFORCE Policy Gradient, and Deep Q-Network (DQN). Each algorithm represents a different paradigm in reinforcement learning, providing insight into various problem-solving strategies for discrete control tasks.

For detailed implementation specifics of individual algorithms, see [Core Algorithm Implementations](#2). For tabular Q-learning on CartPole, see [Q-Learning CartPole Tutorial](#3.1).

## Algorithm Paradigm Comparison

The three CartPole implementations represent distinct approaches to reinforcement learning:

```mermaid
graph TB
    subgraph "CartPole Algorithm Approaches"
        CEM["CEM (Cross-Entropy Method)<br/>run_cem_cartpole.py<br/>Evolutionary Optimization"]
        REINFORCE["REINFORCE<br/>run_reinforce_cartpole.py<br/>Policy Gradient"]
        DQN["DQN<br/>run_dqn_cartpole.py<br/>Value-Based Learning"]
        
        subgraph "Learning Paradigms"
            EVO["Model-Free Optimization<br/>Parameter Search<br/>Population-Based"]
            POLICY["Policy-Based<br/>Direct Policy Optimization<br/>Monte Carlo"]
            VALUE["Value-Based<br/>Action-Value Learning<br/>Temporal Difference"]
        end
        
        CEM --> EVO
        REINFORCE --> POLICY
        DQN --> VALUE
    end
```

**Sources:** [run_cem_cartpole.py:1-57](), [run_reinforce_cartpole.py:1-74](), [run_dqn_cartpole.py:1-74]()

## Network Architecture Comparison

Each algorithm uses different neural network architectures suited to their learning approach:

| Algorithm | Architecture | Activation | Output Layer | Parameters |
|-----------|-------------|------------|--------------|------------|
| CEM | Linear: `ob.dot(W1) + b1` | None | Single threshold | 5 weights |
| REINFORCE | FC: 4 → 20 → 2 | `tanh`, linear | Policy logits | ~160 params |
| DQN | FC: 4 → 20 → 2 | `relu`, linear | Q-values | ~160 params |

```mermaid
graph TB
    subgraph "Network Architectures"
        subgraph "CEM Linear Policy"
            CEM_IN["observation[4]"] --> CEM_W["W1[4] + b1[1]"] --> CEM_OUT["action_prob"]
        end
        
        subgraph "REINFORCE Neural Network"
            REIN_IN["states[4]"] --> REIN_H1["hidden[20]<br/>tanh"] --> REIN_OUT["policy_logits[2]"]
        end
        
        subgraph "DQN Neural Network"
            DQN_IN["states[4]"] --> DQN_H1["hidden[20]<br/>relu"] --> DQN_OUT["q_values[2]"]
        end
    end
```

**Sources:** [run_cem_cartpole.py:9-13](), [run_reinforce_cartpole.py:19-31](), [run_dqn_cartpole.py:19-31]()

## Training Loop Implementation

The training approaches differ significantly in how they collect and process experience:

### CEM Training Process

```mermaid
graph TB
    subgraph "CEM Training Loop"
        CEM_INIT["theta_mean = zeros<br/>theta_std = ones"] 
        CEM_SAMPLE["Sample batch_size=25 theta<br/>from Normal distribution"]
        CEM_EVAL["Evaluate each theta<br/>theta_rollout()"]
        CEM_SELECT["Select top 20%<br/>based on rewards"]
        CEM_UPDATE["Update theta_mean, theta_std<br/>from elite population"]
        CEM_CHECK["Check convergence<br/>mean_rewards >= 195.0"]
        
        CEM_INIT --> CEM_SAMPLE
        CEM_SAMPLE --> CEM_EVAL
        CEM_EVAL --> CEM_SELECT
        CEM_SELECT --> CEM_UPDATE
        CEM_UPDATE --> CEM_CHECK
        CEM_CHECK -->|not solved| CEM_SAMPLE
        CEM_CHECK -->|solved| CEM_DONE["Training Complete"]
    end
```

### REINFORCE Training Process

```mermaid
graph TB
    subgraph "REINFORCE Training Loop"
        REIN_RESET["env.reset()"]
        REIN_ACTION["pg_reinforce.sampleAction()"]
        REIN_STEP["env.step(action)"]
        REIN_STORE["pg_reinforce.storeRollout()"]
        REIN_UPDATE["pg_reinforce.updateModel()<br/>after episode"]
        REIN_CHECK["Check convergence"]
        
        REIN_RESET --> REIN_ACTION
        REIN_ACTION --> REIN_STEP
        REIN_STEP --> REIN_STORE
        REIN_STORE -->|episode continues| REIN_ACTION
        REIN_STORE -->|episode done| REIN_UPDATE
        REIN_UPDATE --> REIN_CHECK
        REIN_CHECK -->|not solved| REIN_RESET
    end
```

### DQN Training Process

```mermaid
graph TB
    subgraph "DQN Training Loop"
        DQN_RESET["env.reset()"]
        DQN_ACTION["q_learner.eGreedyAction()"]
        DQN_STEP["env.step(action)"]
        DQN_STORE["q_learner.storeExperience()"]
        DQN_UPDATE["q_learner.updateModel()<br/>every step"]
        DQN_CHECK["Check convergence"]
        
        DQN_RESET --> DQN_ACTION
        DQN_ACTION --> DQN_STEP
        DQN_STEP --> DQN_STORE
        DQN_STORE --> DQN_UPDATE
        DQN_UPDATE -->|episode continues| DQN_ACTION
        DQN_UPDATE -->|episode done| DQN_CHECK
        DQN_CHECK -->|not solved| DQN_RESET
    end
```

**Sources:** [run_cem_cartpole.py:37-56](), [run_reinforce_cartpole.py:44-73](), [run_dqn_cartpole.py:44-73]()

## Key Implementation Differences

### Action Selection Mechanisms

| Algorithm | Action Selection | Implementation |
|-----------|-----------------|----------------|
| CEM | Deterministic threshold | `int((ob.dot(W1) + b1) < 0)` |
| REINFORCE | Stochastic sampling | `pg_reinforce.sampleAction(state)` |
| DQN | ε-greedy exploration | `q_learner.eGreedyAction(state)` |

### Reward Processing

| Algorithm | Reward Modification | Rationale |
|-----------|-------------------|-----------|
| CEM | Raw environment rewards | Population-based optimization |
| REINFORCE | `-10` if done, `0.1` otherwise | Shaped rewards for gradient estimation |
| DQN | Raw environment rewards | Q-learning handles sparse rewards |

### Update Frequency

| Algorithm | Update Schedule | Batch Processing |
|-----------|----------------|------------------|
| CEM | Every generation (25 rollouts) | Population-based updates |
| REINFORCE | After each episode | Monte Carlo rollout |
| DQN | After each step | Online learning with replay |

**Sources:** [run_cem_cartpole.py:9-13,56](), [run_reinforce_cartpole.py:52,56-57,62](), [run_dqn_cartpole.py:52,57,59]()

## Hyperparameter Configuration

### CEM Configuration
- `batch_size = 25` - Population size per generation
- `top_per = 0.2` - Elite selection percentage
- `std = 1` - Initial parameter standard deviation
- `MAX_EPISODES = 10000`, `MAX_STEPS = 200`

### REINFORCE Configuration
- Learning rate: `0.0001` with `RMSPropOptimizer`
- Policy network: 4 → 20 → 2 with `tanh` activation
- Reward shaping: `-10` terminal, `0.1` step reward
- `MAX_EPISODES = 10000`, `MAX_STEPS = 200`

### DQN Configuration
- Learning rate: `0.0001` with `RMSPropOptimizer`
- Q-network: 4 → 20 → 2 with `relu` activation
- No reward modification (commented out)
- `MAX_EPISODES = 10000`, `MAX_STEPS = 200`

**Sources:** [run_cem_cartpole.py:26-30](), [run_reinforce_cartpole.py:13,21-29,56](), [run_dqn_cartpole.py:13,21-29,56]()

## Convergence Criteria

All three algorithms use the same convergence criterion for CartPole-v0:

```python
if mean_rewards >= 195.0:
    print("Environment {} solved after {} episodes".format(env_name, i_episode+1))
    break
```

However, REINFORCE adds an additional requirement: `len(episode_history) >= 100` to ensure statistical significance.

## Algorithm Trade-offs

| Aspect | CEM | REINFORCE | DQN |
|--------|-----|-----------|-----|
| **Sample Efficiency** | Low (population-based) | Medium (Monte Carlo) | High (replay buffer) |
| **Computational Cost** | Low (no gradients) | Medium (policy gradients) | High (neural networks) |
| **Exploration** | Inherent (parameter noise) | Stochastic policy | ε-greedy |
| **Convergence** | Population evolution | Policy optimization | Value function learning |
| **Memory Requirements** | Minimal | Episode storage | Experience replay |

**Sources:** [run_cem_cartpole.py:1-57](), [run_reinforce_cartpole.py:1-74](), [run_dqn_cartpole.py:1-74]()

---

# Page: Advanced Environment Examples

# Advanced Environment Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_actor_critic_acrobot.py](run_actor_critic_acrobot.py)
- [run_ddpg_mujoco.py](run_ddpg_mujoco.py)

</details>



## Purpose and Scope

This document covers advanced reinforcement learning environment examples that demonstrate more complex control problems beyond basic discrete control tasks. These examples showcase the application of sophisticated RL algorithms to challenging environments including underactuated control systems and continuous action spaces.

The examples covered include the Acrobot-v1 environment using Actor-Critic methods and MuJoCo physics simulation environments using Deep Deterministic Policy Gradient (DDPG). For basic CartPole examples and algorithm comparisons, see [CartPole Algorithm Comparison](#3.2). For detailed algorithm documentation, see [Actor-Critic Methods](#2.2) and [Deep Deterministic Policy Gradient](#2.4).

## Acrobot Environment with Actor-Critic

The Acrobot-v1 environment represents an underactuated pendulum system where the agent must swing up a double-jointed pendulum by controlling only the joint between the two links. This creates a more complex control problem compared to basic environments like CartPole.

### Acrobot Implementation Architecture

```mermaid
graph TB
    subgraph "Acrobot-v1 Environment"
        ENV[env = gym.make('Acrobot-v1')]
        STATE_DIM["state_dim = 6"]
        ACTION_DIM["num_actions = 3"]
        OBSERVATION["Observation Space: [cos(θ1), sin(θ1), cos(θ2), sin(θ2), θ1_dot, θ2_dot]"]
    end
    
    subgraph "Actor-Critic Architecture"
        ACTOR_NET["actor_network()"]
        CRITIC_NET["critic_network()"]
        ACTOR_HIDDEN["Actor Hidden: [6 → 20 → 3]"]
        CRITIC_HIDDEN["Critic Hidden: [6 → 20 → 1]"]
    end
    
    subgraph "Training Components"
        AGENT["PolicyGradientActorCritic"]
        OPTIMIZER["RMSPropOptimizer(lr=0.0001)"]
        WRITER["TensorBoard Writer"]
        RESET_LOGIC["Model Reset Logic"]
    end
    
    ENV --> AGENT
    STATE_DIM --> ACTOR_NET
    STATE_DIM --> CRITIC_NET
    ACTION_DIM --> ACTOR_NET
    
    ACTOR_NET --> AGENT
    CRITIC_NET --> AGENT
    OPTIMIZER --> AGENT
    WRITER --> AGENT
    
    AGENT --> RESET_LOGIC
```

**Training Loop Architecture for Acrobot**

The Acrobot implementation includes sophisticated training mechanics including adaptive model resetting when performance degrades significantly.

Sources: [run_actor_critic_acrobot.py:1-105]()

### Acrobot-Specific Training Features

The Acrobot training script implements several advanced features not present in simpler environments:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Reward Shaping | `reward = 5.0 if done else -0.1` | Encourage episode completion |
| Model Reset Logic | Reset after 5 consecutive poor episodes | Escape local optima |
| Performance Threshold | Mean reward >= -100.0 over 100 episodes | Define solving criteria |
| Rendering | `env.render()` enabled during training | Visual monitoring |

The reward shaping mechanism at [run_actor_critic_acrobot.py:73]() transforms the sparse environment rewards into a dense signal that promotes both episode completion and efficient solutions.

```mermaid
graph LR
    subgraph "Acrobot Training Loop"
        RESET_ENV["env.reset()"]
        SAMPLE_ACTION["pg_reinforce.sampleAction()"]
        ENV_STEP["env.step(action)"]
        REWARD_SHAPE["reward = 5.0 if done else -0.1"]
        STORE_ROLLOUT["pg_reinforce.storeRollout()"]
        UPDATE_MODEL["pg_reinforce.updateModel()"]
        CHECK_RESET["Check if total_rewards <= -500"]
        RESET_MODEL["pg_reinforce.resetModel()"]
    end
    
    RESET_ENV --> SAMPLE_ACTION
    SAMPLE_ACTION --> ENV_STEP
    ENV_STEP --> REWARD_SHAPE
    REWARD_SHAPE --> STORE_ROLLOUT
    STORE_ROLLOUT --> SAMPLE_ACTION
    ENV_STEP --> UPDATE_MODEL
    UPDATE_MODEL --> CHECK_RESET
    CHECK_RESET --> RESET_MODEL
    RESET_MODEL --> RESET_ENV
```

**Acrobot Training Flow with Reset Logic**

Sources: [run_actor_critic_acrobot.py:61-105]()

## MuJoCo Environments with DDPG

The MuJoCo (Multi-Joint dynamics with Contact) examples demonstrate continuous control using the DDPG algorithm. These environments require precise control of continuous action spaces for robotic simulation tasks.

### MuJoCo Environment Configuration

```mermaid
graph TB
    subgraph "MuJoCo Environment Setup"
        ENV_PENDULUM["'InvertedPendulum-v1'"]
        ENV_DOUBLE["'InvertedDoublePendulum-v1'"]
        ENV_SELECT["env = gym.make(env_name)"]
        STATE_DIM_MUJOCO["state_dim = env.observation_space.shape[0]"]
        ACTION_DIM_MUJOCO["action_dim = env.action_space.shape[0]"]
    end
    
    subgraph "DDPG Network Architecture"
        ACTOR_ARCH["Actor: [state_dim → 400 → 300 → action_dim]"]
        CRITIC_ARCH["Critic: [state_dim → 400, action → 300 → 1]"]
        ACTOR_ACTIVATION["Actor: ReLU → ReLU → Tanh"]
        CRITIC_ACTIVATION["Critic: ReLU → ReLU → Linear"]
        XAVIER_INIT["Xavier Initialization"]
    end
    
    subgraph "DDPG Agent Components"
        DDPG_AGENT["DeepDeterministicPolicyGradient"]
        ADAM_OPT["AdamOptimizer(lr=0.0001)"]
        TARGET_NETWORKS["Target Networks (Actor + Critic)"]
        REPLAY_BUFFER["Experience Replay Buffer"]
        OU_NOISE["Ornstein-Uhlenbeck Noise"]
    end
    
    ENV_SELECT --> DDPG_AGENT
    STATE_DIM_MUJOCO --> ACTOR_ARCH
    STATE_DIM_MUJOCO --> CRITIC_ARCH
    ACTION_DIM_MUJOCO --> ACTOR_ARCH
    
    ACTOR_ARCH --> DDPG_AGENT
    CRITIC_ARCH --> DDPG_AGENT
    ADAM_OPT --> DDPG_AGENT
```

**MuJoCo DDPG Architecture Overview**

The DDPG implementation for MuJoCo environments uses deeper networks (400-300 hidden units) compared to discrete control problems, reflecting the complexity of continuous control tasks.

Sources: [run_ddpg_mujoco.py:1-84]()

### DDPG Network Specifications

The actor and critic networks implement the architecture from the original DDPG paper with specific adaptations for MuJoCo environments:

#### Actor Network Architecture
The actor network at [run_ddpg_mujoco.py:24-50]() implements a three-layer architecture:
- Layer 1: `state_dim → 400` with ReLU activation
- Layer 2: `400 → 300` with ReLU activation  
- Layer 3: `300 → action_dim` with Tanh activation for bounded actions

#### Critic Network Architecture
The critic network at [run_ddpg_mujoco.py:52-76]() uses action concatenation:
- Layer 1: `state_dim → 400` with ReLU activation
- Concatenation: `h1 + action → h1_concat`
- Layer 2: `(400 + action_dim) → 300` with ReLU activation
- Layer 3: `300 → 1` with linear output for Q-value estimation

### MuJoCo Training Protocol

```mermaid
graph TD
    subgraph "MuJoCo Training Protocol"
        TRAINING_EPISODE["Training Episode (1-10000)"]
        SAMPLE_ACTION_EXPLORE["sampleAction(exploration=True)"]
        STORE_EXPERIENCE["storeExperience(s,a,r,s',done)"]
        UPDATE_MODEL_STEP["updateModel() per step"]
        
        EVAL_CHECK["i_episode % 500 == 0"]
        EVAL_EPISODES["100 Evaluation Episodes"]
        SAMPLE_ACTION_EVAL["sampleAction(exploration=False)"]
        PERFORMANCE_CHECK["Check Solving Criteria"]
        
        PENDULUM_THRESHOLD["mean_rewards >= 950.0"]
        DOUBLE_PENDULUM_THRESHOLD["mean_rewards >= 9100.0"]
    end
    
    TRAINING_EPISODE --> SAMPLE_ACTION_EXPLORE
    SAMPLE_ACTION_EXPLORE --> STORE_EXPERIENCE
    STORE_EXPERIENCE --> UPDATE_MODEL_STEP
    UPDATE_MODEL_STEP --> EVAL_CHECK
    
    EVAL_CHECK --> EVAL_EPISODES
    EVAL_EPISODES --> SAMPLE_ACTION_EVAL
    SAMPLE_ACTION_EVAL --> PERFORMANCE_CHECK
    PERFORMANCE_CHECK --> PENDULUM_THRESHOLD
    PERFORMANCE_CHECK --> DOUBLE_PENDULUM_THRESHOLD
```

**MuJoCo DDPG Training and Evaluation Protocol**

The MuJoCo training protocol implements periodic evaluation at [run_ddpg_mujoco.py:103-126]() where the agent runs 100 episodes without exploration noise every 500 training episodes to assess true performance.

Sources: [run_ddpg_mujoco.py:86-127]()

## Environment Complexity Comparison

The advanced environments demonstrate several key differences from basic control tasks:

| Aspect | CartPole-v0 | Acrobot-v1 | MuJoCo Environments |
|--------|-------------|------------|-------------------|
| State Space | 4D continuous | 6D continuous | Variable high-dimensional |
| Action Space | 2 discrete actions | 3 discrete actions | Continuous action vectors |
| Control Difficulty | Fully actuated | Underactuated | Complex dynamics |
| Episode Length | ~200 steps | ~500 steps | 1000+ steps |
| Solving Criteria | 195 reward avg | -100 reward avg | 950-9100 reward avg |
| Network Complexity | Shallow (20 units) | Medium (20 units) | Deep (400-300 units) |

### Technical Implementation Differences

The advanced environments require specific technical adaptations:

**State Representation**: Acrobot uses trigonometric state encoding `[cos(θ₁), sin(θ₁), cos(θ₂), sin(θ₂), θ₁̇, θ₂̇]` to handle angular periodicity, while MuJoCo environments provide high-dimensional state vectors directly from physics simulation.

**Action Processing**: MuJoCo environments require continuous action outputs bounded by `tanh` activation at [run_ddpg_mujoco.py:49](), whereas Acrobot uses discrete action selection from policy logits.

**Training Stability**: Advanced environments implement specialized stability mechanisms including model reset logic for Acrobot at [run_actor_critic_acrobot.py:82-89]() and periodic evaluation protocols for MuJoCo at [run_ddpg_mujoco.py:103-126]().

Sources: [run_actor_critic_acrobot.py:16-17](), [run_ddpg_mujoco.py:17-18]()

---

# Page: Supporting Infrastructure

# Supporting Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl/__init__.py](rl/__init__.py)
- [rl/replay_buffer.py](rl/replay_buffer.py)

</details>



## Purpose and Scope

This document covers the utility components and supporting infrastructure that enable the core reinforcement learning algorithms in the TensorFlow-Reinforce framework. These components provide essential functionality like experience storage and replay capabilities that are shared across multiple algorithm implementations.

The primary focus is on the experience replay buffer system used by off-policy learning algorithms. For details about specific algorithm implementations that use this infrastructure, see [Core Algorithm Implementations](#2). For usage examples showing how these components are integrated into training workflows, see [Training Examples and Usage](#3).

## Overview of Supporting Components

The supporting infrastructure in this framework consists of utility classes and modules that provide common functionality required by multiple reinforcement learning algorithms. The main component is the experience replay system, which enables off-policy learning by storing and sampling past experiences.

### Infrastructure Components

| Component | File Path | Purpose | Used By |
|-----------|-----------|---------|---------|
| `ReplayBuffer` | `rl/replay_buffer.py` | Experience storage and sampling | DQN, DDQN, DDPG |
| `rl` module | `rl/__init__.py` | Package initialization | All RL algorithms |

The infrastructure is designed to be modular and reusable across different algorithm implementations, promoting code reuse and maintainability.

Sources: [rl/replay_buffer.py:1-35](), [rl/__init__.py:1]()

## Experience Replay Buffer Architecture

**ReplayBuffer Component Architecture**

```mermaid
classDiagram
    class ReplayBuffer {
        -int buffer_size
        -int num_experiences
        -deque buffer
        +__init__(buffer_size)
        +getBatch(batch_size) list
        +add(state, action, reward, next_action, done)
        +size() int
        +count() int
        +erase()
    }
    
    class deque {
        +append(item)
        +popleft()
    }
    
    class random {
        +sample(population, k) list
    }
    
    ReplayBuffer --> deque : "uses for storage"
    ReplayBuffer --> random : "uses for sampling"
    
    note for ReplayBuffer : "Circular buffer implementation\nfor experience replay in\noff-policy RL algorithms"
```

The `ReplayBuffer` class implements a circular buffer data structure optimized for storing and sampling experience tuples. It uses Python's `collections.deque` for efficient append and pop operations, and the `random` module for uniform sampling.

Sources: [rl/replay_buffer.py:4-35]()

## ReplayBuffer Implementation Details

The `ReplayBuffer` class provides the core experience replay functionality used by off-policy reinforcement learning algorithms. The implementation follows a circular buffer pattern with the following key characteristics:

### Core Data Structure

The buffer uses a `deque` object from Python's collections library to store experience tuples. Each experience is stored as a 5-tuple containing `(state, action, reward, next_action, done)` [rl/replay_buffer.py:20]().

### Key Methods and Functionality

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `__init__` | `buffer_size: int` | None | Initializes buffer with specified capacity |
| `add` | `state, action, reward, next_action, done` | None | Adds new experience tuple |
| `getBatch` | `batch_size: int` | `list` | Returns random sample of experiences |
| `size` | None | `int` | Returns maximum buffer capacity |
| `count` | None | `int` | Returns current number of experiences |
| `erase` | None | None | Clears all stored experiences |

### Buffer Management Logic

The buffer implements automatic capacity management through a circular buffer pattern:

- When buffer is not full (`num_experiences < buffer_size`), new experiences are appended [rl/replay_buffer.py:21-23]()
- When buffer reaches capacity, oldest experience is removed via `popleft()` before adding new experience [rl/replay_buffer.py:25-26]()
- The `num_experiences` counter tracks current buffer occupancy

**Buffer State Management Flow**

```mermaid
graph TD
    A["add(state, action, reward, next_action, done)"] --> B{"num_experiences < buffer_size?"}
    
    B -->|Yes| C["buffer.append(new_experience)"]
    C --> D["num_experiences += 1"]
    
    B -->|No| E["buffer.popleft()"]
    E --> F["buffer.append(new_experience)"]
    
    D --> G["Experience stored"]
    F --> G
    
    H["getBatch(batch_size)"] --> I["random.sample(buffer, batch_size)"]
    I --> J["Return sampled experiences"]
    
    K["count()"] --> L["Return num_experiences"]
    M["size()"] --> N["Return buffer_size"]
    O["erase()"] --> P["Reset buffer and counter"]
```

Sources: [rl/replay_buffer.py:6-35]()

## Integration with RL Algorithms

The `ReplayBuffer` serves as a critical component for off-policy learning algorithms that require experience replay. The buffer enables these algorithms to break the temporal correlation between consecutive experiences and improve sample efficiency.

### Algorithm Integration Pattern

**ReplayBuffer Usage in Off-Policy Algorithms**

```mermaid
graph LR
    subgraph "Algorithm Training Loop"
        A["Environment Interaction"] --> B["Store Experience"]
        B --> C["ReplayBuffer.add()"]
        C --> D["Sample Batch"]
        D --> E["ReplayBuffer.getBatch()"]
        E --> F["Model Update"]
        F --> A
    end
    
    subgraph "ReplayBuffer Operations"
        G["add(s, a, r, s', done)"] --> H["Circular Buffer Storage"]
        I["getBatch(batch_size)"] --> J["Random Sampling"]
        H --> I
    end
    
    C --> G
    E --> I
    
    subgraph "Supported Algorithms"
        K["Neural Q-Learning (DQN/DDQN)"]
        L["DDPG"]
    end
    
    J -.-> K
    J -.-> L
```

### Experience Tuple Structure

The experience tuples stored in the buffer follow a standardized format that supports various off-policy algorithms:

- `state`: Current environment state
- `action`: Action taken in current state  
- `reward`: Immediate reward received
- `next_action`: This appears to be next state (variable name may be misleading) [rl/replay_buffer.py:19]()
- `done`: Terminal state indicator (boolean)

This tuple structure provides the necessary information for computing temporal difference updates and policy gradients in off-policy learning scenarios.

Sources: [rl/replay_buffer.py:19-26]()

## Module Structure and Organization

The supporting infrastructure is organized within the `rl` package, which serves as the main module for all reinforcement learning components.

### Package Organization

**RL Module Structure**

```mermaid
graph TD
    subgraph "rl Package"
        A["__init__.py"] --> B["Empty package initializer"]
        
        C["replay_buffer.py"] --> D["ReplayBuffer class"]
        
        E["pg_reinforce.py"] --> F["REINFORCE algorithm"]
        G["pg_actor_critic.py"] --> H["Actor-Critic algorithm"] 
        I["pg_ddpg.py"] --> J["DDPG algorithm"]
        K["neural_q_learner.py"] --> L["DQN/DDQN algorithms"]
        M["tabular_q_learner.py"] --> N["Tabular Q-Learning"]
    end
    
    D -.-> J
    D -.-> L
    
    note for D : "Used by off-policy algorithms"
```

The `rl/__init__.py` file is currently empty [rl/__init__.py:1](), indicating that the package relies on explicit imports rather than providing convenience imports or package-level initialization.

### Import and Usage Patterns

The `ReplayBuffer` class is imported directly by algorithms that require experience replay functionality. The modular design allows algorithms to instantiate their own replay buffers with appropriate capacity settings based on their specific requirements.

Sources: [rl/__init__.py:1](), [rl/replay_buffer.py:1-35]()

---

# Page: Experience Replay Buffer

# Experience Replay Buffer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl/__init__.py](rl/__init__.py)
- [rl/replay_buffer.py](rl/replay_buffer.py)

</details>



## Purpose and Scope

This document covers the `ReplayBuffer` class implementation located in [rl/replay_buffer.py](). The replay buffer provides a circular buffer data structure for storing and sampling experiences in off-policy reinforcement learning algorithms. It is specifically used by the Neural Q-Learning (DQN/DDQN) and Deep Deterministic Policy Gradient (DDPG) implementations.

For information about the algorithms that use this buffer, see [Neural Q-Learning (DQN/DDQN)](#2.3) and [Deep Deterministic Policy Gradient (DDPG)](#2.4).

## Overview

Experience replay is a technique that allows reinforcement learning agents to learn from past experiences by storing transitions and sampling them randomly during training. This breaks the temporal correlation between consecutive samples and improves learning stability and efficiency.

The `ReplayBuffer` class implements a fixed-size circular buffer that stores experience tuples consisting of state, action, reward, next state, and done flag information.

**ReplayBuffer Class Architecture**

```mermaid
classDiagram
    class ReplayBuffer {
        -buffer_size: int
        -num_experiences: int
        -buffer: deque
        +__init__(buffer_size)
        +getBatch(batch_size): list
        +size(): int
        +add(state, action, reward, next_action, done): void
        +count(): int
        +erase(): void
    }
    
    ReplayBuffer --> deque : "uses"
    ReplayBuffer --> random : "uses for sampling"
```

Sources: [rl/replay_buffer.py:1-35]()

## Class Implementation Details

### Initialization

The `ReplayBuffer` constructor takes a single parameter `buffer_size` that determines the maximum number of experiences to store [rl/replay_buffer.py:6-10](). The implementation uses Python's `collections.deque` for efficient append and pop operations.

| Attribute | Type | Description |
|-----------|------|-------------|
| `buffer_size` | int | Maximum capacity of the buffer |
| `num_experiences` | int | Current number of stored experiences |
| `buffer` | deque | Underlying storage container |

### Core Methods

**Experience Storage**

The `add` method stores a new experience tuple [rl/replay_buffer.py:19-26](). When the buffer reaches capacity, it implements FIFO (First-In-First-Out) behavior by removing the oldest experience before adding the new one.

```python
# Experience tuple format: (state, action, reward, next_action, done)
```

**Batch Sampling**

The `getBatch` method randomly samples a specified number of experiences without replacement [rl/replay_buffer.py:12-14](). This random sampling is crucial for breaking temporal correlations in the training data.

**Utility Methods**

| Method | Return Type | Description |
|--------|-------------|-------------|
| `size()` | int | Returns buffer capacity |
| `count()` | int | Returns current number of experiences |
| `erase()` | void | Clears all stored experiences |

Sources: [rl/replay_buffer.py:16-35]()

## Integration with RL Algorithms

**Buffer Usage in Off-Policy Learning**

```mermaid
graph TD
    subgraph "Training Loop"
        A["agent.act(state)"] --> B["env.step(action)"]
        B --> C["next_state, reward, done"]
        C --> D["replay_buffer.add(state, action, reward, next_state, done)"]
        
        D --> E["replay_buffer.count() >= batch_size?"]
        E -->|Yes| F["batch = replay_buffer.getBatch(batch_size)"]
        E -->|No| A
        
        F --> G["agent.update(batch)"]
        G --> A
    end
    
    subgraph "ReplayBuffer Operations"
        H["buffer.add()"] --> I["Circular Buffer Storage"]
        I --> J["buffer.getBatch()"]
        J --> K["Random Sampling"]
    end
    
    D -.-> H
    F -.-> J
```

Sources: [rl/replay_buffer.py:12-26]()

## Data Flow and Memory Management

**Experience Lifecycle**

```mermaid
graph LR
    subgraph "Experience Generation"
        ENV["Environment"] --> TRANSITION["(s, a, r, s', done)"]
    end
    
    subgraph "ReplayBuffer Storage"
        TRANSITION --> ADD["add()"]
        ADD --> BUFFER["deque buffer"]
        BUFFER --> SAMPLE["getBatch()"]
        SAMPLE --> BATCH["Random Sample"]
    end
    
    subgraph "Learning Process"
        BATCH --> UPDATE["Neural Network Update"]
    end
    
    subgraph "Buffer Management"
        BUFFER --> CHECK["num_experiences < buffer_size?"]
        CHECK -->|Yes| APPEND["buffer.append()"]
        CHECK -->|No| FIFO["buffer.popleft() + buffer.append()"]
    end
```

The buffer implements a circular storage pattern where:
1. New experiences are added to the right end of the deque
2. When capacity is reached, oldest experiences are removed from the left end
3. Random sampling ensures diverse training batches

Sources: [rl/replay_buffer.py:19-26]()

## Usage Patterns

The `ReplayBuffer` is typically instantiated once per training session and shared across episodes. Common usage patterns include:

1. **Initialization**: Create buffer with fixed capacity (e.g., 10,000 experiences)
2. **Collection Phase**: Add experiences during environment interaction
3. **Learning Phase**: Sample batches for neural network updates
4. **Reset**: Optionally clear buffer between training runs

The buffer size is a hyperparameter that affects memory usage and sample diversity. Larger buffers provide more diverse samples but require more memory.

Sources: [rl/replay_buffer.py:1-35]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides installation instructions, dependency setup, and basic usage guidance for new users of the TensorFlow-Reinforce framework. It covers the essential steps to get the framework running and provides an overview of the project structure to help you navigate the codebase effectively.

For detailed information about specific algorithms, see [Core Algorithm Implementations](#2). For complete usage examples with different environments, see [Training Examples and Usage](#3).

## Prerequisites and System Requirements

The TensorFlow-Reinforce framework is designed as an educational reinforcement learning toolkit that works across multiple Python versions and environments.

### Python Version Compatibility

The framework supports both Python 2.7 and Python 3.5 environments, as specified in [README.md:6](). This dual compatibility ensures the codebase can be used in various academic and research settings regardless of the Python version preference.

### Core Dependencies

**TensorFlow 1.0 Framework**
```mermaid
graph TD
    Python["Python 2.7/3.5"] --> TF["TensorFlow 1.0"]
    TF --> NeuralNets["Neural Network Algorithms"]
    TF --> SessionMgmt["Session Management"]
    TF --> GraphDef["Computation Graph"]
    
    NeuralNets --> DQN["neural_q_learner.py"]
    NeuralNets --> REINFORCE["pg_reinforce.py"] 
    NeuralNets --> ActorCritic["pg_actor_critic.py"]
    NeuralNets --> DDPG["pg_ddpg.py"]
```

**Environment Dependencies**
The framework integrates with OpenAI Gym for environment simulation and NumPy for numerical computations.

Sources: [README.md:6]()

## Installation Process

### Repository Setup

Clone the repository from GitHub:
```bash
git clone https://github.com/yukezhu/tensorflow-reinforce.git
cd tensorflow-reinforce
```

### Dependency Installation

Install the required dependencies:

| Package | Purpose | Usage in Framework |
|---------|---------|-------------------|
| TensorFlow 1.0 | Neural network computation | All neural algorithm implementations |
| OpenAI Gym | Environment simulation | All training scripts |
| NumPy | Numerical operations | Mathematical computations across algorithms |

**Installation Steps:**
```bash
# Install TensorFlow 1.0
pip install tensorflow==1.0.0

# Install OpenAI Gym  
pip install gym

# Install NumPy (usually included with above packages)
pip install numpy
```

Sources: [README.md:6]()

## Quick Start Workflow

The following diagram illustrates the typical workflow for getting started with the framework:

**Getting Started User Journey**
```mermaid
graph TD
    Start["Clone Repository"] --> InstallDeps["Install Dependencies"]
    InstallDeps --> ChooseAlg["Choose Algorithm"]
    
    ChooseAlg --> TabularQL["run_ql_cartpole.py"]
    ChooseAlg --> DQN["run_dqn_cartpole.py"] 
    ChooseAlg --> REINFORCE["run_reinforce_cartpole.py"]
    ChooseAlg --> CEM["run_cem_cartpole.py"]
    
    TabularQL --> Execute["python run_ql_cartpole.py"]
    DQN --> Execute
    REINFORCE --> Execute  
    CEM --> Execute
    
    Execute --> Monitor["Monitor Training Progress"]
    Monitor --> Modify["Modify Hyperparameters"]
    Modify --> Execute
    
    Monitor --> Success["Environment Solved"]
    Success --> Advanced["Try Advanced Environments"]
    
    Advanced --> ActorCritic["run_actor_critic_acrobot.py"]
    Advanced --> DDPG["run_ddpg_mujoco.py"]
```

Sources: [README.md:10-18]()

## Project Structure Overview

Understanding the codebase organization is essential for effective usage and modification of the algorithms.

**Framework Architecture**
```mermaid
graph TD
    Root["tensorflow-reinforce/"] --> RLModule["rl/"]
    Root --> TrainingScripts["Training Scripts"]
    Root --> Documentation["README.md"]
    
    RLModule --> TabularQ["tabular_q_learner.py"]
    RLModule --> NeuralQ["neural_q_learner.py"] 
    RLModule --> PGReinforce["pg_reinforce.py"]
    RLModule --> PGActorCritic["pg_actor_critic.py"]
    RLModule --> PGDDPG["pg_ddpg.py"]
    RLModule --> ReplayBuffer["replay_buffer.py"]
    
    TrainingScripts --> CartPoleScripts["CartPole Examples"]
    TrainingScripts --> AcrobotScript["run_actor_critic_acrobot.py"]
    TrainingScripts --> MuJoCoScript["run_ddpg_mujoco.py"]
    
    CartPoleScripts --> CEMScript["run_cem_cartpole.py"]
    CartPoleScripts --> QLScript["run_ql_cartpole.py"]
    CartPoleScripts --> DQNScript["run_dqn_cartpole.py"]
    CartPoleScripts --> REINScript["run_reinforce_cartpole.py"]
```

### Core Algorithm Directory (`rl/`)

The `rl/` module contains the main algorithm implementations:

| File | Algorithm Type | Key Classes/Functions |
|------|----------------|----------------------|
| `tabular_q_learner.py` | Value-based | `QLearner` class |
| `neural_q_learner.py` | Value-based | `NeuralQLearner` class |
| `pg_reinforce.py` | Policy-based | `PolicyGradient` class |
| `pg_actor_critic.py` | Policy-based | Actor-critic implementation |
| `pg_ddpg.py` | Policy-based | DDPG for continuous control |
| `replay_buffer.py` | Infrastructure | `ReplayBuffer` class |

### Training Scripts

The root directory contains environment-specific training scripts that demonstrate algorithm usage:

| Script | Environment | Algorithm |
|--------|-------------|-----------|
| `run_ql_cartpole.py` | CartPole-v0 | Tabular Q-Learning |
| `run_dqn_cartpole.py` | CartPole-v0 | Deep Q-Network |
| `run_reinforce_cartpole.py` | CartPole-v0 | REINFORCE |
| `run_cem_cartpole.py` | CartPole-v0 | Cross-Entropy Method |
| `run_actor_critic_acrobot.py` | Acrobot-v1 | Actor-Critic |
| `run_ddpg_mujoco.py` | MuJoCo | DDPG |

Sources: [README.md:10-18]()

## First Steps

### Running Your First Example

Start with the simplest example to verify your installation:

```bash
python run_ql_cartpole.py
```

This script uses the `QLearner` class from [rl/tabular_q_learner.py]() to solve the CartPole-v0 environment using tabular Q-learning.

### Understanding the Output

During training, you'll see output indicating:
- Episode rewards
- Training progress  
- Convergence metrics
- Environment solving status

### Trying Different Algorithms

Once you've successfully run the tabular Q-learning example, try other algorithms:

```bash
# Deep Q-Network
python run_dqn_cartpole.py

# REINFORCE Policy Gradient  
python run_reinforce_cartpole.py

# Cross-Entropy Method
python run_cem_cartpole.py
```

Each script demonstrates a different algorithmic approach to the same CartPole environment.

Sources: [README.md:12-16]()

## Next Steps

### Exploring Advanced Environments

After mastering CartPole examples, progress to more challenging environments:

- **Acrobot-v1**: Try `run_actor_critic_acrobot.py` for underactuated control
- **MuJoCo**: Use `run_ddpg_mujoco.py` for continuous control tasks

### Algorithm Customization

The modular design allows easy modification of:
- Hyperparameters in training scripts
- Network architectures in algorithm implementations  
- Training procedures and evaluation metrics

### Educational Usage

This framework is designed for educational purposes as stated in [README.md:2](). Use it to:
- Compare different RL algorithms on the same environment
- Understand implementation details of classic algorithms
- Experiment with hyperparameter modifications
- Learn TensorFlow 1.0 usage patterns in RL contexts

**Disclaimer**: As noted in the README, these implementations are for educational purposes and may require modifications for production use.

Sources: [README.md:2](), [README.md:17-18]()