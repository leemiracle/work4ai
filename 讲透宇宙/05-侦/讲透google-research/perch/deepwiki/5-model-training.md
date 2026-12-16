<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/perch · page 5 Model Training · fetched 2026-11-24 -->

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/train/classifier.py](chirp/train/classifier.py)
- [chirp/train/hubert.py](chirp/train/hubert.py)
- [chirp/train/mae.py](chirp/train/mae.py)
- [chirp/train/separator.py](chirp/train/separator.py)

</details>



The model training system in Perch provides comprehensive training loops, initialization procedures, and export functionality for various deep learning models used in bioacoustic analysis. This system supports supervised learning for taxonomy classification, self-supervised learning with HuBERT, source separation, and masked autoencoder approaches.

For information about model architectures and components, see [Model Architectures](#9). For configuration management and experiment setup, see [Configuration System](#10).

## Training Architecture Overview

The training system is built around a common pattern of model initialization, training loops, evaluation, and export, with specialized implementations for different model types.

**Training System Architecture**

```mermaid
graph TB
    subgraph "Model Initialization"
        A["initialize_model()"]
        B["ModelBundle"]
        C["TrainState"]
        D["Checkpoint"]
        A --> B
        A --> C
        A --> D
    end
    
    subgraph "Training Loop"
        E["train()"]
        F["update_step()"]
        G["forward()"]
        H["jax.pmap"]
        E --> F
        F --> G
        F --> H
    end
    
    subgraph "Evaluation"
        I["evaluate()"]
        J["get_metrics()"]
        K["checkpoint_iterator()"]
        I --> J
        I --> K
    end
    
    subgraph "Export"
        L["export_tf_model()"]
        M["Jax2TfModelWrapper"]
        N["SavedModel/TFLite"]
        L --> M
        M --> N
    end
    
    B --> E
    C --> E
    D --> E
    E --> I
    C --> L
    
    style A fill:#e8f5e8
    style E fill:#fff3e0
    style I fill:#f3e5f5
    style L fill:#e1f5fe
```

Sources: [chirp/train/classifier.py:72-148](), [chirp/train/hubert.py:370-714](), [chirp/train/separator.py:81-124]()

## Model Types and Initialization

The training system supports four main model types, each with its own initialization pattern and requirements.

**Model Type Initialization Map**

```mermaid
graph LR
    subgraph "Classifier Models"
        A["TaxonomyModel"]
        B["initialize_model()"]
        C["output_head_metadatas"]
        B --> A
        C --> B
    end
    
    subgraph "Separator Models"
        D["SeparationModel"]
        E["initialize_model()"]
        F["class_lists"]
        E --> D
        F --> E
    end
    
    subgraph "HuBERT Models"
        G["HuBERTModel"]
        H["initialize_model()"]
        I["quantizer_list"]
        J["frontend"]
        H --> G
        I --> H
        J --> H
    end
    
    subgraph "MAE Models"
        K["MaskedAutoencoder"]
        L["initialize_model()"]
        M["Encoder/Decoder"]
        L --> K
        M --> L
    end
    
    style A fill:#e8f5e8
    style D fill:#fff3e0
    style G fill:#f3e5f5
    style K fill:#e1f5fe
```

Sources: [chirp/train/classifier.py:72-148](), [chirp/train/separator.py:81-124](), [chirp/train/hubert.py:370-714](), [chirp/train/mae.py:36-85]()

### ModelBundle and TrainState

All training implementations use a common pattern with `ModelBundle` and `TrainState` objects:

| Component | Purpose | Key Fields |
|-----------|---------|------------|
| `ModelBundle` | Static training objects | `model`, `key`, `ckpt`, `optimizer`, `output_head_metadatas` |
| `TrainState` | Mutable training state | `step`, `params`, `opt_state`, `model_state` |

The `ModelBundle` contains immutable objects needed throughout training, while `TrainState` tracks the evolving model parameters and optimizer state.

Sources: [chirp/train/train_utils.py](), [chirp/train/classifier.py:136-148]()

## Training Loops

### Core Training Pattern

All training loops follow a consistent JAX/Flax pattern with `jax.pmap` for multi-device training:

**Training Loop Flow**

```mermaid
graph TD
    A["train()"] --> B["train_iterator"]
    B --> C["update_step()"]
    C --> D["forward()"]
    C --> E["jax.grad()"]
    E --> F["optimizer.update()"]
    F --> G["optax.apply_updates()"]
    G --> H["TrainState"]
    H --> I["Checkpoint Save"]
    
    D --> J["Model Forward Pass"]
    J --> K["Loss Computation"]
    K --> L["Metrics Collection"]
    
    subgraph "JAX Parallelization"
        M["jax.pmap"]
        N["flax_utils.replicate()"]
        O["jax.lax.pmean()"]
        M --> C
        N --> H
        O --> E
    end
    
    style A fill:#e8f5e8
    style C fill:#fff3e0
    style M fill:#f3e5f5
```

Sources: [chirp/train/classifier.py:151-260](), [chirp/train/hubert.py:717-879]()

### Model-Specific Training Details

#### Classifier Training

The classifier training loop handles multi-label taxonomic classification with configurable output heads:

```python
# Key components in classifier training
def forward(params, key, batch, model_state):
    # Model forward pass with dropout and masking
    model_outputs, model_state = model_bundle.model.apply(
        variables, batch["audio"], train=True, rngs={"dropout": dropout_key}
    )
    # Loss computation across output heads
    losses = train_utils.output_head_loss(
        outputs=model_outputs, output_head_metadatas=model_bundle.output_head_metadatas
    )
```

Sources: [chirp/train/classifier.py:181-209]()

#### HuBERT Training

HuBERT training includes quantizer pretraining and multiple loss components:

```python
# HuBERT-specific training features
def final_loss(outputs, alpha, quant_loss_mult, readout_loss_mult, hubert_loss_mult):
    # Combines quantization, HuBERT, and supervised losses
    quant_loss = quantizer_loss(outputs, quant_loss_mult)
    hubert_loss = hubert_loss_from_outputs(outputs, alpha, hubert_loss_mult)
    readout_loss = supervised_loss(outputs, readout_loss_mult)
```

Sources: [chirp/train/hubert.py:205-236]()

#### Separator Training

Separator training uses MixIT loss for source separation with optional classification:

```python
# Separator training with MixIT loss
estimate, _ = metrics.least_squares_mixit(
    reference=batch['source_audio'], 
    estimate=model_outputs.separated_audio
)
mixit_neg_snr = p_log_snr_loss(batch['source_audio'], estimate, loss_max_snr)
```

Sources: [chirp/train/separator.py:290-303]()

## Loss Functions and Metrics

### Loss Function Hierarchy

**Loss Function Organization**

```mermaid
graph TB
    subgraph "Classification Losses"
        A["optax.sigmoid_binary_cross_entropy"]
        B["taxonomy_loss()"]
        C["output_head_loss()"]
        A --> B
        B --> C
    end
    
    subgraph "Self-Supervised Losses"
        D["hubert_loss_from_outputs()"]
        E["quantizer_loss()"]
        F["filter_loss()"]
        D --> F
        E --> F
    end
    
    subgraph "Separation Losses"
        G["p_log_snr_loss()"]
        H["least_squares_mixit()"]
        I["negative_snr_loss()"]
        G --> I
        H --> G
    end
    
    subgraph "Reconstruction Losses"
        J["MAE MSE Loss"]
        K["Patch Reconstruction"]
        J --> K
    end
    
    style A fill:#e8f5e8
    style D fill:#fff3e0
    style G fill:#f3e5f5
    style J fill:#e1f5fe
```

Sources: [chirp/train/classifier.py:45-52](), [chirp/train/hubert.py:99-114](), [chirp/train/separator.py:52-58]()

### Metrics Collection

Training metrics are collected using CLU (Common Loop Utils) with custom metric types:

| Metric Type | Purpose | Usage |
|-------------|---------|-------|
| `clu_metrics.Average` | Scalar averages | Loss values, learning rates |
| `train_utils.MultiAverage` | Multi-class averages | Per-class losses |
| `train_utils.CollectingMetrics` | Rank-based metrics | ROC-AUC, cMAP |

Sources: [chirp/train/classifier.py:55-69](), [chirp/train/hubert.py:273-340]()

## Checkpointing and Export

### Checkpoint Management

All training loops use `checkpoint.MultihostCheckpoint` for distributed checkpointing:

```python
# Checkpoint initialization and restoration
ckpt = checkpoint.MultihostCheckpoint(workdir)
train_state = ckpt.restore_or_initialize(train_state)

# Periodic checkpointing during training
if (step + 1) % checkpoint_every_steps == 0:
    model_bundle.ckpt.save(flax_utils.unreplicate(train_state))
```

Sources: [chirp/train/classifier.py:135-136](), [chirp/train/classifier.py:256-258]()

### Model Export

The export system converts trained JAX models to TensorFlow SavedModel and TFLite formats:

**Export Pipeline**

```mermaid
graph LR
    A["JAX Model"] --> B["Jax2TfModelWrapper"]
    B --> C["infer_fn()"]
    C --> D["tf.function"]
    D --> E["SavedModel"]
    E --> F["TFLite"]
    
    G["class_lists"] --> H["export_converted_model()"]
    H --> E
    
    subgraph "Export Configuration"
        I["polymorphic_batch"]
        J["output_keys"]
        K["tf_lite_dtype"]
        I --> B
        J --> C
        K --> F
    end
    
    style A fill:#e8f5e8
    style E fill:#fff3e0
    style F fill:#f3e5f5
```

Sources: [chirp/train/classifier.py:391-444](), [chirp/train/separator.py:442-491]()

## Evaluation Loops

### Evaluation Architecture

Evaluation runs continuously during training, monitoring checkpoints and computing validation metrics:

```python
# Evaluation loop pattern
for train_state in train_utils.checkpoint_iterator(
    train_state, model_bundle.ckpt, workdir, num_train_steps, eval_sleep_s
):
    # Compute metrics on validation set
    valid_metrics = valid_metrics_collection.empty()
    for batch in valid_dataset.as_numpy_iterator():
        new_valid_metrics = get_metrics(batch, train_state)
        valid_metrics = valid_metrics.merge(new_valid_metrics)
```

Sources: [chirp/train/classifier.py:339-387](), [chirp/train/hubert.py:966-995]()

### Evaluation Metrics

Evaluation includes both training metrics and additional rank-based metrics:

| Metric Category | Examples | Purpose |
|----------------|----------|---------|
| Loss Metrics | Cross-entropy, SNR loss | Training progress |
| Classification Metrics | ROC-AUC, cMAP | Model performance |
| Clustering Metrics | Cluster diversity, usage | Quantizer analysis |

Sources: [chirp/train/classifier.py:276-290](), [chirp/train/hubert.py:910-923]()

## Run Mode Configuration

The training system supports multiple run modes through the `run()` function:

**Run Mode Flow**

```mermaid
graph TD
    A["run()"] --> B{"mode"}
    B -->|"train"| C["Training Loop"]
    B -->|"eval"| D["Evaluation Loop"] 
    B -->|"export"| E["Model Export"]
    
    C --> F["get_dataset()"]
    C --> G["initialize_model()"]
    C --> H["train()"]
    
    D --> I["get_dataset()"]
    D --> J["initialize_model()"]
    D --> K["evaluate()"]
    
    E --> L["initialize_model()"]
    E --> M["export_tf_model()"]
    
    style A fill:#e8f5e8
    style C fill:#fff3e0
    style D fill:#f3e5f5
    style E fill:#e1f5fe
```

Sources: [chirp/train/classifier.py:447-528](), [chirp/train/hubert.py:998-1109]()

This training system provides a flexible, scalable foundation for training various bioacoustic models while maintaining consistency across different model types and training paradigms.

---

