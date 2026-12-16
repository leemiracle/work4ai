<!-- source: DeepWiki mcp.deepwiki.com · repo pyannote/pyannote-audio · page 5 Tasks · fetched 2026-11-19 -->

# Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [notebook/example.ipynb](notebook/example.ipynb)
- [notebook/inference.ipynb](notebook/inference.ipynb)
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
- [tests/test_train.py](tests/test_train.py)

</details>



This page documents the Task system in pyannote.audio, which defines how various audio processing problems are structured and solved. A task is the combination of a machine learning problem and a dataset protocol. Tasks handle data preparation, training sample generation, loss functions, and evaluation metrics.

For information about the Models that use these tasks, see [Models](#4).

## Core Task Components

The task system is built around the base `Task` class which extends PyTorch Lightning's `LightningDataModule`.

```mermaid
classDiagram
    class Task {
        +protocol: Protocol
        +specifications: Specifications
        +prepare_data()
        +setup()
        +train_dataloader()
        +val_dataloader()
        +training_step()
        +validation_step()
        +default_metric()
        +default_loss()
    }
    
    class Specifications {
        +problem: Problem
        +resolution: Resolution
        +duration: float
        +min_duration: float
        +warm_up: Tuple
        +classes: List
        +powerset_max_classes: int
        +permutation_invariant: bool
    }
    
    class Problem {
        <<enumeration>>
        BINARY_CLASSIFICATION
        MONO_LABEL_CLASSIFICATION
        MULTI_LABEL_CLASSIFICATION
        REPRESENTATION
        REGRESSION
    }
    
    class Resolution {
        <<enumeration>>
        FRAME
        CHUNK
    }
    
    Task --> Specifications: "defines"
    Specifications --> Problem: "uses"
    Specifications --> Resolution: "uses"
```

Sources: [pyannote/audio/core/task.py:56-873]()

### Problem Types

Tasks in pyannote.audio address different types of machine learning problems:

- **BINARY_CLASSIFICATION**: Binary decisions (e.g., speech vs. non-speech)
- **MONO_LABEL_CLASSIFICATION**: Single class selection from multiple options
- **MULTI_LABEL_CLASSIFICATION**: Multiple classes can be active simultaneously
- **REPRESENTATION**: Learning embeddings or representations
- **REGRESSION**: Predicting continuous values

### Resolution Types

Tasks can operate at two different temporal resolutions:

- **FRAME**: Model outputs predictions for each frame in a sequence
- **CHUNK**: Model outputs a single prediction for the entire audio chunk

### Specifications

Each task defines its specifications through the `Specifications` dataclass, which includes:

| Property | Description |
|----------|-------------|
| `problem` | Type of machine learning problem |
| `resolution` | Frame or chunk level |
| `duration` | Chunk duration in seconds |
| `min_duration` | Minimum chunk duration (for variable-length chunks) |
| `warm_up` | Duration at start/end of chunk used for model warm-up but ignored for loss computation |
| `classes` | List of class labels |
| `powerset_max_classes` | Maximum simultaneous classes for powerset classification |
| `permutation_invariant` | Whether classes are permutation-invariant (e.g., in diarization) |

Sources: [pyannote/audio/core/task.py:79-136]()

## Task Hierarchy

pyannote.audio implements a hierarchy of task types:

```mermaid
classDiagram
    class Task {
        +protocol: Protocol
        +specifications: Specifications
        +prepare_data()
        +setup()
    }
    
    class SegmentationTask {
        +prepare_chunk()
        +default_metric()
        +train__iter__helper()
    }
    
    class SupervisedRepresentationLearningTaskMixin {
        +num_classes_per_batch
        +num_chunks_per_class
        +train__iter__()
        +training_step()
    }
    
    class VoiceActivityDetection {
        +specifications
        +prepare_chunk()
    }
    
    class OverlappedSpeechDetection {
        +specifications
        +prepare_chunk()
    }
    
    class SpeakerDiarization {
        +specifications
        +prepare_chunk()
        +segmentation_loss()
    }
    
    class MultiLabelSegmentation {
        +specifications
        +prepare_chunk()
    }
    
    Task <|-- SegmentationTask
    Task <|-- SupervisedRepresentationLearningTaskMixin
    SegmentationTask <|-- VoiceActivityDetection
    SegmentationTask <|-- OverlappedSpeechDetection
    SegmentationTask <|-- SpeakerDiarization
    SegmentationTask <|-- MultiLabelSegmentation
```

Sources: 
- [pyannote/audio/tasks/segmentation/mixins.py:45-448]()
- [pyannote/audio/tasks/embedding/mixins.py:43-303]()

## Segmentation Tasks

Segmentation tasks involve classifying each frame of an audio chunk, producing a temporal sequence of predictions.

### Voice Activity Detection (VAD)

Voice activity detection is a binary segmentation task that detects speech regions in an audio recording. A frame is marked as "speech" if at least one speaker is active.

```python
self.specifications = Specifications(
    problem=Problem.BINARY_CLASSIFICATION,
    resolution=Resolution.FRAME,
    duration=self.duration,
    min_duration=self.min_duration,
    warm_up=self.warm_up,
    classes=["speech"],
)
```

Sources: [pyannote/audio/tasks/segmentation/voice_activity_detection.py:35-192]()

### Overlapped Speech Detection (OSD)

Overlapped speech detection is a binary segmentation task that detects regions where multiple speakers are talking simultaneously. It uses the same structure as VAD but with the "overlap" class.

```python
self.specifications = Specifications(
    problem=Problem.BINARY_CLASSIFICATION,
    resolution=Resolution.FRAME,
    duration=self.duration,
    min_duration=self.min_duration,
    warm_up=self.warm_up,
    classes=["overlap"],
)
```

Sources: [pyannote/audio/tasks/segmentation/overlapped_speech_detection.py:36-212]()

### Speaker Diarization

Speaker diarization determines "who spoke when" in an audio recording, handling overlapping speech. It supports both multi-label classification (each speaker is a binary decision) and powerset classification (combinations of speakers are treated as distinct classes).

```python
self.specifications = Specifications(
    problem=Problem.MULTI_LABEL_CLASSIFICATION,  # or MONO_LABEL_CLASSIFICATION with powerset
    resolution=Resolution.FRAME,
    duration=self.duration,
    min_duration=self.min_duration,
    warm_up=self.warm_up,
    classes=[f"speaker#{i+1}" for i in range(self.max_speakers_per_chunk)],
    powerset_max_classes=self.max_speakers_per_frame,
    permutation_invariant=True,
)
```

The diarization task handles the permutation-invariant nature of speaker labels (speaker identities can be swapped without changing the diarization result) and provides specialized loss functions for this problem.

Sources: [pyannote/audio/tasks/segmentation/speaker_diarization.py:61-907]()

### Multi-Label Segmentation

Multi-label segmentation is a generic task for detecting temporal intervals when specific audio classes are active. It supports applications like speaker tracking, gender classification, or audio event detection.

```python
self.specifications = Specifications(
    classes=self.prepared_data["classes-list"],
    problem=Problem.MULTI_LABEL_CLASSIFICATION,
    resolution=Resolution.FRAME,
    duration=self.duration,
    min_duration=self.min_duration,
    warm_up=self.warm_up,
)
```

Sources: [pyannote/audio/tasks/segmentation/multilabel.py:40-407]()

## Embedding Tasks

Embedding tasks involve learning representations for audio chunks. They typically use a `SupervisedRepresentationLearningTaskMixin` which specializes in creating batches with multiple examples per class.

```python
self.specifications = Specifications(
    problem=Problem.REPRESENTATION,
    resolution=Resolution.CHUNK,
    duration=self.duration,
    min_duration=self.min_duration,
    classes=sorted(self._train),
)
```

These tasks are structured differently from segmentation tasks as they typically:
1. Work at the chunk level rather than frame level
2. Use specialized loss functions like contrastive or triplet loss
3. Balance the number of examples per class during training

Sources: [pyannote/audio/tasks/embedding/mixins.py:43-303]()

## Task-Model Relationship

Tasks work closely with Models in pyannote.audio. The relationship flow is:

```mermaid
sequenceDiagram
    participant User
    participant Model
    participant Task
    participant Protocol
    
    User->>Model: Create model
    User->>Task: Create task(protocol)
    User->>Model: model.task = task
    Model->>Task: Access specifications
    Model->>Model: Build task-dependent layers
    
    User->>Model: Train model
    Model->>Task: train_dataloader()
    Task->>Protocol: Load audio and annotations
    Task->>Task: prepare_chunk()
    Task-->>Model: Training batches
    
    Model->>Task: training_step(batch)
    Task->>Task: Calculate loss
    Task-->>Model: Loss value
    
    Model->>Task: validation_step(batch)
    Task->>Task: Calculate metrics
    Task-->>Model: Validation metrics
```

Key interactions include:
1. A Task is assigned to a Model using `model.task = task`
2. The Model uses the Task's specifications to build task-dependent layers
3. The Task provides data loaders for training and validation
4. The Task defines loss functions and metrics for training and evaluation

Sources: 
- [pyannote/audio/core/model.py:76-704]()
- [pyannote/audio/core/task.py:188-873]()

## Task Data Processing

Tasks handle the flow of data from raw audio to model input/output:

1. **Protocol Loading**: Load audio files and annotations from a database protocol
2. **Data Preparation**: Process and cache metadata to disk for efficient reuse
3. **Chunk Preparation**: Extract audio chunks and corresponding annotations
4. **Batch Generation**: Create batches of input/output pairs for training
5. **Model Training**: Define loss functions and metrics for model training

The `prepare_data()` method processes the protocol data and caches it to disk, while `setup()` loads this cached data. For training, `train__iter__()` generates training samples, and for validation, `val__getitem__()` provides validation samples.

Sources: [pyannote/audio/core/task.py:308-607](), [pyannote/audio/core/task.py:624-640]()

## Creating Custom Tasks

To implement a custom task, you typically:

1. Subclass the appropriate base task (e.g., `SegmentationTask`)
2. Define the task specifications in the constructor
3. Implement the `prepare_chunk` method to create training/validation samples
4. Optionally override `training_step` and `validation_step` for custom training logic

The most important method to implement is `prepare_chunk`, which extracts an audio chunk and creates the corresponding target annotation:

```python
def prepare_chunk(self, file_id: int, start_time: float, duration: float):
    """
    Parameters
    ----------
    file_id : int
        File index in the prepared data
    start_time : float
        Start time of the chunk
    duration : float
        Duration of the chunk
        
    Returns
    -------
    sample : dict
        Dictionary with X (waveform), y (target), and meta (metadata)
    """
    # Implementation specific to your task
```

This method is called for both training and validation samples and is essential for telling the model what to predict for a given audio input.

---

