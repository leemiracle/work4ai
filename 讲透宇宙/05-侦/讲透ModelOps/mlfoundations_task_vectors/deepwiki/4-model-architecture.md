<!-- source: DeepWiki mcp.deepwiki.com · repo mlfoundations/task_vectors · page 4 Model Architecture · fetched 2026-11-28 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/heads.py](src/heads.py)
- [src/modeling.py](src/modeling.py)

</details>



This document describes the modular model architecture components in the Task Vectors repository. The architecture follows a compositional design with three primary building blocks: **ImageEncoder** for feature extraction, **ClassificationHead** for task-specific prediction, and **ImageClassifier** that combines them into complete models. This modular structure enables task vectors to modify model behavior by operating on individual component weights.

For information about how task vectors manipulate these models, see [Core Concepts: Task Vectors and Task Arithmetic](#3). For details on training these models, see [Training and Evaluation](#6).

## Architecture Overview

The model architecture is built on OpenCLIP vision-language models, decomposed into reusable components:

```mermaid
graph TB
    subgraph "External Dependencies"
        OPENCLIP["open_clip library"]
    end
    
    subgraph "src/modeling.py"
        IE["ImageEncoder<br/>(lines 8-48)"]
        CH["ClassificationHead<br/>(lines 52-80)"]
        IC["ImageClassifier<br/>(lines 82-111)"]
        MHIC["MultiHeadImageClassifier<br/>(lines 113-143)"]
    end
    
    subgraph "src/heads.py"
        BUILD["build_classification_head()<br/>(lines 13-51)"]
        GET["get_classification_head()<br/>(lines 54-66)"]
    end
    
    subgraph "Dataset Integration"
        TMPL["get_templates()"]
        DSET["get_dataset()"]
    end
    
    OPENCLIP --> IE
    TMPL --> BUILD
    DSET --> BUILD
    IE --> BUILD
    
    BUILD --> GET
    GET --> CH
    
    IE --> IC
    CH --> IC
    
    IE --> MHIC
    CH --> MHIC
```

**Sources:** [src/modeling.py:1-143](), [src/heads.py:1-67]()

## Component Hierarchy

The following table summarizes the model components and their responsibilities:

| Component | Class | File | Primary Responsibility |
|-----------|-------|------|------------------------|
| Feature Extractor | `ImageEncoder` | [src/modeling.py:8-48]() | Wraps OpenCLIP vision encoder, extracts image embeddings |
| Task-Specific Head | `ClassificationHead` | [src/modeling.py:52-80]() | Linear layer with normalization for classification |
| Single-Task Model | `ImageClassifier` | [src/modeling.py:82-111]() | Combines encoder + head for end-to-end prediction |
| Multi-Task Model | `MultiHeadImageClassifier` | [src/modeling.py:113-143]() | Shared encoder with multiple task-specific heads |
| Head Builder | `build_classification_head()` | [src/heads.py:13-51]() | Constructs zero-shot heads from text embeddings |
| Head Cache Manager | `get_classification_head()` | [src/heads.py:54-66]() | Loads cached heads or builds new ones |

**Sources:** [src/modeling.py:1-143](), [src/heads.py:1-67]()

## ImageEncoder

The `ImageEncoder` class wraps OpenCLIP vision models to provide a consistent interface for feature extraction.

### Class Structure

```mermaid
graph LR
    subgraph "ImageEncoder Initialization"
        ARGS["args object<br/>(model name, cache_dir)"]
        OPENCLIP_CREATE["open_clip.create_model_and_transforms()"]
        MODEL["self.model<br/>(OpenCLIP vision model)"]
        PREPROC["self.train_preprocess<br/>self.val_preprocess"]
    end
    
    ARGS --> OPENCLIP_CREATE
    OPENCLIP_CREATE --> MODEL
    OPENCLIP_CREATE --> PREPROC
    
    subgraph "Forward Pass"
        IMAGES["input images tensor"]
        ENCODE["self.model.encode_image()"]
        FEATURES["output features"]
    end
    
    IMAGES --> ENCODE
    MODEL --> ENCODE
    ENCODE --> FEATURES
```

**Sources:** [src/modeling.py:8-48]()

### Initialization Parameters

The `ImageEncoder.__init__(args, keep_lang=False)` method accepts:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `args.model` | `str` | Model identifier, format: `name` or `name__pretrained__source` |
| `args.openclip_cachedir` | `str` | Cache directory for downloaded model weights |
| `args.cache_dir` | `str` | Directory for feature caching |
| `keep_lang` | `bool` | If `False`, removes text transformer to save memory |

**Model Name Format:** The `args.model` string can specify a pretrained source using the pattern `model_name__pretrained__source`. For example, `ViT-B-32__pretrained__openai` loads ViT-B-32 with OpenAI weights. If `__pretrained__` is omitted, defaults to OpenAI weights [src/modeling.py:13-17]().

**Language Model Removal:** When `keep_lang=False`, the text transformer is deleted via `delattr(self.model, 'transformer')` to reduce memory footprint during image-only operations [src/modeling.py:23-24]().

**Sources:** [src/modeling.py:8-25]()

### Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `forward()` | `forward(self, images) -> Tensor` | Encodes images to feature vectors via `self.model.encode_image()` |
| `__call__()` | `__call__(self, inputs) -> Tensor` | Alias for `forward()` |
| `save()` | `save(self, filename)` | Serializes encoder to disk using `utils.torch_save()` |
| `load()` | `load(cls, model_name, filename)` | Loads encoder from checkpoint (class method) |
| `load_from_state_dict()` | `load_from_state_dict(cls, model_name, state_dict)` | Loads encoder from state dictionary (class method) |

**Sources:** [src/modeling.py:26-48]()

### Feature Extraction Pipeline

```mermaid
sequenceDiagram
    participant Client
    participant ImageEncoder
    participant OpenCLIP as "self.model<br/>(OpenCLIP)"
    
    Client->>ImageEncoder: images tensor<br/>(batch_size, 3, H, W)
    ImageEncoder->>OpenCLIP: encode_image(images)
    OpenCLIP->>OpenCLIP: Vision transformer<br/>forward pass
    OpenCLIP-->>ImageEncoder: features<br/>(batch_size, embed_dim)
    ImageEncoder-->>Client: features tensor
```

**Sources:** [src/modeling.py:26-31]()

## ClassificationHead

The `ClassificationHead` is a specialized linear layer that normalizes input features before classification. It inherits from `torch.nn.Linear` and adds optional L2 normalization.

### Architecture Details

```mermaid
graph LR
    subgraph "ClassificationHead Structure"
        INPUT["input features<br/>(batch_size, input_size)"]
        NORM["L2 normalization<br/>(if self.normalize)"]
        LINEAR["Linear layer<br/>(input_size → output_size)"]
        OUTPUT["logits<br/>(batch_size, output_size)"]
    end
    
    INPUT --> NORM
    NORM --> LINEAR
    LINEAR --> OUTPUT
    
    subgraph "Parameters"
        WEIGHTS["self.weight<br/>(output_size, input_size)"]
        BIASES["self.bias<br/>(output_size)"]
    end
    
    WEIGHTS --> LINEAR
    BIASES --> LINEAR
```

**Sources:** [src/modeling.py:52-80]()

### Initialization

The constructor `ClassificationHead(normalize, weights, biases=None)` accepts:

| Parameter | Type | Description |
|-----------|------|-------------|
| `normalize` | `bool` | Enable L2 normalization of input features before linear transformation |
| `weights` | `Tensor` | Weight matrix of shape `(output_size, input_size)`, cloned as `nn.Parameter` |
| `biases` | `Tensor` or `None` | Optional bias vector; if `None`, initializes to zeros |

The `weights` tensor shape determines both `input_size` and `output_size` via `output_size, input_size = weights.shape` [src/modeling.py:54]().

**Sources:** [src/modeling.py:52-62]()

### Forward Pass with Normalization

The forward method [src/modeling.py:64-67]() implements:

```
if self.normalize:
    inputs = inputs / inputs.norm(dim=-1, keepdim=True)
return super().forward(inputs)  # torch.nn.Linear.forward()
```

This L2 normalization projects features onto the unit hypersphere, which is essential for zero-shot classification where the weights represent text embeddings already normalized during head construction.

**Sources:** [src/modeling.py:64-70]()

### Persistence Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `save(filename)` | Serializes entire `ClassificationHead` object to disk | Uses `utils.torch_save(self, filename)` [src/modeling.py:72-74]() |
| `load(filename)` | Loads `ClassificationHead` from checkpoint | Class method using `utils.torch_load(filename)` [src/modeling.py:76-79]() |

**Sources:** [src/modeling.py:72-79]()

## ImageClassifier

The `ImageClassifier` combines an `ImageEncoder` and `ClassificationHead` into a complete end-to-end model for image classification.

### Component Composition

```mermaid
graph TB
    subgraph "ImageClassifier.__init__()"
        IE_ARG["image_encoder:<br/>ImageEncoder instance"]
        CH_ARG["classification_head:<br/>ClassificationHead instance"]
        
        IE_STORED["self.image_encoder"]
        CH_STORED["self.classification_head"]
        PREPROC["self.train_preprocess<br/>self.val_preprocess"]
        
        IE_ARG --> IE_STORED
        CH_ARG --> CH_STORED
        IE_ARG --> PREPROC
    end
    
    subgraph "Forward Pass: forward(inputs)"
        INPUT["input images"]
        FEATURES["features = self.image_encoder(inputs)"]
        LOGITS["outputs = self.classification_head(features)"]
        
        INPUT --> FEATURES
        FEATURES --> LOGITS
    end
    
    IE_STORED -.used by.-> FEATURES
    CH_STORED -.used by.-> LOGITS
```

**Sources:** [src/modeling.py:82-101]()

### Initialization and Attributes

The constructor `ImageClassifier(image_encoder, classification_head)` stores references to both components and copies preprocessing transforms from the encoder [src/modeling.py:83-89]():

| Attribute | Source | Purpose |
|-----------|--------|---------|
| `self.image_encoder` | Constructor argument | Feature extraction component |
| `self.classification_head` | Constructor argument | Classification component |
| `self.train_preprocess` | From `image_encoder.train_preprocess` | Training image transformations |
| `self.val_preprocess` | From `image_encoder.val_preprocess` | Validation image transformations |

**Sources:** [src/modeling.py:82-89]()

### Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `forward()` | `forward(self, inputs) -> Tensor` | Chains encoder and head: `classification_head(image_encoder(inputs))` [src/modeling.py:95-98]() |
| `__call__()` | `__call__(self, inputs) -> Tensor` | Alias for `forward()` [src/modeling.py:100-101]() |
| `freeze_head()` | `freeze_head(self)` | Sets `requires_grad=False` for head weights and biases [src/modeling.py:91-93]() |
| `save()` | `save(self, filename)` | Serializes entire classifier [src/modeling.py:103-105]() |
| `load()` | `load(cls, filename)` | Loads classifier from checkpoint (class method) [src/modeling.py:107-110]() |

**Head Freezing:** The `freeze_head()` method disables gradient computation for the classification head, useful when fine-tuning only the encoder [src/modeling.py:91-93]().

**Sources:** [src/modeling.py:91-110]()

## MultiHeadImageClassifier

The `MultiHeadImageClassifier` extends the single-head design to support multiple classification tasks with a shared encoder.

### Multi-Head Architecture

```mermaid
graph TB
    subgraph "MultiHeadImageClassifier"
        IE["self.image_encoder<br/>(shared)"]
        HEADS["self.classification_heads<br/>(ModuleList)"]
        
        INPUT["input images"]
        HEAD_IDX["head_idx parameter"]
        
        INPUT --> IE
        IE --> FEATURES["features"]
        
        FEATURES --> HEAD0["classification_heads[0]"]
        FEATURES --> HEAD1["classification_heads[1]"]
        FEATURES --> HEADN["classification_heads[n]"]
        
        HEAD_IDX -.selects.-> HEAD0
        HEAD_IDX -.selects.-> HEAD1
        HEAD_IDX -.selects.-> HEADN
        
        HEAD0 --> OUTPUT["task-specific logits"]
        HEAD1 --> OUTPUT
        HEADN --> OUTPUT
    end
```

**Sources:** [src/modeling.py:113-143]()

### Initialization

The constructor `MultiHeadImageClassifier(image_encoder, classification_heads)` accepts:

| Parameter | Type | Description |
|-----------|------|-------------|
| `image_encoder` | `ImageEncoder` | Shared feature extractor for all tasks |
| `classification_heads` | `list[ClassificationHead]` | List of task-specific heads, stored as `torch.nn.ModuleList` |

The heads are wrapped in `torch.nn.ModuleList` to ensure proper parameter registration [src/modeling.py:117]().

**Sources:** [src/modeling.py:113-120]()

### Forward Pass with Head Selection

The `forward(inputs, head_idx)` method requires explicit head selection:

```
features = self.image_encoder(inputs)
outputs = self.classification_heads[head_idx](features)
return outputs
```

The `head_idx` parameter determines which classification head processes the shared features [src/modeling.py:127-130]().

**Sources:** [src/modeling.py:127-133]()

### Multi-Head Operations

| Method | Purpose | Implementation Notes |
|--------|---------|---------------------|
| `freeze_head()` | Freezes all classification heads | Iterates through `self.classification_heads` setting `requires_grad=False` [src/modeling.py:122-125]() |
| `forward(inputs, head_idx)` | Processes inputs with selected head | Requires `head_idx` to route features to specific head [src/modeling.py:127-130]() |
| `save()` / `load()` | Persists entire multi-head model | Uses `utils.torch_save()` / `utils.torch_load()` [src/modeling.py:135-142]() |

**Sources:** [src/modeling.py:122-142]()

## Classification Head Construction

The classification heads are constructed from text embeddings using the CLIP zero-shot paradigm. This process is implemented in [src/heads.py]().

### Zero-Shot Head Building Process

```mermaid
sequenceDiagram
    participant Client
    participant get_classification_head as "get_classification_head()"
    participant build_classification_head as "build_classification_head()"
    participant Templates as "get_templates()"
    participant Dataset as "get_dataset()"
    participant OpenCLIP as "model.encode_text()"
    
    Client->>get_classification_head: args, dataset
    
    alt Head exists on disk
        get_classification_head->>get_classification_head: Load from cache
        get_classification_head-->>Client: cached ClassificationHead
    else Build new head
        get_classification_head->>build_classification_head: model, dataset_name, ...
        
        build_classification_head->>Templates: get_templates(dataset_name)
        Templates-->>build_classification_head: template functions
        
        build_classification_head->>Dataset: get_dataset(dataset_name, ...)
        Dataset-->>build_classification_head: dataset with classnames
        
        loop For each classname
            build_classification_head->>build_classification_head: Apply templates:<br/>["a photo of a {classname}"]
            build_classification_head->>OpenCLIP: encode_text(tokenized_texts)
            OpenCLIP-->>build_classification_head: text embeddings
            build_classification_head->>build_classification_head: Normalize and average<br/>embeddings
        end
        
        build_classification_head->>build_classification_head: Stack into weight matrix,<br/>scale by logit_scale
        build_classification_head-->>get_classification_head: ClassificationHead(weights)
        get_classification_head->>get_classification_head: Save to disk
        get_classification_head-->>Client: ClassificationHead
    end
```

**Sources:** [src/heads.py:13-66]()

### build_classification_head() Implementation

The `build_classification_head(model, dataset_name, template, data_location, device)` function [src/heads.py:13-51]() constructs zero-shot weights:

| Step | Line Numbers | Operation |
|------|--------------|-----------|
| 1. Get templates | [14]() | Retrieves dataset-specific text templates via `get_templates(dataset_name)` |
| 2. Load dataset | [17-21]() | Loads dataset to access `classnames` attribute |
| 3. Build class embeddings | [26-39]() | For each class: applies templates, tokenizes, encodes, normalizes, averages |
| 4. Stack embeddings | [41-42]() | Stacks class embeddings and transposes to shape `(embed_dim, num_classes)` |
| 5. Scale by logit_scale | [44]() | Multiplies by `logit_scale.exp()` for temperature scaling |
| 6. Create head | [49]() | Returns `ClassificationHead(normalize=True, weights=zeroshot_weights)` |

**Text Template Processing:** For each class name, multiple templates (e.g., "a photo of a {class}", "a rendering of a {class}") are applied, encoded, and averaged to create robust class representations [src/heads.py:28-39]().

**Normalization:** Text embeddings are L2-normalized before averaging `embeddings /= embeddings.norm(dim=-1, keepdim=True)` [src/heads.py:34](), and the averaged embedding is normalized again [src/heads.py:37]().

**Sources:** [src/heads.py:13-51]()

### get_classification_head() Caching

The `get_classification_head(args, dataset)` function [src/heads.py:54-66]() implements a disk cache:

```mermaid
graph TB
    CALL["get_classification_head(args, dataset)"]
    CHECK{"Head exists at<br/>args.save/head_{dataset}.pt?"}
    LOAD["Load from disk:<br/>ClassificationHead.load(filename)"]
    BUILD["Build new head:<br/>build_classification_head()"]
    SAVE["Save to disk:<br/>classification_head.save(filename)"]
    RETURN["Return ClassificationHead"]
    
    CALL --> CHECK
    CHECK -->|Yes| LOAD
    CHECK -->|No| BUILD
    LOAD --> RETURN
    BUILD --> SAVE
    SAVE --> RETURN
```

**Cache Filename Format:** `{args.save}/head_{dataset}.pt` [src/heads.py:55]()

**Sources:** [src/heads.py:54-66]()

## Model Persistence

All model components implement `save()` and `load()` methods for checkpoint management.

### Persistence API Summary

| Class | Save Method | Load Method | Serialization Format |
|-------|-------------|-------------|---------------------|
| `ImageEncoder` | `save(filename)` [src/modeling.py:33-35]() | `load(model_name, filename)` [src/modeling.py:37-41]() | Full object via `utils.torch_save()` |
| `ClassificationHead` | `save(filename)` [src/modeling.py:72-74]() | `load(filename)` [src/modeling.py:76-79]() | Full object via `utils.torch_save()` |
| `ImageClassifier` | `save(filename)` [src/modeling.py:103-105]() | `load(filename)` [src/modeling.py:107-110]() | Full object via `utils.torch_save()` |
| `MultiHeadImageClassifier` | `save(filename)` [src/modeling.py:135-137]() | `load(filename)` [src/modeling.py:139-142]() | Full object via `utils.torch_save()` |

All persistence methods use the `utils.torch_save()` and `utils.torch_load()` utilities for consistent serialization.

**Sources:** [src/modeling.py:33-48](), [src/modeling.py:72-79](), [src/modeling.py:103-110](), [src/modeling.py:135-142]()

## Integration with Task Vectors

The modular architecture enables task vector operations on individual components:

```mermaid
graph LR
    subgraph "Pretrained Model"
        PT_IE["ImageEncoder<br/>(pretrained weights)"]
        PT_CH["ClassificationHead"]
    end
    
    subgraph "Finetuned Model"
        FT_IE["ImageEncoder<br/>(finetuned weights)"]
        FT_CH["ClassificationHead"]
    end
    
    subgraph "TaskVector Operation"
        TV["TaskVector<br/>(weight differences)"]
        TV_OP["Arithmetic operations:<br/>+, -, sum()"]
        APPLY["apply_to(pretrained, scaling_coef)"]
    end
    
    subgraph "Modified Model"
        MOD_IE["ImageEncoder<br/>(modified weights)"]
        MOD_CH["ClassificationHead"]
    end
    
    PT_IE --> TV
    FT_IE --> TV
    TV --> TV_OP
    TV_OP --> APPLY
    PT_IE --> APPLY
    APPLY --> MOD_IE
```

**Task Vector Focus:** Task vectors primarily modify `ImageEncoder` weights, as the classification heads are typically task-specific and not subject to arithmetic operations. The encoder's shared representations are what enable cross-task transfer through weight-space arithmetic.

For detailed information on task vector operations, see [Core Concepts: Task Vectors and Task Arithmetic](#3).

**Sources:** [src/modeling.py:8-48](), [src/task_vectors.py]()

---

