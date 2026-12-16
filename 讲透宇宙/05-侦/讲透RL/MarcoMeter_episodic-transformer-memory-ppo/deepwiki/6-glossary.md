<!-- source: DeepWiki mcp.deepwiki.com · repo MarcoMeter/episodic-transformer-memory-ppo · page 6 Glossary · fetched 2026-12-07 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [buffer.py](buffer.py)
- [enjoy.py](enjoy.py)
- [environments/memory_gym_env.py](environments/memory_gym_env.py)
- [environments/poc_memory_env.py](environments/poc_memory_env.py)
- [model.py](model.py)
- [trainer.py](trainer.py)
- [transformer.py](transformer.py)
- [utils.py](utils.py)
- [worker.py](worker.py)

</details>



This glossary defines technical terms, abbreviations, and domain-specific concepts used throughout the `episodic-transformer-memory-ppo` codebase. It serves as a reference for onboarding engineers to understand how Reinforcement Learning (RL) concepts are mapped to specific software implementations.

## Architectural Concepts

### Episodic Transformer Memory
A mechanism that allows the agent to store and retrieve information from previous steps within the current episode using a Transformer architecture. Unlike standard RNNs (like LSTMs), it uses a sliding window of past hidden states to provide temporal context [README.md:93-95]().

### GTrXL (Gated Transformer-XL)
An architectural variant of the Transformer-XL that replaces standard residual connections with GRU-style gating [transformer.py:102-105](). This stabilizes training in RL by allowing the model to more easily learn identity mappings via a learnable `gtrxl_bias` [transformer.py:214-220]().

### Generalized Advantage Estimation (GAE)
An algorithm used to estimate the "advantage" of taking a specific action. It balances the variance of Monte Carlo returns with the bias of Temporal Difference (TD) targets using the $\lambda$ (lamda) and $\gamma$ (gamma) hyperparameters [buffer.py:95-113]().

## Code Entity Space Mapping

The following diagrams bridge the gap between abstract RL concepts and the specific classes/functions implemented in this repository.

### Data Flow: Environment to Trainer
This diagram shows how observations move from the environment through workers into the training buffer.

```mermaid
graph TD
    subgraph "Environment Space"
        A["worker_process (worker.py)"] -->|cmd: step| B["Environment (utils.py)"]
        B -->|obs, reward, done| A
    end

    subgraph "Worker Space"
        C["Worker (worker.py)"] ---|Pipe| A
    end

    subgraph "Trainer Space"
        D["PPOTrainer (trainer.py)"] -->|_sample_training_data| C
        D -->|store| E["Buffer (buffer.py)"]
        E -->|mini_batch_generator| F["_train_mini_batch (trainer.py)"]
    end
```
**Sources:** [worker.py:6-35](), [trainer.py:114-118](), [buffer.py:72-94]()

### Model Components: Actor-Critic with Memory
This diagram maps the neural network architecture to specific class members and logic in `model.py`.

```mermaid
graph LR
    subgraph "model.py: ActorCriticModel"
        Obs["obs (Tensor)"] --> Encoder["conv1, conv2, conv3 (CNN)"]
        Encoder --> Hidden["lin_hidden (Linear)"]
        
        subgraph "transformer.py: Transformer"
            Hidden --> Blocks["transformer_blocks (ModuleList)"]
            Mem["memory (Tensor)"] --> Blocks
        end
        
        Blocks --> PolicyHead["lin_policy -> policy_branches"]
        Blocks --> ValueHead["lin_value -> value"]
        
        PolicyHead --> Pi["pi (Categorical)"]
        ValueHead --> Val["value (Tensor)"]
    end
```
**Sources:** [model.py:27-70](), [model.py:85-112](), [transformer.py:236-258]()

## Terminology Table

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Advantage** | The relative benefit of an action compared to the average action in a state. | `self.advantages` in [buffer.py:36]() |
| **Beta** | The entropy bonus coefficient used to encourage exploration by penalizing deterministic policies. | `beta_schedule` in [trainer.py:31]() |
| **Causal Mask** | A lower-triangular matrix used in attention to prevent the model from "looking into the future." | `memory_mask` in [enjoy.py:21]() |
| **Embed Dim** | The size of the vector representation for each token/step within the Transformer. | `embed_dim` in [transformer.py:18]() |
| **Memory Length** | The size of the sliding window (number of past steps) the Transformer can attend to. | `memory_length` in [buffer.py:25]() |
| **Multi-Discrete** | An action space consisting of multiple categorical branches (e.g., move and rotate). | `policy_branches` in [model.py:61-65]() |
| **Orthogonal Init** | A weight initialization technique used to maintain the variance of signals through deep networks. | `nn.init.orthogonal_` in [model.py:33-35]() |
| **Polynomial Decay** | A schedule that reduces hyperparameters (like learning rate) over time based on a power function. | `polynomial_decay` in [utils.py:32-50]() |
| **Relative Positional Encoding** | Encoding the distance between steps rather than their absolute position in the episode. | `SinusoidalPosition` in [transformer.py:174]() |
| **Worker** | A separate process running an environment instance to parallelize data collection. | `class Worker` in [worker.py:36-48]() |

## Implementation Details

### Memory Indexing Logic
The `memory_indices` tensor is a critical component for the sliding window mechanism. It maps the current timestep `t` to a sequence of indices that slice the `memory` tensor.

*   **Initialization:** During setup, a matrix of indices is pre-calculated to handle both the initial steps (where memory is padded) and the sliding window for later steps [trainer.py:88-99]().
*   **Usage:** During the forward pass, `batched_index_select` uses these indices to retrieve the correct temporal context from the global episodic memory [model.py:100](), [utils.py:52-75]().

### Gating Mechanism
The `GRUGate` class implements the gating logic for GTrXL. It uses a reset gate and an update gate to combine the input identity with the transformed signal.
*   **Reset Gate:** Determines how much of the previous state to forget.
*   **Update Gate:** Determines how much of the new candidate state to incorporate.
*   **Code Pointer:** [transformer.py:214-234]()

**Sources:** [transformer.py:174-234](), [trainer.py:88-99](), [model.py:100](), [utils.py:52-75]()