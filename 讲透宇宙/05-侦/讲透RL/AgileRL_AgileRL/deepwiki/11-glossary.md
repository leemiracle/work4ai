<!-- source: DeepWiki mcp.deepwiki.com · repo AgileRL/AgileRL · page 11 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/reusable-linux.yml](.github/workflows/reusable-linux.yml)
- [.github/workflows/reusable-type-checks.yml](.github/workflows/reusable-type-checks.yml)
- [README.md](README.md)
- [agilerl/algorithms/core/base.py](agilerl/algorithms/core/base.py)
- [agilerl/algorithms/dpo.py](agilerl/algorithms/dpo.py)
- [agilerl/algorithms/grpo.py](agilerl/algorithms/grpo.py)
- [agilerl/algorithms/ppo_llm.py](agilerl/algorithms/ppo_llm.py)
- [agilerl/algorithms/reinforce_llm.py](agilerl/algorithms/reinforce_llm.py)
- [agilerl/algorithms/sft.py](agilerl/algorithms/sft.py)
- [agilerl/hpo/mutation.py](agilerl/hpo/mutation.py)
- [agilerl/protocols.py](agilerl/protocols.py)
- [agilerl/utils/algo_utils.py](agilerl/utils/algo_utils.py)
- [agilerl/utils/llm_utils.py](agilerl/utils/llm_utils.py)
- [agilerl/utils/utils.py](agilerl/utils/utils.py)
- [docs/get_started/index.rst](docs/get_started/index.rst)
- [tests/test_algorithms/test_core_base.py](tests/test_algorithms/test_core_base.py)
- [tests/test_algorithms/test_llms/test_dpo.py](tests/test_algorithms/test_llms/test_dpo.py)
- [tests/test_algorithms/test_llms/test_grpo.py](tests/test_algorithms/test_llms/test_grpo.py)
- [tests/test_check_extras.py](tests/test_check_extras.py)
- [tests/test_hpo/test_mutation.py](tests/test_hpo/test_mutation.py)
- [tests/test_utils/test_algo_utils.py](tests/test_utils/test_algo_utils.py)
- [tests/test_utils/test_llm_utils.py](tests/test_utils/test_llm_utils.py)

</details>



This page defines key terms, jargon, and abbreviations specific to the AgileRL codebase. It aims to provide a clear understanding of the concepts and their implementation within the framework, with direct references to the relevant code.

## Core Concepts

### EvolvableAlgorithm
The base class for all RL algorithms in AgileRL that can undergo evolutionary hyperparameter optimization (HPO). It provides common interfaces for agent initialization, learning, and checkpointing.
Sources: [agilerl/algorithms/core/base.py:1-6398]()

### LLMAlgorithm
A specialized subclass of `EvolvableAlgorithm` designed for Large Language Model (LLM) post-training algorithms. It extends the base functionality with LLM-specific features like tokenization, generation, and LoRA integration.
Sources: [agilerl/algorithms/core/base.py:1-6398]()

### Mutations
The central class responsible for applying evolutionary mutations to a population of `EvolvableAlgorithm` agents. It orchestrates various mutation types, including architecture, parameter, activation, and RL hyperparameter mutations.
Sources: [agilerl/hpo/mutation.py:59-121]()

#### Mutation Types

AgileRL supports several types of mutations to evolve agents:

*   **Architecture Mutation**: Modifies the neural network structure by adding layers or nodes. Weights are preserved where possible, and new capacity is initialized to maintain function.
    Sources: [agilerl/hpo/mutation.py:65-67]()
*   **Parameter Mutation**: Applies Gaussian noise to network weights, often preceded by a reset of dormant neurons using ReGraMa.
    Sources: [agilerl/hpo/mutation.py:68-69]()
*   **Activation Layer Mutation**: Changes the activation function of network layers.
    Sources: [agilerl/hpo/mutation.py:70-71]()
*   **RL Hyperparameter Mutation**: Adjusts learning hyperparameters such as learning rate or batch size.
    Sources: [agilerl/hpo/mutation.py:72-73]()

