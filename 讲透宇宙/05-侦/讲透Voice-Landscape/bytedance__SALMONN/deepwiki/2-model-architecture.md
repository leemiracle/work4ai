<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/SALMONN · page 2 Model Architecture · fetched 2026-12-09 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataset.py](dataset.py)
- [models/salmonn.py](models/salmonn.py)
- [utils.py](utils.py)

</details>



This document describes the internal architecture of the SALMONN (Speech Audio Language Music Open Neural Network) model, including its components, data flow, and processing pipeline. For information about the Video SALMONN extension, see [Video SALMONN Extension](#2.1).

## Overview

SALMONN is a multimodal neural network designed to understand audio signals (speech, music, and other sounds) and generate textual responses using large language models. It bridges the gap between audio understanding and text generation by using a series of encoders, alignment modules, and a language model.

```mermaid
graph TD
    subgraph "High-Level Architecture"
        A["Audio Input"] --> B["Audio Encoders"]
        B --> C["Modality Alignment"]
        C --> D["Language Model"]
        E["Text Prompt"] --> D
        D --> F["Generated Response"]
    end
```

Sources: [models/salmonn.py:33-507]()

## Core Components

The SALMONN architecture consists of three main components:

1. **Audio Encoders**: Extract features from audio inputs
2. **Modality Alignment**: Align audio features with language model input space 
3. **Language Model**: Generate text based on aligned audio features and prompts

```mermaid
graph TD
    subgraph "Audio Encoders"
        A1["Whisper Encoder"] 
        A2["BEATs Encoder (Optional)"]
    end
    
    subgraph "Modality Alignment"
        B1["Q-Former"]
        B2["LLaMA Projection"]
    end
    
    subgraph "Language Model"
        C1["LLaMA/Vicuna"]
    end
    
    A1 --> B1
    A2 --> B1
    B1 --> B2
    B2 --> C1
    D["Text Prompt"] --> C1
    C1 --> E["Generated Text"]
```

Sources: [models/salmonn.py:64-142](), [models/salmonn.py:145-165](), [models/salmonn.py:167-201]()

### Audio Encoders

SALMONN leverages two pre-trained models for audio encoding:

1. **Whisper Encoder**
   - Primary encoder for processing audio spectrograms
   - Converts audio waveforms into high-dimensional feature representations
   - Extracted from WhisperModel using `WhisperModel.from_pretrained(whisper_path).encoder`
   - Can be frozen during training to preserve pre-trained knowledge

2. **BEATs Encoder (Optional)**
   - Provides additional audio features for better understanding
   - Processes raw audio waveforms directly
   - Complements Whisper's spectrogram-based features
   - Initialized from BEATs checkpoint with `self.beats = BEATs(beats_cfg)`

Feature extractors normalize the audio signals before encoding:
- Stereo audio is converted to mono
- Audio is padded to at least 1 second
- Audio is truncated to a maximum of 30 seconds
- Spectrograms are generated using the WhisperFeatureExtractor

Sources: [models/salmonn.py:145-165](), [utils.py:139-157](), [dataset.py:61-90]()

### Modality Alignment

To bridge the gap between audio features and the language model, SALMONN employs:

1. **Q-Former (Query Transformer)**
   - Based on a modified BERT architecture
   - Uses learnable query tokens to extract relevant information from audio features
   - Combines self-attention and cross-attention mechanisms
   - Initialized via `init_speech_Qformer` method with configurable parameters:
     - `num_speech_query_token`: Number of query tokens (default: 1)
     - `speech_width`: Dimension of the audio features
     - `num_hidden_layers`: Number of transformer layers (default: 2)

2. **Window-Level Processing**
   - For handling long audio sequences efficiently
   - Splits audio features into overlapping windows using `F.unfold`
   - Parameters:
     - `window_level_Qformer`: Enable/disable window-level processing
     - `second_per_window`: Duration of each window (default: 0.333333 seconds)
     - `second_stride`: Stride between windows (default: 0.333333 seconds)

3. **LLaMA Projection**
   - Linear projection from Q-Former output space to LLaMA input space
   - Implemented as `self.speech_llama_proj = nn.Linear(Q-Former hidden size, LLaMA hidden size)`

```mermaid
graph TD
    subgraph "Window-Level Processing"
        A["Audio Features (B×T×C)"] --> B["F.unfold Operation"]
        B --> C["Windowed Features (B×L×K×C)"]
        C --> D["Reshape to (B·L×K×C)"]
    end
    
    subgraph "Q-Former Processing"
        D --> E["Q-Former Input"]
        F["Query Tokens"] --> G["Self-Attention"]
        G --> H["Cross-Attention"]
        E --> H
        H --> I["Q-Former Output"]
    end
    
    subgraph "Projection & Reshaping"
        I --> J["LLaMA Projection"]
        J --> K["Reshape to (B×L'×C')"]
    end
```

Sources: [models/salmonn.py:167-201](), [models/salmonn.py:35-48](), [models/salmonn.py:219-274]()

### Language Model

SALMONN uses a large language model (LLM) for text generation:

1. **LLaMA/Vicuna Model**
   - Handles final text generation based on audio feature embeddings
   - Initialized via `LlamaForCausalLM.from_pretrained()`
   - Can run in 8-bit mode for lower resource requirements with `load_in_8bit=True`

2. **LoRA Adaptation (Optional)**
   - Low-Rank Adaptation for efficient fine-tuning of the LLM
   - Uses the PEFT library with `get_peft_model(self.llama_model, self.peft_config)`
   - Parameters:
     - `lora_rank`: Rank of the low-rank matrices (default: 8)
     - `lora_alpha`: Scaling factor (default: 32)
     - `lora_dropout`: Dropout probability (default: 0.1)

3. **Prompting System**
   - Text prompts guide the model's response generation
   - Special token `<SpeechHere>` indicates where audio features should be inserted
   - Prompts loaded from JSON files for different tasks
   - Support for multi-prompt processing with different prompts per sample in a batch

Sources: [models/salmonn.py:108-142](), [models/salmonn.py:206-217](), [models/salmonn.py:275-315]()

## Data Flow

### Inference Pipeline

The inference process in SALMONN follows these steps:

1. **Audio Processing**:
   - Audio is loaded and preprocessed (converted to mono, padded/truncated)
   - Spectrogram is generated using WhisperFeatureExtractor
   - Raw audio is prepared for BEATs processing (if enabled)

2. **Feature Extraction**:
   - Whisper encoder processes the spectrogram
   - BEATs encoder processes the raw audio (if enabled)
   - Features are normalized with layer normalization

3. **Modality Alignment**:
   - If window-level processing is enabled, audio features are split into windows
   - Q-Former processes audio features with query tokens
   - The output is projected to LLaMA input space with the speech_llama_proj

4. **Prompt Integration**:
   - Prompt is split at `<SpeechHere>` token
   - Text before/after is tokenized and embedded
   - Embeddings are concatenated with audio feature embeddings

5. **Text Generation**:
   - LLaMA model generates text autoregressively
   - Generation parameters control the output (max_new_tokens, num_beams, etc.)
   - Generated tokens are decoded back to text

```mermaid
sequenceDiagram
    participant Audio as "Audio Input"
    participant Preprocessor as "Preprocessor"
    participant Whisper as "Whisper Encoder"
    participant BEATs as "BEATs Encoder"
    participant QFormer as "Q-Former"
    participant Projection as "LLaMA Projection"
    participant Prompt as "Prompt System"
    participant LLaMA as "LLaMA Model"
    
    Audio->>Preprocessor: Load & Normalize
    Preprocessor->>Whisper: Spectrogram
    Preprocessor->>BEATs: Raw Audio (optional)
    Whisper->>QFormer: Speech Features
    BEATs->>QFormer: Audio Features (optional)
    QFormer->>Projection: Query Outputs
    Projection->>Prompt: Projected Features
    Prompt->>LLaMA: Combine with Prompt Embeddings
    LLaMA->>LLaMA: Generate Text
```

Sources: [models/salmonn.py:400-440](), [utils.py:139-157]()

### Training Pipeline

The training process follows a similar flow to inference, with additional steps for loss calculation:

1. **Data Preparation**:
   - Spectrograms, raw audio, and text targets are loaded from the dataset
   - Task types and prompts are identified

2. **Feature Processing**:
   - Same as inference: audio features extracted and aligned
   - Prompts are wrapped around audio features

3. **Target Preparation**:
   - Target texts are tokenized and embedded
   - Labels are prepared with padding tokens masked (-100)

4. **Loss Calculation**:
   - LLaMA model calculates next-token prediction loss
   - Loss is used for backpropagation and model update

```mermaid
graph TD
    subgraph "Data Flow in forward() Method"
        A["Samples Dictionary"] --> B["Extract Spectrogram & Raw Audio"]
        B --> C["Encode Speech Features"]
        C --> D["Wrap with Prompts"]
        D --> E["Prepare Target Labels"]
        E --> F["LLaMA Forward Pass"]
        F --> G["Calculate Loss"]
    end
```

Sources: [models/salmonn.py:317-398](), [dataset.py:25-90]()

## Configuration System

SALMONN uses a flexible configuration system through its `from_config` class method, which supports:

| Parameter Group | Key Parameters | Description |
|----------------|----------------|-------------|
| Model Paths | `llama_path`, `whisper_path`, `beats_path` | Paths to pre-trained model weights |
| Freezing Options | `freeze_whisper`, `freeze_beats`, `freeze_speech_QFormer` | Control which components are frozen during training |
| Q-Former Config | `use_speech_Qformer`, `num_speech_query_token`, `window_level_Qformer` | Configure the modality alignment approach |
| Window Processing | `second_per_window`, `second_stride` | Control window-level processing parameters |
| LoRA Settings | `lora`, `lora_rank`, `lora_alpha`, `lora_dropout` | Parameters for Low-Rank Adaptation |
| Prompting | `multi_prompt`, `prompt_path`, `prompt_template` | Configure the prompting system |
| Generation | `max_txt_len`, `end_sym` | Control text generation parameters |
| Resource Usage | `low_resource`, `device_8bit` | Options for running with limited resources |

The model can also be loaded from a checkpoint with the `ckpt` parameter.

Sources: [models/salmonn.py:442-506]()

## Implementation Details

### Class Structure

The main `SALMONN` class (`models/salmonn.py`) has these key methods:

- `__init__`: Initializes model components based on configuration
- `init_speech_Qformer`: Class method to create the Q-Former
- `encode_speech`: Processes audio through Whisper and BEATs
- `_encode_auditory_feature`: Processes features through Q-Former
- `prompt_wrap`: Integrates prompts with audio features
- `forward`: Training forward pass with loss calculation
- `generate`: Text generation for inference
- `from_config`: Class method for configuration-based initialization

The `SALMONNDataset` class (`dataset.py`) handles data loading:

- `__getitem__`: Loads and processes audio samples
- `collater`: Batches samples with proper padding

Sources: [models/salmonn.py:33-507](), [dataset.py:25-90]()

## Summary

SALMONN is a multimodal architecture that bridges audio understanding and text generation through:

1. Audio encoding with Whisper and optionally BEATs
2. Feature alignment with a Q-Former and projection layer
3. Text generation with a LLaMA/Vicuna language model enhanced with prompts

The model supports various configurations for handling different audio understanding tasks, from speech recognition to music description and audio question answering.

---

