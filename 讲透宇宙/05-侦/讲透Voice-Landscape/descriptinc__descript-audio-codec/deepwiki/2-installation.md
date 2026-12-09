<!-- source: DeepWiki mcp.deepwiki.com · repo descriptinc/descript-audio-codec · page 2 Installation · fetched 2026-12-09 -->

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Dockerfile.dev](Dockerfile.dev)
- [README.md](README.md)
- [conf/final/44khz-16kbps.yml](conf/final/44khz-16kbps.yml)
- [setup.py](setup.py)

</details>



This page explains how to install the Descript Audio Codec (DAC) package on your system. DAC can be installed through multiple methods, including pip, direct GitHub installation, and Docker. For information about how to use DAC after installation, see [Usage Guide](#3).

## Installation Methods Overview

```mermaid
flowchart TD
    Developer["Developer or User"] --> |"Standard\nInstallation"| StandardOptions["Installation Options"]
    Developer --> |"Development\nEnvironment"| DevOptions["Development Installation"]
    
    StandardOptions --> PIP["pip install\ndescript-audio-codec"]
    StandardOptions --> GitHub["pip install git+\nhttps://github.com/descriptinc/\ndescript-audio-codec"]
    StandardOptions --> Docker["docker build -t dac ."]
    
    DevOptions --> DevPIP["pip install -e \".[dev]\""]
    
    PIP --> Verification["Verify Installation"]
    GitHub --> Verification
    Docker --> Verification
    DevPIP --> Verification
    
    Verification --> |"import dac"| PythonImport["Python Import"]
    Verification --> |"python -m dac"| CommandLine["Command-line Usage"]
    
    subgraph "Hardware Compatibility"
        PythonImport --> CPU["CPU Mode"]
        PythonImport --> GPU["GPU Mode (CUDA)"]
        CommandLine --> CPU
        CommandLine --> GPU
    end
```

Sources: [README.md:21-43](), [setup.py:7-26]()

## Prerequisites

Before installing DAC, ensure your system meets the following requirements:

- Python 3.7 or higher
- Sufficient disk space for model weights (~100MB)
- For GPU acceleration: CUDA-compatible GPU with appropriate drivers

## Standard Installation Methods

### PIP Installation (Recommended)

The simplest way to install DAC is through pip:

```bash
pip install descript-audio-codec
```

This installs the latest stable release from PyPI.

Sources: [README.md:24-26]()

### GitHub Installation

To install the latest development version directly from GitHub:

```bash
pip install git+https://github.com/descriptinc/descript-audio-codec
```

This method is useful when you need features or fixes that haven't been released to PyPI yet.

Sources: [README.md:29-31]()

### Dependencies

When you install DAC using either pip or GitHub methods, the following dependencies will be automatically installed:

| Dependency | Purpose |
|------------|---------|
| argbind (>=0.3.7) | Command-line argument handling |
| descript-audiotools (>=0.7.2) | Audio processing utilities |
| einops | Tensor operations |
| numpy | Numerical computations |
| torch | Deep learning framework |
| torchaudio | Audio processing with PyTorch |
| tqdm | Progress bars |

Sources: [setup.py:29-37]()

## Docker Installation

DAC can also be installed and run inside a Docker container:

1. Clone the repository and navigate to its root directory
2. Build the Docker image:
   ```bash
   docker build -t dac .
   ```
3. This creates a Docker image with DAC installed and the default model weights cached

```mermaid
sequenceDiagram
    participant User as "User"
    participant Docker as "Docker Build Process"
    participant PyTorch as "PyTorch Base Image"
    participant DAC as "DAC Package"
    participant Cache as "Model Cache"
    
    User->>Docker: docker build -t dac .
    Docker->>PyTorch: Use pytorch/pytorch:2.0.1-cuda11.7-cudnn8-runtime image
    Docker->>PyTorch: Install git
    Docker->>DAC: pip install .
    Docker->>Cache: python3 -m dac download
    Docker-->>User: Image ready: dac
    
    Note over Cache: Default 44.1kHz model weights cached in /.cache/descript/dac/
```

Sources: [README.md:107-113](), [Dockerfile:1-12]()

## Development Installation

For developers who want to contribute to DAC or run tests, install with development dependencies:

```bash
pip install -e ".[dev]"
```

This installs the package in development mode (`-e`) with additional dependencies required for development and testing.

Development dependencies include:
- Testing tools: pytest, pytest-cov
- Hardware monitoring: pynvml, psutil
- Visualization: seaborn, jupyterlab, pandas
- Model conversion: onnx, onnx-simplifier
- Audio quality evaluation: pesq
- And others for specific development tasks

Sources: [README.md:138-141](), [setup.py:38-54]()

## Verifying Installation

After installation, you can verify that DAC is properly installed by running:

```bash
python -m dac --help
```

This should display the help information for the DAC command-line interface.

You can also verify installation by importing the package in Python:

```python
import dac
print(dac.__version__)  # Should display the installed version
```

### Downloading Model Weights

Model weights are automatically downloaded when you first run encoding or decoding operations. You can also explicitly download and cache the weights:

```bash
python -m dac download  # Downloads the default 44.1kHz model
```

For other model variants:

```bash
python -m dac download --model_type 44khz  # 44.1kHz model
python -m dac download --model_type 24khz  # 24kHz model
python -m dac download --model_type 16khz  # 16kHz model
```

Sources: [README.md:33-43]()

## System Integration

```mermaid
graph TD
    subgraph "DAC Installation Paths"
        PIP["pip install\ndescript-audio-codec"]
        GitHub["pip install git+\nhttps://github.com/\ndescriptinc/descript-audio-codec"]
        Docker["docker build -t dac ."]
    end
    
    subgraph "Model Weight Management"
        Download["dac.utils.download()"]
        Cache[".cache/descript/dac/"]
        
        Download --> Cache
        CLI["python -m dac download"] --> Cache
    end
    
    subgraph "Runtime Components"
        DACModel["dac.DAC class"]
        DACFile["dac.DACFile class"]
        AudioTools["AudioSignal from\ndescript-audiotools"]
        
        DACModel --> |"loads weights from"| Cache
        DACModel <--> DACFile
        DACModel <--> AudioTools
    end
    
    PIP --> DACModel
    GitHub --> DACModel
    Docker --> |"includes"| DACModel
    Docker --> |"pre-caches"| Cache
```

Sources: [README.md:66-105](), [setup.py:7-37]()

## Troubleshooting

### Common Installation Issues

1. **CUDA/GPU compatibility issues**:
   - If you encounter CUDA-related errors, ensure you have compatible CUDA drivers installed for your GPU
   - Try running with CPU-only mode if GPU acceleration is problematic

2. **Model download failures**:
   - If automatic model download fails, try the explicit download command
   - Check your internet connection and firewall settings

3. **Dependency conflicts**:
   - Consider using a virtual environment to avoid conflicts with other packages
   - If you encounter dependency errors, try updating your pip: `pip install --upgrade pip`

4. **Docker issues**:
   - For GPU support in Docker, ensure you have the NVIDIA Container Toolkit installed
   - Run Docker with GPU access: `docker run --gpus=all dac <command>`

---

