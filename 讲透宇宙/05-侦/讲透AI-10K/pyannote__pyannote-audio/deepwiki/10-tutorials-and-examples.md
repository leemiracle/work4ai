<!-- source: DeepWiki mcp.deepwiki.com · repo pyannote/pyannote-audio · page 10 Tutorials and Examples · fetched 2026-11-19 -->

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [notebook/sharing.ipynb](notebook/sharing.ipynb)
- [tests/test_run_notebooks.py](tests/test_run_notebooks.py)
- [tutorials/adapting_pretrained_pipeline.ipynb](tutorials/adapting_pretrained_pipeline.ipynb)
- [tutorials/add_your_own_model.ipynb](tutorials/add_your_own_model.ipynb)
- [tutorials/add_your_own_task.ipynb](tutorials/add_your_own_task.ipynb)
- [tutorials/applying_a_model.ipynb](tutorials/applying_a_model.ipynb)
- [tutorials/applying_a_pipeline.ipynb](tutorials/applying_a_pipeline.ipynb)
- [tutorials/assets/download-model.png](tutorials/assets/download-model.png)
- [tutorials/intro.ipynb](tutorials/intro.ipynb)
- [tutorials/overlapped_speech_detection.ipynb](tutorials/overlapped_speech_detection.ipynb)
- [tutorials/training_a_model.ipynb](tutorials/training_a_model.ipynb)
- [tutorials/voice_activity_detection.ipynb](tutorials/voice_activity_detection.ipynb)

</details>



This page provides an overview of the tutorials and examples available in the pyannote.audio library. These resources are designed to help you get started with the library and learn how to use its various components for speech processing tasks like voice activity detection, speaker diarization, and overlapped speech detection.

