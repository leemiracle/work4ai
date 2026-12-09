<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/llm-compressor · page 12 Glossary · fetched 2026-11-28 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [examples/quantization_w8a8_mxfp8/qwen3_example_w8a16_mxfp8.py](examples/quantization_w8a8_mxfp8/qwen3_example_w8a16_mxfp8.py)
- [examples/quantization_w8a8_mxfp8/qwen3_example_w8a8_mxfp8.py](examples/quantization_w8a8_mxfp8/qwen3_example_w8a8_mxfp8.py)
- [setup.py](setup.py)
- [src/llmcompressor/modifiers/quantization/calibration.py](src/llmcompressor/modifiers/quantization/calibration.py)
- [src/llmcompressor/modifiers/quantization/quantization/base.py](src/llmcompressor/modifiers/quantization/quantization/base.py)
- [src/llmcompressor/modifiers/quantization/quantization/mixin.py](src/llmcompressor/modifiers/quantization/quantization/mixin.py)
- [src/llmcompressor/observers/__init__.py](src/llmcompressor/observers/__init__.py)
- [src/llmcompressor/observers/base.py](src/llmcompressor/observers/base.py)
- [src/llmcompressor/observers/helpers.py](src/llmcompressor/observers/helpers.py)
- [src/llmcompressor/observers/min_max.py](src/llmcompressor/observers/min_max.py)
- [src/llmcompressor/sentinel.py](src/llmcompressor/sentinel.py)
- [tests/llmcompressor/modifiers/calibration/test_lifecycle.py](tests/llmcompressor/modifiers/calibration/test_lifecycle.py)
- [tests/llmcompressor/modifiers/quantization/test_sequential_observation.py](tests/llmcompressor/modifiers/quantization/test_sequential_observation.py)
- [tests/llmcompressor/observers/test_helpers.py](tests/llmcompressor/observers/test_helpers.py)
- [tests/llmcompressor/observers/test_min_max.py](tests/llmcompressor/observers/test_min_max.py)
- [tests/llmcompressor/test_sentinel.py](tests/llmcompressor/test_sentinel.py)

</details>



This page provides definitions and technical details for codebase-specific terms, domain concepts, abbreviations, and architectural components within `llm-compressor`.

## Purpose and Scope
The glossary serves as the central reference for technical vocabulary used across the `llm-compressor` codebase, documentation, and research notes. It bridges high-level compression concepts (such as Post-Training Quantization, Expert Pruning, and Mixed-Precision Solvers) with their concrete implementations in Python classes, entry points, and pipelines.

Sources: [setup.py:82-97](), [README.md:27-33]()

---

## Core Architectural Entities

### CompressionSession
A singleton object that manages the lifecycle and state of a compression run. It acts as the central hub for coordinating `Modifier` execution and maintaining the `State` of the model being optimized.
*   **Implementation**: Defined in `CompressionSession` class [src/llmcompressor/core/session.py:24-110]().
*   **Access**: Retrieved via the `active_session()` function [src/llmcompressor/core/session.py:20-22]().

### State
A dataclass that holds the current status of the compression process, including the model, recipe, and any intermediate data like loss masks or calibration indices.
*   **Implementation**: `State` class [src/llmcompressor/core/state.py:21-45]().
*   **Key Fields**: `model`, `recipe`, `current_batch_idx`, and `loss_masks` [src/llmcompressor/core/state.py:30-45]().

### Modifier & Modifier Lifecycle
The base unit of compression logic. Modifiers implement specific algorithms (e.g., GPTQ, AWQ, AutoRound) and hook into the session lifecycle.
*   **Lifecycle Hooks**: `on_initialize`, `on_start`, `on_event`, `on_end`, `on_finalize` [src/llmcompressor/modifiers/modifier.py:25-80]().
*   **Implementation**: `Modifier` base class [src/llmcompressor/modifiers/modifier.py:25-80]().

### Recipe YAML
A YAML-based configuration that defines which `Modifier`s to apply, their parameters, and the order of execution.
*   **Implementation**: `Recipe` class [src/llmcompressor/recipe/recipe.py:27-42]().
*   **Creation**: Can be instantiated from strings, files, or lists of modifiers [src/llmcompressor/recipe/recipe.py:88-165]().

