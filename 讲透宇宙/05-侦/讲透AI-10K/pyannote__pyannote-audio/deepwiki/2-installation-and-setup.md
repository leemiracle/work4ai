<!-- source: DeepWiki mcp.deepwiki.com · repo pyannote/pyannote-audio · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



This page provides comprehensive instructions for installing and configuring `pyannote.audio`. It covers system requirements, dependency installation, package setup, authentication configuration, and version management.

For information about developing on the codebase itself, see [Development](#10). For training and fine-tuning models, see [Model-Task Framework](#3.1). For applying pretrained pipelines, see [Pipelines](#4).

---

## Prerequisites

### Python Version Requirements

`pyannote.audio` requires Python 3.10 or later as of version 4.0.0. The package officially supports Python 3.9, 3.10, and 3.11, though Python 3.10+ is recommended for the latest features:

| pyannote.audio Version | Supported Python Versions |
|------------------------|---------------------------|
| 4.0.0+ (current)       | 3.9, 3.10, 3.11          |
| 3.3.0 - 3.4.0         | 3.9+                      |
| 3.0.0 - 3.2.0         | 3.8+                      |
| 2.x                   | 3.7+                      |

The supported Python versions are declared in [setup.py:59-61]().

### Operating System Considerations

`pyannote.audio` runs on Linux, macOS, and Windows. The primary platform-specific consideration is the installation of the `ffmpeg` dependency.

**Sources:** [CHANGELOG.md:96](), [setup.py:59-61]()
</thinking>

### FFmpeg Installation

`ffmpeg` is a **required** dependency for audio I/O operations. As of version 4.0.0, `pyannote.audio` uses [`torchcodec`](https://docs.pytorch.org/torchcodec/) as its audio decoding backend via the `pyannote.audio.core.io.Audio` class, which requires `ffmpeg` to be installed on your system.

**Audio I/O Pipeline**

```mermaid
graph LR
    AudioFiles["Audio Files<br/>(WAV, MP3, etc.)"]
    FFmpegLib["ffmpeg library<br/>(system)"]
    TorchCodec["torchcodec package"]
    AudioClass["Audio class<br/>pyannote.audio.core.io"]
    AudioMethods["Audio methods:<br/>crop, __call__"]
    
    AudioFiles --> FFmpegLib
    FFmpegLib --> TorchCodec
    TorchCodec --> AudioClass
    AudioClass --> AudioMethods
```

**Installation by Platform:**

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**Linux (Fedora/RHEL):**
```bash
sudo dnf install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Windows:**
Download from [ffmpeg.org](https://ffmpeg.org/download.html) or use a package manager like [Chocolatey](https://chocolatey.org/):
```bash
choco install ffmpeg
```

**Verify Installation:**
```bash
ffmpeg -version
```

**Historical Context:** Prior to version 4.0.0, `pyannote.audio` supported multiple audio backends (`torchaudio`, `sox`, `soundfile`). These were removed in favor of the more robust `ffmpeg`-based solution via `torchcodec` as noted in [CHANGELOG.md:95]().

**Sources:** [README.md:26](), [CHANGELOG.md:95](), [CHANGELOG.md:112]()

---

## Core Dependencies

### FFmpeg Installation

`ffmpeg` is a **required** dependency for audio I/O operations. As of version 4.0.0, `pyannote.audio` uses [`torchcodec`](https://docs.pytorch.org/torchcodec/) as its audio decoding backend, which requires `ffmpeg` to be installed on your system.

```mermaid
graph LR
    Audio["Audio Files<br/>(WAV, MP3, etc.)"] --> FFmpeg["ffmpeg library"]
    FFmpeg --> TorchCodec["torchcodec<br/>(Python wrapper)"]
    TorchCodec --> AudioClass["pyannote.audio.core.io.Audio"]
    AudioClass --> Processing["Audio Processing<br/>(resampling, cropping)"]
```

**Installation by Platform:**

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**Linux (Fedora/RHEL):**
```bash
sudo dnf install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Windows:**
Download from [ffmpeg.org](https://ffmpeg.org/download.html) or use a package manager like [Chocolatey](https://chocolatey.org/):
```bash
choco install ffmpeg
```

**Verify Installation:**
```bash
ffmpeg -version
```

**Historical Context:** Prior to version 4.0.0, `pyannote.audio` supported multiple audio backends (`torchaudio`, `sox`, `soundfile`). These were removed in favor of the more robust `ffmpeg`-based solution via `torchcodec`.

**Sources:** [README.md:26](), [CHANGELOG.md:88](), [CHANGELOG.md:105](), [CHANGELOG.md:189]()

### PyTorch Installation

`pyannote.audio` depends on PyTorch and related libraries. Version 4.0.2+ includes pinned versions to avoid compatibility issues, specifically to prevent segmentation faults in `torchcodec`.

**PyTorch Dependency Stack**

```mermaid
graph TB
    PyannoteAudio["pyannote.audio package"]
    Torch["torch<br/>(pinned in 4.0.2+)"]
    TorchCodec["torchcodec<br/>(pinned in 4.0.2+)"]
    TorchAudio["torchaudio<br/>(pinned in 4.0.2+)"]
    Lightning["lightning 2.0+"]
    TorchMetrics["torchmetrics 0.11+"]
    CUDA["CUDA support<br/>(optional for GPU)"]
    FFmpeg["ffmpeg system lib"]
    
    PyannoteAudio --> Torch
    PyannoteAudio --> TorchCodec
    PyannoteAudio --> TorchAudio
    PyannoteAudio --> Lightning
    PyannoteAudio --> TorchMetrics
    
    Torch --> CUDA
    TorchCodec --> FFmpeg
```

The pinning of PyTorch-related dependencies was introduced in version 4.0.2 to [avoid segmentation faults](https://github.com/meta-pytorch/torchcodec/issues/995) in `torchcodec` as documented in [CHANGELOG.md:13]().

**For CPU-only:**
```bash
pip install torch torchaudio
```

**For GPU (CUDA):**
```bash
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu118
```

Replace `cu118` with your CUDA version (e.g., `cu121` for CUDA 12.1).

**Sources:** [CHANGELOG.md:13](), [CHANGELOG.md:132]()

---

## Package Installation

### Standard Installation

**Using pip (recommended for users):**
```bash
pip install pyannote.audio
```

**Using uv (recommended alternative):**
```bash
uv add pyannote.audio
```

The installation process is configured in [setup.py:1-65](), which reads dependencies from `requirements.txt` and sets up the namespace package structure.

**Package Installation Flow**

```mermaid
graph TD
    InstallCmd["pip install pyannote.audio"]
    SetupPy["setup.py"]
    ReqTxt["requirements.txt"]
    VersionTxt["version.txt"]
    CoreDeps["Core Dependencies<br/>requirements list"]
    VersionPy["pyannote/audio/version.py<br/>__version__ variable"]
    FindPkg["find_packages() call"]
    NamespacePkg["Namespace Package<br/>pyannote.audio"]
    
    InstallCmd --> SetupPy
    SetupPy --> ReqTxt
    SetupPy --> VersionTxt
    
    ReqTxt --> CoreDeps
    VersionTxt --> VersionPy
    
    SetupPy --> FindPkg
    FindPkg --> NamespacePkg
```

### Optional Dependencies

**Speech Separation:**
```bash
pip install pyannote.audio[separation]
```

Required for using the [SpeechSeparation pipeline](#4.4).

**Development:**
```bash
pip install -e .[dev,testing]
```

This installs additional tools for development including pre-commit hooks, testing frameworks, and code quality tools. See [Development](#10) for more details.

**Sources:** [README.md:27](), [README.md:236](), [CHANGELOG.md:172](), [setup.py:42-64]()

---

## Authentication Setup

### Hugging Face Hub Authentication

Most pretrained pipelines and models are hosted on the Hugging Face Hub. To access them, you need to:

1. **Accept User Agreements:** Navigate to the pipeline repository (e.g., [`pyannote/speaker-diarization-community-1`](https://hf.co/pyannote/speaker-diarization-community-1)) and accept the user conditions.

2. **Create Access Token:** Generate a token at [`hf.co/settings/tokens`](https://hf.co/settings/tokens) with read permissions.

3. **Use Token in Code:**

```python
from pyannote.audio import Pipeline

pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-community-1",
    token="HUGGINGFACE_ACCESS_TOKEN"
)
```

**Alternative: Environment Variable:**
```bash
export HF_TOKEN="HUGGINGFACE_ACCESS_TOKEN"
```

When set, the token will be automatically used without passing it explicitly.

**Authentication Flow**

```mermaid
graph TB
    User["User"]
    AcceptAgreement["Accept pipeline<br/>user agreement"]
    CreateToken["Create HF token<br/>hf.co/settings/tokens"]
    EnvVar["Set HF_TOKEN env var<br/>(optional)"]
    PassToken["Pass token param to<br/>Pipeline.from_pretrained"]
    FromPretrained["Pipeline.from_pretrained method"]
    HFDownload["huggingface_hub download"]
    Cache["Cache in HF_HOME dir"]
    
    User --> AcceptAgreement
    AcceptAgreement --> CreateToken
    CreateToken --> EnvVar
    CreateToken --> PassToken
    
    EnvVar --> FromPretrained
    PassToken --> FromPretrained
    FromPretrained --> HFDownload
    HFDownload --> Cache
```

**Authentication Parameter Rename:** In version 4.0.0, the `use_auth_token` parameter was renamed to `token` for consistency with the Hugging Face ecosystem as noted in [CHANGELOG.md:97]().

**Sources:** [README.md:28-29](), [README.md:38-39](), [CHANGELOG.md:97]()

### pyannoteAI API Keys

For accessing [premium pyannoteAI services](#4.2) like `precision-2`:

1. **Create API Key:** Visit [`dashboard.pyannote.ai`](https://dashboard.pyannote.ai) and generate an API key.

2. **Use in Code:**

```python
from pyannote.audio import Pipeline

pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-precision-2",
    token="PYANNOTEAI_API_KEY"
)
```

The same `token` parameter is used for both Hugging Face and pyannoteAI authentication. The system automatically determines which service to use based on the pipeline identifier.

**Sources:** [README.md:60-61](), [README.md:68](), [CHANGELOG.md:47-58]()

---

## Version Management

### Version Pinning

The current version is stored in [version.txt]() and programmatically written to [pyannote/audio/version.py]() during build, as shown in [setup.py:24-39]().

**Version Build Process**

```mermaid
graph LR
    VersionTxt["version.txt<br/>(source of truth)"]
    SetupPy["setup.py reads version"]
    BuildEnv["BUILD_VERSION env var<br/>(optional override)"]
    VersionPy["pyannote/audio/version.py<br/>__version__ = 'X.Y.Z'"]
    Package["Built package<br/>with version"]
    
    VersionTxt --> SetupPy
    BuildEnv --> SetupPy
    SetupPy --> VersionPy
    VersionPy --> Package
```

### Dependency Version Constraints

Version 4.0.2 introduced strict version pinning for PyTorch-related dependencies to avoid compatibility issues, as documented in [CHANGELOG.md:13]():

```python
# From requirements.txt (conceptual)
torch==X.Y.Z
torchcodec==X.Y.Z
torchaudio==X.Y.Z
lightning>=2.0.0
torchmetrics>=0.11.0
```

Additional key dependencies updated in version 4.0.3 include:
- `pyannote-database` 6.1+ (for improved protocol support)

### Checking Installed Version

```python
import pyannote.audio
print(pyannote.audio.__version__)
```

### Compatibility Matrix

| pyannote.audio | PyTorch | Lightning | Python | Key Changes |
|----------------|---------|-----------|--------|-------------|
| 4.0.3          | 2.0+    | 2.6+      | 3.9+   | CLI --revision, pyannote.database 6.1+ |
| 4.0.2          | 2.0+    | 2.0+      | 3.9+   | Pinned torch/torchcodec versions |
| 4.0.0-4.0.1    | 2.0+    | 2.0+      | 3.10+  | VBx clustering, torchcodec I/O |
| 3.x            | 2.0+    | 2.0+      | 3.8+   | Legacy architecture |

**Pipeline Version Compatibility:** Pipelines include version checks to ensure compatibility at load time via `check_dependencies()` function. This feature was added in version 3.0.0 and improved in 4.0.0 with [CHANGELOG.md:133]().

**Sources:** [CHANGELOG.md:3-8](), [CHANGELOG.md:13](), [CHANGELOG.md:133](), [setup.py:24-39]()

---

## Offline Usage

`pyannote.audio` supports fully offline (air-gapped) usage by storing pipelines and their internal models in local repositories.

### Downloading for Offline Use

1. **Accept Pipeline Agreement:** Visit the pipeline page (e.g., [`pyannote/speaker-diarization-community-1`](https://hf.co/pyannote/speaker-diarization-community-1)) and accept user conditions.

2. **Clone Repository with Git LFS:**

```bash
git lfs install
git clone https://hf.co/pyannote/speaker-diarization-community-1 \
    /path/to/local/directory
```

If prompted for a password, use a Hugging Face access token with appropriate permissions.

3. **Use Locally:**

```python
from pyannote.audio import Pipeline

# Load from local directory (no internet connection required)
pipeline = Pipeline.from_pretrained(
    '/path/to/local/directory'
)

diarization = pipeline("audio.wav")
```

**Offline Usage Architecture**

```mermaid
graph TB
    subgraph OnlineSetup["Online Setup Phase"]
        HFHub["Hugging Face Hub<br/>pyannote/speaker-diarization-*"]
        GitLFS["git lfs install"]
        GitClone["git clone command"]
        LocalRepo["Local Repository<br/>/path/to/directory<br/>(contains config.yaml,<br/>model checkpoints)"]
        
        GitLFS --> GitClone
        HFHub --> GitClone
        GitClone --> LocalRepo
    end
    
    subgraph OfflineUsage["Offline Usage Phase"]
        FromPretrained["Pipeline.from_pretrained<br/>(local path)"]
        ConfigYAML["Load config.yaml"]
        ModelFiles["Load model .ckpt files"]
        InferenceObj["Inference objects"]
        AudioProc["Process audio locally"]
        
        LocalRepo --> FromPretrained
        FromPretrained --> ConfigYAML
        FromPretrained --> ModelFiles
        ModelFiles --> InferenceObj
        InferenceObj --> AudioProc
    end
```

### Caching Behavior

As of version 4.0.0, `pyannote.audio` uses the `huggingface_hub` caching directory for downloaded models and pipelines. The legacy `PYANNOTE_CACHE` environment variable is no longer used as noted in [CHANGELOG.md:101]().

**Default Cache Location:**
- Linux/macOS: `~/.cache/huggingface/hub/`
- Windows: `C:\Users\<username>\.cache\huggingface\hub\`

**Custom Cache Location:**
```bash
export HF_HOME="/custom/cache/path"
```

**Storage Improvements:** Version 4.0.0 introduced support for pipeline repositories that include their underlying models, streamlining offline deployment as documented in [CHANGELOG.md:115]().

**Sources:** [README.md:66-87](), [CHANGELOG.md:66-87](), [CHANGELOG.md:101](), [CHANGELOG.md:115]()

---

## Verification

### Testing Installation

**Basic Import Test:**
```python
import pyannote.audio
print(f"pyannote.audio version: {pyannote.audio.__version__}")
```

**Audio I/O Test:**
```python
from pyannote.audio.core.io import Audio

audio = Audio()
waveform, sample_rate = audio("/path/to/audio.wav")
print(f"Loaded audio: {waveform.shape}, {sample_rate}Hz")
```

**Pipeline Loading Test:**
```python
from pyannote.audio import Pipeline

# Test loading a pipeline (requires token)
pipeline = Pipeline.from_pretrained(
    "pyannote/speaker-diarization-community-1",
    token="YOUR_TOKEN"
)
print("Pipeline loaded successfully")
```

**GPU Availability Test:**
```python
import torch

print(f"CUDA available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"CUDA device: {torch.cuda.get_device_name(0)}")
```

### Running Test Suite

For development installations:

```bash
pytest
```

See [Testing](#10.2) for detailed information about the test infrastructure.

**Sources:** [README.md:242-244]()

---

## Installation Flow Diagram

```mermaid
flowchart TD
    Start["Start Installation"] --> CheckPython["Check Python >= 3.10"]
    CheckPython -->|"OK"| InstallFFmpeg["Install ffmpeg"]
    CheckPython -->|"Fail"| UpgradePython["Upgrade Python"]
    UpgradePython --> CheckPython
    
    InstallFFmpeg --> InstallPyTorch["Install PyTorch<br/>(CPU or GPU)"]
    InstallPyTorch --> InstallPyannote["pip install pyannote.audio"]
    
    InstallPyannote --> CheckUsage{"Usage Type?"}
    
    CheckUsage -->|"Standard"| SetupHF["Setup Hugging Face Token"]
    CheckUsage -->|"Premium"| SetupPyannoteAI["Setup pyannoteAI API Key"]
    CheckUsage -->|"Separation"| InstallSep["pip install pyannote.audio[separation]"]
    CheckUsage -->|"Development"| InstallDev["pip install -e .[dev,testing]"]
    CheckUsage -->|"Offline"| CloneRepo["Clone Pipeline Repository"]
    
    SetupHF --> Verify["Verify Installation"]
    SetupPyannoteAI --> Verify
    InstallSep --> Verify
    InstallDev --> Verify
    CloneRepo --> Verify
    
    Verify --> End["Ready to Use"]
```

**Sources:** [README.md:24-81](), [CHANGELOG.md:1-141](), [setup.py:1-65]()

---

## Troubleshooting

### Common Issues

**Issue: Segmentation Fault with torchcodec**
- **Cause:** Version incompatibility between `torch`, `torchcodec`, and `torchaudio`
- **Solution:** Ensure you're using version 4.0.2+ which includes pinned versions
- **Reference:** [CHANGELOG.md:6]()

**Issue: FFmpeg Not Found**
- **Cause:** `ffmpeg` not installed or not in PATH
- **Solution:** Install `ffmpeg` and verify with `ffmpeg -version`
- **Reference:** [README.md:26]()

**Issue: Authentication Errors**
- **Cause:** Invalid or missing Hugging Face token
- **Solution:** Verify token at [hf.co/settings/tokens](https://hf.co/settings/tokens) and ensure pipeline user agreement is accepted
- **Reference:** [README.md:28-29]()

**Issue: Import Errors with Legacy Code**
- **Cause:** Breaking changes between major versions
- **Solution:** Check [CHANGELOG.md:86-101]() for migration guide
- **Reference:** [CHANGELOG.md:86-101]()

**Sources:** [CHANGELOG.md:6](), [CHANGELOG.md:86-101](), [README.md:26-29]()

---

