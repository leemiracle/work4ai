<!-- source: DeepWiki mcp.deepwiki.com · repo pyannote/pyannote-audio · page 3 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [src/pyannote/audio/__main__.py](src/pyannote/audio/__main__.py)
- [src/pyannote/audio/core/calibration.py](src/pyannote/audio/core/calibration.py)
- [src/pyannote/audio/core/model.py](src/pyannote/audio/core/model.py)
- [src/pyannote/audio/core/pipeline.py](src/pyannote/audio/core/pipeline.py)
- [src/pyannote/audio/core/plda.py](src/pyannote/audio/core/plda.py)
- [src/pyannote/audio/pipelines/clustering.py](src/pyannote/audio/pipelines/clustering.py)
- [src/pyannote/audio/pipelines/utils/__init__.py](src/pyannote/audio/pipelines/utils/__init__.py)
- [src/pyannote/audio/pipelines/utils/getter.py](src/pyannote/audio/pipelines/utils/getter.py)
- [src/pyannote/audio/utils/dependencies.py](src/pyannote/audio/utils/dependencies.py)
- [src/pyannote/audio/utils/hf_hub.py](src/pyannote/audio/utils/hf_hub.py)
- [src/pyannote/audio/utils/vbx.py](src/pyannote/audio/utils/vbx.py)

</details>



