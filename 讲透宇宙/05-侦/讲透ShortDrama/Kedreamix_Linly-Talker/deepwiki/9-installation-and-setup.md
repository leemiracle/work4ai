<!-- source: DeepWiki mcp.deepwiki.com · repo Kedreamix/Linly-Talker · page 9 Installation and Setup · fetched 2026-11-12 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- README_zh.md
- api/README.md
- configs.py
- docs/Alipay.jpg
- docs/WeChatpay.jpg
- [https_cert/cert.pem](https_cert/cert.pem)
- [https_cert/key.pem](https_cert/key.pem)
- scripts/download_models.sh
- scripts/huggingface_download.py
- scripts/install.sh
- scripts/modelscope_download.py

</details>



This document provides detailed instructions for installing and configuring the Linly-Talker system, a digital human intelligent dialogue system that combines large language models, speech recognition, text-to-speech, and talking face generation technologies. For information about the system's architecture, see [System Architecture](#2).

## System Requirements

Before installation, ensure your system meets these requirements:

- CUDA-compatible GPU (recommended)
- Python 3.10
- Sufficient disk space for models (approximately 15-20GB)
- Operating system: Linux (recommended), Windows supported

## Installation Workflow

Diagram: Installation Process Flow

```mermaid
flowchart TD
    Clone["Clone Repository<br/>git clone"] --> Conda["Create Conda Environment<br/>conda create -n linly"]
    Conda --> PyTorch["Install PyTorch<br/>pip install torch"]
    PyTorch --> Deps["Install Dependencies<br/>pip install -r requirements_webui.txt"]
    Deps --> Download["Download Models<br/>scripts/download_models.sh"]
    Download --> Config["Configure System<br/>Edit configs.py"]
    Config --> Start["Start WebUI<br/>python webui.py"]

    subgraph "Download Options"
        MS["ModelScope"] -.-> Download
        HF["HuggingFace"] -.-> Download
        Manual["Manual Download"] -.-> Download
    end
```

Sources: [README.md:200-208](), [scripts/download_models.sh:1-206](), [scripts/install.sh:1-14]()

## Setting up the Environment

### Clone Repository

First, clone the Linly-Talker repository and update submodules:

```bash
git clone https://github.com/Kedreamix/Linly-Talker.git --depth 1
cd Linly-Talker
git submodule update --init --recursive
```

Sources: [README.md:200-208]()

### Create Conda Environment

Create a dedicated Conda environment for Linly-Talker:

```bash
conda create -n linly python=3.10
conda activate linly
```

Sources: [README.md:210-212]()

### Install PyTorch

Install PyTorch with CUDA support. Choose the appropriate command based on your CUDA version:

```bash
# For CUDA 11.8 (recommended)
pip install torch==2.0.1 torchvision==0.15.2 torchaudio==2.0.2 --index-url https://download.pytorch.org/whl/cu118

# Install FFmpeg
conda install -q ffmpeg==4.2.2
```

Alternative PyTorch installation options are available in the README file for other CUDA versions.

Sources: [README.md:214-236]()

### Install Dependencies

Upgrade pip and install required dependencies:

```bash
# Upgrade pip
python -m pip install --upgrade pip

# Change PyPI source (optional, for faster downloads)
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple

# Install tensorboard and main requirements
pip install tb-nightly -i https://mirrors.aliyun.com/pypi/simple
pip install -r requirements_webui.txt

# Install MMLab dependencies for MuseTalk
pip install --no-cache-dir -U openmim
mim install mmengine 
mim install "mmcv==2.1.0" 
mim install "mmdet>=3.1.0" 
mim install "mmpose>=1.1.0"
```

For NeRF-based models, install additional dependencies:

```bash
pip install "git+https://github.com/facebookresearch/pytorch3d.git"
pip install -r TFG/requirements_nerf.txt
```

If you encounter issues with PyAudio (on Linux):

```bash
sudo apt-get update
sudo apt-get install libasound-dev portaudio19-dev libportaudio2 libportaudiocpp0
```

For sox compatibility issues:

```bash
# Ubuntu
sudo apt-get install sox libsox-dev
# CentOS
sudo yum install sox sox-devel
```

Sources: [README.md:230-282](), [scripts/install.sh:1-14]()

## Downloading Models

### Automatic Download

The easiest way to download required models is using the provided script:

```bash
sh scripts/download_models.sh
```

This script will:
1. Prompt you to select a download source (ModelScope, HuggingFace, or HuggingFace mirror)
2. Download all required models
3. Move the models to their correct locations in the directory structure

Sources: [README.md:376-383](), [scripts/download_models.sh:1-206]()

### Manual Download

