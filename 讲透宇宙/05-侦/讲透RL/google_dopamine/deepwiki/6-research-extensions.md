<!-- source: DeepWiki mcp.deepwiki.com · repo google/dopamine · page 6 Research Extensions · fetched 2026-11-13 -->

# Research Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/labs/atari_100k/README.md](dopamine/labs/atari_100k/README.md)
- [dopamine/labs/atari_100k/configs/DER.gin](dopamine/labs/atari_100k/configs/DER.gin)
- [dopamine/labs/atari_100k/eval_run_experiment.py](dopamine/labs/atari_100k/eval_run_experiment.py)
- [dopamine/labs/atari_100k/train.py](dopamine/labs/atari_100k/train.py)
- [dopamine/labs/offline_rl/jax/configs/jax_classy_cql.gin](dopamine/labs/offline_rl/jax/configs/jax_classy_cql.gin)
- [dopamine/labs/offline_rl/jax/networks.py](dopamine/labs/offline_rl/jax/networks.py)
- [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py](dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py)
- [dopamine/labs/offline_rl/jax/train.py](dopamine/labs/offline_rl/jax/train.py)
- [dopamine/labs/offline_rl/rlu_tfds/tfds_atari_utils.py](dopamine/labs/offline_rl/rlu_tfds/tfds_atari_utils.py)
- [tests/dopamine/labs/atari_100k/train_test.py](tests/dopamine/labs/atari_100k/train_test.py)
- [tests/dopamine/labs/offline_rl/jax/offline_agent_test.py](tests/dopamine/labs/offline_rl/jax/offline_agent_test.py)

</details>



This document provides an overview of the specialized research components and experimental extensions available in the Dopamine framework. These extensions build upon the core reinforcement learning functionality to address specific research challenges and incorporate recent advances in the field.

