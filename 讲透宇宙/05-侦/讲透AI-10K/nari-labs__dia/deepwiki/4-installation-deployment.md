<!-- source: DeepWiki mcp.deepwiki.com · repo nari-labs/dia · page 4 Installation & Deployment · fetched 2026-11-19 -->

# Installation & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document provides comprehensive instructions for installing and deploying the Dia text-to-speech system in various environments. It covers all necessary requirements, installation methods, and deployment options to help you get Dia up and running efficiently.

For information about using Dia after installation, please refer to the [Using Dia](#3) page. For details on project configuration, see the [Project Configuration](#5) page.

## System Requirements

Before installing Dia, ensure your system meets the following requirements:

### Hardware Requirements

Dia is currently optimized for GPU environments, with CPU support in development.

| Hardware | Requirement | Notes |
|----------|-------------|-------|
| GPU | CUDA-compatible | Tested with CUDA 12.6 |
| VRAM | 10-13GB | Depends on precision (see below) |
| Storage | 5GB+ | For model weights and dependencies |

**Performance Benchmarks (RTX 4090)**

| Precision | Realtime Factor w/ Compile | Realtime Factor w/o Compile | VRAM Usage |
|-----------|----------------------------|------------------------------|------------|
| `bfloat16` | 2.1x | 1.5x | ~10GB |
| `float16` | 2.2x | 1.3x | ~10GB |
| `float32` | 1.0x | 0.9x | ~13GB |

### Software Requirements

Dia requires Python 3.10 or newer and depends on several packages:

- PyTorch 2.6.0+ (with CUDA support for GPU usage)
- Hugging Face Hub 0.30.2+
- Descript Audio Codec 1.0.0+
- Gradio 5.25.2+ (for the web interface)
- Additional dependencies as specified in pyproject.toml

Sources: [README.md:88-101](), [pyproject.toml:11-21]()

## Installation Methods

### Pip Installation (Quick Start)

The fastest way to install Dia is directly from GitHub using pip:

```bash
pip install git+https://github.com/nari-labs/dia.git
```

This will install the Dia package and all its dependencies.

### Local Installation from Source

For development or customization, you can install Dia from source:

```bash
# Clone the repository
git clone https://github.com/nari-labs/dia.git

# Enter the directory
cd dia

# Option 1: Using uv (recommended)
uv run app.py

# Option 2: Using traditional venv
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -e .
python app.py
```

The `-e` flag installs the package in development mode, allowing you to modify the code and see changes immediately.

Sources: [README.md:28-55]()

### Installation Process Diagram

```mermaid
flowchart TD
    Start["Start Installation"]
    CheckReq["Check System Requirements"]
    CheckPython["Python ≥ 3.10?"]
    CheckGPU["CUDA-compatible GPU?"]
    
    InstallChoice{"Choose Installation Method"}
    PipInstall["pip install git+https://github.com/nari-labs/dia.git"]
    LocalInstall["Local Installation from Source"]
    
    CloneRepo["git clone https://github.com/nari-labs/dia.git"]
    ChooseEnv{"Choose Environment"}
    
    UVEnv["Using UV"]
    VenvEnv["Using venv"]
    
    RunUV["uv run app.py"]
    CreateVenv["python -m venv .venv"]
    ActivateVenv["source .venv/bin/activate"]
    InstallDev["pip install -e ."]
    RunApp["python app.py"]
    
    VerifyInstall["Verify Installation (Run Sample)"]
    Finish["Installation Complete"]
    
    Start --> CheckReq
    CheckReq --> CheckPython
    CheckPython -->|Yes| CheckGPU
    CheckPython -->|No| UpdatePython["Update Python"]
    UpdatePython --> CheckGPU
    
    CheckGPU --> InstallChoice
    
    InstallChoice -->|Quick| PipInstall
    InstallChoice -->|Development| LocalInstall
    
    LocalInstall --> CloneRepo
    CloneRepo --> ChooseEnv
    
    ChooseEnv -->|UV| UVEnv
    ChooseEnv -->|Standard| VenvEnv
    
    UVEnv --> RunUV
    VenvEnv --> CreateVenv
    CreateVenv --> ActivateVenv
    ActivateVenv --> InstallDev
    InstallDev --> RunApp
    
    PipInstall --> VerifyInstall
    RunUV --> VerifyInstall
    RunApp --> VerifyInstall
    
    VerifyInstall --> Finish
```

Sources: [README.md:28-55](), [pyproject.toml:1-22]()

## Deployment Options

### Local Deployment

After installation, you can run Dia locally through:

1. **Gradio Web Interface**: Run `python app.py` to start the web UI, accessible at http://localhost:7860 by default
2. **Python API**: Import and use Dia in your Python code
3. **Command Line Interface**: Use the CLI tools (coming soon)

### Docker Deployment

Docker support is mentioned in the TODO section of the README, indicating it's planned but not fully implemented yet. According to the roadmap, Docker support for ARM architecture and macOS is under development.

The following diagram illustrates the planned Docker deployment architecture:

```mermaid
graph TD
    subgraph "Docker Deployment"
        DockerImage["Dia Docker Image"]
        
        subgraph "Container Configuration"
            GPUContainer["GPU Container"]
            CPUContainer["CPU Container"]
            ARMContainer["ARM Container (Planned)"]
        end
        
        subgraph "Hardware Targets"
            NVIDIA["NVIDIA GPUs"]
            CPU["CPU Only"]
            AppleSilicon["Apple Silicon (Planned)"]
        end
        
        DockerImage --> GPUContainer
        DockerImage --> CPUContainer
        DockerImage --> ARMContainer
        
        GPUContainer --> NVIDIA
        CPUContainer --> CPU
        ARMContainer --> AppleSilicon
    end
    
    GPUContainer -->|"Mount"| ModelVolume["Model Weights Volume"]
    CPUContainer -->|"Mount"| ModelVolume
    ARMContainer -->|"Mount"| ModelVolume
    
    subgraph "Interfaces"
        WebUI["Web UI (port 7860)"]
        APIEndpoint["API Endpoint (TBD)"]
    end
    
    GPUContainer --> WebUI
    GPUContainer --> APIEndpoint
    CPUContainer --> WebUI
    CPUContainer --> APIEndpoint
```

Sources: [README.md:121-123]()

### Hugging Face Spaces Deployment

Dia can be deployed to Hugging Face Spaces, which provides a managed environment with CPU or GPU resources.

The project already has an official Hugging Face Space available at: https://huggingface.co/spaces/nari-labs/Dia-1.6B

To deploy your own instance to Hugging Face Spaces:

1. Fork the Dia repository on GitHub
2. Create a new Space on Hugging Face
3. Connect your GitHub fork to the Space
4. Configure the Space to use the appropriate hardware (GPU recommended)

This method requires no local installation and leverages Hugging Face's infrastructure.

Sources: [README.md:12-13](), [README.md:24]()

## Deployment Architecture

```mermaid
flowchart TD
    subgraph "Installation Methods"
        pip["pip install"]
        source["Source Installation"]
        docker["Docker (Planned)"]
    end
    
    subgraph "Deployment Targets"
        local["Local Deployment"]
        hf["Hugging Face Spaces"]
        custom["Custom Server"]
    end
    
    subgraph "Runtime Components"
        model["Dia Model Class"]
        gradio["Gradio UI (app.py)"]
        pythonAPI["Python API"]
        cli["CLI (Planned)"]
    end
    
    pip --> local
    source --> local
    source --> hf
    docker --> local
    docker --> custom
    
    local --> model
    hf --> model
    custom --> model
    
    model --> gradio
    model --> pythonAPI
    model --> cli
    
    subgraph "External Dependencies"
        pytorch["PyTorch (≥2.6.0)"]
        cuda["CUDA (12.6)"]
        dac["Descript Audio Codec"]
    end
    
    model --> pytorch
    pytorch --> cuda
    model --> dac
```

Sources: [README.md:28-55](), [pyproject.toml:11-21]()

## Configuration Options

When deploying Dia, several configuration options are available to customize the installation and runtime behavior:

### Model Options

| Option | Description | Default |
|--------|-------------|---------|
| `compute_dtype` | Precision for model computation | `"float16"` |
| `use_torch_compile` | Whether to use PyTorch compilation | `True` |
| `device` | Device to run the model on | `"cuda"` if available |
| `model_source` | Model source location | `"nari-labs/Dia-1.6B"` |

### Environment Variables

While not explicitly documented in the provided files, typical environment variables that might affect deployment include:

- `CUDA_VISIBLE_DEVICES`: Control which GPUs are visible to the application
- `HF_TOKEN`: For accessing gated Hugging Face model repositories
- `GRADIO_SERVER_PORT`: Customize the Gradio server port

### Example Configuration for Local Deployment

```python
from dia.model import Dia

# Configure and load the model
model = Dia.from_pretrained(
    "nari-labs/Dia-1.6B", 
    compute_dtype="float16",
    device="cuda"  # or "cpu" for CPU-only deployment
)

# Generate sample output to verify installation
text = "[S1] Hello, this is a test of the Dia deployment."
output = model.generate(text, use_torch_compile=True)
model.save_audio("test_output.mp3", output)
```

Sources: [README.md:70-84]()

## Troubleshooting

### Common Installation Issues

1. **CUDA Compatibility**: Ensure your CUDA version (12.6 recommended) is compatible with the installed PyTorch version
2. **Memory Issues**: If encountering CUDA out of memory errors, try reducing the batch size or using a lower precision (`float16` instead of `float32`)
3. **Initial Delay**: The first run will take longer as the Descript Audio Codec needs to be downloaded

### Performance Optimization

For optimal performance:

1. Use `float16` or `bfloat16` precision when possible
2. Enable PyTorch compilation with `use_torch_compile=True`
3. Use a GPU with sufficient VRAM (10GB+ recommended)

Future optimizations mentioned in the roadmap include:
- Optimized inference speed
- Quantization for memory efficiency
- Docker support for ARM architecture and MacOS

Sources: [README.md:88-101](), [README.md:121-123]()

## Platform-Specific Notes

### Linux

Currently the primary supported platform with full GPU acceleration.

### Windows

Support is available but with potential limitations. Triton is installed using the `triton-windows` package for Windows compatibility.

### macOS

Limited support currently available. Docker support for ARM architecture (Apple Silicon) is planned.

Sources: [pyproject.toml:20-21](), [README.md:121-123]()

## Resource Management

### VRAM Usage

VRAM usage varies based on the precision setting:
- `float16`/`bfloat16`: ~10GB VRAM
- `float32`: ~13GB VRAM

### Inference Speed

Performance varies by hardware and precision. On an RTX 4090:
- With PyTorch compilation: 1.0x to 2.2x realtime
- Without compilation: 0.9x to 1.5x realtime

Sources: [README.md:88-101]()

---

