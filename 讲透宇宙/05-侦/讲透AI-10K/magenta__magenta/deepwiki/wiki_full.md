# Page: Installation and Setup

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

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magenta/__init__.py](magenta/__init__.py)
- [magenta/music/__init__.py](magenta/music/__init__.py)
- [magenta/scripts/convert_dir_to_note_sequences.py](magenta/scripts/convert_dir_to_note_sequences.py)
- [magenta/scripts/convert_dir_to_note_sequences_test.py](magenta/scripts/convert_dir_to_note_sequences_test.py)

</details>



This document explains the fundamental concepts and data structures that form the foundation of the Magenta framework. Understanding these core concepts is essential for working with Magenta's music and art generation capabilities. For detailed instructions on installation, see [Installation and Setup](#2), and for specific model implementations, refer to [Music Generation Models](#4).

## The NoteSequence: Magenta's Fundamental Data Structure

At the heart of Magenta's music representation is the NoteSequence, a protocol buffer data structure that serves as the universal format for representing musical data within the system. This standardized representation allows various models and tools to interact with music data regardless of its original format.

```mermaid
flowchart TD
    A["Input Formats"] --> B["NoteSequence"]
    B --> C["Models and Tools"]
    
    subgraph "Input Formats"
        A1["MIDI Files (.mid, .midi)"]
        A2["MusicXML Files (.xml, .mxl)"]
        A3["ABC Files (.abc)"]
    end
    
    subgraph "NoteSequence Components"
        B1["Notes (pitch, velocity, timing)"]
        B2["Time Signatures"]
        B3["Key Signatures"]
        B4["Tempo Changes"]
        B5["Control Changes"]
        B6["Metadata (collection_name, id)"]
    end
    
    subgraph "Models and Tools"
        C1["Generation Models"]
        C2["Transcription Models"]
        C3["Data Processing Pipelines"]
    end
    
    A1 & A2 & A3 --> B
    B --> B1 & B2 & B3 & B4 & B5 & B6
    B --> C1 & C2 & C3
```

The NoteSequence structure contains all the information needed to represent a piece of music, including:
- Note events (pitch, start time, end time, velocity)
- Time and key signatures
- Tempo changes
- Control changes (e.g. pedal)
- Metadata (filename, collection name, unique ID)

