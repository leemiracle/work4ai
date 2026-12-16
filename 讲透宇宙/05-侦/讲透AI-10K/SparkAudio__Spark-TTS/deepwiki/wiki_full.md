# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an introduction to Spark-TTS, an efficient LLM-based text-to-speech system that enables high-quality voice synthesis through large language models. This overview covers the system's key features, architecture, components, and deployment options. For detailed installation instructions, refer to [Installation](#2), and for in-depth usage guides, see [Usage Interfaces](#4).

Sources: [README.md:34-38]()

## Introduction to Spark-TTS

Spark-TTS is a text-to-speech synthesis system built on large language model technology. It leverages a Qwen2.5-based architecture to generate natural-sounding speech with support for voice cloning and customization. The system is designed to be efficient and flexible, supporting both research and production environments.

The key innovation of Spark-TTS is its direct audio token generation approach, where a single LLM directly produces speech tokens that can be converted to audio, eliminating the need for separate acoustic feature generation models that are common in other TTS systems.

```mermaid
flowchart LR
    subgraph "Spark-TTS System"
        text["Input Text"] --> LLM["LLM (Qwen2.5)"]
        prompt["Audio Prompt"] --> tokenizer["BiCodecTokenizer"]
        tokenizer --> LLM
        LLM --> tokens["Speech Tokens"]
        tokens --> vocoder["BiCodec Vocoder"]
        vocoder --> audio["Output Audio"]
    end
```

**Diagram: Core Spark-TTS Processing Flow**

Sources: [README.md:38-46]()

## Key Features

Spark-TTS offers several distinctive capabilities that set it apart from traditional TTS systems:

| Feature | Description |
|---------|-------------|
| **Single-Stream Architecture** | Built on Qwen2.5 LLM, directly reconstructs audio from LLM-predicted codes without requiring separate acoustic models |
| **Zero-Shot Voice Cloning** | Can replicate a speaker's voice from just a short audio sample without specific training |
| **Cross-Lingual Support** | Supports both Chinese and English, enabling voice cloning across languages |
| **Controllable Speech** | Allows creation of virtual speakers by adjusting gender, pitch, and speaking rate parameters |

The system also supports code-switching scenarios, where multiple languages can be used within the same speech generation task while maintaining natural pronunciation and voice characteristics.

Sources: [README.md:40-46]()

## System Architecture

Spark-TTS employs a modular architecture centered around the LLM-based speech synthesis engine.

```mermaid
graph TD
    subgraph "User Interfaces"
        WebUI["Web UI\n(webui.py)"]
        CLI["CLI Interface\n(cli/inference.py)"]
        Clients["HTTP/gRPC Clients"]
    end
    
    subgraph "Core Components"
        SparkTTS["SparkTTS Model\nQwen2.5-based"]
        AudioTok["BiCodecTokenizer\nAudio Tokenizer"]
        Vocoder["BiCodec\nVocoder"]
    end
    
    subgraph "Deployment Options"
        Local["Local Inference"]
        Triton["Triton Inference Server"]
    end
    
    WebUI --> SparkTTS
    CLI --> SparkTTS
    Clients --> Triton
    
    SparkTTS --> AudioTok
    SparkTTS --> Vocoder
    
    Local --> SparkTTS
    Triton --> SparkTTS
    
    AudioTok <--> Vocoder
```

**Diagram: System Architecture Components**

The three main components work together to process input and generate speech:

1. **SparkTTS Model**: The core LLM based on Qwen2.5 that processes text input and generates speech tokens
2. **BiCodecTokenizer**: Converts reference audio into tokens that represent speech characteristics
3. **BiCodec Vocoder**: Converts generated speech tokens back into audio waveforms

Sources: [README.md:36-38](), [README.md:42-43]()

## Inference Process

The inference workflow follows distinct paths depending on whether the system is performing voice cloning or controlled voice generation.

```mermaid
flowchart TD
    subgraph "User Input"
        T["Target Text"]
        P["Prompt Audio\n(For Voice Cloning)"]
        PT["Prompt Text\n(Transcript of Prompt)"]
        VC["Voice Control Parameters\n(For Voice Creation)"]
    end
    
    subgraph "Processing"
        AToken["BiCodecTokenizer"]
        TextProc["Text Processor"]
        LLM["SparkTTS LLM"]
        VCode["BiCodec Vocoder"]
    end
    
    T --> TextProc
    P --> AToken
    PT --> TextProc
    VC --> TextProc
    
    AToken --> |"Global & Semantic Tokens"| LLM
    TextProc --> |"Processed Text"| LLM
    
    LLM --> |"Generated Speech Tokens"| VCode
    VCode --> Audio["Generated Audio"]
```

**Diagram: Inference Process Flow**

When performing voice cloning, the system:
1. Processes the reference audio through the BiCodecTokenizer to extract speaker characteristics
2. Tokenizes the target text to be synthesized
3. Generates speech tokens through the LLM that match the reference voice
4. Converts the tokens to audio using the vocoder

For controlled voice generation, the system uses parameter settings instead of reference audio to define the voice characteristics.

Sources: [README.md:49-56]()

## Deployment Options

Spark-TTS offers flexible deployment options to accommodate different use cases:

### Local Deployment

For development and personal use, the system can be run locally using:
- Command-line interface (`cli/inference.py`)
- Web-based user interface (`webui.py`)

### Triton Inference Server Deployment

For production environments requiring higher throughput and scalability, Spark-TTS supports deployment through NVIDIA Triton Inference Server with TensorRT-LLM optimization.

```mermaid
graph TD
    subgraph "Triton Inference Server"
        ATokenizer["Audio Tokenizer Model"]
        TRT_LLM["TensorRT-LLM Model"]
        VocoderM["Vocoder Model"]
        SparkM["spark_tts Model"]
    end
    
    Client["Inference Client\n(HTTP/gRPC)"] --> SparkM
    
    SparkM --> ATokenizer
    SparkM --> TRT_LLM
    SparkM --> VocoderM
    
    ATokenizer --> |"Tokens"| SparkM
    TRT_LLM --> |"Generated Tokens"| SparkM
    VocoderM --> |"Audio"| SparkM
    
    SparkM --> |"Audio Response"| Client
```

**Diagram: Triton Server Deployment**

The Triton deployment achieves significant performance optimization with benchmark results showing real-time factors (RTF) as low as 0.0704, enabling efficient processing of multiple concurrent requests.

Sources: [README.md:146-159]()

## Interfaces

Spark-TTS provides multiple interfaces for interacting with the system:

### Command Line Interface

The CLI allows for scripted or programmatic access to the system's functionality:

```
python -m cli.inference \
    --text "text to synthesis." \
    --device 0 \
    --save_dir "path/to/save/audio" \
    --model_dir pretrained_models/Spark-TTS-0.5B \
    --prompt_text "transcript of the prompt audio" \
    --prompt_speech_path "path/to/prompt_audio"
```

### Web User Interface

The Web UI provides an interactive Gradio-based interface for:
- Voice cloning with uploaded or recorded reference audio
- Voice creation with controllable parameters
- Audio playback and download

Sources: [README.md:109-137]()

## Conclusion

Spark-TTS represents an innovative approach to text-to-speech synthesis by leveraging LLM technology to directly generate speech tokens. Its modular architecture, flexible deployment options, and powerful voice cloning capabilities make it suitable for both research and production applications.

