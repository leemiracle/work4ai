<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rlds · page 8 Practical Examples · fetched 2026-11-24 -->

# Practical Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlds/examples/rlds_examples.ipynb](rlds/examples/rlds_examples.ipynb)
- [rlds/examples/rlds_tutorial.ipynb](rlds/examples/rlds_tutorial.ipynb)

</details>



This page demonstrates common use cases for RLDS in reinforcement learning workflows. Each example shows a complete pipeline from loading data to preparing it for training, using actual RLDS transformations and patterns.

For basic dataset operations and transformations, see [Data Transformations](#5). For information about creating new RLDS datasets, see [Creating Datasets](#4).

## Overview of Example Workflows

RLDS supports three primary use cases in offline reinforcement learning:

| Use Case | Key Operations | Typical Dataset Format |
|----------|---------------|----------------------|
| Learning from Demonstrations | Transition generation, absorbing states, trajectory batching | Expert episodes with full trajectories |
| Offline RL | Return computation, trajectory sampling, value estimation | Mixed-quality episodes with varying returns |
| Dataset Processing | Format conversion, statistics computation, data filtering | Existing RL datasets (D4RL, RLU, etc.) |

The following sections provide end-to-end examples for each scenario.

---

## Example 1: Learning from Demonstrations Pipeline

### Use Case Description

Behavioral cloning and imitation learning require converting expert demonstrations into state-action pairs or short trajectories. This example shows how to:
1. Load demonstration data from TFDS
2. Create transitions (s, a, s') tuples
3. Add absorbing states for episodic tasks
4. Batch data for neural network training

### Data Flow Diagram

```mermaid
graph LR
    A["TFDS Episodes"] --> B["rlds.transformations.flatten"]
    B --> C["Steps Dataset"]
    C --> D["batch(2, drop_remainder=False)"]
    D --> E["Transitions (s,a,s')"]
    E --> F["concat_if_terminal"]
    F --> G["Training Batches<br/>with Absorbing States"]
```

### Implementation Pattern

**Step 1: Load and Flatten Episodes**

```python
import tensorflow_datasets as tfds
import rlds

# Load expert demonstrations
dataset = tfds.load('d4rl_mujoco_halfcheetah/v2-expert', split='train')

# Convert episodes to flat steps
steps_dataset = dataset.flat_map(lambda episode: episode[rlds.STEPS])
```

The `flat_map` operation converts the nested episode structure into a sequential stream of steps, discarding episode boundaries.

**Step 2: Create Transitions**

Transitions require consecutive steps `(s_t, a_t, r_t, s_{t+1})`. Use batching to create overlapping windows:

```python
# Create overlapping pairs of consecutive steps
transitions = steps_dataset.batch(2, drop_remainder=False)

def create_transition(batch):
    """Convert batch of 2 consecutive steps into (s, a, r, s') format."""
    return {
        'observation': batch['observation'][0],
        'action': batch['action'][0],
        'reward': batch['reward'][0],
        'next_observation': batch['observation'][1],
        'discount': batch['discount'][0],
        'is_terminal': batch['is_last'][0]
    }

transitions = transitions.map(create_transition)
```

**Step 3: Add Absorbing States**

For episodic tasks, add absorbing states after terminal states to improve value function learning:

```python
# Add absorbing states using rlds.transformations.concat_if_terminal
absorbing_dataset = rlds.transformations.concat_if_terminal(
    dataset=transitions,
    step_spec=transitions.element_spec
)
```

The `concat_if_terminal` function appends a synthetic absorbing state after each terminal transition, helping algorithms learn proper terminal value estimates.

Sources: [rlds/examples/rlds_tutorial.ipynb:173-300](), [rlds/transformations/dataset_concat.py]()

### Transition Format Details

```mermaid
graph TB
    subgraph "Original Steps"
        S1["Step t:<br/>{obs, action, reward}"]
        S2["Step t+1:<br/>{obs, action, reward}"]
        S3["Step t+2 (terminal):<br/>{obs, action, reward}"]
    end
    
    subgraph "Generated Transitions"
        T1["Transition 1:<br/>{s_t, a_t, r_t, s_t+1}"]
        T2["Transition 2:<br/>{s_t+1, a_t+1, r_t+1, s_t+2}"]
        T3["Terminal Transition:<br/>{s_t+2, a_t+2, r_t+2, absorbing}"]
    end
    
    S1 --> T1
    S2 --> T1
    S2 --> T2
    S3 --> T2
    S3 --> T3
```

### Complete Pipeline Code Structure

```python
def prepare_demonstration_dataset(dataset_name, batch_size=256):
    """Complete pipeline for behavioral cloning from demonstrations."""
    
    # 1. Load dataset
    dataset = tfds.load(dataset_name, split='train')
    
    # 2. Flatten to steps
    steps = dataset.flat_map(lambda ep: ep[rlds.STEPS])
    
    # 3. Create transitions (2 consecutive steps)
    transitions = steps.batch(2, drop_remainder=False).map(create_transition)
    
    # 4. Add absorbing states
    with_absorbing = rlds.transformations.concat_if_terminal(
        transitions, 
        step_spec=transitions.element_spec
    )
    
    # 5. Batch for training
    training_data = with_absorbing.batch(batch_size)
    
    # 6. Prefetch for performance
    training_data = training_data.prefetch(tf.data.AUTOTUNE)
    
    return training_data
```

Sources: [rlds/transformations/dataset_concat.py](), [rlds/transformations/__init__.py]()

---

## Example 2: Offline Reinforcement Learning Dataset Preparation

### Use Case Description

Offline RL algorithms (CQL, IQL, etc.) require computing returns, filtering trajectories by quality, and sampling trajectory segments. This example demonstrates:
1. Loading mixed-quality episodes
2. Computing returns and advantages
3. Computing dataset statistics
4. Creating fixed-length trajectory windows

### Architecture Overview

```mermaid
graph TB
    A["TFDS Dataset<br/>d4rl_mujoco_walker2d"] --> B["Filter Episodes<br/>by Return"]
    B --> C["Compute Statistics<br/>mean_and_std"]
    C --> D["Add Return Labels<br/>map_nested_steps"]
    D --> E["Create Windows<br/>flexible_batch"]
    E --> F["Training Batches<br/>Trajectories of length N"]
```

### Computing Episode Returns

**Step 1: Calculate Returns for Each Episode**

```python
import tensorflow_datasets as tfds
import rlds
import tensorflow as tf

# Load offline RL dataset
dataset = tfds.load('d4rl_mujoco_walker2d/v2-medium', split='train')

def compute_episode_return(episode):
    """Compute sum of rewards for an episode."""
    steps = episode[rlds.STEPS]
    
    # Sum all rewards in the episode
    total_return = steps.reduce(
        tf.constant(0.0),
        lambda acc, step: acc + step['reward']
    )
    
    # Add return as episode metadata
    episode['episode_return'] = total_return
    return episode

# Compute returns for all episodes
dataset_with_returns = dataset.map(compute_episode_return)
```

**Step 2: Filter by Quality**

```python
# Keep only episodes with return above median
def filter_high_quality(episode):
    """Filter episodes based on return threshold."""
    return episode['episode_return'] > median_return

filtered_dataset = dataset_with_returns.filter(filter_high_quality)
```

Sources: [rlds/transformations/nested_ops.py]()

### Computing Dataset Statistics

RLDS provides utilities for computing mean and standard deviation across datasets:

```python
# Compute statistics for normalization
stats = rlds.transformations.mean_and_std(
    dataset=filtered_dataset,
    fields=['observation', 'action']
)

# stats contains: {'observation': {'mean': ..., 'std': ...}, 'action': {...}}
```

The `mean_and_std` function processes the entire dataset and returns statistics for specified fields, useful for normalizing inputs to neural networks.

Sources: [rlds/transformations/dataset_stats.py]()

### Creating Trajectory Windows

**Fixed-Length Trajectory Sampling**

```python
# Flatten episodes to steps
steps_dataset = filtered_dataset.flat_map(lambda ep: ep[rlds.STEPS])

# Create overlapping trajectory windows of length 10
trajectory_length = 10
trajectories = rlds.transformations.flexible_batch(
    dataset=steps_dataset,
    batch_size=trajectory_length,
    drop_remainder=True
)

# Each element now contains 10 consecutive steps
```

The `flexible_batch` transformation creates sliding windows with automatic performance tuning.

Sources: [rlds/transformations/flexible_batch.py]()

### Trajectory Windowing Visualization

```mermaid
graph LR
    subgraph "Episode Steps"
        S1["s_0"] --> S2["s_1"]
        S2 --> S3["s_2"]
        S3 --> S4["s_3"]
        S4 --> S5["s_4"]
        S5 --> S6["s_5"]
    end
    
    subgraph "Trajectory Windows (length=3)"
        W1["Window 1:<br/>[s_0, s_1, s_2]"]
        W2["Window 2:<br/>[s_1, s_2, s_3]"]
        W3["Window 3:<br/>[s_2, s_3, s_4]"]
    end
    
    S1 -.-> W1
    S2 -.-> W2
    S3 -.-> W3
```

### Computing Advantages and Returns

For value-based methods, compute discounted returns:

```python
def compute_returns(episode, gamma=0.99):
    """Add return-to-go for each step in episode."""
    steps = episode[rlds.STEPS]
    
    # Convert to list for reverse iteration
    steps_list = list(steps.as_numpy_iterator())
    
    # Compute returns backwards
    returns = []
    g = 0.0
    for step in reversed(steps_list):
        g = step['reward'] + gamma * g
        returns.append(g)
    returns.reverse()
    
    # Add returns to steps
    def add_return(step, return_value):
        step['return'] = return_value
        return step
    
    # Use map_nested_steps to add returns
    return episode

# Apply to dataset
dataset_with_returns = dataset.map(
    lambda ep: compute_returns(ep, gamma=0.99)
)
```

Sources: [rlds/transformations/nested_ops.py]()

### Complete Offline RL Pipeline

```python
def prepare_offline_rl_dataset(
    dataset_name,
    trajectory_length=10,
    min_return_percentile=25,
    gamma=0.99
):
    """Complete pipeline for offline RL training."""
    
    # 1. Load dataset
    dataset = tfds.load(dataset_name, split='train')
    
    # 2. Compute episode returns
    dataset = dataset.map(lambda ep: compute_episode_return(ep))
    
    # 3. Filter low-quality episodes
    return_threshold = compute_percentile(dataset, min_return_percentile)
    dataset = dataset.filter(lambda ep: ep['episode_return'] > return_threshold)
    
    # 4. Compute normalization statistics
    stats = rlds.transformations.mean_and_std(
        dataset=dataset,
        fields=['observation', 'action']
    )
    
    # 5. Add return-to-go for each step
    dataset = dataset.map(lambda ep: compute_returns(ep, gamma))
    
    # 6. Flatten and create trajectory windows
    steps = dataset.flat_map(lambda ep: ep[rlds.STEPS])
    trajectories = rlds.transformations.flexible_batch(
        steps, 
        batch_size=trajectory_length
    )
    
    # 7. Normalize observations and actions
    trajectories = trajectories.map(
        lambda traj: normalize_trajectory(traj, stats)
    )
    
    return trajectories, stats
```

Sources: [rlds/transformations/flexible_batch.py](), [rlds/transformations/dataset_stats.py](), [rlds/transformations/nested_ops.py]()

---

## Example 3: Working with Existing Datasets

### Use Case Description

RLDS integrates with existing RL dataset collections like D4RL and RL Unplugged. This example shows how to:
1. Load datasets from TFDS catalog
2. Inspect dataset structure
3. Apply standard preprocessing
4. Convert between different alignments (SAR vs RSA)

### Available Dataset Collections

```mermaid
graph TB
    TFDS["TFDS Catalog"] --> D4RL["D4RL Datasets<br/>d4rl_mujoco_*<br/>d4rl_antmaze_*"]
    TFDS --> RLU["RL Unplugged<br/>rlu_atari_*<br/>rlu_dmlab_*"]
    TFDS --> RLDS_Native["RLDS Datasets<br/>Custom datasets"]
    
    D4RL --> Mujoco["Locomotion Tasks<br/>halfcheetah, walker2d, etc."]
    D4RL --> AntMaze["Navigation Tasks<br/>antmaze-*"]
    
    RLU --> Atari["Atari Games<br/>Pong, Breakout, etc."]
    RLU --> DMlab["DeepMind Lab<br/>3D navigation"]
```

### Loading and Inspecting Datasets

**Step 1: Load D4RL Dataset**

```python
import tensorflow_datasets as tfds
import rlds

# Available D4RL datasets
dataset_variants = [
    'd4rl_mujoco_halfcheetah/v2-medium',
    'd4rl_mujoco_walker2d/v2-medium-expert',
    'd4rl_antmaze/umaze-v0'
]

# Load a specific variant
dataset = tfds.load(
    'd4rl_mujoco_walker2d/v2-medium',
    split='train[:100]'  # First 100 episodes
)
```

**Step 2: Inspect Dataset Structure**

```python
# Examine episode structure
for episode in dataset.take(1):
    print("Episode metadata:", {k: v for k, v in episode.items() if k != rlds.STEPS})
    
    # Examine steps
    steps = episode[rlds.STEPS]
    print("Step spec:", steps.element_spec)
    
    # Count steps in episode
    step_count = rlds.transformations.episode_length(episode)
    print(f"Episode length: {step_count}")
```

The output shows the episode structure defined in [rlds_types.py]():

```
Episode metadata: {}
Step spec: {
    'action': TensorSpec(shape=(6,), dtype=tf.float32),
    'discount': TensorSpec(shape=(), dtype=tf.float32),
    'is_first': TensorSpec(shape=(), dtype=tf.bool),
    'is_last': TensorSpec(shape=(), dtype=tf.bool),
    'is_terminal': TensorSpec(shape=(), dtype=tf.bool),
    'observation': TensorSpec(shape=(17,), dtype=tf.float32),
    'reward': TensorSpec(shape=(), dtype=tf.float32)
}
```

Sources: [rlds/examples/rlds_tutorial.ipynb:122-216](), [rlds_types.py]()

### Dataset Comparison Table

| Dataset Collection | Environment Type | Episode Length | Observation Space | Action Space |
|-------------------|------------------|----------------|-------------------|--------------|
| D4RL MuJoCo | Continuous control | 1000 steps | 11-17 dimensional | 3-6 dimensional |
| D4RL AntMaze | Navigation | Variable | 29 dimensional | 8 dimensional |
| RLU Atari | Discrete control | Variable | 84x84x4 images | 18 discrete actions |
| RLU DMlab | 3D navigation | Variable | 72x96x3 images | Variable discrete |

### Alignment Conversion

RLDS stores data in SAR (State-Action-Reward) alignment by default, where each step contains:
- Current observation (s_t)
- Action taken (a_t)
- Reward received (r_t)

Some algorithms require RSA (Reward-State-Action) alignment where reward r_{t-1} is paired with observation s_t.

**Converting SAR to RSA:**

```python
# Convert from SAR to RSA alignment
def convert_to_rsa(dataset):
    """Shift reward field to align with next state."""
    steps = dataset.flat_map(lambda ep: ep[rlds.STEPS])
    
    # Use shift_keys to change alignment
    rsa_steps = rlds.transformations.shift_keys(
        dataset=steps,
        keys=['reward'],
        forward=True
    )
    
    return rsa_steps
```

The `shift_keys` function shifts specified fields forward or backward in time to change alignment.

Sources: [rlds/transformations/alignment.py]()

### Alignment Visualization

```mermaid
graph TB
    subgraph "SAR Alignment (Default)"
        SAR1["Step t:<br/>obs_t, action_t, reward_t"]
        SAR2["Step t+1:<br/>obs_t+1, action_t+1, reward_t+1"]
    end
    
    subgraph "RSA Alignment (After shift_keys)"
        RSA1["Step t:<br/>reward_t-1, obs_t, action_t"]
        RSA2["Step t+1:<br/>reward_t, obs_t+1, action_t+1"]
    end
    
    SAR1 -.->|shift_keys| RSA1
    SAR2 -.->|shift_keys| RSA2
```

### Processing RL Unplugged Atari

Atari datasets have image observations requiring different preprocessing:

```python
import tensorflow as tf

# Load RL Unplugged Atari dataset
dataset = tfds.load('rlu_atari/Pong_run_1', split='train')

def preprocess_atari_step(step):
    """Preprocess Atari observations and actions."""
    # Observations are already preprocessed as 84x84x4
    obs = step['observation']
    
    # Normalize pixel values to [0, 1]
    obs = tf.cast(obs, tf.float32) / 255.0
    
    # One-hot encode discrete actions
    action = tf.one_hot(step['action'], depth=18)
    
    return {
        'observation': obs,
        'action': action,
        'reward': step['reward'],
        'discount': step['discount'],
        'is_terminal': step['is_terminal']
    }

# Apply preprocessing
steps = dataset.flat_map(lambda ep: ep[rlds.STEPS])
preprocessed = steps.map(preprocess_atari_step)
```

Sources: [rlds/examples/rlds_tutorial.ipynb]()

### Computing Dataset Statistics Across Collections

**Computing Mean Return per Dataset:**

```python
def analyze_dataset_quality(dataset_name):
    """Compute quality metrics for a dataset."""
    dataset = tfds.load(dataset_name, split='train')
    
    # Compute episode returns
    returns = []
    for episode in dataset:
        episode_return = 0.0
        for step in episode[rlds.STEPS]:
            episode_return += step['reward'].numpy()
        returns.append(episode_return)
    
    # Compute statistics
    import numpy as np
    stats = {
        'num_episodes': len(returns),
        'mean_return': np.mean(returns),
        'std_return': np.std(returns),
        'min_return': np.min(returns),
        'max_return': np.max(returns)
    }
    
    return stats

# Analyze multiple datasets
datasets = [
    'd4rl_mujoco_halfcheetah/v2-medium',
    'd4rl_mujoco_halfcheetah/v2-expert',
    'd4rl_mujoco_halfcheetah/v2-random'
]

for dataset_name in datasets:
    stats = analyze_dataset_quality(dataset_name)
    print(f"{dataset_name}:")
    print(f"  Episodes: {stats['num_episodes']}")
    print(f"  Mean return: {stats['mean_return']:.2f} ± {stats['std_return']:.2f}")
    print(f"  Range: [{stats['min_return']:.2f}, {stats['max_return']:.2f}]")
```

### Combining Multiple Datasets

**Merging Different Dataset Splits:**

```python
# Combine multiple dataset variants
datasets = [
    tfds.load('d4rl_mujoco_walker2d/v2-medium', split='train'),
    tfds.load('d4rl_mujoco_walker2d/v2-medium-expert', split='train')
]

# Concatenate using tf.data
combined = datasets[0]
for ds in datasets[1:]:
    combined = combined.concatenate(ds)

# Or use rlds.transformations.concatenate for more control
combined = rlds.transformations.concatenate(
    datasets=datasets,
    pad_steps=True  # Pad episodes to same length if needed
)
```

The `concatenate` function intelligently combines datasets with potentially different schemas.

Sources: [rlds/transformations/dataset_concat.py]()

### Complete Multi-Dataset Processing Pipeline

```python
def create_mixed_quality_dataset(dataset_names, weights=None):
    """Create training dataset from multiple sources with sampling weights."""
    
    if weights is None:
        weights = [1.0] * len(dataset_names)
    
    # Load all datasets
    datasets = []
    for name in dataset_names:
        ds = tfds.load(name, split='train')
        datasets.append(ds)
    
    # Sample with weights
    choice_dataset = tf.data.Dataset.range(len(datasets)).repeat()
    choice_dataset = choice_dataset.map(
        lambda i: tf.random.categorical([weights], 1)[0, 0]
    )
    
    # Create sampling dataset
    def sample_from_datasets(idx):
        """Sample from appropriate dataset based on idx."""
        return datasets[idx].take(1)
    
    mixed_dataset = choice_dataset.flat_map(sample_from_datasets)
    
    return mixed_dataset

# Example: Mix medium and expert data with 3:1 ratio
dataset = create_mixed_quality_dataset(
    dataset_names=[
        'd4rl_mujoco_halfcheetah/v2-medium',
        'd4rl_mujoco_halfcheetah/v2-expert'
    ],
    weights=[3.0, 1.0]
)
```

Sources: [rlds/examples/rlds_tutorial.ipynb]()

---

## Performance Considerations

### Prefetching and Caching

All RLDS pipelines should use TensorFlow's performance optimization features:

```python
# Basic optimization
dataset = dataset.prefetch(tf.data.AUTOTUNE)

# Cache small datasets in memory
dataset = dataset.cache()

# Interleave episode loading for parallelism
dataset = dataset.interleave(
    lambda ep: ep,
    cycle_length=4,
    num_parallel_calls=tf.data.AUTOTUNE
)
```

### Batch Size Selection

| Use Case | Recommended Batch Size | Rationale |
|----------|----------------------|-----------|
| Behavioral Cloning | 256-512 transitions | Large batches stabilize supervised learning |
| Offline RL (CQL, IQL) | 256 transitions | Balance between computation and sample efficiency |
| Trajectory-based (Decision Transformer) | 32-64 trajectories | Memory constraints with long sequences |

### Pipeline Optimization Example

```python
def optimized_pipeline(dataset, batch_size=256):
    """Apply standard performance optimizations."""
    
    # 1. Shuffle episodes (if dataset fits in memory)
    dataset = dataset.shuffle(buffer_size=1000)
    
    # 2. Flatten to steps with parallel processing
    dataset = dataset.interleave(
        lambda ep: ep[rlds.STEPS],
        cycle_length=4,
        num_parallel_calls=tf.data.AUTOTUNE
    )
    
    # 3. Cache preprocessed steps
    dataset = dataset.cache()
    
    # 4. Shuffle steps
    dataset = dataset.shuffle(buffer_size=10000)
    
    # 5. Batch
    dataset = dataset.batch(batch_size)
    
    # 6. Prefetch
    dataset = dataset.prefetch(tf.data.AUTOTUNE)
    
    return dataset
```

Sources: [rlds/examples/rlds_tutorial.ipynb:232-233]()

---

## Summary of Key Patterns

| Pattern | Primary Functions | Use Case |
|---------|------------------|----------|
| Flatten episodes | `flat_map(lambda ep: ep[rlds.STEPS])` | Convert to steps dataset |
| Create transitions | `batch(2).map(create_transition)` | (s, a, s') tuples for value learning |
| Add absorbing states | `rlds.transformations.concat_if_terminal` | Terminal state handling |
| Trajectory windows | `rlds.transformations.flexible_batch` | Sequence models (transformers) |
| Compute statistics | `rlds.transformations.mean_and_std` | Normalization parameters |
| Change alignment | `rlds.transformations.shift_keys` | SAR ↔ RSA conversion |
| Filter episodes | `dataset.filter(predicate)` | Quality filtering |

Sources: [rlds/transformations/__init__.py](), [rlds/transformations/nested_ops.py](), [rlds/transformations/flexible_batch.py](), [rlds/transformations/dataset_concat.py](), [rlds/transformations/dataset_stats.py](), [rlds/transformations/alignment.py]()

---

