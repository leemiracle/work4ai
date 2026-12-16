<!-- source: DeepWiki mcp.deepwiki.com · repo SWivid/F5-TTS · page 4 Training System · fetched 2026-11-19 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/f5_tts/model/trainer.py](src/f5_tts/model/trainer.py)
- [src/f5_tts/train/finetune_cli.py](src/f5_tts/train/finetune_cli.py)
- [src/f5_tts/train/finetune_gradio.py](src/f5_tts/train/finetune_gradio.py)

</details>



The Training System in F5-TTS provides a complete pipeline for training and fine-tuning conditional flow matching-based text-to-speech models. The system supports both command-line and web-based interfaces for training, comprehensive data preparation tools, and robust training orchestration with distributed training capabilities.

For detailed information about specific components, see [Dataset Preparation](#4.1), [Training Pipeline](#4.2), [Fine-tuning Interface](#4.3), [Model Configuration](#4.4), and [Evaluation](#4.5).

## System Architecture

The F5-TTS training system consists of multiple interfaces and components that work together to provide a complete training pipeline.

### Training System Overview

```mermaid
flowchart TD
    subgraph "User Interfaces"
        FinetuneGradio["finetune_gradio.py<br/>Web Interface"]
        FinetuneCLI["finetune_cli.py<br/>Command Line"]
    end

    subgraph "Data Management"
        DataProject["Project Management<br/>create_data_project()"]
        Transcribe["Audio Transcription<br/>transcribe_all()"]
        VocabMgmt["Vocabulary Management<br/>vocab_check(), vocab_extend()"]
        PrepareData["Data Preparation<br/>create_metadata()"]
    end

    subgraph "Training Core"
        TrainerClass["Trainer Class<br/>model/trainer.py"]
        CFMModel["CFM Model<br/>Conditional Flow Matching"]
        Dataset["Dataset Loading<br/>load_dataset()"]
        Checkpoints["Checkpoint Management<br/>save_checkpoint(), load_checkpoint()"]
    end

    subgraph "Training Execution"
        StartTraining["start_training()<br/>Process Management"]
        Accelerator["Accelerate<br/>Multi-GPU Support"]
        EMA["EMA Model<br/>Exponential Moving Average"]
        Optimizer["AdamW/BitsAndBytes<br/>8-bit Optimizer"]
    end

    subgraph "Monitoring"
        WandB["Weights & Biases<br/>Experiment Tracking"]
        TensorBoard["TensorBoard<br/>Local Monitoring"]
        LogSamples["Sample Generation<br/>Training Progress"]
    end

    FinetuneGradio --> DataProject
    FinetuneGradio --> Transcribe
    FinetuneGradio --> VocabMgmt
    FinetuneGradio --> PrepareData
    FinetuneGradio --> StartTraining
    
    FinetuneCLI --> Dataset
    FinetuneCLI --> TrainerClass
    
    DataProject --> PrepareData
    Transcribe --> VocabMgmt
    VocabMgmt --> PrepareData
    PrepareData --> Dataset
    
    StartTraining --> TrainerClass
    Dataset --> TrainerClass
    TrainerClass --> CFMModel
    TrainerClass --> Checkpoints
    TrainerClass --> Accelerator
    TrainerClass --> EMA
    TrainerClass --> Optimizer
    
    TrainerClass --> WandB
    TrainerClass --> TensorBoard
    TrainerClass --> LogSamples
```

Sources: [src/f5_tts/train/finetune_gradio.py:1-1695](), [src/f5_tts/train/finetune_cli.py:1-214](), [src/f5_tts/model/trainer.py:1-440]()

## Data Preparation Pipeline

The training system provides a comprehensive data preparation pipeline that handles everything from raw audio files to training-ready datasets.

### Data Project Management

The training system organizes data into projects, each containing its own dataset, vocabulary, and configuration:

```mermaid
flowchart TD
    subgraph "Project Structure"
        ProjectDir["Project Directory<br/>data/{project_name}"]
        Dataset["dataset/<br/>Raw Audio Files"]
        Wavs["wavs/<br/>Processed Audio"]
        Metadata["metadata.csv<br/>Audio-Text Pairs"]
        RawArrow["raw.arrow<br/>Training Dataset"]
        VocabFile["vocab.txt<br/>Vocabulary"]
        DurationJSON["duration.json<br/>Audio Durations"]
    end

    subgraph "Data Processing Functions"
        CreateProject["create_data_project()"]
        TranscribeAll["transcribe_all()"]
        CreateMetadata["create_metadata()"]
        VocabCheck["vocab_check()"]
        VocabExtend["vocab_extend()"]
    end

    CreateProject --> ProjectDir
    ProjectDir --> Dataset
    Dataset --> TranscribeAll
    TranscribeAll --> Wavs
    TranscribeAll --> Metadata
    Metadata --> CreateMetadata
    CreateMetadata --> RawArrow
    CreateMetadata --> VocabFile
    CreateMetadata --> DurationJSON
    
    VocabCheck --> VocabExtend
    VocabExtend --> VocabFile
```

Sources: [src/f5_tts/train/finetune_gradio.py:611-617](), [src/f5_tts/train/finetune_gradio.py:619-687](), [src/f5_tts/train/finetune_gradio.py:728-835]()

### Audio Processing and Transcription

The system includes automatic transcription capabilities using the `Slicer` class for audio segmentation:

| Component | Function | Purpose |
|-----------|----------|---------|
| `Slicer` | Audio segmentation | Splits long audio files into shorter segments |
| `transcribe_all()` | Transcription | Converts audio to text using speech recognition |
| `get_audio_duration()` | Duration calculation | Calculates audio file durations |
| `convert_char_to_pinyin()` | Text processing | Converts Chinese characters to pinyin |

The `Slicer` class implements intelligent audio segmentation based on silence detection and RMS energy analysis, ensuring optimal segment lengths for training.

Sources: [src/f5_tts/train/finetune_gradio.py:181-294](), [src/f5_tts/train/finetune_gradio.py:175-178]()

### Vocabulary Management

The training system provides sophisticated vocabulary management for multilingual support:

```mermaid
flowchart TD
    subgraph "Vocabulary Operations"
        VocabCheck["vocab_check()<br/>Check Missing Symbols"]
        VocabExtend["vocab_extend()<br/>Extend Vocabulary"]
        VocabCount["vocab_count()<br/>Count Symbols"]
        ExpandEmbeddings["expand_model_embeddings()<br/>Expand Model Embeddings"]
    end

    subgraph "Model Integration"
        BaseVocab["Base Vocabulary<br/>Emilia_ZH_EN_pinyin"]
        CustomVocab["Custom Vocabulary<br/>Project-specific"]
        ModelExpansion["Model Expansion<br/>New Embedding Layers"]
    end

    VocabCheck --> VocabExtend
    VocabExtend --> CustomVocab
    VocabExtend --> ExpandEmbeddings
    ExpandEmbeddings --> ModelExpansion
    
    BaseVocab --> VocabCheck
    CustomVocab --> ModelExpansion
```

Sources: [src/f5_tts/train/finetune_gradio.py:1063-1107](), [src/f5_tts/train/finetune_gradio.py:1000-1061](), [src/f5_tts/train/finetune_gradio.py:956-994]()

## Training Configuration

The training system supports both command-line and web-based configuration management with persistent settings storage.

### Configuration Parameters

| Parameter Category | Key Parameters | Description |
|-------------------|----------------|-------------|
| Model | `exp_name`, `file_checkpoint_train`, `tokenizer_type` | Model architecture and checkpoint configuration |
| Optimization | `learning_rate`, `epochs`, `grad_accumulation_steps`, `max_grad_norm` | Training hyperparameters |
| Batch Processing | `batch_size_per_gpu`, `batch_size_type`, `max_samples` | Data loading configuration |
| Checkpointing | `save_per_updates`, `keep_last_n_checkpoints`, `last_per_updates` | Checkpoint management |
| Logging | `logger`, `log_samples`, `mixed_precision` | Monitoring and precision configuration |
| Optimization | `bnb_optimizer`, `finetune` | Advanced optimizer settings |

### Configuration Management

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        CLIArgs["Command Line Arguments<br/>finetune_cli.py"]
        GradioUI["Gradio Interface<br/>finetune_gradio.py"]
        SettingsFile["settings.json<br/>Persistent Storage"]
    end

    subgraph "Configuration Functions"
        SaveSettings["save_settings()<br/>Store Configuration"]
        LoadSettings["load_settings()<br/>Load Configuration"]
        CalculateTrain["calculate_train()<br/>Auto-calculate Parameters"]
    end

    subgraph "Model Configuration"
        ModelCfg["Model Config<br/>F5TTS_v1_Base, F5TTS_Base, E2TTS_Base"]
        VocabSize["Vocabulary Size<br/>get_tokenizer()"]
        MelSpecKwargs["Mel Spectrogram Settings<br/>n_fft, hop_length, n_mel_channels"]
    end

    CLIArgs --> ModelCfg
    GradioUI --> SaveSettings
    SaveSettings --> SettingsFile
    SettingsFile --> LoadSettings
    LoadSettings --> GradioUI
    
    GradioUI --> CalculateTrain
    CalculateTrain --> ModelCfg
    
    ModelCfg --> VocabSize
    ModelCfg --> MelSpecKwargs
```

Sources: [src/f5_tts/train/finetune_gradio.py:60-171](), [src/f5_tts/train/finetune_cli.py:23-75](), [src/f5_tts/train/finetune_gradio.py:842-928]()

### Model Architecture Configuration

The system supports three main model configurations:

| Model | Architecture | Key Parameters |
|-------|-------------|----------------|
| `F5TTS_v1_Base` | DiT | `dim=1024, depth=22, heads=16, conv_layers=4` |
| `F5TTS_Base` | DiT | `dim=1024, depth=22, heads=16, text_mask_padding=False` |
| `E2TTS_Base` | UNetT | `dim=1024, depth=24, heads=16, ff_mult=4` |

Sources: [src/f5_tts/train/finetune_cli.py:86-140]()

## Training Execution

The training system provides both programmatic and interactive training execution through the `Trainer` class and user interfaces.

### Training Process Flow

```mermaid
flowchart TD
    subgraph "Training Initiation"
        StartTraining["start_training()<br/>finetune_gradio.py"]
        BuildCommand["Build Training Command<br/>accelerate launch"]
        SubprocessRun["Subprocess Execution<br/>finetune_cli.py"]
    end

    subgraph "Core Training Loop"
        TrainerInit["Trainer.__init__()<br/>Initialize Training"]
        ModelSetup["Model Setup<br/>CFM + Transformer"]
        DatasetLoad["Dataset Loading<br/>load_dataset()"]
        TrainingLoop["trainer.train()<br/>Main Training Loop"]
    end

    subgraph "Training Components"
        Accelerator["Accelerator<br/>Multi-GPU Support"]
        Optimizer["Optimizer<br/>AdamW/BitsAndBytes"]
        Scheduler["LR Scheduler<br/>warmup + decay"]
        EMA["EMA Model<br/>ema_pytorch"]
    end

    subgraph "Monitoring & Checkpoints"
        Logger["Logger<br/>wandb/tensorboard"]
        SaveCheckpoint["save_checkpoint()<br/>Model Persistence"]
        LoadCheckpoint["load_checkpoint()<br/>Resume Training"]
        LogSamples["Sample Generation<br/>Progress Monitoring"]
    end

    StartTraining --> BuildCommand
    BuildCommand --> SubprocessRun
    SubprocessRun --> TrainerInit
    
    TrainerInit --> ModelSetup
    TrainerInit --> DatasetLoad
    TrainerInit --> Accelerator
    TrainerInit --> Optimizer
    TrainerInit --> Scheduler
    TrainerInit --> EMA
    
    ModelSetup --> TrainingLoop
    DatasetLoad --> TrainingLoop
    
    TrainingLoop --> Logger
    TrainingLoop --> SaveCheckpoint
    TrainingLoop --> LogSamples
    
    LoadCheckpoint --> TrainingLoop
```

Sources: [src/f5_tts/train/finetune_gradio.py:326-581](), [src/f5_tts/model/trainer.py:26-141](), [src/f5_tts/model/trainer.py:262-438]()

### Process Management

The Gradio interface provides sophisticated process management for training:

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `start_training()` | Launches training process | Subprocess management, streaming output |
| `stop_training()` | Terminates training | Process tree termination |
| `terminate_process_tree()` | Process cleanup | Cross-platform process management |

The system supports both streaming and non-streaming training modes, with real-time output parsing for progress monitoring.

Sources: [src/f5_tts/train/finetune_gradio.py:584-592](), [src/f5_tts/train/finetune_gradio.py:298-324]()

### Training Loop Implementation

The core training loop in the `Trainer` class handles:

```mermaid
flowchart TD
    subgraph "Training Loop Core"
        DataLoaderSetup["DataLoader Setup<br/>DynamicBatchSampler"]
        SchedulerSetup["Scheduler Setup<br/>LinearLR + SequentialLR"]
        CheckpointResume["Resume from Checkpoint<br/>load_checkpoint()"]
        EpochLoop["Epoch Loop<br/>for epoch in range(epochs)"]
    end

    subgraph "Batch Processing"
        BatchLoop["Batch Loop<br/>for batch in dataloader"]
        GradAccum["Gradient Accumulation<br/>accelerator.accumulate()"]
        ForwardPass["Forward Pass<br/>model(mel_spec, text, lens)"]
        BackwardPass["Backward Pass<br/>accelerator.backward()"]
        OptimizerStep["Optimizer & Scheduler Step"]
        EMAUpdate["EMA Update<br/>ema_model.update()"]
    end

    subgraph "Monitoring & Saving"
        LogMetrics["Log Metrics<br/>loss, learning_rate"]
        SaveRegular["Save Checkpoint<br/>every save_per_updates"]
        SaveLast["Save Last Checkpoint<br/>every last_per_updates"]
        GenerateSamples["Generate Samples<br/>if log_samples"]
    end

    DataLoaderSetup --> SchedulerSetup
    SchedulerSetup --> CheckpointResume
    CheckpointResume --> EpochLoop
    
    EpochLoop --> BatchLoop
    BatchLoop --> GradAccum
    GradAccum --> ForwardPass
    ForwardPass --> BackwardPass
    BackwardPass --> OptimizerStep
    OptimizerStep --> EMAUpdate
    
    EMAUpdate --> LogMetrics
    LogMetrics --> SaveRegular
    LogMetrics --> SaveLast
    LogMetrics --> GenerateSamples
    
    GenerateSamples --> BatchLoop
```

Sources: [src/f5_tts/model/trainer.py:262-438]()

### Checkpoint and State Management

The system provides comprehensive checkpoint management:

| Operation | Function | Purpose |
|-----------|----------|---------|
| Save Checkpoint | `save_checkpoint()` | Saves model, optimizer, EMA, and scheduler state |
| Load Checkpoint | `load_checkpoint()` | Resumes training from saved state |
| Prune Checkpoint | `prune_checkpoint()` | Extracts EMA model for inference |
| Checkpoint Rotation | Built-in logic | Maintains configurable number of checkpoints |

Sources: [src/f5_tts/model/trainer.py:147-260](), [src/f5_tts/train/finetune_gradio.py:931-953]()

## Advanced Training Features

### Automatic Parameter Calculation

The training system includes intelligent parameter calculation based on available hardware resources:

```mermaid
flowchart TD
    subgraph "Parameter Calculation"
        CalculateTrain["calculate_train()<br/>Auto-calculate Parameters"]
        GPUDetection["GPU Detection<br/>CUDA/XPU/MPS"]
        MemoryAnalysis["Memory Analysis<br/>Available GPU Memory"]
        BatchSizeCalc["Batch Size Calculation<br/>Based on Memory"]
    end

    subgraph "Calculated Parameters"
        BatchSize["batch_size_per_gpu<br/>Optimized for Hardware"]
        WarmupUpdates["num_warmup_updates<br/>5% of Dataset"]
        LearningRate["learning_rate<br/>Finetune vs Pretrain"]
        MaxEpochs["epochs<br/>Based on Max Updates"]
    end

    subgraph "Hardware Monitoring"
        GPUStats["get_gpu_stats()<br/>Memory Usage"]
        CPUStats["get_cpu_stats()<br/>CPU and Memory"]
        CombinedStats["get_combined_stats()<br/>System Overview"]
    end

    CalculateTrain --> GPUDetection
    GPUDetection --> MemoryAnalysis
    MemoryAnalysis --> BatchSizeCalc
    
    BatchSizeCalc --> BatchSize
    CalculateTrain --> WarmupUpdates
    CalculateTrain --> LearningRate
    CalculateTrain --> MaxEpochs
    
    GPUStats --> CombinedStats
    CPUStats --> CombinedStats
```

Sources: [src/f5_tts/train/finetune_gradio.py:842-928](), [src/f5_tts/train/finetune_gradio.py:1268-1346]()

### Optimizer Support

The training system supports multiple optimizer configurations:

| Optimizer | Implementation | Use Case |
|-----------|---------------|----------|
| AdamW | PyTorch AdamW | Standard training |
| 8-bit AdamW | BitsAndBytes | Memory-efficient training |
| Mixed Precision | Accelerate | FP16/BF16 training |

Sources: [src/f5_tts/model/trainer.py:135-141]()

### Multi-GPU and Distributed Training

The system uses the Accelerate library for seamless multi-GPU support:

- Automatic device placement and synchronization
- Gradient accumulation across devices
- Dynamic batch distribution
- Distributed data parallelism with minimal code changes

Sources: [src/f5_tts/model/trainer.py:62-67](), [src/f5_tts/model/trainer.py:312-326]()

### Sample Generation and Monitoring

During training, the system can generate audio samples to monitor progress:

- Uses the current EMA model for inference
- Generates samples at configurable intervals
- Supports both reference and generated audio logging
- Integrates with vocoder for audio generation

Sources: [src/f5_tts/model/trainer.py:405-435]()

## Integration With Other Systems

The training system integrates with other components of F5-TTS:

```mermaid
flowchart TD
    subgraph "Training System"
        Trainer["Trainer Class"]
        Dataset["Dataset Classes"]
        CFM["CFM Model"]
    end
    
    subgraph "Core Model System"
        ModelArch["Model Architecture<br>(Transformer)"]
        MelSpec["Mel Spectrogram Module"]
        Tokenizer["Text Tokenizer"]
    end
    
    subgraph "Inference System"
        InferAPI["F5TTS Inference API"]
        Checkpoints["Model Checkpoints"]
    end
    
    subgraph "Fine-tuning System"
        FinetuneUI["Fine-tuning UI"]
        FinetuneDS["Fine-tuning Datasets"]
    end
    
    CFM --> ModelArch
    Dataset --> MelSpec
    Trainer --> Checkpoints
    CFM --> Tokenizer
    
    Checkpoints --> InferAPI
    Checkpoints --> FinetuneUI
    FinetuneDS --> Dataset
```

Sources: [src/f5_tts/model/trainer.py:25-40](), [src/f5_tts/train/train.py:15-40]()

---