**Mutation Process Flow**
```mermaid
graph TD
    A[Mutations.mutation()] --> B{Sample Mutation Type};
    B -- "Architecture" --> C[Mutations._architecture_mutation()];
    B -- "Parameters" --> D[Mutations._parameters_mutation()];
    B -- "Activation" --> E[Mutations._activation_mutation()];
    B -- "RL Hyperparameter" --> F[Mutations._rl_hp_mutation()];
    B -- "No Mutation" --> G[Return Original Agent];
    C --> H[Modify Network Architecture];
    D --> I[Apply Gaussian Noise to Weights];
    E --> J[Change Activation Function];
    F --> K[Adjust RL Hyperparameters];
    H --> L[Return Mutated Agent];
    I --> L;
    J --> L;
    K --> L;
```
Sources: [agilerl/hpo/mutation.py:59-121]()

### Population
A collection of `EvolvableAlgorithm` agents that undergo evolutionary processes. The `Population` class manages the agents, their fitness scores, and facilitates operations like selection and mutation.
Sources: [agilerl/utils/utils.py:50-50]()

### Tournament Selection
A selection strategy used in evolutionary algorithms where agents compete in tournaments, and the winners are chosen for the next generation. AgileRL's implementation supports elitism and multi-frequency PBT subpopulations.
Sources: [agilerl/hpo/tournament.py](), [agilerl/utils/utils.py:48-48]()

## Algorithms

### Classic RL Algorithms

AgileRL provides implementations for a variety of classic Reinforcement Learning algorithms.

*   **DQN (Deep Q-Network)**: An off-policy, value-based algorithm for discrete action spaces.
    Sources: [agilerl/algorithms/dqn.py]()
*   **Rainbow DQN**: An extension of DQN incorporating several improvements like Double DQN, Prioritized Replay, Dueling Networks, Multi-step Learning, and Distributional RL.
    Sources: [agilerl/algorithms/rainbow_dqn.py]()
*   **DDPG (Deep Deterministic Policy Gradient)**: An off-policy, actor-critic algorithm for continuous action spaces.
    Sources: [agilerl/algorithms/ddpg.py]()
*   **TD3 (Twin Delayed DDPG)**: An extension of DDPG that addresses overestimation bias and improves robustness.
    Sources: [agilerl/algorithms/td3.py]()
*   **PPO (Proximal Policy Optimization)**: An on-policy, actor-critic algorithm known for its stability and performance.
    Sources: [agilerl/algorithms/ppo.py]()
*   **CQN (Categorical Q-Network)**: A distributional RL algorithm that models the full distribution of returns.
    Sources: [agilerl/algorithms/cqn.py]()

### Multi-Agent RL Algorithms

*   **MADDPG (Multi-Agent Deep Deterministic Policy Gradient)**: An extension of DDPG for multi-agent environments.
    Sources: [agilerl/algorithms/maddpg.py]()
*   **MATD3 (Multi-Agent Twin Delayed DDPG)**: An extension of TD3 for multi-agent environments.
    Sources: [agilerl/algorithms/matd3.py]()
*   **IPPO (Independent Proximal Policy Optimization)**: Applies PPO independently to each agent in a multi-agent setting.
    Sources: [agilerl/algorithms/ippo.py]()

### Offline RL Algorithms

*   **CQL (Conservative Q-Learning)**: An offline RL algorithm that aims to prevent Q-value overestimation by penalizing Q-values of actions not present in the dataset.
    Sources: [agilerl/algorithms/cql.py]()
*   **ILQL (Implicit Q-Learning)**: An offline RL algorithm that learns a Q-function and a policy implicitly from a dataset.
    Sources: [agilerl/algorithms/ilql.py]()

### Contextual Bandits

*   **NeuralUCB (Neural Upper Confidence Bound)**: A neural network-based approach for contextual bandit problems using the UCB exploration strategy.
    Sources: [agilerl/algorithms/neural_ucb.py]()
*   **NeuralTS (Neural Thompson Sampling)**: A neural network-based approach for contextual bandit problems using the Thompson Sampling exploration strategy.
    Sources: [agilerl/algorithms/neural_ts.py]()

### LLM Post-Training Algorithms

AgileRL offers a comprehensive suite of algorithms for fine-tuning Large Language Models.

*   **SFT (Supervised Fine-Tuning)**: A foundational step in LLM post-training, where the model is fine-tuned on a dataset of high-quality examples.
    Sources: [agilerl/algorithms/sft.py]()
*   **DPO (Direct Preference Optimization)**: An algorithm that directly optimizes a policy to align with human preferences, bypassing the need for a reward model.
    Sources: [agilerl/algorithms/dpo.py]()
