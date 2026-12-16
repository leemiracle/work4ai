<!-- source: DeepWiki mcp.deepwiki.com · repo SparkAudio/Spark-TTS · page 7 Technical Components · fetched 2026-11-19 -->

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

