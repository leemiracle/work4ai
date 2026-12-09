<!-- source: DeepWiki mcp.deepwiki.com · repo ZFTurbo/Music-Source-Separation-Training · page 2 Installation and Setup · fetched 2026-12-09 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/config_musdb18_mel_band_roformer_all_stems.yaml](configs/config_musdb18_mel_band_roformer_all_stems.yaml)
- [configs/config_vocals_scnet.yaml](configs/config_vocals_scnet.yaml)
- [docs/gui.md](docs/gui.md)
- [gui/tutorial_screenshot.jpg](gui/tutorial_screenshot.jpg)
- [gui/wx_msst_screen.png](gui/wx_msst_screen.png)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This page provides instructions for installing dependencies, configuring the environment, and verifying the installation of the Music Source Separation Training system. It covers system requirements, core dependencies, optional components, and initial environment setup.

For information about running your first training or inference job, see [Quick Start Guide](#3). For detailed configuration of model parameters and training settings, see [Configuration System](#11). For GUI-specific usage after installation, see [Graphical User Interface](#14.2).

---

## System Requirements

### Python Version

The system requires **Python 3.11** or compatible versions. The GUI documentation specifically references Python 3.11.6 as a tested version.

**Sources:** [docs/gui.md:11]()

### Hardware Requirements

| Component | Minimum | Recommended | Notes |
|-----------|---------|-------------|-------|
| **GPU** | Not required | NVIDIA GPU with CUDA support | Training is possible on CPU but extremely slow |
| **GPU Memory** | N/A | 48GB (NVIDIA A6000) | Config batch sizes are tuned for A6000; adjust for smaller GPUs |
| **RAM** | 8GB | 16GB+ | Depends on dataset size and caching |
| **Storage** | 10GB | 50GB+ | For datasets, models, and checkpoints |

The system supports multiple execution modes optimized for different hardware configurations:

```mermaid
graph TB
    subgraph "Hardware Configurations"
        CPU["CPU Only<br/>train.py"]
        SingleGPU["Single GPU<br/>train.py"]
        MultiGPU["Multi-GPU<br/>train_ddp.py or train_accelerate.py"]
        MPS["Apple Silicon (MPS)<br/>train.py"]
    end
    
    subgraph "Device Selection"
        DeviceArg["--device_ids parameter"]
        AutoDetect["Automatic CUDA detection"]
    end
    
    CPU --> DeviceArg
    SingleGPU --> DeviceArg
    MultiGPU --> DeviceArg
    MPS --> AutoDetect
    
    DeviceArg --> |"--device_ids 0"| SingleGPU
    DeviceArg --> |"--device_ids 0 1 2 3"| MultiGPU
```

**Sources:** [README.md:79](), [README.md:90]()

### Operating System Support

The system is cross-platform with specific considerations:

- **Windows**: Requires Microsoft Visual C++ 2015-2022 Redistributable and C++ Build Tools for some dependencies
- **Linux**: Native support with standard development tools
- **macOS**: Supports Apple Silicon (MPS) for GPU acceleration

**Sources:** [docs/gui.md:12-14]()

---

## Dependency Installation Flow

```mermaid
graph TB
    Start["Start Installation"] --> CheckPython["Check Python 3.11+"]
    CheckPython --> InstallPyTorch["Install PyTorch with CUDA"]
    InstallPyTorch --> CloneRepo["Clone Repository"]
    CloneRepo --> InstallCore["pip install -r requirements.txt"]
    
    InstallCore --> OptionalChoice{"Optional<br/>Components?"}
    OptionalChoice -->|"GUI"| InstallGUI["Install wxpython"]
    OptionalChoice -->|"Skip"| Verify["Verify Installation"]
    InstallGUI --> Verify
    
    Verify --> Complete["Installation Complete"]
    
    InstallPyTorch -.-> CUDACheck{"CUDA<br/>Available?"}
    CUDACheck -->|"Yes"| CUDAVersion["torch>=2.0.1+cu118"]
    CUDACheck -->|"No"| CPUVersion["torch>=2.0.1+cpu"]
```

**Sources:** [README.md:1-127](), [docs/gui.md:9-19]()

---

## Core Installation Steps

### Step 1: Install Python

Install Python 3.11 or later. For Windows users, download from the official Python website:

```bash
# Verify Python installation
python --version
# Should output: Python 3.11.x or later
```

**Sources:** [docs/gui.md:11]()

### Step 2: Install PyTorch with CUDA Support

PyTorch must be installed **before** other dependencies. Visit [pytorch.org/get-started/locally/](https://pytorch.org/get-started/locally/) to get the installation command for your system.

Example for CUDA 11.8:
```bash
pip install torch>=2.0.1 torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

Example for CPU only:
```bash
pip install torch>=2.0.1 torchvision torchaudio
```

The system requires **PyTorch 2.0.1 or later** as the core framework.

**Sources:** [requirements.txt:1](), [docs/gui.md:14]()

### Step 3: Clone the Repository

```bash
git clone https://github.com/ZFTurbo/Music-Source-Separation-Training.git
cd Music-Source-Separation-Training
```

**Sources:** [README.md:1](), [docs/gui.md:15-17]()

### Step 4: Install Core Dependencies

```bash
pip install -r requirements.txt
```

This installs all required packages defined in [requirements.txt]().

**Sources:** [README.md:1-127](), [docs/gui.md:18]()

---

## Core Dependencies Overview

The system organizes dependencies into functional categories:

```mermaid
graph TB
    subgraph "Core Framework"
        PyTorch["torch>=2.0.1<br/>torchaudio"]
    end
    
    subgraph "Audio Processing"
        AudioLib["librosa<br/>soundfile<br/>scipy"]
    end
    
    subgraph "Data Augmentation"
        AugmentLib["audiomentations==0.24.0<br/>pedalboard~=0.8.1<br/>torch_audiomentations<br/>spafe==0.3.2"]
    end
    
    subgraph "Model Architectures"
        ModelLib["demucs==4.0.0<br/>transformers~=4.35.0<br/>asteroid==0.7.0<br/>segmentation_models_pytorch==0.3.3<br/>timm==0.9.2<br/>torchseg"]
    end
    
    subgraph "Training Infrastructure"
        TrainLib["accelerate<br/>bitsandbytes<br/>wandb<br/>omegaconf==0.2.3<br/>prodigyopt<br/>loralib<br/>hyper_connections==0.1.11<br/>sageattention==1.0.6"]
    end
    
    subgraph "Loss & Metrics"
        MetricLib["auraloss<br/>torchmetrics==0.11.4<br/>torch_log_wmse"]
    end
    
    subgraph "Configuration & Utilities"
        UtilLib["ml_collections<br/>pandas<br/>numpy<br/>tqdm<br/>beartype==0.14.1<br/>einops==0.8.1<br/>rotary_embedding_torch==0.3.5<br/>protobuf==3.20.3"]
    end
    
    subgraph "Optional: GUI"
        GUILib["wxpython==4.2.2<br/>pyaudio<br/>keyboard<br/>matplotlib"]
    end
    
    PyTorch --> AudioLib
    PyTorch --> TrainLib
    AudioLib --> AugmentLib
    ModelLib --> TrainLib
    TrainLib --> MetricLib
```

### Key Dependency Groups

**Audio Processing Libraries:**
- `librosa`: Audio I/O, resampling, spectrograms
- `soundfile`: High-quality audio file reading/writing
- `torchaudio`: PyTorch-native audio operations

**Augmentation Libraries:**
- `audiomentations==0.24.0`: Pitch shift, EQ, noise, time stretch
- `pedalboard~=0.8.1`: Reverb, chorus, phaser, distortion, bitcrush

**Model Architecture Libraries:**
- `demucs==4.0.0`: HTDemucs4 architecture
- `transformers~=4.35.0`: Transformer components
- `segmentation_models_pytorch==0.3.3`: Encoder options
- `timm==0.9.2`: 800+ encoder options for TorchSeg
- `torchseg`: Vision model backbones

**Training Infrastructure:**
- `accelerate`: Multi-GPU training with Hugging Face library
- `wandb`: Experiment tracking integration
- `omegaconf==0.2.3`: YAML configuration management
- `prodigyopt`: Prodigy optimizer
- `loralib`: LoRA fine-tuning support
- `bitsandbytes`: 8-bit quantized optimizers

**Loss and Metrics:**
- `auraloss`: Perceptual audio loss functions
- `torchmetrics==0.11.4`: SDR and other metrics
- `torch_log_wmse`: Log-weighted MSE loss

**Sources:** [requirements.txt:1-40]()

---

## Windows-Specific Requirements

On Windows, some dependencies require C++ build tools:

### Install Visual C++ Redistributable

Download and install: [Microsoft Visual C++ 2015-2022 Redistributable (x64)](https://aka.ms/vs/17/release/vc_redist.x64.exe)

### Install C++ Build Tools

Download and install: [Microsoft C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/)

During installation, select **"Desktop development with C++"**.

**Sources:** [docs/gui.md:12-14]()

---

## Optional: GUI Installation

The system includes an optional graphical user interface based on wxPython.

### Install GUI Dependencies

```bash
pip install wxpython==4.2.2 pyaudio keyboard matplotlib
```

These dependencies are included in [requirements.txt:34-37]() but may be skipped for headless/server installations.

### Launch GUI

```bash
python gui-wx.py
```

The GUI provides a user-friendly interface for model selection, inference, and parameter configuration. See [Graphical User Interface](#14.2) for detailed usage.

**Alternative:** A pre-built Windows executable is available that bundles all dependencies. Place it in the root folder and create a desktop shortcut for easy access.

**Sources:** [docs/gui.md:1-27](), [requirements.txt:34-37]()

---

## Environment Initialization

The system performs automatic environment setup during training or inference:

```mermaid
graph TB
    Start["Script Execution<br/>train.py / inference.py"] --> InitFunc["initialize_environment() or<br/>initialize_environment_ddp()"]
    
    InitFunc --> SetSeed["Set Random Seeds<br/>random, numpy, torch"]
    SetSeed --> ConfigCUDNN["Configure CUDNN<br/>deterministic=False<br/>benchmark=True"]
    ConfigCUDNN --> SetMPMethod["Set Multiprocessing<br/>start_method='spawn'"]
    
    SetMPMethod --> CheckDevice{"Device<br/>Selection"}
    CheckDevice -->|"CUDA"| CUDASetup["Setup CUDA devices<br/>from --device_ids"]
    CheckDevice -->|"CPU"| CPUSetup["Set device='cpu'"]
    CheckDevice -->|"MPS"| MPSSetup["Set device='mps'<br/>Apple Silicon"]
    
    CUDASetup --> Complete["Environment Ready"]
    CPUSetup --> Complete
    MPSSetup --> Complete
```

The initialization functions are automatically called by training and inference scripts. Manual environment configuration is not required.

**Key Functions:**
- `initialize_environment()`: Used by single-GPU training ([train.py]())
- `initialize_environment_ddp()`: Used by distributed training ([train_ddp.py]())

These functions handle:
1. **Reproducibility**: Setting seeds for `random`, `numpy`, and `torch.manual_seed`
2. **CUDNN Configuration**: `torch.backends.cudnn.deterministic = False` and `torch.backends.cudnn.benchmark = True` for performance
3. **Multiprocessing**: `torch.multiprocessing.set_start_method('spawn')` for cross-platform compatibility

**Sources:** [README.md:55](), Diagram 6 from high-level architecture

---

## Verification

### Verify Core Installation

Test that PyTorch and CUDA are properly installed:

```python
python -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA Available: {torch.cuda.is_available()}'); print(f'CUDA Version: {torch.version.cuda if torch.cuda.is_available() else \"N/A\"}')"
```

Expected output (with CUDA):
```
PyTorch: 2.0.1+cu118
CUDA Available: True
CUDA Version: 11.8
```

### Verify Audio Libraries

Test audio processing dependencies:

```python
python -c "import librosa; import soundfile; import torchaudio; print('Audio libraries OK')"
```

### Verify Model Libraries

Test model architecture imports:

```python
python -c "import demucs; import transformers; import segmentation_models_pytorch; print('Model libraries OK')"
```

### Test Import of Core Modules

```python
python -c "from utils.settings import parse_args_train; from utils.model_utils import get_model_from_config; print('Core modules OK')"
```

**Sources:** README.md, requirements.txt

---

## Configuration File Setup

After installation, the system requires YAML configuration files to define model architectures and training parameters. Configuration files are located in the `configs/` directory.

### Example: Checking a Configuration File

```bash
# View available configurations
ls configs/

# Example configurations:
# - config_musdb18_mel_band_roformer_vocals.yaml
# - config_vocals_scnet.yaml
# - config_musdb18_mel_band_roformer_all_stems.yaml
```

Each configuration file defines:
- **audio**: Chunk size, sample rate, STFT parameters
- **model**: Architecture-specific parameters (dimensions, depth, heads)
- **training**: Batch size, learning rate, optimizer, epochs
- **augmentations**: Data augmentation settings
- **inference**: Inference-specific parameters

Example structure from [configs/config_musdb18_mel_band_roformer_all_stems.yaml:1-97]():

```yaml
audio:
  chunk_size: 352800
  sample_rate: 44100
  # ... other audio parameters

model:
  dim: 384
  depth: 6
  num_stems: 4
  # ... other model parameters

training:
  batch_size: 1
  lr: 1.0e-05
  optimizer: adam
  # ... other training parameters

augmentations:
  enable: true
  loudness: true
  mixup: true
  # ... other augmentation settings
```

For detailed configuration documentation, see [Configuration System](#11) and [Configuration File Structure](#11.1).

**Sources:** [README.md:37](), [configs/config_musdb18_mel_band_roformer_all_stems.yaml:1-97](), [configs/config_vocals_scnet.yaml:1-80]()

---

## Directory Structure After Installation

```
Music-Source-Separation-Training/
├── configs/                  # YAML configuration files
│   ├── config_*.yaml
├── models/                   # Model architecture implementations
│   ├── bs_roformer.py
│   ├── mel_band_roformer.py
│   ├── htdemucs.py
│   └── ...
├── utils/                    # Utility modules
│   ├── settings.py          # Argument parsing
│   ├── model_utils.py       # Model loading/saving
│   ├── dataset.py           # Dataset classes
│   ├── audio_utils.py       # Audio I/O
│   ├── losses.py            # Loss functions
│   └── metrics.py           # Evaluation metrics
├── train.py                 # Single-GPU training
├── train_ddp.py             # Multi-GPU DDP training
├── train_accelerate.py      # Accelerate-based training
├── inference.py             # Inference script
├── valid.py                 # Validation script
├── ensemble.py              # Model ensembling
├── gui-wx.py                # GUI application
├── requirements.txt         # Python dependencies
└── README.md                # Documentation
```

**Sources:** [README.md:82-94]()

---

## Memory Considerations

Batch sizes in configuration files are tuned for **NVIDIA A6000 (48GB)**. If you have a GPU with less memory:

### Adjust Batch Size

In your config YAML file, modify:
```yaml
training:
  batch_size: 1  # Reduce if out of memory
  gradient_accumulation_steps: 1  # Increase to maintain effective batch size
```

The effective batch size is: `batch_size × gradient_accumulation_steps × num_gpus`

### Enable Gradient Checkpointing

For some models (like Roformer), enable checkpointing to trade compute for memory:
```yaml
model:
  use_torch_checkpoint: true  # Reduces memory but slows training
```

### Mixed Precision Training

Ensure AMP is enabled (usually default):
```yaml
training:
  use_amp: true  # Uses float16 for reduced memory usage
```

**Sources:** [README.md:79](), [configs/config_musdb18_mel_band_roformer_all_stems.yaml:42]()

---

## Common Installation Issues

### Issue: PyTorch CUDA Mismatch

**Symptom:** `RuntimeError: CUDA error: no kernel image is available`

**Solution:** Reinstall PyTorch with correct CUDA version matching your system:
```bash
# Check CUDA version
nvidia-smi

# Install matching PyTorch version
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Issue: Audiomentations Compatibility

**Symptom:** Import errors with audiomentations

**Solution:** Ensure exact version is installed:
```bash
pip install audiomentations==0.24.0
```

### Issue: wxPython Installation Fails

**Symptom:** Build errors when installing wxpython

**Solution:** Install system dependencies (Linux):
```bash
# Ubuntu/Debian
sudo apt-get install libgtk-3-dev

# Then retry
pip install wxpython==4.2.2
```

For Windows, ensure Visual C++ Build Tools are installed as described above.

### Issue: Out of Memory During Training

**Solution:** Reduce batch size and increase gradient accumulation steps in config file to maintain effective batch size.

**Sources:** [README.md:79](), [requirements.txt](), [docs/gui.md:12-14]()

---

## Next Steps

After successful installation:

1. **Prepare Your Dataset**: See [Dataset Types](#7.1) for supported organization formats
2. **Run First Training**: See [Quick Start Guide](#3) for minimal working examples
3. **Configure Training**: See [Configuration System](#11) for detailed parameter documentation
4. **Run Inference**: See [Inference System](#6) for audio separation usage

For distributed training on multiple GPUs, see [Distributed Training](#12).

**Sources:** [README.md:32-127]()

---

