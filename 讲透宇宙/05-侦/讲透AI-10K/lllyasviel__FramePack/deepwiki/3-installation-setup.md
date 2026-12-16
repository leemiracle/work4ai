<!-- source: DeepWiki mcp.deepwiki.com · repo lllyasviel/FramePack · page 3 Installation & Setup · fetched 2026-11-19 -->

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the installation and initial setup of FramePack on Windows and Linux systems. It includes system requirements, platform-specific installation procedures, initial configuration, and verification steps. For detailed usage instructions after installation, see [Basic Usage](#4.1). For performance optimization after setup, see [Performance Optimization](#4.4).

## System Requirements

FramePack requires specific hardware and software configurations to function properly:

| Component | Requirement | Notes |
|-----------|------------|-------|
| GPU | NVIDIA RTX 30XX, 40XX, 50XX series | Must support fp16 and bf16 |
| GPU Memory | Minimum 6GB VRAM | For 1-minute video generation with 13B model |
| Operating System | Windows or Linux | GTX 10XX/20XX series not tested |
| Python | 3.10 recommended (Linux) | Pre-packaged for Windows |
| Storage | 30GB+ free space | For model downloads from HuggingFace |

**Performance Expectations:**
- RTX 4090 Desktop: 1.5-2.5 seconds per frame
- Laptop GPUs (3060/3070ti): 4x-8x slower than desktop
- 6GB VRAM sufficient for 60-second videos at 30fps (1800 frames)

Sources: [README.md:29-44]()

## Installation Methods Overview

FramePack provides two primary installation approaches based on your operating system:

```mermaid
flowchart TD
    Start["Start Installation"] --> OS{"Operating System?"}
    OS -->|Windows| WinPath["Windows One-Click Package"]
    OS -->|Linux| LinuxPath["Linux Manual Installation"]
    
    WinPath --> WinDownload["Download framepack_cu126_torch26.7z"]
    WinDownload --> WinExtract["Extract Archive"]
    WinExtract --> WinUpdate["Run update.bat"]
    WinUpdate --> WinRun["Run run.bat"]
    
    LinuxPath --> LinuxPython["Setup Python 3.10"]
    LinuxPython --> LinuxTorch["Install PyTorch + CUDA 12.6"]
    LinuxTorch --> LinuxReqs["Install requirements.txt"]
    LinuxReqs --> LinuxStart["Run demo_gradio.py"]
    
    WinRun --> ModelDownload["Automatic Model Download"]
    LinuxStart --> ModelDownload
    ModelDownload --> HFDownload["Download 30GB+ from HuggingFace"]
    HFDownload --> Complete["Installation Complete"]
```

Sources: [README.md:47-82]()

## Windows Installation

### One-Click Package Method

Windows users can use the pre-packaged installation that includes CUDA 12.6 and PyTorch 2.6:

1. **Download Package**: Download `framepack_cu126_torch26.7z` from the official release
2. **Extract**: Uncompress the archive to your preferred directory
3. **Update**: Execute `update.bat` to ensure you have the latest version
4. **Launch**: Run `run.bat` to start the application

```mermaid
sequenceDiagram
    participant User
    participant System as "Windows System"
    participant Package as "FramePack Package"
    participant HF as "HuggingFace"
    
    User->>System: "Download framepack_cu126_torch26.7z"
    User->>System: "Extract archive"
    User->>Package: "Execute update.bat"
    Package->>Package: "Update codebase to latest version"
    User->>Package: "Execute run.bat"
    Package->>HF: "Download models (30GB+)"
    HF->>Package: "Model files"
    Package->>System: "Launch demo_gradio.py"
    System->>User: "FramePack GUI available"
```

**Important Notes:**
- Running `update.bat` is critical to avoid using outdated versions with potential bugs
- Models download automatically on first run, requiring 30GB+ of storage
- The package includes all necessary dependencies pre-configured

Sources: [README.md:49-60]()

## Linux Installation

### Manual Installation Process

Linux installation requires manual dependency management:

#### Step 1: Environment Setup
```bash
# Recommended: Use Python 3.10 in isolated environment
python3.10 -m venv framepack_env
source framepack_env/bin/activate
```

#### Step 2: PyTorch Installation
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu126
```

#### Step 3: FramePack Dependencies
```bash
pip install -r requirements.txt
```

#### Step 4: Launch Application
```bash
python demo_gradio.py
```

### Optional Components

FramePack supports multiple attention mechanisms that can be installed optionally:

| Component | Installation Command | Impact |
|-----------|---------------------|---------|
| Sage Attention | `pip install sageattention==1.0.6` | May influence results minimally |
| Flash Attention | Manual installation required | Performance optimization |
| xformers | Manual installation required | Memory optimization |

**Default Behavior**: PyTorch attention is used by default if no optimized attention kernels are installed.

Sources: [README.md:62-81]()

## Configuration & First Run

### Gradio Interface Configuration

The `demo_gradio.py` script supports several command-line options for customization:

```mermaid
graph LR
    DemoScript["demo_gradio.py"] --> ShareFlag["--share"]
    DemoScript --> PortFlag["--port"]
    DemoScript --> ServerFlag["--server"]
    
    ShareFlag --> PublicAccess["Public URL Generation"]
    PortFlag --> CustomPort["Custom Port Configuration"]
    ServerFlag --> ServerMode["Server Binding Options"]
```

### Model Download Process

On first launch, FramePack automatically downloads required models from HuggingFace:

```mermaid
sequenceDiagram
    participant App as "FramePack Application"
    participant HF as "HuggingFace Hub"
    participant Storage as "Local Storage"
    
    App->>HF: "Request HunyuanVideo models"
    HF->>App: "Authenticate (if required)"
    App->>HF: "Download transformer models"
    App->>HF: "Download VAE models"
    App->>HF: "Download text encoders"
    HF->>Storage: "Save models (30GB+)"
    Storage->>App: "Models ready for inference"
```

### Authentication Setup

For models requiring authentication:
1. Obtain HuggingFace token from your account settings
2. Set environment variable: `export HF_TOKEN=your_token_here`
3. Or configure through HuggingFace CLI: `huggingface-cli login`

Sources: [README.md:59-72]()

## Installation Verification

### Sanity Check Process

FramePack includes built-in sanity checks to verify proper installation and hardware compatibility:

#### Basic Functionality Test

1. **Test Image**: Use the provided dancing man image
2. **Test Prompt**: `"The man dances energetically, leaping mid-air with fluid arm swings and quick footwork."`
3. **Expected Duration**: 5-second video output
4. **Configuration**: Default parameters with TeaCache disabled

#### TeaCache Verification

Test with and without TeaCache optimization to understand performance vs. quality trade-offs:

| Configuration | Expected Performance | Quality Impact |
|---------------|---------------------|----------------|
| TeaCache OFF | 2.5 seconds/frame (RTX 4090) | Full quality |
| TeaCache ON | 1.5 seconds/frame (RTX 4090) | Possible quality reduction |

### Performance Benchmarking

Expected performance characteristics by hardware:

```mermaid
graph TD
    Hardware["Hardware Configuration"] --> Desktop["Desktop RTX 4090"]
    Hardware --> LaptopHigh["Laptop RTX 3070ti"]
    Hardware --> LaptopMid["Laptop RTX 3060"]
    
    Desktop --> PerfDesktop["1.5-2.5 sec/frame"]
    LaptopHigh --> PerfLaptopHigh["6-10 sec/frame"]
    LaptopMid --> PerfLaptopMid["10-20 sec/frame"]
    
    PerfDesktop --> QualityCheck["Quality Verification"]
    PerfLaptopHigh --> QualityCheck
    PerfLaptopMid --> QualityCheck
```

### Troubleshooting Common Issues

**Slower than Expected Performance**: Hardware-specific optimizations may be needed
**Model Download Failures**: Check internet connection and HuggingFace authentication
**Memory Errors**: Verify 6GB+ VRAM availability and close other GPU-intensive applications
**Version Conflicts**: Ensure `update.bat` was executed on Windows installations

Sources: [README.md:96-142]()

---

