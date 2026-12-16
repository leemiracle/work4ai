<!-- source: DeepWiki mcp.deepwiki.com · repo 2noise/ChatTTS · page 6 Installation and Dependencies · fetched 2026-11-19 -->

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChatTTS/res/__init__.py](ChatTTS/res/__init__.py)
- [README.md](README.md)
- [docs/cn/README.md](docs/cn/README.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides a comprehensive guide for installing ChatTTS and setting up its dependencies across different platforms. It covers hardware requirements, installation methods, required and optional dependencies, and troubleshooting tips. For information about using the system after installation, see [User Interfaces](#4).

## Hardware Requirements

Before installing ChatTTS, ensure your system meets these minimum requirements:

- **GPU Memory**: At least 4GB VRAM for generating a typical 30-second audio clip
- **Recommended**: NVIDIA GPU with CUDA support for optimal performance (RTF ~0.3 on an RTX 4090)
- **CPU-only**: Possible but significantly slower
- **Disk Space**: ~2GB for models and dependencies

Sources: [README.md:290-291]()

## Installation Methods

ChatTTS offers several installation options depending on your needs:

### 1. PyPI Installation (Recommended)

The simplest way to install the stable release:

```bash
pip install ChatTTS
```

### 2. GitHub Installation (Latest Version)

For the most recent development version:

```bash
pip install git+https://github.com/2noise/ChatTTS
```

### 3. Local Repository Installation

For development or customization:

```bash
# Clone the repository
git clone https://github.com/2noise/ChatTTS
cd ChatTTS

# Install dependencies
pip install --upgrade -r requirements.txt

# Optional: Install in development mode
pip install -e .
```

### 4. Conda Environment Installation

For an isolated Python environment:

```bash
conda create -n chattts python=3.11
conda activate chattts
pip install -r requirements.txt
```

Sources: [README.md:85-103](), [README.md:151-166]()

## Dependency Structure

The following diagram illustrates how dependencies relate to the ChatTTS system components:

```mermaid
graph TD
    subgraph "Core Dependencies"
        Torch["torch>=2.1.0"] --> GPT["ChatTTS.Chat.GPT"]
        Torch --> DVAE["ChatTTS.Chat.DVAE"]
        Torch --> Vocos["ChatTTS.Chat.Vocos"]
        
        TorchAudio["torchaudio"] --> AudioProc["Audio Processing"]
        
        Transformers["transformers>=4.41.1"] --> Tokenizer["ChatTTS.Chat.Tokenizer"]
        Transformers --> GPT
        
        VocosLib["vocos"] --> Vocos
        
        VQ["vector_quantize_pytorch"] --> DVAE
        
        NumPy["numpy<2.0.0"] --> CoreFunc["Core Functions"]
        Numba["numba"] --> CoreFunc
        
        PyBase["pybase16384"] --> Utils["Utility Functions"]
        TQDM["tqdm"] --> Utils
    end
    
    subgraph "Platform-Specific Dependencies"
        Pynini["pynini==2.1.5"] --> Normalizer["ChatTTS.Chat.Normalizer"]
        WeText["WeTextProcessing"] --> Normalizer
        NemoText["nemo_text_processing"] --> Normalizer
    end
    
    subgraph "UI Dependencies"
        Gradio["gradio"] --> WebUI["examples/web/webui.py"]
        IPython["IPython"] --> Notebooks["examples/ipynb/*.ipynb"]
    end
    
    subgraph "Media Processing"
        AV["av"] --> MediaConv["Media Conversion"]
        PyDub["pydub"] --> MediaConv
    end
    
    subgraph "Optional GPU Acceleration"
        VLLM["vllm==0.2.7"] -.-> GPT
        FlashAttn["flash-attn"] -.-> GPT
        TransformerEngine["TransformerEngine"] -.-> GPT
    end
```

Sources: [requirements.txt:1-17](), [setup.py:21-31]()

## Required Dependencies

ChatTTS relies on the following core Python packages:

### Core Dependencies

These are installed automatically when using pip to install ChatTTS:

| Dependency | Version | Purpose |
|------------|---------|---------|
| torch | >=2.1.0 | Deep learning framework |
| torchaudio | Latest | Audio processing utilities |
| numpy | <2.0.0 | Numerical operations |
| numba | Latest | JIT compiler for numerical functions |
| transformers | >=4.41.1 | Transformer models and tokenizers |
| vocos | Latest | Neural vocoder for audio synthesis |
| vector_quantize_pytorch | Latest | Vector quantization for DVAE |
| pybase16384 | Latest | Utility functions |
| tqdm | Latest | Progress bars |

### User Interface Dependencies

For using the web interface and notebook examples:

```
gradio
IPython
```

### Media Processing Dependencies

For handling audio files:

```
av
pydub
```

Sources: [requirements.txt:1-17](), [setup.py:21-31]()

## Platform-Specific Dependencies

### Linux-Only Dependencies

These packages are required for advanced text normalization on Linux systems:

```bash
pynini==2.1.5
WeTextProcessing
nemo_text_processing
```

Note: On Windows and macOS, text normalization will use a simplified approach without these dependencies.

Sources: [requirements.txt:12-14]()

## Optional Dependencies

### 1. vLLM (Linux only)

For optimized language model inference:

```bash
pip install safetensors vllm==0.2.7 torchaudio
```

### 2. FlashAttention-2 (Not Currently Recommended)

```bash
pip install flash-attn --no-build-isolation
```

Note: Currently not recommended as it may slow down generation speed according to [Hugging Face issue #26990](https://github.com/huggingface/transformers/issues/26990).

### 3. TransformerEngine (Not Currently Recommended)

```bash
pip install git+https://github.com/NVIDIA/TransformerEngine.git@stable
```

Note: The adaptation of TransformerEngine is currently under development and may not run properly.

Sources: [README.md:104-134]()

## Installation Process Flow

The following diagram shows the typical installation workflow:

```mermaid
flowchart TD
    Start["Start Installation"] --> CheckMethod{"Choose\nInstallation Method"}
    
    CheckMethod -->|"pip install ChatTTS"| PyPI["PyPI Installation"]
    CheckMethod -->|"pip install git+..."| GitHub["GitHub Installation"]
    CheckMethod -->|"git clone & install"| Local["Local Repository"]
    CheckMethod -->|"conda create"| Conda["Conda Environment"]
    
    PyPI & GitHub & Local & Conda --> InstallDeps["Install Core Dependencies"]
    
    InstallDeps --> CheckPlatform{"Operating\nSystem?"}
    
    CheckPlatform -->|"Linux"| Linux["Install Linux-Specific\nText Normalization"]
    CheckPlatform -->|"Windows/macOS"| Other["Use Simplified\nText Normalization"]
    
    Linux & Other --> CheckGPU{"Using\nNVIDIA GPU?"}
    
    CheckGPU -->|"Yes"| OptGPU["Consider Optional\nGPU Acceleration"]
    CheckGPU -->|"No"| SkipGPU["Skip GPU\nAcceleration"]
    
    OptGPU & SkipGPU --> Verify["Verify Installation"]
    
    Verify --> End["Installation Complete"]
```

Sources: [README.md:85-134](), [README.md:151-166]()

## Verifying Installation

After installation, verify that ChatTTS is working correctly:

```python
import ChatTTS
import torch
import torchaudio

# Initialize ChatTTS
chat = ChatTTS.Chat()

# Load models (set compile=True for better performance if supported)
chat.load(compile=False)

# Test with a simple text
wavs = chat.infer(["Hello, this is a test."])

# Save the audio output
try:
    torchaudio.save("test_output.wav", torch.from_numpy(wavs[0]).unsqueeze(0), 24000)
except:
    torchaudio.save("test_output.wav", torch.from_numpy(wavs[0]), 24000)
```

If this runs without errors and produces an audio file, your installation is successful.

Sources: [README.md:168-190]()

## Troubleshooting Common Installation Issues

### PyTorch and CUDA Issues

1. Ensure you have the correct PyTorch version installed: `torch>=2.1.0`
2. For NVIDIA GPUs, install the CUDA-enabled version from the [PyTorch website](https://pytorch.org/get-started/locally/)
3. Check CUDA version compatibility with your installed PyTorch
4. Ensure your GPU drivers are up to date

### Linux Text Normalization Issues

If text normalization isn't working properly on Linux:

1. Verify pynini installation: `pip show pynini`
2. Check if WeTextProcessing and nemo_text_processing are installed correctly

### Memory Issues

If you encounter out-of-memory errors:

1. Reduce batch size when processing multiple texts
2. Try setting `compile=False` when loading models
3. Close other GPU-intensive applications

### Import Errors

If you encounter import errors:

1. Verify that all dependencies are installed: `pip install -r requirements.txt`
2. Ensure you're using a compatible Python version (3.8-3.11 recommended)

Sources: [README.md:290-299]()

## Licenses and Distribution

ChatTTS is distributed under dual licensing:

1. **Code**: AGPLv3+ license
2. **Model**: CC BY-NC 4.0 license (for educational and research use only)

Note that commercial use of the model is not permitted under this license.

Sources: [README.md:56-62]()

This completes the installation and dependencies guide for ChatTTS. For information about using the system, refer to the [User Interfaces](#4) documentation.

---

