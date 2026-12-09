<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/GLM-4-Voice · page 1 GLM-4-Voice Overview · fetched 2026-12-09 -->

# GLM-4-Voice Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the GLM-4-Voice system, an end-to-end speech model developed by Zhipu AI that enables direct understanding and generation of Chinese and English speech for real-time voice conversations. GLM-4-Voice can follow user instructions to modify speech attributes including emotion, intonation, speech rate, and dialect.

This overview covers the system's three-component architecture, core capabilities, and high-level data flow. For detailed implementation guides, see [Quick Start Guide](#1.2). For in-depth technical documentation of individual components, see [Core Components](#2). For deployment and infrastructure details, see [Infrastructure & Deployment](#4).

**Sources:** [README.md:1-160](), [README_en.md:1-149]()

## System Architecture

GLM-4-Voice implements an end-to-end speech processing pipeline through three interconnected components that handle the complete speech-to-speech conversation flow:

### Three-Component Architecture

```mermaid
graph TB
    subgraph "GLM-4-Voice System"
        subgraph "Input Processing"
            AudioIn["Audio Input<br/>Continuous Speech"]
            TextIn["Text Input"]
        end
        
        subgraph "Component 1: Speech Tokenizer"
            WhisperEnc["Whisper Encoder"]
            VQ["Vector Quantization"]
            SpeechTokens["Speech Tokens<br/>12.5 tokens/second"]
            
            AudioIn --> WhisperEnc
            WhisperEnc --> VQ
            VQ --> SpeechTokens
        end
        
        subgraph "Component 2: Language Model"
            GLM4Voice9B["GLM-4-Voice-9B<br/>Chat Model"]
            TextTokens["Text Tokens"]
            ResponseText["Response Text Tokens"]
            ResponseSpeech["Response Speech Tokens"]
            
            SpeechTokens --> GLM4Voice9B
            TextIn --> TextTokens
            TextTokens --> GLM4Voice9B
            GLM4Voice9B --> ResponseText
            GLM4Voice9B --> ResponseSpeech
        end
        
        subgraph "Component 3: Speech Decoder"
            FlowModel["Flow Matching Model<br/>CosyVoice Architecture"]
            HiFiGAN["HiFi-GAN Vocoder"]
            AudioOut["Audio Output<br/>Continuous Speech"]
            
            ResponseSpeech --> FlowModel
            FlowModel --> HiFiGAN
            HiFiGAN --> AudioOut
        end
        
        subgraph "Output Generation"
            TextOut["Text Response"]
            ResponseText --> TextOut
        end
        
        subgraph "User Interfaces"
            WebDemo["web_demo.py<br/>Gradio Interface<br/>Port 8888"]
            ModelServer["model_server.py<br/>FastAPI Server<br/>Port 10000"]
            CLI["cosyvoice.cli<br/>Command Line"]
        end
        
        WebDemo --> GLM4Voice9B
        ModelServer --> GLM4Voice9B
        CLI --> GLM4Voice9B
    end
    
    subgraph "Model Repositories"
        HF["🤗 Hugging Face<br/>THUDM/glm-4-voice-*"]
        MS["🤖 ModelScope<br/>ZhipuAI/glm-4-voice-*"]
    end
    
    HF -.-> GLM4Voice9B
    MS -.-> GLM4Voice9B
```

**Sources:** [README.md:10-16](), [README_en.md:8-14]()

### Core Model Components

| Component | Model Name | Type | Function | Token Rate |
|-----------|------------|------|----------|------------|
| Tokenizer | `GLM-4-Voice-Tokenizer` | Speech Tokenizer | Speech → Discrete Tokens | 12.5 tokens/sec |
| Language Model | `GLM-4-Voice-9B` | Chat Model | Token Understanding & Generation | Variable |
| Decoder | `GLM-4-Voice-Decoder` | Speech Decoder | Tokens → Speech | Min 10 tokens to start |

**Sources:** [README.md:13-16](), [README.md:24-28]()

## Implementation Architecture

The system's implementation spans multiple Python modules that handle different aspects of the speech processing pipeline:

### Code Structure and Data Flow

