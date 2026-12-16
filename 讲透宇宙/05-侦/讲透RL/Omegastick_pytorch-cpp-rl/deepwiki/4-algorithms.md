<!-- source: DeepWiki mcp.deepwiki.com · repo Omegastick/pytorch-cpp-rl · page 4 Algorithms · fetched 2026-12-07 -->

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cpprl/algorithms/algorithm.h](include/cpprl/algorithms/algorithm.h)
- [include/cpprl/algorithms/ppo.h](include/cpprl/algorithms/ppo.h)
- [src/algorithms/CMakeLists.txt](src/algorithms/CMakeLists.txt)

</details>



This page provides an overview of the reinforcement learning algorithms implemented in `cpprl`. All algorithms adhere to the `Algorithm` interface, which defines how they interact with collected `RolloutStorage` data to perform policy updates. We will also introduce the `UpdateDatum` struct, used for telemetry.

The `cpprl` library currently implements two popular policy gradient algorithms: Advantage Actor-Critic (A2C) and Proximal Policy Optimization (PPO). Each algorithm has its own dedicated class inheriting from `Algorithm` and is responsible for calculating losses and updating the `Policy` network.

## The `Algorithm` Interface and `UpdateDatum` Telemetry

The `Algorithm` class [include/cpprl/algorithms/algorithm.h:16-22]() serves as the base interface for all reinforcement learning algorithms in `cpprl`. It defines a single pure virtual method, `update`, which takes a `RolloutStorage` object and an optional `decay_level` as input. This method is responsible for performing the policy and value function updates based on the collected experience.

The `update` method returns a `std::vector<UpdateDatum>` [include/cpprl/algorithms/algorithm.h:20](). The `UpdateDatum` struct [include/cpprl/algorithms/algorithm.h:10-14]() is a simple structure containing a `name` (string) and a `value` (float). This mechanism allows algorithms to report various metrics and losses during the update process, which can then be logged or monitored.

```mermaid
classDiagram
    class Algorithm {
        <<interface>>
        +update(RolloutStorage& rollouts, float decay_level): vector~UpdateDatum~
    }
    class UpdateDatum {
        +name: string
        +value: float
    }
    class RolloutStorage {
        // ...
    }

    Algorithm <.. UpdateDatum : "reports"
    Algorithm "1" *-- "1" RolloutStorage : "uses"
```
Sources:
- [include/cpprl/algorithms/algorithm.h:10-14]()
- [include/cpprl/algorithms/algorithm.h:16-22]()
- [include/cpprl/algorithms/algorithm.h:20]()

## Proximal Policy Optimization (PPO)

The `PPO` class [include/cpprl/algorithms/ppo.h:15-37]() implements the Proximal Policy Optimization algorithm. PPO is a policy gradient method that uses a clipped surrogate objective function to ensure that policy updates do not deviate too far from the previous policy, thus improving training stability.

The `PPO` constructor [include/cpprl/algorithms/ppo.h:24-34]() takes several parameters, including `clip_param`, `num_epoch`, `num_mini_batch`, and various loss coefficients (`actor_loss_coef`, `value_loss_coef`, `entropy_coef`). It also manages its own `torch::optim::Adam` optimizer [include/cpprl/algorithms/ppo.h:21]() for updating the policy network. The `update` method [include/cpprl/algorithms/ppo.h:36]() in `PPO` performs multiple epochs over minibatches of the `RolloutStorage` data.

For a detailed explanation of the PPO implementation, including the clipped surrogate objective, epoch and minibatch processing, KL early stopping, and learning rate decay, see [PPO](#4.1).

```mermaid
classDiagram
    class Algorithm {
        <<interface>>
        +update(RolloutStorage& rollouts, float decay_level): vector~UpdateDatum~
    }
    class PPO {
        -policy: Policy&
        -actor_loss_coef: float
        -value_loss_coef: float
        -entropy_coef: float
        -max_grad_norm: float
        -original_learning_rate: float
        -original_clip_param: float
        -kl_target: float
        -num_epoch: int
        -num_mini_batch: int
        -optimizer: unique_ptr~torch::optim::Adam~
        +PPO(...)
        +update(RolloutStorage& rollouts, float decay_level): vector~UpdateDatum~
    }
    class Policy {
        // ...
    }
    class RolloutStorage {
        // ...
    }

    Algorithm <|-- PPO
    PPO "1" *-- "1" Policy : "updates"
    PPO "1" *-- "1" RolloutStorage : "uses"
```
Sources:
- [include/cpprl/algorithms/ppo.h:15-37]()
- [include/cpprl/algorithms/ppo.h:24-34]()
- [include/cpprl/algorithms/ppo.h:21]()
- [include/cpprl/algorithms/ppo.h:36]()

## Advantage Actor-Critic (A2C)

The Advantage Actor-Critic (A2C) algorithm is another policy gradient method implemented in `cpprl`. A2C performs synchronous updates, where the actor (policy) and critic (value function) are updated simultaneously using the same batch of experience.

The A2C implementation focuses on the composition of actor and critic losses, often incorporating an entropy bonus to encourage exploration. It typically uses an RMSprop optimizer for training.

For a detailed explanation of the A2C implementation, including its synchronous update mechanism, loss composition, and testing, see [A2C](#4.2).

Sources:
- [src/algorithms/CMakeLists.txt:2]()

---

