<!-- source: DeepWiki mcp.deepwiki.com · repo mimoralea/gdrl · extra page Replay Buffer Implementation · fetched 2026-11-13 -->

# Replay Buffer Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/chapter_08/chapter-08.ipynb](notebooks/chapter_08/chapter-08.ipynb)
- [notebooks/chapter_09/chapter-09.ipynb](notebooks/chapter_09/chapter-09.ipynb)
- [notebooks/chapter_10/chapter-10.ipynb](notebooks/chapter_10/chapter-10.ipynb)

</details>



## Purpose and Scope

This document explains the `ReplayBuffer` class implementation used in value-based deep RL algorithms (DQN, DDQN, Dueling DQN). The replay buffer provides experience replay functionality through circular buffer storage and uniform random sampling. For prioritized experience replay (PER) which uses importance-based sampling, see [4.1.3](#4.1.3). For the complete DQN/DDQN agent implementations that use this buffer, see [4.1.2](#4.1.2).

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:500-545]()

---

## Overview

Experience replay is a core technique in off-policy deep RL that breaks temporal correlations in training data by storing experiences in a buffer and sampling them randomly during optimization. The `ReplayBuffer` class implements a fixed-size circular buffer that stores state transitions and provides uniform random sampling for training.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:500-545](), [notebooks/chapter_09/chapter-09.ipynb:715-730]()

---

## Data Structure Design

### Memory Arrays

The replay buffer stores experiences as separate NumPy arrays for each component of the transition tuple:

```
Experience tuple: (state, action, reward, next_state, done)
```

| Array | Contents | Description |
|-------|----------|-------------|
| `ss_mem` | States | Current state observations |
| `as_mem` | Actions | Actions taken |
| `rs_mem` | Rewards | Rewards received |
| `ps_mem` | Next states | Resulting state observations (p for "prime") |
| `ds_mem` | Done flags | Terminal state indicators |

Each array is pre-allocated with shape `(max_size,)` and dtype `np.ndarray`, allowing storage of arbitrary-shaped observations and scalar values.

**Replay Buffer Data Structure**

```mermaid
graph TB
    subgraph ReplayBuffer["ReplayBuffer"]
        max_size["max_size<br/>(capacity)"]
        batch_size["batch_size<br/>(sampling size)"]
        _idx["_idx<br/>(write pointer)"]
        size["size<br/>(current count)"]
        
        ss_mem["ss_mem[max_size]<br/>(states)"]
        as_mem["as_mem[max_size]<br/>(actions)"]
        rs_mem["rs_mem[max_size]<br/>(rewards)"]
        ps_mem["ps_mem[max_size]<br/>(next states)"]
        ds_mem["ds_mem[max_size]<br/>(done flags)"]
    end
    
    max_size -.defines capacity.-> ss_mem
    max_size -.defines capacity.-> as_mem
    max_size -.defines capacity.-> rs_mem
    max_size -.defines capacity.-> ps_mem
    max_size -.defines capacity.-> ds_mem
    
    _idx -.circular write index.-> ss_mem
    size -.tracks fill level.-> ss_mem
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:502-510]()

---

## Circular Buffer Storage

### Store Method

The `store` method implements circular buffer behavior by maintaining a write pointer (`_idx`) that wraps around when reaching capacity:

1. **Unpack experience**: Extract `(s, a, r, p, d)` components from the input tuple
2. **Write to arrays**: Store each component at index `_idx`
3. **Increment pointer**: Advance `_idx` and wrap using modulo: `_idx = _idx % max_size`
4. **Update size**: Increment `size` up to `max_size`

This design efficiently overwrites old experiences when the buffer is full, maintaining the most recent `max_size` transitions.

**Circular Buffer Write Operation**

```mermaid
graph LR
    subgraph "Store Operation"
        experience["experience<br/>(s,a,r,p,d)"]
        unpack["Unpack tuple"]
        write["Write to arrays<br/>at _idx"]
        increment["_idx = (_idx + 1)<br/>% max_size"]
        update_size["size = min(size+1,<br/>max_size)"]
    end
    
    experience --> unpack
    unpack --> write
    write --> increment
    increment --> update_size
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:516-528]()

---

## Random Sampling

### Sample Method

The `sample` method provides uniform random sampling without replacement for training batches:

1. **Determine batch size**: Use provided size or default `self.batch_size`
2. **Generate indices**: Use `np.random.choice(self.size, batch_size, replace=False)` for uniform sampling
3. **Extract experiences**: Index into all arrays simultaneously
4. **Stack batches**: Use `np.vstack` to create batch-first tensors
5. **Return tuple**: Output `(states, actions, rewards, next_states, dones)` ready for neural network consumption

The `replace=False` parameter ensures no duplicate experiences within a single batch, maintaining diversity.

**Sampling Process Flow**

