<!-- source: DeepWiki mcp.deepwiki.com · repo prosysscience/RL-Job-Shop-Scheduling · page 7 Experimental Results · fetched 2026-12-07 -->

# Experimental Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JSS/CustomCallbacks.py](JSS/CustomCallbacks.py)
- [JSS/default_config.py](JSS/default_config.py)
- [JSS/main.py](JSS/main.py)

</details>



This page documents how to run experiments using the RL-Job-Shop-Scheduling framework and how to track, analyze, and visualize the results. The system uses Weights & Biases (WandB) for experiment tracking and provides tools for comparing the performance of reinforcement learning approaches against baseline methods.

For detailed information about the training system configuration, see [Training System](#2).

## Experiment Setup and Configuration

The experimental framework is designed to make it easy to configure and run experiments with different parameters and track their results. The primary configuration is handled through the default configuration dictionary.

```mermaid
graph TD
    Config["Configuration Setup"] --> |"Initialize"| WandB["Weights & Biases"]
    Config --> |"Configure"| Trainer["PPO Trainer"]
    Config --> |"Set up"| Env["JSS Environment"]
    Trainer --> |"Produces"| Results["Training Results"]
    Results --> |"Logged to"| WandB
    Results --> |"Custom Metrics"| Metrics["Makespan & Performance Metrics"]
    Metrics --> |"Logged to"| WandB
```

### Configuration Parameters

The system comes with a default configuration in `main.py` that can be adjusted for different experimental needs:

| Parameter Category | Key Parameters | Purpose |
|-------------------|----------------|---------|
| Environment | `env`, `instance_path` | Define which JSS problem instance to use |
| Neural Network | `layer_size`, `layer_nb` | Configure model architecture |
| PPO Algorithm | `lr`, `clip_param`, `entropy_coeff` | Control the PPO training behavior |
| Training Process | `train_batch_size`, `num_workers`, `sgd_minibatch_size` | Configure resource usage and batch sizes |
| Experiment | `time_total_s` | Set the experiment duration |

Sources: [JSS/main.py:62-102](), [JSS/default_config.py:5-41]()

## Running Experiments

To run an experiment, you can execute the `main.py` script which initializes WandB tracking, sets up the environment, and starts the training process:

```mermaid
sequenceDiagram
    participant User
    participant Script as main.py
    participant WandB as "Weights & Biases"
    participant Trainer as "PPO Trainer"
    participant Env as "JSS Environment"
    
    User->>Script: Execute main.py
    Script->>WandB: wandb.init(config=default_config)
    Script->>Trainer: Initialize PPOTrainer
    
    loop Training Process
        Trainer->>Env: Interact
        Env->>Trainer: Observations, rewards
        Trainer->>Trainer: train()
        Trainer->>Script: Return results
        Script->>WandB: Log metrics
    end
    
    Script->>User: Training complete
```

The training loop runs until the time limit is reached (defined by `time_total_s` in the stop condition). During training, results are continuously logged to WandB.

Sources: [JSS/main.py:147-156]()

## Tracking Metrics

The system tracks several important metrics during training:

1. **Makespan**: The primary performance metric for JSS problems, measured through custom callbacks
2. **Rewards**: Cumulative rewards achieved during each episode
3. **Loss metrics**: Actor loss, critic loss, and entropy values
4. **Training statistics**: Batch sizes, learning rates, etc.

### Custom Metrics

The `CustomCallbacks` class is used to capture custom metrics that aren't tracked by default in the PPO implementation:

```python
def on_episode_end(self, worker, base_env, policies, episode, **kwargs):
    env = base_env.get_unwrapped()[0]
    if env.last_time_step != float('inf'):
        episode.custom_metrics['make_span'] = env.last_time_step
```

This callback captures the makespan (final completion time) at the end of each episode and adds it to the metrics logged to WandB.

Sources: [JSS/CustomCallbacks.py:9-20]()

## Visualizing Results in Weights & Biases

Experiment results are automatically logged to Weights & Biases, providing a comprehensive dashboard for visualization and analysis.

```mermaid
flowchart TD
    Results["Experiment Results"] --> LoggedMetrics["Logged Metrics"]
    Results --> Config["Configuration Parameters"]
    
    LoggedMetrics --> StandardMetrics["Standard Metrics:<br>- rewards<br>- losses<br>- training stats"]
    LoggedMetrics --> CustomMetrics["Custom Metrics:<br>- makespan"]
    
    StandardMetrics --> WandB["WandB Dashboard"]
    CustomMetrics --> WandB
    Config --> WandB
    
    WandB --> Plots["Interactive Plots"]
    WandB --> Compare["Experiment Comparison"]
    WandB --> Export["Data Export"]
```

Key visualizations available in the WandB dashboard include:

1. **Learning curves**: Shows how metrics like makespan and rewards evolve during training
2. **Parameter importance**: Helps identify which hyperparameters have the most impact on performance
3. **Experiment comparison**: Allows side-by-side comparison of different runs with varied configurations

Sources: [JSS/main.py:104](), [JSS/main.py:152-153]()

## WandB Integration

The integration with Weights & Biases is handled in the `main.py` file through the following key components:

1. **Initialization**: `wandb.init(config=default_config)` initializes WandB with the configuration
2. **Result processing**: `_handle_result()` function processes training results before logging
3. **Logging**: `wandb.log(log)` sends metrics to WandB for tracking and visualization

```mermaid
classDiagram
    class WandBIntegration {
        +wandb.init()
        +_handle_result()
        +wandb.log()
    }
    
    class TrainingResults {
        +metrics
        +config_updates
    }
    
    class ResultProcessor {
        +_handle_result()
        -_exclude_results
        -_config_results
    }
    
    WandBIntegration --> TrainingResults: processes
    WandBIntegration --> ResultProcessor: uses
```

The `_handle_result` function separates metrics that should be logged from configuration updates, ensuring clean and organized experiment tracking.

Sources: [JSS/main.py:38-58](), [JSS/main.py:151-153]()

## Comparing Methods

The experimental framework allows for comparing different approaches to the JSS problem:

1. **RL approach**: The PPO agent with masked actions
2. **Constraint Programming**: Implemented in CP.py (mentioned in overview)
3. **Dispatching Rules**: Traditional heuristics like FIFO and MWTR

To compare these methods, you can:

1. Run each method on the same instance sets
2. Log results to WandB with appropriate method tags
3. Compare the makespan achieved by each method

## Running Experiments with Different Configurations

To experiment with different hyperparameters or model architectures:

1. Modify the configuration parameters in `main.py` or create a new configuration dictionary
2. Update the WandB initialization with the new configuration
3. Run the experiment and compare results with previous runs in the WandB dashboard

### Key Parameters to Experiment With

| Parameter | Purpose | Suggested Values to Try |
|-----------|---------|-------------------------|
| `layer_size` | Size of hidden layers | 128, 256, 512, 1024 |
| `layer_nb` | Number of hidden layers | 1, 2, 3, 4 |
| `lr` | Learning rate | 1e-3 to 1e-5 |
| `clip_param` | PPO clipping parameter | 0.1, 0.2, 0.3 |
| `entropy_coeff` | Entropy coefficient | 1e-3 to 1e-5 |

Sources: [JSS/main.py:62-102](), [JSS/default_config.py:5-41]()

## Best Practices for Experiments

1. **Use consistent instance sets**: When comparing approaches, use the same set of JSS instances
2. **Run multiple seeds**: To account for randomness, run experiments with different random seeds
3. **Track resource usage**: Monitor training time and resource consumption alongside performance metrics
4. **Save best models**: Export models that achieve the best performance for later use
5. **Document experiment parameters**: Keep clear records of configuration changes for each experiment

By following these practices and utilizing the WandB integration, you can effectively run experiments, track results, and draw meaningful conclusions about the performance of different approaches to the JSS problem.