<!-- source: DeepWiki mcp.deepwiki.com · repo pranz24/pytorch-soft-actor-critic · page 6 Replay Memory · fetched 2026-12-07 -->

# Replay Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [replay_memory.py](replay_memory.py)

</details>



## Purpose and Scope

This page documents the `ReplayMemory` class, which provides off-policy experience storage for the SAC algorithm. Replay memory enables the agent to learn from past experiences by storing state transitions and sampling them randomly during training, breaking temporal correlations in the data. For information about how the SAC agent uses sampled batches to update its parameters, see [SAC Agent](#4). For details on the main training loop that collects experiences, see [Main Training Loop](#3).

The replay memory implementation is located in [replay_memory.py:1-44]() and provides:
- Circular buffer storage for fixed-capacity experience retention
- Uniform random sampling for batch creation
- Persistence mechanisms for saving and loading buffers

## Architecture Overview

The `ReplayMemory` class implements a simple but effective circular buffer that stores tuples of `(state, action, reward, next_state, done)` representing environment transitions.

**Diagram: ReplayMemory Class Structure**
```mermaid
classDiagram
    class ReplayMemory {
        +int capacity
        +list buffer
        +int position
        +__init__(capacity, seed)
        +push(state, action, reward, next_state, done)
        +sample(batch_size) tuple
        +__len__() int
        +save_buffer(env_name, suffix, save_path)
        +load_buffer(save_path)
    }
    
    class Transition {
        <<tuple>>
        state: ndarray
        action: ndarray
        reward: float
        next_state: ndarray
        done: float
    }
    
    ReplayMemory "1" *-- "*" Transition : stores
    
    note for ReplayMemory "Circular buffer implementation\nOverwrites oldest experiences\nwhen capacity is reached"
    note for Transition "Done is a mask:\n1.0 if episode continues\n0.0 if episode terminates"
```

Sources: [replay_memory.py:6-25](), [main.py:102-107]()

## Implementation Details

### Initialization and Capacity

The `ReplayMemory` class is initialized with two parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `capacity` | int | Maximum number of transitions to store (default: 1,000,000) |
| `seed` | int | Random seed for reproducible sampling |

[replay_memory.py:7-11]() shows the initialization:
- `self.buffer` starts as an empty list
- `self.position` tracks where to write the next transition
- The random seed ensures deterministic sampling behavior across runs

### Circular Buffer Mechanics

The replay memory uses a circular buffer strategy for efficient memory management:

**Diagram: Circular Buffer Operation**
```mermaid
flowchart TB
    subgraph "Buffer States"
        Init["Initial State<br/>buffer=[]<br/>position=0"]
        Filling["Filling Phase<br/>len(buffer) < capacity<br/>Appends None placeholders"]
        Full["Full Buffer<br/>len(buffer) = capacity<br/>Overwrites oldest data"]
    end
    
    subgraph "Push Operation"
        CheckLen{"len(buffer)<br/>< capacity?"}
        AppendNone["buffer.append(None)"]
        WriteData["buffer[position] = tuple"]
        UpdatePos["position = (position + 1)<br/>% capacity"]
    end
    
    Init --> Filling
    Filling --> Full
    
    CheckLen -->|Yes| AppendNone
    CheckLen -->|No| WriteData
    AppendNone --> WriteData
    WriteData --> UpdatePos
```

Sources: [replay_memory.py:13-17]()

The modulo operation `(self.position + 1) % self.capacity` [replay_memory.py:17]() ensures that when the buffer is full, the position wraps around to overwrite the oldest experiences. This implements a FIFO (First-In-First-Out) eviction policy without requiring expensive list operations.

### Push Operation

The `push` method stores a single transition in the buffer:

```python
def push(self, state, action, reward, next_state, done):
```

**Key behaviors:**
1. If buffer is not at capacity, appends `None` as a placeholder [replay_memory.py:14-15]()
2. Writes the transition tuple at the current position [replay_memory.py:16]()
3. Increments position with wrap-around [replay_memory.py:17]()

**Transition format:**
- `state`: Environment observation (numpy array)
- `action`: Action taken (numpy array)
- `reward`: Scalar reward received
- `next_state`: Resulting observation
- `done`: Termination mask (1.0 for non-terminal, 0.0 for terminal)

The `done` parameter is actually a mask that handles episode boundaries. In [main.py:104](), the training loop computes:
```python
mask = 1 if episode_steps == env._max_episode_steps else float(not done)
```
This distinguishes between true episode termination and artificial time limits.

Sources: [replay_memory.py:13-17](), [main.py:102-107]()

### Sample Operation

The `sample` method returns a uniformly random batch of transitions:

**Diagram: Sampling Process**
```mermaid
flowchart LR
    Buffer["self.buffer<br/>(list of tuples)"]
    RandomSample["random.sample()<br/>Uniform sampling<br/>without replacement"]
    Unzip["zip(*batch)<br/>Transpose tuples<br/>to separate arrays"]
    Stack["np.stack()<br/>Stack arrays<br/>for each component"]
    Return["Return:<br/>state, action,<br/>reward, next_state,<br/>done arrays"]
    
    Buffer --> RandomSample
    RandomSample --> Unzip
    Unzip --> Stack
    Stack --> Return
```

Sources: [replay_memory.py:19-22]()

The implementation [replay_memory.py:19-22]() performs:
1. **Random sampling**: Uses `random.sample(self.buffer, batch_size)` for uniform sampling without replacement
2. **Unpacking**: `zip(*batch)` transposes the list of tuples into separate lists per component
3. **Stacking**: `np.stack()` converts each list into a numpy array for batching
4. **Return format**: Five numpy arrays of shape `(batch_size, *)` where `*` depends on the dimensionality of states/actions

This format is compatible with PyTorch tensor conversion in the SAC agent.

### Length and Capacity Check

The `__len__` method [replay_memory.py:24-25]() returns the current number of stored transitions, enabling the training loop to check if enough experiences exist before sampling:

```python
if len(memory) > args.batch_size:
    # Sample and update
```
[main.py:84]()

This prevents sampling errors during the initial experience collection phase.

### Persistence Mechanisms

The `ReplayMemory` class supports saving and loading buffers for experiment resumption or transfer learning.

**Save Buffer**

The `save_buffer` method [replay_memory.py:27-36]() provides:

| Feature | Implementation |
|---------|---------------|
| Directory creation | Creates `checkpoints/` if not exists |
| Default naming | `checkpoints/sac_buffer_{env_name}_{suffix}` |
| Custom paths | Optional `save_path` parameter |
| Format | Python pickle for serialization |

**Load Buffer**

The `load_buffer` method [replay_memory.py:38-43]() restores a saved buffer and correctly sets the position:

```python
self.position = len(self.buffer) % self.capacity
```

This ensures that subsequent `push` operations continue from the correct position in the circular buffer, maintaining the FIFO property even after loading.

Sources: [replay_memory.py:27-43]()

## Integration with Training Loop

The replay memory integrates with the main training loop as a critical component of the off-policy learning process.

**Diagram: Memory Lifecycle in Training**
```mermaid
sequenceDiagram
    participant Main as main.py
    participant Env as gym.Environment
    participant Memory as ReplayMemory
    participant Agent as SAC
    
    Note over Main,Agent: Initialization
    Main->>Memory: ReplayMemory(args.replay_size, args.seed)
    
    Note over Main,Agent: Episode Loop
    loop Each Step
        Main->>Env: step(action)
        Env-->>Main: next_state, reward, done
        Main->>Main: Compute mask from done signal
        Main->>Memory: push(state, action, reward, next_state, mask)
        
        alt len(memory) > batch_size
            loop updates_per_step times
                Main->>Memory: sample(batch_size)
                Memory-->>Main: state, action, reward, next_state, done
                Main->>Agent: update_parameters(memory, batch_size, updates)
                Note over Agent: Agent internally calls memory.sample()
            end
        end
    end
```

Sources: [main.py:65-108]()

**Key integration points:**

1. **Initialization** [main.py:66](): Created with capacity from `args.replay_size` (default: 1,000,000)

2. **Experience collection** [main.py:106](): After each environment step, the transition is pushed to memory

3. **Sampling control** [main.py:84](): Training only begins when `len(memory) > args.batch_size` ensures sufficient data

4. **Batch retrieval**: The SAC agent's `update_parameters` method receives the memory object and samples from it internally

## Configuration and Usage

### Command-Line Configuration

The replay memory capacity is configured via the `--replay_size` argument:

```bash
python main.py --env-name Humanoid-v2 --replay_size 1000000
```

Default value: 1,000,000 transitions [main.py:43-44]()

For memory-constrained environments, reduce this value:
```bash
python main.py --env-name HalfCheetah-v2 --replay_size 100000
```

Sources: [README.md:78](), [main.py:43-44]()

### Memory Requirements

**Storage per transition:**
- State array: `state_dim * 4` bytes (float32)
- Action array: `action_dim * 4` bytes (float32)
- Reward: 4 bytes (float32)
- Next state: `state_dim * 4` bytes (float32)
- Done mask: 4 bytes (float32)

**Example calculation for HalfCheetah-v2:**
- State dimension: 17
- Action dimension: 6
- Bytes per transition: `(17 + 6 + 1 + 17 + 1) * 4 = 168 bytes`
- Total for 1M capacity: `168 MB` (plus Python overhead)

### Sampling Strategy

The implementation uses **uniform random sampling** without prioritization. Key characteristics:

| Property | Value | Rationale |
|----------|-------|-----------|
| Sampling method | Uniform random | Simplicity and unbiased updates |
| Replacement | Without | Avoids duplicate experiences in a batch |
| Batch size | 256 (default) | Balances gradient quality and compute |

Uniform sampling works well for SAC, which is an off-policy algorithm. More sophisticated prioritized experience replay is not implemented but could be added as an extension.

Sources: [replay_memory.py:19-22](), [main.py:31-32]()

## Technical Specifications

### Class Definition Summary

```
Class: ReplayMemory
Location: replay_memory.py:6-44
Dependencies: random, numpy, os, pickle
```

**Public Methods:**

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `__init__` | `capacity: int, seed: int` | None | Initialize buffer |
| `push` | `state, action, reward, next_state, done` | None | Store transition |
| `sample` | `batch_size: int` | `tuple[np.ndarray, ...]` | Get random batch |
| `__len__` | None | `int` | Current buffer size |
| `save_buffer` | `env_name: str, suffix: str, save_path: str` | None | Serialize to disk |
| `load_buffer` | `save_path: str` | None | Deserialize from disk |

**Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `capacity` | int | Maximum buffer size |
| `buffer` | list | Storage for transitions |
| `position` | int | Current write index (0 to capacity-1) |

Sources: [replay_memory.py:6-44]()

### Thread Safety

The current implementation is **not thread-safe**. Concurrent `push` or `sample` operations from multiple threads could cause race conditions on `self.position` and `self.buffer`. For multi-threaded training, synchronization mechanisms would need to be added.

### Random Seed Behavior

The random seed [replay_memory.py:8]() only affects the `sample` method's randomness, not the `push` order. Two memory instances with the same seed will produce identical sample sequences if they contain the same data, enabling reproducible experiments.

Sources: [replay_memory.py:7-8]()

---

