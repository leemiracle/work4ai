<!-- source: DeepWiki mcp.deepwiki.com · repo Omegastick/pytorch-cpp-rl · page 2 Models and Policies · fetched 2026-12-07 -->

# Models and Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cpprl/model/cnn_base.h](include/cpprl/model/cnn_base.h)
- [src/model/CMakeLists.txt](src/model/CMakeLists.txt)
- [src/model/policy.cpp](src/model/policy.cpp)

</details>



This page provides a high-level overview of the neural network model stack within `cpprl`. It covers the core components responsible for defining and executing reinforcement learning policies, including the base network architectures, the policy wrapper that orchestrates these components, and the output layers that translate network features into action distributions.

The `cpprl` library leverages LibTorch to implement these models, providing a C++ interface for defining and training neural networks. The model stack is designed to be modular, allowing for different base architectures and output layers to be combined to suit various reinforcement learning tasks.

## Policy

The `Policy` class (specifically `PolicyImpl`) serves as the central orchestrator for the neural network model. It encapsulates a base network (`NNBase`), an output layer, and optionally an `ObservationNormalizer`. The `PolicyImpl` constructor dynamically selects the appropriate output layer based on the `ActionSpace` type provided [src/model/policy.cpp:22-42](). It provides methods for acting in the environment (`act`), evaluating actions (`evaluate_actions`), and retrieving probabilities (`get_probs`) or values (`get_values`) from the network.

For details on the `PolicyImpl` class, its methods, and how it handles different action spaces and recurrence, see [Policy](#2.1).

### Policy Architecture

```mermaid
graph TD
    subgraph "PolicyImpl (src/model/policy.cpp)"
        A[Inputs] --> B{Observation Normalizer?};
        B -- Yes --> C[Normalized Inputs];
        B -- No --> A;
        C --> D(NNBase::forward);
        A --> D;
        D -- "Value, Features, RNN Hx" --> E(Output Layer::forward);
        E -- "Action Distribution" --> F{act() / evaluate_actions()};
        F --> G[Actions, Log Probs, Values, Entropy];
    end
    style A fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
```
Sources:
* [src/model/policy.cpp:52-81]()
* [src/model/policy.cpp:83-115]()

## Network Bases (NNBase, MlpBase, CnnBase)

The `NNBase` class defines the interface for the base neural network architectures. It provides a common `forward` method that takes inputs, recurrent hidden states, and masks, and returns the predicted value, features, and updated recurrent hidden states. `NNBase` also handles the recurrence logic, typically using a GRU layer.

Two concrete implementations of `NNBase` are provided:
*   `MlpBase`: A multi-layer perceptron (MLP) based feature extractor, suitable for environments with low-dimensional, non-image observations.
*   `CnnBase`: A convolutional neural network (CNN) based feature extractor, designed for environments with image-based observations.

These base networks are responsible for processing the raw observations and extracting meaningful features that are then passed to the output layers.

For a detailed look at the `NNBase` interface, its implementations (`MlpBase`, `CnnBase`), and utility functions, see [Network Bases (NNBase, MlpBase, CnnBase)](#2.2).

### Base Network Hierarchy

```mermaid
graph TD
    A[NNBase] --> B[MlpBase];
    A --> C[CnnBase];
    A -- "is_recurrent()" --> D{Recurrence Handling};
    A -- "get_hidden_size()" --> D;
    B -- "get_num_inputs()" --> E[ObservationNormalizer];
```
Sources:
* [include/cpprl/model/cnn_base.h:13-27]()
* [src/model/policy.cpp:46-49]()

## Output Layers

The output layers are responsible for transforming the features extracted by the `NNBase` into probability distributions over actions. The choice of output layer depends on the type of action space of the environment. `cpprl` provides three main output layers:

*   `CategoricalOutput`: Used for discrete action spaces, producing a categorical distribution.
*   `NormalOutput`: Used for continuous (Box) action spaces, producing a normal distribution.
*   `BernoulliOutput`: Used for multi-binary action spaces, producing a Bernoulli distribution.

These layers take the features from the base network and parameterize the corresponding probability distribution, allowing the policy to sample actions and compute log probabilities and entropy.

For an in-depth explanation of each output layer and how they map features to distributions, see [Output Layers](#2.3).

### Output Layer Selection

```mermaid
graph TD
    A[ActionSpace Type] --> B{Discrete};
    B -- Yes --> C[CategoricalOutput];
    A --> D{Box};
    D -- Yes --> E[NormalOutput];
    A --> F{MultiBinary};
    F -- Yes --> G[BernoulliOutput];
    A -- Other --> H[Error];
```
Sources:
* [src/model/policy.cpp:22-42]()
* [src/model/CMakeLists.txt:7]()

---