```mermaid
graph TB
    sample_call["sample(batch_size)"]
    choose_indices["np.random.choice(size,<br/>batch_size,<br/>replace=False)"]
    index_arrays["Index all arrays:<br/>ss_mem[idxs]<br/>as_mem[idxs]<br/>..."]
    vstack["np.vstack each array"]
    return_tuple["Return (states, actions,<br/>rewards, next_states,<br/>dones)"]
    
    sample_call --> choose_indices
    choose_indices --> index_arrays
    index_arrays --> vstack
    vstack --> return_tuple
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:530-541]()

---

## Integration with Training Loop

### Initialization

The replay buffer is instantiated during agent initialization using a factory function pattern:

```
self.replay_buffer = self.replay_buffer_fn()
```

The `replay_buffer_fn` typically creates a `ReplayBuffer(max_size=..., batch_size=...)` instance with algorithm-specific parameters.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:705]()

### Experience Storage During Interaction

Within the `interaction_step` method, each environment transition is immediately stored:

```
experience = (state, action, reward, new_state, float(is_failure))
self.replay_buffer.store(experience)
```

Note that `is_failure` is distinguished from `is_terminal` to exclude truncations (timeouts), ensuring only true terminal states are marked as done.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:657-667]()

### Warm-Up Phase

Training doesn't begin until sufficient experiences are collected:

```python
min_samples = self.replay_buffer.batch_size * self.n_warmup_batches
if len(self.replay_buffer) > min_samples:
    experiences = self.replay_buffer.sample()
    experiences = self.online_model.load(experiences)
    self.optimize_model(experiences)
```

The `n_warmup_batches` parameter (typically 5-10) ensures the buffer contains diverse experiences before training begins.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:723-727]()

### Training Loop Integration Flow

```mermaid
graph TB
    env_step["env.step(action)"]
    create_exp["Create experience tuple<br/>(s, a, r, s', done)"]
    store["replay_buffer.store(experience)"]
    check_warmup{"len(buffer) ><br/>min_samples?"}
    sample["experiences = buffer.sample()"]
    load["experiences = model.load()"]
    optimize["optimize_model(experiences)"]
    
    env_step --> create_exp
    create_exp --> store
    store --> check_warmup
    check_warmup -->|Yes| sample
    check_warmup -->|No| env_step
    sample --> load
    load --> optimize
    optimize --> env_step
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:720-727]()

---

## Memory Efficiency Considerations

### Array Pre-allocation

The buffer pre-allocates all arrays at initialization with `np.empty(shape=(max_size), dtype=np.ndarray)`. This avoids dynamic resizing and ensures O(1) write operations. Each array element stores a reference to the actual data (states, actions, etc.), allowing variable-sized observations.

### Size Tracking

The `size` attribute tracks the current fill level, preventing sampling from uninitialized array positions. The `__len__` method returns this value, enabling standard Python length checks: `if len(self.replay_buffer) > threshold`.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:543-544]()

---

## Usage Pattern Example

The typical usage pattern within DQN-family agents follows this sequence:

| Stage | Operation | Code Location |
|-------|-----------|---------------|
| 1. Instantiation | `replay_buffer = ReplayBuffer(max_size=50000, batch_size=64)` | Constructor |
| 2. Interaction | `replay_buffer.store((s, a, r, s', done))` | `interaction_step` |
| 3. Check readiness | `if len(replay_buffer) > min_samples:` | Training loop |
| 4. Sample | `experiences = replay_buffer.sample()` | Training loop |
| 5. Train | `optimize_model(experiences)` | Training loop |

This decouples experience collection from learning, enabling off-policy training where the agent learns from past experiences rather than only the most recent trajectory.

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:657-727]()

---

## Key Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `max_size` | 10000 | Buffer capacity; older experiences are overwritten |
| `batch_size` | 64 | Default sampling size for training batches |

These values are configurable based on:
- **Memory constraints**: Larger buffers require more RAM
- **Sample efficiency**: Larger buffers provide more diverse samples but slower updates
- **Batch size**: Affects gradient estimation quality and training stability

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:502-504]()

---

## Relationship to Other Components

```mermaid
graph TB
    subgraph "Agent (DQN/DDQN)"
        init["__init__:<br/>self.replay_buffer =<br/>replay_buffer_fn()"]
        interaction["interaction_step:<br/>store experience"]
        train_loop["train:<br/>sample and optimize"]
    end
    
    subgraph "ReplayBuffer"
        store_method["store(experience)"]
        sample_method["sample(batch_size)"]
        len_method["__len__()"]
    end
    
    subgraph "Neural Network"
        load_method["model.load(experiences)"]
        optimize["optimize_model(experiences)"]
    end
    
    init -.creates.-> ReplayBuffer
    interaction --> store_method
    train_loop --> len_method
    len_method -.checks size.-> train_loop
    train_loop --> sample_method
    sample_method --> load_method
    load_method --> optimize
```

**Sources:** [notebooks/chapter_09/chapter-09.ipynb:615-727]()

---

