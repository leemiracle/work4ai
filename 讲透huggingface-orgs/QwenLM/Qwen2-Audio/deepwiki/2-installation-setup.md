<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen2-Audio · page 2 Installation & Setup · fetched 2026-11-18 -->

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [demo/requirements_web_demo.txt](demo/requirements_web_demo.txt)

</details>



This document provides detailed instructions for installing and setting up Qwen2-Audio models for audio processing and interaction. For information on how to use these models after installation, please refer to the [Usage Guide](#3).

## 1. System Requirements

Qwen2-Audio is a collection of transformer-based audio language models with 7B parameters. To run these models effectively, your system should meet the following requirements:

### 1.1 Hardware Requirements

| Resource | Minimum | Recommended |
|----------|---------|-------------|
| RAM | 16GB | 32GB+ |
| GPU VRAM | 8GB | 16GB+ |
| Disk Space | 15GB | 20GB+ for models and dependencies |

### 1.2 Software Prerequisites

| Requirement | Version/Details |
|-------------|----------------|
| Python | 3.8 or higher |
| PyTorch | 1.13.0 or higher |
| CUDA | 11.6+ (for GPU acceleration) |
| Transformers | Latest version from source |

Sources: [README.md:68-73](), [README_CN.md:69-76]()

## 2. Installation Methods

Qwen2-Audio can be installed through different methods depending on your location and requirements:

```mermaid
flowchart TD
    Start["Installation Options"] --> HF["Hugging Face Transformers"]
    Start --> MS["ModelScope\n(Recommended for users in China)"]
    Start --> WebUI["Web UI Demo"]
    
    HF --> HF_Latest["Install Transformers from Source\npip install git+https://github.com/huggingface/transformers"]
    MS --> MS_Package["Install ModelScope\npip install modelscope"]
    WebUI --> Demo_Reqs["Install Web Demo Requirements\npip install -r requirements_web_demo.txt"]
    
    HF_Latest --> Deps["Install Dependencies\npip install torch librosa"]
    MS_Package --> Deps
    
    Deps --> ModelInstall["Download Model Weights"]
    
    ModelInstall --> Q2A["Base Model:\nQwen/Qwen2-Audio-7B"]
    ModelInstall --> Q2AI["Instruction Model:\nQwen/Qwen2-Audio-7B-Instruct"]
```

Sources: [README.md:68-73](), [README.md:244-246](), [README_CN.md:69-76](), [README_CN.md:243-245]()

### 2.1 Installing via Hugging Face Transformers

The Qwen2-Audio architecture is integrated into the latest Hugging Face Transformers library. To avoid compatibility issues, install Transformers directly from the source:

```bash
pip install git+https://github.com/huggingface/transformers
```

Without the latest version, you may encounter this error:
```
KeyError: 'qwen2-audio'
```

After installing Transformers, install the necessary dependencies:

```bash
pip install torch librosa
```

Sources: [README.md:68-73](), [README_CN.md:69-76]()

### 2.2 Installing via ModelScope (Recommended for Users in China)

For users in mainland China, ModelScope provides more reliable access to model weights with `snapshot_download`:

```bash
pip install modelscope
```

Sources: [README.md:244-246](), [README_CN.md:243-245]()

### 2.3 Setting Up the Web Demo

To set up the web-based demo interface:

1. Install required dependencies:
```bash
pip install -r requirements_web_demo.txt
```

2. Run the web demo script:
```bash
python demo/web_demo_audio.py
```

3. Open the generated link in your browser

Sources: [README.md:247-255](), [README_CN.md:246-256](), [demo/requirements_web_demo.txt]()

## 3. Model Component Architecture

The following diagram shows the key components needed to set up and use Qwen2-Audio models:

```mermaid
flowchart TD
    subgraph "Code Components"
        Processor["AutoProcessor\nHandles preprocessing"]
        Model["Qwen2AudioForConditionalGeneration\nCore model architecture"]
        Generate["model.generate()\nText generation method"]
        Decode["processor.batch_decode()\nToken to text conversion"]
    end
    
    subgraph "Data Processing Pipeline"
        Audio["Audio Input"] --> ProcessAudio["Process audio with feature_extractor"]
        Text["Text Input"] --> ProcessText["Process text with tokenizer"]
        ProcessAudio --> Inputs["Processed inputs"]
        ProcessText --> Inputs
        Inputs --> ForwardPass["Model forward pass"]
        ForwardPass --> TokenOutput["Token outputs"]
        TokenOutput --> TextOutput["Final text response"]
    end
    
    Processor -.-> ProcessAudio
    Processor -.-> ProcessText
    Model -.-> ForwardPass
    Generate -.-> TokenOutput
    Decode -.-> TextOutput
```

Sources: [README.md:79-168](), [README_CN.md:77-168]()

## 4. Loading the Models

There are two primary model variants available:

### 4.1 Loading the Instruction-Tuned Model

```python
from transformers import Qwen2AudioForConditionalGeneration, AutoProcessor

processor = AutoProcessor.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct")
model = Qwen2AudioForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2-Audio-7B-Instruct", 
    device_map="auto"
)
```

### 4.2 Loading the Base Model

```python
from transformers import AutoProcessor, Qwen2AudioForConditionalGeneration

model = Qwen2AudioForConditionalGeneration.from_pretrained(
    "Qwen/Qwen2-Audio-7B",
    trust_remote_code=True
)
processor = AutoProcessor.from_pretrained(
    "Qwen/Qwen2-Audio-7B",
    trust_remote_code=True
)
```

Note the use of `trust_remote_code=True` parameter when loading the base model.

Sources: [README.md:90-92](), [README.md:130-132](), [README.md:231-234](), [README_CN.md:89-92](), [README_CN.md:130-132](), [README_CN.md:231-234]()

## 5. Installation Verification

To verify your installation is working correctly, run this simple test:

```python
from transformers import Qwen2AudioForConditionalGeneration, AutoProcessor

try:
    processor = AutoProcessor.from_pretrained("Qwen/Qwen2-Audio-7B-Instruct")
    model = Qwen2AudioForConditionalGeneration.from_pretrained(
        "Qwen/Qwen2-Audio-7B-Instruct", 
        device_map="auto"
    )
    print("Installation successful! Model and processor loaded correctly.")
except Exception as e:
    print(f"Installation issue detected: {str(e)}")
```

## 6. Model Types and Deployment Options

```mermaid
flowchart LR
    subgraph "Qwen2-Audio Models"
        Base["Qwen2-Audio-7B\nBase model"]
        Instruct["Qwen2-Audio-7B-Instruct\nInstruction-tuned model"]
    end
    
    subgraph "Deployment Options"
        Local["Local Deployment\nCPU or GPU"]
        Distributed["Distributed Inference\nMulti-GPU setup"]
        WebInterface["Web Interface\nGradio-based demo"]
    end
    
    subgraph "Interaction Modes"
        VoiceChat["Voice Chat Mode\nVoice-only input"]
        AudioAnalysis["Audio Analysis Mode\nAudio + text instructions"]
    end
    
    Base --> Local
    Base --> Distributed
    Instruct --> Local
    Instruct --> Distributed
    Instruct --> WebInterface
    
    Local --> VoiceChat
    Local --> AudioAnalysis
    WebInterface --> VoiceChat
    WebInterface --> AudioAnalysis
```

Sources: [README.md:11-23](), [README.md:80-243](), [README_CN.md:11-23](), [README_CN.md:78-242]()

## 7. Important Notes

- Qwen2-Audio models perform best with audio clips under 30 seconds
- For users in mainland China, using ModelScope is strongly recommended for reliable downloading of model weights
- The web demo requires additional dependencies specified in `requirements_web_demo.txt`

Sources: [README.md:78-80](), [README.md:244-246](), [README_CN.md:77-80](), [README_CN.md:243-246](), [demo/requirements_web_demo.txt]()

## 8. Troubleshooting

### 8.1 Common Issues

| Issue | Solution |
|-------|----------|
| `KeyError: 'qwen2-audio'` | Install Transformers from source with `pip install git+https://github.com/huggingface/transformers` |
| CUDA Out of Memory | Reduce batch size or use `device_map="auto"` for automatic memory management |
| Slow download speeds | For users in China, use ModelScope with `snapshot_download` |
| Missing dependencies for web demo | Install required packages with `pip install -r requirements_web_demo.txt` |

### 8.2 Getting Help

If you encounter issues not covered in this guide, you can:
- Check the GitHub repository issues section
- Join Qwen's Discord community (link in README)
- Contact the team via email at qianwen_opensource@alibabacloud.com

Sources: [README.md:68-73](), [README.md:244-246](), [README.md:295-296](), [README_CN.md:69-76](), [README_CN.md:243-245](), [README_CN.md:294-297]()

---

