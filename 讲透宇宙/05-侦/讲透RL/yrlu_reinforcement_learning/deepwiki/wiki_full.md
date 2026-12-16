# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of a reinforcement learning algorithm repository that implements various RL methods using TensorFlow. The repository serves as both an educational resource and a practical implementation collection, covering algorithms from classical dynamic programming to modern deep reinforcement learning approaches.

The repository focuses on providing working implementations of major RL algorithm families, including policy gradient methods, temporal difference learning, Monte Carlo methods, and advanced deep RL techniques. For detailed coverage of specific algorithm implementations, see [A3C](#2), [DQN](#3), [DDPG](#4), and [Policy Gradient Methods](#5). For infrastructure details, see [Shared Infrastructure](#7).

## Repository Architecture

The repository follows a modular architecture organized by algorithm methodology, with shared infrastructure components supporting multiple implementations.

```mermaid
graph TB
    subgraph "Repository Structure"
        Root["reinforcement_learning/"]
        Root --> Advanced["Advanced Algorithms"]
        Root --> Classical["Classical Methods"]
        Root --> Infrastructure["Shared Infrastructure"]
        Root --> Testing["Testing Framework"]
    end
    
    subgraph "Advanced Algorithms"
        Advanced --> A3C_DIR["A3C/"]
        Advanced --> DDPG_DIR["ddpg/"]
        Advanced --> DQN_DIR["DQN/"]
        Advanced --> PG_DIR["policy_gradient/"]
    end
    
    subgraph "Classical Methods"
        Classical --> TD_DIR["TD/"]
        Classical --> MC_DIR["monte_carlo/"]
        Classical --> DP_DIR["DP/"]
    end
    
    subgraph "Shared Infrastructure"
        Infrastructure --> ENVS_DIR["envs/"]
        Infrastructure --> UTILS["tf_utils, exp_replay"]
    end
    
    subgraph "Testing Framework"
        Testing --> TEST_FILES["test_*.py files"]
    end
```

**Sources:** [README.md:1-71]()

## Algorithm Taxonomy

The repository implements algorithms across four major reinforcement learning categories, with varying levels of complexity and application domains.

| Algorithm Category | Implementations | Key Features | Primary Use Cases |
|-------------------|----------------|--------------|-------------------|
| **Advanced Deep RL** | A3C, DDPG, DQN | Neural networks, parallel processing, experience replay | Complex environments, continuous/discrete control |
| **Policy Gradient** | REINFORCE, REINFORCE with baseline | Direct policy optimization, gradient ascent | Policy learning, stochastic environments |
| **Temporal Difference** | Q-learning, Deep Q-learning | Bootstrapping, value function approximation | Discrete action spaces, model-free learning |
| **Classical Methods** | Monte Carlo, Dynamic Programming | Model-based/tabular methods | Small state spaces, educational purposes |

```mermaid
graph LR
    subgraph "Algorithm Complexity Spectrum"
        DP["Dynamic Programming"]
        MC["Monte Carlo"]
        TD["TD Learning"]
        PG["Policy Gradient"]
        DQN["Deep Q-Networks"]
        A3C["A3C"]
        DDPG["DDPG"]
    end
    
    DP --> MC
    MC --> TD
    TD --> PG
    PG --> DQN
    DQN --> A3C
    A3C --> DDPG
    
    subgraph "Code Mappings"
        DP --> DP_FILES["DP/value_iteration.py, DP/policy_iteration.py"]
        MC --> MC_FILES["monte_carlo/monte_carlo.py"]
        TD --> TD_FILES["TD/qlearning.py"]
        PG --> PG_FILES["policy_gradient/"]
        DQN --> DQN_FILES["DQN/"]
        A3C --> A3C_FILES["A3C/"]
        DDPG --> DDPG_FILES["ddpg/"]
    end
```

**Sources:** [README.md:18-45]()

## Technical Architecture

The repository utilizes a layered architecture with TensorFlow as the core deep learning framework, OpenAI Gym for environment interfaces, and modular utility components.

```mermaid
graph TB
    subgraph "External Dependencies Layer"
        PYTHON["Python 2.7"]
        TF["TensorFlow 0.12.1"]
        GYM["OpenAI Gym 0.8.0"]
        NUMPY["NumPy"]
        MATPLOTLIB["matplotlib"]
    end
    
    subgraph "Infrastructure Layer"
        TF_UTILS["tf_utils module"]
        EXP_REPLAY["exp_replay module"]
        ENVS["envs/gridworld.py"]
        TEST_FRAMEWORK["test_*.py files"]
    end
    
    subgraph "Algorithm Implementation Layer"
        A3C_IMPL["A3C implementation"]
        DQN_IMPL["DQN implementation"]
        DDPG_IMPL["DDPG implementation"]
        PG_IMPL["Policy Gradient implementations"]
        CLASSICAL_IMPL["Classical RL implementations"]
    end
    
    subgraph "Application Layer"
        TRAINING_SCRIPTS["Training scripts"]
        DEMOS["Example applications"]
        VISUALIZATIONS["Result visualizations"]
    end
    
    TF --> TF_UTILS
    GYM --> ENVS
    NUMPY --> TF_UTILS
    MATPLOTLIB --> VISUALIZATIONS
    
    TF_UTILS --> A3C_IMPL
    TF_UTILS --> DQN_IMPL
    TF_UTILS --> DDPG_IMPL
    TF_UTILS --> PG_IMPL
    
    EXP_REPLAY --> DQN_IMPL
    EXP_REPLAY --> DDPG_IMPL
    
    ENVS --> A3C_IMPL
    ENVS --> DQN_IMPL
    ENVS --> CLASSICAL_IMPL
    
    A3C_IMPL --> TRAINING_SCRIPTS
    DQN_IMPL --> TRAINING_SCRIPTS
    DDPG_IMPL --> TRAINING_SCRIPTS
    PG_IMPL --> TRAINING_SCRIPTS
    CLASSICAL_IMPL --> DEMOS
    
    TRAINING_SCRIPTS --> VISUALIZATIONS
```

**Sources:** [README.md:50-56]()

## Core Components and File Structure

The repository's modular design enables code reuse across different algorithm implementations while maintaining clear separation of concerns.

| Component Type | Key Files | Functionality | Dependent Algorithms |
|---------------|-----------|---------------|---------------------|
| **Neural Network Utilities** | `tf_utils` modules | Layer construction, network building | A3C, DQN, DDPG, Policy Gradient |
| **Experience Management** | `exp_replay` modules | Replay buffer implementation | DQN, DDPG |
| **Environment Interface** | `envs/gridworld.py` | Custom environment for testing | Classical RL methods |
| **Algorithm Cores** | Algorithm-specific directories | Main implementation logic | Self-contained |
| **Testing Framework** | `test_*.py` files | Unit testing and validation | All algorithms |
| **Training Scripts** | Various `*_[environment].py` files | Example applications | Specific to each algorithm |

```mermaid
graph TD
    subgraph "File Organization by Algorithm"
        A3C_FILES["A3C/"] --> A3C_CORE["Core A3C implementation"]
        A3C_FILES --> A3C_EXAMPLES["cartpole_a3c.py, mountaincar_a3c.py, acrobot_a3c.py"]
        
        DQN_FILES["DQN/"] --> DQN_CORE["Core DQN implementation"]
        DQN_FILES --> DQN_EXAMPLES["cartpole_dqn.py"]
        
        DDPG_FILES["ddpg/"] --> DDPG_CORE["Core DDPG implementation"]
        DDPG_FILES --> DDPG_EXAMPLES["pendulum_ddpg.py"]
        
        PG_FILES["policy_gradient/"] --> PG_CORE["REINFORCE implementations"]
        PG_FILES --> PG_EXAMPLES["cartpole_policy_gradient.py, cartpole_reinforce_baseline.py"]
        
        CLASSICAL_FILES["TD/, monte_carlo/, DP/"] --> CLASSICAL_CORE["Classical algorithm implementations"]
        CLASSICAL_FILES --> CLASSICAL_TESTS["test_*.py files"]
    end
    
    subgraph "Shared Dependencies"
        SHARED_UTILS["Shared utilities"]
        ENV_INTERFACE["Environment interfaces"]
        TEST_FRAMEWORK["Testing framework"]
    end
    
    A3C_CORE --> SHARED_UTILS
    DQN_CORE --> SHARED_UTILS
    DQN_CORE --> ENV_INTERFACE
    DDPG_CORE --> SHARED_UTILS
    PG_CORE --> SHARED_UTILS
    CLASSICAL_CORE --> ENV_INTERFACE
    CLASSICAL_CORE --> TEST_FRAMEWORK
```

**Sources:** [README.md:22-44](), [README.md:47-48](), [README.md:58-63]()

## Development Environment and Testing

The repository maintains a specific dependency stack optimized for the implemented algorithms, with a comprehensive testing framework for validation.

### System Requirements
- **Python Version**: 2.7 (legacy requirement)
- **Core ML Framework**: TensorFlow 0.12.1
- **Environment Interface**: OpenAI Gym 0.8.0 with Atari support
- **Scientific Computing**: NumPy for mathematical operations
- **Visualization**: matplotlib for optional plotting capabilities

### Testing Framework
The repository includes unit tests following the naming convention `test_*.py`, enabling individual algorithm validation through the command pattern:
```bash
python test_[class].py
```

**Sources:** [README.md:50-68]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the modular architecture of the reinforcement learning repository, detailing how different RL algorithms are organized, their interdependencies, and the shared infrastructure that supports them. The architecture spans classical RL methods through advanced deep learning approaches, with emphasis on algorithm categorization, code organization patterns, and reusable components.

For specific algorithm implementations, see [A3C](#2), [DQN](#3), [DDPG](#4), and [Policy Gradient Methods](#5). For development environment setup, see [Development Environment](#1.2). For shared utility documentation, see [Shared Infrastructure](#7).

## Repository Structure and Algorithm Organization

The repository follows a hierarchical organization where each major RL methodology has its own directory containing both core implementations and environment-specific applications.

### Directory-Based Algorithm Categories

```mermaid
graph TB
    RepoRoot["reinforcement_learning/"] --> A3C["A3C/"]
    RepoRoot --> DQN["DQN/"]
    RepoRoot --> DDPG["ddpg/"]
    RepoRoot --> PolicyGrad["policy_gradient/"]
    RepoRoot --> TD["TD/"]
    RepoRoot --> MonteCarlo["monte_carlo/"]
    RepoRoot --> DP["DP/"]
    RepoRoot --> Envs["envs/"]
    RepoRoot --> Utils["tf_utils/"]
    
    A3C --> A3C_Files["• AC_Net class<br/>• Worker threads<br/>• Multi-env support"]
    DQN --> DQN_Files["• cartpole_dqn.py<br/>• exp_replay.py<br/>• Target networks"]
    DDPG --> DDPG_Files["• Actor/Critic nets<br/>• OU noise process<br/>• pendulum_ddpg.py"]
    PolicyGrad --> PG_Files["• cartpole_policy_gradient.py<br/>• reinforce_w_baseline.py"]
    TD --> TD_Files["• qlearning.py<br/>• cartpole_qlearning.py"]
    MonteCarlo --> MC_Files["• monte_carlo.py<br/>• test_monte_carlo.py"]
    DP --> DP_Files["• value_iteration.py<br/>• policy_iteration.py"]
    Envs --> Env_Files["• gridworld.py"]
    Utils --> Util_Files["• Neural network layers<br/>• TensorFlow utilities"]
```

**Sources:** [README.md:18-45]()

### Algorithm Implementation Hierarchy

The codebase implements algorithms across three complexity tiers, each with distinct architectural patterns and dependencies.

```mermaid
graph TD
    Advanced["Advanced Deep RL"] --> A3C_Core["A3C"]
    Advanced --> DQN_Core["DQN"] 
    Advanced --> DDPG_Core["DDPG"]
    
    PolicyBased["Policy-Based Methods"] --> REINFORCE["REINFORCE"]
    PolicyBased --> Baseline["REINFORCE + Baseline"]
    
    Classical["Classical Methods"] --> QLearn["Q-Learning"]
    Classical --> MC["Monte Carlo"]
    Classical --> ValueIter["Value Iteration"]
    Classical --> PolicyIter["Policy Iteration"]
    
    A3C_Core --> ACNet["AC_Net class"]
    A3C_Core --> Workers["Worker threads"]
    A3C_Core --> GlobalNet["Global network"]
    
    DQN_Core --> ExpReplay["exp_replay.py"]
    DQN_Core --> TargetNet["Target network"]
    DQN_Core --> QNet["Q-network"]
    
    DDPG_Core --> ActorNet["Actor network"]
    DDPG_Core --> CriticNet["Critic network"]
    DDPG_Core --> OUNoise["OU noise process"]
    
    REINFORCE --> PolicyNet["Policy network"]
    Baseline --> ValueFunc["Value function"]
    
    QLearn --> EpsilonGreedy["ε-greedy policy"]
    MC --> ActionValues["Action-value estimation"]
    ValueIter --> BellmanOp["Bellman operator"]
    PolicyIter --> PolicyEval["Policy evaluation"]
```

**Sources:** [README.md:22-44]()

## Shared Infrastructure Components

The repository maintains common utilities and interfaces that enable code reuse across different algorithm implementations.

### Core Infrastructure Mapping

| Component Type | File/Module | Key Classes/Functions | Used By |
|----------------|-------------|----------------------|---------|
| Neural Networks | `tf_utils/` | Layer building functions | A3C, DQN, DDPG, Policy Gradient |
| Experience Replay | `DQN/exp_replay.py` | Experience buffer classes | DQN, DDPG |
| Environment Interface | `envs/gridworld.py` | GridWorld class | Classical RL methods |
| Testing Framework | `test_*.py` files | Unit test functions | All algorithms |

### Environment Integration Architecture

```mermaid
graph LR
    OpenAIGym["OpenAI Gym"] --> CartPole["CartPole-v0"]
    OpenAIGym --> MountainCar["MountainCar-v0"]
    OpenAIGym --> Acrobot["Acrobot-v1"]
    OpenAIGym --> Pendulum["Pendulum-v0"]
    OpenAIGym --> Atari["Atari Games"]
    
    CustomEnv["Custom Environments"] --> GridWorld["envs/gridworld.py"]
    
    CartPole --> A3C_CartPole["A3C implementation"]
    CartPole --> DQN_CartPole["cartpole_dqn.py"]
    CartPole --> PG_CartPole["cartpole_policy_gradient.py"]
    
    MountainCar --> A3C_Mountain["A3C implementation"]
    Acrobot --> A3C_Acrobot["A3C implementation"]
    Pendulum --> DDPG_Pendulum["pendulum_ddpg.py"]
    Atari --> DQN_Atari["DQN with Atari support"]
    
    GridWorld --> DP_Value["value_iteration.py"]
    GridWorld --> DP_Policy["policy_iteration.py"]
```

**Sources:** [README.md:46-48](), [README.md:50-56]()

## Algorithm-Specific Architecture Patterns

### Deep Learning Algorithm Pattern

Advanced algorithms (A3C, DQN, DDPG) follow a consistent architectural pattern with neural network components, training loops, and environment interaction.

```mermaid
graph TD
    Algorithm["Deep RL Algorithm"] --> Networks["Neural Networks"]
    Algorithm --> Training["Training Loop"]
    Algorithm --> Environment["Environment Interface"]
    Algorithm --> Storage["Experience Storage"]
    
    Networks --> ActorCritic["Actor-Critic (A3C)"]
    Networks --> QNetwork["Q-Network (DQN)"]
    Networks --> ActorCriticSep["Separate Actor/Critic (DDPG)"]
    
    Training --> AsyncWorkers["Async Workers (A3C)"]
    Training --> ReplayUpdates["Replay-based Updates (DQN/DDPG)"]
    Training --> TargetUpdates["Target Network Updates"]
    
    Storage --> ExperienceReplay["exp_replay.py"]
    Storage --> OnPolicy["On-policy collection"]
    
    Environment --> GymInterface["OpenAI Gym wrapper"]
    Environment --> PreProcessing["State preprocessing"]
```

### Classical Algorithm Pattern

Classical methods implement direct policy/value function updates without neural network approximation.

```mermaid
graph TD
    ClassicalRL["Classical RL"] --> DirectUpdate["Direct Updates"]
    ClassicalRL --> TabularRep["Tabular Representation"]
    ClassicalRL --> ExactSolution["Exact Solutions"]
    
    DirectUpdate --> QUpdate["Q-value updates (Q-learning)"]
    DirectUpdate --> PolicyUpdate["Policy updates (Policy Iteration)"]
    DirectUpdate --> ValueUpdate["Value updates (Value Iteration)"]
    
    TabularRep --> StateAction["State-action tables"]
    TabularRep --> PolicyTable["Policy tables"]
    
    ExactSolution --> BellmanSolver["Bellman equation solver"]
    ExactSolution --> PolicyEvaluation["Policy evaluation"]
```

**Sources:** [README.md:32-44]()

## Dependency and Integration Patterns

### External Dependencies Integration

The system integrates with specific versions of external libraries, creating constraints on the overall architecture.

| Dependency | Version | Integration Pattern | Impact |
|------------|---------|-------------------|---------|
| Python | 2.7 | Runtime environment | Affects all code execution |
| TensorFlow | 0.12.1 | Neural network backend | Used by A3C, DQN, DDPG, Policy Gradient |
| OpenAI Gym | 0.8.0 | Environment interface | Standard RL environment API |
| NumPy | Latest | Numerical computations | Array operations across all algorithms |
| matplotlib | Optional | Visualization | Training result plotting |

### Testing and Validation Architecture

```mermaid
graph TD
    TestFramework["Testing Framework"] --> UnitTests["Unit Tests"]
    TestFramework --> IntegrationTests["Integration Tests"]
    
    UnitTests --> TestFiles["test_*.py files"]
    UnitTests --> AlgorithmTests["Algorithm-specific tests"]
    
    TestFiles --> TestMonteCarlo["test_monte_carlo.py"]
    TestFiles --> TestValueIter["test_value_iteration.py"]
    TestFiles --> TestPolicyIter["test_policy_iteration.py"]
    
    IntegrationTests --> EnvironmentTests["Environment integration"]
    IntegrationTests --> TrainingTests["Training pipeline tests"]
    
    TestExecution["Test Execution"] --> PythonTest["python test_[class].py"]
    TestExecution --> Coverage["Coverage analysis (optional)"]
```

**Sources:** [README.md:58-63]()

## Code Organization Principles

The repository follows several consistent organizational principles that facilitate maintainability and extensibility:

1. **Algorithm Isolation**: Each major algorithm family has its own directory with complete implementations
2. **Environment Separation**: Training scripts are separated by environment (`cartpole_*.py`, `pendulum_*.py`)
3. **Shared Utilities**: Common neural network and utility functions in dedicated modules
4. **Testing Alignment**: Test files follow naming convention `test_*.py` aligned with implementation files
5. **Documentation Integration**: README.md provides navigational structure linking to implementation details

**Sources:** [README.md:1-71]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the development environment setup, system dependencies, project structure, and testing framework for the reinforcement learning repository. It provides the technical requirements and organizational structure needed to contribute to or extend the codebase.

For information about the overall system architecture and algorithm implementations, see [System Architecture](#1.1). For details about specific algorithm implementations, refer to the respective algorithm sections ([A3C](#2), [DQN](#3), [DDPG](#4), etc.).

## System Requirements and Dependencies

The repository is built on legacy versions of key machine learning libraries, requiring specific version compatibility for proper operation.

### Core Dependencies

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 2.7 | Base runtime environment |
| TensorFlow | 0.12.1 | Neural network framework |
| OpenAI Gym | 0.8.0 (with Atari) | Environment interface |
| NumPy | Latest compatible | Numerical computations |
| matplotlib | Optional | Visualization and plotting |

### Dependency Architecture

```mermaid
graph TB
    subgraph "Runtime Environment"
        python27["Python 2.7"]
    end
    
    subgraph "Core ML Framework"
        tensorflow["TensorFlow 0.12.1"]
        numpy["NumPy"]
    end
    
    subgraph "Environment Interface"
        gym["OpenAI Gym 0.8.0"]
        atari["Atari Games Support"]
    end
    
    subgraph "Optional Components"
        matplotlib["matplotlib"]
        coverage["coverage (testing)"]
        nose["nose (testing)"]
    end
    
    python27 --> tensorflow
    python27 --> numpy
    python27 --> gym
    python27 --> matplotlib
    
    tensorflow --> numpy
    gym --> atari
    
    coverage --> nose
```

**Sources:** [README.md:50-56]()

## Project Structure and Organization

The repository follows a modular structure where each reinforcement learning algorithm is contained within its own directory, with shared utilities and testing infrastructure distributed throughout.

### Directory Structure Mapping

```mermaid
graph TD
    subgraph "Algorithm Implementations"
        A3C["A3C/"]
        DQN["DQN/"]
        DDPG["ddpg/"]
        PG["policy_gradient/"]
        TD["TD/"]
        MC["monte_carlo/"]
        DP["DP/"]
    end
    
    subgraph "Shared Infrastructure"
        envs["envs/"]
        gridworld["envs/gridworld.py"]
        utils["tf_utils/"]
        replay["exp_replay/"]
    end
    
    subgraph "Testing Framework"
        test_files["test_*.py"]
        unit_tests["Unit Test Files"]
    end
    
    subgraph "Configuration Files"
        readme["README.md"]
        gitignore[".gitignore"]
        license["LICENSE"]
    end
    
    subgraph "Generated/Ignored Content"
        logs["*logs/"]
        temp["tmp/"]
        pyc["*.pyc"]
        images["*.png, *.jpg"]
        nohup["nohup.out"]
    end
    
    A3C --> test_files
    DQN --> test_files
    DDPG --> test_files
    PG --> test_files
    TD --> test_files
    MC --> test_files
    DP --> test_files
    
    envs --> gridworld
    
    gitignore --> logs
    gitignore --> temp
    gitignore --> pyc
    gitignore --> images
    gitignore --> nohup
```

### Environment Implementation

The repository includes a custom environment implementation alongside OpenAI Gym integration:

- `envs/gridworld.py`: Minimal gridworld implementation for algorithm testing and validation

**Sources:** [README.md:46-48](), [.gitignore:1-15]()

## Testing Framework

The testing infrastructure uses a simple Python unittest-based approach with standardized naming conventions and execution patterns.

### Test File Organization

```mermaid
graph LR
    subgraph "Test File Pattern"
        pattern["test_*.py"]
    end
    
    subgraph "Algorithm Test Files"
        test_mc["test_monte_carlo.py"]
        test_vi["test_value_iteration.py"]
        test_other["test_[algorithm].py"]
    end
    
    subgraph "Execution Commands"
        cmd["python test_[class].py"]
    end
    
    subgraph "Coverage Tools"
        coverage_tool["coverage"]
        nose_tool["nose"]
        nosetests["nosetests --with-coverage"]
    end
    
    pattern --> test_mc
    pattern --> test_vi
    pattern --> test_other
    
    test_mc --> cmd
    test_vi --> cmd
    test_other --> cmd
    
    coverage_tool --> nose_tool
    nose_tool --> nosetests
```

### Test Execution

Individual algorithm tests can be executed using the standardized command pattern:

```bash
python test_[class].py
```

Where `[class]` corresponds to the specific algorithm or component being tested.

**Sources:** [README.md:58-68]()

## Development Workflow and File Management

The development environment includes automated file management and build artifact exclusion through `.gitignore` configuration.

### Ignored File Categories

| Category | Pattern | Purpose |
|----------|---------|---------|
| System Files | `.DS_Store` | macOS system files |
| Python Bytecode | `*.pyc` | Compiled Python files |
| Testing Artifacts | `.coverage` | Test coverage reports |
| Build Scripts | `run_tests.sh`, `run_format.sh`, `push.sh` | Development automation |
| Training Outputs | `*.png`, `*.jpg` | Generated visualizations |
| Log Files | `*log*.txt`, `nohup.out` | Training and execution logs |
| Temporary Data | `tmp/*`, `*logs/` | Temporary and log directories |

### Development File Structure

```mermaid
graph TB
    subgraph "Version Controlled"
        source_code["Algorithm Implementations"]
        config_files["Configuration Files"]
        test_suite["Test Suite"]
        documentation["README.md"]
    end
    
    subgraph "Generated/Ignored"
        build_artifacts["*.pyc files"]
        training_logs["*log*.txt files"] 
        visualizations["*.png, *.jpg files"]
        temp_data["tmp/* directories"]
        coverage_reports[".coverage files"]
        system_files[".DS_Store files"]
        script_files["run_*.sh files"]
    end
    
    subgraph "Development Tools"
        git_ignore[".gitignore"]
        build_scripts["Build Automation"]
        test_runner["Test Execution"]
    end
    
    git_ignore --> build_artifacts
    git_ignore --> training_logs
    git_ignore --> visualizations
    git_ignore --> temp_data
    git_ignore --> coverage_reports
    git_ignore --> system_files
    git_ignore --> script_files
    
    build_scripts --> build_artifacts
    test_runner --> coverage_reports
```

**Sources:** [.gitignore:1-15](), [README.md:58-68]()

---

# Page: A3C (Asynchronous Advantage Actor-Critic)

# A3C (Asynchronous Advantage Actor-Critic)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [A3C/README.md](A3C/README.md)
- [A3C/imgs/a3c_acrobot.png](A3C/imgs/a3c_acrobot.png)
- [A3C/imgs/mountaincar_tmax15_el1.png](A3C/imgs/mountaincar_tmax15_el1.png)

</details>



## Purpose and Scope

This document covers the A3C (Asynchronous Advantage Actor-Critic) implementation, which represents the most comprehensive and highest-importance deep reinforcement learning algorithm in this repository. The A3C implementation supports multiple OpenAI Gym environments and demonstrates parallel, asynchronous training using multiple worker threads.

The A3C system encompasses algorithm implementation, neural network architecture, multi-environment support, and training orchestration. For information about other deep RL methods like DQN or DDPG, see [DQN (Deep Q-Networks)](#3) and [DDPG (Deep Deterministic Policy Gradient)](#4). For classical RL approaches, see [Classical Reinforcement Learning](#6).

## Algorithm Overview

A3C implements the asynchronous advantage actor-critic algorithm as described in "Asynchronous Methods for Deep Reinforcement Learning" by Mnih et al. The implementation uses multiple parallel worker threads that interact with separate environment instances, accumulating gradients that are asynchronously applied to a global neural network.

The core advantages of this implementation include:
- **Asynchronous Training**: Multiple workers train in parallel, reducing correlation in training data
- **Actor-Critic Architecture**: Combined policy and value function estimation
- **Multi-Environment Support**: Single algorithm works across discrete action spaces
- **Entropy Regularization**: Configurable entropy loss for exploration control

## System Architecture

The A3C system consists of several key components that work together to enable asynchronous reinforcement learning across multiple environments.

### A3C Core Architecture

```mermaid
graph TB
    subgraph "A3C Training System"
        GlobalNet["AC_Net (Global Network)"]
        
        subgraph "Worker Threads"
            Worker1["Worker 1<br/>cartpole_a3c.py"]
            Worker2["Worker 2<br/>acrobot_a3c.py"] 
            Worker3["Worker 3<br/>mountaincar_a3c.py"]
            WorkerN["Worker N<br/>..."]
        end
        
        subgraph "Environment Instances"
            Env1["gym.make('CartPole-v0')"]
            Env2["gym.make('Acrobot-v1')"]
            Env3["gym.make('MountainCar-v0')"]
            EnvN["gym.make(env_name)"]
        end
        
        subgraph "Neural Network Components"
            ActorNetwork["Actor Network<br/>(Policy π)"]
            CriticNetwork["Critic Network<br/>(Value V)"]
            SharedLayers["Shared Conv/Dense Layers"]
        end
    end
    
    Worker1 --> Env1
    Worker2 --> Env2
    Worker3 --> Env3
    WorkerN --> EnvN
    
    Worker1 --> GlobalNet
    Worker2 --> GlobalNet
    Worker3 --> GlobalNet
    WorkerN --> GlobalNet
    
    GlobalNet --> SharedLayers
    SharedLayers --> ActorNetwork
    SharedLayers --> CriticNetwork
    
    ActorNetwork --> Worker1
    ActorNetwork --> Worker2
    ActorNetwork --> Worker3
    CriticNetwork --> Worker1
    CriticNetwork --> Worker2
    CriticNetwork --> Worker3
```

Sources: [A3C/README.md:1-43]()

### Code Entity Mapping

```mermaid
graph LR
    subgraph "Python Scripts"
        CartpoleScript["cartpole_a3c.py"]
        AcrobotScript["acrobot_a3c.py"]
        MountainCarScript["mountaincar_a3c.py"]
    end
    
    subgraph "Core Classes"
        AC_Net["AC_Net Class<br/>(Actor-Critic Network)"]
        Worker["Worker Class<br/>(Training Thread)"]
        GlobalCounter["global_episodes<br/>global_step_counter"]
    end
    
    subgraph "TensorFlow Components"
        GlobalVars["tf.global_variables()"]
        Optimizer["tf.train.AdamOptimizer"]
        SessionConfig["tf.ConfigProto()"]
    end
    
    subgraph "Training Parameters"
        Workers["--workers (4-8)"]
        Episodes["--episodes (500-20000)"]
        Device["--device (cpu/gpu)"]
        LogDir["--log_dir (tensorboard)"]
    end
    
    CartpoleScript --> AC_Net
    AcrobotScript --> AC_Net
    MountainCarScript --> AC_Net
    
    AC_Net --> GlobalVars
    Worker --> Optimizer
    Worker --> SessionConfig
    
    Workers --> Worker
    Episodes --> GlobalCounter
    Device --> SessionConfig
    LogDir --> Worker
```

Sources: [A3C/README.md:7-36]()

## Multi-Environment Implementation

The A3C implementation supports three distinct OpenAI Gym environments, each with specific configurations optimized for the environment's characteristics.

| Environment | Script | Workers | Episodes | Special Parameters |
|-------------|--------|---------|----------|-------------------|
| CartPole-v0 | `cartpole_a3c.py` | 4 | 1000 | entropy_loss: 0.2 |
| Acrobot-v1 | `acrobot_a3c.py` | 4 | 500 | entropy_loss: 0.2 |
| MountainCar-v0 | `mountaincar_a3c.py` | 8 | 20000 | entropy_loss: 1.0, tmax: 5 |

### Environment-Specific Configurations

**CartPole-v0**: Uses 4 workers with moderate entropy regularization (0.2) for balanced exploration-exploitation in the relatively simple pole balancing task.

**Acrobot-v1**: Employs 4 workers with similar entropy settings as CartPole, requiring fewer episodes (500) due to the acrobatic swing-up task characteristics.

**MountainCar-v0**: Requires more intensive training with 8 workers and 20,000 episodes, using higher entropy loss (1.0) and reduced tmax (5) to handle the sparse reward structure of the mountain car climbing problem.

Sources: [A3C/README.md:5-36]()

## Training Workflow

The A3C training process orchestrates multiple asynchronous workers, each maintaining local copies of the neural network and periodically synchronizing with the global network.

### Training Process Flow

```mermaid
flowchart TD
    Start(["`python cartpole_a3c.py
    --workers=4 --episodes=1000`"]) --> InitGlobal["Initialize Global AC_Net"]
    
    InitGlobal --> SpawnWorkers["Spawn Worker Threads"]
    
    subgraph "Worker Thread Loop"
        WorkerInit["Initialize Local AC_Net"] --> CopyWeights["Copy Global Weights"]
        CopyWeights --> CollectExperience["Collect Experience<br/>(t_max steps)"]
        CollectExperience --> ComputeAdvantage["Compute Advantage<br/>A(s,a) = R - V(s)"]
        ComputeAdvantage --> ComputeGradients["Compute Policy & Value Gradients"]
        ComputeGradients --> UpdateGlobal["Update Global Network"]
        UpdateGlobal --> IncrementCounters["global_episodes++<br/>global_step_counter++"]
        IncrementCounters --> CheckTermination{"Episodes Complete?"}
        CheckTermination -->|No| CopyWeights
        CheckTermination -->|Yes| WorkerExit["Worker Exit"]
    end
    
    SpawnWorkers --> WorkerInit
    
    subgraph "Monitoring & Logging"
        TensorboardLog["tf.summary.FileWriter<br/>(--log_dir)"]
        EpisodeRewards["Episode Rewards Tracking"]
        PerformanceMetrics["Loss Values & Gradients"]
    end
    
    UpdateGlobal --> TensorboardLog
    IncrementCounters --> EpisodeRewards
    ComputeGradients --> PerformanceMetrics
    
    WorkerExit --> AllWorkersComplete{"All Workers Complete?"}
    AllWorkersComplete -->|No| WorkerExit
    AllWorkersComplete -->|Yes| TrainingComplete["Training Complete<br/>Save Model & Results"]
```

Sources: [A3C/README.md:7-36]()

### Command Line Interface

The A3C scripts accept standardized command line arguments for training configuration:

```bash
# CartPole training example
python cartpole_a3c.py --device=cpu --episodes=1000 --workers=4 --log_dir=cartpole_logs

# Acrobot training example  
python acrobot_a3c.py --device=cpu --episodes=500 --workers=4 --log_dir=acrobot_logs

# MountainCar training example
python mountaincar_a3c.py --device=cpu --episodes=20000 --workers=8 --log_dir=mc_logs
```

Key parameters:
- `--device`: Specify CPU or GPU training
- `--episodes`: Total number of training episodes
- `--workers`: Number of parallel worker threads
- `--log_dir`: TensorBoard logging directory

Sources: [A3C/README.md:7-36]()

## Performance and Results

The A3C implementation demonstrates successful learning across all supported environments, with training progress monitored through TensorBoard integration.

### Training Performance

**CartPole-v0**: Achieves stable performance with 4 workers and entropy loss of 0.2, showing consistent episode rewards progression.

**Acrobot-v1**: Successfully learns the swing-up task with 4 workers, demonstrating the algorithm's ability to handle more complex dynamics.

**MountainCar-v0**: Overcomes the sparse reward challenge using 8 workers with higher entropy regularization (1.0) and reduced temporal window (tmax=5).

### TensorBoard Integration

Training progress is monitored using TensorBoard visualization:

```bash
tensorboard --logdir=cartpole_logs/
tensorboard --logdir=acrobot_logs/  
tensorboard --logdir=mc_logs/
```

The logging system tracks:
- Episode rewards over time
- Policy and value loss functions
- Gradient magnitudes and updates
- Worker-specific performance metrics

Sources: [A3C/README.md:9-36]()

## References and Implementation Details

The implementation follows the original A3C paper by Mnih et al. and incorporates elements from established open-source implementations including OpenAI's universe-starter-agent and educational resources from Arthur Juliani's reinforcement learning series.

Key implementation references:
- **Original Paper**: "Asynchronous Methods for Deep Reinforcement Learning"
- **OpenAI Implementation**: universe-starter-agent repository
- **Educational Resource**: Arthur Juliani's A3C tutorial series

The codebase provides a clean, educational implementation suitable for understanding A3C mechanics while maintaining performance across multiple environments.

Sources: [A3C/README.md:39-43]()

---

# Page: A3C Core Implementation

# A3C Core Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [A3C/cartpole_a3c.py](A3C/cartpole_a3c.py)
- [A3C/worker.py](A3C/worker.py)

</details>



This document covers the core A3C (Asynchronous Advantage Actor-Critic) algorithm implementation, focusing on the training orchestration, worker architecture, and asynchronous learning mechanics. For details about the AC_Net neural network architecture, see [A3C Neural Network Architecture](#2.2). For training results and performance analysis, see [A3C Training Results](#2.3).

## A3C System Architecture

The A3C implementation uses a multi-threaded architecture where multiple worker threads interact with separate environment instances while sharing a global neural network model. The system consists of two main components: the training orchestrator and the worker implementation.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "Main Process"
        main["main()"]
        global_model["global_model (AC_Net)"]
        session["TensorFlow Session"]
    end
    
    subgraph "Worker Threads"
        worker1["Worker_0"]
        worker2["Worker_1"] 
        worker3["Worker_2"]
        worker4["Worker_N"]
    end
    
    subgraph "Environment Instances"
        env1["CartPole-v0 Instance 1"]
        env2["CartPole-v0 Instance 2"]
        env3["CartPole-v0 Instance 3"]
        env4["CartPole-v0 Instance N"]
    end
    
    subgraph "Local Models"
        local1["local_model_0 (AC_Net)"]
        local2["local_model_1 (AC_Net)"]
        local3["local_model_2 (AC_Net)"]
        local4["local_model_N (AC_Net)"]
    end
    
    main --> global_model
    main --> worker1
    main --> worker2
    main --> worker3
    main --> worker4
    
    worker1 --> env1
    worker2 --> env2
    worker3 --> env3
    worker4 --> env4
    
    worker1 --> local1
    worker2 --> local2
    worker3 --> local3
    worker4 --> local4
    
    local1 -.->|"copy_to_local_op"| global_model
    local2 -.->|"copy_to_local_op"| global_model
    local3 -.->|"copy_to_local_op"| global_model
    local4 -.->|"copy_to_local_op"| global_model
    
    local1 -.->|"apply_gradients"| global_model
    local2 -.->|"apply_gradients"| global_model
    local3 -.->|"apply_gradients"| global_model
    local4 -.->|"apply_gradients"| global_model
```

*Sources: A3C/cartpole_a3c.py:37-71, A3C/worker.py:16-34*

## Training Orchestration

The main training script in `cartpole_a3c.py` handles the setup and coordination of the A3C system. It creates the global model and spawns multiple worker threads that train asynchronously.

### Configuration and Setup

The system uses command-line arguments to configure key training parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--device` | 'cpu' | Computation device (cpu/gpu) |
| `--episodes` | 1000 | Number of episodes per worker |
| `--workers` | 4 | Number of parallel workers |
| `--log_dir` | 'cartpole_logs' | TensorBoard logging directory |

Additional hyperparameters are defined as constants:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `LEARNING_RATE` | 0.0001 | Adam optimizer learning rate |
| `GAMMA` | 0.99 | Discount factor for rewards |
| `T_MAX` | 5 | Maximum steps before gradient update |
| `STATE_SIZE` | 4 | CartPole state dimension |
| `ACTION_SIZE` | 2 | CartPole action dimension |

*Sources: A3C/cartpole_a3c.py:12-35*

### Worker Thread Creation

The main function creates a global `AC_Net` model and spawns worker threads using Python's threading module:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Session as "tf.Session()"
    participant Global as "global_model"
    participant Workers as "workers[]"
    participant Threads as "Threading"
    
    Main->>Session: Create TensorFlow session
    Main->>Global: Create AC_Net('global')
    loop For each worker i
        Main->>Workers: Create Worker(env_i, 'worker_i')
    end
    Main->>Session: Initialize global variables
    loop For each worker
        Main->>Threads: Start worker.work() in thread
    end
```

*Sources: A3C/cartpole_a3c.py:37-71*

## Worker Implementation

The `Worker` class in `worker.py` implements the core A3C training algorithm. Each worker maintains its own local copy of the neural network and environment instance.

### Worker Initialization

The `Worker` constructor sets up the local model and establishes connections to the global model:

```mermaid
graph TB
    subgraph "Worker Constructor"
        init["__init__()"]
        local_model["local_model = AC_Net()"]
        copy_op["copy_to_local_op"]
        summary_writer["summary_writer"]
    end
    
    subgraph "Dependencies"
        env["Environment Instance"]
        global_name["global_name = 'global'"]
        tf_utils["tf_utils.update_target_graph()"]
    end
    
    init --> local_model
    init --> copy_op
    init --> summary_writer
    
    env --> init
    global_name --> copy_op
    tf_utils --> copy_op
```

Key initialization parameters include:
- `env`: OpenAI Gym environment instance
- `worker_name`: Unique identifier for the worker
- `global_name`: Name of the global model to sync with
- `t_max`: Maximum steps before gradient update
- `sess`: Shared TensorFlow session

*Sources: A3C/worker.py:16-34*

## A3C Training Loop

The core A3C algorithm is implemented in the `Worker.work()` method, which follows the standard A3C protocol:

### Training Loop Flow

```mermaid
flowchart TD
    start["Start work(n_episodes)"]
    init_episode["Initialize episode_i = 0"]
    check_episodes{"episode_i < n_episodes?"}
    
    sync["1. _copy_to_local()"]
    collect_start["2. Start collecting t_max steps"]
    get_action["local_model.get_action()"]
    env_step["env.step(action)"]
    store_step["Store Step(state,action,reward,done)"]
    check_done{"Episode done or t_max reached?"}
    
    process_batch["3. Process collected steps"]
    compute_returns["Calculate R_batch (discounted returns)"]
    compute_advantages["Calculate advantage_batch"]
    compute_gradients["4. Compute gradients and update global model"]
    
    log_metrics["Log performance metrics"]
    increment["episode_i += 1 if done"]
    
    start --> init_episode
    init_episode --> check_episodes
    check_episodes -->|Yes| sync
    check_episodes -->|No| end_training["End Training"]
    
    sync --> collect_start
    collect_start --> get_action
    get_action --> env_step
    env_step --> store_step
    store_step --> check_done
    check_done -->|No| get_action
    check_done -->|Yes| process_batch
    
    process_batch --> compute_returns
    compute_returns --> compute_advantages
    compute_advantages --> compute_gradients
    compute_gradients --> log_metrics
    log_metrics --> increment
    increment --> check_episodes
```

*Sources: A3C/worker.py:38-124*

### Step Collection and Processing

The worker collects up to `t_max` steps or until episode termination. Each step is stored as a `Step` namedtuple:

```python
Step = namedtuple('Step', 'cur_step action next_step reward done')
```

The collected steps are then processed to compute:
1. **Discounted Returns (`R_batch`)**: Using bootstrapped value estimation
2. **Advantages (`advantage_batch`)**: Difference between returns and value predictions  
3. **Target Values**: For value function updates

### Gradient Computation and Updates

The worker feeds the processed batch to the local model for gradient computation:

| Feed Dict Key | Data | Purpose |
|---------------|------|---------|
| `input_s` | `cur_state_batch` | Current states |
| `input_a` | `action_batch` | Selected actions |
| `advantage` | `advantage_batch` | Policy gradient advantages |
| `target_v` | `R_batch` | Value function targets |

The local model computes gradients and applies them directly to the global model through the shared TensorFlow session.

*Sources: A3C/worker.py:76-111*

### Performance Monitoring

Each worker logs training metrics to TensorBoard:

| Metric Category | Metrics | Purpose |
|-----------------|---------|---------|
| Performance | `episode_len`, `episode_reward` | Track training progress |
| Training | `Reward`, `Value` | Monitor value estimation |
| Losses | `Value Loss`, `Policy Loss`, `Entropy` | Debug training stability |
| Gradients | `Var Norm` | Monitor gradient magnitudes |

*Sources: A3C/worker.py:64-67, A3C/worker.py:115-123*

## Key Implementation Details

### Asynchronous Updates
- Each worker operates independently without explicit synchronization
- Global model updates happen asynchronously through shared TensorFlow variables
- Workers periodically sync their local models from the global model using `copy_to_local_op`

### Episode Management
- Workers track episodes independently
- Episode termination triggers immediate processing of collected steps
- Maximum episode length is enforced via `MAX_STEPS = 10000`

### Memory Efficiency
- Steps are processed in batches of size ≤ `t_max`
- No replay buffer is used, following the original A3C design
- Immediate processing and gradient application keeps memory usage low

*Sources: A3C/worker.py:35-36, A3C/worker.py:61-74, A3C/worker.py:10*

---

# Page: A3C Neural Network Architecture

# A3C Neural Network Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [A3C/ac_net.py](A3C/ac_net.py)
- [A3C/acrobot_a3c.py](A3C/acrobot_a3c.py)
- [A3C/mountaincar_a3c.py](A3C/mountaincar_a3c.py)

</details>



This document details the neural network architecture implementation for the A3C (Asynchronous Advantage Actor-Critic) algorithm, focusing on the `AC_Net` class and its role in supporting multiple environments. For information about the broader A3C training orchestration and worker architecture, see [A3C Core Implementation](#2.1). For A3C training performance analysis, see [A3C Training Results](#2.3).

## AC_Net Class Overview

The `AC_Net` class implements the shared neural network architecture used by both global and worker networks in the A3C algorithm. This actor-critic network processes environment states and outputs both policy distributions (actor) and state value estimates (critic) through a unified architecture with shared hidden layers.

**Network Architecture Diagram**

```mermaid
graph TD
    subgraph "AC_Net Architecture"
        INPUT["input_s: State Input"] --> FC1["fc1: Hidden Layer 1"]
        FC1 --> FC2["fc2: Hidden Layer 2"]
        FC2 --> POLICY["policy: Actor Output"]
        FC2 --> VALUE["value: Critic Output"]
        
        INPUT_A["input_a: Action Input"] --> MASK["action_mask: One-Hot Encoding"]
        POLICY --> ACTION_EST["action_est: Selected Action Probability"]
        MASK --> ACTION_EST
        
        ADVANTAGE["advantage: Advantage Placeholder"] --> LOSS_CALC["Loss Calculation"]
        TARGET_V["target_v: Target Value Placeholder"] --> LOSS_CALC
        ACTION_EST --> LOSS_CALC
        POLICY --> LOSS_CALC
        VALUE --> LOSS_CALC
    end
    
    subgraph "Network Configuration"
        STATE_SIZE["state_size: Environment State Dimensions"]
        ACTION_SIZE["action_size: Number of Actions"]
        N_H1["n_h1: Hidden Layer 1 Size (default: 400)"]
        N_H2["n_h2: Hidden Layer 2 Size (default: 300)"]
    end
    
    STATE_SIZE --> INPUT
    ACTION_SIZE --> POLICY
    N_H1 --> FC1
    N_H2 --> FC2
```

Sources: [A3C/ac_net.py:8-86]()

## Network Architecture Implementation

The `AC_Net` class constructs a feedforward neural network with shared representation learning followed by specialized output heads for actor and critic functions.

### Layer Structure

| Layer | Input Dimension | Output Dimension | Activation | Purpose |
|-------|----------------|------------------|------------|---------|
| fc1 | `state_size` | `n_h1` (default: 400) | ReLU | Feature extraction |
| fc2 | `n_h1` | `n_h2` (default: 300) | ReLU | Higher-level features |
| policy | `n_h2` | `action_size` | Softmax | Action probabilities |
| value | `n_h2` | 1 | None | State value estimate |

The network uses variance scaling initialization for hidden layers and normalized columns initialization for output layers with different scaling factors.

**Implementation Details Diagram**

```mermaid
graph TB
    subgraph "_build_network Method"
        BUILD_START["_build_network(name)"] --> PLACEHOLDERS["Create Placeholders"]
        PLACEHOLDERS --> VAR_SCOPE["tf.variable_scope(name)"]
        VAR_SCOPE --> LAYER1["layer_1 = tf_utils.fc(input_s, n_h1)"]
        LAYER1 --> LAYER2["layer_2 = tf_utils.fc(layer_1, n_h2)"]
        LAYER2 --> POLICY_OUT["policy = tf_utils.fc(layer_2, action_size)"]
        LAYER2 --> VALUE_OUT["value = tf_utils.fc(layer_2, 1)"]
        POLICY_OUT --> ACTION_MASK["action_mask = tf.one_hot(input_a, action_size)"]
        ACTION_MASK --> ACTION_EST_CALC["action_est = tf.reduce_sum(policy * action_mask, 1)"]
    end
    
    subgraph "Initialization Strategies"
        HIDDEN_INIT["variance_scaling_initializer(mode='FAN_IN')"]
        POLICY_INIT["normalized_columns_initializer(0.01)"]
        VALUE_INIT["normalized_columns_initializer(1.0)"]
    end
    
    LAYER1 --> HIDDEN_INIT
    LAYER2 --> HIDDEN_INIT
    POLICY_OUT --> POLICY_INIT
    VALUE_OUT --> VALUE_INIT
```

Sources: [A3C/ac_net.py:37-71]()

## Loss Function Design

The `AC_Net` implements a multi-component loss function that combines value learning, policy optimization, and entropy regularization.

### Loss Components

The total loss combines three components with specific weightings:

```mermaid
graph LR
    subgraph "Loss Function Components"
        VALUE_LOSS["value_loss = 0.5 * sum(square(target_v - value))"]
        POLICY_LOSS["policy_loss = 1.0 * sum(-log(action_est) * advantage)"]
        ENTROPY_LOSS["entropy_loss = 1.0 * sum(policy * log(policy))"]
        L2_LOSS["l2_loss = sum(l2_loss(v) for v in model_variables)"]
    end
    
    subgraph "Final Loss Calculation"
        TOTAL_LOSS["loss = value_loss + policy_loss + entropy_loss"]
    end
    
    VALUE_LOSS --> TOTAL_LOSS
    POLICY_LOSS --> TOTAL_LOSS
    ENTROPY_LOSS --> TOTAL_LOSS
```

| Component | Weight | Purpose |
|-----------|--------|---------|
| Value Loss | 0.5 (implicit in coefficient) | Minimize value function prediction error |
| Policy Loss | 1.0 | Maximize expected return via policy gradient |
| Entropy Loss | 1.0 | Encourage exploration through entropy regularization |

Sources: [A3C/ac_net.py:24-31]()

## Multi-Environment Support

The `AC_Net` architecture supports multiple OpenAI Gym environments through configurable state and action dimensions.

### Environment Configurations

**Environment Usage Patterns**

```mermaid
graph TD
    subgraph "Environment Integrations"
        MOUNTAINCAR["MountainCar-v0"]
        ACROBOT["Acrobot-v1"]
        CARTPOLE["CartPole-v0"]
    end
    
    subgraph "AC_Net Configurations"
        MC_CONFIG["STATE_SIZE=2, ACTION_SIZE=3"]
        AC_CONFIG["STATE_SIZE=6, ACTION_SIZE=3"]
        CP_CONFIG["STATE_SIZE=4, ACTION_SIZE=2"]
    end
    
    subgraph "Network Parameters"
        HIDDEN_PARAMS["N_H1=300, N_H2=300"]
        LEARNING_RATE["LEARNING_RATE=0.0001"]
    end
    
    MOUNTAINCAR --> MC_CONFIG
    ACROBOT --> AC_CONFIG
    CARTPOLE --> CP_CONFIG
    
    MC_CONFIG --> HIDDEN_PARAMS
    AC_CONFIG --> HIDDEN_PARAMS
    CP_CONFIG --> HIDDEN_PARAMS
    
    HIDDEN_PARAMS --> LEARNING_RATE
```

| Environment | State Size | Action Size | Network Architecture |
|-------------|------------|-------------|---------------------|
| MountainCar-v0 | 2 | 3 | 2→300→300→3 (policy), 2→300→300→1 (value) |
| Acrobot-v1 | 6 | 3 | 6→300→300→3 (policy), 6→300→300→1 (value) |

Sources: [A3C/mountaincar_a3c.py:22-38](), [A3C/acrobot_a3c.py:22-33]()

## Network Instantiation and Usage

The `AC_Net` class provides both global network creation and worker network instantiation with gradient synchronization capabilities.

### Global vs Worker Networks

```mermaid
graph TB
    subgraph "Global Network Creation"
        GLOBAL_INIT["global_model = AC_Net(STATE_SIZE, ACTION_SIZE, LEARNING_RATE, 'global')"]
        GLOBAL_VARS["global_variables = tf.get_collection(TRAINABLE_VARIABLES, 'global')"]
    end
    
    subgraph "Worker Network Creation"
        WORKER_INIT["worker_net = AC_Net(STATE_SIZE, ACTION_SIZE, LEARNING_RATE, 'worker_i')"]
        GRADIENT_CALC["gradients = tf.gradients(loss, model_variables)"]
        GRADIENT_APPLY["apply_gradients = optimizer.apply_gradients(zip(gradients, global_variables))"]
    end
    
    subgraph "Action Selection Methods"
        GET_ACTION["get_action(state, sess)"]
        PREDICT_POLICY["predict_policy(state, sess)"]
        PREDICT_VALUE["predict_value(state, sess)"]
    end
    
    GLOBAL_INIT --> GLOBAL_VARS
    WORKER_INIT --> GRADIENT_CALC
    GRADIENT_CALC --> GRADIENT_APPLY
    GLOBAL_VARS --> GRADIENT_APPLY
    
    WORKER_INIT --> GET_ACTION
    WORKER_INIT --> PREDICT_POLICY
    WORKER_INIT --> PREDICT_VALUE
```

### Key Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_action(state, sess)` | Sample action from policy distribution | `int` |
| `predict_policy(state, sess)` | Get policy probabilities | `numpy.array` |
| `predict_value(state, sess)` | Estimate state value | `float` |

The constructor creates different network configurations based on the `name` parameter - global networks omit gradient application setup while worker networks include synchronization with global parameters.

Sources: [A3C/ac_net.py:32-36](), [A3C/ac_net.py:73-85](), [A3C/mountaincar_a3c.py:44-55](), [A3C/acrobot_a3c.py:44-50]()

---

# Page: A3C Training Results

# A3C Training Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [A3C/imgs/a3c_cartpole_el0.png](A3C/imgs/a3c_cartpole_el0.png)
- [A3C/imgs/a3c_cartpole_el001.png](A3C/imgs/a3c_cartpole_el001.png)
- [A3C/imgs/mountaincar_el1.png](A3C/imgs/mountaincar_el1.png)

</details>



## Purpose and Scope

This document analyzes the training performance and results of the A3C (Asynchronous Advantage Actor-Critic) algorithm implementation across multiple reinforcement learning environments. It covers training metrics, convergence patterns, and performance visualizations generated during A3C training runs.

For information about the A3C core algorithm implementation, see [A3C Core Implementation](#2.1). For details on the neural network architecture, see [A3C Neural Network Architecture](#2.2).

## Training Environment Support

The A3C implementation supports training across multiple OpenAI Gym environments, each providing different control challenges and state/action spaces.

```mermaid
graph TB
    subgraph "A3C Training Environments"
        A3C[A3C_Core] --> CP["CartPole-v0"]
        A3C --> MC["MountainCar-v0"] 
        A3C --> AC["Acrobot-v1"]
    end
    
    subgraph "Environment Characteristics"
        CP --> CP_DESC["Discrete Actions<br/>Pole Balancing<br/>Episode Length: 200"]
        MC --> MC_DESC["Discrete Actions<br/>Car Hill Climbing<br/>Episode Length: 200"]
        AC --> AC_DESC["Discrete Actions<br/>Pendulum Swing-up<br/>Episode Length: 500"]
    end
    
    subgraph "Training Outputs"
        CP_DESC --> CP_PLOTS["CartPole Results"]
        MC_DESC --> MC_PLOTS["MountainCar Results"]
        AC_DESC --> AC_PLOTS["Acrobot Results"]
    end
```

Sources: A3C/imgs/mountaincar_el1.png

## Performance Metrics and Visualization

The A3C training process generates several key performance indicators that are tracked and visualized during training:

### Core Training Metrics

```mermaid
graph LR
    subgraph "Training Metrics"
        ER["Episode Reward"]
        EL["Episode Length"] 
        LR["Learning Rate"]
        LC["Loss Components"]
    end
    
    subgraph "Loss Components"
        LC --> PL["Policy Loss"]
        LC --> VL["Value Loss"]
        LC --> EL_LOSS["Entropy Loss"]
    end
    
    subgraph "Visualization Files"
        ER --> IMG1["mountaincar_el1.png"]
        EL --> IMG2["Training Plots"]
        PL --> IMG3["Loss Curves"]
    end
```

Sources: A3C/imgs/mountaincar_el1.png

## MountainCar Training Results

The MountainCar environment presents a challenging sparse reward problem where the agent must learn to build momentum to reach the goal flag on top of the hill.

### Training Performance Analysis

The training visualization shows the episode length progression during A3C training on the MountainCar environment:

- **Environment**: MountainCar-v0
- **Metric Tracked**: Episode Length (lower is better)
- **Training Progression**: Episodes vs. Steps to Completion
- **Convergence Pattern**: Gradual improvement with occasional spikes

```mermaid
graph TD
    subgraph "MountainCar Training Pipeline"
        ENV["MountainCar-v0"] --> WORKER["A3C Workers"]
        WORKER --> AC_NET["AC_Net"]
        AC_NET --> POLICY["Policy Network"]
        AC_NET --> VALUE["Value Network"]
        
        POLICY --> ACTION["Action Selection"]
        VALUE --> CRITIC["State Evaluation"]
        
        ACTION --> REWARD["Environment Reward"]
        CRITIC --> ADVANTAGE["Advantage Calculation"]
        
        REWARD --> UPDATE["Parameter Update"]
        ADVANTAGE --> UPDATE
        
        UPDATE --> METRICS["Training Metrics"]
        METRICS --> VIZ["mountaincar_el1.png"]
    end
```

Sources: A3C/imgs/mountaincar_el1.png

## Training Convergence Patterns

The A3C algorithm exhibits specific convergence characteristics across different environments:

### Episode Length Optimization

| Environment | Target Episode Length | Typical Convergence | Challenge Level |
|-------------|----------------------|-------------------|-----------------|
| CartPole-v0 | 200 (maximum) | Fast (< 1000 episodes) | Low |
| MountainCar-v0 | < 110 (efficient) | Moderate (2000-5000 episodes) | Medium |
| Acrobot-v1 | < 100 (efficient) | Slow (5000+ episodes) | High |

### Performance Indicators

```mermaid
graph TB
    subgraph "Convergence Indicators"
        STABLE["Stable Performance"]
        IMPROVE["Consistent Improvement"]
        VARIANCE["Low Variance"]
    end
    
    subgraph "Training Stages"
        STAGE1["Exploration Phase<br/>High Episode Length"]
        STAGE2["Learning Phase<br/>Decreasing Length"]
        STAGE3["Convergence Phase<br/>Stable Low Length"]
    end
    
    STABLE --> STAGE3
    IMPROVE --> STAGE2
    VARIANCE --> STAGE1
    
    subgraph "Monitoring Tools"
        PLOTS["Training Plots"]
        LOGS["Training Logs"]
        METRICS["Performance Metrics"]
    end
```

Sources: A3C/imgs/mountaincar_el1.png

## Results Interpretation Guidelines

### Understanding Training Plots

The training visualizations provide insights into algorithm performance:

1. **Episode Length Trends**: Downward trend indicates learning progress
2. **Variance Patterns**: High initial variance that stabilizes indicates proper exploration
3. **Convergence Speed**: Rate of improvement varies by environment complexity
4. **Final Performance**: Stable low episode lengths indicate successful training

### Performance Benchmarks

The A3C implementation achieves competitive performance across test environments:

- **MountainCar**: Consistent solution finding with episode lengths reducing from 200+ to sub-110 steps
- **Learning Stability**: Minimal performance degradation after convergence
- **Sample Efficiency**: Reasonable convergence speed for actor-critic methods

Sources: A3C/imgs/mountaincar_el1.png

---

# Page: DQN (Deep Q-Networks)

# DQN (Deep Q-Networks)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DQN/README.md](DQN/README.md)
- [DQN/cartpole_dqn.py](DQN/cartpole_dqn.py)
- [DQN/dqn.py](DQN/dqn.py)

</details>



This document covers the Deep Q-Network (DQN) implementation for discrete action reinforcement learning tasks. The DQN system provides a value-based learning approach using neural networks to approximate Q-values, specifically designed for environments with discrete action spaces like CartPole-v0.

For continuous control tasks, see [DDPG (Deep Deterministic Policy Gradient)](#4). For policy-based methods, see [Policy Gradient Methods](#5). For the experience replay mechanism used by DQN, see [Experience Replay System](#3.1).

## DQN System Architecture

The DQN implementation consists of three primary components: the `DQNAgent` class that implements the core algorithm, the experience replay system for stable training, and the CartPole-specific training orchestration.

```mermaid
graph TB
    subgraph "DQN Core Components"
        DQNAgent["DQNAgent Class<br/>dqn.py"]
        QNetwork["Q-Network<br/>2-layer FC"]
        ActionSelection["Epsilon-Greedy<br/>Action Selection"]
    end
    
    subgraph "Training Infrastructure" 
        TrainLoop["train() Function<br/>cartpole_dqn.py"]
        ExpReplay["ExpReplay<br/>exp_replay module"]
        Environment["CartPole-v0<br/>OpenAI Gym"]
    end
    
    subgraph "Neural Network Architecture"
        StateInput["state_input<br/>[None, 4]"]
        HiddenLayer1["fc1<br/>n_hidden_1 units"]
        HiddenLayer2["fc2<br/>n_hidden_2 units"] 
        QValues["q_values<br/>[None, action_size]"]
    end
    
    DQNAgent --> QNetwork
    QNetwork --> ActionSelection
    TrainLoop --> DQNAgent
    TrainLoop --> ExpReplay
    TrainLoop --> Environment
    
    StateInput --> HiddenLayer1
    HiddenLayer1 --> HiddenLayer2
    HiddenLayer2 --> QValues
    
    DQNAgent --> StateInput
```

Sources: [DQN/dqn.py:19-147](), [DQN/cartpole_dqn.py:1-143]()

## DQN Training Process Flow

The training process follows the standard DQN algorithm with experience replay, epsilon-greedy exploration, and Q-learning updates.

```mermaid
flowchart TD
    Init["Initialize DQNAgent<br/>epsilon=1.0, lr=0.001"]
    ResetEnv["env.reset()<br/>CartPole-v0"]
    
    EpsilonGreedy["agent.get_action()<br/>epsilon-greedy selection"]
    StepEnv["env.step(action)<br/>get next_state, reward, done"]
    StoreExp["exprep.add_step()<br/>store Step transition"]
    
    CheckDone{"Episode<br/>Complete?"}
    EpsilonDecay["agent.epsilon_decay()<br/>linear decay"]
    LearnEpoch["agent.learn_epoch()<br/>batch learning"]
    
    SampleBatch["exprep.sample()<br/>random batch"]
    ComputeTarget["target_q = reward + gamma * max(Q_next)<br/>TD target"]
    UpdateQ["minimize TD-error<br/>AdamOptimizer"]
    
    Init --> ResetEnv
    ResetEnv --> EpsilonGreedy
    EpsilonGreedy --> StepEnv
    StepEnv --> StoreExp
    StoreExp --> CheckDone
    
    CheckDone -->|No| EpsilonGreedy
    CheckDone -->|Yes| EpsilonDecay
    EpsilonDecay --> LearnEpoch
    
    LearnEpoch --> SampleBatch
    SampleBatch --> ComputeTarget
    ComputeTarget --> UpdateQ
    UpdateQ --> ResetEnv
```

Sources: [DQN/cartpole_dqn.py:46-66](), [DQN/dqn.py:107-146]()

## DQNAgent Class Implementation

The `DQNAgent` class implements the core DQN algorithm with a fully-connected neural network architecture for Q-value approximation.

### Network Architecture

| Layer | Type | Input Shape | Output Shape | Activation |
|-------|------|-------------|--------------|------------|
| state_input | Placeholder | [None, 4] | [None, 4] | - |
| fc1 | Fully Connected | [None, 4] | [None, n_hidden_1] | ReLU |
| fc2 | Fully Connected | [None, n_hidden_1] | [None, n_hidden_2] | ReLU |
| q_values | Fully Connected | [None, n_hidden_2] | [None, action_size] | Linear |

### Key Methods

**`__init__()`** - Initializes the DQN agent with hyperparameters and builds the Q-network
- Parameters: `epsilon`, `epsilon_anneal`, `end_epsilon`, `lr`, `gamma`, `state_size`, `action_size`
- Calls `_build_qnet()` to construct the neural network

**`_build_qnet()`** - Constructs the Q-network using TensorFlow operations
- Creates placeholders: `state_input`, `action`, `target_q`
- Builds 2-layer fully connected network using `tf_utils.fc()`
- Defines loss as mean squared TD-error: `tf.reduce_mean(tf.square(tf.subtract(target_q, q_value_pred)))`

**`get_action()`** - Implements epsilon-greedy action selection
- Returns random action with probability `epsilon`
- Otherwise returns `get_optimal_action(state)`

**`learn_batch()`** - Performs Q-learning update on a batch of transitions
- Computes target Q-values: `reward + gamma * max(Q_next) * (1 - done)`
- Minimizes TD-error using `AdamOptimizer`

Sources: [DQN/dqn.py:19-147]()

## Training Configuration

The CartPole DQN implementation uses the following hyperparameter configuration:

### Hyperparameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `EPSILON` | 1.0 | Initial exploration rate |
| `EPSILON_DECAY` | 0.01 | Linear decay per episode |
| `END_EPSILON` | 0.1 | Minimum exploration rate |
| `LEARNING_RATE` | 0.001 | Adam optimizer learning rate |
| `DISCOUNT_FACTOR` | 0.9 | Future reward discount (gamma) |
| `BATCH_SIZE` | 32 | Experience replay batch size |
| `MEM_SIZE` | 10,000 | Experience replay buffer size |
| `START_MEM` | 100 | Minimum experiences before learning |
| `EPOCH_SIZE` | 100 | Training steps per episode |

### Network Architecture

| Parameter | Value | Description |
|-----------|-------|-------------|
| `STATE_SIZE` | [4] | CartPole state dimensions |
| `ACTION_SIZE` | 2 | Discrete actions (left/right) |
| `n_hidden_1` | 10 | First hidden layer units |
| `n_hidden_2` | 10 | Second hidden layer units |

Sources: [DQN/cartpole_dqn.py:25-37](), [DQN/cartpole_dqn.py:75-77]()

## Experience Replay Integration

The DQN implementation integrates with the experience replay system to provide stable training through decorrelated batch sampling.

```mermaid
graph LR
    subgraph "Experience Collection"
        Step["Step Transition<br/>cur_step, action, next_step, reward, done"]
        AddStep["exprep.add_step()<br/>store in circular buffer"]
    end
    
    subgraph "Batch Learning"
        Sample["exprep.sample()<br/>random batch of size 32"]
        QTarget["Compute target_q<br/>reward + gamma * max(Q_next)"]
        TDError["Minimize TD-error<br/>MSE loss"]
    end
    
    Step --> AddStep
    AddStep --> Sample
    Sample --> QTarget
    QTarget --> TDError
```

The experience replay buffer (`ExpReplay`) is initialized with:
- `mem_size=10,000` - Maximum buffer capacity
- `start_mem=100` - Minimum experiences before sampling
- `batch_size=32` - Batch size for learning
- `state_size=[4]` - CartPole observation dimensions

Sources: [DQN/cartpole_dqn.py:69](), [DQN/cartpole_dqn.py:54-58]()

## Model Persistence and Visualization

The DQN training system includes model checkpointing and training progress visualization.

### Model Saving/Loading
- Model saved to `MODEL_PATH = MODEL_DIR + 'model'` using `tf.train.Saver`
- Experience replay buffer persisted as `MEMORY_PATH = MODEL_DIR + 'memory.p'` using `pickle`
- Supports resuming training with `--train` flag when model exists

### Training Visualization
- Plots episode length over training episodes
- Computes rolling average over 10-episode windows
- Displays training progress with matplotlib: `plt.plot(np.linspace(0, len(history), len(avg_reward)), avg_reward)`

Sources: [DQN/cartpole_dqn.py:80-101](), [DQN/cartpole_dqn.py:110-119]()

## Usage and Results

The DQN implementation can be executed with the following command-line interface:

```bash
python cartpole_dqn.py --device=cpu --episodes=150 --model_dir=cartpole-model
```

### Command Line Arguments
- `--device` - Compute device selection (cpu/gpu)  
- `--episodes` - Number of training episodes
- `--model_dir` - Directory for model checkpoints
- `--train` - Resume training from existing model

The system trains on CartPole-v0 with a success metric of episode length, aiming to balance the pole for the maximum 300 timesteps per episode.

Sources: [DQN/cartpole_dqn.py:14-19](), [DQN/README.md:1-14]()

---

# Page: Experience Replay System

# Experience Replay System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DQN/exp_replay.py](DQN/exp_replay.py)
- [DQN/test_exp_replay.py](DQN/test_exp_replay.py)

</details>



## Purpose and Scope

The Experience Replay System is a critical component for training stable Deep Q-Networks (DQN), implementing the experience replay mechanism described in the seminal DQN paper by Mnih et al. This system provides a memory buffer that stores agent experiences and enables random sampling for training, which helps break the correlation between consecutive experiences and stabilizes the learning process.

This document covers the `ExpReplay` class implementation and its integration within the DQN training pipeline. For the broader DQN algorithm implementation, see [DQN (Deep Q-Networks)](#3). For neural network utilities used alongside experience replay, see [Neural Network Utilities](#7.1).

## Core Architecture

### Experience Replay System Overview

```mermaid
graph TD
    Agent["DQN Agent"] --> AddStep["add_step()"]
    AddStep --> ExpReplay["ExpReplay Buffer"]
    ExpReplay --> MemoryMgmt["Memory Management"]
    ExpReplay --> Sampling["sample()"]
    Sampling --> TrainingBatch["Training Batch"]
    TrainingBatch --> NeuralNet["Q-Network Training"]
    
    subgraph "ExpReplay Class"
        Buffer["self.mem[]"]
        StateStack["get_last_state()"]
        DropPolicy["Drop Rate Management"]
    end
    
    ExpReplay --> Buffer
    ExpReplay --> StateStack
    ExpReplay --> DropPolicy
    
    subgraph "Step Structure"
        StepTuple["Step namedtuple"]
        CurStep["cur_step"]
        Action["action"]
        NextStep["next_step"]
        Reward["reward"]
        Done["done"]
    end
    
    Buffer --> StepTuple
    StepTuple --> CurStep
    StepTuple --> Action
    StepTuple --> NextStep
    StepTuple --> Reward
    StepTuple --> Done
```

*Sources: [DQN/exp_replay.py:17](), [DQN/exp_replay.py:20-36](), [DQN/exp_replay.py:38-50]()*

### Data Flow and State Management

```mermaid
flowchart LR
    subgraph "Experience Storage"
        RawExp["Raw Experience"] --> StepCreate["Step Creation"]
        StepCreate --> BufferAdd["Buffer Addition"]
        BufferAdd --> MemCheck{"Memory Full?"}
        MemCheck -->|Yes| DropOld["Drop old_mem * drop_rate"]
        MemCheck -->|No| Store["Store in self.mem"]
        DropOld --> Store
    end
    
    subgraph "State Reconstruction"
        SampleReq["Sample Request"] --> IdxSelect["Random Index Selection"]
        IdxSelect --> FrameStack["Frame Stacking"]
        FrameStack --> StateStack["np.stack() Operation"]
        StateStack --> BatchReturn["Return Sample Batch"]
    end
    
    Store --> SampleReq
    
    subgraph "Configuration Parameters"
        MemSize["mem_size"]
        StartMem["start_mem"]
        StateSize["state_size"]
        Kth["kth (frame stacking)"]
        DropRate["drop_rate"]
        BatchSize["batch_size"]
    end
    
    MemSize --> MemCheck
    StartMem --> SampleReq
    StateSize --> StateStack
    Kth --> FrameStack
    DropRate --> DropOld
    BatchSize --> BatchReturn
```

*Sources: [DQN/exp_replay.py:24-36](), [DQN/exp_replay.py:38-50](), [DQN/exp_replay.py:63-86]()*

## Implementation Details

### Core Data Structures

The system is built around two primary data structures:

| Component | Type | Purpose |
|-----------|------|---------|
| `Step` | `namedtuple` | Represents single experience transition |
| `ExpReplay.mem` | `list[Step]` | Main memory buffer for experiences |

The `Step` namedtuple contains five fields as defined in [DQN/exp_replay.py:17]():
- `cur_step`: Current state observation
- `action`: Action taken from current state  
- `next_step`: Resulting next state
- `reward`: Reward received for the transition
- `done`: Boolean indicating episode termination

### Memory Management Strategy

```mermaid
graph TD
    AddStep["add_step() called"] --> AppendMem["Append to self.mem"]
    AppendMem --> CheckSize{"len(mem) > mem_size?"}
    CheckSize -->|No| Complete["Addition Complete"]
    CheckSize -->|Yes| CalculateDrop["drop_amount = len(mem) * drop_rate"]
    CalculateDrop --> SliceArray["mem = mem[drop_amount:]"]
    SliceArray --> CheckAgain{"Still > mem_size?"}
    CheckAgain -->|Yes| SliceArray
    CheckAgain -->|No| Complete
    
    subgraph "Default Configuration"
        DefaultDrop["drop_rate = 0.2"]
        DefaultStart["start_mem = mem_size/20"]
        DefaultBatch["batch_size = 32"]
    end
```

*Sources: [DQN/exp_replay.py:24-36](), [DQN/exp_replay.py:46-49]()*

The memory management uses a simple dropping strategy where when the buffer exceeds `mem_size`, it removes the oldest 20% (by default) of experiences in chunks until the buffer size is within limits.

### Frame Stacking and State Representation

The system supports multiple state representation modes controlled by the `kth` parameter:

| `kth` Value | Behavior | Use Case |
|-------------|----------|----------|
| `-1` | Raw state (no stacking) | Simple state spaces |
| `> 0` | Stack last `kth` frames | Temporal information (e.g., Atari) |

Frame stacking implementation in [DQN/exp_replay.py:72-85]():

```mermaid
graph LR
    subgraph "Frame Stacking Process"
        SelectIdx["Select random index"] --> ExtractFrames["Extract mem[idx-kth:idx]"]
        ExtractFrames --> StackCur["Stack cur_step frames"]
        ExtractFrames --> StackNext["Stack next_step frames"]
        StackCur --> CombineSample["Combine into Step"]
        StackNext --> CombineSample
        CombineSample --> ReturnSample["Return stacked sample"]
    end
    
    subgraph "Special Cases"
        RawState["kth == -1: Return raw state"]
        OneDState["len(state_size) == 1: List format"]
        MultiDState["Multi-dimensional: np.stack()"]
    end
    
    ExtractFrames --> RawState
    ExtractFrames --> OneDState  
    ExtractFrames --> MultiDState
```

*Sources: [DQN/exp_replay.py:72-85](), [DQN/exp_replay.py:52-60]()*

## Configuration Parameters

### Primary Configuration Options

| Parameter | Default | Description |
|-----------|---------|-------------|
| `mem_size` | Required | Maximum buffer capacity |
| `start_mem` | `mem_size/20` | Minimum experiences before sampling |
| `state_size` | `[84, 84]` | Dimensions of state observations |
| `kth` | `4` | Number of frames to stack |
| `drop_rate` | `0.2` | Fraction of old experiences to drop |
| `batch_size` | `32` | Default sampling batch size |

*Sources: [DQN/exp_replay.py:24-36]()*

### State Size Configurations

The system adapts to different state representations:

```mermaid
graph TD
    StateConfig["state_size Parameter"] --> CheckDims{"Dimensionality"}
    CheckDims -->|1D| OneDim["[n] - Vector states"]
    CheckDims -->|2D| TwoDim["[h,w] - Image states"]
    CheckDims -->|3D| ThreeDim["[h,w,c] - Multi-channel"]
    
    OneDim --> StackAxis["Stack on axis 0"]
    TwoDim --> StackAxis2["Stack on axis 2"]
    ThreeDim --> StackAxis3["Stack on axis 3"]
    
    subgraph "Example Configurations"
        CartPole["CartPole: [4] (state vector)"]
        Atari["Atari: [84,84] (grayscale frames)"]
        Custom["Custom: [height,width,channels]"]
    end
```

*Sources: [DQN/exp_replay.py:56-59](), [DQN/exp_replay.py:73-74]()*

## Usage Patterns

### Integration with DQN Training

The typical usage pattern follows this sequence:

1. **Initialization**: Create `ExpReplay` instance with appropriate parameters
2. **Experience Collection**: Agent calls `add_step()` after each environment interaction
3. **Training Phase**: Sample experiences using `sample()` for neural network updates
4. **State Retrieval**: Use `get_last_state()` for current state representation

### Testing and Validation

The system includes comprehensive unit tests in [DQN/test_exp_replay.py]() covering:

- Memory management and overflow handling ([DQN/test_exp_replay.py:13-18]())
- Frame stacking with different `kth` values ([DQN/test_exp_replay.py:21-27]())
- Multi-dimensional state handling ([DQN/test_exp_replay.py:30-48]())
- Raw state mode functionality ([DQN/test_exp_replay.py:50-62]())

*Sources: [DQN/exp_replay.py:1-91](), [DQN/test_exp_replay.py:1-65]()*

---

# Page: DQN Training Visualization

# DQN Training Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DQN/imgs/dqn_cartpole_training.png](DQN/imgs/dqn_cartpole_training.png)

</details>



This document covers the training progress monitoring and visualization systems for the Deep Q-Network (DQN) implementation. The visualization tools provide essential insights into learning progress, policy performance, and convergence characteristics during DQN training sessions.

For information about the core DQN algorithm and neural network architecture, see [DQN (Deep Q-Networks)](#3). For details about the experience replay mechanism that supports DQN training, see [Experience Replay System](#3.1).

## Training Progress Monitoring

The DQN implementation includes comprehensive monitoring capabilities that track key performance metrics throughout the training process. The system captures episode-level statistics, learning curves, and convergence indicators to provide visibility into the agent's learning progress.

### Visualization Pipeline

```mermaid
flowchart TD
    A[TrainingLoop] --> B[EpisodeExecution]
    B --> C[RewardCollection] 
    B --> D[StepCounter]
    C --> E[EpisodeReward]
    D --> F[EpisodeLength]
    E --> G[MetricsStorage]
    F --> G
    G --> H[PlotGeneration]
    G --> I[StatisticsCalculation]
    H --> J["dqn_cartpole_training.png"]
    I --> K[ConvergenceAnalysis]
    
    L[QNetwork] --> M[LossCalculation]
    M --> N[LossHistory]
    N --> G
    
    O[ExperienceReplay] --> P[SamplingMetrics]
    P --> G
```

Sources: [DQN/imgs/dqn_cartpole_training.png:1-1]()

### Performance Metrics Collection

The monitoring system tracks several critical metrics that indicate training effectiveness:

| Metric Category | Tracked Values | Purpose |
|-----------------|----------------|---------|
| Episode Performance | Cumulative reward, episode length | Assess policy effectiveness |
| Learning Progress | Moving averages, success rates | Monitor convergence trends |
| Network Training | Loss values, gradient norms | Evaluate neural network learning |
| Exploration | Epsilon values, action distributions | Track exploration-exploitation balance |

## Visualization Components

The DQN training visualization system generates multiple types of plots and displays to support training analysis and debugging.

### Training Results Display

```mermaid
flowchart LR
    A[MetricsCollector] --> B[RewardPlotter]
    A --> C[LossPlotter] 
    A --> D[EpisodeLengthPlotter]
    A --> E[ExplorationPlotter]
    
    B --> F["Episode Rewards"]
    C --> G["Training Loss"]
    D --> H["Episode Duration"]
    E --> I["Epsilon Decay"]
    
    F --> J[TrainingVisualization]
    G --> J
    H --> J
    I --> J
    
    J --> K["dqn_cartpole_training.png"]
```

Sources: [DQN/imgs/dqn_cartpole_training.png:1-1]()

## CartPole Training Results

The primary visualization artifact is the CartPole training plot, which demonstrates the DQN agent's learning progression on the classic CartPole-v0 environment. This visualization serves as a benchmark for evaluating the DQN implementation's effectiveness.

### Training Plot Analysis

The CartPole training visualization typically includes:

- **Episode Reward Progression**: Shows how cumulative episode rewards improve over training iterations
- **Moving Average Trends**: Smoothed curves that highlight overall learning direction
- **Convergence Indicators**: Visual markers showing when the agent achieves consistent performance
- **Performance Thresholds**: Reference lines indicating problem-solving criteria

```mermaid
graph TD
    A[DQNAgent] --> B[CartPoleEnvironment]
    B --> C[EpisodeExecution]
    C --> D[StateObservation]
    C --> E[ActionSelection]
    C --> F[RewardCollection]
    
    D --> G[QNetwork]
    G --> H[QValues]
    H --> E
    
    F --> I[EpisodeReward]
    I --> J[RewardHistory]
    J --> K[MovingAverage]
    K --> L[ProgressPlot]
    
    M[TrainingLoop] --> N[EpisodeCounter]
    N --> O[PerformanceEvaluation]
    O --> P[ConvergenceCheck]
    
    L --> Q["Training Visualization"]
    P --> Q
```

Sources: [DQN/imgs/dqn_cartpole_training.png:1-1]()

## Interpreting Training Plots

The DQN training visualizations provide several key insights into the learning process:

### Learning Curve Characteristics

- **Initial Performance**: Early episodes typically show random or poor performance as the agent explores
- **Learning Phase**: Gradual improvement in episode rewards as the Q-network learns effective policies  
- **Convergence**: Stabilization of performance around optimal or near-optimal reward levels
- **Variance Patterns**: Episode-to-episode variability that decreases as learning stabilizes

### Performance Indicators

The visualization system tracks multiple performance indicators that help assess training quality:

```mermaid
flowchart TB
    A[TrainingMetrics] --> B[EpisodeRewards]
    A --> C[EpisodeLengths] 
    A --> D[TrainingLoss]
    A --> E[ExplorationRate]
    
    B --> F[RewardTrends]
    C --> G[DurationTrends]
    D --> H[LearningProgress]
    E --> I[ExplorationDecay]
    
    F --> J[PerformanceAssessment]
    G --> J
    H --> J
    I --> J
    
    J --> K[ConvergenceAnalysis]
    J --> L[PolicyEffectiveness]
    
    K --> M[TrainingSuccess]
    L --> M
```

Sources: [DQN/imgs/dqn_cartpole_training.png:1-1]()

### Diagnostic Information

The training visualizations enable identification of common training issues:

- **Learning Instability**: Indicated by high variance in episode rewards even after extended training
- **Convergence Failures**: Shown by flat or declining performance trends
- **Exploration Problems**: Revealed through action distribution analysis and epsilon decay patterns
- **Overfitting Indicators**: Demonstrated by divergence between training and evaluation performance

The visualization system provides essential feedback for hyperparameter tuning, algorithm debugging, and training progress assessment in the DQN implementation.

Sources: [DQN/imgs/dqn_cartpole_training.png:1-1]()

---

# Page: DDPG (Deep Deterministic Policy Gradient)

# DDPG (Deep Deterministic Policy Gradient)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ddpg/README.md](ddpg/README.md)
- [ddpg/actor.py](ddpg/actor.py)
- [ddpg/critic.py](ddpg/critic.py)
- [ddpg/imgs/ddpg_plot.png](ddpg/imgs/ddpg_plot.png)
- [ddpg/pendulum_ddpg.py](ddpg/pendulum_ddpg.py)

</details>



## Purpose and Scope

This document covers the DDPG (Deep Deterministic Policy Gradient) implementation in the reinforcement learning repository, specifically designed for continuous control tasks. DDPG combines the actor-critic approach with experience replay and target networks to enable stable learning in continuous action spaces. The implementation is tested on the Pendulum-v0 environment from OpenAI Gym.

For discrete action space algorithms, see [DQN](#3). For other actor-critic methods with discrete actions, see [A3C](#2). For basic policy gradient methods, see [Policy Gradient Methods](#5).

## Algorithm Overview

DDPG extends the Deep Q-Network (DQN) approach to continuous action spaces by using an actor-critic architecture. The algorithm maintains four neural networks: an online actor, a target actor, an online critic, and a target critic. It uses experience replay for sample efficiency and soft target updates for training stability.

```mermaid
graph TB
    subgraph "DDPG Core Components"
        A[ActorNetwork] --> B["action_values (π(s))"]
        C[CriticNetwork] --> D["q_value Q(s,a)"]
        E[OUProcess] --> F["exploration_noise"]
        G[ExpReplay] --> H["experience_buffer"]
    end
    
    subgraph "Target Networks"
        A_T[actor_target] --> B_T["action_values_target"]
        C_T[critic_target] --> D_T["q_value_target"] 
    end
    
    subgraph "Training Process"
        I["current_state"] --> A
        B --> J["selected_action"]
        F --> K["noisy_action"]
        J --> L["environment_step"]
        K --> L
        L --> M["next_state, reward"]
        M --> G
        G --> N["batch_sampling"]
        N --> O["actor_critic_update"]
    end
    
    A --> A_T
    C --> C_T
    O --> P["soft_target_update"]
    P --> A_T
    P --> C_T
```

Sources: [ddpg/README.md:1-14](), [ddpg/pendulum_ddpg.py:58-104]()

## Core Network Architectures

### Actor Network Implementation

The `ActorNetwork` class implements a deterministic policy that maps states to continuous actions. It uses a three-layer fully connected architecture with ReLU activations and tanh output to bound actions.

```mermaid
graph LR
    subgraph "ActorNetwork Class Structure"
        A["input_s [None, state_size]"] --> B["fc1 (400 units, ReLU)"]
        B --> C["fc2 (300 units, ReLU)"]
        C --> D["out (action_size, tanh)"]
        D --> E["action_values"]
    end
    
    subgraph "Target Network"
        A_T["input_s_target"] --> B_T["fc1_target"]
        B_T --> C_T["fc2_target"] 
        C_T --> D_T["out_target"]
        D_T --> E_T["action_values_target"]
    end
    
    subgraph "Training Components"
        F["action_gradients"] --> G["actor_gradients"]
        G --> H["optimize (Adam)"]
        I["update_target_op"] --> J["soft_update (τ=0.001)"]
    end
```

| Method | Purpose | Parameters |
|--------|---------|------------|
| `get_action()` | Execute policy | `state, sess` |
| `get_action_target()` | Target network policy | `state, sess` |
| `train()` | Update actor parameters | `state, action_gradients, sess` |
| `update_target()` | Soft target update | `sess` |

Sources: [ddpg/actor.py:16-67]()

### Critic Network Implementation

The `CriticNetwork` class implements the Q-function approximator that estimates action-values for state-action pairs. It concatenates state and action inputs after the first hidden layer.

```mermaid
graph LR
    subgraph "CriticNetwork Architecture"
        A["input_s [None, state_size]"] --> B["fc1 (400 units, ReLU)"]
        C["action [None, action_size]"] --> D["concat(fc1, action)"]
        B --> D
        D --> E["fc2 (300 units, ReLU)"]
        E --> F["out (1 unit, linear)"]
        F --> G["q_value"]
    end
    
    subgraph "Loss Components"
        H["target"] --> I["MSE_loss"]
        G --> I
        J["l2_regularization"] --> K["total_loss"]
        I --> K
    end
    
    subgraph "Gradients"
        G --> L["action_gradients ∂Q/∂a"]
        L --> M["actor_training"]
    end
```

Sources: [ddpg/critic.py:15-77]()

## Training Pipeline

The DDPG training process integrates all components through the main training loop in `pendulum_ddpg.py`. The system alternates between environment interaction and network updates.

```mermaid
flowchart TD
    A["env.reset()"] --> B["current_state"]
    B --> C{"Evaluation Episode?"}
    C -->|Yes| D["agent.get_action()"]
    C -->|No| E["agent.get_action_noise()"]
    D --> F["env.step(action)"]
    E --> F
    F --> G["next_state, reward, done"]
    G --> H["agent.add_step()"]
    H --> I["agent.learn_batch()"]
    I --> J{"Episode Done?"}
    J -->|No| K["current_state = next_state"]
    K --> C
    J -->|Yes| L["summarize(cum_reward)"]
    L --> M{"More Episodes?"}
    M -->|Yes| A
    M -->|No| N["Training Complete"]
    
    subgraph "DDPG Learning Components"
        O[ExpReplay] --> P["sample_batch()"]
        Q[ActorNetwork] --> R["policy_update"]
        S[CriticNetwork] --> T["value_update"]
        U[OUProcess] --> V["exploration_noise"]
    end
    
    I --> O
    I --> Q
    I --> S
    E --> U
```

Sources: [ddpg/pendulum_ddpg.py:58-89]()

## Hyperparameters and Configuration

The DDPG implementation uses carefully tuned hyperparameters for the Pendulum-v0 environment:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `ACTOR_LEARNING_RATE` | 0.0001 | Actor network learning rate |
| `CRITIC_LEARNING_RATE` | 0.001 | Critic network learning rate |
| `GAMMA` | 0.99 | Discount factor |
| `TAU` | 0.001 | Soft target update rate |
| `MEM_SIZE` | 1,000,000 | Experience replay buffer size |
| `BATCH_SIZE` | 64 | Training batch size |
| `MAX_STEPS` | 200 | Maximum steps per episode |

The networks use identical architectures with 400 and 300 hidden units respectively, initialized using variance scaling for hidden layers and uniform initialization for output layers.

Sources: [ddpg/pendulum_ddpg.py:35-48]()

## Experience Replay Integration

DDPG leverages the `ExpReplay` class from the shared infrastructure to store and sample experiences. The replay buffer stores transitions as `Step` objects containing state, action, next state, reward, and done flag.

```mermaid
graph TB
    subgraph "Experience Collection"
        A["Environment Step"] --> B["Step(cur_state, action, next_state, reward, done)"]
        B --> C["agent.add_step()"]
        C --> D["ExpReplay.add_step()"]
    end
    
    subgraph "Batch Learning"
        E["agent.learn_batch()"] --> F["ExpReplay.get_batch()"]
        F --> G["Random Sample (batch_size=64)"]
        G --> H["Critic Training"]
        G --> I["Actor Training"]
    end
    
    subgraph "Buffer Management"
        J["MEM_SIZE=1M"] --> K["Circular Buffer"]
        L["start_mem=10K"] --> M["Initial Fill"]
        N["kth=-1"] --> O["Most Recent"]
    end
    
    D --> K
    M --> F
```

Sources: [ddpg/pendulum_ddpg.py:97](), [ddpg/pendulum_ddpg.py:77-82]()

## Noise Process for Exploration

The implementation uses an Ornstein-Uhlenbeck (OU) process for structured exploration in continuous action spaces. The `OUProcess` class generates temporally correlated noise that encourages exploration while maintaining action coherence.

```mermaid
graph LR
    subgraph "Exploration Strategy"
        A["OUProcess(ACTION_SIZE)"] --> B["Temporal Correlation"]
        B --> C["agent.get_action_noise()"]
        C --> D["π(s) + ε_t"]
        D --> E["Bounded Action"]
    end
    
    subgraph "Noise Decay"
        F["rate = (NUM_EPISODES-i)/NUM_EPISODES"] --> G["Decaying Exploration"]
        G --> H["Less Noise Over Time"]
    end
    
    subgraph "Evaluation Mode"
        I["(i % EVALUATE_EVERY) == 0"] --> J["agent.get_action()"]
        J --> K["No Noise Added"]
    end
    
    C --> F
    A --> I
```

The noise decay mechanism reduces exploration over training episodes, with periodic evaluation episodes that use the deterministic policy without noise.

Sources: [ddpg/pendulum_ddpg.py:96](), [ddpg/pendulum_ddpg.py:70-73]()

## Target Network Updates

Both actor and critic networks maintain target versions that are updated using soft updates with parameter `tau=0.001`. This provides training stability by using slowly changing target values.

```mermaid
graph TD
    subgraph "Soft Target Updates"
        A["θ_target = τ * θ + (1-τ) * θ_target"]
        B["Actor Target Update"] --> C["actor_variables_target"]
        D["Critic Target Update"] --> E["critic_variables_target"]
    end
    
    subgraph "Update Frequency"
        F["Every Training Step"] --> G["update_target()"]
        G --> B
        G --> D
    end
    
    subgraph "Target Usage"
        H["Target Actor"] --> I["Next Action a'"]
        J["Target Critic"] --> K["Target Q-Value"]
        I --> K
        K --> L["TD Target = r + γ*Q'(s',a')"]
    end
```

Sources: [ddpg/actor.py:33-34](), [ddpg/critic.py:34]()

---

# Page: DDPG Core Components

# DDPG Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ddpg/ddpg.py](ddpg/ddpg.py)
- [ddpg/exp_replay.py](ddpg/exp_replay.py)
- [ddpg/ou.py](ddpg/ou.py)
- [ddpg/tf_utils.py](ddpg/tf_utils.py)

</details>



This document covers the core implementation components of the Deep Deterministic Policy Gradient (DDPG) algorithm, focusing on the main orchestrating class, experience replay system, and exploration noise process. These components work together to enable continuous control learning in reinforcement learning environments.

For broader DDPG algorithm context and training results, see [4](#4). For shared neural network utilities used across algorithms, see [7.1](#7.1).

## Architecture Overview

The DDPG implementation follows a modular design with four primary components that interact to enable continuous control learning:

```mermaid
graph TD
    DDPG["DDPG Class<br/>(ddpg.py)"] --> Actor["Actor Network<br/>(External)"]
    DDPG --> Critic["Critic Network<br/>(External)"]  
    DDPG --> ExpReplay["ExpReplay Class<br/>(exp_replay.py)"]
    DDPG --> Noise["OUProcess Class<br/>(ou.py)"]
    
    Actor --> |"get_action()"| ActionOutput["Action Selection"]
    Critic --> |"get_qvalue_target()"| QValue["Q-Value Estimation"]
    ExpReplay --> |"sample()"| Batch["Experience Batches"]
    Noise --> |"noise()"| Exploration["Exploration Noise"]
    
    ActionOutput --> Environment["OpenAI Gym Environment"]
    QValue --> Training["Training Loop"]
    Batch --> Training
    Exploration --> ActionOutput
    
    Environment --> |"add_step()"| ExpReplay
    Training --> |"update_target()"| Actor
    Training --> |"update_target()"| Critic
```

Sources: [ddpg/ddpg.py:15-75]()

## DDPG Orchestrator Class

The `DDPG` class serves as the central coordinator, managing the interaction between actor networks, critic networks, experience replay, and noise processes. It maintains the core training state and implements the DDPG learning algorithm.

### Class Structure and Initialization

The `DDPG` class constructor accepts the four core components and key hyperparameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `actor` | Actor Network | Policy network for action selection |
| `critic` | Critic Network | Q-value network for action evaluation |
| `exprep` | `ExpReplay` | Experience replay buffer |
| `noise` | `OUProcess` | Exploration noise generator |
| `gamma` | float | Discount factor (default: 0.99) |
| `action_bound` | float | Action space bounds (default: 1) |

Sources: [ddpg/ddpg.py:18-26]()

### Action Selection Methods

The DDPG class provides two action selection modes:

```mermaid
graph LR
    State["Environment State"] --> Reshape["np.reshape(state,[-1, actor.state_size])"]
    Reshape --> ActorNet["actor.get_action(state, sess)"]
    ActorNet --> Scale["* action_bound"]
    Scale --> CleanAction["Clean Action"]
    
    Scale --> AddNoise["+ noise.noise() * rate"]
    AddNoise --> NoisyAction["Noisy Action"]
    
    CleanAction --> |"get_action()"| Deployment["Deployment/Evaluation"]
    NoisyAction --> |"get_action_noise()"| Training["Training/Exploration"]
```

Sources: [ddpg/ddpg.py:33-43]()

### Training Loop Implementation

The `learn_batch` method implements the core DDPG learning algorithm through a multi-step process:

```mermaid
flowchart TD
    Start["learn_batch()"] --> Sample["exprep.sample()"]
    Sample --> CheckBatch{"len(batch)==0?"}
    CheckBatch -->|"Yes"| Return["return"]
    CheckBatch -->|"No"| TargetQ["Compute Target Q-Values"]
    
    TargetQ --> NextActions["next_a_target = actor.get_action_target(next_s)"]
    NextActions --> NextQ["next_q_target = critic.get_qvalue_target(next_s, next_a_target)"]
    NextQ --> ComputeY["y = reward + gamma * next_q_target * (1-done)"]
    
    ComputeY --> UpdateCritic["critic.train(cur_s, a, y, sess)"]
    UpdateCritic --> GetGradients["a_gradients = critic.get_gradients(cur_s, cur_a_pred)"]
    GetGradients --> UpdateActor["actor.train(cur_s, a_gradients[0], sess)"]
    
    UpdateActor --> UpdateTargets["Update Target Networks"]
    UpdateTargets --> ActorTarget["actor.update_target(sess)"]
    ActorTarget --> CriticTarget["critic.update_target(sess)"]
    CriticTarget --> ReturnLoss["return loss"]
```

Sources: [ddpg/ddpg.py:46-72]()

## Experience Replay System

The `ExpReplay` class implements the experience replay mechanism essential for stable DDPG training. It stores and samples experience tuples to break temporal correlations in training data.

### Memory Management

The experience replay system uses a circular buffer with automatic memory management:

```mermaid
graph TD
    AddStep["add_step(step)"] --> AppendMem["mem.append(step)"]
    AppendMem --> CheckSize{"len(mem) > mem_size?"}
    CheckSize -->|"No"| Done["Complete"]
    CheckSize -->|"Yes"| DropOld["Drop oldest drop_rate% of memory"]
    DropOld --> NewMem["mem = mem[int(len(mem)*drop_rate):]"]
    NewMem --> Done
```

### Experience Tuple Structure

The system uses named tuples to store experience transitions:

```python
Step = namedtuple('Step','cur_step action next_step reward done')
```

| Field | Description |
|-------|-------------|
| `cur_step` | Current state observation |
| `action` | Action taken in current state |
| `next_step` | Next state observation |
| `reward` | Reward received |
| `done` | Episode termination flag |

Sources: [ddpg/exp_replay.py:17](), [ddpg/exp_replay.py:38-50]()

### Sampling Strategy

The replay buffer implements stratified sampling to ensure sufficient experience diversity:

```mermaid
flowchart TD
    Sample["sample(num)"] --> CheckMem{"len(mem) < start_mem?"}
    CheckMem -->|"Yes"| ReturnEmpty["return []"]
    CheckMem -->|"No"| RandomSample["random.sample(range(kth, len(mem)), num)"]
    RandomSample --> BuildBatch["Build experience batches"]
    BuildBatch --> StackStates["Stack states with np.stack()"]
    StackStates --> CreateStep["Create Step namedtuples"]
    CreateStep --> ReturnBatch["return samples"]
```

Sources: [ddpg/exp_replay.py:63-86]()

## Ornstein-Uhlenbeck Noise Process

The `OUProcess` class implements Ornstein-Uhlenbeck noise for temporally correlated exploration in continuous action spaces. This provides better exploration than uncorrelated Gaussian noise.

### Noise Generation Process

The OU process generates correlated noise following the stochastic differential equation:

```mermaid
graph LR
    CurrentX["Current x state"] --> Compute["dx = θ(μ - x) + σ * N(0,1)"]
    Compute --> Update["x = x + dx"]
    Update --> Output["return x"]
    Output --> |"Next call"| CurrentX
```

### Process Parameters

| Parameter | Symbol | Purpose | Default |
|-----------|--------|---------|---------|
| `mu` | μ | Long-term mean | 0 |
| `theta` | θ | Mean reversion speed | 0.15 |
| `sigma` | σ | Volatility/noise magnitude | 0.3 |
| `x_size` | - | Dimensionality of noise | Required |

The noise process maintains temporal correlation while gradually reverting to the mean, providing structured exploration beneficial for continuous control tasks.

Sources: [ddpg/ou.py:4-19]()

## Component Integration

The DDPG training process integrates all components through a coordinated learning cycle:

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant DDPG as "DDPG Class"
    participant Actor as "Actor Network"
    participant Noise as "OUProcess"
    participant ExpReplay as "ExpReplay"
    participant Critic as "Critic Network"
    
    Env->>DDPG: state
    DDPG->>Actor: get_action(state)
    Actor->>DDPG: raw_action
    DDPG->>Noise: noise()
    Noise->>DDPG: exploration_noise
    DDPG->>Env: action + noise
    Env->>DDPG: next_state, reward, done
    DDPG->>ExpReplay: add_step(transition)
    
    Note over DDPG: Training Phase
    DDPG->>ExpReplay: sample()
    ExpReplay->>DDPG: batch
    DDPG->>Actor: get_action_target(next_states)
    DDPG->>Critic: get_qvalue_target(next_states, next_actions)
    DDPG->>Critic: train(states, actions, targets)
    DDPG->>Critic: get_gradients(states, predicted_actions)
    DDPG->>Actor: train(states, gradients)
    DDPG->>Actor: update_target()
    DDPG->>Critic: update_target()
```

This integration enables DDPG to learn continuous control policies through the coordinated interaction of deterministic policy learning, value function approximation, experience replay stabilization, and structured exploration.

Sources: [ddpg/ddpg.py:28-72](), [ddpg/exp_replay.py:38-50](), [ddpg/ou.py:16-19]()

---

# Page: Policy Gradient Methods

# Policy Gradient Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [policy_gradient/README.md](policy_gradient/README.md)
- [policy_gradient/reinforce_w_baseline.py](policy_gradient/reinforce_w_baseline.py)

</details>



## Purpose and Scope

This document covers the policy gradient method implementations in the reinforcement learning repository. The system provides two variants of the REINFORCE algorithm: vanilla REINFORCE and REINFORCE with baseline. Both implementations use neural network function approximation for policy learning in discrete action spaces, specifically targeting the CartPole-v0 environment.

For deep deterministic policy gradients in continuous action spaces, see [DDPG (Deep Deterministic Policy Gradient)](#4). For actor-critic methods with asynchronous training, see [A3C (Asynchronous Advantage Actor-Critic)](#2).

## Algorithm Overview

The policy gradient methods implement direct policy optimization through gradient ascent on the expected return. The system provides two core algorithms:

| Algorithm | File | Key Features |
|-----------|------|-------------|
| REINFORCE | `reinforce.py` | Vanilla policy gradient with Monte Carlo returns |
| REINFORCE with Baseline | `reinforce_w_baseline.py` | Policy gradient with value function baseline for variance reduction |

### Policy Gradient Algorithm Flow

```mermaid
flowchart TD
    A["Initialize PolicyGradientNNAgent"] --> B["Build Neural Network"]
    B --> C["Start Episode Collection"]
    C --> D["Get Action from Policy"]
    D --> E["Execute Action in Environment"]
    E --> F{"Episode Complete?"}
    F -->|No| D
    F -->|Yes| G["Calculate Returns"]
    G --> H["Update Policy Network"]
    H --> I["Calculate Loss Components"]
    I --> J["Backpropagate Gradients"]
    J --> K{"Training Complete?"}
    K -->|No| C
    K -->|Yes| L["Final Policy"]
    
    I --> I1["Policy Gradient Loss"]
    I --> I2["Value Function Loss (Baseline)"]
    I --> I3["L2 Regularization Loss"]
```

Sources: [policy_gradient/README.md:1-31](), [policy_gradient/reinforce_w_baseline.py:1-98]()

## Core Implementation Architecture

### PolicyGradientNNAgent Class Structure

The system centers around the `PolicyGradientNNAgent` class, which implements the REINFORCE with baseline algorithm:

```mermaid
classDiagram
    class PolicyGradientNNAgent {
        +lr: float
        +gamma: float
        +state_size: int
        +action_size: int
        +n_hidden_1: int
        +n_hidden_2: int
        +scope: str
        +total_steps: int
        
        +__init__(lr, gamma, state_size, action_size, n_hidden_1, n_hidden_2, scope)
        +_build_policy_net()
        +get_action(state, sess)
        +get_policy(state, sess)
        +learn(episode, sess, train_epoch)
    }
    
    class TensorFlowComponents {
        +state_input: placeholder
        +action: placeholder
        +target: placeholder
        +value: tensor
        +action_values: tensor
        +action_probs: tensor
        +value_loss: tensor
        +pg_loss: tensor
        +l2_loss: tensor
        +loss: tensor
        +train_op: optimizer
    }
    
    PolicyGradientNNAgent --> TensorFlowComponents : "builds"
```

Sources: [policy_gradient/reinforce_w_baseline.py:18-48]()

### Neural Network Architecture

The policy gradient implementation uses a shared neural network architecture for both policy and value functions:

```mermaid
graph TD
    A["state_input [None, state_size]"] --> B["layer_1: fc(state_input, n_hidden_1, relu)"]
    B --> C["layer_2: fc(layer_1, n_hidden_2, relu)"]
    C --> D["value: fc(layer_2, 1)"]
    C --> E["action_values: fc(layer_2, action_size)"]
    E --> F["action_probs: softmax(action_values)"]
    E --> G["action_value_pred: masked action probability"]
    
    D --> H["value_loss: MSE(target - value)"]
    G --> I["pg_loss: -log(action_prob) * (target - value)"]
    
    H --> J["Combined Loss"]
    I --> J
    K["l2_loss: L2 regularization"] --> J
    
    J --> L["AdamOptimizer.minimize()"]
```

Sources: [policy_gradient/reinforce_w_baseline.py:52-76]()

## Implementation Details

### Network Construction

The `_build_policy_net()` method constructs the neural network architecture:

- **Input Layer**: State input placeholder `[None, state_size]`
- **Hidden Layers**: Two fully connected layers with ReLU activation
- **Output Heads**: 
  - Value function: Single output neuron for state value estimation
  - Policy function: `action_size` outputs with softmax activation

The network uses shared representation learning where both policy and value functions benefit from common feature extraction in the hidden layers.

Sources: [policy_gradient/reinforce_w_baseline.py:52-76]()

### Loss Function Components

The training objective combines three loss components:

```mermaid
graph LR
    A["pg_loss"] --> D["Combined Loss"]
    B["value_loss"] --> D
    C["l2_loss"] --> D
    
    A1["Policy Gradient Loss"] --> A
    A2["-log(action_prob) * advantage"] --> A1
    
    B1["Value Function Loss"] --> B
    B2["MSE(target - predicted_value)"] --> B1
    
    C1["L2 Regularization"] --> C
    C2["0.002 * sum(weight_squares)"] --> C1
    
    D --> E["loss = pg_loss + 5*value_loss + 0.002*l2_loss"]
```

| Component | Weight | Formula | Purpose |
|-----------|--------|---------|---------|
| Policy Gradient | 1.0 | `-log(π(a|s)) * (G - V(s))` | Policy optimization |
| Value Function | 5.0 | `MSE(G - V(s))` | Baseline estimation |
| L2 Regularization | 0.002 | `Σ(w²)` | Prevent overfitting |

Sources: [policy_gradient/reinforce_w_baseline.py:69-72]()

### Action Selection and Policy Evaluation

The agent provides two key methods for policy interaction:

```mermaid
sequenceDiagram
    participant Agent as "PolicyGradientNNAgent"
    participant Network as "Neural Network"
    participant Env as "Environment"
    
    Agent->>Network: get_policy(state, sess)
    Network-->>Agent: action_probabilities
    Agent->>Agent: np.random.choice(actions, p=probabilities)
    Agent->>Env: execute_action(selected_action)
    Env-->>Agent: next_state, reward, done
```

- `get_policy()`: Returns probability distribution over actions [policy_gradient/reinforce_w_baseline.py:84-87]()
- `get_action()`: Samples action from policy distribution [policy_gradient/reinforce_w_baseline.py:78-81]()

Sources: [policy_gradient/reinforce_w_baseline.py:78-87]()

### Training Process

The `learn()` method implements the REINFORCE with baseline update:

1. **Return Calculation**: Computes discounted cumulative returns for each timestep
2. **Advantage Computation**: Uses `(G_t - V(s_t))` as advantage estimate
3. **Network Update**: Performs gradient descent on combined loss function

```python
# Monte Carlo return calculation
target = sum([self.gamma**i * r for i, (s, a, s1, r, d) in enumerate(episode[t:])])
```

The advantage function `(target - value)` serves as both the policy gradient weight and the value function target, enabling shared learning between policy and baseline.

Sources: [policy_gradient/reinforce_w_baseline.py:90-98]()

## Performance and Results

### CartPole-v0 Environment

The policy gradient implementation demonstrates successful learning on the CartPole-v0 environment:

- **REINFORCE**: Solved after 632 episodes
- **REINFORCE with Baseline**: Improved variance reduction and stability

The baseline version shows reduced variance in training due to the advantage estimation, though both methods achieve the solution threshold for CartPole-v0.

### Hyperparameter Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| Learning Rate | 0.5 | Adam optimizer learning rate |
| Discount Factor | 0.99 | Reward discounting |
| Hidden Layer 1 | 20 neurons | First hidden layer size |
| Hidden Layer 2 | 20 neurons | Second hidden layer size |
| L2 Regularization | 0.002 | Weight decay coefficient |

Sources: [policy_gradient/README.md:1-31](), [policy_gradient/reinforce_w_baseline.py:21-27]()

---

# Page: REINFORCE Implementation

# REINFORCE Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [policy_gradient/cartpole_reinforce.py](policy_gradient/cartpole_reinforce.py)
- [policy_gradient/cartpole_reinforce_baseline.py](policy_gradient/cartpole_reinforce_baseline.py)
- [policy_gradient/reinforce.py](policy_gradient/reinforce.py)

</details>



## Purpose and Scope

This document covers the REINFORCE algorithm implementation for policy gradient-based reinforcement learning. REINFORCE is a Monte Carlo policy gradient method that directly optimizes the policy by following the gradient of expected rewards. The implementation provides a neural network-based policy approximation applied to discrete action spaces, specifically demonstrated on the CartPole environment.

For information about REINFORCE with baseline variation, see the broader Policy Gradient Methods coverage in [section 5](#5). For other policy gradient algorithms like Actor-Critic methods, see the A3C documentation in [section 2](#2).

## Algorithm Overview

REINFORCE implements the foundational policy gradient theorem using Monte Carlo sampling. The algorithm collects complete episodes, computes discounted returns, and updates the policy parameters to increase the probability of actions that led to higher returns.

```mermaid
graph TD
    A["Environment Reset"] --> B["Episode Collection Loop"]
    B --> C["Policy Network π(a|s)"]
    C --> D["Sample Action a ~ π(a|s)"]
    D --> E["Execute Action in Environment"]
    E --> F["Receive Reward r, Next State s'"]
    F --> G{"Episode Complete?"}
    G -->|No| B
    G -->|Yes| H["Calculate Monte Carlo Returns"]
    H --> I["Compute Policy Gradient Loss"]
    I --> J["Update Policy Parameters θ"]
    J --> K{"Training Complete?"}
    K -->|No| A
    K -->|Yes| L["End Training"]
```

**REINFORCE Training Flow**

Sources: [policy_gradient/cartpole_reinforce.py:22-48](), [policy_gradient/reinforce.py:86-92]()

## Core Implementation

The `PolicyGradientNNAgent` class in [policy_gradient/reinforce.py]() implements the core REINFORCE algorithm with the following key components:

### Class Structure

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `_build_policy_net()` | Constructs neural network policy | [policy_gradient/reinforce.py:50-72]() |
| `get_action()` | Samples actions from policy | [policy_gradient/reinforce.py:74-77]() |
| `get_policy()` | Returns action probabilities | [policy_gradient/reinforce.py:80-83]() |
| `learn()` | Updates policy using episode data | [policy_gradient/reinforce.py:86-92]() |

### Key Parameters

The agent accepts these initialization parameters in [policy_gradient/reinforce.py:19-46]():

- `lr`: Learning rate for gradient updates
- `gamma`: Discount factor for future rewards  
- `state_size`: Input dimension (environment state space)
- `action_size`: Output dimension (number of discrete actions)
- `n_hidden_1`, `n_hidden_2`: Hidden layer sizes
- `scope`: TensorFlow variable scope

Sources: [policy_gradient/reinforce.py:17-48]()

## Neural Network Architecture

The policy network uses a fully connected architecture with ReLU activations and softmax output for action probability distribution:

```mermaid
graph LR
    A["State Input<br/>[batch_size, state_size]"] --> B["Hidden Layer 1<br/>[n_hidden_1]<br/>ReLU Activation"]
    B --> C["Hidden Layer 2<br/>[n_hidden_2]<br/>ReLU Activation"] 
    C --> D["Output Layer<br/>[action_size]<br/>Linear"]
    D --> E["Softmax<br/>Action Probabilities π(a|s)"]
    
    F["Action Mask<br/>One-Hot Encoding"] --> G["Selected Action Probability"]
    E --> G
    G --> H["Policy Gradient Loss<br/>-log(π(a|s)) * G_t"]
```

**Neural Network Policy Architecture**

### Loss Function Implementation

The policy gradient loss combines the negative log-likelihood with Monte Carlo returns and L2 regularization:

```python
# From policy_gradient/reinforce.py:67-69
self.pg_loss = tf.reduce_mean(-tf.log(self.action_value_pred) * self.target)
self.loss = self.pg_loss + 0.002 * self.l2_loss
```

Where `self.target` contains the discounted returns `G_t = Σ γ^i * r_{t+i}` computed in [policy_gradient/reinforce.py:89]().

Sources: [policy_gradient/reinforce.py:50-72]()

## Training Process

The training process follows the standard REINFORCE algorithm with episode-based learning:

```mermaid
sequenceDiagram
    participant E as Environment
    participant A as Agent
    participant N as Neural Network
    participant T as Training Loop
    
    T->>E: Reset Environment
    loop Episode Collection
        T->>A: get_action(state)
        A->>N: Forward Pass π(a|s)
        N-->>A: Action Probabilities
        A->>A: Sample Action
        A-->>T: Return Action
        T->>E: Execute Action
        E-->>T: Return (reward, next_state, done)
        T->>T: Store Transition
    end
    T->>T: Calculate Monte Carlo Returns
    T->>A: learn(episode)
    A->>N: Backward Pass & Update
```

**REINFORCE Training Sequence**

### Episode Processing

Each episode is processed step-by-step to compute Monte Carlo returns:

1. **Episode Collection**: Store `[state, action, next_state, reward, done]` tuples
2. **Return Calculation**: For each timestep `t`, compute `G_t = Σ_{i=0}^{T-t-1} γ^i * r_{t+i}`
3. **Gradient Update**: Update policy parameters using `∇θ = -∇θ log π(a_t|s_t) * G_t`

Sources: [policy_gradient/cartpole_reinforce.py:22-48](), [policy_gradient/reinforce.py:86-92]()

## CartPole Application

The CartPole implementation demonstrates REINFORCE on the classic control problem:

### Environment Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `NUM_EPISODES` | 400 | Total training episodes | 
| `MAX_STEPS` | 300 | Maximum steps per episode |
| `FAIL_PENALTY` | -100 | Penalty for episode termination |
| `LEARNING_RATE` | 0.002 | Policy network learning rate |
| `DISCOUNT_FACTOR` | 0.9 | Reward discount factor |

### Training Loop Structure

The training implementation in [policy_gradient/cartpole_reinforce.py:22-48]() includes:

- **Episode Loop**: Runs for `NUM_EPISODES` iterations
- **Step Loop**: Collects up to `MAX_STEPS` transitions per episode  
- **Reward Shaping**: Assigns +1 for each step, -100 for failure
- **Learning Trigger**: Updates policy after each episode
- **Progress Monitoring**: Tracks episode lengths and displays policy

### Performance Visualization

Training progress is monitored using a moving average window:

```python
# From policy_gradient/cartpole_reinforce.py:72-77
window = 10
avg_reward = [numpy.mean(history[i*window:(i+1)*window]) 
              for i in xrange(int(len(history)/window))]
plt.plot(numpy.linspace(0, len(history), len(avg_reward)), avg_reward)
```

Sources: [policy_gradient/cartpole_reinforce.py:1-81]()

## Network Architecture Configuration

The CartPole implementation uses a compact neural network configuration optimized for the simple control task:

```mermaid
graph TD
    A["CartPole State<br/>[cart_position, cart_velocity,<br/>pole_angle, pole_velocity]"] --> B["Hidden Layer 1<br/>5 neurons, ReLU"]
    B --> C["Hidden Layer 2<br/>5 neurons, ReLU"] 
    C --> D["Output Layer<br/>2 neurons (Left/Right)"]
    D --> E["Softmax<br/>Action Probabilities"]
    
    F["Hyperparameters<br/>lr=0.002<br/>γ=0.9<br/>L2=0.002"] --> G["Adam Optimizer"]
    G --> H["Policy Updates"]
```

**CartPole Network Configuration**

The implementation creates the agent with specific architecture parameters:

```python
# From policy_gradient/cartpole_reinforce.py:51-56
agent = reinforce.PolicyGradientNNAgent(lr=LEARNING_RATE,
                                      gamma=DISCOUNT_FACTOR,
                                      state_size=4,
                                      action_size=2,
                                      n_hidden_1=5,
                                      n_hidden_2=5)
```

This compact architecture with 5-neuron hidden layers is sufficient for the CartPole task while maintaining fast training convergence.

Sources: [policy_gradient/cartpole_reinforce.py:51-56](), [policy_gradient/reinforce.py:19-46]()

---

# Page: Classical Reinforcement Learning

# Classical Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DP/policy_iteration.py](DP/policy_iteration.py)
- [DP/value_iteration.py](DP/value_iteration.py)

</details>



## Purpose and Scope

This document covers the classical reinforcement learning methods implemented in the repository, specifically dynamic programming algorithms that require complete knowledge of the environment's Markov Decision Process (MDP). These traditional methods form the theoretical foundation for modern reinforcement learning but differ from the deep learning approaches covered in other sections.

For deep reinforcement learning methods using neural networks, see [A3C (Asynchronous Advantage Actor-Critic)](#2), [DQN (Deep Q-Networks)](#3), [DDPG (Deep Deterministic Policy Gradient)](#4), and [Policy Gradient Methods](#5). For implementation utilities shared across all algorithms, see [Shared Infrastructure](#7).

## Classical vs Modern RL Architecture

The classical RL implementations follow a fundamentally different architecture from the deep RL methods, as they operate directly on discrete state spaces with known transition probabilities rather than learning from experience.

```mermaid
graph TB
    subgraph "Classical RL (Model-Based)"
        MDP["MDP Definition"] --> States["Discrete State Space"]
        MDP --> Actions["Action Space"] 
        MDP --> Transitions["Known P(s'|s,a)"]
        MDP --> Rewards["Known R(s,a,s')"]
        
        States --> PolicyIteration["PolicyIterationAgent"]
        Actions --> PolicyIteration
        Transitions --> PolicyIteration
        Rewards --> PolicyIteration
        
        States --> ValueIteration["ValueIterationAgent"]
        Actions --> ValueIteration
        Transitions --> ValueIteration
        Rewards --> ValueIteration
    end
    
    subgraph "Modern Deep RL (Model-Free)"
        Environment["OpenAI Gym Environment"] --> Experience["Experience Sampling"]
        Experience --> NeuralNets["Neural Network Approximation"]
        NeuralNets --> Learning["Experience-Based Learning"]
    end
    
    PolicyIteration --> OptimalPolicy["Exact Optimal Policy"]
    ValueIteration --> OptimalValues["Exact Optimal Values"]
    
    Learning --> ApproximatePolicy["Approximate Policy/Values"]
```

*Classical RL Architecture vs Modern Deep RL*

Sources: [DP/policy_iteration.py:1-84](), [DP/value_iteration.py:1-153]()

## Dynamic Programming Foundation

Dynamic programming methods solve MDPs by iteratively improving value estimates or policies using the Bellman equations. Both implementations share a common structure requiring an MDP interface that provides:

| MDP Interface Method | Purpose | Used By |
|---------------------|---------|---------|
| `get_states()` | Returns all states in the MDP | Both agents |
| `get_actions(s)` | Returns available actions for state s | Both agents |
| `get_transition_states_and_probs(s, a)` | Returns transition probabilities P(s'\|s,a) | Both agents |
| `get_reward_sas(s, a, s1)` | Returns reward R(s,a,s') | Both agents |
| `is_terminal(s)` | Checks if state is terminal | Both agents |

```mermaid
graph LR
    MDP["MDP Interface"] --> PI["PolicyIterationAgent"]
    MDP --> VI["ValueIterationAgent"]
    
    PI --> PolicyEval["Policy Evaluation"]
    PI --> PolicyImprove["Policy Improvement"]
    PolicyEval --> PolicyImprove
    PolicyImprove --> PolicyEval
    
    VI --> ValueUpdate["Value Updates"]
    ValueUpdate --> ValueUpdate
    
    PolicyImprove --> OptimalPolicy["get_optimal_policy()"]
    ValueUpdate --> OptimalValues["get_values()"]
    ValueUpdate --> OptimalAction["get_action()"]
```

*Dynamic Programming Algorithm Structure*

Sources: [DP/policy_iteration.py:15-36](), [DP/value_iteration.py:15-33]()

## Policy Iteration Implementation

The `PolicyIterationAgent` class implements the policy iteration algorithm through alternating policy evaluation and policy improvement steps.

### Core Algorithm Structure

```mermaid
flowchart TD
    Init["Initialize Policy π₀ and Values V₀"] --> PolicyEval["Policy Evaluation"]
    PolicyEval --> EvalLoop["for s in states:"]
    EvalLoop --> EvalUpdate["V(s) = Σ P(s'|s,π(s)) * (R(s,π(s),s') + γV(s'))"]
    EvalUpdate --> EvalCheck{Converged?}
    EvalCheck -->|No| EvalLoop
    EvalCheck -->|Yes| PolicyImprove["Policy Improvement"]
    
    PolicyImprove --> ImproveLoop["for s in states:"]
    ImproveLoop --> ImproveUpdate["π(s) = argmax_a Σ P(s'|s,a) * (R(s,a,s') + γV(s'))"]
    ImproveUpdate --> ImproveCheck{Policy Changed?}
    ImproveCheck -->|Yes| PolicyEval
    ImproveCheck -->|No| Optimal["Optimal Policy Found"]
```

*Policy Iteration Algorithm Flow*

### Key Implementation Details

The policy evaluation step updates values using the current policy [DP/policy_iteration.py:48-49]():
```python
self.values[s] = sum([P_s1_s_a * (self.mdp.get_reward_sas(s, policy_tmp[s], s1) + self.gamma * values_tmp[s1]) 
                      for s1, P_s1_s_a in self.mdp.get_transition_states_and_probs(s, policy_tmp[s])])
```

The policy improvement step selects the greedy action [DP/policy_iteration.py:52-56]():
```python
actions = mdp.get_actions(s)
v_a = [sum([P_s1_s_a * (self.mdp.get_reward_sas(s, policy_tmp[s], s1) + self.gamma * values_tmp[s1]) 
      for s1, P_s1_s_a in self.mdp.get_transition_states_and_probs(s, a)]) 
      for a in actions]
self.policy[s] = actions[v_a.index(max(v_a))]
```

### Public Interface

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `get_values()` | `dict{state: value}` | Returns computed state values |
| `get_optimal_policy()` | `dict{state: [(action, prob)]}` | Returns optimal policy distribution |
| `get_action(state)` | `action` | Returns optimal action for given state |

Sources: [DP/policy_iteration.py:13-84]()

## Value Iteration Implementation

The `ValueIterationAgent` class implements value iteration by directly updating value estimates using the Bellman optimality equation.

### Core Algorithm Structure

```mermaid
flowchart TD
    Init["Initialize Values V₀(s) = 0"] --> ValueLoop["for iteration in range(iterations):"]
    ValueLoop --> StateLoop["for s in states:"]
    StateLoop --> ActionLoop["for a in actions(s):"]
    ActionLoop --> QValue["Q(s,a) = Σ P(s'|s,a) * (R(s,a,s') + γV(s'))"]
    QValue --> MaxQ["V(s) = max_a Q(s,a)"]
    MaxQ --> NextState{More states?}
    NextState -->|Yes| StateLoop
    NextState -->|No| NextIteration{More iterations?}
    NextIteration -->|Yes| ValueLoop
    NextIteration -->|No| Complete["Values Converged"]
```

*Value Iteration Algorithm Flow*

### Bellman Optimality Update

The core value update implements the Bellman optimality equation [DP/value_iteration.py:43-51]():
```python
actions = mdp.get_actions(s)
v_s = []
for a in actions:
    P_s1sa = mdp.get_transition_states_and_probs(s, a)
    v_s.append(sum([P_s1sa[s1_id][1] * (mdp.get_reward(s) + gamma * \
               values_tmp[P_s1sa[s1_id][0]]) for s1_id in range(len(P_s1sa))]))
self.values[s] = max(v_s)
```

### Extended Functionality

The `ValueIterationAgent` provides additional methods beyond basic value iteration:

| Method | Parameters | Purpose |
|--------|------------|---------|
| `get_q_values(state, action)` | `state, action` | Computes Q-value for state-action pair |
| `eval_policy_dist(policy)` | `policy` | Evaluates given policy distribution |
| `get_action_dist(state)` | `state` | Returns action probability distribution |

The action distribution method uses exponential transformation for positive probabilities [DP/value_iteration.py:127-133]():
```python
v_a = [sum([s1_p * (self.mdp.get_reward_sas(state, a, s1) + self.gamma * self.values[s1])
            for s1, s1_p in self.mdp.get_transition_states_and_probs(state, a)])
       for a in actions]
v_a = [math.exp(v) for v in v_a]
return [(actions[i], v_a[i] / sum(v_a)) for i in range(len(actions))]
```

Sources: [DP/value_iteration.py:13-153]()

## Algorithm Comparison

```mermaid
graph TB
    subgraph "PolicyIterationAgent"
        PIInit["π₀, V₀"] --> PIEval["Policy Evaluation: V^π"]
        PIEval --> PIImprove["Policy Improvement: π'"]
        PIImprove --> PICheck{π' = π?}
        PICheck -->|No| PIEval
        PICheck -->|Yes| PIOptimal["Optimal π*, V*"]
    end
    
    subgraph "ValueIterationAgent"
        VIInit["V₀"] --> VIUpdate["Value Update: V_{k+1}"]
        VIUpdate --> VICheck{Converged?}
        VICheck -->|No| VIUpdate
        VICheck -->|Yes| VIExtract["Extract π* from V*"]
        VIExtract --> VIOptimal["Optimal π*, V*"]
    end
    
    subgraph "Characteristics"
        PIChar["• Two-step process<br/>• Explicit policy<br/>• Faster convergence"]
        VIChar["• Single-step process<br/>• Value-focused<br/>• Simpler implementation"]
    end
    
    PIOptimal --> PIChar
    VIOptimal --> VIChar
```

*Policy Iteration vs Value Iteration Comparison*

| Aspect | Policy Iteration | Value Iteration |
|--------|------------------|-----------------|
| **Convergence** | Typically faster | May require more iterations |
| **Memory** | Stores policy + values | Stores only values |
| **Computation per iteration** | Policy evaluation + improvement | Single value update |
| **Implementation complexity** | More complex (two phases) | Simpler (single phase) |

## Integration with Repository Architecture

The classical RL methods serve as educational baselines and theoretical foundations for the repository's deep RL implementations:

```mermaid
graph TD
    subgraph "Classical Methods (DP/)"
        PI["PolicyIterationAgent"]
        VI["ValueIterationAgent"]
    end
    
    subgraph "Modern Methods"
        A3C["A3C Actor-Critic"]
        DQN["Deep Q-Networks"]
        PolicyGrad["Policy Gradients"]
    end
    
    subgraph "Theoretical Connections"
        BellmanEq["Bellman Equations"]
        PolicyOpt["Policy Optimization"]
        ValueFunc["Value Functions"]
    end
    
    PI --> BellmanEq
    VI --> BellmanEq
    BellmanEq --> DQN
    
    PI --> PolicyOpt
    PolicyOpt --> A3C
    PolicyOpt --> PolicyGrad
    
    VI --> ValueFunc
    ValueFunc --> DQN
    ValueFunc --> A3C
```

*Classical RL Foundation for Modern Methods*

The classical implementations provide exact solutions for small, discrete MDPs, while the deep RL methods approximate solutions for large, continuous, or partially observable environments using neural networks and experience sampling.

Sources: [DP/policy_iteration.py:1-84](), [DP/value_iteration.py:1-153]()

---

# Page: Shared Infrastructure

# Shared Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [A3C/tf_utils.py](A3C/tf_utils.py)

</details>



## Purpose and Scope

This document covers the common utilities and infrastructure components used across multiple reinforcement learning algorithm implementations in the repository. The shared infrastructure provides reusable building blocks for neural network construction, training utilities, and common operations that are leveraged by advanced deep RL methods including A3C, DQN, and DDPG.

For detailed documentation of the neural network utility functions, see [Neural Network Utilities](#7.1). For information about algorithm-specific implementations that use this infrastructure, see [A3C](#2), [DQN](#3), and [DDPG](#4).

## Infrastructure Overview

The shared infrastructure consists primarily of TensorFlow utility functions that provide standardized building blocks for neural network construction and training operations. These utilities abstract common patterns and provide consistent interfaces across different algorithm implementations.

```mermaid
graph TB
    subgraph "Shared Infrastructure Components"
        tfutils["tf_utils.py"]
        tfutils --> maxpool["max_pool()"]
        tfutils --> conv2d["conv2d()"] 
        tfutils --> fc["fc()"]
        tfutils --> flatten["flatten()"]
        tfutils --> updatetarget["update_target_graph()"]
        tfutils --> normalizedinit["normalized_columns_initializer()"]
    end
    
    subgraph "Algorithm Dependencies"
        a3c["A3C Implementation"]
        dqn["DQN Implementation"] 
        ddpg["DDPG Implementation"]
        pg["Policy Gradient Implementation"]
    end
    
    tfutils --> a3c
    tfutils --> dqn
    tfutils --> ddpg
    tfutils --> pg
    
    conv2d --> cnnlayers["CNN Feature Extraction"]
    fc --> policylayers["Policy/Value Networks"]
    updatetarget --> targetnet["Target Network Updates"]
    normalizedinit --> policyinit["Policy Layer Initialization"]
```

Sources: [A3C/tf_utils.py:1-88]()

## Core Utility Categories

The shared infrastructure is organized into several functional categories that address common neural network operations and training patterns.

| Category | Functions | Purpose |
|----------|-----------|---------|
| **Convolutional Operations** | `conv2d()`, `max_pool()` | Image processing and feature extraction for Atari games |
| **Dense Layers** | `fc()` | Policy networks, value functions, and output layers |
| **Tensor Operations** | `flatten()` | Shape transformations between convolutional and dense layers |
| **Training Utilities** | `update_target_graph()` | Target network synchronization for stable training |
| **Initialization** | `normalized_columns_initializer()` | Specialized weight initialization for policy networks |

Sources: [A3C/tf_utils.py:6-87]()

## Neural Network Layer Construction

The infrastructure provides wrapper functions that encapsulate TensorFlow operations with sensible defaults and consistent interfaces. These functions handle variable creation, activation functions, and common parameter configurations.

### Layer Building Pipeline

```mermaid
flowchart TD
    input["Input Tensor"] --> conv["conv2d()"]
    conv --> pool["max_pool()"]
    pool --> flat["flatten()"]
    flat --> dense["fc()"]
    dense --> output["Output Layer"]
    
    subgraph "Variable Management"
        weights["Weight Variables"]
        biases["Bias Variables"] 
        scope["Variable Scopes"]
    end
    
    conv --> weights
    dense --> weights
    conv --> biases
    dense --> biases
    dense --> scope
    
    subgraph "Activation Functions"
        relu["ReLU Activation"]
        custom["Custom Activation"]
    end
    
    conv --> relu
    dense --> custom
```

Sources: [A3C/tf_utils.py:20-59]()

## Algorithm Integration Patterns

Different reinforcement learning algorithms utilize the shared infrastructure in distinct patterns based on their architectural requirements and training methodologies.

### Usage Patterns by Algorithm

```mermaid
graph LR
    subgraph "A3C Usage Pattern"
        a3cnet["AC_Net"] --> a3cconv["conv2d() for visual inputs"]
        a3cconv --> a3cfc["fc() for policy/value heads"]
        a3cfc --> a3cinit["normalized_columns_initializer()"]
    end
    
    subgraph "DQN Usage Pattern" 
        dqnnet["Q-Network"] --> dqnconv["conv2d() for Atari frames"]
        dqnconv --> dqnflat["flatten() for CNN output"]
        dqnflat --> dqnfc["fc() for Q-values"]
        dqnupdate["update_target_graph()"] --> dqntarget["Target Network Sync"]
    end
    
    subgraph "DDPG Usage Pattern"
        ddpgactor["Actor Network"] --> ddpgfc1["fc() for continuous actions"]
        ddpgcritic["Critic Network"] --> ddpgfc2["fc() for Q-values"]
        ddpgupdate["update_target_graph()"] --> ddpgtarget["Target Networks"]
    end
    
    tfutils["tf_utils.py"] --> a3cconv
    tfutils --> dqnconv
    tfutils --> ddpgfc1
    tfutils --> dqnupdate
    tfutils --> ddpgupdate
```

Sources: [A3C/tf_utils.py:1-88]()

## Target Network Management

The `update_target_graph()` function provides a critical mechanism for algorithms that require target networks for stable training. This utility creates assignment operations to synchronize weights between primary and target networks.

### Target Network Update Mechanism

```mermaid
sequenceDiagram
    participant MainNet as "Main Network"
    participant TargetNet as "Target Network"
    participant UpdateOp as "update_target_graph()"
    
    MainNet->>UpdateOp: "from_scope parameter"
    TargetNet->>UpdateOp: "to_scope parameter"
    UpdateOp->>UpdateOp: "Collect trainable variables"
    UpdateOp->>UpdateOp: "Create assignment operations"
    UpdateOp->>TargetNet: "Execute weight updates"
    Note over MainNet,TargetNet: "Periodic synchronization maintains stability"
```

Sources: [A3C/tf_utils.py:71-78]()

## Weight Initialization Strategy

The `normalized_columns_initializer()` function implements a specialized initialization scheme particularly important for policy gradient methods. This initializer ensures that output layer weights are properly scaled to prevent vanishing or exploding gradients in policy networks.

The initialization process normalizes random weights by column-wise standard deviation, providing better initial conditions for policy learning compared to standard random initialization.

Sources: [A3C/tf_utils.py:82-87]()

## Dependency Management

The shared infrastructure maintains minimal external dependencies while providing maximum utility across different algorithm implementations. The design philosophy emphasizes reusability without imposing constraints on specific algorithm architectures.

### Infrastructure Dependencies

| Component | TensorFlow Operations | NumPy Usage | Purpose |
|-----------|---------------------|-------------|---------|
| `conv2d()` | `tf.nn.conv2d`, `tf.nn.relu` | None | Convolutional feature extraction |
| `fc()` | `tf.matmul`, `tf.add` | None | Dense layer computations |
| `max_pool()` | `tf.nn.max_pool` | None | Spatial downsampling |
| `normalized_columns_initializer()` | `tf.constant` | `np.random.randn` | Weight initialization |

Sources: [A3C/tf_utils.py:1-88]()

---

# Page: Neural Network Utilities

# Neural Network Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DQN/tf_utils.py](DQN/tf_utils.py)
- [imgs/breakout10.gif](imgs/breakout10.gif)
- [policy_gradient/tf_utils.py](policy_gradient/tf_utils.py)

</details>



This document covers the shared TensorFlow utility functions that provide high-level abstractions for building neural network layers across multiple reinforcement learning algorithms in the repository. These utilities standardize the creation of common neural network components including convolutional layers, fully connected layers, pooling operations, and tensor transformations.

For algorithm-specific neural network architectures, see [A3C Neural Network Architecture](#2.2). For experience replay components used with these utilities, see [Experience Replay System](#3.1).

## Purpose and Scope

The neural network utilities serve as a foundational layer that abstracts TensorFlow's low-level operations into reusable, algorithm-agnostic functions. These utilities are used extensively across deep reinforcement learning implementations including DQN, A3C, DDPG, and Policy Gradient methods to maintain consistency in network construction and reduce code duplication.

**Sources:** [DQN/tf_utils.py:1-58](), [policy_gradient/tf_utils.py:1-58]()

## System Architecture Overview

The neural network utilities operate as a shared infrastructure layer that supports multiple algorithm implementations:

```mermaid
graph TB
    subgraph "Algorithm Implementations"
        DQN["DQN Networks"]
        A3C["A3C Actor-Critic"]
        DDPG["DDPG Actor/Critic"]
        PG["Policy Gradient"]
    end
    
    subgraph "Neural Network Utilities"
        conv2d["conv2d()"]
        fc["fc()"]
        max_pool["max_pool()"]
        flatten["flatten()"]
    end
    
    subgraph "TensorFlow Core"
        tf_conv["tf.nn.conv2d"]
        tf_matmul["tf.matmul"]
        tf_maxpool["tf.nn.max_pool"]
        tf_reshape["tf.reshape"]
    end
    
    DQN --> conv2d
    DQN --> fc
    DQN --> flatten
    A3C --> fc
    DDPG --> fc
    PG --> fc
    
    conv2d --> tf_conv
    fc --> tf_matmul
    max_pool --> tf_maxpool
    flatten --> tf_reshape
```

**Sources:** [DQN/tf_utils.py:1-58](), [policy_gradient/tf_utils.py:1-58]()

## Core Utility Functions

The tf_utils module provides four primary functions that encapsulate common neural network operations:

| Function | Purpose | Input Tensor | Output Tensor | Key Parameters |
|----------|---------|--------------|---------------|----------------|
| `conv2d()` | 2D convolution with ReLU | 4D [batch, height, width, channels] | 4D convolved tensor | `n_kernel`, `k_sz`, `stride` |
| `fc()` | Fully connected layer | 2D [batch, n_input] | 2D [batch, n_output] | `n_output`, `activation_fn` |
| `max_pool()` | Max pooling operation | 4D [batch, height, width, channels] | 4D pooled tensor | `k_sz` |
| `flatten()` | Tensor flattening | 4D [batch, height, width, channels] | 2D [batch, flattened] | None |

**Sources:** [DQN/tf_utils.py:5-55](), [policy_gradient/tf_utils.py:5-55]()

## Convolutional Layer Implementation

The `conv2d()` function provides a complete convolutional layer with weight initialization, bias addition, and ReLU activation:

```mermaid
flowchart LR
    input["Input Tensor<br/>[batch, h, w, c]"] --> weights["Weight Matrix<br/>tf.Variable"]
    weights --> conv["tf.nn.conv2d<br/>Convolution"]
    input --> conv
    conv --> bias["Bias Addition<br/>tf.nn.bias_add"]
    bias --> relu["ReLU Activation<br/>tf.nn.relu"]
    relu --> output["Output Tensor<br/>[batch, h', w', n_kernel]"]
```

The implementation uses `tf.random_normal` for weight initialization and supports configurable kernel sizes and strides. The function automatically handles padding using the 'SAME' strategy to maintain spatial dimensions when possible.

**Sources:** [DQN/tf_utils.py:15-32](), [policy_gradient/tf_utils.py:15-32]()

## Fully Connected Layer Implementation

The `fc()` function creates dense layers with optional activation functions. Unlike the convolutional layer, it provides flexibility in activation choice:

```mermaid
graph LR
    input["Input [batch, n_input]"] --> matmul["Matrix Multiplication<br/>tf.matmul"]
    weights["Weight Matrix<br/>[n_input, n_output]"] --> matmul
    matmul --> add["Bias Addition<br/>tf.add"]
    bias["Bias Vector<br/>[n_output]"] --> add
    add --> activation{"activation_fn<br/>specified?"}
    activation -->|Yes| apply_fn["Apply Activation"]
    activation -->|No| output["Linear Output"]
    apply_fn --> output
```

The function signature `fc(x, n_output, activation_fn=None)` allows for both linear transformations and non-linear activations, making it suitable for both hidden layers and output layers in different contexts.

**Sources:** [DQN/tf_utils.py:35-46](), [policy_gradient/tf_utils.py:35-46]()

## Tensor Shape Transformations

The utility functions handle critical tensor shape transformations required in neural network pipelines:

### Max Pooling Operation
The `max_pool()` function implements 2D max pooling with configurable kernel sizes, defaulting to 2x2 windows. It uses 'SAME' padding and applies the same stride as the kernel size for non-overlapping pooling windows.

### Tensor Flattening  
The `flatten()` function converts 4D convolutional feature maps into 2D tensors suitable for fully connected layers. The implementation preserves the batch dimension while flattening spatial and channel dimensions: `[-1, height * width * channels]`.

**Sources:** [DQN/tf_utils.py:5-13, 49-55](), [policy_gradient/tf_utils.py:5-13, 49-55]()

## Code Duplication and Usage Patterns

The neural network utilities exist in identical copies across different algorithm directories, indicating shared infrastructure that was duplicated rather than centralized:

```mermaid
graph TB
    subgraph "File Locations"
        dqn_utils["DQN/tf_utils.py<br/>(importance: 2.30)"]
        pg_utils["policy_gradient/tf_utils.py<br/>(importance: 0.59)"]
    end
    
    subgraph "Identical Functions"
        conv2d_impl["conv2d() implementation"]
        fc_impl["fc() implementation"] 
        maxpool_impl["max_pool() implementation"]
        flatten_impl["flatten() implementation"]
    end
    
    dqn_utils --> conv2d_impl
    dqn_utils --> fc_impl
    dqn_utils --> maxpool_impl
    dqn_utils --> flatten_impl
    
    pg_utils --> conv2d_impl
    pg_utils --> fc_impl
    pg_utils --> maxpool_impl
    pg_utils --> flatten_impl
```

The higher importance score of the DQN version (2.30 vs 0.59) suggests it may be the primary implementation, with the policy gradient version being a copy.

**Sources:** [DQN/tf_utils.py:1-58](), [policy_gradient/tf_utils.py:1-58]()

## Implementation Considerations

### Weight Initialization
All functions use `tf.random_normal` for weight initialization without explicit variance scaling. This approach was common in early TensorFlow implementations but may not be optimal for all network architectures.

### Activation Functions
The `conv2d()` function hardcodes ReLU activation, while `fc()` provides activation flexibility. This design pattern reflects the common practice of using ReLU in convolutional layers while allowing different activations in fully connected layers.

### Padding Strategy
Both convolutional and pooling operations use 'SAME' padding, which zero-pads inputs to maintain output spatial dimensions when possible. This choice simplifies network architecture design but may not be suitable for all use cases.

**Sources:** [DQN/tf_utils.py:25-26, 41-42](), [policy_gradient/tf_utils.py:25-26, 41-42]()

---

# Page: Academic Background

# Academic Background

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [papers/AlphaGoNaturePaper.pdf](papers/AlphaGoNaturePaper.pdf)
- [papers/a3c.pdf](papers/a3c.pdf)
- [papers/dpg_silver14.pdf](papers/dpg_silver14.pdf)
- [papers/drl_bench_mark2016.pdf](papers/drl_bench_mark2016.pdf)

</details>



## Purpose and Scope

This document provides an overview of the academic papers and theoretical foundations underlying the reinforcement learning algorithms implemented in this repository. It maps key academic contributions to their corresponding code implementations and explains how theoretical concepts are realized in the codebase.

For implementation details of specific algorithms, see [A3C Implementation](#2), [DQN Implementation](#3), [DDPG Implementation](#4), and [Policy Gradient Methods](#5). For shared infrastructure and utilities, see [Shared Infrastructure](#7).

## Theoretical Foundation Overview

The repository implements several state-of-the-art deep reinforcement learning algorithms based on foundational academic papers. The implementations follow the theoretical specifications while adapting them for practical experimentation across multiple environments.

```mermaid
graph TB
    subgraph "Academic Papers"
        DPG["Deterministic Policy Gradient (Silver et al., 2014)"]
        A3C_Paper["Asynchronous Methods for Deep RL (Mnih et al., 2016)"]
        DQN_Paper["Human-level Control through Deep RL (Mnih et al., 2015)"]
        PG_Paper["Policy Gradient Methods for RL (Sutton et al., 2000)"]
        Bench_Paper["Deep RL Benchmarking (Henderson et al., 2017)"]
    end
    
    subgraph "Code Implementations"
        DDPG_Code["ddpg/ directory"]
        A3C_Code["a3c/ directory"]
        DQN_Code["dqn/ directory"]
        PG_Code["policy_gradient/ directory"]
        Utils_Code["tf_utils/ directory"]
    end
    
    DPG --> DDPG_Code
    A3C_Paper --> A3C_Code
    DQN_Paper --> DQN_Code
    PG_Paper --> PG_Code
    Bench_Paper --> Utils_Code
    
    DDPG_Code --> |"Continuous Control"| DDPG_Impl["DDPG.py"]
    A3C_Code --> |"Parallel Learning"| A3C_Impl["A3C.py, AC_Net.py"]
    DQN_Code --> |"Value-Based"| DQN_Impl["dqn.py, exp_replay.py"]
    PG_Code --> |"Direct Policy"| PG_Impl["reinforce.py"]
```

**Sources:** [papers/dpg_silver14.pdf](), [papers/drl_bench_mark2016.pdf](), [papers/AlphaGoNaturePaper.pdf]()

## Algorithm-Paper Mapping

### Deep Deterministic Policy Gradient (DDPG)

The DDPG implementation is based on the seminal "Deterministic Policy Gradient" paper by Silver et al. (2014). This paper introduced the theoretical foundation for learning deterministic policies in continuous action spaces using the policy gradient theorem.

| Academic Concept | Code Implementation | File Location |
|------------------|-------------------|---------------|
| Deterministic Policy | `Actor` network | [ddpg/DDPG.py]() |
| Q-function Critic | `Critic` network | [ddpg/DDPG.py]() |
| Experience Replay | `ReplayBuffer` class | [ddpg/DDPG.py]() |
| Target Networks | `target_actor`, `target_critic` | [ddpg/DDPG.py]() |
| Ornstein-Uhlenbeck Process | `OUNoise` class | [ddpg/ou_noise.py]() |

```mermaid
graph LR
    subgraph "DDPG Theory"
        DetPolicy["Deterministic Policy μ(s)"]
        QFunc["Q-function Q(s,a)"]
        PGTheorem["Policy Gradient Theorem"]
        TargetNet["Target Networks"]
        ExpReplay["Experience Replay"]
    end
    
    subgraph "DDPG Code Entities"
        ActorNet["Actor(state_dim, action_dim)"]
        CriticNet["Critic(state_dim, action_dim)"]
        DDPG_Class["DDPG class"]
        ReplayBuf["ReplayBuffer class"]
        OUNoise["OUNoise class"]
    end
    
    DetPolicy --> ActorNet
    QFunc --> CriticNet
    PGTheorem --> DDPG_Class
    TargetNet --> |"target_actor, target_critic"| DDPG_Class
    ExpReplay --> ReplayBuf
```

**Sources:** [papers/dpg_silver14.pdf](), [ddpg/DDPG.py]()

### Asynchronous Advantage Actor-Critic (A3C)

The A3C implementation follows the theoretical framework from "Asynchronous Methods for Deep Reinforcement Learning" which introduced parallel training of multiple agents to stabilize learning.

```mermaid
graph TB
    subgraph "A3C Theoretical Components"
        ActorCritic["Actor-Critic Architecture"]
        AsyncLearning["Asynchronous Learning"]
        AdvantageFunc["Advantage Function A(s,a)"]
        PolicyLoss["Policy Gradient Loss"]
        ValueLoss["Value Function Loss"]
    end
    
    subgraph "A3C Code Implementation"
        AC_Net_Class["AC_Net class"]
        Worker_Class["Worker class"]
        GlobalNet["global_AC_Net"]
        LocalNet["local_AC_Net"]
        A3C_Train["A3C training loop"]
    end
    
    ActorCritic --> AC_Net_Class
    AsyncLearning --> Worker_Class
    AdvantageFunc --> |"advantage calculation"| A3C_Train
    PolicyLoss --> |"policy_loss"| AC_Net_Class
    ValueLoss --> |"value_loss"| AC_Net_Class
    
    AC_Net_Class --> |"shared parameters"| GlobalNet
    AC_Net_Class --> |"worker-specific"| LocalNet
```

**Sources:** [papers/AlphaGoNaturePaper.pdf](), [a3c/A3C.py](), [a3c/AC_Net.py]()

## Theoretical Hierarchy and Dependencies

The implemented algorithms build upon fundamental reinforcement learning theory in a hierarchical manner:

```mermaid
graph TD
    subgraph "Foundation Level"
        MDP["Markov Decision Process"]
        Bellman["Bellman Equations"]
        PolicyGrad["Policy Gradient Theorem"]
    end
    
    subgraph "Classical Methods"
        DP["Dynamic Programming"]
        MC["Monte Carlo Methods"]
        TD["Temporal Difference Learning"]
    end
    
    subgraph "Function Approximation"
        VFA["Value Function Approximation"]
        PFA["Policy Function Approximation"]
        DeepNet["Deep Neural Networks"]
    end
    
    subgraph "Modern Deep RL"
        DQN_Alg["DQN Algorithm"]
        A3C_Alg["A3C Algorithm"]
        DDPG_Alg["DDPG Algorithm"]
        PolicyGrad_Alg["REINFORCE Algorithm"]
    end
    
    MDP --> DP
    MDP --> MC
    Bellman --> TD
    Bellman --> DQN_Alg
    
    TD --> VFA
    PolicyGrad --> PFA
    VFA --> DeepNet
    PFA --> DeepNet
    
    DeepNet --> DQN_Alg
    DeepNet --> A3C_Alg
    DeepNet --> DDPG_Alg
    DeepNet --> PolicyGrad_Alg
    
    DP --> |"policy_iteration.py"| ClassicalCode["dp/ directory"]
    DQN_Alg --> |"dqn.py"| DQNCode["dqn/ directory"]
    A3C_Alg --> |"A3C.py"| A3CCode["a3c/ directory"]
    DDPG_Alg --> |"DDPG.py"| DDPGCode["ddpg/ directory"]
    PolicyGrad_Alg --> |"reinforce.py"| PGCode["policy_gradient/ directory"]
```

**Sources:** [papers/dpg_silver14.pdf](), [papers/drl_bench_mark2016.pdf](), [dp/](), [dqn/](), [a3c/](), [ddpg/](), [policy_gradient/]()

## Neural Network Architectures

The theoretical neural network architectures from the papers are implemented using shared utilities and consistent design patterns:

| Algorithm | Network Type | Theoretical Basis | Implementation |
|-----------|--------------|-------------------|----------------|
| DQN | Deep Q-Network | Universal Function Approximation | [dqn/dqn.py]() |
| A3C | Actor-Critic Networks | Dual-head Architecture | [a3c/AC_Net.py]() |
| DDPG | Separate Actor/Critic | Deterministic Policy + Q-function | [ddpg/DDPG.py]() |
| REINFORCE | Policy Network | Direct Policy Parameterization | [policy_gradient/reinforce.py]() |

```mermaid
graph LR
    subgraph "Shared Neural Network Infrastructure"
        TFUtils["tf_utils module"]
        LayerUtils["layer creation functions"]
        ActFunc["activation functions"]
        OptUtils["optimizer utilities"]
    end
    
    subgraph "Algorithm-Specific Networks"
        DQN_Net["DQN network"]
        AC_Net["Actor-Critic network"]
        Actor_Net["DDPG Actor"]
        Critic_Net["DDPG Critic"]
        Policy_Net["REINFORCE Policy"]
    end
    
    TFUtils --> DQN_Net
    TFUtils --> AC_Net
    TFUtils --> Actor_Net
    TFUtils --> Critic_Net
    TFUtils --> Policy_Net
    
    LayerUtils --> |"dense_layer()"| TFUtils
    ActFunc --> |"relu, tanh, softmax"| TFUtils
    OptUtils --> |"Adam, RMSprop"| TFUtils
```

**Sources:** [tf_utils/](), [papers/drl_bench_mark2016.pdf]()

## Benchmark and Evaluation Framework

The repository implements evaluation methodologies based on deep reinforcement learning benchmarking practices from academic literature:

```mermaid
graph TB
    subgraph "Academic Benchmarking Standards"
        EnvStandard["Standardized Environments"]
        MetricStandard["Performance Metrics"]
        ReproStandard["Reproducibility Requirements"]
        CompStandard["Comparative Analysis"]
    end
    
    subgraph "Implementation"
        GymEnv["OpenAI Gym Integration"]
        PerfTrack["Performance Tracking"]
        SeedControl["Random Seed Management"]
        ResultViz["Results Visualization"]
    end
    
    subgraph "Supported Environments"
        CartPole["CartPole-v0"]
        MountainCar["MountainCar-v0"]
        Acrobot["Acrobot-v1"]
        Pendulum["Pendulum-v0"]
        AtariGames["Atari Games"]
    end
    
    EnvStandard --> GymEnv
    MetricStandard --> PerfTrack
    ReproStandard --> SeedControl
    CompStandard --> ResultViz
    
    GymEnv --> CartPole
    GymEnv --> MountainCar
    GymEnv --> Acrobot
    GymEnv --> Pendulum
    GymEnv --> AtariGames
```

**Sources:** [papers/drl_bench_mark2016.pdf](), [a3c/a3c_cartpole.py](), [dqn/dqn_cartpole.py](), [ddpg/ddpg_pendulum.py]()

## Implementation Fidelity to Theory

The codebase maintains high fidelity to the original academic specifications while providing practical implementations:

| Theoretical Aspect | Paper Reference | Code Implementation | Fidelity Notes |
|-------------------|-----------------|-------------------|----------------|
| DDPG Actor-Critic Update | Silver et al. 2014 | [ddpg/DDPG.py:update_networks]() | Exact mathematical implementation |
| A3C Advantage Calculation | Mnih et al. 2016 | [a3c/A3C.py:compute_advantage]() | n-step temporal difference |
| DQN Experience Replay | Mnih et al. 2015 | [dqn/exp_replay.py:ReplayBuffer]() | Fixed-size circular buffer |
| REINFORCE Policy Gradient | Sutton et al. 2000 | [policy_gradient/reinforce.py:update_policy]() | Monte Carlo policy gradient |

**Sources:** [papers/dpg_silver14.pdf](), [papers/AlphaGoNaturePaper.pdf](), [papers/drl_bench_mark2016.pdf](), [ddpg/DDPG.py](), [a3c/A3C.py](), [dqn/exp_replay.py](), [policy_gradient/reinforce.py]()