### Observer
A module attached to a `torch.nn.Module` to collect statistics (min, max, MSE) about weights or activations during a forward pass. These statistics are used to calculate quantization parameters (scale and zero point).
*   **Types**: `MinMaxObserver`, `MSEObserver`, and memoryless variants like `memoryless_minmax` and `memoryless_mse` [src/llmcompressor/modifiers/quantization/calibration.py:64-78]().
*   **Registry**: Observers are loaded via `Observer.load_from_registry` [src/llmcompressor/modifiers/quantization/calibration.py:80-82]().
*   **Base Class**: `Observer` base class [src/llmcompressor/observers/base.py:29-190]().

### Pipeline Components (`SequentialTracer`, `Subgraph`, `IntermediatesCache`)
*   **SequentialTracer**: A specialized tracer that partitions a model into subgraphs based on sequential targets without tracing inside atomic modules [src/llmcompressor/pipelines/sequential/helpers.py:171-180]().
*   **Subgraph**: A portion of the model's computational graph identified during tracing [src/llmcompressor/pipelines/sequential/helpers.py:34-47]().
*   **IntermediatesCache**: A specialized cache used by the `SequentialPipeline` to store intermediate activations between subgraphs, handling data movement between GPU and CPU [src/llmcompressor/pipelines/cache.py:33-56]().

Sources: [src/llmcompressor/core/session.py:20-110](), [src/llmcompressor/core/state.py:21-45](), [src/llmcompressor/modifiers/modifier.py:25-80](), [src/llmcompressor/recipe/recipe.py:27-165](), [src/llmcompressor/modifiers/quantization/calibration.py:36-82](), [src/llmcompressor/observers/base.py:29-190](), [src/llmcompressor/pipelines/cache.py:33-102](), [src/llmcompressor/pipelines/sequential/helpers.py:34-180]()

---

## Quantization Strategies & Formats

### PTQ & RTN
*   **PTQ (Post-Training Quantization)**: Applying quantization to a pre-trained model using calibration data without full retraining [src/llmcompressor/modifiers/quantization/quantization/base.py:26-31]().
*   **RTN (Round-To-Nearest)**: A basic quantization strategy that maps floating-point values to the nearest integer grid points without error compensation.

### Quantization Strategies
Defines the granularity of the quantization parameters:
*   **TENSOR**: One scale/zero-point for the entire tensor [src/llmcompressor/observers/helpers.py:66-68]().
*   **CHANNEL**: One scale/zero-point per output channel (weights only) [src/llmcompressor/observers/helpers.py:73-75]().
*   **GROUP / TENSOR_GROUP**: Scales/zero-points shared across a block of values (e.g., `group_size=128`) [src/llmcompressor/observers/helpers.py:77-79]().
*   **BLOCK**: 2D block-wise quantization (e.g. for MXFP4/NVFP4) [src/llmcompressor/observers/helpers.py:81-97]().
*   **TOKEN**: Dynamic quantization per token (activations only) [src/llmcompressor/observers/helpers.py:112-115]().
*   **ATTN_HEAD**: Quantization per attention head [src/llmcompressor/observers/helpers.py:153-155]().

### Quantization Schemes & Formats
*   **W8A8 / W4A16 / W4A4**: Bit-width configurations denoting weight and activation precisions (e.g., 8-bit weights and 8-bit activations).
*   **FP8 / NVFP4 / MXFP4 / MXFP8**: Floating-point quantization formats, including NVIDIA FP4 (NVFP4) and Microscaling Formats (MXFP) supported by modern hardware acceleration [README.md:61-75]().
*   **compressed-tensors**: The native serialization format for saved models, fully compatible with vLLM [src/setup.py:136-139](), [README.md:31]().
*   **KV Cache Quantization**: Quantizing Key and Value tensors stored during inference to save memory [src/llmcompressor/modifiers/quantization/quantization/mixin.py:97-107]().

Sources: [src/llmcompressor/modifiers/quantization/quantization/base.py:26-31](), [src/llmcompressor/observers/helpers.py:63-157](), [src/setup.py:136-139](), [README.md:31-69]()

