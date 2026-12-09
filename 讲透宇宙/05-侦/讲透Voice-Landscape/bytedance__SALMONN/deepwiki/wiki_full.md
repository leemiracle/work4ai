# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli_inference.py](cli_inference.py)
- [index.html](index.html)
- [models/salmonn.py](models/salmonn.py)
- [web_demo.py](web_demo.py)

</details>



## Purpose and Scope

The SALMONN (Speech Audio Language Music Open Neural Network) repository implements a multimodal AI system designed to understand and generate text responses based on audio, speech, and video inputs. SALMONN serves as a foundation model for audio-language understanding, capable of performing diverse tasks such as speech recognition, audio description, audio question answering, and music understanding.

This overview introduces the key components and architecture of the SALMONN system. For detailed information about specific components, refer to their dedicated pages in this wiki.

Sources: [models/salmonn.py:33-506]()

## Core Architecture

SALMONN integrates several specialized neural networks to process multimodal inputs and generate coherent text responses:

```mermaid
graph TD
    subgraph "Input_Processing"
        A["Audio/Speech Input"] --> C["WhisperEncoder"]
        A --> D["BEATs Encoder"]
        B["Video Input"] --> E["ImageBind/BLIP"]
    end
    
    subgraph "Feature_Alignment"
        C --> F["QFormer"]
        D --> F
        E --> F
    end
    
    subgraph "Text_Generation"
        F --> G["LLaMA Projection"]
        H["Text Prompt"] --> I["LLaMA/Vicuna LLM"]
        G --> I
        I --> J["Generated Text Response"]
    end

    classDef primary stroke-width:2px;
    class F,I primary;
```

The system processes inputs through three main stages:
1. **Input Processing**: Audio and speech are encoded using Whisper and BEATs, while video is processed with ImageBind/BLIP
2. **Feature Alignment**: The QFormer aligns features from different modalities
3. **Text Generation**: Aligned features are projected to the LLaMA input space and combined with text prompts to generate responses

Sources: [models/salmonn.py:33-264]()

## Key Components

### SALMONN Model

The core `SALMONN` class integrates multiple specialized neural networks:

- **Speech/Audio Encoders**: Uses Whisper for speech encoding and optionally BEATs for additional audio feature extraction
- **Feature Alignment**: Employs a QFormer to align audio features with the text modality
- **Text Generation**: Leverages the LLaMA/Vicuna language model with projection layers

```mermaid
classDiagram
    class SALMONN {
        +speech_encoder: WhisperModel
        +beats: BEATs
        +speech_Qformer: BertLMHeadModel
        +speech_llama_proj: Linear
        +llama_model: LlamaForCausalLM
        +llama_tokenizer: LlamaTokenizer
        +encode_speech()
        +generate()
        +forward()
    }
    
    class WhisperModel {
        +encoder
    }
    
    class BEATs {
        +extract_features()
    }
    
    class BertLMHeadModel {
        +bert
    }
    
    class LlamaForCausalLM {
        +model
        +generate()
    }
    
    SALMONN --> WhisperModel: uses
    SALMONN --> BEATs: uses
    SALMONN --> BertLMHeadModel: uses
    SALMONN --> LlamaForCausalLM: uses
```

The model supports various configuration options, including:
- Window-level QFormer processing for temporal audio analysis
- LoRA fine-tuning for efficient adaptation
- Multi-prompt processing for different tasks

Sources: [models/salmonn.py:33-506]()

### Video SALMONN Extension

