<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/agents · page 7 Utilities · fetched 2026-11-13 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_agents/networks/network.py](tf_agents/networks/network.py)
- [tf_agents/networks/network_test.py](tf_agents/networks/network_test.py)
- [tf_agents/replay_buffers/replay_buffer.py](tf_agents/replay_buffers/replay_buffer.py)
- [tf_agents/replay_buffers/replay_buffer_test.py](tf_agents/replay_buffers/replay_buffer_test.py)
- [tf_agents/replay_buffers/tf_uniform_replay_buffer.py](tf_agents/replay_buffers/tf_uniform_replay_buffer.py)
- [tf_agents/replay_buffers/tf_uniform_replay_buffer_test.py](tf_agents/replay_buffers/tf_uniform_replay_buffer_test.py)
- [tf_agents/utils/common.py](tf_agents/utils/common.py)
- [tf_agents/utils/common_test.py](tf_agents/utils/common_test.py)
- [tf_agents/utils/nest_utils.py](tf_agents/utils/nest_utils.py)
- [tf_agents/utils/nest_utils_test.py](tf_agents/utils/nest_utils_test.py)
- [tf_agents/utils/numpy_storage.py](tf_agents/utils/numpy_storage.py)
- [tf_agents/utils/numpy_storage_test.py](tf_agents/utils/numpy_storage_test.py)
- [tf_agents/utils/session_utils_test.py](tf_agents/utils/session_utils_test.py)
- [tf_agents/utils/tensor_normalizer.py](tf_agents/utils/tensor_normalizer.py)
- [tf_agents/utils/tensor_normalizer_test.py](tf_agents/utils/tensor_normalizer_test.py)

</details>



This page documents the utility functions and classes in the TF-Agents library that provide common operations used throughout the codebase. These utilities simplify common tasks like manipulating nested tensor structures, normalizing tensors, periodically executing operations, and managing variables and checkpoints.

