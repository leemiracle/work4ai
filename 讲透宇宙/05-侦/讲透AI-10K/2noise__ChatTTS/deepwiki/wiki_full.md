# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatTTS/core.py](ChatTTS/core.py)
- [README.md](README.md)
- [docs/cn/README.md](docs/cn/README.md)

</details>



ChatTTS is a generative speech model specifically designed for dialogue scenarios such as LLM assistants. It focuses on natural and expressive speech synthesis with precise control over prosodic features including laughter, pauses, and interjections. This page provides a high-level overview of the system architecture, components, and functionality.

For detailed information about specific model components, see [Model Components](#3). For details on the different ways to use ChatTTS, see [User Interfaces](#4).

Sources: [README.md:5-39]()

## System Architecture

The following diagram illustrates the main components of the ChatTTS system and their relationships:

```mermaid
graph TD
    User["User"] --> |"text"| ChatInfer["Chat.infer()"]
    
    subgraph "Core Components"
        ChatInfer --> Normalizer["normalizer()"]
        ChatInfer --> RefineText["_refine_text()"]
        ChatInfer --> InferCode["_infer_code()"]
        ChatInfer --> DVAEComponent["dvae / decoder"]
        ChatInfer --> VocosComponent["vocos.decode()"]
        ChatInfer --> Speaker["speaker"]
        
        Normalizer --> |"normalized_text"| RefineText
        RefineText --> |"refined_text"| InferCode
        Speaker --> |"spk_emb"| InferCode
        InferCode --> |"result.ids / result.hiddens"| DVAEComponent
        DVAEComponent --> |"mel_specs"| VocosComponent
    end
    
    ChatInfer --> |"wavs"| AudioOut["Audio Output"]
```

The `Chat` class serves as the central controller of the system. When `infer()` is called, text is first processed by the `Normalizer`, then optionally refined by the GPT model via `_refine_text()`. The `_infer_code()` method generates audio codes with input from the `Speaker` component. These codes are decoded by either the `dvae` or `decoder` component into mel spectrograms, which are finally converted into waveforms by the `Vocos` component.

Sources: [ChatTTS/core.py:31-66](), [ChatTTS/core.py:207-268](), [ChatTTS/core.py:384-537]()

## TTS Inference Pipeline

The text-to-speech process in ChatTTS follows a comprehensive pipeline:

```mermaid
flowchart LR
    Input["text input"] --> Normalize["normalizer()"]
    Normalize --> Refine["_refine_text()"]
    Refine --> CodeGen["_infer_code()"]
    CodeGen --> Decode["_decode_to_wavs()"]
    
    subgraph "Text Normalization"
        NormalizeOp["do_text_normalization"]
        HomophoneReplace["do_homophone_replacement"]
    end
    
    subgraph "Text Refinement (optional)"
        RefineParams["RefineTextParams"]
        TokenizeText["tokenizer.encode()"]
        GPTGenText["gpt.generate()"]
    end
    
    subgraph "Audio Code Generation"
        InferParams["InferCodeParams"]
        SpeakerEmbed["speaker.decorate_code_prompts()"]
        GPTGenerate["gpt.generate()"]
    end
    
    subgraph "Audio Decoding"
        ProcessResult["result.hiddens / result.ids"]
        GenerateSpecs["dvae() / decoder()"]
        VocosWaveform["_vocos_decode()"]
    end
    
    NormalizeOp --- HomophoneReplace
    RefineParams --- TokenizeText --- GPTGenText
    InferParams --- SpeakerEmbed --- GPTGenerate
    ProcessResult --- GenerateSpecs --- VocosWaveform
```

1. **Text Normalization**: The `Normalizer` cleans and standardizes input text, handling language-specific features and homophone replacement.
   
2. **Text Refinement** (optional): The GPT model refines the text, adding prosody markers for improved speech quality. This step can be skipped with `skip_refine_text=True`.
   
3. **Audio Code Generation**: Using the (optionally) refined text and speaker embeddings, the system generates discrete audio tokens.
   
4. **Audio Decoding**: The audio tokens are converted to mel spectrograms and then to waveforms.

Sources: [ChatTTS/core.py:384-502]()

## Key Components

The following table outlines the primary classes that make up the ChatTTS system:

| Component | Purpose | Source |
|-----------|---------|--------|
| `Chat` | Main class that orchestrates the entire TTS pipeline | [ChatTTS/core.py:31-750]() |
| `Normalizer` | Handles text normalization and homophone replacement | [ChatTTS/core.py:38-41]() |
| `GPT` | Handles text refinement and audio code generation | [ChatTTS/core.py:344-356]() |
| `DVAE` | Converts between audio codes and mel spectrograms | [ChatTTS/core.py:320-331]() |
| `Vocos` | Neural vocoder that transforms spectrograms into waveforms | [ChatTTS/core.py:296-315]() |
| `Speaker` | Manages voice characteristics and embeddings | [ChatTTS/core.py:359-362]() |
| `Tokenizer` | Processes text into tokens for the model | [ChatTTS/core.py:376-378]() |

Sources: [ChatTTS/core.py:31-380]()

## Core Methods

The central methods of the `Chat` class that drive the TTS process:

| Method | Purpose |
|--------|---------|
| `load()` | Loads all required models and components |
| `infer()` | Main method to generate speech from text |
| `_infer()` | Internal implementation of the inference pipeline |
| `_refine_text()` | Refines text with appropriate prosody markers |
| `_infer_code()` | Generates audio codes from text |
| `_decode_to_wavs()` | Converts audio codes to waveforms |
| `sample_random_speaker()` | Generates a random speaker embedding |
| `sample_audio_speaker()` | Extracts speaker characteristics from audio |

Sources: [ChatTTS/core.py:136-162](), [ChatTTS/core.py:207-268](), [ChatTTS/core.py:384-502](), [ChatTTS/core.py:539-660](), [ChatTTS/core.py:662-749](), [ChatTTS/core.py:175-179]()

## Usage Patterns

ChatTTS can be used through multiple interfaces:

### Python API

```python
import ChatTTS
import torch
import torchaudio

# Initialize and load models
chat = ChatTTS.Chat()
chat.load(compile=False)  # Set to True for better performance

# Basic inference
texts = ["Hello, this is a test."]
wavs = chat.infer(texts)

# Save output
torchaudio.save("output.wav", torch.from_numpy(wavs[0]), 24000)
```

### Advanced Features

#### Speaker Control

```python
# Sample a random speaker
rand_spk = chat.sample_random_speaker()

# Apply speaker embedding to generation
params_infer_code = ChatTTS.Chat.InferCodeParams(
    spk_emb = rand_spk,
    temperature = 0.3
)
```

#### Prosody Control

```python
# Sentence-level control
params_refine_text = ChatTTS.Chat.RefineTextParams(
    prompt='[oral_2][laugh_0][break_6]',
)

# Word-level control
text = 'What is [uv_break]your favorite food?[laugh][lbreak]'
wavs = chat.infer(text, skip_refine_text=True)
```

Sources: [README.md:169-235]()

## Supported Languages

ChatTTS currently supports:
- English
- Chinese

Additional languages are planned for future releases.

Sources: [README.md:29-31]()

## Key Parameters

The inference process can be customized through two parameter classes:

### RefineTextParams

Controls the text refinement stage:

```python
params_refine_text = ChatTTS.Chat.RefineTextParams(
    prompt="",            # Special tokens for text refinement
    top_P=0.7,            # Top-P sampling value
    top_K=20,             # Top-K sampling value
    temperature=0.7,      # Controls randomness
    repetition_penalty=1.0, # Prevents repetitions
    max_new_token=384     # Maximum tokens to generate
)
```

### InferCodeParams

Controls the audio code generation stage:

```python
params_infer_code = ChatTTS.Chat.InferCodeParams(
    prompt="[speed_5]",   # Special tokens for audio generation
    spk_emb=None,         # Speaker embedding string
    temperature=0.3,      # Controls randomness
    repetition_penalty=1.05, # Prevents repetitions
    max_new_token=2048,   # Maximum tokens to generate
    stream_batch=24,      # Batch size for streaming
    stream_speed=12000    # Speed for streaming
)
```

Sources: [ChatTTS/core.py:181-206]()

This overview provides a technical understanding of the ChatTTS system architecture, components, and usage patterns. For more detailed information on specific components and features, please refer to the relevant wiki pages.

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatTTS/config/config.py](ChatTTS/config/config.py)
- [ChatTTS/core.py](ChatTTS/core.py)

</details>



