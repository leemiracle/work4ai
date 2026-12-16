<!-- source: DeepWiki mcp.deepwiki.com · repo Omegastick/pytorch-cpp-rl · page 8 Glossary · fetched 2026-12-07 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [imgs/lunar_lander.gif](imgs/lunar_lander.gif)
- [include/cpprl/algorithms/algorithm.h](include/cpprl/algorithms/algorithm.h)
- [include/cpprl/algorithms/ppo.h](include/cpprl/algorithms/ppo.h)
- [include/cpprl/generators/recurrent_generator.h](include/cpprl/generators/recurrent_generator.h)
- [include/cpprl/storage.h](include/cpprl/storage.h)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/algorithms/CMakeLists.txt](src/algorithms/CMakeLists.txt)
- [src/generators/CMakeLists.txt](src/generators/CMakeLists.txt)
- [src/model/policy.cpp](src/model/policy.cpp)
- [src/storage.cpp](src/storage.cpp)

</details>



This page provides definitions for key terms used in the `pytorch-cpp-rl` codebase, covering both general Reinforcement Learning (RL) concepts and specific implementation details. Each definition includes pointers to relevant code sections for deeper understanding.

## Reinforcement Learning Terms

### PPO (Proximal Policy Optimization)
PPO is a family of reinforcement learning algorithms that optimize a "clipped" surrogate objective function to ensure that policy updates do not deviate too far from the previous policy. This helps in stabilizing training. The `cpprl` implementation of PPO can be found in `cpprl::PPO` [include/cpprl/algorithms/ppo.h:15-37](). It uses an Adam optimizer [include/cpprl/algorithms/ppo.h:21]() and supports parameters like `clip_param`, `num_epoch`, `num_mini_batch`, and various loss coefficients [include/cpprl/algorithms/ppo.h:25-34]().

Sources:
* [include/cpprl/algorithms/ppo.h:15-37]()
* [include/cpprl/algorithms/ppo.h:21]()
* [include/cpprl/algorithms/ppo.h:25-34]()
* [src/algorithms/CMakeLists.txt:1-5]()

### A2C (Advantage Actor-Critic)
A2C is a synchronous, deterministic variant of the Actor-Critic algorithm. It uses multiple parallel agents to collect experiences, which are then used to update a single global policy. The `cpprl` codebase includes an A2C implementation.

Sources:
* [src/algorithms/CMakeLists.txt:1-5]()

### GAE (Generalized Advantage Estimation)
GAE is a method for estimating the advantage function in actor-critic methods. It provides a way to balance the bias-variance trade-off in advantage estimation by using a weighted average of n-step returns. In `cpprl`, GAE is computed within the `RolloutStorage::compute_returns` method [src/storage.cpp:113-131]().

Sources:
* [src/storage.cpp:113-131]()

### Rollout
A rollout refers to a sequence of states, actions, rewards, and other relevant information collected by an agent interacting with an environment over a certain number of steps. In `cpprl`, rollouts are stored and managed by the `RolloutStorage` class [include/cpprl/storage.h:13-73](). This class holds tensors for observations, hidden states, rewards, value predictions, returns, action log probabilities, actions, and masks [include/cpprl/storage.h:16-17]().

Sources:
* [include/cpprl/storage.h:13-73]()
* [include/cpprl/storage.h:16-17]()
* [src/storage.cpp:15-49]()

### Mask
In the context of recurrent policies or environments with episodes that can terminate, a mask is a tensor used to indicate whether an episode has ended. A mask value of 0 typically signifies the end of an episode, which resets the hidden state of the recurrent neural network. In `cpprl`, masks are stored in `RolloutStorage` [include/cpprl/storage.h:17]() and are used in the `PolicyImpl::act` and `PolicyImpl::evaluate_actions` methods [src/model/policy.cpp:52-54, 83-85]() to handle recurrent hidden states.

Sources:
* [include/cpprl/storage.h:17]()
* [src/model/policy.cpp:52-54]()
* [src/model/policy.cpp:83-85]()
* [src/storage.cpp:48]()

### Hidden State
The hidden state refers to the internal memory of a recurrent neural network (RNN), such as a GRU. It captures information from past observations and influences future predictions. In `cpprl`, hidden states are managed by the `NNBase` class and stored in `RolloutStorage` [include/cpprl/storage.h:16](). The `PolicyImpl::act` method takes `rnn_hxs` (recurrent hidden states) as an input and returns updated hidden states [src/model/policy.cpp:52-81]().

Sources:
* [include/cpprl/storage.h:16]()
* [src/model/policy.cpp:52-81]()
* [src/storage.cpp:28-29]()

## Codebase-Specific Terms

