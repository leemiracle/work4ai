# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [main.py](main.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the PyTorch DDPG repository, which implements the Deep Deterministic Policy Gradient reinforcement learning algorithm. This overview introduces the system architecture, core components, and main workflows. For detailed implementation specifics, see [Core DDPG Components](#3). For setup and usage instructions, see [Getting Started](#2).

## What is DDPG?

Deep Deterministic Policy Gradient (DDPG) is a model-free, off-policy reinforcement learning algorithm designed for continuous action spaces. This repository implements the algorithm described in the [Lillicrap et al. 2015 paper](https://arxiv.org/abs/1509.02971), using PyTorch as the deep learning framework and OpenAI Gym environments for testing.

The algorithm combines the actor-critic approach with deep neural networks and uses experience replay and target networks for stable learning in continuous control tasks.

Sources: [README.rst:1-7]()

## System Architecture

The repository follows a modular architecture with clear separation between algorithmic components, environment interfaces, and evaluation systems:

### High-Level Component Relationships

```mermaid
graph TB
    main["main.py<br/>Training/Testing Orchestrator"]
    ddpg["DDPG<br/>ddpg.py"]
    models["Actor/Critic Networks<br/>model.py"]
    env["NormalizedEnv<br/>normalized_env.py"]
    evaluator["Evaluator<br/>evaluator.py"]
    memory["SequentialMemory<br/>memory.py"]
    noise["OrnsteinUhlenbeck<br/>random_process.py"]
    utils["Utility Functions<br/>util.py"]
    
    main --> ddpg
    main --> env
    main --> evaluator
    ddpg --> models
    ddpg --> memory
    ddpg --> noise
    ddpg --> utils
    env --> gym["OpenAI Gym"]
    
    subgraph "Core Algorithm"
        ddpg
        models
        memory
        noise
    end
    
    subgraph "Environment Interface"
        env
        gym
    end
    
    subgraph "Training Infrastructure"
        main
        evaluator
        utils
    end
```

Sources: [main.py:1-149](), System architecture diagrams

## Core Components

The implementation consists of several key components that work together to implement the DDPG algorithm:

| Component | File | Primary Classes/Functions | Purpose |
|-----------|------|--------------------------|---------|
| Main Controller | `main.py` | `train()`, `test()` | Orchestrates training and testing workflows |
| DDPG Agent | `ddpg.py` | `DDPG` class | Implements core algorithm logic |
| Neural Networks | `model.py` | `Actor`, `Critic` classes | Function approximators for policy and value |
| Environment Wrapper | `normalized_env.py` | `NormalizedEnv` class | Action space normalization |
| Experience Replay | `memory.py` | `SequentialMemory` | Stores and samples past experiences |
| Exploration Noise | `random_process.py` | `OrnsteinUhlenbeck` | Generates exploration noise |
| Performance Monitor | `evaluator.py` | `Evaluator` class | Tracks training progress |
| Utilities | `util.py` | Various helper functions | Tensor operations, model updates |

For detailed documentation of each component, see [Core DDPG Components](#3).

Sources: [main.py:9-12](), System architecture analysis

### Code Entity Mapping

```mermaid
graph TB
    subgraph "main.py Functions"
        train_func["train(num_iterations, agent, env, evaluate, ...)"]
        test_func["test(num_episodes, agent, env, evaluate, ...)"]
        argparse_setup["ArgumentParser setup"]
    end
    
    subgraph "DDPG Agent Interface"
        ddpg_class["DDPG class"]
        select_action["agent.select_action()"]
        observe["agent.observe()"]
        update_policy["agent.update_policy()"]
        random_action["agent.random_action()"]
    end
    
    subgraph "Environment Interface"
        normalized_env["NormalizedEnv(gym.make(args.env))"]
        env_step["env.step(action)"]
        env_reset["env.reset()"]
    end
    
    subgraph "Evaluation System"
        evaluator_class["Evaluator(validate_episodes, validate_steps, ...)"]
        evaluate_func["evaluate(env, policy, debug, visualize)"]
    end
    
    train_func --> select_action
    train_func --> observe
    train_func --> update_policy
    train_func --> random_action
    train_func --> env_step
    train_func --> evaluate_func
    
    test_func --> select_action
    test_func --> evaluate_func
    
    argparse_setup --> normalized_env
    argparse_setup --> ddpg_class
    argparse_setup --> evaluator_class
```

Sources: [main.py:16-86](), [main.py:135-137]()

## Training and Testing Workflows

The system supports two primary modes of operation controlled by the `--mode` command-line argument:

### Training Workflow

The training process follows this sequence:

1. **Environment Setup**: Creates `NormalizedEnv` wrapper around OpenAI Gym environment
2. **Agent Initialization**: Instantiates `DDPG` agent with network architectures
3. **Warmup Phase**: Collects initial experiences using random actions (`args.warmup` steps)
4. **Training Loop**: Alternates between environment interaction and policy updates
5. **Periodic Evaluation**: Validates performance every `args.validate_steps` steps
6. **Model Persistence**: Saves intermediate and final models

### Testing Workflow  

The testing process:

1. **Model Loading**: Loads trained weights from specified checkpoint
2. **Evaluation Mode**: Sets agent to non-training mode with no exploration
3. **Performance Assessment**: Runs multiple episodes to measure final performance

```mermaid
flowchart TD
    start["Script Start"] --> parse["Parse Command Line<br/>args = parser.parse_args()"]
    parse --> mode_check{"`args.mode`"}
    
    mode_check -->|"'train'"| setup_train["Setup Training<br/>agent = DDPG(...)<br/>evaluate = Evaluator(...)"]
    mode_check -->|"'test'"| setup_test["Setup Testing<br/>agent.load_weights(args.resume)"]
    
    setup_train --> train_loop["train(args.train_iter, agent, env, ...)"]
    setup_test --> test_loop["test(args.validate_episodes, agent, env, ...)"]
    
    train_loop --> warmup{"`step <= args.warmup`"}
    warmup -->|"True"| random_act["action = agent.random_action()"]
    warmup -->|"False"| policy_act["action = agent.select_action(obs)"]
    
    random_act --> env_step["obs2, reward, done, info = env.step(action)"]
    policy_act --> env_step
    
    env_step --> observe["agent.observe(reward, obs2, done)"]
    observe --> update_check{"`step > args.warmup`"}
    update_check -->|"True"| policy_update["agent.update_policy()"]
    update_check -->|"False"| validate_check
    policy_update --> validate_check{"`step % validate_steps == 0`"}
    
    validate_check -->|"True"| validation["evaluate(env, policy, ...)"]
    validate_check -->|"False"| continue_check
    validation --> continue_check{"`step < num_iterations`"}
    
    continue_check -->|"True"| warmup
    continue_check -->|"False"| save_final["agent.save_model(output)"]
    
    test_loop --> test_episode["Run Test Episodes"]
    test_episode --> results["Display Results"]
    
    save_final --> end_script["End"]
    results --> end_script
```

Sources: [main.py:16-75](), [main.py:76-86](), [main.py:139-148]()

## Key Features

This implementation provides several notable features:

- **Continuous Action Spaces**: Designed for environments with continuous control (e.g., `Pendulum-v0`, `MountainCarContinuous-v0`)
- **Experience Replay**: Uses `SequentialMemory` for storing and sampling past experiences
- **Target Networks**: Implements soft updates for stable learning via `tau` parameter
- **Action Space Normalization**: `NormalizedEnv` wrapper ensures actions are properly scaled
- **Exploration Strategy**: Ornstein-Uhlenbeck noise process for temporally correlated exploration
- **Performance Monitoring**: Built-in evaluation system with plot generation
- **Model Persistence**: Automatic saving of actor/critic networks during training
- **GPU Support**: CUDA-compatible tensor operations through PyTorch

The system is configurable through extensive command-line arguments covering network architectures, hyperparameters, and training settings. For complete configuration options, see [Getting Started](#2).

Sources: [main.py:90-119](), [README.rst:17-42]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.rst](README.rst)
- [main.py](main.py)

</details>



This page provides installation instructions, dependencies, and basic usage examples for the PyTorch DDPG implementation. It covers the command-line interface and demonstrates how to run training and testing workflows on standard OpenAI Gym environments.

For detailed information about the DDPG algorithm components, see [Core DDPG Components](#3). For training process details and evaluation metrics, see [Training and Evaluation](#5).

## Installation and Dependencies

### System Requirements

The following dependencies are required to run this implementation:

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.4+ | Runtime environment |
| PyTorch | 0.1.9+ | Deep learning framework |
| OpenAI Gym | Latest | Reinforcement learning environments |
| NumPy | Latest | Numerical computations |

### Installation Steps

1. **Clone the repository:**
   ```bash
   git clone https://github.com/ghliu/pytorch-ddpg
   cd pytorch-ddpg
   ```

2. **Install dependencies:**
   ```bash
   pip install torch gym numpy
   ```

3. **Verify installation:**
   ```bash
   python main.py --help
   ```

Sources: [README.rst:9-13](), [main.py:3-12]()

## Command-Line Interface

The system is controlled through [main.py:88-149]() with extensive command-line arguments for configuring training and testing parameters.

### Basic Usage Patterns

```mermaid
flowchart TD
    CLI["python main.py"] --> MODE{Mode Selection}
    
    MODE -->|"--mode train"| TRAIN["Training Mode"]
    MODE -->|"--mode test"| TEST["Testing Mode"]
    
    TRAIN --> TRAIN_ARGS["Training Arguments<br/>--env, --train_iter<br/>--warmup, --validate_steps"]
    TEST --> TEST_ARGS["Testing Arguments<br/>--resume, --validate_episodes"]
    
    TRAIN_ARGS --> TRAIN_EXEC["train() function<br/>main.py:16-75"]
    TEST_ARGS --> TEST_EXEC["test() function<br/>main.py:76-86"]
    
    TRAIN_EXEC --> COMPONENTS["DDPG Agent<br/>NormalizedEnv<br/>Evaluator"]
    TEST_EXEC --> LOAD_MODEL["Load trained model<br/>Run evaluation"]
```

### Core Configuration Parameters

The most important command-line arguments are organized by category:

| Category | Argument | Default | Description |
|----------|----------|---------|-------------|
| **Mode** | `--mode` | `train` | Operation mode: `train` or `test` |
| **Environment** | `--env` | `Pendulum-v0` | OpenAI Gym environment name |
| **Training** | `--train_iter` | `200000` | Total training iterations |
| **Training** | `--warmup` | `100` | Random action steps before training |
| **Network** | `--hidden1` | `400` | First hidden layer size |
| **Network** | `--hidden2` | `300` | Second hidden layer size |
| **Learning** | `--rate` | `0.001` | Critic learning rate |
| **Learning** | `--prate` | `0.0001` | Actor learning rate |
| **Memory** | `--bsize` | `64` | Batch size for training |
| **Memory** | `--rmsize` | `6000000` | Replay memory size |
| **Evaluation** | `--validate_steps` | `2000` | Steps between evaluations |
| **Output** | `--output` | `output` | Output directory for results |

Sources: [main.py:90-120]()

## Quick Start Examples

### Training a New Agent

The simplest way to start training is using the default Pendulum environment:

```bash
python main.py --debug
```

This command:
1. Initializes the `Pendulum-v0` environment via [NormalizedEnv](#4)
2. Creates a [DDPG](#3.1) agent with default network architectures
3. Runs the [train()](#5.1) function for 200,000 iterations
4. Outputs progress and saves models to `output/Pendulum-v0-run0/`

For a different environment with custom parameters:

```bash
python main.py --env MountainCarContinuous-v0 \
                --validate_episodes 100 \
                --max_episode_length 2500 \
                --ou_sigma 0.5 \
                --debug
```

### Testing a Trained Agent

After training completes, test the learned policy:

```bash
python main.py --mode test --debug
```

This loads the most recent model from the default resume path and runs evaluation episodes with visualization.

To test a specific saved model:

```bash
python main.py --mode test \
                --resume output/Pendulum-v0-run0 \
                --validate_episodes 10 \
                --debug
```

Sources: [README.rst:17-47](), [main.py:139-148]()

## System Initialization Flow

```mermaid
flowchart TD
    START["Script Start<br/>main.py:88"] --> PARSE["Argument Parsing<br/>argparse.ArgumentParser<br/>main.py:90-120"]
    
    PARSE --> OUTPUT_DIR["Output Directory Setup<br/>get_output_folder()<br/>main.py:121"]
    
    OUTPUT_DIR --> ENV_INIT["Environment Initialization<br/>NormalizedEnv(gym.make())<br/>main.py:125"]
    
    ENV_INIT --> SEED{Seed provided?}
    SEED -->|"args.seed > 0"| SET_SEED["Set Random Seeds<br/>main.py:127-129"]
    SEED -->|"args.seed <= 0"| AGENT_INIT
    SET_SEED --> AGENT_INIT
    
    AGENT_INIT["Agent Creation<br/>DDPG(nb_states, nb_actions, args)<br/>main.py:135"]
    
    AGENT_INIT --> EVAL_INIT["Evaluator Creation<br/>Evaluator(args)<br/>main.py:136-137"]
    
    EVAL_INIT --> MODE_DISPATCH{Mode Selection}
    MODE_DISPATCH -->|"train"| TRAIN_CALL["train() function call<br/>main.py:140-141"]
    MODE_DISPATCH -->|"test"| TEST_CALL["test() function call<br/>main.py:144-145"]
```

### Key Initialization Components

The initialization process creates three main system components:

1. **Environment Wrapper**: `NormalizedEnv` wraps the raw Gym environment
2. **DDPG Agent**: Main learning algorithm with actor-critic networks
3. **Evaluator**: Performance monitoring and validation system

Each component receives configuration from the parsed command-line arguments, allowing flexible experimentation with different hyperparameters.

Sources: [main.py:125-149]()

## Output Structure

Training runs generate organized output in the following directory structure:

```
output/
└── {environment-name}-run{N}/
    ├── actor.pkl          # Trained actor network weights
    ├── critic.pkl         # Trained critic network weights  
    ├── validate_reward.png # Training progress visualization
    └── validate_reward.csv # Raw validation data
```

The output directory name is automatically generated using [util.py]() functions based on the environment name and run number to prevent overwrites.

Sources: [main.py:121-123](), [.gitignore:1]()

## Troubleshooting Common Issues

### Environment Installation

If you encounter Gym environment errors, ensure all Gym dependencies are installed:

```bash
pip install 'gym[classic_control]'
```

### Memory Issues

For systems with limited RAM, reduce the replay memory size:

```bash
python main.py --rmsize 1000000
```

### GPU Support

While not explicitly configured in the current arguments, PyTorch will automatically use CUDA if available. Monitor GPU memory usage during training of large networks.

Sources: [main.py:118]() (commented CUDA argument)

---

# Page: Core DDPG Components

# Core DDPG Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ddpg.py](ddpg.py)
- [memory.py](memory.py)
- [model.py](model.py)
- [random_process.py](random_process.py)

</details>



This document covers the four fundamental algorithmic components that implement the Deep Deterministic Policy Gradient (DDPG) reinforcement learning algorithm in this PyTorch implementation. These components work together to enable continuous control learning through actor-critic methods with experience replay and exploration noise.

For information about the training process and orchestration, see [Training and Evaluation](#5). For details about environment interfacing, see [Environment Interface](#4).

## Component Overview

The DDPG algorithm is implemented through four core components, each contained in its own module:

| Component | Module | Primary Classes | Purpose |
|-----------|---------|----------------|---------|
| DDPG Agent | `ddpg.py` | `DDPG` | Main algorithm orchestrator and policy updates |
| Neural Networks | `model.py` | `Actor`, `Critic` | Policy and value function approximation |
| Experience Replay | `memory.py` | `SequentialMemory`, `RingBuffer` | Experience storage and sampling |
| Exploration Noise | `random_process.py` | `OrnsteinUhlenbeckProcess` | Continuous action space exploration |

```mermaid
graph TB
    subgraph "DDPG Agent Core"
        DDPG["DDPG"]
        UPDATE_POLICY["update_policy()"]
        SELECT_ACTION["select_action()"]
        OBSERVE["observe()"]
    end
    
    subgraph "Neural Networks"
        ACTOR["Actor"]
        CRITIC["Critic"] 
        ACTOR_TARGET["Actor Target"]
        CRITIC_TARGET["Critic Target"]
    end
    
    subgraph "Experience Replay"
        SEQUENTIAL_MEMORY["SequentialMemory"]
        RING_BUFFER["RingBuffer"]
        SAMPLE_AND_SPLIT["sample_and_split()"]
    end
    
    subgraph "Exploration"
        OU_PROCESS["OrnsteinUhlenbeckProcess"]
        SAMPLE["sample()"]
        RESET_STATES["reset_states()"]
    end
    
    DDPG --> ACTOR
    DDPG --> CRITIC
    DDPG --> ACTOR_TARGET
    DDPG --> CRITIC_TARGET
    DDPG --> SEQUENTIAL_MEMORY
    DDPG --> OU_PROCESS
    
    UPDATE_POLICY --> SAMPLE_AND_SPLIT
    SELECT_ACTION --> SAMPLE
    OBSERVE --> SEQUENTIAL_MEMORY
    
    SEQUENTIAL_MEMORY --> RING_BUFFER
```

**Sources:** [ddpg.py:1-167](), [model.py:1-61](), [memory.py:1-268](), [random_process.py:1-49]()

## DDPG Agent Implementation

The `DDPG` class in [ddpg.py:17-167]() serves as the central coordinator that orchestrates all components. It maintains both online and target networks, handles the training loop, and manages the interaction between components.

### Key Architecture Elements

```mermaid
graph TB
    subgraph "DDPG Class Structure"
        INIT["__init__()"]
        UPDATE["update_policy()"]
        SELECT["select_action()"]
        OBSERVE_METHOD["observe()"]
        RESET_METHOD["reset()"]
        SAVE_LOAD["save_model() / load_weights()"]
    end
    
    subgraph "Network Management"
        ACTOR_NET["self.actor"]
        CRITIC_NET["self.critic"]
        ACTOR_TGT["self.actor_target"]
        CRITIC_TGT["self.critic_target"]
        ACTOR_OPT["self.actor_optim"]
        CRITIC_OPT["self.critic_optim"]
    end
    
    subgraph "Learning Components"
        MEMORY_COMP["self.memory"]
        RANDOM_PROC["self.random_process"]
        BATCH_SIZE["self.batch_size"]
        TAU["self.tau"]
        DISCOUNT["self.discount"]
    end
    
    INIT --> ACTOR_NET
    INIT --> CRITIC_NET
    INIT --> ACTOR_TGT
    INIT --> CRITIC_TGT
    INIT --> MEMORY_COMP
    INIT --> RANDOM_PROC
    
    UPDATE --> ACTOR_OPT
    UPDATE --> CRITIC_OPT
    SELECT --> RANDOM_PROC
    OBSERVE_METHOD --> MEMORY_COMP
```

### Core Methods

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `__init__()` | Component initialization | Network creation, optimizer setup, memory allocation |
| `update_policy()` | DDPG learning step | Critic update, actor update, target network soft updates |
| `select_action()` | Action selection | Policy evaluation, noise addition, epsilon decay |
| `observe()` | Experience storage | Memory buffer management, state tracking |
| `reset()` | Episode initialization | State reset, noise process reset |

The policy update mechanism implements the core DDPG algorithm through critic loss minimization and policy gradient ascent [ddpg.py:62-100]().

**Sources:** [ddpg.py:17-167]()

## Neural Network Models

The `model.py` module defines the Actor and Critic networks using PyTorch's `nn.Module`. Both networks use fan-in initialization and specific architectural patterns suited for continuous control.

### Actor Network Architecture

```mermaid
graph LR
    INPUT["Input States<br/>(nb_states)"] --> FC1["fc1<br/>Linear(nb_states, hidden1)"]
    FC1 --> RELU1["ReLU"]
    RELU1 --> FC2["fc2<br/>Linear(hidden1, hidden2)"] 
    FC2 --> RELU2["ReLU"]
    RELU2 --> FC3["fc3<br/>Linear(hidden2, nb_actions)"]
    FC3 --> TANH["Tanh"]
    TANH --> OUTPUT["Actions<br/>[-1, 1]"]
```

### Critic Network Architecture

```mermaid
graph LR
    STATE_INPUT["States<br/>(nb_states)"] --> FC1_C["fc1<br/>Linear(nb_states, hidden1)"]
    FC1_C --> RELU1_C["ReLU"]
    
    ACTION_INPUT["Actions<br/>(nb_actions)"] --> CONCAT["Concatenate"]
    RELU1_C --> CONCAT
    
    CONCAT --> FC2_C["fc2<br/>Linear(hidden1+nb_actions, hidden2)"]
    FC2_C --> RELU2_C["ReLU"]
    RELU2_C --> FC3_C["fc3<br/>Linear(hidden2, 1)"]
    FC3_C --> Q_VALUE["Q-Value"]
```

### Network Configuration

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `hidden1` | 400 | First hidden layer size |
| `hidden2` | 300 | Second hidden layer size |
| `init_w` | 3e-3 | Final layer weight initialization range |

The networks use fan-in initialization [model.py:10-13]() for hidden layers and uniform initialization for output layers [model.py:25-28](), [model.py:48-51]().

**Sources:** [model.py:15-61]()

## Experience Replay System

The experience replay mechanism uses a `SequentialMemory` class that stores experiences in ring buffers for efficient memory management and sampling.

### Memory Architecture

```mermaid
graph TB
    subgraph "SequentialMemory"
        SEQUENTIAL["SequentialMemory<br/>(limit, window_length)"]
        SAMPLE_METHOD["sample()"]
        SAMPLE_SPLIT["sample_and_split()"]
        APPEND_METHOD["append()"]
    end
    
    subgraph "Ring Buffer Storage"
        OBSERVATIONS["observations<br/>RingBuffer"]
        ACTIONS["actions<br/>RingBuffer"] 
        REWARDS["rewards<br/>RingBuffer"]
        TERMINALS["terminals<br/>RingBuffer"]
    end
    
    subgraph "Experience Structure"
        EXPERIENCE["Experience<br/>namedtuple"]
        STATE0["state0"]
        ACTION["action"]
        REWARD["reward"]
        STATE1["state1"] 
        TERMINAL1["terminal1"]
    end
    
    SEQUENTIAL --> OBSERVATIONS
    SEQUENTIAL --> ACTIONS
    SEQUENTIAL --> REWARDS
    SEQUENTIAL --> TERMINALS
    
    SAMPLE_METHOD --> EXPERIENCE
    EXPERIENCE --> STATE0
    EXPERIENCE --> ACTION
    EXPERIENCE --> REWARD
    EXPERIENCE --> STATE1
    EXPERIENCE --> TERMINAL1
```

### Key Operations

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `append()` | Store experience | Adds to ring buffers [memory.py:207-216]() |
| `sample()` | Batch sampling | Random index selection, experience construction [memory.py:129-180]() |
| `sample_and_split()` | DDPG-ready batches | Returns separated state, action, reward, terminal batches [memory.py:182-204]() |

The `RingBuffer` class [memory.py:36-62]() provides efficient circular buffer storage with O(1) append operations and automatic overwriting of old experiences.

**Sources:** [memory.py:116-226](), [memory.py:36-62](), [memory.py:12-33]()

## Exploration Strategy

The exploration component implements the Ornstein-Uhlenbeck process for generating temporally correlated noise suitable for continuous control tasks.

### Noise Process Implementation

```mermaid
graph LR
    subgraph "OrnsteinUhlenbeckProcess"
        INIT_OU["__init__()<br/>(theta, mu, sigma, dt, size)"]
        SAMPLE_OU["sample()"]
        RESET_OU["reset_states()"]
        X_PREV["x_prev"]
    end
    
    subgraph "Process Parameters"
        THETA["theta<br/>(mean reversion)"]
        MU["mu<br/>(long-term mean)"] 
        SIGMA["sigma<br/>(volatility)"]
        DT["dt<br/>(time step)"]
    end
    
    subgraph "Annealing"
        ANNEALED["AnnealedGaussianProcess"]
        CURRENT_SIGMA["current_sigma"]
        N_STEPS["n_steps"]
    end
    
    INIT_OU --> THETA
    INIT_OU --> MU
    INIT_OU --> SIGMA
    INIT_OU --> DT
    
    SAMPLE_OU --> X_PREV
    SAMPLE_OU --> CURRENT_SIGMA
    
    RESET_OU --> X_PREV
    
    OrnsteinUhlenbeckProcess --> ANNEALED
    ANNEALED --> N_STEPS
```

### Process Equation

The Ornstein-Uhlenbeck process generates noise according to the stochastic differential equation implemented in [random_process.py:42-46]():

```
x_t = x_{t-1} + θ(μ - x_{t-1})dt + σ√dt * N(0,1)
```

Where the parameters control the noise characteristics for effective exploration in continuous action spaces.

**Sources:** [random_process.py:32-49](), [random_process.py:10-29]()

## Component Interactions

The core components interact through well-defined interfaces during the DDPG training process:

```mermaid
sequenceDiagram
    participant Agent as "DDPG Agent"
    participant Actor as "Actor Network"
    participant Critic as "Critic Network"
    participant Memory as "SequentialMemory"
    participant Noise as "OrnsteinUhlenbeckProcess"
    
    Agent->>Actor: select_action(state)
    Actor->>Agent: policy_action
    Agent->>Noise: sample()
    Noise->>Agent: exploration_noise
    Agent->>Agent: action = policy + noise
    
    Note over Agent: Environment interaction
    
    Agent->>Memory: observe(reward, next_state, done)
    Memory->>Memory: append experience
    
    Agent->>Memory: sample_and_split(batch_size)
    Memory->>Agent: state_batch, action_batch, reward_batch
    
    Agent->>Critic: forward(states, actions)
    Critic->>Agent: q_values
    Agent->>Actor: forward(states)  
    Actor->>Agent: policy_actions
    Agent->>Critic: forward(states, policy_actions)
    Critic->>Agent: policy_q_values
    
    Agent->>Agent: update_policy()
```

This interaction pattern enables the DDPG agent to learn continuous control policies through the coordinated operation of all four core components.

**Sources:** [ddpg.py:62-100](), [ddpg.py:124-135](), [ddpg.py:114-117]()

---

# Page: DDPG Agent

# DDPG Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ddpg.py](ddpg.py)
- [util.py](util.py)

</details>



## Purpose and Scope

This document covers the `DDPG` class implementation, which serves as the core agent that orchestrates the Deep Deterministic Policy Gradient algorithm. The `DDPG` class manages the actor-critic neural networks, coordinates policy updates, handles action selection with exploration, and integrates with the experience replay system.

For information about the specific neural network architectures used by the DDPG agent, see [Neural Network Models](#3.2). For details about the experience replay mechanism, see [Experience Replay Memory](#3.3). For exploration strategy implementation, see [Exploration Strategy](#3.4).

## Architecture Overview

The `DDPG` class integrates multiple components to implement the DDPG algorithm:

```mermaid
graph TB
    subgraph "DDPG Class Structure"
        DDPG_CLASS["`DDPG
        (ddpg.py:17)`"]
        
        subgraph "Neural Networks"
            ACTOR["`actor
            Actor()`"]
            ACTOR_TARGET["`actor_target
            Actor()`"]
            CRITIC["`critic
            Critic()`"]
            CRITIC_TARGET["`critic_target
            Critic()`"]
        end
        
        subgraph "Learning Components"
            MEMORY["`memory
            SequentialMemory()`"]
            RANDOM_PROCESS["`random_process
            OrnsteinUhlenbeckProcess()`"]
        end
        
        subgraph "Optimizers"
            ACTOR_OPTIM["`actor_optim
            Adam()`"]
            CRITIC_OPTIM["`critic_optim
            Adam()`"]
        end
        
        subgraph "State Variables"
            S_T["`s_t
            current state`"]
            A_T["`a_t
            current action`"]
            EPSILON["`epsilon
            exploration rate`"]
        end
    end
    
    DDPG_CLASS --> ACTOR
    DDPG_CLASS --> ACTOR_TARGET
    DDPG_CLASS --> CRITIC
    DDPG_CLASS --> CRITIC_TARGET
    DDPG_CLASS --> MEMORY
    DDPG_CLASS --> RANDOM_PROCESS
    DDPG_CLASS --> ACTOR_OPTIM
    DDPG_CLASS --> CRITIC_OPTIM
    DDPG_CLASS --> S_T
    DDPG_CLASS --> A_T
    DDPG_CLASS --> EPSILON
```

**Sources:** [ddpg.py:17-61]()

## Initialization Process

The `DDPG` class constructor performs several critical setup tasks:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| Actor Networks | Primary and target policy networks | `hidden1`, `hidden2`, `init_w` parameters |
| Critic Networks | Primary and target value networks | Same architecture as actor |
| Optimizers | Adam optimizers for both networks | Learning rates: `prate` (actor), `rate` (critic) |
| Memory Buffer | Experience replay storage | Size: `rmsize`, window: `window_length` |
| Exploration Noise | Ornstein-Uhlenbeck process | Parameters: `ou_theta`, `ou_mu`, `ou_sigma` |

The initialization sequence follows this pattern:

```mermaid
flowchart TD
    START["`__init__()`"] --> SEED["`seed()
    Set random seeds`"]
    SEED --> NET_CFG["`Create net_cfg
    Network configuration`"]
    NET_CFG --> ACTOR_INIT["`Initialize actor
    and actor_target`"]
    ACTOR_INIT --> CRITIC_INIT["`Initialize critic
    and critic_target`"]
    CRITIC_INIT --> HARD_UPDATE["`hard_update()
    Copy weights to targets`"]
    HARD_UPDATE --> MEMORY_INIT["`Initialize memory
    SequentialMemory()`"]
    MEMORY_INIT --> NOISE_INIT["`Initialize random_process
    OrnsteinUhlenbeckProcess()`"]
    NOISE_INIT --> CUDA_CHECK["`USE_CUDA check`"]
    CUDA_CHECK -->|True| CUDA_MOVE["`cuda()
    Move to GPU`"]
    CUDA_CHECK -->|False| COMPLETE["`Initialization Complete`"]
    CUDA_MOVE --> COMPLETE
```

**Sources:** [ddpg.py:18-61](), [util.py:32-34]()

## Key Methods

### Policy Update Method

The `update_policy()` method implements the core DDPG learning algorithm:

```mermaid
flowchart TD
    UPDATE_START["`update_policy()`"] --> SAMPLE["`memory.sample_and_split()
    Sample batch from replay buffer`"]
    SAMPLE --> TARGET_Q["`Calculate target Q-values
    using critic_target and actor_target`"]
    TARGET_Q --> CRITIC_UPDATE["`Critic Update Step`"]
    
    subgraph "Critic Update"
        CRITIC_ZERO["`critic.zero_grad()`"]
        CRITIC_FORWARD["`critic() forward pass
        Current Q-values`"]
        CRITIC_LOSS["`criterion(q_batch, target_q_batch)
        MSE Loss`"]
        CRITIC_BACKWARD["`value_loss.backward()`"]
        CRITIC_STEP["`critic_optim.step()`"]
    end
    
    CRITIC_UPDATE --> ACTOR_UPDATE["`Actor Update Step`"]
    
    subgraph "Actor Update"
        ACTOR_ZERO["`actor.zero_grad()`"]
        ACTOR_POLICY_LOSS["`-critic([state, actor(state)])
        Policy gradient loss`"]
        ACTOR_BACKWARD["`policy_loss.backward()`"]
        ACTOR_STEP["`actor_optim.step()`"]
    end
    
    ACTOR_UPDATE --> SOFT_UPDATES["`soft_update()
    Update target networks`"]
```

**Sources:** [ddpg.py:62-100]()

### Action Selection

The `select_action()` method combines policy output with exploration noise:

| Parameter | Purpose | Default Behavior |
|-----------|---------|------------------|
| `s_t` | Current state | Converted to tensor for network input |
| `decay_epsilon` | Whether to decay exploration | `True` - reduces epsilon over time |

The action selection process adds Ornstein-Uhlenbeck noise scaled by the current exploration rate (`epsilon`), then clips the result to the valid action range `[-1, 1]`.

**Sources:** [ddpg.py:124-135]()

### Experience Storage

The `observe()` method handles the storage of experience tuples:

```mermaid
flowchart LR
    OBSERVE["`observe(r_t, s_t1, done)`"] --> TRAINING_CHECK{"`is_training?`"}
    TRAINING_CHECK -->|True| APPEND["`memory.append()
    Store (s_t, a_t, r_t, done)`"]
    TRAINING_CHECK -->|False| SKIP["Skip storage"]
    APPEND --> UPDATE_STATE["`s_t = s_t1
    Update current state`"]
```

**Sources:** [ddpg.py:114-117]()

## State Management

The `DDPG` class maintains several key state variables:

| Variable | Type | Purpose |
|----------|------|---------|
| `s_t` | `np.ndarray` | Current environment state |
| `a_t` | `np.ndarray` | Most recent action taken |
| `epsilon` | `float` | Current exploration rate (decays over time) |
| `is_training` | `bool` | Training mode flag |

The `reset()` method initializes episode state and resets the exploration noise process.

**Sources:** [ddpg.py:54-57](), [ddpg.py:137-139]()

## Model Persistence

The agent supports saving and loading trained models:

- `save_model()`: Saves both actor and critic network parameters as `.pkl` files
- `load_weights()`: Loads pre-trained network parameters from specified directory

**Sources:** [ddpg.py:141-161]()

## GPU Support

The `cuda()` method moves all networks to GPU when CUDA is available. GPU usage is determined by the global `USE_CUDA` flag from the utilities module.

**Sources:** [ddpg.py:108-112](), [util.py:6-7]()

---

# Page: Neural Network Models

# Neural Network Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model.py](model.py)
- [util.py](util.py)

</details>



## Purpose and Scope

This document covers the neural network architectures used in the DDPG implementation, specifically the `Actor` and `Critic` classes that form the core policy and value function approximators. This includes their network structures, initialization schemes, and forward pass implementations. For information about how these networks are integrated into the DDPG training algorithm, see [DDPG Agent](#3.1).

## Network Architecture Overview

The DDPG algorithm uses two main neural networks implemented as PyTorch modules:

```mermaid
graph TB
    subgraph ActorNetwork["Actor Network (Policy)"]
        A_Input["State Input<br/>(nb_states)"]
        A_FC1["fc1: Linear<br/>(nb_states → 400)"]
        A_ReLU1["ReLU Activation"]
        A_FC2["fc2: Linear<br/>(400 → 300)"]
        A_ReLU2["ReLU Activation"] 
        A_FC3["fc3: Linear<br/>(300 → nb_actions)"]
        A_Tanh["Tanh Activation"]
        A_Output["Action Output<br/>(nb_actions)"]
        
        A_Input --> A_FC1
        A_FC1 --> A_ReLU1
        A_ReLU1 --> A_FC2
        A_FC2 --> A_ReLU2
        A_ReLU2 --> A_FC3
        A_FC3 --> A_Tanh
        A_Tanh --> A_Output
    end
    
    subgraph CriticNetwork["Critic Network (Q-Function)"]
        C_StateInput["State Input<br/>(nb_states)"]
        C_ActionInput["Action Input<br/>(nb_actions)"]
        C_FC1["fc1: Linear<br/>(nb_states → 400)"]
        C_ReLU1["ReLU Activation"]
        C_Concat["Concatenation<br/>(400 + nb_actions)"]
        C_FC2["fc2: Linear<br/>(400+nb_actions → 300)"]
        C_ReLU2["ReLU Activation"]
        C_FC3["fc3: Linear<br/>(300 → 1)"]
        C_Output["Q-Value Output<br/>(1)"]
        
        C_StateInput --> C_FC1
        C_FC1 --> C_ReLU1
        C_ReLU1 --> C_Concat
        C_ActionInput --> C_Concat
        C_Concat --> C_FC2
        C_FC2 --> C_ReLU2
        C_ReLU2 --> C_FC3
        C_FC3 --> C_Output
    end
```

**Sources:** [model.py:15-61]()

## Actor Network

The `Actor` class implements the policy network that maps states to continuous actions. It produces deterministic actions in the range [-1, 1] using a tanh output activation.

### Architecture

| Layer | Input Size | Output Size | Activation | Purpose |
|-------|------------|-------------|------------|---------|
| fc1 | nb_states | 400 | ReLU | First hidden layer |
| fc2 | 400 | 300 | ReLU | Second hidden layer |
| fc3 | 300 | nb_actions | Tanh | Output layer |

### Implementation Details

The `Actor` constructor accepts the following parameters:
- `nb_states`: Dimension of the state space
- `nb_actions`: Dimension of the action space  
- `hidden1`: Size of first hidden layer (default: 400)
- `hidden2`: Size of second hidden layer (default: 300)
- `init_w`: Weight initialization bound for output layer (default: 3e-3)

The forward pass implementation processes inputs sequentially through each layer:

```mermaid
graph LR
    State["x (state)"] --> FC1["self.fc1(x)"]
    FC1 --> ReLU1["self.relu()"]
    ReLU1 --> FC2["self.fc2()"]
    FC2 --> ReLU2["self.relu()"]
    ReLU2 --> FC3["self.fc3()"] 
    FC3 --> Tanh["self.tanh()"]
    Tanh --> Action["action output"]
```

**Sources:** [model.py:15-37]()

## Critic Network

The `Critic` class implements the Q-function network that estimates state-action values. It takes both state and action as inputs and outputs a single Q-value.

### Architecture

| Layer | Input Size | Output Size | Activation | Purpose |
|-------|------------|-------------|------------|---------|
| fc1 | nb_states | 400 | ReLU | Process state features |
| fc2 | 400 + nb_actions | 300 | ReLU | Combine state and action |
| fc3 | 300 | 1 | None | Output Q-value |

### Key Design Feature

The critic network uses a specific architecture where the action input is concatenated with the output of the first hidden layer, rather than being provided as initial input. This follows the DDPG paper's recommendation for better gradient flow.

The forward pass expects a tuple `(x, a)` where:
- `x` is the state tensor
- `a` is the action tensor

**Sources:** [model.py:39-61]()

## Weight Initialization

Both networks use a custom initialization scheme implemented by the `fanin_init` function:

### Fanin Initialization

```mermaid
graph TB
    FaninInit["fanin_init(size, fanin)"]
    CalcBound["v = 1.0 / sqrt(fanin)"]
    Uniform["torch.Tensor(size).uniform_(-v, v)"]
    
    FaninInit --> CalcBound
    CalcBound --> Uniform
```

- **Hidden layers (fc1, fc2)**: Use fanin initialization based on input dimension
- **Output layer (fc3)**: Use uniform initialization with small bounds (`init_w`)

### Weight Initialization Strategy

| Network | Layer | Initialization Method | Bounds |
|---------|-------|----------------------|--------|
| Actor | fc1, fc2 | Fanin-based uniform | ±1/√fanin |
| Actor | fc3 | Small uniform | ±3e-3 |
| Critic | fc1, fc2 | Fanin-based uniform | ±1/√fanin |  
| Critic | fc3 | Small uniform | ±3e-3 |

**Sources:** [model.py:10-13](), [model.py:25-28](), [model.py:48-51]()

## Network Update Operations

The utility functions in `util.py` provide network parameter update mechanisms essential for DDPG's target network approach:

### Target Network Updates

```mermaid
graph TB
    subgraph SoftUpdate["soft_update(target, source, tau)"]
        SU_Loop["for target_param, param in zip()"]
        SU_Blend["target_param.data = (1-tau)*target + tau*source"]
        SU_Loop --> SU_Blend
    end
    
    subgraph HardUpdate["hard_update(target, source)"]
        HU_Loop["for target_param, param in zip()"]
        HU_Copy["target_param.data = source.data"]
        HU_Loop --> HU_Copy
    end
```

- **Soft Update**: Gradual blending of target and source network parameters using tau parameter
- **Hard Update**: Direct copying of source network parameters to target network

### Tensor Operations

The utility functions also provide tensor conversion operations:
- `to_tensor()`: Convert numpy arrays to PyTorch tensors with CUDA support
- `to_numpy()`: Convert PyTorch tensors back to numpy arrays
- `USE_CUDA` and `FLOAT`: Global CUDA configuration variables

**Sources:** [util.py:26-34](), [util.py:18-24](), [util.py:6-7]()

---

# Page: Experience Replay Memory

# Experience Replay Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [memory.py](memory.py)

</details>



This document covers the experience replay memory system used by the DDPG agent to store and sample past experiences for training. The memory system enables off-policy learning by maintaining a buffer of state-action-reward transitions that can be randomly sampled during policy updates.

For information about how the DDPG agent uses this memory system during training, see [DDPG Agent](#3.1). For details on the neural network models that are trained using these experiences, see [Neural Network Models](#3.2).

## Purpose and Architecture

The experience replay memory serves as a critical component in the DDPG algorithm by:

1. **Decoupling experience collection from learning**: Experiences can be stored and reused multiple times
2. **Breaking correlation between sequential experiences**: Random sampling reduces temporal correlations
3. **Enabling efficient batch processing**: Multiple experiences can be processed simultaneously
4. **Managing memory efficiently**: Using circular buffer to handle large datasets

### Memory System Overview

```mermaid
graph TB
    subgraph "Experience Structure"
        EXP["Experience namedtuple<br/>state0, action, reward, state1, terminal1"]
    end
    
    subgraph "Storage Backend"
        RB_OBS["RingBuffer<br/>observations"]
        RB_ACT["RingBuffer<br/>actions"] 
        RB_REW["RingBuffer<br/>rewards"]
        RB_TERM["RingBuffer<br/>terminals"]
    end
    
    subgraph "Memory Interface"
        SEQ_MEM["SequentialMemory"]
        APPEND["append()"]
        SAMPLE["sample()"]
        SAMPLE_SPLIT["sample_and_split()"]
    end
    
    subgraph "Sampling Logic"
        BATCH_IDX["sample_batch_indexes()"]
        EPISODE_BOUND["Episode Boundary<br/>Handling"]
    end
    
    EXP --> SEQ_MEM
    SEQ_MEM --> RB_OBS
    SEQ_MEM --> RB_ACT
    SEQ_MEM --> RB_REW
    SEQ_MEM --> RB_TERM
    
    SEQ_MEM --> APPEND
    SEQ_MEM --> SAMPLE
    SEQ_MEM --> SAMPLE_SPLIT
    
    SAMPLE --> BATCH_IDX
    SAMPLE --> EPISODE_BOUND
    
    BATCH_IDX --> EXP
    EPISODE_BOUND --> EXP
```

**Sources:** [memory.py:1-268]()

## Core Data Structures

### Experience Representation

The fundamental unit of stored information is the `Experience` namedtuple, which captures a complete state transition:

| Field | Type | Description |
|-------|------|-------------|
| `state0` | Array/List | Current state observation |
| `action` | Array | Action taken in state0 |
| `reward` | Float | Reward received for the action |
| `state1` | Array/List | Next state after action |
| `terminal1` | Boolean | Whether state1 is terminal |

**Sources:** [memory.py:12]()

### RingBuffer Implementation

The `RingBuffer` class provides efficient circular buffer storage with O(1) append operations:

```mermaid
graph LR
    subgraph "RingBuffer Structure"
        START["start index"]
        LEN["current length"]
        MAX["maxlen capacity"]
        DATA["data array"]
    end
    
    subgraph "Operations"
        APPEND["append()"]
        GETITEM["__getitem__()"]
        FULL_CHECK["capacity check"]
    end
    
    subgraph "Buffer States"
        GROWING["Growing Phase<br/>length < maxlen"]
        FULL["Full Phase<br/>length == maxlen<br/>circular overwrite"]
    end
    
    START --> DATA
    LEN --> DATA
    MAX --> DATA
    
    APPEND --> FULL_CHECK
    FULL_CHECK --> GROWING
    FULL_CHECK --> FULL
    
    GETITEM --> DATA
```

**Sources:** [memory.py:36-62]()

## SequentialMemory Class

The `SequentialMemory` class is the primary implementation used by DDPG, inheriting from the abstract `Memory` base class.

### Initialization and Storage

```mermaid
graph TB
    subgraph "SequentialMemory Components"
        LIMIT["limit parameter<br/>max buffer size"]
        WINDOW["window_length<br/>observation history"]
        IGNORE["ignore_episode_boundaries<br/>boundary handling"]
    end
    
    subgraph "Internal RingBuffers"
        OBS_BUF["observations<br/>RingBuffer"]
        ACT_BUF["actions<br/>RingBuffer"] 
        REW_BUF["rewards<br/>RingBuffer"]
        TERM_BUF["terminals<br/>RingBuffer"]
    end
    
    subgraph "Recent State Tracking"
        REC_OBS["recent_observations<br/>deque"]
        REC_TERM["recent_terminals<br/>deque"]
    end
    
    LIMIT --> OBS_BUF
    LIMIT --> ACT_BUF
    LIMIT --> REW_BUF
    LIMIT --> TERM_BUF
    
    WINDOW --> REC_OBS
    WINDOW --> REC_TERM
    
    IGNORE --> REC_OBS
    IGNORE --> REC_TERM
```

**Sources:** [memory.py:116-128]()

### Experience Storage Process

The `append` method stores new experiences while handling episode boundaries:

```mermaid
flowchart TD
    START["append(observation, action, reward, terminal)"] --> TRAINING_CHECK{"training mode?"}
    
    TRAINING_CHECK -->|Yes| STORE_RECENT["Store in recent_observations<br/>recent_terminals deque"]
    TRAINING_CHECK -->|No| END["Return"]
    
    STORE_RECENT --> STORE_BUFFERS["Store in RingBuffers:<br/>observations.append()<br/>actions.append()<br/>rewards.append()<br/>terminals.append()"]
    
    STORE_BUFFERS --> END
```

**Sources:** [memory.py:207-217]()

## Experience Sampling

### Batch Index Sampling

The `sample_batch_indexes` function efficiently generates random batch indices:

```mermaid
flowchart TD
    START["sample_batch_indexes(low, high, size)"] --> SIZE_CHECK{"high - low >= size?"}
    
    SIZE_CHECK -->|Yes| SUFFICIENT["Sufficient data<br/>Draw without replacement"]
    SIZE_CHECK -->|No| INSUFFICIENT["Insufficient data<br/>Warning issued"]
    
    SUFFICIENT --> RANDOM_SAMPLE["random.sample(range, size)<br/>Unique indices"]
    INSUFFICIENT --> RANDOM_INT["np.random.random_integers()<br/>May have duplicates"]
    
    RANDOM_SAMPLE --> RETURN["Return batch_idxs"]
    RANDOM_INT --> RETURN
```

**Sources:** [memory.py:15-33]()

### Experience Reconstruction

The `sample` method reconstructs complete experiences from stored components:

```mermaid
flowchart TD
    START["sample(batch_size, batch_idxs=None)"] --> IDX_GEN{"batch_idxs provided?"}
    
    IDX_GEN -->|No| GENERATE["sample_batch_indexes(0, nb_entries-1, batch_size)"]
    IDX_GEN -->|Yes| USE_PROVIDED["Use provided indices"]
    
    GENERATE --> ADJUST["batch_idxs = batch_idxs + 1"]
    USE_PROVIDED --> ADJUST
    
    ADJUST --> LOOP_START["For each idx in batch_idxs"]
    
    LOOP_START --> TERMINAL_CHECK["Check terminal0<br/>Skip if environment reset"]
    TERMINAL_CHECK --> BUILD_STATE0["Build state0 with<br/>window_length observations"]
    BUILD_STATE0 --> GET_TRANSITION["Get action, reward, terminal1<br/>from buffers"]
    GET_TRANSITION --> BUILD_STATE1["Build state1 as<br/>state0 shifted forward"]
    BUILD_STATE1 --> CREATE_EXP["Create Experience namedtuple"]
    
    CREATE_EXP --> MORE_IDX{"More indices?"}
    MORE_IDX -->|Yes| LOOP_START
    MORE_IDX -->|No| RETURN_EXP["Return experiences list"]
```

**Sources:** [memory.py:129-180]()

### State Window Construction

The memory system handles multi-frame observations by constructing state windows:

```mermaid
graph TB
    subgraph "Window Construction Process"
        CURRENT["Current Observation<br/>observations[idx]"]
        PREV_1["Previous Observation<br/>observations[idx-1]"]
        PREV_2["Previous Observation<br/>observations[idx-2]"]
        DOTS["..."]
        PREV_N["observations[idx-(window_length-1)]"]
    end
    
    subgraph "Episode Boundary Handling"
        TERM_CHECK["Check terminals[idx-2]<br/>for episode boundaries"]
        ZERO_PAD["Zero padding for<br/>insufficient history"]
    end
    
    subgraph "Final State"
        STATE_WINDOW["state = [prev_obs, ..., current_obs]<br/>length = window_length"]
    end
    
    CURRENT --> STATE_WINDOW
    PREV_1 --> STATE_WINDOW
    PREV_2 --> STATE_WINDOW
    PREV_N --> STATE_WINDOW
    
    TERM_CHECK --> ZERO_PAD
    ZERO_PAD --> STATE_WINDOW
```

**Sources:** [memory.py:154-164]()

## Batch Processing Interface

### Sample and Split Method

The `sample_and_split` method provides a convenient interface for neural network training:

```mermaid
flowchart LR
    subgraph "Input"
        BATCH_SIZE["batch_size parameter"]
        BATCH_IDX["optional batch_idxs"]
    end
    
    subgraph "Processing"
        SAMPLE_EXP["sample() method<br/>returns experiences"]
        SPLIT_COMP["Split experiences into<br/>separate component arrays"]
    end
    
    subgraph "Output Arrays"
        STATE0["state0_batch<br/>(batch_size, -1)"]
        ACTION["action_batch<br/>(batch_size, -1)"]
        REWARD["reward_batch<br/>(batch_size, -1)"]
        STATE1["state1_batch<br/>(batch_size, -1)"]
        TERMINAL["terminal1_batch<br/>(batch_size, -1)"]
    end
    
    BATCH_SIZE --> SAMPLE_EXP
    BATCH_IDX --> SAMPLE_EXP
    SAMPLE_EXP --> SPLIT_COMP
    SPLIT_COMP --> STATE0
    SPLIT_COMP --> ACTION
    SPLIT_COMP --> REWARD
    SPLIT_COMP --> STATE1
    SPLIT_COMP --> TERMINAL
```

**Sources:** [memory.py:182-204]()

## Integration with DDPG Training

The memory system integrates with the DDPG training process through the following workflow:

```mermaid
sequenceDiagram
    participant Agent as "DDPG Agent"
    participant Env as "Environment"
    participant Memory as "SequentialMemory"
    participant Networks as "Actor/Critic"
    
    Agent->>Env: Take action
    Env-->>Agent: Return observation, reward, terminal
    Agent->>Memory: append(obs, action, reward, terminal)
    
    Note over Agent: After warmup period
    Agent->>Memory: sample(batch_size)
    Memory-->>Agent: Return experience batch
    Agent->>Networks: Train on batch
```

**Sources:** [memory.py:207-217](), [memory.py:129-180]()

The memory system's efficient storage and sampling mechanisms enable the DDPG agent to learn from diverse past experiences, improving sample efficiency and training stability through decorrelated batch updates.

---

# Page: Exploration Strategy

# Exploration Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [random_process.py](random_process.py)

</details>



This document covers the exploration strategy implementation in the DDPG algorithm, specifically the noise generation mechanisms used to encourage exploration during training. The exploration strategy is implemented through random processes that add structured noise to the actor's actions.

For information about the DDPG agent that uses this exploration strategy, see [DDPG Agent](#3.1). For details about the neural network models that generate the base actions before noise addition, see [Neural Network Models](#3.2).

## Overview

In continuous control tasks, the DDPG algorithm requires an exploration strategy to prevent the agent from getting stuck in local optima. The implementation uses the Ornstein-Uhlenbeck process, a temporally correlated noise process that is well-suited for physical control problems with momentum.

The exploration strategy consists of a hierarchy of random processes that generate noise to be added to the actor's deterministic action outputs during training.

### Class Hierarchy

```mermaid
classDiagram
    class RandomProcess {
        +reset_states()
    }
    
    class AnnealedGaussianProcess {
        -mu: float
        -sigma: float
        -sigma_min: float
        -n_steps: int
        -m: float
        -c: float
        +current_sigma: property
    }
    
    class OrnsteinUhlenbeckProcess {
        -theta: float
        -dt: float
        -x0: array
        -size: int
        -x_prev: array
        +sample(): array
        +reset_states()
    }
    
    RandomProcess <|-- AnnealedGaussianProcess
    AnnealedGaussianProcess <|-- OrnsteinUhlenbeckProcess
```

Sources: [random_process.py:6-49]()

## Ornstein-Uhlenbeck Process

The `OrnsteinUhlenbeckProcess` class implements the primary exploration strategy used in DDPG. This process generates temporally correlated noise that tends to stay close to a mean value but allows for exploration through controlled random drift.

### Mathematical Foundation

The Ornstein-Uhlenbeck process follows the stochastic differential equation:
```
dx = θ(μ - x)dt + σdW
```

Where:
- `θ` (theta) controls the rate of mean reversion
- `μ` (mu) is the long-term mean
- `σ` (sigma) controls the volatility
- `dW` is a Wiener process (random walk)

### Implementation Details

The discrete-time implementation in [random_process.py:42-46]() computes the next sample using:

```
x_t+1 = x_t + θ(μ - x_t)dt + σ√dt * N(0,1)
```

The `sample()` method updates the internal state and returns the new noise value:

| Parameter | Purpose | Default Value |
|-----------|---------|---------------|
| `theta` | Mean reversion rate | Required |
| `mu` | Long-term mean | 0.0 |
| `sigma` | Volatility/noise scale | 1.0 |
| `dt` | Time step | 1e-2 |
| `x0` | Initial state | None (zeros) |
| `size` | Dimensionality | 1 |

### Process Flow

```mermaid
flowchart TD
    INIT["OrnsteinUhlenbeckProcess.__init__()"] --> RESET["reset_states()"]
    RESET --> SET_X0["x_prev = x0 or zeros(size)"]
    
    subgraph "Sampling Loop"
        SAMPLE["sample()"]
        CALC["x = x_prev + theta*(mu-x_prev)*dt + current_sigma*sqrt(dt)*normal()"]
        UPDATE["x_prev = x"]
        INCREMENT["n_steps += 1"]
    end
    
    SET_X0 --> SAMPLE
    SAMPLE --> CALC
    CALC --> UPDATE
    UPDATE --> INCREMENT
    INCREMENT --> RETURN["return x"]
    RETURN --> SAMPLE
    
    subgraph "Annealing"
        SIGMA["current_sigma property"]
        ANNEAL["sigma = max(sigma_min, m*n_steps + c)"]
        SIGMA --> ANNEAL
    end
    
    CALC --> SIGMA
```

Sources: [random_process.py:32-49]()

## Annealed Gaussian Process

The `AnnealedGaussianProcess` base class provides sigma annealing functionality, allowing the noise magnitude to decrease over time during training.

### Annealing Mechanism

The annealing is implemented through a linear decay function in [random_process.py:25-28]():

```
current_sigma = max(sigma_min, m * n_steps + c)
```

Where:
- `m` is the slope: `-(sigma - sigma_min) / n_steps_annealing`
- `c` is the intercept: `sigma`

### Annealing Configuration

| Parameter | Purpose | Effect |
|-----------|---------|--------|
| `sigma` | Initial noise scale | Starting exploration level |
| `sigma_min` | Minimum noise scale | Final exploration level |
| `n_steps_annealing` | Annealing duration | Steps to reach minimum |

If `sigma_min` is `None`, no annealing occurs and sigma remains constant.

Sources: [random_process.py:10-29]()

## Integration with DDPG

The exploration strategy integrates with the DDPG agent through the following interaction pattern:

```mermaid
sequenceDiagram
    participant Agent as "DDPG Agent"
    participant Actor as "Actor Network"  
    participant OU as "OrnsteinUhlenbeckProcess"
    participant Env as "Environment"
    
    Agent->>Actor: forward(state)
    Actor->>Agent: deterministic_action
    Agent->>OU: sample()
    OU->>Agent: noise
    Agent->>Agent: action = deterministic_action + noise
    Agent->>Env: step(action)
    Env->>Agent: next_state, reward
    
    Note over Agent,OU: During training only
    Note over OU: Noise anneals over time
```

The noise is typically added to the actor's output during training but not during evaluation, allowing the agent to learn a deterministic policy while maintaining exploration during learning.

### Typical Usage Pattern

1. Initialize `OrnsteinUhlenbeckProcess` with appropriate parameters for the action space
2. Reset the process state at the beginning of each episode
3. Sample noise at each timestep and add to the actor's deterministic action
4. Allow the annealing mechanism to reduce exploration over time

Sources: [random_process.py:1-49]()

## Process State Management

The random processes maintain internal state that must be properly managed:

### State Reset
The `reset_states()` method [random_process.py:48-49]() reinitializes the process state, typically called at episode boundaries to prevent noise correlation across episodes.

### State Persistence
The `x_prev` attribute maintains the previous sample value, enabling the temporal correlation that makes the Ornstein-Uhlenbeck process effective for continuous control.

Sources: [random_process.py:48-49]()

---

# Page: Environment Interface

# Environment Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [normalized_env.py](normalized_env.py)

</details>



This document describes the environment interface system in the PyTorch DDPG implementation, which provides a standardized way to interact with OpenAI Gym environments. The interface includes action space normalization to ensure compatibility with the DDPG algorithm's requirements for normalized action spaces in the range [-1, 1].

For information about the core DDPG algorithm components, see [Core DDPG Components](#3). For details about the training process that uses this environment interface, see [Training Process](#5.1).

## Environment Architecture Overview

The environment interface consists of a wrapper system that extends OpenAI Gym's functionality to provide action space normalization required by the DDPG algorithm.

### Environment Component Diagram

```mermaid
graph TB
    subgraph "Environment Interface Layer"
        NORM_ENV[NormalizedEnv<br/>"Action Space Wrapper"]
        ACTION_METHOD["_action()"]
        REVERSE_ACTION["_reverse_action()"]
    end
    
    subgraph "OpenAI Gym Layer" 
        GYM_ENV["gym.make(env_name)"]
        ACTION_WRAPPER["gym.ActionWrapper"]
        OBSERVATION_SPACE["observation_space"]
        ACTION_SPACE["action_space"]
    end
    
    subgraph "DDPG Agent Interface"
        AGENT_SELECT["agent.select_action()"]
        NORMALIZED_ACTIONS["[-1, 1] range"]
    end
    
    subgraph "Physical Environment"
        ENV_STEP["env.step()"]
        ENV_RESET["env.reset()"]
        REWARDS["rewards"]
        OBSERVATIONS["observations"]
    end
    
    NORM_ENV --> ACTION_WRAPPER
    ACTION_WRAPPER --> GYM_ENV
    
    NORM_ENV --> ACTION_METHOD
    NORM_ENV --> REVERSE_ACTION
    
    AGENT_SELECT --> NORMALIZED_ACTIONS
    NORMALIZED_ACTIONS --> ACTION_METHOD
    ACTION_METHOD --> ENV_STEP
    
    ENV_STEP --> REWARDS
    ENV_STEP --> OBSERVATIONS
    ENV_RESET --> OBSERVATIONS
    
    GYM_ENV --> OBSERVATION_SPACE
    GYM_ENV --> ACTION_SPACE
```

Sources: [normalized_env.py:1-17](), [main.py:125]()

## Action Space Normalization

The `NormalizedEnv` class implements action space normalization to transform actions from the DDPG agent's normalized output range [-1, 1] to the actual environment's action space bounds.

### Action Transformation Process

```mermaid
flowchart LR
    subgraph "Agent Output"
        AGENT_ACTION["agent.select_action()<br/>Range: [-1, 1]"]
    end
    
    subgraph "NormalizedEnv._action()"
        CALC_K["act_k = (high - low) / 2"]
        CALC_B["act_b = (high + low) / 2"]
        TRANSFORM["transformed = act_k * action + act_b"]
    end
    
    subgraph "Environment Input"
        ENV_ACTION["env.step(action)<br/>Range: [low, high]"]
    end
    
    subgraph "Reverse Transform"
        CALC_K_INV["act_k_inv = 2 / (high - low)"]
        REVERSE_CALC["original = act_k_inv * (action - act_b)"]
    end
    
    AGENT_ACTION --> CALC_K
    CALC_K --> CALC_B
    CALC_B --> TRANSFORM
    TRANSFORM --> ENV_ACTION
    
    ENV_ACTION --> CALC_K_INV
    CALC_K_INV --> REVERSE_CALC
```

### Normalization Implementation

The normalization formulas implemented in `NormalizedEnv`:

| Method | Formula | Purpose |
|--------|---------|---------|
| `_action()` | `act_k * action + act_b` | Convert [-1, 1] to [low, high] |
| `_reverse_action()` | `act_k_inv * (action - act_b)` | Convert [low, high] to [-1, 1] |

Where:
- `act_k = (action_space.high - action_space.low) / 2`
- `act_b = (action_space.high + action_space.low) / 2` 
- `act_k_inv = 2 / (action_space.high - action_space.low)`

Sources: [normalized_env.py:8-16]()

## Environment Integration

The environment interface integrates with the main training and testing workflows through standardized initialization and interaction patterns.

### Environment Initialization

```mermaid
graph TD
    subgraph "main.py Initialization"
        ARGS_PARSER["argparse.ArgumentParser()"]
        ENV_ARG["args.env<br/>(default: 'Pendulum-v0')"]
        GYM_MAKE["gym.make(args.env)"]
        NORM_WRAPPER["NormalizedEnv(gym_env)"]
    end
    
    subgraph "Environment Properties"
        OBS_SPACE["nb_states = env.observation_space.shape[0]"]
        ACTION_SPACE["nb_actions = env.action_space.shape[0]"]
    end
    
    subgraph "Agent Initialization"
        DDPG_INIT["DDPG(nb_states, nb_actions, args)"]
    end
    
    ARGS_PARSER --> ENV_ARG
    ENV_ARG --> GYM_MAKE
    GYM_MAKE --> NORM_WRAPPER
    NORM_WRAPPER --> OBS_SPACE
    NORM_WRAPPER --> ACTION_SPACE
    OBS_SPACE --> DDPG_INIT
    ACTION_SPACE --> DDPG_INIT
```

Sources: [main.py:93](), [main.py:125](), [main.py:131-135]()

### Training Loop Integration

```mermaid
sequenceDiagram
    participant Agent as "DDPG Agent"
    participant NormEnv as "NormalizedEnv"
    participant GymEnv as "Gym Environment"
    
    Note over Agent,GymEnv: Episode Start
    Agent->>NormEnv: Initial observation = env.reset()
    NormEnv->>GymEnv: reset()
    GymEnv-->>NormEnv: raw_observation
    NormEnv-->>Agent: observation
    
    loop Training Step
        Agent->>Agent: action = select_action(observation)<br/>Range: [-1, 1]
        Agent->>NormEnv: env.step(action)
        NormEnv->>NormEnv: _action() normalization<br/>[-1,1] → [low,high]
        NormEnv->>GymEnv: step(normalized_action)
        GymEnv-->>NormEnv: observation2, reward, done, info
        NormEnv-->>Agent: observation2, reward, done, info
        Agent->>Agent: observe(reward, observation2, done)
        Agent->>Agent: update_policy()
    end
```

Sources: [main.py:22-75](), [main.py:35](), [normalized_env.py:8-11]()

## Supported Environments

The system supports any OpenAI Gym environment with continuous action spaces. The default and commonly tested environments include:

| Environment | Description | Action Space | Observation Space |
|-------------|-------------|--------------|-------------------|
| `Pendulum-v0` | Inverted pendulum control | Box(1,) [-2, 2] | Box(3,) |
| `MountainCarContinuous-v0` | Continuous mountain car | Box(1,) [-1, 1] | Box(2,) |

### Environment Configuration

Environment selection is controlled through command-line arguments:

```bash
python main.py --env Pendulum-v0  # Default environment
python main.py --env MountainCarContinuous-v0  # Alternative environment
```

The environment name is passed to `gym.make()` and then wrapped with `NormalizedEnv` for action space compatibility.

Sources: [main.py:93](), [main.py:125]()

## Seed Management

The environment interface supports reproducible experiments through seed management:

```mermaid
graph LR
    subgraph "Seed Configuration"
        SEED_ARG["args.seed<br/>(default: -1)"]
        SEED_CHECK{{"seed > 0?"}}
    end
    
    subgraph "Seed Application"
        NP_SEED["np.random.seed(args.seed)"]
        ENV_SEED["env.seed(args.seed)"]
    end
    
    SEED_ARG --> SEED_CHECK
    SEED_CHECK -->|"Yes"| NP_SEED
    SEED_CHECK -->|"Yes"| ENV_SEED
```

When a positive seed value is provided, both NumPy's random number generator and the environment's random state are seeded for reproducible results.

Sources: [main.py:115](), [main.py:127-129]()

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluator.py](evaluator.py)
- [main.py](main.py)

</details>



## Purpose and Scope

This page documents the training and evaluation system that orchestrates the DDPG learning process. It covers the main training loop, testing workflow, and performance evaluation capabilities implemented in the repository. The training system coordinates between the DDPG agent, environment wrapper, and evaluation components to provide a complete reinforcement learning pipeline.

For detailed information about the core DDPG algorithm implementation, see [Core DDPG Components](#3). For environment interface details, see [Environment Interface](#4). For utility functions supporting the training process, see [Utilities and Helpers](#6).

## Training Workflow Overview

The training system is implemented primarily in the `train()` function within [main.py:16-75](). This function orchestrates the complete DDPG training pipeline, including warmup phase, policy updates, periodic evaluation, and model persistence.

### Training Workflow Diagram

```mermaid
flowchart TD
    START["train() function"] --> INIT["Initialize episode variables"]
    INIT --> RESET_CHECK{"observation == None?"}
    RESET_CHECK -->|Yes| ENV_RESET["env.reset()"]
    RESET_CHECK -->|No| ACTION_SELECT
    
    ENV_RESET --> AGENT_RESET["agent.reset(observation)"]
    AGENT_RESET --> ACTION_SELECT
    
    ACTION_SELECT{"step <= warmup?"}
    ACTION_SELECT -->|Yes| RANDOM_ACTION["agent.random_action()"]
    ACTION_SELECT -->|No| SELECT_ACTION["agent.select_action(observation)"]
    
    RANDOM_ACTION --> ENV_STEP
    SELECT_ACTION --> ENV_STEP
    ENV_STEP["env.step(action)"] --> OBSERVE["agent.observe(reward, observation2, done)"]
    
    OBSERVE --> UPDATE_CHECK{"step > warmup?"}
    UPDATE_CHECK -->|Yes| POLICY_UPDATE["agent.update_policy()"]
    UPDATE_CHECK -->|No| VALIDATE_CHECK
    POLICY_UPDATE --> VALIDATE_CHECK
    
    VALIDATE_CHECK{"step % validate_steps == 0?"}
    VALIDATE_CHECK -->|Yes| RUN_EVALUATE["evaluate(env, policy)"]
    VALIDATE_CHECK -->|No| SAVE_CHECK
    RUN_EVALUATE --> SAVE_CHECK
    
    SAVE_CHECK{"step % (num_iterations/3) == 0?"}
    SAVE_CHECK -->|Yes| SAVE_MODEL["agent.save_model(output)"]
    SAVE_CHECK -->|No| UPDATE_VARS
    SAVE_MODEL --> UPDATE_VARS
    
    UPDATE_VARS["Update step, episode_steps, episode_reward"] --> DONE_CHECK{"done?"}
    DONE_CHECK -->|No| CONTINUE_CHECK{"step < num_iterations?"}
    DONE_CHECK -->|Yes| EPISODE_END["Reset episode variables"]
    
    EPISODE_END --> CONTINUE_CHECK
    CONTINUE_CHECK -->|Yes| RESET_CHECK
    CONTINUE_CHECK -->|No| END["Training Complete"]
```

Sources: [main.py:16-75]()

### Key Training Components

| Component | Function/Class | Purpose |
|-----------|---------------|---------|
| Main Training Loop | `train()` | Orchestrates entire training process |
| Warmup Phase | [main.py:29-30]() | Random action sampling before policy updates |
| Policy Updates | [main.py:42-43]() | DDPG agent learning from experience |
| Validation | [main.py:46-49]() | Periodic performance evaluation |
| Model Saving | [main.py:52-53]() | Intermediate model checkpoints |

Sources: [main.py:16-75]()

## Testing Workflow

The testing system is implemented in the `test()` function within [main.py:76-86](). This function loads a trained model and evaluates its performance across multiple episodes without exploration noise.

### Testing Process Flow

```mermaid
flowchart TD
    TEST_START["test() function"] --> LOAD_MODEL["agent.load_weights(model_path)"]
    LOAD_MODEL --> SET_EVAL_MODE["agent.is_training = False; agent.eval()"]
    SET_EVAL_MODE --> CREATE_POLICY["policy = lambda x: agent.select_action(x, decay_epsilon=False)"]
    
    CREATE_POLICY --> EPISODE_LOOP["for i in range(num_episodes)"]
    EPISODE_LOOP --> RUN_EVALUATE["evaluate(env, policy, debug=debug, visualize=visualize, save=False)"]
    RUN_EVALUATE --> LOG_RESULT{"debug?"}
    LOG_RESULT -->|Yes| PRINT_REWARD["prYellow('[Evaluate] #{}: mean_reward:{}')"]
    LOG_RESULT -->|No| NEXT_EPISODE
    PRINT_REWARD --> NEXT_EPISODE
    
    NEXT_EPISODE --> MORE_EPISODES{"i < num_episodes - 1?"}
    MORE_EPISODES -->|Yes| EPISODE_LOOP
    MORE_EPISODES -->|No| TEST_END["Testing Complete"]
```

Sources: [main.py:76-86]()

### Testing Configuration

The testing process supports several key configurations:

- **Model Loading**: Uses `agent.load_weights()` to restore trained parameters
- **Evaluation Mode**: Sets `agent.is_training = False` to disable training behavior
- **Deterministic Policy**: Uses `decay_epsilon=False` to eliminate exploration noise
- **Visualization**: Optional environment rendering via `visualize=True`

Sources: [main.py:78-81]()

## Evaluation System Architecture

The evaluation system is implemented in the `Evaluator` class within [evaluator.py:8-70](). This component provides standardized performance assessment and progress tracking throughout training.

### Evaluator Class Integration

```mermaid
graph TB
    subgraph "Training Context"
        TRAIN_FUNC["train() function"]
        AGENT["DDPG agent"]
        ENV["NormalizedEnv env"]
    end
    
    subgraph "Evaluator Class"
        EVALUATOR["Evaluator.__init__()"]
        CALL_METHOD["Evaluator.__call__()"]
        SAVE_RESULTS["Evaluator.save_results()"]
        RESULTS_ARRAY["self.results numpy.array"]
    end
    
    subgraph "Output Artifacts"
        PNG_PLOT["validate_reward.png"]
        MAT_DATA["validate_reward.mat"]
    end
    
    TRAIN_FUNC --> EVALUATOR
    EVALUATOR --> CALL_METHOD
    CALL_METHOD --> AGENT
    CALL_METHOD --> ENV
    CALL_METHOD --> RESULTS_ARRAY
    CALL_METHOD --> SAVE_RESULTS
    SAVE_RESULTS --> PNG_PLOT
    SAVE_RESULTS --> MAT_DATA
```

Sources: [evaluator.py:8-70](), [main.py:136-137]()

### Evaluator Parameters

| Parameter | Type | Purpose | Source Line |
|-----------|------|---------|-------------|
| `num_episodes` | int | Episodes per evaluation run | [evaluator.py:10]() |
| `interval` | int | Training steps between evaluations | [evaluator.py:13]() |
| `save_path` | str | Directory for output files | [evaluator.py:14]() |
| `max_episode_length` | int | Episode length limit | [evaluator.py:12]() |

Sources: [evaluator.py:10-15]()

### Evaluation Process

The evaluation process is implemented in the `__call__` method and follows this sequence:

1. **Episode Loop**: Runs `self.num_episodes` evaluation episodes
2. **Policy Execution**: Uses the provided policy function for action selection  
3. **Reward Accumulation**: Tracks episode rewards in `result` array
4. **Results Storage**: Updates `self.results` with new performance data
5. **Visualization**: Generates performance plots and saves data files

Sources: [evaluator.py:17-57]()

## Performance Monitoring and Visualization

The evaluation system automatically generates performance visualizations through the `save_results()` method.

### Visualization Output

The system produces two types of output files:

- **PNG Plot**: Error bar plot showing mean reward ± standard deviation over training steps
- **MAT File**: MATLAB-compatible data file containing raw results array

### Plot Generation Process

```mermaid
flowchart LR
    RESULTS_ARRAY["self.results array"] --> COMPUTE_STATS["Calculate mean and std"]
    COMPUTE_STATS --> CREATE_X["x = training steps"]
    CREATE_X --> MATPLOTLIB["plt.errorbar(x, y, yerr=error)"]
    MATPLOTLIB --> SAVE_PNG["plt.savefig(fn+'.png')"]
    
    RESULTS_ARRAY --> SAVE_MAT["savemat(fn+'.mat', {'reward':self.results})"]
```

Sources: [evaluator.py:59-70]()

## Integration with Command Line Interface

The training and evaluation system integrates with the command line interface through several key parameters:

| Argument | Default | Purpose | Usage in Training |
|----------|---------|---------|-------------------|
| `--mode` | 'train' | Operation mode | Selects `train()` vs `test()` function |
| `--train_iter` | 200000 | Training iterations | Passed to `train()` as `num_iterations` |
| `--validate_episodes` | 20 | Episodes per evaluation | Used by `Evaluator.__init__()` |
| `--validate_steps` | 2000 | Steps between evaluations | Controls validation frequency |
| `--warmup` | 100 | Random action steps | Warmup phase duration |
| `--max_episode_length` | 500 | Episode length limit | Environment termination condition |

Sources: [main.py:92-116](), [main.py:139-145]()

## Training Progress and Model Persistence

The training system implements automatic model saving at regular intervals to ensure progress is preserved:

- **Checkpoint Frequency**: Models saved every `num_iterations/3` steps
- **Save Location**: Uses `args.output` directory structure  
- **Final Model**: Saved at training completion via `agent.save_model()`

The model persistence integrates with the utility function `get_output_folder()` to create organized directory structures for different experimental runs.

Sources: [main.py:52-53](), [main.py:121]()

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ddpg.py](ddpg.py)
- [main.py](main.py)

</details>



## Purpose and Scope

This document details the training process implementation in the PyTorch DDPG codebase, covering the main training loop, warmup phase, policy updates, and model persistence. The training process orchestrates environment interaction, experience collection, and neural network updates to learn optimal policies.

For information about the performance evaluation system that runs during training, see [Performance Evaluation](#5.2). For details about the core DDPG agent implementation, see [DDPG Agent](#3.1).

## Training Loop Overview

The training process is implemented in the `train` function in [main.py:16-75]() and follows a structured approach with distinct phases and periodic operations.

### Main Training Flow

```mermaid
flowchart TD
    START["train(num_iterations, agent, env, evaluate, validate_steps, output)"] --> INIT["Initialize variables<br/>step=0, episode=0<br/>episode_steps=0, episode_reward=0"]
    
    INIT --> LOOP_CHECK{"step < num_iterations"}
    LOOP_CHECK -->|No| END["Training Complete"]
    
    LOOP_CHECK -->|Yes| ENV_RESET{"observation is None"}
    ENV_RESET -->|Yes| RESET_ENV["observation = env.reset()<br/>agent.reset(observation)"]
    ENV_RESET -->|No| ACTION_SELECT
    
    RESET_ENV --> ACTION_SELECT{"step <= args.warmup"}
    ACTION_SELECT -->|Yes| RANDOM_ACTION["action = agent.random_action()"]
    ACTION_SELECT -->|No| POLICY_ACTION["action = agent.select_action(observation)"]
    
    RANDOM_ACTION --> ENV_STEP["observation2, reward, done, info = env.step(action)"]
    POLICY_ACTION --> ENV_STEP
    
    ENV_STEP --> MAX_LENGTH_CHECK{"max_episode_length reached"}
    MAX_LENGTH_CHECK -->|Yes| FORCE_DONE["done = True"]
    MAX_LENGTH_CHECK -->|No| AGENT_OBSERVE
    
    FORCE_DONE --> AGENT_OBSERVE["agent.observe(reward, observation2, done)"]
    
    AGENT_OBSERVE --> WARMUP_CHECK{"step > args.warmup"}
    WARMUP_CHECK -->|Yes| POLICY_UPDATE["agent.update_policy()"]
    WARMUP_CHECK -->|No| EVAL_CHECK
    
    POLICY_UPDATE --> EVAL_CHECK{"evaluate != None AND<br/>step % validate_steps == 0"}
    EVAL_CHECK -->|Yes| RUN_EVAL["validate_reward = evaluate(env, policy)"]
    EVAL_CHECK -->|No| SAVE_CHECK
    
    RUN_EVAL --> SAVE_CHECK{"step % int(num_iterations/3) == 0"}
    SAVE_CHECK -->|Yes| SAVE_MODEL["agent.save_model(output)"]
    SAVE_CHECK -->|No| UPDATE_VARS
    
    SAVE_MODEL --> UPDATE_VARS["step += 1<br/>episode_steps += 1<br/>episode_reward += reward<br/>observation = observation2"]
    
    UPDATE_VARS --> EPISODE_DONE{"done"}
    EPISODE_DONE -->|Yes| EPISODE_END["Append final experience<br/>Reset episode variables<br/>episode += 1"]
    EPISODE_DONE -->|No| LOOP_CHECK
    
    EPISODE_END --> LOOP_CHECK
```

Sources: [main.py:16-75]()

## Phase-Based Training Process

The training process operates in two distinct phases controlled by the `warmup` parameter.

### Training Phases

| Phase | Condition | Action Selection | Policy Updates | Purpose |
|-------|-----------|------------------|----------------|---------|
| Warmup | `step <= args.warmup` | `agent.random_action()` | None | Fill replay buffer with random experiences |
| Normal Training | `step > args.warmup` | `agent.select_action(observation)` | `agent.update_policy()` | Learn optimal policy through DDPG updates |

### Phase Implementation Details

```mermaid
flowchart LR
    subgraph "Warmup Phase"
        WARMUP_START["step <= args.warmup"] --> RANDOM["agent.random_action()"]
        RANDOM --> STORE_ONLY["Store experience only<br/>No policy updates"]
    end
    
    subgraph "Normal Training Phase"  
        NORMAL_START["step > args.warmup"] --> POLICY_SELECT["agent.select_action(observation)"]
        POLICY_SELECT --> FULL_UPDATE["Store experience AND<br/>agent.update_policy()"]
    end
    
    STORE_ONLY --> TRANSITION["Warmup Complete"]
    TRANSITION --> NORMAL_START
```

Sources: [main.py:29-32](), [main.py:42-43]()

## Policy Update Mechanism

The policy update process is handled by the `DDPG.update_policy()` method, which implements the core DDPG learning algorithm.

### Update Process Flow

```mermaid
flowchart TD
    UPDATE_START["agent.update_policy()"] --> SAMPLE["memory.sample_and_split(batch_size)"]
    
    SAMPLE --> BATCH_DATA["state_batch, action_batch,<br/>reward_batch, next_state_batch,<br/>terminal_batch"]
    
    BATCH_DATA --> TARGET_Q["next_q_values = critic_target([<br/>next_state_batch,<br/>actor_target(next_state_batch)<br/>])"]
    
    TARGET_Q --> Q_TARGET["target_q_batch = reward_batch +<br/>discount * terminal_batch * next_q_values"]
    
    Q_TARGET --> CRITIC_LOSS["value_loss = MSELoss(<br/>critic([state_batch, action_batch]),<br/>target_q_batch<br/>)"]
    
    CRITIC_LOSS --> CRITIC_BACKWARD["value_loss.backward()<br/>critic_optim.step()"]
    
    CRITIC_BACKWARD --> ACTOR_LOSS["policy_loss = -critic([<br/>state_batch,<br/>actor(state_batch)<br/>]).mean()"]
    
    ACTOR_LOSS --> ACTOR_BACKWARD["policy_loss.backward()<br/>actor_optim.step()"]
    
    ACTOR_BACKWARD --> TARGET_UPDATE["soft_update(actor_target, actor, tau)<br/>soft_update(critic_target, critic, tau)"]
```

Sources: [ddpg.py:62-101]()

## Experience Management

The training process manages experience collection and episode boundaries through the agent's observation system.

### Experience Collection Flow

```mermaid
sequenceDiagram
    participant Training as "train() function"
    participant Agent as "DDPG Agent"  
    participant Memory as "SequentialMemory"
    participant Env as "Environment"

    Training->>Agent: "observe(reward, observation2, done)"
    Agent->>Memory: "memory.append(s_t, a_t, r_t, done)"
    Agent->>Agent: "s_t = s_t1"
    
    alt Episode Complete (done=True)
        Training->>Memory: "memory.append(observation, action, 0.0, False)"
        Training->>Training: "Reset episode variables"
    end
```

The final experience append at episode end [main.py:64-68]() ensures the terminal state is properly recorded with zero reward and `done=False` to maintain the experience sequence structure.

Sources: [main.py:41](), [main.py:64-68](), [ddpg.py:114-117]()

## Evaluation and Validation

The training process includes periodic evaluation to monitor learning progress.

### Evaluation Schedule

| Evaluation Type | Frequency | Condition | Action |
|----------------|-----------|-----------|---------|
| Validation | Every `validate_steps` | `step % validate_steps == 0` | Run `evaluate(env, policy)` |
| Model Saving | 3 times per training | `step % int(num_iterations/3) == 0` | `agent.save_model(output)` |

### Evaluation Implementation

```mermaid
flowchart TD
    EVAL_TRIGGER["step % validate_steps == 0<br/>AND evaluate != None"] --> POLICY_LAMBDA["policy = lambda x:<br/>agent.select_action(x, decay_epsilon=False)"]
    
    POLICY_LAMBDA --> RUN_EVALUATION["validate_reward = evaluate(<br/>env, policy,<br/>debug=False, visualize=False<br/>)"]
    
    RUN_EVALUATION --> DEBUG_OUTPUT{"debug mode"}
    DEBUG_OUTPUT -->|Yes| PRINT_RESULT["print validation reward"]
    DEBUG_OUTPUT -->|No| CONTINUE["Continue training"]
```

The evaluation uses `decay_epsilon=False` to ensure deterministic policy evaluation without exploration noise.

Sources: [main.py:46-49]()

## Model Persistence

The training process saves model checkpoints at regular intervals and maintains the final trained model.

### Saving Strategy

```mermaid
flowchart TD
    subgraph "Periodic Saving"
        PERIODIC_CHECK["step % int(num_iterations/3) == 0"] --> SAVE_CHECKPOINT["agent.save_model(output)"]
    end
    
    subgraph "Model Save Implementation"
        SAVE_CHECKPOINT --> SAVE_ACTOR["torch.save(actor.state_dict(),<br/>'{}/actor.pkl'.format(output))"]
        SAVE_CHECKPOINT --> SAVE_CRITIC["torch.save(critic.state_dict(),<br/>'{}/critic.pkl'.format(output))"]
    end
```

The system saves models three times during training (at 33%, 66%, and 100% completion) to provide checkpoints for recovery and analysis.

Sources: [main.py:52-53](), [ddpg.py:153-161]()

## Training Configuration

The training process accepts multiple configuration parameters that control its behavior:

| Parameter | Type | Purpose | Default Usage |
|-----------|------|---------|---------------|
| `num_iterations` | int | Total training steps | `args.train_iter` (200000) |
| `warmup` | int | Steps for random exploration | `args.warmup` (100) |
| `validate_steps` | int | Steps between evaluations | `args.validate_steps` (2000) |
| `max_episode_length` | int | Maximum steps per episode | `args.max_episode_length` (500) |

Sources: [main.py:16](), [main.py:98](), [main.py:108-109](), [main.py:113]()

---

# Page: Performance Evaluation

# Performance Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluator.py](evaluator.py)
- [output/MountainCarContinuous-v0-run0/validate_reward.png](output/MountainCarContinuous-v0-run0/validate_reward.png)
- [output/Pendulum-v0-run0/validate_reward.png](output/Pendulum-v0-run0/validate_reward.png)

</details>



## Purpose and Scope

The Performance Evaluation system provides mechanisms to assess and monitor the performance of trained DDPG agents during the training process. This system executes validation episodes at regular intervals, collects performance metrics, and generates visualizations to track learning progress over time.

For information about the core training process, see [Training Process](#5.1). For details about the neural network architectures being evaluated, see [Neural Network Models](#3.2).

## System Overview

The performance evaluation system is implemented through the `Evaluator` class, which serves as a standalone component that can be invoked during training to assess agent performance. The system runs deterministic evaluation episodes (without exploration noise) and tracks reward statistics across multiple evaluation runs.

### Evaluation System Architecture

```mermaid
graph TB
    subgraph "Performance Evaluation System"
        EVAL[Evaluator]
        POLICY[Policy/Agent]
        ENV[Environment]
        
        subgraph "Output Generation"
            PLOTS[matplotlib plots]
            MATFILES[scipy .mat files]
            STATS[Performance Statistics]
        end
        
        subgraph "Evaluation Configuration"
            EPISODES[num_episodes]
            INTERVAL[interval]
            SAVEPATH[save_path]
            MAXLEN[max_episode_length]
        end
    end
    
    EVAL --> POLICY
    EVAL --> ENV
    EVAL --> PLOTS
    EVAL --> MATFILES
    EVAL --> STATS
    
    EPISODES --> EVAL
    INTERVAL --> EVAL
    SAVEPATH --> EVAL
    MAXLEN --> EVAL
```

*Sources: [evaluator.py:8-70](), System architecture diagrams*

## Core Components

### Evaluator Class

The `Evaluator` class in [evaluator.py:8-70]() is the primary component responsible for performance assessment. It maintains evaluation state and orchestrates the evaluation process.

#### Class Structure and Initialization

```mermaid
classDiagram
    class Evaluator {
        -num_episodes: int
        -max_episode_length: int
        -interval: int
        -save_path: str
        -results: np.array
        -is_training: bool
        +__init__(num_episodes, interval, save_path, max_episode_length)
        +__call__(env, policy, debug, visualize, save)
        +save_results(filename)
    }
    
    class Environment {
        +reset()
        +step(action)
        +render(mode)
    }
    
    class Policy {
        +__call__(observation)
    }
    
    Evaluator --> Environment : "evaluates with"
    Evaluator --> Policy : "tests"
```

*Sources: [evaluator.py:8-16](), [evaluator.py:17-57](), [evaluator.py:59-70]()*

The constructor [evaluator.py:10-16]() initializes key parameters:
- `num_episodes`: Number of episodes to run per evaluation
- `interval`: Training step intervals between evaluations  
- `save_path`: Directory path for saving outputs
- `max_episode_length`: Optional episode truncation limit
- `results`: NumPy array storing reward history across evaluations

## Evaluation Process Workflow

### Episode Execution Flow

```mermaid
flowchart TD
    START[Evaluation Start] --> INIT_STATE[Set is_training=False]
    INIT_STATE --> EPISODE_LOOP[For each episode]
    
    EPISODE_LOOP --> RESET[env.reset()]
    RESET --> INIT_VARS[Initialize episode_steps=0, episode_reward=0]
    
    INIT_VARS --> STEP_LOOP[Episode Step Loop]
    STEP_LOOP --> GET_ACTION[action = policy(observation)]
    GET_ACTION --> ENV_STEP[observation, reward, done, info = env.step(action)]
    
    ENV_STEP --> CHECK_LENGTH{max_episode_length reached?}
    CHECK_LENGTH -->|Yes| SET_DONE[done = True]
    CHECK_LENGTH -->|No| CHECK_VISUALIZE{visualize?}
    
    SET_DONE --> CHECK_VISUALIZE
    CHECK_VISUALIZE -->|Yes| RENDER[env.render('human')]
    CHECK_VISUALIZE -->|No| UPDATE_REWARD[episode_reward += reward]
    RENDER --> UPDATE_REWARD
    
    UPDATE_REWARD --> INCREMENT[episode_steps += 1]
    INCREMENT --> CHECK_DONE{done?}
    CHECK_DONE -->|No| STEP_LOOP
    CHECK_DONE -->|Yes| STORE_RESULT[Store episode_reward]
    
    STORE_RESULT --> MORE_EPISODES{More episodes?}
    MORE_EPISODES -->|Yes| EPISODE_LOOP
    MORE_EPISODES -->|No| COMPUTE_STATS[Compute mean reward]
    
    COMPUTE_STATS --> SAVE_OPTION{save=True?}
    SAVE_OPTION -->|Yes| SAVE_RESULTS[Call save_results()]
    SAVE_OPTION -->|No| RETURN_MEAN[Return mean reward]
    SAVE_RESULTS --> RETURN_MEAN
```

*Sources: [evaluator.py:17-57]()*

The evaluation process in the `__call__` method [evaluator.py:17-57]() follows these key steps:

1. **State Setup**: Sets `is_training = False` to ensure deterministic policy behavior
2. **Episode Loop**: Iterates through `num_episodes` evaluation episodes
3. **Environment Reset**: Calls `env.reset()` to initialize each episode
4. **Action Selection**: Uses the policy to select actions deterministically
5. **Environment Step**: Executes actions and observes rewards
6. **Episode Termination**: Handles both natural episode termination and length limits
7. **Result Storage**: Accumulates episode rewards in the results array

### Output Generation Process

The evaluation system generates comprehensive outputs through the `save_results` method [evaluator.py:59-70]():

```mermaid
flowchart LR
    RESULTS[self.results array] --> COMPUTE_STATS[Compute Statistics]
    
    COMPUTE_STATS --> MEAN[y = np.mean(results, axis=0)]
    COMPUTE_STATS --> STD[error = np.std(results, axis=0)]
    
    MEAN --> PLOT_DATA[Prepare Plot Data]
    STD --> PLOT_DATA
    
    PLOT_DATA --> X_AXIS[x = range(0, shape[1]*interval, interval)]
    X_AXIS --> CREATE_PLOT[Create matplotlib figure]
    
    CREATE_PLOT --> CONFIGURE_PLOT[Set xlabel, ylabel, errorbar]
    CONFIGURE_PLOT --> SAVE_PNG[Save as .png file]
    
    RESULTS --> SAVE_MAT[Save as .mat file using savemat]
```

*Sources: [evaluator.py:59-70]()*

## Output Artifacts

The evaluation system produces two types of output files:

### Validation Plots
- **Format**: PNG images with error bars showing mean ± standard deviation
- **X-axis**: Training timesteps (using `interval` parameter)
- **Y-axis**: Average reward across evaluation episodes
- **Filename Pattern**: `{save_path}/validate_reward.png`

### Data Files  
- **Format**: MATLAB `.mat` files containing raw evaluation data
- **Content**: Complete reward matrix with shape `(num_episodes, num_evaluations)`
- **Filename Pattern**: `{save_path}/validate_reward.mat`

*Sources: [evaluator.py:64-70](), [output/MountainCarContinuous-v0-run0/validate_reward.png:1-1](), [output/Pendulum-v0-run0/validate_reward.png:1-1]()*

## Integration with Training Pipeline

### Training Integration Points

```mermaid
sequenceDiagram
    participant MAIN as main.py
    participant DDPG as ddpg.DDPG
    participant EVAL as Evaluator
    participant ENV as Environment
    
    MAIN->>EVAL: Initialize evaluator
    MAIN->>DDPG: Initialize agent
    
    loop Training Loop
        MAIN->>DDPG: agent.update_policy()
        
        alt Validation Time
            MAIN->>EVAL: evaluator(env, agent.select_action)
            EVAL->>ENV: Run evaluation episodes
            ENV-->>EVAL: Episode rewards
            EVAL->>EVAL: save_results()
            EVAL-->>MAIN: Return mean reward
        end
    end
```

*Sources: System architecture diagrams, [evaluator.py:17-57]()*

The evaluator integrates with the main training pipeline by:

1. **Initialization**: Created during training setup with specified parameters
2. **Periodic Invocation**: Called at regular training intervals for validation
3. **Policy Testing**: Receives the current policy/agent for deterministic evaluation  
4. **Environment Interface**: Uses the same environment as training but without exploration noise
5. **Progress Monitoring**: Generates plots and data files to track learning progress

The evaluation system operates independently from the training loop, ensuring that validation episodes do not interfere with the learning process while providing crucial feedback on agent performance.

*Sources: [evaluator.py:8-70](), Training pipeline integration patterns*

---

# Page: Utilities and Helpers

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [util.py](util.py)

</details>



This page documents the utility functions and helper modules that provide essential support functionality across the DDPG implementation. These utilities handle tensor operations, GPU management, network parameter updates, console output formatting, and experiment organization.

The utilities are primarily contained in [util.py]() and serve as foundational building blocks used by the core DDPG components. For information about the main DDPG algorithm implementation, see [DDPG Agent](#3.1). For details about training orchestration, see [Training Process](#5.1).

## CUDA and GPU Management

The codebase automatically detects and configures GPU usage through global variables that determine tensor types and device placement throughout the system.

| Variable | Purpose | Value |
|----------|---------|-------|
| `USE_CUDA` | GPU availability flag | `torch.cuda.is_available()` |
| `FLOAT` | Default tensor type | `torch.cuda.FloatTensor` or `torch.FloatTensor` |

These variables are used system-wide to ensure consistent device placement for all tensors and computations. The `FLOAT` variable particularly serves as the default dtype parameter in tensor conversion functions.

Sources: [util.py:6-7]()

## Tensor Conversion Utilities

The system provides bidirectional conversion functions between NumPy arrays and PyTorch tensors, with automatic GPU handling.

### NumPy to Tensor Conversion

The `to_tensor` function converts NumPy arrays to PyTorch Variables with configurable properties:

```python
to_tensor(ndarray, volatile=False, requires_grad=False, dtype=FLOAT)
```

**Parameters:**
- `ndarray`: Input NumPy array
- `volatile`: Deprecated PyTorch flag for inference mode  
- `requires_grad`: Enable gradient computation
- `dtype`: Target tensor type (defaults to `FLOAT`)

### Tensor to NumPy Conversion

The `to_numpy` function extracts NumPy arrays from PyTorch tensors with automatic CPU transfer:

```python
to_numpy(var)
```

The function handles GPU tensors by automatically transferring them to CPU before conversion.

Sources: [util.py:18-24]()

## Network Parameter Update Functions

Critical functions for implementing the DDPG target network update mechanism, which maintains slowly-changing target networks for stable learning.

### Soft Update Mechanism

The `soft_update` function implements polyak averaging for gradual target network updates:

```python
soft_update(target, source, tau)
```

**Implementation:**
```
target_param = target_param * (1.0 - tau) + source_param * tau
```

Where `tau` is the soft update coefficient, typically set to small values (e.g., 0.001) for gradual updates.

### Hard Update Mechanism

The `hard_update` function performs complete parameter copying:

```python
hard_update(target, source)
```

This directly copies all parameters from source to target network, typically used for initialization.

Sources: [util.py:26-34]()

## Target Network Update Integration

```mermaid
graph TD
    subgraph "DDPG Agent Network Updates"
        ACTOR["actor (source network)"]
        CRITIC["critic (source network)"]
        ACTOR_TARGET["actor_target"]
        CRITIC_TARGET["critic_target"]
    end
    
    subgraph "util.py Functions"
        SOFT_UPDATE["soft_update(target, source, tau)"]
        HARD_UPDATE["hard_update(target, source)"]
    end
    
    subgraph "Update Timing"
        INIT["Initialization"]
        TRAINING["Every Training Step"]
    end
    
    INIT --> HARD_UPDATE
    TRAINING --> SOFT_UPDATE
    
    HARD_UPDATE --> ACTOR_TARGET
    HARD_UPDATE --> CRITIC_TARGET
    
    SOFT_UPDATE --> ACTOR_TARGET  
    SOFT_UPDATE --> CRITIC_TARGET
    
    ACTOR --> SOFT_UPDATE
    CRITIC --> SOFT_UPDATE
    ACTOR --> HARD_UPDATE
    CRITIC --> HARD_UPDATE
```

Sources: [util.py:26-34]()

## Console Output Utilities

The system provides colored print functions for enhanced debugging and logging output during training and evaluation.

### Available Color Functions

| Function | Color | Use Case |
|----------|-------|----------|
| `prRed` | Red | Errors, critical issues |
| `prGreen` | Green | Success messages |
| `prYellow` | Yellow | Warnings |
| `prLightPurple` | Light Purple | Information |
| `prPurple` | Purple | Debug output |
| `prCyan` | Cyan | Highlights |
| `prLightGray` | Light Gray | Secondary info |
| `prBlack` | Black | Low priority |

Each function takes a string parameter and outputs it with ANSI color codes for terminal display.

Sources: [util.py:9-16]()

## Experiment Organization

The `get_output_folder` function provides automatic experiment directory management with run numbering for organized output storage.

### Directory Structure Logic

```mermaid
graph TD
    subgraph "Experiment Organization"
        PARENT["parent_dir/"]
        ENV1["Pendulum-v0-run0/"]
        ENV2["Pendulum-v0-run1/"]
        ENV3["MountainCarContinuous-v0-run0/"]
        
        PARENT --> ENV1
        PARENT --> ENV2  
        PARENT --> ENV3
    end
    
    subgraph "get_output_folder Function Flow"
        START["get_output_folder(parent_dir, env_name)"]
        CREATE_PARENT["os.makedirs(parent_dir, exist_ok=True)"]
        SCAN["Scan existing folders"]
        FIND_MAX["Find highest run number"]
        INCREMENT["experiment_id += 1"]
        BUILD_PATH["parent_dir/env_name-run{id}"]
        CREATE_DIR["Create output directory"]
        
        START --> CREATE_PARENT
        CREATE_PARENT --> SCAN
        SCAN --> FIND_MAX
        FIND_MAX --> INCREMENT
        INCREMENT --> BUILD_PATH
        BUILD_PATH --> CREATE_DIR
    end
```

**Function Signature:**
```python
get_output_folder(parent_dir, env_name)
```

**Algorithm:**
1. Creates parent directory if it doesn't exist
2. Scans existing subdirectories for run numbers
3. Identifies the highest existing run number
4. Creates new directory with incremented run number
5. Returns the full path to the new experiment directory

**Naming Convention:**
- Format: `{env_name}-run{experiment_id}`
- Example: `Pendulum-v0-run3`

Sources: [util.py:36-71]()

## Integration with Core Components

The utilities integrate extensively with the core DDPG system components, providing essential infrastructure services.

```mermaid
graph TB
    subgraph "util.py Functions"
        CUDA_MGMT["USE_CUDA, FLOAT<br/>GPU Management"]
        TENSOR_CONV["to_tensor, to_numpy<br/>Tensor Conversion"] 
        NET_UPDATE["soft_update, hard_update<br/>Network Updates"]
        OUTPUT_MGMT["get_output_folder<br/>Directory Management"]
        COLORS["prRed, prGreen, etc.<br/>Console Output"]
    end
    
    subgraph "Core DDPG Components"
        DDPG_AGENT["DDPG class<br/>(ddpg.py)"]
        NETWORKS["Actor, Critic<br/>(model.py)"]
        MEMORY["SequentialMemory<br/>(memory.py)"]
        EVALUATOR["Evaluator<br/>(evaluator.py)"]
        MAIN["main.py<br/>Orchestrator"]
    end
    
    CUDA_MGMT --> DDPG_AGENT
    CUDA_MGMT --> NETWORKS
    CUDA_MGMT --> MEMORY
    
    TENSOR_CONV --> DDPG_AGENT
    TENSOR_CONV --> MEMORY
    
    NET_UPDATE --> DDPG_AGENT
    
    OUTPUT_MGMT --> MAIN
    OUTPUT_MGMT --> EVALUATOR
    
    COLORS --> MAIN
    COLORS --> EVALUATOR
```

**Key Integration Points:**

1. **DDPG Agent**: Uses tensor conversion, network updates, and GPU management
2. **Neural Networks**: Leverage GPU management for device placement
3. **Memory System**: Utilizes tensor conversion for experience storage
4. **Training Loop**: Employs network updates and directory management
5. **Evaluation**: Uses output management and colored logging

Sources: [util.py:1-74]()

---

# Page: Configuration and Setup

# Configuration and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.rst](README.rst)

</details>



This page covers the project configuration, dependencies, licensing, and development environment setup for the PyTorch DDPG implementation. It provides guidance for setting up the development environment, understanding project dependencies, and configuring the system for training and testing.

For information about running training and testing workflows, see [Getting Started](#2). For details about the output artifacts and model checkpoints generated during execution, see [Output and Results](#8).

## Project Licensing

The PyTorch DDPG implementation is distributed under the Apache License 2.0, providing broad permissions for use, modification, and distribution. The license permits commercial use, modification, distribution, and private use while requiring preservation of copyright and license notices.

**Key License Terms:**
- **Permissions**: Commercial use, modification, distribution, patent use, private use
- **Conditions**: Include license and copyright notice, state changes made to the code
- **Limitations**: No trademark use, no warranty provided, limited liability

Sources: [LICENSE:1-202]()

## Dependencies and Requirements

The project requires specific versions of core dependencies to ensure compatibility with the DDPG implementation.

### Core Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| Python | 3.4+ | Runtime environment |
| PyTorch | 0.1.9 | Neural network framework |
| OpenAI Gym | Latest | Reinforcement learning environments |

### Additional Dependencies

The implementation leverages utility functions from the `keras-rl` repository for components like replay buffer and random processes, though these are integrated directly into the codebase rather than as external dependencies.

**Dependency Flow:**
```mermaid
graph TD
    Python["Python 3.4+"] --> PyTorch["PyTorch 0.1.9"]
    Python --> Gym["OpenAI Gym"]
    PyTorch --> DDPG["DDPG Agent"]
    Gym --> NormEnv["NormalizedEnv"]
    DDPG --> Networks["Actor/Critic Networks"]
    NormEnv --> EnvInterface["Environment Interface"]
    
    subgraph "Integrated Components"
        KerasRL["keras-rl utilities"] --> Memory["SequentialMemory"]
        KerasRL --> RandomProcess["OrnsteinUhlenbeck"]
    end
    
    DDPG --> Memory
    DDPG --> RandomProcess
```

Sources: [README.rst:9-13]()

## Development Environment Setup

### Project Structure

The project follows a standard Python package structure with specific directories for outputs and development artifacts.

```mermaid
graph TD
    Root["Project Root"] --> Source["Source Files"]
    Root --> Output["output/"]
    Root --> Config["Configuration Files"]
    
    Source --> MainPy["main.py"]
    Source --> DDPGPy["ddpg.py"] 
    Source --> ModelPy["model.py"]
    Source --> UtilPy["util.py"]
    Source --> OtherPy["Other .py files"]
    
    Output --> EnvRuns["Environment Run Directories"]
    EnvRuns --> Models["*.pkl model files"]
    EnvRuns --> Plots["*.png validation plots"]
    
    Config --> License["LICENSE"]
    Config --> Readme["README.rst"]
    Config --> Gitignore[".gitignore"]
```

### Excluded Files and Directories

The development environment excludes several categories of files from version control:

**Output Artifacts:**
- `output/*` - All training results and model checkpoints

**Python Runtime:**
- `__pycache__/` - Compiled Python bytecode
- `*.py[cod]` - Python compiled files
- `*.so` - C extension binaries

**Development Tools:**
- `.coverage*` - Code coverage reports
- `.hypothesis/` - Hypothesis testing cache
- `venv/`, `ENV/` - Virtual environments
- `.ipynb_checkpoints` - Jupyter notebook checkpoints

**Distribution:**
- `build/`, `dist/` - Package build artifacts
- `*.egg-info/` - Package metadata

Sources: [.gitignore:1-92]()

### Environment Variables and CUDA

The implementation includes CUDA support for GPU acceleration. The utility functions in `util.py` handle GPU memory management and tensor operations, requiring proper CUDA configuration when available.

## Configuration Options

### Command Line Interface

The system provides command-line configuration through `main.py` with support for different operational modes and environment-specific parameters.

**Basic Training Configuration:**
```bash
./main.py --debug
```

**Environment-Specific Configuration:**
```bash
./main.py --env MountainCarContinuous-v0 --validate_episodes 100 --max_episode_length 2500 --ou_sigma 0.5 --debug
```

**Testing Configuration:**
```bash
./main.py --mode test --debug
```

### Configuration Flow

```mermaid
flowchart TD
    CLI["Command Line Arguments"] --> Parser["Argument Parser"]
    Parser --> EnvConfig["Environment Configuration"]
    Parser --> TrainConfig["Training Configuration"] 
    Parser --> TestConfig["Testing Configuration"]
    Parser --> DebugConfig["Debug Configuration"]
    
    EnvConfig --> EnvName["--env Environment Name"]
    EnvConfig --> MaxEpisodes["--validate_episodes"]
    EnvConfig --> EpisodeLength["--max_episode_length"]
    
    TrainConfig --> NoiseParams["--ou_sigma Noise Parameters"]
    TrainConfig --> LearningParams["Learning Rate Parameters"]
    
    TestConfig --> Mode["--mode test"]
    
    DebugConfig --> DebugFlag["--debug Verbose Output"]
    
    subgraph "System Components"
        EnvName --> NormalizedEnv["NormalizedEnv Wrapper"]
        TrainConfig --> DDPGAgent["DDPG Agent"]
        TestConfig --> Evaluator["Evaluator"]
        DebugFlag --> Logger["Debug Logging"]
    end
```

Sources: [README.rst:21-47]()

## Output Management

### Directory Structure

Training runs generate structured output directories with consistent naming conventions:

**Output Organization:**
- `output/{environment}-run{id}/` - Run-specific directories
- `*.pkl` - Serialized model files (actor, critic networks)
- `*.png` - Validation plots and training curves

### File Management

The configuration ensures clean separation between:
- **Source code** - Version controlled Python modules
- **Generated artifacts** - Models, plots, logs excluded from version control
- **Configuration** - Project metadata and setup files

**Artifact Management Flow:**
```mermaid
graph LR
    Training["Training Process"] --> OutputDir["output/{env}-run{id}/"]
    OutputDir --> ActorModel["actor.pkl"]
    OutputDir --> CriticModel["critic.pkl"] 
    OutputDir --> ValPlots["validate_reward.png"]
    OutputDir --> OtherArtifacts["Other Training Artifacts"]
    
    subgraph "Version Control"
        VC["Git Repository"] --> SourceCode["Source .py Files"]
        VC --> ConfigFiles["README, LICENSE, .gitignore"]
        VC -.-> ExcludedOutput["output/* (excluded)"]
    end
    
    style ExcludedOutput fill:#f9f9f9,stroke:#999,stroke-dasharray: 5 5
```

Sources: [.gitignore:1](), [README.rst:25-41]()

---

# Page: Output and Results

# Output and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [output/MountainCarContinuous-v0-run0/actor.pkl](output/MountainCarContinuous-v0-run0/actor.pkl)
- [output/MountainCarContinuous-v0-run0/critic.pkl](output/MountainCarContinuous-v0-run0/critic.pkl)
- [output/MountainCarContinuous-v0-run0/validate_reward.mat](output/MountainCarContinuous-v0-run0/validate_reward.mat)
- [output/Pendulum-v0-run0/actor.pkl](output/Pendulum-v0-run0/actor.pkl)
- [output/Pendulum-v0-run0/critic.pkl](output/Pendulum-v0-run0/critic.pkl)
- [output/Pendulum-v0-run0/validate_reward.mat](output/Pendulum-v0-run0/validate_reward.mat)

</details>



This document explains the output artifacts generated by DDPG training runs, including saved neural network models, validation data, and performance monitoring results. The outputs are organized by environment and run number, allowing for systematic tracking and evaluation of training experiments.

For information about the training process that generates these outputs, see [Training Process](#5.1). For details on performance evaluation during training, see [Performance Evaluation](#5.2).

## Output Directory Structure

The DDPG implementation organizes training outputs in a structured directory hierarchy based on environment names and run numbers:

```mermaid
graph TD
    A["output/"] --> B["MountainCarContinuous-v0-run0/"]
    A --> C["Pendulum-v0-run0/"]
    
    B --> D["actor.pkl"]
    B --> E["critic.pkl"] 
    B --> F["validate_reward.mat"]
    
    C --> G["actor.pkl"]
    C --> H["critic.pkl"]
    C --> I["validate_reward.mat"]
    
    style A fill:#f9f9f9
    style B fill:#e1f5fe
    style C fill:#e1f5fe
```

**Output Directory Structure**

Each training run creates a dedicated directory following the pattern `{environment_name}-run{number}` containing the trained models and validation data for that specific experiment.

Sources: [output/MountainCarContinuous-v0-run0/](), [output/Pendulum-v0-run0/]()

## Saved Neural Network Models

### Actor and Critic Network Serialization

The core DDPG algorithm trains two neural networks that are saved as pickled PyTorch models:

```mermaid
graph LR
    A["DDPG Training"] --> B["actor.pkl"]
    A --> C["critic.pkl"]
    
    B --> D["Actor Network State"]
    B --> E["Network Weights"]
    B --> F["Layer Parameters"]
    
    C --> G["Critic Network State"]
    C --> H["Q-Value Function"]
    C --> I["Value Estimation"]
    
    style A fill:#f3e5f5
    style B fill:#e8f5e8
    style C fill:#e8f5e8
```

**Neural Network Model Outputs**

### Model File Format

Both `actor.pkl` and `critic.pkl` files use PyTorch's serialization format containing:

| Component | Description | Contents |
|-----------|-------------|----------|
| `sys_info` | System metadata | Protocol version, type sizes, endianness |
| `pickle` | Model structure | Network architecture and parameter mapping |
| `tensors` | Network weights | Layer weights and biases as tensors |
| `storages` | Parameter data | Raw tensor storage with floating-point values |

The serialized models contain the complete network state including:
- **fc1.weight, fc1.bias** - First fully connected layer parameters
- **fc2.weight, fc2.bias** - Second fully connected layer parameters  
- **fc3.weight, fc3.bias** - Output layer parameters

Sources: [output/MountainCarContinuous-v0-run0/actor.pkl](), [output/MountainCarContinuous-v0-run0/critic.pkl](), [output/Pendulum-v0-run0/actor.pkl]()

### Network Architecture Recovery

The saved models preserve the complete network architecture from the original `Actor` and `Critic` classes:

```mermaid
graph TD
    A["actor.pkl"] --> B["Actor Network"]
    C["critic.pkl"] --> D["Critic Network"]
    
    B --> E["Input Layer (state_dim)"]
    E --> F["Hidden Layer 1 (400 units)"]
    F --> G["Hidden Layer 2 (300 units)"]
    G --> H["Output Layer (action_dim)"]
    
    D --> I["Input Layer (state_dim + action_dim)"]
    I --> J["Hidden Layer 1 (400 units)"]
    J --> K["Hidden Layer 2 (300 units)"]
    K --> L["Output Layer (1 unit - Q-value)"]
    
    style B fill:#e1f5fe
    style D fill:#f3e5f5
```

**Saved Network Architecture**

The saved models can be loaded using PyTorch's `torch.load()` function to restore the exact network state for inference or continued training.

Sources: [model.py]()

## Validation and Performance Data

### Reward Tracking Files

Training runs generate `validate_reward.mat` files containing validation performance metrics in MATLAB format:

```mermaid
graph LR
    A["Training Loop"] --> B["Validation Episodes"]
    B --> C["Reward Collection"] 
    C --> D["validate_reward.mat"]
    
    D --> E["Reward Array"]
    D --> F["Episode Results"]
    D --> G["Performance History"]
    
    style A fill:#f3e5f5
    style D fill:#fff3e0
    style E fill:#e8f5e8
    style F fill:#e8f5e8
    style G fill:#e8f5e8
```

**Validation Data Generation**

### MATLAB File Structure

The `validate_reward.mat` files contain:

| Field | Type | Description |
|-------|------|-------------|
| Header | String | MATLAB 5.0 file format identifier |
| Platform | String | Creation platform (posix) |
| Created | Timestamp | File creation date and time |
| Variable | Array | `reward` array containing episode rewards |

The reward data represents validation episode performance over the course of training, allowing analysis of learning progress and convergence behavior.

Sources: [output/MountainCarContinuous-v0-run0/validate_reward.mat]()

### Performance Analysis Integration

The validation data integrates with the evaluation system to provide training progress monitoring:

```mermaid
graph TD
    A["Evaluator.validate()"] --> B["Episode Execution"]
    B --> C["Reward Collection"]
    C --> D["Performance Calculation"]
    D --> E["MATLAB File Export"]
    
    E --> F["validate_reward.mat"]
    F --> G["Training Analysis"]
    F --> H["Convergence Plots"]
    F --> I["Performance Metrics"]
    
    style A fill:#e8f5e8
    style F fill:#fff3e0
```

**Validation Data Flow**

Sources: [evaluator.py]()

## Model Loading and Inference

### Restoring Trained Networks

The saved model files enable deployment and continued training through standard PyTorch loading mechanisms:

```python
# Load trained networks
actor = torch.load('output/environment-run0/actor.pkl')
critic = torch.load('output/environment-run0/critic.pkl')

# Use for inference
action = actor(state)
q_value = critic(state, action)
```

The serialized models maintain complete compatibility with the original network architectures defined in the `Actor` and `Critic` classes.

### Cross-Environment Compatibility

Models trained on different environments maintain their specific architectures:

| Environment | State Dim | Action Dim | Output Structure |
|-------------|-----------|------------|------------------|
| Pendulum-v0 | 3 | 1 | Single continuous action |
| MountainCarContinuous-v0 | 2 | 1 | Single continuous action |

The saved models preserve environment-specific input/output dimensions and can only be used with compatible environments.

Sources: [model.py](), [normalized_env.py]()

## Output Management and Utilities

### Experiment Organization

The output directory structure supports systematic experiment management:

```mermaid
graph LR
    A["Experiment Config"] --> B["Directory Creation"]
    B --> C["Run Numbering"]
    C --> D["Output Organization"]
    
    D --> E["Model Checkpoints"]
    D --> F["Validation Data"]
    D --> G["Performance Logs"]
    
    style A fill:#f3e5f5
    style D fill:#fff3e0
```

**Experiment Output Management**

The system automatically creates appropriately named directories for each training run, ensuring outputs from different experiments remain organized and accessible.

Sources: [main.py](), [util.py]()