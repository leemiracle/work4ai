<!-- source: DeepWiki mcp.deepwiki.com · repo jianchang512/clone-voice · extra page Source Code Installation · fetched 2026-11-12 -->

# Source Code Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README_EN.md
- code_dev.py
- params.json
- requirements.txt
- train.py
- tts_cache/cache

</details>



This document provides detailed instructions for installing the Clone Voice system from source code. This installation method is suitable for users who need flexibility or are using operating systems other than Windows. For pre-compiled installation instructions, see [Pre-compiled Installation](#1.1.1), and for Docker deployment, see [Docker Installation](#1.1.3).

## Prerequisites

Before beginning the installation process, ensure you have:

- Python 3.9 to 3.11 (versions outside this range are not supported)
- Git client installed
- Internet access with stable proxy for downloading models (required if you cannot access huggingface.co directly)
- Sufficient disk space (~5GB for models)
- FFmpeg executable (bundled for Windows, must be downloaded separately for Linux/Mac)

Sources: [README.md:62-65](), [README_EN.md:59-64]()

## Installation Process Overview

The following diagram illustrates the complete source code installation process:

```mermaid
flowchart TD
    A["Git Clone Repository"] --> B["Create Python Virtual Environment"]
    B --> C["Activate Virtual Environment"]
    C --> D["Install Dependencies"]
    D --> E{"GPU Available?"}
    E -->|Yes| F["Install CUDA-enabled PyTorch"]
    E -->|No| G["Proceed with CPU-only PyTorch"]
    F --> H["Set up FFmpeg Executable"]
    G --> H
    H --> I["Run code_dev.py to Download Models"]
    I --> J["Edit Proxy Settings if Needed"]
    J --> K["Run app.py to Start Application"]
    
    subgraph "Model Download Process"
        I --> I1["Accept Coqui License Agreement"]
        I1 --> I2["Download XTTS v2 Model"]
        I2 --> I3["Download Voice Conversion Model"]
    end
    
    subgraph "Environment Configuration"
        CONFIG[".env File"]
        CONFIG --> HTTP_PROXY["HTTP_PROXY Setting"]
        HTTP_PROXY --> I
    end
```

Sources: [README.md:62-85](), [README_EN.md:59-78]()

## Step-by-Step Installation Instructions

### 1. Clone the Repository

Create an empty directory for the project and clone the repository:

```bash
mkdir clone-voice
cd clone-voice
git clone git@github.com:jianchang512/clone-voice.git .
```

Sources: [README.md:66-67](), [README_EN.md:65-66]()

### 2. Create and Activate Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate environment (Windows)
venv\scripts\activate

# Activate environment (Linux/Mac)
source ./venv/bin/activate
```

Sources: [README.md:68-69](), [README_EN.md:67-68]()

### 3. Install Dependencies

Install the required packages using pip:

```bash
pip install -r requirements.txt --no-deps
```

The project has a large number of dependencies as listed in `requirements.txt`, including TTS libraries, audio processing libraries, and web server components.

Sources: [README.md:70](), [README_EN.md:69](), [requirements.txt:1-193]()

### 4. Configure GPU Acceleration (Optional)

If you have an NVIDIA GPU and want to enable CUDA acceleration for faster voice processing:

```bash
# Remove the CPU-only PyTorch
pip uninstall -y torch

# Install CUDA-enabled PyTorch
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121
```

The application will automatically detect and use CUDA if available.

Sources: [README.md:71](), [README_EN.md:69]()

### 5. Set up FFmpeg

FFmpeg is required for audio processing:

- **Windows**: Extract `ffmpeg.7z` and place `ffmpeg.exe` in the same directory as `app.py`
- **Linux/Mac**: Download from [ffmpeg.org](https://ffmpeg.org/download.html) and place the executable in the root directory

The executable binary file `ffmpeg` must be in the same directory as `app.py`.

Sources: [README.md:72-74](), [README_EN.md:70-72]()

### 6. Download Models

Run the `code_dev.py` script to download the required models:

```bash
python code_dev.py
```

When prompted to accept the Coqui-AI license agreement, type `y`. This script will:
1. Set the TTS_HOME environment variable
2. Load environment variables from .env
3. Initialize the TTS system
4. Download the required models from huggingface.co

The script uses the following code components:

```mermaid
flowchart LR
    subgraph "code_dev.py"
        ENV["Set Environment Variables"] --> LOAD_ENV["Load .env file"]
        LOAD_ENV --> UPDATE_CACHE["Update Cache Function"]
        UPDATE_CACHE --> DEVICE_CHECK["Check CUDA Availability"]
        DEVICE_CHECK --> TTS_INIT["Initialize TTS Models"]
    end
    
    subgraph "External Components"
        TORCH["torch.cuda.is_available()"]
        DOTENV["dotenv.load_dotenv()"]
        TTS_API["TTS.api.TTS()"]
    end
    
    DEVICE_CHECK --> TORCH
    LOAD_ENV --> DOTENV
    TTS_INIT --> TTS_API
```

Sources: [README.md:76-80](), [README_EN.md:74-75](), [code_dev.py:1-46]()

### 7. Configure Proxy (If Needed)

If you're in a region where direct access to huggingface.co or github.com is restricted, you'll need to set up a proxy in the `.env` file:

```
HTTP_PROXY=http://your-proxy-address:port
```

If you encounter errors during the model download process despite setting a proxy, you may need to modify the aiohttp library directly:

1. Open `\venv\Lib\site-packages\aiohttp\client.py`
2. Around line 535, find `if proxy is not None:`
3. Above this line, add your proxy: `proxy="http://127.0.0.1:10809"` (adjust the address as needed)

Sources: [README.md:80-82](), [README.md:108-114](), [README_EN.md:120]()

### 8. Launch the Application

Once the model download is complete, start the application:

```bash
python app.py
```

The application will initialize and open a web browser window pointing to `http://127.0.0.1:9988`.

Sources: [README.md:84](), [README_EN.md:78]()

## Dependencies and Components

The following diagram illustrates the relationship between key system components during the source code installation process:

```mermaid
graph TD
    subgraph "Source Files"
        APP["app.py"]
        CODE_DEV["code_dev.py"]
        TRAIN["train.py"]
        ENV_FILE[".env"]
        README["README.md"]
        REQUIREMENTS["requirements.txt"]
    end
    
    subgraph "External Components"
        PYTORCH["PyTorch"]
        COQUI["Coqui TTS Library"]
        FFMPEG["FFmpeg Binary"]
        GIT["Git"]
        PIP["pip"]
    end
    
    subgraph "Downloaded Models"
        XTTS["XTTS v2 Model"]
        VOICE_CONV["Voice Conversion Model"]
        SPEAKER_ENC["Speaker Encoder"]
    end
    
    GIT --> |"Clone Repository"| README
    README --> |"Describes Installation Steps"| REQUIREMENTS
    REQUIREMENTS --> |"Defines"| PIP
    PIP --> |"Installs"| PYTORCH
    PIP --> |"Installs"| COQUI
    ENV_FILE --> |"Configures"| CODE_DEV
    CODE_DEV --> |"Downloads"| XTTS
    CODE_DEV --> |"Downloads"| VOICE_CONV
    CODE_DEV --> |"Downloads"| SPEAKER_ENC
    FFMPEG --> |"Required by"| APP
    APP --> |"Uses"| XTTS
    APP --> |"Uses"| VOICE_CONV
    TRAIN --> |"Can Train Custom Models"| XTTS
```

Sources: [README.md:62-85](), [requirements.txt:1-193](), [code_dev.py:1-46]()

## CUDA Acceleration Setup

For optimal performance with GPU acceleration:

1. Install the latest NVIDIA drivers for your graphics card
2. Download and install [CUDA Toolkit 11.8](https://developer.nvidia.com/cuda-downloads)
3. Download and install [cuDNN for CUDA 11.X](https://developer.nvidia.com/rdp/cudnn-archive)
4. Verify installation:
   - Run `nvcc --version` to check CUDA compiler
   - Run `nvidia-smi` to check the GPU and CUDA version

When the system starts, it will automatically detect and use available CUDA resources:

```python
device = "cuda" if torch.cuda.is_available() else "cpu"
```

Sources: [README.md:150-163](), [README_EN.md:100-112](), [code_dev.py:29]()

## Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Model download failures | Unstable proxy or network | Ensure stable proxy configuration in `.env` file |
| "symbol not found __svml_cosf8_ha" | Missing system DLL | Download and install svml_dispmd.dll in System32 folder |
| Text length character limit | Long sentences | Add more periods to break up text or modify `clone/character.json` |
| Slow performance | Running on CPU | Configure CUDA acceleration as described above |
| Model updates at every startup | Default behavior | Modify `\venv\Lib\site-packages\TTS\utils\manage.py` |

To avoid model update checks at every startup:

1. Open `\venv\Lib\site-packages\TTS\utils\manage.py`
2. Find the `download_model` method (around line 389)
3. Comment out the code block that checks and updates models (provided in the README)

Sources: [README.md:110-145](), [README_EN.md:119-137]()

## Custom Model Training

After installing the system, you can optionally train custom voice models:

```bash
python train.py
```

Training parameters can be configured in `param.json`. The training process will:

1. Upload audio files as training material
2. Organize the data into training and evaluation sets
3. Train the model for the specified number of epochs
4. Save the resulting model for use in the system

Sources: [README.md:86](), [README_EN.md:78](), [train.py:1-427](), [params.json:1-8]()

## License Considerations

The XTTS v2 model used in this project is governed by the [Coqui Public Model License 1.0.0](https://coqui.ai/cpml.txt). This license:

- Allows non-commercial use only
- Requires attribution and license notices
- Prohibits commercial applications

When running `code_dev.py`, you will be prompted to accept this license agreement.

Sources: [README.md:3-5](), [README_EN.md:3-5](), [LICENSE:1-54]()

## Conclusion

After completing these installation steps, you will have a functioning Clone Voice system running from source code. The system provides text-to-speech conversion and voice cloning capabilities through a web interface accessible at http://127.0.0.1:9988 by default.

For instructions on using the system after installation, refer to the [Usage Guide](#3) section.

---

