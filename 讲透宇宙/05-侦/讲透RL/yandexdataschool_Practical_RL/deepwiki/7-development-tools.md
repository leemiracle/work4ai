<!-- source: DeepWiki mcp.deepwiki.com · repo yandexdataschool/Practical_RL · page 7 Development Tools · fetched 2026-12-07 -->

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [week01_intro/pong.py](week01_intro/pong.py)
- [week02_value_based/mdp.py](week02_value_based/mdp.py)
- [week04_[recap]_deep_learning/mnist.py](week04_[recap]_deep_learning/mnist.py)
- [week04_[recap]_deep_learning/notmnist.py](week04_[recap]_deep_learning/notmnist.py)
- [week07_seq2seq/basic_model_tf.py](week07_seq2seq/basic_model_tf.py)
- [week07_seq2seq/basic_model_torch.py](week07_seq2seq/basic_model_torch.py)
- [week07_seq2seq/voc.py](week07_seq2seq/voc.py)
- [week08_pomdp/atari_util.py](week08_pomdp/atari_util.py)
- [week08_pomdp/env_pool.py](week08_pomdp/env_pool.py)

</details>



This page documents the development and utility tools included in the Practical_RL repository. These tools provide essential infrastructure for building, testing, and experimenting with reinforcement learning algorithms. Unlike the algorithm implementations, these utilities focus on data processing, environment management, visualization, and common helper functions.