---

## Advanced Algorithms & Modifiers

### GPTQ
A layer-wise post-training quantization algorithm that uses second-order Hessian information to compensate for quantization error [src/llmcompressor/modifiers/gptq/base.py:47-122]().
*   **dampening_frac**: A fraction added to the diagonal of the Hessian matrix to ensure numerical stability during inversion [src/llmcompressor/modifiers/gptq/base.py:127]().
*   **actorder**: Activation ordering in GPTQ that sorts columns by activation magnitude to prioritize sensitive weights [src/llmcompressor/modifiers/gptq/base.py:128]().

### AWQ & SmoothQuant & AutoRound
*   **AWQ (Activation-Aware Weight Quantization)**: Protects salient weights by scaling them based on activation magnitudes using grid search optimization.
*   **SmoothQuant**: Migrates quantization difficulty from activations to weights via channel-wise smoothing scales [src/llmcompressor/modifiers/transform/smoothquant/base.py:34-75]().
*   **AutoRound**: Uses signed gradient descent (SignSGD) and block-wise loss to optimize rounding values and weight clipping [src/llmcompressor/modifiers/autoround/base.py:104-165]().

### SpinQuant & QuIP
Rotation-based quantization techniques that apply random or Hadamard rotations to suppress activation outliers before quantization [src/llmcompressor/modifiers/transform/spinquant/base.py:35-85](), [src/llmcompressor/modifiers/transform/quip/base.py:25-73]().

### HIGGS & QAD
*   **HIGGS**: Collects layer-wise MSE sensitivity data and formulates an integer linear program (ILP) to select an optimal mixed-precision configuration for a target average bitwidth [README.md:54]().
*   **QAD (Quantization-Aware Distillation)**: Runs distillation after weight quantization within the same recipe using cached calibration outputs as the teacher [README.md:55]().

### REAP, MoNE & MoE Linearization
*   **REAP**: Router-weighted Expert Activation Pruning for structural removal of less-relevant MoE experts based on calibration saliency [README.md:57]().
*   **MoNE**: Collapses low-saliency experts into constant "novice" vectors while keeping the router at full width [README.md:58]().
*   **MoE Linearization**: Converting sparse Mixture of Experts structures into uniform execution layouts for compression compatibility.

### MTP (Multi-Token Prediction)
Layer handling for models featuring multi-token prediction heads, ensuring compatibility during compression and checkpoint saving [README.md:62]().

Sources: [src/llmcompressor/modifiers/gptq/base.py:47-175](), [src/llmcompressor/modifiers/transform/smoothquant/base.py:34-75](), [src/llmcompressor/modifiers/autoround/base.py:104-165](), [README.md:52-62]()

---

## Pipeline, Execution & Operational Terms

### Onloading & Offloading
*   **Sequential Onloading**: Decompressing and loading one layer or subgraph at a time into GPU memory during sequential pipeline execution [README.md:56]().
*   **Disk Offloading**: Streaming model weights from disk storage to execution hardware to support extremely large models under memory constraints [README.md:32]().

### Model-Free PTQ & Checkpoint Conversion
*   **Model-Free PTQ**: Quantizing weights directly from safetensors checkpoints without instantiating the full PyTorch model class [src/llmcompressor/entrypoints/model_free/process.py:74-126]().
*   **convert_checkpoint**: Entrypoint utilities for converting external checkpoints (AutoAWQ, ModelOpt NVFP4, etc.) into compatible `compressed-tensors` layouts [README.md:52-60]().

### Operational Metrics & Parameters
*   **imatrix**: Importance matrix gathered during calibration to weight quantization error calculations [README.md:59]().
*   **propagate_error**: A strategy in sequential pipelines where quantization error from one layer is passed to subsequent layers [src/llmcompressor/pipelines/sequential/pipeline.py:162-171]().
*   **Recovery Threshold**: A performance accuracy target used in end-to-end evaluations to verify that compressed models retain a required percentage of baseline accuracy [tests/llmcompressor/transformers/test_e2e.py:45-55]().
*   **Cadence**: A test marker classification indicating how frequently a test runs (e.g., commit, daily) [src/llmcompressor/utils/test/helpers.py:25-35]().

