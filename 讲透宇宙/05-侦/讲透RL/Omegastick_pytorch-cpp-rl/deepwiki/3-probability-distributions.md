<!-- source: DeepWiki mcp.deepwiki.com · repo Omegastick/pytorch-cpp-rl · page 3 Probability Distributions · fetched 2026-12-07 -->

# Probability Distributions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cpprl/distributions/distribution.h](include/cpprl/distributions/distribution.h)
- [src/distributions/CMakeLists.txt](src/distributions/CMakeLists.txt)

</details>



This page provides a high-level overview of how probability distributions are abstracted and used within the `cpprl` codebase for action sampling in reinforcement learning agents. The core idea is to provide a unified interface for different types of action spaces (discrete, continuous, multi-binary) while leveraging LibTorch's tensor operations.

The `cpprl` library defines a base `Distribution` class that all specific distribution implementations inherit from. This abstraction allows the policy network to output parameters for a distribution, from which actions can be sampled, and probabilities/log-probabilities can be calculated.

## The `Distribution` Base Class

The `Distribution` abstract base class [include/cpprl/distributions/distribution.h:7-20]() defines the common interface for all probability distributions used in the `cpprl` library. It specifies pure virtual functions that concrete distribution implementations must provide.

```cpp
class Distribution
{
  protected:
    std::vector<int64_t> batch_shape, event_shape;

    std::vector<int64_t> extended_shape(c10::ArrayRef<int64_t> sample_shape);

  public:
    virtual ~Distribution() = 0;

    virtual torch::Tensor entropy() = 0;
    virtual torch::Tensor log_prob(torch::Tensor value) = 0;
    virtual torch::Tensor sample(c10::ArrayRef<int64_t> sample_shape = {}) = 0;
};
```

The key methods are:
*   `entropy()`: Calculates the entropy of the distribution.
*   `log_prob(torch::Tensor value)`: Computes the log-probability of a given `value` under the distribution.
*   `sample(c10::ArrayRef<int64_t> sample_shape = {})`: Draws samples from the distribution.

### Distribution Class Hierarchy
```mermaid
graph TD
    A["Distribution (Abstract Base Class)"] --> B["Categorical"]
    A --> C["Normal"]
    A --> D["Bernoulli"]
```
Sources: [include/cpprl/distributions/distribution.h:7-20]()

## Categorical Distribution

The `Categorical` distribution handles discrete action spaces. It is typically used when an agent needs to choose one action from a finite set of possibilities. The policy network outputs logits or probabilities, which are then used to construct this distribution.

For details on its construction, sampling, log-probability calculation, entropy, and associated tests, see [Categorical Distribution](#3.1).

Sources: [src/distributions/CMakeLists.txt:3]()

## Normal and Bernoulli Distributions

The `Normal` distribution is used for continuous action spaces, often found in environments with "Box" action spaces where actions are real-valued vectors. The policy network typically outputs the mean and standard deviation (or log standard deviation) parameters for this distribution.

The `Bernoulli` distribution is used for multi-binary action spaces, where each component of the action vector is an independent binary choice. The policy network outputs probabilities for each binary choice.

For a detailed explanation of these distributions, their tensor semantics, and how they are used, refer to [Normal and Bernoulli Distributions](#3.2).

Sources: [src/distributions/CMakeLists.txt:2](), [src/distributions/CMakeLists.txt:4]()

## Code Organization

The `Distribution` base class and its concrete implementations are located in the `include/cpprl/distributions` and `src/distributions` directories. The `CMakeLists.txt` file [src/distributions/CMakeLists.txt:1-7]() in `src/distributions` shows how these source files are compiled into the `cpprl` library.

Sources: [src/distributions/CMakeLists.txt:1-7]()

---