*   **GRPO (Group Relative Policy Optimization)**: An LLM-specific RL algorithm for fine-tuning, focusing on group-wise policy optimization.
    Sources: [agilerl/algorithms/grpo.py:170-173]()
*   **GSPO (Group Symmetric Policy Optimization)**: A variant of GRPO that emphasizes symmetric policy updates.
    Sources: [agilerl/algorithms/gspo.py]()
*   **CISPO (Clipped Importance Sampled Policy Optimization)**: An LLM-specific RL algorithm that uses clipped importance sampling for stable updates.
    Sources: [agilerl/algorithms/cispo.py]()
*   **LLMPPO (LLM Proximal Policy Optimization)**: An adaptation of PPO for LLM fine-tuning.
    Sources: [agilerl/algorithms/ppo_llm.py]()
*   **LLMREINFORCE (LLM REINFORCE)**: An adaptation of the REINFORCE algorithm for LLM fine-tuning.
    Sources: [agilerl/algorithms/reinforce_llm.py]()

**LLM Post-Training Algorithm Hierarchy**
```mermaid
graph TD
    A[LLMAlgorithm] --> B[SFT];
    A --> C[DPO];
    A --> D[GRPO];
    A --> E[GSPO];
    A --> F[CISPO];
    A --> G[LLMPPO];
    A --> H[LLMREINFORCE];
```
Sources: [agilerl/algorithms/core/base.py:1-6398](), [agilerl/algorithms/sft.py](), [agilerl/algorithms/dpo.py](), [agilerl/algorithms/grpo.py:170-173](), [agilerl/algorithms/gspo.py](), [agilerl/algorithms/cispo.py](), [agilerl/algorithms/ppo_llm.py](), [agilerl/algorithms/reinforce_llm.py]()

## LLM-Specific Terms

### LoRA (Low-Rank Adaptation)
A parameter-efficient fine-tuning technique that injects small, trainable low-rank matrices into the layers of a pre-trained LLM, significantly reducing the number of trainable parameters and memory footprint.
Sources: [README.md:36-37](), [agilerl/utils/utils.py:111-134]()

### QLoRA (Quantized Low-Rank Adaptation)
An extension of LoRA that quantizes the pre-trained model to 4-bit, allowing for fine-tuning of much larger models on consumer GPUs.
Sources: [README.md:36-37]()

### vLLM
A fast and efficient LLM serving engine used by AgileRL for rapid generation during rollouts. It can be colocated with the trainer on a single GPU for optimized performance.
Sources: [README.md:40-40](), [agilerl/algorithms/core/base.py:211-216]()

### Fused Kernels
Optimized CUDA kernels that combine multiple operations into a single kernel launch, reducing overhead and improving performance. AgileRL uses fused kernels for operations like log-probability calculation and LoRA.
Sources: [agilerl/algorithms/core/base.py:49-51](), [agilerl/algorithms/grpo.py:24-28]()

### `LigerFusedLinearGRPOFunction`
A specific fused kernel implementation from the `liger-kernel` library used in GRPO for efficient calculation of the GRPO loss.
Sources: [agilerl/algorithms/grpo.py:24-28]()

### `NUM_ITEMS_PARAM`
A parameter name used in fused kernels, particularly `LigerFusedLinearGRPOFunction`, to specify the number of items in a batch for normalization purposes.
Sources: [agilerl/algorithms/grpo.py:81-81]()

## Training and Infrastructure

### Arena
AgileRL's companion platform for managed cluster training and deployment of RL agents and LLMs. It provides a CLI for interacting with the platform, submitting experiments, and deploying models.
Sources: [README.md:14-14](), [README.md:75-85]()

### `arena` CLI
The command-line interface tool for interacting with the AgileRL Arena platform. It allows users to log in, list supported models, submit experiments, deploy agents, and generate text.
Sources: [README.md:75-85]()

### `FSDPConfig`
A configuration object for PyTorch's Fully Sharded Data Parallel (FSDP) strategy, used for distributed training of large models.
Sources: [agilerl/algorithms/core/base.py:67-67]()

### `Accelerator`
A utility from the HuggingFace Accelerate library that simplifies distributed training, mixed precision training, and other advanced training setups.
Sources: [agilerl/hpo/mutation.py:101-102](), [agilerl/algorithms/core/base.py:38-38]()