```mermaid
graph TB
    subgraph "Entry Points"
        WebDemoScript["web_demo.py<br/>--tokenizer-path<br/>--model-path<br/>--flow-path"]
        ModelServerScript["model_server.py<br/>--host localhost<br/>--port 10000<br/>--dtype bfloat16"]
        CLIInterface["cosyvoice.cli<br/>Command Line Interface"]
    end
    
    subgraph "Model Loading and Management"
        TokenizerLoad["GLM-4-Voice-Tokenizer<br/>Auto-download from<br/>THUDM/glm-4-voice-tokenizer"]
        LLMLoad["GLM-4-Voice-9B<br/>Auto-download from<br/>THUDM/glm-4-voice-9b"]
        DecoderLoad["GLM-4-Voice-Decoder<br/>Manual git clone<br/>./glm-4-voice-decoder"]
    end
    
    subgraph "Processing Pipeline"
        AudioProcess["audio_process.py<br/>Real-time Audio Processing<br/>Streaming Support"]
        CosyVoiceFramework["cosyvoice/<br/>Training & Inference<br/>Flow Model Implementation"]
        FrontendProcess["Frontend Processing<br/>Text Normalization<br/>Feature Extraction"]
    end
    
    subgraph "Service Layer"
        GradioInterface["Gradio Web Interface<br/>127.0.0.1:8888"]
        FastAPIServer["FastAPI + Uvicorn<br/>localhost:10000<br/>/generate_stream endpoint"]
        StreamingEngine["Streaming Architecture<br/>Min 20 tokens for synthesis"]
    end
    
    WebDemoScript --> TokenizerLoad
    WebDemoScript --> LLMLoad
    WebDemoScript --> DecoderLoad
    WebDemoScript --> GradioInterface
    
    ModelServerScript --> LLMLoad
    ModelServerScript --> FastAPIServer
    
    GradioInterface --> FastAPIServer
    GradioInterface --> AudioProcess
    
    FastAPIServer --> StreamingEngine
    AudioProcess --> CosyVoiceFramework
    DecoderLoad --> CosyVoiceFramework
    
    TokenizerLoad --> FrontendProcess
    FrontendProcess --> StreamingEngine
```

**Sources:** [README.md:56-76](), [README_en.md:49-71]()

## Key Technical Capabilities

### Speech Understanding and Generation

GLM-4-Voice processes speech through a sophisticated tokenization scheme that represents continuous audio as discrete tokens, enabling the language model to work directly with speech data:

- **Speech Tokenization Rate**: 12.5 discrete tokens per second of audio
- **Minimum Generation Threshold**: 10 speech tokens to begin synthesis
- **Streaming Synthesis**: Minimum 20 tokens required for audio synthesis
- **Supported Languages**: Chinese and English speech processing

### Voice Attribute Control

The system supports dynamic modification of speech characteristics based on user instructions:

- **Emotion Control**: Gentle, excited, mournful voice modulation
- **Speech Rate**: Variable speed control with real-time adjustment
- **Dialect Generation**: Support for regional Chinese dialects (Northeastern, Chongqing, Beijing)
- **Tone Modulation**: Intonation and prosody control

**Sources:** [README.md:8](), [README.md:14-15](), [README.md:87-121]()

## Deployment Configuration

### Model Download and Setup

| Model | Repository | Download Method | Local Path |
|-------|------------|-----------------|------------|
| `GLM-4-Voice-Tokenizer` | `THUDM/glm-4-voice-tokenizer` | Auto-download | `--tokenizer-path` |
| `GLM-4-Voice-9B` | `THUDM/glm-4-voice-9b` | Auto-download | `--model-path` |
| `GLM-4-Voice-Decoder` | `THUDM/glm-4-voice-decoder` | Manual `git clone` | `./glm-4-voice-decoder` |

### Service Endpoints

```mermaid
graph LR
    subgraph "Service Architecture"
        User["User"]
        WebUI["Web Interface<br/>127.0.0.1:8888<br/>Gradio UI"]
        APIServer["API Server<br/>localhost:10000<br/>FastAPI + Uvicorn"]
        LLMService["GLM-4-Voice-9B<br/>Chat Model Service"]
    end
    
    User --> WebUI
    User --> APIServer
    WebUI --> |"/generate_stream"| APIServer
    APIServer --> LLMService
```

**Sources:** [README.md:46-80](), [README_en.md:40-71]()

## Training and Inference Architecture

GLM-4-Voice employs a decoupled training strategy that separates speech understanding from speech generation:

### Pre-training Strategy

The system uses two distinct pre-training objectives:
1. **Speech-to-Text Response**: Audio understanding and text generation
2. **Text-to-Speech Synthesis**: Text-guided speech generation using user voice characteristics

The training process involves millions of hours of audio data and hundreds of billions of tokens of interleaved audio-text data, building upon the GLM-4-9B foundation model.

### Streaming Architecture

GLM-4-Voice implements a streaming thinking architecture that alternately outputs text and speech modalities, using text as a reference to ensure high-quality responses while maintaining end-to-end modeling capabilities and low latency.

**Sources:** [README.md:18-21]()

---