For information about specific reinforcement learning algorithms, please refer to [Fundamental RL Concepts](#2) or [Deep Q-Networks](#3). For environment wrappers specifically for specialized topics like POMDPs, see [Specialized Topics](#6).

## Environment Management Tools

Environment management tools provide standardized interfaces and preprocessing capabilities for different reinforcement learning environments.

### MDP Framework

The repository includes a flexible Markov Decision Process (MDP) framework that serves as the foundation for many of the tabular and basic reinforcement learning algorithms.

```mermaid
classDiagram
    class "MDP" {
        +__init__(transition_probs, rewards, initial_state, seed)
        +get_all_states()
        +get_possible_actions(state)
        +is_terminal(state)
        +get_next_states(state, action)
        +get_transition_prob(state, action, next_state)
        +get_reward(state, action, next_state)
        +reset()
        +step(action)
        +render()
    }
    
    class "FrozenLakeEnv" {
        +__init__(desc, map_name, slip_chance, seed)
        +render()
    }
    
    MDP <|-- FrozenLakeEnv
```

The `MDP` class provides a general framework for defining Markov Decision Processes with the following key features:
- Support for arbitrary state and action spaces
- Methods for defining transition probabilities and rewards
- Standard interface compatible with OpenAI Gym
- Methods for querying the MDP structure

The `FrozenLakeEnv` extends the base MDP class to implement the classic FrozenLake environment with customizable maps and slippage probability.

Sources: [week02_value_based/mdp.py:15-138](), [week02_value_based/mdp.py:140-249]()

### Environment Preprocessing

The repository includes utilities for preprocessing environment observations, particularly for pixel-based environments like Atari games.

```mermaid
classDiagram
    class "PreprocessAtari" {
        +__init__(env, height, width, color, crop, n_frames, dim_order, reward_scale)
        +reset()
        +step(action)
        +update_buffer(img)
        +preproc_image(img)
    }
    
    class "Gymnasium.Wrapper" {
        +__init__(env)
    }
    
    Gymnasium.Wrapper <|-- PreprocessAtari
```

The `PreprocessAtari` wrapper provides:
- Image resizing to a standardized format
- Grayscale conversion (optional)
- Frame stacking for temporal information
- Support for different dimension orderings (PyTorch vs TensorFlow)
- Reward scaling

Sources: [week08_pomdp/atari_util.py:7-63](), [week01_intro/pong.py:14-47]()

### Environment Pooling

For algorithms that benefit from parallel environment interactions, the repository provides an environment pooling mechanism.

```mermaid
flowchart TD
    A["EnvPool"] -->|"creates"| B["Multiple Environments"]
    A -->|"maintains"| C["Agent State"]
    A -->|"provides"| D["interact() method"]
    D -->|"returns"| E["Observation Sequences"]
    D -->|"returns"| F["Action Sequences"]
    D -->|"returns"| G["Reward Sequences"]
    D -->|"returns"| H["Is-alive Sequences"]
```

The `EnvPool` class:
- Maintains multiple parallel environment instances
- Keeps track of agent memory states for recurrent policies
- Handles automatic environment resets when episodes terminate
- Returns batched interaction sessions suitable for batch training

Sources: [week08_pomdp/env_pool.py:11-111]()

## Data Processing Utilities

The repository includes utilities for loading, preprocessing, and manipulating various types of data required for different RL tasks.

### Dataset Loaders

For supervised learning tasks (often used as baselines or for pretraining), the repository includes utilities for loading common datasets.

```mermaid
flowchart TD
    A["load_notmnist()"] -->|"returns"| B["X_train, y_train, X_test, y_test"]
    A -->|"processes"| C["notMNIST_small directory"]
    C -->|"contains"| D["Images of letters A-J"]
    
    E["load_dataset()"] -->|"returns"| F["X_train, y_train, X_val, y_val, X_test, y_test"]
    E -->|"downloads"| G["MNIST files"]
    G -->|"contain"| H["Images of digits 0-9"]
```

Key dataset loading utilities:
- `load_notmnist()`: Loads the notMNIST dataset (letters A-J in different fonts)
- `load_dataset()`: Loads the standard MNIST dataset (handwritten digits)

Both utilities handle:
- Automatic downloading of datasets if missing
- Image preprocessing (resizing, normalization)
- Train/test splitting
- Optional one-hot encoding of labels

Sources: [week04_[recap]_deep_learning/notmnist.py:10-52](), [week04_[recap]_deep_learning/mnist.py:8-58]()

### Sequence Processing

For sequence-based tasks (like those in the seq2seq section), the repository includes utilities for processing text and other sequential data.

```mermaid
classDiagram
    class "Vocab" {
        +__init__(tokens, bos, eos, sep)
        +from_lines(lines, bos, eos, sep)
        +tokenize(string)
        +to_matrix(lines, max_len)
        +to_lines(matrix, crop)
    }
```

The `Vocab` class provides:
- Management of token vocabularies with special tokens (BOS, EOS)
- Tokenization and detokenization of sequences
- Conversion between text and matrix representations
- Padding and cropping of sequences to fixed lengths

Sources: [week07_seq2seq/voc.py:4-72]()

## Neural Network Utilities

The repository contains utilities for building and manipulating neural networks in both PyTorch and TensorFlow.

### Sequence Masking and Processing

For handling variable-length sequences in neural network models:

```mermaid
flowchart LR
    A["infer_mask()"] -->|"creates"| B["Binary mask matrix"]
    C["infer_length()"] -->|"computes"| D["Sequence length vector"]
    E["to_one_hot()"] -->|"converts"| F["Indices to one-hot vectors"]
```

Key utilities:
- `infer_mask`: Creates attention masks based on sequence ending tokens
- `infer_length`: Computes actual sequence lengths for variable-length batches
- `to_one_hot`: Converts integer indices to one-hot encoded vectors

These utilities are available in both PyTorch and TensorFlow implementations, with similar interfaces but framework-specific implementations.

Sources: [week07_seq2seq/basic_model_torch.py:132-185](), [week07_seq2seq/basic_model_tf.py:198-240]()

## Model Architecture Tools

The repository provides building blocks for creating common architectures used in reinforcement learning.

### Basic Sequence Models

For sequence-to-sequence tasks, the repository provides basic model implementations that can be extended:

```mermaid
classDiagram
    class "BasicTranslationModel" {
        +__init__(inp_voc, out_voc, emb_size, hid_size)
        +encode(inp, **flags)
        +decode(prev_state, prev_tokens, **flags)
        +forward(inp, out, eps, **flags)
        +translate(inp, greedy, max_len, eps, **flags)
    }
```

These models implement:
- Encoder-decoder architecture with recurrent neural networks
- Embedding layers for input and output tokens
- Greedy and sampling-based sequence generation
- Log-probability calculation for training

Sources: [week07_seq2seq/basic_model_torch.py:10-127](), [week07_seq2seq/basic_model_tf.py:14-173]()

## Visualization Tools

The repository includes tools for visualizing Markov Decision Processes and their solutions.

```mermaid
flowchart TD
    A["plot_graph()"] -->|"creates"| B["Basic MDP graph visualization"]
    C["plot_graph_with_state_values()"] -->|"creates"| D["MDP graph with state values"]
    E["plot_graph_optimal_strategy_and_state_values()"] -->|"creates"| F["MDP graph with optimal policy and values"]
```

These visualization tools:
- Represent states and actions as nodes in a directed graph
- Show transition probabilities and rewards on the edges
- Optionally visualize state values and optimal policies
- Use the graphviz library for rendering

Sources: [week02_value_based/mdp.py:252-357]()

## Integration Patterns

These development tools are designed to work together in a modular fashion, supporting the entire reinforcement learning workflow.

```mermaid
flowchart TD
    A["Environment Wrappers"] -->|"provide"| B["Standardized Interface"]
    B -->|"used by"| C["RL Algorithms"]
    
    D["Data Utilities"] -->|"feed into"| E["Neural Network Models"]
    E -->|"used by"| C
    
    F["Environment Pool"] -->|"enables"| G["Parallel Training"]
    G -->|"accelerates"| C
    
    H["Visualization Tools"] -->|"help debug"| C
```

Common integration patterns include:
1. Wrapping environments for preprocessing before passing to algorithms
2. Using data utilities to prepare batches for neural network training
3. Using environment pools for collecting experience in parallel
4. Visualizing MDPs and policies to understand algorithm behavior

## Best Practices

When using these development tools, the following best practices are recommended:

1. **Environment Standardization**: Always wrap environments to ensure consistent observation and action spaces across different environments.

2. **Batch Processing**: Use batched operations where possible to maximize computational efficiency, especially on GPUs.

3. **Memory Management**: Be mindful of memory usage when collecting experiences, especially with high-dimensional observations like images.

4. **Framework Consistency**: When building custom components, maintain consistent interfaces with the existing tools to enable interoperability.

5. **Error Handling**: Add appropriate error checking when processing data to catch common issues early (e.g., checking for NaN values, validating input shapes).

By leveraging these development tools, reinforcement learning practitioners can focus on algorithm development rather than infrastructure concerns.

---

