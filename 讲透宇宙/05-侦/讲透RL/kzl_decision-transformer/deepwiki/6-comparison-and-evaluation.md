<!-- source: DeepWiki mcp.deepwiki.com · repo kzl/decision-transformer · page 6 Comparison and Evaluation · fetched 2026-11-13 -->

# Comparison and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atari/mingpt/trainer_atari.py](atari/mingpt/trainer_atari.py)
- [atari/run_dt_atari.py](atari/run_dt_atari.py)
- [gym/decision_transformer/models/decision_transformer.py](gym/decision_transformer/models/decision_transformer.py)
- [gym/experiment.py](gym/experiment.py)

</details>



This document provides a technical comparison between the Gym and Atari implementations of Decision Transformer, along with a detailed analysis of their evaluation methodologies and performance metrics. For information about the specific architecture details of each implementation, see [Decision Transformer Architecture](#2) and the respective implementation pages ([Gym Implementation](#3) and [Atari Implementation](#4)).

## Implementation Comparison

Decision Transformer's implementation varies significantly between the OpenAI Gym and Atari environments, with key differences in model architecture, environment handling, and evaluation approaches.

### Architectural Comparison

```mermaid
flowchart LR
    subgraph "Gym Implementation"
        g_input["Input Sequence"] --> g_embed["Embeddings 
        (state, action, return, time)"]
        g_embed --> g_transformer["GPT2Model 
        Transformer"]
        g_transformer --> g_predict["Action 
        Prediction"]
    end
    
    subgraph "Atari Implementation"
        a_input["Input Sequence"] --> a_embed["Embeddings 
        (state, action, rtg, time)"]
        a_embed --> a_transformer["GPT 
        with MinGPT"]
        a_transformer --> a_predict["Action 
        Prediction"]
    end
    
    g_predict -.-> gym_eval["Gym eval_episodes"]
    a_predict -.-> atari_eval["Atari get_returns"]
```

Sources: [gym/decision_transformer/models/decision_transformer.py:11-102](), [atari/mingpt/trainer_atari.py:174-222]()

The diagram illustrates the key architectural differences between the two implementations. While both use transformer-based architectures, they differ in their embedding approaches and evaluation methodologies.

### Model Parameter Comparison

| Parameter | Gym Implementation | Atari Implementation |
|-----------|-------------------|---------------------|
| State representation | Continuous vectors | Pixel-based frames |
| Action space | Continuous | Discrete |
| Transformer type | GPT2Model variant | MinGPT implementation |
| Context length | Configurable (default varies) | Fixed at 30 |
| Return conditioning | Returns-to-go (RTG) | Target return |
| Embedding approach | Separate embeddings combined | Unified embedding |

Sources: [gym/decision_transformer/models/decision_transformer.py:17-53](), [atari/run_dt_atari.py:79-81]()

## Evaluation Methodologies

```mermaid
flowchart TD
    subgraph "Gym Evaluation Process"
        g_start["Initialize Environment"] --> g_target["Set Target Return"]
        g_target --> g_episode["Run Episode"]
        g_episode --> g_measure["Measure Return & Length"]
        g_measure --> g_stats["Calculate Statistics"]
        g_stats --> g_log["Log Results"]
    end
    
    subgraph "Atari Evaluation Process"
        a_start["Initialize Atari Env"] --> a_target["Set Game-specific Target"]
        a_target --> a_episodes["Run 10 Episodes"]
        a_episodes --> a_actions["Sample Actions"]
        a_actions --> a_avg["Calculate Average Return"]
        a_avg --> a_log["Log Results"]
    end
```

Sources: [gym/experiment.py:166-206](), [atari/mingpt/trainer_atari.py:174-222]()

### Gym Environment Evaluation

The Gym implementation evaluates models by:

1. Setting environment-specific target returns:
   - Hopper: 3600, 1800
   - HalfCheetah: 12000, 6000
   - Walker2d: 5000, 2500
   - Reacher2d: 76, 40

2. Using two evaluation functions:
   - `evaluate_episode_rtg` for Decision Transformer
   - `evaluate_episode` for Behavior Cloning

3. Calculating comprehensive metrics:
   - Mean and standard deviation of returns
   - Mean and standard deviation of episode lengths

The evaluation process creates a trainer that periodically evaluates the model throughout training, using the `eval_episodes` function:

```python
trainer = SequenceTrainer(
    model=model,
    optimizer=optimizer,
    batch_size=batch_size,
    get_batch=get_batch,
    scheduler=scheduler,
    loss_fn=lambda s_hat, a_hat, r_hat, s, a, r: torch.mean((a_hat - a)**2),
    eval_fns=[eval_episodes(tar) for tar in env_targets],
)
```

Sources: [gym/experiment.py:166-206](), [gym/experiment.py:248-256]()

### Atari Games Evaluation

The Atari implementation follows a different approach:

1. Setting game-specific target returns:
   - Breakout: 90
   - Seaquest: 1150
   - Qbert: 14000
   - Pong: 20

2. Running 10 episodes and calculating the average reward

3. Using a sampling-based approach to generate actions:
   ```python
   sampled_action = sample(self.model.module, state, 1, temperature=1.0, sample=True, actions=None, 
       rtgs=torch.tensor(rtgs, dtype=torch.long).to(self.device).unsqueeze(0).unsqueeze(-1), 
       timesteps=torch.zeros((1, 1, 1), dtype=torch.int64).to(self.device))
   ```

4. Evaluating after each training epoch (not during training)

Sources: [atari/mingpt/trainer_atari.py:157-172](), [atari/mingpt/trainer_atari.py:174-222]()

## Data Processing and Model Training

```mermaid
flowchart LR
    subgraph "Data Handling"
        direction TB
        Gym_data["D4RL Datasets"] --> Gym_process["experiment.py get_batch"]
        Atari_data["DQN Replay Buffers"] --> Atari_process["StateActionReturnDataset"]
    end
    
    subgraph "Model Training"
        direction TB
        Gym_train["SequenceTrainer/ActTrainer"] --> Gym_eval["eval_episodes"]
        Atari_train["GPT Trainer"] --> Atari_eval["get_returns"]
    end
    
    Gym_process --> Gym_train
    Atari_process --> Atari_train
    
    Gym_eval --> Results["Performance Comparison"]
    Atari_eval --> Results
```

Sources: [gym/experiment.py:118-164](), [atari/run_dt_atari.py:38-66](), [gym/experiment.py:248-256](), [atari/mingpt/trainer_atari.py:174-222]()

### Data Processing Comparison

| Aspect | Gym Implementation | Atari Implementation |
|--------|-------------------|---------------------|
| Data source | D4RL datasets (`data/{env_name}-{dataset}-v2.pkl`) | Fixed replay buffers from DQN |
| Batch creation | Dynamic batch creation via `get_batch` | Static dataset via `StateActionReturnDataset` |
| State normalization | Mean/std normalization | Pixel scaling (divide by 255) |
| Return scaling | Environment-specific scaling factors | No explicit scaling (uses raw returns) |
| Trajectory selection | Uses top percentile trajectories | Uses all trajectories from replay buffer |

Sources: [gym/experiment.py:68-117](), [atari/run_dt_atari.py:68]()

## Performance Metrics and Evaluation Results

### Evaluation Parameters

| Parameter | Gym Implementation | Atari Implementation |
|-----------|-------------------|---------------------|
| Evaluation frequency | Every training iteration | After each epoch |
| Number of episodes | Configurable (default: 100) | Fixed at 10 |
| Performance metric | Mean/std of returns and lengths | Average return over episodes |
| Target conditions | Multiple target returns per env | Single target return per game |

Sources: [gym/experiment.py:166-206](), [atari/mingpt/trainer_atari.py:174-222]()

### Training and Evaluation Flow

```mermaid
flowchart TD
    subgraph "Gym Implementation"
        g_dataset["Load D4RL Dataset"] --> g_select["Select Top Trajectories"]
        g_select --> g_model["Initialize DT/BC Model"]
        g_model --> g_train["Train using Trainer"]
        g_train --> g_eval["Evaluate with Target Returns"]
    end
    
    subgraph "Atari Implementation"
        a_buffer["Load DQN Replay Buffers"] --> a_dataset["Create Dataset"]
        a_dataset --> a_model["Initialize GPT Model"]
        a_model --> a_train["Train Epochs"]
        a_train --> a_test["Test with Target Returns"]
    end
    
    g_eval --> compare["Compare Performance"]
    a_test --> compare
```

Sources: [gym/experiment.py:26-280](), [atari/run_dt_atari.py:1-90]()

## Implementation-Specific Considerations

### Gym Implementation Strengths and Limitations

**Strengths:**
- Handles continuous state and action spaces
- Multiple evaluation target returns
- Comprehensive statistics (mean, std of returns and lengths)
- Supports comparison with Behavior Cloning baseline
- Flexible trajectory selection (percentage-based)

**Limitations:**
- Limited to environments with low-dimensional state spaces
- Requires pre-collected datasets (D4RL)

Sources: [gym/experiment.py:38-60](), [gym/experiment.py:166-206]()

### Atari Implementation Strengths and Limitations

**Strengths:**
- Handles high-dimensional visual inputs
- Integrated with Atari environment interface
- Efficient replay buffer utilization
- Direct rendering capabilities for visualization

**Limitations:**
- Fixed evaluation protocol (10 episodes)
- Limited to discrete action spaces
- Specific to Atari environment interface

Sources: [atari/mingpt/trainer_atari.py:225-312](), [atari/mingpt/trainer_atari.py:174-222]()

## Integration with Environment APIs

```mermaid
flowchart LR
    subgraph "Gym Environment Interaction"
        direction TB
        g_model["DecisionTransformer"] --> get_action["get_action Method"]
        get_action --> eval_ep["evaluate_episode_rtg"]
        eval_ep --> g_env["Gym Environment"]
        g_env --> g_metrics["Performance Metrics"]
    end
    
    subgraph "Atari Environment Interaction"
        direction TB
        a_model["GPT Model"] --> sample["sample Function"]
        sample --> get_returns["get_returns Method"]
        get_returns --> a_env["Atari Environment"]
        a_env --> a_metrics["Average Return"]
    end
```

Sources: [gym/decision_transformer/models/decision_transformer.py:103-140](), [atari/mingpt/trainer_atari.py:174-222]()

## Implementation Trade-offs

| Aspect | Gym Implementation | Atari Implementation |
|--------|-------------------|---------------------|
| Code complexity | More modular, separate components | More integrated, specialized components |
| Flexibility | Multiple model types, environments | Focused on Atari, specialized for pixels |
| Evaluation depth | Multiple metrics, statistics | Simple average return |
| Interface | Standard Gym environment API | Custom Atari environment wrapper |
| Hardware requirements | Lower (vector states) | Higher (pixel-based states) |

Sources: [gym/experiment.py:1-308](), [atari/run_dt_atari.py:1-90](), [atari/mingpt/trainer_atari.py:1-320]()

## Summary

The Decision Transformer implements two distinct evaluation approaches for Gym and Atari environments, each tailored to the specific characteristics of those environments. The Gym implementation provides more comprehensive evaluation metrics and supports continuous state/action spaces, while the Atari implementation specializes in processing visual inputs and discrete actions. Both implementations demonstrate the flexibility of the Decision Transformer framework in handling different types of reinforcement learning tasks through a sequence modeling approach.