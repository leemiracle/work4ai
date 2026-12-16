<!-- source: DeepWiki mcp.deepwiki.com · repo Denys88/rl_games · page 9 Model Export and Deployment · fetched 2026-12-07 -->

# Model Export and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/train_and_export_onnx_example_continuous.ipynb](notebooks/train_and_export_onnx_example_continuous.ipynb)
- [notebooks/train_and_export_onnx_example_discrete.ipynb](notebooks/train_and_export_onnx_example_discrete.ipynb)
- [notebooks/train_and_export_onnx_example_lstm_continuous.ipynb](notebooks/train_and_export_onnx_example_lstm_continuous.ipynb)
- [rl_games/algos_torch/flatten.py](rl_games/algos_torch/flatten.py)
- [rl_games/configs/ppo_cartpole.yaml](rl_games/configs/ppo_cartpole.yaml)

</details>



This document covers the process of exporting trained RL Games models to ONNX format for deployment and production inference. It includes the necessary tools, utilities, and workflows for converting PyTorch models to portable ONNX format and deploying them using ONNX Runtime.

For information about training models, see [Core Architecture](#3). For details about model architectures, see [Neural Networks and Models](#5).

## Export Process Overview

RL Games provides a comprehensive workflow for exporting trained models to ONNX format, enabling deployment in production environments that require fast inference without the full PyTorch ecosystem. The export process handles the complexities of converting PyTorch models with rich input/output structures to the tensor-only format required by ONNX.

```mermaid
graph TB
    subgraph "Training Phase"
        TrainedModel["Trained PyTorch Model<br/>(.pth checkpoint)"]
        Runner["torch_runner.Runner"]
    end
    
    subgraph "Export Preparation"
        Player["BasePlayer Instance"]
        ModelWrapper["ModelWrapper<br/>(Neural Network Only)"]
        TracingAdapter["TracingAdapter<br/>(Input/Output Flattening)"]
    end
    
    subgraph "Export Process"
        JITTrace["torch.jit.trace"]
        ONNXExport["torch.onnx.export"]
        ONNXModel["Exported ONNX Model<br/>(.onnx file)"]
    end
    
    subgraph "Deployment"
        ONNXRuntime["onnxruntime.InferenceSession"]
        Production["Production Inference"]
    end
    
    Runner --> Player
    TrainedModel --> Player
    Player --> ModelWrapper
    ModelWrapper --> TracingAdapter
    TracingAdapter --> JITTrace
    JITTrace --> ONNXExport
    ONNXExport --> ONNXModel
    ONNXModel --> ONNXRuntime
    ONNXRuntime --> Production
```

Sources: [notebooks/train_and_export_onnx_example_continuous.ipynb:171-223](), [notebooks/train_and_export_onnx_example_discrete.ipynb:167-219](), [rl_games/algos_torch/flatten.py:142-288]()

## Model Preparation

### Player Creation and Model Loading

The export process begins by creating a player instance and loading the trained model checkpoint. The `Runner` class provides the `create_player()` method to instantiate the appropriate player type based on the training configuration.

```mermaid
graph LR
    subgraph "Model Loading"
        Runner["Runner"]
        CreatePlayer["create_player()"]
        Player["BasePlayer"]
        Restore["restore(checkpoint_path)"]
        LoadedModel["Loaded Model"]
    end
    
    Runner --> CreatePlayer
    CreatePlayer --> Player
    Player --> Restore
    Restore --> LoadedModel
```

The player instance contains the trained model along with preprocessing utilities like observation normalization (`norm_obs`) and the core neural network (`a2c_network`).

Sources: [notebooks/train_and_export_onnx_example_continuous.ipynb:202-204](), [notebooks/train_and_export_onnx_example_discrete.ipynb:198-200]()

### ModelWrapper Implementation

The `ModelWrapper` class extracts only the neural network components needed for inference, excluding PyTorch distribution objects that are incompatible with ONNX export.

| Component | Purpose | ONNX Compatible |
|-----------|---------|-----------------|
| `norm_obs()` | Observation normalization | ✓ |
| `a2c_network()` | Core neural network | ✓ |
| Distribution sampling | Action sampling from logits | ✗ |
| Value function head | Value estimation | ✓ |

The wrapper applies observation normalization and forwards inputs through the neural network, returning raw logits and values that can be processed by ONNX Runtime.

Sources: [notebooks/train_and_export_onnx_example_continuous.ipynb:171-191](), [notebooks/train_and_export_onnx_example_discrete.ipynb:167-187]()

## ONNX Export Workflow

### Input/Output Flattening with TracingAdapter

The `TracingAdapter` class from [rl_games/algos_torch/flatten.py]() handles the conversion of complex input/output structures to the flat tensor format required by PyTorch tracing and ONNX export.

```mermaid
graph TB
    subgraph "TracingAdapter Components"
        Schema["Schema Classes<br/>- ListSchema<br/>- DictSchema<br/>- TupleSchema<br/>- IdentitySchema"]
        FlattenFunc["flatten_to_tuple()"]
        TracingAdapter["TracingAdapter"]
    end
    
    subgraph "Input Processing"
        ComplexInput["Complex Input<br/>(dict, custom objects)"]
        FlatInput["Flattened Input<br/>(tuple of tensors)"]
    end
    
    subgraph "Output Processing"
        ModelOutput["Model Output<br/>(dict with logits, values)"]
        FlatOutput["Flattened Output<br/>(tuple of tensors)"]
    end
    
    ComplexInput --> FlattenFunc
    FlattenFunc --> FlatInput
    FlatInput --> TracingAdapter
    TracingAdapter --> ModelOutput
    ModelOutput --> FlatOutput
    
    Schema --> FlattenFunc
    Schema --> TracingAdapter
```

The adapter automatically detects the structure of inputs and outputs, creates appropriate schemas for reconstruction, and ensures only tensor objects are passed to the tracing process.

Sources: [rl_games/algos_torch/flatten.py:117-140](), [rl_games/algos_torch/flatten.py:142-230]()

### PyTorch JIT Tracing and ONNX Export

The complete export process involves three key steps:

1. **Input Preparation**: Create sample inputs matching the expected model input format
2. **JIT Tracing**: Use `torch.jit.trace()` with the TracingAdapter to create a traced model
3. **ONNX Export**: Convert the traced model to ONNX format with appropriate input/output names

The export process handles different model types (discrete actions, continuous actions, LSTM-based models) with appropriate input shapes and output configurations.

| Model Type | Input Shape | Output Names |
|------------|-------------|--------------|
| Discrete Actions | `(batch, obs_dim)` | `['logits', 'value']` |
| Continuous Actions | `(batch, obs_dim)` | `['mu', 'log_std', 'value']` |
| LSTM Models | `(batch, obs_dim, seq_len)` | Model-dependent |

Sources: [notebooks/train_and_export_onnx_example_continuous.ipynb:206-223](), [notebooks/train_and_export_onnx_example_discrete.ipynb:202-219]()

## Deployment and Inference

### ONNX Runtime Integration

Deployed models use ONNX Runtime for fast inference without PyTorch dependencies. The runtime provides a consistent interface across different deployment environments.

```mermaid
graph LR
    subgraph "Deployment Environment"
        ONNXFile["model.onnx"]
        ONNXRuntime["ort.InferenceSession"]
        InferenceAPI["run() method"]
    end
    
    subgraph "Input Processing"
        RawObs["Raw Observations"]
        NumpyArray["NumPy Array<br/>(float32)"]
    end
    
    subgraph "Output Processing"
        RawOutput["Raw Outputs<br/>(logits, values)"]
        ActionSampling["Action Sampling<br/>(argmax, normal dist)"]
        FinalAction["Final Actions"]
    end
    
    ONNXFile --> ONNXRuntime
    ONNXRuntime --> InferenceAPI
    RawObs --> NumpyArray
    NumpyArray --> InferenceAPI
    InferenceAPI --> RawOutput
    RawOutput --> ActionSampling
    ActionSampling --> FinalAction
```

### Action Processing

Since ONNX models export raw neural network outputs, action processing must be implemented in the deployment environment:

- **Discrete Actions**: Use `np.argmax()` on logits for deterministic actions, or softmax sampling for stochastic actions
- **Continuous Actions**: Sample from normal distribution using exported `mu` and `log_std` parameters
- **Value Functions**: Use exported value directly for critic evaluation

Sources: [notebooks/train_and_export_onnx_example_continuous.ipynb:273-280](), [notebooks/train_and_export_onnx_example_discrete.ipynb:270-277]()

## Model Type Examples

### Discrete Action Models

Discrete action models (e.g., CartPole) export logits for each action and a value estimate. The deployment code performs action selection using argmax or sampling.

```python
# Example ONNX Runtime inference for discrete actions
outputs = ort_session.run(None, {"obs": observation_batch})
logits, values = outputs[0], outputs[1]
actions = np.argmax(logits, axis=1)  # Deterministic action selection
```

Sources: [notebooks/train_and_export_onnx_example_discrete.ipynb:270-277]()

### Continuous Action Models

Continuous action models export the mean (`mu`), log standard deviation (`log_std`), and value estimates. Action sampling requires computing the standard deviation and sampling from a normal distribution.

```python
# Example ONNX Runtime inference for continuous actions  
outputs = ort_session.run(None, {"obs": observation_batch})
mu, log_std, values = outputs[0], outputs[1], outputs[2]
std = np.exp(log_std)
actions = np.random.normal(mu, std)  # Stochastic action sampling
```

Sources: [notebooks/train_and_export_onnx_example_continuous.ipynb:273-280]()

### LSTM-Based Models

LSTM models require additional handling for recurrent states and sequence processing. The export process must account for hidden states and proper sequence formatting.

Sources: [notebooks/train_and_export_onnx_example_lstm_continuous.ipynb:204-223]()

## Key Implementation Classes

| Class | File | Purpose |
|-------|------|---------|
| `Runner` | torch_runner.py | Orchestrates training and player creation |
| `ModelWrapper` | Notebook examples | Wraps models for ONNX-compatible export |
| `TracingAdapter` | algos_torch/flatten.py | Handles input/output flattening for tracing |
| `Schema` classes | algos_torch/flatten.py | Define flattening/reconstruction patterns |

Sources: [rl_games/algos_torch/flatten.py:10-288](), [notebooks/train_and_export_onnx_example_continuous.ipynb:171-191]()

---