For information about core architecture and components, see [Core Architecture](#2). For information about pipelines specifically, see [Pipelines](#3).

## Overview of Available Tutorials

pyannote.audio provides a set of Jupyter notebooks and examples that cover different aspects of the library:

| Tutorial | Description |
|----------|-------------|
| Introduction | Basic usage with pretrained pipelines |
| Applying a model | How to use pretrained models on audio files |
| Applying a pipeline | Using complete pipelines for end-to-end tasks |
| Training a model | Training models from scratch |
| Voice activity detection | Building a voice activity detection pipeline |
| Overlapped speech detection | Fine-tuning for overlapped speech detection |
| Adapting pretrained pipeline | Adapting pipelines to specific data |
| Custom models | Creating your own neural network architectures |
| Custom tasks | Defining custom training tasks |
| Command-line usage | Using pyannote.audio-train for training |

Sources: [tutorials/intro.ipynb](), [tutorials/applying_a_model.ipynb](), [tutorials/applying_a_pipeline.ipynb](), [tutorials/training_a_model.ipynb](), [tutorials/voice_activity_detection.ipynb](), [tutorials/overlapped_speech_detection.ipynb](), [tutorials/adapting_pretrained_pipeline.ipynb](), [tutorials/add_your_own_model.ipynb](), [tutorials/add_your_own_task.ipynb](), [tutorials/training_with_cli.md]()

## Tutorial Progression Flow

Below is a recommended order for going through the tutorials, from basic to advanced usage:

```mermaid
flowchart TB
    subgraph "Getting Started"
        A["intro.ipynb\nBasic usage with pretrained pipelines"]
    end
    
    subgraph "Using Pretrained Components"
        B["applying_a_model.ipynb\nApplying pretrained models"]
        C["applying_a_pipeline.ipynb\nUsing complete pipelines"]
    end
    
    subgraph "Training Models"
        D["training_a_model.ipynb\nTraining from scratch"]
        E["voice_activity_detection.ipynb\nBuilding VAD pipeline"]
        F["overlapped_speech_detection.ipynb\nFine-tuning for OSD"]
        G["adapting_pretrained_pipeline.ipynb\nAdapting to your data"]
    end
    
    subgraph "Advanced Customization"
        H["add_your_own_model.ipynb\nCustom neural architectures"]
        I["add_your_own_task.ipynb\nCustom training tasks"]
        J["training_with_cli.md\nCommand-line training"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
    D --> F
    D --> G
    E --> H
    F --> H
    G --> H
    E --> I
    F --> I
    G --> I
    H --> J
    I --> J
```

Sources: [tutorials/intro.ipynb](), [tutorials/applying_a_model.ipynb](), [tutorials/applying_a_pipeline.ipynb](), [tutorials/training_a_model.ipynb](), [tutorials/voice_activity_detection.ipynb](), [tutorials/overlapped_speech_detection.ipynb](), [tutorials/adapting_pretrained_pipeline.ipynb](), [tutorials/add_your_own_model.ipynb](), [tutorials/add_your_own_task.ipynb](), [tutorials/training_with_cli.md]()

## Getting Started with Pretrained Pipelines

The introductory tutorial (`intro.ipynb`) shows how to use pyannote.audio pretrained pipelines for speaker diarization. This is the easiest way to get started with the library.

Key steps:
1. Install pyannote.audio
2. Download a pretrained pipeline from Hugging Face
3. Apply the pipeline to an audio file
4. Visualize the results

```python
from pyannote.audio import Pipeline
pipeline = Pipeline.from_pretrained("pyannote/speaker-diarization", use_auth_token=True)
diarization = pipeline("audio.wav")
```

Sources: [tutorials/intro.ipynb:46-48]()

## Using Pretrained Models and Pipelines

### Model vs. Pipeline

```mermaid
flowchart LR
    Audio["Audio File"] --> Model["Model\n(Neural Network)"]
    Model --> RawOutputs["Raw Outputs\n(frame-level scores)"]
    RawOutputs --> Pipeline["Pipeline\n(Post-processing)"]
    Pipeline --> FinalOutput["Final Output\n(segments with labels)"]
    
    subgraph "applying_a_model.ipynb"
        Model
        RawOutputs
    end
    
    subgraph "applying_a_pipeline.ipynb"
        Pipeline
        FinalOutput
    end
```

- **Model**: Applies a neural network to extract features or make predictions
- **Pipeline**: Includes a model plus post-processing to produce final results

Sources: [tutorials/applying_a_model.ipynb](), [tutorials/applying_a_pipeline.ipynb]()

### Key API Components for Inference

```mermaid
classDiagram
    class Model {
        +from_pretrained()
        +forward()
    }
    
    class Inference {
        +__init__(model)
        +__call__(file)
    }
    
    class Pipeline {
        +from_pretrained()
        +__call__(file)
    }
    
    Model <-- Inference : uses
    Pipeline --> Model : includes
```

Sources: [tests/inference_test.py:6-10](), [tests/inference_test.py:14-22]()

## Training and Fine-tuning Models

The training workflow in pyannote.audio consists of three main components:

1. **Task**: Defines the learning objective, data preprocessing, and evaluation metrics
2. **Model**: Neural network architecture to be trained
3. **Trainer**: PyTorch Lightning trainer to handle the training process

```mermaid
flowchart TD
    subgraph "Training Workflow"
        Protocol["Protocol\n(Dataset definition)"] --> Task["Task\n(Learning objective)"]
        Task --> Model["Model\n(Neural architecture)"]
        Model --> Trainer["Trainer\n(PyTorch Lightning)"]
        Trainer --> TrainedModel["Trained Model"]
    end
    
    subgraph "Task Examples"
        VoiceActivityDetection["VoiceActivityDetection"]
        SpeakerDiarization["SpeakerDiarization"]
        OverlappedSpeechDetection["OverlappedSpeechDetection"]
        SpeakerEmbedding["SpeakerEmbedding"]
    end
    
    subgraph "Model Examples"
        PyanNet["PyanNet"]
        CustomModel["MyCustomModel"]
    end
    
    Task --- VoiceActivityDetection
    Task --- SpeakerDiarization
    Task --- OverlappedSpeechDetection
    Task --- SpeakerEmbedding
    
    Model --- PyanNet
    Model --- CustomModel
```

Sources: [tutorials/training_a_model.ipynb:42-68](), [tutorials/voice_activity_detection.ipynb:64-106](), [tutorials/add_your_own_model.ipynb:28-91]()

### Example Training Code

```python
# 1. Define protocol (dataset)
from pyannote.database import registry, FileFinder
registry.load_database("AMI-diarization-setup/pyannote/database.yml")
ami = registry.get_protocol('AMI.SpeakerDiarization.mini', 
                   preprocessors={"audio": FileFinder()})

# 2. Define task
from pyannote.audio.tasks import VoiceActivityDetection
vad_task = VoiceActivityDetection(ami, duration=2.0, batch_size=128)

# 3. Define model
from pyannote.audio.models.segmentation import PyanNet
vad_model = PyanNet(task=vad_task, sincnet={'stride': 10})

# 4. Train model
import pytorch_lightning as pl
trainer = pl.Trainer(devices=1, max_epochs=1)
trainer.fit(vad_model)
```

Sources: [tutorials/training_a_model.ipynb:42-68]()

## Creating Custom Components

pyannote.audio is designed to be extensible, allowing you to create your own models and tasks.

### Custom Models

To create a custom model, subclass the `Model` class from pyannote.audio:

```python
from pyannote.audio import Model

class MyCustomModel(Model):
    """My custom model"""

    def __init__(
        self,
        sample_rate: int = 16000,
        num_channels: int = 1,
        task = None,
        param1: int = 32,
        param2: int = 16,
    ):
        super().__init__(sample_rate=sample_rate,
                         num_channels=num_channels,
                         task=task)
        
        # Mark param1 and param2 as hyper-parameters
        self.save_hyperparameters("param1", "param2")
        
        # Define layers
        self.feature_extractor = nn.Sequential(...)
        self.classifier = nn.Linear(...)
        
    def forward(self, waveforms):
        # Model forward pass
        features = self.feature_extractor(waveforms)
        return self.classifier(features)
```

Sources: [tutorials/add_your_own_model.ipynb:28-91]()

### Custom Tasks

For custom training tasks, subclass the `Task` class:

```python
from pyannote.audio.core.task import Task, Resolution

class SoundEventDetection(Task):
    """Sound event detection"""

    def __init__(
        self,
        protocol,
        duration: float = 5.0,
        batch_size: int = 32,
        # other parameters
    ):
        super().__init__(
            protocol,
            duration=duration,
            batch_size=batch_size,
            # other parameters
        )
        
    def setup(self, stage=None):
        super().setup(stage)
        self.specifications = Specifications(
            problem=Problem.MULTI_LABEL_CLASSIFICATION,
            resolution=Resolution.CHUNK,
            duration=self.duration,
            classes=self.prepared_data["classes"]
        )
    
    # Define training data loader
    def train__iter__(self):
        # Generate training samples
        pass
    
    # Define validation data loader
    def val__getitem__(self, sample_idx):
        # Return validation sample
        pass
```

Sources: [tutorials/add_your_own_task.ipynb:67-159]()

## Command-line Interface

pyannote.audio provides command-line tools for training and evaluation:

### Training with CLI

```bash
pyannote-audio-train \
    model=PyanNet \
    task=VoiceActivityDetection \
    +registry="AMI-diarization-setup/pyannote/database.yml" \
    protocol=AMI.SpeakerDiarization.only_words
```

### Evaluation with CLI

```bash
pyannote-audio-eval \
    model=path_to_model_checkpoint.ckpt \
    +registry="AMI-diarization-setup/pyannote/database.yml" \
    protocol="Debug.SpeakerDiarization.Debug" \
    subset=test
```

Sources: [tutorials/training_with_cli.md:19-25](), [tutorials/training_with_cli.md:45-51]()

## Data Flow in Training Process

The following diagram illustrates the data flow during model training:

```mermaid
flowchart TD
    Audio["Audio File"] --> Chunks["Audio Chunks\n(fixed duration)"]
    Annotation["Reference Annotation"] --> Labels["Target Labels"]
    
    Chunks --> Model["Neural Network Model"]
    Model --> Prediction["Model Prediction"]
    
    Labels --> LossFunction["Loss Function"]
    Prediction --> LossFunction
    
    LossFunction --> Backprop["Backpropagation"]
    Backprop --> UpdateWeights["Update Model Weights"]
    
    subgraph "Task"
        Chunks
        Labels
        LossFunction
    end
    
    subgraph "Model"
        Model
        Prediction
    end
    
    subgraph "Trainer"
        Backprop
        UpdateWeights
    end
```

Sources: [tutorials/add_your_own_task.ipynb:67-159](), [tests/test_train.py:73-79]()

## Reproducibility in Training

The tutorials demonstrate best practices for ensuring reproducible training results:

- Set random seeds for deterministic behavior
- Configure data loaders with fixed worker initialization
- Use consistent configurations for fair comparisons

```python
from lightning.pytorch import seed_everything

# Set seed for reproducibility
seed_everything(1)

# Train model
protocol, vad = setup_tasks(VoiceActivityDetection)
dl = create_dl(SimpleSegmentationModel, vad)
```

Sources: [tests/tasks/test_reproducibility.py:32-43]()

## Conclusion

The tutorials and examples in pyannote.audio provide a comprehensive guide to using the library for various speech processing tasks. From simple applications of pretrained components to advanced customization, these resources cover the entire workflow of developing speech analysis systems.

- Start with basic usage of pretrained pipelines
- Move to training your own models for specific tasks
- Explore customization options for models and tasks
- Use the command-line interface for larger experiments

Sources: [tutorials/intro.ipynb](), [tutorials/training_a_model.ipynb](), [tutorials/add_your_own_model.ipynb](), [tutorials/add_your_own_task.ipynb](), [tutorials/training_with_cli.md]()

---

