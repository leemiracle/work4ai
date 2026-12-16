<!-- source: DeepWiki mcp.deepwiki.com · repo pyannote/pyannote-audio · page 8 Training and Optimization · fetched 2026-11-19 -->

# Training and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [notebook/example.ipynb](notebook/example.ipynb)
- [notebook/inference.ipynb](notebook/inference.ipynb)
- [notebook/sharing.ipynb](notebook/sharing.ipynb)
- [src/pyannote/audio/core/inference.py](src/pyannote/audio/core/inference.py)
- [src/pyannote/audio/core/io.py](src/pyannote/audio/core/io.py)
- [src/pyannote/audio/core/task.py](src/pyannote/audio/core/task.py)
- [src/pyannote/audio/pipelines/speech_separation.py](src/pyannote/audio/pipelines/speech_separation.py)
- [src/pyannote/audio/tasks/__init__.py](src/pyannote/audio/tasks/__init__.py)
- [src/pyannote/audio/tasks/embedding/mixins.py](src/pyannote/audio/tasks/embedding/mixins.py)
- [src/pyannote/audio/tasks/segmentation/mixins.py](src/pyannote/audio/tasks/segmentation/mixins.py)
- [src/pyannote/audio/tasks/segmentation/speaker_diarization.py](src/pyannote/audio/tasks/segmentation/speaker_diarization.py)
- [tests/data/empty.wav](tests/data/empty.wav)
- [tests/inference_test.py](tests/inference_test.py)
- [tests/tasks/test_reproducibility.py](tests/tasks/test_reproducibility.py)
- [tests/test_run_notebooks.py](tests/test_run_notebooks.py)
- [tests/test_train.py](tests/test_train.py)

</details>



This page provides an overview of training models and optimizing pipelines in pyannote.audio. It covers the Task-based training workflow, PyTorch Lightning integration, reproducibility considerations, and introduces pipeline optimization and benchmarking capabilities.

