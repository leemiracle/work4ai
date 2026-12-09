<!-- source: DeepWiki mcp.deepwiki.com · repo qiuqiangkong/audioset_tagging_cnn · page 6 Inference System · fetched 2026-12-09 -->

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch/finetune_template.py](pytorch/finetune_template.py)
- [pytorch/inference.py](pytorch/inference.py)

</details>



This document covers the PANNs inference system, which enables audio pattern recognition using pre-trained models. The system provides two primary inference modes: audio tagging for overall clip classification and sound event detection for temporal localization of events within audio.

For information about training models, see [Training System](#5). For details about model architectures, see [Model Architectures](#4).

## System Overview

The inference system is built around the `pytorch/inference.py` module, which provides standalone inference capabilities using pre-trained PANNs models. The system supports both CPU and GPU inference with automatic device management and model parallelization.

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["Audio File"] --> B["librosa.load()"]
        B --> C["Waveform Tensor"]
        C --> D["move_data_to_device()"]
    end
    
    subgraph "Model Loading"
        E["Pre-trained Checkpoint"] --> F["Model Instantiation"]
        G["Model Type"] --> F
        F --> H["model.load_state_dict()"]
        H --> I["DataParallel Wrapper"]
    end
    
    subgraph "Inference Modes"
        J["audio_tagging()"] --> K["Clipwise Output"]
        L["sound_event_detection()"] --> M["Framewise Output"]
    end
    
    D --> J
    D --> L
    I --> J
    I --> L
    
    K --> N["Top-K Predictions"]
    M --> O["SED Visualization"]
    M --> P["Frame-wise Probabilities"]
```

**Sources:** [pytorch/inference.py:1-207]()

## Audio Tagging Inference

The `audio_tagging()` function performs clip-level audio classification, producing a single prediction vector representing the overall content of the audio file.

### Core Processing Pipeline

The audio tagging workflow follows these steps:

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant AT as "audio_tagging()"
    participant Model as "Pre-trained Model"
    participant Device as "GPU/CPU"
    
    CLI->>AT: "audio_path, model_type, checkpoint_path"
    AT->>Model: "Model instantiation with eval(model_type)"
    AT->>Model: "load_state_dict(checkpoint['model'])"
    AT->>Device: "model.to(device) + DataParallel"
    AT->>AT: "librosa.load(audio_path, sr=sample_rate)"
    AT->>Device: "move_data_to_device(waveform)"
    AT->>Model: "model(waveform, None)"
    Model->>AT: "batch_output_dict['clipwise_output']"
    AT->>CLI: "Top 10 predictions with confidence scores"
```

### Output Format

The function returns a `clipwise_output` array of shape `(classes_num,)` containing confidence scores for all 527 AudioSet classes. The top 10 predictions are printed with their corresponding class labels and confidence values.

**Sources:** [pytorch/inference.py:16-78]()

## Sound Event Detection Inference

The `sound_event_detection()` function performs temporal localization of sound events, producing frame-wise predictions that show when different sound classes occur throughout the audio.

### Temporal Analysis

```mermaid
flowchart LR
    subgraph "Input Audio"
        A["Waveform"] --> B["STFT Analysis"]
    end
    
    subgraph "Model Processing"
        C["Model Forward Pass"] --> D["framewise_output"]
        D --> E["(time_steps, classes_num)"]
    end
    
    subgraph "Visualization Generation"
        F["Log Spectrogram"] --> G["Top-K Selection"]
        E --> G
        G --> H["matplotlib Visualization"]
        H --> I["results/{filename}.png"]
    end
    
    B --> C
    B --> F
```

### Visualization Output

The system generates a two-panel visualization saved to `results/{filename}.png`:
- **Upper panel**: Log spectrogram showing frequency content over time
- **Lower panel**: Frame-wise detection probabilities for the top-k most active classes

The time axis is calibrated using `frames_per_second = sample_rate // hop_size` to provide accurate temporal resolution.

**Sources:** [pytorch/inference.py:81-166]()

## Transfer Learning Framework

The `finetune_template.py` module provides infrastructure for adapting pre-trained models to new classification tasks through the `Transfer_Cnn14` class.

### Transfer Learning Architecture

```mermaid
graph TD
    subgraph "Transfer_Cnn14 Architecture"
        A["Pre-trained Cnn14 Base"] --> B["Embedding Layer (2048)"]
        B --> C["fc_transfer Linear Layer"]
        C --> D["New Task Classes"]
        
        E["freeze_base Parameter"] --> F["Parameter Freezing Control"]
        F --> A
    end
    
    subgraph "Training Modes"
        G["Frozen Base"] --> H["Only train fc_transfer"]
        I["Unfrozen Base"] --> J["Fine-tune entire model"]
    end
    
    F --> G
    F --> I
```

### Model Adaptation Process

The transfer learning process involves several key components:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `base` | Pre-trained Cnn14 model | `Cnn14(sample_rate, window_size, hop_size, mel_bins, fmin, fmax, 527)` |
| `fc_transfer` | Task-specific classifier | `nn.Linear(2048, classes_num, bias=True)` |
| `freeze_base` | Parameter control | Conditionally sets `param.requires_grad = False` |
| `load_from_pretrain()` | Checkpoint loading | `self.base.load_state_dict(checkpoint['model'])` |

**Sources:** [pytorch/finetune_template.py:25-62]()

## Device Management and Parallelization

The inference system includes sophisticated device management for both CPU and GPU execution:

### Device Detection and Model Deployment

```mermaid
flowchart TD
    A["args.cuda flag"] --> B{"torch.cuda.is_available()"}
    B -->|True| C["device = torch.device('cuda')"]
    B -->|False| D["device = torch.device('cpu')"]
    
    C --> E["model.to(device)"]
    E --> F["torch.nn.DataParallel(model)"]
    F --> G["Multi-GPU Parallel Inference"]
    
    D --> H["CPU-only Inference"]
    
    I["torch.cuda.device_count()"] --> J["GPU count logging"]
```

The system automatically handles:
- **Device selection**: Based on CUDA availability and user preference
- **Model parallelization**: Automatic DataParallel wrapping for multi-GPU systems
- **Memory management**: Proper tensor device placement with `move_data_to_device()`

**Sources:** [pytorch/inference.py:30-51](), [pytorch/inference.py:95-120]()

## Command-Line Interface

The inference system provides a structured command-line interface with two main subcommands:

### Audio Tagging Command Structure

```bash
python inference.py audio_tagging \
    --model_type "Cnn14" \
    --checkpoint_path "path/to/model.pth" \
    --audio_path "path/to/audio.wav" \
    --cuda
```

### Sound Event Detection Command Structure

```bash
python inference.py sound_event_detection \
    --model_type "Cnn14" \
    --checkpoint_path "path/to/model.pth" \
    --audio_path "path/to/audio.wav" \
    --cuda
```

### Parameter Configuration

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `sample_rate` | 32000 | Audio sampling rate |
| `window_size` | 1024 | STFT window size |
| `hop_size` | 320 | STFT hop length |
| `mel_bins` | 64 | Mel-frequency bins |
| `fmin` | 50 | Minimum frequency |
| `fmax` | 14000 | Maximum frequency |

**Sources:** [pytorch/inference.py:169-204]()

## Model Output Dictionary Structure

Both inference modes return structured output dictionaries containing different prediction types:

### Common Output Components

```mermaid
graph LR
    subgraph "batch_output_dict Structure"
        A["clipwise_output"] --> B["(batch_size, classes_num)"]
        C["framewise_output"] --> D["(batch_size, time_steps, classes_num)"]
        E["embedding"] --> F["(batch_size, embedding_dim)"]
    end
    
    subgraph "Audio Tagging Uses"
        B --> G["Overall clip classification"]
        F --> H["Feature representation"]
    end
    
    subgraph "SED Uses"
        D --> I["Temporal event detection"]
        B --> J["Clip-level aggregation"]
    end
```

The system extracts predictions using:
- `batch_output_dict['clipwise_output'].data.cpu().numpy()[0]` for audio tagging
- `batch_output_dict['framewise_output'].data.cpu().numpy()[0]` for sound event detection
- Optional `batch_output_dict['embedding']` for feature extraction

**Sources:** [pytorch/inference.py:58-76](), [pytorch/inference.py:127-142]()

---

