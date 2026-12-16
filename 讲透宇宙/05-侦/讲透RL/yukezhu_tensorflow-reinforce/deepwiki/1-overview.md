<!-- source: DeepWiki mcp.deepwiki.com · repo yukezhu/tensorflow-reinforce · page 1 Overview · fetched 2026-12-07 -->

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

