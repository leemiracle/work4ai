<!-- source: DeepWiki mcp.deepwiki.com · repo SparkAudio/Spark-TTS · page 5 Core Features · fetched 2026-11-19 -->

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

