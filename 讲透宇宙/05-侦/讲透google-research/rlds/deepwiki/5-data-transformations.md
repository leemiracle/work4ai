<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rlds · page 5 Data Transformations · fetched 2026-11-24 -->

# Data Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/transformations.md](docs/transformations.md)
- [rlds/transformations/__init__.py](rlds/transformations/__init__.py)

</details>



## Purpose and Scope

This page provides an overview of the RLDS transformation system, which offers a comprehensive library of functions for processing, manipulating, and analyzing datasets of RL episodes and steps. The transformation system is designed to work efficiently with `tf.data.Dataset` pipelines and supports common RL data processing patterns.

This page covers the general architecture, design principles, and usage patterns of the transformation system. For detailed documentation of specific transformation categories, see:
- [Nested Operations](#5.1) - Processing hierarchical episode/step structures
- [Batching and Windowing](#5.2) - Creating transitions and trajectories
- [Dataset Operations](#5.3) - Concatenation, truncation, and shape utilities
- [Statistics and Analysis](#5.4) - Computing dataset statistics
- [Alignment Operations](#5.5) - Reordering data fields within steps

For practical examples demonstrating transformation usage in real RL workflows, see [Practical Examples](#8).

**Sources:** [rlds/transformations/__init__.py:1-48](), [docs/transformations.md:1-104]()

## Overview

The RLDS transformation system provides functions that operate on `tf.data.Dataset` objects containing episodes and steps. All transformations are designed to:

1. **Preserve RLDS structure conventions** - Maintain the Episode/Step data model
2. **Optimize performance** - Use TensorFlow best practices for data pipeline efficiency
3. **Compose naturally** - Allow chaining multiple transformations together
4. **Handle nested structures** - Work with both flat steps datasets and hierarchical episodes datasets

Transformations are pure functions that take datasets as input and return transformed datasets as output. They do not modify the input dataset in place.

**Sources:** [docs/transformations.md:1-14]()

## Transformation Module Architecture

The transformation system is organized into specialized modules, each handling a specific category of operations. All public functions are exported through `rlds.transformations`.

```mermaid
graph TB
    subgraph "rlds.transformations Package"
        Init["__init__.py<br/>Public API Exports"]
        
        NestedOps["nested_ops.py"]
        FlexBatch["flexible_batch.py"]
        ShapeOps["shape_ops.py"]
        DatasetConcat["dataset_concat.py"]
        DatasetStats["dataset_stats.py"]
        DatasetTrunc["dataset_truncate.py"]
        Alignment["alignment.py"]
        Pattern["pattern.py"]
    end
    
    subgraph "Nested Operations Module"
        MapNested["map_nested_steps()"]
        ApplyNested["apply_nested_steps()"]
        MapSteps["map_steps()"]
        EpisodeLen["episode_length()"]
        SumNested["sum_nested_steps()"]
        SumDataset["sum_dataset()"]
        FinalStep["final_step()"]
    end
    
    subgraph "Batching Module"
        Batch["batch()"]
        AutoTune["BATCH_AUTO_TUNE"]
    end
    
    subgraph "Shape Operations Module"
        ZerosSpec["zeros_from_spec()"]
        UniformSpec["uniform_from_spec()"]
        ZeroDataset["zero_dataset_like()"]
    end
    
    subgraph "Concatenation Module"
        Concat["concatenate()"]
        ConcatTerm["concat_if_terminal()"]
    end
    
    subgraph "Statistics Module"
        MeanStd["mean_and_std()"]
        SarMask["sar_fields_mask()"]
    end
    
    subgraph "Truncation Module"
        TruncCond["truncate_after_condition()"]
    end
    
    subgraph "Alignment Module"
        ShiftKeys["shift_keys()"]
        AddAlign["add_alignment_to_step()"]
        AlignType["AlignmentType"]
    end
    
    subgraph "Pattern Operations Module"
        PatternMap["pattern_map()"]
        PatternTrans["pattern_map_from_transform()"]
        StepSpec["step_spec()"]
    end
    
    NestedOps --> MapNested
    NestedOps --> ApplyNested
    NestedOps --> MapSteps
    NestedOps --> EpisodeLen
    NestedOps --> SumNested
    NestedOps --> SumDataset
    NestedOps --> FinalStep
    
    FlexBatch --> Batch
    FlexBatch --> AutoTune
    
    ShapeOps --> ZerosSpec
    ShapeOps --> UniformSpec
    ShapeOps --> ZeroDataset
    
    DatasetConcat --> Concat
    DatasetConcat --> ConcatTerm
    
    DatasetStats --> MeanStd
    DatasetStats --> SarMask
    
    DatasetTrunc --> TruncCond
    
    Alignment --> ShiftKeys
    Alignment --> AddAlign
    Alignment --> AlignType
    
    Pattern --> PatternMap
    Pattern --> PatternTrans
    Pattern --> StepSpec
    
    Init --> NestedOps
    Init --> FlexBatch
    Init --> ShapeOps
    Init --> DatasetConcat
    Init --> DatasetStats
    Init --> DatasetTrunc
    Init --> Alignment
    Init --> Pattern
```

**Transformation Module Organization**

| Module | Functions | Purpose |
|--------|-----------|---------|
| `nested_ops.py` | `map_nested_steps`, `apply_nested_steps`, `map_steps`, `episode_length`, `sum_nested_steps`, `sum_dataset`, `final_step` | Process hierarchical episode/step structures at different granularities |
| `flexible_batch.py` | `batch`, `BATCH_AUTO_TUNE` | Create batches with configurable window sizes and overlaps, with automatic performance tuning |
| `shape_ops.py` | `zeros_from_spec`, `uniform_from_spec`, `zero_dataset_like` | Initialize tensors and datasets with specific shapes and values |
| `dataset_concat.py` | `concatenate`, `concat_if_terminal` | Merge multiple datasets of steps, handling field mismatches |
| `dataset_stats.py` | `mean_and_std`, `sar_fields_mask` | Compute statistics across datasets for normalization and analysis |
| `dataset_truncate.py` | `truncate_after_condition` | Conditionally truncate datasets based on step properties |
| `alignment.py` | `shift_keys`, `add_alignment_to_step`, `AlignmentType` | Reorder fields within steps (e.g., SAR to RSA conversion) |
| `pattern.py` | `pattern_map`, `pattern_map_from_transform`, `step_spec` | Apply Reverb patterns to create complex transition structures |

**Sources:** [rlds/transformations/__init__.py:1-48](), [docs/transformations.md:1-104]()

## Data Flow and Transformation Types

Transformations operate on two primary dataset structures and can convert between them. Understanding these structures is essential for selecting the appropriate transformation.

```mermaid
graph LR
    subgraph "Input Dataset Types"
        Episodes["Episodes Dataset<br/>tf.data.Dataset[Episode]<br/>{steps: Dataset[Step], ...}"]
        Steps["Steps Dataset<br/>tf.data.Dataset[Step]<br/>{obs, action, reward, ...}"]
    end
    
    subgraph "Structure Transformations"
        Flatten["Not provided<br/>(use .flat_map())"]
        MapNested["map_nested_steps()<br/>Transform each step"]
        ApplyNested["apply_nested_steps()<br/>Transform steps dataset"]
        MapSteps["map_steps()<br/>Transform each step"]
        Batch["batch()<br/>Create windows"]
    end
    
    subgraph "Analysis Transformations"
        EpLen["episode_length()<br/>Count steps per episode"]
        SumNested["sum_nested_steps()<br/>Sum across episodes"]
        SumDataset["sum_dataset()<br/>Sum steps in episode"]
        FinalStep["final_step()<br/>Get last step"]
        Stats["mean_and_std()<br/>Compute statistics"]
    end
    
    subgraph "Modification Transformations"
        Concat["concatenate()<br/>Merge datasets"]
        ConcatTerm["concat_if_terminal()<br/>Conditional merge"]
        Trunc["truncate_after_condition()<br/>Cut at condition"]
        Shift["shift_keys()<br/>Reorder fields"]
        AddAlign["add_alignment_to_step()<br/>Add alignment label"]
    end
    
    subgraph "Pattern Transformations"
        PatMap["pattern_map()<br/>Apply Reverb pattern"]
        PatTrans["pattern_map_from_transform()<br/>Custom pattern"]
    end
    
    subgraph "Output Dataset Types"
        OutEpisodes["Episodes Dataset"]
        OutSteps["Steps Dataset"]
        OutTransitions["Transitions Dataset<br/>Batched steps"]
        OutMetrics["Scalar Metrics<br/>Statistics"]
    end
    
    Episodes --> MapNested
    Episodes --> ApplyNested
    Episodes --> EpLen
    Episodes --> SumNested
    Episodes --> Stats
    
    Steps --> MapSteps
    Steps --> Batch
    Steps --> SumDataset
    Steps --> FinalStep
    Steps --> Concat
    Steps --> ConcatTerm
    Steps --> Trunc
    Steps --> Shift
    Steps --> AddAlign
    
    Episodes --> Flatten
    Flatten --> Steps
    
    MapNested --> OutEpisodes
    ApplyNested --> OutEpisodes
    
    MapSteps --> OutSteps
    Concat --> OutSteps
    ConcatTerm --> OutSteps
    Trunc --> OutSteps
    Shift --> OutSteps
    AddAlign --> OutSteps
    
    Batch --> PatMap
    Batch --> PatTrans
    PatMap --> OutTransitions
    PatTrans --> OutTransitions
    
    EpLen --> OutMetrics
    SumNested --> OutMetrics
    SumDataset --> OutMetrics
    FinalStep --> OutMetrics
    Stats --> OutMetrics
```

**Transformation Categories by Data Flow**

| Category | Input | Output | Use Case |
|----------|-------|--------|----------|
| **Structure Transformations** | Episodes or Steps | Episodes or Steps (different structure) | Change dataset organization (flatten, batch, map) |
| **Analysis Transformations** | Episodes or Steps | Scalars or Metrics | Extract information without modifying data (length, sum, statistics) |
| **Modification Transformations** | Steps | Steps (modified) | Change step content or dataset structure (concat, truncate, shift) |
| **Pattern Transformations** | Batched Steps | Transitions/Trajectories | Create complex structures for RL algorithms (SARS', overlapping trajectories) |

**Sources:** [rlds/transformations/__init__.py:18-47](), [docs/transformations.md:16-95]()

## Working with Episodes vs Steps Datasets

The RLDS data model distinguishes between two dataset types, and transformations are designed to work with each appropriately.

### Episodes Dataset

An **Episodes Dataset** is a `tf.data.Dataset` where each element is an Episode dictionary containing:
- A nested `steps` field that is itself a `tf.data.Dataset` of Step dictionaries
- Optional episode-level metadata (e.g., `episode_id`, `agent_id`)

**Transformations for Episodes Datasets:**
- `map_nested_steps()` - Apply a function to each individual step across all episodes
- `apply_nested_steps()` - Apply a function to the entire steps dataset within each episode
- `episode_length()` - Compute the number of steps in each episode
- `sum_nested_steps()` - Sum values across all steps in all episodes
- `mean_and_std()` - Compute statistics across all episodes

### Steps Dataset

A **Steps Dataset** is a flat `tf.data.Dataset` where each element is a Step dictionary containing:
- Standard RL fields: `observation`, `action`, `reward`, `is_terminal`, `is_first`, etc.
- No nested structure

**Transformations for Steps Datasets:**
- `map_steps()` - Apply a function to each step
- `batch()` - Create windows/batches of consecutive steps
- `concatenate()` - Merge two steps datasets
- `concat_if_terminal()` - Conditionally merge based on terminal state
- `truncate_after_condition()` - Cut dataset after a condition is met
- `shift_keys()` - Reorder fields (e.g., SAR to RSA)
- `sum_dataset()` - Sum values across steps in a single episode
- `final_step()` - Extract the last step

To convert from Episodes to Steps, use TensorFlow's `flat_map()`:
```python
steps_dataset = episodes_dataset.flat_map(lambda episode: episode['steps'])
```

**Sources:** [rlds/transformations/__init__.py:33-39](), [docs/transformations.md:33-59]()

## Transformation Composition Patterns

Transformations are designed to compose naturally, enabling complex data processing pipelines. Here are common composition patterns used in RL workflows.

```mermaid
graph TB
    subgraph "Pattern 1: Episode-to-Transition Pipeline"
        E1["Episodes Dataset<br/>from TFDS"]
        F1["Flatten to Steps<br/>.flat_map()"]
        B1["Batch Steps<br/>batch(size=2)"]
        P1["Apply Pattern<br/>pattern_map()"]
        T1["Transitions Dataset<br/>{s, a, r, s', d}"]
        
        E1 --> F1
        F1 --> B1
        B1 --> P1
        P1 --> T1
    end
    
    subgraph "Pattern 2: Normalization Pipeline"
        E2["Episodes Dataset"]
        S2["Compute Statistics<br/>mean_and_std()"]
        M2["Apply Normalization<br/>map_nested_steps()"]
        E2_out["Normalized Episodes"]
        
        E2 --> S2
        E2 --> M2
        S2 -.->|"statistics"| M2
        M2 --> E2_out
    end
    
    subgraph "Pattern 3: Absorbing State Pipeline"
        E3["Episodes Dataset"]
        F3["Flatten to Steps<br/>.flat_map()"]
        A3["Create Absorbing Step<br/>zeros_from_spec()"]
        C3["Add if Terminal<br/>concat_if_terminal()"]
        S3["Modified Steps"]
        
        E3 --> F3
        F3 --> C3
        A3 -.->|"absorbing step"| C3
        C3 --> S3
    end
    
    subgraph "Pattern 4: Alignment Change Pipeline"
        Eps["Episodes Dataset<br/>(SAR aligned)"]
        MapN["map_nested_steps()<br/>shift_keys(+1)"]
        Apply["apply_nested_steps()<br/>add_alignment_to_step()"]
        Out["Episodes Dataset<br/>(RSA aligned, labeled)"]
        
        Eps --> MapN
        MapN --> Apply
        Apply --> Out
    end
```

**Common Composition Patterns**

| Pattern | Steps | Use Case |
|---------|-------|----------|
| **Episode to Transitions** | 1. Flatten episodes to steps<br/>2. Batch steps with overlap<br/>3. Apply Reverb pattern | Create (s, a, r, s', done) tuples for offline RL |
| **Normalization** | 1. Compute mean/std across dataset<br/>2. Apply normalization to each step | Normalize observations/actions for training |
| **Absorbing States** | 1. Flatten episodes to steps<br/>2. Create zero-initialized absorbing step<br/>3. Conditionally append after terminal steps | Add absorbing states for learning from demonstrations |
| **Alignment Change** | 1. Shift keys within each step<br/>2. Add alignment label to steps | Convert between SAR and RSA alignments |
| **Episode Filtering** | 1. Compute episode metric (e.g., return)<br/>2. Filter episodes based on metric<br/>3. Process filtered dataset | Select high-performing episodes for training |

**Sources:** [docs/transformations.md:16-95]()

## Performance Considerations

The RLDS transformation system is designed with performance in mind, following TensorFlow data pipeline best practices.

### Automatic Performance Tuning

The `batch()` function supports automatic batch size tuning using the `BATCH_AUTO_TUNE` constant:

```python
import rlds

# Automatically determine optimal batch size
batched_dataset = rlds.transformations.batch(
    steps_dataset, 
    size=rlds.transformations.BATCH_AUTO_TUNE
)
```

This uses `tf.data.AUTOTUNE` internally to optimize throughput based on available system resources.

### Transformation Ordering

For optimal performance, order transformations to:

1. **Filter early** - Remove unwanted data before expensive operations
2. **Map before batch** - Element-wise transformations are more efficient before batching
3. **Batch before heavy computation** - Vectorized operations are faster on batches
4. **Use nested operations appropriately** - `map_nested_steps()` is optimized for hierarchical structures

### Nested Dataset Operations

When working with episodes datasets, prefer:
- `map_nested_steps()` for per-step transformations (automatically parallelized)
- `apply_nested_steps()` for dataset-level transformations (e.g., shuffling, batching)

Both functions are optimized to maintain efficient pipeline execution.

**Sources:** [rlds/transformations/__init__.py:30-31](), [docs/transformations.md:1-6]()

## Integration with RLDS Data Model

All transformations respect the RLDS data model conventions defined in `rlds.rlds_types` (see [Data Structures](#3.1)):

| Convention | How Transformations Respect It |
|------------|--------------------------------|
| **Episode Structure** | `map_nested_steps()` and `apply_nested_steps()` preserve episode boundaries and metadata |
| **Step Fields** | `concatenate()` handles field mismatches by zero-initializing missing fields |
| **Terminal States** | `concat_if_terminal()` checks `is_terminal` to decide whether to append data |
| **First States** | Pattern operations use `is_first` to correctly structure transitions |
| **Discount** | Transformations preserve `discount` field for proper return computation |

### Field Handling in Transformations

Different transformations handle dataset fields differently:

- **Preserve all fields**: `map_steps()`, `map_nested_steps()`, `shift_keys()`
- **Add fields**: `add_alignment_to_step()` adds alignment label
- **Subset fields**: `mean_and_std()` operates only on specified fields
- **Zero-initialize missing**: `concatenate()` adds missing fields with zeros
- **Create new structure**: `pattern_map()` reorganizes fields into transitions

**Sources:** [rlds/transformations/__init__.py:18-47](), [docs/transformations.md:60-95]()

## Usage Examples

### Basic Step Transformation

Transform each step in a flat steps dataset:

```python
import rlds

# Apply a transformation to each step
def add_next_observation(step):
  # User-defined transformation
  step['next_obs'] = compute_next(step)
  return step

transformed_steps = rlds.transformations.map_steps(
    steps_dataset, 
    add_next_observation
)
```

### Nested Episode Transformation

Transform steps within each episode:

```python
# Apply transformation to each step across all episodes
def normalize_observation(step):
  step['observation'] = (step['observation'] - mean) / std
  return step

normalized_episodes = rlds.transformations.map_nested_steps(
    episodes_dataset,
    normalize_observation
)
```

### Computing Episode Statistics

Calculate accumulated reward for each episode:

```python
# Sum rewards across each episode
episode_returns = episodes_dataset.map(
    lambda episode: rlds.transformations.sum_dataset(
        episode['steps'], 
        lambda step: step['reward']
    )
)
```

### Creating Transitions

Convert episodes to (s, a, r, s', done) transitions:

```python
# Flatten episodes to steps
steps = episodes_dataset.flat_map(lambda ep: ep['steps'])

# Batch consecutive steps with overlap
batched = rlds.transformations.batch(steps, size=2, shift=1)

# Apply pattern to create transitions
transitions = rlds.transformations.pattern_map(
    batched,
    pattern=['observation', 'action', 'reward', 
             'observation', 'is_terminal']
)
```

**Sources:** [docs/transformations.md:16-95]()

## Related Pages

For detailed documentation on specific transformation categories:
- [Nested Operations](#5.1) - Full documentation of `map_nested_steps`, `apply_nested_steps`, etc.
- [Batching and Windowing](#5.2) - Detailed batching options and transition creation
- [Dataset Operations](#5.3) - Concatenation, truncation, and shape utilities
- [Statistics and Analysis](#5.4) - Computing means, standard deviations, and masks
- [Alignment Operations](#5.5) - SAR/RSA conversion and alignment labeling

For practical examples in real RL workflows:
- [Learning from Demonstrations](#8.1) - Using transformations for LfD pipelines
- [Offline Reinforcement Learning](#8.2) - Transformations for offline RL setup

For understanding the underlying data structures:
- [Data Structures](#3.1) - Episode and Step definitions
- [Metadata Standards](#3.2) - Standard metadata fields used by transformations

**Sources:** [rlds/transformations/__init__.py:1-48](), [docs/transformations.md:1-104]()

---

