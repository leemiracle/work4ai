<!-- source: DeepWiki mcp.deepwiki.com · repo stepfun-ai/Step-Audio · page 1 Overview · fetched 2026-12-09 -->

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