Sources: [README.md:32-59](), [src/llmcompressor/entrypoints/model_free/process.py:74-126](), [src/llmcompressor/pipelines/sequential/pipeline.py:162-171](), [tests/llmcompressor/transformers/test_e2e.py:45-55](), [src/llmcompressor/utils/test/helpers.py:25-35]()

---

## Mapping "Natural Language Space" to "Code Entity Space"

### Diagram 1: Calibration and Quantization Flow
This diagram maps high-level calibration and observation concepts to their underlying code entities.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace[Model Calibration and Quantization]"
        A["Configure Quantization Scheme"] --> B["Initialize Observers"]
        B --> C["Accumulate Calibration Statistics"]
        C --> D["Update Quantization Parameters"]
    end

    subgraph "CodeEntitySpace[src/llmcompressor/modifiers/quantization/]"
        direction TB
        Mixin["QuantizationMixin"] --> Init["initialize_quantization()"]
        Init --> Obs["Observer.load_from_registry()"]
        Obs --> RunObs["observe()"]
        RunObs --> UpQ["update_qparams()"]
    end

    A -.-> Mixin
    B -.-> Obs
    C -.-> RunObs
    D -.-> UpQ
```
Sources: [src/llmcompressor/modifiers/quantization/quantization/mixin.py:59-128](), [src/llmcompressor/modifiers/quantization/calibration.py:36-183]()

### Diagram 2: Sequential Execution and Subgraph Caching
This diagram bridges memory-efficient layerwise pipeline execution to its code implementations.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace[Sequential Offloading and Subgraphs]"
        Concept1["Partition Large Model"]
        Concept2["Execute Subgraph Sequentially"]
        Concept3["Cache Intermediates on CPU"]
    end

    subgraph "CodeEntitySpace[src/llmcompressor/pipelines/]"
        direction TB
        Pipe["SequentialPipeline"] --> Trace["trace_subgraphs()"]
        Trace --> ST["SequentialTracer"]
        ST --> SG["list[Subgraph]"]
        Pipe --> Cache["IntermediatesCache"]
        SG --> FWD["Subgraph.forward()"]
        FWD --> Store["Cache.store()"]
        Store --> CPU["torch.device('cpu')"]
    end

    Concept1 -.-> Trace
    Concept2 -.-> FWD
    Concept3 -.-> Cache
```
Sources: [src/llmcompressor/pipelines/sequential/pipeline.py:52-174](), [src/llmcompressor/pipelines/cache.py:33-102](), [src/llmcompressor/pipelines/sequential/helpers.py:34-180]()

---