Alternatively, you can download models manually from these sources:

- [Baidu Cloud](https://pan.baidu.com/s/1eF13O-8wyw4B3MtesctQyg?pwd=linl) (Password: `linl`)
- [HuggingFace](https://huggingface.co/Kedreamix/Linly-Talker)
- [ModelScope](https://www.modelscope.cn/models/Kedreamix/Linly-Talker/summary)
- [Quark](https://pan.quark.cn/s/f48f5e35796b)

For HuggingFace download:

```bash
git lfs install
git clone https://huggingface.co/Kedreamix/Linly-Talker --depth 1

# Or using huggingface-cli
huggingface-cli download --resume-download --local-dir-use-symlinks False Kedreamix/Linly-Talker --local-dir Linly-Talker
```

For ModelScope download:

```bash
# Using git
git lfs install
git clone https://www.modelscope.cn/Kedreamix/Linly-Talker.git --depth 1

# Or using Python
pip install modelscope
from modelscope import snapshot_download
model_dir = snapshot_download('Kedreamix/Linly-Talker', resume_download=True, cache_dir='./', revision='master')
```

After downloading, move models to their correct locations:

```bash
# Move checkpoints
mv Linly-Talker/checkpoints/* ./checkpoints

# Move voice cloning models
mv Linly-Talker/GPT_SoVITS/pretrained_models/* ./GPT_SoVITS/pretrained_models/

# Move Qwen LLM
mv Linly-Talker/Qwen ./

# Move MuseTalk models
mkdir -p ./Musetalk/models
mv Linly-Talker/MuseTalk/* ./Musetalk/models
```

Sources: [README.md:384-435](), [scripts/huggingface_download.py:1-11](), [scripts/modelscope_download.py:1-4]()

## Model Directory Structure

Diagram: Required Model Directory Structure

```mermaid
graph TD
    root["Linly-Talker/"] --> checkpoints["checkpoints/"]
    root --> gfpgan["gfpgan/"]
    root --> gptsovits["GPT_SoVITS/"]
    root --> qwen["Qwen/"]
    root --> musetalk["Musetalk/"]
    root --> whisper["Whisper/"]
    root --> funasr["FunASR/"]
    
    checkpoints --> sadtalker["SadTalker_V0.0.2_256.safetensors"]
    checkpoints --> wav2lip["wav2lip.pth, wav2lip_gan.pth"]
    
    gfpgan --> weights["weights/"]
    
    gptsovits --> pretrained["pretrained_models/"]
    
    pretrained --> hubert["chinese-hubert-base/"]
    pretrained --> roberta["chinese-roberta-wwm-ext-large/"]
    pretrained --> s1bert["s1bert25hz-2kh-longer-epoch=68e-step=50232.ckpt"]
    pretrained --> s2D["s2D488k.pth"]
    pretrained --> s2G["s2G488k.pth"]
    
    musetalk --> models["models/"]
    models --> dwpose["dwpose/"]
    models --> face_parse["face-parse-bisent/"]
    models --> musetalk_model["musetalk/"]
    
    whisper --> base["base.pt"]
    whisper --> tiny["tiny.pt"]
```

Sources: [README.md:910-997]()

## Configuration

Linly-Talker can be configured through the `configs.py` file. Key settings include:

```python
# Device running port
port = 6006

# API running port and IP
mode = 'api'  # 'api' requires running Linly-api-fast.py first
ip = '127.0.0.1' 
api_port = 7871

# LLM model path
mode = 'offline'
model_path = 'Qwen/Qwen-1_8B-Chat'

# SSL certificate (required for microphone interaction)
ssl_certfile = "./https_cert/cert.pem"
ssl_keyfile = "./https_cert/key.pem"
```

Sources: [configs.py:1-15]()

### SSL Certificates for Microphone

For microphone interaction, Linly-Talker requires SSL certificates. The system comes with default certificates in the `https_cert/` directory, but you may need to create your own for production use:

1. The default certificates are located at:
   - Certificate: `https_cert/cert.pem`
   - Key: `https_cert/key.pem`

2. To generate your own certificates:
   ```bash
   openssl req -x509 -newkey rsa:4096 -keyout https_cert/key.pem -out https_cert/cert.pem -days 365 -nodes
   ```

3. Update the paths in `configs.py` if you place the certificates in a different location.

Sources: [configs.py:12-15](), [https_cert/cert.pem:1-32](), [https_cert/key.pem:1-52]()

## System Components

Diagram: Component Integration Architecture

```mermaid
graph TD
    User(("User")) --> WebUI["webui.py"]
    
    WebUI --> LLM["LLM/<br/>Language Models"]
    WebUI --> ASR["ASR/<br/>Speech Recognition"]
    WebUI --> TTS["TTS/<br/>Text-to-Speech"]
    WebUI --> TFG["TFG/<br/>Talking Face Generation"]
    WebUI --> VITS["VITS/<br/>Voice Cloning"]
    
    LLM --> LLM_Models["Qwen/, Linly-AI/, ChatGLM/, etc."]
    ASR --> ASR_Models["Whisper/, FunASR/"]
    TTS --> TTS_Models["Edge-TTS, PaddleTTS/"]
    VITS --> VITS_Models["GPT_SoVITS/, CosyVoice/"]
    TFG --> TFG_Models["SadTalker, Wav2Lip, ER-NeRF, MuseTalk"]
    
    Config["configs.py"] --> WebUI
    
    subgraph "API Services"
        LLMAPI["api/llm_api.py"]
        TTSAPI["api/tts_api.py"]
        TalkerAPI["api/talker_api.py"]
    end
    
    LLM -.-> LLMAPI
    TTS -.-> TTSAPI
    TFG -.-> TalkerAPI
```

Sources: [README.md:125-137](), [api/README.md:1-155](), [configs.py:1-15]()

## Starting the System

### WebUI

After completing the installation and setup, start the Linly-Talker WebUI:

```bash
python webui.py
```

This starts the unified web interface with the following functionalities:
- Text/voice digital human dialogue
- Custom image digital human dialogue
- Multi-turn GPT conversations
- Voice cloning dialogue
- Digital human broadcasting

The WebUI supports multiple modules and models:

| Component | Available Options |
| --------- | ----------------- |
| Character | Female, Male, Custom (upload) |
| TTS | EdgeTTS, PaddleTTS, GPT-SoVITS, CosyVoice |
| LLM | Linly, Qwen, ChatGLM, GeminiPro, ChatGPT |
| Talker | Wav2Lip, Wav2Lipv2, SadTalker, ERNeRF, MuseTalk |
| ASR | Whisper, FunASR |

Sources: [README.md:795-836]()

### API Services

If you wish to use Linly-Talker programmatically, set up and start the API services:

1. Install API dependencies:
   ```bash
   pip install -r api/requirements.txt
   ```

2. Start TTS API:
   ```bash
   python api/tts_api.py
   # Or: fastapi dev api/tts_api.py --host 0.0.0.0 --port 8001
   ```

3. Start LLM API:
   ```bash
   python api/llm_api.py
   # Or: fastapi dev api/llm_api.py --host 0.0.0.0 --port 8002
   ```

4. Start Talker API:
   ```bash
   python api/talker_api.py
   # Or: fastapi dev api/talker_api.py --host 0.0.0.0 --port 8003
   ```

The API endpoints are:
- TTS API: http://localhost:8001
- LLM API: http://localhost:8002
- Talker API: http://localhost:8003

For detailed API documentation, see [API Reference](#8).

Sources: [api/README.md:1-155]()

## Docker Installation

For easier deployment, you can use Docker with a prebuilt image:

```bash
docker pull registry.cn-beijing.aliyuncs.com/codewithgpu2/kedreamix-linly-talker:afGA8RPDLf
```

This image is available through the [codewithgpu](https://www.codewithgpu.com/i/Kedreamix/Linly-Talker/Kedreamix-Linly-Talker) platform and contains all necessary dependencies.

Sources: [README.md:189-199]()

## Troubleshooting

If you encounter issues during installation or setup:

1. Check the [Common Issues Summary](https://github.com/Kedreamix/Linly-Talker/blob/main/常见问题汇总.md)
2. For PyTorch installation issues, try alternative commands based on your CUDA version
3. For model download problems, try downloading manually from the provided links
4. For dependency conflicts, consider creating a fresh conda environment
5. For API issues, check the API server logs for detailed error messages

Common problems include:
- CUDA version mismatches with PyTorch
- Incorrect model placement in directory structure
- Missing dependencies for specific components
- Port conflicts when running API services

Sources: [README.md:170-175]()

## Next Steps

After installation, you can explore:
- [Core Components Overview](#2.1) - Understand the main system components
- [WebUI and User Interface](#3) - Learn how to use the interface
- [Large Language Models](#4) - Configure and use different LLMs
- [Automatic Speech Recognition](#5) - Set up speech recognition
- [Text-to-Speech](#6) - Configure TTS functionality
- [Talking Face Generation](#7) - Use avatar generation features
- [Voice Cloning](#6.1) - Set up voice cloning
- [Model Downloads](#9.1) - Manage pre-trained models
- [Configuration Options](#9.2) - Customize system settings

Sources: [README.md:73-118]()

---

