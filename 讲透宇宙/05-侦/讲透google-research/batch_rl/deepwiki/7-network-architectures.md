<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/batch_rl · page 7 Network Architectures · fetched 2026-11-24 -->

# Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_rl/multi_head/atari_helpers.py](batch_rl/multi_head/atari_helpers.py)

</details>



This page documents the Q-network implementations in `batch_rl/multi_head/atari_helpers.py`. All network architectures share a common convolutional feature extraction stack but differ in their value head implementations and output structures. The four primary network classes are `NatureDQNNetwork`, `QuantileNetwork`, `MultiHeadQNetwork`, and `MulitNetworkQNetwork`.

For information about how agents use these networks, see [Agent Implementations](#6). For details on the individual network variants used by specific agent types, see [Base Network Architectures](#7.1) and [Ensemble Network Architectures](#7.2).

**Sources:** [batch_rl/multi_head/atari_helpers.py:1-390]()

---

## Network Class Overview

The following table summarizes the four network implementations and their characteristics:

| Network Class | Output Dimensionality | Convolutional Sharing | Use Case | Return Type |
|--------------|---------------------|---------------------|----------|-------------|
| `NatureDQNNetwork` | `[batch, num_actions]` | N/A (single network) | Standard DQN | `DQNNetworkType` |
| `QuantileNetwork` | `[batch, num_actions, num_atoms]` | N/A (single network) | Distributional RL (QR-DQN) | `QuantileNetworkType` |
| `MultiHeadQNetwork` | `[batch, num_actions, num_heads]` | Shared across heads | Ensemble-DQN, REM | `MultiHeadNetworkType` |
| `MulitNetworkQNetwork` | `[batch, num_actions, num_networks]` | Independent per network | Multi-network REM | `MultiNetworkNetworkType` |

**Sources:** [batch_rl/multi_head/atari_helpers.py:25-32](), [batch_rl/multi_head/atari_helpers.py:246-381]()

---

## Shared Convolutional Architecture

All networks implement the Nature DQN convolutional stack for visual feature extraction from Atari frames. This architecture is standardized across the codebase to ensure consistent feature representations.

### Architecture Specification

```mermaid
graph TB
    Input["Input State<br/>[batch, 84, 84, 4]"]
    Norm["Normalization<br/>divide by 255.0"]
    Conv1["Conv2D Layer<br/>32 filters, 8x8 kernel<br/>stride 4, ReLU"]
    Conv2["Conv2D Layer<br/>64 filters, 4x4 kernel<br/>stride 2, ReLU"]
    Conv3["Conv2D Layer<br/>64 filters, 3x3 kernel<br/>stride 1, ReLU"]
    Flat["Flatten Layer"]
    Dense1["Dense Layer<br/>512 units, ReLU"]
    Features["Shared Features<br/>[batch, 512]"]
    
    Input --> Norm
    Norm --> Conv1
    Conv1 --> Conv2
    Conv2 --> Conv3
    Conv3 --> Flat
    Flat --> Dense1
    Dense1 --> Features
```

### Implementation Details

Each network class defines identical convolutional layers with specific configuration:

- **Kernel Initializer**: `VarianceScaling(scale=1.0/sqrt(3.0), mode='fan_in', distribution='uniform')`
- **Activation Function**: ReLU (`tf.keras.activations.relu`)
- **Input Preprocessing**: Division by 255.0 to normalize pixel values to [0, 1]

The convolutional stack transforms 84×84×4 Atari frames (4 stacked grayscale frames) into a 512-dimensional feature vector. This feature vector then feeds into network-specific value heads.

**Sources:** [batch_rl/multi_head/atari_helpers.py:64-95](), [batch_rl/multi_head/atari_helpers.py:147-185](), [batch_rl/multi_head/atari_helpers.py:270-294]()

---

## NatureDQNNetwork

The `NatureDQNNetwork` class implements the standard Nature DQN architecture, outputting a single Q-value for each action.

### Network Structure

```mermaid
graph LR
    Features["Shared Features<br/>[batch, 512]"]
    Output["Dense Layer<br/>num_actions units<br/>no activation"]
    Return["DQNNetworkType<br/>q_values: [batch, num_actions]"]
    
    Features --> Output
    Output --> Return
```

### Class Definition

The class is defined at [batch_rl/multi_head/atari_helpers.py:246-319]() and includes:

- **Constructor Parameters**:
  - `num_actions`: Number of discrete actions in the environment
  - `name`: Optional name for TensorFlow variable scoping

- **Return Type**: `DQNNetworkType` namedtuple containing:
  - `q_values`: Tensor of shape `[batch_size, num_actions]`

### Usage Pattern

```python
# Network instantiation
network = NatureDQNNetwork(num_actions=18, name='Online')

# Forward pass
state = tf.placeholder(tf.uint8, [None, 84, 84, 4])
network_output = network(state)
q_values = network_output.q_values  # Shape: [batch_size, 18]
```

**Sources:** [batch_rl/multi_head/atari_helpers.py:246-319](), [batch_rl/multi_head/atari_helpers.py:27]()

---

## QuantileNetwork

The `QuantileNetwork` class implements distributional value estimation using quantile regression, outputting multiple quantile estimates per action.

### Network Structure

```mermaid
graph LR
    Features["Shared Features<br/>[batch, 512]"]
    Output["Dense Layer<br/>num_actions × num_atoms units<br/>no activation"]
    Reshape["Reshape<br/>[batch, num_actions, num_atoms]"]
    Process["Processing"]
    Return["QuantileNetworkType<br/>q_values: mean over atoms<br/>logits: raw quantiles<br/>probabilities: softmax"]
    
    Features --> Output
    Output --> Reshape
    Reshape --> Process
    Process --> Return
```

### Class Definition

The class is defined at [batch_rl/multi_head/atari_helpers.py:35-109]() and includes:

- **Constructor Parameters**:
  - `num_actions`: Number of discrete actions
  - `num_atoms`: Number of quantiles for distributional estimation (typically 200)
  - `name`: Optional name for variable scoping

- **Return Type**: `QuantileNetworkType` namedtuple containing:
  - `q_values`: Mean Q-values, shape `[batch_size, num_actions]`
  - `logits`: Raw quantile estimates, shape `[batch_size, num_actions, num_atoms]`
  - `probabilities`: Uniform probabilities (placeholder), shape `[batch_size, num_actions, num_atoms]`

### Output Processing

The network applies the following transformations:
1. Reshape dense layer output to `[batch, num_actions, num_atoms]`
2. Compute Q-values as mean over the atom dimension: `q_values = tf.reduce_mean(logits, axis=2)`
3. Generate uniform probabilities via softmax of zeros

**Sources:** [batch_rl/multi_head/atari_helpers.py:35-109](), [batch_rl/multi_head/atari_helpers.py:31-32]()

---

## MultiHeadQNetwork

The `MultiHeadQNetwork` class implements multiple Q-value heads sharing the same convolutional feature extractor, enabling ensemble methods like Ensemble-DQN and REM.

### Network Structure

```mermaid
graph TB
    Features["Shared Features<br/>[batch, 512]"]
    Output["Dense Layer<br/>num_actions × num_heads units<br/>no activation"]
    Reshape["Reshape<br/>[batch, num_actions, num_heads]"]
    Transform["combine_q_functions()<br/>Apply transformation strategy"]
    Return["MultiHeadNetworkType<br/>q_heads: transformed heads<br/>unordered_q_heads: original heads<br/>q_values: mean over heads"]
    
    Features --> Output
    Output --> Reshape
    Reshape --> Transform
    Transform --> Return
```

### Class Definition

The class is defined at [batch_rl/multi_head/atari_helpers.py:112-211]() and includes:

- **Constructor Parameters**:
  - `num_actions`: Number of discrete actions
  - `num_heads`: Number of Q-value heads
  - `transform_strategy`: Optional strategy for combining heads (`'IDENTITY'` or `'STOCHASTIC'`)
  - `name`: Optional name for variable scoping
  - `**kwargs`: Additional arguments, including `transform_matrix` for stochastic transformation

- **Return Type**: `MultiHeadNetworkType` namedtuple containing:
  - `q_heads`: Transformed Q-heads, shape `[batch_size, num_actions, num_heads]`
  - `unordered_q_heads`: Original Q-heads before transformation
  - `q_values`: Mean Q-values across heads, shape `[batch_size, num_actions]`

### Transformation Strategies

The `combine_q_functions` helper function at [batch_rl/multi_head/atari_helpers.py:214-243]() applies transformations:

| Strategy | Behavior | Use Case |
|----------|----------|----------|
| `'IDENTITY'` | No transformation of Q-heads | Ensemble-DQN (simple averaging) |
| `'STOCHASTIC'` | Random convex combination via matrix multiplication | REM (Random Ensemble Mixture) |

For `'STOCHASTIC'` strategy, the transformation is:
```python
q_heads = tf.tensordot(q_functions, transform_matrix, axes=[[2], [0]])
```

**Sources:** [batch_rl/multi_head/atari_helpers.py:112-211](), [batch_rl/multi_head/atari_helpers.py:214-243](), [batch_rl/multi_head/atari_helpers.py:25-26]()

---

## MulitNetworkQNetwork

The `MulitNetworkQNetwork` class implements multiple independent convolutional networks, each with its own parameters, providing maximum diversity for ensemble methods.

### Network Structure

```mermaid
graph TB
    State["Input State<br/>[batch, 84, 84, 4]"]
    
    subgraph Networks["num_networks Independent Networks"]
        Net0["NatureDQNNetwork<br/>subnet_0"]
        Net1["NatureDQNNetwork<br/>subnet_1"]
        NetN["NatureDQNNetwork<br/>subnet_N"]
    end
    
    Stack["Stack Outputs<br/>[batch, num_actions, num_networks]"]
    Transform["combine_q_functions()<br/>Apply transformation strategy"]
    Return["MultiNetworkNetworkType<br/>q_networks: transformed<br/>unordered_q_networks: original<br/>q_values: mean"]
    
    State --> Net0
    State --> Net1
    State --> NetN
    
    Net0 --> Stack
    Net1 --> Stack
    NetN --> Stack
    
    Stack --> Transform
    Transform --> Return
```

### Class Definition

The class is defined at [batch_rl/multi_head/atari_helpers.py:322-381]() and includes:

- **Constructor Parameters**:
  - `num_actions`: Number of discrete actions
  - `num_networks`: Number of independent Q-networks
  - `transform_strategy`: Optional strategy (`'IDENTITY'` or `'STOCHASTIC'`)
  - `name`: Optional name for variable scoping
  - `**kwargs`: Additional arguments including `transform_matrix` and `device_fn` for GPU placement

- **Return Type**: `MultiNetworkNetworkType` namedtuple containing:
  - `q_networks`: Transformed network outputs, shape `[batch_size, num_actions, num_networks]`
  - `unordered_q_networks`: Original network outputs before transformation
  - `q_values`: Mean Q-values across networks, shape `[batch_size, num_actions]`

### Device Placement

The class supports custom device placement via the `device_fn` parameter:

```python
device_fn = lambda i: f'/gpu:{i % num_gpus}'
network = MulitNetworkQNetwork(
    num_actions=18,
    num_networks=4,
    device_fn=device_fn
)
```

Each subnet is instantiated as a complete `NatureDQNNetwork` with independent parameters, stored in `self._q_networks` list.

**Sources:** [batch_rl/multi_head/atari_helpers.py:322-381](), [batch_rl/multi_head/atari_helpers.py:28-30](), [batch_rl/multi_head/atari_helpers.py:355-361]()

---

## Network Return Types

All networks return structured namedtuples for type safety and clear API contracts. These types are defined at [batch_rl/multi_head/atari_helpers.py:25-32]().

### Return Type Mapping

```mermaid
graph TB
    DQN["NatureDQNNetwork.call()"]
    Quant["QuantileNetwork.call()"]
    Multi["MultiHeadQNetwork.call()"]
    MultiNet["MulitNetworkQNetwork.call()"]
    
    DQNT["DQNNetworkType<br/>namedtuple"]
    QuantT["QuantileNetworkType<br/>namedtuple"]
    MultiT["MultiHeadNetworkType<br/>namedtuple"]
    MultiNetT["MultiNetworkNetworkType<br/>namedtuple"]
    
    DQN -->|returns| DQNT
    Quant -->|returns| QuantT
    Multi -->|returns| MultiT
    MultiNet -->|returns| MultiNetT
    
    DQNT -->|fields| F1["q_values"]
    QuantT -->|fields| F2["q_values<br/>logits<br/>probabilities"]
    MultiT -->|fields| F3["q_heads<br/>unordered_q_heads<br/>q_values"]
    MultiNetT -->|fields| F4["q_networks<br/>unordered_q_networks<br/>q_values"]
```

### Field Descriptions

**DQNNetworkType** [batch_rl/multi_head/atari_helpers.py:27]():
- `q_values`: Q-value estimates for each action

**QuantileNetworkType** [batch_rl/multi_head/atari_helpers.py:31-32]():
- `q_values`: Mean Q-values (averaged over quantiles)
- `logits`: Raw quantile estimates before averaging
- `probabilities`: Probability distribution over quantiles (uniform)

**MultiHeadNetworkType** [batch_rl/multi_head/atari_helpers.py:25-26]():
- `q_heads`: Q-value heads after transformation strategy
- `unordered_q_heads`: Original Q-value heads before transformation
- `q_values`: Final Q-values (mean across heads)

**MultiNetworkNetworkType** [batch_rl/multi_head/atari_helpers.py:28-30]():
- `q_networks`: Network outputs after transformation strategy
- `unordered_q_networks`: Original network outputs before transformation
- `q_values`: Final Q-values (mean across networks)

**Sources:** [batch_rl/multi_head/atari_helpers.py:25-32]()

---

## Transformation Strategy Implementation

The `combine_q_functions` utility function at [batch_rl/multi_head/atari_helpers.py:214-243]() implements ensemble combination strategies for multi-head and multi-network architectures.

### Strategy Behavior

```mermaid
graph TB
    Input["Q-functions<br/>[batch, num_actions, K]<br/>K = num_heads or num_networks"]
    Mean["Compute Mean<br/>q_values = mean(Q-functions)"]
    Check{transform_strategy?}
    Identity["IDENTITY:<br/>No transformation"]
    Stochastic["STOCHASTIC:<br/>Apply transform_matrix<br/>tensordot operation"]
    Error["ValueError:<br/>Invalid strategy"]
    Output["Return:<br/>q_functions (transformed)<br/>q_values (mean)"]
    
    Input --> Mean
    Input --> Check
    Check -->|"'IDENTITY'"| Identity
    Check -->|"'STOCHASTIC'"| Stochastic
    Check -->|other| Error
    Identity --> Output
    Stochastic --> Output
    Mean --> Output
```

### STOCHASTIC Transformation Details

For REM (Random Ensemble Mixture), the transformation applies a random left-stochastic matrix:

1. **Matrix Generation**: `random_stochastic_matrix(dim)` at [batch_rl/multi_head/atari_helpers.py:384-389]() creates a matrix where each column sums to 1:
   ```
   mat = tf.random.uniform(shape=(dim, dim))
   mat = mat / tf.norm(mat, ord=1, axis=0, keepdims=True)
   ```

2. **Application**: The matrix is applied via tensor dot product:
   ```
   q_functions = tf.tensordot(q_functions, transform_matrix, axes=[[2], [0]])
   ```

3. **Result**: Each output head becomes a random convex combination of all input heads.

### Usage Example

```python
# Multi-head with REM
transform_matrix = random_stochastic_matrix(num_heads)
network = MultiHeadQNetwork(
    num_actions=18,
    num_heads=4,
    transform_strategy='STOCHASTIC',
    transform_matrix=transform_matrix
)

# Multi-head with Ensemble-DQN
network = MultiHeadQNetwork(
    num_actions=18,
    num_heads=4,
    transform_strategy='IDENTITY'
)
```

**Sources:** [batch_rl/multi_head/atari_helpers.py:214-243](), [batch_rl/multi_head/atari_helpers.py:384-389]()

---

## Network Initialization

All networks use consistent parameter initialization to ensure stable training.

### Kernel Initialization

The variance scaling initializer is defined identically across all network classes:

```python
self._kernel_initializer = tf.keras.initializers.VarianceScaling(
    scale=1.0 / np.sqrt(3.0),
    mode='fan_in',
    distribution='uniform'
)
```

This configuration:
- Uses uniform distribution
- Scales variance based on input dimensions (`fan_in` mode)
- Applies a factor of `1/sqrt(3)` to the variance

### Layer Configuration

All convolutional and dense layers use:
- **Activation**: ReLU for hidden layers, none for output layers
- **Padding**: `'same'` for convolutional layers
- **Kernel Initializer**: Shared `_kernel_initializer` instance

**Sources:** [batch_rl/multi_head/atari_helpers.py:65-66](), [batch_rl/multi_head/atari_helpers.py:152-153]()

---

## Code Entity Reference

### Primary Classes

| Class Name | Location | Purpose |
|-----------|----------|---------|
| `NatureDQNNetwork` | [batch_rl/multi_head/atari_helpers.py:246-319]() | Standard Nature DQN Q-network |
| `QuantileNetwork` | [batch_rl/multi_head/atari_helpers.py:35-109]() | Distributional Q-network with quantile regression |
| `MultiHeadQNetwork` | [batch_rl/multi_head/atari_helpers.py:112-211]() | Multi-head Q-network with shared convolutions |
| `MulitNetworkQNetwork` | [batch_rl/multi_head/atari_helpers.py:322-381]() | Multiple independent Q-networks |

### Helper Functions

| Function Name | Location | Purpose |
|--------------|----------|---------|
| `combine_q_functions` | [batch_rl/multi_head/atari_helpers.py:214-243]() | Apply transformation strategies to ensemble outputs |
| `random_stochastic_matrix` | [batch_rl/multi_head/atari_helpers.py:384-389]() | Generate random left-stochastic matrix for REM |

### Named Tuples

| Type Name | Location | Purpose |
|-----------|----------|---------|
| `DQNNetworkType` | [batch_rl/multi_head/atari_helpers.py:27]() | Return type for `NatureDQNNetwork` |
| `QuantileNetworkType` | [batch_rl/multi_head/atari_helpers.py:31-32]() | Return type for `QuantileNetwork` |
| `MultiHeadNetworkType` | [batch_rl/multi_head/atari_helpers.py:25-26]() | Return type for `MultiHeadQNetwork` |
| `MultiNetworkNetworkType` | [batch_rl/multi_head/atari_helpers.py:28-30]() | Return type for `MulitNetworkQNetwork` |

**Sources:** [batch_rl/multi_head/atari_helpers.py:1-390]()

---