## Comprehensive Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **PTQ** | Post-Training Quantization of weights and activations using calibration data. | [src/llmcompressor/modifiers/quantization/quantization/base.py:26-31]() |
| **RTN** | Round-To-Nearest quantization without advanced error compensation. | [src/llmcompressor/modifiers/quantization/quantization/base.py:26-58]() |
| **GPTQ** | Second-order Hessian layer-wise post-training quantization. | [src/llmcompressor/modifiers/gptq/base.py:47-122]() |
| **AWQ** | Activation-Aware Weight Quantization using grid search. | [src/llmcompressor/modifiers/transform/awq/base.py:23-50]() |
| **AutoRound** | Signed gradient descent rounding optimization. | [src/llmcompressor/modifiers/autoround/base.py:104-165]() |
| **HIGGS** | ILP-based mixed-precision solver using MSE sensitivity. | [README.md:54]() |
| **QAD** | Quantization-Aware Distillation flow after weight quantization. | [README.md:55]() |
| **SmoothQuant** | Activation smoothing migration for W8A8 quantization. | [src/llmcompressor/modifiers/transform/smoothquant/base.py:34-75]() |
| **SpinQuant / QuIP** | Rotation-based outlier suppression techniques. | [src/llmcompressor/modifiers/transform/spinquant/base.py:35-85]() |
| **REAP** | Router-weighted Expert Activation Pruning for MoE models. | [src/llmcompressor/modifiers/pruning/reap/base.py:24-40]() |
| **MoNE** | Collapsing low-saliency experts into constant novice vectors. | [README.md:58]() |
| **compressed-tensors** | Native checkpoint save format compatible with vLLM. | [setup.py:136-139]() |
| **FP8 / NVFP4 / MXFP4** | Modern hardware-accelerated floating-point formats. | [README.md:61-75]() |
| **W8A8 / W4A16 / W4A4** | Precision assignment schemes for weights and activations. | [src/llmcompressor/modifiers/quantization/quantization/mixin.py:85-120]() |
| **KV Cache Quantization** | Quantizing attention keys and values to reduce inference memory. | [src/llmcompressor/modifiers/quantization/quantization/mixin.py:97-107]() |
| **MoE Linearization** | Flattening sparse expert networks for uniform compression. | [README.md:57-64]() |
| **MTP** | Multi-Token Prediction layer management. | [README.md:62]() |
| **Sequential Onloading** | Decompressing and loading layers sequentially during execution. | [README.md:56]() |
| **Disk Offloading** | Streaming model weights from disk to reduce peak host memory. | [README.md:32]() |
| **Model-Free PTQ** | Quantizing weights directly from safetensors without full model loading. | [src/llmcompressor/entrypoints/model_free/process.py:74-126]() |
| **convert_checkpoint** | Entrypoint converters for external checkpoint formats. | [README.md:52-60]() |
| **IntermediatesCache** | Cache for storing intermediate activations between pipeline subgraphs. | [src/llmcompressor/pipelines/cache.py:33-56]() |
| **Subgraph** | Partitioned computational graph unit for sequential execution. | [src/llmcompressor/pipelines/sequential/helpers.py:34-47]() |
| **SequentialTracer** | Tracer utility dividing models into subgraphs at target modules. | [src/llmcompressor/pipelines/sequential/helpers.py:171-180]() |
| **CompressionSession** | Singleton hub managing compression state and modifiers. | [src/llmcompressor/core/session.py:24-110]() |
| **Recipe YAML** | Declarative configuration specifying modifiers and execution stages. | [src/llmcompressor/recipe/recipe.py:27-42]() |
| **Modifier Lifecycle** | Hook sequence (`on_initialize`, `on_start`, etc.) executed by modifiers. | [src/llmcompressor/modifiers/modifier.py:25-80]() |
| **Observer** | Module attached to layers to accumulate calibration statistics. | [src/llmcompressor/observers/base.py:29-190]() |
| **imatrix** | Importance matrix utilized for error weighting. | [README.md:59]() |
| **propagate_error** | Sequential pipeline propagation of quantization error across layers. | [src/llmcompressor/pipelines/sequential/pipeline.py:162-171]() |
| **actorder** | Activation-based column sorting for GPTQ calibration accuracy. | [src/llmcompressor/modifiers/gptq/base.py:128]() |
| **dampening_frac** | Hessian diagonal regularization fraction for stability. | [src/llmcompressor/modifiers/gptq/base.py:127]() |
| **Recovery Threshold** | Minimum accuracy retention percentage required in E2E validation. | [tests/llmcompressor/transformers/test_e2e.py:45-55]() |
| **Cadence** | Test suite execution frequency classification marker. | [src/llmcompressor/utils/test/helpers.py:25-35]() |

Sources: [README.md:27-75](), [src/llmcompressor/core/session.py:24-110](), [src/llmcompressor/core/state.py:21-45](), [src/llmcompressor/modifiers/modifier.py:25-80](), [src/llmcompressor/recipe/recipe.py:27-165](), [src/llmcompressor/observers/base.py:29-190](), [src/llmcompressor/pipelines/sequential/pipeline.py:52-174](), [src/llmcompressor/pipelines/cache.py:33-102](), [src/llmcompressor/pipelines/sequential/helpers.py:34-180](), [src/llmcompressor/modifiers/gptq/base.py:47-175](), [src/llmcompressor/entrypoints/model_free/process.py:74-126](), [tests/llmcompressor/transformers/test_e2e.py:45-55](), [src/llmcompressor/utils/test/helpers.py:25-35]()