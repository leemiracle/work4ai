<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rlds · page 7 Advanced Topics · fetched 2026-11-24 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/images/rlds.png](docs/images/rlds.png)
- [docs/transformations.md](docs/transformations.md)

</details>



This page covers advanced usage patterns and optimization techniques for RLDS datasets. These topics are intended for users who are already familiar with the core concepts and basic transformations.

**Scope**: This page focuses on two advanced areas: (1) integration with Reverb for complex pattern-based data structures, and (2) performance optimization strategies for production pipelines. For basic data transformation operations, see [Data Transformations](#5). For TFDS integration details, see [TFDS Integration](#6).

## Overview

RLDS provides advanced capabilities beyond basic episode and step processing:

- **Reverb Pattern Integration**: Generate complex multi-step structures (transitions, trajectories) using DeepMind's Reverb pattern matching system
- **Performance Optimization**: Techniques for scaling RLDS pipelines to handle large datasets efficiently in production environments

These capabilities are essential for:
- Offline RL algorithms requiring specific temporal structures
- Production training pipelines with throughput requirements
- Multi-process training scenarios with shared datasets
- Memory-constrained environments

---

## Reverb Pattern Integration

### Overview

Reverb is DeepMind's replay buffer system that provides pattern-based data structures. RLDS integrates with Reverb to allow users to define complex temporal patterns (e.g., overlapping trajectories, n-step transitions) declaratively.

**Key Concept**: Rather than manually writing loops to construct transitions or trajectories from steps, Reverb patterns allow you to specify the desired structure declaratively, and RLDS applies the pattern efficiently across the dataset.

### Pattern Operations

The RLDS transformations library provides two main functions for Reverb integration:

```mermaid
graph TB
    subgraph "Input"
        StepsDS["Steps Dataset<br/>(flat steps)"]
        BatchedSteps["Batched Steps<br/>(from batch())"]
    end
    
    subgraph "Pattern Definition Layer"
        UserTransform["User-Defined Transform<br/>(Python function)"]
        ReverbPattern["Reverb Pattern<br/>(reverb.structured_writer.pattern())"]
    end
    
    subgraph "Pattern Application Functions"
        PatternMapTransform["pattern_map_from_transform()<br/>rlds/transformations/pattern.py:58-88"]
        PatternMap["pattern_map()<br/>rlds/transformations/pattern.py:91-120"]
    end
    
    subgraph "Output"
        Transitions["Transitions Dataset<br/>(s, a, r, s')"]
        Trajectories["Trajectories Dataset<br/>(sequences of N steps)"]
    end
    
    UserTransform -->|"wraps"| PatternMapTransform
    ReverbPattern -->|"uses"| PatternMap
    
    BatchedSteps --> PatternMapTransform
    BatchedSteps --> PatternMap
    
    PatternMapTransform --> Transitions
    PatternMapTransform --> Trajectories
    PatternMap --> Transitions
    PatternMap --> Trajectories
    
    StepsDS -->|"batch() first"| BatchedSteps
```

**Pattern Application Flow in RLDS**

Sources: [rlds/transformations/pattern.py](), [docs/transformations.md:27-30]()

### Function Reference

#### `pattern_map_from_transform`

Converts a user-defined transformation function into a Reverb pattern and applies it to batched steps.

**Location**: [rlds/transformations/pattern.py:58-88]()

**Signature**:
```python
def pattern_map_from_transform(
    dataset: tf.data.Dataset,
    transform: Callable,
    pattern_fn: Optional[Callable] = None
) -> tf.data.Dataset
```

**Use Case**: When you have a Python function that describes how to construct your desired output from a window of steps. The function automatically infers the Reverb pattern from your transformation.

**Example Pattern**: Creating transitions (s, a, r, s') from consecutive steps
- Input: Batched steps where each batch contains 2 consecutive steps
- Transform: Extract observation from step[0], action from step[0], reward from step[1], next_observation from step[1]
- Output: Transition structure

#### `pattern_map`

Applies a pre-defined Reverb pattern to batched steps.

**Location**: [rlds/transformations/pattern.py:91-120]()

**Signature**:
```python
def pattern_map(
    dataset: tf.data.Dataset,
    pattern: reverb.structured_writer.pattern,
    respect_episode_boundaries: bool = True
) -> tf.data.Dataset
```

**Use Case**: When you have complex Reverb patterns already defined or need fine-grained control over the pattern structure.

**Parameters**:
- `respect_episode_boundaries`: If True, patterns do not span across episode boundaries (default behavior for RL datasets)

Sources: [rlds/transformations/pattern.py:58-120](), [docs/transformations.md:27-30]()

### Integration Architecture

```mermaid
graph TB
    subgraph "RLDS Layer"
        Episode["Episode Dataset"]
        Flatten["flatten()"]
        Steps["Steps Dataset"]
        Batch["batch()<br/>window size = pattern length"]
        BatchedSteps["Batched Steps"]
    end
    
    subgraph "Reverb Layer"
        PatternDef["reverb.structured_writer.pattern"]
        PatternWriter["Pattern Writer"]
    end
    
    subgraph "Application Layer"
        PatternMapFunc["pattern_map() or<br/>pattern_map_from_transform()"]
    end
    
    subgraph "Output Structures"
        SARTransition["SAR Transition<br/>{s, a, r}"]
        SARSTransition["SARS' Transition<br/>{s, a, r, s'}"]
        NStepTraj["N-Step Trajectory<br/>{s0, a0, r0, ..., sN}"]
        OverlapTraj["Overlapping Trajectories<br/>(sliding window)"]
    end
    
    Episode --> Flatten
    Flatten --> Steps
    Steps --> Batch
    Batch --> BatchedSteps
    
    PatternDef -->|"defines structure"| PatternWriter
    PatternWriter -->|"used by"| PatternMapFunc
    
    BatchedSteps --> PatternMapFunc
    
    PatternMapFunc --> SARTransition
    PatternMapFunc --> SARSTransition
    PatternMapFunc --> NStepTraj
    PatternMapFunc --> OverlapTraj
```

**Reverb Integration Architecture**

Sources: [rlds/transformations/pattern.py](), [rlds/transformations/flexible_batch.py](), [docs/transformations.md:18-23]()

### Common Patterns

| Pattern Type | Window Size | Use Case | Episode Boundary Handling |
|-------------|-------------|----------|---------------------------|
| **SAR Transition** | 1 | Single-step methods | N/A (single step) |
| **SARS' Transition** | 2 | Q-learning, DDPG | Stop at boundary |
| **N-Step Trajectory** | N | Multi-step RL, A3C | Stop at boundary |
| **Overlapping Trajectories** | N (sliding) | Sequence modeling | Configurable |

**Note**: When `respect_episode_boundaries=True` (default), patterns that would span multiple episodes are truncated or skipped, ensuring temporal consistency.

Sources: [rlds/transformations/pattern.py:91-120](), [README.md:22-30]()

### Pattern Creation Workflow

```mermaid
sequenceDiagram
    participant User
    participant RLDS
    participant Batch as batch()
    participant PatternMap as pattern_map()
    participant Reverb
    participant Output
    
    User->>RLDS: Load episode dataset
    RLDS->>User: Return episodes
    User->>RLDS: flatten() to steps
    RLDS->>User: Return steps dataset
    
    User->>Batch: batch(size=N, shift=M)
    Note over Batch: N = pattern length<br/>M = stride
    Batch->>User: Return batched steps
    
    User->>PatternMap: Apply pattern
    PatternMap->>Reverb: Use pattern definition
    Reverb->>PatternMap: Structure specification
    
    alt respect_episode_boundaries=True
        PatternMap->>PatternMap: Check is_last flags
        PatternMap->>PatternMap: Truncate at boundaries
    end
    
    PatternMap->>Output: Generate structured data
    Output->>User: Transitions/Trajectories
```

**Pattern Application Sequence**

Sources: [rlds/transformations/pattern.py](), [rlds/transformations/flexible_batch.py:58-165]()

### Dependencies

Reverb integration requires the optional `dm-reverb` package:

```bash
pip install rlds[tensorflow]  # Includes reverb
```

**Package Configuration**: [pip_package/setup.py]() specifies `dm-reverb` as part of the `tensorflow` extras requirement.

**Import Path**: Pattern functions are available via:
```python
import rlds
# or
from rlds.transformations import pattern_map, pattern_map_from_transform
```

Sources: [pip_package/setup.py](), [rlds/__init__.py](), [rlds/transformations/__init__.py]()

---

## Performance Optimization

### Overview

RLDS datasets built on `tf.data.Dataset` inherit TensorFlow's data pipeline optimization capabilities, but RL datasets have unique characteristics that require specific optimization strategies. This section covers production-grade performance patterns.

**Key Challenges**:
- Nested dataset structure (episodes containing step datasets)
- Variable-length episodes
- Large observation spaces (images, videos)
- Multi-reader scenarios (distributed training)

### Performance Architecture

```mermaid
graph TB
    subgraph "Data Loading Layer"
        TFDS["TFDS Files<br/>(sharded TFRecords)"]
        Builder["tfds.builder_from_directory()"]
        ReadConfig["ReadConfig<br/>parallel reads<br/>interleave settings"]
    end
    
    subgraph "Preprocessing Layer"
        Shuffle["shuffle_files=True<br/>non-deterministic reads"]
        Cache["cache()<br/>memory or disk"]
        Trans["Transformations<br/>map(), filter(), etc."]
    end
    
    subgraph "Batching Layer"
        FlexBatch["flexible_batch()<br/>auto-tuning batch size"]
        RegBatch["batch()<br/>fixed batch size"]
        Window["batch() with shift<br/>sliding windows"]
    end
    
    subgraph "Performance Optimizations"
        Prefetch["prefetch(AUTOTUNE)<br/>pipeline parallelism"]
        ParallelMap["map(num_parallel_calls=AUTOTUNE)<br/>transformation parallelism"]
        Interleave["interleave(cycle_length=N)<br/>episode parallelism"]
    end
    
    subgraph "Output"
        Training["Training Loop<br/>High throughput"]
    end
    
    TFDS --> Builder
    Builder -->|"configure"| ReadConfig
    ReadConfig --> Shuffle
    Shuffle --> Cache
    Cache --> Trans
    Trans --> Interleave
    Interleave --> FlexBatch
    Interleave --> RegBatch
    Interleave --> Window
    FlexBatch --> ParallelMap
    RegBatch --> ParallelMap
    Window --> ParallelMap
    ParallelMap --> Prefetch
    Prefetch --> Training
```

**RLDS Performance Optimization Pipeline**

Sources: [README.md:227-238](), [docs/transformations.md:1-10]()

### Memory Management

#### Problem: High Memory Usage

TFDS loads multiple dataset shards in parallel by default. For RL datasets with large episodes (e.g., long trajectories with image observations), this can cause excessive memory consumption.

#### Solution: Configure ReadConfig

```mermaid
graph LR
    subgraph "Default Behavior"
        D1["Shard 1"]
        D2["Shard 2"]
        D3["Shard 3"]
        D4["Shard N..."]
        Mem1["High Memory<br/>All shards loaded"]
        
        D1 --> Mem1
        D2 --> Mem1
        D3 --> Mem1
        D4 --> Mem1
    end
    
    subgraph "Optimized Behavior"
        O1["Shard 1"]
        O2["Shard 2"]
        Mem2["Controlled Memory<br/>Sequential loading"]
        
        O1 -->|"load one at a time"| Mem2
        O2 -.->|"load next"| Mem2
    end
```

**Memory Management Strategy**

**Configuration Location**: Pass `read_config` to [tfds.load()]() or [builder.as_dataset()]()

**Key Parameters**:
- `interleave_cycle_length`: Number of shards to interleave (reduce for lower memory)
- `interleave_block_length`: Number of consecutive elements from each shard
- `num_parallel_calls_for_interleave_files`: Parallel file reads (reduce for lower memory)

Sources: [README.md:293-297](), [docs/transformations.md]()

### Batching Strategies

#### Flexible Batch with Auto-Tuning

The `flexible_batch()` function provides automatic batch size optimization based on available resources.

**Location**: [rlds/transformations/flexible_batch.py:58-165]()

**Key Features**:
- Automatically adjusts batch size to memory constraints
- Supports sliding window operations for trajectory generation
- Handles variable-length episodes gracefully

**Comparison Table**:

| Feature | `batch()` | `flexible_batch()` |
|---------|-----------|-------------------|
| **Batch Size** | Fixed | Auto-tuned |
| **Memory Adaptation** | No | Yes |
| **Sliding Windows** | Manual setup | Built-in support |
| **Episode Boundaries** | Must handle manually | Respects boundaries |
| **Use Case** | Known constraints | Variable workloads |

#### Sliding Window Configuration

```mermaid
graph LR
    subgraph "Fixed Batch"
        F1["[s0,a0,r0]"]
        F2["[s1,a1,r1]"]
        F3["[s2,a2,r2]"]
        
        F1 -.->|"no overlap"| F2
        F2 -.->|"no overlap"| F3
    end
    
    subgraph "Sliding Window (shift=1)"
        S1["[s0,a0,s1]"]
        S2["[s1,a1,s2]"]
        S3["[s2,a2,s3]"]
        
        S1 -->|"shift 1"| S2
        S2 -->|"shift 1"| S3
    end
    
    subgraph "Sliding Window (shift=2)"
        W1["[s0,a0,a1,s2]"]
        W2["[s2,a2,a3,s4]"]
        
        W1 -->|"shift 2"| W2
    end
```

**Batching Strategies with Different Shift Parameters**

**Usage**: Call `batch(size=N, shift=M)` where:
- `size`: Window size
- `shift`: Step between windows (shift < size creates overlap)

Sources: [rlds/transformations/flexible_batch.py](), [docs/transformations.md:18-23]()

### Parallelization

#### Episode-Level Parallelism

Process multiple episodes concurrently using `interleave()`:

```mermaid
graph TB
    subgraph "Sequential Processing"
        E1["Episode 1<br/>(1000 steps)"]
        E2["Episode 2<br/>(1000 steps)"]
        E3["Episode 3<br/>(1000 steps)"]
        
        E1 --> E2
        E2 --> E3
    end
    
    subgraph "Parallel Processing with Interleave"
        P1["Episode 1"]
        P2["Episode 2"]
        P3["Episode 3"]
        
        Int["interleave()<br/>cycle_length=3<br/>block_length=100"]
        
        P1 -->|"100 steps"| Int
        P2 -->|"100 steps"| Int
        P3 -->|"100 steps"| Int
        
        Int --> Output["Interleaved Output<br/>(100 from E1, 100 from E2,<br/>100 from E3, repeat)"]
    end
```

**Episode Parallelization Pattern**

**Parameters**:
- `cycle_length`: Number of episodes to process in parallel
- `block_length`: Number of consecutive steps from each episode before switching
- `num_parallel_calls`: Degree of parallelism (use `tf.data.AUTOTUNE`)

#### Transformation Parallelism

Apply transformations in parallel using `map()` with parallel calls:

**Pattern**:
```python
dataset.map(
    transformation_fn,
    num_parallel_calls=tf.data.AUTOTUNE
)
```

**Location**: Standard `tf.data.Dataset.map()` API

**Use Cases**:
- Image preprocessing (resizing, normalization)
- Feature extraction
- Data augmentation

Sources: [README.md:227-238](), [docs/transformations.md:1-10]()

### Multi-Reader Scenarios

#### Problem Statement

Multiple training processes reading the same dataset must avoid:
1. Reading identical data (wasting computation)
2. Deterministic ordering (lack of diversity)
3. Incomplete coverage if a reader fails

#### Solution 1: Disjoint Splits

```mermaid
graph TB
    subgraph "Dataset"
        Full["Full Dataset<br/>(N episodes)"]
    end
    
    subgraph "Split Configuration"
        Full -->|"split='train[:25%]'"| R1Split["Reader 1 Split<br/>(25% of data)"]
        Full -->|"split='train[25%:50%]'"| R2Split["Reader 2 Split<br/>(25% of data)"]
        Full -->|"split='train[50%:75%]'"| R3Split["Reader 3 Split<br/>(25% of data)"]
        Full -->|"split='train[75%:]'"| R4Split["Reader 4 Split<br/>(25% of data)"]
    end
    
    subgraph "Readers"
        R1["Reader 1<br/>(Actor 1)"]
        R2["Reader 2<br/>(Actor 2)"]
        R3["Reader 3<br/>(Actor 3)"]
        R4["Reader 4<br/>(Actor 4)"]
    end
    
    R1Split --> R1
    R2Split --> R2
    R3Split --> R3
    R4Split --> R4
```

**Disjoint Split Strategy for Multi-Reader Access**

**Configuration**: Use TFDS split API when loading dataset

**Advantages**:
- No data duplication
- Deterministic coverage
- Simple to implement

**Disadvantages**:
- If a reader dies, its portion is not processed
- Must know number of readers in advance

#### Solution 2: Non-Deterministic Reads

**Configuration**: Set `shuffle_files=True` and configure `ReadConfig` for non-determinism

**Key Settings**:
- `shuffle_files=True`: Randomize shard order
- `shuffle_seed=None`: Different random seed per reader
- Non-deterministic `interleave` settings

**Advantages**:
- Dynamic reader count
- Fault tolerance (another reader may process missed data)
- No pre-configuration needed

**Disadvantages**:
- Possible data duplication
- Non-deterministic coverage

Sources: [README.md:273-290]()

### Random Step Access

#### Problem: Algorithms Requiring Random Step Order

Some offline RL algorithms operate on individual steps rather than episodes and require randomized step order for training stability.

#### Solution Pattern

```mermaid
graph TB
    subgraph "Approach 1: Shuffle Buffer"
        A1["Episode Dataset"]
        A2["flat_map to steps"]
        A3["shuffle(buffer_size)"]
        A4["Steps in random order"]
        
        A1 --> A2
        A2 --> A3
        A3 --> A4
        
        Note1["Note: Large buffer_size<br/>for true randomness<br/>(high memory)"]
        A3 -.-> Note1
    end
    
    subgraph "Approach 2: Interleaved Copies"
        B1["Dataset Copy 1<br/>(split 1)"]
        B2["Dataset Copy 2<br/>(split 2)"]
        B3["Dataset Copy N<br/>(split N)"]
        
        B4["interleave(N copies)"]
        B5["Steps from<br/>unrelated episodes"]
        
        B1 --> B4
        B2 --> B4
        B3 --> B4
        B4 --> B5
        
        Note2["Note: Each step processed N times<br/>or use disjoint splits"]
        B4 -.-> Note2
    end
```

**Random Step Access Strategies**

**Approach 1: Shuffle Buffer**
- **Method**: Use `tf.data.Dataset.shuffle(buffer_size)`
- **Pros**: Simple, true randomness with large buffer
- **Cons**: Memory intensive for perfect shuffling

**Approach 2: Interleaved Copies**
- **Method**: Interleave N dataset copies with different shuffles
- **Pros**: Steps from unrelated episodes, lower per-copy memory
- **Cons**: Duplication unless using disjoint splits

Sources: [README.md:242-270]()

### Prefetching

Always add `prefetch()` as the final operation in the pipeline:

```python
dataset = dataset.prefetch(tf.data.AUTOTUNE)
```

**Effect**: Overlaps data loading and preprocessing with model training, hiding latency.

**Location**: Standard `tf.data.Dataset` API

**Recommendation**: Use `tf.data.AUTOTUNE` to let TensorFlow determine optimal prefetch buffer size based on hardware and pipeline characteristics.

Sources: [README.md:227-238]()

### Performance Checklist

| Optimization | Implementation | Impact | Trade-off |
|-------------|----------------|--------|-----------|
| **Prefetch** | `.prefetch(AUTOTUNE)` | High | None |
| **Parallel Map** | `.map(..., num_parallel_calls=AUTOTUNE)` | High | CPU usage |
| **Shuffle Files** | `shuffle_files=True` | Medium | Non-determinism |
| **Reduce Interleave** | Lower `ReadConfig.interleave_cycle_length` | Medium | Memory vs throughput |
| **Cache** | `.cache()` | High | Memory/disk usage |
| **Flexible Batch** | Use `flexible_batch()` | Medium | Complexity |
| **Disjoint Splits** | Split API for readers | High | Fixed reader count |

Sources: [README.md:227-297](), [docs/transformations.md]()

---

## Best Practices Summary

### When to Use Reverb Patterns

- ✓ Complex multi-step structures (n-step returns, trajectories)
- ✓ Overlapping windows with configurable stride
- ✓ Need to respect episode boundaries automatically
- ✗ Simple single-step transformations (use `map_steps()` instead)
- ✗ When Reverb is not available in environment

### When to Optimize Performance

- ✓ Production training pipelines with throughput requirements
- ✓ Large datasets (>1M episodes or >100GB)
- ✓ Image/video observations (large observation spaces)
- ✓ Multi-GPU or distributed training
- ✓ Memory-constrained environments
- ⚠ Profile first before optimizing (avoid premature optimization)

### Performance Testing

Always profile your pipeline before and after optimizations:

1. Measure baseline throughput (steps/second or episodes/second)
2. Apply one optimization at a time
3. Measure impact
4. Monitor memory usage alongside throughput

**Tool**: TensorFlow Profiler and `tf.data` statistics

Sources: [README.md:225-239](), [docs/transformations.md]()

---

## Related Documentation

- For basic transformation operations, see [Data Transformations](#5)
- For batching fundamentals, see [Batching and Windowing](#5.2)
- For practical examples, see [Practical Examples](#8)
- For TFDS loading configuration, see [Loading Datasets](#6.3)

Sources: [README.md](), [docs/transformations.md](), [docs/examples.md]()

---