This document outlines the core architecture of ChatTTS, explaining the high-level components and their interactions. It focuses on the central orchestration system, component relationships, and the text-to-speech pipeline flow. For details on the complete text-to-speech process, see [Text-to-Speech Pipeline](#2.1). For information about the configuration system, see [Configuration System](#2.2).

## Central Orchestration System

ChatTTS is built around a central orchestrator class called `Chat` that manages all components and coordinates the text-to-speech process. This class serves as the primary entry point for using the system and exposes methods for model loading, text refinement, and audio generation.

```mermaid
classDiagram
    class Chat {
        +Config config
        +Normalizer normalizer
        +GPT.Context context
        +load()
        +infer()
        +_refine_text()
        +_infer_code()
        +_decode_to_wavs()
    }
    
    class Config {
        +Path path
        +Decoder decoder
        +DVAE dvae
        +GPT gpt
        +Embed embed
        +Vocos vocos
    }
    
    class Normalizer {
        +normalize text
    }
    
    class GPT {
        +generate()
    }
    
    class DVAE {
        +encode()
        +decode()
    }
    
    class Vocos {
        +decode()
    }
    
    class Speaker {
        +sample_random()
        +encode_prompt()
    }
    
    class Tokenizer {
        +encode()
        +decode()
    }
    
    Chat *-- Config : contains
    Chat *-- Normalizer : contains
    Chat *-- GPT : loads
    Chat *-- DVAE : loads
    Chat *-- Vocos : loads
    Chat *-- Speaker : loads
    Chat *-- Tokenizer : loads
```

Sources: [ChatTTS/core.py:31-183](). The `Chat` class is defined in `core.py` and initializes the configuration, normalizer, and context in its constructor.

## Core Components

ChatTTS consists of several core components that work together to transform text into speech:

1. **Normalizer**: Cleans and standardizes input text
2. **GPT Model**: Handles text refinement and generates audio codes
3. **DVAE (Discrete Variational Autoencoder)**: Transforms audio codes into mel spectrograms
4. **Vocos**: Converts mel spectrograms into waveforms
5. **Speaker**: Provides voice characteristics and embeddings
6. **Tokenizer**: Handles text tokenization and decoding
7. **Configuration**: Manages model settings and paths

```mermaid
graph TD
    subgraph "Text Processing"
        Input["Text Input"] --> Normalizer
        Normalizer --> Tokenizer
        Tokenizer --> GPTRefine["GPT (Text Refinement)"]
    end
    
    subgraph "Audio Generation"
        GPTRefine --> GPTCode["GPT (Code Generation)"]
        Speaker --> |"Voice characteristics"| GPTCode
        GPTCode --> |"Audio codes"| DVAE
        DVAE --> |"Mel spectrogram"| Vocos
        Vocos --> |"Audio waveform"| Output["Audio Output"]
    end
```

Sources: [ChatTTS/core.py:207-268](), [ChatTTS/core.py:384-502]() - The inference pipeline is primarily implemented in the `infer` and `_infer` methods.

## Model Loading and Initialization

ChatTTS features a flexible model loading system that can obtain models from various sources (Hugging Face, local storage, or custom paths) and verifies their integrity using SHA256 checksums.

```mermaid
flowchart TD
    Start["load() called"] --> DownloadModels["download_models()"]
    DownloadModels --> Source{"Source type?"}
    
    Source -->|"huggingface"| HF["Download from Hugging Face Hub"]
    Source -->|"local"| Local["Check local assets"]
    Source -->|"custom"| Custom["Load from custom path"]
    
    HF & Local & Custom --> Verify["Verify checksums"]
    
    Verify --> Valid{"Valid?"}
    Valid -->|"No"| Error["Log error and return false"]
    Valid -->|"Yes"| LoadPath["Build paths for model files"]
    
    LoadPath --> LoadModels["_load() method"]
    
    LoadModels --> LoadVocos["Load Vocos"]
    LoadModels --> LoadDVAE["Load DVAE"]
    LoadModels --> LoadEmbed["Load Embed"]
    LoadModels --> LoadGPT["Load GPT"]
    LoadModels --> LoadTokenizer["Load Tokenizer"]
    LoadModels --> LoadDecoder["Load Decoder"]
    
    LoadVocos & LoadDVAE & LoadEmbed & LoadGPT & LoadTokenizer & LoadDecoder --> HasLoaded["Return has_loaded()"]
```

Sources: [ChatTTS/core.py:49-63](), [ChatTTS/core.py:65-134](), [ChatTTS/core.py:136-162](), [ChatTTS/core.py:274-382]() - The model loading process is implemented in the `has_loaded`, `download_models`, `load`, and `_load` methods.

## Inference Pipeline

The inference pipeline consists of three main stages:

1. **Text Refinement**: Optional refinement of input text for better quality
2. **Audio Code Generation**: Generation of discrete audio tokens
3. **Audio Decoding**: Conversion of audio tokens to waveform

### Text Refinement

```mermaid
flowchart LR
    Input["Input text"] --> Normalize["Normalizer"]
    Normalize --> TokenizeText["Tokenizer.encode()"]
    TokenizeText --> GPTRefine["GPT.generate() with infer_text=True"]
    GPTRefine --> TokenizerDecode["Tokenizer.decode()"]
    TokenizerDecode --> Refined["Refined text"]
```

Sources: [ChatTTS/core.py:662-749]() - The text refinement process is implemented in the `_refine_text` method.

### Audio Code Generation

```mermaid
flowchart LR
    Input["Input text/Refined text"] --> Encode["Tokenizer.encode()"]
    Encode --> ApplySpeaker["Speaker.apply()"]
    ApplySpeaker --> GPTGenerate["GPT.generate() with infer_text=False"]
    GPTGenerate --> AudioCodes["Audio codes"]
```

Sources: [ChatTTS/core.py:539-660]() - The audio code generation process is implemented in the `_infer_code` method.

### Audio Decoding

```mermaid
flowchart LR
    AudioCodes["Audio codes"] --> DecoderDVAE["Decoder/DVAE"]
    DecoderDVAE --> |"Mel spectrogram"| VocosDecode["Vocos.decode()"]
    VocosDecode --> Waveform["Audio waveform"]
```

Sources: [ChatTTS/core.py:510-537]() - The audio decoding process is implemented in the `_decode_to_wavs` and `_vocos_decode` methods.

## Configuration Hierarchy

ChatTTS uses a hierarchical configuration system based on Python dataclasses. This provides a structured way to configure all aspects of the system.

```mermaid
classDiagram
    class Config {
        +Path path
        +Decoder decoder
        +DVAE dvae
        +GPT gpt
        +Embed embed
        +Vocos vocos
        +str spk_stat
    }
    
    class Path {
        +str vocos_ckpt_path
        +str dvae_ckpt_path
        +str gpt_ckpt_path
        +str decoder_ckpt_path
        +str tokenizer_path
        +str embed_path
    }
    
    class Decoder {
        +int idim
        +int odim
        +int hidden
        +int n_layer
        +int bn_dim
    }
    
    class DVAE {
        +Decoder encoder
        +Decoder decoder
        +VQ vq
    }
    
    class VQ {
        +int dim
        +tuple levels
        +int G
        +int R
    }
    
    class GPT {
        +int hidden_size
        +int intermediate_size
        +int num_attention_heads
        +int num_hidden_layers
        +bool use_cache
        +int max_position_embeddings
        +int spk_emb_dim
        +bool spk_KL
        +int num_audio_tokens
        +int num_text_tokens
        +int num_vq
    }
    
    class Embed {
        +int hidden_size
        +int num_audio_tokens
        +int num_text_tokens
        +int num_vq
    }
    
    class Vocos {
        +FeatureExtractor feature_extractor
        +Backbone backbone
        +FourierHead head
    }
    
    Config *-- Path
    Config *-- Decoder
    Config *-- DVAE
    Config *-- GPT
    Config *-- Embed
    Config *-- Vocos
    DVAE *-- VQ
    DVAE *-- Decoder
    Vocos *-- FeatureExtractor
    Vocos *-- Backbone
    Vocos *-- FourierHead
```

Sources: [ChatTTS/config/config.py:1-134]() - The configuration classes are defined in `config.py` using Python dataclasses.

## Parameter Classes for Inference

The `Chat` class uses specialized parameter dataclasses to configure the text refinement and audio code generation processes:

| Parameter Class | Purpose | Key Parameters |
|----------------|---------|----------------|
| `RefineTextParams` | Configure text refinement | `prompt`, `temperature`, `top_P`, `top_K`, `repetition_penalty`, `max_new_token` |
| `InferCodeParams` | Configure audio code generation | All from `RefineTextParams` plus `spk_emb`, `spk_smp`, `txt_smp`, `stream_batch`, `stream_speed` |

Sources: [ChatTTS/core.py:181-206]() - The parameter dataclasses are defined within the `Chat` class.

## Streaming Capabilities

ChatTTS supports streaming audio generation, allowing for real-time audio output before the full generation is complete:

```mermaid
flowchart TD
    Start["infer(stream=True)"] --> SplitText["Split text into batches"]
    SplitText --> GenerateFirstBatch["Generate first batch"]
    GenerateFirstBatch --> ExtractSpeaker["Extract speaker from first batch"]
    ExtractSpeaker --> GenerateRemainingBatches["Generate remaining batches"]
    GenerateRemainingBatches --> StreamOutput["Stream output in chunks"]
    StreamOutput --> |"params_infer_code.stream_speed"| YieldChunks["Yield audio chunks"]
```

Sources: [ChatTTS/core.py:453-501]() - The streaming logic is implemented in the `_infer` method when the `stream` parameter is set to `True`.

## Summary

The core architecture of ChatTTS is built around the central `Chat` class that orchestrates all components. The system follows a pipeline approach, starting with text normalization, optionally refining the text, generating audio codes using the GPT model, and finally decoding these codes into audio waveforms using the DVAE and Vocos components. 

The architecture is highly configurable through a hierarchical configuration system and supports multiple model sources, streaming capabilities, and voice customization through speaker embeddings.

---

# Page: Text-to-Speech Pipeline

# Text-to-Speech Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatTTS/core.py](ChatTTS/core.py)
- [ChatTTS/norm.py](ChatTTS/norm.py)
- [ChatTTS/utils/gpu.py](ChatTTS/utils/gpu.py)

</details>



This document provides a detailed explanation of the end-to-end text-to-speech (TTS) processing pipeline in the ChatTTS system. It covers how text input is transformed through multiple stages until it becomes audio output. For information about system configuration, see [Configuration System](#2.2).

## Overview

The ChatTTS pipeline transforms natural language text into high-quality speech audio through a multi-stage process that includes text normalization, optional text refinement, audio code generation, and audio waveform synthesis. The pipeline is designed to support multiple languages, different voices, and streaming capabilities.

```mermaid
flowchart TD
    Input["Input Text"] --> Normalize["Text Normalization"]
    Normalize --> |"Optional"| Refine["Text Refinement"]
    Refine --> CodeGen["Audio Code Generation"]
    CodeGen --> AudioDecode["Audio Decoding"]
    AudioDecode --> Output["Generated Speech"]
    
    subgraph "Internal Components"
        Normalizer["Normalizer Class"]
        GPT["GPT Model"]
        Tokenizer["Tokenizer"]
        Speaker["Speaker Manager"]
        DVAE["DVAE/Decoder"]
        Vocos["Vocos Vocoder"]
    end
    
    Normalize -.-> Normalizer
    Refine -.-> GPT
    Refine -.-> Tokenizer
    CodeGen -.-> GPT
    CodeGen -.-> Speaker
    AudioDecode -.-> DVAE
    AudioDecode -.-> Vocos
```

Sources: [ChatTTS/core.py:31-749]()

## Pipeline Stages

The ChatTTS TTS pipeline consists of four primary stages:

### 1. Text Normalization

The first stage processes the input text to make it more suitable for speech synthesis.

```mermaid
flowchart LR
    Input["Raw Text Input"] --> DetectLang["Detect Language"]
    DetectLang --> TagHandling["Extract Special Tags"]
    TagHandling --> TextNorm["Normalize Text"]
    TextNorm --> HomophoneRepl["Replace Homophones"]
    HomophoneRepl --> CharClean["Clean Invalid Characters"]
    CharClean --> Output["Normalized Text"]
```

Key operations:
- **Language detection**: Automatically detects language (English or Chinese) if not specified
- **Special tag handling**: Preserves special control tags like `[speed_5]`
- **Text normalization**: Applies language-specific normalization
- **Homophone replacement**: Substitutes commonly mispronounced characters with phonetically equivalent ones
- **Character cleaning**: Removes or replaces invalid characters

Sources: [ChatTTS/norm.py:71-254](), [ChatTTS/core.py:405-415]()

### 2. Text Refinement (Optional)

This optional stage uses a GPT model to potentially improve or modify the text before synthesizing speech.

```mermaid
flowchart TD
    Input["Normalized Text"] --> TextPrompts["Apply Text Prompts"]
    TextPrompts --> Tokenize["Tokenize Input"]
    Tokenize --> Embed["Apply Embeddings"]
    Embed --> GPTRefine["GPT Text Refinement"]
    GPTRefine --> TokenizeOutput["Process Output Tokens"]
    TokenizeOutput --> Output["Refined Text"]
```

The text refinement stage:
- Takes normalized text as input
- Applies optional text prompts for controlling the output style
- Tokenizes the input text
- Applies GPT's text refinement capabilities to improve the speech quality
- Returns refined text that will be used for audio generation

Sources: [ChatTTS/core.py:662-749]()

### 3. Audio Code Generation

This stage converts the processed text into discrete audio codes that represent speech features.

```mermaid
flowchart TD
    Input["Processed Text"] --> CodePrompts["Apply Code Prompts"]
    CodePrompts --> Tokenize["Tokenize Input"]
    Tokenize --> ApplySpeaker["Apply Speaker Embedding"]
    ApplySpeaker --> GPTGen["GPT Audio Code Generation"]
    GPTGen --> Sampling["Apply Temperature/Sampling"]
    Sampling --> Output["Audio Codes"]
```

Key components:
- **Code prompts**: Control tokens like `[speed_5]` that influence speech characteristics
- **Speaker embedding**: Voice characteristics applied to control the speaking style and identity
- **GPT code generation**: The GPT model generates discrete audio tokens
- **Sampling parameters**: Controls like temperature, top-P and top-K affect generation diversity

Sources: [ChatTTS/core.py:539-660]()

### 4. Audio Decoding

The final stage converts the generated audio codes into audible speech waveforms.

```mermaid
flowchart LR
    Input["Audio Codes"] --> DVAEDecode["DVAE/Decoder\nProcessing"]
    DVAEDecode --> MelSpec["Mel Spectrogram"]
    MelSpec --> VocosDecode["Vocos Vocoder"]
    VocosDecode --> Output["Audio Waveform"]
```

This stage:
- Takes the discrete audio codes produced by the GPT model
- Uses a DVAE (Discrete Variational Autoencoder) or Decoder to convert these codes into mel spectrograms
- Employs the Vocos vocoder to transform the mel spectrograms into high-quality audio waveforms
- Returns the final audio output, either as a complete waveform or in a streaming fashion

Sources: [ChatTTS/core.py:510-537]()

## Implementation Details

### Main Inference Method

The primary entry point for the TTS pipeline is the `infer()` method of the `Chat` class, which orchestrates the entire process:

```mermaid
flowchart TD
    InferMethod["infer() Method"] --> TextInput["Process Text Input"]
    TextInput --> SplitText["Split Text (if needed)"]
    SplitText --> Normalize["Normalize Text"]
    Normalize --> RefineCheck{"Skip Refine?"}
    
    RefineCheck -->|"No"| RefineText["Refine Text"]
    RefineCheck -->|"Yes"| CodeGen["Generate Audio Codes"]
    
    RefineText --> RefineOnlyCheck{"Refine Only?"}
    RefineOnlyCheck -->|"Yes"| ReturnText["Return Refined Text"]
    RefineOnlyCheck -->|"No"| CodeGen
    
    CodeGen --> StreamCheck{"Stream?"}
    StreamCheck -->|"Yes"| StreamProcess["Process for Streaming"]
    StreamCheck -->|"No"| DecodeAll["Decode All Audio"]
    
    StreamProcess --> YieldStream["Yield Audio Chunks"]
    DecodeAll --> ReturnAudio["Return Complete Audio"]
```

The method supports various options:
- Text splitting for handling long inputs
- Optional text refinement
- Streaming mode for real-time audio generation
- Language selection
- Customization through parameter objects

Sources: [ChatTTS/core.py:207-268]()

### Device Management

ChatTTS automatically selects the appropriate computing device based on available hardware:

```mermaid
flowchart TD
    Start["Device Selection"] --> CUDACheck{"CUDA\nAvailable?"}
    
    CUDACheck -->|"Yes"| CheckMemory{"Sufficient\nMemory?"}
    CUDACheck -->|"No"| NPUCheck{"NPU\nAvailable?"}
    
    NPUCheck -->|"Yes"| CheckMemory
    NPUCheck -->|"No"| MPSCheck{"MPS\nAvailable?"}
    
    CheckMemory -->|"Yes"| UseGPU["Use GPU/NPU"]
    CheckMemory -->|"No"| UseCPU["Use CPU"]
    
    MPSCheck -->|"Yes"| ExperimentalCheck{"Experimental\nMode?"}
    MPSCheck -->|"No"| UseCPU
    
    ExperimentalCheck -->|"Yes"| UseMPS["Use MPS (Apple)"]
    ExperimentalCheck -->|"No"| UseCPU
```

The device selection logic:
- Prioritizes CUDA (NVIDIA GPUs) if available
- Falls back to NPU (Neural Processing Units) if no CUDA
- Checks for sufficient memory before using accelerated hardware
- Supports Apple's Metal Performance Shaders (MPS) in experimental mode
- Uses CPU as a universal fallback

Sources: [ChatTTS/utils/gpu.py:11-60]()

## Data Flow through the Pipeline

The complete data flow from text input to audio output can be visualized as:

```mermaid
flowchart TD
    Input["Raw Text"] --> |"Normalization"| NormText["Normalized Text"]
    NormText --> |"Optional\nRefinement"| RefinedText["Refined Text"]
    RefinedText --> |"Tokenization"| Tokens["Text Tokens"]
    
    SpeakerEmb["Speaker Embedding"] --> |"Voice Identity"| CodeGen
    ControlPrompt["Control Prompts\n[speed_x], etc."] --> |"Speech Control"| CodeGen
    
    Tokens --> CodeGen["GPT Code Generation"]
    CodeGen --> |"Generate"| AudioCodes["Audio Codes"]
    AudioCodes --> |"DVAE/Decoder"| MelSpec["Mel Spectrogram"]
    MelSpec --> |"Vocos"| Audio["Audio Waveform"]
```

Sources: [ChatTTS/core.py:384-502]()

## Internal Class Relationships

The key classes in the ChatTTS pipeline and their relationships:

```mermaid
classDiagram
    Chat --> Normalizer
    Chat --> GPT
    Chat --> DVAE
    Chat --> Vocos
    Chat --> Speaker
    Chat --> Tokenizer
    
    class Chat {
        +Normalizer normalizer
        +GPT gpt
        +DVAE dvae
        +Vocos vocos
        +Speaker speaker
        +Tokenizer tokenizer
        +infer()
        +load()
        -_refine_text()
        -_infer_code()
        -_decode_to_wavs()
    }
    
    class Normalizer {
        +__call__(text, do_text_normalization, do_homophone_replacement, lang)
        -_detect_language()
        -_apply_character_map()
    }
    
    class GPT {
        +generate()
        +Context context
    }
    
    class DVAE {
        +encoder
        +decoder
        +vq
    }
    
    class Vocos {
        +decode()
    }
    
    class Speaker {
        +encode_prompt()
        +sample_random()
        +apply()
    }
    
    class Tokenizer {
        +encode()
        +decode()
    }
```

Sources: [ChatTTS/core.py:31-35](), [ChatTTS/core.py:270-382]()

## Customization Parameters

The pipeline offers extensive customization through two parameter classes:

| Parameter Class | Purpose | Key Parameters |
|----------------|---------|----------------|
| `RefineTextParams` | Controls text refinement | `prompt`, `temperature`, `top_P`, `top_K`, `repetition_penalty`, `max_new_token` |
| `InferCodeParams` | Controls audio code generation | `prompt`, `spk_emb`, `spk_smp`, `temperature`, `repetition_penalty`, `max_new_token`, `stream_batch`, `stream_speed` |

Sources: [ChatTTS/core.py:181-206]()

## Conclusion

The ChatTTS Text-to-Speech Pipeline represents a comprehensive approach to speech synthesis. It combines traditional TTS techniques with modern deep learning methods to produce high-quality speech from text input. The pipeline's modular design allows for customization and optimization at each stage, enabling applications ranging from offline text reading to real-time conversational agents.

For more details on specific components, see:
- [GPT Model](#3.1)
- [DVAE and Audio Processing](#3.2)
- [Tokenization and Text Processing](#3.3)
- [Speaker Management](#3.4)

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatTTS/config/config.py](ChatTTS/config/config.py)
- [ChatTTS/core.py](ChatTTS/core.py)

</details>



This page documents the configuration system of ChatTTS, which provides a centralized, hierarchical structure for managing all model parameters, paths, and settings. The configuration system uses Python's dataclasses to create a well-organized architecture that makes it easy to initialize, access, and customize settings throughout the codebase.

For information about how these configuration settings affect the TTS pipeline processing, see [Text-to-Speech Pipeline](#2.1).

## Overview

The configuration system in ChatTTS is designed as a hierarchy of nested dataclasses, with the `Config` class serving as the root. This structure allows for organized grouping of related settings, while providing sensible defaults for all parameters.

```mermaid
classDiagram
    class "Config" {
        +Path path
        +Decoder decoder
        +DVAE dvae
        +GPT gpt
        +Embed embed
        +Vocos vocos
        +str spk_stat
    }
    
    "Config" *-- "Path" : contains
    "Config" *-- "Decoder" : contains
    "Config" *-- "DVAE" : contains
    "Config" *-- "GPT" : contains
    "Config" *-- "Embed" : contains
    "Config" *-- "Vocos" : contains
    
    class "Path" {
        +str vocos_ckpt_path
        +str dvae_ckpt_path
        +str gpt_ckpt_path
        +str decoder_ckpt_path
        +str tokenizer_path
        +str embed_path
    }
    
    class "Decoder" {
        +int idim
        +int odim
        +int hidden
        +int n_layer
        +int bn_dim
    }
    
    class "DVAE" {
        +Decoder encoder
        +Decoder decoder
        +VQ vq
    }
    
    "DVAE" *-- "Decoder" : has encoder
    "DVAE" *-- "Decoder" : has decoder
    "DVAE" *-- "VQ" : has
    
    class "VQ" {
        +int dim
        +tuple levels
        +int G
        +int R
    }
    
    class "GPT" {
        +int hidden_size
        +int intermediate_size
        +int num_attention_heads
        +int num_hidden_layers
        +bool use_cache
        +int max_position_embeddings
        +int spk_emb_dim
        +bool spk_KL
        +int num_audio_tokens
        +int num_text_tokens
        +int num_vq
    }
    
    class "Embed" {
        +int hidden_size
        +int num_audio_tokens
        +int num_text_tokens
        +int num_vq
    }
    
    class "Vocos" {
        +FeatureExtractor feature_extractor
        +Backbone backbone
        +FourierHead head
    }
    
    "Vocos" *-- "FeatureExtractor" : contains
    "Vocos" *-- "Backbone" : contains
    "Vocos" *-- "FourierHead" : contains
    
    class "FeatureExtractor" {
        +str class_path
        +FeatureExtractorInitArgs init_args
    }
    
    class "Backbone" {
        +str class_path
        +BackboneInitArgs init_args
    }
    
    class "FourierHead" {
        +str class_path
        +FourierHeadInitArgs init_args
    }
```

Sources: [ChatTTS/config/config.py:1-135]()

## Configuration Initialization and Usage

The configuration system is initialized as part of the `Chat` class, which is the primary interface to ChatTTS functionality. The default configuration is created during initialization:

```mermaid
sequenceDiagram
    participant "Application Code" as App
    participant "Chat Class" as Chat
    participant "Config Class" as Config
    participant "Models" as Models
    
    App->>Chat: Create Chat instance
    activate Chat
    Chat->>Config: self.config = Config()
    activate Config
    Config-->>Chat: Default configuration instance
    deactivate Config
    
    Note over Chat: Other initialization steps...
    
    App->>Chat: load(...) method call
    Chat->>Chat: download_models(...)
    
    Chat->>Chat: _load(..., **config_paths)
    Note over Chat: Unpacks path settings using asdict(self.config.path)
    
    Chat->>Models: Initialize with configuration parameters
    Models-->>Chat: Initialized model components
    
    Chat-->>App: Models loaded with configuration
    deactivate Chat
```

Sources: [ChatTTS/core.py:31-47](), [ChatTTS/core.py:136-162]()

## Configuration Components

### Path Configuration

The `Path` dataclass defines the file paths for all model assets used by ChatTTS:

| Configuration Parameter | Default Value | Description |
|-------------------------|---------------|-------------|
| `vocos_ckpt_path` | "asset/Vocos.safetensors" | Path to the Vocos vocoder checkpoint |
| `dvae_ckpt_path` | "asset/DVAE.safetensors" | Path to the DVAE model checkpoint |
| `gpt_ckpt_path` | "asset/gpt" | Path to the GPT model checkpoint directory |
| `decoder_ckpt_path` | "asset/Decoder.safetensors" | Path to the decoder model checkpoint |
| `tokenizer_path` | "asset/tokenizer" | Path to the tokenizer assets |
| `embed_path` | "asset/Embed.safetensors" | Path to the embedding model checkpoint |

Sources: [ChatTTS/config/config.py:4-11]()

### Model Configurations

#### Decoder Configuration

The `Decoder` dataclass defines the architecture of the decoder model:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `idim` | 384 | Input dimension |
| `odim` | 384 | Output dimension |
| `hidden` | 512 | Hidden layer dimension |
| `n_layer` | 12 | Number of layers |
| `bn_dim` | 128 | Bottleneck dimension |

Sources: [ChatTTS/config/config.py:14-21]()

#### DVAE Configuration

The `DVAE` dataclass contains nested configuration for the encoder, decoder, and vector quantizer components:

```mermaid
flowchart TD
    subgraph "DVAE"
        direction TB
        dvae["DVAE Configuration"]
        enc["Encoder (Decoder class)"]
        dec["Decoder (Decoder class)"]
        vq["VQ (Vector Quantizer)"]
        
        dvae --> enc
        dvae --> dec
        dvae --> vq
        
        subgraph "Encoder Parameters"
            enc_params["idim: 512
            odim: 1024
            hidden: 256
            n_layer: 12
            bn_dim: 128"]
        end
        
        subgraph "Decoder Parameters"
            dec_params["idim: 512
            odim: 512
            hidden: 256
            n_layer: 12
            bn_dim: 128"]
        end
        
        subgraph "VQ Parameters"
            vq_params["dim: 1024
            levels: (5,5,5,5)
            G: 2
            R: 2"]
        end
        
        enc --- enc_params
        dec --- dec_params
        vq --- vq_params
    end
```

Sources: [ChatTTS/config/config.py:23-47]()

#### GPT Configuration

The `GPT` dataclass defines the architecture and behavior of the GPT model:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `hidden_size` | 768 | Hidden layer dimension |
| `intermediate_size` | 3072 | Intermediate layer dimension |
| `num_attention_heads` | 12 | Number of attention heads |
| `num_hidden_layers` | 20 | Number of hidden layers |
| `use_cache` | False | Whether to use KV cache |
| `max_position_embeddings` | 4096 | Maximum sequence length |
| `spk_emb_dim` | 192 | Speaker embedding dimension |
| `spk_KL` | False | Whether to use KL divergence for speaker embeddings |
| `num_audio_tokens` | 626 | Number of audio tokens |
| `num_text_tokens` | 21178 | Number of text tokens |
| `num_vq` | 4 | Number of VQ codebooks |

Sources: [ChatTTS/config/config.py:50-63]()

#### Embed Configuration

The `Embed` dataclass defines the embedding parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `hidden_size` | 768 | Embedding dimension |
| `num_audio_tokens` | 626 | Number of audio tokens |
| `num_text_tokens` | 21178 | Number of text tokens |
| `num_vq` | 4 | Number of VQ codebooks |

Sources: [ChatTTS/config/config.py:66-71]()

### Vocos Configuration

The `Vocos` dataclass contains three main components:

1. **Feature Extractor**: Converts audio to mel spectrograms
2. **Backbone**: Processes mel spectrogram features
3. **Fourier Head**: Converts processed features to waveforms

Each component has its own configuration class with class path and initialization arguments:

```mermaid
flowchart TD
    subgraph "Vocos Configuration"
        vocos["Vocos"]
        fe["FeatureExtractor
        class_path: vocos.feature_extractors.MelSpectrogramFeatures"]
        bb["Backbone
        class_path: vocos.models.VocosBackbone"]
        fh["FourierHead
        class_path: vocos.heads.ISTFTHead"]
        
        vocos --> fe
        vocos --> bb
        vocos --> fh
        
        subgraph "FeatureExtractor Init Args"
            fe_args["sample_rate: 24000
            n_fft: 1024
            hop_length: 256
            n_mels: 100
            padding: center"]
        end
        
        subgraph "Backbone Init Args"
            bb_args["input_channels: 100
            dim: 512
            intermediate_dim: 1536
            num_layers: 8"]
        end
        
        subgraph "FourierHead Init Args"
            fh_args["dim: 512
            n_fft: 1024
            hop_length: 256
            padding: center"]
        end
        
        fe --- fe_args
        bb --- bb_args
        fh --- fh_args
    end
```

Sources: [ChatTTS/config/config.py:74-121]()

## Configuration Usage in the System

The configuration system is used throughout the ChatTTS codebase to consistently initialize and configure model components. Here's how the system interacts with the main components:

```mermaid
flowchart LR
    subgraph "Configuration System"
        config["Config Class"]
        path["Path Config"]
        decoder["Decoder Config"]
        dvae["DVAE Config"]
        gpt["GPT Config"]
        embed["Embed Config"]
        vocos["Vocos Config"]
        
        config --> path
        config --> decoder
        config --> dvae
        config --> gpt
        config --> embed
        config --> vocos
    end
    
    subgraph "Core Components"
        chat["Chat Class"]
        vocos_model["Vocos Model"]
        dvae_model["DVAE Model"]
        embed_model["Embed Model"]
        gpt_model["GPT Model"]
        tokenizer["Tokenizer"]
        speaker["Speaker"]
        decoder_model["Decoder Model"]
    end
    
    chat -->|"initializes"| config
    
    path -->|"model paths"| chat
    
    vocos -->|"feature extractor\nbackbone\nhead config"| vocos_model
    dvae -->|"encoder/decoder\nVQ config"| dvae_model
    decoder -->|"model architecture"| decoder_model
    gpt -->|"model architecture"| gpt_model
    embed -->|"embedding dimensions\ntoken counts"| embed_model
    
    config -->|"spk_stat"| speaker
```

Sources: [ChatTTS/core.py:65-162](), [ChatTTS/core.py:274-382]()

### Configuration Usage Workflow

The following sequence illustrates how configuration is applied when initializing and loading models:

1. The `Chat` class is instantiated, creating a default `Config` object
2. When `load()` is called, the configuration is used to:
   - Locate model assets (using `Path` config)
   - Initialize model architectures with their respective configurations
   - Set up vocoder settings via the `Vocos` config
   - Configure speaker embeddings using the `spk_stat` parameter

This happens specifically in the `_load` method of the `Chat` class where configuration values are passed to the model initialization functions:

```python
# Model initialization using configuration
vocos = (
    Vocos(feature_extractor=feature_extractor, backbone=backbone, head=head)
    .to(device)
    .eval()
)

dvae = DVAE(
    decoder_config=asdict(self.config.dvae.decoder),
    encoder_config=asdict(self.config.dvae.encoder),
    vq_config=asdict(self.config.dvae.vq),
    dim=self.config.dvae.decoder.idim,
    coef=coef,
    device=dvae_device,
)

gpt = GPT(
    gpt_config=asdict(self.config.gpt),
    embed=self.embed,
    use_flash_attn=use_flash_attn,
    use_vllm=use_vllm,
    device=device,
    device_gpt=self.device_gpt,
    logger=self.logger,
)
```

Sources: [ChatTTS/core.py:274-359]()

## Configuration Access in Code

The configuration is primarily accessed in two ways:

1. **Direct attribute access**: Components access configuration parameters directly through the nested structure:
   ```python
   hidden_size = self.config.gpt.hidden_size
   ```

2. **Dictionary conversion**: For passing configurations to functions, `asdict()` is often used to convert dataclasses to dictionaries:
   ```python
   gpt_config = asdict(self.config.gpt)
   ```

This can be seen in action when the configuration is used to initialize model components:

```python
# Convert path configurations to dictionary for _load method
self._load(
    device=device,
    compile=compile,
    coef=coef,
    use_flash_attn=use_flash_attn,
    use_vllm=use_vllm,
    experimental=experimental,
    **{
        k: os.path.join(download_path, v)
        for k, v in asdict(self.config.path).items()
    },
)
```

Sources: [ChatTTS/core.py:136-162]()

## Summary

The configuration system in ChatTTS provides a well-structured, hierarchical approach to managing settings for all components of the text-to-speech pipeline. By using Python's dataclasses, the system maintains clean, type-hinted configuration objects with sensible defaults. The configuration is initialized as part of the `Chat` class and is used consistently throughout the codebase to configure model components.

This architecture allows for:
1. Centralized configuration management
2. Clean organization of related settings
3. Type-hinted parameters with default values
4. Easy access to configuration values
5. Simple conversion to dictionaries for function arguments

The configuration system follows good software design principles by separating configuration from implementation, making the codebase more maintainable and easier to customize.

---

# Page: Model Components

# Model Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatTTS/core.py](ChatTTS/core.py)
- [ChatTTS/model/dvae.py](ChatTTS/model/dvae.py)
- [ChatTTS/model/gpt.py](ChatTTS/model/gpt.py)

</details>



This document provides a detailed overview of the core machine learning model components that make up the ChatTTS text-to-speech system. It focuses on the individual models, their architectures, and how they work together to convert text into natural-sounding speech. For information about the overall system architecture, see [Core Architecture](#2).

## Model Component Overview

ChatTTS employs a multi-stage model pipeline that transforms text into speech through several specialized components:

```mermaid
graph TD
    subgraph "Model Components"
        direction LR
        Tokenizer["Tokenizer"]
        GPT["GPT Model"]
        DVAE["DVAE"]
        Vocos["Vocos"]
        Embed["Embed"]
        Speaker["Speaker"]
    end

    Tokenizer -->|"Tokenized text"| GPT
    Embed -->|"Embeddings"| GPT
    Speaker -->|"Voice characteristics"| GPT
    GPT -->|"Audio codes"| DVAE
    DVAE -->|"Mel spectrogram"| Vocos
```

The model components work together in a sequential pipeline during inference, with each handling a specific transformation:

1. **Tokenizer**: Converts text into token IDs for model processing
2. **Embed**: Provides embeddings for text and audio tokens
3. **GPT**: Processes text and generates discrete audio codes
4. **Speaker**: Provides voice embeddings to control speaking style
5. **DVAE**: Converts discrete audio codes into mel spectrograms
6. **Vocos**: Transforms mel spectrograms into audio waveforms

Sources: [ChatTTS/core.py:16-26](), [ChatTTS/core.py:136-147]()

## Component Initialization and Loading

All model components are loaded and initialized in the `_load` method of the `Chat` class. Each component is configured according to specifications and loaded from pretrained checkpoints:

```mermaid
sequenceDiagram
    participant Chat
    participant Vocos
    participant DVAE
    participant Embed
    participant GPT
    participant Speaker
    participant Tokenizer

    Chat->>Vocos: Initialize & load weights
    Note over Vocos: feature_extractor, backbone, head
    Chat->>DVAE: Initialize & load weights
    Note over DVAE: decoder, encoder, vq components
    Chat->>Embed: Initialize & load weights
    Note over Embed: text & audio embeddings
    Chat->>GPT: Initialize & load weights
    Note over GPT: LlamaModel with custom heads
    Chat->>Speaker: Initialize
    Note over Speaker: Speaker embeddings
    Chat->>Tokenizer: Load
    Note over Tokenizer: Tokenization methods
```

Sources: [ChatTTS/core.py:274-382]()

## GPT Model

The GPT model is the central component responsible for text refinement and audio code generation. It's based on a LLaMA architecture adapted for text-to-speech:

```mermaid
graph TD
    subgraph "GPT Model Architecture"
        InputEmbed["Input Embedding"]
        LlamaLayers["LlamaModel Layers"]
        TextHead["Text Output Head"]
        CodeHeads["Audio Code Output Heads (Num VQ)"]
    end

    InputEmbed -->|"Hidden states"| LlamaLayers
    LlamaLayers -->|"Text mode"| TextHead
    LlamaLayers -->|"Audio mode"| CodeHeads
    
    Style TextHead fill:white,stroke:black
    Style CodeHeads fill:white,stroke:black
    Style LlamaLayers fill:white,stroke:black
    Style InputEmbed fill:white,stroke:black
```

The GPT component has two operational modes:
- **Text refinement mode**: Processes input text to improve prosody and pronunciation
- **Audio code generation mode**: Generates discrete audio tokens that represent speech

Key attributes of the GPT model:
- Uses the transformer-based LLaMA architecture
- Supports optimizations like flash attention and vLLM for faster inference
- Generates multiple streams of audio codes (one per VQ layer)
- Configurable generation parameters (temperature, top-P, repetition penalty)

Sources: [ChatTTS/model/gpt.py:21-102](), [ChatTTS/model/gpt.py:316-618]()

## DVAE (Discrete Variational Autoencoder)

The DVAE (Discrete Variational Autoencoder) is responsible for converting between discrete audio codes and mel spectrograms:

```mermaid
graph TD
    subgraph "DVAE Architecture"
        VQLayer["GFSQ Vector Quantization"]
        Decoder["DVAEDecoder"]
        ConvOut["Output Conv"]
    end

    AudioCodes["Audio Codes"] -->|"Input"| VQLayer
    VQLayer -->|"Embedded Features"| Decoder
    Decoder -->|"Hidden Features"| ConvOut
    ConvOut -->|"Mel Spectrogram"| MelSpec["Mel Spectrogram"]
    
    Style VQLayer fill:white,stroke:black
    Style Decoder fill:white,stroke:black
    Style ConvOut fill:white,stroke:black
```

The DVAE component consists of:

1. **Vector Quantization Layer (GFSQ)**:
   - Transforms discrete codes into continuous vector space
   - Uses Grouped Residual FSQ for effective audio representation

2. **Decoder**:
   - ConvNeXt-based architecture for high-quality mel generation
   - Multi-layer network with dilated convolutions
   
3. **Output Convolution**:
   - Projects hidden features to the mel-spectrogram space
   - Applies scaling coefficients for proper mel range

The DVAE can operate in both encode (speech to codes) and decode (codes to speech) modes, though decode mode is primarily used during inference.

Sources: [ChatTTS/model/dvae.py:209-304](), [ChatTTS/model/dvae.py:131-172]()

## Vocos Vocoder

Vocos is a neural vocoder that converts mel spectrograms into audio waveforms. It uses a sophisticated architecture designed for high-quality speech synthesis:

```mermaid
graph TD
    subgraph "Vocos Architecture"
        FeatureExtractor["FeatureExtractor"]
        Backbone["Backbone"]
        FourierHead["FourierHead"]
    end

    MelSpec["Mel Spectrogram"] -->|"Input"| FeatureExtractor
    FeatureExtractor -->|"Features"| Backbone
    Backbone -->|"Hidden Features"| FourierHead
    FourierHead -->|"Fourier Coefficients"| Waveform["Audio Waveform"]
    
    Style FeatureExtractor fill:white,stroke:black
    Style Backbone fill:white,stroke:black
    Style FourierHead fill:white,stroke:black
```

Vocos is initialized with three main components:
- **Feature Extractor**: Processes input mel spectrograms
- **Backbone**: Processes extracted features through a neural network
- **Fourier Head**: Transforms processed features into waveforms

The Vocos vocoder is implemented as an external dependency and loaded with pre-trained weights.

Sources: [ChatTTS/core.py:296-315]()

## Embed and Tokenizer

The Embed and Tokenizer components handle text and audio token representations:

```mermaid
graph TD
    subgraph "Tokenization & Embedding"
        TokenizerComponent["Tokenizer"]
        EmbedComponent["Embed"]
    end
    
    Text["Text Input"] -->|"Encode"| TokenizerComponent
    TokenizerComponent -->|"Token IDs"| EmbedComponent
    EmbedComponent -->|"Embeddings"| GPTInput["GPT Input"]
    
    Style TokenizerComponent fill:white,stroke:black
    Style EmbedComponent fill:white,stroke:black
```

**Tokenizer**:
- Converts text to token IDs for model processing
- Handles special tokens for text refinement and audio generation
- Provides methods for encoding and decoding text

**Embed**:
- Contains embedding layers for text and audio tokens
- Contains output projection heads for text and audio token prediction
- Shared between GPT model's input and output layers

Sources: [ChatTTS/core.py:334-342](), [ChatTTS/core.py:376-378]()

## Speaker Management

The Speaker component handles voice characteristics and speaker embedding:

```mermaid
graph TD
    subgraph "Speaker Management"
        SpeakerComponent["Speaker"]
        SampleRandom["sample_random()"]
        EncodePrompt["encode_prompt()"]
        ApplyEmb["apply()"]
    end
    
    SampleRandom -->|"Random speaker"| GPTInput["GPT Input"]
    AudioWav["Audio Sample"] -->|"Extract voice"| EncodePrompt
    EncodePrompt -->|"Speaker embedding"| GPTInput
    SpeakerID["Speaker ID"] -->|"Voice selection"| ApplyEmb
    ApplyEmb -->|"Apply to embedding"| GPTInput
    
    Style SpeakerComponent fill:white,stroke:black
    Style SampleRandom fill:white,stroke:black
    Style EncodePrompt fill:white,stroke:black
    Style ApplyEmb fill:white,stroke:black
```

The Speaker component:
- Provides methods to select random speakers
- Can extract speaker characteristics from audio samples
- Applies speaker embeddings during inference
- Controls voice characteristics of generated speech

Sources: [ChatTTS/core.py:175-179](), [ChatTTS/core.py:359-362]()

## Inference Data Flow

During inference, data flows through the model components in a specific sequence:

```mermaid
sequenceDiagram
    participant Text as "Text Input"
    participant Normalizer
    participant GPT
    participant DVAE
    participant Vocos
    participant Audio as "Audio Output"
    
    Text->>Normalizer: Raw text
    Normalizer->>GPT: Normalized text
    Note over GPT: Optional text refinement
    GPT->>GPT: Generate audio codes
    GPT->>DVAE: Discrete audio codes
    DVAE->>Vocos: Mel spectrogram
    Vocos->>Audio: Waveform
```

The inference pipeline involves:
1. **Text Normalization**: Cleaning and standardizing input text
2. **Text Refinement** (optional): Improving prosody and pronunciation
3. **Audio Code Generation**: Creating discrete representations of speech
4. **Mel Generation**: Converting codes to mel spectrograms
5. **Waveform Synthesis**: Generating the final audio

Sources: [ChatTTS/core.py:384-502](), [ChatTTS/core.py:207-268]()

## Component Memory and Performance Considerations

Each model component has different memory requirements and performance characteristics:

| Component | Typical Memory Usage | Device Considerations | Notes |
|-----------|---------------------|------------------------|-------|
| GPT       | Highest             | GPU for best performance | Can use flash attention or vLLM for optimization |
| DVAE      | Medium              | GPU preferred, CPU fallback for some operations | MelSpectrogram computation on CPU for NPU devices |
| Vocos     | Medium              | CPU for MPS/NPU systems | Complex operations not supported on all hardware |
| Speaker   | Low                 | Same as GPT | Integrated with GPT operation |
| Embed     | Low                 | Same as GPT | Shared with GPT |
| Tokenizer | Very Low            | CPU | Minimal computational requirements |

Sources: [ChatTTS/core.py:290-293](), [ChatTTS/core.py:319-320](), [ChatTTS/core.py:503-508]()

## Model Configuration

Models are configured through a hierarchical configuration system defined in the `Config` class:

```mermaid
classDiagram
    class Config {
        +Path path
        +Decoder decoder
        +DVAE dvae
        +GPT gpt
        +Embed embed
        +Vocos vocos
    }
    
    class GPT {
        +int hidden_size
        +int intermediate_size
        +int num_attention_heads
        +int num_hidden_layers
        +bool use_cache
        +int max_position_embeddings
        +int spk_emb_dim
        +int num_audio_tokens
        +int num_text_tokens
        +int num_vq
    }
    
    class DVAE {
        +dict decoder
        +dict encoder
        +dict vq
    }
    
    class Vocos {
        +dict feature_extractor
        +dict backbone
        +dict head
    }
    
    Config "1" *-- "1" GPT
    Config "1" *-- "1" DVAE
    Config "1" *-- "1" Vocos
```

Each model component's configuration specifies its architecture, sizes, and operational parameters. For more details on the configuration system, see [Configuration System](#2.2).

Sources: [ChatTTS/core.py:36](), [ChatTTS/core.py:296-301]()

---

# Page: GPT Model

# GPT Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatTTS/model/gpt.py](ChatTTS/model/gpt.py)
- [ChatTTS/model/velocity/__init__.py](ChatTTS/model/velocity/__init__.py)
- [ChatTTS/model/velocity/model_runner.py](ChatTTS/model/velocity/model_runner.py)
- [ChatTTS/model/velocity/sampler.py](ChatTTS/model/velocity/sampler.py)

</details>



## Purpose and Scope

This document details the GPT (Generative Pre-trained Transformer) model component within ChatTTS. The GPT model serves as the central neural component responsible for both text refinement and audio code generation in the text-to-speech pipeline. It takes normalized text as input and produces discrete audio codes that will be processed by subsequent components.

For information about the audio decoding process that follows, see [DVAE and Audio Processing](#3.2).

## Architecture Overview

The GPT model in ChatTTS is based on the Llama architecture from Hugging Face's Transformers library. It's designed to operate in two modes:

1. **Text refinement mode** - Enhances the input text for better pronunciation and prosody
2. **Audio code generation mode** - Converts text into discrete audio representations

```mermaid
flowchart TB
    subgraph "GPT Model Architecture"
        direction TB
        Input["Input Embeddings"] --> LlamaModel
        
        subgraph LlamaModel["Llama Transformer"]
            direction TB
            Layers["Multiple Transformer Layers"]
        end
        
        LlamaModel --> ModeSwitch{"Operating Mode"}
        ModeSwitch -->|"Text Mode"| TextHead["Text Projection Head"]
        ModeSwitch -->|"Audio Mode"| CodeHead["Audio Code Projection Head"]
        
        TextHead --> TextOutput["Refined Text Tokens"]
        CodeHead --> CodeOutput["Audio Code Tokens"]
        
        Speaker["Speaker Embedding"] --> Input
    end
    
    style LlamaModel stroke-width:2px
    style ModeSwitch stroke-width:2px
```

Sources: [ChatTTS/model/gpt.py:21-68]()

## Model Initialization and Configuration

The GPT model is initialized with:

- A configuration dictionary specifying model dimensions and parameters
- An embedding module for token and speaker embeddings
- Device specifications for optimized execution

Key configuration parameters include:

| Parameter | Description |
|-----------|-------------|
| `hidden_size` | Dimension of model's hidden states |
| `num_attention_heads` | Number of attention heads in transformer |
| `num_hidden_layers` | Number of transformer layers |
| `max_position_embeddings` | Maximum sequence length model can handle |
| `num_audio_tokens` | Size of audio token vocabulary |
| `num_text_tokens` | Size of text token vocabulary |
| `num_vq` | Number of VQ (Vector Quantized) codebooks |
| `spk_emb_dim` | Speaker embedding dimension |

```mermaid
classDiagram
    class GPT {
        +LlamaModel gpt
        +Embed embed
        +int num_vq
        +int num_audio_tokens
        +int num_text_tokens
        +bool use_flash_attn
        +bool is_te_llama
        +bool is_vllm
        +load_pretrained()
        +prepare()
        +generate()
    }
    
    class LlamaModel {
        +LlamaConfig config
        +int hidden_size
        +int num_layers
        +Attention attention
        +Multiple layers
    }
    
    class Embed {
        +emb_code[]
        +emb_text
        +head_text
        +head_code[]
    }
    
    GPT --> LlamaModel : "uses"
    GPT --> Embed : "uses"
```

Sources: [ChatTTS/model/gpt.py:21-58](), [ChatTTS/model/gpt.py:113-129]()

## Loading and Preparation

The model supports multiple loading mechanisms:

1. **Standard loading** - Loads pretrained weights from a local directory
2. **vLLM loading** - On Linux systems, uses vLLM for optimized inference
3. **TELlama loading** - For NVIDIA GPUs, offers experimental acceleration

After loading, the model can be prepared with optional optimizations:

- Flash Attention 2 for faster attention computation
- PyTorch compilation for accelerated execution

```mermaid
flowchart TD
    Start["load_pretrained()"] --> CheckPlatform{"Is Linux and vLLM?"}
    
    CheckPlatform -->|"Yes"| LoadVLLM["Load using vLLM"]
    CheckPlatform -->|"No"| LoadHF["Load from HuggingFace"]
    
    LoadHF --> CheckExperimental{"Experimental and CUDA?"}
    CheckExperimental -->|"Yes"| TryTELlama["Try TELlamaModel"]
    CheckExperimental -->|"No"| UseStandard["Use standard LlamaModel"]
    
    TryTELlama -->|"Success"| UseTELlama["Use accelerated TELlamaModel"]
    TryTELlama -->|"Failure"| UseStandard
    
    LoadVLLM --> Done["Model Ready"]
    UseTELlama --> Done
    UseStandard --> Done
    
    Done --> PrepareModel["prepare()"]
    PrepareModel --> CheckFlashAttn{"Use Flash Attention?"}
    CheckFlashAttn -->|"Yes"| EnableFlashAttn["Convert to float16 and enable Flash Attention"]
    CheckFlashAttn -->|"No"| SkipFlashAttn["Skip Flash Attention"]
    
    EnableFlashAttn --> CheckCompile{"Compile model?"}
    SkipFlashAttn --> CheckCompile
    
    CheckCompile -->|"Yes"| CompileModel["Apply torch.compile"]
    CheckCompile -->|"No"| SkipCompile["Skip compilation"]
    
    CompileModel --> ModelReady["Model Ready for Inference"]
    SkipCompile --> ModelReady
```

Sources: [ChatTTS/model/gpt.py:59-101](), [ChatTTS/model/gpt.py:131-139]()

## Generation Process

The heart of the GPT model is its `generate` method, which performs autoregressive generation of either text tokens or audio codes:

```mermaid
flowchart TB
    Start["Generate"] --> PrepareInputs["Prepare inputs and buffers"]
    PrepareInputs --> GenerationLoop["Start generation loop"]
    
    subgraph "Per-token generation"
        direction TB
        PrepareGenInputs["Prepare generation inputs"] --> ApplyEmbeddings["Apply embeddings"]
        ApplyEmbeddings --> RunTransformer["Run transformer model"]
        RunTransformer --> GetLogits["Get logits from projection head"]
        GetLogits --> ProcessLogits["Apply temperature and processors"]
        ProcessLogits --> SampleToken["Sample next token"]
        SampleToken --> CheckEOS{"Is EOS token?"}
        CheckEOS -->|"Yes"| MarkFinished["Mark sequence as finished"]
        CheckEOS -->|"No"| Continue["Continue generation"]
        MarkFinished --> CheckAllFinished{"All sequences finished?"}
        Continue --> CheckAllFinished
        CheckAllFinished -->|"Yes"| Exit["Exit loop"]
        CheckAllFinished -->|"No"| NextToken["Process next token"]
    end
    
    GenerationLoop --> PrepareGenInputs
    Exit --> ReturnResults["Return generation results"]
```

Sources: [ChatTTS/model/gpt.py:315-618]()

### Generation Control Parameters

The generation process can be controlled through various parameters:

| Parameter | Description |
|-----------|-------------|
| `temperature` | Controls randomness in sampling (higher = more random) |
| `max_new_token` | Maximum number of tokens to generate |
| `min_new_token` | Minimum number of tokens to generate before allowing EOS token |
| `logits_processors` | Custom functions to modify logits before sampling |
| `infer_text` | Whether to generate text (True) or audio codes (False) |
| `stream` | Enable streaming mode for real-time applications |
| `manual_seed` | Set random seed for reproducible generation |

Sources: [ChatTTS/model/gpt.py:315-336]()

## Text Mode vs Audio Code Mode

The GPT model operates in two distinct modes:

### Text Mode (`infer_text=True`)
- Used for text refinement and enhancement
- Processes input text tokens through the transformer
- Projects output through the text projection head
- Produces refined text tokens

### Audio Code Mode (`infer_text=False`)
- Used for audio code generation
- Processes text through the transformer
- Projects output through multiple audio code projection heads (one per VQ codebook)
- Produces discrete audio codes representing speech characteristics

```mermaid
flowchart LR
    Text["Input Text"] --> Normalizer["Text Normalizer"]
    Normalizer --> GPT["GPT Model"]
    
    subgraph "Generation Modes"
        direction TB
        TextMode["Text Mode"]
        AudioMode["Audio Code Mode"]
    end
    
    GPT --> TextMode
    TextMode --> RefinedText["Refined Text"]
    RefinedText --> GPT
    
    GPT --> AudioMode
    AudioMode --> AudioCodes["Audio Codes"]
    AudioCodes --> DVAE["DVAE Model"]
    
    Speaker["Speaker Embedding"] --> GPT
```

Sources: [ChatTTS/model/gpt.py:437-454](), [ChatTTS/model/gpt.py:458-475]()

## vLLM Integration

For high-performance inference on compatible systems, ChatTTS's GPT model supports vLLM (Very Large Language Model) integration:

```mermaid
flowchart TD
    subgraph "Standard GPT"
        direction TB
        StandardGPT["GPT Llama Model"]
        StandardEmbed["Standard Embeddings"]
        StandardHeads["Standard Projection Heads"]
    end
    
    subgraph "vLLM Implementation"
        direction TB
        LLM["vLLM Model"]
        ModelRunner["ModelRunner"]
        CUDAGraphRunner["CUDA Graph Runner"]
        Sampler["Token Sampler"]
    end
    
    TextInput["Text Input"] --> CheckVLLM{"vLLM Available?"}
    
    CheckVLLM -->|"Yes"| vLLMPath["Use vLLM Path"]
    CheckVLLM -->|"No"| StandardPath["Use Standard Path"]
    
    vLLMPath --> ModelRunner
    ModelRunner --> LLM
    LLM --> Sampler
    ModelRunner --> CUDAGraphRunner
    
    StandardPath --> StandardGPT
    StandardGPT --> StandardHeads
    
    Sampler --> AudioCodes["Audio Codes"]
    StandardHeads --> AudioCodes
```

Key benefits of vLLM include:
- Optimized KV cache management
- CUDA graph capture for faster execution
- Paged attention for efficient memory usage
- Batched inference optimization

Sources: [ChatTTS/model/gpt.py:59-73](), [ChatTTS/model/velocity/model_runner.py:38-597](), [ChatTTS/model/velocity/sampler.py:8-120]()

## Integration with Other Components

The GPT model integrates with several other components in the ChatTTS system:

1. **Embedder (Embed)** - Provides token embeddings and projection heads
2. **Speaker System** - Provides speaker embeddings for voice customization
3. **DVAE** - Receives generated audio codes for conversion to mel spectrograms
4. **Normalizer** - Provides normalized text input to the GPT model

```mermaid
flowchart LR
    User["User Input"] --> TextNormalizer["Text Normalizer"]
    TextNormalizer --> GPTModel["GPT Model"]
    
    subgraph "GPT Model Interfaces"
        direction TB
        Embedder["Embed Module"]
        Speaker["Speaker Module"]
    end
    
    Embedder -->|"Token Embeddings\nProjection Heads"| GPTModel
    Speaker -->|"Speaker Embeddings"| GPTModel
    
    GPTModel -->|"Audio Codes"| DVAE["DVAE"]
    DVAE -->|"Mel Spectrogram"| Vocos["Vocos"]
    Vocos -->|"Waveform"| Audio["Audio Output"]
```

Sources: [ChatTTS/model/gpt.py:21-58](), [ChatTTS/model/gpt.py:54-57]()

## Performance Optimization Options

The GPT model in ChatTTS includes several optimization options:

| Optimization | Description | Activation |
|--------------|-------------|------------|
| Flash Attention 2 | Faster attention computation | Set `use_flash_attn=True` |
| PyTorch Compilation | JIT compilation for faster execution | Call `prepare(compile=True)` |
| TELlamaModel | NVIDIA-optimized implementation | Set `experimental=True` on CUDA devices |
| vLLM | High-performance LLM inference | Set `use_vllm=True` on Linux systems |
| Device Placement | Control GPU/CPU placement | Set `device` and `device_gpt` parameters |
| CUDA Graph | Optimized CUDA execution graphs | Automatic with vLLM on compatible systems |

Sources: [ChatTTS/model/gpt.py:42-50](), [ChatTTS/model/gpt.py:131-139](), [ChatTTS/model/gpt.py:84-101]()

## Implementation Details

The GPT model's implementation is carefully structured to handle both efficient inference and flexible generation:

### Key Implementation Features

1. **Context Management** - A Context class for managing interrupt signals during generation
2. **Generation Preparation** - Helper methods for preparing generation inputs and outputs
3. **Autoregressive Sampling** - Efficient token-by-token autoregressive generation
4. **Streaming Support** - Ability to yield partial results during generation
5. **Memory Management** - Explicit tensor cleanup to manage memory usage

Sources: [ChatTTS/model/gpt.py:103-111](), [ChatTTS/model/gpt.py:161-313](), [ChatTTS/model/gpt.py:315-618]()

## Summary

The GPT model is a central component in the ChatTTS system, bridging text processing and audio synthesis through a powerful transformer-based architecture. It leverages modern language model techniques for both text refinement and audio code generation, with support for various optimization options to maximize performance across different hardware configurations.

---

# Page: DVAE and Audio Processing

# DVAE and Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatTTS/model/dvae.py](ChatTTS/model/dvae.py)
- [tools/audio/np.py](tools/audio/np.py)

</details>



## Purpose and Overview

The Discrete Variational Autoencoder (DVAE) module is a critical component of the ChatTTS system responsible for converting between audio codes (discrete representations) and mel spectrograms (continuous representations). It serves as the intermediate layer between the GPT model's code generation and the Vocos vocoder's waveform synthesis. 

For information about the GPT model that generates the audio codes, see [GPT Model](#3.1). For information about the overall Text-to-Speech pipeline, see [Text-to-Speech Pipeline](#2.1).

Sources: [ChatTTS/model/dvae.py:209-304]()

## DVAE Architecture Overview

```mermaid
flowchart TD
    subgraph "DVAE Architecture"
        Input["Input Source"]
        Input --> |"Encoding Mode"| Encoder["Encoder Path"]
        Input --> |"Decoding Mode"| Decoder["Decoder Path"]
        
        subgraph "Encoder Path (Audio → Codes)"
            AudioIn["Audio Input"] --> MelSpec["MelSpectrogramFeatures"]
            MelSpec --> NormMel["Normalized Mel"]
            NormMel --> DownConv["Downsample Conv"]
            DownConv --> EncBlocks["Encoder Blocks"]
            EncBlocks --> VQ["Vector Quantization (GFSQ)"]
            VQ --> DiscreteTokens["Discrete Tokens"]
        end
        
        subgraph "Decoder Path (Codes → Audio)"
            CodeIn["Audio Codes Input"] --> Embedder["GFSQ._embed()"]
            Embedder --> Reshape["Reshape Features"]
            Reshape --> DecBlocks["Decoder Blocks"]
            DecBlocks --> OutConv["Output Conv"]
            OutConv --> MelOut["Mel Spectrogram Output"]
        end
    end
```

The DVAE operates in two modes:
1. **Encoding mode**: Converts raw audio to discrete tokens (used during training or for analyzing audio samples)
2. **Decoding mode**: Converts discrete tokens to mel spectrograms (primary use during inference)

Sources: [ChatTTS/model/dvae.py:209-304](), [ChatTTS/model/dvae.py:261-297]()

## Core Components of the DVAE

```mermaid
classDiagram
    class DVAE {
        +coef: tensor
        +encoder: DVAEDecoder (optional)
        +decoder: DVAEDecoder
        +vq_layer: GFSQ
        +load_pretrained()
        +forward(inp, mode)
        +sample_audio(wav)
    }
    
    class DVAEDecoder {
        +conv_in: Sequential
        +decoder_block: ModuleList
        +conv_out: Conv1d
        +forward(x)
    }
    
    class GFSQ {
        +quantizer: GroupedResidualFSQ
        +_embed(x)
        +forward(x)
    }
    
    class MelSpectrogramFeatures {
        +mel_spec: MelSpectrogram
        +forward(audio)
    }
    
    class ConvNeXtBlock {
        +dwconv: Conv1d
        +norm: LayerNorm
        +pwconv1: Linear
        +pwconv2: Linear
        +forward(x)
    }
    
    DVAE --> DVAEDecoder : "contains"
    DVAE --> GFSQ : "contains vq_layer"
    DVAE --> MelSpectrogramFeatures : "contains"
    DVAEDecoder --> ConvNeXtBlock : "contains multiple"
```

The DVAE is implemented as a PyTorch module composed of several interconnected components:

1. **DVAEDecoder**: Neural network for encoding or decoding audio representations
2. **GFSQ**: Quantization layer that converts continuous representations to discrete tokens
3. **MelSpectrogramFeatures**: Processes raw audio into mel spectrograms
4. **ConvNeXtBlock**: Building block for the neural network architecture

Sources: [ChatTTS/model/dvae.py:14-66](), [ChatTTS/model/dvae.py:69-129](), [ChatTTS/model/dvae.py:131-172](), [ChatTTS/model/dvae.py:175-207](), [ChatTTS/model/dvae.py:209-304]()

## Audio Processing Pipeline

```mermaid
flowchart LR
    subgraph "Encoding (Audio → Codes)"
        AudioSample["Raw Audio"] --> PreprocessMel["preprocessor_mel"]
        PreprocessMel --> |"Mel Spectrogram"| Normalize["Normalize with coef"]
        Normalize --> Downsample["downsample_conv"]
        Downsample --> EncoderProc["encoder"]
        EncoderProc --> QuantizeVQ["vq_layer"]
        QuantizeVQ --> |"Discrete Codes"| CodeOutput["Audio Codes"]
    end
    
    subgraph "Decoding (Codes → Mel)"
        CodeInput["Audio Codes"] --> EmbedVQ["vq_layer._embed()"]
        EmbedVQ --> Reshape["reshape features"]
        Reshape --> DecoderProc["decoder"]
        DecoderProc --> OutputConv["out_conv"]
        OutputConv --> ScaleCoef["Scale with coef"]
        ScaleCoef --> |"Mel Spectrogram"| MelOutput["Mel Spectrogram"]
    end
```

The audio processing pipeline involves two main paths:

### Encoding Path (For Audio Analysis)
1. Raw audio is converted to mel spectrograms using `MelSpectrogramFeatures`
2. Mel spectrograms are normalized using pre-calculated coefficients
3. Normalized features are downsampled and processed through the encoder
4. The encoder output is quantized to discrete codes using the `GFSQ` layer

### Decoding Path (During TTS Inference)
1. Discrete codes from the GPT model are embedded using the `GFSQ` layer
2. Embedded features are reshaped and processed through the decoder
3. The decoder output is converted to mel spectrograms using output convolution
4. Mel spectrograms are scaled using pre-calculated coefficients

Sources: [ChatTTS/model/dvae.py:261-304]()

## Vector Quantization with GFSQ

The GFSQ (Grouped Feature Scalar Quantization) component is responsible for converting between continuous and discrete representations:

```mermaid
flowchart TD
    subgraph "Vector Quantization (GFSQ)"
        InputFeature["Continuous Features"] --> Transpose["Transpose if needed"]
        Transpose --> GroupResidualFSQ["GroupedResidualFSQ"]
        GroupResidualFSQ --> DiscreteIndices["Discrete Indices"]
        
        EmbedInput["Discrete Indices"] --> EmbedLookup["Embedding Lookup"]
        EmbedLookup --> OutputFeatures["Continuous Features"]
    end
```

Key features of the GFSQ implementation:
- Uses `GroupedResidualFSQ` from the `vector_quantize_pytorch` library
- Supports multiple quantization levels and groups
- Provides bidirectional conversion between continuous features and discrete indices
- Organizes features into groups (G) with multiple residual quantizers (R)

Sources: [ChatTTS/model/dvae.py:69-129]()

## DVAEDecoder Architecture

The `DVAEDecoder` is a convolutional neural network based on ConvNeXt blocks that processes audio features:

```mermaid
flowchart LR
    Input["Input Features"] --> ConvIn["conv_in\n(Conv1d layers)"]
    ConvIn --> Blocks["decoder_block\n(ConvNeXt Blocks)"]
    Blocks --> ConvOut["conv_out\n(Conv1d)"]
    ConvOut --> Output["Output Features"]
    
    subgraph "ConvNeXtBlock Structure"
        BlockInput["Input"] --> DWConv["Depthwise Conv\n(dwconv)"]
        DWConv --> Norm["LayerNorm\n(norm)"]
        Norm --> PW1["Pointwise Conv 1\n(pwconv1)"]
        PW1 --> GELU["GELU Activation\n(act)"]
        GELU --> PW2["Pointwise Conv 2\n(pwconv2)"]
        PW2 --> WeightScale["Weight Scaling\n(optional)"]
        WeightScale --> Residual["Add Residual\nConnection"]
    end
```

The `DVAEDecoder` features:
- Convolutional input layer for initial feature processing
- Multiple `ConvNeXtBlock` modules for feature transformation
- Configurable parameters for depth, hidden dimensions, and kernel size
- Memory-efficient implementation with in-place operations
- Output convolution for final projection

Sources: [ChatTTS/model/dvae.py:14-66](), [ChatTTS/model/dvae.py:131-172]()

## Mel Spectrogram Generation

The `MelSpectrogramFeatures` class handles conversion from raw audio to mel spectrograms:

```mermaid
flowchart LR
    AudioInput["Audio Input"] --> MelSpec["torchaudio.transforms.MelSpectrogram"]
    MelSpec --> LogScale["Log Scale\n(with clipping)"]
    LogScale --> MelFeatures["Mel Features"]
```

Key parameters for the mel spectrogram generation:
- Sample rate: 24000 Hz (default)
- FFT size: 1024 (default)
- Hop length: 256 (default)
- Number of mel bands: 100 (default)
- Supports different padding modes ("center" or "same")

Sources: [ChatTTS/model/dvae.py:175-207]()

## Audio Format Handling

The repository includes utilities for audio format conversion:

```mermaid
flowchart LR
    FloatAudio["Float Audio\n(-1.0 to 1.0)"] --> Normalize["Calculate Normalization Factor"]
    Normalize --> Scale["Scale to Int16 Range"]
    Scale --> Int16Audio["Int16 Audio\n(-32767 to 32767)"]
```

The `float_to_int16` function in `tools/audio/np.py` provides optimized conversion from floating-point audio to the int16 format commonly used for audio file formats. It uses Numba's JIT compilation for performance.

Sources: [tools/audio/np.py:7-11]()

## Integration with ChatTTS System

```mermaid
flowchart LR
    subgraph "ChatTTS Pipeline"
        TextInput["Text Input"] --> GPTModel["GPT Model"]
        GPTModel --> |"Audio Codes"| DVAE["DVAE"]
        DVAE --> |"Mel Spectrogram"| Vocos["Vocos"]
        Vocos --> |"Waveform"| AudioOutput["Audio Output"]
    end
    
    subgraph "DVAE Internals"
        Codes["Audio Codes"] --> Embed["GFSQ Embedding"]
        Embed --> DVAEDecoding["Decoder Processing"]
        DVAEDecoding --> MelOutput["Mel Spectrogram"]
    end
```

The DVAE component plays a crucial bridging role in the ChatTTS pipeline:

1. It receives discrete audio codes from the GPT model
2. Converts these codes to mel spectrograms using the decoder path
3. Passes the mel spectrograms to the Vocos vocoder for final waveform synthesis

During inference, the DVAE operates primarily in decoding mode, transforming the discrete tokens from the GPT model into the continuous mel spectrogram representation required by the Vocos vocoder.

Sources: [ChatTTS/model/dvae.py:209-304](), [ChatTTS/model/dvae.py:261-297]()

## Loading Pre-trained Models

The DVAE model supports loading pre-trained weights from safetensors format:

```python
# Example loading process
dvae = DVAE(decoder_config, encoder_config, vq_config)
dvae.load_pretrained("path/to/weights.safetensors", device)
```

The `load_pretrained` method enables efficient loading of model weights, moving them to the specified device (CPU or GPU) for inference.

Sources: [ChatTTS/model/dvae.py:255-259]()

---

# Page: Tokenization and Text Processing

# Tokenization and Text Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatTTS/model/tokenizer.py](ChatTTS/model/tokenizer.py)
- [ChatTTS/norm.py](ChatTTS/norm.py)
- [ChatTTS/utils/gpu.py](ChatTTS/utils/gpu.py)
- [tests/#655.py](tests/#655.py)
- [tools/normalizer/__init__.py](tools/normalizer/__init__.py)
- [tools/normalizer/en.py](tools/normalizer/en.py)
- [tools/normalizer/zh.py](tools/normalizer/zh.py)

</details>



This document explains how the ChatTTS system handles text input, focusing on tokenization and text normalization processes. These components are crucial for preparing text input before it's processed by the GPT model for speech generation. For information about the GPT model itself, see [GPT Model](#3.1).

## Overview

The tokenization and text processing systems in ChatTTS convert natural language text into a format suitable for the neural TTS models. This involves two main components:

1. **Normalizer** - Processes input text to standardize format, handle special characters, and improve pronunciation
2. **Tokenizer** - Converts normalized text into token IDs that the GPT model can process

```mermaid
flowchart LR
    subgraph "Text Processing Pipeline"
        direction LR
        input["Raw Input Text"] --> normalizer["Normalizer"]
        normalizer --> tokenizer["Tokenizer"]
        tokenizer --> gpt["GPT Model"]
    end
    
    subgraph "Normalizer Functions"
        direction TB
        lang_detect["Language Detection"] --> lang_norm["Language-specific Normalization"]
        lang_norm --> char_replace["Character Replacement"]
        char_replace --> homophone["Homophone Replacement"]
        homophone --> invalid_filter["Invalid Character Filtering"]
    end
    
    subgraph "Tokenizer Functions"
        direction TB
        token_encode["Encode Text to IDs"] --> padding["Apply Padding"]
        padding --> mask_gen["Generate Attention Masks"]
        mask_gen --> expand["Expand for Audio Tokens"]
    end
    
    normalizer -.-> lang_detect
    tokenizer -.-> token_encode
```

Sources: [ChatTTS/norm.py:71-253](), [ChatTTS/model/tokenizer.py:16-139]()

## Normalizer

The `Normalizer` class handles text preprocessing to ensure consistency and improve pronunciation quality. It's defined in `ChatTTS/norm.py` and provides a flexible system for text normalization that supports multiple languages.

### Architecture

```mermaid
classDiagram
    class "Normalizer" {
        -Dict[str, Callable] normalizers
        -np.ndarray homophones_map
        -re.Pattern reject_pattern
        -re.Pattern sub_pattern
        -re.Pattern chinese_char_pattern
        -re.Pattern english_word_pattern
        -str.maketrans character_simplifier
        -str.maketrans halfwidth_2_fullwidth
        +__call__(text, do_text_normalization, do_homophone_replacement, lang)
        +register(name, normalizer)
        +unregister(name)
        -_load_homophones_map(map_file_path)
        -_detect_language(sentence)
        -_apply_half2full_map(text)
        -_apply_character_map(text)
    }
    
    class "Language Normalizers" {
        +normalizer_en_nemo_text()
        +normalizer_zh_tn()
    }
    
    class "Special Token Handling" {
        +_split_tags(text)
        +_combine_tags(texts, tags)
    }
    
    "Normalizer" --> "Language Normalizers" : uses
    "Normalizer" --> "Special Token Handling" : uses
```

Sources: [ChatTTS/norm.py:71-202](), [tools/normalizer/en.py:1-12](), [tools/normalizer/zh.py:1-7]()

### Key Features

#### Language Detection and Normalization

The normalizer automatically detects the language of the input text (Chinese or English) and applies the appropriate normalization rules. Users can also manually specify the language.

```python
def _detect_language(self, sentence: str) -> Literal["zh", "en"]:
    chinese_chars = self.chinese_char_pattern.findall(sentence)
    english_words = self.english_word_pattern.findall(sentence)

    if len(chinese_chars) > len(english_words):
        return "zh"
    else:
        return "en"
```

Sources: [ChatTTS/norm.py:246-253]()

#### Language-Specific Normalizers

The system supports pluggable language-specific normalizers that can be registered at runtime:

- For English: Uses the `nemo_text_processing` library
- For Chinese: Uses the `tn.chinese.normalizer` library

These normalizers handle language-specific tasks like expanding numbers, dates, and abbreviations into their spoken forms.

```python
# Example of registering an English normalizer
chat.normalizer.register("en", normalizer_en_nemo_text())
```

Sources: [tools/normalizer/en.py:5-12](), [tools/normalizer/zh.py:4-7](), [tests/#655.py:22-25]()

#### Homophone Replacement

A key feature of the normalizer is its ability to replace characters that might be mispronounced with homophones that have the correct pronunciation. This is particularly important for Chinese text, where characters with the same pronunciation are common.

```python
def _load_homophones_map(self, map_file_path: str) -> np.ndarray:
    with open(map_file_path, "r", encoding="utf-8") as f:
        homophones_map: Dict[str, str] = json.load(f)
    map = np.empty((2, len(homophones_map)), dtype=np.uint32)
    for i, k in enumerate(homophones_map.keys()):
        map[:, i] = (ord(k), ord(homophones_map[k]))
    del homophones_map
    return map
```

Sources: [ChatTTS/norm.py:226-233]()

#### Special Token Preservation

The normalizer preserves special tokens (tags enclosed in square brackets) during the normalization process by splitting the text, normalizing only the non-tag portions, and then recombining.

```python
@jit(nopython=True)
def _split_tags(text: str) -> Tuple[List[str], List[str]]:
    texts: List[str] = []
    tags: List[str] = []
    current_text = ""
    current_tag = ""
    for c in text:
        if c == "[":
            texts.append(current_text)
            current_text = ""
            current_tag = c
        elif current_tag != "":
            current_tag += c
        else:
            current_text += c
        if c == "]":
            tags.append(current_tag)
            current_tag = ""
    if current_text != "":
        texts.append(current_text)
    return texts, tags
```

Sources: [ChatTTS/norm.py:37-57]()

#### Character Simplification and Conversion

The normalizer includes mappings to:
- Convert halfwidth characters to fullwidth (primarily for Chinese text)
- Simplify punctuation to standard forms

This helps ensure consistency in the processed text and improves the quality of speech generation.

Sources: [ChatTTS/norm.py:98-160]()

## Tokenizer

The `Tokenizer` class converts normalized text into token IDs that can be processed by the GPT model. It's defined in `ChatTTS/model/tokenizer.py` and uses `BertTokenizerFast` from the Hugging Face Transformers library.

### Architecture

```mermaid
classDiagram
    class "Tokenizer" {
        -BertTokenizerFast _tokenizer
        -int len
        -int spk_emb_ids
        -int break_0_ids
        -int eos_token
        +encode(text, num_vq, prompt, device)
        +decode(sequences, skip_special_tokens, clean_up_tokenization_spaces)
    }
    
    class "BertTokenizerFast" {
        +encode_plus()
        +batch_decode()
    }
    
    "Tokenizer" --> "BertTokenizerFast" : wraps
```

Sources: [ChatTTS/model/tokenizer.py:16-139]()

### Key Features

#### Text Encoding

The `encode` method converts a list of text strings into token IDs, attention masks, and text masks. It supports:

- Batched encoding of multiple text segments
- Left padding to ensure uniform sequence length
- Handling of prompts for conditional generation
- Expansion for multiple audio tokens

```python
@torch.inference_mode()
def encode(
    self,
    text: List[str],
    num_vq: int,
    prompt: Optional[torch.Tensor] = None,
    device="cpu",
) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    # Method implementation details...
```

Sources: [ChatTTS/model/tokenizer.py:35-126]()

#### Special Tokens

The tokenizer handles several special tokens that control aspects of speech generation:

| Token        | Purpose                               | ID Stored As           |
|--------------|---------------------------------------|------------------------|
| `[spk_emb]`  | Speaker embedding marker             | `spk_emb_ids`          |
| `[break_0]`  | Pause/break marker                   | `break_0_ids`          |
| `[Ebreak]`   | End of sequence marker               | `eos_token`            |
| Others       | Various prosody and emotion controls | Parsed by the tokenizer |

Sources: [ChatTTS/model/tokenizer.py:31-33]()

#### Token Decoding

The `decode` method converts token IDs back into text, which is useful for debugging and visualization:

```python
@torch.inference_mode
def decode(
    self,
    sequences: Union[List[int], List[List[int]]],
    skip_special_tokens: bool = False,
    clean_up_tokenization_spaces: bool = None,
    **kwargs,
):
    return self._tokenizer.batch_decode(
        sequences, skip_special_tokens, clean_up_tokenization_spaces, **kwargs
    )
```

Sources: [ChatTTS/model/tokenizer.py:128-138]()

## Text Processing Pipeline

The complete text processing pipeline combines the normalizer and tokenizer to prepare text for the GPT model:

```mermaid
sequenceDiagram
    participant "User" as U
    participant "Chat" as C
    participant "Normalizer" as N
    participant "Speaker" as S
    participant "Tokenizer" as T
    participant "GPT" as G
    
    U->>C: infer(text)
    C->>N: __call__(text)
    Note over N: Language detection
    Note over N: Apply language-specific normalizer
    Note over N: Character replacement
    Note over N: Homophone replacement
    N-->>C: normalized_text
    
    C->>S: decorate_code_prompts(normalized_text, spk_emb)
    S-->>C: decorated_text
    
    C->>T: encode(decorated_text, num_vq, prompt, device)
    Note over T: Convert text to token IDs
    Note over T: Generate attention masks
    Note over T: Expand for audio tokens
    T-->>C: input_ids, attention_mask, text_mask
    
    C->>G: forward(input_ids, attention_mask)
    Note over G: Generate audio codes
```

Sources: [tests/#655.py:34-92](), [ChatTTS/model/tokenizer.py:35-126](), [ChatTTS/norm.py:163-201]()

### Process Flow

1. Raw text input is received by the `Chat` class
2. The `Normalizer` processes the text to standardize format and improve pronunciation
3. The `Speaker` class adds speaker-specific control tokens
4. The `Tokenizer` converts the normalized and decorated text into token IDs
5. The GPT model receives the tokens and generates audio codes

## Special Tokens and Controls

ChatTTS supports various special tokens that control speech generation characteristics:

| Token Category | Examples                            | Purpose                                |
|----------------|-------------------------------------|----------------------------------------|
| Breaks         | `[break_0]`, `[lbreak]`, `[Ebreak]` | Control pauses and sentence boundaries |
| Emotions       | `[laugh]`                           | Add emotional expressions              |
| Speech styles  | `[oral_2]`                          | Control speaking style                 |
| Speaker        | `[spk_emb]`                         | Specify speaker identity               |
| Special sounds | `[uv_break]`                        | Add non-speech sounds                  |

Special tokens are preserved during normalization and are processed by the tokenizer as specific IDs that the GPT model has been trained to recognize.

Sources: [tests/#655.py:30-86](), [ChatTTS/model/tokenizer.py:31-33]()

## Usage Examples

### Basic Text Normalization

```python
# Initialize normalizer
normalizer = Normalizer("path/to/homophones_map.json")

# Register language-specific normalizers
normalizer.register("en", normalizer_en_nemo_text())
normalizer.register("zh", normalizer_zh_tn())

# Normalize text
normalized_text = normalizer("What is [laugh] your favorite food?", lang="en")
```

### Text Tokenization

```python
# Initialize tokenizer
tokenizer = Tokenizer("path/to/tokenizer")

# Tokenize text
input_ids, attention_mask, text_mask = tokenizer.encode(
    ["What is your favorite food?"],
    num_vq=8,
    device="cuda"
)
```

### Complete Text Processing

```python
# Process text for speech synthesis
text = ["What is [uv_break] your favorite english food?[laugh][lbreak]"]

# Refine text using the GPT model
refined_text = chat.infer(
    text,
    refine_text_only=True,
    params_refine_text=ChatTTS.Chat.RefineTextParams(
        prompt="[oral_2][laugh_0][break_6]",
        manual_seed=12345,
    ),
    split_text=False,
)

# Tokenize for speech generation
input_ids, attention_mask, text_mask = chat.tokenizer.encode(
    chat.speaker.decorate_code_prompts(
        refined_text,
        params.prompt,
        params.txt_smp,
        params.spk_emb,
    ),
    chat.config.gpt.num_vq,
    device=chat.device_gpt,
)
```

Sources: [tests/#655.py:34-70]()

## Integration with Other Components

The tokenization and text processing components integrate with other parts of the ChatTTS system:

1. They receive input from user interfaces or the Python API
2. The normalized and tokenized text feeds into the GPT model
3. Speaker embeddings are integrated during the tokenization process
4. The processed tokens enable the generation of high-quality speech with appropriate prosody and emotion

This integration ensures that text input is properly prepared for speech synthesis, resulting in natural-sounding speech with appropriate pronunciation, rhythm, and expression.

---

# Page: Speaker Management

# Speaker Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatTTS/core.py](ChatTTS/core.py)
- [ChatTTS/model/__init__.py](ChatTTS/model/__init__.py)
- [ChatTTS/model/speaker.py](ChatTTS/model/speaker.py)

</details>



This document details the speaker management system in ChatTTS, which enables voice customization and multi-speaker capabilities. It explains how speaker embeddings are created, sampled, and applied during the text-to-speech generation process. For information about the complete TTS pipeline, see [Text-to-Speech Pipeline](#2.1).

## Overview of Speaker Management

The speaker management system in ChatTTS allows users to control the voice characteristics of generated speech. This is accomplished through speaker embeddings, which are representations of voice characteristics in a high-dimensional vector space. ChatTTS supports:

- Generating random speaker embeddings
- Extracting speaker embeddings from audio samples
- Applying speaker embeddings during inference

```mermaid
flowchart TD
    subgraph "Speaker Management System"
        direction TB
        Speaker["Speaker Class"]
        SpeakerInit["Initialize with means/stds"]
        SampleRandom["Sample random speaker"]
        AudioSample["Extract from audio sample"]
        ApplySpeaker["Apply speaker to generation"]
        Encoding["Speaker encoding/decoding"]
    end

    Speaker --> SpeakerInit
    Speaker --> SampleRandom
    Speaker --> AudioSample
    Speaker --> ApplySpeaker
    Speaker --> Encoding

    User["User"] -->|"Random voice request"| SampleRandom
    User -->|"Voice cloning request"| AudioSample
    AudioSample --> Encoding
    SampleRandom --> Encoding
    
    Encoding -->|"Speaker embedding string"| ApplySpeaker
    ApplySpeaker -->|"Voice characteristics"| GPTModel["GPT Model"]
    GPTModel -->|"Voice-conditioned output"| Audio["Generated Speech"]
```

Sources: [ChatTTS/model/speaker.py:10-154](), [ChatTTS/core.py:175-179]()

## Speaker Class Architecture

The `Speaker` class serves as the foundation of the speaker management system. It maintains statistical distributions representing the speaker embedding space, allowing for sampling and manipulation of voice characteristics.

```mermaid
classDiagram
    class Speaker {
        +dim: int
        +mean: Tensor
        +std: Tensor
        +__init__(dim, spk_cfg, device)
        +sample_random() str
        +apply(emb, spk_emb, input_ids, spk_emb_ids, device) Tensor
        +encode_prompt(prompt) str
        +decode_prompt(prompt) Tensor
        +decorate_code_prompts(text, prompt, txt_smp, spk_emb) List[str]
        +decorate_text_prompts(text, prompt) List[str]
        -_sample_random() Tensor
        -_encode(spk_emb) str
        -_decode(spk_emb) ndarray
    }
```

The `Speaker` class is initialized with:
- `dim`: The dimensionality of the speaker embedding space
- `spk_cfg`: A base16384-encoded configuration string containing means and standard deviations
- `device`: The torch device where computations will be performed

Sources: [ChatTTS/model/speaker.py:10-17](), [ChatTTS/core.py:359-362]()

## Speaker Initialization and Integration

In the ChatTTS system, the `Speaker` instance is created during model loading and initialized with the appropriate configuration parameters.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Chat as "ChatTTS.Chat"
    participant Speaker as "Speaker"
    participant GPT as "GPT Model"

    User->>Chat: load()
    Chat->>Speaker: create(dim, spk_stat, device)
    Note over Speaker: Initialize with mean/std vectors
    Chat->>Speaker: Configure voice characteristics
    Speaker-->>Chat: Ready for use
    User->>Chat: infer(text, spk_emb=...)
    Chat->>Speaker: apply(embedding, spk_emb)
    Speaker->>GPT: Modified embedding
    GPT->>Chat: Voice-conditioned output
    Chat->>User: Generated speech
```

During initialization, the `Speaker` class:
1. Decodes the speaker statistics from a base16384-encoded string
2. Extracts the mean and standard deviation of the speaker distribution
3. Sets up the required dimensionality for speaker embeddings

Sources: [ChatTTS/core.py:359-362](), [ChatTTS/model/speaker.py:11-16]()

## Speaker Sampling Methods

ChatTTS provides two primary methods for obtaining speaker embeddings:

### Random Speaker Sampling

The `sample_random_speaker()` method generates a random voice by sampling from the speaker distribution:

```mermaid
flowchart TD
    Start["Start"] --> SampleRandom["_sample_random()"]
    SampleRandom -->|"Generate random tensor"| RandomNoise["torch.randn(dim)"]
    RandomNoise -->|"Apply distribution"| Scale["Scale by std"]
    Scale --> Shift["Shift by mean"]
    Shift --> Encode["_encode()"]
    Encode -->|"Compress & encode"| StringRep["Base16384 encoded string"]
    StringRep --> Return["Return speaker embedding string"]
```

This process:
1. Generates a random tensor following a normal distribution
2. Applies the speaker's mean and standard deviation to shape the distribution
3. Encodes the resulting tensor as a compressed string

Sources: [ChatTTS/model/speaker.py:18-20](), [ChatTTS/model/speaker.py:122-129](), [ChatTTS/model/speaker.py:132-143]()

### Audio-Based Speaker Sampling

The `sample_audio_speaker()` method extracts speaker characteristics from an audio sample:

```mermaid
flowchart TD
    Start["Start"] --> SampleAudio["sample_audio_speaker(wav)"]
    SampleAudio -->|"Extract features"| DVAE["dvae.sample_audio(wav)"]
    DVAE -->|"Audio features"| Encode["encode_prompt()"]
    Encode -->|"Compressed tensor"| StringRep["Base16384 encoded string"]
    StringRep --> Return["Return speaker embedding string"]
```

This method:
1. Uses the DVAE (Discrete Variational Autoencoder) to extract audio features
2. Encodes these features as a speaker embedding
3. Returns a string representation of the embedding

Sources: [ChatTTS/core.py:178-179]()

## Applying Speaker Embeddings

The speaker embedding is applied during the inference process through the `apply()` method:

```mermaid
flowchart TD
    Start["Start"] --> ApplySpeaker["apply(emb, spk_emb, input_ids, spk_emb_ids, device)"]
    ApplySpeaker --> DecodeEmb["Decode speaker embedding if string"]
    DecodeEmb --> Normalize["Normalize embedding vector"]
    Normalize --> ExpandDims["Expand dimensions to match input"]
    ExpandDims --> FindInsertLoc["Find speaker token positions"]
    FindInsertLoc --> ReplaceEmb["Replace embeddings at token positions"]
    ReplaceEmb --> Return["Return modified embeddings"]
```

This process:
1. Decodes the speaker embedding if provided as a string
2. Normalizes the embedding vector
3. Expands the dimensions to match the input tensor shape
4. Identifies positions where speaker tokens exist
5. Replaces the embeddings at those positions with the speaker embedding

Sources: [ChatTTS/model/speaker.py:21-52](), [ChatTTS/core.py:630-637]()

## Speaker Embedding Encoding and Decoding

Speaker embeddings are encoded as compressed strings to facilitate storage and transmission:

| Operation | Description | Implementation |
|-----------|-------------|----------------|
| Encoding | Converts tensor to compressed string | Uses lzma compression and base16384 encoding |
| Decoding | Converts string back to tensor | Uses base16384 decoding and lzma decompression |

These operations enable:
- Saving speaker embeddings for later use
- Sharing speaker embeddings between sessions
- Efficient storage of voice characteristics

Sources: [ChatTTS/model/speaker.py:89-120](), [ChatTTS/model/speaker.py:132-154]()

## Text Decoration with Speaker Information

Speaker information is integrated into the text prompts using specialized methods:

```mermaid
flowchart LR
    Text["Input Text"] --> DecorateCode["decorate_code_prompts()"]
    Speaker["Speaker Embedding"] --> DecorateCode
    DecorateCode -->|"[Stts][spk_emb]text[Ptts]"| DecoratedText["Decorated Text"]
    
    Text2["Input Text"] --> DecorateText["decorate_text_prompts()"]
    DecorateText -->|"[Sbreak]text[Pbreak]prompt"| DecoratedText2["Decorated Text"]
    
    DecoratedText --> Tokenizer["Tokenizer"]
    DecoratedText2 --> Tokenizer
    Tokenizer --> GPT["GPT Model"]
```

The decoration process:
1. Removes any existing speaker tokens
2. Prepends control tokens indicating speaker information
3. Formats the text for processing by the GPT model

Sources: [ChatTTS/model/speaker.py:54-87](), [ChatTTS/core.py:561-575]()

## Integration with the TTS Pipeline

Speaker management is deeply integrated with the ChatTTS inference pipeline:

```mermaid
flowchart TD
    Start["Start TTS Inference"] --> Text["Process Text"]
    Text --> Speaker["Apply Speaker Embedding"]
    
    subgraph "Speaker Integration"
        Speaker --> RandomS["Random Speaker"]
        Speaker --> AudioS["Audio-derived Speaker"]
        Speaker --> CustomS["Custom Speaker Embedding"]
        
        RandomS & AudioS & CustomS --> ApplyS["Apply to Generation Process"]
    end
    
    ApplyS --> Generation["Generate Audio Codes"]
    Generation --> Decoding["Decode to Waveform"]
    Decoding --> Audio["Generated Speech"]
```

During inference:
1. If no speaker is specified, a default or random speaker may be used
2. For multi-part text, the speaker from the first part can be used for consistency
3. Speaker embeddings are applied to the generation process through the GPT model

Sources: [ChatTTS/core.py:433-451](), [ChatTTS/core.py:630-637]()

## Usage Examples

### Sampling a Random Speaker

```python
# Get a random speaker embedding
speaker_embedding = chat.sample_random_speaker()
```

### Extracting Speaker from Audio

```python
# Extract speaker characteristics from an audio sample
audio_wav = np.array([...])  # Audio waveform
speaker_embedding = chat.sample_audio_speaker(audio_wav)
```

### Using a Speaker Embedding in Inference

```python
# Generate speech with a specific speaker embedding
output = chat.infer(text, params_infer_code=ChatTTS.Chat.InferCodeParams(
    spk_emb=speaker_embedding
))
```

Sources: [ChatTTS/core.py:175-179](), [ChatTTS/core.py:207-206]()

## Conclusion

The Speaker Management system in ChatTTS enables flexible control over voice characteristics in generated speech. By providing methods for sampling, extracting, and applying speaker embeddings, it facilitates both random voice generation and voice cloning capabilities. The system's integration with the TTS pipeline allows for seamless application of voice characteristics during the inference process.

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/__init__.py](examples/__init__.py)
- [examples/cmd/run.py](examples/cmd/run.py)
- [examples/ipynb/colab.ipynb](examples/ipynb/colab.ipynb)
- [examples/ipynb/example.ipynb](examples/ipynb/example.ipynb)
- [examples/web/funcs.py](examples/web/funcs.py)
- [examples/web/webui.py](examples/web/webui.py)
- [tools/logger/log.py](tools/logger/log.py)

</details>



This document provides a comprehensive overview of the various interfaces available for interacting with the ChatTTS system. ChatTTS offers multiple ways to generate speech from text, catering to different usage scenarios and user preferences. For information about the core architecture of the system, see [Core Architecture](#2), and for details about installation, see [Installation and Dependencies](#6).

## Interface Overview

ChatTTS provides three primary interfaces for users:

1. **Web Interface** - A browser-based GUI built with Gradio
2. **Command Line Interface** - For terminal/script usage
3. **Python API** - For programmatic integration and advanced customization

### Interface Relationship Diagram

```mermaid
flowchart TB
    User(("User"))
    
    subgraph "User Interfaces"
        WebUI["Web Interface\n(Gradio)"]
        CLI["Command Line\nInterface"]
        PythonAPI["Python API"]
        Notebooks["Jupyter\nNotebooks"]
    end
    
    subgraph "Core System"
        ChatClass["ChatTTS.Chat"]
        Normalizer["Normalizer"]
        GPT["GPT Model"]
        DVAE["DVAE"]
        Vocos["Vocos"]
    end
    
    User --> WebUI
    User --> CLI
    User --> PythonAPI
    User --> Notebooks
    
    WebUI --> ChatClass
    CLI --> ChatClass
    PythonAPI --> ChatClass
    Notebooks --> ChatClass
    
    ChatClass --> Normalizer
    ChatClass --> GPT
    ChatClass --> DVAE
    ChatClass --> Vocos
    
    style WebUI stroke-width:2px
    style CLI stroke-width:2px
    style PythonAPI stroke-width:2px
    style ChatClass stroke-width:3px
```

Sources: [examples/web/webui.py](), [examples/cmd/run.py](), [examples/ipynb/colab.ipynb](), [examples/ipynb/example.ipynb]()

## Web Interface

The web interface provides a user-friendly GUI for interacting with ChatTTS, built using the Gradio framework.

### Web UI Components

```mermaid
flowchart TD
    subgraph "Web UI Components"
        TextInput["Text Input"]
        SampleText["Sample Text"]
        SampleAudio["Sample Audio"]
        SampleCode["Sample Audio Code"]
        
        RefineText["Refine Text Checkbox"]
        Temperature["Temperature Slider"]
        TopP["Top-P Slider"]
        TopK["Top-K Slider"]
        
        VoiceSelect["Voice Selection Dropdown"]
        AudioSeed["Audio Seed"]
        TextSeed["Text Seed"]
        
        SpeakerEmb["Speaker Embedding"]
        DVAECoef["DVAE Coefficient"]
        ReloadButton["Reload Button"]
        
        PlaySettings["Playback Settings"]
        GenerateButton["Generate Button"]
        
        OutputText["Output Text"]
        OutputAudio["Output Audio"]
    end
    
    TextInput & SampleText & SampleAudio & SampleCode --> |"Input Data"| ProcessInput["Process Input"]
    
    RefineText & Temperature & TopP & TopK --> |"Generation Parameters"| ProcessParams["Process Parameters"]
    
    VoiceSelect & AudioSeed & TextSeed --> |"Voice Control"| ProcessVoice["Voice Settings"]
    
    SpeakerEmb & DVAECoef & ReloadButton --> |"Advanced Settings"| ProcessAdvanced["Advanced Controls"]
    
    PlaySettings & GenerateButton --> |"Execution Control"| ProcessExecution["Execution"]
    
    ProcessInput & ProcessParams & ProcessVoice & ProcessAdvanced & ProcessExecution --> Generate["Generate Speech"]
    
    Generate --> OutputText
    Generate --> OutputAudio
```

Sources: [examples/web/webui.py:19-166](), [examples/web/funcs.py:133-211]()

### Web Interface Features

The web interface provides a comprehensive set of controls for speech generation:

1. **Text Input Areas**:
   - Main text input for speech generation
   - Sample text input for voice cloning reference
   - Sample audio upload for voice cloning

2. **Parameter Controls**:
   - Text refinement toggle
   - Temperature slider (0.00001-1.0)
   - Top-P slider (0.1-0.9)
   - Top-K slider (1-20)

3. **Voice Controls**:
   - Voice selection dropdown
   - Audio seed control
   - Text seed control
   - Random seed generation buttons

4. **Advanced Settings**:
   - Speaker embedding display/edit
   - DVAE coefficient display/edit
   - Model reload button

5. **Execution Controls**:
   - Auto play toggle
   - Stream mode toggle
   - Split batch slider
   - Generate button
   - Interrupt button

6. **Output Display**:
   - Refined text output
   - Generated audio playback

### Web Interface Usage

To launch the web interface:

```bash
python -m examples.web.webui
```

Additional command line options allow customization of the server:

| Option | Description | Default |
|--------|-------------|---------|
| `--server_name` | Server hostname | "0.0.0.0" |
| `--server_port` | Server port | 8080 |
| `--root_path` | Root URL path | None |
| `--custom_path` | Custom model path | None |
| `--coef` | Custom DVAE coefficient | None |

Sources: [examples/web/webui.py:256-283]()

## Command Line Interface

The command line interface provides a straightforward way to generate speech from text directly from the terminal.

### CLI Workflow

```mermaid
flowchart LR
    CLI_Input["CLI Arguments"] --> Parse["Parse Arguments"]
    Parse --> InitChat["Initialize ChatTTS.Chat"]
    InitChat --> LoadNormalizer["Load Text Normalizers"]
    LoadNormalizer --> LoadModels["Load Models"]
    LoadModels --> GenerateSpeaker["Generate/Use Speaker"]
    GenerateSpeaker --> InferText["Infer Speech"]
    InferText --> SaveAudio["Save MP3 Files"]
```

Sources: [examples/cmd/run.py:54-106]()

### CLI Options

The command line interface accepts the following options:

| Option | Description | Default |
|--------|-------------|---------|
| `--spk` | Speaker embedding (empty for random) | None |
| `--stream` | Use stream mode | False |
| `--source` | Model source (huggingface, local, custom) | "local" |
| `--custom_path` | Custom model path | "" |
| Text arguments | Text to synthesize | Required |

### CLI Usage Example

```bash
python -m examples.cmd.run --source custom --custom_path /path/to/models "Your text here." "Another sentence."
```

The CLI will:
1. Initialize the ChatTTS system
2. Load the specified models
3. Generate speech for each provided text argument
4. Save each audio output as an MP3 file

Sources: [examples/cmd/run.py:109-151]()

## Python API

The Python API provides the most flexible way to integrate ChatTTS into applications, scripts, or interactive environments like Jupyter notebooks.

### API Structure

```mermaid
classDiagram
    class Chat {
        +load(source, custom_path, force_redownload, coef)
        +unload()
        +infer(text, stream, skip_refine_text, refine_text_only, params_refine_text, params_infer_code, split_text, max_split_batch)
        +sample_random_speaker()
        +sample_audio_speaker(audio)
        +interrupt()
    }
    
    class RefineTextParams {
        +prompt
        +temperature
        +top_P
        +top_K
        +manual_seed
    }
    
    class InferCodeParams {
        +spk_emb
        +spk_smp
        +txt_smp
        +prompt
        +temperature
        +top_P
        +top_K
        +manual_seed
    }
    
    Chat -- RefineTextParams
    Chat -- InferCodeParams
```

Sources: [examples/ipynb/colab.ipynb](), [examples/ipynb/example.ipynb]()

### Basic API Usage

The basic workflow for using the Python API is:

1. **Import and initialize**:
   ```python
   import ChatTTS
   from tools.logger import get_logger
   
   logger = get_logger("ChatTTS")
   chat = ChatTTS.Chat(logger)
   ```

2. **Load models**:
   ```python
   # From HuggingFace
   chat.load(source="huggingface")
   
   # From local directories
   chat.load()  # Same as chat.load(source="local")
   
   # From custom path
   chat.load(source="custom", custom_path="YOUR_CUSTOM_PATH")
   ```

3. **Generate speech**:
   ```python
   # Simple inference
   wavs = chat.infer("Your text here.")
   
   # Batch inference
   wavs = chat.infer(["Text 1", "Text 2", "Text 3"])
   ```

4. **Unload models** (optional):
   ```python
   chat.unload()
   ```

Sources: [examples/ipynb/colab.ipynb:52-106](), [examples/ipynb/example.ipynb:52-149]()

### Advanced API Features

The API provides several advanced features for customizing speech generation:

#### Custom Parameters

```python
# Text refinement parameters
params_refine_text = ChatTTS.Chat.RefineTextParams(
    prompt="[oral_2][laugh_0][break_6]",
    temperature=0.3,
)

# Audio code generation parameters
params_infer_code = ChatTTS.Chat.InferCodeParams(
    prompt="[speed_5]",
    temperature=0.3,
    top_P=0.8,
    top_K=5,
)

# Using custom parameters
wav = chat.infer(
    "Your text here.",
    params_refine_text=params_refine_text,
    params_infer_code=params_infer_code,
)
```

#### Voice Control

```python
# Sample random speaker
rand_spk = chat.sample_random_speaker()

# Use fixed speaker
params_infer_code = ChatTTS.Chat.InferCodeParams(
    spk_emb=rand_spk,
)

# Voice cloning from audio
from tools.audio import load_audio
spk_smp = chat.sample_audio_speaker(load_audio("sample.mp3", 24000))

params_infer_code = ChatTTS.Chat.InferCodeParams(
    spk_smp=spk_smp,
    txt_smp="Text transcription matching the audio sample.",
)
```

#### Two-Stage Control

```python
# Refine text only
refined_text = chat.infer(text, refine_text_only=True)

# Generate audio from refined text
wav = chat.infer(refined_text, skip_refine_text=True)
```

Sources: [examples/ipynb/colab.ipynb:212-343](), [examples/ipynb/example.ipynb:212-343]()

## Interface Comparison

The following table compares the key features of each interface:

| Feature | Web UI | CLI | Python API |
|---------|--------|-----|------------|
| User Interface | Graphical | Terminal | Programmatic |
| Real-time Interaction | Yes | Limited | No |
| Batch Processing | Yes | Yes | Yes |
| Voice Customization | Full | Basic | Full |
| Parameter Tuning | Interactive | Command-line | Programmatic |
| Audio Streaming | Yes | Yes | Yes |
| Integration Ease | Standalone | Scripts | Applications |
| Output Control | Interactive | File-based | Flexible |
| Live Interruption | Yes | No | Yes |

### Use Case Recommendations

- **Web UI**: Best for interactive exploration, voice testing, and casual users
- **CLI**: Ideal for batch processing, automation, and server deployments
- **Python API**: Perfect for integration into applications, research, and full customization

Sources: [examples/web/webui.py](), [examples/cmd/run.py](), [examples/ipynb/colab.ipynb](), [examples/ipynb/example.ipynb]()

## Technical Implementation Details

### Web UI Implementation

The web UI is implemented using Gradio and consists of several key components:

1. **UI Construction** ([examples/web/webui.py:19-166]()):
   - Gradio Blocks for layout
   - Input components for text and audio
   - Control components for parameters
   - Output components for results

2. **Event Handlers** ([examples/web/funcs.py:50-240]()):
   - Functions to handle UI interactions
   - Model loading and reloading
   - Speech generation and streaming
   - Interrupt handling

3. **Server Configuration** ([examples/web/webui.py:277-283]()):
   - Server hostname and port
   - Root path configuration
   - Browser launching

### CLI Implementation

The CLI is implemented using Python's argparse module and provides a simpler interface:

1. **Argument Parsing** ([examples/cmd/run.py:115-148]()):
   - Options for speaker, streaming, model source
   - Text input as positional arguments

2. **Main Logic** ([examples/cmd/run.py:54-106]()):
   - Model initialization and loading
   - Speaker selection or generation
   - Text inference
   - Audio file saving

### Python API Interactions

Both the Web UI and CLI interact with the core ChatTTS system through the Python API, following this general pattern:

```mermaid
sequenceDiagram
    participant User
    participant Interface as "Interface (Web/CLI/API)"
    participant Chat as "ChatTTS.Chat"
    participant Models as "ML Models"
    
    User->>Interface: Input Text & Parameters
    Interface->>Chat: Initialize
    Chat->>Models: Load Models
    Interface->>Chat: chat.infer(text, params)
    Chat->>Models: Process Text
    Models->>Chat: Return Audio
    Chat->>Interface: Return Results
    Interface->>User: Present Output
```

Sources: [examples/web/webui.py](), [examples/cmd/run.py](), [examples/ipynb/colab.ipynb]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/web/funcs.py](examples/web/funcs.py)
- [examples/web/webui.py](examples/web/webui.py)

</details>



The Web Interface provides a browser-based graphical user interface for interacting with the ChatTTS system. This document details the interface components, functionality, and how to use the web UI to generate speech from text. For command-line usage, see [Command Line Interface](#4.2), and for programmatic integration, refer to [Python API](#4.3).

## Overview

The ChatTTS Web Interface is built using Gradio, a Python library for creating user interfaces for machine learning models. It provides an intuitive way to interact with the text-to-speech capabilities of ChatTTS without requiring programming knowledge.

```mermaid
graph TD
    User["User"] --> |"Interacts with"| WebUI["Web UI (Gradio)"]
    WebUI --> |"Calls"| FuncLayer["Function Layer (funcs.py)"]
    FuncLayer --> |"Uses"| ChatTTS["ChatTTS Core (Chat class)"]
    
    subgraph "Web Interface Components"
        WebUI --> TextInput["Text Input"]
        WebUI --> ParamControls["Parameter Controls"]
        WebUI --> VoiceSelect["Voice Selection"]
        WebUI --> AudioOutput["Audio Output"]
    end
    
    ChatTTS --> TTS["Text-to-Speech Pipeline"]
```

Sources: [examples/web/webui.py:17-283](), [examples/web/funcs.py:65-116]()

## Getting Started

### Starting the Web Interface

The web interface can be launched by running the `webui.py` script in the `examples/web` directory. The script accepts several command-line arguments:

| Argument | Default | Description |
|----------|---------|-------------|
| `--server_name` | "0.0.0.0" | Server hostname |
| `--server_port` | 8080 | Port to run the server on |
| `--root_path` | None | Root path for the web server |
| `--custom_path` | None | Path to custom model weights |
| `--coef` | None | Custom DVAE coefficient |

Example command:
```
python examples/web/webui.py --server_port 8080
```

When started, the interface automatically loads the ChatTTS models and opens the UI in your default web browser.

Sources: [examples/web/webui.py:256-283]()

## UI Components and Layout

The web interface is organized into several rows of components:

```mermaid
flowchart TD
    subgraph "ChatTTS WebUI"
        Header["ChatTTS WebUI Header"]
        
        subgraph "Input Section"
            TextInput["Text Input Box"]
            SampleText["Sample Text Box"]
            SampleAudio["Sample Audio Upload"]
            SampleAudioCode["Sample Audio Code"]
        end
        
        subgraph "Parameter Controls"
            RefineCheckbox["Refine Text Checkbox"]
            TempSlider["Temperature Slider"]
            TopPSlider["top_P Slider"]
            TopKSlider["top_K Slider"]
        end
        
        subgraph "Voice Controls"
            VoiceDropdown["Voice Selection Dropdown"]
            AudioSeed["Audio Seed Number"]
            TextSeed["Text Seed Number"]
            SeedButtons["Random Seed Buttons"]
        end
        
        subgraph "Embedding Display"
            SpeakerEmb["Speaker Embedding Text"]
            DVAECoef["DVAE Coefficient"]
            ReloadBtn["Reload Button"]
        end
        
        subgraph "Generation Controls"
            AutoPlay["Auto Play Checkbox"]
            StreamMode["Stream Mode Checkbox"]
            SplitBatch["Split Batch Slider"]
            GenButton["Generate Button"]
            IntButton["Interrupt Button"]
        end
        
        Outputs["Text and Audio Output"]
        Examples["Example Presets"]
    end
```

Sources: [examples/web/webui.py:19-165]()

### Key Components

1. **Input Section**:
   - Text input box for the text to be synthesized
   - Sample text and audio input for voice cloning

2. **Parameter Controls**:
   - Refine text checkbox to enable/disable text refinement
   - Temperature, top_p, and top_k sliders for controlling generation randomness

3. **Voice Controls**:
   - Voice selection dropdown with predefined timbres
   - Audio and text seed controls for reproducible generation

4. **Embedding Display**:
   - Speaker embedding display with copy button
   - DVAE coefficient display

5. **Generation Controls**:
   - Auto play checkbox for automatic playback
   - Stream mode checkbox for real-time generation
   - Generate and interrupt buttons

6. **Outputs**:
   - Text output box (showing refined text if enabled)
   - Audio output with waveform display

Sources: [examples/web/webui.py:24-165]()

## Functional Workflow

The web interface implements the following workflow for text-to-speech generation:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Gradio UI"
    participant Funcs as "Function Layer"
    participant Chat as "ChatTTS.Chat"
    
    User->>UI: Enter text input
    User->>UI: Configure parameters
    User->>UI: Select voice/timbre
    User->>UI: Click Generate
    
    UI->>Funcs: Call set_buttons_before_generate()
    Funcs-->>UI: Update UI state (disable generate, show interrupt)
    
    alt Refine Text Enabled
        UI->>Funcs: Call refine_text()
        Funcs->>Chat: chat.infer(refine_text_only=True)
        Chat-->>Funcs: Return refined text
        Funcs-->>UI: Update text output
    end
    
    UI->>Funcs: Call generate_audio()
    
    alt Stream Mode Enabled
        Funcs->>Chat: chat.infer(stream=True)
        loop For each audio chunk
            Chat-->>Funcs: Yield audio chunk
            Funcs-->>UI: Update audio output incrementally
        end
    else Normal Mode
        Funcs->>Chat: chat.infer(stream=False)
        Chat-->>Funcs: Return complete audio
        Funcs-->>UI: Update audio output
    end
    
    UI->>Funcs: Call set_buttons_after_generate()
    Funcs-->>UI: Reset UI state (enable generate, hide interrupt)
```

Sources: [examples/web/webui.py:192-241](), [examples/web/funcs.py:133-240]()

## Key Features

### Text Refinement

When the "Refine Text" checkbox is enabled, the input text is processed through the GPT model to improve natural language quality before speech synthesis. This can enhance pronunciation, add appropriate pauses, and improve overall naturalness.

Sources: [examples/web/funcs.py:133-161]()

### Voice Selection

The interface provides several predefined voice options through the "Timbre" dropdown. Each voice corresponds to a specific seed value that generates a consistent speaker embedding.

| Voice | Seed Value |
|-------|------------|
| Default | 2 |
| Timbre1 | 1111 |
| Timbre2 | 2222 |
| ... | ... |
| Timbre9 | 9999 |

Sources: [examples/web/funcs.py:35-47](), [examples/web/funcs.py:54-56]()

### Speaker Embedding

Speaker embedding controls the voice characteristics of the generated speech. The system provides three ways to specify speaker embedding:

1. **Seed-based**: Using the audio seed to generate a random but reproducible speaker embedding
2. **Sample Audio**: Uploading a sample audio file to extract voice characteristics
3. **Sample Audio Code**: Directly entering a previously generated speaker embedding code

Sources: [examples/web/funcs.py:57-63](), [examples/web/funcs.py:118-124]()

### Streaming Mode

When the "Stream Mode" checkbox is enabled, audio is generated and played incrementally as it becomes available, rather than waiting for the entire generation to complete. This is useful for longer texts.

Sources: [examples/web/funcs.py:164-209]()

### Split Batch

The "Split Batch" slider controls how the input text is split for processing. When set above 0, long texts are processed in chunks, which can improve performance and memory usage.

Sources: [examples/web/funcs.py:194-201]()

## Implementation Details

### Component Interaction

The web interface is implemented using two main files:

1. **webui.py**: Defines the Gradio UI components and their layout
2. **funcs.py**: Contains the backend functions that handle UI events and interact with ChatTTS

```mermaid
graph TD
    subgraph "webui.py"
        GradioUI["Gradio UI Components"]
        EventHandlers["Event Handler Registration"]
        MainFunc["Main Function"]
    end
    
    subgraph "funcs.py"
        GenSeed["generate_seed()"]
        OnVoiceChange["on_voice_change()"]
        OnAudioSeedChange["on_audio_seed_change()"]
        LoadChat["load_chat()"]
        ReloadChat["reload_chat()"]
        OnUploadSample["on_upload_sample_audio()"]
        RefineText["refine_text()"]
        GenAudio["generate_audio()"]
        InterruptGen["interrupt_generate()"]
        SetButtonsBefore["set_buttons_before_generate()"]
        SetButtonsAfter["set_buttons_after_generate()"]
    end
    
    GradioUI --> EventHandlers
    EventHandlers --> |"Connects UI events to"| GenSeed & OnVoiceChange & OnAudioSeedChange & LoadChat & ReloadChat & OnUploadSample & RefineText & GenAudio & InterruptGen & SetButtonsBefore & SetButtonsAfter
    
    MainFunc --> |"Creates"| GradioUI
    MainFunc --> |"Calls"| LoadChat
    
    RefineText & GenAudio --> |"Uses"| ChatTTS["ChatTTS.Chat Instance"]
```

Sources: [examples/web/webui.py:167-254](), [examples/web/funcs.py:1-240]()

### Model Loading

The web interface loads ChatTTS models during startup. It can load models from:

1. **Default location**: Standard model repositories
2. **Custom path**: User-specified model path

The loading process also initializes text normalizers for different languages if available.

Sources: [examples/web/funcs.py:65-92](), [examples/web/webui.py:266-275]()

## Troubleshooting

### Common Issues

1. **Missing Text Normalizers**: If language-specific normalizers are missing, warnings will be displayed with instructions on how to install them.

   ```
   Package nemo_text_processing not found!
   Run: conda install -c conda-forge pynini=2.1.5 && pip install nemo_text_processing
   ```

2. **No MP3 Support**: If FFmpeg is not installed, the system defaults to WAV output format.

3. **Model Loading Failures**: If model loading fails, the system will exit with an error message.

Sources: [examples/web/funcs.py:73-91](), [examples/web/funcs.py:31-33]()

## Advanced Usage

### Model Reloading

The "Reload" button allows reloading the model with a custom DVAE coefficient. This can be useful for experimenting with different model configurations without restarting the interface.

Sources: [examples/web/funcs.py:95-115]()

### Interrupt Generation

The "Interrupt" button allows stopping a running generation process. This is particularly useful for long texts or if the generation is taking too long.

Sources: [examples/web/funcs.py:212-216]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/__init__.py](examples/__init__.py)
- [examples/api/main.py](examples/api/main.py)
- [examples/cmd/run.py](examples/cmd/run.py)
- [examples/cmd/stream.py](examples/cmd/stream.py)

</details>



This document provides comprehensive information about the ChatTTS command line interface (CLI), which allows users to generate speech from text inputs directly from the terminal. For information about other ways to interact with ChatTTS, see the [Web Interface](#4.1) or [Python API](#4.3).

## Overview

The command line interface provides a straightforward way to use ChatTTS without writing Python code or using the web interface. It supports all core functionality, including text-to-speech conversion, speaker selection, streaming mode, and custom model loading.

```mermaid
flowchart TD
    subgraph "CLI Entry Point"
        A["examples/cmd/run.py"]
    end
    
    subgraph "Argument Parsing"
        B["argparse.ArgumentParser"]
        C1["--spk"]
        C2["--stream"]
        C3["--source"]
        C4["--custom_path"]
        C5["texts (positional)"]
        B --> C1
        B --> C2
        B --> C3
        B --> C4
        B --> C5
    end
    
    subgraph "Core Processing"
        D["main() function"]
        E["ChatTTS.Chat initialization"]
        F["Model loading"]
        G["Speaker selection"]
        H["Inference"]
        I["Audio saving"]
        
        D --> E
        E --> F
        F --> G
        G --> H
        H --> I
    end
    
    A --> B
    B --> D
    
    subgraph "Output"
        J["MP3 files"]
    end
    
    I --> J
```

Sources: [examples/cmd/run.py:109-150]()

## Installation and Requirements

Before using the command line interface, ensure that you have installed ChatTTS and its dependencies as outlined in the [Installation and Dependencies](#6) section.

## Basic Usage

The basic command to run ChatTTS from the command line is:

```
python -m examples.cmd.run "Your text here"
```

This will:
1. Initialize the ChatTTS system
2. Load the default models
3. Sample a random speaker
4. Generate speech for the provided text
5. Save the audio as an MP3 file in the current directory

Sources: [examples/cmd/run.py:109-150]()

## Command Line Options

The CLI supports several options to customize the generation process:

| Option | Description | Default |
|--------|-------------|---------|
| `--spk` | Speaker identifier to use for generation | Random speaker |
| `--stream` | Enable streaming mode for real-time audio generation | False |
| `--source` | Source for model files (`huggingface`, `local`, or `custom`) | `local` |
| `--custom_path` | Custom path for model files (used when source is `custom`) | Empty string |
| Text arguments | One or more text strings to convert to speech | Required |

Sources: [examples/cmd/run.py:115-146]()

## Command Flow and Architecture

The following diagram illustrates how the command line arguments are processed and how they interact with the ChatTTS core components:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant Chat as "ChatTTS.Chat"
    participant Normalizer as "Normalizer"
    participant Output as "Audio Output"
    
    User->>CLI: Run with arguments
    CLI->>CLI: Parse arguments
    CLI->>Chat: Initialize
    CLI->>Normalizer: load_normalizer()
    
    alt source is "custom" and custom_path provided
        CLI->>Chat: load(source="custom", custom_path=custom_path)
    else
        CLI->>Chat: load(source=source)
    end
    
    alt spk is None
        CLI->>Chat: sample_random_speaker()
    end
    
    CLI->>Chat: infer(texts, stream, params_infer_code)
    Chat-->>CLI: Generated audio
    
    alt stream is True
        CLI->>Output: Save each chunk to MP3
        CLI->>Output: Save concatenated output to MP3
    else
        CLI->>Output: Save each wav to MP3
    end
    
    Output-->>User: MP3 files
```

Sources: [examples/cmd/run.py:54-106]()

## Example Commands

Here are some example commands for common use cases:

### Basic Generation

```
python -m examples.cmd.run "Hello, this is a test."
```

### Multiple Texts

```
python -m examples.cmd.run "First sentence." "Second sentence." "Third sentence."
```

### Specific Speaker

```
python -m examples.cmd.run --spk "speaker_identifier" "Text to convert"
```

### Streaming Mode

```
python -m examples.cmd.run --stream "This will be generated in streaming mode."
```

### Custom Model Path

```
python -m examples.cmd.run --source custom --custom_path /path/to/models "Your text here"
```

Sources: [examples/cmd/run.py:109-113]()

## Streaming Mode

The CLI supports a streaming mode that generates audio in real-time chunks. This is particularly useful for longer texts where you want to start hearing the output before the entire generation is complete.

```mermaid
flowchart TD
    subgraph "Streaming Process"
        A["Initialization"]
        B["Generate audio in chunks"]
        C["Process each chunk"]
        D["Save or play audio chunks"]
        E["Concatenate all chunks"]
        
        A --> B
        B --> C
        C --> D
        D --> E
    end
    
    subgraph "ChatStreamer Class"
        F["generate() method"]
        G["play() method"]
        H["_update_stream() method"]
        I["_accum() method"]
        J["batch_stream_formatted() method"]
        
        F --> H
        F --> I
        F --> J
        G --> F
    end
    
    B --> F
    D --> G
```

When using streaming mode (`--stream` flag), the CLI:
1. Generates audio in chunks as the model processes the text
2. Saves each chunk as a separate MP3 file
3. Additionally saves a concatenated version of all chunks

For advanced streaming functionality, including real-time audio playback, you can use the `ChatStreamer` class from `examples/cmd/stream.py`.

Sources: [examples/cmd/run.py:94-104](), [examples/cmd/stream.py:8-182]()

## Output Files

The CLI saves generated audio as MP3 files in the current working directory:

- In standard mode, each text input generates a file named `output_audio_N.mp3` where N is the index of the text.
- In streaming mode, chunks are saved as `output_audio_XXXX.mp3` where XXXX includes the chunk index, and a concatenated version is also saved.

The `save_mp3_file` function handles the conversion and saving process:

Sources: [examples/cmd/run.py:24-29]()

## Language Support and Normalization

The CLI attempts to load normalizers for different languages to improve the quality of speech generation:

- English normalizer via `normalizer_en_nemo_text()`
- Chinese normalizer via `normalizer_zh_tn()`

If these normalizers are not available, the CLI will log warnings with instructions for installing the required dependencies.

```mermaid
flowchart LR
    subgraph "Normalizer Registration"
        A["load_normalizer() function"]
        B["English Normalizer"]
        C["Chinese Normalizer"]
        
        A --> B
        A --> C
    end
    
    subgraph "Dependencies"
        D["nemo_text_processing"]
        E["WeTextProcessing"]
        
        B --> D
        C --> E
    end
```

Sources: [examples/cmd/run.py:32-51]()

## Relationship with API Endpoints

For comparison, the ChatTTS system also provides API endpoints with similar functionality to the CLI. The following table compares the CLI parameters with their API counterparts:

| CLI Option | API Parameter | Description |
|------------|---------------|-------------|
| `--spk` | `params_infer_code.spk_emb` | Speaker identifier |
| `--stream` | `stream` | Enable streaming mode |
| `--source` | N/A (set at startup) | Model source |
| `--custom_path` | N/A (set at startup) | Custom model path |
| Text arguments | `text` | Text to convert to speech |

Sources: [examples/cmd/run.py:115-146](), [examples/api/main.py:58-68]()

## Internals and Code Flow

The main function in the CLI (`main()`) follows this sequence:

1. Initialize the ChatTTS system with a logger
2. Load language normalizers
3. Load the models from the specified source
4. Select a speaker (random if not specified)
5. Run inference to generate audio
6. Save the generated audio to MP3 files

For advanced users and developers, understanding this flow can help with debugging and extending the CLI functionality.

Sources: [examples/cmd/run.py:54-106]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatTTS/core.py](ChatTTS/core.py)
- [examples/ipynb/colab.ipynb](examples/ipynb/colab.ipynb)
- [examples/ipynb/example.ipynb](examples/ipynb/example.ipynb)
- [tools/logger/log.py](tools/logger/log.py)

</details>



The ChatTTS Python API provides programmatic access to the ChatTTS text-to-speech generation system. This page documents how to use the API for integrating ChatTTS into your Python applications, scripts, or notebooks. For information about the Command Line Interface, see [Command Line Interface](#4.2).

## API Overview

The Python API is centered around the `Chat` class, which provides methods for model loading, text-to-speech inference, and speaker management. The following diagram illustrates the key components and workflow of the API:

```mermaid
classDiagram
    class Chat {
        +__init__(logger=logging.getLogger(__name__))
        +load(source, force_redownload, compile, custom_path, device, ...)
        +unload()
        +infer(text, stream, lang, skip_refine_text, refine_text_only, ...)
        +sample_random_speaker()
        +sample_audio_speaker(wav)
        +interrupt()
    }
    
    class RefineTextParams {
        +prompt: str
        +top_P: float
        +top_K: int
        +temperature: float
        +repetition_penalty: float
        +max_new_token: int
        +min_new_token: int
        +show_tqdm: bool
        +ensure_non_empty: bool
        +manual_seed: Optional[int]
    }
    
    class InferCodeParams {
        +prompt: str
        +spk_emb: Optional[str]
        +spk_smp: Optional[str]
        +txt_smp: Optional[str]
        +temperature: float
        +repetition_penalty: float
        +max_new_token: int
        +stream_batch: int
        +stream_speed: int
        +pass_first_n_batches: int
    }
    
    Chat -- RefineTextParams: uses
    Chat -- InferCodeParams: uses
```

Sources: [ChatTTS/core.py:31-750]()

## Initialization

To use the ChatTTS API, first import the `Chat` class and create an instance:

```python
from ChatTTS import Chat
from ChatTTS.tools.logger import get_logger

# Initialize with a logger (optional but recommended)
logger = get_logger("ChatTTS")
chat = Chat(logger)
```

Sources: [ChatTTS/core.py:31-47](), [examples/ipynb/colab.ipynb:65-68](), [examples/ipynb/example.ipynb:33-36]()

## Model Loading

Before performing inference, you need to load the required models. The API provides three ways to load models:

```mermaid
flowchart TD
    Start["Begin Model Loading"] --> Source{"Select Source"}
    Source -->|"'huggingface'"| HF["Download from HuggingFace"]
    Source -->|"'local'"| Local["Load from local folder"]
    Source -->|"'custom'"| Custom["Load from custom path"]
    
    HF --> Check["Verify model checksums"]
    Local --> Check
    Custom --> Check
    
    Check --> Initialize["Initialize model components:
    - Vocos
    - DVAE
    - Embed
    - GPT
    - Tokenizer
    - Speaker"]
    
    Initialize --> Ready["Models Ready for Inference"]
```

Sources: [ChatTTS/core.py:65-134](), [ChatTTS/core.py:273-382]()

### Loading Methods

There are three ways to load models:

1. **From HuggingFace (recommended)**:
   ```python
   chat.load(source="huggingface")
   ```

2. **From local directory** (default):
   ```python
   chat.load()  # Same as chat.load(source="local")
   ```

3. **From a custom path**:
   ```python
   chat.load(source="custom", custom_path="YOUR_CUSTOM_PATH")
   ```

Additional loading parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `force_redownload` | bool | False | Force redownloading models when using HuggingFace |
| `compile` | bool | False | Whether to compile models for speed optimization |
| `device` | torch.device | None | Device to load models to (auto-selected if None) |
| `use_flash_attn` | bool | False | Whether to use Flash Attention for optimization |
| `use_vllm` | bool | False | Whether to use VLLM for optimization |
| `experimental` | bool | False | Enable experimental features |

To unload models and free memory:

```python
chat.unload()
```

Sources: [ChatTTS/core.py:136-173](), [examples/ipynb/colab.ipynb:138-140](), [examples/ipynb/colab.ipynb:159-161](), [examples/ipynb/colab.ipynb:180-182](), [examples/ipynb/colab.ipynb:201-202]()

## Text-to-Speech Inference

The core functionality of the API is text-to-speech conversion via the `infer()` method:

```mermaid
flowchart TD
    Input["Text Input"] --> Normalize["Text Normalization"]
    Normalize --> Refine["Text Refinement (GPT)"]
    Refine --> Generate["Audio Code Generation"]
    Generate --> Decode["Audio Decoding"]
    Decode --> Output["Audio Output"]
    
    subgraph "Customization"
        RefineParams["RefineTextParams"]
        InferParams["InferCodeParams"]
        SpeakerControl["Speaker Control"]
    end
    
    RefineParams --> Refine
    InferParams --> Generate
    SpeakerControl --> Generate
```

Sources: [ChatTTS/core.py:207-268](), [ChatTTS/core.py:384-502]()

### Basic Inference

```python
# Single text inference
wav = chat.infer("Hello, how are you today?")

# Batch inference
texts = [
    "This is the first sentence.",
    "This is the second sentence."
]
wavs = chat.infer(texts)
```

### Inference Parameters

The `infer()` method accepts many parameters for customizing the generation process:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `text` | str or List[str] | Required | Text to be converted to speech |
| `stream` | bool | False | Whether to stream the audio in chunks |
| `lang` | str | None | Language code for text normalization |
| `skip_refine_text` | bool | False | Skip the text refinement stage |
| `refine_text_only` | bool | False | Only perform text refinement and return |
| `use_decoder` | bool | True | Use decoder model instead of DVAE |
| `do_text_normalization` | bool | True | Apply text normalization |
| `do_homophone_replacement` | bool | True | Apply homophone replacement |
| `split_text` | bool | True | Split long text into smaller chunks |
| `max_split_batch` | int | 4 | Maximum number of splits per batch |
| `params_refine_text` | RefineTextParams | default | Parameters for text refinement |
| `params_infer_code` | InferCodeParams | default | Parameters for code generation |

Sources: [ChatTTS/core.py:207-268](), [examples/ipynb/colab.ipynb:230-237](), [examples/ipynb/example.ipynb:212-224]()

### Customizing Generation Parameters

The API provides two parameter classes for fine-tuning the generation process:

**1. RefineTextParams**: Controls the text refinement stage

```python
params_refine_text = Chat.RefineTextParams(
    prompt="[oral_2][laugh_0][break_6]",  # Control tokens
    temperature=0.7,  # Control randomness
    top_P=0.7,        # Nucleus sampling parameter
    top_K=20,         # Top-K sampling parameter
    repetition_penalty=1.0  # Penalize repetition
)
```

**2. InferCodeParams**: Controls the audio code generation stage

```python
params_infer_code = Chat.InferCodeParams(
    prompt="[speed_5]",  # Speech speed control
    temperature=0.3,     # Lower temp = more deterministic
    spk_emb=None,        # Speaker embedding
    spk_smp=None,        # Speaker sample
    txt_smp=None         # Text sample
)
```

Sources: [ChatTTS/core.py:181-206](), [examples/ipynb/colab.ipynb:278-290](), [examples/ipynb/example.ipynb:212-224]()

## Speaker Management

The API provides methods to control the voice of the generated speech:

### Random Speaker Selection

```python
# Sample a random speaker embedding
rand_spk = chat.sample_random_speaker()

# Use it in inference
params_infer_code = Chat.InferCodeParams(spk_emb=rand_spk)
wav = chat.infer("Your text here", params_infer_code=params_infer_code)
```

### Voice Cloning from Audio

```python
from ChatTTS.tools.audio import load_audio

# Extract speaker characteristics from audio file
spk_smp = chat.sample_audio_speaker(load_audio("sample.mp3", 24000))

# Use extracted speaker in inference
params_infer_code = Chat.InferCodeParams(
    spk_smp=spk_smp,
    txt_smp="Transcription of the audio sample"
)
wav = chat.infer("Your text here", params_infer_code=params_infer_code)
```

Sources: [ChatTTS/core.py:175-179](), [examples/ipynb/colab.ipynb:321-331](), [examples/ipynb/colab.ipynb:358-371](), [examples/ipynb/example.ipynb:248-259](), [examples/ipynb/example.ipynb:284-297]()

## Advanced Usage

### Two-Stage Processing

The API allows you to separate the text refinement and audio generation stages:

```python
# Step 1: Refine text only
refined_text = chat.infer(
    "Your input text", 
    refine_text_only=True
)

# Step 2: Generate audio from refined text
wav = chat.infer(
    refined_text, 
    skip_refine_text=True
)
```

Sources: [examples/ipynb/colab.ipynb:400-414](), [examples/ipynb/example.ipynb:322-333]()

### Streaming Audio Generation

For real-time applications, you can stream the audio as it's being generated:

```python
# Initialize a stream
audio_stream = chat.infer(
    "Long text to convert to speech",
    stream=True
)

# Process chunks as they become available
for chunk in audio_stream:
    # Process each audio chunk
    play_audio(chunk)  # example function
```

The `stream` parameter works by generating audio in batches and yielding each batch as it's ready, rather than waiting for the entire process to complete.

Sources: [ChatTTS/core.py:207-268](), [ChatTTS/core.py:384-502]()

### Interrupting Generation

The API provides a method to interrupt ongoing generation:

```python
# Start a long generation process
import threading
thread = threading.Thread(target=chat.infer, args=("Very long text...",))
thread.start()

# Interrupt the generation
chat.interrupt()
```

Sources: [ChatTTS/core.py:270-272]()

## Integration with External Systems

### Using with IPython/Jupyter

The API works seamlessly with Jupyter notebooks for interactive audio playback:

```python
from IPython.display import Audio

wav = chat.infer("Hello, world!")
Audio(wav[0], rate=24000, autoplay=True)
```

Sources: [examples/ipynb/colab.ipynb:65-68](), [examples/ipynb/colab.ipynb:246-248](), [examples/ipynb/example.ipynb:33-36](), [examples/ipynb/example.ipynb:187-188]()

### Integration with LLMs

As shown in the notebook examples, you can integrate ChatTTS with LLM APIs:

```python
from ChatTTS.tools.llm import ChatOpenAI

# Initialize LLM client
client = ChatOpenAI(
    api_key="YOUR_API_KEY", 
    base_url="https://api.deepseek.com", 
    model="deepseek-chat"
)

# Generate text with LLM
response_text = client.call("Tell me about text-to-speech technology")

# Convert LLM response to speech
wav = chat.infer(response_text)
```

Sources: [examples/ipynb/colab.ipynb:444-449](), [examples/ipynb/colab.ipynb:471-472](), [examples/ipynb/colab.ipynb:495-496](), [examples/ipynb/example.ipynb:358-363](), [examples/ipynb/example.ipynb:381-382](), [examples/ipynb/example.ipynb:401-402]()

## Complete Usage Example

Here's a complete example demonstrating the basic workflow:

```python
from ChatTTS import Chat
from ChatTTS.tools.logger import get_logger

# Initialize
logger = get_logger("ChatTTS")
chat = Chat(logger)

# Load models
chat.load(source="huggingface")

# Basic inference
wav = chat.infer("Hello, this is a test of the ChatTTS Python API.")

# Custom parameters
params_refine_text = Chat.RefineTextParams(
    prompt="[oral_2][break_6]",
    temperature=0.7
)
params_infer_code = Chat.InferCodeParams(
    prompt="[speed_5]",
    temperature=0.3
)

# Advanced inference with custom parameters
wav = chat.infer(
    "This is a more customized text-to-speech generation.",
    params_refine_text=params_refine_text,
    params_infer_code=params_infer_code
)

# Unload models when done
chat.unload()
```

Sources: [examples/ipynb/colab.ipynb:87-109](), [examples/ipynb/colab.ipynb:230-237](), [examples/ipynb/colab.ipynb:278-290](), [examples/ipynb/example.ipynb:52-75](), [examples/ipynb/example.ipynb:212-224]()

## API Class Reference

### Chat Class

The main class that provides access to all ChatTTS functionality.

**Constructor**:
```python
Chat(logger=logging.getLogger(__name__))
```

**Main Methods**:

| Method | Description |
|--------|-------------|
| `load(source, ...)` | Load models from specified source |
| `unload()` | Unload models and free memory |
| `infer(text, ...)` | Perform text-to-speech conversion |
| `sample_random_speaker()` | Get a random speaker embedding |
| `sample_audio_speaker(wav)` | Extract speaker from audio |
| `interrupt()` | Interrupt ongoing generation |

Sources: [ChatTTS/core.py:31-750]()

### Parameter Classes

**RefineTextParams**:
Controls the text refinement stage.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt` | str | "" | Control tokens for text generation |
| `top_P` | float | 0.7 | Nucleus sampling parameter |
| `top_K` | int | 20 | Top-K sampling parameter |
| `temperature` | float | 0.7 | Controls randomness |
| `repetition_penalty` | float | 1.0 | Penalizes repetition |
| `max_new_token` | int | 384 | Maximum new tokens to generate |
| `min_new_token` | int | 0 | Minimum new tokens to generate |
| `show_tqdm` | bool | True | Show progress bar |
| `ensure_non_empty` | bool | True | Ensure non-empty output |
| `manual_seed` | Optional[int] | None | Random seed for reproducibility |

**InferCodeParams**:
Controls the audio code generation stage.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt` | str | "[speed_5]" | Control tokens for audio |
| `spk_emb` | Optional[str] | None | Speaker embedding |
| `spk_smp` | Optional[str] | None | Speaker sample encoding |
| `txt_smp` | Optional[str] | None | Text sample for speaker |
| `temperature` | float | 0.3 | Controls randomness |
| `repetition_penalty` | float | 1.05 | Penalizes repetition |
| `max_new_token` | int | 2048 | Maximum new tokens |
| `stream_batch` | int | 24 | Batch size for streaming |
| `stream_speed` | int | 12000 | Speed of streaming |
| `pass_first_n_batches` | int | 2 | Skip first N batches in streaming |

Sources: [ChatTTS/core.py:181-206]()

## Conclusion

The ChatTTS Python API provides flexible and powerful text-to-speech capabilities that can be integrated into various applications. From basic speech synthesis to advanced voice cloning and streaming, the API offers extensive customization options while maintaining a straightforward interface for common use cases.

---

# Page: Asset Management

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/checksum.yml](.github/workflows/checksum.yml)
- [ChatTTS/res/sha256_map.json](ChatTTS/res/sha256_map.json)
- [ChatTTS/utils/dl.py](ChatTTS/utils/dl.py)
- [tools/checksum/tmpl.go](tools/checksum/tmpl.go)

</details>



## Purpose and Scope

This document details how ChatTTS manages model assets - how they are downloaded, verified, stored, and loaded into the system. Asset management is a critical component that ensures the integrity and proper functioning of all models required for text-to-speech synthesis.

This page covers:
- Asset structure and organization
- File integrity verification via SHA256 checksums
- Asset downloading mechanisms
- Cross-platform compatibility

## Asset Structure

ChatTTS requires several model files to function properly. These files are organized in a specific directory structure.

```mermaid
flowchart TD
    Root["ChatTTS Root Directory"] --> AssetDir["asset/"]
    AssetDir --> CoreModels["Core Models"]
    AssetDir --> GPTDir["gpt/"]
    AssetDir --> TokenizerDir["tokenizer/"]
    
    CoreModels --> Decoder["Decoder.safetensors"]
    CoreModels --> DVAE["DVAE.safetensors"]
    CoreModels --> Embed["Embed.safetensors"]
    CoreModels --> Vocos["Vocos.safetensors"]
    
    GPTDir --> GPTConfig["config.json"]
    GPTDir --> GPTModel["model.safetensors"]
    
    TokenizerDir --> TokenMap["special_tokens_map.json"]
    TokenizerDir --> TokenConfig["tokenizer_config.json"]
    TokenizerDir --> Tokenizer["tokenizer.json"]
```

Sources: [tools/checksum/tmpl.go:1-15](), [ChatTTS/utils/dl.py:69-108]()

Each of these files serves a specific purpose in the TTS pipeline:

| Asset File | Purpose |
|------------|---------|
| `Decoder.safetensors` | Audio decoding model |
| `DVAE.safetensors` | Discrete Variational Autoencoder model |
| `Embed.safetensors` | Speaker embedding model |
| `Vocos.safetensors` | Neural vocoder for waveform generation |
| `gpt/config.json` | GPT model configuration |
| `gpt/model.safetensors` | GPT model weights for text-to-audio code generation |
| `tokenizer/*.json` | Text tokenization components |

## Asset Verification System

ChatTTS implements a robust verification system to ensure all asset files are authentic and uncorrupted. This is done through SHA256 hash verification.

```mermaid
flowchart TD
    AssetRequest["Asset Request"] --> CheckExists{"File\nExists?"}
    
    CheckExists -->|"No"| DownloadNeeded["Download Required"]
    CheckExists -->|"Yes"| CalcHash["Calculate SHA256 Hash"]
    
    CalcHash --> CompareHash{"Hash\nMatches?"}
    
    CompareHash -->|"Yes"| AssetValid["Asset Valid"]
    CompareHash -->|"No"| HandleInvalid["Handle Invalid File"]
    
    HandleInvalid --> CreateBackup["Create .bak File"]
    HandleInvalid --> DeleteInvalid["Delete Invalid File"]
    HandleInvalid --> DownloadNeeded
    
    DownloadNeeded --> DownloadProcess["Download Process"]
    DownloadProcess --> CalcHash
```

Sources: [ChatTTS/utils/dl.py:12-43]()

### Hash Verification Process

The asset verification process involves several key functions:

1. `sha256()` - Calculates SHA256 hash using memory-mapped I/O for efficiency
2. `check_model()` - Verifies individual model files against expected hash
3. `check_folder()` - Checks all files in a specific directory
4. `check_all_assets()` - Orchestrates verification of all asset files

When a hash mismatch is detected, the system can:
- Create a backup of the invalid file with `.bak` extension
- Remove the invalid file
- Trigger a re-download of the correct file

The expected hashes are stored in a JSON map:

```mermaid
classDiagram
    class SHA256Map {
        +String sha256_asset_Decoder_safetensors
        +String sha256_asset_DVAE_safetensors
        +String sha256_asset_Embed_safetensors
        +String sha256_asset_Vocos_safetensors
        +String sha256_asset_gpt_config_json
        +String sha256_asset_gpt_model_safetensors
        +String sha256_asset_tokenizer_special_tokens_map_json
        +String sha256_asset_tokenizer_tokenizer_config_json
        +String sha256_asset_tokenizer_tokenizer_json
    }
```

Sources: [ChatTTS/res/sha256_map.json:1-13](), [ChatTTS/utils/dl.py:19-43]()

## Asset Download System

When assets are missing or corrupted, ChatTTS provides a download system to retrieve the correct files.

```mermaid
flowchart TD
    Start["download_all_assets()"] --> DetectPlatform["Detect OS & Architecture"]
    DetectPlatform --> DownloadTool["Download RVC-Models-Downloader"]
    
    DownloadTool --> PrimarySource{"Primary Source\nAvailable?"}
    
    PrimarySource -->|"Yes"| PrimaryDownload["Download from GitHub"]
    PrimarySource -->|"No"| FallbackDownload["Download from Fallback Server"]
    
    PrimaryDownload & FallbackDownload --> ExtractTool["Extract Downloader Tool"]
    ExtractTool --> ExecuteTool["Execute Downloader\nto Fetch Assets"]
    
    subgraph "Archive Handling"
        direction TB
        ArchiveType{"Archive Type?"}
        ArchiveType -->|".tar.gz"| ExtractTarGz["Extract .tar.gz"]
        ArchiveType -->|".zip"| ExtractZip["Extract .zip"]
    end
```

Sources: [ChatTTS/utils/dl.py:114-222]()

### Download Process

The asset download process follows these steps:

1. Detect the operating system and CPU architecture
2. Download the appropriate version of the RVC-Models-Downloader tool
3. Extract the tool and set appropriate permissions
4. Execute the tool to download all ChatTTS assets
5. In case of primary source failure, fall back to alternate sources

The system supports various archive formats:
- `.tar.gz` files (typically for Linux/macOS)
- `.zip` files (typically for Windows)

### Cross-Platform Support

The download system has built-in support for various platforms:

| Architecture | Platform Support |
|--------------|------------------|
| arm64/aarch64 | ARM-based devices (Apple Silicon, ARM Linux) |
| x86/i386/i686 | 32-bit x86 systems |
| x86_64/amd64 | 64-bit x86 systems |
| Windows | Uses .zip archives and .exe executable |
| Linux/macOS | Uses .tar.gz archives with executable permissions |

Sources: [ChatTTS/utils/dl.py:154-177]()

## GitHub Workflow for Checksum Management

ChatTTS maintains the integrity of its asset verification system through an automated GitHub workflow.

```mermaid
flowchart TD
    Trigger["Manual Workflow Trigger"] --> Setup["Setup Go Environment"]
    Setup --> DownloadTool["Run RVC-Models-Downloader"]
    DownloadTool --> CalculateChecksums["Calculate SHA256 Checksums"]
    CalculateChecksums --> CommitChanges["Commit Changes"]
    CommitChanges --> CreatePR["Create Pull Request"]
```

Sources: [.github/workflows/checksum.yml:1-44]()

This workflow:
1. Downloads all model assets using the RVC-Models-Downloader tool
2. Calculates SHA256 checksums for all assets
3. Updates the SHA256 map in the repository
4. Creates a pull request with the updated checksums

This ensures that the expected checksums in the codebase always match the latest official model files.

## Integration with ChatTTS Core

The asset management system integrates with the core ChatTTS system as follows:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Chat as "ChatTTS.Chat"
    participant AssetManager as "Asset Management"
    participant Models as "Models"
    
    User->>Chat: Initialize
    Chat->>AssetManager: check_all_assets()
    
    alt Assets Valid
        AssetManager->>Chat: Assets Verified
        Chat->>Models: Load Models
        Models->>Chat: Models Ready
        Chat->>User: ChatTTS Ready
    else Assets Invalid or Missing
        AssetManager->>AssetManager: download_all_assets()
        AssetManager->>Chat: Assets Downloaded
        Chat->>Models: Load Models
        Models->>Chat: Models Ready
        Chat->>User: ChatTTS Ready
    end
    
    User->>Chat: Perform TTS
    Chat->>Models: Access Models
    Models->>Chat: Generate Speech
    Chat->>User: Audio Output
```

Sources: [ChatTTS/utils/dl.py:66-111]()

When the ChatTTS system initializes, it first checks if all required assets are present and valid. If any assets are missing or corrupted, the system automatically downloads the correct files before proceeding with model loading.

## Best Practices

For developers working with ChatTTS, here are some best practices for asset management:

1. **Never modify model files directly** - This will cause checksum verification failures.
2. **Use the built-in verification system** - Call `check_all_assets()` before attempting to load models.
3. **Keep backups of custom models** - If using custom models, maintain backups as the verification system may replace them.
4. **Clean up .bak files** - These are created when invalid files are detected and can be safely removed once proper files are in place.

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatTTS/res/__init__.py](ChatTTS/res/__init__.py)
- [README.md](README.md)
- [docs/cn/README.md](docs/cn/README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides a comprehensive guide for installing ChatTTS and setting up its dependencies across different platforms. It covers hardware requirements, installation methods, required and optional dependencies, and troubleshooting tips. For information about using the system after installation, see [User Interfaces](#4).

## Hardware Requirements

Before installing ChatTTS, ensure your system meets these minimum requirements:

- **GPU Memory**: At least 4GB VRAM for generating a typical 30-second audio clip
- **Recommended**: NVIDIA GPU with CUDA support for optimal performance (RTF ~0.3 on an RTX 4090)
- **CPU-only**: Possible but significantly slower
- **Disk Space**: ~2GB for models and dependencies

Sources: [README.md:290-291]()

## Installation Methods

ChatTTS offers several installation options depending on your needs:

### 1. PyPI Installation (Recommended)

The simplest way to install the stable release:

```bash
pip install ChatTTS
```

### 2. GitHub Installation (Latest Version)

For the most recent development version:

```bash
pip install git+https://github.com/2noise/ChatTTS
```

### 3. Local Repository Installation

For development or customization:

```bash
# Clone the repository
git clone https://github.com/2noise/ChatTTS
cd ChatTTS

# Install dependencies
pip install --upgrade -r requirements.txt

# Optional: Install in development mode
pip install -e .
```

### 4. Conda Environment Installation

For an isolated Python environment:

```bash
conda create -n chattts python=3.11
conda activate chattts
pip install -r requirements.txt
```

Sources: [README.md:85-103](), [README.md:151-166]()

## Dependency Structure

The following diagram illustrates how dependencies relate to the ChatTTS system components:

```mermaid
graph TD
    subgraph "Core Dependencies"
        Torch["torch>=2.1.0"] --> GPT["ChatTTS.Chat.GPT"]
        Torch --> DVAE["ChatTTS.Chat.DVAE"]
        Torch --> Vocos["ChatTTS.Chat.Vocos"]
        
        TorchAudio["torchaudio"] --> AudioProc["Audio Processing"]
        
        Transformers["transformers>=4.41.1"] --> Tokenizer["ChatTTS.Chat.Tokenizer"]
        Transformers --> GPT
        
        VocosLib["vocos"] --> Vocos
        
        VQ["vector_quantize_pytorch"] --> DVAE
        
        NumPy["numpy<2.0.0"] --> CoreFunc["Core Functions"]
        Numba["numba"] --> CoreFunc
        
        PyBase["pybase16384"] --> Utils["Utility Functions"]
        TQDM["tqdm"] --> Utils
    end
    
    subgraph "Platform-Specific Dependencies"
        Pynini["pynini==2.1.5"] --> Normalizer["ChatTTS.Chat.Normalizer"]
        WeText["WeTextProcessing"] --> Normalizer
        NemoText["nemo_text_processing"] --> Normalizer
    end
    
    subgraph "UI Dependencies"
        Gradio["gradio"] --> WebUI["examples/web/webui.py"]
        IPython["IPython"] --> Notebooks["examples/ipynb/*.ipynb"]
    end
    
    subgraph "Media Processing"
        AV["av"] --> MediaConv["Media Conversion"]
        PyDub["pydub"] --> MediaConv
    end
    
    subgraph "Optional GPU Acceleration"
        VLLM["vllm==0.2.7"] -.-> GPT
        FlashAttn["flash-attn"] -.-> GPT
        TransformerEngine["TransformerEngine"] -.-> GPT
    end
```

Sources: [requirements.txt:1-17](), [setup.py:21-31]()

## Required Dependencies

ChatTTS relies on the following core Python packages:

### Core Dependencies

These are installed automatically when using pip to install ChatTTS:

| Dependency | Version | Purpose |
|------------|---------|---------|
| torch | >=2.1.0 | Deep learning framework |
| torchaudio | Latest | Audio processing utilities |
| numpy | <2.0.0 | Numerical operations |
| numba | Latest | JIT compiler for numerical functions |
| transformers | >=4.41.1 | Transformer models and tokenizers |
| vocos | Latest | Neural vocoder for audio synthesis |
| vector_quantize_pytorch | Latest | Vector quantization for DVAE |
| pybase16384 | Latest | Utility functions |
| tqdm | Latest | Progress bars |

### User Interface Dependencies

For using the web interface and notebook examples:

```
gradio
IPython
```

### Media Processing Dependencies

For handling audio files:

```
av
pydub
```

Sources: [requirements.txt:1-17](), [setup.py:21-31]()

## Platform-Specific Dependencies

### Linux-Only Dependencies

These packages are required for advanced text normalization on Linux systems:

```bash
pynini==2.1.5
WeTextProcessing
nemo_text_processing
```

Note: On Windows and macOS, text normalization will use a simplified approach without these dependencies.

Sources: [requirements.txt:12-14]()

## Optional Dependencies

### 1. vLLM (Linux only)

For optimized language model inference:

```bash
pip install safetensors vllm==0.2.7 torchaudio
```

### 2. FlashAttention-2 (Not Currently Recommended)

```bash
pip install flash-attn --no-build-isolation
```

Note: Currently not recommended as it may slow down generation speed according to [Hugging Face issue #26990](https://github.com/huggingface/transformers/issues/26990).

### 3. TransformerEngine (Not Currently Recommended)

```bash
pip install git+https://github.com/NVIDIA/TransformerEngine.git@stable
```

Note: The adaptation of TransformerEngine is currently under development and may not run properly.

Sources: [README.md:104-134]()

## Installation Process Flow

The following diagram shows the typical installation workflow:

```mermaid
flowchart TD
    Start["Start Installation"] --> CheckMethod{"Choose\nInstallation Method"}
    
    CheckMethod -->|"pip install ChatTTS"| PyPI["PyPI Installation"]
    CheckMethod -->|"pip install git+..."| GitHub["GitHub Installation"]
    CheckMethod -->|"git clone & install"| Local["Local Repository"]
    CheckMethod -->|"conda create"| Conda["Conda Environment"]
    
    PyPI & GitHub & Local & Conda --> InstallDeps["Install Core Dependencies"]
    
    InstallDeps --> CheckPlatform{"Operating\nSystem?"}
    
    CheckPlatform -->|"Linux"| Linux["Install Linux-Specific\nText Normalization"]
    CheckPlatform -->|"Windows/macOS"| Other["Use Simplified\nText Normalization"]
    
    Linux & Other --> CheckGPU{"Using\nNVIDIA GPU?"}
    
    CheckGPU -->|"Yes"| OptGPU["Consider Optional\nGPU Acceleration"]
    CheckGPU -->|"No"| SkipGPU["Skip GPU\nAcceleration"]
    
    OptGPU & SkipGPU --> Verify["Verify Installation"]
    
    Verify --> End["Installation Complete"]
```

Sources: [README.md:85-134](), [README.md:151-166]()

## Verifying Installation

After installation, verify that ChatTTS is working correctly:

```python
import ChatTTS
import torch
import torchaudio

# Initialize ChatTTS
chat = ChatTTS.Chat()

# Load models (set compile=True for better performance if supported)
chat.load(compile=False)

# Test with a simple text
wavs = chat.infer(["Hello, this is a test."])

# Save the audio output
try:
    torchaudio.save("test_output.wav", torch.from_numpy(wavs[0]).unsqueeze(0), 24000)
except:
    torchaudio.save("test_output.wav", torch.from_numpy(wavs[0]), 24000)
```

If this runs without errors and produces an audio file, your installation is successful.

Sources: [README.md:168-190]()

## Troubleshooting Common Installation Issues

### PyTorch and CUDA Issues

1. Ensure you have the correct PyTorch version installed: `torch>=2.1.0`
2. For NVIDIA GPUs, install the CUDA-enabled version from the [PyTorch website](https://pytorch.org/get-started/locally/)
3. Check CUDA version compatibility with your installed PyTorch
4. Ensure your GPU drivers are up to date

### Linux Text Normalization Issues

If text normalization isn't working properly on Linux:

1. Verify pynini installation: `pip show pynini`
2. Check if WeTextProcessing and nemo_text_processing are installed correctly

### Memory Issues

If you encounter out-of-memory errors:

1. Reduce batch size when processing multiple texts
2. Try setting `compile=False` when loading models
3. Close other GPU-intensive applications

### Import Errors

If you encounter import errors:

1. Verify that all dependencies are installed: `pip install -r requirements.txt`
2. Ensure you're using a compatible Python version (3.8-3.11 recommended)

Sources: [README.md:290-299]()

## Licenses and Distribution

ChatTTS is distributed under dual licensing:

1. **Code**: AGPLv3+ license
2. **Model**: CC BY-NC 4.0 license (for educational and research use only)

Note that commercial use of the model is not permitted under this license.

Sources: [README.md:56-62]()

This completes the installation and dependencies guide for ChatTTS. For information about using the system, refer to the [User Interfaces](#4) documentation.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatTTS/model/cuda/__init__.py](ChatTTS/model/cuda/__init__.py)
- [ChatTTS/model/cuda/patch.py](ChatTTS/model/cuda/patch.py)
- [ChatTTS/model/cuda/te_llama.py](ChatTTS/model/cuda/te_llama.py)

</details>



This document covers the advanced features and optimizations available in ChatTTS that enable improved performance, deployment flexibility, and fine-grained control over speech generation. These features are primarily intended for users seeking to maximize inference speed, deploy the system in production environments, or gain precise control over the generated speech output.

For basic usage information, see [Core Architecture](#2) and [User Interfaces](#4).

## CUDA Optimizations

ChatTTS includes specialized optimizations for NVIDIA GPUs through integration with NVIDIA's Transformer Engine (TE). This integration provides significant performance improvements for the transformer-based models used in the system.

### Transformer Engine Integration Architecture

```mermaid
flowchart TD
    A["ChatTTS GPT Model"] --> B["Standard PyTorch\nImplementation"]
    A --> C["CUDA-Optimized\nImplementation"]
    C --> D["TELlamaModel"]
    D --> E["TE TransformerLayer"]
    E --> F["Mixed Precision Operations"]
    E --> G["Optimized Attention Mechanisms"]
    E --> H["Faster Inference on NVIDIA GPUs"]
```

The CUDA optimization works by temporarily replacing (monkey-patching) the standard Hugging Face Transformers library's LLaMA decoder implementation with a Transformer Engine-optimized version during model initialization.

Sources: [ChatTTS/model/cuda/te_llama.py:96-111](), [ChatTTS/model/cuda/__init__.py:1-2]()

### Implementation Components

```mermaid
classDiagram
    class TELlamaModel {
        +__new__(config)
        +from_state_dict(state_dict, config)
    }
    
    class TELlamaDecoderLayer {
        -hidden_size
        -ffn_hidden_size
        -num_attention_heads
        -te_rope_emb
        +forward(hidden_states, attention_mask)
    }
    
    class replace_decoder {
        <<context manager>>
    }
    
    class LlamaRMSNorm {
        +weight
        +variance_epsilon
        +forward(hidden_states)
    }
    
    TELlamaModel ..> replace_decoder : uses
    replace_decoder ..> TELlamaDecoderLayer : replaces standard decoder
    replace_decoder ..> LlamaRMSNorm : replaces standard norm
    TELlamaDecoderLayer --|> "te.pytorch.TransformerLayer" : extends
```

The CUDA optimization architecture consists of several key components:

1. **`TELlamaModel`**: Factory class that creates an LLaMA model with Transformer Engine optimizations
   - Uses the `replace_decoder` context manager to swap implementations at initialization time
   - Provides the `from_state_dict` method to load weights correctly from standard models

2. **`TELlamaDecoderLayer`**: A wrapper around Transformer Engine's `TransformerLayer` 
   - Configures Transformer Engine for LLaMA architecture specifics
   - Implements a compatible interface with Hugging Face's `LlamaDecoderLayer`
   - Sets up rotary position embeddings for positional encoding

3. **`replace_decoder`**: Context manager for temporary monkey patching
   - Replaces the standard implementation classes during model creation
   - Restores original implementations afterward
   - Ensures compatibility with the rest of the codebase

4. **`LlamaRMSNorm`**: Custom implementation of RMS normalization for LLaMA
   - Provides the layer normalization functionality needed by the model
   - Maintains compatibility with Transformer Engine

Sources: [ChatTTS/model/cuda/te_llama.py:28-48](), [ChatTTS/model/cuda/te_llama.py:50-93](), [ChatTTS/model/cuda/patch.py:4-18]()

### Weight Transfer Process

When loading a pre-trained model into the TE-optimized architecture, a special weight mapping process is required:

```mermaid
flowchart TD
    A["Standard HF State Dict"] --> B["_replace_params()"]
    C["TE Model State Dict"] --> B
    D["Model Config"] --> B
    B --> E["Update TE-specific Parameters"]
    E --> F["_load_state_dict_into_model()"]
    F --> G["Fully Loaded TE Model"]
```

The `_replace_params` function performs a parameter mapping between standard Hugging Face parameter names and their Transformer Engine counterparts:

| Hugging Face Parameter | Transformer Engine Parameter |
|------------------------|------------------------------|
| `input_layernorm.weight` | `self_attention.layernorm_qkv.layer_norm_weight` |
| `self_attn.q_proj.weight` | `self_attention.layernorm_qkv.query_weight` |
| `self_attn.k_proj.weight` | `self_attention.layernorm_qkv.key_weight` |
| `self_attn.v_proj.weight` | `self_attention.layernorm_qkv.value_weight` |
| `self_attn.o_proj.weight` | `self_attention.proj.weight` |
| `post_attention_layernorm.weight` | `layernorm_mlp.layer_norm_weight` |
| `mlp.gate_proj.weight` + `mlp.up_proj.weight` | `layernorm_mlp.fc1_weight` |
| `mlp.down_proj.weight` | `layernorm_mlp.fc2_weight` |

Sources: [ChatTTS/model/cuda/te_llama.py:114-192]()

## ONNX Export

ChatTTS supports exporting models to ONNX (Open Neural Network Exchange) format for deployment in production environments where PyTorch may not be available or optimal.

### ONNX Export Benefits

```mermaid
flowchart LR
    A["ChatTTS PyTorch Model"] --> B["ONNX Export"]
    B --> C["ONNX Model"]
    C --> D["ONNX Runtime"]
    C --> E["TensorRT"]
    C --> F["Other ONNX-Compatible\nFrameworks"]
    D & E & F --> G["Optimized Inference"]
    
    H["Benefits"] --> I["Framework Independence"]
    H --> J["Runtime Optimization"]
    H --> K["Deployment Flexibility"]
    H --> L["Reduced Dependencies"]
```

Exporting to ONNX format provides several key benefits:

1. **Cross-platform compatibility**: Deploy models on platforms without PyTorch dependencies
2. **Performance optimization**: Leverage platform-specific inference optimizations
3. **Integration flexibility**: Connect with various deployment tools and services
4. **Reduced dependencies**: Minimize production environment requirements

## Advanced Generation Control

ChatTTS provides various parameters and techniques to control the speech generation process, enabling fine-grained customization of the output.

### Generation Parameters

```mermaid
flowchart TD
    A["Text Input"] --> B["Apply Generation Controls"]
    B --> C["Model Inference"]
    C --> D["Generated Speech"]
    
    E["Generation Controls"] --> F["Sampling Parameters"]
    E --> G["Prosody Controls"]
    E --> H["Voice Selection"]
    
    F --> F1["Temperature"]
    F --> F2["Top-k / Top-p"]
    
    G --> G1["Speech Rate"]
    G --> G2["Emphasis"]
    G --> G3["Pauses"]
    
    H --> H1["Speaker Embeddings"]
    H --> H2["Style Transfer"]
    
    F1 & F2 & G1 & G2 & G3 & H1 & H2 --> B
```

Key parameters for controlling generation include:

| Parameter | Description | Effect |
|-----------|-------------|--------|
| Temperature | Controls randomness in sampling | Higher values increase variability |
| Top-k / Top-p | Filters sampling distribution | Controls diversity vs. quality tradeoff |
| Speech rate | Adjusts speaking speed | Affects overall tempo of speech |
| Emphasis markers | Highlight specific words | Creates more natural prosody |
| Pause markers | Insert natural breaks | Improves rhythm and phrasing |
| Speaker embeddings | Choose voice characteristics | Determines the voice identity |

### Text Preprocessing Controls

Advanced features are often implemented through text preprocessing that inserts special tokens or markers into the input text before feeding it to the model. These markers can control aspects like:

- Pauses and breathing
- Emphasis on specific words
- Emotional tone
- Pronunciation of difficult words
- Language switching for multilingual content

By combining these advanced features, users can optimize ChatTTS for their specific use cases, whether that involves maximizing performance on GPU hardware, deploying in production environments, or fine-tuning the quality and style of the generated speech.

---

# Page: CUDA Optimizations

# CUDA Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatTTS/model/cuda/__init__.py](ChatTTS/model/cuda/__init__.py)
- [ChatTTS/model/cuda/patch.py](ChatTTS/model/cuda/patch.py)
- [ChatTTS/model/cuda/te_llama.py](ChatTTS/model/cuda/te_llama.py)

</details>



This page documents the GPU acceleration features in ChatTTS, focusing on CUDA optimizations that enhance performance for inference. These optimizations primarily leverage NVIDIA's Transformer Engine (TE) to accelerate the underlying transformer models.

For information about exporting models to other formats like ONNX, see [ONNX Export](#7.2).

## Introduction

ChatTTS implements several CUDA-specific optimizations to improve inference speed and efficiency on NVIDIA GPUs. The core of these optimizations is the integration with NVIDIA's Transformer Engine, which provides high-performance implementations of transformer layers specifically optimized for NVIDIA hardware.

The optimizations primarily target the GPT-based components of the inference pipeline, which are typically the most computationally intensive parts of the text-to-speech system.

Sources:
- [ChatTTS/model/cuda/te_llama.py:1-193]()
- [ChatTTS/model/cuda/__init__.py:1-2]()

## Transformer Engine Integration Architecture

The following diagram illustrates how the Transformer Engine components are integrated into the ChatTTS system:

```mermaid
flowchart TB
    subgraph "ChatTTS System"
        GPTModel["GPT Model"]
        DVAE["DVAE"]
        Vocos["Vocos"]
    end

    subgraph "CUDA Optimization Layer"
        direction LR
        TELlamaModel["TELlamaModel"]
        TELlamaDecoderLayer["TELlamaDecoderLayer"]
        LlamaRMSNorm["LlamaRMSNorm"]
    end

    subgraph "External Libraries"
        TransformerEngine["NVIDIA Transformer Engine"]
        HFLlama["HuggingFace LLaMA Implementation"]
    end

    GPTModel --> TELlamaModel
    TELlamaModel --> TELlamaDecoderLayer
    TELlamaModel --> LlamaRMSNorm
    TELlamaDecoderLayer --> TransformerEngine
    LlamaRMSNorm --> TransformerEngine
    TELlamaModel -.-> HFLlama
```

The architecture uses a monkey-patching approach to replace the standard HuggingFace LLaMA implementation with TE-optimized versions while maintaining the same interface.

Sources:
- [ChatTTS/model/cuda/te_llama.py:96-111]()
- [ChatTTS/model/cuda/__init__.py:1-2]()

## Component Replacement Mechanism

ChatTTS uses a context manager to temporarily replace the standard HuggingFace transformer components with their TE-optimized counterparts:

```mermaid
sequenceDiagram
    participant App as "ChatTTS Application"
    participant CM as "replace_decoder Context Manager"
    participant HF as "HuggingFace LlamaModel"
    participant TE as "Transformer Engine Components"
    
    App->>CM: Enter context manager
    CM->>HF: Replace LlamaDecoderLayer with TELlamaDecoderLayer
    CM->>HF: Replace LlamaRMSNorm with custom implementation
    CM-->>App: Continue execution
    App->>HF: Create LlamaModel
    HF->>TE: Use TE components during initialization
    App->>CM: Exit context manager
    CM->>HF: Restore original components
```

This approach enables seamless integration without modifying the original HuggingFace code.

Sources:
- [ChatTTS/model/cuda/te_llama.py:28-47]()
- [ChatTTS/model/cuda/te_llama.py:96-111]()

## Key Components

### TELlamaModel

`TELlamaModel` is the entry point for the TE-optimized LLaMA model. It leverages the context manager to replace standard components with TE-optimized versions during initialization.

```mermaid
classDiagram
    class TELlamaModel {
        +__new__(cls, config) LlamaModel
        +from_state_dict(cls, state_dict, config) LlamaModel
    }
    
    class LlamaModel {
        +forward(input_ids, attention_mask, ...)
    }
    
    TELlamaModel ..> LlamaModel : creates
```

The `from_state_dict` method handles loading pre-trained weights, mapping them correctly from the HuggingFace format to the TE format.

Sources:
- [ChatTTS/model/cuda/te_llama.py:96-131]()

### TELlamaDecoderLayer

This class wraps Transformer Engine's `TransformerLayer` to make it compatible with HuggingFace's `LlamaDecoderLayer` interface:

```mermaid
classDiagram
    class TELlamaDecoderLayer {
        +te_rope_emb
        +__init__(config)
        +forward(hidden_states, attention_mask, ...)
    }
    
    class TransformerLayer {
        +forward(hidden_states, attention_mask, rotary_pos_emb, ...)
    }
    
    TELlamaDecoderLayer --|> TransformerLayer : extends
```

Key features:
- Custom initialization to match LLaMA configuration
- Pre-computed rotary position embeddings
- Interface adaptation to match HuggingFace API

Sources:
- [ChatTTS/model/cuda/te_llama.py:50-93]()

### Custom LlamaRMSNorm

A custom implementation of the RMSNorm layer used in LLaMA models:

```mermaid
classDiagram
    class LlamaRMSNorm {
        +weight: Parameter
        +variance_epsilon: float
        +__init__(hidden_size, eps)
        +forward(hidden_states)
    }
    
    class Module {
    }
    
    LlamaRMSNorm --|> Module : extends
```

This implementation ensures numerical stability while maintaining compatibility with the TE optimization pipeline.

Sources:
- [ChatTTS/model/cuda/patch.py:1-19]()

## Parameter Conversion

Converting between HuggingFace and Transformer Engine models requires remapping parameters due to architectural differences. The `_replace_params` function handles this conversion:

```mermaid
flowchart LR
    subgraph "HuggingFace Parameters"
        HFInput["input_layernorm.weight"]
        HFQ["self_attn.q_proj.weight"]
        HFK["self_attn.k_proj.weight"]
        HFV["self_attn.v_proj.weight"]
        HFO["self_attn.o_proj.weight"]
        HFPostAttn["post_attention_layernorm.weight"]
        HFGate["mlp.gate_proj.weight"]
        HFUp["mlp.up_proj.weight"]
        HFDown["mlp.down_proj.weight"]
    end

    subgraph "Transformer Engine Parameters"
        TELN["self_attention.layernorm_qkv.layer_norm_weight"]
        TEQ["self_attention.layernorm_qkv.query_weight"]
        TEK["self_attention.layernorm_qkv.key_weight"]
        TEV["self_attention.layernorm_qkv.value_weight"]
        TEO["self_attention.proj.weight"]
        TEPostLN["layernorm_mlp.layer_norm_weight"]
        TEFC1["layernorm_mlp.fc1_weight"]
        TEFC2["layernorm_mlp.fc2_weight"]
    end

    HFInput --> TELN
    HFQ --> TEQ
    HFK --> TEK
    HFV --> TEV
    HFO --> TEO
    HFPostAttn --> TEPostLN
    HFGate --> TEFC1
    HFUp --> TEFC1
    HFDown --> TEFC2
```

This conversion process is critical for correctly initializing the TE model with weights from a pre-trained HuggingFace model.

Sources:
- [ChatTTS/model/cuda/te_llama.py:134-192]()

## Usage Considerations

When using the CUDA-optimized version of ChatTTS, consider these important points:

1. **Hardware Requirements**:
   - NVIDIA GPU with Compute Capability 7.0+ (Volta architecture or newer)
   - Sufficient VRAM for model and inference

2. **Software Requirements**:
   - CUDA Toolkit 11.4+
   - NVIDIA Transformer Engine
   - PyTorch with CUDA support

3. **Performance Tradeoffs**:
   - While TE optimizations significantly improve throughput, the initial setup time may be longer
   - Memory usage patterns differ from standard PyTorch implementations

4. **Integration Process**:
   - The optimizations are applied automatically when the appropriate hardware is detected
   - No explicit user configuration is required in most cases

Sources:
- [ChatTTS/model/cuda/te_llama.py:1-8]()
- [ChatTTS/model/cuda/te_llama.py:61-79]()

## Performance Impact

NVIDIA's Transformer Engine provides several optimization techniques that can significantly improve inference performance:

| Optimization | Description | Performance Impact |
|-------------|-------------|-------------------|
| FP8 Precision | Uses 8-bit floating point format where appropriate | Up to 2x throughput improvement |
| Kernel Fusion | Combines multiple operations into single GPU kernels | Reduced memory bandwidth usage |
| Optimized CUDA Kernels | Custom implementations of attention and MLP blocks | Better utilization of GPU hardware |
| Memory Layout Optimization | Strategic tensor organization for better memory access patterns | Improved cache utilization |
| Multi-GPU Strategies | Optimized patterns for multi-GPU deployment | Better scaling across multiple GPUs |

Note that the actual performance improvement depends on the specific model configuration, hardware, and input characteristics.

Sources:
- [ChatTTS/model/cuda/te_llama.py:50-93]()

## Integration with ChatTTS

The CUDA optimizations integrate with the broader ChatTTS system as follows:

```mermaid
flowchart TD
    TextInput["Text Input"] --> TextRefine["Text Refinement"]
    TextRefine --> CodeGen["Audio Code Generation"]
    CodeGen --> AudioDecode["Audio Decoding"]
    
    subgraph "CUDA-Optimized Components"
        style CodeGen fill:#ddd,stroke:#333,stroke-width:2px
        
        subgraph "Audio Code Generation"
            SpeakerEmbed["Apply speaker embedding"]
            GPTInfer["GPT generates audio codes (TE-optimized)"]
            LogitsProcess["Apply temperature & sampling"]
        end
    end
    
    SpeakerEmbed --> GPTInfer
    GPTInfer --> LogitsProcess
```

The CUDA optimizations primarily affect the LLaMA-based GPT model used in the audio code generation phase, which is typically the most computationally intensive part of the inference pipeline.

Sources:
- [ChatTTS/model/cuda/__init__.py:1-2]()
- [ChatTTS/model/cuda/te_llama.py:96-111]()

## Conclusion

The CUDA optimizations in ChatTTS leverage NVIDIA's Transformer Engine to significantly improve performance on compatible hardware. By replacing standard transformer components with TE-optimized versions, ChatTTS maintains the same model architecture and weights while benefiting from hardware-specific optimizations.

These optimizations are particularly important for real-time applications where inference latency is critical, and they enable more efficient scaling of the system to handle multiple concurrent requests.

For information about other deployment optimizations, such as exporting to ONNX format, see [ONNX Export](#7.2).

---

# Page: ONNX Export

# ONNX Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/onnx/README.md](examples/onnx/README.md)
- [examples/onnx/exporter.py](examples/onnx/exporter.py)
- [examples/onnx/gpt.py](examples/onnx/gpt.py)
- [examples/onnx/modeling_llama.py](examples/onnx/modeling_llama.py)

</details>



## Purpose and Scope

This document describes how to export the ChatTTS models to ONNX (Open Neural Network Exchange) and JIT (PyTorch Just-In-Time) formats for deployment. ONNX provides a standardized format that allows models to be deployed across a variety of platforms and hardware accelerators, while PyTorch JIT enables optimized model execution. This page covers the export process for all major components of the ChatTTS system: GPT, DVAE (Decoder), and Vocos.

For information on other advanced features, see [Advanced Features](#7), and for CUDA optimizations specifically, see [CUDA Optimizations](#7.1).

## Export Overview

```mermaid
flowchart LR
    subgraph "Model Components"
        GPT["GPT Model"] 
        DVAE["DVAE Model"]
        Vocos["Vocos Model"]
    end

    subgraph "Export Utilities"
        Exporter["exporter.py"]
    end

    subgraph "Exported Formats"
        ONNX_Models["ONNX Models"]
        JIT_Models["JIT Models"]
    end

    GPT --> Exporter
    DVAE --> Exporter
    Vocos --> Exporter
    
    Exporter -- "export_gpt()" --> ONNX_Models
    Exporter -- "export_decoder()" --> JIT_Models
    Exporter -- "export_vocos()" --> ONNX_Models
```

Sources: [examples/onnx/exporter.py](). [examples/onnx/README.md]().

## Prerequisites

Before exporting models, ensure you have the necessary dependencies installed:

```bash
pip install onnx -U
```

Additionally, make sure you have the pre-trained ChatTTS models downloaded and configured correctly. The exporter uses the default configuration from `ChatTTS.config.Config()` to determine model settings and file paths.

Sources: [examples/onnx/README.md](). [examples/onnx/exporter.py:10-14]().

## Using the Exporter

The exporter script provides command-line arguments to export different components:

```bash
# Export GPT model
python examples/onnx/exporter.py --gpt

# Export DVAE decoder
python examples/onnx/exporter.py --decoder

# Export Vocos model
python examples/onnx/exporter.py --vocos

# Export all models
python examples/onnx/exporter.py --gpt --decoder --vocos
```

You can also specify custom input and output directories:

```bash
python examples/onnx/exporter.py --gpt --pth_dir ./custom_models --out_dir ./exported_models
```

Sources: [examples/onnx/exporter.py:24-36](). [examples/onnx/README.md:7-11]().

## GPT Model Export

### Export Process and Architecture

The GPT model is exported as multiple ONNX submodels to optimize inference and work around ONNX limitations. This component-based approach allows for more efficient deployment, especially on specialized hardware like TPUs.

```mermaid
flowchart TD
    subgraph "GPT Export Components"
        direction LR
        GPT["GPT Model"] --> |Split into components| Components
        
        subgraph "Components"
            Embed["Embedding Modules"]
            Blocks["Transformer Blocks"]
            Heads["LM Head Modules"]
            Greedy["Greedy Sampling"]
        end
        
        Components --> ONNX["ONNX Files"]
    end
    
    subgraph "Embedding Models"
        EmbText["embedding_text.onnx"]
        EmbCode["embedding_code.onnx"]
        EmbCodeCache["embedding_code_cache.onnx"]
    end
    
    subgraph "Transformer Block Models"
        Block["block_[id].onnx"]
        BlockCache["block_cache_[id].onnx"]
    end
    
    subgraph "Head Models"
        LMHeadText["lm_head_text.onnx"]
        LMHeadCode["lm_head_code.onnx"]
        GreedyText["greedy_head_text.onnx"]
        GreedyCode["greedy_head_code.onnx"]
    end
    
    Embed --> EmbText
    Embed --> EmbCode
    Embed --> EmbCodeCache
    
    Blocks --> Block
    Blocks --> BlockCache
    
    Heads --> LMHeadText
    Heads --> LMHeadCode
    
    Greedy --> GreedyText
    Greedy --> GreedyCode
```

Sources: [examples/onnx/exporter.py:40-346](). [examples/onnx/gpt.py:11-89]().

### GPT Component Details

The GPT model is decomposed into the following components:

| Component Type | Files | Purpose |
|----------------|-------|---------|
| Embedding | embedding_text.onnx | Text token embedding |
| Embedding | embedding_code.onnx | Audio code embedding |
| Embedding | embedding_code_cache.onnx | Audio code embedding with cache |
| Transformer | block_[0-N].onnx | Transformer layers (one file per layer) |
| Transformer | block_cache_[0-N].onnx | Transformer layers with caching (one file per layer) |
| Output | lm_head_text.onnx | Text logits computation |
| Output | lm_head_code.onnx | Audio code logits computation |
| Sampling | greedy_head_text.onnx | Greedy decoding for text |
| Sampling | greedy_head_code.onnx | Greedy decoding for audio codes |

The model uses a fixed sequence length of 512 tokens and is configured based on the ChatTTS configuration system parameters.

Sources: [examples/onnx/exporter.py:52-59](). [examples/onnx/exporter.py:75-346]().

### GPT Export Implementation Details

```mermaid
sequenceDiagram
    participant User
    participant Exporter as "exporter.py"
    participant GPTModel as "GPT Model"
    participant ONNX as "ONNX Export"
    
    User->>Exporter: Run with --gpt flag
    Exporter->>GPTModel: Initialize GPT from config
    Exporter->>GPTModel: Load pre-trained weights
    
    Exporter->>ONNX: Export embedding modules
    Note over ONNX: embedding_text.onnx<br>embedding_code.onnx<br>embedding_code_cache.onnx
    
    loop For each transformer layer
        Exporter->>ONNX: Export block module
        Exporter->>ONNX: Export block_cache module
    end
    
    Exporter->>ONNX: Export lm_head modules
    Note over ONNX: lm_head_text.onnx<br>lm_head_code.onnx
    
    Exporter->>ONNX: Export greedy_head modules
    Note over ONNX: greedy_head_text.onnx<br>greedy_head_code.onnx
    
    Exporter->>User: Export complete
```

The exporter performs the following steps for the GPT model:

1. Creates a GPT model instance based on the ChatTTS configuration
2. Loads pre-trained weights from the configured path
3. Defines PyTorch modules for each component to be exported
4. Exports each component using `torch.onnx.export()` with appropriate inputs, input names, and output names
5. Saves the exported ONNX models to the specified output directory

Sources: [examples/onnx/exporter.py:40-346](). [examples/onnx/gpt.py:11-89]().

## Decoder (DVAE) Export

Unlike the GPT model, the DVAE decoder is exported to PyTorch JIT format rather than ONNX:

```mermaid
flowchart LR
    subgraph "DVAE Export"
        DVAE["DVAE Model"] --> Load["Load Pre-trained Weights"]
        Load --> Wrapper["Create decode() Wrapper"]
        Wrapper --> Trace["JIT Trace Model"]
        Trace --> Save["Save as decoder_jit.pt"]
    end
```

The export process:

1. Initializes a DVAE model with the ChatTTS configuration
2. Loads pre-trained weights
3. Creates a wrapper function that calls the DVAE decoder in "decode" mode
4. Traces the model using PyTorch's JIT tracing capability
5. Saves the traced model as a JIT file

Sources: [examples/onnx/exporter.py:349-370]().

## Vocos Export

The Vocos vocoder is exported to ONNX format:

```mermaid
flowchart LR
    subgraph "Vocos Export"
        Config["Load Configuration"] --> Components["Initialize Components"]
        Components --> Model["Create Vocos Model"]
        Model --> Weights["Load Pre-trained Weights"]
        Weights --> Wrapper["Create Wrapper Function"]
        Wrapper --> Trace["JIT Trace Model"]
        Trace --> Export["Export to ONNX"]
    end
    
    subgraph "Components"
        FeatExtractor["Feature Extractor"]
        Backbone["Backbone"]
        Head["Fourier Head"]
    end
    
    Components --- FeatExtractor
    Components --- Backbone
    Components --- Head
```

The Vocos export process:

1. Initializes feature extractor, backbone, and Fourier head components based on the ChatTTS configuration
2. Constructs a Vocos model from these components
3. Loads pre-trained weights
4. Creates a wrapper function that processes input through the backbone and head
5. Traces the model using PyTorch's JIT tracing
6. Exports the traced model to ONNX format with ONNX opset version 12

Note that the exported Vocos model doesn't include the inverse STFT operation due to TPU compatibility issues. This operation must be performed separately during post-processing.

Sources: [examples/onnx/exporter.py:373-414]().

## Deployment Considerations

### Model Input/Output Specifications

The exported models have specific input and output requirements:

| Model | Input Shape | Output Shape | Notes |
|-------|-------------|--------------|-------|
| GPT Embedding | [1, seq_len] | [1, seq_len, hidden_size] | seq_len up to 512 |
| GPT Block | [1, seq_len, hidden_size] | [1, seq_len, hidden_size] | Plus cache tensors |
| GPT Block Cache | [1, 1, hidden_size] | [1, 1, hidden_size] | Plus updated cache tensors |
| DVAE Decoder | [1, 768, 1024] | Mel spectrogram | JIT format |
| Vocos | [1, 100, 2048] | [mag, real, imag] | Requires post-processing |

Sources: [examples/onnx/exporter.py:164-175](). [examples/onnx/exporter.py:364-370](). [examples/onnx/exporter.py:390-414]().

### Hardware Compatibility Notes

The exported models are particularly optimized for deployment on various hardware accelerators, including TPUs:

```mermaid
flowchart TD
    Models["Exported Models"] --> |Deploy to| Platforms["Deployment Platforms"]
    
    subgraph "Platforms"
        CPU["CPU"]
        GPU["NVIDIA GPU"]
        TPU["TPUs / Specialized Hardware"]
        Mobile["Mobile Devices"]
        WebML["Web ML Runtimes"]
    end
```

When deploying on TPUs, note the following:
- The Vocos model doesn't include iSTFT operations due to TPU compatibility
- The GPT model is split into multiple components for optimized execution
- Some operations might require specific hardware support or fallback implementations

Sources: [examples/onnx/exporter.py:392-395](). [examples/onnx/README.md:13-14]().

## Usage Example

A typical workflow for using the exported models in deployment:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant GPT as "GPT ONNX Models"
    participant DVAE as "DVAE JIT Model"
    participant Vocos as "Vocos ONNX Model"
    participant PostProc as "Post-Processing"
    
    App->>GPT: Input text tokens
    GPT->>GPT: Process through embedding
    
    loop For each token position
        GPT->>GPT: Process through transformer blocks
    end
    
    GPT->>App: Audio codes
    App->>DVAE: Forward audio codes
    DVAE->>App: Mel spectrogram
    App->>Vocos: Forward mel spectrogram
    Vocos->>PostProc: Magnitude and phase components
    PostProc->>App: Final audio waveform
```

Sources: [examples/onnx/exporter.py:40-414]().

## Conclusion

Exporting ChatTTS models to ONNX and JIT formats enables deployment across various platforms and hardware accelerators. The export process is tailored to each component's requirements, with GPT being split into multiple optimized submodels, DVAE exported to JIT, and Vocos exported to ONNX with special handling for TPU compatibility.

By following the instructions in this document, you can export models for your deployment environment and benefit from optimized inference performance.

Sources: [examples/onnx/exporter.py](). [examples/onnx/README.md]().

---

# Page: Advanced Generation Control

# Advanced Generation Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatTTS/model/processors.py](ChatTTS/model/processors.py)
- [examples/web/ex.py](examples/web/ex.py)

</details>



## Purpose and Scope

This document details the advanced generation parameters and techniques available in ChatTTS for fine-tuning the speech generation process. It covers the control mechanisms that affect how the GPT model generates audio codes, producing more natural and expressive speech. For information about basic usage and model configuration, see [Core Architecture](#2) and [Text-to-Speech Pipeline](#2.1).

## Generation Parameters Overview

ChatTTS provides several parameters that allow precise control over the generated speech. These parameters influence the randomness, variety, and repetition patterns in the audio output.

```mermaid
flowchart LR
    text["Text Input"] --> gpt["GPT Model"]
    gpt --> logits["Raw Logits"]
    
    subgraph "Generation Control Parameters"
        topP["top_P\n(Nucleus Sampling)"]
        topK["top_K\n(Top-K Sampling)"]
        repPenalty["repetition_penalty\n(Prevent Repetition)"]
    end
    
    logits --> warpers["Logits Warpers"]
    logits --> processors["Logits Processors"]
    
    topP --> warpers
    topK --> warpers
    repPenalty --> processors
    
    warpers --> processedLogits["Processed Logits"]
    processors --> processedLogits
    
    processedLogits --> sampling["Sampling"]
    sampling --> audioTokens["Audio Tokens"]
    audioTokens --> audio["Generated Audio"]
```

The key generation parameters are:

| Parameter | Description | Typical Range | Effect |
|-----------|-------------|---------------|--------|
| `top_P` | Controls the cumulative probability threshold for nucleus sampling | 0.0 - 1.0 | Higher values include more token options, increasing variability |
| `top_K` | Limits the number of highest probability tokens to consider | 1 - 50 | Lower values make output more focused and deterministic |
| `repetition_penalty` | Penalizes tokens that have appeared recently | 1.0 - 2.0 | Higher values reduce repetition patterns in speech |

Sources: [ChatTTS/model/processors.py:38-58](), [examples/web/ex.py:1-29]()

## Logits Processing System

The logits processing system transforms the raw probability distributions produced by the GPT model before sampling tokens. This enables precise control over the audio generation characteristics.

```mermaid
classDiagram
    class gen_logits {
        +Function(num_code, top_P, top_K, repetition_penalty)
        +Returns logits_warpers, logits_processors
    }
    
    class TopPLogitsWarper {
        +top_P: float
        +min_tokens_to_keep: int
        +__call__(input_ids, scores)
    }
    
    class TopKLogitsWarper {
        +top_k: int
        +min_tokens_to_keep: int
        +__call__(input_ids, scores)
    }
    
    class CustomRepetitionPenaltyLogitsProcessorRepeat {
        +penalty: float
        +max_input_ids: int
        +past_window: int
        +__call__(input_ids, scores)
    }
    
    gen_logits --> TopPLogitsWarper: creates if top_P provided
    gen_logits --> TopKLogitsWarper: creates if top_K provided
    gen_logits --> CustomRepetitionPenaltyLogitsProcessorRepeat: creates if repetition_penalty != 1
```

### Warpers vs. Processors

ChatTTS employs two types of logits manipulation components:

1. **Logits Warpers**: Modify the probability distribution of token selection
   - `TopPLogitsWarper`: Implements nucleus sampling by keeping only the top tokens whose cumulative probability exceeds the threshold `top_P`
   - `TopKLogitsWarper`: Keeps only the top `top_K` tokens with highest probability

2. **Logits Processors**: Apply penalties or other transformations to logits
   - `CustomRepetitionPenaltyLogitsProcessorRepeat`: Penalizes tokens that have appeared recently in the generation

Sources: [ChatTTS/model/processors.py:6-35](), [ChatTTS/model/processors.py:38-58]()

## Custom Repetition Penalty

ChatTTS implements a custom repetition penalty processor that specifically targets audio code generation. This component helps prevent monotonous speech patterns by reducing the likelihood of selecting recently generated tokens.

The custom implementation considers:
- A penalty factor (`penalty`) that scales the logits of repeated tokens
- A window of past tokens to consider (`past_window`, fixed at 16)
- A maximum number of input tokens to affect (`max_input_ids`)

The algorithm works by:
1. Creating a one-hot encoding of recent input tokens
2. Counting frequency of each token in the window
3. Calculating a penalty scaling factor based on frequency
4. Applying different scaling operations depending on whether logits are positive or negative

Sources: [ChatTTS/model/processors.py:6-35]()

## Parameter Tuning Strategies

Adjusting generation parameters can significantly impact speech quality and character. Here are effective tuning strategies for different use cases:

### Natural Conversational Speech

For natural-sounding dialogue:
- `top_P`: 0.7-0.8 (moderate variety but still coherent)
- `top_K`: 15-20 (enough options for natural variation)
- `repetition_penalty`: 1.2-1.5 (mild prevention of repetitive patterns)

### Expressive Dramatic Speech

For more expressive or dramatic reading:
- `top_P`: 0.5-0.6 (more focused but still varied)
- `top_K`: 10-15 (narrower selection for controlled expression)
- `repetition_penalty`: 1.5-2.0 (stronger prevention of repetition for dynamic speech)

### Consistent Technical Narration

For consistent, precise technical narration:
- `top_P`: 0.3-0.5 (more deterministic output)
- `top_K`: 5-10 (limited options for consistency)
- `repetition_penalty`: 1.0-1.2 (minimal repetition control)

Sources: [examples/web/ex.py:1-29]()

## Example Parameter Configurations

The repository includes example parameter configurations for different scenarios:

```mermaid
flowchart TD
    subgraph "Example 1: Chinese Text (Moderate Variation)"
        p1["Parameters"]
        p1 --> tp1["top_P: 0.7"]
        p1 --> tk1["top_K: 20"]
        p1 --> temp1["Temperature: 0.3"]
        p1 --> rep1["Repetition Penalty: Default"]
    end
    
    subgraph "Example 2: English Question (Balanced)"
        p2["Parameters"]
        p2 --> tp2["top_P: 0.5"]
        p2 --> tk2["top_K: 10"]
        p2 --> temp2["Temperature: 0.5"]
        p2 --> rep2["Repetition Penalty: Default"]
    end
    
    subgraph "Example 3: Mixed Content with Prosody Controls"
        p3["Parameters"]
        p3 --> tp3["top_P: 0.4"]
        p3 --> tk3["top_K: 7"]
        p3 --> temp3["Temperature: 0.8"]
        p3 --> rep3["Repetition Penalty: Default"]
    end
```

These examples demonstrate how parameters can be adjusted based on:
- Language (Chinese, English, mixed)
- Content type (question, statement, technical description)
- Presence of prosodic controls (breaks, laughter, etc.)

Sources: [examples/web/ex.py:1-29]()

## Integration with Generation Pipeline

Advanced generation controls integrate into the broader TTS pipeline at the audio code generation stage:

```mermaid
flowchart LR
    text["Text Input"] --> textRefine["Text Refinement"]
    textRefine --> codeGen["Audio Code Generation"]
    codeGen --> audioDecode["Audio Decoding"]
    
    subgraph "Audio Code Generation Detail"
        gptModel["GPT Model"] --> rawLogits["Raw Logits"]
        rawLogits --> genControls["Generation Controls"]
        genControls --> sampleTokens["Token Sampling"]
        sampleTokens --> audioTokens["Audio Tokens"]
        
        genParams["gen_logits()\nParameters"] --> genControls
    end
    
    codeGen -.-> gptModel
    audioTokens -.-> audioDecode
```

The generation controls are applied after the GPT model produces its raw logits, but before tokens are sampled, allowing for precise control over the characteristics of the generated speech.

Sources: [ChatTTS/model/processors.py:38-58]()

## Technical Implementation

The core implementation revolves around the `gen_logits` function, which constructs and returns the appropriate logits warpers and processors based on the provided parameters:

```python
def gen_logits(
    num_code: int,
    top_P=0.7,
    top_K=20,
    repetition_penalty=1.0,
):
    # Create warpers (TopP, TopK)
    # Create processors (RepetitionPenalty)
    # Return both for use during generation
```

This function is called during the inference process to set up the generation control mechanisms before the actual token sampling occurs.

Sources: [ChatTTS/model/processors.py:38-58]()

## Best Practices and Recommendations

When experimenting with generation parameters:

1. **Start with defaults**: Begin with the default values (`top_P=0.7`, `top_K=20`, `repetition_penalty=1.0`) and adjust incrementally.

2. **Parameter interaction**: Note that parameters interact with each other. For example, a high `top_P` combined with a high `top_K` may lead to more variable results than intended.

3. **Language considerations**: Different languages may benefit from different parameter settings. Chinese often works well with slightly higher `top_K` values compared to English.

4. **Content-based tuning**: Adjust parameters based on content type – questions, statements, technical content, and emotional speech may all benefit from different settings.

5. **Test systematically**: When finding optimal parameters, change one value at a time and compare results to understand the impact.

Sources: [examples/web/ex.py:1-29]()

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/close-issue.yml](.github/workflows/close-issue.yml)
- [.github/workflows/pull-format.yml](.github/workflows/pull-format.yml)
- [.github/workflows/push-format.yml](.github/workflows/push-format.yml)
- [.github/workflows/unitest.yml](.github/workflows/unitest.yml)
- [tests/#511.py](tests/#511.py)
- [tests/#588.py](tests/#588.py)
- [tests/testall.sh](tests/testall.sh)

</details>



This document provides essential information for developers who want to contribute to or test ChatTTS. It covers the testing infrastructure, continuous integration workflows, and development best practices. For information about installation and dependencies, see [Installation and Dependencies](#6).

## Testing Infrastructure

ChatTTS implements a standardized testing approach to ensure code quality and prevent regressions. Testing is integral to the development process and is automatically run on code changes.

### Test Organization

```mermaid
flowchart TD
    subgraph "Test Infrastructure"
        TestRunners["Test Runners"]
        UnitTests["Unit Tests"]
        RegressionTests["Regression Tests"]
        TestScript["testall.sh"]
    end

    TestRunners -->|"executes"| TestScript
    TestScript -->|"runs all"| UnitTests
    TestScript -->|"runs all"| RegressionTests
    
    UnitTests -->|"includes"| FunctionalTests["Functional Tests"]
    RegressionTests -->|"includes"| BugFixes["Bug Fix Verification"]
    
    GithubActions["GitHub Actions"] -->|"triggers"| TestRunners
```

Sources: [tests/testall.sh](), [.github/workflows/unitest.yml]()

### Key Test Files

ChatTTS contains various test files, with two notable categories:

1. **Unit and Functional Tests**: Verify specific functionality works as expected
2. **Regression Tests**: Named by issue numbers (e.g., `#511.py`, `#588.py`) to verify specific bug fixes

The regression tests are particularly important as they ensure previously fixed issues don't reappear.

```mermaid
classDiagram
    class TestRunner {
        +run_all_tests()
        +check_exit_code()
    }
    
    class UnitTest {
        +test_specific_functionality()
    }
    
    class RegressionTest {
        +issue_number: String
        +test_specific_bugfix()
    }
    
    TestRunner --> UnitTest: runs
    TestRunner --> RegressionTest: runs
    
    class Test588 {
        +test_text_refinement()
    }
    
    class Test511 {
        +test_tts_with_breaks()
    }
    
    RegressionTest <|-- Test588
    RegressionTest <|-- Test511
```

Sources: [tests/#588.py](), [tests/#511.py](), [tests/testall.sh]()

## Running Tests Locally

Developers can run the entire test suite using the `testall.sh` script. This script executes all Python test files in the `tests` directory and reports any failures.

To run all tests:

```bash
./tests/testall.sh
```

The script will execute each test file and report success or failure. The exit code will be non-zero if any test fails, making it suitable for integration with CI/CD pipelines.

Sources: [tests/testall.sh]()

## Example Tests

### Text Refinement Test (#588)

This test verifies that text refinement doesn't excessively expand the input text. It checks if the refined text is more than 4 times longer than the input, which would indicate a potential issue with the refinement process.

Key components:
- Initializes a `ChatTTS.Chat` instance
- Tests refinement with Chinese text inputs
- Uses regex to trim tags from the output
- Validates the output length

Sources: [tests/#588.py]()

### Text-to-Speech with Breaks Test (#511)

This test ensures that the TTS system can properly handle text with special break tokens (`[uv_break]`). It verifies that:
- The system can process texts with breaks without failing
- The resulting audio is correctly generated

Sources: [tests/#511.py]()

## Continuous Integration

ChatTTS uses GitHub Actions for continuous integration, automatically running tests and formatting code to maintain quality and consistency.

```mermaid
flowchart TD
    subgraph "GitHub Events"
        Push["Push to branch"]
        PullRequest["Pull Request"]
    end
    
    subgraph "CI Workflows"
        UnitTest["Unit Test Workflow"]
        PullFormat["PR Format Check"]
        PushFormat["Code Standardization"]
        CloseIssue["Inactive Issue Closer"]
    end
    
    Push -->|"triggers"| UnitTest
    Push -->|"on main/dev"| PushFormat
    PullRequest -->|"triggers"| UnitTest
    PullRequest -->|"triggers"| PullFormat
    
    subgraph "CI Actions"
        RunTests["Run Tests"]
        FormatCode["Format with Black"]
        VerifyFormatting["Verify Formatting"]
        CreatePR["Create Format PR"]
        ClosePR["Close Invalid PR"]
    end
    
    UnitTest -->|"executes"| RunTests
    PullFormat -->|"executes"| VerifyFormatting
    PullFormat -->|"executes"| ClosePR
    PushFormat -->|"executes"| FormatCode
    PushFormat -->|"executes"| CreatePR
```

Sources: [.github/workflows/unitest.yml](), [.github/workflows/pull-format.yml](), [.github/workflows/push-format.yml](), [.github/workflows/close-issue.yml]()

### Unit Test Workflow

The Unit Test workflow runs on both push and pull request events. It performs the following steps:

1. Checks out the repository code
2. Sets up Python environment (versions 3.8, 3.9, 3.10)
3. Installs dependencies
4. Runs all tests using the `testall.sh` script

This workflow helps ensure that code changes don't break existing functionality across multiple Python versions.

Sources: [.github/workflows/unitest.yml]()

### Code Formatting Workflows

ChatTTS maintains consistent code style using the Black formatter and enforces it through CI:

1. **Pull Request Format Check**: Verifies that code in PRs follows the style guidelines
2. **Push Format Workflow**: Automatically formats code pushed to main/dev branches

Both workflows use Black to ensure code consistency, but they operate at different stages of the development process.

Sources: [.github/workflows/pull-format.yml](), [.github/workflows/push-format.yml]()

#### Pull Request Validation

When a pull request is created, the CI system:

1. Verifies the PR targets the `dev` branch (changes base branch if possible)
2. Closes PRs that improperly target other branches
3. Formats the code using Black
4. Commits back formatting changes

This ensures all contributed code follows project style guidelines.

Sources: [.github/workflows/pull-format.yml]()

#### Automatic Code Standardization

For direct pushes to main branches, the workflow:

1. Formats code with Black
2. Creates a new pull request with formatting changes
3. Labels the PR as a formatting change

This approach maintains code style without disrupting the development workflow.

Sources: [.github/workflows/push-format.yml]()

### Issue Management

ChatTTS automatically manages issues through a scheduled workflow that:

1. Identifies inactive issues (30+ days without activity)
2. Labels them as "stale"
3. Closes issues that remain inactive for 15 more days
4. Exempts issues with specific labels like "help wanted" or "enhancement"

This keeps the issue tracker focused on active concerns while preserving important long-term items.

Sources: [.github/workflows/close-issue.yml]()

## Development Best Practices

When contributing to ChatTTS, developers should follow these best practices:

### Code Contribution Guidelines

1. **Branch Strategy**:
   - Create PRs against the `dev` branch, not `main`
   - PRs to other branches will be automatically redirected or closed

2. **Code Formatting**:
   - Code is automatically formatted with Black
   - No need to manually format code before submission
   - Jupyter notebooks are also formatted

3. **Testing**:
   - Add tests for new features
   - Create regression tests for bug fixes (named with the issue number)
   - Ensure all tests pass before submitting a PR

### Regression Testing

For bug fixes, create a new test file in the `tests` directory named after the issue number (e.g., `#123.py`). This approach:

1. Documents the issue that was fixed
2. Provides test coverage to prevent regression
3. Makes it clear which test corresponds to which issue

```mermaid
flowchart LR
    subgraph "Development Process"
        Issue["Issue Reported"] -->|"Fix Implemented"| FixPR["PR with Fix"]
        FixPR -->|"Add Regression Test"| TestFile["tests/#issue.py"]
        TestFile -->|"Verified by"| CI["CI Pipeline"]
        CI -->|"Merged to"| DevBranch["dev branch"]
    end
```

Sources: [tests/#588.py](), [tests/#511.py]()

## Multi-Platform Testing Support

ChatTTS runs tests across multiple platforms and Python versions to ensure broad compatibility:

```mermaid
flowchart TD
    PR["Pull Request"] -->|"triggers"| CIMatrix["CI Matrix"]
    
    subgraph "CI Matrix"
        Python38["Python 3.8"]
        Python39["Python 3.9"]
        Python310["Python 3.10"]
        Ubuntu["Ubuntu"]
    end
    
    Python38 --- Ubuntu
    Python39 --- Ubuntu
    Python310 --- Ubuntu
    
    CIMatrix -->|"executes on all combinations"| TestSuite["Test Suite"]
    TestSuite -->|"reports"| Results["Test Results"]
```

Sources: [.github/workflows/unitest.yml]()

### Platform-Specific Considerations

Some tests include platform-specific code to handle differences between operating systems:

```python
if sys.platform == "darwin":
    os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
```

This ensures tests run correctly across different environments, particularly when dealing with GPU acceleration differences.

Sources: [tests/#588.py:1-4](), [tests/#511.py:1-4]()

## Conclusion

The ChatTTS testing and development infrastructure provides a robust framework for maintaining code quality and preventing regressions. By leveraging GitHub Actions for CI/CD, the project ensures that all contributions meet quality standards before being merged. Developers should follow the established practices for contributing, which include creating PRs against the `dev` branch, adding appropriate tests, and letting the CI system handle code formatting.

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [docs/es/README.md](docs/es/README.md)
- [docs/fr/README.md](docs/fr/README.md)
- [docs/jp/README.md](docs/jp/README.md)
- [docs/kr/README.md](docs/kr/README.md)
- [docs/ru/README.md](docs/ru/README.md)

</details>



## Purpose and Scope

This document outlines the internationalization (i18n) features of ChatTTS, covering language support for text-to-speech synthesis and documentation availability. It explains how to use ChatTTS with different languages and provides information about current language capabilities and limitations.

## Documentation Internationalization

ChatTTS provides documentation in multiple languages to make the system accessible to a wider audience.

### Available Languages

The project documentation is available in seven languages:

```mermaid
graph LR
    EN["English (Primary)"] --- CN["Chinese (简体中文)"]
    EN --- JP["Japanese (日本語)"]
    EN --- RU["Russian (Русский)"]
    EN --- ES["Spanish (Español)"]
    EN --- FR["French (Français)"]
    EN --- KR["Korean (한국어)"]
```

Sources: [docs/jp/README.md:7](], [docs/ru/README.md:7](], [docs/es/README.md:13-14](], [docs/fr/README.md:15](], [docs/kr/README.md:15]()

Each README file includes a navigation bar at the top that allows users to switch between all available language versions.

### Documentation Synchronization

The English documentation serves as the source of truth. Other language versions may not always be updated simultaneously, as noted in the Japanese documentation:

> 以下の内容は最新情報ではない可能性がありますのでご了承ください。全ての内容は英語版に基準することになります。

(Translation: "Please note that the following content may not be up-to-date. All content will be based on the English version.")

Similar notes appear in Russian, Spanish, Korean, and other non-English documentation.

Sources: [docs/jp/README.md:3](], [docs/ru/README.md:3](], [docs/es/README.md:17-18](], [docs/kr/README.md:20]()

## TTS Language Support

### Officially Supported Languages

ChatTTS currently officially supports text-to-speech generation for:

- English
- Chinese

This is explicitly stated in multiple language versions of the documentation.

Sources: [docs/jp/README.md:9](], [docs/ru/README.md:9](], [docs/es/README.md:26-28]()

### Language Processing Architecture

The following diagram illustrates how different languages are processed in the ChatTTS pipeline:

```mermaid
flowchart TD
    Input["Text Input (Any Language)"] --> Normalizer["Language-Specific Normalizer"]
    Normalizer --> GPT["GPT Model"]
    GPT --> DVAE["DVAE"]
    DVAE --> Vocos["Vocos"]
    Vocos --> Audio["Generated Speech"]
    
    subgraph "Language Processing"
        LangDetect["Language Detection"]
        TextNorm["Text Normalization"]
        ProsodyControl["Prosody Control Application"]
    end
    
    Normalizer --- LangDetect
    Normalizer --- TextNorm
    Normalizer --- ProsodyControl
```

Sources: Inferred from documentation examples and system architecture

### Experimental Language Support

While English and Chinese are the primary supported languages, the documentation contains examples showing that the model can process text in other languages with experimental support:

- Japanese
- Russian
- Spanish
- French
- Korean

Sources: [docs/jp/README.md:86-97](], [docs/ru/README.md:87-98](], [docs/es/README.md:177-191](], [docs/fr/README.md:210-224](], [docs/kr/README.md:244-258]()

### Mixed Language Support

The system supports mixed language input, allowing text in multiple languages within the same prompt:

```mermaid
sequenceDiagram
    participant User
    participant ChatTTS
    participant Normalizer
    participant GPT
    participant Audio
    
    User->>ChatTTS: "Hello 你好 こんにちは"
    ChatTTS->>Normalizer: Process mixed language input
    Normalizer->>GPT: Normalized mixed text
    GPT->>Audio: Generate coherent multilingual speech
    Audio->>User: Unified speech output
```

Sources: [docs/jp/README.md:88-91](], [docs/ru/README.md:89-92]()

## Using ChatTTS with Different Languages

### Basic Usage

The basic usage pattern remains the same regardless of input language:

```python
import ChatTTS
import torch
import torchaudio

chat = ChatTTS.Chat()
chat.load(compile=False)

# Input text in any supported language
texts = ["您好，这是中文示例。", "Hello, this is an English example."]

wavs = chat.infer(texts)

torchaudio.save("output1.wav", torch.from_numpy(wavs[0]), 24000)
```

Sources: [docs/jp/README.md:34-47](], [docs/ru/README.md:34-47](], [docs/es/README.md:120-133](], [docs/fr/README.md:153-165](], [docs/kr/README.md:174-192]()

### Language-Specific Examples

#### Japanese Example

```python
inputs_jp = """
ChatTTSは、対話アプリケーション用に設計されたテキストから音声へのモデルです。
[uv_break]混合言語入力をサポートし[uv_break]、韻律要素[laugh]の正確な制御を提供します
""".replace('\n', '')

params_refine_text = {
  'prompt': '[oral_2][laugh_0][break_4]'
} 
audio_array_jp = chat.infer(inputs_jp, params_refine_text=params_refine_text)
```

Source: [docs/jp/README.md:86-97]()

#### Russian Example

```python
inputs_ru = """
ChatTTS - это модель преобразования текста в речь, разработанная для диалоговых приложений. 
[uv_break]Она поддерживает смешанный языковой ввод [uv_break]и предлагает возможности множественных говорящих 
""".replace('\n', '')

params_refine_text = {
  'prompt': '[oral_2][laugh_0][break_4]'
} 
audio_array_ru = chat.infer(inputs_ru, params_refine_text=params_refine_text)
```

Source: [docs/ru/README.md:87-98]()

### Korean Example

The Korean documentation also includes examples showing how to use the system with English text (with a note that English is still experimental):

```python
inputs_en = """
chat T T S is a text to speech model designed for dialogue applications. 
[uv_break]it supports mixed language input [uv_break]and offers multi speaker 
capabilities with precise control over prosodic elements like 
[uv_break]laughter[uv_break][laugh], [uv_break]pauses, [uv_break]and intonation. 
""".replace('\n', '')
```

Source: [docs/kr/README.md:244-250]()

## Cross-Language Feature Support

### Prosodic Controls

The prosodic control tokens work consistently across different languages:

| Token | Description | Cross-Language Support |
|-------|-------------|------------------------|
| `[laugh]` | Adds laughter sound | Works in all languages |
| `[uv_break]` | Adds a brief pause | Works in all languages |
| `[lbreak]` | Adds a longer break | Works in all languages |
| `[oral_n]` | Controls oral quality (0-9) | Works in all languages |
| `[break_n]` | Controls pause length (0-7) | Works in all languages |

Sources: [docs/jp/README.md:68-71](], [docs/ru/README.md:68-72](], [docs/es/README.md:154-158](], [docs/fr/README.md:186-190](], [docs/kr/README.md:214-218]()

### Speaker Characteristics

Speaker embeddings work independently of language, allowing consistent voice characteristics across different languages:

```python
# Sample a speaker
rand_spk = chat.sample_random_speaker()

params_infer_code = {
  'spk_emb': rand_spk,
  'temperature': .3,
  'top_P': 0.7,
  'top_K': 20,
}

# Same speaker works for different languages
en_wav = chat.infer(["English text"], params_infer_code=params_infer_code)
zh_wav = chat.infer(["中文文本"], params_infer_code=params_infer_code)
```

Sources: [docs/jp/README.md:55-63](], [docs/ru/README.md:55-63](], [docs/es/README.md:140-149](], [docs/fr/README.md:173-182](], [docs/kr/README.md:202-209]()

## Limitations and Known Issues

The documentation mentions several limitations related to internationalization:

1. **Limited Full Support**: While the model can process text in many languages, optimal performance is currently only guaranteed for English and Chinese.

2. **Experimental Status**: Other languages are described as "experimental" in the documentation.

3. **Stability Issues**: The FAQ sections mention that model stability may not be ideal for all languages:
   > "The stability of the model doesn't seem good enough, with issues like multiple speakers or poor audio quality."

4. **Limited Control Tokens**: In the currently released model, the only token-level control units are `[laugh]`, `[uv_break]`, and `[lbreak]`.

Sources: [docs/jp/README.md:124-126](], [docs/ru/README.md:124-126](], [docs/es/README.md:233-235](], [docs/fr/README.md:265-266](], [docs/kr/README.md:300-301]()

## Future Plans for Language Support

According to the documentation, there are plans to expand language support in future updates:

1. Support for more languages beyond English and Chinese
2. Additional emotional control capabilities across languages
3. Enhanced stability for existing experimental language support

Sources: [docs/jp/README.md:105-110](], [docs/ru/README.md:107-112](], [docs/es/README.md:43-49](], [docs/fr/README.md:44-48](], [docs/kr/README.md:53-58]()

## Conclusion

ChatTTS provides basic internationalization through:

1. Documentation available in seven languages (English, Chinese, Japanese, Russian, Spanish, French, Korean)
2. Official support for English and Chinese TTS
3. Experimental support for other languages
4. Mixed language input capability
5. Language-agnostic prosodic controls and speaker embeddings

For users working with languages other than English and Chinese, it's important to consider the experimental nature of the support and potentially expect varying levels of quality in the generated speech.