For detailed information about the training workflow including data preparation and model setup, see [Training Workflow](#8.1). For pipeline hyperparameter optimization, see [Pipeline Optimization](#8.2). For evaluation and benchmarking, see [Benchmarking and Evaluation](#8.3).

## Overview

pyannote.audio uses a Task-based architecture built on top of PyTorch Lightning for model training. Each `Task` defines a specific machine learning problem (e.g., voice activity detection, speaker diarization, speaker embedding) and handles data preparation, sample generation, loss computation, and validation.

**Training Flow Diagram**

```mermaid
graph TD
    Protocol["Protocol<br/>(pyannote.database)"]
    Task["Task Instance<br/>(e.g., VoiceActivityDetection)"]
    Model["Model Instance<br/>(e.g., SimpleSegmentationModel)"]
    Trainer["PyTorch Lightning Trainer"]
    Checkpoint["Checkpoint<br/>(.ckpt file)"]
    
    Protocol --> Task
    Task --> Model
    Model --> Trainer
    Trainer -->|"trainer.fit(model)"| Training["Training Loop"]
    Training --> Validation["Validation Loop"]
    Validation --> Checkpoint
    
    Task -.->|"provides"| DataLoader["train_dataloader()<br/>val_dataloader()"]
    Task -.->|"defines"| Specs["Specifications<br/>(problem, resolution, classes)"]
    Model -.->|"uses"| Specs
    
    Training -.->|"calls"| ModelStep["model.training_step()"]
    Validation -.->|"calls"| ValStep["model.validation_step()"]
```

Sources: [src/pyannote/audio/core/task.py:189-308](), [tests/test_train.py:72-76]()

## Task Framework

### Task Base Class

All training tasks inherit from the `Task` base class which itself extends `lightning.LightningDataModule`. The `Task` class provides a unified interface for defining machine learning problems.

**Key Task Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| `protocol` | `Protocol` | pyannote.database protocol providing train/dev/test data |
| `duration` | `float` | Chunk duration in seconds (default: 2.0) |
| `min_duration` | `float` | Minimum chunk duration for variable-length training |
| `batch_size` | `int` | Number of samples per batch (default: 32) |
| `num_workers` | `int` | Number of data loading workers |
| `cache` | `str` | Path to cache prepared metadata |
| `warm_up` | `tuple[float, float]` | Warm-up duration for left/right edges |
| `augmentation` | `BaseWaveformTransform` | Audio augmentation transform |
| `metric` | `Metric` | Validation metric(s) |

Sources: [src/pyannote/audio/core/task.py:249-261]()

### Task Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Instantiation
    Instantiation --> prepare_data
    
    state prepare_data {
        [*] --> CheckCache
        CheckCache --> LoadFromCache: Cache exists
        CheckCache --> PrepareFromProtocol: No cache
        PrepareFromProtocol --> SaveToCache
        SaveToCache --> [*]
        LoadFromCache --> [*]
    }
    
    prepare_data --> setup
    
    state setup {
        [*] --> LoadPreparedData
        LoadPreparedData --> DefineSpecifications
        DefineSpecifications --> PrepareValidation
        PrepareValidation --> [*]
    }
    
    setup --> Training
    
    state Training {
        [*] --> train_dataloader
        train_dataloader --> IterateChunks
        IterateChunks --> CollateAndAugment
        CollateAndAugment --> [*]
    }
    
    Training --> Validation
    
    state Validation {
        [*] --> val_dataloader
        val_dataloader --> GetValidationChunks
        GetValidationChunks --> ComputeMetrics
        ComputeMetrics --> [*]
    }
    
    Validation --> [*]
```

Sources: [src/pyannote/audio/core/task.py:309-444](), [src/pyannote/audio/tasks/segmentation/mixins.py:254-300]()

### Available Tasks

**Segmentation Tasks**

| Task | Class | Purpose |
|------|-------|---------|
| Voice Activity Detection | `VoiceActivityDetection` | Binary speech/non-speech detection |
| Speaker Diarization | `SpeakerDiarization` | Multi-speaker segmentation with powerset encoding |
| Multi-Label Segmentation | `MultiLabelSegmentation` | Custom multi-label frame-level classification |

**Embedding Tasks**

| Task | Class | Purpose |
|------|-------|---------|
| Speaker Embedding | `SupervisedRepresentationLearningWithArcFace` | Speaker representation learning with ArcFace loss |

**Separation Tasks**

| Task | Class | Purpose |
|------|-------|---------|
| Speech Separation | `PixIT` | Permutation-invariant source separation |

Sources: [src/pyannote/audio/tasks/__init__.py:24-39](), [tests/test_train.py:31-36]()

## Training Workflow

### Basic Training Example

```python
from pyannote.database import registry, FileFinder
from pyannote.audio.tasks import VoiceActivityDetection
from pyannote.audio.models.segmentation.debug import SimpleSegmentationModel
from lightning import Trainer

# Load protocol
protocol = registry.get_protocol(
    "Debug.SpeakerDiarization.Debug",
    preprocessors={"audio": FileFinder()}
)

# Create task
vad = VoiceActivityDetection(
    protocol,
    duration=2.0,
    batch_size=16,
    num_workers=4
)

# Create model with task
model = SimpleSegmentationModel(task=vad)

# Train
trainer = Trainer(max_epochs=10, accelerator="cpu")
trainer.fit(model)
```

Sources: [notebook/example.ipynb:30-48](), [tests/test_train.py:72-76]()

### Data Preparation and Caching

The `prepare_data()` method processes the protocol and creates structured metadata. This can be time-consuming for large datasets, so results can be cached:

```python
from tempfile import mkstemp

# Create cache file
cache_path = mkstemp()[1]

# First run: prepares and caches data
task1 = VoiceActivityDetection(protocol, cache=cache_path)
model1 = SimpleSegmentationModel(task=task1)
trainer1 = Trainer(fast_dev_run=True)
trainer1.fit(model1)

# Second run: loads from cache (much faster)
task2 = VoiceActivityDetection(protocol, cache=cache_path)
model2 = SimpleSegmentationModel(task=task2)
trainer2 = Trainer(fast_dev_run=True)
trainer2.fit(model2)
```

**Prepared Data Structure**

The cached data contains:

- `audio-path`: Array of N paths to audio files
- `audio-metadata`: Array of N metadata (subset, scope, database)
- `audio-annotated`: Array of N annotated durations
- `annotations-regions`: Array of M annotated regions
- `audio-regions-ids`: Array of N start/end indices
- `annotations-segments`: Array of M' segments with labels
- `metadata-labels`: Label indices by scope

Sources: [src/pyannote/audio/core/task.py:309-357](), [tests/test_train.py:79-88]()

### Training Data Generation

```mermaid
graph LR
    subgraph "train__iter__()"
        RNG["Worker-specific RNG"]
        SelectFile["Select File<br/>(proportional to<br/>annotated duration)"]
        SelectRegion["Select Region<br/>(proportional to<br/>region duration)"]
        SampleChunk["Sample Chunk<br/>(random position<br/>in region)"]
        PrepareChunk["prepare_chunk()<br/>(load audio,<br/>extract labels)"]
    end
    
    RNG --> SelectFile
    SelectFile --> SelectRegion
    SelectRegion --> SampleChunk
    SampleChunk --> PrepareChunk
    PrepareChunk --> Batch["Batch<br/>(X, y, meta)"]
    
    Batch --> Collate["collate_fn()"]
    Collate --> Augment["Augmentation"]
    Augment --> Model["Model Forward"]
```

Sources: [src/pyannote/audio/tasks/segmentation/mixins.py:68-181]()

## PyTorch Lightning Integration

### Trainer Configuration

PyTorch Lightning's `Trainer` handles the training loop, validation, checkpointing, and logging:

```python
from lightning import Trainer
from lightning.pytorch.callbacks import ModelCheckpoint, EarlyStopping

# Basic trainer
trainer = Trainer(
    max_epochs=10,
    accelerator="cpu",  # or "cuda", "mps"
    devices=1
)

# With callbacks
checkpoint_callback = ModelCheckpoint(
    monitor="validation_loss",
    save_top_k=3,
    mode="min"
)

early_stop_callback = EarlyStopping(
    monitor="validation_loss",
    patience=5,
    mode="min"
)

trainer = Trainer(
    max_epochs=100,
    callbacks=[checkpoint_callback, early_stop_callback]
)
```

Sources: [tests/test_train.py:75-76](), [notebook/inference.ipynb:47]()

### Training and Validation Steps

The model's `training_step()` and `validation_step()` methods are called automatically:

**Training Step Flow**

```mermaid
graph TD
    Batch["Batch<br/>{X, y, meta}"]
    Forward["model(X)<br/>→ y_pred"]
    ComputeLoss["task.compute_loss()<br/>(y_pred, y)"]
    Log["log('train_loss')"]
    Backward["Backward Pass<br/>(automatic)"]
    
    Batch --> Forward
    Forward --> ComputeLoss
    ComputeLoss --> Log
    Log --> Backward
```

**Validation Step Flow**

```mermaid
graph TD
    ValBatch["Validation Batch"]
    ValForward["model(X)<br/>→ y_pred"]
    UpdateMetric["metric.update()<br/>(y_pred, y)"]
    LogMetric["log_dict(metric)"]
    Visualize["Visualize Samples<br/>(every 2^n epochs)"]
    
    ValBatch --> ValForward
    ValForward --> UpdateMetric
    UpdateMetric --> LogMetric
    ValForward --> Visualize
```

Sources: [src/pyannote/audio/tasks/segmentation/mixins.py:302-437]()

## Reproducibility

### Seeding for Deterministic Training

Use `lightning.seed_everything()` to ensure reproducible results:

```python
from lightning import seed_everything

seed_everything(1)

protocol = registry.get_protocol(...)
vad = VoiceActivityDetection(protocol, ...)
model = SimpleSegmentationModel(task=vad)
trainer = Trainer(...)
trainer.fit(model)
```

This ensures:
- Same random initialization
- Same data loading order
- Same augmentation
- Reproducible results across runs

**Worker-Specific RNG**

Each data loading worker gets its own RNG based on worker ID and epoch:

```python
def create_rng_for_worker(model):
    """Create worker-specific random number generator"""
    worker_info = torch.utils.data.get_worker_info()
    if worker_info is None:
        seed = model.current_epoch
    else:
        seed = model.current_epoch + worker_info.id
    return random.Random(seed)
```

Sources: [tests/tasks/test_reproducibility.py:32-46](), [src/pyannote/audio/utils/random.py]()

## Validation Metrics

### Default Metrics

Each task provides default validation metrics:

**Segmentation Tasks**

- Binary classification: `BinaryAUROC`
- Multi-label classification: `MultilabelAUROC` (macro-averaged)
- Multi-class classification: `MulticlassAUROC` (macro-averaged)

**Speaker Diarization Task**

- `DiarizationErrorRate`: Overall DER
- `DiarizationPrecision`: Precision component
- `DiarizationRecall`: Recall component
- `SpeakerConfusionRate`: Confusion component
- `FalseAlarmRate`: False alarm component
- `MissedDetectionRate`: Missed detection component

**Embedding Tasks**

- `EqualErrorRate`: EER on validation pairs
- `BinaryAUROC`: ROC-AUC on validation pairs

Sources: [src/pyannote/audio/tasks/segmentation/mixins.py:51-66](), [src/pyannote/audio/tasks/segmentation/speaker_diarization.py:397-412](), [src/pyannote/audio/tasks/embedding/mixins.py:122-128]()

### Custom Metrics

You can provide custom metrics when creating a task:

```python
from torchmetrics import MetricCollection
from pyannote.audio.torchmetrics import DetectionErrorRate

# Single metric
vad = VoiceActivityDetection(
    protocol,
    metric=DetectionErrorRate()
)

# Multiple metrics
from torchmetrics import F1Score, Precision, Recall

vad = VoiceActivityDetection(
    protocol,
    metric=MetricCollection([
        F1Score(task="binary"),
        Precision(task="binary"),
        Recall(task="binary")
    ])
)
```

Sources: [src/pyannote/audio/core/task.py:260]()

## Fine-tuning and Transfer Learning

### Fine-tuning a Model

Fine-tuning on the same task type:

```python
# Initial training
vad = VoiceActivityDetection(protocol)
model = SimpleSegmentationModel(task=vad)
trainer = Trainer(max_epochs=10)
trainer.fit(model)

# Fine-tuning
new_vad = VoiceActivityDetection(new_protocol)
model.task = new_vad  # Replace task
trainer = Trainer(max_epochs=5)
trainer.fit(model)
```

### Transfer Learning

Transfer from one task to another:

```python
# Train on speaker diarization
diarization = SpeakerDiarization(protocol)
model = SimpleSegmentationModel(task=diarization)
trainer = Trainer(max_epochs=10)
trainer.fit(model)

# Transfer to voice activity detection
vad = VoiceActivityDetection(protocol)
model.task = vad  # Specifications will be updated
trainer = Trainer(max_epochs=5)
trainer.fit(model)
```

### Freezing Layers

Freeze specific layers during fine-tuning:

```python
# Fine-tune with frozen feature extractor
model.freeze_by_name("mfcc")
trainer.fit(model)
```

Sources: [tests/test_train.py:140-197]()

## Advanced Training Scenarios

### Balanced Sampling

For speaker diarization, balance training samples across metadata keys:

```python
diarization = SpeakerDiarization(
    protocol,
    duration=10.0,
    balance=["database", "subset"]  # Uniform sampling per database/subset
)
```

This ensures each combination of database and subset is equally represented in training batches.

Sources: [src/pyannote/audio/tasks/segmentation/speaker_diarization.py:119](), [src/pyannote/audio/tasks/segmentation/mixins.py:158-178]()

### Variable-Length Training

Train with variable chunk durations:

```python
task = SpeakerDiarization(
    protocol,
    duration=10.0,      # Maximum duration
    min_duration=5.0    # Minimum duration
)
```

Chunks are sampled uniformly between `min_duration` and `duration`.

Sources: [src/pyannote/audio/core/task.py:218]()

### Multiple GPUs

Train on multiple GPUs with PyTorch Lightning:

```python
trainer = Trainer(
    max_epochs=10,
    accelerator="gpu",
    devices=2,
    strategy="ddp"  # Distributed Data Parallel
)
```

Note: Multi-worker data loading may have platform-specific constraints.

Sources: [src/pyannote/audio/core/task.py:289-302]()

## Pipeline Optimization Overview

After training models, pipelines may require hyperparameter optimization for optimal performance. The `optimize` CLI command provides automated tuning:

```bash
pyannote-audio optimize \
    --pipeline pyannote/speaker-diarization-3.1 \
    --protocol Debug.SpeakerDiarization.Debug \
    --metric DiarizationErrorRate \
    --iterations 100
```

For complete details on pipeline optimization including parameter spaces, optimization strategies, and best practices, see [Pipeline Optimization](#8.2).

Sources: Based on architecture diagrams and common CLI patterns

## Benchmarking Overview

The `benchmark` CLI command evaluates pipeline performance on test sets:

```bash
pyannote-audio benchmark \
    --pipeline pyannote/speaker-diarization-3.1 \
    --protocol Debug.SpeakerDiarization.Debug \
    --subset test
```

For detailed information on benchmarking metrics, evaluation protocols, and performance analysis, see [Benchmarking and Evaluation](#8.3).

Sources: Based on architecture diagrams and common CLI patterns

## Testing Infrastructure

### Automated Testing

The codebase uses pytest for testing:

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_train.py

# Run with coverage
pytest --cov=pyannote.audio
```

**CI/CD Pipeline**

GitHub Actions runs tests on multiple Python versions:

```yaml
strategy:
  matrix:
    python-version:
      - "3.10"
      - "3.11"
      - "3.12"
```

Sources: [.github/workflows/test.yml:18-36](), [tests/test_train.py:1-281]()

### Notebook Testing

Jupyter notebooks are tested using papermill:

```python
import papermill as pm

notebooks = glob("**/notebook/**/*.ipynb")
for nb in notebooks:
    pm.execute_notebook(
        nb,
        "/dev/null",
        progress_bar=False,
        kernel_name="python"
    )
```

Sources: [tests/test_run_notebooks.py:6-16]()

## Best Practices Summary

**Data Management**
- Use `cache` parameter for large datasets
- Verify protocol has required scope information
- Use `FileFinder` preprocessor for audio paths

**Training Configuration**
- Start with default `duration=2.0` for segmentation tasks
- Adjust `batch_size` based on GPU memory
- Use `num_workers > 0` for faster data loading (except macOS with Python 3.8+)

**Reproducibility**
- Always call `seed_everything()` for reproducible experiments
- Document random seeds in experiment logs
- Use deterministic algorithms when possible

**Validation**
- Monitor default metrics during training
- Add custom metrics relevant to your use case
- Visualize validation samples to debug issues

**Model Development**
- Start with pretrained models when available
- Use transfer learning for related tasks
- Fine-tune carefully with frozen layers

Sources: [src/pyannote/audio/core/task.py:289-302](), [tests/tasks/test_reproducibility.py:32-63]()

---

