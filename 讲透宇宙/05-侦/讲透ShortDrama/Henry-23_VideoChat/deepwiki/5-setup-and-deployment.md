<!-- source: DeepWiki mcp.deepwiki.com · repo Henry-23/VideoChat · page 5 Setup and Deployment · fetched 2026-11-12 -->

# Setup and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/README_en.md
- requirements.txt

</details>



This document provides comprehensive instructions for setting up and deploying the VideoChat digital human conversation system. It covers hardware and software requirements, installation steps, model weight downloading, configuration options, and service deployment procedures. For information about system architecture, please see [System Architecture](#2), and for customization options, refer to [Customization](#6).

## System Requirements

The VideoChat system offers two pipeline options with different hardware requirements:

```mermaid
graph TD
    subgraph "Hardware Requirements"
        CascadePipeline["Cascaded Pipeline<br>ASR-LLM-TTS-THG"]
        EndToEndPipeline["End-to-End Pipeline<br>MLLM-THG"]
        
        CascadePipeline --> CascadeReq["~8GB GPU Memory<br>First package latency: ~3s"]
        EndToEndPipeline --> E2EReq["~20GB GPU Memory<br>First package latency: ~7s"]
        
        Branch["cascade_only branch<br>(git checkout cascade_only)"] --> CascadePipeline
    end
    
    subgraph "Software Requirements"
        OS["Ubuntu 22.04"]
        Python["Python 3.10"]
        CUDA["CUDA 12.2"]
        PyTorch["PyTorch 2.3.0"]
    end
```

Sources: [README.md:30-40](), [docs/README_en.md:25-33](), [requirements.txt:7-10]()

## Installation Process

### 1. Environment Setup

Follow these steps to set up the required environment:

```bash
# Install Git LFS for handling large files
git lfs install

# Clone the repository
git clone https://www.modelscope.cn/studios/AI-ModelScope/video_chat.git

# Create and activate conda environment
conda create -n metahuman python=3.10
conda activate metahuman

# Navigate to project directory
cd video_chat

# Install dependencies
pip install -r requirements.txt
```

Sources: [README.md:41-55](), [docs/README_en.md:34-46]()

### 2. Model Weights Download

The system requires several model weights to function properly:

```mermaid
graph TD
    subgraph "Weight Download Options"
        CreativeSpace["Option 1: Creative Space Download<br>(Recommended)"]
        Manual["Option 2: Manual Download"]
    end
    
    subgraph "Required Model Weights"
        MuseTalk["MuseTalk<br>(Talking Head Generation)"]
        GPTSoVITS["GPT-SoVITS<br>(Voice Synthesis)"]
        GLM4Voice["GLM-4-Voice<br>(End-to-End Voice Model)"]
    end
    
    Manual --> MuseTalk
    Manual --> GPTSoVITS
    Manual --> GLM4Voice
    
    CreativeSpace --> AutoDownload["Automatic download<br>with git lfs"]
    
    MuseTalk --> MuseTalkFiles["weights/dwpose<br>weights/face-parse-bisent<br>weights/musetalk<br>weights/sd-vae-ft-mse<br>weights/whisper"]
    
    GLM4Voice --> GLM4VoiceCode["Add to app.py:<br>from modelscope import snapshot_download<br>snapshot_download('ZhipuAI/glm-4-voice-tokenizer',cache_dir='./weights')<br>snapshot_download('ZhipuAI/glm-4-voice-decoder',cache_dir='./weights')<br>snapshot_download('ZhipuAI/glm-4-voice-9b',cache_dir='./weights')"]
```

Sources: [README.md:56-94](), [docs/README_en.md:48-85]()

#### 2.1 Creative Space Download (Recommended)

If you clone the repository using the command mentioned in the installation step with Git LFS installed, the model weights will be downloaded automatically.

#### 2.2 Manual Downloads

If automatic download is not working or you prefer manual installation:

##### 2.2.1 MuseTalk Weights

Download the required weights following the instructions at the [MuseTalk repository](https://github.com/TMElyralab/MuseTalk/blob/main/README.md#download-weights). The weights should be organized in the following directory structure:

```
./weights/
├── dwpose
│   └── dw-ll_ucoco_384.pth
├── face-parse-bisent
│   ├── 79999_iter.pth
│   └── resnet18-5c106cde.pth
├── musetalk
│   ├── musetalk.json
│   └── pytorch_model.bin
├── sd-vae-ft-mse
│   ├── config.json
│   └── diffusion_pytorch_model.bin
└── whisper
    └── tiny.pt
```

##### 2.2.2 GPT-SoVITS Weights

Download the required weights for GPT-SoVITS following the instructions at their [repository](https://github.com/RVC-Boss/GPT-SoVITS/blob/main/docs/cn/README.md#%E9%A2%84%E8%AE%AD%E7%BB%83%E6%A8%A1%E5%9E%8B).

##### 2.2.3 GLM-4-Voice Weights

Add the following code to `app.py` to download the GLM-4-Voice model weights:

```python
from modelscope import snapshot_download
snapshot_download('ZhipuAI/glm-4-voice-tokenizer', cache_dir='./weights')
snapshot_download('ZhipuAI/glm-4-voice-decoder', cache_dir='./weights')
snapshot_download('ZhipuAI/glm-4-voice-9b', cache_dir='./weights')
```

Sources: [README.md:87-94](), [docs/README_en.md:78-85]()

## Configuration Options

VideoChat offers several configuration options for the LLM and TTS modules, allowing you to choose between API-based or local inference.

```mermaid
graph TD
    subgraph "Configuration Options"
        API["API-Based Inference<br>(Default)"]
        Local["Local Inference"]
    end
    
    subgraph "src/llm.py Components"
        QwenAPI["Qwen_API Class<br>(API-based or vLLM)"]
        QwenLocal["Qwen Class<br>(Local inference)"]
    end
    
    subgraph "src/tts.py Components"
        CosyVoiceAPI["CosyVoice_API Class<br>(API-based)"]
        GPTSoVitsTTS["GPT_SoVits_TTS Class<br>(Local inference)"]
        EdgeTTS["Edge_TTS Class<br>(Free Microsoft service)"]
    end
    
    API --> APIKEY["Configure in app.py:<br>os.environ[\"DASHSCOPE_API_KEY\"] = \"YOUR_API_KEY\""]
    API --> QwenAPI
    API --> CosyVoiceAPI
    
    Local --> QwenLocal
    Local --> GPTSoVitsTTS
    Local --> EdgeTTS
    Local --> VLLM["vLLM Accelerated Inference<br>(Optional)"]
    
    VLLM --> VLLMSetup["Setup vLLM:<br>1. Clone and install vLLM<br>2. Deploy local endpoint<br>3. Initialize with<br>Qwen_API(api_key=\"EMPTY\",<br>base_url=\"http://localhost:8000/v1\")"]
```

Sources: [README.md:96-123](), [docs/README_en.md:87-113]()

### 3.1 API Key Configuration (Default)

By default, the system is configured to use Alibaba Cloud's DashScope platform for LLM (Qwen) and TTS (CosyVoice) services. To use these services:

1. Obtain an API key from [DashScope](https://help.aliyun.com/zh/dashscope/developer-reference/acquisition-and-configuration-of-api-key)
2. Configure the API key in `app.py` (around line 14):

```python
os.environ["DASHSCOPE_API_KEY"] = "INPUT YOUR API-KEY HERE"
```

Sources: [README.md:98-101](), [docs/README_en.md:90-94]()

### 3.2 Local Inference Configuration

If you prefer not to use API services, you can configure the system for local inference:

#### 3.2.1 LLM Module Options

The `src/llm.py` file provides two main classes:
- `Qwen`: For local inference without API
- `Qwen_API`: For API-based inference

For local inference, you have two options:

1. Use the `Qwen` class directly for local inference
2. Use vLLM to accelerate local inference:
   ```bash
   # Install vLLM
   git clone https://github.com/vllm-project/vllm.git
   cd vllm
   python use_existing_torch.py
   pip install -r requirements-build.txt
   pip install -e . --no-build-isolation
   ```
   
   Then deploy a local vLLM server and configure the LLM module to use it:
   ```python
   # Initialize with local vLLM server
   Qwen_API(api_key="EMPTY", base_url="http://localhost:8000/v1")
   ```

Sources: [README.md:107-120](), [docs/README_en.md:98-110]()

#### 3.2.2 TTS Module Options

The `src/tts.py` file provides multiple text-to-speech options:
- `GPT_SoVits_TTS`: For local voice synthesis with GPT-SoVITS
- `CosyVoice_API`: For API-based voice synthesis
- `Edge_TTS`: For free TTS using Microsoft Edge's service

If not using the API, you can use either `GPT_SoVits_TTS` for high-quality local voice synthesis or `Edge_TTS` as a lightweight alternative.

Sources: [README.md:121-122](), [docs/README_en.md:112-113]()

## Starting the Service

Once you've completed the installation, download, and configuration steps, start the service with:

```bash
python app.py
```

The application will load the necessary models and start the Gradio web interface for interaction with the digital human.

Sources: [README.md:124-128](), [docs/README_en.md:115-116]()

## Troubleshooting Common Issues

The following issues are commonly encountered during setup:

| Issue | Solution |
|-------|----------|
| Missing resources error | Download the specific missing resources as indicated in the error message |
| Video stream playback stuttering | This is a known issue with Gradio's video streaming capabilities and will be improved in future updates |
| Model loading issues | Check that all model weights are downloaded completely. Verify the directory structure matches the expected paths |

Sources: [README.md:141-146](), [docs/README_en.md:130-133]()

## Pipeline Selection Guide

```mermaid
flowchart TD
    Start["Start Setup"] --> HardwareCheck{"Available GPU Memory?"}
    
    HardwareCheck -->|"< 8GB"| LimitedHW["Consider Using<br>API Services"]
    HardwareCheck -->|"8-20GB"| MediumHW["Use Cascaded Pipeline<br>(git checkout cascade_only)"]
    HardwareCheck -->|"> 20GB"| FullHW["Use Full System<br>(Both Pipelines)"]
    
    MediumHW --> ConfigureLLM["Configure LLM<br>(Local or API)"]
    FullHW --> SelectPipeline["Configure Both Pipelines<br>(in app.py)"]
    
    ConfigureLLM --> ConfigureTTS["Configure TTS<br>(GPT-SoVITS, CosyVoice, or edge-tts)"]
    ConfigureTTS --> StartService["python app.py"]
    SelectPipeline --> StartService
    LimitedHW --> ConfigureAPI["Configure API Keys<br>in app.py"]
    ConfigureAPI --> StartService
    
    StartService --> CheckUI["Verify Gradio UI<br>is Running Correctly"]
```

For detailed information on customizing the digital human's appearance and voice, please see [Customization](#6).

Sources: [README.md:30-40](), [docs/README_en.md:25-33]()

---

