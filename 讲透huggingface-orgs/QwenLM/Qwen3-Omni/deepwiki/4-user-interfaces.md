<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-Omni · page 4 User Interfaces · fetched 2026-11-18 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [web_demo.py](web_demo.py)
- [web_demo_captioner.py](web_demo_captioner.py)

</details>



This document covers the interactive user interfaces provided for the Qwen3-Omni system, including web-based demos and their configuration options. These interfaces allow users to interact with Qwen3-Omni models through various input modalities (text, audio, image, video) and receive multimodal responses.

For information about the underlying model architectures and processing pipelines, see [Core System Architecture](#3). For deployment configurations and infrastructure setup, see [Deployment & Infrastructure](#6).

## Overview

Qwen3-Omni provides two primary user interfaces implemented as Gradio-based web applications:

| Interface | File | Primary Purpose | Model Target |
|-----------|------|-----------------|--------------|
| Main Demo | `web_demo.py` | Full multimodal interaction | `Qwen3-Omni-30B-A3B-Instruct` |
| Audio Captioner | `web_demo_captioner.py` | Audio-to-text captioning | `Qwen3-Omni-30B-A3B-Captioner` |

Both interfaces support multiple inference backends and provide configurable generation parameters for customizing model behavior.

## Interface Architecture

```mermaid
graph TD
    subgraph "User Interface Layer"
        WD["web_demo.py"]
        WDC["web_demo_captioner.py"]
        GR["Gradio Framework"]
    end
    
    subgraph "Processing Layer"
        LMP["_load_model_processor()"]
        QOP["Qwen3OmniMoeProcessor"]
        MMI["process_mm_info()"]
    end
    
    subgraph "Backend Selection"
        TF["Transformers Backend"]
        VLLM["vLLM Backend"]
        Q3OMCG["Qwen3OmniMoeForConditionalGeneration"]
        VLLM_LLM["LLM"]
    end
    
    subgraph "Model Variants"
        INST["Qwen3-Omni-30B-A3B-Instruct"]
        CAP["Qwen3-Omni-30B-A3B-Captioner"]
    end
    
    WD --> GR
    WDC --> GR
    WD --> LMP
    WDC --> LMP
    
    LMP --> QOP
    LMP --> TF
    LMP --> VLLM
    
    TF --> Q3OMCG
    VLLM --> VLLM_LLM
    
    Q3OMCG --> INST
    Q3OMCG --> CAP
    VLLM_LLM --> INST
    VLLM_LLM --> CAP
    
    WD --> MMI
    WDC --> MMI
```

Sources: [web_demo.py:19-43](), [web_demo_captioner.py:12-42]()

## Main Web Demo Interface

The main demo interface (`web_demo.py`) provides comprehensive multimodal interaction capabilities through a Gradio-based web application.

### Interface Modes

The demo offers two distinct interaction modes implemented as Gradio tabs:

| Mode | Description | Input Methods | Use Case |
|------|-------------|---------------|----------|
| Online | Real-time media capture | Microphone recording, Webcam recording | Live interaction scenarios |
| Offline | File upload interface | File uploads, Text input | Batch processing, file analysis |

### Input Modality Support

```mermaid
graph LR
    subgraph "Input Processing Pipeline"
        AI["audio_input"]
        II["image_input"] 
        VI["video_input"]
        TI["text_input"]
        MIC["microphone"]
        WC["webcam"]
    end
    
    subgraph "Format Handling"
        TMF["to_mp4()"]
        GMT["client_utils.get_mimetype()"]
        FH["format_history()"]
    end
    
    subgraph "Content Processing"
        UCC["current_user_content[]"]
        MIT["media_items"]
        TIT["text_items"]
    end
    
    AI --> FH
    II --> FH
    VI --> TMF
    VI --> FH
    TI --> FH
    MIC --> AI
    WC --> VI
    
    TMF --> GMT
    GMT --> FH
    FH --> UCC
    UCC --> MIT
    UCC --> TIT
```

Sources: [web_demo.py:84-179](), [web_demo.py:234-253]()

### Generation Parameters

The interface provides configurable generation parameters accessible through the parameter panel:

- **System Prompt**: Configurable system instructions via `system_prompt_textbox`
- **Voice Choice**: Speaker selection from `VOICE_LIST = ['Chelsie', 'Ethan', 'Aiden']` 
- **Temperature**: Randomness control (0.1-2.0, default 0.6)
- **Top P**: Nucleus sampling parameter (0.05-1.0, default 0.95)
- **Top K**: Top-k sampling parameter (1-100, default 20)

Sources: [web_demo.py:48-49](), [web_demo.py:264-268]()

### Content Limit Management

The system implements automatic content management to prevent memory overflow:

| Content Type | Turn Limit | Management Function |
|--------------|------------|-------------------|
| Images | 1 turn | `IMAGE_TURN_LIMIT = 1` |
| Videos | 5 turns | `VIDEO_TURN_LIMIT = 5` |
| Audio | 5 turns | `AUDIO_TURN_LIMIT = 5` |

Sources: [web_demo.py:116-178]()

## Audio Captioner Interface

The specialized audio captioner interface (`web_demo_captioner.py`) focuses specifically on audio-to-text conversion tasks using the Captioner model variant.

### Interface Components

```mermaid
graph TD
    subgraph "Audio Captioner UI Components"
        AI_CAP["audio_input"]
        GP["Generation Parameters"]
        SB["submit_btn"]
        CB["clear_btn"]
        OC["output_caption"]
    end
    
    subgraph "Processing Functions"
        GCFA["generate_caption_from_audio()"]
        OS["on_submit()"]
        CF["clear_fields()"]
    end
    
    subgraph "Backend Processing"
        MSG["messages"]
        PMI["process_mm_info()"]
        ACT["processor.apply_chat_template()"]
    end
    
    AI_CAP --> OS
    GP --> OS
    OS --> GCFA
    GCFA --> MSG
    MSG --> PMI
    MSG --> ACT
    
    SB --> OS
    CB --> CF
    CF --> AI_CAP
    CF --> OC
```

Sources: [web_demo_captioner.py:50-117](), [web_demo_captioner.py:141-150]()

### Audio Processing Workflow

The captioner implements a streamlined audio processing pipeline:

1. **Input Validation**: Checks for valid `audio_path` parameter
2. **Message Formatting**: Creates structured message with audio content
3. **Backend Processing**: Routes through either Transformers or vLLM backend
4. **Response Generation**: Returns text caption output

Sources: [web_demo_captioner.py:50-107]()

## Backend Configuration

Both interfaces support dual backend architectures with different optimization characteristics:

### Backend Selection Logic

```mermaid
graph TD
    subgraph "Backend Decision Flow"
        UT["use_transformers flag"]
        TF_PATH["Transformers Backend"]
        VLLM_PATH["vLLM Backend"]
    end
    
    subgraph "Transformers Configuration"
        FA2["flash_attn2 flag"]
        Q3OMCG_FA2["Qwen3OmniMoeForConditionalGeneration with flash_attention_2"]
        Q3OMCG_STD["Qwen3OmniMoeForConditionalGeneration standard"]
    end
    
    subgraph "vLLM Configuration"
        VLLM_LLM_CONF["LLM with GPU optimization"]
        GMU["gpu_memory_utilization=0.95"]
        TPS["tensor_parallel_size"]
        LMM["limit_mm_per_prompt"]
    end
    
    UT -->|True| TF_PATH
    UT -->|False| VLLM_PATH
    
    TF_PATH --> FA2
    FA2 -->|True| Q3OMCG_FA2
    FA2 -->|False| Q3OMCG_STD
    
    VLLM_PATH --> VLLM_LLM_CONF
    VLLM_LLM_CONF --> GMU
    VLLM_LLM_CONF --> TPS
    VLLM_LLM_CONF --> LMM
```

Sources: [web_demo.py:22-40](), [web_demo_captioner.py:13-39]()

### Backend Comparison

| Feature | Transformers Backend | vLLM Backend |
|---------|---------------------|--------------|
| Audio Generation | Supported via `model.generate()` | Not supported |
| Concurrency | Limited (`default_concurrency_limit=1`) | High (`default_concurrency_limit=100`) |
| Memory Usage | Standard device mapping | Optimized (`gpu_memory_utilization=0.95`) |
| Flash Attention | Optional (`flash_attn2` flag) | Built-in optimization |

Sources: [web_demo.py:54-56](), [web_demo.py:334](), [web_demo_captioner.py:152]()

## Launch Configuration

Both interfaces provide comprehensive launch configuration through command-line arguments:

### Common Launch Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--checkpoint-path` | Model-specific default | Model path specification |
| `--use-transformers` | `False` | Backend selection flag |
| `--flash-attn2` | `False` | Flash attention optimization |
| `--share` | `False` | Public link generation |
| `--inbrowser` | `False` | Auto-browser launch |
| `--server-port` | `8901` | Server port configuration |
| `--server-name` | `127.0.0.1` | Server hostname |

### Demo-Specific Parameters

The main demo includes additional audio generation control:
- `--generate-audio`: Enables audio output generation (Transformers backend only)

Sources: [web_demo.py:340-373](), [web_demo_captioner.py:162-179]()

---