For information about the core agent implementations, see [Agent Implementations](#2). For experiment running basics, see [Experiment Running](#4).

## Atari 100k Benchmark

The Atari 100k benchmark evaluates agents after training on only 100k environment steps (400k frames of interaction), representing a more data-efficient evaluation protocol compared to the traditional 200M frames used in standard Atari benchmarks. This benchmark was introduced in the "Model-based Reinforcement Learning for Atari" paper by Kaiser et al. (2019) and has become a standard for evaluating data-efficient RL algorithms.

Dopamine provides implementations of several state-of-the-art agents for this benchmark:

```mermaid
graph TD
    subgraph "Atari100k Agents"
        FullRainbow["JaxFullRainbowAgent"]
        Atari100kRainbow["Atari100kRainbowAgent"] --> DER["DER \n(Data Efficient Rainbow)"]
        Atari100kRainbow --> OTRainbow["OTRainbow \n(Over-trained Rainbow)"]
        Atari100kRainbow --> DrQ["DrQ \n(Data-regularized Q)"]
        Atari100kRainbow --> DrQEps["DrQ(ε)"]
        
        SPR["SPRAgent"]
    end

    FullRainbow --> Atari100kRainbow
    
    subgraph "Evaluation"
        MaxEpisodeEval["MaxEpisodeEvalRunner"]
        DataEfficientRunner["DataEfficientAtariRunner"]
    end
```

Sources: [dopamine/labs/atari_100k/README.md](), [dopamine/labs/atari_100k/train.py:38-43](), [dopamine/labs/atari_100k/train.py:70-87]()

### Agent Variants

1. **DER (Data Efficient Rainbow)**: An optimized Rainbow agent with parameter settings designed for sample efficiency.
   
2. **OTRainbow (Over-trained Rainbow)**: Based on Kielak (2020), this agent uses longer training on a limited amount of data.
   
3. **DrQ (Data-regularized Q)**: Incorporates image augmentation as a regularization technique to improve sample efficiency.
   
4. **DrQ(ε)**: A variant of DrQ with modified exploration strategy as described in Agarwal et al. (2021).
   
5. **SPR (Self-Predictive Representations)**: Uses self-supervised representation learning to improve sample efficiency.

All Atari 100k agents are built upon the `JaxFullRainbowAgent` with specific optimizations for data efficiency.

Sources: [dopamine/labs/atari_100k/README.md:7-11](), [dopamine/labs/atari_100k/train.py:70-75]()

### Evaluation Method

The Atari 100k benchmark uses a specialized evaluation runner that differs from the standard evaluation in Dopamine:

1. **MaxEpisodeEvalRunner**: Evaluates agents based on a fixed number of episodes rather than a fixed number of steps.
   - Uses 100 evaluation episodes by default
   - Incorporates random no-op starts for evaluation

2. **DataEfficientAtariRunner**: A more optimized runner that ensures precise training step counts and parallel evaluation for faster runs.

Sources: [dopamine/labs/atari_100k/eval_run_experiment.py:26-127](), [dopamine/labs/atari_100k/train.py:108-116]()

### Usage

To run an Atari 100k agent, use the entry point in `dopamine/labs/atari_100k/train.py` with the appropriate configuration file:

```
python -um dopamine.labs.atari_100k.train \
  --base_dir /tmp/dopamine_runs \
  --gin_files dopamine/labs/atari_100k/configs/DER.gin
```

Agent configurations can be found in the `dopamine/labs/atari_100k/configs/` directory.

Sources: [dopamine/labs/atari_100k/README.md:17-25](), [dopamine/labs/atari_100k/train.py:92-117]()

## Offline Reinforcement Learning

Offline RL (or batch RL) focuses on learning policies from fixed datasets of previously collected experiences without further environment interaction. This is particularly important for applications where online interaction is expensive, risky, or impractical.

Dopamine's offline RL extensions provide implementations of several modern offline RL algorithms and components:

```mermaid
graph TD
    subgraph "Offline Agents"
        OD["OfflineDQNAgent"]
        ODR3["OfflineJaxDR3Agent"]
        ORainbow["OfflineJaxRainbowAgent"]
        OCQL["OfflineClassyCQLAgent"]
        RCB["JaxReturnConditionedBCAgent"]
    end
    
    subgraph "Replay System"
        JFR["JaxFixedReplayBuffer"]
        JFRT["JaxFixedReplayBufferTFDS"]
        TRLU["TFDS RLU Datasets"]
        
        JFR --- JFRT
        JFRT --- TRLU
    end
    
    subgraph "Networks"
        PRN["ParameterizedRainbowNetwork"]
        DQNR["JAXDQNNetworkWithRepresentations"]
        IEN["ImpalaEncoder"]
        
        PRN --> IEN
    end
    
    OD --> JFR
    ODR3 --> JFR
    ORainbow --> JFR
    OCQL --> JFRT
    OCQL --> PRN
    RCB --> JFR
```

Sources: [dopamine/labs/offline_rl/jax/train.py:62-105](), [dopamine/labs/offline_rl/jax/networks.py:110-276](), [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:208-240]()

### Agent Implementations

1. **OfflineJaxDQNAgent**: Basic DQN agent adapted for offline learning.

2. **OfflineJaxDR3Agent**: Incorporates DR3 (Decorrelate Representation via Regularized Optimization) for better representation learning in offline settings.

3. **OfflineJaxRainbowAgent**: Offline variant of the Rainbow agent.

4. **OfflineClassyCQLAgent**: Combines TD learning with behavioral cloning (similar to Conservative Q-Learning) and supports various distribution representation techniques:
   - Different target types: Q-learning, SARSA, or Monte Carlo returns
   - Various histogram loss functions: HL-Gauss, Two-hot, Binary cross-entropy, or Scalar Q-values

5. **JaxReturnConditionedBCAgent**: Behavioral cloning agent conditioned on expected returns.

Sources: [dopamine/labs/offline_rl/jax/train.py:79-88](), [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:208-314](), [tests/dopamine/labs/offline_rl/jax/offline_agent_test.py:73-82]()

### Replay System for Offline RL

Offline RL requires loading pre-collected datasets, which Dopamine handles via:

1. **JaxFixedReplayBuffer**: Loads data from stored transitions.

2. **JaxFixedReplayBufferTFDS**: Integrates with TensorFlow Datasets (TFDS) to load standard offline RL datasets.

3. **RLU TFDS Utilities**: Helper functions for working with RL Unplugged datasets, particularly Atari datasets, including:
   - Converting episodes to transitions
   - Adding return-to-go calculations
   - Creating subsampled datasets
   - Batch processing utilities

Sources: [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:385-426](), [dopamine/labs/offline_rl/rlu_tfds/tfds_atari_utils.py:21-188]()

### Network Architectures for Offline RL

1. **ParameterizedRainbowNetwork**: A flexible network architecture supporting:
   - Distributional representations
   - Optional dueling architecture
   - Choice between CNN or IMPALA encoders
   - Return conditioning

2. **ImpalaEncoder**: An encoder architecture based on the IMPALA deep RL agent, featuring:
   - Stacked residual blocks
   - Scalable width parameter
   - Proper representation normalization

Sources: [dopamine/labs/offline_rl/jax/networks.py:110-276](), [dopamine/labs/offline_rl/jax/networks.py:47-83]()

### Usage

To run an offline RL experiment, use the entry point in `dopamine/labs/offline_rl/jax/train.py` with the appropriate configuration:

```
python -um dopamine.labs.offline_rl.jax.train \
  --base_dir /tmp/offline_dopamine_runs \
  --gin_files dopamine/labs/offline_rl/jax/configs/jax_classy_cql.gin \
  --agent_name jax_classy_cql \
  --replay_dir /path/to/dataset
```

Sources: [dopamine/labs/offline_rl/jax/train.py:92-154](), [dopamine/labs/offline_rl/jax/configs/jax_classy_cql.gin]()

## Advanced Network Architectures

Dopamine includes several advanced network architectures designed for reinforcement learning research:

```mermaid
flowchart TD
    subgraph "Network Components"
        direction TB
        Encoders["Encoders"]
        ValueHeads["Value Heads"]
        LossFunctions["Loss Functions"]
        
        Encoders --- ValueHeads
        ValueHeads --- LossFunctions
    end
    
    subgraph "Encoders"
        direction TB
        CNN["CNNEncoder \n(DQN-style)"]
        IMP["ImpalaEncoder \n(Residual blocks)"]
        Stack["Stack \n(Pooling and conv blocks)"]
        
        IMP --> Stack
    end
    
    subgraph "Value Heads"
        direction TB
        Standard["Standard Q-values"]
        Dueling["Dueling Architecture"]
        Distributional["Distributional (C51)"]
        ClassyDist["Classy Distribution"]
    end
    
    subgraph "Loss Functions"
        direction TB
        HL_Gauss["HL_Gauss"]
        TwoHot["TwoHot"]
        BC["BinaryCrossEntropy"]
        Scalar["Scalar Q-values"]
    end
```

Sources: [dopamine/labs/offline_rl/jax/networks.py:85-109](), [dopamine/labs/offline_rl/jax/networks.py:110-132](), [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:41-46]()

### Key Network Architectures

1. **CNNEncoder**: A standard convolutional encoder similar to the DQN network architecture:
   - Configurable channels, kernels, and strides
   - Scalable width parameter

2. **ImpalaEncoder**: An encoder architecture based on the IMPALA agent:
   - Stacked residual blocks with pooling
   - Better gradient flow for deep networks
   - Scalable width and depth parameters

3. **ParameterizedRainbowNetwork**: A flexible network combining various components:
   - Choice of encoder architecture
   - Optional distributional representation
   - Support for value transformation (histogram losses)
   - Return conditioning for return-based agents

4. **Distributional Representations**:
   - Gaussian histogram loss (HL_Gauss)
   - Two-hot encoding for improved value approximation
   - Binary cross-entropy losses
   - Standard scalar Q-values

Sources: [dopamine/labs/offline_rl/jax/networks.py:85-109](), [dopamine/labs/offline_rl/jax/networks.py:110-132](), [dopamine/labs/offline_rl/jax/networks.py:211-276](), [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:41-46](), [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:272-302]()

## Integration with Other Systems

Dopamine's research extensions are designed to integrate with other machine learning frameworks and systems:

1. **TensorFlow Datasets (TFDS)**: Integration with TFDS for loading standard offline RL datasets, particularly from the RL Unplugged collection.

2. **JAX Optimization Libraries**: Uses JAX and Optax for efficient optimization and automatic differentiation.

3. **Gin Configuration**: All research extensions leverage Gin configuration for flexible hyperparameter tuning without code changes.

4. **Checkpoint and Logging System**: Integration with TensorBoard for tracking training progress and visualizing results.

Sources: [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:385-426](), [dopamine/labs/offline_rl/rlu_tfds/tfds_atari_utils.py:101-165](), [dopamine/labs/atari_100k/train.py:92-116]()

## Future Directions

The research extensions in Dopamine continue to evolve with the field of reinforcement learning. Some areas of active development include:

1. **More Data-Efficient Algorithms**: Further improvements to sample efficiency in RL agents.

2. **Additional Offline RL Methods**: Implementations of newer offline RL algorithms as they are developed.

3. **Advanced Representation Learning**: Integration of more sophisticated representation learning techniques.

4. **Real-World Applications**: Extensions to handle more complex and realistic environments beyond Atari.

---

