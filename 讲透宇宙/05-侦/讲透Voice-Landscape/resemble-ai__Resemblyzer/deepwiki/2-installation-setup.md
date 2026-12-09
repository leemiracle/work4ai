<!-- source: DeepWiki mcp.deepwiki.com · repo resemble-ai/Resemblyzer · page 2 Installation & Setup · fetched 2026-12-09 -->

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements_demos.txt](requirements_demos.txt)
- [requirements_package.txt](requirements_package.txt)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing and configuring the Resemblyzer library on your system. Resemblyzer is a Python library for voice analysis that requires specific dependencies to function properly. For an overview of what Resemblyzer does and its capabilities, see [Overview](#1).

## System Requirements

Before installing Resemblyzer, ensure your system meets the following requirements:

- Python 3.5 or higher
- pip (Python package installer)
- Sufficient disk space for dependencies and the pretrained model

Sources: [setup.py:16-16]()

## Installation Methods

### Installing with pip

The simplest way to install Resemblyzer is using pip:

```bash
pip install Resemblyzer
```

This will automatically install Resemblyzer along with all its required dependencies.

### Installing from source

For development purposes or to get the latest updates, you can install Resemblyzer directly from the GitHub repository:

```bash
git clone https://github.com/resemble-ai/Resemblyzer.git
cd Resemblyzer
pip install -e .
```

Sources: [setup.py:9-29]()

## Core Dependencies

Resemblyzer depends on the following Python packages:

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| librosa | 0.9.1 | Audio loading and processing |
| numpy | 1.20.0 | Numerical computations |
| webrtcvad | 2.0.10 | Voice activity detection |
| torch | 1.0.1 | Deep learning framework |
| scipy | 1.2.1 | Scientific computing |
| typing | - | Type annotations |

These dependencies are automatically installed when you install Resemblyzer using pip.

Sources: [requirements_package.txt:1-6]()

## Additional Dependencies for Demos

If you want to run the demos included with Resemblyzer, you'll need additional packages:

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| matplotlib | 3.0.0 | Visualization |
| sounddevice | - | Audio playback |
| tqdm | - | Progress bars |
| umap-learn | - | Dimensionality reduction for visualization |

To install these additional dependencies:

```bash
pip install -r requirements_demos.txt
```

Sources: [requirements_demos.txt:1-10]()

## Verifying Installation

After installation, you can verify that Resemblyzer is correctly installed by running a simple test in Python:

```python
from resemblyzer import VoiceEncoder

# Create an instance of the VoiceEncoder
encoder = VoiceEncoder()

print("Resemblyzer successfully installed!")
```

If this runs without errors, Resemblyzer is properly installed.

## Installation Architecture

### Package Installation Process

```mermaid
graph TD
    User["User"] -->|"pip install Resemblyzer"| PipManager["pip Package Manager"]
    PipManager --> CoreDeps["Install Core Dependencies"]
    PipManager --> ResemblyzerPkg["Install Resemblyzer Package"]
    ResemblyzerPkg -->|"Includes"| PretrainedModel["pretrained.pt Model"]
    
    CoreDeps --> Librosa["librosa >= 0.9.1"]
    CoreDeps --> NumPy["numpy >= 1.20.0"]
    CoreDeps --> WebRTCVAD["webrtcvad >= 2.0.10"]
    CoreDeps --> PyTorch["torch >= 1.0.1"]
    CoreDeps --> SciPy["scipy >= 1.2.1"]
    CoreDeps --> Typing["typing"]
    
    User -->|"pip install -r requirements_demos.txt"| DemoDeps["Install Demo Dependencies"]
    DemoDeps --> MatPlotLib["matplotlib >= 3.0.0"]
    DemoDeps --> SoundDevice["sounddevice"]
    DemoDeps --> TQDM["tqdm"]
    DemoDeps --> UMAP["umap-learn"]
```

Sources: [setup.py:9-29](), [requirements_package.txt:1-6](), [requirements_demos.txt:1-10]()

### Dependencies Relationship

```mermaid
graph LR
    ResemblyzerPkg["Resemblyzer Package (setup.py)"] --> CoreDepsFile["requirements_package.txt"]
    CoreDepsFile --> LibrosaDep["librosa (Audio Processing)"]
    CoreDepsFile --> NumPyDep["numpy (Numerical Computation)"]
    CoreDepsFile --> WebRTCVADDep["webrtcvad (Voice Activity Detection)"]
    CoreDepsFile --> PyTorchDep["torch (Deep Learning)"]
    CoreDepsFile --> SciPyDep["scipy (Scientific Computing)"]
    CoreDepsFile --> TypingDep["typing (Type Annotations)"]
    
    DemoApps["Demo Applications (demo*.py)"] --> ResemblyzerPkg
    DemoApps --> DemoDepsFile["requirements_demos.txt"]
    DemoDepsFile --> MatPlotLibDep["matplotlib (Visualization)"]
    DemoDepsFile --> SoundDeviceDep["sounddevice (Audio Playback)"]
    DemoDepsFile --> TQDMDep["tqdm (Progress Bars)"]
    DemoDepsFile --> UMAPDep["umap-learn (Dimensionality Reduction)"]
```

Sources: [setup.py:16-17](), [requirements_package.txt:1-6](), [requirements_demos.txt:1-10]()

## Troubleshooting

### Common Installation Issues

1. **PyTorch Installation Failures**:
   - PyTorch installation might fail if you're using an incompatible CUDA version.
   - Solution: Install PyTorch separately following instructions at the official PyTorch website.

2. **Librosa Backend Issues**:
   - Librosa may have issues with certain audio backends.
   - Solution: Install additional audio backends like `ffmpeg` or `soundfile`.

3. **WebRTCVAD Compilation Errors**:
   - WebRTCVAD might require compilation tools.
   - Solution: Install build essentials (`build-essential` on Ubuntu, `Visual C++ Build Tools` on Windows).

For additional issues or questions about Resemblyzer's functionality, see [API Reference](#7).

---