For detailed installation instructions, see [Installation](#2), and for comprehensive usage guides, refer to [Usage Interfaces](#4).

Sources: [README.md:34-46]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example/results/20250225113521.wav](example/results/20250225113521.wav)
- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive instructions for installing Spark-TTS and its dependencies. It covers environment setup, dependency installation, model downloading, and verification of the setup. For information about using the installed system, see [Usage Interfaces](#4).

## System Requirements

Before installing Spark-TTS, ensure your system meets the following requirements:

| Requirement | Specification |
|-------------|---------------|
| Operating System | Linux (primary support) |
| Python Version | 3.12+ |
| PyTorch Version | 2.5+ |
| GPU | CUDA-compatible (recommended) |
| Storage | ~2GB for model |

**Note for Windows Users**: While Linux is the primary supported platform, Windows installation is possible. For detailed Windows installation instructions, refer to the [Windows Installation Guide](https://github.com/SparkAudio/Spark-TTS/issues/5).

## Installation Process

### Installation Flowchart

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Setup Conda Environment"]
    B --> C["Install Dependencies"]
    C --> D["Download Pre-trained Model"]
    D --> E["Verify Installation"]
    
    classDef process fill:#f5f5f5,stroke:#333,stroke-width:1px
    class A,B,C,D,E process
```

Sources: [README.md:68-88]()

### 1. Clone the Repository

Begin by cloning the Spark-TTS repository and navigating to the project directory:

```bash
git clone https://github.com/SparkAudio/Spark-TTS.git
cd Spark-TTS
```

Sources: [README.md:74-77]()

### 2. Set Up Conda Environment

Spark-TTS requires Python 3.12. The recommended method for creating the environment is using Conda:

1. Install Miniconda or Anaconda if not already installed (see the [official Conda documentation](https://docs.conda.io/en/latest/miniconda.html))
2. Create and activate a new Conda environment:

```bash
conda create -n sparktts -y python=3.12
conda activate sparktts
```

Sources: [README.md:79-85]()

### 3. Install Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

For users in mainland China, you can use Aliyun mirror to speed up the installation:

```bash
pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host=mirrors.aliyun.com
```

Sources: [README.md:85-88](), [requirements.txt:1-13]()

## Dependency Overview

The following diagram illustrates the key dependencies of Spark-TTS:

```mermaid
graph TD
    SparkTTS["Spark-TTS"] --> Torch["torch==2.5.1"]
    SparkTTS --> TorchAudio["torchaudio==2.5.1"]
    SparkTTS --> Transformers["transformers==4.46.2"]
    SparkTTS --> Gradio["gradio==5.18.0"]
    
    Torch --> CUDA["CUDA (recommended)"]
    
    subgraph "Audio Processing"
        TorchAudio --> Soundfile["soundfile==0.12.1"]
        TorchAudio --> Soxr["soxr==0.5.0.post1"]
    end
    
    subgraph "Model Utilities"
        Transformers --> Safetensors["safetensors==0.5.2"]
        SparkTTS --> Einops["einops==0.8.1"]
        SparkTTS --> Einx["einx==0.3.0"]
        SparkTTS --> NumPy["numpy==2.2.3"]
        SparkTTS --> OmegaConf["omegaconf==2.3.0"]
    end
    
    subgraph "UI Components"
        Gradio --> Tqdm["tqdm==4.66.5"]
    end
```

Sources: [requirements.txt:1-13]()

## Model Download

After setting up the environment, you need to download the pre-trained Spark-TTS model. There are two methods:

### Method 1: Download via Python

```python
from huggingface_hub import snapshot_download

snapshot_download("SparkAudio/Spark-TTS-0.5B", local_dir="pretrained_models/Spark-TTS-0.5B")
```

### Method 2: Download via Git LFS

```bash
mkdir -p pretrained_models

# Make sure you have git-lfs installed (https://git-lfs.com)
git lfs install

git clone https://huggingface.co/SparkAudio/Spark-TTS-0.5B pretrained_models/Spark-TTS-0.5B
```

Sources: [README.md:90-107]()

## Installation Verification

To verify your installation, run the included example script:

```bash
cd example
bash infer.sh
```

This script performs basic inference to ensure all components are correctly installed and functioning.

Sources: [README.md:112-115]()

## Component Architecture After Installation

The following diagram shows how the installed components relate to each other in the Spark-TTS system:

```mermaid
graph TD
    subgraph "User Interfaces"
        WebUI["Web UI (webui.py)"]
        CLI["CLI Interface (cli/inference.py)"]
    end
    
    subgraph "Core Model Components"
        LLM["LLM Component (Qwen2.5-based)"]
        AudioTokenizer["Audio Tokenizer (BiCodecTokenizer)"]
        Vocoder["Vocoder (BiCodec)"]
    end
    
    subgraph "File Structure"
        ModelDir["pretrained_models/Spark-TTS-0.5B/"]
        ModelDir --> LLMWeights["LLM Weights"]
        ModelDir --> TokenizerWeights["Tokenizer Weights"]
        ModelDir --> VocoderWeights["Vocoder Weights"]
    end
    
    WebUI --> LLM
    CLI --> LLM
    
    LLM --> AudioTokenizer
    LLM --> Vocoder
    
    LLMWeights --> LLM
    TokenizerWeights --> AudioTokenizer
    VocoderWeights --> Vocoder
```

Sources: [README.md:108-127]()

## Next Steps

After completing the installation:

1. For basic command-line usage, see the [Command Line Interface](#4.1)
2. To use the web interface, run `python webui.py --device 0` and refer to the [Web UI](#4.2) documentation
3. For deployment in production environments, explore [Deployment Options](#6)

Sources: [README.md:129-137](), [README.md:146-159]()

## Troubleshooting

If you encounter issues during installation:

1. Ensure all system requirements are met, particularly Python and PyTorch versions
2. Check that the correct CUDA version is installed if using GPU acceleration
3. Verify that all dependencies installed correctly
4. Ensure the model was downloaded completely

For Windows-specific issues, refer to the [Windows Installation Guide](https://github.com/SparkAudio/Spark-TTS/issues/5).

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/SparkTTS.py](cli/SparkTTS.py)
- [sparktts/models/audio_tokenizer.py](sparktts/models/audio_tokenizer.py)

</details>



This page explains the core architecture of Spark-TTS, detailing how the system components work together to enable LLM-based text-to-speech synthesis. For installation instructions, refer to [Installation](#2), and for usage information, see [Usage Interfaces](#4).

## 1. High-Level Architecture

Spark-TTS is built on an architecture that leverages large language models (LLMs) for direct text-to-speech synthesis. The system uses a single Qwen2.5-based LLM to generate audio tokens from text, streamlining the traditional TTS pipeline.

```mermaid
graph TD
    subgraph "User Interface Layer"
        WebUI["Web UI\n(webui.py)"]
        CLI["CLI Interface\n(cli/inference.py)"]
        APIClients["HTTP/gRPC Clients"]
    end
    
    subgraph "Core Processing Layer"
        SparkTTS["SparkTTS\n(Qwen2.5-based LLM)"]
        BiCodecTokenizer["BiCodecTokenizer\n(Audio Tokenizer)"]
        BiCodec["BiCodec\n(Vocoder)"]
    end
    
    subgraph "Deployment Layer"
        LocalInf["Local Inference"]
        TritonServer["Triton Inference Server"]
    end
    
    WebUI --> SparkTTS
    CLI --> SparkTTS
    APIClients --> TritonServer
    TritonServer --> SparkTTS
    
    SparkTTS <--> BiCodecTokenizer
    BiCodecTokenizer <--> BiCodec
    
    LocalInf --- SparkTTS
```

Sources: 
- [README.md:38-44]()
- [cli/SparkTTS.py:27-52]()

## 2. Core Components

Spark-TTS comprises three main technical components that work together to transform text into speech.

### 2.1. SparkTTS Model

The `SparkTTS` class is the central orchestrator of the system:

- **Base Model**: Built on Qwen2.5 large language model
- **Purpose**: Processes text and voice information to generate audio tokens
- **Integration**: Initializes and coordinates the tokenizer, LLM, and audio tokenizer
- **Key Methods**:
  - `_initialize_inference()`: Loads model components
  - `process_prompt()`: Prepares inputs for voice cloning
  - `process_prompt_control()`: Prepares inputs for voice creation
  - `inference()`: Performs the end-to-end TTS conversion

The LLM acts as the core engine, taking tokenized inputs and generating audio token sequences.

Sources:
- [cli/SparkTTS.py:27-52]()
- [cli/SparkTTS.py:157-236]()

### 2.2. Audio Tokenizer (BiCodecTokenizer)

The `BiCodecTokenizer` class handles the conversion between audio waveforms and tokenized representations:

- **Purpose**: Bridges the gap between audio space and token space
- **Components**:
  - Wav2Vec2 Feature Extractor: Extracts features from audio
  - BiCodec model: Handles the encoding/decoding of audio tokens
- **Key Methods**:
  - `tokenize()`: Converts audio into global and semantic tokens
  - `detokenize()`: Converts tokens back into waveform
  - `extract_wav2vec2_features()`: Processes audio using Wav2Vec2

Sources:
- [sparktts/models/audio_tokenizer.py:29-147]()

### 2.3. Vocoder (BiCodec)

The BiCodec vocoder converts the tokens generated by the LLM back into audio waveforms:

- **Purpose**: Final stage of audio synthesis
- **Integration**: Used by the BiCodecTokenizer for detokenization
- **Function**: Transforms semantic and global tokens into coherent speech

Sources:
- [sparktts/models/audio_tokenizer.py:46-48]()
- [sparktts/models/audio_tokenizer.py:132-146]()

## 3. Inference Process Flows

Spark-TTS supports two primary inference paths: voice cloning and voice creation.

```mermaid
flowchart TD
    subgraph "Input"
        Text["Target Text"]
        AudioRef["Reference Audio\n(for Voice Cloning)"]
        PromptText["Prompt Text\n(optional)"]
        VoiceParams["Voice Parameters\n(for Voice Creation)"]
    end
    
    subgraph "SparkTTSProcessor"
        ProcessInput{"Input Type?"}
        ProcessCloning["process_prompt()\nExtract global & semantic tokens"]
        ProcessCreation["process_prompt_control()\nApply voice parameters"]
    end
    
    subgraph "LLMGeneration"
        TokenizeInput["Tokenize prepared prompt"]
        GenerateTokens["Generate new tokens with LLM"]
        ExtractOutput["Extract semantic tokens"]
    end
    
    subgraph "AudioSynthesis"
        Detokenize["detokenize()\nConvert tokens to audio"]
    end
    
    Output["Generated Audio"]
    
    Text --> ProcessInput
    AudioRef --> ProcessInput
    PromptText --> ProcessInput
    VoiceParams --> ProcessInput
    
    ProcessInput -->|"Voice Cloning"| ProcessCloning
    ProcessInput -->|"Voice Creation"| ProcessCreation
    
    ProcessCloning --> TokenizeInput
    ProcessCreation --> TokenizeInput
    
    TokenizeInput --> GenerateTokens
    GenerateTokens --> ExtractOutput
    ExtractOutput --> Detokenize
    
    Detokenize --> Output
```

Sources:
- [cli/SparkTTS.py:52-155]()
- [cli/SparkTTS.py:157-236]()

### 3.1. Voice Cloning Flow

1. **Input Processing**:
   - User provides target text and reference audio
   - Optional prompt text (transcript of reference audio)

2. **Token Extraction**:
   - BiCodecTokenizer processes the reference audio to extract global and semantic tokens
   - Global tokens capture speaker characteristics
   - Semantic tokens capture audio content

3. **Prompt Preparation**:
   - SparkTTS formats tokens and text into a structured prompt
   - Special tokens mark different sections (content, global tokens, semantic tokens)

4. **LLM Generation**:
   - Qwen2.5 generates new semantic tokens for the target text
   - Generation preserves voice characteristics from the reference

5. **Audio Synthesis**:
   - BiCodecTokenizer converts generated tokens back to audio using the BiCodec vocoder

Sources:
- [cli/SparkTTS.py:52-108]()
- [cli/SparkTTS.py:187-193]()
- [sparktts/models/audio_tokenizer.py:119-130]()

### 3.2. Voice Creation Flow

1. **Input Processing**:
   - User provides target text and voice parameters:
     - Gender: male/female
     - Pitch: very_low/low/moderate/high/very_high
     - Speed: very_low/low/moderate/high/very_high

2. **Parameter Tokenization**:
   - Parameters are converted to special tokens
   - Tokens are formatted into a structured prompt

3. **LLM Generation**:
   - Qwen2.5 generates both global and semantic tokens for the specified voice
   - No reference audio needed

4. **Audio Synthesis**:
   - BiCodecTokenizer converts tokens to audio waveform

Sources:
- [cli/SparkTTS.py:110-155]()
- [cli/SparkTTS.py:187-193]()

## 4. Data Flow and Component Communication

The following sequence diagram illustrates the detailed interactions between components during inference:

```mermaid
sequenceDiagram
    actor User
    participant SparkTTS
    participant Tokenizer as "BiCodecTokenizer"
    participant LLM as "Qwen2.5 LLM"
    
    User->>SparkTTS: inference(text, prompt_speech_path, ...)
    
    alt Voice Cloning Path
        SparkTTS->>Tokenizer: tokenize(prompt_speech_path)
        Tokenizer->>Tokenizer: process_audio(wav_path)
        Tokenizer->>Tokenizer: extract_wav2vec2_features()
        Tokenizer->>Tokenizer: model.tokenize(batch)
        Tokenizer-->>SparkTTS: global_tokens, semantic_tokens
        
        SparkTTS->>SparkTTS: process_prompt(text, prompt_speech_path, prompt_text)
        Note over SparkTTS: Format tokens and text into prompt
    else Voice Creation Path
        SparkTTS->>SparkTTS: process_prompt_control(gender, pitch, speed, text)
        Note over SparkTTS: Format parameters into prompt
    end
    
    SparkTTS->>LLM: tokenizer([prompt])
    SparkTTS->>LLM: model.generate(model_inputs)
    LLM-->>SparkTTS: generated_ids
    
    SparkTTS->>SparkTTS: Extract tokens from generated text
    SparkTTS->>Tokenizer: detokenize(global_token_ids, semantic_token_ids)
    Tokenizer->>Tokenizer: model.detokenize()
    Tokenizer-->>SparkTTS: wav
    
    SparkTTS-->>User: audio waveform
```

Sources:
- [cli/SparkTTS.py:157-236]()
- [sparktts/models/audio_tokenizer.py:119-146]()

## 5. Deployment Architectures

Spark-TTS supports two deployment options for different use cases and performance requirements.

### 5.1. Local Deployment

```mermaid
graph TD
    User["User"]
    
    subgraph "Local Deployment"
        WebUI["Web UI\n(webui.py)"]
        CLI["CLI\n(cli/inference.py)"]
        
        subgraph "SparkTTS Components"
            LLM["Qwen2.5 LLM"]
            Tokenizer["BiCodecTokenizer"]
            Vocoder["BiCodec"]
        end
    end
    
    User --> WebUI
    User --> CLI
    
    WebUI --> LLM
    CLI --> LLM
    
    LLM <--> Tokenizer
    Tokenizer <--> Vocoder
```

Local deployment runs directly on the user's machine using PyTorch, suitable for:
- Development and testing
- Personal use cases
- Interactive experiments with voice cloning/creation

This approach provides flexibility but may have performance limitations on less powerful hardware.

Sources:
- [README.md:110-119]()
- [README.md:129-136]()

### 5.2. Triton Inference Server Deployment

```mermaid
graph TD
    subgraph "Client Side"
        HTTPClient["HTTP Client"]
        gRPCClient["gRPC Client"]
    end
    
    subgraph "Triton Server"
        TritonServer["Triton Inference Server"]
        
        subgraph "TensorRT-LLM Pipeline"
            AudioTokenizerModel["Audio Tokenizer Model"]
            TRTLLMModel["TensorRT-LLM Model\n(Optimized Qwen2.5)"]
            VocoderModel["Vocoder Model"]
            SparkEnsemble["spark_tts Ensemble Model"]
        end
    end
    
    HTTPClient --> TritonServer
    gRPCClient --> TritonServer
    
    TritonServer --> SparkEnsemble
    
    SparkEnsemble --> AudioTokenizerModel
    SparkEnsemble --> TRTLLMModel
    SparkEnsemble --> VocoderModel
    
    AudioTokenizerModel --> SparkEnsemble
    TRTLLMModel --> SparkEnsemble
    VocoderModel --> SparkEnsemble
```

Triton deployment leverages NVIDIA's Triton Inference Server with TensorRT-LLM optimizations, suitable for:
- Production environments
- High-throughput applications
- Lower latency requirements

Performance benchmarks on an L20 GPU showed:
- Single concurrency: 876.24ms average latency (RTF: 0.1362)
- 2-way concurrency: 920.97ms average latency (RTF: 0.0737)
- 4-way concurrency: 1611.51ms average latency (RTF: 0.0704)

Sources:
- [README.md:148-157]()

## 6. System Integration

The SparkTTS system integrates its components through a carefully designed API that maintains separation of concerns while enabling efficient data flow.

```mermaid
classDiagram
    class SparkTTS {
        +device
        +model_dir
        +configs
        +sample_rate
        +tokenizer
        +model
        +audio_tokenizer
        +_initialize_inference()
        +process_prompt()
        +process_prompt_control()
        +inference()
    }
    
    class BiCodecTokenizer {
        +device
        +model_dir
        +config
        +model
        +processor
        +feature_extractor
        +_initialize_model()
        +get_ref_clip()
        +process_audio()
        +extract_wav2vec2_features()
        +tokenize_batch()
        +tokenize()
        +detokenize()
    }
    
    class AutoModelForCausalLM {
        +generate()
    }
    
    class BiCodec {
        +tokenize()
        +detokenize()
    }
    
    SparkTTS --> BiCodecTokenizer : uses
    SparkTTS --> AutoModelForCausalLM : uses
    BiCodecTokenizer --> BiCodec : uses
```

The integration is achieved through the following key interfaces:

1. **SparkTTS to BiCodecTokenizer**:
   - `tokenize()`: Converts audio to tokens 
   - `detokenize()`: Converts tokens to audio

2. **SparkTTS to LLM**:
   - Inputs formatted as prompts with special tokens
   - LLM generates tokens that are extracted and passed to the vocoder

3. **BiCodecTokenizer to BiCodec**:
   - BiCodec handles the actual encoding/decoding within the BiCodecTokenizer

This design provides clear separation while maintaining an efficient pipeline for the TTS process.

Sources:
- [cli/SparkTTS.py:27-236]()
- [sparktts/models/audio_tokenizer.py:29-147]()

---

# Page: Usage Interfaces

# Usage Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [cli/inference.py](cli/inference.py)
- [sparktts/utils/token_parser.py](sparktts/utils/token_parser.py)
- [webui.py](webui.py)

</details>



This page provides an overview of the different ways to interact with Spark-TTS. The system offers multiple interfaces designed for different use cases and user requirements, ranging from simple command-line tools to web-based UIs and programmatic APIs.

For detailed deployment instructions, see [Deployment Options](#6), and for specifics about features like voice cloning and voice creation, see [Core Features](#5).

## Interface Types

Spark-TTS provides three primary methods for interacting with the system:

```mermaid
flowchart TD
    User(["User"])
    
    subgraph "Interface Options"
        CLI["Command Line Interface<br>(cli/inference.py)"]
        WebUI["Web UI<br>(webui.py)"]
        API["Programmatic APIs<br>(HTTP/gRPC)"]
    end
    
    subgraph "Core System"
        SparkTTS["SparkTTS Model"]
        Local["Local Inference"]
        Triton["Triton Inference Server"]
    end
    
    User --> CLI
    User --> WebUI
    User --> API
    
    CLI --> Local
    WebUI --> Local
    API --> Triton
    
    Local --> SparkTTS
    Triton --> SparkTTS
```

Sources: [README.md:109-137](), [webui.py:1-269](), [cli/inference.py:1-117]()

### 1. Command Line Interface (CLI)

The CLI provides a straightforward way to interact with Spark-TTS through terminal commands. It's ideal for:
- Batch processing
- Script integration
- Server-side automation
- Testing and development

Basic usage involves running the inference script with appropriate parameters:

```
python -m cli.inference \
    --text "Text to synthesize." \
    --device 0 \
    --save_dir "path/to/save/audio" \
    --model_dir "pretrained_models/Spark-TTS-0.5B" \
    --prompt_text "Transcript of the prompt audio" \
    --prompt_speech_path "path/to/prompt_audio"
```

For detailed CLI usage, refer to [Command Line Interface](#4.1).

Sources: [README.md:109-127](), [cli/inference.py:16-117]()

### 2. Web UI

The Web UI provides a user-friendly graphical interface for Spark-TTS, built with Gradio. It offers:
- Interactive voice cloning
- Voice creation with parameter adjustment
- Real-time audio playback
- Audio recording for reference samples

The interface can be launched with:

```
python webui.py --device 0
```

The Web UI consists of two main tabs:
1. **Voice Clone**: Upload or record reference audio to clone a voice
2. **Voice Creation**: Create synthesized voices by adjusting parameters like gender, pitch, and speed

For detailed Web UI usage, refer to [Web UI](#4.2).

Sources: [README.md:129-137](), [webui.py:16-269]()

### 3. Programmatic APIs (Triton Inference Server)

For production environments and high-throughput applications, Spark-TTS can be deployed with NVIDIA Triton Inference Server, which provides:
- HTTP and gRPC endpoints
- Optimized performance with TensorRT-LLM
- Scalable concurrent processing
- Integration with other systems

```mermaid
flowchart LR
    subgraph "Client Applications"
        HTTPClient["HTTP Client"]
        gRPCClient["gRPC Client"]
    end
    
    subgraph "Triton Server Deployment"
        TritonServer["Triton Inference Server"]
        SparkTTSModel["spark_tts Model"]
        
        subgraph "Component Models"
            AudioTokenizer["Audio Tokenizer"]
            TensorRTLLM["TensorRT-LLM Model"]
            Vocoder["Vocoder"]
        end
    end
    
    HTTPClient --> TritonServer
    gRPCClient --> TritonServer
    TritonServer --> SparkTTSModel
    SparkTTSModel --> AudioTokenizer
    SparkTTSModel --> TensorRTLLM
    SparkTTSModel --> Vocoder
```

Sources: [README.md:146-159]()

## Interface Comparison

The following table compares the features and capabilities of each interface:

| Feature | Command Line Interface | Web UI | Triton API |
|---------|------------------------|--------|------------|
| **Use Case** | Scripts, batch processing, automation | Interactive exploration, demonstration | Production deployment, service integration |
| **Voice Cloning** | ✓ | ✓ | ✓ |
| **Voice Creation** | ✓ | ✓ | ✓ |
| **Real-time Interaction** | Limited | ✓ | ✓ |
| **Concurrency** | Single process | Single process | Multiple concurrent requests |
| **Performance Optimization** | Basic | Basic | TensorRT-LLM acceleration |
| **Implementation** | [cli/inference.py]() | [webui.py]() | [runtime/triton_trtllm]() |

Sources: [README.md:109-159](), [webui.py:1-269](), [cli/inference.py:1-117]()

## Interface Code Structure

```mermaid
classDiagram
    class SparkTTS {
        +inference(text, prompt_speech, prompt_text, gender, pitch, speed)
    }
    
    class CLI {
        +parse_args()
        +run_tts(args)
    }
    
    class WebUI {
        +build_ui(model_dir, device)
        +voice_clone(text, prompt_text, prompt_wav_upload, prompt_wav_record)
        +voice_creation(text, gender, pitch, speed)
    }
    
    class TokenParser {
        +static gender(gender)
        +static mel_level(level)
        +static speed_level(level)
    }
    
    CLI --> SparkTTS : uses
    WebUI --> SparkTTS : uses
    SparkTTS --> TokenParser : uses
```

Sources: [cli/inference.py:16-117](), [webui.py:16-269](), [sparktts/utils/token_parser.py:1-188]()

## Interface Parameters

All interfaces support the following core parameters:

1. **Text Input**
   - The text to be synthesized into speech

2. **Voice Cloning Parameters**
   - `prompt_speech`: Reference audio for voice cloning
   - `prompt_text`: Transcript of the reference audio (optional)

3. **Voice Creation Parameters**
   - `gender`: "male" or "female"
   - `pitch`: Voice pitch level ("very_low" to "very_high")
   - `speed`: Speaking rate ("very_low" to "very_high")

In the Web UI, pitch and speed parameters are presented as sliders with values 1-5, which are mapped to text values internally.

Sources: [cli/inference.py:28-61](), [webui.py:51-65](), [webui.py:99-135](), [sparktts/utils/token_parser.py:22-28]()

## Hardware and Platform Compatibility

All interfaces support multiple hardware configurations:

- CUDA-capable GPUs (recommended)
- Apple Silicon with MPS (Metal Performance Shaders)
- CPU (for development and testing, with reduced performance)

The interfaces automatically detect the available hardware and configure themselves appropriately.

Sources: [cli/inference.py:72-84](), [webui.py:34-45]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/inference.py](cli/inference.py)
- [example/infer.sh](example/infer.sh)

</details>



This document provides detailed guidance on using the Spark-TTS command line interface (CLI) for text-to-speech generation. The CLI offers a programmatic way to access Spark-TTS capabilities, including voice cloning and voice creation. For information about the web interface, see [Web UI](#4.2).

## Overview

The Spark-TTS CLI provides a straightforward way to perform text-to-speech synthesis from the command line. It supports all core Spark-TTS features including:

- Regular text-to-speech conversion
- Zero-shot voice cloning using reference audio
- Voice creation with customizable parameters (gender, pitch, speed)

The CLI is implemented in the `cli/inference.py` file and can be executed as a Python module.

Sources: [cli/inference.py:1-117](), [README.md:117-127]()

## CLI Architecture

The command line interface follows a simple architecture that handles argument parsing, model initialization, and inference execution:

```mermaid
flowchart TD
    A["CLI Entry Point<br>(cli.inference)"] --> B["parse_args()"]
    B --> C["run_tts()"]
    C --> D["Device Setup<br>(CUDA/MPS/CPU)"]
    D --> E["SparkTTS Model<br>Initialization"]
    E --> F["Inference<br>Execution"]
    F --> G["Audio Output<br>Generation"]
    G --> H["Save WAV File"]

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [cli/inference.py:28-117]()

## Command Line Arguments

The CLI accepts the following arguments:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model_dir` | string | pretrained_models/Spark-TTS-0.5B | Path to the model directory |
| `--save_dir` | string | example/results | Directory to save generated audio files |
| `--device` | int | 0 | CUDA device number |
| `--text` | string | (required) | Text for TTS generation |
| `--prompt_text` | string | (optional) | Transcript of prompt audio |
| `--prompt_speech_path` | string | (optional) | Path to prompt audio file |
| `--gender` | string | (optional) | Voice gender: "male" or "female" |
| `--pitch` | string | (optional) | Voice pitch: "very_low", "low", "moderate", "high", "very_high" |
| `--speed` | string | (optional) | Speech speed: "very_low", "low", "moderate", "high", "very_high" |

Sources: [cli/inference.py:28-61]()

## Inference Workflow

The following diagram illustrates how user inputs flow through the command line interface to produce audio output:

```mermaid
flowchart TD
    subgraph "User Input"
        A1["--text<br>Target text to synthesize"]
        A2["--prompt_speech_path<br>Reference audio"]
        A3["--prompt_text<br>Reference transcript"]
        A4["Voice Control Parameters<br>(gender/pitch/speed)"]
    end

    subgraph "SparkTTS Model"
        B1["SparkTTS.inference()"]
        B2["Audio Tokenizer"]
        B3["LLM (Qwen2.5)"]
        B4["Vocoder"]
    end

    subgraph "Output"
        C1["Generated WAV File<br>(16kHz)"]
    end

    A1 --> B1
    A2 --> B1
    A3 --> B1
    A4 --> B1
    
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> C1

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [cli/inference.py:64-108](), [cli/inference.py:94-106]()

## Usage Examples

### Basic Usage

To perform basic text-to-speech synthesis:

```bash
python -m cli.inference \
    --text "Text to synthesize." \
    --device 0 \
    --save_dir "path/to/save/audio" \
    --model_dir "pretrained_models/Spark-TTS-0.5B"
```

### Voice Cloning

To clone a voice from a reference audio sample:

```bash
python -m cli.inference \
    --text "This is synthesized with a cloned voice." \
    --device 0 \
    --save_dir "path/to/save/audio" \
    --model_dir "pretrained_models/Spark-TTS-0.5B" \
    --prompt_text "Transcript of the reference audio." \
    --prompt_speech_path "path/to/reference.wav"
```

### Voice Creation

To create a voice with specific characteristics:

```bash
python -m cli.inference \
    --text "This is synthesized with custom voice settings." \
    --device 0 \
    --save_dir "path/to/save/audio" \
    --model_dir "pretrained_models/Spark-TTS-0.5B" \
    --gender "female" \
    --pitch "high" \
    --speed "moderate"
```

Sources: [README.md:117-127](), [example/infer.sh:1-46]()

## Command Implementation Details

The CLI implementation consists of two main functions:

1. **`parse_args()`**: Handles command-line argument parsing using Python's `argparse` module.
2. **`run_tts()`**: Performs the actual TTS inference:
   - Sets up logging
   - Creates the output directory if it doesn't exist
   - Determines the appropriate device (CUDA, MPS, or CPU)
   - Initializes the SparkTTS model
   - Generates a unique filename based on timestamp
   - Performs inference and saves the output audio

```mermaid
sequenceDiagram
    participant User
    participant CLI as "cli.inference.py"
    participant SparkTTS as "cli.SparkTTS"
    participant FS as "File System"
    
    User->>CLI: Run with arguments
    CLI->>CLI: parse_args()
    CLI->>FS: Create save directory
    CLI->>CLI: Set up device (CUDA/MPS/CPU)
    CLI->>SparkTTS: Initialize model
    SparkTTS-->>CLI: Model ready
    CLI->>SparkTTS: inference(text, prompt_path, ...)
    SparkTTS-->>CLI: Return audio waveform
    CLI->>FS: Save WAV file
    CLI-->>User: Output file path

    Note over CLI,SparkTTS: All inference runs with torch.no_grad()
```

Sources: [cli/inference.py:64-108]()

## Device Selection Logic

The CLI includes logic to automatically select the appropriate device based on the platform and available hardware:

1. On macOS with Apple Silicon, uses MPS (Metal Performance Shaders)
2. On systems with CUDA support, uses the specified GPU
3. Falls back to CPU when no acceleration is available

This allows the CLI to work across different environments while utilizing available hardware acceleration.

Sources: [cli/inference.py:72-84]()

## Output Files

Generated audio files are saved in the specified `save_dir` (default: "example/results") with filenames based on the current timestamp in the format `YYYYMMDDHHMMSS.wav`. The audio is saved in WAV format at a 16kHz sample rate.

Sources: [cli/inference.py:89-91](), [cli/inference.py:105]()

## Example Shell Script

The repository includes an example shell script that demonstrates CLI usage with default parameters:

```bash
# Set default parameters
device=0
save_dir='example/results'
model_dir="pretrained_models/Spark-TTS-0.5B"
text="身临其境，换新体验。塑造开源语音合成新范式，让智能语音更自然。"
prompt_text="吃燕窝就选燕之屋，本节目由26年专注高品质燕窝的燕之屋冠名播出。豆奶牛奶换着喝，营养更均衡，本节目由豆本豆豆奶特约播出。"
prompt_speech_path="example/prompt_audio.wav"

# Run inference
python -m cli.inference \
    --text "${text}" \
    --device "${device}" \
    --save_dir "${save_dir}" \
    --model_dir "${model_dir}" \
    --prompt_text "${prompt_text}" \
    --prompt_speech_path "${prompt_speech_path}"
```

This script can be executed by running `bash example/infer.sh` from the repository root.

Sources: [example/infer.sh:26-46]()

## Relationship to Other System Components

The CLI directly interfaces with the SparkTTS model, which is part of the core system architecture:

```mermaid
graph TD
    subgraph "User Interfaces"
        WebUI["Web UI<br>webui.py"]
        CLI["CLI Interface<br>cli/inference.py"]
    end
    
    subgraph "Core Components"
        SparkTTS["SparkTTS<br>cli/SparkTTS.py"]
        AudioTok["Audio Tokenizer"]
        LLM["LLM (Qwen2.5)"]
        Vocoder["Vocoder (BiCodec)"]
    end
    
    CLI --> SparkTTS
    WebUI --> SparkTTS
    
    SparkTTS --> AudioTok
    SparkTTS --> LLM
    SparkTTS --> Vocoder
    
    AudioTok --> LLM
    LLM --> Vocoder
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [cli/inference.py:87](), [README.md:38-46]()

## Limitations and Best Practices

When using the Spark-TTS CLI, keep in mind the following:

1. **GPU Memory Requirements**: The model requires sufficient GPU memory. If you encounter out-of-memory errors, try using a GPU with more memory or switch to CPU inference.

2. **Prompt Audio Quality**: For voice cloning, the quality of the prompt audio significantly affects the results. Use clear, high-quality recordings with minimal background noise.

3. **Transcript Accuracy**: When using `--prompt_text`, ensure the transcript accurately matches the prompt audio for best results.

4. **Parameter Combinations**: Not all combinations of gender, pitch, and speed will produce natural-sounding results. Experiment to find the best settings for your use case.

5. **Hardware Acceleration**: For best performance, use a CUDA-capable GPU. The model will automatically fall back to CPU if no GPU is available, but inference will be significantly slower.

Sources: [cli/inference.py:72-84](), [README.md:117-127]()

---

# Page: Web UI

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [sparktts/utils/token_parser.py](sparktts/utils/token_parser.py)
- [src/figures/gradio_TTS.png](src/figures/gradio_TTS.png)
- [src/figures/gradio_control.png](src/figures/gradio_control.png)
- [src/figures/infer_control.png](src/figures/infer_control.png)
- [src/figures/infer_voice_cloning.png](src/figures/infer_voice_cloning.png)
- [webui.py](webui.py)

</details>



The Web UI provides a user-friendly graphical interface for interacting with Spark-TTS, allowing users to perform voice cloning and voice creation through a browser. This page explains how to use the Web UI, its features, and its implementation details. For information about using Spark-TTS through the command line interface, see [Command Line Interface](#4.1).

## Overview

The Spark-TTS Web UI is built with Gradio, a Python library for creating customizable web interfaces. It offers two primary functionalities:

1. **Voice Cloning**: Clone a voice by providing a reference audio sample
2. **Voice Creation**: Create a synthetic voice by adjusting parameters like gender, pitch, and speed

The Web UI serves as a frontend to the underlying Spark-TTS model, providing intuitive controls while abstracting away the technical complexities.

Sources: [webui.py:1-28](), [README.md:130-137]()

## Architecture

The Web UI is implemented as a Gradio application that interacts with the SparkTTS model. Below is a diagram showing the main components and their interactions:

```mermaid
graph TD
    subgraph "User Interface Components"
        WebUI["Web UI (webui.py)"]
        VoiceCloneTab["Voice Clone Tab"]
        VoiceCreateTab["Voice Creation Tab"]
    end
    
    subgraph "Core Functions"
        InitModel["initialize_model()"]
        RunTTS["run_tts()"]
        VoiceClone["voice_clone()"]
        VoiceCreate["voice_creation()"]
    end
    
    subgraph "SparkTTS Model"
        Model["SparkTTS (cli.SparkTTS)"]
        Inference["model.inference()"]
    end
    
    User[("User")] --> WebUI
    WebUI --> VoiceCloneTab
    WebUI --> VoiceCreateTab
    
    VoiceCloneTab --> VoiceClone
    VoiceCreateTab --> VoiceCreate
    
    VoiceClone --> RunTTS
    VoiceCreate --> RunTTS
    
    WebUI --> InitModel
    InitModel --> Model
    
    RunTTS --> Inference
    Inference --> AudioOutput["Generated Audio"]
    AudioOutput --> User
```

The Web UI initializes the SparkTTS model at startup and provides callback functions for handling user interactions. When a user requests voice synthesis, the appropriate callback function processes the inputs and invokes the model's inference method.

Sources: [webui.py:29-49](), [webui.py:94-221]()

## Running the Web UI

The Web UI can be launched using the following command:

```
python webui.py [options]
```

### Command-line Arguments

| Argument | Default Value | Description |
|----------|---------------|-------------|
| `--model_dir` | pretrained_models/Spark-TTS-0.5B | Path to the model directory |
| `--device` | 0 | ID of the GPU device to use |
| `--server_name` | 0.0.0.0 | Server host/IP for Gradio app |
| `--server_port` | 7860 | Server port for Gradio app |

Example:
```
python webui.py --device 1 --server_port 8000
```

Sources: [webui.py:224-253](), [README.md:131-132]()

## Features

### Voice Cloning

The Voice Cloning tab allows users to clone a voice by providing a reference audio sample. The workflow is illustrated below:

```mermaid
flowchart TD
    Start["Start Voice Cloning"] --> UploadOrRecord["Upload reference audio file
    OR Record using microphone"]
    UploadOrRecord --> EnterText["Enter text to synthesize"]
    EnterText --> EnterPromptText["Enter prompt text (optional)"]
    EnterPromptText --> Generate["Click 'Generate' button"]
    Generate --> Processing["Processing..."]
    Processing --> Audio["Listen to generated audio"]

    subgraph "Implementation Details"
        Generate -.- VoiceClone["voice_clone() function"]
        VoiceClone -.- RunTTS["run_tts() function"]
        RunTTS -.- ModelInference["model.inference()"]
    end
```

#### UI Components:
- **Reference Audio Input**: Users can either upload a pre-recorded audio file or record a new one using their microphone
- **Text Input**: The text that will be synthesized in the style of the reference voice
- **Prompt Text Input (Optional)**: Transcript of the reference audio, which can improve cloning quality, especially for cross-lingual synthesis
- **Generate Button**: Triggers the voice cloning process
- **Audio Output**: Plays the generated audio and allows downloading

Sources: [webui.py:99-116](), [webui.py:142-184](), [README.md:134-135]()

### Voice Creation

The Voice Creation tab allows users to create a synthetic voice by adjusting various parameters. The workflow is illustrated below:

```mermaid
flowchart TD
    Start["Start Voice Creation"] --> SelectGender["Select gender (male/female)"]
    SelectGender --> AdjustPitch["Adjust pitch (1-5)"]
    AdjustPitch --> AdjustSpeed["Adjust speed (1-5)"]
    AdjustSpeed --> EnterText["Enter text to synthesize"]
    EnterText --> Create["Click 'Create Voice' button"]
    Create --> Processing["Processing..."]
    Processing --> Audio["Listen to generated audio"]

    subgraph "Implementation Details"
        Create -.- VoiceCreate["voice_creation() function"]
        VoiceCreate -.- MapParams["Map parameters using LEVELS_MAP_UI"]
        MapParams -.- RunTTS["run_tts() function"]
        RunTTS -.- ModelInference["model.inference()"]
    end
```

#### UI Components:
- **Gender Selection**: Radio buttons to select male or female voice
- **Pitch Slider**: Controls the pitch level of the voice (1-5, mapped to 'very_low' to 'very_high')
- **Speed Slider**: Controls the speech rate (1-5, mapped to 'very_low' to 'very_high')
- **Text Input**: The text to be synthesized
- **Create Voice Button**: Triggers the voice generation process
- **Audio Output**: Plays the generated audio and allows downloading

Sources: [webui.py:119-135](), [webui.py:186-219](), [sparktts/utils/token_parser.py:22-28]()

## Key Functions

### initialize_model()

Loads the Spark-TTS model from the specified directory and initializes it on the appropriate device (GPU or CPU).

```python
def initialize_model(model_dir="pretrained_models/Spark-TTS-0.5B", device=0):
    # Code that handles device selection and model loading
    model = SparkTTS(model_dir, device)
    return model
```

The function detects the available hardware and selects the appropriate device:
- On macOS with Apple Silicon, it uses Metal Performance Shaders (MPS)
- On systems with CUDA, it uses the specified GPU
- Otherwise, it falls back to CPU

Sources: [webui.py:29-48]()

### run_tts()

Performs the actual text-to-speech inference by calling the model's inference method with the provided parameters.

```python
def run_tts(
    text,
    model,
    prompt_text=None,
    prompt_speech=None,
    gender=None,
    pitch=None,
    speed=None,
    save_dir="example/results",
):
    # Code that performs inference and saves the generated audio
```

This function:
1. Creates a unique filename based on the current timestamp
2. Invokes the model's inference method with the provided parameters
3. Saves the generated audio as a WAV file
4. Returns the path to the saved audio file

Sources: [webui.py:51-91]()

### build_ui()

Constructs the Gradio interface with tabs for Voice Cloning and Voice Creation.

```python
def build_ui(model_dir, device=0):
    # Code that constructs the Gradio interface
    with gr.Blocks() as demo:
        # UI construction code
    return demo
```

The function organizes the UI into tabs using `gr.Tabs()` and creates the necessary input and output components for each feature.

Sources: [webui.py:94-221]()

## Parameter Mapping

Voice characteristics in the Voice Creation tab are mapped from slider values (1-5) to internal parameter levels using the `LEVELS_MAP_UI` dictionary:

```python
LEVELS_MAP_UI = {
    1: 'very_low',
    2: 'low',
    3: 'moderate',
    4: 'high',
    5: 'very_high'
}
```

These text values are then used by the model to adjust the voice characteristics accordingly.

Sources: [sparktts/utils/token_parser.py:22-28](), [webui.py:126-127](), [webui.py:132-133]()

## Implementation Details

The Web UI provides a thin wrapper around the core SparkTTS functionality, focusing on providing an intuitive user interface. The main components are:

1. **Model Initialization**: Loading the SparkTTS model at startup
2. **UI Construction**: Building the Gradio interface with appropriate components
3. **Callback Functions**: Processing user inputs and calling the model's inference method
4. **Audio Handling**: Saving and playing the generated audio

The UI is designed to be simple and user-friendly, with separate tabs for different features and intuitive controls for adjusting voice parameters.

Sources: [webui.py:1-265]()

## Screenshots

The README includes screenshots of the Voice Cloning and Voice Creation tabs:

| Voice Cloning | Voice Creation |
|---------------|----------------|
| ![Voice Cloning](src/figures/gradio_TTS.png) | ![Voice Creation](src/figures/gradio_control.png) |

Sources: [README.md:134-136](), [src/figures/gradio_TTS.png](), [src/figures/gradio_control.png]()

---

# Page: Core Features

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/SparkTTS.py](cli/SparkTTS.py)

</details>



This document provides an overview of the primary capabilities of Spark-TTS. It covers the core functionalities that make Spark-TTS a powerful text-to-speech system. For detailed implementation guides on specific features, see [Voice Cloning](#5.1), [Voice Creation](#5.2), and [Multilingual Support](#5.3).

## 1. Overview of Core Features

Spark-TTS is built on a unified architecture that provides several key capabilities:

```mermaid
flowchart TD
    subgraph "Core Features"
        VCloning["Zero-shot Voice Cloning"]
        VCreation["Voice Creation"]
        ML["Multilingual Support"]
        Efficiency["Simplicity & Efficiency"]
    end
    
    subgraph "Implementation"
        LLM["LLM (Qwen2.5)"]
        BiCodec["BiCodec Tokenizer/Vocoder"]
    end
    
    VCloning --> LLM
    VCreation --> LLM
    ML --> LLM
    Efficiency --> LLM
    Efficiency --> BiCodec

    subgraph "Interface Methods"
        CLI["Command Line Interface"]
        WebUI["Web UI"]
        API["Triton API"]
    end
    
    CLI --> VCloning & VCreation & ML
    WebUI --> VCloning & VCreation & ML
    API --> VCloning & VCreation & ML
```

Sources: [README.md:40-46](), [cli/SparkTTS.py:27-31]()

## 2. Simplicity and Efficiency

Spark-TTS is designed with a streamlined architecture focused on efficiency while maintaining high-quality output.

### 2.1 Single-Stream Architecture

The system uses a single-stream architecture, eliminating the need for separate models to generate acoustic features:

```mermaid
flowchart LR
    subgraph "Traditional TTS Systems"
        Text1["Text"] --> AcousticModel["Acoustic Model"]
        AcousticModel --> Features["Acoustic Features"]
        Features --> Vocoder1["Vocoder"]
        Vocoder1 --> Audio1["Audio"]
    end
    
    subgraph "Spark-TTS Approach"
        Text2["Text"] --> LLM["LLM (Qwen2.5)"]
        ReferenceAudio["Reference Audio"] --> |"Optional"| LLM
        LLM --> |"Speech Tokens"| BiCodec["BiCodec"]
        BiCodec --> Audio2["Audio"]
    end
    
    style LLM stroke-width:2px
    style BiCodec stroke-width:2px
```

### 2.2 LLM-Based Approach

Spark-TTS is built entirely on the Qwen2.5 model, which directly generates speech tokens that can be converted to audio:

- Directly reconstructs audio from the codes predicted by the LLM
- Eliminates additional generation models like flow matching
- Streamlines the process, improving efficiency and reducing complexity

Sources: [README.md:42-43]()

## 3. Voice Cloning

Spark-TTS supports zero-shot voice cloning, allowing it to replicate a speaker's voice with just a short audio sample and without specific training.

### 3.1 Implementation Flow

The voice cloning process uses reference audio to generate speech in the same voice:

```mermaid
sequenceDiagram
    participant User
    participant System as "SparkTTS"
    participant ATK as "BiCodecTokenizer"
    participant LLM as "LLM (Qwen2.5)"
    participant VC as "Vocoder"
    
    User->>System: Target Text, Prompt Audio, Prompt Text
    System->>ATK: Tokenize Prompt Audio
    ATK-->>System: Global Tokens, Semantic Tokens
    
    System->>System: Format Input Prompt
    Note over System: Combines task token, target text, prompt text, global tokens, semantic tokens
    
    System->>LLM: Generate with formatted prompt
    LLM-->>System: Generated semantic tokens
    
    System->>VC: Global tokens + Generated semantic tokens
    VC-->>System: Generated audio waveform
    
    System-->>User: Final audio output
```

The voice cloning feature is implemented in the `SparkTTS.process_prompt()` and `inference()` methods, which handle tokenization of the prompt audio and generation of the output speech.

Sources: [cli/SparkTTS.py:53-108](), [cli/SparkTTS.py:157-236]()

## 4. Voice Creation

The voice creation feature allows users to create customized voices by adjusting parameters like gender, pitch, and speaking rate.

### 4.1 Controllable Parameters

Spark-TTS offers several parameters that can be adjusted to create different voice characteristics:

| Parameter | Options | Description |
|-----------|---------|-------------|
| Gender | `female`, `male` | Controls the gender characteristic of the voice |
| Pitch | `very_low`, `low`, `moderate`, `high`, `very_high` | Controls the pitch level of the voice |
| Speed | `very_low`, `low`, `moderate`, `high`, `very_high` | Controls the speaking rate of the voice |

### 4.2 Implementation Flow

The voice creation process allows users to specify parameters to generate a customized voice:

```mermaid
flowchart TD
    Text["Target Text"] --> Proc["process_prompt_control()"]
    
    subgraph "Voice Parameters"
        Gender["Gender: female/male"]
        Pitch["Pitch: very_low to very_high"]
        Speed["Speed: very_low to very_high"]
    end
    
    Gender --> Proc
    Pitch --> Proc
    Speed --> Proc
    
    Proc --> |"Formatted Prompt"| Model["LLM Inference"]
    Model --> |"Generated Tokens"| Parser["Token Parser"]
    Parser --> |"Global & Semantic Tokens"| Vocoder["BiCodec Vocoder"]
    Vocoder --> Output["Generated Audio"]
    
    style Proc stroke-width:2px
    style Model stroke-width:2px
    style Vocoder stroke-width:2px
```

The voice creation feature is implemented in the `SparkTTS.process_prompt_control()` and `inference()` methods, which format the input with the specified parameters and handle the generation process.

Sources: [cli/SparkTTS.py:110-155](), [cli/SparkTTS.py:157-236](), [README.md:46]()

## 5. Multilingual Support

Spark-TTS has strong multilingual capabilities, focusing on Chinese and English support, with the ability to handle code-switching between languages.

### 5.1 Language Support

- **Bilingual support**: Both Chinese and English languages are fully supported
- **Cross-lingual voice cloning**: Clone voices across different languages (e.g., Chinese speaker's voice applied to English text)
- **Code-switching**: Handle texts that contain a mix of Chinese and English

### 5.2 Implementation Details

The multilingual capability is integrated into the model architecture, allowing it to process both languages seamlessly without requiring separate models or components.

```mermaid
flowchart LR
    subgraph "Input"
        ChineseText["Chinese Text"]
        EnglishText["English Text"]
        MixedText["Code-switched Text"]
    end
    
    subgraph "Processing"
        Tokenizer["Text Tokenizer"]
        LLM["LLM Model"]
    end
    
    ChineseText --> Tokenizer
    EnglishText --> Tokenizer
    MixedText --> Tokenizer
    
    Tokenizer --> LLM
    LLM --> |"Unified Processing"| Output["Speech Output"]
```

Sources: [README.md:44-45]()

## 6. Interface Integration

The core features of Spark-TTS are accessible through multiple interfaces:

```mermaid
flowchart TD
    subgraph "Core Features"
        VC["Voice Cloning"]
        VCR["Voice Creation"]
        ML["Multilingual Support"]
    end
    
    subgraph "User Interfaces"
        CLI["CLI Interface<br>cli/inference.py"]
        WebUI["Web UI<br>webui.py"]
        Triton["Triton Inference Server<br>HTTP/gRPC API"]
    end
    
    CLI --> VC & VCR & ML
    WebUI --> VC & VCR & ML
    Triton --> VC & VCR & ML
```

Each interface provides access to all core features, with the Web UI offering a graphical interface for voice cloning and creation, and the CLI providing a programmatic interface for automated use.

Sources: [README.md:129-137]()

## 7. Code Components for Core Features

The following diagram shows how the core features are implemented in the codebase:

```mermaid
classDiagram
    class SparkTTS {
        +__init__(model_dir, device)
        +process_prompt(text, prompt_speech_path, prompt_text)
        +process_prompt_control(gender, pitch, speed, text)
        +inference(text, prompt_speech_path, prompt_text, gender, pitch, speed, temperature, top_k, top_p)
    }
    
    class BiCodecTokenizer {
        +tokenize(audio_path)
        +detokenize(global_tokens, semantic_tokens)
    }
    
    class AutoModelForCausalLM {
        +generate(input_ids, max_new_tokens, do_sample, top_k, top_p, temperature)
    }
    
    SparkTTS --> BiCodecTokenizer : uses
    SparkTTS --> AutoModelForCausalLM : uses
    
    note for SparkTTS "Main class for accessing all core features"
    note for BiCodecTokenizer "Handles conversion between audio and tokens"
    note for AutoModelForCausalLM "Qwen2.5 LLM for token generation"
```

Sources: [cli/SparkTTS.py:27-236]()

The core features of Spark-TTS are implemented in the `SparkTTS` class, which uses:

- `process_prompt()` for voice cloning
- `process_prompt_control()` for voice creation
- `inference()` for generating speech with either approach
- `BiCodecTokenizer` for handling audio tokenization and detokenization

This unified implementation allows all core features to be accessed through a single interface, making the system easy to use and integrate with other applications.

---

# Page: Voice Cloning

# Voice Cloning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [cli/SparkTTS.py](cli/SparkTTS.py)
- [example/infer.sh](example/infer.sh)
- [sparktts/utils/token_parser.py](sparktts/utils/token_parser.py)
- [webui.py](webui.py)

</details>



## Purpose and Scope

This document describes the voice cloning functionality in Spark-TTS, covering its architecture, implementation details, and usage methods. Voice cloning allows the system to replicate a speaker's voice characteristics from a short audio sample (prompt) without requiring speaker-specific training. Spark-TTS implements zero-shot voice cloning, enabling cross-lingual and code-switching synthesis.

For information about creating virtual voices through parameter adjustment rather than audio samples, see [Voice Creation](#5.2).

## Overview of Voice Cloning in Spark-TTS

Voice cloning in Spark-TTS leverages large language models (LLM) to analyze and reproduce vocal characteristics from a reference audio sample. The system extracts both global voice characteristics (timbre, speaker identity) and semantic tokens (phonetic content) from the prompt audio, then uses these to guide the generation of new speech that maintains the original speaker's voice qualities while speaking different text content.

```mermaid
flowchart TD
    subgraph "Voice Cloning Process"
        PA["Prompt Audio\n(Reference Sample)"] --> AT["Audio Tokenizer"]
        PT["Prompt Text\n(Optional)"] --> TI["Text Input"]
        TG["Target Text\n(Content to Synthesize)"] --> TI
        
        AT --> |"Extract Global Tokens\n(Speaker Identity)"| LLM
        AT --> |"Extract Semantic Tokens\n(Phonetic Content)"| LLM
        TI --> LLM["Large Language Model\n(Qwen2.5)"]
        
        LLM --> |"Generated Semantic Tokens"| VC["Vocoder"]
        AT --> |"Global Tokens"| VC
        
        VC --> AS["Audio Signal\n(Cloned Voice)"]
    end
    
    style LLM stroke-width:2px
    style AT stroke-width:2px
    style VC stroke-width:2px
```

Sources: [README.md:38-44](), [README.md:50-52](), [cli/SparkTTS.py:53-108]()

## Technical Implementation

### Voice Cloning Components

The voice cloning functionality in Spark-TTS is implemented through several key components that work together to analyze a prompt audio and generate new speech with similar voice characteristics.

```mermaid
classDiagram
    class SparkTTS {
        +init(model_dir, device)
        +process_prompt(text, prompt_speech_path, prompt_text)
        +inference(text, prompt_speech_path, prompt_text, ...)
    }
    
    class BiCodecTokenizer {
        +tokenize(audio_path)
        +detokenize(global_token_ids, semantic_token_ids)
    }
    
    class LLM {
        +generate(inputs, ...)
    }
    
    SparkTTS --> BiCodecTokenizer: uses
    SparkTTS --> LLM: uses
```

Sources: [cli/SparkTTS.py:27-48](), [cli/SparkTTS.py:158-236]()

### Voice Cloning Process Flow

The voice cloning process follows these steps:

1. **Tokenization of Prompt Audio**: The system extracts both global tokens (representing speaker identity) and semantic tokens (representing phonetic content) from the provided prompt audio.

2. **Input Preparation**: The system combines the target text, optional prompt text, and tokens extracted from the prompt audio into a structured input for the language model.

3. **Token Generation**: The language model generates new semantic tokens that represent the target text while maintaining the voice characteristics from the global tokens.

4. **Speech Synthesis**: The vocoder converts the generated semantic tokens and global tokens back into an audio waveform, preserving the voice characteristics of the prompt audio.

```mermaid
sequenceDiagram
    actor User
    participant SparkTTS as "SparkTTS Class"
    participant AudioTok as "BiCodecTokenizer"
    participant LLM as "Language Model"
    participant Vocoder as "Vocoder"
    
    User->>SparkTTS: inference(text, prompt_speech_path, prompt_text)
    SparkTTS->>SparkTTS: process_prompt(text, prompt_speech_path, prompt_text)
    SparkTTS->>AudioTok: tokenize(prompt_speech_path)
    AudioTok-->>SparkTTS: global_token_ids, semantic_token_ids
    
    SparkTTS->>SparkTTS: Format input prompt with tokens
    SparkTTS->>LLM: generate(prompt)
    LLM-->>SparkTTS: generated_ids
    
    SparkTTS->>SparkTTS: Extract semantic tokens from output
    SparkTTS->>AudioTok: detokenize(global_token_ids, semantic_token_ids)
    AudioTok-->>SparkTTS: waveform
    SparkTTS-->>User: Audio output
```

Sources: [cli/SparkTTS.py:53-108](), [cli/SparkTTS.py:158-236]()

### Key Implementation Details

#### Audio Tokenization

The audio tokenization process is handled by the `BiCodecTokenizer` class, which processes the prompt audio and extracts:

- **Global Tokens**: Represent speaker identity, vocal characteristics, and overall timbre
- **Semantic Tokens**: Represent the phonetic content of the speech

```
global_token_ids, semantic_token_ids = self.audio_tokenizer.tokenize(prompt_speech_path)
```

Sources: [cli/SparkTTS.py:71-76]()

#### Input Format Construction

The system constructs a specially formatted input that includes special tokens to guide the LLM:

```
[task_token] + [content_start] + [prompt_text] + [target_text] + [content_end] + 
[global_token_start] + [global_tokens] + [global_token_end] + 
[semantic_token_start] + [semantic_tokens]
```

When prompt text is not provided, a simplified format is used:

```
[task_token] + [content_start] + [target_text] + [content_end] + 
[global_token_start] + [global_tokens] + [global_token_end]
```

Sources: [cli/SparkTTS.py:83-107]()

#### Token Generation

The LLM generates new semantic tokens based on the provided input:

```python
generated_ids = self.model.generate(
    **model_inputs,
    max_new_tokens=3000,
    do_sample=True,
    top_k=top_k,
    top_p=top_p,
    temperature=temperature,
)
```

Sources: [cli/SparkTTS.py:197-204]()

#### Speech Synthesis

The system reconstructs the audio waveform using the generated semantic tokens and the global tokens from the prompt audio:

```python
wav = self.audio_tokenizer.detokenize(
    global_token_ids.to(self.device).squeeze(0),
    pred_semantic_ids.to(self.device),
)
```

Sources: [cli/SparkTTS.py:231-234]()

## Usage Methods

### Command Line Interface

Voice cloning can be performed via the command-line interface:

```bash
python -m cli.inference \
    --text "Text to synthesize." \
    --device 0 \
    --save_dir "path/to/save/audio" \
    --model_dir pretrained_models/Spark-TTS-0.5B \
    --prompt_text "Transcript of the prompt audio (optional)" \
    --prompt_speech_path "path/to/prompt_audio.wav"
```

Key parameters:
- `--text`: The text to be synthesized with the cloned voice
- `--prompt_speech_path`: Path to the reference audio file
- `--prompt_text`: Optional transcript of the prompt audio (improves cloning quality)

Sources: [example/infer.sh:39-45](), [README.md:118-127]()

### Web UI Interface

The Web UI provides a user-friendly interface for voice cloning:

1. Upload or record a reference audio sample
2. Optionally enter the transcript of the reference audio
3. Enter the text to be synthesized
4. Click "Generate" to produce speech with the cloned voice

```mermaid
graph TD
    subgraph "Web UI Voice Cloning"
        A["Upload/Record Reference Audio"] --> C
        B["Enter Reference Audio Transcript\n(Optional)"] --> C
        D["Enter Text to Synthesize"] --> C
        C["Generate Button"] --> E["Audio Output"]
    end
```

Sources: [webui.py:100-116](), [webui.py:142-185]()

## Capabilities and Use Cases

### Zero-Shot Voice Cloning

Spark-TTS implements zero-shot voice cloning, which means it can replicate a speaker's voice from a single reference sample without requiring specific training data for that speaker.

### Cross-Lingual and Code-Switching

The system supports cloning voices across different languages (cross-lingual) and for mixed-language content (code-switching). This means:

1. A reference audio in one language can be used to generate speech in another language
2. A single voice can seamlessly switch between languages within the same utterance

Sources: [README.md:44]()

### Multilingual Support

Voice cloning works with both Chinese and English content, allowing for extensive flexibility in applications.

Sources: [README.md:44]()

## Performance Considerations

### Reference Audio Quality

For optimal voice cloning results:
- Use high-quality audio samples (sampling rate ≥ 16kHz)
- Choose reference audio with clear speech and minimal background noise
- Select reference samples of at least a few seconds in length

### Prompt Text Impact

Providing the transcript of the reference audio (prompt text) can improve cloning quality, especially when:
- Cloning voices in the same language as the target text
- Working with unusual pronunciations or accents
- The reference audio contains complex speech patterns

Sources: [webui.py:164-167]()

## Ethical Considerations

Voice cloning technology has powerful applications but also potential for misuse. Spark-TTS is intended for:
- Legitimate academic research
- Educational purposes
- Assistive technologies
- Personalized speech synthesis

The technology should not be used for:
- Unauthorized voice impersonation
- Creation of misleading content
- Fraud or scams
- Any illegal activities

Sources: [README.md:332-341]()

---

# Page: Voice Creation

# Voice Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [cli/SparkTTS.py](cli/SparkTTS.py)
- [example/infer.sh](example/infer.sh)
- [sparktts/utils/token_parser.py](sparktts/utils/token_parser.py)
- [webui.py](webui.py)

</details>



This document explains how to use the Voice Creation feature in Spark-TTS to generate synthesized speech with controllable voice characteristics. Unlike Voice Cloning (covered in [Voice Cloning](#5.1)), which requires reference audio to mimic a specific speaker, Voice Creation allows you to create customized voices by adjusting specific parameters like gender, pitch, and speed.

## Overview

Voice Creation is one of the key features of Spark-TTS that enables users to generate synthesized speech with specific voice characteristics without needing reference audio. This is achieved by directly controlling voice parameters through the model's internal representation of voice attributes.

```mermaid
flowchart TD
    subgraph "User Input"
        Text["Input Text"]
        VoiceParams["Voice Parameters"]
    end
    
    subgraph "Voice Parameters"
        Gender["Gender\n(male/female)"]
        Pitch["Pitch Level\n(very_low to very_high)"]
        Speed["Speed Level\n(very_low to very_high)"]
    end
    
    subgraph "System Processing"
        TokenMapping["Parameter to Token Mapping"]
        PromptConstruction["Prompt Construction"]
        ModelGeneration["LLM Generation\n(Qwen2.5)"]
        Vocoder["Vocoder (BiCodec)"]
    end
    
    subgraph "Output"
        Audio["Generated Audio"]
    end
    
    Text --> PromptConstruction
    VoiceParams --> TokenMapping
    Gender --> TokenMapping
    Pitch --> TokenMapping
    Speed --> TokenMapping
    
    TokenMapping --> PromptConstruction
    PromptConstruction --> ModelGeneration
    ModelGeneration --> Vocoder
    Vocoder --> Audio
```

Sources: [README.md:43-45](), [cli/SparkTTS.py:110-155](), [webui.py:118-135]()

## Voice Parameters

Spark-TTS supports the following voice parameters for customization:

### Gender
Controls the perceived gender of the generated voice.

| Value | Description | Internal Mapping |
|-------|-------------|------------------|
| male | Male voice characteristics | 1 |
| female | Female voice characteristics | 0 |

### Pitch
Controls the fundamental frequency of the voice. Higher values result in higher-pitched voices.

| UI Value | Internal Value | Description |
|----------|----------------|-------------|
| 1 | very_low | Very low pitch |
| 2 | low | Low pitch |
| 3 | moderate | Normal/moderate pitch |
| 4 | high | High pitch |
| 5 | very_high | Very high pitch |

### Speed
Controls the speaking rate of the generated voice.

| UI Value | Internal Value | Description |
|----------|----------------|-------------|
| 1 | very_low | Very slow speaking rate |
| 2 | low | Slow speaking rate |
| 3 | moderate | Normal speaking rate |
| 4 | high | Fast speaking rate |
| 5 | very_high | Very fast speaking rate |

Sources: [sparktts/utils/token_parser.py:14-33](), [webui.py:187-210]()

## Using Voice Creation

### Web UI

The most user-friendly way to access Voice Creation is through the Web UI, which provides intuitive sliders and controls:

1. Start the Web UI with `python webui.py --device 0`
2. Navigate to the "Voice Creation" tab
3. Adjust the parameters:
   - Select gender (male/female)
   - Set pitch level (1-5)
   - Set speed level (1-5)
4. Enter the text you want to synthesize
5. Click "Create Voice" to generate the audio

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web UI (Gradio)"
    participant SparkTTS as "SparkTTS Model"
    participant TokenParser as "Token Parser"
    participant Vocoder as "BiCodec Vocoder"
    
    User->>WebUI: Enter text
    User->>WebUI: Set gender
    User->>WebUI: Adjust pitch (1-5)
    User->>WebUI: Adjust speed (1-5)
    User->>WebUI: Click "Create Voice"
    
    WebUI->>SparkTTS: Call inference() with parameters
    SparkTTS->>TokenParser: Map parameters to tokens
    TokenParser-->>SparkTTS: Return special tokens
    SparkTTS->>SparkTTS: Construct prompt with tokens
    SparkTTS->>SparkTTS: Generate token sequence
    SparkTTS->>Vocoder: Convert tokens to audio
    Vocoder-->>SparkTTS: Return audio waveform
    SparkTTS-->>WebUI: Return audio
    WebUI-->>User: Play generated audio
```

Sources: [webui.py:118-135](), [webui.py:187-219]()

### Command Line Interface

You can also use Voice Creation through the CLI for scripting or batch processing:

```bash
python -m cli.inference \
    --text "Text to synthesize." \
    --device 0 \
    --save_dir "path/to/save/audio" \
    --model_dir pretrained_models/Spark-TTS-0.5B \
    --gender male \
    --pitch moderate \
    --speed high
```

Available parameter values match those in the tables above.

Sources: [cli/SparkTTS.py:110-155](), [cli/SparkTTS.py:157-236]()

## Technical Implementation

### Parameter Tokenization Process

When using Voice Creation, the system transforms control parameters into special tokens that guide the LLM in generating the appropriate voice characteristics:

```mermaid
flowchart TD
    subgraph "Parameter Processing"
        GenderInput["Gender Input\n(male/female)"]
        PitchInput["Pitch Input\n(UI value 1-5)"]
        SpeedInput["Speed Input\n(UI value 1-5)"]
        
        GenderMap["GENDER_MAP\n(sparktts/utils/token_parser.py)"]
        LevelsMapUI["LEVELS_MAP_UI\n(sparktts/utils/token_parser.py)"]
        LevelsMap["LEVELS_MAP\n(sparktts/utils/token_parser.py)"]
        
        GenderToken["Gender Token\n<|gender_{gender_id}|>"]
        PitchToken["Pitch Token\n<|pitch_label_{pitch_level_id}|>"]
        SpeedToken["Speed Token\n<|speed_label_{speed_level_id}|>"]
    end
    
    subgraph "Prompt Construction"
        TaskToken["Task Token\n<|task_controllable_tts|>"]
        ContentWrapper["Content Wrapper\n<|start_content|>text<|end_content|>"]
        StyleWrapper["Style Wrapper\n<|start_style_label|>tokens<|end_style_label|>"]
        FinalPrompt["Final Control Prompt"]
    end
    
    GenderInput --> GenderMap
    GenderMap --> GenderToken
    
    PitchInput --> LevelsMapUI
    LevelsMapUI --> |"very_low, low, etc."| LevelsMap
    LevelsMap --> PitchToken
    
    SpeedInput --> LevelsMapUI
    LevelsMapUI --> |"very_low, low, etc."| LevelsMap
    LevelsMap --> SpeedToken
    
    GenderToken --> StyleWrapper
    PitchToken --> StyleWrapper
    SpeedToken --> StyleWrapper
    
    TaskToken --> FinalPrompt
    ContentWrapper --> FinalPrompt
    StyleWrapper --> FinalPrompt
```

Sources: [cli/SparkTTS.py:110-155](), [sparktts/utils/token_parser.py:14-33]()

### Token Generation Process

The system uses the constructed prompt to guide the LLM in generating the appropriate speech tokens:

```mermaid
flowchart LR
    subgraph "Input"
        ControlPrompt["Control Prompt with Voice Parameters"]
    end
    
    subgraph "SparkTTS Model"
        Tokenizer["Tokenizer\n(AutoTokenizer)"]
        LLM["LLM\n(Qwen2.5)"]
        TokenExtractor["Token Extractor\n(re.findall)"]
        BiCodec["BiCodec Tokenizer/Vocoder"]
    end
    
    subgraph "Output"
        AudioWaveform["Generated Audio Waveform"]
    end
    
    ControlPrompt --> Tokenizer
    Tokenizer --> |"Input Tokens"| LLM
    LLM --> |"Generated Tokens"| TokenExtractor
    TokenExtractor --> |"Semantic/Global Tokens"| BiCodec
    BiCodec --> AudioWaveform
```

Sources: [cli/SparkTTS.py:157-236]()

## Example Parameter Combinations

Here are some example voice configurations you might want to try:

| Voice Type | Gender | Pitch | Speed | Use Case |
|------------|--------|-------|-------|----------|
| Child-like | female | high | moderate | Children's content |
| Elderly | male | low | low | Narration, historical content |
| News Anchor | male | moderate | moderate | Information delivery |
| Professional | female | moderate | high | Business presentations |
| Dynamic Presenter | male | high | high | Enthusiastic delivery |

## Limitations

- The Voice Creation feature currently supports only basic parameters (gender, pitch, speed). Other voice characteristics like age, emotion, and speech style are not yet available in the public interface.
- Voice characteristic control is generalized and may not be as specific as using Voice Cloning with appropriate reference audio.
- Best results are achieved with proper punctuation and natural-sounding text.

Sources: [README.md:43-45](), [sparktts/utils/token_parser.py:35-63]()

---

# Page: Multilingual Support

# Multilingual Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/SparkTTS.py](cli/SparkTTS.py)

</details>



This document details the multilingual capabilities of Spark-TTS, focusing on its support for Chinese and English languages, cross-lingual voice cloning, and code-switching functionality. For information about voice cloning in general, see [Voice Cloning](#5.1). For voice creation with specific parameters, see [Voice Creation](#5.2).

## Overview

Spark-TTS provides bilingual support for Chinese and English languages without requiring separate models for each language. The system can synthesize speech in either language and can handle mixed-language text (code-switching) within a single utterance.

Sources: [README.md:43-45]()

## Supported Languages

Spark-TTS currently supports two languages:

| Language | Support Level | Notes |
|----------|---------------|-------|
| Chinese  | Full | Both Mandarin Chinese text and pronunciation |
| English  | Full | American English accent by default |

The bilingual capability is directly integrated into the base LLM model (Qwen2.5), enabling seamless processing of both languages without explicit language specification from the user.

Sources: [README.md:44-45]()

## Cross-Lingual Voice Cloning

One of the key features of Spark-TTS is zero-shot cross-lingual voice cloning, which allows the system to:

1. Take a voice sample in one language (e.g., Chinese)
2. Clone that voice to speak in another language (e.g., English)

This capability enables applications such as dubbing, translation, and accessibility tools where maintaining voice identity across languages is important.

### Cross-Lingual Cloning Process

```mermaid
flowchart LR
    subgraph "Input"
        PT["Source Language Prompt Audio"]
        TT["Target Language Text"]
    end
    
    subgraph "Processing"
        AT["Audio Tokenizer"]
        GT["Global Token Extraction"]
        LLM["Qwen2.5 LLM"]
    end
    
    subgraph "Output"
        TA["Target Language Audio with<br>Source Voice Characteristics"]
    end
    
    PT --> AT
    AT --> GT
    GT --> LLM
    TT --> LLM
    LLM --> TA
    
    style AT stroke-width:2px
    style GT stroke-width:2px
    style LLM stroke-width:2px
```

In this process, the global tokens extracted from the source language prompt audio contain speaker identity information, which is language-independent. The LLM then uses these tokens to generate speech in the target language while preserving the voice characteristics.

Sources: [README.md:44-45](), [cli/SparkTTS.py:71-77]()

## Code-Switching Support

Code-switching refers to mixing multiple languages within the same utterance. Spark-TTS can handle text that contains both Chinese and English, producing natural-sounding speech that transitions smoothly between languages.

### Code-Switching Text Processing

```mermaid
flowchart TD
    subgraph "Mixed Language Input"
        TI["Text with Chinese and English<br>e.g., '今天我要去shopping'"]
    end
    
    subgraph "Spark-TTS Processing"
        PA["process_prompt"]
        LLM["LLM (Qwen2.5)"]
        ST["Semantic Token Generation"]
    end
    
    subgraph "Output"
        NA["Natural-sounding speech<br>with smooth language transitions"]
    end
    
    TI --> PA
    PA --> LLM
    LLM --> ST
    ST --> NA
    
    style PA stroke-width:2px
    style LLM stroke-width:2px
    style ST stroke-width:2px
```

The system processes mixed-language text without requiring language tags or separators. The LLM model inherently understands both languages and can generate appropriate pronunciation for each segment.

Sources: [README.md:44](), [cli/SparkTTS.py:53-108]()

## Implementation Details

Spark-TTS achieves multilingual support through:

1. **Unified Model Architecture**: Using a single LLM (Qwen2.5) trained on both Chinese and English data
2. **Language-Independent Voice Encoding**: Global tokens capture voice characteristics independent of language
3. **Shared Audio Tokenizer**: BiCodecTokenizer processes audio from both languages using the same tokenization system

### Multilingual System Architecture

```mermaid
graph TD
    subgraph "Input Processing"
        CT["Chinese Text"]
        ET["English Text"]
        MT["Mixed Text"]
        PA["Prompt Audio<br>(Any Language)"]
    end
    
    subgraph "SparkTTS Components"
        AT["BiCodecTokenizer<br>audio_tokenizer"]
        TO["AutoTokenizer<br>tokenizer"]
        ML["AutoModelForCausalLM<br>model"]
    end
    
    subgraph "Output Generation"
        SA["Speech Audio"]
    end
    
    CT --> TO
    ET --> TO
    MT --> TO
    PA --> AT
    
    AT --> |"global_tokens<br>semantic_tokens"| ML
    TO --> |"tokenized_text"| ML
    
    ML --> |"generated_tokens"| AT
    AT --> SA
    
    style AT stroke-width:2px
    style TO stroke-width:2px
    style ML stroke-width:2px
```

The language processing happens internally within the LLM component, with no explicit language selection or switching mechanism needed in the API.

Sources: [cli/SparkTTS.py:27-52](), [cli/SparkTTS.py:157-236]()

## Using Multilingual Features

### Basic Chinese or English Synthesis

To generate speech in either Chinese or English, simply provide text in the desired language to the `inference` method:

```python
# Chinese synthesis
chinese_audio = spark_tts.inference(
    text="你好，这是一个测试。",
    prompt_speech_path="path/to/prompt_audio.wav",
    prompt_text="示例提示文本"
)

# English synthesis
english_audio = spark_tts.inference(
    text="Hello, this is a test.",
    prompt_speech_path="path/to/prompt_audio.wav",
    prompt_text="Example prompt text"
)
```

### Cross-Lingual Voice Cloning

To clone a voice across languages, provide a prompt audio in one language and target text in another:

```python
# Clone Chinese voice to speak English
english_with_chinese_voice = spark_tts.inference(
    text="Hello, this is a test in English.",
    prompt_speech_path="path/to/chinese_speaker.wav",
    prompt_text="这是中文提示音频的文本。"
)

# Clone English voice to speak Chinese
chinese_with_english_voice = spark_tts.inference(
    text="你好，这是中文测试。",
    prompt_speech_path="path/to/english_speaker.wav",
    prompt_text="This is the text for the English prompt audio."
)
```

### Code-Switching Text

For mixed-language text, simply include both languages in the text parameter:

```python
# Code-switching example
mixed_language_audio = spark_tts.inference(
    text="今天我参加了一个important meeting关于AI的发展。",
    prompt_speech_path="path/to/prompt_audio.wav"
)
```

Sources: [cli/SparkTTS.py:157-236]()

## Limitations and Considerations

While Spark-TTS provides robust multilingual support, users should be aware of the following considerations:

1. **Language Support Scope**: Currently limited to Chinese and English
2. **Dialect Variations**: Performance may vary across different dialects or accents within each language
3. **Name Pronunciation**: Proper nouns, especially names, may have pronunciation challenges when crossing languages
4. **Code-Switching Patterns**: The model performs best with natural code-switching patterns commonly found in real speech

## Future Development

According to the roadmap indicated in the codebase, future development of Spark-TTS may include:

1. Expansion to additional languages
2. Improved handling of specialized terminology across languages
3. Enhanced code-switching capabilities for specialized domains

Sources: [README.md:308-313]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [runtime/triton_trtllm/README.md](runtime/triton_trtllm/README.md)

</details>



## Purpose and Scope

This document outlines the deployment options available for Spark-TTS, an LLM-based text-to-speech system. It covers local deployment for development and personal use, as well as Triton Inference Server deployment for production environments. For details about using specific interfaces after deployment, see [Usage Interfaces](#4).

## Overview of Deployment Options

Spark-TTS supports two primary deployment methods, each designed for different use cases and performance requirements:

| Deployment Option | Best For | Key Features | Performance |
|-------------------|----------|--------------|-------------|
| Local Deployment | Development, personal use, testing | Simple setup, direct model loading | Lower throughput, single user |
| Triton Inference Server | Production, high-throughput services | Optimized inference, concurrency, streaming/offline modes | Higher throughput, multi-user support |

```mermaid
flowchart TB
    subgraph "Deployment Options"
        direction TB
        LocalDep["Local Deployment"]
        TritonDep["Triton Inference Server"]
    end

    subgraph "Use Cases"
        direction TB
        Development["Development & Testing"]
        Personal["Personal Use"]
        Production["Production Deployment"]
        HighThroughput["High-Throughput Services"]
    end

    LocalDep --> Development
    LocalDep --> Personal
    TritonDep --> Production
    TritonDep --> HighThroughput
```

Sources: [README.md:148-159]()

## Local Deployment

Local deployment runs the Spark-TTS model directly on your machine, loading the model into memory and performing inference through Python interfaces.

### Setup Process

1. Install the required dependencies
2. Download the model from HuggingFace
3. Run the model using CLI or Web UI

### Interfaces

Local deployment supports two main interfaces:

1. **Command Line Interface (CLI)**: For scripting and batch processing
2. **Web UI**: For interactive voice cloning and creation

```mermaid
graph TD
    subgraph "Local Deployment Architecture"
        User["User"]
        
        subgraph "Interfaces"
            CLI["CLI Interface\n(cli/inference.py)"]
            WebUI["Web UI\n(webui.py)"]
        end
        
        subgraph "Core Components"
            SparkTTS["SparkTTS Model\n(Qwen2.5-based)"]
            AudioTokenizer["Audio Tokenizer\n(BiCodecTokenizer)"]
            Vocoder["Vocoder\n(BiCodec)"]
        end
        
        User --> CLI
        User --> WebUI
        CLI --> SparkTTS
        WebUI --> SparkTTS
        SparkTTS <--> AudioTokenizer
        SparkTTS <--> Vocoder
    end
```

Sources: [README.md:109-137]()

### Running the CLI

The command-line interface is suitable for programmatic access and batch processing:

```
python -m cli.inference \
    --text "text to synthesis." \
    --device 0 \
    --save_dir "path/to/save/audio" \
    --model_dir pretrained_models/Spark-TTS-0.5B \
    --prompt_text "transcript of the prompt audio" \
    --prompt_speech_path "path/to/prompt_audio"
```

Sources: [README.md:117-127]()

### Running the Web UI

The Web UI provides an interactive interface for voice cloning and voice creation:

```
python webui.py --device 0
```

Sources: [README.md:129-137]()

## Triton Inference Server Deployment

Triton Inference Server deployment offers optimized performance for production environments through TensorRT-LLM acceleration and concurrent request handling.

```mermaid
graph TD
    subgraph "Triton Deployment Architecture"
        Client["Client Applications"]
        
        subgraph "Network Interfaces"
            HTTP["HTTP API"]
            GRPC["gRPC API"]
        end
        
        subgraph "Triton Server"
            SparkTTSModel["spark_tts Model"]
            TRTLLMModel["TensorRT-LLM Model"]
            TokenizerModel["Audio Tokenizer Model"]
            VocoderModel["Vocoder Model"]
        end
        
        Client --> HTTP
        Client --> GRPC
        HTTP --> SparkTTSModel
        GRPC --> SparkTTSModel
        SparkTTSModel --> TRTLLMModel
        SparkTTSModel --> TokenizerModel
        SparkTTSModel --> VocoderModel
    end
```

Sources: [runtime/triton_trtllm/README.md:1-19]()

### Docker Setup

The recommended way to deploy Spark-TTS with Triton is through Docker:

```
# Quick start with docker compose
docker compose up

# Alternatively, create a container manually
docker run -it --name "spark-tts-server" --gpus all --net host -v /mnt:/mnt --shm-size=2g soar97/triton-spark-tts:25.02
```

Sources: [runtime/triton_trtllm/README.md:4-19]()

### Deployment Process

The deployment process involves several stages as defined in the `run.sh` script:

1. Download the Spark-TTS-0.5B model
2. Convert the model to TensorRT-LLM format
3. Build the Triton model repository
4. Launch the Triton Inference Server

```mermaid
flowchart LR
    subgraph "Triton Deployment Process"
        direction LR
        Download["Stage 0:\nDownload Model"]
        Convert["Stage 1:\nConvert to TensorRT-LLM"]
        Build["Stage 2:\nBuild Model Repository"]
        Launch["Stage 3:\nLaunch Triton Server"]
        
        Download --> Convert --> Build --> Launch
    end
```

Sources: [runtime/triton_trtllm/README.md:21-45]()

### Service Modes

Triton deployment supports two service modes:

1. **Streaming Mode**: Sends audio chunks as they are generated (uses gRPC)
2. **Offline Mode**: Returns complete audio after full processing (uses HTTP)

```
# Launch server with appropriate configuration
bash run.sh 0 3

# Run streaming client (gRPC)
bash run.sh 5 5 streaming

# Run offline client (HTTP)
bash run.sh 5 5 offline
```

Sources: [runtime/triton_trtllm/README.md:46-61]()

### Performance Benchmarks

Performance benchmarks on a single L20 GPU, using 26 different prompt_audio/target_text pairs:

| Mode | Concurrency | Avg Latency | First Chunk Latency (P50) | RTF |
|------|-------------|-------------|---------------------------|-----|
| Offline | 1 | 876.24 ms | - | 0.1362 |
| Offline | 2 | 920.97 ms | - | 0.0737 |
| Offline | 4 | 1611.51 ms | - | 0.0704 |
| Streaming | 1 | 913.28 ms | 210.42 ms | 0.1501 |
| Streaming | 2 | 1009.23 ms | 226.08 ms | 0.0862 |
| Streaming | 4 | 1793.86 ms | 1017.70 ms | 0.0824 |

Sources: [runtime/triton_trtllm/README.md:84-94]()

## Deployment Option Comparison

The following diagram illustrates the key differences between local and Triton Inference Server deployments:

```mermaid
graph TB
    subgraph "Deployment Comparison"
        subgraph "Local Deployment"
            LocalUser["User"]
            LocalPython["Python Process"]
            LocalModel["SparkTTS Model\n(PyTorch)"]
            
            LocalUser --> LocalPython
            LocalPython --> LocalModel
        end
        
        subgraph "Triton Deployment"
            TritonUser["User"]
            TritonClient["Client\n(HTTP/gRPC)"]
            TritonServer["Triton Server"]
            TritonModel["SparkTTS Model\n(TensorRT-LLM)"]
            
            TritonUser --> TritonClient
            TritonClient --> TritonServer
            TritonServer --> TritonModel
        end
    end
```

### Choosing the Right Deployment Option

| Consideration | Local Deployment | Triton Deployment |
|---------------|------------------|-------------------|
| Setup Complexity | Simple | More complex, requires Docker |
| Performance | Good for single user | Optimized for production use |
| Resource Requirements | Lower, suitable for development | Higher, designed for dedicated servers |
| Scalability | Limited to single machine | Supports higher concurrency |
| Interfaces | CLI, Web UI | HTTP API, gRPC API |
| Streaming Support | No | Yes |

Sources: [README.md:148-159](), [runtime/triton_trtllm/README.md:84-94]()

## Conclusion

The deployment option you choose should be based on your specific use case:

- **Local deployment** is ideal for development, testing, and personal use where simplicity is valued over performance.
- **Triton Inference Server deployment** is recommended for production environments that require optimized performance, scalability, and support for concurrent requests.

For more details on using specific interfaces, refer to the [Command Line Interface](#4.1) and [Web UI](#4.2) documentation. For information about Triton client interfaces, see [Client Interfaces](#6.2.3).

Sources: [README.md:148-159](), [runtime/triton_trtllm/README.md:1-19]()

---

# Page: Local Deployment

# Local Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [cli/inference.py](cli/inference.py)
- [sparktts/utils/token_parser.py](sparktts/utils/token_parser.py)
- [webui.py](webui.py)

</details>



This guide covers how to deploy and run Spark-TTS locally on your machine for development, testing, or personal use. Local deployment is ideal for users who want to experiment with Spark-TTS without setting up complex infrastructure. For production environments with higher throughput requirements, refer to [Triton Inference Server](#6.2).

## Overview of Local Deployment Options

Spark-TTS offers two primary interfaces for local deployment:

1. **Command Line Interface (CLI)** - For programmatic and script-based usage
2. **Web User Interface (Web UI)** - For interactive, visual usage through a browser

```mermaid
flowchart TD
    subgraph "Local Deployment Options"
        CLI["Command Line Interface<br>(cli/inference.py)"]
        WebUI["Web User Interface<br>(webui.py)"]
    end
    
    subgraph "Core Components"
        SparkTTS["SparkTTS Model<br>(SparkTTS class)"]
        AudioTok["Audio Tokenizer<br>(BiCodecTokenizer)"]
        Vocoder["Vocoder<br>(BiCodec)"]
    end
    
    CLI --> SparkTTS
    WebUI --> SparkTTS
    SparkTTS --> AudioTok
    SparkTTS --> Vocoder
    
    User1["Command Line User"] --> CLI
    User2["Browser User"] --> WebUI
```

Sources: [README.md:109-132](), [webui.py:28-48](), [cli/inference.py:64-88]()

## Prerequisites

Before deploying Spark-TTS locally, ensure you have:

- Python 3.12 or newer installed
- CUDA-compatible GPU for optimal performance (CPU-only mode is supported but slower)
- Git LFS installed (for downloading model files)
- Sufficient disk space (~4GB) for model files

### Hardware Recommendations

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| CPU | 4 cores | 8+ cores |
| RAM | 8GB | 16GB+ |
| GPU | None (CPU mode) | CUDA-compatible with 8GB+ VRAM |
| Disk | 10GB free | 20GB+ free |

Sources: [README.md:66-107]()

## Installation Process

### 1. Clone the Repository

```bash
git clone https://github.com/SparkAudio/Spark-TTS.git
cd Spark-TTS
```

### 2. Create and Activate Conda Environment

```bash
conda create -n sparktts -y python=3.12
conda activate sparktts
pip install -r requirements.txt
```

### 3. Download Pre-trained Models

There are two methods to download the models:

**Method 1: Using Python**
```python
from huggingface_hub import snapshot_download
snapshot_download("SparkAudio/Spark-TTS-0.5B", local_dir="pretrained_models/Spark-TTS-0.5B")
```

**Method 2: Using Git LFS**
```bash
mkdir -p pretrained_models
git lfs install
git clone https://huggingface.co/SparkAudio/Spark-TTS-0.5B pretrained_models/Spark-TTS-0.5B
```

Sources: [README.md:66-107]()

## Device Selection and Model Initialization

Spark-TTS automatically selects the appropriate device based on your system configuration:

```mermaid
flowchart TD
    Start["Device Selection"] --> CheckMac{"macOS with<br>Apple Silicon?"}
    CheckMac -->|Yes| MPSDevice["Use MPS Device<br>(Apple GPU)"]
    CheckMac -->|No| CheckCUDA{"CUDA<br>Available?"}
    CheckCUDA -->|Yes| CUDADevice["Use CUDA Device<br>(NVIDIA GPU)"]
    CheckCUDA -->|No| CPUDevice["Use CPU<br>(Fallback)"]
    
    MPSDevice --> ModelInit["Initialize SparkTTS Model<br>with Selected Device"]
    CUDADevice --> ModelInit
    CPUDevice --> ModelInit
```

Sources: [webui.py:28-48](), [cli/inference.py:64-88]()

## Command Line Interface Deployment

The CLI offers a straightforward way to run Spark-TTS for batch processing or scripting.

### Basic Usage

```bash
python -m cli.inference \
    --text "Text to synthesize." \
    --device 0 \
    --save_dir "path/to/save/audio" \
    --model_dir pretrained_models/Spark-TTS-0.5B
```

### Voice Cloning

```bash
python -m cli.inference \
    --text "Text to synthesize." \
    --device 0 \
    --save_dir "path/to/save/audio" \
    --model_dir pretrained_models/Spark-TTS-0.5B \
    --prompt_text "Transcript of the prompt audio" \
    --prompt_speech_path "path/to/prompt_audio"
```

### Voice Creation with Control Parameters

```bash
python -m cli.inference \
    --text "Text to synthesize." \
    --device 0 \
    --save_dir "path/to/save/audio" \
    --model_dir pretrained_models/Spark-TTS-0.5B \
    --gender "male" \
    --pitch "moderate" \
    --speed "high"
```

### CLI Parameters Reference

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `--model_dir` | Path to model directory | `pretrained_models/Spark-TTS-0.5B` | Any valid path |
| `--save_dir` | Directory to save outputs | `example/results` | Any valid path |
| `--device` | GPU device ID | `0` | Integer (0, 1, 2, etc.) |
| `--text` | Text to synthesize | Required | Any text string |
| `--prompt_text` | Transcript of prompt audio | None | Any text string |
| `--prompt_speech_path` | Path to prompt audio file | None | Any valid audio path |
| `--gender` | Gender control | None | `male`, `female` |
| `--pitch` | Pitch control | None | `very_low`, `low`, `moderate`, `high`, `very_high` |
| `--speed` | Speed control | None | `very_low`, `low`, `moderate`, `high`, `very_high` |

Sources: [cli/inference.py:28-61](), [README.md:117-127]()

## Web UI Deployment

The Web UI provides an interactive interface for exploring Spark-TTS capabilities through a browser.

### Launching the Web UI

```bash
python webui.py --device 0 --server_name 0.0.0.0 --server_port 7860
```

The server will start, and you can access the UI by opening a browser and navigating to `http://localhost:7860` or `http://server_ip:7860` if accessing remotely.

### Web UI Parameters

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `--model_dir` | Path to model directory | `pretrained_models/Spark-TTS-0.5B` | Any valid path |
| `--device` | GPU device ID | `0` | Integer (0, 1, 2, etc.) |
| `--server_name` | Host/IP to bind the server | `0.0.0.0` | IP address |
| `--server_port` | Port to run the server | `7860` | Integer port number |

### Web UI Features

The Web UI offers two main interfaces:

1. **Voice Cloning Tab** - Upload or record reference audio to clone a voice
2. **Voice Creation Tab** - Create synthetic voices using adjustable parameters

```mermaid
flowchart TD
    subgraph "Spark-TTS Web UI"
        MainUI["Web UI<br>(webui.py)"]
        
        subgraph "Voice Cloning"
            UploadPrompt["Upload Prompt Audio"]
            RecordPrompt["Record Prompt Audio"]
            PromptText["Prompt Text Input"]
            InputText1["Text to Synthesize"]
            GenButton1["Generate Button"]
        end
        
        subgraph "Voice Creation"
            GenderControl["Gender Selection<br>(male/female)"]
            PitchControl["Pitch Slider<br>(1-5)"]
            SpeedControl["Speed Slider<br>(1-5)"]
            InputText2["Text to Synthesize"]
            GenButton2["Create Voice Button"]
        end
        
        MainUI --> VoiceCloning["Voice Cloning Tab"]
        MainUI --> VoiceCreation["Voice Creation Tab"]
        
        VoiceCloning --> UploadPrompt
        VoiceCloning --> RecordPrompt
        VoiceCloning --> PromptText
        VoiceCloning --> InputText1
        VoiceCloning --> GenButton1
        
        VoiceCreation --> GenderControl
        VoiceCreation --> PitchControl
        VoiceCreation --> SpeedControl
        VoiceCreation --> InputText2
        VoiceCreation --> GenButton2
    end
    
    GenButton1 --> VoiceCloneFunc["voice_clone() Function"]
    GenButton2 --> VoiceCreateFunc["voice_creation() Function"]
    
    VoiceCloneFunc --> SparkTTSModel["SparkTTS.inference()"]
    VoiceCreateFunc --> SparkTTSModel
    
    SparkTTSModel --> AudioOutput["Generated Audio"]
```

Sources: [webui.py:94-221](), [README.md:129-137]()

## Inference Process Flow

When running Spark-TTS locally, the inference process follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant CLI/WebUI as "CLI/Web UI"
    participant SparkTTS as "SparkTTS Class"
    participant Tokenizer as "Audio Tokenizer"
    participant LLM as "LLM (Qwen2.5)"
    participant Vocoder as "Vocoder (BiCodec)"
    
    User->>CLI/WebUI: Provide input text and parameters
    CLI/WebUI->>SparkTTS: Call inference() method
    
    alt Voice Cloning Mode
        SparkTTS->>Tokenizer: Process prompt audio
        Tokenizer-->>SparkTTS: Return audio tokens
    end
    
    SparkTTS->>LLM: Forward text and tokens
    LLM-->>SparkTTS: Generate speech tokens
    SparkTTS->>Vocoder: Convert tokens to audio
    Vocoder-->>SparkTTS: Return audio waveform
    SparkTTS-->>CLI/WebUI: Return generated audio
    CLI/WebUI-->>User: Save audio file or play audio
```

Sources: [webui.py:51-92](), [cli/inference.py:64-108]()

## Performance Considerations

When running Spark-TTS locally, keep these performance factors in mind:

1. **GPU Memory Usage**: The model requires approximately 2-3GB of VRAM at minimum.

2. **First Run Latency**: The first inference will be slower as the model is loaded and compiled.

3. **Real-time Factor (RTF)**: On a modern GPU, Spark-TTS can typically achieve an RTF of 0.1-0.2, meaning generating 10 seconds of audio takes 1-2 seconds.

4. **CPU vs. GPU**: CPU inference is supported but significantly slower (5-10x) than GPU inference.

## Troubleshooting

### Common Issues and Solutions

| Issue | Possible Causes | Solution |
|-------|----------------|----------|
| CUDA out of memory | Insufficient GPU memory | Try reducing batch size or use a GPU with more memory |
| Model loading fails | Incomplete model download | Verify model files are completely downloaded with Git LFS |
| Audio quality issues | Low-quality prompt audio | Use higher quality audio samples (16kHz+ sampling rate) |
| Slow inference | CPU-only mode | Ensure CUDA is properly installed and detected |
| ModuleNotFoundError | Missing dependencies | Verify all requirements are installed (`pip install -r requirements.txt`) |

### Device Detection Issues

If you're having problems with device detection:

1. For CUDA: Check that PyTorch was installed with CUDA support using `torch.cuda.is_available()`
2. For Apple Silicon: Ensure you have PyTorch 2.0+ installed with MPS support

Sources: [webui.py:28-48](), [cli/inference.py:64-88]()

## Conclusion

Local deployment of Spark-TTS provides a flexible way to use the system for personal projects, research, or development. The CLI offers programmatic access ideal for automation and batch processing, while the Web UI provides an intuitive interface for interactive exploration and demonstration.

For high-throughput production scenarios, consider using the Triton Inference Server deployment described in [Triton Inference Server](#6.2).

---

# Page: Triton Inference Server

# Triton Inference Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [runtime/triton_trtllm/README.md](runtime/triton_trtllm/README.md)
- [runtime/triton_trtllm/run.sh](runtime/triton_trtllm/run.sh)

</details>



This document describes how to deploy Spark-TTS using NVIDIA's Triton Inference Server, which enables efficient, high-performance serving of the model in production environments. For local deployment options, see [Local Deployment](#6.1).

## Introduction

The Triton Inference Server deployment option for Spark-TTS provides:

- High-throughput, low-latency inference
- Optimized execution using TensorRT-LLM
- Support for both streaming and offline inference
- Scalable architecture for concurrent requests

Triton Inference Server enables production deployment of Spark-TTS with improved performance compared to local inference, making it suitable for applications that require higher throughput and resource efficiency.

Sources: [README.md:147-159](), [runtime/triton_trtllm/README.md:1-2]()

## Deployment Architecture

The Triton deployment of Spark-TTS uses a model ensemble approach, with multiple model components working together to provide the complete TTS functionality.

```mermaid
graph TD
    subgraph "Triton Inference Server"
        subgraph "Model Repository"
            AT["audio_tokenizer"]
            TRT["tensorrt_llm"]
            VC["vocoder"]
            STS["spark_tts"]
        end
    end

    subgraph "Client Applications"
        HC["HTTP Client"]
        GC["gRPC Client"]
    end

    STS --> AT
    STS --> TRT
    STS --> VC
    
    HC --> STS
    GC --> STS
    
    subgraph "Storage"
        TE["TensorRT Engines"]
        CP["Model Checkpoints"]
    end
    
    TRT --> TE
    AT --> CP
    VC --> CP
```

**Diagram: Triton Inference Server Deployment Architecture**

The architecture consists of four main model components:

1. **spark_tts**: The primary ensemble model that orchestrates the TTS process
2. **audio_tokenizer**: Processes reference audio into tokens
3. **tensorrt_llm**: Optimized LLM component that generates audio tokens
4. **vocoder**: Converts generated tokens back into audio waveforms

Sources: [runtime/triton_trtllm/run.sh:39-45](), [runtime/triton_trtllm/README.md:34-35]()

## Deployment Process

Deploying Spark-TTS with Triton involves several steps, from model preparation to server configuration:

```mermaid
flowchart TD
    A["Download Spark-TTS Model"]
    B["Convert HF Checkpoint to TensorRT-LLM Format"]
    C["Build TensorRT Engines"]
    D["Create Triton Model Repository"]
    E["Configure Model Parameters"]
    F["Launch Triton Server"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F

    subgraph "Model Preparation"
        A
        B
        C
    end

    subgraph "Server Configuration"
        D
        E
    end
```

**Diagram: Spark-TTS Triton Deployment Workflow**

### 1. Download and Prepare Models

The deployment process begins with downloading the model from HuggingFace and converting it to the TensorRT-LLM format:

```bash
# Download from HuggingFace
huggingface-cli download SparkAudio/Spark-TTS-0.5B --local-dir $model_dir

# Convert to TensorRT-LLM format
python scripts/convert_checkpoint.py --model_dir $model_dir/LLM \
                                  --output_dir $trt_weights_dir \
                                  --dtype $trt_dtype

# Build TensorRT engines
trtllm-build --checkpoint_dir $trt_weights_dir \
             --output_dir $trt_engines_dir \
             --max_batch_size 16 \
             --max_num_tokens 32768 \
             --gemm_plugin $trt_dtype
```

Sources: [runtime/triton_trtllm/run.sh:15-33](), [runtime/triton_trtllm/README.md:32-33]()

### 2. Create and Configure Model Repository

After preparing the models, the next step is to create and configure the Triton model repository:

```bash
# Create model repository structure
mkdir -p $model_repo
cp -r ./model_repo/spark_tts $model_repo
cp -r ./model_repo/audio_tokenizer $model_repo
cp -r ./model_repo/tensorrt_llm $model_repo
cp -r ./model_repo/vocoder $model_repo

# Fill in configuration templates
python3 scripts/fill_template.py -i ${model_repo}/vocoder/config.pbtxt model_dir:${MODEL_DIR},...
python3 scripts/fill_template.py -i ${model_repo}/audio_tokenizer/config.pbtxt model_dir:${MODEL_DIR},...
python3 scripts/fill_template.py -i ${model_repo}/spark_tts/config.pbtxt bls_instance_num:${BLS_INSTANCE_NUM},...
python3 scripts/fill_template.py -i ${model_repo}/tensorrt_llm/config.pbtxt triton_backend:tensorrtllm,...
```

The configuration process sets important parameters like batch size, decoupled mode (for streaming), and resource allocation.

Sources: [runtime/triton_trtllm/run.sh:35-67](), [runtime/triton_trtllm/README.md:34-35]()

### 3. Launch Server

Once the model repository is configured, the Triton server can be launched:

```bash
tritonserver --model-repository ${model_repo}
```

Sources: [runtime/triton_trtllm/run.sh:69-72](), [runtime/triton_trtllm/README.md:36]()

## Service Modes

Spark-TTS on Triton supports two inference modes:

| Feature | Offline Mode | Streaming Mode |
|---------|--------------|----------------|
| **Protocol** | HTTP | gRPC |
| **Response Type** | Complete audio at once | Progressive audio chunks |
| **Client Type** | `client_http.py` | `client_grpc.py` |
| **Use Case** | Batch processing, short utterances | Interactive applications, long utterances |
| **Decoupled Mode** | `False` | `True` |
| **Average Latency (1 concurrent)** | 876.24 ms | 913.28 ms |
| **First Chunk Latency** | N/A | 210.42 ms |

### Offline Mode

In offline mode, the client sends a request and receives the complete audio response after processing is finished. This is suitable for non-interactive applications where immediate feedback is not required.

### Streaming Mode

In streaming mode, the server processes the audio progressively and streams audio chunks back to the client as they become available. This provides a better user experience for interactive applications, allowing audio playback to start before the entire utterance is generated.

Streaming mode uses additional parameters:

- `audio_chunk_duration`: Duration of each audio chunk (default: 1.0s)
- `max_audio_chunk_duration`: Maximum duration of audio to generate in a single request (default: 30.0s)
- `audio_chunk_overlap_duration`: Overlap between consecutive chunks (default: 0.1s)

Sources: [runtime/triton_trtllm/run.sh:52-57](), [runtime/triton_trtllm/run.sh:59-63](), [runtime/triton_trtllm/README.md:49-62](), [runtime/triton_trtllm/README.md:87-94]()

## Client Interfaces

Spark-TTS provides two client interfaces for interacting with the Triton server:

### HTTP Client (Offline Mode)

The HTTP client is used for offline inference and provides a simple interface for sending synthesis requests:

```python
python client_http.py \
    --reference-audio <path_to_reference_audio> \
    --reference-text <reference_transcript> \
    --target-text <text_to_synthesize> \
    --model-name spark_tts
```

### gRPC Client (Streaming Mode)

The gRPC client is used for streaming inference and allows for real-time audio generation:

```python
python client_grpc.py \
    --server-addr localhost \
    --reference-audio <path_to_reference_audio> \
    --reference-text <reference_transcript> \
    --target-text <text_to_synthesize> \
    --model-name spark_tts \
    --chunk-overlap-duration 0.1 \
    --mode streaming
```

Sources: [runtime/triton_trtllm/run.sh:93-108](), [runtime/triton_trtllm/README.md:49-62]()

## Request Flow

The following diagram illustrates the flow of a request through the Triton inference pipeline:

```mermaid
sequenceDiagram
    participant Client
    participant STS as "spark_tts"
    participant AT as "audio_tokenizer"
    participant TRT as "tensorrt_llm"
    participant VC as "vocoder"
    
    Client->>STS: Request (reference_audio, reference_text, target_text)
    STS->>AT: Process reference_audio
    AT-->>STS: Global and semantic tokens
    STS->>TRT: Generate audio tokens
    TRT-->>STS: Generated tokens
    
    alt Offline Mode
        STS->>VC: Convert all tokens to audio
        VC-->>STS: Complete audio waveform
        STS-->>Client: Return complete audio
    else Streaming Mode
        loop For each chunk
            STS->>VC: Convert chunk tokens to audio
            VC-->>STS: Audio chunk
            STS-->>Client: Stream audio chunk
        end
    end
```

**Diagram: Spark-TTS Triton Request Flow**

Sources: [runtime/triton_trtllm/README.md:49-62](), [runtime/triton_trtllm/run.sh:59-63]()

## Performance Benchmarks

The performance of Spark-TTS on Triton has been benchmarked on an NVIDIA L20 GPU with various concurrency levels:

| Mode | Concurrency | Avg Latency | First Chunk Latency | RTF (Real-Time Factor) |
|------|-------------|-------------|--------------------|------------------------|
| Offline | 1 | 876.24 ms | - | 0.1362 |
| Offline | 2 | 920.97 ms | - | 0.0737 |
| Offline | 4 | 1611.51 ms | - | 0.0704 |
| Streaming | 1 | 913.28 ms | 210.42 ms | 0.1501 |
| Streaming | 2 | 1009.23 ms | 226.08 ms | 0.0862 |
| Streaming | 4 | 1793.86 ms | 1017.70 ms | 0.0824 |

The benchmark was conducted using 26 different prompt-text pairs with a total audio duration of 169 seconds.

### Interpreting the Results

- **RTF (Real-Time Factor)**: Lower is better. An RTF of 0.1 means the system can generate 10 seconds of audio in 1 second of processing time.
- **First Chunk Latency**: Only relevant for streaming mode. Indicates how quickly the first audio chunk is available.
- **Average Latency**: Overall time to process the request.

Sources: [runtime/triton_trtllm/README.md:84-94](), [README.md:150-157]()

## Deployment Options

### Docker Deployment

The recommended way to deploy Spark-TTS with Triton is using Docker:

```bash
# Quick start with docker compose
docker compose up

# Or create a container manually
docker run -it --name "spark-tts-server" --gpus all --net host -v /mnt:/mnt --shm-size=2g soar97/triton-spark-tts:25.02
```

Inside the container, you can run the deployment stages as described in the deployment process section.

### Custom Build

You can also build the Docker image yourself:

```bash
docker build . -f Dockerfile.server -t soar97/triton-spark-tts:25.02
```

Sources: [runtime/triton_trtllm/README.md:4-19]()

## Configuration Parameters

The Triton deployment can be customized with various parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `triton_max_batch_size` | Maximum batch size for inference | 16 |
| `bls_instance_num` | Number of backend instances | 4 |
| `audio_chunk_duration` | Duration of each audio chunk in streaming mode | 1.0s |
| `max_audio_chunk_duration` | Maximum duration of audio to generate | 30.0s |
| `audio_chunk_overlap_duration` | Overlap between consecutive chunks | 0.1s |
| `decoupled_mode` | Enable for streaming, disable for offline | Depends on mode |
| `max_tokens_in_paged_kv_cache` | KV cache size for TensorRT-LLM | 2560 |
| `kv_cache_free_gpu_mem_fraction` | GPU memory fraction for KV cache | 0.5 |

These parameters can be adjusted during the configuration stage to optimize performance for specific use cases.

Sources: [runtime/triton_trtllm/run.sh:46-56](), [runtime/triton_trtllm/run.sh:57-65]()

## Automation with run.sh

The `run.sh` script automates the deployment process using stages:

```bash
bash run.sh <start_stage> <stop_stage> [service_type]
```

- `<start_stage>`: Starting stage (0-5)
- `<stop_stage>`: Ending stage (0-5)
- `[service_type]`: Optional, 'streaming' or 'offline'

### Stages:

1. **Stage 0**: Download Spark-TTS-0.5B model
2. **Stage 1**: Convert to TensorRT-LLM format and build engines
3. **Stage 2**: Create and configure the model repository
4. **Stage 3**: Launch the Triton server
5. **Stage 4**: Run the benchmark client
6. **Stage 5**: Run a single utterance client

Sources: [runtime/triton_trtllm/README.md:22-37](), [runtime/triton_trtllm/run.sh:1-109]()

---

# Page: Docker Setup

# Docker Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/triton_trtllm/Dockerfile.server](runtime/triton_trtllm/Dockerfile.server)
- [runtime/triton_trtllm/README.md](runtime/triton_trtllm/README.md)
- [runtime/triton_trtllm/client_http.py](runtime/triton_trtllm/client_http.py)
- [runtime/triton_trtllm/docker-compose.yml](runtime/triton_trtllm/docker-compose.yml)

</details>



## Purpose and Scope

This document provides detailed instructions for setting up and running Spark-TTS in a Docker environment using Triton Inference Server. Docker deployment is the recommended approach for production environments, offering isolation, reproducibility, and simplified deployment. For information about local deployment options, see [Local Deployment](#6.1), and for detailed Triton server configuration after Docker setup, see [Triton Server Configuration](#6.2.2).

## Docker Deployment Architecture

```mermaid
flowchart TD
    subgraph "Docker Container"
        TritonServer["Triton Inference Server"]
        TRTLLMEngine["TensorRT-LLM Engine"]
        AudioTokenizer["Audio Tokenizer Model"]
        Vocoder["Vocoder Model"]
        SparkTTSModel["spark_tts Ensemble Model"]
    end

    Client["HTTP/gRPC Client"]
    DockerCompose["docker-compose.yml"]
    Dockerfile["Dockerfile.server"]
    
    DockerCompose -->|"defines service"| Docker
    Dockerfile -->|"builds"| Docker
    
    Docker["Docker Environment"] -->|"runs"| TritonServer
    TritonServer -->|"loads"| SparkTTSModel
    SparkTTSModel -->|"orchestrates"| TRTLLMEngine
    SparkTTSModel -->|"uses"| AudioTokenizer
    SparkTTSModel -->|"uses"| Vocoder
    
    Client -->|"HTTP/gRPC"| TritonServer
    TritonServer -->|"returns audio"| Client
```

Sources: [runtime/triton_trtllm/README.md:1-94](), [runtime/triton_trtllm/docker-compose.yml:1-21]()

## Quick Start with Docker Compose

The fastest way to get started with Spark-TTS using Docker is through the provided docker-compose configuration:

1. Navigate to the `runtime/triton_trtllm` directory
2. Run the following command:

```bash
docker compose up
```

This command will:
- Pull the pre-built Docker image `soar97/triton-spark-tts:25.02`
- Start a container with the proper GPU configuration
- Clone the Spark-TTS repository
- Run stages 0-3 of the `run.sh` script to download the model, convert it to TensorRT-LLM format, and launch the Triton server

Sources: [runtime/triton_trtllm/README.md:3-7](), [runtime/triton_trtllm/docker-compose.yml:1-21]()

## Manual Docker Setup

For more control over the Docker setup process, you can perform the following steps manually:

### Building the Docker Image

If you need to build the Docker image from scratch (rather than using the pre-built image):

```bash
docker build . -f Dockerfile.server -t soar97/triton-spark-tts:25.02
```

This command builds a Docker image based on NVIDIA's Triton server image with TensorRT-LLM support and installs necessary dependencies.

### Creating and Running the Docker Container

After building or pulling the image, create and run a Docker container:

```bash
your_mount_dir=/mnt:/mnt
docker run -it --name "spark-tts-server" --gpus all --net host -v $your_mount_dir --shm-size=2g soar97/triton-spark-tts:25.02
```

This command:
- Creates an interactive container named "spark-tts-server"
- Allocates all available GPUs to the container
- Uses host networking for easy access to network services
- Mounts your specified directory for data persistence
- Allocates 2GB of shared memory

Sources: [runtime/triton_trtllm/README.md:9-19]()

## Docker Components Explained

### Dockerfile Analysis

```mermaid
flowchart TD
    BaseImage["nvcr.io/nvidia/tritonserver:25.02-trtllm-python-py3"]
    Deps["Dependencies Installation"]
    PyTorchAudio["PyTorch Audio Library"]
    PythonDeps["Python Dependencies"]
    Workspace["Workspace Setup"]
    
    BaseImage -->|"FROM"| Deps
    Deps -->|"RUN apt-get"| PyTorchAudio
    PyTorchAudio -->|"git clone"| PythonDeps
    PythonDeps -->|"pip install"| Workspace
    Workspace -->|"WORKDIR /workspace"| FinalImage["Final Docker Image"]
```

The Dockerfile builds upon NVIDIA's Triton Server image with TensorRT-LLM support:

1. Base image: `nvcr.io/nvidia/tritonserver:25.02-trtllm-python-py3`
2. Installs system dependency: `cmake`
3. Clones and installs PyTorch Audio from a specific commit
4. Installs Python dependencies required for Spark-TTS:
   - `einx`, `omegaconf`, `soundfile`, `soxr`, `gradio`, `tritonclient`, `librosa`
5. Sets the working directory to `/workspace`

Sources: [runtime/triton_trtllm/Dockerfile.server:1-5]()

### Docker Compose Configuration

The `docker-compose.yml` file defines the Spark-TTS service with the following configuration:

- Image: `soar97/triton-spark-tts:25.02`
- Shared memory: 1GB
- Exposed ports:
  - 8000: HTTP interface
  - 8001: gRPC interface
  - 8002: Metrics interface
- Environment variables:
  - `PYTHONIOENCODING=utf-8`
  - `MODEL_ID`: Configurable via environment variable
- GPU resources: Requires an NVIDIA GPU (device 0)
- Command: Clones the Spark-TTS repository and runs initialization stages 0-3

Sources: [runtime/triton_trtllm/docker-compose.yml:1-21]()

## Running Triton Server with `run.sh`

The Docker container uses a script called `run.sh` that automates the setup and execution of Triton Server with Spark-TTS models. The script operates in stages:

| Stage | Description | Purpose |
|-------|-------------|---------|
| 0 | Download model | Downloads Spark-TTS-0.5B model from HuggingFace |
| 1 | Convert & build engines | Converts HF checkpoint to TensorRT-LLM format and builds optimized engines |
| 2 | Create model repository | Sets up Triton model repository structure for either streaming or offline mode |
| 3 | Launch Triton server | Starts the Triton Inference Server with the configured models |
| 4 | Run benchmark | (Optional) Executes a benchmark client against the server |
| 5 | Run single inference | (Optional) Executes a single inference request |

### Running Specific Stages

To run specific stages of the setup process:

```bash
bash run.sh <start_stage> <stop_stage> [service_type]
```

For example, to download the model, convert it, and launch the server:

```bash
bash run.sh 0 3
```

For stages 4 and 5, you need to specify the service type (`streaming` or `offline`):

```bash
# Run benchmark in streaming mode
bash run.sh 4 4 streaming

# Run single inference in offline mode
bash run.sh 5 5 offline
```

Sources: [runtime/triton_trtllm/README.md:21-46]()

## Client Interaction with Docker Container

After the Triton server is running in the Docker container, you can interact with it using HTTP or gRPC clients.

### HTTP Client Example

The HTTP client sends inference requests to the Triton server running in Docker:

```mermaid
sequenceDiagram
    participant Client as "client_http.py"
    participant Server as "Triton Server in Docker"
    
    Client->>Client: Load audio from file
    Client->>Client: Prepare request payload
    Client->>Server: POST to "/v2/models/spark_tts/infer"
    Server->>Server: Process request with TensorRT-LLM
    Server->>Client: Return generated audio
    Client->>Client: Save audio to output.wav
```

The client:
1. Reads reference audio
2. Prepares a request with:
   - Reference audio waveform
   - Reference text
   - Target text
3. Sends an HTTP POST request to the server
4. Receives and saves the generated audio

You can run the HTTP client (for offline mode) using:

```bash
python client_http.py \
    --server-url localhost:8000 \
    --reference-audio ../../example/prompt_audio.wav \
    --reference-text "Example reference text" \
    --target-text "Text to be synthesized" \
    --output-audio output.wav
```

Sources: [runtime/triton_trtllm/client_http.py:1-165](), [runtime/triton_trtllm/README.md:47-61]()

### gRPC Client for Streaming

For streaming TTS, the system uses gRPC instead of HTTP to enable chunk-by-chunk audio delivery:

```bash
# Run the streaming client
bash run.sh 5 5 streaming
```

This executes the `client_grpc.py` script with predefined example inputs.

Sources: [runtime/triton_trtllm/README.md:51-55]()

## Benchmark Performance

When running on a single L20 GPU, the Docker-based Triton deployment achieves the following performance:

| Mode | Concurrency | Avg Latency | First Chunk Latency (P50) | RTF |
|------|-------------|-------------|---------------------------|-----|
| Offline | 1 | 876.24 ms | - | 0.1362 |
| Offline | 2 | 920.97 ms | - | 0.0737 |
| Offline | 4 | 1611.51 ms | - | 0.0704 |
| Streaming | 1 | 913.28 ms | 210.42 ms | 0.1501 |
| Streaming | 2 | 1009.23 ms | 226.08 ms | 0.0862 |
| Streaming | 4 | 1793.86 ms | 1017.70 ms | 0.0824 |

RTF (Real Time Factor) represents how many seconds of processing are needed per second of audio. Lower is better.

Sources: [runtime/triton_trtllm/README.md:84-94]()

---

# Page: Triton Server Configuration

# Triton Server Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/triton_trtllm/README.md](runtime/triton_trtllm/README.md)
- [runtime/triton_trtllm/model_repo/spark_tts/config.pbtxt](runtime/triton_trtllm/model_repo/spark_tts/config.pbtxt)
- [runtime/triton_trtllm/model_repo/tensorrt_llm/1/.gitkeep](runtime/triton_trtllm/model_repo/tensorrt_llm/1/.gitkeep)
- [runtime/triton_trtllm/model_repo/tensorrt_llm/config.pbtxt](runtime/triton_trtllm/model_repo/tensorrt_llm/config.pbtxt)
- [runtime/triton_trtllm/run.sh](runtime/triton_trtllm/run.sh)

</details>



This document provides detailed instructions for configuring and running NVIDIA Triton Inference Server with Spark-TTS models. It covers the model repository structure, configuration parameters, and deployment options. For Docker setup instructions, see [Docker Setup](#6.2.1), and for client interaction details, see [Client Interfaces](#6.2.3).

## Model Repository Structure

Triton Inference Server requires a specific model repository structure to properly serve the Spark-TTS models. The repository contains four main components that work together to provide the complete text-to-speech functionality.

```mermaid
graph TD
    subgraph "Triton Model Repository"
        root["model_repo/"]
        spark["spark_tts/"]
        tokenizer["audio_tokenizer/"]
        trt["tensorrt_llm/"]
        voc["vocoder/"]

        root --> spark
        root --> tokenizer
        root --> trt
        root --> voc

        spark_config["config.pbtxt<br>Main orchestration model"]
        tokenizer_config["config.pbtxt<br>BiCodecTokenizer configuration"]
        trt_config["config.pbtxt<br>TensorRT-LLM engine configuration"]
        voc_config["config.pbtxt<br>BiCodec vocoder configuration"]

        spark --> spark_config
        tokenizer --> tokenizer_config
        trt --> trt_config
        voc --> voc_config

        trt_engine["1/<br>TensorRT engine files"]
        trt --> trt_engine
    end
```

Sources: [runtime/triton_trtllm/run.sh:35-47]()

Each component serves a specific function:

- **spark_tts**: The main model that orchestrates the TTS pipeline, handling input processing and coordinating between other models.
- **audio_tokenizer**: Processes audio inputs for voice cloning, converting them to semantic and global tokens.
- **tensorrt_llm**: The optimized language model component that generates audio tokens from text.
- **vocoder**: Converts the generated audio tokens back into waveform audio.

## Configuration Files

Each model in the repository requires a configuration file that defines its inputs, outputs, parameters, and execution behavior.

### Main Spark-TTS Configuration

The main configuration file for the spark_tts model defines the core parameters for the TTS service.

```mermaid
graph TD
    subgraph "spark_tts/config.pbtxt"
        name["name: spark_tts"]
        backend["backend: python"]
        batching["max_batch_size: ${triton_max_batch_size}"]
        decoupling["decoupled: ${decoupled_mode}"]
        
        subgraph "Key Parameters"
            llm_tokenizer["llm_tokenizer_dir"]
            audio_chunk["audio_chunk_duration"]
            audio_scale["audio_chunk_size_scale_factor"]
            max_audio["max_audio_chunk_duration"]
            overlap["audio_chunk_overlap_duration"]
        end
        
        subgraph "I/O Definition"
            inputs["Inputs:<br>reference_wav<br>reference_wav_len<br>reference_text<br>target_text"]
            outputs["Outputs:<br>waveform"]
        end
    end
```

Sources: [runtime/triton_trtllm/model_repo/spark_tts/config.pbtxt:1-86]()

Key configuration parameters include:

| Parameter | Description |
|-----------|-------------|
| llm_tokenizer_dir | Path to the LLM tokenizer directory |
| audio_chunk_duration | Duration of each audio chunk in seconds (for streaming) |
| max_audio_chunk_duration | Maximum duration of generated audio |
| audio_chunk_size_scale_factor | Scaling factor to estimate token-to-audio length |
| audio_chunk_overlap_duration | Overlap duration between consecutive chunks |
| decoupled_mode | Enable/disable streaming mode |

### TensorRT-LLM Configuration

The TensorRT-LLM model configuration is more complex and contains numerous settings for optimizing the language model inference.

```mermaid
graph TD
    subgraph "tensorrt_llm/config.pbtxt"
        name["name: tensorrt_llm"]
        backend["backend: tensorrtllm"]
        batching["max_batch_size: ${triton_max_batch_size}"]
        
        subgraph "Performance Parameters"
            engine_dir["engine_dir: Path to TensorRT engines"]
            kv_cache["max_tokens_in_paged_kv_cache: 2560"]
            mem_fraction["kv_cache_free_gpu_mem_fraction: 0.5"]
        end
        
        subgraph "I/O Definition"
            inputs["Inputs:<br>input_ids<br>input_lengths<br>request_output_len<br>..."]
            outputs["Outputs:<br>output_ids<br>sequence_length<br>..."]
        end
    end
```

Sources: [runtime/triton_trtllm/model_repo/tensorrt_llm/config.pbtxt:1-858]()

## Setting Up the Triton Server

The setup process involves several stages, from downloading models to configuring and starting the server. The `run.sh` script automates this process with several stages.

```mermaid
flowchart TD
    start["Start"]
    stage0["Stage 0:<br>Download Model"]
    stage1["Stage 1:<br>Convert checkpoint & Build TensorRT engines"]
    stage2["Stage 2:<br>Create model repository"]
    stage3["Stage 3:<br>Start Triton server"]
    stage4["Stage 4:<br>Run benchmark"]
    stage5["Stage 5:<br>Run single inference"]

    start --> stage0
    stage0 --> stage1
    stage1 --> stage2
    stage2 --> stage3
    stage3 --> stage4
    stage4 --> stage5
```

Sources: [runtime/triton_trtllm/run.sh:15-109]()

### Stage 0: Downloading the Model

The script first downloads the Spark-TTS-0.5B model from HuggingFace.

```bash
huggingface-cli download SparkAudio/Spark-TTS-0.5B --local-dir $huggingface_model_local_dir
```

Sources: [runtime/triton_trtllm/run.sh:15-18]()

### Stage 1: Converting and Building TensorRT Engines

Next, the HuggingFace checkpoint is converted to TensorRT-LLM format, and TensorRT engines are built.

```bash
python scripts/convert_checkpoint.py --model_dir $huggingface_model_local_dir/LLM \
                                    --output_dir $trt_weights_dir \
                                    --dtype $trt_dtype

trtllm-build --checkpoint_dir $trt_weights_dir \
            --output_dir $trt_engines_dir \
            --max_batch_size 16 \
            --max_num_tokens 32768 \
            --gemm_plugin $trt_dtype
```

Sources: [runtime/triton_trtllm/run.sh:21-33]()

### Stage 2: Creating the Model Repository

This stage creates the model repository structure and fills in template configuration files with the appropriate values.

```bash
# Create model repository structure
rm -rf $model_repo
mkdir -p $model_repo
cp -r ./model_repo/${spark_tts_dir} $model_repo
cp -r ./model_repo/audio_tokenizer $model_repo
cp -r ./model_repo/tensorrt_llm $model_repo
cp -r ./model_repo/vocoder $model_repo

# Fill configuration templates
python3 scripts/fill_template.py -i ${model_repo}/vocoder/config.pbtxt model_dir:${MODEL_DIR},...
python3 scripts/fill_template.py -i ${model_repo}/audio_tokenizer/config.pbtxt model_dir:${MODEL_DIR},...
python3 scripts/fill_template.py -i ${model_repo}/${spark_tts_dir}/config.pbtxt bls_instance_num:${BLS_INSTANCE_NUM},...
python3 scripts/fill_template.py -i ${model_repo}/tensorrt_llm/config.pbtxt triton_backend:tensorrtllm,...
```

Sources: [runtime/triton_trtllm/run.sh:35-67]()

### Stage 3: Starting the Triton Server

The Triton Inference Server is started with the configured model repository.

```bash
tritonserver --model-repository ${model_repo}
```

Sources: [runtime/triton_trtllm/run.sh:69-72]()

## Deployment Modes

Spark-TTS on Triton supports two main deployment modes: streaming and offline.

```mermaid
graph TD
    subgraph "Deployment Modes"
        streaming["Streaming Mode"]
        offline["Offline Mode"]
    end
    
    subgraph "Streaming Mode Details"
        stream_decoupled["decoupled_mode: True"]
        stream_chunk["Processes audio in chunks"]
        stream_client["Uses gRPC client"]
        stream_progressive["Progressive audio delivery"]
    end
    
    subgraph "Offline Mode Details"
        offline_decoupled["decoupled_mode: False"]
        offline_full["Processes full audio at once"]
        offline_client["Uses HTTP client"]
        offline_complete["Complete audio delivery"]
    end
    
    streaming --> stream_decoupled
    streaming --> stream_chunk
    streaming --> stream_client
    streaming --> stream_progressive
    
    offline --> offline_decoupled
    offline --> offline_full
    offline --> offline_client
    offline --> offline_complete
```

Sources: [runtime/triton_trtllm/run.sh:58-65](), [runtime/triton_trtllm/README.md:50-61]()

### Streaming Mode

Streaming mode enables real-time progressive audio generation, suitable for applications requiring low latency. Key characteristics:

- Uses decoupled mode (`decoupled_mode: True`)
- Processes audio in chunks defined by `audio_chunk_duration`
- Utilizes gRPC for client-server communication
- Provides incremental audio delivery as it's generated
- Configured with overlapping chunks for smooth transitions

### Offline Mode

Offline mode generates the entire audio at once, suitable for batch processing. Key characteristics:

- Uses standard mode (`decoupled_mode: False`)
- Processes the entire input and generates the complete audio
- Utilizes HTTP for client-server communication
- Delivers the audio only after complete generation
- Typically has higher throughput for batch processing

## Running Tests and Benchmarks

After configuring and starting the server, you can run tests and benchmarks to verify functionality and measure performance.

### Single Utterance Test

You can test the server with a single utterance using either streaming or offline mode:

```bash
# Streaming mode test (gRPC)
python client_grpc.py \
    --server-addr localhost \
    --reference-audio ../../example/prompt_audio.wav \
    --reference-text "吃燕窝就选燕之屋，本节目由26年专注高品质燕窝的燕之屋冠名播出。豆奶牛奶换着喝，营养更均衡，本节目由豆本豆豆奶特约播出。" \
    --target-text "身临其境，换新体验。塑造开源语音合成新范式，让智能语音更自然。" \
    --model-name spark_tts \
    --chunk-overlap-duration 0.1 \
    --mode streaming

# Offline mode test (HTTP)
python client_http.py \
    --reference-audio ../../example/prompt_audio.wav \
    --reference-text "吃燕窝就选燕之屋，本节目由26年专注高品质燕窝的燕之屋冠名播出。豆奶牛奶换着喝，营养更均衡，本节目由豆本豆豆奶特约播出。" \
    --target-text "身临其境，换新体验。塑造开源语音合成新范式，让智能语音更自然。" \
    --model-name spark_tts
```

Sources: [runtime/triton_trtllm/run.sh:91-109]()

### Benchmark Testing

For performance evaluation, you can run the benchmark client:

```bash
python3 client_grpc.py \
    --server-addr localhost \
    --model-name spark_tts \
    --num-tasks $num_task \
    --mode $mode \
    --log-dir ./log_concurrent_tasks_${num_task}_${mode}_new
```

Sources: [runtime/triton_trtllm/run.sh:73-89](), [runtime/triton_trtllm/README.md:62-82]()

## Performance Considerations

When deploying Spark-TTS with Triton, several parameters affect performance:

| Parameter | Impact |
|-----------|--------|
| max_batch_size | Higher values increase throughput but may increase latency |
| kv_cache_free_gpu_mem_fraction | Controls memory allocation for key-value cache |
| audio_chunk_duration | Affects streaming latency and smoothness |
| chunk_overlap_duration | Improves transitions between chunks |
| BLS_INSTANCE_NUM | Number of Backend Local Storage instances |

A benchmark on an L20 GPU showed the following performance metrics:

| Mode | Concurrency | Avg Latency | First Chunk Latency (P50) | RTF |
|------|-------------|-------------|---------------------------|-----|
| Offline | 1 | 876.24 ms | - | 0.1362 |
| Offline | 2 | 920.97 ms | - | 0.0737 |
| Offline | 4 | 1611.51 ms | - | 0.0704 |
| Streaming | 1 | 913.28 ms | 210.42 ms | 0.1501 |
| Streaming | 2 | 1009.23 ms | 226.08 ms | 0.0862 |
| Streaming | 4 | 1793.86 ms | 1017.70 ms | 0.0824 |

Sources: [runtime/triton_trtllm/README.md:84-94]()

## Docker Deployment

For production deployment, it's recommended to use the provided Docker configuration. You can start the server using:

```bash
docker compose up
```

Sources: [runtime/triton_trtllm/README.md:3-7]()

For custom deployments, you can create a Docker container with:

```bash
your_mount_dir=/mnt:/mnt
docker run -it --name "spark-tts-server" --gpus all --net host -v $your_mount_dir --shm-size=2g soar97/triton-spark-tts:25.02
```

Sources: [runtime/triton_trtllm/README.md:16-19]()

---

# Page: Client Interfaces

# Client Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/triton_trtllm/Dockerfile.server](runtime/triton_trtllm/Dockerfile.server)
- [runtime/triton_trtllm/README.md](runtime/triton_trtllm/README.md)
- [runtime/triton_trtllm/client_grpc.py](runtime/triton_trtllm/client_grpc.py)
- [runtime/triton_trtllm/client_http.py](runtime/triton_trtllm/client_http.py)

</details>



This page explains how to interact with the Spark-TTS system deployed on Triton Inference Server. It covers the available client protocols (gRPC and HTTP), request/response formats, and provides guidance for both streaming and offline inference modes. For information about setting up the Triton server itself, see [Triton Server Configuration](#6.2.2).

## Client Protocol Options

Spark-TTS supports two client protocols for interacting with the Triton Inference Server:

1. **gRPC** - Supports both streaming and offline inference modes
2. **HTTP** - Supports offline inference mode only

```mermaid
flowchart LR
    subgraph "Client Applications"
        GClient["gRPC Client"]
        HClient["HTTP Client"]
    end

    subgraph "Triton Server"
        TIS["Triton Inference Server"]
        subgraph "Models"
            STTS["spark_tts"]
            ATKNZR["audio_tokenizer"]
            TRTLLM["tensorrt_llm"]
            VCDR["vocoder"]
        end
    end

    GClient -->|"gRPC (port 8001)"| TIS
    HClient -->|"HTTP (port 8000)"| TIS
    
    TIS --> STTS
    STTS --> ATKNZR
    STTS --> TRTLLM
    STTS --> VCDR
```

Sources: [runtime/triton_trtllm/README.md:46-61](), [runtime/triton_trtllm/client_grpc.py:17-42]()

## Protocol Comparison

| Feature | gRPC | HTTP |
|---------|------|------|
| Offline Mode | ✓ | ✓ |
| Streaming Mode | ✓ | ✗ |
| First-chunk Latency Measurement | ✓ | ✗ |
| Implementation File | `client_grpc.py` | `client_http.py` |
| Default Port | 8001 | 8000 |
| Concurrent Requests | Supported | Supported |
| Benchmark Tools | Built-in | None provided |

Sources: [runtime/triton_trtllm/client_grpc.py:245-251](), [runtime/triton_trtllm/client_http.py:26-42]()

## Request Format

Both client protocols use a similar request format with the following inputs:

```mermaid
graph TD
    subgraph "Request Inputs"
        REF_WAV["reference_wav<br>Audio waveform from reference voice"]
        REF_LEN["reference_wav_len<br>Length of reference audio"]
        REF_TXT["reference_text<br>Text of reference audio"]
        TGT_TXT["target_text<br>Text to synthesize"]
    end
    
    subgraph "Request Processing"
        INFER["Inference Request"]
    end
    
    subgraph "Response Output"
        OUT_WAV["waveform<br>Synthesized audio"]
    end
    
    REF_WAV --> INFER
    REF_LEN --> INFER
    REF_TXT --> INFER
    TGT_TXT --> INFER
    
    INFER --> OUT_WAV
```

Sources: [runtime/triton_trtllm/client_grpc.py:276-329](), [runtime/triton_trtllm/client_http.py:83-140]()

## gRPC Client Interface

The gRPC client supports both offline and streaming modes for inference.

### Offline Mode

In offline mode, the client sends a complete request and waits for the full response before processing the result.

```mermaid
sequenceDiagram
    participant Client
    participant TritonServer
    
    Client->>+TritonServer: Send Request(reference_wav, reference_text, target_text)
    Note right of TritonServer: Process entire request
    TritonServer-->>-Client: Return Complete Audio
    Client->>Client: Save/Process Audio
```

Sources: [runtime/triton_trtllm/client_grpc.py:517-562]()

### Streaming Mode

In streaming mode, the server returns audio chunks as they become available, allowing for lower first-chunk latency.

```mermaid
sequenceDiagram
    participant Client
    participant TritonServer
    
    Client->>+TritonServer: Start Stream
    Client->>TritonServer: Send Request(reference_wav, reference_text, target_text)
    Note right of TritonServer: Process begins
    TritonServer-->>Client: Audio Chunk 1
    Note left of Client: Measure first chunk latency
    Note right of TritonServer: Continue processing
    TritonServer-->>Client: Audio Chunk 2
    TritonServer-->>Client: Audio Chunk 3
    TritonServer-->>-Client: Final Chunk + End Signal
    Client->>Client: Reconstruct Audio with Cross-fade
```

Sources: [runtime/triton_trtllm/client_grpc.py:332-430](), [runtime/triton_trtllm/client_grpc.py:433-515]()

## HTTP Client Interface

The HTTP client provides a simpler interface for offline inference only.

```mermaid
sequenceDiagram
    participant Client
    participant TritonServer
    
    Client->>+TritonServer: HTTP POST to /v2/models/spark_tts/infer
    Note right of TritonServer: Process Request
    TritonServer-->>-Client: JSON Response with Audio Data
    Client->>Client: Convert Data to Audio
```

Sources: [runtime/triton_trtllm/client_http.py:141-165]()

## Client Implementation Details

### gRPC Client

The gRPC client is implemented in `client_grpc.py` and supports:

1. **Initialization** - Creates a gRPC client connection to the Triton server
2. **Input Preparation** - Formats audio and text inputs for the server
3. **Inference Request** - Sends the request in streaming or offline mode
4. **Response Processing** - Handles the response (full audio or chunks)
5. **Benchmarking** - Calculates latency and Real-Time Factor (RTF)

For streaming mode, the client:
- Establishes a bidirectional stream with the server
- Processes chunks as they arrive
- Measures first-chunk latency
- Reconstructs audio using cross-fading between chunks

Sources: [runtime/triton_trtllm/client_grpc.py:64-86](), [runtime/triton_trtllm/client_grpc.py:276-329](), [runtime/triton_trtllm/client_grpc.py:332-430]()

### HTTP Client

The HTTP client is implemented in `client_http.py` and is simpler:

1. **Request Preparation** - Formats inputs as JSON
2. **HTTP Request** - Sends a POST request to the server
3. **Response Processing** - Extracts and processes audio data from JSON

Sources: [runtime/triton_trtllm/client_http.py:83-140](), [runtime/triton_trtllm/client_http.py:141-165]()

## Client Usage Examples

### Running a Single Inference Request

For streaming (gRPC) mode:
```bash
bash run.sh 5 5 streaming
```

For offline (HTTP) mode:
```bash
bash run.sh 5 5 offline
```

These commands execute the appropriate client script with predefined example text and prompt audio.

Sources: [runtime/triton_trtllm/README.md:48-61]()

### Benchmarking with Multiple Requests

To run benchmark tests with multiple concurrent requests:

```bash
# Run benchmark in streaming mode
bash run.sh 4 4 streaming

# Run benchmark in offline mode
bash run.sh 4 4 offline
```

You can customize parameters like the number of concurrent tasks:

```bash
python3 client_grpc.py \
    --server-addr localhost \
    --model-name spark_tts \
    --num-tasks 2 \
    --mode streaming \
    --log-dir ./log_concurrent_tasks_2_streaming
```

Sources: [runtime/triton_trtllm/README.md:62-82]()

## Performance Considerations

When choosing between streaming and offline modes, consider these performance aspects:

1. **First-chunk latency** - Streaming mode provides lower first-chunk latency, allowing for faster initial audio playback
2. **Overall latency** - Offline mode may have lower total latency for short utterances
3. **Server load** - Streaming mode requires maintaining active connections, potentially impacting server capacity

Benchmark results from the repository show the following performance on a single L20 GPU:

| Mode | Concurrency | Avg Latency | First Chunk Latency (P50) | RTF |
|------|-------------|-------------|---------------------------|-----|
| Offline | 1 | 876.24 ms | - | 0.1362 |
| Offline | 2 | 920.97 ms | - | 0.0737 |
| Offline | 4 | 1611.51 ms | - | 0.0704 |
| Streaming | 1 | 913.28 ms | 210.42 ms | 0.1501 |
| Streaming | 2 | 1009.23 ms | 226.08 ms | 0.0862 |
| Streaming | 4 | 1793.86 ms | 1017.70 ms | 0.0824 |

Sources: [runtime/triton_trtllm/README.md:84-94]()

## Implementation Notes

### Audio Reconstruction in Streaming Mode

When using streaming mode, the client receives audio in chunks and must reconstruct them with proper cross-fading to avoid audible discontinuities:

```mermaid
graph LR
    subgraph "Audio Chunk Processing"
        C1["Chunk 1"]
        C2["Chunk 2"]
        C3["Chunk 3"]
        
        CF1["Cross-fade 1-2"]
        CF2["Cross-fade 2-3"]
        
        RA["Reconstructed Audio"]
    end
    
    C1 --> CF1
    C2 --> CF1
    
    CF1 --> RA
    
    C2 --> CF2
    C3 --> CF2
    
    CF2 --> RA
```

The `chunk_overlap_duration` parameter (default: 0.1 seconds) controls the amount of overlap between chunks for cross-fading.

Sources: [runtime/triton_trtllm/client_grpc.py:394-415](), [runtime/triton_trtllm/client_grpc.py:252-256]()

### Client Dependencies

Both client implementations require the following Python dependencies:

- `tritonclient` - For gRPC and HTTP communication with Triton
- `numpy` - For array handling
- `soundfile` - For audio file operations

The Docker image includes all necessary dependencies.

Sources: [runtime/triton_trtllm/Dockerfile.server:1-5]()

## Troubleshooting

Common issues when using the client interfaces:

1. **Connection errors** - Check if the Triton server is running and accessible at the specified address and port
2. **Empty audio response** - Ensure the reference audio is properly formatted (16kHz sample rate)
3. **High latency** - Try reducing concurrent requests or check server resource usage
4. **Choppy audio in streaming mode** - Increase the `chunk_overlap_duration` parameter

If experiencing performance issues, the client can generate detailed statistics about request processing:

```bash
# Get detailed performance statistics
python3 client_grpc.py --server-addr localhost --model-name spark_tts --log-dir ./logs
```

This will create files with detailed latency statistics and server performance metrics.

Sources: [runtime/triton_trtllm/client_grpc.py:89-142](), [runtime/triton_trtllm/client_grpc.py:790-818]()

---

# Page: Technical Components

# Technical Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cli/SparkTTS.py](cli/SparkTTS.py)
- [sparktts/models/audio_tokenizer.py](sparktts/models/audio_tokenizer.py)

</details>



This page provides a detailed overview of the core technical components that make up the Spark-TTS system. It covers the main modules, their functionality, and how they interact to enable text-to-speech synthesis with voice cloning and creation capabilities.

For usage interfaces, see [Usage Interfaces](#4). For deployment options, see [Deployment Options](#6).

## Core Components Overview

Spark-TTS is built on a modular architecture with several specialized components working together to transform text into natural-sounding speech. The diagram below illustrates the relationship between these components:

```mermaid
graph TD
    subgraph "Core Components"
        LLM["LLM Module<br>(Qwen2.5-based)"]
        AT["Audio Tokenizer<br>(BiCodecTokenizer)"]
        VC["Vocoder<br>(BiCodec)"]
    end
    
    subgraph "Input Processing"
        TP["Text Processor"]
        AP["Audio Processor"]
    end
    
    subgraph "Input/Output"
        TI["Text Input"]
        PA["Prompt Audio"]
        PT["Prompt Text"]
        VO["Voice Output"]
    end
    
    TI --> TP
    PA --> AP
    PT --> TP
    
    AP --> AT
    AT --> LLM
    TP --> LLM
    
    LLM --> VC
    AT --> VC
    
    VC --> VO
```

Sources: [README.md:34-46](), [cli/SparkTTS.py:26-52]()

## System Components Architecture

The following diagram shows the detailed architecture of the Spark-TTS components and the data flow during inference:

```mermaid
flowchart TD
    subgraph "Input"
        TI["Text Input"]
        PA["Prompt Audio"]
        PT["Prompt Text"]
        VC["Voice Controls<br>(gender, pitch, speed)"]
    end

    subgraph "BiCodecTokenizer"
        W2V["Wav2Vec2Feature<br>Extractor"]
        BC["BiCodec"]
        TOK["tokenize()"]
        DETOK["detokenize()"]
    end

    subgraph "SparkTTS"
        PP["process_prompt()"]
        PPC["process_prompt_control()"]
        INF["inference()"]
        LLM["AutoModelForCausalLM<br>(Qwen2.5)"]
    end

    TI --> PP
    TI --> PPC
    PA --> TOK
    PT --> PP
    VC --> PPC

    TOK --> |"global_tokens"| PP
    TOK --> |"semantic_tokens"| PP

    PP --> |"formatted_prompt"| INF
    PPC --> |"formatted_prompt"| INF

    INF --> LLM
    LLM --> |"generated_tokens"| DETOK
    TOK --> |"global_tokens"| DETOK

    DETOK --> |"waveform"| OUT["Audio Output"]

    PA --> W2V
    W2V --> |"features"| BC
    BC --> TOK
    BC --> DETOK
```

Sources: [sparktts/models/audio_tokenizer.py:29-146](), [cli/SparkTTS.py:53-236]()

## Component Descriptions

### 1. BiCodecTokenizer

The `BiCodecTokenizer` is responsible for converting audio into token representations that can be processed by the language model, and vice versa.

Key functionalities:
- Audio processing and normalization
- Feature extraction using Wav2Vec2
- Tokenization of audio into global and semantic tokens
- Detokenization of tokens back into audio waveforms

```mermaid
classDiagram
    class BiCodecTokenizer {
        model_dir: Path
        device: torch.device
        config: Dict
        model: BiCodec
        processor: Wav2Vec2FeatureExtractor
        feature_extractor: Wav2Vec2Model
        +__init__(model_dir, device)
        +tokenize(audio_path) -> Tuple[torch.Tensor, torch.Tensor]
        +detokenize(global_tokens, semantic_tokens) -> np.array
        +process_audio(wav_path) -> Tuple[np.ndarray, torch.Tensor]
        +extract_wav2vec2_features(wavs) -> torch.Tensor
        +get_ref_clip(wav) -> np.ndarray
    }
```

Sources: [sparktts/models/audio_tokenizer.py:29-146]()

### 2. SparkTTS Core Model

The `SparkTTS` class is the main interface for text-to-speech generation. It coordinates between the text processing, LLM, and audio components.

Key functionalities:
- Text prompt processing for both voice cloning and voice creation
- Integration with the LLM for token generation
- Coordination with the audio tokenizer for conversion to/from audio

```mermaid
classDiagram
    class SparkTTS {
        device: torch.device
        model_dir: Path
        configs: Dict
        sample_rate: int
        tokenizer: AutoTokenizer
        model: AutoModelForCausalLM
        audio_tokenizer: BiCodecTokenizer
        +__init__(model_dir, device)
        +process_prompt(text, prompt_speech_path, prompt_text) -> Tuple[str, torch.Tensor]
        +process_prompt_control(gender, pitch, speed, text) -> str
        +inference(text, prompt_speech_path, prompt_text, gender, pitch, speed, temperature, top_k, top_p) -> torch.Tensor
    }
```

Sources: [cli/SparkTTS.py:27-236]()

### 3. Inference Process Flow

The following diagram illustrates the complete inference process flow, showing how text and audio inputs are processed through the system components to generate speech output:

```mermaid
sequenceDiagram
    participant User
    participant SparkTTS
    participant BiCodecTokenizer
    participant LLM
    participant BiCodec

    User->>SparkTTS: Text + Reference Audio (or Control Parameters)
    
    alt Voice Cloning
        SparkTTS->>BiCodecTokenizer: tokenize(prompt_speech_path)
        BiCodecTokenizer->>BiCodecTokenizer: process_audio()
        BiCodecTokenizer->>BiCodecTokenizer: extract_wav2vec2_features()
        BiCodecTokenizer->>BiCodec: tokenize()
        BiCodec-->>BiCodecTokenizer: global_tokens, semantic_tokens
        BiCodecTokenizer-->>SparkTTS: global_tokens, semantic_tokens
        SparkTTS->>SparkTTS: process_prompt(text, prompt_speech_path, prompt_text)
    else Voice Creation
        SparkTTS->>SparkTTS: process_prompt_control(gender, pitch, speed, text)
    end
    
    SparkTTS->>LLM: generate(prompt)
    LLM-->>SparkTTS: generated_token_ids
    SparkTTS->>SparkTTS: Extract semantic_token_ids
    
    SparkTTS->>BiCodecTokenizer: detokenize(global_tokens, semantic_tokens)
    BiCodecTokenizer->>BiCodec: detokenize()
    BiCodec-->>BiCodecTokenizer: wav_rec
    BiCodecTokenizer-->>SparkTTS: wav
    SparkTTS-->>User: Generated Speech
```

Sources: [cli/SparkTTS.py:158-236](), [sparktts/models/audio_tokenizer.py:119-146]()

## Data Flow During TTS Generation

The table below outlines the key data transformations that occur during the TTS process:

| Stage | Input | Transformation | Output | Component |
|-------|-------|---------------|--------|-----------|
| 1 | Reference Audio | Audio processing | Normalized audio waveform | BiCodecTokenizer |
| 2 | Normalized audio | Feature extraction | Wav2Vec2 features | BiCodecTokenizer |
| 3 | Wav2Vec2 features | Tokenization | Global & semantic tokens | BiCodec |
| 4 | Text + Tokens | Text & token formatting | Formatted prompt | SparkTTS |
| 5 | Formatted prompt | Token generation | Generated semantic tokens | LLM |
| 6 | Global & semantic tokens | Detokenization | Audio waveform | BiCodec |

Sources: [cli/SparkTTS.py:158-236](), [sparktts/models/audio_tokenizer.py:101-146]()

## Component Relationships

### Relationship to Child Components

This page provides an overview of the technical components. For detailed information on specific components, refer to:

- [Audio Tokenizer](#7.1) - In-depth explanation of the BiCodecTokenizer 
- [Vocoder](#7.2) - Technical details on the BiCodec vocoder
- [TensorRT-LLM Integration](#7.3) - Information on TensorRT-LLM optimizations

### Integration with Deployment Options

The technical components described here can be deployed in different configurations:

```mermaid
graph TD
    subgraph "Technical Components"
        LLM["LLM<br>(AutoModelForCausalLM)"]
        AT["Audio Tokenizer<br>(BiCodecTokenizer)"]
        VC["Vocoder<br>(BiCodec)"]
    end
    
    subgraph "Local Deployment"
        CLI["CLI Interface<br>(cli/inference.py)"]
        WUI["Web UI<br>(webui.py)"]
    end
    
    subgraph "Triton Deployment"
        TIS["Triton Inference Server"]
        TRTLLM["TensorRT-LLM"]
    end
    
    CLI --- LLM
    CLI --- AT
    CLI --- VC
    
    WUI --- LLM
    WUI --- AT
    WUI --- VC
    
    TIS --- TRTLLM
    TRTLLM --- LLM
    TIS --- AT
    TIS --- VC
```

Sources: [README.md:148-160]()

## Technical Specifications

| Component | Implementation | Key Dependencies | Input | Output |
|-----------|---------------|------------------|-------|--------|
| LLM | AutoModelForCausalLM based on Qwen2.5 | transformers | Text prompt, tokens | Generated tokens |
| Audio Tokenizer | BiCodecTokenizer | Wav2Vec2, BiCodec | Audio waveform | Global & semantic tokens |
| Vocoder | BiCodec | - | Global & semantic tokens | Audio waveform |
| Text Processor | Integrated in SparkTTS | - | Text, control parameters | Formatted prompt |

Sources: [sparktts/models/audio_tokenizer.py:29-51](), [cli/SparkTTS.py:27-52]()

---

# Page: Audio Tokenizer

# Audio Tokenizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/triton_trtllm/model_repo/audio_tokenizer/1/model.py](runtime/triton_trtllm/model_repo/audio_tokenizer/1/model.py)
- [runtime/triton_trtllm/model_repo/audio_tokenizer/config.pbtxt](runtime/triton_trtllm/model_repo/audio_tokenizer/config.pbtxt)
- [sparktts/models/audio_tokenizer.py](sparktts/models/audio_tokenizer.py)

</details>



## Purpose and Scope

This document describes the Audio Tokenizer component of the Spark-TTS system, specifically the BiCodecTokenizer implementation. The Audio Tokenizer is responsible for converting audio waveforms into discrete tokens that can be processed by the large language model (LLM), as well as converting generated tokens back into audio. This component is essential for voice cloning functionality, as it extracts the necessary features from reference audio samples.

For information about the vocoder component which works closely with the Audio Tokenizer, see [Vocoder](#7.2).

## Overview

The Audio Tokenizer serves as the bridge between the raw audio domain and the discrete token space that LLMs can process. It performs two primary functions:

1. **Tokenization**: Converting audio waveforms into two types of tokens:
   - **Global tokens**: Represent speaker characteristics and global audio properties
   - **Semantic tokens**: Represent the semantic content of the speech

2. **Detokenization**: Converting tokens back into audio waveforms (though this functionality overlaps with the Vocoder component)

```mermaid
flowchart LR
    subgraph "Audio Domain"
        A["Reference Audio Waveform"]
    end

    subgraph "BiCodecTokenizer"
        B["Feature Extraction 
        (Wav2Vec2)"]
        C["BiCodec Model"]
    end

    subgraph "Token Domain"
        D["Global Tokens
        (Speaker Identity)"]
        E["Semantic Tokens
        (Speech Content)"]
    end

    A --> B
    B --> C
    C --> D
    C --> E
```

Sources: [sparktts/models/audio_tokenizer.py:29-147]()

## Architecture

The Audio Tokenizer is implemented as the `BiCodecTokenizer` class, which wraps two primary models:

1. **BiCodec**: A neural codec model that performs the actual tokenization
2. **Wav2Vec2**: A pre-trained feature extractor that converts audio into meaningful representations

```mermaid
classDiagram
    class BiCodecTokenizer {
        +model_dir: Path
        +device: torch.device
        +config: Dict
        +model: BiCodec
        +processor: Wav2Vec2FeatureExtractor
        +feature_extractor: Wav2Vec2Model
        +tokenize(audio_path): Tuple[Tensor, Tensor]
        +tokenize_batch(batch): Tuple[Tensor, Tensor]
        +detokenize(global_tokens, semantic_tokens): np.array
        +process_audio(wav_path): Tuple[np.ndarray, Tensor]
        +extract_wav2vec2_features(wavs): Tensor
        +get_ref_clip(wav): np.ndarray
    }

    class BiCodec {
        +tokenize(batch): Tuple[Tensor, Tensor]
        +detokenize(semantic_tokens, global_tokens): Tensor
    }

    BiCodecTokenizer --> BiCodec : uses
    BiCodecTokenizer --> "Wav2Vec2FeatureExtractor" : uses
    BiCodecTokenizer --> "Wav2Vec2Model" : uses
```

Sources: [sparktts/models/audio_tokenizer.py:29-47](), [sparktts/models/audio_tokenizer.py:101-146]()

## Core Functionality

### Initialization

The BiCodecTokenizer is initialized with a model directory that contains:
- The BiCodec model checkpoint
- The Wav2Vec2 feature extractor and model
- Configuration parameters

```python
tokenizer = BiCodecTokenizer(
    model_dir="pretrained_models/Spark-TTS-0.5B",
    device=torch.device("cuda" if torch.cuda.is_available() else "cpu")
)
```

Sources: [sparktts/models/audio_tokenizer.py:32-42](), [sparktts/models/audio_tokenizer.py:44-56]()

### Audio Processing

When processing reference audio for voice cloning, the tokenizer:

1. Loads and normalizes the audio file
2. Extracts a fixed-duration reference clip (default: 6 seconds)
3. Ensures sufficient audio data by repeating if the sample is too short

```mermaid
flowchart TD
    A["Load Audio File"] --> B["Volume Normalization"]
    B --> C["Extract Reference Clip"]
    C --> D{"Sufficient Length?"}
    D -->|No| E["Repeat Audio"]
    E --> F["Truncate to Required Length"]
    D -->|Yes| F
    F --> G["Convert to Tensor"]
```

Sources: [sparktts/models/audio_tokenizer.py:57-83](), [runtime/triton_trtllm/model_repo/audio_tokenizer/1/model.py:59-84]()

### Feature Extraction

The tokenizer uses Wav2Vec2 to extract meaningful features from the audio:

1. Processes the audio through the Wav2Vec2 feature extractor
2. Extracts hidden states from multiple layers (specifically layers 11, 14, and 16)
3. Combines these features to create a rich representation of the audio

This feature extraction is crucial for capturing both the semantic content and speaker characteristics from the audio.

Sources: [sparktts/models/audio_tokenizer.py:85-99]()

### Tokenization

The tokenization process converts the extracted features into two types of tokens:

1. **Global Tokens**: Fixed-length tokens that capture speaker identity, prosody, and other global characteristics
2. **Semantic Tokens**: Variable-length tokens that represent the semantic content of the speech

```mermaid
flowchart LR
    A["Audio Input"] --> B["Process Audio"]
    B --> C["Extract Wav2Vec2 Features"]
    C --> D["BiCodec Tokenization"]
    D --> E["Global Tokens"]
    D --> F["Semantic Tokens"]
```

Sources: [sparktts/models/audio_tokenizer.py:101-130]()

### Detokenization

The detokenization process converts tokens back into audio waveforms:

1. Converts global and semantic tokens into internal representations
2. Uses the BiCodec model to synthesize a waveform from these tokens
3. Returns the synthesized audio as a numpy array

Sources: [sparktts/models/audio_tokenizer.py:132-146]()

## Triton Inference Server Integration

The Audio Tokenizer is also implemented as a model for Triton Inference Server, enabling high-performance inference in production environments.

### Configuration

The Triton model configuration defines:

1. **Inputs**:
   - `reference_wav`: The input audio waveform (float32)
   - `reference_wav_len`: The length of the input audio (int32)

2. **Outputs**:
   - `global_tokens`: The extracted global tokens (int32)
   - `semantic_tokens`: The extracted semantic tokens (int32)

3. **Parameters**:
   - `model_dir`: Path to the model directory

```mermaid
flowchart LR
    subgraph "Triton Inference Server"
        subgraph "audio_tokenizer Model"
            A["TritonPythonModel"]
            B["BiCodecTokenizer"]
        end
    end

    C["Client Request
    (reference_wav,
    reference_wav_len)"] --> A
    A --> B
    B --> D["Tokenization"]
    D --> E["Response
    (global_tokens,
    semantic_tokens)"]
```

Sources: [runtime/triton_trtllm/model_repo/audio_tokenizer/config.pbtxt:15-58](), [runtime/triton_trtllm/model_repo/audio_tokenizer/1/model.py:37-137]()

### Execution Flow

When deployed in Triton, the Audio Tokenizer:

1. Receives batched requests containing reference audio
2. Extracts reference clips from each audio sample
3. Processes the clips through the BiCodecTokenizer
4. Returns the global and semantic tokens for each request

The implementation supports dynamic batching for improved throughput.

Sources: [runtime/triton_trtllm/model_repo/audio_tokenizer/1/model.py:86-137](), [runtime/triton_trtllm/model_repo/audio_tokenizer/config.pbtxt:17-20]()

## Usage in the Spark-TTS System

The Audio Tokenizer plays a critical role in the Spark-TTS inference process:

```mermaid
flowchart TD
    A["User Input
    (Reference Audio)"] --> B["Audio Tokenizer"]
    
    B --> C["Global Tokens"]
    B --> D["Semantic Tokens"]
    
    C --> E["LLM
    (Qwen2.5-based)"]
    D --> E
    
    E --> F["Generated Tokens"]
    
    F --> G["Vocoder"]
    C --> G
    
    G --> H["Generated Audio"]
```

In this flow:
1. User provides reference audio for voice cloning
2. Audio Tokenizer extracts global and semantic tokens
3. LLM uses these tokens as conditioning to generate new tokens for the target text
4. Vocoder converts the generated tokens and global tokens into the final audio

Sources: [sparktts/models/audio_tokenizer.py:29-147]()

## Technical Specifications

| Property | Value | Description |
|----------|-------|-------------|
| Input Format | WAV files | Audio files to be tokenized |
| Sample Rate | 16000 Hz | Required sample rate for processing |
| Reference Duration | 6 seconds | Default duration for reference clips |
| Global Token Dimension | Varies by model | Dimension of global token vectors |
| Output Format | Tensor pairs | Global and semantic token tensors |

Sources: [runtime/triton_trtllm/model_repo/audio_tokenizer/1/model.py:68-70](), [sparktts/models/audio_tokenizer.py:57-70]()

---

# Page: Vocoder

# Vocoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/SparkTTS.py](cli/SparkTTS.py)
- [runtime/triton_trtllm/model_repo/vocoder/1/model.py](runtime/triton_trtllm/model_repo/vocoder/1/model.py)
- [runtime/triton_trtllm/model_repo/vocoder/config.pbtxt](runtime/triton_trtllm/model_repo/vocoder/config.pbtxt)

</details>



This document provides technical details about the vocoder component in the Spark-TTS system, which is responsible for generating audio waveforms from tokenized representations. The vocoder is a critical final stage in the speech synthesis pipeline, converting semantic and global tokens produced by the LLM into audible speech. For information about the audio tokenization process that precedes vocoding, see [Audio Tokenizer](#7.1).

## Overview

The vocoder in Spark-TTS is implemented using the BiCodec model. It takes tokenized representations of speech (semantic tokens and global tokens) and synthesizes them into high-quality audio waveforms.

```mermaid
flowchart LR
    subgraph "Vocoder Process"
        direction LR
        GT["Global Tokens"] --> BiCodec
        ST["Semantic Tokens"] --> BiCodec
        BiCodec --> WAV["Audio Waveform"]
    end
    
    style GT stroke-width:2px
    style ST stroke-width:2px
    style BiCodec stroke-width:2px
    style WAV stroke-width:2px
```

Sources: [runtime/triton_trtllm/model_repo/vocoder/1/model.py:96-97](), [cli/SparkTTS.py:231-234]()

## Technical Architecture

The vocoder component is based on the BiCodec architecture. In the Spark-TTS pipeline, the vocoder is specifically using the decoder portion of the BiCodec model, with the encoder and postnet components removed since the encoding is handled separately by the audio tokenizer.

### Input and Output Specifications

The vocoder accepts two types of input tokens:

1. **Global Tokens**: Represent voice characteristics and global properties of the speech
2. **Semantic Tokens**: Represent the content and phonetic information of the speech

The output is an audio waveform tensor that can be directly rendered as audio.

```mermaid
classDiagram
    class VocoderInputOutput {
        Inputs
        +global_tokens INT32[-1]
        +semantic_tokens INT32[-1]
        Outputs
        +waveform FP32[-1]
    }
```

Sources: [runtime/triton_trtllm/model_repo/vocoder/config.pbtxt:28-46]()

## Implementation in Triton Inference Server

When deployed in the Triton Inference Server, the vocoder is implemented as a Python backend model using the following architecture:

```mermaid
flowchart TD
    subgraph "TritonPythonModel"
        direction TB
        
        INIT["initialize()"]
        EXEC["execute()"]
        
        INIT --> |"Load BiCodec"| VOCODER["BiCodec Model"]
        EXEC --> |"Process Requests"| TOKENS["Extract Global & Semantic Tokens"]
        TOKENS --> |"Pass to Vocoder"| DETOKENIZE["vocoder.detokenize()"]
        DETOKENIZE --> |"Generate"| WAV["Audio Waveforms"]
    end
```

Sources: [runtime/triton_trtllm/model_repo/vocoder/1/model.py:43-106]()

The `TritonPythonModel` class handles initialization and execution:

1. **Initialization**: Loads the BiCodec model from a checkpoint and removes unnecessary components
2. **Execution**: Processes batched requests containing global and semantic tokens to generate audio waveforms

### Key Implementation Details

During initialization, the vocoder loads the BiCodec model and prepares it for inference:

```
self.vocoder = BiCodec.load_from_checkpoint(f"{model_dir}/BiCodec")
del self.vocoder.encoder, self.vocoder.postnet
self.vocoder.eval().to(self.device)
```

Sources: [runtime/triton_trtllm/model_repo/vocoder/1/model.py:65-67]()

The core synthesis function is the `detokenize` method, which takes semantic tokens and global tokens as input and produces audio waveforms:

```
wavs = self.vocoder.detokenize(semantic_tokens, global_tokens.unsqueeze(1))
```

Sources: [runtime/triton_trtllm/model_repo/vocoder/1/model.py:97]()

## Integration in the SparkTTS Pipeline

The vocoder is tightly integrated with the overall SparkTTS inference pipeline. In local deployment, it's used as follows:

```mermaid
flowchart LR
    subgraph "SparkTTS Inference"
        direction LR
        INPUT["Text Input"] --> MODEL["LLM Model"]
        MODEL --> TOKENS["Generated Tokens"]
        TOKENS --> EXTRACT["Extract Semantic Tokens"]
        PROMPT["Prompt Audio"] --> TOKENIZER["Audio Tokenizer"] --> GLOBAL["Global Tokens"]
        EXTRACT & GLOBAL --> VOCODER["audio_tokenizer.detokenize()"]
        VOCODER --> WAV["Audio Waveform"]
    end
```

Sources: [cli/SparkTTS.py:157-236]()

The key integration point is in the `inference` method of the `SparkTTS` class, which:

1. Processes text input through the LLM
2. Extracts semantic tokens from the LLM output
3. Either uses global tokens from a prompt audio or extracts them from the LLM output
4. Calls the vocoder (via `audio_tokenizer.detokenize()`) to generate audio

```python
wav = self.audio_tokenizer.detokenize(
    global_token_ids.to(self.device).squeeze(0),
    pred_semantic_ids.to(self.device),
)
```

Sources: [cli/SparkTTS.py:231-234]()

## Deployment Options

The vocoder component can be deployed in two primary ways:

1. **Local Deployment**: Used directly within the SparkTTS class for local inference
2. **Triton Inference Server**: Deployed as a separate model service in Triton

```mermaid
flowchart TB
    subgraph "Deployment Options"
        direction TB
        
        subgraph "Local Deployment"
            SPARKTTS["SparkTTS Class"] --> AT_LOCAL["BiCodecTokenizer"]
            AT_LOCAL --> |"detokenize()"| VOCODER_LOCAL["BiCodec Vocoder"]
        end
        
        subgraph "Triton Server Deployment"
            TRITON["Triton Server"] --> VOCODER_MODEL["vocoder Model"]
            VOCODER_MODEL --> |"TritonPythonModel"| BICODEC["BiCodec Vocoder"]
        end
    end
```

Sources: [cli/SparkTTS.py:50-51](), [runtime/triton_trtllm/model_repo/vocoder/1/model.py:65-67]()

## Summary

The vocoder is a critical component in the Spark-TTS system, responsible for the final conversion of tokenized representations into audible speech. Implemented using the BiCodec architecture, it works with both global and semantic tokens to produce high-quality audio waveforms. The component is designed to be flexible, supporting both local deployment and server-based deployment through Triton Inference Server.

---

# Page: TensorRT-LLM Integration

# TensorRT-LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/triton_trtllm/README.md](runtime/triton_trtllm/README.md)
- [runtime/triton_trtllm/model_repo/tensorrt_llm/1/.gitkeep](runtime/triton_trtllm/model_repo/tensorrt_llm/1/.gitkeep)
- [runtime/triton_trtllm/model_repo/tensorrt_llm/config.pbtxt](runtime/triton_trtllm/model_repo/tensorrt_llm/config.pbtxt)
- [runtime/triton_trtllm/run.sh](runtime/triton_trtllm/run.sh)

</details>



## Purpose and Overview

This document explains how TensorRT-LLM is integrated into the Spark-TTS system to optimize inference performance of the language model component. TensorRT-LLM enables high-performance, production-grade deployment of the Qwen2.5-based LLM used in Spark-TTS through the Triton Inference Server.

This page focuses specifically on the technical aspects of using TensorRT-LLM for model optimization and deployment. For general information about Triton Inference Server deployment, see [Triton Inference Server](#6.2).

Sources: [runtime/triton_trtllm/README.md:1-3]()

## TensorRT-LLM in the Spark-TTS Architecture

TensorRT-LLM serves as the optimization layer for the Spark-TTS language model, enabling efficient inference in production environments. The following diagram shows where TensorRT-LLM fits in the overall architecture:

```mermaid
flowchart TB
    subgraph "Spark-TTS Components"
        direction TB
        subgraph "Model Components"
            AudioTok["BiCodecTokenizer<br>Audio Tokenizer"]
            LLM["LLM (Qwen2.5)"]
            Vocoder["BiCodec<br>Vocoder"]
        end
        
        subgraph "Optimization Layer"
            TRT_LLM["TensorRT-LLM<br>Optimization"]
        end
        
        subgraph "Deployment"
            Triton["Triton Inference Server"]
            Docker["Docker Container"]
        end
    end
    
    AudioTok --> LLM
    LLM --> TRT_LLM
    TRT_LLM --> Triton
    Docker --> Triton
    
    AudioTok -.-> Triton
    Vocoder -.-> Triton

    Client["gRPC/HTTP Client"] --> Triton
    Triton --> Response["Generated Audio"]
```

Sources: [runtime/triton_trtllm/README.md:1-20]()

## Model Conversion and Engine Building Process

The process of integrating TensorRT-LLM involves converting the Hugging Face model to TensorRT format and building optimized engines. This conversion pipeline is automated in the `run.sh` script:

```mermaid
flowchart LR
    HF["HuggingFace<br>Spark-TTS-0.5B<br>Model"]
    TRT_Weights["TensorRT-LLM<br>Weights"]
    TRT_Engines["TensorRT<br>Engines"]
    Triton_Repo["Triton<br>Model Repository"]
    
    HF -->|"convert_checkpoint.py"| TRT_Weights
    TRT_Weights -->|"trtllm-build"| TRT_Engines
    TRT_Engines -->|"Stage 2<br>Configuration"| Triton_Repo
    Triton_Repo -->|"tritonserver"| Deployed["Deployed<br>Service"]
```

Sources: [runtime/triton_trtllm/run.sh:21-33]()

### Conversion Steps

1. **Download Model**: The Spark-TTS-0.5B model is downloaded from HuggingFace (Stage 0)
   ```bash
   huggingface-cli download SparkAudio/Spark-TTS-0.5B --local-dir $huggingface_model_local_dir
   ```

2. **Convert Checkpoint**: The HuggingFace model is converted to TensorRT-LLM format (Stage 1)
   ```bash
   python scripts/convert_checkpoint.py --model_dir $huggingface_model_local_dir/LLM \
                             --output_dir $trt_weights_dir \
                             --dtype $trt_dtype
   ```

3. **Build TensorRT Engines**: Optimized TensorRT engines are built from the weights (Stage 1)
   ```bash
   trtllm-build --checkpoint_dir $trt_weights_dir \
               --output_dir $trt_engines_dir \
               --max_batch_size 16 \
               --max_num_tokens 32768 \
               --gemm_plugin $trt_dtype
   ```

4. **Create Model Repository**: A Triton model repository is created with necessary model configurations (Stage 2)

Sources: [runtime/triton_trtllm/run.sh:15-33](), [runtime/triton_trtllm/run.sh:35-67]()

## Triton Server Configuration

The Triton server uses a model repository structure that includes multiple components working together:

```mermaid
flowchart TB
    subgraph "Triton Model Repository"
        SparkTTS["spark_tts<br>Ensemble Model"]
        AudioTok["audio_tokenizer<br>Model"]
        TRT_LLM["tensorrt_llm<br>Model"]
        Vocoder["vocoder<br>Model"]
    end
    
    Client["Client"] --> SparkTTS
    SparkTTS --> AudioTok
    AudioTok --> SparkTTS
    SparkTTS --> TRT_LLM
    TRT_LLM --> SparkTTS
    SparkTTS --> Vocoder
    Vocoder --> SparkTTS
    SparkTTS --> Client
```

Sources: [runtime/triton_trtllm/run.sh:35-45]()

### TensorRT-LLM Model Configuration

The TensorRT-LLM model in Triton is configured through the `config.pbtxt` file, which defines:

1. Inputs and outputs of the model
2. Dynamic batching parameters
3. Memory management settings
4. Performance optimization settings

Key configuration parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `max_batch_size` | Maximum batch size for inference | 16 |
| `max_num_tokens` | Maximum number of tokens to process | 32768 |
| `max_tokens_in_paged_kv_cache` | Max tokens in KV cache | 2560 |
| `kv_cache_free_gpu_mem_fraction` | GPU memory fraction for KV cache | 0.5 |
| `decoupled_mode` | Enable streaming mode | True/False based on service type |
| `batching_strategy` | Strategy for batching requests | inflight_fused_batching |

Sources: [runtime/triton_trtllm/run.sh:64-65](), [runtime/triton_trtllm/model_repo/tensorrt_llm/config.pbtxt:27-45]()

## Deployment Modes

TensorRT-LLM with Triton supports two main deployment modes:

### Offline Mode

```mermaid
sequenceDiagram
    participant Client
    participant Triton as "Triton Inference Server"
    participant TRT_LLM as "TensorRT-LLM"
    
    Client->>Triton: HTTP Request
    Triton->>TRT_LLM: Process Request
    TRT_LLM->>Triton: Complete Processing
    Triton->>Client: Full Response
```

### Streaming Mode

```mermaid
sequenceDiagram
    participant Client
    participant Triton as "Triton Inference Server"
    participant TRT_LLM as "TensorRT-LLM"
    
    Client->>Triton: gRPC Request
    Triton->>TRT_LLM: Start Processing
    loop Streaming
        TRT_LLM->>Triton: Audio Chunk
        Triton->>Client: Stream Audio Chunk
    end
    TRT_LLM->>Triton: Final Chunk
    Triton->>Client: Complete Response
```

Sources: [runtime/triton_trtllm/run.sh:58-63](), [runtime/triton_trtllm/README.md:49-61]()

## Performance Considerations

TensorRT-LLM optimization provides significant performance improvements for Spark-TTS. Key performance parameters include:

1. **Data Type**: The model can be optimized using different precision types:
   ```bash
   trt_dtype=bfloat16  # Can be float16, float32, or bfloat16
   ```

2. **Batch Size**: Configurable for throughput optimization:
   ```bash
   max_batch_size=16
   ```

3. **Memory Management**:
   - KV cache memory allocation
   - GPU memory fraction settings

4. **Benchmarking Results**:

| Mode | Concurrency | Avg Latency | First Chunk Latency (P50) | RTF |
|------|-------------|-------------|---------------------------|-----|
| Offline | 1 | 876.24 ms | - | 0.1362 |
| Offline | 2 | 920.97 ms | - | 0.0737 |
| Offline | 4 | 1611.51 ms | - | 0.0704 |
| Streaming | 1 | 913.28 ms | 210.42 ms | 0.1501 |
| Streaming | 2 | 1009.23 ms | 226.08 ms | 0.0862 |
| Streaming | 4 | 1793.86 ms | 1017.70 ms | 0.0824 |

Sources: [runtime/triton_trtllm/run.sh:8-10](), [runtime/triton_trtllm/README.md:84-94]()

## Quick Start and Deployment

The easiest way to deploy the TensorRT-LLM optimized Spark-TTS is using Docker:

1. **Launch with Docker Compose**:
   ```bash
   docker compose up
   ```

2. **Create Docker Container Manually**:
   ```bash
   your_mount_dir=/mnt:/mnt
   docker run -it --name "spark-tts-server" --gpus all --net host -v $your_mount_dir --shm-size=2g soar97/triton-spark-tts:25.02
   ```

3. **Manual Setup Using run.sh**:
   ```bash
   # Download model, convert to TensorRT, and start server
   bash run.sh 0 3
   
   # Run client in streaming mode
   bash run.sh 5 5 streaming
   
   # Run client in offline mode
   bash run.sh 5 5 offline
   ```

Sources: [runtime/triton_trtllm/README.md:3-19](), [runtime/triton_trtllm/README.md:39-45]()

## Client Interaction

Once deployed, clients can interact with the TensorRT-LLM optimized Spark-TTS service:

```mermaid
flowchart LR
    subgraph "Client Options"
        GRPC["gRPC Client<br>client_grpc.py"]
        HTTP["HTTP Client<br>client_http.py"]
    end
    
    subgraph "Server"
        Triton["Triton Server<br>with TensorRT-LLM"]
    end
    
    GRPC -->|"Streaming Mode"| Triton
    HTTP -->|"Offline Mode"| Triton
```

### Client Examples

- **Streaming gRPC Client**:
  ```bash
  python client_grpc.py \
      --server-addr localhost \
      --reference-audio ../../example/prompt_audio.wav \
      --reference-text "吃燕窝就选燕之屋，本节目由26年专注高品质燕窝的燕之屋冠名播出。豆奶牛奶换着喝，营养更均衡，本节目由豆本豆豆奶特约播出。" \
      --target-text "身临其境，换新体验。塑造开源语音合成新范式，让智能语音更自然。" \
      --model-name spark_tts \
      --chunk-overlap-duration 0.1 \
      --mode streaming
  ```

- **Offline HTTP Client**:
  ```bash
  python client_http.py \
      --reference-audio ../../example/prompt_audio.wav \
      --reference-text "吃燕窝就选燕之屋，本节目由26年专注高品质燕窝的燕之屋冠名播出。豆奶牛奶换着喝，营养更均衡，本节目由豆本豆豆奶特约播出。" \
      --target-text "身临其境，换新体验。塑造开源语音合成新范式，让智能语音更自然。" \
      --model-name spark_tts
  ```

Sources: [runtime/triton_trtllm/run.sh:93-108](), [runtime/triton_trtllm/README.md:48-61]()

## Benchmarking

The integration includes tools for benchmarking performance:

1. **Running the benchmark client**:
   ```bash
   bash run.sh 4 4 [streaming|offline]
   ```

2. **Custom benchmark parameters**:
   ```bash
   python client_grpc.py \
       --server-addr localhost \
       --model-name spark_tts \
       --num-tasks 2 \
       --mode [streaming|offline] \
       --log-dir ./log_concurrent_tasks_2_streaming_new
   ```

The benchmark results help in tuning the configuration parameters for optimal performance based on specific deployment requirements.

Sources: [runtime/triton_trtllm/run.sh:73-89](), [runtime/triton_trtllm/README.md:62-82]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [runtime/triton_trtllm/README.md](runtime/triton_trtllm/README.md)
- [runtime/triton_trtllm/run.sh](runtime/triton_trtllm/run.sh)

</details>



This document provides guidance on optimizing the performance of Spark-TTS across different deployment scenarios. Understanding these optimization techniques is essential for achieving the best balance between speech quality, inference speed, and resource utilization in your specific use case.

For detailed information about deployment options themselves, please refer to [Deployment Options](#6) and [Triton Inference Server](#6.2).

## Performance Metrics

When evaluating and optimizing Spark-TTS, several key metrics should be considered:

| Metric | Description | Importance |
|--------|-------------|------------|
| **Latency** | Time taken to process a request and generate audio | Critical for interactive applications |
| **Real-Time Factor (RTF)** | Ratio of processing time to audio duration (lower is better) | Indicates overall system efficiency |
| **First Chunk Latency** | Time until first audio chunk is delivered (streaming mode) | Affects perceived responsiveness |
| **Throughput** | Number of requests processed per unit time | Important for batch processing |
| **Memory Usage** | GPU/CPU memory consumed during inference | Limits concurrent processing capacity |

Sources: [README.md:147-156](), [runtime/triton_trtllm/README.md:84-94]()

## Deployment Performance Comparison

Spark-TTS offers two primary deployment approaches with different performance characteristics:

### Local Inference vs. Triton Server Deployment

```mermaid
flowchart LR
    subgraph "Local Inference"
        PyTorch["PyTorch\nDirect Inference"]
        LocalCPU["CPU Processing"]
        LocalGPU["Single GPU\nAcceleration"]
    end
    
    subgraph "Triton Server Deployment"
        TrtLLM["TensorRT-LLM\nOptimization"]
        ConcReq["Concurrent\nRequest Handling"]
        BatchProc["Optimized\nBatch Processing"]
        StreamOpt["Streaming\nOptimizations"]
    end
    
    Performance["Performance\nMetrics"] --- LocalPerf["Local Performance\n• Simple setup\n• Good for development\n• Limited concurrency\n• No specialized optimizations"]
    Performance --- TritonPerf["Triton Performance\n• Higher throughput\n• Lower latency\n• Better resource utilization\n• Production-ready"]
    
    PyTorch --- LocalPerf
    LocalCPU --- LocalPerf
    LocalGPU --- LocalPerf
    
    TrtLLM --- TritonPerf
    ConcReq --- TritonPerf
    BatchProc --- TritonPerf
    StreamOpt --- TritonPerf
```

Sources: [README.md:146-157](), [runtime/triton_trtllm/README.md:87-94]()

## Triton Server Performance Optimization

The Triton Inference Server deployment offers the best performance for production environments by leveraging TensorRT-LLM optimizations.

### TensorRT-LLM Optimization Pipeline

```mermaid
flowchart TD
    subgraph "Model Preparation"
        HF["HuggingFace\nCheckpoint"] -->|"convert_checkpoint.py"| TRT["TensorRT-LLM\nWeights"]
        TRT -->|"trtllm-build"| Engine["Optimized\nTensorRT Engines"]
    end
    
    subgraph "Triton Model Repository"
        AudioTok["audio_tokenizer\nmodel"]
        TensorRTLLM["tensorrt_llm\nmodel"]
        Vocoder["vocoder\nmodel"]
        SparkTTS["spark_tts\nmodel"]
    end
    
    Engine --> TensorRTLLM
    SparkTTS --> AudioTok
    SparkTTS --> TensorRTLLM
    SparkTTS --> Vocoder
    
    subgraph "Key Optimizations"
        Precision["Model Precision\n(bfloat16/fp16/fp32)"]
        BatchSize["Batch Size\nConfiguration"]
        Tokens["Token Sequence\nLength"]
        Instances["Backend\nInstances"]
    end
    
    Precision --> Engine
    BatchSize --> Engine
    Tokens --> Engine
    Instances --> SparkTTS
```

Sources: [runtime/triton_trtllm/run.sh:22-32](), [runtime/triton_trtllm/README.md:31-45]()

### Key Performance Parameters

The following parameters significantly impact the performance of Spark-TTS when deployed with Triton:

#### Model Precision

Model precision affects both performance and memory usage:

| Precision | Performance | Memory Usage | Quality Impact |
|-----------|-------------|--------------|---------------|
| FP32 | Baseline | Highest | Reference quality |
| FP16 | 2-3x faster | ~50% less | Minor quality reduction |
| BFloat16 | 2-3x faster | ~50% less | Best speed/quality balance |

To configure precision when building TensorRT engines:

```
trt_dtype=bfloat16  # Options: bfloat16, fp16, fp32
```

Sources: [runtime/triton_trtllm/run.sh:9-10](), [runtime/triton_trtllm/run.sh:23-32]()

#### Batch Processing and Concurrency

Batch processing and concurrency settings directly impact throughput and latency:

| Concurrency | Average Latency | RTF | Use Case |
|-------------|-----------------|-----|----------|
| 1 | 876.24 ms | 0.1362 | Low latency priority |
| 2 | 920.97 ms | 0.0737 | Balanced performance |
| 4 | 1611.51 ms | 0.0704 | High throughput priority |

Key configuration parameters:

```
MAX_BATCH_SIZE=16               # Maximum batch size for model
BLS_INSTANCE_NUM=4              # Number of backend instances
MAX_QUEUE_DELAY_MICROSECONDS=0  # Queue delay for request batching
```

Sources: [runtime/triton_trtllm/run.sh:30-32](), [runtime/triton_trtllm/run.sh:50-51](), [runtime/triton_trtllm/README.md:87-92]()

### Streaming vs. Offline Mode

Spark-TTS supports both streaming and offline inference modes with different performance characteristics:

```mermaid
sequenceDiagram
    participant Client
    participant Server as "Triton Server"
    participant AudioTokenizer as "Audio Tokenizer"
    participant TrtLLM as "TensorRT-LLM"
    participant Vocoder as "Vocoder"
    
    Note over Client,Vocoder: Offline Mode
    Client->>Server: Send request
    Server->>AudioTokenizer: Process prompt audio
    AudioTokenizer->>Server: Audio tokens
    Server->>TrtLLM: Generate all tokens
    TrtLLM->>Server: Complete token sequence
    Server->>Vocoder: Process all tokens
    Vocoder->>Server: Complete audio
    Server->>Client: Return full audio
    
    Note over Client,Vocoder: Streaming Mode
    Client->>Server: Send request
    Server->>AudioTokenizer: Process prompt audio
    AudioTokenizer->>Server: Audio tokens
    loop For each audio chunk
        Server->>TrtLLM: Generate tokens incrementally
        TrtLLM->>Server: Token chunk
        Server->>Vocoder: Process token chunk
        Vocoder->>Server: Audio chunk
        Server->>Client: Stream audio chunk
    end
```

#### Streaming Mode Parameters

For streaming mode, additional parameters affect performance:

| Parameter | Description | Recommended Value |
|-----------|-------------|------------------|
| `AUDIO_CHUNK_DURATION` | Duration of each audio chunk | 1.0 second |
| `MAX_AUDIO_CHUNK_DURATION` | Maximum duration of audio to process | 30.0 seconds |
| `AUDIO_CHUNK_SIZE_SCALE_FACTOR` | Factor to scale chunk size | 8.0 |
| `AUDIO_CHUNK_OVERLAP_DURATION` | Overlap between consecutive chunks | 0.1 seconds |

Sources: [runtime/triton_trtllm/run.sh:52-56](), [runtime/triton_trtllm/run.sh:59-63](), [runtime/triton_trtllm/README.md:87-94]()

## Performance Benchmarking

### Running Performance Benchmarks

Spark-TTS provides tools to measure performance in your specific environment:

1. For Triton deployment benchmarking:
   ```sh
   # Run benchmark in offline mode
   bash run.sh 4 4 offline
   
   # Run benchmark in streaming mode
   bash run.sh 4 4 streaming
   ```

2. For single utterance testing:
   ```sh
   # Test offline mode
   bash run.sh 5 5 offline
   
   # Test streaming mode
   bash run.sh 5 5 streaming
   ```

Sources: [runtime/triton_trtllm/run.sh:73-89](), [runtime/triton_trtllm/README.md:62-82]()

### Benchmark Analysis

Benchmark results on a single L20 GPU using 26 different prompt/text pairs totaling 169 seconds of audio:

#### Offline Mode
| Concurrency | Avg Latency | RTF    | Notes |
|-------------|-------------|--------|-------|
| 1           | 876.24 ms   | 0.1362 | Lowest latency |
| 2           | 920.97 ms   | 0.0737 | 46% better throughput |
| 4           | 1611.51 ms  | 0.0704 | Highest throughput, but 84% higher latency |

#### Streaming Mode
| Concurrency | Avg Latency | First Chunk Latency | RTF    | Notes |
|-------------|-------------|---------------------|--------|-------|
| 1           | 913.28 ms   | 210.42 ms           | 0.1501 | Good for interactive use |
| 2           | 1009.23 ms  | 226.08 ms           | 0.0862 | Best balance |
| 4           | 1793.86 ms  | 1017.70 ms          | 0.0824 | First chunk latency too high |

Sources: [runtime/triton_trtllm/README.md:84-94]()

## Optimization Guidelines

### General Recommendations

1. **For development environments:**
   - Use local PyTorch inference for simplicity
   - Enable GPU acceleration with `--device` parameter
   - Process one request at a time

2. **For production environments:**
   - Deploy with Triton Inference Server and TensorRT-LLM
   - Use BFloat16 precision for best performance/quality trade-off
   - Configure concurrency based on your hardware and latency requirements

3. **Hardware considerations:**
   - GPUs with Tensor Cores (A100, L20, H100) provide best performance
   - Minimum 8GB GPU memory, 16GB+ recommended for production
   - NVMe storage improves model loading time

### Use-Case Specific Optimization

#### Interactive Applications (e.g., voice assistants)
- Use streaming mode for better perceived responsiveness
- Set concurrency=2 for balanced performance
- Configure small `AUDIO_CHUNK_DURATION` (0.5-1.0 seconds)
- Set `MAX_QUEUE_DELAY_MICROSECONDS=0` to minimize latency

#### Batch Processing (e.g., content generation)
- Use offline mode for maximum throughput
- Set higher concurrency (4+) depending on GPU capability
- Increase `MAX_BATCH_SIZE` (16-32)
- Enable request batching with `MAX_QUEUE_DELAY_MICROSECONDS=5000`

#### Resource-Constrained Environments
- Use local deployment with reduced model precision
- Process one request at a time
- Consider model quantization techniques

Sources: [runtime/triton_trtllm/README.md:31-82](), [README.md:146-157]()

## Troubleshooting Performance Issues

| Issue | Possible Causes | Solutions |
|-------|----------------|-----------|
| High latency | Insufficient GPU resources, large batch size | Reduce concurrency, use more powerful GPU |
| Out of memory errors | Too many concurrent requests, model too large | Reduce batch size, use BFloat16 precision |
| Poor streaming experience | Network latency, chunk size too large | Adjust chunk parameters, check network |
| Low throughput | Insufficient concurrency, unoptimized model | Increase concurrency, use TensorRT-LLM optimization |
| CPU bottleneck | Audio processing overhead | Ensure adequate CPU cores, optimize non-GPU operations |

Sources: [runtime/triton_trtllm/README.md:84-94](), [runtime/triton_trtllm/run.sh:52-65]()

## Performance Monitoring

For long-running production deployments, monitor these metrics regularly:

1. GPU utilization and memory usage
2. Request latency distribution (p50, p95, p99)
3. Error rates and resource limitations
4. Average and peak throughput

Triton Inference Server provides Prometheus metrics that can be integrated with monitoring solutions like Grafana for real-time performance visualization.

Sources: [runtime/triton_trtllm/README.md:1-20]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides comprehensive guidelines for contributing to the Spark-TTS project. It covers the development environment setup, contribution workflow, coding standards, and community guidelines to help you successfully contribute to this LLM-based text-to-speech system.

## Table of Contents

- [Development Environment Setup](#development-environment-setup)
- [Contribution Workflow](#contribution-workflow)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)
- [Documentation Guidelines](#documentation-guidelines)
- [Issue and PR Guidelines](#issue-and-pr-guidelines)
- [Community Guidelines](#community-guidelines)

## Development Environment Setup

To contribute to Spark-TTS, you'll need to set up a development environment that matches the project requirements.

### Prerequisites

- Python 3.12+
- PyTorch 2.5+
- Git and Git LFS
- CUDA-compatible GPU (for model inference)

### Environment Setup

1. Fork and clone the repository:
```bash
git clone https://github.com/YOUR-USERNAME/Spark-TTS.git
cd Spark-TTS
```

2. Create and activate a conda environment:
```bash
conda create -n sparktts -y python=3.12
conda activate sparktts
pip install -r requirements.txt
```

3. Download the model files:
```python
from huggingface_hub import snapshot_download
snapshot_download("SparkAudio/Spark-TTS-0.5B", local_dir="pretrained_models/Spark-TTS-0.5B")
```

4. Test your setup by running the example:
```bash
cd example
bash infer.sh
```

Sources: [README.md:67-115]()

## Contribution Workflow

The following diagram illustrates the typical contribution workflow for the Spark-TTS project:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Commit Changes"]
    F --> G["Push to Fork"]
    G --> H["Create Pull Request"]
    H --> I["Code Review"]
    I --> J{Approved?}
    J -->|Yes| K["Merge to Main"]
    J -->|No| D
```

### Step-by-Step Guide

1. **Fork the Repository**: Create your own fork of the Spark-TTS repository on GitHub.

2. **Clone Locally**: Clone your fork to your local machine.

3. **Create Feature Branch**: Always create a new branch for your work.
   ```bash
   git checkout -b feature/your-feature-name
   ```

4. **Make Changes**: Implement your feature or fix the bug.

5. **Run Tests**: Ensure all tests pass before submitting.

6. **Commit Changes**: Use clear, descriptive commit messages.
   ```bash
   git commit -m "Add feature: description of your changes"
   ```

7. **Push to Fork**: Push your changes to your GitHub fork.
   ```bash
   git push origin feature/your-feature-name
   ```

8. **Create Pull Request**: Open a PR against the main Spark-TTS repository.

9. **Code Review**: Address any feedback from maintainers.

10. **Merge**: Once approved, your PR will be merged.

Sources: [README.md:1-31]()

## Repository Structure

Understanding the repository structure is crucial for effective contributions. The diagram below shows the main components and their relationships:

```mermaid
graph TB
    subgraph "Repository Structure"
        Root["Spark-TTS Root"]
        Models["pretrained_models/"]
        CLI["cli/"]
        InferCLI["cli/inference.py"]
        Example["example/"]
        WebUI["webui.py"]
        Runtime["runtime/"]
        Triton["runtime/triton_trtllm/"]
    end
    
    Root --- Models
    Root --- CLI
    CLI --- InferCLI
    Root --- Example
    Root --- WebUI
    Root --- Runtime
    Runtime --- Triton
    
    subgraph "Core Components Relationship"
        SparkTTS["SparkTTS Model"]
        AudioTokenizer["Audio Tokenizer<br>BiCodecTokenizer"]
        Vocoder["Vocoder<br>BiCodec"]
    end
    
    SparkTTS --- AudioTokenizer
    SparkTTS --- Vocoder
    
    InferCLI -.-> SparkTTS
    WebUI -.-> SparkTTS
```

### Key Directories and Files

| Directory/File | Description |
|----------------|-------------|
| `cli/` | Command-line interface tools |
| `cli/inference.py` | Main CLI for inference |
| `example/` | Example scripts and utilities |
| `pretrained_models/` | Directory for downloaded model files |
| `runtime/` | Runtime-related code |
| `runtime/triton_trtllm/` | Triton Inference Server integration |
| `webui.py` | Gradio-based web interface |

Sources: [README.md:100-132]()

## Coding Standards

### Python Code Style

- Follow PEP 8 conventions
- Use 4 spaces for indentation
- Maximum line length of 100 characters
- Use clear, descriptive variable and function names
- Add docstrings to all functions and classes

### Import Convention

```python
# Standard library imports
import os
import sys

# Third-party imports
import torch
import numpy as np

# Local application imports
from module import Class
```

### Error Handling

- Use specific exceptions rather than generic ones
- Always include descriptive error messages
- Log errors appropriately
- Gracefully handle expected failure cases

## Testing Guidelines

### Test Types

1. **Unit Tests**: Test individual components in isolation
2. **Integration Tests**: Test interactions between components
3. **End-to-End Tests**: Test the complete workflow

### Writing Tests

- Tests should be placed in a `tests/` directory with a structure mirroring the main code
- Each test file should begin with `test_`
- Each test function should also begin with `test_`
- Use descriptive test names that explain what is being tested

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_module.py

# Run with coverage report
pytest --cov=module
```

## Documentation Guidelines

### Code Documentation

- All public functions and classes must have docstrings
- Follow the Google docstring format
- Include parameter descriptions, return values, and examples

Example:
```python
def function_name(param1, param2):
    """Short description of the function.
    
    Detailed description of the function's purpose and behavior.
    
    Args:
        param1 (type): Description of param1.
        param2 (type): Description of param2.
        
    Returns:
        return_type: Description of the return value.
        
    Raises:
        ExceptionType: When and why this exception is raised.
        
    Example:
        >>> function_name(1, 'test')
        Expected output
    """
    # Function implementation
```

### Wiki Documentation

For substantial features or changes, update the relevant wiki pages. The diagram below shows how documentation relates to different system components:

```mermaid
graph LR
    subgraph "Documentation Types"
        Code["Code Docstrings"]
        README["README.md"]
        Wiki["Wiki Pages"]
        Examples["Examples"]
    end
    
    subgraph "System Components"
        CoreModel["Core Model"]
        CLI["CLI Interface"]
        WebUI["Web Interface"]
        Triton["Triton Deployment"]
    end
    
    Code --- CoreModel
    Code --- CLI
    Code --- WebUI
    Code --- Triton
    
    README -.-> CoreModel
    Wiki -.-> CoreModel
    Wiki -.-> CLI
    Wiki -.-> WebUI
    Wiki -.-> Triton
    
    Examples -.-> CLI
    Examples -.-> WebUI
```

Sources: [README.md:1-31]()

## Issue and PR Guidelines

### Creating Issues

1. Use the issue templates if available
2. Provide a clear, descriptive title
3. Include details about your environment
4. Describe steps to reproduce (for bugs)
5. Suggest a solution if possible

### Pull Request Guidelines

1. Link to related issues
2. Provide a clear description of changes
3. Include screenshots or examples if UI is affected
4. Ensure all CI checks pass
5. Request review from relevant team members

## Community Guidelines

### Communication Channels

- GitHub Issues: For bug reports and feature requests
- Pull Requests: For code contributions
- Discussions: For general questions and community interaction

### Code of Conduct

Contributors to Spark-TTS are expected to adhere to the following principles:

- Be respectful and inclusive
- Provide constructive feedback
- Be open to different viewpoints
- Focus on the issue, not the person
- Respect the time and effort of maintainers and other contributors

### Recognition of Contributions

All contributors will be acknowledged for their work. Significant contributions may result in:

- Being added to the contributors list
- Authorship on related papers
- Recognition in release notes

## Future Development

The Spark-TTS project has several planned enhancements. When contributing, consider aligning your work with these goals:

```mermaid
gantt
    title "Spark-TTS Development Roadmap"
    dateFormat  YYYY-MM-DD
    section Current
        Release Paper           :done, paper, 2025-03-04, 1d
        Triton Support          :done, triton, 2025-03-12, 1d
    section Upcoming
        Release Training Code   :todo1, after triton, 60d
        Release Training Dataset :todo2, after todo1, 60d
        Additional Features     :todo3, after todo2, 90d
```

Sources: [README.md:308-313]()

## Conclusion

Contributing to Spark-TTS is a great way to participate in advancing state-of-the-art speech synthesis technology. By following these guidelines, you'll help maintain the quality and consistency of the codebase while ensuring a positive experience for all contributors.

For specific usage information, refer to the [Usage Interfaces](#4) and [Core Features](#5) sections of the wiki.