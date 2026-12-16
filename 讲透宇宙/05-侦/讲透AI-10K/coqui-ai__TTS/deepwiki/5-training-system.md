<!-- source: DeepWiki mcp.deepwiki.com · repo coqui-ai/TTS · page 5 Training System · fetched 2026-11-19 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TTS/bin/compute_attention_masks.py](TTS/bin/compute_attention_masks.py)
- [TTS/bin/extract_tts_spectrograms.py](TTS/bin/extract_tts_spectrograms.py)
- [TTS/bin/train_tts.py](TTS/bin/train_tts.py)
- [notebooks/ExtractTTSpectrogram.ipynb](notebooks/ExtractTTSpectrogram.ipynb)
- [tests/data_tests/test_loader.py](tests/data_tests/test_loader.py)
- [tests/vocoder_tests/test_melgan_train.py](tests/vocoder_tests/test_melgan_train.py)

</details>



The Coqui TTS Training System provides a comprehensive framework for training various text-to-speech models. This document describes the architecture, components, and workflow of the training system. For specific guides on training different model types, see [Training TTS Models](#5.1), [Training Vocoders](#5.2), or [Speaker Encoder Training](#5.3).

## Architecture Overview

The training system is designed with modularity in mind, allowing for flexible configuration and support for multiple model architectures.

### Training System Architecture

```mermaid
flowchart TD
    subgraph "Training Flow"
        Config["Configuration Loading"] --> DataLoading["Data Loading"]
        DataLoading --> ModelSetup["Model Setup"]
        ModelSetup --> Training["Training Loop"]
        Training --> Evaluation["Evaluation"]
        Training --> Checkpointing["Model Checkpointing"]
    end

    subgraph "Components"
        ConfigFiles["Config Files (.json)"] --> Config
        Datasets["Dataset Files"] --> DataLoading
        TTSTokenizer["Text Tokenizer"] --> DataLoading
        AudioProcessor["Audio Processor"] --> DataLoading
        ModelClass["TTS Model Class"] --> ModelSetup
    end

    subgraph "CLI Interface"
        TrainTTS["train_tts.py"] --> Config
        TrainVocoder["train_vocoder.py"] --> Config
        TrainSpeakerEncoder["train_speaker_encoder.py"] --> Config
    end
```

Sources: [TTS/bin/train_tts.py:1-71](), [tests/data_tests/test_loader.py:1-23]()

### Core Classes and Components

```mermaid
classDiagram
    class TrainerArgs {
        +continue_path: str
        +restore_path: str
        +parse_args()
    }
    
    class TrainTTSArgs {
        +config_path: str
    }
    
    class Trainer {
        +model
        +config
        +train_samples
        +eval_samples
        +fit()
        +train_epoch()
        +eval_epoch()
        +save_checkpoint()
    }
    
    class TTSDataset {
        +outputs_per_step
        +tokenizer
        +ap
        +samples
        +collate_fn()
        +preprocess_samples()
    }
    
    class BaseTTS {
        +forward()
        +train_step()
        +eval_step()
        +load_checkpoint()
    }
    
    TrainTTSArgs --|> TrainerArgs
    Trainer --> BaseTTS: trains
    Trainer --> TTSDataset: uses
    TTSDataset --> AudioProcessor: uses
    TTSDataset --> TTSTokenizer: uses
```

Sources: [TTS/bin/train_tts.py:4-14](), [tests/data_tests/test_loader.py:57-95]()

## Configuration System

The training process begins with loading configuration files that define model architecture, dataset parameters, and training settings.

### Configuration Loading

The training system loads configurations from JSON files using the `load_config` function. Configurations can be:

1. Loaded from a specified path (`--config_path`)
2. Continued from a previous experiment (`--continue_path`)
3. Overridden with command-line arguments

```mermaid
flowchart TD
    Start["Start Training"] --> CheckConfig{"Config Source?"}
    CheckConfig -->|"--config_path"| LoadFile["Load from file"]
    CheckConfig -->|"--continue_path"| LoadPrev["Load from previous experiment"]
    CheckConfig -->|"CLI args only"| CreateNew["Create new config"]
    
    LoadFile --> ParseOverrides["Parse command-line overrides"]
    LoadPrev --> ParseOverrides
    CreateNew --> Register["Register model config"]
    
    ParseOverrides --> ConfigObj["Final Config Object"]
    Register --> ConfigObj
    
    ConfigObj --> SetupData["Load & setup data"]
    ConfigObj --> SetupModel["Setup model"]
```

Sources: [TTS/bin/train_tts.py:26-45]()

## Dataset Preparation

The training system uses the `TTSDataset` class to load, process, and batch data for training and evaluation.

### Data Loading Process

```mermaid
flowchart LR
    Config["Dataset Config"] --> LoadSamples["load_tts_samples()"]
    LoadSamples --> TrainSamples["Training Samples"]
    LoadSamples --> EvalSamples["Evaluation Samples"]
    
    TrainSamples --> Dataset["TTSDataset"]
    EvalSamples --> Dataset
    
    subgraph "TTSDataset Processing"
        TextProc["Text Processing"]
        AudioProc["Audio Processing"]
        Cache["Phoneme Cache"]
        Batch["Batch Creation"]
    end
    
    Dataset --> TextProc
    Dataset --> AudioProc
    TextProc --> Cache
    TextProc --> Batch
    AudioProc --> Batch
    
    Batch --> DataLoader["DataLoader"]
    DataLoader --> Training["Training Loop"]
```

Sources: [TTS/bin/train_tts.py:46-52](), [tests/data_tests/test_loader.py:62-94]()

Key dataset processing steps include:

1. **Sample Loading**: The `load_tts_samples` function loads data from the configured datasets and optionally splits them into training and evaluation sets
2. **Text Processing**: Tokenization of input text (characters or phonemes)
3. **Audio Processing**: Processing of audio files into mel spectrograms and other features
4. **Batch Creation**: Creating batches with appropriate padding and sequence masks

## Training Workflow

The training workflow coordinates the model setup, data loading, and training loop.

### Training Process

```mermaid
sequenceDiagram
    participant CLI as "CLI (train_tts.py)"
    participant Config as "Configuration"
    participant DataLoader as "Data Loading"
    participant Model as "Model Setup"
    participant Trainer as "Trainer"
    
    CLI->>Config: Load config
    Config-->>CLI: Config object
    
    CLI->>DataLoader: load_tts_samples()
    DataLoader-->>CLI: train_samples, eval_samples
    
    CLI->>Model: setup_model()
    Model-->>CLI: initialized model
    
    CLI->>Trainer: Initialize(model, config, samples)
    Trainer->>Trainer: fit()
    
    loop For each epoch
        Trainer->>Trainer: train_epoch()
        Trainer->>Trainer: eval_epoch()
        Trainer->>Trainer: save_checkpoint()
    end
    
    Trainer-->>CLI: Training complete
```

Sources: [TTS/bin/train_tts.py:54-67]()

## Training Command-Line Interface

The training system provides several command-line scripts for different training scenarios.

### Main Training Scripts

1. **`train_tts.py`**: Main script for training TTS models
   - Loads configuration and sets up the model
   - Prepares datasets and initializes the trainer
   - Starts the training process

2. **`extract_tts_spectrograms.py`**: Extracts mel spectrograms using teacher forcing
   - Used to generate mel spectrograms for vocoder training
   - Applies ground truth alignment for high-quality spectrogram extraction

3. **`compute_attention_masks.py`**: Extracts attention alignment maps from trained models
   - Useful for training duration predictors or other alignment-based components

Sources: [TTS/bin/train_tts.py:16-71](), [TTS/bin/extract_tts_spectrograms.py:1-287](), [TTS/bin/compute_attention_masks.py:1-166]()

### Training Script Usage

To train a TTS model:

```bash
python TTS/bin/train_tts.py --config_path path/to/config.json
```

To continue from a previous training run:

```bash
python TTS/bin/train_tts.py --continue_path path/to/previous/experiment
```

## Training Data Processing

The training system includes sophisticated data processing pipelines for both text and audio.

### Audio Processing Pipeline

```mermaid
flowchart TD
    WavFiles["WAV Files"] --> LoadAudio["Load Audio"]
    LoadAudio --> Normalization["Audio Normalization"]
    Normalization --> MelSpec["Mel-Spectrogram Extraction"]
    MelSpec --> LinearSpec["Linear Spectrogram (Optional)"]
    MelSpec --> Padding["Padding & Masking"]
    LinearSpec --> Padding
    Padding --> BatchCreation["Batch Creation"]
```

Sources: [tests/data_tests/test_loader.py:123-140](), [notebooks/ExtractTTSpectrogram.ipynb:90-128]()

### Text Processing Pipeline

```mermaid
flowchart TD
    TextInput["Text Input"] --> TextCleaning["Text Cleaning"]
    TextCleaning --> Tokenization["Tokenization"]
    Tokenization -->|"If phonemes enabled"| Phonemization["Phonemization"]
    Phonemization --> PhonemeCache["Phoneme Cache"]
    Tokenization -->|"Otherwise"| CharTokens["Character Tokens"]
    PhonemeCache --> TokenIDs["Token IDs"]
    CharTokens --> TokenIDs
    TokenIDs --> Padding["Padding & Masking"]
```

Sources: [tests/data_tests/test_loader.py:66-79]()

## Advanced Training Features

The training system includes several advanced features for specialized training scenarios.

### Teacher Forcing for Spectrogram Extraction

The system provides functionality to extract high-quality mel spectrograms from trained models using teacher forcing. This is particularly useful for training vocoders.

```mermaid
flowchart TD
    TrainedModel["Trained TTS Model"] --> LoadCheckpoint["Load Model Checkpoint"]
    LoadCheckpoint --> TeacherForcing["Teacher Forcing Inference"]
    
    Dataset["Dataset"] --> AudioProcessor["Audio Processor"]
    AudioProcessor --> ActualMel["Original Mel Specs"]
    
    TeacherForcing --> PredictedMel["TTS-Generated Mel Specs"]
    
    PredictedMel --> SaveMel["Save Mel Spectrograms"]
    ActualMel --> Comparison["Quality Verification"]
    PredictedMel --> Comparison
    
    SaveMel --> VocoderTraining["Vocoder Training"]
```

Sources: [TTS/bin/extract_tts_spectrograms.py:162-218](), [notebooks/ExtractTTSpectrogram.ipynb:150-224]()

### Attention Mask Computation

For models like Tacotron that use attention mechanisms, the system can extract attention alignments. These are useful for training alignment-based models like AlignTTS or models with duration predictors.

```mermaid
flowchart TD
    InputText["Input Text"] --> EncoderModel["Encoder"]
    EncoderModel --> AttentionMechanism["Attention Mechanism"]
    
    MelGT["Ground Truth Mel"] --> AttentionMechanism
    AttentionMechanism --> Alignments["Attention Alignments"]
    
    Alignments --> SaveAlignments["Save Alignment Masks"]
    SaveAlignments --> DurationTraining["Duration Predictor Training"]
```

Sources: [TTS/bin/compute_attention_masks.py:109-165]()

## Training Monitoring and Evaluation

The training system includes mechanisms for monitoring progress and evaluating model quality.

### Evaluation Process

During training, the system periodically evaluates the model on a held-out validation set. Key metrics include:

1. **Loss values**: Reconstruction loss for spectrograms
2. **Alignment quality**: For attention-based models
3. **Duration accuracy**: For duration-based models

The evaluation results are logged for visualization with tools like TensorBoard.

Sources: [TTS/bin/train_tts.py:57-65](), [notebooks/ExtractTTSpectrogram.ipynb:263-330]()

## Conclusion

The Coqui TTS Training System provides a comprehensive framework for training various types of text-to-speech models. Its modular design allows for flexibility in model architecture, dataset configuration, and training parameters. The system includes specialized tools for data preparation, model evaluation, and advanced training scenarios like teacher forcing and attention mask extraction.

---