### ActionSpace
The `ActionSpace` struct [include/cpprl/spaces.h]() defines the characteristics of the environment's action space, including its `type` (e.g., "Discrete", "Box", "MultiBinary") and `shape`. This information is crucial for constructing the appropriate output layer for the policy network [src/model/policy.cpp:22-41]() and for handling actions within `RolloutStorage` [src/storage.cpp:35-47]().

Sources:
* [include/cpprl/spaces.h]()
* [src/model/policy.cpp:22-41]()
* [src/storage.cpp:35-47]()

### UpdateDatum
The `UpdateDatum` struct [include/cpprl/algorithms/algorithm.h:10-13]() is a simple structure used to encapsulate a named float value, typically representing a metric or loss component from an algorithm's update step. Algorithms like PPO return a vector of `UpdateDatum` objects after an update [include/cpprl/algorithms/ppo.h:36](), allowing for flexible logging and monitoring of various training statistics.

Sources:
* [include/cpprl/algorithms/algorithm.h:10-13]()
* [include/cpprl/algorithms/ppo.h:36]()

### NNBase
`NNBase` is an abstract base class for the neural network architectures that extract features from observations. It defines the interface for the forward pass and provides methods to query the output size and whether the network is recurrent. Concrete implementations like `MlpBase` and `CnnBase` inherit from `NNBase`. The `PolicyImpl` class holds a shared pointer to an `NNBase` object [src/model/policy.cpp:19]().

Sources:
* [src/model/policy.cpp:19]()

### OutputLayer
`OutputLayer` is an abstract base class that maps the features extracted by an `NNBase` to a probability distribution over actions. Different `OutputLayer` implementations exist for various action space types: `CategoricalOutput` for discrete actions [src/model/policy.cpp:25-26](), `NormalOutput` for continuous (Box) actions [src/model/policy.cpp:29-30](), and `BernoulliOutput` for multi-binary actions [src/model/policy.cpp:33-34](). The `PolicyImpl` class uses an `OutputLayer` to generate action distributions [src/model/policy.cpp:42]().

Sources:
* [src/model/policy.cpp:25-26]()
* [src/model/policy.cpp:29-30]()
* [src/model/policy.cpp:33-34]()
* [src/model/policy.cpp:42]()

### Generator
The `Generator` is an abstract base class [include/cpprl/generators/generator.h]() that defines an interface for iterating over mini-batches of data from `RolloutStorage`. There are two concrete implementations: `FeedForwardGenerator` for non-recurrent policies and `RecurrentGenerator` [include/cpprl/generators/recurrent_generator.h:9-15]() for recurrent policies, which handles sequence batching. `RolloutStorage` provides methods to create instances of these generators [src/storage.cpp:146-160]().

#### Generator Class Hierarchy
```mermaid
classDiagram
    class Generator {
        <<abstract>>
        +done() bool
        +next() MiniBatch
    }
    class FeedForwardGenerator {
        +FeedForwardGenerator(...)
        +done() bool
        +next() MiniBatch
    }
    class RecurrentGenerator {
        +RecurrentGenerator(...)
        +done() bool
        +next() MiniBatch
    }

    Generator <|-- FeedForwardGenerator
    Generator <|-- RecurrentGenerator
```
Sources:
* [include/cpprl/generators/generator.h]()
* [include/cpprl/generators/recurrent_generator.h:9-15]()
* [src/storage.cpp:146-160]()
* [src/generators/CMakeLists.txt:1-5]()

### RunningMeanStd
`RunningMeanStd` is a utility class used for tracking the running mean and standard deviation of a stream of data. This is typically used for observation normalization or reward normalization. It maintains `mean`, `variance`, and `count` statistics.

Sources:
* [src/CMakeLists.txt:5]()

### Communicator
The `Communicator` class is responsible for handling communication between the C++ agent and the Python Gym server. It uses ZeroMQ for message passing and MessagePack for serialization. This class abstracts away the networking details, allowing the C++ agent to interact with Gym environments as if they were local.

Sources:
* [README.md:11-12]()

### doctest
`doctest` is a lightweight C++ testing framework used in `cpprl` for unit testing. Tests are often placed directly within the source files alongside the code they test, as seen in `RolloutStorage` [src/storage.cpp:579-582]() and `PolicyImpl` [src/model/policy.cpp:152-153](). This inline testing approach helps ensure that tests are kept up-to-date with the code.

Sources:
* [src/storage.cpp:579-582]()
* [src/model/policy.cpp:152-153]()
* [README.md:71]()

### LibTorch
LibTorch is the C++ frontend for PyTorch, providing a comprehensive library for building and deploying deep learning models in C++. `cpprl` is built entirely on LibTorch [README.md:7](), leveraging its tensor operations, automatic differentiation, and neural network modules. All tensor manipulations and model definitions in `cpprl` are done using LibTorch APIs.

Sources:
* [README.md:7]()
* [README.md:49]()