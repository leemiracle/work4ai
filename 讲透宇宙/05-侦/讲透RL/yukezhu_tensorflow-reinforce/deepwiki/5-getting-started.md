<!-- source: DeepWiki mcp.deepwiki.com · repo yukezhu/tensorflow-reinforce · page 5 Getting Started · fetched 2026-12-07 -->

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