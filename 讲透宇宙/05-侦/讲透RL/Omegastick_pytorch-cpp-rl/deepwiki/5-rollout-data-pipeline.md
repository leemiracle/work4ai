<!-- source: DeepWiki mcp.deepwiki.com · repo Omegastick/pytorch-cpp-rl · page 5 Rollout Data Pipeline · fetched 2026-12-07 -->

# Rollout Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cpprl/storage.h](include/cpprl/storage.h)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/storage.cpp](src/storage.cpp)

</details>



This page describes how trajectory data, collected from interactions with the environment, is managed and prepared for policy updates within the `cpprl` codebase. It covers the `RolloutStorage` mechanism for storing experience, the `Generator` classes for creating mini-batches, and the `ObservationNormalizer` for preprocessing observations and rewards. These components are crucial for efficient and stable reinforcement learning.

The data pipeline begins with the `RolloutStorage` accumulating experience from multiple parallel environments. Once a sufficient amount of data is collected, `RolloutStorage` computes returns and advantages. This data is then fed into a `Generator` (either feed-forward or recurrent) which shuffles and batches the data into `MiniBatch`es for the policy optimization step. Additionally, `ObservationNormalizer` can be employed to standardize observations and rewards, which is often vital for training stability.

## Rollout Storage

The `RolloutStorage` class [include/cpprl/storage.h:13-73]() is responsible for storing the trajectories collected during the agent's interaction with the environment. It acts as a buffer, holding observations, hidden states, actions, rewards, value predictions, action log probabilities, and masks over a fixed number of steps and processes. This data is organized into `torch::Tensor`s, allowing for efficient batch operations and GPU acceleration.

`RolloutStorage` provides methods for inserting new steps of experience [include/cpprl/storage.h:39-45](), computing returns and Generalized Advantage Estimation (GAE) [include/cpprl/storage.h:33-36](), and preparing the storage for the next rollout phase [include/cpprl/storage.h:32](). It also supports merging data from multiple `RolloutStorage` instances, which is useful in distributed training setups [include/cpprl/storage.h:30]().

For a detailed explanation of the tensor buffer layout, insertion logic, return computation, and device management, see [RolloutStorage](#5.1).

Sources:
* [include/cpprl/storage.h:13-73]()
* [include/cpprl/storage.h:39-45]()
* [include/cpprl/storage.h:33-36]()
* [include/cpprl/storage.h:32]()
* [include/cpprl/storage.h:30]()

## Mini-batch Generators

After data is collected in `RolloutStorage`, it needs to be organized into mini-batches for the policy optimization algorithms (e.g., PPO). The `cpprl` codebase provides `Generator` classes [include/cpprl/generators/generator.h:10-20]() to handle this process. There are two main types of generators: `FeedForwardGenerator` [cpprl/generators/feed_forward_generator.h]() and `RecurrentGenerator` [cpprl/generators/recurrent_generator.h]().

These generators take the collected data from `RolloutStorage` and yield `MiniBatch` structs [include/cpprl/generators/generator.h:22-33](). The `FeedForwardGenerator` shuffles the entire dataset and creates mini-batches without considering sequence dependencies, suitable for policies without recurrent components. The `RecurrentGenerator`, on the other hand, is designed for recurrent policies, ensuring that sequences are kept intact within mini-batches to maintain temporal dependencies.

### Diagram: Rollout Data Flow to Mini-batches

```mermaid
graph TD
    subgraph "Rollout Collection"
        A[Environment Interaction] --> B(Policy.act())
        B --> C(RolloutStorage.insert())
    end

    subgraph "Data Processing"
        C --> D(RolloutStorage.compute_returns())
        D --> E{Policy Type?}
        E -- "Feed-forward" --> F(RolloutStorage.feed_forward_generator())
        E -- "Recurrent" --> G(RolloutStorage.recurrent_generator())
    end

    subgraph "Mini-batch Generation"
        F --> H(FeedForwardGenerator.next())
        G --> I(RecurrentGenerator.next())
        H --> J(MiniBatch)
        I --> J
    end

    subgraph "Policy Update"
        J --> K(Algorithm.update())
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
* [include/cpprl/generators/generator.h:10-20]()
* [cpprl/generators/feed_forward_generator.h]()
* [cpprl/generators/recurrent_generator.h]()
* [include/cpprl/generators/generator.h:22-33]()
* [src/storage.cpp:146-148]()

For a detailed look at the generator interface, the structure of `MiniBatch`, and how sequence handling is managed, refer to [Mini-batch Generators](#5.2).

## Observation and Reward Normalization

Normalization of observations and rewards is a common technique in reinforcement learning to stabilize training and improve performance. The `cpprl` codebase provides the `ObservationNormalizer` class [include/cpprl/observation_normalizer.h:10-30]() for this purpose.

The `ObservationNormalizer` internally uses `RunningMeanStd` [include/cpprl/running_mean_std.h:10-25]() to track the mean and standard deviation of observations and rewards over time. It then uses these statistics to normalize incoming data, often with an optional clipping mechanism to prevent extreme values. This component can be configured to normalize observations, rewards, or both, and its statistics can be saved and loaded for consistent training across sessions.

### Diagram: Normalization Process

```mermaid
graph TD
    A[Raw Observation/Reward] --> B(ObservationNormalizer.normalize())
    B --> C{RunningMeanStd.update()}
    C --> D[Normalized Observation/Reward]
    D --> E(Policy Input)

    subgraph "ObservationNormalizer"
        B -- "Uses" --> F(RunningMeanStd)
        F -- "Tracks" --> G(Mean & Std Dev)
        F -- "Applies" --> H(Clipping)
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
* [include/cpprl/observation_normalizer.h:10-30]()
* [include/cpprl/running_mean_std.h:10-25]()
* [src/CMakeLists.txt:3-5]()

For a detailed discussion on how `RunningMeanStd` tracks statistics, the clipping mechanism, and the save/load functionality, see [Observation and Reward Normalization](#5.3).

---

