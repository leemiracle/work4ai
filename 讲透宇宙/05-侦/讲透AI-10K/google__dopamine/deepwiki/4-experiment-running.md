<!-- source: DeepWiki mcp.deepwiki.com · repo google/dopamine · page 4 Experiment Running · fetched 2026-11-19 -->

# Experiment Running

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/discrete_domains/logger.py](dopamine/discrete_domains/logger.py)
- [dopamine/discrete_domains/run_experiment.py](dopamine/discrete_domains/run_experiment.py)
- [tests/dopamine/atari_init_test.py](tests/dopamine/atari_init_test.py)
- [tests/dopamine/discrete_domains/run_experiment_test.py](tests/dopamine/discrete_domains/run_experiment_test.py)
- [tests/dopamine/tests/gin_config_test.py](tests/dopamine/tests/gin_config_test.py)
- [tests/dopamine/tests/integration_test.py](tests/dopamine/tests/integration_test.py)

</details>



This page documents the experiment running system in Dopamine, which provides a framework for setting up, executing, and tracking reinforcement learning experiments. This system handles the lifecycle of experiments, including initialization, training/evaluation loops, checkpointing, and metrics collection.

For information about specific runner implementations, see [Runner System](#4.1). For details on how to configure experiments, see [Configuration with Gin](#4.2).

## Overview

The experiment running system in Dopamine provides a standardized way to train and evaluate reinforcement learning agents across various environments. It manages the interaction between agents and environments, collects performance metrics, and handles experiment resumption through checkpointing.

```mermaid
flowchart TB
    subgraph "Experiment Setup"
        GinConfig["Gin Configuration"] --> RunnerCreation["Runner Creation"]
        RunnerCreation --> AgentCreation["Agent Creation"]
        AgentCreation --> EnvCreation["Environment Creation"]
    end
    
    subgraph "Experiment Execution"
        RunExperiment["run_experiment()"] --> RunIteration["_run_one_iteration()"]
        RunIteration --> RunTrainPhase["_run_train_phase()"]
        RunIteration --> RunEvalPhase["_run_eval_phase()"]
        RunTrainPhase --> RunOnePhase["_run_one_phase()"]
        RunEvalPhase --> RunOnePhase
        RunOnePhase --> RunEpisode["_run_one_episode()"]
        RunOnePhase --> RunContinuedEpisode["_run_continued_episode()"]
    end
    
    subgraph "Experiment Tracking"
        RunIteration --> LogExperiment["_log_experiment()"]
        RunIteration --> CheckpointExperiment["_checkpoint_experiment()"]
        LogExperiment --> Logger["Logger"]
        CheckpointExperiment --> Checkpointer["Checkpointer"]
        RunIteration --> CollectorDispatcher["CollectorDispatcher"]
    end
    
    Experiment["Runner.run_experiment()"] --> RunExperiment
```

Sources: 
- [dopamine/discrete_domains/run_experiment.py:714-739]()
- [dopamine/discrete_domains/run_experiment.py:572-620]()
- [dopamine/discrete_domains/run_experiment.py:515-570]()

## Key Components

### Runner

The `Runner` class is the central component for conducting experiments. It orchestrates the interaction between the agent and environment, manages training and evaluation phases, and handles checkpointing and logging.

```mermaid
classDiagram
    class Runner {
        +__init__(base_dir, create_agent_fn, create_environment_fn)
        +run_experiment()
        -_run_one_iteration(iteration)
        -_run_train_phase(statistics)
        -_run_eval_phase(statistics)
        -_run_one_phase(min_steps, statistics, run_mode_str)
        -_run_one_episode()
        -_run_continued_episode(start_step_count, max_step_count)
        -_initialize_episode()
        -_run_one_step(action)
        -_end_episode(reward, terminal)
        -_checkpoint_experiment(iteration)
        -_log_experiment(iteration, statistics)
    }
    
    class TrainRunner {
        +__init__(base_dir, create_agent_fn, create_environment_fn)
        -_run_one_iteration(iteration)
    }
    
    Runner <|-- TrainRunner
```

Sources:
- [dopamine/discrete_domains/run_experiment.py:162-741]()
- [dopamine/discrete_domains/run_experiment.py:742-846]()

#### Initialization

The `Runner` initializes all necessary components for an experiment:

1. Environment for agent interaction
2. Agent with specific algorithm implementation
3. Checkpointer for saving/loading experiment state
4. Logger for recording metrics
5. TensorBoard summary writer for visualization
6. Collector dispatcher for metrics collection

```python
runner = Runner(
    base_dir,                # Directory to store experiment data
    create_agent_fn,         # Function to create the agent
    create_environment_fn,   # Function to create the environment
    checkpoint_file_prefix,  # Prefix for checkpoint files
    logging_file_prefix,     # Prefix for log files
    log_every_n,             # Frequency of logging
    num_iterations,          # Number of iterations to run
    training_steps,          # Steps per training phase
    evaluation_steps,        # Steps per evaluation phase
    max_steps_per_episode    # Maximum steps per episode
)
```

Sources:
- [dopamine/discrete_domains/run_experiment.py:181-269]()

### Running an Experiment

The main method for executing an experiment is `run_experiment()`, which runs the experiment for the specified number of iterations.

```mermaid
sequenceDiagram
    participant Main as "Main Program"
    participant Runner as "Runner"
    participant Agent as "Agent"
    participant Environment as "Environment"
    participant Logger as "Logger"
    participant Checkpointer as "Checkpointer"
    
    Main->>Runner: create_runner(base_dir, schedule)
    Main->>Runner: run_experiment()
    
    loop For each iteration
        Runner->>Runner: _run_one_iteration(iteration)
        Runner->>Runner: _run_train_phase(statistics)
        
        loop Until training_steps
            Runner->>Agent: Set eval_mode = False
            Runner->>Environment: reset()
            Environment-->>Runner: initial_observation
            Runner->>Agent: begin_episode(initial_observation)
            Agent-->>Runner: action
            
            loop Until episode end
                Runner->>Environment: step(action)
                Environment-->>Runner: observation, reward, is_terminal
                Runner->>Agent: step(reward, observation)
                Agent-->>Runner: next_action
            end
            
            Runner->>Agent: end_episode(reward)
        end
        
        Runner->>Runner: _run_eval_phase(statistics)
        
        loop Until evaluation_steps
            Runner->>Agent: Set eval_mode = True
            Runner->>Environment: reset()
            Environment-->>Runner: initial_observation
            Runner->>Agent: begin_episode(initial_observation)
            Agent-->>Runner: action
            
            loop Until episode end
                Runner->>Environment: step(action)
                Environment-->>Runner: observation, reward, is_terminal
                Runner->>Agent: step(reward, observation)
                Agent-->>Runner: next_action
            end
            
            Runner->>Agent: end_episode(reward)
        end
        
        Runner->>Logger: _log_experiment(iteration, statistics)
        Runner->>Agent: bundle_and_checkpoint(checkpoint_dir, iteration)
        Agent-->>Runner: checkpoint_data
        Runner->>Checkpointer: save_checkpoint(iteration, checkpoint_data)
    end
```

Sources:
- [dopamine/discrete_domains/run_experiment.py:714-739]()
- [dopamine/discrete_domains/run_experiment.py:515-546]()
- [dopamine/discrete_domains/run_experiment.py:548-570]()
- [dopamine/discrete_domains/run_experiment.py:390-429]()

### Training and Evaluation

The experiment alternates between training and evaluation phases:

1. **Training Phase**: The agent interacts with the environment and learns from experience.
   - The agent's `eval_mode` is set to `False`
   - Runs for `training_steps` steps across multiple episodes
   - Updates the neural network based on experiences

2. **Evaluation Phase**: The agent's performance is evaluated without learning.
   - The agent's `eval_mode` is set to `True`
   - Runs for `evaluation_steps` steps across multiple episodes
   - No network updates during this phase

Sources:
- [dopamine/discrete_domains/run_experiment.py:515-546]()
- [dopamine/discrete_domains/run_experiment.py:548-570]()

### Episode Handling

Episodes are managed through two key methods:

1. `_run_one_episode()`: Runs a single episode from start to finish, with a maximum number of steps defined by `max_steps_per_episode`.

2. `_run_continued_episode()`: Allows for episodes to continue across iterations, which is useful for very long episodes or when training with a fixed number of steps rather than episodes.

```mermaid
flowchart TD
    subgraph "Episode Execution"
        Initialize["_initialize_episode()"] --> FirstAction["Get first action"]
        FirstAction --> EpisodeLoop["Episode loop"]
        
        EpisodeLoop --> RunStep["_run_one_step(action)"]
        RunStep --> UpdateReward["Update total reward"]
        UpdateReward --> ClipReward["Clip reward (optional)"]
        
        ClipReward --> CheckTermination{"Is terminal or\nmax steps reached?"}
        CheckTermination -->|"Yes"| EndEpisode["_end_episode(reward)"]
        CheckTermination -->|"No, but lost life"| ArtificialTermination["Signal artificial end"]
        CheckTermination -->|"No"| AgentStep["agent.step(reward, observation)"]
        
        ArtificialTermination --> BeginAgain["agent.begin_episode(observation)"]
        BeginAgain --> EpisodeLoop
        AgentStep --> EpisodeLoop
    end
```

Sources:
- [dopamine/discrete_domains/run_experiment.py:390-429]()
- [dopamine/discrete_domains/run_experiment.py:430-468]()

### Checkpointing and Logging

The experiment runner includes systems for checkpointing and logging:

1. **Checkpointing**: Saves the state of the experiment (including agent parameters) to disk, allowing experiments to be resumed.
   - Implemented in the `_checkpoint_experiment()` method
   - Uses the `Checkpointer` class to manage checkpoint files

2. **Logging**: Records metrics and statistics about the experiment.
   - Traditional logging with the `Logger` class (being deprecated)
   - Modern metrics collection with the `CollectorDispatcher`
   - TensorBoard integration for visualization

Sources:
- [dopamine/discrete_domains/run_experiment.py:699-713]()
- [dopamine/discrete_domains/run_experiment.py:685-698]()
- [dopamine/discrete_domains/run_experiment.py:622-684]()

### TrainRunner

The `TrainRunner` is a specialized version of `Runner` that only performs the training phase without evaluation. This is useful for cases where evaluation is not needed or is performed separately.

The key differences from the base `Runner` class:
- Only runs the training phase in `_run_one_iteration()`
- Simplified TensorBoard summary generation (only training metrics)

Sources:
- [dopamine/discrete_domains/run_experiment.py:742-846]()

## Configuration with Gin

Dopamine uses the Gin configuration framework for flexible parameter injection. This allows for modifying experiment parameters without changing the code.

### Loading Configurations

Configurations are loaded using the `load_gin_configs()` function, which accepts:
- `gin_files`: List of paths to Gin configuration files
- `gin_bindings`: List of parameter bindings to override values in the config files

```python
run_experiment.load_gin_configs(
    ['dopamine/jax/agents/dqn/configs/dqn.gin'],
    ['Runner.training_steps=100000', 'Runner.evaluation_steps=20000']
)
```

Sources:
- [dopamine/discrete_domains/run_experiment.py:47-58]()
- [tests/dopamine/tests/gin_config_test.py:73-84]()

### Configurable Components

Many components in the experiment running system are Gin-configurable:

1. **Runner** - Controls experiment execution parameters
   - `training_steps` - Number of steps per training phase
   - `evaluation_steps` - Number of steps per evaluation phase
   - `num_iterations` - Total number of iterations
   - `max_steps_per_episode` - Maximum steps per episode

2. **Agent creation** - Configures which agent to use and its parameters
   - `agent_name` - Name of the agent type to create
   - Agent-specific parameters (e.g., `epsilon_decay_period`, `update_horizon`)

3. **Environment creation** - Configures the environment
   - Environment-specific parameters (e.g., `game_name`, `sticky_actions`)

Sources:
- [dopamine/discrete_domains/run_experiment.py:136-158]()
- [dopamine/discrete_domains/run_experiment.py:61-132]()
- [tests/dopamine/tests/gin_config_test.py:49-58]()

## Example: Running an Experiment

Here's a simple workflow for running an experiment in Dopamine:

1. **Setup Configuration**: Create or modify Gin configuration files
2. **Initialize Runner**: Create a runner with appropriate parameters
3. **Run Experiment**: Call `run_experiment()` on the runner
4. **Analyze Results**: Examine logs, checkpoints, and TensorBoard summaries

```python
import gin
from dopamine.discrete_domains import run_experiment
from dopamine.discrete_domains import atari_lib

# Load configuration
gin_files = ['dopamine/jax/agents/dqn/configs/dqn.gin']
gin_bindings = [
    'create_agent.agent_name = "jax_dqn"',
    'Runner.num_iterations = 200',
    'Runner.training_steps = 250000',
    'Runner.evaluation_steps = 125000'
]
run_experiment.load_gin_configs(gin_files, gin_bindings)

# Create and run the experiment
base_dir = '/tmp/dopamine_experiment'
runner = run_experiment.create_runner(base_dir)
runner.run_experiment()
```

Sources:
- [tests/dopamine/tests/integration_test.py:47-58]()
- [tests/dopamine/tests/integration_test.py:88-95]()

## Integration with Other Systems

The experiment running system integrates with several other components in Dopamine:

1. **Agents**: Through the `create_agent_fn` parameter, which creates a specific agent type
2. **Environments**: Through the `create_environment_fn` parameter, which creates the environment
3. **Checkpointing**: Through the `Checkpointer` class for saving and loading experiment state
4. **Logging**: Through the `Logger` and `CollectorDispatcher` for recording metrics
5. **TensorBoard**: For visualizing experiment progress and results

Sources:
- [dopamine/discrete_domains/run_experiment.py:265-277]()
- [dopamine/discrete_domains/run_experiment.py:307-354]()

## Summary

The experiment running system in Dopamine provides a flexible and powerful framework for conducting reinforcement learning experiments. It handles the complexities of agent-environment interaction, training and evaluation loops, metrics collection, and experiment resumption, allowing researchers to focus on algorithm development rather than experimental infrastructure.

The system is highly configurable through Gin, making it easy to modify experiment parameters without changing the code. This facilitates rapid iteration and experimentation, which is essential for reinforcement learning research.

---