This page describes the high-level architecture of the pyannote.audio library, explaining the main components and their interactions. For more details about the model-task framework, see [Model-Task Framework](#2.1). For information about audio processing, see [Audio Processing Core](#2.2). For details on the inference system, see [Inference System](#2.3).

## Overview

pyannote.audio is a neural speaker diarization toolkit built around a modular architecture with several core components that work together to enable various audio processing tasks such as speaker diarization, voice activity detection, and speaker verification.

The core architecture consists of the following main components:

1. **Model**: Neural network architectures designed for audio processing tasks
2. **Task**: Data processing and training procedures specific to different audio analysis tasks
3. **Inference**: System for applying trained models to audio files
4. **Audio**: Audio input/output operations for handling various audio file formats
5. **Pipeline**: End-to-end workflows for specific applications

```mermaid
graph TD
    subgraph "Core Architecture"
        Model["Model<br>(Neural Networks)"]
        Task["Task<br>(Data Processing)"]
        Inference["Inference<br>(Model Application)"]
        Audio["Audio<br>(I/O Operations)"]
        Pipeline["Pipeline<br>(End-to-End Workflows)"]
    end

    Task --> Model
    Model --> Inference
    Audio --> |"Provides audio data"| Model
    Audio --> |"Provides audio data"| Inference
    Model --> Pipeline
    Inference --> Pipeline

    subgraph "Applications"
        SpeakerDiarization["SpeakerDiarization<br>(Who spoke when)"]
        VAD["VoiceActivityDetection<br>(Speech vs. Non-speech)"]
        OSD["OverlappedSpeechDetection<br>(Overlapping speech)"]
        SpeakerEmbedding["SpeakerEmbedding<br>(Speaker verification)"]
    end

    Pipeline --> SpeakerDiarization
    Pipeline --> VAD
    Pipeline --> OSD
    Pipeline --> SpeakerEmbedding
```

Sources: 
- [pyannote/audio/core/model.py:76-704]()
- [pyannote/audio/core/task.py:188-872]()
- [pyannote/audio/core/inference.py:47-645]()
- [pyannote/audio/core/io.py:94-471]()
- [pyannote/audio/core/pipeline.py:50-349]()

## Component Relationships and Interactions

The following diagram shows how the different components in the system interact at a code level:

```mermaid
classDiagram
    class Model {
        +forward()
        +build()
        +from_pretrained()
        +training_step()
        +validation_step()
    }
    
    class Task {
        +prepare_data()
        +setup()
        +train_dataloader()
        +validation_step()
    }
    
    class Inference {
        +__call__()
        +slide()
        +crop()
    }
    
    class Audio {
        +__call__()
        +crop()
        +get_duration()
    }
    
    class Pipeline {
        +apply()
        +from_pretrained()
        +to()
    }
    
    Task --* Model : task property
    Model --> Inference : inference uses
    Model --> Audio : audio property
    Pipeline --> Inference : uses
    Inference --> Audio : uses
    
    class SpeakerDiarizationPipeline {
        +apply()
        +get_segmentations()
        +get_embeddings()
    }
    
    class VoiceActivityDetection {
        +apply()
    }
    
    Pipeline <|-- SpeakerDiarizationPipeline
    Pipeline <|-- VoiceActivityDetection
```

Sources:
- [pyannote/audio/core/model.py:76-110]()
- [pyannote/audio/core/task.py:188-252]()
- [pyannote/audio/core/inference.py:47-196]()
- [pyannote/audio/core/io.py:94-138]()
- [pyannote/audio/core/pipeline.py:50-191]()
- [pyannote/audio/pipelines/speaker_diarization.py:58-646]()
- [pyannote/audio/pipelines/voice_activity_detection.py:81-232]()

## Core Components in Detail

### Model Class

The `Model` class is the foundation of the neural network architecture within pyannote.audio. It extends PyTorch Lightning's `LightningModule` and serves as a base for all models. It has the following key responsibilities:

- Managing model parameters and hyperparameters
- Interfacing with tasks for data processing
- Handling forward passes (inference)
- Managing model checkpoints and serialization

```mermaid
graph TD
    subgraph "Model"
        A["Model Constructor"] --> B["Build"]
        B --> C["Forward Pass"]
        A --> D["from_pretrained()"]
        D --> E["Load Model State"]
        E --> C
        F["Specifications"] --> G["Task-Dependent<br>Configuration"]
        G --> B
    end
```

Sources:
- [pyannote/audio/core/model.py:76-138]()
- [pyannote/audio/core/model.py:528-704]()

### Task Class

The `Task` class manages data processing, preparation, and training procedures. It has the following core responsibilities:

- Preparing training and validation data
- Generating training and validation samples
- Defining loss functions and metrics
- Providing data loaders for training and validation

Tasks are specialized for different audio processing applications, such as segmentation tasks for diarization or embedding tasks for speaker verification.

```mermaid
graph TD
    subgraph "Task"
        A["Task Constructor"] --> B["prepare_data()"]
        B --> C["setup()"]
        C --> D["Define Specifications"]
        C --> E["Train/Val Dataloaders"]
        E --> F["training_step()"]
        E --> G["validation_step()"]
    end
```

Sources:
- [pyannote/audio/core/task.py:188-252]()
- [pyannote/audio/core/task.py:602-640]()
- [pyannote/audio/core/task.py:672-828]()
- [pyannote/audio/tasks/segmentation/mixins.py:45-448]()

### Inference System

The `Inference` class applies trained models to audio files. Key features include:

- Model loading and application
- Support for sliding window inference or whole-file inference
- Processing of audio chunks and aggregation of results
- Handling different output formats from different models

```mermaid
graph TD
    subgraph "Inference"
        A["Inference Constructor"] --> B["Validate Model"]
        B --> C["Process Audio"]
        C --> |"Sliding Window"| D["slide()"]
        C --> |"Whole File"| E["__call__()"]
        D --> F["infer() Batches"]
        E --> F
        F --> G["Aggregate Results"]
    end
```

Sources:
- [pyannote/audio/core/inference.py:47-196]()
- [pyannote/audio/core/inference.py:232-393]()
- [pyannote/audio/core/inference.py:522-644]()

### Audio Processing

The `Audio` class handles all audio input/output operations:

- Loading audio from files or waveforms
- Resampling and channel conversion
- Cropping audio to specific segments
- Providing metadata about audio files

```mermaid
graph TD
    subgraph "Audio"
        A["Audio Constructor"] --> B["validate_file()"]
        B --> C["Load Audio"]
        C --> |"From File"| D["torchaudio.load()"]
        C --> |"From Waveform"| E["Use Existing Data"]
        D --> F["downmix_and_resample()"]
        E --> F
        G["crop()"] --> H["Extract Segment"]
        H --> F
    end
```

Sources:
- [pyannote/audio/core/io.py:94-138]()
- [pyannote/audio/core/io.py:218-252]()
- [pyannote/audio/core/io.py:299-337]()
- [pyannote/audio/core/io.py:338-470]()

### Pipeline Framework

The `Pipeline` class provides end-to-end workflows for specific applications. It combines models, inference, and processing steps into a cohesive workflow. Key responsibilities include:

- Loading pretrained models
- Applying models to audio files
- Post-processing model outputs
- Providing application-specific interfaces

The most notable pipeline in pyannote.audio is the `SpeakerDiarization` pipeline, which segments audio by speaker.

```mermaid
graph TB
    subgraph "Pipeline Framework"
        A["Pipeline Constructor"] --> B["from_pretrained()"]
        B --> C["Load Models"]
        B --> D["Configure Inference"]
        A --> E["apply()"]
        E --> F["Process Audio"]
        F --> G["Post-Process Results"]
    end

    subgraph "Specialized Pipelines"
        SD["SpeakerDiarization"]
        VAD["VoiceActivityDetection"]
        OSD["OverlappedSpeechDetection"]
    end

    A --> SD
    A --> VAD
    A --> OSD
```

Sources:
- [pyannote/audio/core/pipeline.py:50-191]()
- [pyannote/audio/core/pipeline.py:267-349]()
- [pyannote/audio/pipelines/speaker_diarization.py:58-197]()
- [pyannote/audio/pipelines/voice_activity_detection.py:81-161]()
- [pyannote/audio/pipelines/overlapped_speech_detection.py:84-187]()

## Data Flow in Speaker Diarization

The speaker diarization process in pyannote.audio follows a multi-stage pipeline:

```mermaid
flowchart LR
    A["Audio File"] --> B["Audio I/O"]
    B --> C["Segmentation Model"]
    C --> D["Speaker Embeddings"]
    D --> E["Clustering"]
    E --> F["Final Diarization"]
    
    subgraph "Preprocessing"
        B
    end
    
    subgraph "Neural Components"
        C
        D
    end
    
    subgraph "Post-Processing"
        E
        F
    end
```

This process involves:

1. **Audio Loading**: Loading and preprocessing the audio file
2. **Segmentation**: Applying a neural segmentation model to detect speech regions
3. **Embedding Extraction**: Computing speaker embeddings for detected speech regions
4. **Clustering**: Grouping embeddings to identify unique speakers
5. **Output Generation**: Creating the final diarization result as an Annotation object

Sources:
- [pyannote/audio/pipelines/speaker_diarization.py:173-250]()
- [pyannote/audio/pipelines/speaker_diarization.py:251-374]()
- [pyannote/audio/pipelines/speaker_diarization.py:427-646]()

## Training Workflow

The training workflow in pyannote.audio integrates the Model and Task classes with PyTorch Lightning:

```mermaid
sequenceDiagram
    participant User
    participant Task
    participant Model
    participant Trainer
    participant DataLoader
    
    User->>Task: Create task(protocol)
    User->>Model: Create model(task)
    User->>Trainer: trainer.fit(model)
    
    Trainer->>Task: train_dataloader()
    Task-->>Trainer: DataLoader
    
    loop For each epoch
        Trainer->>DataLoader: Get batch
        DataLoader-->>Trainer: batch
        Trainer->>Model: training_step(batch)
        Model->>Task: training_step(batch)
        Task-->>Model: loss
        Model-->>Trainer: loss
        
        Trainer->>Task: val_dataloader()
        Task-->>Trainer: val_DataLoader
        Trainer->>Model: validation_step(batch)
        Model->>Task: validation_step(batch)
        Task-->>Model: metrics
        Model-->>Trainer: metrics
    end
    
    Trainer->>Model: Save checkpoint
```

During training:
1. A Task instance is created with a protocol that defines the data
2. A Model is initialized with the Task
3. PyTorch Lightning's Trainer handles the training loop
4. The Task prepares data through train_dataloader and val_dataloader methods
5. The Model delegates training_step and validation_step to the Task
6. The Model is saved as a checkpoint after training

Sources:
- [pyannote/audio/core/model.py:192-207]()
- [pyannote/audio/core/model.py:333-352]()
- [pyannote/audio/core/task.py:672-699]()
- [pyannote/audio/core/task.py:788-828]()
- [pyannote/audio/tasks/segmentation/mixins.py:314-448]()

## Inference Workflow

The inference workflow in pyannote.audio applies trained models to audio files:

```mermaid
sequenceDiagram
    participant User
    participant Pipeline
    participant Inference
    participant Model
    participant Audio
    
    User->>Pipeline: pipeline(file)
    Pipeline->>Audio: Validate file
    Audio-->>Pipeline: Validated file
    
    Pipeline->>Inference: Apply model
    Inference->>Audio: Load audio
    Audio-->>Inference: Waveform
    
    alt Sliding Window
        Inference->>Inference: slide(waveform)
        loop For each batch
            Inference->>Model: forward(batch)
            Model-->>Inference: predictions
        end
        Inference->>Inference: aggregate()
    else Whole File
        Inference->>Model: forward(waveform)
        Model-->>Inference: predictions
    end
    
    Inference-->>Pipeline: Feature
    Pipeline->>Pipeline: Post-process
    Pipeline-->>User: Result
```

During inference:
1. A Pipeline instance is used to process an audio file
2. The Audio class validates and loads the audio file
3. The Inference class applies the model to the audio
4. For sliding window inference:
   - The audio is split into overlapping chunks
   - The model processes each chunk
   - Results are aggregated with overlap-add
5. For whole-file inference:
   - The entire file is processed at once
6. The Pipeline post-processes the results
7. The final result is returned to the user

Sources:
- [pyannote/audio/core/inference.py:232-393]()
- [pyannote/audio/core/inference.py:390-520]()
- [pyannote/audio/core/pipeline.py:267-326]()
- [pyannote/audio/pipelines/speaker_diarization.py:427-591]()

## Summary

The core architecture of pyannote.audio is designed around a modular framework where:

1. **Models** define neural network architectures
2. **Tasks** handle data processing and training procedures
3. **Inference** applies models to audio files
4. **Audio** manages audio I/O operations
5. **Pipelines** provide end-to-end workflows

This architecture allows for flexibility and extensibility, enabling the creation of various audio processing applications such as speaker diarization, voice activity detection, and speaker verification.

The system is built on top of PyTorch and PyTorch Lightning, leveraging their capabilities for efficient model training and inference.

Sources:
- [pyannote/audio/core/model.py:76-704]()
- [pyannote/audio/core/task.py:188-872]()
- [pyannote/audio/core/inference.py:47-645]()
- [pyannote/audio/core/io.py:94-471]()
- [pyannote/audio/core/pipeline.py:50-349]()

---

