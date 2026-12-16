<!-- source: DeepWiki mcp.deepwiki.com · repo magenta/magenta · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.isort.cfg](.isort.cfg)
- [magenta/version.py](magenta/version.py)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document provides detailed instructions for installing and configuring Magenta on your system. It covers the installation process, dependencies, command-line tools, and troubleshooting tips. For information about Magenta's core concepts and data structures, see [Core Concepts](#3).

## System Requirements

Before installing Magenta, ensure your system meets these requirements:

- Python 3.6 or higher (Python 3.8 recommended)
- pip (Python package installer)
- Sufficient disk space (~1GB for Magenta and dependencies)
- (Optional) GPU with CUDA support for faster model training

## Installation Methods

### Method 1: Using pip

The simplest way to install Magenta is using pip:

```
pip install magenta
```

This installs Magenta version 2.1.4 along with all required dependencies.

Sources: [magenta/version.py:21]()

### Method 2: Installing from source

For the latest development version:

```
git clone https://github.com/magenta/magenta.git
cd magenta
pip install -e .
```

### Method 3: Using virtual environments (recommended)

For a clean installation without conflicts:

```
# Using venv
python -m venv magenta_env
source magenta_env/bin/activate  # On Windows: magenta_env\Scripts\activate
pip install magenta

# Or using conda
conda create -n magenta python=3.8
conda activate magenta
pip install magenta
```

## Dependency Structure

Magenta has specific version requirements for its dependencies as defined in the setup configuration.

### Dependency Architecture

```mermaid
graph TD
    A["magenta"] --> B["Core Dependencies"]
    A --> C["Optional Dependencies"]
    
    B --> B1["ML Framework"]
    B --> B2["Music Processing"]
    B --> B3["Data Manipulation"]
    B --> B4["Visualization"]
    
    B1 --> B1a["tensorflow (2.9.1)"]
    B1 --> B1b["tensorflow-probability (0.17.0)"]
    B1 --> B1c["tensorflow-datasets (4.6.0)"]
    
    B2 --> B2a["librosa (0.7.2)"]
    B2 --> B2b["pretty_midi (0.2.9)"]
    B2 --> B2c["mido (1.2.6)"]
    B2 --> B2d["python-rtmidi (1.1.2)"]
    B2 --> B2e["note-seq (0.0.3)"]
    
    B3 --> B3a["numpy (1.21.6)"]
    B3 --> B3b["scipy (1.7.3)"]
    B3 --> B3c["six (1.16.0)"]
    
    B4 --> B4a["matplotlib (3.5.2)"]
    B4 --> B4b["Pillow (9.2.0)"]
    
    C --> C1["beam"]
    C --> C2["onsets_frames_realtime"]
    C --> C3["test"]
```

Sources: [setup.py:27-52](), [setup.py:54-67]()

### Core Dependencies

Magenta requires numerous dependencies that are automatically installed with the package:

| Category | Key Packages | Versions |
|----------|-------------|----------|
| ML Framework | tensorflow, tensorflow-probability | 2.9.1, 0.17.0 |
| Music Processing | librosa, pretty_midi, mido | 0.7.2, 0.2.9, 1.2.6 |
| Data Handling | numpy, scipy, six | 1.21.6, 1.7.3, 1.16.0 |
| Visualization | matplotlib, Pillow | 3.5.2, 9.2.0 |

Sources: [setup.py:27-52]()

### Optional Dependencies

Magenta provides optional feature sets:

**Apache Beam Support** (for large-scale data processing):
```
pip install magenta[beam]
```

**Onsets and Frames Realtime** (for real-time audio transcription):
```
pip install magenta[onsets_frames_realtime]
```

**Development and Testing**:
```
pip install magenta[test]
```

You can install multiple optional dependencies at once:
```
pip install magenta[beam,onsets_frames_realtime]
```

Sources: [setup.py:54-67]()

## Installation Flow

The following diagram illustrates the typical installation and setup process:

```mermaid
flowchart TD
    A["Start"] --> B["Install Python 3.x"]
    B --> C["Create Virtual Environment"]
    C --> D["Install Magenta Package"]
    D --> E["Install Optional Dependencies"]
    E --> F["Verify Installation"]
    F --> G["Run Magenta Tools"]
    
    D --> D1["pip install magenta"]
    D --> D2["From source: pip install -e ."]
    
    E --> E1["pip install magenta[beam]"]
    E --> E2["pip install magenta[onsets_frames_realtime]"]
    
    F --> F1["python -c 'import magenta; print(magenta.__version__)'"]
    
    G --> G1["convert_dir_to_note_sequences"]
    G --> G2["*_create_dataset scripts"]
    G --> G3["*_generate scripts"]
    G --> G4["*_train scripts"]
```

