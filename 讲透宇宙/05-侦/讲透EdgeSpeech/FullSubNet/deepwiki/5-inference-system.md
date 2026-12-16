<!-- source: DeepWiki mcp.deepwiki.com · repo Audio-WestlakeU/FullSubNet · page 5 Inference System · fetched 2026-11-25 -->

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audio_zen/constant.py](audio_zen/constant.py)
- [audio_zen/dataset/base_dataset.py](audio_zen/dataset/base_dataset.py)
- [audio_zen/inferencer/base_inferencer.py](audio_zen/inferencer/base_inferencer.py)
- [audio_zen/loss.py](audio_zen/loss.py)
- [recipes/dns_interspeech_2020/dataset_inference.py](recipes/dns_interspeech_2020/dataset_inference.py)

</details>



## Purpose and Scope

The Inference System enables deployment of trained FullSubNet models for speech enhancement on new audio data. This system handles model loading, audio file processing, spectrogram-based enhancement, and output saving. It supports multiple inference strategies through dynamic method dispatch and provides a unified interface for all model variants.

For training models, see [Training System](#4). For evaluating enhanced outputs, see [Evaluation and Metrics](#7). For detailed inference configuration, see [Inference Configuration](#5.1).

## Architecture Overview

The inference system is centered around the `BaseInferencer` class, which orchestrates the complete enhancement pipeline from raw audio files to enhanced outputs.

### Core Components

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| **Inferencer** | `BaseInferencer` | Main orchestrator for model loading, data processing, and output saving |
| **Inference Dataset** | `Dataset` (recipe-specific) | Loads noisy audio files for batch processing |
| **Model Loader** | `BaseInferencer._load_model()` | Loads trained checkpoints and initializes model weights |
| **STFT/ISTFT** | `torch_stft`, `torch_istft`, `librosa_stft`, `librosa_istft` | Time-frequency transformations |
| **Configuration** | `inference.toml` | Specifies model, dataset, acoustics, and inference parameters |

**Sources:** [audio_zen/inferencer/base_inferencer.py:17-70]()

### System Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        InferTOML["inference.toml<br/>Configuration File"]
        MetaSection["[meta]<br/>save_dir, device"]
        AcousticSection["[acoustics]<br/>n_fft, hop_length, sr"]
        ModelSection["[model]<br/>path, args"]
        DatasetSection["[dataset]<br/>path, dataset_dir_list"]
        InferencerSection["[inferencer]<br/>type, args"]
    end
    
    subgraph "BaseInferencer Class"
        Init["__init__()<br/>Initialization"]
        LoadModel["_load_model()<br/>Checkpoint Loading"]
        LoadDataloader["_load_dataloader()<br/>Dataset Setup"]
        CallMethod["__call__()<br/>Main Execution Loop"]
        InferenceMethod["Dynamic Inference Method<br/>getattr(self, inference_type)"]
    end
    
    subgraph "Dataset Layer"
        InferenceDataset["Dataset<br/>recipes/.../dataset_inference.py"]
        FindFiles["librosa.util.find_files()<br/>Discover WAV Files"]
        LoadAudio["librosa.load()<br/>Load Audio Arrays"]
        DataLoader["DataLoader<br/>batch_size=1"]
    end
    
    subgraph "Audio Processing"
        TorchSTFT["torch_stft<br/>partial(stft, ...)"]
        TorchISTFT["torch_istft<br/>partial(istft, ...)"]
        LibrosaSTFT["librosa_stft<br/>partial(librosa.stft, ...)"]
        LibrosaISTFT["librosa_istft<br/>partial(librosa.istft, ...)"]
    end
    
    subgraph "Model Layer"
        ModelInstance["Model Instance<br/>e.g., FullSubNet"]
        Checkpoint["Checkpoint File<br/>best_model.tar"]
        ModelStateDict["model_state_dict<br/>Remove 'module.' prefix"]
        EvalMode["model.eval()<br/>model.to(device)"]
    end
    
    subgraph "Output Layer"
        EnhancedDir["enhanced_0XXX/<br/>Enhanced WAV Files"]
        NoisyDir["noisy/<br/>Original Noisy Files"]
        SaveWAV["soundfile.write()<br/>Save to Disk"]
    end
    
    InferTOML --> MetaSection
    InferTOML --> AcousticSection
    InferTOML --> ModelSection
    InferTOML --> DatasetSection
    InferTOML --> InferencerSection
    
    MetaSection --> Init
    AcousticSection --> Init
    ModelSection --> LoadModel
    DatasetSection --> LoadDataloader
    InferencerSection --> CallMethod
    
    Init --> LoadModel
    Init --> LoadDataloader
    Init --> TorchSTFT
    Init --> TorchISTFT
    Init --> LibrosaSTFT
    Init --> LibrosaISTFT
    
    LoadModel --> Checkpoint
    Checkpoint --> ModelStateDict
    ModelStateDict --> ModelInstance
    ModelInstance --> EvalMode
    
    LoadDataloader --> InferenceDataset
    InferenceDataset --> FindFiles
    FindFiles --> LoadAudio
    LoadAudio --> DataLoader
    
    CallMethod --> DataLoader
    CallMethod --> InferenceMethod
    InferenceMethod --> TorchSTFT
    InferenceMethod --> ModelInstance
    InferenceMethod --> TorchISTFT
    InferenceMethod --> SaveWAV
    
    SaveWAV --> EnhancedDir
    SaveWAV --> NoisyDir
```

**Diagram: BaseInferencer System Architecture**

This diagram shows how `BaseInferencer` integrates configuration, model loading, data processing, and output handling. The configuration layer uses TOML sections to parameterize all components. The `__init__()` method orchestrates initialization of models, datasets, and STFT functions. The `__call__()` method implements the main execution loop with dynamic dispatch to inference methods.

**Sources:** [audio_zen/inferencer/base_inferencer.py:17-196]()

## Key Classes and Methods

### BaseInferencer

The `BaseInferencer` class provides the foundational inference infrastructure:

```python
class BaseInferencer:
    def __init__(self, config, checkpoint_path, output_dir)
    def _load_model(model_config, checkpoint_path, device)
    def _load_dataloader(dataset_config)
    def __call__(self)
    def _unfold(input, pad_mode, n_neighbor)
    def _unfold_along_time(input, context_size)
```

**Responsibilities:**
- Load trained model checkpoints and remove DDP prefixes
- Initialize inference dataset and create DataLoader
- Configure STFT/ISTFT with both PyTorch and librosa backends
- Execute inference loop with progress tracking
- Save enhanced audio with proper amplitude scaling
- Support multiple inference strategies through dynamic dispatch

**Sources:** [audio_zen/inferencer/base_inferencer.py:17-161]()

### Inference Dataset

The inference dataset (`Dataset` in recipe-specific modules) handles audio file discovery and loading:

| Method | Purpose |
|--------|---------|
| `__init__(dataset_dir_list, sr)` | Initialize with directories containing noisy audio |
| `__len__()` | Return total number of files |
| `__getitem__(item)` | Load audio file and return (audio_array, filename) |

The dataset uses `librosa.util.find_files()` to recursively discover WAV files and loads them with the specified sample rate.

**Sources:** [recipes/dns_interspeech_2020/dataset_inference.py:10-43]()

## Inference Workflow

```mermaid
graph LR
    subgraph "Initialization Phase"
        LoadConfig["Load inference.toml"]
        InitDevice["prepare_device()<br/>Select GPU/CPU"]
        InitModel["_load_model()<br/>Load checkpoint"]
        InitDataset["_load_dataloader()<br/>Setup dataset"]
        InitSTFT["Create STFT/ISTFT<br/>partial functions"]
        CreateDirs["prepare_empty_dir()<br/>enhanced_dir, noisy_dir"]
    end
    
    subgraph "Processing Phase"
        Loop["for noisy, name in dataloader"]
        GetMethod["getattr(self, inference_type)"]
        ToDevice["noisy.to(device)"]
        Inference["inference_method(noisy, args)"]
        CheckRange["Verify abs(enhanced) <= 1"]
        ScaleAmp["Scale to int16<br/>0.8 * max_amplitude"]
    end
    
    subgraph "Output Phase"
        SaveEnhanced["sf.write(enhanced_dir/<br/>name.wav)"]
        SaveNoisy["sf.write(noisy_dir/<br/>name.wav)"]
    end
    
    LoadConfig --> InitDevice
    InitDevice --> InitModel
    InitDevice --> InitDataset
    InitDevice --> InitSTFT
    InitDevice --> CreateDirs
    
    CreateDirs --> Loop
    InitModel --> Loop
    InitDataset --> Loop
    
    Loop --> GetMethod
    Loop --> ToDevice
    GetMethod --> Inference
    ToDevice --> Inference
    Inference --> CheckRange
    CheckRange --> ScaleAmp
    ScaleAmp --> SaveEnhanced
    ScaleAmp --> SaveNoisy
    
    SaveEnhanced --> Loop
    SaveNoisy --> Loop
```

**Diagram: Inference Execution Flow**

The workflow proceeds in three phases. **Initialization Phase** loads all configuration, prepares the device, loads the model checkpoint, sets up the dataset, creates STFT/ISTFT functions, and prepares output directories. **Processing Phase** iterates through the dataset, dynamically dispatches to the appropriate inference method, runs model forward pass, and validates output ranges. **Output Phase** scales the enhanced audio to 16-bit integer format and saves both enhanced and noisy audio to separate directories.

**Sources:** [audio_zen/inferencer/base_inferencer.py:18-196]()

## Dynamic Inference Dispatch

The `BaseInferencer` uses Python's `getattr()` to dynamically dispatch to different inference methods based on configuration:

```python
inference_type = self.inference_config["type"]
inference_args = self.inference_config["args"]
enhanced = getattr(self, inference_type)(noisy.to(self.device), inference_args)
```

This architecture allows recipe-specific inferencer implementations to define custom inference methods (e.g., `full_band_crm_mask`, `subband_crm_mask`) without modifying the base class. The method name is specified in the `[inferencer]` section of the configuration file.

**Sources:** [audio_zen/inferencer/base_inferencer.py:165-176]()

## STFT/ISTFT Configuration

The inferencer supports dual STFT implementations:

| Implementation | Use Case | Configuration |
|----------------|----------|---------------|
| **torch_stft/torch_istft** | GPU-accelerated, batch processing | `partial(stft/istft, n_fft, hop_length, win_length)` |
| **librosa_stft/librosa_istft** | CPU processing, reference implementation | `partial(librosa.stft/istft, n_fft, hop_length, win_length)` |

All STFT parameters (`n_fft`, `hop_length`, `win_length`, `sr`) are read from the `[acoustics]` section of the configuration and must match the training configuration.

**Sources:** [audio_zen/inferencer/base_inferencer.py:36-61]()

## Output Management

The inferencer creates two output directories:

1. **enhanced_XXXX/**: Contains enhanced audio files where XXXX is the zero-padded epoch number
2. **noisy/**: Contains original noisy files for reference and metric calculation

Audio files are saved with:
- **Format**: WAV (via soundfile library)
- **Bit depth**: 16-bit integer
- **Amplitude scaling**: 0.8 × maximum amplitude to prevent clipping
- **Sample rate**: Matches configuration (`sr` in acoustics section)

**Sources:** [audio_zen/inferencer/base_inferencer.py:29-33](), [audio_zen/inferencer/base_inferencer.py:178-195]()

## Model Loading

The `_load_model()` method handles checkpoint loading with the following steps:

1. **Load checkpoint**: `torch.load(checkpoint_path, map_location="cpu")`
2. **Extract state dict**: Get `model_checkpoint["model"]` dictionary
3. **Remove DDP prefix**: Strip `"module."` prefix added by DistributedDataParallel during training
4. **Load weights**: `model.load_state_dict(model_static_dict)`
5. **Set evaluation mode**: `model.eval()` to disable dropout/batch norm updates
6. **Move to device**: `model.to(device)` for GPU/CPU execution

This process ensures compatibility with models trained using distributed training.

**Sources:** [audio_zen/inferencer/base_inferencer.py:144-161]()

## Utility Methods

The `BaseInferencer` provides utility methods for advanced inference strategies:

### _unfold()

Divides spectrograms into overlapped sub-bands along the frequency axis:

- **Input**: `[B, C, F, T]` spectrogram
- **Output**: `[B, N, C, F_sub, T]` where N is number of sub-bands
- **Parameters**: `pad_mode`, `n_neighbor` (controls overlap)

### _unfold_along_time()

Splits spectrograms into overlapped chunks along the time axis:

- **Input**: `[B, C, F, T]` spectrogram  
- **Output**: `[B, N, C, F, T_chunk]` where N is number of chunks
- **Parameters**: `context_size` (controls temporal context)

These methods support streaming inference and sub-band processing strategies in recipe-specific implementations.

**Sources:** [audio_zen/inferencer/base_inferencer.py:83-142]()

## Integration with Training System

The inference system is designed to seamlessly integrate with trained models:

- **Checkpoint format**: Expects `.tar` files containing `model` state dict and `epoch` number
- **Model initialization**: Uses `initialize_module()` to instantiate models from configuration paths
- **Configuration reuse**: Acoustic parameters must match training configuration for correct reconstruction
- **Output structure**: Enhanced audio directory naming includes epoch number for versioning

**Sources:** [audio_zen/inferencer/base_inferencer.py:144-161]()

## Next Steps

For detailed information on specific aspects of the inference system:

- **Configuration**: See [Inference Configuration](#5.1) for TOML structure and parameter descriptions
- **BaseInferencer Details**: See [BaseInferencer Architecture](#5.2) for class implementation and extension points
- **Inference Pipeline**: See [Inference Pipeline](#5.3) for step-by-step processing workflow
- **Pre-trained Models**: See [Working with Pre-trained Models](#5.4) for downloading and using released checkpoints

---

