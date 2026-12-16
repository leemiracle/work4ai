<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/recsim · page 7 Experiment Infrastructure · fetched 2026-11-24 -->

# Experiment Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [recsim/simulator/runner_lib.py](recsim/simulator/runner_lib.py)
- [setup.py](setup.py)

</details>



This document covers RecSim's experiment infrastructure that orchestrates training and evaluation of recommendation agents. The infrastructure provides a configurable framework for running experiments, managing checkpoints, logging metrics, and coordinating the interaction between agents and environments.

For information about specific runner configurations and parameters, see [Runner Library](#7.1). For details on configuration file management, see [Configuration Management](#7.2).

## Core Runner System

The experiment infrastructure centers around the `Runner` class hierarchy in `runner_lib.py`. This system provides a standardized way to execute, monitor, and manage recommender system experiments.

### Runner Class Architecture

```mermaid
graph TD
    Runner["Runner<br/>(Base Class)"]
    TrainRunner["TrainRunner<br/>(Training Orchestration)"]
    EvalRunner["EvalRunner<br/>(Evaluation Orchestration)"]
    
    Runner --> TrainRunner
    Runner --> EvalRunner
    
    subgraph "Core Components"
        CreateAgentFn["create_agent_fn<br/>(Agent Factory)"]
        Environment["env<br/>(Gym Environment)"]
        Checkpointer["checkpointer.Checkpointer<br/>(State Persistence)"]
        SummaryWriter["tf.summary.FileWriter<br/>(TensorBoard Logging)"]
        EpisodeWriter["tf.io.TFRecordWriter<br/>(Episode Logging)"]
    end
    
    Runner --> CreateAgentFn
    Runner --> Environment
    Runner --> Checkpointer
    Runner --> SummaryWriter
    Runner --> EpisodeWriter
    
    subgraph "Configuration"
        GinConfig["gin.configurable<br/>(Parameter Binding)"]
        BaseDir["base_dir<br/>(Output Directory)"]
        MaxSteps["max_steps_per_episode<br/>(Episode Termination)"]
    end
    
    TrainRunner --> GinConfig
    EvalRunner --> GinConfig
    Runner --> BaseDir
    Runner --> MaxSteps
```

Sources: [recsim/simulator/runner_lib.py:75-95](), [recsim/simulator/runner_lib.py:354-377](), [recsim/simulator/runner_lib.py:410-436]()

### Experiment Execution Flow

The infrastructure follows a standardized execution pattern that manages the complete lifecycle of experiments:

```mermaid
flowchart TD
    Start["Experiment Start"]
    LoadConfig["load_gin_configs()<br/>(Parse Configuration)"]
    SetupRunner["Runner._set_up()<br/>(Initialize Components)"]
    InitCheckpoint["_initialize_checkpointer_and_maybe_resume()<br/>(Load Previous State)"]
    
    subgraph "Training Loop"
        RunEpisode["_run_one_episode()<br/>(Agent-Environment Interaction)"]
        LogMetrics["_write_metrics()<br/>(TensorBoard Summaries)"]
        Checkpoint["_checkpoint_experiment()<br/>(Save State)"]
    end
    
    subgraph "Episode Execution"
        EnvReset["env.reset()<br/>(Initialize Environment)"]
        AgentBegin["agent.begin_episode()<br/>(Agent Setup)"]
        StepLoop["env.step() / agent.step()<br/>(Interaction Loop)"]
        AgentEnd["agent.end_episode()<br/>(Episode Cleanup)"]
        EpisodeLog["_log_one_step()<br/>(TFRecord Logging)"]
    end
    
    Start --> LoadConfig
    LoadConfig --> SetupRunner
    SetupRunner --> InitCheckpoint
    InitCheckpoint --> RunEpisode
    RunEpisode --> EnvReset
    EnvReset --> AgentBegin
    AgentBegin --> StepLoop
    StepLoop --> AgentEnd
    AgentEnd --> EpisodeLog
    EpisodeLog --> LogMetrics
    LogMetrics --> Checkpoint
    Checkpoint --> RunEpisode
```

Sources: [recsim/simulator/runner_lib.py:61-72](), [recsim/simulator/runner_lib.py:121-147](), [recsim/simulator/runner_lib.py:252-299](), [recsim/simulator/runner_lib.py:378-407]()

## Configuration and Parameterization

The infrastructure leverages Gin configuration for flexible experiment parameterization. This allows researchers to modify experiment parameters without code changes.

### Configuration Binding System

| Configuration Component | Purpose | Example Usage |
|------------------------|---------|---------------|
| `gin_files` | Configuration file paths | `--gin_files=agents/dqn/dqn.gin` |
| `gin_bindings` | Parameter overrides | `--gin_bindings=Runner.max_steps_per_episode=100` |
| `@gin.configurable` | Class parameterization | Applied to `Runner`, `TrainRunner`, `EvalRunner` |

The configuration system enables runtime parameter binding:

```mermaid
graph LR
    subgraph "Configuration Sources"
        GinFiles["gin_files<br/>(Configuration Files)"]
        GinBindings["gin_bindings<br/>(Command Line Overrides)"]
        Defaults["Default Values<br/>(Code Definitions)"]
    end
    
    subgraph "Gin Parser"
        ParseConfig["gin.parse_config_files_and_bindings()"]
    end
    
    subgraph "Configured Classes"
        RunnerConfig["@gin.configurable Runner"]
        TrainRunnerConfig["@gin.configurable TrainRunner"] 
        EvalRunnerConfig["@gin.configurable EvalRunner"]
    end
    
    GinFiles --> ParseConfig
    GinBindings --> ParseConfig
    Defaults --> ParseConfig
    
    ParseConfig --> RunnerConfig
    ParseConfig --> TrainRunnerConfig
    ParseConfig --> EvalRunnerConfig
```

Sources: [recsim/simulator/runner_lib.py:61-72](), [recsim/simulator/runner_lib.py:74](), [recsim/simulator/runner_lib.py:354](), [recsim/simulator/runner_lib.py:410]()

## Training Infrastructure

The `TrainRunner` class manages the training phase of experiments, including episode execution, metric collection, and checkpoint management.

### Training Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `max_training_steps` | 250000 | Total steps per iteration |
| `num_iterations` | 100 | Number of training iterations |
| `checkpoint_frequency` | 1 | Checkpoint save frequency |
| `max_steps_per_episode` | 27000 | Episode termination limit |

The training process follows this pattern:

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant TR as "TrainRunner"
    participant Agent as "Agent"
    participant Env as "Environment"
    participant CP as "Checkpointer"
    
    Main->>TR: run_experiment()
    TR->>CP: _initialize_checkpointer_and_maybe_resume()
    CP->>TR: start_iteration, total_steps
    
    loop for each iteration
        TR->>TR: _run_train_phase()
        loop until max_training_steps
            TR->>TR: _run_one_episode()
            TR->>Env: reset()
            TR->>Agent: begin_episode()
            loop episode steps
                TR->>Env: step(action)
                TR->>Agent: step(reward, observation)
            end
            TR->>Agent: end_episode()
        end
        TR->>TR: _write_metrics()
        TR->>CP: _checkpoint_experiment()
    end
```

Sources: [recsim/simulator/runner_lib.py:354-407](), [recsim/simulator/runner_lib.py:252-299](), [recsim/simulator/runner_lib.py:378-393]()

## Evaluation Infrastructure

The `EvalRunner` class handles evaluation of trained models, supporting both continuous evaluation during training and standalone evaluation modes.

### Evaluation Features

- **Checkpoint Monitoring**: Continuously checks for new training checkpoints
- **Model Loading**: Automatically loads the latest trained model state
- **Metric Collection**: Gathers evaluation metrics separate from training
- **Test Mode**: Single evaluation run for final model assessment

```mermaid
stateDiagram-v2
    [*] --> CheckpointWait
    CheckpointWait --> CheckpointFound: "New checkpoint detected"
    CheckpointFound --> LoadModel: "checkpointer.load_checkpoint()"
    LoadModel --> RunEvaluation: "agent.unbundle()"
    RunEvaluation --> WriteMetrics: "_run_eval_phase()"
    WriteMetrics --> TestModeCheck: "_write_metrics()"
    TestModeCheck --> [*]: "test_mode=True"
    TestModeCheck --> CheckpointWait: "test_mode=False"
```

Sources: [recsim/simulator/runner_lib.py:410-486](), [recsim/simulator/runner_lib.py:438-465](), [recsim/simulator/runner_lib.py:466-486]()

## Logging and Data Management

The infrastructure provides comprehensive logging capabilities for experiment monitoring and analysis.

### Logging Components

| Component | Output Format | Purpose |
|-----------|---------------|---------|
| TensorBoard Summaries | Scalar metrics | Real-time training monitoring |
| TFRecord Episodes | SequenceExample protos | Detailed episode replay |
| Checkpoint Files | Pickled state | Model persistence |
| Evaluation Returns | Text files | Performance tracking |

### Episode Logging Structure

The `_log_one_step` method captures detailed interaction data:

```mermaid
graph TD
    subgraph "Episode Data"
        UserObs["user_obs<br/>(User State)"]
        DocObs["doc_obs<br/>(Document Features)"]
        Slate["slate<br/>(Recommendation Slate)"]
        Responses["responses<br/>(User Interactions)"]
        Reward["reward<br/>(Immediate Reward)"]
        Terminal["is_terminal<br/>(Episode End)"]
    end
    
    subgraph "Logging Pipeline"
        SequenceExample["tf.train.SequenceExample"]
        FeatureList["feature_lists.feature_list"]
        TFRecordWriter["tf.io.TFRecordWriter"]
    end
    
    UserObs --> SequenceExample
    DocObs --> SequenceExample
    Slate --> SequenceExample
    Responses --> SequenceExample
    Reward --> SequenceExample
    Terminal --> SequenceExample
    
    SequenceExample --> FeatureList
    FeatureList --> TFRecordWriter
    
    subgraph "Feature Types"
        FloatFeature["FloatList<br/>(Continuous Values)"]
        Int64Feature["Int64List<br/>(Discrete Values)"]
    end
    
    FeatureList --> FloatFeature
    FeatureList --> Int64Feature
```

Sources: [recsim/simulator/runner_lib.py:191-251](), [recsim/simulator/runner_lib.py:127-129](), [recsim/simulator/runner_lib.py:289-291]()

## Integration with RecSim Components

The experiment infrastructure serves as the orchestration layer that connects all RecSim components:

### Component Integration Map

```mermaid
graph TB
    subgraph "Experiment Infrastructure"
        RunnerLib["runner_lib.py<br/>(Orchestration Layer)"]
        MainScript["main.py<br/>(Entry Point)"]
    end
    
    subgraph "Agent Layer"
        CreateAgentFn["create_agent_fn<br/>(Agent Factory)"]
        AbstractAgent["AbstractEpisodicRecommenderAgent"]
        DQNAgent["DQNAgentRecSim"]
        BanditAgent["ClusterBanditAgent"]
    end
    
    subgraph "Environment Layer"
        GymWrapper["RecSimGymEnv"]
        IEEnvironment["InterestExplorationEnvironment"]
        IEvEnvironment["InterestEvolutionEnvironment"]
    end
    
    subgraph "External Dependencies"
        DopamineCheckpointer["dopamine.checkpointer"]
        TensorFlow["tensorflow.compat.v1"]
        GinConfig["gin.tf"]
    end
    
    MainScript --> RunnerLib
    RunnerLib --> CreateAgentFn
    CreateAgentFn --> AbstractAgent
    AbstractAgent --> DQNAgent
    AbstractAgent --> BanditAgent
    
    RunnerLib --> GymWrapper
    GymWrapper --> IEEnvironment
    GymWrapper --> IEvEnvironment
    
    RunnerLib --> DopamineCheckpointer
    RunnerLib --> TensorFlow
    RunnerLib --> GinConfig
```

Sources: [recsim/simulator/runner_lib.py:26-31](), [recsim/simulator/runner_lib.py:88-107](), [recsim/simulator/runner_lib.py:132-136](), [README.md:63-72]()

The experiment infrastructure provides the foundation for reproducible, configurable, and scalable recommender system research within the RecSim platform.

---