For complete details on the NoteSequence structure and its capabilities, see [Note Sequences](#3.1).

Sources: [magenta/scripts/convert_dir_to_note_sequences.py:15-265]()

## Converting Music Formats to NoteSequences

Magenta provides tools to convert common music file formats (MIDI, MusicXML, ABC) into NoteSequences, which are then typically stored in TFRecord format for efficient processing.

```mermaid
flowchart LR
    A["Music Files"] --> |"convert_dir_to_note_sequences.py"| B["NoteSequence Protos"]
    B --> |"Write to TFRecord"| C["TFRecord Files"]
    
    subgraph "Conversion Process"
        D1["midi_to_sequence_proto()"]
        D2["musicxml_file_to_sequence_proto()"]
        D3["parse_abc_tunebook()"]
    end
    
    A --> D1 & D2 & D3
    D1 & D2 & D3 --> B
```

The conversion process assigns each NoteSequence a unique ID and attaches metadata such as the collection name and filename. This information is used throughout the Magenta system to track the origin of the musical data.

Example command for converting a directory of MIDI files to a TFRecord file of NoteSequences:

```
python magenta/scripts/convert_dir_to_note_sequences.py \
  --input_dir=/path/to/midi/files \
  --output_file=/path/to/output/file.tfrecord \
  --recursive=True
```

Sources: [magenta/scripts/convert_dir_to_note_sequences.py:220-236](), [magenta/scripts/convert_dir_to_note_sequences.py:15-24]()

## Data Processing Pipelines

Magenta uses a pipeline architecture to transform and process data through various stages. These pipelines facilitate the extraction of model-specific features from NoteSequences.

```mermaid
flowchart TD
    A["NoteSequence"] --> B["Pipeline System"]
    B --> C["Model-Specific Representations"]
    
    subgraph "Pipeline Types"
        B1["note_sequence_pipelines"]
        B2["melody_pipelines"]
        B3["drum_pipelines"]
        B4["lead_sheet_pipelines"]
    end
    
    subgraph "Model-Specific Outputs"
        C1["Melodies"]
        C2["Drum Patterns"]
        C3["Lead Sheets"]
        C4["Chord Progressions"]
    end
    
    B --> B1 & B2 & B3 & B4
    B1 & B2 & B3 & B4 --> C
    C --> C1 & C2 & C3 & C4
```

Magenta's pipeline architecture includes:

1. **Base Pipeline Interface**: Defined in the `pipeline` module, this provides the foundation for all data processing.
2. **DAG Pipeline**: Allows for the construction of directed acyclic graphs of pipeline components, enabling complex data processing flows.
3. **Specialized Pipelines**:
   - `note_sequence_pipelines`: Processes raw NoteSequences
   - `melody_pipelines`: Extracts and processes melodic content
   - `drum_pipelines`: Specializes in processing percussion patterns
   - `lead_sheet_pipelines`: Extracts melody and chord progressions

For more detailed information on data pipelines, see [Data Pipelines](#3.2).

Sources: [magenta/__init__.py:24-31]()

## High-Level Architecture and Data Flow

The overall architecture of Magenta centers around transforming raw music data into formats suitable for machine learning models and then generating or transforming music with these models.

```mermaid
flowchart LR
    A["Input Files (MIDI, MusicXML, ABC)"] --> B["NoteSequence"]
    B --> C["Data Preprocessing Pipelines"]
    C --> D["Model Training"]
    C --> E["Feature Extraction"]
    D --> F["Trained Models"]
    E --> F
    F --> G["Music Generation"]
    F --> H["Music Transcription"]
    G & H --> I["Output NoteSequences"]
    I --> J["Output Files (MIDI)"]
    
    subgraph "Core Data Structure"
        B
    end
    
    subgraph "Model Categories"
        G1["Generation Models (MusicVAE, Performance RNN, etc.)"]
        H1["Transcription Models (Onsets and Frames, etc.)"]
        G --- G1
        H --- H1
    end
```

This architecture enables a flexible workflow where:
1. Music data is converted to a standardized format (NoteSequence)
2. NoteSequences are processed through pipelines for specific model needs
3. Models are trained on the processed data
4. Trained models generate new music or transcribe audio
5. The output is converted back to standard music formats

Sources: [magenta/scripts/convert_dir_to_note_sequences.py:15-265](), [magenta/__init__.py:15-33]()

## Code Organization

The Magenta codebase is organized into several key modules, each serving specific functions within the framework:

```mermaid
flowchart TD
    A["magenta"] --> B["music (note_seq)"]
    A --> C["common"]
    A --> D["pipelines"]
    A --> E["models"]
    A --> F["interfaces"]
    A --> G["scripts"]
    
    B --> B1["midi_io"]
    B --> B2["musicxml_reader"]
    B --> B3["abc_parser"]
    B --> B4["sequences_lib"]
    
    C --> C1["beam_search"]
    C --> C2["concurrency"]
    C --> C3["sequence_example_lib"]
    
    D --> D1["melody_pipelines"]
    D --> D2["drum_pipelines"]
    D --> D3["note_sequence_pipelines"]
    
    E --> E1["music_vae"]
    E --> E2["performance_rnn"]
    E --> E3["onsets_frames_transcription"]
    
    G --> G1["convert_dir_to_note_sequences.py"]
```

Key points about the code organization:
- The `music` module (now migrated to `note_seq`) contains the core music representation functionality
- `common` houses utility functions used throughout the codebase
- `pipelines` contains the data processing infrastructure
- `models` includes implementations of various music generation and transcription models
- `scripts` provides command-line tools for common operations
- `interfaces` contains tools for interfacing with external systems

Note: As indicated in the codebase, the `magenta.music` module is deprecated and has been moved to the `note_seq` package. Users should migrate to using the `note_seq` package directly.

Sources: [magenta/__init__.py:15-33](), [magenta/music/__init__.py:15-30]()

## Relationship Between Core Components

Understanding how the core components relate to each other is essential for developing with Magenta:

| Component | Purpose | Relation to Other Components |
|-----------|---------|------------------------------|
| NoteSequence | Fundamental data structure for representing music | Input to data pipelines; output from conversion scripts; used by models |
| Data Pipelines | Transform data for specific model requirements | Process NoteSequences for training models |
| Models | Generate or transcribe music | Consume processed NoteSequences; output new NoteSequences |
| Scripts | Command-line utilities for common tasks | Create NoteSequences; facilitate training and generation workflows |
| Interfaces | Connect Magenta with external systems | Allow models to interact with external hardware/software |

This integrated ecosystem allows Magenta to handle the complete machine learning music generation workflow from data preparation to model training and music generation.

Sources: [magenta/__init__.py:15-33](), [magenta/scripts/convert_dir_to_note_sequences.py:15-265]()

## Integration with TensorFlow

Magenta is built on TensorFlow, and this integration is evident throughout the framework:

- NoteSequences are typically stored in TFRecord format for efficient processing
- Models are implemented using TensorFlow's neural network primitives
- Data pipelines leverage TensorFlow's data processing capabilities
- The system is designed to work with both TensorFlow 1.x and 2.x (with compatibility layers)

Note that as of the current codebase, there are transition elements between TensorFlow 1.x and 2.x, with some components explicitly disabling v2 behavior. This reflects Magenta's evolution alongside TensorFlow.

Sources: [magenta/scripts/convert_dir_to_note_sequences.py:32-33](), [magenta/scripts/convert_dir_to_note_sequences_test.py:22-24]()

---

# Page: Note Sequences

# Note Sequences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magenta/__init__.py](magenta/__init__.py)
- [magenta/music/__init__.py](magenta/music/__init__.py)
- [magenta/scripts/convert_dir_to_note_sequences.py](magenta/scripts/convert_dir_to_note_sequences.py)
- [magenta/scripts/convert_dir_to_note_sequences_test.py](magenta/scripts/convert_dir_to_note_sequences_test.py)
- [magenta/testdata/example.mid](magenta/testdata/example.mid)

</details>



## Purpose and Overview

Note Sequences are the fundamental data structure for representing music in Magenta. They serve as a standardized internal representation for all musical data, enabling Magenta to work with various music formats through a common interface. Note Sequences are implemented as Protocol Buffer messages, providing a compact, efficient, and cross-platform way to store and manipulate musical information.

For information about processing Note Sequences into model-specific formats, see [Data Pipelines](#3.2).

Sources: [magenta/scripts/convert_dir_to_note_sequences.py:15-24]()

## Data Structure Overview

Note Sequences are designed to capture all essential musical information, including:

- Notes with pitch, velocity, start time, and end time
- Time signatures
- Key signatures
- Tempo changes
- Control changes
- Pitch bends
- Instrument information
- Section annotations
- Metadata (source file, collection, etc.)

Note Sequences act as the central data format that bridges various input formats (MIDI, MusicXML, ABC) and Magenta's machine learning models.

### Note Sequence in Magenta System Architecture

```mermaid
flowchart LR
    A["Input Files<br>MIDI, MusicXML, ABC"] --> B["convert_dir_to_note_sequences.py"]
    B --> C["NoteSequence Protos"]
    C --> D["TFRecord Files"]
    D --> E["Data Processing Pipelines"]
    E --> F["Model-Specific Formats"]
    F --> G["Music Generation Models"]
    G --> H["Generated NoteSequences"]
    H --> I["Output MIDI Files"]

    style C stroke-width:2px
    style H stroke-width:2px
```

Sources: [magenta/scripts/convert_dir_to_note_sequences.py](), [magenta/music/__init__.py]()

## Note Sequence Creation

Note Sequences can be created from various music file formats. Magenta provides utilities for converting:

- MIDI files (.mid, .midi)
- MusicXML files (.xml, .mxl)
- ABC notation files (.abc)

The primary tool for this conversion is the `convert_dir_to_note_sequences.py` script, which processes a directory of music files and outputs a TFRecord file containing the Note Sequences.

### Conversion Process

```mermaid
flowchart TD
    A["Input Directory"] --> B{"File Type?"}
    B -->|".mid/.midi"| C["midi_io.midi_to_sequence_proto()"]
    B -->|".xml/.mxl"| D["musicxml_reader.musicxml_file_to_sequence_proto()"]
    B -->|".abc"| E["abc_parser.parse_abc_tunebook()"]
    B -->|"Other"| F["Skip file"]
    
    C & D & E --> G["Add metadata<br>(id, collection_name, filename)"]
    G --> H["Write to TFRecord"]
    F --> I["Warning: No converter found"]
```

Sources: [magenta/scripts/convert_dir_to_note_sequences.py:67-126](), [magenta/scripts/convert_dir_to_note_sequences.py:128-217]()

## Note Sequence ID Generation

Each Note Sequence is assigned a unique ID to identify it within the Magenta system. The ID follows the format `/id/<type>/<collection name>/<hash>`, where:

- `<type>` is the source file type (e.g., "midi", "musicxml", "abc")
- `<collection name>` is typically the base name of the root directory
- `<hash>` is a SHA-1 hash of the filename

```mermaid
flowchart LR
    A["Filename<br>(relative path)"] --> B["SHA-1 Hash"]
    C["Collection Name"] --> D["ID Generation"]
    E["Source Type<br>(midi, musicxml, abc)"] --> D
    B --> D
    D --> F["Note Sequence ID<br>/id/&lt;type&gt;/&lt;collection&gt;/&lt;hash&gt;"]
```

Sources: [magenta/scripts/convert_dir_to_note_sequences.py:48-64]()

## Command-Line Interface

The `convert_dir_to_note_sequences.py` script provides a command-line interface for converting directories of music files to Note Sequence TFRecord files:

```
python magenta/scripts/convert_dir_to_note_sequences.py \
  --input_dir=/path/to/input/dir \
  --output_file=/path/to/tfrecord/file \
  --recursive=True \
  --log=INFO
```

Arguments:
- `--input_dir`: Directory containing music files to convert
- `--output_file`: Path to the output TFRecord file
- `--recursive`: Whether to recursively process subdirectories (default: False)
- `--log`: Logging level (DEBUG, INFO, WARN, ERROR, or FATAL)

Sources: [magenta/scripts/convert_dir_to_note_sequences.py:15-24](), [magenta/scripts/convert_dir_to_note_sequences.py:34-45]()

## Note Sequence Usage in Magenta Models

Note Sequences serve as the standard input format for Magenta's music generation and transcription models. The typical workflow is:

1. Convert music files to Note Sequences
2. Process Note Sequences into model-specific formats
3. Train models on the processed data
4. Generate new music as Note Sequences
5. Convert generated Note Sequences back to MIDI or other formats

```mermaid
flowchart TD
    subgraph "Data Preparation"
        A["Music Files<br>(MIDI, MusicXML, ABC)"] --> B["Note Sequences"]
        B --> C["Model-Specific Data Formats"]
    end
    
    subgraph "Model Training"
        C --> D["Training Pipelines"]
        D --> E["Trained Models"]
    end
    
    subgraph "Music Generation"
        E --> F["Generation/Inference"]
        F --> G["Generated Note Sequences"]
        G --> H["Output MIDI Files"]
    end
```

Sources: [magenta/scripts/convert_dir_to_note_sequences.py]()

## Package Migration Note

Important: The Note Sequence functionality has moved from `magenta.music` to the separate `note_seq` package. The original code in `magenta.music` is now deprecated and simply imports from `note_seq`.

For new projects, use the `note_seq` package directly:

```python
# Old way (deprecated)
from magenta.music import midi_io, sequences_lib

# New way
from note_seq import midi_io, sequences_lib
```

Sources: [magenta/music/__init__.py:15-31]()

## Common Operations with Note Sequences

The `note_seq` package provides various utilities for working with Note Sequences:

| Operation | Description |
|-----------|-------------|
| Convert MIDI to Note Sequence | `midi_io.midi_to_sequence_proto()` |
| Convert MusicXML to Note Sequence | `musicxml_reader.musicxml_file_to_sequence_proto()` |
| Convert ABC to Note Sequence | `abc_parser.parse_abc_tunebook()` |
| Extract Melody | Extracts monophonic melody from a Note Sequence |
| Extract Drums | Extracts drum patterns from a Note Sequence |
| Extract Performance | Converts Note Sequence to a performance encoding |
| Quantize Note Sequence | Aligns notes to discrete time steps |
| Transpose Note Sequence | Changes the key of a Note Sequence |
| Split Note Sequence | Divides a Note Sequence into smaller segments |

Sources: [magenta/music/__init__.py](), [magenta/scripts/convert_dir_to_note_sequences.py]()

## Testing Note Sequence Conversion

Magenta includes tests to verify the correct conversion of music files to Note Sequences. These tests check that:

1. The correct files are processed
2. Note Sequence IDs are generated properly
3. Metadata (collection name, filename) is set correctly
4. Musical content (notes) is present in the resulting Note Sequences

Sources: [magenta/scripts/convert_dir_to_note_sequences_test.py:15-105]()

## Note Sequence in the Data Processing Pipeline

Note Sequences form the beginning of Magenta's data processing pipeline. After creation, they typically go through model-specific preprocessing before being used for training:

```mermaid
flowchart LR
    A["MIDI Files"] -->|"midi_io.midi_to_sequence_proto()"| B["Note Sequence"]
    C["MusicXML Files"] -->|"musicxml_reader.musicxml_file_to_sequence_proto()"| B
    D["ABC Files"] -->|"abc_parser.parse_abc_tunebook()"| B
    
    B -->|"TFRecord Format"| E["Serialized Note Sequences"]
    E --> F["Data Pipelines"]
    
    F -->|"Model-Specific Processing"| G["Training Examples"]
    G --> H["Model Training"]
```

Sources: [magenta/scripts/convert_dir_to_note_sequences.py](), [magenta/__init__.py:15-33]()

---

# Page: Data Pipelines

# Data Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magenta/__init__.py](magenta/__init__.py)
- [magenta/pipelines/README.md](magenta/pipelines/README.md)
- [magenta/pipelines/pipelines_common.py](magenta/pipelines/pipelines_common.py)
- [magenta/pipelines/pipelines_common_test.py](magenta/pipelines/pipelines_common_test.py)
- [magenta/scripts/convert_dir_to_note_sequences.py](magenta/scripts/convert_dir_to_note_sequences.py)
- [magenta/scripts/convert_dir_to_note_sequences_test.py](magenta/scripts/convert_dir_to_note_sequences_test.py)

</details>



## Purpose and Scope

This document describes the data processing pipeline architecture in Magenta, which forms the foundation for preparing music and art data for training machine learning models. Data pipelines in Magenta are responsible for converting raw input data (such as MIDI files) into structured formats suitable for model training, including conversion to NoteSequences, dataset partitioning, and specialized transformations for specific model types.

For information about the fundamental NoteSequence data structure that flows through these pipelines, see [Note Sequences](#3.1).

## Core Pipeline Concept

At the heart of Magenta's data processing is the `Pipeline` abstract class, which defines a standard interface for data transformation modules. Each pipeline takes an input of a specific type and produces one or more outputs of a defined type.

```mermaid
classDiagram
    class "Pipeline" {
        +input_type
        +output_type
        +name
        +transform(input_object)
        +get_stats()
    }
    
    class "RandomPartition" {
        +partition_names
        +cumulative_density
        +rand_func
        +transform(input_object)
    }
    
    "Pipeline" <|-- "RandomPartition"
```

Sources: [magenta/pipelines/pipelines_common.py:26-62](magenta/pipelines/pipelines_common.py:26-62), [magenta/pipelines/README.md:15-28](magenta/pipelines/README.md:15-28)

Key properties of a Pipeline include:

- `input_type`: The expected type of input data
- `output_type`: The type of output data produced
- `name`: A unique identifier used for organizing statistics
- `transform()`: Method that performs the actual data transformation
- `get_stats()`: Method that returns statistics about the transformation

Pipelines can be connected together to form complex data processing workflows, with the output of one pipeline feeding into another.

## Data Flow Architecture

The following diagram illustrates how data flows through Magenta's pipeline system, from raw input files to model-ready datasets:

```mermaid
flowchart TD
    A["Music Files<br>(MIDI/MusicXML/ABC)"] -->|"convert_dir_to_note_sequences"| B["NoteSequence<br>Protobuf"]
    B -->|"TFRecord Format"| C["NoteSequence<br>TFRecords"]
    C -->|"Preprocessing"| D["Model-Specific<br>Data Pipelines"]
    
    subgraph DataPipelines
        D --> E1["MelodyExtractor<br>Pipeline"]
        D --> E2["DrumExtractor<br>Pipeline"]
        D --> E3["ChordExtractor<br>Pipeline"]
        D --> E4["LeadSheetExtractor<br>Pipeline"]
    end
    
    subgraph Partitioning
        E1 & E2 & E3 & E4 --> F["RandomPartition<br>Pipeline"]
        F -->|"Training Set"| G1["Training Data"]
        F -->|"Validation Set"| G2["Validation Data"]
        F -->|"Test Set"| G3["Test Data"]
    end
    
    G1 & G2 & G3 --> H["Model Training"]
```

Sources: [magenta/scripts/convert_dir_to_note_sequences.py:15-236](magenta/scripts/convert_dir_to_note_sequences.py:15-236), [magenta/pipelines/pipelines_common.py:26-62](magenta/pipelines/pipelines_common.py:26-62), [magenta/__init__.py:24-32](magenta/__init__.py:24-32)

## Converting Music Files to NoteSequences

The first step in most Magenta data workflows is converting raw music files into NoteSequence protocol buffers, which serve as the common intermediate representation.

### Conversion Process

The `convert_dir_to_note_sequences.py` script handles this conversion, supporting multiple music file formats:

```mermaid
flowchart LR
    A["Input Directory"] --> B["File Format Detection"]
    B --> C1["MIDI Converter"]
    B --> C2["MusicXML Converter"]
    B --> C3["ABC Converter"]
    C1 & C2 & C3 --> D["NoteSequence Creation"]
    D --> E["TFRecord Writer"]
    E --> F["Output TFRecord File"]
```

Sources: [magenta/scripts/convert_dir_to_note_sequences.py:128-217](magenta/scripts/convert_dir_to_note_sequences.py:128-217)

### Conversion Command

To convert a directory of music files to NoteSequences:

```
python magenta/scripts/convert_dir_to_note_sequences.py \
  --input_dir=/path/to/input/dir \
  --output_file=/path/to/tfrecord/file \
  --recursive=True
```

This command processes all supported music files (MIDI, MusicXML, and ABC) in the input directory and outputs a single TFRecord file containing serialized NoteSequence protocol buffers.

Sources: [magenta/scripts/convert_dir_to_note_sequences.py:15-24](magenta/scripts/convert_dir_to_note_sequences.py:15-24), [magenta/scripts/convert_dir_to_note_sequences.py:220-236](magenta/scripts/convert_dir_to_note_sequences.py:220-236)

## Common Pipeline Types

Magenta provides several pipeline implementations for common data processing tasks:

### RandomPartition Pipeline

The `RandomPartition` pipeline distributes input data into multiple output datasets based on specified probabilities, typically used to create training, validation, and test sets.

```mermaid
flowchart LR
    A["Input Data"] --> B["RandomPartition"]
    B -->|"partition_probabilities[0]"| C1["Training Set"]
    B -->|"partition_probabilities[1]"| C2["Validation Set"]
    B -->|"Remaining Probability"| C3["Test Set"]
```

Sources: [magenta/pipelines/pipelines_common.py:26-62](magenta/pipelines/pipelines_common.py:26-62)

### NoteSequence Pipelines

Specialized pipelines for processing NoteSequences into various formats:

| Pipeline Type | Input | Output | Purpose |
|---------------|-------|--------|---------|
| Quantizer | NoteSequence | Quantized NoteSequence | Aligns notes to a discrete time grid |
| Melody Extractor | Quantized NoteSequence | Melody | Extracts monophonic melodies |
| Drum Extractor | Quantized NoteSequence | Drum Sequence | Extracts drum patterns |
| Chord Extractor | Quantized NoteSequence | Chord Sequence | Extracts chord progressions |
| Lead Sheet Extractor | Quantized NoteSequence | Lead Sheet | Extracts melody and chord combinations |

Sources: [magenta/__init__.py:24-32](magenta/__init__.py:24-32), [magenta/pipelines/README.md:12](magenta/pipelines/README.md:12)

## Directed Acyclic Graph (DAG) Pipelines

For complex data processing workflows, Magenta provides the `DAGPipeline` which allows multiple pipelines to be connected in a directed acyclic graph.

```mermaid
flowchart TD
    A["Input<br>NoteSequence"] --> B["Quantizer"]
    B --> C["MelodyExtractor"]
    C --> D["EncoderPipeline"]
    D --> E["RandomPartition"]
    E -->|"training_melodies"| F1["Training Set"]
    E -->|"eval_melodies"| F2["Evaluation Set"]
```

Sources: [magenta/pipelines/README.md:143-177](magenta/pipelines/README.md:143-177)

The DAG is specified using a Python dictionary where each key-value pair represents a pipeline connection:

```
dag = {
    quantizer: DagInput(music_pb2.NoteSequence),
    melody_extractor: quantizer,
    encoder_pipeline: melody_extractor,
    partitioner: encoder_pipeline,
    DagOutput(): partitioner
}
```

Sources: [magenta/pipelines/README.md:166-171](magenta/pipelines/README.md:166-171)

## Pipeline Statistics

Pipelines can collect statistics during processing, which is useful for monitoring and debugging data transformations.

```mermaid
classDiagram
    class "Statistic" {
        +name
        +_merge_from()
        +copy()
        +_pretty_print()
    }
    
    class "Counter" {
        +count
        +increment()
    }
    
    class "Histogram" {
        +buckets
        +increment(value)
    }
    
    "Statistic" <|-- "Counter"
    "Statistic" <|-- "Histogram"
```

Sources: [magenta/pipelines/README.md:178-185](magenta/pipelines/README.md:178-185)

Statistics are particularly useful for:
- Counting how many examples were processed
- Tracking rejection rates for filtering pipelines
- Measuring distributions of important features
- Debugging pipeline failures

## Example Pipeline Workflow

Below is a complete example of a typical pipeline workflow in Magenta:

```mermaid
flowchart TD
    A["MIDI Files"] -->|"convert_dir_to_note_sequences"| B["TFRecord<br>NoteSequences"]
    
    subgraph "DAGPipeline"
        C["Quantizer"] --> D["MelodyExtractor"]
        D --> E["EncoderPipeline"]
        E --> F["RandomPartition"]
    end
    
    B --> C
    F -->|"training_data"| G1["Training TFRecord"]
    F -->|"eval_data"| G2["Evaluation TFRecord"]
    
    G1 --> H1["Model Training"]
    G2 --> H2["Model Evaluation"]
```

Sources: [magenta/pipelines/README.md:143-177](magenta/pipelines/README.md:143-177), [magenta/scripts/convert_dir_to_note_sequences.py:15-24](magenta/scripts/convert_dir_to_note_sequences.py:15-24)

This workflow illustrates how raw MIDI files are:
1. Converted to NoteSequences
2. Quantized to a consistent timing grid
3. Processed to extract melodies
4. Encoded into the format required by a specific model
5. Partitioned into training and evaluation datasets
6. Used for model training and evaluation

## Sequence Example Generation

The final step in most pipelines is generating `tf.train.SequenceExample` protocol buffers that TensorFlow models can consume:

```mermaid
flowchart LR
    A["Processed Data"] --> B["make_sequence_example"]
    B --> C["SequenceExample"]
    C -->|"write"| D["TFRecord Files"]
    D --> E["TensorFlow Input Pipeline"]
```

Sources: [magenta/pipelines/pipelines_common.py:64-88](magenta/pipelines/pipelines_common.py:64-88)

The `make_sequence_example` function packages inputs and labels into TensorFlow's SequenceExample format, which is optimized for sequence-based machine learning.

## Conclusion

Magenta's data pipeline architecture provides a flexible and extensible framework for processing music and artistic data. By composing pipelines together, developers can create custom data processing workflows for specific model requirements while reusing common components.

For guidance on using these processed datasets to train models, see [Music Generation Models](#4).

---

# Page: Music Generation Models

# Music Generation Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magenta/models/arbitrary_image_stylization/README.md](magenta/models/arbitrary_image_stylization/README.md)
- [magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_build_mobilenet_model.py](magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_build_mobilenet_model.py)
- [magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_train_mobile.py](magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_train_mobile.py)
- [magenta/models/arbitrary_image_stylization/nza_model.py](magenta/models/arbitrary_image_stylization/nza_model.py)
- [magenta/models/image_stylization/README.md](magenta/models/image_stylization/README.md)
- [magenta/models/image_stylization/imagenet_data.py](magenta/models/image_stylization/imagenet_data.py)
- [magenta/models/nsynth/README.md](magenta/models/nsynth/README.md)
- [magenta/models/performance_rnn/README.md](magenta/models/performance_rnn/README.md)
- [magenta/models/rl_tuner/README.md](magenta/models/rl_tuner/README.md)
- [magenta/models/sketch_rnn/README.md](magenta/models/sketch_rnn/README.md)

</details>



This document provides an overview of the music generation models available in the Magenta system. It covers the various approaches to algorithmic music composition, including RNN-based models, latent space models, counterpoint models, and reinforcement learning models. For information about music transcription models, see [Music Transcription](#5).

## Overview of Music Generation Models

Magenta provides a diverse suite of generative models for music creation, each with different strengths and capabilities. These models can generate melodies, rhythms, multi-instrument compositions, and expressive performances.

```mermaid
flowchart TD
    A["Music Generation Models"] --> B["RNN-based Models"]
    A --> C["Latent Space Models"]
    A --> D["Counterpoint Models"]
    A --> E["Performance Models"]
    A --> F["Reinforcement Learning Models"]
    A --> G["Audio Synthesis Models"]

    B --> B1["Melody RNN"]
    B --> B2["Drums RNN"]
    B --> B3["Improv RNN"]
    B --> B4["Polyphony RNN"]
    
    C --> C1["MusicVAE"]
    
    D --> D1["Coconet"]
    
    E --> E1["Performance RNN"]
    E --> E2["Piano Genie"]
    
    F --> F1["RL Tuner"]
    
    G --> G1["NSynth"]
```

Sources: High-level system diagrams provided

## Data Flow Architecture

Before diving into specific models, it's important to understand the common data flow architecture used by all music generation models in Magenta:

```mermaid
flowchart LR
    A["Input Data<br>(MIDI/Audio)"] --> B["NoteSequence<br>Conversion"]
    B --> C["Model-Specific<br>Data Processing"]
    C --> D["Training Pipeline"]
    D --> E["Trained Model"]
    E --> F["Generation"]
    F --> G["Output Music<br>(MIDI/Audio)"]
    
    subgraph InputProcessing["Input Processing"]
    A
    B
    end
    
    subgraph ModelTraining["Model Training"]
    C
    D
    E
    end
    
    subgraph Application["Music Generation"]
    F
    G
    end
```

Sources: System diagrams provided

All models in Magenta work with a common data representation called `NoteSequence`, which is a protocol buffer used to store musical information. For more details on this fundamental data structure, see [Note Sequences](#3.1).

## RNN-based Models

### Performance RNN

Performance RNN generates polyphonic performances with dynamic expression and realistic timing. Unlike models that use fixed grid timing, Performance RNN can create music with natural, expressive timing and dynamics.

```mermaid
flowchart TD
    A["MIDI Performance"] --> B["Event Sequence Encoding"]
    B --> C["Performance RNN Model"]
    C --> D["Generated Event Sequence"]
    D --> E["Output MIDI Performance"]
    
    subgraph EventEncoding["Event Types"]
    F["NOTE_ON(pitch)"]
    G["NOTE_OFF(pitch)"]
    H["TIME_SHIFT(amount)"]
    I["VELOCITY(value)"]
    end
```

The model represents music using four types of events:
- `NOTE_ON(pitch)`: Start a note at the specified pitch
- `NOTE_OFF(pitch)`: End a note at the specified pitch
- `TIME_SHIFT(amount)`: Advance time by increments of 10ms (up to 1 second)
- `VELOCITY(value)`: Set the velocity for subsequent note-on events

This representation allows for more natural timing and dynamics compared to grid-based approaches. The model is implemented as an RNN that predicts the next event in a sequence.

#### Pre-trained Models

Performance RNN offers several pre-trained models:
- `performance`: Basic model with expressive timing
- `performance_with_dynamics`: Includes velocity changes in 32 bins
- `performance_with_dynamics_and_modulo_encoding`: Uses alternate circular encoding
- `density_conditioned_performance_with_dynamics`: Conditional model based on note density
- `pitch_conditioned_performance_with_dynamics`: Conditional model based on pitch class
- `multiconditioned_performance_with_dynamics`: Conditional model based on multiple factors

#### Usage Example

```bash
performance_rnn_generate \
  --config=performance_with_dynamics \
  --bundle_file=/path/to/performance_with_dynamics.mag \
  --output_dir=/tmp/performance_rnn/generated \
  --num_outputs=10 \
  --num_steps=3000 \
  --primer_melody="[60,62,64,65,67,69,71,72]"
```

Sources: [magenta/models/performance_rnn/README.md:1-151]()

### Other RNN Models

Magenta provides several other RNN-based models for specific musical tasks:

- **Melody RNN**: Generates monophonic melodies
- **Drums RNN**: Specializes in percussion patterns
- **Improv RNN**: Creates melodies that can respond to existing chord progressions
- **Polyphony RNN**: Generates polyphonic music with multiple simultaneous notes

Each of these models uses a similar RNN architecture but with specialized data representations and training objectives tailored to their specific musical domains.

Sources: System diagrams provided

## Latent Space Models

### MusicVAE

MusicVAE (Music Variational Autoencoder) learns a latent space representation of musical sequences, enabling powerful operations like interpolation, sampling, and attribute manipulation.

```mermaid
flowchart TD
    A["Input NoteSequence"] --> B["Encoder Network"]
    B --> C["Latent Vector z"]
    C --> D["Decoder Network"]
    D --> E["Output NoteSequence"]
    
    subgraph EncoderTypes["Encoder Architectures"]
    B1["Bidirectional LSTM Encoder"]
    B2["Hierarchical LSTM Encoder"]
    end
    
    subgraph DecoderTypes["Decoder Architectures"]
    D1["Categorical LSTM Decoder"]
    D2["Hierarchical LSTM Decoder"]
    end
    
    F["Optional Conditioning"] -.-> D
```

MusicVAE employs a sequence-to-sequence variational autoencoder architecture:
- The encoder converts musical sequences into a latent representation
- The latent space allows for smooth interpolation between different musical ideas
- The decoder reconstructs musical sequences from the latent representation

The model supports various configurations for different musical tasks (melodies, drum patterns, multi-instrument sequences) and can be conditioned on additional inputs.

Sources: System diagrams provided

## Counterpoint Models

### Coconet

Coconet is designed for counterpoint composition and harmonization. It can fill in missing parts of polyphonic music and harmonize melodies according to Bach-style counterpoint rules.

Unlike autoregressive models that generate music sequentially, Coconet uses a unique approach where it can generate any subset of voices given any other subset. This makes it particularly well-suited for tasks like "Bach-style" harmonization and counterpoint completion.

Sources: System diagrams provided

## Reinforcement Learning Models

### RL Tuner

RL Tuner enhances a recurrent neural network with reinforcement learning to create melodies that follow music theory rules.

```mermaid
flowchart TD
    A["Note RNN<br>(Trained on Data)"] --> B["RLTuner (DQN)"]
    
    subgraph RLComponents["RL Tuner Components"]
    C["Q-network<br>(initialized from Note RNN)"]
    D["Target-Q-network<br>(initialized from Note RNN)"]
    E["Reward RNN<br>(fixed Note RNN)"]
    F["Music Theory<br>Reward Functions"]
    end
    
    B --> G["Generated Melody"]
    
    C --> B
    D --> B
    E --> B
    F --> B
```

The RLTuner architecture combines:
1. A pre-trained RNN that has learned how to generate melodies from data
2. A Deep Q-Network (DQN) that learns to modify the RNN's output to satisfy music theory constraints
3. Music theory reward functions that encourage musical coherence, harmony, and structure

The system loads three copies of a Note RNN:
- Two for initializing the Q-network and Target-Q-network in the DQN algorithm
- One fixed copy (Reward RNN) to provide the data-learned probabilities as part of the reward function

This combination allows the model to maintain what it learned from data while encouraging adherence to music theory rules.

Sources: [magenta/models/rl_tuner/README.md:1-114]()

## Audio Synthesis Models

### NSynth

NSynth uses a WaveNet-based autoencoder to create new sounds at the audio waveform level, rather than working with MIDI or note data.

```mermaid
flowchart LR
    A["Audio Waveform"] --> B["WaveNet Encoder"]
    B --> C["Temporal Embeddings"]
    C --> D["WaveNet Decoder"]
    D --> E["Synthesized Audio"]
```

NSynth learns to encode and reconstruct audio samples, creating a latent space of timbres that can be manipulated and interpolated. The model works with raw audio data rather than symbolic representations like MIDI.

Two versions of the model are available:
- A baseline spectral autoencoder using spectrograms with FFT size 1024 and hop size 256
- A WaveNet autoencoder that trains on mu-law encoded waveform chunks

Sources: [magenta/models/nsynth/README.md:1-130]()

## Training and Using Music Generation Models

All Magenta music generation models follow a similar workflow:

1. **Data Preparation**: Convert MIDI or audio files to NoteSequences and preprocess for the specific model
2. **Training**: Train the model on prepared data
3. **Generation**: Use the trained model to generate new music

### Data Preparation

The first step is to convert music files into NoteSequences:

```bash
convert_dir_to_note_sequences \
  --input_dir=/path/to/midi/files \
  --output_file=/path/to/output/notesequences.tfrecord
```

Then, process the NoteSequences into model-specific training examples:

```bash
<model_name>_create_dataset \
  --config=<config> \
  --input=/path/to/notesequences.tfrecord \
  --output_dir=/path/to/sequence_examples \
  --eval_ratio=0.10
```

### Training

Train the model on the prepared data:

```bash
<model_name>_train \
  --config=<config> \
  --run_dir=/path/to/logdir \
  --sequence_example_file=/path/to/training_examples.tfrecord
```

### Generation

Generate music with the trained model:

```bash
<model_name>_generate \
  --config=<config> \
  --run_dir=/path/to/logdir/run1 \
  --output_dir=/path/to/generated \
  --num_outputs=10 \
  --primer_melody="[60,62,64]"
```

Most models also provide pre-trained checkpoints so you can start generating music immediately without training your own model.

Sources: [magenta/models/performance_rnn/README.md:76-151]()

## Model Comparison

The following table summarizes the key differences between Magenta's music generation models:

| Model | Music Representation | Architecture | Strengths | Use Cases |
|-------|---------------------|--------------|-----------|-----------|
| Performance RNN | Event sequences (note on/off, time shift, velocity) | RNN | Expressive timing and dynamics | Solo piano performances |
| Melody RNN | Quantized note events | RNN | Simple melodic generation | Lead melody creation |
| Drums RNN | Drum hit events | RNN | Rhythm pattern generation | Drum track creation |
| MusicVAE | Varies by configuration | Seq2Seq VAE | Interpolation, sampling, structure | Multi-bar melodies, bass lines, drum patterns |
| Coconet | Counterpoint grid | CNN | Harmonization, voice completion | Bach-style composition, harmonizing melodies |
| RL Tuner | Note events | RNN + DQN | Music theory rule adherence | Theory-compliant melodies |
| NSynth | Raw audio waveforms | WaveNet autoencoder | Timbre synthesis and interpolation | Creating new instrument sounds |

Sources: All README files and system diagrams

## Conclusion

Magenta provides a diverse ecosystem of music generation models, each with different capabilities and suitable for different creative applications. These models can be used individually or combined to create complex musical systems. The common data formats and processing pipelines make it possible to chain models together or create hybrid systems that leverage multiple models' strengths.

For information about how these music generation models fit into the larger Magenta system, see [Overview](#1). For details on the foundational data structures used by these models, see [Note Sequences](#3.1).

---

# Page: MusicVAE

# MusicVAE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magenta/models/music_vae/base_model.py](magenta/models/music_vae/base_model.py)
- [magenta/models/music_vae/configs.py](magenta/models/music_vae/configs.py)
- [magenta/models/music_vae/data.py](magenta/models/music_vae/data.py)
- [magenta/models/music_vae/data_hierarchical.py](magenta/models/music_vae/data_hierarchical.py)
- [magenta/models/music_vae/data_test.py](magenta/models/music_vae/data_test.py)
- [magenta/models/music_vae/js/README.md](magenta/models/music_vae/js/README.md)
- [magenta/models/music_vae/lstm_models.py](magenta/models/music_vae/lstm_models.py)
- [magenta/models/music_vae/lstm_utils.py](magenta/models/music_vae/lstm_utils.py)
- [magenta/models/music_vae/music_vae_train.py](magenta/models/music_vae/music_vae_train.py)
- [magenta/models/music_vae/trained_model.py](magenta/models/music_vae/trained_model.py)

</details>



## Purpose and Scope

This document provides a detailed overview of the MusicVAE (Music Variational Autoencoder) system within the Magenta library. MusicVAE is a machine learning model that learns latent spaces of musical sequences, enabling the generation of new musical content, interpolation between sequences, and other creative applications. This page covers the model architecture, components, configurations, and usage patterns.

For general information on music generation in Magenta, see other models like [Performance RNN](#4.2) or [RNN-based Models](#4.3). For specific information on training neural networks for audio synthesis, see [NSynth](#4.6).

## Architecture Overview

MusicVAE implements a hierarchical recurrent variational autoencoder that learns to encode and decode sequential musical data. The architecture consists of an encoder that compresses music into a latent vector, and a decoder that reconstructs music from this latent representation.

```mermaid
flowchart TD
    A["Musical Input<br>(NoteSequence)"] --> B["Encoder"]
    B --> C["Latent Vector (z)"]
    C --> D["Decoder"]
    D --> E["Generated Music<br>(NoteSequence)"]
    
    subgraph "Base Model"
    F["BaseEncoder"] --- G["BaseDecoder"]
    end
    
    subgraph "LSTM Implementations"
    H["LstmEncoder<br>BidirectionalLstmEncoder<br>HierarchicalLstmEncoder"] --- I["CategoricalLstmDecoder<br>MultiOutCategoricalLstmDecoder<br>HierarchicalLstmDecoder"]
    end
    
    subgraph "Data Processing"
    J["NoteSequenceConverter<br>(Input Processing)"] --- K["Data Converters<br>(Output Generation)"]
    end
```

Sources: [magenta/models/music_vae/base_model.py:126-169](), [magenta/models/music_vae/lstm_models.py:33-132](), [magenta/models/music_vae/lstm_models.py:208-267]()

## Core Components

### MusicVAE Base Class

The `MusicVAE` class is the central component that integrates encoders and decoders to form a complete model. It handles the encoding, latent space operations, and decoding processes.

```mermaid
classDiagram
    class MusicVAE {
        +BaseEncoder encoder
        +BaseDecoder decoder
        +HParams hparams
        +build(hparams, output_depth, is_training)
        +encode(sequence, sequence_length, control_sequence)
        +sample(n, max_length, z, c_input)
        +_compute_model_loss()
        +train()
        +eval()
    }
    
    class BaseEncoder {
        <<abstract>>
        +output_depth
        +build(hparams, is_training)
        +encode(sequence, sequence_length)
    }
    
    class BaseDecoder {
        <<abstract>>
        +build(hparams, output_depth, is_training)
        +reconstruction_loss(x_input, x_target, x_length, z, c_input)
        +sample(n, max_length, z, c_input)
    }
    
    MusicVAE o-- BaseEncoder
    MusicVAE o-- BaseDecoder
```

The MusicVAE model performs several key functions:

1. **Encoding**: Compressing input sequences into latent vectors
2. **Latent Manipulation**: Operations within the latent space
3. **Decoding**: Generating new sequences from latent vectors
4. **Training**: Computing loss and training the model
5. **Evaluation**: Evaluating model performance

Sources: [magenta/models/music_vae/base_model.py:126-349]()

### Encoding Process

During encoding, the input sequence is processed by the encoder to produce parameters for a multivariate normal distribution in the latent space.

```mermaid
flowchart LR
    A["Input Sequence"] --> B["Encoder"]
    B --> C["Encoder Output"]
    C --> D["FC Layer (μ)"]
    C --> E["FC Layer (σ)"]
    D --> F["Latent Distribution<br>MultivariateNormalDiag"]
    E --> F
    F --> G["Sample z"]
```

Sources: [magenta/models/music_vae/base_model.py:170-207]()

## Encoder Implementations

MusicVAE provides several encoder implementations for different types of musical data:

### LSTM Encoders

1. **LstmEncoder**: A unidirectional LSTM encoder that processes sequences sequentially.
2. **BidirectionalLstmEncoder**: A bidirectional LSTM encoder that processes sequences in both forward and backward directions, giving better representation of context.
3. **HierarchicalLstmEncoder**: Processes sequences at multiple time scales, allowing for better handling of long sequences.

```mermaid
flowchart TD
    subgraph "LstmEncoder"
        A1["Input Sequence"] --> B1["Unidirectional LSTM Cells"]
        B1 --> C1["Final State"]
    end
    
    subgraph "BidirectionalLstmEncoder"
        A2["Input Sequence"] --> B2["Forward LSTM Cells"]
        A2 --> C2["Backward LSTM Cells"]
        B2 --> D2["Concatenated States"]
        C2 --> D2
    end
    
    subgraph "HierarchicalLstmEncoder"
        A3["Input Sequence"] --> B3["Split into Segments"]
        B3 --> C3["Process Each Segment<br>(Level 1)"]
        C3 --> D3["Process Segment Embeddings<br>(Level 2)"]
        D3 --> E3["Final Embedding"]
    end
```

The hierarchical encoder is particularly important for longer sequences, as it breaks the sequence into manageable chunks and processes them hierarchically.

Sources: [magenta/models/music_vae/lstm_models.py:33-202]()

## Decoder Implementations

MusicVAE provides several decoder implementations that mirror the encoder types:

### LSTM Decoders

1. **BaseLstmDecoder**: Abstract base class for LSTM decoders.
2. **CategoricalLstmDecoder**: Decoder for categorical outputs (like notes or events).
3. **MultiOutCategoricalLstmDecoder**: Decoder for multiple categorical outputs (e.g., melody, bass, and drums).
4. **HierarchicalLstmDecoder**: Hierarchical decoder for handling long sequences by dividing the generation process into levels.

```mermaid
flowchart TD
    subgraph "CategoricalLstmDecoder"
        A1["Latent Vector"] --> B1["Initial LSTM State"]
        B1 --> C1["LSTM Cells"]
        C1 --> D1["Categorical Outputs"]
    end
    
    subgraph "HierarchicalLstmDecoder"
        A2["Latent Vector"] --> B2["High-level LSTM<br>(Bar-level)"]
        B2 --> C2["Low-level LSTM<br>(Note-level)"]
        C2 --> D2["Categorical Outputs"]
    end
    
    subgraph "MultiOutCategoricalLstmDecoder"
        A3["Latent Vector"] --> B3["LSTM Cells"]
        B3 --> C3["Split Outputs"]
        C3 --> D3["Multiple Categorical<br>Distributions"]
    end
```

The hierarchical decoder is particularly useful for longer sequences (like 16-bar melodies), while the multi-output decoder is designed for polyphonic music with multiple instruments (like trios).

Sources: [magenta/models/music_vae/lstm_models.py:208-773]()

## Data Handling

### NoteSequence Representation

MusicVAE uses the NoteSequence protocol buffer as its primary data representation, which is a standardized format for musical data in Magenta.

### Data Converters

Data converters transform NoteSequences to and from the tensor formats required by the model. Different converters exist for different types of musical data:

```mermaid
flowchart TD
    A["NoteSequence"] --> B["BaseNoteSequenceConverter"]
    B --> C1["OneHotMelodyConverter"]
    B --> C2["DrumsConverter"]
    B --> C3["TrioConverter"]
    B --> C4["BaseHierarchicalNoteSequenceConverter"]
    C4 --> C5["MultiInstrumentPerformanceConverter"]
    
    C1 --> D1["Melody Tensors"]
    C2 --> D2["Drum Tensors"]
    C3 --> D3["Multi-instrument Tensors"]
    C5 --> D4["Hierarchical Performance Tensors"]
```

The converters handle tasks such as:
- Quantizing notes to a grid
- Extracting specific instruments or parts
- Converting to one-hot or other tensor representations
- Handling conditioning signals like chords

Sources: [magenta/models/music_vae/data.py:214-763](), [magenta/models/music_vae/data_hierarchical.py:244-601]()

## Model Configurations

MusicVAE provides numerous pre-configured models for different musical applications:

| Configuration | Description | Sequence Length | Applications |
|--------------|-------------|-----------------|--------------|
| `cat-mel_2bar_small` | 2-bar melody model with small architecture | 32 steps | Short melodies |
| `cat-mel_2bar_big` | 2-bar melody model with larger architecture | 32 steps | Short melodies |
| `hierdec-mel_16bar` | 16-bar melody model with hierarchical decoder | 256 steps | Longer melodies |
| `hier-mel_16bar` | 16-bar melody model with hierarchical encoder and decoder | 256 steps | Longer melodies |
| `cat-drums_2bar_small` | 2-bar drum model | 32 steps | Drum patterns |
| `nade-drums_2bar_full` | 2-bar drum model with NADE decoder | 32 steps | Expressive drums |
| `hier-trio_16bar` | 16-bar trio model (melody, bass, drums) | 256 steps | Full arrangements |
| `hier-multiperf_vel_1bar_big` | Multi-instrument performance model | 512 steps | Complex performances |

These configurations specify the model architecture, hyperparameters, and data converters to use for different musical tasks.

Sources: [magenta/models/music_vae/configs.py:50-644]()

## Training

Training a MusicVAE model involves:

1. Selecting a configuration
2. Preparing training data
3. Running the training script

```mermaid
flowchart LR
    A["Input Data<br>(NoteSequences)"] --> B["Data Converter"]
    B --> C["Training Pipeline"]
    C --> D["Model Training"]
    D --> E["Checkpoints"]
    
    subgraph "Training Process"
    F["Encoder"] --> G["Latent Space"]
    G --> H["Decoder"]
    H --> I["Reconstruction Loss"]
    G --> J["KL Divergence"]
    I --> K["Total Loss"]
    J --> K
    end
```

The training process optimizes both reconstruction loss (how well the decoder reconstructs the input) and KL divergence (how close the latent distribution is to a standard normal distribution). A beta parameter balances these two objectives.

Sources: [magenta/models/music_vae/music_vae_train.py:136-211](), [magenta/models/music_vae/base_model.py:209-304]()

## Inference and Generation

The `TrainedModel` class provides an interface for using trained MusicVAE models for various tasks:

```mermaid
flowchart TD
    A["TrainedModel"] --> B1["sample()"]
    A --> B2["encode()"]
    A --> B3["decode()"]
    A --> B4["interpolate()"]
    
    B1 --> C1["Generate New Sequences"]
    B2 --> C2["Encode Existing Sequences<br>to Latent Vectors"]
    B3 --> C3["Decode Latent Vectors<br>to Sequences"]
    B4 --> C4["Interpolate Between<br>Existing Sequences"]
```

Key capabilities include:

1. **Sampling**: Generating new musical sequences from random latent vectors
2. **Encoding**: Converting existing music into latent representations
3. **Decoding**: Generating music from specific latent vectors
4. **Interpolation**: Creating smooth transitions between pieces of music

Sources: [magenta/models/music_vae/trained_model.py:34-391]()

## Applications

MusicVAE can be used for various creative applications:

1. **Generation**: Creating new musical content in various styles
2. **Interpolation**: Smoothly transitioning between different musical sequences
3. **Attribute Manipulation**: Adjusting specific musical attributes in the latent space
4. **Style Transfer**: Applying the style of one piece to the content of another
5. **Accompaniment Generation**: Creating accompaniments for existing melodies
6. **Drum Pattern Generation**: Creating varied drum patterns

The hierarchical structure enables MusicVAE to handle long-term structure in music, making it particularly useful for generating coherent, long musical sequences.

Sources: [magenta/models/music_vae/configs.py:50-644]()

## Usage Example

A typical workflow for using MusicVAE involves:

1. Choose a configuration based on your musical task
2. Load a trained model
3. Generate samples, encode existing music, or interpolate between pieces

For example, to generate new melodies with a trained 16-bar melody model:

```python
from magenta.models.music_vae import configs
from magenta.models.music_vae.trained_model import TrainedModel

# Load a specific configuration
config = configs.CONFIG_MAP['hierdec-mel_16bar']

# Create the model
model = TrainedModel(
    config=config,
    batch_size=4,
    checkpoint_dir_or_path='/path/to/checkpoint'
)

# Generate 4 samples
samples = model.sample(n=4, length=256, temperature=0.5)
```

Sources: [magenta/models/music_vae/trained_model.py:135-188]()

---

# Page: Performance RNN

# Performance RNN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magenta/models/arbitrary_image_stylization/README.md](magenta/models/arbitrary_image_stylization/README.md)
- [magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_build_mobilenet_model.py](magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_build_mobilenet_model.py)
- [magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_train_mobile.py](magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_train_mobile.py)
- [magenta/models/arbitrary_image_stylization/nza_model.py](magenta/models/arbitrary_image_stylization/nza_model.py)
- [magenta/models/image_stylization/README.md](magenta/models/image_stylization/README.md)
- [magenta/models/image_stylization/imagenet_data.py](magenta/models/image_stylization/imagenet_data.py)
- [magenta/models/nsynth/README.md](magenta/models/nsynth/README.md)
- [magenta/models/performance_rnn/README.md](magenta/models/performance_rnn/README.md)
- [magenta/models/performance_rnn/performance_model.py](magenta/models/performance_rnn/performance_model.py)
- [magenta/models/performance_rnn/performance_rnn_create_dataset.py](magenta/models/performance_rnn/performance_rnn_create_dataset.py)
- [magenta/models/performance_rnn/performance_rnn_create_dataset_test.py](magenta/models/performance_rnn/performance_rnn_create_dataset_test.py)
- [magenta/models/performance_rnn/performance_rnn_generate.py](magenta/models/performance_rnn/performance_rnn_generate.py)
- [magenta/models/performance_rnn/performance_sequence_generator.py](magenta/models/performance_rnn/performance_sequence_generator.py)
- [magenta/models/rl_tuner/README.md](magenta/models/rl_tuner/README.md)
- [magenta/models/sketch_rnn/README.md](magenta/models/sketch_rnn/README.md)

</details>



Performance RNN is a recurrent neural network model for generating expressive piano performances with realistic timing and dynamics. Unlike other music generation models that use quantized time and fixed dynamics, Performance RNN captures the nuances of human performance by modeling precise timings and velocity variations.

## Overview

Performance RNN represents music in a format similar to MIDI, using a sequence of note-on, note-off, time-shift, and velocity events. This enables the model to generate more natural-sounding performances with expressive timing and dynamics compared to models that:
- Use a fixed metrical grid with quantized timing
- Don't handle note velocity/intensity
- Don't model note durations explicitly

### Event Representation

Performance RNN uses the following event types:

| Event Type | Description | Value Range |
|------------|-------------|-------------|
| NOTE_ON(pitch) | Start a note at specified pitch | MIDI pitches 0-127 |
| NOTE_OFF(pitch) | Stop a note at specified pitch | MIDI pitches 0-127 |
| TIME_SHIFT(amount) | Advance time by amount | 10ms increments, up to 1 second |
| VELOCITY(value) | Set current velocity for subsequent notes | Optional, can be quantized into fewer bins |

This representation allows the model to control the clock with fine-grained time-shift events that move forward at increments of 10ms, up to 1 second. All note-on and note-off events happen at the current time as determined by previous time-shift events.

Sources: [magenta/models/performance_rnn/README.md:3-14]()

## Architecture

Performance RNN follows a sequence-based RNN architecture that takes in a sequence of events and predicts the next event in the sequence.

```mermaid
flowchart TD
    subgraph "Performance RNN Core"
        I["Input Events"] --> E["Event Encoder"]
        E --> RNN["RNN Layers"]
        RNN --> D["Event Decoder"]
        D --> O["Output Event Probabilities"]
    end
    
    subgraph "Optional Conditioning"
        PC["Pitch Conditioning"] -.-> RNN
        DC["Density Conditioning"] -.-> RNN
    end
    
    P["Primer Sequence"] --> I
    O --> S["Sampling"]
    S --> G["Generated Performance"]
```

The core architecture typically consists of:
- 3 LSTM layers with 512 units each
- A one-hot encoding input representation
- A softmax output layer to predict the next event

The model can be configured in multiple ways, with different conditioning signals or encoding methods.

Sources: [magenta/models/performance_rnn/performance_model.py:32-106](), [magenta/models/performance_rnn/performance_model.py:186-339]()

### Model Configurations

Performance RNN comes in several configurations:

| Configuration | Description | Velocity Bins | Conditioning |
|---------------|-------------|--------------|--------------|
| performance | Basic Performance RNN | None | None |
| performance_with_dynamics | Includes velocity information | 32 | None |
| performance_with_dynamics_and_modulo_encoding | Uses modulo encoding for event values | 32 | None |
| density_conditioned_performance_with_dynamics | Note density conditioning | 32 | Note density |
| pitch_conditioned_performance_with_dynamics | Pitch histogram conditioning | 32 | Pitch classes |
| multiconditioned_performance_with_dynamics | Multiple conditioning signals | 32 | Density + Pitch |

Sources: [magenta/models/performance_rnn/README.md:35-44](), [magenta/models/performance_rnn/performance_model.py:186-339]()

### Data Flow During Generation

```mermaid
flowchart LR
    subgraph "Input Preparation"
        P["Primer"] --> PS["Primer Sequence"]
        PS --> EX["Extract Performance"]
    end
    
    subgraph "RNN Generation"
        EX --> RM["Performance RNN Model"]
        RM --> G["Generated Events"]
    end
    
    subgraph "Post-Processing"
        G --> C["Convert to NoteSequence"]
        C --> M["Output MIDI"]
    end
    
    subgraph "Control Parameters"
        T["Temperature"] --> RM
        B["Beam Size"] --> RM
        CD["Conditioning Values"] -.-> RM
    end
```

Sources: [magenta/models/performance_rnn/performance_sequence_generator.py:39-255](), [magenta/models/performance_rnn/performance_rnn_generate.py:15-254]()

## Training

Training Performance RNN involves:

1. Converting MIDI or MusicXML files to NoteSequences
2. Extracting performances from these NoteSequences 
3. Creating SequenceExamples for training
4. Training the RNN model on these examples

```mermaid
flowchart LR
    M["MIDI/MusicXML Files"] --> N["NoteSequences"]
    N --> E["Extract Performances"]
    E --> S["SequenceExamples"]
    S --> T["Training"]
    T --> C["Checkpoint"]
    
    subgraph "Training Process"
        T
        A["Augmentation"] --> T
        L["Loss Function"] --> T
    end
    
    C --> G["Generation"]
```

The training data processing pipeline supports data augmentation techniques:
- Random scaling of performance tempo
- Random dropping of points in a line stroke

Sources: [magenta/models/performance_rnn/README.md:80-88](), [magenta/models/performance_rnn/performance_rnn_create_dataset.py:15-74]()

## Generation

### Primer Options

Performance RNN can generate from various types of primers:

| Primer Type | Description | Command Line Flag |
|-------------|-------------|------------------|
| Primer Pitches | Starting chord with quarter note duration | `--primer_pitches="[60, 64, 67]"` |
| Primer Melody | Melody represented as a list of event values | `--primer_melody="[60, -2, 60, -2, 67, -2, 67, -2]"` |
| Primer MIDI | Path to a MIDI file containing a priming track | `--primer_midi=/path/to/midi` |
| No Primer | Start with silence | No flag needed |

Sources: [magenta/models/performance_rnn/README.md:65-72]()

### Generation Process

The generation process takes the primer and extends it using the RNN model:

1. Convert the primer to a performance representation
2. Use the RNN to predict next events
3. Sample from the output distribution (affected by temperature)
4. Append the sampled event to the sequence
5. Repeat until the desired length is reached
6. Convert the event sequence back to MIDI

The generation supports various parameters:
- Temperature controls randomness (higher = more random)
- Beam size for beam search
- Number of steps to generate
- Conditioning signals (for conditional models)

Sources: [magenta/models/performance_rnn/performance_rnn_generate.py:47-100](), [magenta/models/performance_rnn/performance_sequence_generator.py:88-254]()

## Usage Examples

### Generating a Performance

```bash
performance_rnn_generate \
  --config=performance_with_dynamics \
  --bundle_file=/path/to/performance_with_dynamics.mag \
  --output_dir=/tmp/performance_rnn/generated \
  --num_outputs=10 \
  --num_steps=3000 \
  --primer_melody="[60,62,64,65,67,69,71,72]"
```

This will generate a performance starting with an ascending C major scale.

### Training a Model

```bash
# First create the dataset:
performance_rnn_create_dataset \
  --config=performance_with_dynamics \
  --input=/path/to/notesequences.tfrecord \
  --output_dir=/tmp/performance_rnn/sequence_examples \
  --eval_ratio=0.10

# Then train the model:
performance_rnn_train \
  --config=performance_with_dynamics \
  --run_dir=/tmp/performance_rnn/logdir/run1 \
  --sequence_example_file=/tmp/performance_rnn/sequence_examples/training_performances.tfrecord
```

Sources: [magenta/models/performance_rnn/README.md:46-59](), [magenta/models/performance_rnn/README.md:90-109]()

## Conditional Generation

Performance RNN supports conditional generation with the appropriate model configurations:

### Note Density Conditioning

Controls the number of notes per second in the generated output:

```bash
performance_rnn_generate \
  --config=density_conditioned_performance_with_dynamics \
  --bundle_file=/path/to/density_conditioned_performance_with_dynamics.mag \
  --output_dir=/tmp/performance_rnn/generated \
  --num_outputs=10 \
  --notes_per_second=8.0 \
  --primer_melody="[60,62,64,65,67,69,71,72]"
```

### Pitch Class Conditioning

Controls the relative frequency of each pitch class (C, C#, D, etc.):

```bash
performance_rnn_generate \
  --config=pitch_conditioned_performance_with_dynamics \
  --bundle_file=/path/to/pitch_conditioned_performance_with_dynamics.mag \
  --output_dir=/tmp/performance_rnn/generated \
  --num_outputs=10 \
  --pitch_class_histogram="[2, 0, 1, 0, 1, 1, 0, 1, 0, 1, 0, 1]" \
  --primer_melody="[60,62,64,65,67,69,71,72]"
```

This would tend to generate music in C major scale, with twice as much C as any other note in the scale.

Sources: [magenta/models/performance_rnn/README.md:69-74](), [magenta/models/performance_rnn/performance_model.py:257-338]()

## Pre-trained Models

Several pre-trained models are available for immediate use:

| Model | Description |
|-------|-------------|
| performance | Basic model without velocity control |
| performance_with_dynamics | Includes velocity changes in 32 bins |
| performance_with_dynamics_and_modulo_encoding | Uses alternate encoding for event values |
| density_conditioned_performance_with_dynamics | Conditional on desired note density |
| pitch_conditioned_performance_with_dynamics | Conditional on desired pitch class distribution |
| multiconditioned_performance_with_dynamics | Conditional on both density and pitch distribution |

These models were trained on performances from the Yamaha e-Piano Competition.

Sources: [magenta/models/performance_rnn/README.md:35-44]()

## Web Interface

Performance RNN is available as a browser demo using TensorFlow.js, allowing real-time performance generation directly in the browser. This allows for experimentation with the model without requiring any local setup.

Sources: [magenta/models/performance_rnn/README.md:16-18]()

## Integration with Other Magenta Models

Performance RNN fits into the broader Magenta ecosystem and can be used alongside other models:

```mermaid
flowchart TD
    subgraph "Core Infrastructure"
        NS["NoteSequence Library"]
    end
    
    subgraph "Music Generation Models"
        PR["Performance RNN"] --> NS
        MV["MusicVAE"] --> NS
        MR["Melody RNN"] --> NS
        CO["Coconet"] --> NS
    end
    
    subgraph "Interfaces"
        NS --> MI["MIDI Interface"]
        PR --> WI["Web Interface"]
    end
```

Performance RNN uses the same NoteSequence representation as other Magenta models, allowing for interoperability between different components of the system.

Sources: [magenta/models/performance_rnn/README.md:1-170]()

---

# Page: RNN-based Models

# RNN-based Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magenta/common/sequence_example_lib.py](magenta/common/sequence_example_lib.py)
- [magenta/models/drums_rnn/drums_rnn_generate.py](magenta/models/drums_rnn/drums_rnn_generate.py)
- [magenta/models/drums_rnn/drums_rnn_model.py](magenta/models/drums_rnn/drums_rnn_model.py)
- [magenta/models/improv_rnn/improv_rnn_config_flags.py](magenta/models/improv_rnn/improv_rnn_config_flags.py)
- [magenta/models/improv_rnn/improv_rnn_generate.py](magenta/models/improv_rnn/improv_rnn_generate.py)
- [magenta/models/improv_rnn/improv_rnn_model.py](magenta/models/improv_rnn/improv_rnn_model.py)
- [magenta/models/melody_rnn/melody_rnn_generate.py](magenta/models/melody_rnn/melody_rnn_generate.py)
- [magenta/models/melody_rnn/melody_rnn_model.py](magenta/models/melody_rnn/melody_rnn_model.py)
- [magenta/models/performance_rnn/performance_rnn_train.py](magenta/models/performance_rnn/performance_rnn_train.py)
- [magenta/models/pianoroll_rnn_nade/pianoroll_rnn_nade_generate.py](magenta/models/pianoroll_rnn_nade/pianoroll_rnn_nade_generate.py)
- [magenta/models/pianoroll_rnn_nade/pianoroll_rnn_nade_graph.py](magenta/models/pianoroll_rnn_nade/pianoroll_rnn_nade_graph.py)
- [magenta/models/polyphony_rnn/polyphony_rnn_generate.py](magenta/models/polyphony_rnn/polyphony_rnn_generate.py)
- [magenta/models/shared/events_rnn_graph.py](magenta/models/shared/events_rnn_graph.py)
- [magenta/models/shared/events_rnn_graph_test.py](magenta/models/shared/events_rnn_graph_test.py)
- [magenta/models/shared/events_rnn_model.py](magenta/models/shared/events_rnn_model.py)
- [magenta/models/shared/events_rnn_train.py](magenta/models/shared/events_rnn_train.py)

</details>



This page describes the various recurrent neural network (RNN) based models for music generation in Magenta. These models form a significant portion of Magenta's music generation capabilities and share a common architecture. For information about MusicVAE, see [MusicVAE](#4.1), and for Performance RNN, see [Performance RNN](#4.2).

## Overview

The RNN-based models in Magenta use recurrent neural networks to learn patterns in musical sequences and generate new music based on these patterns. They share a common infrastructure but are specialized for different musical tasks such as melody generation, drum pattern creation, and polyphonic music composition.

```mermaid
graph TD
    A["RNN-based Models"] --> B["Melody RNN"]
    A --> C["Drums RNN"]
    A --> D["Improv RNN"]
    A --> E["Polyphony RNN"]
    A --> F["Pianoroll RNN-NADE"]
    
    B --> B1["basic_rnn"]
    B --> B2["lookback_rnn"]
    B --> B3["attention_rnn"]
    B --> B4["mono_rnn"]
    
    C --> C1["one_drum"]
    C --> C2["drum_kit"]
    
    D --> D1["basic_improv"]
    D --> D2["attention_improv"]
    D --> D3["chord_pitches_improv"]
    
    E --> E1["polyphony"]
    
    F --> F1["rnn-nade"]
```

Sources: 
- [magenta/models/melody_rnn/melody_rnn_model.py:133-193]()
- [magenta/models/drums_rnn/drums_rnn_model.py:62-97]()
- [magenta/models/improv_rnn/improv_rnn_model.py:147-204]()

## Shared Architecture

All RNN-based models in Magenta inherit from the `EventSequenceRnnModel` class which provides common functionality for working with musical event sequences.

```mermaid
flowchart TD
    A["EventSequenceRnnModel"] --> B["MelodyRnnModel"]
    A --> C["DrumsRnnModel"]
    A --> D["ImprovRnnModel"]
    A --> E["PolyphonyRnnModel"]
    A --> F["PianorollRnnNadeModel"]
    
    A --- G["EventSequenceRnnConfig"]
    G --> B1["MelodyRnnConfig"]
    G --> C1["events_rnn_model.EventSequenceRnnConfig"]
    G --> D1["ImprovRnnConfig"]
    
    subgraph "Shared Infrastructure"
        H["events_rnn_graph.py"]
        I["events_rnn_model.py"]
    end
    
    H --- I
    I --- A
```

Sources:
- [magenta/models/shared/events_rnn_model.py:62-494]()
- [magenta/models/melody_rnn/melody_rnn_model.py:29-86]()
- [magenta/models/drums_rnn/drums_rnn_model.py:23-59]()

### Core Components

The RNN-based models have these key components:

1. **Encoder/Decoder**: Converts between musical representations (e.g., melodies, drum patterns) and model inputs/outputs
2. **RNN Cell**: LSTM cells that process and generate the sequences
3. **Graph Builder**: Constructs the TensorFlow computation graph for the model
4. **Sequence Generator**: Uses the trained model to generate new musical sequences

```mermaid
flowchart LR
    A["Musical Input\n(MIDI/Events)"] --> B["Encoder"]
    B --> C["RNN Model"]
    C --> D["Decoder"]
    D --> E["Generated Music"]
    
    subgraph "events_rnn_model.py"
        F["EventSequenceRnnModel"]
        G["EventSequenceRnnConfig"]
    end
    
    subgraph "events_rnn_graph.py"
        H["get_build_graph_fn()"]
        I["make_rnn_cell()"]
    end
    
    F --- G
    F --- H
    H --- I
```

Sources:
- [magenta/models/shared/events_rnn_graph.py:28-66]()
- [magenta/models/shared/events_rnn_graph.py:68-276]()
- [magenta/models/shared/events_rnn_model.py:62-383]()

## RNN Network Architecture

The RNN network architecture is configured through the `make_rnn_cell` function which creates a multi-layer RNN based on the model's hyperparameters.

```mermaid
flowchart TD
    A["make_rnn_cell()"] --> B["Create RNN Layers"]
    B --> C["Add Attention (optional)"]
    C --> D["Add Residual Connections (optional)"]
    D --> E["Add Dropout"]
    E --> F["Multi-RNN Cell"]
    
    subgraph "Training/Generation"
        G["Input Sequence"] --> H["RNN Processing"]
        H --> I["Output Logits"]
        I --> J["Softmax / Sampling"]
    end
```

The network can be configured with:
- Multiple RNN layers
- Optional attention mechanism
- Residual connections
- Dropout for regularization

Sources:
- [magenta/models/shared/events_rnn_graph.py:28-66]()
- [magenta/models/shared/events_rnn_graph.py:126-140]()

## Model Training

Training an RNN-based model involves:

1. Creating a model configuration
2. Preparing sequence example data
3. Building the training graph
4. Running the training loop

```mermaid
flowchart LR
    A["MIDI Files"] --> B["Convert to NoteSequences"]
    B --> C["Create SequenceExamples"]
    C --> D["TFRecord Files"]
    D --> E["Training Loop"]
    E --> F["Trained Model Checkpoint"]
    
    subgraph "Training Components"
        G["events_rnn_train.run_training()"]
        H["events_rnn_graph.get_build_graph_fn('train')"]
        I["sequence_example_lib.get_padded_batch()"]
    end
```

Sources:
- [magenta/models/shared/events_rnn_train.py:25-113]()
- [magenta/common/sequence_example_lib.py:41-106]()
- [magenta/models/performance_rnn/performance_rnn_train.py:107-112]()

## Model Types

### Melody RNN

Melody RNN generates monophonic melodies. It has several configuration variants:

- **basic_rnn**: Simple one-hot encoding of notes
- **lookback_rnn**: Enhanced encoding that includes historical information
- **attention_rnn**: Uses attention mechanism to better capture long-term dependencies
- **mono_rnn**: Version designed for full MIDI pitch range

Key methods:
- `generate_melody()`: Creates a new melody from a primer melody
- `melody_log_likelihood()`: Evaluates how likely a melody is under the model

Sources:
- [magenta/models/melody_rnn/melody_rnn_model.py:29-86]()
- [magenta/models/melody_rnn/melody_rnn_model.py:133-193]()
- [magenta/models/melody_rnn/melody_rnn_generate.py:128-187]()

### Drums RNN

Drums RNN generates drum patterns with configurations:

- **one_drum**: Basic version focusing on a single drum type
- **drum_kit**: Full drum kit with more complex patterns

Key methods:
- `generate_drum_track()`: Creates a new drum pattern
- `drum_track_log_likelihood()`: Evaluates probability of a drum pattern

Sources:
- [magenta/models/drums_rnn/drums_rnn_model.py:23-59]()
- [magenta/models/drums_rnn/drums_rnn_model.py:62-97]()
- [magenta/models/drums_rnn/drums_rnn_generate.py:132-222]()

### Improv RNN

Improv RNN generates melodies conditioned on chord progressions:

- **basic_improv**: Simple chord conditioning
- **attention_improv**: With attention mechanism
- **chord_pitches_improv**: Uses explicit pitch encoding for chords

Key methods:
- `generate_melody()`: Creates a melody that follows given chord progression
- `melody_log_likelihood()`: Evaluates a melody against a chord progression

Sources:
- [magenta/models/improv_rnn/improv_rnn_model.py:29-94]()
- [magenta/models/improv_rnn/improv_rnn_model.py:147-204]()
- [magenta/models/improv_rnn/improv_rnn_generate.py:142-246]()

### Polyphony RNN

Polyphony RNN generates polyphonic music with multiple simultaneous notes.

Key features:
- Can generate multi-note passages
- Optionally conditions on primer sequences
- Supports beam search for more diverse outputs

Sources:
- [magenta/models/polyphony_rnn/polyphony_rnn_generate.py:143-216]()

### Pianoroll RNN-NADE

This model combines an RNN with a Neural Autoregressive Distribution Estimator (NADE) for more expressive polyphonic music generation.

```mermaid
flowchart TD
    A["RnnNade Class"] --> B["RNN Component"]
    A --> C["NADE Component"]
    
    B --> D["Process Sequence"]
    D --> E["Generate Hidden State"]
    E --> C
    C --> F["Sample Multiple Notes\nSimultaneously"]
```

Special features:
- Can model correlations between simultaneously occurring notes
- Uses RNN for temporal dependencies and NADE for note combinations
- Provides more expressive polyphonic output

Sources:
- [magenta/models/pianoroll_rnn_nade/pianoroll_rnn_nade_graph.py:52-214]()
- [magenta/models/pianoroll_rnn_nade/pianoroll_rnn_nade_generate.py:125-214]()

## Generation Process

The generation process for RNN-based models follows these steps:

```mermaid
flowchart LR
    A["Primer Sequence"] --> B["Model Input Encoding"]
    B --> C["RNN State Processing"]
    C --> D["Sample from Softmax Output"]
    D --> E["Decode to Musical Events"]
    
    F["Generation Options"] --> D
    
    subgraph "Sequence Generation Loop"
        G["Current Sequence"] --> H["Generate Next Step"]
        H --> I["Add to Sequence"]
        I --> G
    end
    
    E --> G
```

Key components in generation:
- `_generate_events()`: Core generation method in `EventSequenceRnnModel`
- `_generate_step()`: Extends sequences by a single step
- `beam_search()`: Optional method for more diverse output

Generation parameters:
- `temperature`: Controls randomness (higher = more random)
- `beam_size` and `branch_factor`: For beam search exploration
- `num_steps`: Length of generated sequence

Sources:
- [magenta/models/shared/events_rnn_model.py:265-383]()
- [magenta/models/shared/events_rnn_model.py:165-264]()
- [magenta/models/melody_rnn/melody_rnn_generate.py:97-217]()

## Hyperparameters

Common hyperparameters across RNN-based models:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `batch_size` | Batch size for training | 64-128 |
| `rnn_layer_sizes` | List of sizes for RNN layers | [128, 128] or [256, 256, 256] |
| `dropout_keep_prob` | Probability to keep values in dropout | 0.5 |
| `clip_norm` | Gradient clipping norm | 3-5 |
| `learning_rate` | Learning rate for training | 0.001 |
| `attn_length` | Attention length (if used) | 40 |
| `residual_connections` | Whether to use residual connections | False |

Sources:
- [magenta/models/shared/events_rnn_model.py:515-531]()
- [magenta/models/melody_rnn/melody_rnn_model.py:133-193]()
- [magenta/models/drums_rnn/drums_rnn_model.py:62-97]()
- [magenta/models/improv_rnn/improv_rnn_model.py:147-204]()

## Usage Example

To generate music with an RNN-based model:

1. Create or load a model configuration
2. Build a sequence generator with the model
3. Prepare a primer sequence
4. Set generation options
5. Generate the sequence
6. Save as MIDI file

Sample code flow (pseudocode based on actual implementation):

```
config = melody_rnn_model.default_configs['attention_rnn']
model = melody_rnn_model.MelodyRnnModel(config)
generator = melody_rnn_sequence_generator.MelodyRnnSequenceGenerator(model, ...)

# Create primer melody
primer_melody = note_seq.Melody([60, -2, 60, -2, 67])
primer_sequence = primer_melody.to_sequence(qpm=120)

# Set generation options
options = generator_pb2.GeneratorOptions()
options.generate_sections.add(start_time=primer_sequence.total_time, end_time=10.0)
options.args['temperature'].float_value = 1.0

# Generate sequence
generated_sequence = generator.generate(primer_sequence, options)

# Save as MIDI
note_seq.sequence_proto_to_midi_file(generated_sequence, 'output.mid')
```

Sources:
- [magenta/models/melody_rnn/melody_rnn_generate.py:219-246]()
- [magenta/models/drums_rnn/drums_rnn_generate.py:225-254]()
- [magenta/models/improv_rnn/improv_rnn_generate.py:251-286]()

## Conclusion

The RNN-based models in Magenta provide a powerful framework for generating various types of musical content. They share a common infrastructure while offering specialized capabilities for different musical tasks. By understanding the shared architecture and specific model types, you can effectively use these models for music generation, either directly or as components in larger systems.

---

# Page: RL Tuner

# RL Tuner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [magenta/models/arbitrary_image_stylization/README.md](magenta/models/arbitrary_image_stylization/README.md)
- [magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_build_mobilenet_model.py](magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_build_mobilenet_model.py)
- [magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_train_mobile.py](magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_train_mobile.py)
- [magenta/models/arbitrary_image_stylization/nza_model.py](magenta/models/arbitrary_image_stylization/nza_model.py)
- [magenta/models/image_stylization/README.md](magenta/models/image_stylization/README.md)
- [magenta/models/image_stylization/imagenet_data.py](magenta/models/image_stylization/imagenet_data.py)
- [magenta/models/nsynth/README.md](magenta/models/nsynth/README.md)
- [magenta/models/performance_rnn/README.md](magenta/models/performance_rnn/README.md)
- [magenta/models/rl_tuner/README.md](magenta/models/rl_tuner/README.md)
- [magenta/models/rl_tuner/note_rnn_loader.py](magenta/models/rl_tuner/note_rnn_loader.py)
- [magenta/models/rl_tuner/rl_tuner.py](magenta/models/rl_tuner/rl_tuner.py)
- [magenta/models/rl_tuner/rl_tuner_eval_metrics.py](magenta/models/rl_tuner/rl_tuner_eval_metrics.py)
- [magenta/models/rl_tuner/rl_tuner_ops.py](magenta/models/rl_tuner/rl_tuner_ops.py)
- [magenta/models/rl_tuner/rl_tuner_test.py](magenta/models/rl_tuner/rl_tuner_test.py)
- [magenta/models/rl_tuner/rl_tuner_train.py](magenta/models/rl_tuner/rl_tuner_train.py)
- [magenta/models/sketch_rnn/README.md](magenta/models/sketch_rnn/README.md)
- [magenta/scripts/unpack_bundle.py](magenta/scripts/unpack_bundle.py)

</details>



RL Tuner is a system that uses reinforcement learning (RL) to fine-tune a pre-trained melody prediction model (Note RNN) according to music theory rules. Unlike traditional supervised learning approaches to music generation, RL Tuner applies reinforcement learning principles to enhance the musicality of generated melodies while preserving the stylistic knowledge learned from data.

## Purpose and Design

RL Tuner implements a Deep Q Network (DQN) where the Q-network learns the reward value of playing specific notes given the current state of a melody. The reward comes from two sources:

1. A set of music theory reward functions (staying in key, resolving melodic leaps, etc.)
2. The output of a trained Note RNN, which provides the probability of playing each note based on what it learned from data

This combination enables generated melodies to maintain stylistic characteristics learned from training data while conforming to musical structure principles.

## System Architecture

```mermaid
graph TD
    subgraph "RL Tuner System"
        RLT["RLTuner Class"]
        QN["Q Network (NoteRNNLoader)"]
        TQN["Target Q Network (NoteRNNLoader)"]
        RRN["Reward RNN (NoteRNNLoader)"]
        MT["Music Theory Reward Functions"]
        
        RLT -->|"Uses"| QN
        RLT -->|"Uses"| TQN
        RLT -->|"Uses"| RRN
        RLT -->|"Uses"| MT
        
        QN -->|"Predicts Q values for actions"| RLT
        TQN -->|"Provides target Q values"| RLT
        RRN -->|"Provides p(a|s) from data"| RLT
        MT -->|"Provides rewards based on music theory"| RLT
    end
    
    CP["Checkpoint (Trained Note RNN)"] -->|"Initializes"| QN
    CP -->|"Initializes"| TQN
    CP -->|"Initializes"| RRN
    
    RLT -->|"Generates"| MID["MIDI Files"]
```

Sources: 
- [magenta/models/rl_tuner/rl_tuner.py:67-168](magenta/models/rl_tuner/rl_tuner.py:67-168)
- [magenta/models/rl_tuner/README.md:8-23](magenta/models/rl_tuner/README.md:8-23)

## Core Components and Relationships

```mermaid
flowchart TD
    subgraph "RL Tuner Workflow"
        A["initialize_internal_models_graph_session()"] --> B["prime_internal_model()"]
        B --> C["action()"]
        C --> D["collect_reward()"]
        D --> E["store()"]
        E --> F["training_step()"]
        F --> G["Update Target Q Network"]
        G --> C
    end

    subgraph "NoteRNNLoader Components"
        NRNN1["Q Network"]
        NRNN2["Target Q Network"] 
        NRNN3["Reward RNN"]
    end

    subgraph "Reward Functions"
        MR["reward_music_theory()"]
        MR --> RF1["reward_key_adherence()"]
        MR --> RF2["reward_tonic()"] 
        MR --> RF3["penalize_leap_not_resolved()"]
        MR --> RF4["reward_preferred_intervals()"]
        MR --> RF5["penalize_repeated_notes()"]
        MR --> RF6["reward_motif()"]
    end

    C --> NRNN1
    G --> NRNN2
    D --> NRNN3
    D --> MR
```

Sources:
- [magenta/models/rl_tuner/rl_tuner.py:241-329](magenta/models/rl_tuner/rl_tuner.py:241-329)
- [magenta/models/rl_tuner/rl_tuner.py:538-615](magenta/models/rl_tuner/rl_tuner.py:538-615)

## RLTuner Class

The `RLTuner` class is the main component of the system, implementing the reinforcement learning algorithm that enhances the Note RNN.

### Initialization

```python
def __init__(self, output_dir,
             dqn_hparams=None,
             reward_mode='music_theory_all',
             reward_scaler=1.0,
             exploration_mode='egreedy',
             priming_mode='random_note',
             algorithm='q',
             note_rnn_checkpoint_dir=None,
             note_rnn_type='default',
             note_rnn_hparams=None,
             num_notes_in_melody=32,
             midi_primer=None,
             save_name='rl_tuner.ckpt',
             output_every_nth=1000):
```

Key parameters:
- `reward_mode`: Which reward function to apply ('music_theory_all', 'scale', etc.)
- `reward_scaler`: Weight placed on music theory rewards
- `exploration_mode`: 'egreedy' or 'boltzmann' exploration strategy
- `algorithm`: Learning algorithm ('q', 'psi', or 'g')
- `note_rnn_checkpoint_dir`: Directory with the pre-trained Note RNN

Sources:
- [magenta/models/rl_tuner/rl_tuner.py:67-168](magenta/models/rl_tuner/rl_tuner.py:67-168)
- [magenta/models/rl_tuner/rl_tuner_train.py:83-136](magenta/models/rl_tuner/rl_tuner_train.py:83-136)

### Key Methods

#### Building the Graph

The `build_graph()` method constructs the TensorFlow graph for the reinforcement learning algorithm:

```mermaid
flowchart TD
    A["build_graph()"] --> B["reward_computation"]
    A --> C["taking_action"]
    A --> D["estimating_future_rewards"]
    A --> E["q_value_prediction"]
    A --> F["target_network_update"]
    
    B --> B1["Compute reward scores from Reward RNN"]
    
    C --> C1["Compute action scores from Q Network"]
    C --> C2["Compute action softmax and predicted actions"]
    
    D --> D1["Get next action scores from Target Q Network"]
    D --> D2["Compute future rewards based on algorithm"]
    
    E --> E1["Compute masked action scores"]
    E --> E2["Compute prediction error"]
    E --> E3["Compute gradients and backprop"]
    
    F --> F1["Update Target Q Network parameters"]
```

Sources:
- [magenta/models/rl_tuner/rl_tuner.py:416-536](magenta/models/rl_tuner/rl_tuner.py:416-536)

#### Training

The `train()` method orchestrates the reinforcement learning process:

1. Prime the internal models
2. For each training step:
   - Choose an action (note) based on current state
   - Calculate reward for the action
   - Store the experience (state, action, reward, next state)
   - Periodically update network weights and evaluate performance

Sources:
- [magenta/models/rl_tuner/rl_tuner.py:538-615](magenta/models/rl_tuner/rl_tuner.py:538-615)

### Music Theory Reward Functions

RL Tuner incorporates various music theory reward functions:

| Function | Purpose |
|----------|---------|
| `reward_key_adherence()` | Rewards notes that stay within a specified key |
| `reward_tonic()` | Rewards playing the tonic note |
| `penalize_leap_not_resolved()` | Penalizes large interval jumps that aren't resolved |
| `reward_preferred_intervals()` | Rewards musically pleasing intervals (thirds, fifths, etc.) |
| `penalize_repeated_notes()` | Discourages excessive repetition of the same note |
| `reward_motif()` | Rewards creation and repetition of melodic motifs |

Sources:
- [magenta/models/rl_tuner/rl_tuner.py:1132-1492](magenta/models/rl_tuner/rl_tuner.py:1132-1492)
- [magenta/models/rl_tuner/rl_tuner_ops.py:46-65](magenta/models/rl_tuner/rl_tuner_ops.py:46-65)

## NoteRNNLoader Class

The `NoteRNNLoader` class loads a pre-trained melody RNN model and makes it available for use in the RL Tuner. The system uses three instances:

1. **Q Network**: Predicts Q-values for possible actions
2. **Target Q Network**: Provides stable target values for training
3. **Reward RNN**: Fixed copy that provides note probabilities from training data

```python
def __init__(self, graph, scope, checkpoint_dir, checkpoint_file=None,
             midi_primer=None, training_file_list=None, hparams=None,
             note_rnn_type='default', checkpoint_scope='rnn_model')
```

Key methods:
- `build_graph()`: Constructs the model graph
- `initialize_and_restore()`: Loads weights from checkpoint
- `prime_model()`: Primes the model with a MIDI sequence
- `get_next_note_from_note()`: Predicts the next note given a current note

Sources:
- [magenta/models/rl_tuner/note_rnn_loader.py:48-174](magenta/models/rl_tuner/note_rnn_loader.py:48-174)
- [magenta/models/rl_tuner/rl_tuner.py:241-329](magenta/models/rl_tuner/rl_tuner.py:241-329)

## Training Process

The complete training process combines all components:

```mermaid
flowchart TD
    A["Initialize Q-Network, Target Q-Network, and Reward RNN"] --> B["Prime models with initial melody"]
    B --> C["Choose action based on current state and exploration policy"]
    C --> D["Calculate reward from Music Theory and Reward RNN"]
    D --> E["Store experience tuple (s, a, r, s')"]
    E --> F["Sample batch of experiences"]
    F --> G["Compute target values using Target Q-Network"]
    G --> H["Update Q-Network weights"]
    H --> I["Periodically update Target Q-Network"]
    I --> J["More training steps?"]
    J -->|"Yes"| C
    J -->|"No"| K["Save model and generate melodies"]
```

Sources:
- [magenta/models/rl_tuner/rl_tuner.py:538-615](magenta/models/rl_tuner/rl_tuner.py:538-615)
- [magenta/models/rl_tuner/rl_tuner_train.py:83-136](magenta/models/rl_tuner/rl_tuner_train.py:83-136)

## Algorithms

RL Tuner supports three reinforcement learning algorithms:

1. **Q-learning** (default): Standard DQN approach
2. **Psi-learning**: Uses log-sum-exp of next action scores instead of maximum
3. **G-learning**: Incorporates a regularization term from the reward network

The algorithm is selected using the `algorithm` parameter ('q', 'psi', or 'g').

Sources:
- [magenta/models/rl_tuner/rl_tuner.py:464-479](magenta/models/rl_tuner/rl_tuner.py:464-479)
- [magenta/models/rl_tuner/README.md:33-35](magenta/models/rl_tuner/README.md:33-35)

## Evaluation Metrics

The `rl_tuner_eval_metrics.py` module provides functions to evaluate the musical quality of generated melodies:

```python
def compute_composition_stats(rl_tuner, num_compositions=10000,
                              composition_length=32, key=None,
                              tonic_note=rl_tuner_ops.C_MAJOR_TONIC)
```

Key metrics:
- Percentage of notes in key
- Percentage of melodies starting with tonic note
- Percentage of melodic leaps that are properly resolved
- Percentage of compositions with unique highest/lowest notes
- Frequency of different interval types
- Autocorrelation metrics for melodic structure

Sources:
- [magenta/models/rl_tuner/rl_tuner_eval_metrics.py:22-127](magenta/models/rl_tuner/rl_tuner_eval_metrics.py:22-127)

## Usage

### Training a Model

```bash
rl_tuner_train \
  --note_rnn_checkpoint_dir=/path/to/checkpoint \
  --output_dir=/tmp/rl_tuner \
  --num_training_steps=1000000 \
  --exploration_steps=500000 \
  --output_every_nth=50000 \
  --num_notes_in_melody=32 \
  --reward_scaler=0.1 \
  --algorithm=q
```

Sources:
- [magenta/models/rl_tuner/rl_tuner_train.py:39-136](magenta/models/rl_tuner/rl_tuner_train.py:39-136)

### Generating Melodies

To generate melodies with a trained model:

```python
rlt = rl_tuner.RLTuner(output_dir='/path/to/output',
                       note_rnn_checkpoint_dir='/path/to/checkpoint',
                       algorithm='q')
rlt.generate_music_sequence(visualize_probs=True, title='Generated Melody')
```

This produces both a MIDI file and optional visualization of note probabilities.

Sources:
- [magenta/models/rl_tuner/README.md:72-78](magenta/models/rl_tuner/README.md:72-78)
- [magenta/models/rl_tuner/rl_tuner_test.py:67-75](magenta/models/rl_tuner/rl_tuner_test.py:67-75)

## Pretrained Models

If you don't want to train your own model, you can use a pre-trained checkpoint:

```
http://download.magenta.tensorflow.org/models/rl_tuner_note_rnn.ckpt
```

The RL Tuner can also fine-tune other Magenta models like `basic_rnn` by setting the `note_rnn_type` parameter to 'basic_rnn'.

Sources:
- [magenta/models/rl_tuner/README.md:83-95](magenta/models/rl_tuner/README.md:83-95)
- [magenta/models/rl_tuner/rl_tuner.py:178-190](magenta/models/rl_tuner/rl_tuner.py:178-190)

## Implementation Details

The RL Tuner uses TensorFlow to implement the DQN algorithm, with the note prediction handled by LSTM networks loaded from pre-trained checkpoints. The system is designed to support different exploration strategies (epsilon-greedy and Boltzmann) and reward structures.

For music representation, notes are one-hot encoded with fixed indices for special events:
- `NOTE_OFF = 0`
- `NO_EVENT = 1` 
- MIDI notes start from index 2 (corresponding to MIDI value 48)

Sources:
- [magenta/models/rl_tuner/rl_tuner_ops.py:36-42](magenta/models/rl_tuner/rl_tuner_ops.py:36-42)
- [magenta/models/rl_tuner/rl_tuner.py:49-52](magenta/models/rl_tuner/rl_tuner.py:49-52)

---

# Page: Coconet

# Coconet

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magenta/models/coconet/README.md](magenta/models/coconet/README.md)
- [magenta/models/coconet/coconet_evaluate.py](magenta/models/coconet/coconet_evaluate.py)
- [magenta/models/coconet/coconet_sample.py](magenta/models/coconet/coconet_sample.py)
- [magenta/models/coconet/coconet_train.py](magenta/models/coconet/coconet_train.py)
- [magenta/models/coconet/evalmodel_bazel.sh](magenta/models/coconet/evalmodel_bazel.sh)
- [magenta/models/coconet/evalsample_bazel.sh](magenta/models/coconet/evalsample_bazel.sh)
- [magenta/models/coconet/export_saved_model.py](magenta/models/coconet/export_saved_model.py)
- [magenta/models/coconet/export_saved_model_test.py](magenta/models/coconet/export_saved_model_test.py)
- [magenta/models/coconet/lib_data.py](magenta/models/coconet/lib_data.py)
- [magenta/models/coconet/lib_evaluation.py](magenta/models/coconet/lib_evaluation.py)
- [magenta/models/coconet/lib_graph.py](magenta/models/coconet/lib_graph.py)
- [magenta/models/coconet/lib_hparams.py](magenta/models/coconet/lib_hparams.py)
- [magenta/models/coconet/lib_pianoroll.py](magenta/models/coconet/lib_pianoroll.py)
- [magenta/models/coconet/lib_sampling.py](magenta/models/coconet/lib_sampling.py)
- [magenta/models/coconet/lib_saved_model.py](magenta/models/coconet/lib_saved_model.py)
- [magenta/models/coconet/lib_tfsampling.py](magenta/models/coconet/lib_tfsampling.py)
- [magenta/models/coconet/sample_bazel.sh](magenta/models/coconet/sample_bazel.sh)
- [magenta/models/coconet/train_bazel.sh](magenta/models/coconet/train_bazel.sh)

</details>



## Purpose and Scope

Coconet is a counterpoint composition system that uses convolutional neural networks to complete partial musical scores. Unlike traditional sequential music generation models that compose from beginning to end, Coconet can fill in any missing part of a musical piece in a non-linear fashion, more closely mimicking how human composers work. This model can perform tasks such as harmonization, melody generation, and gap filling in polyphonic music.

This document covers the architecture, implementation, and usage of the Coconet model within the Magenta framework, focusing on its core components, sampling strategies, and generation capabilities.

For information about other music generation models like MusicVAE, see [MusicVAE](#4.1), or for information about Performance RNN, see [Performance RNN](#4.2).

Sources: [magenta/models/coconet/README.md:1-24]()

## Model Overview

Coconet is an instance of an orderless NADE (Neural Autoregressive Distribution Estimation) model that can generate music by completing masked sections of pianorolls. It uses convolutional layers to capture patterns in polyphonic music and employs Gibbs sampling as its primary generation technique.

### System Architecture

```mermaid
flowchart TD
    subgraph "Coconet System"
        Input["Input Pianoroll\n(with masked regions)"] --> CoconetModel

        subgraph "CoconetModel"
            ConvLayers["Convolutional Layers\n(lib_graph.CoconetGraph)"] 
            Masking["Masking Layer\n(get_convnet_input)"]
            Predictor["Prediction Layer\n(compute_predictions)"]
            
            Masking --> ConvLayers --> Predictor
        end
        
        CoconetModel --> Sampling["Sampling Strategies\n(lib_tfsampling.CoconetSampleGraph)"]
        Sampling --> Output["Completed Music"]
        
        FeatureMap["Feature Maps\nTraining Pipeline\n(lib_data)"] --> CoconetModel
    end
```

Coconet processes input pianorolls (musical representations where rows are pitches and columns are time steps) with masked regions that need to be filled. The model applies convolutions to capture musical patterns and outputs predictions for the masked regions. During generation, different sampling strategies (primarily Gibbs sampling) are used to iteratively fill in the masked areas.

Sources: [magenta/models/coconet/lib_graph.py:15-16](), [magenta/models/coconet/lib_tfsampling.py:15]()

## Data Representation

Coconet represents music as pianorolls - multi-dimensional arrays where:
- Time steps are represented along one dimension
- Pitches along another dimension
- And instruments along a third dimension

### Pianoroll Structure

```mermaid
flowchart TD
    subgraph "Pianoroll Data Structure"
        PR["Pianoroll Shape: [time, pitch, instrument]"]
        PR --> Time["Time Dimension\n(Quantized time steps)"]
        PR --> Pitch["Pitch Dimension\n(min_pitch to max_pitch)"]
        PR --> Instr["Instrument Dimension\n(Separate voice parts)"]
        
        Time --> Duration["Shortest duration: 0.125\n(16th notes)"]
        Pitch --> Range["Default range: 36-81"]
        Instr --> Voices["Default: 4 voices\n(SATB for Bach chorales)"]
    end
```

The pianoroll representation is binary (notes on/off) or categorical (one-hot across pitch) depending on whether instruments are separated. The `PianorollEncoderDecoder` class handles conversions between MIDI and pianoroll formats.

Sources: [magenta/models/coconet/lib_pianoroll.py:15-16](), [magenta/models/coconet/lib_pianoroll.py:37-58]()

## Model Architecture

Coconet uses a deep convolutional neural network with the following characteristics:

### Model Components

```mermaid
flowchart TD
    Input["Input: Masked Pianoroll"] --> Concat["Concatenation Layer\n(pianorolls + masks)"]
    Concat --> ConvNet["Convolutional Network"]
    
    subgraph "ConvNet Architecture"
        Conv1["Initial Conv Layer"]
        ConvN["Multiple Conv Layers\n(Based on architecture)"]
        ResConn["Optional Residual Connections"]
        
        Conv1 --> ConvN
        ConvN --> ResConn
    end
    
    ConvNet --> Predictions["Predictions Layer\n(Softmax or Sigmoid)"]
    Predictions --> Sampling["Sampling\n(Temperature-controlled)"]
    
    subgraph "Architecture Types"
        Straight["Straight Architecture\nSimple stacked convolutions"]
        Dilated["Dilated Architecture\nDilation rates increase exponentially"]
    end
```

The model supports two main architecture types:
1. **Straight Architecture**: Simple stacked convolutional layers
2. **Dilated Architecture**: Uses dilated convolutions with exponentially increasing dilation rates

Coconet can be configured with various hyperparameters including:
- Number of layers
- Number of filters
- Dilation rates
- Whether to use residual connections
- Whether to use depthwise separable convolutions

Sources: [magenta/models/coconet/lib_graph.py:28-116](), [magenta/models/coconet/lib_hparams.py:252-366]()

## Sampling Process

The key innovation in Coconet is its sampling approach, which allows for non-chronological generation. The primary method is Gibbs sampling.

### Gibbs Sampling Process

```mermaid
flowchart LR
    Start["Initial Masked\nPianoroll"] --> MaskRegions["Apply Masks to\nRegions to Fill"]
    MaskRegions --> PredictStep["Model Prediction\n(lib_tfsampling.infer_step)"]
    PredictStep --> SampleStep["Sample from\nPredictions"]
    SampleStep --> UpdatePianoroll["Update Pianoroll\nat Masked Positions"]
    UpdatePianoroll --> CheckComplete{"All Regions\nFilled?"}
    
    CheckComplete -->|"No"| UpdateMasks["Update Masks\n(Yao Schedule)"]
    UpdateMasks --> PredictStep
    
    CheckComplete -->|"Yes"| FinalOutput["Completed\nPianoroll"]
```

The sampling process:
1. Starts with a pianoroll with masked regions
2. Predicts probabilities for all masked positions
3. Samples from these probabilities (using temperature parameter)
4. Updates the pianoroll with sampled values
5. Repeats until all regions are filled

The model also supports various sampling strategies including:
- Independent sampling
- Ancestral sampling
- Orderless sampling
- Chronological sampling
- Harmonization-specific sampling

Sources: [magenta/models/coconet/lib_tfsampling.py:30-173](), [magenta/models/coconet/lib_sampling.py:26-69]()

## Masking Strategies

Masking is a crucial component of Coconet, as it defines which parts of the music need to be generated. Several masking strategies are implemented:

| Masker Type | Description | Use Case |
|-------------|-------------|----------|
| BernoulliMasker | Randomly masks elements based on Bernoulli distribution | General-purpose, random masks |
| HarmonizationMasker | Masks all instruments except Soprano | Harmonizing a given melody |
| TransitionMasker | Masks the temporal middle portion | Creating transitions between sections |
| InstrumentMasker | Masks a specific instrument | Voice-specific generation |
| CompletionMasker | Masks based on silence (zero values) | Completing partially filled scores |

During training, masks are applied to create the supervised learning targets. During inference, different masking strategies can be applied depending on the desired generation task.

Sources: [magenta/models/coconet/lib_sampling.py:297-399](), [magenta/models/coconet/lib_mask.py]()

## Training Process

The training process for Coconet involves:

```mermaid
flowchart TD
    TrainData["Training Data\n(JSB Chorales)"] --> Preprocessing["Preprocessing\n(Convert to Pianorolls)"]
    Preprocessing --> Masking["Apply Random Masks\n(lib_mask.get_mask)"]
    Masking --> TrainModel["Train Model\n(coconet_train.run_epoch)"]
    
    TrainModel --> Loss["Loss Computation\n(Cross-entropy on masked regions)"]
    Loss --> Optimizer["Adam Optimizer"]
    Optimizer --> UpdateWeights["Update Model Weights"]
    
    ValidationData["Validation Data"] --> EvalModel["Evaluate Model\n(compute validation loss)"]
    EvalModel --> CheckImprovement{"Improvement?"}
    
    CheckImprovement -->|"Yes"| SaveBest["Save Best Model"]
    CheckImprovement -->|"No"| CheckPatience{"Exceeded\nPatience?"}
    
    CheckPatience -->|"Yes"| DecayLR["Decay Learning Rate"]
    CheckPatience -->|"No"| TrainModel
    
    DecayLR --> TrainModel
    SaveBest --> TrainModel
```

The model is trained to predict the original content of masked regions. The objective function is typically cross-entropy loss, and the Adam optimizer is used with a learning rate decay schedule.

Sources: [magenta/models/coconet/coconet_train.py:157-221](), [magenta/models/coconet/lib_data.py:94-128]()

## Using Coconet

### Generating Samples

Coconet provides several ways to generate music:

1. **Complete generation**: Creating music from scratch
2. **Harmonization**: Adding harmonies to a given melody
3. **Gap filling**: Completing portions of a piece while maintaining other parts

The generation process can be customized with parameters such as:
- `temperature`: Controls randomness (higher values = more random)
- `strategy`: Selection of sampling strategy
- `piece_length`: Length of the generated piece
- `gen_batch_size`: Number of samples to generate simultaneously

```
python coconet_sample.py \
--checkpoint="PATH_TO_CHECKPOINT" \
--gen_batch_size=2 \
--piece_length=16 \
--temperature=0.99 \
--strategy=igibbs \
--tfsample=true \
--generation_output_dir=OUTPUT_DIR
```

Sources: [magenta/models/coconet/coconet_sample.py:39-46](), [magenta/models/coconet/sample_bazel.sh:30-46]()

### Training a New Model

To train a new Coconet model:

```
python coconet_train.py \
--logdir=LOG_DIR \
--data_dir=DATA_DIR \
--dataset=Jsb16thSeparated \
--architecture=dilated \
--num_layers=64 \
--num_filters=128 \
--use_residual
```

Key training hyperparameters:
- `architecture`: Model architecture type ('straight' or 'dilated')
- `num_layers`: Number of convolutional layers
- `num_filters`: Number of filters per layer
- `use_residual`: Whether to use residual connections
- `maskout_method`: Method for creating masks during training

Sources: [magenta/models/coconet/train_bazel.sh:46-67](), [magenta/models/coconet/coconet_train.py:48-125]()

## Implementation Details

### Key Classes

| Class | File | Purpose |
|-------|------|---------|
| `CoconetGraph` | lib_graph.py | Main model architecture definition |
| `CoconetSampleGraph` | lib_tfsampling.py | TensorFlow implementation of sampling |
| `PianorollEncoderDecoder` | lib_pianoroll.py | Converts between MIDI and pianorolls |
| `Hyperparameters` | lib_hparams.py | Configuration parameters for the model |
| `Dataset` | lib_data.py | Handles data loading and processing |
| `BaseSampler` | lib_sampling.py | Base class for sampling strategies |
| `Generator` | coconet_sample.py | Interface for generating samples |

### Data Flow in Generation

```mermaid
flowchart TD
    Input["Input: Empty or Partial Pianoroll"] --> Masking["Apply Masks\n(CompletionMasker)"]
    Masking --> GibbsSampling["Gibbs Sampling Loop\n(CoconetSampleGraph.run)"]
    
    subgraph "Sampling Loop"
        PredictStep["Predict Probabilities\n(CoconetGraph.predict)"]
        SampleStep["Sample from Probabilities\n(sample_with_temperature)"]
        UpdateRoll["Update Pianoroll"]
        UpdateMask["Update Mask\n(compute_mask_prob_from_yao_schedule)"]
        
        PredictStep --> SampleStep --> UpdateRoll --> UpdateMask --> PredictStep
    end
    
    GibbsSampling --> Output["Output: Completed Pianoroll"]
    Output --> MIDIConversion["Convert to MIDI\n(PianorollEncoderDecoder.decode_to_midi)"]
    MIDIConversion --> FinalMIDI["Final MIDI Output"]
```

The generation process starts with an empty or partial pianoroll, applies appropriate masks, and then runs Gibbs sampling to iteratively fill in the masked regions. The completed pianoroll is then converted to MIDI format for playback or further processing.

Sources: [magenta/models/coconet/lib_tfsampling.py:202-272](), [magenta/models/coconet/coconet_sample.py:118-198]()

## Evaluation Methods

Coconet provides methods to evaluate both models and generated samples:

1. **Model Evaluation**:
   - Log-likelihood estimation of held-out data
   - Frame-level and note-level evaluation

2. **Sample Evaluation**:
   - Analysis of generated samples
   - Comparison with validation data

Evaluation can be run using:
```
python coconet_evaluate.py \
--checkpoint=CHECKPOINT_DIR \
--eval_logdir=EVAL_DIR \
--fold=valid \
--unit=frame \
--ensemble_size=5
```

Sources: [magenta/models/coconet/lib_evaluation.py:25-69](), [magenta/models/coconet/coconet_evaluate.py:41-48]()

## Practical Applications

Coconet can be used for various music composition tasks:

1. **Harmonization**: Adding harmonies to a given melody
2. **Voice completion**: Filling in missing voices in a choral piece
3. **Gap filling**: Completing sections in partially written music
4. **From-scratch composition**: Generating complete musical pieces

The model is particularly suited for Bach-style counterpoint but can be trained on other musical styles with appropriate training data.

Sources: [magenta/models/coconet/README.md:1-24](), [magenta/models/coconet/coconet_sample.py:337-622]()

---

# Page: NSynth

# NSynth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magenta/models/arbitrary_image_stylization/README.md](magenta/models/arbitrary_image_stylization/README.md)
- [magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_build_mobilenet_model.py](magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_build_mobilenet_model.py)
- [magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_train_mobile.py](magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_train_mobile.py)
- [magenta/models/arbitrary_image_stylization/nza_model.py](magenta/models/arbitrary_image_stylization/nza_model.py)
- [magenta/models/image_stylization/README.md](magenta/models/image_stylization/README.md)
- [magenta/models/image_stylization/imagenet_data.py](magenta/models/image_stylization/imagenet_data.py)
- [magenta/models/nsynth/README.md](magenta/models/nsynth/README.md)
- [magenta/models/nsynth/wavenet/h512_bo16.py](magenta/models/nsynth/wavenet/h512_bo16.py)
- [magenta/models/nsynth/wavenet/masked.py](magenta/models/nsynth/wavenet/masked.py)
- [magenta/models/nsynth/wavenet/nsynth_generate.py](magenta/models/nsynth/wavenet/nsynth_generate.py)
- [magenta/models/nsynth/wavenet/nsynth_save_embeddings.py](magenta/models/nsynth/wavenet/nsynth_save_embeddings.py)
- [magenta/models/nsynth/wavenet/train.py](magenta/models/nsynth/wavenet/train.py)
- [magenta/models/performance_rnn/README.md](magenta/models/performance_rnn/README.md)
- [magenta/models/piano_genie/configs.py](magenta/models/piano_genie/configs.py)
- [magenta/models/piano_genie/eval.py](magenta/models/piano_genie/eval.py)
- [magenta/models/piano_genie/gold.py](magenta/models/piano_genie/gold.py)
- [magenta/models/piano_genie/model.py](magenta/models/piano_genie/model.py)
- [magenta/models/piano_genie/train.py](magenta/models/piano_genie/train.py)
- [magenta/models/rl_tuner/README.md](magenta/models/rl_tuner/README.md)
- [magenta/models/sketch_rnn/README.md](magenta/models/sketch_rnn/README.md)

</details>



NSynth (Neural Synthesizer) is a WaveNet-based autoencoder model for neural audio synthesis in the Magenta project. This document explains the architecture, components, and usage of NSynth for generating and manipulating audio samples.

NSynth focuses on raw audio generation at the waveform level, unlike other Magenta models that work with symbolic music representations. For information about symbolic music generation, see [MusicVAE](#4.1), [Performance RNN](#4.2), or [Coconet](#4.5).

## Overview

NSynth builds upon WaveNet (developed by DeepMind) but extends it with an autoencoder architecture. While the original WaveNet required external conditioning signals to generate structured audio, NSynth employs a WaveNet-style autoencoder to learn its own temporal embeddings, removing the dependency on external features.

### Key Capabilities

1. Generate novel sounds from trained models
2. Extract embeddings from audio samples
3. Interpolate between different sounds
4. Transform audio characteristics while preserving content

```mermaid
flowchart LR
    A["Audio Waveform"] --> B["NSynth Encoder"]
    B --> C["Latent Embedding"]
    C --> D["WaveNet Decoder"]
    D --> E["Synthesized Audio"]
    
    subgraph Manipulation
    F["Embedding Interpolation"]
    G["Embedding Editing"]
    end
    
    C --- Manipulation
    Manipulation --- C
```

Sources: [magenta/models/nsynth/README.md:2-20](magenta/models/nsynth/README.md:2-20)

## Model Architecture

NSynth consists of two main components: a temporal encoder and a WaveNet decoder, connected by a bottleneck embedding layer.

### NSynth Autoencoder Architecture

```mermaid
flowchart TD
    A["Input Audio<br>(mu-law encoded)"] --> B["Temporal Encoder"]
    B --> C["Bottleneck (z-vector)"]
    C --> D["WaveNet Decoder"]
    D --> E["Generated Audio"]
    
    subgraph "Temporal Encoder"
    B1["Conv Layers"]
    B2["Dilated Conv<br>(Non-causal)"]
    B3["Residual Connections"]
    B4["Pooling"]
    end
    
    subgraph "Bottleneck"
    C1["Dimensionality Reduction"]
    C2["Embedding (16 dimensions)"]
    end
    
    subgraph "WaveNet Decoder"
    D1["Initial Conv"]
    D2["Residual Blocks (30 layers)"]
    D3["Skip Connections"]
    D4["Softmax Output (256 values)"]
    D5["Conditioning on Bottleneck"]
    end
    
    B --- B1 --> B2 --> B3 --> B4
    B4 --> C
    C --- C1 --> C2
    C --> D
    D --- D1 --> D2 --> D3 --> D4
    C2 -.-> D5 -.-> D2
```

Sources: [magenta/models/nsynth/wavenet/h512_bo16.py:135-364](magenta/models/nsynth/wavenet/h512_bo16.py:135-364), [magenta/models/nsynth/README.md:25-27](magenta/models/nsynth/README.md:25-27)

### Key components

1. **Encoder**: A bidirectional network of dilated convolutions that processes the input audio
2. **Bottleneck**: A compressed representation (16 dimensions) downsampled in time by a factor of 512
3. **Decoder**: An autoregressive WaveNet model that generates audio samples conditioned on the bottleneck embedding

The encoder is non-causal (can look at future samples), while the decoder is causal (only past samples) to enable autoregressive generation.

Sources: [magenta/models/nsynth/wavenet/h512_bo16.py:135-250](magenta/models/nsynth/wavenet/h512_bo16.py:135-250)

## Implementation Details

### Audio Processing

NSynth works with audio at a 16kHz sample rate and uses mu-law encoding to quantize waveforms into 256 discrete values, making it suitable for classification-based neural network output.

```mermaid
flowchart LR
    A["Raw Audio"] --> B["Mu-law Encoding"]
    B --> C["Neural Network Processing"]
    C --> D["Mu-law Decoding"]
    D --> E["Output Audio"]
```

Sources: [magenta/models/nsynth/wavenet/h512_bo16.py:47-52](magenta/models/nsynth/wavenet/h512_bo16.py:47-52), [magenta/models/nsynth/wavenet/h512_bo16.py:208-212](magenta/models/nsynth/wavenet/h512_bo16.py:208-212)

### Model Configuration

The default WaveNet configuration (`h512_bo16`) includes:

| Component | Parameter | Value |
|-----------|-----------|-------|
| Encoder | Filter width | 3 |
| Encoder | Layers | 30 |
| Encoder | Stages | 10 |
| Encoder | Width | 128 |
| Bottleneck | Width | 16 |
| Bottleneck | Hop length | 512 |
| Decoder | Filter width | 3 |
| Decoder | Layers | 30 |
| Decoder | Stages | 10 |
| Decoder | Width | 512 |
| Decoder | Skip width | 256 |

Sources: [magenta/models/nsynth/wavenet/h512_bo16.py:137-205](magenta/models/nsynth/wavenet/h512_bo16.py:137-205)

### Fast Generation

NSynth includes a `FastGenerationConfig` class that efficiently implements the WaveNet autoregressive decoder, using a cache of previous activations to avoid redundant computations during sample-by-sample generation.

```mermaid
flowchart TD
    A["Input: z-vector embedding"] --> B["Initialize cache"]
    B --> C["Generate first sample"]
    C --> D["Update cache"]
    D --> E["Generate next sample"]
    
    E --> F{"Last sample?"}
    F -- "No" --> D
    F -- "Yes" --> G["Return generated audio"]
    
    subgraph "Generation Loop"
    D
    E
    F
    end
```

Sources: [magenta/models/nsynth/wavenet/h512_bo16.py:23-132](magenta/models/nsynth/wavenet/h512_bo16.py:23-132)

## Usage

### Generating Audio

You can generate audio from either wav files or precalculated embeddings:

```bash
nsynth_generate \
  --checkpoint_path=/path/to/wavenet-ckpt/model.ckpt-200000 \
  --source_path=/path/to/input/directory \
  --save_path=/path/to/output/directory \
  --batch_size=4
```

The script will process all .wav files in the source directory, or .npy embedding files if no WAV files are present.

Sources: [magenta/models/nsynth/wavenet/nsynth_generate.py:15-115](magenta/models/nsynth/wavenet/nsynth_generate.py:15-115), [magenta/models/nsynth/README.md:34-53](magenta/models/nsynth/README.md:34-53)

### Saving Embeddings

To extract embeddings from your own audio files:

```bash
nsynth_save_embeddings \
  --checkpoint_path=/path/to/wavenet-ckpt/model.ckpt-200000 \
  --source_path=/path/to/input/directory \
  --save_path=/path/to/output/directory \
  --batch_size=4
```

This will save a .npy file for each .wav file in the source directory. These embeddings can then be modified and used to generate new sounds.

Sources: [magenta/models/nsynth/wavenet/nsynth_save_embeddings.py:15-129](magenta/models/nsynth/wavenet/nsynth_save_embeddings.py:15-129), [magenta/models/nsynth/README.md:56-80](magenta/models/nsynth/README.md:56-80)

### Generating from Embeddings

To generate audio from previously saved or modified embeddings:

```bash
nsynth_generate \
  --checkpoint_path=/path/to/wavenet-ckpt/model.ckpt-200000 \
  --source_path=/path/to/embeddings/directory \
  --save_path=/path/to/output/directory \
  --npy_only=true \
  --batch_size=4
```

Sources: [magenta/models/nsynth/README.md:82-93](magenta/models/nsynth/README.md:82-93)

## Audio Processing Pipeline

The full pipeline for audio processing in NSynth follows this pattern:

```mermaid
flowchart TD
    A["Input WAV File"] --> B["Mu-law Encoding"]
    B --> C["Encoder Processing"]
    C --> D["Bottleneck Embedding"]
    
    subgraph "Optional Manipulation"
    E["Save Embedding"]
    F["Modify Embedding<br>(interpolation, etc.)"]
    G["Load Modified Embedding"]
    end
    
    D --> E
    E --> F
    F --> G
    
    D --> H["WaveNet Decoder"]
    G --> H
    
    H --> I["Mu-law Decoding"]
    I --> J["Output WAV File"]
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef data fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class B,C,H,I process;
    class A,D,E,F,G,J data;
```

Sources: [magenta/models/nsynth/wavenet/nsynth_generate.py:43-106](magenta/models/nsynth/wavenet/nsynth_generate.py:43-106), [magenta/models/nsynth/wavenet/nsynth_save_embeddings.py:44-120](magenta/models/nsynth/wavenet/nsynth_save_embeddings.py:44-120)

## Training

Training NSynth requires substantial computational resources. The WaveNet autoencoder model typically takes around 10 days on 32 GPUs to converge at approximately 200,000 iterations.

### Dataset Requirements

NSynth was trained on the NSynth dataset, which contains over 300,000 musical notes, each with a unique pitch, timbre, and envelope. Each note is 4 seconds long, mono, and sampled at 16kHz.

### Training Code

```bash
python magenta/models/nsynth/wavenet/train.py \
  --train_path=/path/to/nsynth-train.tfrecord \
  --logdir=/path/to/logdir
```

Sources: [magenta/models/nsynth/wavenet/train.py:15-135](magenta/models/nsynth/wavenet/train.py:15-135), [magenta/models/nsynth/README.md:97-122](magenta/models/nsynth/README.md:97-122)

## Important Implementation Files

1. **h512_bo16.py**: Main model configuration with encoder, bottleneck, and decoder definitions
2. **masked.py**: Utility functions for dilated causal convolutions used in WaveNet
3. **nsynth_generate.py**: Script for audio generation
4. **nsynth_save_embeddings.py**: Script for extracting embeddings
5. **train.py**: Script for training the model

Sources: [magenta/models/nsynth/wavenet/h512_bo16.py](magenta/models/nsynth/wavenet/h512_bo16.py), [magenta/models/nsynth/wavenet/masked.py](magenta/models/nsynth/wavenet/masked.py), [magenta/models/nsynth/wavenet/nsynth_generate.py](magenta/models/nsynth/wavenet/nsynth_generate.py), [magenta/models/nsynth/wavenet/nsynth_save_embeddings.py](magenta/models/nsynth/wavenet/nsynth_save_embeddings.py), [magenta/models/nsynth/wavenet/train.py](magenta/models/nsynth/wavenet/train.py)

## Pretrained Models

Magenta provides pretrained NSynth models that can be downloaded and used immediately:

1. **Baseline Model**: A simpler spectral autoencoder using spectrograms
2. **WaveNet Model**: The full WaveNet-based autoencoder

These models are already trained on the NSynth dataset, which includes a wide variety of musical instrument sounds.

Sources: [magenta/models/nsynth/README.md:29-32](magenta/models/nsynth/README.md:29-32)

## Resources and Related Projects

NSynth is part of the larger Magenta ecosystem for creative machine learning tools. You can find examples of NSynth usage in the Magenta Demos repository, particularly in the Jupyter notebook "NSynth.ipynb".

Sources: [magenta/models/nsynth/README.md:21-23](magenta/models/nsynth/README.md:21-23)

---

# Page: Piano Genie

# Piano Genie

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magenta/models/arbitrary_image_stylization/README.md](magenta/models/arbitrary_image_stylization/README.md)
- [magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_build_mobilenet_model.py](magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_build_mobilenet_model.py)
- [magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_train_mobile.py](magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_train_mobile.py)
- [magenta/models/arbitrary_image_stylization/nza_model.py](magenta/models/arbitrary_image_stylization/nza_model.py)
- [magenta/models/image_stylization/README.md](magenta/models/image_stylization/README.md)
- [magenta/models/image_stylization/imagenet_data.py](magenta/models/image_stylization/imagenet_data.py)
- [magenta/models/nsynth/README.md](magenta/models/nsynth/README.md)
- [magenta/models/nsynth/wavenet/h512_bo16.py](magenta/models/nsynth/wavenet/h512_bo16.py)
- [magenta/models/nsynth/wavenet/masked.py](magenta/models/nsynth/wavenet/masked.py)
- [magenta/models/nsynth/wavenet/nsynth_generate.py](magenta/models/nsynth/wavenet/nsynth_generate.py)
- [magenta/models/nsynth/wavenet/nsynth_save_embeddings.py](magenta/models/nsynth/wavenet/nsynth_save_embeddings.py)
- [magenta/models/nsynth/wavenet/train.py](magenta/models/nsynth/wavenet/train.py)
- [magenta/models/performance_rnn/README.md](magenta/models/performance_rnn/README.md)
- [magenta/models/piano_genie/configs.py](magenta/models/piano_genie/configs.py)
- [magenta/models/piano_genie/eval.py](magenta/models/piano_genie/eval.py)
- [magenta/models/piano_genie/gold.py](magenta/models/piano_genie/gold.py)
- [magenta/models/piano_genie/model.py](magenta/models/piano_genie/model.py)
- [magenta/models/piano_genie/train.py](magenta/models/piano_genie/train.py)
- [magenta/models/rl_tuner/README.md](magenta/models/rl_tuner/README.md)
- [magenta/models/sketch_rnn/README.md](magenta/models/sketch_rnn/README.md)

</details>



Piano Genie is an intelligent controller that maps 8 buttons to a full 88-key piano, allowing anyone to improvise on a piano using a simple interface. It uses a neural network to map simple button presses to musically coherent piano notes, enabling novices to create expressive piano music without prior training. Piano Genie is part of the broader family of music generation models in Magenta, but focuses on real-time human-AI collaborative improvisation rather than fully autonomous generation.

## System Overview

Piano Genie addresses a key challenge in musical interfaces: providing novices with expressive control over complex instruments. Rather than simplifying the musical output (like many other approaches), Piano Genie maintains the full expressivity of a piano while simplifying the input controls.

The model works by:
1. Receiving user input from 8 buttons (representing "up" and "down" movements)
2. Mapping these button presses to musically coherent notes on a full 88-key piano
3. Maintaining coherent note patterns and musical contours in real-time
4. Allowing the user to maintain control over rhythm and timing

```mermaid
flowchart LR
    A["User Input"] --> |"8 Buttons"| B["Piano Genie\nModel"]
    B --> |"88 Keys"| C["Piano Output"]
    
    subgraph User
        A
    end
    
    subgraph "Neural Network"
        B
    end
    
    subgraph "Musical Output"
        C
    end
```

Sources: [magenta/models/piano_genie/model.py](). [magenta/models/piano_genie/configs.py]()

## Model Architecture

Piano Genie uses a sequence-to-sequence architecture with specialized components for musical modeling. The core system is based on an autoencoder with discrete bottleneck and recurrent neural networks.

```mermaid
flowchart TD
    A["Piano Performance\n(MIDI Pitches)"] --> B["Bidirectional RNN Encoder"]
    B --> C["Integer-Quantized\nEmbedding (IQ)"]
    C --> D["Autoregressive LSTM Decoder"]
    D --> E["Output Piano Notes"]
    
    subgraph "Input Representation"
        A
    end
    
    subgraph "Encoder"
        B
    end
    
    subgraph "Discrete Bottleneck"
        C
    end
    
    subgraph "Decoder"
        D
    end
    
    subgraph "Output"
        E
    end
    
    F["Delta Times"] --> B
    F --> D
```

Sources: [magenta/models/piano_genie/model.py:24-96](). [magenta/models/piano_genie/model.py:109-182]()

The model consists of several key components:

1. **Bidirectional RNN Encoder**: Processes input piano sequences and encodes them into a continuous representation.
2. **Integer-Quantized (IQ) Bottleneck**: Maps the continuous embedding to a small set of discrete values (typically 8, representing the 8 buttons).
3. **Autoregressive LSTM Decoder**: Generates piano notes based on the discrete representation and previously generated notes.

The primary configuration used in the Piano Genie paper employs:
- LSTM cells for both encoder and decoder networks
- 2-layer networks with 128 units per layer
- Integer-quantized (IQ) embedding with a discrete bottleneck of 8 values
- Contour-based regularization to ensure musical coherence

Sources: [magenta/models/piano_genie/configs.py:376-388](). [magenta/models/piano_genie/model.py:203-239]()

## Integer-Quantized Embedding

At the heart of Piano Genie is the Integer-Quantized (IQ) embedding with straight-through estimation. This is a critical component that enables the mapping from 8 buttons to 88 piano keys.

```mermaid
flowchart LR
    A["Continuous Embedding"] -->|"Discretize"| B["Integer Codes\n(0-7)"]
    B -->|"During Inference"| C["8 Buttons"]
    A -->|"Straight-Through\nGradient"| D["Decoder"]
    
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [magenta/models/piano_genie/model.py:230-243]()

The IQ embedding:
- Takes continuous encoder outputs and quantizes them to discrete integers (0-7)
- Uses a straight-through estimator to allow gradients to flow during training
- Includes regularization to encourage musical coherence:
  - Contour matching (notes should move in the same direction as buttons)
  - Note consistency (held notes should maintain the same button)

This approach ensures that the discrete buttons maintain musical coherence while providing an intuitive interface for users.

Sources: [magenta/models/piano_genie/model.py:245-307]()

## Musical Constraints and Regularization

Piano Genie implements several regularization techniques to ensure musical coherence between button presses and piano notes:

1. **Contour Consistency**: Piano notes should move in the same direction as button presses (if button 5 is higher than button 3, the corresponding piano notes should also move upward).

2. **Note Stability**: When a note is held, the embedding should remain stable, encouraging consistent mapping.

3. **Range Penalties**: Encourages the model to keep values within the valid range of buttons.

These constraints are enforced through specialized loss terms during training:

```
Loss = ReconstructionLoss + λ_range * RangePenalty + λ_contour * ContourPenalty + λ_deviate * DeviatePenalty
```

Sources: [magenta/models/piano_genie/model.py:256-307](). [magenta/models/piano_genie/train.py:129-146]()

## Training and Evaluation

Piano Genie is trained on piano performance data, using MIDI sequences that represent real piano performances.

```mermaid
flowchart TD
    A["MIDI Piano\nPerformances"] --> B["NoteSequence\nRepresentation"]
    B --> C["Piano Genie\nTraining"]
    C --> D["Model Checkpoint"]
    D --> E["Piano Genie\nEvaluation"]
    
    subgraph "Data Preparation"
        A
        B
    end
    
    subgraph "Training Process"
        C
        D
    end
    
    subgraph "Model Assessment"
        E
        F["Gold Standard\nSequences"]
        G["Quantitative\nMetrics"]
    end
    
    F --> E
    E --> G
```

Sources: [magenta/models/piano_genie/train.py](). [magenta/models/piano_genie/eval.py]()

### Training Process

The training involves:
1. Loading NoteSequences from TFRecord files
2. Building the Piano Genie model with the desired configuration
3. Computing multiple loss terms (reconstruction, contour, range penalties)
4. Optimizing using Adam with a learning rate of 3e-4

The primary training metrics include:
- Reconstruction loss/perplexity
- Contour violation rate
- Discrete embedding perplexity
- IQ range and contour penalties

Sources: [magenta/models/piano_genie/train.py:38-146]()

### Evaluation

Piano Genie is evaluated using:
1. Standard validation datasets with similar metrics to training
2. "Gold standard" musical sequences - well-known melodies like "Mary Had a Little Lamb" and "Twinkle Twinkle Little Star"

The gold evaluation measures how well the model can preserve musical structure when mapping through the 8-button bottleneck.

Sources: [magenta/models/piano_genie/eval.py:76-106](). [magenta/models/piano_genie/gold.py:22-47]()

## Usage in the Magenta Ecosystem

Piano Genie sits within the music generation models in Magenta, but with a unique focus on real-time human-AI collaborative performance.

```mermaid
flowchart TD
    subgraph "Magenta Music Generation Models"
        A["Music Generation Models"]
        A --> B["Sequence Models\n(Melody RNN, etc.)"]
        A --> C["Performance Models"]
        A --> D["Latent Space Models\n(MusicVAE)"]
        
        C --> C1["Performance RNN"]
        C --> C2["Piano Genie"]
        
        style C2 font-weight:bold
    end
    
    subgraph "Piano Genie Usage"
        E["Button Interface"] --> C2
        C2 --> F["Real-time Piano\nNotes"]
        F --> G["MIDI Output"]
    end
```

Sources: From the provided high-level system diagrams.

### Comparison with Other Magenta Models

| Model | Primary Goal | User Input | Output | Real-time? |
|-------|--------------|------------|--------|------------|
| Piano Genie | Human-AI improvisation | 8 buttons | 88 piano keys | Yes |
| Performance RNN | Autonomous generation | Optional primer | Full piano performance | Yes |
| MusicVAE | Latent space exploration | Latent vectors | Musical sequences | No |
| Melody RNN | Melody completion | Partial melody | Completed melody | No |

Sources: From the provided high-level system diagrams and model overviews.

## Model Configuration Options

Piano Genie offers several configuration options that change the model's behavior and architecture:

### Embedding Types

Piano Genie supports several types of embeddings in the bottleneck:

1. **Integer-Quantized (IQ)** - The default approach used in the paper, mapping to discrete integers
2. **Vector-Quantized (VQ)** - Using a VQ-VAE approach with a learned codebook
3. **Sequence embeddings** - Global conditioning on sequence-level embeddings
4. **Low-rate embeddings** - Embeddings that change at a lower rate than per-note

Sources: [magenta/models/piano_genie/configs.py:101-146](). [magenta/models/piano_genie/model.py:184-394]()

### RNN Configuration

The recurrent neural networks can be configured with:
- Different cell types (LSTM is the default)
- Number of layers (default: 2)
- Number of units per layer (default: 128)
- Bidirectional vs. unidirectional encoding

Sources: [magenta/models/piano_genie/configs.py:32-36](). [magenta/models/piano_genie/model.py:24-63]()

### Decoder Options

The decoder can be configured as:
- Autoregressive (using previous outputs as inputs)
- Non-autoregressive
- With or without auxiliary features (delta times, velocities)

Sources: [magenta/models/piano_genie/configs.py:42-45](). [magenta/models/piano_genie/model.py:66-96]()

## Implementation Details

### Model Building Function

The main model construction happens in the `build_genie_model` function:

```python
def build_genie_model(feat_dict, cfg, batch_size, seq_len, is_training=True, 
                     seq_varlens=None, dtype=tf.float32)
```

This function:
1. Takes input features (MIDI pitches, velocities, etc.)
2. Builds the encoder based on configuration
3. Creates the appropriate embedding bottleneck
4. Constructs the decoder
5. Computes various losses and metrics
6. Returns a dictionary of model outputs and metrics

Sources: [magenta/models/piano_genie/model.py:109-484]()

### Training Pipeline

The training pipeline follows these steps:
1. Load configuration (typically `piano_genie_paper` configuration)
2. Load notesequences from TFRecord files
3. Build the Piano Genie model
4. Compute the combined loss from reconstruction and regularization terms
5. Train using Adam optimizer
6. Save checkpoints and summaries

Sources: [magenta/models/piano_genie/train.py:38-165]()

### Gold Standard Evaluation

For evaluation against known melodies, Piano Genie includes several gold standard sequences:

- Mary Had a Little Lamb
- Twinkle Twinkle Little Star
- Mario Theme
- Happy Birthday
- Jingle Bells
- Tetris Theme
- Frère Jacques
- God Save the Queen

These are used to assess how well the model preserves musical structure when passing through the 8-button bottleneck.

Sources: [magenta/models/piano_genie/gold.py:22-72](). [magenta/models/piano_genie/eval.py:179-191]()

## Summary

Piano Genie represents an innovative approach to musical interface design, using deep learning to create an intuitive 8-button interface for piano improvisation. It combines:

1. Bidirectional RNN encoding of piano music
2. Integer-Quantized embedding for discrete bottleneck
3. Musical constraint regularization
4. Autoregressive LSTM decoding

The system enables non-pianists to improvise on a piano while maintaining musical coherence and expressivity, bridging the gap between simple interfaces and complex musical instruments.

---

# Page: Music Transcription

# Music Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magenta/models/README.md](magenta/models/README.md)
- [magenta/models/music_vae/README.md](magenta/models/music_vae/README.md)
- [magenta/models/music_vae/preprocess_tfrecord.py](magenta/models/music_vae/preprocess_tfrecord.py)
- [magenta/models/onsets_frames_transcription/README.md](magenta/models/onsets_frames_transcription/README.md)

</details>



## Purpose and Scope

This document provides an overview of the music transcription capabilities within the Magenta project. Music transcription in Magenta refers to the process of converting audio recordings into symbolic music notation (primarily MIDI format). The main focus is on the Onsets and Frames transcription system, which provides state-of-the-art piano and drum transcription with velocity estimation. For information about music generation models, see [Music Generation Models](#4).

> **Note**: The Magenta transcription repository is currently inactive and serves only as a supplement to published research papers. For current transcription work, see the MT3 project, which is housed in a separate repository.

Sources: [magenta/models/onsets_frames_transcription/README.md:1-3](), [magenta/models/README.md:18]()

## Transcription System Overview

### Core Architecture

The Onsets and Frames transcription system is the primary music transcription model in Magenta, designed to convert audio recordings into MIDI data by detecting and classifying musical events.

```mermaid
flowchart LR
    A["Audio Input"] -->|"Preprocessing"| B["Spectrograms"]
    B --> C["Acoustic Model"]
    
    C -->|"Frame Predictions"| D["Frame Network"]
    C -->|"Onset Predictions"| E["Onset Network"]
    C -->|"Offset Predictions"| F["Offset Network"]
    C -->|"Velocity Predictions"| G["Velocity Network"]
    
    D & E & F & G -->|"Post-processing"| H["NoteSequence"]
    H -->|"Output"| I["MIDI File"]
```

The system utilizes a dual-objective approach, focusing on:
1. Accurately detecting note onsets (beginnings of notes)
2. Classifying sustained frames (durations of notes)

This approach significantly improves the accuracy of piano transcription compared to previous methods.

Sources: [magenta/models/onsets_frames_transcription/README.md:5-7](), [magenta/models/onsets_frames_transcription/README.md:11-14]()

### Transcription Capabilities

Magenta's transcription system offers specialized models for different instruments:

| Transcription Type | Description | Trained On |
|-------------------|-------------|------------|
| Piano Transcription | Converts piano recordings to MIDI with velocity information | MAESTRO dataset |
| Drum Transcription | Converts drum recordings to MIDI with improved perceptual quality | Expanded Groove MIDI Dataset (E-GMD) |

Both systems can produce MIDI files that capture not only the notes or drum hits but also their dynamics (velocity) and precise timing.

Sources: [magenta/models/onsets_frames_transcription/README.md:15-22]()

## Data Flow in the Transcription System

```mermaid
flowchart TD
    A["Audio Recording (.wav)"] --> B["Onsets and Frames Model"]
    B --> C["Acoustic Model Processing"]
    
    subgraph "Neural Network Processing"
        C --> D1["Onset Detection"]
        C --> D2["Frame Classification"]
        C --> D3["Offset Detection"]
        C --> D4["Velocity Estimation"]
    end
    
    D1 & D2 & D3 & D4 --> E["Note Event Detection"]
    E --> F["NoteSequence Proto"]
    F --> G["MIDI Output"]
```

The transcription process converts audio input into a Magenta NoteSequence (the core data structure for representing music in Magenta), which can then be used for further musical tasks or exported as a standard MIDI file.

Sources: [magenta/models/onsets_frames_transcription/README.md:40-65]()

## Using the Transcription System

Magenta offers multiple ways to use the Onsets and Frames transcription system:

### 1. Piano Scribe Web App

The easiest way to try the piano transcription model is through the Piano Scribe web application, which allows you to transcribe audio files directly in your browser without installing any software.

Sources: [magenta/models/onsets_frames_transcription/README.md:31-33]()

### 2. Colab Notebook

Magenta provides a Colab Notebook for both piano and drum transcription models, enabling easy experimentation without local setup.

Sources: [magenta/models/onsets_frames_transcription/README.md:35-37]()

### 3. Command-line Transcription Script

For local transcription, Magenta offers a command-line script that works with pre-trained models.

#### Piano Transcription

```
MODEL_DIR=<path to directory containing checkpoint>
onsets_frames_transcription_transcribe \
  --model_dir="${MODEL_DIR}" \
  <piano_recording1.wav, piano_recording2.wav, ...>
```

#### Drum Transcription

```
MODEL_DIR=<path to directory containing checkpoint>
onsets_frames_transcription_transcribe \
  --model_dir="${MODEL_DIR}" \
  --config="drums" \
  <drums_recording1.wav, drums_recording2.wav, ...>
```

Pre-trained checkpoints are available for download:
- Piano transcription: Trained on the MAESTRO dataset
- Drum transcription: Trained on the E-GMD dataset

Sources: [magenta/models/onsets_frames_transcription/README.md:39-65]()

## Training Your Own Transcription Model

### Setup and Preparation

To train your own transcription model, you need to:

1. Set up the Magenta development environment
2. Download the appropriate dataset (MAESTRO for piano, E-GMD for drums)
3. Generate TFRecord files for training (or use pre-generated ones)

```mermaid
flowchart LR
    A["Raw Audio/MIDI Files"] --> B["Dataset Preparation"]
    B --> C["TFRecord Creation"]
    C --> D["Training Process"]
    D --> E["Model Checkpoint"]
    E --> F["Transcription Application"]
```

Sources: [magenta/models/onsets_frames_transcription/README.md:68-76](), [magenta/models/onsets_frames_transcription/README.md:79-112]()

### Training Process

For piano transcription using the MAESTRO dataset:

```
onsets_frames_transcription_train \
  --examples_path="${TRAIN_EXAMPLES}" \
  --model_dir="${RUN_DIR}" \
  --mode='train'
```

You can run simultaneous evaluation during training:

```
onsets_frames_transcription_infer \
  --examples_path="${TEST_EXAMPLES}" \
  --model_dir="${MODEL_DIR}" \
  --output_dir="${OUTPUT_DIR}" \
  --hparams="use_cudnn=false" \
  --eval_loop
```

For drum transcription, a similar process is used but with the `--config=drums` flag. The drums configuration also supports training on TPUs for accelerated performance.

Sources: [magenta/models/onsets_frames_transcription/README.md:135-194]()

### Inference and Evaluation

After training, you can evaluate your model using:

```
onsets_frames_transcription_infer \
  --model_dir="${MODEL_DIR}" \
  --examples_path="${TEST_EXAMPLES}" \
  --output_dir="${OUTPUT_DIR}"
```

TensorBoard can be used to analyze the performance metrics:

```
tensorboard --logdir="${OUTPUT_DIR}"
```

Sources: [magenta/models/onsets_frames_transcription/README.md:196-215]()

## Integration with Other Magenta Components

```mermaid
flowchart TD
    A["Magenta System"] --> B["Core Infrastructure"]
    A --> C["Music Representation"]
    A --> D["Music Generation Models"]
    A --> E["Music Transcription"]
    A --> F["Interfaces and Tools"]
    
    E --> E1["Onsets and Frames Transcription"]
    E --> E2["Piano Transcription"]
    E --> E3["Drum Transcription"]
    
    C ---|"Data Flow"| E
    E ---|"Outputs to"| D
    E ---|"Uses"| F
    
    subgraph "Transcription Pipeline"
        E1 --> T1["Audio Processing"]
        T1 --> T2["Neural Network Processing"]
        T2 --> T3["NoteSequence Generation"]
    end
```

The music transcription system interacts with other Magenta components:

1. Uses the NoteSequence data structure from the Music Representation system to store transcribed music
2. Can provide input to Music Generation Models for further creative processing
3. Utilizes shared interfaces and tools for data processing and model training

Sources: [magenta/models/README.md:1-26]()

## Related Research and Publications

The Onsets and Frames transcription system is based on several research papers:

1. **Onsets and Frames: Dual-Objective Piano Transcription**
   - Fundamental approach for piano transcription

2. **Enabling Factorized Piano Music Modeling and Generation with the MAESTRO Dataset**
   - Improved model with the introduction of the MAESTRO dataset

3. **Improving Perceptual Quality of Drum Transcription with the Expanded Groove MIDI Dataset**
   - Extension of the system for drum transcription using the E-GMD dataset

Additionally, the `align_fine` tool was open-sourced for high-performance fine alignment of sequences that are already coarsely aligned, as described in the MAESTRO paper.

Sources: [magenta/models/onsets_frames_transcription/README.md:9-29]()

## Alternative Implementations

In addition to the official Magenta implementation, there is a PyTorch implementation of Onsets and Frames by Jong Wook Kim, though it's not supported by the Magenta team.

Sources: [magenta/models/onsets_frames_transcription/README.md:27]()

---

# Page: Onsets and Frames

# Onsets and Frames

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magenta/models/README.md](magenta/models/README.md)
- [magenta/models/music_vae/README.md](magenta/models/music_vae/README.md)
- [magenta/models/music_vae/preprocess_tfrecord.py](magenta/models/music_vae/preprocess_tfrecord.py)
- [magenta/models/onsets_frames_transcription/README.md](magenta/models/onsets_frames_transcription/README.md)
- [magenta/models/onsets_frames_transcription/audio_label_data_utils.py](magenta/models/onsets_frames_transcription/audio_label_data_utils.py)
- [magenta/models/onsets_frames_transcription/audio_label_data_utils_test.py](magenta/models/onsets_frames_transcription/audio_label_data_utils_test.py)
- [magenta/models/onsets_frames_transcription/configs.py](magenta/models/onsets_frames_transcription/configs.py)
- [magenta/models/onsets_frames_transcription/constants.py](magenta/models/onsets_frames_transcription/constants.py)
- [magenta/models/onsets_frames_transcription/data.py](magenta/models/onsets_frames_transcription/data.py)
- [magenta/models/onsets_frames_transcription/data_test.py](magenta/models/onsets_frames_transcription/data_test.py)
- [magenta/models/onsets_frames_transcription/infer_util.py](magenta/models/onsets_frames_transcription/infer_util.py)
- [magenta/models/onsets_frames_transcription/metrics.py](magenta/models/onsets_frames_transcription/metrics.py)
- [magenta/models/onsets_frames_transcription/model.py](magenta/models/onsets_frames_transcription/model.py)
- [magenta/models/onsets_frames_transcription/onsets_frames_transcription_infer.py](magenta/models/onsets_frames_transcription/onsets_frames_transcription_infer.py)
- [magenta/models/onsets_frames_transcription/onsets_frames_transcription_train.py](magenta/models/onsets_frames_transcription/onsets_frames_transcription_train.py)
- [magenta/models/onsets_frames_transcription/onsets_frames_transcription_transcribe.py](magenta/models/onsets_frames_transcription/onsets_frames_transcription_transcribe.py)
- [magenta/models/onsets_frames_transcription/train_util.py](magenta/models/onsets_frames_transcription/train_util.py)

</details>



## Overview

Onsets and Frames is Magenta's state-of-the-art music transcription system, primarily designed for automatic piano transcription. The system converts audio recordings into MIDI files by detecting note onsets (beginnings), offsets (endings), and frames (whether a note is active at a given time), along with note velocities (how hard a note is played).

The system represents a dual-objective approach to transcription that significantly improves performance over previous methods by separately detecting the beginning of notes (onsets) and their continued presence (frames), then combining these predictions.

Sources:
[magenta/models/onsets_frames_transcription/README.md:5-7]()
[magenta/models/onsets_frames_transcription/model.py:15]()

## Model Architecture

The Onsets and Frames model consists of several neural networks working together:

```mermaid
flowchart TD
    A["Audio Input"] -->|"Preprocessing"| B["Spectrograms"]
    B --> C["Acoustic Model"]
    
    C -->|"Frame Probabilities"| D["Frame Network"]
    C -->|"Onset Probabilities"| E["Onset Network"]
    C -->|"Offset Probabilities"| F["Offset Network"]
    C -->|"Velocity Values"| G["Velocity Network"]
    
    D & E & F & G -->|"Post-processing"| H["NoteSequence"]
    H -->|"Output"| I["MIDI File"]
    
    subgraph "Acoustic Model"
        J["Convolutional Layers"]
        K["Bidirectional LSTM"]
    end
    
    style C stroke-width:2px
```

### Key Components

1. **Acoustic Model**: Processes spectrograms through convolutional layers and bidirectional LSTM networks
2. **Onset Network**: Predicts note onsets (beginnings of notes)
3. **Frame Network**: Predicts whether notes are active at each time step
4. **Offset Network**: Predicts note offsets (endings of notes)
5. **Velocity Network**: Predicts the velocity (loudness) of each note

The model uses the predictions from all these networks to create a complete transcription, with the onset predictions helping to detect note beginnings accurately and the frame predictions helping to determine note durations.

Sources:
[magenta/models/onsets_frames_transcription/model.py:152-198]()
[magenta/models/onsets_frames_transcription/model.py:215-268]()
[magenta/models/onsets_frames_transcription/infer_util.py:83-138]()

## Data Flow

```mermaid
flowchart LR
    A["Audio WAV File"] -->|"wav_to_spec"| B["Spectrograms"]
    B -->|"model_fn"| C["Model Prediction"]
    C -->|"predict_sequence"| D["NoteSequence"]
    D -->|"sequence_proto_to_midi_file"| E["MIDI File"]
    
    subgraph "Feature Extraction"
        A
        B
    end
    
    subgraph "Model Inference"
        C
    end
    
    subgraph "Post-processing"
        D
        E
    end
```

The data flow in Onsets and Frames involves converting raw audio into spectrograms, processing these through the model, and converting the outputs into MIDI notes:

1. **Audio Processing**: WAV files are converted to spectrograms (mel, CQT, or raw samples)
2. **Feature Extraction**: The spectrograms are processed into frames for model input
3. **Model Inference**: The model predicts onsets, frames, offsets, and velocities
4. **Note Extraction**: These predictions are combined to create a NoteSequence
5. **MIDI Generation**: The NoteSequence is converted to a MIDI file

Sources:
[magenta/models/onsets_frames_transcription/data.py:110-125]()
[magenta/models/onsets_frames_transcription/model.py:129-268]()
[magenta/models/onsets_frames_transcription/onsets_frames_transcription_transcribe.py:59-145]()

## Model Components in Detail

### Acoustic Model

The acoustic model processes audio spectrograms to extract features:

```python
def acoustic_model(inputs, hparams, lstm_units, lengths):
  """Acoustic model that handles all specs for a sequence in one window."""
  conv_output = conv_net(inputs, hparams)

  if lstm_units:
    return lstm_layer(
        conv_output,
        lstm_units,
        lengths=lengths if hparams.use_lengths else None,
        stack_size=hparams.acoustic_rnn_stack_size,
        use_cudnn=hparams.use_cudnn,
        bidirectional=hparams.bidirectional)
  else:
    return conv_output
```

The model consists of:
- A convolutional network for initial feature extraction
- Bidirectional LSTM layers to process temporal information
- Multiple output heads for different prediction tasks

Sources:
[magenta/models/onsets_frames_transcription/model.py:112-126]()
[magenta/models/onsets_frames_transcription/model.py:37-74]()

### Data Representation

The system uses the following data structures for processing:

| Component | Description |
|-----------|-------------|
| `NoteSequence` | Protocol buffer representing music as a sequence of notes |
| `FeatureTensors` | Named tuple containing spectrograms and metadata |
| `LabelTensors` | Named tuple containing ground truth labels for training |
| `InputTensors` | Named tuple containing input features and labels |

Sources:
[magenta/models/onsets_frames_transcription/data.py:307-310]()
[magenta/models/onsets_frames_transcription/data.py:421-425]()

## Audio Processing

The system supports multiple types of spectrograms for audio processing:

1. **Mel Spectrograms**: Default representation using mel-frequency scaling
2. **Constant-Q Transform (CQT)**: Alternative representation with logarithmic frequency scaling
3. **Raw Frames**: Direct processing of audio samples in frames

```python
def wav_to_spec(wav_audio, hparams):
  """Transforms the contents of a wav file into a series of spectrograms."""
  if hparams.spec_type == 'raw':
    spec = _wav_to_framed_samples(wav_audio, hparams)
  else:
    if hparams.spec_type == 'cqt':
      spec = _wav_to_cqt(wav_audio, hparams)
    elif hparams.spec_type == 'mel':
      spec = _wav_to_mel(wav_audio, hparams)
    else:
      raise ValueError('Invalid spec_type: {}'.format(hparams.spec_type))

    if hparams.spec_log_amplitude:
      spec = librosa.power_to_db(spec)

  return spec
```

Sources:
[magenta/models/onsets_frames_transcription/data.py:56-125]()

## Training Process

The training process involves:

```mermaid
flowchart TD
    A["TFRecord of NoteSequences\nwith Audio"] -->|"provide_batch"| B["Preprocessed Examples"]
    B -->|"input_tensors_to_model_input"| C["Model Inputs"]
    C --> D["Model Training"]
    D -->|"Compute Loss"| E["Update Model Parameters"]
    
    subgraph "Data Pipeline"
        A
        B
        C
    end
    
    subgraph "Training Loop"
        D
        E
    end
    
    F["Spectrograms"] -->|"Input"| D
    G["Labels (Onsets, Frames, etc.)"] -->|"Targets"| D
```

Key aspects of training:
- Uses TFRecord files containing audio and corresponding MIDI data
- Preprocessing includes spectrogram generation and note label creation
- Multiple loss functions for onsets, frames, offsets, and velocities
- Evaluation metrics include precision, recall, and F1 scores

Sources:
[magenta/models/onsets_frames_transcription/train_util.py:112-150]()
[magenta/models/onsets_frames_transcription/onsets_frames_transcription_train.py:76-116]()
[magenta/models/onsets_frames_transcription/model.py:401-418]()

## Inference for Transcription

The transcription process consists of:

```mermaid
sequenceDiagram
    participant A as "Audio File"
    participant B as "Transcription Script"
    participant C as "Model"
    participant D as "Output MIDI"
    
    A->>B: Input WAV file
    B->>B: Create example from WAV
    B->>C: Run inference
    C->>C: Process through model
    C->>C: Generate sequence predictions
    C->>B: Return NoteSequence
    B->>D: Write MIDI file
```

Example command for transcription:

```bash
MODEL_DIR=<path to checkpoint directory>
onsets_frames_transcription_transcribe \
  --model_dir="${MODEL_DIR}" \
  piano_recording.wav
```

Sources:
[magenta/models/onsets_frames_transcription/onsets_frames_transcription_transcribe.py:59-146]()
[magenta/models/onsets_frames_transcription/README.md:40-56]()

## Performance Metrics

The system evaluates transcription quality using several metrics:

| Metric | Description |
|--------|-------------|
| Note Precision | Ratio of correctly transcribed notes to all transcribed notes |
| Note Recall | Ratio of correctly transcribed notes to all ground truth notes |
| Note F1 | Harmonic mean of precision and recall |
| Note-with-Velocity F1 | F1 score considering note velocity accuracy |
| Note-with-Offset F1 | F1 score considering note offset accuracy |
| Frame Metrics | Accuracy of frame-level predictions |

Sources:
[magenta/models/onsets_frames_transcription/metrics.py:115-139]()
[magenta/models/onsets_frames_transcription/metrics.py:69-112]()
[magenta/models/onsets_frames_transcription/metrics.py:241-392]()

## Configuration

Onsets and Frames supports multiple configurations, with the primary ones being:

1. **onsets_frames**: Standard configuration for piano transcription
2. **drums**: Configuration optimized for drum transcription

Key hyperparameters include:

```python
def get_default_hparams():
  """Returns the default hyperparameters."""
  return contrib_training.HParams(
      batch_size=8,
      learning_rate=0.0006,
      decay_steps=10000,
      decay_rate=0.98,
      clip_norm=3.0,
      transform_audio=True,
      onset_lstm_units=256,
      offset_lstm_units=256,
      velocity_lstm_units=0,
      frame_lstm_units=0,
      combined_lstm_units=256,
      acoustic_rnn_stack_size=1,
      combined_rnn_stack_size=1,
      # ... [additional parameters]
  )
```

Sources:
[magenta/models/onsets_frames_transcription/configs.py:66-98]()
[magenta/models/onsets_frames_transcription/model.py:425-466]()

## Supported Datasets

The model is primarily trained on these datasets:

1. **MAESTRO**: A large dataset of piano performances
2. **MAPS**: A piano dataset for multi-pitch estimation
3. **Groove MIDI Dataset (E-GMD)**: For drum transcription

Sources:
[magenta/models/onsets_frames_transcription/README.md:79-134]()

## Using Pre-trained Models

Pre-trained models are available for:

1. **Piano transcription**: Trained on the MAESTRO dataset
2. **Drum transcription**: Trained on the E-GMD dataset

```bash
# Download pre-trained piano model
wget https://storage.googleapis.com/magentadata/models/onsets_frames_transcription/maestro_checkpoint.zip

# Download pre-trained drum model
wget https://storage.googleapis.com/magentadata/models/onsets_frames_transcription/e-gmd_checkpoint.zip
```

Sources:
[magenta/models/onsets_frames_transcription/README.md:44-65]()

## Demo Applications

The system can be accessed through:

1. **Piano Scribe**: A JavaScript web application for in-browser transcription
2. **Colab Notebook**: Interactive notebook for both piano and drum transcription
3. **Command-line Interface**: For bulk transcription of files

Sources:
[magenta/models/onsets_frames_transcription/README.md:31-38]()

## Technical Implementation Details

### Key Classes and Functions

1. **model_fn**: Main model function that builds the acoustic model and loss calculations
2. **predict_sequence**: Converts model outputs to NoteSequence objects
3. **wav_to_spec**: Converts audio data to spectrograms
4. **calculate_metrics**: Computes evaluation metrics for transcription quality

Sources:
[magenta/models/onsets_frames_transcription/model.py:129-422]()
[magenta/models/onsets_frames_transcription/infer_util.py:83-138]()
[magenta/models/onsets_frames_transcription/data.py:110-125]()
[magenta/models/onsets_frames_transcription/metrics.py:241-392]()

## Research and Papers

The Onsets and Frames model is documented in several research papers:

1. "Onsets and Frames: Dual-Objective Piano Transcription" (2018)
2. "Enabling Factorized Piano Music Modeling and Generation with the MAESTRO Dataset" (2019)
3. "Improving Perceptual Quality of Drum Transcription with the Expanded Groove MIDI Dataset" (2019)

These papers describe the model architecture, training methods, and performance improvements over previous approaches.

Sources:
[magenta/models/onsets_frames_transcription/README.md:9-22]()

---

# Page: Image and Sketch Generation

# Image and Sketch Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magenta/models/sketch_rnn/model.py](magenta/models/sketch_rnn/model.py)
- [magenta/models/sketch_rnn/sketch_rnn_train.py](magenta/models/sketch_rnn/sketch_rnn_train.py)
- [magenta/models/sketch_rnn/utils.py](magenta/models/sketch_rnn/utils.py)
- [magenta/models/svg_vae/datagen_beam.py](magenta/models/svg_vae/datagen_beam.py)
- [magenta/models/svg_vae/svg_utils.py](magenta/models/svg_vae/svg_utils.py)

</details>



## Purpose and Scope

This document covers Magenta's capabilities for generating images and sketches using deep learning models. The focus is on two primary systems:

1. **SketchRNN** - A recurrent neural network model for generating and interpolating vector drawings
2. **SVG VAE** - A variational autoencoder approach for working with SVG path data

These systems enable creative applications such as sketch completion, interpolation between drawings, and generating new visual content based on learned patterns. For information about music generation models, see [Music Generation Models](#4).

Sources: [magenta/models/sketch_rnn/sketch_rnn_train.py:15-16]()

## System Architecture Overview

The image and sketch generation capabilities in Magenta are implemented as specialized machine learning models that work with vector graphics rather than pixel data. Below is the high-level architecture of these systems:

```mermaid
flowchart TD
    A["Image and Sketch Generation"] --> B["SketchRNN"]
    A --> C["SVG VAE"]
    
    B --> B1["Data Preprocessing"]
    B --> B2["Encoder (BiLSTM)"]
    B --> B3["Decoder (LSTM)"]
    B --> B4["Sampling & Generation"]
    
    C --> C1["SVG Processing"]
    C --> C2["Vector Encoding"]
    C --> C3["Image Rendering"]
    
    B1 --> D1["Stroke-3 Format"]
    B1 --> D2["Stroke-5 Format"]
    
    B2 --> E["Latent Space (z)"]
    E --> B3
```

Sources: [magenta/models/sketch_rnn/model.py:15-16](), [magenta/models/svg_vae/svg_utils.py:15-16]()

## SketchRNN

SketchRNN is a sequence-based variational autoencoder for generating sketches in vector format. It learns to model the way people draw sketches by encoding a sequence of pen stroke actions.

### Data Representation

SketchRNN works with two primary data formats:

1. **Stroke-3 Format**: Represents each point in a stroke sequence with 3 values:
   - (Δx, Δy, pen_state)
   - pen_state is 1 if the pen is lifted after this point, 0 otherwise

2. **Stroke-5 Format**: Represents each point with 5 values:
   - (Δx, Δy, pen_down, pen_up, end_of_sketch)
   - A one-hot encoding of 3 possible pen states

```mermaid
flowchart LR
    A["Raw Input Drawing"] --> B["Stroke-3 Format"]
    B --> C["Stroke-5 Format"]
    C --> D["Model Input"]
    
    subgraph "Data Conversion Example"
        E["(x,y) points"] --> F["(Δx, Δy, pen_state)"]
        F --> G["(Δx, Δy, pen_down, pen_up, end)"]
    end
```

Sources: [magenta/models/sketch_rnn/utils.py:56-67]()

### Model Architecture

SketchRNN employs a sequence-to-sequence variational autoencoder architecture:

```mermaid
flowchart TD
    A["Input Sequence<br>(Stroke-5 Format)"] --> B["Bidirectional LSTM Encoder"]
    B --> C["Latent Vector z<br>(Normal Distribution)"]
    C --> D["LSTM Decoder"]
    D --> E["Output Sequence<br>(Stroke-5 Format)"]
    
    F["Random Sampling<br>or Interpolation"] --> |"During inference"| C
    
    B --> G["Mean μ"]
    B --> H["Standard Deviation σ"]
    G --> C
    H --> C
```

The model consists of:

1. **Encoder**: Bidirectional LSTM that compresses the input sketch into a latent vector z
2. **Latent Space**: A normally-distributed vector space (z) that captures sketch characteristics
3. **Decoder**: LSTM that generates a new sketch sequence based on a point in the latent space

The decoder outputs parameters for a mixture density network (MDN) that models the probability distribution of the next stroke point.

Sources: [magenta/models/sketch_rnn/model.py:66-68](), [magenta/models/sketch_rnn/model.py:87-117](), [magenta/models/sketch_rnn/model.py:242-256]()

### Training Process

```mermaid
flowchart TD
    A["Training Data<br>(Sketch Files)"] --> B["Data Loading & Preprocessing"]
    B --> C["Normalize Stroke Sizes"]
    C --> D["Convert to Stroke-5 Format"]
    D --> E["Training Loop"]
    
    E --> F["Encoder Pass"]
    F --> G["Compute KL Divergence Loss"]
    F --> H["Decoder Pass"]
    H --> I["Compute Reconstruction Loss"]
    
    G --> J["Combined Loss<br>(Reconstruction + KL)"]
    I --> J
    
    J --> K["Backpropagation"]
    K --> L["Parameter Update"]
    L --> |"Next Batch"| E
```

Training SketchRNN involves:

1. Loading sketches and converting them to the appropriate format
2. Normalizing stroke sizes to ensure consistent scaling
3. Training with combined reconstruction loss and KL divergence loss
4. Periodically evaluating on validation set and saving checkpoints

Sources: [magenta/models/sketch_rnn/sketch_rnn_train.py:246-419]()

## SVG VAE Model

The SVG VAE component works with SVG path data, particularly focused on processing and generating SVG glyphs and icons.

### SVG Data Processing

```mermaid
flowchart LR
    A["SVG Path Data"] --> B["Path Tokenization"]
    B --> C["Path Normalization"]
    C --> D["Path Canonicalization"]
    D --> E["Vector Representation"]
    
    F["Spline Data"] --> G["Spline to Path Conversion"]
    G --> B
    
    subgraph "Command Processing"
        H["Path Commands<br>(M, L, C, Z, etc.)"] --> I["Command Arguments"]
        I --> J["Normalized Vectors"]
    end
```

The SVG processing pipeline includes:

1. Parsing SVG path data or converting spline data to paths
2. Tokenizing path commands (M, L, C, Z, etc.)
3. Normalizing coordinates to a standard 24x24 viewbox
4. Converting to a canonical form (starting at the leftmost point, clockwise orientation)
5. Converting to a vector representation for model input

Sources: [magenta/models/svg_vae/svg_utils.py:45-107](), [magenta/models/svg_vae/svg_utils.py:108-145](), [magenta/models/svg_vae/svg_utils.py:146-193]()

### Vector Representation

The SVG paths are represented as sequences of command vectors:

```
[command_type, rx, ry, large_arc_flag, sweep_flag, x1, y1, x2, y2, x, y]
```

Where:
- `command_type` indicates the SVG path command (M, L, C, etc.)
- The remaining values are command-specific arguments
- Arguments not used by a particular command are set to 0

Sources: [magenta/models/svg_vae/svg_utils.py:374-405]()

### GlyphAzzn Dataset Processing

The SVG VAE component includes a pipeline for processing glyphs (character icons) into a training dataset:

```mermaid
flowchart TD
    A["Raw Glyph Data<br>(Parquet Format)"] --> B["Filter Valid Glyphs"]
    B --> C["Convert to Path"]
    C --> D["Filter by Path Length"]
    D --> E["Process & Convert"]
    E --> F["TFRecord Output"]
    
    G["TFRecord Dataset"] --> H["Compute Statistics"]
    H --> I["Mean & Standard Deviation"]
```

Sources: [magenta/models/svg_vae/datagen_beam.py:195-210](), [magenta/models/svg_vae/datagen_beam.py:213-224]()

## Training a SketchRNN Model

### Dataset Preparation

SketchRNN can be trained on any dataset of vector drawings. The most commonly used dataset is the Quick, Draw! dataset, which contains millions of drawings across hundreds of categories.

Data formats supported:
- `.npz` files containing stroke-3 format data
- Each file typically contains train/valid/test splits

```
Dataset structure:
{
  'train': [stroke_data_1, stroke_data_2, ...],  # Training examples
  'valid': [stroke_data_1, stroke_data_2, ...],  # Validation examples
  'test': [stroke_data_1, stroke_data_2, ...]    # Test examples
}
```

Sources: [magenta/models/sketch_rnn/sketch_rnn_train.py:109-143]()

### Model Hyperparameters

Key hyperparameters for SketchRNN include:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `dec_rnn_size` | Size of decoder LSTM | 512 |
| `enc_rnn_size` | Size of encoder LSTM | 256 |
| `z_size` | Dimensionality of latent vector | 128 |
| `num_mixture` | Number of Gaussian mixtures | 20 |
| `batch_size` | Batch size for training | 100 |
| `learning_rate` | Initial learning rate | 0.001 |
| `kl_weight` | Weight of KL divergence loss | 0.5 |
| `kl_weight_start` | Initial KL weight when annealing | 0.01 |
| `kl_decay_rate` | KL annealing decay rate | 0.99995 |
| `grad_clip` | Gradient clipping threshold | 1.0 |

Sources: [magenta/models/sketch_rnn/model.py:30-63]()

### Running the Training Script

To train a SketchRNN model:

```bash
python magenta/models/sketch_rnn/sketch_rnn_train.py \
  --data_dir=/path/to/dataset \
  --log_root=/path/to/save/model \
  --hparams="dec_rnn_size=512,enc_rnn_size=256"
```

Training progress is monitored through TensorBoard metrics:

- Train/Valid/Eval cost
- Reconstruction cost
- KL divergence cost
- Learning rate and KL weight

Sources: [magenta/models/sketch_rnn/sketch_rnn_train.py:456-470]()

## Generating Sketches with SketchRNN

SketchRNN can generate sketches in several ways:

1. **Unconditional generation**: Generate sketches from random points in the latent space
2. **Conditional generation**: Generate sketches based on a partial input sketch
3. **Interpolation**: Generate sketches that smoothly transition between two input sketches

The sampling procedure works as follows:

```mermaid
flowchart TD
    A["Starting Point<br>(Random z or Encoded Input)"] --> B["Initialize LSTM State"]
    B --> C["Generate First Point"]
    C --> D["Feed Output as Next Input"]
    D --> |"Repeat for desired length"| C
    
    subgraph "For Each Step"
        E["Current Point"] --> F["LSTM Cell"]
        F --> G["MDN Parameters"]
        G --> H["Sample from Mixture"]
        H --> I["Next Point"]
    end
```

Sources: [magenta/models/sketch_rnn/model.py:360-456]()

### Sampling Parameters

| Parameter | Description |
|-----------|-------------|
| `temperature` | Controls randomness (higher = more random) |
| `greedy_mode` | If true, always pick most likely outcome |
| `seq_len` | Number of points to generate |
| `z` | Latent vector to condition generation (optional) |

Sources: [magenta/models/sketch_rnn/model.py:360-362]()

## Integration with SVG Processing

The SVG processing utilities in Magenta can be used to:

1. Preprocess SVG data for training models
2. Render SVG paths as images
3. Convert between different SVG representations
4. Canonicalize SVG paths for consistent processing

Example of rendering process:

```mermaid
flowchart LR
    A["SVG Path Commands"] --> B["Parse Commands"]
    B --> C["Render Cubic Beziers"]
    B --> D["Render Lines"]
    C --> E["Image Canvas"]
    D --> E
```

Sources: [magenta/models/svg_vae/svg_utils.py:457-547]()

## Applications and Use Cases

The image and sketch generation models in Magenta have several creative applications:

1. **Sketch completion**: Complete a partial sketch drawn by a user
2. **Style transfer**: Transfer the style of one sketch to another
3. **Interpolation**: Create smooth transitions between different sketches
4. **Design exploration**: Generate variations of design elements
5. **Creative assistants**: Aid in the design process by suggesting completions or variations

## Related Components

Magenta's image and sketch generation capabilities connect with other components:

1. **Music Generation Models**: Both use similar sequence modeling approaches
2. **Interfaces and Tools**: The generated visual content can be used in interactive applications
3. **MIDI Interfaces**: Visual outputs can be mapped to musical events

For more details on specific components:
- [Image Stylization](#6.1) - For neural style transfer techniques
- [Sketch RNN](#6.2) - For detailed documentation of the Sketch RNN model

Sources: [magenta/models/sketch_rnn/model.py](), [magenta/models/svg_vae/svg_utils.py]()

---

# Page: Image Stylization

# Image Stylization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magenta/models/image_stylization/image_stylization_convert_tflite.py](magenta/models/image_stylization/image_stylization_convert_tflite.py)
- [magenta/models/image_stylization/image_stylization_create_dataset.py](magenta/models/image_stylization/image_stylization_create_dataset.py)
- [magenta/models/image_stylization/image_stylization_evaluate.py](magenta/models/image_stylization/image_stylization_evaluate.py)
- [magenta/models/image_stylization/image_stylization_finetune.py](magenta/models/image_stylization/image_stylization_finetune.py)
- [magenta/models/image_stylization/image_stylization_train.py](magenta/models/image_stylization/image_stylization_train.py)
- [magenta/models/image_stylization/image_stylization_transform.py](magenta/models/image_stylization/image_stylization_transform.py)
- [magenta/models/image_stylization/image_utils.py](magenta/models/image_stylization/image_utils.py)
- [magenta/models/image_stylization/learning.py](magenta/models/image_stylization/learning.py)
- [magenta/models/image_stylization/model.py](magenta/models/image_stylization/model.py)
- [magenta/models/image_stylization/sample_images/benchmark.png](magenta/models/image_stylization/sample_images/benchmark.png)

</details>



## Purpose and Scope

The Image Stylization system in Magenta implements neural style transfer capabilities, allowing users to apply artistic styles to images. This system supports training models on multiple artistic styles, mixing styles during inference, and fine-tuning on new styles. This document explains the architecture, training process, inference methods, and utilities provided by the image stylization module.

For related image generation techniques like vector drawings, see [Sketch RNN](#6.2).

Sources: [magenta/models/image_stylization/model.py](), [magenta/models/image_stylization/image_stylization_transform.py]()

## System Architecture

The Image Stylization system is built around a transformer network that maps content images to stylized images. It uses conditional instance normalization to support multiple styles within a single model.

```mermaid
flowchart TD
    subgraph "Data Preparation"
        A["Style Images"] --> B["image_stylization_create_dataset.py"]
        B --> C["Style TFRecord Dataset"]
        D["Content Images"] --> E["ImageNet Dataset"]
    end
    
    subgraph "Training"
        C --> F["image_stylization_train.py"]
        E --> F
        F --> G["Trained Model Checkpoint"]
    end
    
    subgraph "Inference"
        H["Input Image"] --> I["image_stylization_transform.py"]
        G --> I
        I --> J["Stylized Output Image"]
    end
    
    subgraph "Evaluation"
        G --> K["image_stylization_evaluate.py"]
        K --> L["Style Grid/Learning Curves"]
    end
    
    subgraph "Mobile Deployment"
        G --> M["image_stylization_convert_tflite.py"]
        M --> N["TensorFlow Lite Model"]
    end
```

Sources: [magenta/models/image_stylization/image_stylization_create_dataset.py](), [magenta/models/image_stylization/image_stylization_train.py](), [magenta/models/image_stylization/image_stylization_transform.py](), [magenta/models/image_stylization/image_stylization_evaluate.py](), [magenta/models/image_stylization/image_stylization_convert_tflite.py]()

### Transformer Network Architecture

The transformer network in the Image Stylization system is defined in the `transform` function and consists of three main parts: contraction layers, residual blocks, and expansion layers.

```mermaid
flowchart LR
    A["Content Image"] --> B["Transformer Network"]
    B --> Z["Stylized Image"]
    
    subgraph "model.transform()"
        subgraph "contract scope"
            C["conv2d(9x9, 32)"] --> D["conv2d(3x3, 64)"] --> E["conv2d(3x3, 128)"]
        end
        
        subgraph "residual scope"
            F["residual_block(3, 'residual1')"] --> G["residual_block(3, 'residual2')"] --> H["residual_block(3, 'residual3')"] --> I["residual_block(3, 'residual4')"] --> J["residual_block(3, 'residual5')"]
        end
        
        subgraph "expand scope"
            K["upsampling(3x3, 64)"] --> L["upsampling(3x3, 32)"] --> M["upsampling(9x9, 3)"]
        end
        
        E --> F
        J --> K
    end
```

The transformer network uses mirror padding instead of zero padding for convolutions, and nearest-neighbor upsampling followed by convolution instead of transposed convolutions. This design choice produces smoother results without checkerboard artifacts.

Sources: [magenta/models/image_stylization/model.py:21-66]()

### Conditional Instance Normalization

To support multiple styles in a single model, the system uses conditional instance normalization. This technique applies different normalization parameters based on the style being applied.

The normalization parameters (scale and shift) are learned for each style during training. During inference, these parameters can be interpolated to create mixtures of styles.

Sources: [magenta/models/image_stylization/ops.py]()

## Data Processing

### Style Dataset Creation

The system uses a dataset of style images, where each style is associated with a unique label and precomputed Gram matrices from a VGG16 network. The `image_stylization_create_dataset.py` script processes style images and creates a TFRecord file containing:

1. The raw image data as JPEG
2. A unique style label
3. Precomputed Gram matrices for various layers of VGG16

```mermaid
flowchart TD
    A["Style Images"] --> B["load_np_image()"]
    B --> C["precompute_gram_matrices()"]
    C --> D["VGG16 Network"]
    D --> E["Gram Matrices"]
    
    B --> F["JPEG Encoding"]
    F --> G["TFRecord Writer"]
    E --> G
    H["Style Label"] --> G
    G --> I["Style Dataset File"]
```

The precomputed Gram matrices represent the style characteristics and are used during training to calculate style loss.

Sources: [magenta/models/image_stylization/image_stylization_create_dataset.py:15-102](), [magenta/models/image_stylization/image_utils.py:127-224]()

### Image Processing Utilities

The `image_utils.py` module provides various utility functions for:

1. Loading and saving images
2. Processing images for training and inference
3. Creating image grids for visualization
4. Handling input/output operations for evaluation

Key functions include:

- `style_image_inputs()`: Loads style images and their Gram matrices
- `imagenet_inputs()`: Loads content images from ImageNet
- `load_image()`: Loads and preprocesses an individual image
- `save_np_image()`: Saves a processed image to disk
- `form_image_grid()`: Arranges multiple images into a grid for visualization

Sources: [magenta/models/image_stylization/image_utils.py:15-756]()

## Training Process

### Loss Function

The training process minimizes a combination of content loss and style loss:

```mermaid
flowchart TD
    A["Content Image"] --> B["Transformer Network"]
    B --> C["Stylized Image"]
    
    A --> D["VGG16 Network"]
    C --> E["VGG16 Network (shared weights)"]
    
    D --> F["Content Features"]
    E --> G["Stylized Features"]
    
    F --> H["Content Loss"]
    G --> H
    
    I["Style Gram Matrices"] --> J["Style Loss"]
    G --> J
    
    H --> K["Total Loss"]
    J --> K
    
    K --> L["Optimizer"]
    L --> B
```

- **Content Loss**: Computes the mean squared error between feature representations of the content image and the stylized image in selected layers of VGG16.
- **Style Loss**: Computes the mean squared error between Gram matrices of the stylized image and the style image(s) in selected layers of VGG16.

The default content and style weights are:
- Content: VGG16/conv3 with weight 1.0
- Style: VGG16/conv1, conv2, conv3, and conv4 with weight 1e-4

Sources: [magenta/models/image_stylization/learning.py:15-198](), [magenta/models/image_stylization/image_stylization_train.py:15-151]()

### Training Configuration

The training script `image_stylization_train.py` handles the training process with the following configurable parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `num_styles` | Number of styles to train | Required |
| `alpha` | Width multiplier for the network | 1.0 |
| `batch_size` | Number of images per batch | 16 |
| `image_size` | Size to resize images to | 256 |
| `learning_rate` | Learning rate for Adam optimizer | 1e-3 |
| `train_steps` | Number of training steps | 40000 |
| `content_weights` | Weights for content loss layers | `{"vgg_16/conv3": 1.0}` |
| `style_weights` | Weights for style loss layers | `{"vgg_16/conv1": 1e-4, ...}` |

During training, the model randomly selects style images from the style dataset and content images from ImageNet. It then computes the content and style losses and updates the model parameters using the Adam optimizer.

Sources: [magenta/models/image_stylization/image_stylization_train.py:15-151]()

### Finetuning

For efficiency, the system supports finetuning a pretrained model on new styles by only updating the instance normalization parameters. The `image_stylization_finetune.py` script handles this process, which is much faster than training from scratch.

```python
# Extract instance normalization variables
instance_norm_vars = [var for var in slim.get_variables('transformer')
                     if 'InstanceNorm' in var.name]
# Extract other variables
other_vars = [var for var in slim.get_variables('transformer')
             if 'InstanceNorm' not in var.name]
```

This approach allows adapting a model to new styles quickly while preserving the learned features from the original training.

Sources: [magenta/models/image_stylization/image_stylization_finetune.py:15-162]()

## Inference and Deployment

### Generating Stylized Images

The `image_stylization_transform.py` script provides the ability to stylize images using a trained model. It supports two modes:

1. Applying multiple styles individually:
   ```
   _multiple_images(image, which_styles, output_dir)
   ```

2. Creating a linear combination of styles:
   ```
   _multiple_styles(image, which_styles, output_dir)
   ```

The style mixture is controlled by specifying weights for each style in the `which_styles` parameter, which can be either a list of style indices or a dictionary mapping style indices to weights.

```mermaid
flowchart TD
    A["Input Image"] --> B{"Style Mixing Mode"}
    
    B -->|"List of styles"| C["_multiple_images()"]
    B -->|"Style weight dictionary"| D["_multiple_styles()"]
    
    C --> E["Apply each style"]
    D --> F["_style_mixture()"]
    F --> G["weighted_instance_norm"]
    G --> H["model.transform()"]
    
    E --> I["Multiple Output Images"]
    H --> J["Combined Style Output"]
```

Sources: [magenta/models/image_stylization/image_stylization_transform.py:15-148]()

### Mobile Deployment

The system supports converting trained models to TensorFlow Lite format for mobile deployment using the `image_stylization_convert_tflite.py` script. The conversion process involves:

1. Exporting the trained model to SavedModel format
2. Converting the SavedModel to TensorFlow Lite format
3. Optional quantization to reduce model size

```mermaid
flowchart LR
    A["Trained Checkpoint"] --> B["_export_to_saved_model()"]
    B --> C["SavedModel Directory"]
    C --> D["_convert_to_tflite()"]
    E["Quantization Flag"] --> D
    D --> F["TensorFlow Lite Model File"]
```

The converted model takes an input image and style weights as inputs and produces a stylized image.

Sources: [magenta/models/image_stylization/image_stylization_convert_tflite.py:15-138]()

## Evaluation

The `image_stylization_evaluate.py` script provides tools for evaluating trained models. It offers two main functionalities:

1. **Style Grid**: Generates a grid of images showing different content sources (training examples, evaluation images, random noise, and optionally style images) transformed with different styles.

2. **Learning Curves**: Evaluates content and style losses for all styles and generates metrics over time.

The evaluation process uses fixed evaluation images to provide consistent comparisons between different models or training stages.

Sources: [magenta/models/image_stylization/image_stylization_evaluate.py:15-200]()

## Usage Examples

### Training a New Model

To train a new model with multiple styles:

1. Create a style dataset:
   ```
   python -m magenta.models.image_stylization.image_stylization_create_dataset \
     --style_files="/path/to/style/images/*.jpg" \
     --output_file="/path/to/style_dataset.tfrecord"
   ```

2. Train the model:
   ```
   python -m magenta.models.image_stylization.image_stylization_train \
     --train_dir="/path/to/train_dir" \
     --style_dataset_file="/path/to/style_dataset.tfrecord" \
     --num_styles=10
   ```

3. Generate stylized images:
   ```
   python -m magenta.models.image_stylization.image_stylization_transform \
     --checkpoint="/path/to/train_dir" \
     --input_image="/path/to/content/image.jpg" \
     --output_dir="/path/to/output" \
     --output_basename="stylized" \
     --which_styles="{0: 0.5, 1: 0.5}"
   ```

Sources: [magenta/models/image_stylization/image_stylization_transform.py:15-148](), [magenta/models/image_stylization/image_stylization_train.py:15-151](), [magenta/models/image_stylization/image_stylization_create_dataset.py:15-102]()

### Converting to TensorFlow Lite

To convert a trained model to TensorFlow Lite:

```
python -m magenta.models.image_stylization.image_stylization_convert_tflite \
  --checkpoint="/path/to/train_dir" \
  --output_model="/path/to/tflite_model.tflite" \
  --num_styles=10 \
  --image_size=384
```

Sources: [magenta/models/image_stylization/image_stylization_convert_tflite.py:15-138]()

## Limitations and Considerations

1. **Image Size**: Larger images require more memory but produce higher quality results.
2. **Style Weights**: The default style weights (1e-4) might need adjustment for certain styles.
3. **Number of Styles**: Training on many styles simultaneously might reduce the distinctiveness of each style.
4. **Finetuning**: Only updates instance normalization parameters, which might not be sufficient for significantly different styles.

Sources: [magenta/models/image_stylization/image_stylization_train.py:15-151](), [magenta/models/image_stylization/image_stylization_finetune.py:15-162]()

---

# Page: Sketch RNN

# Sketch RNN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magenta/models/arbitrary_image_stylization/README.md](magenta/models/arbitrary_image_stylization/README.md)
- [magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_build_mobilenet_model.py](magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_build_mobilenet_model.py)
- [magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_train_mobile.py](magenta/models/arbitrary_image_stylization/arbitrary_image_stylization_train_mobile.py)
- [magenta/models/arbitrary_image_stylization/nza_model.py](magenta/models/arbitrary_image_stylization/nza_model.py)
- [magenta/models/image_stylization/README.md](magenta/models/image_stylization/README.md)
- [magenta/models/image_stylization/imagenet_data.py](magenta/models/image_stylization/imagenet_data.py)
- [magenta/models/nsynth/README.md](magenta/models/nsynth/README.md)
- [magenta/models/performance_rnn/README.md](magenta/models/performance_rnn/README.md)
- [magenta/models/rl_tuner/README.md](magenta/models/rl_tuner/README.md)
- [magenta/models/sketch_rnn/README.md](magenta/models/sketch_rnn/README.md)
- [magenta/models/sketch_rnn/model.py](magenta/models/sketch_rnn/model.py)
- [magenta/models/sketch_rnn/sketch_rnn_train.py](magenta/models/sketch_rnn/sketch_rnn_train.py)
- [magenta/models/sketch_rnn/utils.py](magenta/models/sketch_rnn/utils.py)
- [magenta/models/svg_vae/datagen_beam.py](magenta/models/svg_vae/datagen_beam.py)
- [magenta/models/svg_vae/svg_utils.py](magenta/models/svg_vae/svg_utils.py)

</details>



Sketch RNN is a sequence-to-sequence variational autoencoder (VAE) for generating and manipulating vector drawings. This generative model can learn to encode and decode vector images using recurrent neural networks, enabling various creative applications like generating new sketches, interpolating between existing drawings, and completing partially drawn images.

## Overview

Sketch RNN is a deep learning model designed to learn and generate vector drawings represented as sequences of pen strokes. Unlike pixel-based image generation models, Sketch RNN works with vector data, preserving the sequential nature of how humans draw. The model was introduced in the paper "A Neural Representation of Sketch Drawings" and is implemented as part of the Magenta project.

```mermaid
flowchart TD
    A["Input Vector Drawing"] --> B["Encoder RNN"]
    B --> C["Latent Vector z"]
    C --> D["Decoder RNN"]
    D --> E["Generated Vector Drawing"]
    
    subgraph "Sketch RNN System"
    B
    C
    D
    end
```

Sources: [magenta/models/sketch_rnn/README.md:1-160]()/[magenta/models/sketch_rnn/model.py:15-66]()

## Model Architecture

Sketch RNN follows a sequence-to-sequence VAE architecture with the following key components:

```mermaid
flowchart LR
    A["Input Drawing\n(stroke-5 format)"] --> B["Bi-directional Encoder"]
    B --> C["mu, sigma"]
    C --> D["Latent Vector z"]
    D --> E["Autoregressive\nMixture-Density Decoder"]
    E --> F["Output Drawing\n(stroke-5 format)"]
    
    subgraph "Encoder"
        B
        C
    end
    
    subgraph "Latent Space"
        D
    end
    
    subgraph "Decoder"
        E
    end
    
    G["Reparameterization\nTrick (sampling)"] -.-> D
```

1. **Encoder**: A bi-directional RNN (LSTM, LayerNormLSTM, or HyperLSTM) that encodes input drawings into a latent space
2. **Latent Vector**: A vector z with dimension z_size (typically 128) that captures drawing characteristics
3. **Decoder**: An autoregressive mixture-density RNN that generates drawings from the latent vector

The model uses different RNN cell types based on configuration:

| Parameter  | Options                      | Description                                    |
|------------|------------------------------|------------------------------------------------|
| enc_model  | lstm, layer_norm, hyper      | Type of RNN cell for encoder                   |
| dec_model  | lstm, layer_norm, hyper      | Type of RNN cell for decoder                   |
| enc_rnn_size| Default: 256                | Size of encoder RNN                            |
| dec_rnn_size| Default: 512                | Size of decoder RNN                            |
| z_size     | Default: 128                 | Dimension of latent vector                     |

Sources: [magenta/models/sketch_rnn/model.py:15-117]()/[magenta/models/sketch_rnn/README.md:15-24]()

## Data Representation

Sketch RNN works with vector drawings encoded as sequences of strokes. The model uses two main formats:

### Stroke-3 Format
Each point is represented as a 3-tuple:
- ∆x: Change in x-coordinate
- ∆y: Change in y-coordinate
- p: Pen state (1 if pen is lifted after this point, 0 otherwise)

### Stroke-5 Format
Each point is represented as a 5-tuple:
- ∆x: Change in x-coordinate
- ∆y: Change in y-coordinate
- p₁: 1 if pen is still drawing, 0 otherwise
- p₂: 1 if pen is lifted after this point, 0 otherwise
- p₃: 1 if the drawing is finished after this point, 0 otherwise

```mermaid
graph TD
    A["Vector Drawing"] --> B["Stroke-3 Format\n(∆x, ∆y, pen_state)"]
    B --> C["Stroke-5 Format\n(∆x, ∆y, p₁, p₂, p₃)"]
    C --> D["Model Input\n(with start token)"]
    
    E["to_big_strokes()"] -.-> C
    F["DataLoader.pad_batch()"] -.-> D
```

The model internally converts between these formats as needed. The final input to the model is the stroke-5 format with a special start token `[0, 0, 1, 0, 0]` prefixed to the sequence, and the sequence is padded to a common maximum length.

Sources: [magenta/models/sketch_rnn/utils.py:56-67]()/[magenta/models/sketch_rnn/utils.py:174-186]()/[magenta/models/sketch_rnn/README.md:56-67]()

## Training Process

Sketch RNN is trained using a combination of reconstruction loss and KL divergence loss:

```mermaid
flowchart TD
    A["Input Drawing"] --> B["DataLoader"]
    B --> C["Encoder"] 
    C --> D["Latent Vector z"]
    D --> E["Decoder"]
    E --> F["Generated Drawing"]
    
    F --> G["Reconstruction Loss"]
    C --> H["KL Divergence Loss"]
    
    G --> I["Total Loss"]
    H --> I
    
    I --> J["Optimizer"]
    J --> K["Update Model Parameters"]
    
    subgraph "sketch_rnn_train.py"
        B
        I
        J
        K
    end
    
    subgraph "model.py"
        C
        D
        E
        G
        H
    end
```

The training process involves:

1. **Data Loading**: The `DataLoader` class handles loading and preprocessing stroke data
2. **Loss Calculation**: 
   - Reconstruction loss measures how well the decoder reproduces the input
   - KL divergence loss ensures the latent space follows a Gaussian distribution
3. **Optimization**: Adam optimizer with gradient clipping
4. **Evaluation**: Periodically evaluate on validation and test sets

Key training parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| batch_size | 100 | Minibatch size |
| learning_rate | 0.001 | Initial learning rate |
| decay_rate | 0.9999 | Learning rate decay per minibatch |
| grad_clip | 1.0 | Gradient clipping value |
| kl_weight | 0.5 | Weight of KL loss in the loss equation |
| kl_tolerance | 0.2 | Level of KL loss at which to stop optimizing for KL |
| num_steps | 10000000 | Total number of training steps |
| save_every | 500 | Number of batches between checkpoints |

Sources: [magenta/models/sketch_rnn/sketch_rnn_train.py:210-420]()/[magenta/models/sketch_rnn/model.py:342-357]()

## Data Augmentation

Sketch RNN includes two data augmentation techniques to improve model generalization:

1. **Random Scaling**: Randomly scale the size of training images
2. **Point Dropping**: Randomly drop points within line segments while maintaining visual similarity

```mermaid
flowchart LR
    A["Raw Vector Drawing"] --> B["Random Scaling\nrandom_scale_factor"]
    B --> C["Point Dropping\naugment_stroke_prob"]
    C --> D["Augmented Drawing"]
    D --> E["Model Training"]
```

These techniques are particularly useful for small datasets to prevent overfitting. The augmentation parameters can be set through `random_scale_factor` and `augment_stroke_prob`.

Sources: [magenta/models/sketch_rnn/README.md:23-26]()/[magenta/models/sketch_rnn/utils.py:102-124]()/[magenta/models/sketch_rnn/utils.py:252-262]()

## Sampling and Generation

Sketch RNN can generate new vector drawings using the sampling process:

```mermaid
flowchart LR
    A["Random or Encoded\nLatent Vector z"] --> B["Initial State"]
    B --> C["Decoder RNN\nAutoregressive Sampling"]
    C --> D["Mixture Density\nNetwork (MDN)"]
    D --> E["Sample from\nGaussian Mixture"]
    E --> F["Next Stroke Point"]
    F --> G["Final Drawing"]
    
    F -- "Feed back" --> C
    
    H["Temperature\nParameter"] -.-> E
    I["Greedy Mode\nParameter"] -.-> E
```

The `sample` function in [magenta/models/sketch_rnn/model.py:360-456]() implements this generation process. Key parameters include:

- `temperature`: Controls randomness (higher values = more random outputs)
- `greedy_mode`: When True, always selects the most likely next point

The output is a sequence of strokes in stroke-3 format that can be rendered into a vector drawing.

Sources: [magenta/models/sketch_rnn/model.py:360-456]()/[magenta/models/sketch_rnn/README.md:137-138]()

## Key Components

### Model Class

The `Model` class in [magenta/models/sketch_rnn/model.py:66-359]() is the core implementation of Sketch RNN. It defines:

- `encoder`: Encodes input drawings into a latent space
- `build_model`: Sets up the model architecture
- Training operations with KL annealing

### DataLoader

The `DataLoader` class in [magenta/models/sketch_rnn/utils.py:198-331]() handles:

- Loading and normalizing stroke data
- Data augmentation
- Converting between different stroke formats
- Batching and padding sequences

### Training Process

The training process is implemented in [magenta/models/sketch_rnn/sketch_rnn_train.py:246-420]() and involves:

1. Loading the dataset
2. Setting up the model
3. Training with periodic evaluation
4. Saving checkpoints

## Usage Examples

### Training a Model

```
sketch_rnn_train --log_root=checkpoint_path --data_dir=dataset_path --hparams="data_set=[dataset_filename.npz]"
```

You can customize training with hyperparameters:
```
sketch_rnn_train --log_root=models/custom_model --data_dir=datasets/custom_dataset --hparams="dec_model=hyper,dec_rnn_size=1024,enc_model=layer_norm,enc_rnn_size=512,z_size=128"
```

### Generating Drawings

Generated drawings can be created by sampling from a trained model:

```python
# Load model
model_params, eval_model_params, sample_model_params = load_model(model_dir)

# Sample from model
strokes, _ = sample(sess, sample_model_params, seq_len=250, temperature=0.8)
```

The sampled strokes can then be rendered into a vector drawing for visualization.

Sources: [magenta/models/sketch_rnn/README.md:33-39]()/[magenta/models/sketch_rnn/sketch_rnn_train.py:456-470]()

## Integration with Magenta

Sketch RNN is part of the Magenta project's image and sketch generation capabilities:

```mermaid
flowchart TB
    A["Magenta"] --> B["Core Infrastructure"]
    A --> C["Music Generation Models"]
    A --> D["Image/Sketch Generation Models"]
    
    D --> E["Sketch RNN"]
    D --> F["Image Stylization"]
    D --> G["Arbitrary Image Stylization"]
    
    E --> H["Vector Drawing Generation"]
    E --> I["Drawing Interpolation"]
    E --> J["Drawing Completion"]
    
    K["sketch_rnn_train.py"] -.-> E
    L["model.py"] -.-> E
    M["utils.py"] -.-> E
```

While other Magenta models like MusicVAE focus on music generation, Sketch RNN specializes in vector drawing generation. It can be used in creative applications through the provided API or through interactive tools like the Jupyter notebook examples.

Sources: [magenta/models/sketch_rnn/README.md:1-15]()

---

# Page: Interfaces and Tools

# Interfaces and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magenta/interfaces/midi/README.md](magenta/interfaces/midi/README.md)
- [magenta/interfaces/midi/magenta_midi.py](magenta/interfaces/midi/magenta_midi.py)
- [magenta/interfaces/midi/midi_clock.py](magenta/interfaces/midi/midi_clock.py)
- [magenta/interfaces/midi/midi_hub.py](magenta/interfaces/midi/midi_hub.py)
- [magenta/interfaces/midi/midi_hub_test.py](magenta/interfaces/midi/midi_hub_test.py)
- [magenta/interfaces/midi/midi_interaction.py](magenta/interfaces/midi/midi_interaction.py)

</details>



This section documents the interfaces and tools provided by Magenta for working with its generative models in real-time, with a particular focus on MIDI integration. These components enable musicians and developers to interact with Magenta models in live performance, creative applications, and experimental settings.

## Overview of Magenta Interfaces

Magenta provides several interfaces for interacting with its generative models, with MIDI being the primary real-time interface. The interfaces allow for capturing musical input, processing it through Magenta models, and outputting the generated responses.

```mermaid
graph TD
    A["Magenta Interfaces"] --> B["MIDI Interface"]
    A --> C["API/Library Integration"]
    A --> D["Command Line Tools"]
    
    B --> B1["MidiHub"]
    B --> B2["Interaction Patterns"]
    B --> B3["MIDI I/O"]
    
    C --> C1["Python API"]
    C --> C2["TensorFlow Integration"]
    
    D --> D1["magenta_midi"]
    D --> D2["midi_clock"]
    
    B2 --> B2a["Call and Response"]
    B3 --> B3a["Physical MIDI Devices"]
    B3 --> B3b["Virtual MIDI Ports"]
```

Sources: [magenta/interfaces/midi/README.md:1-20](), [magenta/interfaces/midi/magenta_midi.py:15-30]()

## MIDI Interface Architecture

The MIDI interface is built around a core set of classes that handle different aspects of MIDI communication and processing. The central component is the `MidiHub` class, which coordinates MIDI I/O operations, message routing, and interaction patterns.

```mermaid
classDiagram
    MidiHub --> MidiCaptor
    MidiHub --> MidiPlayer
    MidiHub --> Metronome
    MidiCaptor <|-- MonophonicMidiCaptor
    MidiCaptor <|-- PolyphonicMidiCaptor
    MidiSignal -- MidiHub
    MidiInteraction <|-- CallAndResponseMidiInteraction
    CallAndResponseMidiInteraction -- MidiHub
    
    class MidiHub {
      +input_ports
      +output_ports
      +texture_type
      +start_capture()
      +start_playback()
      +start_metronome()
    }
    
    class MidiCaptor {
      +captured_sequence
      +capture_message()
      +iterate()
      +register_callback()
    }
    
    class MidiPlayer {
      +update_sequence()
      +stop()
    }
    
    class Metronome {
      +update()
      +stop()
    }
    
    class MidiSignal {
      +to_message()
    }
    
    class MidiInteraction {
      +run()
      +stop()
    }
    
    class CallAndResponseMidiInteraction {
      +_generate()
    }
```

Sources: [magenta/interfaces/midi/midi_hub.py:15-30](), [magenta/interfaces/midi/midi_hub.py:854-936]()

### MidiHub

The `MidiHub` class is the central component that manages all MIDI communication. It handles:

- Connecting to input and output MIDI ports
- Capturing MIDI input
- Playing back generated sequences
- Handling signal processing
- Managing texture types (monophonic or polyphonic)

```python
hub = midi_hub.MidiHub(
    input_midi_ports,  # List of input ports
    output_midi_ports,  # List of output ports
    texture_type,      # TextureType.MONOPHONIC or TextureType.POLYPHONIC
    passthrough=True,  # Whether to pass input through to output
    playback_channel=0, # MIDI channel for playback
    playback_offset=0.0 # Time offset for playback
)
```

The `MidiHub` provides methods for capturing sequences, playing back sequences, and managing timing through a metronome:

```python
# Start capturing MIDI input
captor = hub.start_capture(qpm, start_time)

# Play a sequence
player = hub.start_playback(sequence, allow_updates=False)

# Start a metronome
hub.start_metronome(qpm, start_time)
```

Sources: [magenta/interfaces/midi/midi_hub.py:854-936](), [magenta/interfaces/midi/midi_hub.py:58-66]()

### MidiSignal

The `MidiSignal` class represents MIDI events that can be used as signals for controlling interactions. It provides a way to match specific MIDI messages like control changes or note events:

```python
# Create a signal for a specific note on event
note_on_signal = MidiSignal(type='note_on', note=60)

# Create a signal for a control change
control_signal = MidiSignal(type='control_change', control=1, value=127)

# Create a signal from an existing MIDI message
message_signal = MidiSignal(msg=mido_message)
```

Sources: [magenta/interfaces/midi/midi_hub.py:68-176]()

### MidiCaptor

The `MidiCaptor` class and its subclasses (`MonophonicMidiCaptor` and `PolyphonicMidiCaptor`) handle the capture of MIDI input into `NoteSequence` objects. They run as separate threads and process incoming MIDI messages according to different texture rules:

```mermaid
flowchart TD
    A["MIDI Input"] --> B["MidiHub"]
    B --> C["MidiCaptor"]
    C --> D["Capture Messages"]
    D --> E["Process by Texture Type"]
    E --> F1["MonophonicMidiCaptor\n(One note at a time)"]
    E --> F2["PolyphonicMidiCaptor\n(Multiple notes at a time)"]
    F1 --> G["NoteSequence"]
    F2 --> G
```

The `MidiCaptor` can be configured to:
- Stop on a specific signal
- Stop at a specific time
- Provide callbacks on specific signals
- Iterate over captured sequences at regular intervals

Sources: [magenta/interfaces/midi/midi_hub.py:432-773](), [magenta/interfaces/midi/midi_hub.py:776-845]()

### MidiPlayer

The `MidiPlayer` class handles the playback of `NoteSequence` objects through MIDI output. It:

- Runs as a separate thread
- Sends MIDI messages based on the timing information in the sequence
- Can update the sequence being played in real-time (if `allow_updates=True`)
- Handles proper note-off events for clean playback

Sources: [magenta/interfaces/midi/midi_hub.py:280-429]()

### Metronome

The `Metronome` class provides timing functionality:

```mermaid
sequenceDiagram
    participant H as "MidiHub"
    participant M as "Metronome"
    participant O as "MIDI Output"
    
    H->>M: start_metronome(qpm, start_time)
    activate M
    loop Until stopped
        M->>M: Calculate next tick time
        M->>M: Sleep until tick time
        M->>O: Send tick message
        M->>M: Sleep for duration
        M->>O: Send note-off message
    end
    H->>M: stop()
    deactivate M
```

The metronome can be customized with:
- Different QPM (quarters per minute)
- Custom start time
- Different signals for different beat positions
- Channel selection

Sources: [magenta/interfaces/midi/midi_hub.py:179-277]()

## Call and Response Interaction

The primary interaction pattern supported by Magenta's MIDI interfaces is "Call and Response," implemented in the `CallAndResponseMidiInteraction` class. This pattern allows a user to play a phrase (the "call"), which is then used as input to a model that generates a response.

```mermaid
flowchart LR
    A["Human\nPerformer"] -->|"Play 'Call' Phrase"| B["MidiHub"]
    B -->|"Capture Input"| C["MidiCaptor"]
    C -->|"Captured NoteSequence"| D["CallAndResponseMidiInteraction"]
    D -->|"Input Sequence"| E["SequenceGenerator"]
    E -->|"Generated Response"| D
    D -->|"Response Sequence"| F["MidiPlayer"]
    F -->|"MIDI Output"| G["Synthesizer/DAW"]
```

The Call and Response interaction:

1. Captures MIDI input ("call") from the performer
2. Detects when the call has ended (via silence, signal, or max duration)
3. Passes the captured sequence to a SequenceGenerator model
4. Receives a generated response sequence
5. Plays back the response sequence
6. Returns to the listening state for the next call

This cycle can be controlled with various parameters:
- Minimum/maximum listen duration
- Response duration
- Temperature for generation
- Looping behavior
- Clock synchronization

Sources: [magenta/interfaces/midi/midi_interaction.py:142-521](), [magenta/interfaces/midi/README.md:173-192]()

## Command Line Tools

Magenta provides command-line tools for working with MIDI interfaces:

### magenta_midi

The `magenta_midi` tool provides a command-line interface for setting up Call and Response interactions with Magenta models:

```
magenta_midi \
  --input_ports=YOUR_MIDI_INPUT \
  --output_ports=YOUR_MIDI_OUTPUT \
  --bundle_files=PATH_TO_BUNDLE.mag
```

Key parameters include:

| Parameter | Description |
|-----------|-------------|
| `--input_ports` | Comma-separated list of MIDI input ports |
| `--output_ports` | Comma-separated list of MIDI output ports |
| `--bundle_files` | Comma-separated list of bundle file paths |
| `--qpm` | Quarters per minute (tempo) |
| `--allow_overlap` | Allow call to overlap with response |
| `--enable_metronome` | Enable the metronome |
| `--passthrough` | Pass input messages to output port |
| `--generator_select_control_number` | Control number for model selection |

Sources: [magenta/interfaces/midi/magenta_midi.py:15-394](), [magenta/interfaces/midi/README.md:107-159]()

### midi_clock

The `midi_clock` tool provides a standalone MIDI clock that can synchronize multiple `magenta_midi` instances or other MIDI applications:

```
midi_clock \
  --output_ports=YOUR_MIDI_OUTPUT \
  --qpm=120 \
  --clock_control_number=42
```

The clock sends control change messages that can be used by `magenta_midi` to synchronize timing.

Sources: [magenta/interfaces/midi/midi_clock.py:15-79]()

## Integration with Generative Models

The MIDI interfaces connect to Magenta's generative models through the `SequenceGenerator` interface. The generative models include:

```mermaid
flowchart TD
    A["MIDI Interfaces"] --> B["MidiInteraction"]
    B --> C["SequenceGenerator"]
    
    C --> D1["MusicVAE"]
    C --> D2["Performance RNN"]
    C --> D3["Melody RNN"]
    C --> D4["Drums RNN"]
    C --> D5["Polyphony RNN"]
    C --> D6["Pianoroll RNN-NADE"]
    
    B --- E["NoteSequence"]
    E --- F["Capture"]
    E --- G["Generation"]
    E --- H["Playback"]
```

The integration process:
1. MIDI input is captured as a `NoteSequence`
2. The `NoteSequence` is passed to a `SequenceGenerator`
3. The model generates a response `NoteSequence`
4. The response is played back via MIDI output

Sources: [magenta/interfaces/midi/magenta_midi.py:177-182](), [magenta/interfaces/midi/midi_interaction.py:307-348]()

## Setup and Usage

Setting up the MIDI interfaces involves:

1. Install dependencies:
   - Magenta
   - MIDI controller (hardware or software like VMPK)
   - MIDI synthesizer (hardware or software like FluidSynth)
   - MIDI connection utilities (like QjackCtl on Linux)

2. Configure MIDI connections:
   - List available ports: `magenta_midi --list_ports`
   - Connect controller to synthesizer
   - Set up virtual ports if needed

3. Prepare model bundles:
   - Download pre-trained models or train your own
   - Note the paths to the .mag bundle files

4. Launch the interface:
   ```
   magenta_midi \
     --input_ports=YOUR_CONTROLLER \
     --output_ports=YOUR_SYNTHESIZER \
     --bundle_files=PATH_TO_MODEL.mag
   ```

5. Begin the Call and Response interaction:
   - Play a melody on your controller (call)
   - Wait for the model to generate and play a response
   - Continue with the next call

Advanced configuration options include:
- Control mappings (`--learn_controls`)
- Custom clock signals
- Parameter adjustment via MIDI control changes

Sources: [magenta/interfaces/midi/README.md:25-105](), [magenta/interfaces/midi/README.md:160-172]()

## Example Use Cases

The MIDI interfaces can be used in various musical scenarios:

1. **Live Performance**: A performer plays phrases and Magenta responds, creating a duet between human and AI.

2. **Composition Assistance**: Generate variations and ideas based on musical seeds.

3. **Education**: Learn about musical styles and patterns through interactive examples.

4. **Installation Art**: Create interactive musical experiences for public spaces.

5. **Multi-model Exploration**: Switch between different models to explore various styles and generation approaches.

Sources: [magenta/interfaces/midi/README.md:1-10](), [magenta/interfaces/midi/magenta_midi.py:265-307]()

---

# Page: MIDI Interfaces

# MIDI Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magenta/interfaces/midi/README.md](magenta/interfaces/midi/README.md)
- [magenta/interfaces/midi/magenta_midi.py](magenta/interfaces/midi/magenta_midi.py)
- [magenta/interfaces/midi/midi_clock.py](magenta/interfaces/midi/midi_clock.py)
- [magenta/interfaces/midi/midi_hub.py](magenta/interfaces/midi/midi_hub.py)
- [magenta/interfaces/midi/midi_hub_test.py](magenta/interfaces/midi/midi_hub_test.py)
- [magenta/interfaces/midi/midi_interaction.py](magenta/interfaces/midi/midi_interaction.py)

</details>



## Purpose and Scope

This page documents the MIDI interfaces in Magenta, which facilitate real-time interaction between MIDI hardware/software and Magenta's music generation models. The MIDI interfaces provide mechanisms for capturing MIDI input, processing it through Magenta models, and playing back the results. This document focuses on the core classes and interaction patterns that enable these capabilities.

## Core Architecture

The MIDI interfaces in Magenta provide a bridge between physical MIDI devices (or virtual MIDI ports) and Magenta's sequence generation models. The system handles both input (capturing MIDI data) and output (generating and playing MIDI data).

```mermaid
flowchart TD
    subgraph "External MIDI Environment"
        A["MIDI Controller"]
        B["MIDI Synthesizer"]
    end

    subgraph "Magenta MIDI Interface Layer"
        C["MidiHub"]
        D["MidiCaptor"]
        E["MidiPlayer"]
        F["Metronome"]
    end

    subgraph "Magenta Core"
        G["SequenceGenerator"]
        H["NoteSequence"]
    end

    A -- "MIDI Messages" --> C
    C -- "Messages" --> D
    D -- "Captured NoteSequence" --> G
    G -- "Generated NoteSequence" --> E
    E -- "MIDI Messages" --> C
    C -- "MIDI Messages" --> B
    C -- "Clock Signals" --> F
    F -- "Metronome Messages" --> C
```

**Core Components Diagram: MIDI Interface System**

Sources: [magenta/interfaces/midi/midi_hub.py:854-946](), [magenta/interfaces/midi/midi_interaction.py:39-522]()

## Key Components

### MidiHub

`MidiHub` is the central class that manages MIDI I/O operations. It serves as a connection point between MIDI input/output ports and the rest of the Magenta system.

```mermaid
classDiagram
    class MidiHub {
        +__init__(input_midi_ports, output_midi_ports, texture_type)
        +start_capture(qpm, start_time) MidiCaptor
        +start_playback(sequence, allow_updates) MidiPlayer
        +start_metronome(qpm, start_time) Metronome
        +capture_sequence(qpm, start_time) NoteSequence
        +wait_for_event(signal, timeout)
        +send_control_change(control, value)
    }
    
    class Metronome {
        +run()
        +stop()
    }
    
    class MidiCaptor {
        +iterate(signal, period)
        +register_callback(fn, signal, period)
        +captured_sequence() NoteSequence
    }
    
    class MidiPlayer {
        +update_sequence(sequence, start_time)
        +stop()
    }
    
    class TextureType {
        +MONOPHONIC
        +POLYPHONIC
    }
    
    MidiHub -- Metronome: starts
    MidiHub -- MidiCaptor: starts
    MidiHub -- MidiPlayer: starts
    MidiHub -- TextureType: uses
```

**Class Relationships: MidiHub and Related Classes**

Sources: [magenta/interfaces/midi/midi_hub.py:854-946](), [magenta/interfaces/midi/midi_hub.py:179-266](), [magenta/interfaces/midi/midi_hub.py:280-429](), [magenta/interfaces/midi/midi_hub.py:432-774]()

The `MidiHub` provides the following key capabilities:

- Connect to MIDI input and output ports
- Capture MIDI input as `NoteSequence` objects
- Play back `NoteSequence` objects as MIDI output
- Provide metronome functionality for timing
- Support different texture types (monophonic or polyphonic)
- Handle signal-based events and callbacks

#### Initialization

```python
MidiHub(input_midi_ports, output_midi_ports, texture_type, 
        passthrough=True, playback_channel=0, playback_offset=0.0)
```

- `input_midi_ports`: List of MIDI input port names or objects
- `output_midi_ports`: List of MIDI output port names or objects
- `texture_type`: Specifies the musical texture (MONOPHONIC or POLYPHONIC)
- `passthrough`: Whether to pass incoming messages through to output
- `playback_channel`: The MIDI channel for playback
- `playback_offset`: Time offset for playback events

Sources: [magenta/interfaces/midi/midi_hub.py:854-946]()

### MIDI Signals

The `MidiSignal` class represents a MIDI-based event signal that can be matched against incoming MIDI messages. It's used extensively for controlling interaction flow.

```python
# Examples of MidiSignal usage
note_on_signal = MidiSignal(type='note_on')  # Matches any note_on message
note_signal = MidiSignal(note=4, velocity=127)  # Matches specific note events
control_signal = MidiSignal(type='control_change', control=1, value=127)  # Matches specific control change
```

Sources: [magenta/interfaces/midi/midi_hub.py:68-176]()

### Capture and Playback

#### MidiCaptor

The `MidiCaptor` is the base class for threads that capture MIDI into a `NoteSequence` proto. There are two specializations:

- `MonophonicMidiCaptor`: For capturing monophonic melodies (one note at a time)
- `PolyphonicMidiCaptor`: For capturing polyphonic melodies (multiple simultaneous notes)

The captors provide functionality to:
- Capture incoming MIDI messages
- Convert them to `NoteSequence` format
- Provide access to the captured sequence
- Iterate through captured sequences based on signals or time periods
- Register callbacks for sequence updates

Sources: [magenta/interfaces/midi/midi_hub.py:432-774](), [magenta/interfaces/midi/midi_hub.py:776-845]()

#### MidiPlayer

The `MidiPlayer` is a thread for playing back a `NoteSequence` proto via MIDI. It supports:
- Playing a sequence in real-time
- Optionally updating the sequence during playback
- Handling note-off events for open notes

Sources: [magenta/interfaces/midi/midi_hub.py:280-429]()

## Interaction Patterns

### Call and Response Interaction

The most common interaction pattern is "call and response," where:
1. The user plays a phrase (the "call")
2. Magenta captures this input
3. Magenta generates a response using a sequence generator
4. The response is played back
5. The cycle repeats

```mermaid
sequenceDiagram
    participant User
    participant MidiHub
    participant MidiCaptor
    participant Generator as SequenceGenerator
    participant MidiPlayer
    
    User->>MidiHub: Play notes (call)
    MidiHub->>MidiCaptor: Capture notes
    Note over MidiCaptor: Capture until signal or silence
    MidiCaptor->>Generator: Send captured NoteSequence
    Generator->>Generator: Generate response
    Generator->>MidiPlayer: Send generated NoteSequence
    MidiPlayer->>MidiHub: Play response
    MidiHub->>User: Hear response
    Note over User,MidiHub: Cycle repeats
```

**Sequence Diagram: Call and Response Interaction**

Sources: [magenta/interfaces/midi/midi_interaction.py:142-521]()

The `CallAndResponseMidiInteraction` class implements this pattern, providing:
- Control over the length of the call and response
- Tempo synchronization
- Optional looping of the response
- Temperature control for generation
- Metronome support

Sources: [magenta/interfaces/midi/midi_interaction.py:142-521]()

## Command-Line Usage

The `magenta_midi` command-line tool provides a simple way to start a MIDI interaction session. Here's a typical usage:

```bash
magenta_midi \
  --input_ports=<input_port_name> \
  --output_ports=<output_port_name> \
  --bundle_files=<path_to_model_bundle>
```

Common options include:
- `--qpm`: Quarters per minute (tempo)
- `--allow_overlap`: Whether to allow the call to overlap with the response
- `--enable_metronome`: Whether to enable the metronome
- `--temperature_control_number`: MIDI control number for temperature adjustment
- `--generator_select_control_number`: MIDI control number for selecting between models

The command-line tool also supports learning MIDI control assignments interactively with the `--learn_controls` flag.

Sources: [magenta/interfaces/midi/magenta_midi.py:1-394](), [magenta/interfaces/midi/README.md:1-192]()

## Setup and Dependencies

To use the MIDI interfaces, you need:
1. MIDI input device (hardware controller or virtual MIDI port)
2. MIDI output device (hardware synthesizer or software synth)
3. The Magenta package installed
4. One or more trained model bundles (.mag files)

For detailed setup instructions, see the [README.md](magenta/interfaces/midi/README.md).

Sources: [magenta/interfaces/midi/README.md:1-192]()

## Implementation Details

### Texture Types

Magenta supports two texture types for MIDI interaction:

- `MONOPHONIC`: Only one note can sound at a time (suitable for melody models)
- `POLYPHONIC`: Multiple notes can sound simultaneously (suitable for chord or multi-voice models)

The texture type affects how MIDI input is captured and how passthrough works.

Sources: [magenta/interfaces/midi/midi_hub.py:848-852]()

### Metronome

The `Metronome` class provides timing signals synchronized with the musical tempo. It can:
- Tick at a specified tempo (QPM - quarters per minute)
- Output MIDI messages on each tick
- Use custom tick patterns (e.g., accented downbeats)

Sources: [magenta/interfaces/midi/midi_hub.py:179-266]()

### Control Signals

Control signals are used extensively to adjust parameters and control behavior:

```mermaid
flowchart LR
    A["MIDI Controller"] --> B["Control Changes"]
    
    subgraph "Control Change Numbers"
        B --> C["Clock Control"]
        B --> D["End Call Control"]
        B --> E["Panic Control"]
        B --> F["Temperature Control"]
        B --> G["Response Length Control"]
        B --> H["Generator Select Control"]
    end
    
    C --> I["Timing"]
    D --> J["End Capture"]
    E --> K["Reset State"]
    F --> L["Generation Temperature"]
    G --> M["Response Duration"]
    H --> N["Model Selection"]
```

**Diagram: Control Signal Flow**

Sources: [magenta/interfaces/midi/magenta_midi.py:163-175](), [magenta/interfaces/midi/midi_interaction.py:142-521]()

## Integration with Models

The MIDI interfaces connect to Magenta's models through the `SequenceGenerator` interface. When using the command-line tool, available models include:

- MelodyRNN
- DrumsRNN
- PerformanceRNN
- PianorollRNN-NADE
- PolyphonyRNN

Each model implements the `SequenceGenerator` interface, which provides a common method for generating sequences from input.

Sources: [magenta/interfaces/midi/magenta_midi.py:177-182](), [magenta/interfaces/midi/midi_interaction.py:307-349]()

## Advanced Features

### MIDI Clock Synchronization

The `midi_clock.py` module provides a MIDI clock that can synchronize multiple `magenta_midi` instances, allowing for more complex setups.

Sources: [magenta/interfaces/midi/midi_clock.py:1-80]()

### Custom Callbacks

The `MidiCaptor` class supports registering custom callbacks that are triggered on signals or time periods, allowing for customized behavior in response to MIDI events.

Sources: [magenta/interfaces/midi/midi_hub.py:706-773]()

### Sequence Mutation

The Call and Response interaction supports mutating the response sequence, allowing for evolving variations of the generated material.

Sources: [magenta/interfaces/midi/midi_interaction.py:489-505]()

## Conclusion

The MIDI interfaces in Magenta provide a flexible system for real-time interaction with music generation models. By connecting MIDI controllers to Magenta's models, users can explore AI-assisted music composition in an interactive and intuitive way.

---

# Page: TFRecord Creation

# TFRecord Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magenta/__init__.py](magenta/__init__.py)
- [magenta/models/onsets_frames_transcription/audio_label_data_utils.py](magenta/models/onsets_frames_transcription/audio_label_data_utils.py)
- [magenta/models/onsets_frames_transcription/audio_label_data_utils_test.py](magenta/models/onsets_frames_transcription/audio_label_data_utils_test.py)
- [magenta/scripts/convert_dir_to_note_sequences.py](magenta/scripts/convert_dir_to_note_sequences.py)
- [magenta/scripts/convert_dir_to_note_sequences_test.py](magenta/scripts/convert_dir_to_note_sequences_test.py)

</details>



TFRecord Creation in Magenta refers to the process of converting music files into TensorFlow's native TFRecord format for use in training machine learning models. This page describes the tools and procedures for creating TFRecord files containing serialized NoteSequence protocol buffers, which are the fundamental data structures for representing music in Magenta.

For more information about NoteSequences themselves, see the [Note Sequences](#3.1) page. For information about complete data pipelines built on top of these TFRecords, see the [Data Pipelines](#3.2) page.

## Overview of TFRecord Creation Process

```mermaid
flowchart LR
    A["Music Files (MIDI, MusicXML, ABC)"] --> B["convert_dir_to_note_sequences.py"]
    B --> C["NoteSequence Protocol Buffers"]
    C --> D["TFRecord File"]
    D --> E["Training Pipeline"]
```

Sources:
- [magenta/scripts/convert_dir_to_note_sequences.py:15-24]()

## Converting Music Files to NoteSequences

### Supported File Formats

The `convert_dir_to_note_sequences.py` script supports converting the following file formats to NoteSequence protocol buffers:

| Format | File Extensions |
|--------|----------------|
| MIDI | .mid, .midi |
| MusicXML | .xml, .mxl |
| ABC | .abc |

### Command-line Usage

To convert a directory of music files to a TFRecord file:

```bash
python magenta/scripts/convert_dir_to_note_sequences.py \
  --input_dir=/path/to/input/dir \
  --output_file=/path/to/tfrecord/file \
  --recursive=True
```

| Parameter | Description |
|-----------|-------------|
| `--input_dir` | Directory containing files to convert |
| `--output_file` | Path to output TFRecord file (will be overwritten if exists) |
| `--recursive` | Whether to recursively search subdirectories (default: False) |
| `--log` | Logging level (DEBUG, INFO, WARN, ERROR, FATAL) |

Sources:
- [magenta/scripts/convert_dir_to_note_sequences.py:34-45]()

### Conversion Process

```mermaid
flowchart TD
    A["convert_directory"] --> B["TFRecordWriter initialization"]
    B --> C["convert_files"]
    C --> D{"File Format Check"}
    D -->|".mid, .midi"| E["convert_midi"]
    D -->|".xml, .mxl"| F["convert_musicxml"]
    D -->|".abc"| G["convert_abc"]
    D -->|"Other"| H["Skip File"]
    E --> I["writer.write(sequence.SerializeToString())"]
    F --> I
    G --> I
    I --> J["TFRecord File"]
    
    subgraph "Directory Traversal"
    C --> K["Process files in current dir"]
    K --> L{"recursive=True?"}
    L -->|"Yes"| M["Process subdirectories"]
    M --> C
    end
```

Sources:
- [magenta/scripts/convert_dir_to_note_sequences.py:67-126]()
- [magenta/scripts/convert_dir_to_note_sequences.py:220-235]()

### Sequence ID Generation

Each NoteSequence is assigned a unique ID using the format `/id/<type>/<collection name>/<hash>`, where:

- `<type>` is the source type (e.g., "midi", "musicxml", "abc")
- `<collection name>` is the basename of the root directory
- `<hash>` is a SHA-1 hash of the filename

```mermaid
flowchart LR
    A["filename"] --> B["SHA-1 hash"]
    C["collection_name"] --> D["Sequence ID Generation"]
    E["source_type"] --> D
    B --> D
    D --> F["/id/source_type/collection_name/hash"]
```

Sources:
- [magenta/scripts/convert_dir_to_note_sequences.py:48-64]()

## Creating TFRecord Examples for Audio Transcription

For audio-based models like Onsets and Frames for piano transcription, Magenta provides utilities to create TFRecord examples that combine audio data with corresponding NoteSequences.

### Example Creation Process

```mermaid
flowchart TD
    A["create_example"] --> B{"velocity_range check"}
    B -->|"None provided"| C["velocity_range_from_sequence"]
    B -->|"Provided"| D["Use provided velocity_range"]
    C --> E["Apply sustain control changes"]
    D --> E
    E --> F["Create tf.train.Example"]
    F --> G["Add features:
    - id
    - sequence
    - audio
    - velocity_range"]
    G --> H["Return Example"]
```

The `create_example` function creates a `tf.train.Example` proto containing:
- A unique example ID
- The serialized NoteSequence with applied sustain
- The audio data in WAV format
- The velocity range information

Sources:
- [magenta/models/onsets_frames_transcription/audio_label_data_utils.py:215-243]()

### Processing Audio Records

For long audio files, Magenta provides the `process_record` function to split them into manageable chunks:

```mermaid
flowchart TD
    A["process_record"] --> B["Load and normalize audio samples"]
    B --> C{"max_length setting"}
    C -->|"max_length > 0"| D["find_split_points"]
    C -->|"max_length = 0"| E["Use full length"]
    D --> F["For each split point pair"]
    E --> F
    F --> G["Extract subsequence"]
    G --> H{"Has notes?"}
    H -->|"Yes"| I["Create wav data from samples"]
    H -->|"No"| J["Skip if empty sequences not allowed"]
    I --> K["create_example"]
    K --> L["Yield example"]
```

Sources:
- [magenta/models/onsets_frames_transcription/audio_label_data_utils.py:246-325]()

### Finding Split Points for Long Audio Files

When splitting long audio files, Magenta intelligently finds appropriate split points using the `find_split_points` function:

```mermaid
flowchart TD
    A["find_split_points"] --> B["Find inactive ranges with/without sustain"]
    B --> C["Initialize split points with 0"]
    C --> D{"Need more splits?"}
    D -->|"Yes"| E["Calculate max advance time"]
    D -->|"No"| N["Return split points"]
    
    E --> F{"Check sustained sequence gaps"}
    F -->|"Gap found"| G["Add split at max advance"]
    F -->|"No gap"| H{"Check unsustained sequence gaps"}
    
    H -->|"Gap found"| I["Find zero crossing"]
    H -->|"No gap"| J["Find last zero crossing in range"]
    
    I -->|"Found"| K["Add split at zero crossing"]
    I -->|"Not found"| L["Add split at max advance"]
    
    J -->|"Found"| M["Add split at zero crossing"]
    J -->|"Not found"| L
    
    G --> D
    K --> D
    L --> D
    M --> D
```

The algorithm tries to split at points where:
1. No notes are active in the sustained sequence
2. If that's not possible, at points where no notes are active in the unsustained sequence
3. Preferably at audio zero-crossings to avoid clicks/pops

Sources:
- [magenta/models/onsets_frames_transcription/audio_label_data_utils.py:107-212]()

## Mixing Audio and NoteSequences

For data augmentation, Magenta provides functionality to mix multiple audio/NoteSequence pairs using the `mix_sequences` function:

```mermaid
flowchart TD
    A["mix_sequences"] --> B["Normalize samples and velocities"]
    B --> C["Ensure samples match sequence lengths"]
    C --> D["Find max duration"]
    D --> E["Extend all sequences to max duration"]
    E --> F["Mix audio samples"]
    F --> G["Combine NoteSequences"]
    G --> H["Return mixed_samples, mixed_sequence"]
```

This function:
1. Normalizes audio samples and note velocities for balanced mixing
2. Extends shorter sequences to match the longest sequence
3. Mixes the audio samples by averaging them
4. Combines all notes from the input sequences

Sources:
- [magenta/models/onsets_frames_transcription/audio_label_data_utils.py:328-395]()

## Practical Usage Examples

### Basic MIDI Conversion

To create a TFRecord file from a directory of MIDI files:

```bash
python magenta/scripts/convert_dir_to_note_sequences.py \
  --input_dir=/path/to/midi/files \
  --output_file=/path/to/output/notesequences.tfrecord
```

### Recursive Directory Conversion

To recursively convert all music files in a directory and its subdirectories:

```bash
python magenta/scripts/convert_dir_to_note_sequences.py \
  --input_dir=/path/to/music/library \
  --output_file=/path/to/output/notesequences.tfrecord \
  --recursive=True
```

Sources:
- [magenta/scripts/convert_dir_to_note_sequences.py:238-256]()

## Conclusion

TFRecord creation is a critical first step in the Magenta machine learning pipeline. By converting music files into TensorFlow's native format, the models can efficiently process large datasets during training. The conversion tools support multiple input formats and provide sophisticated features for handling audio data.

For information about how these TFRecords are used in complete data processing pipelines, see the [Data Pipelines](#3.2) page.

Sources:
- [magenta/scripts/convert_dir_to_note_sequences.py]()
- [magenta/models/onsets_frames_transcription/audio_label_data_utils.py]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.isort.cfg](.isort.cfg)
- [.pylintrc](.pylintrc)
- [conftest.py](conftest.py)
- [magenta/contrib/rnn_test.py](magenta/contrib/rnn_test.py)
- [magenta/contrib/training.py](magenta/contrib/training.py)
- [magenta/models/onsets_frames_transcription/model_tpu.py](magenta/models/onsets_frames_transcription/model_tpu.py)
- [magenta/models/score2perf/datagen_beam.py](magenta/models/score2perf/datagen_beam.py)
- [magenta/models/score2perf/modalities_test.py](magenta/models/score2perf/modalities_test.py)
- [magenta/models/score2perf/score2perf.py](magenta/models/score2perf/score2perf.py)
- [magenta/models/score2perf/transformer_autoencoder.py](magenta/models/score2perf/transformer_autoencoder.py)
- [magenta/models/svg_vae/glyphazzn.py](magenta/models/svg_vae/glyphazzn.py)
- [magenta/models/svg_vae/image_vae.py](magenta/models/svg_vae/image_vae.py)
- [magenta/models/svg_vae/svg_decoder.py](magenta/models/svg_vae/svg_decoder.py)
- [magenta/models/svg_vae/svg_decoder_loss.py](magenta/models/svg_vae/svg_decoder_loss.py)
- [magenta/version.py](magenta/version.py)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This guide provides information for developers who want to contribute to or modify the Magenta codebase. It covers setup instructions, development workflow, code organization, and best practices for contributing to the project. For information about specific models, please refer to their respective documentation pages.

## Setting Up Development Environment

### Prerequisites

Before you begin developing with Magenta, you'll need:

- Python 3.8 (recommended)
- Git
- System dependencies for audio processing:
  - Linux: `apt-get install libasound2-dev libjack-dev sox ffmpeg`
  - macOS: `brew install sox ffmpeg`

### Installation for Development

To set up Magenta for development:

```bash
# Clone the repository
git clone https://github.com/magenta/magenta.git
cd magenta

# Install dependencies in development mode
pip install -e .[test]
```

For additional features, you can install optional dependencies:

```bash
# For Apache Beam-based data generation
pip install -e .[beam]

# For onsets and frames transcription in real-time
pip install -e .[onsets_frames_realtime]
```

Sources: [setup.py:27-66](), [.github/workflows/build.yml:15-18]()

## Codebase Organization

```mermaid
graph TD
    A["magenta/"] --> B["models/"]
    A --> C["scripts/"]
    A --> D["interfaces/"]
    A --> E["contrib/"]
    A --> F["version.py"]
    
    B --> B1["music_vae/"]
    B --> B2["performance_rnn/"]
    B --> B3["onsets_frames_transcription/"]
    B --> B4["sketch_rnn/"]
    B --> B5["score2perf/"]
    B --> B6["svg_vae/"]
    B --> B7["Other models..."]
    
    C --> C1["convert_dir_to_note_sequences.py"]
    C --> C2["Other utility scripts..."]
    
    D --> D1["midi/"]
    D --> D2["Other interfaces..."]
    
    E --> E1["rnn.py"]
    E --> E2["training.py"]
```

The Magenta codebase is organized into several key directories:

- **models/**: Contains implementations of all machine learning models. Each model has its own subdirectory.
- **scripts/**: Utility scripts for data processing and other tasks.
- **interfaces/**: Tools for interacting with models, including MIDI interfaces.
- **contrib/**: Contributed modules and utilities. Contains backported or forked functionality.

Sources: [magenta/version.py](), [magenta/contrib/training.py](), [magenta/contrib/rnn_test.py]()

## Development Workflow

```mermaid
flowchart LR
    A["Setup Environment"] --> B["Write Code"]
    B --> C["Run Linting\npylint magenta"]
    C --> D["Run Tests\npytest"]
    D --> E["Submit PR"]
    E --> F["Code Review"]
    F --> G["Merge"]
    
    C -.->|Fix issues| B
    D -.->|Fix failures| B
    F -.->|Address feedback| B
```

### 1. Environment Setup

Ensure you have set up your development environment as described above.

### 2. Code Development

When developing for Magenta:

- Create a new branch for your feature or fix
- Follow the code organization patterns established in the codebase
- Make incremental changes with clear purposes

### 3. Code Verification

Before submitting a pull request:

- Run pylint: `pylint magenta`
- Run tests: `pytest`

### 4. Pull Request

- Submit a PR to the main repository
- Include clear descriptions of your changes
- Reference any related issues

Sources: [.github/workflows/build.yml:20-22](), [.pylintrc](), [conftest.py]()

## Adding New Models

When implementing a new model in Magenta, follow these guidelines to ensure it integrates well with the rest of the framework.

```mermaid
flowchart TD
    A["Identify Model Type"] --> B["Create Directory\nmagenta/models/your_model/"]
    B --> C["Implement Core Classes"]
    C --> D["Create Data Processing\nPipeline"]
    D --> E["Implement Training\nLogic"]
    E --> F["Add Inference Code"]
    F --> G["Write Tests"]
    G --> H["Create Examples/Demo"]
    
    subgraph "Core Model Components"
    C
    D
    E
    F
    end
```

### Model Structure

Your model should typically include the following components:

- A model class that implements the core logic
- Data processing pipelines for preparing training data
- Training scripts
- Inference/generation scripts
- Tests for all components

### Using Registries

Magenta often uses the TensorFlow registry pattern for registering models and hyperparameters:

```python
@registry.register_model
class YourModel(t2t_model.T2TModel):
    # Model implementation
    pass

@registry.register_hparams
def your_model_hyperparameters():
    # Define hyperparameters
    return hparams
```

Sources: [magenta/models/svg_vae/svg_decoder.py:33-38](), [magenta/models/svg_vae/image_vae.py:39-66](), [magenta/models/score2perf/score2perf.py:546-587]()

## Testing Framework

Magenta uses pytest for running tests. Tests are automatically run by the CI pipeline when pull requests are submitted.

### Running Tests

```bash
# Run all tests
pytest

# Run tests for a specific module
pytest magenta/models/your_model

# Run a specific test
pytest magenta/models/your_model/your_test.py::YourTestClass::test_function
```

### Test Structure

Tests should be placed in files with names ending in `_test.py` in the same directory as the code they're testing. Test classes should inherit from `tf.test.TestCase` for TensorFlow-specific testing utilities.

Example test structure:

```python
import tensorflow as tf
from magenta.models.your_model import your_module

class YourModuleTest(tf.test.TestCase):
  
  def setUp(self):
    # Setup code
    pass
    
  def test_your_function(self):
    # Test code
    self.assertEqual(expected, actual)
```

Sources: [magenta/contrib/rnn_test.py:30-56](), [magenta/models/score2perf/modalities_test.py:27-55](), [conftest.py]()

## Code Style and Standards

Magenta follows the Google Python Style Guide with some modifications. Key style points include:

### Formatting

- 2-space indentation
- 80 character line length
- Use spaces around operators

### Naming Conventions

- `snake_case` for functions and variables
- `CamelCase` for classes
- `UPPERCASE` for constants

### Documentation

- Use docstrings for all public functions, classes, and methods
- Include parameter descriptions and return value descriptions
- Add examples where appropriate

Sources: [.pylintrc:165-315](), [.isort.cfg]()

## Creating Data Pipelines

Data processing is a crucial part of machine learning models in Magenta. The framework provides utilities for creating data processing pipelines, especially for music data.

```mermaid
flowchart LR
    A["Raw Data\n(MIDI/Audio)"] --> B["Conversion to\nNoteSequence"]
    B --> C["Feature Extraction"]
    C --> D["TFRecord Creation"]
    D --> E["Training Pipeline"]
    
    subgraph "Data Augmentation"
    F["Time Stretching"]
    G["Transposition"]
    H["Splitting"]
    end
    
    B --> F & G & H --> C
```

### Using Apache Beam

Magenta uses Apache Beam for many data processing tasks. Example of a Beam pipeline:

```python
def generate_examples(input_transform, output_dir, ...):
    with beam.Pipeline(options=pipeline_options) as p:
        p |= 'input_transform' >> input_transform
        p |= 'filter_invalid_notes' >> beam.Map(filter_invalid_notes)
        p |= 'extract_examples' >> beam.ParDo(ExtractExamplesDoFn(...))
        p |= 'write' >> beam.io.WriteToTFRecord(...)
```

Sources: [magenta/models/score2perf/datagen_beam.py:315-455]()

## Common Libraries and Utilities

### NoteSequence

NoteSequence is the core data structure for representing music in Magenta. It's a protocol buffer that contains notes, chords, and other musical information. Most music models in Magenta use this format.

### TensorFlow Integration

Magenta is built on TensorFlow and uses many TF patterns:

- Model classes often inherit from TensorFlow base classes
- Models register themselves with TensorFlow's registry system
- Magenta leverages TensorFlow's training, evaluation, and serving infrastructure

### HParams

Hyperparameters are managed using the `HParams` class in `magenta.contrib.training`:

```python
hparams = contrib_training.HParams(
    batch_size=32,
    learning_rate=0.001,
    # other hyperparameters...
)
```

Sources: [magenta/contrib/training.py:300-698](), [magenta/models/onsets_frames_transcription/model_tpu.py:341-385]()

## Troubleshooting

### Common Issues

1. **Dependency Conflicts**: Magenta has specific version requirements for dependencies. Use virtual environments to isolate installations.

2. **CUDA/GPU Issues**: When using GPU acceleration, ensure compatible versions of CUDA, cuDNN, and TensorFlow.

3. **Audio Backend Problems**: Issues with audio libraries can often be resolved by installing system dependencies like `libasound2-dev` and `libjack-dev`.

### Getting Help

- **GitHub Issues**: For bugs and feature requests
- **Magenta Discussion Group**: For general questions and community support

Sources: [setup.py:27-52]()

By following this development guide, you should be able to contribute effectively to the Magenta project, build upon its functionality, and integrate it into your own creative applications.

---

# Page: Model Implementation Guide

# Model Implementation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.pylintrc](.pylintrc)
- [conftest.py](conftest.py)
- [magenta/common/sequence_example_lib.py](magenta/common/sequence_example_lib.py)
- [magenta/contrib/rnn_test.py](magenta/contrib/rnn_test.py)
- [magenta/contrib/training.py](magenta/contrib/training.py)
- [magenta/models/music_vae/base_model.py](magenta/models/music_vae/base_model.py)
- [magenta/models/music_vae/configs.py](magenta/models/music_vae/configs.py)
- [magenta/models/music_vae/data.py](magenta/models/music_vae/data.py)
- [magenta/models/music_vae/data_hierarchical.py](magenta/models/music_vae/data_hierarchical.py)
- [magenta/models/music_vae/data_test.py](magenta/models/music_vae/data_test.py)
- [magenta/models/music_vae/lstm_models.py](magenta/models/music_vae/lstm_models.py)
- [magenta/models/music_vae/lstm_utils.py](magenta/models/music_vae/lstm_utils.py)
- [magenta/models/music_vae/music_vae_train.py](magenta/models/music_vae/music_vae_train.py)
- [magenta/models/music_vae/trained_model.py](magenta/models/music_vae/trained_model.py)
- [magenta/models/onsets_frames_transcription/model_tpu.py](magenta/models/onsets_frames_transcription/model_tpu.py)
- [magenta/models/performance_rnn/performance_rnn_train.py](magenta/models/performance_rnn/performance_rnn_train.py)
- [magenta/models/pianoroll_rnn_nade/pianoroll_rnn_nade_graph.py](magenta/models/pianoroll_rnn_nade/pianoroll_rnn_nade_graph.py)
- [magenta/models/score2perf/datagen_beam.py](magenta/models/score2perf/datagen_beam.py)
- [magenta/models/score2perf/modalities_test.py](magenta/models/score2perf/modalities_test.py)
- [magenta/models/score2perf/score2perf.py](magenta/models/score2perf/score2perf.py)
- [magenta/models/score2perf/transformer_autoencoder.py](magenta/models/score2perf/transformer_autoencoder.py)
- [magenta/models/shared/events_rnn_graph.py](magenta/models/shared/events_rnn_graph.py)
- [magenta/models/shared/events_rnn_graph_test.py](magenta/models/shared/events_rnn_graph_test.py)
- [magenta/models/shared/events_rnn_model.py](magenta/models/shared/events_rnn_model.py)
- [magenta/models/shared/events_rnn_train.py](magenta/models/shared/events_rnn_train.py)
- [magenta/models/svg_vae/glyphazzn.py](magenta/models/svg_vae/glyphazzn.py)
- [magenta/models/svg_vae/image_vae.py](magenta/models/svg_vae/image_vae.py)
- [magenta/models/svg_vae/svg_decoder.py](magenta/models/svg_vae/svg_decoder.py)
- [magenta/models/svg_vae/svg_decoder_loss.py](magenta/models/svg_vae/svg_decoder_loss.py)

</details>



This guide provides a comprehensive overview of how to implement new models in the Magenta framework. It covers the architecture, interfaces, and patterns required to create custom models that integrate with Magenta's training pipeline and data processing infrastructure. For information about specific models like MusicVAE, see [Music Generation Models](#4).

## Overview of Magenta Model Architecture

Magenta follows a consistent pattern for implementing machine learning models, particularly for music generation. The framework is designed to be extensible, allowing researchers to implement new models while reusing data processing, training, and evaluation infrastructure.

```mermaid
flowchart TD
    subgraph "Model Architecture"
        BaseEncoder["BaseEncoder\n(Abstract Class)"] --> CustomEncoder["Custom Encoder\nImplementation"]
        BaseDecoder["BaseDecoder\n(Abstract Class)"] --> CustomDecoder["Custom Decoder\nImplementation"]
        CustomEncoder & CustomDecoder --> ModelClass["Model Class\n(e.g. MusicVAE)"]
        
        DataConverter["DataConverter\n(e.g. BaseNoteSequenceConverter)"] --> ModelClass
        
        ModelClass --> TrainingLoop["Training Loop"]
        ModelClass --> Inference["Inference/Sampling"]
    end
```

Sources: [magenta/models/music_vae/base_model.py:26-62](), [magenta/models/music_vae/base_model.py:65-124](). [magenta/models/music_vae/music_vae_train.py:136-210]()

## Key Components for Model Implementation

### 1. Encoders and Decoders

All Magenta models typically consist of encoder and decoder components, even if they're conceptually simple. For example, in a VAE (Variational Autoencoder) model like MusicVAE, the encoder transforms input sequences into a latent representation, and the decoder generates new sequences from this representation.

```mermaid
flowchart LR
    subgraph "Encoder-Decoder Architecture"
        input["Input Sequence"] --> encoder["Encoder\n(BaseEncoder)"]
        encoder --> latent["Latent Representation"]
        latent --> decoder["Decoder\n(BaseDecoder)"]
        decoder --> output["Output Sequence"]
    end
```

Sources: [magenta/models/music_vae/base_model.py:26-62](). [magenta/models/music_vae/base_model.py:65-124](), [magenta/models/music_vae/lstm_models.py:33-60](), [magenta/models/music_vae/lstm_models.py:104-188]()

### 2. Data Converters and Processing

Data converters transform between raw data (like MIDI files or NoteSequences) and the tensor representations needed for training and inference.

```mermaid
flowchart LR
    subgraph "Data Processing Pipeline"
        raw["Raw Data\n(MIDI/NoteSequence)"] --> converter["Data Converter\n(BaseNoteSequenceConverter)"]
        converter --> tensors["Model Tensors"]
        
        tensors --> model["Model Training/Inference"]
        
        model --> outTensors["Output Tensors"]
        outTensors --> converter
        converter --> outRaw["Output Raw Data"]
    end
```

Sources: [magenta/models/music_vae/data.py:214-333](), [magenta/models/music_vae/music_vae_train.py:111-133]()

## Implementing a New Model

### 1. Defining Encoders

Create a custom encoder by extending `BaseEncoder` and implementing required methods.

```python
class BaseEncoder(object, metaclass=abc.ABCMeta):
  @property
  @abc.abstractmethod
  def output_depth(self):
    """Returns the size of the output final dimension."""
    pass

  @abc.abstractmethod
  def build(self, hparams, is_training=True):
    """Builder method for BaseEncoder."""
    pass

  @abc.abstractmethod
  def encode(self, sequence, sequence_length):
    """Encodes input sequences into a precursors for latent code `z`."""
    pass
```

Example implementations include the `LstmEncoder`, `BidirectionalLstmEncoder`, and `HierarchicalLstmEncoder` classes.

```mermaid
classDiagram
    class BaseEncoder {
        <<abstract>>
        +output_depth()
        +build(hparams, is_training)
        +encode(sequence, sequence_length)
    }
    
    class LstmEncoder {
        +output_depth
        +build(hparams, is_training)
        +encode(sequence, sequence_length)
    }
    
    class BidirectionalLstmEncoder {
        +output_depth
        +build(hparams, is_training)
        +encode(sequence, sequence_length)
    }
    
    class HierarchicalLstmEncoder {
        +output_depth
        +level_lengths
        +build(hparams, is_training)
        +encode(sequence, sequence_length)
    }
    
    BaseEncoder <|-- LstmEncoder
    BaseEncoder <|-- BidirectionalLstmEncoder
    BaseEncoder <|-- HierarchicalLstmEncoder
```

Sources: [magenta/models/music_vae/base_model.py:26-62](), [magenta/models/music_vae/lstm_models.py:33-60](), [magenta/models/music_vae/lstm_models.py:63-101](), [magenta/models/music_vae/lstm_models.py:105-202]()

### 2. Defining Decoders

Create a custom decoder by extending `BaseDecoder` and implementing required methods.

```python
class BaseDecoder(object, metaclass=abc.ABCMeta):
  @abc.abstractmethod
  def build(self, hparams, output_depth, is_training=True):
    """Builder method for BaseDecoder."""
    pass

  @abc.abstractmethod
  def reconstruction_loss(self, x_input, x_target, x_length, z=None,
                          c_input=None):
    """Reconstruction loss calculation."""
    pass

  @abc.abstractmethod
  def sample(self, n, max_length=None, z=None, c_input=None):
    """Sample from decoder with an optional conditional latent vector `z`."""
    pass
```

Example implementations include the `BaseLstmDecoder` (abstract), `CategoricalLstmDecoder`, and specialized decoders like `MultiOutCategoricalLstmDecoder`.

```mermaid
classDiagram
    class BaseDecoder {
        <<abstract>>
        +build(hparams, output_depth, is_training)
        +reconstruction_loss(x_input, x_target, x_length, z, c_input)
        +sample(n, max_length, z, c_input)
    }
    
    class BaseLstmDecoder {
        <<abstract>>
        +build(hparams, output_depth, is_training)
        +reconstruction_loss(x_input, x_target, x_length, z, c_input)
        +sample(n, max_length, z, c_input)
        #_sample(rnn_output, temperature)
        #_flat_reconstruction_loss(flat_x_target, flat_rnn_output)
    }
    
    class CategoricalLstmDecoder {
        +_flat_reconstruction_loss(flat_x_target, flat_rnn_output)
        +_sample(rnn_output, temperature)
    }
    
    class MultiOutCategoricalLstmDecoder {
        +_flat_reconstruction_loss(flat_x_target, flat_rnn_output)
        +_sample(rnn_output, temperature)
    }
    
    BaseDecoder <|-- BaseLstmDecoder
    BaseLstmDecoder <|-- CategoricalLstmDecoder
    CategoricalLstmDecoder <|-- MultiOutCategoricalLstmDecoder
```

Sources: [magenta/models/music_vae/base_model.py:65-124](), [magenta/models/music_vae/lstm_models.py:208-376](), [magenta/models/music_vae/lstm_models.py:512-585](), [magenta/models/music_vae/lstm_models.py:588-637]()

### 3. Implementing Data Converters

Extend `BaseNoteSequenceConverter` to create data converters that transform between NoteSequences and model-compatible tensors.

```python
class BaseNoteSequenceConverter(object):
  @abc.abstractmethod
  def to_tensors(self, item):
    """Python method that converts `item` into list of `ConverterTensors`."""
    pass

  @abc.abstractmethod
  def from_tensors(self, samples, controls=None):
    """Python method that decodes model samples into list of items."""
    pass
```

Example implementations include converters for different musical representations like `OneHotMelodyConverter` and `DrumsConverter`.

```mermaid
classDiagram
    class BaseNoteSequenceConverter {
        <<abstract>>
        +to_tensors(item)
        +from_tensors(samples, controls)
    }
    
    class LegacyEventListOneHotConverter {
        +to_tensors(item)
        +from_tensors(samples, controls)
    }
    
    class OneHotMelodyConverter {
        +to_tensors(item)
        +from_tensors(samples, controls)
    }
    
    class DrumsConverter {
        +to_tensors(item)
        +from_tensors(samples, controls)
    }
    
    BaseNoteSequenceConverter <|-- LegacyEventListOneHotConverter
    LegacyEventListOneHotConverter <|-- OneHotMelodyConverter
    BaseNoteSequenceConverter <|-- DrumsConverter
```

Sources: [magenta/models/music_vae/data.py:214-333](), [magenta/models/music_vae/data.py:341-650](), [magenta/models/music_vae/data.py:653-745](), [magenta/models/music_vae/data.py:766-954]()

### 4. Creating the Model Class

Compose your encoder and decoder into a complete model. For MusicVAE-like models, extend or use the `MusicVAE` class.

```python
class MusicVAE(object):
  def __init__(self, encoder, decoder):
    self._encoder = encoder
    self._decoder = decoder

  def build(self, hparams, output_depth, is_training):
    # Build encoder and decoder
    
  def encode(self, sequence, sequence_length, control_sequence=None):
    # Encode sequences into latent representation
    
  def sample(self, n, max_length=None, c_input=None, temperature=1.0, **kwargs):
    # Sample from the model
```

The model class should integrate the encoder and decoder and provide methods for training, evaluation, and inference.

Sources: [magenta/models/music_vae/base_model.py:126-427]()

### 5. Configuring Your Model

Define a configuration that specifies the model architecture, hyperparameters, and data processing parameters.

```python
CONFIG_MAP['your_model_name'] = Config(
    model=MusicVAE(YourEncoder(), YourDecoder()),
    hparams=merge_hparams(
        lstm_models.get_default_hparams(),
        HParams(
            batch_size=512,
            max_seq_len=32,
            z_size=256,
            enc_rnn_size=[512],
            dec_rnn_size=[256, 256],
            free_bits=0,
            max_beta=0.2,
        )),
    note_sequence_augmenter=data.NoteSequenceAugmenter(transpose_range=(-5, 5)),
    data_converter=YourDataConverter(),
    train_examples_path=None,
    eval_examples_path=None,
)
```

Sources: [magenta/models/music_vae/configs.py:29-44](), [magenta/models/music_vae/configs.py:50-76]()

## Data Flow in Magenta Models

Understanding the data flow through a model is essential for implementation. This diagram illustrates the typical flow from input data to model output:

```mermaid
flowchart LR
    subgraph "Magenta Model Data Flow"
        raw_data["Raw Data (MIDI/NoteSequence)"] --> dc["DataConverter.to_tensors()"]
        dc --> input_tensors["Input Tensors"]
        
        input_tensors --> enc["encoder.encode()"]
        enc --> latent["Latent Representation"]
        
        latent --> dec["decoder.decode() / sample()"]
        dec --> output_tensors["Output Tensors"]
        
        output_tensors --> dc2["DataConverter.from_tensors()"]
        dc2 --> output_data["Output Data (MIDI/NoteSequence)"]
    end
```

Sources: [magenta/models/music_vae/base_model.py:170-184](), [magenta/models/music_vae/base_model.py:192-212](), [magenta/models/music_vae/music_vae_train.py:111-133]()

## Training a Model

Once you've defined your model components and configuration, use the training infrastructure to train your model.

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        config["Model Configuration"] --> build["model.build()"]
        build --> train_fn["train()"]
        
        train_data["Training Data"] --> dataset_fn["dataset_fn()"]
        dataset_fn --> train_fn
        
        train_fn --> train_op["Optimizer.apply_gradients()"]
        train_op --> checkpoint["Save Checkpoint"]
        
        checkpoint --> eval_fn["evaluate()"]
        eval_fn --> metrics["Compute Metrics"]
    end
```

The training process involves:

1. Defining your model configuration
2. Setting up data pipelines
3. Building the model
4. Running the training loop
5. Evaluating the model

Sources: [magenta/models/music_vae/music_vae_train.py:136-210](), [magenta/models/music_vae/music_vae_train.py:213-242](), [magenta/models/music_vae/music_vae_train.py:245-325]()

## Model Inference

For inference with a trained model, use the `TrainedModel` class which provides methods for loading checkpoints and running the model:

```python
# Load a trained model
model = TrainedModel(
    config=CONFIG_MAP['your_model_name'],
    batch_size=4,
    checkpoint_dir_or_path='/path/to/checkpoint')

# Sample from the model
samples = model.sample(n=4, length=64, temperature=0.5)
```

The sampling process in models like MusicVAE involves:

```mermaid
flowchart TD
    subgraph "Model Inference"
        z["Sample Latent Vector z"] --> dec["decoder.sample()"]
        dec --> tensors["Output Tensors"]
        tensors --> conv["data_converter.from_tensors()"]
        conv --> output["Generated Output"]
    end
```

Sources: [magenta/models/music_vae/trained_model.py:135-188](), [magenta/models/music_vae/trained_model.py:284-359]()

## Best Practices for Model Implementation

1. **Abstraction Adherence**: Strictly follow the abstract interfaces defined in base classes
2. **Separation of Concerns**: Separate data conversion, encoding, decoding, and model logic
3. **Configuration Design**: Create clear configurations with well-defined hyperparameters
4. **Testing**: Test your model components independently before integration

## Example Implementation Walkthrough

Here's a simplified walkthrough of implementing a custom MusicVAE model:

1. **Define Encoder**
   ```python
   class MyCustomEncoder(base_model.BaseEncoder):
     def build(self, hparams, is_training=True):
       # Set up encoder layers
     
     def encode(self, sequence, sequence_length):
       # Encode sequence and return output
   ```

2. **Define Decoder**
   ```python
   class MyCustomDecoder(base_model.BaseDecoder):
     def build(self, hparams, output_depth, is_training=True):
       # Set up decoder layers
     
     def reconstruction_loss(self, x_input, x_target, x_length, z=None, c_input=None):
       # Compute loss
     
     def sample(self, n, max_length=None, z=None, c_input=None):
       # Generate samples
   ```

3. **Create Data Converter**
   ```python
   class MyCustomConverter(data.BaseNoteSequenceConverter):
     def to_tensors(self, note_sequence):
       # Convert NoteSequence to tensors
     
     def from_tensors(self, tensors, controls=None):
       # Convert tensors back to NoteSequence
   ```

4. **Define Configuration**
   ```python
   CONFIG_MAP['my_custom_model'] = Config(
       model=MusicVAE(MyCustomEncoder(), MyCustomDecoder()),
       hparams=my_custom_hparams,
       data_converter=MyCustomConverter(),
       # Other configuration parameters
   )
   ```

5. **Train the Model**
   ```python
   run(CONFIG_MAP, tf_file_reader=tf.data.TFRecordDataset)
   ```

Sources: [magenta/models/music_vae/base_model.py:126-427](), [magenta/models/music_vae/configs.py:50-76](), [magenta/models/music_vae/music_vae_train.py:245-325]()

## Summary

Implementing a new model in Magenta requires:

1. Creating custom encoder and decoder implementations that extend the base classes
2. Implementing a data converter to transform between raw data and tensors
3. Defining a configuration that specifies the model architecture and hyperparameters
4. Using the training infrastructure to train and evaluate the model

Following this guide will help you implement new models that integrate with Magenta's existing infrastructure, allowing you to leverage the framework's data processing, training, and evaluation capabilities.