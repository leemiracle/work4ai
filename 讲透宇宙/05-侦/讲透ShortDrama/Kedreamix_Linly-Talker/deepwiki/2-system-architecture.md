<!-- source: DeepWiki mcp.deepwiki.com · repo Kedreamix/Linly-Talker · page 2 System Architecture · fetched 2026-11-12 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_zh.md
- TFG/MuseTalk.py
- TFG/MuseV.py
- api/README.md
- app.py
- app_img.py
- app_multi.py
- app_vits.py
- configs.py
- docs/Alipay.jpg
- docs/WeChatpay.jpg
- [https_cert/cert.pem](https_cert/cert.pem)
- [https_cert/key.pem](https_cert/key.pem)
- inputs/boy.png
- inputs/girl.png
- requirements_webui.txt
- webui.py

</details>



This document outlines the overall architecture of the Linly-Talker system, a digital human intelligent dialogue system that combines multiple AI technologies to create interactive, animated digital humans. For more detailed information about specific components, refer to their dedicated pages, such as [Core Components Overview](#2.1), [WebUI and User Interface](#3), and [Installation and Setup](#9).

## High-Level Architecture

Linly-Talker integrates four primary AI technologies into a cohesive system that can understand, respond to, and visually represent human-like conversation.

```mermaid
graph TD
    subgraph "User Interface Layer"
        WebUI["Gradio WebUI"]
        API["API Endpoints"]
    end
    
    subgraph "Core Components"
        ASR["Automatic Speech Recognition"]
        LLM["Large Language Models"]
        TTS["Text-to-Speech"]
        TFG["Talking Face Generation"]
    end
    
    User(("User")) --> WebUI
    WebUI --> ASR
    ASR --> LLM
    LLM --> TTS
    TTS --> TFG
    TFG --> WebUI
    WebUI --> User
    
    Client(("External Applications")) --> API
    API --> ASR
    API --> LLM
    API --> TTS
    API --> TFG
    API --> Client
```

Sources: [README.md:125-135](), [webui.py:1-50]()

## Core Component Organization

The system is highly modular, with each core function having multiple implementation options that can be selected and configured based on needs.

```mermaid
graph TD
    subgraph "ASR - Speech Recognition"
        ASR["ASR Module"] --> Whisper["WhisperASR"]
        ASR --> FunASR["FunASR"]
        ASR --> OSV["OmniSenseVoice"]
    end
    
    subgraph "LLM - Text Generation"
        LLM["LLM Module"] --> Linly["Linly-AI"]
        LLM --> Qwen["Qwen/Qwen2"]
        LLM --> Gemini["Gemini-Pro"]
        LLM --> ChatGPT["ChatGPT"]
        LLM --> ChatGLM["ChatGLM"]
        LLM --> GPT4Free["GPT4Free"]
    end
    
    subgraph "TTS - Speech Synthesis"
        TTS["TTS Module"] --> EdgeTTS["Edge-TTS"]
        TTS --> PaddleTTS["PaddleTTS"]
        TTS --> GPT_SoVITS["GPT-SoVITS"]
        TTS --> CosyVoice["CosyVoice"]
    end
    
    subgraph "TFG - Facial Animation"
        TFG["TFG Module"] --> SadTalker["SadTalker"]
        TFG --> Wav2Lip["Wav2Lip/Wav2Lipv2"]
        TFG --> NeRFTalk["NeRFTalk"]
        TFG --> MuseTalk["MuseTalk"]
    end
```

Sources: [README.md:80-108](), [webui.py:450-460]()

## Data Flow Architecture

The following sequence diagram illustrates how data flows through the system during a typical conversation:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as Gradio WebUI
    participant ASR
    participant LLM
    participant TTS
    participant TFG
    
    User->>WebUI: Input (Text/Voice)
    alt Voice Input
        WebUI->>ASR: Process Audio
        ASR->>WebUI: Transcribed Text
    end
    WebUI->>LLM: Send Question
    LLM->>WebUI: Return Response
    WebUI->>TTS: Generate Speech
    TTS->>WebUI: Return Audio
    WebUI->>TFG: Generate Talking Face
    TFG->>WebUI: Return Video
    WebUI->>User: Display Final Video
```

Sources: [webui.py:180-256](), [app.py:50-106]()

## WebUI Architecture

The Gradio-based WebUI serves as the primary interface for human-computer interaction, supporting multiple modes of operation and component selections.

```mermaid
graph TD
    subgraph "WebUI Components"
        WUI_Base["Basic Mode"]
        WUI_Img["Image Mode (Customizable Face)"]
        WUI_Multi["Multi-turn Mode (Context Memory)"]
        WUI_VITS["Voice Clone Mode"]
        WUI_MT["MuseTalk Mode (Real-time)"]
    end
    
    subgraph "Component Selection"
        ASR_Sel["ASR Selection"]
        LLM_Sel["LLM Selection"]
        TTS_Sel["TTS Selection"]
        TFG_Sel["TFG Selection"]
    end
    
    MainUI["webui.py Main Interface"] --> WUI_Base
    MainUI --> WUI_Img
    MainUI --> WUI_Multi
    MainUI --> WUI_VITS
    MainUI --> WUI_MT
    
    MainUI --> ASR_Sel
    MainUI --> LLM_Sel
    MainUI --> TTS_Sel
    MainUI --> TFG_Sel
    
    ASR_Sel --> ASR["ASR Module"]
    LLM_Sel --> LLM["LLM Module"]
    TTS_Sel --> TTS["TTS Module"]
    TFG_Sel --> TFG["TFG Module"]
```

Sources: [webui.py:342-458](), [README.md:792-815]()

## API Architecture

The system provides API endpoints for programmatic access to core functionalities, enabling integration with external applications.

```mermaid
graph TD
    subgraph "API Endpoints"
        LLM_API["llm_api.py (Text Generation)"]
        TTS_API["tts_api.py (Speech Synthesis)"]
        Talker_API["talker_api.py (Video Generation)"]
    end
    
    subgraph "Client Libraries"
        LLM_Client["llm_client.py"]
        TTS_Client["tts_client.py"]
        Talker_Client["talker_client.py"]
    end
    
    API_Main["FastAPI Server"] --> LLM_API
    API_Main --> TTS_API
    API_Main --> Talker_API
    
    LLM_Client --> LLM_API
    TTS_Client --> TTS_API
    Talker_Client --> Talker_API
    
    LLM_API --> LLM["LLM Module"]
    TTS_API --> TTS["TTS Module"]
    Talker_API --> TFG["TFG Module"]
```

Sources: [api/README.md:1-45](), [configs.py:1-15]()

## Component Implementation Details

### ASR (Automatic Speech Recognition)

The ASR component is responsible for converting user voice input into text. It offers multiple implementation options:

| Model | Description | Key Features |
|-------|-------------|-------------|
| Whisper | OpenAI's speech recognition model | Multilingual support, different model sizes (tiny, base) |
| FunASR | Alibaba's speech recognition model | Fast Chinese speech recognition, better than Whisper for Chinese |
| OmniSenseVoice | High-speed ASR model | Faster speech recognition for real-time applications |

Implementation in the code:

```python
# ASR implementation in webui.py
@calculate_time
def Asr(audio):
    try:
        question = asr.transcribe(audio)
        question = convert(question, 'zh-cn')
    except Exception as e:
        gr.Warning("ASR Error: ", e)
        question = 'Gradio存在一些bug，麦克风模式有时候可能音频还未传入，请重新点击一下语音识别即可'
    return question
```

Sources: [webui.py:53-61](), [README.md:480-484]()

### LLM (Large Language Models)

The LLM component processes text input and generates meaningful responses. It supports multiple language models:

| Model | Description | Key Features |
|-------|-------------|-------------|
| Linly-AI | From CVI at Shenzhen University | Based on Chinese-LLaMA-2-7B |
| Qwen | Alibaba's language model | Multiple sizes, with Qwen-1_8B-Chat being common for lower resources |
| Gemini-Pro | Google's language model | Accessed via API |
| ChatGPT | OpenAI's language model | Accessed via API |
| ChatGLM | THUDM's language model | Open-source, can run locally |
| GPT4Free | Free GPT access | Alternative to paid API services |

Implementation in the code:

```python
# LLM implementation in webui.py
@calculate_time
def LLM_response(question_audio, question, voice, rate, volume, pitch, am, voc, lang, male,
                ref_audio, prompt_text, prompt_language, text_language, cut_method, use_mic_voice, 
                mode_checkbox_group, sft_dropdown, prompt_text_cv, prompt_wav_upload, prompt_wav_record, 
                seed, speed_factor, tts_method='Edge-TTS'):
    if len(question) == 0:
        gr.Warning("请输入问题")
        return None, None, None
    
    # Generate response using LLM
    answer = llm.generate(question, DEFAULT_SYSTEM)
    print("LLM 回复：", answer)
    
    # Generate TTS response
    tts_audio = TTS_response(...)
    tts_vtt = 'answer.vtt' if tts_method == 'Edge-TTS' else None
    return tts_audio, tts_vtt, answer
```

Sources: [webui.py:182-213](), [README.md:702-709]()

### TTS (Text-to-Speech)

The TTS component converts text responses into speech. Multiple systems are available:

| Model | Description | Key Features |
|-------|-------------|-------------|
| Edge-TTS | Microsoft's online TTS service | High-quality voices, requires internet connectivity |
| PaddleTTS | Offline TTS from PaddlePaddle | Works without internet, various voice options |
| GPT-SoVITS | Voice cloning technology | Can clone voices with just one minute of audio |
| CosyVoice | High-quality TTS from Alibaba | Advanced voice cloning, multilingual support |

Implementation in the code:

```python
# TTS implementation in webui.py
@calculate_time
def TTS_response(text, voice, rate, volume, pitch, am, voc, lang, male,
                ref_audio, prompt_text, prompt_language, text_language,
                cut_method, question_audio, question, use_mic_voice,
                mode_checkbox_group, sft_dropdown, prompt_text_cv, prompt_wav_upload, prompt_wav_record, 
                seed, speed_factor, tts_method='Edge-TTS', save_path='answer.wav'):
    if text == '':
        text = '请输入文字/问题'
    if tts_method == 'Edge-TTS':
        if not edgetts.network:
            gr.Warning("请检查网络或使用其他模型，例如PaddleTTS")
            return None
        try:
            edgetts.predict(text, voice, rate, volume, pitch, save_path, 'answer.vtt')
        except Exception as e:
            os.system(f'edge-tts --text "{text}" --voice {voice} --write-media {save_path} --write-subtitles answer.vtt')
        return save_path
    # Other TTS methods...
```

Sources: [webui.py:94-173](), [README.md:496-506]()

### TFG (Talking Face Generation)

The TFG component generates animated talking face videos synchronized with audio. Multiple technologies are available:

| Model | Description | Key Features |
|-------|-------------|-------------|
| SadTalker | CVPR 2023 technology | High-quality animation from a single image |
| Wav2Lip/Wav2Lipv2 | Lip synchronization | Wav2Lipv2 offers improved quality with a 288px model |
| NeRFTalk | NeRF-based animation | Neural Radiance Fields for more realistic animation |
| MuseTalk | Real-time animation | 30+ FPS, suitable for real-time conversations |

Implementation in the code:

```python
# TFG implementation in webui.py
@calculate_time
def Talker_response_img(question_audio, method, text, voice, rate, volume, pitch,
                        am, voc, lang, male, inp_ref, prompt_text, prompt_language,
                        text_language, how_to_cut, use_mic_voice, 
                        mode_checkbox_group, sft_dropdown, prompt_text_cv, prompt_wav_upload, prompt_wav_record, 
                        seed, speed_factor, tts_method, source_image, preprocess_type, is_still_mode, enhancer,
                        batch_size, size_of_image, pose_style, facerender,
                        exp_weight, blink_every, fps, progress=gr.Progress(track_tqdm=True)):
    # Generate audio response
    driven_audio, driven_vtt, _ = LLM_response(...)
    
    # Generate video based on selected method
    video = None
    if method == 'SadTalker':
        video = talker.test2(source_image, driven_audio, preprocess_type, is_still_mode, enhancer,
                           batch_size, size_of_image, pose_style, facerender, exp_weight,
                           REF_VIDEO, REF_INFO, USE_IDLE_MODE, AUDIO_LENGTH, blink_every, fps=fps)
    elif method == 'Wav2Lip':
        video = talker.predict(source_image, driven_audio, batch_size)
    elif method == 'Wav2Lipv2':
        video = talker.run(source_image, driven_audio, batch_size)
    elif method == 'NeRFTalk':
        video = talker.predict(driven_audio)
    # ...
```

Sources: [webui.py:215-256](), [README.md:630-637](), [TFG/MuseTalk.py:121-180]()

## Configuration System

The system uses a centralized configuration system (configs.py) to manage settings:

```python
# Device running port (from configs.py)
port = 6006

# API running port and IP
mode = 'offline'
ip = '127.0.0.1' 
api_port = 7871

# Model path
model_path = 'Qwen/Qwen-1_8B-Chat'

# SSL certificate paths
ssl_certfile = "./https_cert/cert.pem"
ssl_keyfile = "./https_cert/key.pem"
```

This configuration controls server ports, API endpoints, model selection, and SSL security settings.

Sources: [configs.py:1-15]()

## Deployment Architecture

Linly-Talker can be deployed through multiple methods, each with different configurations:

```mermaid
graph TD
    subgraph "Deployment Options"
        Direct["Direct Python Execution"]
        Docker["Docker Container"]
        Cloud["Cloud Platform (AutoDL)"]
    end
    
    subgraph "Required Resources"
        Models["Pre-trained Models"]
        CUDA["CUDA/GPU Support"]
        Libraries["Python Libraries"]
    end
    
    Direct -->|"Uses"| Models
    Docker -->|"Contains"| Models
    Cloud -->|"Provides"| Models
    
    Direct -->|"Requires"| CUDA
    Direct -->|"Requires"| Libraries
    
    WebUI["webui.py"] -->|"Launches from"| Direct
    WebUI -->|"Runs in"| Docker
    WebUI -->|"Hosted on"| Cloud
    
    API["API Endpoints"] -->|"Exposed by"| Direct
    API -->|"Available in"| Docker
    API -->|"Accessible from"| Cloud
```

The system provides multiple deployment methods:
- Direct execution of Python scripts
- Docker container with pre-installed dependencies
- Cloud platform deployment (e.g., AutoDL)

Sources: [README.md:177-207](), [README.md:382-435]()

## Multi-Mode Operation

The WebUI supports multiple operational modes, each designed for specific use cases:

1. **Basic Mode**: Fixed character digital human conversation
2. **Image Mode**: Custom digital human using uploaded images
3. **Multi-turn Mode**: Conversation with context memory
4. **Voice Clone Mode**: Conversation with cloned voice
5. **Real-time Mode**: Fast response using MuseTalk

Each mode uses the same core components but configures them differently to achieve specific functionality.

Sources: [README.md:792-815](), [app.py](), [app_img.py](), [app_multi.py](), [app_vits.py](), [app_musetalk.py]()

## System Integration and Extensibility

The modular design of Linly-Talker allows for easy extension with new components:

```mermaid
graph TD
    subgraph "Core System"
        Basic["Basic Components<br>(ASR, LLM, TTS, TFG)"]
    end
    
    subgraph "Extension Points"
        NewASR["New ASR Models"]
        NewLLM["New LLM Models"]
        NewTTS["New TTS/Voice Clone Models"]
        NewTFG["New Talking Face Methods"]
    end
    
    Basic -->|"Can add"| NewASR
    Basic -->|"Can add"| NewLLM
    Basic -->|"Can add"| NewTTS
    Basic -->|"Can add"| NewTFG
    
    NewASR -->|"Implement <br>transcribe() method"| Integration["System Integration"]
    NewLLM -->|"Implement <br>generate() method"| Integration
    NewTTS -->|"Implement <br>predict() method"| Integration
    NewTFG -->|"Implement <br>test/predict methods"| Integration
```

The system is designed for extensibility, allowing new models and methods to be integrated by implementing standard interfaces for each component type.

Sources: [README.md:148-168](), [webui.py:391-458]()

---