### `HyperparameterConfig`
A configuration object that defines the range and types of hyperparameters that can be mutated during evolutionary hyperparameter optimization.
Sources: [agilerl/algorithms/core/registry.py:54-54]()

### `EvolvableModule`
A base class for neural network modules in AgileRL that are designed to be evolvable, meaning their architecture or parameters can be mutated during HPO.
Sources: [agilerl/modules/base.py](), [agilerl/algorithms/core/base.py:84-84]()

### `ModuleDict`
A dictionary-like container for `EvolvableModule` instances, often used to manage multiple networks within an agent or in multi-agent settings.
Sources: [agilerl/modules/module_dict.py](), [agilerl/algorithms/core/base.py:84-84]()

## Utilities

### `_is_readonly_property`
A utility function that checks if a given attribute of an object is a read-only property. This is important for checkpointing to avoid attempting to set attributes that cannot be modified.
Sources: [agilerl/algorithms/core/base.py:228-235]()

### `get_checkpoint_dict`
A function that generates a dictionary containing the state of an `EvolvableAlgorithm` agent suitable for checkpointing. It handles various components like networks, optimizers, and excludes non-serializable or read-only attributes.
Sources: [tests/test_algorithms/test_core_base.py:126-127]()

### `configure_tf32_precision`
A utility function that configures TF32 (TensorFloat-32) precision for CUDA operations, optimizing performance on compatible hardware.
Sources: [agilerl/utils/algo_utils.py:167-174]()

### `check_supported_space`
A utility function that validates if a given Gymnasium observation space is supported by AgileRL, raising an error for unsupported types like `Graph` or nested `Tuple`/`Dict` spaces.
Sources: [agilerl/utils/algo_utils.py:177-206]()

### `polyak_update`
A function that performs a Polyak (soft) update of target network parameters towards source network parameters, commonly used in DDPG and TD3.
Sources: [agilerl/utils/algo_utils.py:128-139]()

### `adam_kwargs`
A utility function that augments Adam optimizer keyword arguments, specifically adding `fused=True` when the fused CUDA kernel is usable for performance optimization.
Sources: [agilerl/utils/algo_utils.py:141-164]()

### `_lora_config_from_init_hp`
A utility function that constructs a `peft.LoraConfig` object from a dictionary of initial hyperparameters (`INIT_HP`), extracting relevant LoRA-specific settings.
Sources: [agilerl/utils/utils.py:111-134]()

### `_prepare_llm_algo_kwargs`
A utility function that merges tokenizer, model, and LoRA defaults into the algorithm's keyword arguments, preparing them for LLM algorithm initialization.
Sources: [agilerl/utils/utils.py:136-189]()

### `LLM_RL_COMMON_METRIC_NAMES`
A tuple listing common metric names reported by all LLM RL `learn` methods (GRPO, PPO, REINFORCE), such as `loss`, `entropy`, and `completion_length`.
Sources: [agilerl/utils/llm_utils.py:99-104]()

### `GRPO_METRIC_NAMES`
A tuple listing GRPO-specific diagnostic metric names, including KL divergence, clip fraction, advantage statistics, and gradient norms.
Sources: [agilerl/utils/llm_utils.py:106-127]()

### `PPO_METRIC_NAMES`
A tuple listing PPO-specific diagnostic metric names, such as policy loss, value loss, KL divergence, and clip fraction.
Sources: [agilerl/utils/llm_utils.py:129-135]()

### `REINFORCE_METRIC_NAMES`
A tuple listing REINFORCE-specific diagnostic metric names, including KL divergence and policy loss.
Sources: [agilerl/utils/llm_utils.py:137-141]()

### `VLLM_IS_METRIC_NAMES`
A tuple listing diagnostic metric names related to sampling mismatch between the trainer and vLLM, including logprob gaps and importance ratio statistics.
Sources: [agilerl/utils/llm_utils.py:143-151]()

### `BNB_QUANT_PRESETS`
A set of accepted string aliases for bitsandbytes quantization presets (e.g., "int8", "nf4").
Sources: [agilerl/utils/llm_utils.py:153-161]()

### `CLIPPABLE_LINEAR_WRAPPER_SUFFIX`
A string constant used to identify specific linear layer wrappers in models like Gemma 4, which require special handling for PEFT LoRA targeting.
Sources: [agilerl/utils/llm_utils.py:163-166]()

## Code Entity to Natural Language Mapping

