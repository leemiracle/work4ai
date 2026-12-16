<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/batch_rl · page 5 Replay Buffer Infrastructure · fetched 2026-11-24 -->

# Replay Buffer Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py](batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py)
- [batch_rl/baselines/replay_memory/logged_replay_buffer.py](batch_rl/baselines/replay_memory/logged_replay_buffer.py)
- [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py](batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py)

</details>



## Purpose and Scope

This page provides an architectural overview of the replay buffer infrastructure in the batch_rl repository. It explains how different buffer types are organized, their inheritance relationships, and how they integrate with the data collection and offline training pipelines. 

For detailed implementation specifics of logged buffers used during data collection, see [Logged Replay Buffers](#5.1). For fixed replay buffer details used during offline training, see [Fixed Replay Buffers](#5.2).

**Sources:** batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py, batch_rl/baselines/replay_memory/logged_replay_buffer.py, batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py

---

## Architectural Overview

The replay buffer infrastructure implements a three-tier architecture that enables the separation of data collection from offline training:

| Tier | Component | Purpose | Key Feature |
|------|-----------|---------|-------------|
| **Base** | Dopamine buffers | Core sampling and storage | Circular buffer with uniform or prioritized sampling |
| **Logging** | Logged buffers | Data collection | Periodic serialization to disk when full |
| **Fixed** | Fixed buffers | Offline training | Load pre-collected data from disk |

Each tier builds upon the previous layer, with logged buffers extending Dopamine's base functionality to add persistence, and fixed buffers providing read-only access to the serialized data.

**Sources:** batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:36-170, batch_rl/baselines/replay_memory/logged_replay_buffer.py:36-89

---

## Buffer Type Hierarchy

```mermaid
graph TB
    subgraph "Dopamine Base Classes"
        OGRB["OutOfGraphReplayBuffer<br/>(dopamine.replay_memory)"]
        OGPRB["OutOfGraphPrioritizedReplayBuffer<br/>(dopamine.replay_memory)"]
    end
    
    subgraph "Logging Extensions"
        OGLRB["OutOfGraphLoggedReplayBuffer<br/>logged_replay_buffer.py:36"]
        OGLPRB["OutOfGraphLoggedPrioritizedReplayBuffer<br/>logged_prioritized_replay_buffer.py:39"]
        
        OGRB -->|"extends"| OGLRB
        OGPRB -->|"extends"| OGLPRB
    end
    
    subgraph "Fixed Replay Infrastructure"
        FRB["FixedReplayBuffer<br/>fixed_replay_buffer.py:36"]
        
        OGRB -.->|"loads and manages"| FRB
    end
    
    subgraph "TensorFlow Integration Wrappers"
        WRB["WrappedReplayBuffer<br/>(dopamine.replay_memory)"]
        WLRB["WrappedLoggedReplayBuffer<br/>logged_replay_buffer.py:93"]
        WLPRB["WrappedLoggedPrioritizedReplayBuffer<br/>logged_prioritized_replay_buffer.py:94"]
        WFRB["WrappedFixedReplayBuffer<br/>fixed_replay_buffer.py:174"]
        
        WRB -->|"extends"| WLRB
        WRB -->|"extends"| WLPRB
        WRB -->|"extends"| WFRB
        
        WLRB -->|"wraps"| OGLRB
        WLPRB -->|"wraps"| OGLPRB
        WFRB -->|"wraps"| FRB
    end
    
    subgraph "Agent Integration"
        LA["Logged Agents<br/>(baselines/agents/)"]
        FA["Fixed Replay Agents<br/>(fixed_replay/agents/)"]
        
        WLRB -.->|"used by"| LA
        WLPRB -.->|"used by"| LA
        WFRB -.->|"used by"| FA
    end
```

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:36-137, batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py:39-165, batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:36-219

---

## Base Dopamine Buffer Classes

All buffer implementations inherit from or utilize Dopamine's base replay buffer classes:

### OutOfGraphReplayBuffer

The foundation class implementing a circular buffer with uniform random sampling. Key characteristics:

- **Circular storage**: Overwrites oldest experiences when capacity is reached
- **Transition storage**: Stores observations, actions, rewards, terminals
- **Sampling**: Provides uniform random batch sampling
- **Checkpointing**: Can save/load buffer state

### OutOfGraphPrioritizedReplayBuffer

Extends `OutOfGraphReplayBuffer` with prioritized experience replay:

- **TD-error prioritization**: Samples transitions proportional to their TD-error
- **Priority management**: `set_priority()` and `get_priority()` methods
- **Importance sampling**: Weighted sampling with bias correction

These base classes are defined in the Dopamine framework and are not modified by batch_rl. All custom buffer types in this repository build upon these foundations.

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:26-27, batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py:28-29

---

## Logged Replay Buffers

Logged buffers extend Dopamine's base buffers to add automatic disk serialization during data collection. They are used by logged agents in the data collection pipeline.

### Core Classes

- `OutOfGraphLoggedReplayBuffer` [batch_rl/baselines/replay_memory/logged_replay_buffer.py:36-89]()
- `OutOfGraphLoggedPrioritizedReplayBuffer` [batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py:39-90]()

### Key Behavior

Both logged buffer types implement the same persistence pattern:

1. **Automatic logging**: When the buffer reaches capacity (add_count % capacity == capacity - 1), it automatically serializes to disk
2. **Checkpoint naming**: Files are saved with incrementing suffixes in the format `STORE_FILENAME_PREFIX.{suffix}.gz`
3. **Complete state capture**: All buffer state (observations, actions, rewards, terminals, metadata) is serialized
4. **Final buffer logging**: `log_final_buffer()` method saves partial buffer at training end

The logged buffers create the DQN Replay Dataset used for offline training. For detailed implementation information, see [Logged Replay Buffers](#5.1).

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:36-89, batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py:39-90

---

## Fixed Replay Buffers

Fixed replay buffers load and manage pre-collected replay data for batch RL. Unlike logged buffers, they provide read-only access and never interact with the environment.

### Core Class

`FixedReplayBuffer` [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:36-170]() is a composite object that manages one or more `OutOfGraphReplayBuffer` instances loaded from disk.

### Architecture Pattern

The fixed buffer uses a composition pattern rather than inheritance:

```mermaid
graph LR
    FRB["FixedReplayBuffer"]
    DS["Disk Storage<br/>(data_dir)"]
    OGRB1["OutOfGraphReplayBuffer<br/>instance 1"]
    OGRB2["OutOfGraphReplayBuffer<br/>instance 2"]
    OGRB3["OutOfGraphReplayBuffer<br/>instance N"]
    
    DS -->|"_load_buffer(suffix)"| OGRB1
    DS -->|"_load_buffer(suffix)"| OGRB2
    DS -->|"_load_buffer(suffix)"| OGRB3
    
    OGRB1 -->|"managed by"| FRB
    OGRB2 -->|"managed by"| FRB
    OGRB3 -->|"managed by"| FRB
    
    FRB -->|"sample_transition_batch()"| CLIENT["Agent"]
```

### Key Capabilities

- **Single buffer mode**: Load specific checkpoint via `replay_suffix` parameter
- **Multi-buffer mode**: Load multiple checkpoints and sample uniformly across them
- **Lazy loading**: Buffers loaded in parallel using `ThreadPoolExecutor` [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:136-147]()
- **Memory optimization**: Arrays trimmed to actual capacity [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:96]()
- **No-op mutations**: `add()`, `save()`, `load()` methods are no-ops since buffer is read-only

For detailed usage and configuration, see [Fixed Replay Buffers](#5.2).

**Sources:** batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:36-170

---

## TensorFlow Graph Integration: Wrapped Buffers

All buffer types provide wrapped variants that integrate with TensorFlow's computational graph via `tf.py_func` calls. This enables efficient GPU-accelerated training.

### Wrapping Pattern

Each buffer type has a corresponding wrapped variant:

| Base Buffer | Wrapped Variant |
|-------------|-----------------|
| `OutOfGraphLoggedReplayBuffer` | `WrappedLoggedReplayBuffer` |
| `OutOfGraphLoggedPrioritizedReplayBuffer` | `WrappedLoggedPrioritizedReplayBuffer` |
| `FixedReplayBuffer` | `WrappedFixedReplayBuffer` |

### Implementation Structure

```mermaid
graph TB
    subgraph "TensorFlow Graph"
        TFOps["TensorFlow Operations"]
        TFPyFunc["tf.py_func calls"]
    end
    
    subgraph "Wrapped Buffer Layer"
        WLRB["WrappedLoggedReplayBuffer<br/>logged_replay_buffer.py:93"]
        WFRB["WrappedFixedReplayBuffer<br/>fixed_replay_buffer.py:174"]
    end
    
    subgraph "Python Buffer Layer"
        OGLRB["OutOfGraphLoggedReplayBuffer"]
        FRB["FixedReplayBuffer"]
    end
    
    TFOps -->|"calls"| TFPyFunc
    TFPyFunc -->|"invokes"| WLRB
    TFPyFunc -->|"invokes"| WFRB
    
    WLRB -->|"wrapped_memory"| OGLRB
    WFRB -->|"wrapped_memory"| FRB
```

### Wrapper Responsibilities

Wrapped buffers inherit from `circular_replay_buffer.WrappedReplayBuffer` and:

1. **Create underlying buffer**: Instantiate the appropriate out-of-graph buffer with correct parameters
2. **Setup staging**: Configure optional TensorFlow staging area for batch prefetching
3. **Expose TF operations**: Provide graph operations like `sample_transition_batch` that call Python code
4. **Configure Gin bindings**: Use `@gin.configurable` with appropriate denylists for RL-specific parameters

The wrapped buffer constructor pattern is consistent across all types [batch_rl/baselines/replay_memory/logged_replay_buffer.py:96-136](), [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:177-218]().

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:93-137, batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py:94-165, batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:174-219

---

## Data Flow Architecture

The following diagram illustrates how data flows through the buffer infrastructure from collection to offline training:

```mermaid
graph TB
    subgraph "Data Collection Phase"
        LA["Logged Agent<br/>(baselines/agents/)"]
        WLRB["WrappedLoggedReplayBuffer"]
        OGLRB["OutOfGraphLoggedReplayBuffer"]
        
        LA -->|"add(obs, action, reward, terminal)"| WLRB
        WLRB -->|"delegates to"| OGLRB
        OGLRB -->|"when full (capacity-1)"| LOG["_log_buffer()"]
        LOG -->|"writes checkpoints"| DISK
    end
    
    subgraph "Persistent Storage"
        DISK["Disk Storage<br/>{log_dir}/*.gz files"]
        FILES["$STORE_observation.{n}.gz<br/>$STORE_action.{n}.gz<br/>$STORE_reward.{n}.gz<br/>$STORE_terminal.{n}.gz<br/>add_count.{n}.gz<br/>invalid_range.{n}.gz"]
        
        DISK -->|"contains"| FILES
    end
    
    subgraph "Offline Training Phase"
        WFRB["WrappedFixedReplayBuffer"]
        FRB["FixedReplayBuffer"]
        OGRB["OutOfGraphReplayBuffer<br/>instances"]
        FA["Fixed Replay Agent<br/>(fixed_replay/agents/)"]
        
        DISK -->|"_load_buffer(suffix)"| FRB
        FRB -->|"manages"| OGRB
        FRB -->|"wrapped by"| WFRB
        WFRB -->|"sample_transition_batch()"| FA
    end
```

### Data Collection Flow

1. Agent calls `add()` on wrapped buffer during environment interaction
2. Wrapped buffer delegates to underlying logged buffer
3. Logged buffer maintains circular storage in memory
4. When buffer reaches capacity, `_log_buffer()` is triggered [batch_rl/baselines/replay_memory/logged_replay_buffer.py:60-80]()
5. All buffer state serialized to gzipped files with incrementing suffix
6. Process continues, creating multiple checkpoint files

### Offline Training Flow

1. `FixedReplayBuffer` initialized with `data_dir` and optional `replay_suffix`
2. `_get_checkpoint_suffixes()` scans directory for valid checkpoints [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:106-127]()
3. One or more checkpoints loaded into `OutOfGraphReplayBuffer` instances
4. Agent samples from fixed buffer, which randomly selects among loaded buffers
5. No new data added; buffer state remains constant throughout training

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:46-80, batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:64-148

---

## Checkpoint File Format

All buffer types use a consistent file format for persistence:

### File Naming Convention

Files follow the pattern: `{attribute_name}.{suffix}.gz`

Where `suffix` is an integer representing the checkpoint number (0, 1, 2, ...).

### Standard Files Per Checkpoint

A complete checkpoint consists of 6 or 7 files:

| Filename Pattern | Content | Format |
|-----------------|---------|--------|
| `$STORE_observation.{n}.gz` | Observation frames | NumPy array (uint8) |
| `$STORE_action.{n}.gz` | Action indices | NumPy array (int32) |
| `$STORE_reward.{n}.gz` | Reward values | NumPy array (float32) |
| `$STORE_terminal.{n}.gz` | Terminal flags | NumPy array (bool) |
| `add_count.{n}.gz` | Total transitions added | NumPy scalar |
| `invalid_range.{n}.gz` | Invalid index range | NumPy array |
| `priorities.{n}.gz` | TD-error priorities (prioritized only) | NumPy array (float) |

The `$STORE_` prefix (defined as `STORE_FILENAME_PREFIX`) indicates the attribute is stored in the buffer's `_store` dictionary [batch_rl/baselines/replay_memory/logged_replay_buffer.py:71-73]().

### Checkpoint Validation

`FixedReplayBuffer._get_checkpoint_suffixes()` validates checkpoints by counting files: a valid checkpoint has exactly 6 or 7 files (7 if prioritized) [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:116]().

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:60-80, batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:106-127

---

## Configuration via Gin

All wrapped buffer classes are configured via Gin with consistent parameter patterns:

### Standard Parameters

The following parameters are denylisted (cannot be set via Gin) because they're provided by the agent:

- `observation_shape`: Shape of observation space
- `stack_size`: Number of frames to stack
- `update_horizon`: N-step return horizon
- `gamma`: Discount factor

### Configurable Parameters

Common configurable parameters across all buffer types:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `replay_capacity` | 1000000 | Maximum number of transitions stored |
| `batch_size` | 32 | Number of transitions per batch |
| `use_staging` | True | Use TensorFlow staging for prefetch |
| `max_sample_attempts` | 1000 | Maximum attempts to sample valid transition |
| `observation_dtype` | np.uint8 | Data type for observations |
| `action_dtype` | np.int32 | Data type for actions |
| `reward_dtype` | np.float32 | Data type for rewards |

### Buffer-Specific Parameters

**Logged Buffers:**
- `log_dir`: Directory to save checkpoint files

**Fixed Buffers:**
- `data_dir`: Directory containing checkpoint files
- `replay_suffix`: Specific checkpoint to load (optional)
- `replay_file_start_index`: Starting checkpoint index (default: 0)
- `replay_file_end_index`: Ending checkpoint index (default: all)

Example Gin configuration:

```gin
WrappedFixedReplayBuffer.replay_capacity = 1000000
WrappedFixedReplayBuffer.batch_size = 32
WrappedFixedReplayBuffer.data_dir = '/path/to/replay/data'
```

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:91-93, batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:172-174

---

## Key Design Decisions

### 1. Composition Over Inheritance (Fixed Buffers)

`FixedReplayBuffer` composes multiple `OutOfGraphReplayBuffer` instances rather than inheriting from them [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:36-38](). This design:

- Allows loading multiple checkpoints simultaneously
- Enables uniform sampling across different training stages
- Provides flexibility to reload buffers during training
- Separates loading logic from sampling logic

### 2. Automatic Logging on Capacity

Logged buffers automatically serialize when full rather than requiring explicit save calls [batch_rl/baselines/replay_memory/logged_replay_buffer.py:52-54](). This ensures:

- No data loss during long training runs
- Consistent checkpoint intervals
- Minimal code changes to standard RL training loops

### 3. No-Op Mutations in Fixed Buffers

Fixed buffers implement `add()`, `save()`, and `load()` as no-ops [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:157-169](). This:

- Maintains interface compatibility with standard buffers
- Makes fixed replay agents drop-in replacements for online agents
- Prevents accidental buffer modification

### 4. Parallel Buffer Loading

Multiple checkpoints are loaded using `ThreadPoolExecutor` [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:136-147](). This:

- Reduces startup time for multi-buffer experiments
- Leverages I/O parallelism
- Improves user experience during iterative development

### 5. Memory Optimization

Loaded arrays are copied and trimmed to actual capacity [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:96](). This:

- Reduces memory footprint when using smaller replay capacities
- Enables loading multiple buffers on memory-constrained systems
- Improves cache efficiency during sampling

**Sources:** batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:36-170, batch_rl/baselines/replay_memory/logged_replay_buffer.py:36-89

---

## Integration with Training Pipelines

### Data Collection Pipeline

1. `baselines/train.py` creates a logged agent
2. Agent receives `WrappedLoggedReplayBuffer` or `WrappedLoggedPrioritizedReplayBuffer`
3. During training, buffer automatically logs to disk when full
4. At training end, `log_final_buffer()` saves partial buffer

### Offline Training Pipeline

1. `fixed_replay/train.py` creates a fixed replay agent
2. Agent receives `WrappedFixedReplayBuffer` configured with dataset directory
3. Buffer loads specified checkpoints during initialization
4. Agent samples from fixed buffer throughout training (no environment interaction)
5. Optional: `reload_buffer()` can load different checkpoints mid-training [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:160-163]()

**Sources:** batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:160-163, batch_rl/baselines/replay_memory/logged_replay_buffer.py:82-88

---

