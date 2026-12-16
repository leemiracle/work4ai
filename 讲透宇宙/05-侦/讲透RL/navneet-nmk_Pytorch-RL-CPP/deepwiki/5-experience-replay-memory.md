<!-- source: DeepWiki mcp.deepwiki.com · repo navneet-nmk/Pytorch-RL-CPP · page 5 Experience Replay Memory · fetched 2026-12-07 -->

# Experience Replay Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ExperienceReplay.cpp](ExperienceReplay.cpp)
- [ExperienceReplay.h](ExperienceReplay.h)
- [PrioritizedExperienceReplay.cpp](PrioritizedExperienceReplay.cpp)
- [PrioritizedExperienceReplay.h](PrioritizedExperienceReplay.h)

</details>



Experience Replay is a fundamental technique in Deep Reinforcement Learning that allows agents to store and reuse past transitions. By breaking the temporal correlation of sequential observations, the agent can learn more efficiently from a diverse set of experiences stored in a buffer.

This codebase provides two distinct implementations of replay memory to support different training strategies: a uniform circular buffer for standard DQN and a priority-based buffer for Prioritized Experience Replay (PER).

### Replay Buffer Architecture

The following diagram illustrates how the training loop interacts with the memory systems. The `Trainer` pushes transitions into the buffers and later samples them to compute Temporal Difference (TD) loss.

**Memory Interaction Diagram**
```mermaid
graph TD
    subgraph "Trainer Logic"
        [Trainer::train] --> |"push()"| B
        [Trainer::compute_td_loss] --> |"sample_queue()"| B
    end

    subgraph "Memory Implementations"
        B{Replay Buffer}
        B --> |"Uniform Sampling"| ER["ExperienceReplay (std::deque)"]
        B --> |"Priority Sampling"| PER["PrioritizedExperienceReplay (std::priority_queue)"]
    end

    subgraph "Data Structures"
        ER --- T1["std::tuple<torch::Tensor...>"]
        PER --- E1["struct element"]
        E1 --- T2["std::tuple<torch::Tensor...>"]
    end
```
Sources: [ExperienceReplay.h:19-26](), [PrioritizedExperienceReplay.h:18-50]()

---

### ExperienceReplay: Uniform Circular Buffer

The `ExperienceReplay` class implements a standard circular buffer using `std::deque` [ExperienceReplay.h:19](). It stores transitions as tuples containing the current state, next state, action, reward, and terminal flag as `torch::Tensor` objects [ExperienceReplay.h:23-24]().

When the buffer reaches its defined `capacity`, it enforces a First-In-First-Out (FIFO) policy by calling `pop_front()` before adding new transitions [ExperienceReplay.cpp:32-34](). Sampling is performed uniformly across the entire buffer using `std::sample` [ExperienceReplay.cpp:42-44]().

For details, see [ExperienceReplay: Uniform Circular Buffer](#5.1).

**Sources:** [ExperienceReplay.h:16-29](), [ExperienceReplay.cpp:19-51]()

---

### PrioritizedExperienceReplay: TD-Error Priority Queue

The `PrioritizedExperienceReplay` class implements a memory system where transitions are sampled based on their "importance," defined by their TD-error [PrioritizedExperienceReplay.h:18-21](). Unlike the uniform buffer, this implementation uses a `std::priority_queue` to maintain a max-heap of `element` structs [PrioritizedExperienceReplay.h:43]().

The `element` struct overrides the `<` operator to ensure that transitions with higher `td_error` values are positioned at the top of the heap [PrioritizedExperienceReplay.h:30-36](). Sampling in this implementation is destructive: `sample_queue()` retrieves and removes the top elements from the buffer [PrioritizedExperienceReplay.cpp:50-55]().

For details, see [PrioritizedExperienceReplay: TD-Error Priority Queue](#5.2).

**Sources:** [PrioritizedExperienceReplay.h:18-53](), [PrioritizedExperienceReplay.cpp:24-62]()

---

### Implementation Comparison

| Feature | ExperienceReplay | PrioritizedExperienceReplay |
| :--- | :--- | :--- |
| **Underlying Container** | `std::deque` [ExperienceReplay.h:19]() | `std::priority_queue` [PrioritizedExperienceReplay.h:43]() |
| **Storage Type** | `std::tuple<torch::Tensor...>` | `struct element` (Tuple + Metadata) |
| **Sampling Method** | Uniform (`std::sample`) [ExperienceReplay.cpp:42]() | Priority-based (`buffer.top()`) [PrioritizedExperienceReplay.cpp:51]() |
| **Persistence** | Non-destructive sampling | Destructive sampling (popped on sample) |
| **Eviction Policy** | FIFO (Oldest first) [ExperienceReplay.cpp:33]() | Lowest TD-Error first (via heap) |

**Entity Mapping: Transition Storage**
```mermaid
classDiagram
    class ExperienceReplay {
        +int64_t capacity
        +deque buffer
        +push(state, next_state, action, done, reward)
        +sample_queue(batch_size)
    }
    class PrioritizedExperienceReplay {
        +int64_t capacity
        +priority_queue buffer
        +push(state, next_state, action, done, reward, td_error, index)
        +sample_queue(batch_size)
    }
    class element {
        +float_t td_error
        +int64_t index
        +tuple transition
    }
    PrioritizedExperienceReplay *-- element : contains
```
Sources: [ExperienceReplay.h:16-29](), [PrioritizedExperienceReplay.h:18-53]()

---

