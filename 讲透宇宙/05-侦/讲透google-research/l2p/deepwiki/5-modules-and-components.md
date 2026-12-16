<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/l2p · page 5 Modules and Components · fetched 2026-11-24 -->

# Modules and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libml/input_pipeline.py](libml/input_pipeline.py)
- [models/prompt.py](models/prompt.py)
- [models/vit.py](models/vit.py)

</details>



This page provides a comprehensive overview of the individual modules and components that comprise the L2P/DualPrompt system. Each module is documented with its primary classes, functions, and responsibilities. For detailed implementation specifics of each module, refer to the child pages: Vision Transformer Module ([5.1](#5.1)), Prompt Module ([5.2](#5.2)), Prefix Attention ([5.3](#5.3)), ResNet Baseline ([5.4](#5.4)), Input Pipeline ([5.5](#5.5)), Utilities and Helpers ([5.6](#5.6)), and Data Augmentation ([5.7](#5.7)).

## Module Organization

The codebase is organized into three primary component categories: model components (implementing neural network architectures), data processing components (handling dataset loading and augmentation), and utility components (providing helper functions for checkpoints and preprocessing). The following table summarizes the core modules:

| Module Category | File Path | Primary Classes/Functions | Purpose |
|----------------|-----------|---------------------------|---------|
| **Model Components** |
| Vision Transformer | `models/vit.py` | `VisionTransformer`, `Encoder`, `Encoder1DBlock` | Core ViT architecture with prompt integration |
| Prompt System | `models/prompt.py` | `Prompt`, `Projection` | Prompt pool and selection mechanism |
| Prefix Attention | `models/prefix_attention.py` | `MultiHeadDotProductAttention` | Attention with prefix-tuning support |
| ResNet Baseline | `models/resnet_v1.py` | `ResNetV1`, `create_model` | ResNet baseline models |
| **Data Processing** |
| Input Pipeline | `libml/input_pipeline.py` | `create_datasets`, `create_split_imagenet_r`, `create_continual_datasets` | Dataset loading and continual learning splits |
| Preprocessing | `libml/preprocess.py` | `train_preprocess`, `eval_preprocess`, `get_augment_preprocess` | Image preprocessing and normalization |
| Augmentation | `libml/augment_ops.py` | `mixup`, `cutmix`, `random_erasing` | Data augmentation operations |
| **Utilities** |
| ViT Utilities | `libml/utils_vit.py` | `load_pretrained`, `init_vit_model` | Checkpoint loading and adaptation |
| Class Statistics | `helper/class_stats.py` | `get_number_filtered_examples` | Dataset statistics computation |
| ImageNet-R Helpers | `helper/imagenet_r.py` | `IR_LABEL_MAP_TF`, `IR_LABEL_LIST_NP` | ImageNet-R label mapping |

Sources: [models/vit.py:1-704](), [models/prompt.py:1-272](), [libml/input_pipeline.py:1-985]()

## Core Model Architecture

The model components implement the neural network architectures used for continual learning. The central architecture is the Vision Transformer with integrated prompting mechanisms.

### Module Hierarchy and Relationships

```mermaid
graph TD
    subgraph "models/vit.py"
        VIT["VisionTransformer<br/>(main model class)"]
        ENC["Encoder<br/>(transformer encoder)"]
        EB["Encoder1DBlock<br/>(single layer)"]
        APE["AddPositionEmbs<br/>(positional encoding)"]
        MLP["MlpBlock<br/>(feed-forward)"]
        CM["create_model()<br/>(factory function)"]
    end
    
    subgraph "models/prompt.py"
        PROMPT["Prompt<br/>(prompt pool module)"]
        PROJ["Projection<br/>(feature projection)"]
        L2N["l2_normalize()<br/>(similarity computation)"]
        PP["prepend_prompt()<br/>(concatenation)"]
    end
    
    subgraph "models/prefix_attention.py"
        MHPA["MultiHeadDotProductAttention<br/>(attention with prefix)"]
    end
    
    CM --> VIT
    VIT --> ENC
    VIT --> PROMPT
    ENC --> EB
    ENC --> APE
    EB --> MLP
    EB --> MHPA
    PROMPT --> PROJ
    PROMPT --> L2N
    PROMPT --> PP
    
    style VIT fill:#f9f9f9
    style ENC fill:#f9f9f9
    style PROMPT fill:#f9f9f9
    style MHPA fill:#f9f9f9
```

**Module Hierarchy: Core Model Components**

The diagram shows the primary classes and their relationships. `VisionTransformer` is the top-level model class that orchestrates all components. It contains an `Encoder` which consists of multiple `Encoder1DBlock` layers. Each block uses `MultiHeadDotProductAttention` for self-attention and `MlpBlock` for feed-forward computation. The `Prompt` module manages prompt pool and selection, integrating with the transformer through the encoder.

Sources: [models/vit.py:259-480](), [models/prompt.py:109-272](), [models/vit.py:162-257]()

### VisionTransformer Class Structure

The `VisionTransformer` class [models/vit.py:259-480]() is the main model entry point. Key attributes and methods:

**Key Attributes:**
- `num_classes`: Total number of classes for classification
- `patches`: Patch size configuration (e.g., 16x16)
- `transformer`: Transformer configuration (layers, heads, MLP dimension)
- `hidden_size`: Embedding dimension (768 for ViT-B/16)
- `prompt_params`: E-Prompt configuration dictionary
- `prefix_params`: G-Prompt configuration dictionary
- `classifier`: Classification strategy ('token', 'gap', 'prompt', 'token+prompt')

**Key Methods:**
- `__call__(inputs, prompt_mask, task_id, cls_features, label)`: Forward pass that:
  1. Applies patch embedding via convolution [models/vit.py:310-316]()
  2. Initializes G-Prompt (prefix) parameters if configured [models/vit.py:318-344]()
  3. Initializes E-Prompt pool module if configured [models/vit.py:361-406]()
  4. Adds class token [models/vit.py:424-427]()
  5. Passes through encoder [models/vit.py:429-438]()
  6. Extracts features based on classifier type [models/vit.py:440-460]()
  7. Computes logits [models/vit.py:472-477]()

The `create_model()` function [models/vit.py:650-693]() serves as a factory that constructs a `VisionTransformer` instance from configuration, handling the setup of prompt and prefix parameters.

Sources: [models/vit.py:259-480](), [models/vit.py:650-693]()

### Prompt Module Structure

The `Prompt` class [models/prompt.py:109-272]() implements both simple prompting and prompt pool with selection. Key components:

**Attributes:**
- `length`: Length of each prompt vector
- `prompt_pool`: Boolean indicating if using a pool
- `pool_size`: Number of prompts in the pool
- `top_k`: Number of prompts to select per input
- `embedding_key`: Method for computing query keys ('mean', 'max', 'mean_max', 'cls')
- `prompt_key`: Boolean for learnable vs. derived keys
- `use_prefix_tune_for_e_prompt`: Boolean for prefix-style vs. prepend-style prompts
- `num_layers`: Number of layers to add prompts to

**Key Functionality in `__call__()` [models/prompt.py:152-271]():**

1. **Prompt Pool Mode** [models/prompt.py:160-250]():
   - Initializes prompt parameters: shape `(num_layers, pool_size, length, embed_dim)` for standard prompts or `(num_layers, 2, pool_size, length, num_heads, head_dim)` for prefix-style
   - Computes query from input embeddings based on `embedding_key` strategy [models/prompt.py:178-191]()
   - Computes or retrieves prompt keys [models/prompt.py:193-202]()
   - Performs L2-normalized similarity matching [models/prompt.py:204-209]()
   - Selects top-k prompts via `jax.lax.top_k` [models/prompt.py:210]()
   - Optionally uses batchwise selection (majority voting) [models/prompt.py:211-216]()
   - Gathers selected prompts and reshapes for concatenation [models/prompt.py:225-240]()
   - Computes pull constraint loss [models/prompt.py:246-250]()

2. **Simple Prompt Mode** [models/prompt.py:252-268]():
   - Initializes single prompt without selection
   - Expands to batch size

Sources: [models/prompt.py:109-272](), [models/prompt.py:31-36]()

## Data Processing Components

The data processing components handle dataset loading, preprocessing, and creation of continual learning benchmarks.

### Input Pipeline Architecture

```mermaid
graph TD
    subgraph "libml/input_pipeline.py - Main Functions"
        GDF["get_dataset_fns()<br/>lines 78-513"]
        CD["create_datasets()<br/>lines 516-596"]
        CCD["create_continual_datasets()<br/>lines 615-654"]
        CSIR["create_split_imagenet_r()<br/>lines 657-691"]
        C5D["create_5datasets()<br/>lines 786-840"]
        CC50["create_core50()<br/>lines 844-891"]
        CGC["create_gaussian_cifar100()<br/>lines 942-984"]
        CF["class_filter()<br/>lines 599-612"]
    end
    
    subgraph "libml/preprocess.py - Preprocessing"
        TP["train_preprocess()"]
        EP["eval_preprocess()"]
        GAP["get_augment_preprocess()"]
        TCP["train_cifar_preprocess()"]
        CEP["cifar_eval_preprocess()"]
    end
    
    subgraph "TFDS Integration"
        TB["tfds.builder()"]
        DS["tf.data.Dataset"]
    end
    
    GDF --> TP
    GDF --> EP
    GDF --> GAP
    CD --> GDF
    CD --> TB
    CD --> DS
    CCD --> CD
    CCD --> CF
    CSIR --> CD
    CSIR --> CF
    C5D --> CD
    CC50 --> CD
    CGC --> CD
    CGC --> CF
    
    style GDF fill:#f9f9f9
    style CD fill:#f9f9f9
    style CCD fill:#f9f9f9
    style CSIR fill:#f9f9f9
```

**Input Pipeline Function Organization**

The input pipeline is organized around several key functions that handle different aspects of dataset creation. `get_dataset_fns()` is the central function that returns dataset-specific preprocessing functions. Higher-level functions like `create_split_imagenet_r()` and `create_continual_datasets()` use these to construct complete continual learning benchmarks.

Sources: [libml/input_pipeline.py:78-513](), [libml/input_pipeline.py:516-596](), [libml/input_pipeline.py:615-654]()

### Key Input Pipeline Functions

**`get_dataset_fns(config, label_offset, subsample_rate)`** [libml/input_pipeline.py:78-513]()

Returns dataset builder and preprocessing functions for a specific dataset. Handles:
- Dataset builder initialization (TFDS or custom)
- Train/test split determination
- Mean/std normalization constants
- Augmentation configuration
- Batch-level preprocessing (Mixup/CutMix)

Returns tuple: `(dataset_builder, train_split, preprocess_fn, eval_preprocess_fn, test_split_name, batch_preprocess_fn)`

Supports datasets:
- ImageNet variants [libml/input_pipeline.py:95-159]()
- CORe50 [libml/input_pipeline.py:160-237]()
- CIFAR-10/100, SVHN, DomainNet [libml/input_pipeline.py:239-321]()
- MNIST variants [libml/input_pipeline.py:322-407]()
- ImageNet-R [libml/input_pipeline.py:409-500]()

**`create_datasets(config, data_rng, filter_fn, label_offset, subsample_rate)`** [libml/input_pipeline.py:516-596]()

Creates training and evaluation datasets from TFDS. Key steps:
1. Calls `get_dataset_fns()` to get preprocessing functions
2. Uses `deterministic_data.create_dataset()` for deterministic loading [libml/input_pipeline.py:542-553]()
3. Applies optional batch preprocessing (Mixup/CutMix) [libml/input_pipeline.py:555-562]()
4. Creates evaluation dataset with optional padding [libml/input_pipeline.py:569-593]()

**`create_split_imagenet_r(config, rng)`** [libml/input_pipeline.py:657-691]()

Creates the Split ImageNet-R benchmark with 10 tasks of 20 classes each:
1. Gets class statistics via `get_imagenet_r_class_stats()` [libml/input_pipeline.py:694-717]()
2. Iterates through tasks, creating filtered datasets [libml/input_pipeline.py:676-689]()
3. Uses `IR_LABEL_LIST_NP` for label mapping [libml/input_pipeline.py:684]()
4. Returns lists of train/eval datasets, statistics, and class masks

**`create_continual_datasets(config, data_rng, task_id)`** [libml/input_pipeline.py:615-654]()

Creates a single task for class-incremental benchmarks (e.g., Split CIFAR-100):
1. Determines class order (random or sequential) [libml/input_pipeline.py:634-636]()
2. Computes allowed classes for current task [libml/input_pipeline.py:637-640]()
3. Creates filter function for class filtering [libml/input_pipeline.py:641]()
4. Calls `create_datasets()` with filter [libml/input_pipeline.py:646]()
5. Retrieves class statistics [libml/input_pipeline.py:648-653]()

**`create_5datasets(config, rng)`** [libml/input_pipeline.py:786-840]()

Creates the 5-Datasets benchmark where each task is a different dataset:
1. Iterates through dataset list (CIFAR-10, MNIST, SVHN, notMNIST, Fashion-MNIST) [libml/input_pipeline.py:803-838]()
2. Uses `label_offset` to ensure non-overlapping labels [libml/input_pipeline.py:810]()
3. Handles special cases (e.g., notMNIST split) [libml/input_pipeline.py:823-833]()

**`create_gaussian_cifar100(config, rng)`** [libml/input_pipeline.py:942-984]()

Creates CIFAR-100 with Gaussian class overlap schedule:
1. Generates schedule using `gaussian_schedule()` [libml/input_pipeline.py:948-953]()
2. Creates single test set [libml/input_pipeline.py:955-959]()
3. For each episode, filters dataset by label set [libml/input_pipeline.py:960-983]()

**`class_filter(x, allowed_labels)`** [libml/input_pipeline.py:599-612]()

Filter function used with TFDS to keep only specified classes. Uses TensorFlow operations for efficient filtering during dataset iteration.

Sources: [libml/input_pipeline.py:78-513](), [libml/input_pipeline.py:516-596](), [libml/input_pipeline.py:615-654](), [libml/input_pipeline.py:657-691](), [libml/input_pipeline.py:786-840](), [libml/input_pipeline.py:942-984](), [libml/input_pipeline.py:599-612]()

## Module Interaction Patterns

The following diagram illustrates how the main components interact during a typical forward pass:

```mermaid
sequenceDiagram
    participant Input as "Input Images<br/>(batch)"
    participant VIT as "VisionTransformer<br/>models/vit.py"
    participant PROMPT as "Prompt Module<br/>models/prompt.py"
    participant ENC as "Encoder<br/>models/vit.py"
    participant EB as "Encoder1DBlock<br/>models/vit.py"
    participant ATT as "MultiHeadDotProductAttention<br/>models/prefix_attention.py"
    
    Input->>VIT: __call__(inputs, prompt_mask, task_id)
    VIT->>VIT: Patch embedding (Conv2D)
    VIT->>VIT: Initialize G-Prompt prefix params
    
    alt E-Prompt Pool Configured
        VIT->>PROMPT: __call__(x_embed, prompt_mask, task_id)
        PROMPT->>PROMPT: Compute embedding key (mean/max/cls)
        PROMPT->>PROMPT: L2 normalize keys and query
        PROMPT->>PROMPT: Similarity matching (matmul)
        PROMPT->>PROMPT: top_k selection
        PROMPT->>PROMPT: Gather selected prompts
        PROMPT-->>VIT: batched_prompt, prompt_idx, reduce_sim
    end
    
    VIT->>VIT: Add class token
    VIT->>ENC: Encoder.__call__(x, train=True)
    ENC->>ENC: AddPositionEmbs
    
    loop For each layer
        alt Layer has G-Prompt
            ENC->>ENC: Expand prefix to batch
        end
        alt Layer has E-Prompt
            ENC->>ENC: Concatenate/use E-Prompt
        end
        ENC->>EB: Encoder1DBlock.__call__(x)
        EB->>EB: LayerNorm
        EB->>ATT: MultiHeadDotProductAttention(x, x)
        alt Prefix exists
            ATT->>ATT: Concatenate prefix to keys/values
        end
        ATT-->>EB: Attention output
        EB->>EB: MlpBlock (FFN)
        EB-->>ENC: Block output
    end
    
    ENC->>ENC: Final LayerNorm
    ENC-->>VIT: Encoded features
    VIT->>VIT: Extract features (token/gap/prompt)
    VIT->>VIT: Classification head
    VIT-->>Input: logits, prompt_idx, reduce_sim
```

**Forward Pass Sequence**

This sequence diagram shows the interaction between components during a forward pass. The `VisionTransformer` orchestrates the process, optionally querying the `Prompt` module for E-Prompt selection, then passing through the `Encoder` which iterates through blocks. Each `Encoder1DBlock` uses `MultiHeadDotProductAttention` which may incorporate prefix-tuning for G-Prompt.

Sources: [models/vit.py:299-479](), [models/prompt.py:152-271](), [models/vit.py:186-256]()

## Component Dependencies

The following table maps the key dependencies between modules:

| Component | Depends On | Purpose of Dependency |
|-----------|------------|----------------------|
| `VisionTransformer` | `Encoder`, `Prompt`, `prefix_attention` | Integrates prompting into transformer architecture |
| `Encoder` | `Encoder1DBlock`, `AddPositionEmbs`, `Prompt` (utilities) | Stacks transformer blocks with prompt injection |
| `Encoder1DBlock` | `MultiHeadDotProductAttention`, `MlpBlock` | Single transformer layer with attention and FFN |
| `MultiHeadDotProductAttention` | `flax.linen` | Attention mechanism with optional prefix concatenation |
| `Prompt` | `l2_normalize`, `expand_to_batch`, `prepend_prompt` | Prompt selection and manipulation utilities |
| `create_datasets` | `get_dataset_fns`, `deterministic_data`, `preprocess` | Builds datasets with preprocessing |
| `create_split_imagenet_r` | `create_datasets`, `class_filter`, `IR_LABEL_LIST_NP` | Constructs ImageNet-R benchmark |
| `create_continual_datasets` | `create_datasets`, `class_filter`, `get_number_filtered_examples` | Constructs class-incremental benchmarks |

Sources: [models/vit.py:1-30](), [models/prompt.py:1-30](), [libml/input_pipeline.py:1-40]()

## Key Design Patterns

### Factory Pattern

The `create_model()` function [models/vit.py:650-693]() implements a factory pattern for model instantiation:

```python
# Pseudocode representation
def create_model(name, config):
    # 1. Get base model configuration
    model_config = MODEL_CONFIGS[name]  # e.g., 'ViT-B_16'
    
    # 2. Apply configuration overrides
    if config.get('use_e_prompt'):
        prompt_params = {...}  # Extract E-Prompt config
        model_config['prompt_params'] = prompt_params
    
    if config.get('use_g_prompt'):
        prefix_params = {...}  # Extract G-Prompt config
        model_config['prefix_params'] = prefix_params
    
    # 3. Return partial function
    return functools.partial(VisionTransformer, **model_config)
```

This pattern allows flexible configuration while maintaining a clean separation between base model definitions and experiment-specific customizations.

### Strategy Pattern

The `Prompt` module implements a strategy pattern for prompt selection through the `embedding_key` parameter [models/prompt.py:178-191]():

- `'mean'`: Average pooling over sequence dimension
- `'max'`: Max pooling over sequence dimension
- `'mean_max'`: Weighted combination of max and mean
- `'cls'`: Uses cls token features if provided

This allows easy experimentation with different query computation strategies without modifying the core prompt selection logic.

### Functional Composition

The preprocessing pipeline uses functional composition [libml/input_pipeline.py:120-128]():

```python
# Pseudocode
basic_preprocess_fn = functools.partial(preprocess.train_preprocess, crop_size=crop_size)
preprocess_fn = preprocess.get_augment_preprocess(
    config.get(AUGMENT),
    colorjitter_params=config.get(COLORJITTER),
    randerasing_params=config.get(RANDOM_ERASING),
    mean=mean,
    std=std,
    basic_process=basic_preprocess_fn
)
```

This composes preprocessing operations by wrapping the basic preprocessing with optional augmentations, maintaining flexibility and modularity.

Sources: [models/vit.py:650-693](), [models/prompt.py:136-191](), [libml/input_pipeline.py:113-128]()

## Module Configuration

Most modules are configured through `ml_collections.ConfigDict` objects passed from configuration files. Key configuration patterns:

### VisionTransformer Configuration

Configured via `create_model()` which merges:
1. Base model config from `MODEL_CONFIGS` (e.g., ViT-B/16 architecture)
2. Experiment-specific overrides (prompts, prefixes, classifier type)
3. Continual learning parameters (num_tasks, num_classes_per_task)

Example configuration structure:
- `config.model`: Model name ('ViT-B_16')
- `config.use_e_prompt`: Enable E-Prompt
- `config.prompt_pool_param`: E-Prompt pool configuration
- `config.use_g_prompt`: Enable G-Prompt
- `config.g_prompt_length`: G-Prompt length
- `config.vit_classifier`: Classification strategy

### Prompt Module Configuration

Configured through nested dictionary in `prompt_params`:
- `e_prompt_layer_idx`: Layers to add E-Prompt (int or list)
- `use_prefix_tune_for_e_prompt`: Prefix-style vs prepend-style
- `prompt_pool`: Dictionary containing pool configuration
  - `length`: Prompt length
  - `pool_size`: Number of prompts
  - `top_k`: Number to select
  - `embedding_key`: Query computation strategy
  - `prompt_key`: Use learnable keys
  - `batchwise_prompt`: Majority vote selection

### Input Pipeline Configuration

Configured through main config:
- `config.dataset`: Dataset name
- `config.input_size`: Input resolution
- `config.resize_size`: Resize resolution (for upsampling)
- `config.norm_01`: Use 0-1 normalization vs mean/std
- `config.augment`: Augmentation configuration
- `config.continual`: Continual learning parameters
  - `num_tasks`: Number of tasks
  - `num_classes_per_task`: Classes per task
  - `rand_seed`: Random seed for class order

Sources: [models/vit.py:650-693](), [models/prompt.py:109-150](), [libml/input_pipeline.py:78-92]()

## Error Handling and Validation

Key validation patterns in the codebase:

### Model Configuration Validation

`create_model()` validates model existence [models/vit.py:653-654]():
```python
if name not in MODEL_CONFIGS:
    raise ValueError(f'Model {name} does not exist.')
```

### Prompt Initialization Validation

`reinit_from_sample_of_embeddings()` validates shape compatibility [models/prompt.py:70-74]():
```python
if embeddings.shape[-1] != shape[-1]:
    raise ValueError(
        "Shape mismatch between the number of features in the "
        f"embeddings: {embeddings.shape[-1]} and the requested prompt shape "
        f"{shape[-1]}.")
```

### Input Shape Assertions

Throughout the codebase, assertions validate tensor shapes [models/vit.py:140](), [models/prompt.py:66-68]():
```python
assert inputs.ndim == 3, f'Expected (batch, seq, hidden) got {inputs.shape}'
assert len(shape) == 2
assert len(embeddings.shape) == 2
```

These patterns ensure early failure with informative error messages when configuration or data is invalid.

Sources: [models/vit.py:653-654](), [models/prompt.py:66-84](), [models/vit.py:140]()

---

For detailed information about specific modules, refer to the following child pages:
- Vision Transformer implementation details: [5.1](#5.1)
- Prompt pool and selection mechanisms: [5.2](#5.2)
- Prefix-tuning attention: [5.3](#5.3)
- ResNet baseline models: [5.4](#5.4)
- Dataset loading and preprocessing: [5.5](#5.5)
- Checkpoint and utility functions: [5.6](#5.6)
- Data augmentation operations: [5.7](#5.7)

---

