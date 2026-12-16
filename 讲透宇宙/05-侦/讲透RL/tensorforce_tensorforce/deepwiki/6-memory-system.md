<!-- source: DeepWiki mcp.deepwiki.com · repo tensorforce/tensorforce · page 6 Memory System · fetched 2026-11-13 -->

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorforce/core/memories/memory.py](tensorforce/core/memories/memory.py)
- [tensorforce/core/memories/queue.py](tensorforce/core/memories/queue.py)
- [tensorforce/core/memories/replay.py](tensorforce/core/memories/replay.py)

</details>



The Memory System in Tensorforce is responsible for storing and retrieving agent experiences for reinforcement learning training. It implements efficient storage structures and sampling strategies that support different reinforcement learning algorithms.

Sources: [tensorforce/core/memories/memory.py](), [tensorforce/core/memories/queue.py](), [tensorforce/core/memories/replay.py]()

## Memory Hierarchy and Components

Tensorforce uses a hierarchical memory system with specialized components that build upon each other:

```mermaid
classDiagram
    Memory <|-- Queue
    Queue <|-- Replay

    class Memory {
        +enqueue(states, internals, auxiliaries, actions, terminal, reward)
        +retrieve(indices, values)
        +successors(indices, horizon, sequence_values, final_values)
        +predecessors(indices, horizon, sequence_values, initial_values)
        +retrieve_timesteps(n, past_horizon, future_horizon)
        +retrieve_episodes(n)
    }

    class Queue {
        -buffers: VariableDict
        -buffer_index: Variable
        -terminal_indices: Variable
        -episode_count: Variable
        +initialize()
        +reset()
        +enqueue(states, internals, auxiliaries, actions, terminal, reward)
        +retrieve(indices, values)
        +predecessors(indices, horizon, sequence_values, initial_values)
        +successors(indices, horizon, sequence_values, final_values)
    }

    class Replay {
        +retrieve_timesteps(n, past_horizon, future_horizon)
        +retrieve_episodes(n)
    }
```

Sources: [tensorforce/core/memories/memory.py:19-174](), [tensorforce/core/memories/queue.py:24-461](), [tensorforce/core/memories/replay.py:22-92]()

### Memory Base Class

The `Memory` class is the abstract base class that defines the interface for all memory implementations. It declares core methods that subclasses must implement:

- `enqueue`: Stores experiences (states, internals, auxiliaries, actions, terminal, reward)
- `retrieve`: Retrieves specific experiences by indices
- `successors`: Retrieves experiences following given indices
- `predecessors`: Retrieves experiences preceding given indices
- `retrieve_timesteps`: Retrieves batches of timesteps
- `retrieve_episodes`: Retrieves batches of complete episodes

Sources: [tensorforce/core/memories/memory.py:19-174]()

### Queue Implementation

The `Queue` class implements a circular buffer for storing experiences. It serves as the foundation for more advanced memory implementations:

- Maintains fixed-capacity buffers for storing experience components
- Handles circular wrapping when capacity is reached
- Tracks terminal states to identify episode boundaries
- Supports efficient sequence retrieval through predecessor/successor methods

The Queue implements its storage using TensorFlow variables and specialized tracking of terminal states (using values 0, 1, 2, and 3 to represent different terminal conditions).

Sources: [tensorforce/core/memories/queue.py:24-461]()

### Replay Memory

The `Replay` class extends `Queue` to implement experience replay, which randomly samples experiences from the buffer. This approach helps break temporal correlations in sequential data, which is crucial for many reinforcement learning algorithms:

- `retrieve_timesteps`: Randomly samples timesteps from the buffer
- `retrieve_episodes`: Randomly samples complete episodes from the buffer

Sources: [tensorforce/core/memories/replay.py:22-92]()

## Memory Storage Structure

The Queue-based memory uses a circular buffer structure to efficiently store experiences:

```mermaid
flowchart TD
    subgraph "Circular Buffer"
        B0["Buffer[0]"] --> B1["Buffer[1]"]
        B1 --> B2["Buffer[2]"]
        B2 --> BD["..."]
        BD --> BN["Buffer[capacity-1]"]
        BN --> B0
    end
    
    subgraph "Buffer Contents"
        direction LR
        States["states"]
        Actions["actions"]
        Rewards["reward"]
        Terminal["terminal"]
        Internals["internals"]
        Auxiliaries["auxiliaries"]
    end
    
    subgraph "Tracking Variables"
        BufferIndex["buffer_index\n(next write position)"]
        TerminalIndices["terminal_indices\n(episode boundaries)"]
        EpisodeCount["episode_count"]
    end
    
    BufferIndex --> B2
```

The memory system tracks several key variables:
- `buffer_index`: Points to the next position to write in the circular buffer
- `terminal_indices`: Records indices of terminal states to track episode boundaries
- `episode_count`: Tracks the number of complete episodes in memory

Sources: [tensorforce/core/memories/queue.py:62-98]()

## Integration with Agent and Training

The Memory System is tightly integrated with other components in the Tensorforce framework:

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Agent as Agent
    participant Model as Model
    participant Memory as Memory System
    
    Env->>Agent: states
    Agent->>Model: act(states)
    Model->>Agent: actions
    Agent->>Env: execute(actions)
    Env->>Agent: next_states, rewards, terminal
    Agent->>Model: observe(terminal, reward)
    Model->>Memory: enqueue(experiences)
    
    loop During policy update
        Model->>Memory: retrieve_timesteps(n)
        Memory->>Model: batch of experiences
        Model->>Model: update policy
    end
```

Sources: [tensorforce/core/memories/memory.py:152-173](), [tensorforce/core/memories/queue.py:161-318]()

## Memory Types and Sampling

Tensorforce provides these key memory implementations:

| Memory Type | Class | Description | Key Methods |
|-------------|-------|-------------|------------|
| `queue` | `Queue` | Sequential circular buffer | `enqueue`, `retrieve`, `predecessors`, `successors` |
| `replay` | `Replay` | Random sampling memory | `retrieve_timesteps`, `retrieve_episodes` |

### Random Sampling in Replay Memory

The Replay memory implements two main sampling strategies:

1. **Random Timestep Sampling**:
   - Randomly selects individual timesteps from the buffer
   - Ensures selected timesteps aren't terminal states
   - Respects horizon constraints for temporal difference learning

2. **Random Episode Sampling**:
   - Randomly selects complete episodes from the buffer
   - Uses terminal indices to identify episode boundaries
   - Returns complete episode sequences

Sources: [tensorforce/core/memories/replay.py:36-92]()

## Configuration

The memory system is configured when creating an agent:

```python
from tensorforce.agents import Agent

agent = Agent.create(
    agent='ppo',
    memory='replay',      # Memory type
    memory_capacity=10000, # Buffer capacity
    # Other parameters...
)
```

Sources: [tensorforce/core/memories/queue.py:38-59](), [tensorforce/core/memories/replay.py:22-32]()

## Key Implementation Details

1. **Terminal State Handling**: The Queue memory uses special values to track different terminal states:
   - 0: Non-terminal state
   - 1: Terminal state (episode end)
   - 2: Abort terminal (forced episode termination)
   - 3: Terminal marker (last observation)

2. **Efficient Circular Buffer**: The implementation uses TensorFlow operations to efficiently handle circular buffer operations, including modulo-based indexing.

3. **Episode Boundaries**: The memory system carefully tracks episode boundaries to ensure that sampled sequences don't cross episode boundaries.

4. **Batch Retrieval**: The memory system supports efficient batch retrieval operations for timesteps and episodes.

Sources: [tensorforce/core/memories/queue.py:100-160](), [tensorforce/core/memories/replay.py:36-61]()

---

