<!-- source: DeepWiki mcp.deepwiki.com · repo EvolutionGym/evogym · page 4 Optimization Algorithms · fetched 2026-12-07 -->

# Optimization Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/run_bo.py](examples/run_bo.py)
- [examples/run_cppn_neat.py](examples/run_cppn_neat.py)
- [examples/run_group_ppo.py](examples/run_group_ppo.py)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides an overview of the optimization algorithms available in Evolution Gym for co-designing soft robots. These algorithms enable the joint optimization of both robot morphology (physical structure) and control policies (behavior). For detailed implementation information about specific algorithms, see the child pages: [PPO for Controller Optimization](#4.1), [Genetic Algorithms for Co-Design](#4.2), [Bayesian Optimization for Co-Design](#4.3), and [CPPN-NEAT for Co-Design](#4.4).

## Introduction to Co-Design

Co-design in Evolution Gym refers to the simultaneous optimization of a robot's physical structure (morphology) and its control policy. This approach often leads to better-performing robots than optimizing either aspect independently.

```mermaid
flowchart LR
    subgraph "Co-Design Process"
        direction LR
        A["Morphology Design"] <--> B["Control Policy"]
        B --> C["Performance Evaluation"]
        C --> A
    end
```

Sources: [examples/README.md:18-42]()

The co-design workflow in Evolution Gym typically involves:

1. Creating a population of robot designs (morphologies)
2. Training control policies for these designs using reinforcement learning
3. Evaluating the performance of each design+policy combination
4. Using the evaluation results to inform the next generation of designs
5. Repeating until convergence or a maximum number of iterations

## Optimization Algorithms Overview

Evolution Gym supports four main optimization algorithms, each with different strengths and applications:

| Algorithm | Primary Use | Implementation | Dependencies |
|-----------|-------------|----------------|-------------|
| PPO (Proximal Policy Optimization) | Control policy optimization | Stable-Baselines3 | stable-baselines3 |
| Genetic Algorithm (GA) | Co-design of morphology and control | Custom implementation | - |
| Bayesian Optimization (BO) | Co-design with sample efficiency | GPyOpt | GPyOpt |
| CPPN-NEAT | Co-design with complex morphologies | NEAT-Python | neat-python |

Sources: [requirements.txt:1-5]()

The following diagram illustrates how these algorithms fit into the broader optimization framework:

```mermaid
graph TB
    subgraph "Optimization Framework"
        direction TB
        
        subgraph "Robot Design"
            morph["Robot Morphology"]
        end
        
        subgraph "Robot Control"
            ctrl["Control Policy"]
        end
        
        subgraph "Algorithms"
            ppo["PPO"]
            ga["Genetic Algorithm"]
            bo["Bayesian Optimization"]
            cppn["CPPN-NEAT"]
        end
        
        subgraph "Evaluation"
            env["Environment"]
            sim["Simulation"]
            reward["Reward/Fitness"]
        end
        
        ppo --> ctrl
        ga --> morph
        ga --> ctrl
        bo --> morph
        bo --> ctrl
        cppn --> morph
        cppn --> ctrl
        
        morph --> env
        ctrl --> env
        env --> sim
        sim --> reward
        reward --> |"Feedback"| morph
        reward --> |"Feedback"| ctrl
    end
```

Sources: [examples/README.md:18-42]()

## PPO for Controller Optimization

Proximal Policy Optimization (PPO) is used primarily for optimizing robot control policies. It is a reinforcement learning algorithm that efficiently learns control policies for fixed robot designs.

### Key Features

- Implemented using the Stable-Baselines3 library
- Well-suited for continuous control tasks
- Sample efficient compared to many other RL algorithms
- Used for training controller policies once a robot design is fixed

### Usage Pattern

```mermaid
sequenceDiagram
    participant User
    participant PPO as "PPO Algorithm"
    participant Env as "Evolution Gym Environment"
    participant Robot as "Robot with Fixed Design"
    
    User->>PPO: Initialize(policy_params)
    User->>Env: Create(robot_design)
    loop Training
        PPO->>Env: Step(action)
        Env->>Robot: Apply Action
        Robot->>Env: New State
        Env->>PPO: Reward, Next State
        PPO->>PPO: Update Policy
    end
    User->>PPO: Get Trained Policy
```

Sources: [examples/run_group_ppo.py:1-19]()

## Genetic Algorithms for Co-Design

Genetic Algorithms (GA) are evolutionary algorithms that mimic natural selection to optimize robot designs and their control policies.

### Key Features

- Population-based approach with selection, crossover, and mutation operations
- Well-suited for exploring a diverse range of robot morphologies
- Can simultaneously evolve both robot structure and control

### Process Flow

```mermaid
graph TD
    A["Initialize Population"] --> B["Evaluate Fitness"]
    B --> C["Selection"]
    C --> D["Crossover"]
    D --> E["Mutation"]
    E --> F["New Population"]
    F --> G{"Termination Criteria?"}
    G -->|"No"| B
    G -->|"Yes"| H["Best Solution"]
```

Sources: [examples/README.md:37]()

## Bayesian Optimization for Co-Design

Bayesian Optimization (BO) is a sample-efficient optimization approach that builds a probabilistic model of the objective function.

### Key Features

- Sample-efficient optimization suitable for computationally expensive evaluations
- Uses GPyOpt library for implementation
- Effective for searching continuous design spaces
- Balances exploration and exploitation through acquisition functions

Sources: [requirements.txt:2](), [examples/run_bo.py:1-27]()

## CPPN-NEAT for Co-Design

Compositional Pattern-Producing Networks with NeuroEvolution of Augmenting Topologies (CPPN-NEAT) is used for generating complex, regularized robot morphologies.

### Key Features

- Uses neural networks to generate robot designs with spatial regularities
- Can produce complex, functional structures through indirect encoding
- Implemented using the NEAT-Python library
- Well-suited for evolving modular and symmetric robot designs

Sources: [requirements.txt:1](), [examples/run_cppn_neat.py:1-27]()

## Implementation Architecture

The following diagram shows how the optimization algorithms are implemented in the Evolution Gym codebase:

```mermaid
graph TD
    subgraph "User Interface"
        run_ppo["run_ppo.py"]
        run_ga["run_ga.py"]
        run_bo["run_bo.py"]
        run_cppn_neat["run_cppn_neat.py"]
    end
    
    subgraph "Algorithm Implementations"
        ppo_impl["ppo/"]
        ga_impl["ga/"]
        bo_impl["bo/"]
        cppn_neat_impl["cppn_neat/"]
    end
    
    subgraph "Core Evolution Gym"
        evogym_api["Evolution Gym API"]
        environments["Environments"]
        simulator["Simulator"]
    end
    
    run_ppo --> ppo_impl
    run_ga --> ga_impl
    run_bo --> bo_impl
    run_cppn_neat --> cppn_neat_impl
    
    ppo_impl --> evogym_api
    ga_impl --> evogym_api
    bo_impl --> evogym_api
    cppn_neat_impl --> evogym_api
    
    evogym_api --> environments
    environments --> simulator
```

Sources: [examples/run_bo.py:5-6](), [examples/run_cppn_neat.py:5-6](), [examples/run_group_ppo.py:1]()

## Common Parameters for Co-Design Algorithms

All co-design algorithms in Evolution Gym share several common parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `exp-name` | Experiment name for saving results | algorithm-specific |
| `env-name` | Environment name for evaluation | "Walker-v0" |
| `pop-size` | Population size | 3 (testing) |
| `structure-shape` | Shape of robot design matrix | (5,5) |
| `max-evaluations` | Maximum number of unique robots to evaluate | 6 (testing) |
| `num-cores` | Number of robots to evaluate in parallel | 3 |

Sources: [examples/README.md:20-27](), [examples/run_bo.py:14-19](), [examples/run_cppn_neat.py:14-19]()

## Using Optimization Algorithms

To use the optimization algorithms in Evolution Gym, you can run the provided scripts in the `examples` directory. Here are basic examples:

### Running PPO

```bash
python run_ppo.py --n-envs 4 --n-eval-envs 4 --n-evals 4 --eval-interval 10000 --total-timesteps 100000
```

### Running Co-Design Algorithms

```bash
python run_ga.py --eval-interval 10000 --total-timesteps 100000
python run_bo.py --eval-interval 10000 --total-timesteps 100000
python run_cppn_neat.py --eval-interval 10000 --total-timesteps 100000
```

Sources: [examples/README.md:13-40]()

## Result Visualization

After running optimization experiments, you can visualize the results using the provided visualization tools:

```bash
python visualize.py --env-name "Walker-v0"
```

This command allows you to interactively explore the optimized robots and their performance.

You can also generate GIFs of the optimized robots using the `make_gifs.py` script, which organizes the output by experiment and generation.

Sources: [examples/README.md:44-82]()

## Conclusion

The optimization algorithms in Evolution Gym provide a powerful framework for co-designing soft robots. By leveraging these different approaches, users can explore the complex relationship between robot morphology and control to develop high-performing robots for various tasks.

For more detailed information about each algorithm and its implementation, please refer to the respective child pages.

---

