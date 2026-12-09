<!-- source: DeepWiki mcp.deepwiki.com · repo stepfun-ai/Step-Audio · page 2 System Architecture · fetched 2026-12-09 -->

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