The Video SALMONN extends the base model to handle video inputs, adding visual understanding capabilities through integration with vision models like ImageBind or BLIP. For more details, see [Video SALMONN Extension](#2.1).

### Modality Processing Pipeline

The following diagram illustrates how audio/speech/video inputs flow through the system:

```mermaid
flowchart LR
    subgraph "Input_Preparation"
        A["Audio File"] --> B["WhisperFeatureExtractor"]
        C["Raw Waveform"] --> D["BEATs Feature Extractor"]
        E["Video Frames"] --> F["Vision Encoder"]
    end
    
    subgraph "Feature_Processing"
        B --> G["Speech Embeddings"]
        D --> H["Audio Embeddings"]
        F --> I["Visual Embeddings"]
        G --> J["LayerNorm"]
        H --> K["LayerNorm"]
        I --> L["LayerNorm"]
    end
    
    subgraph "Feature_Alignment"
        J --> M["QFormer"]
        K --> M
        L --> M
        M --> N["LLaMA Projection"]
    end
    
    subgraph "Text_Generation"
        O["Prompt Template"] --> P["Prompt Wrapping"]
        N --> P
        P --> Q["LLaMA Model"]
        Q --> R["Generated Response"]
    end
```

This pipeline highlights how:
1. Input features are extracted from audio/video inputs
2. Features are normalized and processed
3. The QFormer aligns these features
4. Prompts guide the LLaMA model's text generation

Sources: [models/salmonn.py:264-440](), [cli_inference.py:50-59]()

## User Interfaces

SALMONN provides two primary interfaces:

### Web Demo

The web-based demo uses Gradio to create an interactive interface where users can:
- Upload audio files
- Input text prompts
- Receive generated responses
- Adjust generation parameters (beam size, temperature, top-p)

For more details, see [Web Demo](#5.1).

Sources: [web_demo.py:15-168](), [index.html:1-17]()

### CLI Interface

The command-line interface allows for programmatic interaction with the model, suitable for batch processing or integration with other systems. For more details, see [CLI Inference](#5.2).

Sources: [cli_inference.py:15-61]()

## Configuration System

SALMONN uses a structured configuration system to define model parameters, including:

| Configuration Category | Description | Examples |
|------------------------|-------------|----------|
| Model Paths | Paths to pretrained model weights | LLaMA, Whisper, BEATs paths |
| Model Parameters | Model-specific configuration | QFormer settings, window size |
| Training Parameters | Parameters for fine-tuning | LoRA config (rank, alpha, dropout) |
| Generation Parameters | Text generation settings | Max tokens, beam size, temperature |

For more details, see [Configuration System](#3).

Sources: [models/salmonn.py:442-506](), [cli_inference.py:36-37](), [web_demo.py:38-39]()

## Prompting System

The prompting system manages templates that guide the model's responses for various tasks. It supports:
- Task-specific prompt templates
- Prompt insertion with `<SpeechHere>` tags
- Multi-prompt processing for batch inputs

For more details, see [Prompting System](#4).

Sources: [models/salmonn.py:206-218](), [models/salmonn.py:275-315]()

## Evaluation Frameworks

SALMONN includes evaluation frameworks for assessing model performance:

1. **Quality Assessment**: Evaluates speech and audio processing capabilities using metrics like MOS (Mean Opinion Score). For more details, see [Quality Assessment](#6).

2. **SAVEBench**: A benchmark suite for audio-visual understanding tasks. For more details, see [SAVEBench](#7).

## System Requirements and Deployment

SALMONN requires:
- CUDA-capable GPU (recommended)
- PyTorch with CUDA support
- Transformer libraries
- Access to pretrained model weights

The system supports both high-resource configurations and low-resource options (with 8-bit quantization) for deployment on systems with limited GPU memory.

Sources: [models/salmonn.py:92-133](), [web_demo.py:26-29]()

---

# Page: Model Architecture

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

# Page: Video SALMONN Extension

# Video SALMONN Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/salmonn.py](models/salmonn.py)
- [video_salmonn/config/test.yaml](video_salmonn/config/test.yaml)
- [video_salmonn/example.json](video_salmonn/example.json)
- [video_salmonn/example_video.json](video_salmonn/example_video.json)
- [video_salmonn/model/openllama.py](video_salmonn/model/openllama.py)
- [video_salmonn/requirements.txt](video_salmonn/requirements.txt)

</details>



This document details the extension of the SALMONN (Speech Audio Language Music Open Neural Network) model to process video inputs. While the base SALMONN model focuses on understanding and generating text from audio and speech inputs (see [Model Architecture](#2)), the Video SALMONN Extension adds video processing capabilities, enabling multimodal understanding across audio, speech, and visual content.

## Overview of Video SALMONN

Video SALMONN enhances the base SALMONN architecture by incorporating visual encoders and alignment mechanisms for processing video data alongside audio. The extension maintains the core audio processing capabilities while adding components to extract and align visual features with audio features.

```mermaid
flowchart TD
    subgraph InputModalities["Input Modalities"]
        A["Audio Input"]
        V["Video Input"]
        P["Text Prompt"]
    end

    subgraph Encoders["Encoders"]
        WB["Whisper/BEATs\nEncoder"]
        VE["Visual Encoder\n(ImageBind/BLIP)"]
    end

    subgraph Alignment["Multimodal Alignment"]
        QF["Q-Former\nCross-modal Alignment"]
        JP["LLaMA Projection"]
    end

    subgraph LLM["Language Model"]
        L["LLaMA/Vicuna"]
        G["Text Generation"]
    end

    A --> WB
    V --> VE
    WB --> QF
    VE --> QF
    QF --> JP
    JP --> L
    P --> L
    L --> G

    classDef primary stroke-width:2px;
    class V,VE,QF primary;
```

*Diagram: Video SALMONN high-level architecture showing video processing pathway integrated with audio processing*

Sources: [models/salmonn.py](models/salmonn.py), [video_salmonn/model/openllama.py:135-2252](video_salmonn/model/openllama.py)

## Architecture Components

Video SALMONN builds upon the base SALMONN architecture by adding video processing capabilities. The main components specific to video processing include:

### Visual Encoder

Video SALMONN uses either ImageBind or BLIP as the visual encoder, depending on configuration:

```mermaid
flowchart LR
    subgraph VisualEncoders["Visual Encoders"]
        direction TB
        
        subgraph BLIP["BLIP Mode"]
            VE1["EVA-VITE ViT Encoder"] --> LN1["Layer Normalization"]
        end
        
        subgraph ImageBind["ImageBind Mode"]
            VE2["ImageBind Encoder"]
        end
        
        VisualSelection["use_blip\nConfiguration"]
        VisualSelection -->|"true"| BLIP
        VisualSelection -->|"false"| ImageBind
        
        VF["Visual Features"]
        BLIP --> VF
        ImageBind --> VF
    end
```

*Diagram: Visual encoder options in Video SALMONN*

Sources: [video_salmonn/model/openllama.py:190-244](video_salmonn/model/openllama.py)

The visual encoder translates video frames into feature representations. When using BLIP, the implementation leverages EVA ViT for encoding images, followed by a Qformer for further processing. The ImageBind approach offers an alternative that can process multiple modalities including vision data.

### Video Q-Former

The Video Q-Former plays a crucial role in aligning video features with the language model:

```mermaid
flowchart TD
    VE["Visual Encoder\nOutput"] --> LN["Video Layer\nNormalization"]
    LN --> FPE["Frame Position\nEmbeddings"]
    FPE --> FHS["Frame Hidden State"]
    
    QT["Video Query Tokens"] --> VQF["Video Q-Former"]
    FHS --> VQF
    FA["Frame Attention\nMask"] --> VQF
    
    VQF --> VE2["Video Embeddings"]
    VE2 --> LP["LLaMA Projection"]
    LP --> LE["LLaMA-compatible\nEmbeddings"]
```

*Diagram: Video Q-Former processing pipeline*

Sources: [video_salmonn/model/openllama.py:567-692](video_salmonn/model/openllama.py)

The Video Q-Former processes frame-level features through transformer-based cross-attention mechanisms, enabling the model to focus on relevant visual information. The output is then projected to match the expected input dimensions of the LLaMA language model.

## Multimodal Processing Flow

Video SALMONN supports various input combinations and processing flows:

| Modality Combination | Configuration Setting | Processing Flow |
|----------------------|------------------------|-----------------|
| Video Only | `pure_aud: False` | Video frames → Visual Encoder → Video Q-Former → LLaMA |
| Audio Only | `pure_aud: True` | Audio → Whisper/BEATs → Speech Q-Former → LLaMA |
| Video + Audio | `early_align: True` | Combined processing through sequence alignment |
| Image + Audio | `modality: audioimage` | Parallel processing with potential cross-grounding |

Sources: [video_salmonn/config/test.yaml:36](video_salmonn/config/test.yaml), [video_salmonn/model/openllama.py:1598-1654](video_salmonn/model/openllama.py)

### Cross-Modal Sequence Alignment

A key innovation in Video SALMONN is the cross-modal sequence alignment mechanism, which synchronizes and fuses audio and video features:

```mermaid
flowchart TD
    VE["Video Embeddings\nB x 32T x D"] --> RS1["Reshape\nB x T x 32 x D"]
    AE["Audio Embeddings\nB x T x D"] --> RS2["Reshape\nB x T x 25 x D"]
    
    RS1 --> PAD1["Padding"]
    RS2 --> PAD2["Padding"]
    
    PAD1 --> CAT["Concatenate Features\nB x T x 32 x 2D"]
    PAD2 --> CAT
    
    CAT --> RSF["Reshape\nB x T*32 x 2D"]
    
    RSF --> LN["Layer Normalization"]
    PE["Position Embeddings"] --> ADD["Add"]
    LN --> ADD
    
    JQT["Joint Query Tokens"] --> JQF["Joint Q-Former"]
    ADD --> JQF
    
    JQF --> JEF["Joint Embeddings"]
    JEF --> JLP["LLaMA Projection"]
    JLP --> LE["LLaMA-compatible\nEmbeddings"]
```

*Diagram: Cross-modal sequence alignment process*

Sources: [video_salmonn/model/openllama.py:1077-1318](video_salmonn/model/openllama.py)

The sequence alignment process takes embeddings from both video and audio modalities, aligns them temporally, and fuses them through a joint Q-Former. This enables the model to understand relationships between visual and audio content.

## Configuration Options

Video SALMONN provides numerous configuration options to control its behavior:

### Core Configuration Parameters

| Parameter | Description | Default | File Reference |
|-----------|-------------|---------|----------------|
| `use_whisper` | Enable Whisper model for audio encoding | `"true"` | [video_salmonn/config/test.yaml:20](video_salmonn/config/test.yaml) |
| `use_blip` | Use BLIP for visual encoding instead of ImageBind | `"true"` | [video_salmonn/config/test.yaml:21](video_salmonn/config/test.yaml) |
| `qformer` | Enable the Q-Former for cross-modal alignment | `"true"` | [video_salmonn/config/test.yaml:18](video_salmonn/config/test.yaml) |
| `num_video_query` | Number of video query tokens | `30` | [video_salmonn/config/test.yaml:24](video_salmonn/config/test.yaml) |
| `video_window_size` | Size of video processing window | `240` | [video_salmonn/config/test.yaml:26](video_salmonn/config/test.yaml) |
| `early_align` | Enable early alignment of audio and video | `"true"` | [video_salmonn/config/test.yaml:29](video_salmonn/config/test.yaml) |
| `second_per_frame` | Seconds per frame for processing | `0.333333` | [video_salmonn/config/test.yaml:38](video_salmonn/config/test.yaml) |

Sources: [video_salmonn/config/test.yaml](video_salmonn/config/test.yaml)

### Advanced Features

Video SALMONN includes several advanced features for multimodal processing:

1. **Multiresolution Q-Former**: Can process video at different temporal resolutions using `ext_groupsize`, `low_groupsize`, and `high_groupsize` parameters.

2. **Bilinear Pooling**: Enhanced feature fusion through bilinear pooling (controlled by `bilinear_pooling` parameter).

3. **Causal Attention**: Option to use causal attention in the transformers (using `causal_attention` parameter).

Sources: [video_salmonn/model/openllama.py:156-182](video_salmonn/model/openllama.py), [video_salmonn/config/test.yaml:30-38](video_salmonn/config/test.yaml)

## Input Format

Video SALMONN accepts inputs in a structured JSON format, as demonstrated in this example:

```json
[
    {
        "image_name": [
            "./dummy/4405327307.mp4",
            "./dummy/4405327307.wav"
        ],
        "conversation": [
            {
                "from": "human",
                "value": "Describe the video together with the audio in detail"
            },
            {
                "from": "gpt",
                "value": "None"
            }
        ]
    }
]
```

The `image_name` field contains paths to the video file and corresponding audio file, while the `conversation` field structures the prompt and expected response.

Sources: [video_salmonn/example_video.json](video_salmonn/example_video.json)

## Processing Pipeline

The complete processing pipeline for Video SALMONN involves several key steps:

```mermaid
sequenceDiagram
    participant Input as "Input (Video/Audio)"
    participant VE as "Visual Encoder"
    participant AE as "Audio Encoder"
    participant QF as "Q-Former"
    participant Align as "Sequence Alignment"
    participant LP as "LLaMA Projection"
    participant LLM as "LLaMA/Vicuna"
    participant Output as "Generated Text"

    Input->>VE: Video frames
    Input->>AE: Audio signal
    VE->>QF: Visual features
    AE->>QF: Audio features
    
    alt early_align = true
        QF->>Align: Modal features
        Align->>LP: Aligned features
    else early_align = false
        QF->>LP: Modal features
    end
    
    LP->>LLM: LLaMA-compatible embeddings
    Input->>LLM: Text prompt
    LLM->>Output: Generate response
```

*Diagram: End-to-end processing pipeline for Video SALMONN*

Sources: [video_salmonn/model/openllama.py:1687-1694](video_salmonn/model/openllama.py), [models/salmonn.py:400-440](models/salmonn.py)

## Implementation Details

### Video Encoding Function

The core video encoding function processes input video paths and extracts features:

```python
def encode_video(self, video_paths, instruction_inds=None, instruction_embs=None, earlyalign=False, audio_query=None, is_img=False):
    # Load and transform video data
    # Process through visual encoder
    # Apply Q-Former
    # Project to LLaMA embedding space
    # Return embeddings, attention masks, and visual features
```

Sources: [video_salmonn/model/openllama.py:567-692](video_salmonn/model/openllama.py)

### Sequence Alignment Function

The sequence alignment function is responsible for aligning audio and video features:

```python
def sequence_align_v2(self, video_embeds, video_masks, audio_embeds, inputmasks=None, instruction_inds=None, add_time=False):
    # Reshape embeddings
    # Pad sequences to match lengths
    # Concatenate features
    # Apply joint Q-Former
    # Project to LLaMA embedding space
    # Return aligned embeddings and attention masks
```

Sources: [video_salmonn/model/openllama.py:1077-1318](video_salmonn/model/openllama.py)

## Integration with Base SALMONN

Video SALMONN extends the base SALMONN model while maintaining compatibility with its core audio processing capabilities. The key differences and extensions include:

1. **Added Visual Pathway**: Introduction of visual encoders and Q-Formers for processing video frames.

2. **Enhanced Multimodal Alignment**: Mechanisms for aligning video and audio features (sequence alignment).

3. **Expanded Configuration**: Additional configuration parameters specific to video processing.

Sources: [models/salmonn.py:33-506](models/salmonn.py), [video_salmonn/model/openllama.py:135-2252](video_salmonn/model/openllama.py)

## Dependencies and Requirements

Video SALMONN requires several libraries for video processing:

```
torch==2.0.0+cu118
torchaudio==2.0.1+cu118
torchvision==0.15.1+cu118
pytorchvideo==0.1.5
transformers==4.40.1
```

Sources: [video_salmonn/requirements.txt](video_salmonn/requirements.txt)

## Conclusion

The Video SALMONN Extension significantly expands the capabilities of the base SALMONN model by incorporating video understanding. Through a combination of specialized encoders, Q-Formers, and alignment mechanisms, the model can process and understand relationships between visual and audio content, enabling more comprehensive multimodal understanding and generation.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.py](config.py)
- [configs/config.yaml](configs/config.yaml)
- [configs/decode_config.yaml](configs/decode_config.yaml)
- [video_salmonn/config/test.yaml](video_salmonn/config/test.yaml)
- [video_salmonn/example.json](video_salmonn/example.json)
- [video_salmonn/example_video.json](video_salmonn/example_video.json)
- [video_salmonn/model/openllama.py](video_salmonn/model/openllama.py)
- [video_salmonn/requirements.txt](video_salmonn/requirements.txt)

</details>



The SALMONN (Speech Audio Language Music Open Neural Network) Configuration System provides a framework for defining, managing, and accessing model parameters, decoding settings, and runtime behavior. This document explains the structure of configuration files, how they are loaded and processed, and the key parameters that control SALMONN's behavior.

For information about the prompting system that works alongside the configuration system, see [Prompting System](#4).

## Configuration Overview

```mermaid
flowchart TD
    subgraph "Configuration Files"
        A["configs/config.yaml"] -->|Main settings| D[Configuration Object]
        B["configs/decode_config.yaml"] -->|Inference settings| D
        C["video_salmonn/config/test.yaml"] -->|Test settings| D
    end
    
    subgraph "Configuration Processing"
        D -->|Loaded by| E["Config Class"]
        F["Command Line Arguments"] -->|Override| E
    end
    
    subgraph "Configuration Usage"
        E -->|Used by| G["Model Initialization"]
        E -->|Controls| H["Training Parameters"]
        E -->|Defines| I["Inference Behavior"]
    end
    
    classDef file stroke:#333,stroke-width:1px;
    classDef process stroke:#333,stroke-width:1px;
    class A,B,C file;
    class D,E,F,G,H,I process;
```

Sources: [configs/config.yaml](), [configs/decode_config.yaml](), [video_salmonn/config/test.yaml](), [config.py]()

## Configuration File Structure

SALMONN uses YAML files for configuration, with hierarchical settings organized by functional areas. The system supports three primary configuration files:

### Main Configuration (config.yaml)

The primary configuration file defines settings for model architecture, datasets, and training execution:

```mermaid
flowchart LR
    subgraph "config.yaml"
        A["model"] -->|Defines| A1["Model Paths"]
        A -->|Configures| A2["Q-Former Settings"]
        A -->|Sets| A3["LoRA Parameters"]
        A -->|Manages| A4["Prompting"]
        
        B["datasets"] -->|Specifies| B1["Data Paths"]
        
        C["run"] -->|Controls| C1["Training Settings"]
        C -->|Defines| C2["Optimization"]
        C -->|Manages| C3["Distributed Training"]
    end
```

Sources: [configs/config.yaml]()

Key sections in the main configuration:

1. **Model Section**: Defines model paths, component settings, and architectural choices
   ```
   model:
     llama_path: Path to LLaMA model
     whisper_path: Path to Whisper model
     beats_path: Path to BEATs model
     use_speech_Qformer: Enable/disable speech Q-Former
     lora: Enable/disable LoRA fine-tuning
     lora_rank, lora_alpha, lora_dropout: LoRA parameters
   ```

2. **Datasets Section**: Contains paths to training, validation, and test data
   ```
   datasets:
     train_ann_path: Path to training annotations
     valid_ann_path: Path to validation annotations
     test_ann_path: Path to test annotations
   ```

3. **Run Section**: Defines training procedures, logging, and optimization strategies
   ```
   run:
     seed: Random seed for reproducibility
     output_dir: Output directory for logs and checkpoints
     batch_size_train: Training batch size
     batch_size_eval: Evaluation batch size
     optims: Learning rate, warmup steps, etc.
   ```

### Decode Configuration (decode_config.yaml)

A specialized configuration for inference/decoding with text generation parameters:

```mermaid
flowchart LR
    subgraph "decode_config.yaml"
        A["model"] -->|Defines| A1["Model Paths"]
        A -->|Controls| A2["Component Freezing"]
        A -->|Configures| A3["Q-Former Settings"]
        A -->|Sets| A4["LoRA Parameters"]
        
        B["generate"] -->|Controls| B1["Generation Length"]
        B -->|Defines| B2["Beam Search"]
        B -->|Sets| B3["Sampling Parameters"]
    end
```

Sources: [configs/decode_config.yaml]()

The generation-specific parameters include:

```
generate:
  max_new_tokens: Maximum number of tokens to generate
  num_beams: Number of beams for beam search
  do_sample: Whether to use sampling
  temperature: Sampling temperature
  top_p: Top-p sampling parameter
  repetition_penalty: Penalty for repeating tokens
```

### Test Configuration (test.yaml)

Configuration used specifically for the Video SALMONN extension:

```
model: openllama_peft
vicuna_ckpt_path: Path to Vicuna checkpoint
delta_ckpt_path: Path to fine-tuned delta weights
use_lora: "true"
qformer: "true"
use_whisper: "true"
use_blip: "true"
```

Sources: [video_salmonn/config/test.yaml]()

## Configuration Loading System

The configuration system in SALMONN uses the `Config` class to load YAML files and process command-line overrides.

```mermaid
classDiagram
    class Config {
        +config: dict
        +args: ArgumentParser args
        +__init__(args)
        -_build_opt_list(opts)
        -_convert_to_dot_list(opts)
        +pretty_print()
        -_convert_node_to_json(node)
        +to_dict()
    }
    
    Config --> "OmegaConf" : uses
    Config --> "JSON" : for printing
```

Sources: [config.py]()

### Loading Process

1. The `Config` class loads a YAML configuration file specified by `cfg_path`
2. Command-line options provided in `args.options` are converted to a dot list format
3. OmegaConf merges the base config with command-line overrides
4. The resulting configuration is accessible as a hierarchical dictionary

Key methods include:

- `_build_opt_list()`: Processes command-line options into OmegaConf format
- `pretty_print()`: Displays the configuration in a readable JSON format
- `to_dict()`: Converts the configuration to a standard Python dictionary

### Command-line Overrides

SALMONN allows overriding configuration values from the command line using a dot notation:

```
python train.py --cfg_path configs/config.yaml --options model.lora_rank=16 model.lora_alpha=32 run.batch_size_train=16
```

This capability enables quick experimentation without modifying configuration files.

Sources: [config.py:31-47]()

## Model Configuration Usage

The configuration parameters directly influence the behavior of the SALMONN model during initialization and processing.

```mermaid
flowchart TD
    subgraph "Configuration Parameters"
        A["model.llama_path"] -->|LLaMA Location| M["LlamaForCausalLM"]
        B["model.whisper_path"] -->|Whisper Location| W["WhisperModel"]
        C["model.beats_path"] -->|BEATs Location| B["BEATs Model"]
        D["model.lora"] -->|LoRA Settings| L["LoRA Configuration"]
        E["model.use_speech_Qformer"] -->|Q-Former Toggle| Q["Speech Q-Former"]
        F["model.num_speech_query_token"] -->|Query Count| Q
        G["generate.max_new_tokens"] -->|Output Length| I["Generation Process"]
        H["generate.num_beams"] -->|Beam Search| I
    end
    
    subgraph "SALMONN Model"
        M -->|Text Generation| S["SALMONN Model"]
        W -->|Audio Processing| S
        B -->|Audio Features| S
        L -->|Fine-tuning| S
        Q -->|Modality Alignment| S
        I -->|Text Output| S
    end
```

Sources: [video_salmonn/model/openllama.py:135-542]()

### Model Initialization

The `OpenLLAMAPEFTModel` class in SALMONN accepts configuration parameters as a dictionary during initialization. Key parameters include:

1. **Model Paths**:
   - `vicuna_ckpt_path`: Path to the LLaMA/Vicuna language model
   - `imagebind_ckpt_path`: Path to the ImageBind model (for visual processing)
   - `delta_ckpt_path`: Path to fine-tuned model weights

2. **Component Toggles**:
   - `use_whisper`: Enable Whisper for audio processing
   - `use_beats`: Enable BEATs for audio processing
   - `use_blip`: Enable BLIP for image processing
   - `use_lora`: Enable LoRA for parameter-efficient fine-tuning

3. **Q-Former Settings**:
   - `qformer`: Enable Q-Former for modality alignment
   - `speech_qformer`: Enable a separate Q-Former for speech
   - `num_video_query`: Number of query tokens for video Q-Former
   - `num_speech_query`: Number of query tokens for speech Q-Former

4. **Processing Parameters**:
   - `second_per_frame`: Timing parameter for processing
   - `second_stride`: Stride parameter for processing windows
   - `video_window_size`: Size of video processing windows

Sources: [video_salmonn/model/openllama.py:136-182](), [video_salmonn/model/openllama.py:270-298]()

### LoRA Configuration

Low-Rank Adaptation (LoRA) parameters are particularly important for fine-tuning:

```python
peft_config = LoraConfig(
    task_type=TaskType.CAUSAL_LM, 
    inference_mode=False, 
    r=self.args.get('yu_lora_r', 8),
    lora_alpha=self.args.get('yu_lora_alpha', 32),
    lora_dropout=self.args.get('yu_lora_dropout', 0.1),
    target_modules=self.args.get("lora_target_modules", ['q_proj', 'v_proj']),
)
```

Sources: [video_salmonn/model/openllama.py:273-281]()

## Configuration for Inference

During inference, the decode configuration controls text generation behavior:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `max_new_tokens` | Maximum length of generated text | 200 |
| `num_beams` | Number of beams for beam search | 4 |
| `do_sample` | Whether to use sampling | False |
| `temperature` | Controls randomness (higher = more random) | 1.0 |
| `top_p` | Nucleus sampling parameter | 0.9 |
| `repetition_penalty` | Discourages repetition | 1.0 |

Sources: [configs/decode_config.yaml:50-58]()

## Example Configuration Files

### Basic config.yaml

```yaml
model:
  llama_path: "/path/to/llama"
  whisper_path: "/path/to/whisper"
  beats_path: "/path/to/beats"
  use_speech_Qformer: True
  num_speech_query_token: 1
  lora: True
  lora_rank: 8

run:
  batch_size_train: 8
  optims:
    init_lr: 3e-5
```

### Basic decode_config.yaml

```yaml
model:
  llama_path: "/path/to/llama"
  whisper_path: "/path/to/whisper"
  ckpt: "/path/to/finetuned/model"
  
generate:
  max_new_tokens: 200
  num_beams: 4
  temperature: 0.7
```

## Configuration Relationships to Model Architecture

The configuration system directly controls how the different components of SALMONN interact with each other:

```mermaid
flowchart TD
    subgraph "Configuration Controls"
        C1["model.use_whisper"] -->|Controls| E1["Audio Encoder Selection"]
        C2["model.use_beats"] -->|Controls| E1
        C3["model.use_speech_Qformer"] -->|Controls| Q["Q-Former Structure"]
        C4["model.lora"] -->|Controls| L["Fine-tuning Approach"]
        C5["model.num_speech_query_token"] -->|Sets| Q2["Query Token Count"]
        C6["model.second_per_window"] -->|Controls| W["Processing Window"]
    end
    
    subgraph "SALMONN Architecture"
        E1 -->|Processes| A["Audio Input"]
        A -->|Features| F["Audio Features"]
        F -->|Input to| Q
        Q -->|Aligned Features| P["LLaMA Projection"]
        P -->|Input to| LLM["LLaMA/Vicuna LLM"]
        L -->|Modifies| LLM
        Q2 -->|Configures| Q
        W -->|Defines| F
        LLM -->|Generates| O["Text Output"]
    end
```

Sources: [video_salmonn/model/openllama.py:246-267](), [video_salmonn/model/openllama.py:297-332]()

## Related Files and Examples

The configuration system interacts with example files to define input and output formats:

- `example.json`: Defines image and audio inputs with conversation structure
- `example_video.json`: Defines video and audio inputs with conversation structure

These example files are used in conjunction with the configuration system to specify how inputs should be formatted and processed.

Sources: [video_salmonn/example.json](), [video_salmonn/example_video.json]()

## Best Practices

1. **Model Paths**: Always provide absolute paths to model checkpoints
2. **Component Selection**: Choose appropriate audio processing components (Whisper, BEATs) based on your task
3. **Q-Former Settings**: Adjust query token counts based on input complexity
4. **LoRA Parameters**: Tune `lora_rank` and `lora_alpha` for optimal fine-tuning results
5. **Generation Parameters**: Adjust based on the specific task requirements (coherence vs. creativity)

## Summary

The SALMONN configuration system provides a flexible and powerful way to control model behavior through hierarchical YAML files with command-line override capabilities. Understanding this system is essential for effectively using, training, and deploying SALMONN for speech, audio, and multimodal understanding tasks.

---

# Page: Prompting System

# Prompting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/test_prompt.json](prompts/test_prompt.json)
- [prompts/train_prompt.json](prompts/train_prompt.json)
- [quality_assessment/prompts/test_prompts.json](quality_assessment/prompts/test_prompts.json)
- [quality_assessment/prompts/train_prompts.json](quality_assessment/prompts/train_prompts.json)

</details>



This document details the prompting system used in SALMONN (Speech Audio Language Music Open Neural Network) to guide the model's responses for various audio and speech-related tasks. The prompting system defines standardized templates that structure how inputs are presented to the model and how outputs should be formatted.

## Purpose and Overview

The SALMONN prompting system serves as the interface between users and the multimodal model, enabling interaction with audio, speech, and music content. It provides specialized task-specific instructions that direct the model to perform operations like transcription, translation, emotion recognition, and audio description.

Sources: [prompts/test_prompt.json:1-27](), [prompts/train_prompt.json:1-132]()

## Prompt Structure

All prompts in SALMONN follow a consistent structure that encapsulates audio content within special tags and provides instructions for processing that content.

### Basic Structure

```
<Speech><SpeechHere></Speech> [Instruction text]
```

- `<Speech><SpeechHere></Speech>`: Special tags that mark where audio content will be injected
- `[Instruction text]`: Task-specific instructions directing the model's response

In some cases, prompts include formatting placeholders (`{}`) that can be populated with additional context or questions at runtime.

Sources: [prompts/test_prompt.json:1-27](), [prompts/train_prompt.json:1-132]()

## Prompt Organization

The prompting system organizes prompts into separate files based on their purpose:

```mermaid
graph TD
    subgraph "Prompt Organization"
        A["Prompt System"]
        B["Core Prompts"]
        C["Quality Assessment Prompts"]
        
        A --> B
        A --> C
        
        B1["test_prompt.json"]
        B2["train_prompt.json"]
        
        C1["test_prompts.json"]
        C2["train_prompts.json"]
        
        B --> B1
        B --> B2
        
        C --> C1
        C --> C2
    end
```

**Prompt Organization Diagram**

Sources: [prompts/test_prompt.json](), [prompts/train_prompt.json](), [quality_assessment/prompts/test_prompts.json](), [quality_assessment/prompts/train_prompts.json]()

## Task-Specific Prompts

SALMONN supports a wide range of audio and speech-related tasks through specialized prompts. The table below summarizes the main task categories:

| Task Category | Description | Example Prompt Key |
|---------------|-------------|-------------------|
| Speech Recognition | Transcribing speech to text | `asr` |
| Translation | Converting speech from one language to another | `translation_ec` |
| Audio Description | Describing audio content | `audiocaption` |
| Question Answering | Answering questions about audio content | `QA` |
| Emotion Recognition | Identifying emotions in speech | `emotion_recognition` |
| Music Analysis | Describing music content | `music_description` |
| Speaker Verification | Determining if speakers are the same | `speaker_verification` |
| Speech Separation | Distinguishing multiple speakers | `speech_separation` |
| Phonetic Recognition | Transcribing phonetic content | `phone_recognition` |

Sources: [prompts/test_prompt.json:1-27](), [prompts/train_prompt.json:1-132]()

### Speech Recognition Prompts

For speech recognition (ASR), multiple prompt variants are provided to handle different languages and contexts:

```mermaid
graph LR
    subgraph "ASR Prompt Variants"
        ASR["Speech Recognition\n(ASR)"]
        EN["English ASR\n(asr)"]
        ZH["Chinese ASR\n(asr_zh)"]
        DE["German ASR\n(asr_de)"]
        KW["Keywords\n(keywords)"]
        SPK["Speaker Diarization\n(speaker_diarization_asr)"]
        
        ASR --> EN
        ASR --> ZH
        ASR --> DE
        ASR --> KW
        ASR --> SPK
    end
```

**ASR Prompt Variants Diagram**

Sources: [prompts/test_prompt.json:2-4](), [prompts/train_prompt.json:2-43](), [prompts/test_prompt.json:25-26]()

### Multilingual Support

The prompting system includes support for multiple languages:

| Language | Prompt Keys | Example |
|----------|-------------|---------|
| English | `asr` | "Recognize the speech and give me the transcription." |
| Chinese | `asr_zh` | "请将语音中的内容写下来。" |
| German | `asr_de` | "Hören Sie sich die Rede an und schreiben Sie ihren Inhalt auf." |

Additionally, translation prompts support various language pairs:
- English to Chinese (`translation_ec`)
- English to Japanese (`translation_en2ja`)
- English to German (`translation_en2de`)

Sources: [prompts/test_prompt.json:2-5](), [prompts/test_prompt.json:22-23](), [prompts/train_prompt.json:2-43](), [prompts/train_prompt.json:44-58]()

## Quality Assessment Prompts

The system includes specialized prompts for quality assessment of speech and audio:

```mermaid
graph TD
    subgraph "Quality Assessment Prompts"
        QA["Quality Assessment"]
        MOS["MOS Evaluation"]
        SPK["Speaker Similarity"]
        AB["A/B Testing"]
        
        QA --> MOS
        QA --> SPK
        QA --> AB
        
        MOS1["General MOS\n(mos_evaluation_description)"]
        MOS2["Score-only MOS\n(mos_evaluation_onlyscore)"]
        MOS3["NISQA Standard\n(mos_evaluation_onlyscore_nisqa)"]
        MOS4["SOMOS Standard\n(mos_evaluation_onlyscore_somos)"]
        MOS5["BVCC Standard\n(mos_evaluation_onlyscore_bvcc)"]
        
        MOS --> MOS1
        MOS --> MOS2
        MOS --> MOS3
        MOS --> MOS4
        MOS --> MOS5
    end
```

**Quality Assessment Prompts Diagram**

These prompts are designed for structured evaluation according to specific standards:
- General quality assessment
- Mean Opinion Score (MOS) evaluation
- Speaker similarity evaluation
- A/B testing between different speech samples
- Standard-specific evaluation (NISQA, SOMOS, BVCC)

Sources: [quality_assessment/prompts/test_prompts.json:1-9](), [quality_assessment/prompts/train_prompts.json:1-36]()

## Integration with Model Inference

During inference, the prompting system integrates with the model as follows:

```mermaid
flowchart LR
    subgraph "Prompt Processing Flow"
        A["User Input\nAudio + Task"]
        B["Prompt Selection"]
        C["Prompt Template"]
        D["Audio Embedding"]
        E["Complete Prompt\nwith Audio"]
        F["SALMONN Model"]
        G["Generated Response"]
        
        A --> B
        B --> C
        A --> D
        C --> E
        D --> E
        E --> F
        F --> G
    end
```

**Prompt Processing Flow Diagram**

1. User selects a task and provides audio input
2. System selects the appropriate prompt template based on the task
3. Audio is embedded and inserted into the `<SpeechHere>` tag
4. Complete prompt is sent to the SALMONN model
5. Model generates a response according to the prompt instruction

Sources: [prompts/test_prompt.json:1-27](), [prompts/train_prompt.json:1-132]()

## Training vs. Testing Prompts

The system maintains separate sets of prompts for training and testing:

1. **Training Prompts**: Located in `train_prompt.json`, these provide multiple variations of instructions for each task to improve model robustness.

2. **Testing Prompts**: Located in `test_prompt.json`, these provide standardized instructions for consistent evaluation.

For example, the ASR task has 15 prompt variations for training but only one definitive version for testing.

Sources: [prompts/test_prompt.json:2](), [prompts/train_prompt.json:2-18]()

## Extending the Prompting System

To add new tasks or languages to the prompting system:

1. Add new prompt keys and templates to the appropriate JSON files
2. Follow the established format with `<Speech><SpeechHere></Speech>` tags
3. For training prompts, create multiple variations of instructions for better generalization
4. For multilingual support, add appropriate language versions

Sources: [prompts/test_prompt.json:1-27](), [prompts/train_prompt.json:1-132]()

## Relationship to Other Components

The prompting system works in conjunction with other SALMONN components:

```mermaid
graph TD
    subgraph "SALMONN System Components"
        A["SALMONN Model"]
        B["Configuration System"]
        C["Prompting System"]
        D["Web Demo Interface"]
        E["CLI Interface"]
        F["Quality Assessment"]
        
        C -->|"Provides task instructions"| A
        B -->|"Controls model parameters"| A
        A -->|"Generates responses"| D
        A -->|"Generates responses"| E
        C -->|"Provides evaluation templates"| F
        F -->|"Assesses model outputs"| A
    end
```

**SALMONN System Components Diagram**

The prompting system provides the templates that guide the model's behavior, while the Configuration System (see [Configuration System](#3)) controls model parameters and the Inference Interfaces (see [Inference Interfaces](#5)) handle user interaction.

Sources: [prompts/test_prompt.json:1-27](), [prompts/train_prompt.json:1-132](), [quality_assessment/prompts/test_prompts.json:1-9](), [quality_assessment/prompts/train_prompts.json:1-36]()

---

# Page: Inference Interfaces

# Inference Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli_inference.py](cli_inference.py)
- [index.html](index.html)
- [web_demo.py](web_demo.py)

</details>



This page provides an overview of the interfaces available for running inference with the SALMONN (Speech Audio Language Music Open Neural Network) model. SALMONN offers two primary interfaces for inference: a web-based demonstration built with Gradio and a command-line interface for direct interaction. For details on the specific interfaces, see [Web Demo](#5.1) and [CLI Inference](#5.2).

## Common Architecture

Both inference interfaces share the same underlying architecture for loading the model and processing inputs. The following diagram illustrates the shared components and data flow:

```mermaid
flowchart TD
    subgraph "Model Initialization"
        Config["Config Class"] -->|"loads"| ModelConfig["Model Configuration"]
        ModelConfig -->|"initializes"| SALMONN["SALMONN Class"]
        WhisperFeatureExtractor["WhisperFeatureExtractor"] -->|"processes"| AudioInput["Audio Input"]
    end

    subgraph "Inference Process"
        AudioInput -->|"prepare_one_sample()"| ProcessedAudio["Processed Audio Features"]
        UserPrompt["User Prompt"] -->|"format with template"| FormattedPrompt["Formatted Prompt"]
        
        ProcessedAudio --> ModelGenerate["model.generate()"]
        FormattedPrompt --> ModelGenerate
        ModelGenerate -->|"returns"| Response["Generated Text Response"]
    end
```

Sources: [cli_inference.py:37-43](), [web_demo.py:39-45](), [utils.py]()

Both interfaces rely on the following core components:

1. **Configuration Loading**: Using the `Config` class to parse configuration files
2. **Model Initialization**: Creating a `SALMONN` instance using the loaded configuration
3. **Audio Processing**: Using `WhisperFeatureExtractor` to extract features from audio input
4. **Response Generation**: Using the model's `generate()` method with processed audio and formatted prompts

## Web Demo Interface

The web demo provides an interactive user interface built with Gradio, allowing users to upload audio files and chat with the SALMONN model.

```mermaid
flowchart TD
    subgraph "User Interface Components"
        AudioUpload["Audio Upload (gr.Audio)"] -->|"captured in"| Speech["speech variable"]
        TextPrompt["Text Input (gr.Textbox)"] -->|"captured in"| TextInput["text_input variable"]
        GenParams["Generation Parameters\n(Beam Search, Top-p, Temperature)"] -->|"control"| Generation["Generation Process"]
    end

    subgraph "Event Handlers"
        UploadButton["upload_button.click()"] -->|"calls"| UploadSpeech["upload_speech()"]
        TextSubmit["text_input.submit()"] -->|"calls"| GradioAsk["gradio_ask()"]
        GradioAsk -->|"then calls"| GradioAnswer["gradio_answer()"]
    end

    Speech -->|"stored in"| ChatState["chat_state"]
    TextInput -->|"stored in"| ChatState
    
    ChatState -->|"accessed by"| GradioAnswer
    GradioAnswer -->|"calls"| PrepareOneSample["prepare_one_sample()"]
    GradioAnswer -->|"calls"| ModelGenerate["model.generate()"]
    
    ModelGenerate -->|"updates"| Chatbot["Chatbot Interface"]
```

Sources: [web_demo.py:47-167]()

The web demo features:
- Audio upload capability via Gradio's audio component
- Text-based prompting with a chat interface
- Example prompts and audio samples
- Generation parameter controls
- Dynamic UI state management

## CLI Interface

The command-line interface provides a simple text-based interaction for running inference with the SALMONN model.

```mermaid
flowchart TD
    subgraph "CLI Input Capture"
        WavPathInput["input('Your Wav Path:')"] -->|"stores"| WavPath["wav_path variable"]
        PromptInput["input('Your Prompt:')"] -->|"stores"| Prompt["prompt variable"]
    end

    subgraph "Processing Pipeline"
        WavPath -->|"passed to"| PrepareOneSample["prepare_one_sample()"]
        PrepareOneSample -->|"returns"| ProcessedSamples["samples variable"]
        
        Prompt -->|"formatted with"| PromptTemplate["cfg.config.model.prompt_template"]
        PromptTemplate -->|"creates"| FormattedPrompt["formatted prompt list"]
    end

    subgraph "Inference"
        ProcessedSamples -->|"passed to"| ModelGenerate["model.generate()"]
        FormattedPrompt -->|"passed to"| ModelGenerate
        ModelGenerate -->|"returns"| Response["text response"]
    end

    Response -->|"printed to"| Console["Console Output"]
```

Sources: [cli_inference.py:44-61]()

The CLI interface:
- Runs in a continuous loop
- Prompts for audio file paths and text prompts
- Processes inputs and generates responses
- Displays responses directly in the terminal

## Interface Comparison

The following table compares the features and characteristics of both inference interfaces:

| Feature | Web Demo | CLI Interface |
|---------|----------|---------------|
| User Interface | Interactive web GUI | Text-based terminal |
| Audio Input | Upload button with preview | File path input |
| Text Input | Textbox with examples | Plain text input |
| Generation Parameters | Interactive sliders | Fixed in config file |
| Workflow | Chat-like interaction | Single Q&A style |
| Example Content | Included (14 examples) | None provided |
| Error Handling | Graceful UI updates | Debug mode (pdb) |
| Deployment | Served via Gradio | Local execution only |
| Use Case | User-friendly demonstrations | Scripting and testing |

Sources: [web_demo.py](), [cli_inference.py]()

## Running the Inference Interfaces

### Web Demo Startup

To run the web demo:

```bash
python web_demo.py --cfg-path /path/to/config.yaml --device cuda:0 --port 9527
```

This command initializes the model according to the specified configuration and launches a Gradio interface accessible at `http://localhost:9527`. The interface is also shared publicly through Gradio's temporary URL service.

Sources: [web_demo.py:168]()

### CLI Interface Startup

To run the command-line interface:

```bash
python cli_inference.py --cfg-path /path/to/config.yaml --device cuda:0
```

This command initializes the model and starts an interactive loop in the terminal where users can input audio paths and prompts.

Sources: [cli_inference.py:45-61]()

## Implementation Details

Both interfaces follow a similar pattern for model initialization and inference:

1. Parse command-line arguments
2. Load configuration from the specified YAML file
3. Initialize the SALMONN model
4. Load the WhisperFeatureExtractor for audio processing
5. Process user inputs (audio and text)
6. Generate responses using the model
7. Display results to the user

The key difference is in how user inputs are collected and how responses are presented, with the web demo offering a richer, more interactive experience compared to the streamlined CLI approach.

Sources: [web_demo.py:15-45](), [cli_inference.py:15-43]()

---

# Page: Web Demo

# Web Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.html](index.html)
- [web_demo.py](web_demo.py)

</details>



This document describes the SALMONN web demonstration interface, a browser-based front-end that allows users to interact with the SALMONN model by uploading audio files and engaging in a conversational interface to explore the model's speech and audio understanding capabilities. For information about command-line based inference, see [CLI Inference](#5.2).

## System Overview

The SALMONN web demo is a Gradio-based application that provides an intuitive interface for demonstrating the model's ability to understand and respond to queries about audio content. The demo supports uploading audio files, entering text prompts, and viewing model-generated responses in a chat-like interface.

```mermaid
graph TD
    subgraph "Web_Demo_System"
        UI["Gradio Interface"]
        Config["Configuration Loader"]
        AudioProc["WhisperFeatureExtractor"]
    end
    
    subgraph "Core_Components"
        SALMONN["SALMONN Model"]
    end
    
    User(("User")) -- "Upload Audio" --> UI
    User -- "Enter Prompt" --> UI
    
    Config -- "Load Parameters" --> SALMONN
    UI -- "Audio File" --> AudioProc
    AudioProc -- "Processed Features" --> SALMONN
    UI -- "Formatted Prompt" --> SALMONN
    SALMONN -- "Generated Response" --> UI
    UI -- "Display Response" --> User
```

Sources: [web_demo.py:15-46]()

## User Interface Components

The web demo interface consists of the following key components:

| Component | Type | Purpose |
|-----------|------|---------|
| Audio Upload | `gr.Audio` | Accepts audio files for processing |
| Text Input | `gr.Textbox` | Accepts user prompts/questions about the audio |
| Chatbot | `gr.Chatbot` | Displays conversation between user and model |
| Upload Button | `gr.Button` | Initiates chat after uploading audio |
| Restart Button | `gr.Button` | Resets the conversation state |
| Generation Parameters | `gr.Slider` | Controls beam search, top_p, and temperature values |
| Examples | `gr.Examples` | Pre-configured audio samples and prompts |

Sources: [web_demo.py:93-156]()

## User Interaction Flow

The following diagram illustrates the typical flow of user interaction with the web demo:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Gradio UI"
    participant Proc as "Audio Processor"
    participant Model as "SALMONN Model"
    
    User->>UI: Upload audio file
    activate UI
    UI->>UI: Call upload_speech()
    UI->>User: Enable text input
    deactivate UI
    
    User->>UI: Enter text prompt
    activate UI
    UI->>UI: Call gradio_ask()
    UI->>UI: Update chatbot UI
    
    UI->>Proc: Process audio (prepare_one_sample)
    activate Proc
    Proc->>Model: Send processed features
    deactivate Proc
    
    UI->>Model: Send formatted prompt
    activate Model
    Model->>Model: Generate response
    Model->>UI: Return generated text
    deactivate Model
    
    UI->>User: Display response in chatbot
    deactivate UI
    
    User->>UI: Click "Restart"
    activate UI
    UI->>UI: Call gradio_reset()
    UI->>User: Reset interface state
    deactivate UI
```

Sources: [web_demo.py:48-86](), [web_demo.py:158-163]()

## Implementation Details

### Initialization Process

The web demo initializes through the following steps:

1. Parse command-line arguments including configuration file path
2. Load model configuration using the Config class
3. Initialize the SALMONN model with the loaded configuration
4. Set up the WhisperFeatureExtractor for audio preprocessing
5. Create the Gradio UI components

Sources: [web_demo.py:26-46](), [web_demo.py:93-156]()

### Key Functions

The web demo relies on these core functions for handling user interactions:

1. **gradio_reset**: Resets the conversation state and UI
```python
def gradio_reset(chat_state):
    chat_state = []
    return (None,
            gr.update(value=None, interactive=True),
            gr.update(placeholder='Please upload your wav first', interactive=False),
            gr.update(value="Upload & Start Chat", interactive=True),
            chat_state)
```

2. **upload_speech**: Processes uploaded audio and prepares for chat
```python
def upload_speech(gr_speech, text_input, chat_state):
    if gr_speech is None:
        return None, None, gr.update(interactive=True), chat_state, None
    chat_state.append(gr_speech)
    return (gr.update(interactive=False),
            gr.update(interactive=True, placeholder='Type and press Enter'),
            gr.update(value="Start Chatting", interactive=False),
            chat_state)
```

3. **gradio_ask**: Captures user queries and updates chat state
4. **gradio_answer**: Processes the audio with user's question and generates a response

Sources: [web_demo.py:48-76]()

### Model Inference Process

The model inference process follows these steps:

```mermaid
graph TD
    A["Audio File"] --> B["prepare_one_sample()"]
    B --> C["WhisperFeatureExtractor"]
    
    D["User Prompt"] --> E["Apply Prompt Template"]
    
    C -- "Processed Features" --> F["model.generate()"]
    E -- "Formatted Prompt" --> F
    
    G["Generation Config"] --> F
    
    F -- "Generated Text" --> H["Update Chatbot UI"]
```

Sources: [web_demo.py:76-86]()

## Example Capabilities

The web demo includes several examples that showcase SALMONN's audio understanding capabilities:

| Category | Example Prompts |
|----------|----------------|
| Transcription | "Recognize the speech and give me the transcription." |
| Audio Description | "Please describe the audio." |
| Event Recognition | "Please list each event in the audio in order." |
| Emotion Analysis | "Describe the emotion of the speaker." |
| Music Understanding | "Please describe the music in detail." |
| Content Creation | "Based on the audio, write a story in detail." |

Sources: [web_demo.py:138-156]()

## Configuration

The web demo accepts the following command-line arguments:

| Argument | Description | Default |
|----------|-------------|---------|
| `--cfg-path` | Path to configuration file | Required |
| `--device` | Computing device to use | "cuda:0" |
| `--port` | Server port for the web interface | 9527 |
| `--options` | Override configuration settings | None |

Sources: [web_demo.py:26-36]()

## Launching the Demo

The web demo is launched with:

```python
demo.launch(share=True, server_port=int(args.port))
```

This creates a publicly accessible URL using Gradio's sharing feature.

Sources: [web_demo.py:168]()

## Relationship to Other Components

The web demo is a front-end interface that relies on several core components of the SALMONN system:

1. The **SALMONN model** ([Model Architecture](#2)) for audio understanding and response generation
2. The **Configuration System** ([Configuration System](#3)) for model parameters and settings
3. The **Prompting System** ([Prompting System](#4)) for formatting user queries

The web demo represents one of the primary inference interfaces for SALMONN, alongside the command-line interface.

---

# Page: CLI Inference

# CLI Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli_inference.py](cli_inference.py)

</details>



This document describes the command-line interface (CLI) for running inference with the SALMONN (Speech Audio Language Music Open Neural Network) model. The CLI provides a straightforward terminal-based interface for interacting with SALMONN, allowing users to process audio files and receive text responses based on input prompts.

For information about the web-based interface, see [Web Demo](#5.1).

## Overview

The CLI Inference interface enables users to:
- Load and run the SALMONN model from a specified configuration
- Process audio files using the configured model
- Provide textual prompts to guide the model's response
- Receive generated text outputs in the terminal
- Run inference continuously in an interactive loop

```mermaid
flowchart TD
    A["CLI Arguments"] --> B["Config Loading"]
    B --> C["Model Initialization"]
    C --> D["Interactive Loop"]
    
    subgraph "Interactive Loop"
        E["Audio Path Input"] --> G
        F["Text Prompt Input"] --> G
        G["Prepare Sample"] --> H["Model Inference"]
        H --> I["Display Output"]
        I --> E
    end
    
    classDef process rect
    class A,B,C,D,E,F,G,H,I process
```

Sources: [cli_inference.py:25-61]()

## Setup and Configuration

The CLI interface requires a configuration file that specifies model parameters and generation settings. The interface is initialized through command-line arguments.

### Command Line Arguments

```mermaid
graph LR
    A["cli_inference.py"] --> B["ArgumentParser"]
    B --> C["--cfg-path"]
    B --> D["--device"]
    B --> E["--options"]
    
    C --> F["Configuration File"]
    D --> G["GPU/CPU Selection"]
    E --> H["Config Overrides"]
```

The CLI accepts the following arguments:

| Argument | Type | Required | Default | Description |
|----------|------|----------|---------|-------------|
| `--cfg-path` | string | Yes | - | Path to the configuration file |
| `--device` | string | No | "cuda:0" | Device to run inference on (e.g., "cuda:0", "cpu") |
| `--options` | list | No | - | Key-value pairs to override configuration settings |

Sources: [cli_inference.py:25-36]()

### Configuration Loading

The configuration file is loaded using the `Config` class. The loaded configuration contains all necessary parameters for model initialization and inference.

```mermaid
flowchart LR
    A["ArgumentParser"] --> B["Config Class"]
    B --> C["Model Configuration"]
    B --> D["Generation Configuration"]
    
    C --> E["SALMONN.from_config()"]
    E --> F["Initialized Model"]
    
    D --> G["model.generate()"]
```

Sources: [cli_inference.py:37-41]()

## Usage Process

The CLI interface operates in an interactive loop, allowing users to process multiple audio files without restarting the program.

### Input Collection

During each iteration of the loop, the user is prompted to provide:
1. Path to an audio file (WAV format)
2. Text prompt to guide the model's response

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant Model as "SALMONN Model"
    
    CLI->>User: "Your Wav Path:"
    User->>CLI: Input wav_path
    CLI->>User: "Your Prompt:"
    User->>CLI: Input prompt
    
    CLI->>Model: prepare_one_sample(wav_path)
    CLI->>Model: format prompt with template
    Model->>CLI: Generated response
    CLI->>User: Display output
```

Sources: [cli_inference.py:45-59]()

### Audio Processing

The audio input is processed using the `WhisperFeatureExtractor` which prepares the audio for the model. The prepared sample is then combined with the formatted prompt to guide the model's response.

```mermaid
flowchart TD
    A["Audio File Path"] --> B["prepare_one_sample()"]
    C["WhisperFeatureExtractor"] --> B
    
    D["User Prompt"] --> E["Format with Template"]
    
    B --> F["model.generate()"]
    E --> F
    
    F --> G["Generated Text Output"]
```

Sources: [cli_inference.py:43-58]()

## Implementation Details

### Model Initialization

The SALMONN model is initialized from the configuration using the `from_config` class method. The model is then moved to the specified device (CPU or GPU) and set to evaluation mode.

```python
model = SALMONN.from_config(cfg.config.model)
model.to(args.device)
model.eval()
```

Sources: [cli_inference.py:39-41]()

### Prompt Formatting

User prompts are formatted using a template specified in the configuration file. The template includes special tokens that help the model understand the input type:

```python
prompt = [
    cfg.config.model.prompt_template.format("<Speech><SpeechHere></Speech> " + prompt.strip())
]
```

This formatting is crucial for the model to correctly interpret the audio content and the user's instructions.

Sources: [cli_inference.py:52-54]()

### Inference Process

The generation process uses mixed precision computation with torch.float16 for improved performance on compatible CUDA devices:

```python
with torch.cuda.amp.autocast(dtype=torch.float16):
    print(model.generate(samples, cfg.config.generate, prompts=prompt)[0])
```

The `generate` method takes the prepared audio samples, generation configuration, and formatted prompts to produce the text response.

Sources: [cli_inference.py:57-58]()

## Error Handling

The CLI interface includes basic error handling. When an exception occurs during processing, the error is printed to the console, and a debugging session is initiated using Python's built-in debugger (pdb).

```mermaid
flowchart TD
    A["Interactive Loop"] --> B{"Try Block"}
    B -->|Success| C["Display Output"]
    B -->|Error| D["Print Exception"]
    D --> E["Launch Debugger (pdb)"]
    C --> A
    E --> A
```

Sources: [cli_inference.py:60-62]()

## Complete Workflow

The following diagram illustrates the complete workflow of the CLI Inference system:

```mermaid
flowchart TD
    A["Start CLI Inference"] --> B["Parse Command Line Arguments"]
    B --> C["Load Configuration"]
    C --> D["Initialize SALMONN Model"]
    D --> E["Load WhisperFeatureExtractor"]
    
    E --> F["Start Interactive Loop"]
    
    subgraph "Interactive Loop"
        F --> G["Request Audio Path"]
        G --> H["Request Text Prompt"]
        H --> I["Process Audio with WhisperFeatureExtractor"]
        I --> J["Format Prompt with Template"]
        J --> K["Run Model Generation"]
        K --> L["Display Output"]
        L --> G
    end
    
    F -->|Exit| M["End CLI Inference"]
```

The CLI Inference system provides a simple yet effective way to interact with the SALMONN model directly from the command line, making it useful for batch processing, testing, and integration into other systems.

Sources: [cli_inference.py:15-62]()

---

# Page: Quality Assessment

# Quality Assessment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quality_assessment/data_scripts/generate_bvcc_data.py](quality_assessment/data_scripts/generate_bvcc_data.py)
- [quality_assessment/data_scripts/generate_nisqa_data.py](quality_assessment/data_scripts/generate_nisqa_data.py)
- [quality_assessment/data_scripts/generate_somos_data.py](quality_assessment/data_scripts/generate_somos_data.py)
- [quality_assessment/data_scripts/generate_voxsim_data.py](quality_assessment/data_scripts/generate_voxsim_data.py)
- [quality_assessment/prompts/test_prompts.json](quality_assessment/prompts/test_prompts.json)
- [quality_assessment/prompts/train_prompts.json](quality_assessment/prompts/train_prompts.json)

</details>



## Purpose and Scope

The Quality Assessment system in SALMONN evaluates the model's ability to accurately assess speech and audio quality, serving as both an evaluation benchmark and a demonstration of SALMONN's audio understanding capabilities. This system provides standardized methods to measure the model's performance on Mean Opinion Score (MOS) evaluations, speaker similarity assessments, and comparative (AB) testing of speech samples.

For information about benchmarking video-audio understanding capabilities, see [SAVEBench](#7).

Sources: [quality_assessment/data_scripts/generate_nisqa_data.py](), [quality_assessment/data_scripts/generate_bvcc_data.py](), [quality_assessment/data_scripts/generate_somos_data.py](), [quality_assessment/data_scripts/generate_voxsim_data.py](), [quality_assessment/prompts/test_prompts.json](), [quality_assessment/prompts/train_prompts.json]()

## System Overview

The Quality Assessment framework consists of dataset preparation scripts and specialized prompting templates that enable SALMONN to perform various speech quality evaluation tasks.

### Quality Assessment Framework Architecture

```mermaid
flowchart TD
    subgraph "Quality Assessment System"
        subgraph "Dataset Generation"
            nisqa["generate_nisqa_data.py"]
            bvcc["generate_bvcc_data.py"]
            somos["generate_somos_data.py"]
            voxsim["generate_voxsim_data.py"]
        end

        subgraph "Prompt Templates"
            test["test_prompts.json"]
            train["train_prompts.json"]
        end

        subgraph "Evaluation Tasks"
            mos["MOS Evaluation"]
            spk["Speaker Similarity"]
            ab["AB Testing"]
        end

        nisqa --> mos
        bvcc --> mos
        somos --> mos
        somos --> ab
        voxsim --> spk

        test --> mos
        test --> spk
        test --> ab
        train --> mos
        train --> spk
        train --> ab
    end

    SALMONN["SALMONN Model"] --- "Quality Assessment System"
```

Sources: [quality_assessment/data_scripts/generate_nisqa_data.py](), [quality_assessment/data_scripts/generate_bvcc_data.py](), [quality_assessment/data_scripts/generate_somos_data.py](), [quality_assessment/data_scripts/generate_voxsim_data.py](), [quality_assessment/prompts/test_prompts.json](), [quality_assessment/prompts/train_prompts.json]()

## Evaluation Tasks

The Quality Assessment system supports three main types of evaluation tasks:

### MOS Evaluation

Mean Opinion Score (MOS) evaluation tasks measure the model's ability to assess the overall quality of speech samples on a scale (typically 1-5), mirroring human subjective quality ratings.

```mermaid
graph TD
    subgraph "MOS Evaluation Tasks"
        A["mos_evaluation_description"] --> D["Descriptive Quality Assessment"]
        B["mos_evaluation_onlyscore"] --> E["Numeric Score Only"]
        C["Dataset-specific MOS"] --> F["NISQA standards"]
        C --> G["SOMOS standards"]
        C --> H["BVCC standards"]
    end
```

Types of MOS evaluations:
- **Descriptive evaluation**: Provides natural language descriptions of speech quality aspects
- **Score-only evaluation**: Outputs only a numeric quality score
- **Dataset-specific evaluations**: Evaluations tailored to specific dataset standards (NISQA, SOMOS, BVCC)

Sources: [quality_assessment/prompts/test_prompts.json:2-8](), [quality_assessment/prompts/train_prompts.json:2-26]()

### Speaker Similarity Evaluation

Speaker similarity evaluation measures the model's ability to compare voice characteristics between two speakers and determine their similarity level.

```mermaid
graph LR
    A["spk_evaluation_onlyscore"] --> B["VoxSim Dataset"]
    B --> C["Speaker Similarity Score"]
```

Sources: [quality_assessment/data_scripts/generate_voxsim_data.py](), [quality_assessment/prompts/test_prompts.json:5](), [quality_assessment/prompts/train_prompts.json:33-35]()

### AB Testing

AB testing evaluates the model's ability to compare two speech samples and determine which one has better quality.

```mermaid
graph LR
    A["mos_ABtest"] --> B["SOMOS Dataset"]
    B --> C["Comparative Quality Assessment"]
```

Sources: [quality_assessment/data_scripts/generate_somos_data.py:15-76](), [quality_assessment/prompts/test_prompts.json:5](), [quality_assessment/prompts/train_prompts.json:27-32]()

## Prompt Templates

The Quality Assessment system relies on specialized prompt templates to instruct the model on how to perform each evaluation task.

### Test Prompts

Test prompts are concise instructions used during evaluation to direct the model to perform specific quality assessment tasks.

Example test prompts:
- MOS Description: `<Speech><SpeechHere></Speech> Please evaluate the quality of the speech sample.`
- Speaker Similarity: `<Speech><SpeechHere></Speech> Please give a score of the speaker similarity of the voices in the audio.`

Sources: [quality_assessment/prompts/test_prompts.json]()

### Training Prompts

Training prompts provide a variety of instruction phrasings for each task type to improve the model's generalization capabilities.

Example training prompts for MOS evaluation:
```
[
    "<Speech><SpeechHere></Speech> Please evaluate the quality of the speech sample.",
    "<Speech><SpeechHere></Speech> Could you please evaluate the quality of this speech sample?",
    "<Speech><SpeechHere></Speech> Give me an assessment of the quality of this speech sample."
]
```

Sources: [quality_assessment/prompts/train_prompts.json]()

## Dataset Generation

The Quality Assessment system includes scripts for generating evaluation data from four primary datasets: NISQA, BVCC, SOMOS, and VoxCeleb (for speaker similarity).

### Dataset Generation Process

```mermaid
flowchart TD
    subgraph "Dataset Generation Process"
        input["Input Datasets"] --> scripts["Data Generation Scripts"]
        scripts --> output["JSON Annotation Files"]
        scripts --> tasks["Task Assignment"]
        tasks --> prompts["Prompt Selection"]
        output --> evaluation["Evaluation Data"]
    end
    
    subgraph "Input Datasets"
        nisqa_data["NISQA Dataset"]
        bvcc_data["BVCC Dataset"]
        somos_data["SOMOS Dataset"]
        voxceleb_data["VoxCeleb Dataset"]
    end
    
    subgraph "Data Generation Scripts"
        gen_nisqa["generate_nisqa_data.py"]
        gen_bvcc["generate_bvcc_data.py"]
        gen_somos["generate_somos_data.py"]
        gen_voxsim["generate_voxsim_data.py"]
    end
    
    nisqa_data --> gen_nisqa
    bvcc_data --> gen_bvcc
    somos_data --> gen_somos
    voxceleb_data --> gen_voxsim
```

Sources: [quality_assessment/data_scripts/generate_nisqa_data.py](), [quality_assessment/data_scripts/generate_bvcc_data.py](), [quality_assessment/data_scripts/generate_somos_data.py](), [quality_assessment/data_scripts/generate_voxsim_data.py]()

## Dataset Details

### NISQA Dataset

The NISQA (Non-Intrusive Speech Quality Assessment) dataset is used for comprehensive speech quality evaluation, including multiple quality dimensions:

- Background noise assessment
- Coloration (spectral distortion)
- Discontinuity assessment
- Overall quality evaluation

The data generation script ([generate_nisqa_data.py]()) creates two types of evaluation data:
1. Description-based assessments with natural language descriptions of quality aspects
2. Score-only assessments with just numeric quality ratings

Example templates used for natural language description:
- Coloration/Distortion: "The speech sample is {very/fairly/somewhat/slightly/not} distorted and {discontinuous/smooth/fluent}."
- Noise: "The background noise is {very intrusive/somewhat intrusive/noticeable but not intrusive/slightly noticeable/not noticeable}."
- Overall: "The overall quality of the speech sample is {bad/poor/fair/good/excellent}."

Sources: [quality_assessment/data_scripts/generate_nisqa_data.py]()

### BVCC Dataset

The BVCC (ByteVoice Corpus Collection) dataset is used for MOS evaluations, focused solely on score-only assessments.

The data generation script ([generate_bvcc_data.py]()) creates JSON annotation files with paths to audio samples and corresponding quality scores.

Sources: [quality_assessment/data_scripts/generate_bvcc_data.py]()

### SOMOS Dataset

The SOMOS (Speech Overall MOS) dataset is used for two types of evaluations:
1. Score-only MOS evaluations
2. AB testing (comparative quality assessments)

For AB testing, the script pairs speech samples with different quality levels and generates prompts asking which sample has better quality.

Example AB test response templates:
- "The first is better."
- "The latter is better."
- "It's a tie."

Sources: [quality_assessment/data_scripts/generate_somos_data.py]()

### VoxSim Dataset

The VoxSim dataset, derived from VoxCeleb, is used for speaker similarity evaluations. The data generation script ([generate_voxsim_data.py]()) creates pairs of speech samples from the same or different speakers and assigns similarity scores.

Sources: [quality_assessment/data_scripts/generate_voxsim_data.py]()

## Data Format

All dataset generation scripts produce JSON annotation files with a common structure:

```json
{
  "annotation": [
    {
      "path": "/path/to/audio/file.wav",
      "task": "task_type",
      "text": "expected response",
      "expand_wav": ["/path/to/second/audio.wav"]  // for tasks requiring multiple audio files
    }
  ]
}
```

The `task` field specifies the evaluation type (e.g., `mos_evaluation_description`, `spk_evaluation_onlyscore`, `mos_ABtest`), which corresponds to the prompt templates defined in the test and training prompt files.

Sources: [quality_assessment/data_scripts/generate_nisqa_data.py:31-44](), [quality_assessment/data_scripts/generate_bvcc_data.py:11-29](), [quality_assessment/data_scripts/generate_somos_data.py:78-98](), [quality_assessment/data_scripts/generate_voxsim_data.py:10-36]()

## Integration with SALMONN

### Quality Assessment Evaluation Flow

```mermaid
sequenceDiagram
    participant Audio as "Audio Sample(s)"
    participant SALMONN as "SALMONN Model"
    participant Prompt as "Quality Assessment Prompt"
    participant Response as "Quality Assessment Response"
    
    Audio->>SALMONN: Input audio sample(s)
    Prompt->>SALMONN: Task-specific prompt
    SALMONN->>Response: Generate quality assessment
    Note over Response: Score or comparative judgment
```

The quality assessment evaluation workflow:
1. One or more audio samples are provided to the SALMONN model
2. A task-specific prompt template instructs the model on what type of quality assessment to perform
3. The model generates a response containing either a quality score or a comparative judgment
4. This response is compared against the expected output (ground truth) for evaluation

Sources: [quality_assessment/prompts/test_prompts.json](), [quality_assessment/prompts/train_prompts.json]()

## Conclusion

The Quality Assessment system provides a comprehensive framework for evaluating SALMONN's ability to understand and assess speech quality, matching human perceptual judgments. By leveraging multiple datasets and evaluation tasks, it enables thorough benchmarking of the model's audio processing capabilities across different dimensions of speech quality.

---

# Page: SAVEBench

# SAVEBench

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [video_salmonn/SAVEBench/README](video_salmonn/SAVEBench/README)
- [video_salmonn/SAVEBench/audiovisualmatching_combined.json](video_salmonn/SAVEBench/audiovisualmatching_combined.json)
- [video_salmonn/SAVEBench/avsd_textformat_subset.json](video_salmonn/SAVEBench/avsd_textformat_subset.json)
- [video_salmonn/SAVEBench/ego4d_qa.json](video_salmonn/SAVEBench/ego4d_qa.json)
- [video_salmonn/SAVEBench/flickr30k_captions.json](video_salmonn/SAVEBench/flickr30k_captions.json)
- [video_salmonn/SAVEBench/how2_test.json](video_salmonn/SAVEBench/how2_test.json)
- [video_salmonn/SAVEBench/nextqa_test.json](video_salmonn/SAVEBench/nextqa_test.json)
- [video_salmonn/SAVEBench/presentation_qa.json](video_salmonn/SAVEBench/presentation_qa.json)
- [video_salmonn/SAVEBench/testdata_formatted.json](video_salmonn/SAVEBench/testdata_formatted.json)
- [video_salmonn/SAVEBench/testdev_balanced_questions_with_images.json](video_salmonn/SAVEBench/testdev_balanced_questions_with_images.json)
- [video_salmonn/SAVEBench/textvqa.json](video_salmonn/SAVEBench/textvqa.json)

</details>



SAVEBench is an evaluation suite for assessing audio-visual understanding capabilities in the SALMONN (Speech Audio Language Music Open Neural Network) system. It provides a comprehensive collection of benchmark tasks designed to evaluate how well the model can understand, interpret, and respond to multimodal inputs comprising audio, video, images, and text.

## Overview

SAVEBench provides a standardized way to evaluate Video SALMONN's performance across multiple audio-visual tasks. The benchmark is structured to test a wide range of capabilities through diverse datasets covering different aspects of multimodal understanding.

```mermaid
graph TB
    subgraph "SAVEBench"
        AVM["Audio-Visual Matching"]
        AVQA["Audio-Visual Question Answering"]
        IMG["Image Understanding Tasks"]
        AUD["Audio Understanding Tasks"]
        VQA["Video Question Answering"]
    end
    
    AVM --- |"Tests correspondence<br>between audio and video"| MATCH["audiovisualmatching_combined.json"]
    AVQA --- |"Audio-visual dialogue<br>understanding"| AVSD["avsd_textformat_subset.json"]
    AVQA --- |"Real-world video QA"| EGO["ego4d_qa.json"]
    AVQA --- |"Academic presentations"| PRES["presentation_qa.json"]
    IMG --- |"Image captioning"| FLICK["flickr30k_captions.json"]
    IMG --- |"Text in images"| TVQA["textvqa.json"]
    IMG --- |"General questions<br>about images"| GQA["testdev_balanced_questions_with_images.json"]
    AUD --- |"Sound source<br>identification"| SOUND["testdata_formatted.json"]
    VQA --- |"Next-generation<br>video QA"| NEXT["nextqa_test.json"]
    VQA --- |"Transcription QA"| HOW2["how2_test.json"]
```

Sources: [video_salmonn/SAVEBench/README]()

## Benchmark Tasks

SAVEBench encompasses the following benchmark tasks, each designed to test specific aspects of audio-visual understanding:

### 1. Audio-Visual Matching (AVM)

Evaluates the model's ability to determine if audio and visual content correspond to each other. The task requires understanding both audio and visual modalities to judge if they're compatible.

**Example Format:**
```json
{
    "image": ["path/to/video.mp4", "path/to/audio.wav"],
    "question": "Is the audio compatible with the video?",
    "answer": "Yes",
    "text": "The source of this sound in this scene is people belly laughing."
}
```

Sources: [video_salmonn/SAVEBench/audiovisualmatching_combined.json]()

### 2. Audio-Visual Sound Source Detection (AVSSD)

Tests the model's ability to identify the source of sounds in a given video scene.

**Example Format:**
```json
{
    "image": ["path/to/video.mp4", "path/to/audio.wav"],
    "question": "What is the source of the sound?",
    "answer": "The source of this sound in this scene is train whistling."
}
```

Sources: [video_salmonn/SAVEBench/testdata_formatted.json]()

### 3. Video Question Answering

Evaluates the model's ability to answer questions about video content, including understanding actions, objects, and events depicted in the videos.

**Example Format:**
```json
{
    "image": "1001/2579825280.mp4",
    "question": "why do the ladies take precaution while crossing from one end to the other",
    "answer": "walking on single plank bridge",
    "answer_candidates": [
        "trying out poses",
        "walking on single plank bridge",
        "posing for photograph",
        "protect the kids",
        "carry bikes"
    ]
}
```

Sources: [video_salmonn/SAVEBench/nextqa_test.json]()

### 4. Image Captioning and Visual Understanding

Tests the model's ability to generate textual descriptions of images and answer questions about visual content.

**Example Format:**
```json
{
    "image": "flickr30k/Images/1011572216.jpg",
    "question": "Write a short description about this image.",
    "answer": [
        "bride and groom walking side by side out of focus on pathway next to brick building",
        "A beautiful bride walking on a sidewalk with her new husband",
        "A recently married couple pose for the camera",
        "A groom and bride are standing arm in arm",
        "A couple getting married"
    ]
}
```

Sources: [video_salmonn/SAVEBench/flickr30k_captions.json]()

### 5. Audio-Visual Question Answering

Evaluates the model's ability to answer questions that require understanding both audio and visual content in videos.

#### 5.1 Ego4D-QA

Focuses on questions about first-person videos capturing everyday activities.

**Example Format:**
```json
{
    "image_name": [
        "14e96091-4011-4557-95b3-a195fb5c39d8__2.mp4",
        "14e96091-4011-4557-95b3-a195fb5c39d8__2.wav"
    ],
    "answer_candidates": [
        "A person talks to another individual.",
        "A person folds their hands together.",
        "A person operates a tablet.",
        "A person types with both hands.",
        "A person observes a man."
    ],
    "answer": "A person operates a tablet.",
    "question": "What action is performed by the same individual both before and after a conversation takes place?",
    "duration": [500.8864412879968, 519.1272512879968]
}
```

Sources: [video_salmonn/SAVEBench/ego4d_qa.json]()

#### 5.2 Presentation-QA

Focuses on questions about academic presentations, requiring understanding of both visual slides and spoken content.

**Example Format:**
```json
{
    "image_name": [
        "NIH-F1E8F/raw/NIH-F1E8F_729.86_755.04.mp4",
        "NIH-F1E8F/raw/NIH-F1E8F_729.86_755.04.wav"
    ],
    "question": "What was the outcome of the trial involving Aleglitazar in heart failure patients?",
    "answer": "The trial was stopped due to increased hospitalizations for heart failure.",
    "answer_candidates": [
        "Aleglitazar significantly reduced hospitalization for heart failure.",
        "The trial was stopped due to a lack of participants.",
        "Aleglitazar was found to be effective with no adverse events.",
        "The trial was stopped due to increased hospitalizations for heart failure.",
        "Aleglitazar was not tested on heart failure patients."
    ]
}
```

Sources: [video_salmonn/SAVEBench/presentation_qa.json]()

### 6. Speech Transcription and Understanding

Tests the model's ability to accurately transcribe spoken content from videos.

**Example Format:**
```json
{
    "image": [
        "-fZc293MpJk_3.33_3.68.mp4",
        "-fZc293MpJk_3.33_3.68.wav"
    ],
    "question": "Can you transcribe the speech into text, paying attention to the video?",
    "answer": "Hi!"
}
```

Sources: [video_salmonn/SAVEBench/how2_test.json]()

### 7. Text-in-Visual Question Answering

Evaluates the model's ability to read and answer questions about text appearing in images.

**Example Format:**
```json
{
    "dataset": "textvqa",
    "image": "003a8ae2ef43b901.jpg",
    "question": "what is the brand of this camera?",
    "answer": [
        "nous les gosses",
        "dakota",
        "clos culombu",
        "dakota digital",
        "dakota",
        "dakota",
        "dakota digital",
        "dakota digital",
        "dakota",
        "dakota"
    ]
}
```

Sources: [video_salmonn/SAVEBench/textvqa.json]()

## Integration with SALMONN System

SAVEBench is specifically designed to evaluate the Video SALMONN extension of the base SALMONN model. It serves as a comprehensive benchmarking tool to assess the model's performance across various audio-visual understanding tasks.

```mermaid
flowchart TD
    subgraph "SALMONN System"
        BASE["SALMONN Base Model"]
        VID["Video SALMONN Extension"]
        CONF["Configuration System"]
    end
    
    subgraph "Evaluation Systems"
        SAVEB["SAVEBench"]
        QA["Quality Assessment"]
    end
    
    subgraph "SAVEBench Tasks"
        AVM["Audio-Visual Matching"]
        AVSSD["Audio-Visual Sound Source Detection"]
        VQA["Video Question Answering"]
        IC["Image Captioning"]
        AVQA["Audio-Visual Question Answering"]
        ST["Speech Transcription"]
        TVQA["Text-Visual QA"]
    end
    
    BASE --> QA
    VID --> SAVEB
    CONF --> VID
    
    SAVEB --> AVM
    SAVEB --> AVSSD
    SAVEB --> VQA
    SAVEB --> IC
    SAVEB --> AVQA
    SAVEB --> ST
    SAVEB --> TVQA
    
    RESULTS["Performance Metrics"] <-- "Evaluation Results" --- AVM
    RESULTS <-- "Evaluation Results" --- AVSSD
    RESULTS <-- "Evaluation Results" --- VQA
    RESULTS <-- "Evaluation Results" --- IC
    RESULTS <-- "Evaluation Results" --- AVQA
    RESULTS <-- "Evaluation Results" --- ST
    RESULTS <-- "Evaluation Results" --- TVQA
```

Sources: [video_salmonn/SAVEBench/README]()

## Data Organization

SAVEBench organizes its data across multiple modalities:

### Audio Datasets
- LibriSpeech test clean full set
- Audio caps test full set

### Video Datasets
- NExTQA test set

### Image Datasets
- Flickr30k (standard 1k test set)
- TextVQA
- GQA (testdev balanced questions)

### Audio-Visual Datasets
- How2 test set
- Audio-Visual Sound Source Detection (AVSSD)
- Audio Visual Matching (AVM)
- Ego4D-QA
- Presentation-QA

## Benchmark Workflow

The typical workflow for using SAVEBench to evaluate Video SALMONN involves:

1. Loading the benchmark datasets
2. Running the Video SALMONN model on each task's inputs
3. Comparing model outputs against ground truth answers
4. Calculating task-specific performance metrics
5. Aggregating results across tasks to provide an overall assessment

```mermaid
sequenceDiagram
    participant U as User
    participant S as Video SALMONN
    participant B as SAVEBench
    participant D as Benchmark Datasets
    
    U->>S: Initialize model
    U->>B: Start evaluation
    B->>D: Load benchmark tasks
    
    loop For each task
        B->>D: Load next example
        D-->>B: Return input data
        B->>S: Process input (audio/video/image)
        S-->>B: Return model prediction
        B->>B: Compare with ground truth
    end
    
    B->>B: Calculate metrics
    B-->>U: Return evaluation results
```

Sources: [video_salmonn/SAVEBench/README](), [video_salmonn/SAVEBench/audiovisualmatching_combined.json](), [video_salmonn/SAVEBench/ego4d_qa.json]()

## Task Formats

The table below summarizes the different task formats in SAVEBench:

| Task | Input | Output | Dataset Files |
|------|-------|--------|--------------|
| Audio-Visual Matching | Video + Audio | Yes/No + Explanation | audiovisualmatching_combined.json |
| Sound Source Detection | Video + Audio | Text description | testdata_formatted.json |
| Video QA | Video | Multiple-choice answer | nextqa_test.json |
| Image Captioning | Image | Text description | flickr30k_captions.json |
| Text-Visual QA | Image | Text answer about visible text | textvqa.json |
| Ego4D-QA | Video + Audio | Multiple-choice answer | ego4d_qa.json |
| Presentation-QA | Video + Audio | Multiple-choice answer | presentation_qa.json |
| Speech Transcription | Video + Audio | Text transcription | how2_test.json |
| Visual QA | Image | Text answer | testdev_balanced_questions_with_images.json |

Sources: [video_salmonn/SAVEBench/README]()

## Summary

SAVEBench provides a comprehensive evaluation framework for assessing the multimodal understanding capabilities of the Video SALMONN model. Through its diverse set of tasks spanning audio, visual, and audio-visual understanding, it enables rigorous benchmarking of the model's performance across different aspects of multimodal comprehension. This structured evaluation approach helps identify strengths and weaknesses in the model's abilities to process and understand different modalities and their combinations.

---

# Page: Licensing and Contribution

# Licensing and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This document details the licensing terms that govern the SALMONN (Speech Audio Language Music Open Neural Network) project and provides guidelines for contributing to the codebase. For information about the system architecture and components, see [Overview](#1).

## License Overview

SALMONN is licensed under the Apache License, Version 2.0 (the "License"), a permissive free software license written by the Apache Software Foundation.

### License Terms

The project's license grants users the following permissions, subject to certain conditions:

- **Reproduce and distribute**: You may reproduce and distribute copies of the Work or Derivative Works
- **Create derivative works**: You may prepare Derivative Works based on SALMONN
- **Use commercially**: The license allows for commercial use of the software
- **Sublicense**: You may grant sublicenses to others

### License Conditions

When using, modifying, or distributing SALMONN, you must:

1. Include a copy of the License with any distribution
2. Add prominent notices to modified files indicating changes
3. Retain all copyright, patent, trademark, and attribution notices from source code
4. Not use the names, trademarks, or service marks of the Licensor except as required for reasonable and customary use

### Copyright Attribution

The copyright for SALMONN is held by Tsinghua University as specified in the license file.

Sources: [LICENSE:189-201]()

## Contribution Process

Contributing to SALMONN involves the following process:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Setup Development Environment"]
    B --> C["Make Changes"]
    C --> D["Run Tests"]
    D --> E["Submit Pull Request"]
    E --> F["Code Review"]
    F --> G["Address Feedback"]
    G --> H["PR Merged"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
```

### Development Environment Setup

To contribute to SALMONN, you should first set up your development environment:

1. Fork the repository at https://github.com/bytedance/SALMONN
2. Clone your fork to your local machine
3. Install dependencies as specified in the project documentation
4. Create a new branch for your feature or bug fix

### Code Contribution Guidelines

When contributing code to SALMONN, please follow these guidelines:

1. **Code Style**: Maintain consistent code style with the existing codebase
2. **Documentation**: Add appropriate documentation for new code
3. **Testing**: Include tests for new features and ensure all tests pass
4. **Commit Messages**: Write clear, descriptive commit messages
5. **Python Conventions**: Follow standard Python conventions and PEP 8 guidelines

### File Management

The project uses standard Git file management conventions as specified in the `.gitignore` and `.gitattributes` files. Notable aspects include:

- Python-specific ignores (bytecode files, build directories)
- Environment-specific files (.env, venv/)
- OS-specific files (.DS_Store)
- Line ending normalization rules for cross-platform compatibility

Sources: [.gitignore:1-168](), [.gitattributes:1-45]()

## License Implications for Contributions

```mermaid
graph LR
    A["Contributor"] -->|"Submits Code"| B["Contribution"]
    B -->|"Section 5 of License"| C["Licensed under\nApache 2.0"]
    C -->|"Incorporated into"| D["SALMONN\nProject"]
    E["Apache\nLicense 2.0"] -->|"Governs"| D
    E -->|"Terms apply to"| B
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

### Contribution License Terms

According to Section 5 of the Apache License 2.0, any contribution intentionally submitted for inclusion in the SALMONN project is subject to the terms of the same license, without additional terms or conditions, unless explicitly stated otherwise.

This means:

1. By submitting a contribution, you agree to license it under the Apache License 2.0
2. Your contributions become part of the codebase and are subject to the same license terms
3. You retain copyright of your contributions, but grant the project the rights specified in the license

Sources: [LICENSE:130-137]()

### Intellectual Property Rights

When contributing to SALMONN:

1. You should only submit code that you have the right to contribute
2. Do not submit code that infringes on others' intellectual property rights
3. Be aware that your contributions may be used by others as permitted by the Apache License 2.0

## Relationship Between Code Components and License

```mermaid
graph TD
    A["SALMONN Repository"] -->|"Licensed under"| B["Apache License 2.0"]
    A --> C["Core Model Components"]
    A --> D["Evaluation Systems"]
    A --> E["User Interfaces"]
    C --> F["SALMONN Model"]
    C --> G["Video SALMONN"]
    D --> H["Quality Assessment"]
    D --> I["SAVEBench"]
    E --> J["Web Demo"]
    E --> K["CLI Interface"]
    B -->|"Covers"| C
    B -->|"Covers"| D
    B -->|"Covers"| E
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
    style K fill:white,stroke:black
```

All components of the SALMONN project are covered by the Apache License 2.0, including:

1. Core model components (SALMONN Model, Video SALMONN)
2. Evaluation systems (Quality Assessment, SAVEBench)
3. User interfaces (Web Demo, CLI Interface)
4. Configuration and prompting systems

Any derivative works must comply with the license terms as specified.

Sources: [LICENSE:1-201]()

## Best Practices for Contributors

### Documentation

When contributing to SALMONN, follow these documentation practices:

1. Add docstrings to functions and classes
2. Update relevant documentation to reflect changes
3. Include examples of how to use new features
4. Document any dependencies or requirements

### Versioning and Compatibility

To maintain compatibility:

1. Consider backward compatibility when making changes
2. Document breaking changes clearly
3. Follow semantic versioning principles where applicable

## Legal Disclaimer

The information provided in this document is for general informational purposes only and does not constitute legal advice. For a complete understanding of your rights and obligations, consult the full text of the Apache License 2.0 and, if necessary, a legal professional.

Sources: [LICENSE:143-170]()