For information about policy saving and loading, see [Policy Saving and Loading](#6.2). For information about Reverb integration, see [Reverb Integration](#7.3).

## Utility Components Overview

TF-Agents provides several utility modules that simplify reinforcement learning implementations:

```mermaid
graph TD
    A["common.py"] --> B["Periodically Executed Operations"]
    A --> C["Variable Management"]
    A --> D["Soft Updates"]
    A --> E["Tensor Operations"]
    A --> F["Checkpointing"]
    
    G["nest_utils.py"] --> H["Nested Tensor Operations"]
    G --> I["Batching/Unbatching"]
    G --> J["Type/Shape Checking"]
    
    K["tensor_normalizer.py"] --> L["Tensor Normalization"]
    
    M["numpy_storage.py"] --> N["NumPy Checkpointing"]
```

Sources: [tf_agents/utils/common.py:1-100](), [tf_agents/utils/nest_utils.py:1-70](), [tf_agents/utils/tensor_normalizer.py:1-50](), [tf_agents/utils/numpy_storage.py:1-50]()

## Common Utilities

The `common.py` module provides general-purpose utilities that help with routine tasks in reinforcement learning implementations.

### Variable Creation and Management

Functions to simplify variable creation in both eager and graph modes:

```mermaid
graph LR
    A["create_variable()"] --> B["Creates TF variables with options"]
    C["function()"] --> D["Wrapper for tf.function with custom defaults"]
    E["Checkpointer"] --> F["Handles saving/loading training state"]
```

The `create_variable` function creates TensorFlow variables with proper initialization and resource handling:

```python
# Example usage
counter = common.create_variable('counter', initial_value=0)
mean = common.create_variable('mean', 0, shape=(4, 2), dtype=tf.float32)
```

Sources: [tf_agents/utils/common.py:204-247](), [tf_agents/utils/common.py:127-150](), [tf_agents/utils/common_test.py:38-82]()

### Soft Updates

The `soft_variables_update` function performs a crucial operation for many reinforcement learning algorithms - the "soft update" of network weights:

```mermaid
graph TD
    A["soft_variables_update()"] --> B["source_variables"]
    A --> C["target_variables"] 
    A --> D["tau parameter"]
    
    E["Formula"] --> F["target = (1-tau)*target + tau*source"]
    
    G["tau=1.0"] --> H["Hard update (direct copy)"]
    I["tau=0.01"] --> J["Soft update (small change)"]
```

This function handles updating target networks in algorithms like SAC, DDPG, and TD3:

```python
# Soft update target network weights
common.soft_variables_update(
    source_variables=actor_network.variables,
    target_variables=target_actor_network.variables,
    tau=0.05  # Controls update rate
)
```

Sources: [tf_agents/utils/common.py:250-346](), [tf_agents/utils/common_test.py:83-142]()

### Periodically Executed Operations

The `Periodically` class and the `periodically` function allow executing operations at specified intervals:

```mermaid
graph TD
    A["periodically()"] --> B["Periodically class"]
    A --> C["EagerPeriodically class"]
    
    B --> D["__call__()" ]
    C --> E["__call__()"]
    
    F["period parameter"] --> G["How often to execute"]
    H["body parameter"] --> I["Function to execute"]
    
    J["Counter internal state"] --> K["Tracks execution count"]
```

This is particularly useful for operations like:
- Target network updates
- Evaluation runs
- Logging and checkpointing

```python
# Execute update_target_network() every 100 training steps
update_op = common.periodically(
    body=update_target_network,
    period=100
)
```

Sources: [tf_agents/utils/common.py:414-545](), [tf_agents/utils/common_test.py:230-331]()

### Tensor Manipulation Functions

The common module provides functions for working with tensors:

| Function | Purpose |
|----------|---------|
| `clip_to_spec` | Clips a tensor to the bounds specified by a `BoundedTensorSpec` |
| `scale_to_spec` | Scales a tensor to match the bounds in a `BoundedTensorSpec` |
| `index_with_actions` | Selects values from a Q-value tensor using action indices |
| `log_probability` | Computes log probability of actions given distributions |
| `entropy` | Computes entropy of distributions |
| `compute_returns` | Calculates returns from rewards and discounts |

Sources: [tf_agents/utils/common.py:548-1023](), [tf_agents/utils/common_test.py:164-566]()

### Checkpointing

The `Checkpointer` class simplifies saving and loading training state:

```mermaid
graph TD
    A["Checkpointer"] --> B["initialize_or_restore()"]
    A --> C["save()"]
    A --> D["checkpoint_exists property"]
    
    E["checkpoint"] --> F["tf.train.Checkpoint instance"]
    G["manager"] --> H["tf.train.CheckpointManager instance"]
    
    I["Saved items"] --> J["Training state"]
    I --> K["Policy state"]
    I --> L["Replay buffer state"]
```

The Checkpointer handles storing all relevant agent state:

```python
# Example usage
checkpointer = common.Checkpointer(
    ckpt_dir='/tmp/agent_ckpts',
    max_to_keep=5,
    agent=agent,
    policy=policy,
    replay_buffer=replay_buffer,
    global_step=global_step
)

# Save checkpoint
checkpointer.save(global_step)

# Restore latest checkpoint
checkpointer.initialize_or_restore()
```

Sources: [tf_agents/utils/common.py:1045-1101](), [tf_agents/networks/network.py:341-356]()

## Nest Utilities

The `nest_utils.py` module provides functions for working with nested tensor structures, which are common in reinforcement learning for handling complex observations, actions, and other data.

### Structure and Type Validation

```mermaid
graph TD
    A["assert_same_structure()"] --> B["Checks if structures match"]
    C["assert_tensors_matching_dtypes_and_shapes()"] --> D["Validates tensors against specs"]
    E["assert_matching_dtypes_and_inner_shapes()"] --> F["Validates types and inner dimensions"]
    
    G["Nested structures examples:"] --> H["Tuples/lists of tensors"]
    G --> I["Dictionaries of tensors"]
    G --> J["Mixed nested structures"]
```

These functions ensure that data structures conform to the expected formats:

```python
# Ensure tensors match specs (dtype and shape compatibility)
nest_utils.assert_matching_dtypes_and_inner_shapes(
    tensors=observations,
    specs=observation_spec,
    caller=self,
    tensors_name='observations',
    specs_name='observation_spec'
)
```

Sources: [tf_agents/utils/nest_utils.py:67-470](), [tf_agents/utils/nest_utils_test.py:139-237]()

### Batching Operations

Functions for handling batched tensors and adding/removing batch dimensions:

```mermaid
graph TD
    A["is_batched_nested_tensors()"] --> B["Checks if tensors are batched"]
    C["batch_nested_tensors()"] --> D["Adds batch dimension to tensors"]
    E["unbatch_nested_tensors()"] --> F["Removes batch dimension"]
    G["split_nested_tensors()"] --> H["Splits batched tensors"]
    I["stack_nested_tensors()"] --> J["Stacks list of tensors"]
    
    K["get_outer_shape()"] --> L["Gets batch dimensions"]
    M["get_outer_rank()"] --> N["Gets number of batch dimensions"]
```

These batching operations are particularly useful for processing observations and transitions:

```python
# Example: Check if tensors are batched
is_batched = nest_utils.is_batched_nested_tensors(
    tensors=observations,
    specs=observation_spec
)

# Add batch dimension if needed
batched_obs = nest_utils.batch_nested_tensors(
    tensors=observations,
    specs=observation_spec
)
```

Sources: [tf_agents/utils/nest_utils.py:472-835](), [tf_agents/utils/nest_utils_test.py:238-388]()

### Fast Mapping Operations

Optimized functions for mapping operations over nested structures:

| Function | Purpose |
|----------|---------|
| `fast_map_structure` | Efficiently maps function over nested structures |
| `fast_map_structure_flatten` | Maps function over pre-flattened structures |
| `flatten_with_joined_paths` | Flattens structure with paths joined as strings |
| `map_structure_with_paths` | Maps function with access to path information |
| `prune_extra_keys` | Removes keys from nested structures not in template |

Sources: [tf_agents/utils/nest_utils.py:145-320](), [tf_agents/utils/nest_utils_test.py:389-650]()

## Tensor Normalization

The `tensor_normalizer.py` module provides classes for normalizing tensor values, which is important for stabilizing neural network inputs:

```mermaid
graph TD
    A["TensorNormalizer (Abstract Base Class)"] --> B["normalize()"]
    A --> C["update()"]
    
    A --> D["EMATensorNormalizer"]
    A --> E["StreamingTensorNormalizer"]
    
    D --> F["Exponential Moving Average"]
    E --> G["Full History Statistics"]
    
    H["Key Parameters:"] --> I["clip_value"]
    H --> J["center_mean"]
    H --> K["variance_epsilon"]
```

### How Normalizers Work

Tensor normalizers maintain statistics (mean and variance) about input tensors and use these statistics to normalize values:

```python
# Create a normalizer for observations
normalizer = tensor_normalizer.EMATensorNormalizer(
    tensor_spec=observation_spec,
    norm_update_rate=0.001  # Controls update speed
)

# Update statistics with new observations
normalizer.update(observations)

# Normalize observations before passing to network
normalized_obs = normalizer.normalize(
    observations,
    clip_value=5.0,  # Clips normalized values to [-5, 5]
    center_mean=True  # Subtract mean (set to False for positive-only values)
)
```

Sources: [tf_agents/utils/tensor_normalizer.py:46-206](), [tf_agents/utils/tensor_normalizer_test.py:78-146]()

### EMATensorNormalizer

The `EMATensorNormalizer` updates statistics using exponential moving averages, allowing for online updates that gradually adapt to changing data distributions:

```python
# Parameters that control behavior
norm_update_rate = 0.001  # Lower values make updates slower/more stable
```

Sources: [tf_agents/utils/tensor_normalizer.py:208-286](), [tf_agents/utils/tensor_normalizer_test.py:147-200]()

### StreamingTensorNormalizer

The `StreamingTensorNormalizer` tracks the full historical statistics of tensors:

```python
# Maintains accurate mean/variance over all data seen
normalizer = tensor_normalizer.StreamingTensorNormalizer(
    tensor_spec=observation_spec
)
```

Sources: [tf_agents/utils/tensor_normalizer.py:289-402](), [tf_agents/utils/tensor_normalizer_test.py:476-525]()

## NumPy Storage

The `numpy_storage.py` module provides utilities for checkpointing NumPy arrays:

```mermaid
graph TD
    A["NumpyState class"] --> B["Trackable container for NumPy arrays"]
    C["_NumpyWrapper class"] --> D["Wraps individual NumPy arrays"]
    
    B --> E["_lookup_dependency()"]
    B --> F["__getattribute__()"]
    B --> G["__setattr__()"]
    
    H["Checkpoint integration"] --> I["tf.train.Checkpoint"]
```

The `NumpyState` class is particularly useful for checkpointing replay buffers or other data structures that use NumPy arrays:

```python
# Create a container for NumPy arrays
numpy_container = numpy_storage.NumpyState()

# Assign arrays (automatically wrapped for checkpointing)
numpy_container.replay_data = np.zeros((10000, 84, 84, 4))
numpy_container.priorities = np.ones(10000)

# Use with tf.train.Checkpoint
checkpoint = tf.train.Checkpoint(
    numpy_data=numpy_container,
    policy=policy,
    # other objects...
)
```

Sources: [tf_agents/utils/numpy_storage.py:34-107](), [tf_agents/utils/numpy_storage_test.py:31-55]()

## Session Utilities

For TensorFlow 1.x compatibility, TF-Agents provides session management utilities in `session_utils.py`:

```mermaid
graph TD
    A["SessionUser class"] --> B["Base class for session-using objects"]
    
    B --> C["session property"]
    
    D["Usage patterns:"] --> E["With context managers"]
    D --> F["With explicit session setting"]
    D --> G["With default session"]
```

While TensorFlow 2.x uses eager execution by default, these utilities help with code that needs to operate in both modes:

```python
# Example of a class that can work with sessions
class MyAgent(session_utils.SessionUser):
    def train(self, observations):
        # Access session via self.session
        return self.session.run(self._train_op, feed_dict={
            self._observations: observations
        })
```

Sources: [tf_agents/utils/session_utils_test.py:26-105]()

## Integration with Other Components

The utilities described on this page are used throughout the TF-Agents library and provide the foundation for many higher-level features:

```mermaid
graph TD
    A["Utilities"] --> B["Agents"]
    A --> C["Networks"]
    A --> D["Replay Buffers"]
    A --> E["Environments"]
    A --> F["Policies"]
    
    B -- "soft_variables_update()" --> G["Target networks"]
    B -- "periodically()" --> H["Periodic operations"]
    C -- "nest utilities" --> I["Process nested observations"]
    D -- "NumpyState" --> J["Checkpoint replay data"]
    E -- "EMATensorNormalizer" --> K["Normalize observations"]
    F -- "Checkpointer" --> L["Save/load policies"]
```

The utilities described in this page serve as building blocks for many TF-Agents components. For instance:

1. The `soft_variables_update` function is used in DQN, DDPG, SAC, and other agents to update target networks
2. The `Periodically` class is used to execute operations like training, evaluation, and logging at specified intervals
3. Nest utilities are used throughout the codebase to handle nested tensor structures like observations and time steps
4. Tensor normalizers are used to stabilize inputs to neural networks
5. The `Checkpointer` class is used to save and restore agent state

Sources: [tf_agents/utils/common.py:16-45](), [tf_agents/networks/network.py:110-147](), [tf_agents/replay_buffers/tf_uniform_replay_buffer.py:47-101]()

---

