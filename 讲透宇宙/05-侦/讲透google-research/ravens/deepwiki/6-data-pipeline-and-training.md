<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/ravens · page 6 Data Pipeline and Training · fetched 2026-11-24 -->

# Data Pipeline and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ravens/demos.py](ravens/demos.py)
- [ravens/plot.py](ravens/plot.py)
- [ravens/test.py](ravens/test.py)

</details>



This document covers the complete data pipeline in Ravens, from oracle demonstration collection through model training to evaluation and visualization. The pipeline transforms expert demonstrations into trained agents capable of robotic manipulation.

For information about the learning agents themselves, see [Learning Agents](#4). For details about specific manipulation tasks, see [Manipulation Tasks](#5). For oracle demonstration mechanics within tasks, see [Task Framework](#2.2).

## Data Pipeline Architecture

The Ravens data pipeline follows a standard supervised learning workflow where oracle agents generate expert demonstrations that are used to train neural network agents.

```mermaid
graph TD
    subgraph "Data Collection"
        A[demos.py] --> B["Environment + Task"]
        B --> C["Oracle Agent"]
        C --> D["Dataset Storage"]
    end
    
    subgraph "Training Process"
        D --> E["train.py"]
        E --> F["Agent Training"]
        F --> G["Model Checkpoints"]
    end
    
    subgraph "Evaluation"
        G --> H["test.py"]
        H --> I["Performance Metrics"]
        I --> J["plot.py"]
        J --> K["Visualization"]
    end
    
    subgraph "Configuration"
        L["Task Selection"] --> A
        M["Agent Selection"] --> E
        N["Hyperparameters"] --> E
    end
    
    L --> H
    M --> H
```

**Sources:** [ravens/demos.py:1-96](), [ravens/test.py:1-120](), [ravens/plot.py:1-72]()

## Demo Collection System

The `demos.py` script orchestrates the collection of expert demonstrations using oracle agents. This process generates the training data required for all learning agents.

### Core Collection Process

The demo collection system initializes an environment-task pair and uses the task's oracle agent to generate demonstrations:

```mermaid
sequenceDiagram
    participant D as "demos.py"
    participant E as "Environment"
    participant T as "Task"
    participant O as "Oracle Agent"
    participant DS as "Dataset"
    
    D->>E: "Initialize env_cls"
    D->>T: "tasks.names[task_name]"
    D->>T: "task.oracle(env)"
    D->>DS: "Dataset(data_dir)"
    
    loop "n episodes"
        D->>E: "env.reset()"
        D->>O: "agent.act(obs, info)"
        O->>D: "return action"
        D->>E: "env.step(action)"
        E->>D: "obs, reward, done, info"
        D->>DS: "dataset.add(seed, episode)"
    end
```

**Sources:** [ravens/demos.py:43-93]()

### Key Configuration Parameters

The demo collection process accepts several important parameters that control data generation:

| Parameter | Purpose | Default | Location |
|-----------|---------|---------|----------|
| `task` | Specifies which manipulation task to collect demos for | 'towers-of-hanoi' | [ravens/demos.py:34]() |
| `mode` | Train or test data collection | 'train' | [ravens/demos.py:35]() |
| `n` | Number of demonstration episodes to collect | 1000 | [ravens/demos.py:36]() |
| `continuous` | Whether to use continuous action space | False | [ravens/demos.py:37]() |
| `steps_per_seg` | Steps per trajectory segment for continuous mode | 3 | [ravens/demos.py:38]() |

### Seed Management and Data Quality

The system implements a deterministic seeding strategy where train seeds are even and test seeds are odd, ensuring reproducible data splits:

```python
# Train seeds are even and test seeds are odd
seed = dataset.max_seed
if seed < 0:
    seed = -1 if (task.mode == 'test') else -2
```

Only successful demonstrations (total reward > 0.99) are saved to the dataset, ensuring high-quality training data.

**Sources:** [ravens/demos.py:59-92]()

## Training Process

While the actual training script (`train.py`) is not provided in the analyzed files, the training process can be inferred from the testing infrastructure and agent architecture. Training involves loading the collected demonstrations and using them to train neural network agents through supervised learning.

### Environment and Agent Initialization

The training process follows a similar initialization pattern to demo collection and testing:

```mermaid
graph LR
    A["Task Selection"] --> B["tasks.names[task_name]"]
    C["Agent Selection"] --> D["agents.names[agent_name]"]
    E["Dataset Loading"] --> F["Dataset(data_dir)"]
    
    B --> G["Training Loop"]
    D --> G
    F --> G
    G --> H["Model Checkpoints"]
```

**Sources:** [ravens/test.py:67-80]()

## Testing and Evaluation

The `test.py` script evaluates trained agents on test episodes, measuring task completion rates and success metrics.

### Test Environment Setup

The testing system configures GPU usage and initializes the evaluation environment:

```python
# Configure which GPU to use
cfg = tf.config.experimental
gpus = cfg.list_physical_devices('GPU')
if not gpus:
    print('No GPUs detected. Running with CPU.')
else:
    cfg.set_visible_devices(gpus[FLAGS.gpu], 'GPU')
```

### Evaluation Loop

The core evaluation process loads test episodes and measures agent performance:

```mermaid
graph TD
    A["Load Test Dataset"] --> B["For Each Episode"]
    B --> C["Extract Goal State"]
    C --> D["Reset Environment"]
    D --> E["Agent Acts"]
    E --> F["Environment Steps"]
    F --> G{"Task Complete?"}
    G -->|No| E
    G -->|Yes| H["Record Results"]
    H --> I["Save Performance Metrics"]
```

The system loads each test episode, extracts the goal state from the final transition, and measures whether the agent can successfully complete the task within the maximum step limit.

**Sources:** [ravens/test.py:89-115]()

### Performance Metrics

Test results are saved as tuples containing total reward and final environment info, providing comprehensive performance data for analysis.

**Sources:** [ravens/test.py:109-115]()

## Results Visualization

The `plot.py` script processes test results and generates performance visualizations showing agent learning curves.

### Data Processing Pipeline

The visualization system processes result files and computes performance statistics:

```mermaid
graph LR
    A["Load Result Files"] --> B["Extract Rewards"]
    B --> C["Compute Mean/Std"]
    C --> D["Sort by Training Steps"]
    D --> E["Generate Plot"]
    E --> F["Save Visualization"]
```

### Performance Analysis

The plotting system computes success rates and confidence intervals across multiple test episodes:

```python
for reward, _ in data:
    rewards.append(reward)
score = np.mean(rewards)
std = np.std(rewards)
```

Results are displayed both in console output and as saved plot images showing learning curves over training steps.

**Sources:** [ravens/plot.py:41-68]()

## Complete Data Pipeline Flow

The following diagram shows the complete end-to-end data pipeline from demonstration collection to performance visualization:

```mermaid
sequenceDiagram
    participant User as "User/Researcher"
    participant Demos as "demos.py"
    participant Train as "train.py"  
    participant Test as "test.py"
    participant Plot as "plot.py"
    participant Dataset as "Dataset Storage"
    
    User->>Demos: "Collect demonstrations"
    Demos->>Dataset: "Save oracle episodes"
    
    User->>Train: "Train agent on demos"
    Train->>Dataset: "Load training data"
    Train->>Dataset: "Save model checkpoints"
    
    User->>Test: "Evaluate trained agent"
    Test->>Dataset: "Load test episodes"
    Test->>Dataset: "Load model checkpoint"
    Test->>Dataset: "Save test results"
    
    User->>Plot: "Visualize performance"
    Plot->>Dataset: "Load test results"
    Plot->>User: "Generate learning curves"
```

This pipeline enables researchers to systematically collect expert data, train learning agents, evaluate their performance, and analyze results across different tasks and algorithms.

**Sources:** [ravens/demos.py:1-96](), [ravens/test.py:1-120](), [ravens/plot.py:1-72]()

---

