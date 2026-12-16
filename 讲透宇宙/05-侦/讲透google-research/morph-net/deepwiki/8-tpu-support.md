<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/morph-net · page 8 TPU Support · fetched 2026-11-24 -->

# TPU Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [morph_net/framework/tpu_util.py](morph_net/framework/tpu_util.py)
- [morph_net/framework/tpu_util_test.py](morph_net/framework/tpu_util_test.py)

</details>



This document explains how MorphNet enables Tensor Processing Unit (TPU) compatibility. TPUs require special handling due to their execution model, where intermediate values in a computation graph may not be directly accessible during training. MorphNet's TPU utilities address these challenges by providing mechanisms to transfer and persist tensor values between CPU and TPU execution contexts.

## TPU Execution Challenges

TPUs execute operations in an XLA (Accelerated Linear Algebra) compiled environment, creating challenges for frameworks like MorphNet that need to analyze intermediate tensors. When running on TPUs:

1. Tensor values inside TPU execution contexts are not directly accessible from the CPU
2. Variables behave differently on TPUs than on CPUs
3. Intermediate tensor values may be optimized away during XLA compilation

MorphNet addresses these challenges with dedicated TPU utilities.

```mermaid
flowchart TB
    subgraph "TPU Execution Context"
        tpu_graph["TPU Computation Graph"]
        tpu_variables["TPU Variables"]
        tpu_tensors["Intermediate Tensors"]
    end
    
    subgraph "CPU Execution Context"
        morph_net["MorphNet Analysis Code"]
        cpu_variables["CPU Variables"]
        structure_learning["Structure Learning Logic"]
    end
    
    tpu_graph --> tpu_variables
    tpu_graph --> tpu_tensors
    
    tpu_variables <-.-> |"Variable Access"| cpu_variables
    tpu_tensors <-.-> |"Tensor Persistence"| morph_net
    
    cpu_variables --> structure_learning
    morph_net --> structure_learning
```

Sources: [morph_net/framework/tpu_util.py:1-138]()

## Core TPU Utilities

MorphNet provides several key utilities for TPU compatibility, implemented in the `tpu_util.py` module:

### CPU/TPU Context Management

The module provides utilities to explicitly mark code that needs to run on the CPU:

- `run_on_cpu()`: A context manager that sets a flag indicating CPU execution
- `is_on_cpu()`: A function that returns the current execution context state

```python
# Example usage
with tpu_util.run_on_cpu():
    # Code here will be marked as running on CPU
    tensor = tpu_util.maybe_convert_to_variable(some_tensor)
```

Sources: [morph_net/framework/tpu_util.py:9-28]()

### Variable Access and Conversion

TPU execution changes how variables are accessed. MorphNet provides utilities to handle these differences:

- `get_variable_name()`: Extracts the actual variable name from a `ReadVariableOp`
- `maybe_convert_to_variable()`: Attempts to convert a tensor to its source variable reference

This is particularly important when accessing batch normalization parameters (like gamma) which are critical for MorphNet's regularization.

```mermaid
flowchart LR
    subgraph "TPU Graph"
        tensor_a["Tensor A"]
        read_var_op["ReadVariableOp"]
        identity_op["Identity Op"]
        var_handle["VarHandleOp"]
    end
    
    subgraph "MorphNet Conversion"
        maybe_convert["maybe_convert_to_variable()"]
        get_var_name["get_variable_name()"]
    end
    
    subgraph "CPU Access"
        variable["TF Variable"]
    end
    
    tensor_a --> read_var_op
    read_var_op --> identity_op
    var_handle --> read_var_op
    
    identity_op --> maybe_convert
    maybe_convert --> get_var_name
    get_var_name --> variable
```

Sources: [morph_net/framework/tpu_util.py:31-94](), [morph_net/framework/tpu_util_test.py:27-78]()

### Tensor Value Persistence

A key challenge with TPUs is accessing intermediate tensor values. MorphNet provides utilities to persist these values:

