<!-- source: DeepWiki mcp.deepwiki.com · repo carpedm20/deep-rl-tensorflow · page 7 Monitoring and Statistics · fetched 2026-12-07 -->

# Monitoring and Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/statistic.py](agents/statistic.py)

</details>



The monitoring and statistics system provides comprehensive tracking of training progress, performance metrics, and model management for the deep reinforcement learning framework. This system handles real-time performance monitoring, TensorBoard integration for visualization, automatic model checkpointing based on performance improvements, and detailed logging of training metrics.

For information about the training infrastructure that uses these statistics, see [Training Infrastructure](#3.4). For details about the overall agent system that generates the metrics being tracked, see [Agent System](#3.1).

## System Architecture

The statistics system is implemented through the `Statistic` class in [agents/statistic.py](), which serves as the central hub for all monitoring activities during training.

### Statistic Class Architecture

```mermaid
graph TD
    StatisticClass["Statistic"]
    StatisticClass --> Initialization["__init__()"]
    StatisticClass --> StepTracking["on_step()"]
    StatisticClass --> ModelMgmt["save_model() / load_model()"]
    StatisticClass --> TensorBoard["inject_summary()"]
    StatisticClass --> StateReset["reset()"]
    
    Initialization --> TFVariables["t_op, t_add_op"]
    Initialization --> Saver["tf.train.Saver"]
    Initialization --> Writer["tf.summary.FileWriter"]
    Initialization --> Placeholders["summary_placeholders"]
    Initialization --> SummaryOps["summary_ops"]
    
    StepTracking --> MetricAccumulation["Accumulate metrics"]
    StepTracking --> PeriodicReporting["Periodic reporting"]
    StepTracking --> ModelSaving["Conditional model saving"]
    
    ModelMgmt --> Checkpoints["Model checkpoints"]
    TensorBoard --> LogsDirectory["./logs/model_dir"]
    
    StateReset --> CounterReset["Reset counters"]
    StateReset --> ListClear["Clear metric lists"]
```

Sources: [agents/statistic.py:5-141]()

### Metrics Tracking System

The statistics system tracks both scalar metrics and histogram data across multiple categories:

```mermaid
graph LR
    MetricsSystem["Metrics Tracking System"]
    
    MetricsSystem --> ScalarMetrics["Scalar Metrics"]
    MetricsSystem --> HistogramMetrics["Histogram Metrics"]
    
    ScalarMetrics --> AverageMetrics["average/reward<br/>average/loss<br/>average/q"]
    ScalarMetrics --> EpisodeMetrics["episode/max_reward<br/>episode/min_reward<br/>episode/avg_reward<br/>episode/num_of_game"]
    ScalarMetrics --> TrainingMetrics["training/learning_rate<br/>training/epsilon"]
    
    HistogramMetrics --> ActionDistribution["episode/actions"]
    HistogramMetrics --> RewardDistribution["episode/rewards"]
    
    AverageMetrics --> TensorBoardScalar["tf.summary.scalar"]
    EpisodeMetrics --> TensorBoardScalar
    TrainingMetrics --> TensorBoardScalar
    
    ActionDistribution --> TensorBoardHist["tf.summary.histogram"]
    RewardDistribution --> TensorBoardHist
```

Sources: [agents/statistic.py:23-40]()

## Initialization and Configuration

The `Statistic` class initializes with several key parameters that control its behavior:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `sess` | TensorFlow Session | TensorFlow session for operations |
| `t_test` | int | Interval for periodic testing and reporting |
| `t_learn_start` | int | Time step when learning begins |
| `model_dir` | string | Directory for saving model checkpoints |
| `variables` | list | TensorFlow variables to include in checkpoints |
| `max_to_keep` | int | Maximum number of checkpoints to retain |

The initialization process [agents/statistic.py:6-41]() sets up:

- **Time tracking**: Creates TensorFlow variables `t_op` and `t_add_op` for step counting
- **Model persistence**: Initializes `tf.train.Saver` with all specified variables plus the time counter
- **TensorBoard integration**: Creates `tf.summary.FileWriter` pointing to `./logs/{model_dir}`
- **Summary operations**: Sets up placeholders and summary operations for all tracked metrics

## Real-time Metrics Collection

The core monitoring functionality is implemented in the `on_step()` method [agents/statistic.py:53-111](), which is called for each training step:

### Step-by-step Processing

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Statistic as "Statistic.on_step()"
    participant Accumulator as "Metric Accumulator"
    participant Reporter as "Periodic Reporter"
    participant TensorBoard as "TensorBoard Writer"
    participant ModelSaver as "Model Saver"
    
    Agent->>Statistic: "on_step(t, action, reward, terminal, ep, q, loss, is_update, learning_rate_op)"
    
    alt "t >= t_learn_start"
        Statistic->>Accumulator: "Accumulate Q-values and actions"
        Statistic->>Accumulator: "Add to total_loss and total_reward"
        
        alt "terminal == True"
            Statistic->>Accumulator: "Increment num_game"
            Statistic->>Accumulator: "Store ep_reward"
            Statistic->>Accumulator: "Reset ep_reward = 0"
        else
            Statistic->>Accumulator: "Add reward to ep_reward"
        end
        
        alt "is_update == True"
            Statistic->>Accumulator: "Increment update_count"
        end
        
        alt "t % t_test == t_test - 1 and update_count != 0"
            Statistic->>Reporter: "Calculate averages"
            Statistic->>Reporter: "Print progress report"
            
            alt "avg_ep_reward >= max_avg_ep_reward * 0.9"
                Statistic->>ModelSaver: "save_model(t)"
                Statistic->>Accumulator: "Update max_avg_ep_reward"
            end
            
            Statistic->>TensorBoard: "inject_summary(metrics, t)"
            Statistic->>Accumulator: "reset()"
        end
    end
    
    Statistic->>Statistic: "t_add_op.eval()"
```

Sources: [agents/statistic.py:53-111]()

### Metric Calculations

The system calculates several derived metrics during periodic reporting:

| Metric | Calculation | Purpose |
|--------|-------------|---------|
| `avg_q` | `np.mean(total_q)` | Average Q-value predictions |
| `avg_loss` | `total_loss / update_count` | Average training loss |
| `avg_reward` | `total_reward / t_test` | Average reward per step |
| `avg_ep_reward` | `np.mean(ep_rewards)` | Average episode reward |
| `max_ep_reward` | `np.max(ep_rewards)` | Best episode performance |
| `min_ep_reward` | `np.min(ep_rewards)` | Worst episode performance |

## TensorBoard Integration

The statistics system provides comprehensive TensorBoard integration through the `inject_summary()` method [agents/statistic.py:112-118]():

### Summary Generation Process

```mermaid
graph TD
    MetricDict["tag_dict<br/>{metric_name: value}"]
    MetricDict --> SummaryPlaceholders["summary_placeholders[tag]"]
    MetricDict --> SummaryOps["summary_ops[tag]"]
    
    SummaryPlaceholders --> SessionRun["sess.run()"]
    SummaryOps --> SessionRun
    
    SessionRun --> SummaryStrings["summary_str_lists"]
    SummaryStrings --> Writer["writer.add_summary()"]
    
    Writer --> LogsDirectory["./logs/{model_dir}"]
    LogsDirectory --> TensorBoardUI["TensorBoard Visualization"]
```

Sources: [agents/statistic.py:112-118](), [agents/statistic.py:20-40]()

The TensorBoard logs are written to `./logs/{model_dir}` and include:

- **Scalar summaries**: All average metrics, episode statistics, and training parameters
- **Histogram summaries**: Action distributions and reward histories
- **Graph visualization**: Complete TensorFlow computation graph

## Model Checkpointing System

The statistics system implements intelligent model checkpointing based on performance improvements:

### Checkpoint Trigger Logic

The system saves checkpoints when the average episode reward meets the improvement threshold [agents/statistic.py:87-92]():

```python
if self.max_avg_ep_reward * 0.9 <= avg_ep_reward:
    self.save_model(t)
    self.max_avg_ep_reward = max(self.max_avg_ep_reward, avg_ep_reward)
```

This ensures that only models showing significant improvement (within 90% of the best performance) are saved, preventing excessive disk usage while preserving high-performing models.

### Model Persistence Operations

```mermaid
graph LR
    SaveModel["save_model(t)"]
    LoadModel["load_model()"]
    
    SaveModel --> CheckDirectory["Check/create model_dir"]
    SaveModel --> SaveOperation["saver.save(sess, model_dir, global_step=t)"]
    
    LoadModel --> CheckpointState["tf.train.get_checkpoint_state()"]
    CheckpointState --> RestoreOperation["saver.restore(sess, fname)"]
    
    SaveOperation --> CheckpointFiles["Model checkpoint files"]
    RestoreOperation --> LoadedModel["Restored model state"]
    
    CheckpointFiles --> ModelDirectory["model_dir/"]
    LoadedModel --> ContinuedTraining["Resume training"]
```

Sources: [agents/statistic.py:122-141]()

### Checkpoint Management

The system maintains up to `max_to_keep` checkpoint files (default 20) through the TensorFlow Saver configuration [agents/statistic.py:19](). This automatic cleanup prevents unlimited disk usage while preserving recent high-performing models.

## State Management and Reset

The statistics system maintains internal state that gets reset periodically to ensure accurate metric calculation:

### Tracked State Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `num_game` | int | Count of completed episodes |
| `update_count` | int | Number of parameter updates |
| `ep_reward` | float | Current episode reward accumulator |
| `total_loss` | float | Accumulated training loss |
| `total_reward` | float | Accumulated step rewards |
| `actions` | list | Action history for histogram |
| `total_q` | list | Q-value history for averaging |
| `ep_rewards` | list | Completed episode rewards |

The `reset()` method [agents/statistic.py:43-52]() clears these accumulators after each reporting period, ensuring that statistics reflect performance over discrete time windows rather than cumulative values.

## Integration with Training Loop

The statistics system integrates seamlessly with the training process through the agent's training loop. The `on_step()` method receives comprehensive information about each training step, including actions taken, rewards received, Q-values predicted, losses computed, and learning parameters.

This design allows the statistics system to provide real-time monitoring without requiring modifications to the core training logic, making it a non-intrusive but comprehensive monitoring solution.

Sources: [agents/statistic.py:1-141]()

---

