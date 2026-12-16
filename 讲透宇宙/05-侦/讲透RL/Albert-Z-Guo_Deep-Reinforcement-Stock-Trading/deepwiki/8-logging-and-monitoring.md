<!-- source: DeepWiki mcp.deepwiki.com · repo Albert-Z-Guo/Deep-Reinforcement-Stock-Trading · page 8 Logging and Monitoring · fetched 2026-11-13 -->

# Logging and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [logs/DDPG_tensorboard/train/events.out.tfevents.1560200453.dhcp-10-105-231-39.wireless.northwestern.private](logs/DDPG_tensorboard/train/events.out.tfevents.1560200453.dhcp-10-105-231-39.wireless.northwestern.private)
- [logs/DQN_tensorboard/train/events.out.tfevents.1560202324.dhcp-10-105-231-39.wireless.northwestern.private](logs/DQN_tensorboard/train/events.out.tfevents.1560202324.dhcp-10-105-231-39.wireless.northwestern.private)

</details>



This document describes the logging and monitoring capabilities of the Deep Reinforcement Learning Stock Trading System. It covers TensorBoard integration, training metrics collection, log file organization, and monitoring workflows during training and evaluation phases.

For information about training procedures and configuration, see [Training System](#4). For model evaluation and performance analysis, see [Evaluation System](#5).

## TensorBoard Integration

The system integrates TensorBoard for real-time visualization of training metrics and portfolio performance. TensorBoard events are automatically generated during training and stored in organized directory structures for easy access and comparison across different models and experiments.

### Logging Architecture

```mermaid
graph TB
    subgraph "Training Process"
        TRAIN["train.py"]
        AGENTS["RL Agents<br/>DQN/DDPG/DDQN"]
        UTILS["utils.py<br/>Portfolio Management"]
    end
    
    subgraph "Metrics Collection"
        LOSS["Loss Calculations"]
        PORTFOLIO["Portfolio Values"]
        PERFORMANCE["Performance Metrics"]
    end
    
    subgraph "TensorBoard Logging"
        WRITER["TensorBoard Writer"]
        EVENTS["Event Files<br/>*.tfevents.*"]
    end
    
    subgraph "Log Storage"
        LOGDIR["logs/"]
        MODELDIR["logs/{model}_tensorboard/"]
        TRAINDIR["logs/{model}_tensorboard/train/"]
    end
    
    subgraph "Visualization"
        TB["TensorBoard UI"]
        PLOTS["Training Plots"]
        METRICS["Metric Dashboards"]
    end
    
    TRAIN --> AGENTS
    AGENTS --> LOSS
    AGENTS --> PORTFOLIO
    UTILS --> PERFORMANCE
    
    LOSS --> WRITER
    PORTFOLIO --> WRITER
    PERFORMANCE --> WRITER
    
    WRITER --> EVENTS
    EVENTS --> TRAINDIR
    TRAINDIR --> MODELDIR
    MODELDIR --> LOGDIR
    
    EVENTS --> TB
    TB --> PLOTS
    TB --> METRICS
    
    style TRAIN fill:#ff9999
    style EVENTS fill:#99ff99
    style TB fill:#99ccff
```

Sources: [logs/DQN_tensorboard/train/events.out.tfevents.1560202324.dhcp-10-105-231-39.wireless.northwestern.private:1-4020]()

### Log Directory Structure

The logging system organizes TensorBoard events in a hierarchical directory structure that separates different models and training phases:

| Directory Path | Purpose | Contents |
|----------------|---------|----------|
| `logs/` | Root logging directory | All TensorBoard logs |
| `logs/{model}_tensorboard/` | Model-specific logs | DQN, DDPG, DDQN logs |
| `logs/{model}_tensorboard/train/` | Training phase logs | Training metrics and events |
| `logs/{model}_tensorboard/train/*.tfevents.*` | TensorBoard events | Binary event files |

Sources: [logs/DQN_tensorboard/train/events.out.tfevents.1560202324.dhcp-10-105-231-39.wireless.northwestern.private:1-4020]()

## Training Metrics

The system logs comprehensive metrics during training to monitor agent performance, learning progress, and portfolio management effectiveness.

### Core Metrics Logged

```mermaid
graph TB
    subgraph "Loss Metrics"
        BATCH_LOSS["batch_loss<br/>Neural Network Loss"]
        MODEL_LOSS["Model-specific Loss<br/>DQN/DDPG/DDQN"]
    end
    
    subgraph "Portfolio Metrics"
        PORTFOLIO_VALUE["batch_portfolio value<br/>Current Portfolio Value"]
        PORTFOLIO_CHANGE["Portfolio Changes<br/>Trade Impact"]
    end
    
    subgraph "Training Progress"
        EPISODES["Episode Progress"]
        STEPS["Training Steps"]
        TIMESTAMPS["Execution Time"]
    end
    
    subgraph "TensorBoard Events"
        SCALARS["Scalar Metrics"]
        HISTOGRAMS["Weight Distributions"]
        GRAPHS["Network Graphs"]
    end
    
    BATCH_LOSS --> SCALARS
    MODEL_LOSS --> SCALARS
    PORTFOLIO_VALUE --> SCALARS
    PORTFOLIO_CHANGE --> SCALARS
    
    EPISODES --> SCALARS
    STEPS --> SCALARS
    TIMESTAMPS --> SCALARS
    
    style BATCH_LOSS fill:#ffcccc
    style PORTFOLIO_VALUE fill:#ccffcc
    style SCALARS fill:#ccccff
```

Sources: [logs/DQN_tensorboard/train/events.out.tfevents.1560202324.dhcp-10-105-231-39.wireless.northwestern.private:825-4020]()

### Metric Tracking Details

| Metric Name | Type | Frequency | Purpose |
|-------------|------|-----------|---------|
| `batch_loss` | Scalar | Per batch | Monitor neural network training loss |
| `batch_portfolio value` | Scalar | Per batch | Track portfolio value changes |
| Training steps | Counter | Continuous | Monitor training progress |
| Episode completion | Event | Per episode | Track learning episodes |

The logged metrics show training progression with values like:
- Loss values ranging from high initial values (e.g., `��F`) to lower converged values
- Portfolio values tracking from initial amounts through trading performance
- Timestamped entries enabling temporal analysis of training dynamics

Sources: [logs/DQN_tensorboard/train/events.out.tfevents.1560202324.dhcp-10-105-231-39.wireless.northwestern.private:825-4020]()

## Event File Format

TensorBoard events are stored in binary protocol buffer format with embedded metadata about the training run. Each event file contains serialized data structures representing:

### Event Structure

```mermaid
graph LR
    subgraph "TensorBoard Event File"
        HEADER["File Header<br/>TensorFlow Version<br/>Timestamp"]
        METADATA["Training Metadata<br/>Model Architecture<br/>Variable Definitions"]
        METRICS["Metric Events<br/>Scalar Values<br/>Step Numbers"]
        VARIABLES["Variable States<br/>Network Weights<br/>Optimizer State"]
    end
    
    subgraph "Event Types"
        SCALARS_E["Scalar Events<br/>Loss, Portfolio Value"]
        GRAPH_E["Graph Events<br/>Network Structure"]
        META_E["Metadata Events<br/>Variable Info"]
    end
    
    HEADER --> METADATA
    METADATA --> METRICS
    METRICS --> VARIABLES
    
    METRICS --> SCALARS_E
    METADATA --> GRAPH_E
    VARIABLES --> META_E
    
    style HEADER fill:#ffffcc
    style METRICS fill:#ccffcc
    style SCALARS_E fill:#ccccff
```

The event files contain encoded neural network definitions including layer specifications, variable assignments, and optimizer configurations that enable full reconstruction of the training state.

Sources: [logs/DQN_tensorboard/train/events.out.tfevents.1560202324.dhcp-10-105-231-39.wireless.northwestern.private:1-824]()

## Monitoring Capabilities

### Real-time Training Monitoring

The TensorBoard integration provides real-time monitoring capabilities during training:

- **Loss Convergence**: Track neural network loss reduction over training steps
- **Portfolio Performance**: Monitor trading performance and portfolio value evolution  
- **Training Stability**: Detect training instabilities or convergence issues
- **Model Comparison**: Compare performance across different RL algorithms

### Monitoring Workflow

```mermaid
flowchart TD
    START["Start Training"] --> LOG_INIT["Initialize TensorBoard Logging"]
    LOG_INIT --> TRAIN_LOOP["Training Loop"]
    
    TRAIN_LOOP --> LOG_METRICS["Log Batch Metrics<br/>Loss, Portfolio Value"]
    LOG_METRICS --> CHECK_EPISODE["Episode Complete?"]
    
    CHECK_EPISODE -->|No| TRAIN_LOOP
    CHECK_EPISODE -->|Yes| LOG_EPISODE["Log Episode Summary"]
    
    LOG_EPISODE --> SAVE_CHECKPOINT["Save Model Checkpoint"]
    SAVE_CHECKPOINT --> MORE_EPISODES["More Episodes?"]
    
    MORE_EPISODES -->|Yes| TRAIN_LOOP
    MORE_EPISODES -->|No| FINAL_LOG["Final Logging"]
    FINAL_LOG --> END["Training Complete"]
    
    subgraph "Monitoring Access"
        TB_SERVER["TensorBoard Server"]
        WEB_UI["Web Interface"]
        REAL_TIME["Real-time Graphs"]
    end
    
    LOG_METRICS --> TB_SERVER
    LOG_EPISODE --> TB_SERVER
    TB_SERVER --> WEB_UI
    WEB_UI --> REAL_TIME
    
    style START fill:#e1f5fe
    style END fill:#c8e6c9
    style LOG_METRICS fill:#fff3e0
```

Sources: [logs/DQN_tensorboard/train/events.out.tfevents.1560202324.dhcp-10-105-231-39.wireless.northwestern.private:825-4020]()

## Usage and Access

### Launching TensorBoard

To monitor training progress, launch TensorBoard pointing to the logs directory:

```bash
tensorboard --logdir=logs/
```

This command starts a web server accessible at `http://localhost:6006` providing interactive dashboards for all logged metrics.

### Monitoring Multiple Models

The directory structure supports simultaneous monitoring of different RL algorithms:

```bash
tensorboard --logdir=logs/ --reload_interval=1
```

This enables real-time comparison between DQN, DDPG, and DDQN training runs with automatic log refresh.

Sources: [logs/DQN_tensorboard/train/events.out.tfevents.1560202324.dhcp-10-105-231-39.wireless.northwestern.private:1-4020]()

---