- `write_to_variable()`: Saves a tensor to a variable for later retrieval
- `read_from_variable()`: Retrieves a previously stored tensor value
- `var_store`: A global dictionary mapping tensors to their storage variables

```python
# Example: Persisting an intermediate tensor for later analysis
activation_tensor = some_activation_function(inputs)
persisted_tensor = tpu_util.write_to_variable(activation_tensor)

# Later, possibly in CPU context:
tensor_value = tpu_util.read_from_variable(persisted_tensor)
```

When running on TPU, the persisted value is written to a non-trainable variable that can be accessed later in the CPU context.

Sources: [morph_net/framework/tpu_util.py:97-133](), [morph_net/framework/tpu_util_test.py:80-109]()

## Integration with MorphNet Workflow

The TPU utilities integrate with MorphNet's regularization framework to enable structure learning on TPUs. Here's how they fit into the overall MorphNet workflow:

```mermaid
flowchart TB
    subgraph "TPU Execution"
        network["Neural Network on TPU"]
        gamma["Batch Norm Gamma Parameters"]
        activations["Intermediate Activations"]
    end
    
    subgraph "MorphNet Components"
        op_manager["OpRegularizerManager"]
        network_reg["NetworkRegularizer"]
        structure_exp["StructureExporter"]
    end
    
    subgraph "TPU Utilities"
        var_conversion["maybe_convert_to_variable()"]
        tensor_persistence["write_to_variable() / read_from_variable()"]
        cpu_context["run_on_cpu() Context"]
    end
    
    network --> gamma
    network --> activations
    
    gamma --> var_conversion
    activations --> tensor_persistence
    
    var_conversion --> op_manager
    tensor_persistence --> op_manager
    
    cpu_context --> network_reg
    cpu_context --> structure_exp
    
    op_manager --> network_reg
    network_reg --> structure_exp
```

The TPU utilities ensure that:

1. MorphNet can access model parameters (weights, gamma values) in batch norm layers
2. Intermediate activation values can be persisted for analysis
3. Structure learning components can run in CPU contexts while the model trains on TPU

Sources: [morph_net/framework/tpu_util.py:1-138]()

## Usage Examples

### Accessing Batch Normalization Parameters

One common use case is accessing batch normalization gamma parameters, which are crucial for MorphNet's regularization:

```python
# In TPU context
gamma_tensor = batch_norm_output.op.inputs[1]  # The gamma tensor from batch norm
# Convert to variable reference that works in both contexts
gamma_var = tpu_util.maybe_convert_to_variable(gamma_tensor)
```

### Persisting Activation Values

For analyzing intermediate activations:

```python
# In TPU context 
activation = relu_layer(inputs)
# Persist the activation tensor
persisted_activation = tpu_util.write_to_variable(activation)

# Later, in CPU context:
with tpu_util.run_on_cpu():
    # Access the persisted value
    activation_value = tpu_util.read_from_variable(persisted_activation)
    # Analyze activation patterns
    # ...
```

Sources: [morph_net/framework/tpu_util_test.py:15-78]()

## Limitations and Considerations

When using MorphNet with TPUs, consider these limitations:

1. **Stale Values**: When reading persisted tensors in CPU context, the values may be from a previous iteration (stale)
2. **Memory Usage**: Persisting intermediate values increases memory usage
3. **Variable Types**: Different handling for ResourceVariable vs. VariableV2 types
4. **Performance Impact**: Additional variable assignments may impact performance

## Related Pages

For more information about integrating MorphNet with specific model frameworks:
- For Keras integration, see [Keras Example](#9.2)
- For TF-Slim integration, see [TF-Slim Example](#9.1)
- For regularization methods that work with TPUs, see [Regularization Methods](#2.1)

Sources: [morph_net/framework/tpu_util.py:1-138](), [morph_net/framework/tpu_util_test.py:1-114]()

---

