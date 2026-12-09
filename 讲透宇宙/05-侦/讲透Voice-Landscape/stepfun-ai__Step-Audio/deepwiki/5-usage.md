<!-- source: DeepWiki mcp.deepwiki.com · repo stepfun-ai/Step-Audio · page 5 Usage · fetched 2026-12-09 -->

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