**AgileRL System Components**
```mermaid
graph TD
    subgraph "Evolutionary HPO"
        Mutations["Mutations (agilerl/hpo/mutation.py)"]
        Population["Population (agilerl/population.py)"]
        TournamentSelection["TournamentSelection (agilerl/hpo/tournament.py)"]
    end

    subgraph "RL Algorithms"
        EvolvableAlgorithm["EvolvableAlgorithm (agilerl/algorithms/core/base.py)"]
        SingleAgentAlgorithm["SingleAgentAlgorithm (agilerl/algorithms/core/base.py)"]
        MultiAgentAlgorithm["MultiAgentAlgorithm (agilerl/algorithms/core/base.py)"]
        LLMAlgorithm["LLMAlgorithm (agilerl/algorithms/core/base.py)"]
    end

    subgraph "Neural Networks"
        EvolvableModule["EvolvableModule (agilerl/modules/base.py)"]
        ModuleDict["ModuleDict (agilerl/modules/module_dict.py)"]
    end

    subgraph "LLM Specifics"
        LoRA["LoRA (peft library, integrated via agilerl/utils/utils.py)"]
        vLLM["vLLM (vllm library, integrated via agilerl/algorithms/core/base.py)"]
        FusedKernels["Fused Kernels (liger-kernel, integrated via agilerl/algorithms/grpo.py)"]
    end

    subgraph "Training Infrastructure"
        ArenaCLI["arena CLI (agilerl-arena package)"]
        FSDPConfig["FSDPConfig (agilerl/distributed/fsdp.py)"]
        Accelerator["Accelerator (accelerate library)"]
    end

    Mutations --> EvolvableAlgorithm;
    Population --> EvolvableAlgorithm;
    TournamentSelection --> Population;
    EvolvableAlgorithm --> EvolvableModule;
    EvolvableAlgorithm --> ModuleDict;
    LLMAlgorithm --> LoRA;
    LLMAlgorithm --> vLLM;
    LLMAlgorithm --> FusedKernels;
    ArenaCLI --> FSDPConfig;
    ArenaCLI --> Accelerator;
```
Sources: [agilerl/hpo/mutation.py:59-121](), [agilerl/population.py](), [agilerl/hpo/tournament.py](), [agilerl/algorithms/core/base.py:1-6398](), [agilerl/modules/base.py](), [agilerl/modules/module_dict.py](), [agilerl/utils/utils.py:111-134](), [agilerl/algorithms/core/base.py:211-216](), [agilerl/algorithms/grpo.py:24-28](), [README.md:75-85](), [agilerl/algorithms/core/base.py:67-67](), [agilerl/hpo/mutation.py:101-102]()

**LLM Post-Training Workflow**
```mermaid
graph TD
    A[Start: Pre-trained LLM] --> B{SFT (agilerl/algorithms/sft.py)};
    B --> C{Preference Tuning (DPO, agilerl/algorithms/dpo.py)};
    C --> D{RL Fine-tuning (GRPO, LLMPPO, etc.)};
    D -- "Uses" --> E[LoRA (peft)];
    D -- "Uses" --> F[vLLM for Rollouts];
    D -- "Uses" --> G[Fused Kernels (liger-kernel)];
    D -- "Manages with" --> H[LLMAlgorithm (agilerl/algorithms/core/base.py)];
    H -- "Distributed Training" --> I[FSDPConfig (agilerl/distributed/fsdp.py)];
    H -- "Distributed Training" --> J[Accelerator (accelerate)];
    D --> K[Evolutionary HPO (Mutations, Population)];
    K --> L[Metrics & Logging (agilerl/utils/llm_utils.py)];
    L --> M[End: Deployed Agent (arena CLI)];
```
Sources: [agilerl/algorithms/sft.py](), [agilerl/algorithms/dpo.py](), [agilerl/algorithms/grpo.py:170-173](), [agilerl/algorithms/ppo_llm.py](), [agilerl/utils/utils.py:111-134](), [agilerl/algorithms/core/base.py:211-216](), [agilerl/algorithms/grpo.py:24-28](), [agilerl/algorithms/core/base.py:1-6398](), [agilerl/algorithms/core/base.py:67-67](), [agilerl/hpo/mutation.py:101-102](), [agilerl/hpo/mutation.py:59-121](), [agilerl/population.py](), [agilerl/utils/llm_utils.py:99-151](), [README.md:75-85]()