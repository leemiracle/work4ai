<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-engine · page 8 Utilities · fetched 2026-11-13 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ding/torch_utils/__init__.py](ding/torch_utils/__init__.py)
- [ding/torch_utils/data_helper.py](ding/torch_utils/data_helper.py)
- [ding/torch_utils/tests/test_data_helper.py](ding/torch_utils/tests/test_data_helper.py)

</details>



The DI-engine framework provides a comprehensive suite of utility functions and helper classes to facilitate common operations in reinforcement learning development. These utilities handle data conversion, tensor manipulation, device management, and other technical tasks that simplify implementation across the codebase. This page provides an overview of these utilities and their primary use cases.

For specific PyTorch utilities, see [PyTorch Utilities](#8.1). For reinforcement learning specific utilities, see [Reinforcement Learning Utilities](#8.2).

## Utility Categories

DI-engine's utilities are organized into several categories to support different aspects of the framework:

```mermaid
flowchart TD
    subgraph Utilities ["DI-engine Utilities"]
        DataConversion["Data Conversion Utilities"]
        DeviceManagement["Device Management"]
        ShapeManipulation["Shape Manipulation"]
        HelperClasses["Helper Classes"]
        CheckpointHelpers["Checkpoint Helpers"]
        MathHelpers["Math Helpers"]
        OptimizationTools["Optimization Tools"]
        NetworkUtils["Network Utilities"]
    end

    DataConversion --> |"Includes"| DC1["to_tensor()"]
    DataConversion --> |"Includes"| DC2["to_ndarray()"]
    DataConversion --> |"Includes"| DC3["to_list()"]
    DataConversion --> |"Includes"| DC4["to_dtype()"]
    DataConversion --> |"Includes"| DC5["to_item()"]

    DeviceManagement --> |"Includes"| DM1["to_device()"]
    DeviceManagement --> |"Includes"| DM2["CudaFetcher"]

    ShapeManipulation --> |"Includes"| SM1["squeeze()"]
    ShapeManipulation --> |"Includes"| SM2["unsqueeze()"]
    ShapeManipulation --> |"Includes"| SM3["zeros_like()"]
    ShapeManipulation --> |"Includes"| SM4["same_shape()"]

    HelperClasses --> |"Includes"| HC1["LogDict"]

    CheckpointHelpers --> |"Includes"| CH1["build_checkpoint_helper()"]
    CheckpointHelpers --> |"Includes"| CH2["auto_checkpoint()"]

    MathHelpers --> |"Includes"| MH1["cov()"]

    OptimizationTools --> |"Includes"| OT1["Adam"]
    OptimizationTools --> |"Includes"| OT2["calculate_grad_norm()"]

    NetworkUtils --> |"Includes"| NU1["is_differentiable()"]
```

Sources: [ding/torch_utils/__init__.py:1-14]()

## Data Conversion Utilities

DI-engine provides a set of functions for seamless conversion between different data types commonly used in deep learning:

```mermaid
graph TD
    subgraph "Data Conversion Flow"
        NumpyArray["numpy.ndarray"]
        PyTorchTensor["torch.Tensor"]
        PythonList["Python List"]
        PythonScalar["Python Scalar"]
        Dict["Dictionary/Container"]
        
        NumpyArray -->|"to_tensor()"| PyTorchTensor
        PyTorchTensor -->|"to_ndarray()"| NumpyArray
        
        PyTorchTensor -->|"to_list()/tensor_to_list()"| PythonList
        NumpyArray -->|"to_list()"| PythonList
        
        PyTorchTensor -->|"to_item()"| PythonScalar
        NumpyArray -->|"to_item()"| PythonScalar
        
        Dict -->|"Applies conversion to each element"| Dict
    end
```

Sources: [ding/torch_utils/data_helper.py:120-213](), [ding/torch_utils/data_helper.py:216-287](), [ding/torch_utils/data_helper.py:291-332](), [ding/torch_utils/data_helper.py:335-382](), [ding/torch_utils/data_helper.py:385-440]()

### to_tensor

Converts `numpy.ndarray` objects to `torch.Tensor` objects. It can process individual arrays, lists, tuples, or dictionaries containing arrays.

```python
to_tensor(
    item: Any, 
    dtype: Optional[torch.dtype] = None, 
    ignore_keys: list = [], 
    transform_scalar: bool = True
) -> Any
```

Sources: [ding/torch_utils/data_helper.py:120-213]()

### to_ndarray

Converts `torch.Tensor` objects to `numpy.ndarray` objects. Like `to_tensor`, it can process nested data structures.

```python
to_ndarray(
    item: Any, 
    dtype: np.dtype = None
) -> Any
```

Sources: [ding/torch_utils/data_helper.py:216-287]()

### to_list and tensor_to_list

Convert `torch.Tensor` or `numpy.ndarray` objects to Python lists. The `to_list` function works with both tensor and array types, while `tensor_to_list` specifically handles tensors.

```python
to_list(
    item: Any
) -> Any

tensor_to_list(
    item: Any
) -> Any
```

Sources: [ding/torch_utils/data_helper.py:291-332](), [ding/torch_utils/data_helper.py:335-382]()

### to_item

Converts data to Python native scalars. This is particularly useful for extracting single values from tensors or arrays.

```python
to_item(
    data: Any, 
    ignore_error: bool = True
) -> Any
```

Sources: [ding/torch_utils/data_helper.py:385-440]()

### to_dtype

Changes data to a specified dtype. Works with `torch.Tensor` objects and containers of tensors.

```python
to_dtype(
    item: Any, 
    dtype: type
) -> Any
```

Sources: [ding/torch_utils/data_helper.py:82-117]()

## Device Management

### to_device

Transfers data to a specified device (CPU or GPU). Handles various data types including tensors, modules, and nested containers.

```python
to_device(
    item: Any, 
    device: str, 
    ignore_keys: list = []
) -> Any
```

Sources: [ding/torch_utils/data_helper.py:16-79]()

### CudaFetcher

A utility class for asynchronous data fetching and device transfer. It helps optimize the pipeline by pre-loading data to the GPU while the model is processing the current batch.

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant Producer as "Producer Thread"
    participant Queue as "Internal Queue"
    participant CUDA as "CUDA Stream"
    
    Main->>CudaFetcher: Initialize with data source, device
    Main->>CudaFetcher: Run()
    activate Producer
    
    loop Until closed
        Producer->>CUDA: Fetch data in CUDA stream
        Producer->>Queue: Put data on device
        Main->>Queue: Get data via __next__()
        Main->>Main: Process data
    end
    
    Main->>CudaFetcher: Close()
    deactivate Producer
```

Sources: [ding/torch_utils/data_helper.py:523-593]()

## Shape Manipulation

DI-engine provides several utilities for manipulating tensor shapes:

### squeeze and unsqueeze

Add or remove dimensions from tensor data, including handling of nested data structures.

```python
squeeze(
    data: Any, 
    dim: int = 0
) -> Any

unsqueeze(
    data: Any, 
    dim: int = 0
) -> Any
```

Sources: [ding/torch_utils/data_helper.py:626-658](), [ding/torch_utils/data_helper.py:661-693]()

### zeros_like

Creates zero tensors with the same shape as input data. Works with tensors and nested containers.

```python
zeros_like(
    h: Any
) -> Any
```

Sources: [ding/torch_utils/data_helper.py:722-756]()

### same_shape

Checks if all data elements in a list have the same shapes.

```python
same_shape(
    data: list
) -> bool
```

Sources: [ding/torch_utils/data_helper.py:443-460]()

## Helper Classes

### LogDict

A specialized dictionary class that automatically converts `torch.Tensor` objects to lists for convenient logging.

```python
class LogDict(dict):
    # Automatically converts tensors to lists when they're added
    def __setitem__(self, key: Any, value: Any) -> None
    def update(self, data: dict) -> None
```

Sources: [ding/torch_utils/data_helper.py:463-503]()

### Additional Utilities

The LogDict can be created using the `build_log_buffer()` function:

```python
build_log_buffer() -> LogDict
```

Sources: [ding/torch_utils/data_helper.py:506-520]()

## Other Utility Functions

### get_tensor_data

Gets tensor data without disturbing the gradient computation graph.

```python
get_tensor_data(
    data: Any
) -> Any
```

Sources: [ding/torch_utils/data_helper.py:595-623]()

### get_null_data

Creates null data based on a template, useful for padding sequences or creating placeholder entries.

```python
get_null_data(
    template: Any, 
    num: int
) -> List[Any]
```

Sources: [ding/torch_utils/data_helper.py:696-719]()

## Usage Patterns

The utilities in DI-engine are designed to facilitate common operations across the framework. The following table shows typical usage patterns for these utilities:

| Scenario | Utility Function | Example Use |
|----------|------------------|-------------|
| Transferring model to GPU | `to_device` | `model = to_device(model, 'cuda:0')` |
| Converting numpy observation to tensor | `to_tensor` | `obs_tensor = to_tensor(obs_array)` |
| Extracting scalar value from tensor | `to_item` | `reward_value = to_item(reward_tensor)` |
| Creating a log-friendly dict | `build_log_buffer` | `log = build_log_buffer()` |
| Batch dimension manipulation | `unsqueeze`/`squeeze` | `batch_obs = unsqueeze(obs, dim=0)` |
| Asynchronous data loading | `CudaFetcher` | `fetcher = CudaFetcher(dataloader, 'cuda')` |

## Integration with DI-engine Components

The utility functions described here are used throughout the DI-engine framework to facilitate operations between different components:

```mermaid
graph TD
    subgraph "DI-engine Components"
        Collector["Collector"]
        Policy["Policy"]
        Environment["Environment"]
        Model["Model"]
        Buffer["Replay Buffer"]
        Learner["Learner"]
    end
    
    subgraph "Utility Functions"
        DataConversion["Data Conversion Utilities"]
        DeviceManagement["Device Management"]
        ShapeManipulation["Shape Manipulation"]
    end
    
    Environment -->|"Produces numpy arrays"| DataConversion
    DataConversion -->|"Converts to tensors"| Policy
    Policy -->|"Transfers to GPU"| DeviceManagement
    DeviceManagement -->|"Enables GPU computation"| Model
    Policy -->|"Reshapes batches"| ShapeManipulation
    Buffer -->|"Stores and retrieves data"| DataConversion
    DataConversion -->|"Prepares batches"| Learner
```

These utilities handle the data transformation pipeline, ensuring seamless conversion between different formats used by various components of the system.

Sources: [ding/torch_utils/data_helper.py:16-756]()

---

