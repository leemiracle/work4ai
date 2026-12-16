<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tensor2robot · page 9 Utilities & Extensions · fetched 2026-11-24 -->

# Utilities & Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/run_collect_eval.py](bin/run_collect_eval.py)
- [bin/run_t2r_trainer.py](bin/run_t2r_trainer.py)
- [export_generators/abstract_export_generator_test.py](export_generators/abstract_export_generator_test.py)
- [policies/policies.py](policies/policies.py)
- [preprocessors/abstract_preprocessor.py](preprocessors/abstract_preprocessor.py)
- [research/dql_grasping_lib/run_env.py](research/dql_grasping_lib/run_env.py)
- [utils/cross_entropy.py](utils/cross_entropy.py)
- [utils/subsample.py](utils/subsample.py)
- [utils/subsample_test.py](utils/subsample_test.py)

</details>



This document covers the supporting utilities, command-line tools, and extended functionality that complement the core Tensor2Robot framework. These components provide essential infrastructure for training, evaluation, data collection, and policy execution but exist outside the main model and data pipeline abstractions.

For information about core framework components, see [Core Framework](#2). For training and evaluation infrastructure, see [Training & Evaluation](#4). For model serving capabilities, see [Model Serving & Inference](#5).

## Command Line Tools

T2R provides several command-line entry points for common operations. These tools serve as the primary interface for training models, collecting data, and running evaluations.

### Training Entry Point

The primary training tool is `run_t2r_trainer.py`, which provides a standardized interface for training T2R models using the Estimator API.

```mermaid
graph TB
    subgraph "Training Pipeline"
        CLI["run_t2r_trainer.py<br/>Command Line Interface"]
        GIN["gin.parse_config_files_and_bindings<br/>Configuration Parser"]
        TRAIN["train_eval.train_eval_model<br/>Training Orchestrator"]
        EST["tf.Estimator<br/>Training Loop"]
    end
    
    CLI --> GIN
    GIN --> TRAIN
    TRAIN --> EST
    
    subgraph "Configuration"
        CONFIGS["--gin_configs<br/>Configuration Files"]
        BINDINGS["--gin_bindings<br/>Parameter Overrides"]
    end
    
    CONFIGS --> CLI
    BINDINGS --> CLI
```

The trainer accepts Gin configuration files and parameter bindings, then delegates to the main training orchestration system [bin/run_t2r_trainer.py:28-31]().

**Sources:** [bin/run_t2r_trainer.py:1-37]()

### Data Collection and Evaluation

The `run_collect_eval.py` tool provides continuous data collection and policy evaluation for reinforcement learning experiments.

```mermaid
graph TB
    subgraph "Collection & Evaluation Pipeline"
        COLLECT["run_collect_eval.py<br/>Collection Entry Point"]
        LOOP["continuous_collect_eval.collect_eval_loop<br/>Main Loop"]
        ENV["Environment<br/>Gym/TF-Agents"]
        POLICY["Policy<br/>Action Selection"]
        REPLAY["Replay Writer<br/>Data Storage"]
    end
    
    COLLECT --> LOOP
    LOOP --> ENV
    LOOP --> POLICY
    LOOP --> REPLAY
    
    subgraph "Configuration"
        ROOT["--root_dir<br/>Experiment Directory"]
        GINCFG["--gin_configs<br/>Configuration Files"]
    end
    
    ROOT --> COLLECT
    GINCFG --> COLLECT
```

This tool is designed for continuous operation, alternating between data collection and policy evaluation phases [bin/run_collect_eval.py:40-43]().

**Sources:** [bin/run_collect_eval.py:1-48]()

## Utility Functions

T2R includes several utility modules that provide common functionality needed across the framework.

### Sequence Subsampling

The `subsample.py` module provides various strategies for sampling subsequences from temporal data, which is essential for processing variable-length episodes and sequences.

| Function | Purpose | Behavior |
|----------|---------|----------|
| `get_subsample_indices` | Standard subsampling | Always includes first and last frames |
| `get_uniform_subsample_indices` | Uniform frame rate | Consistent frame selection, includes last frame |
| `get_subsample_indices_nofirstlast` | Random sampling | No requirement for first/last frames |
| `get_subsample_indices_randomized_boundary` | Windowed sampling | Random boundaries with configurable window size |
| `get_np_subsample_indices` | NumPy version | Same as standard but in NumPy format |

```mermaid
graph TB
    subgraph "Subsampling Strategies"
        SEQ["sequence_lengths<br/>Input Sequence Lengths"]
        
        UNIFORM["get_uniform_subsample_indices<br/>Uniform Frame Rate"]
        STANDARD["get_subsample_indices<br/>First + Last Required"]
        NOFIRST["get_subsample_indices_nofirstlast<br/>Pure Random"]
        BOUNDARY["get_subsample_indices_randomized_boundary<br/>Random Window"]
        
        INDICES["indices<br/>Sampling Indices [B, min_length]"]
    end
    
    SEQ --> UNIFORM
    SEQ --> STANDARD
    SEQ --> NOFIRST
    SEQ --> BOUNDARY
    
    UNIFORM --> INDICES
    STANDARD --> INDICES
    NOFIRST --> INDICES
    BOUNDARY --> INDICES
```

The subsampling functions handle padding awareness and support both with-replacement and without-replacement sampling strategies based on sequence length [utils/subsample.py:22-51]().

**Sources:** [utils/subsample.py:1-245](), [utils/subsample_test.py:1-193]()

### Cross-Entropy Method Optimization

The `cross_entropy.py` module implements the Cross-Entropy Method (CEM) for continuous optimization, which is used by CEM-based policies for action selection.

```mermaid
graph TB
    subgraph "Cross-Entropy Method"
        INIT["initial_params<br/>Initial Distribution Parameters"]
        SAMPLE["sample_fn<br/>Sample Generation"]
        OBJECTIVE["objective_fn<br/>Objective Evaluation"]
        UPDATE["update_fn<br/>Parameter Update"]
        
        ELITE["elite_samples<br/>Top Performers"]
        FINAL["final_params<br/>Optimized Parameters"]
    end
    
    INIT --> SAMPLE
    SAMPLE --> OBJECTIVE
    OBJECTIVE --> ELITE
    ELITE --> UPDATE
    UPDATE --> SAMPLE
    UPDATE --> FINAL
    
    subgraph "Specialized Implementation"
        NORMAL["NormalCrossEntropyMethod<br/>Gaussian Distribution"]
        MEAN["mean/stddev<br/>Distribution Parameters"]
    end
    
    NORMAL --> MEAN
```

The CEM implementation supports both generic sample batches (lists or dictionaries) and a specialized normal distribution version [utils/cross_entropy.py:30-107]().

**Sources:** [utils/cross_entropy.py:1-155]()

## Policy Framework

T2R includes a comprehensive policy framework for action selection in reinforcement learning and robotics applications.

### Policy Hierarchy

```mermaid
graph TB
    subgraph "Policy Base Classes"
        ABSTRACT["Policy<br/>Abstract Base Class"]
        PREDICTOR["predictor<br/>Model Predictor"]
        
        ABSTRACT --> PREDICTOR
    end
    
    subgraph "Continuous Action Policies"
        CEM["CEMPolicy<br/>CEM Optimization"]
        LSTM["LSTMCEMPolicy<br/>LSTM + CEM"]
        REG["RegressionPolicy<br/>Direct Regression"]
        SEQ["SequentialRegressionPolicy<br/>Sequential Context"]
        OU["OUExploreRegressionPolicy<br/>Ornstein-Uhlenbeck Noise"]
        SCHED["ScheduledExplorationRegressionPolicy<br/>Scheduled Noise"]
    end
    
    subgraph "Meta Policies"
        SWITCH["PerEpisodeSwitchPolicy<br/>Exploration/Greedy Switch"]
    end
    
    ABSTRACT --> CEM
    ABSTRACT --> LSTM
    ABSTRACT --> REG
    ABSTRACT --> SEQ
    ABSTRACT --> OU
    ABSTRACT --> SCHED
    ABSTRACT --> SWITCH
```

All policies implement the `SelectAction` method for action selection and the `sample_action` method for compatibility with the DQL grasping framework [policies/policies.py:40-102]().

**Sources:** [policies/policies.py:1-365]()

### Policy Implementations

The framework provides several specialized policy implementations:

- **CEMPolicy**: Uses Cross-Entropy Method for continuous action optimization with critic models
- **LSTMCEMPolicy**: Extends CEM with LSTM hidden state caching for recurrent policies
- **RegressionPolicy**: Direct action prediction using regression models
- **OUExploreRegressionPolicy**: Adds Ornstein-Uhlenbeck process noise for exploration
- **ScheduledExplorationRegressionPolicy**: Uses scheduled Gaussian noise for exploration
- **PerEpisodeSwitchPolicy**: Switches between exploration and greedy policies per episode

Each policy type handles different aspects of action selection, from optimization-based approaches to direct prediction with various exploration strategies [policies/policies.py:105-365]().

## Environment Integration

The `run_env.py` module provides a standardized interface for running policies in both Gym and TF-Agents environments.

### Environment Abstraction

```mermaid
graph TB
    subgraph "Environment Interface"
        ENV["Environment<br/>Gym or TF-Agents"]
        RESET["reset_fn<br/>Environment Reset"]
        STEP["step_fn<br/>Environment Step"]
        
        ENV --> RESET
        ENV --> STEP
    end
    
    subgraph "Policy Execution"
        POLICY["Policy<br/>Action Selection"]
        ACTION["action<br/>Selected Action"]
        OBS["obs<br/>Observation"]
        
        POLICY --> ACTION
        ACTION --> STEP
        STEP --> OBS
        OBS --> POLICY
    end
    
    subgraph "Data Collection"
        EPISODE["episode_data<br/>Episode Buffer"]
        TRANS["episode_to_transitions_fn<br/>Transition Conversion"]
        REPLAY["replay_writer<br/>Data Storage"]
        
        EPISODE --> TRANS
        TRANS --> REPLAY
    end
    
    STEP --> EPISODE
```

The environment integration supports both Gym and TF-Agents environments through adapter functions that normalize the interfaces [research/dql_grasping_lib/run_env.py:50-74]().

### Episode Management

The environment runner handles complete episode execution with configurable exploration schedules, data collection, and performance monitoring:

- **Episode Loop**: Manages reset, action selection, stepping, and termination
- **Exploration Scheduling**: Interpolates between exploration and greedy policies
- **Data Collection**: Converts episodes to transition format and writes to replay buffers
- **Performance Monitoring**: Tracks episode rewards and Q-values with TensorBoard logging

The system supports both data collection and evaluation modes, with configurable episode counts and logging frequencies [research/dql_grasping_lib/run_env.py:132-236]().

**Sources:** [research/dql_grasping_lib/run_env.py:1-236]()

## Testing and Validation

The utilities include comprehensive testing infrastructure to ensure reliability:

- **Subsampling Tests**: Validate all subsampling strategies with various sequence lengths and batch sizes
- **Export Generator Tests**: Test model export and warmup request generation
- **Mock Systems**: Provide testing doubles for T2R models and components

The testing framework uses parameterized tests to cover multiple scenarios and edge cases, ensuring robust behavior across different use cases [utils/subsample_test.py:25-193]().

**Sources:** [utils/subsample_test.py:1-193](), [export_generators/abstract_export_generator_test.py:1-56]()

---