Sources: [setup.py:122-157]()

## Command-line Tools

After installation, Magenta provides numerous command-line tools organized by functionality:

```mermaid
flowchart TD
    A["Magenta CLI Tools"] --> B["Data Preparation"]
    A --> C["Model Training"]
    A --> D["Generation & Inference"]
    A --> E["Interfaces"]
    
    B --> B1["convert_dir_to_note_sequences"]
    B --> B2["Model-specific dataset creation"]
    
    B2 --> B21["melody_rnn_create_dataset"]
    B2 --> B22["drums_rnn_create_dataset"]
    B2 --> B23["performance_rnn_create_dataset"]
    B2 --> B24["onsets_frames_transcription_create_dataset"]
    
    C --> C1["melody_rnn_train"]
    C --> C2["drums_rnn_train"]
    C --> C3["music_vae_train"]
    C --> C4["sketch_rnn_train"]
    C --> C5["onsets_frames_transcription_train"]
    
    D --> D1["melody_rnn_generate"]
    D --> D2["music_vae_generate"]
    D --> D3["onsets_frames_transcription_transcribe"]
    D --> D4["arbitrary_image_stylization_with_weights"]
    
    E --> E1["magenta_midi"]
    E --> E2["midi_clock"]
```

Sources: [setup.py:70-119]()

Each command corresponds to an entry point defined in the `CONSOLE_SCRIPTS` section of `setup.py`. The most commonly used commands include:

| Command | Purpose | Category |
|---------|---------|----------|
| `convert_dir_to_note_sequences` | Converts MIDI/MusicXML files to NoteSequence format | Data Preparation |
| `melody_rnn_generate` | Generates melodies using Melody RNN | Generation |
| `music_vae_generate` | Generates samples from MusicVAE | Generation |
| `onsets_frames_transcription_transcribe` | Transcribes audio to MIDI | Transcription |

Sources: [setup.py:70-119](), [setup.py:149-151]()

## Verifying Installation

After installation, verify that Magenta is properly installed:

```python
# Check if the package can be imported
python -c "import magenta"

# Check the installed version
python -c "import magenta; print(magenta.__version__)"
```

You can also test a simple command-line tool:
```
convert_dir_to_note_sequences --help
```

## Package Structure Relationship

```mermaid
graph LR
    A["pip install magenta"] -->|installs| B["magenta package"]
    B -->|registers| C["console_scripts entry points"]
    C -->|enables| D["command-line tools"]
    
    D --> D1["convert_dir_to_note_sequences"]
    D --> D2["melody_rnn_generate"]
    D --> D3["music_vae_generate"]
    
    B -->|provides| E["Python API"]
    E --> E1["magenta.music module"]
    E --> E2["magenta.models module"]
    
    B -->|requires| F["Core Dependencies"]
    B -->|optionally requires| G["Extra Dependencies"]
    
    F --> F1["tensorflow 2.9.1"]
    F --> F2["numpy 1.21.6"]
    
    G --> G1["apache-beam[gcp] 2.40.0"]
    G --> G2["pyaudio 0.2.12"]
```

Sources: [setup.py:142-152](), [setup.py:27-67]()

## Troubleshooting Common Issues

### Dependency Conflicts
- Use a virtual environment for clean installation
- Check for conflicting packages with `pip list`
- Upgrade pip with `pip install --upgrade pip`

### MIDI Interface Issues
- On Linux: Install ALSA development libraries (`sudo apt-get install libasound2-dev`)
- On macOS: No additional libraries should be needed
- On Windows: Ensure appropriate MIDI drivers are installed

### TensorFlow Installation
- CPU-only: Default installation uses CPU-only TensorFlow
- GPU support: Install appropriate CUDA toolkit and cuDNN versions compatible with TensorFlow 2.9.1

### Common Error Messages

| Error | Possible Solution |
|-------|------------------|
| "No module named 'magenta'" | Verify installation: `pip list \| grep magenta` |
| "Cannot open shared object file" | Install required system libraries |
| "RuntimeError: CUDA error" | Check GPU/CUDA compatibility |
| "OSError: PortMidi library not found" | Install PortMidi development libraries |

## Next Steps

After successful installation:
- Explore the [Core Concepts](#3) of Magenta
- Examine the [Music Generation Models](#4) documentation
- Try running basic examples to confirm functionality
- Generate your first musical piece or stylized image

Sources: [setup.py:27-157](), [magenta/version.py:15-21]()

---

