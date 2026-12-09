# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JP.md](README_JP.md)

</details>



Step-Audio is an open-source framework for intelligent speech interaction that harmonizes speech comprehension and generation capabilities. It provides a unified system for processing audio input, understanding its content, generating appropriate responses, and synthesizing high-quality speech output.

For detailed information about specific features like multilingual support, emotional control, and voice cloning, see [Key Features and Capabilities](#1.1). For in-depth information about the individual models that make up the system, see [Model Overview](#1.2).

## System Architecture

Step-Audio integrates three primary models to create a comprehensive speech interaction system:

```mermaid
graph TD
    User(["User"]) <--> WebUI["Web Interface"]
    User <--> CLI["Command Line Interface"]
    
    subgraph "Core Models"
        AudioTokenizer["Step-Audio-Tokenizer"]
        StepAudioChat["Step-Audio-Chat<br>(130B parameters)"]
        StepAudioTTS["Step-Audio-TTS-3B<br>(3B parameters)"]
    end
    
    subgraph "Interface Layer"
        WebUI --> App["app.py"]
        WebUI --> TTSApp["tts_app.py"]
        CLI --> OfflineInference["offline_inference.py"]
        CLI --> TTSInference["tts_inference.py"]
        CLI --> VLLM["vLLM Server"]
    end
    
    App --> StepAudio["StepAudio Class"]
    TTSApp --> StepAudioTTS
    OfflineInference --> StepAudio
    TTSInference --> StepAudioTTS
    VLLM --> StepAudioChat
    
    StepAudio --> AudioTokenizer
    StepAudio --> StepAudioChat
    StepAudio --> StepAudioTTS
    StepAudioTTS --> AudioTokenizer
```

Sources:
- [README.md:54-72]()

The system is organized with the `StepAudio` class acting as the central orchestrator, coordinating between the three core models and handling the entire audio processing pipeline. The interface layer provides multiple ways to interact with the system, including web interfaces and command-line tools.

## Audio Processing Pipeline

Understanding how audio flows through the system is key to grasping Step-Audio's capabilities:

```mermaid
flowchart LR
    subgraph "Input"
        AudioIn["Audio Input"] 
        TextIn["Text Input"]
    end
    
    subgraph "Audio Understanding"
        AudioIn --> VAD["Voice Activity Detection"]
        VAD --> StreamTokenizer["Streaming Audio Tokenizer"]
        StreamTokenizer --> AudioTokens["Audio Tokens"]
    end
    
    subgraph "Language Processing"
        AudioTokens --> LLM["Step-Audio-Chat LLM"]
        TextIn --> LLM
        LLM --> ResponseText["Generated Text"]
        LLM --> ResponseTokens["Response Tokens"]
    end
    
    subgraph "Speech Generation"
        ResponseTokens --> Decoder["Speech Decoder"]
        ResponseText --> TTS["Step-Audio-TTS-3B"]
        
        Decoder --> FlowMatch["Flow Matching Model"]
        FlowMatch --> Vocoder["Neural Vocoder"]
        
        TTS --> AudioOut
    end
    
    Vocoder --> AudioOut["Audio Output"]
```

Sources:
- [README.md:72-76]()

The pipeline begins with audio or text input. For audio input, Voice Activity Detection isolates speech segments, which are then tokenized. These tokens (or direct text input) are processed by the large language model, which generates either text responses or audio tokens. For audio output, the system can either decode response tokens directly or generate speech from text using the TTS model.

## Dual-Codebook Tokenization

The tokenization approach is a key innovation in Step-Audio:

```mermaid
flowchart TD
    Audio["Audio Input"] --> Split["Signal Processing"]
    
    subgraph "Step-Audio-Tokenizer"
        Split --> SemanticTokenizer["Semantic Tokenizer<br>(1024 codebook, 16.7Hz)"]
        Split --> AcousticTokenizer["Acoustic Tokenizer<br>(4096 codebook, 25Hz)"]
        
        SemanticTokenizer --> SemanticTokens["Semantic Tokens"]
        AcousticTokenizer --> AcousticTokens["Acoustic Tokens"]
        
        SemanticTokens & AcousticTokens --> Interleaver["Token Interleaver<br>(2:3 ratio)"]
        Interleaver --> CombinedTokens["Interleaved Token Sequence"]
    end
    
    CombinedTokens --> LLM["Step-Audio-Chat LLM"]
```

Sources:
- [README.md:58-61]()

Step-Audio uses parallel semantic and acoustic tokenizers. The semantic tokenizer captures linguistic content using a 1024-entry codebook at 16.7Hz, while the acoustic tokenizer preserves voice characteristics and prosody with a 4096-entry codebook at 25Hz. The system interleaves these tokens at a 2:3 ratio (two semantic tokens for every three acoustic tokens) to maintain temporal alignment before feeding them to the language model.

## Key Technical Innovations

Step-Audio introduces several significant technical advancements:

1. **130B-Parameter Multimodal Model**: A unified model that handles speech recognition, semantic understanding, dialogue generation, voice cloning, and speech synthesis within a single architecture.

2. **Generative Data Engine**: Eliminates dependence on manual data collection by generating high-quality synthetic audio through the 130B-parameter model, which is then used to train the more efficient 3B-parameter TTS model.

3. **Granular Voice Control**: Provides fine-grained control through instruction-based design, supporting multiple emotions (anger, joy, sadness), dialects (Cantonese, Sichuanese), and vocal styles (rap, humming).

4. **Enhanced Intelligence**: Integrates ToolCall mechanisms and role-playing capabilities to improve performance in complex interaction scenarios.

Sources:
- [README.md:42-53]()

## Deployment Options

Step-Audio offers flexible deployment options based on resource availability and use case requirements:

```mermaid
graph TD
    subgraph "User Interfaces"
        GradioChat["Gradio Chat Interface<br>(app.py)"]
        GradioTTS["Gradio TTS Interface<br>(tts_app.py)"]
        CLI["Command Line Interface"]
    end
    
    subgraph "Deployment Methods"
        CLI --> OfflineMode["Offline Inference<br>(offline_inference.py)"]
        CLI --> TTSMode["TTS Inference<br>(tts_inference.py)"]
        GradioChat --> LocalServer["Local Web Server"]
        GradioTTS --> LocalServer
        CLI --> VLLMServer["vLLM Server<br>(Tensor Parallelism)"]
    end
    
    subgraph "Resource Requirements"
        OfflineMode --> HighRes["High Resource<br>(265GB GPU Memory)"]
        TTSMode --> LowRes["Low Resource<br>(8GB GPU Memory)"]
        LocalServer --> VariableRes["Variable Resources"]
        VLLMServer --> DistributedRes["Multi-GPU Setup"]
    end
```

Sources:
- [README.md:166-212]()

The system can run in various configurations, from full end-to-end mode (requiring significant resources) to more specialized deployments like TTS-only mode (with modest resource requirements). For the full 130B-parameter model, tensor parallelism through vLLM is recommended to distribute computation across multiple GPUs.

## Resource Requirements

The hardware requirements for running Step-Audio components are as follows:

| Model | Setting (sample frequency) | GPU Minimum Memory |
|------------|--------------------------------|----------------|
| Step-Audio-Tokenizer | 41.6Hz | 1.5GB |
| Step-Audio-Chat | 41.6Hz | 265GB |
| Step-Audio-TTS-3B | 41.6Hz | 8GB |

For optimal performance, it is recommended to use 4xA800/H800 GPUs with 80GB memory each, though different deployment options can work with varying hardware configurations.

Sources:
- [README.md:96-107]()

For detailed information on installing and setting up the system, see [Installation and Setup](#4). For specific usage instructions including command line parameters and examples, refer to [Usage](#5).

---

# Page: Key Features and Capabilities

# Key Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page documents the key features and capabilities of the Step-Audio framework, highlighting its multimodal functionality for intelligent speech interaction. For information about the specific models that power these capabilities, see [Model Overview](#1.2).

## 1. Overview of Step-Audio Capabilities

Step-Audio is a production-ready open-source framework for intelligent speech interaction that integrates both comprehension and generation capabilities. The framework offers a comprehensive suite of features designed to enable natural, flexible, and controllable speech interactions.

```mermaid
flowchart TD
    subgraph "Core Capabilities"
        ML["Multilingual Support"]
        EM["Emotional Expression"]
        SR["Speech Rate Control"]
        DL["Dialect Support"]
        PS["Prosodic Styles"]
        VC["Voice Cloning"]
        RT["Real-time Processing"]
        RP["Role-playing & ToolCall"]
    end
    
    subgraph "Technical Implementation"
        DCT["Dual-Codebook Tokenization"]
        LLM["130B Parameter LLM"]
        HSD["Hybrid Speech Decoder"]
        SA["Streaming Architecture"]
    end
    
    ML --> DCT & LLM
    EM --> LLM & HSD
    SR --> HSD
    DL --> LLM & HSD
    PS --> HSD
    VC --> HSD
    RT --> SA
    RP --> LLM
    
    classDef plain fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class CoreCapabilities,TechnicalImplementation plain;
```

Sources: [README.md:42-52]()/[README_CN.md:42-52]()

## 2. Multilingual Support

Step-Audio provides robust multilingual capabilities, supporting multiple languages with natural pronunciation and understanding.

### Supported Languages

- **Chinese**: Full support for Mandarin Chinese with natural intonation
- **English**: Native-quality English speech recognition and generation
- **Japanese**: Support for Japanese language interactions
- **Other Languages**: Extendable architecture for additional language support

The framework handles cross-lingual transitions smoothly, allowing users to switch between languages within a single conversation.

```mermaid
graph TD
    subgraph "Language Processing Pipeline"
        IN["Input"] --> DCT["Dual-Codebook Tokenizer"]
        DCT --> LM["Language Model"]
        LM --> GEN["Speech Generation"]
        
        subgraph "Language-Specific Processing"
            LS1["Chinese Tokenization"]
            LS2["English Tokenization"]
            LS3["Japanese Tokenization"]
            
            DCT --- LS1 & LS2 & LS3
        end
    end
```

Sources: [README.md:44]()/[README_CN.md:44]()

## 3. Voice and Speech Control Features

Step-Audio provides granular voice control capabilities, enabling precise manipulation of speech characteristics through instruction-based controls.

### 3.1 Emotional Expression

The system supports multiple emotional tones in generated speech:

| Emotion | Description | Implementation |
|---------|-------------|----------------|
| Joy | Cheerful, upbeat tone | Controlled via instruction parameters |
| Sadness | Melancholic, somber tone | Controlled via instruction parameters |
| Anger | Intense, forceful tone | Controlled via instruction parameters |
| Neutral | Standard, balanced tone | Default setting |

### 3.2 Speech Rate Control

Users can adjust the speed of generated speech:

- Very slow: For emphasis or clarity
- Slow: For deliberate explanation
- Normal: Default speaking rate
- Fast: For quick information delivery
- Very fast: For rapid communication

Speech rate control is implemented through parameterized instructions that modify the generation pipeline.

### 3.3 Dialect Support

Step-Audio can generate speech with regional dialect characteristics:

- **Mandarin**: Standard dialect
- **Cantonese**: Southern Chinese dialect
- **Sichuanese**: Southwestern Chinese dialect
- **Other regional variations**: Supported through the extensible architecture

### 3.4 Prosodic Styles

The framework supports specialized prosodic styles:

- **RAP**: Rhythmic speech patterns with musical qualities
- **A cappella humming**: Voice-only musical expression
- **Standard speech**: Regular conversational prosody

```mermaid
flowchart TD
    subgraph "Voice Control Pipeline"
        Input["Text Input with Control Parameters"] --> Parser["Instruction Parser"]
        Parser --> Controller["Speech Controller"]
        Controller --> Generator["Speech Generator"]
        Generator --> Output["Controlled Speech Output"]
    end
    
    subgraph "Control Parameters"
        Emotion["Emotion:\njoy/sadness/anger"]
        Rate["Speech Rate:\nslow/normal/fast"]
        Dialect["Dialect:\nMandarin/Cantonese/Sichuanese"]
        Style["Style:\nRAP/Humming/Standard"]
        
        Parser --- Emotion & Rate & Dialect & Style
    end
```

Sources: [README.md:44-52]()/[README_CN.md:44-52](), [README.md:620-646]()/[README_CN.md:620-646]()

## 4. Voice Cloning Capabilities

Step-Audio features a sophisticated voice cloning system that can replicate voice characteristics from short audio samples.

### 4.1 Voice Cloning Process

1. **Sample Collection**: The system takes a short audio sample (WAV file) of the target voice
2. **Feature Extraction**: Voice characteristics are analyzed and extracted
3. **Embedding Generation**: Speaker-specific embeddings are created
4. **Speech Synthesis**: New content is generated using the extracted voice characteristics

### 4.2 Speaker Management

The system maintains speaker profiles for both built-in voices and cloned voices:

```mermaid
flowchart TD
    subgraph "Voice Cloning System"
        Audio["Voice Sample\n(WAV file)"] --> Process["Process Audio"]
        Process --> Extract["Extract Speaker Features"]
        Extract --> Create["Create Speaker Embedding"]
        Create --> Store["Store in Speaker Profile"]
        
        Text["Text Input"] --> Format["Format with Control Parameters"]
        Format --> Generate["Generate Speech"]
        Store --> Generate
        Generate --> Output["Voice-Cloned Audio Output"]
    end
```

Sources: [README.md:665-668]()/[README_CN.md:665-668]()

## 5. Real-time Interaction Features

Step-Audio provides a real-time inference pipeline optimized for interactive speech applications with low latency.

### 5.1 Controller Module

The central Controller module manages the entire interaction pipeline, coordinating various subsystems:

- **State Management**: Tracks conversation state
- **Speculative Generation**: Anticipates likely responses
- **Component Coordination**: Integrates all subsystems

### 5.2 Key Subsystems

- **Voice Activity Detection (VAD)**: Detects user speech
- **Streaming Audio Tokenizer**: Processes audio in real-time
- **Step-Audio LLM**: Processes tokens and generates responses
- **Speech Decoder**: Converts responses to audio
- **Context Manager**: Manages conversation history

```mermaid
flowchart TD
    subgraph "Real-time Interaction Pipeline"
        Audio["Audio Input"] --> VAD["Voice Activity Detection"]
        VAD --> SAT["Streaming Audio Tokenizer"]
        SAT --> Controller["Controller Module"]
        Text["Text Input"] --> Controller
        
        Controller --> LLM["Step-Audio LLM"]
        Controller --> CM["Context Manager"]
        LLM --> SD["Speech Decoder"]
        SD --> Output["Audio Output"]
        CM --- Controller
    end
```

Sources: [README.md:70-76]()/[README_CN.md:70-76]()

## 6. Integration with ToolCall and Advanced Features

### 6.1 ToolCall Mechanism

Step-Audio's ToolCall integration enables the system to:
- Access external tools and APIs
- Perform complex tasks requiring external knowledge
- Process and respond to structured data
- Execute actions beyond conversation

### 6.2 Role-Playing Enhancement

The framework supports advanced role-playing capabilities:
- Character persona adoption
- Context-specific knowledge application
- Specialized vocabulary and speech patterns
- Dynamic adaptation to scenario changes

```mermaid
flowchart TD
    subgraph "Advanced Integration Features"
        Input["User Input"] --> Parser["Input Parser"]
        Parser --> Analyzer["Context Analyzer"]
        
        Analyzer --> TC["ToolCall Handler"]
        Analyzer --> RP["Role-Play Manager"]
        
        TC --> External["External Tools/APIs"]
        External --> Processor["Response Processor"]
        
        RP --> Persona["Persona Library"]
        Persona --> Processor
        
        Processor --> Generator["Response Generator"]
        Generator --> Output["Enhanced Response"]
    end
```

Sources: [README.md:52]()/[README_CN.md:52]()

## 7. Technical Performance and Benchmarks

Step-Audio demonstrates strong performance across various benchmarks:

### 7.1 ASR Performance

The system achieves competitive results on multiple ASR benchmarks, including:
- Aishell-1: 1.95% CER (Character Error Rate)
- Aishell-2 ios: 3.57% CER
- Librispeech test-clean: 3.11% WER (Word Error Rate)

### 7.2 TTS Performance

Step-Audio-TTS-3B delivers high-quality speech synthesis with:
- Low CER/WER: 1.31% CER for Chinese, 2.31% WER for English
- Support for multiple speakers
- Natural prosody and intonation

### 7.3 AQTA Chat Performance

The system demonstrates superior performance in audio question-text answer scenarios:
- 66.4% factuality rating
- 75.2% relevance rating
- 4.11 overall chat score (on a 5-point scale)

```mermaid
flowchart TD
    subgraph "Benchmark Categories"
        ASR["Automatic Speech Recognition\n(ASR Benchmarks)"]
        TTS["Text-to-Speech Quality\n(TTS Benchmarks)"]
        AQTA["Audio Question-Text Answer\n(AQTA Benchmarks)"]
        
        ASR --> MP["Model Performance"]
        TTS --> MP
        AQTA --> MP
        
        MP --> Eval["Evaluation Metrics"]
        
        Eval --> CER["Character Error Rate (CER)"]
        Eval --> WER["Word Error Rate (WER)"]
        Eval --> SS["Speaker Similarity (SS)"]
        Eval --> F["Factuality"]
        Eval --> R["Relevance"]
        Eval --> CS["Chat Score"]
    end
```

Sources: [README.md:214-322]()/[README_CN.md:214-322](), [README.md:326-443]()/[README_CN.md:326-443](), [README.md:479-527]()/[README_CN.md:479-527]()

## 8. System Requirements and Resource Usage

Step-Audio components have varying resource requirements:

| Model Component | Sampling Frequency | Minimum GPU Memory |
|-----------------|--------------------|-------------------|
| Step-Audio-Tokenizer | 41.6Hz | 1.5GB |
| Step-Audio-Chat | 41.6Hz | 265GB |
| Step-Audio-TTS-3B | 41.6Hz | 8GB |

The full end-to-end system requires significant computational resources, with recommended hardware being 4x A800/H800 GPUs with 80GB memory each for optimal performance.

For more details on installation and setup, see [Installation and Setup](#4).

Sources: [README.md:96-106]()/[README_CN.md:96-106]()

---

# Page: Model Overview

# Model Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JP.md](README_JP.md)

</details>



This page provides a technical overview of the three core models that make up the Step-Audio framework: Step-Audio-Tokenizer, Step-Audio-Chat, and Step-Audio-TTS-3B. For details about system architecture and how these models are integrated in the processing pipeline, see [System Architecture](#2).

## Core Models

Step-Audio consists of three primary models that work together to provide a unified speech understanding and generation framework:

1. **Step-Audio-Tokenizer**: A dual-codebook tokenization framework that converts audio signals into discrete tokens
2. **Step-Audio-Chat**: A 130B parameter large language model (LLM) that processes tokenized audio and generates responses
3. **Step-Audio-TTS-3B**: A 3B parameter text-to-speech model optimized for resource efficiency (8GB GPU memory)

Together, these models enable Step-Audio to handle end-to-end speech tasks including understanding, reasoning, and generation.

Sources: [README.md:42-53](), [README.md:54-72]()

## Step-Audio-Tokenizer

The Step-Audio-Tokenizer is fundamental to the system's ability to process speech. It implements a dual-codebook framework that captures both semantic and acoustic information from audio signals.

### Dual-Codebook Architecture

```mermaid
flowchart TD
    AudioInput["Audio Input"] --> AudioTokenizer["Step-Audio-Tokenizer"]
    
    subgraph "Dual-Codebook Framework"
        AudioTokenizer --> SemanticTokenizer["Semantic Tokenizer<br>(16.7Hz, 1024-entry codebook)"]
        AudioTokenizer --> AcousticTokenizer["Acoustic Tokenizer<br>(25Hz, 4096-entry codebook)"]
        
        SemanticTokenizer --> SemanticTokens["Semantic Tokens"]
        AcousticTokenizer --> AcousticTokens["Acoustic Tokens"]
        
        SemanticTokens & AcousticTokens --> TokenInterleaver["Token Interleaver<br>(2:3 ratio)"]
        TokenInterleaver --> InterleavedTokens["Interleaved Token Sequence"]
    end
    
    InterleavedTokens --> ProcessedOutput["To Step-Audio-Chat"]
```

The tokenizer uses two parallel encoding paths:

1. **Semantic Tokenizer**: Operates at 16.7Hz with a 1024-entry codebook, focused on capturing linguistic information
2. **Acoustic Tokenizer**: Operates at 25Hz with a larger 4096-entry codebook to capture finer acoustic details

Due to the different token rates, the system establishes a 2:3 temporal alignment ratio where every two semantic tokens are paired with three acoustic tokens. This creates a comprehensive representation of the audio input that preserves both content and acoustic characteristics.

Sources: [README.md:58-61](), [README_CN.md:59-62]()

## Step-Audio-Chat

Step-Audio-Chat is a 130B parameter large language model that serves as the central processing unit for both understanding and generation tasks.

### Model Architecture

```mermaid
flowchart LR
    subgraph "Input Processing"
        AudioTokens["Audio Tokens<br>(from Tokenizer)"] --> InputEmbedding["Input Embedding"]
        TextInput["Text Input"] --> InputEmbedding
    end
    
    subgraph "Step-Audio-Chat (130B)"
        InputEmbedding --> TransformerLayers["Transformer Layers<br>(ALIBI attention variant)"]
        TransformerLayers --> OutputProjection["Output Projection"]
    end
    
    subgraph "Output Generation"
        OutputProjection --> TextOutput["Text Output"]
        OutputProjection --> ResponseTokens["Response Tokens<br>(for speech generation)"]
    end
    
    ResponseTokens --> SpeechDecoder["Speech Decoder<br>(or Step-Audio-TTS-3B)"]
    SpeechDecoder --> AudioOutput["Audio Output"]
```

The Step-Audio-Chat model was developed through multiple training phases:

1. **Base Model**: Built on Step-1, a 130B parameter text-based large language model
2. **Audio Continual Pretraining**: Enhanced with audio-contextual training to process speech information
3. **Task-Specific SFT**: Fine-tuned for Automatic Speech Recognition (ASR) and audio understanding
4. **RLHF**: Further enhanced through Reinforcement Learning from Human Feedback to improve response quality

The model requires significant resources (265GB GPU memory) for inference but can be deployed efficiently using tensor parallelism via vLLM.

Sources: [README.md:62-66](), [README.md:73-76](), [README.md:98-102]()

## Step-Audio-TTS-3B

Step-Audio-TTS-3B is a resource-efficient text-to-speech model designed to generate high-quality speech with diverse control capabilities.

### Architecture and Capabilities

```mermaid
flowchart TD
    subgraph "Input Methods"
        TextInput["Text Input"] --> TextPreprocessing["Text Preprocessing"]
        SpeakerSelection["Speaker Selection"] --> SpeakerInfo["Speaker Information<br>(from speakers_info.json)"]
        PromptAudio["Voice Clone Prompt<br>(WAV file)"] --> PromptProcessing["Prompt Processing"]
    end
    
    subgraph "Step-Audio-TTS-3B"
        TextPreprocessing --> TextFormatting["Format Text with Modifiers<br>(Emotion, Language, Speed)"]
        SpeakerInfo --> StandardTTS["Standard TTS Path"]
        PromptProcessing --> FeatureExtraction["Speaker Feature Extraction"]
        FeatureExtraction --> CloneTTS["Voice Cloning Path"]
        
        TextFormatting --> ModeDetection["Mode Detection"]
        ModeDetection -->|"Standard Speech"| StandardModel["Common CosyVoice Model"]
        ModeDetection -->|"RAP/Humming"| SpecialModel["Music-specific CosyVoice Model"]
        
        StandardTTS --> StandardModel
        CloneTTS --> StandardModel
        CloneTTS --> SpecialModel
    end
    
    StandardModel --> FlowMatching["Flow Matching Model"]
    SpecialModel --> FlowMatching
    FlowMatching --> Vocoder["Neural Vocoder"]
    Vocoder --> AudioOutput["Audio Output<br>(WAV file)"]
```

The Step-Audio-TTS-3B model supports a range of capabilities:

1. **Multi-lingual synthesis**: Chinese, English, Japanese, and other languages
2. **Emotional control**: Joy, sadness, anger, and other emotions
3. **Speed control**: Adjustable speech rates
4. **Voice cloning**: Ability to clone voices from short audio samples
5. **Special modes**: Support for RAP, a cappella humming, and other styles

The model uses a hybrid speech decoder combining flow matching with neural vocoding, optimized for efficient waveform generation requiring only 8GB of GPU memory.

Sources: [README.md:67-72](), [README.md:98-102](), [README.md:165-192]()

## Model Integration and Workflow

The three models integrate to form a complete audio processing pipeline that can handle both understanding and generation tasks.

```mermaid
flowchart LR
    subgraph "Input"
        AudioIn["Audio Input"] 
        TextIn["Text Input"]
    end
    
    subgraph "Step-Audio-Tokenizer"
        AudioIn --> VAD["Voice Activity Detection"]
        VAD --> TokenizerModule["Streaming Audio Tokenizer"]
        TokenizerModule --> Interleaver["Token Interleaver"]
        Interleaver --> AudioTokens["Interleaved Audio Tokens"]
    end
    
    subgraph "Step-Audio-Chat"
        AudioTokens --> LLM["Step-Audio-Chat (130B)"]
        TextIn --> LLM
        LLM --> ResponseText["Generated Text"]
        LLM --> ResponseTokens["Response Tokens"]
    end
    
    subgraph "Step-Audio-TTS-3B"
        ResponseText --> TTSModule["TTS Module<br>(3B parameters)"]
        
        subgraph "Speech Generation"
            ResponseTokens --> Decoder["Speech Decoder"]
            Decoder --> FlowMatch["Flow Matching Model"]
            FlowMatch --> Vocoder["Neural Vocoder"]
        end
        
        TTSModule --> AudioOut
    end
    
    Vocoder --> AudioOut["Audio Output"]
```

### Resource Requirements

The following table shows the minimum GPU memory requirements for running each model:

| Model | Setting (sample frequency) | Minimum GPU Memory |
|------------|--------------------------------|----------------|
| Step-Audio-Tokenizer | 41.6Hz | 1.5GB |
| Step-Audio-Chat | 41.6Hz | 265GB |
| Step-Audio-TTS-3B | 41.6Hz | 8GB |

Due to the high memory requirements of Step-Audio-Chat, the recommended deployment setup is 4xA800/H800 GPUs with 80GB memory each, using tensor parallelism via vLLM.

Sources: [README.md:98-106](), [README.md:195-212]()

## Performance Metrics

The performance of these models has been extensively benchmarked:

### ASR Performance

Step-Audio-Chat and the pretrained model show competitive ASR performance compared to other state-of-the-art systems, with the pretrained model achieving best-in-class results on some datasets like Aishell-1 (0.87% CER).

### TTS Performance

Step-Audio-TTS-3B demonstrates strong performance in both content consistency (CER/WER) and speech quality (SS), outperforming models like GLM-4-Voice and MinMo on Chinese (1.31% CER) and English (2.31% WER) test sets.

### Voice Cloning

The system's voice cloning capabilities were benchmarked against CosyVoice, demonstrating better content fidelity with slightly lower speaker similarity scores.

Sources: [README.md:214-320](), [README.md:326-371](), [README.md:437-472]()

## Implementation Details

The models can be used together for end-to-end audio processing or independently for specific tasks:

1. **End-to-end processing**: Using `offline_inference.py`, which orchestrates all three models
2. **TTS-only workflows**: Using `tts_inference.py` for text-to-speech and voice cloning
3. **Chat with vLLM**: Using vLLM for efficient inference of Step-Audio-Chat (requires tensor parallelism)

Each of these usage patterns has different resource requirements and deployment considerations.

Sources: [README.md:165-192](), [README.md:195-212]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/architecture.png](assets/architecture.png)
- [assets/pipeline.png](assets/pipeline.png)

</details>



This page provides a technical overview of the Step-Audio system architecture, explaining how its core components interconnect to enable unified speech understanding and generation. It covers the high-level design, data flow patterns, and key subsystems that form the foundation of the framework.

For specific details about individual components, please refer to their dedicated wiki pages: [Dual-Codebook Tokenization](#2.1), [Language Model](#2.2), [Speech Decoder](#2.3), and [Real-time Inference Pipeline](#2.4).

## 1. High-Level Architecture

Step-Audio integrates speech understanding and generation capabilities into a unified framework through three core models that work together:

```mermaid
flowchart TD
    subgraph "Core Models"
        Tokenizer["Step-Audio-Tokenizer<br>(Dual-codebook framework)"]
        LLM["Step-Audio-Chat<br>(130B parameters)"]
        TTS["Step-Audio-TTS-3B<br>(3B parameters)"]
    end
    
    subgraph "Input Processing"
        AudioIn["Audio Input"] --> VAD["Voice Activity<br>Detection"]
        VAD --> StreamTokenizer["Streaming Audio<br>Tokenizer"]
        StreamTokenizer --> Tokenizer
        TextIn["Text Input"] --> LLM
    end
    
    subgraph "Core Processing"
        Tokenizer --> LLM
        LLM --> ResponseText["Generated Text"]
        LLM --> ResponseTokens["Response Tokens"]
    end
    
    subgraph "Output Generation" 
        ResponseTokens --> SpeechDecoder["Speech Decoder"]
        ResponseText --> TTS
        SpeechDecoder --> AudioOut["Audio Output"]
        TTS --> AudioOut
    end
    
    class Tokenizer,LLM,TTS core;
    classDef core fill:#f9f9f9,stroke:#333,stroke-width:2px;
```

The architecture follows a modular design where:

1. **Input Processing**: Handles both audio and text inputs. Audio is processed through Voice Activity Detection and tokenized, while text goes directly to the language model.

2. **Core Models**: Three primary components form the backbone of the system:
   - **Step-Audio-Tokenizer**: Converts audio into discrete tokens using a dual-codebook framework
   - **Step-Audio-Chat**: A 130B parameter language model that processes tokenized inputs
   - **Step-Audio-TTS-3B**: A 3B parameter text-to-speech model for efficient speech synthesis

3. **Output Generation**: Produces either text responses or synthesized speech based on the input and required output modality.

Sources: [README.md:54-56](), [README.md:58-72]()

## 2. Data Flow and Processing Pipeline

The following diagram illustrates the end-to-end data flow through the Step-Audio system:

```mermaid
flowchart LR
    subgraph "Input Layer"
        AudioInput["Audio Input"]
        TextInput["Text Input"]
    end
    
    subgraph "Processing Layer"
        subgraph "Audio Understanding"
            AudioInput --> VAD["Voice Activity<br>Detection"]
            VAD --> StreamTokenizer["Streaming Audio<br>Tokenizer"]
            
            StreamTokenizer --> DualCodebook["Dual-Codebook<br>Tokenization"]
            DualCodebook --> Semantic["Semantic Tokenizer<br>(1024 codebook, 16.7Hz)"]
            DualCodebook --> Acoustic["Acoustic Tokenizer<br>(4096 codebook, 25Hz)"]
            
            Semantic --> Interleaver["Token Interleaver<br>(2:3 ratio)"]
            Acoustic --> Interleaver
            
            Interleaver --> CombinedTokens["Combined Token<br>Sequence"]
        end
        
        subgraph "Language Processing"
            CombinedTokens --> LLM["Step-Audio-Chat<br>(LLM)"]
            TextInput --> LLM
            LLM --> ResponseText["Generated Text"]
            LLM --> ResponseTokens["Response Tokens"]
        end
    end
    
    subgraph "Output Layer"
        subgraph "Text Output"
            ResponseText --> TextOut["Text Response"]
        end
        
        subgraph "Speech Generation"
            ResponseTokens --> FlowMatch["Flow Matching<br>Model"]
            FlowMatch --> Vocoder["Neural Vocoder"]
            
            ResponseText --> TTS["Step-Audio-TTS-3B"]
            
            Vocoder --> AudioOut["Audio Output"]
            TTS --> AudioOut
        end
    end
```

Key elements of the pipeline include:

1. **Audio Tokenization**: Audio signals are processed through a dual-codebook framework with semantic and acoustic tokenizers operating at different rates (16.7Hz and 25Hz respectively).

2. **Token Interleaving**: Tokens from the semantic and acoustic codebooks are interleaved at a 2:3 ratio to create a combined token sequence.

3. **Language Model Processing**: The Step-Audio-Chat LLM (130B parameters) processes the tokenized input and generates either text responses or tokens for speech generation.

4. **Speech Generation**: Output audio can be generated through either:
   - The 3B parameter Step-Audio-TTS-3B model (for text-to-speech)
   - A speech decoder combining flow matching with neural vocoding (for token-to-speech)

Sources: [README.md:54-56](), [README.md:58-72]()

## 3. Core Components in Detail

### 3.1. Dual-Codebook Tokenization

The tokenization system is a critical innovation in Step-Audio that enables effective audio encoding and processing:

```mermaid
flowchart TD
    Audio["Raw Audio Input"] --> SignalProcessing["Signal Processing"]
    
    SignalProcessing --> SemanticPath["Semantic Path"]
    SignalProcessing --> AcousticPath["Acoustic Path"]
    
    SemanticPath --> SemanticTokenizer["Semantic Tokenizer<br>(Linguistic, 1024 codebook)"]
    AcousticPath --> AcousticTokenizer["Acoustic Tokenizer<br>(Semantic, 4096 codebook)"]
    
    SemanticTokenizer --> SemanticTokens["Semantic Tokens<br>(16.7Hz)"]
    AcousticTokenizer --> AcousticTokens["Acoustic Tokens<br>(25Hz)"]
    
    SemanticTokens --> Interleaver["Token Interleaver<br>(2:3 ratio)"]
    AcousticTokens --> Interleaver
    
    Interleaver --> Combined["Interleaved Token Sequence"]
    Combined --> LLM["Step-Audio-Chat LLM"]
```

The dual-codebook approach uses:

- **Semantic Tokenizer**: Captures linguistic content with a 1024-entry codebook at 16.7Hz
- **Acoustic Tokenizer**: Captures finer acoustic details with a 4096-entry codebook at 25Hz
- **Token Interleaving**: Combines tokens at a 2:3 ratio (two semantic tokens for every three acoustic tokens)

This approach enables the system to separately encode content (what is being said) and acoustic characteristics (how it's being said), providing a richer representation for the language model to process.

Sources: [README.md:58-61]()

### 3.2. Language Model (Step-Audio-Chat)

The Step-Audio-Chat model is a 130B parameter language model based on the Step-1 foundation model, enhanced through audio-contextualized continual pretraining:

```mermaid
flowchart TD
    Base["Step-1 Base Model<br>(130B parameters)"] --> AudioPretraining["Audio-contextualized<br>Continuous Pretraining"]
    
    AudioPretraining --> TaskSFT["Task-specific<br>Supervised Fine-Tuning"]
    
    TaskSFT --> ASR["ASR-specific<br>Training"]
    TaskSFT --> AQTA["Audio Question<br>Text Answer Training"]
    TaskSFT --> TTS["TTS-specific<br>Training"]
    
    AQTA --> RLHF["Reinforcement Learning<br>from Human Feedback"]
    
    ASR --> FinalModel["Step-Audio-Chat<br>(Enhanced 130B Model)"]
    RLHF --> FinalModel
    TTS --> FinalModel
```

Key aspects of the language model:

- **Base Architecture**: Built on Step-1, a 130B parameter pretrained text-based LLM
- **Audio Adaptation**: Enhanced through continuous pretraining with audio data to understand speech information
- **Task-Specific Training**: Further refined through supervised fine-tuning for ASR and TTS tasks
- **RLHF**: Improved with reinforcement learning from human feedback for audio-question-text-answer tasks

The model enables precise speech-text alignment and effective processing of the dual-codebook token sequences.

Sources: [README.md:63-65](), [README.md:74-76]()

### 3.3. Speech Decoder

The speech decoder transforms discrete speech tokens back into continuous audio waveforms:

```mermaid
flowchart LR
    Tokens["Discrete Speech Tokens<br>(Semantic + Acoustic)"] --> DecoderLM["Speech Decoder LM<br>(3B parameters)"]
    
    DecoderLM --> FlowMatching["Flow Matching Model"]
    
    FlowMatching --> Vocoder["Neural Vocoder"]
    
    Vocoder --> Waveform["Continuous Audio<br>Waveform"]
```

The speech decoder architecture includes:

- **Speech Decoder LM**: A 3B parameter language model that processes the token sequence
- **Flow Matching Model**: Transforms discrete tokens into intermediate representations
- **Neural Vocoder**: Converts the intermediate representations into continuous waveforms

The decoder is trained using a dual-code interleaving approach to ensure seamless integration of semantic and acoustic features throughout the generation process.

Sources: [README.md:67-69]()

### 3.4. Text-to-Speech (Step-Audio-TTS-3B)

The Step-Audio-TTS-3B model provides an efficient, resource-friendly approach to generating speech:

```mermaid
flowchart TD
    Text["Input Text"] --> TextPreprocessing["Text Preprocessing"]
    
    TextPreprocessing --> ControlModifiers["Control Modifiers<br>(Emotion, Language, Speed)"]
    
    subgraph "Voice Selection"
        DefaultSpeaker["Default Speaker<br>Selection"]
        ClonePrompt["Voice Clone<br>Prompt (WAV)"]
        
        ClonePrompt --> ExtractFeatures["Extract Speaker<br>Features & Embeddings"]
    end
    
    ControlModifiers --> SpeakerSwitch{"Voice<br>Clone?"}
    DefaultSpeaker --> SpeakerSwitch
    ExtractFeatures --> SpeakerSwitch
    
    SpeakerSwitch -->|"No"| StandardTTS["Standard TTS"]
    SpeakerSwitch -->|"Yes"| CloneTTS["Voice Cloning TTS"]
    
    StandardTTS --> SpecialCheck{"Special Mode?<br>(RAP, Humming)"}
    CloneTTS --> SpecialCheck
    
    SpecialCheck -->|"Yes"| MusicModel["Music-specific<br>CosyVoice Model"]
    SpecialCheck -->|"No"| CommonModel["Common<br>CosyVoice Model"]
    
    MusicModel --> GenerateAudio["Generate Audio"]
    CommonModel --> GenerateAudio
    
    GenerateAudio --> AudioOutput["WAV Output"]
```

The TTS system provides:

- **Controllable Speech**: Supports control of emotion, language, speed, and style
- **Voice Cloning**: Can clone voices from short audio samples
- **Special Modes**: Includes support for RAP, humming, and other special vocalization styles
- **Resource Efficiency**: Requires only 8GB of GPU memory, compared to the 265GB needed for the full Step-Audio-Chat

The TTS model is trained using high-quality synthetic data generated by the full Step-Audio model, enabling it to achieve high-quality outputs with significantly reduced computational requirements.

Sources: [README.md:99-102]()

## 4. Real-time Inference Pipeline

The real-time inference pipeline enables interactive speech applications through several optimized components:

```mermaid
flowchart TD
    subgraph "Controller Module"
        Controller["Controller<br>Module"]
    end
    
    subgraph "Input Processing"
        AudioIn["Audio Input"] --> VAD["Voice Activity<br>Detection"]
        VAD --> Controller
        
        AudioIn --> StreamToken["Streaming Audio<br>Tokenizer"]
        StreamToken --> Controller
    end
    
    subgraph "Processing & Generation"
        Controller --> LLM["Step-Audio<br>Language Model"]
        Controller --> SpeechDecoder["Speech<br>Decoder"]
        
        LLM --> Controller
        SpeechDecoder --> Controller
    end
    
    subgraph "State Management"
        Controller --> ContextManager["Context<br>Manager"]
        ContextManager --> Controller
    end
    
    Controller --> AudioOut["Audio Output"]
    Controller --> TextOut["Text Output"]
```

Key components of the real-time pipeline:

- **Controller Module**: Orchestrates the entire process, managing state transitions and coordinating subsystems
- **Voice Activity Detection (VAD)**: Detects when a user is speaking
- **Streaming Audio Tokenizer**: Processes audio in real-time, converting it to tokens
- **Context Manager**: Maintains conversation history and state for coherent interactions
- **Speculative Response Generation**: Improves responsiveness with a 40% commit rate
- **Text-based Context Management**: Achieves 14:1 compression ratio for efficient cross-modal alignment

This streamlined pipeline enables real-time interactions while maintaining high-quality speech understanding and generation.

Sources: [README.md:71-72]()

## 5. Training and RLHF

The training process for Step-Audio involves several stages to ensure high-quality speech understanding and generation:

```mermaid
flowchart TD
    Pretraining["Step-1 Base Model<br>Pretraining"] --> AudioContinual["Audio-contextualized<br>Continual Pretraining"]
    
    AudioContinual --> SFT["Supervised<br>Fine-Tuning"]
    
    SFT --> ASR_SFT["ASR-specific SFT"]
    SFT --> TTS_SFT["TTS-specific SFT"]
    SFT --> AQTA_SFT["AQTA-specific SFT"]
    
    AQTA_SFT --> RLHFStage["RLHF Process"]
    
    subgraph "RLHF Pipeline"
        RLHFStage --> DataCollection["Human Feedback<br>Collection"]
        DataCollection --> RewardModel["Reward Model<br>Training"]
        RewardModel --> PPO["Reinforcement Learning<br>with PPO"]
    end
    
    PPO --> FinalModel["Final Step-Audio<br>Models"]
```

The training approach includes:

- **Audio Continual Pretraining**: Extends the text-based Step-1 model with audio understanding capabilities
- **Task-specific SFT**: Supervised fine-tuning for specific tasks including ASR, TTS, and AQTA
- **RLHF Process**: Reinforcement Learning from Human Feedback to enhance response quality
- **Control Capabilities**: The RLHF process enables fine-grained control over emotional expression, speech speed, dialect, and prosody

This comprehensive training approach allows Step-Audio to achieve high-quality results across multiple speech-related tasks.

Sources: [README.md:74-76]()

## 6. Deployment Options

Step-Audio offers multiple deployment approaches to accommodate different use cases and resource constraints:

```mermaid
flowchart TD
    subgraph "Deployment Methods"
        OfflineInference["Offline Inference<br>(offline_inference.py)"]
        TTSInference["TTS Inference<br>(tts_inference.py)"]
        WebInterface["Web Interface<br>(app.py & tts_app.py)"]
        VLLMServer["vLLM Server<br>(Tensor Parallelism)"]
    end
    
    subgraph "Resource Requirements"
        OfflineInference --> HighResource["High Resource<br>265GB GPU Memory"]
        TTSInference --> LowResource["Low Resource<br>8GB GPU Memory"]
        WebInterface --> VariableResource["Variable Resource<br>(Based on Model)"]
        VLLMServer --> DistributedResource["Distributed Resource<br>(Multi-GPU)"]
    end
    
    subgraph "Interface Options"
        WebInterface --> GradioChat["Gradio Chat Demo<br>(Full Functionality)"]
        WebInterface --> GradioTTS["Gradio TTS Demo<br>(Speech Synthesis)"]
        
        OfflineInference --> CLI["Command Line<br>Interface"]
        TTSInference --> CLI
        VLLMServer --> REST["REST API<br>Interface"]
    end
```

Key deployment options include:

1. **Offline Inference**: For end-to-end audio/text input and output processing
   - Script: `offline_inference.py`
   - Resource Requirements: 265GB GPU memory

2. **TTS Inference**: For text-to-speech and voice cloning
   - Script: `tts_inference.py`
   - Resource Requirements: 8GB GPU memory

3. **Web Interface**: Interactive demos via Gradio
   - Scripts: `app.py` (chat demo) and `tts_app.py` (TTS demo)
   - Resource Requirements: Variable based on functionality

4. **vLLM Server**: For efficient inference with tensor parallelism
   - Requires custom flash attention library
   - Enables distributed processing across multiple GPUs

Each deployment option offers different trade-offs between resource requirements, functionality, and ease of use.

Sources: [README.md:95-212]()

## 7. System Requirements and Environment Setup

The technical requirements for running Step-Audio depend on which components are being used:

| Model | Sample Frequency | Minimum GPU Memory |
|-------|------------------|-------------------|
| Step-Audio-Tokenizer | 41.6Hz | 1.5GB |
| Step-Audio-Chat | 41.6Hz | 265GB |
| Step-Audio-TTS-3B | 41.6Hz | 8GB |

Additional system requirements include:

- NVIDIA GPU with CUDA support
- Recommended: 4x A800/H800 GPU with 80GB memory
- Python >= 3.10.0
- PyTorch >= 2.3-cu121
- CUDA Toolkit

The repository includes Docker configuration for simplified environment setup, with separate configurations for standard usage and vLLM-based deployment.

Sources: [README.md:95-171]()

---

# Page: Dual-Codebook Tokenization

# Dual-Codebook Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JP.md](README_JP.md)

</details>



## Overview

This document describes the Dual-Codebook Tokenization system, a core component of the Step-Audio framework responsible for converting audio input into discrete tokens that can be processed by the language model. The dual-codebook approach represents a key innovation that allows the system to preserve both semantic content and acoustic characteristics of speech while enabling processing by large language models.

For information about how these tokens are processed by the language model, see [Language Model](#2.2). For details on converting tokens back to audio, see [Speech Decoder](#2.3).

## Tokenization Architecture

The Dual-Codebook Tokenization employs two parallel tokenizers working in tandem, each specialized for different aspects of audio information:

1. **Semantic Tokenizer**: Focuses on capturing the linguistic and semantic content of speech
2. **Acoustic Tokenizer**: Designed to preserve fine-grained acoustic details such as prosody, emotion, and speaker characteristics

These tokenizers work together with their outputs interleaved to create a unified token stream that retains both types of information.

```mermaid
flowchart TD
    AudioInput["Audio Input"] --> SignalProcessing["Signal Processing"]
    
    subgraph "Step-Audio-Tokenizer"
        SignalProcessing --> SemanticTokenizer["Semantic Tokenizer\n(1024 codebook, 16.7Hz)"]
        SignalProcessing --> AcousticTokenizer["Acoustic Tokenizer\n(4096 codebook, 25Hz)"]
        
        SemanticTokenizer --> SemanticTokens["Semantic Tokens"]
        AcousticTokenizer --> AcousticTokens["Acoustic Tokens"]
        
        SemanticTokens & AcousticTokens --> Interleaver["Token Interleaver\n(2:3 ratio)"]
        Interleaver --> CombinedTokens["Interleaved Token Sequence"]
    end
    
    CombinedTokens --> LLM["Step-Audio-Chat LLM"]
    
    classDef external stroke-dasharray: 5 5
    classDef tokenizer stroke-width:2px
    
    class AudioInput,LLM external
    class SignalProcessing,SemanticTokenizer,AcousticTokenizer,SemanticTokens,AcousticTokens,Interleaver,CombinedTokens tokenizer
```

*Figure: Dual-Codebook Tokenization Architecture*

Sources: [README.md:54-56](), [README.md:58-62]()

## Tokenizer Specifications

Each tokenizer in the dual-codebook framework is designed with specific characteristics to fulfill its specialized role:

| Tokenizer | Codebook Size | Sample Rate | Purpose |
|-----------|---------------|-------------|---------|
| Semantic | 1,024 entries | 16.7 Hz | Capture linguistic content and meaning |
| Acoustic | 4,096 entries | 25 Hz | Capture prosody, speaker style, and acoustic details |

The semantic tokenizer uses a smaller codebook focused on meaning, while the acoustic tokenizer employs a larger codebook to capture the nuanced acoustic details that are essential for natural-sounding speech generation.

Sources: [README.md:58-62]()

## Token Interleaving Process

A critical aspect of the dual-codebook architecture is the interleaving of tokens from both codebooks. This process synchronizes the different sample rates and combines information from both sources into a unified token stream.

```mermaid
sequenceDiagram
    participant "Audio Signal" as Audio
    participant "Semantic Tokenizer" as Semantic
    participant "Acoustic Tokenizer" as Acoustic
    participant "Interleaver" as Interleaver
    participant "LLM" as LLM
    
    Audio->>Semantic: Process audio (16.7Hz)
    Audio->>Acoustic: Process audio (25Hz)
    
    Note over Semantic,Acoustic: Different sampling rates
    
    Semantic-->>Interleaver: 2 semantic tokens
    Acoustic-->>Interleaver: 3 acoustic tokens
    
    Note over Interleaver: Temporal alignment (2:3 ratio)
    
    Interleaver->>LLM: Interleaved token sequence
    
    Note over LLM: Process tokens for understanding<br>or generation
```

*Figure: Token Interleaving Sequence*

Sources: [README.md:60-62]()

### Temporal Alignment

The interleaving process follows a 2:3 ratio temporal alignment, meaning that for every 2 semantic tokens, 3 acoustic tokens are aligned and interleaved. This specific ratio is derived from the sampling rate relationship between the two tokenizers:

- Semantic tokenizer: 16.7 Hz
- Acoustic tokenizer: 25 Hz
- Ratio: 16.7:25 ≈ 2:3

This alignment ensures that both types of information are properly synchronized while maintaining the temporal relationships of the original audio.

## Technical Implementation Details

The Dual-Codebook Tokenization system is implemented in the Step-Audio-Tokenizer model, which contains both tokenizer components and the interleaving logic.

```mermaid
flowchart LR
    subgraph "Signal Processing"
        Raw["Raw Audio"] --> Feature["Audio Feature Extraction"]
    end
    
    subgraph "Semantic Encoding"
        Feature --> SemEncode["Semantic Encoder"]
        SemEncode --> SemQuantize["Vector Quantization\n(1024 codebook)"]
        SemQuantize --> SemTokens["Semantic Tokens"]
    end
    
    subgraph "Acoustic Encoding"
        Feature --> AcousticEncode["Acoustic Encoder"]
        AcousticEncode --> AcousticQuantize["Vector Quantization\n(4096 codebook)"]
        AcousticQuantize --> AcousticTokens["Acoustic Tokens"]
    end
    
    subgraph "Token Integration"
        SemTokens --> Interleaving["Interleaving Logic\n(2:3 ratio)"]
        AcousticTokens --> Interleaving
        Interleaving --> Combined["Combined Token Stream"]
    end
    
    Combined --> ModelInput["Input to Step-Audio-Chat Model"]
```

*Figure: Dual-Codebook Tokenization Implementation*

Sources: [README.md:54-62]()

## System Integration

The Dual-Codebook Tokenization is a foundational component in the Step-Audio architecture. It serves as the bridge between raw audio inputs and the language model processing.

```mermaid
flowchart TD
    Audio["Audio Input"] --> VAD["Voice Activity Detection"]
    VAD --> StreamTokenizer["Streaming Audio Tokenizer"]
    
    subgraph "Step-Audio-Tokenizer"
        StreamTokenizer --> SemanticsExtr["Semantic Tokenization"]
        StreamTokenizer --> AcousticsExtr["Acoustic Tokenization"]
        SemanticsExtr & AcousticsExtr --> Interleaver["Token Interleaver"]
        Interleaver --> TokenStream["Interleaved Token Stream"]
    end
    
    subgraph "Step-Audio-Chat (LLM)"
        TokenStream --> Attention["Attention Mechanism"]
        Attention --> Decode["Token Decoding"]
        Decode --> ResponseTokens["Response Tokens\n(also dual-codebook format)"]
    end
    
    ResponseTokens --> SpeechDecoder["Speech Decoder"]
    SpeechDecoder --> Audio2["Audio Output"]
```

*Figure: Integration of Dual-Codebook Tokenization in Step-Audio System*

Sources: [README.md:67-76]()

## Benefits of the Dual-Codebook Approach

The dual-codebook architecture offers several advantages over single-codebook approaches:

1. **Comprehensive Representation**: Captures both semantic content and acoustic characteristics
2. **Efficient Compression**: Provides a more compact representation than raw audio while preserving essential information
3. **LLM Compatibility**: Converts audio into a token format that can be processed by language models
4. **Enhanced Generation Quality**: The preservation of acoustic details leads to more natural speech synthesis

The separation of semantic and acoustic information allows the system to:
- Better understand the content of speech (via semantic tokens)
- Preserve speaker characteristics, emotion, and prosody (via acoustic tokens)
- Generate responses with appropriate acoustic qualities based on context

Sources: [README.md:42-53](), [README.md:54-56]()

## Performance Metrics

The effectiveness of the dual-codebook tokenization can be evaluated through its resynthesis quality. When audio is tokenized and then immediately reconstructed without any processing by the LLM, the quality metrics show the information preservation capabilities of the system.

| Tokenization System | Chinese Test (CER %) | English Test (WER %) | Speaker Similarity (CN) | Speaker Similarity (EN) |
|---------------------|---------------------|----------------------|-------------------------|-------------------------|
| CosyVoice | 2.857 | 4.519 | 0.849 | 0.807 |
| Step-Audio-TTS-3B | **2.192** | **3.585** | 0.784 | 0.742 |

*Lower CER/WER is better, higher speaker similarity is better*

Sources: [README.md:447-473]()

## Conclusion

The Dual-Codebook Tokenization system represents a fundamental innovation in the Step-Audio framework. By effectively capturing both semantic and acoustic information through parallel tokenizers and interleaving their outputs, it enables the language model to process audio in a way that preserves the richness of human speech. This approach supports high-quality speech understanding and generation capabilities throughout the Step-Audio system.

---

# Page: Language Model

# Language Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



## Overview

The Language Model component, known as Step-Audio-Chat, is a 130B parameter foundation model that serves as the central intelligence processing core of the Step-Audio system. It handles both speech understanding and response generation by processing tokenized audio input, text input, and producing both text and audio token outputs. This page focuses specifically on the Language Model architecture, capabilities, and integration with other system components. For information about audio tokenization, see [Dual-Codebook Tokenization](#2.1), and for information about speech generation, see [Speech Decoder](#2.3).

Sources: [README.md:63-66]()

## Model Architecture and Specifications

Step-Audio-Chat is built upon the Step-1 foundation, a 130-billion parameter pretrained text-based large language model (LLM), further enhanced through audio continual pretraining to effectively process speech information and achieve accurate speech-text alignment. The model's architecture is specifically designed to handle interleaved audio tokens from the dual-codebook tokenization system.

```mermaid
flowchart TD
    subgraph "Step-Audio-Chat Architecture"
        direction TB
        
        AudioTokens["Audio Tokens\n(Interleaved Semantic & Acoustic)"]
        TextInput["Text Input"]
        
        subgraph "130B Parameter Model"
            TokenEmbedding["Token Embedding Layer"]
            Transformer["Transformer Blocks\n(Based on Step-1)"]
            OutputProjection["Output Projection Layer"]
        end
        
        ResponseText["Response Text"]
        ResponseTokens["Response Audio Tokens"]
        
        AudioTokens --> TokenEmbedding
        TextInput --> TokenEmbedding
        TokenEmbedding --> Transformer
        Transformer --> OutputProjection
        OutputProjection --> ResponseText
        OutputProjection --> ResponseTokens
    end
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class TokenEmbedding,Transformer,OutputProjection component;
```

Key specifications:
- 130 billion parameters
- Based on Step-1 foundation model
- Enhanced through audio-contextualized continual pretraining
- Processes both text and audio token streams
- Generates both text and audio token responses

Sources: [README.md:63-66]()

## Integration with Tokenization System

The language model receives tokenized audio through the dual-codebook framework, which combines semantic tokens (1024-entry codebook, 16.7Hz) and acoustic tokens (4096-entry codebook, 25Hz) in a 2:3 temporal interleaving ratio. This interleaved token representation allows the model to understand both the semantic content and acoustic characteristics of speech.

```mermaid
flowchart LR
    subgraph "Audio Processing Pipeline"
        AudioInput["Audio Input"] --> Tokenizer["Step-Audio-Tokenizer"]
        TextInput["Text Input"] --> LLM["Step-Audio-Chat\n(130B LLM)"]
        
        Tokenizer --> |"Semantic Tokens\n(1024 codebook, 16.7Hz)"| Interleaver["Token Interleaver"]
        Tokenizer --> |"Acoustic Tokens\n(4096 codebook, 25Hz)"| Interleaver
        
        Interleaver --> |"Interleaved Tokens\n(2:3 ratio)"| LLM
        
        LLM --> ResponseText["Generated Text"]
        LLM --> ResponseTokens["Response Audio Tokens"]
        
        ResponseTokens --> SpeechDecoder["Speech Decoder"]
        SpeechDecoder --> AudioOutput["Audio Output"]
    end
    
    classDef input fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef output fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class AudioInput,TextInput input;
    class Tokenizer,Interleaver,LLM,SpeechDecoder process;
    class ResponseText,AudioOutput output;
```

Sources: [README.md:58-61](), [README.md:55-57]()

## Capabilities and Processing Flow

Step-Audio-Chat functions as both a language understanding and generation model, with several key capabilities:

1. **Cross-modal understanding**: Processes both audio tokens and text input
2. **Multilingual support**: Handles Chinese, English, Japanese, and other languages
3. **Emotion recognition and generation**: Identifies and expresses emotional tones
4. **Dialect processing**: Works with various regional dialects
5. **Speech style control**: Supports variations in speech rate and prosodic styles

The model's processing flow integrates with the broader Step-Audio system as follows:

```mermaid
sequenceDiagram
    participant User
    participant VAD as "Voice Activity Detection"
    participant Tokenizer as "Step-Audio-Tokenizer"
    participant LLM as "Step-Audio-Chat LLM"
    participant Decoder as "Speech Decoder"
    
    User->>VAD: Speak
    VAD->>Tokenizer: Detected speech segments
    Tokenizer->>LLM: Interleaved audio tokens
    
    alt Text Input
        User->>LLM: Text prompt
    end
    
    LLM->>LLM: Process input
    LLM->>User: Text response
    LLM->>Decoder: Audio token response
    Decoder->>User: Synthesized speech
```

Sources: [README.md:42-53](), [README.md:68-72]()

## Training and Enhancement

The language model underwent several stages of development and enhancement:

1. **Foundation**: Built on Step-1, a 130B parameter text-based LLM
2. **Audio Continual Pretraining**: Enhanced with audio context to process speech information
3. **Supervised Fine-Tuning (SFT)**: Task-specific training for ASR and TTS capabilities
4. **Reinforcement Learning from Human Feedback (RLHF)**: Further refinement to enhance response quality and control of emotional expression, speech speed, dialect, and prosody

```mermaid
flowchart TD
    Step1["Step-1\n(130B Text LLM)"] --> AudioPretraining["Audio Continual Pretraining"]
    AudioPretraining --> SFT["Task-specific SFT\n(ASR & TTS)"]
    SFT --> RLHF["RLHF\n(Response Enhancement)"]
    RLHF --> FinalModel["Step-Audio-Chat\n(Final Model)"]
    
    classDef stage fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Step1,AudioPretraining,SFT,RLHF,FinalModel stage;
```

Sources: [README.md:74-76]()

## Deployment and Inference

### Resource Requirements

Step-Audio-Chat requires significant computational resources for deployment:

| Model | Setting (sample frequency) | GPU Minimum Memory |
|-------|----------------------------|-------------------|
| Step-Audio-Chat | 41.6Hz | 265GB |

Sources: [README.md:96-102]()

### vLLM Integration

For efficient inference, Step-Audio-Chat can be deployed using vLLM to enable tensor parallelism across multiple GPUs:

```mermaid
flowchart TD
    subgraph "vLLM Deployment"
        direction TB
        Input["API Input"] --> vLLMServer["vLLM Server"]
        
        subgraph "Tensor Parallelism"
            GPU1["GPU 1\n(Model Shard)"]
            GPU2["GPU 2\n(Model Shard)"]
            GPU3["GPU 3\n(Model Shard)"]
            GPU4["GPU 4\n(Model Shard)"]
        end
        
        vLLMServer --> GPU1
        vLLMServer --> GPU2
        vLLMServer --> GPU3
        vLLMServer --> GPU4
        
        GPU1 --> Output["API Response"]
        GPU2 --> Output
        GPU3 --> Output
        GPU4 --> Output
    end
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class GPU1,GPU2,GPU3,GPU4,vLLMServer component;
```

**Important Note**: When using vLLM for Step-Audio-Chat:
- The official vLLM does not currently support the Step-1 model architecture
- A development branch is available at [stepfun-ai/vllm](https://github.com/stepfun-ai/vllm/tree/add-step1-model)
- A custom flash attention library is required due to the ALIBI attention mechanism variant
- Audio input is not supported when using vLLM for inference

Sources: [README.md:197-212]()

## Performance Benchmarks

Step-Audio-Chat has been benchmarked against other models on various speech understanding and generation tasks:

### ASR Performance (Character Error Rate)

| Dataset | Step-Audio-Chat | Whisper Large-v3 | Qwen2-Audio | GLM-4-voice Chat |
|---------|----------------|------------------|-------------|------------------|
| Aishell-1 | 1.95 | 5.14 | 1.53 | 226.47 |
| Librispeech test-clean | 3.11 | 1.9 | 1.6 | 75.39 |
| Librispeech test-other | 8.44 | 3.65 | 3.6 | 80.3 |
| Average across datasets | 5.89 | 7.28 | 4.32 | 146.74 |

### Audio Question Text Answer (AQTA) Performance

On the StepEval-Audio-360 benchmark, Step-Audio-Chat demonstrates strong performance:

| Model | Factuality (% ↑) | Relevance (% ↑) | Chat Score ↑ |
|-------|-----------------|-----------------|-------------|
| Step-Audio-Chat | 66.4 | 75.2 | 4.11 |
| GLM4-Voice | 54.7 | 66.4 | 3.49 |
| Qwen2-Audio | 22.6 | 26.3 | 2.27 |

Sources: [README.md:218-322](), [README.md:479-532]()

## Conclusion

Step-Audio-Chat forms the intelligent core of the Step-Audio system, processing tokenized audio input and generating both text and synthesized speech responses. With 130 billion parameters and specialized training for audio understanding, the model enables sophisticated speech interactions with multilingual support, emotional expression, and style control. While requiring significant computational resources, it can be deployed efficiently using vLLM for tensor parallelism across multiple GPUs.

---

# Page: Speech Decoder

# Speech Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JP.md](README_JP.md)

</details>



The Speech Decoder is a critical component of the Step-Audio system, responsible for converting discrete speech tokens (containing both semantic and acoustic information) into continuous time-domain waveforms that represent natural speech. It serves as the final stage in the audio generation pipeline, transforming the tokens generated by the Step-Audio-Chat large language model (LLM) into audible speech.

For information about the tokenization process that creates the tokens consumed by the Speech Decoder, see [Dual-Codebook Tokenization](#2.1). For details on the real-time inference pipeline that includes the Speech Decoder, see [Real-time Inference Pipeline](#2.4).

## Architecture Overview

The Speech Decoder employs a two-stage architecture that efficiently transforms discrete token sequences into high-quality audio:

1. **Flow Matching Model**: Transforms discrete tokens into intermediate representations
2. **Neural Vocoder**: Converts these representations into time-domain audio waveforms

This hybrid approach balances generation quality with computational efficiency to enable real-time speech synthesis.

### Architecture Diagram

```mermaid
flowchart TD
    subgraph "Speech Decoder"
        direction LR
        TokensIn["Interleaved Tokens\n(Semantic + Acoustic)"] --> FlowMatch["Flow Matching Model"]
        FlowMatch --> MelSpec["Mel Spectrogram\nRepresentation"]
        MelSpec --> Vocoder["Neural Vocoder"]
        Vocoder --> AudioOut["Audio Waveform"]
    end

    style TokensIn fill:#f9f9f9,stroke:#333,stroke-width:1px
    style AudioOut fill:#f9f9f9,stroke:#333,stroke-width:1px
    style FlowMatch fill:#f9f9f9,stroke:#333,stroke-width:1px
    style MelSpec fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Vocoder fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: README.md:67-68

## Token Processing Flow

The Speech Decoder processes interleaved semantic and acoustic tokens using a dual-code approach. This interleaving strategy enables the model to leverage both the linguistic content (from semantic tokens) and the acoustic characteristics (from acoustic tokens) during speech synthesis.

### Token Processing Pipeline

```mermaid
flowchart LR
    subgraph "Step-Audio-Chat LLM"
        LLMOutput["Response Tokens"]
    end

    subgraph "Speech Decoder"
        direction TB
        LLMOutput --> TokenProcessor["TokenProcessor"]
        
        subgraph "FlowMatchingModel"
            TokenProcessor --> SequenceEncoder["SequenceEncoder"]
            SequenceEncoder --> DiffusionProcess["DiffusionProcess"]
            DiffusionProcess --> MelGenerator["MelGenerator"]
        end
        
        subgraph "NeuralVocoder"
            MelGenerator --> SpectrogramConverter["SpectrogramConverter"]
            SpectrogramConverter --> WaveformSynthesizer["WaveformSynthesizer"]
        end
        
        WaveformSynthesizer --> AudioWaveform["AudioWaveform"]
    end
    
    AudioWaveform --> Output["Audio Output"]
    
    style LLMOutput fill:#f9f9f9,stroke:#333,stroke-width:1px
    style TokenProcessor fill:#f9f9f9,stroke:#333,stroke-width:1px
    style SequenceEncoder fill:#f9f9f9,stroke:#333,stroke-width:1px
    style DiffusionProcess fill:#f9f9f9,stroke:#333,stroke-width:1px
    style MelGenerator fill:#f9f9f9,stroke:#333,stroke-width:1px
    style SpectrogramConverter fill:#f9f9f9,stroke:#333,stroke-width:1px
    style WaveformSynthesizer fill:#f9f9f9,stroke:#333,stroke-width:1px
    style AudioWaveform fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Output fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: README.md:67-68

## Flow Matching Model

The Flow Matching Model is responsible for transforming the discrete token sequences into continuous representations that can be processed by the vocoder. Flow matching is a generative modeling technique that defines continuous paths between data distributions.

In this context, the model learns to transform the discrete token embeddings into continuous mel-spectrogram representations through a series of transformations governed by ordinary differential equations (ODEs).

### Key characteristics:

- Maps discrete tokens to continuous acoustic features
- Preserves the semantic meaning and acoustic characteristics from the input tokens
- Produces high-quality intermediate representations for the vocoder

Sources: README.md:67-68

## Neural Vocoder

The Neural Vocoder takes the continuous representations produced by the Flow Matching Model and converts them into time-domain waveforms. This component is responsible for the final audio quality, including aspects such as:

- Natural-sounding speech
- Appropriate prosody and intonation
- Clean audio without artifacts

The vocoder ensures that the generated speech maintains high intelligibility and naturalness, which are critical for human-like speech synthesis.

Sources: README.md:67-68

## Dual-Code Interleaving and Training

The Speech Decoder is trained using a dual-code interleaving approach, which is essential for its ability to process the interleaved semantic and acoustic tokens produced by the Dual-Codebook Tokenization system.

### Dual-Code Interleaving

The tokens from the semantic and acoustic tokenizers are interleaved in a specific ratio (2:3) to ensure that both linguistic and acoustic information are properly represented:

| Tokenizer Type | Codebook Size | Sampling Rate | Interleaving Ratio |
|----------------|---------------|---------------|-------------------|
| Semantic       | 1024          | 16.7Hz        | 2                 |
| Acoustic       | 4096          | 25Hz          | 3                 |

This precise interleaving ensures that the Speech Decoder has access to both the content (what is being said) and the acoustic characteristics (how it should sound).

```mermaid
graph LR
    subgraph "Token Sequence"
        S1["S1"] --> A1["A1"]
        A1 --> A2["A2"]
        A2 --> A3["A3"]
        A3 --> S2["S2"]
        S2 --> A4["A4"]
        A4 --> A5["A5"]
        A5 --> A6["A6"]
        A6 --> S3["S3"]
    end
    
    subgraph "Legend"
        SL["S = Semantic Token"]
        AL["A = Acoustic Token"]
    end
    
    style S1 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style S2 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style S3 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style A1 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style A2 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style A3 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style A4 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style A5 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style A6 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style SL fill:#f9f9f9,stroke:#333,stroke-width:1px
    style AL fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: README.md:59-61, README_CN.md:69

## Real-time Performance

The Speech Decoder is optimized for real-time waveform generation, which is crucial for interactive speech applications. The combination of flow matching with neural vocoding provides an effective balance between generation quality and computational efficiency.

Performance characteristics:

- Real-time audio generation at 41.6Hz sampling frequency
- Required GPU memory: Part of the overall Step-Audio system requirements
- Support for various prosodic styles, emotions, and languages

Sources: README.md:55, README.md:96-102

## Integration with Step-Audio System

The Speech Decoder works as part of a larger pipeline in the Step-Audio system, receiving tokens from the LLM and producing audio output. It integrates with the Controller module in the real-time inference pipeline to ensure seamless coordination between various components.

```mermaid
flowchart TD
    subgraph "Step-Audio Pipeline"
        Input["Audio/Text Input"] --> Tokenizer["Step-Audio-Tokenizer"]
        Tokenizer --> LLM["Step-Audio-Chat LLM"]
        
        LLM --> ResponseText["Text Output"]
        LLM --> ResponseTokens["Response Tokens"]
        
        ResponseTokens --> SpeechDecoder["Speech Decoder"]
        SpeechDecoder --> AudioOut["Audio Output"]
        
        ResponseText --> TTS["Step-Audio-TTS-3B"]
        TTS --> AudioOut
    end
    
    Controller["Controller Module"] --> SpeechDecoder
    Controller --> LLM
    
    style Input fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Tokenizer fill:#f9f9f9,stroke:#333,stroke-width:1px
    style LLM fill:#f9f9f9,stroke:#333,stroke-width:1px
    style ResponseText fill:#f9f9f9,stroke:#333,stroke-width:1px
    style ResponseTokens fill:#f9f9f9,stroke:#333,stroke-width:1px
    style SpeechDecoder fill:#f9f9f9,stroke:#333,stroke-width:1px
    style AudioOut fill:#f9f9f9,stroke:#333,stroke-width:1px
    style TTS fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Controller fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: README.md:70-76

## Key Capabilities and Features

The Speech Decoder, through its integration with the broader Step-Audio system, supports a wide range of capabilities:

- **Multilingual support**: Capable of generating speech in multiple languages including Chinese, English, and Japanese
- **Emotion control**: Supports various emotional tones (joy, sadness, anger)
- **Dialect support**: Can reproduce regional dialects like Cantonese and Sichuanese
- **Speed adjustment**: Allows for controlling the speed of speech output
- **Prosodic styles**: Supports specialized styles like rap and a cappella humming

These capabilities are enabled by the dual-code interleaving approach, which preserves both semantic content and acoustic characteristics throughout the generation process.

Sources: README.md:44-52

## Conclusion

The Speech Decoder is a sophisticated component of the Step-Audio system that transforms discrete token sequences into natural-sounding speech. Its hybrid architecture combining flow matching with neural vocoding enables real-time speech synthesis with high quality and naturalness. Through the dual-code interleaving approach, it effectively leverages both semantic and acoustic information to produce expressive and controllable speech output.

---

# Page: Real-time Inference Pipeline

# Real-time Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



## Purpose and Scope

The real-time inference pipeline is the core operational framework that enables Step-Audio to process audio input, understand content, and generate appropriate responses in real time. This document explains the architecture and components of this pipeline, focusing on how the system manages streaming audio data, orchestrates parallel processing, and coordinates between multiple subsystems to achieve fluid conversational interactions.

For information about the dual-codebook tokenization approach used to encode audio, see [Dual-Codebook Tokenization](#2.1). For details about the language model that processes the tokenized audio, see [Language Model](#2.2). For information about the speech decoder that converts tokens back to audio, see [Speech Decoder](#2.3).

Sources: [README.md:70-73]()

## Pipeline Overview

The Step-Audio real-time inference pipeline is designed to support interactive, low-latency audio conversations while managing the computational complexity of processing audio through large language models. The system employs several optimization techniques, including streaming tokenization, speculative generation, and context compression to achieve responsive performance.

```mermaid
flowchart TB
    subgraph "User Interaction"
        Audio["Audio Input"]
        Response["Audio Output"]
    end

    subgraph "Real-time Inference Pipeline"
        Controller["Controller Module"]
        
        subgraph "Input Processing"
            VAD["Voice Activity Detection"]
            StreamTokenizer["Streaming Audio Tokenizer"]
        end
        
        subgraph "Core Processing"
            LLM["Step-Audio-Chat (130B)"]
            SpecGen["Speculative Response Generation"]
        end
        
        subgraph "Output Generation"
            SpeechDecoder["Speech Decoder"]
            FlowMatch["Flow Matching Model"]
            Vocoder["Neural Vocoder"]
        end
        
        ContextManager["Context Manager"]
    end
    
    Audio --> VAD
    VAD --> Controller
    Controller --> StreamTokenizer
    StreamTokenizer --> Controller
    Controller --> LLM
    Controller --> ContextManager
    ContextManager --> LLM
    Controller --> SpecGen
    LLM --> SpecGen
    SpecGen --> Controller
    Controller --> SpeechDecoder
    SpeechDecoder --> FlowMatch
    FlowMatch --> Vocoder
    Vocoder --> Response
```

The pipeline is orchestrated by the Controller module, which manages state transitions and ensures coordinated processing across all components. Input audio is processed through Voice Activity Detection and tokenization before being sent to the large language model. The system maintains conversation context while generating responses that are converted back to audio through the speech decoder.

Sources: [README.md:70-73](), [README_CN.md:72-81]()

## Controller Module

The Controller module serves as the central coordinator of the real-time inference pipeline. It manages the overall state of the conversation, orchestrates data flow between components, and implements optimization strategies that enable real-time performance.

### Key Responsibilities

1. **State Management**: Tracks the current state of the conversation (listening, processing, responding)
2. **Component Coordination**: Ensures synchronized operation between subsystems
3. **Speculative Generation**: Manages the speculative response generation process with a 40% commit rate
4. **Error Handling**: Provides graceful recovery from processing errors
5. **Real-time Optimization**: Implements strategies to minimize latency

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Listening: User speaks
    Listening --> Processing: Speech detected
    Processing --> Responding: Generate response
    Responding --> Idle: Response complete
    
    state Processing {
        [*] --> Tokenization
        Tokenization --> ContextUpdate
        ContextUpdate --> LLMProcessing
        LLMProcessing --> [*]
    }
    
    state Responding {
        [*] --> SpeculativeGeneration
        SpeculativeGeneration --> ResponseCommit: 40% commit rate
        ResponseCommit --> SpeechSynthesis
        SpeechSynthesis --> [*]
    }
```

The Controller implements a state machine that transitions between different operational modes based on user input and system processing status. It coordinates with the Voice Activity Detection system to identify when users are speaking and manages the flow of information through the tokenization, language modeling, and speech synthesis components.

Sources: [README.md:70-73](), [README_CN.md:72-81]()

## Key Subsystems

### Voice Activity Detection (VAD)

The Voice Activity Detection subsystem monitors incoming audio streams to detect when a user is speaking. It identifies speech segments and helps the Controller determine when to begin processing user input.

Key functions:
- Real-time detection of speech onset and offset
- Filtering out background noise
- Identifying when a user has finished speaking

### Streaming Audio Tokenizer

The Streaming Audio Tokenizer converts raw audio input into tokenized representations that can be processed by the language model. It implements the dual-codebook approach described in [Dual-Codebook Tokenization](#2.1).

```mermaid
flowchart LR
    Audio["Raw Audio Input"] --> SignalProc["Signal Processing"]
    SignalProc --> ParallelEnc["Parallel Encoding"]
    
    subgraph "Tokenization Process"
        ParallelEnc --> Semantic["Semantic Tokenizer<br>(1024 codebook, 16.7Hz)"]
        ParallelEnc --> Acoustic["Acoustic Tokenizer<br>(4096 codebook, 25Hz)"]
        
        Semantic --> STokens["Semantic Tokens"]
        Acoustic --> ATokens["Acoustic Tokens"]
        
        STokens & ATokens --> Interleaver["Token Interleaver<br>(2:3 ratio)"]
        Interleaver --> Tokens["Interleaved Tokens"]
    end
    
    Tokens --> StreamBuffer["Streaming Token Buffer"]
    StreamBuffer --> LLM["To Language Model"]
```

The tokenizer processes audio in chunks as it arrives, enabling real-time processing without waiting for complete utterances. It maintains a buffer of tokens that is continuously updated and fed to the language model.

Sources: [README.md:58-61](), [README_CN.md:59-62]()

### Large Language Model Integration

The Step-Audio language model (130B parameters) processes tokenized audio input and generates appropriate responses. The integration with the real-time pipeline involves:

1. **Efficient Token Processing**: Handling the interleaved semantic and acoustic tokens
2. **Incremental Processing**: Processing tokens as they become available
3. **Context-Aware Generation**: Maintaining conversation context across turns
4. **Speculative Generation**: Generating potential responses before the user has finished speaking

### Speech Decoder

The Speech Decoder converts the token-based outputs from the language model back into audio. It combines a flow matching model with a neural vocoder to generate high-quality speech in real time.

```mermaid
flowchart LR
    Tokens["Response Tokens"] --> TokenProc["Token Processor"]
    TokenProc --> Flow["Flow Matching Model"]
    Flow --> MelSpec["Mel Spectrogram"]
    MelSpec --> Vocoder["Neural Vocoder"]
    Vocoder --> Audio["Audio Output"]
```

The Speech Decoder implements optimizations for real-time synthesis, balancing quality with responsiveness to maintain natural conversation flow.

Sources: [README.md:67-69](), [README_CN.md:68-70]()

### Context Manager

The Context Manager maintains the conversation history and state, enabling coherent multi-turn interactions. It implements a 14:1 compression ratio for efficient context representation, balancing memory usage with conversational coherence.

Key functions:
- Storing previous user inputs and system responses
- Compressing context information for efficient processing
- Providing relevant context to the language model
- Managing cross-modal alignment between audio and text

Sources: [README.md:70-73](), [README_CN.md:72-81]()

## Optimization Techniques

### Speculative Response Generation

The Step-Audio pipeline implements speculative response generation to reduce perceived latency. This technique involves:

1. Predicting potential user intents before they finish speaking
2. Pre-generating partial responses based on these predictions
3. Committing or discarding these speculative responses based on the final user input

With a 40% commit rate, the system can significantly reduce response time for common conversation patterns while maintaining accuracy.

### Streaming-Aware Architecture

The pipeline is designed from the ground up to support streaming operations:

1. **Chunk-Based Processing**: All components can process partial data
2. **Progressive Output**: Response generation begins before complete input processing
3. **Parallel Operations**: Multiple subsystems operate concurrently
4. **Dynamic Resource Allocation**: Processing resources are allocated based on current demands

### Context Compression

The system implements a 14:1 compression ratio for context management, enabling efficient storage and retrieval of conversation history without overwhelming the language model's context window.

## Implementation and Usage

The real-time inference pipeline is accessible through multiple interfaces:

1. **Web Interface**: Through the Gradio-based chat interface in `app.py`
2. **Command Line**: Using the offline inference script for end-to-end processing
3. **vLLM Server**: For distributed inference with tensor parallelism

For most real-time applications, the web interface provides the most accessible entry point to the system's capabilities.

```mermaid
flowchart TD
    subgraph "User Interfaces"
        Gradio["Gradio Web Interface<br>(app.py)"]
        CLI["Command Line Interface<br>(offline_inference.py)"]
        VLLM["vLLM Server"]
    end
    
    subgraph "Real-time Pipeline Components"
        Controller["Controller"]
        VAD["Voice Activity Detection"]
        Tokenizer["Streaming Audio Tokenizer"]
        LLM["Step-Audio-Chat LLM"]
        Decoder["Speech Decoder"]
        Context["Context Manager"]
    end
    
    Gradio --> |"Invokes"| Controller
    CLI --> |"Invokes"| Controller
    VLLM --> |"Serves"| LLM
    
    Controller --> VAD
    Controller --> Tokenizer
    Controller --> LLM
    Controller --> Decoder
    Controller --> Context
```

Sources: [README.md:164-196]()

## Performance Considerations

The real-time inference pipeline is designed to balance responsiveness with quality:

1. **Hardware Requirements**: The full pipeline requires significant GPU resources (265GB for the LLM component)
2. **Distributed Processing**: For production deployments, distributed inference using vLLM is recommended
3. **Latency Management**: Various optimizations help maintain conversational fluidity
4. **Quality Trade-offs**: Configuration options allow balancing between audio quality and response time

For development and testing with limited resources, the system can be configured to use cached or pre-processed inputs to reduce computational requirements.

Sources: [README.md:95-107]()

## Conclusion

The real-time inference pipeline is a sophisticated orchestration system that enables Step-Audio to provide fluid, natural conversational interactions. By coordinating multiple specialized components and implementing various optimization techniques, it achieves the responsiveness necessary for practical deployment while maintaining high-quality audio understanding and generation.

The pipeline's modular design allows for ongoing improvements to individual components without disrupting the overall architecture, providing a foundation for future enhancements to the Step-Audio system.

---

# Page: Training and RLHF

# Training and RLHF

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/rlhf.png](assets/rlhf.png)

</details>



This document explains the training processes used in Step-Audio, with a particular focus on the post-training phase where Reinforcement Learning from Human Feedback (RLHF) is applied to enhance model capabilities. For information about the overall architecture, see [System Architecture](#2), and for deployment and usage information, see [Usage](#5).

## 1. Training Pipeline Overview

The Step-Audio model training follows a multi-stage approach, combining large-scale pretraining with targeted fine-tuning and reinforcement learning techniques.

```mermaid
flowchart TB
    subgraph "Training Pipeline"
        direction TB
        subgraph "Pretraining Phase"
            Step1["Step-1 Foundation<br>(130B Text LLM)"] --> AudioContinual["Audio Continual<br>Pretraining"]
        end
        
        subgraph "SFT Phase"
            AudioContinual --> SFTTTS["TTS-Specific SFT"]
            AudioContinual --> SFTASR["ASR-Specific SFT"]
            AudioContinual --> SFTAQTA["AQTA-Specific SFT"]
        end
        
        subgraph "RLHF Phase"
            SFTAQTA --> DataCollection["Human Feedback<br>Data Collection"]
            DataCollection --> RewardModel["Reward Model<br>Training"]
            RewardModel --> PPO["PPO Training<br>Policy Optimization"]
        end
    end
    
    PPO --> FinalModel["Step-Audio-Chat<br>(130B Fine-tuned Model)"]
    
    SFTTTS --> TTSModel["Step-Audio-TTS<br>(Generator for TTS data)"]
    
    TTSModel --> TTS3B["Step-Audio-TTS-3B<br>(3B Efficient Model)"]
```

Sources: [README.md:72-77]()

### 1.1 Audio Continual Pretraining

The initial training stage builds upon Step-1, a 130B parameter foundation model pretrained on text data. This model undergoes audio continual pretraining to enhance its ability to process speech information and achieve accurate speech-text alignment.

The audio continual pretraining phase focuses on teaching the model to understand the interleaved token representation from the dual-codebook tokenization framework.

Sources: [README.md:62-66]()

### 1.2 Supervised Fine-Tuning (SFT)

Following pretraining, the model undergoes task-specific supervised fine-tuning for different applications:

1. **ASR Fine-Tuning**: Optimizes the model for Automatic Speech Recognition tasks
2. **TTS Fine-Tuning**: Enhances Text-to-Speech capabilities
3. **AQTA Fine-Tuning**: Improves Audio-Question-Text-Answer performance using diversified high-quality datasets

Sources: [README.md:74-75]()

## 2. RLHF Methodology

RLHF is a critical component in improving response quality and enabling fine-grained control over various speech characteristics. The RLHF process enhances the model's ability to follow complex instructions and generate more natural, contextually appropriate responses.

```mermaid
flowchart TD
    subgraph "RLHF Pipeline"
        subgraph "Data Collection"
            HumanEvaluators["Human Evaluators"] --> FeedbackData["Feedback Dataset"]
            Prompts["Audio/Text Prompts"] --> ModelResponses["Model Responses"]
            ModelResponses --> HumanEvaluators
        end
        
        subgraph "Reward Modeling"
            FeedbackData --> RewardTraining["Reward Model Training"]
            RewardTraining --> RewardModel["Trained Reward Model"]
        end
        
        subgraph "Policy Optimization"
            InitialPolicy["SFT Policy"] --> PPOTraining["PPO Training Loop"]
            RewardModel --> PPOTraining
            PPOTraining --> RLHFPolicy["Optimized Policy"]
        end
    end
    
    RLHFPolicy --> ControlCapabilities["Enhanced Control Capabilities"]
    
    subgraph "Control Features"
        ControlCapabilities --> Emotional["Emotional Expression"]
        ControlCapabilities --> Speed["Speech Speed"]
        ControlCapabilities --> Dialect["Dialect/Accent"]
        ControlCapabilities --> Prosody["Prosodic Style"]
    end
```

Sources: [README.md:74-76]()

### 2.1 Data Collection and Preparation

The RLHF process begins with collecting human feedback on model-generated responses to a diverse set of prompts. This feedback is used to train a reward model that can distinguish high-quality responses from lower-quality ones.

The process includes:
1. Generating responses to a variety of audio/text prompts
2. Having human evaluators assess these responses
3. Creating paired comparisons to establish preference data

Sources: [README.md:74-76]()

### 2.2 Reward Model Training

The reward model is trained to predict human preferences based on the collected feedback data. This model assigns scores to potential responses, helping guide the policy optimization process toward generating more human-preferred outputs.

Sources: [README.md:74-76]()

### 2.3 Policy Optimization

The final stage of RLHF uses Proximal Policy Optimization (PPO) to fine-tune the SFT model. In this process:

1. The model generates multiple response candidates
2. The reward model evaluates these candidates
3. PPO updates the policy to maximize reward while staying close to the initial policy
4. The process iterates until convergence

This optimization results in a model that produces higher-quality responses aligned with human preferences.

Sources: [README.md:74-76]()

## 3. Feature-Specific Training

Step-Audio's training process enables fine-grained control over various speech characteristics. This control is achieved through instruction-based design and targeted training with specific datasets.

### 3.1 Emotional Expression Control

Training for emotional expression control allows Step-Audio to generate speech with different emotional tones, including:
- Joy
- Sadness
- Anger
- Neutral

The training process involves both SFT with emotionally-labeled data and RLHF to refine the emotional expression capabilities based on human feedback.

Sources: [README.md:44-52](), [README.md:74-76]()

### 3.2 Speech Speed Control

The model is trained to adjust speech rate according to instructions, enabling users to request faster or slower speech. This capability requires specific training on speed-varied speech samples and RLHF to ensure natural-sounding speech at different rates.

Sources: [README.md:44-52](), [README.md:74-76]()

### 3.3 Dialect and Prosodic Style Control

Step-Audio supports various regional dialects (e.g., Cantonese, Sichuanese) and special prosodic styles (e.g., rap, a cappella humming). These capabilities are developed through:

1. Training on dialect-specific datasets
2. Special SFT for prosodic styles
3. RLHF to refine the natural expression of dialects and styles

This training enables the creation of voice outputs with specific regional characteristics or artistic styles while maintaining natural speech quality.

Sources: [README.md:50-52](), [README.md:74-76]()

## 4. Generative Data Engine

A key innovation in Step-Audio's training process is the Generative Data Engine, which leverages the 130B parameter model to generate high-quality audio data for training the more efficient Step-Audio-TTS-3B model.

```mermaid
flowchart LR
    subgraph "Generative Data Engine"
        Step130B["Step-Audio<br>(130B Model)"] -->|"Generates High-Quality<br>Audio Data"| SyntheticData["Synthetic<br>Training Data"]
        SyntheticData -->|"Training Input"| TTS3B["Step-Audio-TTS-3B<br>(3B Efficient Model)"]
        HumanFeedback["Human Feedback Loop"] -->|"Quality Assessment"| SyntheticData
        TTS3B -->|"Performance Evaluation"| HumanFeedback
    end
    
    subgraph "Traditional Approach"
        ManualCollection["Manual Data<br>Collection"] -->|"Time-consuming<br>Limited Scale"| TraditionalTTS["Traditional<br>TTS Models"]
    end
    
    Step130B -->|"RLHF"| EnhancedStep130B["Enhanced<br>Step-Audio"]
    TTS3B -->|"Instruction<br>Following Capabilities"| EnhancedTTS3B["Enhanced<br>Step-Audio-TTS-3B"]
```

This approach eliminates the traditional reliance on manual data collection for TTS training, enabling:
1. Larger-scale training data generation
2. Enhanced instruction-following capabilities
3. More diverse voice characteristics

Sources: [README.md:48-49]()

## 5. Evaluation and Benchmark Results

The effectiveness of the training and RLHF processes is demonstrated in the benchmark results, which show Step-Audio-Chat's superior performance in various metrics:

### 5.1 ASR Performance

Step-Audio's ASR performance is competitive with specialized ASR models:

| Dataset | Step-Audio Pretrain | Step-Audio-Chat |
|---------|---------------------|-----------------|
| Aishell-1 | 0.87 (Best) | 1.95 |
| Aishell-2 iOS | 2.91 | 3.57 |
| Librispeech test-clean | 2.36 | 3.11 |

Sources: [README.md:238-322]()

### 5.2 TTS Performance

The TTS performance shows high content consistency:

| Model | test-zh CER (%) | test-en WER (%) |
|-------|-----------------|-----------------|
| GLM-4-Voice | 2.19 | 2.91 |
| MinMo | 2.48 | 2.90 |
| Step-Audio | 1.53 (Best) | 2.71 (Best) |

Sources: [README.md:327-358]()

### 5.3 AQTA Chat Performance

The RLHF process significantly enhances the model's chat capabilities:

| Model | Factuality (%) | Relevance (%) | Chat Score |
|-------|---------------|---------------|------------|
| GLM4-Voice | 54.7 | 66.4 | 3.49 |
| Qwen2-Audio | 22.6 | 26.3 | 2.27 |
| Step-Audio-Chat | 66.4 (Best) | 75.2 (Best) | 4.11 (Best) |

Sources: [README.md:483-519]()

## 6. Summary

The training and RLHF methodology employed in Step-Audio represents a comprehensive approach to developing a unified speech interaction framework. The process builds on a strong foundation model and progressively enhances capabilities through continual pretraining, supervised fine-tuning, and reinforcement learning from human feedback.

The RLHF component is particularly critical for enabling the fine-grained control capabilities that distinguish Step-Audio, allowing for emotional expression, speech speed adjustment, dialect variation, and prosodic style control. The innovative Generative Data Engine further enhances the training process by creating high-quality synthetic data, reducing reliance on manual data collection.

These training methods collectively result in a model that demonstrates state-of-the-art performance across ASR, TTS, and AQTA tasks, as verified by extensive benchmark evaluations.

Sources: [README.md:42-52](), [README.md:74-76]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stepaudio.py](stepaudio.py)
- [utils.py](utils.py)

</details>



This page documents the core software components that form the foundation of the Step-Audio system. It provides an overview of the central classes and their relationships that power the audio processing, language model inference, and text-to-speech capabilities. For detailed information about the overall system architecture, please refer to [System Architecture](#2), and for specific usage instructions, see [Usage](#5).

## Component Overview

The Step-Audio system is built around three primary components that work together to provide its audio understanding and speech generation capabilities:

```mermaid
flowchart TD
    subgraph "Core Components"
        SA["StepAudio Class<br>(Main Orchestrator)"]
        SAT["StepAudioTokenizer<br>(Dual-codebook audio encoding)"]
        SATT["StepAudioTTS<br>(Text-to-Speech)"]
        LLM["Step-Audio-Chat LLM<br>(130B parameters)"]
    end

    subgraph "Utilities"
        Utils["Audio Processing Utilities<br>(Loading, Resampling, Normalization)"]
    end

    subgraph "Input/Output"
        AudioIn["Audio Input"]
        TextIn["Text Input"]
        AudioOut["Audio Output"]
        TextOut["Text Response"]
    end

    AudioIn --> SA
    TextIn --> SA
    SA --> SAT
    SA --> LLM
    SA --> SATT
    SAT --> LLM
    SATT --> AudioOut
    SA --> TextOut
    Utils --> SA
    Utils --> SAT
    Utils --> SATT
```

Sources: [stepaudio.py:12-75](), [utils.py:15-155]()

## StepAudio Class

The `StepAudio` class serves as the central orchestrator for the entire system, coordinating the audio tokenization, language model inference, and speech generation processes.

### Initialization and Structure

```mermaid
classDiagram
    class StepAudio {
        +__init__(tokenizer_path, tts_path, llm_path)
        +llm_tokenizer
        +encoder: StepAudioTokenizer
        +decoder: StepAudioTTS
        +llm: AutoModelForCausalLM
        +__call__(messages, speaker_id, speed_ratio, volumn_ratio)
        +encode_audio(audio_path)
        +apply_chat_template(messages)
    }
```

The `StepAudio` class initializes and holds references to three core components:

1. **Audio Tokenizer (`encoder`)**: Converts audio input into token sequences
2. **Language Model (`llm`)**: Processes tokenized audio and text to generate responses
3. **Text-to-Speech (`decoder`)**: Converts generated text into spoken audio

During initialization, the class:
- Loads the CUDA library for optimized inference
- Initializes the transformers tokenizer for the language model
- Creates instances of the audio tokenizer and TTS components
- Loads the language model with BF16 precision

Sources: [stepaudio.py:12-25]()

### Key Methods

The class provides several key methods:

#### 1. `__call__`: Main Processing Pipeline

```mermaid
sequenceDiagram
    participant Client
    participant StepAudio
    participant ChatTemplate
    participant LLM
    participant TTS
    participant Utils

    Client->>StepAudio: __call__(messages, speaker_id, speed_ratio, volumn_ratio)
    StepAudio->>ChatTemplate: apply_chat_template(messages)
    ChatTemplate-->>StepAudio: text_with_audio
    StepAudio->>LLM: generate(token_ids)
    LLM-->>StepAudio: outputs
    StepAudio->>TTS: decoder(output_text, speaker_id)
    TTS-->>StepAudio: output_audio, sr
    
    alt speed_ratio != 1.0
        StepAudio->>Utils: speech_adjust(output_audio, sr, speed_ratio)
        Utils-->>StepAudio: adjusted_audio
    end
    
    alt volumn_ratio != 1.0
        StepAudio->>Utils: volumn_adjust(output_audio, volumn_ratio)
        Utils-->>StepAudio: adjusted_audio
    end
    
    StepAudio-->>Client: output_text, output_audio, sr
```

This method processes a list of messages (which can contain text or audio), generates a response using the language model, and then synthesizes speech for the response. It supports adjusting the speed and volume of the output audio.

Sources: [stepaudio.py:27-46]()

#### 2. `encode_audio`: Audio Tokenization

This method takes an audio file path, loads the audio, and uses the tokenizer to convert it into tokens that can be processed by the language model.

Sources: [stepaudio.py:48-51]()

#### 3. `apply_chat_template`: Message Formatting

This method formats a list of messages into a text string with proper delimiters that the language model can understand. It handles both text and audio content:
- For text content, it adds appropriate role markers and delimiters
- For audio content, it encodes the audio into tokens and includes them in the template

Sources: [stepaudio.py:53-74]()

## StepAudioTTS

The `StepAudioTTS` class provides text-to-speech capabilities, including voice cloning functionality. For detailed information about this component, see [StepAudioTTS](#3.2).

Within the `StepAudio` class, the TTS component (referenced as `decoder`) is used to:
1. Convert generated text responses into audio
2. Apply different speaker voices based on the specified speaker ID
3. Generate natural-sounding speech with proper emotional inflection

Sources: [stepaudio.py:19](), [stepaudio.py:41]()

## Audio Processing Utilities

The system includes several utility functions for audio processing that support the core components:

| Function | Purpose |
|----------|---------|
| `load_audio` | Loads audio files and converts to the required format |
| `speech_adjust` | Modifies the speech speed using sox transformation |
| `volumn_adjust` | Adjusts the volume of audio output |
| `trim_silence` | Removes silence from audio while preserving context |
| `energy_norm_fn` | Normalizes audio energy for consistent volume |
| `resample_audio` | Changes the sample rate of audio |

These utilities are called by the core components to process audio inputs and outputs, ensuring consistent quality and format throughout the pipeline.

Sources: [utils.py:15-155]()

## Component Interaction Flow

The following diagram illustrates how the components interact during a complete conversation cycle:

```mermaid
flowchart LR
    subgraph "Input Phase"
        AudioInput["Audio Input"]
        TextInput["Text Input"]
    end

    subgraph "StepAudio Processing"
        ApplyTemplate["apply_chat_template()"]
        EncodeAudio["encode_audio()"]
        LLMInference["LLM Inference"]
    end

    subgraph "Output Phase"
        TextOutput["Text Response"]
        AudioOutput["Speech Synthesis"]
        PostProcess["Post-processing<br>(Speed/Volume Adjustment)"]
    end

    AudioInput --> EncodeAudio
    EncodeAudio --> ApplyTemplate
    TextInput --> ApplyTemplate
    ApplyTemplate --> LLMInference
    LLMInference --> TextOutput
    TextOutput --> AudioOutput
    AudioOutput --> PostProcess
```

Sources: [stepaudio.py:27-74]()

## Integration with External Libraries

The system relies on several external libraries for optimal performance:

1. **Optimus THS Library**: Loaded during initialization to enable flash attention for optimized inference
2. **Sox Transformer**: Used for audio transformations (speed and volume adjustments)
3. **Torch Audio**: Handles audio file operations, resampling, and format conversions
4. **Transformers**: Provides the foundation for loading and running the language model

Sources: [stepaudio.py:14](), [utils.py:159-185]()

## Usage Example

The following code demonstrates a basic usage example of the `StepAudio` class to process a text input and generate a speech response:

```python
model = StepAudio(
    tokenizer_path="path/to/tokenizer",
    tts_path="path/to/tts",
    llm_path="path/to/llm",
)

text, audio, sr = model(
    [{"role": "user", "content": "Tell me a story about robots."}],
    speaker_id="Tingting",
    speed_ratio=1.0,
    volumn_ratio=1.0,
)

# Save the output audio
torchaudio.save("output.wav", audio, sr)
```

Sources: [stepaudio.py:77-98]()

For comprehensive usage guidelines and examples, see the [Usage](#5) section of this documentation.

---

# Page: StepAudio Class

# StepAudio Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [stepaudio.py](stepaudio.py)
- [utils.py](utils.py)

</details>



The StepAudio class serves as the central orchestration component in the Step-Audio system. It coordinates between the three core models (Step-Audio-Tokenizer, Step-Audio-Chat LLM, and Step-Audio-TTS-3B) to enable end-to-end audio understanding and generation. This class provides a unified interface for processing both text and audio inputs, and generating appropriate responses in either modality.

For information about the StepAudio TTS component specifically, see [StepAudioTTS](#3.2).

## 1. Overview and Architecture

The StepAudio class orchestrates the core components of the system, handling the flow of data between different specialized models:

```mermaid
graph TD
    subgraph "StepAudio Class"
        Init["Initialize()"]
        Call["__call__()"]
        EncodeAudio["encode_audio()"]
        ApplyTemplate["apply_chat_template()"]
    end

    User([User Input]) --> Call
    AudioFile([Audio File]) --> EncodeAudio
    
    Init --> |"Loads"| Components
    
    subgraph "Components"
        Encoder["encoder: StepAudioTokenizer"]
        LLM["llm: AutoModelForCausalLM"]
        LLMTokenizer["llm_tokenizer: AutoTokenizer"]
        Decoder["decoder: StepAudioTTS"]
    end
    
    Call --> ApplyTemplate
    ApplyTemplate --> |"Formats messages"| LLMTokenizer
    ApplyTemplate --> |"For audio content"| EncodeAudio
    EncodeAudio --> |"Returns tokens"| ApplyTemplate
    
    LLMTokenizer --> |"Encodes text"| LLM
    LLM --> |"Generates output"| Decoder
    Decoder --> |"Produces audio"| FinalOutput([Audio Output])
```

Sources: [stepaudio.py:12-26]()

## 2. Class Initialization

The StepAudio class initializes with paths to the three essential models that make up the Step-Audio system:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant StepAudio as "StepAudio"
    participant OptLib as "Optimus THS Library"
    participant LLMTok as "LLM Tokenizer"
    participant Encoder as "Audio Tokenizer"
    participant Decoder as "TTS Model"
    participant LLM as "Language Model"
    
    App->>StepAudio: __init__(tokenizer_path, tts_path, llm_path)
    StepAudio->>OptLib: load_optimus_ths_lib(llm_path/lib)
    StepAudio->>LLMTok: AutoTokenizer.from_pretrained(llm_path)
    StepAudio->>Encoder: StepAudioTokenizer(tokenizer_path)
    StepAudio->>Decoder: StepAudioTTS(tts_path, encoder)
    StepAudio->>LLM: AutoModelForCausalLM.from_pretrained(llm_path)
    LLM-->>StepAudio: Returns loaded model
    StepAudio-->>App: Initialization complete
```

The initialization process:

1. Loads the Optimus THS library for optimized inference
2. Initializes the LLM tokenizer for text processing
3. Creates the audio tokenizer for encoding audio to tokens
4. Sets up the TTS model for generating speech from text or tokens
5. Loads the large language model with bfloat16 precision and automatic device mapping

Sources: [stepaudio.py:13-25]()

## 3. Core Methods

### 3.1 `__call__` Method

The `__call__` method is the main entry point for processing inputs and generating outputs:

```python
def __call__(self, messages: list, speaker_id: str, speed_ratio: float = 1.0, volumn_ratio: float = 1.0):
```

Parameters:
- `messages`: List of message dictionaries with `role` and `content` keys
- `speaker_id`: Identifier for the voice to use in the response
- `speed_ratio`: Adjustment for speech speed (default: 1.0)
- `volumn_ratio`: Adjustment for speech volume (default: 1.0)

Returns:
- `output_text`: Generated response text
- `output_audio`: Generated audio waveform
- `sr`: Sample rate of the generated audio

Sources: [stepaudio.py:27-46]()

### 3.2 `encode_audio` Method

Converts an audio file to token representation:

```python
def encode_audio(self, audio_path):
    audio_wav, sr = load_audio(audio_path)
    audio_tokens = self.encoder(audio_wav, sr)
    return audio_tokens
```

This method loads audio from a file, then uses the encoder (StepAudioTokenizer) to convert it into a sequence of tokens that can be processed by the language model.

Sources: [stepaudio.py:48-51](), [utils.py:152-155]()

### 3.3 `apply_chat_template` Method

Formats a sequence of messages into a template that the language model can process:

```python
def apply_chat_template(self, messages: list):
```

This method handles different types of content in the messages:
- Text content: Directly included in the template
- Audio content: Encoded to tokens using `encode_audio` method
- Null content: Handled with appropriate formatting

The template uses special tokens like `<|BOT|>`, `<|EOT|>` to mark the beginning and end of each turn.

Sources: [stepaudio.py:53-74]()

## 4. Processing Flow

The StepAudio class processes inputs through the following sequence:

```mermaid
flowchart TD
    subgraph "Input Processing"
        Input["Input Messages"] --> TemplateFormat["Format with Chat Template"]
        TemplateFormat --> |"For audio content"| AudioEncode["Encode Audio to Tokens"]
        AudioEncode --> TokenizedInput["Tokenized Input"]
        TemplateFormat --> |"For text content"| TokenizedInput
    end
    
    subgraph "Generation"
        TokenizedInput --> LLMEncode["Encode with LLM Tokenizer"]
        LLMEncode --> TokenIDs["Token IDs"]
        TokenIDs --> LLMGenerate["LLM Generate"]
        LLMGenerate --> OutputTokenIDs["Output Token IDs"]
        OutputTokenIDs --> TextDecode["Decode to Text"]
        TextDecode --> OutputText["Output Text"]
    end
    
    subgraph "Audio Synthesis"
        OutputText --> TTSProcess["TTS Processing"]
        TTSProcess --> RawAudio["Raw Audio"]
        RawAudio --> |"If speed_ratio != 1.0"| SpeedAdjust["Speed Adjustment"]
        SpeedAdjust --> |"If volumn_ratio != 1.0"| VolumeAdjust["Volume Adjustment"]
        RawAudio --> |"If speed_ratio == 1.0"| CheckVolume{Volume Adjustment?}
        CheckVolume --> |"Yes"| VolumeAdjust
        CheckVolume --> |"No"| FinalAudio["Final Audio"]
        VolumeAdjust --> FinalAudio
    end
    
    FinalAudio --> Output["Output: Text, Audio, Sample Rate"]
```

Sources: [stepaudio.py:27-46](), [utils.py:77-99]()

## 5. Handling Different Input Types

The StepAudio class can process multiple types of inputs through its message system:

### 5.1 Text Input Processing

For text inputs, the content is directly formatted into the template:

```
<|BOT|>human
Hello, how are you?<|EOT|><|BOT|>assistant
```

### 5.2 Audio Input Processing

For audio inputs, the content is first encoded into tokens and then formatted:

```
<|BOT|>human
<audio_12><audio_45>...<audio_789><|EOT|><|BOT|>assistant
```

The encoding process uses the dual-codebook tokenization approach described in [Dual-Codebook Tokenization](#2.1).

Sources: [stepaudio.py:53-74]()

## 6. Example Usage

The StepAudio class can be used for various conversational AI scenarios, including:

### 6.1 Text to Speech

```python
model = StepAudio(tokenizer_path, tts_path, llm_path)
text, audio, sr = model(
    [{"role": "user", "content": "Hello, what can you do?"}],
    "Tingting"  # Speaker voice ID
)
torchaudio.save("output.wav", audio, sr)
```

### 6.2 Speech to Speech

```python
model = StepAudio(tokenizer_path, tts_path, llm_path)
text, audio, sr = model(
    [{"role": "user", "content": {"type": "audio", "audio": "input.wav"}}],
    "Tingting"  # Speaker voice ID
)
torchaudio.save("response.wav", audio, sr)
```

### 6.3 Multi-turn Conversation

```python
model = StepAudio(tokenizer_path, tts_path, llm_path)
messages = [
    {"role": "user", "content": "Hello, who are you?"},
    {"role": "assistant", "content": "I'm an AI assistant that can understand and generate speech."},
    {"role": "user", "content": "Can you explain how you work?"}
]
text, audio, sr = model(messages, "Tingting")
torchaudio.save("explanation.wav", audio, sr)
```

Sources: [stepaudio.py:77-98]()

## 7. Integration with Other Components

The StepAudio class integrates with other key components of the Step-Audio system:

| Component | Role in StepAudio | Interaction |
|-----------|-------------------|------------|
| StepAudioTokenizer | Encoder for audio conversion | Converts audio waveforms to token sequences |
| StepAudioTTS | Decoder for speech synthesis | Converts output text to speech audio |
| Step-Audio-Chat LLM | Language processing | Generates responses based on tokenized inputs |

For more details on these components, see:
- [Dual-Codebook Tokenization](#2.1) for information about the tokenization process
- [StepAudioTTS](#3.2) for details on the text-to-speech system
- [Language Model](#2.2) for information about the LLM architecture

Sources: [stepaudio.py:12-26]()

---

# Page: StepAudioTTS

# StepAudioTTS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tts.py](tts.py)

</details>



## Purpose and Scope

StepAudioTTS is the dedicated text-to-speech (TTS) component within the Step-Audio framework. This class handles the conversion of text into high-quality, natural-sounding speech with support for voice cloning, emotional expressions, and special modes like rap and singing. This document covers the internal architecture, key functionality, and integration points of the StepAudioTTS class. For information about the overall audio processing pipeline, see [System Architecture](#2).

Sources: [tts.py:34-63]()

## Architecture Overview

StepAudioTTS is built around a language model that generates specialized tokens, which are then converted to audio using CosyVoice models. The component supports both standard TTS with pre-defined speaker profiles and on-the-fly voice cloning from sample audio.

```mermaid
flowchart TD
    subgraph "StepAudioTTS"
        Input["Text Input + Speaker Selection"] --> PreProcess["Process Instructions & Format"]
        PreProcess --> TokenGen["Generate Tokens via LLM"]
        TokenGen --> ModelSelect{"Model Selection"}
        ModelSelect -->|Standard| CommonCosy["Common CosyVoice Model"]
        ModelSelect -->|RAP/Humming| MusicCosy["Music CosyVoice Model"]
        CommonCosy & MusicCosy --> AudioOut["Audio Output"]
        
        SpeakerReg["Speaker Registry"] --> PreProcess
        VoiceClone["Voice Clone Input"] -.-> SpeakerFeat["Extract Speaker Features"]
        SpeakerFeat -.-> PreProcess
    end
```

Sources: [tts.py:34-63](), [tts.py:65-120]()

## Class Structure

The `StepAudioTTS` class is defined in [tts.py]() and provides a complete pipeline for converting text to speech with various customization options.

```mermaid
classDiagram
    class StepAudioTTS {
        +llm: AutoModelForCausalLM
        +tokenizer: AutoTokenizer
        +common_cosy_model: CosyVoice
        +music_cosy_model: CosyVoice
        +encoder: AudioTokenizer
        +speakers_info: dict
        +sys_prompt_dict: dict
        +__init__(model_path, encoder)
        +__call__(text, prompt_speaker, clone_dict)
        +register_speakers()
        +detect_instruction_name(text)
        +tokenize(text, prompt_text, prompt_speaker, prompt_code)
        +preprocess_prompt_wav(prompt_wav_path)
    }
```

Sources: [tts.py:34-202]()

## Core Components

### Language Model and Tokenizer

StepAudioTTS uses a causal language model loaded from the specified model path to generate token sequences that represent audio:

- The model is loaded in BFloat16 precision to balance performance and memory usage
- A custom `RepetitionAwareLogitsProcessor` prevents repetitive patterns in the generated output

Sources: [tts.py:40-49](), [tts.py:14-31]()

### CosyVoice Models

Two separate CosyVoice models handle the conversion of generated tokens to audio:

1. **Common CosyVoice Model**: Used for standard speech generation
2. **Music CosyVoice Model**: Specialized for musical outputs such as rap and humming

The appropriate model is selected based on the detected instructions in the input text.

Sources: [tts.py:50-55](), [tts.py:83-90]()

### Speaker Registry

The system maintains a registry of speaker profiles loaded from `speakers/speakers_info.json`. For each speaker:

- Prompt text (sample phrase) is stored
- Audio features and embeddings are extracted from a prompt WAV file
- These features are used to maintain the speaker's voice characteristics in generated speech

Sources: [tts.py:122-143]()

## Text-to-Speech Pipeline

The TTS process follows a well-defined pipeline from text input to audio output:

```mermaid
flowchart LR
    Text["Text Input"] --> Instruction["Instruction Detection"]
    SpeakerSelect["Speaker Selection"] --> Features["Speaker Feature Lookup"]
    Instruction --> Tokenization["Input Tokenization"]
    Features --> Tokenization
    Tokenization --> LLM["LLM Token Generation"]
    LLM --> TokenPost["Token Post-processing"]
    TokenPost --> CosyVoice["CosyVoice Synthesis"]
    CosyVoice --> Audio["Audio Output (22050 Hz)"]
```

Sources: [tts.py:65-120](), [tts.py:153-199]()

### Text Processing and Tokenization

Text input undergoes preprocessing to:

1. Detect special instructions (like emotions or special modes)
2. Format the input with appropriate system prompts
3. Combine with speaker reference information
4. Convert to token IDs for the language model

The `tokenize` method structures the input as a conversation history including system prompts, human prompts, and assistant responses.

Sources: [tts.py:145-199]()

## Voice Cloning System

StepAudioTTS supports voice cloning from audio samples:

```mermaid
flowchart TD
    AudioIn["Prompt Audio (WAV)"] --> PreProcess["Audio Preprocessing"]
    PreProcess --> Parallel["Extract Features (Parallel)"]
    
    subgraph "Feature Extraction"
        Parallel --> Resample16k["Resample to 16kHz"]
        Parallel --> Resample22k["Resample to 22kHz"]
        Parallel --> TokenEncode["Audio Tokenization"]
        
        Resample16k --> SpeakerEmbed["Extract Speaker Embedding"]
        Resample22k --> SpeechFeat["Extract Speech Features"]
        TokenEncode --> PromptToken["Generate Prompt Tokens"]
    end
    
    SpeakerEmbed & SpeechFeat & PromptToken --> CloneDict["Clone Dictionary Creation"]
    CloneDict --> TTS["TTS Pipeline"]
```

Sources: [tts.py:67-80](), [tts.py:201-230]()

### Voice Cloning Process

1. A WAV file is provided along with optional prompt text and a speaker identifier
2. The audio is processed to extract:
   - Speech features for the CosyVoice model
   - Speaker embeddings to capture voice characteristics
   - Audio tokens that represent the prompt audio
3. These features are used in place of pre-registered speaker profiles
4. The same TTS pipeline is then followed with the cloned voice features

Sources: [tts.py:67-94](), [tts.py:201-230]()

## Special Modes and Features

### Emotional and Style Control

The system supports various emotional expressions and speaking styles through special instruction tags in the input text:

- Emotional tags: "高兴1", "高兴2" (happy), "生气1", "生气2" (angry), "悲伤1" (sad), "撒娇1" (coquettish)
- Language/dialect tags: "中文" (Chinese), "英文" (English), "韩语" (Korean), "日语" (Japanese), "四川话" (Sichuan dialect), "粤语"/"广东话" (Cantonese)
- Speed adjustments: "慢速1", "慢速2" (slow), "快速1", "快速2" (fast)

Instructions are provided in parentheses at the beginning of the text.

Sources: [tts.py:57-62](), [tts.py:145-151]()

### Music Generation Modes

StepAudioTTS supports special music modes:

1. **RAP Mode**: Converts text to rap-style speech with appropriate rhythm and intonation
2. **Humming/Singing Mode**: Converts text to singing with melody

These modes use specialized system prompts and the music-specific CosyVoice model for better quality.

Sources: [tts.py:57-59](), [tts.py:83-90](), [tts.py:156-162]()

## Integration with the Step-Audio Ecosystem

StepAudioTTS serves as a key component in the Step-Audio system:

```mermaid
flowchart TD
    subgraph "User Interfaces"
        TTSApp["tts_app.py (Gradio Demo)"]
        TTSInference["tts_inference.py (CLI)"]
    end
    
    subgraph "Core Component"
        StepAudioTTS["StepAudioTTS Class"]
    end
    
    subgraph "Supporting Models"
        AudioTokenizer["Step-Audio-Tokenizer"]
        CosyVoice["CosyVoice Models"]
    end
    
    TTSApp --> StepAudioTTS
    TTSInference --> StepAudioTTS
    AudioTokenizer --> StepAudioTTS
    StepAudioTTS --> CosyVoice
```

Sources: [tts.py:34-63]()

### Integration Points

1. **Initialization**: Requires an encoder (typically Step-Audio-Tokenizer) for processing prompt audio
2. **Input**: Accepts text and speaker information from user interfaces
3. **Output**: Returns audio data and sample rate for playback or saving

These integration points allow StepAudioTTS to function both as a standalone service and as part of larger audio processing pipelines.

Sources: [tts.py:35-39](), [tts.py:65-66](), [tts.py:110-120]()

## Usage Example

When called, StepAudioTTS performs a complete text-to-speech conversion pipeline:

1. User provides text, a speaker selection, and optional voice cloning input
2. The system detects any instructions in the text (emotion, language, speed, etc.)
3. The appropriate system prompt and CosyVoice model are selected
4. Text is tokenized and processed by the language model
5. Generated tokens are converted to audio by the CosyVoice model
6. Audio is returned at 22050 Hz sample rate

Sources: [tts.py:65-120]()

---

# Page: Voice Cloning System

# Voice Cloning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speakers/TingtingRAP_prompt.wav](speakers/TingtingRAP_prompt.wav)
- [speakers/Tingting_prompt.wav](speakers/Tingting_prompt.wav)
- [speakers/speakers_info.json](speakers/speakers_info.json)
- [tts.py](tts.py)

</details>



## Purpose and Scope

The Voice Cloning System is a core component of the Step-Audio framework that enables real-time creation of synthetic speech mimicking specific voice characteristics from a short audio sample. This document details the architecture and implementation of the voice cloning functionality, including how speaker profiles are managed, how voice features are extracted, and how the system integrates with the text-to-speech pipeline.

For information about the general text-to-speech capabilities without voice cloning, see [StepAudioTTS](#3.2).

## System Overview

The voice cloning system allows users to generate speech in the style of any voice by providing a short audio sample. The system extracts essential voice characteristics from the sample and applies them to synthesized speech, maintaining the identity of the original speaker while allowing for flexible content generation.

```mermaid
flowchart TD
    subgraph "Inputs"
        TextInput["Text to Synthesize"]
        SampleAudio["Voice Sample (WAV)"]
        PromptText["Optional Prompt Text"]
    end

    subgraph "Voice Cloning Processing"
        SampleAudio --> Preprocessing["preprocess_prompt_wav()"]
        Preprocessing --> FeatureExtraction["Extract Speech Features"]
        FeatureExtraction --> SpeakerProfile["Speaker Profile Creation"]
        
        TextInput --> TextProcessing["Text Processing"]
        TextProcessing --> TokenGeneration["Token Generation"]
        
        SpeakerProfile --> TokenGeneration
        TokenGeneration --> AudioSynthesis["Audio Synthesis"]
    end
    
    AudioSynthesis --> OutputAudio["Synthesized Audio"]
    
    style Inputs fill:#f5f5f5,stroke:#000
    style Voice Cloning Processing fill:#f5f5f5,stroke:#000
    style OutputAudio fill:#f5f5f5,stroke:#000
```

Sources: [tts.py:65-120](), [tts.py:201-230]()

## Voice Cloning Architecture

The voice cloning system is primarily implemented within the `StepAudioTTS` class, which orchestrates the entire process from sample analysis to audio generation.

```mermaid
classDiagram
    class StepAudioTTS {
        +common_cosy_model: CosyVoice
        +music_cosy_model: CosyVoice
        +llm: AutoModelForCausalLM
        +tokenizer: AutoTokenizer
        +encoder: AudioTokenizer
        +speakers_info: dict
        +__call__(text, prompt_speaker, clone_dict)
        +preprocess_prompt_wav(prompt_wav_path)
        +register_speakers()
        +detect_instruction_name(text)
        +tokenize(text, prompt_text, prompt_speaker, prompt_code)
    }
    
    class CosyVoice {
        +token_to_wav_offline()
        +frontend
    }
    
    class CloneDict {
        +wav_path: str
        +prompt_text: str
        +speaker: str
    }
    
    StepAudioTTS --> CosyVoice: uses
    StepAudioTTS ..> CloneDict: accepts as input
```

Sources: [tts.py:34-63](), [tts.py:65-120]()

## Voice Cloning Process

The system follows a multi-stage process to clone a voice and generate speech:

1. **Sample Analysis**: The system extracts key features from the provided voice sample
2. **Profile Creation**: A temporary speaker profile is created with the extracted features
3. **Text Processing**: The input text is processed, detecting any special instructions 
4. **Token Generation**: The system generates tokens representing the speech
5. **Audio Synthesis**: The tokens are converted to audio using the appropriate CosyVoice model

```mermaid
sequenceDiagram
    participant User
    participant TTS as "StepAudioTTS"
    participant Encoder as "Audio Encoder"
    participant CosyModel as "CosyVoice Model"
    participant LLM as "Language Model"
    
    User->>TTS: call __call__(text, prompt_speaker, clone_dict)
    
    alt Has clone_dict
        TTS->>TTS: preprocess_prompt_wav(clone_dict['wav_path'])
        Note over TTS: Extract features from sample
        TTS->>TTS: Create temporary speaker profile
    end
    
    TTS->>TTS: detect_instruction_name(text)
    TTS->>TTS: Select appropriate CosyVoice model
    
    TTS->>TTS: tokenize(text, prompt_text, prompt_speaker, prompt_code)
    TTS->>LLM: generate(token_ids)
    LLM-->>TTS: output_ids
    
    TTS->>CosyModel: token_to_wav_offline(output_ids, speech_feat, etc.)
    CosyModel-->>TTS: audio_waveform
    TTS-->>User: Return audio and sample rate
```

Sources: [tts.py:65-120](), [tts.py:201-230]()

## Voice Feature Extraction

The voice cloning system extracts several critical features from voice samples to create a comprehensive speaker profile:

```mermaid
flowchart LR
    Audio["Voice Sample<br>(WAV File)"] --> Resample1["Resample to 16kHz"]
    Audio --> Resample2["Resample to 22.05kHz"]
    
    Resample1 --> SpeakerEmbedding["Extract Speaker<br>Embedding"]
    Resample2 --> SpeechFeatures["Extract Speech<br>Features"]
    
    Audio --> TokenEncoder["Encode to<br>Audio Tokens"]
    
    SpeakerEmbedding --> SpeakerProfile["Speaker Profile"]
    SpeechFeatures --> SpeakerProfile
    TokenEncoder --> SpeakerProfile
    
    SpeakerProfile --> VoiceCloning["Voice Cloning<br>Process"]
```

Sources: [tts.py:201-230]()

### Feature Components

The `preprocess_prompt_wav` method extracts the following key components from a voice sample:

| Component | Description | Purpose |
|-----------|-------------|---------|
| `prompt_code` | Audio tokens from the encoder | Base tokenized representation of the voice |
| `prompt_token` | Processed token tensor | Used for model input |
| `prompt_token_len` | Length of token sequence | Used for padding/truncation |
| `speech_feat` | Acoustic features | Captures timbre and acoustic properties |
| `speech_feat_len` | Length of feature sequence | Used for proper alignment |
| `speech_embedding` | Speaker embedding vector | Captures speaker identity information |

Sources: [tts.py:201-230]()

## Speaker Management

The voice cloning system maintains a registry of pre-defined speakers in the `speakers_info.json` file, which is loaded during initialization through the `register_speakers` method.

### Speaker Registration Process

```mermaid
flowchart TD
    Init["StepAudioTTS.__init__()"] --> Register["register_speakers()"]
    Register --> LoadJSON["Load speakers_info.json"]
    
    LoadJSON --> SpeakerLoop["For each speaker_id, prompt_text"]
    SpeakerLoop --> LoadPrompt["Load prompt WAV file"]
    LoadPrompt --> Process["preprocess_prompt_wav()"]
    
    Process --> Extract1["Extract prompt_code"]
    Process --> Extract2["Extract speech features"]
    Process --> Extract3["Extract speaker embedding"]
    
    Extract1 & Extract2 & Extract3 --> Store["Store in speakers_info dictionary"]
```

Sources: [tts.py:122-143](), [speakers/speakers_info.json:1-5]()

### Speaker Information Structure

Each speaker entry in the `speakers_info` dictionary contains:

| Field | Type | Description |
|-------|------|-------------|
| `prompt_text` | string | Sample text spoken by the speaker |
| `prompt_code` | list | Audio tokens from the encoder |
| `cosy_speech_feat` | tensor | Speech features tensor |
| `cosy_speech_feat_len` | tensor | Length of speech features |
| `cosy_speech_embedding` | tensor | Speaker embedding vector |
| `cosy_prompt_token` | tensor | Processed prompt tokens |
| `cosy_prompt_token_len` | tensor | Length of prompt tokens |

Sources: [tts.py:134-141](), [speakers/speakers_info.json:1-5]()

## Special Voice Modes

The voice cloning system supports special voice modes for different types of speech synthesis:

### Mode Selection Logic

```mermaid
flowchart TD
    InputText["Input Text"] --> DetectInstruction["detect_instruction_name()"]
    
    DetectInstruction --> CheckInstruction{"Is instruction<br>RAP or 哼唱?"}
    
    CheckInstruction -->|Yes| MusicModel["Use music_cosy_model"]
    CheckInstruction -->|No| CommonModel["Use common_cosy_model"]
    
    MusicModel & CommonModel --> GenerateAudio["Generate Audio"]
```

Sources: [tts.py:83-90](), [tts.py:145-151]()

### Special Mode Examples

The system includes predefined speaker profiles for special modes:

| Speaker ID | Mode | Example Prompt |
|------------|------|----------------|
| TingtingRAP | RAP | "（RAP）远远甩开的笑他是陆行龟..." |
| Tingting哼唱 | Humming | "（哼唱）你从一座叫 我 的小镇经过..." |
| Tingting | Standard | "那等我们到海洋馆之后，给妈妈买个礼物，好不好呀？" |

Sources: [speakers/speakers_info.json:1-5]()

## Tokenization and Prompting

The voice cloning system uses specialized prompts and tokenization to achieve different styles of speech synthesis:

### Prompt System

The system uses different system prompts based on the detected instruction:

```mermaid
flowchart TD
    detect["detect_instruction_name()"] --> isRapOrVocal{"Is RAP or<br>humming?"}
    
    isRapOrVocal -->|Yes| checkHumming{"Is humming?"}
    isRapOrVocal -->|No| checkSpeaker{"Has prompt<br>speaker?"}
    
    checkHumming -->|Yes| vocalPrompt["Use vocal prompt"]
    checkHumming -->|No| rapPrompt["Use RAP prompt"]
    
    checkSpeaker -->|Yes| speakerPrompt["Use speaker prompt"]
    checkSpeaker -->|No| genericPrompt["Use generic prompt"]
    
    vocalPrompt & rapPrompt & speakerPrompt & genericPrompt --> tokenize["tokenize()"]
```

Sources: [tts.py:153-198]()

### Token Generation Process

The system generates tokens through a structured sequence:

1. System prompts that explain the speaking task
2. Voice sample tokens to establish the voice identity
3. The target text to be spoken
4. Tokenized conversation format for the LLM

The resulting token sequence is fed to the language model for generation, which then produces the speech tokens that are converted to audio by the CosyVoice model.

Sources: [tts.py:153-198](), [tts.py:102-119]()

## Implementation and Usage

To use the voice cloning system:

1. Create a `clone_dict` with:
   - `wav_path`: Path to the voice sample WAV file
   - `prompt_text`: Text corresponding to the voice sample (optional)
   - `speaker`: ID to assign to the cloned voice

2. Call the `StepAudioTTS` instance with:
   - Text to be synthesized
   - A placeholder speaker name
   - The clone dictionary

Example usage flow:

```mermaid
flowchart LR
    Input["Input:<br>- Text to speak<br>- Voice sample WAV<br>- Prompt text"] --> CloneDict["Create clone_dict"]
    
    CloneDict --> TTSCall["Call StepAudioTTS.__call__()"]
    
    TTSCall --> Output["Output:<br>- Synthesized audio<br>- Sample rate"]
```

Sources: [tts.py:65-120]()

## Integration with Step-Audio System

The voice cloning system is integrated with the broader Step-Audio architecture:

```mermaid
flowchart TD
    subgraph "User Interfaces"
        TTSApp["tts_app.py<br>(TTS Demo)"]
        CLI["Command Line Interface"]
    end
    
    CLI --> TTSInference["tts_inference.py"]
    
    TTSApp & TTSInference --> StepAudioTTS["StepAudioTTS Class"]
    
    subgraph "Voice Cloning Components"
        StepAudioTTS --> CosyVoice["CosyVoice Models"]
        StepAudioTTS --> SpeakerRegistry["Speaker Registry"]
        StepAudioTTS --> FeatureExtraction["Feature Extraction"]
    end
    
    StepAudioTTS --> AudioOutput["Synthesized Audio"]
```

Sources: [tts.py:34-63]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This page provides comprehensive instructions for installing and setting up the Step-Audio system. It covers system requirements, installation steps, and configuration for both standard and distributed inference. For information about using the installed system after setup, see [Usage](#5).

## System Requirements

Before installing Step-Audio, ensure your system meets the following hardware and software requirements.

### Hardware Requirements

The following table shows the minimum GPU memory requirements for running each Step-Audio component with batch size = 1:

| Model | Setting (sample frequency) | Minimum GPU Memory |
|-------|----------------------------|-------------------|
| Step-Audio-Tokenizer | 41.6Hz | 1.5GB |
| Step-Audio-Chat | 41.6Hz | 265GB |
| Step-Audio-TTS-3B | 41.6Hz | 8GB |

Additional hardware requirements:
- An NVIDIA GPU with CUDA support is required
- The system has been tested on four A800 80G GPUs
- **Recommended Configuration**: 4xA800/H800 GPUs with 80GB memory each for optimal generation quality

Sources: [README.md:97-106]()

### Software Requirements

- **Operating System**: Linux (tested)
- **Python**: >= 3.10.0 (Anaconda or Miniconda recommended)
- **PyTorch**: >= 2.3-cu121
- **CUDA Toolkit**

Sources: [README.md:110-113](), [requirements.txt:1-4]()

## Installation Process

The installation process involves several steps, including cloning the repository, setting up the environment, and downloading the models.

### Installation Workflow Diagram

```mermaid
flowchart TD
    Clone["Clone Repository<br>git clone https://github.com/stepfun-ai/Step-Audio.git"] --> CreateEnv["Create Environment<br>conda create -n stepaudio python=3.10"]
    CreateEnv --> ActivateEnv["Activate Environment<br>conda activate stepaudio"]
    ActivateEnv --> InstallDeps["Install Dependencies<br>pip install -r requirements.txt"]
    InstallDeps --> DownloadModels["Download Models<br>git lfs install<br>git clone model repositories"]
    DownloadModels --> Ready["Ready for Use"]
```

Sources: [README.md:114-126]()

### Step 1: Clone the Repository

```bash
git clone https://github.com/stepfun-ai/Step-Audio.git
```

### Step 2: Create and Activate Conda Environment

```bash
conda create -n stepaudio python=3.10
conda activate stepaudio
```

### Step 3: Install Dependencies

```bash
cd Step-Audio
pip install -r requirements.txt
```

The `requirements.txt` file includes all necessary Python packages, including:
- torch==2.3.1
- torchaudio==2.3.1
- transformers==4.48.3
- accelerate==1.3.0
- And other required libraries

Sources: [requirements.txt:1-21]()

### Step 4: Download Models

```bash
git lfs install
git clone https://huggingface.co/stepfun-ai/Step-Audio-Tokenizer
git clone https://huggingface.co/stepfun-ai/Step-Audio-Chat
git clone https://huggingface.co/stepfun-ai/Step-Audio-TTS-3B
```

After downloading, your directory structure should look like:

```
your_download_directory/
├── Step-Audio-Tokenizer/
├── Step-Audio-Chat/
├── Step-Audio-TTS-3B/
```

Sources: [README.md:122-135]()

### Docker Installation (Alternative)

Step-Audio can also be set up using Docker:

```bash
# Build Docker image
docker build . -t step-audio

# Run Docker container
docker run --rm -ti --gpus all \
    -v /your/code/path:/app -v /your/model/path:/model \
    -p 7860:7860 \
    step-audio \
    -- bash
```

For vLLM-specific Docker setup:

```bash
# Build vLLM docker
docker build -f Dockerfile-vllm -t step-audio-vllm .

# Run vLLM docker
docker run --rm -ti --gpus all \
    -v /your/code/path:/app -v /your/model/path:/model \
    -p 7860:7860 \
    -p 8000:8000 \
    step-audio-vllm \
    -- bash
```

Sources: [README.md:137-162]()

## System Components and Entry Points

After installation, you'll have access to the following system components and entry points:

### Component Architecture Diagram

```mermaid
flowchart TD
    User["User"] --> App["app.py<br>(Chat Demo)"]
    User --> TTSApp["tts_app.py<br>(TTS Demo)"]
    User --> OfflineInference["offline_inference.py<br>(End-to-end inference)"]
    User --> TTSInference["tts_inference.py<br>(TTS & Voice Cloning)"]
    User --> VLLMServer["vLLM Server<br>(Tensor Parallel Inference)"]
    
    App --> StepAudio["StepAudio Class<br>(Central orchestrator)"]
    TTSApp --> StepAudioTTS["StepAudioTTS Class"]
    OfflineInference --> StepAudio
    TTSInference --> StepAudioTTS
    VLLMServer --> StepAudioChat["Step-Audio-Chat Model<br>(130B parameters)"]
    
    StepAudio --> AudioTokenizer["Step-Audio-Tokenizer<br>(Dual-codebook framework)"]
    StepAudio --> StepAudioChat
    StepAudioTTS --> AudioTokenizer
```

Sources: [README.md:165-195]()

## vLLM Setup for Distributed Inference

For the 130B parameter Step-Audio-Chat model, it's recommended to use vLLM for tensor parallel inference. This approach is more memory-efficient and allows for distributed inference across multiple GPUs.

### vLLM Integration Diagram

```mermaid
flowchart TD
    User["User"] --> VLLMServe["vllm serve command"]
    User --> CallChat["call_vllm_chat.py"]
    
    VLLMServe --> VLLMServer["vLLM Server Process"]
    CallChat --> VLLMAPIClient["vLLM API Client"]
    VLLMAPIClient --> VLLMServer
    
    VLLMServer --> TensorParallel["Tensor Parallel Module"]
    TensorParallel --> GPU1["GPU 1"]
    TensorParallel --> GPU2["GPU 2"]
    TensorParallel --> GPUn["GPU n"]
    
    subgraph "Environment Setup"
        CustomLib["OPTIMUS_LIB_PATH<br>Custom Flash Attention Library"]
    end
    
    CustomLib --> VLLMServer
```

Sources: [README.md:197-212]()

### Installing vLLM

Currently, the official vLLM release does not support the Step 1 model. You need to use the development branch:

```bash
# Clone the development branch
git clone https://github.com/stepfun-ai/vllm.git -b add-step1-model
cd vllm
pip install -e .
```

### Setting Up Custom Flash Attention

The Step-Audio-Chat model uses a variant of the ALIBI attention mechanism that requires a custom flash attention library:

```bash
# Set the environment variable to the custom library path
export OPTIMUS_LIB_PATH=where_you_download_dir/Step-Audio-Chat/lib
```

### Running vLLM Server

```bash
# Start the vLLM server with tensor parallelism
vllm serve where_you_download_dir/Step-Audio-Chat --dtype auto -tp $tp --served-model-name step-audio-chat --trust-remote-code
```

Replace `$tp` with the number of GPUs you want to use for tensor parallelism.

### Using the vLLM Server

You can use the provided example script to interact with the vLLM server:

```bash
python call_vllm_chat.py
```

Sources: [README.md:201-212]()

## Testing the Installation

After installation, you can verify that everything is working correctly by running one of the demo scripts:

### Chat Demo

```bash
python app.py --model-path where_you_download_dir
```

This launches a Gradio web interface for the chat demo, accessible at http://localhost:7860.

### TTS Demo

```bash
python tts_app.py --model-path where_you_download_dir
```

This launches a Gradio web interface for the TTS demo, also accessible at http://localhost:7860.

### Offline Inference

For end-to-end audio/text input and audio/text output:

```bash
python offline_inference.py --model-path where_you_download_dir
```

### TTS Inference

For TTS with default speaker or voice cloning:

```bash
python tts_inference.py --model-path where_you_download_dir --output-path where_you_save_audio_dir --synthesis-type use_tts_or_clone
```

For voice cloning, you'll need to provide a speaker information dictionary with the following format:

```
{
    "speaker": "speaker id",
    "prompt_text": "content of prompt wav",
    "wav_path": "prompt wav path"
}
```

Sources: [README.md:166-183]()

This completes the installation and setup of the Step-Audio system. For information on how to use these components, see [Usage](#5).

---

# Page: System Requirements

# System Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements-vllm.txt](requirements-vllm.txt)
- [requirements.txt](requirements.txt)

</details>



This page details the hardware and software requirements for running the Step-Audio framework. It covers the minimum specifications needed for each component of the system as well as recommended configurations for optimal performance. For installation instructions, see [Installation and Setup](#4).

## 1. Hardware Requirements

Step-Audio consists of multiple models with varying resource requirements. Depending on which components you intend to use, your hardware needs will differ significantly.

### 1.1 GPU Memory Requirements

The following table shows the minimum GPU memory requirements for each model component with batch size = 1:

| Model | Setting (sample frequency) | Minimum GPU Memory |
|-------|----------------------------|-------------------|
| Step-Audio-Tokenizer | 41.6Hz | 1.5GB |
| Step-Audio-Chat | 41.6Hz | 265GB |
| Step-Audio-TTS-3B | 41.6Hz | 8GB |

### 1.2 Recommended Hardware Configuration

For production use or optimal generation quality:
- **GPU**: 4 × NVIDIA A800/H800 with 80GB memory each
- **CPU**: Modern multi-core processor (8+ cores recommended)
- **RAM**: 64GB+ system memory
- **Storage**: SSD with at least 100GB free space for models and cache

For TTS-only usage or development:
- **GPU**: NVIDIA GPU with at least 8GB memory (RTX 3070 or better)
- **CPU**: 4+ core processor
- **RAM**: 16GB+ system memory

Sources: [README.md:94-107]()

## 2. Software Requirements

### 2.1 Operating System

- **Supported OS**: Linux (officially tested)
- **Unofficially**: May work on Windows or macOS with appropriate CUDA setup, but not officially supported

### 2.2 Core Dependencies

- **Python**: Version 3.10.0 or higher
- **CUDA Toolkit**: Compatible with PyTorch version
- **PyTorch**: Version 2.3.1 (standard) or 2.5.1 (for vLLM)

### 2.3 Python Package Dependencies

Key dependencies include:

```
torch==2.3.1
torchaudio==2.3.1
transformers==4.48.3
accelerate==1.3.0
openai-whisper==20231117
onnxruntime-gpu==1.17.0
librosa==0.10.2.post1
```

For a complete list, refer to the requirements.txt file in the repository.

Sources: [README.md:109-113](), [requirements.txt:1-21]()

## 3. Model Storage Requirements

The Step-Audio framework consists of three main model components that must be downloaded:

| Model | Approximate Size | Storage Type |
|-------|-----------------|--------------|
| Step-Audio-Tokenizer | 5GB | SSD recommended |
| Step-Audio-Chat | 260GB | SSD required |
| Step-Audio-TTS-3B | 6GB | SSD recommended |
| **Total** | **~271GB** | |

Sources: [README.md:114-135]()

## 4. System Architecture and Resource Allocation

The following diagram illustrates how the different components of Step-Audio interact with the system resources:

```mermaid
flowchart TD
    subgraph "Hardware Resources"
        GPU["GPU(s)"]
        CPU["CPU"]
        RAM["System RAM"]
        Storage["Storage (SSD)"]
    end

    subgraph "Step-Audio Components"
        Tokenizer["Step-Audio-Tokenizer<br>1.5GB GPU Memory"]
        Chat["Step-Audio-Chat<br>265GB GPU Memory"]
        TTS["Step-Audio-TTS-3B<br>8GB GPU Memory"]
    end

    subgraph "Inference Methods"
        OfflineInference["offline_inference.py<br>End-to-end inference"]
        TTSInference["tts_inference.py<br>TTS & Voice Cloning"]
        VLLM["vLLM Server<br>Tensor Parallel Inference"]
    end

    GPU --> Tokenizer
    GPU --> Chat
    GPU --> TTS
    CPU --> OfflineInference
    CPU --> TTSInference
    CPU --> VLLM
    RAM --> OfflineInference
    RAM --> TTSInference
    RAM --> VLLM
    Storage --> Tokenizer
    Storage --> Chat
    Storage --> TTS

    Tokenizer --> OfflineInference
    Chat --> OfflineInference
    TTS --> OfflineInference
    TTS --> TTSInference
    Chat --> VLLM
```

Sources: [README.md:94-107](), [README.md:165-213]()

## 5. Deployment Options and Requirements

Step-Audio offers multiple deployment options, each with different resource requirements:

### 5.1 Deployment Modes

```mermaid
flowchart TD
    subgraph "Deployment Options"
        FullE2E["Full End-to-End<br>(All Models)"]
        TTSOnly["TTS Only<br>(Step-Audio-TTS-3B)"]
        DistributedChat["Distributed Chat<br>(vLLM + Step-Audio-Chat)"]
        WebUI["Web Interface<br>(Gradio)"]
    end

    subgraph "Resource Requirements"
        HighMem["High Memory<br>265GB+ GPU Memory<br>4× A800/H800"]
        MedMem["Medium Memory<br>8GB+ GPU Memory<br>Single GPU"]
        DistMem["Distributed Memory<br>Multiple GPUs"]
        VarMem["Variable<br>(Depends on Components)"]
    end

    subgraph "Use Cases"
        Research["Research"]
        Production["Production"]
        Demo["Demonstrations"]
        Development["Development"]
    end

    FullE2E --> HighMem
    TTSOnly --> MedMem
    DistributedChat --> DistMem
    WebUI --> VarMem

    HighMem --> Research
    HighMem --> Production
    MedMem --> Development
    MedMem --> Demo
    DistMem --> Production
    VarMem --> Demo
```

Sources: [README.md:165-196]()

### 5.2 Specific Deployment Requirements

#### 5.2.1 Full End-to-End Inference

- Runs all components (Tokenizer, Chat, TTS)
- Requires 265GB+ GPU memory
- Uses `offline_inference.py`

#### 5.2.2 TTS-only Mode

- Only runs Step-Audio-TTS-3B
- Requires 8GB+ GPU memory
- Uses `tts_inference.py`
- Supports voice cloning

#### 5.2.3 vLLM Distributed Inference

- Runs Step-Audio-Chat using tensor parallelism
- Requires custom flash attention library
- Audio input not supported in this mode
- Uses significantly less memory per GPU by distributing the model

Sources: [README.md:197-213]()

## 6. Docker Environment

Step-Audio provides Docker configurations for easy setup:

### 6.1 Standard Docker

```
docker build . -t step-audio
docker run --rm -ti --gpus all \
    -v /your/code/path:/app -v /your/model/path:/model \
    -p 7860:7860 \
    step-audio \
    -- bash
```

### 6.2 vLLM Docker

```
docker build -f Dockerfile-vllm -t step-audio-vllm .
docker run --rm -ti --gpus all \
    -v /your/code/path:/app -v /your/model/path:/model \
    -p 7860:7860 \
    -p 8000:8000 \
    step-audio-vllm \
    -- bash
```

Sources: [README.md:137-162]()

## 7. Component-specific Requirements and Considerations

The following diagram maps the relationship between Step-Audio components and their specific technical requirements:

```mermaid
flowchart LR
    subgraph "Core Components"
        Tokenizer["Step-Audio-Tokenizer"]
        Chat["Step-Audio-Chat"]
        TTS["Step-Audio-TTS-3B"]
    end

    subgraph "Technical Dependencies"
        CUDA["CUDA Toolkit"]
        PyTorch["PyTorch 2.3+"]
        Transformers["Transformers 4.48+"]
        FlashAttention["Custom Flash Attention"]
        VLLM["vLLM 0.7.2"]
        AudioLibs["Audio Libraries<br>- librosa<br>- torchaudio<br>- funasr"]
    end

    Tokenizer --> PyTorch
    Tokenizer --> AudioLibs
    Chat --> PyTorch
    Chat --> Transformers
    Chat --> FlashAttention
    Chat --> CUDA
    TTS --> PyTorch
    TTS --> AudioLibs
    TTS --> CUDA
    
    FlashAttention --> CUDA
    PyTorch --> CUDA
    VLLM --> Chat
    VLLM --> CUDA
```

Sources: [requirements.txt:1-21](), [requirements-vllm.txt:1-22](), [README.md:197-213]()

### 7.1 Step-Audio-Tokenizer Considerations

- Low memory footprint (1.5GB)
- Requires audio processing libraries
- Dual-codebook architecture with semantic and acoustic tokenizers

### 7.2 Step-Audio-Chat Considerations

- Very high memory requirement (265GB)
- Custom flash attention library required
- When using vLLM, audio input not supported

### 7.3 Step-Audio-TTS-3B Considerations

- Moderate memory requirement (8GB)
- Supports voice cloning with additional prompt processing
- Can be run independently of other components

Sources: [README.md:58-69](), [README.md:94-107]()

## 8. Troubleshooting Common Resource Issues

- **Out of Memory Errors**: If encountering OOM errors with Step-Audio-Chat, consider using vLLM with tensor parallelism
- **CPU Bottlenecks**: Audio processing can be CPU-intensive; ensure sufficient CPU cores for real-time processing
- **Disk I/O**: Models are large and load from disk; use SSDs rather than HDDs for better performance

Sources: [README.md:94-107]()

---

# Page: vLLM Setup

# vLLM Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile-vllm](Dockerfile-vllm)
- [README.md](README.md)
- [requirements-vllm.txt](requirements-vllm.txt)

</details>



This document provides detailed instructions for setting up and using vLLM (Very Large Language Model) for efficient inference with the Step-Audio-Chat model. vLLM enables tensor parallelism, allowing the 130B parameter Step-Audio-Chat model to be distributed across multiple GPUs, making it more practical to deploy. For general Step-Audio system requirements, see [System Requirements](#4.1).

## 1. Overview of vLLM in Step-Audio

vLLM serves as an efficient inference engine for the Step-Audio-Chat model. Due to the model's large size (130B parameters), direct inference is memory-intensive and may not be practical on standard hardware. vLLM addresses this challenge through tensor parallelism, which distributes the model across multiple GPUs.

```mermaid
flowchart LR
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        App["API Client Applications"]
    end

    subgraph "vLLM Server"
        Server["vLLM Server Process"]
        TP["Tensor Parallelism"]
        Server --> TP
        TP --> GPUs["Multiple GPUs"]
    end

    subgraph "Model Components"
        Chat["Step-Audio-Chat<br>(130B parameters)"]
        Flash["Custom Flash Attention<br>Library"]
    end

    CLI --> Server
    App --> Server
    TP --> Chat
    Chat --> Flash
```

Sources: [README.md:195-212]()

## 2. System Requirements

To successfully run Step-Audio-Chat with vLLM, the following hardware and software requirements must be met:

| Component | Minimum Requirement | Recommended Configuration |
|-----------|---------------------|---------------------------|
| GPU | NVIDIA GPU with CUDA support | 4x A800/H800 GPUs with 80GB memory |
| Memory | Varies based on tensor parallelism | 320GB+ combined GPU memory |
| OS | Linux | Tested on modern Linux distributions |
| Python | 3.10+ | 3.10 |
| CUDA | CUDA 12+ | CUDA 12.4 |

Sources: [README.md:95-107](), [Dockerfile-vllm:1-3]()

## 3. Installation Options

### 3.1 Manual Installation

Follow these steps to manually install the required dependencies:

1. Clone the Step-Audio repository:
```bash
git clone https://github.com/stepfun-ai/Step-Audio.git
cd Step-Audio
```

2. Create and activate a Python environment:
```bash
conda create -n stepaudio python=3.10
conda activate stepaudio
```

3. Install dependencies:
```bash
pip install -r requirements-vllm.txt
```

4. Install the custom vLLM version:
```bash
git clone -b add-step1-model https://github.com/stepfun-ai/vllm.git
cd vllm
pip install -e .
cd ..
```

5. Download the model:
```bash
git lfs install
git clone https://huggingface.co/stepfun-ai/Step-Audio-Chat
```

Sources: [README.md:114-125](), [requirements-vllm.txt:1-22]()

### 3.2 Docker Installation

For a containerized setup, Step-Audio provides a dedicated Dockerfile for vLLM:

1. Build the Docker image:
```bash
docker build -f Dockerfile-vllm -t step-audio-vllm .
```

2. Run the Docker container:
```bash
docker run --rm -ti --gpus all \
    -v /your/code/path:/app -v /your/model/path:/model \
    -p 7860:7860 \
    -p 8000:8000 \
    step-audio-vllm \
    -- bash
```

This container includes all necessary dependencies, including the custom vLLM branch optimized for Step-Audio-Chat.

Sources: [README.md:153-161](), [Dockerfile-vllm:1-35]()

## 4. vLLM Architecture and Tensor Parallelism

```mermaid
flowchart TD
    subgraph "vLLM Server"
        API["REST API (port 8000)"]
        Scheduler["Request Scheduler"]
        Cache["KV Cache Manager"]
        
        subgraph "Tensor Parallel Engine"
            TP["Tensor Parallelism Controller"]
            
            subgraph "GPU 0"
                Shard0["Model Shard 0"]
                KV0["KV Cache Partition"]
            end
            
            subgraph "GPU 1"
                Shard1["Model Shard 1"]
                KV1["KV Cache Partition"]
            end
            
            subgraph "GPU N"
                ShardN["Model Shard N"]
                KVN["KV Cache Partition"]
            end
            
            TP --> Shard0
            TP --> Shard1
            TP --> ShardN
        end
        
        API --> Scheduler
        Scheduler --> TP
        Scheduler --> Cache
        Cache --> KV0
        Cache --> KV1
        Cache --> KVN
    end
    
    Client["Client Application"] --> API
```

Tensor parallelism splits the model's weight matrices across multiple GPUs, enabling:
- Running models that are too large for a single GPU's memory
- Higher throughput through parallel computation
- Lower latency for large models

Sources: [README.md:197-205]()

## 5. Custom Flash Attention Library Configuration

Step-Audio-Chat uses a variant of ALIBI attention which requires a custom flash attention library. This library is provided in the Step-Audio-Chat repository and must be properly configured:

1. Locate the custom library in the Step-Audio-Chat directory:
```
Step-Audio-Chat/lib/
```

2. Set the environment variable before running the model:
```bash
export OPTIMUS_LIB_PATH=/path/to/Step-Audio-Chat/lib
```

Without this configuration, vLLM will not be able to properly execute the attention mechanism in the Step-Audio-Chat model.

Sources: [README.md:203-206]()

## 6. Running the vLLM Server

### 6.1 Starting the Server

Once all dependencies are installed and configured, start the vLLM server:

```bash
# First set the custom flash attention library path
export OPTIMUS_LIB_PATH=/path/to/Step-Audio-Chat/lib

# Start the server with tensor parallelism
# Replace $tp with the number of GPUs to use (e.g., 4)
vllm serve /path/to/Step-Audio-Chat --dtype auto -tp $tp --served-model-name step-audio-chat --trust-remote-code
```

This command starts a REST API server that listens on port 8000 by default. The server loads the Step-Audio-Chat model and distributes it across the specified number of GPUs.

Sources: [README.md:206-209]()

### 6.2 Client Example

Step-Audio provides a sample Python script to interact with the vLLM server:

```bash
python call_vllm_chat.py
```

This script demonstrates how to send requests to the vLLM server and process responses.

Sources: [README.md:211-212]()

## 7. Limitations and Considerations

When using vLLM for Step-Audio-Chat inference, be aware of the following limitations:

1. **Audio Input Restriction**: Since vLLM only loads the language model component, audio input is not supported directly. Only text input can be processed.

2. **Custom vLLM Branch Requirement**: The official vLLM library does not support the Step 1 model architecture. You must use the custom branch provided by the Step-Audio team.

3. **Flash Attention Library Requirement**: The custom flash attention library is essential due to the ALIBI attention variant used in the model.

4. **Network Bandwidth**: When distributing across multiple GPUs, ensure sufficient PCIe or NVLink bandwidth between GPUs to prevent bottlenecks.

Sources: [README.md:198-203]()

## 8. Troubleshooting

Common issues and their solutions:

| Issue | Possible Solution |
|-------|-------------------|
| "CUDA out of memory" error | Increase tensor parallelism degree (-tp parameter) |
| "Library not found" error | Ensure OPTIMUS_LIB_PATH is correctly set |
| Model loading fails | Verify you're using the custom vLLM branch |
| High latency | Check GPU interconnect bandwidth and consider GPU topology |
| API connection errors | Ensure port 8000 is accessible and not blocked by firewall |

Sources: [README.md:203-212]()

## 9. Related Pages

- For end-to-end offline inference, see [Offline Inference](#5.1)
- For web interface usage, see [Web Interface](#5.3)
- For detailed usage of vLLM API, see [Using vLLM](#5.4)

---

# Page: Usage

# Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [offline_inference.py](offline_inference.py)

</details>



This page documents how to use the Step-Audio system for various speech generation and understanding tasks. It covers all available interfaces, inference methods, and provides practical guidance for controlling output speech characteristics. For information about the system architecture and components, see [System Architecture](#2).

## Introduction to Usage Patterns

Step-Audio offers multiple usage patterns to accommodate different requirements and hardware configurations:

```mermaid
flowchart TD
    subgraph "Usage Patterns"
        direction LR
        E2EInference["Offline E2E Inference<br>Full functionality"]
        TTSOnly["TTS-Only Inference<br>Lower resource requirements"]
        WebUI["Web Interface<br>Interactive usage"]
        VLLMServer["vLLM Server<br>Efficient tensor parallelism"]
    end
    
    subgraph "Hardware Requirements"
        HighEnd["High-End<br>4x A800/H800 (265GB+)"]
        MidRange["Mid-Range<br>(16GB+)"]
        LowEnd["Low-End<br>(8GB+)"]
    end
    
    E2EInference --> HighEnd
    TTSOnly --> LowEnd
    WebUI --> MidRange
    VLLMServer --> HighEnd
    
    subgraph "Capabilities"
        AudioUnderstanding["Audio Understanding"]
        TextGeneration["Text Generation"]
        SpeechGeneration["Speech Generation"]
        VoiceCloning["Voice Cloning"]
    end
    
    E2EInference --> AudioUnderstanding & TextGeneration & SpeechGeneration & VoiceCloning
    TTSOnly --> SpeechGeneration & VoiceCloning
    WebUI --> AudioUnderstanding & TextGeneration & SpeechGeneration & VoiceCloning
    VLLMServer --> TextGeneration
```

Sources: [README.md:94-107]()

## System Requirements

Before using Step-Audio, ensure your system meets the minimum requirements:

| Model | Sample Frequency | Minimum GPU Memory |
|-------|------------------|-------------------|
| Step-Audio-Tokenizer | 41.6Hz | 1.5GB |
| Step-Audio-Chat | 41.6Hz | 265GB |
| Step-Audio-TTS-3B | 41.6Hz | 8GB |

**Hardware Recommendations:**
- NVIDIA GPU with CUDA support is required
- Recommended: 4x A800/H800 GPUs with 80GB memory each
- Tested operating system: Linux

**Software Dependencies:**
- Python >= 3.10.0
- PyTorch >= 2.3-cu121
- CUDA Toolkit

Sources: [README.md:94-107](), [README.md:109-126]()

## Inference Methods

### Offline End-to-End Inference

The offline inference script enables both text-to-audio and audio-to-audio processing through the main `StepAudio` class:

```mermaid
sequenceDiagram
    participant User
    participant OfflineScript as "offline_inference.py"
    participant StepAudioClass as "StepAudio Class"
    participant Tokenizer as "Step-Audio-Tokenizer"
    participant LLM as "Step-Audio-Chat (LLM)"
    participant TTS as "Step-Audio-TTS-3B"
    
    User->>OfflineScript: Run with model path
    OfflineScript->>StepAudioClass: Initialize(tokenizer_path, tts_path, llm_path)
    StepAudioClass->>Tokenizer: Load tokenizer
    StepAudioClass->>LLM: Load LLM
    StepAudioClass->>TTS: Load TTS model
    
    alt Text Input
        User->>OfflineScript: Provide text input
        OfflineScript->>StepAudioClass: Call with text messages
        StepAudioClass->>LLM: Process text
        LLM->>StepAudioClass: Return generated text
        StepAudioClass->>TTS: Generate speech
        TTS->>StepAudioClass: Return audio
        StepAudioClass->>OfflineScript: Return text and audio
        OfflineScript->>User: Save audio file
    else Audio Input
        User->>OfflineScript: Provide audio file path
        OfflineScript->>StepAudioClass: Call with audio file path
        StepAudioClass->>Tokenizer: Convert audio to tokens
        Tokenizer->>StepAudioClass: Return tokens
        StepAudioClass->>LLM: Process tokens
        LLM->>StepAudioClass: Return generated text
        StepAudioClass->>TTS: Generate speech
        TTS->>StepAudioClass: Return audio
        StepAudioClass->>OfflineScript: Return text and audio
        OfflineScript->>User: Save audio file
    end
```

To use offline inference:

1. Initialize the StepAudio class with paths to all three required models
2. Provide input as a list of message dictionaries (similar to ChatGPT format)
3. Specify a speaker for the output audio

**Example usage:**

```bash
python offline_inference.py --model-path /path/to/models
```

The script demonstrates both text input and audio input scenarios:

```python
# Text input example
text, audio, sr = model(
    [{"role": "user", "content": "你好，我是你的朋友，我叫小明，你叫什么名字？"}],
    "Tingting",
)

# Audio input example
text, audio, sr = model(
    [{"role": "user", "content": {"type": "audio", "audio": "path/to/audio.wav"}}],
    "Tingting",
)
```

Sources: [offline_inference.py:1-40](), [README.md:165-183]()

### TTS Inference and Voice Cloning

The TTS inference script provides a more resource-efficient way to use just the text-to-speech capabilities:

```mermaid
flowchart TD
    subgraph "TTS Inference Flow"
        Input["Input Text"] --> SynthesisType{"Synthesis Type?"}
        SynthesisType -->|"Standard TTS"| StandardTTS["Use Default Speaker"]
        SynthesisType -->|"Voice Cloning"| CloneTTS["Use Speaker from Prompt"]
        
        StandardTTS --> Speaker["Select Speaker from speakers_info.json"]
        CloneTTS --> PromptAudio["Load Prompt Audio"]
        PromptAudio --> ExtractFeatures["Extract Speaker Features"]
        
        Speaker & ExtractFeatures --> FormatText["Format Text with Modifiers<br>(Emotion, Language, Speed)"]
        FormatText --> GenerateAudio["Generate Audio Output"]
        GenerateAudio --> SaveAudio["Save WAV File"]
    end
```

To use TTS inference:

1. Run the script with the model path and desired output directory
2. Specify the synthesis type (standard TTS or voice cloning)
3. For voice cloning, provide a JSON with speaker information

**Example usage:**

```bash
# Standard TTS
python tts_inference.py --model-path /path/to/models --output-path /path/to/save --synthesis-type tts

# Voice cloning
python tts_inference.py --model-path /path/to/models --output-path /path/to/save --synthesis-type clone
```

For voice cloning, you need to provide speaker information:
```json
{
    "speaker": "custom_speaker_id",
    "prompt_text": "Content of the prompt audio",
    "wav_path": "path/to/prompt_audio.wav"
}
```

Sources: [README.md:172-183]()

### Web Interface

Step-Audio provides two web interfaces built with Gradio:

1. **Chat Demo (app.py)**: Full conversational interface with audio I/O
2. **TTS Demo (tts_app.py)**: Interface for text-to-speech and voice cloning

```mermaid
flowchart TD
    subgraph "Web Interface System"
        subgraph "Chat Interface (app.py)"
            ChatUI["Gradio Web UI"] --> StepAudio["StepAudio Class"]
            StepAudio --> Tokenizer1["Step-Audio-Tokenizer"]
            StepAudio --> LLM["Step-Audio-Chat"]
            StepAudio --> TTS1["Step-Audio-TTS-3B"]
            
            ChatUI --> AudioInput["Audio Input Processing"]
            ChatUI --> TextInput["Text Input Processing"]
            AudioInput & TextInput --> StepAudio
            StepAudio --> ChatResponse["Generated Response"]
            ChatResponse --> ChatUI
        end
        
        subgraph "TTS Interface (tts_app.py)"
            TTSUI["Gradio TTS UI"] --> TTS2["Step-Audio-TTS-3B"]
            TTSUI --> TextModifiers["Text with Style Modifiers"]
            TTSUI --> SpeakerSelection["Speaker Selection"]
            TTSUI --> VoicePrompt["Voice Prompt Upload"]
            
            TextModifiers & SpeakerSelection & VoicePrompt --> TTS2
            TTS2 --> GeneratedSpeech["Generated Speech Audio"]
            GeneratedSpeech --> TTSUI
        end
    end
```

To launch the web interfaces:

```bash
# Chat demo
python app.py --model-path /path/to/models

# TTS demo
python tts_app.py --model-path /path/to/models
```

The interfaces will be available at http://localhost:7860 by default.

Sources: [README.md:185-195]()

### Using vLLM for Efficient Inference

For efficiency with the large 130B model, Step-Audio supports inference using vLLM with tensor parallelism:

```mermaid
flowchart TD
    subgraph "vLLM Inference Setup"
        CLI["Command Line Interface"] --> VLLMServer["vLLM Server"]
        VLLMServer --> StepAudioChat["Step-Audio-Chat Model"]
        ExternalApp["External Application"] --> RESTClient["REST API Client"]
        RESTClient --> VLLMServer
        PyClient["Python Client<br>(call_vllm_chat.py)"] --> VLLMServer
    end
    
    subgraph "Hardware Configuration"
        VLLMServer --> TensorParallelism["Tensor Parallelism<br>Across Multiple GPUs"]
    end
```

To use Step-Audio with vLLM:

1. Set up the custom flash attention library (required for the ALIBI attention variant in Step-Audio-Chat)
2. Launch the vLLM server with tensor parallelism
3. Use the provided sample client or interact through the REST API

**Example usage:**

```bash
# Set up the flash attention library path
export OPTIMUS_LIB_PATH=/path/to/models/Step-Audio-Chat/lib

# Launch vLLM server with tensor parallelism
vllm serve /path/to/models/Step-Audio-Chat --dtype auto -tp $num_gpus --served-model-name step-audio-chat --trust-remote-code

# Use the sample client
python call_vllm_chat.py
```

**Note:** The official vLLM doesn't support the Step 1 model. You need to use the development branch from https://github.com/stepfun-ai/vllm/tree/add-step1-model.

Sources: [README.md:197-213]()

## Controlling Speech Output

Step-Audio provides fine-grained control over speech output through instruction-based controls:

```mermaid
flowchart LR
    subgraph "Speech Control Dimensions"
        Language["Language Control<br>- Chinese<br>- English<br>- Japanese<br>- Code-switching"]
        Emotion["Emotional Control<br>- Joy<br>- Sadness<br>- Anger<br>- Neutral"]
        Speed["Speed Control<br>- Fast<br>- Normal<br>- Slow"]
        Style["Style Control<br>- Rap<br>- Singing<br>- Dialect<br>- Character voice"]
    end
    
    User["User Input"] --> TTS["Step-Audio-TTS-3B"]
    Language & Emotion & Speed & Style --> TTS
    TTS --> Output["Speech Output"]
```

### Language Control

Step-Audio supports multiple languages and can switch between them:

- Chinese (Mandarin)
- English
- Japanese
- Code-switching (mixing languages)

**Example:**
```
"Please respond in English"
"请用中文回答"
"日本語で話してください"
```

### Emotional Control

Control the emotion of the generated speech:

- Joy/Happiness
- Sadness
- Anger
- Neutral

**Example:**
```
"Please respond with a happy tone"
"用悲伤的语气回答"
```

### Speed Control

Adjust the speech rate:

- Fast
- Normal
- Slow

**Example:**
```
"Please speak faster"
"请慢一点说"
```

### Style Control

Apply various speaking styles:

- Rap
- Singing
- Regional dialects (Cantonese, Sichuanese)
- Character voices (through voice cloning)

**Example:**
```
"Rap your response"
"唱一首歌"
"用粤语回答"
```

Sources: [README.md:44-52](), [README.md:655-686]()

## Docker Deployment

Step-Audio can be deployed using Docker for easier environment setup:

```mermaid
flowchart TD
    subgraph "Docker Deployment Options"
        StandardDocker["Standard Docker<br>Full Step-Audio"] --> BuildStandard["docker build . -t step-audio"]
        BuildStandard --> RunStandard["Run Standard Container<br>Map volumes & ports"]
        
        VLLMDocker["vLLM Docker<br>Tensor Parallelism"] --> BuildVLLM["docker build -f Dockerfile-vllm -t step-audio-vllm"]
        BuildVLLM --> RunVLLM["Run vLLM Container<br>Map volumes & ports"]
    end
```

To use Step-Audio with Docker:

1. Build the appropriate Docker image
2. Run the container with GPU access, volume mounts, and port mapping

**Example commands:**

```bash
# Build standard Docker image
docker build . -t step-audio

# Run standard Docker
docker run --rm -ti --gpus all \
    -v /your/code/path:/app -v /your/model/path:/model \
    -p 7860:7860 \
    step-audio \
    -- bash

# Build vLLM Docker image
docker build -f Dockerfile-vllm -t step-audio-vllm .

# Run vLLM Docker
docker run --rm -ti --gpus all \
    -v /your/code/path:/app -v /your/model/path:/model \
    -p 7860:7860 \
    -p 8000:8000 \
    step-audio-vllm \
    -- bash
```

Sources: [README.md:137-162]()

---

# Page: Offline Inference

# Offline Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [offline_inference.py](offline_inference.py)

</details>



This page explains how to use Step-Audio for offline end-to-end inference, which allows processing audio and text through the entire pipeline in a non-streaming fashion. For real-time inference information, see [Real-time Inference Pipeline](#2.4). For TTS-specific inference, see [TTS Inference](#5.2).

## 1. Overview

Offline inference enables batch processing of audio or text inputs through the full Step-Audio pipeline, providing complete end-to-end functionality without the complexity of real-time streaming. This approach is ideal for applications that don't require immediate responses or for batch processing of audio files.

The offline inference functionality is primarily implemented in the `offline_inference.py` script, which serves as a wrapper around the core `StepAudio` class.

```mermaid
flowchart TD
    subgraph "Offline Inference"
        CLI["Command Line Interface"]
        OfflineScript["offline_inference.py"]
        
        CLI --> OfflineScript
        OfflineScript --> CoreOrchestrator["StepAudio Class"]
    end
    
    subgraph "Core Models"
        CoreOrchestrator --> Tokenizer["Step-Audio-Tokenizer"]
        CoreOrchestrator --> LLM["Step-Audio-Chat (130B)"]
        CoreOrchestrator --> TTS["Step-Audio-TTS-3B"]
    end
    
    subgraph "Input/Output Types"
        TextIn["Text Input"] --> OfflineScript
        AudioIn["Audio Input (.wav)"] --> OfflineScript
        OfflineScript --> TextOut["Text Output"]
        OfflineScript --> AudioOut["Audio Output (.wav)"]
    end
```

Sources: [offline_inference.py:1-41](), [README.md:165-170]()

## 2. System Requirements

Offline inference requires significant computational resources, especially when using the full Step-Audio-Chat model. The system requirements for running offline inference are:

| Model Component | Minimum GPU Memory |
|-----------------|-------------------|
| Step-Audio-Tokenizer | 1.5GB |
| Step-Audio-Chat | 265GB |
| Step-Audio-TTS-3B | 8GB |
| **Total Required** | **~275GB** |

This typically requires a multi-GPU setup, such as 4x A800/H800 GPUs with 80GB memory each. The code has been tested on Linux systems with Python 3.10+.

Sources: [README.md:94-107]()

## 3. Inference Process

The offline inference process follows a defined sequence of operations depending on whether the input is text or audio.

```mermaid
flowchart LR
    Input["Input"]
    
    subgraph "Text Input Path"
        TextInput["Text Input"] --> ProcessText["Process Text"]
        ProcessText --> GenerateResponse["LLM Generate Response"]
        GenerateResponse --> SynthesizeSpeech["TTS Synthesize Speech"]
    end
    
    subgraph "Audio Input Path"
        AudioInput["Audio Input"] --> TokenizeAudio["Tokenize Audio"]
        TokenizeAudio --> GenerateResponseFromAudio["LLM Generate Response"]
        GenerateResponseFromAudio --> SynthesizeSpeechFromAudio["TTS Synthesize Speech"]
    end
    
    Input --> TextInput
    Input --> AudioInput
    
    SynthesizeSpeech --> Output["Output (Text + Audio)"]
    SynthesizeSpeechFromAudio --> Output
```

Sources: [offline_inference.py:19-36]()

## 4. Usage

### Basic Usage

The `offline_inference.py` script provides a straightforward interface for performing offline inference:

```bash
python offline_inference.py --model-path /path/to/models
```

The `--model-path` argument should point to the directory containing the three model subdirectories:
- Step-Audio-Tokenizer
- Step-Audio-Chat
- Step-Audio-TTS-3B

### Code Structure

The core functionality is implemented through the `StepAudio` class, which orchestrates the interaction between the tokenizer, LLM, and TTS components:

```mermaid
classDiagram
    class StepAudio {
        +tokenizer
        +tts_model
        +llm_model
        +__call__(messages, speaker_id)
    }
    
    class OfflineInference {
        +main()
    }
    
    OfflineInference --> StepAudio : instantiates
```

Sources: [offline_inference.py:12-17]()

## 5. Input and Output Formats

The `StepAudio` class accepts inputs in a conversation format similar to the ChatGPT API, where each message has a `role` and `content`:

### Text Input Example

For text inputs, the content is a simple string:

```python
messages = [{"role": "user", "content": "你好，我是你的朋友，我叫小明，你叫什么名字？"}]
```

### Audio Input Example

For audio inputs, the content is an object with `type` and `audio` fields:

```python
messages = [
    {
        "role": "user",
        "content": {"type": "audio", "audio": "path/to/audio.wav"}
    }
]
```

### Output Format

The `StepAudio` class returns a tuple of three elements:
1. The generated text response
2. The generated audio response (as a tensor)
3. The sample rate of the audio

Sources: [offline_inference.py:20-36]()

## 6. Examples

The `offline_inference.py` script includes two examples:

### Text-to-Audio (TQTA)

This example processes a text input and generates both text and audio outputs:

```python
text, audio, sr = model(
    [{"role": "user", "content": "你好，我是你的朋友，我叫小明，你叫什么名字？"}],
    "Tingting",
)
torchaudio.save("output/output_e2e_tqta.wav", audio, sr)
```

### Audio-to-Audio (AQTA)

This example processes an audio input and generates both text and audio outputs:

```python
text, audio, sr = model(
    [
        {
            "role": "user",
            "content": {"type": "audio", "audio": "output/output_e2e_tqta.wav"},
        }
    ],
    "Tingting",
)
torchaudio.save("output/output_e2e_aqta.wav", audio, sr)
```

Sources: [offline_inference.py:20-36]()

## 7. Multi-turn Conversations

While not explicitly shown in the example code, the message format supports multi-turn conversations by including multiple messages in the array:

```python
messages = [
    {"role": "user", "content": "你好，我叫小明"},
    {"role": "assistant", "content": "你好小明，我是Step-Audio助手"},
    {"role": "user", "content": "你能告诉我今天的天气吗？"}
]
```

This allows for complex dialogue modeling where context from previous turns is maintained.

Sources: [README.md:42-53]()

## 8. Relation to Other Components

The offline inference functionality is part of a larger ecosystem of interfaces available in the Step-Audio system:

```mermaid
flowchart TD
    User([User])
    
    subgraph "Interface Options"
        OfflineInference["offline_inference.py<br>(End-to-end batch processing)"]
        TTSInference["tts_inference.py<br>(TTS & Voice Cloning)"]
        WebUI["Gradio Web Interface<br>(Interactive demos)"]
        VLLM["vLLM Server<br>(High-performance text-only)"]
    end
    
    User --> OfflineInference
    User --> TTSInference
    User --> WebUI
    User --> VLLM
    
    subgraph "Core Functionality"
        StepAudio["StepAudio Class"]
    end
    
    OfflineInference --> StepAudio
    WebUI --> StepAudio
    
    TTSInference --> TTSOnly["Step-Audio-TTS-3B Only"]
    VLLM --> LLMOnly["Step-Audio-Chat Only"]
```

Sources: [README.md:165-212]()

## 9. Troubleshooting

When using offline inference, there are several common issues to be aware of:

1. **Memory Errors**: The full model requires ~275GB of VRAM. If you encounter CUDA out-of-memory errors, ensure you have sufficient GPU resources or consider using the vLLM approach for text-only input.

2. **Missing Models**: Ensure all three model components (Tokenizer, Chat, TTS) are properly downloaded and placed in the correct directory structure.

3. **Audio Format Issues**: The system expects WAV files. If you're using other formats, convert them to WAV before processing.

Sources: [README.md:94-107](), [README.md:197-212]()

---

# Page: TTS Inference

# TTS Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/prompt_wav_yuqian.wav](examples/prompt_wav_yuqian.wav)
- [examples/prompt_wav_zhaobenshan.wav](examples/prompt_wav_zhaobenshan.wav)
- [tts_inference.py](tts_inference.py)

</details>



This document covers the text-to-speech (TTS) inference capabilities of Step-Audio, focusing specifically on how to use the Step-Audio-TTS-3B model for both standard text-to-speech synthesis and voice cloning. For information about using TTS within the web interface, see [Web Interface](#5.3), and for details on the complete end-to-end speech processing pipeline, see [Offline Inference](#5.1).

## Overview

The TTS inference system provides a lightweight method for generating high-quality speech from text input. It supports a wide range of features including:

- Multilingual speech (Chinese, English, Japanese)
- Emotional expression control
- Regional dialect support (e.g., Cantonese, Sichuanese)
- Adjustable speech rates
- Special vocal styles (rap, singing, humming)
- Voice cloning from audio samples

The system is designed to operate efficiently with modest hardware requirements compared to the full Step-Audio-Chat model.

Sources: [README.md:42-53](), [README.md:101-102]()

## System Architecture

The TTS inference process follows a straightforward workflow that can branch into either standard TTS or voice cloning paths:

```mermaid
flowchart TD
    subgraph "Input Methods"
        TextInput["Text Input"]
        SpeakerSelect["Speaker Selection"]
        CloneAudio["Voice Clone Prompt<br>(WAV file)"]
    end
    
    subgraph "TTS Processing Pipeline"
        TextInput --> TextPreprocess["Text Preprocessing<br>(Format with modifiers)"]
        SpeakerSelect --> GetSpeakerInfo["Retrieve Speaker Info<br>(From speakers_info.json)"]
        
        CloneAudio --> AudioProcess["Process Clone Audio"]
        AudioProcess --> ExtractFeatures["Extract Speaker Features"]
        
        TextPreprocess & GetSpeakerInfo --> StandardTTS["Standard TTS Path"]
        TextPreprocess & ExtractFeatures --> CloneTTS["Voice Cloning Path"]
        
        StandardTTS --> ModelSelect{"Special Mode?<br>(RAP, Singing)"}
        CloneTTS --> ModelSelect
        
        ModelSelect -->|"Yes"| SpecialModel["Music-specific Model"]
        ModelSelect -->|"No"| StandardModel["Standard Model"]
        
        SpecialModel --> TokenGeneration["Generate Audio Tokens"]
        StandardModel --> TokenGeneration
        TokenGeneration --> Vocoder["Neural Vocoder"]
    end
    
    Vocoder --> OutputAudio["Audio Output<br>(WAV file)"]
```

Sources: [tts_inference.py:8-37](), [README.md:56-77]()

## Code Components

The TTS inference system is built around two main components:

```mermaid
classDiagram
    class StepAudioTokenizer{
        +load_model()
        +encode()
        +decode()
    }
    
    class StepAudioTTS{
        +load_model()
        +__call__(text, speaker, clone_speaker=None)
        -process_clone_audio()
        -generate_tokens()
        -synthesize_audio()
    }
    
    StepAudioTTS --> StepAudioTokenizer : uses
```

The `tts_inference.py` script serves as the command-line interface to the TTS functionality, instantiating these core components and facilitating the generation process.

Sources: [tts_inference.py:1-5](), [tts_inference.py:22-34]()

## Usage

### Command Line Interface

The primary way to use TTS inference is through the `tts_inference.py` script:

```bash
python tts_inference.py --model-path /path/to/models --output-path /path/to/save/audio --synthesis-type tts
```

For voice cloning:

```bash
python tts_inference.py --model-path /path/to/models --output-path /path/to/save/audio --synthesis-type clone
```

Sources: [tts_inference.py:9-21]()

### Available Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--model-path` | Base path for model files (required) | None |
| `--output-path` | Directory to save synthesized audio (required) | None |
| `--synthesis-type` | Synthesis method (`tts` or `clone`) | `tts` |

Sources: [tts_inference.py:9-20]()

## TTS Modes

### Standard TTS

For standard TTS, the system uses predefined speakers with known characteristics. The example in the code uses a speaker named "Tingting" to synthesize rap-style speech:

```python
text = "（RAP）我踏上自由的征途，追逐那遥远的梦想，挣脱束缚的枷锁，让心灵随风飘荡，每一步都充满力量，每一刻都无比闪亮，自由的信念在燃烧，照亮我前进的方向!"
output_audio, sr = tts_engine(text, "Tingting")
```

The output is saved as a WAV file in the specified output directory.

Sources: [tts_inference.py:26-29]()

### Voice Cloning

Voice cloning requires a sample audio file of the target voice. The system extracts key voice characteristics from this sample and applies them to synthesize new speech with the same voice identity:

```python
clone_speaker = {
    "speaker": "test",
    "prompt_text": "叫做秋风起蟹脚痒，啊，什么意思呢？就是说这秋风一起啊，螃蟹就该上市了。", 
    "wav_path": "examples/prompt_wav_yuqian.wav"
}
text_clone = "人活一辈子，生老病死，总得是有高峰，有低谷，有顺境，有逆境，每个人都差不多。要不老话怎么讲，三十年河东，三十年河西呢。"
output_audio, sr = tts_engine(text_clone, "", clone_speaker)
```

The `clone_speaker` dictionary contains:
- `speaker`: An identifier for the cloned voice
- `prompt_text`: The transcription of the voice sample
- `wav_path`: Path to the voice sample WAV file

Sources: [tts_inference.py:30-34](), [README.md:656-659]()

## Advanced Features

### Controlling Speech Output

The TTS system supports various modifiers that can be included in the text to control the speech output:

1. **Emotional Control**: Express emotions like joy, sadness, or anger
2. **Speed Control**: Adjust the speaking rate from very slow to very fast
3. **Style Control**: Special modes like RAP, singing, or humming

These modifiers are typically included in parentheses at the beginning of the text, as shown in the RAP example above: `（RAP）`.

For more detailed information on controlling speech output, see [Controlling Speech Output](#5.5).

Sources: [README.md:42-53](), [README.md:661-672]()

### Multilingual Support

Step-Audio-TTS-3B supports multiple languages including:
- Chinese (Mandarin and dialects)
- English
- Japanese

The system automatically detects the language of the input text and applies appropriate pronunciation rules.

Sources: [README.md:42-46](), [README.md:674-678]()

### Special Modes

The TTS system includes specialized models for music-related speech:
- **RAP**: For rhythmic speaking with musical qualities
- **Singing**: For full vocal performance
- **Humming**: For melody generation without lyrics

Examples of these special modes are available in the repository and can be accessed through the appropriate modifiers in the input text.

Sources: [README.md:680-685]()

## Performance

The Step-Audio-TTS-3B model demonstrates strong performance across various metrics:

| Test Set | Character Error Rate (CER) | Word Error Rate (WER) |
|----------|---------------------------|----------------------|
| test-zh | 1.31% | - |
| test-en | - | 2.31% |

These metrics indicate the model's ability to produce accurate speech that correctly represents the input text.

Sources: [README.md:327-433]()

## System Requirements

The TTS inference system has modest hardware requirements compared to the full Step-Audio system:

| Component | GPU Memory Required | Sample Frequency |
|-----------|---------------------|-----------------|
| Step-Audio-TTS-3B | 8GB | 41.6Hz |
| Step-Audio-Tokenizer | 1.5GB | 41.6Hz |

Sources: [README.md:95-102]()

## Integration with Other Components

While the TTS inference can be used independently, it's also designed to work as part of the larger Step-Audio system:

```mermaid
flowchart TD
    subgraph "Interfaces"
        CLI["Command Line Interface<br>(tts_inference.py)"]
        WebUI["Web Interface<br>(tts_app.py)"]
        OfflineInf["Offline Inference<br>(offline_inference.py)"]
    end
    
    subgraph "Core Components"
        SATTS["StepAudioTTS<br>(Step-Audio-TTS-3B)"]
        SAT["StepAudioTokenizer<br>(Step-Audio-Tokenizer)"]
        SAC["StepAudioChat<br>(Step-Audio-Chat)"]
    end
    
    CLI --> SATTS
    WebUI --> SATTS
    OfflineInf --> SAC
    
    SATTS --> SAT
    SAC --> SATTS
    SAC --> SAT
    
    SATTS --> OutputAudio["Audio Output<br>(WAV file)"]
```

The TTS component can be used:
1. As a standalone TTS service through `tts_inference.py`
2. As part of a web interface through `tts_app.py`
3. Integrated with the chat model to convert text responses to speech

Sources: [README.md:127-135](), [README.md:164-180]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)
- [tts_app.py](tts_app.py)

</details>



This document provides technical documentation for the web interfaces provided by the Step-Audio system. These interfaces allow users to interact with the Step-Audio models through graphical user interfaces built with Gradio. For command-line usage options, see [Offline Inference](#5.1) and [TTS Inference](#5.2).

## Overview

Step-Audio provides two separate web interfaces:

1. **Chat Web Interface (`app.py`)**: A multimodal conversation interface that supports both text and audio inputs/outputs using the Step-Audio-Chat model.

2. **TTS Web Interface (`tts_app.py`)**: A dedicated text-to-speech interface with multiple modes and customization options using the Step-Audio-TTS-3B model.

```mermaid
flowchart LR
    User([User]) --- WebInterfaces

    subgraph WebInterfaces["Web Interfaces"]
        ChatInterface["Chat Interface<br>(app.py)"]
        TTSInterface["TTS Interface<br>(tts_app.py)"]
    end

    subgraph Models["Core Models"]
        Tokenizer["StepAudioTokenizer"]
        ChatModel["StepAudioChat (130B)"]
        TTSModel["StepAudioTTS (3B)"]
    end

    ChatInterface --> StepAudio["StepAudio Class"]
    StepAudio --> Tokenizer
    StepAudio --> ChatModel
    StepAudio --> TTSModel
    
    TTSInterface --> TTSModel
    TTSInterface --> Tokenizer
```

Sources: [README.md:164-195]()

## Chat Web Interface

The Chat Web Interface provides an interactive way to communicate with the Step-Audio-Chat model through a Gradio-based UI. It supports both text and audio inputs and generates both text and audio responses.

### Architecture

The interface is built using Gradio's Blocks API and orchestrates several components:

```mermaid
classDiagram
    class GradioBlocks {
        +chatbot: Chatbot
        +history: State
        +system_prompt: Textbox
        +mic: Audio
        +text: Textbox
        +buttons: Button[]
        +queue()
        +launch()
    }
    
    class StepAudio {
        +tokenizer_path: str
        +tts_path: str
        +llm_path: str
        +__call__(history, speaker)
    }
    
    class CustomAsr {
        +model: AutoModel
        +run(audio_path)
    }
    
    class HelperFunctions {
        +add_message()
        +reset_state()
        +predict()
        +save_tmp_audio()
    }
    
    GradioBlocks --> StepAudio: initializes
    GradioBlocks --> CustomAsr: initializes
    GradioBlocks --> HelperFunctions: uses
```

Sources: [app.py:1-52](), [app.py:95-168]()

### Components

The Chat Web Interface consists of the following components:

1. **System Prompt**: A textbox for setting the behavior context for the model
2. **Chatbot Display**: Shows the conversation history with both text and audio messages
3. **Audio Input**: Microphone recorder for capturing user's speech
4. **Text Input**: Text field for typing messages
5. **Control Buttons**:
   - **Submit**: Sends user input to the model
   - **Clear History**: Resets the conversation
   - **Regenerate**: Retries the last response

Sources: [app.py:96-120]()

### Processing Flow

When a user interacts with the Chat Web Interface, the following sequence occurs:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Gradio Interface"
    participant ASR as "CustomAsr"
    participant StepAudio
    
    User->>WebUI: Submit text/audio
    alt Audio Input
        WebUI->>ASR: run(audio_path)
        ASR->>WebUI: Return transcription
    end
    
    WebUI->>StepAudio: __call__(history, speaker)
    Note over StepAudio: Processes with Tokenizer,<br>LLM, and TTS models
    StepAudio->>WebUI: Return text and audio
    WebUI->>User: Display response
```

Sources: [app.py:68-92](), [app.py:122-162]()

### Implementation Details

The main functions handling the conversation flow are:

1. `add_message()`: Adds a user message to the chatbot display and history
2. `predict()`: Processes the user input and generates a response using the StepAudio model
3. `reset_state()`: Clears the chat history while maintaining the system prompt

Key implementation characteristics:
- Conversation history is stored as a list of role-content pairs
- Audio inputs are transcribed using the CustomAsr class
- Temporary audio files are managed in the `/tmp/gradio/` directory

Sources: [app.py:36-67]()

## TTS Web Interface

The TTS Web Interface provides a dedicated interface for text-to-speech functionality, with multiple modes and extensive customization options.

### Architecture

The TTS interface is organized into three tabs, each handling a different mode of operation:

```mermaid
flowchart TD
    User([User]) --> GradioBlocks["Gradio Blocks Interface"]
    
    GradioBlocks --> CommonTab["Common TTS Tab"]
    GradioBlocks --> MusicTab["RAP/Humming Tab"]
    GradioBlocks --> CloneTab["Voice Clone Tab"]
    
    CommonTab --> tts_common
    MusicTab --> tts_music
    CloneTab --> tts_clone
    
    subgraph Functions["Processing Functions"]
        tts_common["tts_common()"]
        tts_music["tts_music()"]
        tts_clone["tts_clone()"]
        save_audio["save_audio()"]
    end
    
    tts_common --> StepAudioTTS["StepAudioTTS"]
    tts_music --> StepAudioTTS
    tts_clone --> StepAudioTTS
    
    StepAudioTTS --> StepAudioTokenizer
    
    tts_common --> save_audio
    tts_music --> save_audio
    tts_clone --> save_audio
```

Sources: [tts_app.py:61-188]()

### Modes and Controls

The TTS Web Interface offers three primary modes through tabs:

1. **Common TTS**:
   - Text input field
   - Speaker selection dropdown
   - Emotion style selection
   - Language/dialect selection
   - Speech rate control

2. **RAP/Humming Mode**:
   - Lyrics input field
   - Speaker selection
   - Performance mode selection (RAP or Humming)

3. **Voice Clone**:
   - Text input for target synthesis
   - Reference audio file upload
   - Reference text transcription
   - Emotion, language, and speed controls

Sources: [tts_app.py:72-185]()

### Available Options

The interface provides the following customization options:

| Category | Available Options |
|----------|-------------------|
| Emotion Styles | "高兴1", "高兴2", "生气1", "生气2", "悲伤1", "撒娇1" |
| Languages/Dialects | "中文", "英文", "韩语", "日语", "四川话", "粤语", "广东话" |
| Speech Rates | "慢速1", "慢速2", "快速1", "快速2" |
| Speakers | "Tingting" |
| Music Modes | "RAP", "Humming (哼唱)" |

Sources: [tts_app.py:63-66]()

### Implementation Details

The TTS interface defines three main processing functions:

1. `tts_common()`: Handles standard text-to-speech generation with customization options
2. `tts_music()`: Processes RAP or humming generation requests
3. `tts_clone()`: Manages voice cloning with a reference audio file

Each function:
1. Formats the input text with any control markers (emotion, language, speed)
2. Calls the TTS engine
3. Saves the generated audio to disk
4. Returns the file path for playback

Sources: [tts_app.py:10-58]()

#### Voice Cloning Specifics

For voice cloning, the interface creates a speaker information dictionary with:
- `wav_path`: Path to the uploaded reference audio
- `speaker`: Set to "custom_voice"
- `prompt_text`: The transcription of the reference audio

Sources: [tts_app.py:43-58]()

## Launching and Configuration

Both web interfaces share similar command-line options for configuration.

### Launch Commands

```bash
# Chat Web Interface
python app.py --model-path where_you_download_dir [--server-port PORT] [--server-name HOST] [--share]

# TTS Web Interface
python tts_app.py --model-path where_you_download_dir [--server-port PORT] [--server-name HOST] [--tmp_dir DIR]
```

Sources: [README.md:182-195](), [app.py:171-193](), [tts_app.py:191-208]()

### Command-Line Options

| Option | Description | Default | Interface |
|--------|-------------|---------|-----------|
| `--model-path` | Path to directory containing model weights | (Required) | Both |
| `--server-port` | Port for the web server | 7860 | Both |
| `--server-name` | Hostname for the web server | 0.0.0.0 | Both |
| `--share` | Enable public sharing of the demo | False | Chat only |
| `--tmp_dir` | Directory for temporary audio files | /tmp/gradio | TTS only |

Sources: [app.py:175-186](), [tts_app.py:193-201]()

### Model Requirements

Both interfaces require the following directory structure in the specified `--model-path`:

```
model_path/
├── Step-Audio-Tokenizer/
├── Step-Audio-Chat/        # Required for Chat interface
└── Step-Audio-TTS-3B/
```

Sources: [app.py:188-192](), [tts_app.py:206-207]()

## Deployment Considerations

When deploying the web interfaces, consider the following:

1. **Resource Requirements**:
   - The Chat interface requires significant GPU memory (265GB recommended) if using the full Step-Audio-Chat model
   - The TTS interface requires less memory (8GB minimum)

2. **Docker Deployment**:
   Two Docker configurations are provided in the repository:
   - Standard Docker for both interfaces
   - vLLM-optimized Docker for tensor-parallel inference

3. **Performance Optimization**:
   - For production deployments with limited resources, consider using the vLLM server approach for the Chat interface as described in [Using vLLM](#5.4)

Sources: [README.md:95-103](), [README.md:137-162]()

---

# Page: Using vLLM

# Using vLLM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile-vllm](Dockerfile-vllm)
- [README.md](README.md)
- [call_vllm_chat.py](call_vllm_chat.py)

</details>



This documentation provides detailed instructions for setting up and using vLLM (Velocity Large Language Model inference) with Step-Audio-Chat. vLLM enables efficient tensor parallelism for the 130B parameter Step-Audio-Chat model, allowing it to be distributed across multiple GPUs for inference. For information about other deployment methods, see [Offline Inference](#5.1) and [Web Interface](#5.3).

## 1. Overview

vLLM is recommended for deploying the Step-Audio-Chat model due to its ability to efficiently distribute the large model across multiple GPUs using tensor parallelism. This approach offers several advantages:

- Overcomes the 265GB GPU memory requirement of the full model
- Enables efficient serving through optimized memory management
- Provides a standardized API compatible with OpenAI's interface

Note that when using vLLM, you can only use text input (not audio input) since vLLM only loads the language model component, not the audio tokenizer.

```mermaid
flowchart LR
    User["User"] --> vLLMServer["vLLM Server"]
    vLLMServer <--> TPInference["Tensor Parallel Inference"]
    
    subgraph "GPU Resources"
        TPInference --> GPU1["GPU 1"]
        TPInference --> GPU2["GPU 2"]
        TPInference --> GPU3["GPU 3"]
        TPInference --> GPU4["GPU 4"]
    end
    
    vLLMServer --> Client["OpenAI-compatible Client"]
    Client --> Application["Application"]
```

Sources: [README.md:195-213]()

## 2. Requirements

### 2.1 Hardware Requirements

To effectively run the Step-Audio-Chat model with vLLM, you'll need:

- Multiple NVIDIA GPUs with CUDA support
- Recommended: 4x A800/H800 GPUs with 80GB memory each
- Minimum: Enough combined GPU memory to hold the 130B parameter model

### 2.2 Software Requirements

- Python >= 3.10
- PyTorch >= 2.3-cu121
- CUDA Toolkit
- Custom vLLM branch: https://github.com/stepfun-ai/vllm/tree/add-step1-model
- Custom flash attention library (included in Step-Audio-Chat repository)

Sources: [README.md:95-107](), [README.md:200-203]()

## 3. Installation and Setup

### 3.1 Docker Setup (Recommended)

The easiest way to set up vLLM for Step-Audio is using the provided Dockerfile:

```bash
# Build vLLM docker image
docker build -f Dockerfile-vllm -t step-audio-vllm .

# Run vLLM docker container
docker run --rm -ti --gpus all \
    -v /your/code/path:/app -v /your/model/path:/model \
    -p 7860:7860 \
    -p 8000:8000 \
    step-audio-vllm \
    -- bash
```

Sources: [README.md:151-162](), [Dockerfile-vllm:1-35]()

### 3.2 Manual Setup

If you prefer to set up without Docker:

1. Clone the repository and install dependencies:

```bash
git clone https://github.com/stepfun-ai/Step-Audio.git
conda create -n stepaudio python=3.10
conda activate stepaudio
cd Step-Audio
pip install -r requirements-vllm.txt
```

2. Install the custom vLLM branch:

```bash
git clone -b add-step1-model https://github.com/stepfun-ai/vllm.git
cd vllm
pip install -e .
```

3. Download the Step-Audio-Chat model:

```bash
git lfs install
git clone https://huggingface.co/stepfun-ai/Step-Audio-Chat
```

Sources: [README.md:114-126](), [README.md:200-201]()

## 4. Running the vLLM Server

### 4.1 Configuring Flash Attention

The Step-Audio-Chat model uses a custom attention mechanism (ALIBI variant) that requires a custom flash attention library. Before running the server, you must export the path to this library:

```bash
export OPTIMUS_LIB_PATH=where_you_download_dir/Step-Audio-Chat/lib
```

This is critical as the official flash attention library is not compatible with the model.

Sources: [README.md:202-203]()

### 4.2 Starting the Server

```bash
vllm serve where_you_download_dir/Step-Audio-Chat --dtype auto -tp $tp --served-model-name step-audio-chat --trust-remote-code
```

Key parameters:
- `where_you_download_dir`: Path to the Step-Audio-Chat model directory
- `--dtype auto`: Automatically select the appropriate precision
- `-tp $tp`: Number of GPUs to use for tensor parallelism (set $tp to the number of available GPUs)
- `--served-model-name step-audio-chat`: Name to identify the model when making API calls
- `--trust-remote-code`: Allows execution of custom code in the model

The server will start on port 8000 by default and provide an OpenAI-compatible API.

```mermaid
flowchart TD
    Start["Start vLLM Server"] --> ExportLib["Export OPTIMUS_LIB_PATH"]
    ExportLib --> LaunchServer["Launch vLLM serve Command"]
    LaunchServer --> DistributeModel["Distribute Model Across GPUs"]
    DistributeModel --> ServerReady["Server Ready on Port 8000"]
    
    subgraph "Tensor Parallelism"
        DistributeModel --> |"Split Layer 1-N/4"| GPU1["GPU 1"]
        DistributeModel --> |"Split Layer N/4-N/2"| GPU2["GPU 2"]
        DistributeModel --> |"Split Layer N/2-3N/4"| GPU3["GPU 3"]
        DistributeModel --> |"Split Layer 3N/4-N"| GPU4["GPU 4"]
    end
```

Sources: [README.md:208]()

## 5. Interacting with the vLLM Server

### 5.1 API Interface

The vLLM server provides an OpenAI-compatible API endpoint at http://localhost:8000/v1/. You can use the OpenAI Python client library to interact with it.

### 5.2 Example Usage

The repository includes a sample client script `call_vllm_chat.py` that demonstrates how to interact with the server:

```python
from openai import OpenAI

# Initialize client
server_url = "http://127.0.0.1:8000/v1"
client = OpenAI(base_url=server_url, api_key="whatever")

# Prepare messages
messages = [
    {
        "role": "system",
        "content": "You are an AI designed for conversation, currently unable to connect to the internet.",
    },
    {"role": "user", "content": "Introduce yourself."},
]

# Make API call
completion = client.chat.completions.create(
    model="step-audio-chat",
    messages=messages,
)

# Print response
res = completion.choices[0].message.content
print(res)
```

To run the example:

```bash
python call_vllm_chat.py
```

You can customize the server URL and model name with command-line arguments:

```bash
python call_vllm_chat.py --server-url http://your-server:8000 --model-name your-model-name
```

Sources: [call_vllm_chat.py:1-34]()

### 5.3 Integration with Applications

The vLLM server can be integrated with any application that supports the OpenAI API format:

```mermaid
flowchart LR
    subgraph "Client Application"
        AppCode["Application Code"] --> OpenAIClient["OpenAI Client"]
    end
    
    OpenAIClient --> |"HTTP POST /v1/chat/completions"| vLLMServer["vLLM Server"]
    
    subgraph "vLLM Server"
        vLLMServer --> ModelLoader["Load Step-Audio-Chat"]
        ModelLoader --> InferenceEngine["Tensor Parallel Inference"]
        InferenceEngine --> ResponseGen["Generate Response"]
    end
    
    ResponseGen --> |"JSON Response"| OpenAIClient
```

Sources: [call_vllm_chat.py:18-33]()

## 6. Limitations and Considerations

When using vLLM with Step-Audio-Chat, be aware of these limitations:

1. **Audio Input Not Supported**: Since vLLM only loads the language model component, it cannot process audio input directly. You can only use text input.

2. **Custom vLLM Branch Required**: The official vLLM doesn't support the Step 1 model, so you must use the custom branch provided.

3. **Custom Flash Attention Required**: The model uses a custom attention mechanism that requires the provided flash attention library.

4. **Resource Intensive**: Even with tensor parallelism, the model requires significant GPU resources.

Sources: [README.md:195-200]()

## 7. Troubleshooting

### Common Issues

1. **CUDA Out of Memory Errors**:
   - Ensure you have enough GPUs with sufficient memory
   - Reduce batch size or sequence length if possible

2. **Library Not Found Errors**:
   - Verify that the OPTIMUS_LIB_PATH is correctly set to the Step-Audio-Chat/lib directory
   - Check that the custom libraries are accessible to the Python runtime

3. **Model Loading Failures**:
   - Ensure the model was correctly downloaded with git-lfs
   - Verify that the --trust-remote-code flag is set

4. **API Connection Issues**:
   - Check that the server is running and accessible on the expected port
   - Verify network connectivity between client and server

Sources: [README.md:202-203]()

---

# Page: Controlling Speech Output

# Controlling Speech Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/emotional_control1.wav](examples/emotional_control1.wav)
- [examples/emotional_control2.wav](examples/emotional_control2.wav)
- [tts.py](tts.py)

</details>



This document describes how to control various aspects of speech output in the Step-Audio system. The system offers fine-grained control over speech characteristics including emotional tone, speaking speed, language or dialect, and vocal style. These controls can be used with both the standard text-to-speech functionality and voice cloning features.

## 1. Speech Control Overview

Step-Audio provides a comprehensive system for controlling speech output characteristics through text instructions. The control system uses a bracketed tag format to specify parameters that modify how text is vocalized.

### Speech Control Parameters

```mermaid
graph TD
    SC["Speech Control Parameters"] --> E["Emotional Controls"]
    SC --> S["Speed Controls"]
    SC --> L["Language/Dialect Controls"]
    SC --> ST["Style Controls"]
    
    E --> E1["高兴1 (Happy 1)"]
    E --> E2["高兴2 (Happy 2)"]
    E --> E3["生气1 (Angry 1)"]
    E --> E4["生气2 (Angry 2)"]
    E --> E5["悲伤1 (Sad 1)"]
    E --> E6["撒娇1 (Coquettish 1)"]
    
    S --> S1["慢速1 (Slow 1)"]
    S --> S2["慢速2 (Slow 2)"]
    S --> S3["快速1 (Fast 1)"]
    S --> S4["快速2 (Fast 2)"]
    
    L --> L1["中文 (Chinese)"]
    L --> L2["英文 (English)"]
    L --> L3["韩语 (Korean)"]
    L --> L4["日语 (Japanese)"]
    L --> L5["四川话 (Sichuan)"]
    L --> L6["粤语/广东话 (Cantonese)"]
    
    ST --> ST1["RAP"]
    ST --> ST2["哼唱 (Humming)"]
```

Sources: [tts.py:59-61](), [README.md:42-52]()

## 2. Control Instruction Syntax

To control speech output characteristics, you need to include special instruction tags at the beginning of your text in parentheses. The instruction tag system follows a simple syntax pattern:

```
(instruction_tag)Your text content
```

For example:
- `(高兴1)今天天气真好！` - Says "Today's weather is great!" with a happy tone
- `(慢速2)请仔细听我说` - Says "Please listen to me carefully" at a very slow speed
- `(RAP)这是一段说唱歌词` - Performs the text as a rap
- `(英文)This is English text` - Ensures the text is spoken in English

### Instruction Detection System

The StepAudioTTS class detects instruction tags using regular expressions, looking for text within parentheses at the beginning of the input:

```mermaid
flowchart LR
    Input["Input Text"] --> RegexMatch["Regular Expression\nMatching"]
    RegexMatch --> Extract["Extract Instruction\nfrom Parentheses"]
    Extract --> Route["Route to Appropriate\nModel & Processing"]
```

Sources: [tts.py:145-151]()

## 3. Available Control Parameters

### 3.1 Emotional Control

Emotional parameters modify the affective tone of the speech:

| Tag | Description | Effect |
|-----|-------------|--------|
| 高兴1 | Happy level 1 | Moderate happy tone |
| 高兴2 | Happy level 2 | More pronounced happy tone |
| 生气1 | Angry level 1 | Moderate angry tone |
| 生气2 | Angry level 2 | More pronounced angry tone |
| 悲伤1 | Sad level 1 | Sad, melancholic tone |
| 撒娇1 | Coquettish level 1 | Coquettish, baby-talk like tone |

### 3.2 Speed Control

Speed parameters adjust how quickly or slowly the speech is delivered:

| Tag | Description | Effect |
|-----|-------------|--------|
| 慢速1 | Slow level 1 | Moderately slow speech |
| 慢速2 | Slow level 2 | Very slow, deliberate speech |
| 快速1 | Fast level 1 | Moderately fast speech |
| 快速2 | Fast level 2 | Very fast speech |

### 3.3 Language and Dialect Control

These parameters ensure appropriate pronunciation for different languages and dialects:

| Tag | Description |
|-----|-------------|
| 中文 | Standard Mandarin Chinese |
| 英文 | English |
| 韩语 | Korean |
| 日语 | Japanese |
| 四川话 | Sichuan dialect |
| 粤语/广东话 | Cantonese |

### 3.4 Style Controls

Style controls change the speech to special vocal styles:

| Tag | Description | Processing |
|-----|-------------|------------|
| RAP | Rap style delivery | Uses specialized music model |
| 哼唱 | Humming/singing style | Uses specialized music model |

Sources: [tts.py:57-62](), [README.md:664-686]()

## 4. Implementation and Processing Flow

The speech control system follows a specific processing flow when handling text with control instructions:

```mermaid
flowchart TD
    Input["Input Text with\nControl Instructions"] --> DetectFn["detect_instruction_name()"]
    
    DetectFn --> SelectSpeaker["Speaker Selection\n(built-in or cloned voice)"]
    
    SelectSpeaker --> IsSpecial{"Is it RAP or\nHumming style?"}
    
    IsSpecial -->|"Yes"| MusicModel["music_cosy_model\n(CosyVoice-300M-25Hz-Music)"]
    IsSpecial -->|"No"| StandardModel["common_cosy_model\n(CosyVoice-300M-25Hz)"]
    
    MusicModel & StandardModel --> TokenizeFn["tokenize() with\nappropriate system prompt"]
    
    TokenizeFn --> GenerateFn["LLM Generation with\nRepetitionAwareLogitsProcessor"]
    
    GenerateFn --> ConvertFn["Convert tokens\nto audio waveform"]
    
    ConvertFn --> Output["Audio Output (22050Hz)"]
```

Sources: [tts.py:64-120]()

### 4.1 System Prompts

The system uses specific prompts to guide the language model in generating appropriate speech tokens. Different prompts are used depending on the context:

- `sys_prompt_for_rap`: Used specifically for rap style output
- `sys_prompt_for_vocal`: Used for humming/singing style output
- `sys_prompt_wo_spk`: General prompt without specific speaker reference
- `sys_prompt_with_spk`: Prompt that includes speaker reference

These prompts contain detailed instructions for the model about how to interpret and vocalize the control tags.

Sources: [tts.py:57-62]()

### 4.2 Model Selection Logic

The system automatically selects the appropriate voice model based on the detected instruction:

```python
if instruction_name in ("RAP", "哼唱"):
    cosy_model = self.music_cosy_model  # CosyVoice-300M-25Hz-Music
else:
    cosy_model = self.common_cosy_model  # CosyVoice-300M-25Hz
```

This ensures that specialized vocal styles like rap and humming are processed by a model specifically tuned for musical output.

Sources: [tts.py:81-90]()

## 5. Voice Cloning with Speech Controls

One of Step-Audio's powerful features is the ability to combine voice cloning with speech control parameters. This allows generating speech in a cloned voice while still controlling emotional tone, speed, language, and style.

### 5.1 Voice Cloning Process

```mermaid
flowchart TD
    InputWAV["Input WAV File\nfor Voice Cloning"] --> PreprocessFn["preprocess_prompt_wav()"]
    
    PreprocessFn --> ResampleOps["Resample to 16kHz and 22kHz"]
    
    ResampleOps --> ExtractFeats["Extract Speech Features\n(22kHz audio)"]
    ResampleOps --> ExtractEmbed["Extract Speaker Embedding\n(16kHz audio)"]
    ResampleOps --> TokenizeAudio["Convert to Audio Tokens"]
    
    ExtractFeats & ExtractEmbed & TokenizeAudio --> CloneDict["Create clone_speakers_info\ndictionary"]
    
    CloneDict --> UseClone["Apply Speech Controls\nto Cloned Voice"]
    
    UseClone --> Output["Final Audio Output"]
```

To use voice cloning with speech controls, you need to:

1. Provide a WAV file containing the voice to clone
2. Create a clone dictionary with speaker information
3. Specify control instructions in your text input

Sources: [tts.py:201-230](), [tts.py:65-77]()

### 5.2 Clone Dictionary Format

The clone dictionary should be formatted as follows:

```python
{
    "speaker": "unique_speaker_id",
    "prompt_text": "content of prompt wav",
    "wav_path": "path_to_prompt_wav_file"
}
```

Sources: [README.md:176-183]()

## 6. Examples

Here are some examples demonstrating how to use speech controls in different scenarios:

### 6.1 Speed Control

```
# Normal speech
请说一个绕口令

# Fast speech
(快速2)请说一个绕口令

# Slow speech
(慢速1)请说一个绕口令
```

### 6.2 Emotional Control

```
# Standard speech
你好，请问有什么可以帮助你的？

# Happy tone
(高兴2)你好，请问有什么可以帮助你的？

# Sad tone
(悲伤1)很遗憾不能满足你的要求
```

### 6.3 Style Control

```
# Rap style
(RAP)这是一段说唱歌词，节奏感很强

# Humming style
(哼唱)这首歌的旋律很美
```

### 6.4 Combined Controls

You can also combine multiple controls by using multiple control instructions:

```
# Fast, happy rap in English
(快速1)(高兴2)(RAP)(英文)This is a happy and fast rap in English
```

Sources: [README.md:664-686]()

## 7. Technical Details

The speech control system is implemented in the `StepAudioTTS` class, which manages:

1. Detection of instruction tags using regular expressions
2. Selection of appropriate system prompts
3. Selection of the correct CosyVoice model (standard or music)
4. Tokenization of text with control instructions
5. Generation of speech tokens via LLM
6. Conversion of tokens to audio waveform

The key methods involved in this process are:

- `detect_instruction_name()`: Extracts instruction tags from input text
- `tokenize()`: Formats text with appropriate system prompts
- `__call__()`: Main method that orchestrates the entire process

Sources: [tts.py:34-120](), [tts.py:145-151](), [tts.py:153-199]()

## 8. Related Pages

- For information about voice cloning without speech controls, see [Voice Cloning System](#3.3)
- For details about the TTS inference script, see [TTS Inference](#5.2)
- For information about the web interface for TTS, see [Web Interface](#5.3)

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/emotional_control1.wav](examples/emotional_control1.wav)
- [examples/emotional_control2.wav](examples/emotional_control2.wav)
- [examples/prompt_wav_yuqian.wav](examples/prompt_wav_yuqian.wav)
- [examples/prompt_wav_zhaobenshan.wav](examples/prompt_wav_zhaobenshan.wav)

</details>



This page showcases example applications and use cases for Step-Audio, demonstrating how to leverage its multilingual conversation capabilities, emotional tone control, voice cloning, and other speech generation features in practical scenarios. For detailed instructions on how to use these applications, see [Usage](#5).

## Voice Cloning Applications

Step-Audio can clone voices based on short audio samples, generating new speech that preserves the identity and characteristics of the original speaker.

### Voice Cloning Workflow

```mermaid
flowchart TD
    PromptWav["Prompt WAV File"] -->|"Input"| FeatureExtractor["Feature Extractor"]
    SpeakerInfo["Speaker Info Dictionary"] -->|"Provides metadata"| CloneProcess
    TargetText["Target Text Input"] -->|"Content to synthesize"| CloneProcess
    
    subgraph "Voice Cloning Process"
        FeatureExtractor -->|"Extract speaker embeddings"| CloneProcess["Voice Cloning Process"]
        CloneProcess -->|"Uses"| StepAudioTTS["Step-Audio-TTS-3B"]
    end
    
    StepAudioTTS -->|"Generates"| ClonedVoice["Cloned Voice Output (WAV)"]
```

Sources: README.md

### Voice Cloning Examples

Step-Audio includes several voice cloning examples:

| Speaker | Description | Prompt Audio | Cloned Audio |
|---------|-------------|-------------|--------------|
| 于谦 (Yu Qian) | Chinese comedian | [prompt_wav_yuqian.wav](examples/prompt_wav_yuqian.wav) | [clone_wav_yuqian.wav](examples/clone_wav_yuqian.wav) |
| 李雪琴 (Li Xueqin) | Chinese talk show host | [prompt_wav_lixueqin.wav](examples/prompt_wav_lixueqin.wav) | [clone_wav_lixueqin.wav](examples/clone_wav_lixueqin.wav) |

To run voice cloning examples or create your own:

```bash
python tts_inference.py --model-path where_you_download_dir --output-path where_you_save_audio_dir --synthesis-type clone
```

The command requires a speaker information dictionary:

```json
{
    "speaker": "speaker id",
    "prompt_text": "content of prompt wav",
    "wav_path": "prompt wav path"
}
```

Sources: README.md

## Speech Control Applications

Step-Audio provides extensive capabilities for customizing speech output, including controlling speech speed, emotional tone, and vocal style.

### Speech Customization Flow

```mermaid
flowchart TD
    Input["Text Input"] -->|"With control parameters"| TextFormat["Format Text with Modifiers"]
    TextFormat -->|"Formatted text"| TTSSystem["Step-Audio-TTS-3B"]
    
    subgraph "Speech Modifiers"
        SpeedControl["Speed Control\n(Fast/Slow)"] -->|"Applied to"| TextFormat
        EmotionControl["Emotion Control\n(Joy/Sadness/Anger)"] -->|"Applied to"| TextFormat
        ToneControl["Tone Control\n(Cute/Professional)"] -->|"Applied to"| TextFormat
    end
    
    TTSSystem -->|"Generates"| AudioOutput["Customized Audio Output"]
```

Sources: README.md

### Speed Control Examples

Step-Audio can dynamically adjust speech speed:

1. **Fast Speech**: Making a tongue twister faster
   - Prompt: "Human: 说一个绕口令 Assistant: 吃葡萄不吐葡萄皮，不吃葡萄倒吐葡萄皮 Human: 哎，你能把这个绕口令说的再快一点吗？"
   - Output: [speed_control1.wav](examples/speed_control1.wav)

2. **Slow Speech**: Making a tongue twister slower
   - Prompt: "Human: 说一个绕口令 Assistant: 吃葡萄不吐葡萄皮，不吃葡萄倒吐葡萄皮 Human: 哎，你能把这个绕口令说的再快一点吗？ Assistant: 吃葡萄不吐葡萄皮，不吃葡萄倒吐葡萄皮 Human: 呃，你再用非常非常慢的速度说一遍的。"
   - Output: [speed_control2.wav](examples/speed_control2.wav)

### Emotional Control Examples

Step-Audio can express different emotions in synthesized speech:

1. **Cute/Flirty Tone**: 
   - Prompt: "Human: 你这语气又不撒娇又不卖萌的，要不你撒个娇卖个萌吧。"
   - Output: [tone_control.wav](examples/tone_control.wav)

2. **Empathetic Tone**: 
   - Prompt: "Human: 怎么办？我感觉我的人生很失败。"
   - Output: [emotional_control1.wav](examples/emotional_control1.wav)

3. **Enthusiastic Tone**: 
   - Prompt: "Human: 小跃。你真的是。特别厉害。"
   - Output: [emotional_control2.wav](examples/emotional_control2.wav)

Sources: README.md

## Multilingual Applications

Step-Audio supports multiple languages, enabling cross-lingual conversation and translation scenarios.

### Multilingual Processing Flow

```mermaid
flowchart TD
    TextInput["Text Input\n(Multiple Languages)"] -->|"Input"| StepAudioChat["Step-Audio-Chat"]
    AudioInput["Audio Input\n(Multiple Languages)"] -->|"Input"| AudioTokenizer["Step-Audio-Tokenizer"]
    
    AudioTokenizer -->|"Tokenized audio"| StepAudioChat
    
    StepAudioChat -->|"Generates"| ResponseText["Generated Text Response"]
    ResponseText -->|"Input"| TTS["Step-Audio-TTS-3B"]
    TTS -->|"Generates"| AudioOutput["Multilingual Audio Output"]
```

Sources: README.md

### Multilingual Examples

1. **English Language Processing**:
   - Prompt: "Human: What did the speaker mean when they said, it's raining cats and dogs?"
   - Response: "Assistant: When they say 'It's raining cats and dogs,' it just means it's raining really hard. The speaker isn't literally saying cats and dogs are falling from the sky! It's just a fun way to describe heavy rain."
   - Output: [multilingual2.wav](examples/multilingual2.wav)

2. **Japanese Language Processing**:
   - Prompt: "Human: こんにちは。（你好）"
   - Response: "Assistant：こんにちは！何か手伝いましょうか？（您好！我可以帮你做点什么吗？）"
   - Output: [multilingual1.wav](examples/multilingual1.wav)

Sources: README.md

## Music and Singing Applications

Step-Audio can generate musical content, including rap and singing in multiple languages.

### Music Generation Flow

```mermaid
flowchart TD
    TextInput["Text Input\n(Singing/Rap Request)"] -->|"Request"| TextFormat["Format with Music Modifiers"]
    TextFormat -->|"Processed request"| ModeSelection["Mode Selection"]
    
    ModeSelection -->|"Is music/rap"| MusicModel["Music-specific CosyVoice Model"]
    ModeSelection -->|"Is regular speech"| RegularTTS["Regular TTS Processing"]
    
    MusicModel -->|"Generates"| MusicOutput["Musical Audio Output"]
    RegularTTS -->|"Generates"| SpeechOutput["Speech Audio Output"]
```

Sources: README.md

### Rap and Singing Examples

1. **Rap Generation**:
   - Prompt: "Human: 唱一段rap"
   - Output: [rap.wav](examples/rap.wav)

2. **Chinese Song**:
   - Prompt: "Human: 唱一段中文的歌曲（Sing Chinese Song）"
   - Output: [singing.wav](examples/singing.wav)

3. **Japanese Song**:
   - Prompt: "Human: 唱一段日语的歌曲（Sing Japanese Song）"
   - Output: [multilingual_singing.wav](examples/multilingual_singing.wav)

Sources: README.md

## Deployment Options for Examples

Step-Audio provides multiple deployment approaches for its example applications, allowing flexibility based on use case and resource availability.

### Deployment Architecture

```mermaid
flowchart TD
    subgraph "User Interfaces"
        WebUI["Web Interface"] 
        CLI["Command Line Interface"]
        MobileApp["YueWen Mobile App (跃问)"]
    end
    
    subgraph "Deployment Scripts"
        WebUI -->|"Uses"| AppPy["app.py\n(Chat Demo)"]
        WebUI -->|"Uses"| TTSAppPy["tts_app.py\n(TTS Demo)"]
        CLI -->|"Uses"| OfflineInf["offline_inference.py\n(End-to-end Inference)"]
        CLI -->|"Uses"| TTSInf["tts_inference.py\n(TTS & Voice Cloning)"]
        CLI -->|"Uses"| VLLMServer["vLLM Server\n(Tensor Parallel Inference)"]
        MobileApp -->|"Connects to"| CloudAPI["Cloud API"]
    end
    
    subgraph "Core Components"
        AppPy -->|"Uses"| StepAudio["StepAudio Class"]
        TTSAppPy -->|"Uses"| StepAudioTTS["StepAudioTTS Class"]
        OfflineInf -->|"Uses"| StepAudio
        TTSInf -->|"Uses"| StepAudioTTS
        VLLMServer -->|"Serves"| StepAudioChat["Step-Audio-Chat LLM"]
        CloudAPI -->|"Uses"| AllModels["All Step-Audio Models"]
        
        StepAudio -->|"Uses"| AudioTokenizer["Step-Audio-Tokenizer"]
        StepAudio -->|"Uses"| StepAudioChat
        StepAudio -->|"Uses"| StepAudioTTS
    end
```

Sources: README.md

### Resource Requirements for Examples

Different example applications have different hardware requirements:

| Example Type | Primary Script | GPU Memory Required | Description |
|--------------|---------------|---------------------|-------------|
| Full End-to-End | offline_inference.py | 265GB | Complete Step-Audio system with 130B parameter LLM |
| TTS Only | tts_inference.py | 8GB | Only uses Step-Audio-TTS-3B model |
| Web Interface | app.py / tts_app.py | Variable | Depends on components enabled |
| vLLM Server | vLLM | Distributed | Supports multi-GPU inference via tensor parallelism |

Sources: README.md

### Running the Examples

#### Web Interface
To run the web-based demo interfaces:

```bash
# For the Step-Audio-Chat demo
python app.py --model-path where_you_download_dir

# For the Step-Audio-TTS-3B demo
python tts_app.py --model-path where_you_download_dir
```

#### Command Line Interface
To run the examples through command line:

```bash
# For end-to-end audio/text input and output
python offline_inference.py --model-path where_you_download_dir

# For text-to-speech with default or cloned voice
python tts_inference.py --model-path where_you_download_dir --output-path where_you_save_audio_dir --synthesis-type use_tts_or_clone
```

#### Using vLLM for Efficient Inference
For more efficient inference with tensor parallelism:

```bash
# Set the custom flash attention library
export OPTIMUS_LIB_PATH=where_you_download_dir/Step-Audio-Chat/lib

# Run vLLM server
vllm serve where_you_download_dir/Step-Audio-Chat --dtype auto -tp $tp --served-model-name step-audio-chat --trust-remote-code

# Call the vLLM server
python call_vllm_chat.py
```

Sources: README.md

## Real-world Applications

### YueWen Mobile App

The Step-Audio technology powers the YueWen (跃问) mobile app, which provides access to all the capabilities demonstrated in the examples above. This represents a production-ready application of the Step-Audio framework.

### Benchmark Applications

Step-Audio has been evaluated on various benchmark tasks showing its capabilities:

1. **ASR (Automatic Speech Recognition)**: Benchmark results on datasets like Aishell-1, Aishell-2, Librispeech, etc.

2. **TTS (Text-to-Speech)**: Evaluation on content consistency and acoustic quality metrics

3. **AQTA Chat**: Evaluation on StepEval-Audio-360, a multi-turn Chinese benchmark for assessing response quality

4. **Public Test Sets**: Evaluation on general knowledge and reasoning benchmarks

These benchmarks demonstrate Step-Audio's practical applications across various speech understanding and generation tasks.

Sources: README.md

## Conclusion

The example applications showcase Step-Audio's diverse capabilities in voice interaction, from voice cloning and speech customization to multilingual support and music generation. These examples can be deployed through web interfaces, command line tools, or integrated into mobile applications, depending on specific use cases and available resources.

For more information on setting up and using Step-Audio, see [Usage](#5).

Sources: README.md

---

# Page: Additional Resources

# Additional Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JP.md](README_JP.md)

</details>



This page provides links to external resources, model repositories, documentation, and tools related to the Step-Audio system. For information about using the models, see [Usage](#5), and for information about system architecture, see [System Architecture](#2).

## Model Repositories

Step-Audio's components are available through both HuggingFace and ModelScope repositories. These repositories contain the model weights, configuration files, and documentation needed to use each component.

### HuggingFace Repositories

| Model | Purpose | Link |
|-------|---------|------|
| Step-Audio-Chat | 130B parameter language model for audio conversation | https://huggingface.co/stepfun-ai/Step-Audio-Chat |
| Step-Audio-TTS-3B | 3B parameter TTS model for efficient speech synthesis | https://huggingface.co/stepfun-ai/Step-Audio-TTS-3B |
| Step-Audio-Tokenizer | Dual-codebook tokenizer for audio processing | https://huggingface.co/stepfun-ai/Step-Audio-Tokenizer |
| StepEval-Audio-360 | Multi-turn audio benchmark dataset | https://huggingface.co/datasets/stepfun-ai/StepEval-Audio-360 |

### ModelScope Repositories

| Model | Purpose | Link |
|-------|---------|------|
| Step-Audio-Chat | 130B parameter language model for audio conversation | https://modelscope.cn/models/stepfun-ai/Step-Audio-Chat |
| Step-Audio-TTS-3B | 3B parameter TTS model for efficient speech synthesis | https://modelscope.cn/models/stepfun-ai/Step-Audio-TTS-3B |
| Step-Audio-Tokenizer | Dual-codebook tokenizer for audio processing | https://modelscope.cn/models/stepfun-ai/Step-Audio-Tokenizer |

### Model Repository Architecture

This diagram illustrates the relationship between the three main Step-Audio components and their repositories:

```mermaid
flowchart TD
    subgraph "Model Components"
        SATokenizer["Step-Audio-Tokenizer"]
        SAChat["Step-Audio-Chat\n(130B parameters)"]
        SATTS["Step-Audio-TTS-3B\n(3B parameters)"]
    end

    subgraph "HuggingFace"
        HFTokenizer["stepfun-ai/Step-Audio-Tokenizer"]
        HFChat["stepfun-ai/Step-Audio-Chat"]
        HFTTS["stepfun-ai/Step-Audio-TTS-3B"]
        HFEval["stepfun-ai/StepEval-Audio-360"]
    end

    subgraph "ModelScope"
        MSTokenizer["stepfun-ai/Step-Audio-Tokenizer"]
        MSChat["stepfun-ai/Step-Audio-Chat"]
        MSTTS["stepfun-ai/Step-Audio-TTS-3B"]
    end

    SATokenizer --> HFTokenizer
    SATokenizer --> MSTokenizer
    
    SAChat --> HFChat
    SAChat --> MSChat
    
    SATTS --> HFTTS
    SATTS --> MSTTS
    
    SAChat -.- HFEval
```

Sources: [README.md:79-92](), [README_CN.md:89-101]()

## Research and Documentation

### Technical Report

The Step-Audio technical report is available on arXiv and provides comprehensive information about the system architecture, training methodology, and evaluation results.

- Technical Report: [Step-Audio: Unified Understanding and Generation in Intelligent Speech Interaction](https://arxiv.org/abs/2502.11946)

### Citation Information

If you use Step-Audio in your research, please cite the following paper:

```
@misc{huang2025stepaudiounifiedunderstandinggeneration,
      title={Step-Audio: Unified Understanding and Generation in Intelligent Speech Interaction},
      author={Ailin Huang and Boyong Wu and Bruce Wang and Chao Yan and Chen Hu and Chengli Feng and Fei Tian and Feiyu Shen and Jingbei Li and Mingrui Chen and Peng Liu and Ruihang Miao and Wang You and Xi Chen and Xuerui Yang and Yechang Huang and Yuxiang Zhang and Zheng Gong and Zixin Zhang and Brian Li and Changyi Wan and Hanpeng Hu and Ranchen Ming and Song Yuan and Xuelin Zhang and Yu Zhou and Bingxin Li and Buyun Ma and Kang An and Wei Ji and Wen Li and Xuan Wen and Yuankai Ma and Yuanwei Liang and Yun Mou and Bahtiyar Ahmidi and Bin Wang and Bo Li and Changxin Miao and Chen Xu and Chengting Feng and Chenrun Wang and Dapeng Shi and Deshan Sun and Dingyuan Hu and Dula Sai and Enle Liu and Guanzhe Huang and Gulin Yan and Heng Wang and Haonan Jia and Haoyang Zhang and Jiahao Gong and Jianchang Wu and Jiahong Liu and Jianjian Sun and Jiangjie Zhen and Jie Feng and Jie Wu and Jiaoren Wu and Jie Yang and Jinguo Wang and Jingyang Zhang and Junzhe Lin and Kaixiang Li and Lei Xia and Li Zhou and Longlong Gu and Mei Chen and Menglin Wu and Ming Li and Mingxiao Li and Mingyao Liang and Na Wang and Nie Hao and Qiling Wu and Qinyuan Tan and Shaoliang Pang and Shiliang Yang and Shuli Gao and Siqi Liu and Sitong Liu and Tiancheng Cao and Tianyu Wang and Wenjin Deng and Wenqing He and Wen Sun and Xin Han and Xiaomin Deng and Xiaojia Liu and Xu Zhao and Yanan Wei and Yanbo Yu and Yang Cao and Yangguang Li and Yangzhen Ma and Yanming Xu and Yaqiang Shi and Yilei Wang and Yinmin Zhong and Yu Luo and Yuanwei Lu and Yuhe Yin and Yuting Yan and Yuxiang Yang and Zhe Xie and Zheng Ge and Zheng Sun and Zhewei Huang and Zhichao Chang and Zidong Yang and Zili Zhang and Binxing Jiao and Daxin Jiang and Heung-Yeung Shum and Jiansheng Chen and Jing Li and Shuchang Zhou and Xiangyu Zhang and Xinhao Zhang and Yibo Zhu},
      year={2025},
      eprint={2502.11946},
      archivePrefix={arXiv},
      primaryClass={cs.CL},
      url={https://arxiv.org/abs/2502.11946},
}
```

Sources: [README.md:702-719](), [README_CN.md:710-719]()

### Benchmark Dataset

StepEval-Audio-360 is a comprehensive benchmark for evaluating multi-turn audio interactions. It consists of 137 multi-turn Chinese prompts sourced from real users and evaluates generated responses across multiple dimensions:

- Voice Instruction Following
- Voice Understanding
- Logical Reasoning
- Role-playing
- Creativity
- Singing
- Language Ability
- Speech Emotion Control
- Gaming

```mermaid
flowchart LR
    subgraph "StepEval-Audio-360"
        VIF["Voice Instruction\nFollowing"]
        VU["Voice\nUnderstanding"]
        LR["Logical\nReasoning"]
        RP["Role-playing"]
        CR["Creativity"]
        SG["Singing"]
        LA["Language\nAbility"]
        SEC["Speech Emotion\nControl"]
        GM["Gaming"]
    end
    
    subgraph "Evaluation Methods"
        GPT["GPT-4o\nJudgment"]
        Human["Human\nEvaluation"]
    end
    
    StepEval[("StepEval-Audio-360\nDataset")] --> VIF & VU & LR & RP & CR & SG & LA & SEC & GM
    VIF & VU & LR & RP & CR & SG & LA & SEC & GM --> GPT
    VIF & VU & LR & RP & CR & SG & LA & SEC & GM --> Human
    
    GPT --> Metrics["Factuality\nRelevance\nChat Score"]
    Human --> RadarChart["Multi-dimensional\nRadar Chart"]
```

Sources: [README.md:479-534](), [README_CN.md:489-534]()

## Community Resources

### Social Media

- X.com (Twitter): [@StepFun_ai](https://x.com/StepFun_ai)

### Mobile Application

The Step-Audio technology is integrated into the YueWen (跃问) mobile app, which provides access to the online version of Step-Audio with interactive examples.

- YueWen Mobile App: [https://yuewen.cn](https://yuewen.cn)

Sources: [README.md:649-652](), [README_CN.md:658-661]()

## Related Projects and Dependencies

Step-Audio builds upon and incorporates code from several open-source projects:

| Project | Purpose | Link |
|---------|---------|------|
| CosyVoice | Voice synthesis foundation | https://github.com/FunAudioLLM/CosyVoice |
| Transformers | Model architecture foundation | https://github.com/huggingface/transformers |
| FunASR | Automatic speech recognition | https://github.com/modelscope/FunASR |

### Related Projects Architecture

```mermaid
flowchart TD
    subgraph "Step-Audio Components"
        SATokenizer["Step-Audio-Tokenizer"]
        SAChat["Step-Audio-Chat"]
        SATTS["Step-Audio-TTS-3B"]
    end

    subgraph "External Dependencies"
        CV["CosyVoice\n(Voice synthesis)"]
        HFT["Transformers\n(Model architecture)"]
        FASR["FunASR\n(Speech recognition)"]
    end

    CV --> SATTS
    HFT --> SATokenizer
    HFT --> SAChat
    HFT --> SATTS
    FASR --> SATokenizer
    
    subgraph "Inference Scripts"
        OI["offline_inference.py"]
        TI["tts_inference.py"]
        APP["app.py"]
        TAPP["tts_app.py"]
    end
    
    SATokenizer --> OI
    SAChat --> OI
    SATTS --> TI
    
    SATokenizer --> APP
    SAChat --> APP
    SATTS --> TAPP
```

Sources: [README.md:688-693](), [README_CN.md:696-701]()

## Custom Tools and Extensions

### vLLM Integration

For efficient inference with the 130B parameter Step-Audio-Chat model, a customized version of vLLM is provided to support tensor parallelism. This allows the model to be split across multiple GPUs for faster inference.

The official vLLM does not currently support the Step-1 model architecture used by Step-Audio-Chat. A development branch is available for local installation:

- Development Branch: [https://github.com/stepfun-ai/vllm/tree/add-step1-model](https://github.com/stepfun-ai/vllm/tree/add-step1-model)

#### Custom Flash Attention Library

Step-Audio-Chat uses a variant of the ALIBI attention mechanism that is incompatible with the official flash attention library. A custom flash attention library is provided in the Step-Audio-Chat repository to address this compatibility issue.

To use the custom flash attention library:

```bash
export OPTIMUS_LIB_PATH=where_you_download_dir/Step-Audio-Chat/lib
```

#### Tensor Parallelism with vLLM

```mermaid
flowchart TD
    subgraph "User Interfaces"
        CLI["Command Line\nInterface"]
        WebUI["Web\nInterface"]
    end
    
    subgraph "vLLM Server"
        VLLMServer["vllm serve"]
        PythonClient["call_vllm_chat.py"]
    end
    
    subgraph "GPU Resources"
        GPU1["GPU 1"]
        GPU2["GPU 2"]
        GPU3["GPU 3"]
        GPU4["GPU 4"]
    end
    
    CLI --> PythonClient
    WebUI --> PythonClient
    PythonClient --> VLLMServer
    
    VLLMServer --> TensorParallel["Tensor Parallelism"]
    TensorParallel --> GPU1 & GPU2 & GPU3 & GPU4
    
    SAChat["Step-Audio-Chat\n(130B parameters)"] --> VLLMServer
    CustomLib["Custom Flash Attention\nLibrary"] --> VLLMServer
```

Sources: [README.md:197-222](), [README_CN.md:207-221]()

## License Information

The Step-Audio system has specific licensing requirements for different components:

- **Model Weights**: The use of weights for Step-Audio related models requires following the licenses in the respective repositories:
  - [Step-Audio-Chat](https://huggingface.co/stepfun-ai/Step-Audio-Chat/tree/main)
  - [Step-Audio-Tokenizer](https://huggingface.co/stepfun-ai/Step-Audio-Tokenizer/tree/main)
  - [Step-Audio-TTS-3B](https://huggingface.co/stepfun-ai/Step-Audio-TTS-3B/tree/main)

- **Code**: The code in the Step-Audio repository is licensed under the [Apache 2.0](LICENSE) License.

Sources: [README.md:695-699](), [README_CN.md:704-707]()