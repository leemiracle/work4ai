# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/installation.rst](docs/source/installation.rst)
- [montreal_forced_aligner/__init__.py](montreal_forced_aligner/__init__.py)
- [montreal_forced_aligner/alignment/mixins.py](montreal_forced_aligner/alignment/mixins.py)

</details>



The Montreal Forced Aligner (MFA) is a command-line tool for performing forced alignment of speech datasets, enabling researchers to automatically generate time-aligned phonetic transcriptions from audio recordings and their corresponding text transcripts. MFA leverages the Kaldi automatic speech recognition toolkit to align speech audio with phonetic representations at the phone and word level, producing TextGrid files compatible with acoustic analysis software like Praat.

For installation procedures, see [Installation and Setup](#1.1). For basic usage examples, see [Quick Start Guide](#1.2). For detailed command reference, see [Command Line Interface](#3.1).

## Core Capabilities

MFA provides several primary workflows through its command-line interface:

| Capability | CLI Command | Purpose |
|------------|-------------|---------|
| **Speech-Text Alignment** | `mfa align` | Align pre-existing transcripts with audio to generate time-aligned annotations |
| **Acoustic Model Training** | `mfa train` | Train custom acoustic models from speech corpora |
| **Speech Transcription** | `mfa transcribe` | Generate transcripts from audio using acoustic and language models |
| **Corpus Validation** | `mfa validate` | Validate corpus structure and pronunciation coverage |
| **G2P Model Training** | `mfa train_g2p` | Train grapheme-to-phoneme models for pronunciation generation |
| **Speaker Diarization** | `mfa diarize` | Classify and cluster speakers in audio recordings |

**Sources:** [README.md:9-11](), [montreal_forced_aligner/__init__.py:1-37]()

## System Architecture

MFA follows a layered architecture with distinct separation between user interface, core processing, and data persistence layers:

```mermaid
graph TB
    subgraph "CLI_Layer" ["Command Line Interface Layer"]
        mfa_cli["mfa CLI Entry Point"]
        align_corpus_cli["align_corpus_cli"]
        train_acoustic_model_cli["train_acoustic_model_cli"]
        validate_corpus_cli["validate_corpus_cli"]
        transcribe_corpus_cli["transcribe_corpus_cli"]
        g2p_cli["g2p_cli"]
    end
    
    subgraph "Core_Processing" ["Core Processing Layer"]
        CorpusAligner["CorpusAligner"]
        TrainableAligner["TrainableAligner"] 
        Transcriber["Transcriber"]
        PyniniGenerator["PyniniGenerator"]
        AlignMixin["AlignMixin"]
        CorpusMixin["CorpusMixin"]
    end
    
    subgraph "Data_Models" ["Data Management Layer"]
        DatabaseMixin["DatabaseMixin"]
        MultispeakerDictionary["MultispeakerDictionary"]
        AcousticModel["AcousticModel"]
        G2PModel["G2PModel"]
        LanguageModel["LanguageModel"]
    end
    
    subgraph "External_Dependencies" ["External Dependencies"]
        kaldi_toolkit["Kaldi ASR Toolkit"]
        speechbrain_lib["SpeechBrain"]
        sqlalchemy_orm["SQLAlchemy ORM"]
        postgresql_db["PostgreSQL/SQLite"]
    end
    
    mfa_cli --> align_corpus_cli
    mfa_cli --> train_acoustic_model_cli
    mfa_cli --> validate_corpus_cli
    mfa_cli --> transcribe_corpus_cli
    mfa_cli --> g2p_cli
    
    align_corpus_cli --> CorpusAligner
    train_acoustic_model_cli --> TrainableAligner
    transcribe_corpus_cli --> Transcriber
    g2p_cli --> PyniniGenerator
    
    CorpusAligner --> AlignMixin
    TrainableAligner --> AlignMixin
    AlignMixin --> CorpusMixin
    CorpusMixin --> DatabaseMixin
    
    CorpusAligner --> MultispeakerDictionary
    CorpusAligner --> AcousticModel
    TrainableAligner --> G2PModel
    Transcriber --> LanguageModel
    
    DatabaseMixin --> sqlalchemy_orm
    sqlalchemy_orm --> postgresql_db
    AlignMixin --> kaldi_toolkit
    PyniniGenerator --> speechbrain_lib
```

**Sources:** [montreal_forced_aligner/__init__.py:4-17](), [montreal_forced_aligner/alignment/mixins.py:34-94]()

## Data Processing Pipeline

MFA processes speech data through a standardized pipeline that transforms raw audio and text inputs into time-aligned annotations:

```mermaid
graph LR
    subgraph "Input_Data" ["Input Data"]
        audio_files["Audio Files (.wav, .flac)"]
        text_transcripts["Text Transcripts (.lab, .txt)"]
        pronunciation_dict["Pronunciation Dictionary (.dict)"]
        pretrained_models["Pretrained Models"]
    end
    
    subgraph "Corpus_Processing" ["Corpus Processing"]
        CorpusMixin_load["CorpusMixin.load_corpus()"]
        multiprocessing_corpus["multiprocessing.corpus functions"]
        text_normalization["Text Normalization"]
        utterance_segmentation["Utterance Segmentation"]
    end
    
    subgraph "Feature_Extraction" ["Feature Extraction"]
        mfcc_generation["MFCC Generation"]
        vad_detection["Voice Activity Detection"]
        ivector_extraction["iVector Extraction"]
        fmllr_adaptation["fMLLR Speaker Adaptation"]
    end
    
    subgraph "Alignment_Engine" ["Alignment Engine"]
        CompileTrainGraphsFunction["CompileTrainGraphsFunction"]
        AlignFunction["AlignFunction"]
        PhoneConfidenceFunction["PhoneConfidenceFunction"]
    end
    
    subgraph "Output_Generation" ["Output Generation"]
        textgrid_export["TextGrid Export"]
        alignment_analysis["Alignment Analysis"]
        model_output["Trained Model Output"]
    end
    
    audio_files --> CorpusMixin_load
    text_transcripts --> CorpusMixin_load
    pronunciation_dict --> CorpusMixin_load
    
    CorpusMixin_load --> multiprocessing_corpus
    multiprocessing_corpus --> text_normalization
    text_normalization --> utterance_segmentation
    
    utterance_segmentation --> mfcc_generation
    mfcc_generation --> vad_detection
    vad_detection --> ivector_extraction
    ivector_extraction --> fmllr_adaptation
    
    fmllr_adaptation --> CompileTrainGraphsFunction
    CompileTrainGraphsFunction --> AlignFunction
    AlignFunction --> PhoneConfidenceFunction
    
    PhoneConfidenceFunction --> textgrid_export
    PhoneConfidenceFunction --> alignment_analysis
    PhoneConfidenceFunction --> model_output
```

**Sources:** [montreal_forced_aligner/alignment/mixins.py:107-134](), [montreal_forced_aligner/alignment/mixins.py:221-243](), [montreal_forced_aligner/alignment/mixins.py:263-329]()

## Core Component Architecture

The system's core processing components are organized around mixins that provide specialized functionality through composition:

```mermaid
graph TB
    subgraph "Mixin_Hierarchy" ["Mixin Class Hierarchy"]
        MfaWorker["MfaWorker (Base)"]
        DatabaseMixin["DatabaseMixin"]
        CorpusMixin["CorpusMixin"]
        DictionaryMixin["DictionaryMixin"]
        AcousticCorpusMixin["AcousticCorpusMixin"]
        AlignMixin["AlignMixin"]
        MultispeakerDictionaryMixin["MultispeakerDictionaryMixin"]
    end
    
    subgraph "Concrete_Classes" ["Main Processing Classes"]
        CorpusAligner["CorpusAligner"]
        TrainableAligner["TrainableAligner"]
        Transcriber["Transcriber"]
        CorpusValidator["CorpusValidator"]
        DictionaryValidator["DictionaryValidator"]
    end
    
    subgraph "Model_Classes" ["Model Management"]
        AcousticModel["AcousticModel"]
        G2PModel["G2PModel"]
        LanguageModel["LanguageModel"]
        IvectorExtractorModel["IvectorExtractorModel"]
        TokenizerModel["TokenizerModel"]
    end
    
    MfaWorker --> DatabaseMixin
    DatabaseMixin --> CorpusMixin
    CorpusMixin --> DictionaryMixin
    DictionaryMixin --> MultispeakerDictionaryMixin
    CorpusMixin --> AcousticCorpusMixin
    AcousticCorpusMixin --> AlignMixin
    
    AlignMixin --> CorpusAligner
    AlignMixin --> TrainableAligner
    CorpusMixin --> Transcriber
    CorpusMixin --> CorpusValidator
    DictionaryMixin --> DictionaryValidator
    
    CorpusAligner -.-> AcousticModel
    TrainableAligner -.-> G2PModel
    Transcriber -.-> LanguageModel
    CorpusAligner -.-> IvectorExtractorModel
    CorpusValidator -.-> TokenizerModel
```

**Sources:** [montreal_forced_aligner/alignment/mixins.py:34-360]()

## Database Schema and ORM Integration

MFA uses SQLAlchemy ORM for data persistence, with a relational schema that captures corpus structure and alignment results:

| Table | Purpose | Key Relationships |
|-------|---------|------------------|
| `Corpus` | Top-level corpus metadata | Contains `Speaker` and `File` records |
| `Speaker` | Speaker information and clustering | Links to `Utterance` records |
| `File` | Audio file metadata | Contains `Utterance` records |
| `Utterance` | Individual utterance segments | Contains `WordInterval` and `PhoneInterval` |
| `Word` | Lexical items and pronunciations | Links to `WordInterval` via `Pronunciation` |
| `Phone` | Phonetic segments | Links to `PhoneInterval` records |
| `WordInterval` | Time-aligned word boundaries | References `Word` and `Utterance` |
| `PhoneInterval` | Time-aligned phone boundaries | References `Phone` and `Utterance` |

The `DatabaseMixin` class provides the core database connectivity and session management, while specialized mixins like `CorpusMixin` and `AlignMixin` provide domain-specific database operations.

**Sources:** [montreal_forced_aligner/alignment/mixins.py:22-25]()

## External Integration Points

MFA integrates with several external systems to provide its core functionality:

- **Kaldi ASR Toolkit**: Provides acoustic modeling, feature extraction, and alignment algorithms through command-line utilities
- **SpeechBrain**: Used for advanced neural network-based speech processing features
- **Pynini/OpenFst**: Finite state transducer library for G2P model training and pronunciation generation
- **PostgreSQL/SQLite**: Database backends for corpus and alignment data storage
- **Praat TextGrid Format**: Standard output format for time-aligned annotations

The system's modular design allows for easy extension and integration with additional speech processing tools while maintaining a consistent command-line interface.

**Sources:** [docs/source/installation.rst:10-17](), [docs/source/installation.rst:40-49](), [docs/source/installation.rst:147-152]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [Dockerfile](Dockerfile)
- [ci/docker_environment.yaml](ci/docker_environment.yaml)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/getting_started.rst](docs/source/getting_started.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/installation.rst](docs/source/installation.rst)
- [docs/source/user_guide/data_validation.rst](docs/source/user_guide/data_validation.rst)
- [docs/source/user_guide/dictionary_validation.rst](docs/source/user_guide/dictionary_validation.rst)
- [docs/source/user_guide/index.rst](docs/source/user_guide/index.rst)
- [environment.yml](environment.yml)
- [github_environment.yml](github_environment.yml)
- [montreal_forced_aligner/alignment/mixins.py](montreal_forced_aligner/alignment/mixins.py)
- [requirements.txt](requirements.txt)
- [rtd_environment.yml](rtd_environment.yml)
- [setup.cfg](setup.cfg)

</details>



This page provides comprehensive guidance for installing the Montreal Forced Aligner (MFA) and configuring it for initial use. MFA is a command-line tool that requires specific dependencies including Kaldi for speech processing functionality. Multiple installation methods are available to accommodate different user environments and requirements.

For information about using MFA after installation, see the Quick Start Guide [1.2](#1.2). For details about MFA's architecture and components, see System Architecture [2](#2).

## Installation Methods Overview

MFA can be installed through several methods, each with different advantages and use cases:

```mermaid
graph TD
    subgraph "Installation Methods"
        CONDA["conda install<br/>(Recommended)"]
        DOCKER["Docker Image"]
        PIP["pip install"]
        SOURCE["Source Build"]
    end
    
    subgraph "Package Sources"
        CONDA_FORGE["conda-forge Channel"]
        PYPI["PyPI Repository"] 
        GITHUB["GitHub Repository"]
        DOCKER_HUB["Docker Hub"]
    end
    
    subgraph "External Dependencies"
        KALDI["Kaldi Toolkit"]
        OPENFST["OpenFst"]
        POSTGRESQL["PostgreSQL"]
        PYTHON_DEPS["Python Packages"]
    end
    
    CONDA --> CONDA_FORGE
    DOCKER --> DOCKER_HUB
    PIP --> PYPI
    SOURCE --> GITHUB
    
    CONDA_FORGE --> KALDI
    CONDA_FORGE --> OPENFST
    CONDA_FORGE --> POSTGRESQL
    PYPI --> PYTHON_DEPS
    
    KALDI --> MFA_READY["MFA Ready"]
    OPENFST --> MFA_READY
    POSTGRESQL --> MFA_READY
    PYTHON_DEPS --> MFA_READY
```

**Installation Method Dependencies and Setup Flow**

Sources: [docs/source/installation.rst:13-69](), [setup.cfg:33-56](), [requirements.txt:1-17]()

## Conda Installation (Recommended)

Conda installation is the recommended method as it automatically handles all external dependencies including Kaldi binaries through the conda-forge ecosystem.

### Basic Installation

```bash
# Create new environment and install MFA
conda create -n aligner -c conda-forge montreal-forced-aligner

# Activate the environment
conda activate aligner

# Verify installation
mfa --help
```

### Using Mamba (Faster Alternative)

```bash
# Install mamba in base environment
conda activate base
conda install -c conda-forge mamba

# Create environment with mamba
mamba create -n aligner -c conda-forge montreal-forced-aligner
```

### Updating MFA

```bash
# Update to latest version
conda update -c conda-forge montreal-forced-aligner kalpy kaldi=*=cpu* --update-deps

# Or use the built-in update utility (MFA 3.0.5+)
mfa_update
```

The `mfa_update` script is defined in [setup.cfg:55]() as a console script that automates the update process.

Sources: [docs/source/installation.rst:13-38](), [setup.cfg:54-55]()

## Optional SpeechBrain Integration

SpeechBrain provides neural network-based speech processing capabilities for advanced features:

```bash
# Ensure you're in the MFA environment
conda activate aligner

# Install PyTorch (choose CPU or GPU version)
# CPU version:
conda install pytorch torchvision torchaudio cpuonly -c pytorch

# GPU version (CUDA 11.7):
conda install pytorch torchvision torchaudio pytorch-cuda=11.7 -c pytorch -c nvidia

# Install SpeechBrain
pip install speechbrain
```

Sources: [docs/source/installation.rst:40-49](), [ci/docker_environment.yaml:45-46]()

## Docker Installation

Docker provides a containerized environment with all dependencies pre-configured:

```mermaid
graph LR
    subgraph "Docker Installation Flow"
        PULL["docker pull<br/>mmcauliffe/montreal-forced-aligner"]
        RUN["docker run -it -v<br/>/path/to/data:/data"]
        SHELL["Interactive Shell<br/>with MFA Ready"]
    end
    
    subgraph "Container Components"
        MAMBAFORGE["condaforge/mambaforge:22.11.1-4"]
        MFA_USER["mfauser<br/>(non-root)"]
        MFA_ENV["/env<br/>(conda environment)"]
        MFA_ROOT["/mfa<br/>(MFA_ROOT_DIR)"]
    end
    
    PULL --> RUN
    RUN --> SHELL
    
    MAMBAFORGE --> MFA_USER
    MFA_USER --> MFA_ENV
    MFA_ENV --> MFA_ROOT
```

**Docker Container Architecture**

### Using Pre-built Images

```bash
# Pull the latest MFA Docker image
docker image pull mmcauliffe/montreal-forced-aligner:latest

# Run with data directory mounted
docker run -it -v /path/to/data/directory:/data mmcauliffe/montreal-forced-aligner:latest

# Inside the container, MFA commands work normally
mfa align --help
mfa model download acoustic english_mfa
```

### Building Custom Container

The [Dockerfile:1-18]() shows the container build process:

```dockerfile
FROM condaforge/mambaforge:22.11.1-4 as build

# Create non-root user to avoid PostgreSQL permissions issues
RUN useradd -ms /bin/bash mfauser
RUN chown -R mfauser /mfa

# Install MFA environment
RUN mamba env create -p /env -f docker_environment.yaml

# Initialize MFA database as non-root user
USER mfauser
ENV MFA_ROOT_DIR=/mfa
RUN conda run -p /env mfa server init
```

The user creation is crucial for avoiding PostgreSQL permission errors that occur when running as root.

Sources: [docs/source/installation.rst:70-128](), [Dockerfile:1-18](), [ci/docker_environment.yaml:1-51]()

## Pip Installation

Pip installation requires manual setup of external dependencies but provides more control over the Python environment:

```bash
# Create conda environment with minimal dependencies
# Linux/MacOS:
conda create -n aligner kaldi pynini

# Windows:
conda create -n aligner kaldi

# Activate environment
conda activate aligner

# Install MFA from PyPI
pip install montreal-forced-aligner

# Or install from GitHub
pip install git+https://github.com/MontrealCorpusTools/Montreal-Forced-Aligner.git
```

The core Python dependencies are defined in [requirements.txt:1-17]() and [setup.cfg:35-51]():

| Package | Purpose |
|---------|---------|
| `praatio>=6.0.0` | TextGrid processing |
| `tqdm` | Progress bars |
| `pyyaml` | Configuration files |
| `librosa` | Audio processing |
| `scikit-learn` | Machine learning utilities |
| `sqlalchemy>=2.0` | Database ORM |
| `click` | Command-line interface |
| `rich` | Terminal formatting |

Sources: [docs/source/installation.rst:157-177](), [requirements.txt:1-17](), [setup.cfg:35-51]()

## Source Installation

Source installation provides the most flexibility and is required for development:

### Prerequisites

```bash
# Install external dependencies
# 1. Download and build Kaldi from source
git clone https://github.com/kaldi-asr/kaldi
cd kaldi && follow installation instructions

# 2. Install OpenFst, OpenGrm, and Pynini (Linux/Mac only)
# 3. Ensure all binaries are on system PATH
```

### MFA Installation

```bash
# Clone MFA repository
git clone https://github.com/MontrealCorpusTools/Montreal-Forced-Aligner.git
cd Montreal-Forced-Aligner

# Install in development mode
pip install -e .

# Or standard installation
python setup.py install

# Verify installation
mfa -h
```

The main entry point is defined in [setup.cfg:61-62]():
```
[options.entry_points]
console_scripts =
    mfa = montreal_forced_aligner.command_line.mfa:mfa_cli
```

Sources: [docs/source/installation.rst:142-156](), [setup.cfg:61-62]()

## Initial Configuration

After installation, MFA requires initial setup for its database and file storage:

```mermaid
graph TD
    subgraph "MFA Configuration Setup"
        INSTALL["MFA Installed"]
        CHECK_ROOT["Check MFA_ROOT_DIR<br/>Environment Variable"]
        DEFAULT_ROOT["Default: ~/Documents/MFA"]
        CUSTOM_ROOT["Custom: $MFA_ROOT_DIR"]
        
        INIT_DB["Initialize Database<br/>mfa server init"]
        CREATE_DIRS["Create Directory Structure"]
        READY["MFA Ready for Use"]
    end
    
    subgraph "Directory Structure"
        ROOT_DIR["MFA Root Directory"]
        MODELS_DIR["pretrained_models/"]
        CONFIG_DIR["config/"]
        TEMP_DIR["temporary/"]
        DB_FILE["database.db"]
    end
    
    INSTALL --> CHECK_ROOT
    CHECK_ROOT --> DEFAULT_ROOT
    CHECK_ROOT --> CUSTOM_ROOT
    DEFAULT_ROOT --> INIT_DB
    CUSTOM_ROOT --> INIT_DB
    INIT_DB --> CREATE_DIRS
    CREATE_DIRS --> READY
    
    CREATE_DIRS --> ROOT_DIR
    ROOT_DIR --> MODELS_DIR
    ROOT_DIR --> CONFIG_DIR
    ROOT_DIR --> TEMP_DIR
    ROOT_DIR --> DB_FILE
```

**MFA Configuration and Directory Structure**

### Environment Variables

```bash
# Set custom MFA root directory (optional)
export MFA_ROOT_DIR=/path/to/mfa/data

# Set temporary directory for processing (optional)
export MFA_TEMP_DIR=/path/to/temp
```

### Database Initialization

```bash
# Initialize MFA database (automatic on first run)
mfa server init

# Start MFA server (for advanced usage)
mfa server start
```

### Directory Structure

MFA creates the following directory structure in the root directory:

```
MFA_ROOT_DIR/
├── pretrained_models/          # Downloaded acoustic and G2P models
├── config/                     # Configuration profiles
├── temporary/                  # Temporary processing files
├── database.db                 # SQLite database (default)
└── history/                    # Command history logs
```

Sources: [docs/source/installation.rst:178-182]()

## Version-Specific Installation

For compatibility with specific projects, you can install particular MFA versions:

```bash
# Install specific version
conda install montreal-forced-aligner=X.X.X

# Stable release versions
conda install -c conda-forge montreal-forced-aligner=2.2.17 openfst=1.8.2 kaldi=5.5.1068  # MFA 2.2
conda install -c conda-forge montreal-forced-aligner=2.1.7 openfst=1.8.2 kaldi=5.5.1068   # MFA 2.1
conda install -c conda-forge montreal-forced-aligner=2.0.6 openfst=1.8.2 kaldi=5.5.1068   # MFA 2.0
```

Sources: [docs/source/installation.rst:53-68]()

## Troubleshooting Common Installation Issues

### Conda Environment Conflicts

```bash
# Clean conda cache
conda clean --all

# Create fresh environment
conda create -n aligner_new -c conda-forge montreal-forced-aligner
```

### PostgreSQL Permission Errors (Docker)

The [Dockerfile:5-14]() demonstrates the solution by creating a non-root user before database initialization.

### Missing Kaldi Binaries

Verify Kaldi is properly installed:
```bash
# Test Kaldi availability
which gmm-align-compiled
which compile-train-graphs
```

### Python Package Conflicts

```bash
# Upgrade from non-conda installation
conda activate aligner
pip uninstall montreal-forced-aligner
conda install -c conda-forge montreal-forced-aligner
```

Sources: [docs/source/installation.rst:130-139](), [Dockerfile:5-14]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/changelog/changelog_2.2.rst](docs/source/changelog/changelog_2.2.rst)
- [montreal_forced_aligner/command_line/adapt.py](montreal_forced_aligner/command_line/adapt.py)
- [montreal_forced_aligner/command_line/align.py](montreal_forced_aligner/command_line/align.py)
- [montreal_forced_aligner/command_line/create_segments.py](montreal_forced_aligner/command_line/create_segments.py)
- [montreal_forced_aligner/command_line/diarize_speakers.py](montreal_forced_aligner/command_line/diarize_speakers.py)
- [montreal_forced_aligner/command_line/mfa.py](montreal_forced_aligner/command_line/mfa.py)
- [montreal_forced_aligner/command_line/train_dictionary.py](montreal_forced_aligner/command_line/train_dictionary.py)
- [montreal_forced_aligner/command_line/train_ivector_extractor.py](montreal_forced_aligner/command_line/train_ivector_extractor.py)
- [montreal_forced_aligner/command_line/transcribe.py](montreal_forced_aligner/command_line/transcribe.py)
- [montreal_forced_aligner/command_line/validate.py](montreal_forced_aligner/command_line/validate.py)
- [montreal_forced_aligner/data.py](montreal_forced_aligner/data.py)
- [montreal_forced_aligner/exceptions.py](montreal_forced_aligner/exceptions.py)
- [montreal_forced_aligner/helper.py](montreal_forced_aligner/helper.py)
- [montreal_forced_aligner/utils.py](montreal_forced_aligner/utils.py)
- [tests/test_commandline_align.py](tests/test_commandline_align.py)

</details>



This guide provides essential workflows for using MFA's core functionality: alignment, validation, and transcription. It assumes MFA is already installed and configured. For installation instructions, see [Installation and Setup](#1.1). For detailed command reference, see [Command Line Interface](#3.1).

## Core Workflows Overview

MFA provides several primary workflows accessible through the `mfa` command. Each workflow follows a similar pattern of specifying input data, models, and output locations.

### Workflow Command Structure

```mermaid
graph TD
    subgraph "CLI Entry Point"
        MFA_CLI["mfa_cli (mfa.py:113-118)"]
    end
    
    subgraph "Core Workflows"
        ALIGN_CMD["align_corpus_cli"]
        VALIDATE_CMD["validate_corpus_cli"] 
        TRANSCRIBE_CMD["transcribe_corpus_cli"]
        MODEL_CMD["model_cli"]
    end
    
    subgraph "Required Inputs"
        CORPUS["Corpus Directory<br/>(audio + text files)"]
        DICT["Dictionary Path<br/>(.dict or .yaml)"]
        ACOUSTIC["Acoustic Model<br/>(.zip or model name)"]
        LM["Language Model<br/>(.zip or model name)"]
    end
    
    subgraph "Core Classes"
        ALIGNER["PretrainedAligner"]
        VALIDATOR["PretrainedValidator<br/>TrainingValidator"]
        TRANSCRIBER["Transcriber"]
        MODEL_MGR["ModelManager"]
    end
    
    MFA_CLI --> ALIGN_CMD
    MFA_CLI --> VALIDATE_CMD
    MFA_CLI --> TRANSCRIBE_CMD
    MFA_CLI --> MODEL_CMD
    
    ALIGN_CMD --> CORPUS
    ALIGN_CMD --> DICT
    ALIGN_CMD --> ACOUSTIC
    ALIGN_CMD --> ALIGNER
    
    VALIDATE_CMD --> CORPUS
    VALIDATE_CMD --> DICT
    VALIDATE_CMD --> VALIDATOR
    
    TRANSCRIBE_CMD --> CORPUS
    TRANSCRIBE_CMD --> DICT
    TRANSCRIBE_CMD --> ACOUSTIC
    TRANSCRIBE_CMD --> LM
    TRANSCRIBE_CMD --> TRANSCRIBER
    
    MODEL_CMD --> MODEL_MGR
```

Sources: [montreal_forced_aligner/command_line/mfa.py:113-206](), [montreal_forced_aligner/command_line/align.py:22-165](), [montreal_forced_aligner/command_line/validate.py:23-150](), [montreal_forced_aligner/command_line/transcribe.py:29-144]()

## Corpus Structure Requirements

MFA expects a specific directory structure for input corpora:

### Expected File Organization

```mermaid
graph TD
    subgraph "Corpus Directory Structure"
        CORPUS_ROOT["corpus_directory/"]
        
        subgraph "Option 1: Speaker Subdirectories"
            SPEAKER1["speaker1/"]
            AUDIO1["audio1.wav"]
            TEXT1["audio1.txt"]
            SPEAKER2["speaker2/"]
            AUDIO2["audio2.wav"] 
            TEXT2["audio2.txt"]
        end
        
        subgraph "Option 2: Speaker Characters"
            FLAT_AUDIO["spk1_file1.wav<br/>spk1_file2.wav<br/>spk2_file1.wav"]
            FLAT_TEXT["spk1_file1.txt<br/>spk1_file2.txt<br/>spk2_file1.txt"]
        end
    end
    
    CORPUS_ROOT --> SPEAKER1
    CORPUS_ROOT --> SPEAKER2
    SPEAKER1 --> AUDIO1
    SPEAKER1 --> TEXT1
    SPEAKER2 --> AUDIO2
    SPEAKER2 --> TEXT2
    
    CORPUS_ROOT --> FLAT_AUDIO
    CORPUS_ROOT --> FLAT_TEXT
```

Sources: [montreal_forced_aligner/command_line/align.py:47-59](), [tests/test_commandline_align.py:198-249]()

## Alignment Workflow

Alignment is MFA's primary function, creating time-aligned transcriptions from audio and text files.

### Basic Alignment Command

```bash
mfa align corpus_directory dictionary_path acoustic_model_path output_directory
```

### Alignment Process Flow

```mermaid
graph LR
    subgraph "Input Processing"
        CORPUS_DIR["Corpus Directory"]
        DICT_PATH["Dictionary Path"]
        ACOUSTIC_PATH["Acoustic Model Path"]
    end
    
    subgraph "PretrainedAligner Processing"
        LOAD["Load Models & Corpus"]
        ALIGN_FUNC["aligner.align()"]
        ANALYZE["aligner.analyze_alignments()"]
        EXPORT["aligner.export_files()"]
    end
    
    subgraph "Output Generation"
        TEXTGRIDS["TextGrid Files"]
        JSON_OUT["JSON Files"]
        CSV_OUT["CSV Files"]
        ANALYSIS["alignment_analysis.csv"]
    end
    
    CORPUS_DIR --> LOAD
    DICT_PATH --> LOAD
    ACOUSTIC_PATH --> LOAD
    
    LOAD --> ALIGN_FUNC
    ALIGN_FUNC --> ANALYZE
    ANALYZE --> EXPORT
    
    EXPORT --> TEXTGRIDS
    EXPORT --> JSON_OUT
    EXPORT --> CSV_OUT
    EXPORT --> ANALYSIS
```

Sources: [montreal_forced_aligner/command_line/align.py:113-144](), [montreal_forced_aligner/alignment.py:9]()

### Common Alignment Options

| Option | Purpose | Example |
|--------|---------|---------|
| `--config_path` | Custom configuration | `--config_path config.yaml` |
| `--speaker_characters` | Use filename prefixes for speakers | `--speaker_characters 3` |
| `--output_format` | Output format | `--output_format json` |
| `--include_original_text` | Include source text in output | `--include_original_text` |
| `--clean` | Clean up temporary files | `--clean` |

### Example Alignment Commands

```bash
# Basic alignment with pretrained models
mfa align my_corpus english_us_arpa english_us_arpa aligned_output

# Alignment with custom configuration  
mfa align my_corpus my_dict.yaml my_model.zip output/ --config_path align_config.yaml

# JSON output with original text
mfa align my_corpus english_us_arpa english_us_arpa output/ --output_format json --include_original_text
```

Sources: [montreal_forced_aligner/command_line/align.py:40-91](), [tests/test_commandline_align.py:160-249]()

## Validation Workflow

Validation checks corpus and dictionary compatibility before alignment.

### Validation Commands

```bash
# Corpus validation only
mfa validate corpus_directory dictionary_path

# Validation with acoustic model testing
mfa validate corpus_directory dictionary_path --acoustic_model_path model_path
```

### Validation Process Components

```mermaid
graph TD
    subgraph "Validation Types"
        CORPUS_VAL["Corpus Validation"]
        DICT_VAL["Dictionary Validation"] 
        ACOUSTIC_VAL["Acoustic Validation"]
    end
    
    subgraph "Validator Classes"
        TRAINING_VAL["TrainingValidator"]
        PRETRAINED_VAL["PretrainedValidator"]
    end
    
    subgraph "Validation Checks"
        FILE_CHECK["File Format Validation"]
        SPEAKER_CHECK["Speaker Detection"]
        PHONE_CHECK["Phone Set Compatibility"]
        OOV_CHECK["Out-of-Vocabulary Detection"]
        ALIGNMENT_TEST["Test Alignment"]
    end
    
    CORPUS_VAL --> FILE_CHECK
    CORPUS_VAL --> SPEAKER_CHECK
    DICT_VAL --> PHONE_CHECK
    DICT_VAL --> OOV_CHECK
    ACOUSTIC_VAL --> ALIGNMENT_TEST
    
    TRAINING_VAL --> CORPUS_VAL
    TRAINING_VAL --> DICT_VAL
    PRETRAINED_VAL --> CORPUS_VAL
    PRETRAINED_VAL --> DICT_VAL
    PRETRAINED_VAL --> ACOUSTIC_VAL
```

Sources: [montreal_forced_aligner/command_line/validate.py:23-150](), [montreal_forced_aligner/validation/corpus_validator.py:15-17]()

### Validation Output

Validation generates reports identifying potential issues:
- Missing audio/text file pairs
- Unsupported file formats  
- Out-of-vocabulary words
- Phone set mismatches
- Speaker detection problems

Sources: [montreal_forced_aligner/command_line/validate.py:106-149]()

## Transcription Workflow

Transcription generates text from audio using acoustic and language models.

### Basic Transcription Command

```bash
mfa transcribe corpus_directory dictionary_path acoustic_model_path language_model_path output_directory
```

### Transcription Architecture

```mermaid
graph LR
    subgraph "Input Models"
        ACOUSTIC_MODEL["Acoustic Model"]
        LANG_MODEL["Language Model"] 
        DICTIONARY["Pronunciation Dictionary"]
    end
    
    subgraph "Transcriber Processing"
        SETUP["transcriber.setup()"]
        TRANSCRIBE["transcriber.transcribe()"]
        EXPORT_TRANS["transcriber.export_files()"]
    end
    
    subgraph "Output Options"
        TRANSCRIPTION["Text Transcriptions"]
        ALIGNMENTS["Time Alignments"]
        CONFIDENCE["Confidence Scores"]
    end
    
    ACOUSTIC_MODEL --> SETUP
    LANG_MODEL --> SETUP
    DICTIONARY --> SETUP
    
    SETUP --> TRANSCRIBE
    TRANSCRIBE --> EXPORT_TRANS
    
    EXPORT_TRANS --> TRANSCRIPTION
    EXPORT_TRANS --> ALIGNMENTS
    EXPORT_TRANS --> CONFIDENCE
```

Sources: [montreal_forced_aligner/command_line/transcribe.py:124-143](), [montreal_forced_aligner/transcription/transcriber.py:20-22]()

### Transcription Options

| Option | Purpose | Default |
|--------|---------|---------|
| `--output_type` | Generate transcription or alignment | `transcription` |
| `--language_model_weight` | LM influence on decoding | `16` |
| `--word_insertion_penalty` | Penalty for extra words | `1.0` |
| `--evaluation_mode` | Compare against reference text | `False` |

Sources: [montreal_forced_aligner/command_line/transcribe.py:68-104]()

## Model Management

MFA provides commands for downloading and managing pretrained models.

### Model Commands Overview

```mermaid
graph TD
    subgraph "Model Operations"
        DOWNLOAD["mfa model download"]
        LIST["mfa model list"]
        INSPECT["mfa model inspect"]
        SAVE["mfa model save"]
    end
    
    subgraph "Model Types"
        ACOUSTIC["Acoustic Models"]
        G2P["G2P Models"]
        LANG["Language Models"]
        IVECTOR["IVector Models"]
    end
    
    subgraph "Model Storage"
        REMOTE["Remote Repository<br/>(GitHub Releases)"]
        LOCAL["Local Model Cache<br/>(~/.local/share/mfa)"]
    end
    
    DOWNLOAD --> REMOTE
    DOWNLOAD --> LOCAL
    LIST --> LOCAL
    INSPECT --> LOCAL
    
    ACOUSTIC --> DOWNLOAD
    G2P --> DOWNLOAD
    LANG --> DOWNLOAD
    IVECTOR --> DOWNLOAD
```

Sources: [montreal_forced_aligner/command_line/mfa.py:190-191]()

### Common Model Commands

```bash
# List available models
mfa model list

# Download a model
mfa model download acoustic english_us_arpa

# Inspect model details
mfa model inspect english_us_arpa

# List downloaded models only
mfa model list --local
```

## Configuration and Common Options

Most MFA commands share common options for controlling behavior:

### Global Options

| Option | Purpose | Example |
|--------|---------|---------|
| `--profile` | Use specific configuration profile | `--profile my_profile` |
| `--verbose` | Enable verbose logging | `--verbose` |
| `--quiet` | Suppress output | `--quiet` |
| `--clean` | Clean temporary files after completion | `--clean` |
| `--debug` | Enable debug output | `--debug` |
| `--use_postgres` | Use PostgreSQL backend | `--use_postgres` |

### Configuration Files

MFA supports YAML configuration files for setting default parameters:

```yaml
# Example align_config.yaml
beam: 100
retry_beam: 400
uses_speaker_adaptation: true
feature_type: mfcc
```

Sources: [montreal_forced_aligner/command_line/utils.py:11](), [montreal_forced_aligner/helper.py:95-120]()

## Next Steps

After completing basic workflows:
- Explore advanced configuration options in [Configuration](#3.6)
- Learn about corpus preparation in [Corpus Management](#3.2)
- Understand model selection in [Model Management](#3.4)
- Review alignment analysis in [Alignment and Transcription](#3.5)

Sources: [montreal_forced_aligner/command_line/mfa.py:113-206](), [tests/test_commandline_align.py:11-814]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [montreal_forced_aligner/__init__.py](montreal_forced_aligner/__init__.py)
- [montreal_forced_aligner/abc.py](montreal_forced_aligner/abc.py)
- [montreal_forced_aligner/acoustic_modeling/trainer.py](montreal_forced_aligner/acoustic_modeling/trainer.py)
- [montreal_forced_aligner/alignment/base.py](montreal_forced_aligner/alignment/base.py)
- [montreal_forced_aligner/alignment/multiprocessing.py](montreal_forced_aligner/alignment/multiprocessing.py)
- [montreal_forced_aligner/command_line/train_acoustic_model.py](montreal_forced_aligner/command_line/train_acoustic_model.py)
- [montreal_forced_aligner/corpus/acoustic_corpus.py](montreal_forced_aligner/corpus/acoustic_corpus.py)
- [montreal_forced_aligner/corpus/base.py](montreal_forced_aligner/corpus/base.py)
- [montreal_forced_aligner/db.py](montreal_forced_aligner/db.py)
- [montreal_forced_aligner/models.py](montreal_forced_aligner/models.py)
- [tests/test_alignment_pretrained.py](tests/test_alignment_pretrained.py)

</details>



This document provides a comprehensive overview of the Montreal Forced Aligner (MFA) system architecture, focusing on the core components, data flow, and relationships between major subsystems. MFA is designed as a modular speech-text alignment system built on Kaldi functionality with a Python interface.

For information about specific processing workflows, see [Processing Pipeline](#2.3). For details about the database schema, see [Database Schema](#2.2). For component-specific implementation details, see [Core Components](#2.1).

## High-Level Architecture Overview

MFA follows a layered architecture pattern with clear separation between user interfaces, core processing logic, data persistence, and external dependencies.

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["Command Line Interface"]
        CONFIG["Configuration System"]
    end
    
    subgraph "Core Processing Layer"
        CORPUS["CorpusMixin"]
        ACOUSTIC["AcousticCorpusMixin"] 
        ALIGNER["CorpusAligner"]
        TRAINER["TrainableAligner"]
        MIXINS["Processing Mixins"]
    end
    
    subgraph "Model Management Layer"
        ACOUSTIC_MODEL["AcousticModel"]
        G2P_MODEL["G2PModel"]
        DICT_MODEL["DictionaryModel"]
        LM_MODEL["LanguageModel"]
    end
    
    subgraph "Data Persistence Layer"
        DATABASE["MfaSqlBase Schema"]
        FILESYSTEM["File System Storage"]
        TEMP_DIR["Temporary Directories"]
    end
    
    subgraph "Multiprocessing Layer"
        KALDI_FUNCS["KaldiFunction Classes"]
        MP_WORKERS["Multiprocessing Workers"]
        FEATURE_EXTRACT["Feature Extraction"]
    end
    
    subgraph "External Dependencies"
        KALDI["Kaldi Toolkit"]
        POSTGRES["PostgreSQL/SQLite"]
        KALPY["Kalpy Library"]
    end
    
    CLI --> CORPUS
    CLI --> ALIGNER
    CLI --> TRAINER
    
    CORPUS --> ACOUSTIC
    ACOUSTIC --> ALIGNER
    ALIGNER --> MIXINS
    
    ALIGNER --> ACOUSTIC_MODEL
    ALIGNER --> DICT_MODEL
    TRAINER --> ACOUSTIC_MODEL
    
    CORPUS --> DATABASE
    ALIGNER --> DATABASE
    TRAINER --> DATABASE
    
    MIXINS --> KALDI_FUNCS
    KALDI_FUNCS --> MP_WORKERS
    MP_WORKERS --> FEATURE_EXTRACT
    
    DATABASE --> POSTGRES
    KALDI_FUNCS --> KALDI
    FEATURE_EXTRACT --> KALPY
    
    ACOUSTIC_MODEL --> FILESYSTEM
    DICT_MODEL --> FILESYSTEM
    ALIGNER --> TEMP_DIR
```

**Sources:** [montreal_forced_aligner/__init__.py:1-38](), [montreal_forced_aligner/abc.py:1-700](), [montreal_forced_aligner/corpus/base.py:1-100]()

## Database-Centric Data Flow

The system centers around a comprehensive database schema that tracks all processing state and results.

```mermaid
graph LR
    subgraph "Input Processing"
        AUDIO_FILES["Audio Files"]
        TEXT_FILES["Text Files"]
        DICT_FILES["Dictionary Files"]
    end
    
    subgraph "Database Core"
        CORPUS_TBL["Corpus"]
        SPEAKER_TBL["Speaker"] 
        FILE_TBL["File"]
        UTTERANCE_TBL["Utterance"]
        WORD_TBL["Word"]
        PHONE_TBL["Phone"]
        INTERVALS["Interval Tables"]
    end
    
    subgraph "Processing Workers"
        PARSER["CorpusProcessWorker"]
        NORMALIZER["NormalizeTextFunction"]
        ALIGNER_FUNC["AlignFunction"]
        EXTRACTOR["AlignmentExtractionFunction"]
    end
    
    subgraph "Output Generation"
        TEXTGRIDS["TextGrid Files"]
        ALIGNMENTS["Alignment Results"]
        MODELS_OUT["Trained Models"]
    end
    
    AUDIO_FILES --> PARSER
    TEXT_FILES --> PARSER
    DICT_FILES --> PARSER
    
    PARSER --> CORPUS_TBL
    PARSER --> SPEAKER_TBL
    PARSER --> FILE_TBL
    PARSER --> UTTERANCE_TBL
    
    NORMALIZER --> WORD_TBL
    NORMALIZER --> PHONE_TBL
    
    ALIGNER_FUNC --> INTERVALS
    EXTRACTOR --> INTERVALS
    
    INTERVALS --> TEXTGRIDS
    INTERVALS --> ALIGNMENTS
    CORPUS_TBL --> MODELS_OUT
```

**Sources:** [montreal_forced_aligner/db.py:1-200](), [montreal_forced_aligner/corpus/multiprocessing.py:1-100](), [montreal_forced_aligner/alignment/multiprocessing.py:1-200]()

## Core Component Relationships

The system is built around several key mixin classes that provide specific functionality through composition.

```mermaid
graph TB
    subgraph "Abstract Base Classes"
        MFA_WORKER["MfaWorker"]
        DATABASE_MIXIN["DatabaseMixin"]
        TEMP_DIR_MIXIN["TemporaryDirectoryMixin"]
        MODEL_EXPORTER["ModelExporterMixin"]
    end
    
    subgraph "Core Mixins"
        CORPUS_MIXIN["CorpusMixin"]
        ACOUSTIC_MIXIN["AcousticCorpusMixin"]
        DICT_MIXIN["DictionaryMixin"]
        ALIGN_MIXIN["AlignMixin"]
        FEATURE_MIXIN["FeatureConfigMixin"]
    end
    
    subgraph "Concrete Workers"
        CORPUS_ALIGNER["CorpusAligner"]
        TRAINABLE_ALIGNER["TrainableAligner"]
        PRETRAINED_ALIGNER["PretrainedAligner"]
    end
    
    subgraph "Specialized Components"
        TRANSCRIBER["TranscriberMixin"]
        G2P_TRAINER["G2PTrainer"]
        LM_TRAINER["LanguageModelTrainer"]
    end
    
    MFA_WORKER --> CORPUS_MIXIN
    DATABASE_MIXIN --> CORPUS_MIXIN
    TEMP_DIR_MIXIN --> DATABASE_MIXIN
    
    CORPUS_MIXIN --> ACOUSTIC_MIXIN
    FEATURE_MIXIN --> ACOUSTIC_MIXIN
    
    ACOUSTIC_MIXIN --> CORPUS_ALIGNER
    DICT_MIXIN --> CORPUS_ALIGNER
    ALIGN_MIXIN --> CORPUS_ALIGNER
    
    CORPUS_ALIGNER --> PRETRAINED_ALIGNER
    CORPUS_ALIGNER --> TRAINABLE_ALIGNER
    MODEL_EXPORTER --> TRAINABLE_ALIGNER
    TRANSCRIBER --> TRAINABLE_ALIGNER
    
    CORPUS_ALIGNER --> TRANSCRIBER
    TRANSCRIBER --> G2P_TRAINER
    TRANSCRIBER --> LM_TRAINER
```

**Sources:** [montreal_forced_aligner/abc.py:439-500](), [montreal_forced_aligner/corpus/base.py:59-100](), [montreal_forced_aligner/alignment/base.py:95-108](), [montreal_forced_aligner/acoustic_modeling/trainer.py:117-150]()

## Multiprocessing and Job Distribution

MFA uses a sophisticated job distribution system to parallelize processing across multiple workers.

```mermaid
graph TB
    subgraph "Job Management"
        CORPUS_OBJ["Corpus Object"]
        JOB_TBL["Job Table"] 
        DICT2JOB["Dictionary2Job"]
        SPEAKER_ORDERING["SpeakerOrdering"]
    end
    
    subgraph "Processing Functions"
        KALDI_FUNC["KaldiFunction"]
        ALIGN_FUNC["AlignFunction"]
        FEATURE_FUNC["MfccFunction"]
        EXTRACT_FUNC["AlignmentExtractionFunction"]
        EXPORT_FUNC["ExportTextGridProcessWorker"]
    end
    
    subgraph "Arguments Classes"
        ALIGN_ARGS["AlignArguments"]
        FEATURE_ARGS["MfccArguments"]
        EXTRACT_ARGS["AlignmentExtractionArguments"]
        EXPORT_ARGS["ExportTextGridArguments"]
    end
    
    subgraph "Execution Framework"
        RUN_KALDI["run_kaldi_function"]
        MP_POOL["ThreadPool"]
        CALLBACK["Callback System"]
    end
    
    CORPUS_OBJ --> JOB_TBL
    JOB_TBL --> DICT2JOB
    JOB_TBL --> SPEAKER_ORDERING
    
    JOB_TBL --> ALIGN_ARGS
    JOB_TBL --> FEATURE_ARGS
    JOB_TBL --> EXTRACT_ARGS
    JOB_TBL --> EXPORT_ARGS
    
    ALIGN_ARGS --> ALIGN_FUNC
    FEATURE_ARGS --> FEATURE_FUNC
    EXTRACT_ARGS --> EXTRACT_FUNC
    EXPORT_ARGS --> EXPORT_FUNC
    
    KALDI_FUNC --> ALIGN_FUNC
    KALDI_FUNC --> FEATURE_FUNC
    KALDI_FUNC --> EXTRACT_FUNC
    
    RUN_KALDI --> MP_POOL
    MP_POOL --> CALLBACK
    CALLBACK --> KALDI_FUNC
```

**Sources:** [montreal_forced_aligner/alignment/multiprocessing.py:385-890](), [montreal_forced_aligner/abc.py:70-133](), [montreal_forced_aligner/utils.py:1-50](), [montreal_forced_aligner/db.py:180-194]()

## Model Management Architecture

The system provides a unified interface for managing different types of models used in speech processing.

```mermaid
graph TB
    subgraph "Model Base Classes"
        MFA_MODEL["MfaModel"]
        ARCHIVE["Archive"]
    end
    
    subgraph "Concrete Model Types"
        ACOUSTIC_MODEL["AcousticModel"]
        G2P_MODEL["G2PModel"] 
        DICT_MODEL["DictionaryModel"]
        LM_MODEL["LanguageModel"]
        IVECTOR_MODEL["IvectorExtractorModel"]
        TOKENIZER_MODEL["TokenizerModel"]
    end
    
    subgraph "Model Components"
        TRANSITION_MODEL["TransitionModel"]
        GMM_MODEL["AmDiagGmm"]
        LEXICON_COMPILER["LexiconCompiler"]
        MFCC_COMPUTER["MfccComputer"]
        PITCH_COMPUTER["PitchComputer"]
    end
    
    subgraph "Model Storage"
        MODEL_MANAGER["ModelManager"]
        MODEL_PATHS["Model File Paths"]
        META_JSON["meta.json"]
        PRETRAINED_REPO["Pretrained Repository"]
    end
    
    MFA_MODEL --> ARCHIVE
    ARCHIVE --> ACOUSTIC_MODEL
    ARCHIVE --> G2P_MODEL
    ARCHIVE --> DICT_MODEL
    ARCHIVE --> LM_MODEL
    ARCHIVE --> IVECTOR_MODEL
    ARCHIVE --> TOKENIZER_MODEL
    
    ACOUSTIC_MODEL --> TRANSITION_MODEL
    ACOUSTIC_MODEL --> GMM_MODEL
    ACOUSTIC_MODEL --> MFCC_COMPUTER
    ACOUSTIC_MODEL --> PITCH_COMPUTER
    
    DICT_MODEL --> LEXICON_COMPILER
    
    MODEL_MANAGER --> MODEL_PATHS
    MODEL_MANAGER --> PRETRAINED_REPO
    ARCHIVE --> META_JSON
```

**Sources:** [montreal_forced_aligner/models.py:97-360](), [montreal_forced_aligner/models.py:360-550](), [montreal_forced_aligner/abc.py:600-700]()

## Configuration and Workflow Management

MFA uses a workflow-based system to track processing state and support resumable operations.

```mermaid
graph LR
    subgraph "Configuration System"
        CONFIG_FILES["YAML Config Files"]
        CLI_ARGS["Command Line Arguments"]
        ENV_VARS["Environment Variables"]
        PROFILES["User Profiles"]
    end
    
    subgraph "Workflow Management"
        CORPUS_WORKFLOW["CorpusWorkflow"]
        WORKFLOW_TYPE["WorkflowType Enum"]
        CURRENT_FLAG["current: bool"]
        WORKING_DIR["working_directory"]
    end
    
    subgraph "Processing States"
        IMPORTED["imported: bool"]
        FEATURES_GEN["features_generated: bool"]
        ALIGN_DONE["alignment_done: bool"]
        TRANSCR_DONE["transcription_done: bool"]
        DIRTY_FLAG["dirty: bool"]
    end
    
    subgraph "Directory Structure"
        OUTPUT_DIR["output_directory"]
        SPLIT_DIR["split_directory"]
        LOG_DIR["log_directory"]
        TEMP_MODELS["temp_models"]
    end
    
    CONFIG_FILES --> WORKFLOW_TYPE
    CLI_ARGS --> WORKFLOW_TYPE
    ENV_VARS --> PROFILES
    
    WORKFLOW_TYPE --> CORPUS_WORKFLOW
    CURRENT_FLAG --> CORPUS_WORKFLOW
    WORKING_DIR --> CORPUS_WORKFLOW
    
    CORPUS_WORKFLOW --> IMPORTED
    CORPUS_WORKFLOW --> FEATURES_GEN
    CORPUS_WORKFLOW --> ALIGN_DONE
    CORPUS_WORKFLOW --> TRANSCR_DONE
    CORPUS_WORKFLOW --> DIRTY_FLAG
    
    WORKING_DIR --> OUTPUT_DIR
    OUTPUT_DIR --> SPLIT_DIR
    OUTPUT_DIR --> LOG_DIR
    OUTPUT_DIR --> TEMP_MODELS
```

**Sources:** [montreal_forced_aligner/db.py:800-850](), [montreal_forced_aligner/abc.py:327-373](), [montreal_forced_aligner/data.py:1-100](), [montreal_forced_aligner/config.py:1-100]()

## Key Database Tables and Relationships

The database schema captures the complete state of corpus processing and alignment results.

| Table | Purpose | Key Relationships |
|-------|---------|------------------|
| `Corpus` | Top-level corpus metadata | Links to `Job` table |
| `Speaker` | Speaker information | Links to `Dictionary`, `Utterance` |
| `File` | Audio/text file pairs | Links to `SoundFile`, `TextFile`, `Utterance` |
| `Utterance` | Individual speech segments | Links to `Speaker`, `File`, interval tables |
| `Word` | Dictionary words | Links to `Dictionary`, `Pronunciation`, `WordInterval` |
| `Phone` | Phone symbols | Links to `PhoneInterval` |
| `PhoneInterval` | Phone-level alignments | Links to `Phone`, `Utterance`, `CorpusWorkflow` |
| `WordInterval` | Word-level alignments | Links to `Word`, `Utterance`, `CorpusWorkflow` |
| `Job` | Processing job definitions | Links to `Corpus`, `Dictionary` via `Dictionary2Job` |
| `CorpusWorkflow` | Processing workflow state | Links to interval tables |

**Sources:** [montreal_forced_aligner/db.py:210-300](), [montreal_forced_aligner/db.py:632-750](), [montreal_forced_aligner/db.py:1200-1400]()

## Processing Pipeline Data Flow

The alignment process follows a structured pipeline with clear dependencies between stages.

```mermaid
graph TD
    subgraph "Input Validation"
        LOAD_CORPUS["load_corpus()"]
        VALIDATE_DICT["validate_dictionary()"]
        INSPECT_DB["inspect_database()"]
    end
    
    subgraph "Feature Processing"
        GENERATE_FEATURES["generate_features()"]
        CALC_CMVN["calculate_cmvn()"]
        NORMALIZE_TEXT["normalize_text()"]
    end
    
    subgraph "Alignment Pipeline"
        COMPILE_GRAPHS["compile_train_graphs()"]
        ALIGN_UTTS["align_utterances()"]
        CALC_FMLLR["calc_fmllr()"]
        COLLECT_ALIGN["collect_alignments()"]
    end
    
    subgraph "Output Generation"
        EXTRACT_ALIGN["extract_alignments()"]
        EXPORT_TEXTGRIDS["export_textgrids()"]
        EXPORT_MODELS["export_model()"]
    end
    
    LOAD_CORPUS --> VALIDATE_DICT
    VALIDATE_DICT --> INSPECT_DB
    INSPECT_DB --> GENERATE_FEATURES
    
    GENERATE_FEATURES --> CALC_CMVN
    CALC_CMVN --> NORMALIZE_TEXT
    NORMALIZE_TEXT --> COMPILE_GRAPHS
    
    COMPILE_GRAPHS --> ALIGN_UTTS
    ALIGN_UTTS --> CALC_FMLLR
    CALC_FMLLR --> COLLECT_ALIGN
    
    COLLECT_ALIGN --> EXTRACT_ALIGN
    EXTRACT_ALIGN --> EXPORT_TEXTGRIDS
    EXTRACT_ALIGN --> EXPORT_MODELS
```

**Sources:** [montreal_forced_aligner/alignment/base.py:344-410](), [montreal_forced_aligner/corpus/acoustic_corpus.py:500-700](), [montreal_forced_aligner/acoustic_modeling/trainer.py:500-600]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [montreal_forced_aligner/__init__.py](montreal_forced_aligner/__init__.py)
- [montreal_forced_aligner/abc.py](montreal_forced_aligner/abc.py)
- [montreal_forced_aligner/acoustic_modeling/trainer.py](montreal_forced_aligner/acoustic_modeling/trainer.py)
- [montreal_forced_aligner/alignment/base.py](montreal_forced_aligner/alignment/base.py)
- [montreal_forced_aligner/alignment/multiprocessing.py](montreal_forced_aligner/alignment/multiprocessing.py)
- [montreal_forced_aligner/command_line/train_acoustic_model.py](montreal_forced_aligner/command_line/train_acoustic_model.py)
- [montreal_forced_aligner/corpus/acoustic_corpus.py](montreal_forced_aligner/corpus/acoustic_corpus.py)
- [montreal_forced_aligner/corpus/base.py](montreal_forced_aligner/corpus/base.py)
- [montreal_forced_aligner/db.py](montreal_forced_aligner/db.py)
- [montreal_forced_aligner/models.py](montreal_forced_aligner/models.py)
- [tests/test_alignment_pretrained.py](tests/test_alignment_pretrained.py)

</details>



This document describes the fundamental architectural components of the Montreal Forced Aligner system and their relationships. It covers the main classes, mixins, and worker hierarchies that form the backbone of MFA's functionality. For detailed information about the database schema and ORM models, see [Database Schema](#2.2). For the data processing pipeline and workflow execution, see [Processing Pipeline](#2.3).

## System Architecture Overview

MFA follows a layered architecture with distinct separation of concerns across corpus management, model handling, database operations, and processing workflows. The system is built around several key abstractions that enable modular functionality and extensibility.

```mermaid
graph TB
    subgraph "Top-Level Workers"
        CorpusAligner["CorpusAligner"]
        TrainableAligner["TrainableAligner"]
        PretrainedAligner["PretrainedAligner"]
    end
    
    subgraph "Core Mixins"
        CorpusMixin["CorpusMixin"]
        AcousticCorpusMixin["AcousticCorpusMixin"]
        AlignMixin["AlignMixin"]
        DatabaseMixin["DatabaseMixin"]
        DictionaryMixin["DictionaryMixin"]
    end
    
    subgraph "Base Classes"
        MfaWorker["MfaWorker"]
        TopLevelMfaWorker["TopLevelMfaWorker"]
        KaldiFunction["KaldiFunction"]
    end
    
    subgraph "Model Types"
        AcousticModel["AcousticModel"]
        DictionaryModel["DictionaryModel"]
        G2PModel["G2PModel"]
        LanguageModel["LanguageModel"]
    end
    
    CorpusAligner --> AcousticCorpusMixin
    CorpusAligner --> AlignMixin
    TrainableAligner --> TopLevelMfaWorker
    PretrainedAligner --> CorpusAligner
    
    AcousticCorpusMixin --> CorpusMixin
    CorpusMixin --> DatabaseMixin
    AlignMixin --> DatabaseMixin
    DatabaseMixin --> MfaWorker
    TopLevelMfaWorker --> MfaWorker
    
    CorpusAligner --> AcousticModel
    CorpusAligner --> DictionaryModel
    TrainableAligner --> AcousticModel
```

Sources: [montreal_forced_aligner/alignment/base.py:95-107](), [montreal_forced_aligner/corpus/base.py:59-97](), [montreal_forced_aligner/abc.py:439-455](), [montreal_forced_aligner/acoustic_modeling/trainer.py:117-149]()

## Worker Class Hierarchy

The worker hierarchy provides the foundational structure for all MFA processing components. At the base is `MfaWorker`, which establishes common functionality for configuration parameter extraction and error handling.

```mermaid
graph TB
    MfaWorker["MfaWorker<br/>- extract_relevant_parameters()<br/>- get_configuration_parameters()"]
    
    subgraph "Mixin Layer"
        TemporaryDirectoryMixin["TemporaryDirectoryMixin<br/>- identifier<br/>- output_directory<br/>- corpus_output_directory"]
        DatabaseMixin["DatabaseMixin<br/>- db_engine<br/>- session()<br/>- initialize_database()"]
        FeatureConfigMixin["FeatureConfigMixin<br/>- mfcc_options<br/>- frame_shift<br/>- uses_cmvn"]
    end
    
    subgraph "Corpus Layer"
        CorpusMixin["CorpusMixin<br/>- corpus_directory<br/>- load_corpus()<br/>- jobs<br/>- speakers()"]
        AcousticCorpusMixin["AcousticCorpusMixin<br/>- generate_features()<br/>- has_alignments()<br/>- sound_file_errors"]
    end
    
    subgraph "Top-Level Workers"
        TopLevelMfaWorker["TopLevelMfaWorker<br/>- setup()<br/>- cleanup()<br/>- configuration"]
        CorpusAligner["CorpusAligner<br/>- align()<br/>- export_files()"]
        TrainableAligner["TrainableAligner<br/>- train()<br/>- export_model()"]
    end
    
    MfaWorker --> TemporaryDirectoryMixin
    TemporaryDirectoryMixin --> DatabaseMixin
    DatabaseMixin --> CorpusMixin
    CorpusMixin --> AcousticCorpusMixin
    AcousticCorpusMixin --> CorpusAligner
    MfaWorker --> TopLevelMfaWorker
    TopLevelMfaWorker --> TrainableAligner
```

Sources: [montreal_forced_aligner/abc.py:439-497](), [montreal_forced_aligner/abc.py:134-223](), [montreal_forced_aligner/abc.py:224-437](), [montreal_forced_aligner/corpus/base.py:59-138](), [montreal_forced_aligner/corpus/acoustic_corpus.py:79-112]()

## Database Integration Components

The database layer provides persistent storage for corpus metadata, alignment results, and processing workflows. The `DatabaseMixin` class manages database connections and session handling, while ORM models define the data schema.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `DatabaseMixin` | Database connection and session management | `initialize_database()`, `session()`, `db_engine` |
| `Corpus` | Corpus metadata and processing state | Properties for tracking completion status |
| `CorpusWorkflow` | Workflow execution tracking | `current`, `done`, `dirty`, `working_directory` |
| `Job` | Parallel processing job management | `construct_path()`, `dictionary_ids` |
| `Utterance` | Individual utterance data and features | `normalized_text`, `alignment_log_likelihood` |

The database schema supports both SQLite and PostgreSQL backends, with the choice controlled by the `config.USE_POSTGRES` setting. The system uses SQLAlchemy ORM for database operations and includes bulk update functionality for performance optimization.

Sources: [montreal_forced_aligner/abc.py:224-437](), [montreal_forced_aligner/db.py:210-281](), [montreal_forced_aligner/db.py:112-178]()

## Model Management System

MFA supports multiple model types through a unified `Archive` base class that handles model loading, validation, and metadata management. Each model type provides specific functionality for its domain.

```mermaid
graph LR
    subgraph "Model Base"
        Archive["Archive<br/>- source<br/>- dirname<br/>- meta<br/>- add_meta_file()"]
    end
    
    subgraph "Concrete Models"
        AcousticModel["AcousticModel<br/>- model_path<br/>- tree_path<br/>- mfcc_options<br/>- lexicon_compiler"]
        DictionaryModel["DictionaryModel<br/>- dictionary_path<br/>- phone_set_type<br/>- word_mapping"]
        G2PModel["G2PModel<br/>- fst_path<br/>- generate_pronunciations()"]
        LanguageModel["LanguageModel<br/>- arpa_path<br/>- carpa_path"]
        IvectorExtractorModel["IvectorExtractorModel<br/>- ie_path<br/>- extract_ivectors()"]
    end
    
    Archive --> AcousticModel
    Archive --> DictionaryModel
    Archive --> G2PModel
    Archive --> LanguageModel
    Archive --> IvectorExtractorModel
    
    AcousticModel -->|"uses"| DictionaryModel
    TrainableAligner -->|"produces"| AcousticModel
    CorpusAligner -->|"loads"| AcousticModel
```

Sources: [montreal_forced_aligner/models.py:97-358](), [montreal_forced_aligner/models.py:360-577](), [montreal_forced_aligner/models.py:686-893]()

## Processing Component Integration

The core processing components work together to execute alignment and training workflows. The `CorpusAligner` coordinates between corpus data, acoustic models, and output generation, while multiprocessing functions handle parallelizable tasks.

```mermaid
graph TD
    subgraph "Main Processing Classes"
        CorpusAligner["CorpusAligner<br/>montreal_forced_aligner.alignment.base"]
        AcousticCorpusPronunciationMixin["AcousticCorpusPronunciationMixin<br/>montreal_forced_aligner.corpus.acoustic_corpus"]
        AlignMixin["AlignMixin<br/>montreal_forced_aligner.alignment.mixins"]
    end
    
    subgraph "Multiprocessing Functions"
        AlignFunction["AlignFunction<br/>montreal_forced_aligner.alignment.multiprocessing"]
        CompileTrainGraphsFunction["CompileTrainGraphsFunction<br/>montreal_forced_aligner.alignment.multiprocessing"]
        AlignmentExtractionFunction["AlignmentExtractionFunction<br/>montreal_forced_aligner.alignment.multiprocessing"]
        ExportTextGridProcessWorker["ExportTextGridProcessWorker<br/>montreal_forced_aligner.alignment.multiprocessing"]
    end
    
    subgraph "Supporting Components"
        FeatureArchive["FeatureArchive<br/>kalpy.feat.data"]
        GmmAligner["GmmAligner<br/>kalpy.gmm.align"]
        LexiconCompiler["LexiconCompiler<br/>kalpy.fstext.lexicon"]
    end
    
    CorpusAligner --> AlignFunction
    CorpusAligner --> CompileTrainGraphsFunction
    CorpusAligner --> AlignmentExtractionFunction
    CorpusAligner --> ExportTextGridProcessWorker
    
    AlignFunction --> GmmAligner
    AlignFunction --> FeatureArchive
    CompileTrainGraphsFunction --> LexiconCompiler
    
    CorpusAligner -.->|"inherits from"| AcousticCorpusPronunciationMixin
    CorpusAligner -.->|"inherits from"| AlignMixin
```

Sources: [montreal_forced_aligner/alignment/base.py:95-127](), [montreal_forced_aligner/alignment/multiprocessing.py:385-488](), [montreal_forced_aligner/alignment/multiprocessing.py:550-673](), [montreal_forced_aligner/corpus/acoustic_corpus.py:626-675]()

## Configuration and Parameter Management

The configuration system allows flexible parameter specification through class-based parameter extraction and validation. Each worker class defines its configurable parameters through type hints, enabling automatic configuration parsing and validation.

| Configuration Aspect | Implementation | Key Methods |
|----------------------|----------------|-------------|
| Parameter Extraction | `MfaWorker.extract_relevant_parameters()` | Filters config dictionaries to relevant parameters |
| Type Validation | `MfaWorker.get_configuration_parameters()` | Uses type hints for parameter validation |
| Feature Configuration | `FeatureConfigMixin` | MFCC, pitch, and delta feature parameters |
| Alignment Configuration | `AlignMixin` | Beam search, acoustic scaling, silence boosting |

The configuration system supports both programmatic configuration and YAML file-based configuration, with command-line argument parsing integrated through the `parse_parameters()` class methods.

Sources: [montreal_forced_aligner/abc.py:456-497](), [montreal_forced_aligner/corpus/features.py:58-133](), [montreal_forced_aligner/alignment/mixins.py:45-89]()

---

# Page: Database Schema

# Database Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/changelog/changelog_3.0.rst](docs/source/changelog/changelog_3.0.rst)
- [montreal_forced_aligner/acoustic_modeling/trainer.py](montreal_forced_aligner/acoustic_modeling/trainer.py)
- [montreal_forced_aligner/alignment/multiprocessing.py](montreal_forced_aligner/alignment/multiprocessing.py)
- [montreal_forced_aligner/corpus/base.py](montreal_forced_aligner/corpus/base.py)
- [montreal_forced_aligner/corpus/multiprocessing.py](montreal_forced_aligner/corpus/multiprocessing.py)
- [montreal_forced_aligner/db.py](montreal_forced_aligner/db.py)
- [montreal_forced_aligner/dictionary/mixins.py](montreal_forced_aligner/dictionary/mixins.py)
- [montreal_forced_aligner/dictionary/multispeaker.py](montreal_forced_aligner/dictionary/multispeaker.py)

</details>



This document describes the SQLAlchemy ORM models that define MFA's database schema, their relationships, and how they map to the core processing workflows. The database serves as the central storage and coordination mechanism for all corpus data, dictionaries, alignments, and processing workflows.

For information about the broader system architecture, see [System Architecture](#2). For details about data processing pipelines, see [Processing Pipeline](#2.3).

## Overview

MFA uses SQLAlchemy ORM with support for both SQLite and PostgreSQL backends. The database schema is designed around a hierarchical structure: `Corpus` → `File` → `Utterance` → `Intervals`, with `Dictionary`, `Speaker`, and `Job` entities providing cross-cutting organizational structure.

The schema supports the complete MFA workflow from corpus loading through final alignment export, tracking metadata, processing state, and intermediate results at each stage.

## Core Entity Relationships

The database schema centers around several key entity types that mirror the linguistic and computational structure of forced alignment:

```mermaid
erDiagram
    Corpus ||--o{ Job : "has"
    Corpus ||--o{ CorpusWorkflow : "tracks"
    Corpus ||--o{ File : "contains"
    
    File ||--|| SoundFile : "has"
    File ||--o| TextFile : "has"
    File ||--o{ Utterance : "contains"
    File }o--o{ Speaker : "spoken_by"
    
    Speaker ||--o| Dictionary : "uses"
    Speaker ||--o{ Utterance : "speaks"
    
    Dictionary ||--|| Dialect : "belongs_to"
    Dictionary ||--o{ Word : "contains"
    Dictionary }o--o{ Job : "used_in"
    
    Word ||--o{ Pronunciation : "has"
    Word ||--|| WordType : "classified_as"
    
    Utterance ||--|| Job : "assigned_to"
    Utterance ||--o{ PhoneInterval : "aligned_to"
    Utterance ||--o{ WordInterval : "segmented_into"
    
    Phone ||--o{ PhoneInterval : "represents"
    Phone ||--|| PhoneType : "classified_as"
```

Sources: [montreal_forced_aligner/db.py:210-1500]()

## Primary Data Models

### Corpus and File Management

The `Corpus` model represents the top-level container for all processing data and tracks overall processing state:

| Field | Type | Purpose |
|-------|------|---------|
| `imported` | Boolean | Corpus files have been parsed and loaded |
| `text_normalized` | Boolean | Text normalization has been completed |
| `features_generated` | Boolean | MFCC features have been extracted |
| `alignment_done` | Boolean | Final alignment has been completed |
| `current_subset` | Integer | Current training subset size |

The `File` model connects audio and text data, with separate `SoundFile` and `TextFile` models storing format-specific metadata:

```mermaid
graph TD
    File["File<br/>name, relative_path"] --> SoundFile["SoundFile<br/>format, sample_rate, duration"]
    File --> TextFile["TextFile<br/>file_type, encoding"]
    File --> Utterance1["Utterance"]
    File --> Utterance2["Utterance"]
    File --> UtteranceN["..."]
```

Sources: [montreal_forced_aligner/db.py:872-960](), [montreal_forced_aligner/db.py:1018-1085](), [montreal_forced_aligner/db.py:1087-1125]()

### Dictionary and Linguistic Models

The dictionary subsystem models pronunciation lexicons with multi-speaker support:

```mermaid
graph LR
    Dictionary["Dictionary<br/>name, phone_set_type"] --> Dialect["Dialect<br/>name"]
    Dictionary --> Word1["Word<br/>word, word_type"]
    Dictionary --> Word2["Word"]
    Dictionary --> WordN["..."]
    
    Word1 --> Pron1["Pronunciation<br/>pronunciation, probability"]
    Word1 --> Pron2["Pronunciation"]
    
    Phone["Phone<br/>phone, mapping_id, phone_type"] --> PhoneInterval["PhoneInterval<br/>begin, end, confidence"]
```

The `Word` model uses `WordType` enum to classify entries:
- `WordType.speech`: Regular vocabulary words
- `WordType.silence`: Silence markers  
- `WordType.oov`: Out-of-vocabulary words
- `WordType.clitic`: Clitic attachments
- `WordType.cutoff`: Speech disfluencies

Sources: [montreal_forced_aligner/db.py:304-630](), [montreal_forced_aligner/db.py:632-667](), [montreal_forced_aligner/db.py:1127-1200](), [montreal_forced_aligner/db.py:1201-1270]()

### Processing Organization

The `Job` model partitions work across processing cores, while `CorpusWorkflow` tracks processing stages:

```mermaid
graph TD
    Job["Job<br/>id, corpus_id"] --> Utterance1["Utterance<br/>job_id=1"]
    Job --> Utterance2["Utterance<br/>job_id=1"] 
    Job2["Job<br/>id=2"] --> Utterance3["Utterance<br/>job_id=2"]
    
    CorpusWorkflow["CorpusWorkflow<br/>workflow_type, current, done"] --> WorkingDir["working_directory<br/>Path"]
```

The `WorkflowType` enum defines processing stages:
- `WorkflowType.acoustic_training`: Model training workflows
- `WorkflowType.alignment`: Alignment computation  
- `WorkflowType.transcript_verification`: Transcript checking

Sources: [montreal_forced_aligner/db.py:1489-1570](), [montreal_forced_aligner/db.py:1572-1615]()

## Utterance and Alignment Models

### Utterance Processing Pipeline

The `Utterance` model serves as the central unit of processing, tracking text normalization, feature extraction, and alignment results:

```mermaid
graph LR
    Utterance["Utterance"] --> Text["text<br/>(original)"]
    Utterance --> NormText["normalized_text<br/>(processed)"]
    Utterance --> Features["features<br/>(MFCC path)"]
    Utterance --> Alignment["alignment_log_likelihood<br/>(quality score)"]
    
    Utterance --> PhoneInt["PhoneInterval<br/>phone-level alignment"]
    Utterance --> WordInt["WordInterval<br/>word-level alignment"]
```

Key `Utterance` fields for processing state:
- `ignored`: Excluded from processing (bad audio, short length, etc.)
- `in_subset`: Included in current training subset
- `oovs`: Out-of-vocabulary words found
- `duration_deviation`: Phone duration z-score for quality assessment

Sources: [montreal_forced_aligner/db.py:1272-1488]()

### Alignment Intervals

The interval models store the final alignment results with hierarchical word and phone segmentation:

```mermaid
classDiagram
    class WordInterval {
        +begin: float
        +end: float  
        +word: str
        +confidence: float
        +utterance_id: int
        +workflow_id: int
    }
    
    class PhoneInterval {
        +begin: float
        +end: float
        +phone_id: int  
        +confidence: float
        +utterance_id: int
        +workflow_id: int
    }
    
    WordInterval --> Utterance
    PhoneInterval --> Utterance
    PhoneInterval --> Phone
```

Both interval types link to `CorpusWorkflow` to track which processing stage generated the alignment.

Sources: [montreal_forced_aligner/db.py:1617-1715](), [montreal_forced_aligner/db.py:1717-1810]()

## Data Flow Through Processing

The database schema supports MFA's multi-stage processing pipeline by tracking state transitions and intermediate results:

```mermaid
graph TB
    subgraph "Import Stage"
        Files[".wav/.lab files"] --> FileModel["File, SoundFile, TextFile"]
        FileModel --> UtteranceModel["Utterance.text"]
    end
    
    subgraph "Dictionary Setup" 
        DictFiles["dictionary.txt"] --> Dictionary["Dictionary, Word, Pronunciation"]
        Speakers["Speaker detection"] --> SpeakerModel["Speaker"]
    end
    
    subgraph "Text Normalization"
        UtteranceModel --> NormText["Utterance.normalized_text"]
        Dictionary --> OOVs["Utterance.oovs"]
    end
    
    subgraph "Feature Generation"
        NormText --> Features["Utterance.features<br/>(MFCC paths)"]
        Features --> JobSplit["Job assignment"]
    end
    
    subgraph "Alignment"
        JobSplit --> Alignment["Utterance.alignment_log_likelihood"]
        Alignment --> Intervals["PhoneInterval, WordInterval"]
    end
```

The `CorpusWorkflow` table coordinates this pipeline by tracking which stages have completed and maintaining separate working directories for each processing phase.

Sources: [montreal_forced_aligner/corpus/base.py:562-617](), [montreal_forced_aligner/corpus/base.py:662-907](), [montreal_forced_aligner/alignment/multiprocessing.py:675-797]()

## Database Operations and Helpers

### Bulk Operations

MFA uses custom bulk update operations to efficiently handle large corpora. The `bulk_update` function creates temporary tables for batch SQL updates:

```python
# Efficient batch updates using temporary tables
bulk_update(session, Utterance, update_mappings)
```

### Primary Key Management

The `get_next_primary_key` function ensures unique IDs across concurrent processes during corpus loading.

### Session Management

The database supports both thread-based (`session()`) and connection string-based (`db_string`) access patterns for multiprocessing scenarios.

Sources: [montreal_forced_aligner/db.py:112-178](), [montreal_forced_aligner/db.py:92-96](), [montreal_forced_aligner/corpus/base.py:140-151]()

## Configuration and Persistence

Database paths and connection details are managed through the configuration system, with support for both SQLite (default) and PostgreSQL backends through the `USE_POSTGRES` configuration flag.

The schema uses SQLAlchemy's declarative base (`MfaSqlBase`) with careful attention to relationship loading strategies (`joinedload`, `selectinload`, `subqueryload`) to optimize query performance for large corpora.

Sources: [montreal_forced_aligner/db.py:73](), [montreal_forced_aligner/corpus/base.py:142-150]()

---

# Page: Processing Pipeline

# Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/installation.rst](docs/source/installation.rst)
- [montreal_forced_aligner/acoustic_modeling/trainer.py](montreal_forced_aligner/acoustic_modeling/trainer.py)
- [montreal_forced_aligner/alignment/mixins.py](montreal_forced_aligner/alignment/mixins.py)
- [montreal_forced_aligner/alignment/multiprocessing.py](montreal_forced_aligner/alignment/multiprocessing.py)
- [montreal_forced_aligner/corpus/base.py](montreal_forced_aligner/corpus/base.py)
- [montreal_forced_aligner/corpus/features.py](montreal_forced_aligner/corpus/features.py)
- [montreal_forced_aligner/corpus/ivector_corpus.py](montreal_forced_aligner/corpus/ivector_corpus.py)
- [montreal_forced_aligner/db.py](montreal_forced_aligner/db.py)
- [montreal_forced_aligner/diarization/multiprocessing.py](montreal_forced_aligner/diarization/multiprocessing.py)
- [montreal_forced_aligner/diarization/speaker_diarizer.py](montreal_forced_aligner/diarization/speaker_diarizer.py)

</details>



This document describes the data flow through MFA's processing pipeline, from input files through feature extraction, alignment, and output generation. The pipeline transforms raw audio and text files into aligned TextGrid outputs through a series of coordinated processing stages.

For information about the core components that implement this pipeline, see [Core Components](#2.1). For details about the database schema that supports the pipeline, see [Database Schema](#2.2).

## Pipeline Overview

MFA's processing pipeline follows a multi-stage approach where data flows through distinct processing phases, each handled by specialized components. The pipeline is designed to be modular, allowing different stages to be executed independently or as part of a complete workflow.

### Main Pipeline Flow

```mermaid
graph TB
    subgraph "Input Data"
        AudioFiles["Audio Files (.wav, .flac)"]
        TextFiles["Text Files (.txt, .lab)"]
        DictFiles["Dictionary Files (.dict)"]
        ModelFiles["Pre-trained Models"]
    end
    
    subgraph "Corpus Loading"
        CorpusMixin["CorpusMixin"]
        DatabaseImport["DatabaseImportData"]
        FileData["FileData"]
        UtteranceData["UtteranceData"]
    end
    
    subgraph "Text Processing"
        NormalizeTextFunction["NormalizeTextFunction"]
        TextNormalization["Text Normalization"]
        OOVDetection["OOV Detection"]
    end
    
    subgraph "Feature Processing"
        MfccFunction["MfccFunction"]
        ComputeVadFunction["ComputeVadFunction"]
        ExtractIvectorsFunction["ExtractIvectorsFunction"]
        CalcFmllrFunction["CalcFmllrFunction"]
    end
    
    subgraph "Alignment Processing"
        CompileTrainGraphsFunction["CompileTrainGraphsFunction"]
        AlignFunction["AlignFunction"]
        AlignmentExtractionFunction["AlignmentExtractionFunction"]
    end
    
    subgraph "Output Generation"
        ExportTextGridProcessWorker["ExportTextGridProcessWorker"]
        TextGrids["TextGrid Files"]
        AlignmentResults["Alignment Results"]
    end
    
    AudioFiles --> CorpusMixin
    TextFiles --> CorpusMixin
    DictFiles --> CorpusMixin
    ModelFiles --> CorpusMixin
    
    CorpusMixin --> DatabaseImport
    DatabaseImport --> FileData
    DatabaseImport --> UtteranceData
    
    UtteranceData --> NormalizeTextFunction
    NormalizeTextFunction --> TextNormalization
    TextNormalization --> OOVDetection
    
    FileData --> MfccFunction
    MfccFunction --> ComputeVadFunction
    ComputeVadFunction --> ExtractIvectorsFunction
    ExtractIvectorsFunction --> CalcFmllrFunction
    
    CalcFmllrFunction --> CompileTrainGraphsFunction
    CompileTrainGraphsFunction --> AlignFunction
    AlignFunction --> AlignmentExtractionFunction
    
    AlignmentExtractionFunction --> ExportTextGridProcessWorker
    ExportTextGridProcessWorker --> TextGrids
    ExportTextGridProcessWorker --> AlignmentResults
```

**Sources:** [montreal_forced_aligner/corpus/base.py:59-138](), [montreal_forced_aligner/alignment/multiprocessing.py:385-488](), [montreal_forced_aligner/corpus/features.py:162-252]()

## Input Data Processing

The pipeline begins with loading and parsing input data through the `CorpusMixin` class, which handles multiple file formats and organizes data into a structured database representation.

### Corpus Loading and Database Import

```mermaid
graph TB
    subgraph "File Discovery"
        WalkDirectory["walk_files()"]
        FileDetection["File Type Detection"]
        FileMatching["Audio-Text Matching"]
    end
    
    subgraph "Data Structures"
        FileData["FileData"]
        UtteranceData["UtteranceData"]
        SpeakerData["Speaker Information"]
    end
    
    subgraph "Database Import"
        DatabaseImportData["DatabaseImportData"]
        FinalizeLoad["_finalize_load()"]
        SQLAlchemyObjects["SQLAlchemy ORM Objects"]
    end
    
    subgraph "Database Tables"
        CorpusTable["Corpus"]
        FileTable["File"]
        SpeakerTable["Speaker"]
        UtteranceTable["Utterance"]
        SoundFileTable["SoundFile"]
        TextFileTable["TextFile"]
    end
    
    WalkDirectory --> FileDetection
    FileDetection --> FileMatching
    FileMatching --> FileData
    FileData --> UtteranceData
    UtteranceData --> SpeakerData
    
    FileData --> DatabaseImportData
    UtteranceData --> DatabaseImportData
    SpeakerData --> DatabaseImportData
    
    DatabaseImportData --> FinalizeLoad
    FinalizeLoad --> SQLAlchemyObjects
    
    SQLAlchemyObjects --> CorpusTable
    SQLAlchemyObjects --> FileTable
    SQLAlchemyObjects --> SpeakerTable
    SQLAlchemyObjects --> UtteranceTable
    SQLAlchemyObjects --> SoundFileTable
    SQLAlchemyObjects --> TextFileTable
```

The `CorpusMixin` class coordinates file discovery and database import through several key methods:

- `load_corpus()` - Main entry point for corpus loading
- `_load_corpus()` - Handles file walking and data structure creation  
- `_finalize_load()` - Performs bulk database insertion

**Sources:** [montreal_forced_aligner/corpus/base.py:562-617](), [montreal_forced_aligner/db.py:210-281]()

### Text Normalization Pipeline

Text normalization occurs after corpus loading and prepares text for alignment by handling out-of-vocabulary words, applying phonological rules, and generating pronunciations.

```mermaid
graph LR
    subgraph "Text Input"
        RawText["Raw Text"]
        NormalizedText["normalized_text"]
        CharacterText["normalized_character_text"]
    end
    
    subgraph "Normalization Process"
        NormalizeTextFunction["NormalizeTextFunction"]
        TokenizeText["Tokenization"]
        SanitizeText["Text Sanitization"]
        WordMapping["Word Mapping"]
    end
    
    subgraph "Dictionary Processing"
        WordTable["Word Table"]
        PronunciationTable["Pronunciation Table"]
        OOVHandling["OOV Handling"]
        G2PGeneration["G2P Generation"]
    end
    
    RawText --> NormalizeTextFunction
    NormalizeTextFunction --> TokenizeText
    TokenizeText --> SanitizeText
    SanitizeText --> WordMapping
    
    WordMapping --> WordTable
    WordTable --> PronunciationTable
    WordMapping --> OOVHandling
    OOVHandling --> G2PGeneration
    
    WordTable --> NormalizedText
    G2PGeneration --> CharacterText
```

**Sources:** [montreal_forced_aligner/corpus/base.py:662-896](), [montreal_forced_aligner/corpus/multiprocessing.py:1-50]()

## Feature Processing Pipeline

Feature processing transforms raw audio into acoustic representations suitable for alignment. The pipeline supports multiple feature types and speaker adaptation techniques.

### Audio Feature Extraction

```mermaid
graph TB
    subgraph "Input"
        AudioSegment["Audio Segment (Kalpy)"]
        UtteranceInfo["Utterance Metadata"]
    end
    
    subgraph "Base Features"
        MfccComputer["MfccComputer"]
        PitchComputer["PitchComputer"]
        MfccFeatures["MFCC Features"]
        PitchFeatures["Pitch Features"]
    end
    
    subgraph "Processing Functions"
        MfccFunction["MfccFunction"]
        FinalFeatureFunction["FinalFeatureFunction"]
        FeatureArchive["FeatureArchive"]
    end
    
    subgraph "Advanced Features"
        ComputeVadFunction["ComputeVadFunction"]
        VadOutput["VAD Output"]
        CmvnNormalization["CMVN Normalization"]
        DeltaFeatures["Delta Features"]
    end
    
    AudioSegment --> MfccComputer
    UtteranceInfo --> MfccComputer
    MfccComputer --> MfccFeatures
    
    AudioSegment --> PitchComputer
    PitchComputer --> PitchFeatures
    
    MfccFeatures --> MfccFunction
    PitchFeatures --> MfccFunction
    MfccFunction --> FeatureArchive
    
    FeatureArchive --> FinalFeatureFunction
    FinalFeatureFunction --> ComputeVadFunction
    ComputeVadFunction --> VadOutput
    
    FeatureArchive --> CmvnNormalization
    CmvnNormalization --> DeltaFeatures
```

The `MfccFunction` class handles basic feature extraction:
- Processes utterances in batches through `_run()` method
- Uses `MfccComputer` and `PitchComputer` for feature calculation
- Outputs compressed matrices to ark files

**Sources:** [montreal_forced_aligner/corpus/features.py:162-252](), [montreal_forced_aligner/corpus/features.py:254-377]()

### Speaker Adaptation Features

```mermaid
graph LR
    subgraph "Adaptation Pipeline"
        BaseFeatures["Base Features"]
        CalcFmllrFunction["CalcFmllrFunction"]
        FmllrTransforms["fMLLR Transforms"]
        AdaptedFeatures["Speaker-Adapted Features"]
    end
    
    subgraph "Speaker Processing"
        SpeakerIvectors["Speaker iVectors"]
        ExtractIvectorsFunction["ExtractIvectorsFunction"]
        IvectorExtractor["IvectorExtractor"]
        SpeakerEmbeddings["Speaker Embeddings"]
    end
    
    BaseFeatures --> CalcFmllrFunction
    CalcFmllrFunction --> FmllrTransforms
    FmllrTransforms --> AdaptedFeatures
    
    BaseFeatures --> ExtractIvectorsFunction
    ExtractIvectorsFunction --> IvectorExtractor
    IvectorExtractor --> SpeakerIvectors
    SpeakerIvectors --> SpeakerEmbeddings
```

**Sources:** [montreal_forced_aligner/corpus/features.py:422-545](), [montreal_forced_aligner/corpus/ivector_corpus.py:285-314]()

## Alignment Processing Pipeline

The alignment pipeline creates training graphs and generates frame-level alignments between audio and text using acoustic models.

### Training Graph Compilation

```mermaid
graph TB
    subgraph "Graph Compilation"
        CompileTrainGraphsFunction["CompileTrainGraphsFunction"]
        TrainingGraphCompiler["TrainingGraphCompiler"]
        LexiconCompiler["LexiconCompiler"]
        FstArchive["FST Archive"]
    end
    
    subgraph "Input Components"
        AcousticModel["Acoustic Model"]
        TreeFile["Tree File"]
        Dictionary["Dictionary"]
        TextData["Normalized Text"]
    end
    
    subgraph "Graph Types"
        TrainingGraphs["Training Graphs"]
        AlignmentGraphs["Alignment Graphs"]
        DecodingGraphs["Decoding Graphs"]
    end
    
    AcousticModel --> TrainingGraphCompiler
    TreeFile --> TrainingGraphCompiler
    Dictionary --> LexiconCompiler
    LexiconCompiler --> TrainingGraphCompiler
    TextData --> TrainingGraphCompiler
    
    TrainingGraphCompiler --> CompileTrainGraphsFunction
    CompileTrainGraphsFunction --> FstArchive
    
    FstArchive --> TrainingGraphs
    FstArchive --> AlignmentGraphs  
    FstArchive --> DecodingGraphs
```

The `CompileTrainGraphsFunction` creates Finite State Transducer (FST) graphs for each utterance:
- Processes utterances by dictionary through `_run()` method
- Uses `TrainingGraphCompiler` with batch processing
- Exports graphs to archive files organized by job and dictionary

**Sources:** [montreal_forced_aligner/alignment/multiprocessing.py:385-488]()

### Alignment Generation

```mermaid
graph LR
    subgraph "Alignment Process"
        AlignFunction["AlignFunction"]
        GmmAligner["GmmAligner"]
        AlignmentArchive["AlignmentArchive"]
        WordAlignment["Word Alignment"]
    end
    
    subgraph "Inputs"
        FeatureArchive["Feature Archive"]
        TrainingGraphs["Training Graphs"]
        AcousticModel["Acoustic Model"]
    end
    
    subgraph "Outputs"
        PhoneAlignment["Phone Alignments"]
        WordSequence["Word Sequences"]
        LikelihoodScores["Likelihood Scores"]
    end
    
    FeatureArchive --> AlignFunction
    TrainingGraphs --> AlignFunction
    AcousticModel --> GmmAligner
    GmmAligner --> AlignFunction
    
    AlignFunction --> AlignmentArchive
    AlignmentArchive --> PhoneAlignment
    AlignmentArchive --> WordSequence
    AlignFunction --> LikelihoodScores
```

The `AlignFunction` performs the core alignment:
- Uses `GmmAligner` with beam search parameters
- Processes features through `FeatureArchive` objects
- Outputs alignments, word sequences, and likelihood scores

**Sources:** [montreal_forced_aligner/alignment/multiprocessing.py:550-673]()

## Output Generation Pipeline

The final stage converts alignment results into user-friendly formats, primarily TextGrid files compatible with Praat and other phonetics software.

### TextGrid Export Process

```mermaid
graph TB
    subgraph "Alignment Results"
        PhoneIntervals["PhoneInterval"]
        WordIntervals["WordInterval"]
        UtteranceData["Utterance Data"]
        SpeakerInfo["Speaker Info"]
    end
    
    subgraph "Export Processing"
        ExportTextGridProcessWorker["ExportTextGridProcessWorker"]
        ConstructTextGrid["construct_textgrid_output()"]
        TextGridFormatting["TextGrid Formatting"]
    end
    
    subgraph "Output Options"
        TextGridFormat["TextGrid (.TextGrid)"]
        JsonFormat["JSON (.json)"]
        CsvFormat["CSV (.csv)"]
        CleanupOptions["Cleanup Options"]
    end
    
    PhoneIntervals --> ExportTextGridProcessWorker
    WordIntervals --> ExportTextGridProcessWorker  
    UtteranceData --> ExportTextGridProcessWorker
    SpeakerInfo --> ExportTextGridProcessWorker
    
    ExportTextGridProcessWorker --> ConstructTextGrid
    ConstructTextGrid --> TextGridFormatting
    
    TextGridFormatting --> TextGridFormat
    TextGridFormatting --> JsonFormat
    TextGridFormatting --> CsvFormat
    TextGridFormatting --> CleanupOptions
```

The `ExportTextGridProcessWorker` handles output generation:
- Processes database intervals through SQLAlchemy queries
- Uses `construct_textgrid_output()` for format conversion
- Supports multiple output formats and cleanup options

**Sources:** [montreal_forced_aligner/alignment/multiprocessing.py:177-210](), [montreal_forced_aligner/textgrid.py:1-50]()

## Multiprocessing Architecture

MFA's processing pipeline uses extensive multiprocessing to handle large corpora efficiently. Each processing stage uses job-based parallelization with standardized argument classes and function interfaces.

### Multiprocessing Function Pattern

```mermaid
graph LR
    subgraph "Function Structure"
        ArgumentClass["*Arguments dataclass"]
        KaldiFunction["KaldiFunction"]
        RunMethod["_run() method"]
        CallbackSystem["Callback System"]
    end
    
    subgraph "Job Management"
        JobObjects["Job objects"]
        DatabaseSession["Database Session"]
        LoggingSystem["Logging System"]
        ErrorHandling["Error Handling"]
    end
    
    subgraph "Execution"
        RunKaldiFunction["run_kaldi_function()"]
        ProcessPool["Process Pool"]
        ResultCollection["Result Collection"]
    end
    
    ArgumentClass --> KaldiFunction
    KaldiFunction --> RunMethod
    RunMethod --> CallbackSystem
    
    JobObjects --> DatabaseSession
    DatabaseSession --> LoggingSystem
    LoggingSystem --> ErrorHandling
    
    KaldiFunction --> RunKaldiFunction
    RunKaldiFunction --> ProcessPool
    ProcessPool --> ResultCollection
```

Key multiprocessing components:
- **Arguments classes**: `MfccArguments`, `AlignArguments`, `CompileTrainGraphsArguments`, etc.
- **Function classes**: Inherit from `KaldiFunction` base class
- **Job distribution**: Uses `run_kaldi_function()` for parallel execution
- **Progress tracking**: Callback system for progress reporting

**Sources:** [montreal_forced_aligner/alignment/multiprocessing.py:110-175](), [montreal_forced_aligner/corpus/features.py:58-142](), [montreal_forced_aligner/abc.py:1-50]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/changelog/changelog_2.2.rst](docs/source/changelog/changelog_2.2.rst)
- [montreal_forced_aligner/command_line/adapt.py](montreal_forced_aligner/command_line/adapt.py)
- [montreal_forced_aligner/command_line/align.py](montreal_forced_aligner/command_line/align.py)
- [montreal_forced_aligner/command_line/create_segments.py](montreal_forced_aligner/command_line/create_segments.py)
- [montreal_forced_aligner/command_line/diarize_speakers.py](montreal_forced_aligner/command_line/diarize_speakers.py)
- [montreal_forced_aligner/command_line/mfa.py](montreal_forced_aligner/command_line/mfa.py)
- [montreal_forced_aligner/command_line/train_dictionary.py](montreal_forced_aligner/command_line/train_dictionary.py)
- [montreal_forced_aligner/command_line/train_ivector_extractor.py](montreal_forced_aligner/command_line/train_ivector_extractor.py)
- [montreal_forced_aligner/command_line/transcribe.py](montreal_forced_aligner/command_line/transcribe.py)
- [montreal_forced_aligner/command_line/validate.py](montreal_forced_aligner/command_line/validate.py)
- [montreal_forced_aligner/data.py](montreal_forced_aligner/data.py)
- [montreal_forced_aligner/exceptions.py](montreal_forced_aligner/exceptions.py)
- [montreal_forced_aligner/helper.py](montreal_forced_aligner/helper.py)
- [montreal_forced_aligner/utils.py](montreal_forced_aligner/utils.py)
- [tests/test_commandline_align.py](tests/test_commandline_align.py)

</details>



This document provides comprehensive guidance for end users of the Montreal Forced Aligner (MFA) command-line interface. It covers all available CLI operations, common workflows, configuration options, and best practices for achieving reliable speech-text alignment results.

For system architecture details, see [System Architecture](#2). For information about extending or contributing to MFA, see [Development Guide](#6).

## Overview

MFA provides a unified command-line interface through the `mfa` command, which dispatches to specialized sub-commands for different workflows. The system follows a modular architecture where each command corresponds to a specific class that handles the underlying processing.

### Core Command Structure

The main entry point [`montreal_forced_aligner/command_line/mfa.py:113-167`]() defines the central `mfa_cli` function that orchestrates all operations. Commands are organized into functional categories:

```mermaid
graph TD
    subgraph "MFA CLI Entry Point"
        mfa_cli["mfa_cli()"]
    end
    
    subgraph "Core Alignment Commands"
        align_corpus_cli["align_corpus_cli"]
        align_one_cli["align_one_cli"]
        validate_corpus_cli["validate_corpus_cli"]
    end
    
    subgraph "Training Commands"
        train_acoustic_model_cli["train_acoustic_model_cli"]
        train_g2p_cli["train_g2p_cli"]
        train_dictionary_cli["train_dictionary_cli"]
        train_ivector_cli["train_ivector_cli"]
    end
    
    subgraph "Transcription Commands"
        transcribe_corpus_cli["transcribe_corpus_cli"]
        transcribe_speechbrain_cli["transcribe_speechbrain_cli"]
        transcribe_whisper_cli["transcribe_whisper_cli"]
    end
    
    subgraph "Model Management"
        model_cli["model_cli"]
        adapt_model_cli["adapt_model_cli"]
    end
    
    subgraph "Utility Commands"
        g2p_cli["g2p_cli"]
        configure_cli["configure_cli"]
        server_cli["server_cli"]
        history_cli["history_cli"]
    end
    
    mfa_cli --> align_corpus_cli
    mfa_cli --> align_one_cli
    mfa_cli --> validate_corpus_cli
    mfa_cli --> train_acoustic_model_cli
    mfa_cli --> train_g2p_cli
    mfa_cli --> train_dictionary_cli
    mfa_cli --> train_ivector_cli
    mfa_cli --> transcribe_corpus_cli
    mfa_cli --> transcribe_speechbrain_cli
    mfa_cli --> transcribe_whisper_cli
    mfa_cli --> model_cli
    mfa_cli --> adapt_model_cli
    mfa_cli --> g2p_cli
    mfa_cli --> configure_cli
    mfa_cli --> server_cli
    mfa_cli --> history_cli
```

Sources: [`montreal_forced_aligner/command_line/mfa.py:180-205`]()

### Command-to-Class Mapping

Each CLI command delegates to a corresponding worker class that implements the core functionality:

```mermaid
graph LR
    subgraph "CLI Commands"
        align["align_corpus_cli"]
        validate["validate_corpus_cli"]
        transcribe["transcribe_corpus_cli"]
        train_acoustic["train_acoustic_model_cli"]
        adapt["adapt_model_cli"]
        train_dict["train_dictionary_cli"]
        diarize["diarize_speakers_cli"]
    end
    
    subgraph "Worker Classes"
        PretrainedAligner["PretrainedAligner"]
        TrainingValidator["TrainingValidator"]
        PretrainedValidator["PretrainedValidator"]
        Transcriber["Transcriber"]
        TrainableAligner["TrainableAligner"]
        AdaptingAligner["AdaptingAligner"]
        DictionaryTrainer["DictionaryTrainer"]
        SpeakerDiarizer["SpeakerDiarizer"]
    end
    
    align --> PretrainedAligner
    validate --> TrainingValidator
    validate --> PretrainedValidator
    transcribe --> Transcriber
    train_acoustic --> TrainableAligner
    adapt --> AdaptingAligner
    train_dict --> DictionaryTrainer
    diarize --> SpeakerDiarizer
```

Sources: [`montreal_forced_aligner/command_line/align.py:113`](), [`montreal_forced_aligner/command_line/validate.py:131-142`](), [`montreal_forced_aligner/command_line/transcribe.py:124`]()

## Common Workflows

### Corpus Alignment

The primary MFA workflow aligns audio files with their corresponding text transcriptions using a pronunciation dictionary and acoustic model.

#### Basic Alignment Command

```bash
mfa align corpus_directory dictionary.txt acoustic_model.zip output_directory
```

The `align` command is implemented in [`montreal_forced_aligner/command_line/align.py:22-165`]() and accepts these core arguments:

| Argument | Type | Description |
|----------|------|-------------|
| `corpus_directory` | Path | Directory containing audio and text files |
| `dictionary_path` | Path/String | Pronunciation dictionary file or model name |
| `acoustic_model_path` | Path/String | Acoustic model file or model name |
| `output_directory` | Path | Directory for alignment outputs |

#### Alignment Options

| Option | Default | Description |
|--------|---------|-------------|
| `--config_path` | None | YAML configuration file path |
| `--speaker_characters` | "0" | Characters from filename for speaker ID |
| `--audio_directory` | None | Separate audio directory root |
| `--output_format` | "long_textgrid" | Output format: `long_textgrid`, `short_textgrid`, `json`, `csv` |
| `--include_original_text` | False | Include original text in output |
| `--fine_tune` | False | Enable fine-tuning stage |

Sources: [`montreal_forced_aligner/command_line/align.py:40-91`]()

#### Example Usage

```bash
# Basic alignment with pretrained models
mfa align my_corpus english_us_arpa english_us_arpa alignments

# Alignment with custom configuration
mfa align my_corpus custom_dict.txt custom_model.zip alignments --config_path config.yaml

# Fine-tuned alignment with evaluation
mfa align my_corpus dict.txt model.zip alignments --fine_tune --reference_directory reference_alignments
```

Sources: [`tests/test_commandline_align.py:198-234`]()

### Corpus Validation

Validation helps diagnose corpus issues before running alignment or training workflows.

#### Validation Command Structure

```bash
mfa validate corpus_directory dictionary_path [acoustic_model_path] --output_directory validation_output
```

The validation system uses different classes based on whether an acoustic model is provided:

- `PretrainedValidator`: When acoustic model provided [`montreal_forced_aligner/command_line/validate.py:131-136`]()
- `TrainingValidator`: Without acoustic model [`montreal_forced_aligner/command_line/validate.py:138-142`]()

#### Validation Options

| Option | Description |
|--------|-------------|
| `--ignore_acoustics` | Skip acoustic feature validation |
| `--test_transcriptions` | Test transcription accuracy with language models |
| `--phone_groups_path` | Path to phone grouping configuration |
| `--rules_path` | Path to phonological rules configuration |

Sources: [`montreal_forced_aligner/command_line/validate.py:89-102`]()

### Speech Transcription

MFA provides multiple transcription backends for converting audio to text without requiring existing transcriptions.

#### Standard Transcription

Uses MFA's Kaldi-based pipeline with acoustic model, language model, and pronunciation dictionary:

```bash
mfa transcribe corpus_directory dictionary.txt acoustic_model.zip language_model.arpa output_directory
```

#### Whisper Transcription

Direct integration with OpenAI's Whisper model via faster-whisper:

```bash
mfa transcribe_whisper input_audio output_text --architecture base --language english
```

#### SpeechBrain Transcription

Uses SpeechBrain's pretrained ASR models:

```bash
mfa transcribe_speechbrain corpus_directory arabic output_directory --architecture wav2vec2
```

Sources: [`montreal_forced_aligner/command_line/transcribe.py:29-144`](), [`montreal_forced_aligner/command_line/transcribe.py:248-368`](), [`montreal_forced_aligner/command_line/transcribe.py:146-245`]()

### Model Training

#### Acoustic Model Training

```bash
mfa train_acoustic_model corpus_directory dictionary.txt output_model.zip
```

#### G2P Model Training

```bash
mfa train_g2p dictionary.txt output_g2p_model.zip
```

#### Dictionary Training

Calculates pronunciation probabilities from alignment data:

```bash
mfa train_dictionary corpus_directory dictionary.txt acoustic_model.zip output_directory
```

Sources: [`montreal_forced_aligner/command_line/train_dictionary.py:19-92`]()

## Configuration System

### Configuration Sources

MFA uses a hierarchical configuration system that combines:

1. Built-in defaults
2. Configuration files (YAML/JSON)
3. Command-line arguments
4. Environment variables

The configuration loading occurs in [`montreal_forced_aligner/command_line/mfa.py:124`]() via `config.load_configuration()`.

### Configuration File Format

Configuration files use YAML or JSON format and can specify parameters for any MFA component:

```yaml
# Alignment configuration
beam: 100
retry_beam: 400
uses_speaker_adaptation: true

# Feature configuration
features:
  type: mfcc
  low_frequency: 20
  high_frequency: 7800
  num_mel_bins: 23
  uses_deltas: true
  uses_delta_deltas: true

# Database configuration
use_postgres: true
```

### Common Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `beam` | int | 10 | Beam size for alignment |
| `retry_beam` | int | 40 | Retry beam for failed alignments |
| `uses_speaker_adaptation` | bool | true | Enable speaker adaptation |
| `num_jobs` | int | 3 | Number of parallel jobs |
| `use_postgres` | bool | true | Use PostgreSQL backend |
| `clean` | bool | false | Clean temporary files |

Sources: [`montreal_forced_aligner/helper.py:95-119`]()

## Input and Output Formats

### Corpus Structure

MFA expects corpora to follow specific directory structures with paired audio and text files:

```
corpus/
├── speaker1/
│   ├── utterance1.wav
│   ├── utterance1.txt
│   ├── utterance2.wav
│   └── utterance2.txt
└── speaker2/
    ├── utterance3.wav
    └── utterance3.txt
```

### Supported Audio Formats

MFA handles various audio formats through its sound file detection system [`montreal_forced_aligner/data.py:316-322`]():

- WAV files (direct support)
- Formats requiring SoX preprocessing (MP3, FLAC, etc.)

### Text File Types

The system supports multiple text file formats [`montreal_forced_aligner/data.py:287-298`]():

- `.txt` and `.lab`: Plain text transcriptions
- `.TextGrid`: Praat TextGrid format (long and short)
- `.json`: JSON format annotations

### Dictionary Format

Pronunciation dictionaries follow this format:

```
WORD	W ER D
EXAMPLE	IH G Z AE M P AH L
PRONUNCIATION	P R AH N AH N S IY EY SH AH N
```

With optional pronunciation probabilities:

```
WORD	0.8	W ER D
WORD	0.2	W ER
```

Sources: [`montreal_forced_aligner/utils.py:148-209`]()

### Output Formats

Alignment results can be exported in multiple formats controlled by the `--output_format` option:

| Format | Extension | Description |
|--------|-----------|-------------|
| `long_textgrid` | `.TextGrid` | Praat's verbose TextGrid format |
| `short_textgrid` | `.TextGrid` | Praat's compact TextGrid format |  
| `json` | `.json` | JSON with timing and label information |
| `csv` | `.csv` | Comma-separated values format |

Sources: [`montreal_forced_aligner/command_line/align.py:71-74`]()

## Error Handling and Debugging

### Common Error Types

MFA implements a comprehensive exception hierarchy [`montreal_forced_aligner/exceptions.py:24-69`]():

| Exception Class | Purpose |
|-----------------|---------|
| `MFAError` | Base exception class |
| `ThirdpartyError` | Issues with Kaldi/OpenFst dependencies |
| `CorpusError` | Corpus loading and parsing problems |
| `DictionaryError` | Dictionary format and content issues |
| `AlignmentError` | Alignment process failures |
| `ModelError` | Model loading and validation problems |

### Debugging Options

Common debugging flags available across commands:

| Flag | Purpose |
|------|---------|
| `--debug` | Enable detailed logging |
| `--verbose` | Increase output verbosity |
| `--clean` | Clean temporary files before running |
| `--no_use_mp` | Disable multiprocessing for debugging |

### Log Files and History

MFA maintains execution history and detailed logs. The `ExitHooks` class [`montreal_forced_aligner/command_line/mfa.py:53-111`]() captures:

- Command execution time
- Exit codes and exceptions
- Full command arguments
- MFA version information

Access command history via:

```bash
mfa history
```

Sources: [`montreal_forced_aligner/command_line/mfa.py:84-108`]()

## Advanced Features

### Speaker Diarization

Cluster utterances by speaker using ivector extractors:

```bash
mfa diarize corpus_directory ivector_extractor.zip output_directory
```

Options include:
- `--cluster_type`: Algorithm choice (mfa, kmeans, hdbscan, etc.)
- `--expected_num_speakers`: Known speaker count
- `--classify/--cluster`: Classification vs. clustering mode

Sources: [`montreal_forced_aligner/command_line/diarize_speakers.py:17-125`]()

### Model Adaptation

Adapt existing acoustic models to new datasets:

```bash
mfa adapt corpus_directory dictionary.txt acoustic_model.zip adapted_model.zip
```

This creates a speaker-adapted version of the base model optimized for the target corpus.

Sources: [`montreal_forced_aligner/command_line/adapt.py:20-117`]()

### Segmentation

Create speech segments from long audio files:

```bash
# VAD-based segmentation
mfa segment_vad corpus_directory output_directory

# Transcription-guided segmentation  
mfa segment corpus_directory dictionary.txt acoustic_model.zip output_directory
```

Sources: [`montreal_forced_aligner/command_line/create_segments.py:19-158`]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/changelog/changelog_2.2.rst](docs/source/changelog/changelog_2.2.rst)
- [montreal_forced_aligner/command_line/adapt.py](montreal_forced_aligner/command_line/adapt.py)
- [montreal_forced_aligner/command_line/align.py](montreal_forced_aligner/command_line/align.py)
- [montreal_forced_aligner/command_line/create_segments.py](montreal_forced_aligner/command_line/create_segments.py)
- [montreal_forced_aligner/command_line/diarize_speakers.py](montreal_forced_aligner/command_line/diarize_speakers.py)
- [montreal_forced_aligner/command_line/mfa.py](montreal_forced_aligner/command_line/mfa.py)
- [montreal_forced_aligner/command_line/train_dictionary.py](montreal_forced_aligner/command_line/train_dictionary.py)
- [montreal_forced_aligner/command_line/train_ivector_extractor.py](montreal_forced_aligner/command_line/train_ivector_extractor.py)
- [montreal_forced_aligner/command_line/transcribe.py](montreal_forced_aligner/command_line/transcribe.py)
- [montreal_forced_aligner/command_line/validate.py](montreal_forced_aligner/command_line/validate.py)
- [montreal_forced_aligner/config.py](montreal_forced_aligner/config.py)
- [montreal_forced_aligner/data.py](montreal_forced_aligner/data.py)
- [montreal_forced_aligner/exceptions.py](montreal_forced_aligner/exceptions.py)
- [montreal_forced_aligner/helper.py](montreal_forced_aligner/helper.py)
- [montreal_forced_aligner/utils.py](montreal_forced_aligner/utils.py)
- [tests/test_commandline_adapt.py](tests/test_commandline_adapt.py)
- [tests/test_commandline_align.py](tests/test_commandline_align.py)
- [tests/test_commandline_create_segments.py](tests/test_commandline_create_segments.py)
- [tests/test_commandline_g2p.py](tests/test_commandline_g2p.py)
- [tests/test_commandline_lm.py](tests/test_commandline_lm.py)
- [tests/test_commandline_model.py](tests/test_commandline_model.py)
- [tests/test_commandline_train.py](tests/test_commandline_train.py)
- [tests/test_commandline_transcribe.py](tests/test_commandline_transcribe.py)
- [tests/test_commandline_validate.py](tests/test_commandline_validate.py)

</details>



This page provides a comprehensive reference for MFA's command-line interface, covering all available commands, their arguments, options, and usage patterns. The CLI serves as the primary interface for all MFA functionality including alignment, training, transcription, and model management.

For information about system configuration and profiles, see [Configuration](#3.6). For details about corpus and dictionary preparation, see [Corpus Management](#3.2) and [Dictionary Management](#3.3).

## CLI Architecture Overview

MFA's command-line interface is built using the `rich_click` library and organized as a hierarchical command structure with `mfa` as the root command and various subcommands for different workflows.

### Main CLI Structure

```mermaid
graph TD
    mfa["mfa (root command)"]
    
    subgraph "Core Workflows"
        align["align"]
        transcribe["transcribe"]
        train["train"]
        validate["validate"]
    end
    
    subgraph "Specialized Workflows"
        align_one["align_one"]
        adapt["adapt"]
        segment["segment"]
        segment_vad["segment_vad"]
        diarize["diarize"]
        g2p["g2p"]
        train_g2p["train_g2p"]
        train_dictionary["train_dictionary"]
        train_ivector["train_ivector"]
        train_lm["train_lm"]
        train_tokenizer["train_tokenizer"]
    end
    
    subgraph "Transcription Variants"
        transcribe_speechbrain["transcribe_speechbrain"]
        transcribe_whisper["transcribe_whisper"]
    end
    
    subgraph "Model Management"
        model["model/models"]
    end
    
    subgraph "System Management"
        configure["configure"]
        server["server"]
        history["history"]
        version["version"]
        anchor["anchor"]
        tokenize["tokenize"]
    end
    
    mfa --> align
    mfa --> transcribe
    mfa --> train
    mfa --> validate
    mfa --> align_one
    mfa --> adapt
    mfa --> segment
    mfa --> segment_vad
    mfa --> diarize
    mfa --> g2p
    mfa --> train_g2p
    mfa --> train_dictionary
    mfa --> train_ivector
    mfa --> train_lm
    mfa --> train_tokenizer
    mfa --> transcribe_speechbrain
    mfa --> transcribe_whisper
    mfa --> model
    mfa --> configure
    mfa --> server
    mfa --> history
    mfa --> version
    mfa --> anchor
    mfa --> tokenize
```

Sources: [montreal_forced_aligner/command_line/mfa.py:180-205]()

### CLI Command to Core Class Mapping

```mermaid
graph LR
    subgraph "CLI Commands"
        align_cmd["align"]
        transcribe_cmd["transcribe"]
        train_cmd["train"]
        validate_cmd["validate"]
        adapt_cmd["adapt"]
        diarize_cmd["diarize"]
        g2p_cmd["g2p"]
        model_cmd["model"]
    end
    
    subgraph "Core Classes"
        PretrainedAligner["PretrainedAligner"]
        Transcriber["Transcriber"]
        TrainableAligner["TrainableAligner"]
        PretrainedValidator["PretrainedValidator"]
        AdaptingAligner["AdaptingAligner"]
        SpeakerDiarizer["SpeakerDiarizer"]
        PyniniGenerator["PyniniGenerator"]
        ModelManager["ModelManager"]
    end
    
    align_cmd --> PretrainedAligner
    transcribe_cmd --> Transcriber
    train_cmd --> TrainableAligner
    validate_cmd --> PretrainedValidator
    adapt_cmd --> AdaptingAligner
    diarize_cmd --> SpeakerDiarizer
    g2p_cmd --> PyniniGenerator
    model_cmd --> ModelManager
```

Sources: [montreal_forced_aligner/command_line/align.py:113-119](), [montreal_forced_aligner/command_line/transcribe.py:124-130](), [montreal_forced_aligner/command_line/validate.py:131-142](), [montreal_forced_aligner/command_line/adapt.py:93-98](), [montreal_forced_aligner/command_line/diarize_speakers.py:109-113]()

## Command Categories

### Core Workflow Commands

#### `mfa align`
Aligns speech corpora using pretrained acoustic models and pronunciation dictionaries.

**Basic Syntax:**
```bash
mfa align CORPUS_DIRECTORY DICTIONARY_PATH ACOUSTIC_MODEL_PATH OUTPUT_DIRECTORY [OPTIONS]
```

**Key Options:**
- `--config_path, -c`: Configuration file path
- `--speaker_characters, -s`: Number of characters for speaker identification
- `--audio_directory, -a`: Separate audio directory path
- `--output_format`: Output format (long_textgrid, short_textgrid, json, csv)
- `--include_original_text`: Include original utterance text
- `--fine_tune`: Enable fine-tuning stage
- `--g2p_model_path`: G2P model for OOV words

Sources: [montreal_forced_aligner/command_line/align.py:22-92]()

#### `mfa transcribe`
Transcribes audio using acoustic models, language models, and pronunciation dictionaries.

**Basic Syntax:**
```bash
mfa transcribe CORPUS_DIRECTORY DICTIONARY_PATH ACOUSTIC_MODEL_PATH LANGUAGE_MODEL_PATH OUTPUT_DIRECTORY [OPTIONS]
```

**Key Options:**
- `--output_type`: transcription or alignment output
- `--evaluate`: Evaluate against reference transcripts
- `--language_model_weight`: LM weight (default: 16)
- `--word_insertion_penalty`: WIP value (default: 1.0)

Sources: [montreal_forced_aligner/command_line/transcribe.py:29-106]()

#### `mfa train`
Trains acoustic models from scratch using speech corpora and pronunciation dictionaries.

**Basic Syntax:**
```bash
mfa train CORPUS_DIRECTORY DICTIONARY_PATH OUTPUT_MODEL_PATH [OPTIONS]
```

Sources: [montreal_forced_aligner/command_line/train_acoustic_model.py]()

#### `mfa validate`
Validates corpus and dictionary compatibility, with optional acoustic model testing.

**Basic Syntax:**
```bash
mfa validate CORPUS_DIRECTORY DICTIONARY_PATH [OPTIONS]
```

**Key Options:**
- `--acoustic_model_path`: Test with specific acoustic model
- `--ignore_acoustics`: Skip acoustic validation
- `--test_transcriptions`: Test transcription accuracy

Sources: [montreal_forced_aligner/command_line/validate.py:23-103]()

### Specialized Workflow Commands

#### `mfa align_one`
Aligns individual audio files with their transcripts.

**Basic Syntax:**
```bash
mfa align_one AUDIO_FILE TEXT_FILE DICTIONARY_PATH ACOUSTIC_MODEL_PATH OUTPUT_PATH [OPTIONS]
```

Sources: [tests/test_commandline_align.py:23-37]()

#### `mfa adapt`
Adapts existing acoustic models to new data.

**Basic Syntax:**
```bash
mfa adapt CORPUS_DIRECTORY DICTIONARY_PATH ACOUSTIC_MODEL_PATH OUTPUT_MODEL_PATH [OPTIONS]
```

Sources: [montreal_forced_aligner/command_line/adapt.py:20-77]()

#### `mfa diarize`
Performs speaker diarization using ivector extractors or SpeechBrain models.

**Basic Syntax:**
```bash
mfa diarize CORPUS_DIRECTORY IVECTOR_EXTRACTOR_PATH OUTPUT_DIRECTORY [OPTIONS]
```

**Key Options:**
- `--expected_num_speakers, -s`: Known number of speakers
- `--classify/--cluster`: Classification vs clustering mode
- `--cluster_type`: Algorithm type (mfa, agglomerative, etc.)
- `--cuda/--no_cuda`: GPU acceleration for SpeechBrain

Sources: [montreal_forced_aligner/command_line/diarize_speakers.py:17-87]()

### G2P and Dictionary Commands

#### `mfa g2p`
Generates pronunciations using G2P models.

**Basic Syntax:**
```bash
mfa g2p INPUT_PATH G2P_MODEL_PATH OUTPUT_PATH [OPTIONS]
```

**Key Options:**
- `--dictionary_path`: Filter words already in dictionary
- `--num_pronunciations`: Number of pronunciations per word
- `--g2p_threshold`: Cost threshold for alternative paths

Sources: [tests/test_commandline_g2p.py:14-25]()

#### `mfa train_g2p`
Trains G2P models from pronunciation dictionaries.

**Basic Syntax:**
```bash
mfa train_g2p DICTIONARY_PATH OUTPUT_MODEL_PATH [OPTIONS]
```

Sources: [tests/test_commandline_g2p.py:145-173]()

#### `mfa train_dictionary`
Calculates pronunciation probabilities from alignment results.

**Basic Syntax:**
```bash
mfa train_dictionary CORPUS_DIRECTORY DICTIONARY_PATH ACOUSTIC_MODEL_PATH OUTPUT_DIRECTORY [OPTIONS]
```

Sources: [montreal_forced_aligner/command_line/train_dictionary.py:19-65]()

### Transcription Variants

#### `mfa transcribe_speechbrain`
Transcribes using SpeechBrain ASR models.

**Basic Syntax:**
```bash
mfa transcribe_speechbrain CORPUS_DIRECTORY LANGUAGE OUTPUT_DIRECTORY [OPTIONS]
```

**Supported Languages:** arabic, german, english, spanish, french, italian, kinyarwanda, portuguese, mandarin

Sources: [montreal_forced_aligner/command_line/transcribe.py:146-220]()

#### `mfa transcribe_whisper`
Transcribes using Whisper ASR models.

**Basic Syntax:**
```bash
mfa transcribe_whisper INPUT_PATH OUTPUT_PATH [OPTIONS]
```

**Key Options:**
- `--architecture`: Model size (tiny, small, medium, large, etc.)
- `--language`: Target language
- `--vad`: Use VAD for utterance splitting
- `--incremental`: Save progress incrementally

Sources: [montreal_forced_aligner/command_line/transcribe.py:248-320]()

### Segmentation Commands

#### `mfa segment_vad`
Segments audio using voice activity detection.

**Basic Syntax:**
```bash
mfa segment_vad CORPUS_DIRECTORY OUTPUT_DIRECTORY [OPTIONS]
```

Sources: [montreal_forced_aligner/command_line/create_segments.py:19-63]()

#### `mfa segment`
Segments audio using transcription-based methods.

**Basic Syntax:**
```bash
mfa segment CORPUS_DIRECTORY DICTIONARY_PATH ACOUSTIC_MODEL_PATH OUTPUT_DIRECTORY [OPTIONS]
```

Sources: [montreal_forced_aligner/command_line/create_segments.py:92-128]()

## Common Options and Patterns

### Universal Options
Most MFA commands support these common options:

| Option | Short | Description |
|--------|--------|-------------|
| `--config_path` | `-c` | Path to YAML configuration file |
| `--speaker_characters` | `-s` | Characters for speaker ID (default: directory names) |
| `--audio_directory` | `-a` | Separate audio file directory |
| `--clean` | | Clean temporary files before processing |
| `--verbose` | `-v` | Enable verbose output |
| `--quiet` | `-q` | Suppress output |
| `--debug` | | Enable debug logging |
| `--help` | `-h` | Show command help |

Sources: [montreal_forced_aligner/command_line/utils.py]()

### Profile and Database Options
| Option | Description |
|--------|-------------|
| `--profile` | Configuration profile name |
| `--use_postgres/--no_use_postgres` | Database backend choice |
| `--temp_directory` | Temporary file location |
| `--num_jobs` | Number of parallel jobs |

### Output Format Options
Many commands support standardized output formats:
- `long_textgrid`: Praat long TextGrid format (default)
- `short_textgrid`: Praat short TextGrid format  
- `json`: JSON format
- `csv`: CSV format

Sources: [montreal_forced_aligner/command_line/align.py:70-75]()

## Model Management Commands

### `mfa model`
Comprehensive model management interface with multiple subcommands:

**Download Models:**
```bash
mfa model download MODEL_TYPE [MODEL_NAME] [OPTIONS]
```

**Inspect Models:**
```bash
mfa model inspect MODEL_TYPE MODEL_NAME
```

**Save Models:**
```bash
mfa model save MODEL_TYPE SOURCE_PATH --name MODEL_NAME [OPTIONS]
```

**Add Words to Dictionaries:**
```bash
mfa model add_words DICTIONARY_NAME WORD_LIST_PATH
```

Sources: [tests/test_commandline_model.py:44-57](), [tests/test_commandline_model.py:151-167]()

## System Management Commands

### `mfa configure`
Manages global MFA configuration and profiles.

### `mfa server`
Controls PostgreSQL database server for MFA operations.

### `mfa history`
Shows command execution history with timing and status information.

### `mfa version`
Displays current MFA version.

Sources: [montreal_forced_aligner/command_line/mfa.py:168-177]()

## Error Handling and Exit Codes

The CLI implements comprehensive error handling through the `ExitHooks` class:

```mermaid
graph TD
    mfa_start["MFA Command Start"]
    exit_hooks["ExitHooks.hook()"]
    command_exec["Command Execution"]
    success["Success (exit code 0)"]
    error["Error (exit code 1)"]
    history_save["history_save_handler()"]
    cleanup["Cleanup"]
    
    mfa_start --> exit_hooks
    exit_hooks --> command_exec
    command_exec --> success
    command_exec --> error
    success --> history_save
    error --> history_save
    history_save --> cleanup
```

The system tracks:
- Command execution time
- Exit codes and exceptions
- MFA version information
- Command history for debugging

Sources: [montreal_forced_aligner/command_line/mfa.py:53-111]()

## Configuration and Context Handling

Commands parse configuration through a standardized pattern:

1. **Profile Selection:** Commands accept `--profile` to select configuration profiles
2. **Configuration Updates:** `config.update_configuration(kwargs)` applies command-line overrides
3. **Parameter Parsing:** Each command class implements `parse_parameters()` to merge config files, command-line args, and defaults
4. **Context Passing:** Click context and args are passed to enable flexible parameter handling

Sources: [montreal_forced_aligner/command_line/align.py:98-118](), [montreal_forced_aligner/command_line/transcribe.py:112-129]()

---

# Page: Corpus Management

# Corpus Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [montreal_forced_aligner/acoustic_modeling/trainer.py](montreal_forced_aligner/acoustic_modeling/trainer.py)
- [montreal_forced_aligner/alignment/multiprocessing.py](montreal_forced_aligner/alignment/multiprocessing.py)
- [montreal_forced_aligner/corpus/base.py](montreal_forced_aligner/corpus/base.py)
- [montreal_forced_aligner/db.py](montreal_forced_aligner/db.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_corpus.py](tests/test_corpus.py)
- [tests/test_dict.py](tests/test_dict.py)

</details>



This document covers the preparation, loading, and management of speech corpora in MFA. It explains supported file formats, corpus organization requirements, the loading process, and validation procedures. For information about alignment and transcription workflows that use corpora, see [Alignment and Transcription](#3.5). For dictionary management and pronunciation handling, see [Dictionary Management](#3.3).

## Corpus Structure Requirements

MFA expects corpora to be organized in a specific directory structure that groups files by speaker. The corpus loading process is handled by the `CorpusMixin` class, which serves as the foundation for all corpus-based operations.

### Basic Organization

```
corpus_directory/
├── speaker1/
│   ├── utterance1.wav
│   ├── utterance1.lab
│   ├── utterance2.wav
│   └── utterance2.lab
├── speaker2/
│   ├── utterance1.wav
│   ├── utterance1.lab
│   └── utterance2.wav
└── speaker2/
    └── utterance2.lab
```

The `CorpusMixin` constructor accepts several parameters to control corpus parsing:

- `corpus_directory`: Path to the main corpus directory
- `speaker_characters`: Number of characters in filenames to use for speaker identification (deprecated)
- `ignore_speakers`: Flag to discard speaker information during processing
- `oov_count_threshold`: Threshold for treating words as out-of-vocabulary items

```mermaid
graph TD
    CD["corpus_directory"] --> SP1["speaker1/"]
    CD --> SP2["speaker2/"]
    CD --> SP3["speaker_n/"]
    
    SP1 --> WAV1["utterance1.wav"]
    SP1 --> LAB1["utterance1.lab"]
    SP1 --> WAV2["utterance2.wav"]
    SP1 --> LAB2["utterance2.lab"]
    
    SP2 --> WAV3["utterance1.wav"]
    SP2 --> LAB3["utterance1.lab"]
    
    WAV1 --> FD1["FileData"]
    LAB1 --> FD1
    WAV2 --> FD2["FileData"]
    LAB2 --> FD2
    
    FD1 --> UD1["UtteranceData"]
    FD2 --> UD2["UtteranceData"]
```

Sources: [montreal_forced_aligner/corpus/base.py:98-138](), [tests/conftest.py:284-298]()

### Alternative Organizations

MFA supports several alternative corpus organizations:

**Split Audio/Text Directories**: Audio and text files can be stored in separate directory trees with the `audio_directory` parameter.

**Flat Structure**: Files can be stored without speaker subdirectories, with speaker information extracted from filenames using `speaker_characters`.

**Mixed Formats**: Different file types can coexist in the same corpus, with MFA automatically detecting and processing each appropriately.

Sources: [tests/conftest.py:394-436](), [tests/test_corpus.py:173-188]()

## Supported File Formats

MFA supports multiple audio and text file formats through the corpus loading system.

### Audio Formats

| Format | Extension | Notes |
|--------|-----------|-------|
| WAV | `.wav` | All bit depths (16, 24, 32-bit float) |
| FLAC | `.flac` | Lossless compression |
| MP3 | `.mp3` | Lossy compression |
| Opus | `.opus` | Modern codec |

Audio file information is extracted using the `get_wav_info` function and stored in `SoundFile` database objects. Multi-channel audio is supported, with automatic channel separation for stereo files.

### Text Formats

| Format | Extension | Content |
|--------|-----------|---------|
| Lab files | `.lab` | Plain text transcriptions |
| Text files | `.txt` | Plain text transcriptions |
| TextGrid | `.TextGrid` | Praat annotation files with tier structure |

Text files are processed through the `TextFile` class and support various character encodings including Unicode for international languages.

```mermaid
graph LR
    AF["Audio Files"] --> WAV[".wav"]
    AF --> FLAC[".flac"] 
    AF --> MP3[".mp3"]
    AF --> OPUS[".opus"]
    
    TF["Text Files"] --> LAB[".lab"]
    TF --> TXT[".txt"]
    TF --> TG[".TextGrid"]
    
    WAV --> SF["SoundFile"]
    FLAC --> SF
    MP3 --> SF
    OPUS --> SF
    
    LAB --> TFL["TextFile"]
    TXT --> TFL
    TG --> TFL
    
    SF --> FO["File Object"]
    TFL --> FO
    FO --> UT["Utterance"]
```

Sources: [tests/test_corpus.py:17-24](), [montreal_forced_aligner/corpus/helper.py](), [montreal_forced_aligner/db.py:1027-1079]()

## Corpus Loading Process

The corpus loading process transforms raw files into a structured database representation through several stages managed by the `CorpusMixin` class.

### Loading Pipeline

```mermaid
graph TD
    START["Corpus Directory"] --> INSPECT["inspect_database()"]
    INSPECT --> PARSE["Parse File Structure"]
    PARSE --> EXTRACT["Extract FileData & UtteranceData"]
    EXTRACT --> VALIDATE["Validate Files"]
    VALIDATE --> IMPORT["_finalize_load()"]
    IMPORT --> JOBS["initialize_jobs()"]
    JOBS --> NORMALIZE["normalize_text()"]
    NORMALIZE --> COMPLETE["Corpus Ready"]
    
    PARSE --> AUDIO["Audio Files"]
    PARSE --> TEXT["Text Files"]
    AUDIO --> FILEDATA["FileData Objects"]
    TEXT --> FILEDATA
    FILEDATA --> UTTDATA["UtteranceData Objects"]
    
    IMPORT --> SPEAKERS["Speaker Table"]
    IMPORT --> FILES["File Table"]
    IMPORT --> UTTERANCES["Utterance Table"]
```

The loading process follows these key steps:

1. **Database Inspection**: `inspect_database()` checks for existing corpus data and creates initial metadata
2. **File Parsing**: The corpus directory is recursively scanned for audio and text files
3. **Data Extraction**: Files are converted to `FileData` and `UtteranceData` objects
4. **Database Import**: `_finalize_load()` bulk inserts all data into the database
5. **Job Initialization**: `initialize_jobs()` sets up multiprocessing jobs for parallel processing
6. **Text Normalization**: `normalize_text()` applies dictionary-based text cleaning

Sources: [montreal_forced_aligner/corpus/base.py:157-174](), [montreal_forced_aligner/corpus/base.py:562-617](), [montreal_forced_aligner/corpus/base.py:484-561]()

### Database Import Details

The `_finalize_load` method uses bulk database operations for efficient import:

```mermaid
graph LR
    ID["DatabaseImportData"] --> SO["speaker_objects"]
    ID --> FO["file_objects"] 
    ID --> TFO["text_file_objects"]
    ID --> SFO["sound_file_objects"]
    ID --> UO["utterance_objects"]
    ID --> SOO["speaker_ordering_objects"]
    
    SO --> BULK1["Bulk Insert Speakers"]
    FO --> BULK2["Bulk Insert Files"]
    TFO --> BULK3["Bulk Insert TextFiles"]
    SFO --> BULK4["Bulk Insert SoundFiles"]
    UO --> BULK5["Bulk Insert Utterances"]
    SOO --> BULK6["Bulk Insert SpeakerOrdering"]
    
    BULK1 --> DB[("Database")]
    BULK2 --> DB
    BULK3 --> DB
    BULK4 --> DB
    BULK5 --> DB
    BULK6 --> DB
```

Sources: [montreal_forced_aligner/corpus/base.py:562-617]()

## Validation and Error Handling

MFA performs extensive validation during corpus loading to catch common issues and provide helpful error messages.

### File Validation

The corpus loading system tracks several types of errors:

- `decode_error_files`: Text files that cannot be decoded with UTF-8
- `textgrid_read_errors`: TextGrid files with parsing errors
- `no_transcription_files`: Audio files without corresponding text files

### Utterance Filtering

The `filter_training_utterances` method removes problematic utterances based on:

- Empty or missing transcriptions
- Utterances shorter than `minimum_utterance_length`
- Utterances with no dictionary coverage

```mermaid
graph TD
    UTT["Raw Utterances"] --> CHECK1["Text Not Empty?"]
    CHECK1 -->|No| IGNORE1["Mark Ignored"]
    CHECK1 -->|Yes| CHECK2["Length >= minimum?"]
    CHECK2 -->|No| IGNORE2["Mark Ignored"]
    CHECK2 -->|Yes| CHECK3["Dictionary Coverage?"]
    CHECK3 -->|No| IGNORE3["Mark Ignored"]
    CHECK3 -->|Yes| KEEP["Keep Utterance"]
    
    IGNORE1 --> UPDATE["Bulk Update Database"]
    IGNORE2 --> UPDATE
    IGNORE3 --> UPDATE
    KEEP --> VALID["Valid Utterances"]
```

Sources: [montreal_forced_aligner/acoustic_modeling/trainer.py:324-353]()

### Quality Control

During training, additional quality control measures include:

- Duration deviation analysis to identify outlier utterances
- Alignment quality assessment
- Speech activity detection for filtering non-speech segments

Sources: [montreal_forced_aligner/acoustic_modeling/trainer.py:516-568]()

## Database Representation

The corpus data is stored in a relational database with the following key entities managed through SQLAlchemy ORM:

### Core Database Schema

```mermaid
erDiagram
    Corpus ||--o{ Job : contains
    Corpus ||--o{ File : contains
    Speaker ||--o{ Utterance : speaks
    Speaker }o--|| Dictionary : uses
    File ||--o{ Utterance : contains
    File ||--o| SoundFile : has
    File ||--o| TextFile : has
    Utterance ||--o{ WordInterval : contains
    Utterance ||--o{ PhoneInterval : contains
    Job ||--o{ Utterance : processes
    Job }o--o{ Dictionary : uses
    
    Corpus {
        int id
        string name
        path path
        boolean imported
        boolean text_normalized
        boolean features_generated
        int num_jobs
        int current_subset
    }
    
    Speaker {
        int id
        string name
        int dictionary_id
    }
    
    File {
        int id
        string name
        string relative_path
        int num_channels
        float duration
        int sample_rate
    }
    
    Utterance {
        int id
        float begin
        float end
        string text
        string normalized_text
        boolean ignored
        int speaker_id
        int file_id
        int job_id
    }
```

### Key Database Classes

The database representation uses several key SQLAlchemy model classes:

- `Corpus`: Top-level container with metadata about import status and processing flags
- `Speaker`: Individual speakers with dictionary associations
- `File`: Audio/text file pairs with technical metadata
- `Utterance`: Individual speech segments with timing and text information
- `Job`: Processing units for multiprocessing workflows

Sources: [montreal_forced_aligner/db.py:210-281](), [montreal_forced_aligner/db.py:863-950](), [montreal_forced_aligner/db.py:951-1026]()

### Database Operations

The `CorpusMixin` provides methods for database interaction:

- `get_utterances()`: Query utterances by various criteria
- `get_file()`: Retrieve file objects by ID or name
- `add_utterance()`: Add new utterances during processing
- `delete_utterance()`: Remove utterances from the corpus

```mermaid
graph LR
    CM["CorpusMixin"] --> GU["get_utterances()"]
    CM --> GF["get_file()"]
    CM --> AU["add_utterance()"]
    CM --> DU["delete_utterance()"]
    
    GU --> QB["Query Builder"]
    QB --> FILTER["Filter by speaker/file/time"]
    FILTER --> RESULTS["Utterance List"]
    
    AU --> UD["UtteranceData"]
    UD --> VALIDATE["Validate & Link"]
    VALIDATE --> INSERT["Database Insert"]
```

Sources: [montreal_forced_aligner/corpus/base.py:175-232](), [montreal_forced_aligner/corpus/base.py:343-400]()

## Advanced Features

### Multiprocessing and Jobs

MFA automatically partitions corpus data into jobs for parallel processing through the `initialize_jobs()` method:

```mermaid
graph TD
    INIT["initialize_jobs()"] --> CHECK["Check Existing Jobs"]
    CHECK --> COUNT["Count Speakers/Utterances"]
    COUNT --> STRATEGY{"Processing Strategy"}
    
    STRATEGY -->|Multi-speaker| SPEAKER_JOBS["Distribute by Speaker"]
    STRATEGY -->|Single-speaker| UTT_JOBS["Distribute by Utterance"]
    
    SPEAKER_JOBS --> ASSIGN1["Assign Speakers to Jobs"]
    UTT_JOBS --> ASSIGN2["Assign Utterances to Jobs"]
    
    ASSIGN1 --> UPDATE1["Update job_id in Utterance"]
    ASSIGN2 --> UPDATE2["Update job_id in Utterance"]
    
    UPDATE1 --> DICT_MAP["Create Dictionary2Job mappings"]
    UPDATE2 --> DICT_MAP
    DICT_MAP --> COMPLETE["Jobs Ready"]
```

The job assignment strategy depends on the `config.SINGLE_SPEAKER` flag and corpus size relative to `config.NUM_JOBS`.

Sources: [montreal_forced_aligner/corpus/base.py:484-561]()

### Subset Management

Large corpora can be processed in subsets for incremental training:

- `subset_directory()`: Creates feature subsets for training stages
- `current_subset`: Tracks the current subset size being processed
- Quality control removes problematic utterances from subsets

### Speaker and File Management

The corpus system provides flexible speaker and file management:

- `speakers()`: Query all speakers with their utterances and files
- `files()`: Query all files with their associated data
- `utterances()`: Query utterances with speaker and file information

All queries support optional session management and eager loading of related data through SQLAlchemy relationships.

Sources: [montreal_forced_aligner/corpus/base.py:401-482]()

---

# Page: Dictionary Management

# Dictionary Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/changelog/changelog_3.0.rst](docs/source/changelog/changelog_3.0.rst)
- [montreal_forced_aligner/corpus/multiprocessing.py](montreal_forced_aligner/corpus/multiprocessing.py)
- [montreal_forced_aligner/dictionary/mixins.py](montreal_forced_aligner/dictionary/mixins.py)
- [montreal_forced_aligner/dictionary/multispeaker.py](montreal_forced_aligner/dictionary/multispeaker.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_corpus.py](tests/test_corpus.py)
- [tests/test_dict.py](tests/test_dict.py)

</details>



Dictionary Management encompasses the loading, processing, and management of pronunciation dictionaries within MFA. This system handles multilingual corpora with speaker-specific dictionaries, phone set validation, phonological rule application, and integration with acoustic models for forced alignment and training workflows.

For information about corpus text processing and tokenization, see [Corpus Management](#3.2). For acoustic model training that uses these dictionaries, see [Acoustic Modeling](#4.2).

## System Architecture

The dictionary management system is built around a hierarchical mixin architecture that separates concerns between dictionary parsing, temporary file management, and multispeaker support.

```mermaid
graph TB
    subgraph "Core Mixins"
        DM["DictionaryMixin"]
        TDM["TemporaryDictionaryMixin"]
        MDM["MultispeakerDictionaryMixin"]
    end
    
    subgraph "Main Classes"
        MD["MultispeakerDictionary"]
        DM_CLASS["DictionaryModel"]
    end
    
    subgraph "Database Models"
        DICT_DB["Dictionary"]
        WORD_DB["Word"]
        PRON_DB["Pronunciation"]
        PHONE_DB["Phone"]
        GRAPHEME_DB["Grapheme"]
        SPEAKER_DB["Speaker"]
    end
    
    subgraph "Configuration Files"
        DICT_FILE["Dictionary Files (.txt/.dict)"]
        GROUPS_FILE["Phone Groups (.yaml)"]
        TOPO_FILE["Topology (.yaml)"]
        RULES_FILE["Rules (.yaml)"]
    end
    
    subgraph "Kaldi Integration"
        LEX_COMP["LexiconCompiler"]
        G2P_COMP["G2PCompiler"]
        PHONE_TABLE["phone_table"]
        WORD_TABLE["word_table"]
    end
    
    DM --> TDM
    TDM --> MDM
    MDM --> MD
    DM_CLASS --> MD
    
    MD --> DICT_DB
    MD --> WORD_DB
    MD --> PRON_DB
    MD --> PHONE_DB
    MD --> GRAPHEME_DB
    MD --> SPEAKER_DB
    
    MD --> DICT_FILE
    MD --> GROUPS_FILE
    MD --> TOPO_FILE
    MD --> RULES_FILE
    
    MD --> LEX_COMP
    MD --> G2P_COMP
    MD --> PHONE_TABLE
    MD --> WORD_TABLE
```

**Core Dictionary Management Architecture**

Sources: [montreal_forced_aligner/dictionary/multispeaker.py:62-125](), [montreal_forced_aligner/dictionary/mixins.py:36-194](), [montreal_forced_aligner/dictionary/mixins.py:560-566]()

## Dictionary Types and Formats

MFA supports multiple dictionary formats and phone set types, with automatic detection and validation capabilities.

| Phone Set Type | Description | Example Phones | Auto-Detection |
|---|---|---|---|
| `ARPA` | CMU pronunciation dictionary format | `AH`, `IY`, `T` | Yes |
| `IPA` | International Phonetic Alphabet | `ə`, `i`, `t` | Yes |
| `PINYIN` | Mandarin Chinese romanization | `zh1`, `a4`, `ian2` | Yes |
| `UNKNOWN` | Fallback when detection fails | Various | No |

Dictionary files support multiple formats with optional probability and silence modeling:

```
# Basic format
word phone1 phone2 phone3

# With pronunciation probability
word 0.8 phone1 phone2 phone3

# With silence probabilities and corrections
word phone1 phone2 0.5 1.0 0.8

# Tab-separated format
word	phone1 phone2 phone3
```

Sources: [montreal_forced_aligner/dictionary/multispeaker.py:363-366](), [montreal_forced_aligner/dictionary/multispeaker.py:563-596](), [tests/test_dict.py:35-47]()

## Multispeaker Dictionary Management

The `MultispeakerDictionaryMixin` enables different speakers to use different pronunciation dictionaries, supporting multilingual corpora and dialect variation.

```mermaid
graph TB
    subgraph "Dictionary Assignment"
        DEFAULT["default: english_us_mfa"]
        SPEAKER1["speaker_1: english_uk_mfa"]
        SPEAKER2["speaker_2: german_prosodylab"]
        NONNATIVE["nonnative speakers"]
    end
    
    subgraph "Dictionary Loading"
        DICT_MODEL["DictionaryModel.load_dictionary_paths()"]
        SPEAKER_MAP["speaker_mapping: Dict[str, int]"]
        DICT_LOOKUP["dictionary_lookup: Dict[str, int]"]
    end
    
    subgraph "Database Storage"
        DICT_TABLE["Dictionary Table"]
        SPEAKER_TABLE["Speaker Table"]
        WORD_TABLE["Word Table"]
        PRON_TABLE["Pronunciation Table"]
    end
    
    DEFAULT --> DICT_MODEL
    SPEAKER1 --> DICT_MODEL
    SPEAKER2 --> DICT_MODEL
    NONNATIVE --> DICT_MODEL
    
    DICT_MODEL --> SPEAKER_MAP
    DICT_MODEL --> DICT_LOOKUP
    
    SPEAKER_MAP --> DICT_TABLE
    DICT_LOOKUP --> SPEAKER_TABLE
    SPEAKER_MAP --> WORD_TABLE
    DICT_LOOKUP --> PRON_TABLE
```

**Multispeaker Dictionary Assignment and Loading**

Key methods for speaker-dictionary mapping:

- `get_dict_id_for_speaker(speaker_name)` - Returns dictionary ID for a speaker
- `speaker_mapping` - Property returning speaker-to-dictionary mapping
- `dictionary_base_names` - Unique base names for each dictionary
- `word_mapping(dictionary_id)` - Word-to-integer mapping for specific dictionary

Sources: [montreal_forced_aligner/dictionary/multispeaker.py:235-275](), [montreal_forced_aligner/dictionary/multispeaker.py:428-477](), [tests/conftest.py:986-1008]()

## Phone Set Management

Phone management includes validation, grouping, and topology configuration for acoustic modeling.

### Phone Groups Configuration

Phone groups define which phones should share acoustic model parameters:

```yaml
# Phone groups example
stops: [p, b, t, d, k, g]
fricatives: [f, v, s, z, ʃ, ʒ]
vowels: [i, e, a, o, u]
```

### Phone Topology Configuration

Topologies control the number of HMM states per phone:

```yaml
# Topology example
vowels:
  min_states: 2
  max_states: 5
stops:
  min_states: 1
  max_states: 3
```

The system validates topology consistency within phone groups and generates Kaldi-compatible topology files.

Sources: [montreal_forced_aligner/dictionary/multispeaker.py:162-207](), [montreal_forced_aligner/dictionary/multispeaker.py:208-234](), [montreal_forced_aligner/dictionary/mixins.py:669-760]()

## Database Schema

The dictionary system uses a normalized database schema to efficiently store and query pronunciation information.

```mermaid
erDiagram
    Dictionary ||--o{ Word : contains
    Dictionary ||--o{ Speaker : "assigned to"
    Word ||--o{ Pronunciation : "has variants"
    Pronunciation }o--|| Phone : "composed of"
    Dictionary ||--o{ Phone : defines
    Dictionary ||--o{ Grapheme : defines
    Corpus ||--o{ Dictionary : uses
    Dialect ||--|| Dictionary : characterizes
    
    Dictionary {
        int id PK
        string name
        string path
        boolean default
        int max_disambiguation_symbol
        string phone_set_type
        boolean position_dependent_phones
    }
    
    Word {
        int id PK
        string word
        int mapping_id
        enum word_type
        int dictionary_id FK
    }
    
    Pronunciation {
        int id PK
        string pronunciation
        float probability
        float silence_after_probability
        int word_id FK
    }
    
    Phone {
        int id PK
        string phone
        int mapping_id
        enum phone_type
        int dictionary_id FK
    }
    
    Speaker {
        int id PK
        string name
        int dictionary_id FK
    }
```

**Dictionary Database Schema**

Key database operations:

- `word_mapping(dictionary_id)` - Generates Kaldi word symbol tables
- `phone_mapping` - Creates phone-to-integer mappings
- `dictionary_setup()` - Initializes database from dictionary files
- `tokenizers` - Per-dictionary text tokenization

Sources: [montreal_forced_aligner/db.py](), [montreal_forced_aligner/dictionary/multispeaker.py:277-317](), [montreal_forced_aligner/dictionary/multispeaker.py:353-677]()

## Processing Workflow

The dictionary processing pipeline transforms text dictionary files into database representations and Kaldi-compatible formats.

```mermaid
graph TD
    subgraph "Input Files"
        DICT_FILES["Dictionary Files"]
        CONFIG_FILES["Configuration Files"]
        PHONE_GROUPS["phone_groups.yaml"]
        TOPOLOGY["topology.yaml"]
        RULES["rules.yaml"]
    end
    
    subgraph "Parsing and Validation"
        PARSE["parse_dictionary_file()"]
        PHONE_VALIDATE["Phone Set Validation"]
        PHONE_TYPE_DETECT["PhoneSetType Detection"]
    end
    
    subgraph "Database Population"
        CREATE_WORDS["Create Word Objects"]
        CREATE_PRONS["Create Pronunciation Objects"]
        CREATE_PHONES["Create Phone Objects"]
        CREATE_GRAPHEMES["Create Grapheme Objects"]
    end
    
    subgraph "Kaldi Integration"
        LEXICON_COMPILE["LexiconCompiler"]
        PHONE_TABLE_GEN["Generate phone.txt"]
        WORD_TABLE_GEN["Generate words.txt"]
        TOPO_GEN["Generate topo file"]
    end
    
    subgraph "Text Processing"
        TOKENIZERS["SimpleTokenizer instances"]
        NORMALIZE_TEXT["NormalizeTextFunction"]
        OOV_DETECTION["OOV Detection"]
    end
    
    DICT_FILES --> PARSE
    CONFIG_FILES --> PHONE_GROUPS
    PHONE_GROUPS --> PHONE_VALIDATE
    TOPOLOGY --> PHONE_VALIDATE
    RULES --> PHONE_VALIDATE
    
    PARSE --> PHONE_TYPE_DETECT
    PHONE_TYPE_DETECT --> PHONE_VALIDATE
    PHONE_VALIDATE --> CREATE_WORDS
    CREATE_WORDS --> CREATE_PRONS
    CREATE_PRONS --> CREATE_PHONES
    CREATE_PHONES --> CREATE_GRAPHEMES
    
    CREATE_GRAPHEMES --> LEXICON_COMPILE
    LEXICON_COMPILE --> PHONE_TABLE_GEN
    PHONE_TABLE_GEN --> WORD_TABLE_GEN
    WORD_TABLE_GEN --> TOPO_GEN
    
    CREATE_GRAPHEMES --> TOKENIZERS
    TOKENIZERS --> NORMALIZE_TEXT
    NORMALIZE_TEXT --> OOV_DETECTION
```

**Dictionary Processing Workflow**

Key processing functions:

- `dictionary_setup()` - Main orchestration method
- `load_phone_groups()` - Loads phone grouping configuration
- `load_phone_topologies()` - Loads topology configuration  
- `write_lexicon_information()` - Generates Kaldi files
- `load_alignment_lexicon_compilers()` - Creates lexicon FSTs

Sources: [montreal_forced_aligner/dictionary/multispeaker.py:353-677](), [montreal_forced_aligner/corpus/multiprocessing.py:255-388](), [montreal_forced_aligner/dictionary/mixins.py:804-905]()

## Integration with Text Processing

Dictionary management is tightly integrated with text normalization and tokenization through the `SimpleTokenizer` class and `NormalizeTextFunction`.

### Tokenization Pipeline

1. **Text Input**: Raw transcription text from corpus files
2. **Tokenization**: Speaker-specific tokenizers handle punctuation, clitics, compounds
3. **Normalization**: Case normalization, bracket handling, special word processing
4. **OOV Detection**: Identification of out-of-vocabulary words
5. **G2P Integration**: Optional pronunciation generation for OOVs

### Special Word Handling

The system handles several special word categories:

- `silence_word` (`<eps>`) - Silence segments
- `oov_word` (`<unk>`) - Out-of-vocabulary words  
- `bracketed_word` (`[bracketed]`) - Bracketed annotations
- `cutoff_word` (`<cutoff>`) - Partial/cut-off words
- `laughter_word` (`[laughter]`) - Non-speech events

Sources: [montreal_forced_aligner/dictionary/multispeaker.py:126-161](), [montreal_forced_aligner/dictionary/mixins.py:195-217](), [montreal_forced_aligner/corpus/multiprocessing.py:302-327]()

## Configuration and Customization

Dictionary behavior can be customized through various configuration parameters:

| Parameter | Default | Description |
|---|---|---|
| `position_dependent_phones` | `False` | Use context-dependent phone models |
| `ignore_case` | `True` | Convert all text to lowercase |
| `silence_probability` | `0.5` | Probability of optional silence |
| `punctuation` | Default set | Characters treated as punctuation |
| `clitic_markers` | `["'"]` | Characters marking clitics |
| `compound_markers` | `["-"]` | Characters marking compounds |

These parameters affect text processing, phone modeling, and lexicon compilation throughout the MFA pipeline.

Sources: [montreal_forced_aligner/dictionary/mixins.py:90-122](), [montreal_forced_aligner/dictionary/mixins.py:313-337](), [tests/test_dict.py:171-182]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [montreal_forced_aligner/abc.py](montreal_forced_aligner/abc.py)
- [montreal_forced_aligner/alignment/base.py](montreal_forced_aligner/alignment/base.py)
- [montreal_forced_aligner/command_line/train_acoustic_model.py](montreal_forced_aligner/command_line/train_acoustic_model.py)
- [montreal_forced_aligner/config.py](montreal_forced_aligner/config.py)
- [montreal_forced_aligner/corpus/acoustic_corpus.py](montreal_forced_aligner/corpus/acoustic_corpus.py)
- [montreal_forced_aligner/models.py](montreal_forced_aligner/models.py)
- [tests/test_alignment_pretrained.py](tests/test_alignment_pretrained.py)
- [tests/test_commandline_adapt.py](tests/test_commandline_adapt.py)
- [tests/test_commandline_create_segments.py](tests/test_commandline_create_segments.py)
- [tests/test_commandline_g2p.py](tests/test_commandline_g2p.py)
- [tests/test_commandline_lm.py](tests/test_commandline_lm.py)
- [tests/test_commandline_model.py](tests/test_commandline_model.py)
- [tests/test_commandline_train.py](tests/test_commandline_train.py)
- [tests/test_commandline_transcribe.py](tests/test_commandline_transcribe.py)
- [tests/test_commandline_validate.py](tests/test_commandline_validate.py)
- [tests/test_g2p.py](tests/test_g2p.py)

</details>



Model Management in MFA handles the downloading, inspection, training, and lifecycle management of various machine learning models used throughout the alignment and transcription workflows. This includes acoustic models, G2P models, language models, dictionary models, and other specialized models like ivector extractors.

For information about using models within alignment workflows, see [Alignment and Transcription](#3.5). For details about training new models, see [Acoustic Modeling](#4.2) and [Grapheme-to-Phoneme Processing](#4.3).

## Model Types and Architecture

MFA supports several distinct model types, each serving specific purposes in the speech processing pipeline. All models inherit from a common `Archive` base class that provides unified handling of model files and metadata.

### Core Model Classes

```mermaid
graph TB
    Archive["Archive<br/>Base model class"]
    AcousticModel["AcousticModel<br/>GMM-HMM acoustic models"]
    G2PModel["G2PModel<br/>Grapheme-to-phoneme models"]
    IvectorExtractorModel["IvectorExtractorModel<br/>Speaker recognition models"]
    LanguageModel["LanguageModel<br/>N-gram language models"]
    DictionaryModel["DictionaryModel<br/>Pronunciation dictionaries"]
    TokenizerModel["TokenizerModel<br/>Text tokenization models"]
    
    Archive --> AcousticModel
    Archive --> G2PModel
    Archive --> IvectorExtractorModel
    Archive --> LanguageModel
    Archive --> DictionaryModel
    Archive --> TokenizerModel
    
    AcousticModel --> "final.mdl<br/>tree<br/>phones.txt"
    G2PModel --> "model.fst<br/>phones.sym<br/>graphemes.sym"
    IvectorExtractorModel --> "final.ie<br/>final.ubm<br/>plda"
```

**Sources:** [montreal_forced_aligner/models.py:59-70](), [montreal_forced_aligner/models.py:360-382](), [montreal_forced_aligner/models.py:930-944]()

| Model Type | File Extensions | Primary Use Case | Key Files |
|------------|----------------|------------------|-----------|
| `AcousticModel` | `.zip`, `.am` | Speech-to-phoneme alignment | `final.mdl`, `tree`, `phones.txt` |
| `G2PModel` | `.zip`, `.g2p` | Text-to-phoneme conversion | `model.fst`, `phones.sym` |
| `IvectorExtractorModel` | `.zip`, `.ivector` | Speaker identification | `final.ie`, `final.ubm`, `plda` |
| `LanguageModel` | `.zip` | Statistical language modeling | `*.arpa`, `*.fst` |
| `DictionaryModel` | `.zip`, `.dict` | Pronunciation lookup | `*.dict`, `lexicon.txt` |
| `TokenizerModel` | `.zip` | Text preprocessing | `tokenizer.fst` |

### Model Detection and Loading

The system automatically detects model types based on their contents using the `guess_model_type()` function and the `Archive.get_subclass_object()` method:

```mermaid
graph LR
    ModelFile["Model Archive File"]
    GuessType["guess_model_type()"]
    Archive["Archive.__init__()"]
    GetSubclass["get_subclass_object()"]
    ModelInstance["Specific Model Instance"]
    
    ModelFile --> GuessType
    ModelFile --> Archive
    Archive --> GetSubclass
    GetSubclass --> ModelInstance
    
    GetSubclass --> CheckTree["Check for 'tree' file<br/>→ AcousticModel"]
    GetSubclass --> CheckPhones["Check for 'phones.sym'<br/>→ G2PModel"]
    GetSubclass --> CheckArpa["Check for '*.arpa'<br/>→ LanguageModel"]
    GetSubclass --> CheckIE["Check for 'final.ie'<br/>→ IvectorExtractorModel"]
```

**Sources:** [montreal_forced_aligner/models.py:73-94](), [montreal_forced_aligner/models.py:179-207]()

## Model Lifecycle Management

### Remote Model Repository

MFA maintains connections to remote model repositories for downloading pretrained models. The `ModelManager` class handles all remote operations:

```mermaid
graph TB
    User["User Command"]
    ModelManager["ModelManager"]
    RemoteAPI["Remote Model API"]
    LocalCache["Local Model Cache"]
    ModelInstance["Model Instance"]
    
    User --> |"mfa model download"| ModelManager
    User --> |"mfa model list"| ModelManager
    User --> |"mfa model inspect"| ModelManager
    
    ModelManager --> |"refresh_remote()"| RemoteAPI
    ModelManager --> |"download_model()"| RemoteAPI
    RemoteAPI --> |"save to cache"| LocalCache
    LocalCache --> |"load from cache"| ModelInstance
    
    ModelManager --> |"get_available_models()"| LocalCache
    ModelManager --> |"get_pretrained_path()"| LocalCache
```

**Sources:** [montreal_forced_aligner/models.py:1388-1500](), [tests/test_commandline_model.py:14-31]()

### Download and Caching

Models are downloaded to a local cache directory and can be referenced by name in subsequent operations:

```bash
# Download a pretrained acoustic model
mfa model download acoustic english_us_arpa

# Download with specific version
mfa model download acoustic german_mfa --version 2.0.0

# List available models
mfa model list acoustic
```

The caching system uses the following directory structure:
- `MFA_ROOT_DIR/pretrained_models/acoustic/`
- `MFA_ROOT_DIR/pretrained_models/g2p/`
- `MFA_ROOT_DIR/pretrained_models/dictionary/`

**Sources:** [tests/test_commandline_model.py:44-75](), [montreal_forced_aligner/models.py:1388-1500]()

### Model Inspection and Metadata

Each model contains rich metadata accessible through the `meta` property:

```mermaid
graph LR
    ModelFile["Model Archive"]
    MetaFile["meta.json/meta.yaml"]
    MetaDict["Model Metadata"]
    
    ModelFile --> MetaFile
    MetaFile --> MetaDict
    
    MetaDict --> Version["version: '3.0.0'"]
    MetaDict --> Architecture["architecture: 'gmm-hmm'"]
    MetaDict --> Features["features: mfcc_config"]
    MetaDict --> Phones["phones: [a, b, c, ...]"]
    MetaDict --> Language["language: 'english'"]
```

**Sources:** [montreal_forced_aligner/models.py:261-278](), [montreal_forced_aligner/models.py:587-688]()

Key metadata fields for `AcousticModel`:
- `version`: MFA version used for training
- `architecture`: Model architecture (e.g., "gmm-hmm")
- `features`: MFCC and feature processing configuration
- `phones`: Set of phonemes the model recognizes
- `language`: Target language
- `phone_set_type`: Phoneme inventory type (IPA, ARPA, etc.)

## Model Training and Export

### Training Workflow

Models can be trained from scratch or adapted from existing models:

```mermaid
graph TB
    Corpus["Training Corpus"]
    Dictionary["Pronunciation Dictionary"]
    Config["Training Configuration"]
    
    Trainer["TrainableAligner<br/>G2PTrainer<br/>LanguageModelTrainer"]
    
    TempModel["Temporary Model Files"]
    Metadata["Model Metadata"]
    Archive["Model Archive"]
    
    Corpus --> Trainer
    Dictionary --> Trainer
    Config --> Trainer
    
    Trainer --> |"train()"| TempModel
    Trainer --> |"export_model()"| Archive
    Trainer --> |"add_meta_file()"| Metadata
    
    TempModel --> Archive
    Metadata --> Archive
```

**Sources:** [montreal_forced_aligner/models.py:280-290](), [montreal_forced_aligner/models.py:408-418]()

### Model Export and Saving

Trained models are packaged into zip archives with standardized internal structure:

```python
# Example model export
trainer.export_model("/path/to/my_acoustic_model.zip")

# Save to MFA model cache
mfa model save acoustic /path/to/model.zip --name my_model
```

The export process:
1. Copies required model files to archive directory
2. Generates metadata from trainer configuration
3. Creates standardized archive with proper extensions

**Sources:** [montreal_forced_aligner/models.py:757-769](), [tests/test_commandline_model.py:273-304]()

## Model Validation and Compatibility

### Phone Set Validation

Models validate compatibility with dictionaries and other components through phone set checking:

```mermaid
graph LR
    AcousticModel["AcousticModel"]
    Dictionary["DictionaryMixin"]
    PhoneSet1["model.meta['phones']"]
    PhoneSet2["dictionary.non_silence_phones"]
    
    AcousticModel --> |"validate()"| Dictionary
    AcousticModel --> PhoneSet1
    Dictionary --> PhoneSet2
    
    PhoneSet1 --> |"check compatibility"| PhoneSet2
    PhoneSet2 --> |"missing phones?"| Error["PronunciationAcousticMismatchError"]
```

**Sources:** [montreal_forced_aligner/models.py:790-811]()

### Feature Configuration Validation

Acoustic models validate feature extraction compatibility:

```python
# Model provides feature extraction parameters
mfcc_options = acoustic_model.mfcc_options
pitch_options = acoustic_model.pitch_options

# Automatic compatibility with corpus processing
uses_speaker_adaptation = acoustic_model.uses_speaker_adaptation
uses_cmvn = acoustic_model.uses_cmvn
```

**Sources:** [montreal_forced_aligner/models.py:532-576](), [montreal_forced_aligner/models.py:421-446]()

## Integration with MFA Workflows

### Model Loading in Aligners

The alignment workflow automatically loads and configures models:

```mermaid
graph LR
    CorpusAligner["CorpusAligner"]
    AcousticModel["AcousticModel"]
    G2PModel["G2PModel"]
    
    AlignmentConfig["Alignment Configuration"]
    FeatureConfig["Feature Configuration"]
    LexiconCompiler["LexiconCompiler"]
    
    CorpusAligner --> |"loads"| AcousticModel
    CorpusAligner --> |"optional"| G2PModel
    
    AcousticModel --> |"provides"| AlignmentConfig
    AcousticModel --> |"provides"| FeatureConfig
    AcousticModel --> |"creates"| LexiconCompiler
    
    AlignmentConfig --> |"beam, acoustic_scale"| CorpusAligner
    FeatureConfig --> |"mfcc_options, pitch_options"| CorpusAligner
```

**Sources:** [montreal_forced_aligner/alignment/base.py:355-358](), [montreal_forced_aligner/models.py:494-511]()

### Model Parameters Integration

Models provide configuration parameters directly to processing components:

| Parameter Category | Source | Destination | Purpose |
|-------------------|--------|-------------|---------|
| MFCC Options | `AcousticModel.mfcc_options` | Feature extraction | Audio feature computation |
| Alignment Options | `AcousticModel.parameters` | Kaldi alignment | Beam search parameters |
| Phone Mapping | `AcousticModel.meta['phones']` | Dictionary compilation | Phone symbol tables |
| Speaker Adaptation | `AcousticModel.uses_speaker_adaptation` | Training pipeline | fMLLR configuration |

**Sources:** [montreal_forced_aligner/models.py:421-446](), [montreal_forced_aligner/models.py:532-549]()

---

# Page: Alignment and Transcription

# Alignment and Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/installation.rst](docs/source/installation.rst)
- [montreal_forced_aligner/abc.py](montreal_forced_aligner/abc.py)
- [montreal_forced_aligner/alignment/base.py](montreal_forced_aligner/alignment/base.py)
- [montreal_forced_aligner/alignment/mixins.py](montreal_forced_aligner/alignment/mixins.py)
- [montreal_forced_aligner/command_line/adapt.py](montreal_forced_aligner/command_line/adapt.py)
- [montreal_forced_aligner/command_line/align.py](montreal_forced_aligner/command_line/align.py)
- [montreal_forced_aligner/command_line/create_segments.py](montreal_forced_aligner/command_line/create_segments.py)
- [montreal_forced_aligner/command_line/diarize_speakers.py](montreal_forced_aligner/command_line/diarize_speakers.py)
- [montreal_forced_aligner/command_line/train_acoustic_model.py](montreal_forced_aligner/command_line/train_acoustic_model.py)
- [montreal_forced_aligner/command_line/train_dictionary.py](montreal_forced_aligner/command_line/train_dictionary.py)
- [montreal_forced_aligner/command_line/train_ivector_extractor.py](montreal_forced_aligner/command_line/train_ivector_extractor.py)
- [montreal_forced_aligner/command_line/transcribe.py](montreal_forced_aligner/command_line/transcribe.py)
- [montreal_forced_aligner/command_line/validate.py](montreal_forced_aligner/command_line/validate.py)
- [montreal_forced_aligner/corpus/acoustic_corpus.py](montreal_forced_aligner/corpus/acoustic_corpus.py)
- [montreal_forced_aligner/helper.py](montreal_forced_aligner/helper.py)
- [montreal_forced_aligner/models.py](montreal_forced_aligner/models.py)
- [tests/test_alignment_pretrained.py](tests/test_alignment_pretrained.py)

</details>



This page covers MFA's core alignment and transcription workflows, including forced alignment of existing transcripts, automatic speech recognition (ASR) transcription of audio files, and output generation. For corpus preparation and validation, see [Corpus Management](#3.2). For dictionary management, see [Dictionary Management](#3.3). For acoustic model usage, see [Model Management](#3.4).

## Core Components

MFA provides two primary workflows for processing audio and text data: **forced alignment** and **automatic transcription**. These workflows are implemented through specialized classes that handle different aspects of the processing pipeline.

### Alignment Classes

The alignment system centers around the `CorpusAligner` class and its specializations:

| Class | Purpose | Location |
|-------|---------|----------|
| `CorpusAligner` | Base alignment functionality | `montreal_forced_aligner/alignment/base.py` |
| `PretrainedAligner` | Alignment with pretrained models | `montreal_forced_aligner/alignment/pretrained.py` |
| `AlignMixin` | Core alignment configuration and methods | `montreal_forced_aligner/alignment/mixins.py` |

### Transcription Classes

Multiple transcription approaches are supported through specialized transcriber classes:

| Class | Purpose | Technology |
|-------|---------|------------|
| `Transcriber` | Traditional Kaldi-based ASR | Kaldi + Language Models |
| `SpeechbrainTranscriber` | SpeechBrain ASR models | SpeechBrain framework |
| `WhisperTranscriber` | OpenAI Whisper models | faster-whisper |

Sources: [montreal_forced_aligner/command_line/align.py:1-165](), [montreal_forced_aligner/command_line/transcribe.py:1-340](), [montreal_forced_aligner/alignment/base.py:95-107]()

## Alignment System Architecture

```mermaid
graph TB
    subgraph "CLI Entry Points"
        AlignCLI["align_corpus_cli"]
        TrainCLI["train_acoustic_model_cli"] 
        AdaptCLI["adapt_model_cli"]
    end
    
    subgraph "Core Alignment Classes"
        PretrainedAligner["PretrainedAligner"]
        CorpusAligner["CorpusAligner"]
        AlignMixin["AlignMixin"]
        TrainableAligner["TrainableAligner"]
        AdaptingAligner["AdaptingAligner"]
    end
    
    subgraph "Processing Pipeline"
        CompileGraphs["CompileTrainGraphsFunction"]
        AlignFunc["AlignFunction"]
        ExtractAlign["AlignmentExtractionFunction"]
        ExportTG["ExportTextGridProcessWorker"]
    end
    
    subgraph "Data Components"
        AcousticModel["AcousticModel"]
        Dictionary["MultispeakerDictionary"]
        Database["SQLAlchemy Database"]
        Features["Feature Processing"]
    end
    
    subgraph "Output Formats"
        TextGrid["TextGrid Files"]
        CSV["CSV Files"]
        JSON["JSON Files"]
    end

    AlignCLI --> PretrainedAligner
    TrainCLI --> TrainableAligner
    AdaptCLI --> AdaptingAligner
    
    PretrainedAligner --> CorpusAligner
    TrainableAligner --> CorpusAligner
    AdaptingAligner --> CorpusAligner
    
    CorpusAligner --> AlignMixin
    
    AlignMixin --> CompileGraphs
    AlignMixin --> AlignFunc
    AlignMixin --> ExtractAlign
    
    CorpusAligner --> ExportTG
    
    CorpusAligner --> AcousticModel
    CorpusAligner --> Dictionary
    CorpusAligner --> Database
    CorpusAligner --> Features
    
    ExportTG --> TextGrid
    ExportTG --> CSV
    ExportTG --> JSON
```

Sources: [montreal_forced_aligner/alignment/base.py:95-165](), [montreal_forced_aligner/alignment/mixins.py:34-94](), [montreal_forced_aligner/command_line/align.py:22-165]()

## Alignment Workflow Process

The forced alignment process follows a structured pipeline that transforms audio and text inputs into time-aligned annotations.

### Alignment Pipeline Steps

```mermaid
graph TD
    subgraph "Initialization"
        LoadCorpus["Load Corpus<br/>AcousticCorpusPronunciationMixin"]
        LoadDict["Load Dictionary<br/>MultispeakerDictionaryMixin"]
        LoadModel["Load Acoustic Model<br/>AcousticModel"]
        InitDB["Initialize Database<br/>DatabaseMixin"]
    end
    
    subgraph "Feature Processing"
        ExtractMFCC["Extract MFCC Features<br/>MfccFunction"]
        CalcCMVN["Calculate CMVN<br/>CmvnComputer"] 
        GenFeats["Generate Final Features<br/>FinalFeatureFunction"]
    end
    
    subgraph "Graph Compilation"
        CompileGraphs["Compile Training Graphs<br/>CompileTrainGraphsFunction"]
        CreateHCLG["Create HCLG FSTs<br/>LexiconCompiler"]
    end
    
    subgraph "First Pass Alignment"
        FirstAlign["Align Utterances<br/>AlignFunction"]
        CollectAlign1["Collect Alignments<br/>AlignmentExtractionFunction"]
    end
    
    subgraph "Speaker Adaptation (Optional)"
        CalcFMLLR["Calculate fMLLR<br/>CalcFmllrFunction"]
        SecondAlign["Second Pass Alignment<br/>AlignFunction"]
        CollectAlign2["Collect Final Alignments<br/>AlignmentExtractionFunction"]
    end
    
    subgraph "Post-Processing"
        AnalyzeAlign["Analyze Alignments<br/>AnalyzeAlignmentsFunction"]
        FineTune["Fine-tune Alignments<br/>FineTuneFunction"]
        PhoneConf["Phone Confidence<br/>PhoneConfidenceFunction"]
    end
    
    subgraph "Output Generation"
        ExportTG["Export TextGrids<br/>ExportTextGridProcessWorker"]
        ExportCSV["Export CSV<br/>FileExporterMixin"]
        ExportJSON["Export JSON<br/>FileExporterMixin"]
    end

    LoadCorpus --> LoadDict
    LoadDict --> LoadModel
    LoadModel --> InitDB
    InitDB --> ExtractMFCC
    
    ExtractMFCC --> CalcCMVN
    CalcCMVN --> GenFeats
    GenFeats --> CompileGraphs
    
    CompileGraphs --> CreateHCLG
    CreateHCLG --> FirstAlign
    FirstAlign --> CollectAlign1
    
    CollectAlign1 --> CalcFMLLR
    CalcFMLLR --> SecondAlign
    SecondAlign --> CollectAlign2
    
    CollectAlign2 --> AnalyzeAlign
    AnalyzeAlign --> FineTune
    FineTune --> PhoneConf
    
    PhoneConf --> ExportTG
    PhoneConf --> ExportCSV 
    PhoneConf --> ExportJSON
```

Sources: [montreal_forced_aligner/alignment/base.py:344-409](), [montreal_forced_aligner/alignment/mixins.py:200-300](), [montreal_forced_aligner/corpus/acoustic_corpus.py:448-500]()

### Key Configuration Parameters

The alignment process is controlled through several key parameters defined in the `AlignMixin` class:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `acoustic_scale` | 0.1 | Weight for acoustic model scores |
| `transition_scale` | 1.0 | Weight for transition model scores |
| `self_loop_scale` | 0.1 | Weight for self-loop transitions |
| `beam` | 10 | Search beam width for decoding |
| `retry_beam` | 40 | Fallback beam width if initial fails |
| `boost_silence` | 1.0 | Factor to boost silence probabilities |
| `fine_tune` | False | Enable fine-tuning of alignments |
| `phone_confidence` | False | Calculate phone-level confidence scores |

Sources: [montreal_forced_aligner/alignment/mixins.py:68-95]()

## Transcription Workflows

MFA supports multiple automatic speech recognition approaches, from traditional Kaldi-based systems to modern neural approaches.

### Transcription System Architecture

```mermaid
graph TB
    subgraph "CLI Entry Points"
        TranscribeCLI["transcribe_corpus_cli"]
        SpeechBrainCLI["transcribe_speechbrain_cli"]
        WhisperCLI["transcribe_whisper_cli"]
    end
    
    subgraph "Transcriber Classes"
        Transcriber["Transcriber<br/>(Kaldi-based)"]
        SBTranscriber["SpeechbrainTranscriber<br/>(Neural ASR)"]
        WhisperTranscriber["WhisperTranscriber<br/>(Whisper ASR)"]
    end
    
    subgraph "Required Models"
        AcousticModel["AcousticModel"]
        LanguageModel["LanguageModel"]
        Dictionary["DictionaryModel"]
        SBModel["SpeechBrain Models"]
        WhisperModel["Whisper Models"]
    end
    
    subgraph "Processing Components"
        DecodeFunction["DecodeFunction"]
        LatticeFunction["LatticeProcessFunction"]
        SBInference["SpeechBrain Inference"]
        WhisperInference["faster-whisper"]
    end
    
    subgraph "Output Types"
        Transcripts["Transcription Text"]
        Alignments["Word/Phone Alignments"]
        Confidence["Confidence Scores"]
    end

    TranscribeCLI --> Transcriber
    SpeechBrainCLI --> SBTranscriber
    WhisperCLI --> WhisperTranscriber
    
    Transcriber --> AcousticModel
    Transcriber --> LanguageModel
    Transcriber --> Dictionary
    Transcriber --> DecodeFunction
    Transcriber --> LatticeFunction
    
    SBTranscriber --> SBModel
    SBTranscriber --> SBInference
    
    WhisperTranscriber --> WhisperModel
    WhisperTranscriber --> WhisperInference
    
    DecodeFunction --> Transcripts
    LatticeFunction --> Alignments
    SBInference --> Transcripts
    WhisperInference --> Transcripts
    
    Alignments --> Confidence
```

Sources: [montreal_forced_aligner/command_line/transcribe.py:29-144](), [montreal_forced_aligner/transcription/transcriber.py:1-50]()

### Kaldi-based Transcription

The traditional `Transcriber` class uses Kaldi's lattice-based decoding with language models:

1. **Setup Phase**: Load acoustic model, language model, and pronunciation dictionary
2. **Feature Extraction**: Generate MFCC features and apply CMVN normalization  
3. **Decoding**: Create word lattices using `DecodeFunction`
4. **Lattice Processing**: Extract best paths and generate confidence scores
5. **Output Generation**: Export transcriptions and optional alignments

Key parameters for Kaldi transcription:

| Parameter | Purpose |
|-----------|---------|
| `language_model_weight` | Weight for language model scores |
| `word_insertion_penalty` | Penalty for inserting words |
| `lattice_beam` | Beam width for lattice generation |

Sources: [montreal_forced_aligner/command_line/transcribe.py:108-144]()

### Neural ASR Transcription

Modern neural approaches bypass traditional pipeline components:

**SpeechBrain Transcription**:
- Uses pretrained SpeechBrain ASR models
- Supports multiple languages and architectures
- Optional CUDA acceleration
- Batch processing for efficiency

**Whisper Transcription**:
- Leverages OpenAI's Whisper models via faster-whisper
- Supports automatic language detection
- Voice activity detection (VAD) for segmentation
- Incremental processing capabilities

Sources: [montreal_forced_aligner/command_line/transcribe.py:146-346]()

## Output Generation and Analysis

MFA generates various output formats and provides tools for analyzing alignment quality.

### TextGrid Export Process

```mermaid
graph LR
    subgraph "Database Storage"
        PhoneIntervals["PhoneInterval Table"]
        WordIntervals["WordInterval Table"] 
        Utterances["Utterance Table"]
    end
    
    subgraph "Export Processing"
        ExportArgs["ExportTextGridArguments"]
        ExportWorker["ExportTextGridProcessWorker"]
        TextGridFunc["construct_textgrid_output"]
    end
    
    subgraph "Output Formats"
        LongTG["Long TextGrid<br/>(detailed tiers)"]
        ShortTG["Short TextGrid<br/>(compact format)"]
        JSON["JSON format"]
        CSV["CSV format"]
    end
    
    subgraph "Configuration"
        FrameShift["export_frame_shift"]
        CleanupFlag["CLEANUP_TEXTGRIDS"]
        CliticMarker["clitic_marker"]
        OriginalText["include_original_text"]
    end

    PhoneIntervals --> ExportArgs
    WordIntervals --> ExportArgs
    Utterances --> ExportArgs
    
    FrameShift --> ExportArgs
    CleanupFlag --> ExportArgs
    CliticMarker --> ExportArgs
    OriginalText --> ExportArgs
    
    ExportArgs --> ExportWorker
    ExportWorker --> TextGridFunc
    
    TextGridFunc --> LongTG
    TextGridFunc --> ShortTG
    TextGridFunc --> JSON
    TextGridFunc --> CSV
```

Sources: [montreal_forced_aligner/alignment/base.py:281-310](), [montreal_forced_aligner/textgrid.py:1-100]()

### Alignment Analysis

MFA provides comprehensive alignment quality analysis through the `analyze_alignments()` method:

**Phone-level Statistics**:
- Mean and standard deviation of phone durations
- Phone duration deviation analysis
- Phone confidence scores (optional)

**Utterance-level Metrics**:
- Speech log-likelihood scores  
- Overall alignment log-likelihood
- Duration deviation from expected values

**Output Files**:
- `alignment_analysis.csv`: Detailed per-utterance statistics
- Phone-level duration statistics in database
- Confidence scores for individual phones

Sources: [montreal_forced_aligner/alignment/base.py:168-236]()

### Fine-tuning and Optimization

The alignment system supports several optimization approaches:

**Fine-tuning Process**:
- Iterative refinement of alignment boundaries
- Uses `FineTuneFunction` for boundary adjustment
- Particularly useful for high-quality recordings

**Phone Model Transcription**:
- Uses phone-level language models
- Enabled via `use_phone_model` parameter
- Provides phone-sequence transcriptions

**Pronunciation Probability Estimation**:
- Computes pronunciation probabilities from alignments
- Updates dictionary with usage statistics
- Supports dictionary training workflows

Sources: [montreal_forced_aligner/alignment/base.py:411-700]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/changelog/changelog_2.2.rst](docs/source/changelog/changelog_2.2.rst)
- [montreal_forced_aligner/command_line/mfa.py](montreal_forced_aligner/command_line/mfa.py)
- [montreal_forced_aligner/config.py](montreal_forced_aligner/config.py)
- [montreal_forced_aligner/data.py](montreal_forced_aligner/data.py)
- [montreal_forced_aligner/exceptions.py](montreal_forced_aligner/exceptions.py)
- [montreal_forced_aligner/utils.py](montreal_forced_aligner/utils.py)
- [tests/test_commandline_adapt.py](tests/test_commandline_adapt.py)
- [tests/test_commandline_align.py](tests/test_commandline_align.py)
- [tests/test_commandline_create_segments.py](tests/test_commandline_create_segments.py)
- [tests/test_commandline_g2p.py](tests/test_commandline_g2p.py)
- [tests/test_commandline_lm.py](tests/test_commandline_lm.py)
- [tests/test_commandline_model.py](tests/test_commandline_model.py)
- [tests/test_commandline_train.py](tests/test_commandline_train.py)
- [tests/test_commandline_transcribe.py](tests/test_commandline_transcribe.py)
- [tests/test_commandline_validate.py](tests/test_commandline_validate.py)

</details>



## Purpose and Scope

This page covers MFA's configuration system, including profiles, environment variables, and command-line options for customizing MFA's behavior across different workflows. The configuration system allows users to set default behaviors, manage multiple named profiles, and override settings on a per-command basis.

For information about specific workflow configurations like acoustic model training parameters, see [Core Processing Systems](#4). For corpus and dictionary setup, see [Corpus Management](#3.2) and [Dictionary Management](#3.3).

## Configuration Architecture

The MFA configuration system is built around a hierarchical structure with global defaults, named profiles, and command-line overrides.

### Configuration Class Hierarchy

```mermaid
graph TB
    subgraph "Configuration Management"
        MfaConfiguration["MfaConfiguration"]
        MfaProfile["MfaProfile"]
        GlobalConfig["GLOBAL_CONFIG"]
    end
    
    subgraph "Configuration Sources"
        EnvVars["Environment Variables"]
        ConfigFile["global_config.yaml"]
        CLIArgs["Command-line Arguments"]
    end
    
    subgraph "Global Variables"
        CLEAN["CLEAN"]
        VERBOSE["VERBOSE"] 
        USE_POSTGRES["USE_POSTGRES"]
        AUTO_SERVER["AUTO_SERVER"]
        NUM_JOBS["NUM_JOBS"]
        TEMP_DIR["TEMPORARY_DIRECTORY"]
    end
    
    MfaConfiguration --> MfaProfile
    MfaConfiguration --> GlobalConfig
    
    EnvVars --> MfaConfiguration
    ConfigFile --> MfaConfiguration
    CLIArgs --> MfaConfiguration
    
    MfaProfile --> CLEAN
    MfaProfile --> VERBOSE
    MfaProfile --> USE_POSTGRES
    MfaProfile --> AUTO_SERVER
    MfaProfile --> NUM_JOBS
    MfaProfile --> TEMP_DIR
```

Sources: [montreal_forced_aligner/config.py:215-278](), [montreal_forced_aligner/config.py:166-213]()

### Configuration Data Flow

```mermaid
graph LR
    subgraph "Initialization"
        StartUp["mfa_cli startup"]
        LoadConfig["config.load_configuration()"]
    end
    
    subgraph "Profile Resolution" 
        EnvProfile["MFA_PROFILE env var"]
        CurrentProfile["current_profile_name"]
        ProfileLookup["profiles[name]"]
    end
    
    subgraph "Setting Resolution"
        GlobalDefaults["global_profile defaults"]
        ProfileSettings["profile-specific settings"] 
        CLIOverrides["command-line overrides"]
    end
    
    StartUp --> LoadConfig
    LoadConfig --> EnvProfile
    EnvProfile --> CurrentProfile
    CurrentProfile --> ProfileLookup
    
    ProfileLookup --> GlobalDefaults
    GlobalDefaults --> ProfileSettings
    ProfileSettings --> CLIOverrides
```

Sources: [montreal_forced_aligner/command_line/mfa.py:124](), [montreal_forced_aligner/config.py:280-304]()

## Configuration Sources

MFA configuration comes from multiple sources with a defined precedence order:

### Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `MFA_ROOT_DIR` | Root directory for MFA data | `~/Documents/MFA` |
| `MFA_PROFILE` | Active configuration profile | `global` |

Sources: [montreal_forced_aligner/config.py:39-40](), [montreal_forced_aligner/config.py:157]()

### Configuration Files

The global configuration is stored in `global_config.yaml` within the MFA root directory. This file contains:

- Global profile settings
- Named profile definitions  
- Profile-specific overrides

```mermaid
graph TB
    subgraph "Configuration File Structure"
        ConfigFile["global_config.yaml"]
        GlobalSection["Global Profile Settings"]
        ProfilesSection["profiles: {...}"]
        
        subgraph "Profile Definitions"
            Profile1["profile_name_1: {...}"]
            Profile2["profile_name_2: {...}"]
        end
    end
    
    ConfigFile --> GlobalSection
    ConfigFile --> ProfilesSection
    ProfilesSection --> Profile1
    ProfilesSection --> Profile2
```

Sources: [montreal_forced_aligner/config.py:254-262](), [montreal_forced_aligner/config.py:264-278]()

### Command History

MFA tracks command execution history in `command_history.yaml`:

```mermaid
graph LR
    subgraph "Command Execution"
        ExitHooks["ExitHooks"]
        HistorySave["history_save_handler()"]
        CommandData["command metadata"]
    end
    
    subgraph "History Storage"
        HistoryFile["command_history.yaml"]
        HistoryEntries["List of command entries"]
        
        subgraph "Entry Fields"
            Command["command"]
            ExecutionTime["execution_time"]
            Date["date"]
            Version["version"] 
            ExitCode["exit_code"]
        end
    end
    
    ExitHooks --> HistorySave
    HistorySave --> CommandData
    CommandData --> HistoryFile
    HistoryFile --> HistoryEntries
    HistoryEntries --> Command
    HistoryEntries --> ExecutionTime
    HistoryEntries --> Date
    HistoryEntries --> Version
    HistoryEntries --> ExitCode
```

Sources: [montreal_forced_aligner/command_line/mfa.py:84-111](), [montreal_forced_aligner/config.py:116-135]()

## Core Configuration Options

### Processing Configuration

| Option | Type | Default | Purpose |
|--------|------|---------|---------|
| `num_jobs` | int | 3 | Number of parallel jobs |
| `use_mp` | bool | True | Enable multiprocessing |
| `use_threading` | bool | True | Enable threading |
| `blas_num_threads` | int | 1 | BLAS library thread count |

### Database Configuration

| Option | Type | Default | Purpose |
|--------|------|---------|---------|
| `use_postgres` | bool | False | Use PostgreSQL vs SQLite |
| `auto_server` | bool | True | Automatically start/stop database server |
| `database_limited_mode` | bool | False | Use limited database functionality |

### Output and Behavior

| Option | Type | Default | Purpose |
|--------|------|---------|---------|
| `clean` | bool | False | Clean temporary files |
| `verbose` | bool | False | Verbose output |
| `debug` | bool | False | Debug mode |
| `quiet` | bool | False | Suppress output |
| `overwrite` | bool | False | Overwrite existing files |

Sources: [montreal_forced_aligner/config.py:166-189]()

## Profile Management

### Profile System Architecture

```mermaid
graph TB
    subgraph "Profile Management"
        GlobalProfile["global_profile"]
        CurrentProfile["current_profile"]
        ProfilesDict["profiles: Dict[str, MfaProfile]"]
    end
    
    subgraph "Profile Resolution"
        ProfileName["current_profile_name"]
        ProfileLookup["Profile exists?"]
        CreateProfile["Create new profile"]
        UseExisting["Use existing profile"]
    end
    
    subgraph "Settings Inheritance"
        GlobalDefaults["Global defaults"]
        ProfileOverrides["Profile-specific overrides"]
        FinalSettings["Final configuration"]
    end
    
    GlobalProfile --> ProfilesDict
    CurrentProfile --> ProfilesDict
    
    ProfileName --> ProfileLookup
    ProfileLookup -->|No| CreateProfile
    ProfileLookup -->|Yes| UseExisting
    
    CreateProfile --> GlobalDefaults
    GlobalDefaults --> ProfileOverrides
    ProfileOverrides --> FinalSettings
```

Sources: [montreal_forced_aligner/config.py:246-252](), [montreal_forced_aligner/config.py:223-228]()

### Profile Operations

The `MfaConfiguration` class manages profile operations:

- **Profile Creation**: New profiles inherit from global defaults
- **Profile Switching**: Via `MFA_PROFILE` environment variable
- **Settings Update**: Profiles can override any global setting
- **Persistence**: All profiles saved to `global_config.yaml`

Sources: [montreal_forced_aligner/config.py:249-252](), [montreal_forced_aligner/config.py:194-212]()

## Command-Line Configuration

### Configuration Loading in CLI

```mermaid
graph TB
    subgraph "CLI Startup"
        MfaCLI["mfa_cli()"]
        LoadConfig["config.load_configuration()"]
        ContextCheck["ctx.invoked_subcommand"]
    end
    
    subgraph "Conditional Configuration"
        AutoServer["AUTO_SERVER logic"]
        DatabaseMode["Database mode selection"]
        CleanMode["CLEAN flag handling"]
    end
    
    subgraph "Command-Specific Settings"
        AnchorCmd["anchor command"]
        ModelCmd["model command"]  
        G2PCmd["g2p command"]
        OtherCmds["other commands"]
    end
    
    MfaCLI --> LoadConfig
    LoadConfig --> ContextCheck
    ContextCheck --> AutoServer
    ContextCheck --> DatabaseMode
    ContextCheck --> CleanMode
    
    ContextCheck --> AnchorCmd
    ContextCheck --> ModelCmd
    ContextCheck --> G2PCmd
    ContextCheck --> OtherCmds
```

Sources: [montreal_forced_aligner/command_line/mfa.py:118-166]()

### Common Command-Line Flags

Commands can override configuration via flags:

| Flag | Configuration | Purpose |
|------|--------------|---------|
| `--clean` | `CLEAN = True` | Clean temporary files |
| `--debug` | `DEBUG = True` | Enable debug output |
| `--verbose` | `VERBOSE = True` | Verbose output |
| `--quiet` | `QUIET = True` | Suppress output |
| `--use_postgres` | `USE_POSTGRES = True` | Force PostgreSQL |
| `--no_use_postgres` | `USE_POSTGRES = False` | Force SQLite |
| `--num_jobs N` | `NUM_JOBS = N` | Set job count |
| `--config_path PATH` | Load config from file | Use custom config |

Sources: Test files showing various command invocations with these flags

## File Locations and Paths

### Directory Structure

```mermaid
graph TB
    subgraph "MFA Root Directory"
        RootDir["$MFA_ROOT_DIR/"]
        ConfigFile["global_config.yaml"]
        HistoryFile["command_history.yaml"] 
        JoblibCache["joblib_cache/"]
        PostgresSocket["pg_mfa_{profile}_socket/"]
    end
    
    subgraph "Path Generation Functions"
        GetTempDir["get_temporary_directory()"]
        GenConfigPath["generate_config_path()"]
        GenHistoryPath["generate_command_history_path()"]
        DatabaseSocket["database_socket()"]
    end
    
    RootDir --> ConfigFile
    RootDir --> HistoryFile
    RootDir --> JoblibCache
    RootDir --> PostgresSocket
    
    GetTempDir --> RootDir
    GenConfigPath --> ConfigFile
    GenHistoryPath --> HistoryFile
    DatabaseSocket --> PostgresSocket
```

Sources: [montreal_forced_aligner/config.py:47-67](), [montreal_forced_aligner/config.py:70-91](), [montreal_forced_aligner/config.py:160-163]()

### Configuration File Management

- **Automatic Creation**: Configuration files created on first run
- **Profile Persistence**: All profiles saved when configuration changes
- **History Rotation**: Command history limited to last 50 commands
- **Socket Management**: Per-profile PostgreSQL socket directories

Sources: [montreal_forced_aligner/config.py:225-227](), [montreal_forced_aligner/config.py:131-135]()

---

# Page: Core Processing Systems

# Core Processing Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [montreal_forced_aligner/acoustic_modeling/lda.py](montreal_forced_aligner/acoustic_modeling/lda.py)
- [montreal_forced_aligner/acoustic_modeling/monophone.py](montreal_forced_aligner/acoustic_modeling/monophone.py)
- [montreal_forced_aligner/acoustic_modeling/sat.py](montreal_forced_aligner/acoustic_modeling/sat.py)
- [montreal_forced_aligner/acoustic_modeling/triphone.py](montreal_forced_aligner/acoustic_modeling/triphone.py)
- [montreal_forced_aligner/corpus/features.py](montreal_forced_aligner/corpus/features.py)
- [montreal_forced_aligner/corpus/ivector_corpus.py](montreal_forced_aligner/corpus/ivector_corpus.py)
- [montreal_forced_aligner/diarization/multiprocessing.py](montreal_forced_aligner/diarization/multiprocessing.py)
- [montreal_forced_aligner/diarization/speaker_diarizer.py](montreal_forced_aligner/diarization/speaker_diarizer.py)
- [montreal_forced_aligner/transcription/multiprocessing.py](montreal_forced_aligner/transcription/multiprocessing.py)

</details>



The core processing systems in Montreal Forced Aligner (MFA) handle the computational workflows that transform raw audio and text inputs into trained models, alignments, and other linguistic outputs. These systems implement the machine learning algorithms, signal processing pipelines, and statistical modeling techniques that form the foundation of MFA's speech processing capabilities.

This document covers the internal processing architectures and algorithmic components. For user-facing workflows and command-line operations, see [User Guide](#3). For data formats and I/O handling, see [Data Formats and I/O](#5).

## System Architecture Overview

The core processing systems are organized into several interconnected pipelines, each responsible for different aspects of speech processing and model training.

### Core Processing Pipeline Architecture

```mermaid
graph TB
    subgraph "Audio Processing"
        AudioInput["Raw Audio Files"]
        FeatureExtraction["FeatureConfigMixin<br/>MfccFunction<br/>ComputeVadFunction"]
        FeatureStorage["Feature Archives<br/>MFCC + Pitch + VAD"]
    end
    
    subgraph "Text Processing"
        TextInput["Text Transcriptions"]
        Normalization["Text Normalization"]
        Dictionaries["Dictionary Processing"]
    end
    
    subgraph "Acoustic Modeling"
        MonoTraining["MonophoneTrainer<br/>MonoAlignEqualFunction"]
        TriTraining["TriphoneTrainer<br/>TreeStatsFunction"]
        LdaTraining["LdaTrainer<br/>LdaAccStatsFunction"]
        SatTraining["SatTrainer<br/>AccStatsTwoFeatsFunction"]
    end
    
    subgraph "Speaker Processing"
        IvectorExtraction["ExtractIvectorsFunction<br/>IvectorCorpusMixin"]
        PldaTraining["PLDA Training<br/>compute_plda()"]
        SpeakerDiarization["SpeakerDiarizer<br/>cluster_matrix()"]
    end
    
    subgraph "Alignment & Transcription" 
        GraphCompilation["DecodeGraphCompiler<br/>CreateHclgFunction"]
        Decoding["GmmDecoder<br/>DecodeFunction"]
        Alignment["AlignmentEngine"]
    end
    
    AudioInput --> FeatureExtraction
    FeatureExtraction --> FeatureStorage
    TextInput --> Normalization
    Normalization --> Dictionaries
    
    FeatureStorage --> MonoTraining
    Dictionaries --> MonoTraining
    MonoTraining --> TriTraining
    TriTraining --> LdaTraining
    LdaTraining --> SatTraining
    
    FeatureStorage --> IvectorExtraction
    IvectorExtraction --> PldaTraining
    PldaTraining --> SpeakerDiarization
    
    SatTraining --> GraphCompilation
    Dictionaries --> GraphCompilation
    GraphCompilation --> Decoding
    FeatureStorage --> Decoding
    Decoding --> Alignment
```

Sources: [montreal_forced_aligner/corpus/features.py:1-1414](), [montreal_forced_aligner/acoustic_modeling/monophone.py:1-458](), [montreal_forced_aligner/acoustic_modeling/triphone.py:1-458](), [montreal_forced_aligner/acoustic_modeling/lda.py:1-458](), [montreal_forced_aligner/acoustic_modeling/sat.py:1-373]()

## Feature Processing Pipeline

The feature processing pipeline transforms raw audio into mathematical representations suitable for acoustic modeling. This system is implemented through the `FeatureConfigMixin` hierarchy and associated multiprocessing functions.

### Feature Processing Components

```mermaid
graph LR
    subgraph "Audio Input"
        RawAudio["SoundFile.sound_file_path<br/>Segment(path, begin, end, channel)"]
    end
    
    subgraph "Core Feature Extraction"
        MfccComputer["MfccComputer<br/>mfcc_options"]
        PitchComputer["PitchComputer<br/>pitch_options"] 
        MfccFunction["MfccFunction._run()<br/>FeatureArchive"]
    end
    
    subgraph "Voice Activity Detection"
        VadComputer["VadComputer<br/>vad_options"]
        ComputeVadFunction["ComputeVadFunction._run()"]
        VadArchive["VAD Archives<br/>vad.ark"]
    end
    
    subgraph "Advanced Features"
        FmllrComputer["FmllrComputer<br/>CalcFmllrFunction"]
        IvectorExtractor["IvectorExtractor<br/>ExtractIvectorsFunction"]
        TransformArchive["Transform Archives<br/>trans.ark"]
        IvectorArchive["Ivector Archives<br/>ivectors.scp"]
    end
    
    subgraph "Final Features"
        FinalFeatureFunction["FinalFeatureFunction<br/>paste_feats()"]
        CompressedMatrix["CompressedMatrix<br/>feats.ark"]
    end
    
    RawAudio --> MfccFunction
    MfccComputer --> MfccFunction
    PitchComputer --> MfccFunction
    MfccFunction --> ComputeVadFunction
    VadComputer --> ComputeVadFunction
    ComputeVadFunction --> VadArchive
    
    MfccFunction --> FmllrComputer
    FmllrComputer --> TransformArchive
    MfccFunction --> IvectorExtractor
    IvectorExtractor --> IvectorArchive
    
    MfccFunction --> FinalFeatureFunction
    VadArchive --> FinalFeatureFunction
    TransformArchive --> FinalFeatureFunction
    FinalFeatureFunction --> CompressedMatrix
```

The feature extraction process follows this sequence:

1. **MFCC Generation**: `MfccFunction` processes audio segments using `MfccComputer` to generate mel-frequency cepstral coefficients
2. **Pitch Features**: Optional `PitchComputer` extracts fundamental frequency information  
3. **Voice Activity Detection**: `ComputeVadFunction` identifies speech regions using energy thresholds
4. **Speaker Adaptation**: `CalcFmllrFunction` computes feature-space maximum likelihood linear regression transforms
5. **Feature Combination**: `FinalFeatureFunction` concatenates MFCC, pitch, and applies transforms

Sources: [montreal_forced_aligner/corpus/features.py:162-376](), [montreal_forced_aligner/corpus/features.py:379-420](), [montreal_forced_aligner/corpus/features.py:422-549]()

## Acoustic Model Training Pipeline

The acoustic modeling system implements a progressive training pipeline, starting with simple monophone models and advancing through increasingly sophisticated triphone models with context dependency and speaker adaptation.

### Acoustic Training Progression

```mermaid
graph TD
    subgraph "MonophoneTrainer"
        MonoInit["gmm_init_mono()<br/>Initial Model Creation"]
        MonoAlign["MonoAlignEqualFunction<br/>gmm_align_equal()"]
        MonoStats["GmmStatsAccumulator<br/>mle_update()"]
    end
    
    subgraph "TriphoneTrainer"  
        TreeStats["TreeStatsFunction<br/>TreeStatsAccumulator"]
        TreeBuild["build_tree()<br/>automatically_obtain_questions()"]
        TriAlign["convert_alignments()<br/>ConvertAlignmentsFunction"]
    end
    
    subgraph "LdaTrainer"
        LdaStats["LdaAccStatsFunction<br/>LdaStatsAccumulator"] 
        LdaEst["lda.estimate()<br/>LdaEstimateOptions"]
        MlltStats["CalcLdaMlltFunction<br/>MlltStatsAccumulator"]
        MlltUpdate["mllt_accs.update()<br/>compose_transforms()"]
    end
    
    subgraph "SatTrainer"
        FmllrCalc["CalcFmllrFunction<br/>FmllrComputer"]
        TwoFeatsStats["AccStatsTwoFeatsFunction<br/>TwoFeatsStatsAccumulator"]
        AlignModel["create_align_model()<br/>Speaker Independent"]
    end
    
    MonoInit --> MonoAlign
    MonoAlign --> MonoStats
    MonoStats --> TreeStats
    
    TreeStats --> TreeBuild
    TreeBuild --> TriAlign
    
    TriAlign --> LdaStats
    LdaStats --> LdaEst
    LdaEst --> MlltStats
    MlltStats --> MlltUpdate
    
    MlltUpdate --> FmllrCalc
    FmllrCalc --> TwoFeatsStats
    TwoFeatsStats --> AlignModel
```

### Training Components and Responsibilities

| Component | Key Classes | Primary Functions |
|-----------|-------------|-------------------|
| **Monophone Training** | `MonophoneTrainer` | Equal alignment initialization, basic HMM training |
| **Triphone Training** | `TriphoneTrainer` | Context-dependent modeling, decision tree construction |
| **LDA+MLLT Training** | `LdaTrainer` | Linear discriminant analysis, maximum likelihood linear transform |
| **Speaker Adaptation** | `SatTrainer` | Feature-space speaker adaptation, dual-feature training |

Each trainer implements the `AcousticModelTrainingMixin` interface and provides:
- `_trainer_initialization()`: Setup and initial model creation
- `train_iteration()`: Single iteration of EM training  
- `acc_stats()`: Statistics accumulation across jobs
- `align_iteration()`: Forced alignment updates

Sources: [montreal_forced_aligner/acoustic_modeling/monophone.py:142-458](), [montreal_forced_aligner/acoustic_modeling/triphone.py:190-458](), [montreal_forced_aligner/acoustic_modeling/lda.py:183-458](), [montreal_forced_aligner/acoustic_modeling/sat.py:133-373]()

## Speaker Processing Pipeline

The speaker processing pipeline handles speaker identification, clustering, and diarization through iVector/xVector extraction and probabilistic linear discriminant analysis (PLDA).

### Speaker Processing Architecture

```mermaid
graph TB
    subgraph "Feature Extraction"
        Features["Feature Archives<br/>FeatureArchive"]
        IvectorExtraction["ExtractIvectorsFunction<br/>IvectorExtractor.extract()"]
        XvectorExtraction["SpeechbrainEmbeddingFunction<br/>EncoderClassifier"]
    end
    
    subgraph "Training Data Preparation"
        IvectorCollection["collect_utterance_ivectors()<br/>ivector_normalize_length()"]
        SpeakerIvectors["compute_speaker_ivectors()<br/>Speaker means"]
        PldaTraining["compute_plda()<br/>PldaEstimator"]
    end
    
    subgraph "Classification/Clustering"
        PldaClassification["PldaClassificationFunction<br/>PldaScorer.classify_speaker()"]
        SpeechbrainClassification["SpeechbrainClassificationFunction<br/>model.mods.classifier()"]
        ClusterMatrix["cluster_matrix()<br/>sklearn.cluster.*"]
    end
    
    subgraph "Evaluation & Results"
        GroundTruthMapping["map_speakers_to_ground_truth()"]
        EvaluationMetrics["evaluate_clustering()<br/>sklearn.metrics"]
        SpeakerAssignment["Speaker.id assignments"]
    end
    
    Features --> IvectorExtraction
    Features --> XvectorExtraction
    
    IvectorExtraction --> IvectorCollection
    IvectorCollection --> SpeakerIvectors
    SpeakerIvectors --> PldaTraining
    
    PldaTraining --> PldaClassification
    XvectorExtraction --> SpeechbrainClassification
    
    PldaClassification --> ClusterMatrix
    SpeechbrainClassification --> ClusterMatrix
    
    ClusterMatrix --> GroundTruthMapping
    GroundTruthMapping --> EvaluationMetrics
    ClusterMatrix --> SpeakerAssignment
```

### Speaker Processing Components

The `SpeakerDiarizer` class orchestrates the complete speaker processing workflow:

1. **Vector Extraction**: Choice between traditional iVectors (`ExtractIvectorsFunction`) or neural xVectors (`SpeechbrainEmbeddingFunction`)
2. **Statistical Modeling**: PLDA training via `compute_plda()` for probabilistic speaker modeling
3. **Classification/Clustering**: Either supervised classification (`PldaClassificationFunction`) or unsupervised clustering (`cluster_matrix()`)
4. **Evaluation**: Comprehensive metrics through `sklearn.metrics` integration

The system supports multiple clustering algorithms through the `ClusterType` enumeration:
- `HDBSCAN`: Hierarchical density-based clustering
- `AgglomerativeClustering`: Bottom-up hierarchical clustering  
- `DBSCAN`: Density-based spatial clustering
- `KMeans`: K-means clustering with optional PCA preprocessing

Sources: [montreal_forced_aligner/diarization/speaker_diarizer.py:86-1168](), [montreal_forced_aligner/diarization/multiprocessing.py:245-466](), [montreal_forced_aligner/corpus/ivector_corpus.py:53-454]()

## Processing Integration and Data Flow

The core processing systems integrate through shared data structures and coordinated workflows managed by the database layer and job scheduling system.

### Inter-System Data Flow

```mermaid
graph LR
    subgraph "Database Layer"
        UtteranceTable["Utterance<br/>.ivector, .xvector, .plda_vector"]
        SpeakerTable["Speaker<br/>.ivector, .plda_vector"]
        JobTable["Job<br/>.construct_feature_archive()"]
        PhoneTable["Phone<br/>.mapping_id, .phone_type"]
    end
    
    subgraph "Feature Storage"
        FeatureArchives["FeatureArchive<br/>feats.scp, feats.ark"]
        IvectorArchives["IvectorArchive<br/>ivectors.scp"]
        TransformArchives["MatrixArchive<br/>trans.scp"]
        AlignmentArchives["AlignmentArchive<br/>ali.ark"]
    end
    
    subgraph "Model Storage"
        AcousticModels["GMM Models<br/>final.mdl, final.alimdl"]
        TreeModels["Decision Trees<br/>tree"]
        PldaModels["PLDA Models<br/>plda, plda_adapted"]
        LdaModels["Transform Matrices<br/>lda.mat"]
    end
    
    subgraph "Multiprocessing Coordination"
        KaldiFunction["KaldiFunction.session()"]
        JobArguments["*Arguments dataclasses"]
        RunKaldiFunction["run_kaldi_function()"]
    end
    
    UtteranceTable --> FeatureArchives
    FeatureArchives --> JobArguments
    JobArguments --> KaldiFunction
    KaldiFunction --> AlignmentArchives
    AlignmentArchives --> AcousticModels
    
    IvectorArchives --> SpeakerTable
    SpeakerTable --> PldaModels
    AcousticModels --> TransformArchives
```

### Workflow Coordination

The `WorkflowType` enumeration defines processing stages:
- `corpus_loading`: Initial data ingestion and validation
- `acoustic_model_training`: HMM-GMM model training progression  
- `speaker_diarization`: Speaker identification and clustering
- `alignment`: Forced alignment generation
- `transcription`: Speech-to-text decoding

Each processing system implements the `MfaWorker` interface with:
- `setup()`: Initialize processing environment
- `_load_corpus()`: Database population from file system
- `initialize_jobs()`: Parallel processing job creation
- `cleanup()`: Resource deallocation and temporary file management

The `run_kaldi_function()` utility provides distributed processing coordination across the job-based architecture, handling:
- Argument distribution to worker processes
- Progress tracking via callbacks
- Exception propagation and error handling
- Database session management for threaded vs. multiprocess execution

Sources: [montreal_forced_aligner/abc.py:1-500](), [montreal_forced_aligner/utils.py:1-300](), [montreal_forced_aligner/data.py:1-200]()

---

# Page: Feature Processing

# Feature Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [montreal_forced_aligner/corpus/features.py](montreal_forced_aligner/corpus/features.py)
- [montreal_forced_aligner/corpus/ivector_corpus.py](montreal_forced_aligner/corpus/ivector_corpus.py)
- [montreal_forced_aligner/diarization/multiprocessing.py](montreal_forced_aligner/diarization/multiprocessing.py)
- [montreal_forced_aligner/diarization/speaker_diarizer.py](montreal_forced_aligner/diarization/speaker_diarizer.py)

</details>



This page documents MFA's feature processing system, which transforms raw audio into various acoustic feature representations used for speech recognition and speaker recognition tasks. The feature processing pipeline extracts MFCC features, performs voice activity detection, applies speaker adaptation transforms, and generates speaker embeddings.

For information about acoustic model training that uses these features, see [Acoustic Modeling](#4.2). For speaker diarization workflows that utilize speaker embeddings, see [Speaker Diarization](#4.4).

## System Overview

The feature processing system operates through a modular pipeline that transforms audio signals into multiple feature representations. The core components include MFCC extraction, voice activity detection, feature space adaptation, and speaker embedding generation.

## Feature Processing Pipeline

The following diagram shows the complete feature processing pipeline from raw audio to final representations:

```mermaid
flowchart TD
    subgraph "Audio Input"
        AudioFiles["Audio Files"]
        SoundFile["SoundFile (DB)"]
        Utterance["Utterance (DB)"]
    end
    
    subgraph "Core Feature Extraction"
        MfccFunction["MfccFunction"]
        MfccComputer["MfccComputer"]
        PitchComputer["PitchComputer"]
        VadComputer["VadComputer"]
    end
    
    subgraph "Feature Processing"
        FinalFeatureFunction["FinalFeatureFunction"]
        FeatureArchive["FeatureArchive"]
        CMVN["CMVN Normalization"]
        Deltas["Delta Features"]
    end
    
    subgraph "Speaker Adaptation"
        CalcFmllrFunction["CalcFmllrFunction"]
        FmllrComputer["FmllrComputer"]
        TransformArchive["Transform Archive"]
    end
    
    subgraph "Speaker Embeddings"
        ExtractIvectorsFunction["ExtractIvectorsFunction"]
        IvectorExtractor["IvectorExtractor"]
        SpeechbrainEmbeddingFunction["SpeechbrainEmbeddingFunction"]
        PldaTransform["PLDA Transform"]
    end
    
    AudioFiles --> SoundFile
    SoundFile --> Utterance
    Utterance --> MfccFunction
    MfccFunction --> MfccComputer
    MfccFunction --> PitchComputer
    MfccComputer --> FinalFeatureFunction
    PitchComputer --> FinalFeatureFunction
    FinalFeatureFunction --> FeatureArchive
    FeatureArchive --> CMVN
    FeatureArchive --> Deltas
    CMVN --> CalcFmllrFunction
    CalcFmllrFunction --> FmllrComputer
    FmllrComputer --> TransformArchive
    FeatureArchive --> ExtractIvectorsFunction
    ExtractIvectorsFunction --> IvectorExtractor
    Utterance --> SpeechbrainEmbeddingFunction
    IvectorExtractor --> PldaTransform
    
    FeatureArchive --> VadComputer
```

Sources: [montreal_forced_aligner/corpus/features.py:162-252](), [montreal_forced_aligner/corpus/features.py:254-377](), [montreal_forced_aligner/corpus/features.py:422-549]()

## Configuration Classes

The feature processing system uses a hierarchy of configuration mixins that define parameters for different feature types:

```mermaid
classDiagram
    class FeatureConfigMixin {
        +mfcc_options: MetaDict
        +pitch_options: MetaDict
        +feature_options: MetaDict
        +fmllr_options: MetaDict
        +uses_cmvn: bool
        +uses_deltas: bool
        +uses_splices: bool
        +uses_speaker_adaptation: bool
    }
    
    class VadConfigMixin {
        +vad_options: MetaDict
        +energy_threshold: float
        +energy_mean_scale: float
    }
    
    class IvectorConfigMixin {
        +ivector_options: MetaDict
        +num_gselect: int
        +posterior_scale: float
        +min_post: float
        +max_count: int
        +ivector_dimension: int
    }
    
    class IvectorCorpusMixin {
        +extract_ivectors()
        +compute_speaker_ivectors()
        +compute_plda()
        +transform_ivectors()
    }
    
    FeatureConfigMixin <|-- VadConfigMixin
    VadConfigMixin <|-- IvectorConfigMixin
    IvectorConfigMixin <|-- IvectorCorpusMixin
```

Sources: [montreal_forced_aligner/corpus/features.py:551-861](), [montreal_forced_aligner/corpus/features.py:863-894](), [montreal_forced_aligner/corpus/features.py:896-954](), [montreal_forced_aligner/corpus/ivector_corpus.py:53-69]()

## MFCC Feature Extraction

The `MfccFunction` class handles parallel MFCC feature extraction from audio segments. It processes utterances in batches and generates compressed feature matrices.

### Key Components

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `MfccComputer` | Core MFCC computation | Frame shift, coefficients, mel bins |
| `PitchComputer` | Optional pitch features | F0 range, voicing detection |
| `CompressedMatrixWriter` | Feature output | Ark/scp file generation |

The extraction process operates on database utterances:

```mermaid
sequenceDiagram
    participant MfccFunction
    participant Database
    participant MfccComputer
    participant CompressedMatrixWriter
    
    MfccFunction->>Database: Query utterances by job_id
    loop For each utterance batch
        Database-->>MfccFunction: Utterance + SoundFile info
        MfccFunction->>MfccComputer: compute_mfccs_for_export(segment)
        MfccComputer-->>MfccFunction: Compressed MFCC matrix
        MfccFunction->>CompressedMatrixWriter: Write(kaldi_id, mfccs)
    end
    MfccFunction->>CompressedMatrixWriter: Close()
```

Sources: [montreal_forced_aligner/corpus/features.py:162-252](), [montreal_forced_aligner/corpus/features.py:67-76]()

## Voice Activity Detection

The `ComputeVadFunction` implements energy-based voice activity detection to identify speech regions in audio. It uses the `VadComputer` class from the Kalpy library.

### VAD Processing

```mermaid
flowchart LR
    subgraph "VAD Pipeline"
        FeatureArchive["Feature Archive"] --> VadComputer["VadComputer"]
        VadComputer --> VadOutput["VAD Archive (.ark/.scp)"]
        VadOptions["VAD Options"] --> VadComputer
    end
    
    subgraph "Configuration"
        EnergyThreshold["energy_threshold: 5.5"]
        EnergyMeanScale["energy_mean_scale: 0.5"]
    end
    
    EnergyThreshold --> VadOptions
    EnergyMeanScale --> VadOptions
```

The VAD computation processes features generated by earlier stages and produces binary voice activity decisions stored in Kaldi archive format.

Sources: [montreal_forced_aligner/corpus/features.py:379-420](), [montreal_forced_aligner/corpus/features.py:863-894]()

## Final Feature Processing

The `FinalFeatureFunction` combines MFCC and pitch features, applies normalization, and generates the final feature representation used by acoustic models.

### Feature Combination Process

| Processing Step | Purpose | Implementation |
|----------------|---------|----------------|
| Feature Loading | Load MFCC and pitch | `FeatureArchive` with multiple inputs |
| CMVN Application | Cepstral mean/variance normalization | Speaker-level or sliding window |
| Feature Concatenation | Combine MFCC + pitch | `paste_feats([mfccs, pitch], 1)` |
| Compression | Reduce storage requirements | `CompressedMatrix` format |

```mermaid
flowchart TD
    subgraph "Input Features"
        MfccArchive["MFCC Archive"]
        PitchArchive["Pitch Archive"] 
        CmvnArchive["CMVN Archive"]
        VadArchive["VAD Archive"]
    end
    
    subgraph "Processing"
        FeatureLoader["FeatureArchive Loader"]
        PasteFeats["paste_feats()"]
        Compression["CompressedMatrix"]
    end
    
    subgraph "Output"
        FinalFeatures["Final Features (.ark/.scp)"]
    end
    
    MfccArchive --> FeatureLoader
    CmvnArchive --> FeatureLoader
    VadArchive --> FeatureLoader
    PitchArchive --> FeatureLoader
    FeatureLoader --> PasteFeats
    PasteFeats --> Compression
    Compression --> FinalFeatures
```

Sources: [montreal_forced_aligner/corpus/features.py:254-377](), [montreal_forced_aligner/corpus/features.py:79-89]()

## Speaker Adaptation (fMLLR)

The `CalcFmllrFunction` estimates feature-space Maximum Likelihood Linear Regression (fMLLR) transforms for speaker adaptation. These transforms normalize speaker variations in the feature space.

### fMLLR Transform Estimation

The process requires alignments and acoustic models to estimate speaker-specific linear transforms:

```mermaid
flowchart LR
    subgraph "Input Data"
        FeatureArchive["Feature Archive"]
        AlignmentArchive["Alignment Archive"] 
        AcousticModel["Acoustic Model"]
        SilencePhones["Silence Phones"]
    end
    
    subgraph "fMLLR Computation"
        FmllrComputer["FmllrComputer"]
        SpeakerStats["Speaker Statistics"]
        TransformEst["Transform Estimation"]
    end
    
    subgraph "Output"
        TransformArchive["Transform Archive"]
        UpdatedFeatures["Adapted Features"]
    end
    
    FeatureArchive --> FmllrComputer
    AlignmentArchive --> FmllrComputer
    AcousticModel --> FmllrComputer
    SilencePhones --> FmllrComputer
    FmllrComputer --> SpeakerStats
    SpeakerStats --> TransformEst
    TransformEst --> TransformArchive
    TransformArchive --> UpdatedFeatures
```

Sources: [montreal_forced_aligner/corpus/features.py:422-549](), [montreal_forced_aligner/corpus/features.py:115-122]()

## Speaker Embeddings

MFA supports two approaches for generating speaker embeddings: traditional iVectors and modern neural xVectors via SpeechBrain.

### iVector Extraction

The `ExtractIvectorsFunction` uses a trained iVector extractor to generate fixed-dimensional speaker representations:

```mermaid
flowchart TD
    subgraph "iVector Pipeline"
        IvectorExtractor["IvectorExtractor Model"]
        FeatureArchive["Feature Archive"]
        DubmModel["DUBM Model"]
        
        ExtractIvectorsFunction["ExtractIvectorsFunction"]
        IvectorArchive["iVector Archive"]
        
        IvectorExtractor --> ExtractIvectorsFunction
        FeatureArchive --> ExtractIvectorsFunction
        DubmModel --> ExtractIvectorsFunction
        ExtractIvectorsFunction --> IvectorArchive
    end
    
    subgraph "Configuration"
        NumGselect["num_gselect: 20"]
        PosteriorScale["posterior_scale: 1.0"] 
        MinPost["min_post: 0.025"]
        MaxCount["max_count: 100"]
    end
    
    NumGselect --> ExtractIvectorsFunction
    PosteriorScale --> ExtractIvectorsFunction
    MinPost --> ExtractIvectorsFunction
    MaxCount --> ExtractIvectorsFunction
```

### xVector Embeddings via SpeechBrain

The `SpeechbrainEmbeddingFunction` generates neural speaker embeddings using pretrained models:

```mermaid
flowchart LR
    subgraph "SpeechBrain Pipeline"
        AudioSegments["Audio Segments"]
        SpeechBrainModel["EncoderClassifier/SpeakerRecognition"]
        BatchProcessor["Batch Processing"]
        XvectorEmbeddings["xVector Embeddings"]
    end
    
    subgraph "Processing"
        UtteranceLoader["UtteranceFileLoader"]
        AudioPipeline["Audio Preprocessing"]
        EmbeddingExtraction["Embedding Extraction"]
        Normalization["L2 Normalization"]
    end
    
    AudioSegments --> UtteranceLoader
    UtteranceLoader --> AudioPipeline
    AudioPipeline --> SpeechBrainModel
    SpeechBrainModel --> EmbeddingExtraction
    EmbeddingExtraction --> Normalization
    Normalization --> XvectorEmbeddings
```

Sources: [montreal_forced_aligner/corpus/features.py:956-1016](), [montreal_forced_aligner/diarization/multiprocessing.py:669-748](), [montreal_forced_aligner/corpus/ivector_corpus.py:285-314]()

## Database Integration

Feature processing results are stored in the MFA database with specific columns for different feature types:

| Table | Feature Columns | Purpose |
|-------|----------------|---------|
| `Utterance` | `ivector_ark`, `ivector`, `plda_vector`, `xvector` | Per-utterance embeddings |
| `Speaker` | `ivector`, `plda_vector`, `xvector`, `num_utterances` | Per-speaker aggregated features |
| `Job` | Feature archive paths | Processing job coordination |

The system maintains indexes for efficient similarity search:

```sql
CREATE INDEX utterance_ivector_index ON utterance USING ivfflat (ivector vector_cosine_ops)
CREATE INDEX speaker_plda_vector_index ON speaker USING ivfflat (plda_vector vector_cosine_ops)
```

Sources: [montreal_forced_aligner/corpus/ivector_corpus.py:357-400](), [montreal_forced_aligner/corpus/ivector_corpus.py:402-453]()

## Multiprocessing Architecture

Feature processing uses MFA's multiprocessing framework with job-based parallelization:

```mermaid
flowchart TD
    subgraph "Job Distribution"
        JobScheduler["Job Scheduler"]
        Job1["Job 1"]
        Job2["Job 2"] 
        JobN["Job N"]
    end
    
    subgraph "Feature Functions"
        MfccFunction1["MfccFunction"]
        VadFunction1["ComputeVadFunction"]
        IvectorFunction1["ExtractIvectorsFunction"]
    end
    
    subgraph "Shared Resources"
        Database["MFA Database"]
        WorkingDirectory["Working Directory"]
        LoggingSystem["Logging System"]
    end
    
    JobScheduler --> Job1
    JobScheduler --> Job2
    JobScheduler --> JobN
    Job1 --> MfccFunction1
    Job2 --> VadFunction1
    JobN --> IvectorFunction1
    
    MfccFunction1 --> Database
    VadFunction1 --> Database
    IvectorFunction1 --> Database
    
    MfccFunction1 --> WorkingDirectory
    VadFunction1 --> WorkingDirectory
    IvectorFunction1 --> WorkingDirectory
```

Each function inherits from `KaldiFunction` and processes a subset of utterances assigned to its job, enabling efficient parallel processing across the corpus.

Sources: [montreal_forced_aligner/corpus/features.py:27-31](), [montreal_forced_aligner/corpus/features.py:58-89]()

---

# Page: Acoustic Modeling

# Acoustic Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [montreal_forced_aligner/acoustic_modeling/lda.py](montreal_forced_aligner/acoustic_modeling/lda.py)
- [montreal_forced_aligner/acoustic_modeling/monophone.py](montreal_forced_aligner/acoustic_modeling/monophone.py)
- [montreal_forced_aligner/acoustic_modeling/sat.py](montreal_forced_aligner/acoustic_modeling/sat.py)
- [montreal_forced_aligner/acoustic_modeling/trainer.py](montreal_forced_aligner/acoustic_modeling/trainer.py)
- [montreal_forced_aligner/acoustic_modeling/triphone.py](montreal_forced_aligner/acoustic_modeling/triphone.py)
- [montreal_forced_aligner/alignment/multiprocessing.py](montreal_forced_aligner/alignment/multiprocessing.py)
- [montreal_forced_aligner/corpus/base.py](montreal_forced_aligner/corpus/base.py)
- [montreal_forced_aligner/db.py](montreal_forced_aligner/db.py)
- [montreal_forced_aligner/transcription/multiprocessing.py](montreal_forced_aligner/transcription/multiprocessing.py)

</details>



This document covers the acoustic model training system in Montreal Forced Aligner (MFA), which implements a multi-stage training pipeline for Hidden Markov Model (HMM) based acoustic models. The system progresses through monophone, triphone, Linear Discriminant Analysis (LDA), and Speaker Adapted Training (SAT) stages to create high-quality acoustic models for speech recognition and forced alignment.

For feature extraction and processing, see [Feature Processing](#4.1). For G2P model training, see [Grapheme-to-Phoneme Processing](#4.3). For the alignment process using trained models, see [Alignment and Transcription](#3.5).

## Training Pipeline Architecture

The acoustic modeling system follows a structured multi-stage training approach where each stage builds upon the previous one. The `TrainableAligner` class orchestrates the entire training process, managing different training configurations and coordinating between stages.

```mermaid
graph TB
    subgraph "TrainableAligner"
        CONFIG["training_configuration"]
        FINAL["final_identifier"]
        CURRENT["current_acoustic_model"]
        CONFIGS["training_configs"]
    end
    
    subgraph "Training Stages"
        MONO["MonophoneTrainer"]
        TRI["TriphoneTrainer"] 
        LDA["LdaTrainer"]
        SAT["SatTrainer"]
        PRON["PronunciationProbabilityTrainer"]
    end
    
    subgraph "Base Classes"
        AMT["AcousticModelTrainingMixin"]
        TLW["TopLevelMfaWorker"]
        MEM["ModelExporterMixin"]
    end
    
    TrainableAligner --> MONO
    MONO --> TRI
    TRI --> LDA
    LDA --> SAT
    SAT --> PRON
    
    MONO --> AMT
    TRI --> AMT
    LDA --> TRI
    SAT --> TRI
    
    TrainableAligner --> TLW
    TrainableAligner --> MEM
    
    AMT --> TLW
```

**Training Pipeline Overview**

Sources: [montreal_forced_aligner/acoustic_modeling/trainer.py:117-191]()

## Training Stage Classes

Each training stage is implemented as a specialized trainer class that inherits from `AcousticModelTrainingMixin`. The stages follow a specific sequence with increasing model complexity.

```mermaid
graph LR
    subgraph "Training Flow"
        MONO[MonophoneTrainer<br/>"Context-independent<br/>phone models"]
        TRI[TriphoneTrainer<br/>"Context-dependent<br/>phone models"]
        LDA[LdaTrainer<br/>"Linear discriminant<br/>analysis"]
        SAT[SatTrainer<br/>"Speaker adaptation<br/>with fMLLR"]
    end
    
    subgraph "Key Methods"
        INIT["_trainer_initialization()"]
        TRAIN["train_iteration()"]
        ALIGN["align_iteration()"]
        STATS["acc_stats()"]
    end
    
    MONO --> TRI
    TRI --> LDA
    LDA --> SAT
    
    MONO --> INIT
    TRI --> INIT
    LDA --> INIT
    SAT --> INIT
    
    INIT --> TRAIN
    TRAIN --> ALIGN
    TRAIN --> STATS
```

**Training Stage Progression**

Sources: [montreal_forced_aligner/acoustic_modeling/monophone.py:142-191](), [montreal_forced_aligner/acoustic_modeling/triphone.py:190-235](), [montreal_forced_aligner/acoustic_modeling/lda.py:183-245](), [montreal_forced_aligner/acoustic_modeling/sat.py:133-181]()

### Monophone Training

The `MonophoneTrainer` creates context-independent phone models as the foundation for all subsequent training stages. It uses equal alignment initialization and iterative model refinement.

| Property | Default Value | Description |
|----------|---------------|-------------|
| `subset` | 2000 | Number of utterances to use for training |
| `initial_gaussians` | 135 | Starting number of Gaussian components |
| `max_gaussians` | 1000 | Maximum number of Gaussian components |
| `power` | 0.25 | Exponent for Gaussian count scaling |

The monophone stage uses `MonoAlignEqualFunction` for initial alignment generation and `gmm_init_mono` for model initialization.

Sources: [montreal_forced_aligner/acoustic_modeling/monophone.py:142-191](), [montreal_forced_aligner/acoustic_modeling/monophone.py:37-140]()

### Triphone Training

The `TriphoneTrainer` extends monophone models to include phonetic context by creating triphone states and building decision trees. This stage introduces the concept of tied states to manage parameter complexity.

| Property | Default Value | Description |
|----------|---------------|-------------|
| `num_leaves` | 1000 | Number of states in the decision tree |
| `max_gaussians` | 10000 | Maximum number of Gaussian mixtures |
| `cluster_threshold` | -1 | Bottom-up clustering control for leaves |

Key operations include:
- Tree statistics accumulation via `TreeStatsFunction`
- Decision tree construction with `build_tree`
- Alignment conversion via `ConvertAlignmentsFunction`

Sources: [montreal_forced_aligner/acoustic_modeling/triphone.py:190-235](), [montreal_forced_aligner/acoustic_modeling/triphone.py:348-381](), [montreal_forced_aligner/acoustic_modeling/triphone.py:55-121]()

### LDA Training

The `LdaTrainer` applies Linear Discriminant Analysis to reduce feature dimensionality and improve discriminative power. It uses spliced features and iterative MLLT (Maximum Likelihood Linear Transform) estimation.

| Property | Default Value | Description |
|----------|---------------|-------------|
| `lda_dimension` | 40 | Dimensionality of LDA matrix |
| `splice_left_context` | 3 | Left context frames for splicing |
| `splice_right_context` | 3 | Right context frames for splicing |
| `random_prune` | 4.0 | Pruning ratio for LDA calculations |

The stage implements:
- LDA statistics accumulation via `LdaAccStatsFunction`
- MLLT estimation via `CalcLdaMlltFunction`
- Transform composition and model updating

Sources: [montreal_forced_aligner/acoustic_modeling/lda.py:183-245](), [montreal_forced_aligner/acoustic_modeling/lda.py:54-120](), [montreal_forced_aligner/acoustic_modeling/lda.py:122-181]()

### Speaker Adapted Training (SAT)

The `SatTrainer` implements speaker adaptation using feature-space Maximum Likelihood Linear Regression (fMLLR). It creates both speaker-adapted and speaker-independent models.

| Property | Default Value | Description |
|----------|---------------|-------------|
| `power` | 0.2 | Lower power for more uniform Gaussian distribution |
| `quick` | False | Enable quick training mode with fewer iterations |
| `fmllr_iterations` | [2, 4, 6, 12] | Iterations to perform fMLLR calculation |

SAT training includes:
- fMLLR transform calculation via `calc_fmllr`
- Two-feature statistics accumulation via `AccStatsTwoFeatsFunction`
- Alignment model creation for speaker-independent features

Sources: [montreal_forced_aligner/acoustic_modeling/sat.py:133-181](), [montreal_forced_aligner/acoustic_modeling/sat.py:46-131](), [montreal_forced_aligner/acoustic_modeling/sat.py:307-372]()

## Multiprocessing Architecture

The acoustic modeling system extensively uses multiprocessing for parallel computation across jobs. Each training operation is implemented as a `KaldiFunction` that can be executed in parallel.

```mermaid
graph TB
    subgraph "Multiprocessing Functions"
        MONO_ALIGN["MonoAlignEqualFunction"]
        TREE_STATS["TreeStatsFunction"]
        CONVERT_ALI["ConvertAlignmentsFunction"]
        ACC_STATS["AccStatsFunction"]
        LDA_ACC["LdaAccStatsFunction"]
        CALC_LDA["CalcLdaMlltFunction"]
        TWO_FEATS["AccStatsTwoFeatsFunction"]
        ALIGN_FUNC["AlignFunction"]
    end
    
    subgraph "Arguments Classes"
        MONO_ARGS["MonoAlignEqualArguments"]
        TREE_ARGS["TreeStatsArguments"]
        CONVERT_ARGS["ConvertAlignmentsArguments"]
        ACC_ARGS["AccStatsArguments"]
        LDA_ARGS["LdaAccStatsArguments"]
        CALC_ARGS["CalcLdaMlltArguments"]
        TWO_ARGS["AccStatsTwoFeatsArguments"]
        ALIGN_ARGS["AlignArguments"]
    end
    
    MONO_ALIGN --> MONO_ARGS
    TREE_STATS --> TREE_ARGS
    CONVERT_ALI --> CONVERT_ARGS
    ACC_STATS --> ACC_ARGS
    LDA_ACC --> LDA_ARGS
    CALC_LDA --> CALC_ARGS
    TWO_FEATS --> TWO_ARGS
    ALIGN_FUNC --> ALIGN_ARGS
```

**Multiprocessing Function Architecture**

Sources: [montreal_forced_aligner/acoustic_modeling/monophone.py:30-35](), [montreal_forced_aligner/acoustic_modeling/triphone.py:37-53](), [montreal_forced_aligner/acoustic_modeling/lda.py:38-52](), [montreal_forced_aligner/acoustic_modeling/sat.py:39-44](), [montreal_forced_aligner/alignment/multiprocessing.py:242-271]()

## Training Workflow

The training process follows a consistent pattern across all stages, with iterative alignment and model estimation steps.

```mermaid
graph TD
    START["_trainer_initialization()"]
    LOOP["training_loop()"]
    ITER["train_iteration()"]
    ALIGN["align_iteration()"]
    STATS["acc_stats()"]
    UPDATE["model_update()"]
    CHECK{"iteration < num_iterations"}
    FINAL["finalize_training()"]
    
    START --> LOOP
    LOOP --> ITER
    ITER --> ALIGN
    ALIGN --> STATS
    STATS --> UPDATE
    UPDATE --> CHECK
    CHECK -->|Yes| ITER
    CHECK -->|No| FINAL
    
    FINAL --> EXPORT["export_model()"]
```

**Training Iteration Workflow**

### Key Training Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `_trainer_initialization()` | Setup initial models and graphs | Stage-specific initialization |
| `train_iteration()` | Single training iteration | Alignment + statistics + update |
| `align_iteration()` | Realign utterances | Uses `AlignFunction` multiprocessing |
| `acc_stats()` | Accumulate model statistics | Uses `AccStatsFunction` multiprocessing |
| `increment_gaussians()` | Increase model complexity | Gaussian mixture component growth |

Sources: [montreal_forced_aligner/acoustic_modeling/trainer.py:296-372](), [montreal_forced_aligner/acoustic_modeling/monophone.py:298-341](), [montreal_forced_aligner/acoustic_modeling/triphone.py:337-371]()

## Database Integration

The acoustic modeling system integrates closely with the MFA database schema for managing corpus data, utterances, and model metadata.

```mermaid
graph LR
    subgraph "Database Tables"
        CORPUS["Corpus"]
        WORKFLOW["CorpusWorkflow"]
        JOB["Job"]
        UTT["Utterance"]
        SPEAKER["Speaker"]
        DICT["Dictionary"]
        PHONE["Phone"]
    end
    
    subgraph "Training Data Flow"
        FEATURES["feature_archive"]
        ALIGNMENTS["alignment_archive"]
        STATS["statistics"]
        MODEL["acoustic_model"]
    end
    
    CORPUS --> WORKFLOW
    WORKFLOW --> JOB
    JOB --> UTT
    UTT --> SPEAKER
    SPEAKER --> DICT
    DICT --> PHONE
    
    JOB --> FEATURES
    UTT --> ALIGNMENTS
    ALIGNMENTS --> STATS
    STATS --> MODEL
```

**Database Schema Integration**

### Corpus and Job Management

The system uses the `Job` table to partition training data across multiple processes:

- Each `Job` contains a subset of utterances
- Jobs are balanced by speaker to ensure even distribution
- Dictionary mappings are maintained per job via `Dictionary2Job`
- Feature archives are constructed per job and dictionary combination

Sources: [montreal_forced_aligner/corpus/base.py:484-561](), [montreal_forced_aligner/db.py:180-194]()

### Workflow Tracking

Training progress is tracked through `CorpusWorkflow` entries:

- Each training stage creates a new workflow
- Workflows track completion status and working directories  
- The system can resume from interrupted training stages
- Alignment workflows are created separately from training workflows

Sources: [montreal_forced_aligner/acoustic_modeling/trainer.py:297-323](), [montreal_forced_aligner/db.py:1080-1120]()

## Model Export and Configuration

The `TrainableAligner` implements `ModelExporterMixin` to handle model serialization and export functionality.

### Export Process

The model export process includes:

1. **Final model serialization**: Acoustic model and tree files
2. **Dictionary export**: Pronunciation dictionaries with probabilities  
3. **Phone symbol tables**: Mapping between phones and integer IDs
4. **G2P model integration**: For models trained with G2P systems

### Configuration Management

Training configurations are managed through:

- **Default configurations**: Standard MFA training pipeline
- **Custom configurations**: User-specified training parameters
- **Parameter inheritance**: Configuration parameters flow through training stages
- **Stage-specific tuning**: Each trainer accepts relevant parameters only

Sources: [montreal_forced_aligner/acoustic_modeling/trainer.py:456-514](), [montreal_forced_aligner/acoustic_modeling/trainer.py:192-295]()

---

# Page: Grapheme-to-Phoneme Processing

# Grapheme-to-Phoneme Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [montreal_forced_aligner/g2p/generator.py](montreal_forced_aligner/g2p/generator.py)
- [montreal_forced_aligner/g2p/phonetisaurus_trainer.py](montreal_forced_aligner/g2p/phonetisaurus_trainer.py)
- [montreal_forced_aligner/g2p/trainer.py](montreal_forced_aligner/g2p/trainer.py)
- [tests/test_g2p.py](tests/test_g2p.py)

</details>



This document covers MFA's grapheme-to-phoneme (G2P) processing system, which converts written text (graphemes) into phonetic transcriptions (phones). The G2P system supports both training custom G2P models from pronunciation dictionaries and generating pronunciations for out-of-vocabulary words.

For information about pronunciation dictionaries and phoneme inventories, see [Dictionary Management](#3.3). For details about acoustic model training that may use G2P-generated pronunciations, see [Acoustic Modeling](#4.2).

## Architecture Overview

MFA's G2P system supports two architectures: Pynini (default) and Phonetisaurus (legacy). Both architectures use finite state transducers (FSTs) to model grapheme-to-phoneme mappings but differ in their training methodologies and implementation details.

### G2P Architecture Comparison

```mermaid
graph TB
    subgraph "Pynini Architecture"
        PT["PyniniTrainer"]
        PG["PyniniGenerator"]
        PFST["Pynini FST Model"]
        PT --> PFST
        PFST --> PG
    end
    
    subgraph "Phonetisaurus Architecture"
        PhT["PhonetisaurusTrainer"]
        PhG["PhonetisaurusRewriter"]
        PhFST["Phonetisaurus FST Model"]
        PhT --> PhFST
        PhFST --> PhG
    end
    
    subgraph "Common Base Classes"
        G2PT["G2PTrainer"]
        G2PM["G2PTopLevelMixin"]
        PT -.-> G2PT
        PhT -.-> G2PT
        PG -.-> G2PM
        PhG -.-> G2PM
    end
    
    subgraph "Training Data"
        DICT["MultispeakerDictionaryMixin"]
        WORDS["Word-Pronunciation Pairs"]
        DICT --> WORDS
        WORDS --> PT
        WORDS --> PhT
    end
```

Sources: [montreal_forced_aligner/g2p/trainer.py:658-897](), [montreal_forced_aligner/g2p/phonetisaurus_trainer.py:675-777](), [montreal_forced_aligner/g2p/generator.py:475-566]()

## Training Pipeline

### Pynini Training Workflow

The Pynini training pipeline converts pronunciation dictionaries into FST-based G2P models through several stages:

```mermaid
graph TD
    subgraph "Data Preparation"
        DICT_SETUP["dictionary_setup()"]
        INIT_TRAIN["initialize_training()"]
        GRAPHEMES["Extract Graphemes"]
        PHONES["Extract Phones"]
        DICT_SETUP --> INIT_TRAIN
        INIT_TRAIN --> GRAPHEMES
        INIT_TRAIN --> PHONES
    end
    
    subgraph "FST Construction"
        LEX_COV["_lexicon_covering()"]
        INPUT_FAR["input_far_path"]
        OUTPUT_FAR["output_far_path"]
        CG_FST["cg_path (covering grammar)"]
        GRAPHEMES --> LEX_COV
        PHONES --> LEX_COV
        LEX_COV --> INPUT_FAR
        LEX_COV --> OUTPUT_FAR
        LEX_COV --> CG_FST
    end
    
    subgraph "Alignment Training"
        ALIGN["_alignments()"]
        RANDOM_STARTS["RandomStartWorker"]
        BAUM_WELCH["baumwelchtrain"]
        ALIGN_FST["align_path"]
        INPUT_FAR --> ALIGN
        OUTPUT_FAR --> ALIGN
        CG_FST --> ALIGN
        ALIGN --> RANDOM_STARTS
        RANDOM_STARTS --> BAUM_WELCH
        BAUM_WELCH --> ALIGN_FST
    end
    
    subgraph "Model Generation"
        ENCODE["_encode()"]
        GEN_MODEL["generate_model()"]
        NGRAM_COUNT["ngramcount"]
        NGRAM_MAKE["ngrammake"]
        NGRAM_SHRINK["ngramshrink"]
        FINAL_FST["fst_path"]
        ALIGN_FST --> ENCODE
        ENCODE --> GEN_MODEL
        GEN_MODEL --> NGRAM_COUNT
        NGRAM_COUNT --> NGRAM_MAKE
        NGRAM_MAKE --> NGRAM_SHRINK
        NGRAM_SHRINK --> FINAL_FST
    end
```

Sources: [montreal_forced_aligner/g2p/trainer.py:696-710](), [montreal_forced_aligner/g2p/trainer.py:454-656](), [montreal_forced_aligner/g2p/trainer.py:351-429]()

### Phonetisaurus Training Workflow

The Phonetisaurus trainer uses an expectation-maximization approach with many-to-many alignments:

```mermaid
graph TD
    subgraph "Initialization"
        INIT_ALIGN["initialize_alignments()"]
        ALIGN_INIT_WORKER["AlignmentInitWorker"]
        M2M_SYMBOLS["M2MSymbol creation"]
        INIT_ALIGN --> ALIGN_INIT_WORKER
        ALIGN_INIT_WORKER --> M2M_SYMBOLS
    end
    
    subgraph "EM Training Loop"
        EXPECT["expectation()"]
        MAX["maximization()"]
        EXPECT_WORKER["ExpectationWorker"]
        MAX_WORKER["MaximizationWorker"]
        EXPECT --> EXPECT_WORKER
        MAX --> MAX_WORKER
        EXPECT_WORKER --> MAX
        MAX_WORKER --> EXPECT
    end
    
    subgraph "Model Export"
        TRAIN_NGRAM["train_ngram_model()"]
        NGRAM_COUNT_WORKER["NgramCountWorker"]
        ALIGNMENT_EXPORT["AlignmentExporter"]
        TRAIN_NGRAM --> NGRAM_COUNT_WORKER
        TRAIN_NGRAM --> ALIGNMENT_EXPORT
    end
    
    M2M_SYMBOLS --> EXPECT
    MAX --> TRAIN_NGRAM
```

Sources: [montreal_forced_aligner/g2p/phonetisaurus_trainer.py:779-897](), [montreal_forced_aligner/g2p/phonetisaurus_trainer.py:965-1019](), [montreal_forced_aligner/g2p/phonetisaurus_trainer.py:898-963]()

## Generation Pipeline

### Pronunciation Generation Classes

The generation system provides multiple interfaces for different use cases:

| Class | Purpose | Input Source | Output |
|-------|---------|--------------|--------|
| `PyniniGenerator` | Base generator class | Word list | Pronunciations with scores |
| `PyniniCorpusGenerator` | Corpus-wide generation | Text corpus | Dictionary or per-utterance files |
| `PyniniWordListGenerator` | Word list processing | Text file | Dictionary |
| `PyniniValidator` | Model evaluation | Word list + gold pronunciations | WER/LER metrics |
| `PyniniDictionaryCorpusGenerator` | OOV word generation | Corpus + existing dictionary | OOV pronunciations |

Sources: [montreal_forced_aligner/g2p/generator.py:475-566](), [montreal_forced_aligner/g2p/generator.py:920-1066](), [montreal_forced_aligner/g2p/generator.py:870-918]()

### Rewriter Engine

The core pronunciation generation is handled by rewriter classes that apply FST models to input graphemes:

```mermaid
graph LR
    subgraph "Input Processing"
        WORD["Input Word"]
        CLEAN["clean_up_word()"]
        NORMALIZE["Unicode Normalization"]
        WORD --> CLEAN
        CLEAN --> NORMALIZE
    end
    
    subgraph "FST Application"
        CREATE_FST["create_word_fst()"]
        REWRITE_FUNC["rewrite function"]
        LATTICE["rewrite_lattice()"]
        THRESHOLD["threshold_lattice_to_dfa()"]
        NORMALIZE --> CREATE_FST
        CREATE_FST --> REWRITE_FUNC
        REWRITE_FUNC --> LATTICE
        LATTICE --> THRESHOLD
    end
    
    subgraph "Output Generation"
        PATHS["generate_scored_paths()"]
        PRONUNCIATIONS["Scored Pronunciations"]
        THRESHOLD --> PATHS
        PATHS --> PRONUNCIATIONS
    end
```

Sources: [montreal_forced_aligner/g2p/generator.py:153-237](), [montreal_forced_aligner/g2p/generator.py:61-126](), [montreal_forced_aligner/g2p/generator.py:567-682]()

### Multiprocessing Architecture

For large-scale pronunciation generation, MFA uses multiprocessing with `RewriterWorker` processes:

```mermaid
graph TB
    subgraph "Main Process"
        MAIN["PyniniGenerator.generate_pronunciations()"]
        JOB_QUEUE["job_queue (mp.Queue)"]
        RETURN_QUEUE["return_queue (mp.Queue)"]
        MAIN --> JOB_QUEUE
        RETURN_QUEUE --> MAIN
    end
    
    subgraph "Worker Processes"
        WORKER1["RewriterWorker 1"]
        WORKER2["RewriterWorker 2"]
        WORKERN["RewriterWorker N"]
        REWRITER["Rewriter instance"]
        WORKER1 --> REWRITER
        WORKER2 --> REWRITER
        WORKERN --> REWRITER
    end
    
    JOB_QUEUE --> WORKER1
    JOB_QUEUE --> WORKER2
    JOB_QUEUE --> WORKERN
    WORKER1 --> RETURN_QUEUE
    WORKER2 --> RETURN_QUEUE
    WORKERN --> RETURN_QUEUE
```

Sources: [montreal_forced_aligner/g2p/generator.py:321-374](), [montreal_forced_aligner/g2p/generator.py:617-678]()

## Model Components and File Formats

### Pynini Model Structure

Pynini G2P models contain the following components:

| Component | File | Purpose |
|-----------|------|---------|
| FST Model | `model.fst` | Main grapheme-to-phoneme transducer |
| Phone Symbols | `phones.txt` | Phone symbol table |
| Model Metadata | `meta.yaml` | Training parameters and statistics |

Sources: [montreal_forced_aligner/g2p/trainer.py:828-850](), [montreal_forced_aligner/models.py]()

### Phonetisaurus Model Structure

Phonetisaurus models include additional components for many-to-many alignments:

| Component | File | Purpose |
|-----------|------|---------|
| FST Model | `model.fst` | Main G2P transducer |
| Phone Symbols | `phones.txt` | Phone symbol table |
| Grapheme Symbols | `graphemes.txt` | Grapheme symbol table for many-to-many |
| Alignment Symbols | `alignment.syms` | Many-to-many alignment symbols |

Sources: [montreal_forced_aligner/g2p/phonetisaurus_trainer.py:1112-1200]()

### Training Configuration Parameters

Key training parameters that affect model behavior:

#### Pynini Parameters
- `order`: N-gram model order (default: 8)
- `random_starts`: Number of random initializations (default: 25)
- `num_iterations`: Baum-Welch training iterations (default: 10)
- `smoothing_method`: N-gram smoothing method (default: "kneser_ney")
- `model_size`: Target number of n-grams (default: 1000000)

#### Phonetisaurus Parameters
- `grapheme_order`: Max graphemes per alignment (default: 2)
- `phone_order`: Max phones per alignment (default: 2)
- `insertions`/`deletions`: Allow insertion/deletion operations
- `sequence_separator`: Character for multi-grapheme sequences (default: "|")

Sources: [montreal_forced_aligner/g2p/trainer.py:261-301](), [montreal_forced_aligner/g2p/phonetisaurus_trainer.py:721-768]()

## Evaluation and Validation

### Performance Metrics

The validation system computes two primary metrics:

- **Word Error Rate (WER)**: Percentage of words with no correct pronunciation in top-N hypotheses
- **Letter Error Rate (LER)**: Character-level edit distance between hypothesis and reference

```mermaid
graph TB
    subgraph "Validation Setup"
        GOLD["Gold Pronunciations"]
        VALIDATOR["PyniniValidator"]
        GENERATE["generate_pronunciations()"]
        GOLD --> VALIDATOR
        VALIDATOR --> GENERATE
    end
    
    subgraph "Error Computation"
        COMPUTE["compute_validation_errors()"]
        SCORE_G2P["score_g2p()"]
        EDIT_DIST["Edit Distance Calculation"]
        GENERATE --> COMPUTE
        COMPUTE --> SCORE_G2P
        SCORE_G2P --> EDIT_DIST
    end
    
    subgraph "Results"
        WER["Word Error Rate"]
        LER["Letter Error Rate"]
        CSV["evaluation_csv_path"]
        EDIT_DIST --> WER
        EDIT_DIST --> LER
        EDIT_DIST --> CSV
    end
```

Sources: [montreal_forced_aligner/g2p/generator.py:738-856](), [montreal_forced_aligner/g2p/trainer.py:881-896]()

### Cross-Validation During Training

When `evaluation_mode=True`, the trainer automatically:

1. Splits training data into train/validation sets based on `validation_proportion`
2. Trains model on training set
3. Evaluates on held-out validation set
4. Includes metrics in model metadata

Sources: [montreal_forced_aligner/g2p/trainer.py:758-813](), [montreal_forced_aligner/g2p/trainer.py:878-896]()

---

# Page: Speaker Diarization

# Speaker Diarization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [montreal_forced_aligner/corpus/features.py](montreal_forced_aligner/corpus/features.py)
- [montreal_forced_aligner/corpus/ivector_corpus.py](montreal_forced_aligner/corpus/ivector_corpus.py)
- [montreal_forced_aligner/diarization/multiprocessing.py](montreal_forced_aligner/diarization/multiprocessing.py)
- [montreal_forced_aligner/diarization/speaker_diarizer.py](montreal_forced_aligner/diarization/speaker_diarizer.py)

</details>



Speaker diarization is the process of partitioning audio recordings based on speaker identity, answering the question "who spoke when?". MFA's speaker diarization system supports both speaker classification (assigning utterances to known speakers) and speaker clustering (discovering unknown speakers in audio). For general feature extraction including iVectors and xVectors, see [Feature Processing](#4.1).

## System Overview

The speaker diarization system is built around the `SpeakerDiarizer` class, which supports two main feature extraction approaches:

1. **iVector + PLDA approach**: Traditional Kaldi-based pipeline using Gaussian Mixture Models
2. **xVector approach**: Modern neural network embeddings via SpeechBrain models

```mermaid
graph TB
    subgraph "Input Processing"
        Audio["Audio Files"]
        Text["Text Transcriptions"]
    end
    
    subgraph "Feature Extraction"
        IV["iVector Extraction"]
        XV["xVector Extraction"] 
        VAD["Voice Activity Detection"]
    end
    
    subgraph "Modeling"
        PLDA["PLDA Training"]
        SB["SpeechBrain Models"]
    end
    
    subgraph "Speaker Assignment"
        CLASSIFY["Speaker Classification"]
        CLUSTER["Speaker Clustering"]
    end
    
    subgraph "Output"
        LABELS["Speaker Labels"]
        EVAL["Evaluation Metrics"]
        VIZ["Cluster Visualization"]
    end
    
    Audio --> IV
    Audio --> XV
    Audio --> VAD
    Text --> IV
    
    IV --> PLDA
    XV --> SB
    
    PLDA --> CLASSIFY
    PLDA --> CLUSTER
    SB --> CLASSIFY
    SB --> CLUSTER
    
    CLASSIFY --> LABELS
    CLUSTER --> LABELS
    LABELS --> EVAL
    LABELS --> VIZ
```

**Speaker Diarization Workflow**

Sources: [montreal_forced_aligner/diarization/speaker_diarizer.py:86-171]()

## Core Components

The speaker diarization system consists of several key classes and mixins:

```mermaid
graph TB
    subgraph "Main Classes"
        SD["SpeakerDiarizer"]
        ICM["IvectorCorpusMixin"]
        ACM["AcousticCorpusMixin"]
    end
    
    subgraph "Configuration Mixins"
        FCM["FeatureConfigMixin"]
        VCM["VadConfigMixin"] 
        IVCM["IvectorConfigMixin"]
    end
    
    subgraph "Multiprocessing Functions"
        PCF["PldaClassificationFunction"]
        SCF["SpeechbrainClassificationFunction"]
        SEF["SpeechbrainEmbeddingFunction"]
        EIF["ExtractIvectorsFunction"]
    end
    
    subgraph "Clustering"
        CM["cluster_matrix"]
        VC["visualize_clusters"]
    end
    
    SD --> ICM
    ICM --> ACM
    ACM --> FCM
    FCM --> VCM
    VCM --> IVCM
    
    SD --> PCF
    SD --> SCF
    SD --> SEF
    SD --> EIF
    SD --> CM
    SD --> VC
```

**Core Class Relationships**

Sources: [montreal_forced_aligner/diarization/speaker_diarizer.py:86](), [montreal_forced_aligner/corpus/ivector_corpus.py:53](), [montreal_forced_aligner/corpus/features.py:551]()

## Feature Extraction Approaches

### iVector + PLDA Pipeline

The traditional approach uses iVectors (identity vectors) combined with Probabilistic Linear Discriminant Analysis (PLDA):

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| **iVector Extraction** | Extract fixed-dimension speaker representations | `ExtractIvectorsFunction`, `IvectorExtractor` |
| **PLDA Training** | Model speaker and channel variability | `Plda`, `PldaEstimator`, `PldaStats` |
| **Classification** | Assign utterances to speakers using PLDA scores | `PldaClassificationFunction`, `PldaScorer` |

The iVector pipeline requires a pre-trained Universal Background Model (UBM) and iVector extractor model. Features are normalized using cepstral mean and variance normalization (CMVN).

Sources: [montreal_forced_aligner/corpus/ivector_corpus.py:285-314](), [montreal_forced_aligner/corpus/ivector_corpus.py:196-283]()

### xVector + SpeechBrain Pipeline  

The modern approach uses deep neural network embeddings from SpeechBrain:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **xVector Extraction** | Extract neural network speaker embeddings | `SpeechbrainEmbeddingFunction` |
| **Classification** | Direct speaker recognition using pretrained models | `SpeechbrainClassificationFunction` |
| **Models** | Pretrained ECAPA-TDNN models from VoxCeleb | `EncoderClassifier`, `SpeakerRecognition` |

The xVector approach leverages the `speechbrain/spkrec-ecapa-voxceleb` model for both feature extraction and speaker recognition.

Sources: [montreal_forced_aligner/diarization/multiprocessing.py:669-748](), [montreal_forced_aligner/diarization/multiprocessing.py:610-667]()

## Processing Modes

### Classification Mode

In classification mode (`cluster=False`), utterances are assigned to existing speaker models:

```python
# Key parameters for classification
ivector_extractor_path: str  # Path to iVector model or "speechbrain"
score_threshold: float       # Minimum confidence for speaker assignment
evaluation_mode: bool        # Enable evaluation against ground truth
```

The classification process:
1. Extract features (iVectors or xVectors) for each utterance
2. Compare against existing speaker models using PLDA or cosine similarity
3. Assign utterance to best-matching speaker above threshold
4. Utterances below threshold assigned to "MFA_UNKNOWN" speaker

Sources: [montreal_forced_aligner/diarization/speaker_diarizer.py:307-401]()

### Clustering Mode

In clustering mode (`cluster=True`), speakers are discovered automatically using unsupervised clustering:

```mermaid
graph LR
    subgraph "Feature Matrix"
        FM["N utterances × D dimensions"]
    end
    
    subgraph "Distance Metrics"
        COS["Cosine Distance"]
        EUC["Euclidean Distance"] 
        PLDA_D["PLDA Distance"]
    end
    
    subgraph "Clustering Algorithms"
        HDBSCAN["HDBSCAN"]
        DBSCAN["DBSCAN"]
        AGG["Agglomerative"]
        SPECTRAL["Spectral"]
        KMEANS["K-Means"]
        MFA_ALG["MFA Algorithm"]
    end
    
    subgraph "Output"
        LABELS["Cluster Labels"]
        METRICS["Evaluation Metrics"]
    end
    
    FM --> COS
    FM --> EUC
    FM --> PLDA_D
    
    COS --> HDBSCAN
    COS --> DBSCAN
    EUC --> AGG
    PLDA_D --> SPECTRAL
    COS --> KMEANS
    PLDA_D --> MFA_ALG
    
    HDBSCAN --> LABELS
    DBSCAN --> LABELS
    AGG --> LABELS
    SPECTRAL --> LABELS
    KMEANS --> LABELS
    MFA_ALG --> LABELS
    
    LABELS --> METRICS
```

**Clustering Pipeline**

Sources: [montreal_forced_aligner/diarization/multiprocessing.py:245-465](), [montreal_forced_aligner/diarization/speaker_diarizer.py:1074-1204]()

## Clustering Algorithms

The system supports multiple clustering algorithms via the `cluster_matrix` function:

| Algorithm | Parameters | Use Case |
|-----------|------------|----------|
| **HDBSCAN** | `min_cluster_size`, `distance_threshold` | Density-based, handles noise well |
| **DBSCAN** | `min_samples`, `eps` | Traditional density-based clustering |
| **Agglomerative** | `n_clusters`, `linkage`, `distance_threshold` | Hierarchical clustering |
| **Spectral** | `n_clusters`, `affinity` | Graph-based clustering |
| **K-Means** | `n_clusters` | Partition-based clustering |
| **MFA** | `max_iterations`, `min_cluster_size` | Iterative refinement with PLDA |

The MFA algorithm is a custom iterative approach that alternates between:
1. PLDA-based speaker classification
2. Speaker vector recomputation  
3. Large cluster breakup using sub-clustering

Sources: [montreal_forced_aligner/diarization/multiprocessing.py:245-465](), [montreal_forced_aligner/diarization/speaker_diarizer.py:992-1041]()

## PLDA Modeling

Probabilistic Linear Discriminant Analysis (PLDA) models both speaker and channel variability:

```mermaid
graph TB
    subgraph "PLDA Training Process"
        STATS["PldaStats Collection"]
        EST["PldaEstimator"]
        MODEL["Plda Model"]
    end
    
    subgraph "Input Data"
        SPKIV["Speaker iVectors"]
        UTTIV["Utterance iVectors"]
    end
    
    subgraph "Processing Steps"
        NORM["ivector_normalize_length"]
        MEAN["ivector_subtract_mean"]
        ADAPT["PldaUnsupervisedAdaptor"]
    end
    
    subgraph "Output"
        SCORES["PLDA Scores"]
        TRANSFORM["PLDA Transforms"]
    end
    
    SPKIV --> STATS
    UTTIV --> STATS
    STATS --> EST
    EST --> MODEL
    
    MODEL --> NORM
    NORM --> MEAN
    MEAN --> ADAPT
    
    ADAPT --> SCORES
    ADAPT --> TRANSFORM
```

**PLDA Training and Application**

Key PLDA operations:
- `PldaStats.AddSamples()`: Accumulate statistics from speaker iVectors
- `PldaEstimator.Estimate()`: Train PLDA model from accumulated stats
- `Plda.log_likelihood()`: Compute speaker similarity scores
- `Plda.transform_ivector()`: Apply PLDA transformation to utterance vectors

Sources: [montreal_forced_aligner/corpus/ivector_corpus.py:196-283](), [montreal_forced_aligner/corpus/ivector_corpus.py:123-139]()

## Evaluation and Visualization

The system provides comprehensive evaluation metrics for both classification and clustering:

### Classification Metrics
- **Precision**: Fraction of retrieved speakers that are relevant
- **Recall**: Fraction of relevant speakers that are retrieved  
- **F1 Score**: Harmonic mean of precision and recall

### Clustering Metrics
- **Adjusted Rand Index**: Similarity between clusterings, adjusted for chance
- **Normalized Mutual Information**: Information theoretic similarity measure
- **Adjusted Mutual Information**: NMI adjusted for chance agreement
- **Homogeneity**: Each cluster contains only members of a single class
- **Completeness**: All members of a given class are assigned to the same cluster
- **V-measure**: Harmonic mean of homogeneity and completeness
- **Fowlkes-Mallows Score**: Geometric mean of precision and recall

Sources: [montreal_forced_aligner/diarization/speaker_diarizer.py:427-487](), [montreal_forced_aligner/diarization/speaker_diarizer.py:489-548]()

### Visualization

The system supports 2D visualization of speaker embeddings using manifold learning:

```python
# Supported manifold algorithms
ManifoldAlgorithm.tsne      # t-SNE (default)
ManifoldAlgorithm.mds       # Multi-dimensional scaling  
ManifoldAlgorithm.spectral  # Spectral embedding
ManifoldAlgorithm.isomap    # Isomap embedding
```

Visualization combines dimensionality reduction with clustering results to show speaker separability in 2D space.

Sources: [montreal_forced_aligner/diarization/multiprocessing.py:113-171](), [montreal_forced_aligner/diarization/speaker_diarizer.py:560-617]()

## Configuration Options

Key configuration parameters for speaker diarization:

| Parameter | Type | Description |
|-----------|------|-------------|
| `ivector_extractor_path` | `str` | Path to iVector model or "speechbrain" |
| `expected_num_speakers` | `int` | Expected number of speakers (for some algorithms) |
| `cluster` | `bool` | Enable clustering mode vs classification |
| `evaluation_mode` | `bool` | Enable evaluation against ground truth |
| `metric` | `DistanceMetric` | Distance metric: cosine, euclidean, plda |
| `cluster_type` | `ClusterType` | Clustering algorithm to use |
| `distance_threshold` | `float` | Distance threshold for clustering |
| `min_cluster_size` | `int` | Minimum utterances per cluster |
| `max_iterations` | `int` | Maximum iterations for MFA algorithm |

Sources: [montreal_forced_aligner/diarization/speaker_diarizer.py:111-171](), [montreal_forced_aligner/data.py:42-56]()

---

# Page: Data Formats and I/O

# Data Formats and I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/librispeech_textgrid.png](docs/source/_static/librispeech_textgrid.png)
- [docs/source/_static/multiple_speakers_output_textgrid.png](docs/source/_static/multiple_speakers_output_textgrid.png)
- [docs/source/_static/multiple_speakers_textgrid.png](docs/source/_static/multiple_speakers_textgrid.png)
- [montreal_forced_aligner/textgrid.py](montreal_forced_aligner/textgrid.py)

</details>



This page provides an overview of the data formats and input/output operations supported by the Montreal Forced Aligner. It covers the core I/O infrastructure, supported file formats, and data conversion processes that enable MFA to work with various speech and text data sources.

For detailed information about TextGrid creation and manipulation, see [TextGrid Processing](#5.1). For comprehensive format specifications and export options, see [Input and Output Formats](#5.2).

## Supported Data Formats

MFA supports multiple input and output formats to accommodate different workflows and integration requirements. The primary I/O operations are handled through a centralized system that converts between internal database representations and external file formats.

### Input Formats

The system accepts several input formats for audio and text data:

- **Audio Files**: Various formats supported through underlying audio processing libraries
- **Text Transcriptions**: Plain text files with utterance transcriptions
- **TextGrid Files**: Praat-compatible TextGrid files for importing existing alignments
- **Dictionary Files**: Pronunciation dictionaries in various formats

### Output Formats

MFA can export alignment results in multiple formats:

- **TextGrid**: Both short and long Praat-compatible formats
- **JSON**: Structured data format for programmatic access
- **CSV**: Tabular format for analysis and visualization
- **CTM**: Conversation Time Mark format for compatibility with other tools

## Core I/O Architecture

The I/O system is built around a modular architecture that separates format-specific handling from core data processing.

### Primary I/O Components

```mermaid
graph TB
    subgraph "Core I/O System"
        TextgridClass["Textgrid"]
        ExportFunc["export_textgrid()"]
        ConstructFunc["construct_textgrid_output()"]
        ParseFunc["parse_aligned_textgrid()"]
    end
    
    subgraph "Database Layer"
        PhoneInterval["PhoneInterval"]
        WordInterval["WordInterval"]
        Utterance["Utterance"]
        Speaker["Speaker"]
    end
    
    subgraph "Output Formats"
        TextgridOut["TextGrid Files"]
        JSONOut["JSON Files"]
        CSVOut["CSV Files"]
        CTMOut["CTM Files"]
    end
    
    subgraph "Input Sources"
        AudioFiles["Audio Files"]
        TextFiles["Text Files"]
        DictFiles["Dictionary Files"]
        TextgridIn["TextGrid Files"]
    end
    
    Database["SQLAlchemy Database"] --> ConstructFunc
    ConstructFunc --> ExportFunc
    ExportFunc --> TextgridOut
    ExportFunc --> JSONOut
    ExportFunc --> CSVOut
    
    TextgridIn --> ParseFunc
    ParseFunc --> Database
    
    TextgridClass --> ExportFunc
    
    PhoneInterval --> ConstructFunc
    WordInterval --> ConstructFunc
    Utterance --> ConstructFunc
    Speaker --> ConstructFunc
```

Sources: [montreal_forced_aligner/textgrid.py:1-573]()

### Data Conversion Pipeline

The system follows a consistent pipeline for converting between internal representations and external formats:

```mermaid
graph LR
    subgraph "Input Processing"
        RawInput["Raw Input Files"]
        ParseInput["Format Parsers"]
        ValidateInput["Data Validation"]
    end
    
    subgraph "Internal Representation"
        Database["Database Tables"]
        PhoneData["Phone Intervals"]
        WordData["Word Intervals"]
        UtteranceData["Utterance Data"]
    end
    
    subgraph "Output Generation"
        QueryDB["Database Queries"]
        FormatData["Data Formatting"]
        WriteOutput["File Writers"]
    end
    
    RawInput --> ParseInput
    ParseInput --> ValidateInput
    ValidateInput --> Database
    
    Database --> PhoneData
    Database --> WordData
    Database --> UtteranceData
    
    PhoneData --> QueryDB
    WordData --> QueryDB
    UtteranceData --> QueryDB
    
    QueryDB --> FormatData
    FormatData --> WriteOutput
```

Sources: [montreal_forced_aligner/textgrid.py:279-424]()

## TextGrid Processing System

The `Textgrid` class extends the praatio library's functionality to provide enhanced I/O capabilities with format-specific optimizations.

### Core TextGrid Operations

| Operation | Function | Purpose |
|-----------|----------|---------|
| Export | `export_textgrid()` | Convert alignment data to TextGrid format |
| Parse | `parse_aligned_textgrid()` | Read existing TextGrid files |
| Construct | `construct_textgrid_output()` | Build TextGrid from database |
| Path Building | `construct_output_path()` | Generate output file paths |

### TextGrid Export Formats

The system supports multiple TextGrid variants through the `TextgridFormats` enumeration:

- **SHORT_TEXTGRID**: Compact Praat format
- **LONG_TEXTGRID**: Verbose Praat format  
- **JSON**: Structured JSON representation
- **TEXTGRID_JSON**: JSON variant with TextGrid-specific structure

Sources: [montreal_forced_aligner/textgrid.py:50-162](), [montreal_forced_aligner/data.py:22-28]()

## CTM Format Support

The Conversation Time Mark (CTM) format is supported for compatibility with other speech processing tools. CTM files contain time-aligned phone or word information.

### CTM Processing

```mermaid
graph TB
    subgraph "CTM Input Processing"
        CTMLine["CTM Line"]
        ProcessLine["process_ctm_line()"]
        CTMInterval["CtmInterval"]
    end
    
    subgraph "CTM Format Structure"
        UttID["Utterance ID"]
        Channel["Channel Number"]
        StartTime["Start Time"]
        Duration["Duration"]
        PhoneID["Phone ID"]
        Confidence["Confidence Score"]
    end
    
    CTMLine --> ProcessLine
    ProcessLine --> CTMInterval
    
    UttID --> ProcessLine
    Channel --> ProcessLine
    StartTime --> ProcessLine
    Duration --> ProcessLine
    PhoneID --> ProcessLine
    Confidence --> ProcessLine
```

The `process_ctm_line()` function parses CTM format lines with the structure:
```
utt_id channel_num start_time phone_dur phone_id [confidence]
```

Sources: [montreal_forced_aligner/textgrid.py:164-199]()

## Database Integration

The I/O system integrates tightly with MFA's SQLAlchemy-based database schema to provide efficient data access and conversion.

### Database Query Patterns

The `construct_textgrid_output()` function demonstrates the typical query pattern for extracting alignment data:

```mermaid
graph TD
    subgraph "Database Queries"
        PhoneQuery["Phone Interval Query"]
        WordQuery["Word Interval Query"]
        UtteranceQuery["Utterance Query"]
    end
    
    subgraph "Query Components"
        Session["SQLAlchemy Session"]
        JoinTables["Table Joins"]
        FilterWorkflow["Workflow Filtering"]
        OrderResults["Result Ordering"]
    end
    
    subgraph "Data Processing"
        BatchFiles["File Batching"]
        ProcessData["Data Processing"]
        ExportFormat["Format Export"]
    end
    
    Session --> PhoneQuery
    Session --> WordQuery
    Session --> UtteranceQuery
    
    JoinTables --> PhoneQuery
    JoinTables --> WordQuery
    JoinTables --> UtteranceQuery
    
    FilterWorkflow --> PhoneQuery
    FilterWorkflow --> WordQuery
    FilterWorkflow --> UtteranceQuery
    
    PhoneQuery --> BatchFiles
    WordQuery --> BatchFiles
    UtteranceQuery --> BatchFiles
    
    BatchFiles --> ProcessData
    ProcessData --> ExportFormat
```

Sources: [montreal_forced_aligner/textgrid.py:290-333]()

## Format-Specific Writers

Each output format has specialized writing logic to handle format-specific requirements and optimizations.

### Export Format Selection

The `export_textgrid()` function uses conditional logic to route data to the appropriate format writer:

| Format | Extension | Handler |
|--------|-----------|---------|
| CSV | `.csv` | CSV writer with DictWriter |
| JSON | `.json` | JSON serializer with UTF-8 support |
| TextGrid | `.TextGrid` | Custom TextGrid formatter |
| LAB | `.lab` | Label file format |

### Multi-Speaker Support

The system handles multi-speaker scenarios by:
- Creating separate tiers per speaker
- Using naming convention: `{speaker} - {annotation_type}`
- Maintaining speaker-specific data structures
- Supporting speaker-specific cleanup and processing

Sources: [montreal_forced_aligner/textgrid.py:463-573](), [montreal_forced_aligner/textgrid.py:426-461]()

## Error Handling and Validation

The I/O system includes comprehensive error handling for file operations and data validation.

### Error Management

The `output_textgrid_writing_errors()` function centralizes error reporting:
- Logs export errors to `output_errors.txt`
- Provides detailed error context
- Supports continued processing despite individual file failures

### Path Construction and Validation

The `construct_output_path()` function ensures:
- Proper file extension assignment
- Directory creation
- Conflict resolution (e.g., `_aligned` suffix)
- Cross-platform path handling

Sources: [montreal_forced_aligner/textgrid.py:202-226](), [montreal_forced_aligner/textgrid.py:426-461]()

---

# Page: TextGrid Processing

# TextGrid Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [montreal_forced_aligner/textgrid.py](montreal_forced_aligner/textgrid.py)
- [tests/data/textgrid/multilingual_ipa.TextGrid](tests/data/textgrid/multilingual_ipa.TextGrid)

</details>



This document covers MFA's TextGrid processing system, which handles the creation, manipulation, and export of time-aligned speech annotations. TextGrid files are the primary output format for forced alignment results and are compatible with Praat, a widely-used speech analysis tool.

For information about input file formats and corpus preparation, see [Input and Output Formats](#5.2). For details about the alignment process that generates the data exported to TextGrids, see [Alignment and Transcription](#3.5).

## Overview

The TextGrid processing system converts alignment results stored in MFA's database into various output formats, with TextGrid being the most common. The system handles multi-speaker scenarios, different annotation tiers (words, phones, utterances), and supports multiple export formats including Praat-compatible TextGrids, JSON, and CSV.

## TextGrid Export Workflow

```mermaid
graph TD
    subgraph "Database Layer"
        DB[("MFA Database")]
        PI["PhoneInterval table"]
        WI["WordInterval table"]
        UT["Utterance table"]
        SP["Speaker table"]
    end
    
    subgraph "Processing Layer"
        CTF["construct_textgrid_output()"]
        PCD["process_ctm_line()"]
        ETG["export_textgrid()"]
        COP["construct_output_path()"]
    end
    
    subgraph "Output Formats"
        SRTG["Short TextGrid"]
        LGTG["Long TextGrid"] 
        JSON["JSON format"]
        CSV["CSV format"]
    end
    
    subgraph "External Integration"
        PRAAT["Praat Software"]
        TGIO["praatio library"]
    end
    
    DB --> PI
    DB --> WI
    DB --> UT
    DB --> SP
    
    PI --> CTF
    WI --> CTF
    UT --> CTF
    SP --> CTF
    
    CTF --> ETG
    PCD --> ETG
    ETG --> COP
    
    COP --> SRTG
    COP --> LGTG
    COP --> JSON
    COP --> CSV
    
    SRTG --> PRAAT
    LGTG --> PRAAT
    ETG --> TGIO
```

Sources: [montreal_forced_aligner/textgrid.py:279-423]()

## Core TextGrid Classes and Functions

### Textgrid Class

The `Textgrid` class extends praatio's TextGrid implementation with custom save functionality supporting multiple output formats:

```mermaid
classDiagram
    class Textgrid {
        +minTimestamp: float
        +maxTimestamp: float
        +_tierDict: dict
        +save(fn, format, includeBlankSpaces, ...)
        +addTier(tier)
        +getTier(name)
    }
    
    class IntervalTier {
        +tierType: str
        +_entries: list
        +insertEntry(interval, collisionMode)
    }
    
    class CtmInterval {
        +begin: float
        +end: float
        +label: str
        +confidence: float
        +to_tg_interval()
    }
    
    class Interval {
        +start: float
        +end: float
        +label: str
    }
    
    Textgrid "1" -- "*" IntervalTier : contains
    IntervalTier "1" -- "*" Interval : contains
    CtmInterval --> Interval : converts_to
```

Sources: [montreal_forced_aligner/textgrid.py:50-162]()

### Key Processing Functions

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `construct_textgrid_output` | Main export orchestrator | Database session, file batch | Generator of output paths |
| `export_textgrid` | Format-specific export | Speaker data, output path | TextGrid/JSON/CSV file |
| `process_ctm_line` | CTM format parser | CTM line string | CtmInterval object |
| `parse_aligned_textgrid` | TextGrid parser | TextGrid file path | Speaker interval data |
| `construct_output_path` | Path constructor | File details, output directory | Output file path |

Sources: [montreal_forced_aligner/textgrid.py:164-573]()

## Database Integration and Query Processing

The TextGrid export system queries the MFA database to retrieve alignment intervals:

```mermaid
graph LR
    subgraph "Database Queries"
        PIQ["phone_interval_query"]
        WIQ["word_interval_query"]
        UTQ["utterance_query"]
    end
    
    subgraph "Data Processing"
        PPD["process_phone_data()"]
        PWD["process_word_data()"]
        PUD["process_utterance_data()"]
    end
    
    subgraph "Output Structure"
        SD["speaker_data dict"]
        PH["phones list"]
        WD["words list"]
        UT["utterances list"]
    end
    
    PIQ --> PPD
    WIQ --> PWD
    UTQ --> PUD
    
    PPD --> SD
    PWD --> SD
    PUD --> SD
    
    SD --> PH
    SD --> WD
    SD --> UT
```

The system processes intervals in batches by file, executing SQL queries that join across multiple tables:

- **Phone intervals**: `PhoneInterval` → `Phone` → `Utterance` → `Speaker`
- **Word intervals**: `WordInterval` → `Word` → `Utterance` → `Speaker`  
- **Utterances**: `Utterance` → `Speaker`

Sources: [montreal_forced_aligner/textgrid.py:290-333](), [montreal_forced_aligner/textgrid.py:341-413]()

## Multi-Speaker TextGrid Structure

MFA supports multi-speaker scenarios by creating separate tiers for each speaker and annotation type:

```mermaid
graph TB
    subgraph "Single Speaker"
        S1["File: recording.wav"]
        S1W["words tier"]
        S1P["phones tier"]
        S1U["utterances tier"]
    end
    
    subgraph "Multi-Speaker"
        MS["File: meeting.wav"]
        MS1W["speaker1 - words"]
        MS1P["speaker1 - phones"]
        MS2W["speaker2 - words"]
        MS2P["speaker2 - phones"]
    end
    
    S1 --> S1W
    S1 --> S1P
    S1 --> S1U
    
    MS --> MS1W
    MS --> MS1P
    MS --> MS2W
    MS --> MS2P
```

Tier naming follows the pattern:
- Single speaker: `"words"`, `"phones"`, `"utterances"`
- Multi-speaker: `"{speaker_name} - words"`, `"{speaker_name} - phones"`

Sources: [montreal_forced_aligner/textgrid.py:516-543]()

## Supported Output Formats

### TextGrid Formats

| Format | Description | Use Case |
|--------|-------------|----------|
| `SHORT_TEXTGRID` | Compact Praat format | Default, smaller files |
| `LONG_TEXTGRID` | Verbose Praat format | Human-readable, debugging |
| `JSON` | JSON representation | Web applications, APIs |
| `CSV` | Comma-separated values | Spreadsheet analysis |

### Format-Specific Processing

```mermaid
graph TD
    subgraph "Format Decision"
        FD["output_format parameter"]
    end
    
    subgraph "TextGrid Formats"
        ST["Short TextGrid"]
        LT["Long TextGrid"]
        TG["Textgrid.save()"]
    end
    
    subgraph "Alternative Formats"
        JS["JSON export"]
        CS["CSV export"]
    end
    
    subgraph "Common Processing"
        IBE["includeBlankSpaces"]
        MIL["minimumIntervalLength"]
        RM["reportingMode"]
    end
    
    FD --> ST
    FD --> LT
    FD --> JS
    FD --> CS
    
    ST --> TG
    LT --> TG
    
    TG --> IBE
    TG --> MIL
    TG --> RM
```

Sources: [montreal_forced_aligner/textgrid.py:488-572]()

## CTM Processing

The system can process Conversation Time Marked (CTM) format data, commonly used in speech recognition:

CTM format: `utt_id channel_num start_time phone_dur phone_id [confidence]`

```mermaid
graph LR
    subgraph "CTM Input"
        CTM["CTM line string"]
        UID["utterance_id"]
        ST["start_time"]
        DUR["duration"]
        PID["phone_id"]
        CONF["confidence"]
    end
    
    subgraph "Processing"
        PCL["process_ctm_line()"]
        RPM["reversed_phone_mapping"]
    end
    
    subgraph "Output"
        CI["CtmInterval"]
        BEGIN["begin time"]
        END["end time"]
        LABEL["phone label"]
    end
    
    CTM --> PCL
    RPM --> PCL
    UID --> PCL
    ST --> PCL
    DUR --> PCL
    PID --> PCL
    CONF --> PCL
    
    PCL --> CI
    CI --> BEGIN
    CI --> END
    CI --> LABEL
```

Sources: [montreal_forced_aligner/textgrid.py:164-199]()

## TextGrid Parsing and Validation

MFA can parse existing TextGrid files to extract alignment data:

```mermaid
graph TD
    subgraph "Input Processing"
        TGF["TextGrid file"]
        PAT["parse_aligned_textgrid()"]
        TPP["phone_tier_pattern regex"]
    end
    
    subgraph "Tier Identification"
        TN["tier names"]
        PT["phone tiers"]
        SN["speaker names"]
    end
    
    subgraph "Output Data"
        SD["speaker_data dict"]
        CIL["CtmInterval list"]
    end
    
    TGF --> PAT
    PAT --> TPP
    TPP --> TN
    TN --> PT
    PT --> SN
    SN --> SD
    SD --> CIL
```

The parser identifies phone tiers using the pattern `r"(.*) ?- ?phones"` and extracts speaker names accordingly.

Sources: [montreal_forced_aligner/textgrid.py:228-276]()

## Error Handling and Cleanup

The system includes robust error handling for TextGrid export operations:

- **Alignment export errors**: Captured and logged to `output_errors.txt`
- **TextGrid cleanup**: Optional removal of silence intervals and clitic merging
- **Duration fixing**: Automatic correction of rounding issues at file boundaries
- **Blank space handling**: Insertion of empty intervals for Praat compatibility

Key cleanup features:
- `cleanup_textgrids`: Removes silence intervals
- `clitic_marker`: Merges adjacent words with clitic markers
- Frame shift compensation for rounding errors

Sources: [montreal_forced_aligner/textgrid.py:202-226](), [montreal_forced_aligner/textgrid.py:314-365](), [montreal_forced_aligner/textgrid.py:495-496](), [montreal_forced_aligner/textgrid.py:548-551]()

---

# Page: Input and Output Formats

# Input and Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/librispeech_textgrid.png](docs/source/_static/librispeech_textgrid.png)
- [docs/source/_static/multiple_speakers_output_textgrid.png](docs/source/_static/multiple_speakers_output_textgrid.png)
- [docs/source/_static/multiple_speakers_textgrid.png](docs/source/_static/multiple_speakers_textgrid.png)
- [docs/source/changelog/changelog_2.2.rst](docs/source/changelog/changelog_2.2.rst)
- [montreal_forced_aligner/command_line/mfa.py](montreal_forced_aligner/command_line/mfa.py)
- [montreal_forced_aligner/data.py](montreal_forced_aligner/data.py)
- [montreal_forced_aligner/exceptions.py](montreal_forced_aligner/exceptions.py)
- [montreal_forced_aligner/utils.py](montreal_forced_aligner/utils.py)
- [tests/test_commandline_align.py](tests/test_commandline_align.py)

</details>



This document covers the various audio and text file formats that MFA can read as input and produce as output. It details the supported format types, how format detection works, and how to control output formats through command-line options.

For information about TextGrid processing specifically, see [TextGrid Processing](#5.1). For details about corpus management and file organization, see [Corpus Management](#3.2).

## Supported Input Formats

### Audio Formats

MFA supports multiple audio file formats through different processing pathways:

```mermaid
graph TD
    input["Audio Input Files"]
    
    wav["WAV Files"]
    flac["FLAC Files"] 
    mp3["MP3 Files"]
    opus["OPUS Files"]
    other["Other Formats"]
    
    soundfile_type["SoundFileType Detection"]
    wav_direct["SoundFileType.WAV"]
    sox_convert["SoundFileType.SOX"]
    
    input --> wav
    input --> flac
    input --> mp3
    input --> opus
    input --> other
    
    wav --> soundfile_type
    flac --> soundfile_type
    mp3 --> soundfile_type
    opus --> soundfile_type
    other --> soundfile_type
    
    soundfile_type --> wav_direct
    soundfile_type --> sox_convert
    
    wav_direct --> processing["Direct Processing"]
    sox_convert --> preprocessing["SoX Preprocessing"]
    preprocessing --> processing
```

The system uses the `SoundFileType` enum to categorize audio files:

- **`SoundFileType.WAV`**: Files that can be read directly as WAV format
- **`SoundFileType.SOX`**: Files requiring SoX preprocessing before processing
- **`SoundFileType.NONE`**: No audio file present

Sources: [montreal_forced_aligner/data.py:316-322](), [tests/test_commandline_align.py:577-616](), [tests/test_commandline_align.py:618-657]()

### Text Formats

MFA supports several text file formats for transcriptions and annotations:

```mermaid
graph TD
    text_input["Text Input Files"]
    
    lab["LAB Files"]
    tg_long["Long TextGrid"]
    tg_short["Short TextGrid"] 
    json_in["JSON Files"]
    
    textfile_type["TextFileType Detection"]
    
    lab_type["TextFileType.LAB"]
    tg_long_type["TextFileType.TEXTGRID"]
    tg_short_type["TextFileType.SHORT_TEXTGRID"]
    json_type["TextFileType.JSON"]
    none_type["TextFileType.NONE"]
    
    text_input --> lab
    text_input --> tg_long
    text_input --> tg_short
    text_input --> json_in
    
    lab --> textfile_type
    tg_long --> textfile_type
    tg_short --> textfile_type
    json_in --> textfile_type
    
    textfile_type --> lab_type
    textfile_type --> tg_long_type
    textfile_type --> tg_short_type
    textfile_type --> json_type
    textfile_type --> none_type
```

The `TextFileType` enum defines the supported text formats:

- **`TextFileType.LAB`**: Plain text transcription files
- **`TextFileType.TEXTGRID`**: Praat's long TextGrid format  
- **`TextFileType.SHORT_TEXTGRID`**: Praat's short TextGrid format
- **`TextFileType.JSON`**: JSON format for structured data
- **`TextFileType.NONE`**: No text file present

Sources: [montreal_forced_aligner/data.py:287-299](), [tests/test_commandline_align.py:11-78](), [tests/test_commandline_align.py:80-149]()

## Output Formats

### TextGrid Output Options

MFA can produce TextGrid output in different formats controlled by command-line options:

| Format Option | Description | Use Case |
|---------------|-------------|----------|
| `textgrid` | Standard long TextGrid format | Default output for Praat compatibility |
| `short_textgrid` | Compressed short TextGrid format | Smaller file size |
| `json` | JSON representation of alignment | Programmatic processing |

```mermaid
graph LR
    alignment["Alignment Results"]
    
    format_option["--output_format"]
    
    tg_output["TextGrid Files"]
    json_output["JSON Files"]
    stdout_output["STDOUT Output"]
    
    alignment --> format_option
    
    format_option --> tg_output
    format_option --> json_output
    format_option --> stdout_output
    
    tg_output --> files["speaker/file.TextGrid"]
    json_output --> json_files["speaker/file.json"]
    stdout_output --> console["JSON to console"]
```

Sources: [tests/test_commandline_align.py:60-77](), [tests/test_commandline_align.py:131-148](), [tests/test_commandline_align.py:316-331]()

### Dataset Type Classification

The system categorizes loaded data using the `DatasetType` enum:

```mermaid
graph TD
    corpus_data["Corpus Data"]
    
    has_audio{"Has Audio Files?"}
    has_dict{"Has Dictionary?"}
    
    acoustic_corpus["DatasetType.ACOUSTIC_CORPUS"]
    text_corpus["DatasetType.TEXT_CORPUS"] 
    acoustic_with_dict["DatasetType.ACOUSTIC_CORPUS_WITH_DICTIONARY"]
    text_with_dict["DatasetType.TEXT_CORPUS_WITH_DICTIONARY"]
    dict_only["DatasetType.DICTIONARY"]
    none_type["DatasetType.NONE"]
    
    corpus_data --> has_audio
    
    has_audio -->|Yes| has_dict
    has_audio -->|No| text_corpus
    
    has_dict -->|Yes| acoustic_with_dict
    has_dict -->|No| acoustic_corpus
    
    text_corpus --> has_dict
    has_dict -->|Yes| text_with_dict
    has_dict -->|No| text_corpus
```

Sources: [montreal_forced_aligner/data.py:301-314](), [montreal_forced_aligner/utils.py:72-114]()

## Format Detection and Processing

### Audio Format Detection Pipeline

The system determines how to process audio files based on their format:

```mermaid
graph TD
    audio_file["Audio File Input"]
    
    extension_check["File Extension Check"]
    soundfile_test["SoundFile Compatibility Test"]
    
    direct_wav["Direct WAV Processing"]
    sox_preprocessing["SoX Preprocessing Required"]
    
    pysoundfile["PySoundFile Loading"]
    sox_convert["SoX Format Conversion"]
    
    feature_extraction["Feature Extraction"]
    
    audio_file --> extension_check
    extension_check --> soundfile_test
    
    soundfile_test -->|Compatible| direct_wav
    soundfile_test -->|Incompatible| sox_preprocessing
    
    direct_wav --> pysoundfile
    sox_preprocessing --> sox_convert
    
    pysoundfile --> feature_extraction
    sox_convert --> pysoundfile
```

Sources: [montreal_forced_aligner/data.py:316-322](), [docs/source/changelog/changelog_2.2.rst:59]()

### Command Line Format Control

Different MFA commands provide format control options:

```mermaid
graph TD
    mfa_commands["MFA Commands"]
    
    align_cmd["mfa align"]
    align_one_cmd["mfa align_one"]
    transcribe_cmd["mfa transcribe"]
    
    format_flags["Format Control Flags"]
    
    output_format["--output_format"]
    include_original["--include_original_text"]
    textgrid_cleanup["--textgrid_cleanup"]
    
    mfa_commands --> align_cmd
    mfa_commands --> align_one_cmd
    mfa_commands --> transcribe_cmd
    
    align_cmd --> format_flags
    align_one_cmd --> format_flags
    transcribe_cmd --> format_flags
    
    format_flags --> output_format
    format_flags --> include_original
    format_flags --> textgrid_cleanup
    
    output_format --> json_out["JSON Output"]
    output_format --> tg_out["TextGrid Output"]
    output_format --> short_tg_out["Short TextGrid Output"]
```

The main format control options include:

- **`--output_format`**: Specifies output format (`textgrid`, `short_textgrid`, `json`)
- **`--include_original_text`**: Includes original text in TextGrid output
- **`--textgrid_cleanup`**: Applies cleanup to TextGrid boundaries

Sources: [tests/test_commandline_align.py:23-46](), [tests/test_commandline_align.py:392-405](), [tests/test_commandline_align.py:517-533]()

## Format Conversion Examples

### Alignment with Different Output Formats

The test suite demonstrates various format combinations:

| Input Audio | Input Text | Output Format | Example Command |
|-------------|------------|---------------|-----------------|
| WAV | LAB | TextGrid | `mfa align corpus.wav transcript.lab model.zip output.TextGrid` |
| FLAC | TextGrid | JSON | `mfa align --output_format json corpus.flac input.TextGrid model.zip output.json` |
| MP3 | LAB | Short TextGrid | `mfa align --output_format short_textgrid corpus.mp3 transcript.lab model.zip output/` |

### STDOUT Output Format

When using `-` as the output path, results are written to STDOUT in JSON format:

```bash
mfa align_one audio.wav transcript.lab dictionary.txt model.zip - --output_format json
```

This produces structured JSON output suitable for programmatic processing.

Sources: [tests/test_commandline_align.py:49-77](), [tests/test_commandline_align.py:120-148](), [tests/test_commandline_align.py:354-369]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_corpus.py](tests/test_corpus.py)
- [tests/test_dict.py](tests/test_dict.py)

</details>



This document provides information for developers who want to contribute to, extend, or build upon the Montreal Forced Aligner (MFA) codebase. It covers the development environment setup, test infrastructure, build processes, and key architectural patterns that developers need to understand.

For information about using MFA as an end user, see [User Guide](#3). For details about the core processing systems, see [Core Processing Systems](#4). For information about building and packaging for distribution, see [Building and Packaging](#6.2).

## Development Environment Setup

MFA uses a modern Python development stack with pytest for testing, setuptools-scm for versioning, and SQLAlchemy for database operations. The development environment requires Python 3.8+ and several external dependencies including Kaldi binaries.

### Core Dependencies

The development environment relies on several key external systems:

```mermaid
graph TB
    subgraph "Development Environment"
        PYTHON["Python 3.8+"]
        PYTEST["pytest Testing Framework"]
        SQLALCHEMY["SQLAlchemy ORM"]
        SETUPTOOLS["setuptools-scm"]
    end
    
    subgraph "External Dependencies"
        KALDI["Kaldi Toolkit"]
        POSTGRES["PostgreSQL Database"]
        SQLITE["SQLite Database"]
        CONDA["Conda Package Manager"]
    end
    
    subgraph "Testing Infrastructure"
        CONFTEST["tests/conftest.py"]
        TEST_DATA["Test Data Fixtures"]
        DB_SETUP["Database Setup"]
    end
    
    PYTHON --> PYTEST
    PYTHON --> SQLALCHEMY
    PYTHON --> SETUPTOOLS
    
    PYTEST --> CONFTEST
    CONFTEST --> TEST_DATA
    CONFTEST --> DB_SETUP
    
    SQLALCHEMY --> POSTGRES
    SQLALCHEMY --> SQLITE
    
    DB_SETUP --> POSTGRES
    DB_SETUP --> SQLITE
```

Sources: [setup.py:1-5](), [tests/conftest.py:1-15]()

## Test Infrastructure

MFA uses pytest as its primary testing framework with an extensive fixture system for managing test data, database connections, and external model dependencies.

### Pytest Configuration

The test configuration is centralized in `conftest.py` with session-scoped and function-scoped fixtures:

```mermaid
graph TD
    subgraph "Global Test Configuration"
        MOCK_ENV["mock_settings_env_vars"]
        GLOBAL_CONFIG["global_config"]
        TEMP_DIR["temp_dir"]
    end
    
    subgraph "Test Data Fixtures"
        TEST_DIR["test_dir"]
        WAV_DIR["wav_dir"] 
        LAB_DIR["lab_dir"]
        TEXTGRID_DIR["textgrid_dir"]
        DICT_DIR["dict_dir"]
    end
    
    subgraph "Generated Test Corpora"
        BASIC_CORPUS["basic_corpus_dir"]
        STEREO_CORPUS["stereo_corpus_dir"]
        MULTILINGUAL["multilingual_ipa_corpus_dir"]
        FLAC_CORPUS["flac_corpus_dir"]
        MP3_CORPUS["mp3_corpus_dir"]
    end
    
    subgraph "Model Fixtures"
        MODEL_MANAGER["model_manager"]
        ENGLISH_AM["english_acoustic_model"]
        ENGLISH_DICT["english_dictionary"]
        G2P_MODEL["english_g2p_model"]
    end
    
    subgraph "Database Setup"
        DB_SETUP["db_setup"]
        SESSION_CLOSE["sqlalchemy.orm.close_all_sessions"]
    end
    
    MOCK_ENV --> GLOBAL_CONFIG
    GLOBAL_CONFIG --> TEMP_DIR
    
    TEST_DIR --> WAV_DIR
    TEST_DIR --> LAB_DIR
    TEST_DIR --> TEXTGRID_DIR
    TEST_DIR --> DICT_DIR
    
    WAV_DIR --> BASIC_CORPUS
    LAB_DIR --> BASIC_CORPUS
    WAV_DIR --> STEREO_CORPUS
    WAV_DIR --> MULTILINGUAL
    
    MODEL_MANAGER --> ENGLISH_AM
    MODEL_MANAGER --> ENGLISH_DICT
    MODEL_MANAGER --> G2P_MODEL
    
    DB_SETUP --> SESSION_CLOSE
```

Sources: [tests/conftest.py:17-100]()

### Test Data Organization

The test infrastructure provides fixtures for various corpus types and audio formats:

| Fixture Name | Purpose | Audio Format | Corpus Type |
|--------------|---------|--------------|-------------|
| `basic_corpus_dir` | Basic test corpus with lab files | WAV | Monolingual |
| `stereo_corpus_dir` | Stereo audio testing | WAV | Stereo channels |
| `flac_corpus_dir` | FLAC format testing | FLAC | Audio format |
| `mp3_corpus_dir` | MP3 format testing | MP3 | Audio format |
| `multilingual_ipa_corpus_dir` | IPA transcription testing | FLAC | Multilingual |
| `japanese_cv_dir` | Japanese Common Voice data | MP3 | Japanese |

Sources: [tests/conftest.py:284-643]()

### Database Test Setup

The database test infrastructure supports both PostgreSQL and SQLite backends with automatic session management:

```mermaid
graph LR
    subgraph "Database Configuration"
        GLOBAL_CONFIG["global_config fixture"]
        USE_POSTGRES["config.USE_POSTGRES = True"]
        USE_MP["config.USE_MP = True"]
        NUM_JOBS["config.NUM_JOBS = 2"]
    end
    
    subgraph "Session Management"
        DB_SETUP["db_setup fixture"]
        CLOSE_SESSIONS["sqlalchemy.orm.close_all_sessions()"]
        TEMP_DIR["Temporary Directory Setup"]
    end
    
    subgraph "Test Isolation"
        FUNCTION_SCOPE["Function-scoped cleanup"]
        SESSION_SCOPE["Session-scoped fixtures"]
    end
    
    GLOBAL_CONFIG --> USE_POSTGRES
    GLOBAL_CONFIG --> USE_MP
    GLOBAL_CONFIG --> NUM_JOBS
    
    DB_SETUP --> CLOSE_SESSIONS
    DB_SETUP --> TEMP_DIR
    
    CLOSE_SESSIONS --> FUNCTION_SCOPE
    TEMP_DIR --> SESSION_SCOPE
```

Sources: [tests/conftest.py:77-100]()

## Test Categories and Execution

The test suite is organized into several categories based on functionality:

### Corpus Management Tests

Tests in `test_corpus.py` cover corpus loading, audio format support, and text processing:

```mermaid
graph TB
    subgraph "Audio Format Tests"
        MP3_TEST["test_mp3()"]
        OPUS_TEST["test_opus()"]
        FLAC_TEST["test_flac()"]
        WAV_24BIT["test_24bit_wav()"]
    end
    
    subgraph "Corpus Loading Tests"
        BASIC_TEST["test_basic_txt()"]
        STEREO_TEST["test_stereo()"]
        SPLIT_DIR["test_audio_directory()"]
        SHORT_SEG["test_short_segments()"]
    end
    
    subgraph "Text Processing Tests"
        WEIRD_WORDS["test_weird_words()"]
        PUNCTUATED["test_punctuated()"]
        JAPANESE["test_japanese()"]
        XSAMPA["test_xsampa_corpus()"]
    end
    
    subgraph "Core Classes Tested"
        ACOUSTIC_CORPUS["AcousticCorpus"]
        ACOUSTIC_WITH_PRON["AcousticCorpusWithPronunciations"]
        TEXT_CORPUS["TextCorpus"]
        DICT_TEXT_CORPUS["DictionaryTextCorpus"]
    end
    
    MP3_TEST --> ACOUSTIC_CORPUS
    BASIC_TEST --> ACOUSTIC_CORPUS
    STEREO_TEST --> ACOUSTIC_CORPUS
    WEIRD_WORDS --> ACOUSTIC_WITH_PRON
    JAPANESE --> DICT_TEXT_CORPUS
```

Sources: [tests/test_corpus.py:17-643]()

### Dictionary Management Tests

Tests in `test_dict.py` focus on dictionary loading, phone set detection, and multilingual support:

```mermaid
graph TB
    subgraph "Dictionary Format Tests"
        ABSTRACT["test_abstract()"]
        TABBED["test_tabbed()"]
        MIXED["test_mixed_dictionary()"]
        EXTRA_ANNOTATIONS["test_extra_annotations()"]
    end
    
    subgraph "Phone Set Tests"
        ENGLISH_ARPA["test_english_clitics()"]
        ENGLISH_IPA["test_english_mfa()"]
        MANDARIN["test_mandarin_pinyin()"]
        VIETNAMESE["test_vietnamese_tones()"]
    end
    
    subgraph "Configuration Tests"
        MULTISPEAKER["test_multispeaker_config()"]
        POSITION_DEP["position_dependent_phones"]
    end
    
    subgraph "Core Class Tested"
        MULTI_DICT["MultispeakerDictionary"]
    end
    
    ABSTRACT --> MULTI_DICT
    ENGLISH_ARPA --> MULTI_DICT
    MULTISPEAKER --> MULTI_DICT
    VIETNAMESE --> MULTI_DICT
```

Sources: [tests/test_dict.py:8-239]()

## Running Tests

### Basic Test Execution

To run the full test suite:

```bash
pytest tests/
```

To run specific test categories:

```bash
# Corpus tests only
pytest tests/test_corpus.py

# Dictionary tests only  
pytest tests/test_dict.py

# Specific test function
pytest tests/test_corpus.py::test_basic_txt
```

### Test Configuration

Tests use environment variables and configuration profiles:

| Configuration | Default Value | Purpose |
|---------------|---------------|---------|
| `MFA_PROFILE` | "test" | Isolates test configuration |
| `config.USE_POSTGRES` | True | Database backend selection |
| `config.NUM_JOBS` | 2 | Parallel processing limit |
| `config.USE_MP` | True | Multiprocessing enablement |
| `config.DEBUG` | True | Debug output enablement |

Sources: [tests/conftest.py:18-88]()

## Code Organization Patterns

MFA uses several key architectural patterns that developers should understand:

### Mixin-Based Architecture

The codebase extensively uses mixin classes to compose functionality:

```mermaid
graph TB
    subgraph "Base Mixins"
        DATABASE_MIXIN["DatabaseMixin"]
        CORPUS_MIXIN["CorpusMixin"] 
        DICT_MIXIN["MultispeakerDictionaryMixin"]
        ACOUSTIC_MIXIN["AcousticCorpusMixin"]
    end
    
    subgraph "Composed Classes"
        ACOUSTIC_CORPUS["AcousticCorpus"]
        ACOUSTIC_WITH_PRON["AcousticCorpusWithPronunciations"]
        TEXT_CORPUS["TextCorpus"]
        ALIGNER["CorpusAligner"]
    end
    
    subgraph "Processing Functions"
        FEATURE_EXTRACTION["Feature Extraction"]
        ALIGNMENT["Alignment Processing"]
        MODEL_TRAINING["Model Training"]
    end
    
    DATABASE_MIXIN --> CORPUS_MIXIN
    CORPUS_MIXIN --> ACOUSTIC_MIXIN
    ACOUSTIC_MIXIN --> ACOUSTIC_CORPUS
    
    ACOUSTIC_CORPUS --> ACOUSTIC_WITH_PRON
    DICT_MIXIN --> ACOUSTIC_WITH_PRON
    
    ACOUSTIC_CORPUS --> ALIGNER
    ALIGNER --> FEATURE_EXTRACTION
    ALIGNER --> ALIGNMENT
    ALIGNER --> MODEL_TRAINING
```

Sources: [tests/test_corpus.py:6-14]()

### Database Session Management

The codebase uses SQLAlchemy with careful session management patterns:

```python
# Example session usage pattern from tests
with corpus.session() as session:
    # Database operations
    corpus.add_speaker(new_speaker, session)
    corpus.add_file(new_file, session)
    session.commit()
```

Sources: [tests/test_corpus.py:35-52]()

## Build and Packaging

### Setup Configuration

The build system uses `setuptools-scm` for automatic versioning:

```mermaid
graph LR
    subgraph "Build Configuration"
        SETUP_PY["setup.py"]
        SETUPTOOLS_SCM["setuptools_scm"]
        SETUP_CALL["setup()"]
    end
    
    subgraph "Version Management"
        GIT_TAGS["Git Tags"]
        AUTO_VERSION["Automatic Versioning"]
        PKG_VERSION["Package Version"]
    end
    
    subgraph "Distribution"
        WHEEL["Wheel Package"]
        SDIST["Source Distribution"]
        PYPI["PyPI Upload"]
    end
    
    SETUP_PY --> SETUPTOOLS_SCM
    SETUPTOOLS_SCM --> SETUP_CALL
    
    GIT_TAGS --> AUTO_VERSION
    AUTO_VERSION --> PKG_VERSION
    
    SETUP_CALL --> WHEEL
    SETUP_CALL --> SDIST
    WHEEL --> PYPI
    SDIST --> PYPI
```

Sources: [setup.py:1-5]()

### Development Dependencies

For development work, additional dependencies beyond the runtime requirements are needed:

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| Testing | pytest, mock | Test execution and mocking |
| Database | SQLAlchemy, PostgreSQL | Database operations |
| Audio Processing | librosa, soundfile | Audio format support |
| External Tools | Kaldi, SpeechBrain | Core processing engines |

Sources: [tests/conftest.py:7-14]()

## Contributing Workflow

### Development Process

1. **Environment Setup**: Install development dependencies and configure test database
2. **Feature Development**: Implement changes following the mixin-based architecture patterns
3. **Test Addition**: Add appropriate tests in the relevant test files
4. **Test Execution**: Run full test suite to ensure no regressions
5. **Documentation**: Update relevant documentation for API changes

### Key Development Guidelines

- Follow the existing mixin-based architecture patterns
- Ensure proper database session management
- Add comprehensive test coverage for new functionality
- Use the existing fixture system for test data
- Maintain compatibility with both PostgreSQL and SQLite backends

Sources: [tests/conftest.py:1-1213](), [tests/test_corpus.py:1-643](), [tests/test_dict.py:1-239]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_corpus.py](tests/test_corpus.py)
- [tests/test_dict.py](tests/test_dict.py)

</details>



This document covers the test suite organization, fixture management, and testing procedures for corpus and dictionary management in the Montreal Forced Aligner. For information about building and packaging processes, see [Building and Packaging](#6.2).

## Overview

The MFA testing infrastructure is built on pytest and provides comprehensive test coverage for corpus processing, dictionary management, and model handling. The test suite is organized around a fixture-based system that manages test data, configurations, and temporary environments to ensure reliable and isolated testing.

## Test Suite Organization

The testing infrastructure follows a hierarchical organization with shared fixtures and specialized test modules:

```mermaid
graph TB
    subgraph "Test Entry Points"
        CONFTEST["conftest.py"]
        SETUP["setup.py"]
    end
    
    subgraph "Core Test Modules"
        TEST_CORPUS["test_corpus.py"]
        TEST_DICT["test_dict.py"]
        OTHER_TESTS["Other test_*.py modules"]
    end
    
    subgraph "Test Data Structure"
        TEST_DIR["tests/data/"]
        WAV_DIR["tests/data/wav/"]
        LAB_DIR["tests/data/lab/"]
        DICT_DIR["tests/data/dictionaries/"]
        TEXTGRID_DIR["tests/data/textgrid/"]
        CONFIG_DIR["tests/data/configs/"]
    end
    
    subgraph "Generated Test Assets"
        GENERATED_DIR["tests/data/generated/"]
        CORPUS_ROOT["constructed_test_corpora/"]
        OUTPUT_MODELS["output_models/"]
    end
    
    CONFTEST --> TEST_CORPUS
    CONFTEST --> TEST_DICT
    CONFTEST --> OTHER_TESTS
    
    CONFTEST --> TEST_DIR
    TEST_DIR --> WAV_DIR
    TEST_DIR --> LAB_DIR
    TEST_DIR --> DICT_DIR
    TEST_DIR --> TEXTGRID_DIR
    TEST_DIR --> CONFIG_DIR
    
    CONFTEST --> GENERATED_DIR
    GENERATED_DIR --> CORPUS_ROOT
    GENERATED_DIR --> OUTPUT_MODELS
```

**Sources:** [tests/conftest.py:1-1213](), [tests/test_corpus.py:1-643](), [tests/test_dict.py:1-239]()

## Fixture System Architecture

The testing system employs a sophisticated fixture hierarchy that manages test environments, data preparation, and cleanup:

```mermaid
graph TB
    subgraph "Environment Fixtures"
        MOCK_ENV["mock_settings_env_vars"]
        GLOBAL_CONFIG["global_config"]
        TEMP_DIR["temp_dir"]
        DB_SETUP["db_setup"]
    end
    
    subgraph "Data Directory Fixtures"
        TEST_DIR_FIX["test_dir"]
        WAV_DIR_FIX["wav_dir"]
        LAB_DIR_FIX["lab_dir"]
        TEXTGRID_DIR_FIX["textgrid_dir"]
        DICT_DIR_FIX["dict_dir"]
        GENERATED_DIR_FIX["generated_dir"]
    end
    
    subgraph "Model Fixtures"
        MODEL_MANAGER["model_manager"]
        EN_ACOUSTIC["english_acoustic_model"]
        EN_DICT["english_dictionary"]
        EN_G2P["english_g2p_model"]
        IVECTOR_MODEL["english_ivector_model"]
    end
    
    subgraph "Corpus Fixtures"
        BASIC_CORPUS["basic_corpus_dir"]
        MULTILINGUAL_CORPUS["multilingual_ipa_corpus_dir"]
        STEREO_CORPUS["stereo_corpus_dir"]
        FLAC_CORPUS["flac_corpus_dir"]
    end
    
    subgraph "Dictionary Fixtures"
        BASIC_DICT["basic_dict_path"]
        ABSTRACT_DICT["abstract_dict_path"]
        MULTI_DICT["multispeaker_dictionary_config_path"]
    end
    
    MOCK_ENV --> GLOBAL_CONFIG
    GLOBAL_CONFIG --> TEMP_DIR
    TEMP_DIR --> DB_SETUP
    
    TEST_DIR_FIX --> WAV_DIR_FIX
    TEST_DIR_FIX --> LAB_DIR_FIX
    TEST_DIR_FIX --> TEXTGRID_DIR_FIX
    TEST_DIR_FIX --> DICT_DIR_FIX
    GENERATED_DIR_FIX --> BASIC_CORPUS
    
    MODEL_MANAGER --> EN_ACOUSTIC
    MODEL_MANAGER --> EN_DICT
    MODEL_MANAGER --> EN_G2P
    
    BASIC_CORPUS --> CORPUS_ROOT
    MULTILINGUAL_CORPUS --> CORPUS_ROOT
```

**Sources:** [tests/conftest.py:17-100](), [tests/conftest.py:102-278](), [tests/conftest.py:284-643]()

## Test Environment Configuration

The test suite uses a standardized configuration that ensures consistent behavior across different testing scenarios:

### Global Test Configuration

| Configuration Parameter | Value | Purpose |
|------------------------|-------|---------|
| `MFA_PROFILE` | `"test"` | Isolates test runs from production |
| `USE_POSTGRES` | `True` | Uses PostgreSQL for database operations |
| `NUM_JOBS` | `2` | Limits parallelization for testing |
| `USE_MP` | `True` | Enables multiprocessing |
| `DATABASE_LIMITED_MODE` | `True` | Reduces memory usage |
| `CLEAN` | `True` | Removes temporary files after tests |

**Sources:** [tests/conftest.py:78-88]()

### Environment Isolation

The test suite employs several isolation mechanisms:

```mermaid
graph LR
    subgraph "Session Isolation"
        MOCK_ENV_VARS["Mock Environment Variables"]
        SQLALCHEMY_WARN["SQLALCHEMY_WARN_20=true"]
        MFA_PROFILE["MFA_PROFILE=test"]
    end
    
    subgraph "Database Isolation"
        SESSION_CLOSE["sqlalchemy.orm.close_all_sessions()"]
        TEMP_DB["Temporary Database"]
    end
    
    subgraph "File System Isolation"
        TEMP_DIRS["Temporary Directories"]
        GENERATED_CLEANUP["Generated Directory Cleanup"]
    end
    
    MOCK_ENV_VARS --> SESSION_CLOSE
    TEMP_DB --> TEMP_DIRS
    GENERATED_CLEANUP --> TEMP_DIRS
```

**Sources:** [tests/conftest.py:17-21](), [tests/conftest.py:96-100]()

## Test Data Management

### Static Test Data Structure

The test suite maintains a structured collection of test data files:

```mermaid
graph TB
    subgraph "Audio Test Data"
        WAV_FILES["*.wav files"]
        FLAC_FILES["*.flac files"] 
        MP3_FILES["*.mp3 files"]
        OPUS_FILES["*.opus files"]
    end
    
    subgraph "Text Test Data"
        LAB_FILES["*.lab files"]
        TXT_FILES["*.txt files"]
        TEXTGRID_FILES["*.TextGrid files"]
    end
    
    subgraph "Dictionary Test Data"
        BASIC_DICT_FILE["test_basic.txt"]
        ABSTRACT_DICT_FILE["test_abstract.txt"]
        XSAMPA_DICT_FILE["test_xsampa.txt"]
        MIXED_DICT_FILE["test_mixed_format_dictionary.txt"]
    end
    
    subgraph "Configuration Test Data"
        TRAIN_CONFIGS["*_train_config.yaml"]
        ALIGN_CONFIGS["*_align_config.yaml"]
        G2P_CONFIGS["*_g2p_config.yaml"]
    end
    
    WAV_FILES --> CORPUS_CONSTRUCTION
    LAB_FILES --> CORPUS_CONSTRUCTION
    BASIC_DICT_FILE --> DICT_TESTS
    TRAIN_CONFIGS --> CONFIG_TESTS
```

**Sources:** [tests/conftest.py:24-62](), [tests/conftest.py:756-817](), [tests/conftest.py:881-982]()

### Dynamic Corpus Generation

Test corpora are dynamically constructed from base audio and text files to create specific testing scenarios:

```mermaid
graph TD
    subgraph "Corpus Construction Process"
        BASE_FILES["Base Audio/Text Files"]
        COPY_FILES["File Copying"]
        SPEAKER_DIRS["Speaker Directory Creation"]
        CORPUS_TYPES["Specialized Corpus Types"]
    end
    
    subgraph "Corpus Variants"
        BASIC_CORPUS_VAR["basic_corpus_dir"]
        MULTILINGUAL_VAR["multilingual_ipa_corpus_dir"]
        STEREO_VAR["stereo_corpus_dir"]
        SPLIT_VAR["basic_split_dir"]
        DUPLICATED_VAR["duplicated_name_corpus_dir"]
    end
    
    BASE_FILES --> COPY_FILES
    COPY_FILES --> SPEAKER_DIRS
    SPEAKER_DIRS --> CORPUS_TYPES
    
    CORPUS_TYPES --> BASIC_CORPUS_VAR
    CORPUS_TYPES --> MULTILINGUAL_VAR
    CORPUS_TYPES --> STEREO_VAR
    CORPUS_TYPES --> SPLIT_VAR
    CORPUS_TYPES --> DUPLICATED_VAR
```

**Sources:** [tests/conftest.py:284-643]()

## Test Categories and Coverage

### Corpus Testing Categories

The corpus tests are organized into functional categories that cover different aspects of corpus processing:

| Test Category | Test Functions | Purpose |
|---------------|----------------|---------|
| **Basic Functionality** | `test_add`, `test_basic_txt`, `test_acoustic_from_temp` | Core corpus loading and manipulation |
| **Audio Formats** | `test_flac`, `test_24bit_wav`, `test_mp3`, `test_opus` | Multi-format audio support |
| **Text Processing** | `test_punctuated`, `test_weird_words`, `test_japanese` | Text normalization and encoding |
| **Configuration Variants** | `test_alternate_punctuation`, `test_no_punctuation` | Configuration-dependent behavior |
| **Edge Cases** | `test_short_segments`, `test_stereo`, `test_speaker_groupings` | Boundary conditions and special cases |

**Sources:** [tests/test_corpus.py:27-643]()

### Dictionary Testing Categories

Dictionary tests focus on various dictionary formats and configurations:

| Test Category | Test Functions | Purpose |
|---------------|----------------|---------|
| **Format Support** | `test_abstract`, `test_tabbed`, `test_mixed_dictionary` | Different dictionary file formats |
| **Phone Set Types** | `test_english_clitics`, `test_english_mfa`, `test_mandarin_pinyin` | Automatic phone set detection |
| **Multispeaker** | `test_multispeaker_config` | Speaker-specific dictionary configurations |
| **Phonological Features** | `test_vietnamese_tones` | Language-specific phonological processing |

**Sources:** [tests/test_dict.py:8-239]()

## Model Management in Tests

The test suite includes sophisticated model management for downloading and caching pre-trained models:

```mermaid
graph TB
    subgraph "Model Manager System"
        MODEL_MANAGER_FIX["model_manager fixture"]
        GITHUB_TOKEN["GitHub Token (optional)"]
        LOCAL_CHECK["has_local_model()"]
        DOWNLOAD["download_model()"]
    end
    
    subgraph "Model Types"
        ACOUSTIC_MODELS["Acoustic Models"]
        DICT_MODELS["Dictionary Models"]
        G2P_MODELS["G2P Models"]
        IVECTOR_MODELS["iVector Models"]
        TOKENIZER_MODELS["Tokenizer Models"]
    end
    
    subgraph "Specific Model Fixtures"
        EN_US_ARPA["english_us_arpa"]
        EN_MFA["english_mfa"]
        SWEDISH_MFA["swedish_mfa"]
        MULTILINGUAL_IV["multilingual_mfa"]
    end
    
    MODEL_MANAGER_FIX --> LOCAL_CHECK
    LOCAL_CHECK --> DOWNLOAD
    GITHUB_TOKEN --> MODEL_MANAGER_FIX
    
    ACOUSTIC_MODELS --> EN_MFA
    DICT_MODELS --> EN_US_ARPA
    IVECTOR_MODELS --> MULTILINGUAL_IV
```

**Sources:** [tests/conftest.py:102-242]()

## Running Tests

### Test Execution Commands

The test suite can be executed using standard pytest commands:

```bash
# Run all tests
pytest

# Run specific test modules
pytest tests/test_corpus.py
pytest tests/test_dict.py

# Run with verbose output
pytest -v

# Run with specific markers or patterns
pytest -k "test_basic"
```

### Database Management

Each test function that requires database access uses the `db_setup` fixture, which ensures proper session cleanup:

```python
@pytest.fixture(scope="function")
def db_setup(temp_dir, request):
    sqlalchemy.orm.close_all_sessions()
    return True
```

**Sources:** [tests/conftest.py:96-100]()

### Temporary Directory Management

The test suite automatically manages temporary directories for each test run, with cleanup handled by the `CLEAN` configuration:

```python
@pytest.fixture(scope="session")
def generated_dir(test_dir):
    generated = test_dir.joinpath("generated")
    shutil.rmtree(generated, ignore_errors=True)
    generated.mkdir(parents=True, exist_ok=True)
    return generated
```

**Sources:** [tests/conftest.py:70-75]()

---

# Page: Building and Packaging

# Building and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [Dockerfile](Dockerfile)
- [ci/docker_environment.yaml](ci/docker_environment.yaml)
- [docs/source/getting_started.rst](docs/source/getting_started.rst)
- [docs/source/user_guide/data_validation.rst](docs/source/user_guide/data_validation.rst)
- [docs/source/user_guide/dictionary_validation.rst](docs/source/user_guide/dictionary_validation.rst)
- [docs/source/user_guide/index.rst](docs/source/user_guide/index.rst)
- [environment.yml](environment.yml)
- [github_environment.yml](github_environment.yml)
- [requirements.txt](requirements.txt)
- [rtd_environment.yml](rtd_environment.yml)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



This document covers the build system, dependency management, and distribution processes for the Montreal Forced Aligner (MFA). It explains how the project is packaged for distribution through multiple channels including PyPI, conda-forge, and Docker, and describes the automated CI/CD pipeline that handles releases.

For information about the testing infrastructure that supports the build process, see [Testing Infrastructure](#6.1). For guidelines on contributing to the codebase, see [Contributing](#6.3).

## Build System Overview

MFA uses a modern Python packaging setup based on `setuptools` with configuration-driven metadata management through `setup.cfg` and `setuptools-scm` for automatic version handling.

### Core Build Configuration

The build system consists of three primary files that work together:

```mermaid
graph TD
    setuppy["setup.py"]
    setupcfg["setup.cfg"]
    setuptools_scm["setuptools-scm"]
    
    setuppy --> setupcfg
    setuppy --> setuptools_scm
    setupcfg --> metadata["Package Metadata"]
    setupcfg --> dependencies["Install Dependencies"]
    setupcfg --> entry_points["Console Scripts"]
    setupcfg --> extras["Extras Require"]
    
    setuptools_scm --> version["Dynamic Versioning"]
    
    metadata --> package_build["Package Build"]
    dependencies --> package_build
    entry_points --> package_build
    version --> package_build
    
    package_build --> wheel["Wheel Distribution"]
    package_build --> sdist["Source Distribution"]
```

The minimal [setup.py:1-4]() imports `setuptools_scm` for version management and delegates all configuration to `setup.cfg`. The main configuration in [setup.cfg:1-101]() defines:

- **Package metadata**: Name, description, author information, license, and classifiers [setup.cfg:1-31]()
- **Dependencies**: Core runtime requirements [setup.cfg:35-51]()
- **Entry points**: The main `mfa` console command mapping to `montreal_forced_aligner.command_line.mfa:mfa_cli` [setup.cfg:61-62]()
- **Extras**: Optional dependency groups for development, documentation, testing, and anchor integration [setup.cfg:64-90]()

**Sources**: [setup.py](), [setup.cfg:1-101]()

### Entry Points and Scripts

The package provides two main executable interfaces:

| Type | Name | Target | Purpose |
|------|------|--------|---------|
| Console Script | `mfa` | `montreal_forced_aligner.command_line.mfa:mfa_cli` | Main CLI interface |
| Script | `mfa_update` | `bin/mfa_update` | Update utility |

**Sources**: [setup.cfg:54-62]()

## Dependency Management

MFA maintains multiple environment configurations for different deployment scenarios, each optimized for specific use cases and constraints.

### Environment Configuration Matrix

```mermaid
graph TB
    subgraph "Environment Types"
        dev_env["environment.yml<br/>Development"]
        rtd_env["rtd_environment.yml<br/>ReadTheDocs"]
        docker_env["ci/docker_environment.yaml<br/>Docker"]
        github_env["github_environment.yml<br/>CI Testing"]
        requirements["requirements.txt<br/>Minimal PyPI"]
    end
    
    subgraph "Dependency Categories"
        core_deps["Core Runtime<br/>praatio, librosa, kaldi"]
        ml_deps["ML/NLP<br/>scikit-learn, speechbrain"]
        db_deps["Database<br/>sqlalchemy, postgresql"]
        dev_deps["Development<br/>pytest, coverage"]
        docs_deps["Documentation<br/>sphinx, numpydoc"]
        tokenize_deps["Tokenization<br/>spacy, mecab, sudachi"]
    end
    
    dev_env --> core_deps
    dev_env --> ml_deps
    dev_env --> db_deps
    dev_env --> dev_deps
    dev_env --> tokenize_deps
    
    rtd_env --> core_deps
    rtd_env --> docs_deps
    rtd_env --> db_deps
    
    docker_env --> core_deps
    docker_env --> ml_deps
    docker_env --> tokenize_deps
    
    github_env --> core_deps
    github_env --> dev_deps
    github_env --> db_deps
    
    requirements --> core_deps
```

### Environment-Specific Dependencies

**Development Environment** ([environment.yml:1-62]()): Complete development setup including testing tools, documentation generation, and all optional tokenization dependencies. Includes build tools like `build` and `twine` for packaging.

**ReadTheDocs Environment** ([rtd_environment.yml:1-40]()): Minimal environment for documentation building with Sphinx, required runtime dependencies, and documentation themes. Excludes heavy ML dependencies not needed for docs.

**Docker Environment** ([ci/docker_environment.yaml:1-51]()): Production container setup with PyTorch, SpeechBrain, and comprehensive tokenization support for multiple languages. Uses `pip` installations for packages not available in conda.

**GitHub CI Environment** ([github_environment.yml:1-44]()): Testing-focused environment for continuous integration with pytest, coverage tools, and core dependencies.

**Sources**: [environment.yml:1-62](), [rtd_environment.yml:1-40](), [ci/docker_environment.yaml:1-51](), [github_environment.yml:1-44](), [requirements.txt:1-17]()

### Key External Dependencies

| Dependency | Purpose | Version Constraint |
|------------|---------|-------------------|
| `kaldi` | Speech processing toolkit | CPU-only builds |
| `pynini` | Finite state transducers | Latest stable |
| `sqlalchemy` | Database ORM | `>=2.0` |
| `praatio` | TextGrid processing | `>=6.0.0` |
| `speechbrain` | Neural network models | pip-only |
| `postgresql` | Database backend | Latest |

**Sources**: [setup.cfg:35-51](), [environment.yml:15-47]()

## Distribution Channels

MFA is distributed through multiple channels to support different installation preferences and deployment scenarios.

### Distribution Architecture

```mermaid
graph LR
    subgraph "Source"
        repo["GitHub Repository"]
        releases["GitHub Releases"]
    end
    
    subgraph "Build Processes"
        pypi_build["PyPI Build Pipeline"]
        conda_build["conda-forge Build"]
        docker_build["Docker Build"]
    end
    
    subgraph "Distribution Channels"
        pypi["PyPI<br/>pip install"]
        conda_forge["conda-forge<br/>conda install"]
        docker_hub["Docker Hub<br/>docker pull"]
    end
    
    subgraph "Installation Methods"
        pip_install["pip install montreal-forced-aligner"]
        conda_install["conda install montreal-forced-aligner"]
        docker_run["docker run montreal-forced-aligner"]
        source_install["python -m pip install ."]
    end
    
    repo --> pypi_build
    releases --> conda_build
    repo --> docker_build
    
    pypi_build --> pypi
    conda_build --> conda_forge
    docker_build --> docker_hub
    
    pypi --> pip_install
    conda_forge --> conda_install
    docker_hub --> docker_run
    repo --> source_install
```

**Sources**: [.github/workflows/publish.yml:1-41](), [Dockerfile:1-18]()

## CI/CD Pipeline

The automated release pipeline handles building and publishing distributions when new releases are created.

### PyPI Publishing Workflow

The GitHub Actions workflow [.github/workflows/publish.yml:1-41]() automates PyPI publishing:

1. **Trigger**: Activated on GitHub release publication [.github/workflows/publish.yml:3-5]()
2. **Environment Setup**: Ubuntu with Python 3.10 [.github/workflows/publish.yml:15-18]()
3. **Build Process**: Uses `python -m build` to create both wheel and source distributions [.github/workflows/publish.yml:20-34]()
4. **Publishing**: Automatic upload to PyPI using API token authentication [.github/workflows/publish.yml:36-40]()

### Docker Container Build

The [Dockerfile:1-18]() creates a multi-stage production container:

```mermaid
graph TD
    base["condaforge/mambaforge:22.11.1-4"]
    env_setup["Install conda environment<br/>from docker_environment.yaml"]
    pkg_install["pip install speechbrain<br/>pip install MFA package"]
    user_setup["Create mfauser<br/>Set MFA_ROOT_DIR=/mfa"]
    server_init["mfa server init"]
    startup["Auto-start mfa server"]
    
    base --> env_setup
    env_setup --> pkg_install
    pkg_install --> user_setup
    user_setup --> server_init
    server_init --> startup
```

The container includes:
- Complete conda environment with all dependencies [Dockerfile:8]()
- SpeechBrain installation via pip [Dockerfile:10]()
- Non-root user setup for security [Dockerfile:5,12]()
- Automatic MFA server initialization [Dockerfile:14]()
- Environment configured for immediate use [Dockerfile:16-17]()

**Sources**: [.github/workflows/publish.yml:1-41](), [Dockerfile:1-18]()

## Development vs Production Builds

### Development Setup

For development builds, use the full [environment.yml:1-62]() which includes:
- Testing frameworks (`pytest`, `pytest-mypy`, `coverage`)
- Development tools (`build`, `twine`)
- Documentation tools (`sphinx`, `interrogate`)
- All optional dependencies for comprehensive testing

### Production Deployments

Production environments can use minimal dependency sets:
- **PyPI installation**: Uses [requirements.txt:1-17]() core dependencies
- **conda-forge**: Managed dependency resolution through conda ecosystem
- **Docker**: Pre-built container with [ci/docker_environment.yaml:1-51]() dependencies

The package metadata in [setup.cfg:33-53]() ensures proper dependency resolution during installation while the extras requirements [setup.cfg:64-90]() allow optional functionality installation.

**Sources**: [environment.yml:1-62](), [requirements.txt:1-17](), [setup.cfg:33-90](), [ci/docker_environment.yaml:1-51]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [Dockerfile](Dockerfile)
- [docs/source/_static/MFA_paper_Interspeech2017.pdf](docs/source/_static/MFA_paper_Interspeech2017.pdf)
- [docs/source/_static/MFA_poster_LSA2017.pdf](docs/source/_static/MFA_poster_LSA2017.pdf)
- [docs/source/getting_started.rst](docs/source/getting_started.rst)
- [docs/source/user_guide/data_validation.rst](docs/source/user_guide/data_validation.rst)
- [docs/source/user_guide/dictionary_validation.rst](docs/source/user_guide/dictionary_validation.rst)
- [docs/source/user_guide/index.rst](docs/source/user_guide/index.rst)

</details>



This page provides comprehensive guidelines for contributing to the Montreal Forced Aligner (MFA) project, including code contributions, documentation improvements, and academic references. It covers the development workflow, testing requirements, and submission processes.

For information about building and packaging MFA, see [Building and Packaging](#6.2). For details about the testing infrastructure, see [Testing Infrastructure](#6.1).

## Development Environment Setup

Setting up a development environment for MFA involves several components due to its complex dependency structure involving Kaldi, conda packaging, and multiple external libraries.

### Local Development Setup

```mermaid
graph TD
    DEV_ENV["Development Environment"]
    CONDA_ENV["conda environment"]
    KALDI_DEPS["Kaldi Dependencies"]
    PYTHON_DEPS["Python Dependencies"]
    MFA_SOURCE["MFA Source Code"]
    
    DEV_ENV --> CONDA_ENV
    DEV_ENV --> KALDI_DEPS
    DEV_ENV --> PYTHON_DEPS
    DEV_ENV --> MFA_SOURCE
    
    CONDA_ENV --> DOCKER_ENV["docker_environment.yaml"]
    PYTHON_DEPS --> SPEECHBRAIN["speechbrain"]
    PYTHON_DEPS --> PYNINI["pynini"]
    MFA_SOURCE --> SETUP_PY["setup.py"]
```

The development environment can be set up using the Docker configuration as a reference. The containerized environment provides all necessary dependencies including Kaldi binaries and Python packages.

Sources: [Dockerfile:1-18](), [ci/docker_environment.yaml]()

### Docker Development Environment

For consistent development across different platforms, MFA provides a Docker-based development environment:

```mermaid
graph LR
    BASE_IMAGE["condaforge/mambaforge:22.11.1-4"]
    BUILD_STAGE["build stage"]
    DEV_CONTAINER["Development Container"]
    
    BASE_IMAGE --> BUILD_STAGE
    BUILD_STAGE --> MAMBA_ENV["mamba env create"]
    BUILD_STAGE --> PIP_INSTALL["pip install"]
    BUILD_STAGE --> MFA_INIT["mfa server init"]
    
    MAMBA_ENV --> DEV_CONTAINER
    PIP_INSTALL --> DEV_CONTAINER
    MFA_INIT --> DEV_CONTAINER
```

Sources: [Dockerfile:1-18]()

## Code Contribution Guidelines

### Repository Structure

Contributors should understand the modular architecture of MFA to make effective contributions:

```mermaid
graph TB
    subgraph "Core Modules"
        CLI_COMMANDS["Command Line Interface"]
        CORPUS_MGMT["Corpus Management"]
        MODELS["Model Components"]
        PROCESSING["Processing Pipeline"]
    end
    
    subgraph "Integration Layer"
        KALDI_WRAPPER["Kaldi Integration"]
        DB_LAYER["Database Layer"]
        MULTIPROC["Multiprocessing"]
    end
    
    CLI_COMMANDS --> CORPUS_MGMT
    CORPUS_MGMT --> MODELS
    MODELS --> PROCESSING
    PROCESSING --> KALDI_WRAPPER
    PROCESSING --> DB_LAYER
    PROCESSING --> MULTIPROC
```

### Code Style and Standards

MFA follows Python best practices and maintains consistency across its large codebase. Key areas for contribution include:

- **Command Line Interface**: Extensions to the `mfa` CLI system
- **Corpus Processing**: Improvements to audio and text file handling
- **Model Management**: Enhancements to acoustic and G2P model functionality  
- **Feature Processing**: Optimizations to MFCC, VAD, and speaker processing
- **Database Operations**: Improvements to SQLAlchemy ORM usage

Sources: [docs/source/user_guide/index.rst:86-101]()

## Testing and Validation

### Testing Infrastructure Integration

Contributors must ensure their changes integrate properly with MFA's comprehensive testing system:

```mermaid
graph TD
    CONTRIBUTION["Code Contribution"]
    UNIT_TESTS["Unit Tests"]
    INTEGRATION_TESTS["Integration Tests"]
    VALIDATION_TESTS["Validation Tests"]
    
    CONTRIBUTION --> UNIT_TESTS
    CONTRIBUTION --> INTEGRATION_TESTS
    CONTRIBUTION --> VALIDATION_TESTS
    
    UNIT_TESTS --> CORPUS_TESTS["Corpus Processing Tests"]
    UNIT_TESTS --> MODEL_TESTS["Model Tests"]
    
    INTEGRATION_TESTS --> ALIGNMENT_TESTS["Alignment Pipeline Tests"]
    INTEGRATION_TESTS --> TRAINING_TESTS["Model Training Tests"]
    
    VALIDATION_TESTS --> DATA_VALIDATION["Data Validation Tests"]
    VALIDATION_TESTS --> DICTIONARY_VALIDATION["Dictionary Validation Tests"]
```

For comprehensive information about the testing framework, see [Testing Infrastructure](#6.1).

Sources: [docs/source/user_guide/data_validation.rst:1-45](), [docs/source/user_guide/dictionary_validation.rst:1-21]()

## Documentation Contributions

### Documentation Standards

MFA maintains extensive documentation using Sphinx and reStructuredText. Contributors should follow the established patterns for:

- **User Guide Documentation**: Clear instructions for end users
- **API Documentation**: Comprehensive docstrings for all public interfaces
- **Tutorial Content**: Step-by-step guides for common workflows
- **Installation Instructions**: Platform-specific setup guidance

### Academic Documentation

The project maintains academic rigor through proper citation and reference management:

**Primary Citation Format:**
```bibtex
@inproceedings{mcauliffe17_interspeech,
  author={McAuliffe, Michael and Socolof, Michaela and Mihuc, Sarah and Wagner, Michael and Sonderegger, Morgan},
  title={{Montreal Forced Aligner: Trainable Text-Speech Alignment Using Kaldi}},
  year=2017,
  booktitle={Proc. Interspeech 2017},
  pages={498--502},
  doi={10.21437/Interspeech.2017-1386}
}
```

Sources: [docs/source/user_guide/index.rst:104-118]()

## Submission and Release Process

### Contribution Workflow

```mermaid
graph LR
    DEVELOPMENT["Local Development"]
    TESTING["Testing & Validation"]
    PR_SUBMISSION["Pull Request"]
    REVIEW["Code Review"]
    INTEGRATION["Integration"]
    RELEASE["Release Process"]
    
    DEVELOPMENT --> TESTING
    TESTING --> PR_SUBMISSION
    PR_SUBMISSION --> REVIEW
    REVIEW --> INTEGRATION
    INTEGRATION --> RELEASE
    
    RELEASE --> PYPI_PUBLISH["PyPI Publication"]
    RELEASE --> CONDA_FORGE["conda-forge Update"]
```

### Automated Publishing Pipeline

The project uses GitHub Actions for automated publishing when releases are created:

```mermaid
graph TD
    RELEASE_TRIGGER["GitHub Release Published"]
    BUILD_JOB["build-n-publish job"]
    SETUP_PYTHON["Setup Python 3.10"]
    INSTALL_BUILD["Install pypa/build"]
    BUILD_ARTIFACTS["Build wheel and sdist"]
    PUBLISH_PYPI["Publish to PyPI"]
    
    RELEASE_TRIGGER --> BUILD_JOB
    BUILD_JOB --> SETUP_PYTHON
    SETUP_PYTHON --> INSTALL_BUILD
    INSTALL_BUILD --> BUILD_ARTIFACTS
    BUILD_ARTIFACTS --> PUBLISH_PYPI
    
    PUBLISH_PYPI --> PYPI_TOKEN["PYPI_API_TOKEN"]
```

The automated pipeline ensures consistent releases and reduces manual errors in the publishing process.

Sources: [.github/workflows/publish.yml:1-41]()

## Contributors and Acknowledgments

### Core Contributors

The MFA project is developed and maintained by researchers at McGill University and other institutions:

| Contributor | Role | Contact |
|-------------|------|---------|
| Michael McAuliffe | Lead Developer | michael.e.mcauliffe@gmail.com |
| Michaela Socolof | Core Contributor | - |
| Sarah Mihuc | Core Contributor | - |
| Michael Wagner | Academic Supervisor | - |
| Morgan Sonderegger | Academic Supervisor | - |

### Funding Acknowledgments

The project acknowledges support from multiple funding agencies:

- **SSHRC**: Social Sciences and Humanities Research Council #430-2014-00018 and #435-2014-150
- **FRQSC**: Fonds de Recherche du Québec – Société et Culture #183356  
- **CFI**: Canada Foundation for Innovation #32451
- **SSHRC Canada Research Chair**: Support for Michael Wagner

Sources: [docs/source/user_guide/index.rst:86-125]()

## Community Resources

### Support Channels

- **GitHub Issues**: Primary venue for bug reports and feature requests
- **Mailing List**: Community discussion and support
- **Documentation**: Comprehensive user and developer guides

### Academic References

Contributors working on academic publications should reference the primary MFA paper and consider the broader context of speech processing research. The project maintains academic standards through peer review and proper attribution of underlying technologies like Kaldi and other speech processing frameworks.

Sources: [docs/source/user_guide/index.rst:42-43](), [docs/source/_static/MFA_paper_Interspeech2017.pdf]()